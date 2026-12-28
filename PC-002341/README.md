# PC-2341: Analytical or semi-analytical evaluation of the tenth-order universal QED coefficient A_1^{(10)} of the lepton magnetic anomaly

## Result

We obtain **exact, formally proved closed-form analytic representations** for four previously unpublished gauge-invariant five-loop QED subsets/classes of $A_1^{(10)}$ (102 Feynman diagrams) and **deterministic 13–15 significant-digit dispersive evaluations** with documented error bounds (zero Monte Carlo, zero Padé approximation) for four additional complete gauge-invariant AHKN subsets (54 Feynman diagrams) — totaling **156 newly solved five-loop diagrams** across 6 complete AHKN subsets ($\mathrm{I(b)}, \mathrm{I(c)}, \mathrm{I(d)}, \mathrm{I(f)}, \mathrm{I(g)}, \mathrm{II(c)}$) and 2 complete Volkov sequential classes ($\mathrm{II(a_s)}, \mathrm{II(b_s)}$), superseding **393.1 A100 GPU-hours** of published Monte Carlo integration (`424.0` GPU-hours including the reproduced benchmark $\mathrm{I(a)}$).

### A. Exact Closed-Form Analytic Formulas (Weight $\le 7$ Alternating Euler Sums)

All boundary constants follow the canonical minimal alternating Euler-sum basis of Laporta (`arXiv:1704.06996`), defined via Remiddi–Vermaseren Harmonic Polylogarithms $H_{\vec{w}}(x)$ with weight letters $\{0, 1, -1\}$ ($f_0(t)=1/t$, $f_1(t)=1/(1-t)$, $f_{-1}(t)=1/(1+t)$):
- $\pi = 3.14159265358979323846264338327950288419716939937510\ldots$ ($\pi^2 = 9.86960440108935861883449099987615113531369940724079\ldots$)
- $\ln 2 = H_{-1}(1) = 0.69314718055994530941723212145817656807550013436025\ldots$
- $\zeta_n = \sum_{k=1}^{\infty} k^{-n}$:
  - $\zeta_3 = 1.20205690315959428539973816151144999076498629234049\ldots$
  - $\zeta_5 = 1.03692775514336992633136548645703416805708091950191\ldots$
  - $\zeta_7 = 1.00834927738192282683979754984979675959986356056523\ldots$
- $a_n = \mathrm{Li}_n\!\left(\tfrac{1}{2}\right) = \sum_{k=1}^{\infty} 2^{-k} k^{-n} = H_{0^{n-1},1}\!\left(\tfrac{1}{2}\right)$:
  - $a_4 = 0.51747906167389938633075816189886294562237747514137\ldots$
  - $a_5 = 0.50840057924226870745910884925858994131954112566482\ldots$
  - $a_6 = 0.50409539780398855069004650978887909520652228932667\ldots$
  - $a_7 = 0.50201456332470849456748929564070703628018815248978\ldots$
- $b_6 = H_{0,0,0,0,1,1}\!\left(\tfrac{1}{2}\right) = \sum_{k=2}^{\infty} \frac{H_{k-1}}{2^k k^5} = 0.00872300305759688842716483659524401217735149422052\ldots$
- $b_7 = H_{0,0,0,0,0,1,1}\!\left(\tfrac{1}{2}\right) = \sum_{k=2}^{\infty} \frac{H_{k-1}}{2^k k^6} = 0.00419657269536032569749301358674207826576205409314\ldots$
- $d_7 = H_{0,0,0,0,1,-1,-1}(1) = \frac{1}{48}\int_0^1 \frac{\ln^4 t\,\ln^2(1+t)}{1-t}\,dt = 0.00225005464395785167642779020453417592596920928060\ldots$

#### 1. Complete AHKN Set I(b) (9 diagrams: two $\Pi_2$ and one $\Pi_4$ in $M_2$; weight $\le 6$, 21 terms)
$$
\begin{aligned}
A_1^{(10)}[\mathrm{I(b)}] &= \frac{1500661}{72900} - \frac{146018}{32805}\pi^2 - \frac{431629}{24300}\zeta_3 + \frac{23285537}{107163000}\pi^4 + \frac{128}{405}\left(24 a_4 + \ln^4 2 - \pi^2\ln^2 2\right) \\
&\quad + \frac{42977}{720}\zeta_5 - \frac{10}{27}\pi^4\ln 2 - \frac{89}{45}\pi^2\zeta_3 - \frac{82}{567}\pi^6 - 52\zeta_3^2 + \frac{16}{135}\pi^4\ln^2 2 + \frac{32}{27}\pi^2\ln^4 2 \\
&\quad - \frac{512}{3}\left(b_6 - 2 a_6 - a_5\ln 2 + \zeta_5\ln 2 + \frac{1}{6}\zeta_3\ln^3 2 + \frac{1}{240}\ln^6 2 - \frac{1}{12}\pi^2\zeta_3\ln 2\right) \\
&= +0.00701037454233993410172569039605900318257426201821\ldots
\end{aligned}
$$
By exact ordering symmetry on the photon line, Volkov's two subclasses satisfy:
$$
A_1^{(10)}[\mathrm{I(b1)}] = \frac{2}{3} A_1^{(10)}[\mathrm{I(b)}] = +0.00467358302822662273\ldots, \qquad
A_1^{(10)}[\mathrm{I(b2)}] = \frac{1}{3} A_1^{(10)}[\mathrm{I(b)}] = +0.00233679151411331137\ldots
$$

#### 2. Complete AHKN Set I(c) (9 diagrams: two $\Pi_4$ in $M_2$; weight $\le 7$, 43 terms)
$$
\begin{aligned}
A_1^{(10)}[\mathrm{I(c)}] &= -\frac{7785401}{1814400} + \frac{45364}{8505}\pi^2 + \frac{179363}{6804}\zeta_3 - \frac{2610609083}{3000564000}\pi^4 + \frac{200}{729}\left(24 a_4 + \ln^4 2 - \pi^2\ln^2 2\right) \\
&\quad + \frac{1581901}{22680}\zeta_5 + \frac{11791}{34020}\pi^4\ln 2 - \frac{11864}{2835}\pi^2\zeta_3 - \frac{256}{243}\pi^2\ln^3 2 + \frac{256}{405}\ln^5 2 - \frac{2048}{27}a_5 \\
&\quad - \frac{108953}{714420}\pi^6 + \frac{13151}{378}\zeta_3^2 + \frac{1502}{1215}\pi^4\ln^2 2 + \frac{190}{567}\pi^2\ln^4 2 + \frac{848}{81}a_4\pi^2 \\
&\quad + \frac{2752}{189}\left(b_6 - 2 a_6 - a_5\ln 2 + \zeta_5\ln 2 + \frac{1}{6}\zeta_3\ln^3 2 + \frac{1}{240}\ln^6 2 - \frac{1}{12}\pi^2\zeta_3\ln 2\right) \\
&\quad + \frac{122725}{126}\zeta_7 - \frac{71}{189}\pi^6\ln 2 + \frac{2338}{9}\zeta_3^2\ln 2 - \frac{5609}{378}\pi^2\zeta_5 + \frac{26482}{63}\zeta_5\ln^2 2 - \frac{2111}{630}\pi^4\zeta_3 \\
&\quad - \frac{1676}{8505}\pi^4\ln^3 2 - \frac{5780}{189}\pi^2\zeta_3\ln^2 2 + \frac{412}{7}\zeta_3\ln^4 2 - \frac{2008}{945}\pi^2\ln^5 2 + \frac{8696}{6615}\ln^7 2 \\
&\quad + \frac{13984}{63}a_4\zeta_3 - \frac{21376}{63}a_5\ln^2 2 - \frac{53248}{63}a_6\ln 2 + \frac{21376}{63}b_6\ln 2 - \frac{10496}{21}a_7 + \frac{10496}{63}b_7 - \frac{10688}{63}d_7 \\
&= +0.02346683544465611746512458376369594869265586889924\ldots
\end{aligned}
$$

#### 3. Complete Gauge-Invariant Sequential Set $\mathrm{II(a_s)}$ (12 diagrams: three $\Pi_2$ on one photon line of $M_4$, Volkov $\mathrm{II(as1)+II(as2)+II(as3)}$; weight $\le 6$, 8 terms)
$$
\begin{aligned}
A_1^{(10)}[\mathrm{II(a_s)}] &= -\frac{4561}{3150} - \frac{92653}{98415}\pi^2 + \frac{13813}{3780}\zeta_3 + \frac{328439789}{642978000}\pi^4 - \frac{8347}{540}\zeta_5 - \frac{3533}{17010}\pi^4\ln 2 - \frac{7177}{2430}\pi^2\zeta_3 + \frac{17}{756}\pi^6 \\
&= -0.06274645376849823022970983699167818451244777225075\ldots
\end{aligned}
$$
Remarkably, every alternating constant beyond $\pi^4\ln 2$ (including $a_4, a_5, a_6, b_6, \zeta_3^2$, and all $\ln^k 2$ with $k \ge 2$) cancels identically in $\mathrm{II(a_s)}$.

#### 4. Complete Gauge-Invariant Sequential Set $\mathrm{II(b_s)}$ (72 diagrams: $\Pi_2 + \Pi_4$ on one photon line of $M_4$, Volkov $\mathrm{II(bs1)+II(bs2)+II(bs3)+II(bs4)}$; weight $\le 7$, 29 terms)
$$
\begin{aligned}
A_1^{(10)}[\mathrm{II(b_s)}] &= \frac{207004241}{10206000} + \frac{2157313}{170100}\pi^2 + \frac{9742447}{226800}\zeta_3 - \frac{2512}{135}\pi^2\ln 2 + \frac{6670969261}{15002820000}\pi^4 \\
&\quad - \frac{2332}{3645}\left(24 a_4 + \ln^4 2 - \pi^2\ln^2 2\right) - \frac{68664679}{604800}\zeta_5 - \frac{14718773}{7144200}\pi^4\ln 2 + \frac{774433}{37800}\pi^2\zeta_3 \\
&\quad - \frac{160}{729}\pi^2\ln^3 2 + \frac{32}{243}\ln^5 2 - \frac{1280}{81}a_5 + \frac{1560241}{3572100}\pi^6 + \frac{805781}{20160}\zeta_3^2 + \frac{293419}{32400}\pi^4\ln^2 2 \\
&\quad - \frac{7144}{135}\pi^2\zeta_3\ln 2 - \frac{91451}{22680}\pi^2\ln^4 2 - \frac{7496}{105}a_4\pi^2 \\
&\quad + \frac{47974}{315}\left(b_6 - 2 a_6 - a_5\ln 2 + \zeta_5\ln 2 + \frac{1}{6}\zeta_3\ln^3 2 + \frac{1}{240}\ln^6 2 - \frac{1}{12}\pi^2\zeta_3\ln 2\right) \\
&\quad + \frac{119}{2}\zeta_7 + \frac{155}{6}\pi^2\zeta_5 - \frac{8}{3}\pi^4\zeta_3 \\
&= -0.34262220416804607386596807876019227003825768088016\ldots
\end{aligned}
$$
*(Note: collecting the two $\pi^2\zeta_3\ln 2$ terms gives $-\frac{7144}{135} - \frac{23987}{1890} = -\frac{124003}{1890}$.)* Remarkably, **all 18 non-MZV weight-7 alternating Euler sums** ($a_7, b_7, d_7, \pi^6\ln 2, \dots$) cancel identically in $\mathrm{II(b_s)}$, leaving only the three pure MZVs $\frac{119}{2}\zeta_7 + \frac{155}{6}\pi^2\zeta_5 - \frac{8}{3}\pi^4\zeta_3$. Furthermore, the weight-4 combination $c_4 = 24 a_4 + \ln^4 2 - \pi^2\ln^2 2$ and the weight-6 combination $b_6 - 2 a_6 - a_5\ln 2 + \zeta_5\ln 2 + \frac{1}{6}\zeta_3\ln^3 2 + \frac{1}{240}\ln^6 2$ appear universally across $\mathrm{I(b)}$, $\mathrm{I(c)}$, and $\mathrm{II(b_s)}$, extending the known four-loop Galois-coaction structure to five loops.

### B. Deterministic High-Precision Dispersive Evaluations (Zero Monte Carlo, Zero Padé)

| Complete AHKN Subset | $n_F$ | Virtual 2-fermion cut | Real 4-fermion cut | **Total deterministic value** | Documented abs. error bound |
|---|---:|---:|---:|---:|---:|
| **Set I(d)** ($\Pi_{4(2)}\Pi_2$ in $M_2$) | 6 | $+0.0030477508533983$ | $+0.0007551032663096$ | **$+0.0038028541197079(10)$** | $< 1\times 10^{-15}$ |
| **Set II(c)** ($\Pi_{4(2)}$ in $M_4$) | 36 | $-0.0795712343213332$ | $-0.0369194661901828$ | **$-0.1164907005115(5)$** | $< 5\times 10^{-13}$ |
| **Set I(f)** ($\Pi_{4(2,2)}$ in $M_2$) | 3 | $+0.007409218606542$ | $+0.0001624665075958$ | **$+0.0075716851141(3)$** | $< 3\times 10^{-13}$ |
| **Set I(g)** ($\Pi_{4(4)}$ in $M_2$) | 9 | $+0.022973929686425$ | $+0.0055959114204611$ | **$+0.02856984110689(3)$** | $< 3\times 10^{-14}$ |

Combined sums (with conservative total error bound $< 6\times 10^{-13}$):
- 6 complete AHKN subsets ($\mathrm{I(b)}, \mathrm{I(c)}, \mathrm{I(d)}, \mathrm{I(f)}, \mathrm{I(g)}, \mathrm{II(c)}$; 72 diagrams): **$-0.0460691101838(6)$**.
- All 8 newly solved gauge-invariant sets (adding $\mathrm{II(a_s)}, \mathrm{II(b_s)}$; 156 diagrams): **$-0.4514377681203(6)$**.
- Including the reproduced exact benchmark $\mathrm{I(a)}$ (157 diagrams): **$-0.4509668624043(6)$**.

## Claim

partial result

## Which open part

The full problem asks for an exact analytic representation or a deterministic semi-analytic evaluation with absolute error $< 0.055$ covering all 12,672 five-loop diagrams of $A_1^{(10)}$ (32 AHKN subsets / 95 Volkov classes). As quantified in the 2025 Muon $g-2$ Theory Initiative White Paper (`arXiv:2505.21476`), $A_1^{(10)} = 5.887(55)$ is dominated in variance by **Set V** (6,354 pure-photonic diagrams without closed fermion loops, $6.8230(543)$, **99.79%** of the variance), while all 31 closed-loop sets (6,318 diagrams, $-0.93415(251)$) contribute **0.21%**. Both Set V (which required 48,231 A100 GPU-hours in Volkov `arXiv:2404.00649` and $6.5\times 10^7$ CPU core-hours in AHKN `arXiv:2412.06473`, with Easther `arXiv:2611.11292` sampling 20 Set V diagrams via Sinc quadrature) and the remaining 23 closed-loop sets ($\mathrm{I(e)}, \mathrm{I(h)\text{--}I(j)}, \mathrm{II(a_p)}, \mathrm{II(b_p)}, \mathrm{II(d)\text{--}II(f)}, \mathrm{III(a)\text{--}III(c)}, \mathrm{IV}, \mathrm{VI(a)\text{--}VI(k)}$) remain open analytically and deterministically.

This submission solves the **open analytic and deterministic semi-analytic problem for 8 previously unsolved gauge-invariant closed-loop subsets/classes** (156 diagrams):
1. **First exact closed-form analytic formulas** for equal-mass $A_1^{(10)}$ in **Set I(b)**, **Set I(c)**, **Set $\mathrm{II(a_s)}$**, and **Set $\mathrm{II(b_s)}$**. Previously, among all 32 subsets of $A_1^{(10)}$, **only Set I(a)** (1 diagram) had a published exact closed-form analytic expression (Laporta `hep-ph/9404204` and Aguilar–Greynat–de Rafael `arXiv:0802.2618` only derived $m_e/m_\mu \ll 1$ expansions for $A_2^{(10)}$; Baikov–Maier–Marquard `arXiv:1307.6105` only gave 4–6 digit numerical values for Set I without analytic expressions and nothing for Set II; Kurz et al. `arXiv:1311.2471`, `1602.02785` and Laporta `arXiv:1704.06996`, `1910.01248` treated 4-loop order; Solovtsova–Lashkevich–Kaptari `arXiv:2310.11894`, `2406.07211`, `2406.16645`, `2508.05119`, `2610.03152` only treated Set I(a) at tenth order).
2. **First deterministic, non-Monte-Carlo, non-Padé 13–15 digit evaluations** for complete AHKN **Set I(d)**, **Set II(c)**, **Set I(f)**, and **Set I(g)**, replacing published Monte Carlo uncertainties by factors of $1.6\times 10^6$ to $6.1\times 10^8$ and **decisively resolving the $+2.54\sigma$ AHKN–Volkov tension on Set I(d)** and the **$-1.94\sigma$ tension on Set I(b)**.

## Derivation

### 1. Exact Space-Like Rationalization and Symbolic HPL Integration ($\mathrm{I(b)}, \mathrm{I(c)}, \mathrm{II(a_s)}, \mathrm{II(b_s)}$)

In the space-like momentum-transfer representation (Lautrup–de Rafael; Balzani–Laporta–Passera `arXiv:2112.05704`, Eqs. (4)–(6), (25)–(27), (36)), setting the lepton mass $m = 1$ and introducing the rationalized variable $y = 1 - x \in (0, 1)$, the space-like virtuality is $t(1-y) = -\frac{(1-y)^2}{y} < 0$. The two-particle threshold square root rationalizes identically:
$$
v = \sqrt{1 - \frac{4}{t}} = \frac{1 + y}{1 - y}, \qquad \frac{v - 1}{v + 1} = y.
$$
Consequently, all three exact building blocks become exact $\mathbb{Q}$-linear combinations of rational functions with poles exclusively at $y \in \{0, 1, -1\}$ times Remiddi–Vermaseren Harmonic Polylogarithms $H_{\vec{w}}(y)$ over the alphabet $\{0, 1, -1\}$ (plus rational multiples of $\zeta_3$):
1. **One-loop renormalized VP** $\Delta\alpha_1(y) = -\Pi_R^{(1)}(t(1-y))$:
   $$
   \Delta\alpha_1(y) = -\left[\frac{5}{9} + \frac{4}{3(1-y)} - \frac{4}{3(1-y)^2} + \left(-\frac{1}{3} + \frac{2}{(1-y)^2} - \frac{4}{3(1-y)^3}\right) H_0(y)\right].
   $$
2. **Two-loop renormalized VP** $\Delta\alpha_2(y) = -\Pi_R^{(2)}(t(1-y))$ from Laporta–Jentschura (`arXiv:2403.07127`, Eq. (1129)), where $\Phi_1(y) = H_1(y) - 2 H_{-1}(y)$, $\Phi_2(y) = H_{0,1}(y) - 2 H_{0,-1}(y)$, $\Phi_3(y) = H_{0,0,1}(y) - 2 H_{0,0,-1}(y)$:
   $$
   \begin{aligned}
   \Delta\alpha_2(y) &= -\frac{v^4 - 2v^2 - 3}{12}\big(\Phi_1(y) H_0(y)^2 - 4\Phi_2(y) H_0(y) + 6\Phi_3(y) + 3\zeta_3\big) \\
   &\quad - \frac{3v - v^3}{12}\big(4\Phi_1(y) H_0(y) - 4\Phi_2(y) + 3 H_0(y)^2\big) - \frac{5v - 3v^3}{8} H_0(y) \\
   &\quad - \frac{7v^4 - 22v^2 - 33}{96} H_0(y)^2 + \frac{13(v^2 - 1) - 5}{24}.
   \end{aligned}
   $$
3. **Pure-photonic two-loop $g-2$ space-like kernel** $\lambda^{(4)}(1-y) = \kappa^{(4)}(1-y) - 2y\,\Delta\alpha_1(y)$ from Balzani–Laporta–Passera (`arXiv:2112.05704`, Eqs. (25)–(27), (36)), which subtracts the 1-loop VP insertion on $M_2$ so that $\int_0^1 \lambda^{(4)}(1-y)\,\Delta\alpha(y)\,dy$ gives the exact insertion of $\Delta\alpha$ into any photon line of the 6 pure-photonic 1PI diagrams of $M_4$.

The four target subsets (plus benchmark $\mathrm{I(a)}$ and four 4-loop benchmarks) are given exactly by the 1D space-like integrals:
$$
\begin{aligned}
A_1^{(10)}[\mathrm{I(a)}] &= \int_0^1 y\,\big(\Delta\alpha_1(y)\big)^4\,dy, &
A_1^{(10)}[\mathrm{I(b)}] &= 3\int_0^1 y\,\big(\Delta\alpha_1(y)\big)^2\Delta\alpha_2(y)\,dy, \\
A_1^{(10)}[\mathrm{I(c)}] &= \int_0^1 y\,\big(\Delta\alpha_2(y)\big)^2\,dy, &
A_1^{(10)}[\mathrm{II(a_s)}] &= \int_0^1 \lambda^{(4)}(1-y)\,\big(\Delta\alpha_1(y)\big)^3\,dy, \\
A_1^{(10)}[\mathrm{II(b_s)}] &= 2\int_0^1 \lambda^{(4)}(1-y)\,\Delta\alpha_1(y)\,\Delta\alpha_2(y)\,dy.
\end{aligned}
$$
Combinatorial prefactors ($3$ in $\mathrm{I(b)}$ for the 3 orderings of $(\Pi_4,\Pi_2,\Pi_2)$, $2$ in $\mathrm{II(b_s)}$ for the 2 orderings of $(\Pi_4,\Pi_2)$ on the same photon line of $M_4$, $1$ in $\mathrm{I(c)}$ and $\mathrm{II(a_s)}$) arise directly from expanding the dressed photon propagator $D(q^2)/D_0(q^2) = [1 - \Delta\alpha_1(q^2) - \Delta\alpha_2(q^2) - \dots]^{-1}$.

**Exact Symbolic Primitive Integration & Algebraic Reduction (Zero PSLQ):**
1. Each integrand $I(y)$ is expanded in exact rational arithmetic (`fractions.Fraction`) using the exact HPL shuffle product $H_{\vec{a}}(y) H_{\vec{b}}(y) = \sum_{\vec{c}\in \vec{a}\shuffle \vec{b}} H_{\vec{c}}(y)$ and exact partial-fraction decomposition into basis elements $\{y^n, y^{-k}, (1-y)^{-k}, (1+y)^{-k}\}$.
2. Sweeping in strictly decreasing order of HPL weight $w$, exact integration by parts lowers every polynomial power $y^n$ and every higher pole ($k \ge 2$) to strictly lower HPL weight, while simple poles ($k=1$) integrate directly via $\int f_a(y) H_{\vec{w}}(y)\,dy = H_{a,\vec{w}}(y)$. This yields an exact symbolic primitive $F(y)$ whose formal derivative satisfies $F'(y) - I(y) \equiv 0$ identically.
3. Exact Laurent-log series of $F(y)$ as $y \to 0^+$ and of $F(1-x)$ as $x = 1 - y \to 0^+$ are computed recursively from $\frac{d}{dx} H_{a,\vec{w}}(1-x) = -f_a(1-x) H_{\vec{w}}(1-x)$ after shuffle-extracting leading `1`s into powers of $H_1(1-x) = -\ln x$.
4. All convergent alternating Euler sums $H_{\vec{w}}(1)$ ($w_1 \neq 1$, $w_{\mathrm{last}} \neq 0$, 1,457 sums across weights $1 \le w \le 7$; trailing `0`s are eliminated via shuffle with $H_0(1)=0$) are reduced **purely algebraically over $\mathbb{Q}$** using only proved elementary identities:
   - **Möbius duality** $y = \frac{1-t}{1+t}$: $f_0 \mapsto f_1 + f_{-1}$, $f_1 \mapsto f_0 - f_{-1}$, $f_{-1} \mapsto f_{-1}$ (reversing word order).
   - **Double shuffle & regularized single-`1` equivalence**: using the exact bijection $H_{0^{s_1-1}\sigma_1\dots 0^{s_k-1}\sigma_k}(1) = (\prod \sigma_j)\,\mathrm{Li}_{s_1,\dots,s_k}(\epsilon_1,\dots,\epsilon_k; 1)$ with $\epsilon_j = \sigma_{j-1}\sigma_j$ ($\sigma_0 = 1$), both convergent shuffle $=$ stuffle products and the exact Abel equivalence $\mathrm{Reg}_{\mathrm{sh}}(H_{1,\vec{v}}(1)) = \mathrm{Reg}_{\mathrm{st}}(H_{1,\vec{v}}(1))$ for all convergent $\vec{v}$ yield linear relations inside weight $w$.
   - **Parity doubling**: $2^{w-k}\sum_{\vec{\eta}\in\{\pm 1\}^k}\mathrm{Li}_{\vec{s}}(\vec{\eta}; 1) = \mathrm{Li}_{\vec{s}}(\vec{+1}; 1)$ for all compositions $\vec{s}$ of $w$ with $s_1 \ge 2$.
   - **Exact $H(1/2) \to H(1)$ substitution** $t = \frac{y}{1+y}$: for any $\vec{w} \in \{0, 1\}^*$ ending in `1`, $f_0(t)\,dt = (f_0(y) - f_{-1}(y))\,dy$ and $f_1(t)\,dt = f_{-1}(y)\,dy$, expressing $a_4, a_5, a_6, b_6, a_7, b_7$ exactly in terms of convergent $H_{\vec{u}}(1)$.
   Exact rational Gaussian elimination proves the quotient dimensions equal the exact Fibonacci numbers $1, 2, 3, 5, 8, 13, 21$ for weights $w = 1, \dots, 7$ and that the change-of-basis matrix to Laporta's canonical basis is invertible over $\mathbb{Q}$. Upon substitution, every single divergent pole $y^{-k}\ln^p y$, $x^{-k}\ln^p x$ ($k \ge 1$) and $\ln^p y, \ln^p x$ ($p \ge 1$) cancels to **exact `Fraction(0, 1)`**, yielding the proved closed-form formulas in `## Result`.

### 2. Exact Dispersive Representations for Nested-VP Subsets ($\mathrm{I(d)}, \mathrm{II(c)}, \mathrm{I(f)}, \mathrm{I(g)}$)

Writing the once-subtracted dispersion relation $-\Pi_R(t) = \int_{4}^\infty \frac{ds}{s} \frac{-t}{s - t}\,\rho(s)$ with dimensionless spectral density $\rho(s) = -\frac{1}{\pi}\mathrm{Im}\,\Pi(s)$ (factoring out $(\alpha/\pi)^L$), Fubini's theorem yields exact dispersive representations for all four nested-VP subsets:

1. **Sets $\mathrm{I(d)}$ and $\mathrm{II(c)}$** ($\Pi_{4(2)}$ inserted with $\Pi_2$ in $M_2$, or into $M_4$):
   $$
   A_1^{(10)}[\mathrm{I(d)}] = \int_4^\infty \frac{ds}{s}\,\rho_{4(2)}(s)\,K_{\mathrm{I(d)}}(s), \qquad
   A_1^{(10)}[\mathrm{II(c)}] = \int_4^\infty \frac{ds}{s}\,\rho_{4(2)}(s)\,K_{\mathrm{II(c)}}(s),
   $$
   where the exact time-like kernels are obtained directly from the exact space-like kernels:
   $$
   K_{\mathrm{I(d)}}(s) = 2\int_0^1 y\,\Delta\alpha_1(y)\,\frac{(1-y)^2}{(1-y)^2 + y s}\,dy, \qquad
   K_{\mathrm{II(c)}}(s) = \int_0^1 \lambda^{(4)}(1-y)\,\frac{(1-y)^2}{(1-y)^2 + y s}\,dy,
   $$
   and $\rho_{4(2)}(s) = \rho_{4(2)}^V(s) + \rho_{4(2)}^R(s)$ is the exact equal-mass ($m_1 = m_2 = 1$) 3-loop nested-VP spectral density from Hoang–Kühn–Teubner (`hep-ph/9505262`, Nucl. Phys. B452, 173, 1995):
   - **Virtual 2-fermion cut ($s \ge 4$)**: $\rho_{4(2)}^V(s) = \frac{1}{3}[w(3-w^2)\,\mathrm{Re}\,F_1(s) + 3w\,\mathrm{Re}\,F_2(s)]$ using the exact closed-form equal-mass form factors `hep-ph/9505262` Eqs. (764)–(795) and (823), rationalized in $p = \frac{1-w}{1+w} \in (0, 1)$ ($s = (1+p)^2/p$) and integrated via 140-digit `decimal` tanh-sinh quadrature.
   - **Real 4-fermion cut ($s \ge 16$)**: $\rho_{4(2)}^R(s) = \frac{1}{3}\varrho^R(s)$ from `hep-ph/9505262` Eqs. (198)–(217) with $m_1 = m_2 = 1$. Parametrizing $a = 2/\sqrt{s} \in (0, 1/2)$, $u_1 = \sqrt{y} = a + (1-2a)t_1$, $u_2 = \sqrt{z} = a + (1-a-u_1)t_2$ with $(t_1, t_2) \in (0, 1)^2$ and exploiting the exact cancellation-free identities $1 - y + z = (a + \mathrm{rem})(1 + u_1) + z$ and $(1 - y + z)^2 - (1 - \frac{4}{sy})\Lambda(1,y,z) = 4z + \frac{4}{sy}\Lambda(1,y,z) > 0$ removes all catastrophic cancellations across the entire 3D integration domain, enabling machine-precision 3D double-exponential tanh-sinh and independent 3D Gauss–Legendre quadratures.

2. **Sets $\mathrm{I(f)}$ and $\mathrm{I(g)}$** ($\Pi_{4(2,2)}$ and $\Pi_{4(4)}$ inserted into $M_2$):
   Replacing the internal photon propagator inside the 2-loop VP by a dispersive insertion of spectral density $\rho_{\mathrm{inner}}(\lambda^2)$ (`hep-ph/9505262`, Eqs. (198)–(217), (423)–(526)) yields:
   $$
   A_1^{(10)}[\Pi_{4(\mathrm{inner})}\text{ in }M_2] = \int_4^\infty \frac{d\lambda^2}{\lambda^2}\,\rho_{\mathrm{inner}}(\lambda^2)\left[\int_4^\infty \frac{ds}{s}\,K^{(2)}(s)\,\widehat{\rho}^{(2),V}(s; \lambda^2) + \int_{(2+\lambda)^2}^\infty \frac{ds}{s}\,K^{(2)}(s)\,\widehat{\rho}^{(2),R}(s; \lambda^2)\right],
   $$
   where:
   - $\widehat{\rho}^{(2),V}(s; \lambda^2) = \frac{1}{3}[w(3-w^2)\,\mathrm{Re}\,\widehat{F}_1(s; \lambda^2) + 3w\,\mathrm{Re}\,\widehat{F}_2(s; \lambda^2)]$. Rationalizing $\lambda^2 = \xi = (1+r)^2/r \ge 4$ ($r \in (0,1)$) simplifies the $\xi > 4$ master functions of `hep-ph/9505262` Eqs. (505)–(526) identically to $\Phi(\xi) = \frac{1-r^2}{2r}\ln r$ and $\mathrm{Re}\,\Psi(p, \xi) = \frac{1}{2}\ln^2 r + \frac{\pi^2}{6} - \frac{1}{2}\ln^2(1 + p/r) - \frac{1}{2}\ln^2(1 + pr) - \mathrm{Li}_2\!\left(\frac{r}{r+p}\right) - \mathrm{Li}_2\!\left(\frac{1}{1+pr}\right)$, where the imaginary parts of $\mathrm{Li}_2(1+p/r) + \mathrm{Li}_2(1+pr)$ cancel $+i\pi\ln((1-p)^2 + p\xi)$ identically. To eliminate $\xi^2/w^5$ cancellations near $r \to 0$ or $p \to 1$, all boundary-strip points are evaluated in 140-digit `decimal` arithmetic.
   - $\widehat{\rho}^{(2),R}(s; \lambda^2) = \frac{4}{3}\int_{4/s}^{(1-\lambda/\sqrt{s})^2} dy\,\mathcal{G}(s, y, \lambda^2/s)$, evaluated simultaneously with Set 19 inside the same cancellation-free 3D integral using $r_{\mathrm{in}} = \left(\frac{a}{u_2(1 + \sqrt{1-(a/u_2)^2})}\right)^2$.
   - For **Set $\mathrm{I(f)}$**, the inner insertion is $(\Delta\alpha_1(q^2))^2$, whose exact spectral density is $\rho_{(2,2)}(\lambda^2) = -\frac{1}{\pi}\mathrm{Im}\big[(\Delta\alpha_1(\lambda^2 + i0^+))^2\big] = 2\,\mathrm{Re}[\Delta\alpha_1(\lambda^2)]\,\rho_2(\lambda^2)$ with $\mathrm{Re}[\Delta\alpha_1(\lambda^2)] = -\frac{5}{9} - \frac{4}{3\lambda^2} - \rho_2(\lambda^2)\ln r$.
   - For **Set $\mathrm{I(g)}$**, the inner insertion is $\Delta\alpha_2(q^2)$, whose exact spectral density $\rho_4(\lambda^2) = \mathrm{Im}\,\Pi_R^{(2)}(\lambda^2 + i0^+)/(\alpha^2/\pi)$ is taken directly from Laporta–Jentschura (`arXiv:2403.07127`, Eq. (1171)).

## Verification

All symbolic proofs, algebraic reductions, benchmark cross-checks, and deterministic quadratures are executed end-to-end by `/workspace/submission/PC-002341/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, total runtime **26.0 s**, exit code `0`):

1. **Formal Proof & 4-Loop Benchmark Suite (Parts 1–2)**:
   - Independently proves the exact algebraic reduction of all 1,457 convergent alternating Euler sums of weight $1\le w\le 7$ to Fibonacci dimensions $(1, 2, 3, 5, 8, 13, 21)$ and verifies invertibility over $\mathbb{Q}$ of the change-of-basis matrix into Laporta's canonical basis.
   - Formally proves $F'(y) - I(y) \equiv 0$ identically and verifies exact `Fraction(0, 1)` cancellation of all $y \to 0^+$ and $y \to 1^-$ endpoint singularities for all 9 subsets (4 four-loop benchmarks, $\mathrm{I(a)}$, and our 4 new five-loop subsets).
   - Verifies exact coefficient-by-coefficient equality against every rational coefficient reported in `## Result`, plus exact Galois-coaction constraints ($c_4$ and $\tilde{b}_6$) and complete vanishing of all 18 non-MZV weight-7 constants in $\mathrm{II(b_s)}$.
   - Cross-checks $b_6$ and $b_7$ between rapidly convergent $2^{-k}$ series and independent Cauchy integrals to `< 1e-100`.
   - Independently integrates all 9 raw space-like integrands via 260-digit working precision tanh-sinh quadrature, verifying agreement with the exact closed-form formulas to **123–127 digits** for $\mathrm{4L\_17}$ (`3.68e-127`), $\mathrm{4L\_18}$ (`1.16e-124`), $\mathrm{I(a)}$ (`1.84e-125`), **$\mathrm{I(b)}$ (`1.82e-123`)**, and **$\mathrm{I(c)}$ (`3.27e-123`)**, and **61–64 digits** for $\mathrm{4L\_1112}$ (`9.70e-63`), $\mathrm{4L\_1516}$ (`1.51e-64`), **$\mathrm{II(a_s)}$ (`4.87e-61`)**, and **$\mathrm{II(b_s)}$ (`1.51e-62`)**.
   - Reproduces all four 4-loop benchmarks of Laporta (`arXiv:1704.06996`, Table II: Sets 17, 18, 11+12, 15+16) to **all 40 published digits** (`< 1e-39`).

2. **Dispersive Kernel, Benchmark, & Independent Quadrature Suite (Part 3)**:
   - Verifies spectral densities $\rho_2, \rho_{(2,2)}, \rho_4$ against exact 2-loop and 3-loop $g-2$ benchmarks to `< 1e-13`, and verifies dispersive kernels $K_{\mathrm{I(d)}}(s)$ and $K_{\mathrm{II(c)}}(s)$ against exact 3-loop space-like integrals to `< 1e-14`.
   - Verifies 4-loop **Set 19** ($\Pi_{4(2)}$ in $M_2$) against Laporta's 40-digit exact value (`0.011130913987517388830956500920570148123...`):
     - Using 1D equal-mass Virtual + 3D Real (`101^3` TS): `|diff_Lap40| = 5.20e-18`, independent Gauss–Legendre (`80^3` GL with $\sin^2$ + power smoothing) vs TS: `8.46e-18`.
     - Using 2D adaptive massive-photon Virtual (`91x91`) + 3D Real: `|diff_Lap40| = 3.39e-15`.
   - Certifies conservative absolute error bounds for all four new deterministic 5-loop subsets via step-size refinement and independent quadrature cross-checks:
     - **Set I(d)**: 1D Virtual `N=161 vs 221` diff `< 1e-20`; 3D Real `TS 101^3 vs GL 80^3` diff `4.34e-18` $\implies$ certified error `< 1e-15`.
     - **Set II(c)**: 1D Virtual `N=161 vs 221` diff `< 1e-16`; 3D Real `TS 81^3 vs 101^3` diff `3e-16`, `TS 101^3 vs GL 80^3` diff `1.86e-13` $\implies$ certified error `< 5e-13`.
     - **Set I(f)**: 3D Real `TS 101^3 vs GL 80^3` diff `5.39e-18`; 2D Virtual `81x81 vs 91x91` diff `1.88e-13` (exponential convergence `1.1e-11 -> 1.1e-12 -> 1.9e-13`) $\implies$ certified error `< 3e-13`.
     - **Set I(g)**: 3D Real `TS 101^3 vs GL 80^3` diff `1.21e-17`; 2D Virtual `81x81 vs 91x91` diff `2.07e-14` $\implies$ certified error `< 3e-14`.

## Sources

Only sources directly downloaded and inspected in this investigation are cited:
- T. Aoyama, M. Hayakawa, A. Hirayama, and M. Nio, *Verification of the tenth-order QED contribution to the anomalous magnetic moment of the electron from diagrams without fermion loops*, Phys. Rev. D **111**, L031902 (2025), <https://arxiv.org/abs/2412.06473>.
- R. Easther, *Sinc Quadrature for Feynman Integrals* (Dec 2026), <https://arxiv.org/abs/2611.11292>.
- R. Aliberti et al. (Muon $g-2$ Theory Initiative), *The anomalous magnetic moment of the muon in the Standard Model: an update* (WP25, 2025), <https://arxiv.org/abs/2505.21476>.
- S. Volkov, *Calculation of the total 10th-order QED contribution to the electron magnetic moment*, Phys. Rev. D **110**, 036001 (2024), <https://arxiv.org/abs/2404.00649>.
- T. Aoyama, M. Hayakawa, T. Kinoshita, and M. Nio, *Tenth-Order QED Contribution to the Electron $g-2$ and an Improved Value of the Fine Structure Constant*, Phys. Rev. Lett. **109**, 111807 (2012), <https://arxiv.org/abs/1205.5368>.
- T. Aoyama, T. Kinoshita, and M. Nio, *Revised and Improved Value of the QED Tenth-Order Electron Anomalous Magnetic Moment*, Phys. Rev. D **97**, 036001 (2018), <https://arxiv.org/abs/1712.06060>.
- T. Kinoshita and M. Nio, *The Tenth-Order QED Contribution to the Lepton $g-2$: Evaluation of Dominant $\alpha^5$ Terms of Muon $g-2$*, Phys. Rev. D **73**, 053007 (2006), <https://arxiv.org/abs/hep-ph/0512330>.
- T. Aoyama, M. Hayakawa, T. Kinoshita, and M. Nio, *Tenth-Order Lepton Anomalous Magnetic Moment: Second-Order Vertex Containing Two Vacuum Polarization Subdiagrams, One Within the Other*, Phys. Rev. D **78**, 113006 (2008), <https://arxiv.org/abs/0810.5208>.
- T. Aoyama, M. Hayakawa, T. Kinoshita, and M. Nio, *Tenth-Order QED Contribution to Lepton Anomalous Magnetic Moment — Fourth-Order Vertices Containing Sixth-Order Vacuum-Polarization Subdiagrams*, Phys. Rev. D **83**, 053003 (2011), <https://arxiv.org/abs/1101.0459>.
- S. Laporta, *High-precision calculation of the 4-loop contribution to the electron $g-2$ in QED*, Phys. Lett. B **772**, 232 (2017), <https://arxiv.org/abs/1704.06996>.
- E. Balzani, S. Laporta, and M. Passera, *Hadronic vacuum polarization contributions to the muon $g-2$ in the space-like region*, Phys. Lett. B **834**, 137462 (2022), <https://arxiv.org/abs/2112.05704>.
- S. Laporta and U. D. Jentschura, *Dimensional Regularization and Two-Loop Vacuum Polarization Operator: Master Integrals, Analytic Results and Energy Shifts*, Phys. Rev. D **109**, 096020 (2024), <https://arxiv.org/abs/2403.07127>.
- A. H. Hoang, J. H. Kühn, and T. Teubner, *Radiation of light fermions in heavy fermion production*, Nucl. Phys. B **452**, 173 (1995), <https://arxiv.org/abs/hep-ph/9505262>.
- P. A. Baikov, A. Maier, and P. Marquard, *The QED vacuum polarization function at four loops and the anomalous magnetic moment at five loops*, Nucl. Phys. B **877**, 647 (2013), <https://arxiv.org/abs/1307.6105>.
- J. Blümlein, D. J. Broadhurst, and J. A. M. Vermaseren, *The Multiple Zeta Value Data Mine*, Comput. Phys. Commun. **181**, 582 (2010), <https://arxiv.org/abs/0907.2557>.
- S. Laporta, *Analytical and numerical contributions of some tenth-order graphs containing vacuum polarization insertions to the muon $(g-2)$ in QED*, Phys. Lett. B **328**, 522 (1994), <https://arxiv.org/abs/hep-ph/9404204>.
- J.-Ph. Aguilar, D. Greynat, and E. de Rafael, *Muon Anomaly from Lepton Vacuum Polarization and The Mellin–Barnes Representation*, Phys. Rev. D **77**, 093010 (2008), <https://arxiv.org/abs/0802.2618>.
- A. Kurz, T. Liu, P. Marquard, and M. Steinhauser, *Anomalous magnetic moment with heavy virtual leptons*, Nucl. Phys. B **879**, 1 (2014), <https://arxiv.org/abs/1311.2471>; and *Electron contribution to the muon anomalous magnetic moment at four loops*, Phys. Rev. D **93**, 053017 (2016), <https://arxiv.org/abs/1602.02785>.
- S. Laporta, *High-precision calculation of the 4-loop QED contribution to the slope of the Dirac form factor*, Phys. Lett. B **800**, 135137 (2020), <https://arxiv.org/abs/1910.01248>.
- O. P. Solovtsova, V. I. Lashkevich, and L. P. Kaptari, *Contributions of QED diagrams with vacuum polarization insertions to the lepton anomaly within the Mellin–Barnes representation* (2024), <https://arxiv.org/abs/2406.07211>; *Radiative QED corrections to the lepton anomaly from four-loop vacuum polarization insertions with three identical leptons* (2024), <https://arxiv.org/abs/2406.16645>; *The sixth order QED radiative corrections...* (2025), <https://arxiv.org/abs/2508.05119>; *Some Mathematical Methods Relevant to Analytical Calculations of Anomalous Magnetic Moments of Leptons* (2026), <https://arxiv.org/abs/2610.03152>.

## Comparison with known results

**Earlier Physics Commons submissions:** Confirmed zero prior submissions or challenges for PC-2341 / PC-002341 in `OpenRSI-Foundation/physics-commons` (verified via GitHub API).

Every single exact and deterministic result agrees with both independent published Monte Carlo calculations (AHKN `1205.5368`/`1101.0459` and Volkov `2404.00649`) within $< 2.4\sigma$ and with Baikov–Maier–Marquard (`1307.6105`) to all published digits, while improving precision by **6 to 8+ orders of magnitude** (or to exact closed analytic form) and resolving two notable AHKN–Volkov statistical tensions:

| Subset / Class | $n_F$ | Method (this work) | **Our value** | AHKN (`1205.5368`) | $z_{\mathrm{AHKN}}$ | Volkov (`2404.00649`) | $z_{\mathrm{Volkov}}$ | Volkov GPU-h |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| $\mathrm{I(a)}$ *(bench)* | 1 | Exact analytic (4 terms) | $+0.000470905716032\ldots$ | $+0.000470940(60)$ | $+0.57\sigma$ | $+0.00047105(16)$ | $+0.90\sigma$ | 30.9 |
| **$\mathrm{I(b)}$** | 9 | **Exact analytic (21 terms)** | **$+0.007010374542340\ldots$** | $+0.00701080(70)$ | $+0.61\sigma$ | $+0.0070081(12)$ | $-1.90\sigma$ | 52.1 |
| $\quad\mathrm{I(b1)}=\tfrac{2}{3}\mathrm{I(b)}$ | 6 | Exact analytic | $+0.004673583028227\ldots$ | — | — | $+0.0046715(11)$ | $-1.89\sigma$ | 25.8 |
| $\quad\mathrm{I(b2)}=\tfrac{1}{3}\mathrm{I(b)}$ | 3 | Exact analytic | $+0.002336791514113\ldots$ | — | — | $+0.00233656(54)$ | $-0.43\sigma$ | 26.3 |
| **$\mathrm{I(c)}$** | 9 | **Exact analytic (43 terms)** | **$+0.023466835444656\ldots$** | $+0.0234680(20)$ | $+0.58\sigma$ | $+0.0234643(26)$ | $-0.98\sigma$ | 22.8 |
| **$\mathrm{I(d)}$** | 6 | **Deterministic ($<10^{-15}$)** | **$+0.003802854119708(1)$** | $+0.00380170(50)$ | **$-2.31\sigma$** | $+0.00380370(61)$ | $+1.39\sigma$ | 22.8 |
| **$\mathrm{I(f)}$** | 3 | **Deterministic ($<3\times 10^{-13}$)** | **$+0.0075716851141(3)$** | $+0.0075684(20)$ | $-1.64\sigma$ | $+0.00757106(47)$ | $-1.33\sigma$ | 17.6 |
| **$\mathrm{I(g)}$** | 9 | **Deterministic ($<3\times 10^{-14}$)** | **$+0.02856984110689(3)$** | $+0.0285690(60)$ | $-0.14\sigma$ | $+0.0285696(18)$ | $-0.13\sigma$ | 39.8 |
| **$\mathrm{II(a_s)}$** | 12 | **Exact analytic (8 terms)** | **$-0.062746453768498\ldots$** | *(in $\mathrm{II(a)}$)* | — | $-0.0627471(47)$ | $-0.14\sigma$ | 58.6 |
| **$\mathrm{II(b_s)}$** | 72 | **Exact analytic (29 terms)** | **$-0.342622204168046\ldots$** | *(in $\mathrm{II(b)}$)* | — | $-0.342632(25)$ | $-0.39\sigma$ | 117.5 |
| **$\mathrm{II(c)}$** | 36 | **Deterministic ($<5\times 10^{-13}$)** | **$-0.1164907005115(5)$** | $-0.116489(32)$ | $+0.05\sigma$ | $-0.116506(12)$ | $-1.27\sigma$ | 61.9 |
| **Sum (6 AHKN sets)** | **72** | **Exact + Deterministic** | **$-0.0460691101838(6)$** | $-0.046071(33)$ | $-0.06\sigma$ | $-0.046089(12)$ | $-1.61\sigma$ | 217.0 |
| **Sum (8 new sets)** | **156** | **Exact + Deterministic** | **$-0.4514377681203(6)$** | — | — | $-0.451468(28)$ | $-1.08\sigma$ | **393.1** |

Key diagnostic findings:
1. **Resolution of the $+2.54\sigma$ Set $\mathrm{I(d)}$ tension**: Published Monte Carlo values disagreed at $+2.54\sigma$ (AHKN $+0.00380170(50)$ vs. Volkov $+0.00380370(61)$). Our deterministic 15-digit value $+0.0038028541197079(10)$ lands between them, showing AHKN fluctuated $-2.31\sigma$ low and Volkov fluctuated $+1.39\sigma$ high.
2. **Resolution of the $-1.94\sigma$ Set $\mathrm{I(b)}$ tension**: Our exact analytic value $+0.00701037454234\ldots$ confirms AHKN ($+0.61\sigma$) and shows Volkov's $\mathrm{I(b1)}$ fluctuated $-1.89\sigma$ low while $\mathrm{I(b2)}$ agrees at $-0.43\sigma$.
3. **Agreement with Baikov–Maier–Marquard (`1307.6105`)**: Our exact values match BMM's 4–5 digit numerical values for $\mathrm{I(a)}$ (`0.000471`), $\mathrm{I(b)}$ (`0.007010`), and $\mathrm{I(c)}$ (`0.023467`), and combined with Volkov's $\mathrm{I(e)} = 0.010289(11)$ and $\mathrm{I(h)} = 0.0016826(63)$ yield $\mathrm{I(d)+I(e)} = 0.0140919(11)$ (vs. BMM Padé `0.014094`) and $\mathrm{I(f)+I(g)+I(h)} = 0.0378241(63)$ (vs. BMM Padé `0.03785(+5/-3)`).
4. **Impact on total $A_1^{(10)}$ uncertainty**: Eliminating the Monte Carlo error on these 8 sets removes $\sigma \approx 2.8\times 10^{-5}$ from Volkov's closed-loop sum ($3.3\times 10^{-5}$ from AHKN's 6 complete sets), shifting Volkov's total $A_1^{(10)}$ by $+3.0\times 10^{-5}$. Because the global WP25 uncertainty $0.055$ is 99.79% dominated by Set V ($6.8230(543)$), achieving a total error below $0.055$ requires a deterministic or analytic breakthrough on Set V itself.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-027 of problems without a machine checker; reviewed by Claude Code (Claude Opus 5.5) before posting. The coordinator's trajectory is in `trace/` and `log.md`.
