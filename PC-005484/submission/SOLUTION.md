## Result

We address **PC-005484** (*Thermodynamic-limit persistence of coexisting $d$-wave pairing and stripe order at strong coupling $U/t = 10, 15$ and $\delta = 1/6$ hole doping in the pure $t'=0$ square-lattice Hubbard model*, posed from `arXiv:2511.07566`) with a **partial methodological, analytical, and exact-benchmark result**. We strictly separate what is **mathematically proved** from what our **high-statistics CP-AFQMC+BP diagnostic audit shows to be inconclusive** at fixed trial state and $\tau_{\text{bp}} = 1.0$:

### A. Proved Analytical Results and Exact Finite-Cluster Benchmarks

1. **Proposition 1a (Exact $\delta = 0$ Mott-Limit Null Benchmark for $C_p(\mathbf{x})$ and $F_{\text{mix}}(\mathbf{k})$):** For any $S^z$-conserving, translation-, $C_4$-, and spin-flip-invariant state in the singly occupied Mott subspace ($\delta = 0$, zero holes, zero double occupancy, zero superconductivity) on an $L_x \times L_y$ torus ($L_x, L_y \ge 3$), the connected $d$-wave pair correlation $C_p(\mathbf{x})$ and momentum-space mixed estimator $F_{\text{mix}}(\mathbf{k})$ defined in `arXiv:2511.07566` are **non-vanishing** and given identically by
   $$C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle, \qquad C_p(\pm\hat x) = C_p(\pm\hat y) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle, \qquad C_p(|\mathbf{x}|>1) \equiv 0,$$
   $$\bar C_p = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{4N}, \qquad c_m(\mathbf{k}) = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}\,g_{\mathbf{k}}, \qquad F_{\text{mix}}(\mathbf{k}) = 2\sqrt{\frac{-\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}}\,g_{\mathbf{k}},$$
   with $g_{\mathbf{k}} = \frac{1}{2}(\cos k_x - \cos k_y)$, and $\mathrm{SU}(2)$ invariance at $\delta = 0$ enforces $C_p(\mathbf{0})/(4C_p(\hat x)) = 1/2$. Substituting the 2D $\mathrm{SU}(2)$ Heisenberg value $\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = -0.3346$ on $12\times 12$ ($N=144$) yields $C_p(\mathbf{0}) = 0.02788$, $C_p(1) = 0.01394$, $\bar C_p = 5.809\times 10^{-4}$, $|F_{\text{mix}}(\pi,0)| = 0.0964$, and $|F_{\text{mix}}(5\pi/6,0)| = 0.0899$. This $\delta = 0$ magnitude comparison demonstrates that an $O(0.09\text{--}0.10)$ $d$-wave amplitude in single-size $12\times 12$ $F_{\text{mix}}(\mathbf{k})$ (comparable to `arXiv:2511.07566v1` Fig. 3f at $U/t=15$, $\approx 0.097\text{--}0.099$) is **not specific to superconductivity**; however, because Proposition 1a assumes $\delta = 0$, it does **not** determine the physical origin of the $\delta = 1/6$ signal.

2. **Proposition 1b (Exact Finite-Doping Decomposition of $C_p(\mathbf{0}), C_p(\hat x)$, Star-Orbital Identity, and Universal Ceiling at Arbitrary $\delta$):** Introducing the canonical normalized $d$-wave star fermion $\hat f_{\mathbf{x},\sigma} \equiv \frac{1}{2}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)\,\hat c_{\mathbf{x}+\boldsymbol\delta,\sigma}$ ($\{\hat f_{\mathbf{x},\sigma}, \hat f^\dagger_{\mathbf{x},\sigma'}\} = \delta_{\sigma\sigma'}$, orthogonal to $\mathbf{x}$) gives $\hat d(\mathbf{x}) = \frac{1}{2}\hat c_{\mathbf{x},\uparrow}\hat f_{\mathbf{x},\downarrow}$. For **any** translation-, $C_4$-, and spin-flip-invariant state at arbitrary electron density $n = 1 - \delta$ and arbitrary $U$:
   $$C_p(\mathbf{0}) = \frac{1}{4}\operatorname{Cov}\!\left(\hat n_{\mathbf{0},\uparrow},\,\hat n^{(f)}_{\mathbf{0},\downarrow}\right) = \frac{1}{16}\operatorname{Cov}\!\left(\hat n_{\mathbf{0}},\,\hat N^{(f)}_{\mathbf{0}}\right) - \frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^{z,(f)}_{\mathbf{0}}\rangle, \qquad |C_p(\mathbf{0})| \le \frac{n}{8}\left(1 - \frac{n}{2}\right),$$
   which at $\delta = 1/6$ ($n = 5/6$) yields the exact universal ceiling $|C_p(\mathbf{0})| \le 35/576 = 0.060764$, **equally saturated by a strictly $\mathrm{SU}(2)$-invariant local two-orbital reduced state** ($\frac{5}{6}|(1,1)_S\rangle\langle(1,1)_S| + \frac{1}{6}|0,0\rangle\langle 0,0|$; neighboring star orbitals $\hat f_{\mathbf{x}}$ overlap across the lattice, so this is a local two-orbital ceiling rather than a simultaneous global product state). Expanding in real space yields the exact finite-doping decomposition
   $$C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle + \frac{1}{16}C_c(\hat x) + T_3(\mathbf{0}), \qquad C_p(\hat x) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle + T_{\text{hop}}(\hat x),$$
   showing explicitly why the $\delta = 0$ $\mathrm{SU}(2)$ ratio $C_p(\mathbf{0})/(4C_p(\hat x)) = 1/2$ **does not hold at finite doping $\delta = 1/6$**. On exact $3\times 4$ $\mathrm{SU}(2)$-singlet ground states ($\langle S^+_{\mathbf{0}} S^-_{\hat x}\rangle / (2\langle S^z_{\mathbf{0}} S^z_{\hat x}\rangle) = 1.00000$), $C_p(0)/(4C_p(1)) = 0.401$ ($U=4$), $0.356$ ($U=10$), and $0.363$ ($U=15$), while explicit strictly $\mathrm{SU}(2)$-invariant $3\times 4$ Gutzwiller-projected Fermi seas at $\delta=1/6$ give $C_p(0)/(4C_p(1)) = +0.705 > 1/2$ (at $g=0.5$, with both $C_p(0), C_p(1) > 0$) and $+6.137$ (with nearest-neighbor density Jastrow $v=+1.0$, where both $C_p(0), C_p(1) < 0$). Consequently, $C_p(0)/(4C_p(1))$ alone **cannot** diagnose $\mathrm{SU}(2)$ symmetry breaking at $\delta = 1/6$.

3. **Proposition 2 (Exact Symmetry-Projected Unpaired Filled-Stripe Contamination at $\delta = 1/6$):** Applying the $T\times C_4\times \mathbb{Z}_2^{\text{spin}}$ symmetrization and symmetry-averaged one-body subtraction of `arXiv:2511.07566` to an **unpaired, gapped insulating** filled $\lambda_c=6, \lambda_s=12$ Hartree-Fock stripe at $\delta = 1/6$ (strictly zero anomalous pairing, $\lim_{N\to\infty}\bar C_p = 0$) leaves two strictly positive-$d$-wave short-range terms in $M_{\mathbf{k}\mathbf{k}'}$: a nematic $C_4$-variance diagonal term $\frac{1}{4}\delta_{\mathbf{k},\mathbf{k}'}(n^{(x)}_{\mathbf{k}} - n^{(y)}_{\mathbf{k}})^2 \ge 0$ and Umklapp SDW off-diagonal terms at $\mathbf{k}' = \mathbf{k} + m R\mathbf{Q}_s$. Verified on $L = 12 \to 24$ ($N = 144 \to 576$), these produce exact $1/N$ scaling of $\bar C_p$ ($N\bar C_p = 0.04777$ at $U=10$, $0.04941$ at $U=15$), exact $1/\sqrt{N}$ decay of $|F_{\text{mix}}(5\pi/6,0)| = 0.0778 \to 0.0389$ ($U=10$) and $0.0751 \to 0.0376$ ($U=15$), an $O(1)$ leading eigenvalue $\lambda_0(M) = 0.2121\text{--}0.2211$, and $>99.5\%$ of $\bar C_p$ within $|\mathbf{x}| \le 3$. This proves that an unpaired $\delta = 1/6$ filled stripe generates $O(0.075\text{--}0.078)$ finite-size $F_{\text{mix}}$ peaks with zero ODLRO (without implying that correlated NQS states lack pairing).

4. **Proposition 3 (Exact Short-Range-Subtracted Momentum Estimator $c_m^{>R}(\mathbf{k})$ and Conditional All-Distance Crossover Scale $N_*$):**
   - **Exact sum rule (unconditional):** We construct the real-space masked momentum estimator $c_m^{>R}(\mathbf{k})$ satisfying $\frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m^{>R}(\mathbf{k}) = \frac{1}{N}\sum_{|\mathbf{x}|>R} C_p(\mathbf{x}) \equiv \bar C_p^{>R}$ identically (verified to $3.47\times 10^{-18}$), isolating the $|\mathbf{x}|>R$ momentum profile free of $|\mathbf{x}|\le R$ contamination.
   - **Conditional crossover scale $N_*$ for the all-distance average $\bar C_p$:** Under the **modeling assumption** of a size-independent integrated short-range excess $\chi_{\text{SR}} = \sum_{\mathbf{x}}(C_p(\mathbf{x}) - \Delta_d^2) > 0$, the all-distance average $\bar C_p(N) = \Delta_d^2 + \chi_{\text{SR}}/N$ crosses over from short-range to ODLRO dominance at $N_* = \chi_{\text{SR}}/\Delta_d^2$. For `arXiv:2511.07566v2` Fig. 4b at $U/t=10$ ($N=144$), the plotted positive $|\mathbf{x}|\le 2$ entries ($C_p(0) = 0.05387$, $C_p(1) = 0.00421$, $C_p(2) = 0.000804$, noting $C_p(\sqrt{2}) \le 0$ is omitted on the log scale) minus $9\Delta_d^2$ sum to $0.07328$; paired with $\Delta_d^2 = 7.20\times 10^{-5}$, this gives an illustrative scale $N_* \sim 1018$ ($L_* \sim 31.9$; short-range share of all-distance $\bar C_p$ $\sim 87.6\%$ on $N=144$ and $\sim 77.9\%$ on $N=288$) **conditional on** both size-independence of $\chi_{\text{SR}}$ and negligible negative cancellation from unplotted distances. Crucially, this scale applies **only to the all-distance average $\bar C_p$ and unmasked $F_{\text{mix}}(\mathbf{k})$** (as in `2511.07566v1` Fig. 3f and `v2` Fig. 8), **not** to the $|\mathbf{x}|>3$ real-space tail average $\bar C_p(|\mathbf{x}|>3)$ that `arXiv:2511.07566v2` Fig. 4b and Table VI use to detect long-range order.

5. **Exact $3\times 4$ Diagonalization ($\delta=1/6$, $U/t=4,10,15$) and Exact Anderson Lower Bounds:** Exact $3\times 4$ ED ($N=12, M=5$) confirms Proposition 1b to $\le 3.47\times 10^{-17}$ (showing $>98\%$ of $C_p(0)$ arises from the star-orbital spin correlation $-\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^{z,(f)}_{\mathbf{0}}\rangle$) and exhibits a monotonic rise in $|\mathbf{x}|\le 1$ concentration of $\bar C_p$: $76.5\%$ ($U=4$) $\to 86.4\%$ ($U=10$) $\to 90.1\%$ ($U=15$). Exact Anderson tiling bounds give $e_0(U=10, n=5/6) \ge -1.136838$ and $e_0(U=15, n=5/6) \ge -0.985737$ ($3\times 2$ cluster).

### B. Exact Algorithmic Theorems and Inconclusiveness Audit of Fixed-Trial CP-AFQMC+BP

1. **Exact Algorithmic Stabilization and Acceleration (Proved & Machine-Precision Verified):**
   - **$c_u$-free Nambu-Slater QR Back-Propagation Theorem:** Dropping $c_u = e^{-\Delta\tau U/2}$ in Nambu-Slater back-propagation preserves all physical observables $(G_\uparrow, G_\downarrow, P_{lk}Q_{ij})$ identically (`err = 7.77e-16`) while reducing $\mathrm{cond}(\mathrm{ov}_N)$ at $U=15, \tau_{\text{bp}}=1.0$ from $3.76\times 10^4 \to 3.40$.
   - **Exact Submatrix (Delayed-Update) Nambu-AGP & UHF HS Propagation:** Exploiting $B\times B$ (UHF) and 4-block $2B\times 2B$ Nambu (AGP) Green's submatrix updates with Level-3 BLAS block updates reproduces site-by-site HS sweeps with zero bit mismatches (`UHF err = 1.67e-16`, `AGP err = 2.28e-13`), enabling much larger walker populations and more BP blocks in pure NumPy.

2. **Honest Verdict for Part B — Fixed-Trial CP-AFQMC+BP at $\tau_{\text{bp}} = 1.0$ is INCONCLUSIVE for PC-005484:**
   Testing our stabilized CP-AFQMC+BP algorithm across exact $3\times 4$ ED (`Nw=96, 12 blk`), commensurate $12\times 6$ (`Nw=128, 10 blks/seed`, 2 independent seeds = `256` walkers, `20` blocks), and $12\times 12$ (`Nw=48, 6 blks/seed`, with $U=4$ positive pairing control) reveals **four quantitative obstructions** showing that fixed-trial CP-AFQMC+BP at $\tau_{\text{bp}} = 1.0$ **cannot** settle thermodynamic-limit coexistence at $U/t = 10$ or $U/t = 15$:
   - **Severe trial-state bias on stripe Bragg weights:** At $U/t = 10$ and $U/t = 15$, broken-symmetry stripe trials and uniform trials disagree by **$1.5\text{--}2.1\times$ on $12\times 6$** (`Stripe` $C_s^{\mathrm{SU}(2)} = 0.01136(48), 0.00964(62)$ vs `FreeFerm` $0.00646(63)$ and `dBCS` $0.00599(39)$ at $U=10$; `Stripe` $0.01317(85)$ vs `FreeFerm` $0.00617(81)$ and `dBCS` $0.00825(175)$ at $U=15$) and by **$3.2\text{--}3.7\times$ on $12\times 12$** (`Stripe` $0.01102(88)$ vs `dBCS` $0.00294(55)$ at $U=10$; `Stripe` $0.01372(156)$ vs `dBCS` $0.00435(111)$ at $U=15$).
   - **Severe back-propagation ancestor collapse:** Tracking unique surviving ancestors at $s = 0$ shows only $30.8\text{--}37.8$ of $128$ walkers survive on $12\times 6$ at $U=10$ ($24.3\text{--}27.8$ at $U=15$) and only $6.0\text{--}10.7$ of $48$ survive on $12\times 12$ (versus $20.8$ at $U=4$).
   - **Pairing-tail uncertainties and seed/trial spread exceed the target $O(10^{-4})$ signal:** While the $U/t = 4$ control cleanly detects strong pairing (`tail>3 = +5.86(23)e-4`, `anom>3 = +5.26(17)e-4` on $12\times 12$), at $U/t = 10$ on $12\times 6$ (`Nw=128, 10 blks/sd`) `Stripe+dBCS` yields positive tails across both independent seeds (`+1.60(64)e-4` and `+0.91(67)e-4`) and `dBCS` gives `+3.85(2.40)e-4`, while on $12\times 12$ `Stripe+dBCS` gives `+0.14(22)e-4` and `dBCS` gives `+1.35(1.45)e-4`; at $U/t = 15$, uncertainties reach $\pm 0.5\text{--}7.5\times 10^{-4}$. These runs therefore **neither rule out nor establish** an $O(10^{-4})$ condensate (such as `arXiv:2511.07566v2`'s $0.72(3)\times 10^{-4}$ plateau at $U=10$).
   - **Measurable strong-coupling constrained-path bias already on $3\times 4$:** At `Nw=96, 12 blocks`, AGP-dBCS CP-AFQMC+BP matches exact $3\times 4$ ED at $U=4$ (`barCp = 0.00218(12)` vs `0.00211`) and $U=10$ (`0.00432(61)` vs `0.00469`), yet underestimates exact $\bar C_p$ by $\sim 40\%$ at $U/t = 15$ (`0.00310(45)` vs `0.00513`) despite matching $E/N$ to $0.8\%$ and $D$ to $<0.001$.
   - **Direct $12\times 12$ symmetry-restoration audit (Part 4C):** Independently of the thermodynamic-limit verdict, applying `arXiv:2511.07566`'s symmetry-averaged disconnected subtraction $D_0^{\text{sym}}$ to broken-symmetry $12\times 12$ stripe Green's functions inflates $C_p(0)$ by $3.8\text{--}7.9\times$ (`0.0018 -> 0.0143` on `U10_Stripe`; `0.0046 -> 0.0178` on `U10_Str+dBCS`; `0.0055 -> 0.0259` on `U15_Stripe`; `0.0054 -> 0.0205` on `U15_Str+dBCS`), placing $79.8\text{--}117.5\%$ of $\bar C_p^{\text{sym}}$ in $|\mathbf{x}|\le 3$ (versus $32.5\%$ at $U=4$) and illustrating noise amplification in $F_{\text{mix}}^{>3}$ when $\bar C_p^{>3}$ fluctuates near zero. *(Finite-sample caveat: at `Nw = 48, 6 blocks`, statistical variance in the unaveraged $\hat G_\sigma$ also contributes a $\sim 28\text{--}29\%$ upward shift between $C_p^{\text{sym}}(0)$ and $C_p^{\text{broken}}(0)$, visible on the uniform `dBCS` control `0.0095 -> 0.0123` at $U=10$ and `0.0083 -> 0.0106` at $U=15$; the $3.8\text{--}7.9\times$ inflation on stripe trials is well above this finite-sample floor and reflects Proposition 2's stripe symmetry-restoration variance.)*

## Claim

partial result

## Which open part

PC-005484 asks whether, in the $T=0$ 2D thermodynamic limit of the pure $t'=0$ Hubbard model at $\delta = 1/6$, stripe order and zero-momentum $d_{x^2-y^2}$ singlet pairing are simultaneously long ranged at $U/t = 10$ and/or $U/t = 15$, directly motivated by `arXiv:2511.07566`.

**What is established by this work:**
1. **Exact short-range pair-correlation identities and contamination benchmarks (Propositions 1a, 1b, 2, 3):**
   - Exact $\delta = 0$ Mott-limit null benchmark (Proposition 1a) proving that an $O(0.09\text{--}0.10)$ $d$-wave amplitude in single-size $12\times 12$ $F_{\text{mix}}(\mathbf{k})$ is not specific to superconductivity.
   - Exact finite-doping operator decomposition and star-orbital covariance identity at arbitrary $\delta$ (Proposition 1b), proving the universal and $\mathrm{SU}(2)$-achievable ceiling $|C_p(\mathbf{0})| \le 35/576 = 0.060764$ at $\delta = 1/6$ and demonstrating explicitly why $C_p(0)/(4C_p(1))$ cannot diagnose $\mathrm{SU}(2)$ breaking at $\delta = 1/6$.
   - Exact $\delta = 1/6$ symmetry-projected unpaired filled-stripe contamination theorem (Proposition 2), proving exact $1/N$ scaling of $\bar C_p$, exact $1/\sqrt{N}$ scaling of $F_{\text{mix}}$, $O(1)$ $\lambda_0(M)$, and $>99.5\%$ concentration in $|\mathbf{x}|\le 3$ without ODLRO.
   - Exact short-range-subtracted momentum estimator $c_m^{>R}(\mathbf{k})$ satisfying an unconditional sum rule isolating $|\mathbf{x}|>R$ from $|\mathbf{x}|\le R$ (Proposition 3), together with the conditional all-distance crossover scale $N_* = \chi_{\text{SR}}/\Delta_d^2$ governing $\bar C_p$ and unmasked $F_{\text{mix}}(\mathbf{k})$ (distinct from the $|\mathbf{x}|>3$ real-space tail).
2. **Exact finite-cluster benchmarks and stabilized CP-AFQMC+BP methodological audit:** Exact Anderson thermodynamic-limit energy lower bounds ($2\times 2, 3\times 2$), exact $3\times 4$ ED benchmarks at $\delta=1/6, U/t=4,10,15$, exact $c_u$-free Nambu-Slater QR BP and Submatrix delayed-update HS theorems, and a quantitative multi-trial, multi-seed, ancestor-survival audit showing that fixed-trial CP-AFQMC+BP at $\tau_{\text{bp}} = 1.0$ is **inconclusive** for resolving coexistence at $U/t = 10, 15$.

**What remains open:**
The primary computational question of PC-005484 — whether stripe order and $d_{x^2-y^2}$ singlet ODLRO coexist in the $T=0$ 2D thermodynamic limit at $U/t = 10$ and/or $U/t = 15$ (in particular, distinguishing $\Delta_d^2 = 0$ from an ultra-weak $\Delta_d^2 \sim 7\times 10^{-5}$ condensate alongside filled stripes) — remains open. Resolving it numerically will require bias-controlled, self-consistent or multi-method calculations achieving sub-$10^{-3}t$ energy resolution and sub-$10^{-5}$ pairing-tail precision on large clusters without fixed-trial bias or ancestor collapse.

## Derivation

### Model and Exact Observable Definitions (Matching `arXiv:2511.07566`)

Consider the spin-$1/2$ repulsive Hubbard Hamiltonian on an $L_x \times L_y$ periodic square lattice ($N = L_x L_y$ sites, $t=1$, $t'=0$) at hole doping $\delta = 1/6$ ($N_\uparrow = N_\downarrow = M = 5N/12$, total electron density $n = 5/6$):
$$\hat H = -\sum_{\langle \mathbf{x},\mathbf{x}'\rangle,\sigma} \hat c^\dagger_{\mathbf{x},\sigma}\hat c_{\mathbf{x}',\sigma} + U\sum_{\mathbf{x}} \hat n_{\mathbf{x},\uparrow}\hat n_{\mathbf{x},\downarrow}.$$

We adopt the **exact** observable definitions of `arXiv:2511.07566`:
1. **Bragg-normalized spin and charge structure factors:**
   $$C_s(\mathbf{k}) = \frac{1}{N^2}\sum_{\mathbf{x},\mathbf{x}'} e^{i\mathbf{k}\cdot(\mathbf{x}-\mathbf{x}')} \left(\langle \hat S^z_{\mathbf{x}}\hat S^z_{\mathbf{x}'}\rangle - \langle \hat S^z_{\mathbf{x}}\rangle\langle \hat S^z_{\mathbf{x}'}\rangle\right), \qquad C_c(\mathbf{k}) = \frac{1}{N^2}\sum_{\mathbf{x},\mathbf{x}'} e^{i\mathbf{k}\cdot(\mathbf{x}-\mathbf{x}')} \left(\langle \hat n_{\mathbf{x}}\hat n_{\mathbf{x}'}\rangle - n^2\right).$$
   In broken-symmetry CP-AFQMC, we report the rotationally averaged single-component weight $C_s^{\mathrm{SU}(2)}(\mathbf{k}_s) = \frac{1}{3N^2}\sum_{\mathbf{x},\mathbf{x}'} e^{i\mathbf{k}_s\cdot(\mathbf{x}-\mathbf{x}')}\langle \mathbf{S}_{\mathbf{x}}\cdot\mathbf{S}_{\mathbf{x}'}\rangle$ at $\mathbf{k}_s = (5\pi/6, \pi)$ and $\mathbf{k}_c = (\pi/3, 0)$ for filled $\lambda_c=6, \lambda_s=12$ stripes.
2. **Connected $d$-wave pair correlation function and momentum-space mixed estimator:**
   $$\hat d(\mathbf{x}) = \frac{1}{4}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)\,\hat c_{\mathbf{x},\uparrow}\hat c_{\mathbf{x}+\boldsymbol\delta,\downarrow}, \qquad s(\pm\hat x)=+1,\ s(\pm\hat y)=-1,$$
   $$C_p(\mathbf{x}) = \frac{1}{N}\sum_{\mathbf{x}'}\left[\langle \hat d^\dagger(\mathbf{x}+\mathbf{x}')\hat d(\mathbf{x}')\rangle - D_0(\mathbf{x}+\mathbf{x}',\mathbf{x}')\right],$$
   $$D_0(\mathbf{x},\mathbf{x}') = \frac{1}{16}\langle \hat c^\dagger_{\mathbf{x},\uparrow}\hat c_{\mathbf{x}',\uparrow}\rangle \sum_{\boldsymbol\delta,\boldsymbol\delta'} s(\boldsymbol\delta)s(\boldsymbol\delta')\langle \hat c^\dagger_{\mathbf{x}+\boldsymbol\delta,\downarrow}\hat c_{\mathbf{x}'+\boldsymbol\delta',\downarrow}\rangle.$$
   With $\bar d = \frac{1}{N}\sum_{\mathbf{x}} \hat d(\mathbf{x}) = \frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} \hat b_{\mathbf{k}}$, $\hat b_{\mathbf{k}} = \hat c_{\mathbf{k},\uparrow}\hat c_{-\mathbf{k},\downarrow}$, and $g_{\mathbf{k}} = \frac{1}{2}(\cos k_x - \cos k_y)$, the all-distance average pair weight is
   $$\bar C_p \equiv \frac{1}{N}\sum_{\mathbf{x}} C_p(\mathbf{x}) = \frac{1}{N^2}\sum_{\mathbf{k},\mathbf{k}'} g_{\mathbf{k}} M_{\mathbf{k}\mathbf{k}'} g_{\mathbf{k}'} = \frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m(\mathbf{k}),$$
   where $M_{\mathbf{k}\mathbf{k}'} = \langle \hat b^\dagger_{\mathbf{k}}\hat b_{\mathbf{k}'}\rangle - \delta_{\mathbf{k},\mathbf{k}'}\langle \hat n_{\mathbf{k},\uparrow}\rangle\langle \hat n_{-\mathbf{k},\downarrow}\rangle$, $c_m(\mathbf{k}) = \frac{1}{N}\sum_{\mathbf{k}'} M_{\mathbf{k}\mathbf{k}'} g_{\mathbf{k}'}$, and $F_{\text{mix}}(\mathbf{k}) = c_m(\mathbf{k})/\sqrt{\bar C_p}$.

---

### Proposition 1a: Exact $\delta = 0$ Mott-Limit Null Benchmark

**Proposition 1a.** *Let $|\Psi\rangle$ be any translation-, $C_4$-, and spin-flip-invariant ($S^z_{\text{tot}} = 0$) state in the singly occupied Mott subspace ($\hat n_{i\uparrow} + \hat n_{i\downarrow} = 1$ on every site $i$, i.e., $\delta = 0$, zero double occupancy, zero ODLRO) on an $L_x \times L_y$ torus ($L_x, L_y \ge 3$). Then:*
1. $C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle$, $C_p(\pm\hat x) = C_p(\pm\hat y) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle$, and $C_p(\mathbf{x}) \equiv 0$ for all $|\mathbf{x}| > 1$.
2. $\bar C_p = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{4N}$, $c_m(\mathbf{k}) = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}\,g_{\mathbf{k}}$, and $F_{\text{mix}}(\mathbf{k}) = 2\sqrt{\frac{-\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}}\,g_{\mathbf{k}}$.
3. *Under $\mathrm{SU}(2)$ invariance at $\delta = 0$, $C_p(\mathbf{0})/(4C_p(\hat x)) = \langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle/\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle = 1/2$.*

**Proof.** In the singly occupied subspace, creating a hole or doublon maps $|\Psi\rangle$ into an orthogonal subspace, so $\langle \hat c^\dagger_{i\sigma}\hat c_{j\sigma}\rangle = \frac{1}{2}\delta_{ij}$ and $D_0(\mathbf{x},\mathbf{x}') = \frac{1}{16}\delta_{\mathbf{x},\mathbf{x}'}$. In $\langle \hat d^\dagger(\mathbf{x})\hat d(\mathbf{x}')\rangle$, single occupancy forces $\{\mathbf{x}, \mathbf{x}+\boldsymbol\delta\} = \{\mathbf{x}', \mathbf{x}'+\boldsymbol\delta'\}$, leaving exactly two non-vanishing cases:
- **On-site ($\mathbf{x}' = \mathbf{x}, \boldsymbol\delta' = \boldsymbol\delta$):** $\hat n_{\mathbf{x},\uparrow}\hat n_{\mathbf{x}+\boldsymbol\delta,\downarrow} = (\frac{1}{2}+\hat S^z_{\mathbf{x}})(\frac{1}{2}-\hat S^z_{\mathbf{x}+\boldsymbol\delta})$. Summing over the 4 neighbors using $C_4$ symmetry and $\langle \hat S^z_i\rangle = 0$ and subtracting $D_0(\mathbf{0},\mathbf{0}) = \frac{1}{16}$ yields $C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle$.
- **Nearest neighbor ($\mathbf{x}' = \mathbf{x}+\boldsymbol\delta, \boldsymbol\delta' = -\boldsymbol\delta$):** $s(\boldsymbol\delta)s(-\boldsymbol\delta) = +1$, and for $i \neq j$, $\hat c^\dagger_{j\downarrow}\hat c^\dagger_{i\uparrow}\hat c_{j\uparrow}\hat c_{i\downarrow} = -\hat S^+_i\hat S^-_j$, giving $C_p(\pm\hat x) = C_p(\pm\hat y) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle$.
- **Distances $|\mathbf{x}-\mathbf{x}'| > 1$:** $\{\mathbf{x}, \mathbf{x}+\boldsymbol\delta\} \neq \{\mathbf{x}', \mathbf{x}'+\boldsymbol\delta'\}$, hence $C_p(\mathbf{x}) \equiv 0$.

Summing over $\mathbf{x}$ gives $\bar C_p = -\frac{1}{4N}\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle$. Expanding $\langle \hat b^\dagger_{\mathbf{k}}\bar d\rangle$ in real space with the same two contractions and $\frac{1}{4}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)e^{\pm i\mathbf{k}\cdot\boldsymbol\delta} = g_{\mathbf{k}}$ cancels the disconnected piece $\frac{g_{\mathbf{k}}}{4N}$ identically, yielding $c_m(\mathbf{k}) = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}g_{\mathbf{k}}$ and $F_{\text{mix}}(\mathbf{k}) = 2\sqrt{-\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle/N}\,g_{\mathbf{k}}$. $\square$

**Scope as a null benchmark:** Substituting $\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = -0.3346$ on $12\times 12$ ($N=144$) yields $C_p(0) = 0.02788$, $C_p(1) = 0.01394$, $\bar C_p = 5.809\times 10^{-4}$, $|F_{\text{mix}}(\pi,0)| = 0.0964$, and $|F_{\text{mix}}(5\pi/6,0)| = 0.0899$. Comparing against `arXiv:2511.07566v1` Fig. 3f at $U/t=15, \delta=1/6$ ($\approx 0.097\text{--}0.099$) proves only that single-size $12\times 12$ $F_{\text{mix}}(\mathbf{k})$ at this amplitude is **not specific to superconductivity**; because Proposition 1a is strictly a $\delta = 0$ identity, it does **not** establish the origin of the $\delta = 1/6$ signal, nor does its $\delta = 0$ ratio $1/2$ apply at $\delta = 1/6$.

---

### Proposition 1b: Exact Finite-Doping Decomposition, Star-Orbital Identity, and Universal Ceiling

**Proposition 1b.** *Let $|\Psi\rangle$ be any translation-, $C_4$-, and spin-flip-invariant ($S^z_{\text{tot}}=0$, $\langle \hat S^z_i \hat n_j\rangle = 0$) state at arbitrary electron density $n = 1 - \delta \in (0, 2)$ and arbitrary $U$ on an $L_x \times L_y$ torus ($L_x, L_y \ge 3$). Define the canonical $d$-wave star fermion $\hat f_{\mathbf{x},\sigma} \equiv \frac{1}{2}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)\,\hat c_{\mathbf{x}+\boldsymbol\delta,\sigma}$, its number operator $\hat n^{(f)}_{\mathbf{x},\sigma} = \hat f^\dagger_{\mathbf{x},\sigma}\hat f_{\mathbf{x},\sigma}$, total occupancy $\hat N^{(f)}_{\mathbf{x}} = \hat n^{(f)}_{\mathbf{x},\uparrow} + \hat n^{(f)}_{\mathbf{x},\downarrow}$, and spin $\hat S^{z,(f)}_{\mathbf{x}} = \frac{1}{2}(\hat n^{(f)}_{\mathbf{x},\uparrow} - \hat n^{(f)}_{\mathbf{x},\downarrow})$. Then:*
1. ***Exact star-orbital covariance & universal ceiling:*** *$\hat d(\mathbf{x}) = \frac{1}{2}\hat c_{\mathbf{x},\uparrow}\hat f_{\mathbf{x},\downarrow}$, $\{\hat f_{\mathbf{x},\sigma}, \hat f^\dagger_{\mathbf{x},\sigma'}\} = \delta_{\sigma\sigma'}$, $\{\hat c_{\mathbf{x},\sigma}, \hat f^\dagger_{\mathbf{x},\sigma'}\} = 0$, and*
   $$C_p(\mathbf{0}) = \frac{1}{4}\operatorname{Cov}\!\left(\hat n_{\mathbf{0},\uparrow},\, \hat n^{(f)}_{\mathbf{0},\downarrow}\right) = \frac{1}{16}\operatorname{Cov}\!\left(\hat n_{\mathbf{0}},\, \hat N^{(f)}_{\mathbf{0}}\right) - \frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^{z,(f)}_{\mathbf{0}}\rangle,$$
   *satisfying the exact universal bound*
   $$|C_p(\mathbf{0})| \le \frac{1}{4}\cdot\frac{n}{2}\left(1 - \frac{n}{2}\right),$$
   *which at $n = 5/6$ ($\delta = 1/6$) equals $35/576 = 0.060764$ and is saturated by the strictly $\mathrm{SU}(2)$-invariant local two-orbital reduced state $\rho_{\mathbf{0},f} = \frac{5}{6}|(1,1)_S\rangle\langle(1,1)_S| + \frac{1}{6}|0,0\rangle\langle 0,0|$ (note that neighboring star orbitals $\hat f_{\mathbf{x}}$ overlap across the lattice, so this characterizes the exact local two-orbital ceiling rather than a simultaneous global product state).*
2. ***Exact spin + charge + correlated-hopping decomposition:***
   $$C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle + \frac{1}{16}C_c(\hat x) + T_3(\mathbf{0}), \qquad C_p(\hat x) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle + T_{\text{hop}}(\hat x),$$
   *where $C_c(\hat x) = \langle \hat n_{\mathbf{0}}\hat n_{\hat x}\rangle - n^2$,*
   $$T_3(\mathbf{0}) = \frac{1}{16}\sum_{\boldsymbol\delta \neq \boldsymbol\delta'} s(\boldsymbol\delta)s(\boldsymbol\delta')\left\langle \left(\hat n_{\mathbf{0},\uparrow} - \frac{n}{2}\right)\hat c^\dagger_{\boldsymbol\delta,\downarrow}\hat c_{\boldsymbol\delta',\downarrow}\right\rangle,$$
   $$T_{\text{hop}}(\hat x) = \frac{1}{16}\sum_{(\boldsymbol\delta,\boldsymbol\delta')\neq (\hat x, -\hat x)} s(\boldsymbol\delta)s(\boldsymbol\delta')\langle \hat c^\dagger_{\boldsymbol\delta,\downarrow}\hat c^\dagger_{\mathbf{0},\uparrow}\hat c_{\hat x,\uparrow}\hat c_{\hat x+\boldsymbol\delta',\downarrow}\rangle - D_0(\mathbf{0},\hat x).$$

**Proof.** Since $\frac{1}{4}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)^2 = 1$ and $\mathbf{0} \notin \{\pm\hat x, \pm\hat y\}$, $\hat f_{\mathbf{0},\sigma}$ and $\hat c_{\mathbf{0},\sigma}$ are orthogonal canonical fermion modes. Hence $\hat d^\dagger(\mathbf{0})\hat d(\mathbf{0}) = \frac{1}{4}\hat n_{\mathbf{0},\uparrow}\hat n^{(f)}_{\mathbf{0},\downarrow}$ and $D_0(\mathbf{0},\mathbf{0}) = \frac{1}{4}\langle \hat n_{\mathbf{0},\uparrow}\rangle\langle \hat n^{(f)}_{\mathbf{0},\downarrow}\rangle$, giving $C_p(\mathbf{0}) = \frac{1}{4}\operatorname{Cov}(\hat n_{\mathbf{0},\uparrow}, \hat n^{(f)}_{\mathbf{0},\downarrow})$. Substituting $\hat n_{\mathbf{0},\uparrow} = \frac{1}{2}\hat n_{\mathbf{0}} + \hat S^z_{\mathbf{0}}$, $\hat n^{(f)}_{\mathbf{0},\downarrow} = \frac{1}{2}\hat N^{(f)}_{\mathbf{0}} - \hat S^{z,(f)}_{\mathbf{0}}$, and spin-flip symmetry yields the charge/spin split. For any binary random variables $X, Y \in \{0, 1\}$ with $\mathbb{E}[X] = a = n/2$ and $\mathbb{E}[Y] = b \in [0, 1]$, $-\min(ab, (1-a)(1-b)) \le \operatorname{Cov}(X, Y) \le \min(a(1-b), b(1-a)) \le a(1-a)$, proving $|C_p(\mathbf{0})| \le \frac{1}{4}a(1-a)$. On the $\mathrm{SU}(2)$-invariant state $\rho_{\mathbf{0},f} = n|(1,1)_S\rangle\langle(1,1)_S| + (1-n)|0,0\rangle\langle 0,0|$ ($n \le 1$), $\operatorname{Cov}(\hat n_{\mathbf{0}}, \hat N^{(f)}_{\mathbf{0}}) = n(1-n)$ and $\langle \hat{\mathbf{S}}_{\mathbf{0}}\cdot\hat{\mathbf{S}}^{(f)}_{\mathbf{0}}\rangle = -\frac{3}{4}n$, so $C_p(\mathbf{0}) = \frac{n(1-n)}{16} + \frac{3n}{48} = \frac{n}{8}(1-\frac{n}{2})$ saturates the ceiling identically. Separating $\boldsymbol\delta' = \boldsymbol\delta$ from $\boldsymbol\delta' \neq \boldsymbol\delta$ in $\hat d^\dagger(\mathbf{0})\hat d(\mathbf{0}) - D_0(\mathbf{0},\mathbf{0})$ (using $\hat n_{\mathbf{0},\uparrow} = \frac{n}{2} + (\hat n_{\mathbf{0},\uparrow} - \frac{n}{2})$ so the $\frac{n}{2}$ piece cancels the off-diagonal terms of $D_0(\mathbf{0},\mathbf{0})$) and separating $(\boldsymbol\delta, \boldsymbol\delta') = (\hat x, -\hat x)$ from the remaining 15 contractions in $\hat d^\dagger(\mathbf{0})\hat d(\hat x)$ yields part (2). $\square$

**Consequence for `arXiv:2511.07566v2` Fig. 4b:** At $\delta = 1/6$, $T_3(\mathbf{0})$, $C_c(\hat x)/16$, and $T_{\text{hop}}(\hat x)$ are $O(1)$ corrections to the $\delta=0$ spin terms (verified directly on exact $3\times 4$ ED below). In grand-canonical $\mathrm{SU}(2)$-invariant $d$-wave BCS, $C_p(\mathbf{0}) = C_p(\hat x)$ gives $C_p(0)/(4C_p(1)) = 0.2500$; in exact $3\times 4$ $\mathrm{SU}(2)$ ground states it lies in $0.356\text{--}0.401$; in strictly $\mathrm{SU}(2)$-invariant $3\times 4$ Gutzwiller-projected Fermi seas it reaches $+0.705$ ($g=0.5$, with both $C_p(0), C_p(1) > 0$) and $+6.137$ ($v=+1.0$ NN Jastrow, where both $C_p(0), C_p(1) < 0$). Moreover, the vector-extracted Fig. 4b values $C_p(0) = 0.05387$ ($N=144$) and $0.05626$ ($N=288$) lie below the $\mathrm{SU}(2)$-achievable ceiling $0.060764$. Therefore, **no $\mathrm{SU}(2)$-breaking or $S^z$-locking fraction can be inferred from $C_p(0)/(4C_p(1))$ alone at $\delta = 1/6$** without an independent measurement of $\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle$.

---

### Proposition 2: Exact Symmetry-Projected Unpaired Filled-Stripe Contamination ($\delta = 1/6$)

**Proposition 2.** *Let $|\Phi_0\rangle$ be an unpaired, gapped Hartree-Fock Slater determinant describing a vertical filled $\lambda_c=6, \lambda_s=12$ stripe at $\delta=1/6$ ($\langle \hat c^\dagger\hat c^\dagger\rangle = 0$), with one-body matrices $P^\sigma_{\mathbf{k}\mathbf{k}'} = \langle \Phi_0|\hat c^\dagger_{\mathbf{k}\sigma}\hat c_{\mathbf{k}'\sigma}|\Phi_0\rangle$. For the symmetry-averaged ensemble $\rho_{\text{sym}} = \frac{1}{8}\sum_{R\in C_4}\sum_{s\in\{\mathrm{id},\mathbb{Z}_2^{\text{spin}}\}} (Rs)|\Phi_0\rangle\langle\Phi_0|(Rs)^\dagger$ (reproducing `2511.07566`'s space-group/spin symmetrization up to $O(e^{-cN})$ cross-sector overlaps), the connected momentum-space pair matrix is*
$$M_{\mathbf{k}\mathbf{k}'} = \frac{1}{8}\sum_{R\in C_4} \left(P^\uparrow_{R\mathbf{k},R\mathbf{k}'} P^\downarrow_{-R\mathbf{k},-R\mathbf{k}'} + P^\downarrow_{R\mathbf{k},R\mathbf{k}'} P^\uparrow_{-R\mathbf{k},-R\mathbf{k}'}\right) - \delta_{\mathbf{k},\mathbf{k}'}\, n_{\text{sym}}(\mathbf{k})\, n_{\text{sym}}(-\mathbf{k}).$$
*Then $M_{\mathbf{k}\mathbf{k}'}$ contains two strictly positive-$d$-wave short-range terms despite zero ODLRO:*
1. ***Nematic $C_4$-variance diagonal term:*** *Half-magnetic-period translation $T_{\lambda_c\hat x}$ swaps $\uparrow \leftrightarrow \downarrow$, guaranteeing $P^\uparrow_{\mathbf{k}\mathbf{k}} = P^\downarrow_{\mathbf{k}\mathbf{k}} \equiv n^{(x)}_{\mathbf{k}}$ (with $n^{(x)}_{-\mathbf{k}} = n^{(x)}_{\mathbf{k}}$). With $n^{(y)}_{\mathbf{k}} = n^{(x)}_{R_{\pi/2}\mathbf{k}}$ and $n_{\text{sym}}(\mathbf{k}) = \frac{1}{2}(n^{(x)}_{\mathbf{k}} + n^{(y)}_{\mathbf{k}})$,*
   $$M_{\mathbf{k}\mathbf{k}} = \frac{1}{2}\left[(n^{(x)}_{\mathbf{k}})^2 + (n^{(y)}_{\mathbf{k}})^2\right] - \left[\frac{n^{(x)}_{\mathbf{k}} + n^{(y)}_{\mathbf{k}}}{2}\right]^2 = \frac{1}{4}\left(n^{(x)}_{\mathbf{k}} - n^{(y)}_{\mathbf{k}}\right)^2 \ge 0.$$
2. ***Umklapp SDW off-diagonal term:*** *For odd SDW harmonics $\mathbf{k}' - \mathbf{k} = m\mathbf{Q}_s$ ($\mathbf{Q}_s = (5\pi/6,\pi)$, $m$ odd), $T_{\lambda_c\hat x}$ yields $P^\downarrow_{\mathbf{k},\mathbf{k}'} = -P^\uparrow_{\mathbf{k},\mathbf{k}'}$ and reality gives $P^\uparrow_{\mathbf{k},\mathbf{k}'} P^\downarrow_{-\mathbf{k},-\mathbf{k}'} = -|P^\uparrow_{\mathbf{k},\mathbf{k}'}|^2 < 0$. Because $g_{\mathbf{k}+\mathbf{Q}_s} \approx -g_{\mathbf{k}}$, the two minus signs cancel, producing a strictly positive $d$-wave contribution $-g_{\mathbf{k}} g_{\mathbf{k}'} |P^\uparrow_{\mathbf{k},\mathbf{k}'}|^2 > 0$.*

*Consequently, as $L \to \infty$ with fixed gap $\Delta_{\text{gap}} > 0$, $\bar C_p(N) = \chi_{\text{stripe}}/N = O(1/N) \to 0$, $C_p(|\mathbf{x}|>3) \to 0$ exponentially, $\lambda_0(M) = O(1)$ stays finite, and $F_{\text{mix}}(\mathbf{k}) = O(1/\sqrt{N})$.*

**Exact verification on $12\times 12$ and $24\times 24$ (Part 2 of `verify.py`):**

| $U/t$ | Lattice | $E_{\text{HF}}/N$ | Gap | $C_p(0)$ | $C_p(1)$ | $\bar C_p$ | $N\bar C_p$ | $\text{tail}_{>3}$ | $\text{SR}_{\le 3}$ | $\lambda_0(M)$ | $|F_{\text{mix}}(\frac{5\pi}{6},0)|$ | $|F_{\text{mix}}(\pi,0)|$ |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | $12\times 12$ | $-0.54244$ | $0.889$ | $0.03719$ | $0.00121$ | $3.317\times 10^{-4}$ | $0.04777$ | $+1.65\times 10^{-6}$ | $99.60\%$ | $0.2121$ | $0.0778$ | $0.0724$ |
| 10 | $24\times 24$ | $-0.54244$ | $0.889$ | $0.03719$ | $0.00121$ | $8.293\times 10^{-5}$ | $0.04777$ | $+3.46\times 10^{-7}$ | $99.60\%$ | $0.2123$ | $0.0389$ | $0.0362$ |
| 15 | $12\times 12$ | $-0.41611$ | $1.152$ | $0.04131$ | $0.00118$ | $3.431\times 10^{-4}$ | $0.04941$ | $+4.86\times 10^{-7}$ | $99.89\%$ | $0.2211$ | $0.0751$ | $0.0731$ |
| 15 | $24\times 24$ | $-0.41611$ | $1.152$ | $0.04131$ | $0.00118$ | $8.578\times 10^{-5}$ | $0.04941$ | $+1.02\times 10^{-7}$ | $99.89\%$ | $0.2211$ | $0.0376$ | $0.0366$ |

---

### Proposition 3: Exact Short-Range-Subtracted Momentum Estimator and Conditional All-Distance Crossover Scale $N_*$

**Proposition 3.**
1. ***Exact short-range-subtracted momentum estimator (unconditional):*** *For any state on an $N$-site torus and any real-space cutoff $R \ge 0$, define the masked kernel $M_{\mathbf{r}_1\mathbf{r}_2}^{>R} \equiv \frac{1}{4N}\sum_{\mathbf{x},\mathbf{x}',\boldsymbol\delta} \mathbf{1}_{|\mathbf{x}-\mathbf{x}'|>R}\,\delta_{\mathbf{x},\mathbf{r}_1} s(\boldsymbol\delta) \langle \hat c^\dagger_{\mathbf{r}_2,\downarrow}\hat c^\dagger_{\mathbf{r}_1,\uparrow}\hat c_{\mathbf{x}',\uparrow}\hat c_{\mathbf{x}'+\boldsymbol\delta,\downarrow}\rangle_c$ and its Fourier diagonal*
   $$c_m^{>R}(\mathbf{k}) = \frac{1}{N}\sum_{\mathbf{r}_1,\mathbf{r}_2} e^{i\mathbf{k}\cdot(\mathbf{r}_1-\mathbf{r}_2)} M_{\mathbf{r}_1\mathbf{r}_2}^{>R}.$$
   *Then $c_m^{>R}(\mathbf{k})$ satisfies the exact sum rule*
   $$\frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m^{>R}(\mathbf{k}) = \frac{1}{N}\sum_{|\mathbf{x}|>R} C_p(\mathbf{x}) \equiv \bar C_p^{>R}.$$
2. ***Conditional crossover scale for the all-distance average $\bar C_p$:*** *Under the modeling assumption $C_p(\mathbf{x}) = \Delta_d^2 + C_p^{\text{SR}}(\mathbf{x})$ with a size-independent integrated short-range excess $\chi_{\text{SR}} = \sum_{\mathbf{x}} C_p^{\text{SR}}(\mathbf{x}) > 0$, the all-distance average satisfies*
   $$\bar C_p(N) = \Delta_d^2 + \frac{\chi_{\text{SR}}}{N}, \qquad \frac{\bar C_p^{\text{SR}}(N)}{\bar C_p(N)} = \frac{N_*}{N + N_*}, \qquad N_* \equiv \frac{\chi_{\text{SR}}}{\Delta_d^2}.$$

**Proof of (1).** Substituting $g_{\mathbf{k}} = \frac{1}{4}\sum_{\boldsymbol\delta'} s(\boldsymbol\delta') e^{-i\mathbf{k}\cdot\boldsymbol\delta'}$ into $\frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m^{>R}(\mathbf{k})$ enforces $\mathbf{r}_2 = \mathbf{r}_1 + \boldsymbol\delta'$ (via $\boldsymbol\delta' \to -\boldsymbol\delta'$), collapsing $\frac{1}{4}\sum_{\boldsymbol\delta'} s(\boldsymbol\delta')\hat c^\dagger_{\mathbf{r}_1+\boldsymbol\delta',\downarrow}\hat c^\dagger_{\mathbf{r}_1,\uparrow} = \hat d^\dagger(\mathbf{r}_1)$ and yielding $\frac{1}{N^2}\sum_{\mathbf{x},\mathbf{x}'} \mathbf{1}_{|\mathbf{x}-\mathbf{x}'|>R} \langle \hat d^\dagger(\mathbf{x})\hat d(\mathbf{x}')\rangle_c = \frac{1}{N}\sum_{|\mathbf{x}|>R} C_p(\mathbf{x})$. $\square$

**Scope for `arXiv:2511.07566v2` ($U/t = 10$):**
- Extracting the plotted vector coordinates of `arXiv:2511.07566v2` Fig. 4b ($N=144$) yields $C_p(0) = 0.05387$, $C_p(1) = 0.00421$, and $C_p(2) = 0.000804$ (while $|\mathbf{x}|=\sqrt{2}$ is omitted on the log plot, implying $C_p(\sqrt{2}) \le 0$). Summing the positive excess $C_p(\mathbf{x}) - \Delta_d^2$ over those 9 plotted $|\mathbf{x}|\le 2$ sites gives $0.07393 - 9\Delta_d^2 = 0.07328$; paired with the reported $|\mathbf{x}|>3$ tail $\Delta_d^2 = 7.20\times 10^{-5}$ gives an illustrative scale $N_* \sim 0.07328 / (7.20\times 10^{-5}) \approx 1018$ ($L_* \approx 31.9$; short-range share of all-distance $\bar C_p$ $\sim 87.6\%$ on $N=144$ and $\sim 77.9\%$ on $N=288$).
- **Two strict caveats:** (i) This estimate is **conditional** on both a size-independent short-range excess $\chi_{\text{SR}}$ and the absence of large negative cancellation at unplotted distances such as $C_p(\sqrt{2})$; (ii) **$N_*$ applies only to the all-distance average $\bar C_p$ and unmasked $F_{\text{mix}}(\mathbf{k})$** (as in `v1` Fig. 3f and `v2` Fig. 8), **not** to the $|\mathbf{x}|>3$ real-space tail average $\bar C_p(|\mathbf{x}|>3)$ that `arXiv:2511.07566v2` Fig. 4b and Table VI use to detect long-range order (which already omits $|\mathbf{x}|\le 3$). For momentum-space analysis of the $|\mathbf{x}|>3$ tail itself, $c_m^{>3}(\mathbf{k})$ in part (1) must be inspected directly (noting that normalizing by $\sqrt{\bar C_p^{>3}}$ is ill-conditioned whenever $\bar C_p^{>3}$ is near zero within noise).

---

### Exact $3\times 4$ Diagonalization, Proposition 1b Verification, and Anderson Lower Bounds

1. **Exact Anderson Tiling Lower Bounds:** Averaging open $L_x \times L_y$ clusters with rescaled internal hoppings $t_x = L_x/(L_x-1)$, $t_y = L_y/(L_y-1)$ and Legendre-transforming over total electron count $m \in \{0,\dots,2N\}$ yields rigorous thermodynamic-limit energy lower bounds at $n = 5/6$:
   - $2\times 2$ cluster: $e_0(U=10) \ge -1.175023$, $e_0(U=15) \ge -1.017670$.
   - $3\times 2$ cluster: $e_0(U=10) \ge -1.136838$, $e_0(U=15) \ge -0.985737$.
2. **Exact Symmetry-Reduced $3\times 4$ ED ($N=12, M=5, \delta=1/6$, Part 3 of `verify.py`):**

| $U/t$ | $E/N$ | $D$ | $\langle S^z_0 S^z_1\rangle$ | $\frac{\langle S^+_0 S^-_1\rangle}{2\langle S^z_0 S^z_1\rangle}$ | $C_p(0)$ | $-\frac{1}{4}\langle S^z_0 S^z_1\rangle$ | $\frac{C_c(1)}{16}$ | $T_3(0)$ | Star $\frac{\text{Cov}_c}{16}$ / $-\frac{S^z_*}{4}$ | $C_p(1)$ | $-\frac{\langle S^+S^-\rangle}{16}$ | $T_{\text{hop}}(1)$ | $\frac{C_p(0)}{4C_p(1)}$ | $\bar C_p$ | $\text{SR}_{\le 1}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | $-1.146842$ | $0.09025$ | $-0.03658$ | $1.00000$ | $0.00554$ | $+0.00914$ | $-0.00352$ | $-0.00008$ | $+0.00006$ / $+0.00548$ | $0.00345$ | $+0.00457$ | $-0.00112$ | $0.401$ | $0.00211$ | $76.5\%$ |
| 10 | $-0.828009$ | $0.02890$ | $-0.05319$ | $1.00000$ | $0.01277$ | $+0.01330$ | $-0.00199$ | $+0.00146$ | $-0.00024$ / $+0.01301$ | $0.00896$ | $+0.00665$ | $+0.00231$ | $0.356$ | $0.00469$ | $86.4\%$ |
| 15 | $-0.726544$ | $0.01417$ | $-0.05684$ | $1.00000$ | $0.01478$ | $+0.01421$ | $-0.00158$ | $+0.00215$ | $-0.00025$ / $+0.01503$ | $0.01018$ | $+0.00710$ | $+0.00308$ | $0.363$ | $0.00513$ | $90.1\%$ |

All three star-orbital identities match direct Fock-space $C_p(0)$ to $\le 3.47\times 10^{-17}$ (`8.67e-19`, `3.47e-17`, `2.26e-17`). Explicit strictly $\mathrm{SU}(2)$-invariant $3\times 4$ states at $\delta = 1/6$ (`SpSm/(2Sz) = 1.00000`) further disprove any universal $\mathrm{SU}(2)$ bound $C_p(0)/(4C_p(1)) \le 1/2$ at $\delta = 1/6$:
- `SU(2) Gutz-FS (g=0.5)`: $C_p(0) = +0.00434$, $C_p(1) = +0.00154$, $C_p(0)/(4C_p(1)) = +0.705$.
- `SU(2) Gutz-FS (g=0.0)`: $C_p(0) = +0.01328$, $C_p(1) = +0.00681$, $C_p(0)/(4C_p(1)) = +0.488$.
- `SU(2) Gutz(0.1)+NN-Jastrow(v=+1.0)`: $C_p(0) = -0.02893$, $C_p(1) = -0.00118$, $C_p(0)/(4C_p(1)) = +6.137$.

Validating our Submatrix AGP-dBCS CP-AFQMC+BP code (`Nw=96, 12 blocks`, $\Delta\tau = 0.02$, $\tau_{\text{bp}} = 0.80$) against exact $3\times 4$ ED gives:
- $U=4$: $E_{\text{mix}} = -1.14476(62)$ (ED $-1.146842$), $D_{\text{bp}} = 0.09141$ (ED $0.09025$), $C_p(0) = 0.00483(42)$, $C_p(1) = 0.00375(31)$, $\bar C_p = 0.00218(12)$ (ED $0.00211$).
- $U=10$: $E_{\text{mix}} = -0.82559(228)$ (ED $-0.828009$), $D_{\text{bp}} = 0.03006$ (ED $0.02890$), $C_p(0) = 0.01060(103)$, $C_p(1) = 0.00897(134)$, $\bar C_p = 0.00432(61)$ (ED $0.00469$).
- $U=15$: $E_{\text{mix}} = -0.72093(251)$ (ED $-0.726544$), $D_{\text{bp}} = 0.01330$ (ED $0.01417$), $C_p(0) = 0.01632(115)$, $C_p(1) = 0.00434(112)$, $\bar C_p = 0.00310(45)$ (ED $0.00513$) — demonstrating measurable ($\sim 40\%$) strong-coupling constrained-path/finite-$\tau_{\text{bp}}$ downward bias on $\bar C_p$ already at $N=12$.

---

### Stabilized Submatrix CP-AFQMC+BP and Quantitative Inconclusiveness Audit

**Exact $c_u$-Free Nambu-Slater QR Back-Propagation Theorem.** Under the Nambu map $\tilde c_{i\uparrow} = c_{i\uparrow}$, $\tilde c_{i\downarrow} = c^\dagger_{i\downarrow}$, back-propagating $\Psi_L \in \mathbb{R}^{2N\times N}$ multiplies top blocks by $B_\uparrow(x) \propto c_u$ and bottom blocks by $B_\downarrow(x)^{-1} \propto c_u^{-1}$, accumulating an exponential relative factor $c_u^{-2n_{\text{bp}}} = e^{+\tau_{\text{bp}}U}$ that survives QR reorthogonalization. Applying the block rescaling $S(\alpha) = \mathrm{diag}(\alpha I_N, \alpha^{-1} I_N)$ ($\alpha > 0$) to $\Psi_L$ while keeping fixed-particle-number right walkers $\Phi_R = \mathrm{diag}(\Phi_\uparrow, Q_{\downarrow,\perp})$ (which satisfy $S(\alpha)\Phi_R = \Phi_R D(\alpha)$ with $D(\alpha) = \mathrm{diag}(\alpha I_M, \alpha^{-1} I_{N-M})$) transforms $G_N = \Psi_L(\Phi_R^T \Psi_L)^{-1}\Phi_R^T$ into
$$G_N' = S(\alpha) G_N S(\alpha)^{-1} = \begin{pmatrix} G_\uparrow & \alpha^2 Q \\ \alpha^{-2} P & I_N - G_\downarrow^T \end{pmatrix},$$
leaving $G_\uparrow$, $G_\downarrow$, and every number-conserving two-body product $P_{lk}Q_{ij}$ **identically invariant** (`err = 7.77e-16`) while reducing $\mathrm{cond}(\mathrm{ov}_N)$ at $U=15, \tau_{\text{bp}}=1.0$ from $3.76\times 10^4 \to 3.40$.

**Exact Submatrix (Delayed-Update) Nambu-AGP & UHF HS Propagation.** Grouping $B$ sites $S = \{k_0, \dots, k_1 - 1\}$ into an exact $B\times B$ equal-time Green's submatrix $G_{\sigma,SS}$ (UHF) or 4-block $2B\times 2B$ Nambu Green's submatrix $G_{N,SS} = \bigl(\begin{smallmatrix} G_{\uparrow,SS} & Q_{SS} \\ P_{SS} & I_B - G_{\downarrow,SS}^T \end{smallmatrix}\bigr)$ (AGP) performs all sequential site-by-site Hirsch HS updates within the tiny local subblock via exact rank-1 (UHF) or rank-2 (AGP) Sherman-Morrison updates and updates the full $N\times M$ walker matrices once per block via Level-3 BLAS GEMMs. Verified identically against site-by-site sweeps with zero HS bit mismatches (`UHF err = 1.67e-16`, `AGP err = 2.28e-13`). Combined with exact fused symmetric Trotter kinetic steps ($e^{-\Delta\tau K}$ between HS sweeps within each $n_{\text{pop}} = 5$ segment, $e^{-\frac{\Delta\tau}{2}K}$ at segment ends), this enables high-statistics multi-trial, multi-seed audits in pure NumPy.

**Part 4A — Commensurate $12\times 6$ ($N=72$) High-Statistics Trial-State & Independent-Seed Audit ($\Delta\tau=0.025, \tau_{\text{bp}}=1.0$, `Nw = 128`, `10` BP blocks/seed; 2 seeds = `256` walkers, `20` blocks; jackknife SEMs for $C_p$):**

| Run | `anc` (of 128) | $E_{\text{mix}}/N$ | $D_{\text{bp}}$ | $C_s^{\mathrm{SU}(2)}(\mathbf{k}_s)$ | $C_c(\mathbf{k}_c)$ | $\text{tail}_{>3}$ [$\times 10^{-4}$] | $\text{anom}_{>3}$ [$\times 10^{-4}$] |
|---|---:|---:|---:|---:|---:|---:|---:|
| `U10_12x6_Stripe_s1` | $36.5$ | $-0.76391(139)$ | $0.0275$ | $0.01136(48)$ | $0.00276$ | $-0.09(0.49)$ | $+0.00(0.00)$ |
| `U10_12x6_Stripe_s2` | $33.5$ | $-0.76761(153)$ | $0.0266$ | $0.00964(62)$ | $0.00216$ | $-0.54(0.25)$ | $+0.00(0.00)$ |
| `U10_12x6_FreeFerm_s1` | $30.8$ | $-0.77455(114)$ | $0.0256$ | $0.00646(63)$ | $0.00151$ | $-0.15(0.66)$ | $+0.00(0.00)$ |
| `U10_12x6_Str+dBCS_s1` | $37.8$ | $-0.76360(279)$ | $0.0277$ | $0.01094(60)$ | $0.00242$ | $+1.60(0.64)$ | $+0.24(0.40)$ |
| `U10_12x6_Str+dBCS_s2` | $31.5$ | $-0.76860(279)$ | $0.0259$ | $0.00897(48)$ | $0.00209$ | $+0.91(0.67)$ | $-0.33(0.53)$ |
| `U10_12x6_dBCS_s1` | $32.2$ | $-0.77407(131)$ | $0.0256$ | $0.00599(39)$ | $0.00156$ | $+3.85(2.40)$ | $+1.25(0.66)$ |
| `U15_12x6_Stripe_s1` | $27.8$ | $-0.66254(265)$ | $0.0129$ | $0.01317(85)$ | $0.00303$ | $-0.35(0.58)$ | $+0.00(0.00)$ |
| `U15_12x6_FreeFerm_s1` | $24.3$ | $-0.66947(71)$ | $0.0139$ | $0.00617(81)$ | $0.00130$ | $-0.89(1.89)$ | $+0.00(0.00)$ |
| `U15_12x6_Str+dBCS_s1` | $26.0$ | $-0.65951(138)$ | $0.0135$ | $0.01139(48)$ | $0.00215$ | $+0.17(0.50)$ | $+0.08(0.14)$ |
| `U15_12x6_Str+dBCS_s2` | $27.0$ | $-0.66250(94)$ | $0.0135$ | $0.01109(140)$ | $0.00274$ | $-0.29(0.82)$ | $+0.49(0.33)$ |
| `U15_12x6_dBCS_s1` | $25.3$ | $-0.66754(181)$ | $0.0135$ | $0.00825(175)$ | $0.00155$ | $-4.84(7.52)$ | $-6.74(7.91)$ |

**Part 4B — $12\times 12$ ($N=144$) Trial-State, Ancestor-Survival & Positive-Control Audit ($\Delta\tau=0.025, \tau_{\text{bp}}=1.0$, `Nw = 48`, `6` BP blocks):**

| Run | `anc` (of 48) | $E_{\text{mix}}/N$ | $D_{\text{bp}}$ | $C_s^{\mathrm{SU}(2)}(\mathbf{k}_s)$ | $C_c(\mathbf{k}_c)$ | $\text{tail}_{>3}$ [$\times 10^{-4}$] | $\text{anom}_{>3}$ [$\times 10^{-4}$] |
|---|---:|---:|---:|---:|---:|---:|---:|
| `U10_12x12_Stripe_s1` | $10.7$ | $-0.75954(277)$ | $0.0263$ | $0.01102(88)$ | $0.00306$ | $-0.07(0.68)$ | $+0.00(0.00)$ |
| `U10_12x12_Str+dBCS_s1` | $9.0$ | $-0.75451(217)$ | $0.0276$ | $0.00976(52)$ | $0.00185$ | $+0.14(0.22)$ | $+0.50(0.29)$ |
| `U10_12x12_dBCS_s1` | $8.0$ | $-0.77455(287)$ | $0.0248$ | $0.00294(55)$ | $0.00067$ | $+1.35(1.45)$ | $+0.09(0.31)$ |
| `U15_12x12_Stripe_s1` | $8.3$ | $-0.65402(151)$ | $0.0141$ | $0.01372(156)$ | $0.00364$ | $+0.15(0.13)$ | $+0.00(0.00)$ |
| `U15_12x12_Str+dBCS_s1` | $6.5$ | $-0.65464(275)$ | $0.0136$ | $0.00974(81)$ | $0.00155$ | $-0.07(0.73)$ | $+0.20(0.20)$ |
| `U15_12x12_dBCS_s1` | $6.0$ | $-0.66754(237)$ | $0.0151$ | $0.00435(111)$ | $0.00088$ | $-0.81(1.17)$ | $+0.35(0.49)$ |
| `U4_12x12_Str+dBCS_s1` | $20.8$ | $-1.07596(92)$ | $0.0865$ | $0.00364(20)$ | $0.00135$ | $+5.86(0.23)$ | $+5.26(0.17)$ |

**Part 4C — Direct $12\times 12$ Symmetry-Restored (`2511.07566`) vs Broken-Symmetry Audit:**

| Run | $C_p^{\text{sym}}(0)$ (broken) | $\bar C_p^{\text{sym}}$ [$\times 10^{-4}$] | $\text{tail}_{\text{sym}>3}$ [$\times 10^{-4}$] | $\text{SR}_{\text{sym}\le 3}$ | $F_{\text{mix}}^{\text{sym}}(\frac{5\pi}{6},0)$ | $F_{\text{mix}}^{>3}(\frac{5\pi}{6},0)$ |
|---|---:|---:|---:|---:|---:|---:|
| `U4_12x12_Str+dBCS_s1` | $0.0075$ ($0.0044$) | $7.06$ | $+5.97$ | $32.5\%$ | $-0.2120$ | $-0.1797$ |
| `U10_12x12_Stripe_s1` | $0.0143$ ($0.0018$) | $2.25$ | $+0.57$ | $79.8\%$ | $-0.3847$ | $-0.6789$ |
| `U10_12x12_Str+dBCS_s1` | $0.0178$ ($0.0046$) | $2.40$ | $+0.24$ | $91.9\%$ | $-0.1221$ | $-0.1569$ |
| `U10_12x12_dBCS_s1` | $0.0123$ ($0.0095$) | $2.36$ | $+0.64$ | $78.2\%$ | $-0.1167$ | $-0.2162$ |
| `U15_12x12_Stripe_s1` | $0.0259$ ($0.0055$) | $2.58$ | $+0.09$ | $97.1\%$ | $-0.1350$ | $-0.6408$ |
| `U15_12x12_Str+dBCS_s1` | $0.0205$ ($0.0054$) | $1.44$ | $-0.31$ | $117.5\%$ | $+0.4642$ | $+0.0000$ |
| `U15_12x12_dBCS_s1` | $0.0106$ ($0.0083$) | $0.46$ | $-0.99$ | $272.3\%$ | $-0.2561$ | $+0.0000$ |

**Why Part B is strictly inconclusive:**
1. Across both $12\times 6$ (`Nw=128`) and $12\times 12$ (`Nw=48`), $C_s^{\mathrm{SU}(2)}(\mathbf{k}_s)$ and $C_c(\mathbf{k}_c)$ exhibit persistent $1.5\text{--}3.7\times$ trial-state discrepancies between stripe-ordered and translation-invariant trials (`FreeFerm`, `dBCS`), while non-variational mixed energies $E_{\text{mix}}$ rank uniform trials artificially lower by $0.010\text{--}0.020t$ per site.
2. At $\tau_{\text{bp}} = 1.0$, ancestor survival collapses to $19\text{--}30\%$ on $12\times 6$ and $12.5\text{--}22\%$ on $12\times 12$ ($6.0\text{--}10.7$ unique ancestors out of $48$), introducing substantial block-to-block and seed-to-seed variance.
3. Pairing-tail estimates at $U/t=10$ (`+1.60(64)e-4` and `+0.91(67)e-4` for `U10_12x6_Str+dBCS`; `+0.14(22)e-4` and `+1.35(1.45)e-4` on $12\times 12$) and $U/t=15$ (`+0.17(50)e-4` to `-4.84(7.52)e-4`) lack both trial-state independence and sub-$10^{-4}$ precision, and therefore cannot distinguish $\Delta_d^2 = 0$ from an $O(10^{-4})$ superconducting condensate.

## Verification

The self-contained verification script `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; no `numba`, no network access; single-threaded BLAS enforced prior to `numpy`/`scipy` import; deterministic PRNG seeds) executes four integrated suites and asserts every proved identity and diagnostic:

1. **Part 1:** Verifies exact AGP overlap (`0.00e+00`), two-body Wick contraction (`1.33e-15`), Hirsch HS rank-2 ratio (`0.00e+00`), $c_u$-free Nambu-Slater BP invariance (`7.77e-16`) and conditioning reduction (`3.76e+04 -> 3.40`), exact Submatrix delayed-update HS equivalence (`UHF 1.67e-16`, `AGP 2.28e-13`, `0` bit diffs), exact $c_m^{>R}(\mathbf{k})$ sum rule (`3.47e-18`), Proposition 1a $\delta=0$ Mott null benchmark, Proposition 1b universal and $\mathrm{SU}(2)$-achievable ceiling $35/576 = 0.060764$, and Proposition 3 conditional all-distance scale $N_* \sim 1018$.
2. **Part 2:** Solves self-consistent filled $\lambda_c=6, \lambda_s=12$ UHF stripes at $U/t=10, 15$ on $12\times 12$ and $24\times 24$, asserting exact $1/N$ scaling of $\bar C_p$, exact $1/\sqrt{N}$ decay of $F_{\text{mix}}$, $O(1)$ $\lambda_0(M)$, and $>99.5\%$ weight in $|\mathbf{x}|\le 3$.
3. **Part 3:** Computes exact $2\times 2$ and $3\times 2$ Anderson lower bounds, exact symmetry-reduced $3\times 4$ ED at $U/t=4, 10, 15$ verifying Proposition 1b to $\le 3.47\times 10^{-17}$ and $\mathrm{SU}(2)$ invariance (`1.00000`), explicit strictly $\mathrm{SU}(2)$-invariant $3\times 4$ Gutzwiller-FS counterexamples ($C_p(0)/(4C_p(1)) = +0.705, +6.137$), monotonic $|\mathbf{x}|\le 1$ concentration ($76.5\% \to 86.4\% \to 90.1\%$), and $3\times 4$ CP-AFQMC+BP validation (`Nw=96, 12 blocks`).
4. **Part 4:** Runs 18 deterministic Submatrix CP-AFQMC+BP diagnostic jobs across $12\times 6$ (`Nw=128, 10 blocks/seed`) and $12\times 12$ (`Nw=48, 6 blocks`, `kspace=True`), asserting $>2\times$ trial-state bias in $C_s^{\mathrm{SU}(2)}$ on $12\times 12$ ($>1.5\times$ on $12\times 6$), $<40\%$ ancestor survival at $\tau_{\text{bp}}=1.0$, positive $U/t=4$ pairing control (`anom>3 > 3.0e-4`), and $>2\times$ symmetry-restoration inflation of $C_p(0)$ on strong-coupling stripes.

Running bare `python3 /workspace/submission/PC-005484/verify.py` (with `-W default` and all BLAS thread environment variables unset) completed in **210.7s** wall time (`600.5s` total CPU time across 8 workers; $\approx 75\text{ s}$ on 8 dedicated cores) with **exit code 0** and zero warnings. Verbatim stdout:

```text
==============================================================================
PART 1: EXACT ALGEBRAIC IDENTITIES, PROPOSITIONS 1a/1b & PROPOSITION 3
==============================================================================
  [PASS] AGP overlap err = 0.00e+00, 2-body Wick err = 1.33e-15, HS ratio err = 0.00e+00
  [PASS] c_u-free Nambu BP invariance err = 7.77e-16; cond(ov_N) at U=15, tau=1.0: 3.76e+04 -> 3.40
  [PASS] Submatrix (delayed-update) HS equivalence: UHF err = 1.67e-16, AGP err = 2.28e-13 (0 bit diffs)
  [PASS] Short-range-subtracted c_m^{>R}(k) sum-rule err = 3.47e-18

  Proposition 1a (delta=0 Mott-limit null benchmark, <S_0.S_1> = -0.3346):
    Cp(0) = 0.02788, Cp(1) = 0.01394, delta=0 SU(2) ratio Cp(0)/(4 Cp(1)) = 0.5000
    On 12x12 (N=144): bar_Cp = 5.809e-04, F_mix(pi,0) = 0.0964, F_mix(5pi/6,0) = 0.0899
    (Magnitude benchmark vs 2511.07566v1 Fig. 3f U=15: 0.097-0.099; delta=0 only, does not fix delta=1/6 origin.)
  Proposition 1b (Finite-doping n=5/6 star-orbital ceiling):
    Universal & SU(2)-achievable ceiling: |Cp(0)| <= 35/576 = 0.060764 (SU(2) saturation = 0.060764)
    (Grand-canonical SU(2) d-BCS gives Cp(0)/(4 Cp(1)) = 0.2500 identically for all Delta > 0.)
  Proposition 3 (Conditional crossover scale N_* for all-distance bar_Cp, NOT |x|>3 tail):
    Plotted |x|<=2 positive excess sum (Fig. 4b, N=144; subtracting 9*Delta_d^2, noting Cp(sqrt(2))<=0 omitted) = 0.07328
    With tail = 7.20e-05: conditional N_* ~ 1018 (L_* ~ 31.9)
    Corresponding short-range share of all-distance bar_Cp: ~87.6% (N=144), ~77.9% (N=288)

==============================================================================
PART 2: PROPOSITION 2 — UNPAIRED C4-SYMMETRIZED UHF FILLED STRIPES (delta=1/6)
==============================================================================
  U=10 12x12: E_HF=-0.54244, gap=0.889, Cp(0)=0.03719, Cp(1)=0.00121, barCp=3.317e-04 (N*barCp=0.04777), tail>3=+1.65e-06, SR<=3=99.60%, lam0(M)=0.2121, |Fmix(5pi/6,0)|=0.0778, |Fmix(pi,0)|=0.0724
  U=10 24x24: E_HF=-0.54244, gap=0.889, Cp(0)=0.03719, Cp(1)=0.00121, barCp=8.293e-05 (N*barCp=0.04777), tail>3=+3.46e-07, SR<=3=99.60%, lam0(M)=0.2123, |Fmix(5pi/6,0)|=0.0389, |Fmix(pi,0)|=0.0362
  U=15 12x12: E_HF=-0.41611, gap=1.152, Cp(0)=0.04131, Cp(1)=0.00118, barCp=3.431e-04 (N*barCp=0.04941), tail>3=+4.86e-07, SR<=3=99.89%, lam0(M)=0.2211, |Fmix(5pi/6,0)|=0.0751, |Fmix(pi,0)|=0.0731
  U=15 24x24: E_HF=-0.41611, gap=1.152, Cp(0)=0.04131, Cp(1)=0.00118, barCp=8.578e-05 (N*barCp=0.04941), tail>3=+1.02e-07, SR<=3=99.89%, lam0(M)=0.2211, |Fmix(5pi/6,0)|=0.0376, |Fmix(pi,0)|=0.0366
  [PASS] Exact 1/N scaling of bar_Cp, 1/sqrt(N) scaling of F_mix(k), O(1) lam0(M), >99.5% SR(<=3) verified!

==============================================================================
PART 3: EXACT 3x4 ED (delta=1/6), PROPOSITION 1b, ANDERSON BOUNDS & QMC CHECK
==============================================================================
  Exact Anderson cluster TDL lower bounds at n=5/6:
    2x2: U=10 => e_0 >= -1.175023, U=15 => e_0 >= -1.017670
    3x2: U=10 => e_0 >= -1.136838, U=15 => e_0 >= -0.985737
  3x4 ED U= 4: E/N=-1.146842, D=0.09025, Sz1=-0.03658, SpSm/(2Sz)=1.00000
    Cp0=0.00554 = (-Sz/4:+0.00914) + (Cc1/16:-0.00352) + (T3:-0.00008)  |  star: Cov_c/16=+0.00006, -Sz_star/4=+0.00548 (err=8.67e-19)
    Cp1=0.00345 = (-S+S-/16:+0.00457) + (Thop:-0.00112)  |  Cp0/(4Cp1)=0.401, barCp=0.00211, SR(|x|<=1)=76.5%
    CP-AFQMC+BP (dBCS, Nw=96, 12blk): E_mix=-1.14476(0.00062), D_bp=0.09141, Cp0=0.00483(0.00042), Cp1=0.00375(0.00031), barCp=0.00218(0.00012)
  3x4 ED U=10: E/N=-0.828009, D=0.02890, Sz1=-0.05319, SpSm/(2Sz)=1.00000
    Cp0=0.01277 = (-Sz/4:+0.01330) + (Cc1/16:-0.00199) + (T3:+0.00146)  |  star: Cov_c/16=-0.00024, -Sz_star/4=+0.01301 (err=3.47e-17)
    Cp1=0.00896 = (-S+S-/16:+0.00665) + (Thop:+0.00231)  |  Cp0/(4Cp1)=0.356, barCp=0.00469, SR(|x|<=1)=86.4%
    CP-AFQMC+BP (dBCS, Nw=96, 12blk): E_mix=-0.82559(0.00228), D_bp=0.03006, Cp0=0.01060(0.00103), Cp1=0.00897(0.00134), barCp=0.00432(0.00061)
  3x4 ED U=15: E/N=-0.726544, D=0.01417, Sz1=-0.05684, SpSm/(2Sz)=1.00000
    Cp0=0.01478 = (-Sz/4:+0.01421) + (Cc1/16:-0.00158) + (T3:+0.00215)  |  star: Cov_c/16=-0.00025, -Sz_star/4=+0.01503 (err=2.26e-17)
    Cp1=0.01018 = (-S+S-/16:+0.00710) + (Thop:+0.00308)  |  Cp0/(4Cp1)=0.363, barCp=0.00513, SR(|x|<=1)=90.1%
    CP-AFQMC+BP (dBCS, Nw=96, 12blk): E_mix=-0.72093(0.00251), D_bp=0.01330, Cp0=0.01632(0.00115), Cp1=0.00434(0.00112), barCp=0.00310(0.00045)
  Explicit strictly SU(2)-invariant 3x4 states at delta=1/6 (disproving ratio<=1/2 at delta=1/6):
    SU(2) Gutz-FS (g=0.5)               : Cp(0)=+0.00434, Cp(1)=+0.00154, Cp(0)/(4Cp(1))=+0.705 [SpSm/(2Sz)=1.00000]
    SU(2) Gutz-FS (g=0.0)               : Cp(0)=+0.01328, Cp(1)=+0.00681, Cp(0)/(4Cp(1))=+0.488 [SpSm/(2Sz)=1.00000]
    SU(2) Gutz(0.1)+NN-Jastrow(v=+1.0)  : Cp(0)=-0.02893, Cp(1)=-0.00118, Cp(0)/(4Cp(1))=+6.137 [SpSm/(2Sz)=1.00000]
  [PASS] Prop. 1b verified to <1e-15, SU(2) counterexample >0.50 confirmed, |x|<=1 share rises 76.5%->86.4%->90.1%!

==============================================================================
PART 4A: 12x6 CP-AFQMC+BP TRIAL-STATE & INDEPENDENT-SEED AUDIT (Nw=128, 10 blks/sd)
==============================================================================
  Run                       anc          E_mix   D_bp        Cs_su2       Cc   tail>3 (1e-4)   anom>3 (1e-4)
  U10_12x6_Stripe_s1       36.5 -0.76391(139) 0.0275 0.01136( 48)  0.00276   -0.09( 0.49)   +0.00( 0.00)
  U10_12x6_Stripe_s2       33.5 -0.76761(153) 0.0266 0.00964( 62)  0.00216   -0.54( 0.25)   +0.00( 0.00)
  U10_12x6_FreeFerm_s1     30.8 -0.77455(114) 0.0256 0.00646( 63)  0.00151   -0.15( 0.66)   +0.00( 0.00)
  U10_12x6_Str+dBCS_s1     37.8 -0.76360(279) 0.0277 0.01094( 60)  0.00242   +1.60( 0.64)   +0.24( 0.40)
  U10_12x6_Str+dBCS_s2     31.5 -0.76860(279) 0.0259 0.00897( 48)  0.00209   +0.91( 0.67)   -0.33( 0.53)
  U10_12x6_dBCS_s1         32.2 -0.77407(131) 0.0256 0.00599( 39)  0.00156   +3.85( 2.40)   +1.25( 0.66)
  U15_12x6_Stripe_s1       27.8 -0.66254(265) 0.0129 0.01317( 85)  0.00303   -0.35( 0.58)   +0.00( 0.00)
  U15_12x6_FreeFerm_s1     24.3 -0.66947( 71) 0.0139 0.00617( 81)  0.00130   -0.89( 1.89)   +0.00( 0.00)
  U15_12x6_Str+dBCS_s1     26.0 -0.65951(138) 0.0135 0.01139( 48)  0.00215   +0.17( 0.50)   +0.08( 0.14)
  U15_12x6_Str+dBCS_s2     27.0 -0.66250( 94) 0.0135 0.01109(140)  0.00274   -0.29( 0.82)   +0.49( 0.33)
  U15_12x6_dBCS_s1         25.3 -0.66754(181) 0.0135 0.00825(175)  0.00155   -4.84( 7.52)   -6.74( 7.91)

==============================================================================
PART 4B: 12x12 CP-AFQMC+BP TRIAL-STATE & ANCESTOR AUDIT (Nw=48, 6 blks/sd)
==============================================================================
  Run                       anc          E_mix   D_bp        Cs_su2       Cc   tail>3 (1e-4)   anom>3 (1e-4)
  U10_12x12_Stripe_s1      10.7 -0.75954(277) 0.0263 0.01102( 88)  0.00306   -0.07( 0.68)   +0.00( 0.00)
  U10_12x12_Str+dBCS_s1     9.0 -0.75451(217) 0.0276 0.00976( 52)  0.00185   +0.14( 0.22)   +0.50( 0.29)
  U10_12x12_dBCS_s1         8.0 -0.77455(287) 0.0248 0.00294( 55)  0.00067   +1.35( 1.45)   +0.09( 0.31)
  U15_12x12_Stripe_s1       8.3 -0.65402(151) 0.0141 0.01372(156)  0.00364   +0.15( 0.13)   +0.00( 0.00)
  U15_12x12_Str+dBCS_s1     6.5 -0.65464(275) 0.0136 0.00974( 81)  0.00155   -0.07( 0.73)   +0.20( 0.20)
  U15_12x12_dBCS_s1         6.0 -0.66754(237) 0.0151 0.00435(111)  0.00088   -0.81( 1.17)   +0.35( 0.49)
  U4_12x12_Str+dBCS_s1     20.8 -1.07596( 92) 0.0865 0.00364( 20)  0.00135   +5.86( 0.23)   +5.26( 0.17)

==============================================================================
PART 4C: 12x12 SYMMETRY-RESTORED (2511.07566) vs BROKEN-SYMMETRY & >R=3 AUDIT
==============================================================================
  U4_12x12_Str+dBCS_s1   : Cp_sym(0)=0.0075 (broken=0.0044), barCp_sym= 7.06e-4, tail_sym>3= +5.97e-4, SR_sym<=3= 32.5%, Fmix_sym(5pi/6)=-0.2120, Fmix>3=-0.1797
  U10_12x12_Stripe_s1    : Cp_sym(0)=0.0143 (broken=0.0018), barCp_sym= 2.25e-4, tail_sym>3= +0.57e-4, SR_sym<=3= 79.8%, Fmix_sym(5pi/6)=-0.3847, Fmix>3=-0.6789
  U10_12x12_Str+dBCS_s1  : Cp_sym(0)=0.0178 (broken=0.0046), barCp_sym= 2.40e-4, tail_sym>3= +0.24e-4, SR_sym<=3= 91.9%, Fmix_sym(5pi/6)=-0.1221, Fmix>3=-0.1569
  U10_12x12_dBCS_s1      : Cp_sym(0)=0.0123 (broken=0.0095), barCp_sym= 2.36e-4, tail_sym>3= +0.64e-4, SR_sym<=3= 78.2%, Fmix_sym(5pi/6)=-0.1167, Fmix>3=-0.2162
  U15_12x12_Stripe_s1    : Cp_sym(0)=0.0259 (broken=0.0055), barCp_sym= 2.58e-4, tail_sym>3= +0.09e-4, SR_sym<=3= 97.1%, Fmix_sym(5pi/6)=-0.1350, Fmix>3=-0.6408
  U15_12x12_Str+dBCS_s1  : Cp_sym(0)=0.0205 (broken=0.0054), barCp_sym= 1.44e-4, tail_sym>3= -0.31e-4, SR_sym<=3=117.5%, Fmix_sym(5pi/6)=+0.4642, Fmix>3=+0.0000
  U15_12x12_dBCS_s1      : Cp_sym(0)=0.0106 (broken=0.0083), barCp_sym= 0.46e-4, tail_sym>3= -0.99e-4, SR_sym<=3=272.3%, Fmix_sym(5pi/6)=-0.2561, Fmix>3=+0.0000

ALL CHECKS PASSED in 210.7s.
```

## Sources

Only sources directly downloaded and inspected during this investigation are listed:

1. C. Roth, A. Chen, A. Sengupta, and A. Georges, *Superconductivity in the two-dimensional Hubbard model revealed by neural quantum states* (`arXiv:2511.07566v1`, Nov 2025; revised `arXiv:2511.07566v2`, Dec 22, 2026, manuscript title *Studying the interplay between superconductivity and magnetism on large two-dimensional Hubbard clusters using neural quantum states*), <https://arxiv.org/abs/2511.07566>.
2. B.-X. Zheng, C.-M. Chung, P. Corboz, G. Ehlers, M.-P. Qin, R. M. Noack, H. Shi, S. R. White, S. Zhang, and G. K.-L. Chan, *Stripe order in the underdoped region of the two-dimensional Hubbard model*, Science **358**, 1155–1160 (2017), DOI: `10.1126/science.aam7127`, `arXiv:1701.00054`, <https://arxiv.org/abs/1701.00054>.
3. K. Ido, T. Ohgoe, and M. Imada, *Competition among various charge-inhomogeneous states and $d$-wave superconducting state in Hubbard models on square lattices*, Phys. Rev. B **97**, 045138 (2018), DOI: `10.1103/PhysRevB.97.045138`, `arXiv:1712.05490`, <https://arxiv.org/abs/1712.05490>.
4. A. S. Darmawan, Y. Nomura, Y. Yamaji, and M. Imada, *Stripe and superconducting order competing in the Hubbard model on a square lattice studied by a combined variational Monte Carlo and tensor network method*, Phys. Rev. B **98**, 205132 (2018), DOI: `10.1103/PhysRevB.98.205132`, `arXiv:1808.06327`, <https://arxiv.org/abs/1808.06327>.
5. L. F. Tocchio, A. Montorsi, and F. Becca, *Metallic and insulating stripes and their relation with superconductivity in the doped Hubbard model*, SciPost Phys. **7**, 021 (2019), DOI: `10.21468/SciPostPhys.7.2.021`, `arXiv:1905.02658`, <https://arxiv.org/abs/1905.02658>.
6. B. Ponsioen, S. S. Chung, and P. Corboz, *Period 4 stripe in the extended two-dimensional Hubbard model*, Phys. Rev. B **100**, 195141 (2019), DOI: `10.1103/PhysRevB.100.195141`, `arXiv:1907.01909`, <https://arxiv.org/abs/1907.01909>.
7. M. Qin, C.-M. Chung, H. Shi, E. Vitali, C. Hubig, U. Schollwöck, S. R. White, and S. Zhang, *Absence of superconductivity in the pure two-dimensional Hubbard model*, Phys. Rev. X **10**, 031016 (2020), DOI: `10.1103/PhysRevX.10.031016`, `arXiv:1910.08931`, <https://arxiv.org/abs/1910.08931>.
8. S. Sorella, *The phase diagram of the Hubbard model by Variational Auxiliary Field quantum Monte Carlo*, `arXiv:2101.07045` (2021/2022), <https://arxiv.org/abs/2101.07045>.
9. H. Xu, H. Shi, E. Vitali, M. Qin, and S. Zhang, *Stripes and spin-density waves in the doped two-dimensional Hubbard model: ground state phase diagram*, Phys. Rev. Research **4**, 013239 (2022), DOI: `10.1103/PhysRevResearch.4.013239`, `arXiv:2112.02187`, <https://arxiv.org/abs/2112.02187>.
10. H. Xu, C.-M. Chung, M. Qin, U. Schollwöck, S. R. White, and S. Zhang, *Coexistence of superconductivity with partially filled stripes in the Hubbard model*, Science **384**, eadh7691 (2024), DOI: `10.1126/science.adh7691`, `arXiv:2303.08376`, <https://arxiv.org/abs/2303.08376>.
11. R. Rende, L. L. Viteritti, and A. Georges, *Superconductivity in the $t$-$t'$ Hubbard Model from Symmetry-Preserving Neural-Network Quantum States*, `arXiv:2608.12465` (2026), <https://arxiv.org/abs/2608.12465>.
12. A. Chen, R. Chi, J. Gray, S.-J. Du, and G. K.-L. Chan, *Extreme competition between stripes and superconductivity in the hole-doped Hubbard model*, `arXiv:2610.30321` (2026), <https://arxiv.org/abs/2610.30321>.
13. H. Shang and J. Yang, *Multi-reference variational states resolve stripe selection and local $d$-wave pairing in the Hubbard model*, `arXiv:2611.16430` (2026), <https://arxiv.org/abs/2611.16430>.
14. R. Chi, A. Chen, and G. K.-L. Chan, *Scalable Simulation of Strongly Correlated Fermions with Neural Gaussian Tensor Networks*, `arXiv:2611.26604` (2026), <https://arxiv.org/abs/2611.26604>.
15. F.-Y. Kuang, *Joint Bragg-weight ceilings for uniform d-wave pairing and spin or charge stripes at one-sixth doping*, OpenRSI Physics Commons Issue #13920 (accepted Dec 30, 2026), <https://github.com/OpenRSI-Foundation/physics-commons/issues/13920>.

## Comparison with known results

### Earlier-Submission Check (GitHub Issues API, 2026-12-31)

Querying `OpenRSI-Foundation/physics-commons` for `"PC-5484"` and `"PC-005484"` returned two issues:
1. **Issue #13920 (`closed`, `accepted`, F.-Y. Kuang, Dec 29–30, 2026):** *Joint Bragg-weight ceilings for uniform d-wave pairing and spin or charge stripes at one-sixth doping* (`partial result`). Proves three simultaneous universal thermodynamic-limit upper-bound inequalities $I_d + C(g I_{\text{stripe}} + B U D / 2) \le C^2$ (e.g., $I_d + 0.400(0.35 I_{\text{stripe}} + 0.017 (U/t) D) \le 0.160$) valid for arbitrary ground states at $U/t = 10, 15$ without assuming symmetry breaking, period, or factorization. As noted there, these are necessary macroscopic ceilings that neither imply positive order nor exclude weak $O(10^{-4})$ coexistence. Our contribution is strictly complementary: we derive exact short-range pair-correlation identities (Propositions 1a, 1b, 2, 3), exact $3\times 4$ ED and Anderson cluster energy bounds, exact Nambu-Slater QR BP and Submatrix HS theorems, and a quantitative diagnostic audit of fixed-trial CP-AFQMC+BP.
2. **Issue #14986 (`open`, `needs-changes`):** The earlier version of this submission, whose three reviewer revision requests are addressed in full here (see `CHANGES.md`).

### Comparison with `arXiv:2511.07566` (v1 & v2) and Prior Hubbard Literature

1. **Posing source `arXiv:2511.07566` (`v1`, Nov 2025; `v2`, Dec 22, 2026):**
   - `v1` reported single-size $12\times 12$ HFPS calculations at $U/t=10$ ($E/N=-0.76179(5)$, $\sigma^2/N=0.06394$) and $U/t=15$ ($E/N=-0.66690(5)$, $\sigma^2/N=0.05883$), with $C_s(5\pi/6,\pi) \approx 0.0104\text{--}0.0108$ and $p(5\pi/6,0) \approx 0.123$ ($U=10$) and $0.099$ ($U=15$). Propositions 1a and 2 prove that single-size $12\times 12$ $F_{\text{mix}}$ amplitudes of $0.075\text{--}0.096$ also arise without superconductivity in both a $\delta=0$ Heisenberg Mott insulator (null magnitude benchmark) and symmetry-projected unpaired $\delta=1/6$ UHF filled stripes.
   - `v2` omitted $U/t=15$ from all figures (retaining only its $12\times 12$ energy in Table XV) and added $12\sqrt{2}\times 12\sqrt{2}$ ($N=288$) at $U/t=10$, finding $C_s(\pi,5\pi/6) = 0.0104 \to 0.0117$ and a real-space $|\mathbf{x}|>3$ tail $\bar C_p(|\mathbf{x}|>3) \approx 0.72(3)\times 10^{-4}$ (horizontal tail lines at $6.86\times 10^{-5}$ on $N=144$ and $7.00\times 10^{-5}$ on $N=288$ in Fig. 4b). Table VI ($12\times 12, U=10$) places Pure Stripe ($E_{\text{gfmc}}=-0.7598(2)$), Uniform SC ($-0.7599(2)$), and SC/Stripe ($-0.7620(1)$) within $0.0022t$, whereas Table XIII ($16\times 16, U=8, t'=0, \delta=1/8$) places HFPS ($-0.7515(1)$, $\sigma^2/N=0.06379$) $0.0107t$ above extrapolated NN-GPEPS ($-0.7622(7)$). Our Proposition 1b shows that Fig. 4b's $C_p(0) = 0.05387\text{--}0.05626$ lies below the $\mathrm{SU}(2)$-achievable ceiling $35/576 = 0.060764$ and that $C_p(0)/(4C_p(1))$ alone cannot diagnose $\mathrm{SU}(2)$ breaking at $\delta = 1/6$; Proposition 3 provides the exact short-range-subtracted momentum estimator $c_m^{>R}(\mathbf{k})$ and clarifies that the conditional crossover scale $N_* \sim 1018$ applies to all-distance $\bar C_p$ and unmasked $F_{\text{mix}}$ (e.g., `v2` Fig. 8), not to the $|\mathbf{x}|>3$ tail average in Fig. 4b.
2. **Prior $U/t=10, \delta=1/6, t'=0$ and broader $t'=0$ Hubbard benchmarks:**
   - **Ido, Ohgoe, and Imada (2018)** (`arXiv:1712.05490`) and **Darmawan, Nomura, Yamaji, and Imada (2018)** (`arXiv:1808.06327`) studied $U/t=10, t'=0$ with mVMC/TN/Lanczos, reporting filled $\lambda_c=6$ stripe energies at $\delta=1/6$ of $-0.7579(5)$ ($12\times 8$), $-0.7589(2)$ ($24\times 8$), and $-0.7601(9)$ ($12\times 16$), with strong stripe/uniform-SC competition and suppressed pairing inside filled stripes.
   - **Tocchio, Montorsi, and Becca (2019)** (`arXiv:1905.02658`), **Ponsioen, Chung, and Corboz (2019)** (`arXiv:1907.01909`), **Qin et al. (2020)** (`arXiv:1910.08931`), **Sorella (2022)** (`arXiv:2101.07045`), **Xu et al. (2022)** (`arXiv:2112.02187`), and **Xu et al. (2024)** (`arXiv:2303.08376`) established filled-stripe dominance and suppressed pairing at $t'=0$ for $U/t \le 8\text{--}10$ and highlighted the necessity of self-consistent trial states and pinning-field extrapolation in CP-AFQMC — directly consistent with our Part 4 diagnostic showing that fixed-trial CP-AFQMC+BP at $\tau_{\text{bp}} = 1.0$ suffers severe trial-state bias and ancestor collapse at $U/t = 10, 15$.
   - **Late-2026 NQS/TNS studies** (`arXiv:2608.12465`, `arXiv:2610.30321`, `arXiv:2611.16430`, `arXiv:2611.26604`) emphasize $O(10^{-3}t)$ phase competition at $U/t=8$ and sensitive dependence of magnetic and pairing orders on variational accuracy, initialization, and boundary conditions.
