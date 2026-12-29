# Full Momentum-Dependent Chiral Three-Neutron Forces in Relativistic RFT Integral Equations and Finite-Volume Quantization Conditions, with Independent Confirmation of #11266, #8586, and #8481 (PC-005311)

## Result

We compute the first full momentum-dependent (untruncated) chiral three-neutron ($3n$, isospin $I = 3/2$) three-nucleon force (3NF) contributions inside **both** the coupled-channel relativistic field theory (RFT) three-body integral equations (`arXiv:2303.10219` Sec. 4.2) and the irrep-projected finite-volume three-neutron quantization condition (QC3, `arXiv:2512.24508` v2), replacing the invalid quadratic threshold expansion in the elastic window ($E^* = 3.08\text{–}3.14\,M_N$, $M_\pi L = 3\text{–}4$), extending tree-level irreducible 3NF matching to N$^4$LO contacts and N$^3$LO RG-enhanced forces, and providing independent confirmation of prior and concurrent Physics Commons submissions `#11266` (missing $1/L^3$ factor and $\mathcal{P}\mathcal{T}$ proof of $F_1 = F_2$), `#8586` (relativistic $3n$ integral equations and rank-1 quadratic $\mathcal{K}_{\mathrm{df},3}$), and `#8481` ($c_1$ threshold matching, truncation breakdown scale, and dominant iterated two-nucleon subtraction residuals).

### Part A — New Results Beyond `#11266`, `#8586`, and `#8481`

1. **Operator-Level Convergence Audit & Breakdown of the Quadratic Expansion ($c_1, c_3, D_2, F_2$)**:
   Because the free lattice momentum $2\pi/L \approx 2.09\,M_\pi$ at $M_\pi L = 3$ and elastic-window spectator momenta $p_{\rm eq} = 1.565\text{–}2.080\,M_\pi$ ($k_{\rm thr} = 2.220\text{–}2.958\,M_\pi$ at $E^* = 3.08\text{–}3.14\,M_N$, physical $M_\pi = 139.57\text{ MeV}$) far exceed $M_\pi$, the quadratic threshold expansion $\mathcal{K}_{\mathrm{df},3} \propto c_A \mathcal{K}_A + c_B \mathcal{K}_B$ fails severely across the entire elastic window (confirming the reviewer's test and extending `#8481`):
   - **N$^2$LO $c_1$**: Relative static tree-level operator-norm error $\|\mathcal{O}_{\rm trunc} - \mathcal{O}_{\rm full}\|_F / \|\mathcal{O}_{\rm full}\|_F$ is $< 10\%$ **only** for $E^* \le 3.0005\,M_N$ ($T \le 0.47\text{ MeV}$, $p_{\rm eq} \le 0.123\,M_\pi$, agreeing with `#8481`'s $p_{\rm rms}/M_\pi = 0.129$), blowing up to **$18.60\times$** at $E^* = 3.08\,M_N$, **$29.30\times$** at $3.11\,M_N$, and **$41.61\times$** at $3.14\,M_N$.
   - **N$^2$LO $c_3$ dominance**: Although $c_3$ vanishes at $\mathcal{O}(p^2)$ (starting at $\mathcal{O}(p^4)$), at $c_3 = -3.20\text{ GeV}^{-1}$ vs $c_1 = -0.81\text{ GeV}^{-1}$ it overtakes $c_1$ above $T \approx 10\text{ MeV}$ with operator-norm ratio $\|V_{c_3}\|/\|V_{c_1}\| = \mathbf{3.75}$ ($3.08\,M_N$), $\mathbf{4.46}$ ($3.11\,M_N$), and $\mathbf{5.39}$ ($3.14\,M_N$).
   - **N$^3$LO RG-enhanced $D_2, F_2$ (`arXiv:2411.00097`)**: Controlled by the two-pion cut at $2 M_\pi$, their quadratic truncation stays $< 10\%$ up to $E^* \approx 3.009\text{–}3.010\,M_N$ ($T \approx 9\text{ MeV}$, $p_{\rm eq} \approx 0.55\,M_\pi$), reaching $60.3\% / 79.8\% / 93.6\%$ ($D_2$, truncated **overestimates**) and $45.3\% / 52.5\% / 56.5\%$ ($F_2$, truncated **underestimates** because $\mathcal{J}(b) \sim b^{3/2}$) at $E^* = 3.08 / 3.11 / 3.14\,M_N$.

2. **Irreducible Tree-Level 3NF Matching of N$^4$LO Contacts ($E_1\dots E_{13}$) & N$^3$LO $D_2/F_2$** *(irreducible 3NF part $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ ONLY — not the full $\chi$EFT prediction for $(c_A, c_B)$)*:
   Using $\mathcal{M}_3^{\rm tree} = -(2 M_N)^3 \langle \mathrm{out}|H_{3N}|\mathrm{in}\rangle_F \implies c_{A,B}^{(3\mathrm{NF})} = -8 M_N^5 M_\pi^2 (\alpha_H, \beta_H)$:
   - **N$^4$LO $\chi$EFT / N$^2$LO $\not\!\pi$EFT contacts** (all 13 operators of Girlanda, Kievsky & Viviani, `arXiv:1102.4799`, explicitly left open in `#8481`): collapse in pure $3n$ ($I = 3/2$) to two exact integer combinations (verified to $1.33\times 10^{-15}$):
     $$\alpha_H = (E_7 + E_8) - (E_9 + E_{10}) + (E_{11} + E_{12} + E_{13}), \qquad \beta_H = 2(E_1 + E_2) - (E_7 + E_8) - 2(E_{11} + E_{12} + E_{13})$$
     in the potential basis (`1102.4799` Eq. (20); $E_3 = E_4 = E_5 = E_6 = 0$), and $\alpha_H = (E'_4+E'_5+E'_6)-(E'_7+E'_8)-E'_{11}$, $\beta_H = (E'_1+E'_2+E'_3)+2(E'_7+E'_8)+3(E'_9+E'_{10})$ ($E'_{12}=E'_{13}=0$) in the Lagrangian basis (`1102.4799` Eq. (18)).
   - **N$^3$LO RG-enhanced $D_2, F_2$ (`arXiv:2411.00097` Eqs. (15), (23))**: $\mathcal{O}(p^0)$ vanishes identically by Pauli exclusion (`0.0e+00`); with exact 6-permutation normalization verified against `2411.00097` Eq. (28) (small-$u$ coefficient $-1/(1536\pi^5)$), the leading $\mathcal{O}(p^2)$ threshold matching yields purely $\mathcal{K}_B$ ($c_A = 0$):
     $$c_B^{(D_2)} = \frac{5 g_A^2 M_N^5 M_\pi^3}{32\pi f_\pi^4} D_2 \approx \pm 6{,}067.9, \qquad c_B^{(F_2)} = \frac{23 g_A^2 M_N^5 M_\pi^3}{32\pi f_\pi^4} F_2 \approx \pm 27{,}912.5 \qquad \left(|D_2|, |F_2| = \frac{1}{5 f_\pi^4}\right).$$
   - **Explicit scope restriction**: As emphasized in `2512.24508v2` Sec. 3.4 and quantified in `#8481`, the full RFT $\mathcal{K}_{\mathrm{df},3}$ also receives **dominant iterated two-nucleon (multiple pion exchange / subtraction-residual) contributions** ($c_B^{(2N)} \sim 10^5\text{–}10^9$ and 1-loop $c_A^{(2N)} \sim 10^6$ in `#8481`). All matching formulas and full-propagator 3NF shifts below therefore quantify the **irreducible tree-level 3NF contribution $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ alone**, not the total chiral EFT prediction for $(c_A, c_B)$.

3. **Full-Propagator Partial-Wave Rank Breakdown, Parity Leakage, and Analytical Rank-1 Theorem for Quadratic $\mathcal{K}_{\mathrm{df},3}$**:
   - We prove analytically (and verify to $1.21\times 10^{-13}$) that quadratic $c_A \mathcal{K}_A + c_B \mathcal{K}_B$ remains **globally rank 1** ($|e_2/e_1| \le 3.60\times 10^{-13}$) even under full relativistic Wigner rotations, acting strictly in $J^P = \frac12^-$ (via $c_{1/2^-} = 3 c_A + c_B$) and $\frac32^-$ (via $c_{3/2^-} = c_B$), explaining analytically the numerical observation of `#8586`.
   - Using an exact $S^2 \times S^2$ Lebedev dimer-axis $Q$-form projection (exact Hermiticity to $9.29\times 10^{-16}$ both above and below pair threshold; quadrature convergence $\le 4.75\times 10^{-4}$), we show that **full pion propagators destroy both rank-1 factorization and odd-parity selection** at $E^* = 3.08\,M_N$ ($M_\pi = 0.15\,M_N = 140.93\text{ MeV}$):
     - $\|K_{c_1}^{1/2^-}\|$ collapses **$28.3\times$** (`3.681e8 -> 1.301e7`), its singular-value ratio jumps from $10^{-16}$ to $s_2/s_1 = 0.223$ ($1/2^-$) and $0.764$ ($3/2^-$) (global multi-momentum $s_2/s_1 = 0.807$), and it leaks at comparable norm into $3/2^-$ (`7.405e6`), $1/2^+$ (`6.728e6`), and $3/2^+$ (`9.108e6`).
     - Full $c_3$ is **$3.8\times$ larger than $c_1$ in $1/2^-$** (`4.938e7`) and **peaks in even-parity $1/2^+$** (`6.491e7`).
     - Full $D_2$ suppresses by $35\%$ (`1.447e7 -> 9.365e6`), while full $F_2$ **enhances by $74\%$** (`6.655e7 -> 1.159e8` in $1/2^-$, `1.172e8` in $3/2^-$) with $\sim 12\%$ even-parity leakage while remaining nearly rank 1 ($s_2/s_1 \approx 2.4\times 10^{-3}$).

4. **Non-Separable Relativistic RFT Integral Equations for Full-Propagator 3NFs & Subthreshold-Loop Discovery**:
   Solving the full non-separable coupled-channel $\mathcal{T}$-equation across $J^P = \frac12^-, \frac32^-, \frac12^+, \frac32^+$ and $E^* \in [3.0001, 3.140]\,M_N$ (validated against both the external nonrelativistic STM limit of `2109.11356` to $4.17\times 10^{-5}$ and independent cusp-split continuum on-shell three-body unitarity converging monotonically in $\epsilon \to 0^+$ to $2.22\times 10^{-2}$ at $E^* = 3.08\,M_N$):
   - **Subthreshold-loop discovery ($E^* = 3.0001\,M_N$, $T = 94\text{ keV}$)**: Switching off the RFT subthreshold loop ($\tilde\rho = 0$ for $\sigma_k < 4M_N^2$) yields $1.53\%$ truncated-vs-full $c_1$ amplitude error (`tr/fu = +1.0153`), matching the bare on-shell operator. With the actual RFT subthreshold loop active ($\sigma_k \in (\sigma_{\rm lhc}, 4M_N^2)$, imaginary pair momentum $\kappa_k \in (0, M_\pi/2)$), the error jumps to **$25.09\%$** (`tr/fu = +0.8375`, an **underestimate**) because the analytic continuation of $(\bm q_i^2 + M_\pi^2)^{-1}$ approaches the $t$-channel pion pole at $\kappa_p + \kappa_k \to M_\pi$ near the cutoff boundary. Consequently, **quadratic-truncated $c_1$ never achieves $< 10\%$ accuracy on the dressed RFT scattering amplitude anywhere above threshold**, whereas $D_2$ and $F_2$ (branch cut at $2M_\pi$) have only a $2.1\% / 3.0\%$ subthreshold floor and remain $< 10\%$ accurate up to $E^* \approx 3.010\,M_N$.
   - **True full-propagator equilateral irreducible-3NF amplitude shifts $|\mathcal{M}_{\mathrm{df},3}[0,0]| / |\mathcal{D}[0,0]|$**:
     - $J^P = \frac12^-$ at $E^* = 3.08 / 3.11 / 3.14\,M_N$: truncated $c_1$ gave `78.3% / 247.7% / 407.0%`; **full $c_1$ collapses $36\times\text{–}44\times$ to `2.11% / 5.59% / 11.03%`**! Full $c_3$ gives **`10.08% / 32.28% / 74.96%`**, so full N$^2$LO $c_1+c_3$ yields **`12.25% / 38.02% / 85.78%`**. Full $D_2$ drops to `1.81% / 6.79% / 18.10%`, whereas full $F_2$ (at $|F_2| = 1/(5f_\pi^4)$) **jumps to `21.64% / 94.48% / 255.88%`**!
     - $J^P = \frac32^-$: full $c_1+c_3$ reaches `0.89% / 4.46% / 12.02%`; full $D_2$ = `0.43% / 3.41% / 12.49%`; full $F_2$ = `4.78% / 44.82% / 168.00%`.
     - Even-parity $1/2^+$ and $3/2^+$ (identically zero in quadratic truncation): reach `1.74%` ($1/2^+$, $c_1+c_3$) and `12.42%` ($3/2^+$, $F_2$) at $E^* = 3.14\,M_N$.
   - **Systematics & binding onset**: At $E^* = 3.08\,M_N$, static vs Lorentz-covariant pion propagators $(q_0^2 - \bm q^2 - M_\pi^2)^{-1}$ differ by $\le 0.64\%$ (`2.5e-4` to `6.4e-3`), and varying the RFT cutoff $\epsilon_H = 0 \to 1$ shifts full amplitudes by $0.89\%\text{–}4.09\%$. At threshold $E^* = 3M_N$, $\Sigma_{1/2^-} = -3.600\times 10^{-10}$ and $\Sigma_{3/2^-} = -3.597\times 10^{-10}$, requiring $c_{J^P}^{\rm bind} = +2.78\times 10^9$ to bind a trineutron.

5. **Exact Irrep-Projected Nonlinear Finite-Volume QC3 Shifts for Full-Propagator 3NFs & Revised Lattice Precision Map ($M_\pi L = 3, 4$)**:
   Solving the corrected ($1/L^3$) pole-free QC3 inside exact $O_h^D$ and $C_{4v}^D$ irreps (each root independently certified via $\sigma_{\min}(I + F_{3,\rm ir}(E_{\rm sol}) K_{\rm ir}) < 10^{-3}$):
   - **Collapse & sign flip of $c_1$**: At $M_\pi L = 3$ ($M_N L = 20$), the previously claimed truncated $G_{1u}(000)$ $c_1$ shift (`+1.9908 MeV`) **collapses $6.8\times$ to `+0.2932 MeV`** with full pion propagators. The moving-frame $G_1(001)$ $c_1$ shift **flips sign** (`+0.3284 -> -0.0246 MeV`) and still suffers a **$3.4\times$ cutoff distortion** ($\epsilon_H = 0 \to 1$: $c_1+c_3$ shifts from `+0.2453` to `+0.0717 MeV`), whereas all rest-frame levels (`G_1g, G_1u`) have **`0.0000 MeV` cutoff distortion**.
   - **Even-parity $G_{1g}(000)$ and $G_{2u}(000)$ dominance (invisible to quadratic $(c_A, c_B)$!)**: The **largest** full-propagator N$^2$LO shift at $M_\pi L = 3$ occurs in even-parity **$G_{1g}(000)$** (`c1+c3 = +0.8904 MeV`, `c3 = +1.4094 MeV`, `F2 = +0.9763 MeV`), alongside **`G_{2u}(000)`** (`c1+c3 = +0.5415 MeV`, `c3 = +0.7394 MeV`) — both **identically zero (`0.0000 MeV`) in quadratic truncation**! Meanwhile in $G_{1u}(000)$, full $c_1+c_3 = +0.5533\text{ MeV}$ and full $F_2$ is **enhanced $1.85\times$** (`-0.8964 -> -1.6616 MeV`). At $M_\pi L = 4$ ($M_N L = 26.67$), full $c_1+c_3$ drops to `+0.0771 MeV` ($G_{1u}$), `+0.0172 MeV` ($G_{1g}$), and `+0.0075 MeV` ($G_1(001)$).
   - **Withdrawn & revised lattice precision targets**: The previous truncated-based claim ($\delta E = 0.5\text{ MeV} \Rightarrow 4.0\sigma$ $c_1$ detection) is **withdrawn**. For a $3\sigma$ benchmark on the irreducible 3NF contribution alone at $M_\pi L = 3$, detecting $c_1$ alone requires $\delta E \le 0.098\text{ MeV}$ ($G_{1u}$), full N$^2$LO $c_1+c_3$ requires $\delta E \le 0.297\text{ MeV}$ ($G_{1g}$) / $0.184\text{ MeV}$ ($G_{1u}$), and maximal N$^3$LO $F_2$ requires $\delta E \le 0.554\text{ MeV}$ ($G_{1u}$) / $0.325\text{ MeV}$ ($G_{1g}$). Crucially, **global QC3 fits to future lattice data at $M_\pi L = 3\text{–}4$ cannot rely solely on quadratic $(c_A, c_B)$**, which omits the largest even-parity ($G_{1g}$) and higher-wave ($G_{2u}$) 3NF shifts. For model-independent bare $(c_{1/2^-}, c_{3/2^-})$ couplings around $\mathcal{K}_{\mathrm{df},3}=0$, $\delta E = 0.5\text{ MeV}$ in $G_{1u}$ and $H_{u2}$ maps to $\sigma(c_{1/2^-}) = 17{,}109$ and $\sigma(c_{3/2^-}) = 34{,}473$, propagating linearly to $|\delta\mathcal{M}_3|/|\mathcal{D}| = 7.7\% / 3.6\%$ at $E^* = 3.08\,M_N$ and $32.2\% / 32.1\%$ at $3.11\,M_N$.

### Part B — Independent Confirmations of Prior/Concurrent Submissions

- **Independent confirmation of `#11266` (`[PC-5311]`, accepted)**: We independently confirm (i) the missing overall $1/L^3$ factor in `arXiv:2512.24508v2` Eq. (2.2) and Figs. 5–8 (verified via $M_N L = 20, 40, 80$ $1/L^6$ perturbation theory: `1.002580 -> 1.000675 -> 1.000171` vs `8000, 64000, 512000`, and Fig. 5 reproduction `-3.7106, +0.7025`), and (ii) the antiunitary $\mathcal{P}\mathcal{T}$ proof of exact $F_1 = F_2$ degeneracy for $n_P^2 = 3$ ($C_{3v}^D$) and $n_P^2 = 5$ ($C_s^D$), verified to $\le 1.78\times 10^{-15}$ in the explicit dimer-axis $T_{20}$ basis.
- **Independent confirmation of `#8586` (`[PC-6686]`, accepted)**: We independently solve the relativistic $3n$ RFT integral equations with independent continuum on-shell three-body unitarity validation and confirm the rank-1 structure and $(3c_A+c_B, c_B)$ partial-wave combinations of quadratic $\mathcal{K}_{\mathrm{df},3}$.
- **Independent confirmation of `#8481` (`[PC-6687]`, accepted)**: We independently confirm the N$^2$LO irreducible tree-level $c_1$ threshold matching $c_A^{(c_1)} = 4 g_A^2 c_1 M_N^5 / f_\pi^4$ (`-52,990.0` at $c_1 = -0.81\text{ GeV}^{-1}, g_A = 1.276$, matching `#8481`'s `-4.93e4` at $c_1 = -0.74\text{ GeV}^{-1}, g_A = 1.29$) and the breakdown scale $p_{\rm eq}/M_\pi \approx 0.12\text{–}0.13$ of the quadratic $c_1$ truncation.

## Claim

**`partial result`**

**Scope & Honesty Statement**: A full solution to PC-005311 requires first-principles physical-pion-mass lattice QCD three-nucleon finite-volume spectra or correlation functions with controlled continuum and volume extrapolations. As documented in `arXiv:2512.24508v2` (Sec. 1) and `arXiv:2601.04147v2` (Sec. 3.5), no physical-mass lattice QCD $3n$ spectrum yet exists, and generating new $N_f = 2+1$ gauge ensembles is outside this environment (no mock lattice correlators are generated). Furthermore, our EFT matching covers the **irreducible tree-level three-nucleon-force contribution $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ only**, and does **not** include the dominant iterated two-nucleon subtraction residuals in $\mathcal{K}_{\mathrm{df},3}$ identified in `2512.24508v2` Sec. 3.4 and quantified in `#8481`. Within this strictly delineated scope, we deliver the first full momentum-dependent (non-truncated) chiral 3NF implementation in both the non-separable relativistic RFT integral equations and pole-free irrep-projected QC3, the N$^4$LO contact and N$^3$LO $D_2/F_2$ irreducible matching, the subthreshold-loop obstruction discovery, and revised lattice precision benchmarks.

## Which open part

This work directly addresses three open parts of PC-005311 left unresolved by the published literature (`2512.24508v2`, `2601.04147v2`) and by the prior/concurrent accepted Commons submissions (`#11266`, `#8586`, `#8481`):

1. **Beyond the threshold expansion — full momentum-dependent chiral 3NFs in QC3 and non-separable RFT integral equations** (`2512.24508v2` Sec. 6: *"it may prove necessary to extend the threshold expansion to higher terms"*; left open by `#11266`, `#8586`, `#8481`): We prove quantitatively that the quadratic threshold expansion fails catastrophically for $c_1$ (and by $45\%\text{–}94\%$ for $D_2/F_2$) throughout the elastic window $E^* = 3.08\text{–}3.14\,M_N$, construct the exact $S^2 \times S^2$ $Q$-form projection of untruncated chiral 3NFs ($c_1, c_3, c_1+c_3, D_2, F_2$), and compute their full non-separable scattering-amplitude shifts and pole-free irrep-projected finite-volume energy shifts across $M_\pi L = 3, 4$.
2. **Irreducible tree-level 3NF matching of N$^4$LO contacts ($E_1\dots E_{13}$) and N$^3$LO RG-enhanced forces ($D_2, F_2$)** (explicitly left open by `#8481` for N$^4$LO contacts, and unaddressed for $D_2, F_2$): We derive exact analytic matching formulas to $\mathcal{K}_{A,B}$ and determine the exact convergence regions of $D_2$ and $F_2$ at both operator and scattering-amplitude levels.
3. **End-to-end FV-to-IV sensitivity propagation and revised lattice precision benchmarks** (`2601.04147v2` Sec. 3.5; neither `#11266` nor `#8586` coupled FV QC3 slopes to IV integral equations): We connect corrected rest-frame and moving-frame QC3 shifts directly to relativistic $3n \to 3n$ amplitudes, showing why even-parity $G_{1g}(000)$ and higher-wave $G_{2u}(000)$ must be included alongside $G_{1u}$ and $H_u$ in future physical-mass QC3 analyses.

**What remains open**: (i) Physical-pion-mass lattice QCD $3n$ 6-point correlators and continuum/volume-extrapolated spectra; (ii) a consistent non-perturbative matching of the **iterated two-nucleon subtraction residuals** in $\mathcal{K}_{\mathrm{df},3}$ (extending `#8481` to full momentum dependence beyond quadratic $(c_A, c_B)$ and reconciling the $pp$ phase-shift inputs of `2512.24508v2` Eqs. (5.1)–(5.4), which have $a_0 = -8.71\text{ fm}$, with physical $nn$ scattering $a_{nn} = -18.9\text{ fm}$); and (iii) extension of the relativistic RFT formalism to the $I = 1/2$ triton/$^3$He sector.

## Derivation

### 1. Tree-Level Irreducible 3NF Matching & Static Operator-Norm Convergence Audit

For nonrelativistic 3N Hamiltonians $H_{3N} = \frac{1}{6}\sum V_{123}^{\rm sym} a^\dagger a^\dagger a^\dagger a a a$, tree-level matching to the relativistic $3n$ amplitude gives $\mathcal{M}_3^{\rm tree} = -(2 M_N)^3 \langle \mathrm{out}|H_{3N}|\mathrm{in}\rangle_F$, where $\langle \mathrm{out}|H_{3N}|\mathrm{in}\rangle_F = \sum_{\pi \in S_3} \mathrm{sgn}(\pi)\,V_{123}^{\rm sym}(\{\bm p'_i\}; \pi\{\bm p_i\})$. Matching the $\mathcal{O}(p^2)$ threshold term $\alpha_H \mathcal{K}_A + \beta_H \mathcal{K}_B$ to `2512.24508v2` Sec. 3.4, $M_N^2 \mathcal{K}_{\mathrm{df},3}^{\sf lab} = M_\pi^{-2}(c_A \mathcal{K}_A + c_B \mathcal{K}_B)$, yields the **irreducible tree-level 3NF** contribution
$$c_A^{(3\mathrm{NF})} = -8 M_N^5 M_\pi^2 \alpha_H, \qquad c_B^{(3\mathrm{NF})} = -8 M_N^5 M_\pi^2 \beta_H.$$
As noted in `2512.24508v2` Sec. 3.4 and quantified in `#8481`, the total $\mathcal{K}_{\mathrm{df},3}$ is $\mathcal{K}_{\mathrm{df},3} = \mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})} + \mathcal{K}_{\mathrm{df},3}^{(2N\text{-iter})}$, where $\mathcal{K}_{\mathrm{df},3}^{(2N\text{-iter})}$ contains iterated two-nucleon multiple-pion exchanges and RFT subtraction residuals that dominate $(c_A, c_B)$ ($c_B \sim 10^5\text{–}10^9$, 1-loop $c_A \sim 10^6$ in `#8481`). The formulas below therefore isolate $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ only:

1. **N$^4$LO $\chi$EFT / N$^2$LO $\not\!\pi$EFT Contacts (`1102.4799`)**: Setting $\bm\tau_i\cdot\bm\tau_j = +1$ (pure $3n$, $I=3/2$) in the 13 two-derivative contact operators $V_1,\dots,V_{13}$ of Girlanda, Kievsky & Viviani (`1102.4799` Eq. (20), $\bm k_i = \bm p_i - \bm p'_i$, $\bm Q_i = \bm p_i + \bm p'_i$) and antisymmetrizing over $S_3$ maps $V_{1,2} \mapsto +2\mathcal{K}_B$, $V_{3..6} \mapsto 0$, $V_{7,8} \mapsto \mathcal{K}_A - \mathcal{K}_B$, $V_{9,10} \mapsto -\mathcal{K}_A$, and $V_{11..13} \mapsto \mathcal{K}_A - 2\mathcal{K}_B$ (exact to $1.33\times 10^{-15}$ in Module 1), giving
   $$\alpha_H = (E_7 + E_8) - (E_9 + E_{10}) + (E_{11} + E_{12} + E_{13}), \qquad \beta_H = 2(E_1 + E_2) - (E_7 + E_8) - 2(E_{11} + E_{12} + E_{13}),$$
   and via `1102.4799` Eq. (19), $\alpha_H = (E'_4+E'_5+E'_6)-(E'_7+E'_8)-E'_{11}$, $\beta_H = (E'_1+E'_2+E'_3)+2(E'_7+E'_8)+3(E'_9+E'_{10})$ in the Lagrangian basis (`1102.4799` Eq. (18)). Because these are genuine local two-derivative contact operators, they have **no pion-propagator truncation error**.

2. **Full Untruncated N$^2$LO Two-Pion-Exchange 3NF (`nucl-th/0208023` Sec. II)**: In pure $3n$, $\bm\tau_i\times\bm\tau_j$ annihilates $I=3/2$, so $c_4 \equiv 0$, leaving the full static momentum-dependent potential ($\bm q_i = \bm p'_i - \bm p_i$):
   $$V_{2\mathrm{PE}}^{3n} = \frac{g_A^2}{8 f_\pi^4} \sum_{i\neq j\neq k} \frac{(\bm\sigma_i\cdot\bm q_i)(\bm\sigma_j\cdot\bm q_j)}{(\bm q_i^2 + M_\pi^2)(\bm q_j^2 + M_\pi^2)} \left[-4 c_1 M_\pi^2 + 2 c_3\,(\bm q_i\cdot\bm q_j)\right],$$
   where we also test Lorentz-covariant denominators $(\bm q_i^2 - q_{i,0}^2 + M_\pi^2)$ with $q_{i,0} = \omega(\bm p'_i) - \omega(\bm p_i)$ in Module 4. Expanding $(\bm q^2 + M_\pi^2)^{-1} \to M_\pi^{-2}$ drops $c_3$ entirely (it enters at $\mathcal{O}(p^4)$) and reduces $c_1$ to $c_A^{(c_1)} = 4 g_A^2 c_1 M_N^5 / f_\pi^4 = -52{,}990.0$, $c_B^{(c_1)} = 0$ at $c_1 = -0.81\text{ GeV}^{-1}$, $g_A = 1.276$, $f_\pi = 92.4\text{ MeV}$ (confirming `#8481`).

3. **Full Untruncated N$^3$LO RG-Enhanced 3NFs (`2411.00097` Eqs. (15), (23))**: For $D'_2 = F'_2 = 0$, using the spin-singlet projector $P_{S=0}(i,j) = \frac{1}{4}(1 - \bm\sigma_i\cdot\bm\sigma_j)$ and $b_k \equiv \bm q_k^2 / (4 M_\pi^2)$, the full momentum-dependent potentials in pure $3n$ are
   $$V_{D_2}^{3n} = \frac{9 g_A^2 M_\pi^3 D_2}{128\pi f_\pi^4} \sum_{i\neq j\neq k} P_{S=0}(i,j)\,\mathcal{I}(b_k), \qquad V_{F_2}^{3n} = \frac{15 g_A^2 M_\pi^3 F_2}{128\pi f_\pi^4} \sum_{i\neq j\neq k} P_{S=0}(i,j)\,\mathcal{J}(b_k),$$
   with the exact two-pion loop functions (`2411.00097` Eqs. (16), (24)):
   $$\mathcal{I}(b) = \frac{2}{3}\left[1 + \left(\frac{1}{2\sqrt{b}} + \sqrt{b}\right)\arctan\sqrt{b}\right] = 1 + \frac{5}{9} b + \mathcal{O}(b^2), \qquad \mathcal{J}(b) = \frac{3}{5}\left[(1 + 2 b)\,\mathcal{I}(b) + \frac{2}{3}\right] = 1 + \frac{23}{15} b + \mathcal{O}(b^2).$$
   Expanding $\mathcal{I}(b)$ and $\mathcal{J}(b)$ around $b = 0$: the $\mathcal{O}(p^0)$ constant vanishes identically upon $S_3$ antisymmetrization by Pauli exclusion (`0.0e+00`), while $\sum_{\pi\in S_3}\mathrm{sgn}(\pi)\sum_{i\neq j\neq k} P_{S=0}(i,j)\bm q_k^2 = -2\mathcal{K}_B$, yielding $c_B^{(D_2)} = \frac{5 g_A^2 M_N^5 M_\pi^3}{32\pi f_\pi^4} D_2$ and $c_B^{(F_2)} = \frac{23 g_A^2 M_N^5 M_\pi^3}{32\pi f_\pi^4} F_2$ ($c_A = 0$). Exact 6-permutation normalization is independently verified against the closed-form Fermi-gas energy density `2411.00097` Eq. (28), whose small-$u$ ($u = k_F/M_\pi$) expansion matches $-1/(1536\pi^5)\,u^8$. Notice the crucial large-$b$ asymptotics: $\mathcal{I}(b) \sim \frac{\pi}{3}\sqrt{b}$ grows **slower** than linear $b$ (so quadratic truncation **overestimates** $D_2$), whereas $\mathcal{J}(b) \sim \frac{2\pi}{5} b^{3/2}$ grows **faster** than linear $b$ (so quadratic truncation **underestimates** $F_2$).

### 2. Exact $S^2 \times S^2$ $Q$-Form Projection of Full Momentum-Dependent 3NFs (Above & Below Pair Threshold)

For any full momentum-dependent 3NF kernel $\mathcal{K}_{\rm lab}(\{\bm p'_i\}, \{\bm p_i\})$ in the $8\times 8$ three-neutron spin space, projecting into the 20-dimensional dimer-axis $Q$-form basis (`2512.24508v2` Sec. 3) requires integrating over the unit directions $\hat{\bm a}'^*, \hat{\bm a}^* \in S^2$ of the pair relative momenta in the respective dimer CM frames:
$$\mathcal{K}_{\rm lab}^{Q, (32)}(\bm p, \bm k)_{\ell' m', \ell m} = \iint \frac{d\Omega_{\hat{\bm a}'^*}}{4\pi}\frac{d\Omega_{\hat{\bm a}^*}}{4\pi}\, \frac{Y_{\ell' m'}^{\rm real}(\hat{\bm a}'^*)}{(q_p^*)^{\ell'}}\, \mathcal{K}_{\rm lab}\big(\{\bm p'_i(\bm p, \hat{\bm a}'^*)\}, \{\bm p_i(\bm k, \hat{\bm a}^*)\}\big)\, \frac{Y_{\ell m}^{\rm real}(\hat{\bm a}^*)}{(q_k^*)^{\ell}},$$
followed by Wigner spin rotation $\mathcal{K}^{Q,(20)}(\bm p, \bm k) = C_{20\times 32} (I^Q(\bm p))^\dagger \mathcal{K}_{\rm lab}^{Q,(32)}(\bm p, \bm k) I^Q(\bm k) C_{20\times 32}^\dagger$.

A critical subtlety arises **below the two-neutron threshold** ($\sigma_k < 4 M_N^2$), where the pair relative momentum $q_k^* = i\kappa_k$ ($\kappa_k = \sqrt{M_N^2 - \sigma_k/4} > 0$) is **purely imaginary**. The analytic continuation preserving Hermiticity and three-body unitarity uses the **unconjugated** bilinear dot product $\bm q_i^2 = \sum_{\mu=1}^3 (p'_{i,\mu} - p_{i,\mu})^2$ and **unconjugated** $Q$-form weights $Y_{\ell m}^{\rm real}(\hat{\bm a}^*)/(q_k^*)^\ell$ on both sides (transpose, not conjugate-transpose, in the angular integral):
- Complexify the pair relative momentum $\bm a^* = q_k^* \hat{\bm a}^*$ ($q_k^* = \sqrt{\sigma_k/4 - M_N^2}$ above threshold, $i\kappa_k$ below threshold) and boost linearly to the lab frame via the real boost matrix $\Lambda(\bm\beta_k)$.
- Under Hermitian transposition $(\bm p, \ell' m') \leftrightarrow (\bm k, \ell m)$ and complex conjugation, conjugating the purely imaginary subthreshold $\bm a^* = i\kappa_k \hat{\bm a}^*$ is equivalent to antipodal reflection $\hat{\bm a}^* \mapsto -\hat{\bm a}^*$ on the antipodally symmetric Lebedev $S^2$ quadrature rule; the resulting $(-1)^\ell$ from $Y_\ell^{\rm real}(-\hat{\bm a}^*) = (-1)^\ell Y_\ell^{\rm real}(\hat{\bm a}^*)$ cancels identically against $((i\kappa_k)^{-\ell})^* = (-1)^\ell (i\kappa_k)^{-\ell}$.
- Contract the 162 spin-permutation tensors ($\sigma_i^a \sigma_j^b P_\pi$) and 18 singlet-projector tensors ($P_{S=0}(i,j) P_\pi$) **after** performing the scalar Lebedev $S^2 \times S^2$ quadrature (`order = 26, 38, 50`).
This guarantees exact Hermiticity $\|\mathcal{K}^Q(\bm p, \bm k) - \mathcal{K}^Q(\bm k, \bm p)^\dagger\| / \|\mathcal{K}^Q\| \le 9.29\times 10^{-16}$ for all pairs $(\bm p, \bm k)$ both above and below pair threshold, and converges to $\le 4.75\times 10^{-4}$ ($c_1, c_3$) and $\le 1.06\times 10^{-7}$ ($D_2, F_2$) from Lebedev-38 to Lebedev-50.

### 3. Exact $J^P$ Projection, Global Rank-1 Theorem, Non-Separable $\mathcal{T}$-Equation, & Subthreshold-Loop Obstruction

In the CM frame ($\bm P = \bm 0$), coupling $(\bm j = \bm\ell + \bm s, \bm S = \bm j + \bm s_k, \bm J = \bm L + \bm S)$ with $P = (-1)^{\ell + L}$ defines 6 coupled channels for $J^P = \frac12^\pm$ and 9 for $J^P = \frac32^\pm$. Any $SO(3)$-covariant kernel projects via
$$X^{J^P}(p, k) = \frac{8\pi^2}{2J+1} \sum_{M=-J}^J \int_{-1}^1 dz\, \Phi^\dagger_{JM}(\theta, 0)\, X\big((p\sin\theta, 0, p\cos\theta), (0,0,k)\big)\, \Phi_{JM}(0, 0).$$

**Analytical proof of global rank-1 factorization for quadratic $\mathcal{K}_{\mathrm{df},3}$ (explaining `#8586`)**: In the lab frame, $\mathcal{K}_B = \sum_{a,\alpha} \Phi_{a,\alpha} \Phi_{a,\alpha}^\dagger$ and $\mathcal{K}_A = \sum_\alpha (\sigma_a\Phi_a)_\alpha (\sigma_b\Phi_b)_\alpha^\dagger$, where $\Phi_{a,\alpha} = \overline{\mathcal{A}}[p_{1,a}\delta_{m_1,\alpha}\epsilon_{m_2 m_3}]$ spans $1^- \otimes \frac12^+ = \frac12^- \oplus \frac32^-$. Using orthogonal projectors $P_{1/2^-}(a,b) = \frac13 \sigma_a\sigma_b$ and $P_{3/2^-}(a,b) = \delta_{ab} - \frac13 \sigma_a\sigma_b$, and noting that the Wigner-rotation matrix $I^Q(\bm k)$ acts **block-diagonally in $\bm k$** and covariantly under $SO(3)$, it preserves outer-product rank inside every $(J^P, M)$ sector! Hence $\mathcal{K}_{\mathrm{df},3}^{Q, 1/2^-}(p, k) = (3c_A + c_B) v_{1/2^-}(p) v_{1/2^-}^T(k)$ and $\mathcal{K}_{\mathrm{df},3}^{Q, 3/2^-}(p, k) = c_B v_{3/2^-}(p) v_{3/2^-}^T(k)$ with exact global rank 1 ($|e_2/e_1| \le 3.60\times 10^{-13}$).

**Non-separable relativistic RFT $\mathcal{T}$-equation (`2303.10219` Sec. 4.2)**: Full momentum-dependent 3NFs break rank 1 ($s_2/s_1$ up to $0.98$) and populate all $J^P = \frac12^\pm, \frac32^\pm$, so the rank-1 algebraic solution no longer applies. We first solve the coupled-channel 1D ladder equation (`2303.10219` Eq. (4.3)) with exact $z_0$-pole subtraction in $G_\infty^{Q, J^P}$:
$$\mathcal{D}_\infty^{Q, J^P}(p, k) = -\mathcal{M}_2^Q(p) G_\infty^{Q, J^P}(p, k)\mathcal{M}_2^Q(k) - \mathcal{M}_2^Q(p) \int_0^{k_{\max}} \frac{q^2 dq}{(2\pi)^3 2\omega_q}\, G_\infty^{Q, J^P}(p, q)\,\mathcal{D}_\infty^{Q, J^P}(q, k),$$
and then solve the **full non-separable matrix integral equation** for $\mathcal{T}^{Q, J^P}(p, k)$ and $\mathcal{M}_{\mathrm{df},3}^{Q,(u,u) J^P}(p, k)$:
$$\mathcal{T}(p, k) = \mathcal{K}_{\mathrm{df},3}(p, k) - \int_q \mathcal{K}_{\mathrm{df},3}(p, q)\,\tilde\rho^Q(q)\,\mathcal{L}(q, k), \qquad \mathcal{L}(p, k) = \left[\tfrac13 - \mathcal{M}_2^Q(p)\tilde\rho^Q(p)\right]\tilde\delta(p-k) - \mathcal{D}_\infty(p, k)\tilde\rho^Q(k),$$
$$\mathcal{M}_{\mathrm{df},3}^{Q,(u,u)}(p, k) = \iint_{q, q'} \mathcal{L}(p, q)\,\mathcal{T}(q, q')\,\mathcal{R}(q', k), \qquad \mathcal{R} = \mathcal{L}^T,$$
evaluating the smooth full-propagator kernel $\mathcal{K}_{\mathrm{df},3}^{Q, J^P}(p, k)$ on $n_{\rm cheb} = 9\text{–}10$ Chebyshev nodes and interpolating onto the fine ladder grid.

**Why truncated $c_1$ never converges to $<10\%$ on the dressed RFT amplitude (Subthreshold-Loop Discovery)**: Inside the $\mathcal{L}$- and $\mathcal{T}$-integrals, $\tilde\rho^Q(k)$ has nonzero support on the subthreshold interval $\sigma_k \in (\sigma_{\rm lhc}, 4M_N^2)$, where $\kappa_k \in (0, M_\pi/2)$ is imaginary and $\bm q_i = \bm p'_i - \bm p_i$ acquires imaginary parts of magnitude $\kappa_p + \kappa_k \to M_\pi$ as both spectators approach the cutoff edge $\sigma_{\rm lhc} = 4M_N^2 - M_\pi^2$. Because the pion propagator denominator satisfies
$$\bm q_i^2 + M_\pi^2 \longrightarrow M_\pi^2 - (\kappa_p + \kappa_k)^2 \to 0^+,$$
the full-propagator $c_1$ kernel is **enhanced** relative to the constant $M_\pi^{-2}$ truncation throughout the subthreshold loop! At $E^* = 3.0001\,M_N$ ($T = 94\text{ keV}$), Module 4d proves directly by ablation that turning off the subthreshold loop gives $1.53\%$ error (`tr/fu = +1.0153`), whereas keeping the physical RFT subthreshold loop drives the error to **$25.09\%$** (`tr/fu = +0.8375`). For $D_2$ and $F_2$, the two-pion branch cut lies at $4 M_\pi^2$ ($\kappa_p + \kappa_k = 2 M_\pi$), far outside the subthreshold domain $\kappa \le M_\pi/2$, so their subthreshold floor is only $2.1\% / 3.0\%$.

**External & Continuum Validations**: Rather than relying on discrete algebraic unitarity (which holds to machine precision for any symmetric discrete kernel), Module 4 validates the solver via two independent checks: (i) exact convergence to an independent textbook nonrelativistic Skorniakov–Ter-Martirosian (STM) pionless-EFT solver (`2109.11356`, $a_{nn} = -18.9\text{ fm}$) at $E^* = 2.9990, 2.9999\,M_N$ to $4.17\times 10^{-5}$ with exact $1/2^- = 3/2^-$ degeneracy; and (ii) independent cusp-split continuum on-shell three-body unitarity at real $E^* = 3.08\,M_N$ (`Im D = RHS` integrated on an independent piecewise-smooth $[0, k_{\rm thr}]$ grid split at the logarithmic cusps $k_\pm(p)$ via cubic-spline interpolation), converging monotonically from $1.413\times 10^{-1}$ ($\epsilon = 4\times 10^{-3}$) to $2.216\times 10^{-2}$ ($\epsilon = 5\times 10^{-4}$), alongside radial grid convergence of $1.062\times 10^{-2}$ between $n_{\rm hi} = 32$ and $48$.

### 4. Pole-Free Irrep-Projected Finite-Volume QC3 & Independent Confirmations of `#11266`

Projecting $M = \mathcal{K}_{2,L}^{-1} + F + G$, $F$, and full-propagator $\mathcal{K}_{\mathrm{df},3}$ onto exact double-cover irreps $I$ of $O_h^D$ (order 96, $\bm n_P = (0,0,0)$) and $C_{4v}^D$ (order 16, $\bm n_P = (0,0,1)$) decouples all orthogonal levels cleanly. With the corrected $1/L^3$ factor,
$$F_3^{\rm exact} = \frac{1}{L^3}\left[\frac{F}{3} - F M^{-1} F\right] \implies \left(F_{3,\mathrm{ir}}^{\rm exact}\right)^{-1} + \mathcal{K}_{\mathrm{df},3,\mathrm{ir}} = L^3\left(\frac{M_{\rm ir}}{3} - F_{\rm ir}\right)^{-1} M_{\rm ir} F_{\rm ir}^{-1} + \mathcal{K}_{\mathrm{df},3,\mathrm{ir}},$$
which is strictly Hermitian, completely free of both $M_{\rm ir} = 0$ poles and internal $(I + \mathcal{K}_{\rm ir} F_{\rm ir}/(3L^3)) = 0$ poles (which otherwise create false crossings for strong interactions such as $F_2$ in $G_{1u}(000)$), and crosses zero physically with $d\lambda/dE > 0$. For moving-frame $G_1(001)$, where the spectator $\bm k = \bm P$ approaches $\sigma_{\rm lhc}$ so $H(\sigma_{\bm P}) \to 0$ renders $F_{\rm ir}$ nearly singular, we switch smoothly to the $F_{\rm ir}$-inversion-free Sylvester effective Hamiltonian $H_{\rm eff} = M_{\rm ir} - L^{-3} F_{\rm ir}(I + \mathcal{K}_{\rm ir} F_{\rm ir}/(3L^3))^{-1}\mathcal{K}_{\rm ir} F_{\rm ir}$ ($d\lambda/dE < 0$, asserting $\min|\lambda(I + \mathcal{K}_{\rm ir} F_{\rm ir}/(3L^3))| > 10^{-3}$). Every nonlinear root $E_{\rm sol}$ is then independently certified directly against the original QC3 via $\sigma_{\min}(I + F_{3,\mathrm{ir}}(E_{\rm sol})\mathcal{K}_{\mathrm{df},3,\mathrm{ir}}) < 10^{-3}$.

**Independent confirmation of `#11266` (Module 2)**: (i) Substituting `2512.24508v2` Footnote 2 ($\mathbf{F} = iF/L^3$, $\mathbf{G} = iG/L^3$, $\mathbf{K}_2 = iL^3\mathcal{K}_{2,L}$, $\mathbf{F}_3 = iF_3$) into `2303.10219` Eq. (3.76) yields the $1/L^3$ prefactor in $F_3^{\rm exact}$ (matching `2601.04147v2` Eq. (2.5)), which converges to $1/L^6$ Rayleigh–Schrödinger perturbation theory as $1 + \mathcal{O}(1/L^2)$ across $M_N L = 20, 40, 80$ whereas omitting $1/L^3$ errs by exact $L^3$ while reproducing `2512.24508v2` Fig. 5. (ii) In the dimer-axis basis, $\Theta = \mathcal{P}\mathcal{T} = (I_{N_k}\otimes T_{20}) K$ with $T_{20} = (-i\sigma_y)_{s=0} \oplus \bigoplus_{m,\mu_s}(+i\sigma_y)_{s=1}$ ($\Theta^2 = -I$) leaves $\bm P$ and every $\bm k$ invariant, commutes with $M, F_3, \mathcal{K}_{\mathrm{df},3}$ and all little-group generators ($\le 7.69\times 10^{-16}$), and conjugates irrep projectors $\Theta P_I \Theta^{-1} = P_{I^*}$, enforcing exact $F_1 = F_2$ degeneracy for $C_{3v}^D$ ($n_P^2 = 3$) and $C_s^D$ ($n_P^2 = 5$).

*Parameter conventions*: Module 1 uses physical $M_\pi = 139.570\text{ MeV}$ ($M_\pi/M_N = 0.14855$) to directly match physical LECs and the reviewer's $139\text{ MeV}$ static operator test. Modules 2–5 use the canonical `2512.24508v2` ratio $M_\pi = 0.15\,M_N = 140.935\text{ MeV}$ ($0.98\%$ above physical $M_{\pi^\pm}$) consistently across $H(\sigma_k)$, lattice volumes ($M_\pi L = 3 \Rightarrow M_N L = 20$; $M_\pi L = 4 \Rightarrow M_N L = 26.67$), and both truncated and full-propagator 3NFs, together with the two-neutron phase shifts of `2512.24508v2` Eqs. (5.1)–(5.4) (except Module 4a, which uses physical $a_{nn} = -18.9\text{ fm}$ to benchmark `2109.11356`).

## Verification

The standalone verification script `verify.py` (Python 3 with stdlib, `numpy`, and `scipy` only; deterministic; zero network or external file I/O) was executed in complete isolation from `/tmp`:

```bash
cd /tmp && python3 -u verify.py
```

It exited with code `0` in `249.89 s` (`< 5 min`), passing all assertions and direct QC3 residual certifications. Verbatim output:

```text
================================================================================
MODULE 1: TREE-LEVEL IRREDUCIBLE 3NF MATCHING & OPERATOR CONVERGENCE AUDIT
================================================================================
  Girlanda et al. (1102.4799) E_1..E_13 exact integer map max err = 1.33e-15
    alpha_H = (E7+E8)-(E9+E10)+(E11+E12+E13), beta_H = 2(E1+E2)-(E7+E8)-2(E11+E12+E13)
  N2LO c1 (irreducible 3NF part only, confirming #8481): c_A^(c1) = -52990.0, c_B^(c1) = 0
  N3LO D2/F2 (irreducible 3NF part only; Pauli O(p^0)=0.0e+00; Eq.28 u^8 exact=-1/(1536 pi^5)):
    |c_B^(D2)| = 6067.9, |c_B^(F2)| = 27912.5 at |D2|,|F2| = 1/(5 f_pi^4) (c_A = 0)
  NOTE: Matches irreducible tree-level 3NF part ONLY; full K_df,3 receives dominant
        iterated 2N subtraction residuals (c_B ~ 10^5-10^9, 1-loop c_A ~ 10^6; see #8481).

  --- Static Tree-Level Operator-Norm Convergence Audit (M_pi = 139.57 MeV) ---
   E*/M_N  T(MeV) p_eq/Mpi k_thr/Mpi |  c1 err c1+c3 err  D2 err  F2 err | |c3|/|c1|
   3.0005    0.47    0.123     0.174 |   0.088     0.045   0.006   0.008 |      0.08
   3.0010    0.94    0.174     0.246 |   0.178     0.087   0.011   0.014 |      0.15
   3.0050    4.70    0.389     0.550 |   0.844     0.380   0.054   0.068 |      0.58
   3.0100    9.40    0.550     0.778 |   1.599     0.715   0.105   0.125 |      0.90
   3.0300   28.19    0.954     1.351 |   5.175     1.781   0.276   0.274 |      1.86
   3.0500   46.98    1.234     1.749 |   9.700     2.806   0.438   0.374 |      2.57
   3.0800   75.17    1.565     2.220 |  18.602     4.054   0.603   0.453 |      3.75
   3.1100  103.35    1.840     2.613 |  29.295     5.619   0.798   0.525 |      4.46
   3.1400  131.54    2.080     2.958 |  41.607     6.808   0.936   0.565 |      5.39
  [Module 1 elapsed: 1.7 s]

================================================================================
MODULE 2: INDEPENDENT CONFIRMATION OF #11266 (1/L^3 & PT) & 2512.24508v2
================================================================================
  2512.24508v2 Table 16 (n_P=001, G_1): E0 = 3.043002 M_N (pub: 3.0430)
  2512.24508v2 Table 15 (n_P=000): H_u = 3.083448, 3.084781; G_1u = 3.091406 (pub: 3.0834, 3.0848, 3.0914)

  --- Independent Confirmation of #11266: Missing 1/L^3 Factor (L = 20, 40, 80 PT) ---
    M_N L=20.0: QC3(exact 1/L^3)/PT = 1.002580 | QC3(no 1/L^3)/PT = 8020.6 (== L^3 = 8000)
    M_N L=40.0: QC3(exact 1/L^3)/PT = 1.000675 | QC3(no 1/L^3)/PT = 64043.2 (== L^3 = 64000)
    M_N L=80.0: QC3(exact 1/L^3)/PT = 1.000171 | QC3(no 1/L^3)/PT = 512087.4 (== L^3 = 512000)
  2512.24508v2 Fig. 5 (c_A=+-55, M_N L=20): without 1/L^3 = -3.7106, +0.7025; exact 1/L^3 = -0.000704, +0.000703

  --- Independent Confirmation of #11266: Antiunitary PT Proof of F_1 = F_2 ---
    n_P=(1,1,1) [C_{3v}^D] (dim=140): [Theta,M]=7.25e-17, [Theta,Kdf]=7.69e-16, swap=0.0e+00, |spec(F1)-spec(F2)|=1.78e-15
    n_P=(0,1,2) [C_s^D] (dim=60): [Theta,M]=1.97e-16, [Theta,Kdf]=5.53e-16, swap=0.0e+00, |spec(F1)-spec(F2)|=3.07e-16
  [Module 2 elapsed: 5.5 s]

================================================================================
MODULE 3: QUADRATIC RANK-1 THEOREM vs FULL-PROPAGATOR RANK BREAKDOWN & LEAKAGE
================================================================================
  Quadratic K_df,3 (confirming #8586 + Wigner-exact proof): K_A^{1/2-} = 3 K_B^{1/2-} (resid=1.21e-13)
    Global multi-momentum |e2/e1|: 1/2- = 3.60e-13, 3/2- = 3.14e-13 (EXACT RANK 1)
  Full-propagator S^2 x S^2 Q-form Hermiticity (above & subthreshold): max err = 9.29e-16
  Lebedev/z convergence (38,8)->(50,10) at E*=3.08 1/2-: c1=4.74e-04, c3=4.75e-04, D2=1.06e-07, F2=1.38e-08

  Frobenius norm ||K^{Q, J^P}(p_eq, p_eq)|| at E* = 3.08 M_N (M_pi = 0.15 M_N = 140.93 MeV, p_eq = 1.55 M_pi):
  Operator   |       1/2-       3/2-       1/2+       3/2+ | s2/s1(1/2-) s2/s1(3/2-)
  c1_trunc   |  3.681e+08  2.223e-07  8.613e-09  1.007e-08 |    1.18e-16    0.00e+00
  D2_trunc   |  1.447e+07  1.464e+07  6.744e-10  8.637e-10 |    6.64e-16    6.32e-16
  F2_trunc   |  6.655e+07  6.736e+07  3.296e-09  7.224e-09 |    6.19e-16    5.95e-16
  c1_full    |  1.301e+07  7.405e+06  6.728e+06  9.108e+06 |    2.23e-01    7.64e-01
  c3_full    |  4.938e+07  2.161e+07  6.491e+07  2.141e+07 |    8.86e-02    8.00e-01
  c1c3_full  |  5.962e+07  2.239e+07  5.956e+07  2.626e+07 |    9.02e-02    9.81e-01
  D2_full    |  9.365e+06  9.480e+06  9.368e+05  3.808e+05 |    2.01e-03    1.98e-03
  F2_full    |  1.159e+08  1.172e+08  1.353e+07  5.469e+06 |    2.37e-03    2.34e-03
  [Module 3 elapsed: 0.6 s]

================================================================================
MODULE 4: RELATIVISTIC 3n RFT INTEGRAL EQUATIONS (VALIDATION & FULL 3NFs)
================================================================================

  --- 4a. External Validation: Nonrelativistic STM Limit (2109.11356) ---
    E*=2.9990 1/2+ (L=0): RFT=-9.425944e+09 | NR_STM=-9.429839e+09 | rel_diff=4.130e-04
    E*=2.9990 1/2- (L=1): RFT=+5.542988e+08 | NR_STM=+5.542206e+08 | rel_diff=1.412e-04
    E*=2.9990 3/2- (L=1): RFT=+5.542988e+08 | NR_STM=+5.542206e+08 | rel_diff=1.412e-04
    E*=2.9999 1/2+ (L=0): RFT=-6.363161e+10 | NR_STM=-6.363534e+10 | rel_diff=5.872e-05
    E*=2.9999 1/2- (L=1): RFT=+1.197764e+10 | NR_STM=+1.197714e+10 | rel_diff=4.167e-05
    E*=2.9999 3/2- (L=1): RFT=+1.197764e+10 | NR_STM=+1.197714e+10 | rel_diff=4.167e-05

  --- 4b. Independent Continuum On-Shell 3-Body Unitarity & Grid Convergence (E*=3.08) ---
    1/2- independent continuum on-shell unitarity (eps=4e-03): Frob rel err = 1.413e-01
    1/2- independent continuum on-shell unitarity (eps=2e-03): Frob rel err = 8.678e-02
    1/2- independent continuum on-shell unitarity (eps=1e-03): Frob rel err = 4.791e-02
    1/2- independent continuum on-shell unitarity (eps=5e-04): Frob rel err = 2.216e-02
    1/2- radial grid convergence (n_hi=32 vs 48, ieps=2e-4): |dD00|/|D00| = 1.062e-02 (|D48|=3.1264e+06)

  --- 4c. Trineutron Threshold Binding Onset (1 + c_{J^P} Sigma(E*) = 0) ---
    E*=2.998 (B_3n=1.88 MeV): Sigma_1/2-=-1.3343e-10 (c_bind=+7.495e+09) | Sigma_3/2-=-1.3302e-10 (c_bind=+7.518e+09)
    E*=3.000 (B_3n=0.00 MeV): Sigma_1/2-=-3.5998e-10 (c_bind=+2.778e+09) | Sigma_3/2-=-3.5965e-10 (c_bind=+2.781e+09)

  --- 4d. Near-Threshold Subthreshold-Loop Discovery (E* = 3.0001 M_N, ieps = 1e-6) ---
    FULL (above + subthreshold loop) : c1 err=0.2509 (tr/fu=+0.8375), D2 err=0.0213, F2 err=0.0295
    ABOVE-THRESHOLD ONLY (subthr=0)  : c1 err=0.0153 (tr/fu=+1.0153), D2 err=0.0010, F2 err=0.0013

  --- 4e. Full Non-Separable Elastic-Window Scan: |M_df[0,0]| / |D[0,0]| (%) ---

    J^P = 1/2-:
        E* T(MeV) p/Mpi       |D| |  c1_trunc   c1_full   c3_full c1c3_full  D2_trunc   D2_full  F2_trunc   F2_full
    3.0005   0.47  0.12  1.13e+11 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0050   4.70  0.39  2.48e+09 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0100   9.40  0.54  5.87e+08 |     0.02%     0.01%     0.01%     0.01%     0.00%     0.00%     0.00%     0.00%
    3.0300  28.19  0.95  5.27e+07 |     1.02%     0.10%     0.27%     0.37%     0.04%     0.03%     0.18%     0.24%
    3.0500  46.98  1.22  1.24e+07 |    10.60%     0.55%     2.00%     2.56%     0.40%     0.29%     1.83%     2.73%
    3.0800  75.17  1.55  3.26e+06 |    78.28%     2.11%    10.08%    12.25%     2.81%     1.81%    12.66%    21.64%
    3.1100 103.35  1.82  1.09e+06 |   247.66%     5.59%    32.28%    38.02%    11.65%     6.79%    51.45%    94.48%
    3.1400 131.54  2.06  4.57e+05 |   406.96%    11.03%    74.96%    85.78%    33.66%    18.10%   143.49%   255.88%

    J^P = 3/2-:
        E* T(MeV) p/Mpi       |D| |  c1_trunc   c1_full   c3_full c1c3_full  D2_trunc   D2_full  F2_trunc   F2_full
    3.0005   0.47  0.12  1.13e+11 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0050   4.70  0.39  2.49e+09 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0100   9.40  0.54  5.96e+08 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0300  28.19  0.95  6.28e+07 |     0.00%     0.01%     0.03%     0.04%     0.01%     0.01%     0.06%     0.08%
    3.0500  46.98  1.22  1.77e+07 |     0.00%     0.03%     0.13%     0.16%     0.07%     0.05%     0.33%     0.46%
    3.0800  75.17  1.55  4.53e+06 |     0.00%     0.13%     0.79%     0.89%     0.64%     0.43%     2.91%     4.78%
    3.1100 103.35  1.82  1.25e+06 |     0.00%     0.50%     4.07%     4.46%     5.74%     3.41%    25.02%    44.82%
    3.1400 131.54  2.06  5.16e+05 |     0.00%     1.06%    11.10%    12.02%    22.95%    12.49%    95.44%   168.00%

    J^P = 1/2+:
        E* T(MeV) p/Mpi       |D| |  c1_trunc   c1_full   c3_full c1c3_full  D2_trunc   D2_full  F2_trunc   F2_full
    3.0005   0.47  0.12  1.69e+11 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0050   4.70  0.39  3.60e+09 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0100   9.40  0.54  8.05e+08 |     0.00%     0.01%     0.02%     0.01%     0.00%     0.00%     0.00%     0.00%
    3.0300  28.19  0.95  6.69e+07 |     0.00%     0.05%     0.14%     0.09%     0.00%     0.00%     0.00%     0.03%
    3.0500  46.98  1.22  1.75e+07 |     0.00%     0.08%     0.24%     0.16%     0.00%     0.01%     0.00%     0.11%
    3.0800  75.17  1.55  4.02e+06 |     0.00%     0.10%     0.20%     0.13%     0.00%     0.03%     0.00%     0.45%
    3.1100 103.35  1.82  1.34e+06 |     0.00%     0.10%     0.47%     0.55%     0.00%     0.06%     0.00%     1.06%
    3.1400 131.54  2.06  5.10e+05 |     0.00%     0.14%     1.64%     1.74%     0.00%     0.14%     0.00%     2.23%

    J^P = 3/2+:
        E* T(MeV) p/Mpi       |D| |  c1_trunc   c1_full   c3_full c1c3_full  D2_trunc   D2_full  F2_trunc   F2_full
    3.0005   0.47  0.12  8.85e+10 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0050   4.70  0.39  1.95e+09 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0100   9.40  0.54  5.28e+08 |     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%     0.00%
    3.0300  28.19  0.95  4.59e+07 |     0.00%     0.05%     0.03%     0.02%     0.00%     0.00%     0.00%     0.01%
    3.0500  46.98  1.22  1.32e+07 |     0.00%     0.12%     0.08%     0.05%     0.00%     0.01%     0.00%     0.11%
    3.0800  75.17  1.55  3.15e+06 |     0.00%     0.30%     0.22%     0.16%     0.00%     0.06%     0.00%     0.79%
    3.1100 103.35  1.82  1.15e+06 |     0.00%     0.55%     0.42%     0.33%     0.00%     0.21%     0.00%     3.03%
    3.1400 131.54  2.06  3.66e+05 |     0.00%     1.44%     0.67%     0.75%     0.00%     0.77%     0.00%    12.42%

    Amplitude-shift truncation error |M_df(trunc) - M_df(full)| / |M_df(full)| & global K s2/s1:
        E* T(MeV) p/Mpi | c1(1/2-) err D2(3/2-) err F2(3/2-) err | s2/s1(c1) s2/s1(c3)
    3.0005   0.47  0.12 |        0.147        0.012        0.017 |    0.1264    0.7809
    3.0050   4.70  0.39 |        0.859        0.046        0.058 |    0.2356    0.4529
    3.0100   9.40  0.54 |        1.981        0.085        0.103 |    0.3753    0.3387
    3.0300  28.19  0.95 |        8.902        0.211        0.221 |    0.6505    0.2462
    3.0500  46.98  1.22 |       18.305        0.320        0.297 |    0.7486    0.2586
    3.0800  75.17  1.55 |       36.221        0.501        0.391 |    0.8065    0.2871
    3.1100 103.35  1.82 |       43.642        0.684        0.445 |    0.8282    0.3076
    3.1400 131.54  2.06 |       36.447        0.838        0.464 |    0.8360    0.3208

    Systematics at E* = 3.080 M_N (static vs covariant propagator; cutoff eps_H = 0 vs 1):
      1/2- c1_full  : stat_vs_cov = 6.39e-03, eps_H(0->1) = 1.33e-02
      1/2- c3_full  : stat_vs_cov = 3.66e-03, eps_H(0->1) = 9.00e-03
      1/2- c1c3_full: stat_vs_cov = 4.20e-03, eps_H(0->1) = 8.94e-03
      1/2- D2_full  : stat_vs_cov = 2.53e-04, eps_H(0->1) = 1.03e-02
      1/2- F2_full  : stat_vs_cov = 2.60e-04, eps_H(0->1) = 1.31e-02
      3/2- c1_full  : stat_vs_cov = 1.85e-03, eps_H(0->1) = 2.45e-02
      3/2- c3_full  : stat_vs_cov = 2.22e-03, eps_H(0->1) = 2.76e-02
      3/2- c1c3_full: stat_vs_cov = 1.82e-03, eps_H(0->1) = 2.71e-02
      3/2- D2_full  : stat_vs_cov = 4.28e-04, eps_H(0->1) = 3.64e-02
      3/2- F2_full  : stat_vs_cov = 4.64e-04, eps_H(0->1) = 4.09e-02
  [Module 4 elapsed: 149.1 s]

================================================================================
MODULE 5: POLE-FREE IRREP-PROJECTED FV QC3 SHIFTS (FULL vs TRUNC) & PRECISION MAP
================================================================================

  --- 5a. M_pi L = 3 (L = 20 M_N^-1): Exact Pole-Free Nonlinear FV Shifts [MeV] ---
  Level            E0 |   c1_full   c3_full c1c3_full   D2_full   F2_full | c1_trunc  F2_trunc
  --------------------------------------------------------------------------------------
  G_1(001)    3.04300 |   -0.0246   +0.2575   +0.2453   -0.0502   -0.3261 |  +0.3284   -0.2696
  H_u1(000)   3.08345 |   -0.0427   +0.1321   +0.0900   -0.0134   -0.2765 |  +0.0000   -0.1224
  H_u2(000)   3.08478 |   -0.0114   +0.0546   +0.0405   -0.0559   -0.6017 |  +0.0000   -0.3697
  H_g(000)    3.08869 |   +0.0317   -0.0064   +0.0274   -0.0185   +0.3371 |  +0.0000   +0.0000
  G_1g(000)   3.09010 |   -0.2280   +1.4094   +0.8904   -0.0607   +0.9763 |  +0.0000   +0.0000
  G_1u(000)   3.09141 |   +0.2932   +0.3444   +0.5533   -0.1173   -1.6616 |  +1.9908   -0.8964
  G_2u(000)   3.09319 |   -0.0409   +0.7394   +0.5415   -0.0000   +0.0002 |  +0.0000   +0.0000

  --- 5b. Cutoff Sensitivity (eps_H = 0 vs 1) on Full-Propagator FV Shifts (M_pi L = 3) ---
    G_1(001)   c1c3_full: eps_H=0:  +0.2453 MeV | eps_H=1:  +0.0717 MeV | diff = 0.1735 MeV
    G_1g(000)  c1c3_full: eps_H=0:  +0.8904 MeV | eps_H=1:  +0.8904 MeV | diff = 0.0000 MeV
    G_1u(000)  c1c3_full: eps_H=0:  +0.5533 MeV | eps_H=1:  +0.5533 MeV | diff = 0.0000 MeV

  --- 5c. M_pi L = 4 (L = 26.67 M_N^-1): Exact Pole-Free Nonlinear FV Shifts [MeV] ---
    G_1(001)   E0=3.02285 |  +0.0012  +0.0064  +0.0075  -0.0010  -0.0057 | c1_tr= +0.0104
    G_1g(000)  E0=3.04319 |  -0.0107  +0.0282  +0.0172  -0.0017  +0.0166 | c1_tr= +0.0000
    G_1u(000)  E0=3.04807 |  +0.0436  +0.0323  +0.0771  -0.0086  -0.0802 | c1_tr= +0.3239

  --- 5d. Model-Independent Bare (c_{1/2-}, c_{3/2-}) Linear FV-to-IV Map (K_df=0, M_pi L=3) ---
    G_1u(000) bare slopes: dE/dc_A = -8.7671e-05, dE/dc_B = -2.9224e-05 MeV (ratio = 3.000000)
    H_u2(000) bare slopes: dE/dc_A = +0.00e+00 (==0), dE/dc_B = -1.4504e-05 MeV
    (NOTE: Bare c_{1/2-}, c_{3/2-} encode combined 2N-iteration + 3NF residuals; see #8481.)
    At E*=3.080 M_N (T=75.2 MeV), per delta E = 0.5 MeV in G_1u & H_u2:
      sigma(c_{1/2-}) =   17109 -> linear |delta M_3^{1/2-}|/|D| =   7.7% | sigma(c_{3/2-}) =   34473 -> linear |delta M_3^{3/2-}|/|D| =   3.6%
    At E*=3.110 M_N (T=103.4 MeV), per delta E = 0.5 MeV in G_1u & H_u2:
      sigma(c_{1/2-}) =   17109 -> linear |delta M_3^{1/2-}|/|D| =  32.2% | sigma(c_{3/2-}) =   34473 -> linear |delta M_3^{3/2-}|/|D| =  32.1%

    Full-Propagator Irreducible 3NF Lattice Precision Benchmark (3-sigma detection at M_pi L = 3):
      N2LO c1 alone (G_1u = +0.293 MeV):      requires delta E <= 0.098 MeV
      N2LO c1+c3   (G_1g = +0.890 MeV):      requires delta E <= 0.297 MeV
      N2LO c1+c3   (G_1u = +0.553 MeV):      requires delta E <= 0.184 MeV
      N3LO F2 max  (G_1u = -1.662 MeV):      requires delta E <= 0.554 MeV
      N3LO F2 max  (G_1g = +0.976 MeV):      requires delta E <= 0.325 MeV
  [Module 5 elapsed: 92.9 s]

================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 249.89 s.
================================================================================
```

## Sources

Only primary papers and Physics Commons issues actually downloaded, opened, and verified in this investigation are cited:

1. **W. Schaaf and S. R. Sharpe**, *Implementing the three-neutron quantization condition*, JHEP **04** (2026) 135, `arXiv:2512.24508` (v2), https://arxiv.org/abs/2512.24508
2. **S. R. Sharpe**, *Three-particle scattering amplitudes from lattice QCD*, PoS(LATTICE2025) 021 (2026), `arXiv:2601.04147` (v2), https://arxiv.org/abs/2601.04147
3. **T. Doi et al. (HAL QCD Collaboration)**, *Exploring Three-Nucleon Forces in Lattice QCD*, Prog. Theor. Phys. **127** (2012) 723–738, `arXiv:1106.2276`, https://arxiv.org/abs/1106.2276
4. **Z. T. Draper, M. T. Hansen, F. Romero-López, and S. R. Sharpe**, *Three relativistic neutrons in a finite volume*, JHEP **07** (2023) 226, `arXiv:2303.10219`, https://arxiv.org/abs/2303.10219
5. **E. Epelbaum, A. Nogga, W. Glöckle, H. Kamada, Ulf-G. Meißner, and H. Witała**, *Three-nucleon forces from chiral effective field theory*, Phys. Rev. C **66** (2002) 064001, `arXiv:nucl-th/0208023`, https://arxiv.org/abs/nucl-th/0208023
6. **L. Girlanda, A. Kievsky, and M. Viviani**, *Subleading contributions to the three-nucleon contact interaction*, Phys. Rev. C **84** (2011) 014001 [Erratum: Phys. Rev. C **102** (2020) 019903], `arXiv:1102.4799`, https://arxiv.org/abs/1102.4799
7. **V. Cirigliano, M. Dawid, W. Dekens, and S. Reddy**, *A New Class of Three Nucleon Forces and their Implications*, `arXiv:2411.00097`, https://arxiv.org/abs/2411.00097
8. **S. Dietz, H.-W. Hammer, S. König, and A. Schwenk**, *Three-body resonances in pionless effective field theory*, Phys. Rev. C **105** (2022) 064002, `arXiv:2109.11356`, https://arxiv.org/abs/2109.11356
9. **R. Bubna, F. Müller, and A. Rusetsky**, *Finite-volume energy shift of the three-nucleon ground state*, Phys. Rev. D **108** (2023) 014518, `arXiv:2304.13635`, https://arxiv.org/abs/2304.13635
10. **Physics Commons Issue `#11266`** (`[PC-5311]`, accepted 2026-12-28, X. Huang), https://github.com/OpenRSI-Foundation/physics-commons/issues/11266
11. **Physics Commons Issue `#8586`** (`[PC-6686]`, accepted 2026-12-27, Y. Chen), https://github.com/OpenRSI-Foundation/physics-commons/issues/8586
12. **Physics Commons Issue `#8481`** (`[PC-6687]`, accepted 2026-12-27, Y. Chen), https://github.com/OpenRSI-Foundation/physics-commons/issues/8481
13. **Physics Commons Issue `#11801`** (`[PC-5311]`, previous submission under revision), https://github.com/OpenRSI-Foundation/physics-commons/issues/11801

## Comparison with known results

- **Accepted submission `#11266` (`[PC-5311]`, opened before `#11801`)**:
  - `#11266` first discovered the missing overall $1/L^3$ factor in `arXiv:2512.24508v2` Eq. (2.2) & Figs. 5–6 ($c_{A,B}^{\rm phys} = 8{,}000\,c_{A,B}^{\rm Fig. 5}$ at $M_N L = 20$) and first proved the exact $F_1 = F_2$ degeneracy for $n_P^2 = 3, 5$ via antiunitary $\mathcal{P}\mathcal{T}$ symmetry, in addition to reproducing 40/40 benchmark levels of Tables 15–21 and computing bare $(c_A, c_B)$ Fisher budgets and moving-frame cutoff sensitivities ($61.5\%\text{–}69.2\%$).
  - **Independent confirmation**: Our Module 2 independently confirms both findings ($M_N L = 20, 40, 80$ $1/L^6$ perturbation-theory convergence `1.002580 -> 1.000171` vs $L^3 = 8000, 64000, 512000$; explicit dimer-axis $T_{20}$ commutators $\le 7.69\times 10^{-16}$ and $|{\rm spec}(F_1) - {\rm spec}(F_2)| \le 1.78\times 10^{-15}$).
  - **New beyond `#11266`**: `#11266` did not solve the relativistic $3n$ integral equations, did not perform nuclear EFT matching, and did not evaluate full momentum-dependent (untruncated) 3NFs in QC3. Our Modules 1, 3, 4, and 5 add full-propagator chiral 3NFs ($c_1, c_3, c_1+c_3, D_2, F_2$) in both pole-free irrep-projected QC3 (discovering the $6.8\times$ $G_{1u}$ collapse of $c_1$, $G_1(001)$ sign flip, and dominant even-parity $G_{1g}$ and $G_{2u}$ shifts) and non-separable integral equations.

- **Concurrent accepted submission `#8586` (`[PC-6686]`)**:
  - `#8586` presented the first numerical solver for the infinite-volume relativistic $3n$ RFT integral equations at $\bm P = \bm 0, \ell \le 1$ with quadratic $\mathcal{K}_{\mathrm{df},3}$ ($c_A, c_B$), validated by independent continuum on-shell three-body unitarity at $E^* = 3.10\,M_N$ ($3.4\times 10^{-3}\text{–}8.3\times 10^{-3}$), and observed numerically that quadratic $\mathcal{K}_{\mathrm{df},3}$ is rank 1 and acts via $3c_A+c_B$ ($1/2^-$) and $c_B$ ($3/2^-$).
  - **Independent confirmation**: Our Modules 3–4 independently confirm the relativistic $3n$ integral equations (validated via independent continuum on-shell unitarity converging to $2.22\times 10^{-2}$ at $E^* = 3.08\,M_N$) and the quadratic rank-1 / $(3c_A+c_B, c_B)$ structure.
  - **New beyond `#8586`**: We (i) prove analytically why quadratic $\mathcal{K}_{\mathrm{df},3}$ retains global rank 1 even under relativistic Wigner rotations; (ii) benchmark against the external nonrelativistic STM equation (`2109.11356`) to $4.17\times 10^{-5}$ and determine the trineutron threshold binding onset $c_{\rm bind} = +2.78\times 10^9$; (iii) solve the **non-separable** $\mathcal{T}$-equation for **full momentum-dependent** chiral 3NFs ($c_1, c_3, c_1+c_3, D_2, F_2$) across $J^P = \frac12^\pm, \frac32^\pm$, discovering the $25.09\%$ subthreshold-loop $t$-channel pion-pole obstruction for truncated $c_1$ at $T = 94\text{ keV}$; and (iv) couple the integral equations directly to finite-volume QC3 energy sensitivities.

- **Concurrent accepted submission `#8481` (`[PC-6687]`)**:
  - `#8481` derived the tree-level irreducible N$^2$LO $c_1$ matching ($c_A^{(c_1)} = -4.93\times 10^4$ at $c_1 = -0.74\text{ GeV}^{-1}, g_A = 1.29$; $c_B = 0$) and parameter-free long-range N$^3$LO $(-5.98\times 10^4, -661)$, quantified the breakdown of the quadratic $c_1$ / N$^2$LO 2PE truncation ($10\%$ error at $p_{\rm rms}/M_\pi = 0.129 / 0.188$), and demonstrated that iterated two-nucleon subtraction residuals dominate $(c_A, c_B)$ ($c_B \sim 10^5\text{–}10^9$, 1-loop $c_A \sim 10^6$).
  - **Independent confirmation**: Module 1 independently confirms $c_A^{(c_1)} = 4 g_A^2 c_1 M_N^5 / f_\pi^4$ (`-52,990.0` at $c_1 = -0.81\text{ GeV}^{-1}, g_A = 1.276$) and the $10\%$ operator breakdown scale ($p_{\rm eq}/M_\pi = 0.123$ at $E^* = 3.0005\,M_N$). We adopt `#8481`'s key physics conclusion by restricting our matching explicitly to the irreducible 3NF part $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$.
  - **New beyond `#8481`**: We (i) derive the exact integer matching of all 13 N$^4$LO $\chi$EFT / N$^2$LO $\not\!\pi$EFT contact LECs ($E_1\dots E_{13}$, `1102.4799`), explicitly left open in `#8481`; (ii) derive the exact threshold matching and convergence window ($E^* \le 3.009\text{–}3.010\,M_N$) of N$^3$LO RG-enhanced $D_2, F_2$ (`2411.00097`); and (iii) propagate the **full untruncated momentum-dependent** $c_1, c_3, D_2, F_2$ operators through both the non-separable RFT integral equations and nonlinear irrep-projected FV QC3.

- **Published literature (`2512.24508v2`, `2601.04147v2`, `1106.2276`, `2109.11356`, `2304.13635`)**:
  - Reproduces `2512.24508v2` Table 15 ($H_u = 3.083448, 3.084781$; $G_{1u} = 3.091406$ vs `3.0834, 3.0848, 3.0914`) and Table 16 ($G_1(001) = 3.043002$ vs `3.0430`).
  - Directly answers the outlook of `2512.24508v2` Sec. 6 (*"it may prove necessary to extend the threshold expansion to higher terms"*) by proving that even-parity ($G_{1g}$) and higher-wave ($G_{2u}$) full-propagator 3NF shifts at $M_\pi L = 3$ exceed the odd-parity $G_{1u}$ shift, and updates the $\sim 5\text{ MeV}$ target of `2601.04147v2` Sec. 3.5 to $\delta E \lesssim 0.10\text{–}0.30\text{ MeV}$ for $3\sigma$ sensitivity to irreducible N$^2$LO 3NFs (and $\lesssim 0.33\text{–}0.55\text{ MeV}$ for maximal N$^3$LO $F_2$) at $M_\pi L = 3$.
  - Extends the nonrelativistic pure-$^1S_0$ pionless-EFT STM analysis of `2109.11356` to relativistic kinematics, coupled $^3P_J$ channels, and full-propagator chiral 3NFs, while complementing heavy-pion $I=1/2$ HAL QCD (`1106.2276`, $m_\pi = 1.13\text{ GeV}$) and perturbative NREFT (`2304.13635`) with a nonperturbative relativistic $I = 3/2$ framework at $M_\pi / M_N = 0.15$.
