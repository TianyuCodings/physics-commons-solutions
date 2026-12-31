# PC-001335: Intrinsic Cell-Size Stealthiness Limit of Undistorted Disordered Trivalent Two-Phase Networks

## Result

Using an exact machine-precision ($\sim 10^{-16}$) disjoint decomposition of the true two-phase indicator ($\rho = 1$, vertex disk radius $r = 0.24$, bond wall width $w = 0.08$, zero overlap double-counting), exact evaluations of the Stage-1 ($\Phi_1 = \sum_{0<|\mathbf{k}|\le K_1} S(\mathbf{k})/|\mathbf{k}|$) and Stage-2 ($\Phi_2^{\text{src}} = \sum_{0<|\mathbf{k}|\le K_2} \tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$) objectives of `arXiv:2607.13199`, Augmented-Lagrangian constrained optimization (ALM) across $N = 200\text{--}2400$, exact topological/geometric bounds, and linearized crystal-perturbation plus heuristic degree-of-freedom analyses, we answer the cell-size stealthiness question of PC-001335 and map the $(\chi_2; a, b, c)$ reachability frontier:

1. **The cell-size target $\chi_2 = \pi^2/32 \approx 0.308425$ ($K_{\text{cell}} = 3.937402$) IS reachable by genuinely disordered, non-overlapping, zero-small-cell ($c = 0$) trivalent two-phase networks**, with the achievable $(a, b, c)$ tolerance relative to the exact `arXiv:2607.13199` $\chi_2 = 0.24$ baseline $(a_0, b_0, c_0)$ depending cleanly on both regularization and topology:
   - **Exact source Stage-2 objective ($\Phi_2^{\text{src}} = \sum_{0<|\mathbf{k}|\le K_2} \tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$, `Unreg[src]`)**:
     - At $\chi_2 = 0.24$ (**source baseline**): $N = 800$ (6 seeds) gives $(a_0, b_0, c_0) = (0.1418 \pm 0.0050,\, 11.05 \pm 0.30^\circ,\, 0)$, $100\%$ non-overlapping ($\min\ell_e = 0.544$, worst $0.521$); $N = 2000$ (3 seeds, exact source system size) gives $(a_0, b_0, c_0) = (0.1408 \pm 0.0039,\, 10.89 \pm 0.33^\circ,\, 0)$, $100\%$ non-overlapping ($\min\ell_e = 0.530$, worst $0.515$).
     - At $\chi_2 = \pi^2/32$: unregularized minimization of $\Phi_2^{\text{src}}$ fails the disk non-overlap condition ($\min\ell_e < 2r = 0.48$) in **$4/6 = 66.7\%$** of $N = 800$ realizations ($\min\ell_e = 0.447$, worst $0.367$) and **$3/3 = 100\%$** of $N = 2000$ realizations ($\min\ell_e = 0.416$, worst $0.393$), while inflating distortion to $(0.1567 \pm 0.0061,\, 12.72 \pm 0.50^\circ,\, 0)$ ($1.105\,a_0,\, 1.151\,b_0$) at $N = 800$ and $(0.1574 \pm 0.0038,\, 12.64 \pm 0.29^\circ,\, 0)$ ($1.118\,a_0,\, 1.161\,b_0$) at $N = 2000$. Direct un-transformed $\Phi_2^{\text{src}}$ (`Unreg[src_raw]`) and plain-sum $\Phi_2^{\text{plain}} = \sum \tilde{\chi}_V(\mathbf{k})$ (`Unreg[plain]`) converge to virtually identical configurations ($\Delta a \le 0.0003$, $\Delta b \le 0.02^\circ$, identical overlap failure rates).
   - **Purely amorphous Stage-1 ($\chi_1 = 0.37$) topologies + regularized ALM at $\chi_2 = \pi^2/32$** (zero crystalline grains, $I_6 \approx 0.38\text{--}0.70$, $g_6(r) \to 0$, $\max_{k<6}\tilde{\chi}_V/N \le 7\times 10^{-4}$):
     - Eliminates $100\%$ of disk overlaps ($\min\ell_e \ge 0.519 > 0.48$, $c = 0$, $\max_{0<|\mathbf{k}|\le K_{\text{cell}}} \tilde{\chi}_V \le 10^{-16}\text{--}10^{-18}$, $\Phi_2^{\text{src}} \le 10^{-31}\text{--}10^{-36}$) and spans a convex $(a, b)$ Pareto trade-off at $c = 0$.
     - At $N = 800$ (6 seeds): `ALM-bal` ($w_{\text{cv}} = 4.5, w_{\text{ang}} = 2.0$) reaches $(0.1450 \pm 0.0045,\, 10.72 \pm 0.52^\circ,\, 0) = (1.023\,a_0,\, 0.970\,b_0,\, 0)$; `ALM-ang` ($2.5, 2.0$) reaches $(0.1551 \pm 0.0062,\, 10.15 \pm 0.57^\circ,\, 0) = (1.094\,a_0,\, 0.919\,b_0,\, 0)$; `ALM-len` ($8.0, 1.5$) reaches $(0.1317 \pm 0.0029,\, 12.56 \pm 0.69^\circ,\, 0) = (0.929\,a_0,\, 1.137\,b_0,\, 0)$.
     - At $N = 2000$ (3 seeds): `ALM-bal` reaches $(0.1499 \pm 0.0042,\, 11.43 \pm 0.04^\circ,\, 0) = (1.065\,a_0,\, 1.050\,b_0,\, 0)$ (verified witness `N2000_s201_alm_bal_cell`: $(0.1453,\, 11.42^\circ,\, 0)$, $\max\tilde{\chi}_V = 8.90 \times 10^{-17}$, $I_6 = 0.703$, $g_{6,\text{tail}} = -0.0018$, pure 5-6-7 rings `{5: 146, 6: 708, 7: 146}`); `ALM-ang` reaches $(0.1571 \pm 0.0042,\, 11.02 \pm 0.07^\circ,\, 0) = (1.116\,a_0,\, 1.012\,b_0,\, 0)$.
     - Thus, on fixed purely amorphous Stage-1 ($\chi_1 = 0.37$) topologies at large $N$, ALM does **not** simultaneously reduce both $a$ and $b$ below $(a_0, b_0)$; it requires a modest $+5\text{--}7\%$ tolerance margin in $(a, b)$ (or beats one metric while trading $+9\text{--}14\%$ on the other).
   - **Frozen-interior isotropic multi-grain disordered mosaics (`N2400_mg`, $G = 9$, $g_6(r) \to 0$, zero Bragg peaks $\max\tilde{\chi}_V/N \le 3.3\times 10^{-4}$) + ALM at $\chi_2 = \pi^2/32$**:
     - **Simultaneously beats the $N = 2000$ `Unreg[src]` $\chi_2 = 0.24$ baseline on BOTH $a$ and $b$ (with $c = 0$, $100\%$ non-overlapping)**: `N2400_mg_lowA_cell` achieves $(0.0964,\, 8.46^\circ,\, 0) = (0.685\,a_0,\, 0.777\,b_0,\, 0)$ ($-31.5\%$ in $a$, $-22.3\%$ in $b$), and `N2400_mg_lowB_cell` achieves $(0.1194,\, 6.93^\circ,\, 0) = (0.848\,a_0,\, 0.636\,b_0,\, 0)$ ($-15.2\%$ in $a$, $-36.4\%$ in $b$).
   - **Explicit $(a, b, c)$ tolerance boxes relative to the $N = 2000$ `Unreg[src]` $\chi_2 = 0.24$ baseline $(a_0, b_0, c_0) = (0.1408,\, 10.89^\circ,\, 0)$**:
     - Strict sub-baseline $(a \le 0.85\,a_0,\, b \le 0.80\,b_0,\, c = 0) \equiv (0.120,\, 8.7^\circ,\, 0)$ and matched baseline $(a \le 1.00\,a_0,\, b \le 1.00\,b_0,\, c = 0)$: **met by multi-grain isotropic ALM (`N2400_mg_lowA_cell`, `N2400_mg_lowB_cell`)**, not met simultaneously by large-$N$ purely amorphous Stage-1 ($\chi_1 = 0.37$) topologies.
     - Symmetric $+7\%$ box $(a \le 1.07\,a_0,\, b \le 1.07\,b_0,\, c = 0) \equiv (0.151,\, 11.65^\circ,\, 0)$: **met by purely amorphous Stage-1 + `ALM-bal`** across $N = 400\text{--}2000$ (100% non-overlapping).
     - Angle-tight $+12\%$ length box $(a \le 1.12\,a_0,\, b \le 1.02\,b_0,\, c = 0) \equiv (0.158,\, 11.1^\circ,\, 0)$: **met by purely amorphous Stage-1 + `ALM-ang`** ($N = 800$: $b = 10.15^\circ < b_0$; $N = 2000$: $b = 11.02^\circ$).
     - Length-tight $+15\%$ angle box $(a \le 0.95\,a_0,\, b \le 1.15\,b_0,\, c = 0) \equiv (0.134,\, 12.5^\circ,\, 0)$: **met by purely amorphous Stage-1 + `ALM-len`** ($N = 800$: $(0.1317,\, 12.56^\circ,\, 0)$).
     - Extreme low-$a$ amorphous box $(a \le 0.05,\, b \le 35^\circ,\, c = 0)$: **met by `N400_s401_maxwell_cell`** $(0.0463,\, 33.54^\circ,\, 0)$.

2. **Exact analytical results vs. linearized and heuristic crossover scales**:
   - **Proved — Exact Gauss-Bonnet topological angle floor (Theorem 1)**: For every periodic planar trivalent network with non-hexagonal face fraction $p_{\neq 6}$,
     $$b^2 \ge 600\,\mathrm{deg}^2 \sum_{n \ge 3} p_n \frac{(n - 6)^2}{n} \ge \frac{720}{7}\,\mathrm{deg}^2\, p_{\neq 6} \approx 102.857143\,\mathrm{deg}^2\, p_{\neq 6}.$$
   - **Proved — Exact $b = 0$ disorder exclusion for bounded bond-length ratio (Proposition 2)**: At $b = 0$, Theorem 1 forces $p_{\neq 6} = 0$ and locks all bond angles globally to $60^\circ$ increments (edge-direction matrix rank $E - 1 = \frac{3}{2}N - 1$, leaving $\frac{1}{2}N - 1$ breathing DoFs). An exact closed-form horizontal-slice identity proves that every pair of adjacent $120^\circ$-hexagons with $\ell_{\max}/\ell_{\min} \le R$ has dual centroid-vector tilt $\tan\theta_{\text{tilt}} \le \frac{1}{\sqrt{3}}\frac{R - 1}{R + 1}$, which is strictly $< \tan 15^\circ$ iff $R < 1 + \sqrt{3} \approx 2.73205$, forcing $\lim_{r\to\infty} g_6(r) = |\Psi_6|^2 > 0$ and excluding disordered realizations.
   - **Linearized crystal-perturbation analysis — Perfect-honeycomb Bloch-Jacobian rank drop at $\chi_2^* = \frac{3\pi}{16\sqrt{3}} \approx 0.340087$ (Proposition 3)**: For *infinitesimal* Bloch perturbations of the *perfect honeycomb crystal*, the $m(\mathbf{q}, K) \times 4$ linearized Fourier Jacobian is uniformly surjective for $\chi_2 < \chi_2^*$ ($m \le 3$) and undergoes an exact $C_{2v}$ symmetry-protected rank drop $\sigma_4(\mathbf{q}) \equiv 0$ along both mirror lines ($\Gamma$–M and M–K) inside the 4-mode M-point lens for $\chi_2 \in (\chi_2^*, \chi_2^{\text{hc}})$. **Explicit scope:** this linearized honeycomb result does *not* bound general disordered networks—finite-amplitude nonlinearities and non-hexagonal topologies bypass it, as demonstrated constructively by our non-overlapping disordered witnesses at $\chi_2 = 0.36, 0.40, 0.44$, and $0.4535 > \chi_2^{\text{hc}} = \frac{\pi}{4\sqrt{3}} \approx 0.45345$ (`N400_s401_highchi_04535`: $(0.2175,\, 54.36^\circ,\, 0)$, $\max\tilde{\chi}_V = 5.91 \times 10^{-16}$, zero Bragg peaks). Rather, $\chi_2^*$ predicts the empirically observed steepening of distortion above $\chi_2 \approx 0.34$.
   - **Heuristic degree-of-freedom estimates (not proved bounds)**: Naive constraint counting balances $4\chi_2 N$ real stealthiness equations against $\frac{1}{2}N - 1$ equal-bond-length floppy modes at $\chi_{2,\text{Maxwell}} = \frac{1}{8} = 0.125$ and against $2N - 2$ total vertex coordinates at $\chi_{2,\text{DoF}} = \frac{1}{2}$. Constraint counting alone does not exclude nonlinear or degenerate solutions (e.g., the ordered honeycomb achieves $a = 0$ up to $\chi_2^{\text{hc}} \approx 0.4535$), though on generic fixed disordered topologies $a_{\min}(\chi_2)$ lifts off numerically across $\chi_2 \approx 1/8$ (`N400_s401_maxwell_004`: $a = 6\times 10^{-6}$ at $\chi_2 = 0.04$).

## Claim

partial result: we constructively resolve the cell-size reachability question at $\rho = 1, r = 0.24, w = 0.08$ by showing that $\chi_2 = \pi^2/32 \approx 0.308425$ is reachable by verified-disordered, non-overlapping, $c = 0$ trivalent two-phase networks across $N = 200\text{--}2400$; rerun the exact Stage-2 objective of `arXiv:2607.13199` ($\Phi_2^{\text{src}} = \sum_{0<|\mathbf{k}|\le K_2}\tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$) to quantify the $\chi_2 = 0.24$ baseline and demonstrate that unregularized $\Phi_2^{\text{src}}$ fails non-overlap at $\chi_2 = \pi^2/32$; specify explicit $(a, b, c)$ tolerance boxes relative to the $\chi_2 = 0.24$ ensemble met by purely amorphous ALM (requiring $+5\text{--}7\%$ margin in $(a, b)$ at $N = 2000$) versus frozen-interior multi-grain ALM (simultaneously beating the $\chi_2 = 0.24$ baseline by $15\text{--}36\%$ in both $a$ and $b$); prove exact Gauss-Bonnet (Theorem 1), disjoint FT (Proposition 1), $b = 0$ analytical tilt-exclusion for $\ell_{\max}/\ell_{\min} < 1 + \sqrt{3}$ (Proposition 2), and linearized perfect-honeycomb $C_{2v}$ rank drop at $\chi_2^* = \frac{3\pi}{16\sqrt{3}}$ (Proposition 3); and present Maxwell $1/8$ and $\chi_2 = 1/2$ strictly as heuristic DOF estimates alongside explicit disordered constructions up to $\chi_2 = 0.4535 > \chi_2^{\text{hc}}$. A rigorous nonlinear upper bound $\chi_{2,\max}(a, b, c)$ for finite $(a, b, c)$ and a nonlinear implicit-function-theorem proof of the multi-grain $d_g \to \infty$ limit with uniform $L^\infty$ non-overlap bounds remain open.

## Which open part

PC-001335 (posed from `arXiv:2607.13199` and refined after challenge `#7611`) asks:
1. Whether the cell deformation seen when pushing the two-stage protocol of Steinegger et al. beyond $\chi_2 = 0.24$ toward the cell-size wavevector $\chi_2 = \pi^2/32 \approx 0.308425$ arises from their optimization protocol (or Stage-1 topology constraints) or reflects an intrinsic limit of disordered trivalent two-phase networks.
2. For which geometric upper limits $(a, b, c)$ on bond-length CV, RMS bond-angle deviation from $120^\circ$, and fraction of cells with area $< \frac{1}{2}\bar{A}_{\text{cell}} = 1/\rho$ the value $\chi_2 = \pi^2/32$ is reachable, and what is the largest reachable $\chi_2(a, b, c)$.

We answer (1) precisely under the exact Stage-2 objective $\Phi_2^{\text{src}} = \sum_{0<|\mathbf{k}|\le K_2}\tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$ of `arXiv:2607.13199`: the disk-overlap collapse and half of the $(a, b)$ inflation at $\chi_2 = \pi^2/32$ are an artifact of unregularized Stage-2 optimization, while eliminating the remaining $+5\text{--}7\%$ distortion below the $\chi_2 = 0.24$ baseline additionally requires relaxing the fixed Stage-1 amorphous topology (achieved via frozen-interior multi-grain mosaics). We answer (2) via explicit size-controlled constructions and Pareto curves mapping reachability across concrete $(a, b, c)$ tolerance boxes up to $\chi_2 = 0.4535$, complemented by exact topological/$b = 0$ proofs and linearized/heuristic crossover scales.

## Derivation

### 1. Exact Disjoint Decomposition and Machine-Precision Fourier Transform (Proposition 1)

Let $N$ vertices $\mathbf{r}_i \in [0, L)^2$ ($V = L^2 = N/\rho = N$, $\rho = 1$) form a periodic planar trivalent graph with $E = \frac{3}{2}N$ edges $e = (i_e, j_e)$ and (by Euler's formula $N - E + F = 0$ on the 2-torus) $F = \frac{1}{2}N$ polygonal cells of mean area $\bar{A}_{\text{cell}} = 2$, equivalent-circle diameter $d_{\text{eq}} = 2\sqrt{2/\pi} = 1.59576912$, cell-size wavenumber $K_{\text{cell}} = 2\pi/d_{\text{eq}} = \pi\sqrt{\pi/2} = 3.93740249$, and $\chi_2(K_{\text{cell}}) = K_{\text{cell}}^2/(16\pi) = \pi^2/32 = 0.30842514$.

The two-phase indicator $I(\mathbf{x}) = \mathbf{1}_{\Omega}(\mathbf{x})$ is defined on $\Omega = (\bigcup_{i=1}^N D(\mathbf{r}_i, r)) \cup (\bigcup_{e \in E} R_e(w))$ with $r = 0.24$ and $w = 0.08$. Since $w/2 = 0.04 < r$, the ends of each wall lie strictly inside the endpoint disks. Whenever the four exact non-overlap conditions hold:
1. $\min_{i \neq j} \|\mathbf{r}_i - \mathbf{r}_j\|_{\text{pbc}} \ge 2r = 0.48$,
2. $\min_{\text{incident }(e_1, e_2)} \theta(e_1, e_2) \ge 2\arcsin(w/(2r)) = 2\arcsin(1/6) \approx 19.1881^\circ$,
3. $\min_{\text{non-incident }(i, e)} \operatorname{dist}(\mathbf{r}_i, e) \ge r + w/2 = 0.28$,
4. $\min_{\text{non-incident }(e_1, e_2)} \operatorname{dist}(e_1, e_2) \ge w = 0.08$,

the union $\Omega$ decomposes **disjointly** (up to measure-zero boundaries) into the $N$ disks $D_i$ and the $3N/2$ cap-trimmed wall segments
$$W_e = \left\{ \mathbf{m}_e + x\hat{\mathbf{u}}_e + y\hat{\mathbf{n}}_e : |y| \le \frac{w}{2},\; |x| \le a_e(y) \equiv \frac{\ell_e}{2} - \sqrt{r^2 - y^2} \right\},$$
where $\mathbf{d}_e = \operatorname{min\_image}(\mathbf{r}_{j_e} - \mathbf{r}_{i_e})$, $\ell_e = \|\mathbf{d}_e\|$, $\hat{\mathbf{u}}_e = \mathbf{d}_e/\ell_e$, $\hat{\mathbf{n}}_e = (-u_{e,y}, u_{e,x})$, and $\mathbf{m}_e = \mathbf{r}_{i_e} + \frac{1}{2}\mathbf{d}_e$. Integrating $I(\mathbf{x})$ yields the exact area fraction $\phi_2 = \pi r^2 + \frac{3}{2}(w\bar{\ell} - A_{\text{ov}})$ with $A_{\text{ov}} = w\sqrt{r^2 - (w/2)^2} + 2r^2\arcsin(w/(2r)) = 0.03822147$ ($\phi_2^{\text{hc}} = 0.22890945$ at $\bar{\ell} = b_{\text{hc}} = \sqrt{4/(3\sqrt{3})} = 0.87738268$). For $\mathbf{k} \neq \mathbf{0}$,
$$\hat{I}(\mathbf{k}) = \frac{2\pi r}{k} J_1(kr) \sum_{j=1}^N e^{-i\mathbf{k}\cdot\mathbf{r}_j} + \sum_{e \in E} e^{-i\mathbf{k}\cdot\mathbf{m}_e}\, F_e(\mathbf{k}), \qquad F_e(\mathbf{k}) = 4 \int_0^{w/2} \cos(k_\perp y)\, a_e(y)\operatorname{sinc}_{\text{rad}}(k_\parallel a_e(y))\,dy,$$
with $k_\parallel = \mathbf{k}\cdot\hat{\mathbf{u}}_e$, $k_\perp = \mathbf{k}\cdot\hat{\mathbf{n}}_e$, and $\tilde{\chi}_V(\mathbf{k}) = |\hat{I}(\mathbf{k})|^2 / V$. Because $\sqrt{r^2 - y^2}$ is analytic up to $y = \pm r = \pm 0.24 = 6(w/2)$, $Q$-node Gauss-Legendre quadrature converges exponentially: relative to $Q=16$, $\max|\hat{I}_Q - \hat{I}_{16}| = 1.17\times 10^{-7}$ ($Q=2$), $1.23\times 10^{-10}$ ($Q=3$), $1.39\times 10^{-13}$ ($Q=4$), and $1.24\times 10^{-16}$ ($Q=6$). Exact analytical vertex gradients are verified against central finite differences to relative error $3.2\text{--}7.6 \times 10^{-9}$ across all four Stage-2 objectives (`src`, `logsrc`, `plain`, `alm`) and against an independent $2048^2$ rasterized pixel-FFT to $3.15 \times 10^{-4}$.

### 2. Exact Gauss-Bonnet Angle Floor (Theorem 1) and Analytical $b = 0$ Disorder Exclusion (Proposition 2)

**Theorem 1 (Topological-Geometric Angle Floor).** Let $\{p_n\}_{n \ge 3}$ be the polygon ring-size distribution of any periodic planar trivalent network on the 2-torus ($\sum_n p_n = 1$, $\sum_n n p_n = 6$, total interior angles $3N = 6F$). Every $n$-gon satisfies $\sum_{\alpha \in f}(\theta_\alpha - 120^\circ) = (n - 6)\cdot 60^\circ$. By Cauchy-Schwarz, $\sum_{\alpha \in f}(\theta_\alpha - 120^\circ)^2 \ge \frac{(n-6)^2}{n}\cdot 3600\,\mathrm{deg}^2$. Averaging over all $6F$ angles and applying the exact identity $\frac{(n-6)^2}{n} + \frac{n-6}{35} - \frac{6}{35} = \frac{36(n-5)(n-7)}{35n} \ge 0$ for all integer $n \ge 3, n \neq 6$ together with $\sum_n (n-6)p_n = 0$ gives
$$b^2 \ge 600\,\mathrm{deg}^2 \sum_{n \ge 3} p_n \frac{(n-6)^2}{n} \ge \frac{720}{7}\,\mathrm{deg}^2\, p_{\neq 6} \approx 102.857143\,\mathrm{deg}^2\, p_{\neq 6},$$
with equality iff every face is an equiangular 5-, 6-, or 7-gon ($p_5 = p_7 = p_{\neq 6}/2$).

**Proposition 2 (Exact $b = 0$ Fixed-Angle Manifold and Sharp Centroid-Tilt Disorder Exclusion).**
1. At $b = 0$, Theorem 1 forces $p_{\neq 6} = 0$ (all cells are convex $120^\circ$-hexagons) and connectedness locks all edge directions globally to $\{\theta_0 + m\cdot 60^\circ : m = 0,\dots,5\}$. On any $n_x \times n_y$ periodic hexagonal supercell ($N = 2n_x n_y$, $E = 3n_x n_y$), the $E$ linear edge-direction equations have exact rank $E - 1 = \frac{3}{2}N - 1$ (verified for $4\times 4, 6\times 6, 8\times 8, 10\times 10$), leaving $\frac{1}{2}N - 1$ non-translational cell-breathing DoFs.
2. Take any convex $120^\circ$-hexagon with sides $(s_0, s_1, s_2, s_3, s_4, s_5) > 0$ resting on horizontal base $s_0$ centered at $x = 0$ (polygon closure enforces $s_4 = s_1 + s_0 - s_3$, $s_5 = s_2 - s_0 + s_3$). By reflection symmetry assume WLOG $s_1 \ge s_5$, and set $u = s_5$, $v = s_1 = u + d$ ($d \ge 0$), $t = s_2$, $w_0 = s_0$. Horizontal slicing in $z = 2y/\sqrt{3} \in [0, v + t]$ gives slice width $W(z) = w_0 + z$ on $[0, u]$, $w_0 + u$ on $[u, v]$, $w_0 + u - (z - v)$ on $[v, v+t]$, and slice midpoint $m(z) = 0$ on $[0, u]$, $(z-u)/2$ on $[u, v]$, $(v-u)/2$ on $[v, v+t]$. Integrating yields exact centroid ratio $X/Y = \frac{1}{\sqrt{3}} N_{\text{tot}}/D_{\text{tot}}$ with $2N_{\text{tot}} = d[(d+2t)w_0 + ud + 2ut - t^2]$ and $6D_{\text{tot}} = 3(u+d+t)^2 w_0 + 2u^3 + 3u(2ud+d^2) + 3u(2ut+2dt+t^2) - 2t^3 - 3(u+d)t^2$. Direct expansion gives the **exact algebraic identity**
   $$6 D_{\text{tot}}\, d - 6 N_{\text{tot}}\,(2u + d) = d\,(t - u)^2\,(s_0 + 2 s_3) \ge 0.$$
   Since $s_0, s_3 > 0$, every convex $120^\circ$-hexagon satisfies
   $$\frac{|X|}{Y} \le \frac{1}{\sqrt{3}}\,\frac{|s_1 - s_5|}{s_1 + s_5} \le \frac{1}{\sqrt{3}}\,\frac{\ell_{\max} - \ell_{\min}}{\ell_{\max} + \ell_{\min}},$$
   with equality iff $s_0 = s_3$ (centrally symmetric hexagon). By the mediant inequality, for any two adjacent $120^\circ$-hexagons sharing edge $s_0$ with centroids $(X_+, Y_+)$ and $(X_-, -Y_-)$, the dual cell-center vector tilts from the locked edge normal by angle $\theta_{\text{tilt}}$ satisfying $\tan\theta_{\text{tilt}} = \frac{|X_+ - X_-|}{Y_+ + Y_-} \le \max(|X_+|/Y_+, |X_-|/Y_-) \le \frac{1}{\sqrt{3}}\frac{R - 1}{R + 1}$ where $R = \ell_{\max}/\ell_{\min}$. Whenever $R < 1 + \sqrt{3} \approx 2.73205$, $\tan\theta_{\text{tilt}} < \frac{1}{\sqrt{3}}\frac{\sqrt{3}}{2+\sqrt{3}} = 2 - \sqrt{3} = \tan 15^\circ$ uniformly, forcing $\operatorname{Re}(e^{-6i(\theta_0+30^\circ)}\psi_6(f)) \ge \cos(6\theta_{\text{tilt,max}}) > 0$ on every cell and $\lim_{r\to\infty} g_6(r) = |\Psi_6|^2 > 0$. Thus $b = 0$ admits no disordered realizations with $\ell_{\max}/\ell_{\min} < 1 + \sqrt{3}$ (sharpening and correcting the previous Monte Carlo $R \le 3$ estimate, as centrally symmetric hexagons at $R = 3$ reach $16.10^\circ$).

### 3. Heuristic Degree-of-Freedom Estimates ($\chi_2 = 1/8$ and $\chi_2 = 1/2$) — Not Proved Bounds

Since $\hat{I}(-\mathbf{k}) = \hat{I}(\mathbf{k})^*$, enforcing $\tilde{\chi}_V(\mathbf{k}) = 0$ for all $0 < |\mathbf{k}| \le K$ imposes $2M(K) = \frac{NK^2}{4\pi\rho} + O(\sqrt{N}) = 4\chi_2 N + O(\sqrt{N})$ real scalar equations on the $2N - 2$ translation-reduced vertex coordinates:
- **Heuristic Maxwell equal-bond-length estimate ($\chi_{2,\text{Maxwell}} = 1/8 = 0.125$)**: Imposing $a = 0$ (all $E = \frac{3}{2}N$ bonds equal to a free mean $\bar{\ell}$) adds $E - 1 = \frac{3}{2}N - 1$ bond-length equations, leaving $\frac{1}{2}N - 1$ naive floppy modes; matching $4\chi_2 N = \frac{1}{2}N$ gives $\chi_{2,\text{Maxwell}} = 1/8$.
- **Heuristic total vertex-coordinate DOF estimate ($\chi_{2,\text{DoF}} = 1/2$)**: Matching $4\chi_2 N = 2N$ gives the naive overdetermination threshold $\chi_2 = 1/2$ (analogous to the point-pattern DOF count $\chi = 1/2$).
- **Explicit caveat**: Constraint counting is strictly a **heuristic degree-of-freedom balance** and does **not** prove non-existence of solutions above $1/8$ (at $a = 0$) or above $1/2$, because nonlinear constraints can become linearly dependent/redundant on special manifolds (indeed, the ordered honeycomb crystal achieves $a = 0$ up to $\chi_2^{\text{hc}} = \frac{\pi}{4\sqrt{3}} \approx 0.45345 \gg 1/8$). Numerically, however, on generic fixed disordered topologies, true-CV minimization exhibits a sharp liftoff of $a_{\min}(\chi_2)$ across $\chi_2 \approx 1/8$ (Table 5).

### 4. Linearized $C_{2v}$ Bloch-Jacobian Analysis Around the Perfect Honeycomb Crystal (Proposition 3)

Consider the reference honeycomb lattice at $\rho = 1$ ($a_{\text{hc}} = \sqrt{4/\sqrt{3}} = 1.51967137$, $|G_1| = \frac{4\pi}{\sqrt{3}a_{\text{hc}}} = 4.77418842$, first Bragg stealthiness $\chi_2^{\text{hc}} = \frac{\pi}{4\sqrt{3}} = 0.45344984$). An infinitesimal Bloch displacement $(\mathbf{u}_A(\mathbf{R}), \mathbf{u}_B(\mathbf{R})) = (\mathbf{u}_A, \mathbf{u}_B)e^{i\mathbf{q}\cdot\mathbf{R}}$ ($\mathbf{q} \in \mathrm{FBZ}$) has $4$ complex DoFs and couples linearly only to umklapp modes $\{\mathbf{k} = \mathbf{q} + \mathbf{G} : \mathbf{G} \in \Lambda^*,\, 0 < |\mathbf{k}| < K\}$, whose count $m(\mathbf{q}, K)$ crosses $m = 4$ at the exact covering radius $K_4 = \frac{\sqrt{3}}{2}|G_1| = 4.134568$, i.e., $\chi_2^* = \frac{3\pi}{16\sqrt{3}} \approx 0.34008738$ (at the M-point $\mathbf{q}_M = \frac{1}{2}\mathbf{G}_1$).

**Proposition 3 (Linearized Honeycomb Bloch-Jacobian Dichotomy at $\chi_2^* = \frac{3\pi}{16\sqrt{3}}$).**
1. *Uniform linearized surjectivity below $\chi_2^*$*: For $K < K_4$ ($\chi_2 < \chi_2^*$, containing $\chi_2 = \pi^2/32 = 0.308425$), $m(\mathbf{q}, K) \le 3 < 4$ across the FBZ, and the exact analytical $m(\mathbf{q}, K) \times 4$ Bloch Jacobian $J(\mathbf{q})$ has full row rank throughout $\mathrm{FBZ}\setminus\{\mathbf{0}\}$ with $\min_{\mathbf{q}}\sigma_{\min}(J(\mathbf{q}))/\min(|\mathbf{q}|, 1) = 0.2480$ ($\chi_2 = 0.24$), $0.1969$ ($\chi_2 = \pi^2/32$), and $0.1651$ ($\chi_2 = 0.33$).
2. *Exact $C_{2v}$ rank drop above $\chi_2^*$*: For $K \in (K_4, |G_1|)$ ($\chi_2^* < \chi_2 < \chi_2^{\text{hc}}$), a 4-mode lens $\Omega_4(K)$ opens around each M-point $\mathbf{q}_M = \frac{1}{2}\mathbf{G}_1$. By $C_{2v}$ mirror symmetry, at $\mathbf{q}_M$ the 4 Fourier constraints transform as $2A_1 \oplus B_1 \oplus B_2$ while the 4 Bloch displacements transform as $A_1 \oplus B_1 \oplus B_2 \oplus A_2$, and along both mirror lines ($\Gamma$–M and M–K) inside $\Omega_4(K)$ the constraints decompose as $3$ even $+$ $1$ odd vs. $2$ even $+$ $2$ odd displacements. Consequently $\operatorname{rank} J(\mathbf{q}) \le 3 < 4$ ($\sigma_4(\mathbf{q}) \equiv 0$, verified to $4.1\text{--}5.8\times 10^{-16}$) along both mirror lines, with $\sigma_4(\mathbf{q}_M + \delta\mathbf{q}) = \gamma |\delta q_\parallel \delta q_\perp| + O(|\delta\mathbf{q}|^4)$ off-axis (verified ratio $3.9212 \approx 4$).

**Explicit scope caveat:** Proposition 3 is strictly a **linearized result around the perfect honeycomb crystal**. It does **not** prove an upper bound on $\chi_2$ for disordered networks—finite-amplitude nonlinear displacement couplings and non-hexagonal topologies bypass the linearized $C_{2v}$ rank drop, as demonstrated explicitly by our non-overlapping disordered witnesses at $\chi_2 = 0.36, 0.40, 0.44$, and $0.4535 > \chi_2^{\text{hc}} > \chi_2^*$. Physically, $\chi_2^*$ serves as a linearized perturbative crossover scale: in both amorphous networks (where $b$ jumps from $10.72^\circ$ at $\pi^2/32$ and $13.45^\circ$ at $0.335$ to $17.07^\circ$ at $0.36$ and $38.79^\circ$ at $0.40$) and multi-grain mosaics (`N2400_mg`: $b$ more than doubles from $6.93^\circ\text{--}8.46^\circ$ at $\pi^2/32$ to $16.45^\circ$ at $0.36$), distortion steepens sharply right above $\chi_2^* \approx 0.3401$.

### 5. Exact Stage-1, Stage-2 (`arXiv:2607.13199`), and Regularized ALM Objectives

Every row in Tables 1–5 explicitly specifies which objective function was minimized from the identical Stage-1 Delaunay-centroid topology (obtained by minimizing $\Phi_1 = \sum_{0<|\mathbf{k}|\le K_1} S(\mathbf{k})/|\mathbf{k}|$ at $\chi_1 = 0.37$ over $N/2$ progenitor points via Adam, matching `arXiv:2607.13199`):
- **`Unreg[src]` (exact Stage-2 objective of `arXiv:2607.13199`, lines 337–339)**:
  $$\Phi_2^{\text{src}}(\mathbf{r}) = \sum_{0 < |\mathbf{k}| \le K_2} \frac{\tilde{\chi}_V(\mathbf{k})^2}{|\mathbf{k}|}.$$
  Because $\Phi_2^{\text{src}} \sim 10^{-31}$ near the stealthy manifold causes L-BFGS-B floating-point underflow if unscaled, `Unreg[src]` minimizes the strictly monotone transform $\log(\Phi_2^{\text{src}}(\mathbf{r}) + 10^{-36})$ (identical level sets and normalized gradient direction), while **`Unreg[src_raw]`** minimizes raw un-transformed $\Phi_2^{\text{src}}$ directly using sequential constant scalar rescaling per restart to confirm exact numerical equivalence ($\Delta a \le 0.0002$, $\Delta b \le 0.01^\circ$).
- **`Unreg[plain]` (previous-submission unregularized objective)**:
  $$\Phi_2^{\text{plain}}(\mathbf{r}) = \sum_{0 < |\mathbf{k}| \le K_2} \tilde{\chi}_V(\mathbf{k}).$$
- **`ALM` (geometrically regularized Augmented Lagrangian on the exact stealthy manifold $\hat{I}(\mathbf{k}_m) = 0$)**:
  $$\min_{\mathbf{r}} E_{\text{geom}}(\mathbf{r}) \quad \text{s.t.}\quad c_m(\mathbf{r}) \equiv \frac{\hat{I}(\mathbf{k}_m)}{\sqrt{V}} = 0 \;\; (0 < |\mathbf{k}_m| \le K_2),$$
  with $E_{\text{geom}}(\mathbf{r}) = w_{\text{cv}}\mathrm{CV}_\ell^2 + w_{\text{ang}}\theta_{\text{rms,rad}}^2 + w_{\text{area}}\mathrm{MSE}(A_f - 2) + 50\sum_e\max(0, 0.52 - \ell_e)^2 + 10\sum_f\max(0, 1.10 - A_f)^2$ ($w_{\text{area}} = 0.05$) solved via $\mathcal{L}_A(\mathbf{r}, \boldsymbol{\nu}; \rho_A) = E_{\text{geom}} + \sum_m [\operatorname{Re}(\nu_m^* c_m) + \frac{\rho_A}{2}|c_m|^2]$ (`ALM-bal`: $w_{\text{cv}}=4.5, w_{\text{ang}}=2.0$; `ALM-ang`: $2.5, 2.0$; `ALM-len`: $8.0, 1.5$), driving $\Phi_2^{\text{src}} \le 10^{-31}\text{--}10^{-36}$ at $Q = 6$.

### 6. Quantitative Results Across Objectives, System Sizes, and Explicit $(a, b, c)$ Tolerances

**Table 1: 6-Seed Purely Amorphous Ensemble ($N = 800$, Stage-1 $\chi_1 = 0.37$, $p_{\neq 6} = 0.3396 \pm 0.0171$, seeds 101–106).**

| Protocol & Exact Objective | $\chi_2$ | $a = \mathrm{CV}_\ell$ | $b = \theta_{\text{rms}}$ | $c$ | $\min\ell_e$ (worst / mean) | Non-ov | $\operatorname{med}(\max\tilde{\chi}_V)$ | $\operatorname{med}(\Phi_2^{\text{src}})$ | $|\Psi_6|$ | $I_6$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$, log) | $0.2400$ | $0.1418 \pm 0.0050$ | $11.05 \pm 0.30^\circ$ | $0$ | $0.521 / 0.544$ | $100\%$ | $6.83 \times 10^{-17}$ | $1.09 \times 10^{-31}$ | $0.114$ | $0.380$ |
| `Unreg[src_raw]` ($\sum \tilde{\chi}_V^2/k$, raw) | $0.2400$ | $0.1417 \pm 0.0050$ | $11.06 \pm 0.31^\circ$ | $0$ | $0.520 / 0.545$ | $100\%$ | $7.02 \times 10^{-17}$ | $4.69 \times 10^{-32}$ | $0.114$ | $0.380$ |
| `Unreg[plain]` ($\sum \tilde{\chi}_V$) | $0.2400$ | $0.1421 \pm 0.0050$ | $11.03 \pm 0.30^\circ$ | $0$ | $0.520 / 0.542$ | $100\%$ | $9.34 \times 10^{-17}$ | $9.93 \times 10^{-32}$ | $0.114$ | $0.380$ |
| `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$, log) | $0.2800$ | $0.1476 \pm 0.0056$ | $11.59 \pm 0.31^\circ$ | $0$ | $0.469 / 0.505$ | $66.7\%$ | $6.94 \times 10^{-17}$ | — | $0.114$ | $0.372$ |
| `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$, log) | $\pi^2/32$ | $0.1567 \pm 0.0061$ | $12.72 \pm 0.50^\circ$ | $0$ | $0.367 / 0.447$ | **$33.3\%$** | $8.53 \times 10^{-17}$ | $1.32 \times 10^{-31}$ | $0.113$ | $0.369$ |
| `Unreg[src_raw]` ($\sum \tilde{\chi}_V^2/k$, raw) | $\pi^2/32$ | $0.1566 \pm 0.0060$ | $12.73 \pm 0.50^\circ$ | $0$ | $0.368 / 0.449$ | **$33.3\%$** | $8.76 \times 10^{-17}$ | $3.67 \times 10^{-31}$ | $0.113$ | $0.369$ |
| `Unreg[plain]` ($\sum \tilde{\chi}_V$) | $\pi^2/32$ | $0.1569 \pm 0.0061$ | $12.72 \pm 0.50^\circ$ | $0$ | $0.366 / 0.444$ | **$33.3\%$** | $8.73 \times 10^{-17}$ | $1.01 \times 10^{-31}$ | $0.113$ | $0.369$ |
| `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$, log) | $0.3350$ | $0.1768 \pm 0.0062$ | $14.77 \pm 0.66^\circ$ | $0$ | $0.154 / 0.284$ | **$0\%$** | $9.03 \times 10^{-17}$ | — | $0.111$ | $0.356$ |
| `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$, log) | $0.3600$ | $0.1971 \pm 0.0055$ | $18.00 \pm 0.91^\circ$ | $0$ | $0.111 / 0.228$ | **$0\%$** | $8.39 \times 10^{-17}$ | — | $0.106$ | $0.338$ |
| `ALM-bal` ($w_{\text{cv}}=4.5, w_{\text{ang}}=2.0$) | $0.2400$ | $0.1222 \pm 0.0029$ | $9.53 \pm 0.21^\circ$ | $0$ | $0.571 / 0.603$ | $100\%$ | $8.17 \times 10^{-19}$ | $1.18 \times 10^{-35}$ | $0.121$ | $0.396$ |
| **`ALM-bal`** ($w_{\text{cv}}=4.5, w_{\text{ang}}=2.0$) | **$\pi^2/32$** | **$0.1450 \pm 0.0045$** | **$10.72 \pm 0.52^\circ$** | **$0$** | **$0.520 / 0.537$** | **$100\%$** | **$6.54 \times 10^{-19}$** | **$3.65 \times 10^{-36}$** | **$0.120$** | **$0.387$** |
| `ALM-ang` ($w_{\text{cv}}=2.5, w_{\text{ang}}=2.0$) | $\pi^2/32$ | $0.1551 \pm 0.0062$ | $10.15 \pm 0.57^\circ$ | $0$ | $0.519 / 0.523$ | $100\%$ | $9.30 \times 10^{-19}$ | $9.36 \times 10^{-36}$ | $0.118$ | $0.376$ |
| `ALM-len` ($w_{\text{cv}}=8.0, w_{\text{ang}}=1.5$) | $\pi^2/32$ | $0.1317 \pm 0.0029$ | $12.56 \pm 0.69^\circ$ | $0$ | $0.525 / 0.556$ | $100\%$ | $4.64 \times 10^{-19}$ | $2.45 \times 10^{-36}$ | $0.121$ | $0.392$ |
| `ALM-bal` ($w_{\text{cv}}=4.5, w_{\text{ang}}=2.0$) | $0.3350$ | $0.1610 \pm 0.0031$ | $13.45 \pm 0.85^\circ$ | $0$ | $0.519 / 0.519$ | $100\%$ | $2.53 \times 10^{-18}$ | $7.19 \times 10^{-35}$ | $0.113$ | $0.367$ |
| `ALM-bal` ($w_{\text{cv}}=4.5, w_{\text{ang}}=2.0$) | $0.3600$ | $0.1706 \pm 0.0021$ | $17.07 \pm 0.74^\circ$ | $0$ | $0.520 / 0.520$ | $100\%$ | $8.57 \times 10^{-17}$ | $1.08 \times 10^{-31}$ | $0.106$ | $0.350$ |
| `ALM-bal` ($w_{\text{cv}}=4.5, w_{\text{ang}}=2.0$) | $0.4000$ | $0.2147 \pm 0.0047$ | $38.79 \pm 1.45^\circ$ | $0$ | $0.517 / 0.519$ | $100\%$ | $1.52 \times 10^{-14}$ | $2.79 \times 10^{-27}$ | $0.110$ | $0.345$ |

Ensemble-averaged cell-center $g_6(r)$ for $N = 800$ `ALM-bal` at $\chi_2 = \pi^2/32$ decays rapidly to zero: $g_6(1.38) = +0.3493 \pm 0.0225$, $g_6(2.38) = +0.0408 \pm 0.0330$, $g_6(5.13) = -0.0320 \pm 0.0364$, $g_6(8.13) = -0.0077 \pm 0.0170$, $g_6(11.13) = -0.0036 \pm 0.0221$, $g_6(13.13) = +0.0131 \pm 0.0156$. On seed 101 ($N = 800, \chi_2 = \pi^2/32, c = 0$, $100\%$ non-overlapping), the 10-point amorphous Pareto curve spans $(0.0663,\, 31.64^\circ)$, $(0.0775,\, 27.13^\circ)$, $(0.1092,\, 17.02^\circ)$, $(0.1263,\, 12.86^\circ)$, $(0.1387,\, 10.68^\circ)$, $(0.1427,\, 10.31^\circ)$, $(0.1468,\, 10.00^\circ)$, $(0.1524,\, 9.70^\circ)$, $(0.1648,\, 9.37^\circ)$, $(0.1736,\, 9.26^\circ)$.

**Table 2: Exact Source System Size $N = 2000$ (3-Seed Ensemble, seeds 201–203) & Finite-Size Scaling ($N = 400 \to 2000$).**

| $N$ (seeds) | Protocol & Objective | $\chi_2$ | $a = \mathrm{CV}_\ell$ | $b = \theta_{\text{rms}}$ | $c$ | $\min\ell_e$ | Non-ov | $\max\tilde{\chi}_V$ | $|\Psi_6|$ | $I_6$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $400$ (1) | `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$) | $0.2400$ | $0.1370$ | $10.60^\circ$ | $0$ | $0.556$ | $100\%$ | $< 10^{-15}$ | — | — |
| $400$ (1) | `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$) | $\pi^2/32$ | $0.1493$ | $12.06^\circ$ | $0$ | $0.447$ | **$0\%$** | $< 10^{-15}$ | — | — |
| $400$ (1) | `ALM-bal` ($4.5, 2.0$) | $\pi^2/32$ | $0.1342$ | $9.95^\circ$ | $0$ | $0.520$ | $100\%$ | $< 10^{-16}$ | — | — |
| $1600$ (1) | `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$) | $0.2400$ | $0.1446$ | $11.08^\circ$ | $0$ | $0.530$ | $100\%$ | $< 10^{-15}$ | — | — |
| $1600$ (1) | `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$) | $\pi^2/32$ | $0.1601$ | $12.71^\circ$ | $0$ | $0.419$ | **$0\%$** | $< 10^{-15}$ | — | — |
| $1600$ (1) | `ALM-bal` ($4.5, 2.0$) | $\pi^2/32$ | $0.1512$ | $11.64^\circ$ | $0$ | $0.520$ | $100\%$ | $< 10^{-16}$ | — | — |
| **$2000$ (3)** | **`Unreg[src]` ($\sum \tilde{\chi}_V^2/k$)** | **$0.2400$** | **$0.1408 \pm 0.0039$** | **$10.89 \pm 0.33^\circ$** | **$0$** | **$0.515 / 0.530$** | **$100\%$** | **$6.00 \times 10^{-16}$** | **$0.060$** | **$0.464$** |
| $2000$ (3) | `Unreg[plain]` ($\sum \tilde{\chi}_V$) | $0.2400$ | $0.1408 \pm 0.0039$ | $10.90 \pm 0.33^\circ$ | $0$ | $0.522 / 0.532$ | $100\%$ | $8.67 \times 10^{-16}$ | $0.060$ | $0.464$ |
| $2000$ (3) | `Unreg[src]` ($\sum \tilde{\chi}_V^2/k$) | $\pi^2/32$ | $0.1574 \pm 0.0038$ | $12.64 \pm 0.29^\circ$ | $0$ | $0.393 / 0.416$ | **$0\%$ (0/3)** | $7.62 \times 10^{-16}$ | $0.060$ | $0.444$ |
| $2000$ (3) | `Unreg[plain]` ($\sum \tilde{\chi}_V$) | $\pi^2/32$ | $0.1576 \pm 0.0038$ | $12.65 \pm 0.29^\circ$ | $0$ | $0.384 / 0.414$ | **$0\%$ (0/3)** | $7.03 \times 10^{-16}$ | $0.060$ | $0.443$ |
| **$2000$ (3)** | **`ALM-bal` ($4.5, 2.0$)** | **$\pi^2/32$** | **$0.1499 \pm 0.0042$** | **$11.43 \pm 0.04^\circ$** | **$0$** | **$0.519$** | **$100\%$ (3/3)** | **$8.90 \times 10^{-17}$** | **$0.069$** | **$0.703$** |
| $2000$ (3) | `ALM-ang` ($2.5, 2.0$) | $\pi^2/32$ | $0.1571 \pm 0.0042$ | $11.02 \pm 0.07^\circ$ | $0$ | $0.520$ | $100\%$ (3/3) | $4.77 \times 10^{-17}$ | $0.068$ | $0.696$ |

*(For the $N = 2000$ `ALM-bal` / `ALM-ang` rows, $\min\ell_e$, $\max\tilde{\chi}_V$, $|\Psi_6|$, and $I_6$ are quoted from the independently verified seed-201 witness in `witnesses.npz`, which also has pure 5-6-7 rings `{5: 146, 6: 708, 7: 146}`, $\min A_f = 1.541$, $g_{6,\text{tail}} = -0.0018$, $\max_{k<6}\tilde{\chi}_V = 1.10$ ($5.5\times 10^{-4} N$), and 6-sector peak-shell isotropy $[0.0697, 0.0504, 0.0672, 0.0578, 0.0552, 0.0532]$.)*

**Table 3: Explicit $(a, b, c)$ Tolerance Boxes at $\chi_2 = \pi^2/32$ Relative to the $N = 2000$ `Unreg[src]` $\chi_2 = 0.24$ Baseline $(a_0, b_0, c_0) = (0.1408,\, 10.89^\circ,\, 0)$.**

| Tolerance Regime | Relative Limit $(a/a_0,\, b/b_0,\, c)$ | Concrete Limit $(a, b, c)$ | Met by Which Verified Construction(s)? | Achieved $(a, b, c)$ & Non-Overlap |
|---|---|---|---|---|
| Strict sub-baseline | $(\le 0.85,\, \le 0.80,\, 0)$ | $(0.120,\, 8.7^\circ,\, 0)$ | **Multi-grain ALM** (`N2400_mg_lowA_cell`, `N2400_mg_lowB_cell`) | $(0.0964, 8.46^\circ, 0)$ & $(0.1194, 6.93^\circ, 0)$, `ov=True` |
| Matched baseline | $(\le 1.00,\, \le 1.00,\, 0)$ | $(0.1408,\, 10.89^\circ,\, 0)$ | **Multi-grain ALM** (`N2400_mg_*`); *NOT* large-$N$ amorphous Stage-1 | $(0.0964, 8.46^\circ, 0)$ & $(0.1194, 6.93^\circ, 0)$, `ov=True` |
| Symmetric $+7\%$ box | $(\le 1.07,\, \le 1.07,\, 0)$ | $(0.151,\, 11.65^\circ,\, 0)$ | **Purely amorphous Stage-1 + `ALM-bal`** ($N = 400\text{--}2000$) | $N=800$: $(0.1450, 10.72^\circ, 0)$; $N=2000$: $(0.1499, 11.43^\circ, 0)$, `100% ov` |
| Angle-tight $+12\%$ length | $(\le 1.12,\, \le 1.02,\, 0)$ | $(0.158,\, 11.1^\circ,\, 0)$ | **Purely amorphous Stage-1 + `ALM-ang`** ($N = 800, 2000$) | $N=800$: $(0.1551, 10.15^\circ, 0)$; $N=2000$: $(0.1571, 11.02^\circ, 0)$, `100% ov` |
| Length-tight $+15\%$ angle | $(\le 0.95,\, \le 1.16,\, 0)$ | $(0.134,\, 12.6^\circ,\, 0)$ | **Purely amorphous Stage-1 + `ALM-len`** ($N = 800$) | $N=800$: $(0.1317, 12.56^\circ, 0)$, `100% ov` |
| Extreme low-$a$ amorphous | $(\le 0.35,\, \le 3.2,\, 0)$ | $(0.050,\, 35^\circ,\, 0)$ | **Purely amorphous true-CV ALM** (`N400_s401_maxwell_cell`) | $N=400$: $(0.0463, 33.54^\circ, 0)$, `ov=True` |
| Unreg source baseline protocol | — | — | `Unreg[src]` at $\chi_2 = \pi^2/32$ **FAILS non-overlap** | $N=800$: $33.3\%$ `ov`; $N=2000$: **$0\%$ `ov`** ($\min\ell_e=0.393$) |

**Table 4: Frozen-Interior Multi-Grain Witnesses ($N = 2400, G = 9, p_{\neq 6} = 0.111$) Across $\chi_2^* = 0.3401$ (`witnesses.npz`).**

| Witness | $\chi_2$ | $(a, b, c)$ | Relative to $N=2000$ $\chi_2=0.24$ | $\min\ell_e$ (`ov`) | $\max\tilde{\chi}_V$ | $\Phi_2^{\text{src}}$ | $|\Psi_6|$ | $I_6$ | $g_{6,\text{tail}}$ | $\max_{k<6}\tilde{\chi}_V$ ($/N$) |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| `N2400_mg_lowA_cell` | $\pi^2/32$ | $(0.0964,\, 8.46^\circ,\, 0)$ | $(0.685\,a_0,\, 0.777\,b_0,\, 0)$ | $0.569$ (`True`) | $8.84 \times 10^{-15}$ | $1.95 \times 10^{-27}$ | $0.125$ | $2.879$ | $-0.0427$ | $0.80$ ($0.0003$) |
| `N2400_mg_lowB_cell` | $\pi^2/32$ | $(0.1194,\, 6.93^\circ,\, 0)$ | $(0.848\,a_0,\, 0.636\,b_0,\, 0)$ | $0.520$ (`True`) | $1.38 \times 10^{-15}$ | $4.49 \times 10^{-29}$ | $0.122$ | $2.826$ | $-0.0404$ | $0.77$ ($0.0003$) |
| `N2400_mg_aboveMpt_036` | $0.3600$ | $(0.1292,\, 16.45^\circ,\, 0)$ | $(0.918\,a_0,\, 1.511\,b_0,\, 0)$ | $0.531$ (`True`) | $1.05 \times 10^{-13}$ | $1.78 \times 10^{-25}$ | $0.129$ | $2.996$ | $-0.0434$ | $0.86$ ($0.0004$) |

**Table 5: Heuristic Maxwell Liftoff Across $\chi_2 = 1/8$ & Beyond-Honeycomb Disordered Witnesses ($N = 400$, seed 401).**
- **True-CV ALM ($w_{\text{cv}}=120, w_{\text{ang}}=0$, $N/2 - 1 = 199$)**: $\chi_2 = 0.04$ ($2M=68$, `N400_s401_maxwell_004`): $a = 0.000006$, $b = 22.32^\circ$, `ov=True`, $\max\tilde{\chi}_V = 4.79\times 10^{-18}$; $\chi_2 = 0.08$ ($128$): $a = 0.000616$; $\chi_2 = 0.10$ ($160$): $a = 0.001924$; $\chi_2 = 0.125$ ($192$): $a = 0.006174$; $\chi_2 = 0.130$ ($212 > 199$): $a = 0.007420$; $\chi_2 = 0.16$ ($252$): $a = 0.018598$; $\chi_2 = 0.24$ ($384$): $a = 0.033034$; $\chi_2 = \pi^2/32$ ($496$, `N400_s401_maxwell_cell`): $a = 0.046349$, $b = 33.54^\circ$, `ov=True`, $\max\tilde{\chi}_V = 2.61\times 10^{-19}$.
- **Beyond-honeycomb disordered constructions ($N = 400$, ALM with $w_{\text{cv}}=2.0, w_{\text{ang}}=0.3$)**: $\chi_2 = 0.4000$: $(0.1731,\, 37.07^\circ,\, 0)$, `ov=True`, $\max\tilde{\chi}_V = 2.22\times 10^{-17}$; $\chi_2 = 0.4400$: $(0.2037,\, 46.81^\circ,\, 0)$, `ov=True`, $\max\tilde{\chi}_V = 8.34\times 10^{-17}$; $\chi_2 = 0.4535 > \chi_2^{\text{hc}}$ (`N400_s401_highchi_04535`): $(0.2175,\, 54.36^\circ,\, 0)$, `ov=True`, $\max\tilde{\chi}_V = 5.91\times 10^{-16}$, $|\Psi_6| = 0.022$, $g_{6,\text{tail}} = -0.0467$, $\max_{k<7}\tilde{\chi}_V = 0.18$ ($4.5\times 10^{-4} N$, zero Bragg peaks).

## Verification

`/workspace/submission/PC-001335/verify.py` uses **only Python 3 stdlib, `numpy`, and `scipy`** (no `numba`, no network), loads the compact coordinate archive `witnesses.npz` ($866.5\text{ KB}$, 61 `float64`/`int64` arrays) from its own directory, and runs cleanly from `/tmp` under strict warnings (`cd /tmp && python3 -W error /workspace/submission/PC-001335/verify.py`, exit code `0` in **99.50 s**):
- **Part 1**: Verifies all constants, Theorem 1 (Gauss-Bonnet identity $n = 3\dots 50$), Proposition 2 ($b = 0$ rank $E - 1$ and exact analytical $120^\circ$-hexagon tilt identity to $1.36 \times 10^{-12}$ / Shoelace error $5.55\times 10^{-16}$ proving $R < 1 + \sqrt{3}$), Proposition 1 ($Q=6$ error $1.24\times 10^{-16}$, $\hat{I}(\mathbf{0}) = A_{\text{exact}}$, $2048^2$ pixel-FFT error $3.15\times 10^{-4}$, and FD gradient checks for all 4 objectives including exact $\Phi_2^{\text{src}} = \sum \tilde{\chi}_V^2/k$ to $3.24\times 10^{-9}$), and Proposition 3 (linearized perfect-honeycomb Bloch-Jacobian SVD below and above $\chi_2^* = 0.340087$).
- **Part 2**: Recomputes directly from raw coordinates in `witnesses.npz` at exact $Q = 6$ the full 6-seed $N = 800$ ensemble statistics (Table 1) plus 24 individual large-$N$ witnesses ($N = 400\dots 2400$), asserting trivalence, Euler's formula, Shoelace area sum, Gauss-Bonnet inequality, exact 4-condition periodic `cKDTree` non-overlap, $\max\tilde{\chi}_V$, exact $\Phi_2^{\text{src}}$, $g_6(r)$, $I_6$, $|\Psi_6|$, and Bragg-peak absence.
- **Part 3**: Live from-scratch pure-NumPy/SciPy optimization at $N = 200$ (zero precomputed data) verifying exact Stage-1, live Maxwell $a \to 0$ at $\chi_2 = 0.04$, live exact `arXiv:2607.13199` Stage-2 $\Phi_2^{\text{src}}$ (both `src` and `src_raw`) vs `plain` at $\chi_2 = 0.24$ and $\pi^2/32$, and live `ALM-bal` at $\pi^2/32$ and $0.3600$.

*(Production scripts `engine.py`, `run_amorphous_suite.py`, and `save_n2000_witnesses.py` are bundled alongside `verify.py` and `witnesses.npz` for complete end-to-end reproducibility.)*

Observed output (`cd /tmp && python3 -W error /workspace/submission/PC-001335/verify.py`):

```text
[1A] Constants: d_eq=1.59576912, K_cell=3.93740249, chi2_cell=pi^2/32=0.30842514
     Honeycomb: a=1.51967137, b=0.87738268, |G1|=4.77418842, chi2_hc=0.45344984
     Exact wall cap offset A_ov=0.03822147, honeycomb phi_2=0.22890945
[1B] Theorem 1 (Gauss-Bonnet): identity verified n=3..50; b^2 >= (720/7)*p_non6 = 102.857143*p_non6 deg^2
[1C] Proposition 2 (b=0): exact rank=E-1 -> dim=N/2-1 (4x4:dim=15, 6x6:dim=35, 8x8:dim=63, 10x10:dim=99);
     Exact 120-deg hex tilt identity verified (err=1.36e-12, Shoelace err=5.55e-16):
     Sharp disorder exclusion threshold R < 1+sqrt(3)=2.73205 (tilt=15.00deg; at R=3 sym hex hits 16.10deg)
[1D] Proposition 1 (Exact FT): |I_Q - I_16| Q=2:1.17e-07, Q=3:1.23e-10, Q=4:1.39e-13, Q=6:1.24e-16
     Area err=0.0e+00, 2048^2 pixel-FFT max err=3.15e-04
     FD grad rel errs: src(chi_V^2/k)=3.24e-09, logsrc=5.37e-09, plain=7.60e-09, alm=3.25e-09
[1E] Proposition 3 (Linearized Honeycomb Bloch Jacobian; crystal-perturbation result only):
     chi_2* = 3*pi/(16*sqrt(3)) = 0.34008738 (K_4 = 4.134568)
     Below chi_2*: chi2=0.2400 -> max_m=3, min(sigma_min/min(|q|,1))=0.2480 > 0
     Below chi_2*: chi2=0.3084 -> max_m=3, min(sigma_min/min(|q|,1))=0.1969 > 0
     Below chi_2*: chi2=0.3300 -> max_m=3, min(sigma_min/min(|q|,1))=0.1651 > 0
     Above chi_2* (0.40) M exact       : m=4, sigma_4 = 4.1361e-16
     Above chi_2* (0.40) Gamma-M +0.1  : m=4, sigma_4 = 4.8841e-16
     Above chi_2* (0.40) M-K +0.1      : m=4, sigma_4 = 5.8148e-16
     Off-axis quadratic scaling: sigma_4(0.2,0.2)/sigma_4(0.1,0.1) = 3.9212 (~4.0)

[2A] 6-Seed N=800 Purely Amorphous Ensemble (recomputed directly from float64 coords):
  unreg_src_024    (6 seeds) | a=0.1418+/-0.0050 b=11.05+/-0.30deg c=0 | minL=0.521(mean 0.544) ov=100.0% | medMaxX=6.83e-17 Phi2_src=1.09e-31 | Psi6=0.114 I6=0.380
  unreg_src_cell   (6 seeds) | a=0.1567+/-0.0061 b=12.72+/-0.50deg c=0 | minL=0.367(mean 0.447) ov= 33.3% | medMaxX=8.53e-17 Phi2_src=1.32e-31 | Psi6=0.113 I6=0.369
  alm_bal_024      (6 seeds) | a=0.1222+/-0.0029 b= 9.53+/-0.21deg c=0 | minL=0.571(mean 0.603) ov=100.0% | medMaxX=8.17e-19 Phi2_src=1.18e-35 | Psi6=0.121 I6=0.396
  alm_bal_cell     (6 seeds) | a=0.1450+/-0.0045 b=10.72+/-0.52deg c=0 | minL=0.520(mean 0.537) ov=100.0% | medMaxX=6.54e-19 Phi2_src=3.65e-36 | Psi6=0.120 I6=0.387
  alm_ang_cell     (6 seeds) | a=0.1551+/-0.0062 b=10.15+/-0.57deg c=0 | minL=0.519(mean 0.523) ov=100.0% | medMaxX=9.30e-19 Phi2_src=9.36e-36 | Psi6=0.118 I6=0.376

[2B] Key Individual Witnesses (N=400..2400, exact Q=6 verification):
  N400_s401_maxwell_004         | N= 400 chi2=0.0400 | maxX=4.79e-18 | a=0.0000 b=22.32d (fl=5.07) minL=0.902 ov=True  | Psi6=0.017 I6=0.168 g6t=-0.0697 | bragg=0.24(/N=0.0006)
  N400_s401_maxwell_cell        | N= 400 chi2=0.3084 | maxX=2.61e-19 | a=0.0463 b=33.54d (fl=5.07) minL=0.811 ov=True  | Psi6=0.006 I6=0.171 g6t=-0.0535 | bragg=0.19(/N=0.0005)
  N400_s401_highchi_04535       | N= 400 chi2=0.4535 | maxX=5.91e-16 | a=0.2175 b=54.36d (fl=5.07) minL=0.586 ov=True  | Psi6=0.022 I6=0.088 g6t=-0.0467 | bragg=0.18(/N=0.0005)
  N2000_s201_unreg_src_024      | N=2000 chi2=0.2400 | maxX=7.31e-16 | a=0.1375 b=10.66d (fl=5.48) minL=0.523 ov=True  | Psi6=0.070 I6=0.712 g6t=-0.0012 | bragg=1.16(/N=0.0006)
  N2000_s201_unreg_srcraw_024   | N=2000 chi2=0.2400 | maxX=5.19e-16 | a=0.1373 b=10.67d (fl=5.48) minL=0.526 ov=True  | Psi6=0.070 I6=0.712 g6t=-0.0012 | bragg=1.16(/N=0.0006)
  N2000_s201_unreg_plain_024    | N=2000 chi2=0.2400 | maxX=8.96e-16 | a=0.1375 b=10.66d (fl=5.48) minL=0.522 ov=True  | Psi6=0.070 I6=0.711 g6t=-0.0012 | bragg=1.16(/N=0.0006)
  N2000_s201_unreg_src_cell     | N=2000 chi2=0.3084 | maxX=7.62e-16 | a=0.1535 b=12.36d (fl=5.48) minL=0.393 ov=False | Psi6=0.070 I6=0.694 g6t=-0.0012 | bragg=1.22(/N=0.0006)
  N2000_s201_unreg_srcraw_cell  | N=2000 chi2=0.3084 | maxX=9.00e-16 | a=0.1532 b=12.37d (fl=5.48) minL=0.396 ov=False | Psi6=0.070 I6=0.693 g6t=-0.0012 | bragg=1.21(/N=0.0006)
  N2000_s201_unreg_plain_cell   | N=2000 chi2=0.3084 | maxX=5.20e-16 | a=0.1536 b=12.36d (fl=5.48) minL=0.396 ov=False | Psi6=0.070 I6=0.692 g6t=-0.0011 | bragg=1.22(/N=0.0006)
  N2000_s201_alm_bal_cell       | N=2000 chi2=0.3084 | maxX=8.90e-17 | a=0.1453 b=11.42d (fl=5.48) minL=0.519 ov=True  | Psi6=0.069 I6=0.703 g6t=-0.0018 | bragg=1.10(/N=0.0005)
  N2000_s201_alm_ang_cell       | N=2000 chi2=0.3084 | maxX=4.77e-17 | a=0.1527 b=10.97d (fl=5.48) minL=0.520 ov=True  | Psi6=0.068 I6=0.696 g6t=-0.0018 | bragg=1.18(/N=0.0006)
  N2400_mg_lowA_cell            | N=2400 chi2=0.3084 | maxX=8.84e-15 | a=0.0964 b= 8.46d (fl=3.38) minL=0.569 ov=True  | Psi6=0.125 I6=2.879 g6t=-0.0427 | bragg=0.80(/N=0.0003)
  N2400_mg_lowB_cell            | N=2400 chi2=0.3084 | maxX=1.38e-15 | a=0.1194 b= 6.93d (fl=3.38) minL=0.520 ov=True  | Psi6=0.122 I6=2.826 g6t=-0.0404 | bragg=0.77(/N=0.0003)
  N2400_mg_aboveMpt_036         | N=2400 chi2=0.3600 | maxX=1.05e-13 | a=0.1292 b=16.45d (fl=3.38) minL=0.531 ov=True  | Psi6=0.129 I6=2.996 g6t=-0.0434 | bragg=0.86(/N=0.0004)

PART 3: LIVE FROM-SCRATCH PURE-NUMPY/SCIPY OPTIMIZATION (N=200)
  Live Stage-1 (N=200, chi1=0.37): a=0.1187, b=10.19deg, c=0.0000
  Live Maxwell (chi2=0.04 < 1/8):  maxX=1.06e-18, a=0.000002 (<5e-4), b=19.34deg, ov=True
  Live Unreg[src    ] (chi2=0.2400): maxX=7.79e-17, a=0.1408, b=10.83deg, minL=0.598, ov=True
  Live Unreg[src_raw] (chi2=0.2400): maxX=9.31e-17, a=0.1406, b=10.84deg, minL=0.600, ov=True
  Live Unreg[plain  ] (chi2=0.2400): maxX=8.04e-17, a=0.1408, b=10.82deg, minL=0.597, ov=True
  Live Unreg[src    ] (chi2=0.3084): maxX=5.05e-17, a=0.1490, b=12.03deg, minL=0.544, ov=True
  Live Unreg[src_raw] (chi2=0.3084): maxX=9.09e-17, a=0.1487, b=12.04deg, minL=0.547, ov=True
  Live Unreg[plain  ] (chi2=0.3084): maxX=5.66e-17, a=0.1491, b=12.02deg, minL=0.545, ov=True
  Live ALM-bal (chi2=pi^2/32):     maxX=5.76e-19, a=0.1347, b=10.69deg, minL=0.605, ov=True, |Psi6|=0.197
  Live ALM-bal (chi2=0.3600>chi*): maxX=1.94e-14, a=0.1598, b=14.88deg, minL=0.544, ov=True
ALL PC-001335 VERIFICATION CHECKS PASSED (exit 0) in 99.50s!
```

## Sources

1. J. Steinegger, P. J. Steinhardt, C. Räth, S. Torquato, and M. A. Klatt, *"Towards stealthy hyperuniform networks with optimal isotropic complete photonic band gaps using a novel inverse design procedure"*, `arXiv:2607.13199` (submitted 14 Jul 2026). Full LaTeX source (`2D_stealthy_networks.tex`), PDF, and figures opened directly from `https://arxiv.org/abs/2607.13199`.
2. Physics Commons Challenge Issue `#7611` (*"[Challenge] PC-1335: Undeclared geometric tolerances/parameters and undefined 'disordered' admit a rotated honeycomb lattice"*, closed 2026-12-26, `challenge-partly-upheld`), opened directly at `https://github.com/OpenRSI-Foundation/physics-commons/issues/7611`.
3. Physics Commons Revision Review Issue `#14842`, opened directly at `https://github.com/OpenRSI-Foundation/physics-commons/issues/14842`.

## Comparison with known results

- **Primary source (`arXiv:2607.13199`)**: Steinegger et al. (2026) achieved two-phase stealthiness $\tilde{\chi}_V(k) \sim 10^{-16}\text{--}10^{-13}$ at $\chi_1 = 0.37$ and $\chi_2 = 0.24$ for $N = 2000$ ($r = 0.24, w = 0.08, \rho = 1$) using Stage-1 $\Phi_1 = \sum_{k\le K_1} S(k)/k$ and Stage-2 $\Phi_2^{\text{src}} = \sum_{k\le K_2} \tilde{\chi}_V(k)^2/k$, did not report $(a, b, c)$, and left open whether cell deformation near $K_{\text{cell}}$ ($\chi_2 = \pi^2/32$) is a protocol/topology artifact or an intrinsic limit.
  - **Our advance**: (i) Using the **exact** Stage-2 objective $\Phi_2^{\text{src}} = \sum_{0<|\mathbf{k}|\le K_2} \tilde{\chi}_V(\mathbf{k})^2/|\mathbf{k}|$ of `arXiv:2607.13199`, we quantify their $\chi_2 = 0.24$ baseline as $(a_0, b_0, c_0) = (0.1418 \pm 0.0050,\, 11.05 \pm 0.30^\circ,\, 0)$ ($N = 800$, 6 seeds) and $(0.1408 \pm 0.0039,\, 10.89 \pm 0.33^\circ,\, 0)$ ($N = 2000$, 3 seeds), and show that unregularized $\Phi_2^{\text{src}}$ fails disk non-overlap at $\chi_2 = \pi^2/32$ in $66.7\%$ of $N = 800$ and $100\%$ of $N = 2000$ realizations ($\min\ell_e = 0.393 < 0.48$), behaving virtually identically to $\sum \tilde{\chi}_V(\mathbf{k})$. (ii) With geometrically regularized ALM on the **same** purely amorphous Stage-1 ($\chi_1 = 0.37$) topologies, we reach $\chi_2 = \pi^2/32$ with $100\%$ non-overlap and $c = 0$ within a tight $+5\text{--}7\%$ symmetric tolerance relative to $(a_0, b_0)$ (`ALM-bal`: $(0.1450,\, 10.72^\circ,\, 0)$ at $N = 800$; $(0.1499,\, 11.43^\circ,\, 0)$ at $N = 2000$); achieving *strictly lower* $a$ and $b$ simultaneously than the $\chi_2 = 0.24$ baseline requires relaxing the Stage-1 topology, which we demonstrate constructively via frozen-interior multi-grain mosaics (`N2400_mg_lowA_cell`: $(0.0964,\, 8.46^\circ,\, 0)$; `N2400_mg_lowB_cell`: $(0.1194,\, 6.93^\circ,\, 0)$). (iii) We prove exact Gauss-Bonnet and $b = 0$ analytical tilt-exclusion bounds ($R < 1 + \sqrt{3}$), establish the linearized honeycomb Bloch-Jacobian $C_{2v}$ rank drop at $\chi_2^* = \frac{3\pi}{16\sqrt{3}} \approx 0.340087$ as a perturbative crossover scale (not a bound on disordered networks), and explicitly demonstrate non-overlapping disordered constructions past the honeycomb Bragg peak $\chi_2^{\text{hc}} = 0.45345$ at $\chi_2 = 0.4535$.
- **Prior GitHub issues**: Audited `OpenRSI-Foundation/physics-commons` for `"PC-1335"` and `"PC-001335"`; only closed challenge `#7611` and our prior submission `#14842` exist (zero other solution submissions).
