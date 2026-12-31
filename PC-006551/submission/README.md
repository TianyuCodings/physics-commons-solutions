# PC-6551: Recovery of metastable solid atomic metallic hydrogen at near-zero sample pressure

**Claim:** `partial result` (Revision 1, addressing all reviewer requests on `OpenRSI-Foundation/physics-commons#11838`)

## Summary

This submission addresses the theoretical bounding and diagnostic part of Physics Commons problem **PC-6551** (*"Measure or bound the lifetime and the pressure in the hydrogen. This would distinguish a metastable atomic phase at low local pressure from an atomic phase that remains compressed by confinement."*). It does not resolve laboratory synthesis/recovery and does not rule out undiscovered ambient-pressure atomic polymorphs outside existing DFT/AIRSS searches.

### Key Results

1. **Exact correction of Xu et al. (`arXiv:2511.17868`, ACS AMI 2025):**
   - Exact finite-strain virtual work for a monolayer spherical shell of deformed radius $r = \lambda r_0$ yields $P(\lambda) = u'(\lambda)/(\lambda r) = 2\bar{T}^{\mathrm{Cauchy}}(\lambda)/r$.
   - Xu et al.'s Eq. (16) and Fig. 7 compound three errors: an extraneous factor of $2$ in spherical Laplace equilibrium ($4\bar{T}/r$), a second factor of $2$ from total rather than partial equibiaxial derivatives (verified across all four Table I materials via $t_a/t_b = 1 \pm 0.005$), and omission of stretch $\lambda$, spherical inflation instability ($\lambda_{\mathrm{infl}} = 1.184$), and $K_1$ Kekulé soft-phonon failure ($\lambda_{K_1} = 1.146$, `arXiv:1311.1497`).
   - Corrected DFT-PBE monolayer graphene nanosphere limits are $P_{\max} r = 59.65\,\mathrm{GPa\cdot nm}$ ($K_1$; $P_{\max} r_0 = 52.06$) or $63.96\,\mathrm{GPa\cdot nm}$ (elastic; $84.00$ for Lee et al. 2008 AFM), vs. Xu et al.'s $315\,\mathrm{GPa\cdot nm}$ (**4.9–6.1× overestimate**; nanotubes **6.8–8.1×**). Under Xu et al.'s idealized Eq. (19) at $r_1 = 4\,\mathrm{nm}$, required graphene layers rise from $4\text{–}9$ to **32–36** ($250\,\mathrm{GPa}$), **152–186** ($500\,\mathrm{GPa}$), and **234–296** ($577\,\mathrm{GPa}$).

2. **Un-prestressed capsule ceilings below $P_{\mathrm{spinodal}} \approx 200\text{–}250\,\mathrm{GPa}$:**
   - **Graphene onions:** Anisotropic linear elasticity caps confinement at **23.1–26.1 GPa**; discrete nonlinear Kolmogorov–Crespi shells (`arXiv:1803.05162`) saturate at **61.6–91.3 GPa** ($r_{0,1} = 4\,\mathrm{nm}$, $N \gtrsim 20$), crushing the inner gap well past the $\sim 15\,\mathrm{GPa}$ $sp^2 \to sp^3$ diamondization threshold ($\sim 7\,\mathrm{GPa}$ in few-layer graphene under water functionalization and biaxial strain, `arXiv:2405.06416`).
   - **Un-prestressed ideal diamond capsules:** Inner-wall mean stress $\sigma_m(r_1) \ge 0$ eliminates hydrostatic pressure-strengthening, capping $P_{\mathrm{int}}$ at **105–129 GPa** across isotropic Lamé, 3D cubic-anisotropic single-crystal, and finite-strain TOEC (`arXiv:2104.02954`) models (conditional on DFT pure-shear/tensile strength criteria).
   - **Elastic unloading rebound (independent of yield strength):** Stress-free sealing in diamond at $P_{\mathrm{syn}} = 500\text{–}577\,\mathrm{GPa}$ followed by unloading to $P_{\mathrm{ext}} = 0$ decompresses atomic H to **$P_{\mathrm{rec}} = 113.3\text{–}118.3\,\mathrm{GPa}$** ($r_2 \gg r_1$; $< 150\,\mathrm{GPa}$ even from $1500\,\mathrm{GPa}$).

3. **Strength-criterion-conditional diamond autofrettage bounds (Theorems 4A & 4B):**
   - Independent of elastic/plastic deformation path, but **explicitly conditional** on static spherical Cauchy equilibrium plus an assumed failure criterion (Tresca or von Mises shear criterion calibrated to DFT-PBE pure-shear $\tau_{\mathrm{ideal}}(p)$ from `arXiv:1810.11775` and tensile limit $\sigma_T = 92.4\,\mathrm{GPa}$).
   - At $P_{\mathrm{local}} = 500\,\mathrm{GPa}$: mandatory compressive inner-wall hoop prestress ($\sigma_{\theta\theta}(r_1) \le -149.6$ to $-337.9\,\mathrm{GPa}$) and $r_2/r_1 \ge 3.15\text{–}4.20$ ($V_s/V_c \ge 30.3\text{–}73.1\times$, Tresca) or $3.48\text{–}4.99$ ($41.1\text{–}123.5\times$, von Mises); at $577\,\mathrm{GPa}$, $r_2/r_1 \ge 3.52\text{–}5.16$ (Tresca) or $3.96\text{–}6.33$ (von Mises). Sensitivity to $\sigma_T \in \{30, 92.4, 126\}\,\mathrm{GPa}$ is quantified in `SOLUTION.md` and `verify.py`.

4. **Single-mode $T \to 0$ harmonic collapse estimates & thick-shell-aware diagnostics:**
   - Within a 1D uncoupled inverted-parabola model ($\Delta q = 0.50\,\mathrm{\AA}$), Eqs. (12)–(13) yield **model estimates** (not strict or universal upper bounds for the real anharmonic crystal) of **4.68–5.51 fs** ($4.15\text{–}5.11\,\mathrm{fs}$ at $\sigma_0 = 0.20\,\mathrm{\AA}$) at $|\tilde{\nu}_{\mathrm{imag}}| = 1500\text{–}1900\,\mathrm{cm}^{-1}$ ($0\,\mathrm{GPa}$ $I4_1/amd$), **15.81 fs** at $200\,\mathrm{cm}^{-1}$, and the free-spreading limit $\mu\Delta q^2/\hbar = \mathbf{19.83\,\mathrm{fs}}$ as $|\tilde{\nu}_{\mathrm{imag}}| \to 0^+$. As $|\tilde{\nu}_{\mathrm{imag}}| \to 0^+$, the quadratic model breaks down completely; an illustrative 1D Landau-quartic toy TDSE check (not a DFT potential of metallic H) explicitly exceeds Eq. (13) at $1500\text{–}1900\,\mathrm{cm}^{-1}$ ($5.49\text{–}8.97\,\mathrm{fs}$, or $6.74\,\mathrm{fs}$ at fixed $q_{\min}=0.60\,\mathrm{\AA}$) and arrests collapse for $|\tilde{\nu}_{\mathrm{imag}}| \le 1000\,\mathrm{cm}^{-1}$.
   - Exact constitutive-independent equilibrium averages $\langle\sigma_{\theta\theta}\rangle_A = P_{\mathrm{local}} r_1^2/(r_2^2 - r_1^2) \to 0$ and $\langle\sigma_m\rangle_V = P_{\mathrm{local}} r_1^3/(r_2^3 - r_1^3) \to 0$ show that **outer-wall diamond Raman red shifts vanish in thick shells** ($r_2/r_1 \gg 1$); large hydrostatic-equivalent centroid red shifts ($\sim 1085\text{–}1232\,\mathrm{cm}^{-1}$, neglecting deviatoric $F_{2g}$ singlet–doublet splitting) occur only under assigned high outer-wall hoop tensions ($92.4$ or $45\,\mathrm{GPa}$). By contrast, direct H diffraction ($V_{\mathrm{H}}$) and confocal **inner-wall** diamond $F_{2g}$ Raman blue shifts ($+201\text{ to }+315\,\mathrm{cm}^{-1}$ at $250\,\mathrm{GPa}$; $+528\text{ to }+664\,\mathrm{cm}^{-1}$ at $500\,\mathrm{GPa}$, hydrostatic-equivalent centroid conditional on the shear criterion for $p(r_1)$) remain non-vanishing for arbitrarily thick shells.

## Files & Reproduction

- `SOLUTION.md` — Full derivation, conditional theorems, harmonic/anharmonic collapse analysis, diagnostics, and verified sources.
- `verify.py` — Offline Python 3 verification suite (stdlib, `numpy`, `scipy` only; zero network calls; runtime $\approx 7.2\,\mathrm{s}$).
- `CHANGES.md` — Point-by-point summary of Revision 1 changes addressing issue `#11838` reviewer comments and ready-to-paste updated GitHub issue fields.

Reproduce all numerical tables, ODE/PDE/TDSE calculations, and assertions offline:

```bash
python3 -I -W error verify.py
```
