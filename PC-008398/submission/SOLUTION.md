# Analytic Third-Order pNRQED Bound-State Assembly, Three-Loop IR Anomalous Dimension, and Scheme-Matched Reduction of the Parapositronium Width Constant $D_p$ (Beyond Issue #12999)

## Result

For isolated ground-state parapositronium ($1^1S_0$), expand the total photonic annihilation width $\Gamma = \Gamma_{2\gamma} + \Gamma_{4\gamma} + \cdots$ relative to the leading two-photon width $\Gamma_0 = m_e \alpha^5 / 2$ in powers of $\alpha$ and $L = \ln(1/\alpha)$:
$$\frac{\Gamma}{\Gamma_0} = 1 + A_p \frac{\alpha}{\pi} + 2\alpha^2 L + B_p \left(\frac{\alpha}{\pi}\right)^2 - \frac{3\alpha^3}{2\pi} L^2 + C_p \frac{\alpha^3}{\pi} L + D_p \left(\frac{\alpha}{\pi}\right)^3 + \mathcal{O}(\alpha^4),$$
with $A_p = \frac{\pi^2}{4} - 5$, $B_p = B_{2\gamma} + B_{4\gamma} = 5.405271852403\ldots$, and $C_p = -\frac{533}{90} - 10\ln 2 + \frac{\pi^2}{2}$.

Going strictly beyond both published literature and the previously accepted Physics Commons submission **GitHub issue #12999 (PC-7019)**—which already established the gauge-invariant, UV/IR-finite three-loop vacuum-polarization pieces $D_p(\mathrm{VP}_{1\times 1}) = +0.0437990157338(1)$, $D_p(\mathrm{VP}_{2,\mathrm{irr}}) = +1.580009342221(1)$, their sum $D_p(\mathrm{VP}_2) = +1.623808357955(1)$, and $D_p(\mathrm{LbL}\times\mathrm{VP}_1) = +1.5012(10)$ (completing $D_p^{(N_f^2)} = +1.5450(10)$)—we derive in closed analytic form the complete third-order $1^1S_0$ potential-NRQED (pNRQED) bound-state, derivative, interference, and three-loop IR renormalization structure in the **'t Hooft–Veltman $\overline{\mathrm{MS}}$ (HV-$\overline{\mathrm{MS}}$) scheme** at $\mu = m_e$:

1. **Analytic third-order $1^1S_0$ (and general $n^1S_0$) non-Coulomb bound-state constant (new):**
   $$D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e) = \left(-\frac{71}{20} - \frac{13}{3}\ln 2 + \frac{1}{2}\ln^2 2\right)\pi^2 - \frac{253}{864}\pi^4 = -90.834598598668\ldots$$
   (with non-annihilation NDR-minus-HV scheme shift $+\frac{\pi^2}{2} = +4.934802200545\ldots$; excited-state values $D_p^{(nC,\,n^1S_0,\,\mathrm{HV})}(m_e) = -74.782140252, -68.460074722, -65.179646338$ for $n = 2, 3, 4$, with exact $n$-dependent single-logarithm coefficient $C_p(n) = C_p(1) + 3(S_1(n) - 1 - \ln n) + 6(1 - n^{-1}) - \frac{4}{3}(1 - n^{-2})$ and exact rational $n$-independence of the hard $\mu$-running across $n = 1, 2, 3, 4$).
2. **Scheme-matched $\mathcal{O}(\alpha v^2)$ derivative and $1\mathrm{L}\times 2\mathrm{L}$ interference cross-terms in $D_p$ (new assembly in HV-$\overline{\mathrm{MS}}$):**
   $$D_p^{(\mathrm{deriv})}(m_e) = \left(-\frac{49}{36} + \frac{2}{3}\ln 2\right)\pi^2 + \frac{5}{48}\pi^4 = +1.273877746019\ldots,$$
   $$D_p^{(\mathrm{cross},\,f_2)}(m_e) = -\frac{165}{8}\pi^2 + \frac{33}{32}\pi^4 = -103.107465643653\ldots, \qquad D_p^{(\mathrm{cross},\,c_2)}(m_e) = A_p\operatorname{Re} c_p^{(2)}(m_e) = +51.252863376765\ldots.$$
   The analytic soft/potential/derivative/$f_2$-cross sum is
   $$D_p^{(\mathrm{an,HV})}(m_e) = \left(-\frac{9193}{360} - \frac{11}{3}\ln 2 + \frac{1}{2}\ln^2 2\right)\pi^2 + \frac{91}{108}\pi^4 = -192.668186496302\ldots,$$
   and including $D_p^{(\mathrm{cross},\,c_2)}(m_e)$ gives our complete new HV-$\overline{\mathrm{MS}}$ soft/derivative/cross assembly $-141.415323119537\ldots$.
3. **Exact three-loop multiplicative IR renormalization constant $\tilde{Z}_{p,2\gamma}(\epsilon)$ and complete $\mu$-running of $c_p^{(3),\mathrm{ren}}(\mu)$ (new):**
   $$\tilde{Z}_{p,2\gamma}(\epsilon) = 1 + \left(\frac{\alpha}{\pi}\right)^2\frac{\pi^2}{4\epsilon} + \left(\frac{\alpha}{\pi}\right)^3\pi^2\left[\frac{5}{144\epsilon^2} + \left(\frac{347}{720} - \frac{3}{4}\ln 2 + \frac{5}{48}\ln\frac{\mu^2}{m_e^2} + i\frac{\pi}{8}\right)\frac{1}{\epsilon}\right] + \mathcal{O}(\alpha^4),$$
   (where the imaginary $2\gamma$-cut pole $+i\frac{\pi^3}{8\epsilon}$ cancels $-i\frac{\pi^3}{8\epsilon}$ in $\operatorname{Im} c_p^{(3),\mathrm{bare}}$ and drops out identically of $|\tilde{Z}_{p,2\gamma}|^2$ and $2\operatorname{Re} c_p^{(3),\mathrm{ren}}$ at $\mathcal{O}(\alpha^3)$),
   $$2\operatorname{Re} c_p^{(3),\mathrm{ren}}(\mu) = 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e) + \pi^2\left[-\frac{5}{4}L_m^2 + \left(-\frac{47}{60} + 9\ln 2 - \frac{\pi^2}{4}\right)L_m\right], \qquad L_m = \ln\frac{\mu}{m_e},$$
   together with the exact finite shift between the $\overline{\mathrm{MS}}$-renormalized matching coefficient $c_p^{(3),\mathrm{ren}}(m_e)$ and the naively pole-subtracted bare hard amplitude $\operatorname{fin}[c_p^{(3),\mathrm{bare}}(m_e)]$:
   $$c_p^{(3),\mathrm{ren}}(m_e) - \operatorname{fin}\!\big[c_p^{(3),\mathrm{bare}}(m_e)\big] = +\frac{\pi^2}{4}\,c_p^{(1,\epsilon)}(m_e) = \frac{\pi^2}{4}\left(-1 + \frac{\pi^2}{4} + 4\ln 2 + \frac{7}{4}\zeta_3\right) = +15.652179472740\ldots$$
   ($+31.304358945481\ldots$ in $D_p$).
4. **Complete, testable, scheme-matched reductions of $D_p$ at $\mu = m_e$ (HV-$\overline{\mathrm{MS}}$):**
   - **Pure EFT + $4\gamma$ reduction** (combining our new $-141.415323120$ with published $D_p^{(us)} = +186.1861(168)$ and $D_p^{(4\gamma)} = -3.9772(1646)$; independent of issue #12999):
     $$D_p = +40.7936(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e) = +72.0979(1654) + 2\operatorname{Re}\,\operatorname{fin}\!\big[c_p^{(3),\mathrm{bare}}(m_e)\big].$$
   - **After separating issue #12999's $D_p(\mathrm{VP}_2) = +1.623808357955(1)$** (credited to #12999; independently reproduced to 14 digits in `verify.py`):
     $$D_p = +42.4174(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,non\text{-}VP}_2}(m_e) = +73.7217(1654) + 2\operatorname{Re}\,\operatorname{fin}\!\big[c_p^{(3),\mathrm{bare,\,non\text{-}VP}_2}(m_e)\big].$$
   - **After separating all three-loop hard subsets from issue #12999** ($D_p(\mathrm{VP}_2) + D_p(\mathrm{LbL}\times\mathrm{VP}_1) = +3.1250(10)$, credited to #12999):
     $$D_p = +43.9186(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e) = +75.2229(1654) + 2\operatorname{Re}\,\operatorname{fin}\!\big[c_p^{(3),\mathrm{bare,\,rem}}(m_e)\big].$$

| Component of $D_p$ ($\mu = m_e$, HV-$\overline{\mathrm{MS}}$) | Value in $(\alpha/\pi)^3$ units | Attribution / Status |
| :--- | :---: | :--- |
| $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)$ | $-90.834598599$ | **New in this submission** |
| $D_p^{(\mathrm{deriv})}(m_e)$ | $+1.273877746$ | **New assembly in $D_p$** (from Jia et al. `1104.1418`, Guo et al. `1104.3138`) |
| $D_p^{(\mathrm{cross},\,f_2)}(m_e)$ | $-103.107465644$ | **New in this submission** |
| $D_p^{(\mathrm{cross},\,c_2)}(m_e)$ | $+51.252863377$ | **New in this submission** (using Abreu et al. `2206.03848`) |
| **Subtotal: New HV-$\overline{\mathrm{MS}}$ EFT/cross assembly** | **$-141.415323120$** | **New in this submission** |
| $D_p^{(us)}(m_e) = \pi^2 \delta_o^{us}$ | $+186.186139 \pm 0.016778$ | Published (Baker et al. `1402.0876` Eq. (14)) |
| $D_p^{(4\gamma)}$ | $-3.977234 \pm 0.164575$ | Published (Adkins & Pfahl 1999; Lee & Mingulov `1712.05173` Eq. (22)) |
| **Subtotal: Pure EFT + $4\gamma$ (excl. all 3L hard)** | **$+40.7936 \pm 0.1654$** | **New scheme-matched reduction** (independent of #12999) |
| $D_p(\mathrm{VP}_{1\times 1}) + D_p(\mathrm{VP}_{2,\mathrm{irr}}) = D_p(\mathrm{VP}_2)$ | $+1.623808357955(1)$ | **Prior work: Issue #12999 (PC-7019)** (reproduced to 14 digits) |
| $D_p(\mathrm{LbL}\times\mathrm{VP}_1)$ | $+1.5012 \pm 0.0010$ | **Prior work: Issue #12999 (PC-7019)** |
| **Total known part of $D_p$ (incl. #12999)** | **$+43.9186 \pm 0.1654$** | Remaining open: $2\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e)$ |

## Claim

**partial result** — We present a complete bound-state, EFT, RG, and scheme-matched reduction strictly beyond issue #12999. We do **not** claim the full numerical value of $D_p$, nor do we claim as new any of the three-loop vacuum-polarization or $\mathrm{LbL}\times\mathrm{VP}_1$ numbers already computed in GitHub issue #12999 (PC-7019). Our claimed original contribution is the complete, direct, scheme-matched third-order $1^1S_0$ pNRQED calculation and reduction of $D_p$:
1. Exact analytic derivation of $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)$ from the $1^3S_1$ pNRQED base expression (`0705.4518`, `1312.4791`, `2409.05960`), including the explicit $d$-dimensional derivation of $v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon) = 2\frac{3}{3-2\epsilon}K_{2\gamma}(\epsilon)$ and proof that HV, CMY transverse averaging, and Abreu–Larin $\epsilon$-projection coincide identically.
2. Exact HV-$\overline{\mathrm{MS}}$ assembly of $D_p^{(\mathrm{deriv})}(m_e)$, $D_p^{(\mathrm{cross},\,f_2)}(m_e)$, and $D_p^{(\mathrm{cross},\,c_2)}(m_e)$.
3. Exact three-loop multiplicative IR renormalization constant $\tilde{Z}_{p,2\gamma}(\epsilon)$, complete RG running of $2\operatorname{Re} c_p^{(3),\mathrm{ren}}(\mu)$ (satisfying $\frac{d D_p(\mu)}{d\ln\mu} \equiv 0$ identically at $\mathcal{O}(\alpha^3)$), exact bare-vs-renormalized matching shift $+2(\frac{\pi^2}{4})c_p^{(1,\epsilon)}(m_e) = +31.304358945\ldots$, and end-to-end proof that all finite EFT constants share this same HV-$\overline{\mathrm{MS}}$ scheme.

The remaining open quantity is strictly the uncomputed hard three-loop $e^+e^-(1^1S_0) \to 2\gamma$ matching constant $2\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e)$ (pure-photonic $N_f^0$ three-loop diagrams plus the non-$\mathrm{VP}_2$ $N_f^1$ diagrams).

## Which open part

The full third-order constant $D_p$ was posed as open following the determination of $C_p$ (`hep-ph/0004267`, `hep-ph/0008099`) and restated as open by Cassidy (2023) after the two-loop $p\text{-Ps}\to 2\gamma$ calculation of Abreu et al. (`2206.03848`, `2211.08838`). Prior to this work:
- **Published literature** settled $D_p^{(4\gamma)} = -3.9772(1646)$ (Adkins & Pfahl 1999; Lee & Mingulov `1712.05173`), the spin-independent ultrasoft constant $\delta_o^{us} = 18.8646(17)$ (`1402.0876`), the $1^3S_1$ non-Coulomb pNRQED wavefunction (`0705.4518`, `1312.4791`, `2409.05960`), the $\mathcal{O}(\alpha v^2)$ short-distance coefficient $G({}^1S_0)$ (`1104.1418`, `1104.3138`), and the non-annihilation spin-singlet three-loop IR factor $\tilde{Z}_p$ (`2203.11231`).
- **GitHub issue #12999 (PC-7019)** settled the gauge-invariant three-loop hard subsets $D_p(\mathrm{VP}_{1\times 1}) = +0.0437990157338(1)$, $D_p(\mathrm{VP}_{2,\mathrm{irr}}) = +1.580009342221(1)$, $D_p(\mathrm{VP}_2) = +1.623808357955(1)$, and $D_p(\mathrm{LbL}\times\mathrm{VP}_1) = +1.5012(10)$ (complete $D_p^{(N_f^2)} = +1.5450(10)$).
- **Still open before this submission** were: (i) the complete third-order $1^1S_0$ non-Coulomb bound-state constant $D_p^{(nC)}$ (requiring the $d$-dimensional $1^1S_0$ non-annihilation and $2\gamma$-annihilation potentials through $\mathcal{O}(\epsilon)$); (ii) the scheme-matched assembly of $D_p^{(\mathrm{deriv})}$ and $D_p^{(\mathrm{cross})}$; (iii) the exact three-loop $\tilde{Z}_{p,2\gamma}$ (including the $2\gamma$ annihilation pole) and $\mu$-running of $c_p^{(3),\mathrm{ren}}(\mu)$; (iv) a complete, operational, scheme-consistent definition of the remaining hard constant $c_p^{(3),\mathrm{ren}}(m_e)$ tying all soft, potential, ultrasoft, and hard pieces together; and (v) the three-loop hard $e^+e^-(1^1S_0)\to 2\gamma$ master integrals for $N_f^0$ and non-$\mathrm{VP}_2$ $N_f^1$ diagrams.

This submission completely closes items (i)–(iv), leaving only item (v) open.

## Derivation

### 1. Complete HV-$\overline{\mathrm{MS}}$ Scheme Definition and Factorization of $\Gamma_{2\gamma}/\Gamma_0$

To ensure that the reduction $D_p = \text{const} + 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e)$ has precise, testable content (Reviewer Request #3), we fix every dimensional-regularization, UV, $\gamma_5$, and IR-subtraction convention upfront and prove that every component below obeys the exact same conventions:

1. **Dimensional regularization & $\overline{\mathrm{MS}}$ measure:** Work in $d = 4 - 2\epsilon$ spacetime ($d_s = 3 - 2\epsilon$ spatial) dimensions with loop measure $\tilde{\mu}^{2\epsilon}\frac{d^d k}{(2\pi)^d}$ where $\tilde{\mu}^2 = \frac{\mu^2 e^{\gamma_E}}{4\pi}$, equivalently factoring $S_\epsilon = (4\pi)^\epsilon e^{-\epsilon\gamma_E}$ per loop and setting $\alpha_B = S_\epsilon^{-1}\mu^{2\epsilon} Z_\alpha \alpha$. This is the identical convention of Beneke–Kiyo–Schuller (`0705.4518` fn. 2, `1312.4791`, `2409.05960`), Beneke–Kiyo–Penin (`0706.2733`), Jia et al. (`1104.1418`), Guo–Ma–Chao (`1104.3138`), Marquard et al. (`1401.3004`), Baker et al. (`1402.0876`), Egner et al. (`2203.11231`), and Abreu et al. (`2206.03848`, `2211.08838` Eqs. (3.1), (3.15), (3.19)).
2. **UV renormalization:** On-shell electron pole mass $m_e$ ($Z_m^{\mathrm{OS}}$), on-shell electron and photon wavefunctions ($Z_2^{\mathrm{OS}}$, $Z_3^{\mathrm{OS}}$), and on-shell fine-structure constant $\alpha$ ($\Pi_R(0) = 0$). In pure single-flavour QED ($n_l = 0, n_h = 1, C_F = 1, C_A = 0, T_F = 1$), the decoupled low-energy $\overline{\mathrm{MS}}$ coupling $\alpha^{(n_l=0)}(\mu)$ does not run ($\beta_0 = \beta_1 = \beta_2 = 0$) and equals the on-shell $\alpha$ to all orders ($Z_3^{\mathrm{OS}} \zeta_\alpha = 1$).
3. **$\gamma_5$ prescription (HV = CMY = Abreu–Larin):** Use the 't Hooft–Veltman (HV) definition $\gamma_5 = i\bar{\gamma}^0\bar{\gamma}^1\bar{\gamma}^2\bar{\gamma}^3$, which anticommutes with the 4D matrices $\bar{\gamma}^\mu$ ($\mu=0,1,2,3$) and commutes with the $(-2\epsilon)$-dimensional evanescent matrices $\hat{\gamma}^\mu$. As proved explicitly in Sections 2 and 3 below, for $e^+e^-(1^1S_0) \to 2\gamma$ this yields identically the same $d$-dimensional spin trace $T_s^{1^1S_0}$, the same $2\gamma$-annihilation factor $\frac{3}{3-2\epsilon}$, the same one-loop $\mathcal{O}(\epsilon)$ coefficient $c_p^{(1,\epsilon)}$, and the same two-loop finite remainder as both the CMY transverse average (`hep-ph/9910488` Eqs. (19)–(22)) and the Abreu–Larin $d$-dimensional $\epsilon$-projector (`2211.08838` Eq. (2.10)).
4. **Definition of $c_p^{\mathrm{bare}}(\epsilon)$ and $c_p^{\mathrm{ren}}(\mu)$:** Let $\mathcal{M}_{\mathrm{hard}}(e^-(p)e^+(p)\to 2\gamma)$ denote the UV-renormalized full-QED threshold amplitude evaluated at $p = (m_e, \mathbf{0})$ in the **pure-hard region** of the method of regions (all loop momenta $k \sim m_e$; scaleless potential/soft/ultrasoft integrals vanish in dim-reg), projected onto the HV/Larin $1^1S_0$ Born tensor $\mathcal{M}_0$:
   $$c_p^{\mathrm{bare}}(\epsilon) \equiv \frac{\mathcal{M}_{\mathrm{hard}}(e^+e^-(1^1S_0)\to 2\gamma)}{\mathcal{M}_0} = 1 + \sum_{k=1}^{\infty}\left(\frac{\alpha}{\pi}\right)^k c_p^{(k),\mathrm{bare}}(\epsilon).$$
   Following the standard multiplicative $\overline{\mathrm{MS}}$ NRQED current matching (`1401.3004` Eqs. (4)–(5), `2203.11231` Eqs. (3), (8), and `2211.08838` Eq. (4.1) with $\tilde{Z}_{p,2\gamma} \equiv \mathbf{Z}_{\mathrm{Coul.}}^{-1}$), the **$\overline{\mathrm{MS}}$-renormalized hard matching coefficient** is defined by multiplying by the pure-pole renormalization factor $\tilde{Z}_{p,2\gamma}(\epsilon)$:
   $$c_p^{\mathrm{ren}}(\mu) \equiv \lim_{\epsilon\to 0}\Big[\,\tilde{Z}_{p,2\gamma}(\epsilon)\,c_p^{\mathrm{bare}}(\epsilon)\,\Big] = 1 + \sum_{k=1}^{\infty}\left(\frac{\alpha}{\pi}\right)^k c_p^{(k),\mathrm{ren}}(\mu),$$
   $$\tilde{Z}_{p,2\gamma}(\epsilon) = 1 + \left(\frac{\alpha}{\pi}\right)^2 \tilde{Z}_p^{(2)}(\epsilon) + \left(\frac{\alpha}{\pi}\right)^3 \tilde{Z}_{p,2\gamma}^{(3)}(\epsilon) + \mathcal{O}(\alpha^4), \qquad \tilde{Z}_p^{(2)}(\epsilon) = +\frac{\pi^2}{4\epsilon}.$$
   Correspondingly, the $\overline{\mathrm{MS}}$-renormalized bound-state wavefunction at the origin is $|\psi_1(0;\mu)|_{\mathrm{ren}}^2 = \lim_{\epsilon\to 0}\big[|\tilde{Z}_{p,2\gamma}(\epsilon)|^{-2}\,|\psi_1(0)|_{\mathrm{bare}}^2\big]$ (i.e., subtracting the pure $1/\epsilon^2, 1/\epsilon$ UV poles of the pNRQED Green's function $G(E)$).
5. **Crucial distinction between $c_p^{(3),\mathrm{ren}}(m_e)$ and $\operatorname{fin}[c_p^{(3),\mathrm{bare}}(m_e)]$:** Expanding $c_p^{\mathrm{ren}} = \tilde{Z}_{p,2\gamma} c_p^{\mathrm{bare}}$ through $\mathcal{O}((\alpha/\pi)^3)$ gives
   $$c_p^{(1),\mathrm{ren}} = c_p^{(1),\mathrm{bare}}(0) = \frac{\pi^2}{8}-\frac{5}{2}, \qquad c_p^{(2),\mathrm{ren}} = \lim_{\epsilon\to 0}\!\left[c_p^{(2),\mathrm{bare}}(\epsilon) + \frac{\pi^2}{4\epsilon}\right],$$
   $$c_p^{(3),\mathrm{ren}}(\mu) = \lim_{\epsilon\to 0}\!\left[c_p^{(3),\mathrm{bare}}(\epsilon) + \tilde{Z}_p^{(2)}(\epsilon)\,c_p^{(1),\mathrm{bare}}(\epsilon) + \tilde{Z}_{p,2\gamma}^{(3)}(\epsilon)\right].$$
   Since $c_p^{(1),\mathrm{bare}}(\epsilon)$ is UV/IR-finite and purely real (`hep-ph/9910488` Table I; `2211.08838` Appendices A–B, $\overline{\mathcal{F}}_{\gamma\gamma,[1];F}^{(1)}$ at $\mu = m_e$),
   $$c_p^{(1),\mathrm{bare}}(\epsilon)\Big|_{\mu=m_e} = \left(\frac{\pi^2}{8}-\frac{5}{2}\right) + \epsilon\underbrace{\left(-1 + \frac{\pi^2}{4} + 4\ln 2 + \frac{7}{4}\zeta_3\right)}_{c_p^{(1,\epsilon)}(m_e)\,=\,+6.343589403041410\ldots} + \mathcal{O}(\epsilon^2),$$
   the cross-term $\tilde{Z}_p^{(2)}(\epsilon)\,c_p^{(1),\mathrm{bare}}(\epsilon) = \frac{\pi^2}{4\epsilon}c_p^{(1,0)} + \frac{\pi^2}{4}c_p^{(1,\epsilon)}$ shifts the finite part by an exact known constant:
   $$c_p^{(3),\mathrm{ren}}(m_e) = \operatorname{fin}\!\big[c_p^{(3),\mathrm{bare}}(m_e)\big] + \frac{\pi^2}{4}\,c_p^{(1,\epsilon)}(m_e) = \operatorname{fin}\!\big[c_p^{(3),\mathrm{bare}}(m_e)\big] + 15.652179472740\ldots$$
   Substituting $c_p^{\mathrm{bare}} = \tilde{Z}_{p,2\gamma}^{-1} c_p^{\mathrm{ren}}$ and $|\psi_1(0)|_{\mathrm{bare}}^2 = |\tilde{Z}_{p,2\gamma}|^2 |\psi_1(0)|_{\mathrm{ren}}^2$ into the physical two-photon width $\Gamma_{2\gamma}/\Gamma_0 = |c_p^{\mathrm{bare}}|^2 |\psi_1(0)|_{\mathrm{bare}}^2 / |\psi_1^{(0)}(0)|^2 + (\text{deriv})$ shows that the product $2 c_p^{(1)}(\epsilon)\tilde{Z}_p^{(2)}(\epsilon)$ cancels **identically to all orders in $\epsilon$** between $2 c_p^{(1)}(\epsilon)[c_p^{(2),\mathrm{bare}} + f_2^{\mathrm{bare}}]$ and $2 c_p^{(3),\mathrm{bare}}$:
   $$\left.\frac{\Gamma_{2\gamma}}{\Gamma_0}\right|_{\mathcal{O}(a^3)} = 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(\mu) + 2 c_p^{(1,0)}\!\left(\operatorname{Re} c_p^{(2),\mathrm{ren}}(\mu) + \frac{f_{2,p}^{nC,\mathrm{HV}}(\mu)}{16\pi^2}\pi^2\right) + \frac{f_{3,p}^{nC,\mathrm{HV}}(\mu) + f_{3,p}^{us}(\mu)}{64\pi^2}\pi^2 + D_p^{(\mathrm{deriv})}(\mu),$$
   with **no** explicit $c_p^{(1,\epsilon)}$ term when written in terms of $c_p^{(3),\mathrm{ren}}(m_e)$ (in exact agreement with `0705.4518` Eq. (9), `1401.3004` Eqs. (4)–(5), `1402.0876` Eq. (14), and `2203.11231` Eq. (3)), and an exact shift $+2(\frac{\pi^2}{4})c_p^{(1,\epsilon)} = +31.304358945481\ldots$ if written in terms of $\operatorname{fin}[c_p^{(3),\mathrm{bare}}(m_e)]$. (Note also that because $c_p^{(0)}=1$, $c_p^{(1)}$, and $\tilde{Z}_p^{(2)}$ are purely real, $\operatorname{Im} c_p^{(2)}$ enters only at $\mathcal{O}(\alpha^4)$, and the purely imaginary $2\gamma$-cut pole $i\frac{\pi^3}{8\epsilon}$ cancels identically between $\operatorname{Im} c_p^{(3),\mathrm{bare}}$ and $\operatorname{Im}\delta\psi_1(0)/\psi_1^{(0)}(0)$ without affecting $\operatorname{Re} c_p^{(3),\mathrm{ren}}$ or $D_p$.)

---

### 2. Direct $d$-Dimensional Derivation of $v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon)$ and the Factor $\frac{3}{3-2\epsilon}$

We address Reviewer Request #2b directly from the Feynman rules for the one-loop $s$-channel $e^-(p)e^+(p) \to 2\gamma^*(q, 2p-q) \to e^-(p)e^+(p)$ box and crossed-box diagrams at threshold $p = (m_e, \mathbf{0})$ in $d = 4 - 2\epsilon$ dimensions:

1. **Exact off-shell $e^+e^- \to 2\gamma^*$ tensor:** Both fermion propagators carry the same momentum $p - q$ (or $q - p$) and therefore share the **identical** denominator $D_3 \equiv (p-q)^2 - m_e^2 = q^2 - 2p\cdot q$. The tree-level numerator for $e^-(p)e^+(p) \to \gamma^*(q,\mu)\gamma^*(2p-q,\nu)$ is
   $$N^{\mu\nu}(q) = \gamma^\nu(\not{p} - \not{q} + m_e)\gamma^\mu + \gamma^\mu(\not{q} - \not{p} + m_e)\gamma^\nu.$$
   In the Dirac representation, the non-relativistic $(2,1)$ lower-left block vanishes identically for $\mu = 0$ or $\nu = 0$ and for spatial indices equals $N^{ij}_{(2,1)}(q) = 2 q_k \sigma^{[j}\sigma^k\sigma^{i]}$. Projecting onto the HV spin-singlet state with non-relativistically normalized rest spinors ($u^\dagger u = v^\dagger v = 1$, $\gamma_5 = i\bar{\gamma}^0\bar{\gamma}^1\bar{\gamma}^2\bar{\gamma}^3$) restricts all Lorentz indices strictly to the 4D subspace ($\bar{q}_k$, $k \in \{1,2,3\}$) and gives
   $$M_{\mathrm{NR}}^{\mu\nu}(q) = 2\sqrt{2}\,i\,\epsilon^{\mu\nu 0 k}\bar{q}_k \qquad (\text{exact for arbitrary off-shell } q).$$
   By antisymmetry of $\epsilon^{\mu\nu 0 k}$ and $p = (m_e, \mathbf{0})$, $q_\mu M_{\mathrm{NR}}^{\mu\nu}(q) = (2p-q)_\nu M_{\mathrm{NR}}^{\mu\nu}(q) = 0$ identically, proving exact $d$-dimensional $R_\xi$ gauge invariance; likewise $M_{\mathrm{NR}}^{\mu\nu}\big|_{1^3S_1} \equiv 0$ for all three triplet polarizations by $C$-invariance (all four properties verified explicitly in `verify.py` Part 1.1 with $4\times 4$ Dirac spinors to $<6\times 10^{-14}$).
2. **Origin of the factor $\frac{3}{3-2\epsilon}$:** Contracting the incoming and outgoing annihilation tensors in the forward box diagram gives
   $$g_{\mu\mu'}g_{\nu\nu'} M_{\mathrm{NR,in}}^{\mu\nu}(q)\,M_{\mathrm{NR,out}}^{\mu'\nu'}(q) = +16\,|\bar{\mathbf{q}}|^2, \qquad |\bar{\mathbf{q}}|^2 = q_1^2 + q_2^2 + q_3^2.$$
   Meanwhile, all three propagators $D_1 = q^2$, $D_2 = (2p-q)^2$, $D_3 = q^2 - 2p\cdot q$ depend solely on $q_0$ and the full $(d-1)$-dimensional spatial length $\mathbf{q}^2 = \sum_{k=1}^{d-1} q_k^2$. By $SO(d-1)$ rotational invariance of the loop integral, every spatial component $q_k^2$ integrates to $\frac{1}{d-1}\mathbf{q}^2$, so summing over the 3 strictly 4D spatial components yields
   $$\tilde{\mu}^{2\epsilon}\int\frac{d^d q}{(2\pi)^d}\frac{|\bar{\mathbf{q}}|^2}{D_1 D_2 D_3^2} = \frac{3}{d-1}\,\tilde{\mu}^{2\epsilon}\int\frac{d^d q}{(2\pi)^d}\frac{\mathbf{q}^2}{D_1 D_2 D_3^2} = \frac{3}{3-2\epsilon}\,I_{2\gamma}.$$
3. **Equivalence of HV, CMY transverse average, and Abreu–Larin $\epsilon$-projector:** Antisymmetrizing CMY's transverse polarization-averaging tensor (`hep-ph/9910488` Eq. (22)) yields an exact algebraic cancellation of $(2-\epsilon)$:
   $$T_{[\mu\nu]}^{\alpha\beta} = \frac{d_\mu^\alpha d_\nu^\beta - d_\nu^\alpha d_\mu^\beta}{2(d-3)(d-2)} = \mathcal{P}_{\mathrm{Larin}}^{\alpha\beta}{}_{\mu\nu},$$
   which is algebraically identical to Abreu–Larin's $d$-dimensional $\epsilon$-projector (`2211.08838` Eq. (2.10)) for all $d = 4 - 2\epsilon$, and coincides with fixed-4D HV by $SO(d-2)$ invariance in the transverse plane. In Larin's representation $J_P = \frac{i}{3!}\epsilon_{abc}\psi^\dagger \sigma^{[a}\sigma^b\sigma^{c]}\chi$ in $d_s = 3 - 2\epsilon$ spatial dimensions, the singlet state norm is $\frac{1}{3!}\sum_{a,b,c}\epsilon_{abc}^2 = \binom{d_s}{3} = \frac{d_s(d_s-1)(d_s-2)}{6}$, while the $2\gamma$ box contraction gives $\sum_{i,j}(\epsilon_{ijk}q_k)(\epsilon_{ijk'}q_{k'}) = (d_s-1)(d_s-2)\mathbf{q}^2$; normalized per unit singlet state, the ratio is $\frac{(d_s-1)(d_s-2)/2}{d_s(d_s-1)(d_s-2)/6} = \frac{3}{d_s} = \frac{3}{3-2\epsilon}$ **identically** (verified by explicit index sums for $d_s = 3, 4, 5, 6, 7$ and by direct $8\times 8$ Clifford-algebra traces in $d = 6$, $d_s = 5 = 3_{\mathrm{bar}} + 2_{\mathrm{hat}}$, in `verify.py` Part 1.2).
4. **Exact evaluation of $I_{2\gamma}$ and Laurent expansion:** From $D_1 = q_0^2 - \mathbf{q}^2$, $D_2 = (2m_e - q_0)^2 - \mathbf{q}^2$, $D_3 = q_0^2 - 2m_e q_0 - \mathbf{q}^2 = \frac{1}{2}(D_1+D_2) - 2m_e^2$, we obtain the exact all-$d$ algebraic identity
   $$D_3^2 - D_1 D_2 = 4m_e^2\mathbf{q}^2 \quad\Longrightarrow\quad \frac{\mathbf{q}^2}{D_1 D_2 D_3^2} = \frac{1}{4m_e^2}\left(\frac{1}{D_1 D_2} - \frac{1}{D_3^2}\right).$$
   Evaluating the two elementary one-loop bubbles in $d = 4 - 2\epsilon$ dimensions (massless $s$-channel bubble at $s = 4m_e^2 + i0^+$ and massive tadpole derivative $1/D_3^2$) gives
   $$I_{2\gamma} = \frac{i}{64\pi^2 m_e^2}\left(\frac{\mu^2}{m_e^2}\right)^\epsilon K_{2\gamma}(\epsilon), \qquad K_{2\gamma}(\epsilon) \equiv e^{\gamma_E\epsilon}\Gamma(\epsilon)\left[4^{-\epsilon}e^{i\pi\epsilon}\frac{\Gamma(1-\epsilon)^2}{\Gamma(2-2\epsilon)} - 1\right].$$
   Combining the symmetry factor $\frac{1}{2!}$, vertices $(-ie)^4 = (4\pi\alpha)^2$, propagators $(-i)^2 i^2 = +1$, contraction $+16$, and $\frac{3}{3-2\epsilon}$ gives the non-relativistic annihilation amplitude $i\mathcal{M}_{2\gamma,\mathrm{NR}} = -i V_{2\gamma} = +i\frac{2\alpha^2}{m_e^2}\frac{3}{3-2\epsilon}(\frac{\mu^2}{m_e^2})^\epsilon K_{2\gamma}(\epsilon)$. Matching to the BKS normalization $V_{1/m^2} = -\frac{4\pi\alpha C_F}{m_e^2}\frac{\alpha}{4\pi}(\frac{\mu^2}{m_e^2})^\epsilon v_m^{(1)}(\epsilon) = -\frac{\alpha^2}{m_e^2}(\frac{\mu^2}{m_e^2})^\epsilon v_m^{(1)}(\epsilon)$ yields
   $$v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon) = 2\,\frac{3}{3-2\epsilon}\,K_{2\gamma}(\epsilon).$$
   As an independent all-$d$ unitarity check, $\operatorname{Im} K_{2\gamma}(\epsilon) = \pi\,e^{\gamma_E\epsilon}4^{-\epsilon}\frac{\Gamma(1-\epsilon)}{\Gamma(2-2\epsilon)} = \pi\frac{\Phi_2(d)}{\Phi_2(4)}$, so $\operatorname{Im} v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon) = 2\pi\frac{3}{3-2\epsilon}\frac{\Phi_2(d)}{\Phi_2(4)} = 2\pi\frac{\Gamma_0^{\mathrm{HV}}(d)}{\Gamma_0(4)}$ satisfies the $d$-dimensional optical theorem identically; dropping $\frac{3}{3-2\epsilon}$ violates unitarity at $\mathcal{O}(\epsilon)$ by $-\frac{2}{3}\epsilon$. Expanding symbolically to $\mathcal{O}(\epsilon)$ yields
   $$\operatorname{Re} v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon) = \big(4 - 4\ln 2\big) + \epsilon\left(\frac{32}{3} - \frac{32}{3}\ln 2 + 4\ln^2 2 - \frac{4}{3}\pi^2\right) + \mathcal{O}(\epsilon^2).$$
   Finally, note why only $\operatorname{Re} v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon)$ enters $D_p^{(nC)}$: in the amplitude formulation $|\psi_1(0)|^2 = |\psi_1^{(0)}(0)|^2(1 + 2\operatorname{Re}[\delta\psi_1/\psi_1^{(0)}] + \mathcal{O}(\alpha^6))$, the imaginary part $i\operatorname{Im} v_{m,p}^{(1,2\gamma)}$ drops out identically of $2\operatorname{Re}(\delta\psi_1/\psi_1^{(0)})$; equivalently, in the optical-theorem formulation $\Gamma(d)/\Gamma_0(d) = -2\operatorname{Im} E_1(d)/\Gamma_0(d)$, the factor $\operatorname{Im} v_{m,p}^{(1,2\gamma)}(\epsilon) \propto \Gamma_0(d)$ cancels identically between numerator and denominator to all orders in $\epsilon$.

---

### 3. Derivation of $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)$ from the $1^3S_1$ Base Expression

We address Reviewer Request #2a step by step from the published $1^3S_1$ pNRQED equations:

#### 3.1. Exact $1^3S_1$ Base Expression in Pure QED ($C_F = 1, C_A = 0, n_l = 0, \beta_0 = 0, T_F = 1, n_h = 1$)
In Beneke & Kiyo (`2409.05960` Eq. (C.2)), the bound-state wavefunction at the origin is expanded as $|\psi_n(0)|^2 = |\psi_n^{(0)}(0)|^2\big[1 + \frac{\alpha}{4\pi}f_1 + (\frac{\alpha}{4\pi})^2 f_2 + (\frac{\alpha}{4\pi})^3 f_3 + \cdots\big]$, where $f_k = f_k^C + f_k^{nC} + f_k^{us}$. In pure QED ($\beta_0 = \beta_1 = a_1 = a_2 = a_3 = 0$), the one-loop Coulomb potential vanishes identically ($\delta V_1 \equiv 0$), so $f_1^C = f_2^C = f_3^C \equiv 0$ and all mixed Coulomb/non-Coulomb double insertions (`2409.05960` Eq. (2.112)) vanish identically. Moreover, inspecting the one-loop soft $1/m^2$ potentials in Beneke, Kiyo & Schuller (`1312.4791` Eqs. (4.83)–(4.87)), all spin-dependent soft potentials (${\cal V}_{so}^{(\mathrm{soft})}, {\cal V}_{hf}^{(\mathrm{soft})}, {\cal V}_s^{(\mathrm{soft})}$) and ${\cal V}_p^{(\mathrm{soft})}$ vanish identically when $C_A = 0, n_l = 0$, leaving only the spin-independent ${\cal V}_\delta^{(\mathrm{soft})}$ (Eq. (4.83)), whose exact Laurent expansion gives $v_q^{(1)}(\epsilon) = -\frac{1}{3} + (2 - \frac{7\pi^2}{36})\epsilon$ (`1312.4791` Eq. (4.104)) and $v_p^{(1)}(\epsilon) = 0$ (Eq. (4.103)), $b_2^{(\epsilon)} = 0$.

For the $1^3S_1$ state in pure QED ($L_n = \ln\frac{\mu n}{m_e\alpha} = L_m + \ln n - \ln\alpha$, $L_m = \ln\frac{\mu}{m_e}$, $S_k = \sum_{j=1}^n j^{-k}$):
- **Second order (`2409.05960` Eq. (C.20)):**
  $$\frac{f_{2,3S1}^{nC}}{16\pi^2} = \frac{2}{3}L_n - \frac{15}{8n^2} + \frac{4}{3n} + \frac{22}{9} - \frac{2}{3}S_1 \;\xrightarrow{\,n=1\,}\; \frac{2}{3}L_1 + \frac{89}{72}.$$
- **Third-order logarithmic terms (`0705.4518` Eq. (32); `2409.05960` Eq. (C.21)):**
  $$\frac{f_{3,3S1}^{nC,\mathrm{log}}}{64\pi^2} = \frac{7}{6}L_n^2 + \left(-\frac{3}{2} + \frac{14}{3n} - \frac{7}{3}S_1 + \frac{2}{15}\right)L_n + \frac{1}{3}L_m L_n + \frac{1}{12}L_m^2 + \left(\frac{1}{12} + \frac{2}{3n} - \frac{1}{3}S_1 + \frac{1}{15}\right)L_m.$$
- **Third-order constant term (`0705.4518` Eqs. (33)–(34) with `1312.4791` Eqs. (4.103)–(4.105), reproducing `2409.05960` Eq. (C.22)):**
  $$\frac{c_{\psi,3}^{nC}(1^3S_1)}{64\pi^2} = \left[-\frac{137}{36} - \frac{49\pi^2}{432} - \frac{25}{6n} + \frac{35}{12n^2} + S_1\!\left(\frac{3}{2} - \frac{14}{3n} + \frac{7}{6}S_1\right) - \frac{7}{6}S_2\right] + \left(\frac{1}{15} + \frac{4}{15n} - \frac{2}{15}S_1\right) + \delta_\epsilon,$$
  where $\delta_\epsilon = \frac{1}{8}v_{m,3S1}^{(1,\epsilon)} + \frac{1}{12}v_q^{(1,\epsilon)} = \frac{1}{8}(-10 + \frac{\pi^2}{36}) + \frac{1}{12}(2 - \frac{7\pi^2}{36}) = -\frac{13}{12} - \frac{11\pi^2}{864}$. Adding $\delta_\epsilon$ shifts $-\frac{137}{36} - \frac{49\pi^2}{432}$ to $-\frac{44}{9} - \frac{109\pi^2}{864}$, reproducing `2409.05960` Eq. (C.22) for every $n \ge 1$. At $n = 1$ ($S_1 = S_2 = 1$):
  $$\frac{c_{\psi,3}^{nC}(1^3S_1)}{64\pi^2}\Bigg|_{n=1} = \left(-\frac{44}{9} - \frac{25}{6} + \frac{35}{12} + \frac{3}{2} - \frac{14}{3} + \frac{1}{5}\right) - \frac{109}{864}\pi^2 = -\frac{1639}{180} - \frac{109}{864}\pi^2.$$
  *(Benchmark check against Baker et al. `1402.0876` Eq. (14): adding the $1^3S_1$ cross-term $+\frac{85}{18}\pi^2$ and derivative term $-\frac{23}{18}\pi^2$ from `1401.3005` Eq. (1) + `0705.4518` Eq. (10) yields $(-\frac{1639}{180} + \frac{85}{18} - \frac{23}{18})\pi^2 = -\frac{1019}{180}\pi^2$, exact to $0/1$.)*

#### 3.2. Single-Insertion Master Formula from $G_0(E)^2$
In pure QED, the **entire** difference between $1^1S_0$ and $1^3S_1$ in $f_2^{nC}$ and $f_3^{nC}$ enters through single insertions of the local $1/m_e^2$ potentials $\Delta v_0(\epsilon) = v_{0,1S0}(\epsilon) - v_{0,3S1}(\epsilon)$ in `2409.05960` Eq. (2.107) and $\Delta v_m^{(1)}(\epsilon) = v_{m,p}^{(1,\mathrm{non\text{-}ann})}(\epsilon) + \operatorname{Re} v_{m,p}^{(1,2\gamma)}(\epsilon) - v_{m,3S1}^{(1)}(\epsilon)$ in `2409.05960` Eq. (2.110). Both enter through the operator $J[0; w(\epsilon)] = w(\epsilon)\,G_0(E)^2$ (`2409.05960` Eq. (2.51)). Expanding the Coulomb Green's function (`2409.05960` Eq. (2.53)),
$$G_0(E) = \frac{m_e^2\alpha}{4\pi}\left[\frac{1}{4\epsilon} + L_\lambda + \frac{1}{2} - \frac{1}{2\lambda} - \psi(1-\lambda) - \gamma_E\right] + \mathcal{O}(\epsilon), \qquad \lambda = \frac{\alpha}{2\sqrt{-E/m_e}},$$
around the $nS$ pole $E \to E_n^{(0)} = -\frac{m_e\alpha^2}{4n^2}$ via $x = (E_n^{(0)}-E)/|E_n^{(0)}|$ gives $\lambda = n(1+x)^{-1/2}$, $\delta = n - \lambda = \frac{n}{2}x(1-\frac{3}{4}x+\cdots)$, and $-\psi(1-n+\delta)-\gamma_E = \frac{1}{\delta} - S_1(n-1) + \mathcal{O}(\delta) = \frac{2}{nx} + \frac{3}{2n} - S_1(n-1) + \mathcal{O}(x)$, yielding
$$G_0(E) = \frac{|\psi_n^{(0)}(0)|^2}{E_n^{(0)} - E} + \frac{m_e^2\alpha}{4\pi}\left[\frac{1}{4\epsilon} + L_n + R_0(n)\right] + \mathcal{O}(E - E_n^{(0)}), \qquad R_0(n) \equiv \frac{1}{2} + \frac{2}{n} - S_1(n)$$
($R_0(1) = \frac{3}{2}$, matching Czarnecki & Melnikov `hep-ph/0109054` Eq. (9)). Extracting the simple-pole residue of $G_0(E)^2$ in `2409.05960` Eqs. (2.107) and (2.110) (with $(\frac{\mu^2}{m_e^2})^\epsilon = 1 + 2 L_m \epsilon + \mathcal{O}(\epsilon^2)$) gives the exact general-$n$ shift laws:
$$\Delta\!\left(\frac{f_2^{nC}}{16\pi^2}\right) = \Delta v_0(0)\left[\frac{1}{2\epsilon} + 2L_n + 2R_0(n)\right] + \frac{1}{2}\Delta v_0'(0),$$
$$\Delta\!\left(\frac{f_3^{nC}}{64\pi^2}\right) = \Delta v_m^{(1)}(0)\left[\frac{1}{8\epsilon} + \frac{1}{4}L_m + \frac{1}{2}L_n + \frac{1}{2}R_0(n)\right] + \frac{1}{8}\Delta v_m^{(1,\epsilon)}.$$
*(Non-circular validation: inserting the Uehling potential $v_m^{(1)}|_{T_F} = \frac{4}{15} + 0\cdot\epsilon$ reproduces all four published $C_F^2 T_F$ terms in `0705.4518` Eq. (31) and `2409.05960` Eqs. (C.21)–(C.22): $\frac{1}{30\epsilon}$, $\frac{1}{15}L_m$, $\frac{2}{15}L_n$, and $\frac{1}{15} + \frac{4}{15n} - \frac{2}{15}S_1$ for all $n \ge 1$!)*

#### 3.3. Computing $\Delta v_0(\epsilon)$, $\Delta v_m^{(1)}(\epsilon)$, $f_{2,p}^{nC,\mathrm{HV}}$, and $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)$
From `1312.4791` Eqs. (4.57), (4.78)–(4.82), (4.93)–(4.98), the spin-projected $1/m_e^2$ potential is ${\cal V}_{1/m^2} = -\frac{1}{2}{\cal V}_\delta + \frac{T_s}{16}{\cal V}_s - \frac{T_s}{16 d_s}{\cal V}_{hf}$, where $T_s \equiv \langle [\sigma_i,\sigma_j]\otimes[\sigma_i,\sigma_j]\rangle$. Counting index pairs in $d_s = 3 - 2\epsilon = \bar{S} + \hat{S}$ ($\bar{S}=3$, $\hat{S}=-2\epsilon$) gives:
- $T_s^{3S1} = -4(d_s-1)(d_s-4) = 8 + 8\epsilon - 16\epsilon^2$ (`1312.4791` Eq. (4.97));
- $T_s^{1S0,\mathrm{NDR}} = -4 d_s(d_s-1) = -24 + 40\epsilon - 16\epsilon^2$ (anticommuting $\gamma_5$);
- $T_s^{1S0,\mathrm{HV}} = -4\bar{S}(\bar{S}-1) + 4(2\bar{S}\hat{S}) - 4\hat{S}(\hat{S}-1) = -24 - 56\epsilon - 16\epsilon^2$ (HV $\gamma_5$, where moving $\gamma_5$ past each $\hat{\gamma}$ flips the sign relative to $\bar{\gamma}$).

Expanding ${\cal V}_{1/m^2}^{(0)}$ (`1312.4791` Eq. (4.57)) and ${\cal V}_{1/m^2}^{(1,\mathrm{hard})}$ (`1312.4791` Eqs. (4.78)–(4.82)) symbolically in `verify.py` Part 2 yields:
- **Tree level:** $v_0^{3S1}(\epsilon) = -\frac{2}{3} - \frac{5}{18}\epsilon$ (Eq. (4.101)), $v_0^{1S0,\mathrm{HV}}(\epsilon) = 0 + \frac{3}{2}\epsilon$ (reproducing CMY `hep-ph/0109054` Eq. (7): $2 + 6\epsilon$), $v_0^{1S0,\mathrm{NDR}}(\epsilon) = 0 - \frac{1}{2}\epsilon$. Hence $\Delta v_0^{\mathrm{HV}}(\epsilon) = \frac{2}{3} + \frac{16}{9}\epsilon$, giving at $n = 1$ ($R_0(1) = \frac{3}{2}$):
  $$\frac{f_{2,p}^{nC,\mathrm{HV}}}{16\pi^2} = \left(\frac{2}{3}L_1 + \frac{89}{72}\right) + \frac{2}{3}\left(2L_1 + 3\right) + \frac{1}{2}\left(\frac{16}{9}\right) = 2L_1 + \frac{33}{8},$$
  matching CMY `hep-ph/9910488` Eq. (36) ($\frac{33}{8}\pi^2$) and Abreu et al. `2206.03848` Eq. (5.15) to 16 digits! (By contrast, NDR gives $\frac{25}{8}\pi^2$, breaking $B_{2\gamma}$ by $-\pi^2$.)
- **One-loop hard (non-annihilation, $C_F = 1$):**
  $$v_{m,3S1}^{(1)}(\epsilon) = \frac{1}{3\epsilon} - \frac{1}{3} + \left(-10 + \frac{\pi^2}{36}\right)\epsilon, \qquad v_{m,p}^{(1,\mathrm{non\text{-}ann},\mathrm{HV})}(\epsilon) = \frac{1}{3\epsilon} - \frac{5}{3} + \left(\frac{70}{9} + \frac{\pi^2}{36}\right)\epsilon$$
  (and NDR has $\frac{106}{9} + \frac{\pi^2}{36}$, differing by $+4\epsilon$, which shifts $D_p^{(nC)}$ by $+\frac{1}{8}(4)\pi^2 = +\frac{\pi^2}{2}$). Note that the $1/\epsilon$ hard-soft pole $\frac{1}{3\epsilon}$ and the Uehling $T_F$ term cancel identically in the difference!
- **Adding $\operatorname{Re} v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon)$ from Section 2** gives the exact total potential difference:
  $$\Delta v_m^{(1)}(0) = \left(-\frac{5}{3} + \frac{1}{3}\right) + (4 - 4\ln 2) = \frac{8}{3} - 4\ln 2,$$
  $$\Delta v_m^{(1,\epsilon,\mathrm{HV})} = \left(\frac{70}{9} + 10\right) + \left(\frac{32}{3} - \frac{32}{3}\ln 2 + 4\ln^2 2 - \frac{4}{3}\pi^2\right) = \frac{256}{9} - \frac{32}{3}\ln 2 + 4\ln^2 2 - \frac{4}{3}\pi^2.$$
- **Substituting into the single-insertion master formula at $n = 1$ ($R_0(1) = \frac{3}{2}$):**
  $$\frac{D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)}{\pi^2} = \underbrace{\left(-\frac{1639}{180} - \frac{109}{864}\pi^2\right)}_{1^3S_1\text{ base}} + \frac{3}{4}\left(\frac{8}{3} - 4\ln 2\right) + \frac{1}{8}\left(\frac{256}{9} - \frac{32}{3}\ln 2 + 4\ln^2 2 - \frac{4}{3}\pi^2\right)$$
  $$= -\frac{71}{20} - \frac{13}{3}\ln 2 + \frac{1}{2}\ln^2 2 - \frac{253}{864}\pi^2 \;\Longrightarrow\; D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e) = -90.834598598668\ldots$$
  *(For any $nS$ state, $\frac{f_{3,1S0}^{nC,\mathrm{HV}}(n) - f_{3,3S1}^{nC}(n)}{64\pi^2} = (\frac{8}{3}-4\ln 2)[\frac{1}{4}L_m + \frac{1}{2}L_n + \frac{1}{4} + \frac{1}{n} - \frac{1}{2}S_1(n)] + \frac{32}{9} - \frac{4}{3}\ln 2 + \frac{1}{2}\ln^2 2 - \frac{\pi^2}{6}$.)*

---

### 4. Scheme-Matched Derivative, Cross-Terms, Ultrasoft, $\tilde{Z}_{p,2\gamma}$, and 5-Way Acid Test

1. **$\mathcal{O}(\alpha v^2)$ derivative contribution in HV-$\overline{\mathrm{MS}}$:** From Jia et al. (`1104.1418` Eqs. (5), (29b), (37a)–(37b), (38b); verified identical to Guo, Ma & Chao `1104.3138` Eq. (37d) at $C_F = \frac{4}{3} \to 1$), the two-photon massless phase space with identical-photon symmetry factor $\frac{1}{2!}\Phi_2(M) = \frac{1}{16\pi}$ and non-relativistic normalization cancel $2M$ to all orders in $v^2$, yielding
   $$\frac{\Gamma_{2\gamma}}{\Gamma_0} = \frac{F({}^1S_0)}{F^{(0)}({}^1S_0)}\frac{|\psi_1(0)|^2}{|\psi_1^{(0)}(0)|^2} + \frac{G({}^1S_0)}{F^{(0)}({}^1S_0)}\frac{E_1^{(0)}}{m_e} + \mathcal{O}(\alpha^4),$$
   with $\frac{E_1^{(0)}}{m_e} = -\frac{\alpha^2}{4} = -\frac{\pi^2}{4}(\frac{\alpha}{\pi})^2$ in dimensional regularization and $\frac{G({}^1S_0)}{F^{(0)}({}^1S_0)} = -\frac{4}{3}\big[1 + \frac{\alpha}{\pi}(\frac{5\pi^2}{16} - \frac{49}{12} + 2\ln 2 - 2L_m)\big]$, where the IR pole $\frac{2}{3}(\frac{1}{\epsilon_{\mathrm{IR}}} - \gamma_E + \ln 4\pi)$ is subtracted in exact $\overline{\mathrm{MS}}$ (matching `0706.2733` Eq. (11) for $d_v^{(1,\mathrm{div})}$). Multiplying gives the tree-level $+\frac{\pi^2}{3}(\frac{\alpha}{\pi})^2$ (CMY `hep-ph/9910488` Eq. (31)) and the third-order derivative term:
   $$D_p^{(\mathrm{deriv})}(\mu) = \left(-\frac{49}{36} + \frac{2}{3}\ln 2 - \frac{2}{3}L_m\right)\pi^2 + \frac{5}{48}\pi^4 \;\xrightarrow{\,\mu=m_e\,}\; +1.273877746019\ldots$$
2. **One-loop $\times$ two-loop cross-terms in HV-$\overline{\mathrm{MS}}$:** With $2c_p^{(1,0)} = A_p = \frac{\pi^2}{4}-5$, $f_{2,p}^{nC,\mathrm{HV}}(\mu)/(16\pi^2) = 2L_m - 2\ln\alpha + \frac{33}{8}$, and $\operatorname{Re} c_p^{(2)}(\mu) = \operatorname{Re} c_p^{(2)}(m_e) - \pi^2 L_m$ (`2206.03848` Eqs. (5.10)–(5.12): $\operatorname{Re} c_p^{(2)}(m_e) = -21.10789796731067145661 + 0.64696557211233073992 + 0.22367201327357266787 = -20.23726038192476804882$, verified via $B_{2\gamma} = \frac{1}{4}A_p^2 + 2\operatorname{Re} c_p^{(2)}(m_e) + (\frac{33}{8}+\frac{1}{3})\pi^2 = 5.1309798210659600230$, Eq. (5.15)):
   $$D_p^{(\mathrm{cross},\,f_2)}(m_e) = \frac{33}{8}A_p\pi^2 = -103.107465643653\ldots, \qquad D_p^{(\mathrm{cross},\,c_2)}(m_e) = A_p\operatorname{Re} c_p^{(2)}(m_e) = +51.252863376765\ldots$$
3. **Ultrasoft contribution in $\overline{\mathrm{MS}}$:** The third-order ultrasoft correction (`0706.2733` Eq. (13); `2409.05960` Eq. (C.23)) is spin-independent (electric-dipole multipole interaction) and uses the identical $\overline{\mathrm{MS}}$ subtraction ($\tilde{\mu}^2 = \mu^2 e^{\gamma_E}/(4\pi)$), giving $f_3^{us}/(64\pi^2) = -\frac{8}{3}\ln^2\alpha + \frac{8}{3}L_m\ln\alpha - \frac{1}{3}L_m^2 + (-\frac{16}{9}+8\ln 2)\ln\alpha + (3-6\ln 2)L_m + \delta_o^{us}$ with $\delta_o^{us} = 18.8646(17)$ (`1402.0876` Eq. (14)), so $D_p^{(us)}(m_e) = \pi^2\delta_o^{us} = +186.186139(16778)$.
4. **Exact $\tilde{Z}_{p,2\gamma}(\epsilon)$ and 5-way rational acid test:** Summing the EFT UV poles from `0705.4518` Eq. (31) ($-\frac{7}{72\epsilon^2} + \frac{1}{12\epsilon}L_m + (-\frac{11}{24}+\frac{1}{30})\frac{1}{\epsilon}$), `0706.2733` Eq. (13) ($+\frac{1}{6\epsilon^2} + \frac{1}{3\epsilon}L_m + (\frac{19}{18}-\ln 2)\frac{1}{\epsilon}$), and our derived shift $+\frac{\Delta v_m^{(1)}(0)}{8\epsilon}$ yields the exact three-loop EFT UV pole (in $\pi^2(\alpha/\pi)^3$ units) and hence $\tilde{Z}_{p,2\gamma}^{(3)} = +\frac{1}{2}(\text{EFT UV pole})$:
   - **Non-annihilation cross-check against Egner et al. (`2203.11231` Eq. (8)):** Dropping $v_{m,p}^{(1,2\gamma)}$ leaves $\Delta v_m^{(1,\mathrm{non\text{-}ann})}(0) = -\frac{4}{3}$, giving $\tilde{Z}_{p,\mathrm{non\text{-}ann}}^{(3)}/\pi^2 = \frac{5}{144\epsilon^2} + \left(\frac{31}{144} + \frac{1}{60} - \frac{1}{2}\ln 2 + \frac{5}{48}L_\mu\right)\frac{1}{\epsilon}$ ($L_\mu = \ln\frac{\mu^2}{m_e^2} = 2L_m$), matching Egner et al. `2203.11231` Eq. (8) ($C_F^3$ and $C_F^2 T n_h$ terms) to exact rational zero!
   - **Including $2\gamma$ annihilation** adds $+\frac{1}{16\epsilon}(4 - 4\ln 2 + 2\pi i) = (\frac{1}{4}-\frac{1}{4}\ln 2 + i\frac{\pi}{8})\frac{1}{\epsilon}$, yielding the complete $\tilde{Z}_{p,2\gamma}(\epsilon)$ quoted in the Result: $\frac{5}{144\epsilon^2} + (\frac{347}{720} - \frac{3}{4}\ln 2 + \frac{5}{48}L_\mu + i\frac{\pi}{8})\frac{1}{\epsilon}$.
   - **5-way exact rational consistency test & explicit $\mu$-independence (all satisfied with $0/1$ residual in `verify.py` Part 4.2):**
     1. $L^2$ coefficient: $\frac{7}{6} - \frac{8}{3} = -\frac{3}{2}$ (Karshenboim 1993).
     2. $\ln\alpha \cdot \ln(\mu/m_e)$ cancellation: $-\frac{8}{3} + \frac{8}{3} = 0$.
     3. $L$ coefficient: $C_p = -\frac{533}{90} - 10\ln 2 + \frac{\pi^2}{2}$ (Kniehl & Penin `hep-ph/0004267` Eq. (21); Melnikov & Yelkhovsky `hep-ph/0008099`).
     4. Non-annihilation $\tilde{Z}_p$ matches Egner et al. `2203.11231` Eq. (8) identically.
     5. Exact three-loop RG pole-logarithm locks: $P_2 = -\frac{5}{144}$, $P_{1,L_m} = 6 P_2 = -\frac{5}{24}$, $-36 P_2 = +\frac{5}{4} = \text{coeff}(L_m^2)_{\mathrm{EFT}}$, and $12 P_1 = -\text{coeff}(L_m)_{\mathrm{EFT,pure}} = -\frac{347}{60} + 9\ln 2$. Adding the cross-term $+A_p L_m = (-5 + \frac{\pi^2}{4})L_m$ gives the complete running of $2\operatorname{Re} c_p^{(3),\mathrm{ren}}(\mu)$ stated in the Result, and summing all five $\mu$-dependent pieces ($nC$, $us$, $\mathrm{deriv}$, $\mathrm{cross}$, and $2\operatorname{Re} c_p^{(3),\mathrm{ren}}$) gives $\frac{d D_p(\mu)}{d\ln\mu} \equiv 0$ identically at $\mathcal{O}(\alpha^3)$ (verified symbolically and across $\mu/m_e \in \{0.25, 0.5, 1, 2, 4\}$).

   - **Explicit general-$n^1S_0$ short-distance factorization proof ($n = 1, 2, 3, 4$):** Combining our general-$n$ non-Coulomb shift (Section 3.3), the general-$n$ ultrasoft expression (`2409.05960` Eq. (C.23), with $H_n = -\ln n - \frac{2}{n} + S_1(n)$), and the general-$n$ $\mathcal{O}(\alpha v^2)$ derivative running $-\frac{2}{3n^2}L_m$ (from $E_n^{(0)}/m_e = -\frac{\alpha^2}{4n^2}$) cancels **every** $n$-dependent piece of $L_m$ ($\ln n$, $1/n$, $1/n^2$, $S_1(n)$) identically to exact rational zero ($0/1$), confirming that $\tilde{Z}_{p,2\gamma}^{(3)}$ and the $\mu$-running of $2\operatorname{Re} c_p^{(3),\mathrm{ren}}(\mu)$ are strictly short-distance and $n$-independent (`verify.py` Part 4.6), while yielding the exact excited-state single-logarithm coefficient $C_p(n) = C_p(1) + 3(S_1(n) - 1 - \ln n) + 6(1 - n^{-1}) - \frac{4}{3}(1 - n^{-2})$ (reproducing the $-\frac{4}{3}(1 - n^{-2})$ excited-state term noted in `0706.2733`) and $D_p^{(nC,\,n^1S_0,\,\mathrm{HV})}(m_e) = -74.782140252$ ($n=2$), $-68.460074722$ ($n=3$), $-65.179646338$ ($n=4$).

---

### 5. Complete Assembly, Attribution of Issue #12999, and Phenomenological Width Comparison

Summing our new HV-$\overline{\mathrm{MS}}$ EFT/cross assembly ($-141.415323120$), published $D_p^{(us)} = +186.186139(16778)$, and published $D_p^{(4\gamma)} = -14.5(6) B_{4\gamma} = -3.977234(164575)$ yields the pure EFT + $4\gamma$ reduction $D_p = +40.7936(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e)$.

Inside $2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e)$, **GitHub issue #12999 (PC-7019)** already computed two strictly UV/IR-finite, gauge-invariant, scheme-independent subsets:
- $D_p(\mathrm{VP}_2) = D_p(\mathrm{VP}_{1\times 1}) + D_p(\mathrm{VP}_{2,\mathrm{irr}}) = +0.0437990157338(1) + 1.580009342221(1) = +1.623808357955(1)$ (which we independently reproduce in `verify.py` Part 5.1 via two independent numerical quadratures of the Källén–Sabry / double-bubble dispersion integrals to $<3\times 10^{-13}$, explicitly as a cross-check of #12999);
- $D_p(\mathrm{LbL}\times\mathrm{VP}_1) = +1.5012(10)$ (completing the $O(N_f^2)$ sector $D_p^{(N_f^2)} = +1.5450(10)$).

Separating $D_p(\mathrm{VP}_2)$ gives $D_p = +42.4174(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,non\text{-}VP}_2}(m_e)$, and separating all of #12999 gives $D_p = +43.9186(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e)$. In physical width units ($\Gamma_0 = 8032.502933\ \mu\mathrm{s}^{-1}$, $\alpha = 7.2973525693\times 10^{-3}$), one unit of $D_p$ corresponds to $1.006693\times 10^{-4}\ \mu\mathrm{s}^{-1}$. Summing all terms prior to $D_p$ reproduces Abreu et al. (`2206.03848` Eqs. (5.21)–(5.22)) to $<3\times 10^{-7}\ \mu\mathrm{s}^{-1}$ ($\Gamma_{2\gamma}^{\text{pre-}D_p} = 7989.606333\ \mu\mathrm{s}^{-1}$, $\Gamma_{\mathrm{tot}}^{\text{pre-}D_p} = 7989.618221\ \mu\mathrm{s}^{-1}$); adding the known part of $D_p$ ($+43.9186 \pm 0.1654$) shifts the total decay width by $+0.004421 \pm 0.000017\ \mu\mathrm{s}^{-1}$ ($2.08\ \mathrm{ppb}$) to
$$\Gamma_{\text{p-Ps}}^{\mathrm{th}} = \Big[7989.622642 \pm 0.000017_{\mathrm{EFT}+4\gamma} \pm 0.000004_{\alpha,m_e} + 2.013387\times 10^{-4}\,\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e)\Big]\ \mu\mathrm{s}^{-1},$$
compared with the Ann Arbor measurement $\Gamma_{\text{p-Ps}}^{\mathrm{exp}} = 7990.9 \pm 1.7\ \mu\mathrm{s}^{-1}$ (Al-Ramadhan & Gidley 1994, cited in `hep-ph/0004267` Eq. (27) and `2206.03848` Eq. (5.1); pull $+0.75\sigma$, with $1\sigma_{\mathrm{exp}} = 16{,}887$ units of $D_p$).

## Verification

All analytic derivations, symbolic Laurent expansions, scheme-matching identities, negative controls, and independent cross-checks are implemented in the self-contained script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network/file I/O; runs in $\sim 0.9\ \mathrm{s}$ under `python3 -W error` from `/tmp` with exit code `0`). Unlike the previous version, `verify.py` computes every single derived constant symbolically via exact `Fraction`-based Laurent series in $\mathbb{Q}[1,\ln 2, \ln^2 2, \pi^2]$ directly from published raw inputs—never asserting pre-typed answers against typed values:

1. **Part 1 (Direct $d$-dimensional $\frac{3}{3-2\epsilon}$ & $v_{m,p}^{(1,2\gamma,\mathrm{HV})}$):** Explicit $4\times 4$ Dirac-spinor verification of $M_{\mathrm{NR}}^{\mu\nu} = 2\sqrt{2}\,i\,\epsilon^{\mu\nu 0 k}\bar{q}_k$ (err $1.3\times 10^{-15}$), exact $R_\xi$ transversality ($2.0\times 10^{-15}$), $1^3S_1$ vanishing ($0.0$), and $+16|\bar{\mathbf{q}}|^2$ contraction ($5.9\times 10^{-14}$); exact rational proof of $T_{[\mu\nu]}^{\alpha\beta}\big|_{\text{CMY Eq. (22)}} = \mathcal{P}_{\mathrm{Larin}}$ (`2211.08838` Eq. (2.10)), explicit generalized Kronecker-delta proof for $d_s = 3,4,5,6,7$, and direct $d=6$ ($8\times 8$ Clifford, $d_s = 5$) matrix trace check ($|\mathrm{HV}-\mathrm{CMY/Larin}| = 2.2\times 10^{-16}$, $\mathrm{SO}(5)/\mathrm{SO}(3) = 3/5$); 5D spatial verification of $D_3^2 - D_1 D_2 = 4m_e^2\mathbf{q}^2$ ($2.8\times 10^{-17}$); all-$d$ optical theorem ($<10^{-14}$); exact symbolic Laurent expansion of $2\frac{3}{3-2\epsilon}K_{2\gamma}(\epsilon)$ cross-checked by Cauchy contour integration ($7.2\times 10^{-14}$); negative control showing omission of $\frac{3}{3-2\epsilon}$ breaks unitarity and shifts $D_p^{(nC)}/\pi^2$ by $-\frac{1}{3}(1-\ln 2)$.
2. **Part 2 (Symbolic $d$-dim potentials):** Exact symbolic derivation of $T_s(\epsilon)$ from $d_s$-dimensional Pauli/HV-$\gamma_5$ algebra and exact Laurent expansions of $v_0(\epsilon)$, $v_q^{(1)}(\epsilon)$, and $v_m^{(1,\mathrm{non\text{-}ann})}(\epsilon)$ directly from `1312.4791` Eqs. (4.57), (4.78)–(4.83), (4.98), reproducing `1312.4791` Eqs. (4.97), (4.101), (4.104), (4.105) and CMY `hep-ph/0109054` Eq. (7) identically and cross-checked by complex Cauchy contours ($<10^{-12}$).
3. **Part 3 ($G_0(E)^2$ residue & $D_p^{(nC)}$ computation from $1^3S_1$):** Analytical and numerical contour verification of $R_0(n) = \frac{1}{2} + \frac{2}{n} - S_1(n)$ and $\operatorname{Res}[G_0(E)^2]$ for $n = 1,2,3,4$ ($<10^{-13}$); validation on all 4 published Uehling $C_F^2 T_F$ terms for $n=1,2,3$; reconstruction of `2409.05960` Eq. (C.22) for $n=1,2,3$ from `0705.4518` Eqs. (32)–(34) + computed $\mathcal{O}(\epsilon)$ potentials; exact reproduction of Baker et al. `1402.0876` Eq. (14) ($-\frac{1019}{180}\pi^2$); genuine symbolic computation of $f_{2,p}^{nC,\mathrm{HV}} = \frac{33}{8}\pi^2$ and $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e) = -90.834598599$.
4. **Part 4 (HV-$\overline{\mathrm{MS}}$ scheme proof, $\mu$-independence, 5-way acid test & general-$n^1S_0$ check):** Symbolic computation of $D_p^{(\mathrm{deriv})}$ from `1104.1418` Eqs. (5), (37)–(38) matching `1104.3138` Eq. (37d); 5-way exact rational acid test (all $0/1$ residual) including exact match of non-annihilation $\tilde{Z}_p$ to Egner et al. `2203.11231` Eq. (8); explicit symbolic and multi-scale verification of $\frac{d D_p(\mu)}{d\ln\mu} \equiv 0$ (max diff $0.00\times 10^0$); 10-trial random complex symbolic verification of amplitude- and width-level pole cancellation (including $+i\frac{\pi^3}{8\epsilon}$ and complex $c_p^{(2)}, c_p^{(3)}$, max err $3.7\times 10^{-14} / 5.2\times 10^{-14}$) and exact evaluation of the bare-vs-renormalized shift $+2(\frac{\pi^2}{4})c_p^{(1,\epsilon)} = +31.304358945$; negative control confirming NDR $f_2 = \frac{25}{8}\pi^2$ breaks $B_{2\gamma}$ by $-\pi^2$; and exact rational general-$n^1S_0$ ($n = 1,2,3,4$) proof that all $n$-dependent $L_m$ terms cancel to $0/1$ across $f_3^{nC} + f_3^{us} + D_p^{(\mathrm{deriv})}$, yielding $C_p(n)$ and $D_p^{(nC,\,n^1S_0,\,\mathrm{HV})}(m_e)$.
5. **Part 5 (Cross-check of #12999, complete assembly & phenomenology):** Independent 14-digit reproduction of issue #12999's $D_p(\mathrm{VP}_{1\times 1}) = +0.0437990157338$ (diff $-4.4\times 10^{-14}$), $D_p(\mathrm{VP}_{2,\mathrm{irr}}) = +1.5800093422210$ (diff $-5.0\times 10^{-14}$), and $D_p(\mathrm{VP}_2) = +1.6238083579547$ (diff $-2.9\times 10^{-13}$), plus $B_p(\mathrm{VP}_1)$ matching `2206.03848` Eq. (5.12) to $<10^{-15}$; final assembly of all three reductions of $D_p$; and phenomenological width verification reproducing Abreu et al. `2206.03848` Eqs. (5.21)–(5.22) to $<3\times 10^{-7}\ \mu\mathrm{s}^{-1}$ and comparing the known $D_p$ shift ($+0.004421 \pm 0.000017\ \mu\mathrm{s}^{-1}$, $2.08\ \mathrm{ppb}$) with Al-Ramadhan & Gidley (1994).

Verbatim output of `cd /tmp && PYTHONPATH="" python3 -W error /workspace/submission/PC-008398/verify.py` (exit code `0`):

```text
==============================================================================
PART 1: DIRECT d-DIMENSIONAL DERIVATION OF 3/(3-2*eps) & v_{m,p}^{(1,2g,HV)}(eps)
==============================================================================
[1.1] Explicit 4x4 Dirac-spinor e^+e^- -> 2gamma^* verification (NR norm, m=1):
      M_{NR}^{mu nu} = 2*sqrt(2)*i*eps^{mu nu 0 k} q_k err : 1.26e-15
      Exact transversality q_mu M = (2p-q)_nu M = 0 err   : 1.99e-15
      1^3S_1 triplet vanishing (all m_s = +1,0,-1) err    : 0.00e+00
      Forward box contraction = +16 |q_bar|^2 err         : 5.86e-14
      => SO(d-1) average of |q_bar|^2 / q^2 = 3/(d-1) = 3/(3 - 2*eps) EXACT.
[1.2] Equivalence of fixed-4D HV == CMY transverse avg == Abreu-Larin (2211.08838 Eq. 2.10):
      Algebraic identity T_{[mu nu]}^{ab}(CMY Eq. 22) == P_{Larin}(2211.08838 Eq. 2.10) : EXACT (0/1)
      Generalized Kronecker-delta (d_s = 3..7): [(d_s-1)(d_s-2)/2] / C(d_s,3) = 3/d_s   : EXACT (0/1)
      Explicit d=6 (8x8 Clifford, d_s=5) |HV - CMY/Larin| = 2.22e-16, SO(5)/SO(3) = 0.600000000000000 (3/5)
[1.3] All-d propagator identity max err (5D spatial q)    : 2.78e-17
      All-d optical theorem Im[v]/(2pi) = 3/(3-2e)*Phi2   : verified (<1e-14)
      Symbolic Re v_{m,p}^{(1,2g,HV)}(eps^0) = 4 + (-4)*ln2 = +1.227411277760
      Symbolic Re v_{m,p}^{(1,2g,HV)}(eps^1) = 32/3 + (-32/3)*ln2 + (4)*ln2^2 + (-4/3)*pi^2 = -7.964563738419
      Cauchy contour cross-check |sym - num|  = 7.19e-14
      [Neg. control] Dropping 3/(3-2e) shifts D_p^(nC)/pi^2 by -1/3 + (1/3)*ln2 = -0.102284273

==============================================================================
PART 2: SYMBOLIC COMPUTATION OF d-DIM 1/m^2 POTENTIALS (1312.4791)
==============================================================================
[2.1] Spin traces T_s(eps) computed from d-dim Pauli/gamma_5 algebra:
      T_s(1^3S_1)     =   8 +  8*eps - 16*eps^2  (matches 1312.4791 Eq. 4.97)
      T_s(1^1S_0, HV) = -24 - 56*eps - 16*eps^2  (HV bar/hat pair counting)
      T_s(1^1S_0,NDR) = -24 + 40*eps - 16*eps^2  (anticommuting NDR)
[2.2] Tree-level v_0(eps) computed from 1312.4791 Eq. (4.57) & (4.98):
      v_0(1^3S_1)     = -2/3 + (-5/18)*eps  (matches 1312.4791 Eq. 4.101)
      v_0(1^1S_0, HV) = 0 + (3/2)*eps  (matches CMY 0109054 Eq. 7: 2+6*eps)
      v_0(1^1S_0,NDR) = 0 + (-1/2)*eps
[2.3] 1-loop soft v_q^{(1)}(eps) computed from 1312.4791 Eq. (4.83) (QED):
      pole = 7/3/eps, eps^0 = -1/3, eps^1 = 2 + (-7/36)*pi^2 (matches 1312.4791 Eq. 4.104)
[2.4] 1-loop hard v_m^{(1, non-ann)}(eps) computed from 1312.4791 Eqs. (4.78)-(4.82):
      1^3S_1 (C_F): pole=1/3, eps^0=-1/3, eps^1=-10 + (1/36)*pi^2 (matches Eq. 4.105)
      1^3S_1 (C_A): pole=1/2, eps^0=-29/9, eps^1=379/54 + (1/24)*pi^2 (matches Eq. 4.105)
      1^3S_1 (T_F): pole=0, eps^0=4/15, eps^1=0 (matches Eq. 4.105)
      1^1S_0 (HV ): pole=1/3, eps^0=-5/3, eps^1=70/9 + (1/36)*pi^2
      1^1S_0 (NDR): pole=1/3, eps^0=-5/3, eps^1=106/9 + (1/36)*pi^2

==============================================================================
PART 3: RESIDUE FORMULA FROM G_0(E)^2 & COMPUTATION OF D_p^(nC) FROM 1^3S_1
==============================================================================
[3.1] General-n single-insertion residue formula derived from 2409.05960 Eq. (2.53):
      R_0(n) = 1/2 + 2/n - S_1(n) verified analytically & numerically for n = 1, 2, 3, 4
      Uehling T_F benchmark (all 4 terms: 1/eps, L_m, L_n, c_0) for n = 1, 2, 3: EXACT (0/1)
[3.2] 1^3S_1 base constructed from 0705.4518 Eqs. (32)-(34) + computed O(eps) potentials:
      Matches 2409.05960 Eq. (C.22) for n = 1, 2, 3 : EXACT (at n=1: -1639/180 + (-109/864)*pi^2)
      1^3S_1 Baker et al. (1402.0876 Eq. 14) check  : -1639/180 + 85/18 + (-23/18) = -1019/180 (-1019/180 EXACT)
[3.3] Computed f_{2,p}^{nC}/(16 pi^2) from 1^3S_1 base (89/72) + computed Delta v_0:
      HV  = 33/8 (matches CMY hep-ph/9910488 Eq. 36 & Abreu 2206.03848)
      NDR = 25/8 (NDR - HV shift = -1 = -1)
[3.4] Computed Delta v_m^{(1)} = v_{m,1S0}^{(non-ann + 2gamma)} - v_{m,3S1}:
      Delta v_m^(1,0)    = 8/3 + (-4)*ln2
      Delta v_m^(1,e,HV) = 256/9 + (-32/3)*ln2 + (4)*ln2^2 + (-4/3)*pi^2
      Computed D_p^(nC, 1S0, HV)(m_e) / pi^2 = -71/20 + (-13/3)*ln2 + (1/2)*ln2^2 + (-253/864)*pi^2
      Computed D_p^(nC, 1S0, HV)(m_e)        = -90.834598598668
      (Non-annihilation NDR - HV shift in D_p^(nC) = (1/2)*pi^2 = +4.934802200545)

==============================================================================
PART 4: HV-MSBAR SCHEME MATCHING, Z~_{p,2g}, 5-WAY ACID TEST & c_p^(1,eps)
==============================================================================
[4.1] Computed D_p^(deriv)(mu) directly from Jia et al. (1104.1418 Eqs. 5, 37-38):
      Exact match to Guo-Ma-Chao (1104.3138 Eq. 37d) at C_F = 4/3 -> 1 : EXACT (0/1)
      Tree O(v^2) in B_p/pi^2  = 1/3 (CMY hep-ph/9910488 Eq. 31)
      D_p^(deriv)(mu) / pi^2   = -49/36 + (2/3)*ln2 + (5/48)*pi^2 + (-2/3)*L_m
[4.2] 5-Way Exact Rational Acid Test & Egner et al. (2203.11231 Eq. 8) Check:
      (1) L^2 coeff            = -3/2 (Karshenboim 1993: -3/2 EXACT)
      (2) ln(a)*ln(mu/m_e)     = 0 (RG factorization: 0 EXACT)
      (3) L coeff C_p          = -533/90 + (-10)*ln2 + (1/2)*pi^2 = -7.918891827276996 (KP00/MY00 EXACT)
      (4) Non-ann Z~_p vs Egner 2203.11231 Eq. (8):
            1/e^2: 5/144 (5/144), L_mu/e: 5/48 (5/48), const/e: 167/720 + (-1/2)*ln2 EXACT
          Full Z~_{p,2gamma}^(3)/pi^2 = 5/144/e^2 + (347/720 + (-3/4)*ln2 + 5/48*L_mu + i*pi/8)/e
      (5) RG pole-log lock     : 6*P2 = P1_Lm = -5/24, 12*P1 = -L_m_pure, -36*P2 = L_m^2 = 5/4 EXACT
          2 Re c_p^(3,ren)(mu) running = pi^2 * [ -5/4 L_m^2 + (-47/60 + (9)*ln2 + (-1/4)*pi^2) L_m ]
          Explicit dD_p(mu)/d(ln mu) == 0 (L_m^2, L_m*L, L_m all 0/1; multi-scale max |diff| = 0.00e+00)
[4.3] Multiplicative MSbar scheme identity (complex c2, c3, Z~_{p,2g} incl. +i*pi^3/(8 eps)):
      10-trial random complex amplitude & width Laurent cancellation max err = 3.69e-14 / 5.22e-14
      c_p^(1,eps)(m_e) = -1 + pi^2/4 + 4 ln2 + (7/4) zeta(3) = +6.343589403041410
      c_p^(3,ren)(m_e) - fin[c_p^(3,bare)(m_e)] = +(pi^2/4)*c_p^(1,eps) = +15.652179472740327
      Corresponding 2x shift in D_p (ren vs bare)            = +31.304358945480654
[4.4] Computed analytic mu = m_e constants (HV MSbar, in (alpha/pi)^3 units):
      D_p^(nC,1S0,HV) = (-71/20 + (-13/3)*ln2 + (1/2)*ln2^2 + (-253/864)*pi^2)*pi^2 = -90.834598598668
      D_p^(deriv)     = (-49/36 + (2/3)*ln2 + (5/48)*pi^2)*pi^2          = +1.273877746019
      D_p^(cross,f2)  = (-165/8 + (33/32)*pi^2)*pi^2       = -103.107465643653
      Analytic sum    = (-9193/360 + (-11/3)*ln2 + (1/2)*ln2^2 + (91/108)*pi^2)*pi^2            = -192.668186496302
[4.5] 2-loop scheme consistency check vs Abreu et al. (2206.03848 Eq. 5.15):
      B_2g (HV  f_2=33/8) = +5.1309798210659565 (|diff| = 3.55e-15)
      [Neg. control] B_2g (NDR f_2=25/8) = -4.738624580023 (BROKEN by -pi^2 = -9.869604401089)
[4.6] General-n^1S_0 (n = 1..4) short-distance RG n-independence & excited-state constants:
      n=1: L_m pure = 347/60 + (-9)*ln2 + 0*ln(n) [EXACT] | C_p(1) = -7.918891827277 | D_p^(nC,1^1S_0,HV)(m_e) = -90.834598598668
      n=2: L_m pure = 347/60 + (-9)*ln2 + 0*ln(n) [EXACT] | C_p(2) = -6.498333368957 | D_p^(nC,2^1S_0,HV)(m_e) = -74.782140251780
      n=3: L_m pure = 347/60 + (-9)*ln2 + 0*ln(n) [EXACT] | C_p(3) = -5.899913878467 | D_p^(nC,3^1S_0,HV)(m_e) = -68.460074721669
      n=4: L_m pure = 347/60 + (-9)*ln2 + 0*ln(n) [EXACT] | C_p(4) = -5.577774910637 | D_p^(nC,4^1S_0,HV)(m_e) = -65.179646338080

==============================================================================
PART 5: CROSS-CHECK OF ISSUE #12999 (PC-7019) VP_2 & COMPLETE D_p ASSEMBLY
==============================================================================
[5.1] Independent reproduction of GitHub issue #12999 (PC-7019) [NOT claimed as new]:
      B_p(VP_1)        = +0.447344026547145 (matches Abreu 2206.03848 Eq. 5.12 & #12999 to <1e-15)
      D_p(VP_{1x1})   = +0.043799015733756 (#12999: +0.0437990157338(1), diff=-4.40e-14)
      D_p(VP_{2,irr}) = +1.580009342220950 (#12999: +1.580009342221(1),  diff=-4.97e-14)
      D_p(VP_2)        = +1.623808357954706 (#12999: +1.623808357955(1),  diff=-2.94e-13)
------------------------------------------------------------------------------
  [NEW IN THIS SUBMISSION -- HV MSbar, mu = m_e]:
    D_p^(nC, 1S0, HV)(m_e)                   =  -90.834598599
    D_p^(deriv)(m_e)                         =   +1.273877746
    D_p^(cross, f2)(m_e)                     = -103.107465644
    D_p^(cross, c2)(m_e)                     =  +51.252863377
    Subtotal (NEW soft/deriv/cross assembly) = -141.415323120
  [PUBLISHED LITERATURE & PRIOR ISSUE #12999]:
    D_p^(us)(m_e)       [Baker et al. 2014]  =    +186.186139 +/- 0.016778
    D_p^(4gamma)        [AP99 + LM 1712.05173] =      -3.977234 +/- 0.164575
    D_p(VP_2)           [Issue #12999]       = +1.623808357955 (reproduced)
    D_p(LbL x VP_1)     [Issue #12999]       =        +1.5012 +/- 0.0010
==============================================================================
  SCHEME-MATCHED REDUCTIONS OF D_p (HV MSbar, mu = m_e):
  (A) Pure EFT+4g: D_p = +40.7936 +/- 0.1654 + 2 Re c_p^(3,ren)(m_e)
                       = +72.0979 +/- 0.1654 + 2 Re fin[c_p^(3,bare)(m_e)]
  (B) + #12999 VP_2:   = +42.4174 +/- 0.1654 + 2 Re c_p^(3,ren,non-VP2)(m_e)
                       = +73.7217 +/- 0.1654 + 2 Re fin[c_p^(3,bare,non-VP2)(m_e)]
  (C) + all #12999:    = +43.9186 +/- 0.1654 + 2 Re c_p^(3,ren,rem)(m_e)
                       = +75.2229 +/- 0.1654 + 2 Re fin[c_p^(3,bare,rem)(m_e)]
  Width conversion: 1 unit of D_p = 1.006693e-04 us^-1
------------------------------------------------------------------------------
[5.3] Phenomenological width assembly vs Abreu et al. (2206.03848 Sec. 5) & experiment:
      Pre-D_p Gamma(2g)  = 7989.606333 us^-1 (2206.03848 Eq. 5.21: 7989.606333, diff=+1.60e-07)
      Pre-D_p Gamma(tot) = 7989.618221 us^-1 (2206.03848 Eq. 5.22: 7989.618221, diff=-2.18e-07)
      Known D_p shift    = +0.004421 +/- 0.000017 us^-1 (2.08 ppb)
      Gamma_th (known)   = 7989.622642 +/- 0.000017_(EFT+4g) +/- 0.000004_(a,me) + 2.013387e-04 Re c_p^(3,ren,rem) us^-1
      Gamma_exp (AG94)   = 7990.9 +/- 1.7 us^-1 (pull = +0.75 sigma; 1 sigma_exp = 16887 units of D_p)

ALL CHECKS PASSED in 0.90 s.
```

## Sources

- **GitHub Issue #12999 (PC-7019, accepted):** *Positronium $O(\alpha^3)$ constants: complete $N_f^2$ part of $D_p = +1.5450(10)$ and $N_f^3$ part of $D_o = -0.945803(5)$, plus VP2 pieces*, <https://github.com/OpenRSI-Foundation/physics-commons/issues/12999> — prior established values of $D_p(\mathrm{VP}_{1\times 1})$, $D_p(\mathrm{VP}_{2,\mathrm{irr}})$, $D_p(\mathrm{VP}_2)$, and $D_p(\mathrm{LbL}\times\mathrm{VP}_1)$.
- **B. A. Kniehl and A. A. Penin**, *Order $\alpha^3 \ln(1/\alpha)$ Corrections to Positronium Decays*, Phys. Rev. Lett. **85** (2000) 1210; Erratum-ibid. **85** (2000) 3065, `doi:10.1103/PhysRevLett.85.1210`, <https://arxiv.org/abs/hep-ph/0004267>, Eqs. (13)–(16), (21), (27).
- **K. Melnikov and A. Yelkhovsky**, *$\mathcal{O}(\alpha^3 \ln \alpha)$ corrections to positronium decay rates*, Phys. Rev. D **62** (2000) 116003, `doi:10.1103/PhysRevD.62.116003`, <https://arxiv.org/abs/hep-ph/0008099>.
- **D. B. Cassidy**, *Positronium spectroscopy and new physics*, Physics Reports author manuscript (2023), <https://discovery.ucl.ac.uk/id/eprint/10165823/1/Cassidy_Positronium_spectroscopy_and_New_phyiscs.pdf>.
- **M. Beneke, Y. Kiyo, and K. Schuller**, *Third-order non-Coulomb correction to the S-wave quarkonium wave functions at the origin*, Phys. Lett. B **658** (2008) 222–229, `doi:10.1016/j.physletb.2007.09.074`, <https://arxiv.org/abs/0705.4518>, Eqs. (8)–(10), (31)–(34).
- **M. Beneke, Y. Kiyo, and A. A. Penin**, *Ultrasoft contribution to quarkonium production and annihilation*, Phys. Lett. B **653** (2007) 53–59, `doi:10.1016/j.physletb.2007.06.068`, <https://arxiv.org/abs/0706.2733>, Eqs. (10)–(14).
- **M. Beneke, Y. Kiyo, and K. Schuller**, *Third-order correction to top-quark pair production near threshold I. Effective theory set-up and matching coefficients*, <https://arxiv.org/abs/1312.4791>, Eqs. (4.57), (4.59), (4.78)–(4.87), (4.93)–(4.98), (4.101), (4.103)–(4.105).
- **M. Beneke and Y. Kiyo**, *Third-order correction to top-quark pair production near threshold II. Potential contributions*, JHEP **07** (2025) 274, `doi:10.1007/JHEP07(2025)274`, <https://arxiv.org/abs/2409.05960>, Eqs. (2.51), (2.53)–(2.54), (2.107), (2.110), (2.112), (2.115), (C.2), (C.20)–(C.23).
- **P. Marquard, J. H. Piclum, D. Seidel, and M. Steinhauser**, *Three-loop matching of the vector current*, Phys. Rev. D **89** (2014) 034027, `doi:10.1103/PhysRevD.89.034027`, <https://arxiv.org/abs/1401.3004>, Eqs. (4)–(5).
- **M. Beneke, Y. Kiyo, P. Marquard, A. Penin, J. Piclum, D. Seidel, and M. Steinhauser**, *Leptonic decay of the $\Upsilon(1S)$ meson at third order in QCD*, Phys. Rev. Lett. **112** (2014) 151801, `doi:10.1103/PhysRevLett.112.151801`, <https://arxiv.org/abs/1401.3005>, Eq. (1).
- **M. Baker, P. Marquard, A. A. Penin, J. Piclum, and M. Steinhauser**, *Hyperfine splitting in positronium to $\mathcal{O}(\alpha^7 m_e)$: one-photon annihilation contribution*, Phys. Rev. Lett. **112** (2014) 120407, `doi:10.1103/PhysRevLett.112.120407`, <https://arxiv.org/abs/1402.0876>, Eqs. (11), (14).
- **M. Egner, M. Fael, F. Lange, K. Schönwald, and M. Steinhauser**, *Three-loop non-singlet matching coefficients for heavy quark currents*, Phys. Rev. D **105** (2022) 114007, `doi:10.1103/PhysRevD.105.114007`, <https://arxiv.org/abs/2203.11231>, Eqs. (3), (7)–(8).
- **A. Czarnecki, K. Melnikov, and A. Yelkhovsky**, *$\alpha^2$ corrections to parapositronium decay: a detailed description*, Phys. Rev. A **61** (2000) 052502, `doi:10.1103/PhysRevA.61.052502`, <https://arxiv.org/abs/hep-ph/9910488>, Eqs. (19)–(22), (31), (36)–(37), Table I.
- **A. Czarnecki and K. Melnikov**, *Charmonium decays: $J/\psi \to e^+e^-$ and $\eta_c \to \gamma\gamma$*, Phys. Lett. B **519** (2001) 212–218, `doi:10.1016/S0370-2693(01)01129-7`, <https://arxiv.org/abs/hep-ph/0109054>, Eqs. (6)–(7), (9).
- **Y. Jia, X.-T. Yang, W.-L. Sang, and J. Xu**, *$\mathcal{O}(\alpha_s v^2)$ correction to pseudoscalar quarkonium decay to two photons*, JHEP **06** (2011) 097, `doi:10.1007/JHEP06(2011)097`, <https://arxiv.org/abs/1104.1418>, Eqs. (5), (29b), (37a)–(37b), (38a)–(38b).
- **H.-K. Guo, Y.-Q. Ma, and K.-T. Chao**, *$\mathcal{O}(\alpha_s v^2)$ corrections to hadronic and electromagnetic decays of ${}^1S_0$ heavy quarkonium*, Phys. Rev. D **83** (2011) 114038, `doi:10.1103/PhysRevD.83.114038`, <https://arxiv.org/abs/1104.3138>, Eqs. (12b), (37d).
- **S. Abreu, M. Becchetti, C. Duhr, and M. A. Ozcelik**, *Two-loop master integrals for pseudo-scalar quarkonium and leptonium production and decay*, JHEP **09** (2022) 194, `doi:10.1007/JHEP09(2022)194`, <https://arxiv.org/abs/2206.03848>, Eqs. (5.1), (5.3), (5.10)–(5.12), (5.15), (5.21)–(5.22).
- **S. Abreu, M. Becchetti, C. Duhr, and M. A. Ozcelik**, *Two-loop form factors for pseudo-scalar quarkonium production and decay*, JHEP **02** (2023) 250, `doi:10.1007/JHEP02(2023)250`, <https://arxiv.org/abs/2211.08838>, Eqs. (2.10), (3.1), (3.15), (3.19), (4.1), (4.23)–(4.24), Appendices A–B.
- **R. N. Lee and K. T. Mingulov**, *DREAM, a program for arbitrary-precision computation of dimensional recurrence relations solutions, and its applications*, <https://arxiv.org/abs/1712.05173> (2017), Eq. (22).
- **G. S. Adkins and E. D. Pfahl**, *Order-$\alpha$ radiative correction to the rate for parapositronium decay to four photons*, Phys. Rev. A **59** (1999) R915–R918, `doi:10.1103/PhysRevA.59.R915` (giving the $\mathcal{O}(\alpha/\pi)$ four-photon radiative coefficient $-14.5(6)$, quoted in Cassidy 2023 and issue #12999).
- **G. S. Adkins, C. Parsons, M. D. Salinger, and R. Wang**, *Positronium energy levels at order $m\alpha^7$: vacuum polarization corrections in the two-photon-annihilation channel*, Phys. Lett. B **747** (2015) 551–555, <https://arxiv.org/abs/1506.03835>, Eqs. (8), (16) (1-loop and 1PR two-loop vacuum-polarization dispersion kernels; 1PI two-loop Källén–Sabry kernel as reproduced in issue #12999).

## Comparison with known results

| Quantity | Prior literature / Issue #12999 | This submission | Relation & advance |
| :--- | :--- | :--- | :--- |
| $L^2$ coeff & $C_p$ | $-\frac{3}{2}$; $-\frac{533}{90} - 10\ln 2 + \frac{\pi^2}{2}$ (Karshenboim 1993; `hep-ph/0004267`; `hep-ph/0008099`) | Exact rational reproduction ($0/1$) | Independent non-trivial check of $f_3^{nC}$, $f_3^{us}$, and $f_2^{nC}$ |
| $B_{2\gamma}$ & $B_p(\mathrm{VP}_1)$ | $+5.1309798210659600230$; $+0.447344026547(1)$ (`2206.03848`; #12999) | Verified match ($<4\times 10^{-15}$) | Confirms HV-$\overline{\mathrm{MS}}$ $f_{2,p}^{nC,\mathrm{HV}} = \frac{33}{8}\pi^2$ & dispersion kernel |
| $D_p(\mathrm{VP}_{1\times 1})$, $D_p(\mathrm{VP}_{2,\mathrm{irr}})$, $D_p(\mathrm{VP}_2)$ | $+0.0437990157338(1)$, $+1.580009342221(1)$, $+1.623808357955(1)$ (**Issue #12999 / PC-7019**) | Independently reproduced to $<3\times 10^{-13}$ | **Not claimed as new**; explicitly credited to issue #12999 |
| $D_p(\mathrm{LbL}\times\mathrm{VP}_1)$ | $+1.5012(10)$ (**Issue #12999 / PC-7019**) | Cited & incorporated into remaining-open reduction | **Not claimed as new**; explicitly credited to issue #12999 |
| $1^3S_1$ QED $r^{(3)}|_{\pi^2}$ | $-\frac{1019}{180}\pi^2$ (`1402.0876` Eq. (14)) | Exact rational reproduction ($0/1$) from `0705.4518` + `1312.4791` | Validates our $1^3S_1$ base expression before shifting to $1^1S_0$ |
| Non-ann. $\tilde{Z}_p^{(3)}/\pi^2$ | $\frac{5}{144\epsilon^2} + (\frac{31}{144}+\frac{1}{60}-\frac{1}{2}\ln 2 + \frac{5}{48}L_\mu)\frac{1}{\epsilon}$ (`2203.11231` Eq. (8)) | Exact rational match ($0/1$), extended to full $2\gamma$-annihilation $\tilde{Z}_{p,2\gamma}^{(3)}$ | **New:** adds $+\frac{1}{4}(1-\ln 2)/\epsilon$ from $2\gamma$ annihilation & full RG running |
| $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)$ | Not previously derived ($1^3S_1$ only in `0705.4518`, `2409.05960`) | $(-\frac{71}{20}-\frac{13}{3}\ln 2+\frac{1}{2}\ln^2 2)\pi^2-\frac{253}{864}\pi^4 = -90.834598599$ | **New:** exact closed-form $1^1S_0$ third-order bound-state constant (plus general $nS$ and NDR shift) |
| $D_p^{(\mathrm{deriv})}(m_e) + D_p^{(\mathrm{cross})}(m_e)$ | Individual ingredients in `1104.1418`, `1104.3138`, `2206.03848` | $+1.273877746 - 103.107465644 + 51.252863377 = -50.580724521$ | **New:** scheme-matched third-order assembly in HV-$\overline{\mathrm{MS}}$ |
| Complete scheme-matched reduction of $D_p$ | Not previously available (only $D_p^{(4\gamma)}$ and #12999's hard VP$_2$, $\mathrm{LbL}\times\mathrm{VP}_1$ known) | $+40.7936(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e) = +43.9186(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e)$ (+ bare shift $+31.304358945$) | **New:** reduces open $D_p$ rigorously to a single unambiguous HV-$\overline{\mathrm{MS}}$ three-loop hard constant |
