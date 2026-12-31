# Changes in Response to Reviewer Requests on Issue #12742 (PC-001867)

Each of the three reviewer points on issue `#12742` has been addressed directly in the revised `SOLUTION.md` and `verify.py`:

---

## 1. Strict Quasistatic (AQS) Finite-$q$ Formula, Range of Validity, Revised Small-Box Scaling, and "Leading-Order" Labeling

### What was wrong previously
- The previous submission called the closed-form boundary-layer dispersion relation $(1 - \hat{w}(q)) + \frac{1}{2}\hat{w}(q)\sqrt{\lambda\tau_{\rm pl}} = \hat{w}(q)\sqrt{\frac{\dot\gamma\tau_{\rm pl}}{\alpha\tilde{Y}_0\lambda\tau_{\rm pl}}}\bar\Delta(-\Sigma'_{\rm hom})$ "exact" and presented $\omega_{\rm AQS}(q) = \frac{\hat{w}(q)^2\bar\Delta^2(-\Sigma'_{\rm hom})^2}{\alpha\tilde{Y}_0\epsilon_q^2}$ ($\epsilon_q = 1 - \hat{w}(q)$) as $\lim_{\dot\gamma\to 0^+}\lambda(q)/\dot\gamma$ at arbitrary fixed $q > 0$.
- As the reviewer showed (at $R = 0.45$, $\gamma = 0.32$, $\dot\gamma = 10^{-10}$, refined grid), at $1 - \hat{w} = 0.05$ that formula gives $\approx 28$ per unit strain while the true growth rate is $\approx 8.5$, and at $1 - \hat{w} = 0.06$ and $0.10$ it predicts positive growth ($\approx 19$ and $\approx 6$) even though there is no unstable eigenvalue (real or complex).
- The small-box stabilization scaling $L_{\rm lin}(R) \propto \ell_D / \sqrt{S_{\max}(R)}$ was inferred by setting $\omega_{\rm AQS}(q_{\min}) \sim O(1)$, relying on the boundary-layer formula outside its domain of validity.

### How it was fixed
1. **Derived the actual exact strict-AQS limit ($\dot\gamma \to 0^+$ at fixed $q > 0$, $\eta = 0$)** (Derivation §2c, Eq. (4)–(5)): Scaling $\lambda = \omega\dot\gamma$ at fixed $\omega \in \mathbb{C}\setminus\{0\}$ and fixed $\hat{w}(q) < 1$ and matching the exterior layer $|\sigma| > 1$ onto the $O(1)$ bulk perturbation on $(-1, 1)$ yields exact Dirichlet boundary conditions $\phi_{\rm bulk}(\pm 1) = 0$ and a $\dot\gamma$-independent bulk advection-diffusion-reinjection problem $\mathcal{A}_\omega \psi_k = (\omega + \partial_\sigma - D_{\rm eff}\partial_\sigma^2)\psi_k = f_k$ ($D_{\rm eff} = \alpha\tilde{Y}_0$). The exact strict-AQS dispersion relation is linear in $\hat{w}(q)$:
   $$\frac{1 - \hat{w}(q)}{\hat{w}(q)} = \mathcal{F}(\omega).$$
2. **Reproduced and explained the reviewer's exact numbers** (`verify.py` Part 2c, vertex-centered dual FV grid $M = 439$, dense complex `eig` $M = 259$):
   - At $R = 0.45$, $\gamma = 0.32$ ($\Delta\gamma = 0.001$; $S = 0.47740$, $\tilde{Y}_0 = 2.42751$, $\bar\Delta = 0.60861$), the exact strict-AQS cutoff is $\epsilon_c = \mathcal{F}(0)/(1+\mathcal{F}(0)) = 0.05642$ ($\hat{w}_c = 0.94358$).
   - Comparison table across $1 - \hat{w}$:
     | $1 - \hat{w}$ | Leading-order $\omega_{\rm BL}$ | Exact strict-AQS $\omega_{\rm AQS}$ | Finite-$\dot\gamma = 10^{-10}$ $\omega$ | Dense complex eig top mode |
     |---|---|---|---|---|
     | $0.002$ | $19{,}242$ | $19{,}667$ | $12{,}116$ (master eq: $11{,}894$) | — |
     | $0.010$ | $757.4$ | $808.0$ | $785.5$ | — |
     | $0.020$ | $185.6$ | $193.1$ | $191.5$ | — |
     | $0.030$ | $80.79$ | $73.87$ | $73.53$ | $+73.88 + 0i$ |
     | $0.050$ | $27.90$ | $8.60$ | $8.54$ | $+8.64 + 0i$ |
     | $0.055$ | $22.81$ | $1.67$ | $1.63$ | — |
     | $0.060$ | $18.97$ | $0$ (stable) | $0$ (stable) | $-3.74 + 0i$ (all $\mathrm{Re}\,\omega < 0$) |
     | $0.100$ | $6.26$ | $0$ (stable) | $0$ (stable) | $-24.35 + 0i$ (all $\mathrm{Re}\,\omega < 0$) |
3. **Stated the exact range of validity**:
   - Leading-order master Eq. (1) requires $\omega_{\rm bulk}\dot\gamma\tau_{\rm pl} \ll \lambda\tau_{\rm pl} \ll 1$ and $\eta \ll \lambda^{-1}$.
   - Small-$(1-\hat{w})$ asymptotic formula $\omega_{\rm BL}(q)$ (Eq. (3)) requires **both** $\dot\gamma\tau_{\rm pl} \ll \frac{\alpha\tilde{Y}_0}{\bar\Delta^2 S^2}\epsilon_q^4$ (which explains why even at $\dot\gamma = 10^{-10}$, $1-\hat{w} = 0.002$ lies in the finite-$\dot\gamma$ crossover $\omega = 12{,}116$ vs $\omega_{\rm AQS} = 19{,}667$) **and** $\epsilon_q \ll \epsilon_c(R,\gamma)$ (so $\omega \gg \omega_{\rm bulk}$, which fails for $1-\hat{w} \gtrsim 0.03$ at $R=0.45, \gamma=0.32$).
4. **Revised the small-box scaling** (Derivation §2c, `verify.py` Part 2d):
   - Removed the invalid $L_{\rm lin}(R) \propto \ell_D / \sqrt{S_{\max}(R)}$ claim derived from $\omega_{\rm BL} \sim O(1)$.
   - Replaced it with the exact strict-AQS threshold $\epsilon_{\rm stab}(R, \gamma)$ from $\mathcal{F}(\omega)$: for moderate overshoots ($R \in [0.45, 0.65]$), $\epsilon_c = \mathcal{F}(0)/(1+\mathcal{F}(0))$ gives $L_{\rm real} = 15.4, 21.6, 27.0, 37.3$. Near overshoot onset ($R \to R_o^{\rm MF} \approx 0.748$, $S_{\max} \to 0^+$, $\dot{S} = 0$, $\ddot{S} < 0$), $\mathcal{F}(0)$ turns negative while $S_{\max} > 0$, and because the exact large-$\omega$ expansion Eq. (6) has vanishing $O(\omega^{-1})$ ($\frac{(1+2S)S}{2\alpha\tilde{Y}_0}$), $O(\omega^{-3/2})$ ($c_3|_{S=0} = \frac{\bar\Delta\dot{S}}{\sqrt{\alpha\tilde{Y}_0}}$), and $O(\omega^{-2})$ terms at $(S=0, \dot{S}=0)$, balancing $c_1 S_{\max}/\omega^{1/2}$ against $-\frac{\bar\Delta|\ddot{S}|}{\sqrt{\alpha\tilde{Y}_0}\,\omega^{5/2}}$ ($p = 5/2$) yields the exact asymptotic real-mode cutoff $\epsilon_{\rm rmax} \propto S_{\max}^{5/4}$ and $L_{\rm lin,3D}^{\rm real} \propto \ell_D\,S_{\max}^{-5/8}$ (numerically $\epsilon_{\rm rmax} \sim S_{\max}^{1.303}$ and $\omega_{\rm peak} \sim S_{\max}^{-0.677}$ on $S_{\max} \in [0.001, 0.06]$).
   - Verified the frozen-time complex-conjugate Hopf crossing $\epsilon_{\rm Hopf}$ with dense complex `eig` at $R = 0.72$, and integrated the exact non-autonomous linearized strict-AQS PDE (Crank–Nicolson) to show that while $\epsilon < \epsilon_{\rm rmax}$ yields genuine exponential blowup ($\sim 6.5\times 10^9$ at $R = 0.745, \epsilon = 10^{-4}$), the frozen-time Hopf branch in $(\epsilon_{\rm rmax}, \epsilon_{\rm Hopf})$ and at $R \ge R_o^{\rm MF}$ (driven by transient instantaneous curvature $\ddot{S} < 0$) produces only bounded transient amplification ($O(10^2)$, decaying to $O(10^{-2})$). Added an explicit frozen-time WKB caveat.
5. **Terminology and numerical upgrade**:
   - Renamed the boundary-layer dispersion relation and $\omega_{\rm BL}(q)$ to **leading-order** / **leading-order asymptotic** throughout `SOLUTION.md` and `verify.py`, reserving "exact" strictly for the $2\times 2$ determinant reduction, force-balance moment identities, exact strict-AQS Dirichlet reduction $(1-\hat{w})/\hat{w} = \mathcal{F}(\omega)$, and Eshelby layer sum rule.
   - Upgraded the finite-$\dot\gamma$ HL base-state solver in `verify.py` from 60 damped fixed-point iterations to adaptive boundary-layer grids + `brentq` self-consistency, improving the $q = 0$ test from $\lambda/\lambda_{\rm closed} = 0.920$ (exponent $0.518$) at $\dot\gamma = 10^{-8}$ to $\lambda/\lambda_{\rm lead} = 1.00016$ ($R=0.45$) and $1.00285$ ($R=0.60$) with fitted exponent $0.5017$ at $\dot\gamma = 10^{-10}$; upgraded `build_aqs_fv_grid` to vertex-centered dual cells eliminating $O((r-1)^2)$ geometric-stretch error in $D_2$ (bringing strict-AQS $\omega(0.05) = 8.60$, dense eig $+8.64$, and finite-$\dot\gamma = 10^{-10}$ $8.54$ into $< 1\%$ agreement).
   - Corrected Rossi et al. (PRL 2022, arXiv:2204.10683) SM equation citation from Eqs. (10)–(12) to Eqs. (9)–(11), credited Rossi et al. SM Eqs. (16)–(19) for the Fourier layerwise force-balance shift invariance, replaced undefined $Q_0''$ with $P_0''$ in Step 2b, and asserted zero avalanche truncation (`n_iter <= 2000`) in Part 3.

---

## 2. Narrowed Claim and Accurate Attribution to Prior Literature

### What was changed
- **Narrowed `## Which open part`, `## Result`, and `## Comparison with known results`** (`## Claim` remains `partial result`):
  - **Old claim:** *"This contribution resolves the continuum/mesoscopic theoretical question explicitly identified as open by Rossi et al. (PRL 2022, p. 4) and Berthier et al. (Nat. Rev. Phys. 2025, §III.4)..."*
  - **New narrowed claim:** Explicitly states that this contribution does **not** resolve the open question of PC-001867. Quotes/acknowledges Rossi et al. (PRL 2022, arXiv:2204.10683, p. 4), who point out that a surviving smooth overshoot would imply that **quenched spatial disorder** (not present in homogeneous continuum linear stability analyses) pins the shear band. Explicitly states that our 1D continuum HL PDE has **no quenched spatial disorder** and therefore does **not** test disorder pinning.
- **Corrected attribution to Barlow et al. (PRL 2020, arXiv:1912.07457) and Pollard & Fielding (PRR 2022, arXiv:2103.06782):**
  - Removed the inaccurate framing that their conclusions were confined to a noise-free advection model.
  - Explicitly credits Barlow et al. (2020) for already concluding brittle failure for any stress drop in slowly sheared athermal systems and simulating both a streamline elastoplastic model and the **soft glassy rheology (SGR) model** (in both thermal and athermal regimes).
  - Explicitly credits Pollard & Fielding (2022) for simulating a **2D lattice elastoplastic model with the full Eshelby propagator** (up to $4096 \times 4096$) and reporting brittle yielding at large system sizes.
- **Clearly stated what our HL result adds:** Presented squarely as the **Hébraud–Lequeux, diffusive-mechanical-noise version of the continuum linear shear-band instability**—showing analytically that mean-field diffusive mechanical noise ($D = \alpha K * Y$), back-yielding, and reinjection (which create the homogeneous smooth-overshoot window $R_c^{\rm MF} < R < R_o^{\rm MF}$) do not linearly stabilize smooth overshoots once coupled to 1D force balance as $L \to \infty$, while producing the qualitatively distinct $\eta$-independent $\lambda(0) \propto \dot\gamma^{1/2}$ law, the exact strict-AQS Dirichlet reduction $(1-\hat{w})/\hat{w} = \mathcal{F}(\omega)$, asymptotic $\omega_{\rm BL} \propto \epsilon_q^{-2}$ divergence, and the bulk-controlled small-box stabilization cutoff $\epsilon_{\rm stab}(R, \gamma)$.

---

## 3. Unsupported Finite-Size Extrapolations Removed; $L = 24$ and $L = 32$ Reproduced Directly in `verify.py`

### What was changed
1. **Removed unsupported snap-back size numbers (`~5e3` and `~1e6`):**
   - Removed all claims of $L_{\rm snap} \sim 5\times 10^3$ ($R = 0.50$) and $\sim 10^6$ ($R = 0.65$) and removed the unjustified extrapolation of $v = 0.68$ to $R = 0.50, 0.65$.
   - Explicitly noted that Rossi et al. (PRB 2023, arXiv:2309.14919, Fig. 2) measured $w(L) \sim L^{0.68}$ strictly at the discontinuous transition $R = 0.25$. Retained only the exact conditional series-unloading identity $S > K_{\rm eff}(w, L) = \mu_{\rm unload}\frac{w}{L - w}$.
2. **Reproduced $L = 16$, $L = 24$, and $L = 32$ 3D Rossi EPM directly inside `verify.py`** (Part 3):
   - Accelerated `run_rossi_3d_sample` using exact pre-tiled Eshelby slices for small avalanche steps ($k \le 8$) + `scipy.fft.rfftn` for larger avalanches and incremental $O(k)$ plane-yield tracking (verified to match the full-FFT reference to $< 2 \times 10^{-15}$), running $L = 16$ ($n=16$), $L = 24$ ($n=16$), and $L = 32$ ($n=12$) directly in `verify.py` (total script runtime ~50 s on 4 cores, `< 3 min` under load).
   - Replaced all old unverified $L = 24, 32$ (and unverified 2D EPM and $R = 0.65$) numbers in `SOLUTION.md` with the exact deterministic outputs of `verify.py`:
     - Old (unverified $L=16,24,32$): $R=0.30$ $W_{\rm PR}/L: 0.187 \to 0.161 \to 0.141$, $\text{pk/ss}: 1.64 \to 2.41 \to 2.59$; $R=0.40$ ($L=32$) $S_{\rm ens}=0.56$, $K_{\rm eff}=0.49$, $\text{pk/ss}: 1.30 \to 1.72$; $R=0.50, 0.65$ $K_{\rm eff}=1.19\text{–}2.89$.
     - New (all reproduced by `verify.py` with exact seeds, force balance $\le 1.1\times 10^{-15}$):
       - $R = 0.30$: $W_{\rm PR}/L = 0.214 \to 0.178 \to 0.163$, $K_{\rm eff} = 0.27 \to 0.22 \to 0.20 < S_{\rm ens} = 1.26 \to 1.32 \to 1.58$, $\text{pk/ss} = 1.75 \to 2.25 \to 2.20$.
       - $R = 0.40$: $\text{pk/ss} = 1.26 \to 1.42 \to 1.65$; at $L = 32$, $W_{\rm PR}/L = 0.302$, $K_{\rm eff} = 0.43 \approx S_{\rm ens} = 0.42$.
       - $R = 0.50$: $W_{\rm PR}/L = 0.414 \to 0.534 \to 0.621$, $K_{\rm eff} = 0.71 \to 1.14 \to 1.64 \gg S_{\rm ens} = 0.32 \to 0.22 \to 0.20$.
       - $R = 0.85$: $W_{\rm PR}/L = 0.559 \to 0.737 \to 0.880$, $K_{\rm eff} = 1.27 \to 2.80 \to 7.31 \gg S_{\rm ens} = 0.22 \to 0.06 \to 0.02$.
3. **Updated published figure numbers for Mutneja, Bhowmik, & Karmakar (*Communications Physics* 2026):**
   - Corrected figure labels from the arXiv LaTeX filenames (`Fig. 8b`, `Fig. 7g`, `Fig. S4`) to the published *Communications Physics* (2026) figure numbers (**Fig. 9b** for $c_r^*(N)$ vs $1/N$, **Fig. 8g** for $\mathrm{FWHM} \sim N^{-0.46\pm 0.036}$, **Fig. 7a** for the overshoot onset $c_{r,o} \approx 0.01\text{–}0.02$), with all numerical values unchanged and verified against the published article.
