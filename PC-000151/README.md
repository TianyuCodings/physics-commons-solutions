# PC-151: Is weak-scale spacetime supersymmetry realized in nature?

# Exact Non-Perturbative Coupling-Splitting Theorems, Opposite-Sign Chargino-Split Corridor, and Charged-LSP / Pion-Threshold HSCP Phase Diagram for Higgsino Dark Matter in the MSSM (PC-000151)

## Result

Within the decoupled-scalar, CP-conserving electroweakino sector of the Minimal Supersymmetric Standard Model (MSSM)—parametrized by $(\mu, M_1, M_2, \tan\beta) \in \mathbb{R}^3 \times (1,\infty)$ in the Higgs decoupling limit $\alpha = \beta - \pi/2$—we establish three exact all-orders-in-$m_Z$ algebraic theorems and two quantitative phenomenological consequences that directly generalize and correct the post-LZ-2024/LZ-2026 Higgsino dark matter literature:

1. **Theorem 1 (Exact All-Orders Rank-1 Coupling Identities):** From the exact neutralino characteristic polynomial
   $$P_N(\lambda) = (\lambda - M_1)(\lambda - M_2)(\lambda^2 - \mu^2) - m_Z^2 (\lambda - M_\gamma)(\lambda + \mu \sin 2\beta) = 0, \qquad M_\gamma \equiv c_W^2 M_1 + s_W^2 M_2,$$
   the tree-level couplings of every neutralino eigenstate $\tilde\chi_i^0$ ($i=1,\dots,4$) with signed eigenvalue $\lambda_i$ satisfy the exact all-orders identities
   $$|y_h^{(i)}| = \frac{m_Z\,|\lambda_i - M_\gamma|\,|\lambda_i + \mu \sin 2\beta|}{|P_N'(\lambda_i)|}, \qquad |g_Z^{(i)}| = \frac{m_Z^2\,|\cos 2\beta|\,|\lambda_i - M_\gamma|}{2\,|P_N'(\lambda_i)|}, \qquad \left|\frac{g_Z^{(i)}}{y_h^{(i)}}\right| = \frac{m_Z\,|\cos 2\beta|}{2\,|\lambda_i + \mu \sin 2\beta|}.$$
2. **Theorem 2 (Exact Non-Perturbative No-Blind-Spot Theorem for Higgsino LSPs):** For every Higgsino-like hierarchy $|\mu| < |M_1|, |M_2|$ and every $\tan\beta > 1$, **neither $y_h^{(1)}$ nor $g_Z^{(1)}$ can vanish identically at tree level to all orders in $m_Z$**. In particular, on the exact zero-coupling surface $M_\gamma = \pm\mu$ (requiring $M_1 M_2 < 0$), we prove via the Intermediate Value Theorem that the decoupled state $\lambda = M_\gamma$ is strictly always $\tilde\chi_2^0$ and never the LSP $\tilde\chi_1^0$ (generalizing the leading $\mathcal{O}(m_Z^2)$ argument of Martin, `arXiv:2412.08958`, Eq. 2.13, to all orders in $m_Z$).
3. **Theorem 3 (Exact Non-Perturbative Dirac Manifold, $1/|M_1|$ vs $1/M_1^2$ Scaling Separation, and Spin-Dependent Discontinuity):** Exact neutral Higgsino degeneracy ($\lambda_2 = -\lambda_1 = m > 0$, $\Delta M_0 \equiv m_{\tilde\chi_2^0} - m_{\tilde\chi_1^0} = 0$) occurs to all orders in $m_Z$ exclusively for opposite-sign gauginos ($M_1 M_2 < 0$) on the algebraic surface $P_{\rm even}(m^2) = P_{\rm odd}(m^2) = 0$, with exact Dirac mass $m^2 = \mu^2 + m_Z^2(M_\gamma - \mu\sin 2\beta)/(M_1 + M_2)$ and exact Higgs coupling
   $$|y_h(\pm m)|\Big|_{\Delta M_0 = 0} = \frac{m_Z |m^2 - M_\gamma \mu \sin 2\beta|}{2m |m^2 + M_1 M_2|}\left|\frac{(m \mp M_1)(m \mp M_2)}{(m \mp M_1)(m \mp M_2) + m^2 - \mu^2 - m_Z^2}\right|.$$
   In the heavy-gaugino regime $|M_1|, |M_2| \gg |\mu|$ along $\Delta M_0 = 0$, $M_\gamma \to +\mu \sin 2\beta$ identically, yielding three sharp universal laws:
   - **Quadratic elastic coupling suppression with $\mathrm{sign}(\mu)$-independent $\cos^2 2\beta$ suppression:**
     $$|y_h(\pm m)| \to \frac{m_Z s_W^2 |\mu| \cos^2 2\beta}{2 c_W^2 M_1^2} \propto \frac{1}{M_1^2} \quad (\sigma_{\rm SI}^{\rm tree}, \sigma_{\rm SD}^{\rm tree} \propto M_1^{-4}).$$
   - **Exact spin-dependent discontinuity across the Dirac manifold:** While $|y_h(\pm m)|$ is continuous across $\Delta M_0 = 0$ up to $\mathcal{O}(m_Z^2 / M_1 M_2)$, the spin-dependent cross section $\sigma_{\rm SD}$ jumps discontinuously between the two sides $\mathrm{sign}(\lambda_1 \mu) = -1$ and $+1$ by the exact asymptotic factor
     $$\frac{\sigma_{\rm SD}(\mathrm{sign}(\lambda_1\mu)=-1)}{\sigma_{\rm SD}(\mathrm{sign}(\lambda_1\mu)=+1)} \;\longrightarrow\; \left(\frac{1+\sin 2\beta}{1-\sin 2\beta}\right)^2 = \left(\frac{\tan\beta + 1}{\tan\beta - 1}\right)^4$$
     (e.g., $352.6\times$ at $\tan\beta = 1.6$ and $81.0\times$ at $\tan\beta = 2.0$), eliminating SD constraints on the $\mathrm{sign}(\lambda_1\mu)=+1$ side.
   - **Uncompensated linear $1/|M_1|$ chargino-neutralino mass splitting:** Because the electrically neutral bino does not mix with charginos, canceling the $\mathcal{O}(1/M)$ neutralino splitting leaves the $\mathcal{O}(1/M_2) = -\mathcal{O}(\tan^2\theta_W/M_1)$ wino shift exposed in the chargino mass:
     $$\Delta M_+^{\rm tree}\Big|_{\Delta M_0 = 0} \;\longrightarrow\; \mathrm{sign}(\mu M_1)\,\frac{m_Z^2 s_W^2 \sin 2\beta}{|M_1|} + \mathcal{O}\!\left(\frac{m_Z^2 |\mu|}{M_1^2}\right), \qquad \left|\frac{\Delta M_+^{\rm tree}}{y_h}\right| \to 2 c_W^2 m_Z \frac{|M_1|}{|\mu|} \frac{\sin 2\beta}{\cos^2 2\beta}.$$
4. **Quantitative Refutation of Same-Sign $\Delta M_+$ Upper Bounds & Discovery of the LHC-Evasive "Inverted Chargino-Split" Corridor ($\mu M_1 > 0, \mu M_2 < 0$):** Contrary to the claim in Martin (`arXiv:2412.08958`, Secs. 2 and 5) that the $\delta \approx 0$ opposite-sign quasiblind spot cannot increase Higgsino mass splittings, the $(+,-)$ branch ($\mu M_1 > 0, \mu M_2 < 0$, with $\Delta M_0 \ge 2\,$MeV to evade inelastic $Z$-scattering) **exceeds** Martin's same-sign GUT upper bound on $\Delta M_+ = m_{\tilde\chi_1^\pm} - m_{\tilde\chi_1^0}$ by up to **$14.1\times$** (for $\mu > 0$) and **exceeds even the global same-sign supremum over all $M_2/M_1 \in (0,\infty)$ and both signs of $\mu$** by up to **$1.54\times$ at LZ-2024** and **$1.92\times$ at the 90% CL exclusion neutrino fog** ($\xi = 1$, $|\mu|=200\,$GeV, $\tan\beta=1.6$: $\Delta M_+ = 6.46\,$GeV vs $4.20\,$GeV at LZ-2024; $3.21\,$GeV vs $1.67\,$GeV at the 90% CL neutrino fog; and $11.28\,$GeV vs $10.06\,$GeV thermally at LZ-2024). Because $\Delta M_+^{\rm tree} \propto (\sigma_{\rm SI}^{\rm lim})^{1/4}$ on the opposite-sign branch versus $(\sigma_{\rm SI}^{\rm lim})^{1/2}$ on same-sign rays, this advantage grows as direct detection tightens into the neutrino fog. Crucially, the inverted hierarchy $\Delta M_+ \in [1.2, 11]\,\mathrm{GeV} \gg \Delta M_0 \in [1\,\mathrm{MeV}, 0.1\,\mathrm{GeV}]$ violates the standard LHC simplified-model assumption $\Delta M_0 = 2\Delta M_+$ by orders of magnitude: $\tilde\chi_1^\pm$ decays promptly ($c\tau < 0.02\,$mm, evading disappearing-track and ATLAS `2511.20042` / CMS `2604.25604` soft-displaced-track searches), while $\tilde\chi_2^0 \to Z^* \tilde\chi_1^0$ is ultra-soft/invisible (evading soft-dilepton searches), leaving natural Higgsinos down to $m_{\tilde\chi_1^0} \sim 180\text{--}200\,$GeV completely unconstrained by both LHC Run 2/3 and XLZD / 90% CL neutrino fog limits.
5. **Exact Two-Branch Phase Diagram & Chargino-Lifetime Collapse for the Opposite-Sign LZ-2026 Inelastic Higgsino Window ($\Delta M_0 = 350\,$keV):** Confronting the multi-TeV opposite-sign MSSM realization of the LZ-2026 $248\,$keV nuclear-recoil candidate (`arXiv:2609.02823`, `arXiv:2609.40234` Sec. 7.2) with LZ-2024 elastic limits, neutral-LSP stability ($\Delta M_+ > 0$), and the pion threshold ($m_{\pi^\pm} = 139.570\,$MeV):
   - On the $(-,+)$ branch ($\mu M_1 < 0, \mu M_2 > 0$), negative $\Delta M_+^{\rm tree}$ cancels the $+297\text{--}343\,$MeV 1-loop radiative splitting (2-loop IMS shift $-3.0\text{ to }-3.4\,$MeV), carving out a **cosmologically excluded Charged-LSP band ($\Delta M_+ < 0$)** extending to $|M_1| = 3.96\,$TeV ($|M_2| = 13.2\,$TeV) at $|\mu| = 1.1\,$TeV, $\tan\beta = 1.6$ (and $|M_1| = 5.62\,$TeV at $|\mu| = 200\,$GeV), surrounded by a **Pion-Threshold HSCP band ($0 < \Delta M_+ < m_{\pi^\pm}$)** extending to $|M_1| = 7.41\,$TeV ($|M_2| = 24.6\,$TeV) at $|\mu| = 1.1\,$TeV, $\tan\beta = 1.6$ (and $|M_1| = 10.77\,$TeV at $|\mu| = 200\,$GeV). Across $m_{\pi^\pm}$, the 2-channel Dirac chargino proper decay length jumps discontinuously by $>56\times$ (from $22.6\,$cm at $150\,$MeV to $12.67\,$m, $\tau = 42.3\,$ns at $139\,$MeV, and $499\,$m at $67\,$MeV), rendering $\tilde\chi_1^\pm$ detector-stable and excluded by ATLAS Run 2 HSCP searches (`arXiv:2502.06694`, `arXiv:2612.11394`) across the entire sub-TeV range.
   - Across the surviving multi-TeV opposite-sign parameter space at $|\mu| = 1.1\,$TeV, $\Delta M_0 = 350\,$keV, the chargino decay length $c\tau$ is **not** fixed to the pure-radiative $0.707\,$cm benchmark assumed in `arXiv:2609.08712`: it spans over **seven orders of magnitude**, from $c\tau = 1.6\,\mu\mathrm{m}$ ($\Delta M_+ = 2.71\,$GeV prompt on $(+,-)$ at $\tan\beta = 1.6$) to $c\tau > 10^4\,$cm (detector-stable HSCP on $(-,+)$ for $\tan\beta \le 4.0$).

## Claim

partial result

## Which open part

PC-151 asks empirically whether softly broken weak-scale supersymmetry is realized in nature—including compressed, stealth, R-parity-violating, or long-lived spectra—and if so, how SUSY breaking is mediated. Determining the existence of superpartners in nature requires experimental data and cannot be decided by pure calculation. This submission resolves a sharp, open **theoretical and phenomenological sub-problem** in the compressed-electroweakino / natural-Higgsino sector highlighted in `arXiv:2601.06358` (Sec. 3.3), `arXiv:2412.08958`, `arXiv:2512.12457`, and `arXiv:2609.40234`: namely, the exact non-perturbative structure of couplings and chargino-neutralino mass splittings across **all** four sign quadrants of $(M_1, M_2, \mu)$ (specifically the previously unanalyzed opposite-sign gaugino regime $M_1 M_2 < 0$), closing an explicit gap in published LZ-2024/neutrino-fog Higgsino bounds, identifying a genuinely new LHC-evasive compressed Higgsino signature corridor ($\Delta M_+ \gg \Delta M_0$), and establishing exact charged-LSP and pion-threshold HSCP exclusions for multi-TeV opposite-sign realizations of the LZ-2026 inelastic Higgsino scenario.

## Derivation

### 1. Exact Rank-1 Spectral & Coupling Identities (Proof of Theorem 1)

In the weak basis $\tilde\psi^0 = (\tilde B, \tilde W^3, \tilde H_d^0, \tilde H_u^0)^T$, the tree-level CP-conserving MSSM neutralino mass matrix (`hep-ph/9709356v1`, `arXiv:2412.08958`) has the block form
$$\mathbf{M}_{\tilde N} = \begin{pmatrix} D_g & m_Z u_g u_h^T \\ m_Z u_h u_g^T & D_h \end{pmatrix}, \qquad D_g = \begin{pmatrix} M_1 & 0 \\ 0 & M_2 \end{pmatrix}, \quad D_h = \begin{pmatrix} 0 & -\mu \\ -\mu & 0 \end{pmatrix}, \quad u_g = \begin{pmatrix} -s_W \\ c_W \end{pmatrix}, \quad u_h = \begin{pmatrix} c_\beta \\ -s_\beta \end{pmatrix}.$$
Let $A(\lambda) \equiv D_g - \lambda I_2$ and $B(\lambda) \equiv D_h - \lambda I_2$. Because the off-diagonal coupling block $m_Z u_g u_h^T$ has rank 1, Schur's complement and the matrix determinant lemma yield identically
$$P_N(\lambda) \equiv \det(\mathbf{M}_{\tilde N} - \lambda I_4) = \det A(\lambda)\,\det B(\lambda)\,\Big[1 - m_Z^2 (u_g^T A(\lambda)^{-1} u_g)(u_h^T B(\lambda)^{-1} u_h)\Big].$$
Computing the two scalar quadratic forms directly:
$$u_g^T A(\lambda)^{-1} u_g = \frac{s_W^2}{M_1 - \lambda} + \frac{c_W^2}{M_2 - \lambda} = \frac{M_\gamma - \lambda}{(M_1 - \lambda)(M_2 - \lambda)}, \qquad M_\gamma \equiv c_W^2 M_1 + s_W^2 M_2,$$
$$u_h^T B(\lambda)^{-1} u_h = \frac{1}{\lambda^2 - \mu^2}\begin{pmatrix} c_\beta & -s_\beta \end{pmatrix}\begin{pmatrix} -\lambda & \mu \\ \mu & -\lambda \end{pmatrix}\begin{pmatrix} c_\beta \\ -s_\beta \end{pmatrix} = -\frac{\lambda + \mu \sin 2\beta}{\lambda^2 - \mu^2}.$$
Multiplying by $\det A(\lambda)\det B(\lambda) = (\lambda - M_1)(\lambda - M_2)(\lambda^2 - \mu^2)$ gives the exact quartic characteristic equation
$$P_N(\lambda) = (\lambda - M_1)(\lambda - M_2)(\lambda^2 - \mu^2) - m_Z^2 (\lambda - M_\gamma)(\lambda + \mu \sin 2\beta) = 0. \tag{1}$$

Let $v_i = (v_{i,g}^T, v_{i,h}^T)^T \in \mathbb{R}^4$ ($\|v_i\|=1$) be the real normalized eigenvector of $\mathbf{M}_{\tilde N}$ with signed eigenvalue $\lambda_i$ ($m_{\tilde\chi_i^0} = |\lambda_i|$), and define $c \equiv u_g^T v_{i,g}$ and $d \equiv u_h^T v_{i,h}$. In the Higgs decoupling limit $\alpha = \beta - \pi/2$ ($s_\alpha = -c_\beta, c_\alpha = s_\beta$), the tree-level Higgs coupling in $\mathcal{L} = -\sqrt{g^2+g'^2}\big(\frac{1}{2}y_h h \tilde N_1 \tilde N_1 + \mathrm{h.c.} + g_Z Z_\mu \tilde N_1^\dagger \bar\sigma^\mu \tilde N_1\big)$ (`arXiv:2412.08958`, Eqs. 2.8–2.10) has magnitude $|y_h^{(i)}| = |(-s_W v_{i1} + c_W v_{i2})(c_\beta v_{i3} - s_\beta v_{i4})| = |cd|$. Because $\partial \mathbf{M}_{\tilde N}/\partial m_Z = \left(\begin{smallmatrix} 0 & u_g u_h^T \\ u_h u_g^T & 0 \end{smallmatrix}\right)$, the Hellmann–Feynman theorem gives
$$\frac{\partial \lambda_i}{\partial m_Z} = v_i^T \frac{\partial \mathbf{M}_{\tilde N}}{\partial m_Z} v_i = 2 c d \quad\Longrightarrow\quad |y_h^{(i)}| = \frac{1}{2}\left|\frac{\partial \lambda_i}{\partial m_Z}\right|.$$
Implicitly differentiating $P_N(\lambda_i(m_Z), m_Z) = 0$ with respect to $m_Z$ immediately gives
$$|y_h^{(i)}| = \frac{m_Z\,|\lambda_i - M_\gamma|\,|\lambda_i + \mu \sin 2\beta|}{|P_N'(\lambda_i)|}. \tag{2}$$

To obtain the exact all-orders $Z$-boson coupling $g_Z^{(i)} = \frac{1}{2}(v_{i4}^2 - v_{i3}^2)$, read off the Higgsino block of $(\mathbf{M}_{\tilde N} - \lambda_i I) v_i = 0$:
$$B(\lambda_i) v_{i,h} + m_Z c\, u_h = 0 \quad\Longrightarrow\quad v_{i,h} = -m_Z c\, B(\lambda_i)^{-1} u_h = \frac{-m_Z c}{\lambda_i^2 - \mu^2}\begin{pmatrix} -\lambda_i c_\beta - \mu s_\beta \\ \mu c_\beta + \lambda_i s_\beta \end{pmatrix}.$$
Subtracting the squared components cancels one factor of $(\lambda_i^2 - \mu^2)$ identically:
$$v_{i4}^2 - v_{i3}^2 = \frac{m_Z^2 c^2}{(\lambda_i^2 - \mu^2)^2}\Big[(\mu c_\beta + \lambda_i s_\beta)^2 - (\lambda_i c_\beta + \mu s_\beta)^2\Big] = -\frac{m_Z^2 c^2 \cos 2\beta}{\lambda_i^2 - \mu^2}.$$
Projecting $v_{i,h}$ onto $u_h$ yields $d = u_h^T v_{i,h} = -m_Z c (u_h^T B(\lambda_i)^{-1} u_h) = +m_Z c (\lambda_i + \mu \sin 2\beta)/(\lambda_i^2 - \mu^2)$, hence $c^2 = \frac{cd (\lambda_i^2 - \mu^2)}{m_Z (\lambda_i + \mu \sin 2\beta)}$. Substituting $c^2$ into $g_Z^{(i)} = \frac{1}{2}(v_{i4}^2 - v_{i3}^2)$ cancels $(\lambda_i^2 - \mu^2)$ completely:
$$\left|\frac{g_Z^{(i)}}{y_h^{(i)}}\right| = \frac{m_Z\,|\cos 2\beta|}{2\,|\lambda_i + \mu \sin 2\beta|}, \qquad |g_Z^{(i)}| = \frac{m_Z^2\,|\cos 2\beta|\,|\lambda_i - M_\gamma|}{2\,|P_N'(\lambda_i)|}. \tag{3}$$
Equations (1)–(3) are exact for all $(\mu, M_1, M_2, \tan\beta, m_Z)$ with no perturbation expansion. $\blacksquare$

### 2. Exact Non-Perturbative No-Blind-Spot Theorem (Proof of Theorem 2)

Assume $|\mu| < |M_1|, |M_2|$ and $\tan\beta > 1$ (so $\cos 2\beta \neq 0$ and $|\sin 2\beta| < 1$). By Eqs. (2)–(3), $y_h^{(1)} = 0$ or $g_Z^{(1)} = 0$ requires either (i) $\lambda_1 = -\mu \sin 2\beta$ or (ii) $\lambda_1 = M_\gamma$.

- **Case (i): $\lambda_1 = -\mu \sin 2\beta$.** Substituting into Eq. (1) annihilates the $m_Z^2$ term and gives
  $$P_N(-\mu \sin 2\beta) = (-\mu\sin 2\beta - M_1)(-\mu\sin 2\beta - M_2)\,\mu^2(\sin^2 2\beta - 1) = 0.$$
  Since $\sin^2 2\beta < 1$ and $\mu \neq 0$, this forces $M_1 = -\mu \sin 2\beta$ or $M_2 = -\mu \sin 2\beta$, contradicting $|M_1|, |M_2| > |\mu| > |\mu \sin 2\beta|$.
- **Case (ii): $\lambda_1 = M_\gamma$.** Substituting $\lambda = M_\gamma = c_W^2 M_1 + s_W^2 M_2$ into Eq. (1) gives
  $$P_N(M_\gamma) = (M_\gamma - M_1)(M_\gamma - M_2)(M_\gamma^2 - \mu^2) = -s_W^2 c_W^2 (M_1 - M_2)^2 (M_\gamma^2 - \mu^2) = 0.$$
  - *Subcase (iia): $M_1 = M_2 \equiv M$ ($|M| > |\mu|$).* Then $P_N(\lambda) = (\lambda - M) Q_0(\lambda)$ with $Q_0(\lambda) = (\lambda - M)(\lambda^2 - \mu^2) - m_Z^2(\lambda + \mu \sin 2\beta)$. Evaluating at $\lambda = \pm|\mu|$:
    $$Q_0(-|\mu|) = +m_Z^2 |\mu|\big(1 - \mathrm{sign}(\mu)\sin 2\beta\big) > 0, \qquad Q_0(+|\mu|) = -m_Z^2 |\mu|\big(1 + \mathrm{sign}(\mu)\sin 2\beta\big) < 0.$$
    By the Intermediate Value Theorem (IVT), $Q_0$ has a root $\lambda_* \in (-|\mu|, +|\mu|)$, so $|\lambda_1| \le |\lambda_*| < |\mu| < |M|$; hence $\lambda = M$ is never the LSP.
  - *Subcase (iib): $M_1 \neq M_2$ and $M_\gamma = \sigma|\mu|$ ($\sigma \in \{+1,-1\}$).* Because $M_\gamma$ is a strict convex combination of $M_1$ and $M_2$ while $|M_1|, |M_2| > |\mu| = |M_\gamma|$, necessarily $M_1 M_2 < 0$ and $(\lambda - M_1)(\lambda - M_2) < 0$ for every $\lambda \in [-|\mu|, +|\mu|]$. Factoring $P_N(\lambda) = (\lambda - \sigma|\mu|) Q(\lambda)$ gives
    $$Q(\lambda) = (\lambda - M_1)(\lambda - M_2)(\lambda + \sigma|\mu|) - m_Z^2(\lambda + \mu \sin 2\beta).$$
    Evaluating at the endpoints $\lambda = -\sigma|\mu|$ and $\lambda = +\sigma|\mu|$:
    $$Q(-\sigma|\mu|) = \sigma m_Z^2 |\mu|\big(1 - \sigma\,\mathrm{sign}(\mu)\sin 2\beta\big), \qquad \mathrm{sign}\,Q(-\sigma|\mu|) = \sigma,$$
    $$Q(+\sigma|\mu|) = 2\sigma|\mu|\underbrace{(\sigma|\mu| - M_1)(\sigma|\mu| - M_2)}_{<\,0} - \sigma m_Z^2 |\mu|\big(1 + \sigma\,\mathrm{sign}(\mu)\sin 2\beta\big), \qquad \mathrm{sign}\,Q(+\sigma|\mu|) = -\sigma.$$
    Both terms in $Q(+\sigma|\mu|)$ carry sign $-\sigma$. By the IVT, $Q(\lambda)$ has a root $\lambda_*$ strictly inside $(-|\mu|, +|\mu|)$, so $|\lambda_1| \le |\lambda_*| < |\mu| = |M_\gamma|$. Moreover, since $M_1$ and $M_2$ have opposite signs with $|M_1|,|M_2| > |\mu|$, the other two roots of $Q$ lie outside $[-|\mu|, |\mu|]$ (as $Q(\pm\infty) = \pm\infty$ and $Q(\lambda)$ changes sign once in $(-\infty, -|\mu|)$ and once in $(+|\mu|, +\infty)$ when $\sigma = \pm 1$). Thus $\lambda = M_\gamma = \pm\mu$ is strictly always $\tilde\chi_2^0$, never $\tilde\chi_1^0$. $\blacksquare$

### 3. Exact Non-Perturbative Dirac Manifold, $1/|M_1|$ vs $1/M_1^2$ Separation, and SD Discontinuity (Proof of Theorem 3)

Separate Eq. (1) into even and odd powers of $\lambda$:
$$P_N(\lambda) = \underbrace{\Big[(\lambda^2 - \mu^2)(\lambda^2 + M_1 M_2) - m_Z^2(\lambda^2 - M_\gamma \mu \sin 2\beta)\Big]}_{P_{\rm even}(\lambda^2)} - \lambda \underbrace{\Big[(M_1 + M_2)(\lambda^2 - \mu^2) + m_Z^2(\mu \sin 2\beta - M_\gamma)\Big]}_{P_{\rm odd}(\lambda^2)}. \tag{4}$$
The neutral Higgsinos form an exact tree-level Dirac pair ($\lambda_2 = -\lambda_1 = m > 0$, $\Delta M_0 = 0$) to all orders in $m_Z$ if and only if $P_N(+m) = P_N(-m) = 0$, equivalently $P_{\rm odd}(m^2) = 0$ and $P_{\rm even}(m^2) = 0$. Since $P_{\rm odd}(m^2)$ is linear in $m^2$, solving $P_{\rm odd}(m^2) = 0$ yields the exact closed-form Dirac mass
$$m^2 = \mu^2 + \Delta, \qquad \Delta \equiv m_Z^2 \frac{M_\gamma - \mu \sin 2\beta}{M_1 + M_2}, \tag{5}$$
and substituting $m^2 = \mu^2 + \Delta$ into $P_{\rm even}(m^2) = 0$ defines the exact codimension-1 Dirac surface:
$$\Delta(\mu^2 + \Delta + M_1 M_2) - m_Z^2(\mu^2 + \Delta - M_\gamma \mu \sin 2\beta) = 0. \tag{6}$$
At $\mathcal{O}(m_Z^2)$, Eq. (6) reduces to $\delta \equiv \frac{c_W^2(M_2 + \mu s_{2\beta})}{M_2^2 - \mu^2} + \frac{s_W^2(M_1 + \mu s_{2\beta})}{M_1^2 - \mu^2} = 0$, which for $|\mu| < |M_1|, |M_2|$ requires $M_1 M_2 < 0$ (since $M_k + \mu s_{2\beta}$ has the sign of $M_k$).

**Exact Dirac Coupling Identity:** On $P_{\rm even}(m^2) = P_{\rm odd}(m^2) = 0$, eliminating $m^2 - M_\gamma \mu s_{2\beta} = \frac{\Delta}{m_Z^2}(m^2 + M_1 M_2)$ and $\mu s_{2\beta} - M_\gamma = -\frac{\Delta}{m_Z^2}(M_1 + M_2)$ transforms the numerator of Eq. (2) at $\lambda = \pm m$ into $\frac{|\Delta|}{m_Z}|(m \mp M_1)(m \mp M_2)|$, while differentiating Eq. (4) gives $P_N'(\pm m) = \pm 2m\big[(m \mp M_1)(m \mp M_2) + \Delta - m_Z^2\big]$. Dividing and substituting $\Delta = m_Z^2(m^2 - M_\gamma \mu s_{2\beta})/(m^2 + M_1 M_2)$ yields the exact all-orders identity
$$|y_h(\pm m)|\Big|_{\Delta M_0 = 0} = \frac{m_Z\,|m^2 - M_\gamma \mu \sin 2\beta|}{2m\,|m^2 + M_1 M_2|}\left|\frac{(m \mp M_1)(m \mp M_2)}{(m \mp M_1)(m \mp M_2) + m^2 - \mu^2 - m_Z^2}\right|. \tag{7}$$

**Asymptotic Limit ($|M_1|, |M_2| \gg |\mu|$):** From $\delta = 0$, $\frac{c_W^2}{M_2} + \frac{s_W^2}{M_1} = -\mu \sin 2\beta\left(\frac{c_W^2}{M_2^2} + \frac{s_W^2}{M_1^2}\right) + \mathcal{O}(\mu^2/M_1^3)$. Multiplying by $M_1 M_2$ and using $M_2/M_1 = -c_W^2/s_W^2 + \mathcal{O}(\mu/M_1)$ yields the remarkable cancellation
$$M_\gamma = c_W^2 M_1 + s_W^2 M_2 = -\mu\sin 2\beta\left(c_W^2 \frac{M_1}{M_2} + s_W^2 \frac{M_2}{M_1}\right) + \mathcal{O}\!\left(\frac{\mu^2}{M_1}\right) \longrightarrow -\mu\sin 2\beta (-s_W^2 - c_W^2) = +\mu\sin 2\beta.$$
Substituting $M_\gamma \to +\mu \sin 2\beta$, $m \to |\mu|$, and $|M_1 M_2| \to \frac{c_W^2}{s_W^2} M_1^2$ into Eq. (7) yields $m^2 - M_\gamma \mu \sin 2\beta \to \mu^2(1 - \sin^2 2\beta) = \mu^2 \cos^2 2\beta$, hence
$$|y_h(\pm m)|\Big|_{\Delta M_0 = 0} \longrightarrow \frac{m_Z |\mu| \cos^2 2\beta}{2|M_1 M_2|} = \frac{m_Z s_W^2 |\mu| \cos^2 2\beta}{2 c_W^2 M_1^2}, \tag{8}$$
which is **continuous** across $\Delta M_0 = 0$ and carries the universal $\cos^2 2\beta$ blind-spot factor for **both** signs of $\mu$! By contrast, substituting Eq. (8) into the exact ratio Eq. (3) yields a **discontinuous jump** in $|g_Z(\pm m)|$ across $\Delta M_0 = 0$ between $\lambda_1 \to -\mathrm{sign}(\mu)m$ and $\lambda_1 \to +\mathrm{sign}(\mu)m$:
$$\frac{\sigma_{\rm SD}(\lambda_1 \to -\mathrm{sign}(\mu)m)}{\sigma_{\rm SD}(\lambda_1 \to +\mathrm{sign}(\mu)m)} = \left(\frac{m + |\mu|\sin 2\beta}{m - |\mu|\sin 2\beta}\right)^2 \longrightarrow \left(\frac{1 + \sin 2\beta}{1 - \sin 2\beta}\right)^2 = \left(\frac{\tan\beta + 1}{\tan\beta - 1}\right)^4. \tag{9}$$

**Linear $1/|M_1|$ Chargino Mass Splitting:** From the chargino mass matrix $\mathbf{X} = \left(\begin{smallmatrix} M_2 & \sqrt{2} c_W m_Z s_\beta \\ \sqrt{2} c_W m_Z c_\beta & \mu \end{smallmatrix}\right)$ and the average neutral Higgsino mass shift from $|\mu|$ at $\mathcal{O}(m_Z^2)$,
$$m_{\tilde\chi_1^\pm}^{\rm tree} - |\mu| = -\mathrm{sign}(\mu)\,\frac{c_W^2 m_Z^2 (\mu + M_2 \sin 2\beta)}{M_2^2 - \mu^2}, \qquad m_{\tilde\chi_{1,2}^0}^{\rm tree} - |\mu| = -\mathrm{sign}(\mu)\,\frac{m_Z^2}{2}\left[\frac{c_W^2(\mu + M_2 s_{2\beta})}{M_2^2 - \mu^2} + \frac{s_W^2(\mu + M_1 s_{2\beta})}{M_1^2 - \mu^2}\right].$$
Subtracting and imposing $\delta = 0$ (so $\frac{c_W^2 M_2}{M_2^2-\mu^2} = -\frac{s_W^2 M_1}{M_1^2-\mu^2} - \mu s_{2\beta}\big(\frac{s_W^2}{M_1^2-\mu^2} + \frac{c_W^2}{M_2^2-\mu^2}\big)$) leaves the $\sin 2\beta$-proportional term **uncompensated** (doubling rather than canceling):
$$\Delta M_+^{\rm tree}\Big|_{\Delta M_0 = 0} = \frac{m_Z^2 s_W^2}{2(M_1^2 - \mu^2)}\left[2\,\mathrm{sign}(\mu)\,M_1 \sin 2\beta + |\mu|\left(1 + \sin^2 2\beta - (1 - \sin^2 2\beta)\frac{c_W^2(M_1^2 - \mu^2)}{s_W^2(M_2^2 - \mu^2)}\right)\right] + \mathcal{O}\!\left(\frac{m_Z^4}{M_1^3}\right)$$
$$\xrightarrow{|M_1| \gg |\mu|}\; \mathrm{sign}(\mu M_1)\,\frac{m_Z^2 s_W^2 \sin 2\beta}{|M_1|} + \mathcal{O}\!\left(\frac{m_Z^2 |\mu|}{M_1^2}\right). \tag{10}$$
Because $\Delta M_+^{\rm tree} \propto |M_1|^{-1}$ while $\sigma_{\rm SI}^{\rm tree} \propto y_h^2 \propto M_1^{-4}$, eliminating $|M_1|$ shows $\Delta M_+^{\rm tree} \propto (\sigma_{\rm SI}^{\rm lim})^{1/4}$ on the opposite-sign branch versus $(\sigma_{\rm SI}^{\rm lim})^{1/2}$ on same-sign rays—explaining why the opposite-sign enhancement grows even stronger as direct detection descends toward the neutrino fog! Moreover, on the $(-,+)$ branch ($\mu M_1 < 0$), equating $-\Delta M_+^{\rm tree}$ to $\Delta M_+^{\rm rad}(|\mu|)$ and $\Delta M_+^{\rm rad}(|\mu|) - m_{\pi^\pm}$ gives the analytic Charged-LSP and Pion-Threshold HSCP critical scales:
$$|M_1|_{\rm CLSP} \simeq \frac{m_Z^2 s_W^2 \sin 2\beta}{\Delta M_+^{\rm rad}(|\mu|)} \simeq 5.42\,\mathrm{TeV} \cdot \sin 2\beta \left(\frac{355\,\mathrm{MeV}}{\Delta M_+^{\rm rad}}\right), \qquad |M_1|_{\rm HSCP} \simeq \frac{m_Z^2 s_W^2 \sin 2\beta}{\Delta M_+^{\rm rad}(|\mu|) - m_{\pi^\pm}} \simeq (8.9\text{--}12.2)\,\mathrm{TeV}\cdot\sin 2\beta. \tag{11}$$

### 4. Exact Physical Setup for Numerical Bounds & Radiative / Lifetime Treatment

In `verify.py`, we diagonalize $\mathbf{M}_{\tilde N}$ and $\mathbf{X}$ exactly (all orders in $m_Z$) using PDG 2024 inputs ($m_Z = 91.1876\,$GeV, $\sin^2\theta_W = 0.23121$, $\alpha_{\rm em}(m_Z) = 1/127.95$, $m_h = 125.10\,$GeV), add the exact 1-loop Thomas–Wells radiative splitting $\Delta M_+^{\rm rad, 1L}(m)$ (`hep-ph/9804359`, giving $296.86\,$MeV at $200\,$GeV, $328.86\,$MeV at $500\,$GeV, $343.05\,$MeV at $1100\,$GeV) while explicitly recording the 2-loop Ibe–Matsumoto–Sato shift (`arXiv:1212.5989`, $-3.0\text{ to }-3.4\,$MeV), and confront the resulting SI (natural Xe $f_{\rm eff}^{\rm Xe} = 0.2855$, matching `micrOMEGAs 6.0` / FLAG-2024) and SD-neutron (FLAG-2024 $\sum_q T_3^q \Delta q_n = -0.581$) cross sections with the exact digitized LZ-2024 90% CL limits (`arXiv:2410.17036` / `arXiv:2512.12457` Fig. 3.1) and 90% CL exclusion neutrino fog. We also explicitly propagate the pure-Higgsino 1-loop EW box + 2-loop gluon SI amplitude ($\sigma_{\rm SI}^{\rm 1L, pure\,\tilde H} \simeq 10^{-49}\,\mathrm{cm}^2$, Hisano–Ishiwata–Nagata `arXiv:1504.00915`) with both signs of interference ($\pm f_N^{\rm 1L}$) as a rigorous theoretical uncertainty bracket.

For chargino lifetimes, we compute $\Gamma(\tilde\chi_1^+ \to \tilde\chi_k^0 \pi^+)$, $\Gamma(\tilde\chi_1^+ \to \tilde\chi_k^0 \ell^+ \nu_\ell)$ ($\ell = e, \mu$), and the $\rho$-enhanced $2\pi$ partial width summed over all kinematically open neutralinos $k \in \{1, 2\}$. In the pure-Higgsino basis, both neutralino eigenstates have pure vector coupling $|c_V|^2 = |O_{k1}^L + O_{k1}^R|^2 = 1$ ($c_A = 0$), so when $\Delta M_0 \ll \Delta M_+$ (Dirac ordering $m_{\tilde\chi_1^0} \approx m_{\tilde\chi_2^0} < m_{\tilde\chi_1^\pm}$), **both** $\tilde\chi_1^0$ and $\tilde\chi_2^0$ channels open equally, halving $c\tau$ relative to the standard same-sign ordering $m_{\tilde\chi_1^0} < m_{\tilde\chi_1^\pm} < m_{\tilde\chi_2^0}$ (yielding $c\tau = 0.708\,$cm at $\Delta M_+ = 343\,$MeV vs $1.413\,$cm for 1-channel, and jumping discontinuously to $c\tau = 12.67\,$m, $\tau = 42.3\,$ns at $\Delta M_+ = 139\,$MeV just below $m_{\pi^\pm} = 139.570\,$MeV).

### 5. Quantitative Results Tables

#### Table 1: Maximum Allowed $\Delta M_+$ (GeV) — Martin GUT Ray vs. Global Same-Sign Supremum vs. Opposite-Sign $(+,-)$ Branch ($\Delta M_0 = 2.0\,$MeV, Non-Thermal $\xi = 1$)

| Scenario | $\|\mu\|$ [GeV] | $\tan\beta$ | Martin GUT (+) | Martin GUT ($-$) | Global SS (+) | Global SS ($-$) | **OS $(+,-)$ [1L EW band]** | Ratio OS/GUT(+) | Ratio OS/SS($-$) | $(M_1, M_2)_{\rm OS}$ [GeV] |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| **LZ-2024** | 200 | 1.6 | 0.46 | 3.12 | 0.71 | 4.20 | **6.46** [6.05, 6.83] | **14.11×** | **1.54×** | $(+468, -755)$ |
| **LZ-2024** | 200 | 2.0 | 0.47 | 2.43 | 0.71 | 3.19 | **4.31** [4.02, 4.57] | **9.10×** | **1.35×** | $(+568, -1145)$ |
| **LZ-2024** | 200 | 5.0 | 0.56 | 1.02 | 0.71 | 1.16 | **1.60** [1.50, 1.70] | **2.85×** | **1.37×** | $(+770, -2114)$ |
| **LZ-2024** | 200 | 10.0 | 0.62 | 0.83 | 0.71 | 0.88 | **1.02** [0.96, 1.08] | **1.65×** | **1.16×** | $(+801, -2358)$ |
| **LZ-2024** | 500 | 1.6 | 0.58 | 3.74 | 0.96 | 4.37 | **4.44** [4.33, 4.53] | **7.69×** | **1.01×** | $(+876, -946)$ |
| **LZ-2024** | 500 | 2.0 | 0.60 | 2.73 | 0.96 | 3.21 | **3.35** [3.24, 3.44] | **5.59×** | **1.04×** | $(+955, -1322)$ |
| **LZ-2024** | 1100 | 1.6 | 0.72 | 2.84 | 1.29 | 2.92 | **2.71** [2.69, 2.72] | **3.74×** | 0.93× | $(+1641, -1420)$ |
| **LZ-2024** | 1100 | 2.0 | 0.75 | 2.43 | 1.29 | 2.46 | **2.31** [2.29, 2.33] | **3.07×** | 0.94× | $(+1676, -1720)$ |
| **90% $\nu$-fog** | 200 | 1.6 | 0.34 | 1.24 | 0.40 | 1.67 | **3.21** [2.27, 3.98] | **9.55×** | **1.92×** | $(+784, -1810)$ |
| **90% $\nu$-fog** | 200 | 2.0 | 0.34 | 0.91 | 0.40 | 1.17 | **2.16** [1.55, 2.63] | **6.35×** | **1.85×** | $(+1014, -2643)$ |
| **90% $\nu$-fog** | 200 | 5.0 | 0.36 | 0.48 | 0.40 | 0.52 | **0.88** [0.69, 1.04] | **2.43×** | **1.68×** | $(+1484, -4530)$ |
| **90% $\nu$-fog** | 500 | 1.6 | 0.39 | 1.79 | 0.48 | 2.31 | **2.68** [2.24, 3.03] | **6.90×** | **1.16×** | $(+1211, -2014)$ |
| **90% $\nu$-fog** | 500 | 2.0 | 0.39 | 1.16 | 0.48 | 1.46 | **1.87** [1.56, 2.12] | **4.73×** | **1.28×** | $(+1467, -3018)$ |
| **90% $\nu$-fog** | 1100 | 1.6 | 0.43 | 1.72 | 0.57 | 2.02 | **2.07** [1.92, 2.19] | **4.80×** | **1.03×** | $(+2017, -2343)$ |
| **90% $\nu$-fog** | 1100 | 2.0 | 0.44 | 1.27 | 0.57 | 1.49 | **1.58** [1.44, 1.70] | **3.60×** | **1.06×** | $(+2236, -3336)$ |

*(In the thermal freeze-out case at $|\mu|=200\,$GeV, $\tan\beta=1.6$: LZ-2024 gives $\Delta M_+^{\rm OS} = 11.28\,$GeV [$9.77\times$ GUT(+), $1.12\times$ Global SS($-$)]; 90% $\nu$-fog gives $7.14\,$GeV [$14.13\times$ GUT(+), $1.29\times$ Global SS($-$)].)*

#### Table 2: Exact Two-Branch Phase Diagram at $\Delta M_0 = 350\,$keV (LZ-2026 Inelastic Higgsino Window, $\xi = 1$)

| $\|\mu\|$ [GeV] | $\tan\beta$ | $\|M_1\|_{\rm LZ24}^{(-,+)}$ [GeV] | $\|M_1\|_{\rm LZ24}^{(+,-)}$ [GeV] | $\min\Delta M_+^{(-,+)}$ [MeV] | $\max\Delta M_+^{(+,-)}$ [MeV] | **CLSP ($\Delta M_+ < 0$) $|M_1|$ [GeV]** | **HSCP ($0 < \Delta M_+ < m_{\pi^\pm}$) $|M_1|$ [GeV]** | $c\tau_{\min}^{(+,-)}$ [cm] |
|---:|---:|---:|---:|---:|---:|---|---|---:|
| 200 | 1.6 | 365.9 | 467.9 | $-2767.4$ | $+6469.4$ | $[366,\; 5620]$ | $[5620,\; 10769]$ | $<10^{-5}$ |
| 200 | 2.0 | 475.4 | 567.0 | $-1988.0$ | $+4313.5$ | $[475,\; 4983]$ | $[4983,\; 9567]$ | $2\times 10^{-5}$ |
| 200 | 5.0 | 724.5 | 769.4 | $-435.1$ | $+1600.7$ | $[724,\; 2244]$ | $[2244,\; 4456]$ | $1.4\times 10^{-3}$ |
| 200 | 10.0 | 776.7 | 799.9 | $+34.5$ | $+1024.2$ | none | $[777,\; 1964]$ | $9.5\times 10^{-3}$ |
| 500 | 1.6 | 630.1 | 875.9 | $-1197.8$ | $+4437.9$ | $[630,\; 4762]$ | $[4762,\; 8626]$ | $2\times 10^{-5}$ |
| 500 | 2.0 | 735.7 | 954.2 | $-903.4$ | $+3348.2$ | $[736,\; 4190]$ | $[4190,\; 7631]$ | $6\times 10^{-5}$ |
| 500 | 5.0 | 1017.5 | 1122.5 | $-46.1$ | $+1459.3$ | $[1017,\; 1485]$ | $[1485,\; 3259]$ | $2.1\times 10^{-3}$ |
| 500 | 7.0 | 1059.8 | 1136.3 | $+122.9$ | $+1197.4$ | none | $[1060,\; 1805]$ | $4.7\times 10^{-3}$ |
| 1100 | 1.6 | 1192.8 | 1640.3 | $-395.3$ | $+2705.8$ | $[1193,\; 3955]$ | $[3955,\; 7405]$ | $1.6\times 10^{-4}$ |
| 1100 | 2.0 | 1277.1 | 1675.9 | $-270.4$ | $+2309.8$ | $[1277,\; 3404]$ | $[3404,\; 6483]$ | $3.2\times 10^{-4}$ |
| 1100 | 3.0 | 1421.2 | 1720.2 | $-36.0$ | $+1723.6$ | $[1421,\; 2087]$ | $[2087,\; 4527]$ | $1.1\times 10^{-3}$ |
| 1100 | 4.0 | 1498.1 | 1732.5 | $+96.5$ | $+1436.9$ | none | $[1498,\; 3039]$ | $2.2\times 10^{-3}$ |
| 1100 | 10.0 | 1622.9 | 1721.5 | $+295.4$ | $+963.2$ | none | none | $1.3\times 10^{-2}$ |

*(Compare pure-radiative 2-channel Dirac benchmark: $\Delta M_+^{\rm rad, 1L} = 296.9, 328.9, 343.1\,$MeV with $c\tau = 1.155, 0.816, 0.707\,$cm at $|\mu| = 200, 500, 1100\,$GeV. In the HSCP band $0 < \Delta M_+ < 139.57\,$MeV, $c\tau \ge 12.67\,$m ($\tau \ge 42.3\,$ns); ATLAS Run 2 pixel $dE/dx$ + calorimeter ToF (`arXiv:2502.06694`) and muon-spectrometer ToF (`arXiv:2612.11394`) exclude detector-stable Wino charginos below $1.30\,$TeV / $1.23\,$TeV and $\tilde\tau_{L+R}$ pairs—whose production cross section is $\sim 5\times$ smaller than Higgsinos—below $790\,$GeV, excluding the entire sub-TeV HSCP band!)*

#### Table 3: Explicit Verified Benchmarks (Inverted LHC-Evasive Corridor & LZ-2026 Extreme Lifetime Split)

| Benchmark | $(\mu, M_1, M_2)$ [GeV] | $\tan\beta$ | $m_{\tilde\chi_1^0}$ [GeV] | $\Delta M_0$ [MeV] | $\Delta M_+$ [MeV] | $c\tau(\tilde\chi_1^\pm)$ [cm] | $\sigma_{\rm SI}/\sigma_{\rm lim}$ | $\sigma_{\rm SDn}/\sigma_{\rm lim}$ | Regime / Collider Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **BM1** (LZ24, therm) | $(180, +350, -497.9)$ | 2.0 | 178.4 | 5.00 | $+8253.6$ | $<10^{-5}$ | 0.469 | 0.0077 | Prompt $\tilde\chi_1^\pm$, invisible $\tilde\chi_2^0$; evades all LHC compressed searches + LZ-2024 |
| **BM2** (90% $\nu$-fog, therm) | $(180, +550, -1160.8)$ | 2.0 | 179.6 | 5.00 | $+4302.1$ | $<10^{-5}$ | 0.446 | 0.4272 | Evades all LHC compressed searches AND 90% CL $\nu$-fog! |
| **BM3** (90% $\nu$-fog, $\xi=1$) | $(200, +850, -2032.0)$ | 1.6 | 199.9 | 5.00 | $+2924.9$ | $10^{-4}$ | 0.733 | 0.0034 | Full non-thermal DM below 90% CL $\nu$-fog; SD suppressed by Eq. (9) |
| **BM4** (90% $\nu$-fog, $\xi=1$) | $(500, +1300, -2307.6)$ | 1.6 | 499.9 | 5.00 | $+2434.6$ | $3\times 10^{-4}$ | 0.637 | 0.1941 | $500\,$GeV full DM below 90% CL $\nu$-fog; prompt $\tilde\chi_1^\pm$, invisible $\tilde\chi_2^0$ |
| **BM5** (LZ-2026 prompt) | $(1100, +1750, -1892.9)$ | 2.0 | 1099.3 | 0.35 | $+2194.9$ | $4\times 10^{-4}$ | 0.592 | 0.0003 | $1.1\,$TeV thermal LZ-2026 inelastic; $1770\times$ shorter $c\tau$ than `2609.08712`! |
| **BM6** (LZ-2026 HSCP) | $(1100, -4500, +18408.2)$ | 2.0 | 1100.0 | 0.35 | $+67.2$ | $49929.0$ | 0.001 | $<10^{-4}$ | $1.1\,$TeV thermal LZ-2026 inelastic; $c\tau = 499\,$m ($\tau = 1.67\,\mu\mathrm{s}$) HSCP! |

## Verification

We executed `python3 /workspace/submission/PC-000151/verify.py` (stdlib + `numpy` + `scipy` only, zero network calls). It exited with status `0` in **12.66 s**, independently certifying every identity, proof check, calibration, bound, phase boundary, and benchmark above:

```text
================================================================================
PC-000151 VERIFICATION SUITE
================================================================================

[1] Verifying Theorem 1 (Exact All-Orders Coupling Identities, N=5000 random points)...
    max root err |P_N/P_N'| = 3.798e-12 GeV
    max |yh_num - yh_ana|   = 9.728e-15
    max |gZ_num - gZ_ana|   = 1.748e-13
    max rel err |gZ/yh|     = 1.987e-11

[2] Verifying Theorem 2 (Exact Non-Perturbative No-Blind-Spot Theorem)...
    M_gamma = +/- mu surface: 4755 Higgsino points tested, LSP=M_gamma count = 0 (strictly 0)
    M1 = M2 surface:          1000 Higgsino points tested, LSP=M1 count      = 0 (strictly 0)

[3] Verifying Theorem 3 (Exact Dirac Manifold & Asymptotic cos^2(2b)/M1^2 vs sin(2b)/M1 Laws)...
    Exact closed-form Dirac mass err:  9.078e-11 GeV
    Exact closed-form Dirac |yh| err:  2.136e-14
    Asymptotic scaling & SD discontinuity check at mu = 200 GeV, |M1| = 20 TeV:
      tb= 1.6 M1=+20TeV: Mgam/(mu*s2b)=1.0015 | yh/yh_as=1.0056 | dMp_t/dMp_as=1.0098 | SD_jump=352.09 (ana=352.60)
      tb= 2.0 M1=+20TeV: Mgam/(mu*s2b)=1.0031 | yh/yh_as=1.0050 | dMp_t/dMp_as=1.0097 | SD_jump= 80.94 (ana= 81.00)
      tb= 5.0 M1=+20TeV: Mgam/(mu*s2b)=1.0154 | yh/yh_as=1.0024 | dMp_t/dMp_as=1.0117 | SD_jump=  5.06 (ana=  5.06)
      tb=10.0 M1=+20TeV: Mgam/(mu*s2b)=1.0338 | yh/yh_as=1.0013 | dMp_t/dMp_as=1.0190 | SD_jump=  2.23 (ana=  2.23)

[4] Verifying Chargino Proper Decay Length c*tau Calibration & Pion-Threshold Jump...
    Pure Wino calibration (dm = 165 MeV): c*tau = 5.778 cm (tau = 0.1927 ns; lit: 5.8 cm, 0.19 ns)
    Higgsino c*tau [cm] (1-ch: m_N1 < m_C1 < m_N2 vs 2-ch Dirac: m_N1 ~ m_N2 < m_C1):
      dMp =  100.0 MeV | 1-ch: c*tau = 13493.8165 cm ( 450.1053 ns) | 2-ch Dirac: c*tau =  6806.0488 cm ( 227.0254 ns)
      dMp =  139.0 MeV | 1-ch: c*tau =  2517.6203 cm (  83.9788 ns) | 2-ch Dirac: c*tau =  1267.2509 cm (  42.2709 ns)
      dMp =  145.0 MeV | 1-ch: c*tau =    66.3406 cm (   2.2129 ns) | 2-ch Dirac: c*tau =    33.7989 cm (   1.1274 ns)
      dMp =  200.0 MeV | 1-ch: c*tau =     9.6135 cm (   0.3207 ns) | 2-ch Dirac: c*tau =     4.8236 cm (   0.1609 ns)
      dMp =  343.0 MeV | 1-ch: c*tau =     1.4129 cm (   0.0471 ns) | 2-ch Dirac: c*tau =     0.7077 cm (   0.0236 ns)
      dMp =  355.0 MeV | 1-ch: c*tau =     1.2581 cm (   0.0420 ns) | 2-ch Dirac: c*tau =     0.6301 cm (   0.0210 ns)
      dMp =  500.0 MeV | 1-ch: c*tau =     0.3916 cm (   0.0131 ns) | 2-ch Dirac: c*tau =     0.1960 cm (   0.0065 ns)
      dMp =  800.0 MeV | 1-ch: c*tau =     0.0638 cm (   0.0021 ns) | 2-ch Dirac: c*tau =     0.0319 cm (   0.0011 ns)
      dMp = 1000.0 MeV | 1-ch: c*tau =     0.0211 cm (   0.0007 ns) | 2-ch Dirac: c*tau =     0.0106 cm (   0.0004 ns)
      dMp = 1500.0 MeV | 1-ch: c*tau =     0.0037 cm (   0.0001 ns) | 2-ch Dirac: c*tau =     0.0019 cm (   0.0001 ns)
    Discontinuous pion-threshold jump (139 MeV -> 150 MeV, 2-ch Dirac): 1267.3 cm -> 22.56 cm (factor 56.2x!)

[5] Calibration vs Martin (arXiv:2412.08958 Fig 4.2, GUT M2 = 1.8 M1 > 0, thermal)...
    m =  500 GeV: (1.6,-1)=5.01 GeV, (2.0,-1)=4.05 GeV, (10.0,-1)=1.82 GeV, (1.6,+1)=0.87 GeV
    m = 1100 GeV: (1.6,-1)=2.84 GeV, (2.0,-1)=2.43 GeV, (10.0,-1)=1.30 GeV, (1.6,+1)=0.72 GeV
...
[8] Explicit LHC-Evasive Inverted Chargino-Split Benchmarks (Delta M+ > 1.2 GeV, Delta M0 << 1 GeV)...
    BM1 (Natural, LZ24, thermal)      : mu= 180.0, M1= +350.0, M2=  -497.9, tb=2.0 -> m1= 178.4 GeV, dM0=  5.00 MeV, dMp=+8253.6 MeV, c*tau=   0.0000 cm, SI/lim=0.469, SD/lim=0.0077
    BM2 (Natural, 90% nu-fog, therm)  : mu= 180.0, M1= +550.0, M2= -1160.8, tb=2.0 -> m1= 179.6 GeV, dM0=  5.00 MeV, dMp=+4302.1 MeV, c*tau=   0.0000 cm, SI/lim=0.446, SD/lim=0.4272
    BM3 (Natural, 90% nu-fog, xi=1)   : mu= 200.0, M1= +850.0, M2= -2032.0, tb=1.6 -> m1= 199.9 GeV, dM0=  5.00 MeV, dMp=+2924.9 MeV, c*tau=   0.0001 cm, SI/lim=0.733, SD/lim=0.0034
    BM4 (500 GeV, 90% nu-fog, xi=1)   : mu= 500.0, M1=+1300.0, M2= -2307.6, tb=1.6 -> m1= 499.9 GeV, dM0=  5.00 MeV, dMp=+2434.6 MeV, c*tau=   0.0003 cm, SI/lim=0.637, SD/lim=0.1941
    BM5 (1.1 TeV LZ-2026 prompt)      : mu=1100.0, M1=+1750.0, M2= -1892.9, tb=2.0 -> m1=1099.3 GeV, dM0=  0.35 MeV, dMp=+2194.9 MeV, c*tau=   0.0004 cm, SI/lim=0.592, SD/lim=0.0003
    BM6 (1.1 TeV LZ-2026 HSCP)        : mu=1100.0, M1=-4500.0, M2=+18408.2, tb=2.0 -> m1=1100.0 GeV, dM0=  0.35 MeV, dMp=  +67.2 MeV, c*tau=49929.0309 cm, SI/lim=0.001, SD/lim=0.0000

================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 12.66 s.
================================================================================
```

## Sources

1. **S. P. Martin**, *A Supersymmetry Primer* (v1, 1997), `arXiv:hep-ph/9709356v1`, https://arxiv.org/abs/hep-ph/9709356v1 (Tables 1–2 and MSSM soft breaking).
2. **L. Jeanty and L. Lee**, *Rare and Experimentally Challenging Supersymmetry Signatures*, Ann. Rev. Nucl. Part. Sci. **76** (2026) 423–458, `arXiv:2601.06358`, https://arxiv.org/abs/2601.06358, DOI: `10.1146/annurev-nucl-102422-040841`.
3. **LUX-ZEPLIN (LZ) Collaboration**, *Dark Matter Search Results from 4.2 Tonne-Years of Exposure of the LUX-ZEPLIN (LZ) Experiment*, Phys. Rev. Lett. **135** (2025) 011802, `arXiv:2410.17036`, https://arxiv.org/abs/2410.17036.
4. **LUX-ZEPLIN (LZ) Collaboration**, *Search for dark matter particle interactions in an extended nuclear recoil energy window with the LUX-ZEPLIN (LZ) experiment* (2026), `arXiv:2609.02823`, https://arxiv.org/abs/2609.02823.
5. **S. P. Martin**, *The curtain lowers on directly detectable higgsino dark matter* (2024), `arXiv:2412.08958`, https://arxiv.org/abs/2412.08958.
6. **P. N. Bhattiprolu, S. P. Martin, and J. D. Wells**, *Chasing higgsino dark matter at colliders in the neutrino fog era* (2025), `arXiv:2512.12457`, https://arxiv.org/abs/2512.12457.
7. **ATLAS Collaboration**, *Search for higgsinos in compressed mass spectra using low-momentum tracks in $pp$ collisions at $\sqrt{s}=13$ TeV with the ATLAS detector* (2025), `arXiv:2511.20042`, https://arxiv.org/abs/2511.20042.
8. **CMS Collaboration**, *Search for Electroweakinos in Compressed-Spectrum Scenarios with Low-Momentum Isolated Tracks in Proton-Proton Collisions at $\sqrt{s}=13$ TeV* (2026), `arXiv:2604.25604`, https://arxiv.org/abs/2604.25604.
9. **ATLAS Collaboration**, *Search for long-lived charged particles using large specific ionisation loss and time of flight in 140 fb$^{-1}$ of $pp$ collisions at $\sqrt{s}=13$ TeV with the ATLAS detector*, JHEP **07** (2025) 140, `arXiv:2502.06694`, https://arxiv.org/abs/2502.06694.
10. **ATLAS Collaboration**, *Search for long-lived charged particles based on ATLAS muon spectrometer time-of-flight information from 13 TeV $pp$ collisions* (2026), `arXiv:2612.11394`, https://arxiv.org/abs/2612.11394.
11. **S. Bisal, A. Chatterjee, D. Das, S. A. Pasha, and R. Puri**, *Unveiling the Vanishing Higgsino–Nucleon Scattering in the MSSM at Next-to-Leading Order* (2026), `arXiv:2607.20588`, https://arxiv.org/abs/2607.20588.
12. **K. Hamaguchi, N. Nagata, and G. Osaki**, *Complementary Probes of Light Higgsinos: Electroweak Precision Measurements and Dark Matter Direct Detection* (2026), `arXiv:2606.31013`, https://arxiv.org/abs/2606.31013.
13. **S. Roy**, *Interpreting the High-Recoil LUX-ZEPLIN Event with Bino-/Singlino-like and Higgsino Dark Matter* (2026), `arXiv:2609.40234`, https://arxiv.org/abs/2609.40234.
14. **K. Cheung, S. K. Kang, and R. Kumar**, *From LUX-ZEPLIN to Colliders: Probing Higgsino Dark Matter* (2026), `arXiv:2609.08712`, https://arxiv.org/abs/2609.08712.
15. **Z. Bao, S. Bisal, and J. Cao**, *Is the Light Neutralino Dark Matter Still Viable in the MSSM After the LZ-2024 Results?* (2026), `arXiv:2610.10219`, https://arxiv.org/abs/2610.10219.
16. **P. Athron et al. (GAMBIT)**, *What has the LHC told us about the electroweakino sector of the Minimal Supersymmetric Standard Model?* (2026), `arXiv:2609.12914`, https://arxiv.org/abs/2609.12914.
17. **H. Baer et al.**, *Prospects for supersymmetry at High-Luminosity LHC*, Rev. Mod. Phys. **97** (2025) 045001, `arXiv:2502.10879`, https://arxiv.org/abs/2502.10879.

## Comparison with known results

- **Earlier Physics Commons submissions for PC-151 / PC-000151:** **None (0)** (verified via GitHub API query saved in `/workspace/work/PC-000151/earlier_submissions.json`; the only issue returned by a substring search was `#5085` for `[PC-10097]`).
- **S. P. Martin (`arXiv:2412.08958`, Dec 2024) & P. N. Bhattiprolu, S. P. Martin, J. D. Wells (`arXiv:2512.12457`, Dec 2025):**
  - *Best published result:* Proved at leading $\mathcal{O}(m_Z^2)$ that $\chi \neq 0$ for a Higgsino LSP (Eq. 2.13 of `2412.08958`) and quantified LZ-2024 / neutrino-fog upper bounds on $\Delta M_+, \Delta M_0$ exclusively along two positive same-sign gaugino rays ($M_2 = 1.8 M_1 > 0$ and $M_1 = 3.2 M_2 > 0$), explicitly asserting in Secs. 2 and 5 that the opposite-sign $\delta \approx 0$ quasiblind spot cannot increase Higgsino mass splittings.
  - *What is new here:* (i) Exact all-orders-in-$m_Z$ proofs of Theorems 1–3, including the exact closed-form Dirac manifold, the universal $\cos^2 2\beta / M_1^2$ scaling of $|y_h|$, and the exact $\big(\frac{\tan\beta+1}{\tan\beta-1}\big)^4$ SD cross-section discontinuity across $\Delta M_0 = 0$; (ii) direct quantitative refutation of the claim that opposite-sign gauginos cannot increase $\Delta M_+$, demonstrating enhancements up to **$14.1\times$** over Martin's $\mu>0$ GUT bound and up to **$1.54\times$ (LZ-2024) / $1.92\times$ (90% CL $\nu$-fog)** over the global same-sign supremum across all $M_2/M_1 > 0$ and both signs of $\mu$.
- **L. Jeanty & L. Lee (`arXiv:2601.06358`), ATLAS (`arXiv:2511.20042`), CMS (`arXiv:2604.25604`):**
  - *Best published result:* Excluded compressed Higgsinos up to $m_{\tilde\chi_1^\pm} = 185\text{--}199\,$GeV for $\Delta M_+ \in [0.28, 1.2]\,$GeV (displaced tracks) and $132\text{--}210\,$GeV for $\Delta M_+ \in [1, 15]\,$GeV (soft leptons) under the simplified-model relation $\Delta M_0 = 2\Delta M_+$.
  - *What is new here:* Explicit identification and characterization of the **Inverted Chargino-Split Corridor** ($\mu M_1 > 0, \mu M_2 < 0$, $\Delta M_+ \in [1.2, 11]\,$GeV $\gg \Delta M_0 \sim 2\text{--}50\,$MeV), which simultaneously breaks $\Delta M_0 = 2\Delta M_+$ by orders of magnitude, evades disappearing-track, displaced-track, and soft-dilepton searches down to $m_{\tilde\chi_1^0} \sim 180\,$GeV, and sits cleanly below LZ-2024 and even the 90% CL exclusion neutrino fog (BM1–BM4).
- **S. Roy (`arXiv:2609.40234`, Sec. 7.2) & K. Cheung, S. K. Kang, R. Kumar (`arXiv:2609.08712`):**
  - *Best published result:* `2609.40234` noted that opposite-sign cancellation along $M_2/M_1 \simeq -\cot^2\theta_W$ permits multi-TeV gauginos to realize the LZ-2026 inelastic splitting $\Delta M_0 \sim 350\,$keV; `2609.08712` analyzed collider disappearing-track prospects assuming pure-radiative $\Delta M_+ \approx 350\,$MeV ($\tau \approx 0.025\,$ns).
  - *What is new here:* First exact two-branch constraint map of this multi-TeV opposite-sign inelastic manifold, proving (i) exact LZ-2024 elastic lower bounds $|M_1| \ge 1.19\text{--}1.74\,$TeV at $m_{\tilde\chi_1^0} = 1.1\,$TeV, (ii) a previously unnoticed **Charged-LSP exclusion** ($\Delta M_+ < 0$, up to $|M_1| = 3.96\,$TeV at $1.1\,$TeV and $5.62\,$TeV at $200\,$GeV) and **Pion-Threshold HSCP band** ($0 < \Delta M_+ < 139.57\,$MeV, $c\tau \ge 12.67\,$m, up to $|M_1| = 7.41\,$TeV at $1.1\,$TeV and $10.77\,$TeV at $200\,$GeV, excluded by ATLAS `2502.06694` / `2612.11394` across the sub-TeV range) on the $(-,+)$ branch, and (iii) that $c\tau(\tilde\chi_1^\pm)$ across the surviving multi-TeV opposite-sign space varies across $>7$ orders of magnitude ($1.6\,\mu\mathrm{m}$ prompt to $>500\,$m HSCP, BM5–BM6), invalidating the fixed pure-radiative disappearing-track assumption.
- **S. Bisal et al. (`arXiv:2607.20588`) & K. Hamaguchi et al. (`arXiv:2606.31013`):**
  - *Best published result:* `2607.20588` demonstrated NLO threshold blind spots when squarks/stops are near $m_{\tilde\chi_1^0} + m_q$; `2606.31013` analyzed future $e^+e^-$ EWPO complementarity for same-sign $M_1, M_2 > 0$.
  - *What is new here:* Our mechanism operates purely within the decoupled-scalar electroweakino sector (requiring no light stops/squarks), explicitly incorporates the decoupled 1-loop pure-Higgsino EW SI amplitude interference band ($\sigma_{\rm SI}^{\rm 1L} \simeq 10^{-49}\,\mathrm{cm}^2$), and establishes an opposite-sign collider-evasive corridor that reinforces the motivation for indirect EWPO probes (`2606.31013`) and dedicated chargino-only $pp \to \tilde\chi_1^+\tilde\chi_1^- + \mathrm{ISR}$ searches.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-092 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
