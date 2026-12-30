# PC-88 (PC-000088): Physical Drivers and Lifetimes of Galactic Spiral Arms

**Problem page:** <https://openrsi.foundation/openrsi-physics/#commons/p/PC-88>  
**Issue:** <https://github.com/OpenRSI-Foundation/physics-commons/issues/11417>  
**Claim:** `partial result`  
**Canonical write-up:** [`submission/SOLUTION.md`](submission/SOLUTION.md)  
**Verification script:** [`submission/verify.py`](submission/verify.py)  
**Revision history:** [`submission/CHANGES.md`](submission/CHANGES.md)

---

## Overview & Scope of Novelty

This submission develops a single-snapshot continuity, kinematic, and chemodynamical framework for distinguishing persistent quasi-stationary spiral density waves ($\Omega_p = \mathrm{const}, \gamma = 0$), recurrent/transient dynamic or groove arms ($\gamma \equiv \partial_t\ln A \neq 0$, radially varying or overlapping $\Omega_p$), bar-driven structures, and tidally forced kinematic waves ($\Omega_p \approx \Omega - \kappa/2$), while establishing rigorous single-snapshot identifiability boundaries and observational systematics.

### Relation to Debattista, Gerhard & Sevenster (2002)

Carrying an exponential growth/damping term through the Tremaine–Weinberg continuity equation is **already established in the literature**: Debattista, Gerhard & Sevenster (2002, MNRAS 334, 355–368; [`arXiv:astro-ph/0203375`](https://arxiv.org/abs/astro-ph/0203375), Sec. 2.3, Eqs. 12–13) introduced $\mu(x,y,t) = \mu_0(\rho) + \mu_1(\rho,\psi-\Omega_p t)e^{\alpha t}$ into the 2D Milky Way (Sun-centered polar $(R, l)$) Tremaine–Weinberg equation, obtaining
$$\Omega_p R_0 \mathcal{P} + \alpha\int_0^{\infty}\int_0^{2\pi} R\,g(R)\,\mu_1\,dl\,dR = \mathcal{K} \qquad \left(f(R) = R\frac{\partial g}{\partial R}\right),$$
which requires heliocentric distances $R$ to evaluate both $f(R)$ and $g(R)$ and was therefore assessed qualitatively via $|A_1/A_0| = |\alpha|/(2\Omega_p)$.

The contributions of this submission **strictly beyond** Debattista, Gerhard & Sevenster (2002) and subsequent continuity/kinematic/chemical literature are:

1. **External-Galaxy Snapshot-Computable 1D Slit Growth Integral, Single-Mode Gauge Degeneracy, Straight-Bar Bias, and Odd-in-$y$ Radial-Drift Systematics (Theorems 1–2 & Corollaries 1–2):**
   - *Snapshot-computable 1D Volterra form (Theorem 1):* For external-galaxy parallel-slit observations with radially varying $(\Omega_p(R), \gamma(R))$ and axisymmetric radial mass flux $\langle\Sigma v_R\rangle_\phi \equiv \Sigma_0(R)u_{R,\rm eff}(R)$, writing $\delta\Sigma = \partial_\phi\mathcal{J}_\phi[\delta\Sigma]$ via the photometric azimuthal antiderivative $\mathcal{J}_\phi[\delta\Sigma]$ collapses the 2D half-plane growth integral $\pm\iint_{D_\pm(y)}\gamma(R)\delta\Sigma\,dx'\,dy'$ into the 1D straight-slit integral $-\int_{-\infty}^{\infty} x\,\gamma(R)\mathcal{J}_\phi[\delta\Sigma](x,y)\,dx$ (verified to $\le 2.95\times 10^{-15}$ relative error; DGS 2002 Eq. 13 is verified independently to $1.91\times 10^{-11}\text{–}5.16\times 10^{-10}$). Setting $\gamma = 0, u_{R,\rm eff} = 0$ confirms Meidt et al. (2008, Eq. 1) is geometrically exact and identifies the extraneous $1/\sqrt{r^2-y^2}$ Jacobian factor in Du et al. (2026, Appendix C.4) (Corollary 1).
   - *Single-mode nonparametric gauge degeneracy & Abel inversion of $J_2(R)$ (Theorem 2a):* For any single $m$-armed mode (with $u_{R,\rm eff} = 0$), every slit integral $W(y)$ depends on $(\Omega_p(R), \gamma(R))$ exclusively through one scalar radial combination $J_m(R)$ ($J_2(R) = \Omega_p(R)\sin\psi(R) + \frac{1}{2}\gamma(R)\cos\psi(R)$ for $m=2$). Adding $(f(R)\cos\psi(R), -m f(R)\sin\psi(R))$ for any radial function $f(R)$ (even $m$) leaves every slit identically invariant; thus arbitrary nonparametric radial profiles $\Omega_p(R)$ and $\gamma(R)$ cannot both be recovered from a single snapshot (discretized 2-field Volterra rank $\le N_r$, $\sigma_{N_r+1}/\sigma_1 = 8.85\times 10^{-17}$). Only $J_2(R)$ is nonparametrically recoverable (via closed-form Abel inversion, RMS relative error $1.38\times 10^{-3}$).
   - *Straight-bar bias law vs. parametric wound-spiral identifiability (Theorem 2b):* Simultaneous single-snapshot recovery of $(\Omega_p, \gamma)$ requires stated finite-dimensional parametric assumptions intersecting the gauge nullspace trivially. For any straight $m$-fold bar ($\psi = -m\phi_b = \mathrm{const}$), even constant $(\Omega_p, \gamma)$ is strictly unidentifiable from parallel TW slits: $Q(y) = -\frac{\cot(m\phi_b)}{m}P(y)$ (even $m$), producing a zero-residual classic TW line with biased slope $\Omega_p^{\rm TW} = \Omega_p - \frac{\gamma}{m}\cot(m\phi_b)$ (immune to $\gamma$ at $\phi_b=45^\circ$ for $m=2$, artificially elevated at $45^\circ < \phi_b < 90^\circ$). For wound spirals ($\psi'(R) \neq 0$), constant and low-order polynomial $(\Omega_p, \gamma)$ models are identifiable without regularization ($\kappa_F = 1.07, 3.01, 3.61$ for $p = 2, 3, 4$ at $m=2, \alpha=20^\circ$).
   - *Axisymmetric radial mass drift $u_R(R)$ parity, bias, and bounds (Corollary 2):* An axisymmetric radial velocity $u_R(R)$ adds $u_R(R)y/R$ to $v_y$, generating an **odd-in-$y$** flux $W_{\rm drift,0}(y) + \delta W_{\rm drift,1}(y)$ with the **same parity** as $P(y)$ and $Q(y)$ for $m=2$ (and all even $m$). Unmodeled radial drift biases both $\Omega_p$ and $\gamma$ (e.g., $u_R = -5\ \mathrm{km\,s^{-1}}$ induces $\Delta\Omega_p = -1.30\text{ to }-4.26$ and $\Delta\gamma = +34.24\text{ to }+38.80\ \mathrm{km\,s^{-1}\,kpc^{-1}}$ in 2p fits from $W_{\rm drift,0}$ alone). The 3-parameter estimator $W = \Omega_p P + \gamma Q + \beta_{\rm axi} S_{\rm PA}$ absorbs both PA error (cutting $\Omega_p$ scatter $2.1\text{–}13.2\times$ when $u_R=0$) and proportional radial drift $u_R \propto V_c$, while arbitrary radially varying $u_R(R)$ remains bounded by $L^\infty$ sensitivity-kernel inequalities ($|\Delta\Omega_p| \le 4.435\text{–}4.441\,u_{\max}$, $|\Delta\gamma| \le 7.801\text{–}9.360\,u_{\max}$ on our fiducial disk) and must be modeled or independently bounded.

2. **Two-Mode Interference Kinematics on FIRE-2 & PHANGS-ALMA (Theorem 3):**
   - Exact out-of-range phase fraction $\frac{1}{\pi}\arccos r$, threshold duty cycle, and beating growth rates applied to 68 FIRE-2 $m=2$ episodes (Quinn et al. 2026, Table 2; 83 overlapping pairs: median $T_{\rm beat} = 245$ Myr, 33/83 pairs with $\Omega_p^{\rm eff} > \Omega_c(R_{\rm mid})$, comprising 25/83 already super-corotating in one mode plus 8/83 purely beating-induced, and 32/83 purely beating-induced retrograde pairs) and forward-modeled against 24 PHANGS-ALMA galaxies (Querejeta et al. 2025, Table A.1).
   - *Explicit caveat:* FIRE-2 $m=2$ mode-pair statistics do **not** establish the mechanism of the super-rotating spirals reported in TNG50 by Du et al. (2026; dominant-$m=3$ ID 477328 and tidally disturbed dominant-$m=1$ ID 117254); whether beating operates in non-tidal TNG50 spirals remains an untested conjecture.

3. **Complex-Frequency, Finite-Pitch Linearized Kinematics & Warm-Disk $F_2 = 0$ Threshold (Theorems 4–5):**
   - Linearized 2D Euler harmonic identity $|Z_1|^2 - |Z_3|^2 = \left|\frac{k_R\hat\Psi}{\sigma^2+\kappa^2}\right|^2 4\omega_D\left(\frac{\kappa^2}{2\Omega} + 2\Omega\tan^2\alpha\right)$ proving corotation and steady Lindblad-locus $p_{31}$ invariance and deriving the corotation $\Delta\psi_{13}$ growth/decay discriminator (extending Kostiuk et al. 2026).
   - Complex-$\nu$ continuation of tight-winding Lin–Shu–Kalnajs factors $F_1, F_2$, proving the warm-disk threshold $x_{\rm crit} = 1.545127$ above which $F_2(\nu, x)$ changes sign at $|\nu_*(x)| < 1$. For Fedorov et al. (2026)'s *Gaia* DR3 RGB Strips ($x_{\rm RGB} = 5.510$, $F_2 = 0$ at $|\nu_*|=0.6504$), this reproduces their Eq. 11 solution ($\Omega_p^\mp = 24.41/25.63\ \mathrm{km\,s^{-1}\,kpc^{-1}}$, Table 4 / Sec. 4.3 & Sec. 7.2) and proves mutual incompatibility of steady LSK Eqs. 11 and 16 at fixed $A = 112.4\ (\mathrm{km\,s^{-1}})^2$. *Explicit caveat:* Because Fedorov et al.'s Eq. 16 contains only $F_1$ and assumed $A$ (no $F_2$), the $F_2 = 0$ pole does not establish why Eq. 16 differs from Eq. 11 (left as an open conjecture). For cold O–B stars ($x_{\rm OB} = 0.340$), conditional complex-$\nu$ inversion yields $|\nu_r| = 0.0287, |\nu_i| = 0.3235$ ($\tau_e = 75.6$ Myr; bootstrap corners $43.1\text{–}151.4$ Myr).

4. **Chemodynamical Phase-Shift Law, NGC 6754 Inversion & Linearized CBE Stellar Decomposition (Theorem 6):**
   - Passive-scalar phase/amplitude laws and causal ODE tests; linear passive-scalar inversion of MUSE NGC 6754 (Sánchez-Menguiano et al. 2016) yielding $\tau_{\rm eff} = 55.0$ Myr ($31.4\text{–}122.2$ Myr) and $|\Omega - \Omega_p| \le 3.76\ \mathrm{km\,s^{-1}\,kpc^{-1}}$ (below the $9.88\ \mathrm{km\,s^{-1}\,kpc^{-1}}$ single-$\Omega_p$ bound); and linearized tight-winding CBE $F_2$-suppressed blurring competition number $\Pi_{\rm blur} \propto k_R^{-3}$ unifying ridge-aligned stellar $[\mathrm{Fe/H}]$ maps (Debattista et al. 2025; Jurado et al. 2026) with gas-phase dipoles while predicting phase rotation to $-13.0^\circ\text{ to }-14.8^\circ$ for $0\text{–}3$ Gyr *Gaia* stars.

---

## Files & Reproduction

- `submission/SOLUTION.md` — Full write-up (Result, Claim, Which open part, Derivation, Verification, Sources [16 primary arXiv papers + Issue `#11417`], Comparison with known results).
- `submission/verify.py` — Independent verification suite (Python 3 standard library, `numpy`, `scipy` only; no network or external files).
- `submission/CHANGES.md` — Complete item-by-item revision log addressing Revision Rounds 1 and 2 on Issue `#11417`.

To reproduce all numerical checks and assertions:

```bash
python3 -I -W error submission/verify.py
```

Expected result: exits `0` with zero warnings in ~15 seconds (`ALL CHECKS PASSED SUCCESSFULLY`).
