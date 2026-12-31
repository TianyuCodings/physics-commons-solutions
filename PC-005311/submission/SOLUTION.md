# Pair Partial-Wave Convergence of Momentum-Dependent Chiral Three-Neutron Forces in Relativistic RFT Integral Equations and Finite-Volume Quantization Conditions, with Independent Confirmation of #11266, #8586, and #8481 (PC-005311)

## Result

We extend the momentum-dependent chiral three-neutron ($3n$, isospin $I = 3/2$) three-nucleon force (3NF) implementation in **both** the coupled-channel relativistic field theory (RFT) three-body integral equations (`arXiv:2303.10219` Sec. 4.2) and the irrep-projected finite-volume three-neutron quantization condition (QC3, `arXiv:2512.24508v2`) from the canonical $\ell \le 1$ basis to higher pair partial waves ($\ell_{\max} = 1\text{–}8$ in free-shell and operator audits; $\ell_{\max} = 1\text{–}6$ in Born and finite-volume audits; $\ell_{\max} = 1\text{–}5$ in full non-separable scattering and nonlinear QC3), replacing the invalid $\ell \le 1$ projection and withdrawing all claims that the previous $\ell \le 1$ results were untruncated. We keep the two-neutron subsystem $\mathcal{M}_2 / \mathcal{K}_{2,L}$ in the canonical `2512.24508v2` $\ell_2 \le 1$ baseline ($^1S_0, ^3P_{0,1,2}$) while extending $\mathcal{K}_{\mathrm{df},3}$, the dimer-axis Wigner rotations, the loop matrices $\tilde\rho, F$, and antisymmetrization $\mathcal{A}$ to arbitrary pair $\ell \le \ell_{\max}$ (the mixed-cutoff option noted in `2303.10219` Sec. 4.1). All accepted Round-1 results—tree-level irreducible 3NF matching of N$^4$LO contacts ($E_1\dots E_{13}$) and N$^3$LO RG-enhanced forces ($D_2, F_2$), and independent confirmation of `#11266`, `#8586`, and `#8481`—are preserved.

### Part A — Pair Partial-Wave Convergence, Asymptotic Barrier Discovery, and Revised Results

1. **Reproduction of the Free-Shell Benchmark & Quantitative Audit of $\ell \le 1$ Truncation**:
   - **Exact free-shell static $c_1+c_3$ benchmark** on the 24-state shell $\{0, \pm(2\pi/L)\hat{\bm e}_a\}$ at $M_\pi L = 3$ ($M_\pi = 1$ units with the overall $g_A^2/(8 f_\pi^4)$ prefactor stripped, $c_1 = -0.81$, $c_3 = -3.20$): Averaging the pair $\ell \le 1$ projection over the $3\times 3 = 9$ spectator-choice pairs moves the exact untruncated matrix-element eigenvalues from `G2u1 = -10.007` (`-10.0`) to `-14.345` (`-14.4`), from `Hu2 = -10.026` (`-10.0`) to `-5.645` (`-5.6`), and from `Hg1 = +6.958` (`+7.0`) to `+1.579` (`+1.6`), reproducing the reviewer's exact check with a **77.3%** maximum relative eigenvalue error. Extending the pair partial-wave cutoff $\ell_{\max} = 1 \to 8$ converges monotonically to the exact untruncated shell spectrum (`77.3% -> 43.4% -> 25.9% -> 15.6% -> 10.3% -> 4.16% -> 1.87% -> 0.86%`; relativistic $M_\pi/M_N = 0.15$ kinematics agree with the nonrelativistic benchmark to `7.41e-3` at $\ell=1$ and `2.86e-4` at $\ell=8$).
   - **Exact $S^2 \times S^2$ Parseval $L^2$ truncation audit**: On the continuum equilateral shell at $E^* = 3.08\,M_N$ ($p_{\rm eq}/M_\pi = 1.55$) and $E^* = 3.14\,M_N$ ($p_{\rm eq}/M_\pi = 2.06$), truncating to $\ell \le 1$ omits **`47.06% / 53.15%`** of the $L^2$ norm of full $c_1$, **`38.21% / 41.41%`** of $c_3$, and **`34.12% / 38.73%`** of $c_1+c_3$, compared with only **`4.21% / 5.35%`** for $D_2$ and **`4.58% / 5.43%`** for $F_2$ (whose branch cut lies at $2M_\pi$). By $\ell_{\max} = 6$, the omitted $L^2$ norm drops to `1.99% / 4.32%` ($c_1$), `1.42% / 2.55%` ($c_3$), `1.03% / 2.10%` ($c_1+c_3$), and `0.00%–0.01%` ($D_2, F_2$).
   - **Pointwise Wigner rotation, boosted non-equilateral audit & exact $\ell_{\max} = \infty$ Born check**: Applying the exact pair-CM-to-lab Wigner rotation $\mathcal{D}_L^{(p,a')} \mathcal{K}^{\sf lab} \mathcal{D}_R^{(k,a)}$ pointwise at every $S^2$ quadrature node eliminates the internal $\ell'' \le 1$ truncation in `IQ_block_32`, matches Table 7 $(I^Q, I^{Q\dagger})$ of `2512.24508v2` on $\ell \le 1$ to `7.56e-12` (both above threshold and at genuinely active subthreshold kinematics $q_k^{*2} < 0, H > 0.5$), preserves Hermiticity to `6.26e-16`, passes an independent boosted non-equilateral ($\bm P \neq \bm 0, \bm p \neq \bm k$) $\ell_{\max} = 8$ plane-wave reconstruction check (`forb = 3.30e-16`, `c1_err = 7.24e-3`, `F2_err = 1.02e-6`), and drives the relative Frobenius error of the equilateral antisymmetrized Born amplitude $\mathcal{A}[\frac{1}{9}\mathcal{K}_{\mathrm{df},3}^{(\ell \le \ell_{\max})}]^{J^P}$ against an independent $\ell_{\max} = \infty$ $SO(3)$ character integral at $E^* = 3.08\,M_N$ from `15.34%` ($1/2^-$ $c_1$), `37.02%–40.06%` ($3/2^-$ $c_1, c_3, c_1+c_3$), and `30.02%–46.95%` ($3/2^+$ $c_1, D_2, F_2$) at $\ell_{\max} = 1$ down to **`0.00%–0.16%`** at $\ell_{\max} = 6$ across all $J^P = \frac12^\pm, \frac32^\pm$.

2. **Converged Pair-$\ell_{\max} = 5$ Infinite-Volume Relativistic RFT Integral Equations ($\mathcal{M}_2$ in $\ell_2 \le 1$; $\mathcal{K}_{\mathrm{df},3}$ Converged Across All Operators)**:
   Using a smooth mixed-scaling basis ($Q$-form $s_\ell = (q_k^*)^\ell$ on $\ell \le 1$; non-$Q$ scaling $s_\ell = 1$ on even $\ell \ge 2$ everywhere and $s_\ell = i^\ell$ below threshold on odd $\ell \ge 3$ only, avoiding any $|q_k^{*2}|$ threshold kink in Chebyshev interpolation) and an exact Chebyshev-space Woodbury reduction of the coupled-channel $\mathcal{T}$-equation (identical to the full fine-grid solve to machine precision $\sim 10^{-15}$), we compute both the unsymmetrized `[0,0]` component and the **physical antisymmetrized** equilateral 3NF amplitude shift $\|\mathcal{A}[\mathcal{M}_{\mathrm{df},3}^{(u,u)}]\| / \|\mathcal{A}[\mathcal{D}_\infty^{(u,u)}]\|$ across $J^P = \frac12^\pm, \frac32^\pm$ and $E^* \in [3.005, 3.140]\,M_N$ (keeping $\mathcal{M}_2$ strictly in the canonical $\ell_2 \le 1$ baseline while extending $\mathcal{K}_{\mathrm{df},3}, \tilde\rho, \mathcal{A}$ to $\ell \le 5$):
   - **Why antisymmetrization matters for pair $\ell \ge 2$**: For the unsymmetrized `[0,0]` entry alone, $\mathcal{M}_2$ lives in $\ell_2 \le 1$, so pair $\ell \ge 2$ enters only through two-loop $\mathcal{K}_{\mathrm{df}}\frac{1}{3}\tilde\rho\mathcal{K}_{\mathrm{df}}$ rescattering and shifts `[0,0]` by $\le 0.04\%$. In the **physical antisymmetrized** amplitude $\mathcal{M}_3^{J^P} = \mathcal{A}[\mathcal{D}_\infty^{(u,u)} + \mathcal{M}_{\mathrm{df},3}^{(u,u)}]^{J^P}$, however, all pair $\ell \ge 2$ enter **at first order** via the $\frac{1}{3}$ tree term of $\mathcal{L}_\infty^{(u)}$, shifting $\ell_{\max} = 1 \to 5$ substantially while converging to `< 0.05%` absolute (`< 0.5%` relative) by $\ell_{\max} = 5$ for every operator ($c_1, c_3, c_1+c_3, D_2, F_2$):
     - **$J^P = \frac12^-$** at $E^* = 3.08 / 3.11 / 3.14\,M_N$: full $c_1$ shifts from `2.23% -> 1.92%` (`-14%`) at $3.08$ and `12.22% -> 10.42%` (`-15%`) at $3.14$, giving converged `1.92% / 4.80% / 10.42%` (vs truncated `83.89% / 259.49% / 481.08%`, a $44\times\text{–}54\times$ collapse); full $c_3$ = `10.82% / 34.39% / 90.42%`; full $c_1+c_3$ = **`12.81% / 39.34% / 100.67%`**; full $D_2$ = `2.02% / 7.47% / 22.58%`; full $F_2$ = **`22.15% / 94.02% / 286.08%`**.
     - **$J^P = \frac32^-$** at $E^* = 3.08 / 3.11 / 3.14\,M_N$: higher pair waves **increase** N$^2$LO shifts by **`+42%` to `+66%`** (`c1: 0.68% -> 1.09%`, `c3: 1.53% -> 2.54%`, `c1+c3: 1.60% -> 2.55%` at $3.08$; `2.65% -> 4.20%`, `8.63% -> 12.28%`, `9.86% -> 14.05%` at $3.14$), giving converged `c1+c3 = 2.55% / 7.91% / 14.05%`, `D2 = 0.70% / 3.31% / 7.76%`, and `F2 = 7.16% / 39.88% / 95.09%`.
     - **$J^P = \frac12^+$** (even parity, zero in quadratic truncation): In equilateral $1/2^+$, cyclic antisymmetrization annihilates the dominant $^1S_0\;(L=0)$ $2N$ ladder identically in the nonrelativistic limit via the three-spin-$\frac12$ Pauli/Jacobi identity (verified directly in Module 4e: $\|E_{^1S_0}(1/2^+)\| = 1.106\times 10^{-2}$ from $\mathcal{O}(v^2)$ Wigner rotations vs $8.518\times 10^{-1}$ in $1/2^-$), reducing $\|\mathcal{A}[\mathcal{D}_\infty]\|$ to the weaker $^3P_J\;(L=1)$ ladder (`1.29e6`) while $c_3$ couples unsuppressed to $^3P_J\;(L=1)$ (certified to `0.02%` against exact $\ell_{\max} = \infty$ Born). This reveals a genuine physical N$^2$LO $c_1+c_3$ shift of **`24.49% / 28.34% / 32.88%`** at $3.08 / 3.11 / 3.14\,M_N$ (dominated by $c_3$: `25.82% / 29.64% / 34.15%`, vs `0.13% / 1.65%` in unsymmetrized `[0,0]`), while $D_2$ (`0.01%–0.03%`) and $F_2$ (`0.12%–0.82%`) remain tiny because their equilateral $1/2^+$ Born term vanishes identically.
     - **$J^P = \frac32^+$** at $E^* = 3.08 / 3.11 / 3.14\,M_N$: higher pair waves raise $c_1$ by `+28%/+37%` (`1.02% -> 1.31%`, `2.24% -> 3.07%`) and **$F_2$ by `+67%/+81%`** (`0.67% -> 1.12%`, `4.11% -> 7.43%`), giving converged `c1+c3 = 2.73% / 6.51% / 9.56%` and `F2 = 1.12% / 3.90% / 7.43%`.
   - **Subthreshold-loop discovery & systematics confirmed at $\ell_{\max} = 5$**: At $E^* = 3.0001\,M_N$ ($T = 94\text{ keV}$), the RFT subthreshold loop ($\sigma_k \in (\sigma_{\rm lhc}, 4M_N^2)$) still drives the truncated-vs-full $c_1$ error to **`25.09%`** (`[0,0]`) / **`19.96%`** ($\mathcal{A}[\mathcal{M}_{\mathrm{df}}]$), vs `1.52% / 1.59%` when the subthreshold loop is switched off (`D_2, F_2` floors remain `0.86%–2.95%`). At $E^* = 3.08\,M_N$ ($\ell_{\max} = 5$), static vs Lorentz-covariant pion propagators differ by `1.55e-4` to `2.39e-3` ($\le 0.24\%$) and varying $\epsilon_H: 0 \to 1$ shifts physical $\mathcal{A}[\mathcal{M}_{\mathrm{df}}]$ by `1.18%–3.50%`.

3. **Discovery of the Finite-Volume $Q$-Form QC3 Asymptotic Barrier ($\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$) — Withdrawal of $c_1, c_3$ FV Shifts at $M_\pi L = 3\text{–}4$ and Converged N$^3$LO $D_2, F_2$ Shifts**:
   Extending the finite-volume Lüscher zeta matrix $F^Q_{\ell'm',\ell m}$ (validated to `3.42e-8` $\alpha$-independence, `6.72e-13` $\ell \le 1$ match, `4.51e-18` $O_h$ orbit covariance) and the exact Sylvester effective Hamiltonian to $\ell_{\max} = 1\text{–}6$ reveals a sharp, fundamental structural dichotomy between single-pion exchange ($M = M_\pi$) and two-pion-cut forces ($M = 2 M_\pi$) inside standard $Q$-form RFT QC3:
   - **Exact Asymptotic Barrier**: In $Q$-form variables, Poisson summation on the nearest spatial periodic images $|\bm n L| = L$ gives $F^Q_{\ell,\ell} \sim (4\ell - 1)!! / (\sqrt{\ell}\,L^{2\ell+1}) \sim (4\ell/(eL))^{2\ell}$ (from the $J = 2\ell$ spherical Neumann function $y_{2\ell}(q_k^* L)$), whereas a non-local 3NF with nearest $t$-channel singularity at mass $M$ decays as $\mathcal{K}^Q_{\ell,\ell}(q_k^{*2}) \sim [M_{\rm eff}(q_k^{*2})]^{-2\ell}$ via Legendre $Q_\ell(1 + M^2/(2q_k^{*2}))$, where $M_{\rm eff}(q_k^{*2}) = \frac{1}{2}(M + \sqrt{M^2 + 4 q_k^{*2}})$ equals $M$ at threshold ($q_k^{*2}=0$) and shrinks to $M/2$ at the left-hand cut ($q_k^{*2}=-M^2/4$). Their dimensionless loop product scales as
     $$\rho\big(\mathcal{K}^Q_{\ell,\ell} F^Q_{\ell,\ell} / (3L^3)\big) \sim \left(\frac{4\ell}{e\,M_{\rm eff}(q_k^{*2})\,L}\right)^{2\ell},$$
     an **asymptotic series** turning over at $\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$ with minimal-term ambiguity $\sim e^{-2\ell_*} = e^{-\frac{1}{2} M_{\rm eff} L}$ (reflecting the half-box Wigner–Seitz distance $L/2$ and crossing unity near $\ell_{\rm div} \sim \frac{e}{4} M_{\rm eff} L$; quantitatively certified across $\ell = 4\text{–}8$ in Module 5a).
   - **Single-pion exchange $c_1, c_3, c_1+c_3$ ($M = M_\pi$) — WITHDRAWN at $M_\pi L = 3, 4$; plateau opens at $M_\pi L = 6$**:
     - At **$M_\pi L = 3$** ($L = 20\,M_N^{-1}$): In `G_1(001)`, the active spectator $\bm n_k = (0,0,1)$ is **subthreshold** ($q_k^{*2} = -0.00518$), depressing $M_{\rm eff} = 0.64\,M_\pi \implies \min M_{\rm eff} L = 1.92$ and driving $\rho(\mathcal{K}_{\mathrm{ir}} F_{\mathrm{ir}} / (3L^3))$ to `1.14e+6` at $\ell=6$ (`8.41e+10` at $\ell=8$). In rest-frame irreps ($\min M_{\rm eff} L = 4.55\text{–}4.75$), $\rho$ explodes by $\ell_{\max} = 5\text{–}6$ across every irrep: `G_1g(000)` (`3.35e-2 -> 3.14 -> 29.5`), `G_1u(000)` (`3.66e-1 -> 2.03 -> 22.4`; `3.56e+4` at $\ell=8$), `G_2u(000)` (`1.19e-1 -> 2.08 -> 18.9`), and first-order shifts oscillate wildly without converging. Even before divergence sets in, `G_1(001)` $c_1$ **flips back** from `-0.0247 MeV` ($\ell=1$) to `+0.0190 / +0.0117 / +0.0148 MeV` ($\ell = 2, 3, 4$)—proving that the Round-1 `G_1(001)` sign-flip claim was an $\ell \le 1$ truncation artifact—and `G_2u(000)` $c_1+c_3$ flips sign from `+0.3284 MeV` ($\ell=1$) to `-0.3878 / -0.2688 MeV` ($\ell = 3\text{–}5$).
     - At **$M_\pi L = 4$** ($L = 26.67\,M_N^{-1}$): $\min M_{\rm eff} L = 4.99$ in `G_1u(000)` (barely larger than at $M_\pi L = 3$ because $E_0 - 3M_N \propto L^{-2}$ lowers $q_k^{*2}$), so $\rho(c_1+c_3)$ still diverges at $\ell = 5\text{–}6$ (`3.32e-2 -> 4.88e-1 -> 5.80`) with `dE1` swinging `+0.0751 -> -0.0127 -> +0.2425 MeV`.
     - At **$M_\pi L = 6$** ($L = 40\,M_N^{-1}$): $\min M_{\rm eff} L = 7.15$ opens a clean converged plateau through $\ell_{\max} = 6$, where $\rho(c_1+c_3)$ stays completely flat (`2.24e-2 -> 2.21e-2`) and `dE1(c1+c3)` converges cleanly (`+0.0001 -> +0.0044 -> +0.0041 -> +0.0041 -> +0.0043 -> +0.0044 MeV`), before the asymptotic series eventually turns over at $\ell = 7\text{–}8$ (`rho = 1.77e-2 -> 5.44e-1 -> 6.53` on the $\bm n_k = (001)$ block).
     - **Explicit withdrawal & truncation-free reference**: We therefore **withdraw all Round-1 $\ell \le 1$ FV QC3 energy shifts and $3\sigma$ lattice precision targets for $c_1, c_3, c_1+c_3$ at $M_\pi L = 3, 4$** (and the `G_1(001)` $c_1$ sign-flip claim): standard $Q$-form RFT QC3 cannot produce a partial-wave-converged single-pion-exchange 3NF shift at $M_\pi L = 3\text{–}4$ without either $M_\pi L \ge 6$ or an explicit $t$-channel pion / left-hand-cut FV extension. As a clean **untruncated** order-of-magnitude reference at $M_\pi L = 3$, Module 5b computes the exact 24-state free-shell first-order MeV shifts (certified to `ratio = 1.002561` against the QC3 free-pole residue, where the `0.26%` excess is purely the $\mathcal{O}(v^2)$ moving-pair Wigner rotation): `G_1g: c1+c3 = +0.2675 MeV`, `H_g: +0.1901 MeV`, `G_1u: +1.9831, +0.3251 MeV`, `G_2u: -0.2734 MeV`, `H_u: +0.2737, -0.2739, -1.1482 MeV`.
   - **Two-pion-cut N$^3$LO $D_2, F_2$ ($M = 2 M_\pi \implies \min M_{\rm eff} L = 5.63\text{–}7.16$ already at $M_\pi L = 3$) — RIGOROUSLY CONVERGED**:
     Because the branch cut lies at $2 M_\pi$ (giving $\min M_{\rm eff} L = 5.63$ in `G_1(001)` and `7.01–7.16` in rest-frame irreps already at $M_\pi L = 3$, reinforced by branch-cut algebraic suppression), $\rho(\mathcal{K}_{F_2} F / (3L^3))$ remains flat through $\ell_{\max} = 6$, and **every nonlinear FV QC3 shift for $D_2$ and $F_2$ converges to $\le 0.0012\text{ MeV}$ by $\ell_{\max} = 4\text{–}5$** (every root independently certified via $\sigma_{\min}(I + F_{3,\mathrm{ir}} \mathcal{K}_{\mathrm{ir}}) \le 2.6\times 10^{-6}$). Main tables adopt positive $D_2, F_2 = +1/(5f_\pi^4)$; because `2411.00097` bounds $|D_2|, |F_2|$ only, Module 5c also computes the sign-flipped $F_2 = -1/(5f_\pi^4)$ nonlinear shifts:
     - At **$M_\pi L = 3$** ($\ell_{\max} = 1 \to 5$, exact pointwise Wigner, $+D_2, +F_2$): `H_g(000)` collapses **$2.5\times\text{–}2.6\times$** (`D2: -0.0185 -> -0.0075 MeV`, `F2: +0.3371 -> +0.1296 MeV`); `G_1g(000)` rises `+28% / +10%` (`D2: -0.0607 -> -0.0775 MeV`, `F2: +0.9911 -> +1.0903 MeV`; `-F2: -0.9514 MeV` at $\ell_{\max}=4$); `G_1u(000)` shifts `-7.7% / +7.3%` (`D2: -0.1173 -> -0.1083 MeV`, `F2: -1.6694 -> -1.7911 MeV`; `-F2: +1.2195 MeV`); `H_u2(000)` shifts to `D2: -0.0534 MeV`, `F2: -0.6369 MeV` (`-F2: +0.9574 MeV`); `H_u1(000)` to `D2: -0.0145 MeV`, `F2: -0.2887 MeV`; `G_1(001)` to `D2: -0.0464 MeV`, `F2: -0.3559 MeV` (`-F2: +0.2337 MeV`, still showing `0.1080 MeV` / `30%` $\epsilon_H: 0 \to 1$ cutoff distortion, vs `0.0000 MeV` for rest-frame `G_1g, G_1u`).
     - At **$M_\pi L = 4$** ($\ell_{\max} = 1 \to 4$): `G_1u(000)` converges to `D2 = -0.0080 MeV`, `F2 = -0.0865 MeV`; `G_1g(000)` to `D2 = -0.0020 MeV`, `F2 = +0.0175 MeV`; `G_1(001)` to `D2 = -0.0010 MeV`, `F2 = -0.0060 MeV`.
     - **Revised converged $3\sigma$ lattice precision targets at $M_\pi L = 3$**: For maximal N$^3$LO $F_2$ ($|F_2| = 1/(5f_\pi^4)$), $3\sigma$ detection requires $\delta E \le 0.597\,(+F_2)\;/\;0.406\,(-F_2)\text{ MeV}$ (`G_1u(000)`), $\le 0.363\;/\;0.317\text{ MeV}$ (`G_1g(000)`), $\le 0.212\;/\;0.319\text{ MeV}$ (`H_u2(000)`), and $\le 0.119\;/\;0.078\text{ MeV}$ (`G_1(001)`, with $30\%$ cutoff shift). All local contacts ($E_1\dots E_{13}$) and model-independent bare $(c_{1/2^-}, c_{3/2^-})$ slopes ($\sigma(c_{1/2^-}) = 17{,}109$, $\sigma(c_{3/2^-}) = 34{,}473$ per $\delta E = 0.5\text{ MeV}$, propagating linearly to `7.7% / 3.6%` at $3.08\,M_N$ and `32.2% / 32.1%` at $3.11\,M_N$) live **strictly in $\ell \le 1$** and are completely exact without higher pair waves.

4. **Preserved Irreducible Tree-Level 3NF Matching & Operator-Norm Audit (Module 1)** *(irreducible 3NF part $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ ONLY — not the full $\chi$EFT prediction for $(c_A, c_B)$)*:
   - N$^4$LO $\chi$EFT / N$^2$LO $\not\!\pi$EFT contacts (`1102.4799`, exact to $1.33\times 10^{-15}$): $\alpha_H = (E_7 + E_8) - (E_9 + E_{10}) + (E_{11} + E_{12} + E_{13})$, $\beta_H = 2(E_1 + E_2) - (E_7 + E_8) - 2(E_{11} + E_{12} + E_{13})$ in the potential basis (Eq. (20)), with $c_{A,B}^{(3\mathrm{NF})} = -8 M_N^5 M_\pi^2 (\alpha_H, \beta_H)$ (local contacts, zero pair-$\ell > 1$ leakage).
   - N$^3$LO RG-enhanced $D_2, F_2$ (`2411.00097` Eqs. (15), (23), Pauli $\mathcal{O}(p^0) = 0.0\times 10^0$, Eq. (28) $u^8$ match exact): $c_A = 0$, $|c_B^{(D_2)}| = 6{,}067.9$, $|c_B^{(F_2)}| = 27{,}912.5$ at $|D_2|, |F_2| = 1/(5f_\pi^4)$.
   - Static tree-level operator-norm audit ($M_\pi = 139.57\text{ MeV}$): quadratic $c_1$ errs by `18.60x / 29.30x / 41.61x` at $E^* = 3.08 / 3.11 / 3.14\,M_N$ (`< 10%` only for $E^* \le 3.0005\,M_N$); $\|V_{c_3}\|/\|V_{c_1}\| = 3.75 / 4.46 / 5.39$; $D_2, F_2$ stay `< 10%` up to $E^* \approx 3.009\text{–}3.010\,M_N$.
   - **Explicit scope restriction**: As emphasized in `2512.24508v2` Sec. 3.4 and quantified in `#8481`, total RFT $\mathcal{K}_{\mathrm{df},3}$ also receives **dominant iterated two-nucleon subtraction residuals** ($c_B^{(2N)} \sim 10^5\text{–}10^9$, 1-loop $c_A^{(2N)} \sim 10^6$ in `#8481`). All matching formulas and 3NF shifts herein isolate $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ only.

### Part B — Independent Confirmations of Prior/Concurrent Submissions

- **Independent confirmation of `#11266` (`[PC-5311]`, accepted)**: Independently confirms (i) the missing overall $1/L^3$ factor in `arXiv:2512.24508v2` Eq. (2.2) & Figs. 5–8 ($M_N L = 20, 40, 80$ $1/L^6$ perturbation-theory convergence `1.002580 -> 1.000675 -> 1.000171` vs `8000, 64000, 512000`; Fig. 5 reproduction `-3.7106, +0.7025`), and (ii) the antiunitary $\mathcal{P}\mathcal{T}$ proof of exact $F_1 = F_2$ degeneracy for $n_P^2 = 3$ ($C_{3v}^D$) and $n_P^2 = 5$ ($C_s^D$), verified to $\le 1.78\times 10^{-15}$.
- **Independent confirmation of `#8586` (`[PC-6686]`, accepted)**: Independently solves the relativistic $3n$ RFT integral equations with independent cusp-split continuum on-shell three-body unitarity validation (`2.22e-2` at $\epsilon = 5\times 10^{-4}$) and external nonrelativistic STM benchmark (`4.17e-5` vs `2109.11356`), confirming and proving analytically the exact global rank-1 structure (`|e2/e1| <= 3.60e-13`) and $(3c_A+c_B, c_B)$ combinations of quadratic $\mathcal{K}_{\mathrm{df},3}$.
- **Independent confirmation of `#8481` (`[PC-6687]`, accepted)**: Independently confirms $c_A^{(c_1)} = 4 g_A^2 c_1 M_N^5 / f_\pi^4 = -52{,}990.0$ ($c_1 = -0.81\text{ GeV}^{-1}, g_A = 1.276$) and the $p_{\rm eq}/M_\pi \approx 0.12\text{–}0.13$ operator breakdown scale of quadratic $c_1$.

## Claim

**`partial result`**

**Scope & Honesty Statement**: A complete solution to PC-005311 requires first-principles physical-pion-mass lattice QCD $3n$ finite-volume spectra or correlators with controlled continuum and volume extrapolations, which do not yet exist (`2512.24508v2` Sec. 1; `2601.04147v2` Sec. 3.5; no mock lattice data are generated here). Furthermore, (i) our EFT matching covers the **irreducible tree-level 3NF part $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ only**, omitting the dominant iterated two-nucleon subtraction residuals in $\mathcal{K}_{\mathrm{df},3}$ (`2512.24508v2` Sec. 3.4; `#8481`); (ii) our two-neutron subsystem $\mathcal{M}_2 / \mathcal{K}_{2,L}$ remains in the canonical `2512.24508v2` $\ell_2 \le 1$ baseline while $\mathcal{K}_{\mathrm{df},3}$ and the three-body kernels are converged in pair $\ell \le \ell_{\max}$; and (iii) in standard $Q$-form finite-volume QC3, we prove that single-pion-exchange 3NFs ($c_1, c_3$) hit an asymptotic divergence barrier $\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$ preventing convergence at $M_\pi L = 3\text{–}4$, so all previous $\ell \le 1$ FV QC3 shifts and precision targets for $c_1, c_3, c_1+c_3$ at $M_\pi L = 3\text{–}4$ are **withdrawn** (converged FV QC3 predictions are delivered for two-pion-cut $D_2, F_2$ at $M_\pi L = 3\text{–}4$, for the $M_\pi L = 6$ plateau of $c_1+c_3$ through $\ell_{\max} = 6$, and for exact $\ell \le 1$ local contacts / bare couplings, alongside converged $\ell_{\max} = 5$ infinite-volume amplitudes for all operators and exact untruncated free-shell MeV benchmarks at $M_\pi L = 3$).

## Which open part

This work directly addresses four open technical parts of PC-005311 left unresolved by `2512.24508v2`, `2601.04147v2`, and accepted submissions `#11266`, `#8586`, and `#8481`:

1. **Higher pair partial waves ($\ell_{\max} > 1$) for momentum-dependent chiral 3NFs in relativistic $3n$ RFT integral equations**: Removes the pair $\ell \le 1$ restriction of `2512.24508v2` and `#8586` inside $\mathcal{K}_{\mathrm{df},3}$ via exact pointwise Wigner rotations and a mixed-scaling basis up to $\ell_{\max} = 5\text{–}6$, converging the physical antisymmetrized scattering amplitudes $\mathcal{A}[\mathcal{M}_{\mathrm{df},3}^{(u,u)}]^{J^P}$ across $J^P = \frac12^\pm, \frac32^\pm$ for $c_1, c_3, c_1+c_3, D_2, F_2$ (validated to `0.00%–0.16%` against exact $\ell_{\max} = \infty$ Born).
2. **Diagnosis of the $Q$-form QC3 asymptotic barrier $\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$ for non-local pion-exchange 3NFs**: Generalizes $F^Q_{\ell'm',\ell m}$ and the Sylvester effective Hamiltonian to $\ell_{\max} = 6$ (with single-spectator checks to $\ell = 8$), proving quantitatively why standard $Q$-form QC3 diverges asymptotically for single-pion exchange ($M = M_\pi$) at $M_\pi L = 3\text{–}4$ while opening a clean converged plateau at $M_\pi L = 6$ ($\ell_{\max} \le 6$) and for two-pion-cut N$^3$LO $D_2, F_2$ ($M = 2 M_\pi$) already at $M_\pi L = 3$.
3. **Irreducible tree-level 3NF matching of N$^4$LO contacts ($E_1\dots E_{13}$) and N$^3$LO RG-enhanced forces ($D_2, F_2$)** (left open in `#8481`): Exact analytic matching to $\mathcal{K}_{A,B}$ plus operator-level, scattering-level, and converged FV QC3 quantification.
4. **Converged FV-to-IV sensitivity propagation and revised lattice precision benchmarks** (`2601.04147v2` Sec. 3.5): Delivers rigorously converged ($\ell_{\max} = 4\text{–}5$) nonlinear FV shifts and $3\sigma$ targets for $D_2, F_2$ across $O_h^D$ and $C_{4v}^D$, exact untruncated free-shell MeV benchmarks for $c_1, c_3, D_2, F_2$, and model-independent bare $(c_{1/2^-}, c_{3/2^-})$ FV-to-IV error propagation.

**What remains open**: (i) Physical-pion-mass lattice QCD $3n$ 6-point correlators and continuum/volume-extrapolated spectra; (ii) an explicit $t$-channel pion / left-hand-cut extension of the $3n$ finite-volume quantization condition capable of handling single-pion-exchange 3NFs ($c_1, c_3$) without asymptotic partial-wave divergence at $M_\pi L = 3\text{–}4$ (or simulations at $M_\pi L \ge 6$); (iii) extension of the two-neutron $\mathcal{K}_{2,L} / \mathcal{M}_2$ input beyond $\ell_2 \le 1$ ($^1D_2, ^3F_{2,3,4}$ with $^3P_2\text{--}^3F_2$ mixing) and physical $nn$ scattering parameters ($a_{nn} = -18.9\text{ fm}$ vs `2512.24508v2`'s $pp$-based $a_0 = -8.71\text{ fm}$); (iv) non-perturbative matching of the dominant iterated $2N$ subtraction residuals in $\mathcal{K}_{\mathrm{df},3}$; and (v) extension to the $I = 1/2$ triton/$^3$He sector.

## Derivation

### 1. Tree-Level Irreducible 3NF Matching & Static Operator-Norm Convergence Audit

For nonrelativistic 3N Hamiltonians $H_{3N} = \frac{1}{6}\sum V_{123}^{\rm sym} a^\dagger a^\dagger a^\dagger a a a$, tree-level matching to the relativistic $3n$ amplitude gives $\mathcal{M}_3^{\rm tree} = -(2 M_N)^3 \langle \mathrm{out}|H_{3N}|\mathrm{in}\rangle_F$, where $\langle \mathrm{out}|H_{3N}|\mathrm{in}\rangle_F = \sum_{\pi \in S_3} \mathrm{sgn}(\pi)\,V_{123}^{\rm sym}(\{\bm p'_i\}; \pi\{\bm p_i\})$. Matching the $\mathcal{O}(p^2)$ threshold term $\alpha_H \mathcal{K}_A + \beta_H \mathcal{K}_B$ to `2512.24508v2` Sec. 3.4, $M_N^2 \mathcal{K}_{\mathrm{df},3}^{\sf lab} = M_\pi^{-2}(c_A \mathcal{K}_A + c_B \mathcal{K}_B)$, yields the **irreducible tree-level 3NF** contribution $c_A^{(3\mathrm{NF})} = -8 M_N^5 M_\pi^2 \alpha_H$, $c_B^{(3\mathrm{NF})} = -8 M_N^5 M_\pi^2 \beta_H$. Total $\mathcal{K}_{\mathrm{df},3} = \mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})} + \mathcal{K}_{\mathrm{df},3}^{(2N\text{-iter})}$ is dominated by iterated $2N$ subtraction residuals (`2512.24508v2` Sec. 3.4; `#8481`), so the formulas below isolate $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$ only:

1. **N$^4$LO $\chi$EFT / N$^2$LO $\not\!\pi$EFT Contacts (`1102.4799`)**: Setting $\bm\tau_i\cdot\bm\tau_j = +1$ in the 13 two-derivative contact operators $V_1,\dots,V_{13}$ of Girlanda, Kievsky & Viviani (`1102.4799` Eq. (20)) and antisymmetrizing over $S_3$ gives (exact to $1.33\times 10^{-15}$):
   $$\alpha_H = (E_7 + E_8) - (E_9 + E_{10}) + (E_{11} + E_{12} + E_{13}), \qquad \beta_H = 2(E_1 + E_2) - (E_7 + E_8) - 2(E_{11} + E_{12} + E_{13}),$$
   and via `1102.4799` Eq. (19), $\alpha_H = (E'_4+E'_5+E'_6)-(E'_7+E'_8)-E'_{11}$, $\beta_H = (E'_1+E'_2+E'_3)+2(E'_7+E'_8)+3(E'_9+E'_{10})$ in the Lagrangian basis (`1102.4799` Eq. (18)). Because these are local quadratic operators, they vanish identically for pair $\ell \ge 2$ and suffer **neither momentum-expansion nor pair-partial-wave truncation error**.
2. **Momentum-Dependent N$^2$LO Two-Pion-Exchange 3NF (`nucl-th/0208023` Sec. II)**: In pure $3n$, $c_4 \equiv 0$, leaving ($\bm q_i = \bm p'_i - \bm p_i$):
   $$V_{2\mathrm{PE}}^{3n} = \frac{g_A^2}{8 f_\pi^4} \sum_{i\neq j\neq k} \frac{(\bm\sigma_i\cdot\bm q_i)(\bm\sigma_j\cdot\bm q_j)}{(\bm q_i^2 + M_\pi^2)(\bm q_j^2 + M_\pi^2)} \left[-4 c_1 M_\pi^2 + 2 c_3\,(\bm q_i\cdot\bm q_j)\right],$$
   whose quadratic threshold limit drops $c_3$ ($\mathcal{O}(p^4)$) and yields $c_A^{(c_1)} = 4 g_A^2 c_1 M_N^5 / f_\pi^4 = -52{,}990.0$, $c_B^{(c_1)} = 0$ at $c_1 = -0.81\text{ GeV}^{-1}, g_A = 1.276, f_\pi = 92.4\text{ MeV}$ (confirming `#8481`). We also test covariant denominators $(\bm q_i^2 - q_{i,0}^2 + M_\pi^2)$ in Module 4.
3. **Momentum-Dependent N$^3$LO RG-Enhanced 3NFs (`2411.00097` Eqs. (15), (23))**: With $P_{S=0}(i,j) = \frac{1}{4}(1 - \bm\sigma_i\cdot\bm\sigma_j)$ and $b_k \equiv \bm q_k^2 / (4 M_\pi^2)$:
   $$V_{D_2}^{3n} = \frac{9 g_A^2 M_\pi^3 D_2}{128\pi f_\pi^4} \sum_{i\neq j\neq k} P_{S=0}(i,j)\,\mathcal{I}(b_k), \qquad V_{F_2}^{3n} = \frac{15 g_A^2 M_\pi^3 F_2}{128\pi f_\pi^4} \sum_{i\neq j\neq k} P_{S=0}(i,j)\,\mathcal{J}(b_k),$$
   with $\mathcal{I}(b) = \frac{2}{3}[1 + (\frac{1}{2\sqrt{b}} + \sqrt{b})\arctan\sqrt{b}] = 1 + \frac{5}{9}b + \mathcal{O}(b^2)$ and $\mathcal{J}(b) = \frac{3}{5}[(1 + 2b)\mathcal{I}(b) + \frac{2}{3}] = 1 + \frac{23}{15}b + \mathcal{O}(b^2)$. The $\mathcal{O}(p^0)$ term vanishes identically by Pauli exclusion (`0.0e+00`); the $\mathcal{O}(p^2)$ term gives purely $\mathcal{K}_B$ ($c_A = 0$): $c_B^{(D_2)} = \frac{5 g_A^2 M_N^5 M_\pi^3}{32\pi f_\pi^4} D_2$, $c_B^{(F_2)} = \frac{23 g_A^2 M_N^5 M_\pi^3}{32\pi f_\pi^4} F_2$, verified against the small-$u$ limit $-1/(1536\pi^5)u^8$ of `2411.00097` Eq. (28). Because $\mathcal{I}(b) \sim \frac{\pi}{3}\sqrt{b}$ and $\mathcal{J}(b) \sim \frac{2\pi}{5}b^{3/2}$, quadratic truncation overestimates $D_2$ and underestimates $F_2$.

### 2. Higher Pair Partial Waves ($\ell \le \ell_{\max}$), Exact Pointwise Wigner Rotations, and the Mixed-Scaling Basis

The previous Round-1 projection used the 32-component $\ell \le 1$ basis and `C_{20x32} I^Q(p)^\dagger K_{lab}^{Q,(32)} I^Q(k) C_{20x32}^\dagger`, which introduced **two** pair-wave truncations: (i) omitting all external pair waves $\ell \ge 2$, and (ii) truncating the intermediate sum $\ell'' \le 1$ inside the Wigner rotation matrix $I^Q$. At $p_{\rm eq}/M_\pi = 1.55\text{–}2.06$, single-pion propagators have $t$-channel poles at $\cos\theta_{a'a} = 1 + M_\pi^2/(2 q_p^* q_k^*)$ close to unity, so higher pair waves decay slowly (Legendre $Q_\ell(1 + M_\pi^2/(2q^2))$).

**Exact generalization to arbitrary $\ell_{\max}$**:
1. **Antisymmetric pair spin-orbital basis**: By Fermi-Dirac statistics for two neutrons ($I = 1$, symmetric in isospin), physical pair states obey $\ell + s = \text{even}$, giving $2(2\ell+1)$ states ($s = 0$) for even $\ell$ and $6(2\ell+1)$ states ($s = 1$) for odd $\ell$. The per-spectator dimension is $d(\ell_{\max}) = \sum_{\ell=0}^{\ell_{\max}} [2(1 + 2(\ell \bmod 2))](2\ell+1)$: $d(1) = 20$, $d(2) = 30$, $d(3) = 72$, $d(4) = 90$, $d(5) = 156$, $d(6) = 182$, constructed via the exact isometric map $C_{\mathrm{phys}} \in \mathbb{C}^{d(\ell_{\max}) \times 8(\ell_{\max}+1)^2}$ (forbidden $\ell+s = \text{odd}$ projections vanish to $< 10^{-12}$).
2. **Exact pointwise Wigner rotation before angular projection**: For spectator $\bm k$ and pair CM unit vector $\hat{\bm a}^* \in S^2$, let $\mathcal{D}_R^{(k,a)} = I_2 \otimes D^{(1/2)}(R_W(\bm\beta_k, \bm a^*)) \otimes D^{(1/2)}(R_W(\bm\beta_k, -\bm a^*)) \in SU(2)^{\otimes 3}$ be the exact three-neutron Wigner spin rotation mapping the dimer-axis spin basis $(m_{sk}, m_{sa}^*, m_{sb}^*)$ to the lab spin basis, with left-action partner $\mathcal{D}_L^{(p,a')} = \mathcal{D}_R^{(p,a')\dagger}$ above threshold. Applying $\mathcal{D}_L, \mathcal{D}_R$ **pointwise** inside the $S^2 \times S^2$ integral removes the internal $\ell'' \le 1$ Wigner truncation completely:
   $$\mathcal{K}_{\mathrm{dim}}(\bm p, \bm k)_{\ell' m', \ell m} = C_{\mathrm{phys}} \left[\iint \frac{d\Omega_{\hat{\bm a}'^*}}{4\pi}\frac{d\Omega_{\hat{\bm a}^*}}{4\pi}\, \frac{\sqrt{4\pi}Y_{\ell' m'}^*(\hat{\bm a}'^*)}{s_{\ell'}(q_p^*)}\, \mathcal{D}_L^{(p,a')} \mathcal{K}_{\mathrm{lab}}(\{\bm p'_i\}, \{\bm p_i\}) \mathcal{D}_R^{(k,a)}\, \frac{\sqrt{4\pi}Y_{\ell m}(\hat{\bm a}^*)}{s_\ell(q_k^*)}\right] C_{\mathrm{phys}}^\dagger,$$
   where below pair threshold ($\sigma_k < 4M_N^2$, $q_k^* = i\kappa_k$), we analytically continue $\bm a^* = i\kappa_k \hat{\bm a}^*$ linearly, keep the **unconjugated** bilinear $\bm q_i^2 = \sum_\mu (p'_{i,\mu} - p_{i,\mu})^2$ and real boost $\Lambda(\bm\beta_k)$, and analytically continue the spinor Wigner rotation directly from $a^* = i\kappa_k \implies d_k = i(P_k/\sqrt{\sigma_k})\kappa_k$, yielding closed-form matrices obeying $\mathcal{D}_L^{(k,a)}(\hat{\bm a}^*) = \mathcal{D}_R^{(k,a)}(-\hat{\bm a}^*)^\dagger$ below threshold (matching Table 7 $(I^Q, I^{Q\dagger})$ of `2512.24508v2` on $\ell \le 1$ to `7.56e-12` both above threshold and at genuinely active subthreshold kinematics $q_k^{*2} < 0, H > 0.5$!).
3. **Smooth mixed-scaling convention for infinite-volume integral equations**: Dividing by $(q_k^*)^\ell$ for $\ell = 4, 5$ generates catastrophic $0/0$ cancellation near pair threshold $q_k^* \to 0$ when multiplied by $(q_k^*)^{2\ell}$ in $\tilde\rho^Q$. Because the three-body integral equations are invariant under any non-singular diagonal rescaling $s_\ell(q_k^*)$ paired with $\tilde\rho_\ell^{\rm mixed} = s_\ell(q_k^*)^2 \tilde\rho_\ell^{\rm std}$, we choose:
   - **$Q$-form scaling** $s_\ell(q_k^*) = (q_k^*)^\ell$ on $A = \{\ell \le 1\}$ (exact compatibility with `2512.24508v2` $\mathcal{M}_2^Q$ and $G_\infty^Q$);
   - **Smooth non-$Q$ scaling** on $B = \{2 \le \ell \le \ell_{\max}\}$: $s_\ell(q_k^*) = 1$ everywhere for even $\ell \ge 2$ (avoiding an artificial $|q_k^{*2}|$ threshold kink in Chebyshev interpolation) and $s_\ell(q_k^*) = 1$ above / $i^\ell$ below threshold for odd $\ell \ge 3$, paired with $\tilde\rho_\ell^{\rm mixed} = \tilde\rho^{\rm std} \cdot (1 \text{ above or even }\ell,\; (-1)^\ell \text{ below for odd }\ell)$ (for finite-volume QC3 in Module 5, we keep pure $Q$-form $s_\ell = (q_k^*)^\ell$ across all $\ell$ to match Lüscher's $F^Q_{\ell'm',\ell m}$ directly).
   Under Hermitian transposition $(\bm p, \ell'm') \leftrightarrow (\bm k, \ell m)$, antipodal reflection $\hat{\bm a}^* \mapsto -\hat{\bm a}^*$ flips $Y_{\ell m}$ by $(-1)^\ell$, matching $+1$ for even $\ell$ (real $s_\ell = 1$) and cancelling $(i^{-\ell})^* = -i^{-\ell}$ for odd $\ell$, preserving exact Hermiticity to `6.26e-16` both above and at genuinely active subthreshold kinematics!

**Free-shell, Parseval & non-equilateral audits (Modules 3a–3c)**: On the 24-state free shell $\{0, \pm(2\pi/L)\hat{\bm e}_a\}$ at $M_\pi L = 3$ ($M_\pi = 1$ units with the overall $g_A^2/(8 f_\pi^4)$ factor stripped), each state is specified by an axis $a \in \{x,y,z\}$ and 8 lab spinors. Averaging the pair-$\ell \le \ell_{\max}$ projection over all $3\times 3 = 9$ spectator choices $(c_{\rm out}, c_{\rm in})$ via $\frac{1}{9}\sum_{c',c} P_{c'}^{(\le \ell_{\max})} \mathcal{K}_{\rm shell} P_c^{(\le \ell_{\max})}$ reproduces the reviewer's exact numbers (`G2u1: -10.007 -> -14.345`, `Hu2: -10.026 -> -5.645`, `Hg1: +6.958 -> +1.579` at $\ell_{\max} = 1$, max rel err `77.3%`) and converges monotonically to `0.86%` at $\ell_{\max} = 8$ (relativistic $M_\pi/M_N = 0.15$ agrees with the NR check to `7.41e-3` at $\ell=1$ and `2.86e-4` at $\ell=8$). For the continuum Parseval audit, orthonormal $S^2 \times S^2$ completeness gives the exact fraction of Frobenius $L^2$ norm omitted above $\ell_{\max}$: $\varepsilon_{\rm Parseval}(\ell_{\max}) = \sqrt{1 - \|\mathcal{K}_{\mathrm{dim}}^{(\ell \le \ell_{\max})}\|_F^2 / \|\mathcal{K}_{\mathrm{exact}}\|_{L^2}^2}$. In addition, Module 3c tests the full boosted non-equilateral ($\bm P \neq \bm 0, \bm p \neq \bm k$) $\ell_{\max} = 8$ dimer-axis partial-wave reconstruction directly against the plane-wave Cartesian kernel (`forb = 3.30e-16`, `c1_err = 7.24e-3`, `F2_err = 1.02e-6`).

### 3. Converged Relativistic RFT Integral Equations, Exact Chebyshev-Woodbury Reduction, and Physical Antisymmetrization

In the CM frame ($\bm P = \bm 0$), coupling $(\bm j = \bm\ell + \bm s, \bm S = \bm j + \bm s_k, \bm J = \bm L + \bm S)$ with $P = (-1)^{\ell+L}$ yields $N_{\rm ch}(\ell_{\max} = 1, 2, 3, 4, 5) = 6, 8, 14, 16, 22$ channels for $J^P = \frac12^\pm$ and $9, 13, 25, 29, 41$ channels for $J^P = \frac32^\pm$.

1. **Analytical proof of global rank-1 factorization for quadratic $\mathcal{K}_{\mathrm{df},3}$ (confirming `#8586`)**: In the lab frame, $\mathcal{K}_B = \sum_{a,\alpha}\Phi_{a,\alpha}\Phi_{a,\alpha}^\dagger$ and $\mathcal{K}_A = \sum_\alpha (\sigma_a\Phi_a)_\alpha (\sigma_b\Phi_b)_\alpha^\dagger$ span $1^- \otimes \frac12^+ = \frac12^- \oplus \frac32^-$. Because $I^Q(\bm k)$ acts block-diagonally in $\bm k$ and $SO(3)$-covariantly, quadratic $c_A\mathcal{K}_A + c_B\mathcal{K}_B$ retains exact global rank 1 ($|e_2/e_1| \le 3.60\times 10^{-13}$) in $1/2^-$ (via $3c_A+c_B$) and $3/2^-$ (via $c_B$) and vanishes for $\ell \ge 2$ and even parity.
2. **Mixed-cutoff RFT integral equations (`2303.10219` Sec. 4.2) & exact Chebyshev-Woodbury reduction**: Keeping the two-neutron amplitude $\mathcal{M}_2^Q$ strictly on $A = \{\ell_2 \le 1\}$ ($^1S_0, ^3P_{0,1,2}$), the two-body ladder $\mathcal{D}_\infty^{Q,J^P}$ lives strictly on $A \times A$ (`N_A = 6` or `9`), while the dressing operator
   $$\mathcal{L}(p, k) = \left[\tfrac13 I - \mathcal{M}_2^Q(p)\tilde\rho^{\rm mixed}(p)\right]\tilde\delta(p-k) - \mathcal{D}_\infty(p, k)\tilde\rho^{\rm mixed}(k)$$
   carries the **exact $\frac13 I$ tree term across ALL pair waves $0 \le \ell \le \ell_{\max}$**! Interpolating the smooth $J^P$-projected kernel $\mathcal{K}_{\mathrm{df},3}^{J^P}(p, k)$ from $n_{\rm cheb} = 8$ Chebyshev nodes onto the fine ladder grid ($N_k = 30$) via $\mathcal{P} = P_g \otimes I_{N_{\rm ch}}$ gives $K_{\rm mat} = \mathcal{P} K_c \mathcal{P}^T$. By the exact Woodbury identity, the full $(N_k N_{\rm ch}) \times (N_k N_{\rm ch})$ non-separable $\mathcal{T}$-equation reduces **without approximation** (exact algebraic reduction matching the full fine-grid solve to machine precision $\sim 10^{-15}$) to an $(n_{\rm cheb} N_{\rm ch}) \times (n_{\rm cheb} N_{\rm ch})$ solve:
   $$S_c = \mathcal{P}^T \mathrm{diag}(W_{\tilde\rho}) L_{\rm op} \mathcal{P}, \qquad T_c = (I + K_c S_c)^{-1} K_c, \qquad \mathcal{M}_{\mathrm{df},3}^{(u,u)}(p_{\rm eq}, p_{\rm eq}) = V_L T_c V_R,$$
   where $V_L = c_p \mathcal{P}_e - (D_{p,\rm grid}\mathrm{diag}(W_{\tilde\rho}))\mathcal{P}$ and $V_R = V_L^T$.
3. **Physical equilateral antisymmetrization $\mathcal{A}[\cdot]^{J^P}$, $1/2^+$ Pauli cancellation & exact $\ell_{\max} = \infty$ Born certification**: At equilateral CM kinematics $\{\bm p_1, \bm p_2, \bm p_3\}$ ($|\bm p_c| = p_{\rm eq}$, $120^\circ$ apart), we construct the exact cyclic spectator reconstruction matrix $E_{\rm eq}^{(J^P,M)} \in \mathbb{C}^{8 \times N_{\rm ch}}$ summing all three cyclic spectator choices $c \in \{0,1,2\}$ with exact pointwise Wigner rotations $P_{\rm cyc}^{(c)T} \mathcal{D}_R^{(p_c, a_c)}$ and solid harmonics $\sqrt{4\pi}Y_{\ell m}(\hat{\bm a}_c^*) s_\ell(q^*)$, yielding the physical antisymmetrized 3-neutron amplitude $\mathcal{A}[X]^{J^P} = \sum_M E_{\rm eq}^{(J^P,M)} X^{J^P}(p_{\rm eq}, p_{\rm eq}) E_{\rm eq}^{(J^P,M)\dagger}$. For $X = \frac19 \mathcal{K}_{\mathrm{df},3}^{(\ell \le \ell_{\max})}$, Module 3c compares $\mathcal{A}[\frac19\mathcal{K}_{\mathrm{df},3}^{(\ell \le \ell_{\max})}]^{J^P}$ directly against the **exact $\ell_{\max} = \infty$** $SO(3) \times \mathbb{Z}_2$ character projection of $\mathcal{K}_{\mathrm{lab}}(R\bm p_{\rm eq}, \bm p_{\rm eq})$, confirming convergence from `15%–47%` ($\ell_{\max} = 1$) to **`0.00%–0.16%`** ($\ell_{\max} = 6$). In $J^P = \frac12^+$, cyclic antisymmetrization annihilates the dominant $^1S_0\;(L=0)$ channel identically in the nonrelativistic limit by the three-spin-$\frac12$ Pauli/Jacobi identity $\sum_{\rm cyc}|s_{ab}=0\rangle|m_c\rangle \equiv 0$, leaving only the tiny $\mathcal{O}(v^2)$ Wigner-rotation residual $\|E_{^1S_0}(1/2^+)\| = 1.106\times 10^{-2}$ (vs $8.518\times 10^{-1}$ in $1/2^-$); hence $\mathcal{A}[\mathcal{D}_\infty]^{1/2+}$ drops to the weaker $^3P_J\;(L=1)$ ladder, cleanly explaining the large physical `24.49%–32.88%` $c_1+c_3$ shift in $1/2^+$.
4. **External, continuum, & subthreshold validations**: Module 4a benchmarks against an independent nonrelativistic STM pionless-EFT solver (`2109.11356`, $a_{nn} = -18.9\text{ fm}$) to `4.17e-5`; Module 4b verifies independent cusp-split continuum on-shell three-body unitarity converging monotonically in $\epsilon \to 0^+$ to `2.216e-2` at $E^* = 3.08\,M_N$ (radial grid convergence `1.062e-2`); Module 4c establishes threshold binding onset $c_{J^P}^{\rm bind} = +2.78\times 10^9$; and Module 4d confirms at $\ell_{\max} = 5$ that the subthreshold loop ($\kappa_p + \kappa_k \to M_\pi$) produces the `25.09%` (`[0,0]`) / `19.96%` ($\mathcal{A}[\mathcal{M}_{\mathrm{df}}]$) error floor for truncated $c_1$ at $T = 94\text{ keV}$.

### 4. Higher-Pair-Wave Finite-Volume QC3, Exact Asymptotic Barrier ($\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$), and Converged Nonlinear Shifts

1. **Generalized Lüscher matrix $F^Q_{\ell'm',\ell m}$ & exact block-Sylvester reduction**: For arbitrary pair $\ell \le \ell_{\max}$,
   $$F^{\mathrm{scal},Q}_{\ell'm',\ell m}(\bm k) = \frac{H(\sigma_k)}{8\omega_k\sqrt{\sigma_k}}\left[\frac{1}{L^3}\sum_{\bm r \in \frac{2\pi}{L}\mathbb{Z}^3} \frac{\omega_r^*}{\omega_r}\frac{\mathcal{Y}_{\ell'm'}^*(\bm r^*)\mathcal{Y}_{\ell m}(\bm r^*) e^{\alpha(q_k^{*2} - r^{*2})}}{q_k^{*2} - r^{*2}} - \delta_{\ell'\ell}\delta_{m'm} I_\ell^{\mathrm{pv}}(q_k^{*2}, \alpha)\right],$$
   where $\mathcal{Y}_{\ell m}(\bm r^*) = \sqrt{4\pi} r^{*\ell} Y_{\ell m}(\hat{\bm r}^*)$ and the closed-form principal-value subtraction is
   $$I_\ell^{\mathrm{pv}}(q^2, \alpha) = (q^2)^\ell I_0^{\mathrm{pv}}(q^2, \alpha) - \frac{e^{\alpha q^2}}{2\pi^2} \sum_{n=0}^{\ell-1} (q^2)^{\ell-1-n}\frac{(2n+1)!!}{2^{n+2}}\sqrt{\frac{\pi}{\alpha^{2n+3}}}.$$
   Scaling $\alpha = \alpha_0 (L/20)^2$ keeps both the Poisson spatial-image residual $e^{-L^2/(4\alpha)}$ and the momentum lattice radius invariant with $L$ (validated at $\ell_{\max} = 6$ to `3.42e-8` $\alpha$-independence, `6.72e-13` match to `F_scal_Q_block` on $\ell \le 1$, and `4.51e-18` cubic orbit covariance). With $\mathcal{K}_{2,L}$ supported on $A = \{\ell_2 \le 1\}$ and $\mathcal{K}_{\mathrm{df},3}$ extending over $A \oplus B$ ($\ell \le \ell_{\max}$), $(\mathcal{K}_{2,L}^{-1} + F + G)^{-1}$ is supported solely on $A \times A$ as $M_{AA}^{-1}$, so $F_3 = L^{-3}(\frac13 F - F_{\cdot,A} M_{AA}^{-1} F_{A,\cdot})$ couples all $\ell \le \ell_{\max}$ through $F_{BA}$ and $F_{BB}$! By Sylvester's determinant identity, $\det(I + F_3 \mathcal{K}_{\mathrm{df},3}) = 0$ is **algebraically equivalent** (on the $A$-block) to the pole-free Hermitian effective Hamiltonian
   $$H_{\mathrm{eff}}^{(A)}(E) = M_{AA}(E) - \frac{1}{L^3} F_{A,\cdot}(E) \left(I + \frac{1}{3L^3} \mathcal{K}_{\mathrm{df},3} F(E)\right)^{-1} \mathcal{K}_{\mathrm{df},3} F_{\cdot,A}(E),$$
   whose first-order eigenvalue shift at a $2N$-only level $M_{AA}(E_0) v_0 = 0$ is $\Delta E^{(1)} = (F_{\cdot,A} v_0)^\dagger \mathcal{K}_{\mathrm{df},3} (F_{\cdot,A} v_0) / (L^3 v_0^\dagger M'_{AA} v_0)$. Every nonlinear root $E_{\rm sol}$ of $H_{\mathrm{eff}}^{(A)}$ is refined by exact non-interpolated secant polish and independently certified directly against the full QC3 matrix via $\sigma_{\min}(I + F_{3,\mathrm{ir}}(E_{\rm sol})\mathcal{K}_{\mathrm{df},3,\mathrm{ir}}) < 10^{-4}$ (achieved: `1.2e-11` to `2.6e-6`, including both $+F_2$ and $-F_2$).
2. **Exact Proof of the Asymptotic Barrier $\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$**: By Poisson summation on the nearest spatial lattice images $|\bm n L| = L$, the diagonal block $F^Q_{\ell,\ell}$ is dominated by the $J = 2\ell$ spherical Neumann function $q_k^{*2\ell+1} y_{2\ell}(q_k^* L) \sim -(4\ell - 1)!! / L^{2\ell+1}$ weighted by the Clebsch–Gordan factor $(2\ell+1)\langle \ell 0, \ell 0 | 2\ell, 0\rangle^2 \sim 2\sqrt{\ell/\pi}$, yielding by Stirling's formula
   $$F^Q_{\ell,\ell} \sim \frac{(4\ell - 1)!!}{\sqrt{\ell}\,L^{2\ell+1}} \sim \left(\frac{4\ell}{e L}\right)^{2\ell}$$
   for $\ell \gg |q_k^*| L$. Conversely, expanding a $t$-channel singularity at mass $M$ in pair partial waves via Legendre $Q_\ell(z_0)$ with $z_0 = 1 + M^2/(2 q_k^{*2})$ and dividing out the $Q$-form barrier $(q_k^*)^{2\ell}$ gives
   $$\mathcal{K}^Q_{\ell,\ell}(q_k^{*2}) \sim \left[q_k^{*2}\big(z_0 + \sqrt{z_0^2 - 1}\big)\right]^{-\ell} = \left[M_{\rm eff}(q_k^{*2})\right]^{-2\ell}, \qquad M_{\rm eff}(q_k^{*2}) = \frac{M + \sqrt{M^2 + 4 q_k^{*2}}}{2},$$
   which equals $M$ at threshold ($q_k^{*2} = 0$), **shrinks to $M/2$ at the left-hand cut** ($q_k^{*2} = -M^2/4$), and grows above threshold. Combining both factors gives the exact asymptotic loop contraction law:
   $$\rho\left(\frac{\mathcal{K}^Q_{\ell,\ell} F^Q_{\ell,\ell}}{3L^3}\right) \sim c_0 \left(\frac{4\ell}{e\,M_{\rm eff}(q_k^{*2})\,L}\right)^{2\ell},$$
   which decreases for $\ell < \ell_* = M_{\rm eff}(q_k^{*2}) L / 4$, reaches a minimal-term floor $\sim e^{-2\ell_*} = e^{-\frac{1}{2} M_{\rm eff} L}$ (reflecting the half-box Wigner–Seitz distance $L/2$ and the omitted exponentially suppressed finite-volume physics of RFT QC3), crosses unity near $\ell_{\rm div} \sim \frac{e}{4} M_{\rm eff} L$, and then **diverges factorially** for $\ell > \ell_{\rm div}$.
   - **Quantitative verification across 10 orders of magnitude (Module 5a)**: For single-pion exchange ($M = M_\pi$), the single-spectator $\ell = 4\text{–}8$ ratios $\rho_\ell / (4\ell/(e M_{\rm eff} L))^{2\ell}$ remain flat constants to within a factor of $\sim 4$ across every regime:
     - `G_1(001)` at $M_\pi L = 3$: active subthreshold $\bm n_k = (0,0,1)$ gives $M_{\rm eff} L = 1.92 \implies \ell_* \approx 0.5$, exploding to $\rho(\ell = 6,7,8) = [1.14\times 10^6, 1.32\times 10^8, 8.41\times 10^{10}]$ (`ratio_to_law = 4.81e-3..2.16e-2`).
     - Rest-frame irreps at $M_\pi L = 3$ ($\min M_{\rm eff} L = 4.55\text{–}4.75$) and `G_1u(000)` at $M_\pi L = 4$ ($\min M_{\rm eff} L = 4.99$, barely higher because $E_0 - 3M_N \propto L^{-2}$ lowers $q_k^{*2}$): $\ell_* \approx 1.1\text{–}1.25$, crossing unity at $\ell = 5\text{–}6$ (`rho = 18.9–29.5` at $M_\pi L = 3$, `3.56e+4` at $\ell=8$; `5.80` at $M_\pi L = 4$).
     - `G_1u(000)` at $M_\pi L = 6$: $\min M_{\rm eff} L = 7.15 \implies \ell_{\rm div} \sim 5\text{–}7$ opens a clean converged plateau through $\ell_{\max} = 6$ (`rho = 2.21e-2`, `dE1 = +0.0044 MeV`), before the single-spectator $\ell = 7\text{–}8$ block turns over (`0.544 -> 6.53`, `ratio_to_law = 7.25e-4..3.30e-3`).
     - Two-pion-cut N$^3$LO $D_2, F_2$ ($M = 2 M_\pi$): $\min M_{\rm eff} L = 5.63$ (`G_1(001)`) and `7.01–7.16` (rest frame) **already at $M_\pi L = 3$**, reinforced by branch-cut algebraic suppression, opening a wide plateau where every nonlinear FV shift converges to $\le 0.0012\text{ MeV}$ by $\ell_{\max} = 4\text{–}5$ for both $+F_2$ and $-F_2$ (nonlinear sign asymmetry `13%–50%`).
   - In Module 5b, the free-shell MeV benchmark certifies its normalization against the QC3 free-pole residue to `ratio = 1.002561` (exact `1.000000` without moving-pair Wigner rotations; the `0.26%` difference is the $\mathcal{O}(v^2)$ relativistic Wigner spin rotation).
3. **Independent confirmation of `#11266` (Module 2)**: Preserved intact: $1/L^3$ factor in `2512.24508v2` Eq. (2.2) & Figs. 5–8 verified via $M_N L = 20, 40, 80$ $1/L^6$ PT (`1.002580 -> 1.000171`); antiunitary $\Theta = \mathcal{P}\mathcal{T} = (I_{N_k}\otimes T_{20}) K$ commutes with $M, F_3, \mathcal{K}_{\mathrm{df},3}$ to $\le 7.69\times 10^{-16}$ and enforces exact $F_1 = F_2$ degeneracy to $\le 1.78\times 10^{-15}$ for $n_P^2 = 3, 5$.

*Parameter conventions*: Module 1 uses physical $M_\pi = 139.570\text{ MeV}$ ($M_\pi/M_N = 0.14855$); Module 3a uses $M_\pi = 1$ units (`c1 = -0.81`, `c3 = -3.20`) at $M_\pi L = 3$; Modules 2, 3b–3c, 4, and 5 use the canonical `2512.24508v2` ratio $M_\pi = 0.15\,M_N = 140.935\text{ MeV}$ and `2512.24508v2` Eqs. (5.1)–(5.4) phase shifts (except Module 4a, which uses $a_{nn} = -18.9\text{ fm}$ to benchmark `2109.11356`).

## Verification

The standalone verification script `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; deterministic; zero network or external file I/O) was executed in complete isolation from an external working directory with warnings promoted to errors:

```bash
python3 -W error -u verify.py
```

It exited with code `0` and zero warnings in `161.47 s` (`2m 41s`, `< 5 min`), passing all assertions and direct QC3 residual certifications. Verbatim output:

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
  [Module 1 elapsed: 2.0 s]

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
  [Module 2 elapsed: 1.4 s]

================================================================================
MODULE 3: PAIR PARTIAL-WAVE AUDIT, FREE-SHELL BENCHMARK & EXACT BORN CHECK
================================================================================

  --- 3a. Free-Shell {0, +-2pi/L} Static c1+c3 Benchmark (M_pi L = 3, M_pi = 1 units) ---
  lmax |     G1g1      Hg1     G1u1     G1u2     G2u1      Hu1      Hu2      Hu3 | max_rel_err
     1 |  +12.798   +1.579  +12.037  +71.835  -14.345  -38.849   -5.645   +7.648 |   7.73e-01
     2 |  +11.646   +9.330   +7.254  +71.512  -14.345  -42.602   -7.499   +7.155 |   4.34e-01
     3 |  +12.328   +8.560  +10.740  +73.199  -10.896  -41.649   -9.311   +9.170 |   2.59e-01
     4 |  +10.266   +7.687  +10.041  +72.944  -10.896  -41.917   -9.769   +9.011 |   1.56e-01
     5 |  +10.150   +7.671  +11.747  +72.518  -10.092  -41.931   -9.837   +9.579 |   1.03e-01
     6 |  +10.001   +7.053  +11.609  +72.583  -10.092  -42.053   -9.840   +9.603 |   4.16e-02
     7 |   +9.977   +7.051  +11.819  +72.607  -10.045  -41.991  -10.009   +9.965 |   1.87e-02
     8 |   +9.777   +6.961  +11.798  +72.630  -10.045  -42.006  -10.007   +9.974 |   8.62e-03
  EXCT |   +9.794   +6.958  +11.900  +72.597  -10.007  -42.033  -10.026  +10.019 |   0.00e+00
  Relativistic (M_pi/M_N=0.15) vs NR shell check: max rel diff = 7.41e-03 (l=1), 2.86e-04 (l=8)

  --- 3b. Exact S^2 x S^2 Parseval L^2 Truncation Error sqrt(1 - ||K_{l<=lmax}||^2 / ||K_exact||^2) ---
  E* = 3.08 M_N (p_eq/M_pi = 1.55):
    lmax |    c1_full    c3_full  c1c3_full    D2_full    F2_full
       1 |     47.06%     38.21%     34.12%      4.21%      4.58%
       2 |     31.25%     24.92%     20.19%      1.01%      0.41%
       3 |     11.47%      9.60%      7.54%      0.12%      0.03%
       4 |      7.99%      6.10%      4.64%      0.04%      0.01%
       5 |      2.85%      2.17%      1.62%      0.01%      0.00%
       6 |      1.99%      1.42%      1.03%      0.00%      0.00%
  E* = 3.14 M_N (p_eq/M_pi = 2.06):
    lmax |    c1_full    c3_full  c1c3_full    D2_full    F2_full
       1 |     53.15%     41.41%     38.73%      5.35%      5.43%
       2 |     38.15%     28.19%     25.06%      1.57%      0.57%
       3 |     17.24%     12.54%     10.90%      0.25%      0.06%
       4 |     12.85%      8.37%      7.14%      0.11%      0.02%
       5 |      5.74%      3.66%      3.06%      0.02%      0.00%
       6 |      4.32%      2.55%      2.10%      0.01%      0.00%

  --- 3c. Quadratic Rank-1 Theorem, Pointwise Wigner Check & Exact l_max=inf Born Check ---
  Quadratic K_df,3 (confirming #8586 + Wigner-exact proof): K_A^(1/2-) = 3 K_B^(1/2-) (resid=1.21e-13)
    Global multi-momentum |e2/e1|: 1/2- = 3.60e-13, 3/2- = 3.14e-13 (EXACT RANK 1)
  Pointwise Wigner (D_R, D_L) vs Table-7 (IQ, IQ^dag) (above & active subthr): max err = 7.56e-12
  Mixed-scaling l_max=4 dimer-axis Hermiticity (above & active subthr):        max err = 6.26e-16
  Boosted non-equilateral (P!=0, p!=k) l_max=8 PW check: forb=3.30e-16, c1_err=7.24e-03, F2_err=1.02e-06
  Equilateral A[(1/9) K_df^{(l<=lmax)}]^{J^P} vs exact l_max=inf Born at E*=3.08 (rel Frob err):
     J^P lmax |   c1 err   c3 err c1c3 err   D2 err   F2 err
    1/2-    1 |   15.34%    2.48%    0.30%    1.99%    2.25%
    1/2-    2 |    1.07%    0.22%    0.02%    0.30%    0.13%
    1/2-    3 |    0.61%    0.05%    0.05%    0.01%    0.00%
    1/2-    6 |    0.03%    0.01%    0.01%    0.00%    0.00%
    3/2-    1 |   38.29%   40.06%   37.02%    1.52%    2.79%
    3/2-    2 |   18.37%   19.71%    9.53%    0.29%    0.12%
    3/2-    3 |    1.22%    1.47%    1.32%    0.01%    0.00%
    3/2-    6 |    0.05%    0.07%    0.06%    0.00%    0.00%
    1/2+    1 |    1.48%    0.28%    0.35%      0*       0* 
    1/2+    2 |    1.51%    0.43%    0.50%      0*       0* 
    1/2+    3 |    0.25%    0.03%    0.03%      0*       0* 
    1/2+    6 |    0.16%    0.02%    0.02%      0*       0* 
    3/2+    1 |   30.02%   16.31%   10.30%   46.95%   44.93%
    3/2+    2 |    4.68%   14.32%   11.45%    9.41%    4.05%
    3/2+    3 |    1.72%    0.83%    0.48%    0.83%    0.23%
    3/2+    6 |    0.07%    0.10%    0.06%    0.00%    0.00%
  [Module 3 elapsed: 19.8 s]

================================================================================
MODULE 4: RELATIVISTIC 3n RFT INTEGRAL EQUATIONS (M_2 in l_2<=1; K_df,3 in l<=5)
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

  --- 4d. Near-Threshold Subthreshold-Loop Discovery at Converged l_max = 5 (E* = 3.0001 M_N) ---
    FULL (above + subthreshold loop) : [0,0] err: c1=0.2509, D2=0.0213, F2=0.0295 | A[Mdf] err: c1=0.1996, D2=0.0086, F2=0.0123
    ABOVE-THRESHOLD ONLY (subthr=0)  : [0,0] err: c1=0.0152, D2=0.0010, F2=0.0013 | A[Mdf] err: c1=0.0159, D2=0.0008, F2=0.0011

  --- 4e. Pair-l_max = 1..5 Convergence of Physical Antisymmetrized A[M_df]/A[D] & [0,0] ---

    Convergence table at E* = 3.080 M_N (p_eq/M_pi = 1.55):
      J^P = 1/2- (|D[0,0]|=3.265e+06, ||A[D]_eq||=3.630e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   6 |   2.11%  10.07%  12.25%  21.65% |           2.23%  10.55%  12.84%   1.98%  22.65%
           2   8 |   2.11%  10.07%  12.25%  21.65% |           1.94%  10.79%  12.80%   2.02%  22.13%
           3  14 |   2.11%  10.07%  12.25%  21.65% |           1.93%  10.82%  12.82%   2.02%  22.15%
           4  16 |   2.11%  10.07%  12.25%  21.65% |           1.92%  10.82%  12.81%   2.02%  22.15%
           5  22 |   2.11%  10.07%  12.25%  21.65% |           1.92%  10.82%  12.81%   2.02%  22.15%
      J^P = 3/2- (|D[0,0]|=4.530e+06, ||A[D]_eq||=7.672e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   9 |   0.13%   0.79%   0.89%   4.78% |           0.68%   1.53%   1.60%   0.68%   7.42%
           2  13 |   0.13%   0.79%   0.89%   4.78% |           0.92%   1.99%   2.24%   0.70%   7.14%
           3  25 |   0.13%   0.79%   0.89%   4.78% |           1.07%   2.58%   2.57%   0.70%   7.16%
           4  29 |   0.13%   0.79%   0.89%   4.78% |           1.08%   2.53%   2.55%   0.70%   7.16%
           5  41 |   0.13%   0.79%   0.89%   4.78% |           1.09%   2.54%   2.55%   0.70%   7.16%
      J^P = 1/2+ (|D[0,0]|=4.025e+06, ||A[D]_eq||=1.294e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   6 |   0.11%   0.20%   0.13%   0.45% |           1.34%  26.19%  24.84%   0.01%   0.12%
           2   8 |   0.11%   0.20%   0.13%   0.45% |           1.34%  26.22%  24.87%   0.01%   0.12%
           3  14 |   0.11%   0.20%   0.13%   0.45% |           1.33%  25.81%  24.48%   0.01%   0.12%
           4  16 |   0.11%   0.20%   0.13%   0.45% |           1.33%  25.81%  24.48%   0.01%   0.12%
           5  22 |   0.11%   0.20%   0.13%   0.45% |           1.33%  25.82%  24.49%   0.01%   0.12%
      J^P = 3/2+ (|D[0,0]|=3.153e+06, ||A[D]_eq||=6.803e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   9 |   0.30%   0.22%   0.17%   0.79% |           1.02%   2.24%   2.50%   0.05%   0.67%
           2  13 |   0.30%   0.22%   0.17%   0.79% |           1.34%   2.37%   2.85%   0.08%   1.07%
           3  25 |   0.30%   0.22%   0.17%   0.79% |           1.31%   2.38%   2.72%   0.08%   1.12%
           4  29 |   0.30%   0.22%   0.17%   0.79% |           1.31%   2.37%   2.73%   0.08%   1.12%
           5  41 |   0.30%   0.22%   0.17%   0.79% |           1.31%   2.37%   2.73%   0.08%   1.12%

    Convergence table at E* = 3.140 M_N (p_eq/M_pi = 2.06):
      J^P = 1/2- (|D[0,0]|=4.568e+05, ||A[D]_eq||=5.366e+05):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   6 |  11.06%  74.87%  85.73% 255.90% |          12.22%  88.99% 100.99%  22.00% 293.56%
           2   8 |  11.06%  74.87%  85.72% 255.86% |          10.57%  90.50% 100.89%  22.68% 285.62%
           3  14 |  11.06%  74.86%  85.72% 255.86% |          10.55%  90.38% 100.76%  22.58% 286.07%
           4  16 |  11.06%  74.86%  85.72% 255.86% |          10.43%  90.44% 100.69%  22.58% 286.07%
           5  22 |  11.06%  74.86%  85.72% 255.86% |          10.42%  90.42% 100.67%  22.58% 286.08%
      J^P = 3/2- (|D[0,0]|=5.158e+05, ||A[D]_eq||=2.236e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   9 |   1.09%  11.02%  11.95% 167.98% |           2.65%   8.63%   9.86%   7.62%  98.44%
           2  13 |   1.09%  11.01%  11.94% 167.95% |           3.64%  10.96%  13.23%   7.79%  94.96%
           3  25 |   1.09%  11.02%  11.94% 167.95% |           4.14%  12.42%  14.04%   7.76%  95.09%
           4  29 |   1.09%  11.02%  11.94% 167.95% |           4.17%  12.27%  14.04%   7.76%  95.09%
           5  41 |   1.09%  11.02%  11.94% 167.95% |           4.20%  12.28%  14.05%   7.76%  95.09%
      J^P = 1/2+ (|D[0,0]|=5.101e+05, ||A[D]_eq||=1.014e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   6 |   0.16%   1.49%   1.65%   2.23% |           1.38%  34.80%  33.49%   0.03%   0.82%
           2   8 |   0.16%   1.49%   1.65%   2.23% |           1.38%  34.89%  33.58%   0.03%   0.82%
           3  14 |   0.16%   1.49%   1.65%   2.23% |           1.35%  34.11%  32.84%   0.03%   0.82%
           4  16 |   0.16%   1.49%   1.65%   2.23% |           1.35%  34.11%  32.84%   0.03%   0.82%
           5  22 |   0.16%   1.49%   1.65%   2.23% |           1.35%  34.15%  32.88%   0.03%   0.82%
      J^P = 3/2+ (|D[0,0]|=3.658e+05, ||A[D]_eq||=3.197e+06):
        lmax Nch |  c1[00]  c3[00] c13[00]  F2[00] | A[Mdf]/A[D]: c1      c3   c1+c3      D2      F2
           1   9 |   1.42%   0.62%   0.78%  12.43% |           2.24%   8.32%   9.28%   0.21%   4.11%
           2  13 |   1.42%   0.62%   0.78%  12.42% |           3.11%   8.71%  10.24%   0.37%   7.08%
           3  25 |   1.42%   0.63%   0.78%  12.42% |           3.06%   8.28%   9.54%   0.42%   7.45%
           4  29 |   1.42%   0.63%   0.78%  12.42% |           3.08%   8.29%   9.58%   0.42%   7.43%
           5  41 |   1.42%   0.63%   0.78%  12.42% |           3.07%   8.28%   9.56%   0.42%   7.43%

    Pauli 1S0(L=0) check at E*=3.080 M_N: ||E_1S0(1/2+)|| = 1.106e-02 vs ||E_1S0(1/2-)|| = 8.518e-01
      (Exact NR Pauli cancellation kills dominant 1S0 ladder in A[D]^{1/2+}, leaving weaker 3P_J ladder)

  --- 4f. Converged Elastic-Window Scan: Physical Antisymmetrized ||A[M_df]|| / ||A[D]|| (%) ---

    J^P = 1/2- (converged l_max = 4 for E*<=3.05, l_max = 5 for E*>=3.08):
        E* T(MeV) p/Mpi  ||A[D]|| |   c1_tr   c1_fu   c3_fu  c13_fu   D2_tr   D2_fu   F2_tr   F2_fu
    3.0050   4.70  0.39  1.25e+09 |   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%
    3.0100   9.40  0.54  2.99e+08 |   0.02%   0.00%   0.01%   0.01%   0.00%   0.00%   0.00%   0.00%
    3.0300  28.19  0.95  3.26e+07 |   1.21%   0.09%   0.33%   0.42%   0.05%   0.04%   0.22%   0.27%
    3.0500  46.98  1.22  1.08e+07 |  11.59%   0.51%   2.18%   2.70%   0.44%   0.33%   1.99%   2.86%
    3.0800  75.17  1.55  3.63e+06 |  83.89%   1.92%  10.82%  12.81%   3.01%   2.02%  13.56%  22.15%
    3.1100 103.35  1.82  1.36e+06 | 259.49%   4.80%  34.39%  39.34%  12.21%   7.47%  53.91%  94.02%
    3.1400 131.54  2.06  5.37e+05 | 481.08%  10.42%  90.42% 100.67%  39.79%  22.58% 169.62% 286.08%

    J^P = 3/2- (converged l_max = 4 for E*<=3.05, l_max = 5 for E*>=3.08):
        E* T(MeV) p/Mpi  ||A[D]|| |   c1_tr   c1_fu   c3_fu  c13_fu   D2_tr   D2_fu   F2_tr   F2_fu
    3.0050   4.70  0.39  1.98e+09 |   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%
    3.0100   9.40  0.54  4.73e+08 |   0.00%   0.01%   0.01%   0.00%   0.00%   0.00%   0.00%   0.00%
    3.0300  28.19  0.95  5.49e+07 |   0.00%   0.12%   0.19%   0.15%   0.02%   0.02%   0.11%   0.13%
    3.0500  46.98  1.22  1.98e+07 |   0.00%   0.38%   0.75%   0.67%   0.15%   0.12%   0.70%   0.95%
    3.0800  75.17  1.55  7.67e+06 |   0.00%   1.09%   2.54%   2.55%   1.01%   0.70%   4.58%   7.16%
    3.1100 103.35  1.82  3.42e+06 |   0.00%   2.71%   7.15%   7.91%   5.38%   3.31%  23.44%  39.88%
    3.1400 131.54  2.06  2.24e+06 |   0.00%   4.20%  12.28%  14.05%  13.73%   7.76%  57.09%  95.09%

    J^P = 1/2+ (converged l_max = 4 for E*<=3.05, l_max = 5 for E*>=3.08):
        E* T(MeV) p/Mpi  ||A[D]|| |   c1_tr   c1_fu   c3_fu  c13_fu   D2_tr   D2_fu   F2_tr   F2_fu
    3.0050   4.70  0.39  1.26e+06 |   0.00%   0.08%   1.63%   1.56%   0.00%   0.00%   0.00%   0.00%
    3.0100   9.40  0.54  1.64e+06 |   0.00%   0.21%   3.40%   3.20%   0.00%   0.00%   0.00%   0.00%
    3.0300  28.19  0.95  8.68e+05 |   0.00%   1.43%  21.32%  19.89%   0.00%   0.00%   0.00%   0.00%
    3.0500  46.98  1.22  1.23e+06 |   0.00%   1.32%  21.72%  20.39%   0.00%   0.00%   0.00%   0.02%
    3.0800  75.17  1.55  1.29e+06 |   0.00%   1.33%  25.82%  24.49%   0.00%   0.01%   0.00%   0.12%
    3.1100 103.35  1.82  1.19e+06 |   0.00%   1.31%  29.64%  28.34%   0.00%   0.02%   0.00%   0.34%
    3.1400 131.54  2.06  1.01e+06 |   0.00%   1.35%  34.15%  32.88%   0.00%   0.03%   0.00%   0.82%

    J^P = 3/2+ (converged l_max = 4 for E*<=3.05, l_max = 5 for E*>=3.08):
        E* T(MeV) p/Mpi  ||A[D]|| |   c1_tr   c1_fu   c3_fu  c13_fu   D2_tr   D2_fu   F2_tr   F2_fu
    3.0050   4.70  0.39  1.50e+09 |   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%   0.00%
    3.0100   9.40  0.54  4.14e+08 |   0.00%   0.01%   0.01%   0.01%   0.00%   0.00%   0.00%   0.00%
    3.0300  28.19  0.95  4.51e+07 |   0.00%   0.18%   0.21%   0.27%   0.00%   0.00%   0.00%   0.02%
    3.0500  46.98  1.22  1.73e+07 |   0.00%   0.52%   0.73%   0.89%   0.00%   0.01%   0.00%   0.16%
    3.0800  75.17  1.55  6.80e+06 |   0.00%   1.31%   2.37%   2.73%   0.00%   0.08%   0.00%   1.12%
    3.1100 103.35  1.82  3.71e+06 |   0.00%   2.51%   5.69%   6.51%   0.00%   0.25%   0.00%   3.90%
    3.1400 131.54  2.06  3.20e+06 |   0.00%   3.07%   8.28%   9.56%   0.00%   0.42%   0.00%   7.43%

    Systematics at E* = 3.080 M_N (converged l_max = 5, physical A[M_df]):
      1/2- c1_full  : stat_vs_cov = 4.82e-04, eps_H(0->1) = 2.00e-02
      1/2- c3_full  : stat_vs_cov = 4.00e-04, eps_H(0->1) = 1.18e-02
      1/2- c1c3_full: stat_vs_cov = 5.32e-04, eps_H(0->1) = 1.28e-02
      1/2- D2_full  : stat_vs_cov = 2.43e-04, eps_H(0->1) = 1.31e-02
      1/2- F2_full  : stat_vs_cov = 1.55e-04, eps_H(0->1) = 1.63e-02
      3/2- c1_full  : stat_vs_cov = 1.89e-03, eps_H(0->1) = 1.27e-02
      3/2- c3_full  : stat_vs_cov = 1.95e-03, eps_H(0->1) = 1.21e-02
      3/2- c1c3_full: stat_vs_cov = 2.39e-03, eps_H(0->1) = 1.47e-02
      3/2- D2_full  : stat_vs_cov = 5.46e-04, eps_H(0->1) = 2.94e-02
      3/2- F2_full  : stat_vs_cov = 7.47e-04, eps_H(0->1) = 3.50e-02
  [Module 4 elapsed: 64.4 s]

================================================================================
MODULE 5: HIGHER-PAIR-WAVE FV QC3 (ASYMPTOTIC BARRIER & CONVERGED D2/F2)
================================================================================
  Generalized F_scal_Q_lmax (l_max=6): alpha-indep rel=3.42e-08, l<=1 match=6.72e-13, orbit=4.51e-18

  --- 5a. Q-Form QC3 Asymptotic Barrier Audit Across M_pi L = 3, 4, 6 (l_max = 1..6) ---

    G_1(001)  [MpiL=3] (E0=3.04300, Nk=2, min M_eff*L: 1pi=1.92, 2pi=5.63):
      lmax |  dE1: c1       c3    c1+c3       D2       F2 | rho(KF/3L3): c1+c3       F2
         1 |  -0.0247  +0.3910  +0.3663  -0.0489  -0.3125 |          3.674e-02 6.236e-02
         2 |  +0.0190  +0.2145  +0.2335  -0.0453  -0.3448 |          3.004e-02 6.268e-02
         3 |  +0.0117  +0.2578  +0.2694  -0.0452  -0.3450 |          2.903e-01 6.256e-02
         4 |  +0.0148  +0.2165  +0.2313  -0.0451  -0.3451 |          7.738e+01 6.256e-02
         5 |  +0.0238  +0.2900  +0.3138  -0.0452  -0.3450 |          3.237e+03 6.252e-02
         6 |  -0.8044  +2.1454  +1.3410  -0.0453  -0.3448 |          1.144e+06 6.252e-02

    G_1g(000) [MpiL=3] (E0=3.09010, Nk=7, min M_eff*L: 1pi=4.55, 2pi=7.01):
      lmax |  dE1: c1       c3    c1+c3       D2       F2 | rho(KF/3L3): c1+c3       F2
         1 |  -0.2328  +1.0270  +0.7942  -0.0608  +0.9331 |          3.351e-02 1.414e-01
         2 |  -0.4227  +1.0759  +0.6533  -0.0790  +1.0166 |          3.006e-02 1.443e-01
         3 |  -0.2505  +0.8799  +0.6294  -0.0766  +1.0093 |          3.384e-02 1.452e-01
         4 |  -0.3256  +0.8205  +0.4948  -0.0774  +1.0123 |          9.172e-02 1.457e-01
         5 |  +0.2531  +0.1761  +0.4291  -0.0777  +1.0132 |          3.144e+00 1.457e-01
         6 |  -1.9496  +4.1276  +2.1780  -0.0780  +1.0136 |          2.950e+01 1.457e-01

    G_1u(000) [MpiL=3] (E0=3.09141, Nk=7, min M_eff*L: 1pi=4.64, 2pi=7.07):
      lmax |  dE1: c1       c3    c1+c3       D2       F2 | rho(KF/3L3): c1+c3       F2
         1 |  +0.3110  +0.3948  +0.7058  -0.1160  -1.5222 |          3.660e-01 8.815e-01
         2 |  +0.3928  -0.1458  +0.2470  -0.1074  -1.6354 |          3.650e-01 8.991e-01
         3 |  +0.3465  +0.1690  +0.5155  -0.1069  -1.6367 |          3.821e-01 8.908e-01
         4 |  +0.3514  +0.0524  +0.4038  -0.1067  -1.6373 |          3.798e-01 8.910e-01
         5 |  +0.3245  +0.4826  +0.8071  -0.1071  -1.6365 |          2.031e+00 8.905e-01
         6 |  +0.2199  +0.7618  +0.9817  -0.1071  -1.6365 |          2.243e+01 8.906e-01

    G_2u(000) [MpiL=3] (E0=3.09319, Nk=7, min M_eff*L: 1pi=4.75, 2pi=7.16):
      lmax |  dE1: c1       c3    c1+c3       D2       F2 | rho(KF/3L3): c1+c3       F2
         1 |  -0.0475  +0.3760  +0.3284  -0.0000  +0.0002 |          1.189e-01 1.356e-04
         2 |  -0.0475  +0.3760  +0.3284  -0.0000  +0.0002 |          1.218e-01 2.702e-04
         3 |  +0.0728  -0.4605  -0.3878  -0.0000  +0.0000 |          6.714e-02 7.756e-04
         4 |  +0.0728  -0.4605  -0.3878  -0.0000  +0.0000 |          8.078e-02 7.821e-04
         5 |  +0.0455  -0.3142  -0.2688  -0.0001  +0.0002 |          2.079e+00 1.930e-03
         6 |  +0.0455  -0.3142  -0.2688  -0.0001  +0.0002 |          1.885e+01 7.008e-03

    G_1u(000) [MpiL=4] (E0=3.04807, Nk=7, min M_eff*L: 1pi=4.99, 2pi=8.57):
      lmax |  dE1: c1       c3    c1+c3       D2       F2 | rho(KF/3L3): c1+c3       F2
         1 |  +0.0432  +0.0319  +0.0751  -0.0086  -0.0817 |          3.238e-02 3.730e-02
         2 |  +0.0415  -0.0302  +0.0113  -0.0082  -0.0877 |          3.248e-02 3.814e-02
         3 |  +0.0399  -0.0317  +0.0082  -0.0080  -0.0882 |          3.440e-02 3.776e-02
         4 |  +0.0365  -0.0409  -0.0044  -0.0080  -0.0882 |          3.315e-02 3.777e-02
         5 |  +0.0425  -0.0552  -0.0127  -0.0080  -0.0883 |          4.883e-01 3.775e-02
         6 |  -0.2187  +0.4611  +0.2425  -0.0080  -0.0883 |          5.796e+00 3.775e-02

    G_1u(000) [MpiL=6] (E0=3.02355, Nk=7, min M_eff*L: 1pi=7.15, 2pi=12.65):
      lmax |  dE1: c1       c3    c1+c3       D2       F2 | rho(KF/3L3): c1+c3       F2
         1 |  -0.0018  +0.0020  +0.0001  -0.0000  +0.0001 |          2.243e-02 1.329e-02
         2 |  -0.0016  +0.0059  +0.0044  -0.0000  +0.0001 |          2.208e-02 1.346e-02
         3 |  +0.0000  +0.0040  +0.0041  -0.0000  -0.0000 |          2.220e-02 1.342e-02
         4 |  +0.0001  +0.0040  +0.0041  -0.0000  -0.0000 |          2.216e-02 1.342e-02
         5 |  -0.0005  +0.0049  +0.0043  -0.0000  -0.0000 |          2.211e-02 1.342e-02
         6 |  -0.0007  +0.0051  +0.0044  -0.0000  -0.0000 |          2.212e-02 1.342e-02

    Exact single-spectator asymptotic law check: rho_l / (4l / (e M_eff L))^{2l} (l = 4..8):
      G_1(001)  k=(001) [MpiL=3] (Meff*L=1.92): rho(l=6,7,8)=[1.14e+06, 1.32e+08, 8.41e+10], ratio_to_law=[4.81e-03..2.16e-02]
      G_1u(000) k=(001) [MpiL=3] (Meff*L=4.64): rho(l=6,7,8)=[1.60e+01, 1.94e+03, 3.56e+04], ratio_to_law=[6.67e-03..2.74e-02]
      G_1u(000) k=(001) [MpiL=6] (Meff*L=7.15): rho(l=6,7,8)=[1.77e-02, 5.44e-01, 6.53e+00], ratio_to_law=[7.25e-04..3.30e-03]

  --- 5b. Exact Untruncated Free-Shell 1st-Order Shifts [MeV] at M_pi L = 3 (Zero l-Truncation) ---
    Free-pole normalization certified vs QC3 residue (c_A=100): ratio = 1.002561
    G1g :  c1_f=-0.0750  c3_f=+0.3426  c1c3=+0.2675  D2_f=-0.0781  F2_f=+1.0120
    Hg  :  c1_f=+0.0044  c3_f=+0.1856  c1c3=+0.1901  D2_f=-0.0214  F2_f=+0.3517
    G1u :  c1_f=+0.3889,-0.1008  c3_f=+1.8989,+0.1212  c1c3=+1.9831,+0.3251  D2_f=-0.0000,-0.3194  F2_f=+0.0000,-5.0989
    G2u :  c1_f=+0.0323  c3_f=-0.3057  c1c3=-0.2734  D2_f=+0.0000  F2_f=+0.0000
    Hu  :  c1_f=+0.0689,-0.0044,-0.0170  c3_f=+0.2781,-0.2637,-1.2103  c1c3=+0.2737,-0.2739,-1.1482  D2_f=+0.0000,-0.0000,-0.3194  F2_f=+0.0000,-0.0000,-5.0989

  --- 5c. Converged Exact Nonlinear FV QC3 Shifts for N3LO D2 & F2 (M_pi L = 3 & 4) [MeV] ---
    M_pi L = 3 (L = 20 M_N^-1): l_max = 1, 2, 4, 5 convergence:
    Level            E0 |  D2(l=1)  D2(l=2)  D2(l=4)  D2(l=5) |  F2(l=1)  F2(l=2)  F2(l=4)  F2(l=5) | max_smin
    G_1(001)    3.04300 |  -0.0502  -0.0465  -0.0463  -0.0464 |  -0.3261  -0.3558  -0.3560  -0.3559 | 8.9e-07
    H_u1(000)   3.08345 |  -0.0134  -0.0135  -0.0137  -0.0145 |  -0.2765  -0.2896  -0.2898  -0.2887 | 1.5e-09
    H_u2(000)   3.08478 |  -0.0559  -0.0529  -0.0531  -0.0534 |  -0.6018  -0.6426  -0.6377  -0.6369 | 2.6e-06
    H_g(000)    3.08869 |  -0.0185  -0.0076  -0.0074  -0.0075 |  +0.3371  +0.1309  +0.1295  +0.1296 | 2.3e-06
    G_1g(000)   3.09010 |  -0.0607  -0.0787  -0.0771  -0.0775 |  +0.9911  +1.0971  +1.0892  +1.0903 | 4.4e-09
    G_1u(000)   3.09141 |  -0.1173  -0.1087  -0.1079  -0.1083 |  -1.6694  -1.7831  -1.7909  -1.7911 | 1.9e-09
    G_2u(000)   3.09319 |  -0.0000  -0.0000  -0.0000  -0.0001 |  +0.0002  +0.0002  +0.0000  +0.0002 | 1.9e-08

    Sign-flipped N3LO F_2 = -1/(5 f_pi^4) comparison at converged l_max = 4 (M_pi L = 3):
      G_1(001)   lmax=4: F2=+max:  -0.3560 MeV | F2=-max:  +0.2337 MeV (smin=5.3e-08)
      H_u2(000)  lmax=4: F2=+max:  -0.6377 MeV | F2=-max:  +0.9574 MeV (smin=3.2e-07)
      G_1g(000)  lmax=4: F2=+max:  +1.0892 MeV | F2=-max:  -0.9514 MeV (smin=1.2e-11)
      G_1u(000)  lmax=4: F2=+max:  -1.7909 MeV | F2=-max:  +1.2195 MeV (smin=3.1e-08)

    Cutoff sensitivity (eps_H = 0 vs 1) at converged l_max = 4 for F2 (M_pi L = 3):
      G_1(001)   F2(lmax=4): eps_H=0:  -0.3560 MeV | eps_H=1:  -0.2480 MeV | diff = 0.1080 MeV
      G_1g(000)  F2(lmax=4): eps_H=0:  +1.0892 MeV | eps_H=1:  +1.0892 MeV | diff = 0.0000 MeV
      G_1u(000)  F2(lmax=4): eps_H=0:  -1.7909 MeV | eps_H=1:  -1.7909 MeV | diff = 0.0000 MeV

    M_pi L = 4 (L = 26.67 M_N^-1): Exact Nonlinear D2 & F2 (l_max = 1 vs 4) [MeV]:
      G_1(001)   E0=3.02285 | D2: l=1  -0.0010 -> l=4  -0.0010 | F2: l=1  -0.0057 -> l=4  -0.0060
      G_1g(000)  E0=3.04319 | D2: l=1  -0.0017 -> l=4  -0.0020 | F2: l=1  +0.0166 -> l=4  +0.0175
      G_1u(000)  E0=3.04807 | D2: l=1  -0.0086 -> l=4  -0.0080 | F2: l=1  -0.0802 -> l=4  -0.0865

  --- 5d. Model-Independent Bare (c_{1/2-}, c_{3/2-}) FV-to-IV Map & Revised Precision Targets ---
    G_1u(000) bare slopes (exact in l<=1): dE/dc_A = -8.7671e-05, dE/dc_B = -2.9224e-05 MeV (ratio=3.000000)
    H_u2(000) bare slopes (exact in l<=1): dE/dc_A = +1.20e-21 (==0), dE/dc_B = -1.4504e-05 MeV
    At E*=3.080 M_N (per delta E = 0.5 MeV in G_1u & H_u2): sigma(c_1/2-)=  17109 ->   7.7% | sigma(c_3/2-)=  34473 ->   3.6%
    At E*=3.110 M_N (per delta E = 0.5 MeV in G_1u & H_u2): sigma(c_1/2-)=  17109 ->  32.2% | sigma(c_3/2-)=  34473 ->  32.1%

    Revised Converged (l_max = 4-5) 3-Sigma Lattice Precision Targets at M_pi L = 3:
      N2LO single-pion c1, c3, c1+c3 (M=M_pi): WITHDRAWN in standard Q-form QC3 at M_pi L = 3-4
        (asymptotic barrier l_* = M_eff(q_k^{*2}) L / 4 prevents convergence; plateau opens at M_pi L = 6)
      N3LO F2 max (G_1u(000): +max=-1.7911, -max=+1.2195 MeV): delta E <= 0.597 (+F2) / 0.406 (-F2) MeV
      N3LO F2 max (G_1g(000): +max=+1.0903, -max=-0.9514 MeV): delta E <= 0.363 (+F2) / 0.317 (-F2) MeV
      N3LO F2 max (H_u2(000): +max=-0.6369, -max=+0.9574 MeV): delta E <= 0.212 (+F2) / 0.319 (-F2) MeV
      N3LO F2 max (G_1(001): +max=-0.3559, -max=+0.2337 MeV): delta E <= 0.119 (+F2) / 0.078 (-F2) MeV (30% cutoff shift)
  [Module 5 elapsed: 73.9 s]

================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 161.47 s.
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
7. **V. Cirigliano, M. Dawid, W. Dekens, and S. Reddy**, *A New Class of Three Nucleon Forces and their Implications*, Phys. Rev. Lett. **135** (2025) 022501, `arXiv:2411.00097`, https://arxiv.org/abs/2411.00097
8. **S. Dietz, H.-W. Hammer, S. König, and A. Schwenk**, *Three-body resonances in pionless effective field theory*, Phys. Rev. C **105** (2022) 064002, `arXiv:2109.11356`, https://arxiv.org/abs/2109.11356
9. **R. Bubna, F. Müller, and A. Rusetsky**, *Finite-volume energy shift of the three-nucleon ground state*, Phys. Rev. D **108** (2023) 014518, `arXiv:2304.13635`, https://arxiv.org/abs/2304.13635
10. **Physics Commons Issue `#11266`** (`[PC-5311]`, accepted 2026-12-28, X. Huang), https://github.com/OpenRSI-Foundation/physics-commons/issues/11266
11. **Physics Commons Issue `#8586`** (`[PC-6686]`, accepted 2026-12-27, Y. Chen), https://github.com/OpenRSI-Foundation/physics-commons/issues/8586
12. **Physics Commons Issue `#8481`** (`[PC-6687]`, accepted 2026-12-27, Y. Chen), https://github.com/OpenRSI-Foundation/physics-commons/issues/8481
13. **Physics Commons Issue `#11801`** (`[PC-5311]`, previous submission under revision), https://github.com/OpenRSI-Foundation/physics-commons/issues/11801

## Comparison with known results

- **Accepted submission `#11266` (`[PC-5311]`, opened before `#11801`)**:
  - `#11266` first discovered the missing overall $1/L^3$ factor in `arXiv:2512.24508v2` Eq. (2.2) & Figs. 5–6 and first proved the exact $F_1 = F_2$ degeneracy for $n_P^2 = 3, 5$ via antiunitary $\mathcal{P}\mathcal{T}$ symmetry, alongside reproducing 40/40 Tables 15–21 levels and computing bare $(c_A, c_B)$ Fisher budgets.
  - **Independent confirmation**: Module 2 independently confirms both findings (`1.002580 -> 1.000171` vs `8000, 64000, 512000`; `|spec(F1)-spec(F2)| <= 1.78e-15`).
  - **New beyond `#11266`**: Extends finite-volume QC3 to pair $\ell_{\max} = 6$ (with single-spectator checks to $\ell = 8$), proves the exact asymptotic divergence barrier $\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$ for single-pion-exchange 3NFs in $Q$-form QC3 at $M_\pi L = 3\text{–}4$ (while proving convergence on the $M_\pi L = 6$ plateau and for two-pion-cut $D_2, F_2$ at $M_\pi L = 3\text{–}4$), and couples FV QC3 to $\ell_{\max} = 5$ converged relativistic RFT integral equations.

- **Concurrent accepted submission `#8586` (`[PC-6686]`)**:
  - `#8586` presented the first numerical solver for the infinite-volume relativistic $3n$ RFT integral equations at $\bm P = \bm 0, \ell \le 1$ with quadratic $\mathcal{K}_{\mathrm{df},3}$, validated by independent continuum on-shell three-body unitarity, and observed numerically that quadratic $\mathcal{K}_{\mathrm{df},3}$ is rank 1 via $3c_A+c_B$ ($1/2^-$) and $c_B$ ($3/2^-$).
  - **Independent confirmation**: Modules 3–4 independently confirm the relativistic $3n$ integral equations (continuum on-shell unitarity `2.216e-2` at $\epsilon = 5\times 10^{-4}$) and the quadratic rank-1 structure.
  - **New beyond `#8586`**: Proves analytically why quadratic $\mathcal{K}_{\mathrm{df},3}$ retains global rank 1 under Wigner rotations, benchmarks against NR STM (`2109.11356`) to `4.17e-5`, determines threshold binding onset $c_{\rm bind} = +2.78\times 10^9$, extends the non-separable $\mathcal{T}$-equation to converged pair $\ell_{\max} = 5$ (with $\mathcal{M}_2$ in $\ell_2 \le 1$) for momentum-dependent chiral 3NFs ($c_1, c_3, c_1+c_3, D_2, F_2$) across $J^P = \frac12^\pm, \frac32^\pm$ (revealing the Pauli-driven `24.49%–32.88%` physical antisymmetrized $1/2^+$ $c_1+c_3$ shift and the `+42%` to `+81%` higher-pair-wave enhancements in $3/2^\pm$), and proves the $t$-channel subthreshold-loop obstruction (`25.09%` / `19.96%` at $T = 94\text{ keV}$).

- **Concurrent accepted submission `#8481` (`[PC-6687]`)**:
  - `#8481` derived the tree-level irreducible N$^2$LO $c_1$ matching ($c_A^{(c_1)} = -4.93\times 10^4$ at $c_1 = -0.74\text{ GeV}^{-1}, g_A = 1.29$), quantified the breakdown scale of quadratic $c_1$ ($p_{\rm rms}/M_\pi = 0.129/0.188$), and demonstrated that iterated $2N$ subtraction residuals dominate $(c_A, c_B)$ ($c_B \sim 10^5\text{–}10^9$, 1-loop $c_A \sim 10^6$).
  - **Independent confirmation**: Module 1 confirms $c_A^{(c_1)} = 4 g_A^2 c_1 M_N^5 / f_\pi^4 = -52{,}990.0$ and the $p_{\rm eq}/M_\pi = 0.123$ operator breakdown scale, adopting `#8481`'s scope restriction explicitly.
  - **New beyond `#8481`**: Derives the exact integer matching of all 13 N$^4$LO contacts ($E_1\dots E_{13}$, `1102.4799`), derives the threshold matching and convergence window of N$^3$LO $D_2, F_2$ (`2411.00097`), and propagates full momentum-dependent $c_1, c_3, D_2, F_2$ through converged $\ell_{\max} = 5$ RFT integral equations and $\ell_{\max} = 1\text{–}6$ FV QC3.

- **Published literature (`2512.24508v2`, `2601.04147v2`, `2303.10219`, `1106.2276`, `2109.11356`, `2304.13635`)**:
  - Reproduces `2512.24508v2` Table 15 ($H_u = 3.083448, 3.084781$; $G_{1u} = 3.091406$) and Table 16 ($G_1(001) = 3.043002$).
  - Realizes the mixed-cutoff option noted in `2303.10219` Sec. 4.1 ($\ell_{\max}^{(2N)} = 1 < \ell_{\max}^{(3\mathrm{NF})}$) and answers the outlook of `2512.24508v2` Sec. 6 by demonstrating that (a) infinite-volume amplitudes converge cleanly by $\ell_{\max} = 5$ for both single-pion and two-pion-cut 3NFs, whereas (b) finite-volume $Q$-form QC3 hits an asymptotic divergence barrier at $\ell_* = M_{\rm eff}(q_k^{*2}) L / 4$—yielding converged nonlinear $3\sigma$ targets at $M_\pi L = 3$ for two-pion-cut maximal $|F_2|$ ($\delta E \le 0.597\,(+F_2)\;/\;0.406\,(-F_2)\text{ MeV}$ in $G_{1u}$, $0.363\;/\;0.317\text{ MeV}$ in $G_{1g}$, $0.212\;/\;0.319\text{ MeV}$ in $H_{u2}$, updating `2601.04147v2` Sec. 3.5's $\sim 5\text{ MeV}$ estimate) while proving that single-pion-exchange 3NFs require either $M_\pi L \ge 6$ or a left-hand-cut-extended FV formalism.
  - Extends `2109.11356` to relativistic kinematics, coupled $^3P_J$ channels, and converged $\ell_{\max} = 5$ chiral 3NFs, complementing heavy-pion $I = 1/2$ HAL QCD (`1106.2276`) and perturbative NREFT (`2304.13635`).
