# Revision Summary for PC-005240 (Issue `#11799`)

This document details every change made to `SOLUTION.md` and `verify.py` in direct response to the two reviewer revision requests on Physics Commons issue `#11799`.

---

## Proposed Updated Issue Title (Scope Narrowed)

- **Previous title**: `[PC-5240] Solution: Upper bounds on equilibrium intra-bilayer coherence in underdoped YBCO from 180 K to T*: counterflow diamagnetic susceptibility <1e-6`
- **Revised title**: `[PC-5240] Solution: Model-conditional equilibrium bilayer XY/London estimates and Floquet consistency audit for underdoped YBCO above 180 K`

---

## Point-by-Point Response to Reviewers

### Reviewer Request 1
> *"Please remove or redo the claim that your results account for the doping dependence of T_ons in Dubroka et al. (arXiv:1009.2925): that paper finds the maximum of about 180 K at strong underdoping (about 160 K already in YBCO6.6 with Tc = 58 K) and lower onsets at higher doping, whereas your coherence ceiling rises with doping (single-layer T_BKT of 82, 184 and 315 K for YBCO6.52, 6.77 and 6.995), and the statement that T* falls below 200 K at YBCO6.77 is printed in verify.py without a source or calculation."*

**How addressed**:
1. **Removed the false claim** (previously Result #3, Module D printouts, and Comparison section) that the fixed-$|\Delta|$ bilayer XY model explains Dubroka *et al.*'s (`arXiv:1009.2925`) $T^{\rm ons}(p)$ dome or doping dependence.
2. **Extracted and encoded the exact O-doped phase diagram from Dubroka *et al.* (`arXiv:1009.2925`, text and Fig. 2(d) vector coordinates)** directly into `verify.py` (Module D1) and `SOLUTION.md` (Result #3 and Verification Table 3):
   - Strongly underdoped ($p = 0.057\text{–}0.077$, $T_c = 0\text{–}34\text{ K}$): $T^{\rm ons} = 160\text{–}180\text{ K}$ (peaking at $\approx 180\text{ K}$ near the AF boundary).
   - $T_c = 56\text{ K}$ (matching Ortho-II $\mathrm{YBCO}_{6.52}$) and $T_c = 58\text{ K}$ ($\mathrm{YBCO}_{6.6}$, Fig. 1): $T^{\rm ons} = 175\text{ K}$ and $160\text{ K}$, $T^* > 300\text{ K}$.
   - $T_c = 75\text{ K}$ (matching Ortho-III $\mathrm{YBCO}_{6.77}$, $p \approx 0.134$): $T^{\rm ons} = 120\text{ K}$ and **$T^* = 280\text{ K}$** (directly refuting the previous unsourced claim that $T^* < 200\text{ K}$ at $\mathrm{YBCO}_{6.77}$; $T^*$ reaches $\sim 200\text{ K}$ only at $T_c = 82\text{ K}$).
   - $T_c = 89\text{ K}$ (matching Ortho-I $\mathrm{YBCO}_{6.995}$, $p \approx 0.146$): $T^{\rm ons} = 100\text{ K}$, $T^* = 160\text{ K}$ (and $T^{\rm ons} = T_c = 90\text{ K}$ at optimal doping $p \approx 0.166$).
3. **Explicitly stated and asserted the opposite doping trend** in both `SOLUTION.md` and `verify.py` (Module D1): Dubroka's $T^{\rm ons}(p)$ *falls* monotonically across $p = 0.06\text{–}0.166$ ($180 \to 160 \to 120 \to 100 \to 90\text{ K}$), whereas the fixed-$|\Delta|$ XY coherence scale *rises* steeply ($T_{\rm BKT}^{\rm 1L} = 82.0 \to 183.5 \to 315.2\text{ K}$), and at $\mathrm{YBCO}_{6.77}$ ($T_c = 75\text{ K}$) $T^{\rm ons} = 120\text{ K}$ lies far below both $T^* = 280\text{ K}$ and $T_{\rm BKT}^{\rm 1L} = 183.5\text{ K}$. Thus the fixed-amplitude XY model does not explain $T^{\rm ons}(p)$ across doping (at higher doping, thermal pair-breaking/gap suppression controls $T^{\rm ons}$).
4. **Removed all unsourced print statements** from `verify.py`.

---

### Reviewer Request 2
> *"Please either justify that your model values are upper bounds for real YBCO, or restate them as estimates valid only under your model assumptions and narrow the title and conclusions to match. At 137.7 K, below the roughly 160 K onset reported for YBCO6.6, your own run for the YBCO6.52 parameters gives a relative-phase cosine of only 0.04 to 0.20 even with the 20 Å cutoff (a transverse plasma mode of roughly 90 to 175 cm^-1 by your formula), so the model as used does not reproduce that signature. The bounds also rest on taking the measured zero-temperature stiffness as the bare XY coupling and on a chosen cutoff, the Ginibre inequality does not cover the screening kernel, and the quantum-vortex product is a heuristic rather than a proven bound."*

**How addressed**:
1. **Restated all bilayer XY and London values as model-conditional estimates & internal model consistency audits, narrowing title and conclusions throughout**:
   - Replaced all claims of "quantitative theoretical and numerical upper bounds on real YBCO" with **"model-conditional equilibrium estimates"** (inside the homogeneous London / classical bilayer XY parameterization $J_0 = \rho_s^{\rm exp}(0)$ with chosen cutoff $\ell_{\rm cut}$) and **"exact internal self-consistency audits"** of `arXiv:2410.12919` (zero-$T$ London counterflow formula) and `arXiv:2505.03358` Sec. III (exact $4\times 4$ Floquet matrix Eq. (10)).
   - Narrowed the final conclusion and `## Which open part` to state explicitly that determining both equilibrium pair amplitude $|\Delta(T)|$ and beyond-classical-XY equilibrium intra-bilayer correlations above $180\text{ K}$ in real YBCO remains open.
2. **Explicitly quantified and documented the $137.7\text{ K}$ discrepancy vs. Dubroka's $160\text{ K}$ onset (`verify.py` Module D2 & `SOLUTION.md` Result #3, Derivation §4, Verification #3)**:
   - Evaluated baseline $\mathrm{YBCO}_{6.52}$ explicitly at $T = 137.7\text{ K}$ ($T^* = 1.5$, below Dubroka's $\sim 160\text{ K}$ onset in $\mathrm{YBCO}_{6.6}, T_c = 58\text{ K}$):
     - $a = 3.85\,\text{\AA}, \alpha_s = 0$: $\langle\cos\theta_-\rangle_{\rm cl,XY} = 0.0073$, static $\tilde{\omega}_T = 33.0\,\text{cm}^{-1}$.
     - $\xi_0 = 20\,\text{\AA}, \alpha_s = 2$: $\langle\cos\theta_-\rangle_{\rm cl,XY} = 0.0401$, static $\tilde{\omega}_T = 91.7\,\text{cm}^{-1}$.
     - $\xi_0 = 20\,\text{\AA}, \alpha_s = 0$: $\langle\cos\theta_-\rangle_{\rm cl,XY} = 0.2031$, static $\tilde{\omega}_T = 174.3\,\text{cm}^{-1}$.
   - Stated candidly that the static bilayer XY model as parameterized does **not** reproduce Dubroka's $\sim 445\text{–}450\,\text{cm}^{-1}$ TPM signature up to $160\text{ K}$, and explained why from Dubroka *et al.*'s own multilayer analysis (`arXiv:1009.2925`, Fig. 1(e)–(f)): above $T_c = 58\text{ K}$ the static $\omega = 0$ superfluid delta-function weight $\mathrm{SW}_{\rm bl}^{\rm SC}$ vanishes, and the $450\,\text{cm}^{-1}$ TPM up to $160\text{ K}$ is produced by a **finite-frequency ($\sim 13.5\text{ THz}$) Drude-like intra-bilayer conductivity** $\sigma_{1,\rm bl}(\omega)$, which is absent from static $\omega = 0$ XY averages.
3. **Explicitly quantified bare-stiffness ($J_0^{\rm bare} > \rho_s^{\rm exp}(0)$) and UV-cutoff ($\ell_{\rm cut}$) modeling assumptions (`verify.py` Modules A & B4, `SOLUTION.md` Result #2 & Derivation §2)**:
   - Acknowledged explicitly that zero-point quantum fluctuations, disorder, or inhomogeneity can suppress measured macroscopic $\rho_s^{\rm exp}(0)$ *below* the local bare coupling $J_0^{\rm bare}$ (opposite to an upper bound), and that $J_\perp^* = \frac{1}{2}(\ell_{\rm cut}/\ell_J)^2$ varies by $27.0\times$ across $\ell_{\rm cut} \in [3.85\,\text{\AA}, 20\,\text{\AA}]$.
   - Added explicit bare-stiffness renormalization sensitivity scans ($J_0^{\rm bare} = r\,\rho_s^{\rm exp}(0)$ for $r = 1.0, 1.5, 2.0, 3.0$, plus direct MC at $r = 2.0, J_0^{\rm bare} = 183.59\text{ K}$: at $180\text{ K}$, $\langle\cos\theta_-\rangle = 0.4128\text{–}0.5583$ and $|\chi_d^{\rm cf}| = 1.08\text{–}1.23\times 10^{-6}$; at $275\text{ K}$, $\langle\cos\theta_-\rangle = 0.0199\text{–}0.1052$ and $|\chi_d^{\rm cf}| = 1.20\times 10^{-9}\text{–}3.45\times 10^{-8}$).
4. **Corrected the scope of Ginibre's inequality (`verify.py` Module B header & `SOLUTION.md` Result #2, Derivation §2)**:
   - Explicitly restricted Ginibre's second correlation inequality to monotonicity of $\langle\cos\theta_-\rangle_{\rm eq}$ in $(J_x, J_y, J_\perp)$ **strictly inside the fixed-lattice classical ferromagnetic XY model**.
   - Explicitly stated that Ginibre does **not** cover the screening kernel $\mathcal{K}_-^*(T)$ (which involves $\langle\sin\theta_{-,0}\sin\theta_{-,\mathbf{r}}\rangle = \frac{1}{2}[\langle\cos(\theta_{-,0}-\theta_{-,\mathbf{r}})\rangle - \langle\cos(\theta_{-,0}+\theta_{-,\mathbf{r}})\rangle]$ plus explicit $J_\perp^2/J_0$ factors) and does **not** establish a bound on real YBCO.
5. **Demoted the quantum-vortex product to an uncontrolled heuristic and proved its high-$T^*$ breakdown (`verify.py` Module C & `SOLUTION.md` Result #2, Derivation §3, Verification #2)**:
   - Renamed $\langle\cos\theta_-\rangle_{\rm eq}^{\rm qm\text{-}vort}$ ("quantum-vortex-only upper bound") to $\langle\cos\theta_-\rangle_{\rm heur}^{\rm qm\text{-}vort}$ (**heuristic sensitivity estimate, not a proven bound**).
   - Explicitly proved and asserted in `verify.py` why it fails as a bound: $\mathrm{SW}_{\rm cl}(T^*) = e^{-\frac{1}{2}T^* I_{\rm BZ}}$ decays exponentially while compact XY $\langle\cos\theta_-\rangle_{\rm cl,XY} \sim J_\perp^*/(2T^*)$ decays algebraically, producing an unphysical upward turn between $T^* = 3.0$ ($275.4\text{ K}$, $0.01065$) and $T^* = 4.0$ ($367.2\text{ K}$, $0.01226$) at $J_\perp^* = 0.010$ (and $R_{\rm vortex}$ turning upward from $0.0415$ to $0.0420$ at $\xi_0 = 20\,\text{\AA}, \alpha_s = 2$) and diverging past $1$ by $T^* = 15$ ($2.18 > 1$).
6. **Pruned `## Sources` to strictly opened & directly inspected sources**: Retained only the 13 sources directly downloaded, opened, and verified in this revision (removing 9 peripheral/unneeded references from the previous list).

---

## Old vs. New Summary Table

| Item | Previous Submission (`#11799`) | Revised Submission |
|---|---|---|
| Overall framing / title | "Upper bounds on equilibrium intra-bilayer coherence in underdoped YBCO ... $\lvert\chi_d^{\rm cf}\rvert < 10^{-6}$" | "Model-conditional equilibrium bilayer XY/London estimates and Floquet consistency audit for underdoped YBCO above 180 K" |
| Dubroka `1009.2925` doping trend | Claimed to explain $T^{\rm ons}(p)$ dome peaking near $180\text{ K}$ | Removed; explicitly shows opposite trend ($T^{\rm ons} = 180 \to 160 \to 120 \to 100 \to 90\text{ K}$ vs. bare XY $T_{\rm BKT}^{\rm 1L} = 82.0 \to 183.5 \to 315.2\text{ K}$) |
| $T^*$ at $\mathrm{YBCO}_{6.77}$ ($T_c = 75\text{ K}$) | Printed unsourced "$T^*(p)$ falls below $200\text{ K}$" in `verify.py` | Replaced with Dubroka Fig. 2(d) value **$T^* = 280\text{ K}$** ($T^{\rm ons} = 120\text{ K}$) |
| Baseline $\mathrm{YBCO}_{6.52}$ at $T = 137.7\text{ K}$ ($T^* = 1.5$) | Omitted from Module D / `SOLUTION.md` comparison | Explicitly shown: $\langle\cos\theta_-\rangle_{\rm cl,XY} = 0.0401\text{–}0.2031$ ($\xi_0 = 20\,\text{\AA}$), static $\tilde{\omega}_T = 91.7\text{–}174.3\,\text{cm}^{-1}$ vs. Dubroka $\sim 450\,\text{cm}^{-1}$ up to $160\text{ K}$ |
| Bare stiffness assumption $J_0 = \rho_s^{\rm exp}(0)$ | Treated as upper bound on real YBCO | Explicitly labeled modeling assumption; added $r = 1.0, 1.5, 2.0, 3.0\times$ sensitivity scan & $2\times J_0$ MC run |
| Ginibre inequality | Invoked broadly for equilibrium phase correlations & screening | Restricted strictly to $\langle\cos\theta_-\rangle_{\rm eq}$ inside fixed-lattice classical XY model; explicitly noted not to cover $\mathcal{K}_-^*(T)$ or real YBCO |
| Quantum-vortex product | Presented as "quantum-vortex-only upper bound" | Demoted to heuristic sensitivity estimate; high-$T^*$ upturn ($0.01065 \to 0.01226$) and divergence ($2.18 > 1$ at $T^*=15$) explicitly proved & asserted |
| Exact internal audits (`2410.12919` London & `2505.03358` $4\times 4$ Floquet) | Verified (`10.2–26.2x` zero-$T$ discrepancy; $f_{\rm J1} = 0.005706$, $\tau_e = 55.4\text{–}64.3\text{ ps}$, sub-threshold under damping) | Preserved intact and clearly distinguished as exact model-internal algebraic/spectral results |
| `verify.py` verification | `57.8 s`, exit code 0 | `63.67 s` from `/tmp` via `python3 -W error`, exit code 0, zero warnings |
