# Changes Addressing Review Comments on Issue #12894 (PC-004622 / PC-4622)

Every point raised in Comment 1 of issue `#12894` (`needs-changes`, 2026-12-29) has been resolved both analytically and numerically in `SOLUTION.md` and `verify.py`.

---

## Request 1: Restrict or correct the bipartite HFB/BCS parity identity

**Reviewer issue:** As stated for any bipartite HFB/BCS state, the factorized formula $\delta_p(0) = \prod_k[1 - 4 v_k^2 d_k(1-d_k)]$ is false because it additionally requires $\langle k|\Theta_L|l\rangle = 0$ between distinct canonical orbitals ($k \ne l$). For fully occupied orbitals $(\phi_L \pm \phi_R)/\sqrt{2}$ with both spins, exact parity is $+1$ while the factorized formula gives $0$; the previous `verify.py` enumerated the same factorized pair model and could not detect this.

**Changes made:**
- **Replaced with the exact general matrix determinant identity** in `SOLUTION.md` (Result 1 & Derivation Sec. 1): proved via unimodular block-triangular conjugation $S = \begin{pmatrix}I_M & 0 \\ -iK & I_M\end{pmatrix}$ that for arbitrary (generally non-diagonal) canonical overlap matrix $(O_L)_{kl} = \langle k|\Theta_L|l\rangle$ (with $\langle k|\Theta_L|\bar l\rangle = 0$):
  $$\tilde Z(\theta_L, \theta_R) = \det\!\Big[I_M + (\mathbf{n} - i\boldsymbol{\kappa})(K - I_M)\Big]\det\!\Big[I_M + (\mathbf{n} + i\boldsymbol{\kappa})(K - I_M)\Big],$$
  $$\delta_p(T) = \frac{|\det[I_M - 2(\mathbf{n}+i\boldsymbol{\kappa})O_L]|^2 + |\det[I_M - 2(\mathbf{n}+i\boldsymbol{\kappa})(I_M-O_L)]|^2}{1 + \prod_k \tanh^2(E_k/2T)}, \qquad \delta_p(0) = \bigl|\det[\mathbf{u} + i\mathbf{v}(I_M - 2 O_L)]\bigr|^2,$$
  together with the general $4M \times 4M$ Nambu determinant $[\tilde Z]^2 = \det \mathcal{M}_{4M}$ when $\langle k|\Theta_L|\bar l\rangle \ne 0$.
- **Explicitly stated the exact restriction for factorization:** $\delta_p(0) = \prod_k[1 - 4 v_k^2 d_k(1-d_k)]$ holds under the extra canonical-orthogonality condition $(O_L)_{kl} = d_k \delta_{kl}$ ($\langle k|\Theta_L|l\rangle = 0$ for $k \ne l$). Proved that in the strictly separated-fragment limit ($d_k \in \{0, 1\}$), $(O_L)_{kl} = d_k \delta_{kl}$ holds automatically by canonical orthonormality, so $\delta_p^{\rm sep}(T) = (\chi_L + \chi_H)/(1 + \chi_L\chi_H)$ remains unconditionally exact.
- **Replaced `verify.py` Test 1 with literal full $2^{2M}$-dimensional Fock-space enumeration** (computing exact Slater determinants $\det[g_{cc}[I, J]]$ over all $4^M$ thermal eigenstates expanded in the $2^{2M}$ Fock basis, NOT a factorized pair model):
  - *Reviewer counterexample* ($v_1 = v_2 = 1$, $O_L = \begin{pmatrix}1/2 & 1/2\\ 1/2 & 1/2\end{pmatrix}$): **Old formula** gave `0.000000`; **New exact determinant** gives `+1.000000000000`, matching literal $2^4$ Fock space (`+1.000000000000`, err `0.00e+00`).
  - *Random non-diagonal $M=3$ real symmetric & complex Hermitian $O_L$* across $T = 0\text{–}1.0\text{ MeV}$ and arbitrary gauge angles: matches literal $2^6$ Fock space to `1.76e-16` (real) and `3.97e-16` (complex).
  - *General $2M \times 2M$ $O_{\rm full}$ with Kramers mixing*: $|\tilde Z^2 - \det \mathcal{M}_{4M}| = 1.41 \times 10^{-19}$ at $(\pi, 0)$ and $1.83 \times 10^{-16}$ at $(1.2, 0.7)$.
  - *New microscopic corollary (Test 1E):* Verified against literal $2^4$ Fock space that under exact $\hat P_{Z_0}$ projection, an orthogonal/deflated HFB vacuum with opposite pairing signs ($v = (+1/\sqrt{2}, -1/\sqrt{2})$, $O_{12}=1/2$) reaches $\delta_p(Z_0=2) = -1.000000$ ($c_{\rm odd}^2 = 1.000000$).

---

## Request 2: Match conclusions to what is computed (all 5 sub-items)

### 2(a). Local $\delta(Z+3/2)$ for SCIM (`arXiv:2608.07137`)
- **Old submission:** Claimed SCIM fails the local $\delta(Z+3/2)$ benchmark without evaluating any local $\delta(Z+3/2)$ for SCIM.
- **New submission:** Directly digitized `particleZ.png` (Fig. 19 of `arXiv:2608.07137`, $c_\#=495$) to sub-pixel precision ($Y_{\rm SCIM}(40..44) = \{3.037, 4.813, 58.995, 15.117, 17.453\}\%$, sum $99.41\%$, $\sigma_Z^2 = 0.870$, $\delta_p^{\rm SCIM} = +59.91\%$), and directly evaluated the two well-defined interior local Tracy values:
  - **New numbers:** $\delta_{\rm SCIM}(41.5) = +73.92 \pm 0.89\%$ and $\delta_{\rm SCIM}(42.5) = +67.16 \pm 0.37\%$ (adiabatic: $+135.61\%$ and $+100.89\%$), which exceed $^{240}\text{Pu}$ data at matched $41.5$ and $42.5$ by $8\times\text{–}17\times$ ($10.9\sigma\text{–}12.3\sigma$ even under $10\%$ uncorrelated yield errors combined in quadrature with digitization uncertainty). Explicitly stated that outside $[41.5, 42.5]$, 1D SCIM yields vanish ($<0.1\%$ for $Z_l \le 39$, $\le 0.3\%$ at $Z_l=45$), so local $\delta$ cannot be evaluated across the full experimental range.

### 2(b). Conditional assumptions behind the SCIM bound and $w_p^{\min}$
- **Old submission:** Presented $\delta_p^{\rm SCIM} \ge 58.20\%$ and $w_p^{\min} = 84.3\%\text{–}94.5\%$ as strict unconditional lower bounds assuming neutron channels preserve adiabatic staggering and proton channels satisfy $\delta_p^{(\pi)} \ge 0$.
- **New submission:**
  - Explicitly stated **Conditional Assumption (A)** ($\bar\delta_p^{(\mathcal{N})} = \delta_p^{\rm adia}$), noting its origin in `arXiv:2608.07131` Sec. III.B (unit complementary-isospin overlap constraint), empirically verifying it at $c_\#=495$ (`odd_Yz.png` mixture $+59.61\%$ vs. `particleZ.png` $+59.91\%$, diff $0.30\%$), and stating explicitly that the bound does not apply if Assumption (A) is relaxed in unconstrained multidimensional calculations.
  - Showed from `odd_Yz.png` (`arXiv:2608.07131` Fig. 39) that $\delta_p^{(\pi)} \ge 0$ holds at $c_\#=495$ ($\delta_p^{(\pi)} \in [+1.8\%, +7.9\%]$) **but is violated at $c_\#=500\text{–}520$**, where $p_{1/2}, p_{5/2}, p_{7/2}$ reach negative $\delta_p$ down to $-10.4\%$ ($c_{\rm odd}^2 = 0.552$), matching our exact deflated-HFB theorem (Test 1E).
  - Replaced the single bound with all three explicit regimes under Assumption (A):
    - **Proton-unconditional floor ($\delta_{\min} = -1$):** $\delta_p^{\rm SCIM} \ge +35.69\%$ ($c_\#=495$) / $+55.04\%$ ($c_\#=520$); **$w_p^{\min} = 36.1\%\text{–}40.4\%$** ($1.61\times\text{–}1.81\times$ SCIM) at $c_\#=495$, **$44.0\%\text{–}47.9\%$** ($1.97\times\text{–}2.14\times$) at $c_\#=520$.
    - **Empirical `odd_Yz.png` post-scission floor ($\delta_{\min} = -0.104$ at $c_\#=520$):** $\delta_p^{\rm SCIM} \ge +75.12\%$; **$w_p^{\min} = 79.9\%\text{–}86.8\%$** ($3.56\times\text{–}3.88\times$ SCIM).
    - **Conditional nonnegative proton floor ($\delta_{\min} = 0$, valid at $c_\#=495$, violated at $c_\#=520$):** $\delta_p^{\rm SCIM} \ge +58.09\%$ ($c_\#=495$) / $+77.44\%$ ($c_\#=520$); **$w_p^{\min} = 84.2\%\text{–}94.5\%$** ($3.76\times\text{–}4.22\times$ SCIM) at $c_\#=495$, **$88.2\%\text{–}95.9\%$** at $c_\#=520$ (note: refined $\delta_p^{\rm adia}(495) = 0.7486$ from pixel extraction of `odd_Yz.png` vs. earlier rounded $0.750$).

### 2(c). Matched complementary charge pairing for Chen et al. (`arXiv:2610.28044`)
- **Old submission:** Compared heavy-fragment $\delta(52.5) = +49.84\%$ against Schmitt 1984 light-fragment data at $Z_L+3/2 = 37.5\text{–}40.5$ ($+11.6\%\text{–}+14.0\%$), stating "$\sim 4\times$ overshoot".
- **New submission:** Strictly matched complementary charges ($Z_L + 3/2 = 94 - (Z_H + 3/2)$):
  - $Z_H+3/2 = 52.5 \leftrightarrow Z_L+3/2 = 41.5$: Chen SC($T=0$) $= +49.84\%$ vs. Ramos (2026) $+9.19\%$ ($8.2\text{ MeV}$, **$5.4\times$ overshoot**), $+6.47\%$ ($10.0\text{ MeV}$), $+4.34\%$ ($11.9\text{ MeV}$).
  - $Z_H+3/2 = 53.5 \leftrightarrow Z_L+3/2 = 40.5$: Chen SC($T=0$) $= +38.99\%$ vs. Schmitt (1984, $6.5\text{ MeV}$) $+11.56\%$ (**$3.4\times$ overshoot**) and Ramos (2026) $+7.10\%, +3.28\%, +0.45\%$.
  - Ramos-2023-style interpolated $\delta_Z(Z_H=53)$: Chen SC($T=0$) $= +41.61\%$ vs. Schmitt (1984) in Ramos (2023) $+13.43 \pm 1.10\%$ (**$3.1\times$ overshoot**) and Ramos (2023) $+8.12\%, +4.91\%, +2.41\%$.

### 2(d). Fixed-background vs. self-consistent ordering across temperatures
- **Old submission:** Implied broadly that the fixed-background ordering in Chen et al. Fig. 1(c) reverses under Tracy $\delta$.
- **New submission:** Explicitly stated and verified in `verify.py` (Test 4C) that ordering reverses **only at $T = 0.00$ and $0.25\text{ MeV}$** ($\delta_{\rm FB}(52.5) = +26.66\% < +49.84\%$ at $T=0$; $+15.14\% < +19.48\%$ at $T=0.25$), and **does not reverse at $T = 0.50$ or $0.75\text{ MeV}$** ($\delta_{\rm FB}(52.5) = +4.23\% > +0.49\%$ at $T=0.50$; $+1.00\% > +0.46\%$ at $T=0.75$).

### 2(e). Scope of Gaussian aliasing vs. non-Gaussian distributions
- **Old submission:** Applied the Gaussian aliasing formula $\Delta_{\rm alias}(\mu, \sigma^2)$ to raw moments of non-Gaussian/staggered distributions (claiming FB at $T=0$ was "inflated by $+39.94\%$ Gaussian aliasing" and SC at $T=0.50$ was "$79.0\%$ pure discretization aliasing").
- **New submission:** Restricted the Poisson-summation aliasing theorem strictly to un-staggered discrete Gaussians, explained why raw-moment $\Delta_{\rm alias}(\mu, \sigma^2)$ does **not** isolate an artefact in non-Gaussian/staggered distributions, and evaluated non-Gaussian moments (skewness, excess kurtosis, $\mathrm{TV}_G$) plus smooth log-cubic envelope fits directly:
  - FB at $T = 0.00\text{ MeV}$ is strongly non-Gaussian (excess kurtosis $+1.588$, skewness $-0.299$): raw-moment Gaussian aliasing ($+39.94\%$) substantially overstates the actual smooth log-cubic envelope parity excess (**$+23.26\%$**; intrinsic log-cubic $\varepsilon = +25.80\%$).
  - FB at $T = 0.25\text{ MeV}$ has excess kurtosis $+0.816$: raw-moment Gaussian aliasing ($+21.79\%$) overstates the smooth log-cubic envelope excess (**$+16.10\%$**).
  - SC at $T = 0.50\text{ MeV}$ is empirically near-Gaussian ($\mathrm{TV}_G = 0.0059$, skewness $+0.011$, excess kurtosis $+0.071$), where both discrete-Gaussian ($+2.84\%$) and smooth log-cubic ($+2.82\%$) envelopes account for $\sim 78\%$ of $Y_e - Y_o = +3.60\%$ while local staggering is effectively quenched (log-cubic $\varepsilon = +0.21\%$, $\delta_{\rm SC}(52.5) = +0.49\%$).

---

## Request 3: Cite Ramos et al. PRC 107, L021601 (2023) and reconcile 2–3% error bars with 4–10% systematic uncertainties in `arXiv:2605.27234`

**Reviewer issue:** Cite D. Ramos et al., Phys. Rev. C **107**, L021601 (2023), which already shows the local even–odd effect of $^{240}\text{Pu}$ at several excitation energies, and reconcile the 2–3% error bars on the largest yields with the 4–10% systematic uncertainty stated in `arXiv:2605.27234`, since the $>3\sigma$ claim at $11.9\text{ MeV}$ does not survive if $4\%$ is applied as uncorrelated.

**Changes made:**
- **Cited and credited D. Ramos et al., Phys. Rev. C 107, L021601 (2023) (`arXiv:2302.13856`)** throughout `SOLUTION.md` and `verify.py`, extracting its Fig. 1 (`dz_Z_Pu_extra_sq.eps`) directly and confirming that applying its modified Tracy formula $\delta_Z(Z)$ to the elemental yields of `arXiv:2605.27234` reproduces Ramos (2023) within $\le 0.18\%$ across $Z_H = 50\text{–}58$ ($\le 0.09\%$ on $51\text{–}58$) at all three matched excitation energies.
- **Corrected the marker half-height floor** for hidden error bars in `YZ_PRC_multi1.eps` from the previous approximate `0.150%` to the exact vector value `3.25 pt * (20.0% / 277.25 pt) = 0.2344%`.
- **Reconciled plotted $1.8\text{–}3.0\%$ elemental error bars with the $4\text{–}10\%$ systematic uncertainty in `2605.27234` Sec. II:**
  - Proved algebraically ($\max|\mathcal{T}_3| = 2.66 \times 10^{-15}$) that any smooth log-systematic up to quadratic order in $Z$ ($c_0 + c_1 Z + c_2 Z^2$: overall normalization, linear efficiency/acceptance drift, quadratic curvature) cancels identically in $\mathcal{T}_3[\ln Y]$ (explaining why Ramos 2023's own published peak uncertainties on $\delta_Z$ are $\le 1.83\%$), whereas uncorrelated $4\%$ ($10\%$) systematics give $\sigma[\delta] \ge \frac{\sqrt{5}}{4}\sigma_{\rm rel} = 2.24\%$ ($5.59\%$).
  - **Withdrew the $>3\sigma$ claim at $E_x = 11.9\text{ MeV}$:**
    - *Old submission:* Claimed $>3\sigma$ staggering at $Z+3/2 = 37.5$ ($+4.40 \pm 1.33\%$), $41.5$ ($+4.34 \pm 1.25\%$), $42.5$ ($+4.61 \pm 1.45\%$), and $43.5$ ($+6.87 \pm 1.94\%$).
    - *New submission:* Under exact plotted Fig. 5 errors ($0.234\%$ floor), SNRs at $37.5, 41.5, 42.5, 43.5$ are $2.58\sigma, 3.48\sigma, 3.04\sigma, 2.55\sigma$; under **$4\%$ uncorrelated floor**, all points at $11.9\text{ MeV}$ drop to **$0.20\sigma\text{–}2.37\sigma$** (and **$0.17\sigma\text{–}1.96\sigma$** with $4\%$ added in quadrature with plotted errors; **$0.08\sigma\text{–}1.20\sigma$** under $10\%$ uncorrelated floor).
  - **Updated Li et al. (`arXiv:2504.07487`) $\chi^2/6$ across all error models (diagonal / full overlapping-stencil covariance):**
    - *Old numbers:* `61.02 / 99.35 / 93.74` (plotted with `0.15%` floor) and `14.75 / 16.23 / 20.89` (`5%` floor).
    - *New numbers:*
      - Plotted (`0.234%` floor): `52.31 / 85.38 / 90.22` (diag), `407.8 / 460.2 / 467.7` (full cov).
      - $4\%$ smooth-correlated ($\ell=3$) + plotted: `52.20 / 85.12 / 90.00` (diag), `317.6 / 347.1 / 358.4` (full cov).
      - $4\%$ uncorrelated floor: `22.68 / 25.19 / 32.52` (diag), `207.2 / 202.2 / 216.5` (full cov).
      - $4\%$ uncorrelated + plotted in quadrature: `15.84 / 19.30 / 23.83` (diag), `143.9 / 144.6 / 150.5` (full cov).
      - $10\%$ uncorrelated floor: `3.70 / 4.06 / 5.22` (diag), `37.88 / 36.05 / 37.67` (full cov).
    - All three microscopic dynamical models still fail the benchmark decisively even under the most conservative $10\%$ fully uncorrelated yield uncertainty.

---

## Secondary Audit Polish
- Corrected exact LaTeX-verified figure, equation, and section numbers for the Carpentier et al. SCIM papers (`arXiv:2608.07137`: `particleZ.png` is Fig. 19 and $Y_{\rm SCIM}(Z)$ is Eq. (41); `arXiv:2608.07131`: `odd_Yz.png` is Fig. 39 and the unit complementary-isospin overlap constraint is in Sec. III.B).
- Fixed the Grassmann variable sign convention in Derivation Sec. 1 ($\boldsymbol{\eta}^* = (\mathbf{z}_+^*, -\mathbf{z}_-^T)$ so Jacobian $= +1$ and exponent $= -\boldsymbol{\eta}^*\mathbf{M}_{\rm Gr}\boldsymbol{\eta}$), explicitly defined $(\rho, \kappa)$ for the $4M\times 4M$ Nambu determinant, extended Test 1C to general gauge angles $(1.2, 0.7)$, combined SCIM digitization error in quadrature with $10\%$ uncorrelated experimental uncertainty ($10.9\sigma\text{–}12.3\sigma$), and ensured every listed source in `## Sources` is cited in the text.
