# Summary of Revisions for PC-008184 (PC-8184, GitHub Issue #13076)

This document details all changes made to `SOLUTION.md` and `verify.py` in response to the three reviewer requests on GitHub issue `#13076`.

---

## Reviewer Request 1: Withdraw the "exact" label of $\mathcal{F}_{\rm NC}$, state its validity condition, and test near the pole at $E_+ \approx 123.6\text{ meV}$

> *"1. Please restrict or withdraw the 'exact' label of F_NC (Result 1 and Derivation 2.A): for lambda_D=20 meV, dG-lambda_D=300 meV, lambda_A=100 meV and opposite-sign displacements it diverges at E+ of about 123.6 meV, and your run_lmfe_fast gives k/k0 of about 9 at E+=124 meV. State a validity condition and test it near this region."*

### Changes Made
1. **Withdrew the `'exact'` label everywhere:** Removed `'exact'` from $\mathcal{F}_{\rm NC}$ in `Result §1`, `Derivation §2.A`, `Verification`, `Comparison with known results §2(iv)`, and `verify.py` (CHECK 5C). Relabeled $\mathcal{F}_{\rm NC}(E_+)$ accurately as the **perturbative off-resonant (stationary-phase / superexchange) Non-Condon transition-state factor** (and similarly clarified the $O(V_{DA}^2)$ Gaussian-bath scope of the Lindblad–Voigt formula and renamed Result §1 heading from *"Exact Separate Rates"* to *"Four-Channel Rates"*).
2. **Derived the algebraic pole structure and regulating scales (`Derivation §2.A`):**
   - Showed that in the $N\to\infty$ collective limit, $\mathcal{F}_{\rm NC}(E_+)$ arises from adiabatically eliminating the local intermediate donor state $|D_j\rangle$ in the local $2\times 2$ block $H_{\rm loc}(x) = \begin{pmatrix}-srx & V_{DA} \\ V_{DA} & D_0 - x\end{pmatrix}$ at the unperturbed UP–acceptor crossing $x^* = D_0 - E_+ = \Delta E_{+A}^0$, where $r = \sqrt{\lambda_D/\lambda_A}$, $s = \operatorname{sign}(R_D^0 R_A^0) = \pm 1$, and $D_0 = \Delta G - \lambda_D + \lambda_A$.
   - Proved the identity $E_+ - \delta E_{D,j}^* = E_+ + s r \Delta E_{+A}^0 = (1 - s r)(E_+ - E_{\rm cross}^{DA}(s))$, demonstrating that the algebraic pole $E_+^* = \frac{-sr D_0}{1 - sr} \equiv E_{\rm cross}^{DA}(s)$ coincides **precisely** with the bare donor–acceptor diabatic crossing energy (a three-state degeneracy $E_+ = E_{D_j}(R_j^*) = E_{A_j}(R_j^*)$). For $\lambda_D = 20\text{ meV}, \Delta G - \lambda_D = 300\text{ meV}, \lambda_A = 100\text{ meV}$, opposite-sign ($s = -1$), this gives $E_+^* = 100(\sqrt{5}-1) = 123.6068\text{ meV}$ (and noted that same-sign displacements $s = +1$ also exhibit the pole whenever $\lambda_D > \lambda_A$ or $D_0 < 0$).
   - Diagonalized $H_{\rm loc}(x)$ directly in $V_{DA}$ to obtain the crossing discriminant $\Delta = (E_+ - \delta E_{D,j}^*)^2 + 4 s r V_{DA}^2$, showing that for $s = -1$ an adiabatic avoided-crossing gap opens for $|E_+ - \delta E_{D,j}^*| < 2(\lambda_D/\lambda_A)^{1/4} V_{DA}$ ($= 13.37\text{ meV}$, i.e., $E_+ \in [114.4, 132.8]\text{ meV}$).
3. **Stated explicit quantitative validity conditions (`Result §1`, `Derivation §2.A`, `verify.py` `f_nc_pert`):**
   $$E_+ - \delta E_{D,j}^* > 0, \qquad \eta_{\rm NC} \equiv \frac{\max\!\big(2(\lambda_D/\lambda_A)^{1/4}V_{DA},\;\sigma_{\rm dyn},\;2|X_+|E_+/\sqrt{N}\big)}{E_+ - \delta E_{D,j}^*} \ll 1, \qquad E_+ \gtrsim 5\sigma_{\rm dyn},$$
   where $\sigma_{\rm dyn} = \sqrt{2\lambda_D k_B T} = 32.15\text{ meV}$ is the thermal donor fluctuation width and $2|X_+|E_+/\sqrt{N} = 12.36\text{ meV}$ ($N=200, E_+ = E_+^*$) is the finite-$N$ single-impurity splitting. For $E_+ \le E_+^*$ ($E_+ - \delta E_{D,j}^* \le 0$), the coordinate reaches the UP–donor resonance $x_{\rm pole} = E_+/r$ before $x^*$, activating hot sequential transfer $|+\rangle \to |D_j^{\rm hot}\rangle \to |A_j\rangle$.
4. **Added full validity and near-pole benchmark in `verify.py` CHECK 5C:**

| $E_+$ (meV) | Regime | $E_+ - \delta E_{D,j}^*$ (meV) | $\eta_{\rm NC}$ (opp) | L-MFE $k_-/k_0$ ($0.25\text{ ps}$) | Pert. $\mathcal{F}_{\rm NC}^{\rm opp}$ | L-MFE $k_+/k_0$ ($0.25\text{ ps}$) | Pert. $\mathcal{F}_{\rm NC}^{\rm same}$ |
|---:|---|---:|---:|---:|---:|---:|---:|
| 400.0 | VALID | 400.00 | 0.10 | 0.98 | 1.00 | 0.990 | 1.000 |
| 300.0 | VALID | 255.28 | 0.13 | 1.35 | 1.38 | 0.761 | 0.757 |
| 250.0 | VALID | 182.92 | 0.18 | 1.75 | 1.87 | 0.653 | 0.622 |
| 200.0 | BREAKDOWN | 110.56 | 0.29 | 2.72 | 3.27 | 0.550 | 0.477 |
| 150.0 | BREAKDOWN | 38.20 | 0.84 | 6.21 | 15.42 | 0.557 | 0.328 |
| **124.0** | **BREAKDOWN (near pole $123.61$)** | **0.57** | **56.50** | **8.82** | **47,483.87** | **0.717** | **0.251** |
| 100.0 | PAST-POLE | $-34.16$ | $\infty$ | 9.15 | 8.57 | 0.757 | 0.182 |

- At $E_+ = 124\text{ meV}$, `run_lmfe_fast` reproduces the reviewer's $k_-/k_0 \approx 9$ (`8.82` on $0.25\text{ ps}$), while the UP-normalized steady-state slope on $0.2$–$1.0\text{ ps}$ (removing the $t=0$ virtual Franck–Condon admixture $P_A^{\rm virt} \sim 2|X_+|^2 V_{DA}^2/(\Delta E_{+A}^0)^2 \approx 1.3\times 10^{-3}$) gives finite $k_{-,\rm ss}/k_{\rm Marcus} = 59.0\times$ (vs diverging $\mathcal{F}_{\rm NC}^{\rm opp} = 4.75\times 10^4$).
- Also explicitly verified both the $V_{DA}$ regulator ($V_{DA} = 1, 10, 20\text{ meV} \Rightarrow k_-/k_0 = 19.07, 8.82, 4.79$) and finite-$N$ regulator ($N = 50, 200 \Rightarrow k_-/k_0 = 7.45, 8.82$) at $E_+ = 124\text{ meV}$.

---

## Reviewer Request 2: Remove hardcoded $k_{+\to\mathcal{D}} = 2.0\text{ ps}^{-1}$ in CHECK 6A and recompute Theorem 3 with the model's self-consistent rate

> *"2. Please derive k_UP->D = 2.0 ps^-1 used in CHECK 6A of verify.py, or recompute Theorem 3's 22.8x and 471x factors with the model's own rate (about 0.09 ps^-1 from your golden-rule formula at g=150 meV, lambda_D=20 meV), which changes both factors and makes k_CW non-monotonic in Q."*

### Changes Made
1. **Removed the ungrounded hardcoded rate:** In `previous/verify.py` line 746, `k_pD = 2.0` was hardcoded (apparently confused with the $\lambda_D = 50\text{ meV}$ non-perturbative L-MFE value $2.49\text{ ps}^{-1}$ in CHECK 5A). At $g_{\rm col} = 150\text{ meV}, \delta_c = 0, \lambda_D = 20\text{ meV}$ ($N=1000$, GOA bath), the model's own quantum golden-rule rate is $k_{+\to\mathcal{D}}^{\rm QM} = 0.089625\text{ ps}^{-1}$ (and we added a live L-MFE benchmark in CHECK 5A at $g=150, \lambda_D=20\text{ meV}$ confirming $k_{+\to\mathcal{D}}^{\rm L\text{-}MFE} = 0.0373\text{ ps}^{-1}$ at $N=200$, below quantum FGR $0.0893\text{ ps}^{-1}$). Replaced `verify.py` CHECK 6A with `solve_cw_3state`, which uses `r["k_pD"] = 0.089625 ps^-1` directly from `solve_4channel` (with algebraic verification of $\Phi_A^{\rm CW} \equiv \Phi_A^{\rm pulsed}$ to $<10^{-14}$ and closed-form $k_{\rm MFPT}$ to $<10^{-12}$).
2. **Derived the non-monotonic turnover $Q^*$ analytically (`Derivation §3`, `Result §2` Theorem 3):**
   $$Q^* \approx \omega_c\left(\frac{|C_+|^2 f_{\rm ph}^{\mathcal{D}}}{2(V_l/\hbar)^2 k_{+\to\mathcal{D}}}\right)^{1/3} = 37.46 \qquad (\text{numerical eigenvalue peak } Q^* = 36.93,\; 1.44\%\text{ difference}),$$
   matching the non-monotonic $k_f(Q)$ turnover reported in Koessler et al. (Chem. Sci. 2025, Fig. 4b,d, peaking near $Q=50$ for $\lambda_D=20\text{ meV}$), and explicitly accounted for the $1.44\%$ shift from neglected subleading MFPT terms ($37.46 \to 37.99$) and the $2.6\%$ difference between $k_{\rm MFPT}$ and $\lambda_{\min}(-W)$ ($37.99 \to 36.93$).
3. **Recomputed all Theorem 3 numbers (Before vs. After):**

| Quantity (Set II, $g=150, \delta_c=0, \lambda_D=20\text{ meV}, V_l=10\text{ meV}$) | Previous (hardcoded $k_{+\to\mathcal{D}}=2.0\text{ ps}^{-1}$) | Revised (self-consistent $k_{+\to\mathcal{D}}^{\rm QM}=0.089625\text{ ps}^{-1}$) |
|---|---|---|
| Behavior of $k_{\rm CW}(Q)$ on $Q \in [10, \infty]$ | Apparently monotonic (turnover hidden below $Q \approx 13$) | **Strictly non-monotonic**, peaking at $Q^* = 36.93$ (analytic $37.46$) |
| $k_{\rm CW}(Q=\infty)$ / $P_A(10\text{ ns})$ / $\Phi_A(\infty)$ | $1.316\times 10^{-6}\text{ ps}^{-1}$ / $0.0162$ / $1.303\times 10^{-2}$ | $7.525\times 10^{-6}\text{ ps}^{-1}$ / $0.1329$ / $7.461\times 10^{-2}$ |
| **At peak $Q^* = 36.93$:** $k_{\rm CW}$ gain / $P_A(10\text{ ns})$ gain / $\Phi_A$ collapse | *(not reported; $Q=10$ was max sampled)* | **$31.5\times$** ($2.374\times 10^{-4}\text{ ps}^{-1}$) / **$6.84\times$** ($0.9092$) / **$734\times$** ($1.017\times 10^{-4}$, $9.8\times 10^3$ photons/A) |
| **At $Q = 10$ ($< Q^*$):** $k_{\rm CW}$ gain / $P_A(10\text{ ns})$ gain / $\Phi_A$ collapse | $22.8\times$ / $16.1\times$ / $471\times$ | **$7.01\times$** ($5.276\times 10^{-5}\text{ ps}^{-1}$, down $4.50\times$ from $Q^*$) / **$3.09\times$** ($0.4101$) / **$2712\times$** ($2.751\times 10^{-5}$, $3.6\times 10^4$ photons/A) |
| Voigt low-$Q$ cross-check ($k_{+\to A}^{\rm Voigt}(\Gamma_+)$) | *(not checked)* | Non-monotonic peak at $Q^*_{\rm Voigt} = 20.94$: $395.4\times$ rate gain vs $67.7\times$ yield collapse ($234.8\times$ vs $80.7\times$ at $Q=10$); $\Phi_A^{\rm CW} \equiv \Phi_A^{\rm pulsed}$ preserved |

---

## Reviewer Request 3: Correct "Comparison with known results" 2(i) and Theorem 1 regarding Koessler et al.'s matter-character scaling

> *"3. Please correct 'Comparison with known results' 2(i) and Theorem 1: Koessler et al. state that the UP-to-dark rate is proportional to UP matter character and also note the acceptor-rate reduction, which agrees with your formulas, so quote the specific statement you dispute or drop the claim of refutation."*

### Changes Made
1. **Dropped the false claim of refutation:** Checked the full text of Koessler et al. (Chem. Sci. **16**, 11644, 2025, PMC12127852) and removed *"refutes the qualitative claim (p. 12)..."* from `Comparison with known results §2(i)` and the corresponding wording in `Result §2` Theorem 1.
2. **Quoted Koessler et al.'s exact statements and credited agreement:** In `Comparison with known results §2(i)`, quoted both statements from Koessler et al.'s Fig. 5a discussion verbatim:
   - *"While there is some rate reduction at positive detunings due to the decrease of UP matter character $\sin^2\Phi$, this reduction is only $\sin^2\Phi(\delta_c = 350\text{ meV})/\sin^2\Phi(\delta_c = 0\text{ meV}) \approx 0.24$..."*
   - *"...the decrease of UP matter character at positive detunings also decreases the transfer rate from the UP to the dark states since that rate is proportional to the UP matter character."*
   Explicitly noted that both statements agree directly with our $|X_+|^2 = \sin^2\Phi$ prefactors in $k_{+\to A}$ and $k_{+\to\mathcal{D}}$.
3. **Reframed Theorem 1 accurately as an iso-gap extension:** Clarified that Theorem 1 extends Koessler et al.'s fixed-$g_{\rm col}$ detuning scan to **iso-gap curves** (fixed $E_+$, trading $\delta_c$ against $g_{\rm col}$): the shared $|X_+|^2$ prefactor cancels identically out of the branching ratio $k_{+\to A}/k_{+\to\mathcal{D}}$ in the weak-disorder collective limit (so branching gains at fixed $g_{\rm col}$ arise purely from widening $E_+$, not from lowering $|X_+|^2$), while achieving a target gap $E_+$ via positive detuning instead of larger collective coupling is strictly dominated on both forward rate $k_{+\to A}$ and yield per absorbed photon $\Phi_A$ (incurring the $(g_{\rm col}/E_+)^2(\omega_c^{\rm res}/\omega_c^{\rm det})$ cavity-leakage penalty, $4.88\times$–$6.18\times$ lower peak $\Phi_A$ at $g_{\rm col}=150\text{ meV}, Q=100$, the $32\%$ level-repulsion penalty at $\sigma_{\rm stat}=E_+/4$, and LP dissolution when $E_- \lesssim \sigma_{\rm stat}\sqrt{2\ln N}$).

---

## Additional Cleanups Audited from Primary Sources
- Added a `# Title` heading to `SOLUTION.md` and confirmed it contains strictly the 7 required `##` sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`).
- Updated `Comparison with known results §1` to reference issue `#13076` accurately rather than stating zero issues exist.
- Verified Fei et al. (JPCL 17, 790, 2026, Table 1) from the downloaded PDF: corrected the last-digit typo `k3_l = 0.0296` $\to$ `0.0295` in `verify.py` CHECK 6H (yield unchanged at `0.680`) and clarified in `SOLUTION.md` that $1.99\times$ is the competing non-CT decay ratio $k_3^{\rm UP}/k_3^{\rm bare}$ (raising total decay $k_2+k_3$ by $1.72\times$).
- Added direct verification of the hardware-capped $g_{\rm col}=150\text{ meV}$ peak positive-detuning $\Phi_A$ penalty ($4.88\times$–$6.18\times$ across GOA/BO/DL) in `verify.py` CHECK 2, and direct verification of the Strong-uphill Region I range ($68.1\%$–$80.2\%$ across $Q=100$–$366$ and all three baths) in `verify.py` CHECK 6G.
- Corrected the closed-form 3-state MFPT denominator in `Derivation §3` (`1 +` $\to$ `2 +` and included `+ k_{+\to A}` inside the squared pumping term, verified to $<10^{-12}$ in `solve_cw_3state`).
- Fixed 3D-isotropic orientational factors in `verify.py` `solve_4channel` (`orient_3D=True`) to match Lai et al. (JCP 164, 024103, 2026, Eqs. 47a–c) with $\Delta\tilde{N} = 9/5$, restoring phonon detailed balance to $<10^{-10}$ for both aligned and 3D-isotropic ensembles (asserted directly inside `solve_4channel`).
- Clarified same-sign $\mathcal{F}_{\rm NC}$ poles ($\lambda_D > \lambda_A$ or $D_0 < 0$) and short-time ($0.25\text{ ps}$) virtual Franck–Condon admixture at $E_+ \le 150\text{ meV}$; corrected the BO spectral-density peak upper bound (`158–174` $\to$ `158–175 meV`), NE-FGR convergence wording (`0.01%` $\to$ `<0.01%`), slow-modulation parameter range (`for \lambda_D = 10–50 meV`), and Mauro et al. (2021) phrasing (`restricted their numerical kinetics to \delta_c = 0`).
- Cited Mandal et al. (JPCB 2020) in `Derivation §1` for the solvent coordinate parameters, removed two uncited/unopened entries from `## Sources` (so all 12 listed sources are opened and cited), removed an unverified equation-number citation to Lai et al. (JCP 2024 Eq. 21/29), and trimmed unjustified `'exact'` buzzwords across `SOLUTION.md` and `verify.py`.
- Added a static-disorder vs. vibrational-phonon crossover calculation ($\Gamma_{+\to\mathcal{D}}^{\rm stat}(\sigma_{\rm stat}^*) = k_{+\to\mathcal{D}}^{\rm ph}$) in `verify.py` CHECK 4 (and `SOLUTION.md` Result §1, Derivation §2.D, Verification) across GOA, BO, and DL baths at $E_+ = 150, 300\text{ meV}$, certifying perturbative detuning-invariance of $\sigma_{\rm stat,FGR}^*$ ($60.42, 99.70, 92.71\text{ meV}$ at $E_+=300\text{ meV}$), non-perturbative level-repulsion advantage of resonant coupling ($\sigma_{\rm stat,pole}^* = 62.03, 113.10, 102.57\text{ meV}$ resonant vs $61.08, 105.14, 96.74\text{ meV}$ detuned), and the GOA $<$ DL $<$ BO hierarchy.
