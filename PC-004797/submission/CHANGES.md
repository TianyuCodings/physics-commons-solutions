# Changes Made in Revision of PC-004797 (Issue #11798)

Every reviewer point on Physics Commons issue #11798 has been addressed quantitatively and verified in `verify.py` (which now runs cleanly with exit code 0 in 77.6 s using only Python stdlib, `numpy`, and `scipy`).

---

## Response to Reviewer Request 1
> *Your isotropic bound keeps the same reference efficiency at B = 1.0, 1.5 and 3.0 µG, although lower B lengthens cooling, so at 1.5 µG the Geminga model at your reference diffusivity overpredicts its own 3 µG normalization by about 1.8 times; please hold the observed gamma-ray flux fixed (refitting efficiency and halo diffusivity at each B).*

**Changes made:**
- **Explicit reference field stated**: All three observational reference fits used to anchor the observed gamma-ray flux — HAWC 2024 (Albert et al. 2024, *ApJ* 974, 246, inheriting the Di Mauro, Manconi & Donato 2019 model), HAWC 2017 (Abeysekara et al. 2017), and LHAASO 2021 (Aharonian et al. 2021, *PRL* 126, 241103) — assume **$B_{\mathrm{ref}} = 3.0\ \mu\mathrm{G}$**.
- **Flux-fixed refitting of BOTH $D_{\mathrm{halo}}(B)$ and $\eta_{\mathrm{halo}}(B)$**: At each magnetic field $B \in \{3.0, 1.5, 1.0\}\ \mu\mathrm{G}$, `verify.py` (`flux_fixed_bound`, Section 2B) now:
  1. Refits $D_{\mathrm{halo}}(B)$ so the cooling-weighted aperture containment fraction $f_{\mathrm{ap}}(D_{\mathrm{halo}}(B), B) = I_{\mathrm{ap}}/I_{\mathrm{tot}}$ reproduces the $B_{\mathrm{ref}} = 3.0\ \mu\mathrm{G}$ spatial morphology;
  2. Holds the observed IC gamma-ray aperture flux strictly fixed to $\eta_{\mathrm{ref}} I_{\mathrm{ap}}(D_{\mathrm{ref}}, 3.0\ \mu\mathrm{G})$ to obtain the refitted slow-diffusion efficiency $\eta_{\mathrm{halo}}(B) = \eta_{\mathrm{ref}} I_{\mathrm{ap}}(D_{\mathrm{ref}}, 3.0\ \mu\mathrm{G}) / I_{\mathrm{ap}}(D_{\mathrm{halo}}(B), B)$;
  3. Evaluates the flux-fixed required efficiency at Galactic diffusivity, $\eta(D_{\mathrm{ISM}}, B) = \eta_{\mathrm{ref}} I_{\mathrm{ap}}(D_{\mathrm{ref}}, 3.0\ \mu\mathrm{G}) / I_{\mathrm{ap}}(D_{\mathrm{ISM}}, B)$, and solves $\eta(D_{\max}, B) = 1$ for $S_{\min}(B) = D_{\mathrm{ISM}} / D_{\max}(B)$.
- **Full-spectrum cross-check**: Section 2C independently verifies the flux-fixed bound using full Blumenthal–Gould (1970) energy-integrated gamma-ray fluxes over HAWC ($8\text{--}40\ \mathrm{TeV}$) and LHAASO ($25\text{--}160\ \mathrm{TeV}$).

### Refitted Slow-Diffusion Parameters Across $B$ (Exact HAWC 2024 & LHAASO 2021 Inputs)

| Source ($B_{\mathrm{ref}} = 3.0\ \mu\mathrm{G}$) | $B = 3.0\ \mu\mathrm{G}$ ($D_{\mathrm{halo}}$, $\eta_{\mathrm{halo}}$) | $B = 1.5\ \mu\mathrm{G}$ ($D_{\mathrm{halo}}$, $\eta_{\mathrm{halo}}$; unref. flux) | $B = 1.0\ \mu\mathrm{G}$ ($D_{\mathrm{halo}}$, $\eta_{\mathrm{halo}}$; unref. flux) |
|---|---|---|---|
| Geminga ($100\ \mathrm{TeV}$) | $4.97\times 10^{27}$, $6.6\%$ | $2.18\times 10^{27}$, $3.1\%$ ($1.67\times$) | $1.65\times 10^{27}$, $2.5\%$ ($1.91\times$) |
| Monogem ($100\ \mathrm{TeV}$) | $6.82\times 10^{27}$, $5.1\%$ | $2.93\times 10^{27}$, $2.3\%$ ($1.66\times$) | $2.19\times 10^{27}$, $1.8\%$ ($1.89\times$) |
| J0621+3755 ($160\ \mathrm{TeV}$, $\eta_{\mathrm{ref}}=40\%$) | $8.90\times 10^{27}$, $40.0\%$ | $3.47\times 10^{27}$, $16.7\%$ ($1.85\times$) | $2.45\times 10^{27}$, $12.4\%$ ($2.20\times$) |

---

## Response to Reviewer Request 2
> *With the flux fixed to the 3 µG reference and your other inputs unchanged, your own integrals give at 1.5 µG about 120%, 94% and 320% (not 213%, 172% and 462%) and S_min about 1.46, none and 8.4, so please state which field the reference efficiencies assume, correct these numbers and the claim that low fields tighten the bound, and check the other comparisons that combine diffusivities fitted at 3 µG with low-field cooling.*

**Changes made:**
1. **Exact reviewer reconciliation verified (Section 2A of `verify.py`)**: Keeping the previous inputs ($\alpha_e = 1.8$, $\tau_0 = 10\ \mathrm{kyr}$, $D_{\mathrm{ref}} = 4.5\times 10^{27}\ \mathrm{cm^2\,s^{-1}}$, J0621 at $100\ \mathrm{TeV}$ / $0.40^\circ$ / $\eta_{\mathrm{ref}} = 10\%$) and holding flux fixed to $B_{\mathrm{ref}} = 3.0\ \mu\mathrm{G}$ reproduces the reviewer's exact numbers at $B = 1.5\ \mu\mathrm{G}$:
   - Unrefitted flux overprediction at $D_{\mathrm{ref}}$: $1.77\times$ (Geminga), $1.83\times$ (Monogem), $1.44\times$ (J0621);
   - Flux-fixed $\eta(D_{\mathrm{ISM}})$: **$120.4\%$** (old: $213.1\%$), **$94.1\%$** (old: $171.9\%$), **$320.0\%$** (old: $462.1\%$);
   - Flux-fixed $S_{\min}$: **$1.46$** (old: $3.71$), **none** (old: $2.65$), **$8.38$** (old: $13.84$).
2. **Reversed $B$-field claim corrected**: Every claim in `Result`, `Derivation`, and `Comparison with known results` stating that lower magnetic fields tighten the isotropic causal bound has been **replaced with the correct flux-fixed result**: lowering $B$ from $3.0 \to 1.5 \to 1.0\ \mu\mathrm{G}$ **slightly relaxes** $\eta(D_{\mathrm{ISM}})$ and $S_{\min}$ (by $\sim 7\text{--}10\%$ in $\eta(D_{\mathrm{ISM}})$), because $I_{\mathrm{ap}}(D_{\mathrm{ISM}}, B)$ increases modestly when cooling slows while the target observed flux $\eta_{\mathrm{ref}} I_{\mathrm{ap}}(D_{\mathrm{ref}}, 3.0\ \mu\mathrm{G})$ is held fixed. This monotonic relaxation is now explicitly asserted in `verify.py` for both single-$E_e$ and full BG70 band-integrated fluxes.
3. **Full audit and correction of every other section that previously mixed $3\ \mu\mathrm{G}$ diffusivities with low-$B$ cooling**:
   - **Section 3 (3D Anisotropic Projection & Div-Free Random-$\mathbf{B}$ Scan)**: Previously mixed $D_{\mathrm{halo}} = 4.5\times 10^{27}$ ($3\ \mu\mathrm{G}$) and $\eta_{\mathrm{ref}} = 6.6\%$ ($3\ \mu\mathrm{G}$) with $t_c(1.5\ \mu\mathrm{G}) = 19.64\ \mathrm{kyr}$ (causing the isotropic reference $\theta_{68}$ to inflate spuriously to $6.53^\circ$). Now run self-consistently at **both** $B = 3.0\ \mu\mathrm{G}$ ($D_{\mathrm{halo}} = 4.97\times 10^{27}, \eta_{\mathrm{halo}} = 6.6\%$, iso ref $\theta_{68} = 5.02^\circ$) and $B = 1.5\ \mu\mathrm{G}$ ($D_{\mathrm{halo}} = 2.18\times 10^{27}, \eta_{\mathrm{halo}} = 3.1\%$, iso ref $\theta_{68} = 4.78^\circ$). In contrast to the isotropic causal bound, lowering $B$ **tightens** the single-cell anisotropic alignment bound ($\phi_{\max}$ for $\mathcal{R}\le 4$: $3.70^\circ \to 2.45^\circ$; $P_1: 2.09\times 10^{-3} \to 9.15\times 10^{-4}$; $P_3: 9.10\times 10^{-9} \to 7.66\times 10^{-10}$) because $D_{\mathrm{halo}}(B)$ decreases with $1/t_c(B)$. Restoring compactness in continuous div-free random $\mathbf{B}$ still requires $S_\parallel \gtrsim 20\text{--}40$ ($L_c = 100\ \mathrm{pc}$) and $S_\parallel \gtrsim 60\text{--}80$ ($L_c = 50\ \mathrm{pc}$) at both $B = 3.0$ and $1.5\ \mu\mathrm{G}$.
   - **Section 4 (Bohm–X-Ray Magnetic Field Vise)**: Previously applied $D_{\mathrm{obs}}(3\ \mu\mathrm{G})$ directly at $B_X \le 1.0\text{--}1.6\ \mu\mathrm{G}$ without cooling rescaling. Now solves the self-consistent coupled relation $r_{\min} D_B(E, B_{\mathrm{rms}}) = D_{\mathrm{obs}}(B_{\mathrm{fit}}) \frac{t_c(E, B_{\mathrm{fit}})}{t_c(E, B_{\mathrm{rms}})}$ using each dataset's actual assumed $B_{\mathrm{fit}}$ ($3.0\ \mu\mathrm{G}$ for HAWC, LHAASO, Tibet AS$\gamma$; $1.0\ \mu\mathrm{G}$ for H.E.S.S. 2023). Crucially, at eROSITA's $B_X \le 1.4\ \mu\mathrm{G}$ (Geminga) and VERITAS+XMM's $B_X \le 1.0\ \mu\mathrm{G}$ (J0621+3755), refitted HAWC Geminga ($W = 1.03\text{--}1.17$) and LHAASO J0621+3755 ($W = 1.85$) violate even the **absolute Bohm limit** $D \ge D_B$ ($B_{\mathrm{Bohm}} = 1.43\text{--}1.53\ \mu\mathrm{G}$ and $1.44\ \mu\mathrm{G}$), and unconditional HMR14 tightens to $B_{\min} = 2.23\text{--}2.37\ \mu\mathrm{G}$ (Geminga HAWC) and $2.17\ \mu\mathrm{G}$ (J0621), while $\delta_{\mathrm{eff}} \le 0.50$ gives $B_{\min} = 2.96\text{--}3.11\ \mu\mathrm{G}$ (HAWC Geminga), $2.83\ \mu\mathrm{G}$ (J0621), $1.92\ \mu\mathrm{G}$ (Tibet AS$\gamma$), and $1.51\text{--}1.99\ \mu\mathrm{G}$ (H.E.S.S. 2023).
   - **Section 5 (Sustained/Relic Bounds, $k$-Space PDE & Hybrid Benchmarks)**: Sustained power deficits now evaluated self-consistently at both $B = 3.0\ \mu\mathrm{G}$ ($D_{\mathrm{halo}} = 4.97\times 10^{27}$: $\mathcal{D}_{\mathrm{NLLD}} = 3.58\times 10^4$) and $B = 1.5\ \mu\mathrm{G}$ ($D_{\mathrm{halo}} = 2.18\times 10^{27}$: $\mathcal{D}_{\mathrm{NLLD}} = 8.16\times 10^4$), distinguishing exact $B$-invariance at fixed $D_{\mathrm{obs}}$ from the stronger deficit induced by refitting $D_{\mathrm{halo}}(B)$. Relic bounds compared against each pulsar's own $3.0$ and $1.5\ \mu\mathrm{G}$ $D_{\mathrm{halo}}$ (not Geminga's $4.5\times 10^{27}$). Hybrid SNR-cavity benchmarks updated to cover the refitted low-$B$ $D_\perp = (2.61\text{--}5.23)\times 10^{27}\ \mathrm{cm^2\,s^{-1}}$ range while satisfying $B_{\mathrm{syn}}(15^\circ) = 0.53\text{--}0.77\ \mu\mathrm{G} < 1.4\ \mu\mathrm{G}$. Also corrected the typo $D_{\mathrm{relic,NLD}} \propto E^{-1} B t^2 \to E^{-1} B^3 t^2$.
   - **Section 6 (Multi-Energy KN Morphology)**: Previously mixed $B = 1.5\ \mu\mathrm{G}$ cooling with $D_{100} = 4.5\times 10^{27}$ ($3\ \mu\mathrm{G}$) and $\alpha_e = 1.8, \tau_0 = 10\ \mathrm{kyr}$. Now computed self-consistently at both $B = 1.5\ \mu\mathrm{G}$ ($D_{100} = 2.18\times 10^{27}$) and $B = 3.0\ \mu\mathrm{G}$ ($D_{100} = 4.97\times 10^{27}$) with HAWC 2024 $\alpha_e = 0.95, \tau_0 = 12\ \mathrm{kyr}$ (and M4 evaluated at $L_c = 50\ \mathrm{pc}$ with $M_A$ matched to $D_{\mathrm{halo}}$, where YL08 FLRW saturation actually activates at $63.9\ \mathrm{TeV}$).

---

## Response to Reviewer Request 3
> *Please correct the J0622+3749 inputs and recompute: the cited LHAASO 2021 paper gives an efficiency of about 20–40% (40% in its two-zone model, not 10%), D ≈ 8.9×10^27 cm²/s at 160 TeV and a diffusion angle of 0.91°, while the code uses 4.5×10^27 at 100 TeV and the 0.40° Gaussian width as a hard aperture; likewise, the 6.6% and 5.1% efficiencies come from HAWC 2024 fits with a spectral index near 1 and τ0 = 12 kyr, not the 1.8 and 10 kyr used here.*

**Changes made (verified directly from downloaded primary TeX/HTML sources):**
- **LHAASO J0621+3755 / PSR J0622+3749** (Aharonian et al. 2021, *PRL* 126, 241103, `arXiv:2106.09396`):
  - Updated $E_e: 100 \to 160\ \mathrm{TeV}$ ($D_{\mathrm{ISM}}(160\ \mathrm{TeV}) = 2.09\times 10^{30}\ \mathrm{cm^2\,s^{-1}}$), $D_{\mathrm{ref}}(160\ \mathrm{TeV}): 4.5\times 10^{27} \to 8.90\times 10^{27}\ \mathrm{cm^2\,s^{-1}}$, aperture $\theta_d: 0.40^\circ \to 0.91^\circ$, $\alpha_e: 1.8 \to 1.5$, $E_c: 100 \to 150\ \mathrm{TeV}$, and $\eta_{\mathrm{ref}}: 10\% \to 40\%$ (two-zone model; plus sensitivity run at $\eta_{\mathrm{ref}} = 20\%$, the lower end of LHAASO's $20\text{--}40\%$ range). Verified that LHAASO's $R_0 = 50\ \mathrm{pc}$ two-zone boundary changes the $160\ \mathrm{TeV}$ aperture integral at $3\ \mu\mathrm{G}$ by only $0.16\%$ (ratio $0.9984$).
- **Geminga & Monogem** (Albert et al. 2024, *ApJ* 974, 246, Table 1, Gold OA DOI `10.3847/1538-4357/ad738e`):
  - Updated $\alpha_e: 1.8 \to 0.95$ (Geminga) and $1.06$ (Monogem), $\tau_0: 10 \to 12\ \mathrm{kyr}$, $D_{\mathrm{ref}}(100\ \mathrm{TeV}): 4.5\times 10^{27} \to 4.97\times 10^{27}$ (Geminga, from $D_0 = 1.07\times 10^{26}$) and $6.82\times 10^{27}\ \mathrm{cm^2\,s^{-1}}$ (Monogem, from $D_0 = 1.47\times 10^{26}$), and Monogem age $111 \to 110\ \mathrm{kyr}$. Also updated the $k$-space PDE (Section 5C) and KN morphology (Section 6) to $\alpha_e = 0.95, \tau_0 = 12\ \mathrm{kyr}$.

### Old vs. New Isotropic Causal Suppression Bounds (Section 2)

| Source | $B$ ($\mu\mathrm{G}$) | Old (unfixed flux, old inputs): $\eta(D_{\mathrm{ISM}})$, $S_{\min}$ | Old inputs, flux fixed to $3\ \mu\mathrm{G}$ (reconciliation) | **New (flux-fixed, refitted, exact HAWC24/LHAASO21 inputs): $\eta(D_{\mathrm{ISM}})$, $S_{\min}$** | Full BG70 band $\eta(D_{\mathrm{ISM}})$ |
|---|---|---|---|---|---|
| **Geminga** | $3.0$ | $131.0\%$, $1.78$ | $131.0\%$, $1.78$ | **$165.4\%$, $2.57$** | $224.7\%$ ($8\text{--}40\ \mathrm{TeV}$) |
| **Geminga** | $1.5$ | $213.1\%$, $3.71$ | $120.4\%$, $1.46$ | **$153.3\%$, $2.15$** | $209.0\%$ |
| **Geminga** | $1.0$ | $242.1\%$, $4.36$ | — | **$150.3\%$, $2.05$** | $204.9\%$ |
| **Monogem** | $3.0$ | $103.0\%$, $1.07$ | $103.0\%$, $1.07$ | **$117.2\%$, $1.40$** | $160.7\%$ ($8\text{--}40\ \mathrm{TeV}$) |
| **Monogem** | $1.5$ | $171.9\%$, $2.65$ | $94.1\%$, none | **$107.6\%$, $1.16$** | $147.5\%$ |
| **Monogem** | $1.0$ | $197.6\%$, $3.19$ | — | **$105.1\%$, $1.10$** | $143.6\%$ |
| **J0621 ($\eta_{\mathrm{ref}}=40\%$)** | $3.0$ | $335.5\%$, $10.13$ | $335.5\%$, $10.13$ | **$585.0\%$, $23.44$** | $699.2\%$ ($25\text{--}160\ \mathrm{TeV}$) |
| **J0621 ($\eta_{\mathrm{ref}}=40\%$)** | $1.5$ | $462.1\%$, $13.84$ | $320.0\%$, $8.38$ | **$530.6\%$, $14.92$** | $634.2\%$ |
| **J0621 ($\eta_{\mathrm{ref}}=40\%$)** | $1.0$ | $500.3\%$, $14.88$ | — | **$514.8\%$, $13.41$** | $615.8\%$ |
| **J0621 ($\eta_{\mathrm{ref}}=20\%$)** | $3.0 / 1.5 / 1.0$ | — | — | **$292.5\%\ (7.49)$ / $265.3\%\ (5.45)$ / $257.4\%\ (5.02)$** | $349.6\%$ / $317.1\%$ / $307.9\%$ |

---

## Additional Primary-Source Factual & Bibliographic Corrections Discovered During Audit
1. **Tibet AS$\gamma$ (2026) Geminga diffusivity**: Corrected from the erroneous $3.82\times 10^{27}\ \mathrm{cm^2\,s^{-1}}$ to the actual published Table 1 ECPL value **$D_{100} = 1.26^{+0.64}_{-0.42}\times 10^{28}\ \mathrm{cm^2\,s^{-1}}$** (*Science Advances* 12(10), eadv8173, PMC12959393).
2. **X-ray $B$ limits properly attributed**: Geminga eROSITA limit corrected to **$B \le 1.4\ \mu\mathrm{G}$** (Khokhriakova et al. 2024, `arXiv:2310.10454`; Monogem $B \le 4.0\ \mu\mathrm{G}$) and XMM/NuSTAR limit **$B < 2.0\ \mu\mathrm{G}$** (Manconi et al. 2024, `arXiv:2403.10902`); LHAASO J0621+3755 **$B \le 1.0\ \mu\mathrm{G}$** properly attributed to Adams et al. (VERITAS Collaboration, 2025, `arXiv:2504.02185`).
3. **Bibliographic fixes**: Removed wrong arXiv ID `2405.06050` on HAWC 2024 (which is the HAWC Pass 5 paper; ApJ 974, 246 has no arXiv ID), removed wrong arXiv ID `1609.06321` on Lazarian (2016), corrected Brisken et al. (2003) DOI (`10.1086/378184`, not `378107`), corrected Kawanaka & Takahashi (2024) title (`arXiv:2410.19396`), and documented prior Physics Commons issue **#10077** alongside **#11798** in `Comparison with known results`.
