# [PC-195] Solution: Exact continuum spectral solution of boost-invariant RTA kinetic theory with transverse gradients, replacing a truncated moment expansion

## Result

For boost-invariant RTA with transverse gradient $k$ (`2609.20705`), $\partial_\tau F=-\mathcal{H}(\tau)F$ ($w=\tau/\tau_R$), continuum analysis proves:

1. **Function-space spectra & Green's function:** Parity decouples sound ($T^{00},T^{0x}$), transverse ($T^{0y}$), and longitudinal ($T^{0z}$) shear, giving $G=\tau_R(I_4-M)^{-1}M$. The $\mathcal{H}_{\rm nh}=\mathcal{H}+\tau_R^{-1}P_H$ spectrum is space-dependent: strips $\tau_R^{-1}+[\frac{1}{2},3]\tau^{-1}$ in $L^2(S^2)$ (matching global-$l_{\max}$ modes), $\tau_R^{-1}+[1,2]\tau^{-1}$ in $L^1(S^2)$, and $\tau_R^{-1}+[\frac{7}{4},3]\tau^{-1}$ in odd $\mathcal{H}_{5/4}^{(-)}=L^2_{\rm odd}(|x|^{5/2}d\Omega/4\pi)$ (App. A.7 at $k=0$), all with Weyl lines. For smooth data, $G_{ab}(\lambda)$ continues to cuts $\Sigma_{\rm cut}^{(\pm)}=\tau_R^{-1}+(1,2)\tau^{-1}+i[-k,k]$; at $k=0$, $\lambda_{m=0}-\tau^{-1}\to(1-\pi/4)/\tau_R$, $\lambda_{m=\pm 1}=\tau^{-1}$, $\lambda_z=2\tau^{-1}$.

2. **$(w,k\tau_R)$ phase diagram** (Sec. 2): *Transverse shear* ($L^1$/$\Sigma_{\rm cut}^{(+)}$): $k_c^{\rm sh}\tau_R$ drops from $\frac{3\pi}{4}$ via $2.1364$ ($w=1$) to $2$ ($\lambda_{\rm sh}-\tau^{-1}\to k^2\tau_R/4$). *Longitudinal shear*: in $\mathcal{H}_{5/4}^{(-)}$, no gapped mode for $w\le\frac{1}{4}$; $k_{c,{\rm gap}}^{(z)}\tau_R\sim 2.9651\sqrt{w-1/4}$ rises via $1.3253$ to $\frac{3\pi}{4}-\frac{5}{\pi w}$, below smooth-data $\Sigma_{\rm cut}^{(-)}$ contact $k_{c,{\rm cut}}^{(z)}\tau_R$ ($1$ via $1.5067$ to $\frac{3\pi}{4}-\frac{4}{\pi w}$). *Sound*: $k_c^{\rm snd}\tau_R$ grows from $4.5314$ via $6.5017$ as $Cw^{-1/2}$ ($C=5.4485$, Catalan $G$), with IR EP $k_{\rm EP}\tau_R$ from $0.1475$ to $(2\sqrt{3}w)^{-1}$.

3. **Late-time populations.** At $w\to\infty$ in $L^2(S^2)$, $\|\psi_{l\le 1}\|^2/\|\Psi\|^2\equiv 1-\Re(\epsilon\tau_R)$, with exact $\|\psi_{l\le 2}\|^2/\|\Psi\|^2$ and small-$k$ decays $(\frac{2}{15},\frac{1}{10})(k\tau_R)^2$ ($l\le 1,|m|\le 1$) and $(\frac{6}{175},\frac{3}{140})(k\tau_R)^4$ ($l\le 2,|m|\le 2$).

4. **Analytical $\tau_D(k,m)$.** Volterra evolution proves $k=0$ ratios $\mathcal{P}_{l'}^m(0)/\mathcal{P}_m^m(0)$ and two small-$k$ classes: Class 1 ($T^{0x,y}(\tau_0)\neq 0$, slope $m-1$ in $\ln\frac{1}{k\tau_R}$ + $O(\tau_D^{-1})$ & floor terms); Class 2 ($T^{0x,y}(\tau_0)=0$, pre-flow $J_x\propto k\tau^{2/3}$, slope $m$ with $-\frac{2}{3}\ln\frac{\tau_D}{\tau_R}$).

5. **Non-adiabaticity ($w\lesssim 1$) & conformal RTA background.** Since $\Delta\tau\le w$, instantaneous modes fail for $w\lesssim 1$. For a squeezed shear state ($w\ll 1$), $\tau T^{0y}/J_{y,0}=D(\tau,0)\frac{2J_1(k\tau)}{k\tau}+O(w)$ (rate $k^2\tau/4$, not $k^2\tau_R/4$); Volterra evolution gives $67.4\%$ of the instantaneous rate at $w=1$ ($k\tau_R=1$; matching $w\gtrsim 2$), and for $\tau_R\propto\tau^{1/3}$ ($K=1.8237,w=1.4198$) yields $0.6971$ vs. $1.1297$ $e$-folds (frozen-time). Conformal RTA Bjorken flow ($\tau_R=5(\eta/s)/T$) has $T\propto\tau^{-1/4}$ ($T/T_{\rm id}\sim 0.9335w^{1/9}$, $C_\infty=0.8741$) at $w\ll 1$, and $T/T_{\rm id}=0.9502$ at $w_{\rm hyd}=4\pi/5$, with fixed-$\tau_R$ $(k_c^{\rm sh},k_{c,{\rm gap}}^{(z)},k_{c,{\rm cut}}^{(z)},k_c^{\rm snd})\tau_R=(2.2304,1.8192,1.9266,5.1604)$.

## Claim

partial result

## Which open part

PC-195 asks how microscopic parton interactions generate rapid, low-viscosity hydrodynamic response in an initially anisotropic quark–gluon plasma and how pre-equilibrium evolution matches onto hydrodynamics. The most recent anchor paper—Sharell, Brewer, and Ke (2026, `arXiv:2609.20705`)—formulated adiabatic hydrodynamization with finite transverse spatial gradients in boost-invariant RTA kinetic theory and left open: (i) an analytical derivation of the non-hydrodynamic attractor deviation time $\tau_D(k, m)$, including its range of validity and subleading corrections (Sec. 4.4 of `2609.20705`); (ii) the exact finite-proper-time ($\tau < \infty$) continuum spectral structure across function spaces and critical boundaries $k_c(\tau)$ beyond static ($\tau\to\infty$) Romatschke poles and finite-$l_{\max}$ matrix truncations; (iii) exact analytical laws for the late-time hydrodynamic moment and sector populations (`2609.20705` Sec. 4.2); and (iv) the exact time-dependent validity range of the instantaneous adiabatic mode description at $w = \tau/\tau_R \lesssim 1$ and its relation to the self-consistent conformal RTA Bjorken background (`1304.0665`, `2004.06751`). We resolve all four parts exactly within boost-invariant RTA kinetic theory, while full QCD collision kernels, plasma instabilities, nonlinear mode coupling, and broken boost invariance remain open.

## Derivation

### 1. Function-Space Operator Spectra, Continuum Resolvent Reduction, and Analytic Continuation

Working in units with $\tau_R = 1$ (restoring $\tau_R$ explicitly via $w = \tau/\tau_R$, $\bar k = k\tau_R$, $\bar\lambda = \lambda\tau_R$ where helpful) and aligning $\vec{k}_\perp = (k, 0)$, write $\mathcal{H}(\tau) = \mathcal{H}_{\rm nh}(\tau) - \frac{1}{\tau_R} P_H$, where
$$\mathcal{H}_{\rm nh}(\tau) = \frac{1}{\tau}\!\left(4x^2 - x(1-x^2)\partial_x\right) + i k \sqrt{1-x^2}\cos\phi + \frac{1}{\tau_R},$$
and $P_H F = \sum_{a \in \{0,x,y,z\}} \langle e_a, F\rangle e_a$ with $\langle g, f\rangle \equiv \int_{-1}^1 \frac{dx}{2}\int_0^{2\pi}\frac{d\phi}{2\pi} g^*(x,\phi) f(x,\phi)$ and orthonormal hydrodynamic basis
$$e_0 = 1, \qquad e_x = \sqrt{3}\sqrt{1-x^2}\cos\phi, \qquad e_y = \sqrt{3}\sqrt{1-x^2}\sin\phi, \qquad e_z = \sqrt{3}\,x.$$
Because $4x^2 - x(1-x^2)\partial_x$ is even under $x \mapsto -x$ and $\sqrt{1-x^2}\cos\phi$ is even under both $x \mapsto -x$ and $\phi \mapsto -\phi$, $\mathcal{H}(\tau)$ commutes identically with $(x,\phi) \mapsto (-x,\phi)$ ($x$-parity $s = \pm$) and $(x,\phi) \mapsto (x,-\phi)$ ($\Pi_\phi = \pm$), decoupling the hydrodynamic channels completely at all $(\tau, k)$ into sound ($\{e_0, e_x\}$), transverse shear ($\{e_y\}$), and longitudinal shear ($\{e_z\}$).

#### 1.1 Exact Finite-$\tau$ Operator Spectrum Across Function Spaces

Because $\hat{H}_{\rm free} = 4x^2 - x(1-x^2)\partial_x$ is an unbounded first-order differential operator with regular singular points at $x = 0$ and $x = \pm 1$, the spectrum of $\mathcal{H}(\tau)$ at any finite $\tau > 0$ depends critically on the function space. On each $x$-parity sector ($s = \pm$, represented on $x \in (0, 1)$), introduce the characteristic coordinate
$$s_{\rm ch} \equiv \ln\!\left(\frac{\sqrt{1-x^2}}{x}\right) \in (-\infty, +\infty), \qquad x = (1 + e^{2s_{\rm ch}})^{-1/2}, \qquad \sqrt{1-x^2} = \frac{e^{s_{\rm ch}}}{\sqrt{1+e^{2s_{\rm ch}}}},$$
under which $-x(1-x^2)\partial_x = \partial_{s_{\rm ch}}$ and $dx = -w_0(s_{\rm ch})\,ds_{\rm ch}$ with $w_0(s_{\rm ch}) = \frac{e^{2s_{\rm ch}}}{(1+e^{2s_{\rm ch}})^{3/2}}$ ($\frac{w_0'}{w_0} = -1 + 3x^2$).

1. **Unweighted $L^2(S^2, \frac{d\Omega}{4\pi}) \cong \ell^2(\{(l,m)\})$ and physical $L^1(S^2, \frac{d\Omega}{4\pi})$:**
   - *Unweighted $L^2(S^2)$:* The exact unitary map $(V_2 F)(s_{\rm ch}, \phi) = w_0(s_{\rm ch})^{1/2} F(x(s_{\rm ch}), \phi)$ from $L^2((0,1)\times S^1, dx\frac{d\phi}{2\pi})$ onto $L^2(\mathbb{R}\times S^1, ds_{\rm ch}\frac{d\phi}{2\pi})$ conjugates $\mathcal{H}_{\rm nh}(\tau)$ to
     $$V_2 \mathcal{H}_{\rm nh}(\tau) V_2^{-1} = \frac{1}{\tau}\!\left(\partial_{s_{\rm ch}} + \frac{1}{2} + \frac{5/2}{1+e^{2s_{\rm ch}}}\right) + i k \frac{e^{s_{\rm ch}}}{\sqrt{1+e^{2s_{\rm ch}}}}\cos\phi + \frac{1}{\tau_R}.$$
     The real potential $U_2(s_{\rm ch}) = \frac{1}{2} + \frac{5/2}{1+e^{2s_{\rm ch}}}$ decreases monotonically from $U_2(-\infty) = 3$ ($x \to 1^-$) to $U_2(+\infty) = \frac{1}{2}$ ($x \to 0^+$). Consequently:
     - For $\Re\lambda < \frac{1}{\tau_R} + \frac{1}{2\tau}$, integrating from $s_{\rm ch}' = -\infty$ to $s_{\rm ch}$ ($x' = 1$ down to $x$) yields a bounded resolvent with $\|(\mathcal{H}_{\rm nh}(\tau) - \lambda)^{-1}\|_{L^2\to L^2} \le (\frac{1}{\tau_R} + \frac{1}{2\tau} - \Re\lambda)^{-1}$ (and similarly for $\Re\lambda > \frac{1}{\tau_R} + \frac{3}{\tau}$ by integrating from $s_{\rm ch}$ to $+\infty$).
     - For every $\lambda = \frac{1}{\tau_R} + \frac{1}{2\tau} + i\gamma$ ($\gamma \in \mathbb{R}$, arbitrary $\phi_0 \in [0, 2\pi)$), the normalized sequence localized near $x = 0$ and $\phi = \phi_0$ with $\omega \equiv \tau(\gamma - k\cos\phi_0)$,
       $$F_n(x, \phi) = |x|^{-1/2 - i\omega}\, L_n^{-1/2}\psi\!\left(\frac{-\ln|x| - c_n}{L_n}\right)\eta_n(\phi) \qquad (\times \operatorname{sgn}(x) \text{ for } s = -),$$
       where $\psi \in C_c^1(-1, 1)$ has $\|\psi\|_{L^2} = 1$, $\eta_n$ is $L^2(S^1)$-normalized on $|\phi - \phi_0| < \delta_n \to 0$, $L_n \to \infty$, and $c_n = 2 L_n$, satisfies $\|F_n\|_{L^2} = 1$, $F_n \rightharpoonup 0$, $\|(\mathcal{H}_{\rm nh}(\tau) - \lambda)F_n\|_{L^2} = O(L_n^{-1} + \delta_n + e^{-2L_n}) \to 0$, and $\|P_H F_n\|_{L^2} = O(L_n^{1/2}\delta_n^{1/2} e^{-L_n/2}) \to 0$. Thus the **entire vertical line $\Re\lambda = \frac{1}{\tau_R} + \frac{1}{2\tau}$** lies in the Weyl essential spectrum $\sigma_{\rm ess, W}(\mathcal{H}(\tau))$ (and analogously $\Re\lambda = \frac{1}{\tau_R} + \frac{3}{\tau}$ via $s_{\rm ch} \to -\infty$).
     - For every $\lambda$ in the open strip $\frac{1}{\tau_R} + \frac{1}{2\tau} < \Re\lambda < \frac{1}{\tau_R} + \frac{3}{\tau}$, the adjoint $\mathcal{H}_{\rm nh}(\tau)^\dagger - \bar\lambda$ has an infinite-dimensional $L^2$ kernel, so $\operatorname{codim}\overline{\operatorname{Ran}(\mathcal{H}(\tau) - \lambda)} = \infty$.
     - Hence $\sigma_{L^2}(\mathcal{H}_{\rm nh}(\tau)) = \{\frac{1}{\tau_R} + \frac{1}{2\tau} \le \Re\lambda \le \frac{1}{\tau_R} + \frac{3}{\tau}\}$, and the discrete eigenvalues of $\mathcal{H}(\tau)$ in unweighted $L^2(S^2)$ are the roots of $\det(I - M) = 0$ lying strictly in $\Re\lambda < \frac{1}{\tau_R} + \frac{1}{2\tau}$ ($\Re\sigma < 1/2$). Even at $k = 0$, $\lambda_{m=0}(w, 0)$ crosses $\frac{1}{\tau_R} + \frac{1}{2\tau}$ at $w_*^{(0)} = 0.59857962$, $\lambda_{m=\pm 1} = 1/\tau$ at $w = 1/2$, and $\lambda_z = 2/\tau$ at $w = 3/2$. In global $l \le l_{\max}$ matrix truncations, high-$m$ modes ($l = m = l_{\max}$) sit at $\tau_R^{-1} + A_{l_{\max}}^{l_{\max}}/\tau \to \tau_R^{-1} + (2\tau)^{-1}$ ($1.54545455$ at $l_{\max} = 26$, $1.52427184$ at $l_{\max} = 50$ for $w = 1, k = 0$), reflecting this genuine unweighted-$L^2$ left edge.
   - *Physical angular energy-density space $L^1(S^2, \frac{d\Omega}{4\pi})$:* Under the exact isometry $(V_1 F)(s_{\rm ch}, \phi) = w_0(s_{\rm ch}) F(x(s_{\rm ch}), \phi)$ to $L^1(\mathbb{R}\times S^1)$,
     $$V_1 \mathcal{H}_{\rm nh}(\tau) V_1^{-1} = \frac{1}{\tau}\!\left(\partial_{s_{\rm ch}} + 1 + \frac{1}{1+e^{2s_{\rm ch}}}\right) + i k \frac{e^{s_{\rm ch}}}{\sqrt{1+e^{2s_{\rm ch}}}}\cos\phi + \frac{1}{\tau_R}.$$
     Here $P_H$ is bounded, $\sigma_{L^1}(\mathcal{H}_{\rm nh}(\tau)) = \{\frac{1}{\tau_R} + \frac{1}{\tau} \le \Re\lambda \le \frac{1}{\tau_R} + \frac{2}{\tau}\}$, and the entire line $\Re\lambda = \frac{1}{\tau_R} + \frac{1}{\tau}$ lies in $\sigma_{\rm ess, W}(\mathcal{H}(\tau))$ (via $|x|^{-1-i\omega} L_n^{-1}\psi_1((-\ln|x|-c_n)/L_n)\eta_{1,n}(\phi)$ with a zero-mean localized bump $\eta_{1,n}(\phi)$ so that $\langle e_0, F_n\rangle \equiv 0$ and $\langle e_{x,y}, F_n\rangle = O(\delta_n) \to 0$ uniformly in $\omega$). Crucially, $\Re\lambda < \frac{1}{\tau_R} + \frac{1}{\tau}$ is in $\rho_{L^1}(\mathcal{H}_{\rm nh}(\tau))$, so **all** even-sector hydrodynamic roots (sound and transverse shear) remain genuine isolated $L^1(S^2)$ eigenvalues for all $w > 0$ up to $k_c^{\rm sound}(w)$ and $k_c^{\rm shear}(w)$ (while $\lambda_z = 2/\tau$ exits $L^1(S^2)$ at $w = 1$).

2. **Weighted Hilbert spaces: Appendix A.7 of `2609.20705` (at $k = 0$) and $\mathcal{H}_{5/4}^{(-)}$ (at all $k \ge 0$).**
   - At $k = 0$ in a fixed-$m$ sector ($l \in \mathcal{I} = \{l_0, l_0+2, \dots\}$, parity $s = (-1)^{l+m}$), `2609.20705` Appendices A.6–A.7 introduce the diagonal weight $P = \operatorname{diag}(p_l)$ with $p_{l+2}/p_l = (l-1)/(l+4)$ ($l \ge 2$), $p_l \sim c\,l^{-5/2}$ ($p_0 = p_1 = 1$), defining $\mathcal{H}_P^{(m, s)}$. Under $\widetilde{H}_{\rm free}^{(m, s)} = P^{1/2} H_{\rm free}^{(m, s)} P^{-1/2} = \frac{7}{4}I + K^{(m,s)} + V^{(m,s)}$, $K^{(m,s)}$ is skew-adjoint and $V^{(m,s)}_{ll} = A_l^m - \frac{7}{4} = O(l^{-2})$ is compact at fixed $m$, placing the essential spectrum on the full vertical line $\frac{1}{\tau_R} + \frac{7}{4\tau} + i\mathbb{R}$ in **both** parities. Even non-hydrodynamic sectors ($|m| \ge 2, s=+$) possess one isolated eigenvalue at $\lambda = \frac{1}{\tau_R} + \frac{1}{\tau}$ ($\delta(x) e^{im\phi}$), whereas odd non-hydrodynamic sectors have none. In $(0, -)$, $\lambda_z(\tau, 0) = \frac{2}{\tau}$ lies strictly left of $\frac{1}{\tau_R} + \frac{7}{4\tau}$ **if and only if** $w > \frac{1}{4}$.
   - *Subtlety at finite $k > 0$:* Extending $p_l \sim l^{-5/2}$ isotropically across all $(l, m)$ to $H^{-5/4}(S^2)$ does **not** preserve the $\frac{7}{4}$ edge: along $l = m + 2n$ with $m \to \infty$ at fixed $n$, $A_{m+2n}^m \to \frac{1}{2}$ and $t_{m+2n}^{(m)} = \sqrt{\frac{l-1}{l+4}} B_{l+2}^m \to \frac{1}{2}\sqrt{(2n+1)(2n+2)}$, restoring $\Re\lambda = \frac{1}{\tau_R} + \frac{1}{2\tau}$.
   - *Finite-$k$ odd-sector weighted Hilbert space $\mathcal{H}_{5/4}^{(-)}$:* Define
     $$\mathcal{H}_{5/4}^{(-)} \equiv L^2_{\rm odd}\!\left((-1,1)\times S^1,\, |x|^{5/2}\frac{dx}{2}\frac{d\phi}{2\pi}\right).$$
     Under $(V_{5/4} F)(s_{\rm ch}, \phi) = |x|^{5/4} w_0(s_{\rm ch})^{1/2} F(x(s_{\rm ch}), \phi)$ onto $L^2(\mathbb{R}\times S^1)$,
     $$V_{5/4} \mathcal{H}_{\rm nh}(\tau) V_{5/4}^{-1} = \frac{1}{\tau}\!\left(\partial_{s_{\rm ch}} + \frac{7}{4} + \frac{5/4}{1+e^{2s_{\rm ch}}}\right) + i k \frac{e^{s_{\rm ch}}}{\sqrt{1+e^{2s_{\rm ch}}}}\cos\phi + \frac{1}{\tau_R}.$$
     Both $i k \sqrt{1-x^2}\cos\phi$ and $P_z = |e_z\rangle\langle e_z|$ ($e_z = \sqrt{3} x$, $\|e_z\|_{\mathcal{H}_{5/4}^{(-)}}^2 = \frac{6}{11}$, $|\langle e_z, F\rangle| \le \sqrt{6}\|F\|_{\mathcal{H}_{5/4}^{(-)}}$) are bounded on $\mathcal{H}_{5/4}^{(-)}$ for **all** $k \ge 0$. Hence for every $k \ge 0$ and $\tau > 0$,
     $$\sigma_{\mathcal{H}_{5/4}^{(-)}}(\mathcal{H}_{\rm nh}(\tau)) = \left\{\lambda \in \mathbb{C} \,:\, \frac{1}{\tau_R} + \frac{7}{4\tau} \le \Re\lambda \le \frac{1}{\tau_R} + \frac{3}{\tau}\right\},$$
     the full vertical line $\Re\lambda = \frac{1}{\tau_R} + \frac{7}{4\tau}$ lies in $\sigma_{\rm ess, W}(\mathcal{H}(\tau)|_{\mathcal{H}_{5/4}^{(-)}})$, and the isolated eigenvalues in $\Re\lambda < \frac{1}{\tau_R} + \frac{7}{4\tau}$ are precisely the zeros of $1 - M_{zz}(\lambda; \tau, k) = 0$.

#### 1.2 Exact Continuum Secular Reduction and Analytic Continuation of the Hydrodynamic Green's Function

Starting in the resolvent half-plane $\Re\lambda < \frac{1}{\tau_R} + \frac{1}{2\tau}$ ($\Re\sigma < \frac{1}{2}$, where $\sigma \equiv w(\lambda\tau_R - 1)$, $\kappa \equiv k\tau$), the inhomogeneous equation $(\mathcal{H}_{\rm nh}(\tau) - \lambda) F = g$ on $x \in (0, 1)$ has homogeneous solution
$$F_{\rm hom}(x,\phi) = x^{-\sigma}(1-x^2)^{(\sigma-4)/2}\!\left(\frac{1+\sqrt{1-x^2}}{x}\right)^{-i\kappa\cos\phi}.$$
Integrating from $x' = 1$ down to $x$ gives $(R_{\rm nh}(\lambda) g)(x,\phi) = \tau F_{\rm hom}(x,\phi)\int_x^1 \frac{g(x',\phi)}{x'(1-x'^2)F_{\rm hom}(x',\phi)}\,dx'$. By the rank-4 Woodbury/Schur identity $R(\lambda) = R_{\rm nh}(\lambda) + \tau_R^{-1} R_{\rm nh}(\lambda) P_H R(\lambda)$, the $4\times 4$ hydrodynamic Green's function $G_{ab}(\lambda; \tau, k) \equiv \langle e_a, (\mathcal{H}(\tau) - \lambda)^{-1} e_b\rangle$ satisfies
$$G(\lambda; \tau, k) = \tau_R\left[I_4 - M(\lambda; \tau, k)\right]^{-1} M(\lambda; \tau, k), \qquad M_{ab}(\lambda; \tau, k) \equiv \frac{1}{\tau_R}\left\langle e_a,\, R_{\rm nh}(\lambda) e_b\right\rangle.$$
Setting $x = \operatorname{sech} u$ ($u \in (0,\infty)$), $d = u - u'$, and integrating over $\phi$ yields
$$M_{ab}(\lambda; w, k) = w\int_0^\infty dd\,B_{ab}(\kappa d)\int_0^\infty du'\,\operatorname{sech}(u'+d)\coth^3(u'+d)\tanh^3 u'\left(\frac{\sinh(u'+d)}{\sinh u'}\right)^{\sigma}\tilde e_a(u'+d)\tilde e_b(u'),$$
where $\tilde e_0 = 1$, $\tilde e_x = \tilde e_y = \sqrt{3}\tanh u$, $\tilde e_z = \sqrt{3}\operatorname{sech} u$, and $B_{00} = B_{zz} = J_0$, $B_{0x} = B_{x0} = -i J_1$, $B_{xx} = J_0 - J_1(A)/A$, $B_{yy} = J_1(A)/A$.

Setting $y = e^{-u'} \in (0, 1)$ and $q = e^{-d} \in (0, 1)$ gives
$$\operatorname{sech}(u'+d)\coth^3(u'+d)\tanh^3 u'\left(\frac{\sinh(u'+d)}{\sinh u'}\right)^\sigma du' = 2\,e^{-(1-\sigma)d}\,\frac{(1+q^2 y^2)^2}{(1+y^2)^3}\left(\frac{1-y^2}{1-q^2 y^2}\right)^{3-\sigma} dy.$$
Separating the $q \to 0$ ($d \to \infty$) asymptote gives the exact decomposition $M_{ab} = M_{ab}^{\rm asymp} + M_{ab}^{\rm rem}$, where
$$c_0(\sigma) \equiv 2\int_0^1 \frac{(1-y^2)^{3-\sigma}}{(1+y^2)^3}\,dy, \qquad c_1(\sigma) \equiv 2\int_0^1 \frac{(1-y^2)^{4-\sigma}}{(1+y^2)^4}\,dy, \qquad c_z(\sigma) \equiv 24\int_0^1 \frac{y^2(1-y^2)^{3-\sigma}}{(1+y^2)^4}\,dy,$$
and with $z \equiv (1-\sigma)/\kappa = (\tau_R^{-1} + \tau^{-1} - \lambda)/k$, $R \equiv \sqrt{z^2 + 1}$, and $z_z \equiv (2-\sigma)/\kappa = (\tau_R^{-1} + 2\tau^{-1} - \lambda)/k$:
$$M_{00}^{\rm asymp} = \frac{c_0(\sigma)}{k R}, \quad M_{0x}^{\rm asymp} = \frac{-i\sqrt{3}\,c_1(\sigma)}{k}\!\left(1 - \frac{z}{R}\right), \quad M_{x0}^{\rm asymp} = \frac{-i\sqrt{3}\,c_0(\sigma)}{k}\!\left(1 - \frac{z}{R}\right),$$
$$M_{xx}^{\rm asymp} = \frac{3 c_1(\sigma) z}{k}\!\left(1 - \frac{z}{R}\right), \qquad M_{yy}^{\rm asymp} = \frac{3 c_1(\sigma)}{k}(R - z), \qquad M_{zz}^{\rm asymp} = \frac{c_z(\sigma)}{k\sqrt{z_z^2 + 1}}.$$
Because the subtracted remainder decays as $O(q^2) = O(e^{-2d})$, $M_{ab}^{\rm rem}$ is holomorphic for $\Re\sigma < 3$ ($\Re\lambda < \frac{1}{\tau_R} + \frac{3}{\tau}$) in the even sector and $\Re\sigma < 4$ ($\Re\lambda < \frac{1}{\tau_R} + \frac{4}{\tau}$) in the odd sector, while $c_0, c_1, c_z$ are holomorphic for $\Re\sigma < 4$. Thus although the operator resolvent $(\mathcal{H}(\tau)-\lambda)^{-1}$ ceases to exist on $L^2(S^2)$ at $\Re\lambda = \tau_R^{-1} + (2\tau)^{-1}$ (and on $\mathcal{H}_{5/4}^{(-)}$ at $\tau_R^{-1} + \frac{7}{4}\tau^{-1}$), the hydrodynamic Green's-function matrix elements $G_{ab}(\lambda; \tau, k)$ (and $\langle g, (\mathcal{H}(\tau)-\lambda)^{-1}h\rangle$ for any $g, h \in C^\infty(S^2)$) continue meromorphically across those lines until reaching the square-root branch cuts $\Sigma_{\rm cut}^{(+)}(\tau, k) = \tau_R^{-1} + \tau^{-1} + i[-k, k]$ (even) and $\Sigma_{\rm cut}^{(-)}(\tau, k) = \tau_R^{-1} + 2\tau^{-1} + i[-k, k]$ (odd).

At $k = 0$, $c_0(1) = \frac{\pi}{4}$ gives $\lim_{\tau\to 0^+}(\lambda_{m=0}(\tau, 0) - 1/\tau) = (1 - \pi/4)/\tau_R \approx 0.21460184/\tau_R$; exact integration by parts gives $\hat{H}_{\rm free}^\dagger e_z = 2 e_z$ and $C_1^{\pm 1} = 0, A_1^{\pm 1} = 1$, hence $M_{zz}(\lambda; w, 0) = \frac{w}{2 - \sigma}$ (exact pole $\lambda_z(\tau, 0) = 2/\tau$, and $M_{zz}(1 + \frac{7}{4w}; w, 0) = 4w$, crossing $1$ at $w_c^{(z)} = \frac{1}{4}$), while $\lambda_{m=\pm 1}(\tau, 0) = 1/\tau$ is exact for all $\tau > 0$.

---

### 2. Exact Phase Boundaries and Closed-Form Asymptotics

#### 2.1 Transverse Shear ($T^{0y}$) and Longitudinal Shear ($T^{0z}$): Weighted-Space Gap Closure vs. Smooth-Data Cut Contact

For any $\sigma < 2$ in the odd sector,
$$M_{zz}\!\left(1 + \frac{\sigma}{w};\, w,\, k\right) = 3 w \int_0^\infty d\epsilon\, J_0(k w \epsilon)\, G_z(\epsilon; \sigma), \qquad G_z(\epsilon; \sigma) \equiv \int_0^\infty du'\,\frac{\sinh^{3-\sigma} u'}{\cosh^4 u'}\,\frac{\cosh(u'+\epsilon)}{\sinh^{3-\sigma}(u'+\epsilon)}.$$
On the even cut $\sigma = 1$ ($\lambda = \tau_R^{-1} + \tau^{-1}$) and the odd smooth-data cut $\sigma = 2$ ($\lambda = \tau_R^{-1} + 2\tau^{-1}$), setting $t = w\epsilon$ and $t' = \tanh u'$ reduces both kernels to elementary closed forms ($a = \tanh\epsilon$, $b = \operatorname{sech}\epsilon$):
$$M_{yy}\!\left(1 + \frac{1}{w}; w, k\right) = 3\int_0^\infty dt\,\frac{J_1(k t)}{k t}\,F_{\rm sh}\!\left(\frac{t}{w}\right), \qquad M_{zz}\!\left(1 + \frac{2}{w}; w, k\right) = 3\int_0^\infty dt\,J_0(k t)\,F_z\!\left(\frac{t}{w}\right),$$
$$F_{\rm sh}(\epsilon) = \frac{2}{3}a + b^2\!\left(\frac{\pi}{4} - a + \frac{\pi}{2}a^2\right) - a^3 b \ln\coth\!\left(\frac{\epsilon}{2}\right), \qquad F_z(\epsilon) = \frac{1}{3}a + b^2\!\left(-\frac{\pi}{4} + a + \frac{\pi}{2}b^2\right) - a b^3 \ln\coth\!\left(\frac{\epsilon}{2}\right).$$

- **Transverse shear ($k_c^{\rm shear}(w)$, exact $L^1(S^2)$ gap closure & $\Sigma_{\rm cut}^{(+)}$ contact):**
  - *Early-time ($w \to 0^+$):* Since $c_1(1) = \frac{2}{3}$, $M_{yy}^{\rm asymp} = \frac{2}{k}(\sqrt{z^2+1}-z) = 1$ inverts to $z = \frac{1}{k} - \frac{k}{4}$, proving $\lim_{w\to 0^+}(\lambda_{\rm shear} - \tau^{-1}) = \frac{1}{4}k^2\tau_R$ ($0 \le k\tau_R \le 2$) and $k_c^{\rm shear}(0^+)\tau_R = 2$. At $O(w)$, $c_1'(1) = \int_0^{\pi/2}\cos^3\theta[2\ln\cos(\theta/2) - \ln\cos\theta]\,d\theta = \frac{5\pi}{12} - \frac{1}{3} - \frac{4}{3}\ln 2$ gives $k_c^{\rm shear}(w)\tau_R = 2 + (\frac{5\pi}{4} - 1 - 4\ln 2) w + O(w^2) \approx 2 + 0.1544020947\,w$.
  - *Late-time ($w \to \infty$):* $F_{\rm sh}(\epsilon) = \frac{\pi}{4} - \frac{1}{3}\epsilon + O(\epsilon^2)$ gives $M_{yy} = \frac{3\pi}{4k} - \frac{1}{k^2 w} + O(w^{-2}) = 1$, hence $k_c^{\rm shear}(w)\tau_R = \frac{3\pi}{4} - \frac{4}{3\pi w} + O(w^{-2}) \approx 2.3561944902 - \frac{0.4244131816}{w}$.

- **Longitudinal shear in the weighted space $\mathcal{H}_{5/4}^{(-)}$ ($k_{c,\mathrm{gap}}^{(z)}(w)$, odd continuum $\sigma = \frac{7}{4}$, $\Re\lambda = \tau_R^{-1} + \frac{7}{4}\tau^{-1}$):**
  - *Threshold ($w_c^{(z)} = \frac{1}{4}$) & square-root scaling ($w \to \frac{1}{4}^+$):* Because $M_{zz}(1 + \frac{7}{4w}; w, 0) = 4w$ and $M_{zz}$ decreases monotonically with $k$, a gapped eigenvalue exists **if and only if** $w > \frac{1}{4}$. Expanding $J_0(k w \epsilon) = 1 - \frac{1}{4}k^2 w^2 \epsilon^2 + O(k^4)$ gives $M_{zz}(1 + \frac{\sigma}{w}; w, k) = \frac{w}{2-\sigma} - \frac{1}{4}w^3 k^2 I_2(\sigma) + O(k^4)$ with $I_2(\sigma) \equiv 3\int_0^\infty \epsilon^2 G_z(\epsilon; \sigma)\,d\epsilon$, yielding exact continuum diffusion $D_z(w) = \frac{1}{4}w^3 I_2(2-w)$ ($D_z(\frac{1}{4}) = \frac{1}{256}I_2(\frac{7}{4}) = 0.4549800833$, $I_2(\frac{7}{4}) = 116.4749013324$). Setting $\lambda_z(w, k) = \tau_R^{-1} + \frac{7}{4}\tau^{-1}$ proves
    $$k_{c,\mathrm{gap}}^{(z)}(w)\,\tau_R = \frac{2}{\sqrt{D_z(1/4)}}\sqrt{w - \frac{1}{4}} + O\!\left((w - 1/4)^{3/2}\right) \approx 2.9650621620\,\sqrt{w - \frac{1}{4}}.$$
  - *Late-time ($w \to \infty$) for general $\sigma \le 2$ ($\alpha = 3 - \sigma > 0$):* Matching inner ($u' = \epsilon v$) and outer layers proves
    $$G_z(\epsilon; \sigma) = \frac{\pi}{4} - \alpha\,\epsilon\ln\!\left(\frac{2}{\epsilon}\right) + \left[\frac{4}{3} + \alpha\left(\psi(\alpha) + \gamma_E\right)\right]\epsilon + O(\epsilon^2).$$
    Using $\int_0^\infty J_0(kt)\,dt = \frac{1}{k}$, $\int_0^\infty t J_0(kt)\,dt = 0$, and $\int_0^\infty t\ln t\, J_0(kt)\,dt = -\frac{1}{k^2}$ gives $k_c^{(z)}(\sigma; w)\tau_R = \frac{3\pi}{4} - \frac{4(3-\sigma)}{\pi w} + O(w^{-2})$, so at $\sigma = \frac{7}{4}$:
    $$k_{c,\mathrm{gap}}^{(z)}(w)\,\tau_R = \frac{3\pi}{4} - \frac{5}{\pi w} + O(w^{-2}) \approx 2.3561944902 - \frac{1.5915494309}{w}.$$

- **Longitudinal shear smooth-data Green's-function cut contact ($k_{c,\mathrm{cut}}^{(z)}(w)$, $\sigma = 2$, $\Re\lambda = \tau_R^{-1} + 2\tau^{-1}$; NOT gap closure in $\mathcal{H}_{5/4}^{(-)}$):**
  - *Early-time ($w \to 0^+$):* $c_z(2) = 1$ yields $\lim_{w\to 0^+}(\lambda_z - 2/\tau) = \tau_R^{-1}(1 - \sqrt{1-(k\tau_R)^2})$ ($0 \le k\tau_R \le 1$) and $k_{c,\mathrm{cut}}^{(z)}(w)\tau_R = 1 + (1 + \frac{\pi}{4} - 2\ln 2) w + O(w^2) \approx 1 + 0.3991038023\,w$.
  - *Late-time ($w \to \infty$):* Setting $\sigma = 2$ gives $k_{c,\mathrm{cut}}^{(z)}(w)\tau_R = \frac{3\pi}{4} - \frac{4}{\pi w} + O(w^{-2}) \approx 2.3561944902 - \frac{1.2732395447}{w}$. Strictly $k_{c,\mathrm{gap}}^{(z)}(w) < k_{c,\mathrm{cut}}^{(z)}(w)$ for all $w > \frac{1}{4}$ (at $w = 1$: $1.32529792 < 1.50666359$); between the two curves (and for all $k < k_{c,\mathrm{cut}}^{(z)}$ when $w \le \frac{1}{4}$), the root of $1 - M_{zz} = 0$ is a resonant pole of the analytically continued smooth-data Green's function lying to the right of the weighted-space odd continuum $\tau_R^{-1} + \frac{7}{4}\tau^{-1}$, not a gapped eigenvalue in $\mathcal{H}_{5/4}^{(-)}$ or $\mathcal{H}_P$.

#### 2.2 Sound Channel: Early-Time Algebraic Equation, Infrared EP, and UV Divergence $k_c^{\rm sound} \sim C w^{-1/2}$

Using $M_{00}^{\rm asymp} M_{xx}^{\rm asymp} - M_{0x}^{\rm asymp} M_{x0}^{\rm asymp} = \frac{3 c_0(\sigma) c_1(\sigma)}{k^2}(1 - \frac{z}{R})$, the asymptotic secular determinant collapses to
$$\mathcal{D}_{\rm asymp}(z; \sigma, k) = 1 - \frac{c_0(\sigma)}{k R} - \frac{3 c_1(\sigma) z}{k}\!\left(1 - \frac{z}{R}\right) + \frac{3 c_0(\sigma) c_1(\sigma)}{k^2}\!\left(1 - \frac{z}{R}\right).$$
- **Infrared exceptional point $k_{\rm EP}(w)$:** At $w \to 0^+$, $\sigma \to 1$ ($c_0(1) = \pi/4$, $3c_1(1) = 2$), the two real roots coalesce at the double root $k_{\rm EP}(0^+)\tau_R = 0.147456121630$, $z_{\rm EP} = 6.035813974757$, $\lambda_{\rm EP} - \tau^{-1} = 0.109982280400/\tau_R$. At $w \gg 1$, the hydrodynamic $2\times 2$ block yields $k_{\rm EP}(w)\tau_R = \frac{1}{2\sqrt{3}\,w} + O(w^{-2})$.
- **UV divergence $k_c^{\rm sound}(w)\tau_R \sim C w^{-1/2}$:** On $\Sigma_{\rm cut}^{(+)}$ ($\sigma = 1 + i s\kappa$, $z = -i s$, $s = \omega_c/k_c$, $R = \sqrt{1-s^2}$), balancing real $O(1)$ ($k R = 2 + \frac{\pi}{4}$, hence $1 - s \sim \frac{(2+\pi/4)^2}{2 C^2} w \approx 0.1306762\,w$) and imaginary $O(i w^{1/2})$ terms gives
  $$C = \sqrt{\frac{4 + \pi}{c_0'(1) + 3 c_1'(1)}} = \sqrt{\frac{4 + \pi}{G + \pi - \frac{1}{2} - \left(4 + \frac{\pi}{4}\right)\ln 2}} = 5.448464089754\ldots,$$
  where $G = 0.915965594177\ldots$ is Catalan's constant and $c_0'(1) + 3c_1'(1) = 0.240573002951$.

---

### 3. Exact Late-Time Spectral-Gap Identity and Moment/Sector Populations

At $\tau \to \infty$, $\mathcal{H}_\infty = i k \hat{H}_g + \tau_R^{-1}(I - P_{l\le 1})$ is bounded on unweighted $L^2(S^2)$ with essential spectrum $\tau_R^{-1} + i[-k, k]$ and Hermitian $\hat{H}_g$, $I - P_{l\le 1}$. Taking $\Re(\Psi^\dagger \mathcal{H}_\infty \Psi)$ for any eigenmode $\mathcal{H}_\infty\Psi = \epsilon\Psi$ eliminates $i k\,\Psi^\dagger \hat{H}_g\Psi$ and proves identically:
$$\frac{\|\psi_{l\le 1}\|^2}{\|\Psi\|^2} = 1 - \Re(\epsilon\tau_R) = \Delta(k)\tau_R \qquad \forall\, k \in [0, k_c(\infty)].$$
For the sound eigenmode ($v = \epsilon/(ik)$, $\mu = \sin\theta\cos\phi$, $F_{\rm sound}(\mu) = \frac{1 + 3v\mu}{a + i k\tau_R\mu}$, $a = 1 - \epsilon\tau_R$), conservation gives $\langle P_2(\mu), F_{\rm sound}\rangle = \frac{1}{2}(3v^2 - 1)$, yielding
$$\frac{\|\psi_{l\le 2}\|^2}{\|\Psi\|^2} = \left[1 - \Re(\epsilon\tau_R)\right]\!\left(1 + \frac{5|3v^2 - 1|^2}{4(1 + 3|v|^2)}\right),$$
and partial fractions in $\phi$ yield exact Fourier sector populations $r_{|m|\le M}(k)$. Small-$k$ expansion gives exact integer-power laws: $\|\psi_{l\le 1}\|^2/\|\Psi\|^2 = 1 - \frac{2}{15}(k\tau_R)^2 + O(k^4)$, $r_{|m|\le 1} = 1 - \frac{1}{10}(k\tau_R)^2 + O(k^4)$, $\|\psi_{l\le 2}\|^2/\|\Psi\|^2 = 1 - \frac{6}{175}(k\tau_R)^4 + O(k^6)$, $r_{|m|\le 2} = 1 - \frac{3}{140}(k\tau_R)^4 + O(k^6)$. As $k \to k_c^{\rm sound}(\infty)^-$, $\|\psi_{l\le L}\|^2/\|\Psi\|^2 \propto (k_c - k)$ and $r_{|m|\le M} \propto (k_c - k)\ln(1/(k_c - k))$.

---

### 4. Exact Characteristic Volterra Solution and Proof of $\tau_D(k, m)$

Integrating the PDE along boost-invariant characteristics ($\frac{x}{\sqrt{1-x^2}}\tau = \text{const}$, $\phi = \text{const}$) with $R(\tau,\tau'; x) = \sqrt{1 - x^2 + (\tau/\tau')^2 x^2}$, $\Phi(\tau,\tau'; x) = \frac{(\tau^2 - \tau'^2)\sqrt{1-x^2}}{\tau + \tau' R}$, and damping factor $D(\tau, \tau') = \exp(-\int_{\tau'}^\tau d\tau''/\tau_R(\tau''))$ yields the exact continuum solution $F = F_{\rm free} + F_{\rm coll}$ for **any** $\tau_R(\tau)$:
$$F_{\rm free}(x,\phi,\tau) = D(\tau,\tau_0) R(\tau,\tau_0;x)^{-4} e^{-i k\cos\phi\,\Phi(\tau,\tau_0;x)} F_0(x'(\tau_0),\phi),$$
$$F_{\rm coll}(x,\phi,\tau) = \int_{\tau_0}^\tau \frac{d\tau'}{\tau_R(\tau')}\,D(\tau,\tau') R(\tau,\tau';x)^{-4} e^{-i k\cos\phi\,\Phi(\tau,\tau';x)} F_{\rm eq}(x'(\tau'),\phi,\tau').$$
Changing variables to $x' = (\tau/\tau') x/R$ ($R^{-4} dx = (\tau'/\tau) S(x',\tau'/\tau)\,dx'$, $S(x',r) = \sqrt{1 - x'^2 + r^2 x'^2}$) closes $E = \tau T^{00}$, $J_x = \tau T^{0x}$, $J_y = \tau T^{0y}$ into exact 2-component (sound) and 1-component (transverse shear) linear Volterra integral equations with zero $l_{\max}$ truncation.

For constant $\tau_R$ (`2609.20705`):
1. **Free-streaming term ($k\tau \ll 1$, $\tau \gg \tau_0$):** $L_{l,m}^{\rm free}(\tau) = \frac{\tau_0}{\tau} e^{-(\tau-\tau_0)/\tau_R} \mathcal{P}_l^m(0) a_0^{(m)}(\tau_0)[1 + O(\tau_0/\tau, k\tau)]$, proving exact $k = 0$ sector attractor ratios $R_0 = \mathcal{P}_{l'}^m(0)/\mathcal{P}_m^m(0)$ ($L_{42}/L_{22} = -\sqrt{3}/2$, $L_{62}/L_{22} = 0.84317110$, $L_{73}/L_{33} = 0.79549513$, $L_{84}/L_{44} = 0.76444424$), right ground state $\phi_0^{(m)} = \delta(x) e^{im\phi}$ (in $\mathcal{H}_P^{(m,+)}$), and left ground state $\varphi_0^{(m)} = \sqrt{1-x^2}\,e^{im\phi}$.
2. **Class 1 (nonzero initial transverse momentum, $T^{0x}(\tau_0)$ or $T^{0y}(\tau_0) \neq 0$):** Expanding $J_{m-1}(k\Phi)$ at $k\tau_R \ll 1$, $\tau \gg \tau_R$ gives $G_m(\tau) = 1 + \frac{3m(m-1)}{2(2m+3)}\frac{\tau_R}{\tau} + O(\tau^{-2})$ and $R_{\rm glob}(\tau) = \alpha_{m,p}(\tau_R/\tau)^p + O(\tau^{-p-1})$ ($\alpha_{m,1} = -\frac{m(m+9)}{2} b_{m+2}^m$, $\alpha_{m,2} = \frac{m(m+1)(m^2+21m+118)}{8} b_{m+4}^m b_{m+2}^m$). Solving $L_{m+2p,m}(\tau_D)/L_{m,m}(\tau_D) = \frac{1}{2} R_0$ proves
   $$\left(1 - \Gamma k^2\tau_R^2\right)\frac{\tau_D}{\tau_R} = (m - 1)\ln\!\left(\frac{1}{k\tau_R}\right) - \ln R_m - \ln\!\left(1 + \frac{3m(m-1)}{2(2m+3)}\frac{\tau_R}{\tau_D}\right) - \ln\!\left(1 - \frac{2 R_{\rm glob}(\tau_D)}{R_0}\right) + O\!\left(\tau_D^{-3}\right),$$
   valid for $\tau_D > \tau_{\rm floor}(m, l')$ (where $R_{\rm glob}(\tau_{\rm floor}) = \frac{1}{2}R_0$) and $k\tau_D \ll 1$ ($\Gamma = \frac{1}{5}$ shear, $\frac{2}{15}$ sound).
3. **Class 2 (zero initial transverse flow, $T^{0x}(\tau_0) = T^{0y}(\tau_0) = 0$):** Conformal tracelessness and Bjorken conservation yield the exact pre-flow identity
   $$J_x(\tau) = -\frac{i k}{2}\left[\tau^2\varepsilon(\tau) - \tau_0^2\varepsilon(\tau_0)\right] - i k\int_{\tau_0}^\tau \tau'\frac{T^{xx}-T^{yy}}{2}\,d\tau' + O(k^3).$$
   On the $k = 0$ Bjorken energy attractor $\tau\varepsilon(\tau) = E_\infty \tau^{-1/3}(1 - \frac{16}{45}\tau_R/\tau + O(\tau^{-2}))$ ($E_\infty/E_0 = 0.95922469$ for the isotropic initial state $F_0 = E_0/\tau_0$ at $\tau_0 = 10^{-3}\tau_R$; vs. $1.2228$ for a squeezed $\delta(x)$ initial state as $\tau_0 \to 0^+$), $J_x(\tau) \propto k\tau^{2/3}$, shifting the asymptotic slope from $m - 1$ to **$m$** with a universal $-\frac{2}{3}\ln(\tau_D/\tau_R)$ shift:
   $$\left(1 - \frac{2}{15}k^2\tau_R^2\right)\frac{\tau_D}{\tau_R} = m\ln\!\left(\frac{1}{k\tau_R}\right) - \frac{2}{3}\ln\!\left(\frac{\tau_D}{\tau_R}\right) - \ln R_m^{(E)} - \ln\!\left(1 + \frac{c_{1,m}^{(E)}}{\tau_D/\tau_R}\right) - \ln\!\left(1 - \frac{2 R_{\rm glob}(\tau_D)}{R_0}\right) + O(\tau_D^{-2/3}),$$
   with $R_m^{(E)} = \frac{E_\infty}{2} R_m$ and $c_{1,m}^{(E)} = \frac{3m(m-1)}{2(2m+3)} - \frac{2}{3}(m-1) - \frac{16}{45}$. Mixed initial conditions tilt the finite-$k$ effective slope upward from $m - 1$ toward $m$, explaining the fitted slopes $a_m = (1.03, 2.03, 3.17)$ in `2609.20705` Sec. 4.4.

---

### 5. Non-Adiabaticity at $w \lesssim 1$, Time-Dependent Volterra Dynamics, and Self-Consistent Conformal RTA Background

#### 5.1 Breakdown of the Instantaneous-Mode Picture at $w \lesssim 1$ and Exact Free-Streaming Limit

Although the instantaneous operator $\mathcal{H}(\tau)$ admits exact continuum poles and phase boundaries down to $w \to 0^+$ (Secs. 1–2), **instantaneous eigenmodes do not govern the time-dependent evolution for $w = \tau/\tau_R \lesssim 1$**. Two exact results establish this directly from the time-dependent PDE:

1. **Exact adiabaticity bound $\Delta(w, k)\tau \le w$:** For both even-sector hydrodynamic poles (sound and transverse shear), $\Re\lambda_{\rm hydro}(w, k) \ge \tau^{-1}$, whereas the even smooth-data cut / $L^1(S^2)$ continuum edge sits at $\Re\lambda = \tau_R^{-1} + \tau^{-1}$. Therefore the instantaneous spectral gap obeys
   $$\Delta(w, k) \equiv \frac{1}{\tau_R} + \frac{1}{\tau} - \Re\lambda_{\rm hydro}(w, k) \le \frac{1}{\tau_R} \implies \Delta(w, k)\,\tau \le \frac{\tau}{\tau_R} = w.$$
   Since the instantaneous eigenbasis rotates on the expansion timescale $|\mathcal{A}_{nm}| = |\varphi_n^\dagger \partial_\tau \phi_m| \sim O(\tau^{-1})$, the adiabaticity criterion $|\mathcal{A}_{nm}|/\Delta \ll 1$ (`2609.20705` Sec. 2.2) fails whenever $w \lesssim 1$. In particular, integrating the frozen-time spectral gap $\int \Delta\,d\tau'$ down to $w = 0$ does **not** define valid de-hydrodynamization times or 1-$e$-fold survival cutoffs.

2. **Exact early-time time-dependent shear Volterra equation vs. frozen-time eigenvalue:** Using the exact characteristic representation of Sec. 4 for **any** time-dependent relaxation time $\tau_R(\tau)$ with $u(\tau) \equiv \int_0^\tau d\tau'/\tau_R(\tau')$ and $D(\tau, \tau') = e^{-(u(\tau) - u(\tau'))}$, consider a longitudinally squeezed ($x = 0$) transverse-shear initial state $F_0(x, \phi) = \frac{4}{\tau_0} J_{y,0}\,\delta(x)\sin\phi$ as $\tau_0 \to 0^+$ (note that any smooth $m = \pm 1$ ($\propto \sin\phi$) transverse-shear initial distribution at $\tau_0 \to 0^+$ collapses onto the same $x = 0$ free-streaming kernel $K_{yy}(\tau, 0; k) = 3\int_0^1 (1-x'^2)\frac{J_1(k\tau)}{k\tau}\,dx' = \frac{2 J_1(k\tau)}{k\tau}$). The scaled momentum density $J_y(\tau) \equiv \tau T^{0y}(\tau)$ satisfies the exact continuum Volterra equation
   $$J_y(\tau) = D(\tau, 0)\,\frac{2 J_1(k\tau)}{k\tau}\,J_{y,0} + \int_0^\tau \frac{d\tau'}{\tau_R(\tau')}\,D(\tau, \tau')\,K_{yy}(\tau, \tau'; k)\,J_y(\tau'),$$
   $$K_{yy}(\tau, \tau'; k) \equiv 3\int_0^1 dx'\,(1 - x'^2)\,\frac{J_1(A)}{A}, \qquad A(\tau, \tau', x') = k\frac{(\tau^2 - \tau'^2)\sqrt{1-x'^2}}{\tau\sqrt{1 - x'^2 + (\tau'/\tau)^2 x'^2} + \tau'}.$$
   In the early-time regime $w \ll 1$ ($u(\tau) \ll 1$), the collisional term is $O(w)$ and the exact evolution reduces to
   $$\frac{\tau T^{0y}(\tau)}{J_{y,0}} = \frac{2 J_1(k\tau)}{k\tau} + O(w) = 1 - \frac{1}{8}(k\tau)^2 + O(k^4\tau^4, w),$$
   yielding an actual damping rate
   $$-\partial_\tau \ln\!\big(\tau T^{0y}(\tau)\big) = \frac{k^2\tau}{4} + O(k^4\tau^3, k^2\tau w) = w\cdot\left(\frac{k^2\tau_R}{4}\right) + \cdots,$$
   which is suppressed by a factor of $w = \tau/\tau_R \ll 1$ relative to the frozen-time eigenvalue rate $\lambda_{\rm shear}(0^+, k) - \tau^{-1} = \frac{k^2\tau_R}{4}$ (Sec. 2.1). Physically, the instantaneous eigenmode at $w \ll 1$ presupposes that transverse free-streaming has had a full collision time $\tau_R$ to build up the shear stress $T^{xy} \simeq -i\frac{k\tau_R}{4} T^{0y}$, whereas at proper time $\tau \ll \tau_R$ only $T^{xy} \simeq -i\frac{k\tau}{4} T^{0y}$ has developed. (Analogously, in the sound channel a squeezed initial state $F_0 = \frac{2}{\tau_0} E_0 \delta(x)$ gives $E_{\rm free} = D(\tau,0) J_0(k\tau)$ and $J_{x,\rm free} = -i D(\tau,0) J_1(k\tau)$, streaming at speed $1$ rather than $c_s = 1/\sqrt{3}$.)

   Direct numerical integration of the exact shear Volterra equation confirms this non-adiabaticity quantitatively in both constant-$\tau_R$ and power-law-$\tau_R$ settings:
   - *Constant $\tau_R = 1$, $k\tau_R = 1$:* The actual damping rate $-\partial_\tau\ln J_y$ tracks $k^2\tau/4$ at small $w$ ($0.01217$ vs. $0.01250$ at $w = 0.05$, only $4.9\%$ of the instantaneous eigenvalue $\lambda_{\rm shear} - \tau^{-1} = 0.24880$), reaches only $67.4\%$ of the instantaneous eigenvalue at $w = 1$ ($0.15545$ vs. $0.23080$), and approaches the instantaneous eigenvalue only for $w \gtrsim 2$ ($94.2\%$ at $w = 2$, $102.8\%$ at $w = 4$, $100.5\%$ at $w = 10$).
   - *Power-law $\tau_R(\tau) = \tau_*(\tau/\tau_*)^{1/3}$ ($w = (\tau/\tau_*)^{2/3}$, $u = \frac{3}{2}w$):* As a concrete benchmark, taking $K = k\tau_* = 1.82369103$ and integrating from the squeezed state up to $w = 1.41977538$ ($\tau/\tau_* = 1.69172380$, where $K\sqrt{w} = k_c^{\rm shear}(w)\tau_R$), the exact continuum Volterra equation yields $J_y = 0.49803835$, i.e., **$-\ln J_y = 0.697078$ $e$-folds** of damping, whereas integrating the frozen-time eigenvalue $\int_0^\tau (\lambda_{\rm shear} - \tau'^{-1})\,d\tau'$ yields **$1.129663$ $e$-folds** (a $+62.06\%$ overestimate). An independent sparse $l_{\max} = 36$ moment-ODE integration of `2609.20705` from a smooth pure $(l=1, m=1)$ initial state at $\tau_0 = 0.1$ directly verifies the shear kernel $K_{yy}(\tau, \tau'; k)$ to $4.24\times 10^{-7}$ ($J_y^{\rm Vol} = 0.53009249$ vs. $J_y^{\rm ODE} = 0.53009291$).

#### 5.2 Self-Consistent Conformal RTA Bjorken Background vs. $T \propto \tau^{-1/3}$ and Late-Time ($w > 1$) Spectral Boundaries

In addition to non-adiabaticity at $w \lesssim 1$, using the ideal-hydrodynamic cooling law $T(\tau) \propto \tau^{-1/3}$ ($\tau_R(\tau) \propto \tau^{1/3}$) down to $w = 0$ is inconsistent with conformal RTA Bjorken flow (`1304.0665`, `1305.7234`, `1704.08699`, `2004.06751`). In a self-consistent conformal RTA Bjorken background, $\tau_R(\tau) = 5(\eta/s)/T(\tau)$ where $T(\tau) \propto \varepsilon(\tau)^{1/4}$ is fixed by Landau matching and $E(\tau) = \tau\varepsilon(\tau)$ obeys the exact nonlinear attractor integral equation (`1304.0665` Eq. (4); `1305.7234` Sec. 4.1)
$$E(\tau) = D(\tau, 0)\,E_0 + \int_0^\tau \frac{d\tau'}{\tau_R(\tau')}\,D(\tau, \tau')\,H\!\left(\frac{\tau'}{\tau}\right) E(\tau'), \qquad H(r) \equiv \int_0^1 dx'\sqrt{1 - x'^2 + r^2 x'^2} = \frac{1}{2}\!\left(r + \frac{\arcsin\sqrt{1-r^2}}{\sqrt{1-r^2}}\right).$$
Because $\tau\partial_\tau \ln w = 1 + \frac{1}{4}\tau\partial_\tau\ln\varepsilon = \frac{3}{4} - \frac{1}{4}\frac{P_L}{\varepsilon}$ (`2004.06751` Sec. III.D):
- **At $w \ll 1$ (free-streaming):** $P_L/\varepsilon \to 0 \implies \varepsilon \propto \tau^{-1}$, so **$T(\tau) \propto \tau^{-1/4}$**, $\tau_R(\tau) \propto \tau^{1/4}$, $w(\tau) \propto \tau^{3/4}$, and $u(\tau) = \int_0^\tau d\tau'/\tau_R \sim \frac{4}{3}w$ (NOT $\frac{3}{2}w$). Relative to the asymptotic ideal-cooling pseudo-temperature $T_{\rm id}(\tau) \equiv (\tau^{1/3}T)_\infty \tau^{-1/3}$ and $\tau_* \equiv [5(\eta/s)/(\tau^{1/3}T)_\infty]^{3/2}$ ($w_{\rm id} = (\tau/\tau_*)^{2/3}$),
  $$\frac{T(\tau)}{T_{\rm id}(\tau)} = \frac{w(\tau)}{w_{\rm id}(\tau)} = \frac{\tau_R^{\rm id}(\tau)}{\tau_R(\tau)} \;\underset{w\to 0^+}{\sim}\; A_{\rm fs}\,w^{1/9}, \qquad A_{\rm fs} = E_\infty^{-1/4}, \qquad C_\infty = \left(\frac{5}{4\pi}\right)^{4/9} E_\infty.$$
- **At $w \gg 1$ (hydrodynamics):** $P_L/\varepsilon \to \frac{1}{3} - \frac{16}{45w}$ gives $\tau^{4/3}\varepsilon(\tau) = (\tau^{4/3}\varepsilon)_\infty(1 - \frac{8}{15w} + O(w^{-2}))$ (`2004.06751` Sec. III.D) and $T(\tau) \to T_{\rm id}(\tau) \propto \tau^{-1/3}$.

Solving the nonlinear integral equation directly without moment truncation (`verify.py` Sec. `[5c]`) recovers $b_1 = -0.53335$ (exact $-\frac{8}{15} = -0.53333$) and yields $E_\infty = 1.31662$, $A_{\rm fs} = 0.93354$, and $C_\infty = 0.87413$ ($C_\infty^{-1} = 1.1440$, matching the $\tilde w \to 0.01$ Boltzmann RTA free-streaming asymptote in Kamata et al. `2004.06751` Fig. 2 and Sec. III.D, $C_\infty \approx 0.9$; note that Giacalone–Mazeliauskas–Schlichting `1908.02866` Fig. 1 quotes $C_\infty = 0.87$ for QCD kinetics and $C_\infty = 0.92$ for Boltzmann RTA when matched near $\tilde w \sim 0.1$, where our exact curve gives $\tilde w^{4/9}/\mathcal{E}(0.1) = 0.91227$). The true temperature deviates strongly from $T_{\rm id}$ at small $w$: $T/T_{\rm id} = 0.43329$ ($w = 10^{-3}$), $0.55940$ ($w = 0.01$), $0.71970$ ($w = 0.1$), $0.89763$ ($w = 1$), reaching $0.95016$ at $w_{\rm hyd} = 4\pi/5 = 2.513274$ and $0.98675$ at $w = 10$. Replacing $\tau_R \propto \tau^{1/3}$ by the exact self-consistent RTA background $\tau_R(\tau) = 5(\eta/s)/T(\tau)$ in the linear shear Volterra equation at $K = 1.82369103$ yields $0.93928$ $e$-folds up to the same $w = 1.419775$ (which is delayed to $\tau/\tau_* = 1.91644$ because $T < T_{\rm id}$), or $0.75585$ $e$-folds up to the same $\tau/\tau_* = 1.69172$ ($w = 1.29873$, stronger than $0.69708$ because $\tau_R > \tau_R^{\rm id}$ weakens early collisional isotropization).

Furthermore, inserting the self-consistent background $\tau_R(\tau)$ into the fixed-kernel linear shear equation of `2609.20705` isolates only the effect of the relaxation-time history $\tau_R(\tau)$. As shown in Kamata et al. (`2004.06751` Sec. IV and Sec. IV.A), linearizing the full conformal RTA Boltzmann equation around an *anisotropic* Bjorken background ($P_L \neq P_T \neq \varepsilon/3$, $f_{\rm BG} \neq f_{\rm eq}$) introduces additional background-anisotropy modifications absent from `2609.20705`: (i) linearized Landau matching gives $\delta u^i = \delta T^{\tau i}/(\varepsilon + P_T)$ rather than $\delta T^{\tau i}/(\frac{4}{3}\varepsilon)$, and (ii) linearizing $p_\mu u^\mu(f - f_{\rm eq})/\tau_R$ produces an extra $(f_{\rm BG} - f_{\rm eq})\delta u^\mu$ term even in pure transverse shear (where $\delta T = 0$), replacing `2609.20705`'s isotropic collision target $3\sqrt{1-x^2}\sin\phi\,\delta T^{0y}$ by the momentum-conserving anisotropic target $\frac{F_{\rm BG}(x,\tau) + 3\varepsilon(\tau)}{\varepsilon(\tau) + P_T(\tau)}\sqrt{1-x^2}\sin\phi\,\delta T^{0y}$ (while in the sound channel $\tau_R(T) \propto T^{-1}$ additionally generates $(f_{\rm BG} - f_{\rm eq})\frac{\partial\ln\tau_R}{\partial\ln T}\frac{\delta T}{T}$). All of these background-anisotropy modifications vanish only at late times ($w \gg 1$) where $f_{\rm BG} \to f_{\rm eq}$ and $P_T \to \varepsilon/3$.

Accordingly, instantaneous spectral phase boundaries of $\mathcal{H}(\tau)$ should be interpreted physically only in the late-time regime $w > 1$ where both adiabatic tracking holds and $T \approx T_{\rm id}$. Evaluated at the KøMPøST hydrodynamization scale $w_{\rm hyd} = 4\pi/5 = 2.513274$ (`1805.01604`, where $\tau_{\rm hydro} \approx 4\pi(\eta/s)/T_{\rm id}$, conformal RTA gives $\tau_R = 5(\eta/s)/T$, and $T/T_{\rm id} = 0.95016$), the exact instantaneous fixed-$\tau_R$ boundaries of $\mathcal{H}(\tau)$ are:
$$k_c^{\rm shear}\tau_R = 2.23038180\;(-5.34\%), \quad k_c^{\rm sound}\tau_R = 5.16042812\;(+13.88\%),$$
$$k_{c,\mathrm{gap}}^{(z)}\tau_R = 1.81922030\;(-22.79\%), \quad k_{c,\mathrm{cut}}^{(z)}\tau_R = 1.92662734\;(-18.23\%),$$
relative to static ($\tau \to \infty$) RTA.

## Verification

The self-contained script `verify.py` (Python 3, `numpy`, `scipy` only; zero network calls; runtime 25.47 s under `env -i python3 -B -W error`) verifies every claim, function-space Weyl sequence, limiting case, time-dependent Volterra evolution, and self-consistent RTA background calculation through five test suites:
1. Function-space Weyl sequences in $L^2(S^2)$ ($\Re\lambda = \tau_R^{-1} + (2\tau)^{-1}$), $L^1(S^2)$ ($\Re\lambda = \tau_R^{-1} + \tau^{-1}$), and $\mathcal{H}_{5/4}^{(-)}$ ($\Re\lambda = \tau_R^{-1} + \frac{7}{4}\tau^{-1}$), Appendix A.7 skew-symmetry and isotropic $H^{-5/4}$ high-$m$ check, $k=0$ thresholds ($w_*^{(0)} = 0.59857962$), exact sound/shear decoupling ($2.14\times 10^{-16}$), secular cross-checks vs. $l_{\max} = 26$ matrices, odd $k=0$ identities ($1.07\times 10^{-15}$), quadrature refinement, and closed-form kernels $F_{\rm sh}, F_z, G_z$.
2. Exact computation of all five phase boundaries $k_{\rm EP}(w)$, $k_{c,\mathrm{gap}}^{(z)}(w)$, $k_{c,\mathrm{cut}}^{(z)}(w)$, $k_c^{\rm shear}(w)$, and $k_c^{\rm sound}(w)$ across $w \in [0.001, 500]$, verifying every closed-form constant and two-sided asymptotic law.
3. Verification of $\|\psi_{l\le 1}\|^2/\|\Psi\|^2 = 1 - \Re(\epsilon\tau_R)$ to $< 10^{-11}$ across $k \in [0.01, 4.53]$ and exact small-$k$ coefficients $2/15, 1/10, 6/175, 3/140$.
4. Exact continuum Volterra integration ($k=0$ conservation to $4.2\times 10^{-14}$, conformal pre-flow to $2.24\times 10^{-6}$, $E_\infty/E_0 = 0.95922469$), exact $k=0$ attractor ratios, and quantitative confirmation of both Class 1 and Class 2 $\tau_D(k, m)$ theorems.
5. Direct time-dependent continuum Volterra verification of non-adiabaticity at $w \lesssim 1$ (constant $\tau_R$ actual vs. instantaneous rate table across $w \in [0.05, 10]$; power-law $\tau_R \propto \tau^{1/3}$ benchmark at $K = 1.82369103$, $w = 1.41977538$ confirming $0.697078$ vs. $1.129663$ $e$-folds; independent $l_{\max} = 36$ moment-ODE cross-check of the shear kernel $K_{yy}$ to $4.24\times 10^{-7}$), zero-truncation Volterra solution of the exact self-consistent conformal RTA Bjorken attractor ($b_1 = -0.53335$, $E_\infty = 1.31662$, $A_{\rm fs} = 0.93354$, $C_\infty = 0.87413$, $T/T_{\rm id}$ table, and shear Volterra damping on the RTA background), and late-time instantaneous boundaries at $w_{\rm hyd} = 4\pi/5$.

Exact stdout of `env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error verify.py` (exit code 0):

```text
==============================================================================
PC-000195 VERIFICATION SUITE (boost-invariant RTA with transverse gradients)
==============================================================================

[1] Function-space spectra, Weyl sequences, & continuum secular reduction
    1a. Weyl sequence residual ||(H(tau) - lam) F_n|| / ||F_n|| (w=1, k=2, gamma=1.5):
        L= 5.0: L^2(1+1/2w) <= 3.8060e-01 (P_H=1.06e-02) | L^1(1+1/w) <= 5.8486e-01 (P_H=1.58e-01) | H_{5/4}^{(-)} (1+7/4w) <= 4.3173e-01 (P_z=6.17e-02)
        L=10.0: L^2(1+1/2w) <= 1.8521e-01 (P_H=2.02e-04) | L^1(1+1/w) <= 2.9220e-01 (P_H=7.87e-02) | H_{5/4}^{(-)} (1+7/4w) <= 1.9177e-01 (P_z=6.76e-03)
        L=20.0: L^2(1+1/2w) <= 9.2503e-02 (P_H=2.16e-07) | L^1(1+1/w) <= 1.4544e-01 (P_H=3.87e-02) | H_{5/4}^{(-)} (1+7/4w) <= 9.2631e-02 (P_z=1.28e-04)
        L=40.0: L^2(1+1/2w) <= 4.6252e-02 (P_H=1.31e-12) | L^1(1+1/w) <= 7.1414e-02 (P_H=1.80e-02) | H_{5/4}^{(-)} (1+7/4w) <= 4.6252e-02 (P_z=1.36e-07)
        L=80.0: L^2(1+1/2w) <= 2.3126e-02 (P_H=3.45e-22) | L^1(1+1/w) <= 3.3436e-02 (P_H=6.75e-03) | H_{5/4}^{(-)} (1+7/4w) <= 2.3126e-02 (P_z=8.28e-13)
    1b. App. A.7 H_P^(m=2, N=120): skew-sym err = 2.84e-14, even Re(lam_0, lam_1) = (1.000639, 1.619637), odd min Re(lam) = 1.601904
        High-m isotropic H^(-5/4) check (m=10^6, n=3): |A_{m+6}^m - 1/2| = 1.62e-05, |t_{m+6}^m - sqrt(14)| = 1.40e-05
        k=0 L^2 exit thresholds: w_*^(0) = 0.59857962 (m=0), w = 0.5 (m=+-1), w = 1.5 (z-shear; w=1 in L^1, w=0.25 in H_{5/4}^{(-)})
    1c. Exact continuum secular reduction vs 2609.20705 matrix (l_max = 26):
        Sound/shear exact decoupling max cross entry: 2.14e-16
        w=2.0, k=1.0 sound  matrix lam = 0.64462406 + 0.68908448j | |det(I-Ms)| = 3.23e-06
        w=5.0, k=2.0 sound  matrix lam = 0.52593369 + 1.42431715j | |det(I-Ms)| = 1.30e-06
        w=2.0, k=1.0 shear  matrix lam = 0.72031917              | |1-M_yy|    = 3.60e-06
        w=2.0, k=0.8 z-sh   matrix lam = 1.19828166              | |1-M_zz|    = 1.56e-04
        k=0, w=0.005: lam_{m=0} - 1/w = 0.21409829 (exact 1 - pi/4 = 0.21460184)
        k=0 odd identities M_zz(2/w; w, 0) = 1 and M_zz(1+7/(4w); w, 0) = 4w verified (max rel err = 1.07e-15).
        Global l<=lmax boundary mode (w=1, k=0, L^2 edge = 1.5, smooth cut = 2.0): lmax=26 -> 1.54545455, lmax=50 -> 1.52427184
        Early-time dispersion (w=0.002): shear(k=1) lam-1/w = 0.249952 (exact 0.25), z-shear(k=0.6) lam-2/w = 0.199801 (exact 0.20)
        Quadrature refinement: even sound max diff = 3.45e-07, odd M_zz(2.75,1,1.3253) diff = 3.77e-15
        Boundary kernels: max err F_sh = 1.97e-13, F_z = 6.66e-16, G_z(1e-4; 7/4) asymp err = 3.29e-08

[2] Complete exact phase diagram in (w = tau/tau_R, k*tau_R)
    Exact closed-form & threshold constants:
      k_c^sound(inf)*tau_R            = 4.531391201677  (omega_c/k_c = 0.802544865833)
      k_c^shear(inf)*tau_R = 3pi/4    = 2.356194490192
      k_c^shear(0+)*tau_R             = 2.000000000000  (small-w slope = 0.154402094747, -15.12% vs static)
      k_{c,gap}^(z)(w) threshold       : w_c^(z) = 1/4, I_2(7/4) = 116.474901332381, D_z(1/4) = 0.454980083330
        C_z^gap = 2/sqrt(D_z(1/4))    = 2.965062162042  (k_{c,gap}^(z) ~ C_z^gap * sqrt(w - 1/4) as w -> 1/4+)
        Large-w slope: -5/pi          = -1.5915494309  (vs D_z(2) cont=0.30880398, mat=0.30880416)
      k_{c,cut}^(z)(0+)*tau_R          = 1.000000000000  (small-w slope = 0.399103802278, -57.56% vs static)
        Large-w slopes: shear -4/(3pi)= -0.4244131816, z-cut -4/pi = -1.2732395447
      c_0'(1) + 3 c_1'(1)             = 0.240573002951  (Catalan G = 0.915965594177)
      C_sound = lim k_c^snd*sqrt(w)   = 5.448464089754  ((1-omega_c/k_c)/w -> 0.1306762)
      k_EP(0+)*tau_R                  = 0.147456121630  (z_EP = 6.035813974757, lam_EP - 1/w = 0.109982280400)

    Phase boundary table (tau_R = 1):
       w        k_EP(w)     k_{c,gap}^(z)  k_{c,cut}^(z)   k_c^shear(w)   k_c^sound(w)   omega_c/k_c   k_c^snd*sqrt(w)
     10.00    0.02503404     2.20373999     2.23440035     2.31699811     4.66910931    0.82056919    14.76502005
      5.00    0.04384509     2.06367302     2.12261742     2.28349260     4.81684377    0.83710112    10.77079011
      2.00    0.07823815     1.70914173     1.83718627     2.20843680     5.36980327    0.87889523     7.59404861
      1.00    0.10390925     1.32529792     1.50666359     2.13638468     6.50174783    0.91998215     6.50174783
      0.50    0.12281849     0.98746008     1.23864829     2.07576236     8.48902817    0.95201982     6.00264939
      0.30    0.13193104     0.58838038     1.13433544     2.04642175    10.58569587    0.96825886     5.79802441
      0.26    0.13387075     0.28879338     1.11475544     2.04031847    11.28718836    0.97186219     5.75535937
      0.25    0.13436191      --- (0)       1.10993729     2.03878409    11.48912272    0.97278564     5.74456136
      0.20    0.13685527      --- (0)       1.08632122     2.03107095    12.72245826    0.97755220     5.68965630
      0.10    0.14203057      --- (0)       1.04152442     2.01552420    17.62691742    0.98797289     5.57412072
      0.05    0.14471232      --- (0)       1.02035632     2.00774556    24.65364314    0.99374430     5.51272220
      0.02    0.14635121      --- (0)       1.00804599     2.00309253    38.71083933    0.99743291     5.47453940
      0.01    0.14690244      --- (0)       1.00400699     2.00154518    54.61573356    0.99870502     5.46157336
    Asymptotic checks:
      w=0.001    : (k_c^sh-2)/w = 0.15441398, (k_{c,cut}^(z)-1)/w = 0.39926311
      w=1/4+1e-5 : k_{c,gap}^(z)/sqrt(w-1/4) = 2.96498193 (exact 2.96506216)
      w=500.0    : (3pi/4-k_c^sh)*w = 0.42371828, (3pi/4-k_{c,cut}^(z))*w = 1.27207057, (3pi/4-k_{c,gap}^(z))*w = 1.59014653

[3] Exact late-time (w -> inf) moment & sector populations and spectral-gap identity
      k      Re(eps)    ||l<=1||^2   1-Re(eps)    ||l<=2||^2   r_{|m|<=1}   r_{|m|<=2}
     0.10    0.001329    0.998671    0.998671    0.999997    0.999004    0.999998
     0.50    0.031077    0.968923    0.968923    0.998236    0.976890    0.998904
     1.00    0.108004    0.891996    0.891996    0.980856    0.920645    0.988174
     2.00    0.327086    0.672914    0.672914    0.855879    0.759064    0.909018
     3.00    0.584478    0.415522    0.415522    0.602153    0.549837    0.729780
     4.00    0.855321    0.144679    0.144679    0.234520    0.267230    0.391898
     4.50    0.991479    0.008521    0.008521    0.014523    0.030987    0.048864
     4.53    0.999622    0.000378    0.000378    0.000645    0.002194    0.003534
    Small-k coefficients: l<=1 -> 0.133329 (2/15=0.133333), |m|<=1 -> 0.099996 (1/10=0.100000), l<=2 -> 0.034273 (6/175=0.034286), |m|<=2 -> 0.021421 (3/140=0.021429)

[4] Exact continuum Volterra solution & analytical tau_D(k, m) theorem
    k=0 conservation at tau=35: Jy=0.999999999999958, Jx=0.999999999999958, E_inf/E_0=0.95922469
    Exact conformal pre-flow identity at tau=35, k=1e-4: rel_err = 2.24e-06
    Exact k=0 attractor ratios: L42/L22=-0.86602540 (-sqrt(3)/2), L62/L22=0.84317110, L73/L33=0.79549513, L84/L44=0.76444424

    Class 1 (nonzero initial transverse momentum, Jy0 = 1; slope = m - 1):
      m     k      tau_D(Volterra)  tau_D(lead)  tau_D(sublead)   err(lead)   err(sublead)
      2   0.0001        9.70646       9.59838        9.67387     +0.10807    +0.03259
      2   0.0010        7.51239       7.29580        7.44930     +0.21659    +0.06309
      2   0.0100        5.46597       4.99321        5.36874     +0.47275    +0.09723
      3   0.0001       19.56525      19.55666       19.55746     +0.00859    +0.00779
      3   0.0010       14.99731      14.95149       14.97488     +0.04582    +0.02243
      3   0.0100       10.52622      10.34632       10.44529     +0.17989    +0.08092
      4   0.0001       29.47831      29.49497       29.47453     -0.01666    +0.00378
      4   0.0010       22.59587      22.58722       22.57520     +0.00866    +0.02068
      4   0.0100       15.82262      15.67946       15.70435     +0.14316    +0.11827

    Class 2 (zero initial transverse flow, E0 = 1, Jx0 = Jy0 = 0; slope = m with -(2/3)ln(tau_D)):
      m     k      tau_D(Volterra)  tau_D(asymp)  tau_D(sublead)   err(asymp)  err(sublead)
      2   0.0001       17.79801      17.63042       17.69612     +0.16759    +0.10189
      2   0.0010       13.44769      13.21731       13.31874     +0.23038    +0.12895
      2   0.0100        9.24667       8.87748        9.06761     +0.36918    +0.17905
      3   0.0001       27.35189      27.29725       27.34714     +0.05463    +0.00475
      3   0.0010       20.66474      20.57788       20.65463     +0.08686    +0.01011
      3   0.0100       14.09829      13.93023       14.07402     +0.16807    +0.02428

[5] Non-adiabaticity at w <= 1, time-dependent shear Volterra, & conformal RTA background
    5a. Constant tau_R = 1, k*tau_R = 1 (squeezed initial state): actual vs instantaneous rate:
         w       actual -dln(Jy)/dtau   free-stream k^2*tau/4   inst (lam_sh-1/w)   ratio actual/inst   Delta*tau
        0.05           0.012173              0.012500            0.248802            0.0489         0.0376
        0.10           0.023718              0.025000            0.247621            0.0958         0.0752
        0.25           0.054943              0.062500            0.244213            0.2250         0.1889
        0.50           0.097357              0.125000            0.239061            0.4072         0.3805
        1.00           0.155452              0.250000            0.230797            0.6735         0.7692
        2.00           0.207494              0.500000            0.220324            0.9418         1.5594
        4.00           0.216353              1.000000            0.210569            1.0275         3.1577
       10.00           0.202994              2.500000            0.202064            1.0046         7.9794

    5b. Benchmark breakdown of frozen-time eigenvalue integral (tau_R ~ tau^(1/3), K=1.82369103, w=1.41977538, tau/tau_*=1.69172380):
        Exact continuum Volterra (squeezed IC): Jy = 0.49803835 -> -ln(Jy) = 0.697078 e-folds (N=400 vs 800 diff = 1.51e-06)
        Frozen-time eigenvalue integral       : int_0^tau (lam_sh - 1/tau') dtau' = 1.129663 e-folds (+62.06% overestimate!)
        Kernel cross-check vs lmax=36 ODE (smooth l=1,m=1 IC, tau0=0.1): Jy_Vol = 0.53009249, Jy_ODE = 0.53009291 (diff = 4.24e-07)

    5c. Exact self-consistent conformal RTA Bjorken attractor (zero moment truncation):
        E_inf = 1.31661729, late-time b_1 = -0.5333465 (exact -8/15 = -0.5333333)
        Early-time T/T_id ~ A_fs * w^(1/9) with A_fs = E_inf^(-1/4) = 0.93354469, C_inf = 0.87412828 (wtilde^(4/9)/E at wtilde=0.1: 0.912265)
          w          tau/tau_*    w_id=(tau/tau_*)^(2/3)   T/T_id=tau_R^id/tau_R   u=int dtau/tau_R
        0.001000     0.000111          0.002308                0.433294            0.001333
        0.010000     0.002390          0.017876                0.559401            0.013337
        0.100000     0.051794          0.138948                0.719696            0.133656
        0.500000     0.453833          0.590560                0.846654            0.674281
        1.000000     1.175851          1.114042                0.897632            1.361688
        1.419775     1.916435          1.542870                0.920217            1.946903
        2.513274     4.301923          2.645098                0.950163            3.496663
       10.000000    32.262108         10.134333                0.986745           14.460353
        Linear shear Volterra on self-consistent RTA background (K=1.82369103):
          up to same w = 1.419775 (tau/tau_* = 1.916435, u = 1.946903): Jy = 0.39091029 -> -ln(Jy) = 0.939277 e-folds
          up to same tau/tau_* = 1.691724 (w = 1.298730, u = 1.777487): Jy = 0.46961093 -> -ln(Jy) = 0.755851 e-folds

    5d. Instantaneous spectral boundaries of H(tau) at KoMPoST w_hyd = 4pi/5 = 2.513274 (T/T_id = 0.950163):
        k_c^shear*tau_R = 2.23038180 (-5.34%), k_c^sound*tau_R = 5.16042812 (+13.88%),
        k_{c,gap}^(z)*tau_R = 1.81922030 (-22.79%), k_{c,cut}^(z)*tau_R = 1.92662734 (-18.23%)

==============================================================================
ALL VERIFICATIONS PASSED SUCCESSFULLY in 25.47 s.
==============================================================================
```

## Sources

Directly downloaded and inspected:
1. U. Sharell, J. Brewer, W. Ke, *Adiabatic hydrodynamization with transverse spatial gradients in boost-invariant plasmas*, `arXiv:2609.20705`, <https://arxiv.org/abs/2609.20705>.
2. P. Romatschke, *Retarded correlators in kinetic theory: branch cuts, poles and hydrodynamic onset transitions*, EPJC **76**, 352 (2016), DOI `10.1140/epjc/s10052-016-4169-7`, `arXiv:1512.02641`.
3. W. Florkowski, R. Ryblewski, M. Strickland, *Anisotropic Hydrodynamics for Rapidly Expanding Systems*, Nucl. Phys. A **916**, 249 (2013), DOI `10.1016/j.nuclphysa.2013.08.004`, `arXiv:1304.0665`.
4. W. Florkowski, R. Ryblewski, M. Strickland, *Testing viscous and anisotropic hydrodynamics in an exactly solvable case*, PRC **88**, 024903 (2013), DOI `10.1103/PhysRevC.88.024903`, `arXiv:1305.7234`.
5. P. Romatschke, *Fluid Dynamics far from Local Equilibrium*, PRL **120**, 012301 (2018), DOI `10.1103/PhysRevLett.120.012301`, `arXiv:1704.08699`.
6. S. Kamata, M. Martinez, P. Plaschke, S. Ochsenfeld, S. Schlichting, *Hydrodynamization and non-equilibrium Green's functions in kinetic theory*, PRD **102**, 056003 (2020), DOI `10.1103/PhysRevD.102.056003`, `arXiv:2004.06751`.
7. J.-P. Blaizot, L. Yan, *On attractor and fixed points in Bjorken flows*, PRC **104**, 055201 (2021), DOI `10.1103/PhysRevC.104.055201`, `arXiv:2106.10508`.
8. A. Kurkela, A. Mazeliauskas, J.-F. Paquet, S. Schlichting, D. Teaney, *Matching the Nonequilibrium Initial Stage of Heavy Ion Collisions to Hydrodynamics with QCD Kinetic Theory*, PRL **122**, 122302 (2019), DOI `10.1103/PhysRevLett.122.122302`, `arXiv:1805.01604`.
9. G. Giacalone, A. Mazeliauskas, S. Schlichting, *Hydrodynamic attractors, initial state energy and particle production in relativistic nuclear collisions*, PRL **123**, 262301 (2019), DOI `10.1103/PhysRevLett.123.262301`, `arXiv:1908.02866`.
10. A. Kurkela, Y. Zhu, *Isotropization and hydrodynamization in weakly coupled heavy-ion collisions*, PRL **115**, 182301 (2015), DOI `10.1103/PhysRevLett.115.182301`, `arXiv:1506.06647`.
11. J. Brewer, W. Ke, L. Yan, Y. Yin, *Far-from-equilibrium slow modes and momentum anisotropy in expanding plasma*, PRD **109**, L091504 (2024), DOI `10.1103/PhysRevD.109.L091504`, `arXiv:2212.00820`.
12. S. Schlichting, I. Soudi, *Hydrodynamics for weakly coupled non-abelian gauge theories -- Spectrum of the collision operator, dispersion relation & non-hydrodynamic modes*, `arXiv:2612.15192` (abstract).

## Comparison with known results

- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` for `[PC-195]` (2026-12-30) returned only issue `#11525` (prior versions of this submission, whose Round 1 and Round 2 reviews are resolved here).
- **Prior published benchmarks:** (1) **Romatschke (`1512.02641`)**: static ($\tau\to\infty$) RTA thresholds $k_c^{\rm sound}(\infty)\tau_R=4.53139120$ and $k_c^{\rm shear}(\infty)\tau_R=3\pi/4$. (2) **Florkowski–Ryblewski–Strickland (`1304.0665`, `1305.7234`)**, **Romatschke (`1704.08699`)**, and **Kamata et al. (`2004.06751`)**: self-consistent conformal RTA Bjorken attractor ($T\propto\tau^{-1/4}$ at $w\ll 1$ to $T\propto\tau^{-1/3}$ at $w\gg 1$) and linearized perturbations. (3) **Sharell, Brewer, & Ke (`2609.20705`)**: finite-$k$ boost-invariant RTA via $l_{\max}=50$ matrices at constant $\tau_R$, $k=0$ fixed-$m$ weighted spectrum (App. A.7), empirical late-time population fits (Sec. 4.2), and numerical $\tau_D(k,m)$ (analytical proof left open, Sec. 4.4). (4) **Kurkela et al. (`1805.01604`)**: $w_{\rm hyd}=4\pi/5$ in RTA; **Schlichting & Soudi (`2612.15192`)**: static pure-glue QCD spectrum.
- **Strictly new here:**
  1. Exact finite-$\tau$ continuum spectra across $L^2(S^2)$, $L^1(S^2)$, and odd weighted $\mathcal{H}_{5/4}^{(-)}$ (matching `2609.20705` App. A.7 at $k=0$), plus smooth-data analytic continuation of $G_{ab}(\lambda)$ to $\Sigma_{\rm cut}^{(\pm)}$.
  2. Complete $(w,k\tau_R)$ phase diagram: opposite shifts on shear ($k_c^{\rm shear}\to 2$; weighted $k_{c,\mathrm{gap}}^{(z)}\sim 2.96506\sqrt{w-1/4}$ vs. smooth-data $k_{c,\mathrm{cut}}^{(z)}\to 1$) and sound ($k_c^{\rm sound}\sim C w^{-1/2}$, $C=5.44846409$; infrared EP $k_{\rm EP}$).
  3. Exact identity $\|\psi_{l\le 1}\|^2/\|\Psi\|^2\equiv 1-\Re(\epsilon\tau_R)$ and integer small-$k$ laws replacing empirical fits.
  4. Analytical proof of $\tau_D(k,m)$ with exact prefactors, subleading terms, and two universality classes (slopes $m-1$ vs. $m$ with $-\frac{2}{3}\ln\tau_D$).
  5. Exact bound $\Delta(w,k)\tau\le w$ and time-dependent Volterra shear analysis proving breakdown of frozen-time eigenvalue integrals at $w\lesssim 1$, benchmarked against the self-consistent conformal RTA attractor ($C_\infty=0.87413$).
