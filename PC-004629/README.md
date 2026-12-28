# PC-4629: Determination of the proton non-conserved gravitational form factor c_bar_i(t) for quark and gluon densities

## Result

We establish an **exact all-$t$ $\overline{\text{MS}}$ operator identity** expressing the proton non-conserved gravitational form factor (GFF) $\bar{C}_q(t,\mu) = -\bar{C}_g(t,\mu)$ at arbitrary momentum transfer $t = (p'-p)^2 = -Q^2 \le 0$ in terms of the renormalized twist-2 GFFs $(A_i, J_i, D_i)$, the RG-invariant scalar form factor $G_\sigma(t)$, and the 4-loop trace-anomaly partition functions $c_\Theta(\alpha_s), c_\sigma(\alpha_s)$:
$$
\bar{C}_q(t,\mu) = -\bar{C}_g(t,\mu) = \frac{1}{4}\Big[\,c_\Theta(\alpha_s(\mu))\,G_\Theta(t) + c_\sigma(\alpha_s(\mu))\,G_\sigma(t) - \mathcal{T}_q(t,\mu)\,\Big],
$$
where
$$
\mathcal{T}_i(t,\mu) \equiv A_i(t,\mu) - \frac{t}{4M^2}\big[A_i(t,\mu) - 2J_i(t,\mu) + 3D_i(t,\mu)\big] = A_i(t,\mu) + \frac{t}{4M^2}\big[B_i(t,\mu) - 3D_i(t,\mu)\big],
$$
$G_\Theta(t) = \mathcal{T}_q(t,\mu) + \mathcal{T}_g(t,\mu)$ is the RG-invariant total trace GFF ($G_\Theta(0)=1$), and $G_\sigma(t) = [\sigma_{\pi N}(t)+\sigma_s(t)]/M$ in three-flavor ($N_f=3$) QCD (mostly-minus metric $g_{\mu\nu}=\mathrm{diag}(+1,-1,-1,-1)$, $\langle N(p')|T_i^{\mu\nu}|N(p)\rangle \supset +M\bar{C}_i(t)g^{\mu\nu}\bar{u}(p')u(p)$). We prove that no gauge-invariant, color-singlet, flavor-singlet, $P=+1, C=+1$ total-derivative operator of dimension $\le 4$ exists in QCD, and all BRST-exact and equation-of-motion (EOM) operators vanish on-shell at all $t$; hence both the trace partition and the $2\times 2$ $N=2$ singlet DGLAP RG equation hold **pointwise for all $t$**. This yields the exact all-$t$ asymptotic theorem ($\mu\to\infty$, $N_c=3$):
$$
\lim_{\mu\to\infty}\bar{C}_q(t,\mu) = -\frac{131\,n_f}{4(33-2n_f)(16+3n_f)}\,G_\Theta(t) + \frac{33}{4(33-2n_f)}\,G_\sigma(t) \;\xrightarrow{\,n_f=3\,}\; -\frac{131}{900}\,G_\Theta(t) + \frac{11}{36}\,G_\sigma(t),
$$
and a closed-form **4-loop (N$^3$LO) RG evolution formula** valid at arbitrary $t$.

### Summary of Quantitative Results ($N_f=3$, $\overline{\text{MS}}$, $\mu = 2\text{ GeV}$, $\alpha_s^{(3)}(2\text{ GeV}) = 0.29449(609)$)

1. **Forward limit $\bar{C}_q(0, 2\text{ GeV}) = -\bar{C}_g(0, 2\text{ GeV})$ at 4-loop (N$^3$LO) accuracy**:
   - **Continuum, physical-pion-mass lattice-input QCD** (ETMC 2026 continuum $A_q^{(3)} = 0.596(47)$ matched $N_f=4\to 3$ + FLAG 2024 $N_f=2+1$ $\bar{\sigma}_{\pi N}=42.2(2.4)\text{ MeV}$, $\sigma_s=44.9(6.4)\text{ MeV}$, combined via the 4-loop $\overline{\text{MS}}$ trace-partition identity):
     $$\bar{C}_q^{\text{latt}}(0, 2\text{ GeV}) = -0.1746 \pm 0.0120 \quad (\pm 0.0101\text{ if }A_q\text{ combinations are uncorrelated}).$$
   - **Continuum lattice $A_q$ (ETMC 2026) + Roy–Steiner isoQCD $\bar{\sigma}_{\pi N}=55.9(3.5)\text{ MeV}$ + FLAG 2024 $\sigma_s$**:
     $$\bar{C}_q(0, 2\text{ GeV}) = -0.1698 \pm 0.0120.$$
   - **Global PDF (4-loop evolved CT18 $A_q^{(3)} = 0.5729(110)$) with full $\sigma_{\pi N}$ systematic**:
     - With Roy–Steiner isoQCD $\bar{\sigma}_{\pi N}=55.9(3.5)\text{ MeV}$ + FLAG 2024 $\sigma_s$: $\bar{C}_q(0, 2\text{ GeV}) = -0.1640 \pm 0.0038$.
     - With FLAG 2024 $N_f=2+1$ $\bar{\sigma}_{\pi N}=42.2(2.4)\text{ MeV}$ + $\sigma_s$: $\bar{C}_q(0, 2\text{ GeV}) = -0.1689 \pm 0.0037$.
     - **Combined envelope incorporating the $3.2\sigma$ $\sigma_{\pi N}$ tension** ($\Delta\bar{C}_q = 0.00484$):
       $$\bar{C}_q(0, 2\text{ GeV})\Big|_{n_f=3,\overline{\text{MS}}} = -0.1665 \pm 0.0038_{\text{input+pert}} \pm 0.0024_{\sigma_{\pi N}\text{ tension}} = -0.1665(45),$$
       consistent within $0.7\sigma$ with the continuum lattice-input value $-0.1746(120)$ and cross-checked directly in $N_f=4$ ($-0.1684(155)$).
   - **N$^3$LO perturbative audit**: Reproducing Tanaka's NNLO values ($-0.201, -0.180, -0.163$ at $\mu=0.7, 1.0, 2.0\text{ GeV}$), the 4-loop shift is $+0.00473$ ($+0.01234$ trace, $-0.00762$ DGLAP) at $\mu=0.7\text{ GeV}$, $+0.00188$ at $\mu=1.0\text{ GeV}$ ($63\%$ of Tanaka's $\pm 0.003$), and $+0.00091$ at $\mu=2.0\text{ GeV}$ (Padé $[2/1], [1/2]$ residuals $\le 0.00049$). Perturbative error control degrades below $1\text{ GeV}$, while at $2\text{ GeV}$ the N$^3$LO truncation uncertainty ($\pm 0.00061$) is cleanly controlled.

2. **Forward slope $\bar{C}'_q(0)$ and rms radius $\sqrt{\langle r_{\bar{C}}^2\rangle}$**:
   - **Pure physical-$m_\pi$ dispersive asymptotic limit ($\mu\to\infty$, zero single-ensemble lattice $t<0$ input)** using dispersive $G'_\Theta(0)=4.027(249)\text{ GeV}^{-2}$ (`2411.13398`) and $G'_\sigma(0)=0.607(213)\text{ GeV}^{-2}$ (`1605.08043`):
     $$\bar{C}_q(0,\infty) = -0.1128(24), \qquad \bar{C}'_q(0,\infty) = -0.401(75)\text{ GeV}^{-2}, \qquad \sqrt{\langle r_{\bar{C}}^2(\infty)\rangle} = 0.911(85)\text{ fm}.$$
   - **At $\mu = 2\text{ GeV}$**:
     - Hybrid (physical-$m_\pi$ dispersive $G'_\Theta(0)$ + continuum ETMC $B_q^{u+d+s}(0)$ + CT18/Hackett $A'_q(0), D_q(0)$ + dispersive $G'_\sigma(0)$): $\bar{C}'_q(0) = -0.432(127)\text{ GeV}^{-2}$, $\sqrt{\langle r_{\bar{C}}^2\rangle} = 0.784(116)\text{ fm}$.
     - Unrescaled Hackett dipole ($a=0.091\text{ fm}, m_\pi=169\text{ MeV}$): $\bar{C}'_q(0) = -0.440(152)\text{ GeV}^{-2}$, $\sqrt{\langle r_{\bar{C}}^2\rangle} = 0.831(145)\text{ fm}$ ($z$-expansion central: $-0.572\text{ GeV}^{-2}$, $0.905\text{ fm}$).
     - Poincaré-sum-rule anchored dipoles: CT18-anchored $\bar{C}'_q(0) = -0.451(152)\text{ GeV}^{-2}$ ($r = 0.801(135)\text{ fm}$); ETMC-anchored $\bar{C}'_q(0) = -0.456(152)\text{ GeV}^{-2}$ ($r = 0.781(132)\text{ fm}$).

3. **Low-$Q^2$ spacelike profile $\bar{C}_q(t, 2\text{ GeV}) = -\bar{C}_g(t, 2\text{ GeV})$ ($0 \le Q^2 = -t \le 2.0\text{ GeV}^2$)**:
   - Combining the all-$t$ identity with single-ensemble lattice GFFs from Hackett et al. (`2310.08484`, dipole and $z$-expansion, unrescaled and Poincaré-anchored to CT18/ETMC) and dispersive $G_\sigma(t)$, $\bar{C}_q(t, 2\text{ GeV})$ is **negative across $0 \le Q^2 \le 1.5\text{ GeV}^2$** ($>3\sigma$ below zero up to $Q^2 \approx 0.32$–$0.38\text{ GeV}^2$ under the conservative uncorrelated error bound $\rho=0$, and $>4\sigma$ up to $Q^2 \approx 0.48\text{ GeV}^2$ under physical dipole correlations $\operatorname{Corr}(|\alpha|,\Lambda)=-0.8$, becoming statistically consistent with zero for $Q^2 \gtrsim 1\text{ GeV}^2$). Scalar-FF shape uncertainty (monopole vs. tripole) is subdominant ($|\Delta\bar{C}_q| \le 0.0044$).
   - **pQCD-consistent dipole representation** ($\bar{C}_q(t) \sim 1/Q^4$ matching `2203.13493`) over $0 \le Q^2 \le 1.0\text{ GeV}^2$:
     - CT18(4L)-anchored: $\bar{C}_q(t, 2\text{ GeV}) \approx \frac{-0.1647}{(1 - t/(0.868\text{ GeV})^2)^2}$ ($\max|\text{res}|=0.0028$, $r_{\text{rms}}=0.787\text{ fm}$).
     - Unrescaled Hackett: $\bar{C}_q(t, 2\text{ GeV}) \approx \frac{-0.1513}{(1 - t/(0.810\text{ GeV})^2)^2}$ ($\max|\text{res}|=0.0041$, $r_{\text{rms}}=0.844\text{ fm}$).
     - ETMC-anchored: $\bar{C}_q(t, 2\text{ GeV}) \approx \frac{-0.1753}{(1 - t/(0.884\text{ GeV})^2)^2}$ ($\max|\text{res}|=0.0026$, $r_{\text{rms}}=0.773\text{ fm}$).

4. **Breit-frame partial densities, mass radii, pressures, and confining color force** (resolving Footnote 3 of `2310.08484`):
   - Restoring $\bar{C}_q(t) = -\bar{C}_g(t)$ shifts rest-frame energy from quark-dominated to gluon-dominated ($U_q/M$: $0.573\to 0.409$, $U_g/M$: $0.427\to 0.591$ CT18-anchored; $0.596\to 0.421$ ETMC-anchored; $0.510\to 0.361$ unrescaled) and **shrinks the quark mass radius by $\sim 0.10\text{ fm}$ ($\sim 17\%$)** ($r_q^{\text{mass}}$: $0.601(50)\to 0.499(50)\text{ fm}$ CT18-anchored; $0.618(54)\to 0.505(56)\text{ fm}$ unrescaled), while leaving $r_g^{\text{mass}} \approx 0.83(8)\text{ fm}$ nearly unchanged and $r_{\text{tot}}^{\text{mass}} = 0.710(46)\text{ fm}$ strictly invariant.
   - Restoring $\bar{C}_q(t) < 0$ adds net **repulsive** quark isotropic pressure $W_q = \int d^3r\,p_q(r) = -M\bar{C}_q(0) = +0.1539\text{ GeV}$ (CT18; $+0.1639\text{ GeV}$ ETMC) balanced by net **confining** gluon pressure $W_g = -W_q$. Consequently, $p_q^{\text{full}}(r) > 0$ becomes repulsive throughout the physical proton bulk $r < 1.82\text{ fm}$ (crossing zero only in the negligible far exponential tail $r > 1.82\text{ fm}$ where $|p_q| < 10^{-5}\text{ GeV/fm}^3$), $p_g^{\text{full}}(r)$ turns negative (confining) already beyond $r = 0.153\text{ fm}$, and the gluon radial pressure suffers a $-78\%$ integrated cancellation ($+0.198\to +0.044\text{ GeV}$), rendering a standalone partial gluon mechanical radius ill-conditioned.
   - Local static equilibrium yields a net **inward confining color force** exerted by gluons on quarks, $f_{g\to q}^r(r) = -M\frac{d\bar{\mathcal{C}}_q(r)}{dr} < 0$, with Clausius virial moment $\int d^3r\,\mathbf{r}\cdot\mathbf{f}_{g\to q} = 3M\bar{C}_q(0) = -0.4617\text{ GeV}$ (CT18; $-0.4916\text{ GeV}$ ETMC), peak radial force shell at $r_{\text{peak}} = 0.454\text{ fm}$, and total integrated inward radial force $F_r \approx -0.680\text{ GeV/fm} \approx -109\text{ kN}$ — opposite in sign to LO sum-rule (`2611.30124`, `2612.31128`) and light-front spectator (`2610.38505`) predictions.

## Claim

improvement of the published record

## Which open part

Physics Commons problem **PC-004629** (`PC-4629`) asks for the determination of $\bar{C}_q(t) = -\bar{C}_g(t)$ in three-flavor ($N_f=3$) $\overline{\text{MS}}$ QCD at $\mu=2\text{ GeV}$ at both $t=0$ and low spacelike $t < 0$, with controlled systematics in the Breit-frame density convention (e.g., from continuum, physical-mass lattice QCD).

- **What we resolve / improve**:
  1. **Exact all-$t$ $\overline{\text{MS}}$ operator bridge**: We prove at the operator level that the $\overline{\text{MS}}$ trace-anomaly partition and $N=2$ twist-2 singlet RG equations extend without any total-derivative, EOM, or BRST contamination to arbitrary momentum transfer $t$, providing an exact analytical framework linking $\bar{C}_q(t,\mu)$ directly to the already-computed twist-2 GFFs $(A_i, J_i, D_i)$ and $G_\sigma(t)$.
  2. **Forward limit $t=0$ at 4-loop (N$^3$LO) with continuum physical-mass lattice inputs**: We upgrade the published 3-loop (NNLO) PDF-based determination (`2212.09417`, `2511.18310`) to 4-loop (N$^3$LO) RG accuracy, provide the first continuum, physical-pion-mass lattice-input determination (`ETMC 2026` + `FLAG 2024` via the 4-loop $\overline{\text{MS}}$ trace identity), quantify the previously omitted $3.2\sigma$ $\sigma_{\pi N}$ systematic and charged-vs-neutral pion isoQCD shift, and quantitatively test Tanaka's N$^3$LO truncation estimate across $\mu = 0.7$–$10\text{ GeV}$.
  3. **First $\overline{\text{MS}}$ QCD determination at low spacelike $t<0$, slope $\bar{C}'_q(0)$, radius $\sqrt{\langle r_{\bar{C}}^2\rangle}$, and Breit-frame impact**: We obtain a lattice-free physical-$m_\pi$ dispersive benchmark in the asymptotic limit ($\mu\to\infty$), evaluate $\bar{C}_q(t, 2\text{ GeV})$ across $0 \le -t \le 2\text{ GeV}^2$ by combining our all-$t$ identity with the lattice GFFs of `2310.08484` and dispersive $G_\sigma(t)$ (with physical correlation envelopes and Poincaré-anchored cross-checks), and quantitatively resolve Footnote 3 of `2310.08484` for the Breit-frame partial energy, pressure, mass radii, and confining force profiles.
- **What remains open (explicit provenance & limitations)**:
  - While our $t=0$ determination uses continuum, physical-mass lattice inputs (ETMC 2026 + FLAG 2024, combined with 4-loop $\overline{\text{MS}}$ perturbative trace-partition coefficients) and our asymptotic $\mu\to\infty$ slope/radius uses only physical-$m_\pi$ dispersive inputs, our **$t < 0$ numerical evaluation at $\mu = 2\text{ GeV}$ relies on the single-ensemble lattice GFFs of Hackett et al. (`2310.08484`)** at lattice spacing $a = 0.091\text{ fm}$, pion mass $m_\pi = 169\text{ MeV}$, and volume $m_\pi L \approx 3.8$ (with RI-MOM renormalization on a coarser $m_\pi=450\text{ MeV}$ ensemble), which carry unquantified discretization and chiral systematics (estimated in `2310.08484` at $\sim 10$–$20\%$ on forward normalizations and smaller on $t$-slopes). Furthermore, the full $(\alpha,\Lambda)$ fit covariance matrix of `2310.08484` is unpublished, so we bracket it with the physical correlation envelope $\operatorname{Corr}(|\alpha|,\Lambda)\in[-0.9, 0]$.
  - A **full continuum, infinite-volume, physical-pion-mass lattice determination at $t < 0$** therefore remains open until multi-spacing physical-$m_\pi$ lattice computations of off-forward $(A_i(t), J_i(t), D_i(t))$ — or direct gradient-flow lattice computations of the proton trace/divergence operators extending `2601.13070` from charmonium at $t=0$ to the proton at $t<0$ — are completed. Because our all-$t$ operator identity is exact in continuum QCD, any future continuum physical-$m_\pi$ lattice $(A_i(t), J_i(t), D_i(t))$ drops directly into it with zero additional off-forward perturbative matching or operator-mixing uncertainty beyond the forward 4-loop trace-partition coefficients $c_\Theta, c_\sigma$.

## Derivation

### 1. Exact All-$t$ Kinematic Contraction of $T_i^{\mu\nu}$

We use mostly-minus Minkowski metric $g_{\mu\nu} = \eta_{\mu\nu} = \mathrm{diag}(+1,-1,-1,-1)$, $P=(p+p')/2$, $\Delta=p'-p$, $t=\Delta^2=-Q^2\le 0$, $p^2=p'^2=M^2$, $\sigma^{\mu\nu}=\frac{i}{2}[\gamma^\mu,\gamma^\nu]$, and $\bar{u}(p)u(p)=2M$. On-shell kinematics give $P\cdot\Delta = 0$ and $P^2 = M^2 - t/4$. The two standard parameterizations of the symmetric partonic EMT $T_i^{\mu\nu}$ ($i=q,g$) are:
1. **Tanaka (`2212.09417` Eq. (20)) / Lorcé et al. (`1810.09837` Eq. (8), with $C_i=D_i/4$) basis $(A_i, B_i, D_i, \bar{C}_i)$**:
   $$\langle N(p')|T_i^{\mu\nu}|N(p)\rangle = \bar{u}(p')\left[A_i(t)\frac{\gamma^\mu P^\nu + \gamma^\nu P^\mu}{2} + B_i(t)\frac{P^\mu i\sigma^{\nu\rho}\Delta_\rho + P^\nu i\sigma^{\mu\rho}\Delta_\rho}{4M} + D_i(t)\frac{\Delta^\mu\Delta^\nu - g^{\mu\nu}t}{4M} + \bar{C}_i(t) M g^{\mu\nu}\right]u(p).$$
2. **Hackett et al. (`2310.08484` Eq. (1)) basis $(A_i, J_i, D_i, \bar{C}_i)$** with $J_i(t)=\frac{1}{2}[A_i(t)+B_i(t)]$ and $a^{\{\mu}b^{\nu\}}=\frac{1}{2}(a^\mu b^\nu+a^\nu b^\mu)$:
   $$\langle N(p')|T_i^{\mu\nu}|N(p)\rangle = \frac{1}{M}\bar{u}(p')\left[P^\mu P^\nu A_i(t) + i P^{\{\mu}\sigma^{\nu\}\rho}\Delta_\rho J_i(t) + \frac{1}{4}(\Delta^\mu\Delta^\nu - g^{\mu\nu}t)D_i(t) + M^2 g^{\mu\nu}\bar{C}_i(t)\right]u(p).$$

Applying the Dirac equation ($\bar{u}(p')\slashed{p}' = M\bar{u}(p')$, $\slashed{p}u(p)=Mu(p)$) and the Gordon identity $\bar{u}(p')\gamma^\mu u(p) = \bar{u}(p')\left[\frac{P^\mu}{M} + \frac{i\sigma^{\mu\rho}\Delta_\rho}{2M}\right]u(p)$, the two parameterizations are algebraically identical, and contracting $P_\mu$ with the spin tensor yields
$$
P_\mu\,\bar{u}(p')\,i\sigma^{\mu\rho}\Delta_\rho\,u(p) = \bar{u}(p')\big[2M\slashed{P} - 2P^2\big]u(p) = \left[2M^2 - 2\left(M^2 - \frac{t}{4}\right)\right]\bar{u}(p')u(p) = +\frac{t}{2}\,\bar{u}(p')u(p).
$$
Contracting $\langle N(p')|T_i^{\mu\nu}|N(p)\rangle$ with $g_{\mu\nu}$ (using $g_{\mu\nu}g^{\mu\nu}=4$, $g_{\mu\nu}(\Delta^\mu\Delta^\nu-g^{\mu\nu}t)=-3t$, $g_{\mu\nu}P^\mu P^\nu = M^2 - t/4$) gives in both bases:
$$
G_{\Theta,i}(t,\mu) \equiv \frac{\langle N(p')|g_{\mu\nu}[T_i^{\mu\nu}]_R^{\overline{\text{MS}}}(\mu)|N(p)\rangle}{M\,\bar{u}(p')u(p)} = \mathcal{T}_i(t,\mu) + 4\bar{C}_i(t,\mu),
$$
with
$$
\mathcal{T}_i(t,\mu) \equiv A_i(t,\mu) + \frac{t}{4M^2}\big[B_i(t,\mu) - 3D_i(t,\mu)\big] = A_i(t,\mu) - \frac{t}{4M^2}\big[A_i(t,\mu) - 2J_i(t,\mu) + 3D_i(t,\mu)\big].
$$
Summing over $i=q,g$ and using $\bar{C}_q(t,\mu)+\bar{C}_g(t,\mu)=0$ reproduces the total trace GFF $G_\Theta(t) = \mathcal{T}_q(t,\mu)+\mathcal{T}_g(t,\mu) = A(t) + \frac{t}{4M^2}[B(t)-3D(t)]$ (matching `2411.13398` Eq. (2), and its forward slope $6 G'_\Theta(0) = 6A'(0) - \frac{9D(0)}{2M^2}$ since $B(0)=0$). Both the parameterization equivalence and the trace contraction are verified numerically with explicit $4\times 4$ Dirac matrices across 40 arbitrary off-forward spin/momentum configurations in `verify.py` to $<1.5\times 10^{-14}$.

### 2. Proof of All-$t$ Operator Exactness (Absence of Total-Derivative, EOM, and BRST Mixing)

For a local composite operator of canonical mass dimension $d\le 4$, color singlet, flavor singlet, parity $P=+1$, and charge conjugation $C=+1$, power counting and the Joglekar–Lee theorems restrict radiative mixing under $\overline{\text{MS}}$ renormalization to **Class-I** (gauge-invariant) and **Class-II** (BRST-exact and EOM) local operators of the same quantum numbers and dimension $\le 4$.

1. **Trace operator $g_{\mu\nu}T_q^{\mu\nu}$ (Lorentz scalar, $d\le 4$, $P=+1$, $C=+1$)**:
   - *Non-derivative Class-I operators*: Only $F_{\mu\nu}^a F^{a\mu\nu}$ ($d=4$), $m\bar{\psi}\psi$ ($d=4$), and the identity $\mathbf{1}$ ($d=0$, entering via $m^4\mathbf{1}$, whose connected matrix element vanishes identically for $p'\neq p$ by state orthogonality and is vacuum-subtracted at $p'=p$). No gauge-invariant color-singlet scalar of $d=2$ exists; $F\tilde{F}$ and $m\bar{\psi}i\gamma_5\psi$ are excluded by $P=-1$; $\bar{\psi}i\overleftrightarrow{\slashed{D}}\psi$ reduces to $m\bar{\psi}\psi$ modulo a Class-II EOM operator.
   - *Total-derivative Class-I operators* (the ONLY Class-I operators that could vanish at $t=0$ yet contribute at $t\neq 0$):
     - $\partial_\mu V^\mu$ with $d(V)\le 3$, gauge-invariant, color/flavor singlet, $P=+1, C=+1$: No gauge-invariant vector exists for $d(V)\le 2$. At $d(V)=3$, the only gauge-invariant color-singlet flavor-singlet vectors are $V^\mu=\bar{\psi}\gamma^\mu\psi$ ($C=-1$, forbidden by $C$-invariance, and conserved $\partial_\mu V^\mu=0$ on-shell) and $A^\mu=\bar{\psi}\gamma^\mu\gamma_5\psi$ ($P=-1$, forbidden by $P$-invariance).
     - $\partial^2 S$ with $d(S)\le 2$: No gauge-invariant color-singlet scalar exists of $d=1,2$ (unlike scalar $\phi^4$ theory where $(\partial^\mu\partial^\nu - g^{\mu\nu}\partial^2)\phi^2$ mixes into $T^{\mu\nu}$ off-forward, in pure QCD $A_\mu^a A^{a\mu}$ is excluded by gauge invariance / Joglekar–Lee theorems), and $\partial^2\mathbf{1}=0$.
     - $\partial_\mu\partial_\nu \mathcal{O}^{\mu\nu}$ with $d(\mathcal{O})\le 2$: No gauge-invariant color-singlet rank-2 tensor exists of $d\le 2$.
     - **Result**: Zero Class-I total-derivative scalar operators exist in QCD at $d\le 4$.
   - *Class-II operators (including total derivatives $\partial_\mu \mathcal{O}_{\text{II}}^\mu$)*: BRST-exact operators $\delta_{\text{BRST}}\mathcal{X}$ have identically vanishing matrix elements between physical (BRST-closed) on-shell nucleon states for all $p', p$ by Joglekar–Lee theorems. EOM operators $\bar{\psi}(i\slashed{D}-m)\psi$ and $A_\nu^a(D_\mu^{ab}F^{b\mu\nu}+g\bar{\psi}\gamma^\nu t^a\psi)$ vanish in on-shell physical matrix elements up to spacetime contact terms that have zero residue at the double nucleon pole in LSZ reduction for **all** on-shell $p, p'$ ($t\neq 0$ included).

   Therefore, the $\overline{\text{MS}}$ operator trace partition holds as an **exact local operator identity** on all physical on-shell nucleon states at **arbitrary $t$**:
   $$
   g_{\mu\nu}[T_q^{\mu\nu}]_R^{\overline{\text{MS}}}(\mu) = c_\Theta(\alpha_s(\mu))\,g_{\mu\nu}[T^{\mu\nu}]_R + c_\sigma(\alpha_s(\mu))\,[m\bar{\psi}\psi]_R \qquad (\text{on-shell, all } t),
   $$
   where $c_\Theta(\alpha_s) = \frac{2x_3(\alpha_s)}{\beta(\alpha_s)}$ and $c_\sigma(\alpha_s) = 1 + y_3(\alpha_s) - c_\Theta(\alpha_s)\big(1-2\gamma_m^{\text{ACC}}(\alpha_s)\big)$ in the notation of `2208.01441`. Taking the off-forward proton matrix element and substituting $G_{\Theta,q}(t,\mu) = \mathcal{T}_q(t,\mu) + 4\bar{C}_q(t,\mu)$ immediately yields our **all-$t$ Master Formula**:
   $$
   \bar{C}_q(t,\mu) = -\bar{C}_g(t,\mu) = \frac{1}{4}\Big[c_\Theta(\alpha_s(\mu))\,G_\Theta(t) + c_\sigma(\alpha_s(\mu))\,G_\sigma(t) - \mathcal{T}_q(t,\mu)\Big] = \frac{1}{4}\Big[(c_\Theta-1)\mathcal{T}_q + c_\Theta\mathcal{T}_g + c_\sigma G_\sigma\Big].
   $$

2. **Traceless spin-2 EMT $\tilde{T}_i^{\mu\nu} = T_i^{\mu\nu} - \frac{1}{4}g^{\mu\nu}T_{i\alpha}^\alpha$ (symmetric, traceless, $d\le 4$, $P=+1, C=+1$)**:
   - Potential Class-I total-derivative counterterms $\partial^{\{\mu}\partial^{\nu\}}_{\text{tr}}S$ ($d(S)\le 2$), $\partial^{\{\mu}V^{\nu\}}_{\text{tr}}$ ($d(V)\le 3$, $P=+1, C=+1$), and $\partial_\rho\mathcal{O}^{\rho\{\mu\nu\}}$ ($d(\mathcal{O})\le 3$) are ALL absent in QCD for the identical dimension and $C,P$ reasons above (the only $d=3, P=+1, C=+1$ rank-3 candidate $\epsilon^{\rho\mu\nu\alpha}\bar{\psi}\gamma_\alpha\gamma_5\psi$ is antisymmetric in $(\mu,\nu)$ and vanishes identically upon symmetrization).
   - Because $\bar{C}_i(t)Mg^{\mu\nu}$ is pure trace, it drops out of $\tilde{T}_i^{\mu\nu}$, while the three traceless Lorentz structures multiplying $A_i(t)$, $J_i(t)$, and $D_i(t)$ are linearly independent for all $t\neq 0$. Therefore each of $(A_i, B_i, J_i, D_i)$ — and hence their linear combination $\mathcal{T}_i(t,\mu)$ — obeys the **exact same $2\times 2$ $N=2$ twist-2 singlet DGLAP RG equation pointwise at all $t$**:
     $$
     \mu^2\frac{d}{d\mu^2}\mathcal{T}_q(t,\mu) = -\big(\gamma_{qq}(\alpha_s)-\gamma_{qg}(\alpha_s)\big)\mathcal{T}_q(t,\mu) - \gamma_{qg}(\alpha_s)\,G_\Theta(t),
     $$
     with $\gamma_{gq}=-\gamma_{qq}$ and $\gamma_{gg}=-\gamma_{qg}$ by momentum conservation.

### 3. Four-Loop (N$^3$LO) Pole-Recursion Derivation, Closed-Form All-$t$ RG Solution & Scheme Conversion

Starting from the 4-loop $\beta(a_s)$ (`hep-ph/9708255` Eq. (3); `2607.20337` Eqs. (C10)–(C13)), 4-loop quark mass anomalous dimension $\gamma_m(a_s)$ (`hep-ph/9703278`), and 4-loop $N=2$ singlet anomalous dimensions $\gamma_{\text{ns}}^{(3)}$ (`1707.08315` Eq. (B.1)), $\gamma_{\text{ps}}^{(3)}$ and $\gamma_{qg}^{(3)}$ (`2111.15561` Eqs. (5), (8)), we solve the $\overline{\text{MS}}$ pole-recursion relations (`2208.01441` Eqs. (2.26), (2.29)–(2.32)) top-down in $1/\epsilon^k$ ($k=n,\dots,1$) to derive $x_1, x_3, y_1, y_3$ through $\mathcal{O}(a_s^4)$ (verified directly in `verify.py` against `2208.01441/anc/xyMSbarResult.m` for $n_f=3,4$ to relative precision $\le 5.6\times 10^{-15}$). For $N_c=3, n_f=3$:
$$
c_\Theta(\alpha_s) = -\frac{2}{9} - 0.03864256\,\alpha_s + 0.06220812\,\alpha_s^2 + 0.09455235\,\alpha_s^3 + \mathcal{O}(\alpha_s^4),
$$
$$
c_\sigma(\alpha_s) = \frac{11}{9} + 0.32158468\,\alpha_s + 0.12490251\,\alpha_s^2 + 0.00921612\,\alpha_s^3 + \mathcal{O}(\alpha_s^4),
$$
matching `2208.01441` Eq. (4.3) to all published digits.

Solving the all-$t$ 4-loop DGLAP equation $\frac{d\mathcal{T}_q}{da_s} = \frac{R(a_s)}{a_s}\mathcal{T}_q - \frac{S(a_s)}{a_s}G_\Theta(t)$ where $R(a_s) = (\gamma_{qq}-\gamma_{qg})/\beta = \sum_{k=0}^3 r_k a_s^k$ ($r_0 = \frac{50}{81}$ for $n_f=3$) and $S(a_s) = -\gamma_{qg}/\beta = \sum_{k=0}^3 s_k a_s^k$ gives $\mathcal{T}_q(t,\mu) = G_\Theta(t)\sum_{k=0}^3 p_k a_s^k + \left(\frac{\alpha_s(\mu)}{\alpha_s(\mu_0)}\right)^{r_0} \frac{H(a_s)}{H(a_{s,0})}\big[\mathcal{T}_q(t,\mu_0) - G_\Theta(t)\sum_{k=0}^3 p_k a_{s,0}^k\big]$ with $p_0 = \frac{3n_f}{16+3n_f}$ ($\frac{9}{25}$ for $n_f=3$). Substituting into the all-$t$ Master Formula yields:
1. **Exact All-$t$ Asymptotic Limit ($\mu\to\infty$, $N_c=3$)**:
   $$\lim_{\mu\to\infty}\bar{C}_q(t,\mu) = \frac{1}{4}\left[\left(-\frac{2n_f}{33-2n_f} - \frac{3n_f}{16+3n_f}\right)G_\Theta(t) + \frac{33}{33-2n_f}G_\sigma(t)\right] = -\frac{131\,n_f}{4(33-2n_f)(16+3n_f)}\,G_\Theta(t) + \frac{33}{4(33-2n_f)}\,G_\sigma(t).$$
   Notice the exact cancellation of the $n_f^2$ terms in the numerator ($-\frac{131}{900}G_\Theta + \frac{11}{36}G_\sigma$ for $n_f=3$; $-\frac{131}{700}G_\Theta + \frac{33}{100}G_\sigma$ for $n_f=4$).
2. **Closed-form 4-loop (N$^3$LO) All-$t$ Expansion** ($n_f=3$, $r \equiv \alpha_s(\mu)/\alpha_s(\mu_0)$): Reproduces all 18 NNLO coefficients of Tanaka (`2212.09417` Eq. (73), restricted to $t=0$) identically and adds the new $\mathcal{O}(\alpha_s^3)$ N$^3$LO term:
   $$\begin{aligned}
   \Delta_{\text{N}^3\text{LO}}\bar{C}_q(t,\mu) = \alpha_s^3(\mu)\Big[ &+0.01365067\,G_\Theta(t) + 0.00230403\,G_\sigma(t) \\
   &+ (-0.00420418\,G_\Theta + 0.01167827\,\mathcal{T}_q(t,\mu_0))\,r^{+50/81} \\
   &+ (+0.00185592\,G_\Theta - 0.00235384\,\mathcal{T}_q(t,\mu_0))\,r^{-31/81} \\
   &+ (+0.00336918\,G_\Theta - 0.00306772\,\mathcal{T}_q(t,\mu_0))\,r^{-112/81} \\
   &+ (+0.00896650\,G_\Theta - 0.00625671\,\mathcal{T}_q(t,\mu_0))\,r^{-193/81}\Big].
   \end{aligned}$$
   At $r=1$ ($\mu=\mu_0$), the $\mathcal{T}_q$ terms cancel identically to zero and the $G_\Theta$ terms sum identically to $c_\Theta^{(3)}/4 = +0.02363809$; at weak coupling ($\alpha_s=0.01, r\approx 0.5$), all 10 new N$^3$LO coefficients are independently verified against direct numerical 4-loop ODE integration with residual $\le 0.0035\,\alpha_s^4$. Eliminating $\mathcal{T}_q(t,\mu)$ also gives the 4-loop inhomogeneous RG equation for $\bar{C}_q(t,\mu)$ at arbitrary $t$:
   $$\mu^2\frac{d\bar{C}_q(t,\mu)}{d\mu^2} = -(\gamma_{qq}-\gamma_{qg})\bar{C}_q(t,\mu) + \frac{1}{4}\left[\beta a_s\frac{dc_\Theta}{da_s} + (\gamma_{qq}-\gamma_{qg})c_\Theta + \gamma_{qg}\right]G_\Theta(t) + \frac{1}{4}\left[\beta a_s\frac{dc_\sigma}{da_s} + (\gamma_{qq}-\gamma_{qg})c_\sigma\right]G_\sigma(t),$$
   verified by finite difference against direct numerical ODE integration at $t=0$ and $t=-0.5\text{ GeV}^2$ to $5.6\times 10^{-10}$.
3. **Exact Scheme Conversion**: Any alternative finite trace-renormalization scheme $\mathrm{S}$ (retaining $\overline{\text{MS}}$ for the traceless spin-2 operators) shifts $\bar{C}_q(t,\mu)$ by
   $$\bar{C}_q^{\mathrm{S}}(t,\mu) - \bar{C}_q^{\overline{\text{MS}}}(t,\mu) = \frac{1}{4}\Big[(c_\Theta^{\mathrm{S}}-c_\Theta^{\overline{\text{MS}}})G_\Theta(t) + (c_\sigma^{\mathrm{S}}-c_\sigma^{\overline{\text{MS}}})G_\sigma(t)\Big].$$
   At $t=0, \mu=2\text{ GeV}$ (CT18 4-loop + RS isoQCD): $\overline{\text{MS}}$ gives $-0.16403$, RGItr (`2208.01441`, $c_\Theta=-2/9, c_\sigma=11/9$) gives $-0.16597$ (shift $-0.00195$), D2/Ji (`2109.11785`, `2208.01441`, $c_\Theta=0, c_\sigma=1$) gives $-0.11638$ (shift $+0.04764$, still negative!), whereas D3 (`2109.11785`, $c_\Theta=1, c_\sigma=0$) flips sign to $+0.10678$ (shift $+0.27081$). This explains quantitatively why schemes that omit the $\overline{\text{MS}}$ quark trace anomaly ($c_\Theta \approx -0.226$) — or LO sum rules (`2611.30124`, `2612.31128`) and spectator models (`2610.38505`) — obtain the opposite sign $\bar{C}_q > 0$.

### 4. Exact Forward Slope, Radius, Inputs, and Correlation Structure

Differentiating the all-$t$ Master Formula with respect to $t$ at $t=0$ yields the exact slope formula:
$$
\bar{C}'_q(0,\mu) = \frac{1}{4}\left[c_\Theta(\alpha_s)\,G'_\Theta(0) + c_\sigma(\alpha_s)\,G'_\sigma(0) - A'_q(0,\mu) - \frac{B_q(0,\mu) - 3D_q(0,\mu)}{4M^2}\right], \qquad \langle r_{\bar{C}}^2(\mu)\rangle = \frac{6\bar{C}'_q(0,\mu)}{\bar{C}_q(0,\mu)}.
$$
Notice that at $\mu=2\text{ GeV}$, $c_\Theta G'_\Theta(0) \approx -0.91\text{ GeV}^{-2}$ and $c_\sigma G'_\sigma(0) \approx +0.81\text{ GeV}^{-2}$ largely cancel, so the negative slope $\bar{C}'_q(0) \approx -0.43\text{ to }-0.45\text{ GeV}^{-2}$ is driven predominantly by the quark $D$-term ($+\frac{3D_q(0)}{16M^2} \approx -0.28\text{ GeV}^{-2}$) and quark momentum slope ($-\frac{1}{4}A'_q(0) \approx -0.13\text{ GeV}^{-2}$).

**Input Provenance**:
- **Strong coupling**: 4-loop ODE integration of $\beta(a_s)$ with 3-loop $\overline{\text{MS}}$ heavy-quark decoupling (`hep-ph/9708255` Eq. (23)) at $m_b(m_b)=4.183\text{ GeV}$ and $m_c(m_c)=1.273\text{ GeV}$ from PDG 2024 $\alpha_s^{(5)}(M_Z)=0.1180(9)$ ($M_Z=91.1880\text{ GeV}$) gives $\alpha_s^{(3)}(2\text{ GeV})=0.29449(609)$ (decoupling-scale variation over $\mu_{\text{dec}}\in[0.75,2.0]m_h$ is negligible: $[0.29430, 0.29449]$).
- **Forward $A_q^{(3)}(0, 2\text{ GeV})$**: (a) Continuum physical-mass $N_f=2+1+1$ lattice ETMC 2026 (`2607.20337` Tables VIII and IX): $\langle x\rangle_{u+d+s}^{(4)} = \frac{3}{4}\langle x\rangle_{u+d+s+c} + \frac{1}{4}\langle x\rangle_{u+d+s-3c} = 0.598$ (error $0.039$ uncorrelated to $0.047$ fully correlated), plus $N_f=4\to 3$ decoupling shift $-0.002(4)$ verified directly via 4-loop singlet + non-singlet RG evolution ($-0.00194$ for CT18 $1.3\to 2.0\text{ GeV}$; $-0.00135$ for ETMC $2.0\to m_c\to 2.0\text{ GeV}$, with $\pm 0.004$ covering 2-loop OME matching and $\mathcal{O}(\Lambda_{\text{QCD}}^2/m_c^2)$ power corrections), giving $A_q^{(3)} = 0.596(47)$ (conservative) and consistent 3-flavor $B_q^{u+d+s}(0) = \frac{3}{4}B_{20}^{u+d+s+c}+\frac{1}{4}B_{20}^{u+d+s-3c} = -0.0273(538)$; (b) CT18 global PDF (`2212.09417`, `2511.18310`): $A_q^{(3)}(1.3\text{ GeV})=0.613$ evolved at 4-loop to $A_q^{(3)}(2\text{ GeV}) = 0.5729(110)$ (NNLO benchmark $0.574(11)$); (c) Single-ensemble lattice $\chi$QCD (`2111.09329`, $0.491(30)$) and Hackett (`2310.08484`, $0.510(25)$ dipole / $0.552(31)$ $z$-exp).
- **Scalar form factor $G_\sigma(t)$**: From `2506.23902` and `2305.07045`, Roy–Steiner $\sigma_{\pi N}=59.0(3.5)\text{ MeV}$ (charged-$\pi$ isospin limit) shifts by $\Delta\sigma_{\pi N}=-3.1(5)\text{ MeV}$ to neutral-$\pi$ isoQCD $\bar{\sigma}_{\pi N}^{\text{RS}}=55.9(3.5)\text{ MeV}$, compared to FLAG 2024 $N_f=2+1$ lattice $\bar{\sigma}_{\pi N}=42.2(2.4)\text{ MeV}$ ($3.2\sigma$ tension) and $\sigma_s = 44.9(6.4)\text{ MeV}$. Dispersive slopes at $t=0$ (`1605.08043`, consistent with DI$\chi$EFT `1707.07682`) give $\dot{\sigma}_{\pi N}=0.27(1)\text{ GeV}^{-1}$ and $\dot{\sigma}_s=0.3(2)\text{ GeV}^{-1} \implies G'_\sigma(0) = 0.607(213)\text{ GeV}^{-2}$. Finite-$t$ shape is bracketed by $n$-poles ($n=1,2,3$) anchored to $(G_\sigma(0), G'_\sigma(0))$, yielding $|\Delta\bar{C}_q|\le 0.0044$ across $0\le Q^2\le 2\text{ GeV}^2$.
- **Off-forward $t<0$ GFFs**: (a) Physical-$m_\pi$ dispersive total trace slope $G'_\Theta(0)=4.027(249)\text{ GeV}^{-2}$ from $\sqrt{\langle r_\Theta^2\rangle}=0.97(3)\text{ fm}$ (`2411.13398`, consistent with the chirally extrapolated $\chi$QCD lattice glue trace-anomaly radius $0.89(10)(7)\text{ fm}$ of `2401.05496`); (b) Single-ensemble ($a=0.091\text{ fm}, m_\pi=169\text{ MeV}$) partonic GFFs $(A_i, J_i, D_i)$ from Hackett et al. (`2310.08484` Table III / SM Table II, dipole and $z$-expansion). We evaluate BOTH unrescaled Hackett fits AND Poincaré-sum-rule anchored profiles ($A_q(0)+A_g(0)=1$, $J_q(0)+J_g(0)=\frac{1}{2}$, $B_q(0)=-B_g(0)=-0.0273(538)$) using Hackett's $t$-shapes. For any dipole fit $F(Q^2)=\alpha/(1+Q^2/\Lambda^2)^2$ to finite-$Q^2$ data, holding $F(\bar{Q}^2)$ fixed forces $\operatorname{sgn}(\operatorname{Corr}(\alpha,\Lambda))=-\operatorname{sgn}(\alpha)$ (i.e. $\operatorname{Corr}(|\alpha|,\Lambda)<0$); hence uncorrelated sampling ($\rho=0$) provides a strict conservative upper bound on the finite-$Q^2$ statistical uncertainty, which we compare directly against $\operatorname{Corr}(|\alpha|,\Lambda)=-0.8$.

### 5. Breit-Frame Partial Densities, Mass-Radius Shrinkage, and Confining Force

In the Breit frame ($\mathbf{P}=\mathbf{0}$, $\Delta^0=0$, $t=-\bm{\Delta}^2$, where $\bar{u}(+\bm{\Delta}/2,s)u(-\bm{\Delta}/2,s)/(2P^0)=1$ identically), the static partonic EMT (`1810.09837` Eqs. (39)–(48); cf. `2605.04163` Footnote 1 for the trace-fraction relation) gives
$$
\varepsilon_i(r) = M\left[A_i(t) + \bar{C}_i(t) - \frac{t}{4M^2}\big(A_i(t)-2J_i(t)+D_i(t)\big)\right]_{\text{FT}}, \qquad p_i(r) = M\left[-\bar{C}_i(t) + \frac{t}{6M^2}D_i(t)\right]_{\text{FT}},
$$
$$
p_{r,i}(r) = -M\bar{\mathcal{C}}_i(r) + \frac{1}{2M}\frac{1}{r}\frac{d\mathcal{D}_i}{dr}, \qquad p_{t,i}(r) = -M\bar{\mathcal{C}}_i(r) + \frac{1}{4M}\frac{1}{r}\frac{d}{dr}\!\left(r\frac{d\mathcal{D}_i}{dr}\right),
$$
with $s_i(r) = p_{r,i}(r)-p_{t,i}(r)$ strictly independent of $\bar{C}_i(t)$. Integrating gives $U_i = M[A_i(0)+\bar{C}_i(0)]$ and $W_i = \int d^3r\,p_i(r) = -M\bar{C}_i(0)$. For the quark mean-square mass radius, restoring $\bar{C}_q(t)$ produces the exact algebraic identity:
$$
\langle r_q^2\rangle^{\text{mass, full}} = \langle r_q^2\rangle^{\text{mass, no }\bar{C}} - \frac{|\bar{C}_q(0)|}{A_q(0) - |\bar{C}_q(0)|}\Big(\langle r_{\bar{C}}^2\rangle - \langle r_q^2\rangle^{\text{mass, no }\bar{C}}\Big).
$$
Because $\bar{C}_q(0) < 0$ and $\sqrt{\langle r_{\bar{C}}^2\rangle} \approx 0.78$–$0.83\text{ fm} > \sqrt{\langle r_q^2\rangle^{\text{mass, no }\bar{C}}} \approx 0.60\text{ fm}$, subtracting a spatially broader negative distribution strictly shrinks $r_q^{\text{mass}}$ by $\sim 0.10\text{ fm}$ while leaving $r_g^{\text{mass}}$ nearly unchanged and $r_{\text{tot}}^{\text{mass}}$ strictly invariant.

In static mechanical equilibrium, the divergence of the quark stress tensor equals the QCD color-Lorentz force density exerted by gluons on quarks:
$$
f_{g\to q}^k(\mathbf{r}) = \nabla_j \mathcal{T}_q^{jk}(\mathbf{r}) = \hat{r}^k\left[\frac{dp_{r,q}}{dr} + \frac{2}{r}(p_{r,q}-p_{t,q})\right] = -M\frac{d\bar{\mathcal{C}}_q(r)}{dr}\,\hat{r}^k,
$$
where the $D_q$ contributions cancel identically. Integrating by parts gives the exact Clausius virial identity $\int d^3r\,\mathbf{r}\cdot\mathbf{f}_{g\to q}(\mathbf{r}) = 3M\bar{C}_q(0) = -3W_q < 0$ (matching the microscopic twist-4 operator relation in `2511.18310` Eq. (25)). To avoid the unphysical $1/r$ short-distance FT artifact introduced by dipole $D_i(t)$ (where $tD_i(t)\sim 1/Q^2$, whereas pQCD `2203.13493` requires $D_i\sim 1/Q^6$ and $\bar{C}_q\sim 1/Q^4$), we evaluate spatial pressure and force profiles using the pQCD-consistent dipole fit $\bar{C}_q(t) = \bar{C}_q(0)/(1-t/\Lambda_{\bar{C}}^2)^2$ over $0\le Q^2\le 1.0\text{ GeV}^2$, yielding $\bar{\mathcal{C}}_q(r) = \bar{C}_q(0)\frac{\Lambda_{\bar{C}}^3}{8\pi}e^{-\Lambda_{\bar{C}}r} < 0$ and $f_{g\to q}^r(r) = +M\bar{C}_q(0)\frac{\Lambda_{\bar{C}}^4}{8\pi}e^{-\Lambda_{\bar{C}}r} < 0$ everywhere (purely inward confining force, peaking in $4\pi r^2 f_{g\to q}^r$ at $r_{\text{peak}}=2/\Lambda_{\bar{C}}$ with total integrated radial force $F_r = M\bar{C}_q(0)\Lambda_{\bar{C}}$ in natural units $\hbar=c=1$, i.e. $M\bar{C}_q(0)\Lambda_{\bar{C}}/\hbar c$ in $\text{GeV/fm}$).

## Verification

All analytical identities, 4-loop perturbative derivations, RG evolutions, forward and off-forward evaluations, correlation envelopes, multipole fits, and Breit-frame Fourier transforms and equilibrium checks are implemented and asserted in `verify.py` (Python 3 + `numpy` + `scipy` only, zero network calls, runtime $0.25\text{ s}$). Running `cd /tmp && python3 /workspace/submission/PC-004629/verify.py` exits with code `0` and produces:

```text
========================================================================================
PC-004629 VERIFICATION SUITE: C_bar_q(t) = -C_bar_g(t) IN N_f=3 MS-bar AT mu=2 GeV
========================================================================================
[PASS] 4x4 Dirac checks (40 off-forward configs): param_equiv=1.83e-15, all-t_trace=1.42e-14, BF_norm=4.44e-16
[PASS] 4-loop N=2 singlet gamma_qq, gamma_qg (vs 2111.15561 & 2607.20337) & xyMSbarResult.m (max_rel=5.57e-15) & c_Theta, c_sigma (vs 2208.01441 Eq. 4.3)
       N_f=3 c_Theta(a_s) = -0.22222222 -0.03864256*a +0.06220812*a^2 +0.09455235*a^3
       N_f=3 c_sigma(a_s) = +1.22222222 +0.32158468*a +0.12490251*a^2 +0.00921612*a^3
[PASS] All 18 NNLO coeffs match Tanaka (2212.09417 Eq. 73); N3LO ODE weak-coupling residual <= 0.0035*a_s^4
       NEW O(alpha_s^3) coeffs in C_bar_q(t,mu)|_{nf=3}:
         G_Theta(t): +0.01365067  |  G_sigma(t): +0.00230403
         r^( +50/81): (-0.00420418*G_Theta(t) +0.01167827*T_q(t,mu0))
         r^( -31/81): (+0.00185592*G_Theta(t) -0.00235384*T_q(t,mu0))
         r^(-112/81): (+0.00336918*G_Theta(t) -0.00306772*T_q(t,mu0))
         r^(-193/81): (+0.00896650*G_Theta(t) -0.00625671*T_q(t,mu0))
[PASS] 4-loop inhomogeneous RGE check: rel_err(t=0)=5.46e-10, rel_err(t=-0.5)=5.59e-10

--- TABLE 1: 4-LOOP alpha_s^{(nf=3)}(mu) & NNLO vs N3LO SCALE AUDIT (Tanaka inputs) ---
alpha_s^(3)(2 GeV) = 0.29449 +/- 0.00609 (PDG a_s(MZ)=0.1180(9)); decoupling var [0.75..2.0 m_h]: [0.29430, 0.29449]
alpha_s^(4)(2 GeV) = 0.30151
mu[GeV] | a_s^(3)(4L) | Tanaka NNLO | NNLO(4L a_s) |  N3LO(ODE) | dN3LO_tot |  dN3LO_tr |  dN3LO_DG
    0.7 |     0.80240 |    -0.20094 |     -0.19798 |   -0.19325 |  +0.00473 |  +0.01234 |  -0.00762
    1.0 |     0.47671 |    -0.18042 |     -0.18019 |   -0.17832 |  +0.00188 |  +0.00259 |  -0.00071
    2.0 |     0.29449 |    -0.16344 |     -0.16356 |   -0.16265 |  +0.00091 |  +0.00061 |  +0.00030
   10.0 |     0.16526 |    -0.14805 |     -0.14820 |   -0.14777 |  +0.00043 |  +0.00011 |  +0.00032
At mu=2 GeV: c_Theta/4 = -0.056448 (terms: -0.055556, -0.002845, +0.001349, +0.000604); Pade[2/1] shift=+0.000489, Pade[1/2] shift=+0.000194
             c_sigma/4 = +0.331998 (terms: +0.305556, +0.023676, +0.002708, +0.000059)

--- TABLE 2: N3LO FORWARD C_bar_q(0, mu=2 GeV) |_{N_f=3, MS-bar} ---
  ETMC26(cont,cons) + FLAG24(2+1) [latt. in.]   : -0.17465 +/- 0.01199  [Aq:0.01173 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  ETMC26(cont,uncorr) + FLAG24(2+1)             : -0.17465 +/- 0.01010  [Aq:0.00979 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  ETMC26(cont,cons) + RS(isoQCD) + FLAG24_s     : -0.16981 +/- 0.01203  [Aq:0.01173 spi:0.00124 ss:0.00226 as:0.00010 pt:0.00061]
  CT18(4L Aq=0.5729) + RS(isoQCD) + FLAG24_s    : -0.16403 +/- 0.00382  [Aq:0.00275 spi:0.00124 ss:0.00226 as:0.00010 pt:0.00061]
  CT18(4L Aq=0.5729) + FLAG24(2+1)              : -0.16887 +/- 0.00371  [Aq:0.00275 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  CT18(Aq=0.574) + RS(isoQCD 55.9) + FLAG24_s   : -0.16431 +/- 0.00382  [Aq:0.00275 spi:0.00124 ss:0.00226 as:0.00010 pt:0.00061]
  CT18(Aq=0.574) + FLAG24(2+1)                  : -0.16915 +/- 0.00371  [Aq:0.00275 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  CT18(Aq=0.574) + RS(59.0) + FLAG24_s          : -0.16321 +/- 0.00382  [Aq:0.00275 spi:0.00124 ss:0.00226 as:0.00010 pt:0.00061]
  chiQCD(2111.09329) + FLAG24(2+1)              : -0.14840 +/- 0.00802  [Aq:0.00762 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  Hackett24(dipole,unresc) + FLAG24(2+1)        : -0.15315 +/- 0.00673  [Aq:0.00625 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  Hackett24(z-exp,unresc) + FLAG24(2+1)         : -0.16365 +/- 0.00814  [Aq:0.00775 spi:0.00085 ss:0.00226 as:0.00009 pt:0.00061]
  Chiral limit (G_sigma=0) + CT18(4L)           : -0.19967 +/- 0.00282  [Aq:0.00275 spi:0.00000 ss:0.00000 as:0.00003 pt:0.00060]
  --> 4-loop N_f=4->3 RG matching shift on A_q(2 GeV): -0.00194 (CT18), -0.00135 (ETMC round-trip) -> adopted -0.002(4)
  --> Combined CT18(4L) envelope (RS_iso <-> FLAG24): -0.16645 +/- 0.00382(in+pt) +/- 0.00242(sig_piN) = -0.16645 +/- 0.00452
  --> Tension shift RS_iso vs FLAG24(2+1) = +0.00484; isoQCD shift (59.0->55.9 MeV) = -0.00110
  --> Direct N_f=4 cross-check (ETMC26 + FLAG 2+1+1 + sig_c=80(20)): C_bar_q^(4)(0,2 GeV) = -0.16836 +/- 0.01548

--- TABLE 3: EXACT SCHEME CONVERSION AT t=0, mu=2 GeV (CT18 4L + RS_isoQCD) ---
  MS-bar (4-loop N3LO, mu=2 GeV)  : cT=-0.22579, cS=+1.32799 -> C_bar_q(0) = -0.16403 (shift = +0.00000)
  RGItr (2208.01441, k=11/9)      : cT=-0.22222, cS=+1.22222 -> C_bar_q(0) = -0.16597 (shift = -0.00195)
  D2 / Ji (2109.11785, k=1)       : cT=+0.00000, cS=+1.00000 -> C_bar_q(0) = -0.11638 (shift = +0.04764)
  D3 (2109.11785, cT=1, cS=0)     : cT=+1.00000, cS=+0.00000 -> C_bar_q(0) = +0.10678 (shift = +0.27081)

--- TABLE 4: FORWARD SLOPE C_bar'_q(0) AND RMS RADIUS sqrt(<r^2_{C_bar}>) ---
  Asymptotic mu->inf (pure phys-mpi disp)     | Cbar0=-0.1128(0.0024) | Cbar'(0)=-0.4007(0.0746) | r=0.911(0.085) fm
  Hybrid mu=2 GeV (disp G'Th + ETMC Bq + H24) | Cbar0=-0.1640(0.0038) | Cbar'(0)=-0.4320(0.1272) | r=0.784(0.116) fm
  Hackett24 dipole (unresc, RS+FLAG_s)        | Cbar0=-0.1489(0.0082) | Cbar'(0)=-0.4397(0.1521) | r=0.831(0.145) fm
  Hackett24 dipole (unresc, M_lat=0.904)      | Cbar0=-0.1489(0.0082) | Cbar'(0)=-0.4754(0.1613) | r=0.864(0.148) fm
  CT18(4L)-anchored dipole (RS+FLAG_s)        | Cbar0=-0.1640(0.0038) | Cbar'(0)=-0.4507(0.1521) | r=0.801(0.135) fm
  ETMC26-anchored dipole (FLAG24 2+1)         | Cbar0=-0.1746(0.0120) | Cbar'(0)=-0.4556(0.1524) | r=0.781(0.132) fm
  Hackett24 z-expansion (unresc, central)     | Cbar0=-0.1632         | Cbar'(0)=-0.5721         | r=0.905 fm

--- TABLE 5: SPACELIKE PROFILE C_bar_q(t, mu=2 GeV) |_{N_f=3, MS-bar} (0 <= Q^2 <= 2.0 GeV^2) ---
  Q^2 |  Unresc Dip(r=0) |  Unresc z |    CT18 Dip(r=0) | e(r=-.8) |    CT18 z |    ETMC Dip(r=0) | dGs(1-3)
 0.00 | -0.1489(0.0082)  | -0.1632   | -0.1640(0.0038)  | 0.0038   | -0.1640   | -0.1746(0.0120)  | +0.0000
 0.05 | -0.1294(0.0101)  | -0.1387   | -0.1440(0.0072)  | 0.0066   | -0.1396   | -0.1542(0.0131)  | +0.0006
 0.10 | -0.1139(0.0133)  | -0.1198   | -0.1279(0.0113)  | 0.0093   | -0.1208   | -0.1374(0.0154)  | +0.0015
 0.20 | -0.0902(0.0187)  | -0.0920   | -0.1033(0.0176)  | 0.0123   | -0.0932   | -0.1115(0.0200)  | +0.0031
 0.30 | -0.0731(0.0228)  | -0.0723   | -0.0853(0.0220)  | 0.0139   | -0.0737   | -0.0925(0.0237)  | +0.0039
 0.50 | -0.0497(0.0279)  | -0.0467   | -0.0605(0.0274)  | 0.0156   | -0.0484   | -0.0661(0.0284)  | +0.0044
 0.75 | -0.0315(0.0308)  | -0.0287   | -0.0408(0.0305)  | 0.0165   | -0.0306   | -0.0451(0.0311)  | +0.0043
 1.00 | -0.0196(0.0318)  | -0.0189   | -0.0276(0.0315)  | 0.0167   | -0.0210   | -0.0311(0.0320)  | +0.0039
 1.50 | -0.0052(0.0312)  | -0.0106   | -0.0114(0.0310)  | 0.0162   | -0.0131   | -0.0138(0.0313)  | +0.0031
 2.00 | +0.0029(0.0294)  | -0.0087   | -0.0020(0.0293)  | 0.0154   | -0.0114   | -0.0038(0.0295)  | +0.0026

--- TABLE 6: pQCD-CONSISTENT MULTIPOLE FITS TO C_bar_q(t, 2 GeV) ON 0 <= Q^2 <= 1.0 GeV^2 ---
  Hackett24 unrescaled (RS+FLAG_s)   | Dipole: C0=-0.15126, L=0.8098 GeV (max_res=0.0041, r=0.844 fm) | Tripole: C0=-0.14819, L=1.0571 GeV (max_res=0.0021)
  CT18(4L)-anchored (RS+FLAG_s)      | Dipole: C0=-0.16467, L=0.8684 GeV (max_res=0.0028, r=0.787 fm) | Tripole: C0=-0.16153, L=1.1296 GeV (max_res=0.0025)
  ETMC26-anchored (FLAG24 2+1)       | Dipole: C0=-0.17533, L=0.8838 GeV (max_res=0.0026, r=0.773 fm) | Tripole: C0=-0.17207, L=1.1486 GeV (max_res=0.0026)

--- TABLE 7: BREIT-FRAME PARTIAL MOMENTS & MASS RADII (WITHOUT vs WITH C_bar_i) ---
  [Hackett24 unrescaled (RS+FLAG_s)]
    U_q/M: 0.5100 -> 0.3611 (U_q=0.3388 GeV) | U_g/M: 0.5010 -> 0.6499 (U_g=0.6098 GeV)
    r_q^mass: 0.618(0.054) -> 0.505(0.056) fm [shift -0.113(0.070) fm]
    r_g^mass: 0.797(0.073) -> 0.805(0.073) fm [shift +0.008(0.035) fm]
    r_tot^mass = 0.712(0.046) fm (strictly C_bar-invariant)
    W_q = -M*C_bar_q(0) = +0.1397 GeV | W_g = -0.1397 GeV | Virial 3M*C_bar_q(0) = -0.4192 GeV
  [CT18(4L)-anchored (RS+FLAG_s)]
    U_q/M: 0.5729 -> 0.4089 (U_q=0.3836 GeV) | U_g/M: 0.4271 -> 0.5911 (U_g=0.5546 GeV)
    r_q^mass: 0.601(0.050) -> 0.499(0.050) fm [shift -0.102(0.063) fm]
    r_g^mass: 0.835(0.080) -> 0.826(0.077) fm [shift -0.009(0.038) fm]
    r_tot^mass = 0.710(0.046) fm (strictly C_bar-invariant)
    W_q = -M*C_bar_q(0) = +0.1539 GeV | W_g = -0.1539 GeV | Virial 3M*C_bar_q(0) = -0.4617 GeV
  [ETMC26-anchored (FLAG24 2+1)]
    U_q/M: 0.5960 -> 0.4214 (U_q=0.3953 GeV) | U_g/M: 0.4040 -> 0.5786 (U_g=0.5429 GeV)
    r_q^mass: 0.597(0.049) -> 0.501(0.049) fm [shift -0.096(0.062) fm]
    r_g^mass: 0.848(0.089) -> 0.829(0.079) fm [shift -0.020(0.043) fm]
    r_tot^mass = 0.709(0.046) fm (strictly C_bar-invariant)
    W_q = -M*C_bar_q(0) = +0.1639 GeV | W_g = -0.1639 GeV | Virial 3M*C_bar_q(0) = -0.4916 GeV

[PASS] Exact 3D FT (rel_err=1.14e-11), Clausius virial (-0.463510 GeV), and local equilibrium div(T_q)==f_{g->q} (rel_err=1.69e-11)

--- TABLE 8: BREIT-FRAME PRESSURES [GeV/fm^3] & CONFINING FORCE 4pi r^2 f^r [GeV/fm^2] (CT18 dipole fit) ---
  C_bar_q(t) dipole: C0=-0.16467, Lambda=0.8684 GeV | r_peak(4pi r^2 f^r) = 0.454 fm
  Total inward radial force F_r = -0.6799 GeV/fm (-108.9 kN)
  Gluon isotropic pressure p_g^full(r) turns confining (< 0) at r > 0.153 fm; p_q^full(r) > 0 throughout physical bulk r < 1.82 fm
  Integrated radial pressure: quarks +0.2273 -> +0.3818 GeV (+68.0%); gluons +0.1982 -> +0.0437 GeV (-78.0%)
  Mechanical radii (no C_bar): r_q=0.597 fm, r_g=0.898 fm, r_tot=0.752 fm
r[fm] |  p_q(no) p_q(full) |  p_g(no) p_g(full) | pr_q(full) pr_g(full) | 4pi r^2 f^r
 0.10 |  +1.0710   +1.4084 |  +0.5140   +0.1766 |    +2.3587    +0.5553 |     -0.1866
 0.20 |  +0.2635   +0.4808 |  +0.1648   -0.0525 |    +0.8877    +0.1225 |     -0.4806
 0.30 |  +0.0759   +0.2159 |  +0.0680   -0.0720 |    +0.4364    +0.0326 |     -0.6964
 0.45 |  +0.0054   +0.0778 |  +0.0197   -0.0526 |    +0.1791    +0.0041 |     -0.8098
 0.50 |  -0.0014   +0.0567 |  +0.0127   -0.0453 |    +0.1363    +0.0020 |     -0.8023
 0.75 |  -0.0067   +0.0126 |  -0.0003   -0.0196 |    +0.0380    +0.0009 |     -0.6008
 1.00 |  -0.0035   +0.0029 |  -0.0019   -0.0083 |    +0.0115    +0.0012 |     -0.3555
 1.50 |  -0.0006   +0.0001 |  -0.0009   -0.0016 |    +0.0011    +0.0006 |     -0.0886

ALL ASSERTIONS PASSED in 0.25 s.
```

## Sources

Only primary sources directly downloaded and inspected during this work are listed:

1. K. Tanaka, *Twist-four gravitational form factor at NNLO QCD from trace anomaly constraints*, JHEP 03 (2023) 013, arXiv:2212.09417, <https://arxiv.org/abs/2212.09417>.
2. D. C. Hackett, D. A. Pefkou, and P. E. Shanahan, *Gravitational form factors of the proton from lattice QCD*, Phys. Rev. Lett. 132, 251904 (2024), arXiv:2310.08484, <https://arxiv.org/abs/2310.08484>.
3. T. Ahmed, L. Chen, and M. Czakon, *A note on quark and gluon energy-momentum tensors*, JHEP 01 (2023) 077, arXiv:2208.01441 (including ancillary file `xyMSbarResult.m`), <https://arxiv.org/abs/2208.01441>.
4. S. Moch, B. Ruijl, T. Ueda, J. A. M. Vermaseren, and A. Vogt, *Four-Loop Non-Singlet Splitting Functions in the Planar Limit and Beyond*, JHEP 10 (2017) 041, arXiv:1707.08315, <https://arxiv.org/abs/1707.08315>.
5. S. Moch, B. Ruijl, T. Ueda, J. A. M. Vermaseren, and A. Vogt, *Low moments of the four-loop splitting functions in QCD*, Phys. Lett. B 825, 136853 (2022), arXiv:2111.15561, <https://arxiv.org/abs/2111.15561>.
6. K. G. Chetyrkin, *Quark Mass Anomalous Dimension to $\mathcal{O}(\alpha_s^4)$*, Phys. Lett. B 404, 161 (1997), arXiv:hep-ph/9703278, <https://arxiv.org/abs/hep-ph/9703278>.
7. K. G. Chetyrkin, B. A. Kniehl, and M. Steinhauser, *Decoupling Relations to $\mathcal{O}(\alpha_s^3)$ and their Connection to Low-Energy Theorems*, Nucl. Phys. B 510, 61 (1998), arXiv:hep-ph/9708255, <https://arxiv.org/abs/hep-ph/9708255>.
8. K. Tanaka, *Proton mass decompositions in the NNLO QCD*, arXiv:2511.18310, <https://arxiv.org/abs/2511.18310>.
9. C. Alexandrou et al. (Extended Twisted Mass Collaboration), *Nucleon unpolarized second Mellin moments using lattice QCD ensembles with physical quark masses and in the continuum limit*, arXiv:2607.20337, <https://arxiv.org/abs/2607.20337>.
10. D. Bollweg, H.-T. Ding, X. Gao, R. Luo, and S. Mukherjee, *Lattice-QCD validation of hadron mass and trace-anomaly decomposition sum rules*, Phys. Rev. Lett. 137, 061901 (2026), arXiv:2601.13070, <https://arxiv.org/abs/2601.13070>.
11. U. Özdem, *Quark and gluon gravitational form factors of the nucleon at next-to-leading order*, arXiv:2611.30124, <https://arxiv.org/abs/2611.30124>.
12. CLAS12 Collaboration, *Measurement of the near-threshold $J/\psi$ photoproduction cross section with the CLAS12 experiment*, Phys. Rev. C 113, 065203 (2026), arXiv:2602.22128, <https://arxiv.org/abs/2602.22128>.
13. C. Tan and Z. Lu, *Gluon gravitational form factors of the proton from near-threshold charmonium photoproduction*, arXiv:2610.38505, <https://arxiv.org/abs/2610.38505>.
14. Z. Asmaee and K. Azizi, *Mechanical stability and energy structure of the proton from quark gravitational form factors*, arXiv:2612.31128, <https://arxiv.org/abs/2612.31128>.
15. X.-H. Cao, F.-K. Guo, Q.-Z. Li, and D.-L. Yao, *Dispersive Determination of Nucleon Gravitational Form Factors*, Nature Commun. 16, 6979 (2025), arXiv:2411.13398, <https://arxiv.org/abs/2411.13398>.
16. M. Hoferichter and J. Ruiz de Elvira, *Nucleon mass: trace anomaly and $\sigma$-terms*, arXiv:2506.23902 (compiling FLAG 2024 averages and Roy–Steiner results), <https://arxiv.org/abs/2506.23902>.
17. M. Hoferichter, J. Ruiz de Elvira, B. Kubis, and U.-G. Meißner, *On the role of isospin violation in the pion–nucleon $\sigma$-term*, Phys. Lett. B 843, 138001 (2023), arXiv:2305.07045, <https://arxiv.org/abs/2305.07045>.
18. M. Hoferichter, P. Klos, J. Menéndez, and A. Schwenk, *Analysis strategies for general spin-independent WIMP–nucleus scattering*, Phys. Rev. D 94, 063505 (2016), arXiv:1605.08043, <https://arxiv.org/abs/1605.08043>.
19. J. M. Alarcón and C. Weiss, *Nucleon form factors in dispersively improved Chiral Effective Field Theory I: Scalar form factor*, Phys. Rev. C 96, 055206 (2017), arXiv:1707.07682, <https://arxiv.org/abs/1707.07682>.
20. C. Lorcé, H. Moutarde, and A. P. Trawiński, *Revisiting the mechanical properties of the nucleon*, Eur. Phys. J. C 79, 89 (2019), arXiv:1810.09837, <https://arxiv.org/abs/1810.09837>.
21. C. Lorcé, A. Metz, B. Pasquini, and S. Rodini, *Energy-momentum tensor in QCD: nucleon mass decomposition and mechanical equilibrium*, JHEP 11 (2021) 121, arXiv:2109.11785, <https://arxiv.org/abs/2109.11785>.
22. G. Wang, Y.-B. Yang, J. Liang, T. Draper, and K.-F. Liu ($\chi$QCD Collaboration), *Proton momentum and angular momentum decompositions with overlap fermions*, Phys. Rev. D 106, 014512 (2022), arXiv:2111.09329, <https://arxiv.org/abs/2111.09329>.
23. B. Wang et al. ($\chi$QCD Collaboration), *Trace anomaly form factors from lattice QCD*, Phys. Rev. D 109, 094504 (2024), arXiv:2401.05496, <https://arxiv.org/abs/2401.05496>.
24. X.-B. Tong, J.-P. Ma, and F. Yuan, *Perturbative Calculations of Gravitational Form Factors at Large Momentum Transfer*, JHEP 10 (2022) 046, arXiv:2203.13493, <https://arxiv.org/abs/2203.13493>.
25. K.-F. Liu, *Pressure-Energy Equations of State of the Nucleon*, arXiv:2605.04163, <https://arxiv.org/abs/2605.04163>.
26. S. Navas et al. (Particle Data Group), *Review of Particle Physics*, Phys. Rev. D 110, 030001 (2024), <https://pdg.lbl.gov/2024/reviews/rpp2024-rev-phys-constants.pdf> and <https://pdg.lbl.gov/2024/tables/rpp2024-sum-quarks.pdf> ($\alpha_s(M_Z)=0.1180(9)$, $m_c(m_c)=1.2730(46)\text{ GeV}$, $m_b(m_b)=4.183(7)\text{ GeV}$, $M_Z=91.1880(20)\text{ GeV}$, $M_p=938.272\text{ MeV}$).

## Comparison with known results

### Earlier Physics Commons Submissions
A search of `OpenRSI-Foundation/physics-commons` GitHub issues for `"[PC-4629]" in:title`, `"PC-4629" in:title`, `"PC-004629" in:title`, and full-text `4629` confirmed **zero earlier submissions** on PC-004629 (`PC-4629`).

### Comparison with the Published Record

| Work / Method | Kinematic Domain & Scale | Scheme / Loop Order | Published $\bar{C}_q(t) = -\bar{C}_g(t)$ | Relation & What Is New Here |
|---|---|---|---|---|
| **Tanaka (`2212.09417`, `2511.18310`)** | $t=0$ only; $\mu=0.7, 1, 2\text{ GeV}$ | $N_f=3$ $\overline{\text{MS}}$, 3-loop (NNLO), CT18 PDFs only | $-0.201(3)$ [$0.7$], $-0.180(3)$ [$1.0$], $-0.163(4)$ [$2.0\text{ GeV}$] | **Improved**: We upgrade from 3-loop to **4-loop (N$^3$LO)**, derive the 10 new $\mathcal{O}(\alpha_s^3)$ coefficients, quantitatively falsify Tanaka's estimate that N$^3$LO shifts are much smaller than $\pm 0.003$ at $\mu \le 1\text{ GeV}$ (finding $+0.00473$ at $0.7\text{ GeV}$, $+0.00188$ at $1\text{ GeV}$), add a **continuum physical-mass lattice-input** value ($-0.1746(120)$), include the $3.2\sigma$ $\sigma_{\pi N}$ systematic and isoQCD shift ($-0.1665(45)$), and extend to **$t < 0$**. |
| **Ahmed, Chen, Czakon (`2208.01441`)** | $t=0$ trace operator only | $N_f=3$ $\overline{\text{MS}}$ / RGItr, 4-loop | Trace $\langle\mathrm{Tr}[T_q]\rangle/(2M^2) = -0.103$ at $2\text{ GeV}$; **no $\bar{C}_q$ evaluated** | `2208.01441` computed only the forward trace operators $x_{1,3}, y_{1,3}$ and deferred twist-4 $\bar{C}_q$ to future work. We independently re-derive their 4-loop coefficients by pole recursion, prove the operator identity holds at **all $t$**, combine with 4-loop $N=2$ DGLAP and modern lattice/dispersive/PDF inputs, and compute $\bar{C}_q(t,2\text{ GeV})$ and Breit-frame profiles. |
| **Hackett, Pefkou, Shanahan (`2310.08484`)** | $0 \le -t \le 2\text{ GeV}^2$, $\mu=2\text{ GeV}$ | $N_f=2+1$ lattice ($a=0.091\text{ fm}, m_\pi=169\text{ MeV}$) | $\bar{C}_i(t)$ **not constrained**; omitted in Breit-frame densities (Footnote 3) | **Directly completed**: Using our exact all-$t$ identity on their $(A_i, J_i, D_i)$ fits + dispersive $G_\sigma(t)$, we extract $\bar{C}_q(t,2\text{ GeV})$, its slope $-0.440(152)\text{ GeV}^{-2}$, and show that restoring $\bar{C}_i(t)$ shrinks $r_q^{\text{mass}}$ by $\sim 0.10\text{ fm}$, flips $U_q/M$ from $0.51\text{–}0.57$ to $0.36\text{–}0.41$, makes $p_q^{\text{full}}(r)>0$ throughout the physical proton bulk ($r < 1.82\text{ fm}$), and cancels $78\%$ of gluon radial pressure. |
| **Bollweg et al. (`2601.13070`)** | $t=0$ only; $\mu=2\text{ GeV}$ | $N_f=2+1$ gradient-flow lattice (2-loop matching) | Charmonia only: $\eta_c$ $\bar{C}_c=-0.068(4)$, $J/\psi$ $\bar{C}_c=+0.176(87)$; **no proton** | First direct continuum lattice $\bar{C}(0)$ for charmonia; we provide the complementary continuum physical-mass lattice-input determination for the **proton** at $t=0$ ($-0.1746(120)$ via the 4-loop $\overline{\text{MS}}$ trace identity) and the first $\overline{\text{MS}}$ QCD determination at low spacelike $t<0$. |
| **CLAS12 Collaboration (`2602.22128`)** | Near-threshold $J/\psi$ photoproduction | GPD & holographic-QCD fits | $\bar{C}_g(t)$ **omitted** as poorly constrained by lattice QCD | Explicitly restates $\bar{C}_g(t)$ as open while noting its size could be large; our low-$Q^2$ determination provides the missing $\overline{\text{MS}}$ benchmark ($\bar{C}_g(t) = -\bar{C}_q(t) \approx \frac{+0.1647}{(1+Q^2/0.868^2)^2}$). |
| **Özdem (`2611.30124`)** | $1 \le Q^2 \le 3\text{ GeV}^2$, $\mu=1\text{ GeV}$ | 3pt QCD sum rules (LO + condensates; NLO failed for $\bar{c}$) | **Positive** $\bar{c}_q = +0.0237(208)$ [$1.0\text{ GeV}^2$] to $+0.0124(61)$ [$3.0\text{ GeV}^2$]; cannot reach $Q^2<1$ | Opposite in sign to $\overline{\text{MS}}$ trace-anomaly QCD; our exact scheme-conversion identity explains why omitting the $\overline{\text{MS}}$ quark trace anomaly ($c_\Theta \approx -0.226$) flips the sign of $\bar{C}_q$, and our result covers the entire low-$Q^2$ region $0 \le Q^2 \le 2\text{ GeV}^2$ at $\mu=2\text{ GeV}$. |
| **Asmaee & Azizi (`2612.31128`)** | $1 \le Q^2 \le 10\text{ GeV}^2$ ($p$-pole to $t=0$), $\mu=1\text{ GeV}$ | LO valence-only LCSR | **Positive** $\bar{c}^{u+d}(0) = +0.085$; predicts *outward* gluon force (virial $+0.240\text{ GeV}$) & $W_q = -0.080\text{ GeV}$ | Opposite in sign to full $\overline{\text{MS}}$ QCD: we establish $W_q = +0.154\text{ GeV}$ (repulsive quark pressure) and an **inward confining** gluon-on-quark force (virial $-0.462\text{ GeV}$). |
| **Tan & Lu (`2610.38505`)** | $0 \le -t \lesssim 2\text{ GeV}^2$ | Light-front spectator model | $\bar{C}_g(0) = -0.050(9) \implies \bar{C}_q(0) = +0.050(9)$ | Model estimate with wrong sign relative to $N_f=3$ $\overline{\text{MS}}$ QCD ($\bar{C}_g(0) = +0.1665(45)$), explicitly noting no lattice determination existed. |
| **This work** | $t=0$ and $0 \le -t \le 2\text{ GeV}^2$, $\mu=2\text{ GeV}$ (and $\mu\to\infty$) | Exact all-$t$ operator identity, **4-loop (N$^3$LO)** $N_f=3$ $\overline{\text{MS}}$ | **Forward**: $-0.1746(120)$ (cont. latt. inputs), $-0.1665(45)$ (CT18+$\sigma$ env.); **Slope**: $-0.432(127)\text{ GeV}^{-2}$ (hybrid), $-0.401(75)\text{ GeV}^{-2}$ ($\mu\to\infty$ disp.); **Dipole ($Q^2\le 1$)**: $\frac{-0.1647}{(1+Q^2/0.868^2)^2}$ | First exact all-$t$ operator proof & 4-loop RG evolution, first continuum physical-mass lattice-input proton $\bar{C}_q(0)$, first $\overline{\text{MS}}$ QCD low-$Q^2$ profile $\bar{C}_q(t,2\text{ GeV})$ & slope/radius, and quantitative Breit-frame density/force assessment. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-037 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
