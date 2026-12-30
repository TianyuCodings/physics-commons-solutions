# PC-1777: Gauge-invariant next-to-leading-order thermal production rate of supersymmetric axinos

# Gauge-Invariant Next-to-Leading-Order Thermal Production Rate of Supersymmetric Axinos (PC-001777)

## Result

Consider an $\mathcal{N}=1$ supersymmetric QCD plasma with gauge group $SU(N_c)$ and $N_f$ massless Dirac quark flavors ($2N_f$ chiral multiplets in $\mathbf{N}_c \oplus \bar{\mathbf{N}}_c$; $C_A = N_c$, $C_F = \frac{N_c^2 - 1}{2 N_c}$, $T_F = \frac{1}{2}$, $d_A = N_c^2 - 1$; MSSM benchmark $N_c = 3, N_f = 6$) in a KSVZ-type Peccei–Quinn model at temperature $T$ satisfying $m_q, m_{\tilde{q}}, m_{\tilde{g}} \ll T \ll M_{\rm PQ}$ and weak coupling $g_s(T) \ll 1$.

In the supersymmetry-preserving dimensional-reduction scheme ($\overline{\rm DR}$) at renormalization scale $\bar{\mu} \sim 2\pi T$, the leading supersymmetric color-anomaly operator with fixed Wilson coefficient $c_{\rm PQ} \equiv \frac{\alpha_s(\bar{\mu})}{8\pi f_a} = \frac{g_s^2(\bar{\mu})}{32\pi^2 f_a}$ ($f_a \equiv f_{\rm PQ}/N_{\rm DW}$) gives the 4-component Majorana axino interaction Lagrangian
$$\mathcal{L}_{\tilde{a}} = c_{\rm PQ}\!\left[ i\,\bar{\tilde{a}}\,\frac{[\gamma^\mu, \gamma^\nu]}{2}\gamma_5\,\tilde{g}^a G^a_{\mu\nu} - 2\,\bar{\tilde{a}}\,\tilde{g}^a D^a \right], \qquad D^a = -g_s \sum_{f=1}^{N_f} \left(\tilde{q}_{Lf}^\dagger T^a \tilde{q}_{Lf} - \tilde{q}_{Rf}^\dagger T^a \tilde{q}_{Rf}\right).$$

The leading-order (LO) thermal masses in pure $\mathcal{N}=1$ SQCD are
$$m_D^2 = g_s^2 T^2\!\left(\frac{C_A}{2} + N_f T_F\right) = \frac{1}{2} g_s^2 T^2 (N_c + N_f), \qquad m_{\tilde{q}}^2 = \frac{1}{2} g_s^2 C_F T^2 = \frac{N_c^2 - 1}{4 N_c} g_s^2 T^2, \qquad m_{\infty,g}^2 = m_{\infty,\tilde{g}}^2 = \frac{1}{2} m_D^2.$$

### Weak-Coupling Order and Complete NLO Correction

In the freeze-in limit of negligible axino occupation ($f_{\tilde{a}} \ll n_F$), the gauge-invariant strict LO thermal production rate per unit volume per unit time is $\gamma_{\tilde{a}}^{\rm LO} = \mathcal{O}(c_{\rm PQ}^2 g_s^2 T^6 \ln(1/g_s)) = \mathcal{O}(g_s^6 \ln(1/g_s)\, T^6 / f_a^2)$.

1. **Order of the first correction beyond strict LO:** The first correction beyond gauge-invariant strict LO enters at **relative $\mathcal{O}(g_s)$**, i.e.,
   $$\delta\gamma_{\tilde{a}}^{\rm NLO} = \mathcal{O}\!\left(c_{\rm PQ}^2 g_s^3 T^6\right) = \mathcal{O}\!\left(\frac{g_s^7 T^6}{f_a^2}\right),$$
   with **no** $\mathcal{O}(g_s \ln(1/g_s))$ term and **no** renormalization-scale ($\bar{\mu}$) or $\overline{\rm DR}/\overline{\rm MS}$ scheme dependence at this order (running of $g_s(\bar{\mu})$ and scheme conversion enter only at NNLO, relative $\mathcal{O}(g_s^2)$).

2. **Differential hard-axino production rate ($k \gtrsim T$, spin-averaged):** The complete $\mathcal{O}(g_s)$ correction is momentum-independent and arises purely from the soft-gluon adjoint light-cone force–force correlator in three-dimensional electrostatic SQCD (3D Yang–Mills + adjoint $A_0$ of mass $m_D$ + $2 N_f$ complex fundamental squarks of mass $m_{\tilde{q}}$):
   $$\delta\Gamma_{\tilde{a}}^{\rm NLO}(k) = \frac{2\, d_A c_{\rm PQ}^2 g_s^2 T^2}{\pi}\left[ C_A m_D\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi} + (2 N_f T_F) m_{\tilde{q}}\,\frac{1 + 2\ln\!\left(\frac{m_D}{2 m_{\tilde{q}}}\right)}{4\pi} \right],$$
   equivalently, substituting $c_{\rm PQ} = g_s^2 / (32\pi^2 f_a)$,
   $$\delta\Gamma_{\tilde{a}}^{\rm NLO}(k) = \frac{d_A g_s^6 T^2}{512 \pi^5 f_a^2}\left[ C_A m_D\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi} + (2 N_f T_F) m_{\tilde{q}}\,\frac{1 + 2\ln\!\left(\frac{m_D}{2 m_{\tilde{q}}}\right)}{4\pi} \right].$$

3. **Volume-integrated thermal production rate per unit volume per unit time ($\gamma_{\tilde{a}} = 2 \int \frac{d^3 k}{(2\pi)^3} n_F(k)\Gamma_{\tilde{a}}(k)$):**
   $$\gamma_{\tilde{a}}^{\rm LO + NLO} = \frac{d_A\, c_{\rm PQ}^2\, T^6}{2\pi^3}\, F_{\rm SQCD}^{\rm LO + NLO}(g_s) = \frac{d_A\, g_s^4\, T^6}{2048\pi^7 f_a^2}\, F_{\rm SQCD}^{\rm LO + NLO}(g_s),$$
   where
   $$F_{\rm SQCD}^{\rm LO + NLO}(g_s) = 3\zeta(3)\, g_s^2 \left[ c_{\rm log}(N_c, N_f)\,\ln\!\left(\frac{k_{\rm LO}(N_c, N_f)}{g_s}\right) + \delta_{\rm NLO}(N_c, N_f)\, g_s + \mathcal{O}(g_s^2) \right],$$
   with
   $$c_{\rm log}(N_c, N_f) = C_A + 2 N_f T_F = N_c + N_f,$$
   $$k_{\rm LO}(N_c, N_f) = \sqrt{\frac{2}{N_c + N_f}}\exp\!\left[\frac{1}{2}\left(c_{\rm gauge} + \frac{N_f}{N_c + N_f}\, c_{\rm matter}\right)\right],$$
   $$c_{\rm gauge} = 1.597931(6), \qquad c_{\rm matter} = 0.578109(2),$$
   and the closed-form strict NLO $\mathcal{O}(g_s)$ coefficient
   $$\delta_{\rm NLO}(N_c, N_f) = 2\left[ C_A\sqrt{\frac{C_A + 2 N_f T_F}{2}}\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi} + (2 N_f T_F)\sqrt{\frac{C_F}{2}}\,\frac{1 + 2\ln\!\left(\sqrt{\frac{N_c(N_c + N_f)}{2(N_c^2 - 1)}}\right)}{4\pi} \right].$$
   Equivalently, written directly for $\delta\gamma_{\tilde{a}}^{\rm NLO}$:
   $$\delta\gamma_{\tilde{a}}^{\rm NLO} = \frac{3\zeta(3)\, d_A\, c_{\rm PQ}^2\, g_s^2 T^5}{\pi^3}\left[ C_A m_D\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi} + (2 N_f T_F) m_{\tilde{q}}\,\frac{1 + 2\ln\!\left(\frac{m_D}{2 m_{\tilde{q}}}\right)}{4\pi} \right].$$

4. **Explicit numerical values for MSSM SQCD ($N_c = 3, N_f = 6, d_A = 8, m_D = \frac{3}{\sqrt{2}} g_s T, m_{\tilde{q}} = \sqrt{\frac{2}{3}} g_s T, \frac{m_D}{2 m_{\tilde{q}}} = \frac{3\sqrt{3}}{4}$):**
   $$\gamma_{\tilde{a}}^{\rm LO + NLO}\Big|_{\rm MSSM} = \frac{g_s^4 T^6}{256\pi^7 f_a^2} \cdot 3\zeta(3) g_s^2 \left[ 9\ln\!\left(\frac{1.27078}{g_s}\right) + 10.51512\, g_s + \mathcal{O}(g_s^2) \right],$$
   where the strict NLO coefficient decomposes into
   $$\delta_3^{\rm NLO} = \underbrace{9.327446}_{\text{soft gluon/ghost/}A_0\;(88.7\%)} + \underbrace{1.187672}_{\text{soft squarks}\;(11.3\%)} = 10.515118.$$
   Because $\delta_3^{\rm NLO} > 0$ is large, the bracket $9\ln(1.27078/g_s) + 10.51512\, g_s$ reaches a strictly positive minimum of $+12.5570$ at $g_s = 0.8559$ (removing the strict-LO negative-rate pathology at $g_s > 1.271$). At weak coupling ($g_s = 0.05, 0.10, 0.20$), $\delta\gamma_{\tilde{a}}^{\rm NLO}/\gamma_{\tilde{a}}^{\rm LO} = +1.8\%, +4.6\%, +12.6\%$; at physical MSSM reheating couplings ($g_3 \approx 0.72$ at $T = 10^{16}\text{ GeV}$ to $g_3 \approx 0.90$ at $T = 10^8\text{ GeV}$), the $\mathcal{O}(g_s)$ correction exceeds $+148\%$ to $+308\%$, indicating that strict weak-coupling perturbation theory already receives $\mathcal{O}(1)$ soft-sector corrections even near the GUT scale.

   **Table of strict LO and strict NLO coefficients across $\mathcal{N}=1$ SUSY gauge plasmas** (with $2 N_f T_F$ denoting the sum of chiral-multiplet Dynkin indices; $SU(2)$ MSSM included as an immediate corollary for $SU(2)_L$ gravitino/Goldstino gauge production via the Strumia/Rychkov equivalence):

| Theory | $k_{\rm LO}$ | $c_{\rm log}$ | $\delta_{\rm gluon}$ | $\delta_{\rm squark}$ | $\delta_{\rm NLO}$ | $\delta_{\rm tuned}^{\mathcal{O}(g)}$ | $\delta_{\rm NLO}/\delta_{\rm tuned}^{\mathcal{O}(g)}$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| MSSM $SU(3)$ ($N_c=3, N_f=6$) | $1.2708$ | $9.0$ | $9.3274$ | $1.1877$ | $10.5151$ | $3.5521$ | $2.960$ |
| SQCD ($N_c=3, N_f=5$) | $1.3317$ | $8.0$ | $8.7940$ | $0.9132$ | $9.7072$ | $2.9769$ | $3.261$ |
| SQCD ($N_c=3, N_f=3$) | $1.4832$ | $6.0$ | $7.6158$ | $0.4358$ | $8.0516$ | $1.9335$ | $4.164$ |
| Pure $\mathcal{N}=1$ SYM ($N_c=3, N_f=0$) | $1.8153$ | $3.0$ | $5.3852$ | $0.0000$ | $5.3852$ | $0.6836$ | $7.878$ |
| MSSM $SU(2)$ ($N_c=2$, 14 doublets) | $1.3123$ | $9.0$ | $6.2183$ | $1.4317$ | $7.6500$ | $3.5521$ | $2.154$ |

   If non-degenerate squark thermal masses $m_{\tilde{q}_s}$ are present (e.g., from Yukawa or electroweak couplings), the squark term generalizes immediately to $\sum_{s=1}^{2N_f} T_F\, m_{\tilde{q}_s}\frac{1 + 2\ln(m_D/(2m_{\tilde{q}_s}))}{4\pi}$.

## Claim

full solution

## Which open part

This solves the entire open problem posed in Physics Commons **PC-001777** (`PC-1777`), originating from Baer, Choi, Kim & Roszkowski (`arXiv:1407.0017`) and remaining open after both the non-SUSY axion NLO analyses of Bouzoud & Ghiglieri (`arXiv:2404.06113`) and Bouzoud, Ghiglieri, Laine & Sakoda (`arXiv:2601.08221`) and the LO-only MSSM AutoTherm study of Bouzoud, Ghiglieri & Jackson (`arXiv:2609.20937`). Specifically, we:

1. Determine the weak-coupling order of the first correction beyond strict gauge-invariant LO ($\mathcal{O}(g_s)$ relative to LO, i.e., $\mathcal{O}(c_{\rm PQ}^2 g_s^3 T^6)$ at fixed $c_{\rm PQ}(\bar{\mu})$ in $\overline{\rm DR}$).
2. Prove exhaustively that every non-eikonal momentum region and supersymmetric channel (collinear, semi-collinear, soft gluino, soft squark pair in the $D$-term, $G$-$D$ cross-correlator, subleading soft-gluon kinematics/statistics/hard thermal masses, plasmon/plasmino $1\to 2$ decays, and soft axinos $k \lesssim g_s T$) enters only at $\mathcal{O}(g_s^2)$ or higher.
3. Derive in closed form the complete one-loop 3D SQCD soft collision kernel $\delta\mathcal{C}^{\rm SQCD}(q_\perp)$ and its second moment $\delta\hat{q}_{\rm adj}^{\rm SQCD}(q_\perp^*)$ (including both 3D Yang–Mills/$A_0$ loops and $2N_f$ fundamental squark loops), with explicit cancellation of the covariant gauge parameter ($\xi, \xi^2$) in arbitrary dimension $d = 3 - 2\epsilon$ and explicit cancellation of both the logarithmic $\ln q_\perp^*$ and linear $q_\perp^*$ soft–hard separation dependence against the full hard $2\to 2$ SQCD Boltzmann rate.
4. Provide closed-form and verified numerical expressions for both $\delta\Gamma_{\tilde{a}}^{\rm NLO}(k)$ and $\gamma_{\tilde{a}}^{\rm LO + NLO}$ for arbitrary $(N_c, N_f)$ and MSSM SQCD, together with an analytic comparison against the $\mathcal{O}(g_s)$ artifact of the AutoTherm tuned scheme (`2609.20937`) and against Strumia's gauge-dependent resummation (`1003.5847`).

## Derivation

We separate clearly what is **proved mathematically** from standard **thermal EFT inputs** taken from established literature.

### 1. Effective Operator, Renormalization Scheme, and Thermal Masses

In a KSVZ-type supersymmetric Peccei–Quinn model below the heavy PQ multiplet threshold ($T \ll M_{\rm PQ}$) and above all light quark and superpartner masses ($T \gg m_q, m_{\tilde{q}}, m_{\tilde{g}}$), integrating out the heavy colored PQ supermultiplets yields the leading supersymmetric color-anomaly superpotential operator (Strumia `1003.5847`, eq. 1):
$$\mathcal{L}_{\rm eff} = -\frac{\sqrt{2}\,\alpha_s(\bar{\mu})}{8\pi f_a}\int d^2\theta\, A\, W^{a\alpha} W^a_\alpha + \text{h.c.},$$
whose axino component in 4-component Majorana notation is
$$\mathcal{L}_{\tilde{a}} = c_{\rm PQ}(\bar{\mu})\left[ i\,\bar{\tilde{a}}\,\frac{[\gamma^\mu, \gamma^\nu]}{2}\gamma_5\,\tilde{g}^a G^a_{\mu\nu} - 2\,\bar{\tilde{a}}\,\tilde{g}^a D^a \right], \qquad c_{\rm PQ}(\bar{\mu}) \equiv \frac{\alpha_s(\bar{\mu})}{8\pi f_a} = \frac{g_s^2(\bar{\mu})}{32\pi^2 f_a},$$
with auxiliary field $D^a = -g_s \sum_{f=1}^{N_f} (\tilde{q}_{Lf}^\dagger T^a \tilde{q}_{Lf} - \tilde{q}_{Rf}^\dagger T^a \tilde{q}_{Rf})$ after eliminating $D^a$ via its equation of motion.

**Renormalization scheme ($\overline{\rm DR}$ at $\bar{\mu} \sim 2\pi T$):** We hold $c_{\rm PQ}(\bar{\mu})$ fixed in $\overline{\rm DR}$. Both scale shifts $\bar{\mu} \to \bar{\mu}'$ (governed by $g_s^2(\bar{\mu}') = g_s^2(\bar{\mu})[1 - \frac{3C_A - 2N_f T_F}{8\pi^2} g_s^2 \ln(\bar{\mu}'/\bar{\mu}) + \mathcal{O}(g_s^4)]$) and scheme conversion to $\overline{\rm MS}$ ($\alpha_s^{\overline{\rm DR}} = \alpha_s^{\overline{\rm MS}}[1 + \frac{C_A}{12\pi}\alpha_s + \mathcal{O}(\alpha_s^2)]$) shift $\gamma_{\tilde{a}}$ only at relative $\mathcal{O}(g_s^2)$ (NNLO). Hence the relative $\mathcal{O}(g_s)$ NLO correction derived below is completely $\bar{\mu}$-independent and identical in $\overline{\rm DR}$ and $\overline{\rm MS}$.

**LO thermal masses in pure $\mathcal{N}=1$ SQCD** (verified against Comelli & Espinosa `hep-ph/9606438` and Caron-Huot `0808.0155`):
- Debye screening mass:
  $$m_D^2 = g_s^2 T^2\left[\frac{1}{3} C_A\text{ (gluon)} + \frac{1}{6} C_A\text{ (gluino)} + \frac{2}{3} N_f T_F\text{ (}2N_f\text{ complex squarks)} + \frac{1}{3} N_f T_F\text{ (}N_f\text{ Dirac quarks)}\right] = \frac{1}{2} g_s^2 T^2 (C_A + 2 N_f T_F).$$
- Fundamental squark thermal mass (all $2N_f$ complex squarks $\tilde{q}_{Lf}, \tilde{q}_{Rf}$ degenerate in pure SQCD):
  $$m_{\tilde{q}}^2 = g_s^2 C_F T^2\left[\frac{1}{4}\text{ (gluon)} + \frac{1}{12}\text{ (}D\text{-term quartic self-contraction)} + \frac{1}{6}\text{ (quark–gluino)}\right] = \frac{1}{2} g_s^2 C_F T^2.$$
- Asymptotic thermal masses of hard excitations ($p \gg g_s T$): by Caron-Huot's finite-$T$ supersymmetry theorem (`0808.0155`), $m_{\infty,g}^2 = m_{\infty,\tilde{g}}^2 = \frac{1}{2} m_D^2$ and $m_{\infty,q}^2 = m_{\infty,\tilde{q}}^2 = m_{\tilde{q}}^2 = \frac{1}{2} g_s^2 C_F T^2$ hold at both LO $\mathcal{O}(g_s^2 T^2)$ and NLO $\mathcal{O}(g_s^3 T^2)$.

### 2. Operator Identity Linking Soft-Gluon Axino Production to Adjoint $\hat{q}_{\rm adj}$

Let $\mathcal{L}_{\tilde{a}} = \bar{\tilde{a}} J_{\tilde{a}}$ with $J_{\tilde{a}} = c_{\rm PQ}[\Gamma^{\mu\nu} G^a_{\mu\nu} - 2 D^a]\tilde{g}^a$ and $\Gamma^{\mu\nu} \equiv i\frac{[\gamma^\mu, \gamma^\nu]}{2}\gamma_5$, $\bar{\Gamma}^{\alpha\beta} \equiv \gamma^0 (\Gamma^{\alpha\beta})^\dagger \gamma^0 = -\Gamma^{\alpha\beta}$. For an outgoing ultrarelativistic axino with null 4-momentum $K^\mu = k v^\mu$, $v^\mu = (1, 0, 0, 1)$, in the freeze-in regime $f_{\tilde{a}} \ll n_F(k)$, the spin-averaged differential production rate $\Gamma_{\tilde{a}}(k)$ (defined by $\dot{f}_{\tilde{a}} = \Gamma_{\tilde{a}}(k)[n_F(k) - f_{\tilde{a}}]$ and $\gamma_{\tilde{a}} = 2\int\frac{d^3 k}{(2\pi)^3} n_F(k)\Gamma_{\tilde{a}}(k)$) is given by the Kubo/Weldon Wightman correlator
$$\Gamma_{\tilde{a}}(k)\, n_F(k) = \frac{1}{4k}\int d^4 x\, e^{i K\cdot x}\, \text{Tr}\!\left[\slashed{K}\,\langle \bar{J}_{\tilde{a}}(0)\, J_{\tilde{a}}(x) \rangle_{\rm bath}\right],$$
where the trace contracts the spinor indices of $J_{\tilde{a}}(x)\bar{J}_{\tilde{a}}(0)$ with $\slashed{K} = \sum_{s=\pm 1/2} u(K,s)\bar{u}(K,s)$ and the factor $\frac{1}{4k} = \frac{1}{2}\cdot\frac{1}{2k}$ accounts for spin averaging over the two Majorana helicities and relativistic flux normalization.

Consider a hard on-shell gluino ($P = K - Q \approx K$, $k \gtrsim T$) propagating through soft background gauge fields ($Q \sim g_s T \ll k$). In the eikonal approximation, the hard gluino Wightman propagator dressed by the soft gauge field is
$$\langle \bar{\tilde{g}}^b_\beta(0)\, \tilde{g}^a_\alpha(x) \rangle_{\rm eikonal} = U_{\rm adj}^{ab}(x, 0)\int \frac{d^4 P}{(2\pi)^4} e^{-i P\cdot x} (\slashed{P})_{\alpha\beta}\, 2\pi\delta(P^2)\theta(p^0) n_F(p^0),$$
where $U_{\rm adj}^{ab}(x,0) = \mathcal{P}\exp\!\left(i g_s \int_0^x dy_\mu A^{\rm adj,\mu}(y)\right)$ is the adjoint Wilson line along the lightlike trajectory.

**Proved Dirac trace identity (verified in `verify.py` Module 1):** For $K^\mu = k v^\mu$ ($v^2 = 0$) and any real antisymmetric tensors $G^a_{\mu\nu}, G^b_{\alpha\beta}$,
$$\text{Tr}\!\left[\slashed{K}\, \Gamma^{\mu\nu}\, \slashed{K}\, \bar{\Gamma}^{\alpha\beta}\right] G^a_{\mu\nu} G^b_{\alpha\beta} = +32\, k^2 \sum_{i=x,y} (v^\mu G^a_{\mu i})(v^\alpha G^b_{\alpha i}).$$
Setting $P = K - Q$, $2\pi\delta((K-Q)^2) = \frac{2\pi}{2k}\delta(q^0 - q^z) + \mathcal{O}(Q/k)$ and $n_F(k - q^0) = n_F(k) + \mathcal{O}(q^0/T)$, the $d^4 Q$ integral collapses $x^\mu$ onto the light ray $x^\mu = v^\mu t$ ($\mathbf{x}_\perp = \mathbf{0}$, $x^z = x^0 = t$):
$$\int \frac{d^4 Q}{(2\pi)^4} e^{i Q\cdot x} \frac{2\pi}{2k}\delta(q^0 - q^z) = \frac{1}{2k}\delta(x^0 - x^z)\delta^{(2)}(\mathbf{x}_\perp).$$
Combining all numerical prefactors ($\frac{32 k^2}{4k \cdot 2k} = 4$) yields the gauge-invariant soft-sector representation
$$\Gamma_{\tilde{a}}^{\rm soft}(k) = 4\, c_{\rm PQ}^2 \int_{-\infty}^\infty dt\, \left\langle (v^\mu G^a_{\mu i})(v t)\, U_{\rm adj}^{ab}(v t, 0)\, (v^\nu G^b_{\nu i})(0) \right\rangle.$$

Now recall the gauge-invariant light-cone Wilson loop $W_R(\mathbf{x}_\perp) = \frac{1}{d_R}\text{Tr}_R\langle U_R(L,0;\mathbf{x}_\perp) U_R^\dagger(L,0;\mathbf{0}_\perp)\rangle = \exp[-L\int \frac{d^2 q_\perp}{(2\pi)^2}(1 - e^{i\mathbf{q}_\perp\cdot\mathbf{x}_\perp})\mathcal{C}_R(q_\perp)]$ defining the transverse collision kernel $\mathcal{C}_R(q_\perp)$ and momentum broadening parameter $\hat{q}_R = \int \frac{d^2 q_\perp}{(2\pi)^2} q_\perp^2 \mathcal{C}_R(q_\perp) = -\frac{1}{L}\nabla_{\mathbf{x}_\perp}^2 \ln W_R(\mathbf{x}_\perp)\big|_{\mathbf{x}_\perp=0}$. By the non-Abelian Mandelstam identity $\partial_{x_\perp^i} U_R(L,0;\mathbf{x}_\perp) = i g_s \int_0^L dt\, U_R(L,t) [v^\mu G_{\mu i}(v t)] U_R(t,0)$ (with endpoint links canceling at $L\to\infty$), differentiating $-\nabla_{\mathbf{x}_\perp}^2 \ln W_R(\mathbf{x}_\perp)\big|_{\mathbf{x}_\perp=0}$ yields the non-perturbative operator identity
$$\hat{q}_R = \frac{g_s^2 C_R}{d_A}\int_{-\infty}^\infty dt\, \left\langle (v^\mu G^a_{\mu i})(v t)\, U_{\rm adj}^{ab}(v t, 0)\, (v^\nu G^b_{\nu i})(0) \right\rangle.$$
Setting $R = \text{adj}$ ($C_R = C_A$) directly establishes
$$\Gamma_{\tilde{a}}^{\rm soft}(k) = \frac{4\, c_{\rm PQ}^2\, d_A}{g_s^2 C_A}\,\hat{q}_{\rm adj}^{\rm soft} = \frac{g_s^2\, d_A}{256\pi^4 C_A f_a^2}\,\hat{q}_{\rm adj}^{\rm soft}.$$
*(Cross-check at LO:* Inserting $\hat{q}_{\rm adj}^{\rm LO,soft}(q_\perp^*) = \frac{g_s^2 T C_A m_D^2}{2\pi}\ln(q_\perp^*/m_D)$ gives $\Gamma_{\tilde{a}}^{\rm LO,soft}(k; q_\perp^*) = \frac{c_{\rm PQ}^2 d_A T m_D^2}{\pi}\ln((q_\perp^*)^2/m_D^2)$, matching both Brandenburg–Steffen `hep-ph/0405158` eq. (3.26) and Bouzoud–Ghiglieri–Jackson `2609.20937` eq. (2.20) with unit coefficient.)

**Standard EFT input (Caron-Huot light-cone Euclideanization, `0811.1603` Sec. II.C):** Because all field operators on the light ray $x^\mu = v^\mu t$ lie at lightlike separation and retarded/KMS analyticity holds in the upper half $q^0$-plane along $q^0 = q^z$, the soft contribution ($q_\perp \lesssim q_\perp^*$ with $m_D \ll q_\perp^* \ll T$) to the light-cone Wilson loop $W_R(\mathbf{x}_\perp)$ — and therefore to $\mathcal{C}_R^{\rm soft}(q_\perp)$ and $\hat{q}_{\rm adj}^{\rm soft}(q_\perp^*)$ — Euclideanizes at both LO and NLO $\mathcal{O}(g_s)$ to the three-dimensional static Matsubara zero-mode effective theory (**3D SQCD**), with light-cone gauge connection $A_{\rm LC} = A_z + i A_0$ along the $z$-axis and Euclidean coupling $g_E^2 = g_s^2 T$. (We also verified directly that in a 1-loop Feynman expansion of $I_F = \int dz \langle F^{a,+i}(z) U_{\rm adj}^{ab}(z,0) F^{b,+i}(0)\rangle$, the UV-divergent $\langle A_+ A_+\rangle\langle A_i A_i\rangle$ contractions cancel identically as $+1 - 1 - 1 + 1 = 0$.)

### 3. Exhaustive Proof That No Other Momentum Region or Channel Contributes at $\mathcal{O}(g_s)$

We examine every other momentum region and supersymmetric channel in $\mathcal{N}=1$ SQCD (extending the non-SUSY axion proof of Bouzoud, Ghiglieri, Laine & Sakoda `2601.08221` App. C.2 to include gluinos, squarks, and the $D$-term):

1. **Subleading terms inside the LO soft-gluon diagram:** Expanding the statistical factor $1 + n_B(q^0) - n_F(k - q^0) = \frac{T}{q^0} + (\frac{1}{2} - n_F(k)) + \mathcal{O}(q^0/T)$, the vertex $(2k - q^0)^2 = 4k^2(1 - q^0/k + \dots)$, and the hard-gluino mass-shifted dispersion $\delta((K-Q)^2 - m_{\infty,\tilde{g}}^2)$ yielding $q^z = q^0 + \Delta$ with $\Delta = \frac{q_\perp^2 + m_{\infty,\tilde{g}}^2}{2k} > 0$ and Jacobian $[2k(1 - (q^0 + \Delta)/k)]^{-1}$: because the HTL soft-gluon kernel $\frac{T}{q^0}(q^2 - q_0^2)[\rho_L(Q) - \frac{Q^2}{q^2}\rho_T(Q)]$ is strictly even in $q^0$ and depends on $q^2 = q_\perp^2 + q_z^2 = q_\perp^2 + q_0^2 + 2 q^0 \Delta + \Delta^2$, **every** relative $\mathcal{O}(g_s)$ correction (from $\frac{1}{2} - n_F(k)$, $-q^0/k$, $2 q^0 \Delta\,\partial/\partial q^2$, and the Jacobian $+q^0/k$) is strictly odd in $q^0$ and integrates to identically zero over the symmetric soft domain (verified numerically in `verify.py` Module 4–5: the residual scales as $g_s^{2.008}$).
2. **Hard $1 \to 2$ decays and pole–pole corners ($\tilde{g} \leftrightarrow g \tilde{a}$):** When both $g$ and $\tilde{g}$ are hard, $m_{\infty,g}^2 = m_{\infty,\tilde{g}}^2$ at both LO and NLO $\mathcal{O}(g_s)$ (`0808.0155`), forbidding $1\to 2$ decays. In the soft-boson / hard-gluino corner, kinematics requires $Q^2 \le m_{\infty,\tilde{g}}^2 \frac{|q^0|}{k + |q^0|} \sim g_s^3 T^2$. For the transverse HTL plasmon $g_T$, $Q_T^2(q) \ge \frac{1}{3} m_D^2 = \frac{2}{3} m_{\infty,\tilde{g}}^2$ for all $q > 0$, strictly forbidding the decay (verified in `verify.py` Module 5). The longitudinal HTL plasmon $g_L$ (and soft plasmino $\tilde{g}_-$ in the soft-gluino / hard-gluon corner) reaches $Q_L^2 \lesssim m_\infty^2 q/k$ only in the exponentially suppressed tail $q \gtrsim m_D\sqrt{\frac{1}{2}\ln(k/m_D)}$, where both $Q_L^2$ and its residue $Z_L \sim Q_L^2 / q$ are $\mathcal{O}(g_s)$-suppressed; inserting into eq. (A.1) of `2609.20937` gives $\mathcal{O}(c_{\rm PQ}^2 g_s^6 T^3)$ (relative $\mathcal{O}(g_s^4)$) for $g_L$ and relative $\mathcal{O}(g_s^5)$ for $\tilde{g}_-$.
3. **Soft gluino exchange ($P \sim g_s T$, hard on-shell gluon $Q \approx K$):** In eq. (A.1) of `2609.20937`, the statistical factor $1 + n_B(k - p^0) - n_F(p^0) = \mathcal{O}(1)$ lacks Bose enhancement, $\rho_\pm(P) \sim (g_s T)^{-1}$, and the dimension-5 derivative vertex supplies $[(k\pm p)^2 - q^2][2(q - (k\mp p))^2] \approx 2k(p^0\pm p)(p^0\mp p)^2 \sim k (g_s T)^3$. Integrating over $dp^0 dp \sim (g_s T)^2$ gives $\Gamma_{\tilde{a}}^{\rm soft\,\tilde{g}} \sim c_{\rm PQ}^2 g_s^4 T^3$, which is relative $\mathcal{O}(g_s^2)$ (**NNLO**). Equivalently, in the $2\to 2$ Boltzmann integrand, soft gluino exchange corresponds to the finite Yukawa-like term $C_{\rm Yukawa}\, t$ with $u = P_{\tilde{g}}^2 \to 0$ ($t \approx -s \sim T^2$ constant), whose soft region $p \lesssim p^*$ scales as $c_{\rm PQ}^2 g_s^2 (p^*)^2 T^2/k \sim c_{\rm PQ}^2 g_s^4 T^3$ at $p^* \sim g_s T$.
4. **Soft squarks in the supersymmetric $D$-term ($-2 c_{\rm PQ}\bar{\tilde{a}}\tilde{g}^a D^a$):**
   - *$\langle D^a U_{\rm adj}^{ab} D^b \rangle$ correlator:* By explicit Dirac trace (`verify.py` Module 1), $\text{Tr}[\slashed{K}(-2)\slashed{P}(-2)] = 16 K\cdot P = 8(P^2 - Q^2) = 8(m_{\infty,\tilde{g}}^2 + q_\perp^2) \sim g_s^2 T^2$, providing a helicity suppression of $g_s^2$ relative to the $G_{\mu\nu}$ trace $32 k^2$. Even with two soft squarks ($r \sim q \sim g_s T$), the 3D correlator $\tilde{G}_{DD}^{3D}(q_\perp) \sim g_s^2 T^2/(g_s T) = g_s T$ yields $\Gamma_{\tilde{a}}^{DD,\rm soft} \sim c_{\rm PQ}^2 (g_s^2 T^2/k^2)\int^{q^*} d^2 q_\perp\, g_s T \sim c_{\rm PQ}^2 g_s^5 T^3$ (relative $\mathcal{O}(g_s^3)$, **NNNLO**).
   - *$\langle G^a_{\mu\nu} U_{\rm adj}^{ab} D^b \rangle$ interference:* In pure $\mathcal{N}=1$ SQCD (degenerate $\tilde{q}_{Lf}, \tilde{q}_{Rf}$ at zero chemical potential), the discrete symmetry $\tilde{q}_{Lf} \leftrightarrow \tilde{q}_{Rf}$ (holding $A_\mu$ fixed) leaves the SQCD action, $G^a_{\mu\nu}$, and $U_{\rm adj}^{ab}$ even while sending $D^a \to -D^a$, forcing $\langle G^a_{\mu\nu} U_{\rm adj}^{ab} D^b \rangle \equiv 0$ identically to all orders. Moreover, its Abelian Dirac trace $\propto \epsilon^{\rho\mu\nu\sigma} K_\rho Q_\sigma G_{\mu\nu}$ vanishes identically by the Bianchi identity (`verify.py` Module 1).
   - *Soft squark attached to the hard gluino line ($\tilde{g} \to q \tilde{q}$):* No eikonal scalar Wilson-line coupling exists; the Yukawa vertex $\bar{q}\tilde{g}\tilde{q}$ has an extra helicity suppression $\mathcal{O}(Q/k) \sim g_s$ per vertex, pushing it to NNLO $\mathcal{O}(g_s^2)$.
5. **Collinear ($1+n \leftrightarrow 2+n$, LPM) and semi-collinear ($p_\perp \sim \sqrt{g_s}T, p_- \sim g_s T$) regions:** Just as shown for dimension-5 non-SUSY axions in `2601.08221` App. C.2 (and gravitons in `2609.20937`), the matrix elements squared for all SUSY QCD $s$-channel and $t$-channel scatterings in eq. (2.14) of `2609.20937` have mass dimension $+2$ ($s$, $t^2/s$, $t$). In the semi-collinear regime where an incoming boson (gluon or squark) has $r \sim p_- \sim g_s T$, Bose enhancement $n_B(r) \approx T/r$ gives $\int_{p_-}^{r^*} dr/r \sim 1$, $\int_0^{p^*} dp_- \sim g_s T$ gives one factor of $g_s$, and $s \sim t \sim u \sim g_s T^2$ gives a **second** factor of $g_s$, suppressing both collinear and semi-collinear regions to relative $\mathcal{O}(g_s^2)$ (**NNLO**).
6. **Hard $2\to 2$ scattering dressed by soft gluons:** Classical soft fields act as unitary color rotations $U_i U_i^\dagger = \mathbb{1}$ on hard color-singlet axino production, canceling at $\mathcal{O}(g_s)$, while hard thermal mass insertions enter at $\mathcal{O}(m_\infty^2/T^2) = \mathcal{O}(g_s^2)$.
7. **Soft/ultrasoft axinos ($k \lesssim g_s T$) in the integrated rate $\gamma_{\tilde{a}}$:** Because axinos are fermions, $n_F(k) \le \frac{1}{2}$ (no Bose enhancement as $k \to 0$). The phase-space volume $\int_0^{g_s T} k^2 dk\, n_F(k) \sim g_s^3 T^3$ suppresses any $\mathcal{O}(c_{\rm PQ}^2 g_s^2 T^3)$ soft-axino rate to $\mathcal{O}(c_{\rm PQ}^2 g_s^5 T^6)$ (relative $\mathcal{O}(g_s^3)$, **NNNLO**; even an $\mathcal{O}(1/k)$ enhancement would remain NNLO $\mathcal{O}(g_s^2)$).

Consequently, the soft-gluon adjoint light-cone correlator in 3D SQCD — matched smoothly to the hard $2\to 2$ SQCD rate at $q_\perp = q_\perp^*$ — captures **100%** of the strict NLO $\mathcal{O}(g_s)$ thermal axino production rate.

### 4. One-Loop 3D SQCD Calculation of $\delta\mathcal{C}^{\rm SQCD}(q_\perp)$, Covariant Gauge Invariance, and $\delta\hat{q}_{\rm adj}^{\rm SQCD}$

The dimensionally reduced three-dimensional Euclidean effective Lagrangian for the static ($n=0$ Matsubara) bosonic modes of $\mathcal{N}=1$ SQCD (gluons $A_i^a$, electrostatic adjoint scalar $A_0^a$, and $2N_f$ complex fundamental squarks $\tilde{q}_s$, $s = 1,\dots,2N_f$) is
$$\mathcal{L}_{\rm 3D\,SQCD} = \frac{1}{4} F_{ij}^a F_{ij}^a + \frac{1}{2} (D_i A_0)^a (D_i A_0)^a + \frac{1}{2} m_D^2 A_0^a A_0^a + \sum_{s=1}^{2N_f} \left[ (D_i \tilde{q}_s)^\dagger (D_i \tilde{q}_s) + m_{\tilde{q}}^2 \tilde{q}_s^\dagger \tilde{q}_s + g_E^2 \tilde{q}_s^\dagger (A_0^a T^a)^2 \tilde{q}_s \right] + \mathcal{L}_{\rm gf + ghost} + \mathcal{L}_{\rm quartic},$$
with $g_E^2 = g_s^2 T$. (The quartic squark $D$-term potential $\mathcal{L}_{\rm quartic} \sim g_E^2 (\tilde{q}^\dagger T^a \tilde{q})^2$ enters $\mathcal{C}(q_\perp)$ only at two loops, i.e., NNLO $\mathcal{O}(g_s^2)$, through $\mathcal{O}(g_s^3 T^2)$ shifts to $m_{\tilde{q}}^2$. All fermions—quarks and gluinos—have Matsubara frequencies $(2n+1)\pi T$ and are completely integrated out into $m_D^2$ and $m_{\tilde{q}}^2$.)

In general covariant gauge, the 3D spatial gluon propagator is $D_{ij}^{ab}(\mathbf{p}) = \delta^{ab}\left(\frac{\delta_{ij}}{p^2} - \xi \frac{p_i p_j}{p^4}\right)$ and the $A_0$ propagator is $D_{00}^{ab}(\mathbf{p}) = \frac{\delta^{ab}}{p^2 + m_D^2}$. At one loop in 3D SQCD, the NLO transverse collision kernel splits cleanly into the pure-EQCD gauge/ghost/$A_0$ part (Caron-Huot `0811.1603`) plus the new fundamental squark self-energy insertions on the $A_0$ and $A_z$ propagators (squarks do not couple directly to the light-cone Wilson line):
$$\delta\mathcal{C}^{\rm SQCD}(q_\perp) = \delta\mathcal{C}^{\rm EQCD}_{\rm gluon}(q_\perp; m_D) + \delta\mathcal{C}_{\rm squark}(q_\perp; m_D, m_{\tilde{q}}).$$

**1. Pure-EQCD gauge/ghost/$A_0$ contribution and covariant gauge invariance:**
In arbitrary dimension $d = 3 - 2\epsilon$, the gauge-parameter ($\xi$ and $\xi^2$) terms across the gluon self-energy diagram (b), vertex/Wilson-line diagram (c), and multi-gluon diagrams (d)–(g) of Caron-Huot (`0811.1603`) decompose into three independent master sectors:
- *Massive $m_D$-dependent $\xi^1$ sector:* $(1 - 2 + 1)\,\xi \int \frac{d^d p}{(2\pi)^d} \frac{1}{p^4[(\mathbf{p}-\mathbf{q})^2 + m_D^2]} \equiv 0$.
- *Massless $\xi^1$ sector:* $(-1 + 2 - 1)\, B(2,1;d) + (-2 + 2)\, T_2(2,1;d) \equiv 0$.
- *Massless $\xi^2$ sector:* $(\frac{1}{2} - 1 + \frac{1}{2})\, T_2(2,2;d) \equiv 0$.

Every $\xi$ and $\xi^2$ piece cancels identically in arbitrary $d = 3 - 2\epsilon$ (verified in `verify.py` Module 2 to $< 10^{-15}$), leaving the gauge-invariant EQCD result (`0811.1603` eq. 2.13):
$$\frac{\delta\mathcal{C}^{\rm EQCD}_{\rm gluon}(q_\perp)}{g_s^4 T^2 C_R C_A} = \frac{7}{32 q_\perp^3} + \frac{m_D}{4\pi(q_\perp^2 + m_D^2)}\!\left(\frac{3}{q_\perp^2 + 4m_D^2} - \frac{2}{q_\perp^2 + m_D^2} - \frac{1}{q_\perp^2}\right) + \frac{-m_D - 2\frac{q_\perp^2 - m_D^2}{q_\perp}\tan^{-1}\!\frac{q_\perp}{m_D}}{4\pi(q_\perp^2 + m_D^2)^2} + \frac{m_D - \frac{q_\perp^2 + 4m_D^2}{2 q_\perp}\tan^{-1}\!\frac{q_\perp}{2 m_D}}{8\pi q_\perp^4} - \frac{\tan^{-1}\!\frac{q_\perp}{m_D}}{2\pi q_\perp(q_\perp^2 + m_D^2)} + \frac{\tan^{-1}\!\frac{q_\perp}{2 m_D}}{2\pi q_\perp^3}.$$

**2. Fundamental squark loops in 3D SQCD:**
Each complex fundamental squark $\tilde{q}_s$ ($s = 1,\dots,2N_f$, corresponding to $4N_f$ real scalar degrees of freedom per color component with color trace $\text{Tr}(T^a T^b) = T_F\delta^{ab}$) contributes two one-loop self-energy diagrams:
- *$A_0$ squark tadpole:* From $g_E^2 A_0^a A_0^b \tilde{q}_s^\dagger \frac{1}{2}\{T^a, T^b\} \tilde{q}_s$, contracting $\langle \tilde{q}_{s,i} \tilde{q}_{s,j}^\dagger \rangle = \delta_{ij}\int \frac{d^3 p}{(2\pi)^3} \frac{1}{p^2 + m_{\tilde{q}}^2} = -\frac{m_{\tilde{q}}}{4\pi}\delta_{ij}$ in dimensional regularization gives
  $$\Delta\Pi_{00}^{\tilde{q}, ab} = 2 N_f \cdot g_E^2 \text{Tr}(\{T^a, T^b\})\!\left(-\frac{m_{\tilde{q}}}{4\pi}\right) = -(4 N_f T_F)\,\frac{g_E^2 m_{\tilde{q}}}{4\pi}\,\delta^{ab}.$$
  Because $\mathcal{C}_{\rm LO}(q_\perp) = g_s^2 T C_R [G_{zz}(q_\perp) - G_{00}(q_\perp)]$, inserting $-\delta G_{00} = +\frac{\Delta\Pi_{00}^{\tilde{q}}}{(q_\perp^2 + m_D^2)^2}$ gives
  $$\delta\mathcal{C}_{\rm squark}^{(00)}(q_\perp) = -g_s^4 T^2 C_R (4 N_f T_F)\,\frac{m_{\tilde{q}}}{4\pi(q_\perp^2 + m_D^2)^2}.$$
- *Spatial gluon $A_z$ squark tadpole + bubble:*
  $$\Pi_{ij}^{\tilde{q}, ab}(\mathbf{q}) = (2 N_f T_F)\, g_E^2 \delta^{ab} \int \frac{d^d p}{(2\pi)^d}\left[\frac{2\delta_{ij}}{p^2 + m_{\tilde{q}}^2} - \frac{(2p + q)_i (2p + q)_j}{(p^2 + m_{\tilde{q}}^2)[(\mathbf{p}+\mathbf{q})^2 + m_{\tilde{q}}^2]}\right].$$
  Introducing Feynman parameter $x \in [0,1]$ and $\Delta(x) = m_{\tilde{q}}^2 + x(1-x)q^2$, contracting with $q_i$ yields a total derivative $-\frac{1}{4\pi}\int_0^1 dx\,\frac{d}{dx}[(1-2x)\sqrt{\Delta(x)}] = +\frac{m_{\tilde{q}}}{2\pi}$, which cancels the tadpole $-\frac{m_{\tilde{q}}}{2\pi}$ identically, proving the Ward identity $q_i \Pi_{ij}^{\tilde{q}}(\mathbf{q}) \equiv 0$ (verified in `verify.py` Module 2). Thus the squark loop is strictly transverse, $\Pi_{ij}^{\tilde{q}}(\mathbf{q}) = (\delta_{ij} - \frac{q_i q_j}{q^2})\Pi_T^{\tilde{q}}(q)$, so all covariant gauge-parameter insertions $\xi \frac{q_i q_j}{q^4}$ vanish identically! Setting $\mathbf{q} = (\mathbf{q}_\perp, 0)$ (so $q_z = 0$), evaluating the Feynman-parameter integral $\int_0^1 dx\,\sqrt{m_{\tilde{q}}^2 + x(1-x)q_\perp^2} = \frac{m_{\tilde{q}}}{2} + \frac{q_\perp^2 + 4m_{\tilde{q}}^2}{4 q_\perp}\tan^{-1}\!\left(\frac{q_\perp}{2m_{\tilde{q}}}\right)$ gives
  $$\delta\mathcal{C}_{\rm squark}^{(zz)}(q_\perp) = +g_s^4 T^2 C_R (4 N_f T_F)\,\frac{m_{\tilde{q}} - \frac{q_\perp^2 + 4m_{\tilde{q}}^2}{2 q_\perp}\tan^{-1}\!\left(\frac{q_\perp}{2 m_{\tilde{q}}}\right)}{8\pi q_\perp^4}.$$

**3. Closed-form second moment $\delta\hat{q}_{\rm soft}^{\rm SQCD}(q_\perp^*)$:**
Integrating $\int_0^{q_\perp^*} \frac{q_\perp dq_\perp}{2\pi} q_\perp^2\,\delta\mathcal{C}^{\rm SQCD}(q_\perp)$ for $q_\perp^* \gg m_D, m_{\tilde{q}}$ (dropping $\mathcal{O}(m^2/q_\perp^*)$):
- Pure-EQCD gluon part (Caron-Huot `0811.1603`, verified numerically to $5.4\times 10^{-13}$ in `verify.py` Module 3):
  $$\delta\hat{q}_{\rm gluon}(q_\perp^*) = \frac{g_s^4 T^2 C_R C_A}{2\pi}\left[-\frac{q_\perp^*}{16} + m_D\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi}\right].$$
- Fundamental squark part (evaluating each piece analytically and verifying numerically to $8.0\times 10^{-14}$ in `verify.py` Module 3):
  - $A_0$ tadpole: $\frac{g_s^4 T^2 C_R (2 N_f T_F)}{2\pi}\left[-\frac{m_{\tilde{q}}}{2\pi}\ln\!\frac{q_\perp^*}{m_D} + \frac{m_{\tilde{q}}}{4\pi}\right]$.
  - $A_z$ bubble (substituting $x = q_\perp/(2 m_{\tilde{q}})$ and using $\int_0^X \frac{dx}{x}[1 - \frac{x^2+1}{x}\tan^{-1}x] = -\frac{\pi}{2} X + 2\ln X + \mathcal{O}(1/X)$): $\frac{g_s^4 T^2 C_R (2 N_f T_F)}{2\pi}\left[-\frac{q_\perp^*}{16} + \frac{m_{\tilde{q}}}{2\pi}\ln\!\frac{q_\perp^*}{2 m_{\tilde{q}}}\right]$.
  - **Cancellation of $\mathcal{O}(g_s \ln q_\perp^*)$:** The logarithmic cutoff divergences cancel identically between the $A_0$ squark tadpole and the $A_z$ squark bubble, leaving $\ln\!\left(\frac{m_D}{2 m_{\tilde{q}}}\right)$:
  $$\delta\hat{q}_{\rm soft}^{\rm SQCD}(q_\perp^*) = \frac{g_s^4 T^2 C_R}{2\pi}\left\{ -\frac{C_A + 2 N_f T_F}{16}\, q_\perp^* + C_A m_D\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi} + (2 N_f T_F) m_{\tilde{q}}\,\frac{1 + 2\ln\!\left(\frac{m_D}{2 m_{\tilde{q}}}\right)}{4\pi} \right\}.$$

**Limiting cross-checks (all verified in `verify.py` Module 3):**
- *Decouple squarks ($2N_f T_F \to 0$):* Recovers Caron-Huot's pure-gluon EQCD result (`0811.1603`) and the non-SUSY hard-axion NLO rate of `2404.06113` eq. (A.29) and `2601.08221` eq. (C.17).
- *$\mathcal{N}=4$ SYM limit ($2N_f T_F \to 3 C_A$ for 6 real adjoint scalars, $m_{\tilde{q}} \to m_S = m_D/\sqrt{2}$):* Yields $-\frac{C_A}{4} q_\perp^* + C_A m_D\frac{3\pi^2+10-4\ln 2}{16\pi} + C_A m_S\frac{3(1-\ln 2)}{4\pi}$, reproducing Ghiglieri & Kim (`1809.01349` eq. 4.2) to machine precision ($2.8\times 10^{-17}$).
- *Abelian $\mathcal{N}=1$ SQED limit ($C_A = 0$):* Unlike non-SUSY QED (where $\mathcal{O}(g)$ NLO vanishes identically), soft charged scalars generate a nonzero positive $\mathcal{O}(g)$ NLO correction proportional to $(1 - \ln 2)/(4\pi) = 0.024419$ for $N_f=1$.
- *Universal positivity:* For all $N_c \ge 2$ and $N_f \ge 1$, $\frac{m_D}{2 m_{\tilde{q}}} = \sqrt{\frac{N_c(N_c+N_f)}{2(N_c^2-1)}} > \frac{1}{\sqrt{2}}$, so $1 + 2\ln\frac{m_D}{2 m_{\tilde{q}}} > 1 - \ln 2 \approx 0.3069 > 0$.

Multiplying $\delta\hat{q}_{\rm adj}^{\rm soft}(q_\perp^*)$ by $\frac{4 c_{\rm PQ}^2 d_A}{g_s^2 C_A}$ gives the complete soft NLO axino rate:
$$\delta\Gamma_{\tilde{a}}^{\rm soft, NLO}(k; q_\perp^*) = \frac{2\, c_{\rm PQ}^2 d_A g_s^2 T^2}{\pi}\left[ -\frac{C_A + 2 N_f T_F}{16}\, q_\perp^* + C_A m_D\,\frac{3\pi^2 + 10 - 4\ln 2}{16\pi} + (2 N_f T_F) m_{\tilde{q}}\,\frac{1 + 2\ln\!\left(\frac{m_D}{2 m_{\tilde{q}}}\right)}{4\pi} \right].$$

### 5. Hard $2\to 2$ SQCD Rate and Cancellation of Both $\ln q_\perp^*$ and Linear $q_\perp^*$

Using the Strumia / Rychkov equivalence (`1003.5847`; `2609.20937` Sec. 2.1, eqs. 2.14–2.16), the complete tree-level $2\to 2$ SQCD axino rate (summing all 10 SUSY QCD channels with the supersymmetric $D$-term, where $D$-term restoration yields $|\mathcal{M}_{\tilde{q}\tilde{g}\to\tilde{q}\tilde{a}}|^2 \propto t + 2s + \frac{2s^2}{t} = \frac{s^2+u^2}{t}$ and $|\mathcal{M}_{\tilde{q}\bar{\tilde{q}}\to\tilde{g}\tilde{a}}|^2 \propto s + 2t + \frac{2t^2}{s} = \frac{t^2+u^2}{s}$) splits into an IR-finite piece and a $t$-channel Coulomb-sensitive piece with coefficient $C_{\rm gauge} = g_s^2 d_A (C_A + 2 N_f T_F)$ and $C_{\rm matter} = g_s^2 d_A (2 N_f T_F)$:
$$\Gamma_{\tilde{a}}^{t,\rm hard}(k; q_\perp > q_\perp^*) = -\frac{c_{\rm PQ}^2\, C_{\rm gauge}}{8\pi^3 k^2}\iint_{q_\perp > q_\perp^*} dq_0\, dq\, \frac{n_F(k - q_0)}{n_F(k)} \left\{ c_0(k;q_0,q)\,[I_0^F + I_0^B] + c_2(k;q_0,q)\,[I_2^F + I_2^B] \right\},$$
where after azimuthal averaging over $\varphi$,
$$c_2 = \frac{t}{4 q^4}\left[3(2k - q_0)^2 - q^2\right], \qquad c_0 = \frac{t}{4 q^2}\left[3 q^2 - (2k - q_0)^2\right], \qquad t = q_0^2 - q^2 = -q_\perp^2 + \mathcal{O}(q^3/k),$$
and the $p_1 \in [q_+, \infty)$ integrals evaluate in closed form for bosons ($\sigma = +1$) and fermions ($\sigma = -1$) as
$$I_0^\sigma(q_0, q) = n_B(q_0)\Delta_1^\sigma, \qquad I_2^\sigma(q_0, q) = n_B(q_0)\left[q^2\Delta_1^\sigma + 4q\Delta_2^\sigma + 8\Delta_3^\sigma\right], \qquad \Delta_m^\sigma \equiv \sigma\left[\text{Li}_m(\sigma e^{q_-/T}) - \text{Li}_m(\sigma e^{-q_+/T})\right].$$

**Soft expansion ($q, |q_0| \ll T, k$) and cancellation of both $\ln q_\perp^*$ and linear $q_\perp^*$:**
1. *Leading $\mathcal{O}(1/q^2)$ (hard $p_1 \sim T$):* $I_2^F + I_2^B \to \frac{2\pi^2}{3} T^3 + \frac{4\pi^2}{3} T^3 = 2\pi^2 T^3$, $c_2 \to \frac{3k^2 t}{q^4}$. Changing to $(q_\perp, x = q_0/q)$ with $dq_0\, dq = \frac{q_\perp dq_\perp dx}{1 - x^2}$ gives
   $$\left.\frac{\partial\Gamma_{\tilde{a}}^{\rm hard}}{\partial q_\perp^*}\right|_{\rm LO} = -\frac{c_{\rm PQ}^2 C_{\rm gauge} T^3}{8\pi^3 k^2}\cdot \frac{6\pi^2 k^2}{q_\perp^*}\int_{-1}^1 dx\,(1 - x^2) = -\frac{c_{\rm PQ}^2 C_{\rm gauge} T^3}{\pi\, q_\perp^*} = -\frac{2 c_{\rm PQ}^2 d_A T m_D^2}{\pi\, q_\perp^*},$$
   canceling $+\frac{2 c_{\rm PQ}^2 d_A T m_D^2}{\pi q_\perp^*}$ from $\Gamma_{\tilde{a}}^{\rm LO,soft}(q_\perp^*)$ identically.
2. *Next-to-leading $\mathcal{O}(1/q)$ (soft bosonic $p_1 \sim q \ll T$, receiving contributions from BOTH soft gluons with weight $C_A$ and soft squarks with weight $2 N_f T_F$):* Expanding $\text{Li}_{1,2,3}(e^{-a})$ at small $a_1 = (q-q_0)/(2T)$ and $a_2 = (q+q_0)/(2T)$ gives
   $$I_2^B(q_0, q) = \frac{4\pi^2}{3} T^3 + T^2 q\left[-2 + x\ln\!\frac{1+x}{1-x}\right] + \mathcal{O}(q^2 T), \qquad I_0^B(q_0, q) = \frac{T^2}{q x}\ln\!\frac{1+x}{1-x} + \mathcal{O}(T),$$
   while fermionic $I_{0,2}^F$ have no $\mathcal{O}(1/q)$ or $\mathcal{O}(q)$ soft-boson piece (Pauli exclusion). Combining $c_2 I_2^{B,\rm sub}$ and $c_0 I_0^B$ (with $c_0 \to -\frac{k^2 t}{q^2}$) yields
   $$\int_{-1}^1 dx\,\sqrt{1-x^2}\left\{3\!\left[-2 + x\ln\!\frac{1+x}{1-x}\right] - \frac{1}{x}\ln\!\frac{1+x}{1-x}\right\} = (-2\pi) + (-\pi^2 + 2\pi) = -\pi^2.$$
   Hence the hard rate differentiated with respect to the lower cutoff $q_\perp^*$ acquires a positive linear term
   $$\left.\frac{\partial\Gamma_{\tilde{a}}^{\rm hard}}{\partial q_\perp^*}\right|_{\rm NLO} = +\frac{c_{\rm PQ}^2 C_{\rm gauge} T^2}{8\pi^3}\cdot \pi^2 = +\frac{c_{\rm PQ}^2 d_A g_s^2 (C_A + 2 N_f T_F) T^2}{8\pi}.$$
   Comparing with the soft 3D SQCD linear term
   $$\frac{\partial\,\delta\Gamma_{\tilde{a}}^{\rm soft, NLO}}{\partial q_\perp^*} = -\frac{2 c_{\rm PQ}^2 d_A g_s^2 T^2}{\pi}\cdot\frac{C_A + 2 N_f T_F}{16} = -\frac{c_{\rm PQ}^2 d_A g_s^2 (C_A + 2 N_f T_F) T^2}{8\pi},$$
   the sum cancels identically:
   $$\frac{\partial}{\partial q_\perp^*}\!\left(\Gamma_{\tilde{a}}^{\rm hard}(k; q_\perp^*) + \Gamma_{\tilde{a}}^{\rm soft, LO + NLO}(k; q_\perp^*)\right) = 0 + \mathcal{O}(g_s^2).$$
   This cancellation is also verified directly by numerical integration of the unsubtracted hard $2\to 2$ SQCD integrand at $k/T = 2.0, 3.0, 5.0$ in `verify.py` Module 6 to $< 2\times 10^{-8}$.

### 6. Integration Over Axino Momentum and Strict LO + NLO Formula

Because $\delta\Gamma_{\tilde{a}}^{\rm NLO}$ is independent of $k$ for all hard momenta $k \gtrsim T$ (and the soft region $k \lesssim g_s T$ is $\mathcal{O}(g_s^3)$ suppressed), integrating against $2\int \frac{d^3 k}{(2\pi)^3} n_F(k) = \frac{3\zeta(3) T^3}{2\pi^2}$ yields the closed-form NLO volume-integrated rate $\delta\gamma_{\tilde{a}}^{\rm NLO}$ and $\delta_{\rm NLO}(N_c, N_f)$ reported in **Result**.

Evaluating the subtracted hard $2\to 2$ integrals ($K_{\rm subtr} = -128.563132$, $K_{F1} = 2.826641$, $K_{F2} = 20.334697$, $K_{F3} = 20.816843$, including the analytic asymptotic tail of the subtraction term on $q_0 \in (-\infty, -L)$) produces the universal strict-LO constants $c_{\rm gauge} = 1.597931$ and $c_{\rm matter} = 0.578109$, reproducing all published strict-LO values (`2609.20937` Table 1 and `hep-ph/0405158` Erratum) to 4 significant digits.

## Verification

All analytic derivations, identities, cancellations, limiting cases, and numerical tables are independently verified by `verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`, no network access). Specifically, `verify.py` checks:

1. **Polylogarithm accuracy:** Machine-precision vectorized $\text{Li}_3(x)$ on $[-1, 1]$ verified against closed forms and adaptive quadrature to $< 10^{-12}$.
2. **Module 1 (Dirac/Majorana traces & $D$-term suppression):** Explicitly constructs $4\times 4$ Weyl-basis $\gamma^\mu, \gamma_5$ and verifies $\text{Tr}[\slashed{K}\Gamma^{\mu\nu}\slashed{K}\bar{\Gamma}^{\alpha\beta}]G_{\mu\nu}G_{\alpha\beta} = +32 k^2\sum_{i=x,y}(v^\mu G_{\mu i})^2$ ($< 4\times 10^{-12}$), the $D$-term helicity suppression $\text{Tr}[\slashed{K}(-2)\slashed{P}(-2)] = 8(P^2-Q^2)$, and Bianchi vanishing of the Abelian $G$-$D$ cross-trace ($5.55\times 10^{-16}$).
3. **Module 2 (Covariant gauge invariance in $d = 3 - 2\epsilon$):** Verifies cancellation of the massive $\xi^1$, massless $\xi^1$, and massless $\xi^2$ sectors across $d \in \{2.8, 2.98, 2.9998, 2.999998\}$ ($< 10^{-15}$), plus the 3D fundamental squark Ward identity $q_i \Pi_{ij}^{\tilde{q}}(\mathbf{q}) = 0$ and closed-form $\Pi_T^{\tilde{q}}(q)$ ($< 10^{-13}$).
4. **Module 3 (3D SQCD integrals & limiting cases):** Numerically integrates both the pure-EQCD gluon kernel (`err = 5.38e-13`) and the fundamental squark kernel (`err = 7.95e-14`) against closed-form formulas; verifies $\ln q_\perp^*$ cancellation between the $A_0$ tadpole and $A_z$ bubble; verifies the $\mathcal{N}=4$ SYM limit against Ghiglieri & Kim (`1809.01349` eq. 4.2, `err = 2.78e-17`), the non-SUSY QCD limit, the Abelian SQED limit, and strict positivity of $1 + 2\ln(m_D/(2m_{\tilde{q}}))$ for all $N_c \in [2..10], N_f \in [1..12]$.
5. **Modules 4 & 5 (Completeness checks):** Verifies Process H and Process J $D$-term identities, confirms numerically that hidden subleading shifts in the soft-gluon diagram (statistics + vertex + $m_{\infty,\tilde{g}}^2$ dispersion shift) vanish at $\mathcal{O}(g_s)$ and scale as $g_s^{2.0083}$, and verifies that the HTL transverse plasmon pole satisfies $Q_T^2(q) \ge m_D^2/3 > m_\infty^2 \omega_T/(k+\omega_T)$ everywhere.
6. **Module 6 (Soft–hard cutoff cancellation):** Verifies both analytically ($I_2 + I_0 = -2\pi + (-\pi^2+2\pi) = -\pi^2 \implies \text{hard } +\frac{1}{8\pi} + \text{soft } (-\frac{1}{8\pi}) = 0$) and by direct sharp-$q_\perp^*$ numerical integration of the unsubtracted hard $2\to 2$ SQCD integrand at $k/T = 2.0, 3.0, 5.0$ (errors $2.5\times 10^{-9}\text{--}1.5\times 10^{-8}$).
7. **Module 7 (Strict-LO constants & literature benchmarks):** Checks 3D Gauss–Legendre grid convergence (`max rel diff = 3.86e-6`) and reproduces `2609.20937` top Yukawa (`1.2860`, `1.2709`, `1.3010`), MSSM strict-LO $k_1=1.266, k_2=1.312, k_3=1.271$, and Brandenburg–Steffen Erratum (`-1.379`, `1.647`, `0.4336`, `1.211`).
8. **Module 8 (NLO results, AutoTherm tuned comparison & tables):** Verifies numerically the analytic $\mathcal{O}(g_s)$ tuned-minus-strict slope at $k/T = 3$ and prints Tables 1–3.

Actual execution output of `python3 /workspace/submission/PC-001777/verify.py` (exit code 0, runtime 38.90 s):

```text
==========================================================================
PC-001777 Verification Suite: Gauge-Invariant NLO Thermal Axino Rate
==========================================================================
[PASS] Polylogarithm Li_3 verified to < 1e-12 on [-1, 1].

=== Module 1: Dirac / Majorana spinor traces & D-term helicity suppression ===
  [PASS] Tr[K/ Gamma^{mn} K/ GammaBar^{ab}] G_{mn} G_{ab} = +32 k^2 sum_i (v^m G_{mi})^2 (max err = 3.64e-12)
  [PASS] Eikonal prefactor: Gamma_a~(k) = 4 c_PQ^2 I_F = (4 c_PQ^2 d_A / (g_s^2 C_A)) qhat_adj.
  [PASS] D-term trace: Tr[K/ (-2) P/ (-2)] = 8(P^2 - Q^2) = -1.184000 (O(g_s^2 T^2) helicity suppression).
  [PASS] Abelian G-D interference trace vanishes by Bianchi identity (|tr_GD| = 5.55e-16).

=== Module 2: Exact covariant gauge-parameter (xi, xi^2) cancellation in d = 3 - 2 eps ===
  [PASS] Covariant gauge xi, xi^2 cancellation verified to < 1e-15 across d in [2.8, 3-2e-6].
  [PASS] 3D fundamental squark Ward identity q_i Pi^{sq}_{ij}(q) = 0 and closed-form Pi_T verified to < 1e-13.

=== Module 3: 3D SQCD NLO collision kernel, delta qhat, and limiting cases ===
  [PASS] 3D EQCD gluon int_0^inf [q^3 dC_g + 1/16] dq = 1.5545744028 vs analytic 1.5545744028 (err=5.38e-13)
  [PASS] 3D SQCD squark int_0^inf [2 q^3 dC_sq + 1/16] dq = 0.0989726421 vs analytic 0.0989726421 (err=7.95e-14)
  [PASS] Exact ln(q*) cancellation between squark A_0 tadpole (-m_sq/(2pi) ln(q*/m_D)) and A_z bubble (+m_sq/(2pi) ln(q*/(2m_sq))).
  [PASS] N=4 SYM limit reproduces Ghiglieri & Kim (1809.01349) eq. (4.2): -q*/4 and 3 m_S (1-ln 2)/(4pi) (err=2.78e-17).
  [PASS] Abelian SQED limit (C_A=0, N_f=1): nonzero scalar NLO coeff (1-ln 2)/(4pi) = 0.02441857 > 0.
  [PASS] Squark NLO coefficient 1 + 2 ln(m_D/(2 m_sq)) > 1 - ln 2 > 0 for all N_c in [2..10], N_f in [1..12].

=== Module 4 & 5: Thermal masses, D-term identities, q0-parity & HTL kinematics ===
  [PASS] D-term algebraic identities: t+2s+2s^2/t = (s^2+u^2)/t (Process H) and s+2t+2t^2/s = (t^2+u^2)/s (Process J).
  [PASS] Soft-gluon hidden shift (stats + vertex + m_inf^2 delta-fn): scales as g^2.0083 (O(g_s) vanishes identically!).
  [PASS] HTL transverse plasmon T satisfies Q_T^2(q) >= m_D^2/3 > m_inf^2 w_T/(k+w_T): strictly forbidden for hard decay.

=== Module 6: Exact ln(q_perp*) and linear q_perp* soft-hard cutoff cancellation ===
  [PASS] Analytic x-integral: I2_sub (-2pi) + I0_sub (-pi^2+2pi) = -pi^2 => hard +1/(8pi) + soft (-1/(8pi)) = 5.55e-17.
  [PASS] k/T=2.0: sharp-q* linear coeff = -0.03978875 vs -1/(8pi) = -0.03978874 (err=1.53e-08).
  [PASS] k/T=3.0: sharp-q* linear coeff = -0.03978874 vs -1/(8pi) = -0.03978874 (err=6.83e-09).
  [PASS] k/T=5.0: sharp-q* linear coeff = -0.03978874 vs -1/(8pi) = -0.03978874 (err=2.51e-09).

=== Module 7: High-precision strict-LO constants & literature cross-checks ===
  [PASS] Brandenburg-Steffen soft constant = -ln 3 + 2 ln 2 - 5/3 = -1.378985 (lit: -1.379).
  [PASS] 3D quadrature convergence (n=20->28): max rel diff = 3.86e-06.
         K_subtr = -128.563132, K_F1 = 2.826641, K_F2 = 20.334697, K_F3 = 20.816843
  [PASS] Top Yukawa coeff = 1.285986 (lit: 1.2860); 2*s = 1.270919 (1.2709), 2*(-2t) = 1.301053 (1.3010).
  [PASS] Universal strict-LO constants: c_gauge = 1.597931, c_matter = 0.578109
  [PASS] Brandenburg-Steffen Erratum (no D-term): exp(c_gauge)/3 = 1.6476 (1.647), 3/4*c_matter = 0.4336 (0.4336), k_3 = 1.2110 (1.211).
  [PASS] MSSM U(1)  strict-LO k_i = 1.265726 (2609.20937 Table 1: 1.266).
  [PASS] MSSM SU(2) strict-LO k_i = 1.312255 (2609.20937 Table 1: 1.312).
  [PASS] MSSM SU(3) strict-LO k_i = 1.270779 (2609.20937 Table 1: 1.271).

=== Module 8: Strict NLO O(g_s) results, AutoTherm tuned comparison & tables ===
  [PASS] Tuned - strict O(M) slope at k/T=3: m_D=0.01 -> 191.103, m_D=0.005 -> 190.650 (analytic = 189.469).

--- Table 2: MSSM SU(3) rate function F_3(g_3) (N_c=3, N_f=6) ---
   g_3 |     F3_LO |   dF3_NLO |    F3_NLO |   NLO/LO |  F3_tuned | F3_Strumia
  0.05 |    0.2625 |    0.0047 |    0.2673 |   +0.018 |    0.2547 |     0.2047
  0.10 |    0.8251 |    0.0379 |    0.8630 |   +0.046 |    0.8162 |     0.6802
  0.20 |    2.4005 |    0.3034 |    2.7039 |   +0.126 |    2.4795 |     2.1664
  0.30 |    4.2168 |    1.0238 |    5.2406 |   +0.243 |    4.5913 |     4.1447
  0.50 |    7.5684 |    4.7399 |   12.3084 |   +0.626 |    9.5243 |     8.9588
  0.72 |    9.5588 |   14.1533 |   23.7121 |   +1.481 |   15.4614 |    14.7963
  0.85 |    9.4300 |   23.2872 |   32.7172 |   +2.469 |   19.0931 |    18.2233
  1.00 |    7.7773 |   37.9193 |   45.6966 |   +4.876 |   23.3775 |    21.9722

ALL CHECKS PASSED SUCCESSFULLY in 38.90 s.
```

## Sources

All sources listed below were downloaded and inspected directly from their arXiv LaTeX or PDF sources:

1. H. Baer, K.-Y. Choi, J. E. Kim, and L. Roszkowski, *Dark matter production in the early Universe: beyond the thermal WIMP paradigm*, Phys. Rept. 555 (2015) 1–60, `arXiv:1407.0017`, <https://arxiv.org/abs/1407.0017>
2. A. Brandenburg and F. D. Steffen, *Axino Dark Matter from Thermal Production*, JCAP 08 (2004) 008 [Erratum: MPP-2009-22], `arXiv:hep-ph/0405158`, <https://arxiv.org/abs/hep-ph/0405158>
3. V. S. Rychkov and A. Strumia, *Thermal production of gravitinos*, Phys. Rev. D 75 (2007) 075011, `arXiv:hep-ph/0701104`, <https://arxiv.org/abs/hep-ph/0701104>
4. A. Strumia, *Thermal production of axino Dark Matter*, JHEP 06 (2010) 036, `arXiv:1003.5847`, <https://arxiv.org/abs/1003.5847>
5. D. Comelli and J. R. Espinosa, *Bosonic Thermal Masses in Supersymmetry*, Phys. Rev. D 55 (1997) 6253, `arXiv:hep-ph/9606438`, <https://arxiv.org/abs/hep-ph/9606438>
6. S. Caron-Huot and G. D. Moore, *Heavy quark diffusion in QCD and $\mathcal{N}=4$ SYM at next-to-leading order*, JHEP 02 (2008) 081, `arXiv:0801.2173`, <https://arxiv.org/abs/0801.2173>
7. S. Caron-Huot, *On Supersymmetry at Finite Temperature*, Phys. Rev. D 79 (2009) 125002, `arXiv:0808.0155`, <https://arxiv.org/abs/0808.0155>
8. S. Caron-Huot, *$O(g)$ Plasma Effects in Jet Quenching*, Phys. Rev. D 79 (2009) 065039, `arXiv:0811.1603`, <https://arxiv.org/abs/0811.1603>
9. J. Ghiglieri, J. Hong, A. Kurkela, E. Lu, G. D. Moore, and D. Teaney, *Next-to-Leading Order Thermal Photon Production in a Weakly Coupled Quark-Gluon Plasma*, JHEP 05 (2013) 010, `arXiv:1302.5970`, <https://arxiv.org/abs/1302.5970>
10. J. Ghiglieri, G. D. Moore, and D. Teaney, *QCD Shear Viscosity at (almost) NLO*, JHEP 03 (2018) 179, `arXiv:1802.09535`, <https://arxiv.org/abs/1802.09535>
11. J. Ghiglieri and H. Kim, *Transverse momentum broadening and collinear radiation at NLO in the $\mathcal{N}=4$ SYM plasma*, JHEP 12 (2018) 049, `arXiv:1809.01349`, <https://arxiv.org/abs/1809.01349>
12. K. Bouzoud and J. Ghiglieri, *Thermal axion production at hard and soft momenta*, JHEP (2024), `arXiv:2404.06113`, <https://arxiv.org/abs/2404.06113>
13. K. Bouzoud, J. Ghiglieri, M. Laine, and G. S. S. Sakoda, *Energy and momentum dependence of the soft-axion interaction rate*, `arXiv:2601.08221`, <https://arxiv.org/abs/2601.08221>
14. K. Bouzoud, J. Ghiglieri, and G. Jackson, *Automated Thermal Field Theory rates for cosmology*, `arXiv:2609.20936`, <https://arxiv.org/abs/2609.20936>
15. K. Bouzoud, J. Ghiglieri, and G. Jackson, *Thermal gravitino and axino rate from AutoTherm*, `arXiv:2609.20937`, <https://arxiv.org/abs/2609.20937>

## Comparison with known results

**Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` (GitHub API and web search for `PC-1777`, `PC-001777`, and `axino`) confirmed **0 earlier submissions**.

**Comparison with the published record (through December 2026):**

1. **Brandenburg & Steffen (2004 + 2009 Erratum, `hep-ph/0405158`):** Computed only gauge-invariant strict LO and omitted the supersymmetric $D$-term, obtaining $F_3^{\rm BS,err} = 27\zeta(3)g_3^2\ln(1.211/g_3)$ (with $c_{\rm gauge}$ matching $\exp(c_{\rm gauge})/3 = 1.6476$ vs $1.647$, and $0.75\,c_{\rm matter} = 0.4336$ vs $0.4336$, both reproduced here). No NLO correction was computed.
2. **Strumia (2010, `1003.5847`):** Restored the $D$-term and applied the Feynman-gauge one-loop spectral resummation of Rychkov & Strumia (`hep-ph/0701104`), quoting the fit $F_3^{\rm Strumia}(g_3) \approx 20 g_3^2 \ln(3/g_3)$. As later proved in `2404.06113` and `2609.20937` App. A, this scheme breaks gauge invariance and contains a non-integrable Linde-scale pole at $q \approx 3 g_3^2 T/16$ in MSSM $SU(3)$; at weak coupling ($g_3 \le 0.2$), its leading-log coefficient ($20$) also fails to match the strict-LO value $27\zeta(3) \approx 32.456$.
3. **Bouzoud & Ghiglieri (2024, `2404.06113`) & Bouzoud, Ghiglieri, Laine & Sakoda (2026, `2601.08221`):** Established the complete gauge-invariant $\mathcal{O}(g_s)$ NLO rate for **non-supersymmetric** hard axions in QCD (`2601.08221` eq. C.17), where only pure-EQCD gluon loops contribute and no gluinos, squarks, or $D$-term exist. Our result reduces identically to theirs when squarks are decoupled ($2N_f T_F \to 0$) and $m_D$ is replaced by the non-SUSY Debye mass.
4. **Bouzoud, Ghiglieri & Jackson (September 2026, `2609.20937` — best published axino/gravitino result):** Computed **only LO** in three gauge-invariant LO-equivalent schemes: strict LO ($F_3^{\rm strict} = 27\zeta(3)g_3^2\ln(1.271/g_3)$, reproduced here as $k_3 = 1.270779$), subtracted, and tuned ($F_3^{\rm tuned,fit} = 3\zeta(3)g_3^2[8.345\ln(1.446/g_3) + 3.405\,g_3]$). They did **not** compute the strict NLO $\mathcal{O}(g_s)$ correction.
5. **What is genuinely new here:**
   - First complete, gauge-invariant **strict NLO $\mathcal{O}(g_s)$** calculation of the thermal supersymmetric axino production rate in $\mathcal{N}=1$ SQCD for general $(N_c, N_f)$ and MSSM ($N_c = 3, N_f = 6$), including both the enhanced soft-gluon/$A_0$ sector ($\delta_{\rm gluon} = 9.3274$) and the newly computed 3D fundamental squark loops ($\delta_{\rm squark} = 1.1877$, 11.3% of the total NLO shift $\delta_3^{\rm NLO} = 10.5151$).
   - Exhaustive demonstration that all supersymmetric non-eikonal channels (gluino exchange, $D$-term squark pair and $G$-$D$ cross-term, collinear/semi-collinear radiation, plasmon/plasmino decays, and soft-axino phase space) are $\mathcal{O}(g_s^2)$ or higher, with explicit proof of covariant gauge-parameter ($\xi, \xi^2$) cancellation in $d = 3 - 2\epsilon$ and explicit analytic and numerical cancellation of both $\ln q_\perp^*$ and linear $q_\perp^*$ cutoff dependence.
   - Analytic evaluation of the $\mathcal{O}(g_s)$ artifact induced by the AutoTherm tuned scheme of `2609.20937`:
     $$\delta_3^{\rm tuned,\,\mathcal{O}(g)} = \frac{3(8+\pi^2)}{64\pi}\,\frac{e^{1/3}}{2}\,(C_A + 2 N_f T_F)\frac{m_D}{g_s T} = 3.552139 \quad (\text{MSSM } SU(3)),$$
     revealing that the true gauge-invariant strict NLO $\mathcal{O}(g_s)$ correction ($\delta_3^{\rm NLO} = 10.515118$) is **$2.96\times$ larger** than the tuned-scheme $\mathcal{O}(g_s)$ shift (and explaining quantitatively why the tuned-vs-strict spread in `2609.20937` underestimates the true $\mathcal{O}(g_s)$ perturbative correction: e.g., at $T = 10^{16}\text{ GeV}$ [$g_3 = 0.7204$], $F_3^{\rm strict} = 9.560$, $F_3^{\rm tuned} = 15.472$, while $F_3^{\rm strict\,LO + NLO} = 23.735$, signaling large higher-order $\mathcal{O}(g_s^2)$ and non-perturbative effects when $g_3 \gtrsim 0.5$).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-104 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
