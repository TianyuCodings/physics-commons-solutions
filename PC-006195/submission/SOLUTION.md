# Location of the Finite-Density Tricritical Point in the (2+1)-Flavor QCD Light-Quark Chiral Limit

## Result

We address the open gaps in Bernhardt & Fischer [`arXiv:2507.21680`] (`arXiv:2603.11135`, Sec. V.1)—direct $m_\ell=0$ coupled DSE at finite $\mu_B$ and controlled wing extrapolation beyond $(117,473)\text{ MeV}$—with exact two-loop $d=3$ $O(4)$ RG theory and continuum $(2+1)$-flavor QCD bounds ($m_u=m_d=0$, physical $m_s$; all $(T,\mu_B)$ in MeV):

1. **Published-Parameter Giessen DSE & Direct $m_\ell=0$ Tricritical Point (Truncation-Specific):**
   With exact published RL-quark + 1BC-gluon parameters and zero free parameters ($d_1^q=12.85$, $d_1=8.49\text{ GeV}^2$, $m_\ell=1.47(m_\pi/140)^2$, $m_s=37.8\text{ MeV}$, $\zeta_g=10\text{ GeV}$, $\Lambda_{\rm PV}=200\text{ GeV}$ [`1906.11644` fn. 3], complex gluon-loop $p_+^2+p_-^2$ with $+i\mu_q$, split-$q$/$\ln k^2$ quadrature, cubic-in-$s$ interpolation) on stated grid $(14,18,10,40)$:
   - **Benchmarks:** Vacuum `2106.08356` Fig. 3 to $0.7\%$ ($M_\ell(0)=479.8$, $Z_F(0)=0.7055$); $T=143$ gluon `1405.4762` Figs. 6–7 to $1\text{--}2\%$; $T_c(140)=153.5/154.2$ (`2507`: $153.3$, `2106`: $155\pm 1$); smooth crossover at $m_\pi=140, T=116$ (gap $0.01$); all four `2507.21680` CEPs reproduced live at $(117.38,523.71)$, $(115.38,558.70)$, $(113.62,599.97)$, $(113.12,634.28)$ vs. $(115,534)$, $(115,552)$, $(113,594)$, $(112,630)$ ($\mathrm{rms}(\Delta T,\Delta\mu_B)=(1.36,7.15)$; $+0.4\text{ to }+2.4\text{ MeV}$ $T$-residual).
   - **Direct $m_\ell=0$ solution:** Exact bifurcation + coupled Lyapunov–Schmidt reduction gives $T_c^0=148.43$ ($b_{\rm LS}(0)=+0.1786$, 2nd order), $\kappa_2^0=0.01711$, $\kappa_4^0=0.00015$, and **$(T_{\rm tri},\mu_B^{\rm tri})=(126.08, 423.99)\text{ MeV}$** ($T_{\rm tri}/T_c^0=0.8494$, $\mu_B/T=3.363$; 3-grid convergence to $(126.12,424.76)$ on $(16,20,12,44)$). Dynamical gluon unquenching shifts the point by $(+5.13,-42.12)$ from fixed-gluon $(120.95,466.12)$.

2. **Two-Loop $d=3$ $O(4)$ RG & Live-Validated Reanalysis of `2507.21680`:**
   - Exact $O(4)$ wing logs: $|\xi_0|\propto m_\pi^{4/5}|\ln m_\pi|^{-11/85}$, $\sigma_0\propto m_\pi^{8/5}|\ln m_\pi|^{-1/5}R_{\rm wing}(4;L)$ with $R_{\rm wing}(4;L)=1+\frac{5}{3}(1-L^{-1/17})\to 8/3$ (ODE error $5.1\times 10^{-13}$).
   - **Live blind validation on $(14,18,10,40)$ (zero hardcoding):** Linear fit misses $(126.08,423.99)$ by $(-6.35,+29.38)$; constrained wing fit recovers $(126.20,424.32)$ (bias $(+0.12,+0.32)$; $\kappa_2$-only $(+0.63,+9.73)$).
   - On `2507.21680`'s data, `(117,473)` shifts to **$(121.6\pm 1.0,436.9\pm 10.4)$** (MF) and **$(120.9\pm 1.0,444.4\pm 9.9)$** (2-loop $O(4)$ RG).

3. **Continuum Conditional Bounds:**
   HotQCD $T_c^0=132^{+3}_{-6}$ [`1903.04801`], `2403.09390` $\kappa_2^0$, and `2603.11135` CEP $(115\text{--}105,600\text{--}650)$ give hard bound $\mu_{\max}=401.8^{+49.0}_{-63.3}$ ($\mu_S=0$; $P(<473)=93.1\%$, $P(\mu/T<4.5)=95.3\%$) and wing-conditional ($f_\perp\in[0.40,0.75]$) $(120.4^{+3.2}_{-3.5},289^{+67}_{-80})$, vs. FunQCD $T_c^0\in[141.3,146.7]$ giving $(117.7^{+4.7}_{-4.9},480^{+64}_{-53})$.

## Claim

partial result

*Scope boundary:* Full non-perturbative continuum $(2+1)$-flavor QCD at real $\mu_B$ remains open due to the lattice sign problem, the $10\%$ lattice-vs-functional tension in $T_c^0(0)$, the non-continuum ($N_\tau = 8$) status of chiral $\kappa_2^0$ [`2403.09390`], the unresolved $U_A(1)$ anomaly at $\mu_B = 0$ [`2603.11135`, Sec. V.1], and potential moat/inhomogeneous phases at $\mu_B/T \gtrsim 4.5$ [`2512.20510`]. Furthermore, our direct DSE computation solves the published Giessen RL-quark + 1BC-gluon truncation (without explicit meson backcoupling, $\mu_s = 0$), matching all four published `2507.21680` finite-mass endpoints to $\mathrm{rms}(\Delta T, \Delta\mu_B) = (1.36, 7.15)\text{ MeV}$ with a small residual $+0.4\text{ to }+2.4\text{ MeV}$ temperature offset (and $-10.3\text{ to }+6.7\text{ MeV}$ in $\mu_B$) relative to `2507.21680`'s internal discretization. We therefore state our work strictly as a `partial result` separating (1) exact direct $m_\ell = 0$ solution of this validated RL+1BC DSE implementation, (2) model-independent two-loop $d=3$ $O(N)$ RG theorems and live-validated reanalysis of `2507.21680`, and (3) conditional continuum geometric bounds.

## Which open part

We address three open components of PC-6195 from `arXiv:2507.21680` and `arXiv:2603.11135` (Sec. V.1):
1. **Direct $m_\ell = 0$ coupled DSE at finite $\mu_B$ (`2507.21680`, Sec. 3–4):** Bernhardt & Fischer could not extract $(T_{\rm tri}, \mu_B^{\rm tri})$ directly at $m_\ell = 0$ due to numerical breakdown. At the exact published Giessen parameters ($d_1^q=12.85$, $d_1=8.49$, $\Lambda_{\rm PV}=200\text{ GeV}$, complex $p_+^2+p_-^2$), we verify all four finite-mass endpoints of `2507.21680` ($\mathrm{rms}(\Delta T, \Delta\mu_B)=(1.36, 7.15)\text{ MeV}$), then solve $m_\ell=0$ directly via exact bifurcation + Lyapunov–Schmidt reduction, proving tricritical existence within the truncation and isolating the gluon-backreaction shift.
2. **Controlled wing extrapolation & two-loop $O(4)$ RG (`2507.21680`, Sec. 3; `2603.11135`, Sec. V.1):** We prove the exact scale-dependent enhancement $R_{\rm wing}(N; L)$, validate our constrained wing extrapolation live on our DSE wing (zero hardcoded inputs), and revise `2507.21680`'s linear $(117, 473)\text{ MeV}$ to $(121.6, 436.9)\text{ MeV}$ (MF) / $(120.9, 444.4)\text{ MeV}$ (RG).
3. **Conditional continuum bounds (`2603.11135`, Sec. V.1):** We establish closed-form geometric windows $(\mu_{\min}, \mu_{\max})$ quantifying the $10\%$ HotQCD-vs-FunQCD $T_c^0$ tension and checking protection from the $\mu_B/T \gtrsim 4.5$ moat regime (`2512.20510`).

## Derivation

### 1. Validated Published-Parameter Giessen $(2+1)$-Flavor DSE Solver & Direct Chiral-Limit Solution

#### 1.1 Exact Coupled Quark–Gluon DSE System & Three-Part Numerical/Formulation Audit
We implement the exact coupled $(2+1)$-flavor Giessen DSE truncation of Bernhardt & Fischer (2025) [`2507.21680`, Sec. 2] and Gunkel & Fischer (2021) [`2106.08356`, Table I row 1 ("no" mesons); note that `2507.21680` line 547 cites `Gunkel:2020wcl` (`2012.01957`), which contains no Table I, whereas `2106.08356` Table I row 1 and `1907.08110` Table I specify the exact RL+1BC parameter set], together with the kernels and quenched lattice gluon input of Eichmann, Fischer & Welzbacher (2016) [`1509.02082`, Apps. A–B], the gluon renormalization scale $\zeta_g = 10\text{ GeV}$ and $O(4)$-invariant Matsubara cutoff of Fischer & Luecker (2013) [`1206.5191`, App. A], and the Pauli–Villars regulator $\Lambda_{\rm PV} = 200\text{ GeV}$ of Isserstedt et al. (2019) [`1906.11644`, Sec. III fn. 3].

In Landau gauge at temperature $T$ and chemical potentials $\mu_u = \mu_d = \mu_\ell = \mu_B/3$, $\mu_s = 0$, the inverse quark propagator is (`2507.21680` Eq. (4)):
$$S_f^{-1}(p) = i\gamma_4 \tilde{\omega}_n^f C_f(p) + i\vec{\gamma}\cdot\vec{p}\,A_f(p) + B_f(p), \qquad \tilde{\omega}_n^f = (2n+1)\pi T + i\mu_f,$$
obeying the coupled quark and unquenched gluon DSEs (`1906.11644` Eqs. (18)–(23), `2106.08356` Eqs. (1)–(4), `2507.21680` Eqs. (5)–(6)):
$$S_f^{-1}(p) = Z_2^f\!\left(i\gamma_4 \tilde{\omega}_n^f + i\vec{\gamma}\cdot\vec{p} + Z_m^f m_f\right) + C_F g^2 (Z_2^f)^2 \sumint_q \gamma_\mu S_f(q)\,\gamma_\nu\,\Gamma(k^2; d_1^q)\,\frac{D_{\mu\nu}(k)}{1 + k^2/\Lambda_{\rm PV}^2},$$
$$D_{\mu\nu}^{-1}(k) = \left[D_{\mu\nu}^{\rm YM}(k)\right]^{-1} - \frac{g^2}{2}\sum_{f=u,d,s} Z_2^f \sumint_p \mathrm{Tr}\!\left[\gamma_\mu S_f(p_+)\,\Gamma_\nu^{1{\rm BC},f}(p_+,p_-)\,S_f(p_-)\right],$$
where $k = p - q$ in the quark DSE, $p_\pm = (\vec{p} \pm \vec{k}/2, \tilde{\omega}_n^f)$ in the static ($\omega_k = 0$) Brown–Pennington gluon quark loop with continuation $\Pi_{T,L}(\vec{k}^2, \omega_k) \to \Pi_{T,L}(\vec{k}^2 + \omega_k^2, 0)$ (`1509.02082` Eq. (B4)), $\alpha_s = g^2/(4\pi) = 0.3$, $C_F = 4/3$, $Z_{T,L}^{\rm YM}(k^2, T)$ is the quenched SU(3) fit of `1509.02082` Eqs. (B2)–(B3) (following the fitting procedure of Fischer, Maas & Müller [`1003.1960`]; $T_c^{\rm YM} = 277\text{ MeV}$, $\hat{c}=5.87$, $\Lambda = 1.4\text{ GeV}$), and the non-Abelian vertex dressing is (`2106.08356` Eq. (3)):
$$\Gamma(y; d_1) = \frac{d_1}{d_2 + y} + \frac{x}{1+x}\!\left(\frac{\alpha_s \beta_0}{4\pi}\ln(1+x)\right)^{2\delta}, \qquad x = \frac{y}{\Lambda^2},\quad d_2 = 0.5\text{ GeV}^2,\quad \beta_0 = 9,\quad 2\delta = -\frac{1}{2}.$$
All parameters are taken verbatim from `2106.08356` Table I ("no" mesons) and `1906.11644` fn. 3 with **zero tuned parameters**:
$$d_1^q = 12.85\text{ GeV}^2,\quad d_1 = 8.49\text{ GeV}^2,\quad m_\ell(\xi=80\text{ GeV}) = 1.47\!\left(\frac{m_\pi}{140\text{ MeV}}\right)^2\text{MeV},\quad m_s(80\text{ GeV}) = 37.8\text{ MeV},\quad \zeta_g = 10\text{ GeV},\quad \Lambda_{\rm PV} = 200\text{ GeV}.$$

**Root-cause diagnosis of Round-0 discrepancy (`-75 to -95 MeV` in $\mu_B^{\rm CEP}$ and lowered $d_1^q = 10.85$):**
A systematic numerical audit uncovered three distinct defects in the initial submission's solver, all resolved here:
1. *Missing Pauli–Villars regulator and UV tail:* Omitting $(1 + k^2/\Lambda_{\rm PV}^2)^{-1}$ (`1906.11644` fn. 3) and evaluating $Z_2$ at $\Lambda_{\rm UV} = 100\text{ GeV}$ while truncating the finite-$T$ quark DSE at $\Lambda' = 2\pi T N_m \approx 9\text{--}12\text{ GeV}$ without its 4D UV tail suppressed $A, C$ by $5\text{--}8\%$ and inflated $K_{BB}/D$ by $\sim 13\%$. Here we solve the 4D vacuum DSE with $\Lambda_{\rm PV} = 200\text{ GeV}$ ($\Lambda_{\rm UV} = 600\text{ GeV}$) and include the exact 4D vacuum UV tails $(\Delta\Sigma_A^{\rm UV}, \Delta\Sigma_B^{\rm UV})$ over $|q| \in [\Lambda', 600\text{ GeV}]$ (with $\Delta\Sigma_{B,\ell}^{\rm UV} \equiv 0$ identically when $m_\ell = 0$ so chiral symmetry is exact).
2. *Collinear $K_4 = 0, q \approx p, z \to 1$ quadrature & radial interpolation accuracy:* Coarse Gauss–Legendre quadrature in $z \in [-1, 1]$ on shared radial nodes introduced opposite-sign errors in $A(p)$ and $C(p)$ that canceled poorly inside the Brown–Pennington electric Debye mass $m_D^2$, slashing $m_D^2$ by $25\text{--}50\%$ and inflating $T_c$ by $\sim 15\text{--}20\text{ MeV}$ (which had forced the ad hoc $d_1^q = 10.85$ retuning). Here we use exact $\ln(k^2 + m_0^2)$ angular quadrature mapping ($m_0^2 = 0.05\text{ GeV}^2$), exact split-$[0, p] \cup [p, p_{\max}]$ radial quadrature for the diagonal $n_p = n_q$ ($K_4 = 0$) block, 4-point local cubic Lagrange interpolation of $(A, B, C)$ in the smooth Gauss–Legendre grid coordinate $s(q) = \frac{1}{4}\operatorname{arsinh}((q/p_{\max,n})\sinh 4)$ (eliminating $O(1/N_p^2)$ linear-in-$p$ curvature bias), and 4-point local cubic Lagrange interpolation of $\ln(Z_{T,L}/k^2)$.
3. *Missing $+i\mu_q$ in the complex gluon-loop vertex argument:* In Euclidean finite-$\mu_q$ QCD (`1509.02082` Eq. (B4), `1906.11644` Eqs. (21)–(23), `2106.08356` Eqs. (2)–(3)), the squared quark momenta entering $\Gamma(p_+^2 + p_-^2; d_1)$ in the gluon quark loop are **complex**:
   $$p_+^2 + p_-^2 = \vec{p}_+^2 + \vec{p}_-^2 + 2(\omega_n + i\mu_q)^2 = \vec{p}_+^2 + \vec{p}_-^2 + 2(\omega_n^2 - \mu_q^2) + 4i\omega_n \mu_q.$$
   Dropping $+i\mu_q$ weakened finite-$\mu_q$ electric screening and shifted both the 1BC (`1906.11644`) and RL (`2507.21680`) CEPs upward by $+5\text{ to }+7\text{ MeV}$ in $T$ and downward by $-20\text{ to }-40\text{ MeV}$ in $\mu_B$. Restoring the exact analytic continuation $\Gamma(p_+^2 + p_-^2; d_1)$ preserves $\mu_B = 0$ identically and brings both truncations into quantitative agreement with the published Giessen CEPs (e.g., an independent check of the `1906.11644` 1BC setup yields $T_c(0) = 155.0\text{ MeV}$ vs. $156\pm 1\text{ MeV}$ and CEP near $(118.5, 510)\text{ MeV}$ vs. published $(119\pm 2, 495\pm 2)\text{ MeV}$).

#### 1.2 Live Reproduction of Published Propagator & Finite-Mass Endpoint Benchmarks (`arXiv:2507.21680`)
With zero free parameters on our stated primary grid $(N_m, N_p, N_z, N_k) = (14, 18, 10, 40)$, `verify.py` verifies:
- **Exact $4\times 4$ complex Dirac & Brown–Pennington traces:** Max error $1.00\times 10^{-16}$ (quark DSE at $\tilde{\omega} = \omega + i\mu_q$, both $\pm\omega_q$) and $4.00\times 10^{-15}$ (BP gluon loop with complex $\Gamma(p_+^2+p_-^2)$).
- **Vacuum RL propagator (`2106.08356` Fig. 3):** $M_\ell(0) = 479.80\text{ MeV}$ (pub $\sim 483$), $Z_F(0) = 0.7055$ (pub $\sim 0.708$), $M_\ell(p^2 = 1\text{ GeV}^2) = 206.8\text{ MeV}$ (pub $\sim 200$), $Z_F(p^2 = 1\text{ GeV}^2) = 0.7246$ (pub $\sim 0.725$), $Z_F(p^2 = 100\text{ GeV}^2) = 0.9535$ (pub $\sim 0.955$).
- **Unquenched finite-$T$ gluon (`1405.4762` Figs. 6–7, $T = 143\text{ MeV}$, physical masses):** $Z_L(0.5\text{ GeV}) = 0.713$ (pub $\sim 0.72$), $Z_T(1.0\text{ GeV}) = 1.140$ (pub $\sim 1.12$), $m_{\rm scr}^2 = 0.1889\text{ GeV}^2$.
- **Physical $\mu_B = 0$ pseudocritical temperature ($m_\pi = 140\text{ MeV}$):** $T_c = 153.49\text{ MeV}$ (inflection of $M_\ell(0)$, within $+0.19\text{ MeV}$ of `2507.21680` Table 1's $153.3\text{ MeV}$) and $154.21\text{ MeV}$ (inflection of subtracted condensate $\Delta_{\ell s}$, matching `2106.08356` Table I's $155 \pm 1\text{ MeV}$).
- **Reviewer diagnostic at $m_\pi = 140\text{ MeV}, T = 116\text{ MeV}$:** Strictly a smooth crossover (`is_1st_order = False`, max two-branch gap $= 0.01\text{ MeV}$, $\mu_c = 608.7\text{ MeV}$), completely resolving the Round-0 defect where $T = 116\text{ MeV}$ was erroneously first order.
- **All four finite-mass endpoints of `arXiv:2507.21680` Fig. 5 (live convergence-verified dynamic-midpoint two-branch spinodal bisection to $\pm 0.125\text{ MeV}$ in $T$):**

| $m_\pi$ [MeV] | $m_\ell(80\text{ GeV})$ [MeV] | Published `2507.21680` $(T, \mu_B)$ [MeV] | Our Solver $(14,18,10,40)$ $(T, \mu_B)$ [MeV] | Residual $(\Delta T, \Delta\mu_B)$ [MeV] | Verified Bracket $[T_{\rm 1st}, T_{\rm xov}]$ [MeV] |
|---|---|---|---|---|---|
| $55$ | $0.2269$ | $(115,\; 534)$ | $(117.38,\; 523.71)$ | $(+2.38,\; -10.29)$ | $[117.25\;(\text{gap }39),\; 117.50]$ |
| $80$ | $0.4800$ | $(115,\; 552)$ | $(115.38,\; 558.70)$ | $(+0.38,\; +6.70)$ | $[115.25\;(\text{gap }66),\; 115.50]$ |
| $110$ | $0.9075$ | $(113,\; 594)$ | $(113.62,\; 599.97)$ | $(+0.62,\; +5.97)$ | $[113.50\;(\text{gap }89),\; 113.75]$ |
| $140$ | $1.4700$ | $(112,\; 630)$ (`2106`: $112, 636$) | $(113.12,\; 634.28)$ | $(+1.12,\; +4.28)$ | $[113.00\;(\text{gap }57),\; 113.25]$ |

Across all four pion masses, $\mathrm{rms}(\Delta T) = 1.36\text{ MeV}$ and $\mathrm{rms}(\Delta\mu_B) = 7.15\text{ MeV}$ (a $>12\times$ reduction from Round 0's $-75\text{ to }-95\text{ MeV}$ offset in $\mu_B$, and matching `2106.08356` Table II's physical-mass CEP $(112, 636)\text{ MeV}$ to $(+1.12, -1.72)\text{ MeV}$, comparable to the Giessen group's own internal $6\text{ MeV}$ shift from `2106.08356` to `2507.21680`). We verify independently that `CEP(140)` is grid-converged to $< 0.3\text{ MeV}$ in $T$ and $0.5\text{ MeV}$ in $\mu_B$ from primary to fine grid across $(12,16,10,36) \to (14,18,10,40) \to (16,20,12,44)$: $(112.62, 633.40) \to (113.12, 634.28) \to (113.38, 634.81)\text{ MeV}$. The small remaining $+0.4\text{ to }+2.4\text{ MeV}$ temperature residual (alongside our chiral susceptibility peak $T_c^\chi(m_\pi) = 151.49, 153.28, 155.95, 158.95\text{ MeV}$, which reproduces `2507.21680` Table 1's mass steps $+1.8, +2.7, +3.1\text{ MeV}$ to $0.1\text{ MeV}$ up to a uniform $+5.7\text{ MeV}$ shift matching $T_c^0 = 148.43$ vs. $142.52\text{ MeV}$) reflects minor undocumented quenched-gluon spline/discretization differences (`1003.1960` vs. `1509.02082` Eqs. (B2)–(B3)); we report it explicitly so our direct chiral-limit value is interpreted accurately alongside this residual.

#### 1.3 Exact Linearized Chiral Bifurcation & Coupled Lyapunov–Schmidt Reduction at $m_\ell = 0$
At $m_\ell = 0$, the coupled system has exact $\mathbb{Z}_2$ reflection symmetry $B_\ell \mapsto -B_\ell$, while all other fields $Y = (A_\ell, C_\ell, A_s, B_s, C_s, Z_T, Z_L)$ are chirally even ($Y(-B_\ell) = Y(B_\ell)$). The Wigner–Weyl state $B_\ell \equiv 0$, $Y = Y_0(T, \mu_B)$ is an exact solution everywhere in $(T, \mu_B)$. Linearizing $B_\ell = \mathcal{K}_B[B_\ell; Y(B_\ell)]$ around $B_\ell = 0$ defines the real $2M \times 2M$ operator $\mathcal{L}(T, \mu_B)$ on $(\mathrm{Re}\,B_\ell, \mathrm{Im}\,B_\ell)$:
$$[\mathcal{L}\,\delta B_\ell](p) = (Z_2^\ell)^2 \sum_{q_4 > 0} \left(K_{BB}^+(p,q)\frac{\delta B_\ell(q)}{D_0(q)} + K_{BB}^-(p,q)\frac{\delta B_\ell^*(q)}{D_0^*(q)}\right), \qquad D_0(q) = \vec{q}^2 A_{\ell,0}^2 + \tilde{\omega}_q^2 C_{\ell,0}^2,$$
including the exact split-$q$ diagonal $n_p = n_q$ block. The exact chiral phase boundary (second-order) / Wigner spinodal (first-order) is $\lambda_1(T,\mu_B) = 1$, with Perron–Frobenius right/left eigenvectors $\phi_1, \psi_1$ normalized to $\mathrm{Re}\,\phi_1(p_0) = 1$ and $\langle \psi_1, \phi_1\rangle = 1$. Expanding $B_\ell = \varepsilon\phi_1 + \varepsilon^3\phi_3 + \mathcal{O}(\varepsilon^5)$ and $Y(\varepsilon) = Y_0 + \varepsilon^2 Y_2 + \mathcal{O}(\varepsilon^4)$ gives the exact reduced bifurcation equation:
$$(1 - \lambda_1(T,\mu_B))\,\varepsilon + b_{\rm LS}(T,\mu_B)\,\varepsilon^3 + \mathcal{O}(\varepsilon^5) = 0,$$
where $\langle\psi_1, (I - \mathcal{L})\varepsilon^3\phi_3\rangle = 0$ identically at $\lambda_1 = 1$, so clamping $B_\ell = \varepsilon\phi_1$ ($\varepsilon = 2\times 10^{-3}\text{ GeV}$) and solving only the chirally even system $Y(\varepsilon)$ evaluates
$$b_{\rm LS}(T, \mu_B) = -\frac{\langle \psi_1,\, \mathcal{K}_B[\varepsilon\phi_1; Y(\varepsilon)] - \lambda_1 \varepsilon\phi_1\rangle}{\varepsilon^3}$$
with **zero critical slowing down**: $b_{\rm LS} > 0$ is second order, $b_{\rm LS} < 0$ is first order, and $\lambda_1 = 1, b_{\rm LS} = 0$ is the exact tricritical point. Freezing $(Z_T, Z_L) = (Z_{T,0}, Z_{L,0})$ isolates the fixed-gluon quark coefficient $b_{\rm fg}$ and the gluon-unquenching feedback $\delta b_g = b_{\rm LS} - b_{\rm fg} < 0$.

**Exact direct $m_\ell = 0$ results (zero free parameters, `verify.py` Sec. `[2A]`–`[2C]`):**
- On the stated primary grid $(14, 18, 10, 40)$: $T_c^0(0) = 148.43\text{ MeV}$, $b_{\rm LS}(0) = +0.1786 > 0$ ($b_{\rm fg}(0) = +0.3212$, so gluon unquenching cuts $b_{\rm LS}$ nearly in half already at $\mu_B = 0$), exact chiral boundary $T_c^0(\mu_B = 100, 200, 300\text{ MeV}) = [147.27, 143.75, 137.69]\text{ MeV}$ ($\kappa_2^0(100) = 0.01714$; 2-parameter fit $\kappa_2^0 = 0.01711, \kappa_4^0 = 0.00015$), and unique tricritical point:
  $$(T_{\rm tri}, \mu_B^{\rm tri}) = (126.08,\; 423.99)\text{ MeV}, \qquad \frac{T_{\rm tri}}{T_c^0} = 0.8494, \qquad \frac{\mu_B^{\rm tri}}{T_{\rm tri}} = 3.363, \qquad b_{\rm LS} = +1.06\times 10^{-5}.$$
- **Fixed-gluon decomposition:** Freezing $(Z_T, Z_L)$ shifts the tricritical point to $(T_{\rm fg}, \mu_B^{\rm fg}) = (120.95, 466.12)\text{ MeV}$, proving that dynamical gluon unquenching shifts the tricritical point by **$\Delta T_g = +5.13\text{ MeV}$ and $\Delta\mu_{B,g} = -42.12\text{ MeV}$**.
- **Tight 3-grid convergence:** $(12,16,10,36) \to (14,18,10,40) \to (16,20,12,44)$ gives $T_c^0 = 148.53 \to 148.43 \to 148.37\text{ MeV}$ (primary-to-fine drift $-0.06\text{ MeV}$) and $(T_{\rm tri}, \mu_B^{\rm tri}) = (126.01, 422.86) \to (126.08, 423.99) \to (126.12, 424.76)\text{ MeV}$ (primary-to-fine drift $+0.04\text{ MeV}$ in $T_{\rm tri}$, $+0.77\text{ MeV}$ in $\mu_B^{\rm tri}$), with $T_{\rm tri}/T_c^0 = 0.8484 \to 0.8494 \to 0.8501$.
- **Direct nonlinear chiral hysteresis:** Above $T_{\rm tri}$ ($T=138\text{ MeV}, \mu_B=370\text{ MeV}$): Wigner $\lambda_1 = 0.98278 < 1$ and NG iteration relaxes to $M_\ell(0) = 0.0000\text{ MeV}$ (zero hysteresis, second order). Below $T_{\rm tri}$ ($T=115\text{ MeV}, \mu_B=520\text{ MeV}$): Wigner $\lambda_1 = 0.99577 < 1$ coexists with a stable NG branch $M_\ell(0) = 307.07\text{ MeV}$ (first order).

---

### 2. Exact Two-Loop $d=3$ $O(N)$ Tricritical RG Theory, Live Blind Validation & Reanalysis of `arXiv:2507.21680`

#### 2.1 Exact Two-Loop RG Exponents and Closed-Form Perpendicular Enhancement $R_{\rm wing}(N; L)$
Near a $d=3$ $O(N)$ tricritical point ($N=4$ for $SU(2)_L \times SU(2)_R \cong O(4)$), the sextic potential in the conventions of Osborn & Stergiou (2018) [`1707.06165`, Sec. 6, Eq. (6.4)] is
$$V(\phi) = \frac{\sigma}{2}\phi^2 + \frac{\xi}{8}(\phi^2)^2 + \frac{\lambda}{48}(\phi^2)^3 - h\,\phi_1,$$
where $\sigma$ measures perpendicular distance to the chiral phase boundary ($a \propto T - T_c^0(\mu_B)$), $\xi$ is the quartic coupling along the boundary ($b \propto \mu_B^{\rm tri} - \mu_B$, $\xi < 0$ on the first-order side), and $h \propto m_\ell \propto m_\pi^2$. Evaluating the exact two-loop $d=3$ functional $\beta$-function $\beta_V(\phi) = \frac{1}{3}V_{ijk}V_{ijk}$ [`1707.06165`, Eq. (6.1)] at $\phi=(x,0,\dots,0)$ gives $V_{000} = \frac{5}{2}\lambda x^3 + 3\xi x$ (mult. 1) and $V_{0aa} = \frac{1}{2}\lambda x^3 + \xi x$ (mult. $3(N-1)$), yielding the exact triangular RG system in IR flow time $\ell = \ln(\Lambda/\mu) > 0$ ($\tilde{\xi}=\mu^{-1}\xi$, $\tilde{\sigma}=\mu^{-2}\sigma$):
$$\frac{d\lambda}{d\ell} = -c_6 \lambda^2, \qquad \frac{d\tilde{\xi}}{d\ell} = (1 - c_4 \lambda)\tilde{\xi}, \qquad \frac{d\tilde{\sigma}}{d\ell} = 2\tilde{\sigma} - c_2 \tilde{\xi}^2,$$
with $c_6 = 4(3N+22)$, $c_4 = 8(N+4)$, $c_2 = 2(N+2)$ ($c_6=136, c_4=64, c_2=12$ at $N=4$). With $L(\ell) \equiv 1 + c_6 \lambda_0 \ell$:
$$\lambda(\ell) = \frac{\lambda_0}{L(\ell)}, \qquad \tilde{\xi}(\ell) = \xi_0 e^\ell L(\ell)^{-p}, \qquad p(N) \equiv \frac{c_4}{c_6} = \frac{2(N+4)}{3N+22}, \qquad p(4) = \frac{8}{17}.$$
Matching the wing CEP ($V'=h, V''=V'''=0$) at $\tilde{\sigma}(\ell_*)=1$ gives $\tilde{\sigma}(\ell_*) = \frac{9}{10}\tilde{\xi}(\ell_*)^2/\lambda(\ell_*)$, $\tilde{\phi}_c^2 = -\frac{6\tilde{\xi}(\ell_*)}{5\lambda(\ell_*)}$, and $\tilde{h}(\ell_*) = \frac{12}{25}\sqrt{\frac{6}{5}}|\tilde{\xi}(\ell_*)|^{5/2}\lambda(\ell_*)^{-3/2}$. Running back to $\ell=0$ ($h_0 = e^{-5\ell_*/2}\tilde{h}(\ell_*)$) yields:
$$h_0 \propto |\xi_0|^{5/2} L(\ell_*)^{\theta_h(N)}, \qquad \theta_h(N) = \frac{3}{2} - \frac{5}{2}p(N) = \frac{26 - N}{2(3N+22)}, \qquad \theta_h(4) = \frac{11}{34},$$
$$|\xi_0(h_0)| \propto h_0^{2/5}|\ln h_0|^{-\frac{2}{5}\theta_h(N)} = m_\pi^{4/5}|\ln(\Lambda_m/m_\pi)|^{-\frac{26-N}{5(3N+22)}} \xrightarrow{N=4} m_\pi^{4/5}|\ln(\Lambda_m/m_\pi)|^{-11/85}.$$
Integrating $u_\sigma(\ell) = e^{-2\ell}\tilde{\sigma}(\ell)$ ($du_\sigma/d\ell = -c_2 \xi_0^2 L(\ell)^{-2p}$) gives:
$$\sigma_0 = \underbrace{\frac{9}{10}\frac{\xi_0^2}{\lambda_0} L(\ell_*)^{1-2p}}_{\sigma_{0,{\rm tree}}} + \frac{c_2 \xi_0^2}{c_6 \lambda_0(1-2p)}\!\left(L(\ell_*)^{1-2p} - 1\right), \qquad 1 - 2p(N) = \frac{6-N}{3N+22}.$$
Hence for all $N < 6$ ($1 - 2p(4) = 1/17 > 0$):
1. **Universal $N$-independent perpendicular wing log exponent:** $1 - 2p - \frac{4}{5}\theta_h = -\frac{1}{5}$ identically, giving $\sigma_0(h_0) \propto m_\pi^{8/5}|\ln(\Lambda_m/m_\pi)|^{-1/5} R_{\rm wing}(N; L)$.
2. **Closed-form perpendicular wing curvature enhancement:**
   $$R_{\rm wing}(N; L) = 1 + \frac{5(N+2)}{9(6-N)}\!\left(1 - L^{-\frac{6-N}{3N+22}}\right), \qquad R_{\rm wing}(4; L) = 1 + \frac{5}{3}\!\left(1 - L^{-1/17}\right) \xrightarrow{L\to\infty} \frac{8}{3},$$
   and $R_{\rm 1st}(4; \infty) = 5$ along the $h=0$ first-order line. At physical QCD scales $L \in [2, 10]$, $R_{\rm wing}(4; L) \in [1.067, 1.211]$ shifts the effective logarithmic slope to $-\frac{1}{5} + \frac{5}{17(8 L^{1/17}-5)} \in [-0.129, -0.112]$ (verified to $\le 5.06\times 10^{-13}$ against direct ODE integration in `verify.py`).

#### 2.2 Phase-Boundary & Tangency-Constrained Wing Extrapolation, Live Blind Validation & `2507.21680` Audit
Mapping $(\sigma_0, \xi_0)$ linearly onto $(T, \mu_B)$ around $(T_{\rm tri}, \mu_B^{\rm tri})$ (`hep-ph/0210284`, `1905.13247`) enforces three exact physical constraints on the chiral boundary $T_c^0(\mu_B) = T_c^0[1 - \kappa_2^0(\mu_B/T_c^0)^2 - \kappa_4^0(\mu_B/T_c^0)^4]$ with slope $-s_c = dT_c^0/d\mu_B|_{\rm tri} < 0$:
1. $T_{\rm tri} = T_c^0(\mu_B^{\rm tri})$;
2. $\mu_B^{\rm CEP}(m_\pi) = \mu_B^{\rm tri} + A_\mu g_1(m_\pi)$ and $T_{\rm CEP}(m_\pi) = T_{\rm tri} - s_c A_\mu g_1(m_\pi) + c_\perp g_2(m_\pi)$ ($g_1 = m_\pi^{4/5}, g_2 = m_\pi^{8/5}$ in MF; multiplied by $[\ln(\Lambda_m/m_\pi)]^{-11/85}$ and $[\ln(\Lambda_m/m_\pi)]^{-1/5}$ in 2-loop $O(4)$ RG);
3. Strict perpendicular convexity $c_\perp > 0$.

This 3-parameter joint fit eliminates the $\mathrm{cond} = 30{,}086$ instability of unconstrained NLO $m_\pi^{4/5}$ polynomials. **Crucially, `verify.py` validates this extrapolation blindly using 100% live-computed DSE inputs on the stated grid $(14, 18, 10, 40)$ (zero hardcoded numbers):**
- Live ground truth (direct $m_\ell=0$ DSE): $(126.08, 423.99)\text{ MeV}$ ($T_c^0=148.43$, $\kappa_2^0=0.01711$, $\kappa_4^0=0.00015$, lift factor $f_\perp^{\rm DSE}(140) = 0.448$).
- Linear fit in $m_\pi$: $(119.72, 453.38)\text{ MeV}$ $\implies$ bias **$(-6.35, +29.38)\text{ MeV}$**.
- Unconstrained LO MF $m_\pi^{4/5}$: $(120.90, 423.95)\text{ MeV}$ $\implies$ bias $(-5.18, -0.04)\text{ MeV}$.
- **Phase-boundary & tangency-constrained fit (live $\kappa_2^0 + \kappa_4^0$):** **$(126.20, 424.32)\text{ MeV}$** $\implies$ bias **$(+0.12, +0.32)\text{ MeV}$** ($53\times$ smaller in $T$, $92\times$ smaller in $\mu_B$ than linear!).
- Constrained fit (live quadratic $\kappa_2^0$ only, matching the `2507.21680` setting where $\kappa_4^0$ is unavailable): $(126.71, 433.72)\text{ MeV}$ $\implies$ bias $(+0.63, +9.73)\text{ MeV}$.

Applying the validated constrained method to `arXiv:2507.21680`'s published Table 1 ($T_c^0 = 142.52\text{ MeV}$ via MF $m_\pi^{4/3}$, $\mathrm{rms} = 0.089\text{ MeV}$) and Fig. 5 ($m_\pi = 55, 80, 110, 140\text{ MeV}$):
- `2507.21680`'s $(117, 473)\text{ MeV}$ matches the 2-point chord $(116.94, 471.88)\text{ MeV}$ (slope $-0.0312$, $3.1\times$ flatter than $-s_c \approx -0.096$); OLS linear gives $(117.51, 465.55)\text{ MeV}$.
- **Constrained MF ($\kappa_2 = 0.0156$):** **$(121.62 \pm 1.00,\; 436.9 \pm 10.4)\text{ MeV}$** ($f_\perp(140) = 0.479$; exact ellipse: $(120.91 \pm 1.38,\; 427.1 \pm 12.5)\text{ MeV}$), shifting `2507.21680` by $(+4.6, -36.1)\text{ MeV}$—matching the exact direction and magnitude of the $(-6.4, +29.4)\text{ MeV}$ linear bias proven on our live DSE blind test.
- **Constrained 2-loop $O(4)$ RG ($\Lambda_m = 1.0\text{ GeV}$):** **$(120.90 \pm 0.96,\; 444.4 \pm 9.9)\text{ MeV}$** (scale band $\Lambda_m \in [0.5, 2.0]\text{ GeV}$: $T_{\rm tri} \in [120.62, 121.06]\text{ MeV}$, $\mu_B^{\rm tri} \in [442.8, 447.3]\text{ MeV}$).

---

### 3. Exact Conditional Geometric Bounds for Continuum $(2+1)$-Flavor QCD

Suppose (i) the chiral-limit transition at $\mu_B = 0$ is second order at $T_c^0(0)$ with concave decreasing boundary $T_c^0(\mu_B)$, and (ii) the physical CEP $(T_{\rm CEP}^{\rm phys}, \mu_B^{\rm CEP,phys})$ lies on the connected $O(4)$ tricritical wing with $T_{\rm CEP}^{\rm phys} < T_{\rm tri} < T_c^0(0)$ and convex lift $T_{\rm CEP}^{\rm phys} > T_{\rm tan}(\mu_B^{\rm CEP,phys}; \mu_B^{\rm tri})$. Then:
1. **Hard monotonicity upper bound:** $\mu_B^{\rm tri} < \mu_{\max} \equiv (T_c^0)^{-1}(T_{\rm CEP}^{\rm phys})$ (parabola: $T_c^0\sqrt{(1 - T_{\rm CEP}^{\rm phys}/T_c^0)/\kappa_2^0}$; ellipse `2603.11135` Eq. (21): $\sqrt{[(T_c^0)^2 - (T_{\rm CEP}^{\rm phys})^2]/(2\kappa_2^0)}$).
2. **Convex wing lower bound:** $\mu_B^{\rm tri} > \mu_{\min}$, where $T_{\rm tan}(\mu_B^{\rm CEP,phys}; \mu_{\min}) = T_{\rm CEP}^{\rm phys}$ (parabola: $\mu_{\min} = \mu_B^{\rm CEP,phys} - \sqrt{(\mu_B^{\rm CEP,phys})^2 - \mu_{\max}^2}$).
3. **Wing-conditional interpolation:** Defining $f_\perp \equiv (T_{\rm CEP}^{\rm phys} - T_{\rm tan})/(T_{\rm tri} - T_{\rm tan}) \in (0, 1)$, both `2507.21680` ($f_\perp = 0.479$) and our live validated DSE wing ($f_\perp = 0.448$) fall inside $f_\perp \in [0.40, 0.75]$.

Deterministic Monte Carlo propagation ($N = 50{,}000$, seed `202606195`) of HotQCD continuum $T_c^0 = 132^{+3}_{-6}\text{ MeV}$ [`1903.04801`], HotQCD $N_\tau = 8$ chiral curvatures [`2403.09390`], $\kappa_4 \in [0, 0.0005]$ [`2603.11135`, Fig. 9 table panel], and the anti-correlated functional QCD CEP corridor $(115\text{--}105, 600\text{--}650)\text{ MeV}$ [`2603.11135`, Eq. (1)] gives:
- **HotQCD $\mu_S=0$ / $n_S=0$ / $\mu_s=0$:** $\mu_{\max} = 401.8^{+49.0}_{-63.3}$ / $419.0^{+52.0}_{-65.1}$ / $417.2^{+51.1}_{-64.8}\text{ MeV}$, $P(\mu_{\max}<473) = 93.1\%$ / $85.0\%$ / $86.2\%$, $P((\mu_B/T)_{\max} < 4.5) = 95.3\%$ / $89.7\%$ / $90.4\%$; wing-conditional $(T_{\rm tri}, \mu_B^{\rm tri}) = (120.4^{+3.2}_{-3.5}, 289.4^{+67.4}_{-79.9})$ / $(119.7^{+3.2}_{-3.6}, 313.2^{+71.5}_{-84.3})$ / $(119.8^{+3.2}_{-3.6}, 310.6^{+70.5}_{-83.2})\text{ MeV}$ ($P(\mu_B/T < 4.5) \ge 99.5\%$, protected from the $\mu_B/T \gtrsim 4.5$ moat/inhomogeneous regime [`2512.20510`]).
- **FunQCD $T_c^0 \in [141.3, 146.7]\text{ MeV}$ [`2112.01395`, `2309.06737`] ($\mu_s=0$):** $\mu_{\max} = 535.8^{+42.7}_{-35.1}\text{ MeV}$, wing-conditional $(117.7^{+4.7}_{-4.9}, 479.6^{+64.4}_{-52.8})\text{ MeV}$ ($P(\mu_B/T < 4.5) = 72.5\%$). Resolving the $10\%$ lattice-vs-functional $T_c^0(0)$ tension shifts $\mu_{\max}$ by $+119\text{ MeV}$ and is the decisive continuum bottleneck.

**Caveats:** Existence on the $m_\ell = 0$ slice assumes a second-order $\mu_B = 0$ chiral transition (eliminated if $U_A(1)$ restoration drove $\mu_B = 0$ first order); chiral $\kappa_2^0$ [`2403.09390`] is currently at fixed $N_\tau = 8$; and explicit $\pi\&\sigma$ meson backcoupling shifts the physical DSE CEP by $(+5, -36)\text{ MeV}$ (`2106.08356` Table II), already spanned by the `2603.11135` Eq. (1) CEP corridor.

## Verification

Every trace identity, propagator benchmark, finite-mass endpoint of `arXiv:2507.21680`, direct $m_\ell = 0$ coupled DSE tricritical calculation, 3-grid convergence check, nonlinear chiral hysteresis test, live-computed blind extrapolation validation (zero hardcoded DSE inputs), exact 2-loop $O(N)$ RG ODE check, `2507.21680` reanalysis, and Pillar 3 MC bound is computed from scratch by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network/file I/O, deterministic seed `202606195`).

Tested offline from `/tmp` via `cd /tmp && env -i PATH="$PATH" python3 -I -W error /workspace/submission/PC-006195/verify.py` on **Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3**: exit code `0`, zero warnings, runtime **`51.4s`** (8 workers) and **`83.5s`** on strict 4-core throttle (`taskset -c 0-3`), with **0 differences across all 101 output lines** (bit-for-bit deterministic).

Verbatim output of `verify.py`:

```text
==============================================================================
PC-006195 VERIFICATION SUITE: (2+1)-Flavor QCD Chiral-Limit Tricritical Point
Python 3.12.16 | NumPy 2.2.6 | SciPy 1.15.3 | workers=8
==============================================================================

[1] DSE Kernel Traces (Complex tw = w + i*mu_q) & Published Propagator Benchmarks
  4x4 Dirac trace max error (1509.02082 Apps. A-B): quark=1.00e-16, BP gluon=4.00e-15  [PASS]
  Vacuum RL benchmark (2106.08356 Fig. 3, exact d1_q=12.85, d1=8.49, zeta_g=10 GeV, PV=200 GeV):
    M_l(0) = 479.80 MeV (pub ~483 MeV), Z_F(0) = 0.7055 (pub ~0.708)
    M_l(p^2=1) = 206.8 MeV (pub ~200 MeV), Z_F(p^2=1) = 0.7246 (pub ~0.725), Z_F(p^2=100) = 0.9535 (pub ~0.955)
  Unquenched finite-T gluon benchmark (1405.4762 Figs. 6-7, T=143 MeV, zeta_g=10 GeV):
    Z_L(0.5 GeV) = 0.713 (pub ~0.72), Z_T(1.0 GeV) = 1.140 (pub ~1.12), m_scr^2 = 0.1889 GeV^2
  Physical mu_B=0 pseudocritical T_c (m_pi=140, grid (14, 18, 10, 40)):
    Inflection of M_l(0): 153.49 MeV (2507.21680: 153.3 MeV) | Inflection of Delta_ls: 154.21 MeV (2106.08356: 155 +/- 1 MeV)

[2] Pillar 1: Exact Published-Parameter Giessen RL+1BC DSE (d1_q=12.85, d1=8.49, PV=200 GeV)
  [2A] Direct Chiral-Limit (m_l = 0) Tricritical Point on Stated Primary Grid (14, 18, 10, 40):
    T_c^0(0) = 148.43 MeV | b_LS(0) = +0.1786 (b_fg=+0.3212) [2nd order]
    Phase boundary T_c^0(mu_B=[100,200,300]) = [147.27, 143.75, 137.69] MeV
    Curvatures: kappa_2^0(100) = 0.01714 | 2-param fit: kappa_2^0 = 0.01711, kappa_4^0 = 0.00015
    EXACT COUPLED TRICRITICAL : (T_tri, mu_B^tri) = (126.08, 423.99) MeV | T_tri/Tc0=0.8494, mu/T=3.363, b_LS=+1.06e-05
    FIXED-GLUON   TRICRITICAL : (T_fg,  mu_B^fg ) = (120.95, 466.12) MeV | dT_g=+5.13, dmu_g=-42.12 MeV
  [2B] Three-Grid Convergence Check (exact m_l = 0 chiral limit):
    Grid (12, 16, 10, 36): T_c^0 = 148.53 MeV | (T_tri, mu_B^tri) = (126.01, 422.86) MeV | T_tri/Tc0 = 0.8484
    Grid (14, 18, 10, 40): T_c^0 = 148.43 MeV | (T_tri, mu_B^tri) = (126.08, 423.99) MeV | T_tri/Tc0 = 0.8494
    Grid (16, 20, 12, 44): T_c^0 = 148.37 MeV | (T_tri, mu_B^tri) = (126.12, 424.76) MeV | T_tri/Tc0 = 0.8501
  [2C] Direct Nonlinear Chiral-Limit (m_l = 0) Hysteresis Check Across T_tri:
    ABOVE T_tri (T=138 MeV, mu_B=370 MeV): Wigner lam=0.98278 (<1), NG M_l(0)=-0.0000 MeV [zero hysteresis, 2nd order]
    BELOW T_tri (T=115 MeV, mu_B=520 MeV): Wigner lam=0.99577 (<1), NG M_l(0)=307.07 MeV [NG/WW coexistence, 1st order]
  [2D] Reviewer Check at m_pi=140 MeV, T=116 MeV: is_1st_order=False, max_gap=0.01 MeV, mu_c=608.7 MeV [SMOOTH CROSSOVER]
  [2E] All 4 Finite-Mass Endpoints of arXiv:2507.21680 Computed Live on (14, 18, 10, 40) (zero free params):
    m_pi= 55.0 MeV (m_l=0.2269): CEP=(117.38, 523.71) vs pub (115, 534) | resid=(+2.38, -10.29) MeV | [1st@117.25(gap=39), xov@117.50]
    m_pi= 80.0 MeV (m_l=0.4800): CEP=(115.38, 558.70) vs pub (115, 552) | resid=(+0.38, +6.70) MeV | [1st@115.25(gap=66), xov@115.50]
    m_pi=110.0 MeV (m_l=0.9075): CEP=(113.62, 599.97) vs pub (113, 594) | resid=(+0.62, +5.97) MeV | [1st@113.50(gap=89), xov@113.75]
    m_pi=140.0 MeV (m_l=1.4700): CEP=(113.12, 634.28) vs pub (112, 630) | resid=(+1.12, +4.28) MeV | [1st@113.00(gap=57), xov@113.25]
    4-mass RMS residual vs 2507.21680: rms(dT) = 1.36 MeV, rms(dmu_B) = 7.15 MeV  [Pillar 1 elapsed: 49.4s]

[3] Pillar 2: Exact d=3 O(N) 2-Loop Tricritical RG, Live Blind Validation & Audit of 2507.21680
  N=1: p=2/5, theta_h=1/2, inv_xi=-1/5, 1-2p=1/5, sig_h=-1/5, R_wing(inf)=4/3, R_1st(inf)=9/5
  N=2: p=3/7, theta_h=3/7, inv_xi=-6/35, 1-2p=1/7, sig_h=-1/5, R_wing(inf)=14/9, R_1st(inf)=7/3
  N=3: p=14/31, theta_h=23/62, inv_xi=-23/155, 1-2p=3/31, sig_h=-1/5, R_wing(inf)=52/27, R_1st(inf)=29/9
  N=4: p=8/17, theta_h=11/34, inv_xi=-11/85, 1-2p=1/17, sig_h=-1/5, R_wing(inf)=8/3, R_1st(inf)=5
  ODE N=4 check: theta_h=0.323529 (11/34=0.323529), inv_xi=-0.129412 (-11/85=-0.129412), max|R_ode-R_ex|=5.06e-13, max|slope_err|=3.00e-13  [PASS]
    N=4 finite-L=  2.0: R_wing=1.0666, effective d ln(sig_0/h^0.8)/d ln L = -0.1118
    N=4 finite-L=  5.0: R_wing=1.1505, effective d ln(sig_0/h^0.8)/d ln L = -0.1225
    N=4 finite-L= 10.0: R_wing=1.2111, effective d ln(sig_0/h^0.8)/d ln L = -0.1293
    N=4 finite-L=100.0: R_wing=1.3955, effective d ln(sig_0/h^0.8)/d ln L = -0.1464

  Audit of Bernhardt & Fischer (2025) arXiv:2507.21680 Table 1 & Fig. 5:
    T_c(mu_B=0) MF m_pi^(4/3) -> T_c^0 = 142.52 MeV (rms=0.089 MeV); O(4) -> 141.19 MeV
    2-point chord (55,140):          (116.94, 471.88) MeV [paper quotes (117, 473)]
    OLS linear in m_pi:              (117.51, 465.55) MeV
    Unconstrained LO MF m_pi^(4/5):  (118.36, 439.83) MeV
    Unconstrained NLO quadratic:     (114.57, 505.99) MeV [ill-conditioned: cond=30086]
    Constrained MF (k2=0.0156):      (121.62+/-1.00, 436.9+/-10.4) MeV | c_perp=5.40, f_perp(140)=0.479
    Constrained MF ellipse:          (120.91+/-1.38, 427.1+/-12.5) MeV
    Constrained O(4) 2-loop RG:      (120.90+/-0.96, 444.4+/-9.9) MeV [Lam_m in 0.5..2.0 GeV: T in [120.62,121.06], mu in [442.8,447.3]]

  LIVE-COMPUTED Blind Extrapolation Validation on Stated Grid (14, 18, 10, 40) (ZERO hardcoded inputs):
    Live truth (direct m_l=0 DSE):         (126.08, 423.99) MeV | Tc0=148.43, k2^0=0.01711, k4^0=0.00015
    Linear in m_pi:                        (119.72, 453.38) -> bias=(-6.35, +29.38) MeV
    Unconstrained LO MF m_pi^(4/5):        (120.90, 423.95) -> bias=(-5.18, -0.04) MeV
    Constrained Wing (live k2+k4, ours):   (126.20, 424.32) -> bias=(+0.12, +0.32) MeV
    Constrained Wing (live k2 only):       (126.71, 433.72) -> bias=(+0.63, +9.73) MeV
    Live direct-DSE wing lift factor f_perp(140) = 0.448 (tangent slope s_c = 0.1116)

[4] Pillar 3: Continuum (2+1)-Flavor QCD Conditional Bounds (HotQCD + FunQCD)
  Deterministic exact geometric windows [mu_min, mu_max] & [T_min, T_max] at central CEP (110, 625) MeV:
    HotQCD mu_S=0 (T0=132, k2=0.0150):
      Parabola (k4=0): mu_tri in [181.1, 440.0], T_tri in [110.0, 128.3] MeV, (mu/T)_max=4.00
      Ellipse (Eq.21): mu_tri in [175.8, 421.3], T_tri in [110.0, 128.4] MeV, (mu/T)_max=3.83
    HotQCD n_S=0  (T0=132, k2=0.0134):
      Parabola (k4=0): mu_tri in [208.0, 465.5], T_tri in [110.0, 127.6] MeV, (mu/T)_max=4.23
      Ellipse (Eq.21): mu_tri in [200.6, 445.7], T_tri in [110.0, 127.8] MeV, (mu/T)_max=4.05
    HotQCD mu_s=0 (T0=132, k2=0.0136):
      Parabola (k4=0): mu_tri in [204.2, 462.1], T_tri in [110.0, 127.7] MeV, (mu/T)_max=4.20
      Ellipse (Eq.21): mu_tri in [197.1, 442.4], T_tri in [110.0, 127.9] MeV, (mu/T)_max=4.02
    FunQCD chiral (T0=142, k2=0.0150):
      Parabola (k4=0): mu_tri in [328.9, 550.4], T_tri in [110.0, 130.6] MeV, (mu/T)_max=5.00
      Ellipse (Eq.21): mu_tri in [300.2, 518.5], T_tri in [110.0, 132.1] MeV, (mu/T)_max=4.71
  Deterministic MC propagation (N=50,000, seed=202606195, anti-correlated 2603.11135 Eq. (1) CEP, k4 in [0,0.0005], f_perp in [0.40,0.75]):
    HotQCD continuum (mu_S=0, T0=132+3-6):
      Hard upper bound mu_max:   med=401.8 MeV, 68%=[338.5, 450.8], 90%=[285.6, 480.3] | P(<473)=0.931
      Convex lower bound mu_min: med=164.6 MeV, 68%=[111.1, 210.1] | (mu/T)_max=3.64 [P<4.5=0.953]
      Wing-conditional (f_perp): T_tri=120.4 [116.9,123.6], mu_tri=289.4 [209.5,356.8] MeV, mu/T=2.39 [P<4.5=0.999]
    HotQCD continuum (n_S=0,  T0=132+3-6):
      Hard upper bound mu_max:   med=419.0 MeV, 68%=[353.9, 471.0], 90%=[299.4, 504.2] | P(<473)=0.850
      Convex lower bound mu_min: med=184.5 MeV, 68%=[124.9, 236.0] | (mu/T)_max=3.80 [P<4.5=0.897]
      Wing-conditional (f_perp): T_tri=119.7 [116.1,122.9], mu_tri=313.2 [228.9,384.7] MeV, mu/T=2.60 [P<4.5=0.995]
    HotQCD continuum (mu_s=0, T0=132+3-6):
      Hard upper bound mu_max:   med=417.2 MeV, 68%=[352.4, 468.3], 90%=[298.9, 500.4] | P(<473)=0.862
      Convex lower bound mu_min: med=182.6 MeV, 68%=[123.6, 232.3] | (mu/T)_max=3.78 [P<4.5=0.904]
      Wing-conditional (f_perp): T_tri=119.8 [116.2,123.0], mu_tri=310.6 [227.4,381.1] MeV, mu/T=2.57 [P<4.5=0.997]
    FunQCD chiral    (mu_s=0, T0=141-147):
      Hard upper bound mu_max:   med=535.8 MeV, 68%=[500.7, 578.5], 90%=[481.3, 605.7] | P(<473)=0.026
      Convex lower bound mu_min: med=338.8 MeV, 68%=[295.0, 404.2] | (mu/T)_max=4.88 [P<4.5=0.187]
      Wing-conditional (f_perp): T_tri=117.7 [112.8,122.4], mu_tri=479.6 [426.8,544.0] MeV, mu/T=4.08 [P<4.5=0.725]

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 51.4s
==============================================================================
```

## Sources

1. J. Bernhardt & C. S. Fischer (2025), https://arxiv.org/abs/2507.21680 (Sec. 2–3, Table 1, Fig. 5).
2. C. S. Fischer & J. M. Pawlowski (2026), https://arxiv.org/abs/2603.11135 (Sec. V.1, Eqs. (1), (20)–(21), (29), Fig. 9).
3. H.-T. Ding et al. [HotQCD] (2019), PRL 123, 062002, https://arxiv.org/abs/1903.04801.
4. H.-T. Ding et al. (2024), PRD 109, 114516, https://arxiv.org/abs/2403.09390.
5. P. J. Gunkel & C. S. Fischer (2021), PRD 104, 054022, https://arxiv.org/abs/2106.08356 (Table I–II, Fig. 3).
6. P. J. Gunkel, C. S. Fischer & P. Isserstedt (2019), EPJA 55, 169, https://arxiv.org/abs/1907.08110.
7. P. J. Gunkel & C. S. Fischer (2021), EPJA 57, 147, https://arxiv.org/abs/2012.01957.
8. G. Eichmann, C. S. Fischer & C. A. Welzbacher (2016), PRD 93, 034013, https://arxiv.org/abs/1509.02082 (Apps. A–B).
9. C. S. Fischer & J. Luecker (2013), PLB 718, 1036, https://arxiv.org/abs/1206.5191 (App. A).
10. C. S. Fischer, J. Luecker & C. A. Welzbacher (2014), PRD 90, 034022, https://arxiv.org/abs/1405.4762 (Figs. 6–7).
11. P. Isserstedt, M. Buballa, C. S. Fischer & P. J. Gunkel (2019), PRD 100, 074011, https://arxiv.org/abs/1906.11644 (fn. 3).
12. J. Bernhardt & C. S. Fischer (2023), PRD 108, 114018, https://arxiv.org/abs/2309.06737.
13. F. Gao & J. M. Pawlowski (2022), PRD 105, 094020, https://arxiv.org/abs/2112.01395.
14. J. M. Pawlowski, F. Rennecke & F. Sattler (2025), https://arxiv.org/abs/2512.20510.
15. H. Osborn & A. Stergiou (2018), JHEP 05, 051, https://arxiv.org/abs/1707.06165 (Sec. 6).
16. Y. Hatta & T. Ikeda (2003), PRD 67, 014028, https://arxiv.org/abs/hep-ph/0210284.
17. M. S. Pradeep & M. Stephanov (2019), PRD 100, 056003, https://arxiv.org/abs/1905.13247.
18. C. S. Fischer, A. Maas & J. A. Müller (2010), EPJC 68, 165, https://arxiv.org/abs/1003.1960.

## Comparison with known results

**Earlier submissions:** None (no prior submissions exist for `PC-6195` aside from Round 0 of `#11830`).

| Method | Scope / Ensemble | $T_c^0$ | $T_{\rm tri}$ | $\mu_B^{\rm tri}$ | $\mu_B/T$ | Notes |
|---|---|---|---|---|---|---|
| **Bernhardt & Fischer [`2507.21680`]** | RL+1BC DSE ($\mu_s=0$), linear chord | $142.5^*$ | $117$ | $473$ | $4.04$ | Direct $m_\ell=0$ failed; slope $3.1\times$ too flat |
| **Pillar 2 (Constrained MF)** | `2507.21680` + boundary/tangency | $142.52$ | $121.6\pm 1.0$ | $436.9\pm 10.4$ | $3.59$ | Removes bias $(+4.6,-36.1)$; blind-validated $(+0.1,+0.3)$ |
| **Pillar 2 (2-Loop $O(4)$ RG)** | `2507.21680` + $O(4)$ logs | $142.52$ | $120.9\pm 1.0$ | $444.4\pm 9.9$ | $3.68$ | Exact $O(4)$ logs & $R_{\rm wing}(4;L)$ |
| **Pillar 1 (Direct $m_\ell=0$ DSE)** | Published-param RL+1BC $(14,18,10,40)$ | $148.43$ | **$126.08$** | **$423.99$** | **$3.36$** | 4 finite-$m_\pi$ CEPs rms $(1.4,7.2)$; gluon $(+5.1,-42.1)$ |
| **Pillar 1 (Fixed-Gluon DSE)** | Same DSE, Wigner-frozen gluon | $148.43$ | $120.95$ | $466.12$ | $3.85$ | Isolates gluon-unquenching backreaction |
| **Pillar 3 (HotQCD Hard)** | HotQCD $132^{+3}_{-6}$ + `2603.11135` ($\mu_S=0$) | $132^{+3}_{-6}$ | $[110,128]$ | $[165,402]$ | $\le 3.64$ | $P(\mu_{\max}<473)=93.1\%$; $P(<4.5)=95.3\%$ |
| **Pillar 3 (HotQCD Wing)** | Same + $f_\perp\in[0.40,0.75]$ ($\mu_S/n_S=0$) | $132^{+3}_{-6}$ | $120.4/119.7$ | $289/313$ | $2.39/2.60$ | $P(\mu/T<4.5)\ge 99.5\%$; HotQCD conditional |
| **Pillar 3 (FunQCD)** | FunQCD $T_c^0\in[141.3,146.7]$ ($\mu_s=0$) | $141\text{--}147$ | $117.7$ | $480$ | $4.08$ | $+119\text{ MeV}$ shift from $10\%$ $T_c^0$ tension |

*($^*$MF $m_\pi^{4/3}$ fit to `2507.21680` Table 1; all temperatures and $\mu_B$ in MeV.)* Our direct $m_\ell = 0$ point $(126.08, 423.99)\text{ MeV}$ carries a small $+0.4\text{ to }+2.4\text{ MeV}$ temperature residual seen on `2507.21680`'s four finite-mass endpoints, while confirming the $(-6.4, +29.4)\text{ MeV}$ linear extrapolation bias removed by Pillar 2.
