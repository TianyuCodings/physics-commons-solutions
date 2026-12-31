# Changes in Response to Reviewer Feedback on Issue `#11516` (PC-000167, Revision Round 2)

We thank the reviewers for the Revision Round 2 audit of `#11516`. Both points raised by the reviewers were reproduced exactly and have been addressed in full in `SOLUTION.md`, `verify.py`, and the ready-to-paste synchronization blocks below for the GitHub issue body and `PC-000167/README.md`.

---

## Response to Revision Round 2, Request 1
> *Please withdraw the statement that the quark-wavepacket fragmentation profile has quantified finite-volume uncertainty bands and label the profile as not converged in volume (or demonstrate convergence on larger lattices): running your own Module 4e construction (m/m_S = 0.177, P = 0.45, z = 0.65, t = 3.5) for N = 10, 12, 14, 16, 18, 20 gives 0.349, 0.420, 0.488, 0.517, 0.488, 0.411, and at N = 20 the values for t = 2.5, 3.5, 4.5 (0.370, 0.411, 0.413) all lie outside your N = 14 band 0.493 ± 0.039.*

### What we withdrew, verified, and added
1. **Withdrawn claim & explicit non-convergence label:** Removed all statements claiming that the quark-wavepacket fragmentation profile $\mathcal{F}_q^\eta(z; N, P, t)$ has quantified finite-volume uncertainty bands (in `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py`). Both the fixed-volume $N=14$ profile (Module 4d) and the $N=10\text{--}20$ scaling sweep (Module 4e) are now **explicitly labeled as NOT converged in spatial volume**.
2. **Exact reproduction of the reviewer's $N=10\text{--}20$ audit inside `verify.py` (Module 4e):** Upgraded the exact-diagonalization Kogut–Susskind engine with vectorized sparse matrix construction, Néel-peaked Lanczos initialization, and incremental Krylov evolution (`0 -> 2.5 -> 3.5 -> 4.5`), extending Module 4e directly to $N = 10, 12, 14, 16, 18, 20$ (Hilbert dimension up to `184,756` in $Q=0$ and `167,960` in $Q=+1$, completing all 5 modules of `python3 -B -W error verify.py` in `~51–74 s`):

| $N$ | $PL/\pi$ | $Z(P)$ | $\mathcal{F}(t=2.5)$ | $\mathcal{F}(t=3.5)$ | $\mathcal{F}(t=4.5)$ | $\mathcal{F}_{\text{coh}}(3.5)$ | $\mathcal{F}_{\text{inc}}(3.5)$ | $\mathcal{F}_{\text{coh}}/\mathcal{F}$ | $\mathrm{Var}_{\text{conn}}(3.5)$ | $\Delta E_q$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `10` | `1.289` | `15.527` | `0.3906` | `0.3489` | `0.3377` | `0.1644` | `0.1845` | `47.1%` | `2.8646` | `1.4181` |
| `12` | `1.576` | `18.372` | `0.4773` | `0.4200` | `0.3949` | `0.2529` | `0.1671` | `60.2%` | `3.0692` | `1.6824` |
| `14` | `1.862` | `21.219` | `0.5346` | `0.4882` | `0.4573` | `0.3442` | `0.1440` | `70.5%` | `3.0564` | `1.9411` |
| `16` | `2.149` | `24.066` | `0.5308` | `0.5173` | `0.4925` | `0.3906` | `0.1267` | `75.5%` | `3.0487` | `2.1954` |
| `18` | `2.435` | `26.914` | `0.4662` | `0.4883` | `0.4770` | `0.3733` | `0.1150` | `76.4%` | `3.0964` | `2.4474` |
| `20` | `2.722` | `29.763` | `0.3696` | `0.4113` | `0.4127` | `0.3046` | `0.1067` | `74.1%` | `3.1756` | `2.6983` |

   - **Old claim (withdrawn):** $N=14$ time-window band `0.4934 +/- 0.0386` (`[0.4547, 0.5320]`) with shrinking increments `0.0710` ($N=10\to 12$) and `0.0682` ($N=12\to 14$) interpreted as finite-volume uncertainty quantification.
   - **New verified audit:** Matches the reviewer's $t=3.5$ values (`0.349, 0.420, 0.488, 0.517, 0.488, 0.411`) and $N=20$ time slice (`0.370, 0.411, 0.413`) identically, and asserts in `verify.py` that (i) $\mathcal{F}(t=3.5)$ peaks at $N=16$ (`0.5173`) and declines at $N=18$ (`0.4883`) and $N=20$ (`0.4113`), and (ii) all three $N=20$ values lie strictly below `0.4547`.
3. **Quantitative physical mechanism diagnosis added to Derivation Step 4.2 & Module 4e:** Decomposing $\mathcal{F}_q^\eta = \mathcal{F}_{\text{coh}} + \mathcal{F}_{\text{inc}}$ via $\langle\psi(t)|\mathcal{A}_1^\dagger\mathcal{A}_1|\psi(t)\rangle = |\langle\psi(t)|\mathcal{A}_1|\psi(t)\rangle|^2 + \mathrm{Var}_{\psi(t)}(\mathcal{A}_1)$ proves the exact two-part cause of non-convergence:
   - **Coherent $\theta=0\to\pi$ bulk electric-field quench & $PL\approx 2\pi$ interference crest:** Evolving a bare $Q=+1$ quark created on $|0\rangle_{\theta=0}$ under $\mathbb{H}_{Q=+1}(L_0=-1/2)$ imposes a macroscopic electric-field step $\langle L_n(0)\rangle \approx \mp 1/2$ across the entire chain, injecting extensive quench energy $\Delta E_q \approx \frac{1}{8}g^2 L$ (measured slope `0.1279/site` vs. exact $g^2/8 = 0.1250$) and driving opposite-sign bulk current oscillations ($\langle j_{5,n}^0(t=3.5)\rangle = -0.3155$ on left links `1..5` vs. `+0.4495` on right links `9..15` at $N=18$). For the centered wavepacket $x_0 = \frac{L}{2} - \delta$ ($\delta = 1.5$), its step-profile Fourier transform squared $\frac{4}{P^2}|e^{iP\delta} - \cos(PL/2)|^2$ oscillates with period $\Delta L = 4\pi/P$, producing a first constructive-interference crest at $PL = 2\pi$ ($L = 2\pi/0.45 \approx 14.0 \implies N \approx 16$: `0.3906`, `47.1%–76.4%` of $\mathcal{F}_q^\eta$) followed by decline at $N=18, 20$. (In Module 4d at $N=14, z=0.55$, $\mathcal{F}_{\text{coh}}$ similarly contributes `59.6%`, `56.6%`, `33.8%`, `17.6%` across $m/m_S \in \{0.0, 0.177, 0.50, 0.806\}$.)
   - **Extensive $Z(P) = \mathcal{O}(L)$ single-bin $1/L$ dilution:** Because $\mathcal{N}_{\text{LSZ}}(+P) = Z(P)^{-1}\mathcal{A}^\dagger\mathcal{A}$ divides by $Z(P) \propto L$ (`15.527 -> 29.763`), it measures a single discrete momentum bin $\Delta P = 2\pi/L$ rather than the $L$-independent momentum density $\frac{L}{2\pi}\mathcal{N}_{\text{LSZ}}(+P)$. While the connected fluctuation variance $\mathrm{Var}_{\text{conn}}$ is nearly $N$-independent (`2.8646 -> 3.1756` at $P=0.45$, and `5.9565–6.2781` at $P=0.90$), $\mathcal{F}_{\text{inc}}$ decays monotonically as $\mathcal{O}(1/L)$ (`0.1845 -> 0.1067` at $P=0.45$; at off-resonance $P=0.90$, where $\mathcal{F}_{\text{coh}}/\mathcal{F} = 10.5\%\text{--}15.3\%$, $\mathcal{F}_q^\eta$ falls monotonically `0.2592 -> 0.1475` across $N=10..16$).

---

## Response to Revision Round 2, Request 2
> *Please carry your corrections through to the rest of the submission: the issue's comparison with Grieninger and Zahed still says N_LSZ "eliminates all three failures" with 587x to 11,734x vacuum suppression, and PC-000167/README.md is still the earlier write-up with the vacuum-annihilating, 3+1D O(V_3)-removal, unit-occupancy and old suppression-factor claims, so please update both to match SOLUTION.md or replace the README with it.*

### Full stale-claim audit & anti-truncation verification
1. **Zero stale claims in `SOLUTION.md` and `verify.py`:** Audited every line of `SOLUTION.md` and `verify.py` to confirm zero remaining occurrences of:
   - `"eliminates all three failures"`
   - old unnormalized-vs.-normalized suppression factors (`587x`, `1,371x`, `11,734x`, `5,300x`) and old biased directionality (`53x–99x`)
   - `"vacuum-annihilating"` or 3+1D $\mathcal{O}(V_3)$-removal claims
   - biased $\mathcal{A}^\dagger|0\rangle/\sqrt{Z}$ `"unit-occupancy"` evidence
   - `"quantified finite-volume uncertainty bands"`
   - stale Grieninger–Zahed journal page `Phys. Rev. D 110, 114006` (corrected everywhere to `Phys. Rev. D 110, 116009 (2024)`).
2. **Prevented GitHub issue truncation across all published sections:** In the live issue `#11516`, `### Which open part does this address?` (cut at 1,500 chars), `### Earlier submissions this builds on` (cut at ~2,500 chars, and never updated from Revision 0), and `### Result` (cut at 3,500 chars) were truncated mid-sentence. In revised `SOLUTION.md`, all three sections are tightened strictly below the issue publisher limits:
   - `## Result`: `3,177` chars ($\le 3,200$)
   - `## Which open part`: `1,295` chars ($\le 1,350$)
   - `## Comparison with known results`: `2,239` chars ($\le 2,300$, `2,263` chars including `"Earlier issues: #8867.\n\n"`).

---

## GitHub Issue & README.md Synchronization

### Action required in the pinned materials repository (`PC-000167/README.md`)
**Replace `PC-000167/README.md` verbatim with `submission/SOLUTION.md`** (e.g., `cp PC-000167/submission/SOLUTION.md PC-000167/README.md`) before pinning the revision commit. This eliminates the stale Revision 0 `README.md` containing the withdrawn "vacuum-annihilating", 3+1D $\mathcal{O}(V_3)$-removal, biased unit-occupancy, `587x–11,734x`, and "eliminates all three failures" claims.

### Ready-to-paste revised GitHub Issue `#11516` fields

#### Issue Title
`[PC-167] Solution: Audit of 1+1D fragmentation formulations and single-pole-cancelling LSZ operator benchmarks in Kogut-Susskind QED2`

#### `### Claim`
```markdown
partial result
```

#### `### Which open part does this address?` (`1,295` chars)
```markdown
PC-167 asks whether nonperturbative light-hadron FFs $D_i^h(z,\mu)$ can be calculated from physical 4D QCD with controlled uncertainties. Per `arXiv:2610.28207` (Sec. 1), `arXiv:2209.14872` (Sec. IV), and the NSAC 2023 Long Range Plan (Ch. 3, p. 25), Euclidean lattice QCD cannot directly evaluate the Collins–Soper correlator because $\mathcal{H} = \sum_X |h, X_{\text{out}}\rangle\langle h, X_{\text{out}}| \neq \mathbb{I}$ breaks the local OPE. Real-time Hamiltonian and quantum-simulation algorithms—tested first in confining 1+1D gauge theories—form a primary nonperturbative route.

This work resolves two diagnostic bottlenecks and maps the continuum/volume obstructions along that route:
1. **Failure-mode proofs in 1+1D proposals:** Proving why `2310.17640v1` Eq. (36) and `2406.01891v2` Eq. (26) have non-cancelling double poles, why `2406.01891v2` $|j_5^0(P)|^2$ fails positivity and directionality, and why `2406.05683v1` Eq. (6) enforces $p_h + p_X = 0$ instead of $p_h = 0$.
2. **Benchmarking and volume/UV limits of $\mathcal{N}_{\text{LSZ}}(+P)$:** Quantifying independent-state 1-meson gains alongside surviving $\mathcal{O}(V)$/UV VEV, diagnosing $N=10..20$ volume non-convergence of the $Q=+1$ wavepacket profile, and specifying the UV/Haag–Ruelle smearing required in 4D QCD.
```

#### `### Earlier submissions this builds on` (`2,263` chars)
```markdown
Earlier issues: #8867.

- **Prior submission `#8867`:** The rejected submission `#8867` (`not-accepted`, 2026-12-26) audited a C++17 quadrature script for a parametric Beta ansatz and ran LO DGLAP evolution. Our work is 100% disjoint from `#8867` and executes the maintainer's recommendation of testing Hamiltonian/quantum-simulation fragmentation algorithms in confining 1+1D gauge theories.
- **Grieninger & Zahed (`arXiv:2406.01891v2`, Phys. Rev. D 110, 116009):** They introduced the Kogut–Susskind lattice qFF $|j_5^0(P)|^2$ in $\mathrm{QED}_2$, conjectured below Eq. (27) that Eq. (26)'s pole cancels for exact Bergknoff wavefunctions, and compared against `DPRIMITIVEXX`. We prove unconditionally that (i) Eq. (26) has a non-cancelling double pole for all $m \in (0, m_S)$, (ii) Eq. (25) (`DPRIMITIVEXX`) has identically zero support on $z \in (0,1)$, and (iii) $|j_5^0(P)|^2$ has an $\mathcal{O}(N)$ 1-meson VEV (negative connected signals at $Z=0$ and $m/m_S=0.806$) and collapses to $1:1$ mirror blindness as $a\to 0$. Our single-pole-cancelling operator $\mathcal{N}_{\text{LSZ}}(+P)$ lowers dimensionless VEV/signal on independent 1-meson states ($N=10, a=1.0$) by `109.3x–2,096.3x` (OBC E-field) / `140.7x–1,383.7x` (PBC eigenstates) with `46.3x–95.7x` directionality, while we also prove that multi-particle states leave an $\mathcal{O}(V)$/UV continuum VEV and that the $Q=+1$ ($L_0=-1/2$) wavepacket profile is not converged in volume across $N=10\text{--}20$.
- **Jia, Mo & Xiong (`arXiv:2310.17640v1`):** Theorem 1 proves analytically ($\phi_0 > 0 \implies I_0(z_*) > z_*^2 f_0 > 0$) that Eq. (36) never cancels its pole for any $m \in (0, \sqrt{2\lambda})$.
- **Li, Xing & Zhang (`arXiv:2406.05683v1`):** Theorem 3 proves Eq. (6) constrains $p_h + p_X = 0$ rather than $p_h = 0$ and supplies the repaired single-hadron operator $\mathcal{H}_{\text{corr}}(p_h)$.
- **Light-front & dispersive methods (`arXiv:2510.18869v2`, `arXiv:2608.30375v1`, `arXiv:2603.21779v1`):** Light-front register simulations (29 qubits for $c\to J/\psi$) omit $p^+=0$ zero modes; our equal-time $\mathrm{QED}_2$ and 4D Källén–Lehmann analysis retains the confining vacuum and pinpoints UV smearing, Haag–Ruelle filtering, and quench-free state preparation for 4D QCD.
```

#### `### Result` (`3,177` chars)
```markdown
We establish four analytical and exact-diagonalization results auditing 2023–2026 fragmentation formulations in confining 1+1D gauge theories (`arXiv:2406.01891v2`, `arXiv:2310.17640v1`, `arXiv:2406.05683v1`), benchmarking a single-meson pole-cancelling operator $\mathcal{N}_{\text{LSZ}}(+P)$ in Kogut–Susskind $\mathrm{QED}_2$ (OBC/PBC), and proving its volume, continuum, and 3+1D QCD limits:

1. **Theorem 1 (Light-quark double pole & zero-support audit).** For all $0 < m < m_S$ in $\mathrm{QED}_2$ (`2406.01891v2` Eq. (26), $\kappa_{\text{anom}}=1$) and $0 < m < \sqrt{2\lambda}$ in large-$N_c$ $\mathrm{QCD}_2$ (`2310.17640v1` Eq. (36), $\kappa_{\text{anom}}=0$), the denominator vanishes at a unique $z_* \in (0,1)$ without numerator cancellation. Writing $Q_\kappa(\phi)$ as an irreducible Dirichlet form with strictly positive jump kernel $(x-y)^{-2} - \kappa_{\text{anom}} > 0$ proves unique, even, strictly positive $\phi_0 > 0$ for all $\kappa_{\text{anom}} \in [0,1]$, yielding $I_0(z_*) > z_*^2 f_0 > 0$ in $\mathrm{QCD}_2$. In $\mathrm{QED}_2$, Jensen ($z_* \ge 2/3$) and a Lax–Milgram/Stampacchia dual bound with log cutoff ($z_* < 2/3$) prove $I_0(z_*) - f_0 > 0$ for all $m/m_S \in (0,1)$, refuting the conjecture below Eq. (27). Also, Eq. (25) (`DPRIMITIVEXX`) gives $d_q^\eta(z) \equiv 0$ on $(0,1)$ ($\le 4.97 \times 10^{-33}$).
2. **Theorem 2 (`2406.01891v2` lattice qFF breakdown).** $|j_5^0(P)|^2$ introduces an $\mathcal{O}(L)$ 1-meson VEV ($R^2 \ge 0.999999$; connected Eq. (43) in `[-3.468, -0.752]`; Eq. (42) VEV `62.2%–119.7%`), mirror blindness (`3.57x -> 1.19x` at $L=8.0$), pair oscillations, and $Q=+1$ OBC flux asymmetry (slope `0.4815` vs. `0.5000`).
3. **Theorem 3 (`2406.05683v1` SIHO projector fix).** Eq. (6)'s global projector $\tilde{P}_{\text{tot}}(0)$ enforces $p_h^z + p_X^z = 0$ instead of $p_h^z = 0$, killing collinear targets ($\le 3.0\times 10^{-31}$) while retaining spurious states (`1.00000`). Single-hadron $\mathcal{H}_{\text{corr}}(p_h)$ restores overlap $1-1/M$ and background $1/[M(M-1)]$.
4. **Theorem 4 ($\mathcal{N}_{\text{LSZ}}(+P)$ benchmarks, $\mathcal{O}(V)$/UV limits, and volume non-convergence).** $\mathcal{A}(P) = E_{\text{eff}}\mathcal{O}_5(P) - [\mathbb{H},\mathcal{O}_5(P)]$ cancels only $\Delta E_n = E_{\text{eff}}$ ($\le 4.5\times 10^{-14}$, PBC); multi-particle states at $-P$ keep $\langle 0|\mathcal{A}^\dagger\mathcal{A}|0\rangle = \mathcal{O}(V)$ (`0.1110 -> 0.1889`, OBC $N=6..16$) and raise normalized VEV as $a \to 0$ (`0.00449 -> 0.02051`, $L=8.0$). On independent 1-meson states ($N=10, a=1.0$), $\mathcal{N}_{\text{LSZ}}(+P)$ cuts VEV/signal by `109.3x–2,096.3x` (OBC E-field) and `140.7x–1,383.7x` (PBC eigenstates) with occupancy `0.988–1.009` and `46.3x–95.7x` directionality. On $Q=+1$ wavepackets ($L_0=-1/2, P=0.45$), the profile is **not converged in volume** ($N=10..20, z=0.65, t=3.5$: `0.349, 0.420, 0.488, 0.517, 0.488, 0.411`; $N=20, t=2.5,3.5,4.5$: `0.370, 0.411, 0.413`), due to an extensive $\theta=0\to\pi$ bulk quench (`47%–76%`) and $1/L$ bin dilution. In 3+1D QCD, pointlike $A_a^0$ leaves $\mathcal{O}(V_3\Lambda^3)$ VEV, requiring UV smearing and Haag–Ruelle filtering.
```

#### `### Sources used`
Replace item 5 in the issue's `### Sources used` so the published reference and equation list read `Phys. Rev. D **110**, 116009 (2024), [arXiv:2406.01891v2](https://arxiv.org/abs/2406.01891), Eqs. (11)–(17), (24)–(27), (38)–(44), (A1)` (matching `submission/SOLUTION.md`).
