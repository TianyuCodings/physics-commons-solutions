# Revision Summary (Changes Addressing Review Comments on Issue #11863)

All three reviewer requests from issue `#11863` have been addressed by withdrawing erroneous claims, fixing the orbital-fluctuation index algebra, recomputing all spectroscopic diagnostics directly from the actual computed RPA gap eigenvectors at consistent parameters, mapping the fine-$Z_{xy}$ phase diagram on both $N_k = 40$ and $N_k = 48$ grids, and verifying every reported number inside the self-contained script `verify.py`.

---

## Request 1: Withdraw or correct the "exact inter-pocket sign theorem" for $B_{1g}$ orbital fluctuations

**What was wrong in the previous submission:**
- The previous `SOLUTION.md` (Sec. 3 of Derivation and Result #3) claimed an *"exact inter-pocket sign theorem"* asserting that pure $B_{1g}$ ferro-orbital nematic fluctuations ($O_{x^2-y^2} = n_{xz} - n_{yz}$) generate repulsive inter-pocket scattering between $X\,d_{yz}$ and $Y\,d_{xz}$ pairs and *"strictly suppress sign-preserving $s_{++}$ for every $g_{B_{1g}} > 0$."* It also claimed broadly that RPA-level orbital fluctuations never produce $A_{1g}$/$s_{++}$ in electron-only $\mathrm{FeSe}$.
- As the reviewer correctly noted, this confused the particle-hole indices $(p,q; s,t)$ with the particle-particle pair indices $(p,t; q,s)$ under $\Gamma_s^{\mathrm{pp}}(p,t; q,s) = \Gamma_s^{\mathrm{ph}}(p,q; s,t)$.

**How it was addressed:**
1. **Withdrawn claims**: Removed the *"exact inter-pocket sign theorem"*, the claim that $s_{++}$ is strictly suppressed for every $g_{B_{1g}} > 0$, and the blanket claim that RPA orbital fluctuations never yield $A_{1g}$ in electron-only $\mathrm{FeSe}$.
2. **Corrected algebra & numerical audit (`verify.py` Module 3d)**:
   - Derived the true particle-hole-to-particle-particle index selection rule: orbital-diagonal $O_{x^2-y^2} = n_{xz}-n_{yz}$ ($p=q, s=t$) has **zero direct coupling** to inter-pocket intra-orbital pair scattering $(yz,yz) \to (xz,xz)$ (which requires $p=t=xz, q=s=yz$, i.e. $p \neq q$). Instead it generates attractive intra-orbital pair scattering $\delta\Gamma_s^{\mathrm{pp}}(xz,xz; xz,xz) < 0$ and repulsive diagonal scattering of *inter-orbital* pairs $\delta\Gamma_s^{\mathrm{pp}}(xz,yz; xz,yz) > 0$.
   - Verified quantitatively in Wannier90 $\mathrm{FeSe}$ ($Z=1$, $\alpha_S=0.88$, $J/U=0.10$):
     - At $g_{B_{1g}} = 0.15$ ($\alpha_C = 0.973$), $\max|\delta\Gamma_s^{\mathrm{pp}}(xz,xz; yz,yz)| = 3.63 \times 10^{-6}\,$eV (identically $0.00$ at $\mathbf{q}=(\pi,\pi)$), whereas $\max|\delta\Gamma_s^{\mathrm{pp}}(xz,xz; xz,xz)| = 6.765\,$eV ($\delta\Gamma(0) = -0.891$) and $\max|\delta\Gamma_s^{\mathrm{pp}}(xz,yz; xz,yz)| = 6.502\,$eV ($\delta\Gamma(0) = +0.891$).
     - The uniform $s_{++}$ Rayleigh quotient **increases** from `-0.3664` ($g=0$) to `-0.2566` ($g=0.15$, $\alpha_C=0.973$) and `-0.2266` ($g=0.155$, $\alpha_C=0.996$)—more than $\mathrm{RQ}(d)$ rises (`+0.0734 -> +0.0900 -> +0.0837`).
     - Stated accurately as a **numerical** observation only: $d(B_{1g})$ remains leading up to $\alpha_C = 0.973$ ($\lambda_d = 0.0924$, $\lambda_{A_{1g}} = 0.0008$) and $\alpha_C = 0.996$ ($\lambda_d = 0.0921$, $\lambda_{A_{1g}} = 0.0011$) because $s_{++}$ starts deeply repulsive under Hubbard/spin repulsion.
   - Extended the audit to **$E_g$**, orbital-off-diagonal **$B_{2g}$** ($O_{xy} = d_{xz}^\dagger d_{yz} + \mathrm{h.c.}$), and combined $B_{1g}+B_{2g}+E_g$ (`ALL`):
     - Pure $E_g$ ($\mathbf{q}_C = (0,0)$) boosts $d(B_{1g})$ to `0.3070` ($g=0.20, \alpha_C=0.941$) and `0.4957` ($g=0.21, \alpha_C=0.972$) while raising a subleading nodeless $s_{++}$ mode to `+0.1409` (range `[+0.59, +1.00]`, $\mathrm{RQ}(s_{++})=+0.1358$).
     - Pure $B_{2g}$ ($O_{xy}$) **does** directly mediate attractive $(yz,yz)\to(xz,xz)$ scattering ($\delta\Gamma^{\mathrm{pp}}_{xz,xz; yz,yz}(\pi,\pi) = -4.59\,$eV at $g=0.15$, $\alpha_C=0.973$), suppressing $d(B_{1g})$ (`0.0804 -> 0.0159`) and flipping the leading state to $A_{1g}$ (`+0.1496`) above $\alpha_C \approx 0.93$; combined `ALL` yields $A_{1g} = +0.3301$ (nearly nodeless, `[-0.10, +1.00]`, $\mathrm{RQ}(s_{++}) = +0.1945$) at $g=0.15$ ($\alpha_C=0.985$).
   - Verified and added Kontani & Onari (2010) [`arXiv:0912.1975`] to `Sources`.

---

## Request 2: Recompute INS and STS spectroscopy with actual computed gap eigenvectors at consistent parameters

**What was wrong in the previous submission:**
- Module 4 of the previous `verify.py` used hand-written model gaps ($\frac{1}{2}(\cos k_x - \cos k_y)$ and a radial $\tanh$ ansatz for $\mathrm{FeSe}$; fixed $+1, 0, -0.85$ pocket constants for $\mathrm{KFe_2As_2}$, whereas the computed $\varepsilon$ gap was $-0.55$) and inconsistent parameters ($\alpha_S = 0.95$ in $\mathrm{FeSe}$; $Z_{xy} = 0.20, \alpha_S^{\mathrm{loc}} = 0.94$ in $\mathrm{KFe_2As_2}$ vs. $Z_{xy} = 0.60, \alpha_S = 0.90$ in the gap table).
- In addition, our convergence audit of the previous bare-bandwidth $\mathrm{KFe_2As_2}$ Module 4c ($N_k = 400$, $\Delta_0 = 1\,$meV, $\eta = 0.10\,$meV, where $v_F \Delta k \sim 15\,$meV $\gg \eta$) revealed that the old `10.17x` (`s_pm`), `14.90x` (`B1g`), and `0.96x` (`B2g`) peak ratios were discrete-mesh $1/N_k^2$ artifacts (`Nk=400 -> 800`: hand-written `s_pm` collapses `10.17x -> 0.95x`, `im_pk = 0.0722 -> 0.0193`, while hand-written `B2g` jumps `0.96x -> 19.10x`!).

**How it was addressed (`verify.py` Modules 1 & 4):**
1. **Electron-only $\mathrm{FeSe}$ (exact $10\times 10$ SOC BCS–RPA INS & actual-DOS Hlobil STS)**:
   - Implemented the exact $10\times 10$ Kramers-block dynamical BCS–RPA susceptibility at $\mathbf{Q}_M = (\pi, \pi)$ (verified against the 1-Fe 5-orbital BCS bubble at $\lambda_{\mathrm{SOC}}=0$ to `6.66e-16` in Module 1) and evaluated it directly on the **actual computed Module 3 eigenvectors** (`ba_s_pm` #1 and `d(B1g)` #2, $\tilde{\lambda}_{\mathrm{SOC}}=20\,$meV, `KreiselZ`) at the **consistent gap-equation coupling** $U = 0.6238\,$eV ($\alpha_S = 0.90$, converged across $N_k = 160$ and $N_k = 240$), plus side-by-side comparisons at $\alpha_S = 0.95$, RMS-matched normalization, and 1-Fe $\lambda_{\mathrm{SOC}}=0$.
   - **Old vs. New ($\mathrm{FeSe}$, $N_k=240$, consistent $\alpha_S=0.90$):**
     - INS `d(B1g)`: old hand-written `cos kx - cos ky` ($\alpha_S=0.95$) `2.54x @ 27.0 meV`, `sub_wt = 0.526` $\longrightarrow$ **new actual $10\times 10$ eigenvector ($\alpha_S=0.90$)**: no sharp sub-$2\Delta_{\max}$ pole (`0.76x @ 27.0 meV`, global peak `36.0 meV`; at $\alpha_S=0.95$: `0.97x`), **`sub_wt = 0.651`** (`36x` $s_{++}$).
     - INS `ba_s_pm`: old hand-written $\tanh$ ($\alpha_S=0.95$) `0.41x @ 27.0 meV`, `sub_wt = 0.287` $\longrightarrow$ **new actual $10\times 10$ eigenvector ($\alpha_S=0.90$)**: no sharp pole (`0.56x @ 27.0 meV`, global peak `35.0 meV`; at $\alpha_S=0.95$: `0.70x`), **`sub_wt = 0.504`** (`28x` $s_{++}$).
     - INS assumed uniform `s_++` (also identical on the electron FS to plain $\Delta_X=+\Delta_Y$ incipient $s_\pm$): old `sub_wt = 0.014` (`0.004` at $0.25\eta_N$) $\longrightarrow$ **new $10\times 10$ ($\alpha_S=0.90$)**: `0.03x`, **`sub_wt = 0.018`** (`0.005` at $0.25\eta_N$).
     - Hlobil inelastic STS (now using **both** the actual BCS–RPA $\chi''(\omega)$ **and** the actual anisotropic BCS DOS $\rho(\omega)$ of each eigenvector): old isotropic-Dynes / hand-written-gap slopes `75.02` (`d`), `14.90` (`ba_s_pm`), `2.14` (`s_++`) $\longrightarrow$ **new actual-eigenvector slopes ($\alpha_S=0.90$)**: **`23.99`** (`d(B1g)`, $12.4\times$ $s_{++}$), **`18.49`** (`ba_s_pm`, $9.6\times$ $s_{++}$), **`1.93`** (`s_++`). At $\alpha_S=0.95$: `24.63`, `19.23`, `2.28`.
     - Narrowed conclusion: gap anisotropy smears the pair-breaking edge and removes the sharp $>2\times$ sub-$2\Delta_{\max}$ pole and the artificial $5\times$ STS contrast between `d(B1g)` and `ba_s_pm`; both sign-changing states remain strongly separated from uniform $s_{++}$ / plain $\Delta_X=+\Delta_Y$ incipient $s_\pm$, while TAR (`0.00` vs. `0.46` vs. `1.00`) provides the cleaner separation between `d(B1g)` and `ba_s_pm`.
2. **Hole-only $\mathrm{KFe_2As_2}$ model INS ($\mathbf{Q}=(0.58\pi, 0)$)**:
   - **Withdrawn claims**: Withdrew the old `10.17x` (`s_pm`), `14.90x` (`B1g`), and `0.96x` ("no resonance" ruling out `B2g`) claims, explicitly auditing the $N_k=400 \to 800$ mesh artifact in Module 4c(i).
   - **Recomputed continuum-converged INS (`verify.py` Module 4c(ii))**: Using uniform mass rescaling $z_m = 8$ ($\Delta_0 = 1.0\,$meV, $E_F^\varepsilon = 1.59\,$meV, $\eta = 0.25\,$meV) converged across $N_k = 400$ and $N_k = 600$ (sub-$2\Delta$ weights agreed to $<0.015$) with **actual computed Module 2 eigenvectors** at **consistent gap-equation couplings** ($\alpha_S = 0.90$):
     - `Z_xy=0.90` bare ($U=0.9878\,$eV, $N_k=600$): `s_pm(GM)` `0.98x` (`sub_wt=0.979`), `B1g` `0.97x` (`0.972`), `B2g` `0.80x` (`0.511`), vs. assumed `s_++` `0.20x` (`0.171`; `0.044` at $0.25\eta_N$).
     - `Z_xy=0.55, Z_x2y2=0.60` bare ($U=1.1041\,$eV, $N_k=600$): `s_pm(GM)` `0.85x` (`sub_wt=0.793`), `B1g` `0.92x` (`0.885`), `B2g` `1.10x` (`0.944`), vs. `s_++` `0.31x` (`0.288`; `0.073` at $0.25\eta_N$).
     - `Z_xy=0.60, boost=4.0` ($U=1.0566\,$eV, $N_k=600$): `s_pm(GM)` `0.79x` (`sub_wt=0.760`), `B1g` `0.85x` (`0.834`), `B2g` `1.02x` (`1.005`), vs. `s_++` `0.36x` (`0.344`; `0.087` at $0.25\eta_N$).
   - **Revised conclusion**: At consistent $\alpha_S = 0.90$ in the rigid-shifted $\mathrm{BaFe_2As_2}$ model, none of the computed eigenvectors generates a sharp $>2\times$ spin-exciton peak at $\mathbf{Q}=(0.58\pi, 0)$ nor separates `s_pm`, `B1g`, and `B2g` (only uniform `s_++` is strongly suppressed below $2\Delta$). Reproducing Shen et al.'s (2020) sharp resonance requires a $\mathrm{KFe_2As_2}$-specific DFT+DMFT susceptibility.
   - Added Shen et al. (2020) [`arXiv:1912.07220`] and Takeuchi, Yamakawa, & Kontani (2018) [`arXiv:1805.09716`] to `Sources`.

---

## Request 3: Revise the $\mathrm{KFe_2As_2}$ phase diagram, the $\varepsilon$-boost assumption, the model identification, and the $d$ vs. $s_\pm$ claim

**What was wrong in the previous submission:**
- Scanning only $Z_{xy} \in \{1.00, 0.60, 0.40\}$ missed the bare (`boost = 1.0`) window around $Z_{xy} \approx 0.90$ where $s_\pm(\Gamma\text{--}\varepsilon)$ already leads $B_{1g}(d_{x^2-y^2})$ with zero $\varepsilon$ boost, making the claim that a heavy $\varepsilon$ DOS is *required* incorrect.
- The `eps_dos_boost` factor multiplied only the $\varepsilon$ weight in the linearized gap equation (leaving $\tilde{\chi}^0$, the vertex, and the $\alpha,\beta,\gamma$ bands unrenormalized, whereas Wu et al., 2024 Table S1 report strong mass renormalization across *all* four bands: $\gamma_{\mathrm{exp}}/\gamma_{\mathrm{DFT}} = 4.35\times$ on $\alpha$, $4.56\times$ on $\beta$, $8.12\times$ on $\gamma$, and $8.86\times$ on $\varepsilon$).
- The Hamiltonian was referred to as a $\mathrm{KFe_2As_2}$ model rather than explicitly as Graser et al.'s (2010) $\mathrm{BaFe_2As_2}$ tight-binding model with a rigid chemical-potential shift, and the claim to "resolve" $d$-wave vs. nodal $s_\pm$ in $\mathrm{KFe_2As_2}$ was overstated.

**How it was addressed (`verify.py` Module 2 & `SOLUTION.md`):**
1. **Model identification**: Explicitly identified the Hamiltonian throughout as **Graser et al.'s (2010) 3D DFT tight-binding Hamiltonian for $\mathrm{BaFe_2As_2}$ at $k_z = 0$ with a rigid chemical-potential shift $\mu = -0.28\,$eV** (noting its bare $\varepsilon$-pocket DOS fraction of $13.0\%$ vs. $36.1\%$ DFT / $45.3\%$ experimental in Wu et al., 2024 for $\mathrm{KFe_2As_2}$).
2. **Fine $Z_{xy}$ scan on $N_k = 40$ and $N_k = 48$ with zero $\varepsilon$ boost (`boost = 1.0`)**:
   - Replaced the coarse 3-point grid with a 14-point scan ($Z_{xy} \in [0.20, 1.00]$ at $N_k = 40$) cross-checked on 9 points at $N_k = 48$.
   - Established the true **non-monotonic** bare phase sequence:
     $$B_{2g}(d_{xy})\;(Z_{xy} \gtrsim 0.94) \;\longrightarrow\; s_\pm(\Gamma\text{--}\varepsilon)\;(Z_{xy} \approx 0.85\text{--}0.92\;[N_k=40],\;0.88\text{--}0.94\;[N_k=48]) \;\longrightarrow\; B_{1g}(d_{x^2-y^2})\;(Z_{xy} \lesssim 0.82\text{--}0.85).$$
   - Confirmed the reviewer's exact point: at $Z_{xy} = 0.90$ with zero $\varepsilon$ boost, $s_\pm(\Gamma\text{--}\varepsilon)$ leads $B_{1g}$ by $+3.1\%$ at $N_k=40$ (`0.3031` vs. `0.2939`) and $+1.0\%$ at $N_k=48$ (`0.3166` vs. `0.3136`), withdrawing the claim that a heavy $\varepsilon$ DOS is needed.
3. **Consistent 5-orbital OS-RPA & transparent presentation of FS-only assumptions**:
   - Added a **consistent 5-orbital OS-RPA test** varying $(Z_{xy}, Z_{x^2-y^2})$ simultaneously in both $\tilde{\chi}^0$ and the vertex (zero FS-only boost): at $Z_{x^2-y^2}=0.60$, $s_\pm(\Gamma\text{--}\varepsilon)$ leads $B_{1g}$ across $Z_{xy} \in [0.40, 0.70]$ on both $N_k=40$ and $N_k=48$ (e.g. $Z_{xy}=0.70$: `0.3235` vs. `0.2843` at $N_k=40$, `0.3250` vs. `0.2897` at $N_k=48$).
   - Explicitly labeled both `eps_dos_boost` (`2.0, 4.0`) and all-band rescalings (`Wu-all-Sommerfeld`: $\alpha:7.9\%, \beta:15.0\%, \gamma:31.8\%, \varepsilon:45.3\%$; `Wu-all-rel-m*`: $1:1.05:1.87:2.04$) as **uncontrolled phenomenological FS-only assumptions** that do not renormalize $\tilde{\chi}^0$ or the pairing vertex.
4. **Narrowed claim**: Withdrew the claim to "resolve" $d$-wave vs. $s_\pm$ in real $\mathrm{KFe_2As_2}$, stating plainly that within this rigid-shifted $\mathrm{BaFe_2As_2}$ model $s_\pm(\Gamma\text{--}\varepsilon)$ and $B_{1g}(d_{x^2-y^2})$ remain closely competing ($1\text{--}18\%$) and sensitive to orbital weights and band structure.

---

## Additional Verification Improvements

- Embedded all previously "offline" calculations directly inside `verify.py` so that **every** number in `SOLUTION.md` and `CHANGES.md` (including the Matsubara HWHM `126.0 meV` and `169.6 meV`, the $\mathrm{FeSe}$ cutoff scan $\Lambda_{\mathrm{sf}} \in [0.10, 0.18]\,$eV, the triplet toggle, the $J/U$ crossover, and the $N_k=48$ grid convergence checks for both $\mathrm{KFe_2As_2}$ and $\mathrm{FeSe}$) is automatically reproduced in a single run (`150.91 s`, exit `0`).
- Updated `## Comparison with known results` to record the prior submission `#11863` returned by the GitHub API query.
