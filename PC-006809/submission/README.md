# PC-006809 (PC-6809): Quantum-comb bound excludes single-copy 3 Å cryo-EM of a 100 kDa protein in vitrified ice slabs; passive recorded-inelastic single-frequency QFI reaches 1.95× Koppell at 3 Å (not simultaneously attained; k-independent readout 1.12–1.91×)

> **Revision Round 2 Notice:** This `README.md` **supersedes** the earlier pinned `PC-006809/README.md` (commit `65e532afed29ffe969d04b4f3ffd57a139abaeaf`), removing all superseded Round-0 momentum-heralded claims, numbers, and table columns. Every result below matches `SOLUTION.md` and `verify.py` verbatim.

## Summary of Results

Within a standard cryo-EM specimen, scattering, and radiation-damage model ($100\text{ kDa}$ unstained globular protein, $\rho_p = 1.35\text{ g/cm}^3$, $D_p = 6.17\text{ nm}$, $\mathrm{H}_{50}\mathrm{C}_{30}\mathrm{N}_9\mathrm{O}_{10}$, embedded in a vitrified ice slab of thickness $t \ge 20\text{ nm}$ at $300\text{ keV}$ or $100\text{ keV}$, Grant–Grigorieff 2015 critical exposure $N_c(d) = 0.245\,d^{1.665} + 2.81\ e^-/\text{\AA}^2$, Koppell et al. 2022 / Peet–Henderson–Russo 2019 IMFPs):

1. **Joint spatial-phase estimation (Theorem 1):** Zero ($1.000\times$) gain over Koppell et al.'s single-lossy-phase ceiling $\xi_{\mathrm{QL}} = 4\eta/(1-\eta)^2$ for arbitrary multi-electron entanglement, multi-pass cavities, and adaptive quantum combs under discarded inelastic loss.
2. **Spatially adaptive exposure (Theorem 2):** Zero ($1.000\times$) gain inside the macromolecule under a local radiation-damage cap; under a relaxed global damage budget, at most $1/f$ total-FOV dose saving from skipping empty ice and $G_{\mathrm{adapt}} = 1.00364$ ($+0.36\%$) from chord-length thickness variation across the protein.
3. **Recorded inelastic scattering (Theorems 3 & 3b):**
   - Globally optimal Kraus-span harmonic-mean ceiling $\mathbf{F}_Q^{\mathrm{rec,phase}}$ beats Koppell et al.'s $\xi_{\mathrm{QL}}$ by **$7.11\times$ at $3.0\text{ \AA}$** ($M_{\mathrm{UB}} = 78.02$ vs. $10.97$) and **$12.21\times$ at $2.0\text{ \AA}$** ($M_{\mathrm{UB}} = 133.92$) in $20\text{ nm}$ ice (Extended-Drude ELF); direct inelastic-amplitude (EELS) information adds orthogonally and contributes $< 0.2\%$.
   - **Passive recorded-inelastic multi-pass TEM — single-frequency SLD QFI vs. strictly $\mathbf{k}$-independent readouts:** At normal incidence ($20\text{ nm}$ ice + $6.17\text{ nm}$ protein, $300\text{ keV}$), passive multi-pass TEM attains **single-frequency SLD QFI** multipliers $M_{\mathrm{pass}}^{\mathrm{SLD}} = 21.40$ ($m=58$, $1.95\times$ Koppell), $25.77$ ($m=70$, $2.35\times$), $32.33$ ($m=88$, $2.95\times$), and $43.39$ ($m=116$, $3.96\times$) at $d = 3.0, 2.5, 2.0, 1.5\text{ \AA}$. **These are single-frequency QFI values and NOT a demonstrated simultaneous imaging gain for an unknown specimen:** because $\rho_m(0) > 0$ is full-rank and the SLDs do not commute ($[L_{a_{\mathbf{k}}}, L_{b_{\mathbf{k}}}] \neq 0$, $[L_{a_{\mathbf{k}_1}}, L_{a_{\mathbf{k}_2}}] \neq 0$), no single-electron $\mathbf{k}$-independent POVM can attain them simultaneously (and even a $\mathbf{k}$-tuned lossless Fourier phase plate is capped at $17.25\text{--}36.43$). Explicit **strictly $\mathbf{k}$-independent** single-electron readouts (one fixed $m$, one fixed isotropic Fourier optic, diagonal multi-parameter CFIM across all $\mathbf{k}$ simultaneously) attain:
     - Fixed step ZPC + post-cavity aperture ($m=32, p_{\mathrm{pp}}=1.5\text{ \AA}^{-1}, p_{\mathrm{ap}}=5.0\text{ \AA}^{-1}$): **$11.05, 12.69, 13.78, 12.67$** ($1.01\text{--}1.26\times$ Koppell) at $3.0, 2.5, 2.0, 1.5\text{ \AA}$;
     - Fixed lossless continuous radial phase plate $\chi(|\mathbf{p}|)$ ($m=44, A=1$): **$12.25, 16.56, 20.69, 20.92$** ($1.12\text{--}1.91\times$ Koppell, $1.72\text{--}2.94\times$ Wildfeuer) simultaneously across $3.0\text{--}1.5\text{ \AA}$.
   - **Physical intracavity momentum apertures** acting on total transverse momentum $\mathbf{p}$ do not improve over passive multi-pass for an unknown macromolecule (disk $|\mathbf{p}|\le 0.70 k \implies M = 0.05\text{--}0.08$; wide disk $2.2 k \implies 21.04\text{--}41.16$; isotropic disk+ring $\implies 18.79\text{--}32.20$; cumulative energy-loss slit interpolates from Wildfeuer's $7.11$ up toward passive).
   - **Single-copy 3D exclusion bounds ($300\text{ keV}$, Grant–Grigorieff $N_c(d)$, comparing Extended-Drude ELF & Lenz 1954 kernels against $\mathrm{FSC}_{1/2} = 0.143 \iff \mathrm{SNR}_{\mathrm{3D}} = 1/3$):**

| Geometry ($100\text{ kDa}$ protein, $300\text{ keV}$) | $d$ | $B$ | $\mathrm{SNR}_{\mathrm{3D}}^{\mathrm{UB}}$ (ELF) | $\mathrm{FSC}_{1/2}$ (ELF) | $\mathrm{SNR}_{\mathrm{3D}}^{\mathrm{UB}}$ (Lenz) | $\mathrm{FSC}_{1/2}$ (Lenz) | Threshold $t_*$ (ELF / Lenz) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $30\text{ nm}$ flat slab + $10\text{ nm}$ prot (iso tilt) | $3.0\text{ \AA}$ | $0$ / $10$ | $0.1243$ / $0.0713$ | $0.059$ / $0.034$ | $0.1506$ / $0.0864$ | $0.070$ / $0.041$ | — |
| **$20\text{ nm}$ flat slab (iso 3D tilt)** | $3.0\text{ \AA}$ | $0$ / $10$ | **$0.1833$ / $0.1052$** | **$0.084$ / $0.050$** | **$0.2212$ / $0.1269$** | **$0.100$ / $0.060$** | **$8.57$ / $11.62\text{ nm}$** ($B=0$) |
| $20\text{ nm}$ flat slab (iso 3D tilt) | $2.0\text{ \AA}$ | $0$ / $10$ | $0.0909$ / $0.0261$ | $0.043$ / $0.013$ | $0.1147$ / $0.0329$ | $0.054$ / $0.016$ | $< D_p$ / $< D_p$ |
| $20\text{ nm}$ flat slab ($\pm 60^\circ$ tilt, no missing wedge) | $3.0\text{ \AA}$ | $0$ / $10$ | $0.2795$ / $0.1603$ | $0.123$ / $0.074$ | **$0.3398^*$** / $0.1950$ | **$0.145^*$** / $0.089$ | $15.62$ / **$20.51\text{ nm}$** ($B=0$) |
| $20\text{ nm}$ flat slab ($\pm 60^\circ$ tilt, no missing wedge) | $2.5\text{ \AA}$ | $0$ / $10$ | $0.2060$ / $0.0926$ | $0.093$ / $0.044$ | $0.2567$ / $0.1154$ | $0.114$ / $0.055$ | — |
| $20\text{ nm}$ spherical droplet (no $1/\cos\theta$) | $3.0\text{ \AA}$ | $0$ / $10$ | $0.3225$ / $0.1850$ | $0.139$ / $0.085$ | **$0.3941^*$** / $0.2261$ | **$0.165^*$** / $0.102$ | $19.08$ / **$24.97\text{ nm}$** ($B=0$) |
| $20\text{ nm}$ spherical droplet (no $1/\cos\theta$) | $2.5\text{ \AA}$ | $0$ / $10$ | $0.2374$ / $0.1067$ | $0.106$ / $0.051$ | $0.2977$ / $0.1338$ | $0.130$ / $0.063$ | — |

*\*At $B = 0, d = 3.0\text{ \AA}$ in idealized non-isotropic geometries ($\pm 60^\circ$ slab ignoring the $33\%$ missing wedge, and $20\text{ nm}$ spherical droplet—which also upper-bounds arbitrary non-uniform tilt-dose allocations on a $20\text{ nm}$ flat slab), the single-energy Lenz (1954) kernel—which underestimates $f_H(k)$ by $14.2\%\text{--}21.9\%$ at $3.0\text{ \AA}$ relative to the Extended-Drude ELF because it omits Bethe-ridge dispersion and K-shell excitations—lifts $\mathrm{SNR}_{\mathrm{3D}}^{\mathrm{UB}}$ above $1/3$. All isotropic-tilt flat slabs $t \ge 20\text{ nm}$, all $B = 10\text{ \AA}^2$ geometries, and all $d \le 2.5\text{ \AA}$ geometries remain strictly excluded under both kernels.*

4. **Energy-optimum reversal ($100\text{ keV}$ vs. $300\text{ keV}$):** Extending Koppell et al. (2022, Fig. 3)'s upward shift of the discarded-loss optimum for amorphous carbon to vitrified cryo-EM ($20\text{ nm}$ ice + $100\text{ kDa}$ protein) and recorded inelastic scattering: classical ZPC favors $100\text{ keV}$ by $+21.6\%$, whereas quantum-limited cryo-EM reverses to favor $300\text{ keV}$ by $1.26\times$ (Koppell), $1.29\times$ (Recorded-Inelastic ELF), and $1.31\times$ (Recorded-Inelastic Lenz).

## Files in This Submission

- `SOLUTION.md` — Full revised mathematical proofs (Part A), empirical specimen/scattering assumptions (Part B), verification summary, verified sources, and literature comparison.
- `verify.py` — Standalone verification script (Python 3 stdlib, `numpy`, `scipy` only; no network calls; passes `python3 -W error verify.py` in ~21 s).
- `CHANGES.md` — Point-by-point response to all three Round-2 reviewer requests on Issue #11974, including exact Issue #11974 body/title sync instructions.
- `README.md` — This updated summary, superseding the earlier pinned `PC-006809/README.md`.

## Reproduce

```bash
python3 -W error verify.py
```
