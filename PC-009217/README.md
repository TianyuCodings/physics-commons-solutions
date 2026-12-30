# PC-9217: Quantum completion of the celestial soft-graviton algebra

## Result

In four-dimensional asymptotically flat non-self-dual quantum gravity—covering pure Einstein gravity, Einstein gravity minimally coupled to massless matter of spins $s \in \{0, \tfrac{1}{2}, 1, \tfrac{3}{2}\}$, and $\mathcal{N}=1,2,4,6,8$ supergravity—the tree-level celestial soft-graviton algebra $Lw_{1+\infty}$ does **not** persist as a local meromorphic Lie algebra (nor as a local $W_{1+\infty}$-type or central deformation thereof) once perturbative loop corrections are included. Rather, we prove three interlocking structural obstructions that operate even when Bittleston's rational twistor anomaly (`2211.06417`, proportional to $N_b - N_f$) vanishes:

1. **Theorem 1 (Universal All-Loop IR Obstruction to Holomorphic Collinear Factorization).** In any 4D gravitational theory with non-vanishing tree amplitudes ($M_n^{\rm tree} \neq 0$), the holomorphic collinear limit ($z_{12} \to 0$ at fixed $\bar z_{12}$) of Weinberg's all-loop gravitational infrared factor $\exp(\sigma_n^{\rm phys}/\epsilon)$ fails to factorize onto $\exp(\sigma_{n-1}^{\rm phys}/\epsilon)$ by the non-local, Lorentz-invariant mismatch
   $$\Delta\sigma^{\rm phys} \equiv \sigma_n^{\rm phys}\Big|_{z_1=z_2} - \sigma_{n-1}^{\rm phys} = \left(\frac{\kappa}{2}\right)^2 c_\Gamma \sum_{i=3}^n \left[s_{1i}\ln\!\left(\frac{s_{1i}}{s_{Pi}}\right) + s_{2i}\ln\!\left(\frac{s_{2i}}{s_{Pi}}\right)\right] = c_\Gamma \kappa^2 \omega_P t(1-t) \sum_{r=2}^{\infty} \frac{(-1)^r(1-t)^{r-1} + t^{r-1}}{r(r-1)}\,\bar z_{12}^r \sum_{i=3}^n \frac{\epsilon_i\omega_i(z_2 - z_i)}{(\bar z_2 + t\bar z_{12} - \bar z_i)^{r-1}}.$$
   The $r=0$ and $r=1$ orders vanish identically by $P^2=0$ and momentum conservation (protecting the leading supertranslation OPE $k=1$ and the $\bar z_{12}^2/z_{12}$ order), while every order $r \ge 2$ is non-zero. Multiplying by $\mathrm{Split}^{\rm tree}_-(1^+,2^+) = -\frac{\kappa}{2 t(1-t)}\frac{\bar z_{12}}{z_{12}}$ cancels $t(1-t)$ identically at every $r \ge 2$, generating non-local multi-particle simple poles in the conformally soft OPE $H^+_k H^+_\ell$ starting at $O(\bar z_{12}^3/z_{12})$ for all $k,\ell \le 0$ (and inside the finite $\overline{\mathrm{SL}(2,\mathbb{R})}$ wedge already on $[w^2_{-1}, w^2_0]$, with explicit non-local projection $-\frac{3}{2}\frac{c_\Gamma\kappa^2}{\epsilon}\sum_{i=3}^n \frac{\epsilon_i(z_2-z_i)}{\bar z_i}e^{\partial_{\Delta_i}} w^{3/2}_{1/2}(z_2)$). At $L$ loops, $\frac{1}{L!\epsilon^L}(\Delta\sigma^{\rm phys})^L$ yields the Mellin kernel $B(\Delta_1+L-1, \Delta_2+L-1)$ acting as an $L$-particle weight-shifting operator $\big(\sum_{i=3}^n \frac{\epsilon_i z_{2i}}{\bar z_{2i}}e^{\partial_{\Delta_i}}\big)^L$ for all $k, \ell \le 1 - L$.

2. **Theorem 2 (Universal IR-Finite Hard-Function $\frac{\ln(-s_{12}/\mu^2)}{z_{12}}$ Obstruction).** Stripping Weinberg's IR exponential to form the IR-finite hard amplitude $\mathcal{H}_n^{\rm 1-loop}(\mu) = M_n^{\rm 1-loop} - \frac{\sigma_n^{\rm phys}}{\epsilon}M_n^{\rm tree}$ does **not** restore local meromorphic holomorphic collinear factorization. For all $n \ge 5$ MHV graviton amplitudes in pure Einstein gravity, minimally coupled Einstein+matter, and $\mathcal{N}=1,2,4,6,8$ supergravity, we prove via $s_{12}$-channel two-particle unitarity-cut matter-independence and the BDPR scalar-box decomposition (`hep-th/9811140`) that the IR-finite hard function retains an explicit non-local logarithmic singularity:
   $$\frac{\mathcal{H}_n^{\rm 1-loop,MHV}(1^+,2^+,3^-,4^-,5^+,\dots,n^+;\mu)}{\mathrm{Split}^{\rm tree}_-(1^+,2^+)} - \mathcal{H}_{n-1}^{\rm 1-loop,MHV}(P^+,3^-,4^-,5^+,\dots,n^+;\mu) = \left[-\Delta\sigma^{\rm phys}\ln\!\left(\frac{-s_{12}}{\mu^2}\right) + \mathcal{F}_n^{\rm rem}\right] M_{n-1}^{\rm tree,MHV} + \mathcal{O}(\langle 12\rangle^0).$$
   In celestial space at $O(\bar z_{12}^3/z_{12})$, $\ln(-s_{12}/\mu^2) = \ln(-4 z_{12}\bar z_{12}/\mu^2) + \ln(t(1-t)) + 2\ln\omega_P$ produces both a **non-meromorphic branch cut** $\frac{\bar z_{12}^3 \ln(-4 z_{12}\bar z_{12}/\mu^2)}{z_{12}}$ obstructing holomorphic Cauchy contour brackets on $H^+_{k,-1} H^+_{\ell,-1}$ and factorized double-pole corrections $-\big(\frac{1}{\varepsilon_1^2\varepsilon_2} + \frac{1}{\varepsilon_1\varepsilon_2^2}\big)$ (after cancellation of the diagonal pole $\frac{1}{(\varepsilon_1+\varepsilon_2)^2}$ between $\ln(t(1-t))$ and $2\ln\omega_P$) obstructing $H^+_{k,-2} H^+_{\ell,-1}$. Both Theorems 1 and 2 persist unchanged in $\mathcal{N}=8$ supergravity (where $N_b = N_f$ cancels Bittleston's rational $1/z_{12}^2$ anomaly).

3. **Theorem 3 (Refutation of Krishna `2310.16687` Sec. 5 & Algebraic Obstruction for Higher-Pole Soft Operators).** Even under the local tree-level collinear kernel assumed in `2310.16687`, once logarithmic loop soft corrections introduce higher-order poles $G^+_{k+\varepsilon} = \sum_{j=1}^{L+1} H^+_{k,-j}/\varepsilon^j + \dots$, no Lie-algebraic completion exists:
   - Krishna's symmetrized brackets (`2310.16687` eqs. `com1w`–`com3w`), with $[w^p_{m,-2}, w^q_{n,-1}] = \frac{1}{2}[m(q-1)-n(p-1)] w^{p+q-2}_{m+n,-2}$, violate the Jacobi identity identically:
     $$J(w^p_{m,-1}, w^q_{n,-1}, w^r_{k,-2}) = \frac{1}{4}\,\mathrm{ad}_{[w^p_m, w^q_n]}(w^r_{k,-2}) \neq 0,$$
     e.g. $J(w^2_{1,-1}, w^2_{-1,-1}, w^2_{1,-2}) = -\frac{1}{2} w^2_{1,-2}$ and $J(w^2_{1,-1}, w^2_{-1,-1}, w^{5/2}_{3/2,-2}) = -\frac{3}{4} w^{5/2}_{3/2,-2}$.
   - For any linear contour or simultaneous-scaling prescription $\Lambda$ acting on the diagonal pole $\frac{1}{\varepsilon_1\varepsilon_2(\varepsilon_1+\varepsilon_2)}$, the extracted coefficients $(\lambda_1, \lambda_2)$ for $H_{-2}(1)H_{-1}(2)$ and $H_{-1}(1)H_{-2}(2)$ satisfy the sum rule $\lambda_1 + \lambda_2 = 1$ (generalizing at $L$ loops to $\sum_{j=0}^L \binom{L}{j}\lambda_{j+1, L+1-j} = 1$). Skew-symmetry requires $\lambda_1 = \lambda_2 = \frac{1}{2}$, whereas the Jacobi identity requires $\lambda_1, \lambda_2 \in \{0, 1\}$; the two are mutually incompatible.
   - Expanding $B(-A+\varepsilon_1, -B+\varepsilon_2)$ against $H^+_{k+\ell,-2}/(\varepsilon_1+\varepsilon_2)^2$ produces previously omitted **harmonic-number mixing** $(H_A - H_{A+B}), (H_B - H_{A+B})$ for $0 \le n \le 1-k$ **and tail-pole contributions** for $1-k < n \le 2-k-\ell$. The tail poles cause **out-of-wedge leakage** (explicitly $-\frac{1}{2}\bar z_1^3 c_2 + \frac{1}{2}\bar z_2^3 c_2$ at $k=\ell=0$, reflecting the rank-2 logarithmic CFT Jordan block $\bar L_0 H_{k,-1} = \frac{k-2}{2}H_{k,-1} + \frac{1}{2}H_{k,-2}$). Projecting the antisymmetric combination $\omega_{\rm sym}$ onto the wedge yields a single-pole mixing bracket whose Jacobiator $J_{-2}(w_{-1}, w_{-1}, w_{-1})$ is non-zero for **every** $\lambda \in \mathbb{C}$ (witnesses: $J(w^2_{-1,-1}, w^2_{0,-1}, w^2_{1,-1}) = \frac{3}{2}\lambda\, w^2_{0,-2}$ and $J(w^2_{-1,-1}, w^2_{1,-1}, w^{5/2}_{-3/2,-1}) = +1\cdot w^{5/2}_{-3/2,-2}$).

4. **Classical and Self-Dual Recovery.** Restoring $\hbar$, $\Delta\sigma^{\rm phys} = \mathcal{O}(\hbar\kappa^2\omega^2)$, Bittleston's rational anomaly $\alpha_{\rm Bitt} = \mathcal{O}(\hbar\kappa^2)$, and higher-pole operators $H^+_{k,-(L+1)} = \mathcal{O}(\hbar^L)$ all vanish as $\hbar \to 0$, smoothly recovering the tree-level $Lw_{1+\infty}$ wedge algebra. In quantum self-dual gravity ($M_n^{\rm tree} = 0$), Theorems 1 and 2 vanish identically, matching `2111.10392`.

---

## Claim

`partial result`

---

## Which open part

This work resolves the perturbative loop-level fate of the holomorphic conformally soft graviton OPE and $Lw_{1+\infty}$ algebra in generic non-self-dual 4D gravity (pure Einstein gravity, minimally coupled Einstein+matter, and $\mathcal{N}=1,2,4,6,8$ supergravity), addressing the open problems explicitly left unresolved by `2111.10392`, `2211.06417`, `2310.16687`, and `2606.24285`:
- It determines the **all-loop IR obstruction** (Theorem 1) in the holomorphic collinear limit for all multiplicities $n \ge 5$ and all helicity sectors with $M_n^{\rm tree} \neq 0$, closing the gap between true-collinear non-renormalization (`hep-th/9811140`) and the holomorphic collinear OPE.
- It determines the **1-loop IR-finite hard-function logarithmic obstruction** (Theorem 2) for all $n \ge 5$ MHV amplitudes across pure Einstein gravity, minimally coupled matter, and all supergravities, proving that Weinberg/Faddeev-Kulish IR dressing does not restore a meromorphic local $Lw_{1+\infty}$ chiral algebra even when Bittleston's rational twistor anomaly (`2211.06417`) cancels.
- It **refutes** the published loop-level double-pole soft-graviton algebra of Krishna (`2310.16687` Section 5) and proves the general higher-pole no-go obstruction (Theorem 3) including logarithmic-CFT Jordan-cell out-of-wedge leakage and harmonic-number/tail-pole Jacobi failure.

**What remains open (justifying `partial result`):**
1. Extension of the 1-loop IR-finite hard-function proof (Theorem 2) beyond MHV to general $n \ge 6$ N$^k$MHV amplitudes (where two-mass-hard boxes with massive leg $\{1,2\}$ enter in addition to one-mass and two-mass-easy boxes; note that Theorem 1 and $s_{12}$-cut matter-independence already hold for all N$^k$MHV helicities).
2. Explicit finite hard-function mismatches at two loops and higher, and any non-perturbative formulation of radiative phase-space quantization / celestial duals incorporating non-local multi-particle logarithmic OPEs.

---

## Derivation

### 1. Conventions and Holomorphic Collinear Kinematics

We parametrize massless 4-momenta in celestial coordinates $(z_i, \bar z_i, \omega_i, \epsilon_i)$ ($\epsilon_i = \pm 1$ for outgoing/incoming) using spinor-helicity variables matching `hep-th/9811140` (mostly-minus signature, $s_{ij} = (k_i+k_j)^2 = \langle ij\rangle[ji]$):
$$\lambda_i = \sqrt{2\omega_i}\begin{pmatrix}1\\ z_i\end{pmatrix}, \qquad \tilde\lambda_i = \epsilon_i\sqrt{2\omega_i}\begin{pmatrix}1\\ \bar z_i\end{pmatrix}, \qquad \langle ij\rangle = -2\sqrt{\omega_i\omega_j}\, z_{ij}, \qquad [ij] = 2\epsilon_i\epsilon_j\sqrt{\omega_i\omega_j}\,\bar z_{ij},$$
so that $s_{ij} = 4\epsilon_i\epsilon_j\omega_i\omega_j z_{ij}\bar z_{ij}$ and momentum conservation $\sum_{i=1}^n \lambda_i\tilde\lambda_i = 0$ is equivalent to $\sum_i \epsilon_i\omega_i = \sum_i \epsilon_i\omega_i z_i = \sum_i \epsilon_i\omega_i \bar z_i = \sum_i \epsilon_i\omega_i z_i\bar z_i = 0$.

For two outgoing positive-helicity gravitons $1^+, 2^+$ ($\epsilon_1=\epsilon_2=+1$) in the **holomorphic collinear limit** $z_{12} \to 0$ at fixed $\bar z_{12} \neq 0$, set $\omega_P = \omega_1 + \omega_2$, $t = \omega_1/\omega_P \in (0,1)$, and $1-t = \omega_2/\omega_P$. At $z_1 = z_2 = z_P$:
$$\lambda_1 = \sqrt{t}\,\lambda_P, \qquad \lambda_2 = \sqrt{1-t}\,\lambda_P, \qquad \tilde\lambda_P \equiv \sqrt{t}\,\tilde\lambda_1 + \sqrt{1-t}\,\tilde\lambda_2 = \sqrt{2\omega_P}\begin{pmatrix}1\\ \bar z_P\end{pmatrix}, \qquad \bar z_P = \bar z_2 + t\bar z_{12}.$$
Hence $k_1 + k_2 = k_P$ holds identically at $z_1 = z_2$ even though $\tilde\lambda_1 \not\parallel \tilde\lambda_2$ ($\bar z_{12} \neq 0$), and for every remaining leg $i \in \{3, \dots, n\}$:
$$s_{1i} = s_{Pi}\, t\big(1 + (1-t)u_i\big), \qquad s_{2i} = s_{Pi}\,(1-t)\big(1 - t u_i\big), \qquad u_i \equiv \frac{\bar z_{12}}{\bar z_P - \bar z_i}, \qquad s_{1i} + s_{2i} = s_{Pi}.$$
The tree-level amplitude factorizes on the holomorphic collinear pole as $\mathcal{M}_n^{\rm tree}(1^+,2^+,3,\dots,n) \to \mathrm{Split}^{\rm tree}_-(1^+,2^+)\,\mathcal{M}_{n-1}^{\rm tree}(P^+,3,\dots,n)$ with $\mathrm{Split}^{\rm tree}_-(1^+,2^+) = -\frac{\kappa}{2 t(1-t)}\frac{\bar z_{12}}{z_{12}}$ (in the `2111.10392` polarization phase convention; in BDPR `hep-th/9811140` stripped units with $\mathcal{M}_n^{\rm tree} = (\kappa/2)^{n-2} M_n^{\rm tree}$ and $\mathcal{M}_n^{\rm 1-loop} = (\kappa/2)^n M_n^{\rm 1-loop}$, the factor is $-\frac{[12]}{t(1-t)\langle 12\rangle}$).

---

### 2. Proof of Theorem 1: Universal All-Loop IR Holomorphic Collinear Obstruction

In dimensional regularization ($D = 4 - 2\epsilon$), the universal one-loop gravitational IR divergence of any $n$-graviton amplitude (`hep-th/9811140` eq. `GravIRSing`, `1405.1015` eqs. `OneLoopIRGrav`–`SigmaGrav`) is
$$\mathcal{M}_n^{\rm 1-loop}\Big|_{\rm div} = \frac{\sigma_n^{\rm phys}}{\epsilon}\,\mathcal{M}_n^{\rm tree}, \qquad \sigma_n^{\rm phys} = -\left(\frac{\kappa}{2}\right)^2 c_\Gamma \sum_{1 \le a < b \le n} s_{ab}\ln\!\left(\frac{\mu^2}{-s_{ab}}\right) = \left(\frac{\kappa}{2}\right)^2 c_\Gamma \sum_{1 \le a < b \le n} s_{ab}\ln(-s_{ab}),$$
where $c_\Gamma = \frac{1}{(4\pi)^{2-\epsilon}}\frac{\Gamma(1+\epsilon)\Gamma^2(1-\epsilon)}{\Gamma(1-2\epsilon)}$, $\kappa^2 = 32\pi G_N$, and $\ln\mu^2$ cancels identically by $\sum_{a<b} s_{ab} = 0$.

In the *true* collinear limit ($z_{12}, \bar z_{12} \to 0$, so $u_i \to 0$), $s_{1i}/s_{Pi} = t$ and $s_{2i}/s_{Pi} = 1-t$ are independent of $i$, so $\sigma_n^{\rm phys} - \sigma_{n-1}^{\rm phys} = \left(\frac{\kappa}{2}\right)^2 c_\Gamma [t\ln t + (1-t)\ln(1-t)]\sum_{i=3}^n s_{Pi} = 0$, reproducing the true-collinear non-renormalization argument of `hep-th/9811140`.

In the **holomorphic** collinear limit ($z_{12} \to 0$ at fixed $\bar z_{12} \neq 0$), $s_{12}\ln(-s_{12}) \to 0$, while $s_{1i} + s_{2i} = s_{Pi}$ gives the exact mismatch
$$\Delta\sigma^{\rm phys} \equiv \sigma_n^{\rm phys}\Big|_{z_1=z_2} - \sigma_{n-1}^{\rm phys}(P,3,\dots,n) = \left(\frac{\kappa}{2}\right)^2 c_\Gamma \sum_{i=3}^n \left[s_{1i}\ln\!\left(\frac{s_{1i}}{s_{Pi}}\right) + s_{2i}\ln\!\left(\frac{s_{2i}}{s_{Pi}}\right)\right] = \left(\frac{\kappa}{2}\right)^2 c_\Gamma \sum_{i=3}^n s_{Pi}\, g(u_i; t),$$
where $g(u; t) = t(1+(1-t)u)\ln(t(1+(1-t)u)) + (1-t)(1-tu)\ln((1-t)(1-tu))$. Expanding $g(u; t)$ in powers of $u$ via $(1+x)\ln(1+x) = x + \sum_{r=2}^\infty \frac{(-1)^r}{r(r-1)}x^r$:
- **$r=0$:** $g(0;t) = t\ln t + (1-t)\ln(1-t)$ multiplies $\sum_{i=3}^n s_{Pi} = -P^2 = 0$.
- **$r=1$:** $g'(0;t) = t(1-t)\ln\frac{t}{1-t}$ multiplies $\sum_{i=3}^n s_{Pi} u_i = 4\omega_P\bar z_{12}\sum_{i=3}^n \epsilon_i\omega_i(z_2 - z_i) = 0$ (which is the $\tilde\lambda_{i,0}$-component of $\sum_{i=3}^n \langle P i\rangle \tilde\lambda_i = 0$).
- **$r \ge 2$:** $[u^r]g(u;t) = \frac{t(1-t)}{r(r-1)}\big[(-1)^r(1-t)^{r-1} + t^{r-1}\big]$, yielding (since $\left(\frac{\kappa}{2}\right)^2 \cdot 4 = \kappa^2$):
  $$\Delta\sigma^{\rm phys} = c_\Gamma \kappa^2 \omega_P\, t(1-t) \sum_{r=2}^{\infty} \frac{(-1)^r(1-t)^{r-1} + t^{r-1}}{r(r-1)}\,\bar z_{12}^r \sum_{i=3}^n \frac{\epsilon_i\omega_i(z_2 - z_i)}{(\bar z_2 + t\bar z_{12} - \bar z_i)^{r-1}}.$$

Multiplying $\Delta\sigma^{\rm phys}/\epsilon$ by $\mathrm{Split}^{\rm tree}_-(1^+,2^+) = -\frac{\kappa}{2 t(1-t)}\frac{\bar z_{12}}{z_{12}}$, the factor $t(1-t)$ cancels identically at every order $r \ge 2$. At leading non-vanishing order $r=2$ ($O(\bar z_{12}^3/z_{12})$, where $\frac{(1-t)+t}{2} = \frac{1}{2}$ is $t$-independent), performing the Mellin transform $\int_0^\infty d\omega_1\,\omega_1^{\Delta_1-1}\int_0^\infty d\omega_2\,\omega_2^{\Delta_2-1}$ via $\omega_1 = t\omega_P, \omega_2 = (1-t)\omega_P$ ($d\omega_1 d\omega_2 = \omega_P d\omega_P dt$) shifts $\Delta_P \to \Delta_1 + \Delta_2 + 1$ and $\Delta_i \to \Delta_i + 1$, giving
$$\delta_{\rm IR}^{\rm 1-loop}\Big[G^+_{\Delta_1}(z_1,\bar z_1)\, G^+_{\Delta_2}(z_2,\bar z_2)\Big]_{O(\bar z_{12}^3/z_{12})} = -\frac{c_\Gamma \kappa^3}{4\epsilon}\,\frac{\bar z_{12}^3}{z_{12}}\, B(\Delta_1, \Delta_2)\left[\sum_{i=3}^n \frac{\epsilon_i(z_2 - z_i)}{\bar z_2 - \bar z_i}\, e^{\partial_{\Delta_i}}\right] G^+_{\Delta_1+\Delta_2+1}(z_2,\bar z_2).$$
Taking conformally soft residues at $\Delta_1 = k + \varepsilon_1$, $\Delta_2 = \ell + \varepsilon_2$ for any integers $k \le 0, \ell \le 0$: $B(k+\varepsilon_1, \ell+\varepsilon_2) = \binom{-k-\ell}{-k}\frac{\varepsilon_1+\varepsilon_2}{\varepsilon_1\varepsilon_2}[1+O(\varepsilon)]$ cancels the simple pole of $G^+_{k+\ell+1+\varepsilon_1+\varepsilon_2} \sim \frac{H^+_{k+\ell+1}}{\varepsilon_1+\varepsilon_2}$ (since $k+\ell+1 \le 1$), leaving a non-zero residue:
$$\delta_{\rm IR}^{\rm 1-loop}\Big[H^+_k(z_1,\bar z_1)\, H^+_\ell(z_2,\bar z_2)\Big]_{O(\bar z_{12}^3/z_{12})} = -\frac{c_\Gamma \kappa^3}{4\epsilon}\,\frac{\bar z_{12}^3}{z_{12}}\,\binom{-k-\ell}{-k}\left[\sum_{i=3}^n \frac{\epsilon_i(z_2 - z_i)}{\bar z_2 - \bar z_i}\, e^{\partial_{\Delta_i}}\right] H^+_{k+\ell+1}(z_2,\bar z_2).$$
At $k = \ell = 0$ ($p = q = 2$, superrotation $\times$ superrotation), the middle terms $-3\bar z_1^2 \bar z_2 + 3\bar z_1\bar z_2^2$ of $\bar z_{12}^3$ lie strictly inside the finite $\overline{\mathrm{SL}(2,\mathbb{R})}$ wedge. Projecting via $H^k_m = \oint \frac{d\bar z}{2\pi i}\bar z^{m-p} H^k(z,\bar z)$ and $w^p_m = \frac{1}{\kappa}(p-m-1)!(p+m-1)! H^{4-2p}_m$ gives the antisymmetric, explicitly non-local wedge-mode obstruction
$$\delta_{\rm IR}^{\rm 1-loop}\big[w^2_{-1}, w^2_0\big](z_2) = -\frac{3}{2}\,\frac{c_\Gamma \kappa^2}{\epsilon}\left[\sum_{i=3}^n \frac{\epsilon_i(z_2 - z_i)}{\bar z_i}\, e^{\partial_{\Delta_i}}\right] w^{3/2}_{1/2}(z_2).$$
Because this depends explicitly on the positions $(z_i, \bar z_i)$ and conformal weight shifts $e^{\partial_{\Delta_i}}$ of every external hard insertion $i = 3, \dots, n$, it cannot be absorbed into any local operator at $(z_2,\bar z_2)$ (such as a central extension or $W_{1+\infty}$ deformation).

**All-loop Weinberg exponentiation:** Using $\mathcal{M}_n = \exp(\sigma_n^{\rm phys}/\epsilon)\mathcal{H}_n$, the holomorphic collinear IR factor is $\exp(\Delta\sigma^{\rm phys}/\epsilon) = 1 + \sum_{L=1}^\infty \frac{1}{L!\epsilon^L}(\Delta\sigma^{\rm phys})^L$. At $L$ loops, the leading $1/\epsilon^L$ mismatch starts at $O(\bar z_{12}^{2L+1}/z_{12})$ with $t$-factor $t^{L-1}(1-t)^{L-1}$, whose Mellin transform yields $B(\Delta_1 + L - 1, \Delta_2 + L - 1)$ acting via the $L$-particle non-local operator $\left(\sum_{i=3}^n \frac{\epsilon_i z_{2i}}{\bar z_{2i}}e^{\partial_{\Delta_i}}\right)^L$ on $G^+_{\Delta_1+\Delta_2+L}$, acquiring conformally soft poles for all $k, \ell \le 1 - L$.

---

### 3. Proof of Theorem 2: Universal IR-Finite Hard-Function $\frac{\ln(-s_{12}/\mu^2)}{z_{12}}$ Obstruction

We now prove that removing Weinberg's IR exponential to define the IR-finite hard function $\mathcal{H}_n^{\rm 1-loop}(\mu) = \mathcal{M}_n^{\rm 1-loop} - \frac{\sigma_n^{\rm phys}}{\epsilon}\mathcal{M}_n^{\rm tree}$ (or subtracting the full $D$-dimensional eikonal factor $(\kappa/2)^2 \frac{c_\Gamma}{\epsilon^2}\sum_{a<b} s_{ab}(\mu^2/(-s_{ab}))^\epsilon \mathcal{M}_n^{\rm tree}$) does **not** eliminate the non-local holomorphic collinear breakdown.

#### Step 1: Matter-Independence of the $s_{12}$-Channel Unitarity Cut
For any $n$-graviton one-loop amplitude $\mathcal{M}_n^{\rm 1-loop}(1^+, 2^+, 3^{h_3}, \dots, n^{h_n})$ in minimally coupled Einstein gravity with arbitrary massless matter of spins $s \in \{0, \tfrac{1}{2}, 1, \tfrac{3}{2}\}$ or any $\mathcal{N}=1,2,4,6,8$ supergravity, the $s_{12}$-channel discontinuity (fixing the coefficient of $\ln(-s_{12})$) is determined by the two-particle unitarity cut:
$$\mathrm{Disc}_{s_{12}}\,\mathcal{M}_n^{\rm 1-loop}(1^+, 2^+, 3^{h_3}, \dots, n^{h_n}) = \frac{i}{2}\sum_{h_a, h_b} \int d\mathrm{LIPS}(\ell_1, \ell_2)\, \mathcal{M}_4^{\rm tree}(1^+, 2^+, -\ell_1^{h_a}, -\ell_2^{h_b})\, \mathcal{M}_n^{\rm tree}(\ell_1^{-h_a}, \ell_2^{-h_b}, 3^{h_3}, \dots, n^{h_n}).$$
In minimally coupled gravity, $\mathcal{M}_4^{\rm tree}(1^+, 2^+, -\ell_1^{h_a}, -\ell_2^{h_b}) = 0$ identically for every matter helicity pair $(h_a, h_b)$ with $|h_a|, |h_b| < 2$ (by helicity/chirality/duality conservation and KLT factorization, explicitly confirmed in the supersymmetric decomposition of `hep-th/9408014` and `1111.1153` where all $\mathcal{N}=6,4,1,0$ matter-multiplet bubbles, triangles, and boxes exclude two positive-helicity legs on one side of a cut). Only internal gravitons $(h_a, h_b) = (-2, -2)$ contribute, and pure-graviton tree amplitudes $\mathcal{M}_n^{\rm tree}(\ell_1^+, \ell_2^+, 3^{h_3}, \dots, n^{h_n})$ are identical across pure Einstein gravity, Einstein+matter, and $\mathcal{N}=8$ supergravity. Therefore:
$$\mathrm{Disc}_{s_{12}}\,\mathcal{M}_n^{\rm 1-loop,\,pure\,grav}(1^+,2^+,3^{h_3},\dots,n^{h_n}) = \mathrm{Disc}_{s_{12}}\,\mathcal{M}_n^{\rm 1-loop,\,\mathcal{N}=8}(1^+,2^+,3^{h_3},\dots,n^{h_n})$$
for all $n \ge 4$ and all external graviton helicities.

#### Step 2: All-$n$ ($n \ge 5$) MHV Box Evaluation
By Step 1, for all $n \ge 5$ MHV amplitudes ($1^+, 2^+, 3^-, 4^-, 5^+, \dots, n^+$) in pure Einstein gravity, minimally coupled gravity+matter, and $\mathcal{N}=1,2,4,6,8$ supergravity, the $\ln(-s_{12})$ coefficient equals that of $M_n^{\mathcal{N}=8,\rm MHV}$, which is given through $\mathcal{O}(\epsilon^0)$ purely by one-mass and two-mass-easy scalar boxes (`hep-th/9811140` eqs. `MHVAnsatz`, `EasyTwoMassAnswer`):
$$M_n^{\mathcal{N}=8} = \frac{(-1)^n}{8}\langle m_1 m_2\rangle^8 \sum_{a < b;\, \{M,N\}} h(a, M, b)\, h(b, N, a)\,\mathrm{tr}^2[a\,M\,b\,N]\,\mathcal{I}_4^{a M b N}.$$
Among all partitions $(a, M, b, N)$, only two box classes contain $s_{12}$ among their invariants $(S_{1a}, S_{1b}, K_1^2, K_2^2)$:

1. **Class `1a` ($M = \{1,2\}$ or $N = \{1,2\}$, so $K_1^2 = s_{12}$).** From `hep-th/9811140` eq. `NonRecursiveH`, $h(a,\{1,2\},b) = \frac{[12]}{t(1-t)\langle 12\rangle} h(a,\{P\},b)$ holds identically in the holomorphic collinear limit at fixed $[12]$, and $\mathrm{tr}[a(1+2)bN] = \mathrm{tr}[a P b N]$. In `EasyTwoMassAnswer`, the sole $s_{12}$ dependence as $s_{12}\to 0$ is $-\frac{2}{\epsilon^2}(-s_{12})^{-\epsilon} = -\frac{2}{\epsilon^2} + \frac{2}{\epsilon}\ln(-s_{12}) - \ln^2(-s_{12})$ (the dilogarithms $\mathrm{Li}_2(1 - s_{12}/S) = \frac{\pi^2}{6} + \mathcal{O}(s_{12}\ln s_{12})$ have no $\ln(-s_{12})$ term). The summed prefactor multiplying $(-s_{12})^{-\epsilon}$ at $\mathcal{O}(1/\langle 12\rangle)$ is $\mathrm{Split}^{\rm tree}_-(1^+,2^+) \sum_{a<b, N} \frac{C^{(n-1)}_{a\{P\}bN}}{s_{Pa}s_{Pb}}$. Since Class `2a` below produces zero $\frac{\ln(-s_{12})}{\epsilon}$ at $\mathcal{O}(1/\langle 12\rangle)$ while the total $1/\epsilon$ IR pole $\frac{\sigma_n}{\epsilon} M_n^{\rm tree}$ has no $\frac{\ln(-s_{12})}{\epsilon}$ pole at $\mathcal{O}(1/\langle 12\rangle)$ (because $s_{12}\ln(-s_{12})\cdot \frac{1}{\langle 12\rangle} = \mathcal{O}(\langle 12\rangle^0)$), this sum vanishes identically for every $n \ge 5$ (verified numerically to $< 10^{-14}$ for $n = 5, 6, 7$). Consequently, Class `1a` contributes zero $\ln^2(-s_{12})$ and zero $\ln(-s_{12})$.

2. **Class `2a` ($a = 1, M = \{2\}, b = i \in \{3,\dots,n\}, N = \{3,\dots,n\}\setminus\{i\}$, plus $1 \leftrightarrow 2$).** These $2(n-2)$ one-mass boxes have $K_1^2 = 0$, $S_{1a} = s_{12}$, $S_{1b} = s_{2i}$, $K_2^2 = s_{N} = s_{Pi} + \mathcal{O}(\langle 12\rangle)$, and denominator $S_{1a} S_{1b} = s_{12} s_{2i}$. Using momentum conservation $K_N = -(k_1+k_2+k_i)$:
   $$\mathrm{tr}[1\,2\,i\,N] = \langle 12\rangle[2i]\langle i|K_N|1] + \langle i2\rangle[21]\langle 1|K_N|i] = -2\, s_{12}\, s_{2i} \qquad (\text{exact algebraic identity}).$$
   Since $h(1,\{2\},i) = \langle 12\rangle^{-2}\langle 2i\rangle^{-2}$, $h(i, N, 1) = t^{-1} h(i, N, P)$ (as $h(i, N, b)$ depends only on $\lambda_b$), $\langle 2i\rangle^2 = (1-t)\langle Pi\rangle^2$, and $h(i, N, P)/\langle iP\rangle^2 = (-1)^{n-1} M_{n-1}^{\rm tree}/(i\langle m_1 m_2\rangle^8)$ (`hep-th/9811140` eq. `hMrelation`), all factors collapse identically for every $n \ge 5$ to:
   $$\frac{C_{1,\{2\},i,N}}{s_{12} s_{2i}} = \frac{i}{2}\, s_{2i}\,\mathrm{Split}^{\rm tree}_-(1^+,2^+)\, M_{n-1}^{\rm tree}.$$
   Applying the exact analytic continuation identity $\mathrm{Li}_2(1 - e^w) + \mathrm{Li}_2(1 - e^{-w}) = -\frac{1}{2}w^2$ to $-2\mathrm{Li}_2(1 - s_{Pi}/s_{12})$ inside `EasyTwoMassAnswer` as $s_{12} \to 0$ yields complete cancellation of $\ln^2(-s_{2i})$, $\ln^2(-s_{Pi})$, $\frac{\pi^2}{3}$, and $\ln^2(-s_{12})\sum_i s_{Pi} = 0$, leaving:
   $$\mathcal{B}_{2a} = c_\Gamma\left(\frac{\kappa}{2}\right)^2 \mathrm{Split}^{\rm tree}_-(1^+,2^+)\, M_{n-1}^{\rm tree}\left\{\frac{\Delta\sigma_{\rm raw}}{\epsilon} - \Delta\sigma_{\rm raw}\ln\!\left(\frac{-s_{12}}{\mu^2}\right) + \sum_{i=3}^n \left[s_{1i}\,\mathrm{Li}_2\!\left(1 - \frac{s_{Pi}}{s_{1i}}\right) + s_{2i}\,\mathrm{Li}_2\!\left(1 - \frac{s_{Pi}}{s_{2i}}\right)\right]\right\},$$
   where $\Delta\sigma_{\rm raw} = \sum_{i=3}^n [s_{1i}\ln(s_{1i}/s_{Pi}) + s_{2i}\ln(s_{2i}/s_{Pi})]$ so $\left(\frac{\kappa}{2}\right)^2 c_\Gamma \Delta\sigma_{\rm raw} = \Delta\sigma^{\rm phys}$.

Since no other box class in $M_n^{\mathcal{N}=8}$ contains $s_{12}$, and since Weinberg's IR subtraction $\frac{\sigma_n^{\rm phys}}{\epsilon} \mathcal{M}_n^{\rm tree}$ (and its full $D$-dimensional eikonal extension) has zero $\ln(-s_{12})$ term at $\mathcal{O}(1/\langle 12\rangle)$, the IR-finite hard function $\mathcal{H}_n^{\rm 1-loop,MHV}(\mu)$ retains the universal non-local logarithmic singularity $-\Delta\sigma^{\rm phys}\ln(-s_{12}/\mu^2)\,\mathrm{Split}^{\rm tree}_-(1^+,2^+)\,\mathcal{M}_{n-1}^{\rm tree,MHV}$ identically in pure Einstein gravity, minimally coupled Einstein+matter, and $\mathcal{N}=1,2,4,6,8$ supergravity.

#### Step 3: Celestial Mellin Transform of the Hard-Function Logarithmic Singularity
Using $-s_{12}/\mu^2 = (-4 z_{12}\bar z_{12}/\mu^2)\, t(1-t)\,\omega_P^2$, the Mellin transform at $O(\bar z_{12}^3/z_{12})$ gives
$$\delta_{\mathcal{H}}^{\rm 1-loop}\Big[G^+_{\Delta_1}(1)\, G^+_{\Delta_2}(2)\Big]_{O(\bar z_{12}^3/z_{12})} = +\frac{c_\Gamma \kappa^3}{4}\,\frac{\bar z_{12}^3}{z_{12}}\, B(\Delta_1, \Delta_2)\left[\sum_{i=3}^n \frac{\epsilon_i(z_2 - z_i)}{\bar z_2 - \bar z_i}\, e^{\partial_{\Delta_i}}\right]\left\{\left(\ln\!\left(\frac{-4 z_{12}\bar z_{12}}{\mu^2}\right) + \psi(\Delta_1) + \psi(\Delta_2) - 2\psi(\Delta_1+\Delta_2)\right) G^+_{\Delta_1+\Delta_2+1} + 2\,\partial_{\Delta_P} G^+_{\Delta_1+\Delta_2+1}\right\}.$$
Two consequences follow immediately:
1. The $\ln(-4 z_{12}\bar z_{12}/\mu^2)/z_{12}$ term is a **non-meromorphic logarithmic branch cut** in $z_{12}$, invalidating holomorphic Cauchy contour commutators $\oint_{z_2}\frac{dz_1}{2\pi i}$ on the IR-finite hard amplitudes.
2. At $k = \ell = 0$ ($\Delta_1 = \varepsilon_1, \Delta_2 = \varepsilon_2$), using $\psi(\varepsilon) = -1/\varepsilon + O(1)$ and $2\partial_{\Delta_P} G^+_{1+\varepsilon_1+\varepsilon_2} = -2 H^+_1/(\varepsilon_1+\varepsilon_2)^2$, the diagonal pole $\frac{2}{(\varepsilon_1+\varepsilon_2)^2}$ cancels identically between $\ln(t(1-t))$ and $2\ln\omega_P$, leaving $B(\varepsilon_1,\varepsilon_2)\big[-\frac{1}{\varepsilon_1(\varepsilon_1+\varepsilon_2)} - \frac{1}{\varepsilon_2(\varepsilon_1+\varepsilon_2)}\big] = -\big(\frac{1}{\varepsilon_1^2\varepsilon_2} + \frac{1}{\varepsilon_1\varepsilon_2^2}\big)$, which directly obstructs the double-pole $\times$ single-pole OPEs $H^+_{0,-2} H^+_{0,-1}$ and $H^+_{0,-1} H^+_{0,-2}$ (equivalently reflecting $\ln(t(1-t))+2\ln\omega_P = \ln\omega_1 + \ln\omega_2 = \partial_{\Delta_1} + \partial_{\Delta_2}$).

---

### 4. Proof of Theorem 3: Higher-Pole Soft OPEs, Refutation of `2310.16687` Sec. 5, and Logarithmic-CFT Leakage

Now isolate the local tree-level collinear kernel $G^+_{\Delta_1}(1) G^+_{\Delta_2}(2) \sim -\frac{\kappa}{2 z_{12}}\sum_{n=0}^\infty B(\Delta_1-1+n, \Delta_2-1)\frac{\bar z_{12}^{n+1}}{n!}\bar\partial^n G^+_{\Delta_1+\Delta_2}(2)$ assumed in `2310.16687` Sec. 5, with higher-order poles $G^+_{k+\varepsilon} = \sum_{j=1}^{L+1} H^+_{k,-j}/\varepsilon^j + \dots$.

#### 4.1 Exact Laurent Expansion of the Beta-Function Kernel
Setting $\Delta_1 = k+\varepsilon_1$, $\Delta_2 = \ell+\varepsilon_2$, $A = 1 - k - n$, $B = 1 - \ell$, and $A+B = 2 - k - \ell - n \ge 0$ (terms with $A+B < 0$ vanish because $\bar\partial^n$ annihilates the degree-$(2-k-\ell)$ polynomial $H^{k+\ell}$):
- For **$A \ge 0, B \ge 0$** ($0 \le n \le 1-k$): using $\Gamma(-m+\varepsilon) = \frac{(-1)^m}{m!\,\varepsilon}\exp[(H_m - \gamma_E)\varepsilon + O(\varepsilon^2)]$, the Euler-Mascheroni constant $\gamma_E$ cancels identically and
  $$B(-A+\varepsilon_1, -B+\varepsilon_2) = \binom{A+B}{A}\frac{\varepsilon_1+\varepsilon_2}{\varepsilon_1\varepsilon_2}\Big[1 + (H_A - H_{A+B})\varepsilon_1 + (H_B - H_{A+B})\varepsilon_2 + \mathcal{O}(\varepsilon^2)\Big].$$
- For **$A < 0, B \ge 0, A+B \ge 0$** ($1-k < n \le 2-k-\ell$, $m_+ \equiv -A \ge 1$):
  $$B(m_+ + \varepsilon_1, -B+\varepsilon_2) = (-1)^{m_+}\frac{(m_+-1)!(B-m_+)!}{B!}\frac{\varepsilon_1+\varepsilon_2}{\varepsilon_2}\big[1 + \mathcal{O}(\varepsilon)\big],$$
  and symmetrically for $B < 0, A \ge 0, A+B \ge 0$.

#### 4.2 Diagonal-Pole Sum Rule and Refutation of `2310.16687` Eqs. (`com1w`)–(`com3w`)
Multiplying the leading term $\binom{A+B}{A}\frac{\varepsilon_1+\varepsilon_2}{\varepsilon_1\varepsilon_2}$ by $\frac{H^+_{k+\ell,-(L+1)}}{(\varepsilon_1+\varepsilon_2)^{L+1}}$ produces the diagonal pole $\frac{H^+_{k+\ell,-(L+1)}}{\varepsilon_1\varepsilon_2(\varepsilon_1+\varepsilon_2)^L}$. Because $(\varepsilon_1+\varepsilon_2)^L = \sum_{j=0}^L \binom{L}{j}\varepsilon_1^j\varepsilon_2^{L-j}$, any linear residue-extraction prescription $\Lambda$ normalized by $\Lambda[\frac{1}{\varepsilon_1\varepsilon_2}] = 1$ obeys the exact sum rule
$$\sum_{j=0}^L \binom{L}{j}\lambda_{j+1, L+1-j} = 1, \qquad \lambda_{j+1, L+1-j} \equiv \Lambda\!\left[\frac{\varepsilon_1^j \varepsilon_2^{L-j}}{\varepsilon_1\varepsilon_2(\varepsilon_1+\varepsilon_2)^L}\right].$$
At one loop ($L=1$), $\lambda_1 + \lambda_2 = 1$, where $\lambda_1$ multiplies $[w^p_{m,-2}, w^q_{n,-1}]$ and $\lambda_2$ multiplies $[w^p_{m,-1}, w^q_{n,-2}]$:
- Skew-symmetry $[w^p_{m,-2}, w^q_{n,-1}] = -[w^q_{n,-1}, w^p_{m,-2}]$ forces $\lambda_1 = \lambda_2 = \frac{1}{2}$ (which is Krishna's symmetrized contour $\mathcal{C}_{\rm sym} = \frac{1}{2}(\mathcal{C}_{12} + \mathcal{C}_{21})$ in `2310.16687` eq. `com2w`).
- However, evaluating the Jacobiator for $[w^p_{m,-1}, w^q_{n,-1}] = c_{\rm tree}\, w_{-1}$ and $[w^p_{m,-2}, w^q_{n,-1}] = \lambda\, c_{\rm tree}\, w_{-2}$ yields
  $$J(w^p_{m,-1}, w^q_{n,-1}, w^r_{k,-2}) = \lambda(1 - \lambda)\,\mathrm{ad}_{[w^p_m, w^q_n]}(w^r_{k,-2}),$$
  which vanishes if and only if $\lambda \in \{0, 1\}$. At Krishna's $\lambda = \frac{1}{2}$, $J = \frac{1}{4}\mathrm{ad}_{[w^p_m, w^q_n]}(w^r_{k,-2}) \neq 0$ (and identically for `com3w` at $L=2$; under symmetric simultaneous scaling $\varepsilon_1 = \varepsilon_2$, $\lambda_{j+1, L+1-j} = 2^{-L}$, so $\lambda(1-\lambda) = 2^{-L}(1 - 2^{-L}) \neq 0$ for all $L \ge 1$). Thus skew-symmetry and the Jacobi identity are algebraically incompatible.

#### 4.3 Harmonic-Number Mixing, Tail-Pole Out-of-Wedge Leakage, and Logarithmic-CFT Jordan Block
For $L=1$, multiplying the full Beta-function expansion by $H^+_{k+\ell,-2}/(\varepsilon_1+\varepsilon_2)^2$ generates a previously omitted $\frac{1}{\varepsilon_1\varepsilon_2}$ mixing of $H^+_{k+\ell,-2}$ into the single-pole OPE $H^+_{k,-1}(1) H^+_{\ell,-1}(2)$:
- For $0 \le n \le 1-k$ ($A, B \ge 0$): $\mathcal{C}_{12}$ ($|\varepsilon_2| \ll |\varepsilon_1|$) yields $\binom{A+B}{A}(H_A - H_{A+B})$, $\mathcal{C}_{21}$ yields $\binom{A+B}{A}(H_B - H_{A+B})$, and $\mathcal{C}_{\rm sym}$ yields $\frac{1}{2}\binom{A+B}{A}(H_A + H_B - 2 H_{A+B})$.
- For $1-k < n \le 2-k-\ell$ ($A < 0, A+B \ge 0$): $\frac{1}{\varepsilon_2(\varepsilon_1+\varepsilon_2)}$ has a non-zero $\frac{1}{\varepsilon_1\varepsilon_2}$ residue under $\mathcal{C}_{12}$ (zero under $\mathcal{C}_{21}$), contributing $\frac{1}{2}(-1)^{-A}\frac{(-A-1)!(A+B)!}{B!}$ under $\mathcal{C}_{\rm sym}$.

These tail poles are essential for bosonic exchange antisymmetry $\omega_{\rm sym}(p_1,m_1;p_2,m_2) + \omega_{\rm sym}(p_2,m_2;p_1,m_1) = 0$, and they reveal **out-of-wedge leakage**. Explicitly, at $k=\ell=0$ with $H^0_{-2}(z,\bar z) = c_0 + c_1 \bar z + c_2 \bar z^2$, the $c_2$ coefficient in the symmetrized single-pole OPE is
$$(\bar z_1 - \bar z_2)\left(-\frac{1}{2}\bar z_1^2 - \frac{1}{2}\bar z_2^2\right) c_2 = \left(-\frac{1}{2}\bar z_1^3 + \frac{1}{2}\bar z_1^2 \bar z_2 - \frac{1}{2}\bar z_1 \bar z_2^2 + \frac{1}{2}\bar z_2^3\right) c_2,$$
whose degree-3 terms $-\frac{1}{2}\bar z_1^3 + \frac{1}{2}\bar z_2^3$ exceed the wedge bound $\deg_{\bar z} \le 2 - k = 2$. Structurally, because $G^+_{k+\varepsilon}$ has $\bar h = \frac{k-2}{2} + \frac{\varepsilon}{2}$, matching $\varepsilon^{-2}$ and $\varepsilon^{-1}$ poles in $\bar L_0 G^+_{k+\varepsilon} = \bar h G^+_{k+\varepsilon}$ proves that $(H_{k,-2}, H_{k,-1})$ form a **rank-2 logarithmic CFT Jordan block**:
$$\bar L_0\, H_{k,-2} = \frac{k-2}{2}\, H_{k,-2}, \qquad \bar L_0\, H_{k,-1} = \frac{k-2}{2}\, H_{k,-1} + \frac{1}{2}\, H_{k,-2},$$
preventing $H_{k,-1}$ from transforming in a finite-dimensional $\overline{\mathrm{SL}(2,\mathbb{R})}$ polynomial representation. Projecting onto the wedge modes $(p_1, p_2) = (2, 2)$ yields
$$[w^2_{-1,-1}, w^2_{0,-1}] = -w^2_{-1,-1} - \frac{1}{4} w^2_{-1,-2}, \quad [w^2_{0,-1}, w^2_{1,-1}] = -w^2_{1,-1} + \frac{1}{2} w^2_{1,-2}, \quad [w^2_{1,-1}, w^2_{-1,-1}] = 2 w^2_{0,-1} - w^2_{0,-2}.$$
With any linear action $[w_{-2}, w_{-1}] = \lambda\, c_{\rm tree}\, w_{-2}$, the $w_{-2}$ Jacobiator on $w_{-1}$ triples gives
$$J(w^2_{-1,-1}, w^2_{0,-1}, w^2_{1,-1}) = \frac{3}{2}\lambda\, w^2_{0,-2}, \qquad J(w^2_{-1,-1}, w^2_{1,-1}, w^{5/2}_{-3/2,-1}) = +1\cdot w^{5/2}_{-3/2,-2},$$
proving that no choice of $\lambda \in \mathbb{C}$ restores the Jacobi identity.

### 5. Classical and Self-Dual Limits

Restoring $\hbar$ (with $G_N$ and classical energies $\omega_i$ fixed), every loop order $L$ carries $\hbar^L$: $\Delta\sigma^{\rm phys} = \mathcal{O}(\hbar\kappa^2\omega^2) \to 0$, Bittleston's rational anomaly $\alpha_{\rm Bitt} \propto \hbar\kappa^2(N_b - N_f) \to 0$, and $H^+_{k,-(L+1)} = \mathcal{O}(\hbar^L) \to 0$ for all $L \ge 1$. All three obstructions vanish smoothly as $\hbar \to 0$, recovering the exact tree-level $Lw_{1+\infty}$ wedge algebra. Likewise, in quantum self-dual gravity ($M_n^{\rm tree} = 0$, `2111.10392`), both Theorems 1 and 2 vanish identically because they multiply $M_{n-1}^{\rm tree}$.

---

## Verification

All derivations and claims are verified by the self-contained script [`verify.py`](file:///workspace/submission/PC-009217/verify.py) (Python 3 stdlib + `numpy` + `scipy`, no network access), which exits with code `0` in **< 15 s** (0.95 s on latest run):

- **Theorem 1 checks:**
  - Exact vanishing of $r=0$ ($\sum s_{Pi} < 8\times 10^{-15}$) and $r=1$ ($\sum \epsilon_i\omega_i z_{Pi} < 9\times 10^{-16}$) on generic momentum-conserving 5-pt and 6-pt celestial kinematics; agreement of the $r \ge 2$ closed-form Taylor series for $\Delta\sigma^{\rm phys}$ with direct evaluation to relative error $8.63\times 10^{-13}$ ($n=5$) and $2.50\times 10^{-12}$ ($n=6$).
  - Numerical verification of the $L$-loop Mellin Beta-function $B(\Delta_1+L-1, \Delta_2+L-1)$ for $L=1,2,3$ to $< 10^{-14}$.
  - Exact rational verification (`fractions.Fraction`) of the non-local wedge-mode projection $\delta_{\rm IR}^{\rm 1-loop}[w^2_{-1}, w^2_0] = -\frac{3}{2}\frac{c_\Gamma\kappa^2}{\epsilon}\sum_i \frac{\epsilon_i(z_2-z_i)}{\bar z_i}e^{\partial_{\Delta_i}} w^{3/2}_{1/2}$ and its antisymmetry.
- **Theorem 2 checks:**
  - Sheet-consistent complex dilogarithm $\mathrm{Li}_2(1-e^w)$ inversion identity verified to $< 10^{-13}$ across complex quadrants.
  - Full BDPR (`hep-th/9811140`) 4-, 5-, and 6-point $\mathcal{N}=8$ supergravity 1-loop MHV amplitudes implemented: $1/\epsilon^2 = 0$ and $1/\epsilon = \sigma_n M_n^{\rm tree}$ verified to $< 10^{-12}$ for $n=4,5,6$; exact vanishing of the Class `1a` $(-s_{12})^{-\epsilon}$ sum verified to $3.26\times 10^{-15}$ ($n=5$), $1.93\times 10^{-15}$ ($n=6$), and $1.48\times 10^{-14}$ ($n=7$).
  - Exact trace identity $\mathrm{tr}[1\,2\,i\,N] = -2 s_{12} s_{2i}$ verified to $< 10^{-13}$ ($n=5,6$).
  - Holomorphic collinear limit of $M_5^{\mathcal{N}=8}$ and $M_6^{\mathcal{N}=8}$ verified at $\delta = 10^{-6}, 10^{-7}$: $1/\epsilon$ mismatch matches $\Delta\sigma$ to $2.60\times 10^{-7}$ ($n=5$) and $1.66\times 10^{-5}$ ($n=6$); analytic Class `2a` formula (including $\mathrm{Li}_2$ terms) matches to $1.01\times 10^{-7}$ ($n=5$) and $2.67\times 10^{-6}$ ($n=6$); **IR-subtracted finite hard function $\mathcal{H}_n^{\rm 1-loop}$** logarithmic slope $\partial/\partial\ln(-s_{12})$ matches $-\Delta\sigma$ to relative error $3.73\times 10^{-6}$ ($n=5$) and $1.32\times 10^{-4}$ ($n=6$).
  - Hard-function Mellin identity ($\ln(t(1-t))$ integral to $< 10^{-14}$) and cancellation of the $1/(\varepsilon_1+\varepsilon_2)^2$ diagonal pole verified numerically.
  - Exact rational verification of Dunbar-Norridge (`hep-th/9408014`) 4-pt pure gravity supersymmetric decomposition $A^{[2]} = A^{\mathcal{N}=8} - 8 A^{\mathcal{N}=6} + 20 A^{\mathcal{N}=4} - 16 A^{\mathcal{N}=1} + A^{[0]}$, confirming zero $\ln(-s_{34})$ in every matter multiplet.
- **Theorem 3 checks (100% exact `fractions.Fraction` arithmetic + 2D Cauchy contour cross-check):**
  - Tree-level mode projection ($p \le 4$) and Jacobi identity ($p \le 3$): 0 mismatches.
  - Refutation of `2310.16687` eqs. (`com1w`)–(`com3w`): $J = \frac{1}{4}\mathrm{ad}_{[X,Y]}(Z)$ verified on all 1,836 non-zero triples for $p,q,r \le 3$ (explicit witnesses $-\frac{1}{2}$ and $-\frac{3}{4}$).
  - All-loop ($L = 1, \dots, 5$) diagonal-pole sum rule and Jacobi failure verified rationally.
  - Beta-function harmonic-number and tail-pole Laurent expansions verified numerically against `scipy.special.beta`.
  - Exact antisymmetry of harmonic+tail mixing $\omega_{\rm sym}$ verified across all $p_1, p_2 \le 4$; Jacobiator $J_{-2}(w_{-1}, w_{-1}, w_{-1})$ evaluated on all $p,q,r \in \{2, \tfrac{5}{2}, 3\}$ yielding 198 non-zero triples including $J(w^2_{-1}, w^2_0, w^2_1) = \frac{3}{2}\lambda\, w^2_{0,-2}$ and $J(w^2_{-1}, w^2_1, w^{5/2}_{-3/2}) = +1\cdot w^{5/2}_{-3/2,-2}$.
  - Direct numerical 2D Cauchy contour integration confirms the out-of-wedge degree-3 polynomial $-\frac{1}{2}\bar z_1^3 + \frac{1}{2}\bar z_1^2 \bar z_2 - \frac{1}{2}\bar z_1 \bar z_2^2 + \frac{1}{2}\bar z_2^3$ to $1.86\times 10^{-14}$.

---

## Sources

All listed sources were downloaded and opened directly:

1. A. Ball, S. A. Narayanan, J. Salzer, A. Strominger, *Perturbatively Exact $w_{1+\infty}$ Asymptotic Symmetry of Quantum Self-Dual Gravity*, JHEP 01 (2022) 114, [arXiv:2111.10392](https://arxiv.org/abs/2111.10392).
2. R. Bittleston, *On the associativity of 1-loop corrections to the celestial operator product in gravity*, JHEP 01 (2023) 018, [arXiv:2211.06417](https://arxiv.org/abs/2211.06417), [DOI:10.1007/JHEP01(2023)018](https://link.springer.com/article/10.1007/JHEP01(2023)018).
3. H. Krishna, *Celestial gluon and graviton OPE at loop level*, [arXiv:2310.16687](https://arxiv.org/abs/2310.16687).
4. B. Zhu, *Topics in Celestial holography: A bottom-up perspective*, Physics Reports (2026), [arXiv:2606.24285](https://arxiv.org/abs/2606.24285).
5. D. C. Dunbar, P. S. Norridge, *Calculation of Graviton Scattering Amplitudes using String-Based Methods*, Nucl. Phys. B 433 (1995) 181, [arXiv:hep-th/9408014](https://arxiv.org/abs/hep-th/9408014).
6. Z. Bern, L. Dixon, M. Perelstein, J. S. Rozowsky, *Multi-Leg One-Loop Gravity Amplitudes from Gauge Theory*, Nucl. Phys. B 546 (1999) 423, [arXiv:hep-th/9811140](https://arxiv.org/abs/hep-th/9811140).
7. D. C. Dunbar, J. H. Ettle, W. B. Perkins, *The $n$-point MHV one-loop Amplitude in $\mathcal{N}=4$ Supergravity*, [arXiv:1111.1153](https://arxiv.org/abs/1111.1153).
8. Z. Bern, S. Davies, J. Nohle, *On Loop Corrections to Subleading Soft Behavior of Gluons and Gravitons*, [arXiv:1405.1015](https://arxiv.org/abs/1405.1015).
9. S. He, Y.-t. Huang, C. Wen, *Loop Corrections to Soft Theorems in Gauge Theories and Gravity*, [arXiv:1405.1410](https://arxiv.org/abs/1405.1410).
10. K. Costello, N. M. Paquette, *On the associativity of one-loop corrections to the celestial OPE*, [arXiv:2204.05301](https://arxiv.org/abs/2204.05301).
11. R. Bhardwaj, L. Lippstreu, L. Ren, M. Spradlin, A. Yelleshpur Srikant, A. Volovich, *Loop-level gluon OPEs in celestial holography*, [arXiv:2208.14416](https://arxiv.org/abs/2208.14416).
12. S. Choi, A. Kadhe, A. Puhm, *Celestial Ward identities for logarithmic soft theorems*, [arXiv:2601.05951](https://arxiv.org/abs/2601.05951).
13. J. Mago, L. Ren, A. Yelleshpur Srikant, A. Volovich, *Deformed $w_{1+\infty}$ Algebras in the Celestial CFT*, [arXiv:2111.11356](https://arxiv.org/abs/2111.11356).
14. L. Ren, M. Spradlin, A. Yelleshpur Srikant, A. Volovich, *On Effective Field Theories with Celestial Duals*, [arXiv:2206.08322](https://arxiv.org/abs/2206.08322).
15. L. Donnay, K. Nguyen, R. Ruzziconi, *Loop-corrected subleading soft theorem and the celestial stress tensor*, [arXiv:2205.11477](https://arxiv.org/abs/2205.11477).
16. S. Agrawal, L. Donnay, K. Nguyen, R. Ruzziconi, *Logarithmic soft graviton theorems from superrotation Ward identities*, [arXiv:2309.11220](https://arxiv.org/abs/2309.11220).

---

## Comparison with known results

**Earlier Physics Commons submissions:** None (0 matching issues for `[PC-9217]` / `[PC-009217]` in `OpenRSI-Foundation/physics-commons` as of 2026-12-28).

| Sector / Paper | Known Result | Our New Contribution |
|---|---|---|
| **Quantum SDG** (`2111.10392`) | $M_n^{\rm tree}=0$; 1-loop exact all-plus amplitudes preserve $Lw_{1+\infty}$ identically. | Consistent: Theorems 1 & 2 are proportional to $M_{n-1}^{\rm tree}$ and vanish identically in SDG. |
| **Near-SDG single-minus** (`2211.06417`, `2204.05301`) | Rational $O(1/z_{12}^2)$ twistor anomaly $\propto N_b - N_f$; cancelled by supersymmetry ($N_b=N_f$) or a 4th-order axion. | Strictly superseded in non-self-dual gravity ($M_n^{\rm tree}\neq 0$): Theorems 1 & 2 prove universal non-local $O(\bar z_{12}^3/z_{12})$ IR and IR-finite $\ln(-s_{12}/\mu^2)$ obstructions that **persist unchanged in $\mathcal{N}=8$ supergravity and axion-coupled theories** where $N_b = N_f$. |
| **Loop-level soft-graviton OPE** (`2310.16687` Sec. 5) | Assumed BDPR true-collinear non-renormalization holds for celestial OPE; claimed symmetrized double-pole $w_\infty$ algebra with factor $\frac{1}{2}$ (`com1w`–`com3w`). | **Directly refuted on two independent grounds:** (i) true-collinear non-renormalization fails in the holomorphic collinear limit at all $r \ge 2$ (Theorems 1–2); (ii) Krishna's eqs. (`com1w`)–(`com3w`) violate the Jacobi identity by $\frac{1}{4}\mathrm{ad}_{[X,Y]}(Z)$ and omit harmonic-number + tail-pole mixing, out-of-wedge leakage, and the rank-2 logarithmic-CFT Jordan block (Theorem 3). |
| **Logarithmic soft theorems** (`2601.05951`, `2309.11220`, `2205.11477`) | Established non-local Ward identities and non-commuting consecutive double-soft limits for BMS ($\Delta=1,0$), leaving the $w_{1+\infty}$ tower open. | Connects directly to the entire $Lw_{1+\infty}$ tower: our all-loop IR threshold $k,\ell \le 1 - L$ matches the $\Delta = 1 - L$ logarithmic soft hierarchy, and Theorems 2–3 identify both the non-meromorphic hard-function $\ln(-s_{12}/\mu^2)/z_{12}$ branch cut and the diagonal-pole / Jordan-cell obstruction across all weights $p \ge 2$. |
| **Tree-level EFT deformations** (`2111.11356`, `2206.08322`) | Higher-derivative non-minimal couplings deform local $Lw_{1+\infty}$ subject to Jacobi constraints. | Contrasts sharply with loop corrections in minimal Einstein gravity: non-minimal tree couplings give local meromorphic deformations, whereas minimal loop corrections induce non-local multi-particle operators and $\ln(z_{12})/z_{12}$ branch cuts that cannot be absorbed into any local deformation. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-149 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
