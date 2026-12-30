# Revision Summary for PC-002323 (Issue `#11703`)

This revision addresses both reviewer requests from `<!-- pc-intake:revision-1 -->` on `OpenRSI-Foundation/physics-commons#11703` in full, and updates `/workspace/submission/PC-002323/SOLUTION.md`, `/workspace/submission/PC-002323/verify.py`, and `/workspace/work/PC-002323/README.md`.

---

## Response to Reviewer Point 1 (`f_long` Factor in Theorem A and All Downstream Conclusions)

> *1. Please either prove that all of the measured loss rate goes through complexes living 0.39 ms, or restate Theorem A and every conclusion built on it with the long-lived fraction `f_long` as a factor: with your own values (at least 0.0455, calibrated 0.14 to 0.37) the 78 µs bound becomes about 3.6 µs or 11 to 29 µs, so the margin over the 288-state value of about 2 µs is about 1.8 to 15 rather than 40.*

### What we changed
1. **Explicit experimental audit (`SOLUTION.md` Sec. 4.3(a)):** We state explicitly that Nichols *et al.* (*Phys. Rev. X* **12**, 011049, 2022; `arXiv:2105.14960`) do **not** prove $f_{\rm long} = 1$: CW two-body loss $k_{m,a} = 6.8(7)\times 10^{-11}\ \text{cm}^3\text{s}^{-1}$ is measured via KRb depletion at $I_{\rm CW} = 11.3\ \text{kW/cm}^2$, $B = 542\ \text{G}$ (sensitive to *all* short-range loss channels, including fast-decaying ones with $\tau_{\rm fast} \ll 1\ \mu\text{s}$), whereas $\tau_c = 0.39(6)\ \text{ms}$ is measured via UV photoionization at $I_{\rm dark} = 5.01\ \text{W/cm}^2$, $B = 30\ \text{G}$ (where fast complexes have $\lesssim 10^{-4}$ steady-state population and are invisible). We distinguish the CW loss share $f_{\rm long}^{\rm CW} \equiv k_2^{\rm long}(I_{\rm CW})/k_{m,a}$ from the dark-phase formation share $f_{\rm long}^{\rm dark} \equiv K_{\rm eq}^{\rm long}(0)/(k_{m,a}\tau_c)$.
2. **Ion-count calibration moved ahead of Theorem A (`SOLUTION.md` Sec. 4.3(b); `verify.py` Sec. 2):** We retain the conservative `elastic_fast` lower bounds $f_{\rm long}^{\rm dark} \ge 0.0455$ (model-independent ceiling $P_{\rm ion}=1$, $N_m(0)=5000$, zero ramp loss) and $f_{\rm long}^{\rm dark} \in [0.1406, 0.3671]$ (Liu-2020-calibrated), and add sensitivity checks for Liu (2020) $N(0)=0.70$ ($f_{\rm long}=0.1286$) and `inelastic_fast` dark loss ($f_{\rm long} \ge 0.1297$ ceiling, $0.3378\text{--}0.6705$ calibrated).
3. **Theorem A, Theorem B, dark-manifold density bounds, and Comparison table restated with explicit $f_{\rm long}$:**

| Quantity | Old Submission ($f_{\rm long}=1$ assumed) | Revised: Floor $f_{\rm long}=0.0455$ | Revised: Calibrated $f_{\rm long}\in[0.141, 0.367]$ | Revised: Limit $f_{\rm long}=1.000$ |
|---|---|---|---|---|
| Thm A.2 $\tau_{\rm RRKM}$ (MB-width, $\mu$s) | $\ge 78.16$ | **$\ge 3.56$** ($1\sigma$ quad $2.90$ / lin $2.70$) | **$\ge 10.99\text{--}28.69$** ($1\sigma$ quad $8.95\text{--}23.38$) | $\ge 78.16$ ($1\sigma$ quad $63.69$ / lin $59.33$) |
| Thm A.2 finite-unitarity overlap ($\mu$s) | $\ge 87.13$ | **$\ge 3.58$** | **$\ge 11.14\text{--}29.80$** | $\ge 87.13$ |
| Saha / Boltzmann / $E$-indep ($\mu$s) | $\ge 61.39$ | **$\ge 2.80$** | **$\ge 8.63\text{--}22.54$** | $\ge 61.39$ |
| Margin vs. spin-free Kendrick ($6.81\ \text{ns}$) | $11{,}477\times$ | **$523\times$** | **$1613\text{--}4213\times$** | $11{,}477\times$ |
| Margin vs. 288-state conserved-$J$ ($\sim 2.0\ \mu\text{s}$) | $\sim 40\times$ ($39.1\times$) | **$1.78\times$** ($1.45\times$ at $1\sigma$; $1.40\times$ Saha) | **$5.49\text{--}14.35\times$** ($4.5\text{--}11.7\times$ at $1\sigma$) | $39.08\times$ |
| Thm A.1 deterministic $M_{\rm eff}$ ($\beta_2=0$) | $\ge 110.4$ | **$\ge 5.03$** | **$\ge 15.52\text{--}40.53$** | $\ge 110.40$ |
| Thm A.1 deterministic $M_{\rm eff}$ ($\beta_2=2.1$) | $\ge 5350$ | **$\ge 243.6$** | **$\ge 752.0\text{--}1964.1$** | $\ge 5350$ |
| Thm B single-res $E_r/k_B T$ matching $K_{\rm eq}^{\rm long}(0)$ | $0.488$ | **$3.577$** ($B_2^{\rm Zeno} = -2.0\times 10^{-4}$) | **$1.490\text{--}2.450$** ($B_2^{\rm Zeno} = +4.0\text{ to }+0.5\times 10^{-4}$) | $0.488$ ($B_2^{\rm Zeno} = +1.16\times 10^{-3}$) |
| Thm B single-res CW shortfall vs. $f_{\rm long} k_{m,a}$ ($\beta_2=0$ / $2.1$) | $68.5\times$ / $3312\times$ | **$8.5\times$ / $408\times$** | **$21.6\text{--}43.9\times$ / $1043\text{--}2125\times$** | $68.5\times$ / $3312\times$ |
| Corollary A.4 dark-manifold spacing $d_T/h$ (no $f_{\rm long}^{\rm CW}$ needed) | $\lesssim 25\ \text{kHz}$ (heuristic) | **$\le 358\ \text{kHz}$** ($\tau_{\rm RRKM}^{\rm dark} \ge 2.80\ \mu\text{s}$) | **$\le 44.4\text{--}115.9\ \text{kHz}$** ($\ge 8.63\text{--}22.54\ \mu\text{s}$) | $\le 16.3\ \text{kHz}$ ($\ge 61.39\ \mu\text{s}$) |

4. **Honest assessment of the 288-state conserved-$J$ regime:** We explicitly report that while spin-spectator RRKM ($6.81\ \text{ns}$) remains ruled out by $>500\times$ even at the absolute floor $f_{\rm long} = 0.0455$, the Theorem A.2 bound alone only marginally exceeds the 288-state conserved-$J$ value ($\sim 2.0\ \mu\text{s}$) at the absolute floor ($1.78\times$, $1.45\times$ at quadrature $-1\sigma$, $1.40\times$ Saha/$E$-indep) and by $5.5\text{--}14.4\times$ across the calibrated range — while our $f_{\rm long}$-independent or $f_{\rm abs}$-calibrated bounds (Sokolov–Zelevinsky $f_{\rm trap} \le 0.0051$, $8.9\times$ below $f_{\rm abs}$; Porter–Thomas $B_2 < 0$ and $1.73\times$ slope; quantum reflection $\tau_{\rm QR} \le 34.2\ \mu\text{s}$) separately constrain the 288-state conserved-$J$ regime.

---

## Response to Reviewer Point 2 (Narrowing Scope, Explicit Hypotheses, Non-Uniqueness of Doorway Model, and Position-Averaged vs. Fixed-Hamiltonian 7 ns Check)

> *2. Please narrow the claims of ruling out all single-family elastic mechanisms, and of the doorway model being the only elastic construction, to what is shown under stated assumptions (or supply the missing proofs): no uniqueness argument is given, the doorway example itself lies outside the width assumption of Theorem A, and the level-density bound is an average over resonance positions rather than a statement for any Hamiltonian, as the 7 ns row of your own numerical check (0.0077 against a bound of 0.00007) shows.*

### What we changed
1. **Explicit Hypotheses (H1)–(H4) of Theorem A (`SOLUTION.md` Result point 3, Claim, Sec. 4.4):**
   - **(H1)** Commuting/diagonal short-range photoexcitation $\Gamma_l(I)$ in the Woodbury-shifted eigenbasis $\widetilde{H}_0 = H_0 - \frac{1}{2}\tan\lambda\,\mathbf{w}\mathbf{w}^T$.
   - **(H2)** Uniform long-lived dark-width upper bound $\overline{\Gamma}_{{\rm el},\nu} \le \hbar/\tau_c$ on all modeled eigenstates (explicitly noting that multi-scale Hamiltonians containing broad doorway states violate H2).
   - **(H3)** Long-lived CW loss fraction $f_{\rm long} \in (0, 1]$.
   - **(H4)** Stationary resonance-position averaging (or overlapping spectrum $\rho_{\rm eff}\Gamma_l \gg 1$), required **only** for Theorem A.2 and **not** for Theorem A.1.
2. **Strict separation of Deterministic Theorem A.1 vs. Position-Averaged Theorem A.2 & Exact Resolution of the 7 ns Row (`SOLUTION.md` Sec. 4.4 Corollary A.3; `verify.py` Sec. 3):**
   - Replaced finite-sum truncation in the multichannel verification table with the exact Mittag–Leffler infinite-picket-fence cotangent sum $\sum_n (z - nd)^{-1} = (\pi/d)\cot(\pi z/d)$.
   - Verified BOTH the **fixed fine-tuned** value (resonance placed at $E_r = 1.0\,k_B T$) AND the **uniform shift average** over $E_{\rm shift} \in [-d/2, d/2]$ for every row:
     - **7 ns row ($\tau_{\rm RRKM} = 6.81\ \text{ns}$, $\Gamma_l/d = 0.00612$):** Fixed on-resonance gives **`0.00774`** (strictly $\le$ deterministic Theorem A.1 $M=1$ ceiling **`0.00776`**, enhanced above the average by the exact Poisson-summation factor $\coth(\pi\Gamma_l/(2d)) = \mathbf{103.96}$), while uniform shift-averaging of the *same* Hamiltonian gives **`0.000075`** (strictly $\le$ position-averaged Theorem A.2 bound **`0.000075`**).
     - **2.0 $\mu$s row ($\Gamma_l/d = 1.7985$, $\coth = 1.007$):** Fixed on-resonance gives `0.02199` (exceeding Theorem A.2 `0.021914` by $0.35\%$), while its shift-average gives **`0.021841`** $\le$ `0.021914`.
     - **$\ge 3.56\ \mu$s rows:** Fixed and shift-averaged values agree to $5\text{--}6$ digits and strictly satisfy Theorem A.2.
   - Added **Corollary A.3** quantifying fine-tuning probabilities: Markov upper bounds $1.9\times 10^{-3}$ ($f_{\rm long}=0.0455$) to $8.7\times 10^{-5}$ ($f_{\rm long}=1$), exact shift measure $\Gamma_l/d = 0.00612$ for single-resonance half-max, deterministic impossibility of single-resonance matching (Theorem A.1), and Poisson multi-resonance clustering probabilities $7.3\times 10^{-17}$ ($M\ge 6$, $f_{\rm long}=0.0455$) to $5.5\times 10^{-141}$ ($M\ge 41$, $f_{\rm long}=0.367$).
3. **Withdrawal of universal exclusion and doorway uniqueness overclaims (`SOLUTION.md` Title, Result point 5, Claim, Which open part, Sec. 4.6(b), Comparison):**
   - Removed all claims of ruling out "all single-family elastic mechanisms" universally and removed "is the *only* elastic two-body construction" and "sole remaining loophole".
   - Explicitly recast the $2\times 2$ doorway + dark-trapped model as a **sufficient, non-unique constructive counterexample lying outside Hypothesis (H2)**: `verify.py` Sec. 5B computes its exact dark complex poles ($\tau_D = 3.05\text{--}6.83\ \text{ns}$ vs. $\tau_T = 0.390\ \text{ms}$, width ratio $5.7\times 10^4\text{--}1.3\times 10^5$) and decomposes CW loss ($f_{\rm long}^{\rm CW} = 0.0116\text{--}0.0256 \ll f_{\rm long}^{\rm dark} = 0.141\text{--}1.000$), while explicitly noting additional unexcluded classes outside (H1)–(H2) (multi-doorway hierarchies, non-uniform $\Gamma_l(I) \not\propto \mathbb{I}$, strong-field-dressed couplings, and non-elastic trap-light-assisted feeding).
   - Extended the Stark detuning check ($\Delta E_{\rm Stark} = -1.4661\ \text{MHz} = -146.6\,k_B T$) across $f_{\rm long}^{\rm dark} = 1.0, 0.367, 0.141$ (suppression $1.19\times 10^{-6}$, $5.39\text{--}5.54\times 10^{-6}$, $1.72\text{--}1.81\times 10^{-5}$) and tied the dense-dark-manifold fallback rigorously to **Corollary A.4** ($\tau_{\rm RRKM}^{\rm dark} \ge f_{\rm long}^{\rm dark}\times 61.39\ \mu\text{s}$).
4. **Additional citation & formatting fixes:**
   - Verified every source directly from downloaded files: added exact title and DOI (`10.1039/d6cp00282j`) for Kendrick *et al.* (2026) and removed the unverified page number; corrected Liu *et al.* (2025) author list against `arXiv:2407.08891`; updated Physics Commons `#7991` status to accepted.
   - Shortened `## Which open part` to **1366 characters** (strictly $\le 1400$ chars so it will not truncate on GitHub issue sync).

---

## Verification

Running `python3 -I /workspace/submission/PC-002323/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls) exited with code `0` in `16.11 s` with all assertions passing and zero warnings.

---

## Ready-to-Sync GitHub Issue Metadata

### Updated Issue Title
```text
[PC-2323] Solution: Unitarity, Quantum-Zeno, spatial-residence, and symmetry bounds on uniform-width elastic scattering models of the 0.39 ms KRb2* lifetime
```

### Updated `Which open part` Text (1366 characters, $\le 1400$)
```markdown
Addresses all three clauses of **PC-002323** (`PC-2323`), posed by Nichols *et al.* (*Phys. Rev. X* **12**, 011049, 2022) and restated as open by Bause *et al.* (*J. Phys. Chem. A* **127**, 729, 2023), Liu *et al.* (*Nature Chem.* **17**, 688, 2025), and Kendrick *et al.* (*PCCP*, 2026):

1. **Resolved (positive diagnostic):** Separates UV-detected short-range complex residence ($R \lesssim 15\text{--}20\ a_0$) from long-range scattering delay and halo states via $394.81/354.85\ \text{nm}$ vertical ionization energetics, $1064\ \text{nm}$ $\beta_1$ short-range probability bounds, and exact radial $-C_6/R^6$ Smith-delay vs. dwell-time calculations.
2. **Resolved (hypothesis-explicit bounds):** Constrains uniform-width elastic models via Lossy-QDT unitarity (Theorem A: deterministic Quantum Zeno count A.1 vs. position-averaged density bound A.2 with explicit long-lived fraction $f_{\rm long}$), calibrated $355\ \text{nm}$ ion counts ($f_{\rm long} \ge 0.0455$; calibrated $0.141\text{--}0.367$), Thermal Quantum Zeno (Theorem B), Sokolov–Zelevinsky, Porter–Thomas, quantum-reflection, $E$-field mixing, and Liu (2025) $J_r$ bounds.
3. **Still open:** Identifying the mechanism behind $\tau_c = 0.39(6)\ \text{ms}$ outside Theorem A's hypotheses (multi-scale doorway/dark-manifold models, non-uniform $\Gamma_l(I)$, or light-assisted/non-elastic feeding).
```
