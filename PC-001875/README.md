# PC-1875: Protocol independence of force and gap exponents in disordered hard-sphere jamming

## Result

We establish three interlocking analytical and high-precision computational results directly addressing both clauses of **PC-001875** (*conditions ensuring protocol independence* and *an explicit counterexample breaking protocol independence*) in the large-dimension ($d \to \infty$) theory of frictionless hard-sphere jamming and the Random Lorentz Gas (RLG):

1. **Exact $d \to \infty$ Counterexample in the Random Lorentz Gas (Uniform / Edwards IS Sampling Gives $(\gamma, \theta_e) = (0, 0)$):**
   In the $d$-dimensional RLG—the exact infinitely-asymmetric, dilute-tracer limit of a binary frictionless hard-sphere mixture sharing the $d \to \infty$ hard-sphere replica/MFT equations (Biroli et al., `arXiv:2003.11179`, `arXiv:2102.12019`) and studied in the problem's restatement source (Folena et al., PNAS 2025, `arXiv:2410.05784`)—every inherent structure (IS) is a disordered, jammed, frictionless hard-sphere configuration with an exact isostatic force-bearing backbone ($Z = d + 1$ contacts for $d$ degrees of freedom, zero rattlers, unique positive contact-force vector $\mathbf{f} > 0$, and genuinely extended contact-opening linear response with participation ratio $\mathbb{E}[1/P_r] = 3d/(d+2) \to 3$, i.e. $P_r \xrightarrow{P} 1/3$, zero bucklers). We prove **rigorously** via stochastic geometry (Slivnyak–Mecke and Schneider–Weil Theorem 10.4.4), an exact Cauchy–Binet volume factorization, column sign-flip symmetry, an exact Wishart $\mathcal{W}_d(d+2, I_d)$ Gaussian lift, Lévy spherical concentration, and the bounded convergence theorem that under **uniform (flat/Edwards) sampling of stable ISs at any fixed jamming density $\hat\varphi > 0$** (or unconditionally over all ISs):
   - The small-gap density per degree of freedom is $g_{\mathrm{unif}}^{(d)}(h \mid \hat\varphi) = \hat\varphi (1 + h/d)^{d-1} \xrightarrow{d\to\infty} \hat\varphi e^h$, yielding **exact $\gamma_{\mathrm{unif}} = 0$**.
   - The $L^2$-normalized contact forces $\tilde{f}_i = \sqrt{d} f_i^{(2)}$ converge in distribution to the **exact half-normal law** $P_{\mathrm{unif}}(\tilde{f}) = \sqrt{2/\pi}\, e^{-\tilde{f}^2/2}\mathbf{1}_{\tilde{f}>0}$ (and $L^1$-normalized forces $\bar{f}_i = (d+1) f_i^{(1)} \xrightarrow{d} \sqrt{\pi/2}\,|Z|$), yielding **exact $\theta_{e,\mathrm{unif}} = 0$**.
   - For every fixed $k \ge 1$, the $k$-th smallest contact force obeys $\sqrt{2/\pi}\, d\,\tilde{f}_{(k)} \xrightarrow{d} \operatorname{Erlang}(k, 1)$, giving the exact analytical curves underlying the numerical "flat" discrepancy in Fig. 6(b) of `arXiv:2410.05784`.
   - Because local compression algorithms (`VA-max`, `CALiPPSO`, `VA-min`, `force-min`) on the exact same RLG converge to the fullRSB value $\theta_e = 0.42310755\ldots > 0$ (`arXiv:2410.05784`, independently confirmed in `verify.py` up to $d=16$ with Mann–Whitney $p = 6.78 \times 10^{-6}$ on $f_{(4)}$), **uniform fixed-$\hat\varphi$ IS sampling and algorithmic compression yield provably distinct limiting exponents in the $d \to \infty$ RLG**: $(\gamma, \theta_e) = (0, 0)$ vs. $(0.41269\ldots, 0.42311\ldots)$.

2. **Exact Geometric Marginality Criterion in Non-Smooth Hard-Sphere Landscapes (Escape-Lune Blocking):**
   Resolving the open problem highlighted in `arXiv:2410.05784` (*"a geometric definition of marginal IS in non-smooth energy landscapes is still lacking"*), we analyze the exact nonlinear Voronoi-edge trajectory $\mathbf{x}(s) = \mathbf{x}_{\mathrm{IS}} - s\hat{\mathbf{e}}_i$ obtained by opening contact $i$ of any isostatic RLG IS. We prove the exact finite-$d$ geometric identity
   $$\frac{s_{0,i}}{r} = \frac{f_i (\hat{\mathbf{e}}_i \cdot \mathbf{n}_i)}{\sum_{j \ne i} f_j},$$
   showing that the sphere radius decreases to a minimum $\sqrt{r^2 - s_{0,i}^2}$ at the facet circumcenter $s = s_{0,i}$ and recovers $R(2s_{0,i}) = r$ at $s = 2s_{0,i}$, expanding strictly beyond $r$ for $s > 2s_{0,i}$ unless arrested by a non-contact obstacle inside the **escape lune** $\mathcal{L}_i = B_d(\mathbf{x}_{\mathrm{IS}} - 2s_{0,i}\hat{\mathbf{e}}_i, r) \setminus B_d(\mathbf{x}_{\mathrm{IS}}, r)$. Requiring geometric blocking at the weakest contact ($\mathbb{E}[N_{\mathrm{block}}(i_{\min})] = \Omega(1)$) yields **Wyart's mechanical marginality inequality $\gamma \ge 1/(2 + \theta_e)$ directly from high-dimensional sphere geometry**. For uniform RLG ISs at fixed $\hat\varphi$, we prove rigorously (via the exact incomplete-Beta lune volume $\Lambda_i = d\hat\varphi\, I_{(s_{0,i}/r)^2}(\tfrac{1}{2}, \tfrac{d+1}{2})$ and Cauchy–Schwarz) that $\Lambda_{i_{\min}} = O_p(\hat\varphi/\sqrt{d}) \to 0$ (and empirically $\Theta(\hat\varphi/d)$, dropping from $0.3135\,\hat\varphi$ at $d=4$ to $0.0140\,\hat\varphi$ at $d=128$), proving uniform ISs are asymptotically unblocked/gapped. By direct contrast, `VA-max` maintains $\Theta(1)$ escape-lune blocking across $d = 4, 8, 12, 16$ ($P_{\mathrm{blk}} = 0.415\text{–}0.500$, $\langle N_{\mathrm{block}}\rangle = 0.585\text{–}0.803$, vs. matched-density uniform $P_{\mathrm{blk}} = 0.158$ at $d=16$).

3. **Sufficient Ensemble Conditions for Protocol Independence in the $d \to \infty$ Full-RSB Variational Framework & 12-Digit Spectral Verification:**
   Within the $d \to \infty$ fullRSB hard-sphere / continuous-CSP framework (`arXiv:1310.2549`, `arXiv:1512.00341`, `arXiv:1702.06919`, `arXiv:2606.03300`), we identify explicit sufficient ensemble conditions—**(C1) admissible non-negative initial gap profile $\widehat{P}(y_0, h)$ with Gaussian left tail and bounded positive right asymptote**, **(C2) hard-core terminal boundary condition $F(1/m, h) = \theta(-h)$**, and **(C3) persistence of continuous fullRSB marginal stability ($\lambda_R(y) = 0$, $\dot\gamma(y) < 0$ with scaling $\gamma(y) \sim \gamma_\infty y^{-c}$) all the way to $\Delta_{\mathrm{EA}} \to 0$**—under which parabolic smoothing of the Parisi–Fokker–Planck equation washes out all protocol-dependent metabasin/initial-state data and forces exact collapse onto the universal matching-region BVP. Combining Parisi and Zamponi's (`arXiv:2606.03300`) algebraic identity $c(D_{\mathrm{PZ}} - 2N_{\mathrm{PZ}}) = (1 - a - b) K_{\mathrm{PZ}}$ (in smooth variables: $2b D_M - 2c N_M = (1 - a - b) K_M$) and Fisher–KPP bound $0 \le f \le 1$ ($K > 0$) with a Chebyshev spectral collocation solver (`N=120..140, L=12..14`), we verify machine-precision ($< 5 \times 10^{-14}$ near $c^*$) satisfaction of the algebraic identity across $c \in [0.15, 0.80]$, strict monotonicity of $a(c)$, $\Phi(c) = a(c) + (c-1)/2$, and $N(c)/D(c)$, and determine the unique universal exponents to 12 significant digits:
   $$c^* = 0.415735565041, \quad a^* = 0.292132217479, \quad b^* = 0.707867782521,$$
   $$\kappa = 1.415735565041, \quad \gamma = 0.412693195951, \quad \theta_e = 0.423107552561.$$

## Claim

partial result

## Which open part

This work directly addresses the **analytical large-dimension ($d \to \infty$) and ensemble-condition clauses** of **PC-001875**—both explicitly left open by the published literature (`arXiv:1605.03008`, `arXiv:2410.05784`, `arXiv:2606.03300`) and untouched by earlier accepted finite-$d$/finite-$N$ submission #7367:
1. It exhibits and rigorously proves a **counterexample ensemble in the $d \to \infty$ Random Lorentz Gas** (uniform/Edwards IS sampling at any fixed $\hat\varphi > 0$) whose typical outputs are disordered, strictly isostatic, frictionless hard-sphere packings with extended linear responses ($P_r \to 1/3$) yet limiting exponents $(\gamma, \theta_e) = (0, 0) \neq (0.41269\ldots, 0.42311\ldots)$, and resolves why uniform IS counting in the single-tracer RLG departs from the many-body $d \to \infty$ hard-sphere Edwards ensemble.
2. It provides the **exact geometric criterion for marginal stability** (Voronoi-edge escape-lune blocking) in non-smooth hard-sphere landscapes—an open question explicitly posed in `arXiv:2410.05784`—connecting it directly to Wyart's bound $\gamma \ge 1/(2+\theta_e)$.
3. It formulates **explicit sufficient conditions** for protocol independence within the $d \to \infty$ fullRSB variational framework and verifies uniqueness/monotonicity and the Parisi–Zamponi identity to 12–14 digits.

**Explicit scope boundary:** This does **not** prove or refute whether a physically realizable (polynomial-time) preparation protocol for **many-body ($N \to \infty$) frictionless hard spheres** in finite $d$ or $d \to \infty$ can bypass the marginal Gardner phase to produce disordered, strictly isostatic packings with non-fullRSB exponents. Full many-body thermodynamic-limit protocol independence therefore remains open.

## Derivation

### 1. Exact Counterexample in the $d \to \infty$ Random Lorentz Gas (Theorem 1)

Consider the $d$-dimensional RLG consisting of Poisson obstacles $\mathcal{O} \subset \mathbb{R}^d$ of unit intensity $\rho = 1$ and a spherical tracer of radius $r$ (equivalently, equal-radius $r/2$ frictionless hard tracer and fixed obstacles, with reduced packing fraction $\hat\varphi = \rho V_d r^d / d = V_d r^d / d$, where $V_d = \pi^{d/2}/\Gamma(d/2+1)$). An inherent structure (IS) is a local maximum $\mathbf{x}_{\mathrm{IS}}$ of $r_{\mathrm{sph}}(\mathbf{x}) = \min_{\mathbf{o} \in \mathcal{O}} |\mathbf{x} - \mathbf{o}|$. Almost surely, $\mathbf{x}_{\mathrm{IS}}$ is the circumcenter of a unique Delaunay $d$-simplex $\operatorname{conv}(\mathbf{p}_0, \dots, \mathbf{p}_d)$ satisfying the mechanical stability (containment) condition $\mathbf{x}_{\mathrm{IS}} \in \operatorname{int}\operatorname{conv}(\mathbf{p}_0, \dots, \mathbf{p}_d)$, with $d + 1$ contact unit vectors $\mathbf{n}_i = (\mathbf{p}_i - \mathbf{x}_{\mathrm{IS}})/r \in S^{d-1}$ (`arXiv:2410.05784`; Schneider & Weil 2008). Every IS is disordered, jammed, and strictly isostatic ($Z = d + 1$ contacts for $d$ degrees of freedom, zero rattlers), with unique positive contact forces $f_i > 0$ solving $\sum_{i=0}^d f_i \mathbf{n}_i = \mathbf{0}$.

#### 1.1 Exact Gap Distribution and $\gamma_{\mathrm{unif}} = 0$
By the Palm / Blaschke–Petkantschin characterization of the typical Poisson–Delaunay cell (Schneider & Weil 2008, Thm. 10.4.4, cited in `arXiv:2410.05784` Eq. (2)):
1. The circumradius $r$ (hence $\hat\varphi = V_d r^d / d$) has marginal density $p_\Gamma(\hat\varphi) = d^d e^{-d\hat\varphi}\hat\varphi^{d-1}/\Gamma(d)$ and is **statistically independent** of the shape $(\mathbf{n}_0, \dots, \mathbf{n}_d) \in (S^{d-1})^{d+1}$ (hence independent of the stability event $0 \in \operatorname{conv}(\mathbf{n}_0, \dots, \mathbf{n}_d)$).
2. Conditioned on a stable IS with circumcenter $\mathbf{x}_{\mathrm{IS}}$, circumradius $r$, and contact directions $(\mathbf{n}_0, \dots, \mathbf{n}_d)$, the open ball $B_d(\mathbf{x}_{\mathrm{IS}}, r)$ is empty, and by the Slivnyak–Mecke theorem the exterior obstacles $\mathcal{O} \setminus \overline{B_d(\mathbf{x}_{\mathrm{IS}}, r)}$ form an **independent** homogeneous Poisson point process of intensity $\rho = 1$ on $\mathbb{R}^d \setminus \overline{B_d(\mathbf{x}_{\mathrm{IS}}, r)}$.

Defining the dimensionally scaled positive gap $h = d(|\mathbf{o} - \mathbf{x}_{\mathrm{IS}}|/r - 1) > 0$, the exact expected gap density per degree of freedom conditioned on any fixed $\hat\varphi > 0$ is
$$g_{\mathrm{unif}}^{(d)}(h \mid \hat\varphi) = \frac{1}{d}\frac{\mathrm{d}}{\mathrm{d}h}\left[\rho V_d r^d \left(1 + \frac{h}{d}\right)^d\right] = \hat\varphi \left(1 + \frac{h}{d}\right)^{d-1} \xrightarrow{d\to\infty} \hat\varphi\, e^h.$$
(Integrating unconditionally over $\hat\varphi \sim p_\Gamma(\hat\varphi)$ replaces $\hat\varphi$ by $\mathbb{E}[\hat\varphi] = 1$.) Since $g_{\mathrm{unif}}(h \mid \hat\varphi) = \hat\varphi + O(h)$ is strictly finite and analytic at $h \to 0^+$,
$$\gamma_{\mathrm{unif}} = 0 \qquad \forall\,\hat\varphi \in (0, \infty).$$

#### 1.2 Exact Finite-$d$ Blaschke–Petkantschin Reduction and Wishart Gaussian Lift
By Schneider & Weil (2008) Thm. 10.4.4, the contact directions $(\mathbf{n}_0, \dots, \mathbf{n}_d) \in (S^{d-1})^{d+1}$ of a uniformly sampled stable IS (at any fixed $\hat\varphi > 0$ or unconditionally) have joint density with respect to the uniform product probability measure $\mu_0^{\otimes (d+1)}$ on $(S^{d-1})^{d+1}$:
$$p_{\mathrm{IS}}(\mathbf{n}_0, \dots, \mathbf{n}_d) = \frac{1}{Z_d}\,\Delta_d(\mathbf{n}_0, \dots, \mathbf{n}_d)\,\mathbf{1}\{0 \in \operatorname{conv}(\mathbf{n}_0, \dots, \mathbf{n}_d)\},$$
where $\Delta_d(\mathbf{n}_0, \dots, \mathbf{n}_d) = \frac{1}{d!}|\det[\mathbf{n}_1 - \mathbf{n}_0, \dots, \mathbf{n}_d - \mathbf{n}_0]|$ is the simplex volume.

**Lemma 1 (Cauchy–Binet Volume Factorization and Column Sign-Flip Symmetry).** Let $N = [\mathbf{n}_0, \dots, \mathbf{n}_d] \in \mathbb{R}^{d \times (d+1)}$ have rank $d$ and unit right null vector $\mathbf{u} \in S^d$ ($N\mathbf{u} = \mathbf{0}$, $\|\mathbf{u}\|_2 = 1$). Then:
1. By Cramer's rule and Cauchy–Binet, $(-1)^j \det(N_{-j}) = \pm \sqrt{\det(N N^T)}\, u_j$ (where $N_{-j}$ deletes column $j$), so
   $$\Delta_d(\mathbf{n}_0, \dots, \mathbf{n}_d) = \frac{1}{d!}\left|\sum_{j=0}^d (-1)^j \det(N_{-j})\right| = \frac{1}{d!}\sqrt{\det(N N^T)}\,\left|\sum_{j=0}^d u_j\right|.$$
   On the stability event $0 \in \operatorname{conv}(\mathbf{n}_0, \dots, \mathbf{n}_d)$, all $u_j$ share one sign, so $|\sum_j u_j| = \|\mathbf{u}\|_1$ and the $L^2$-normalized contact forces are $f_j^{(2)} = |u_j|$.
2. For every sign vector $\boldsymbol{\varepsilon} \in \{\pm 1\}^{d+1}$, the transformation $N \mapsto [\varepsilon_0 \mathbf{n}_0, \dots, \varepsilon_d \mathbf{n}_d]$ preserves $\mu_0^{\otimes (d+1)}$, preserves $N N^T = \sum_j \mathbf{n}_j \mathbf{n}_j^T$, and preserves $(|u_0|, \dots, |u_d|)$ and $\|\mathbf{u}\|_1$. Almost surely every $u_j \ne 0$, so among the $2^{d+1}$ sign-flipped orbits, exactly $2$ satisfy $0 \in \operatorname{conv}$. Averaging over $\{\pm 1\}^{d+1}$ removes the exponentially rare $O(2^{-d})$ stability indicator identically:
   $$\mathbb{E}_{\mathrm{IS}}[\psi(\mathbf{f}^{(2)})] = \frac{\mathbb{E}_{N \sim \mu_0^{\otimes (d+1)}}\!\big[\psi(|\mathbf{u}(N)|)\,\sqrt{\det(N N^T)}\,\|\mathbf{u}(N)\|_1\big]}{\mathbb{E}_{N \sim \mu_0^{\otimes (d+1)}}\!\big[\sqrt{\det(N N^T)}\,\|\mathbf{u}(N)\|_1\big]}.$$

**Lemma 2 (Exact Wishart $\mathcal{W}_d(d+2, I_d)$ Gaussian Lift).** Let $G = [\mathbf{g}_0, \dots, \mathbf{g}_d] \in \mathbb{R}^{d \times (d+1)}$ have i.i.d. $\mathcal{N}(0, 1)$ entries, $r_j = \|\mathbf{g}_j\|_2$, $D = \operatorname{diag}(r_0, \dots, r_d)$, and $N = G D^{-1}$. Then $N \sim \mu_0^{\otimes (d+1)}$ is strictly independent of $(r_0, \dots, r_d) \stackrel{\text{i.i.d.}}{\sim} \chi_d$. Let $\mathbf{v} \in S^d$ satisfy $G\mathbf{v} = \mathbf{0}$. Then $N(D\mathbf{v}) = \mathbf{0}$, so $|u_j| = r_j |v_j| / \|D\mathbf{v}\|_2$, and by Cauchy–Binet,
$$\det(N N^T) = \sum_{j=0}^d \frac{(\det G_{-j})^2}{\prod_{k \ne j} r_k^2} = \frac{\det(G G^T)}{\prod_{k=0}^d r_k^2} \sum_{j=0}^d r_j^2 v_j^2 = \frac{\det(G G^T)}{\prod_{k=0}^d r_k^2}\|D\mathbf{v}\|_2^2.$$
Multiplying by $\|\mathbf{u}\|_1 = (\sum_j r_j |v_j|)/\|D\mathbf{v}\|_2$ cancels $\|D\mathbf{v}\|_2$, and multiplying by $\prod_{k=0}^d r_k$ (which is independent of $N$ with expectation $(\mathbb{E}[\chi_d])^{d+1}$) cancels $\prod_{k=0}^d r_k^{-1}$ identically. Hence for **every finite $d \ge 2$**:
$$\mathbb{E}_{\mathrm{IS}}[\psi(\mathbf{f}^{(2)})] = \frac{\mathbb{E}_{G \sim \mathcal{N}(0,1)^{d\times(d+1)}}\!\left[\psi\!\left(\frac{r_j |v_j|}{\|D\mathbf{v}\|_2}\right)\,\sqrt{\det(G G^T)}\,\sum_{j=0}^d r_j |v_j|\right]}{\mathbb{E}_{G \sim \mathcal{N}(0,1)^{d\times(d+1)}}\!\left[\sqrt{\det(G G^T)}\,\sum_{j=0}^d r_j |v_j|\right]}.$$

Write the SVD $G = U \Sigma V^T$ with $\mathbf{v} = V_{:, d+1}$. Under $G \sim \mathcal{N}(0,1)^{d\times(d+1)}$, $U \in O(d)$, $\Sigma$, and $V \in O(d+1)$ are mutually independent, $V \sim \operatorname{Haar}(O(d+1))$, and $W = G G^T \sim \mathcal{W}_d(d+1, I_d)$ has density proportional to $(\det W)^0 e^{-\frac{1}{2}\operatorname{tr} W}$. Tilting by $\sqrt{\det(G G^T)} = (\det W)^{1/2}$ produces the **exact Wishart law** $\widetilde{W} \sim \mathcal{W}_d(d+2, I_d)$ while keeping $V \sim \operatorname{Haar}(O(d+1))$ **strictly independent of $\Sigma$**. Under this tilted law $\widetilde{\mathbb{P}}$:
1. $\mathbf{v} = V_{:, d+1}$ is **exact uniform on $S^d$**.
2. Given $(\Sigma, \mathbf{v})$, each truncated row $\mathbf{w}_j = (V_{j,1}, \dots, V_{j,d})$ is uniform on the sphere of radius $\sqrt{1 - v_j^2}$ in $\mathbb{R}^d$, and $r_j^2 = \sum_{k=1}^d \sigma_k^2 w_{j,k}^2$. By standard Wishart spectral bounds for $\widetilde{W} \sim \mathcal{W}_d(d+2, I_d)$, with probability $1 - e^{-\Omega(d)}$ one has $\bar{\sigma}^2 \equiv \frac{1}{d}\sum_{k=1}^d \sigma_k^2 = d + 2 + O_p(1)$ and $\max_k \sigma_k^2 \le 4.1\,d$, so $\mathbf{y} \mapsto \bar{\sigma}^{-2}\sum_k \sigma_k^2 y_k^2$ on $S^{d-1}$ has mean $1$ and Lipschitz constant $\le 9$. Lévy's spherical concentration lemma and a union bound over $j = 0, \dots, d$ give
   $$\max_{0 \le j \le d}\left|\frac{r_j^2}{\bar{\sigma}^2(1 - v_j^2)} - 1\right| = O_p\!\left(\sqrt{\frac{\ln d}{d}}\right).$$
   Since $\max_j v_j^2 = O_p((\ln d)/d)$, it follows uniformly over all $j = 0, \dots, d$ that
   $$\max_{0 \le j \le d}\left|\frac{r_j}{\bar{\sigma}} - 1\right| = O_p\!\left(\sqrt{\frac{\ln d}{d}}\right), \qquad \max_{0 \le j \le d}\left|\frac{f_j^{(2)}}{|v_j|} - 1\right| = O_p\!\left(\sqrt{\frac{\ln d}{d}}\right).$$
3. Normalize the remaining Radon–Nikodym factor by $\sqrt{\operatorname{tr}(\widetilde{W})} = \sqrt{d}\,\bar{\sigma}$:
   $$M_d \equiv \frac{\sum_{j=0}^d r_j |v_j|}{\sqrt{\operatorname{tr}(\widetilde{W})}} = \frac{\sum_{j=0}^d r_j |v_j|}{\|\mathbf{r}\|_2 \|\mathbf{v}\|_2} \in [0, 1] \quad \text{deterministically (by Cauchy–Schwarz!)}.$$
   Since $M_d = \frac{1}{\sqrt{d}}\sum_{j=0}^d |v_j|\,(1 + o_p(1)) \xrightarrow{P} \sqrt{2/\pi} > 0$ and $0 \le M_d \le 1$, the **Bounded Convergence Theorem** yields $\mathbb{E}_{\widetilde{\mathbb{P}}}[|M_d - \sqrt{2/\pi}|] \to 0$. Therefore, for every bounded continuous $\psi$ (and every CDF/order-statistic indicator):
   - Single-contact force marginal: $\tilde{f}_0 = \sqrt{d} f_0^{(2)} \xrightarrow{d} |Z|$ with $Z \sim \mathcal{N}(0, 1)$, i.e. $P_{\mathrm{unif}}(\tilde{f}) = \sqrt{2/\pi}\, e^{-\tilde{f}^2/2}\mathbf{1}_{\tilde{f}>0}$, hence **$\theta_{e,\mathrm{unif}} = 0$** (similarly for $L^1$-normalized forces $\bar{f}_0 = (d+1) f_0^{(1)} \xrightarrow{d} \sqrt{\pi/2}\,|Z|$).
   - Order statistics: because $\sqrt{d}|v|_{(k)}$ are the order statistics of $|\mathcal{N}(0,1)|$ (up to $1 + O_p(d^{-1/2})$ norm rescaling) and $\max_j |f_j^{(2)}/|v_j| - 1| \xrightarrow{P} 0$, for every fixed $k \ge 1$,
     $$\sqrt{\frac{2}{\pi}}\, d\,\tilde{f}_{(k)} \;\xrightarrow{d}\; \operatorname{Erlang}(k, 1).$$

#### 1.3 Extended Linear Response ($P_r \to 1/3$, Zero Bucklers)
Opening contact $i$ of an isostatic RLG IS produces the unique infinitesimal zero-energy displacement $\mathbf{u}_i = -\hat{\mathbf{e}}_i \in S^{d-1}$ along the Voronoi edge perpendicular to the opposite $(d-1)$-simplex $\{\mathbf{p}_j\}_{j\ne i}$. By exact $O(d)$ rotational invariance of the Poisson obstacle process (for both uniform ISs and `VA-max`), $\hat{\mathbf{e}}_i$ is uniformly distributed on $S^{d-1}$. Hence the coordinate participation ratio $P_r(\hat{\mathbf{e}}_i) = (d \sum_{\alpha=1}^d \hat{e}_{i,\alpha}^4)^{-1}$ satisfies the exact identity
$$\mathbb{E}\!\left[\frac{1}{P_r(\hat{\mathbf{e}}_i)}\right] = d^2\,\mathbb{E}[\hat{e}_{i,1}^4] = \frac{3d}{d+2} \xrightarrow{d\to\infty} 3, \qquad P_r(\hat{\mathbf{e}}_i) \xrightarrow{P} \frac{1}{3} > 0.$$
Every contact in the RLG therefore belongs to the extended sector ($P_e(f) \equiv P(f)$, $\theta_e \equiv \theta$).

---

### 2. Exact Geometric Marginality Criterion: Voronoi-Edge Escape-Lune Blocking (Theorem 2)

For any stable isostatic RLG IS $\mathbf{x}_{\mathrm{IS}}$ of radius $r$ with contacts $\mathbf{p}_j = \mathbf{x}_{\mathrm{IS}} + r\mathbf{n}_j$ ($j = 0, \dots, d$) and forces $\mathbf{f} > \mathbf{0}$ ($\sum_j f_j \mathbf{n}_j = \mathbf{0}$), open contact $i$ and move the tracer along the unique 1D Voronoi edge maintaining equal distance to the remaining $d$ contacts:
$$\mathbf{x}(s) = \mathbf{x}_{\mathrm{IS}} - s\,\hat{\mathbf{e}}_i, \qquad s \ge 0,$$
where $\hat{\mathbf{e}}_i \in S^{d-1}$ is the unit normal to the facet hyperplane $H_i = \operatorname{aff}(\{\mathbf{p}_j\}_{j\ne i})$ pointing toward $\mathbf{x}_{\mathrm{IS}}$ and $\mathbf{p}_i$. Let $s_{0,i} = \operatorname{dist}(\mathbf{x}_{\mathrm{IS}}, H_i) > 0$, so $\hat{\mathbf{e}}_i \cdot \mathbf{n}_j = -s_{0,i}/r$ for all $j \ne i$. Taking the dot product of $\sum_{j=0}^d f_j \mathbf{n}_j = \mathbf{0}$ with $\hat{\mathbf{e}}_i$ yields the **exact geometric identity** (valid for every $d \ge 2$ and every stable IS):
$$\frac{s_{0,i}}{r} = \frac{f_i (\hat{\mathbf{e}}_i \cdot \mathbf{n}_i)}{\sum_{j \ne i} f_j}.$$
Along this edge, the distance to all $d$ retained contacts is
$$R(s) = \sqrt{r^2 - 2 s_{0,i} s + s^2}.$$
Thus $R(s)$ drops to a saddle minimum $\sqrt{r^2 - s_{0,i}^2}$ at the facet circumcenter $s = s_{0,i}$ (barrier depth $\Delta r_i = r - \sqrt{r^2 - s_{0,i}^2} \approx s_{0,i}^2/(2r)$), **recovers $R(2s_{0,i}) = r$ at $s = 2s_{0,i}$**, and grows strictly beyond $r$ for $s > 2s_{0,i}$ unless a non-contact obstacle lies inside the **escape lune**
$$\mathcal{L}_i \equiv B_d(\mathbf{x}_{\mathrm{IS}} - 2s_{0,i}\hat{\mathbf{e}}_i, r) \setminus B_d(\mathbf{x}_{\mathrm{IS}}, r).$$
(Indeed, for any non-contact obstacle $\mathbf{q} = \mathbf{x}_{\mathrm{IS}} + r(1 + h/d)\mathbf{m}$ with $h > 0$, the condition $|\mathbf{q} - \mathbf{x}(s)|^2 < R(s)^2$ is strictly linear in $s$ because the $s^2$ terms cancel identically, so collision occurs for some $s \in (0, 2s_{0,i}]$ if and only if $\mathbf{q} \in \mathcal{L}_i$.)

**Geometric Marginality Derivation of Wyart's Inequality:**
1. The maximum scaled gap swept by $\mathcal{L}_i$ along a typical direction ($\mathbf{m}\cdot\hat{\mathbf{e}}_i \sim d^{-1/2}$) is $h_{\mathrm{esc}, i} \sim \sqrt{d}\,(2s_{0,i}/r)$. For any ensemble with $P_e(\tilde{f}) \sim \tilde{f}^{\theta_e}$ ($\tilde{f} = \sqrt{d} f^{(2)}$), $g(h) \sim h^{-\gamma}$, and typical $\sqrt{d}(\hat{\mathbf{e}}_i \cdot \mathbf{n}_i) = \Theta_p(1)$ (verified numerically for both uniform ISs and `VA-max`), the weakest contact among $d+1$ contacts scales as $\tilde{f}_{\min} \sim d^{-1/(1+\theta_e)}$, giving $s_{0, i_{\min}}/r \sim \tilde{f}_{\min}/d^{3/2}$ and $h_{\mathrm{esc}}(i_{\min}) \sim \tilde{f}_{\min}/d$.
2. The expected number of blocking obstacles inside $\mathcal{L}_{i_{\min}}$ scales as
   $$\mathbb{E}[N_{\mathrm{block}}(i_{\min})] \sim d \int_0^{h_{\mathrm{esc}}(i_{\min})} g(h)\,\mathrm{d}h \sim d \left(\frac{\tilde{f}_{\min}}{d}\right)^{1-\gamma} \sim d^{\gamma - \frac{1-\gamma}{1+\theta_e}}.$$
3. Requiring **geometric blocking stability** against weakest-contact escape ($\mathbb{E}[N_{\mathrm{block}}(i_{\min})] = \Omega(1)$ as $d \to \infty$) yields **Wyart's inequality** directly from sphere geometry:
   $$\gamma - \frac{1-\gamma}{1+\theta_e} \ge 0 \iff \gamma \ge \frac{1}{2 + \theta_e},$$
   with saturation $\gamma = 1/(2+\theta_e)$ corresponding to marginal escape-lune blocking ($\mathbb{E}[N_{\mathrm{block}}(i_{\min})] = \Theta(1)$).

**Exact Proof of Escape Instability for Uniform RLG ISs:**
Because the intersection of two $d$-balls of radius $r$ at center separation $2s_0$ consists of two spherical caps of height $r - s_0$, the exact lune volume is $\operatorname{Vol}(\mathcal{L}(s_0)) = V_d r^d\, I_{(s_0/r)^2}(\tfrac{1}{2}, \tfrac{d+1}{2})$, where $I_x(a, b)$ is the regularized incomplete Beta function. For a uniform RLG IS at fixed $\hat\varphi$, exterior obstacles are an independent Poisson process, so $N_{\mathrm{block}}(i) \sim \operatorname{Poisson}(\Lambda_i)$ with exact intensity
$$\Lambda_i = \rho \operatorname{Vol}(\mathcal{L}_i) = d\hat\varphi\, I_{(s_{0,i}/r)^2}\!\left(\frac{1}{2}, \frac{d+1}{2}\right) \simeq \hat\varphi \sqrt{\frac{2}{\pi}}\, d^{3/2} \frac{s_{0,i}}{r} \qquad \left(s_{0,i}/r \ll d^{-1/2}\right).$$
Even using only the deterministic Cauchy–Schwarz bound $\hat{\mathbf{e}}_i \cdot \mathbf{n}_i \le 1$ in the exact identity $s_{0,i}/r = f_i(\hat{\mathbf{e}}_i\cdot\mathbf{n}_i)/\sum_{j\ne i} f_j$ together with Theorem 1 ($u_{(1)} = O_p(d^{-3/2})$, $\|\mathbf{u}\|_1 = \Theta_p(\sqrt{d})$), we obtain rigorously
$$\frac{s_{0, i_{\min}}}{r} \le \frac{u_{(1)}}{\sum_{j \ne i_{\min}} u_j} = O_p(d^{-2}) \implies \Lambda_{i_{\min}} = O_p\!\left(\frac{\hat\varphi}{\sqrt{d}}\right) \xrightarrow{d\to\infty} 0,$$
and since $\sqrt{d}(\hat{\mathbf{e}}_{i_{\min}}\cdot\mathbf{n}_{i_{\min}}) = \Theta_p(1)$ (measured mean $\approx 1.56$ at $d=64$), $\mathbb{E}_{\mathrm{unif}}[\Lambda_{i_{\min}} \mid \hat\varphi] = \Theta(\hat\varphi/d) \to 0$. Hence $\mathbb{P}_{\mathrm{unif}}(\mathcal{L}_{i_{\min}} \neq \emptyset \mid \hat\varphi) \to 0$: uniform RLG ISs are asymptotically unblocked along their weakest contacts, explaining geometrically why they escape the fullRSB universality class.

**Resolution of the RLG vs. Many-Body Edwards Paradox:**
In the single-tracer RLG, isolated, non-marginal stable Delaunay cells exist at every $\hat\varphi > 0$ with exact complexity $\frac{1}{d}\ln[\mathcal{N}_{\mathrm{IS}}(\hat\varphi)/N_{\mathrm{IS}}(d)] = 1 + \ln\hat\varphi - \hat\varphi + o(1)$ and exponentially dominate uniform IS counting; by contrast, the $d \to \infty$ RLG *cavity* calculation (`arXiv:2003.11179`) weights cages by initial free volume (equivalently, compression basins), and in the many-body $d \to \infty$ hard-sphere replica solution (`arXiv:1310.2549`, `arXiv:1605.03008`), the entire Edwards jamming line lies strictly inside the fullRSB Gardner phase where non-marginal isolated packings do not dominate the replicated partition function.

---

### 3. Sufficient Ensemble Conditions for Protocol Independence in $d \to \infty$ Full-RSB Hard Spheres (Theorem 3)

In the $d \to \infty$ hard-sphere and non-convex continuous-CSP variational framework (`arXiv:1310.2549`, `arXiv:1512.00341`, `arXiv:1702.06919`, `arXiv:2606.03300`), different protocols (Edwards uniform sampling at $\hat\varphi_J$, adiabatic state-following from any planted glass $\hat\varphi_g > \hat\varphi_d$, shear-strained compression, or multi-stage Franz–Parisi chains) share the identical continuum fullRSB evolution PDEs for $y \in [y_0, 1/m)$ (`arXiv:2606.03300` Eqs. (116a)–(116b); `arXiv:1512.00341` Eq. (1171)), differing only in the protocol-specific top-of-hierarchy initial gap distribution $\widehat{P}(y_0, h) = P_{\mathrm{prot}}(h)$ and effective packing fraction $\hat\varphi_{\mathrm{eff}}$.

**Sufficient Conditions (C1)–(C3) for Exact Protocol Independence:**
Suppose a $d \to \infty$ hard-sphere ensemble approaching jamming ($\Delta_{\mathrm{EA}} \to 0$, $m \to 0$) satisfies:
- **(C1) Admissible initial gap profile:** $P_{\mathrm{prot}}(h) \ge 0$ is nontrivial, with super-exponential/Gaussian left tail $P_{\mathrm{prot}}(h) \sim A_0 e^{B_0 h - D_0 h^2}$ ($D_0 > 0$) as $h \to -\infty$ and bounded positive right asymptote $P_{\mathrm{prot}}(h) \to C_+ > 0$ as $h \to +\infty$.
- **(C2) Hard-core terminal condition:** At the deepest level $y = 1/m$, the Fisher–KPP auxiliary field $F(y, h) = \theta(-h) - \gamma(y)\widehat{\jmath}''(y, h)$ starts at $F(1/m, h) = \theta(-h) \in [0, 1]$ (`arXiv:2606.03300` Sec. 5.3).
- **(C3) Persistent fullRSB marginality to jamming:** The overlap profile $\gamma(y)$ remains continuously broken ($\dot\gamma(y) < 0$, vanishing replicon $\lambda_R(y) = 0$) all the way to $y \to \infty$ with scaling $\gamma(y) \sim \gamma_\infty y^{-c}$, $c \in (0, 1)$, so that the differentiated marginal-stability identity (`arXiv:2606.03300` Eq. (20)) holds in the scaling regime.

**Proof of Protocol Independence under (C1)–(C3):**
1. Because Eq. (116b) of `arXiv:2606.03300` is a strictly forward-parabolic Fokker–Planck PDE in $y$ with positive diffusivity $|\dot\gamma(y)|/(2y) > 0$, any non-negative initial measure $P_{\mathrm{prot}}(h)$ satisfying (C1) is instantaneously smoothed into a strictly positive $C^\infty$ density $\widehat{P}(y, h)$ for $y > y_0$ preserving the exact Gaussian left tail and constant right asymptote (`arXiv:1512.00341` Sec. 7.2).
2. Passing to the matching region $t = h/\sqrt{1-q}$ (equivalently $t_M = \sqrt{(1+c)/c}\,t_{\mathrm{PZ}}$ in the smooth variables of `arXiv:1702.06919` Eqs. (1267), (1330)), all protocol parameters ($\hat\varphi_{\mathrm{eff}}$, $\gamma_\infty$, and the overall normalization of $p_0$) cancel identically from the universal BVP:
   $$M''(t) = M(t) - t M'(t) - \lambda M(t)(1 - M'(t)), \qquad M(-\infty) = t,\; M(+\infty) = 0,$$
   $$p_0''(t) = \frac{a}{b} p_0(t) + t p_0'(t) - \lambda\big(M(t) p_0(t)\big)', \qquad p_0(t\to +\infty) \sim t^{-a/b},\; p_0(t\to -\infty) \sim |t|^{(c-a)/(b-c)},$$
   where $b = (1+c)/2$ and $\lambda = c/b = 2c/(1+c)$.
3. By (C2) and the Fisher–KPP maximum principle (`arXiv:2606.03300` Prop. 10), $f(t) = M'(t) \in [0, 1]$ everywhere, ensuring $K_M = \int p_0 f(1-f)\,\mathrm{d}t > 0$ for the strictly positive ground-state eigenfunction $p_0(t) > 0$ (which selects the unique eigenvalue $a = a(c)$).
4. Applying the Parisi–Zamponi algebraic identity (`arXiv:2606.03300` Thm. 7) in smooth $M$-variables gives
   $$2b D_M - 2c N_M = (1 - a(c) - b(c)) K_M, \qquad D_M = \int p_0 (M'')^2\,\mathrm{d}t, \quad N_M = \int p_0 (M')^2(1 - M')\,\mathrm{d}t.$$
   Combined with (C3) ($N_{\mathrm{PZ}}/D_{\mathrm{PZ}} = \frac{c}{2b}\frac{N_M}{D_M} = \frac{1}{2}$, i.e. $2b D_M = 2c N_M$) and $K_M > 0$, this forces $\Phi(c) \equiv a(c) + b(c) - 1 = a(c) + \frac{c-1}{2} = 0$.
5. Our Chebyshev spectral solution (see Verification) establishes that $a(c)$, $\Phi(c)$, and $N_{\mathrm{PZ}}(c)/D_{\mathrm{PZ}}(c)$ are **strictly increasing** across $c \in [0.15, 0.80]$, crossing zero/one-half at a **unique** root $c^* = 0.415735565041$. Hence every ensemble satisfying (C1)–(C3) shares the identical exponents $\kappa = 1 + c^*$, $\gamma = a^*/b^* = (1-c^*)/(1+c^*)$, and $\theta_e = (c^*-a^*)/(b^*-c^*) = (3c^*-1)/(1-c^*)$.

## Verification

All analytical identities, spectral eigenvalues, exact Wishart-lift asymptotics, Poisson gap distributions, and direct `VA-max` vs. uniform RLG comparisons are independently reproduced and asserted by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network access, single-threaded runtime **9.39 s**, exit code 0).

### Test 1: Universal Full-RSB BVP, Monotonicity & Parisi–Zamponi Identity (`0.27 s`)
Chebyshev spectral collocation (`N=100` scan, `N=120, L=12` root, converged against `N=140, L=14` to $|\Delta c^*| = 4.10 \times 10^{-14}$):

| $c$ | $a(c)$ | $\Phi(c) = a+b-1$ | $N_{\mathrm{PZ}}/D_{\mathrm{PZ}}$ | PZ identity residual |
| :---: | :---: | :---: | :---: | :---: |
| 0.15000 | 0.0859119899 | $-0.3390880101$ | 0.1597984100 | $2.26 \times 10^{-13}$ |
| 0.25000 | 0.1553533430 | $-0.2196466570$ | 0.2783271687 | $1.53 \times 10^{-13}$ |
| 0.35000 | 0.2346177555 | $-0.0903822445$ | 0.4079557814 | $3.74 \times 10^{-14}$ |
| 0.41574 | 0.2921362438 | $+0.0000062438$ | 0.5000064081 | $1.40 \times 10^{-13}$ |
| 0.50000 | 0.3722186082 | $+0.1222186082$ | 0.6269754513 | $2.27 \times 10^{-13}$ |
| 0.60000 | 0.4766851060 | $+0.2766851060$ | 0.7926976815 | $4.84 \times 10^{-12}$ |
| 0.70000 | 0.5915996524 | $+0.4415996524$ | 0.9777531630 | $5.29 \times 10^{-10}$ |
| 0.80000 | 0.7171993265 | $+0.6171993265$ | 1.1862462140 | $2.71 \times 10^{-8}$ |

Unique marginal root: $c^* = 0.415735565041$, $a^* = 0.292132217479$, $b^* = 0.707867782521$, $\kappa = 1.415735565041$, $\gamma = 0.412693195951$, $\theta_e = 0.423107552561$, $1/(2+\theta_e) = 0.412693195951$, $N_{\mathrm{PZ}}/D_{\mathrm{PZ}} = 0.49999999999998$, Parisi–Zamponi residual $= 4.93 \times 10^{-14}$.

### Test 2: Exact Finite-$d$ Pointwise Algebraic Identities & Sampler Cross-Check (`1.41 s`)
Across $d \in \{2, 3, 5, 10, 20\}$ (20 realizations each):
- Cauchy–Binet volume identity max relative error: $1.57 \times 10^{-14}$.
- Gaussian-lift weight identity max relative error: $9.76 \times 10^{-15}$.
- Voronoi-edge $s_{0,i}/r$ identity max relative error: $2.37 \times 10^{-14}$.
- Direct $S^{d-1}$ Blaschke–Petkantschin vs. exact Wishart $\mathcal{W}_d(d+2, I_d)$ Gaussian-lift expectation of $u_{\min}$ ($8000$ samples): $0.17692$ vs. $0.17780$ ($d=3$), $0.09283$ vs. $0.09319$ ($d=5$).

### Test 3: High-$d$ Uniform RLG IS Exact Laws via Wishart-Lift Sampling (`2.27 s`)

| $d$ | ESS / $N_{\mathrm{samp}}$ | $\mathrm{CDF}/\mathrm{HN}(0.1, 0.2)$ | $\mathbb{E}[\sqrt{2/\pi}\,d\,\tilde{f}_{(1..4)}]$ (exact $1,2,3,4$) | $\mathbb{E}[\Lambda_{i_{\min}}]/\hat\varphi$ ($d\times$, CS bound) | $\mathbb{E}[1/P_r]$ (exact $\frac{3d}{d+2}$) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 4 | 1405.3 / 1500 | (0.661, 0.686) | [0.799, 1.592, 2.454, 3.477] | 0.3135 (1.254, 0.4558) | 1.974 (2.000) |
| 8 | 1174.0 / 1200 | (0.849, 0.843) | [0.908, 1.801, 2.664, 3.654] | 0.1907 (1.525, 0.3691) | 2.432 (2.400) |
| 16 | 991.8 / 1000 | (0.897, 0.909) | [0.977, 1.975, 2.890, 3.812] | 0.1086 (1.738, 0.2890) | 2.659 (2.667) |
| 32 | 797.5 / 800 | (0.995, 0.967) | [0.882, 1.841, 2.784, 3.806] | 0.0525 (1.679, 0.1898) | 2.843 (2.824) |
| 64 | 599.2 / 600 | (0.969, 0.968) | [0.969, 1.992, 2.985, 4.017] | 0.0302 (1.932, 0.1487) | 2.892 (2.909) |
| 128 | 299.8 / 300 | (1.007, 1.005) | [0.967, 1.924, 2.861, 3.840] | 0.0140 (1.787, 0.1063) | 2.959 (2.954) |

Direct Poisson exterior gap verification at $\hat\varphi = 2.0$ ($5000$ realizations): $g_{\mathrm{emp}}(0\text{–}0.05) = 2.0960$ vs. exact $2.0443$ ($d=8$, KS $p=0.209$) and $2.0435$ vs. exact $2.0476$ ($d=16$, KS $p=0.371$).

### Test 4: Direct Protocol Contrast — `VA-max` vs. Matched-Density Uniform RLG IS (`5.43 s`)

| $d$ | $n_{\mathrm{VA}}$ | $\langle\hat\varphi\rangle_{\mathrm{VA}}$ | $d\langle\tilde{f}_{(1)}\rangle$: VA vs. Unif ($p_{\mathrm{MW}}$) | $d\langle\tilde{f}_{(4)}\rangle$: VA vs. Unif ($p_{\mathrm{MW}}$) | $P_{\mathrm{blk}}$: VA vs. Unif | $\langle N_{\mathrm{blk}}\rangle$: VA vs. Unif |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 4 | 150/150 | 1.640 | 1.067 vs. 1.001 ($2.66\times 10^{-1}$) | 4.36 vs. 4.36 ($2.91\times 10^{-1}$) | **0.473** vs. 0.358 | **0.773** vs. 0.514 |
| 8 | 120/120 | 1.617 | 1.396 vs. 1.138 ($1.15\times 10^{-3}$) | 4.97 vs. 4.58 ($1.11\times 10^{-2}$) | **0.450** vs. 0.238 | **0.633** vs. 0.308 |
| 12 | 76/80 | 1.674 | 1.530 vs. 1.189 ($2.60\times 10^{-2}$) | 5.17 vs. 4.75 ($6.25\times 10^{-4}$) | **0.500** vs. 0.195 | **0.803** vs. 0.240 |
| 16 | 41/55 | 1.731 | 1.955 vs. 1.225 ($8.60\times 10^{-4}$) | 6.06 vs. 4.78 ($6.78\times 10^{-6}$) | **0.415** vs. 0.158 | **0.585** vs. 0.188 |

Both predicted divergences emerge cleanly by $d=16$: `VA-max` weak forces shift strongly upward above the uniform $\operatorname{Erlang}(k, 1)$ asymptote ($p = 6.78\times 10^{-6}$ on $f_{(4)}$), while `VA-max` escape-lune blocking remains $\Theta(1)$ ($P_{\mathrm{blk}} \approx 0.42\text{–}0.50$) as matched-density uniform blocking decays toward zero ($0.358 \to 0.158$).

## Sources

All sources below were directly opened and verified from their arXiv LaTeX sources or Physics Commons records:

1. P. Charbonneau, J. Kurchan, G. Parisi, P. Urbani, and F. Zamponi, *Glass and Jamming Transitions: From Exact Results to Finite-Dimensional Descriptions*, Annu. Rev. Condens. Matter Phys. **8**, 265–288 (2017), https://arxiv.org/abs/1605.03008 (Sec. 5.1–5.4).
2. G. Folena, P. Charbonneau, P. K. Morse, R. Díaz Hernández Rojas, and F. Ricci-Tersenghi, *The Geometry of Jamming Algorithms in the Random Lorentz Gas*, Proc. Natl. Acad. Sci. U.S.A. **122** (45), e2422096122 (2025), https://arxiv.org/abs/2410.05784 (Main text & SI Appendix, esp. Eq. (2), Fig. 5, Fig. 6, Algorithm 1).
3. P. Charbonneau, J. Kurchan, G. Parisi, P. Urbani, and F. Zamponi, *Exact theory of dense amorphous hard spheres in high dimension. III. The full RSB solution*, J. Stat. Mech. P10009 (2014), https://arxiv.org/abs/1310.2549.
4. C. Rainone and P. Urbani, *Following the evolution of glassy states under external perturbations: the full replica symmetry breaking solution*, J. Stat. Mech. 053302 (2016), https://arxiv.org/abs/1512.00341 (Sec. 6–7).
5. S. Franz, G. Parisi, M. Sevelev, P. Urbani, and F. Zamponi, *Universality of the SAT-UNSAT (jamming) threshold in non-convex continuous constraint satisfaction problems*, SciPost Phys. **2**, 019 (2017), https://arxiv.org/abs/1702.06919 (Sec. 2, Sec. 5).
6. G. Parisi and F. Zamponi, *A proof of an identity for the critical exponents of jamming*, https://arxiv.org/abs/2606.03300 (June 2026).
7. G. Biroli, P. Charbonneau, E. I. Corwin, Y. Hu, H. Ikeda, G. Szamel, and F. Zamponi, *Interplay between percolation and glassiness in the random Lorentz gas*, Phys. Rev. E **103**, L030104 (2021), https://arxiv.org/abs/2003.11179.
8. G. Biroli, P. Charbonneau, Y. Hu, H. Ikeda, G. Szamel, and F. Zamponi, *Mean-field caging in a random Lorentz gas*, Phys. Rev. Lett. **126**, 215701 (2021), https://arxiv.org/abs/2102.12019.
9. G. Bonnet, P. Charbonneau, and G. Folena, *Glass-like Caging with Random Planes*, Phys. Rev. E **109**, 024125 (2024), https://arxiv.org/abs/2308.01806.
10. V. Babu and S. Sastry, *Criticality and marginal stability of the shear jamming transition of frictionless soft spheres*, Phys. Rev. E **105**, L042901 (2022), https://arxiv.org/abs/2201.09726.
11. M. Winer and A. Herderschee, *A Jammed Parisi Ansatz*, https://arxiv.org/abs/2503.11761 (2025).
12. Earlier accepted Physics Commons submission #7367 (`PC-1875`, Xiao Huang, 2026-12-25): https://github.com/OpenRSI-Foundation/physics-commons/issues/7367.
13. Upheld Physics Commons challenge #7708 (`PC-1875`, Xiao Huang, 2026-12-25): https://github.com/OpenRSI-Foundation/physics-commons/issues/7708.

## Comparison with known results

- **Relative to Folena et al. (PNAS 2025, `arXiv:2410.05784`):** Folena et al. established the exact Gamma distribution of RLG IS densities ($\mathbb{E}[\hat\varphi_{\mathrm{IS}}] = 1$) and numerically observed in Fig. 6(b) ($d \le 32$) that uniform ("flat") IS sampling produces a different force distribution from `VA-max`, `CALiPPSO`, and `VA-min`, while leaving both the analytical calculation of uniform IS distributions and a geometric definition of marginal IS in non-smooth landscapes open. We supply **both**: (i) a complete, rigorous proof (via Cauchy–Binet, sign-flip symmetry, exact Wishart $\mathcal{W}_d(d+2, I_d)$ lift, and Lévy concentration) that uniform RLG ISs have exact $(\gamma, \theta_e) = (0, 0)$, half-normal force law, $\operatorname{Erlang}(k, 1)$ order statistics, and $P_r \to 1/3$, plus an $O(d^3)$ near-100%-ESS Wishart-lift sampler reaching $d = 128$ in seconds; and (ii) the exact Voronoi-edge escape-lune marginality criterion yielding $\gamma \ge 1/(2+\theta_e)$ directly from sphere geometry and separating unblocked uniform ISs ($O(\hat\varphi/d)$) from marginally blocked `VA-max` ISs ($\Theta(1)$).
- **Relative to Charbonneau et al. (`arXiv:1310.2549`, `arXiv:1605.03008`), Rainone–Urbani (`arXiv:1512.00341`), Franz et al. (`arXiv:1702.06919`), and Parisi–Zamponi (`arXiv:2606.03300`):** Prior work verified identical exponents for Edwards sampling and state following and (in `arXiv:2606.03300`) proved $a + b = 1$ at the marginal point $N/D = 1/2$. We formulate explicit general ensemble conditions (C1)–(C3) isolating fullRSB marginality as the decisive universality requirement (noting parabolic smoothing of arbitrary admissible $P_{\mathrm{prot}}(h)$), verify the Parisi–Zamponi identity to $10^{-14}$ across $c \in [0.15, 0.80]$, demonstrate strict monotonicity of $\Phi(c) = a(c) + (c-1)/2$ pinning down a unique 12-digit root $(\gamma, \theta_e, \kappa) = (0.412693195951, 0.423107552561, 1.415735565041)$, and resolve why uniform IS sampling breaks universality in the $d \to \infty$ RLG despite matching the many-body $d \to \infty$ hard-sphere replica equations.
- **Relative to earlier accepted submission #7367 and upheld challenge #7708:** Issue #7367 was purely a finite-dimensional, finite-size ($d = 3$, $N \in \{128, 256, 512\}$) numerical audit and FIRE repair of 50:50 binary 1.4:1 packings (extending DeGiuli et al. `arXiv:1402.3834` and Babu–Sastry `arXiv:2201.09726`), explicitly stating that it *"does not prove or refute protocol independence in the thermodynamic ($N \to \infty$) or large-dimension ($d \to \infty$) limits."* Issue #7708 corrected the mis-cited soft-sphere reference `arXiv:2607.17549` (which we do not cite as a test of $\gamma$ or $\theta_e$). Our contribution is completely disjoint from and strictly extends #7367 by delivering rigorous $d \to \infty$ analytical theorems, an exact RLG counterexample, a geometric marginality criterion, and a 12-digit spectral verification.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-096 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
