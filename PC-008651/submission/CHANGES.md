# Changes Addressing Reviewer Requests on PC-008651 (Issue #15184)

This revision addresses both numbered reviewer requests on issue #15184 in full mathematical and numerical detail across `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct the Variance-Mixture ($T^{(0)}$) $N_p$-scaling in Theorem 3, Comparison, and `verify.py`

> *Reviewer request:* "1. Please correct the Variance-Mixture scaling in Theorem 3 (Derivation section 4 of SOLUTION.md), the Comparison section and verify.py: with epsilon ~ N_p^{-1/4} and a mode sum of order N_p, R_k grows as N_p^{3/4}, so the significance grows as N_p^{3/8} at large R_k rather than N_p^{1/4}, without saturating."

### What was changed
- **Theorem 3 (`SOLUTION.md`, Derivation Section 4), `Result` item 3, and `Comparison with known results`:**
  - Replaced the erroneous scaling claim (`R_k ~ rho_th N_p^{1/2} N_k^{-1/2}`, significance `~ N_p^{1/4}`, and `"saturates logarithmically at cosmic variance once R_k >> 1"`) with the analytical derivation:
    - Because $\Gamma = \Gamma_E + \frac{1}{2}I$ has $N_p - \mathcal{O}(\sqrt{N_p})$ pulsar-term-dominated eigenmodes with $\lambda_{G,j} \to \frac{1}{2}$, the mode sum scales linearly with $N_p$:
      $$I_{y,k} = \sum_{j=1}^{N_p}\left(\frac{\lambda_{G,j}}{\mu_{y,k}\lambda_{G,j} + \eta_k}\right)^2 = \frac{N_p}{(\mu_{y,k} + 2\eta_k)^2} + \mathcal{O}(\sqrt{N_p})$$
      (identically $N_p/\mu_{y,k}^2$ at $\eta_k = 0$).
    - Combining $I_{y,k} = \mathcal{O}(N_p)$ with $\epsilon_{{\rm flux},k}^{\rm unres} \to \frac{\rho_{\rm th}(1+2\eta_k)^{1/4}}{2\pi\cdot 3^{1/4}} N_p^{-1/4} N_k^{-1/2}$ ($u_{\max}\gg 1$) gives
      $$R_k = \epsilon_{{\rm flux},k}^{\rm unres} I_{y,k} \to \frac{\rho_{\rm th}}{2\pi\cdot 3^{1/4}}\,\frac{N_p^{3/4}}{N_k^{1/2}(1+2\eta_k)^{7/4}} \approx 0.12093\,\frac{\rho_{\rm th}\,N_p^{3/4}}{N_k^{1/2}(1+2\eta_k)^{7/4}}.$$
    - Consequently, $\sqrt{2 D_{{\rm KL},k}^{\rm VM}} = \sqrt{R_k - \ln(1+R_k)}$ scales as $R_k/\sqrt{2} = \epsilon_{{\rm flux},k}^{\rm unres}\sqrt{\mathcal{I}_{T^{(0)}}} \propto N_p^{3/4}$ at small $R_k \ll 1$, and transitions at large $R_k \gg 1$ to
      $$\sqrt{2 D_{{\rm KL},k}^{\rm VM}} \sim \sqrt{R_k} \to \frac{\rho_{\rm th}^{1/2}}{(2\pi)^{1/2} 3^{1/8}}\,\frac{N_p^{3/8}}{N_k^{1/4}(1+2\eta_k)^{7/8}} \propto N_p^{3/8},$$
      **without saturating**.
    - Derived the continuum crossover $R_k^* = 7.6343$ solving $\frac{47}{500} R_k^2 = R_k - \ln(1+R_k)$, above which the scale-invariant $T^{(4)}$ Fisher SNR ($\propto N_p^{3/4}$) overtakes the non-saturating VM bound ($\propto N_p^{3/8}$) with ratio growing as $\sqrt{\frac{47}{500} R_k} \propto N_p^{3/8}$ (and noted the $+4.75\times 10^{-6}$, i.e., $+0.005\%$, inclined spin-4 polarization correction to $47/500$).
    - Also documented the ultra-large-$N_p$ ($u_{\max}\ll 1$) high-frequency behavior ($R_k \propto N_p^{3/4}$ at $\eta_k=0$; softened to $N_p^{1/4}$ when $\eta_k \gg \mu_y$).
- **`verify.py` (new Section 3D + updated Section 3B / 7A / 7C(c)):**
  - Removed stale `"cosmic-variance bound"` / `"VM saturation"` comments and assertion strings.
  - Added Section 3D directly verifying $I_y/N_p \to (1+2\eta)^{-2}$, $R_k \propto N_p^{3/4}$, and $\sqrt{2 D_{\rm KL}^{\rm VM}} \propto N_p^{3/8}$ (no saturation) across:
    1. Fibonacci arrays $N_p \in \{20, 50, 100, 200, 500, 1000, 2000\}$ at $\eta = 0$ and $\eta = 0.5$ ($u_{\max}\gg 1$, $N_k=10, \rho_{\rm th}=5$);
    2. Continuum spherical-harmonic eigenvalues up to $N_p = 10^5$ ($N_k=500, \eta=0$, crossover $R_k^* = 7.6343$);
    3. Single-bin non-Gaussian compound-Poisson FFT VM Monte Carlo $\sqrt{2\mathbb{E}[\mathrm{LLR}_{\rm fix}]}$ across $N_p \in \{20, 50, 100, 200, 500, 1000\}$ ($N_k=50, \eta=0$).
  - Increased Section 3B null-variance MC draws for finite-PTA $\mathcal{I}_{\rm sph}^{\rm incl}/N_p^2$ from `4000` to `12000` (eliminating quartic-score MC jitter at $N_p = 150$) and extended the multi-bin $N_p$ sweep in Section 7C(c) to $N_p = 1000, 2000$ alongside $N_p = 30\text{--}500$.

### Old vs. New Summary (Request 1)
| Quantity | Old submission | Revised submission |
| :--- | :--- | :--- |
| Mode sum $I_{y,k}$ | Unstated leading power; implied $R_k \propto N_p^{1/2}$ | $I_{y,k} = N_p/(\mu_{y,k}+2\eta_k)^2 + \mathcal{O}(\sqrt{N_p}) = \mathcal{O}(N_p)$ |
| $R_k = \epsilon_{{\rm flux},k}^{\rm unres} I_{y,k}$ ($u_{\max}\gg 1$) | $\propto \rho_{\rm th} N_p^{1/2} N_k^{-1/2}$ (erroneous) | $\to 0.12093\,\rho_{\rm th} N_p^{3/4} N_k^{-1/2} (1+2\eta_k)^{-7/4}$ |
| $\sqrt{2 D_{{\rm KL},k}^{\rm VM}}$ ($R_k \ll 1$) | $\propto N_p^{1/4}$ (erroneous) | $\simeq R_k/\sqrt{2} \propto N_p^{3/4}$ |
| $\sqrt{2 D_{{\rm KL},k}^{\rm VM}}$ ($R_k \gg 1$) | Claimed logarithmic cosmic-variance saturation | $\sim \sqrt{R_k} \propto N_p^{3/8}$, **no saturation** |
| Fibonacci $N_p=20\to 2000$ ($\eta=0, N_k=10$) | Not tested | $R_k = 2.234 \to 57.864$ (slope $\to 0.7422$); $\sqrt{2 D_{\rm KL}^{\rm VM}} = 1.030 \to 7.334$ (slope $\to 0.3970$) |
| Continuum $N_p=20\to 10^5$ ($N_k=500, \eta=0$) | Not tested | $\sqrt{2 D_{\rm KL}^{\rm VM}} = 0.221 \to 10.359$ (slope $0.3781 \to 3/8$); crossover $R_k^* = 7.6343$ |
| Single-bin FFT VM MC ($N_p=20\to 1000, N_k=50$) | Not tested | $\sqrt{2\mathbb{E}[\mathrm{LLR}_{\rm fix}]} = 0.476 \to 3.033$ vs. analytic $0.490 \to 2.979$ (`ratio = 0.9005..1.0182`) |
| Multi-bin $\sqrt{2 D_{\rm KL}^{\rm VM}}$ ($20\,$yr, $30\,$ns) | Tested to $N_p=500$ (`13.52`) | Extended to $N_p=1000$ (`16.95`) and $N_p=2000$ (`21.18`); unchanged for $N_p \le 500$ |

*(Note: All numerical values computed by `evaluate_pta_bounds` for the Ali-Haïmoud and Raidal rows in the main detectability table, FFT VM LLR table, and Section 8 MC for $N_p \le 500$ were already computed from $R_k = \epsilon I_y$ and remain unchanged; Hisamatsu–Kyutoku Models 1–5 now consistently use their stated flat $\Lambda$CDM cosmology $\Omega_m=0.3, \Omega_\Lambda=0.7, H_0=70\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ throughout Section 6 and Section 7.)*

---

## Request 2: Fix Theorem 5 Pre-whitened Dilution Convergence Claim & Quantify Cutoff / Noise-Floor Dependence

> *Reviewer request:* "2. Please fix the statement in Theorem 5 (Derivation section 6) that the pre-whitened dilution converges: with w_k = (f/f_k)^{13/6} sinc and P_4 ~ f^{-17/3} the numerator integrand falls only as 1/f, so it diverges logarithmically. State the cutoff or noise floor used and show how the quoted values depend on it."

### What was changed
- **Theorem 5 (`SOLUTION.md`, Derivation Section 6), `Result` item 5, `Verification` Section 5 & 7, and `Comparison with known results`:**
  - Withdrew the false statement that pure power-law pre-whitened dilution (`w_k^{PW}(f) = (f/f_k)^{13/6} sinc[pi T(f-f_k)]`, `P_4 ~ f^{-17/3}`) converges to $2/3$ as $f_{\max} \to \infty$.
  - Derived analytically that while the denominator $S_2^{\rm PW}(k)$ converges ($\sim f^{-2}$) and $\kappa_G$ is suppressed to $\sim 10^{-8}\text{--}10^{-7}$, the dimensionless numerator integrand $(f/f_k)^{26/3} (f/f_k)^{-17/3}[(\mathrm{sinc}_+^2+\mathrm{sinc}_-^2)^2 + 2\mathrm{sinc}_+^2\mathrm{sinc}_-^2]$ of $S_4^{\rm PW}/(f_k^{-17/3}\Delta f)$ behaves at $x = fT \gg k$ as $\frac{6}{\pi^4 k^3}\frac{\sin^4(\pi x)}{x}$, period-averaging ($\langle\sin^4\rangle = 3/8$) to $\frac{9}{4\pi^4 k^3}\frac{1}{x}$. Hence at every fixed bin $k$, the dilution diverges logarithmically as
    $$\frac{\epsilon_k^{\rm PW}(f_{\max})}{\epsilon_k^{\rm top\text{-}hat}} = c_0(k) + \frac{9}{4\pi^4\,\epsilon_k^{\rm top\text{-}hat}}\ln\!\left(\frac{f_{\max}}{f_k}\right) + \mathcal{O}\!\left(\frac{1}{f_{\max}T}\right),$$
    with $c_0(k) = \frac{2}{3} + (\frac{2}{\pi^2} + \frac{19}{81})k^{-2} + \mathcal{O}(k^{-3}) \approx \frac{2}{3} + 0.4372\,k^{-2}$ as $x_{\min}\to 0$.
  - Derived the general convergence criterion $\gamma_4 > 17/3$ for $P_4(f) \propto f^{-\gamma_4}$ (contrasting fixed-$z_{\min}$ $\gamma_4=5$ power-law divergence, fixed-$A_{\rm cut}$ $\gamma_4=17/3$ marginal log divergence, and signal-dominated CW-threshold $\gamma_4=41/6$ UV convergence), and clarified that $2/3 = \int\mathrm{sinc}^4/(\int\mathrm{sinc}^2)^2$ is solely the local resonant-peak contribution approached only when $k\to\infty$ with $k^{-3}\ln(f_{\max}/f_k)\to 0$.
  - Explicitly stated the UV cutoff used for the baseline table ($[f_{\min}, f_{\max}] = [0.1/T, 300/T]$, matching biweekly sampling Nyquist $f_{\rm Nyq} T = 209.1\text{--}326.1$ for $\Delta t = 14\,$d, $T = 16.03\text{--}25\,$yr), tabulated the cutoff dependence across $f_{\max} T \in [50, 10^{12}]$ for $k = 1, 2, 5, 10, 20$, and analyzed the physical total-PSD white-noise-floor pre-whitener $\tilde W_{\rm phys}(f) = [S_{\rm GWB}(f) + S_w]^{-1/2}$ (which flattens above $f_{\rm WN}$, making the UV integrand decay as $f^{-29/3}$ and converge absolutely as $f_{\max}\to\infty$).
- **`verify.py` (rewritten Section 5B, new Sections 5C & 5D, updated Section 7C(d)):**
  - Replaced the oscillation-undersampled `geomspace(30, 300, 60)` grid with oscillation-resolved piecewise Gauss–Legendre quadrature (2 cells per unit $\Delta x = 0.5$, 12 GL nodes/cell) plus analytical UV tail continuation (`pw_dilution_exact`).
  - Removed the false comment claiming $P_4\propto f^{-17/3}$ and $f^{-5}$ both converge to $2/3$ and the false assertion claiming pre-whitening converges to $2/3$.
  - Added Section 5C asserting the asymptotic logarithmic slope $\frac{9}{4\pi^4\epsilon_k^{\rm top\text{-}hat}}$ to `< 0.5%` across $k = 1, 2, 5, 10, 20$ over $f_{\max} T \in [50, 10^{12}]$, and verifying the $\gamma_4 = 5$ (power-law divergence) vs. $\gamma_4 = 41/6$ (UV convergence) boundary.
  - Added Section 5D verifying absolute UV convergence (`< 1e-8` between $f_{\max} T = 10^4$ and $10^5$) and tabulating $\tilde W_{\rm phys}(f)$ dilution and $\kappa_G$ across NG15-like ($f_{\rm WN}T = 6.15$), IPTA-20yr ($10.57$), SKA-200 ($18.43$), SKA-500 ($23.04$), and ultra-low-noise $3\,$ns ($53.35$).
  - Enhanced Section 7C(d) to compare multi-bin SNRs under uniform resonant-peak `2/3`, bin-by-bin Nyquist `PW(Nyq, 14d)`, and bin-by-bin physical white-noise-floor `PW(WN)`.

### Old vs. New Summary (Request 2)
| Quantity | Old submission | Revised submission |
| :--- | :--- | :--- |
| Pre-whitened $f_{\max}\to\infty$ behavior ($P_4\propto f^{-17/3}$) | Claimed convergence to $2/3$ (implicit cutoff $300/T$ unstated) | **Logarithmic UV divergence** $+\frac{9}{4\pi^4\epsilon_k^{\rm top\text{-}hat}}\ln(f_{\max}/f_k)$ at every fixed $k$ |
| Baseline B11 values at $[0.1/T, 300/T]$ ($k=2,5,10,20$; dil / $\kappa_G$) | `0.80299 (2.63e-8)`, `0.68555 (8.98e-8)`, `0.67156 (1.02e-7)`, `0.66820 (1.05e-7)` (coarse UV grid) | `0.80294 (3.03e-8)`, `0.68556 (9.72e-8)`, `0.67158 (1.10e-7)`, `0.66822 (1.13e-7)` (oscillation-resolved, cutoff explicit) |
| Pure power-law B11 cutoff sweep ($f_{\max}T = 50 \to 10^{12}$) | Not shown | $k=1$: `1.51268 -> 2.38673` (slope `3.711e-02`); $k=2$: `0.79993 -> 0.87207` (`3.178e-03`); $k=5$: `0.68757 -> 0.68921` (`1.874e-04`); $k=10$: `0.67392 -> 0.67163` (`2.317e-05`); $k=20$: `0.67099 -> 0.66783` (`2.880e-06`) |
| Physical noise-floor $\tilde W_{\rm phys}(f)$ (UV-convergent, $k=1,2,5,10,20$) | Not shown | NG15 ($f_{\rm WN}T=6.15$): `1.4693, 0.8198, 0.6981, 0.5719, 0.3685`; IPTA-20yr ($10.57$): `1.4698, 0.8083, 0.7029, 0.6729, 0.5834`; SKA-200 ($18.43$): `1.4783, 0.8025, 0.6940, 0.6824, 0.6621` |
| Multi-bin pre-whitened SNR ($\mathrm{SNR}_{\rm sph}/\mathrm{SNR}_{\rm VM}$, Sec. 7C(d)) | Only uniform `2/3`: NG15 `0.95/1.20`, IPTA `2.70/2.85`, SKA-200 `10.34/7.71` | Added bin-by-bin `PW(Nyq 14d)`: `1.00/1.26`, `2.74/2.90`, `10.42/7.76`; and `PW(WN)`: `1.00/1.25`, `2.76/2.91`, `10.51/7.80` (within $1\text{--}5\%$ of `2/3`) |

---

## Minor Housekeeping & Literature Audit
- Downloaded and read all 13 cited arXiv LaTeX sources (`2512.18822`, `2511.09659`, `2603.12311`, `2604.08506`, `2605.05157`, `2604.19701`, `2605.17983`, `2606.18241`, `2607.07477`, `2609.07686`, `2610.32809`, `2508.08365`, `2612.20464`), integrated explicit citations to `2508.08365`, `2610.32809`, and `2612.20464` for strict 13/13 bijection between body and `## Sources`, corrected 5 arXiv titles in `## Sources` (`2512.18822`, `2606.18241`, `2607.07477`, `2610.32809`, `2612.20464`) to match official arXiv records, added the published PRD reference for `2605.17983` (`Phys. Rev. D 114, 063041 (2026)`), and audited/corrected all cited equation numbers against the primary `.tex` files (`2511.09659` Eqs. (9)–(10), (24), (25); `2604.08506` Eqs. (3), (11)–(12), (17), (18)–(19), (36); `2604.19701` Eq. (68)).
- Harmonized Hisamatsu & Kyutoku (`2605.17983`) Models 1–5 in `verify.py` Section 6 to use their stated flat $\Lambda$CDM cosmology ($\Omega_m=0.3, \Omega_\Lambda=0.7, H_0=70\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$) consistently across Table 1 and derived $(h_c, N_k)$ / Section 7A bounds.
- Verified `verify.py` cold from `/tmp` under `python3 -W error` with single-threaded BLAS (`67.45 s`, exit code `0`, `0` warnings).
