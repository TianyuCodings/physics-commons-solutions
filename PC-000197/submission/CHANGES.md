# Changes Addressing Reviewer Feedback on Issue #11527 (`PC-000197`)

Every one of the three points raised by the reviewer on issue `#11527` (`2026-12-28T21:52:02Z`) has been resolved completely and verified deterministically in `verify.py`.

---

## Point 1: Reversed Jensen Inequality in Theorem 1A (Bounds, Conclusions, and Title)

**Reviewer request:** Theorem 1A applied the Gibbs–Bogoliubov/Jensen inequality in the wrong direction ($\langle\Phi|e^{-(H-E_B)/T}|\Phi\rangle \ge e^{-(\langle\Phi|H|\Phi\rangle - E_B)/T}$, not $\le$; for MT-III at $R_0 = 1\text{ fm}$, overlap times true thermal weight reaches $\approx 0.19 > 0.154$). Replace the deuteron, hypertriton, and three-body bounds and all conclusions drawn from them—including the title—with valid ones, or state the exponential penalty explicitly as a model assumption.

**Changes made:**
1. **Corrected Jensen's inequality and reproduced the reviewer's counterexample in `verify.py` and `SOLUTION.md` (§1A):** Explicitly stated $\exp(-(\langle\Phi|H|\Phi\rangle - E_B)/T) \le \langle\Phi|e^{-(H-E_B)/T}|\Phi\rangle \le 1$, and explicitly verified that for MT-III at $R_0 = 1.0\text{ fm}$ an admissible compact state achieves $|\langle\psi_d|\Phi\rangle|^2 \langle\Phi|e^{-(H-E_d)/T_{\rm ch}}|\Phi\rangle = \mathbf{0.1981} > 0.1540$ (with overlap $0.2945$ and true thermal weight $0.6726 > e^{-125.57/156.5} = 0.4483$).
2. **Replaced all invalid Theorem 1A bounds with strictly valid, zero-duality-gap bounds over the entire 3D Hilbert space $L^2(\mathbb{R}^3)$:**
   - **Hamiltonian- and temperature-independent pure Hilbert-space overlap bound** $f_{\rm rms}(R_0) = \sup_{\|\Phi\|=1,\langle r^2\rangle \le R_0^2} |\langle\psi_B|\Phi\rangle|^2$ (proved in 3D by Cauchy–Schwarz, valid for any thermal weight $\le 1$), plus an **entangled 6D Cauchy–Schwarz bound** $f_{\rm ent}^{(3)}(R_0)$ requiring *zero* 3-body factorization and *zero* thermal-weight assumptions.
   - **Exact quantum-Boltzmann upper bound** $\mathcal{B}_{\rm exact}(R_0, T_{\rm ch}) = \sup_{\|\Phi\|=1,\langle r^2\rangle \le R_0^2} |\langle\psi_B|\Phi\rangle|^2 \langle\Phi|e^{-(H-E_B)/T_{\rm ch}}|\Phi\rangle$ (NO Jensen approximation), certified to zero duality gap ($<10^{-5}$) via the AM-GM dual $\frac{1}{4}[\lambda_{\max}(\tau P_B + \tau^{-1} W - \mu r^2) + \mu R_0^2]^2$ and extended to all partial waves $\ell \ge 1$ by Lie–Trotter positivity-preserving heat-kernel domination $0 \le K_\ell \le K_0$ (explicitly asserted entrywise in `verify.py`).
   - **Exact variational minimum excitation energy** $\Delta E_{\min}(R_0) = \inf_{\|\Phi\|=1,\langle r^2\rangle \le R_0^2}(\langle\Phi|H|\Phi\rangle - E_B)$, directly testing Andronic *et al.*'s $\Delta E \le 40\text{ MeV}$ condition (`1710.09425`).
   - Any single-energy Boltzmann penalty $e^{-(\langle H\rangle - E_B)/T}$ is now explicitly classified solely as a *model assumption* for a definite-energy resonance, never as an upper bound on $\langle\Phi|e^{-(H-E_B)/T}|\Phi\rangle$, and plays no role in our conclusions.
3. **Summary of Old (Invalid) vs. New (Valid) Bounds at $R_0 = 1.0\text{ fm}$ ($T_{\rm ch} = 156.5\text{ MeV}$):**

| System / Model | Old invalid bound (reversed Jensen) | New valid pure-overlap $f_{\rm rms}$ | New valid exact quantum-Boltzmann $\mathcal{B}_{\rm exact}$ | Exact $\Delta E_{\min}$ (MeV) |
| :--- | :---: | :---: | :---: | :---: |
| Deuteron MT-III (core) | ~~$0.1540$~~ | **$0.3018$** ($0.5689$ at $1.5\text{ fm}$) | **$0.1981$** ($0.5121$ at $1.5\text{ fm}$) | **$82.63$** ($>2\times 40\text{ MeV}$) |
| Deuteron Square-Well | ~~$0.1853$~~ | **$0.3129$** | **$0.2160$** | $65.61$ |
| Deuteron Hulthén (coreless) | ~~$0.3179$~~ | **$0.4127$** | **$0.3385$** | $31.90$ |
| Hypertriton $d\text{--}\Lambda$ (SW/WS/Gauss, $B_\Lambda = 148\text{ keV}$) | ~~$0.0608\text{–}0.0757$~~ | **$0.1007\text{–}0.1180$** | **$0.0677\text{–}0.0832$** | $45.22\text{–}50.97$ |
| Hypertriton $B_\Lambda \in [105, 200]\text{ keV}$ (SW) | ~~$0.0634\text{–}0.0831$~~ | **$0.1031\text{–}0.1330$** | **$0.0704\text{–}0.0920$** | — |
| 3-body $pn\Lambda$ (factorized, MT-III $\times$ SW/WS/Gauss) | ~~$0.0094\text{–}0.0117$~~ | **$0.0304\text{–}0.0356$** ($\le 3.6\%$) | **$0.0134\text{–}0.0165$** ($\le 1.7\%$) | $127.9\text{–}133.6$ |
| 3-body $pn\Lambda$ (*arbitrarily entangled* 6D state) | *(not computed)* | **$0.0664\text{–}0.0741$** ($\le 7.4\%$) | — | — |
| 3-body $pn\Lambda$ at $R_0 = 1.5\text{ fm}$ (fact. / ent.) | ~~$0.0856\text{–}0.1003$~~ | **$0.1164\text{–}0.1340$** / **$0.1493\text{–}0.1666$** | **$0.0899\text{–}0.1051$** | — |

4. **Updated title:** Removed the invalid `B_d <= 0.154` bound from `SOLUTION.md` and updated its title to:
   *`PC-197 (PC-000197): Formation Mechanism of Loosely Bound Light Nuclei in Heavy-Ion Collisions — Valid Variational Compact-Droplet Bounds, Two-Sided Canonical S_3 No-Go Theorem, and Full Quantum Wigner–PCE Analysis`*
   (Recommended updated issue title for `#11527`: `[PC-197] Partial result: Valid compact-droplet variational bounds (f_rms <= 0.302, B_exact <= 0.198 for MT-III d at R0 = 1 fm), Mehler-Wigner trace equivalence, and two-sided canonical S3 bounds`.)

---

## Point 2: Unproven Claims in Theorem 2A (Short-Distance Localization) and Theorem 3A (Upper Bound $< 3$ and Monotonicity in $V_c$)

**Reviewer request:** Withdraw or properly prove two claims presented as proofs: (a) short-distance localization in Theorem 2A is not shown because partial amplitudes oscillate ($2.19$ inside $2\text{ fm}$ and $0.86$ inside $5\text{ fm}$ for the square well at $Q = 1.5\text{ fm}^{-1}$); (b) in Theorem 3A only the lower bound $> 1$ was derived, while the upper bound $< 3$ and monotonicity in $V_c$ for all $V_c$ rested on limits and numerical samples.

**Changes made:**
1. **Theorem 2A — Withdrawn short-distance localization claim:**
   - Completely removed all claims that partial radial integrals prove short-distance localization inside $r < 2\text{ fm}$.
   - Extended the partial radial integral table in `verify.py` and `SOLUTION.md` (§2A) out to $r < 10\text{ fm}$, explicitly displaying and highlighting the oscillatory swings for the square well ($c = 2.5\text{ fm}$) at $Q = 1.5\text{ fm}^{-1}$: **$2.186$** ($r < 2.0\text{ fm}$), $1.432$ ($3.0\text{ fm}$), **$0.857$** ($5.0\text{ fm}$), $1.170$ ($8.0\text{ fm}$), and $0.860$ ($10.0\text{ fm}$).
   - Restricted Theorem 2A strictly to what is proved: the closed-form orthogonal-eigenstate recoil amplitude $\mathcal{I}(\mathbf{k},\mathbf{Q})$ satisfying $\mathcal{I}(\mathbf{k},\mathbf{0}) = 0$ identically and $\mathcal{I}(\mathbf{k},\mathbf{Q}) \neq 0$ for thermal pion recoil $Q \neq 0$, demonstrating that a local $\pi$-constituent scattering vertex populates the $10.4\text{ fm}$ halo eigenstate without requiring a $10\text{ fm}$ strong force, while contrasting this oscillatory recoil integral with the genuinely Gaussian-localized small-source overlap of Theorem 2B.
2. **Theorem 3A — Complete analytic proof of the upper bound $< 3$, and explicit counterexample withdrawing global monotonicity:**
   - **Upper bound $< 3$ is now rigorously proved analytically for ALL $V_c > 0$ and ALL positive $(n_N, n_Y, n_K)$** (§3A, Part 2):
     1. Exact Fourier–torus change of variables $(\theta_1,\theta_2) = (\alpha+\beta,\alpha-\beta)$, $(\phi_1,\phi_2) = (\gamma+\delta,\gamma-\delta)$ factorizes the power series of $3 Z(1,-1)Z(3,0) - Z(3,-1)Z(1,0)$ into $\sum_{A,B,C \ge 0} \frac{x_N^A x_Y^B x_K^C}{A!B!C!} F_{A,B,C}(4,1)[3 F_{A,B,C}(-2,1) - F_{A,B,C}(2,1)]$ (verified in exact rational arithmetic in `verify.py` up to degree 8).
     2. Pairing $\pm r$ shows the ratio $\widetilde{T}_r(-2,1)/\widetilde{T}_r(2,1) = \frac{\alpha(r)+\beta(r)}{1+\alpha(r)\beta(r)}$ is nonincreasing in $r$, so $d_r = 3\widetilde{T}_r(-2,1) - \widetilde{T}_r(2,1)$ changes sign at most once (from $\ge 0$ to $\le 0$).
     3. Vandermonde's identity gives the total sum $S_\infty = \binom{2s+1}{s}\frac{2(s-1)}{s+2} \ge 0$ for all $A + C = 2s + 1 \ge 3$; hence every partial sum $S_R \ge 0$, and Abel summation against the nonincreasing weights $\binom{B}{(B+r)/2}$ proves $3 F_{A,B,C}(-2,1) - F_{A,B,C}(2,1) \ge 0$ for every term (and strictly $>0$ at $(5,1,0)$), proving $S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$ identically.
   - **Global monotonicity in $V_c$ is withdrawn as a theorem and disproved for general densities:** We provide an explicit counterexample in `SOLUTION.md` and `verify.py`: for $(n_N, n_Y, n_K) = (10^{-3}, 10, 10^{-3})$, $S_3^{\rm CSM}/S_3^{\rm GC}$ drops to **$2.469185$** at $V_c = 0.04642$ and then *rises* back to **$2.994205$** at $V_c = 21.54$ (always strictly inside $(1, 3)$). Monotonic decrease is now stated strictly as a **numerical property along the physical 78-species HRG ray** at $T_{\rm ch} = 156.5\text{ MeV}$ (verified across $V_c \in [10^{-4}, 10^5]\text{ fm}^3$), and we note that the CSM no-go conclusion requires only the analytically proved lower bound $> 1$.

---

## Point 3: Omitted Three-Body EFT Hypertriton Variant in pp Comparison

**Reviewer request:** Show both the two-body Congleton hypertriton and the three-body EFT variant ($S_3 = 0.257$ and $0.240$ vs. ALICE $0.133 \pm 0.055$ and $0.144 \pm 0.042$, $\approx 2.3\sigma$) in the table and summary, and soften the claim that the parameter-free framework matches the data.

**Changes made:**
1. **Added the 3-body EFT variant (`Q_Lambda = 2.50 fm^-1`) side-by-side with 2-body Congleton (`Q_Lambda = 1.17 fm^-1`) everywhere:**
   - Added the `S_3 (3b EFT)` column directly into the main Section 3C comparison table in `SOLUTION.md`.
   - Reported both variants with exact $\sigma$ deviations in `## Result`, `## Derivation` (§3C & §4C), `## Verification`, `## Comparison with known results`, and the verbatim benchmark block of `verify.py`:
     - **ALICE pp MB ($0.133 \pm 0.055$):** 2-body Congleton $= \mathbf{0.131}$ ($0.03\sigma$); 3-body EFT $= \mathbf{0.257}$ (**$2.27\sigma$ tension**).
     - **ALICE pp HM ($0.144 \pm 0.042$):** 2-body Congleton $= \mathbf{0.161}$ ($0.40\sigma$); 3-body EFT $= \mathbf{0.240}$ (**$2.26\sigma$ tension**).
     - **ALICE Pb–Pb 2.76 TeV ($0.570 \pm 0.170$):** 2-body Congleton $= 0.439$ ($0.77\sigma$); 3-body EFT $= 0.463$ ($0.63\sigma$).
     - **Pb–Pb 5.02 TeV Wigner-dressed PCE ${}^3_\Lambda\text{H}/\Lambda$ (§4C):** $0.561\times\text{SHM}$ ($1.78\times$ suppression, 2b) and $0.593\times\text{SHM}$ ($1.69\times$ suppression, 3b EFT).
2. **Softened and qualified the match claims throughout `SOLUTION.md`:** Replaced "simultaneously unifies all ALICE and STAR double ratios with zero free parameters" with a transparent discussion explaining that while the consistent 3D+6D full quantum Wigner framework eliminates the $9.5\text{–}13.8\sigma$ small-$R$ divergence of STAR's mixed ansatz and matches pp HM $N_t N_p/N_d^2$ ($0.00\sigma$) and Pb–Pb $S_3$ ($0.63\text{–}0.77\sigma$), small-system pp $S_3$ remains strongly sensitive to the short-distance $d\text{--}\Lambda$ probability ($P(r<3\text{ fm}) = 0.201$ vs $0.278$), leaving an open $\sim 2.3\sigma$ tension for the 3-body EFT parametrization (and slight non-monotonicity between pp MB and pp HM) alongside $B_\Lambda$ and non-factorized 3-body uncertainties.
