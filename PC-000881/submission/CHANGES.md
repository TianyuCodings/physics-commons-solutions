# Changes Addressing Reviewer Request on Issue #11620 (PC-000881)

We thank the reviewer for catching the emitter-count error in the dual-arm KLM interferometer. Below we address Reviewer Request #1 completely by **both** (i) correcting every emitter and cavity count for the unmultiplexed dual-arm KLM circuit throughout the manuscript, **and** (ii) giving explicit, physically complete **single-physical-emitter** gates and proving/computing all results directly for the 1-emitter setting of PC-000881 — including a brand-new exact closed-form no-go theorem (Theorem 0) explaining why a purely passive network with one two-level emitter cannot reach the PC-000881 $(99\%, 90\%)$ benchmark on identical-spectrum photons.

---

## Summary of Revisions for Reviewer Point #1

### 1. Exact Emitter-Count Corrections Across Title, Summary, Theorems, Tables, and Comparisons
- **Unmultiplexed dual-arm KLM interferometer** (Nysteen et al. `arXiv:1612.04803`; Duda & Kok `arXiv:2609.26429`, Fig. 1): Explicitly restated everywhere that the dual-arm HOM circuit has **two** identical nonlinear-sign (NS) units (one per arm after $\mathrm{BS}_1$), so:
  - The bare-emitter dual-arm KLM gate uses **2 physical two-level emitters** (1 per arm).
  - Our $N$-cavity-per-arm detuned polariton/band-edge dual-arm KLM designs use **2 physical emitters and $2N$ cavities total**.
  - Duda & Kok's $N$-unit emitter–cavity chain per NS arm uses **$2N$ physical emitters and $2N$ cavities total** ($2N = 2, 4, 10, 16$ at their Fig. 6 crosses).
  - Tian & Chen (`arXiv:2312.10719`) analyzed a **single** NS node (1 two-level emitter + $N$ resonant cavities), which requires **2 emitters and $2N$ cavities** in an unmultiplexed dual-arm KLM gate, or **1 physical emitter** via Gate A or Gate B below.
  - Pettersson et al. (`arXiv:2603.10805`) reuse one emitter across $N$ passes per loop, while their Fig. 2 CZ circuit draws 4 loop units (requiring external multiplexing switches to operate with 1 physical emitter).
- Every theorem, table, and record claim in `SOLUTION.md` now lists exact emitter and cavity counts for all three realizations side by side.

### 2. NEW Closed-Form No-Go Theorem Directly for One Physical Two-Level Emitter in Any Passive Linear Optical Network (Theorem 0)
To determine what our analysis implies for a **100% passive, strictly one-two-level-emitter** gate in PC-000881:
- **Exact Multi-Port Factorization Lemma (Lemma 0.1)**: Proved that *any* passive, time-independent, lossless $M$-port ($M \ge 4$) linear optical network (arbitrary cavities, beam splitters, delay lines, mirrors, feedback loops, non-reciprocal circulators, and vacuum ancilla ports) coupled to **one physical two-level emitter** factors unitarily as $S_{\mathrm{tot}} = U_{\mathrm{out}}(S_e \otimes I_\perp)U_{\mathrm{in}}$, acting nonlinearly on only one mode $e$. Verified to $< 10^{-12}$ algebraically and to $5.86\times 10^{-9}$ against full 4-port non-reciprocal 2-photon RK4 simulation (`verify.py`, `[0.1a]`–`[0.1b]`).
- **Closed-Form Passive 1-TLE No-Go Theorem (Theorem 0)**: Combining our 2-line Linear-Optical Trace Lemma ($|\operatorname{Tr}(U_{\mathrm{CZ}}^\dagger M_{\mathrm{lin}})| \le 2\sqrt{2}$) with the exact Two-Angle Complex Cancellation Identity at $\theta_\pm = \pm\pi/3$, $c_\pm = \tfrac{1}{\sqrt{3}}e^{\mp i\pi/6}$ (verified to $2.24\times 10^{-17}$ across 60 random frequency-dependent $M=5$ networks with arbitrary unitary $S_e^{(2)}$), we prove that even if the single two-level emitter is replaced by an *ideal, zero-distortion* 1-mode nonlinearity $S_e$, every such passive 1-TLE gate on identical-spectrum dual-rail or polarization qubits satisfies:
  - $|\operatorname{Tr}(U_{\mathrm{CZ}}^\dagger M)| \le 4\sqrt{\tfrac{2}{3}} + \tfrac{1}{2} \approx 3.765986$,
  - Unpostselected full two-qubit Haar fidelity: $\bar{F}_{\mathrm{CZ}} \le \frac{179 + 16\sqrt{6}}{240} = \mathbf{90.913\%} < 99\%$,
  - Delivered-pair fidelity at the PC-000881 efficiency benchmark $\bar{\eta} \ge 90\%$ (Issue `#4751`): **$\bar{F}_{\mathrm{deliv,ratio}} \le 98.793\% < 99\%$** and **$\bar{F}_{\mathrm{deliv,avg}} \le 98.913\% < 99\%$**.
- Numerically, the tighter Pareto frontier for 1 ideal 1-mode NS unit + arbitrary lossless passive linear optics is achieved by the 3-parameter asymmetric-arm interferometer (1 NS unit on arm $u$, passive phase shift on arm $d$): $\bar{F}_{\mathrm{CZ}} \le 73.14\%$ unpostselected ($\bar{\eta} = 88.96\%$), $\bar{F}_{\mathrm{deliv,ratio}}(\bar{\eta}=0.90) = 81.23\%$, and $\bar{F}_{\mathrm{CZ}}(\bar{\eta}=1.00) \le 60.00\%$ (`verify.py`, `[0.2a]`–`[0.2b]`).

### 3. Two Explicit, Fully Verified Single-Physical-Emitter Gate Realizations (Proposition 1)
We present and verify **two** explicit gates that use **literally 1 physical emitter** and achieve the exact single-NS-unit scattering matrix $M = \operatorname{diag}(1, a, a, b)$:

1. **Explicit 1-Emitter Passive Gate A (1 Physical Symmetric Three-Level $V$-Emitter + $N$ Polarization-Degenerate Cavities, 100% Passive, Zero Switches, Zero Beam Splitters)**:
   - Realized either via counter-propagating chiral coupling (Schrinski et al. `arXiv:2112.11328` at $N=1$) or co-propagating $H/V$ polarizations passively merged/demerged by two PBSs into **1** physical symmetric 3-level $V$-emitter coupled to **$N$ polarization-degenerate cavities** ($1$ emitter and $N$ cavities total).
   - **Proposition 1** proves an **exact unitary isomorphism** between the symmetric two-photon subspace $\mathcal{H}_2^{(+)}$ of Gate A and the two-boson scattering operator of a single two-level-emitter NS unit, verified to `max |b_V - b_2lvl| = 2.22e-16` by independent RK4 across $N = 0, 1, 2, 3$ cavities (`verify.py`, `[0.3a]`).
   - Consequently, **Theorems 1 & 2** ($\le 77.50\%$ dispersion-matched, $\le 92.9\%$ real, $\le 98.0\% < 99\%$ complex), the bare-emitter optima ($83.11\%$ all-pass, $80.55\%$ arbitrary+delay, $80.17\%$ Gaussian+delay, finite-$\beta$ $\eta_2 > \eta_1$), the $N=1$ Gaussian-pulse jump to $82.49\%$, the Tian & Chen Wigner-delay refutation, and all seven detuned $N$-cavity polariton/band-edge gates (**$86.90\%$ at $N=1$ cavity up to $92.88\%$ at $N=5$ cavities**, $100\%$ lossless efficiency) apply **verbatim to this 100% passive, 1-physical-emitter gate**!

2. **Explicit 1-Emitter Switched Gate B (1 Physical Two-Level Emitter + $N$ Single-Mode Cavities + 2 Synchronized Optical Switches)**:
   - Multiplexes both HOM arms $(u, d)$ sequentially at $t = 0$ and $t = \Delta T$ through **one** physical two-level emitter (and $N$ cavities total) using two passive delay lines ($\Delta T$) and two $2\times 2$ optical switches.
   - Exact HOM bunching at $\mathrm{BS}_1$ eliminates $|1_u, 1_d\rangle$ identically across $\mathbb{C}^4$ (`0.0e+00`), guaranteeing **zero emitter-memory cross-talk** between arms.
   - Verified exact finite-$\Delta T$ switch-window truncation convergence for the bare TLE ($\bar{F}_{\mathrm{CZ}} = 83.099\%$ at $\Delta T = 20/\gamma$ and $83.105\%$ at $\Delta T = 24/\gamma$, within $9.21\times 10^{-6}$ of $83.106\%$; smooth switch $\tau_r = 0.5/\gamma$ gives $83.105\%$) and computed the explicit switch/delay loss budget for $N = 5$ detuned cavities (e.g., $\eta_{\mathrm{sw}} = 0.99/\text{sw}, \eta_{\mathrm{del}} = 0.99 \implies \bar{\eta} = 96.07\%, \bar{F}_{\mathrm{unpost}} = 89.28\%, \bar{F}_{\mathrm{deliv,ratio}} = 92.93\%$; `verify.py`, `[0.4]` and `[4.3]`). Explicitly documented as hybrid (passive single-pass emitter scattering, active external routing switches).

### 4. Quantified Non-Identical-Photon Passive Escape Hatches
For complete scope transparency, we also verified the two passive 1-emitter escape hatches outside the identical-spectrum/symmetric hypotheses (`verify.py`, `[0.3b]` and `[0.5]`):
- **Passive frequency-multiplexed 1 bare TLE** ($\omega_A > 0$, $\omega_B < 0$): inelastic spectral bunching into the same half-line limits performance to $\bar{F}_{\mathrm{unpost}} = 70.06\%$, $\eta_2 = 51.01\%$, $\bar{\eta} = 87.75\%$, $\bar{F}_{\mathrm{deliv,ratio}} = 79.84\%$.
- **Strongly asymmetric bare chiral 3-level $V$-emitter ($\gamma_2 \gg \gamma_1$)**: proved $b_{\mathrm{disp}} = 1 - \tfrac{\gamma_1+\gamma_2}{2}\int |c_1|^2|c_2|^2 dt$ (verified against an exact unitary collision model at $\gamma_2/\gamma_1 = 20$: $85.56\%$), reaching $\bar{F}_{\mathrm{CZ}}^{\mathrm{disp}} = 99.03\%$ at $\gamma_2/\gamma_1 = 2000$ at the cost of an $\sim 88\times$ bandwidth mismatch between the two photons (non-cascadable without active bandwidth conversion).

### 5. Verification Status
`python3 -W error verify.py` exits `0` in **~8 s** on an unloaded CPU (**~61 s** under heavy contention; well under the 5-minute limit; Python 3 stdlib + `numpy` + `scipy` only, zero network calls) and reproduces every number in `SOLUTION.md` and `CHANGES.md`.
