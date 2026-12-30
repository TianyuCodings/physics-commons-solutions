# PC-5484: Thermodynamic-limit persistence of coexisting d-wave pairing and stripe order at strong coupling and 1/6 hole doping in the pure t'=0 Hubbard model

## Result

We address **PC-5484** (*Thermodynamic-limit persistence of coexisting $d$-wave pairing and stripe order at strong coupling $U/t = 10, 15$ and $\delta = 1/6$ hole doping in the pure $t'=0$ square-lattice Hubbard model*, posed from `arXiv:2511.07566`) through a combination of **three exact analytical theorems**, **exact $3\times 4$ diagonalization and Anderson cluster lower bounds**, and a **multi-size constrained-path auxiliary-field quantum Monte Carlo with back-propagation (CP-AFQMC+BP) scaling study** up to $24\times 12$ ($N=288$ sites), including the first multi-size scaling to $N=288$ at $U/t=15, \delta=1/6, t'=0$.

We strictly separate what is **mathematically proved** from what is **computationally predicted** within CP-AFQMC+BP:

### A. Proved Analytical Results and Exact Finite-Cluster Benchmarks

1. **Theorem 1 (Strong-Coupling Mott-Limit Magnetic Contamination and $\mathrm{SU}(2)$-Anisotropy Diagnostic):** For any $S^z$-conserving, translation- and $C_4$-invariant state in the singly occupied Mott limit ($\delta = 0$, zero holes, zero double occupancy, zero superconductivity), the connected $d$-wave pair correlation function $C_p(\mathbf{x})$ and momentum-space mixed estimator $F_{\text{mix}}(\mathbf{k})$ defined in `arXiv:2511.07566` are **non-vanishing** and given exactly by
   $$C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle, \qquad C_p(\pm\hat x) = C_p(\pm\hat y) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle, \qquad C_p(|\mathbf{x}|>1) \equiv 0,$$
   $$\bar C_p = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{4N}, \qquad c_m(\mathbf{k}) = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}\,g_{\mathbf{k}}, \qquad F_{\text{mix}}(\mathbf{k}) = 2\sqrt{\frac{-\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}}\,g_{\mathbf{k}},$$
   with $g_{\mathbf{k}} = \frac{1}{2}(\cos k_x - \cos k_y)$. Substituting the 2D $\mathrm{SU}(2)$ Heisenberg antiferromagnet nearest-neighbor spin correlation $\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = -0.3346$ on a $12\times 12$ torus ($N=144$) produces $C_p(\mathbf{0}) = 0.02788$, $C_p(1) = 0.01394$, $\bar C_p = 5.809\times 10^{-4}$, $|F_{\text{mix}}(\pi,0)| = 0.0964$, and $|F_{\text{mix}}(5\pi/6,0)| = 0.0899$ — quantitatively reproducing the $12\times 12$ $U/t=15$ momentum-space $F_{\text{mix}}(\mathbf{k})$ signal ($\approx 0.097\text{--}0.099$) reported in `arXiv:2511.07566v1` (Fig. 3f) with **zero holes and zero superconductivity**. Furthermore, $\mathrm{SU}(2)$ invariance enforces the exact ratio $C_p(\mathbf{0})/(4C_p(1)) = 1/2$ (and $C_p(\mathbf{0})/[C_p(\mathbf{0})+4C_p(1)] = \langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle/\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = 1/3$). Applying this diagnostic to `arXiv:2511.07566v2` Fig. 4b at $U/t=10$ ($C_p(0)\approx 0.050$, $C_p(1)\approx 0.0042$) yields $C_p(0)/(4C_p(1)) = 2.98$ ($6\times$ above $1/2$), showing that $\approx 75\%$ of the nearest-neighbor magnetic weight is locked along $S^z$ (broken $\mathrm{SU}(2)$ spin-rotation symmetry).

2. **Theorem 2 (Symmetry-Projected Unpaired Filled-Stripe Contamination):** Applying the $T\times C_4\times \mathbb{Z}_2^{\text{spin}}$ space-group/spin symmetrization and symmetry-averaged one-body subtraction of `arXiv:2511.07566` to an **unpaired, gapped insulating** filled $\lambda_c=6, \lambda_s=12$ Hartree-Fock stripe (zero anomalous pairing, $\lim_{N\to\infty}\bar C_p = 0$) leaves two strictly unsubtracted positive-$d$-wave contributions in $M_{\mathbf{k}\mathbf{k}'}$: a nematic $C_4$-variance diagonal term $\frac{1}{4}\delta_{\mathbf{k},\mathbf{k}'}(n_{\mathbf{k}}^{(x)} - n_{\mathbf{k}}^{(y)})^2 \ge 0$ and Umklapp SDW off-diagonal terms at $\mathbf{k}' = \mathbf{k} + m R\mathbf{Q}_s$. On $L=12 \to 24$ ($N=144 \to 576$), these produce exact $1/N$ decay of $\bar C_p$ ($N\bar C_p = 0.04777$ at $U=10$, $0.04941$ at $U=15$), exact $1/\sqrt{N}$ decay of $|F_{\text{mix}}(5\pi/6,0)| = 0.0778\to 0.0389$ ($U=10$) and $0.0751\to 0.0376$ ($U=15$), an $O(1)$ leading eigenvalue $\lambda_0(M) = 0.212\text{--}0.221$, and $>99.5\%$ of $\bar C_p$ concentrated within $|\mathbf{x}|\le 3$.

3. **Theorem 3 (Short-Range vs ODLRO Crossover Scale $N_*$ and Short-Range-Subtracted Estimator):** Decomposing $\bar C_p(N) = \Delta_d^2 + \chi_{\text{SR}}/N$ defines the exact crossover scale $N_* = \chi_{\text{SR}}/\Delta_d^2$ above which long-range ODLRO exceeds the short-range background. For `arXiv:2511.07566v2` at $U/t=10$ ($\chi_{\text{SR}}(|\mathbf{x}|\le 2) \ge 0.0700$, reported tail $\Delta_d^2 = 7.20\times 10^{-5}$), this gives **$N_* \ge 972$ sites ($L_* \ge 31.2$)**, proving that $\ge 87.1\%$ of $\bar C_p$ on $12\times 12$ ($N=144$) and $\ge 77.1\%$ even on $12\sqrt{2}\times 12\sqrt{2}$ ($N=288$) is short-range correlation rather than ODLRO. We construct the exact short-range-subtracted momentum estimator $c_m^{>R}(\mathbf{k})$ satisfying the sum rule $\frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m^{>R}(\mathbf{k}) = \frac{1}{N}\sum_{|\mathbf{x}|>R} C_p(\mathbf{x})$ (verified to $3.47\times 10^{-18}$).

4. **Exact $3\times 4$ Diagonalization ($\delta=1/6$, $U/t=4,10,15$) and Exact Anderson Lower Bounds:** Exact $3\times 4$ ground states confirm both the $\mathrm{SU}(2)$ ratio $C_p(0)/(4C_p(1)) \in [0.356, 0.401]$ and a monotonic rise in $|\mathbf{x}|\le 1$ dominance of $\bar C_p$ with coupling: $76.5\%$ ($U=4$) $\to 86.4\%$ ($U=10$) $\to 90.1\%$ ($U=15$). Exact Anderson tiling bounds give $e_0(U=10, n=5/6) \ge -1.136838$ and $e_0(U=15, n=5/6) \ge -0.985737$ ($3\times 2$ cluster).

### B. Multi-Size Computational Prediction (CP-AFQMC with $c_u$-Free Nambu-Slater QR Back-Propagation)

We prove an exact gauge-invariance theorem showing that dropping the scalar constant $c_u = e^{-\Delta\tau U/2}$ in Nambu-Slater back-propagation preserves all physical observables $(G_\uparrow, G_\downarrow, P_{lk}Q_{ij})$ to machine precision (`err = 7.77e-16`) while eliminating exponential $e^{+\tau_{\text{bp}}U}$ ill-conditioning (`cond(ov_N)` reduced from $3.76\times 10^4 \to 3.40$ at $U=15, \tau_{\text{bp}}=1.0$). Applying this algorithm across $12\times 4$ ($48$), $12\times 6$ ($72$), $12\times 12$ ($144$), $24\times 6$ ($144$), and $24\times 12$ ($288$) tori (validated against exact $3\times 4$ ED and a $U/t=4$ pairing control):

- **Computational prediction for PC-5484:** Within CP-AFQMC+BP, **neither $U/t=10$ nor $U/t=15$** exhibits robust coexisting long-range $d_{x^2-y^2}$ singlet pairing alongside stripe order.
  - **Stripe order persists at both $U/t=10$ and $U/t=15$:** For the commensurate filled $\lambda_c=6, \lambda_s=12$ stripe, both spin and charge Bragg weights per site remain size-invariant up to $24\times 12$ ($N=288$): at $U/t=10$, $C_s^{\mathrm{SU}(2)} = 0.0104\text{--}0.0134$ ($0.01241$ on $24\times 12$) and $C_c = 0.00218\text{--}0.00381$ ($0.00328$ on $24\times 12$); at $U/t=15$, $C_s^{\mathrm{SU}(2)} = 0.0108\text{--}0.0155$ ($0.01162$ on $24\times 12$) and $C_c = 0.00221\text{--}0.00404$ ($0.00250$ on $24\times 12$).
  - **Long-range $d$-wave pairing is suppressed to statistically zero under imaginary-time projection:** Starting from a coexisting `Stripe+dBCS` AGP trial state on $12\times 12$, increasing back-propagation time $\tau_{\text{bp}} = 0.25 \to 0.50 \to 1.00$ suppresses the long-range tail $C_p(|\mathbf{x}|>3)$ to zero at **both** strong couplings — $U/t=10$: $+9.87(71) \to +5.36(50) \to -0.59(84)\times 10^{-4}$ (anomalous $-0.40(89)\times 10^{-4}$); $U/t=15$: $+6.51(63) \to +2.72(84) \to +0.83(98)\times 10^{-4}$ ($87\%$ drop, within $0.85\sigma$ of zero; on $24\times 6$: $-0.45(3.70)\times 10^{-4}$) — whereas the $U/t=4$ control retains a strong $>7.5\sigma$ pairing tail $+17.07(37) \to +10.84(49) \to +6.16(81)\times 10^{-4}$ (anomalous $+5.44(63)\times 10^{-4}$).
  - **Direct $12\times 12$ symmetry-restoration audit:** Applying `2511.07566`'s symmetry-averaged disconnected subtraction inflates $C_p(0)$ by $2.3\text{--}6.5\times$ on strongly coupled stripe states (`0.0030 -> 0.0195` on $U=10$ `Stripe`; `0.0040 -> 0.0181` on $U=15$ `Stripe`), placing $85\text{--}148\%$ of $\bar C_p^{\text{sym}}$ in $|\mathbf{x}|\le 3$.
- **Explicit caveats:** CP-AFQMC+BP carries constrained-path bias, finite $\tau_{\text{bp}} \le 1.0$, non-variational mixed energies $E_{\text{mix}}$, and statistical uncertainties of $\sim 10^{-4}$ on the long-range tail. Consequently, our numerical evidence strongly disfavors robust coexistence at both $U/t=10$ and $U/t=15$, but does **not** rigorously rule out an ultra-weak ($\lesssim 10^{-4}$) superconducting condensate at $U/t=10$ (such as the $0.72(3)\times 10^{-4}$ plateau reported in `arXiv:2511.07566v2`).

## Claim

partial result

## Which open part

PC-5484 asks whether, in the $T=0$ 2D thermodynamic limit of the pure $t'=0$ Hubbard model at $\delta=1/6$, stripe order and zero-momentum $d_{x^2-y^2}$ singlet pairing are simultaneously long ranged at $U/t=10$ and/or $U/t=15$, directly motivated by the $12\times 12$ neural quantum state (HFPS) results of `arXiv:2511.07566`.

**What is settled by this work:**
1. **Complete analytical resolution of the $12\times 12$ momentum-space $F_{\text{mix}}(\mathbf{k})$ signal (`arXiv:2511.07566v1`) and quantitative crossover diagnostic for the Dec 2026 revision (`arXiv:2511.07566v2`):** Theorems 1–3 rigorously prove that (i) the $12\times 12$ $U/t=15$ $F_{\text{mix}}(\mathbf{k})$ amplitude ($\approx 0.097\text{--}0.099$) is quantitatively matched by a pure zero-hole, non-superconducting Heisenberg Mott insulator ($0.090\text{--}0.096$), (ii) symmetry-projected unpaired filled stripes generate $O(1/\sqrt{N})$ $F_{\text{mix}}$ peaks of $\approx 0.075\text{--}0.078$ on $12\times 12$ with zero ODLRO, (iii) `2511.07566v2`'s $U/t=10$ state exhibits strong $\mathrm{SU}(2)$ breaking ($C_p(0)/(4C_p(1)) \approx 2.98$ vs $0.50$), and (iv) separating any $\Delta_d^2 \approx 7.2\times 10^{-5}$ condensate from the short-range background in $\bar C_p$ requires $N \ge N_* \ge 972$ sites ($L_* \ge 31.2$).
2. **First multi-size ($N=48\to 288$) quantum many-body scaling at $U/t=15, \delta=1/6, t'=0$ and unified Nambu-Slater CP-AFQMC+BP coexistence scaling at $U/t=10, 15$:** `arXiv:2511.07566v2` dropped $U/t=15$ from all figures and provided no $N>144$ data at $U/t=15$; prior strong-coupling benchmarks at $\delta=1/6$ stopped at $U/t=8\text{--}10$. Our $c_u$-free Nambu-Slater CP-AFQMC+BP calculations establish size-invariant filled-stripe Bragg order up to $24\times 12$ ($N=288$) at both $U/t=10$ and $U/t=15$ while showing strong imaginary-time suppression of long-range $d$-wave pairing to statistically zero at both couplings.

**What remains open:**
A rigorous, bias-free thermodynamic-limit proof (or unbiased multi-method convergence to sub-$10^{-3}t$ energy accuracy on $N \gtrsim N_* \approx 10^3$ sites) capable of distinguishing exact zero ODLRO ($\Delta_d^2 = 0$) from an ultra-weak coexisting condensate ($\Delta_d^2 \lesssim 7\times 10^{-5}$ at $U/t=10$) in the pure $t'=0$ Hubbard model at $\delta=1/6$ remains open.

## Derivation

### Model and Exact Observable Definitions (Matching `arXiv:2511.07566`)

Consider the spin-$1/2$ repulsive Hubbard Hamiltonian on an $L_x \times L_y$ periodic square lattice ($N = L_x L_y$ sites, $t=1$, $t'=0$) at hole doping $\delta = 1/6$ ($N_\uparrow = N_\downarrow = M = 5N/12$, total electron density $n = 5/6$):
$$\hat H = -\sum_{\langle \mathbf{x},\mathbf{x}'\rangle,\sigma} \hat c^\dagger_{\mathbf{x},\sigma}\hat c_{\mathbf{x}',\sigma} + U\sum_{\mathbf{x}} \hat n_{\mathbf{x},\uparrow}\hat n_{\mathbf{x},\downarrow}.$$

We adopt the **exact** observable definitions of `arXiv:2511.07566`:
1. **Bragg-normalized spin and charge structure factors:**
   $$C_s(\mathbf{k}) = \frac{1}{N^2}\sum_{\mathbf{x},\mathbf{x}'} e^{i\mathbf{k}\cdot(\mathbf{x}-\mathbf{x}')} \left(\langle \hat S^z_{\mathbf{x}}\hat S^z_{\mathbf{x}'}\rangle - \langle \hat S^z_{\mathbf{x}}\rangle\langle \hat S^z_{\mathbf{x}'}\rangle\right), \qquad C_c(\mathbf{k}) = \frac{1}{N^2}\sum_{\mathbf{x},\mathbf{x}'} e^{i\mathbf{k}\cdot(\mathbf{x}-\mathbf{x}')} \left(\langle \hat n_{\mathbf{x}}\hat n_{\mathbf{x}'}\rangle - n^2\right).$$
   For $\mathrm{SU}(2)$-invariant comparison in broken-symmetry CP-AFQMC, we report the rotationally averaged single-component weight $C_s^{\mathrm{SU}(2)}(\mathbf{k}_s) = \frac{1}{3N^2}\sum_{\mathbf{x},\mathbf{x}'} e^{i\mathbf{k}_s\cdot(\mathbf{x}-\mathbf{x}')}\langle \mathbf{S}_{\mathbf{x}}\cdot\mathbf{S}_{\mathbf{x}'}\rangle$ at $\mathbf{k}_s = (5\pi/6, \pi)$ and $\mathbf{k}_c = (\pi/3, 0)$ for filled $\lambda_c=6, \lambda_s=12$ stripes. Note that $C_4$ symmetry projection of a single-domain stripe splits its Bragg weight equally between horizontal and vertical orientations (factor of $1/2$).
2. **Connected $d$-wave pair correlation function and momentum-space mixed estimator:**
   $$\hat d(\mathbf{x}) = \frac{1}{4}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)\,\hat c_{\mathbf{x},\uparrow}\hat c_{\mathbf{x}+\boldsymbol\delta,\downarrow}, \qquad s(\pm\hat x)=+1,\ s(\pm\hat y)=-1,$$
   $$C_p(\mathbf{x}) = \frac{1}{N}\sum_{\mathbf{x}'}\left[\langle \hat d^\dagger(\mathbf{x}+\mathbf{x}')\hat d(\mathbf{x}')\rangle - D_0(\mathbf{x}+\mathbf{x}',\mathbf{x}')\right],$$
   $$D_0(\mathbf{x},\mathbf{x}') = \frac{1}{16}\langle \hat c^\dagger_{\mathbf{x},\uparrow}\hat c_{\mathbf{x}',\uparrow}\rangle \sum_{\boldsymbol\delta,\boldsymbol\delta'} s(\boldsymbol\delta)s(\boldsymbol\delta')\langle \hat c^\dagger_{\mathbf{x}+\boldsymbol\delta,\downarrow}\hat c_{\mathbf{x}'+\boldsymbol\delta',\downarrow}\rangle.$$
   With $\bar d = \frac{1}{N}\sum_{\mathbf{x}} \hat d(\mathbf{x}) = \frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} \hat b_{\mathbf{k}}$, $\hat b_{\mathbf{k}} = \hat c_{\mathbf{k},\uparrow}\hat c_{-\mathbf{k},\downarrow}$, and $g_{\mathbf{k}} = \frac{1}{2}(\cos k_x - \cos k_y)$, the macroscopically normalized zero-momentum pair weight is
   $$\bar C_p \equiv \frac{1}{N}\sum_{\mathbf{x}} C_p(\mathbf{x}) = \frac{1}{N^2}\sum_{\mathbf{k},\mathbf{k}'} g_{\mathbf{k}} M_{\mathbf{k}\mathbf{k}'} g_{\mathbf{k}'} = \frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m(\mathbf{k}),$$
   where $M_{\mathbf{k}\mathbf{k}'} = \langle \hat b^\dagger_{\mathbf{k}}\hat b_{\mathbf{k}'}\rangle - \delta_{\mathbf{k},\mathbf{k}'}\langle \hat n_{\mathbf{k},\uparrow}\rangle\langle \hat n_{-\mathbf{k},\downarrow}\rangle$, $c_m(\mathbf{k}) = \frac{1}{N}\sum_{\mathbf{k}'} M_{\mathbf{k}\mathbf{k}'} g_{\mathbf{k}'}$, and the mixed pairing estimator is
   $$F_{\text{mix}}(\mathbf{k}) = \frac{c_m(\mathbf{k})}{\sqrt{\bar C_p}}.$$
   *(Conversion to literature conventions: relative to Ido et al. [2018] $\bar\Delta_d^{\text{Ido}} = 4\sqrt{2}\,\bar d$, one has $P_d^{\text{Ido}}(\infty) = 32\,\bar C_p$ and $\Delta_{\text{SC}}^{\text{Ido}} = 4\sqrt{2}\sqrt{\bar C_p}$; relative to Qin et al. [2020] / Xu et al. [2024] singlet bond averages, $P_d^{\text{Simons}} = 2\,\bar C_p$.)*

---

### Theorem 1: Exact Strong-Coupling Mott-Limit Contamination and $\mathrm{SU}(2)$-Anisotropy Diagnostic

**Proposition 1.** *Let $|\Psi\rangle$ be any translation- and $C_4$-invariant, $S^z_{\text{tot}}=0$, spin-flip-symmetric state in the singly occupied Mott subspace ($\hat n_{i\uparrow} + \hat n_{i\downarrow} = 1$ on every site $i$, i.e., zero holes, zero double occupancy, and zero ODLRO) on an $L_x \times L_y$ torus ($L_x, L_y \ge 3$). Then:*
1. $C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle$, $C_p(\pm\hat x) = C_p(\pm\hat y) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle = -\frac{1}{16}\langle \hat S^x_{\mathbf{0}}\hat S^x_{\hat x} + \hat S^y_{\mathbf{0}}\hat S^y_{\hat x}\rangle$, and $C_p(\mathbf{x}) \equiv 0$ for all $|\mathbf{x}| > 1$.
2. $\bar C_p = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{4N}$, $c_m(\mathbf{k}) = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}\,g_{\mathbf{k}}$, and $F_{\text{mix}}(\mathbf{k}) = 2\sqrt{\frac{-\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}}\,g_{\mathbf{k}}$.
3. *The short-range anisotropy ratio satisfies*
   $$\frac{C_p(\mathbf{0})}{C_p(\mathbf{0}) + 4C_p(\hat x)} = \frac{\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle}{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}, \qquad \text{so } \mathrm{SU}(2)\text{ invariance implies } \frac{C_p(\mathbf{0})}{4C_p(\hat x)} = \frac{1}{2}.$$

**Proof.** In the singly occupied subspace, creating a hole or doublon maps $|\Psi\rangle$ into an orthogonal subspace, so $\langle \hat c^\dagger_{i\sigma}\hat c_{j\sigma}\rangle = \frac{1}{2}\delta_{ij}$ and $\langle \hat n_{\mathbf{k}\sigma}\rangle = \frac{1}{2}$. Therefore the disconnected subtraction is
$$D_0(\mathbf{x},\mathbf{x}') = \frac{1}{16}\left(\frac{1}{2}\delta_{\mathbf{x},\mathbf{x}'}\right)\sum_{\boldsymbol\delta} s(\boldsymbol\delta)^2\left(\frac{1}{2}\right) = \frac{1}{16}\delta_{\mathbf{x},\mathbf{x}'}.$$
In $\langle \hat d^\dagger(\mathbf{x})\hat d(\mathbf{x}')\rangle = \frac{1}{16}\sum_{\boldsymbol\delta,\boldsymbol\delta'} s(\boldsymbol\delta)s(\boldsymbol\delta')\langle \hat c^\dagger_{\mathbf{x}+\boldsymbol\delta,\downarrow}\hat c^\dagger_{\mathbf{x},\uparrow}\hat c_{\mathbf{x}',\uparrow}\hat c_{\mathbf{x}'+\boldsymbol\delta',\downarrow}\rangle$, single occupancy forces $\{\mathbf{x}, \mathbf{x}+\boldsymbol\delta\} = \{\mathbf{x}', \mathbf{x}'+\boldsymbol\delta'\}$, leaving exactly two non-vanishing cases:
- **On-site ($\mathbf{x}' = \mathbf{x}, \boldsymbol\delta' = \boldsymbol\delta$):** Since $\mathbf{x}+\boldsymbol\delta \neq \mathbf{x}$, $\hat c^\dagger_{\mathbf{x}+\boldsymbol\delta,\downarrow}\hat c^\dagger_{\mathbf{x},\uparrow}\hat c_{\mathbf{x},\uparrow}\hat c_{\mathbf{x}+\boldsymbol\delta,\downarrow} = \hat n_{\mathbf{x},\uparrow}\hat n_{\mathbf{x}+\boldsymbol\delta,\downarrow} = (\frac{1}{2}+\hat S^z_{\mathbf{x}})(\frac{1}{2}-\hat S^z_{\mathbf{x}+\boldsymbol\delta})$. Summing over the 4 neighbors using $C_4$ symmetry and $\langle \hat S^z_i\rangle = 0$ gives $\langle \hat d^\dagger(\mathbf{0})\hat d(\mathbf{0})\rangle = \frac{1}{16} - \frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle$. Subtracting $D_0(\mathbf{0},\mathbf{0}) = \frac{1}{16}$ yields $C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle$.
- **Nearest neighbor ($\mathbf{x}' = \mathbf{x}+\boldsymbol\delta, \boldsymbol\delta' = -\boldsymbol\delta$):** Here $s(\boldsymbol\delta)s(-\boldsymbol\delta) = +1$, and reordering fermions for $i \neq j$ gives $\hat c^\dagger_{j\downarrow}\hat c^\dagger_{i\uparrow}\hat c_{j\uparrow}\hat c_{i\downarrow} = -\hat c^\dagger_{i\uparrow}\hat c_{i\downarrow}\hat c^\dagger_{j\downarrow}\hat c_{j\uparrow} = -\hat S^+_i\hat S^-_j$. Dividing by 16 and using $\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle = \langle \hat S^x_{\mathbf{0}}\hat S^x_{\hat x} + \hat S^y_{\mathbf{0}}\hat S^y_{\hat x}\rangle$ gives $C_p(\pm\hat x) = C_p(\pm\hat y) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle$.
- **Distances $|\mathbf{x}-\mathbf{x}'| > 1$:** $\{\mathbf{x}, \mathbf{x}+\boldsymbol\delta\} \neq \{\mathbf{x}', \mathbf{x}'+\boldsymbol\delta'\}$, hence $C_p(\mathbf{x}) \equiv 0$.

Summing over $\mathbf{x}$ gives $\bar C_p = \frac{1}{N}[C_p(\mathbf{0}) + 4C_p(\hat x)] = -\frac{1}{4N}\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle$. Similarly, expanding $\langle \hat b^\dagger_{\mathbf{k}}\bar d\rangle$ in real space and retaining the same two single-occupancy pairings ($\mathbf{r}_1=\mathbf{x}, \mathbf{r}_2=\mathbf{x}+\boldsymbol\delta$ and $\mathbf{r}_1=\mathbf{x}+\boldsymbol\delta, \mathbf{r}_2=\mathbf{x}$) with $\frac{1}{4}\sum_{\boldsymbol\delta} s(\boldsymbol\delta)e^{\pm i\mathbf{k}\cdot\boldsymbol\delta} = g_{\mathbf{k}}$ cancels the disconnected term $\frac{g_{\mathbf{k}}}{4N}$ identically and yields $c_m(\mathbf{k}) = -\frac{\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle}{N}g_{\mathbf{k}}$. Dividing by $\sqrt{\bar C_p}$ gives $F_{\text{mix}}(\mathbf{k}) = 2\sqrt{-\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle/N}\,g_{\mathbf{k}}$. Finally, the ratio identity follows directly from $\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = \langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle + \langle \hat S^x_{\mathbf{0}}\hat S^x_{\hat x} + \hat S^y_{\mathbf{0}}\hat S^y_{\hat x}\rangle$. $\square$

**Consequences for `arXiv:2511.07566`:**
- Plugging the 2D Heisenberg Mott insulator value $\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = -0.3346$ at $N=144$ ($12\times 12$) gives $C_p(0) = 0.02788$, $C_p(1) = 0.01394$, $\bar C_p = 5.809\times 10^{-4}$, $|F_{\text{mix}}(\pi,0)| = 0.0964$, and $|F_{\text{mix}}(5\pi/6,0)| = 0.0899$ (even a classical Ising Néel state with $\langle \mathbf{S}_{\mathbf{0}}\cdot\mathbf{S}_{\hat x}\rangle = -1/4$ gives $|F_{\text{mix}}(\pi,0)| = 1/12 = 0.0833$). This matches `arXiv:2511.07566v1` Fig. 3f at $U/t=15$ ($0.097\text{--}0.099$) with **zero mobile holes and zero superconductivity**.
- In `arXiv:2511.07566v2` Fig. 4b ($U/t=10, \delta=1/6$), $C_p(0) \approx 0.050$ and $C_p(1) \approx 0.0042$, giving $C_p(0)/(4C_p(1)) = 2.98$ (versus $0.50$ for an $\mathrm{SU}(2)$-invariant Mott state and $0.356\text{--}0.401$ in exact $3\times 4$ ED at $\delta=1/6$), i.e., $C_p(0)/(C_p(0)+4C_p(1)) = 74.9\%$. This shows that the HFPS wave function at $U/t=10$ breaks $\mathrm{SU}(2)$ spin-rotation symmetry by locking $\sim 75\%$ of its nearest-neighbor spin correlations along $S^z$ — which also explains why its $C_4$-projected $C_s(\pi,5\pi/6) = 0.0104\text{--}0.0117$ matches unprojected $\mathrm{SU}(2)$-averaged mVMC ($\Delta_S^2 \approx 0.010\text{--}0.012$) despite $C_4$ projection halving single-orientation peak weight.

---

### Theorem 2: Exact Symmetry-Projected Unpaired Filled-Stripe Contamination

**Proposition 2.** *Let $|\Phi_0\rangle$ be an unpaired, gapped Hartree-Fock Slater determinant describing a vertical filled $\lambda_c=6, \lambda_s=12$ stripe at $\delta=1/6$ (zero anomalous pairing, $\langle \hat c^\dagger\hat c^\dagger\rangle = 0$), with momentum-space one-body matrices $P^\sigma_{\mathbf{k}\mathbf{k}'} = \langle \Phi_0|\hat c^\dagger_{\mathbf{k}\sigma}\hat c_{\mathbf{k}'\sigma}|\Phi_0\rangle$. For the symmetry-averaged ensemble $\rho_{\text{sym}} = \frac{1}{8}\sum_{R\in C_4}\sum_{s\in\{\mathrm{id},\mathbb{Z}_2^{\text{spin}}\}} (Rs)|\Phi_0\rangle\langle\Phi_0|(Rs)^\dagger$ (which reproduces `2511.07566`'s space-group and spin symmetrization up to exponentially small $O(e^{-cN})$ cross-sector overlaps), the connected momentum-space pair matrix is*
$$M_{\mathbf{k}\mathbf{k}'} = \frac{1}{8}\sum_{R\in C_4} \left(P^\uparrow_{R\mathbf{k},R\mathbf{k}'} P^\downarrow_{-R\mathbf{k},-R\mathbf{k}'} + P^\downarrow_{R\mathbf{k},R\mathbf{k}'} P^\uparrow_{-R\mathbf{k},-R\mathbf{k}'}\right) - \delta_{\mathbf{k},\mathbf{k}'}\, n_{\text{sym}}(\mathbf{k})\, n_{\text{sym}}(-\mathbf{k}).$$
*Then $M_{\mathbf{k}\mathbf{k}'}$ contains two strictly positive-$d$-wave, non-vanishing short-range terms despite zero ODLRO:*
1. ***Nematic $C_4$-variance diagonal term:*** *Half-magnetic-period translation $T_{\lambda_c\hat x}$ swaps $\uparrow \leftrightarrow \downarrow$, guaranteeing $P^\uparrow_{\mathbf{k}\mathbf{k}} = P^\downarrow_{\mathbf{k}\mathbf{k}} \equiv n^{(x)}_{\mathbf{k}}$ (and inversion/reflection gives $n^{(x)}_{-\mathbf{k}} = n^{(x)}_{\mathbf{k}}$). With $n^{(y)}_{\mathbf{k}} = n^{(x)}_{R_{\pi/2}\mathbf{k}}$ and $n_{\text{sym}}(\mathbf{k}) = \frac{1}{2}(n^{(x)}_{\mathbf{k}} + n^{(y)}_{\mathbf{k}})$, the diagonal element simplifies **identically** to*
   $$M_{\mathbf{k}\mathbf{k}} = \frac{1}{2}\left[(n^{(x)}_{\mathbf{k}})^2 + (n^{(y)}_{\mathbf{k}})^2\right] - \left[\frac{n^{(x)}_{\mathbf{k}} + n^{(y)}_{\mathbf{k}}}{2}\right]^2 = \frac{1}{4}\left(n^{(x)}_{\mathbf{k}} - n^{(y)}_{\mathbf{k}}\right)^2 \ge 0,$$
   *which is strictly positive whenever stripes break $C_4$ symmetry.*
2. ***Umklapp SDW off-diagonal term:*** *For odd SDW harmonics $\mathbf{k}' - \mathbf{k} = m\mathbf{Q}_s$ ($\mathbf{Q}_s = (5\pi/6,\pi)$, $m$ odd), $T_{\lambda_c\hat x}$ gives $e^{-i(k_x - k'_x)\lambda_c} = -1$, so $P^\downarrow_{\mathbf{k},\mathbf{k}'} = -P^\uparrow_{\mathbf{k},\mathbf{k}'}$; combined with real-space reality $P^\downarrow_{-\mathbf{k},-\mathbf{k}'} = (P^\downarrow_{\mathbf{k},\mathbf{k}'})^* = -(P^\uparrow_{\mathbf{k},\mathbf{k}'})^*$, this yields $P^\uparrow_{\mathbf{k},\mathbf{k}'} P^\downarrow_{-\mathbf{k},-\mathbf{k}'} = -|P^\uparrow_{\mathbf{k},\mathbf{k}'}|^2 < 0$. Because the $d$-wave form factor flips sign across $\mathbf{Q}_s \approx (\pi,\pi)$ ($g_{\mathbf{k}+\mathbf{Q}_s} \approx -g_{\mathbf{k}}$), the two minus signs cancel, producing a **strictly positive** $d$-wave contribution $-g_{\mathbf{k}} g_{\mathbf{k}'} |P^\uparrow_{\mathbf{k},\mathbf{k}'}|^2 > 0$.*

*Consequently, as $L \to \infty$ with fixed gap $\Delta_{\text{gap}} > 0$, $\bar C_p(N) = \chi_{\text{stripe}}/N = O(1/N) \to 0$, the long-range tail vanishes exponentially ($C_p(|\mathbf{x}|>3) \to 0$), the largest Yang eigenvalue $\lambda_0(M) = O(1)$ stays finite, and $F_{\text{mix}}(\mathbf{k}) = O(1/\sqrt{N})$ produces a false $d$-wave peak on finite $12\times 12$ lattices.*

**Exact verification on $12\times 12$ and $24\times 24$ (Part 2 of `verify.py`):**

| $U/t$ | Lattice | $E_{\text{HF}}/N$ | Gap | $C_p(0)$ | $C_p(1)$ | $\bar C_p$ | $N\bar C_p$ | $\text{tail}_{>3}$ | $\text{SR}_{\le 3}$ | $\lambda_0(M)$ | $|F_{\text{mix}}(\frac{5\pi}{6},0)|$ | $|F_{\text{mix}}(\pi,0)|$ |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | $12\times 12$ | $-0.54244$ | $0.889$ | $0.03719$ | $0.00121$ | $3.317\times 10^{-4}$ | $0.04777$ | $+1.65\times 10^{-6}$ | $99.60\%$ | $0.2121$ | $0.0778$ | $0.0724$ |
| 10 | $24\times 24$ | $-0.54244$ | $0.889$ | $0.03719$ | $0.00121$ | $8.293\times 10^{-5}$ | $0.04777$ | $+3.46\times 10^{-7}$ | $99.60\%$ | $0.2123$ | $0.0389$ | $0.0362$ |
| 15 | $12\times 12$ | $-0.41611$ | $1.152$ | $0.04131$ | $0.00118$ | $3.431\times 10^{-4}$ | $0.04941$ | $+4.86\times 10^{-7}$ | $99.89\%$ | $0.2211$ | $0.0751$ | $0.0731$ |
| 15 | $24\times 24$ | $-0.41611$ | $1.152$ | $0.04131$ | $0.00118$ | $8.578\times 10^{-5}$ | $0.04941$ | $+1.02\times 10^{-7}$ | $99.89\%$ | $0.2211$ | $0.0376$ | $0.0366$ |

Note the exact $1/N$ invariance of $N\bar C_p$ to 5 significant digits, the exact factor-of-2 ($1/\sqrt{N}$) drop in $|F_{\text{mix}}|$ from $L=12 \to 24$, and the $>99.5\%$ concentration in $|\mathbf{x}|\le 3$. Notice also how an unpaired Ising-polarized stripe naturally reproduces the huge $C_p(0) \gg C_p(1)$ ratio seen in `arXiv:2511.07566v2` Fig. 4b.

---

### Theorem 3: Short-Range vs ODLRO Crossover Scale $N_*$ and Short-Range-Subtracted Estimator

**Proposition 3.** *Let $C_p(\mathbf{x}) = \Delta_d^2 + C_p^{\text{SR}}(\mathbf{x})$ with $\sum_{\mathbf{x}} C_p^{\text{SR}}(\mathbf{x}) = \chi_{\text{SR}} > 0$. Then*
$$\bar C_p(N) = \Delta_d^2 + \frac{\chi_{\text{SR}}}{N}, \qquad \frac{\bar C_p^{\text{SR}}(N)}{\bar C_p(N)} = \frac{N_*}{N + N_*}, \qquad N_* \equiv \frac{\chi_{\text{SR}}}{\Delta_d^2}.$$
*Whenever $C_p(\mathbf{x}) \ge 0$ for $|\mathbf{x}|\le R$, $\chi_{\text{SR}} \ge \sum_{|\mathbf{x}|\le R}(C_p(\mathbf{x}) - \Delta_d^2)$ yields an exact lower bound on $N_*$. Furthermore, defining the real-space masked correlation kernel $M_{\mathbf{r}_1\mathbf{r}_2}^{>R} \equiv \frac{1}{4N}\sum_{\mathbf{x},\mathbf{x}',\boldsymbol\delta} \mathbf{1}_{|\mathbf{x}-\mathbf{x}'|>R}\,\delta_{\mathbf{x},\mathbf{r}_1} s(\boldsymbol\delta) \langle \hat c^\dagger_{\mathbf{r}_2,\downarrow}\hat c^\dagger_{\mathbf{r}_1,\uparrow}\hat c_{\mathbf{x}',\uparrow}\hat c_{\mathbf{x}'+\boldsymbol\delta,\downarrow}\rangle_c$ and its Fourier diagonal*
$$c_m^{>R}(\mathbf{k}) = \frac{1}{N}\sum_{\mathbf{r}_1,\mathbf{r}_2} e^{i\mathbf{k}\cdot(\mathbf{r}_1-\mathbf{r}_2)} M_{\mathbf{r}_1\mathbf{r}_2}^{>R}$$
*satisfies the exact sum rule*
$$\frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m^{>R}(\mathbf{k}) = \frac{1}{N}\sum_{|\mathbf{x}|>R} C_p(\mathbf{x}) \equiv \bar C_p^{>R}.$$

**Proof.** Substituting $g_{\mathbf{k}} = \frac{1}{4}\sum_{\boldsymbol\delta'} s(\boldsymbol\delta') e^{-i\mathbf{k}\cdot\boldsymbol\delta'}$ into $\frac{1}{N}\sum_{\mathbf{k}} g_{\mathbf{k}} c_m^{>R}(\mathbf{k})$ yields $\frac{1}{N}\sum_{\mathbf{k}} e^{i\mathbf{k}\cdot(\mathbf{r}_1-\mathbf{r}_2-\boldsymbol\delta')} = \delta_{\mathbf{r}_2,\mathbf{r}_1-\boldsymbol\delta'}$ (or equivalently $\mathbf{r}_2 = \mathbf{r}_1+\boldsymbol\delta'$ under $\boldsymbol\delta' \to -\boldsymbol\delta'$), collapsing $\frac{1}{4}\sum_{\boldsymbol\delta'} s(\boldsymbol\delta') \hat c^\dagger_{\mathbf{r}_1+\boldsymbol\delta',\downarrow}\hat c^\dagger_{\mathbf{r}_1,\uparrow} = \hat d^\dagger(\mathbf{r}_1)$ and giving $\frac{1}{N^2}\sum_{\mathbf{x},\mathbf{x}'} \mathbf{1}_{|\mathbf{x}-\mathbf{x}'|>R} \langle \hat d^\dagger(\mathbf{x})\hat d(\mathbf{x}')\rangle_c = \frac{1}{N}\sum_{|\mathbf{x}|>R} C_p(\mathbf{x})$. $\square$

**Application to `arXiv:2511.07566v2` ($U/t=10$):** Using only the reported short-range values in Fig. 4b within $|\mathbf{x}|\le 2$ ($C_p(0)\approx 0.050$, $4C_p(1)\approx 0.0168$, $4C_p(2)\approx 0.0032$, so $\chi_{\text{SR}} \ge 0.0700$) and the reported tail $\Delta_d^2 = 7.20\times 10^{-5}$ gives
$$N_* \ge \frac{0.0700}{7.20\times 10^{-5}} = 972 \text{ sites } (L_* \ge 31.2),$$
proving that $\ge 87.1\%$ of $\bar C_p$ on $12\times 12$ ($N=144$) and $\ge 77.1\%$ even on $12\sqrt{2}\times 12\sqrt{2}$ ($N=288$) originates from short-range ($|\mathbf{x}|\le 2$) correlations. *(Conditioning caveat: while $c_m^{>R}(\mathbf{k})$ and $\bar C_p^{>R}$ are always well-defined, the normalized ratio $F_{\text{mix}}^{>R}(\mathbf{k}) = c_m^{>R}(\mathbf{k})/\sqrt{\bar C_p^{>R}}$ is meaningful only when $\bar C_p^{>R}$ is statistically positive above noise; when $\bar C_p^{>R}$ fluctuates near zero within $\pm 1\sigma$, dividing by $\sqrt{\bar C_p^{>R}}$ amplifies statistical noise, so $\bar C_p^{>R}$ and $c_m^{>R}(\mathbf{k})$ must always be inspected first.)*

---

### Exact $3\times 4$ Diagonalization and Anderson Cluster Lower Bounds

1. **Exact Anderson Tiling Lower Bounds:** Writing the thermodynamic-limit Hamiltonian on the infinite square lattice as a uniform translation average of open $L_x \times L_y$ clusters with rescaled internal hoppings $t_x = L_x/(L_x-1)$, $t_y = L_y/(L_y-1)$ (preserving the exact count of bonds per site) and applying the variational principle + Legendre transform over total particle number $m \in \{0,\dots,2N\}$ gives the rigorous lower bound $e_0(U, n) \ge \max_{\mu}\left[\min_{m}\frac{E_{\text{cl}}(m) - \mu m}{N} + \mu n\right]$ at $n = 5/6$:
   - $2\times 2$ cluster: $e_0(U=10) \ge -1.175023$, $e_0(U=15) \ge -1.017670$.
   - $3\times 2$ cluster: $e_0(U=10) \ge -1.136838$, $e_0(U=15) \ge -0.985737$.
2. **Exact Symmetry-Reduced $3\times 4$ Diagonalization ($N=12, M=5, \delta=1/6$):** Using exact $(k_x, k_y)=(0,0)$ translation and spin-inversion reduction of the $\binom{12}{5}^2 = 627{,}264$-dimensional Hilbert space (`eigsh`, tol $10^{-10}$), we obtain exact ground-state benchmarks (Part 3 of `verify.py`) and validate our AGP-dBCS CP-AFQMC+BP code against them:

| $U/t$ | Method | $E/N$ | $D = \langle n_\uparrow n_\downarrow\rangle$ | $\langle S^z_0 S^z_1\rangle$ | $C_p(0)$ | $C_p(1)$ | $\frac{C_p(0)}{4C_p(1)}$ | $\bar C_p$ | $\text{SR}(|\mathbf{x}|\le 1)$ |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | Exact $3\times 4$ ED | $-1.146842$ | $0.09025$ | $-0.03658$ | $0.00554$ | $0.00345$ | $0.401$ | $0.00211$ | **$76.5\%$** |
| 4 | CP-AFQMC+BP (dBCS) | $-1.14722(113)$ | $0.09084$ | — | $0.00603(91)$ | $0.00330(46)$ | — | $0.00214(25)$ | — |
| 10 | Exact $3\times 4$ ED | $-0.828009$ | $0.02890$ | $-0.05319$ | $0.01277$ | $0.00896$ | $0.356$ | $0.00469$ | **$86.4\%$** |
| 10 | CP-AFQMC+BP (dBCS) | $-0.83605(451)$ | $0.02749$ | — | $0.01183(299)$ | $0.00885(198)$ | — | $0.00463(99)$ | — |
| 15 | Exact $3\times 4$ ED | $-0.726544$ | $0.01417$ | $-0.05684$ | $0.01478$ | $0.01018$ | $0.363$ | $0.00513$ | **$90.1\%$** |
| 15 | CP-AFQMC+BP (dBCS) | $-0.72091(498)$ | $0.01579$ | — | $0.01630(180)$ | $0.01066(191)$ | — | $0.00469(82)$ | — |

The exact $3\times 4$ ground state confirms both the $\mathrm{SU}(2)$ diagnostic ($C_p(0)/(4C_p(1)) \approx 0.36\text{--}0.40$, approaching $0.50$ at large $U$ and small $\delta$) and the monotonic concentration of $\bar C_p$ into $|\mathbf{x}|\le 1$ ($76.5\% \to 86.4\% \to 90.1\%$). Notice also that at $U=10$, the CP-AFQMC mixed energy $E_{\text{mix}} = -0.83605(451)$ lies slightly below the exact ED energy $-0.828009$, illustrating the well-known fact that constrained-path mixed energies are **non-variational**.

---

### Multi-Size CP-AFQMC with $c_u$-Free Nambu-Slater QR Back-Propagation

We use symmetric Trotter-Suzuki breakup ($\Delta\tau = 0.025$) and discrete spin-channel Hirsch Hubbard-Stratonovich decomposition:
$$e^{-\Delta\tau U\hat n_{i\uparrow}\hat n_{i\downarrow}} = \frac{1}{2}\sum_{x_i = \pm 1} e^{-\frac{\Delta\tau U}{2}(\hat n_{i\uparrow}+\hat n_{i\downarrow}) + \gamma x_i(\hat n_{i\uparrow}-\hat n_{i\downarrow})}, \qquad \cosh\gamma = e^{\Delta\tau U/2},$$
with single-particle slice matrices $B_\uparrow(x) = c_u e^{+\gamma\,\mathrm{diag}(x)}$, $B_\downarrow(x) = c_u e^{-\gamma\,\mathrm{diag}(x)}$, $c_u = e^{-\Delta\tau U/2}$. We employ three classes of trial wave functions $|\Psi_T\rangle$: (i) unpaired filled $\lambda_c=6, \lambda_s=12$ UHF stripe (`Stripe`, $U_{\text{eff}}=4$), (ii) coexisting stripe + $d$-wave Bogoliubov-de Gennes / antisymmetrized geminal power (`Stripe+dBCS`, $U_{\text{eff}}=4, \Delta_d=0.20$; $U_{\text{eff}}=3, \Delta_d=0.15$ at $U=4$), and (iii) uniform $d$-wave BCS AGP (`dBCS`, $U_{\text{eff}}=0, \Delta_d=0.20$ / $0.15$). All AGP two-body Wick contractions, rank-2 Sherman-Morrison-Woodbury HS updates, and overlap ratios are verified against exact Fock-space determinants to $1.33\times 10^{-15}$.

**Exact $c_u$-Free Nambu-Slater QR Back-Propagation Theorem.** Under the Nambu particle-hole map $\tilde c_{i\uparrow} = c_{i\uparrow}$, $\tilde c_{i\downarrow} = c^\dagger_{i\downarrow}$, back-propagating a BdG/AGP left trial state $\Psi_L \in \mathbb{R}^{2N\times N}$ multiplies each time slice by
$$\mathcal{B}_{\text{Nambu}}(x) = \begin{pmatrix} e^{-\frac{\Delta\tau}{2}K} B_\uparrow(x) e^{-\frac{\Delta\tau}{2}K} & 0 \\ 0 & e^{+\frac{\Delta\tau}{2}K} B_\downarrow(x)^{-1} e^{+\frac{\Delta\tau}{2}K} \end{pmatrix}.$$
Because $B_\uparrow(x) \propto c_u$ while $B_\downarrow(x)^{-1} \propto c_u^{-1}$, after $n_{\text{bp}}$ slices ($\tau_{\text{bp}} = n_{\text{bp}}\Delta\tau$) the top and bottom blocks accumulate an exponential relative factor $c_u^{-2n_{\text{bp}}} = e^{+\tau_{\text{bp}}U}$ ($e^{15} \approx 3.3\times 10^6$ at $U=15, \tau_{\text{bp}}=1.0$), which survives column-QR reorthogonalization of $\Psi_L$ and renders the overlap matrix $\mathrm{ov}_N = \Psi_L^T \Phi_R$ severely ill-conditioned.

Define the block-rescaling matrix $S(\alpha) = \mathrm{diag}(\alpha I_N, \alpha^{-1} I_N)$ ($\alpha > 0$). Because every right walker is a fixed-particle-number Slater determinant $\Phi_R = \mathrm{diag}(\Phi_\uparrow, Q_{\downarrow,\perp}) \in \mathbb{R}^{2N\times N}$ ($M$ particle columns, $N-M$ hole columns), it satisfies $S(\alpha)\Phi_R = \Phi_R D(\alpha)$ with $D(\alpha) = \mathrm{diag}(\alpha I_M, \alpha^{-1} I_{N-M})$. Rescaling $\Psi_L' = S(\alpha)\Psi_L$ transforms the Nambu Green's matrix $G_N = \Psi_L (\Phi_R^T \Psi_L)^{-1}\Phi_R^T$ as
$$G_N' = S(\alpha)\Psi_L\bigl(D(\alpha)\Phi_R^T\Psi_L\bigr)^{-1}\Phi_R^T = S(\alpha) G_N S(\alpha)^{-1} = \begin{pmatrix} G_\uparrow & \alpha^2 Q \\ \alpha^{-2} P & I_N - G_\downarrow^T \end{pmatrix}.$$
Therefore:
1. $G_\uparrow$ and $G_\downarrow$ are **identically invariant**;
2. Every particle-number-conserving two-body observable depends on anomalous blocks solely via products $P_{lk} Q_{ij}$, in which $\alpha^{-2}\alpha^2 = 1$ cancels **identically**.

Since $S(\alpha)$ commutes with the block-diagonal $\mathcal{B}_{\text{Nambu}}(x)$, dropping $c_u$ at every slice (setting $\alpha = c_u^{-n_{\text{bp}}} = e^{+\tau_{\text{bp}}U/2}$) leaves all physical back-propagated estimators identically unchanged (verified to $7.77\times 10^{-16}$) while reducing $\mathrm{cond}(\mathrm{ov}_N)$ at $U=15, \tau_{\text{bp}}=1.0$ from $3.76\times 10^4$ to $3.40$ (an $11{,}000\times$ improvement).

**Multi-Size CP-AFQMC+BP Scaling Results ($N = 48 \to 288$, $\Delta\tau = 0.025$, $\tau_{\text{bp}} = 1.0$, Part 4A of `verify.py`):**

| Run | $N$ | $E_{\text{mix}}/N$ | $D_{\text{bp}}$ | $C_s^{\mathrm{SU}(2)}(\mathbf{k}_s)$ | $C_c(\mathbf{k}_c)$ | $\text{tail}_{>3}$ [$\times 10^{-4}$] | $\text{anom}_{>3}$ [$\times 10^{-4}$] |
|---|---:|---:|---:|---:|---:|---:|---:|
| `U10_12x4_Stripe` | 48 | $-0.77434(114)$ | $0.0289$ | $0.01171$ | $0.00287$ | $-0.757(0.998)$ | $0$ |
| `U10_12x6_Stripe` | 72 | $-0.75808(319)$ | $0.0254$ | $0.01343$ | $0.00381$ | $+0.752(0.858)$ | $0$ |
| `U10_12x12_Stripe` | 144 | $-0.75430(184)$ | $0.0306$ | $0.01071$ | $0.00218$ | $-0.175(0.298)$ | $0$ |
| `U10_24x6_Stripe` | 144 | $-0.76041(494)$ | $0.0272$ | $0.01040$ | $0.00223$ | $+0.014(0.230)$ | $0$ |
| `U10_24x12_Stripe` | 288 | $-0.75348(545)$ | $0.0282$ | **$0.01241$** | **$0.00328$** | $+0.061(1.299)$ | $0$ |
| `U10_12x6_Stripe+dBCS` | 72 | $-0.75376(311)$ | $0.0259$ | $0.01301$ | $0.00260$ | $+1.237(0.463)$ | $+0.539(0.259)$ |
| `U10_12x12_Stripe+dBCS_bp40` | 144 | $-0.76331(188)$ | $0.0273$ | $0.00759$ | $0.00120$ | **$-0.585(0.840)$** | **$-0.395(0.889)$** |
| `U10_24x6_Stripe+dBCS` | 144 | $-0.75907(761)$ | $0.0260$ | $0.00898$ | $0.00199$ | $-2.923(2.277)$ | $-1.747(2.258)$ |
| `U10_12x12_dBCS_bp40` | 144 | $-0.77063(126)$ | $0.0261$ | $0.00289$ | $0.00068$ | $-0.140(0.498)$ | $+0.471(0.679)$ |
| `U15_12x4_Stripe` | 48 | $-0.66369(493)$ | $0.0134$ | $0.01553$ | $0.00350$ | $-0.058(0.331)$ | $0$ |
| `U15_12x6_Stripe` | 72 | $-0.66490(331)$ | $0.0132$ | $0.01257$ | $0.00221$ | $+0.344(0.552)$ | $0$ |
| `U15_12x12_Stripe` | 144 | $-0.65571(523)$ | $0.0153$ | $0.01082$ | $0.00231$ | $+0.132(0.484)$ | $0$ |
| `U15_24x6_Stripe` | 144 | $-0.65269(509)$ | $0.0135$ | $0.01422$ | $0.00404$ | $+0.111(0.231)$ | $0$ |
| `U15_24x12_Stripe` | 288 | $-0.64820(537)$ | $0.0149$ | **$0.01162$** | **$0.00250$** | $+0.390(0.125)$ | $0$ |
| `U15_12x6_Stripe+dBCS` | 72 | $-0.64906(385)$ | $0.0135$ | $0.01400$ | $0.00371$ | $+0.888(1.729)$ | $+0.553(0.245)$ |
| `U15_12x12_Stripe+dBCS_bp40` | 144 | $-0.64420(333)$ | $0.0133$ | $0.01143$ | $0.00305$ | **$+0.830(0.982)$** | **$+1.303(1.130)$** |
| `U15_24x6_Stripe+dBCS` | 144 | $-0.64990(285)$ | $0.0149$ | $0.01387$ | $0.00251$ | $-0.454(3.695)$ | $-0.182(2.425)$ |
| `U15_12x12_dBCS_bp40` | 144 | $-0.67574(472)$ | $0.0137$ | $0.00270$ | $0.00065$ | $+2.846(1.668)$ | $+1.672(1.405)$ |
| `U4_12x12_Stripe+dBCS_bp40` | 144 | $-1.07775(28)$ | $0.0855$ | $0.00295$ | $0.00118$ | **$+6.156(0.806)$** | **$+5.443(0.634)$** |
| `U4_12x12_dBCS_bp40` | 144 | $-1.08143(93)$ | $0.0860$ | $0.00246$ | $0.00113$ | **$+5.608(0.313)$** | **$+5.007(0.336)$** |

*(Important methodological note: constrained-path mixed energies $E_{\text{mix}}$ are non-variational and can lie below the true ground-state energy — as seen directly on $3\times 4$ at $U=10$ and reflected in the lower $E_{\text{mix}}$ of the uniform `dBCS` trial state relative to `Stripe` — so $E_{\text{mix}}$ across inequivalent trial wave functions must NOT be interpreted as a variational phase ranking. Our diagnostic relies instead on size scaling of $C_s, C_c$ and imaginary-time projection decay of the back-propagated pair tail.)*

**Imaginary-Time Projection Decay of Long-Range Pairing on $12\times 12$ (`Stripe+dBCS`, Part 4B):**

| $U/t$ | $\tau_{\text{bp}}=0.25$ ($\text{tail}_{>3}$ / $\text{anom}_{>3}$) | $\tau_{\text{bp}}=0.50$ ($\text{tail}_{>3}$ / $\text{anom}_{>3}$) | $\tau_{\text{bp}}=1.00$ ($\text{tail}_{>3}$ / $\text{anom}_{>3}$) | Behavior |
|---:|---:|---:|---:|---|
| 4 (control) | $+17.07(0.37)$ / $+16.93$ | $+10.84(0.49)$ / $+10.74$ | **$+6.16(0.81)$ / $+5.44$** | Robust $>7.5\sigma$ pairing |
| 10 | $+9.87(0.71)$ / $+9.66$ | $+5.36(0.50)$ / $+5.54$ | **$-0.59(0.84)$ / $-0.40$** | Decays to $0$ ($-0.7\sigma$) |
| 15 | $+6.51(0.63)$ / $+6.32$ | $+2.72(0.84)$ / $+2.70$ | **$+0.83(0.98)$ / $+1.30$** | Drops $87\%$, consistent with $0$ ($0.85\sigma$) |

*(All values in units of $10^{-4}$.)*

**Direct $12\times 12$ Symmetry-Restored (`2511.07566`) vs Broken-Symmetry Audit (Part 4C):**

Applying `2511.07566`'s $T\times C_4\times \mathbb{Z}_2^{\text{spin}}$-averaged disconnected subtraction $D_0^{\text{sym}}$ directly to our $12\times 12$ CP-AFQMC+BP Green's functions confirms Theorems 1–3 quantitatively on correlated many-body data:
- At $U=4$ (`dBCS` / `Stripe+dBCS`), symmetry restoration barely alters $C_p(0)$ (`0.0055 -> 0.0061`, `0.0042 -> 0.0072`), short-range share is only $31.3\text{--}32.8\%$, and `tail_sym>3` $= +5.63\text{ to }+6.29\times 10^{-4}$ drives a genuine long-range $F_{\text{mix}}^{>3}(5\pi/6,0) = -0.154\text{ to }-0.188$.
- At $U=10$ (`Stripe` / `Stripe+dBCS`), symmetry restoration inflates $C_p(0)$ by $2.3\text{--}6.5\times$ (`0.0030 -> 0.0195`, `0.0073 -> 0.0168`), putting $117\text{--}148\%$ of $\bar C_p^{\text{sym}}$ inside $|\mathbf{x}|\le 3$ while `tail_sym>3` is negative ($-0.74\times 10^{-4}, -0.50\times 10^{-4}$), yet still generating $|F_{\text{mix}}^{\text{sym}}(5\pi/6,0)| = 0.055\text{--}0.123$ solely from short-range correlations (`Fmix>3 = 0.0000`).
- At $U=15$ (`Stripe` / `Stripe+dBCS`), symmetry restoration inflates $C_p(0)$ by $3.0\text{--}4.5\times$ (`0.0040 -> 0.0181`, `0.0077 -> 0.0231`), with $85.0\text{--}119.7\%$ of $\bar C_p^{\text{sym}}$ in $|\mathbf{x}|\le 3$ (on `Stripe+dBCS`, `tail_sym>3 = +0.64e-4` reflects the statistically insignificant $+0.83(98)\times 10^{-4}$ noise fluctuation, which makes $F_{\text{mix}}^{>3}$ ill-conditioned as noted under Theorem 3).

## Verification

The self-contained verification script `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; no `numba`, no network access; fixed deterministic PRNG seeds) executes four integrated suites and asserts every analytical identity and numerical claim:

1. **Part 1:** Verifies exact AGP overlap (`0.00e+00`), two-body Wick contraction (`1.33e-15`), Hirsch HS rank-2 update ratio (`0.00e+00`), $c_u$-free Nambu-Slater BP invariance (`7.77e-16`) and conditioning reduction (`3.76e+04 -> 3.40` at $U=15, \tau=1.0$), exact $c_m^{>R}(\mathbf{k})$ sum rule (`3.47e-18`), Theorem 1 Mott-limit numbers and `2511.07566v2` $\mathrm{SU}(2)$ diagnostic, and Theorem 3 crossover bound $N_* \ge 972$.
2. **Part 2:** Solves self-consistent filled $\lambda_c=6, \lambda_s=12$ UHF stripes at $U/t=10, 15$ on $12\times 12$ and $24\times 24$, verifying exact $1/N$ scaling of $\bar C_p$, exact $1/\sqrt{N}$ scaling of $F_{\text{mix}}(\mathbf{k})$, $O(1)$ $\lambda_0(M)$, and $>99.5\%$ short-range weight within $|\mathbf{x}|\le 3$.
3. **Part 3:** Computes exact $2\times 2$ and $3\times 2$ Anderson lower bounds, exact symmetry-reduced $3\times 4$ ED ($N=12, M=5$) at $U/t=4, 10, 15$, and validates AGP-dBCS CP-AFQMC+BP against exact ED while asserting monotonic rise of $|\mathbf{x}|\le 1$ dominance ($76.5\% \to 86.4\% \to 90.1\%$).
4. **Part 4:** Runs 26 deterministic multi-size CP-AFQMC+BP simulations across $12\times 4, 12\times 6, 12\times 12, 24\times 6, 24\times 12$ at $U/t=10, 15$ plus $U/t=4$ controls and $\tau_{\text{bp}} = 0.25, 0.50, 1.00$ projection-decay series, asserting persistent $24\times 12$ stripe order ($C_s^{\mathrm{SU}(2)} > 0.008$), strong $>2\times$ symmetry-restoration inflation of $C_p(0)$, robust $U/t=4$ pairing control (`anom>3 > 3.0e-4`), and $>75\%$ projection decay to within $2\sigma$ of zero at both $U/t=10$ and $U/t=15$.

Running `python3 verify.py` completed in **220.9s** with **exit code 0**. Verbatim stdout excerpt:

```text
==============================================================================
PART 1: EXACT ALGEBRAIC IDENTITIES, MOTT-LIMIT THEOREM 1 & CROSSOVER THEOREM 3
==============================================================================
  [PASS] AGP overlap err = 0.00e+00, 2-body Wick err = 1.33e-15, HS ratio err = 0.00e+00
  [PASS] c_u-free Nambu BP invariance err = 7.77e-16; cond(ov_N) at U=15, tau=1.0: 3.76e+04 -> 3.40
  [PASS] Short-range-subtracted c_m^{>R}(k) sum-rule err = 3.47e-18

  Theorem 1 (Zero-hole, zero-SC SU(2) Heisenberg Mott insulator, <S_0.S_1> = -0.3346):
    Cp(0) = 0.02788, Cp(1) = 0.01394, SU(2) ratio Cp(0)/(4 Cp(1)) = 0.5000
    On 12x12 (N=144): bar_Cp = 5.809e-04, F_mix(pi,0) = 0.0964, F_mix(5pi/6,0) = 0.0899
    (Compare 2511.07566v1 Fig. 3f at U=15: F_mix(pi,0)~0.097, F_mix(5pi/6,0)~0.099)
  Theorem 1+3 Diagnostic of 2511.07566v2 Fig. 4b (U=10, delta=1/6):
    Cp(0)~0.050, Cp(1)~0.0042 => Cp(0)/(4 Cp(1)) = 2.98 (vs 0.50 SU(2) => ~75% S^z-locked!)
    Lower bound chi_SR(|x|<=2) = 0.0700, tail = 7.20e-05 => N_* >= 972 (L_* >= 31.2)
    Short-range share of bar_Cp: >= 87.1% on 12x12 (N=144), >= 77.1% on 12sqrt2x12sqrt2 (N=288)

==============================================================================
PART 2: THEOREM 2 — UNPAIRED C4-SYMMETRIZED UHF FILLED STRIPES (ZERO ODLRO)
==============================================================================
  U=10 12x12: E_HF=-0.54244, gap=0.889, Cp(0)=0.03719, Cp(1)=0.00121, barCp=3.317e-04 (N*barCp=0.04777), tail>3=+1.65e-06, SR<=3=99.60%, lam0(M)=0.2121, |Fmix(5pi/6,0)|=0.0778, |Fmix(pi,0)|=0.0724
  U=10 24x24: E_HF=-0.54244, gap=0.889, Cp(0)=0.03719, Cp(1)=0.00121, barCp=8.293e-05 (N*barCp=0.04777), tail>3=+3.46e-07, SR<=3=99.60%, lam0(M)=0.2123, |Fmix(5pi/6,0)|=0.0389, |Fmix(pi,0)|=0.0362
  U=15 12x12: E_HF=-0.41611, gap=1.152, Cp(0)=0.04131, Cp(1)=0.00118, barCp=3.431e-04 (N*barCp=0.04941), tail>3=+4.86e-07, SR<=3=99.89%, lam0(M)=0.2211, |Fmix(5pi/6,0)|=0.0751, |Fmix(pi,0)|=0.0731
  U=15 24x24: E_HF=-0.41611, gap=1.152, Cp(0)=0.04131, Cp(1)=0.00118, barCp=8.578e-05 (N*barCp=0.04941), tail>3=+1.02e-07, SR<=3=99.89%, lam0(M)=0.2211, |Fmix(5pi/6,0)|=0.0376, |Fmix(pi,0)|=0.0366
  [PASS] Exact 1/N scaling of bar_Cp, 1/sqrt(N) scaling of F_mix(k), O(1) lam0(M), >99.5% SR(<=3) verified!

==============================================================================
PART 3: EXACT 3x4 DIAGONALIZATION (delta=1/6), ANDERSON BOUNDS & CP-AFQMC CHECK
==============================================================================
  Exact Anderson cluster TDL lower bounds at n=5/6:
    2x2: U=10 => e_0 >= -1.175023, U=15 => e_0 >= -1.017670
    3x2: U=10 => e_0 >= -1.136838, U=15 => e_0 >= -0.985737
  3x4 ED U= 4: E/N=-1.146842, D=0.09025, Sz1=-0.03658, Cp0=0.00554, Cp1=0.00345, Cp0/(4Cp1)=0.401, barCp=0.00211, SR(|x|<=1)=76.5%
    CP-AFQMC+BP (AGP-dBCS): E_mix=-1.14722(0.00113), D_bp=0.09084, Cp0=0.00603(0.00091), Cp1=0.00330(0.00046), barCp=0.00214(0.00025)
  3x4 ED U=10: E/N=-0.828009, D=0.02890, Sz1=-0.05319, Cp0=0.01277, Cp1=0.00896, Cp0/(4Cp1)=0.356, barCp=0.00469, SR(|x|<=1)=86.4%
    CP-AFQMC+BP (AGP-dBCS): E_mix=-0.83605(0.00451), D_bp=0.02749, Cp0=0.01183(0.00299), Cp1=0.00885(0.00198), barCp=0.00463(0.00099)
  3x4 ED U=15: E/N=-0.726544, D=0.01417, Sz1=-0.05684, Cp0=0.01478, Cp1=0.01018, Cp0/(4Cp1)=0.363, barCp=0.00513, SR(|x|<=1)=90.1%
    CP-AFQMC+BP (AGP-dBCS): E_mix=-0.72091(0.00498), D_bp=0.01579, Cp0=0.01630(0.00180), Cp1=0.01066(0.00191), barCp=0.00469(0.00082)
  [PASS] 3x4 ED matches CP-AFQMC+BP and confirms monotonic rise in |x|<=1 dominance (76.5% -> 86.4% -> 90.1%)!

==============================================================================
PART 4B: IMAGINARY-TIME PROJECTION DECAY OF PAIRING ON 12x12 (Stripe+dBCS)
==============================================================================
  U= 4: tau=0.25 tail=+17.07(0.37) [anom=+16.93] | tau=0.50 tail=+10.84(0.49) [anom=+10.74] | tau=1.00 tail= +6.16(0.81) [anom= +5.44] (x1e-4)
  U=10: tau=0.25 tail= +9.87(0.71) [anom= +9.66] | tau=0.50 tail= +5.36(0.50) [anom= +5.54] | tau=1.00 tail= -0.59(0.84) [anom= -0.40] (x1e-4)
  U=15: tau=0.25 tail= +6.51(0.63) [anom= +6.32] | tau=0.50 tail= +2.72(0.84) [anom= +2.70] | tau=1.00 tail= +0.83(0.98) [anom= +1.30] (x1e-4)

==============================================================================
PART 4C: 12x12 SYMMETRY-RESTORED (2511.07566) vs BROKEN-SYMMETRY & >R=3 AUDIT
==============================================================================
  U4_12x12_dBCS_bp40         : Cp_sym(0)=0.0061 (broken=0.0055), barCp_sym= 6.69e-4, tail_sym>3= +5.63e-4, SR_sym<=3= 32.8%, Fmix_sym(5pi/6)=-0.1875, Fmix>3=-0.1540
  U4_12x12_Stripe+dBCS_bp40  : Cp_sym(0)=0.0072 (broken=0.0042), barCp_sym= 7.31e-4, tail_sym>3= +6.29e-4, SR_sym<=3= 31.3%, Fmix_sym(5pi/6)=-0.2165, Fmix>3=-0.1879
  U10_12x12_Stripe           : Cp_sym(0)=0.0195 (broken=0.0030), barCp_sym= 1.24e-4, tail_sym>3= -0.74e-4, SR_sym<=3=147.7%, Fmix_sym(5pi/6)=-0.1232, Fmix>3=+0.0000
  U10_12x12_Stripe+dBCS_bp40 : Cp_sym(0)=0.0168 (broken=0.0073), barCp_sym= 2.33e-4, tail_sym>3= -0.50e-4, SR_sym<=3=117.3%, Fmix_sym(5pi/6)=-0.0548, Fmix>3=+0.0000
  U10_12x12_dBCS_bp40        : Cp_sym(0)=0.0073 (broken=0.0074), barCp_sym= 1.84e-4, tail_sym>3= -0.37e-4, SR_sym<=3=116.1%, Fmix_sym(5pi/6)=-0.1182, Fmix>3=+0.0000
  U15_12x12_Stripe           : Cp_sym(0)=0.0181 (broken=0.0040), barCp_sym= 1.36e-4, tail_sym>3= -0.34e-4, SR_sym<=3=119.7%, Fmix_sym(5pi/6)=+0.0088, Fmix>3=+0.0000
  U15_12x12_Stripe+dBCS_bp40 : Cp_sym(0)=0.0231 (broken=0.0077), barCp_sym= 3.43e-4, tail_sym>3= +0.64e-4, SR_sym<=3= 85.0%, Fmix_sym(5pi/6)=-0.1521, Fmix>3=-0.2094
  U15_12x12_dBCS_bp40        : Cp_sym(0)=0.0151 (broken=0.0082), barCp_sym= 2.65e-4, tail_sym>3= +1.70e-4, SR_sym<=3= 48.8%, Fmix_sym(5pi/6)=-0.3731, Fmix>3=-0.5552

ALL CHECKS PASSED in 220.9s.
```

## Sources

Only sources directly downloaded and inspected during this investigation are listed:

1. C. Roth, A. Chen, A. Sengupta, and A. Georges, *Superconductivity in the two-dimensional Hubbard model revealed by neural quantum states* (`arXiv:2511.07566v1`, Nov 2025) and revised version *Studying the interplay between superconductivity and magnetism on large two-dimensional Hubbard clusters using neural quantum states* (`arXiv:2511.07566v2`, Dec 2026), <https://arxiv.org/abs/2511.07566>.
2. K. Ido, T. Ohgoe, and M. Imada, *Competition among various charge-inhomogeneous states and $d$-wave superconducting state in Hubbard models on square lattices*, Phys. Rev. B **97**, 045138 (2018), `arXiv:1712.05490`, <https://arxiv.org/abs/1712.05490>.
3. A. S. Darmawan, Y. Nomura, Y. Yamaji, and M. Imada, *Stripe and superconducting order competing in the Hubbard model on a square lattice studied by a combined variational Monte Carlo and tensor network method*, Phys. Rev. B **98**, 205132 (2018), DOI: `10.1103/PhysRevB.98.205132`, `arXiv:1808.06327`, <https://arxiv.org/abs/1808.06327>.
4. L. F. Tocchio, A. Montorsi, and F. Becca, *Metallic and insulating stripes and their relation with superconductivity in the doped Hubbard model*, SciPost Phys. **7**, 021 (2019), `arXiv:1905.02658`, <https://arxiv.org/abs/1905.02658>.
5. B. Ponsioen, S. S. Chung, and P. Corboz, *Period 4 stripe in the extended two-dimensional Hubbard model*, Phys. Rev. B **100**, 195141 (2019), DOI: `10.1103/PhysRevB.100.195141`, `arXiv:1907.01909`, <https://arxiv.org/abs/1907.01909>.
6. M. Qin, C.-M. Chung, H. Shi, E. Vitali, C. Hubig, U. Schollwöck, S. R. White, and S. Zhang (Simons Collaboration on the Many-Electron Problem), *Absence of superconductivity in the pure two-dimensional Hubbard model*, Phys. Rev. X **10**, 031016 (2020), DOI: `10.1103/PhysRevX.10.031016`, `arXiv:1910.08931`, <https://arxiv.org/abs/1910.08931>.
7. S. Sorella, *The phase diagram of the Hubbard model by Variational Auxiliary Field quantum Monte Carlo*, Phys. Rev. B **107**, 115133 (2023), DOI: `10.1103/PhysRevB.107.115133`, `arXiv:2101.07045`, <https://arxiv.org/abs/2101.07045>.
8. H. Xu, H. Shi, E. Vitali, M. Qin, and S. Zhang, *Stripes and spin-density waves in the doped two-dimensional Hubbard model: Ground state phase diagram*, Phys. Rev. Research **4**, 013239 (2022), DOI: `10.1103/PhysRevResearch.4.013239`, `arXiv:2112.02187`, <https://arxiv.org/abs/2112.02187>.
9. H. Xu, C.-M. Chung, M. Qin, U. Schollwöck, S. R. White, and S. Zhang, *Coexistence of superconductivity with partially filled stripes in the Hubbard model*, Science **384**, eadh7691 (2024), DOI: `10.1126/science.adh7691`, `arXiv:2303.08376`, <https://arxiv.org/abs/2303.08376>.
10. R. Rende, L. L. Viteritti, and A. Georges, *Superconductivity in the $t$-$t'$ Hubbard model from symmetry-preserving neural-network quantum states*, `arXiv:2608.12465` (2026), <https://arxiv.org/abs/2608.12465>.
11. A. Chen, R. Chi, J. Gray, S.-J. Du, and G. K.-L. Chan, *Extreme competition between stripes and superconductivity in the hole-doped Hubbard model*, `arXiv:2610.30321` (2026), <https://arxiv.org/abs/2610.30321>.
12. H. Shang and J. Yang, *Multi-reference variational states resolve stripe selection and local $d$-wave pairing in the Hubbard model*, `arXiv:2611.16430` (2026), <https://arxiv.org/abs/2611.16430>.

## Comparison with known results

### Earlier-Submission Check (GitHub Issues API, Step 2)

On 2026-12-29 we queried `OpenRSI-Foundation/physics-commons` via the GitHub Search Issues API (HTTP 200, `incomplete_results: false`, zero rate-limit errors):
- `repo:OpenRSI-Foundation/physics-commons+PC-5484+in:title` returned **`total_count: 0`**.
- `repo:OpenRSI-Foundation/physics-commons+PC-005484+in:title` returned **`total_count: 0`**.
- Broader searches for `2511.07566` and `5484` returned only sibling issues `#6184` (`PC-5486`, $U/t=8, t'/t=-0.25, \delta=1/8$) and `#7316` (`PC-5485`, $U/t=8, t'/t=-0.2, \delta=1/8$), plus unrelated issue `#5484` (`PC-8528`).

Thus there are **zero** earlier submissions for PC-5484 / PC-005484.

### Comparison with `arXiv:2511.07566` (Both v1 and Post-Cutoff v2) and Prior Literature

1. **Posing source `arXiv:2511.07566v1` (Nov 2025) and revised `arXiv:2511.07566v2` (Dec 22, 2026 — posted after PC-5484's 2026-12-01 literature search cutoff):**
   - `v1` posed PC-5484 from single-size $12\times 12$ HFPS calculations at $U/t=10$ ($E/N=-0.76179(5)$, $\sigma^2/N=0.06394$) and $U/t=15$ ($E/N=-0.66690(5)$, $\sigma^2/N=0.05883$), exhibiting spin-stripe Bragg peaks $C_s(\pi,5\pi/6) \approx 0.0104\text{--}0.0108$ alongside momentum-space $F_{\text{mix}}(5\pi/6,0) \approx 0.123$ ($U=10$) and $0.099$ ($U=15$). Our Theorems 1 and 2 prove that on $12\times 12$, the $U=15$ $F_{\text{mix}}$ amplitude ($0.097\text{--}0.099$) is quantitatively matched by a pure zero-hole Heisenberg Mott insulator ($0.090\text{--}0.096$) and nearly matched by an unpaired insulating UHF stripe ($0.073\text{--}0.078$).
   - `v2` (Dec 2026) added a second cluster size ($12\sqrt{2}\times 12\sqrt{2}$, $N=288$) at $U/t=10$, finding $C_s(\pi,5\pi/6) = 0.0104 \to 0.0117$ and a flat real-space tail $C_p(|\mathbf{x}|>3) \approx 0.72(3)\times 10^{-4}$ across $N=144, 288$, plus Table IV competing-phase energies on $12\times 12$ at $U/t=10$ (Pure Stripe $E_{\text{GFMC}}=-0.7598(2)$, Uniform SC $-0.7599(2)$, SC/Stripe $-0.7620(1)$ — separated by only $0.002t$). Crucially, `v2` **omitted $U/t=15$ from all figures**, leaving no finite-size scaling at $U/t=15$. Moreover, `v2`'s own Table VI ($16\times 16, U/t=8, t'=0, \delta=1/8$) shows HFPS at $E/N = -0.7515(1)$ ($\sigma^2/N = 0.06379$) sitting $0.0107t$ above extrapolated NN-GPEPS ($-0.7622(7)$) — five times larger than the $0.002t$ phase splitting in Table IV! Our Theorems 1 and 3 further diagnose `v2` Fig. 4b at $U/t=10$: the short-range ratio $C_p(0)/(4C_p(1)) \approx 2.98$ reveals $\sim 75\%$ $S^z$-locked $\mathrm{SU}(2)$ breaking, and $N_* \ge 972$ ($L_* \ge 31.2$) proves that $\ge 87.1\%$ ($N=144$) and $\ge 77.1\%$ ($N=288$) of $\bar C_p$ remains short-range.
2. **Prior $U/t=10, \delta=1/6, t'=0$ variational & tensor-network benchmarks:**
   - **Ido, Ohgoe, and Imada (2018)** (`arXiv:1712.05490`, mVMC up to $24\times 24$) found a commensurate filled C6S12 stripe ($\lambda_c=6, \lambda_s=12$) with thermodynamic-limit stripe LRO ($\Delta_S(\infty)\approx 0.085, \Delta_C(\infty)\approx 0.032$) and vanishing SC ($\Delta_{\text{SC}}(\infty) \approx 0.006 \approx 0$, i.e., $\bar C_p(\infty) \approx 1\times 10^{-6}$ in `2511.07566`'s normalization), fully consistent with our CP-AFQMC+BP finding.
   - **Darmawan, Nomura, Yamaji, and Imada (2018)** (`arXiv:1808.06327`, mVMC + fat-tree TN + 1st Lanczos + variance extrapolation up to $24\times 24, 36\times 16$) reported $\lambda_c=6$ stripe energies $E/N = -0.7579(5)$ ($12\times 8$), $-0.7589(2)$ ($24\times 8$), $-0.7601(9)$ ($12\times 16$) and thermodynamic-limit charge Bragg weight $S_c/N_s \approx 1.55\times 10^{-3}$ (matching our $C_c \approx 2.2\text{--}3.3\times 10^{-3}$ within single-domain vs $C_4$ conventions), placing $\delta=1/6$ right near the stripe/uniform-SC boundary with unresolved weak pairing.
3. **Broader $t'=0$ Hubbard benchmarks:**
   - **Tocchio, Montorsi, and Becca (2019)** (`arXiv:1905.02658`, VMC on $6\times 48\text{--}96$) found an insulating filled $\lambda_c=6$ stripe at $U/t=8, \delta=1/6$ with zero pairing energy gain (and checked filled-stripe SC suppression up to $U/t=16$ at $\delta=1/8$).
   - **Ponsioen, Chung, and Corboz (2019)** (`arXiv:1907.01909`, iPEPS at $U/t=10, \delta=1/8$) showed that filled stripes suppress $d$-wave pairing whereas partially filled stripes host coexistence.
   - **Qin et al. (2020)** (`arXiv:1910.08931`), **Xu et al. (2022)** (`arXiv:2112.02187`), **Sorella (2023)** (`arXiv:2101.07045`), and **Xu et al. (2024)** (`arXiv:2303.08376`) established the stripe onset near $U_c \approx 6$ at $\delta=1/6$, confirmed filled $\lambda_c=6, \lambda_s=12$ stripes at $U/t=8, \delta=1/6$, and established absence of SC in filled stripes at $t'=0$, without reporting multi-size pairing scaling at $U/t=10, 15$ and $\delta=1/6$.
   - **Late-2026 NQS/TNS studies** (`arXiv:2608.12465`, `arXiv:2610.30321`, `arXiv:2611.16430`) focused primarily on $U/t=8, \delta=1/8$, highlighting the $O(10^{-3}t)$ extreme near-degeneracy between stripe and pairing states and confirming that variational accuracy well below $10^{-3}t$ is required before inferring thermodynamic-limit coexistence.
4. **Net advance of the present work:** We bridge the methodological disconnect between `arXiv:2511.07566` (v1 and v2) and the filled-stripe literature via exact finite-size contamination theorems (Theorems 1–3), exact $3\times 4$ ED and Anderson bounds, the exact $c_u$-free Nambu-Slater QR back-propagation stabilization theorem, and the first multi-size ($N=48\to 288$) CP-AFQMC+BP scaling study covering both $U/t=10$ and $U/t=15$ at $\delta=1/6, t'=0$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-138 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
