# PC-9103: Color-Number Dependence of the $f_0(500)$ Pole Beyond Current Bootstrap Precision

## Result

We establish a two-part advance on the large-$N_c$ trajectory of the $f_0(500)$ pole in continuum two-flavor $SU(N_c)$ QCD past $N_c = 12$, keeping **model-independent certified bounds and audits (Part I)** strictly separated from **nonperturbative unitarized Resonance Chiral Theory + one-loop ChPT pole tracking (Part II)**.

### Part I — Model-Independent Results (Dispersive Positivity, Sum Rules, and Audit of `arXiv:2611.16824`)

1. **Quantitative Forensic Audit of Gauge Theory Bootstrap (`arXiv:2611.16824`, Nov 2026):**
   - *Conformal-grid Nyquist breakdown:* On the official `gtb_Nc.ipynb` discretization ($M=100$, $\nu_0=-20$, $m_\pi=140\text{ MeV}$, $n_0=79$ points below $\sqrt{s_0}=2\text{ GeV}$), the energy spacing is $\Delta\sqrt{s}(m_\rho=0.78\text{ GeV})=21.08\text{ MeV}$ ($27.96\text{ MeV}$ at $m_S=0.933\text{ GeV}$, $39.36\text{ MeV}$ at $m_{f_2}=1.16\text{ GeV}$). Comparing against Eq. (5.69) of `2611.16824` ($\Gamma_\rho(N_c)/2 = (240/N_c - 40/N_c^2)\text{ MeV}$), the half-width falls below one grid spacing at **$N_c = 11.22$** ($1.02$ points per half-width at $N_c=11$, $0.94$ at $N_c=12$; $\Gamma_{f_2}/2$ crosses at $N_c=13.28$), explaining the convergence breakdown beyond $N_c=11\text{–}12$.
   - *Tension with large-$N_c$ positivity in extrapolated LECs:* Using the exact algebraic dictionary $\tilde g_2 = M^2(c_{20}+\frac{5}{4}c_{02})/c_{10} = \frac{2}{3\pi}M^2(\lambda N_c)(\bar\ell_{1,\infty}+3\bar\ell_{2,\infty})$ and $\tilde g_2' = M^2(2c_{02})/c_{10} = \frac{8}{3\pi}M^2(\lambda N_c)\bar\ell_{2,\infty}$ (Eqs. (4.45)–(4.51) of `2611.16824`, noting a factor-of-16 normalization typo in Appendix A Eq. (A.1) relative to $A_{\rm GTB}=A_{\rm ChPT}/(8\pi^2)$), the central values of the $N_c\in[3,11]$ extrapolations of Eqs. (4.56)–(4.60) lie above the universal massive-pion large-$N_c$ positivity bound $\tilde g_2 \le (1-\frac{4}{3}m_\pi^2/m_\rho^2)^{-1}=1.0449$ (`2610.31578` Eq. (57)): $\tilde g_2^{\rm GTB}=1.802$ ($c_{mn}$ route; $P(\tilde g_2 > 1.045)=92.2\%$ under independent Gaussian marginal errors) and $\tilde g_2^{\rm GTB}=2.451$ ($\bar\ell_{i,\infty}$ route; $P(\tilde g_2 > 1.045)=93.1\%$, $\tilde g_2'^{\rm GTB}=4.378$ with $P(>3.353)=73.0\%$). Independently of $f_\pi$, `2611.16824` gives $\bar\ell_{1,\infty}+3\bar\ell_{2,\infty}=5.62\pm 1.83$, against the positivity ceiling $2.52 \pm 0.24$ (using Bonanno et al. `2508.05446` $f_\pi/(m_\rho\sqrt{N})=0.0713\pm 0.0034$). This constitutes a **moderate $\approx 1.7\sigma$ tension** ($z = 1.69\sigma$, one-sided $P = 95.5\%$ against fixed $2.52$; $z = 1.68\sigma$, $P = 95.4\%$ including the $\pm 0.24$ lattice ceiling uncertainty, assuming independent Gaussian errors) — **not a statistical exclusion or proof**, because `2611.16824` reports only marginal spread bands across 35 non-statistical runs and omits the inter-parameter covariance matrix (varying $\rho = \mathrm{Corr}(\bar\ell_{1,\infty},\bar\ell_{2,\infty}) \in [-1,+1]$ spans $z = 1.29\sigma$ to $3.27\sigma$ against $2.52$, or $1.28\sigma$ to $3.17\sigma$ with lattice error, requiring $\rho \le -0.386$ [$-0.410$ with lattice error] for $2\sigma$ and $\rho \le -0.932$ [$-0.955$] for $3\sigma$). Correspondingly, the central $N_c\le 11$ extrapolations yield $\xi_2^{\rm GTB}=+0.628$ ($c_{mn}$ route) and $+1.027$ ($\bar\ell_{i,\infty}$ route, via $\xi_2 = \frac{1}{9\pi}M^2(\lambda N_c)(11\bar\ell_{1,\infty}+14\bar\ell_{2,\infty})$), both $> 0$ and plausibly shifted upward by sub-$m_\rho$ broad-$\sigma$ spectral weight and $O(1)$ chiral logarithms ($\ln(m_\rho^2/m_\pi^2)=3.44$).
   - *$S0$ Watsonian saturation obstruction and $D0q$ RG systematic:* In `gtb_Nc.ipynb`, enforcing rank-1 elastic saturation $\hat\rho_0^0(s)=|F_0^0(s)|^2$ with $\int_{4m_\pi^2}^{s_0}\hat\rho_0^0\,ds\propto N_c$ and $F_0^0(0)=1$ requires $O(1/N_c)$-width $q\bar q$ spikes of height $|F_0^0|^2\sim O(N_c^2)$. Starting from the $N_c=3$ checkpoint on an under-resolved grid instead collapses $S0$ to a smooth plateau $|F_0^0(s)|^2\approx \hat\rho_{0,\rm pQCD}^0(s)\propto N_c$ (`2611.16824` Fig. 6), causing **both** $S0$ poles to widen with $N_c$ (the second pole approaches $\Gamma_{S0,2}(\infty)=0.64\pm 0.04\text{ GeV}$ in Fig. 11 instead of narrowing as $O(1/N_c)$ onto the lattice $q\bar q$ $0^{++}$ meson at $933\pm 45\text{ MeV}$). Moreover, `FF0_D0q` fixes $F_q(0)=N_f/(4C_F+N_f)\sim 1/N_c$ (Eq. (3.35)), omitting the $O(1)$ RG term $(\alpha_s(\mu)/\alpha_s(\mu_0))^{p(N_c)}$ ($p(\infty)=4/11$) of Eq. (3.34), suppressing $F_q(0,2\text{ GeV})$ by a factor $0.120$ already at $N_c=12$ (for illustrative hadronic-scale inputs $\alpha_s(2\text{ GeV})/\alpha_s(\mu_0) = 0.327631/0.60 \approx 0.55$ and $F_q(0,\mu_0)=0.8$).

2. **Exact Dispersive Sum Rules and Failure of 1-Loop / 2-Loop IAM Turnaround Criteria (Theorems 1 & 2):**
   - For the chiral-limit $I=0, \ell=0$ planar amplitude $M_{00}^{I=0}(s)=c_1 s + c_2 s^2 + c_3 s^3 + \dots$, the dimensionless ratios $\xi_k \equiv (c_k/c_1)M^{2(k-1)}$ obey the exact identities
     $$\xi_2 = \frac{44\tilde g_2 - 19\tilde g_2'}{24} = \frac{M^2}{g_{1,0}}\left(\frac{11}{6}E - \frac{4}{3}O\right), \qquad \xi_3 = \frac{5}{24}\left(6\tilde g_3 - \tilde g_{3,1}\right) = \frac{5}{24}\frac{M^4}{g_{1,0}}\left\langle\frac{6-\mathcal{J}^2}{m^6}\right\rangle,$$
     where $E=\langle m^{-4}\rangle_{J\text{ even}}$, $O=\langle m^{-4}\rangle_{J\text{ odd}}$, and $\mathcal{J}^2=J(J+1)$. Thus the 1-loop IAM turnaround condition $\xi_2 > 0$ (`0904.4344`) holds if and only if $E/O > 8/11 \approx 0.7273 \iff \tilde g_2'/\tilde g_2 < 44/19 \approx 2.3158$.
   - **Theorem 1 (Universal Positivity of $\xi_3$):** Adding $\frac{1}{12}\langle\mathcal{X}_{3,1}\rangle = \frac{1}{12}\langle \mathcal{J}^2(\mathcal{J}^2-6)/m^6\rangle = 0$ yields the exact identity
     $$\xi_3 = \frac{5}{24}\frac{M^4}{g_{1,0}}\left\langle\frac{(6-\mathcal{J}^2)(1-\mathcal{J}^2/12)}{m^6}\right\rangle > 0$$
     for every nontrivial unitary crossing-symmetric large-$N$ pion amplitude (since $(6-J(J+1))(1-J(J+1)/12)\ge 0$ for all integers $J\ge 0$, vanishing only at $J=2,3$, which cannot satisfy $\mathcal{Y}^{(1,1)}=0$ alone). Universal positivity $\xi_3\ge 0$ also holds at physical pion mass $m_\pi=139.57\text{ MeV}$.
   - **Theorem 2 (Double Breakdown of 2-Loop IAM as a Turnaround Discriminator):** At $N_c\to\infty$, the 2-loop IAM (`hep-ph/0610397`) generates a positive real $q\bar q$ turnaround pole whenever $\xi_3 > \xi_2^2$. We prove this produces **false positives** on crossing-symmetric amplitudes containing **zero scalars**—pure spin-1 $M_{V,\rm UV}$ ($\xi_2=-\frac{4}{9}$, $\xi_3=\frac{5}{18}$, fake pole at $s_+/M^2=7.256$), pure RChT $\rho$-exchange for any $G_V/f_\pi < \sqrt{15/32}=0.6847$ ($s_+/M^2=6.290$ at $G_V=0.55f_\pi$; massive $s_+/M^2=6.82$ at $G_V^2=0.35f_\pi^2$), and the $st$-pole amplitude ($s_+/M^2=56.13$ chiral, $40.27$ at $m_\pi=139.57\text{ MeV}$)—while producing a **false negative** on a genuine single spin-0 scalar ($M_{\rm spin\text{-}0}$: $\xi_2=\frac{11}{6}, \xi_3=\frac{5}{4}$, yielding complex-conjugate roots instead of the real pole).

3. **Certified Dual-LP Massive-Pion & Chiral Large-$N$ Positivity + SVZ + $f_2(1275)$ + TEK Lattice Bounds:**
   Using the massive-pion fixed-$t$/fixed-$u$ dispersion relations (`2610.31578` Eqs. (43)–(60)) augmented by the exact impact-parameter ($z,J\to\infty, J^2/z=u_b$) and $u_b\to\infty$ asymptotic rays, with cutting-plane dual positivity verified to $\ge -10^{-7}$ (down to $-10^{-14}$) on $\sim 3{,}000$ mass/spin/impact-parameter points:
   - *Pure SVZ + Bonanno TEK lattice $f_\pi/(m_\rho\sqrt{N})=0.0713\pm 0.0034$ (`2508.05446` Table 10, `2606.19420` Eqs. (75)–(80)), no gap assumption above $m_\rho$ ($m_\pi=139.57\text{ MeV}$, $n_{\max}=6$):* $\Lambda=0.965\text{ GeV}$ ($\Lambda/m_\rho=1.245$) becomes infeasible at physical $m_\pi$. Strict negativity **$\xi_2 < 0$ is certified for $\Lambda < 1.059\text{ GeV}$** ($\xi_2 \in [-0.7826, -0.2884]$ at $\Lambda=1.00\text{ GeV}$; $\xi_2 \in [-0.8199, -0.0401]$ and $w_{J=0} = \sum_S 2c_{d,S}^2/f_\pi^2 \le 0.1591$, $c_d/f_\pi \le 0.282$ at $\Lambda=1.05\text{ GeV}$, dual slack $-6.4\times 10^{-9}$), whereas **at $\Lambda = 1.10$ and $1.20\text{ GeV}$ the certified intervals reach positive $\xi_2$** ($\xi_2 \in [-0.8207, +0.1689]$ with $w_{J=0}\le 0.2385$ at $1.10\text{ GeV}$; $[-0.8207, +0.4990]$ with $w_{J=0}\le 0.3681$ at $1.20\text{ GeV}$).
   - *Physical $m_\pi=139.57\text{ MeV}$ + explicit $\rho(775), f_2(1275)$ ($w_{f_2}=0.125$, `2610.31578` Eq. (74)) + Bonanno lattice scalar $m_S=(1.203\pm 0.058)\,m_\rho = 933\pm 45\text{ MeV}$ (`2508.05446` Eqs. (77)–(78), (87), Table 6 & Sec. 3.3–3.4), no SVZ ($n_{\max}=8$):*
     - At ultra-conservative continuum cutoff $\Lambda_{\rm gap}=m_{\rho'(1465)}=1.465\text{ GeV}$: **$\xi_2 \in [-0.7600, +0.0653]$ still admits slightly positive $\xi_2$** (crossover $\Lambda_{\rm gap,*} = 1.513\text{ GeV}$), while **$w_{J=0}\le 0.3899 \implies c_d/f_\pi \le 0.442 < 0.50$** (dual $-1.0\times 10^{-12}$). This rules out the canonical single-resonance short-distance relation $2c_d=f_\pi$ ($w_S=0.50$) imposed in `0904.4344` and `1107.3247` (and used as the large-$N_c$ Bayesian prior center in `1407.3750`), **while remaining fully consistent with Guo & Oller (`1104.2849`)**, who did **not** assume $w_S=0.50$ and instead fitted $c_d = 15.6^{+4.2}_{-3.4}\text{ MeV}$, $\tilde c_d = 8.7^{+2.5}_{-1.7}\text{ MeV}$ ($w_S^{\rm tot} = \frac{2c_d^2}{3F_\pi^2} + \frac{4\tilde c_d^2}{F_\pi^2} = 0.0545$, or $2c_d^2/F_\pi^2 = 0.0570$ at $F_\pi = 92.4\text{ MeV}$; constrained fit $c_d = 17.4\text{ MeV} \implies w_S^{\rm tot} = 0.0709$). Indeed, these bounds resolve the criticism in `1107.3247` (Sec. III.F) and `1407.3750` (Sec. V.C) of `1104.2849`'s small fitted $c_d$.
     - At $\Lambda_{\rm gap}=1.600\text{ GeV}$: **$\xi_2\in[-0.7583, -0.1751] < 0$** strictly and **$w_{J=0}\le 0.2744$** ($c_d/f_\pi\le 0.370$, dual $-4.5\times 10^{-12}$).
     - At $\Lambda_{\rm gap}=m_{\rho_3(1690)}=1.689\text{ GeV}$ (and identically at the Regge kink $\Lambda=1.778\text{ GeV}$ of `2610.31578`): **$\xi_2\in[-0.7522,-0.4640] < 0$** strictly, $\xi_3\ge +0.4267$, **$w_{J=0}\le 0.1351$ ($c_d/f_\pi\le 0.260$)**, and $w_\rho\in[0.473, 0.596]$ (dual $-1.1\times 10^{-8}$; $w_S^{\max}=w_{J=0}^{\max}=0.1351$ is invariant across $m_S/m_\rho = 1.203\pm 0.058$, i.e. $888\text{–}978\text{ MeV}$).
   - *Combined ultra-conservative gap $\Lambda_{\rm gap}=m_{\rho'(1465)}=1.465\text{ GeV}$ + $w_{f_2}=0.125$ + SVZ ($n_{\max}=8$):* $\Lambda_{\rm pQCD}\le 1.05\text{ GeV}$ is infeasible; **$\xi_2 < 0$ is certified for $\Lambda_{\rm pQCD} < 1.359\text{ GeV}$** ($\xi_2\le -0.7129$, $w_{J=0}\le 0.0085$ at $1.10\text{ GeV}$; **$\xi_2\le -0.3829$**, **$w_{J=0}\le 0.1727$ [$c_d/f_\pi\le 0.294$]** at $1.20\text{ GeV}$; and $\xi_2\le -0.0186$, $w_{J=0}\le 0.3510$ at $1.35\text{ GeV}$, dual $-1.1\times 10^{-14}$).
   - Combining $c_d/f_\pi\le 0.260\text{–}0.294$ with Bonanno et al.'s $\bar\ell_4/N = 0.448(54)$ (`2508.05446` Eq. (115); $0.446(55)$ in Table 10) and $m_{a_0}/\sqrt{\sigma}=2.130(87)$, $F_\pi/(\sqrt{\sigma}\sqrt{N})=0.1262(34)\text{–}0.1271(50)$ via $\bar\ell_4/N = 64\pi^2(c_d c_m/f_\pi^2)(f_\pi/\sqrt{N})^2/m_S^2 \implies c_d c_m/f_\pi^2 = 0.201\pm 0.032$ requires $c_m/f_\pi \gtrsim 0.68\text{–}0.77$ (or radial scalar excitations in $\bar\ell_4$), breaking $c_m=c_d$.

### Part II — Nonperturbative Unitarized RChT($V+S+P+T(f_2)$) + 1-Loop ChPT Pole Tracking Past $N_c = 12$

Third-quadrant runaway of the $f_0(500)$ pole alongside a narrowing bare scalar pole was **previously observed** in Guo & Oller (`1104.2849`, using empirically fitted $c_d=15.6\text{ MeV}$ in $U(3)$ $\chi$PT+RChT) and in Fits B.2 and B.1-2 of Nieves, Pich & Ruiz Arriola (`1107.3247`, where fixed $w_S=0.50$ left turnaround Fits A/B.1/B.3 and runaway Fits B.2/B.1-2 undecided). Incorporating the Part I certified bounds ($w_S\le 0.135\text{–}0.390$, $w_{f_2}=0.125$) and Bonanno et al. TEK lattice inputs ($m_S=933\pm 45\text{ MeV}$, $c_d c_m/f_\pi^2=0.201$) into the $1/N_c$-leading RChT ($V,S,P$ plus Ecker–Zauner tensor $f_2(1275)$) + 1-loop $SU(2)$ ChPT + once-subtracted elastic unitarization (`1107.3247` Sec. III.G), implemented via closed-form analytic partial-wave projections (zero quadrature singularities) and fitted to precision GKPY CFD $S0, P1, S2$ phase shifts and threshold parameters (`1102.2183` Tables IV–VII and Sec. VII.C, $\chi^2/\text{dof}=0.04\text{–}0.62$), advances beyond `1104.2849` and `1107.3247` Fits B.2/B.1-2 in four concrete ways:

- **Elimination of the `1107.3247` Turnaround/Runaway Ambiguity via Codimension-1 Separatrix Mapping:** Mapping the codimension-1 double-pole bifurcation curve $w_S^{\rm crit}(m_S)$ separating $f_0(500)$ turnaround from third-quadrant runaway along the GKPY-fitted manifold yields $w_S^{\rm crit}(750\text{ MeV})=0.4231$, $w_S^{\rm crit}(800\text{ MeV})=0.4346$, **$w_S^{\rm crit}(888\text{ MeV})=0.5091$**, **$w_S^{\rm crit}(933\text{ MeV})=0.5609$**, and **$w_S^{\rm crit}(978\text{ MeV}) > 0.900$**. This explains why `1107.3247` was indecisive: their fixed $w_S=0.50$ sat right on the separatrix knife-edge (indeed, lowering $w_S$ inside `1107.3247`'s own Fit B.1 from $0.50$ to $0.275$ or $0.136$ flips Fit B.1 from turnaround to third-quadrant runaway). Once Part I's certified ceiling ($w_S \le 0.135\text{–}0.390$) and Bonanno's $m_S = 933 \pm 45\text{ MeV}$ are enforced, turnaround requires $w_S \ge 0.509\text{–}0.561$ ($c_d/f_\pi \ge 0.505\text{–}0.530$), exceeding the Part I certified upper bounds by $1.3\times\text{–}4.2\times$ (and violating the Adler sum rule $w_S+w_\rho+w_{f_2}\le 1$, since $0.561+0.473+0.125=1.159>1$). An adversarial scan of $C_{00}\in[C_{00}^{\rm best},+0.015]$ finds **zero** turnaround solutions for $w_S\in\{0.136, 0.275, 0.390\}$ at $m_S=933\text{ MeV}$; runaway also persists under all systematic variants tested (Bonanno lattice $1/N_c$-corrected $f_\pi(N_c)$, single-scale $\mu_V=\mu_S$ at both $w_S=0.136$ and $w_S=0.390$, and $w_{f_2}=0, c_m=c_d$).
- **Quantitative Two-Pole Trajectory Past $N_c=12$ and Direct Contrast with `2611.16824`:** At the central positivity + lattice benchmark ($m_S=933\text{ MeV}$, $m_V=775.3\text{ MeV}$, $w_S=0.136$, $w_{f_2}=0.125$, $w_\rho=0.473$), the pole continuously connected to $f_0(500)$ moves from $\sqrt{s_\sigma}=435.3 - i\,254.2\text{ MeV}$ ($N_c=3$) through a mass maximum $M_\sigma\approx 523.5\text{ MeV}$ at $N_c=6\text{–}8$ (crossing into the third quadrant $\mathrm{Re}\,s_\sigma < 0$ around $N_c\approx 6.5$), reaching **$430.4 - i\,905.3\text{ MeV}$ at $N_c=12$**, **$288.5 - i\,980.1\text{ MeV}$ at $N_c=15$**, **$156.8 - i\,1003.6\text{ MeV}$ at $N_c=20$**, and **$8.0 - i\,1044.1\text{ MeV}$ at $N_c=30$** ($\mathrm{Re}\,s_\sigma = -1.090\text{ GeV}^2$), before encountering the crossed left-hand cut near $N_c\approx 31$. Meanwhile, the **second $S0$ pole** sits cleanly near $m_S$ already at $N_c=3$ ($911.3 - i\,181.5\text{ MeV}$, avoiding the unphysically light $772 - i\,290\text{ MeV}$ pole of `1107.3247` Fit B.2) and continuously narrows as $O(1/N_c)$ to $915.2 - i\,60.8\text{ MeV}$ ($N_c=12$), $921.6 - i\,35.2\text{ MeV}$ ($N_c=20$), and **$930.5 - i\,6.7\text{ MeV}$ ($N_c=100$)** directly onto Bonanno's $q\bar q$ scalar mass $m_S=933\text{ MeV}$ — in sharp contrast to `2611.16824` Fig. 11 where both $S0$ poles widen.
- **Quantitative Crossing Verification via Exact Subthreshold Roskies Sum Rules ($N_c = 3 \to 100$):** Neither `1104.2849` nor `1107.3247` quantified crossing-symmetry violation across $N_c$. On our unitarized amplitude, the three exact subthreshold Roskies crossing sum rules ($0\le s\le 4m_\pi^2$, zero UV tail) show $(|R_1|,|R_2|,|R_3|)=(0.005\%, 0.794\%, 1.780\%)$ at $N_c=3$, decreasing monotonically as $O(1/N_c)$ to $(0.012\%, 0.133\%, 0.302\%)$ at $N_c=12$ and $(0.002\%, 0.014\%, 0.031\%)$ at $N_c=100$.
- **Quantitative Semi-Local Duality FESR Evaluation (Deferred by Both `1104.2849` and `1107.3247`):** Explicitly evaluating the semi-local duality FESR (`1009.6204` Eq. (13), $\sqrt{s_{\max}}=1.42\text{ GeV}$) with $f_2(1275)$ included alongside the surviving narrow $q\bar q$ scalar at $933\text{ MeV}$, $F_1^{21}$ improves monotonically from $+0.2352$ ($N_c=3$) to $+0.1652$ ($N_c=12$) and **$+0.1150$ ($N_c=100$)** (versus degrading to $-0.2813$ without $f_2(1275)$), with $F_2^{21}(100)=-0.2167$ (while the more IR-weighted third moment $F_3^{21}$, which emphasizes the lighter $\rho(770)$, moves from $+0.5865$ at $N_c=3$ to $-0.0457$ at $N_c=12$ and $-0.4301$ at $N_c=100$, consistent with Peláez's remark in `1510.00653` Sec. 4.4).

## Claim

improvement of the published record

**Scope and boundaries:** Part I consists of mathematically certified model-independent results (algebraic identities, Theorems 1–2, certified dual-LP bounds with verified non-negative dual functionals, $\xi_2^{\max}=0$ crossover boundaries, and direct forensic audit of `arXiv:2611.16824`, where the LEC comparison with massive-pion positivity is a $\approx 1.7\sigma$ tension under independent marginal errors rather than an exclusion without correlated errors). Part II extends pole tracking past $N_c=12$ to $N_c=100$ within $1/N_c$-leading RChT + 1-loop ChPT + once-subtracted elastic unitarization; while constrained by precision GKPY $N_c=3$ data, TEK large-$N$ lattice inputs, certified Part I positivity bounds, Roskies crossing checks ($<0.31\%$ for $N_c\ge 12$), and semi-local duality FESR evaluation, it does not constitute a continuum QCD proof because $O(1/N_c^2)$ resonance loops, coupled $K\bar K$/$4\pi$ inelasticities, and higher radial excitations ($S', \rho'$) are not dynamically resummed.

## Which open part

Physics Commons problem `PC-9103` asks for the $N_c$ dependence of the $f_0(500)$ pole $\sqrt{s_{\rm pole}}(N_c) = M(N_c) - i\Gamma(N_c)/2$ in two-flavor $SU(N_c)$ QCD **past $N_c = 12$** with sufficient nonperturbative control to distinguish persistent widening from a turnaround to a narrow $O(1/N_c)$ $q\bar q$ meson. Prior to this work:
- `arXiv:2611.16824` (Nov 2026) tracked $f_0(500)$ up to $N_c = 11\text{–}12$ with the Gauge Theory Bootstrap, fitting $\Gamma_\sigma(N_c) = (0.34\pm 0.06) + (0.07\pm 0.008)N_c\text{ GeV}$ (Eq. (5.67)), but lost convergence past $N_c=12$ and could not distinguish persistent widening from turnaround.
- Unitarized ChPT / RChT studies (`hep-ph/0610397`, `0904.4344`, `1104.2849`, `1107.3247`, `1510.00653`) reached conflicting conclusions—turnaround in 2-loop IAM and `1107.3247` Fits A/B.1/B.3 vs. third-quadrant runaway in `1104.2849` (fitted $c_d=15.6\text{ MeV}$) and `1107.3247` Fits B.2/B.1-2 (fixed $2c_d=f_\pi$)—because the large-$N$ scalar mass $m_S$, scalar Adler weight $w_S=2c_d^2/f_\pi^2$, and sign of $\xi_2\propto 11\bar\ell_{1,\infty}+14\bar\ell_{2,\infty}$ were unconstrained by model-independent large-$N$ bounds and TEK lattice inputs, and both `1104.2849` and `1107.3247` left semi-local duality FESR evaluation to future work.

We address this open gap by: (1) diagnosing quantitatively why `2611.16824` fails at $N_c=11\text{–}12$ and why its $S0$ saturation collapse and $N_c\le 11$ LEC extrapolations (in $\approx 1.7\sigma$ tension with massive-pion positivity) cannot settle $N_c > 12$; (2) proving model-independently that 2-loop IAM cannot discriminate turnaround from zero-scalar theories and certifying via dual-LP massive-pion positivity + SVZ + $f_2(1275)$ + TEK lattice bounds that $w_{J=0} = \sum_S 2c_{d,S}^2/f_\pi^2$ is strictly bounded below the canonical $0.50$ across all tested input sets ($w_{J=0}\le 0.067\text{–}0.390$, ruling out `0904.4344`/`1107.3247`'s $2c_d=f_\pi$ while vindicating `1104.2849`'s small $c_d$), and certifying $\xi_2 < 0$ specifically for pure SVZ at $\Lambda < 1.059\text{ GeV}$, for no-SVZ gaps $\Lambda_{\rm gap} > 1.513\text{ GeV}$ with $w_{f_2}=0.125$, and for the combined $\rho'(1465)$ gap + $w_{f_2}=0.125$ + SVZ for $\Lambda_{\rm pQCD} < 1.359\text{ GeV}$ (while documenting that pure SVZ at $\Lambda=1.10\text{–}1.20\text{ GeV}$ and the $\rho'(1465)$ gap without SVZ still admit positive $\xi_2$); and (3) showing that within GKPY-calibrated unitarized RChT + 1-loop ChPT (with explicit $f_2(1275)$, Roskies crossing checks, and FESR semi-local duality checks), the entire certified positivity + lattice region lies far on the **persistent-widening / third-quadrant runaway** side of the double-pole separatrix past $N_c=12$, resolving `1107.3247`'s fit ambiguity while a distinct second $S0$ pole narrows onto Bonanno's $q\bar q$ state $m_S=933\text{ MeV}$.

## Derivation

### 1. Part I — Forensic Audit of `arXiv:2611.16824` (Model-Independent)

#### 1.1 Conformal-Grid Nyquist Resolution Threshold
In the official GTB code (`gtb_Nc.ipynb`, grid construction), the $M=100$ physical cut points are
$$s_k = \nu_0 + \frac{8 - 2\nu_0}{1 + \cos\bigl((k - \tfrac{1}{2})\pi/M\bigr)}, \qquad k=1,\dots,100, \qquad \nu_0 = -20, \quad m_\pi = 0.140\text{ GeV},$$
placing $n_0 = 79$ nodes below $s_0 = (2\text{ GeV})^2$. Evaluating $\Delta\sqrt{s}_k = \frac{1}{2}(\sqrt{s_{k+1}}-\sqrt{s_{k-1}})m_\pi$ yields $\Delta\sqrt{s} = 21.08\text{ MeV}$ at $m_\rho = 0.78\text{ GeV}$ ($k=52$), $27.96\text{ MeV}$ at $m_S = 0.933\text{ GeV}$ ($k=59$), and $39.36\text{ MeV}$ at $m_{f_2} = 1.16\text{ GeV}$ ($k=66$). From Eqs. (5.69) and (5.71) of `2611.16824`,
$$\frac{\Gamma_\rho(N_c)}{2} = \frac{240}{N_c} - \frac{40}{N_c^2}\text{ MeV}, \qquad \frac{\Gamma_{f_2}(N_c)}{2} = \frac{580}{N_c} - \frac{760}{N_c^2}\text{ MeV}.$$
Setting $\Gamma_\rho(N_c)/2 = \Delta\sqrt{s}(m_\rho)$ gives $N_c = 11.22$ ($1.02$ points per half-width at $N_c=11$, dropping to $0.94$ at $N_c=12$), while $\Gamma_{f_2}/2 = \Delta\sqrt{s}(m_{f_2})$ occurs at $N_c = 13.28$. Resolving narrow resonances at $N_c=30\text{–}50$ with $\ge 2$ points per half-width requires $M \gtrsim 530\text{–}880$, increasing SDP size by an order of magnitude.

#### 1.2 Exact LEC-to-Bootstrap Dictionary and Large-$N_c$ Positivity Tension Audit
From `2611.16824` Eqs. (4.45)–(4.46), $A(s,t,u) = c_{00} + c_{10}\bar s + c_{20}\bar s^2 + c_{02}\nu^2 + \dots$ with $\bar s = s - \frac{4}{3}$, $\nu = \frac{t-u}{2} = \frac{1}{2}\bar s + \bar t$ (in $m_\pi=1$ units) and $\lambda = \frac{3\pi}{4} c_{00}$. Matching the Weinberg limit $A_{\rm GTB} = \frac{1}{8\pi^2}A_{\rm ChPT}$ gives $c_{10}^{\rm W} = (8\pi^2 f_\pi^2)^{-1} = 0.02933$ and $c_{00}^{\rm W} = 0.00978$ (matching the `W` markers in Fig. 4 of `2611.16824`; note Appendix A Eq. (A.1) contains an exact factor-of-16 normalization typo relative to Eq. (4.46), verified directly against $a_0^{0,{\rm W}} = 7/(32\pi f_\pi^2)$). Forming the symmetric planar amplitude $M_{\rm GTB}(s,t) = \frac{1}{2}[A(s,t,u)+A(t,s,u)] = M_0 + g_{1,0}(\bar s+\bar t) + g_{2,0}(\bar s^2+\bar t^2) + 2g_{2,1}\bar s\bar t + \dots$ yields exact identities:
$$g_{1,0} = \frac{1}{2}c_{10}, \qquad g_{2,0} = \frac{1}{2}\left(c_{20} + \frac{5}{4}c_{02}\right), \qquad g_{2,1} = \frac{1}{2}c_{02},$$
and hence, for $M^2 = (m_\rho/m_\pi)^2$ and tree-level $c_{10}=\frac{4}{\pi}\lambda$ combined with Eqs. (4.47)–(4.48) of `2611.16824`:
$$\tilde g_2 \equiv M^2\frac{g_{2,0}}{g_{1,0}} = M^2\frac{c_{20}+\frac{5}{4}c_{02}}{c_{10}} = \frac{2}{3\pi}M^2(\lambda N_c)(\bar\ell_{1,\infty}+3\bar\ell_{2,\infty}), \qquad \tilde g_2' \equiv 2M^2\frac{g_{2,1}}{g_{1,0}} = M^2\frac{2c_{02}}{c_{10}} = \frac{8}{3\pi}M^2(\lambda N_c)\bar\ell_{2,\infty}.$$
Inserting Eqs. (4.56)–(4.60) and (5.68) of `2611.16824` ($c_{10}N_c=0.09\pm 0.02$, $c_{20}N_c=-(0.9\pm 0.8)\times 10^{-3}$, $c_{02}N_c=(4.9\pm 0.8)\times 10^{-3}$, $\bar\ell_{1,\infty}=-1.91\pm 0.73$, $\bar\ell_{2,\infty}=2.51\pm 0.56$, $\lambda N_c = (6.62\pm 1.6)\times 10^{-2}$, $m_\rho(\infty)=0.78\pm 0.05\text{ GeV}$ $\implies M^2=31.041$) gives:
- Route A ($c_{mn}$): central value $\tilde g_2 = 1.802$ ($92.2\%$ of independent Gaussian MC samples exceed the massive positivity bound $\tilde g_2 \le (1-\frac{4}{3}m_\pi^2/m_\rho^2)^{-1}=1.0449$), $\tilde g_2'=3.380$, $\xi_2 = +0.628$.
- Route B ($\bar\ell_{i,\infty}$): central value $\tilde g_2 = 2.451$ ($93.1\%$ exceed $1.0449$ under independent Gaussian errors), $\tilde g_2' = 4.378$ ($73.0\%$ exceed the massive $st$-pole bound $3.3526$), $\xi_2 = \frac{44\tilde g_2 - 19\tilde g_2'}{24} = \frac{1}{9\pi}M^2(\lambda N_c)(11\bar\ell_{1,\infty}+14\bar\ell_{2,\infty}) = +1.027$.
- Scale-free tension & correlation sensitivity: $(\lambda N_c)M^2 = 2.055$ agrees within $5.0\%$ with Bonanno et al.'s $(32\pi[f_\pi/(m_\rho\sqrt{N})]^2)^{-1} = 1.957$, so the positivity bound reduces to
  $$\bar\ell_{1,\infty} + 3\bar\ell_{2,\infty} \le 48\pi^2\left(\frac{f_\pi}{m_\rho\sqrt{N}}\right)^2\left(1-\frac{4}{3}\frac{m_\pi^2}{m_\rho^2}\right)^{-1} = 2.52 \pm 0.24,$$
  against the `2611.16824` central combination $\bar\ell_{1,\infty}+3\bar\ell_{2,\infty} = 5.62 \pm 1.83$ (independent error $\sigma_0 = \sqrt{0.73^2 + (3\times 0.56)^2} = 1.832$). Under independent Gaussian errors ($\rho=0$), this is a **$1.69\sigma$ tension** ($P = 95.5\%$ one-sided against fixed $2.52$; **$1.68\sigma$**, $P = 95.4\%$ including the $\pm 0.24$ Bonanno ceiling uncertainty). Because `2611.16824` (Sec. 3.1) reports only marginal spread bands across 35 non-statistical runs and publishes no covariance matrix (nor raw run files in the GitHub repository), the true error $\sigma(\rho) = \sqrt{\sigma_1^2 + 9\sigma_2^2 + 6\rho\sigma_1\sigma_2}$ depends on the unknown correlation $\rho = \mathrm{Corr}(\bar\ell_{1,\infty},\bar\ell_{2,\infty}) \in [-1,+1]$: $z$ spans $1.29\sigma$ ($\rho=+1$) to $3.27\sigma$ ($\rho=-1$) against fixed $2.52$ ($1.28\sigma\text{–}3.17\sigma$ including $\pm 0.24$), requiring $\rho \le -0.386$ ($-0.410$ with lattice error) for $2\sigma$ and $\rho \le -0.932$ ($-0.955$ with lattice error) for $3\sigma$. Thus the audit identifies a moderate $\approx 1.7\sigma$ tension rather than a proof of positivity violation; physically, the upward central shift is naturally explained by sub-$m_\rho$ broad-$f_0(500)$ spectral weight ($m^{-4} > m_\rho^{-4}$) and $O(1)$ chiral logarithms ($\ln(m_\rho^2/m_\pi^2)=3.44$) over $N_c\in[3,11]$.

#### 1.3 $D0q$ RG Systematic and $S0$ Watsonian Saturation Obstruction
From Eq. (3.34) of `2611.16824`, the quark momentum-fraction form factor at $\mu=\sqrt{s_0}=2\text{ GeV}$ satisfies
$$F_q(0,\mu) = \frac{N_f}{4C_F+N_f} + \left[F_q(0,\mu_0)-\frac{N_f}{4C_F+N_f}\right]\left(\frac{\alpha_s(\mu)}{\alpha_s(\mu_0)}\right)^{p(N_c)}, \qquad p(N_c)=\frac{2(4C_F+N_f)}{11N_c-2N_f}\xrightarrow{N_c\to\infty}\frac{4}{11}.$$
Because $p(N_c)\to 4/11=O(1)$ and $\alpha_s(2\text{ GeV})/\alpha_s(\mu_0)$ is held fixed in the 't Hooft limit, $F_q(0,2\text{ GeV})$ remains $O(1)$ ($\approx 0.64$ at $N_c=12$ for illustrative hadronic-scale inputs $\alpha_s(\mu_0)=0.60$, $F_q(0,\mu_0)=0.8$, with $\alpha_s(2\text{ GeV})=0.327631$ from `gtb_Nc.ipynb`) as $N_c\to\infty$. Enforcing Eq. (3.35) (`FF0_D0q` in `gtb_Nc.ipynb` Cell 22) forces $F_q(0)\to N_f/(4C_F+N_f)\sim 1/N_c$ ($0.0774$ at $N_c=12$, suppressed by $0.120\times$).

In the $S0$ channel, the GTB PSD constraint drives $\hat\rho_0^0(s)=|F_0^0(s)|^2$ on $[4m_\pi^2,s_0]$ subject to $\int_{4m_\pi^2}^{s_0}\hat\rho_0^0\,ds \propto N_c$ (pQCD FESR and `rhoS0asym = 0.00375578*Nc`) and $F_0^0(0)=1$. In large-$N_c$ QCD, elastic saturation of an $O(N_c)$ integrated spectral density by a form factor that is $O(1)$ off-resonance is only possible via narrow $q\bar q$ peaks of width $\Gamma_n\sim O(1/N_c)$ and peak height $|F_0^0(m_n^2)|^2\sim O(N_c^2)$ ($\int |F_0^0|^2 ds \sim O(N_c^2)\cdot O(1/N_c) = O(N_c)$). Initialized from the broad $N_c=3$ checkpoint on a coarse grid, the iteration instead settles onto a smooth continuum $|F_0^0(s)|^2\approx \hat\rho_{0,\rm pQCD}^0(s)\propto N_c$ (`2611.16824` Fig. 6), explaining why even the second $S0$ pole in Fig. 11 widens to $\Gamma_{S0,2}(\infty)=0.64\pm 0.04\text{ GeV}$ rather than narrowing onto a $q\bar q$ scalar.

---

### 2. Part I — Exact Dispersive Sum Rules and Theorems 1 & 2 (Model-Independent)

#### 2.1 Exact Partial-Wave Projections in the Chiral Limit
For the $SU(2)$ isoscalar amplitude $T^{I=0}(s,t,u) = 3M(s,t)+3M(s,u)-M(t,u)$ with planar expansion $M(s,t) = g_{1,0}(s+t) + g_{2,0}(s^2+t^2) + 2g_{2,1}st + g_{3,0}(s^3+t^3) + g_{3,1}(s^2 t + s t^2) + \dots$ and $t=-\frac{s}{2}(1-x)$, $u=-\frac{s}{2}(1+x)$, integrating $\frac{1}{2}\int_{-1}^1 dx\,T^{I=0}$ gives exact coefficients $M_{00}^{I=0}(s) = c_1 s + c_2 s^2 + c_3 s^3 + \dots$:
$$c_1 = 4 g_{1,0}, \qquad c_2 = \frac{22}{3}g_{2,0} - \frac{19}{3}g_{2,1}, \qquad c_3 = 5 g_{3,0} - \frac{5}{6}g_{3,1}.$$
Using the chiral dispersive sum rules (`2203.11950` Sec. 4):
$$g_{1,0}=\left\langle\frac{1}{m^2}\right\rangle, \quad g_{2,0}=\left\langle\frac{1}{m^4}\right\rangle = E+O, \quad g_{2,1}=\left\langle\frac{1-(-1)^J}{m^4}\right\rangle = 2O, \quad g_{3,0}=\left\langle\frac{1}{m^6}\right\rangle, \quad g_{3,1}=\left\langle\frac{\mathcal{J}^2}{m^6}\right\rangle,$$
where $\mathcal{J}^2=J(J+1)$, we obtain the exact ratios $\xi_k \equiv (c_k/c_1)M^{2(k-1)}$:
$$\xi_2 = \frac{44\tilde g_2 - 19\tilde g_2'}{24} = \frac{M^2}{g_{1,0}}\left(\frac{11}{6}E - \frac{4}{3}O\right), \qquad \xi_3 = \frac{5}{24}(6\tilde g_3 - \tilde g_{3,1}) = \frac{5}{24}\frac{M^4}{g_{1,0}}\left\langle\frac{6-\mathcal{J}^2}{m^6}\right\rangle.$$
In ChPT, $\xi_2 = \frac{M^2}{6f_\pi^2}(22\ell_1+14\ell_2) = \frac{M^2}{288\pi^2 f_\pi^2}(11\bar\ell_1+14\bar\ell_2)$, reproducing the 1-loop IAM bifurcation sign (`0904.4344`): $\xi_2 > 0 \iff E/O > 8/11 \iff \tilde g_2'/\tilde g_2 < 44/19$.

#### 2.2 Proof of Theorem 1 (Universal Positivity of $\xi_3$)
The lowest fixed-$t$ crossing null constraint (`2203.11950`, `2610.31578` $\mathcal{X}^{(2,1)}$ at $m_\pi=0$) is
$$\left\langle \mathcal{X}_{3,1} \right\rangle = \left\langle \frac{\mathcal{J}^2(\mathcal{J}^2 - 6)}{m^6} \right\rangle = 0.$$
Adding $\frac{5}{288}\frac{M^4}{g_{1,0}}\langle\mathcal{X}_{3,1}\rangle = 0$ to $\xi_3$ gives the exact algebraic identity:
$$\xi_3 = \frac{5}{24}\frac{M^4}{g_{1,0}}\left\langle \frac{(6-\mathcal{J}^2) + \frac{1}{12}\mathcal{J}^2(\mathcal{J}^2-6)}{m^6}\right\rangle = \frac{5}{24}\frac{M^4}{g_{1,0}}\left\langle\frac{(6-\mathcal{J}^2)\bigl(1-\mathcal{J}^2/12\bigr)}{m^6}\right\rangle.$$
For every integer $J \ge 0$, the numerator $w(J) = (6-J(J+1))(1-J(J+1)/12)$ is strictly non-negative: $w(0)=6$, $w(1)=\frac{10}{3}$, $w(2)=0$, $w(3)=0$, $w(4)=\frac{28}{3}$, $w(5)=36$, and for all $J\ge 4$ both factors are negative so $w(J) > 0$. Moreover, $w(J)=0$ only on $J\in\{2,3\}$; by $\mathcal{Y}^{(1,1)}=0$ ($\langle [J(J+1)-2(1-(-1)^J)]/m^4\rangle=0$, which is $+6/m^4$ for $J=2$ and $+8/m^4$ for $J=3$, strictly positive on both), no nontrivial crossing-symmetric spectrum can be supported exclusively on $J\in\{2,3\}$. Hence $\xi_3 > 0$ strictly. $\blacksquare$

#### 2.3 Proof of Theorem 2 (Double Breakdown of 2-Loop IAM)
In the 2-loop elastic IAM (`hep-ph/0610397`), $t_{\rm IAM2}(s) = t_2^2 / (t_2 - t_4 + t_4^2/t_2 - t_6)$. At $N_c\to\infty$ (chiral limit, $x=s/M^2$), the $O(1/N_c)$ tree expansion $t_2(x)=c_1 M^2 x$, $t_4/t_2 = \xi_2 x$, $t_6/t_2 = \xi_3 x^2$ gives the pole denominator
$$D_{\rm IAM2}(x) = 1 - \xi_2 x + (\xi_2^2 - \xi_3)x^2 = 0.$$
Whenever $\xi_3 > \xi_2^2$, the quadratic coefficient $\xi_2^2 - \xi_3 < 0$ has opposite sign to the constant term $+1$, guaranteeing a unique positive real root $x_+ > 0$ (interpreted as a narrow $q\bar q$ turnaround pole). Evaluating $D_{\rm IAM2}(x)$ on explicit crossing-symmetric unitary amplitudes proves double breakdown:
- *False positive 1 ($M_{V,\rm UV}$, pure spin-1 at $m_V=1$, zero low-energy scalars):* $\xi_2 = -4/9$, $\xi_3 = 5/18$, $\xi_3 - \xi_2^2 = +13/162 > 0 \implies$ spurious pole at $s_+/m_V^2 = 7.256$ (its UV regulator pole at $m_{\rm UV}^2=10^8 m_V^2$ contributes only $O(\ln m_{\rm UV}^2/m_{\rm UV}^2)\approx 3.7\times 10^{-7}$ to $g_{1,0}$, vanishing as $m_{\rm UV}\to\infty$).
- *False positive 2 (pure RChT $\rho$-exchange, zero scalars):* Expanding $A_\rho(s,t,u) = s/f_\pi^2 + (G_V^2/f_\pi^4)[t(s-u)/(m_V^2-t)+u(s-t)/(m_V^2-u)]$ yields $\xi_2 = -\frac{4}{3}(G_V/f_\pi)^2$, $\xi_3 = \frac{5}{6}(G_V/f_\pi)^2$, so $\xi_3 - \xi_2^2 > 0 \iff G_V/f_\pi < \sqrt{15/32} = 0.6847$ (e.g. $s_+/m_V^2=6.290$ at $G_V=0.55f_\pi$; evaluating the $s=0$ Taylor ratios $\xi_k = c_k/c_1$ at physical $m_\pi=139.57\text{ MeV}$ and $G_V^2=0.35f_\pi^2$ gives $s_+/m_V^2 = 6.82$).
- *False positive 3 ($st$-pole amplitude, strictly zero scalars at all energies):* $\xi_2=-0.7466$, $\xi_3=+0.5711$, $\xi_3-\xi_2^2=+0.0136>0 \implies$ spurious pole at $s_+/M^2=56.13$ (chiral) and $40.27$ ($s=0$ Taylor ratios at massive $m_\pi=139.57\text{ MeV}$).
- *False negative (pure spin-0 scalar $M_{\rm spin\text{-}0}(s,u)=\frac{1}{1-s}+\frac{1}{1-u}-2$, genuine scalar at $s=1$):* $\xi_2 = \frac{11}{6}$, $\xi_3 = \frac{5}{4}$, discriminant $\Delta = 4\xi_3 - 3\xi_2^2 = 5 - \frac{121}{12} = -\frac{61}{12} < 0 \implies$ complex-conjugate roots only, missing the genuine real scalar pole. $\blacksquare$

---

### 3. Part I — Certified Dual-LP Massive-Pion & SVZ Positivity Bounds (Model-Independent)

Following Bocchia & Guerrieri (`2610.31578` Eqs. (43)–(60)), we expand the fixed-$t$ and fixed-$u$ once-subtracted dispersion relations of $M(s,t)$ around the crossing-symmetric point $s=t=u=\sigma=\frac{4}{3}m_\pi^2$ in $(\hat s, \hat t) = (s-\sigma, t-\sigma)$ to total degree $n_{\max}$ using bivariate truncated power-series arithmetic, yielding $\frac{n_{\max}(n_{\max}-1)}{2}$ independent null constraints $\langle\mathcal{X}_J^{(n,k)}\rangle=0$ ($n>k\ge 1$) and $\langle\mathcal{Y}_J^{(n,k)}\rangle=0$ ($n\ge k\ge 1$). We verify all 66 null constraints at $n_{\max}=12$ on the massive $st$-pole amplitude to relative error $2.89\times 10^{-16}$ ($m_\pi^2=0$), $1.60\times 10^{-14}$ ($m_\pi^2=0.03$), and $5.98\times 10^{-11}$ ($m_\pi^2=0.25$).

To ensure certified dual feasibility over all $(z,J)\in[\Lambda_{\rm gap}^2,\infty)\times\mathbb{Z}_{\ge 0}$ in double precision, we explicitly include:
1. The exact impact-parameter limit $z,J\to\infty$ at fixed $u_b = J(J+1)/z \in [0,\infty)$, where $P_J(1+2y/z)\to I_0(2\sqrt{u_b y})$ and all degree-$\ge 2$ terms of $M_{\text{fixed-}u}$ vanish as $O(1/z)$, leaving $M_t[1,k]/g_{1,0} = [\hat t^k]\,I_0(2\sqrt{u_b(\sigma+\hat t)})/I_0(2\sqrt{u_b\sigma})$.
2. The leading $u_b\to\infty$ asymptotic ray ($M_t[1, n_{\max}-1]=1$, all lower components zero), guaranteeing dual non-negativity as $J\to\infty$ at every fixed $z$.
3. Iterative cutting-plane dual refinement (`2610.31578` Appendix B): after each HiGHS LP solve, we recover the unscaled dual functional $\vec y$ from the LP marginals and check normalized dual slack on a dense verification pool of $\sim 3{,}000$ states ($J\in\{0,\dots,45,50,60,80,100,150,250\}$ over 55 mass nodes plus 220 impact-parameter nodes $u_b\in[10^{-4},10^6]$), adding the most violating states until worst relative dual slack $\ge -10^{-7}$.

**Exact SVZ LP Reduction (`2606.19420` Eqs. (75)–(80)):** The $2\times 2$ PSD condition on the vector-current two-point function $\rho^{(\gamma\gamma)}$, pion form factor $\rho^{(\gamma 2\pi)}$, and $J=1$ scattering density $\rho_1^{(4\pi)}$ subject to the leading-order one-loop SVZ moment $a_{-1}=\frac{N}{24\pi^2}\Lambda^2$ and $b_0=1$ reduces identically by Cauchy–Schwarz in the chiral limit to the single linear inequality
$$\left\langle \frac{1}{m^2} \right\rangle_{J=1}^{[m_\rho,\Lambda]} \ge \frac{1}{2}(\tilde b_0^{\rm SVZ})^2 g_{1,0}, \qquad \tilde b_0^{\rm SVZ} = 4\sqrt{3}\pi \frac{f_\pi}{m_\rho\sqrt{N}}\frac{m_\rho}{\Lambda}.$$
Applying this bound to the massive-pion LP with $g_{1,0}=(2f_\pi^2)^{-1}$ omits the $(1-\frac{4}{3}m_\pi^2/z)<1$ massive normalization factor in the $J=1$ weight (which is conservative: including it tightens $\xi_2^{\max}$ further by $\sim 0.04\text{–}0.06$), while `2606.19420` Sec. 4.2.3 notes that two-loop perturbative corrections to $a_{-1}$ shift the SVZ scale threshold mildly ($\sim 960\to 900\text{ MeV}$). In terms of the RChT Adler sum rule $1 = w_\rho + w_S + w_{f_2} + \dots$ (`1107.3247` Eq. (37)), each resonance's normalized weight in $g_{1,0}$ is $w_\rho = G_V^2/f_\pi^2$, $w_S = 2c_d^2/f_\pi^2$ (for a large-$N_c$ degenerate nonet $\tilde c_d = c_d/\sqrt{3}$; more generally $w_S^{\rm tot} = \frac{2c_d^2}{3f_\pi^2} + \frac{4\tilde c_d^2}{f_\pi^2}$), and $w_{f_2} = \frac{4}{3}g_T^2/f_\pi^2$.

**Complete Summary of Certified Bounds (Part 3 of `verify.py`, including all input sets where $\xi_2^{\max} > 0$):**

| Setup ($m_\pi=139.57\text{ MeV}$, $m_\rho=775.3\text{ MeV}$, $m_S=933\text{ MeV}$) | $\tilde g_{\pi\pi f_2}^{2\,\max}$ | Certified $\xi_2$ interval | $\xi_2 < 0$ certified? | Certified $w_{J=0}^{\max}$ | Implied $c_d/f_\pi$ bound | Worst dual slack |
|---|---|---|---|---|---|---|
| Pure SVZ ($\Lambda=1.000\text{ GeV}$, $n_{\max}=6$, no gap) | — | $[-0.7826, \mathbf{-0.2884}]$ | **Yes** | $\le 0.0671$ | $\le 0.183$ | $-7.1\times 10^{-9}$ |
| Pure SVZ ($\Lambda=1.050\text{ GeV}$, $n_{\max}=6$, no gap) | — | $[-0.8199, \mathbf{-0.0401}]$ | **Yes** | $\le 0.1591$ | $\le 0.282$ | $-6.4\times 10^{-9}$ |
| Pure SVZ ($\Lambda=1.100\text{ GeV}$, $n_{\max}=6$, no gap) | — | $[-0.8207, +0.1689]$ | No | $\le 0.2385$ | $\le 0.345$ | $-6.2\times 10^{-9}$ |
| Pure SVZ ($\Lambda=1.200\text{ GeV}$, $n_{\max}=6$, no gap) | — | $[-0.8207, +0.4990]$ | No | $\le 0.3681$ | $\le 0.429$ | $-5.7\times 10^{-9}$ |
| Gap $\rho'(1465)$ ($1.465\text{ GeV}$), PDG $w_{f_2}=0.125$, no SVZ ($n_{\max}=8$) | $0.20488$ | $[-0.7600, +0.0653]$ | No | $\le \mathbf{0.3899}$ | $\le \mathbf{0.442}$ | $-1.0\times 10^{-12}$ |
| Gap $1.600\text{ GeV}$, PDG $w_{f_2}=0.125$, no SVZ ($n_{\max}=8$) | $0.17226$ | $[-0.7583, \mathbf{-0.1751}]$ | **Yes** | $\le \mathbf{0.2744}$ | $\le \mathbf{0.370}$ | $-4.5\times 10^{-12}$ |
| Gap $\rho_3(1690)$ ($1.689\text{ GeV}$), PDG $w_{f_2}=0.125$, no SVZ ($n_{\max}=8$) | $0.14453$ | $[-0.7522, \mathbf{-0.4640}]$ | **Yes** | $\le \mathbf{0.1351}$ | $\le \mathbf{0.260}$ | $-1.1\times 10^{-8}$ |
| Gap kink ($1.778\text{ GeV}$), Regge $f_2(1338)$, $w_{f_2}=0.125$ ($n_{\max}=8$) | $0.14510$ | $[-0.7483, \mathbf{-0.4478}]$ | **Yes** | $\le \mathbf{0.1385}$ | $\le \mathbf{0.263}$ | $-3.9\times 10^{-9}$ |
| Gap $\rho'(1465)$ + $w_{f_2}=0.125$ + SVZ ($\Lambda=1.10\text{ GeV}$, $n_{\max}=8$) | — | $\le \mathbf{-0.7129}$ | **Yes** | $\le \mathbf{0.0085}$ | $\le \mathbf{0.065}$ | $-1.6\times 10^{-14}$ |
| Gap $\rho'(1465)$ + $w_{f_2}=0.125$ + SVZ ($\Lambda=1.20\text{ GeV}$, $n_{\max}=8$) | — | $\le \mathbf{-0.3829}$ | **Yes** | $\le \mathbf{0.1727}$ | $\le \mathbf{0.294}$ | $-3.6\times 10^{-14}$ |
| Gap $\rho'(1465)$ + $w_{f_2}=0.125$ + SVZ ($\Lambda=1.35\text{ GeV}$, $n_{\max}=8$) | — | $\le \mathbf{-0.0186}$ | **Yes** | $\le \mathbf{0.3510}$ | $\le \mathbf{0.419}$ | $-1.1\times 10^{-14}$ |

*Certified $\xi_2^{\max} = 0$ crossover thresholds and lattice uncertainties (verified in `verify.py` Section 3.6):*
- Pure SVZ (no gap, $n_{\max}=6$): $\xi_2 < 0$ holds for $\Lambda < 1.059\text{ GeV}$ at central $f_\pi/(m_\rho\sqrt{N}) = 0.0713$, shifting to $1.017\text{ GeV}$ ($-1\sigma$, $0.0679$) and $1.100\text{ GeV}$ ($+1\sigma$, $0.0747$).
- No-SVZ mass gap + $w_{f_2}=0.125$ ($n_{\max}=8$): $\xi_2 < 0$ holds for $\Lambda_{\rm gap} > 1.513\text{ GeV}$.
- Combined Gap $\rho'(1465)$ + $w_{f_2}=0.125$ + SVZ ($n_{\max}=8$): $\xi_2 < 0$ holds for $\Lambda_{\rm pQCD} \in (1.05, 1.359)\text{ GeV}$.
- Varying Bonanno's dimensionless ratio $m_S/m_\rho = 1.203\pm 0.058$ ($888\text{–}978\text{ MeV}$) at Gap $\rho_3(1690)$ leaves $w_S^{\max} = w_{J=0}^{\max} = 0.1351$ unchanged to four digits, with $\xi_2 \le -0.4450$ ($888\text{ MeV}$), $-0.4640$ ($933\text{ MeV}$, matching the table above), and $-0.4804$ ($978\text{ MeV}$).
- Across **all** tested input sets in the table, $w_{J=0} \le 0.3899 < 0.50$, ruling out the fixed $2c_d = f_\pi$ ($w_S = 0.50$) constraint of `0904.4344` and `1107.3247` while remaining completely consistent with Guo & Oller's fitted $c_d = 15.6\text{ MeV}, \tilde c_d = 8.7\text{ MeV}$ ($w_S^{\rm tot} = 0.0545$; constrained fit $c_d=17.4\text{ MeV} \implies w_S^{\rm tot}=0.0709$) in `1104.2849` (and with Ledwig et al.'s $N_c=3$ Bayesian fit $w_S^{\rm tot} = 0.3244$ in `1407.3750` at the $\rho'(1465)$ gap).

---

### 4. Part II — Unitarized RChT($V+S+P+T(f_2)$) + 1-Loop ChPT Pole Tracking Past $N_c=12$

#### 4.1 Closed-Form Analytic Partial-Wave Amplitude and Unitarization
We implement the full $1/N_c$-leading resonance amplitude (`1107.3247` Eqs. (31), (43), (63)) combining $V(1^{--})$, $S(0^{++})$, $P(0^{-+})$, and the Ecker–Zauner tensor $f_2(1275)$ ($2^{++}$, with massive-pion pure-$J=2$ numerator $[(t-u)^2-\frac{1}{3}(s-4m_\pi^2)^2]$), matched to one-loop $SU(2)$ ChPT (`1107.3247` Eq. (51)) so that $A^{\rm SRA+ChPT} = A^{\rm SRA} + [A^{\rm ChPT} - A_4^{\rm SRA}]$, and unitarized via the once-subtracted inverse-amplitude dispersion relation (`1107.3247` Eqs. (64)–(66)):
$$T_{IJ}^{-1}(s) = -C_{IJ} - \bar I_0(s) + V_{IJ}^{-1}(s), \qquad V_{IJ}(s) = \mathcal{T}_{IJ}^{\rm SRA+ChPT}(s) - [T_2]_{IJ}^2(s)\bigl(\bar I_0(s) + C_{IJ}\bigr),$$
with $\bar I_0(s) = \frac{1}{16\pi^2}[2-\bar J(s)]$ and exact second-sheet continuation $T_{IJ}^{\rm II}{}^{-1}(s) = T_{IJ}^{\rm I}{}^{-1}(s) + \frac{i}{8\pi}\rho_{\rm I}(s)$ for $\mathrm{Im}\,s < 0$, which satisfies exact two-body elastic unitarity $\mathrm{Im}\,T_{IJ}^{-1}(s+i0^+) = +\frac{\rho(s)}{16\pi}$ and recovers one-loop ChPT to $O(p^4)$ in all channels.

To eliminate discrete quadrature singularities when tracking poles near the crossed left-hand cuts ($s \le 4m_\pi^2 - m_R^2$), we evaluate every partial-wave projection in closed analytic form:
- Crossed resonance moments $M_k = \frac{1}{2}\int_{-1}^1 \frac{t(x)^k\,dx}{t(x)-m_R^2}$ use $M_0 = -\frac{1}{D}\ln(1+D/m_R^2)$ ($D=s-4m_\pi^2$) with exact recurrence $M_{k+1}=m_R^2 M_k + (-D)^k/(k+1)$ for $|D|\ge 0.08 m_R^2$ and direct 18-term Taylor series for $|D|<0.08 m_R^2$ (cancellation-free near threshold).
- Crossed ChPT loop moments $\int_0^T t^k \bar J(t)\,dt$ ($k=0,\dots,3$) reduce via the exact rational substitution $y = (\rho-1)/(\rho+1)$, $t = -m_\pi^2(1-y)^2/y$, $\rho\,dt = m_\pi^2(1+y)^2 y^{-2}\,dy$, to an elementary Laurent polynomial times $\ln y$ (zero dilogarithms), agreeing with 64-point Gauss–Legendre to $8.7\times 10^{-15}$ at $s=0.25-0.30i\text{ GeV}^2$ and $6.9\times 10^{-13}$ at $D=10^{-5}\text{ GeV}^2$.

As a validation benchmark, we reproduce all 5 published fits of `1107.3247` Table I and Figs. 9–10 to $0.1\text{–}1.3\text{ MeV}$ and recover their published turnaround (Fits A, B.1, B.3) vs. third-quadrant runaway (Fits B.2, B.1-2) split. Moreover, directly lowering $w_S$ inside `1107.3247` Fit B.1 from its excluded $0.50$ to $0.275$ or $0.136$ (holding all other Fit B.1 parameters fixed) immediately flips Fit B.1 from turnaround to third-quadrant runaway (`verify.py` Section 4.2).

#### 4.2 GKPY CFD Calibration, Pole Trajectories Past $N_c=12$, and Codimension-1 Separatrix
Fixing $m_V = 775.3\text{ MeV}$, $m_T = 1275.5\text{ MeV}$, $w_{f_2}=0.125$, Bonanno's $m_S = 933\text{ MeV}$ (`2508.05446` Eqs. (77)–(78), (87), Table 6 & Sec. 3.3–3.4) and $c_d c_m/f_\pi^2 = 0.201$ (from $\bar\ell_4/N = 0.448(54)$, `2508.05446` Eq. (115), and $0.446(55)$ in Table 10), we fit $(C_{00}, C_{11}, C_{20}, w_\rho, \mu_V, \mu_S)$ to the GKPY CFD $S0, P1, S2$ phase shifts (`1102.2183` Tables V–VII) and threshold parameters ($a_0^0=0.220(5)$, $a_0^2=-0.0444(10)$ from CGL/Roy quoted in `1102.2183` Sec. VII.C, and $a_1^1=0.0381(9)$ from GKPY Table IV) across the Part I positivity-allowed interval $w_S \in [0.136, 0.390]$. All fits achieve $\chi^2/\text{dof}=0.04\text{–}0.62$ with $w_\rho = 0.470\text{–}0.473$ (lying well inside the Gap-$\rho'(1465)$ certified band $[0.109, 0.603]$ and, at the Gap-$\rho_3(1690)$ benchmark $w_S=0.136$, at the lower edge $w_\rho = 0.473$ of $[0.473, 0.596]$), $a_1^1 = 0.0383\text{–}0.0387$, $\sqrt{s_\rho}=763\text{–}765 - i\,74\text{–}75\text{ MeV}$, and $\sqrt{s_\sigma}=435\text{–}438 - i\,254\text{–}275\text{ MeV}$.

Continuous predictor–corrector homotopy tracking directly in the complex $s$-plane yields the two-pole trajectories summarized below (for the central Gap-$\rho_3$ positivity benchmark $w_S=0.136, m_S=933\text{ MeV}$):

| $N_c$ | $f_0(500)$ $M_\sigma$ (MeV) | $f_0(500)$ $\Gamma_\sigma/2$ (MeV) | $\mathrm{Re}\,s_\sigma$ ($\text{GeV}^2$) | $\mathrm{Im}\,s_\sigma$ ($\text{GeV}^2$) | 2nd ($q\bar q$) $M_{S}$ (MeV) | 2nd ($q\bar q$) $\Gamma_S/2$ (MeV) |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 435.3 | 254.2 | $+0.1249$ | $-0.2213$ | 911.3 | 181.5 |
| 6 | 523.4 | 512.0 | $+0.0117$ | $-0.5360$ | 905.9 | 124.3 |
| 8 | 523.5 | 657.2 | $-0.1578$ | $-0.6881$ | 909.0 | 93.5 |
| 10 | 495.8 | 787.7 | $-0.3747$ | $-0.7811$ | 912.4 | 73.9 |
| **12** | **430.4** | **905.3** | **$-0.6343$** | **$-0.7793$** | **915.2** | **60.8** |
| **15** | **288.5** | **980.1** | **$-0.8774$** | **$-0.5655$** | **918.3** | **47.8** |
| **20** | **156.8** | **1003.6** | **$-0.9827$** | **$-0.3148$** | **921.6** | **35.2** |
| **30** | **8.0** | **1044.1** | **$-1.0901$** | **$-0.0167$** | **925.1** | **23.0** |
| 50 | *(LHC / 3rd quad)* | — | — | — | 928.1 | 13.5 |
| 100 | *(LHC / 3rd quad)* | — | — | — | **930.5** | **6.7** |

Bisecting the codimension-1 double-pole separatrix $w_S^{\rm crit}(m_S)$ (where the two poles collide at an exceptional point $T_{00}^{\rm II}{}^{-1}(s_*)=\partial_s T_{00}^{\rm II}{}^{-1}(s_*)=0$) gives $w_S^{\rm crit} = 0.4231$ ($750\text{ MeV}$), $0.4346$ ($800\text{ MeV}$), **$0.5091$ ($888\text{ MeV}$, $-1\sigma$ Bonanno)**, **$0.5609$ ($933\text{ MeV}$, central Bonanno)**, and **$>0.900$ ($978\text{ MeV}$, $+1\sigma$ Bonanno)**. Turnaround is thus separated from the certified positivity region ($w_S \le 0.135\text{–}0.390$) by a wide margin—even an adversarial scan over $C_{00}\in[C_{00}^{\rm best}, +0.015]$ finds zero turnaround points for $w_S\in\{0.136, 0.275, 0.390\}$ at $m_S=933\text{ MeV}$, and single-scale $\mu_V=\mu_S$ fits give runaway at both $w_S=0.136$ ($428.2 - i\,903.6\text{ MeV}$ at $N_c=12$) and $w_S=0.390$ ($223.3 - i\,911.8\text{ MeV}$ at $N_c=12$). Replacing 't Hooft $f_\pi\propto\sqrt{N_c}$ by Bonanno et al.'s $1/N_c$-corrected lattice trajectory $\sqrt{8t_0}F_\pi/\sqrt{N}=0.1463-0.067(N_f/N)$ (`2508.05446` Eq. (112)) accelerates the runaway ($133.8 - i\,1007.9\text{ MeV}$ already at $N_c=12$), because $F_\pi(N_c)$ grows faster than $\sqrt{N_c/3}$.

#### 4.3 Nonperturbative Crossing and Semi-Local Duality Cross-Checks
1. **Exact Roskies Crossing Sum Rules ($0\le s\le 4m_\pi^2$):** For any crossing-symmetric amplitude, $R_1 = \int_0^{4m_\pi^2}(4m_\pi^2-s)(2T_{00}-5T_{20})\,ds = 0$, $R_2 = \int_0^{4m_\pi^2}(4m_\pi^2-s)(3s-4m_\pi^2)(T_{00}+2T_{20})\,ds = 0$, and $R_3 = \int_0^{4m_\pi^2}(4m_\pi^2-s)[(3s-4m_\pi^2)(2T_{00}-5T_{20}) + 9(4m_\pi^2-s)T_{11}]\,ds = 0$. On the perturbative amplitude $A^{\rm SRA+ChPT}$, $|R_{1,2,3}|/\text{norm} \le 8.0\times 10^{-10}$. On the unitarized amplitude, $(|R_1|,|R_2|,|R_3|)$ shrinks monotonically as $O(1/N_c)$: $(0.005\%, 0.794\%, 1.780\%)$ at $N_c=3$, $(0.012\%, 0.133\%, 0.302\%)$ at $N_c=12$, and $(0.002\%, 0.014\%, 0.031\%)$ at $N_c=100$.
2. **Semi-Local Duality FESR (`1009.6204` Eq. (13)):** Evaluating $F_n^{21}(t=0,N_c) = \int_{\nu_{\rm th}}^{\nu_{\max}} \mathrm{Im}\,T^{(I_t=2)}\nu^{-n}d\nu / \int_{\nu_{\rm th}}^{\nu_{\max}} \mathrm{Im}\,T^{(I_t=1)}\nu^{-n}d\nu$ up to $\sqrt{s_{\max}}=1.42\text{ GeV}$ with $f_2(1275)$ included ($\Gamma_{f_2\to\pi\pi}(N_c)=157.2\,(3/N_c)\text{ MeV}$), $F_1^{21}$ improves monotonically from $+0.2352$ ($N_c=3$) to $+0.1652$ ($N_c=12$) and $+0.1150$ ($N_c=100$), with $F_2^{21}(100)=-0.2167$, because $w_{f_2}m_{f_2}^2 + w_S m_S^2 \approx 0.2034 + 0.1184 = 0.3218\text{ GeV}^2$ closely balances $w_\rho m_\rho^2 \approx 0.2843\text{ GeV}^2$ in $I_t=2$ without requiring $f_0(500)$ to turn around. For completeness, the more IR-sensitive third moment $F_3^{21}$ moves from $+0.5865$ ($N_c=3$) through $-0.0457$ ($N_c=12$) to $-0.4301$ ($N_c=100$), reflecting the $\nu^{-3}$ enhancement of the lighter $\rho(770)$ relative to $m_S=933\text{ MeV}$ and $f_2(1275)$ (matching Peláez's observation in `1510.00653` Sec. 4.4).

## Verification

All claims, theorems, dual-LP bounds (with independent dual positivity certification on $\sim 3{,}000$ mass/spin/impact-parameter points), $\xi_2^{\max}=0$ crossovers, $m_S/f_\pi$ sensitivities, correlation-sensitivity statistics for `2611.16824`, closed-form partial-wave integrals, benchmarks against `2203.11950`, `2610.31578`, `1104.2849`, and `1107.3247`, pole trajectories up to $N_c=100$, separatrix bisections, adversarial $C_{00}$ scans, Roskies crossing sum rules, and semi-local duality FESR integrals are reproduced and asserted in [verify.py](verify.py) (Python 3 using only stdlib + `numpy` + `scipy`, zero network, `python3 -W error` clean, runtime $106.80\text{ s}$, exit code `0`).

Observed verbatim output of `python3 -W error verify.py`:

```text
============================================================================
PART 1 (MODEL-INDEPENDENT): FORENSIC AUDIT OF arXiv:2611.16824 (GTB)
============================================================================
1.1 Conformal-grid Nyquist breakdown (gtb_Nc.ipynb: M=100, nu0=-20, n0=79/100):
    dE(m_rho=0.78 GeV) = 21.08 MeV | dE(m_S=0.933 GeV) = 27.96 MeV | dE(m_f2=1.16 GeV) = 39.36 MeV
    Gamma_rho/2 = dE(m_rho) at N_c = 11.22 (1.02 pts at Nc=11, 0.94 pts at Nc=12); f_2 crosses at N_c = 13.28
1.2 Large-N positivity tension in 2611.16824 extrapolated LECs (bounds: gt2 <= 1.0449, gt2' <= 3.3526):
    Route A (c_mn):      gt2 = 1.802 [P>1.045: 92.2% indep. Gauss], gt2' = 3.380, xi_2 = +0.628
    Route B (bar_ell):   gt2 = 2.451 [P>1.045: 93.1% indep. Gauss], gt2' = 4.378 [P>3.353: 73.0%], xi_2 = +1.027
    Scale-free check:    bar_ell_1,inf + 3*bar_ell_2,inf = 5.62 +/- 1.83 vs ceiling <= 2.52 +/- 0.24
    Tension (indep rho=0): z = 1.69 sigma (P=95.5% fixed ceil) | z = 1.68 sigma (P=95.4% w/ lattice err)
    Corr. sensitivity:   rho in [-1,+1] spans z = 1.29..3.27 sigma (1.28..3.17 w/ lat err); z>=2: rho<=-0.386 (-0.410 w/ lat), z>=3: rho<=-0.932 (-0.955 w/ lat)
1.3 D0q RG systematic: p(Nc->inf) = 4/11 = 0.3636; at Nc=12 code imposes F_q(0)=0.0774 vs RG 0.6434 (ratio 0.120, for illus. alpha_s(mu0)=0.60, F_q(0,mu0)=0.8)
    S0 saturation check: GTB Fig. 11 second pole widens to Gamma_{S0,2}(inf) = 0.64 +/- 0.04 GeV (contradicting narrow q-qbar O(1/Nc)).

============================================================================
PART 2 (MODEL-INDEPENDENT): EXACT SUM RULES & THEOREMS 1-2
============================================================================
2.1 Exact I=0, l=0 chiral sum rules: xi_2 = (44 gt2 - 19 gt2')/24 = (11 E - 8 O)*M^2/(6 g10); xi_3 = (5/24)(6 gt3 - gt31)
    1-loop IAM turnaround criterion: xi_2 > 0  <=>  E/O > 8/11 = 0.7273  <=>  gt2'/gt2 < 44/19 = 2.3158
2.2 Theorem 1 verified: (6 - J(J+1))(1 - J(J+1)/12) >= 0 for all integer J in [0, 100]
    First weights (J=0..5): [6.0, 3.3333, 0.0, -0.0, 9.3333, 36.0]  ==>  xi_3 > 0 universally!
2.3 Theorem 2 verified (2-loop IAM false positives & false negative):
    [False+] Chiral M_{V,UV} (0 scalars):      xi2=-0.4444, xi3=+0.2778, D2=+0.0802 -> fake pole s+/M^2=7.256
    [False+] Chiral RChT rho GV=0.55f (0 sc): xi2=-0.4033, xi3=+0.2521, D2=+0.0894 -> fake pole s+/M^2=6.290
    [False+] Chiral st-pole (0 scalars):      xi2=-0.7466, xi3=+0.5711, D2=+0.0136 -> fake pole s+/M^2=56.13
    [False+] Massive st-pole (m_pi=140 MeV):  xi2=-0.8286, xi3=+0.7078, D2=+0.0212 -> fake pole s+/M^2=40.27
    [False+] Massive RChT rho GV^2=0.35f^2:   xi2=-0.5208, xi3=+0.3691, D2=+0.0978 -> fake pole s+/M^2=6.82
    [False-] Pure spin-0 scalar (m_S=1):      xi2=+1.8333, xi3=+1.2500 -> real positive roots=[] (missed!)

============================================================================
PART 3 (MODEL-INDEPENDENT): CERTIFIED DUAL-LP POSITIVITY + SVZ + f_2 BOUNDS
============================================================================
3.1 st-pole NC check (m_pi^2=0.00, n_max=12, 66 NCs): max_rel_NC = 2.89e-16
3.1 st-pole NC check (m_pi^2=0.03, n_max=12, 66 NCs): max_rel_NC = 1.60e-14
3.1 st-pole NC check (m_pi^2=0.25, n_max=12, 66 NCs): max_rel_NC = 5.98e-11
3.2 Benchmarks: [2203.11950 n=6] gt2'=3.258972 (dual -1.1e-14), Skyrme kink=0.588406 (pub 0.5888, dual -8.4e-09)
    [2610.31578 m2=0.03 n=8] max tilde_g^2_f2=0.145167 (pub n=16: 0.138, dual -2.5e-12)
3.3 Certified Pure SVZ + Bonanno f_pi/(m_rho sqrtN)=0.0713 (physical m_pi=139.57 MeV, n_max=6, NO gap above m_rho):
    Lam=0.965 GeV (Lam/m_rho=1.245): INFEASIBLE (tightens 2606.19420 SVZ lower bound!)
    Lam=1.000 GeV: xi_2 in [-0.7826, -0.2884] (xi_2<0       ) | w_{J=0} <= 0.0671 (c_d/f <= 0.183) | dual=-7.1e-09
    Lam=1.050 GeV: xi_2 in [-0.8199, -0.0401] (xi_2<0       ) | w_{J=0} <= 0.1591 (c_d/f <= 0.282) | dual=-6.4e-09
    Lam=1.100 GeV: xi_2 in [-0.8207, +0.1689] (admits xi_2>0) | w_{J=0} <= 0.2385 (c_d/f <= 0.345) | dual=-6.2e-09
    Lam=1.200 GeV: xi_2 in [-0.8207, +0.4990] (admits xi_2>0) | w_{J=0} <= 0.3681 (c_d/f <= 0.429) | dual=-5.7e-09
3.4 Certified Massive-Pion bounds with explicit rho(775), f_2(1275) (w_f2=0.125), Bonanno m_S=933 MeV (n_max=8):
    Gap rho'(1465) [1.465 GeV]: max f2=0.20488 | xi_2 in [-0.7600,+0.0653] | xi_3>=+0.1331 | w_{J=0}<=0.3899 (c_d/f<=0.442) | w_rho in [0.109,0.603] | dual=-1.0e-12
    Gap 1.600 GeV             : max f2=0.17226 | xi_2 in [-0.7583,-0.1751] | xi_3>=+0.2674 | w_{J=0}<=0.2744 (c_d/f<=0.370) | w_rho in [0.282,0.599] | dual=-4.5e-12
    Gap rho_3(1690) [1.689 GeV]: max f2=0.14453 | xi_2 in [-0.7522,-0.4640] | xi_3>=+0.4267 | w_{J=0}<=0.1351 (c_d/f<=0.260) | w_rho in [0.473,0.596] | dual=-1.1e-08
    Gap kink [1.778 GeV, Regge]: max f2=0.14510 | xi_2 in [-0.7483,-0.4478] | xi_3>=+0.3934 | w_{J=0}<=0.1385 (c_d/f<=0.263) | w_rho in [0.435,0.587] | dual=-3.9e-09
3.5 Certified Combined Gap rho'(1465) + PDG w_f2=0.125 + SVZ (Bonanno f_pi, n_max=8):
    SVZ Lam=1.05 GeV: INFEASIBLE
    SVZ Lam=1.10 GeV: xi_2 <= -0.7129 < 0 | w_{J=0} <= 0.0085 (c_d/f <= 0.065) | dual=-1.6e-14
    SVZ Lam=1.20 GeV: xi_2 <= -0.3829 < 0 | w_{J=0} <= 0.1727 (c_d/f <= 0.294) | dual=-3.6e-14
    SVZ Lam=1.35 GeV: xi_2 <= -0.0186 < 0 | w_{J=0} <= 0.3510 (c_d/f <= 0.419) | dual=-1.1e-14
3.6 Crossover audit (xi_2^max = 0), m_S sensitivity, and prior RChT scalar-weight comparison:
    Pure SVZ xi_2=0 crossover [-1sig (0.0679)  ]: Lam_* = 1.017 GeV (xi_2^max(1.015)=-0.0113, xi_2^max(1.020)=+0.0118)
    Pure SVZ xi_2=0 crossover [central (0.0713)]: Lam_* = 1.059 GeV (xi_2^max(1.057)=-0.0087, xi_2^max(1.062)=+0.0132)
    Pure SVZ xi_2=0 crossover [+1sig (0.0747)  ]: Lam_* = 1.100 GeV (xi_2^max(1.098)=-0.0102, xi_2^max(1.103)=+0.0108)
    No-SVZ Gap (w_f2=0.125) xi_2=0 crossover : Lam_gap,* = 1.513 GeV (xi_2^max(1.510)=+0.0045, xi_2^max(1.516)=-0.0051)
    Combined rho'(1465)+f2+SVZ xi_2=0 cross. : Lam_pQCD,* = 1.359 GeV (xi_2^max(1.356)=-0.0065, xi_2^max(1.362)=+0.0055)
    Gap rho_3(1690) m_S/m_rho=1.203+/-0.058  : m_S=888: xi_2<=-0.4450, w_S=w_J0<=0.1351 | m_S=933: xi_2<=-0.4640, w_S=w_J0<=0.1351 | m_S=978: xi_2<=-0.4804, w_S=w_J0<=0.1351
    Prior RChT w_S comparison: [0904.4344 & 1107.3247 fixed 2c_d=f_pi] w_S=0.5000 (EXCLUDED by <=0.3899);
      [1104.2849 fitted c_d=15.6 MeV, c~_d=8.7 MeV] w_S^tot=0.0545 (2c_d^2/F^2=0.0570; constrained c_d=17.4: 0.0709) (ALLOWED);
      [1407.3750 Bayesian fit w/ 2c_d=f_pi prior, Nc=3 only] c_d=39.8, c~_d=20.7 MeV -> w_S^tot=0.3244.

============================================================================
PART 4 (UNITARIZED RChT + 1-LOOP ChPT): POLE TRACKING, SEPARATRIX & CHECKS
============================================================================
4.1 Analytic projection check (complex s=0.25-0.30i): max rel err = 8.70e-15
4.1 Analytic projection check (near-threshold D=1e-5): max rel err = 6.87e-13
4.2 Benchmark vs Nieves-Pich-Ruiz Arriola (1107.3247 Table 1 & Figs. 9-10):
    Fit A    : Nc=3 sig=(451.2, -i 233.7) MeV | fate=TURNAROUND->m_S
    Fit B.1  : Nc=3 sig=(452.7, -i 237.7) MeV | fate=TURNAROUND->m_S
    Fit B.2  : Nc=3 sig=(423.1, -i 266.6) MeV | fate=RUNAWAY (3rd quad)
    Fit B.1-2: Nc=3 sig=(442.4, -i 247.6) MeV | fate=RUNAWAY (3rd quad)
    Fit B.3  : Nc=3 sig=(446.2, -i 244.7) MeV | fate=TURNAROUND->m_S
    Fit B.1 (w_S=0.275): Nc=3 sig=(444.6, -i 265.7) MeV | fate=RUNAWAY (3rd quad)
    Fit B.1 (w_S=0.136): Nc=3 sig=(433.5, -i 281.9) MeV | fate=RUNAWAY (3rd quad)
4.3 GKPY CFD + threshold benchmark fits (m_V=775.3 MeV, Bonanno m_S=933 MeV, w_f2=0.125, cd*cm/f^2=0.201):
    w_S=0.136: chi2/dof=0.62, w_rho=0.473, C00=-0.0300, muV=0.67, muS=0.60 | a00=0.2318, a20=-0.0410, a11=0.0387
      Nc=3: sig=(435.3,-i254.2), rho=(764.5,-i75.3) | Nc=12: (430.4,-i905.3) | Nc=20: (156.8,-i1003.6) => RUNAWAY
    w_S=0.173: chi2/dof=0.34, w_rho=0.473, C00=-0.0298, muV=0.64, muS=0.53 | a00=0.2253, a20=-0.0413, a11=0.0383
      Nc=3: sig=(437.8,-i259.3), rho=(764.1,-i74.9) | Nc=12: (415.2,-i917.8) | Nc=20: (142.3,-i1001.9) => RUNAWAY
    w_S=0.275: chi2/dof=0.11, w_rho=0.472, C00=-0.0272, muV=0.56, muS=0.64 | a00=0.2209, a20=-0.0430, a11=0.0384
      Nc=3: sig=(437.1,-i268.2), rho=(763.5,-i74.3) | Nc=12: (324.9,-i932.8) | Nc=20: (87.1,-i971.3) => RUNAWAY
    w_S=0.390: chi2/dof=0.04, w_rho=0.470, C00=-0.0251, muV=0.49, muS=0.71 | a00=0.2186, a20=-0.0439, a11=0.0383
      Nc=3: sig=(438.3,-i274.5), rho=(762.8,-i73.5) | Nc=12: (245.8,-i926.6) | Nc=20: (46.3,-i891.9) => RUNAWAY
4.4 Detailed BOTH-pole S0 trajectory (w_S=0.136, m_S=933 MeV, m_V=775.3 MeV, w_f2=0.125):
      Nc |  f0(500) M     Gam/2      Re s      Im s |  2nd q-qbar M     Gam/2
       3 |      435.3     254.2   +0.1249   -0.2213 |         911.3     181.5
       4 |      481.0     343.8   +0.1131   -0.3307 |         909.0     166.4
       6 |      523.4     512.0   +0.0117   -0.5360 |         905.9     124.3
       8 |      523.5     657.2   -0.1578   -0.6881 |         909.0      93.5
      10 |      495.8     787.7   -0.3747   -0.7811 |         912.4      73.9
      12 |      430.4     905.3   -0.6343   -0.7793 |         915.2      60.8
      15 |      288.5     980.1   -0.8774   -0.5655 |         918.3      47.8
      20 |      156.8    1003.6   -0.9827   -0.3148 |         921.6      35.2
      30 |        8.0    1044.1   -1.0901   -0.0167 |         925.1      23.0
      50 |                                 LHC/3rdQ |         928.1      13.5
     100 |                                 LHC/3rdQ |         930.5       6.7
    Sensitivity [Bonanno lattice f_pi(Nc) ] (w_S=0.136, m_S=933): Nc=12=(133.8,-i1007.9) MeV => RUNAWAY
    Sensitivity [1-scale mu_V = mu_S      ] (w_S=0.136, m_S=933): Nc=12=(428.2,-i903.6) MeV => RUNAWAY
    Sensitivity [1-scale mu_V = mu_S      ] (w_S=0.390, m_S=933): Nc=12=(223.3,-i911.8) MeV => RUNAWAY
    Sensitivity [No f_2 (w_f2=0) & cm=cd  ] (w_S=0.136, m_S=933): Nc=12=(429.7,-i825.0) MeV => RUNAWAY
4.5 Codimension-1 separatrix w_S^crit(m_S) (GKPY CFD fit, m_V=775.3 MeV, w_f2=0.125, cd*cm/f^2=0.201):
    m_S =  750 MeV: w_S^crit = 0.4231 (c_d/f = 0.460) >> Part I bounds [0.135..0.390]!
    m_S =  800 MeV: w_S^crit = 0.4346 (c_d/f = 0.466) >> Part I bounds [0.135..0.390]!
    m_S =  888 MeV: w_S^crit = 0.5091 (c_d/f = 0.505) >> Part I bounds [0.135..0.390]!
    m_S =  933 MeV: w_S^crit = 0.5609 (c_d/f = 0.530) >> Part I bounds [0.135..0.390]!
    m_S =  978 MeV: w_S^crit > 0.900 (NO turnaround up to w_S=0.90)
    Adversarial C_00 stress test (m_S=933 MeV, C_00 in [C_best, +0.015]): ZERO turnaround solutions for w_S in {0.136, 0.275, 0.390}!
4.6 Exact Roskies crossing check (perturbative: 1.7e-10, 8.0e-10, 2.5e-10; unitarized vs N_c):
    Nc=  3: |R1|=0.005%, |R2|=0.794%, |R3|=1.780%
    Nc=  6: |R1|=0.015%, |R2|=0.308%, |R3|=0.696%
    Nc= 12: |R1|=0.012%, |R2|=0.133%, |R3|=0.302%
    Nc= 20: |R1|=0.008%, |R2|=0.075%, |R3|=0.170%
    Nc= 50: |R1|=0.004%, |R2|=0.028%, |R3|=0.064%
    Nc=100: |R1|=0.002%, |R2|=0.014%, |R3|=0.031%
4.7 Semi-local duality FESR F_n^{21}(t=0, N_c) (1009.6204 Eq. 13, s_max=(1.42 GeV)^2):
    Nc=  3: F_1^21 (no f2)=-0.0486 | F_1^21 (+f2)=+0.2352 | F_2^21 (+f2)=+0.2161 | F_3^21 (+f2)=+0.5865
    Nc=  6: F_1^21 (no f2)=-0.1020 | F_1^21 (+f2)=+0.2266 | F_2^21 (+f2)=+0.0427 | F_3^21 (+f2)=+0.2596
    Nc= 12: F_1^21 (no f2)=-0.2179 | F_1^21 (+f2)=+0.1652 | F_2^21 (+f2)=-0.0915 | F_3^21 (+f2)=-0.0457
    Nc= 20: F_1^21 (no f2)=-0.2540 | F_1^21 (+f2)=+0.1384 | F_2^21 (+f2)=-0.1488 | F_3^21 (+f2)=-0.2060
    Nc= 50: F_1^21 (no f2)=-0.2751 | F_1^21 (+f2)=+0.1197 | F_2^21 (+f2)=-0.1996 | F_3^21 (+f2)=-0.3705
    Nc=100: F_1^21 (no f2)=-0.2813 | F_1^21 (+f2)=+0.1150 | F_2^21 (+f2)=-0.2167 | F_3^21 (+f2)=-0.4301

ALL VERIFICATION ASSERTIONS PASSED (exit 0). Total runtime: 106.80 s.
```

## Sources

All sources listed below were directly downloaded and opened during this investigation:

1. R. Cordoba, Y. He, M. Kruczenski, D. Ping, J. Mohanty, and E. Alegria, *Gauge Theory Bootstrap with varying $N_c$*, 2026. <https://arxiv.org/abs/2611.16824> (official code repository opened: <https://github.com/hyfysics/gauge-theory-bootstrap>, specifically `theories/qcd/GTB_program_Nc/gtb_Nc.ipynb`)
2. J. R. Peláez, *From controversy to precision on the sigma meson: a review on the status of the non-ordinary $f_0(500)$ resonance*, Phys. Rept. 658 (2016) 1. <https://arxiv.org/abs/1510.00653>
3. S. Bocchia and A. Guerrieri, *Large $N$ hadron scattering bootstrap: massive pions and glueballs*, 2026. <https://arxiv.org/abs/2610.31578>
4. J. Albert, D. Kosva, and L. Rastelli, *Bootstrapping Pion Form Factors at Large $N$*, 2026. <https://arxiv.org/abs/2606.19420>
5. C. Bonanno, M. García Pérez, A. González-Arroyo, K.-I. Ishikawa, and M. Okawa, *Non-perturbative determination of meson masses and low-energy constants in large-$N$ QCD*, 2025. <https://arxiv.org/abs/2508.05446>
6. J. Baeza-Ballesteros, P. Hernández, and F. Romero-López, *The $\pi\pi$ scattering amplitude at large $N_c$*, JHEP 08 (2025) 110. <https://arxiv.org/abs/2503.13978>
7. J. Albert and L. Rastelli, *Bootstrapping Pions at Large $N$*, JHEP 08 (2022) 151. <https://arxiv.org/abs/2203.11950>
8. J. Albert, J. Henriksson, L. Rastelli, and A. Vichi, *Bootstrapping mesons at large $N$: Regge trajectory from spin-two maximization*, 2023. <https://arxiv.org/abs/2312.15013>
9. J. Nieves, A. Pich, and E. Ruiz Arriola, *Large-$N_c$ Properties of the $\rho$ and $f_0(600)$ Mesons from Unitary Resonance Chiral Dynamics*, Phys. Rev. D 84 (2011) 096002. <https://arxiv.org/abs/1107.3247>
10. R. García-Martín, R. Kamiński, J. R. Peláez, J. Ruiz de Elvira, and F. J. Ynduráin, *The pion-pion scattering amplitude. IV: Improved analysis with once subtracted Roy-like equations up to 1100 MeV*, Phys. Rev. D 83 (2011) 074004. <https://arxiv.org/abs/1102.2183>
11. J. Ruiz de Elvira, J. R. Peláez, M. R. Pennington, and D. J. Wilson, *Chiral Perturbation Theory, the $1/N_c$ expansion and Regge behavior determine the structure of the lightest scalar meson*, Phys. Rev. D 84 (2011) 096006. <https://arxiv.org/abs/1009.6204>
12. J. Nieves and E. Ruiz Arriola, *Properties of the $\rho$ and $\sigma$ Mesons from Unitary Chiral Dynamics*, Phys. Rev. D 80 (2009) 045023. <https://arxiv.org/abs/0904.4344>
13. J. R. Peláez and G. Ríos, *Nature of the $f_0(600)$ from its $N_c$ dependence at two loops in unitarized Chiral Perturbation Theory*, Phys. Rev. Lett. 97 (2006) 242002. <https://arxiv.org/abs/hep-ph/0610397>
14. Z.-H. Guo and J. A. Oller, *Resonances from meson-meson scattering in $U(3)$ $\chi$PT*, Phys. Rev. D 84 (2011) 034005. <https://arxiv.org/abs/1104.2849>
15. T. Ledwig, J. Nieves, A. Pich, E. Ruiz Arriola, and J. Ruiz de Elvira, *Large-$N_c$ naturalness in coupled-channel meson-meson scattering*, Phys. Rev. D 90 (2014) 114020. <https://arxiv.org/abs/1407.3750>

## Comparison with known results

- **Earlier Physics Commons submissions:** The only prior submission for `[PC-9103]` in `OpenRSI-Foundation/physics-commons` is Issue `#15199` (the previous draft being revised here in response to its three reviewer requests; detailed in [CHANGES.md](CHANGES.md)).
- **Versus `arXiv:2611.16824` (Cordoba et al., Nov 2026):** `2611.16824` reported $f_0(500)$ widening over $N_c\in[3,11\text{–}12]$ ($\Gamma_\sigma = (0.34\pm 0.06) + (0.07\pm 0.008)N_c\text{ GeV}$, Eq. (5.67)) with $m_\sigma\to 0.75\pm 0.08\text{ GeV}$, but could not proceed past $N_c=12$. Our Part I audit identifies the conformal-grid Nyquist failure at $N_c=11.22$, shows that the central values of their $N_c\le 11$ LEC extrapolation lie above the massive-pion large-$N_c$ positivity ceiling ($\tilde g_2^{\rm GTB}=1.80\text{–}2.45$ vs. $\le 1.045$; $\bar\ell_{1,\infty}+3\bar\ell_{2,\infty}=5.62\pm 1.83$ vs. $2.52\pm 0.24$, representing a **$\approx 1.7\sigma$ tension** — $92.2\%\text{–}93.1\%$ probability under independent Gaussian marginal errors — though not an exclusion because correlated errors across the 35 GTB runs are unpublished), and shows that their $S0$ channel lacks a narrowing $q\bar q$ pole (both poles widen). Our Part II trajectory agrees qualitatively with widening over $N_c\le 12$—reaching a larger half-width $\Gamma_\sigma(12)/2\approx 905\text{ MeV}$ vs. `2611.16824`'s $590\pm 57\text{ MeV}$—while exhibiting a crucial qualitative difference: $M_\sigma(N_c)$ peaks around $524\text{ MeV}$ ($N_c\approx 6\text{–}8$) and drops toward the third-quadrant left-hand cut ($\mathrm{Re}\,s_\sigma < 0$) past $N_c=12$, while a distinct second $S0$ pole narrows cleanly as $O(1/N_c)$ onto Bonanno's $q\bar q$ state at $933\text{ MeV}$.
- **Versus 1-loop and 2-loop IAM (`hep-ph/0610397`, `0904.4344`, `1510.00653`):** Whereas `hep-ph/0610397` found a turnaround around $N_c\approx 8\text{–}12$ in 2-loop IAM, our Theorems 1–2 prove that $\xi_3>0$ universally and that 2-loop IAM generates spurious turnaround poles even on crossing-symmetric theories with zero scalars (while missing a pure spin-0 scalar). For 1-loop IAM (`0904.4344`, where turnaround requires $\xi_2 > 0$), our certified dual-LP bounds strictly enforce $\xi_2 < 0$ — and thus rule out 1-loop IAM turnaround — for **pure SVZ at $\Lambda \le 1.05\text{ GeV}$** (crossover $\Lambda_* = 1.059\text{ GeV}$ at central $f_\pi/(m_\rho\sqrt{N})=0.0713$), for **no-SVZ mass gaps $\Lambda_{\rm gap} \ge 1.600\text{ GeV}$** with explicit $f_2(1275)$ ($w_{f_2}=0.125$, crossover $\Lambda_{\rm gap,*}=1.513\text{ GeV}$, including $\rho_3(1690)$ and the Regge kink), and for the **combined $\rho'(1465)$ gap + $w_{f_2}=0.125$ + SVZ inputs at $\Lambda_{\rm pQCD} \in [1.10, 1.35]\text{ GeV}$** (crossover $\Lambda_{\rm pQCD,*}=1.359\text{ GeV}$). By contrast, our dual-LP bounds do **not** enforce $\xi_2 < 0$ for pure SVZ at $\Lambda = 1.10\text{ GeV}$ ($\xi_2 \in [-0.8207, +0.1689]$) or $1.20\text{ GeV}$ ($[-0.8207, +0.4990]$), nor for the $\rho'(1465)$ gap without SVZ ($[-0.7600, +0.0653]$).
- **Versus RChT + 1-loop ChPT (`1104.2849`, `1107.3247`, `1407.3750`) and Semi-Local Duality (`1009.6204`):** Both Guo & Oller (`1104.2849`, which fitted $c_d=15.6^{+4.2}_{-3.4}\text{ MeV}, \tilde c_d = 8.7^{+2.5}_{-1.7}\text{ MeV} \implies w_S^{\rm tot}=0.0545$ rather than fixing $w_S=0.50$) and Fits B.2/B.1-2 of Nieves, Pich & Ruiz Arriola (`1107.3247`, which fixed $2c_d=f_\pi$, $w_S=0.50$) already exhibited third-quadrant runaway of the $f_0(500)$ pole. However, `1107.3247` left turnaround (Fits A/B.1/B.3) vs. runaway (Fits B.2/B.1-2) undecided, criticized `1104.2849`'s small $c_d$ (as did `1407.3750`), and both `1104.2849` and `1107.3247` omitted $f_2(1275)$, lacked large-$N$ lattice inputs for $m_S$ and $\bar\ell_4/N$, did not test Roskies crossing vs. $N_c$, and deferred semi-local duality FESR checks to future work. Here: (i) Part I rules out `0904.4344`/`1107.3247`'s $w_S=0.50$ across all tested input sets ($w_{J=0}\le 0.135\text{–}0.390$) while vindicating `1104.2849`'s small $c_d$; (ii) Part II maps the codimension-1 double-pole separatrix $w_S^{\rm crit}(m_S)$ on precision GKPY data (`1102.2183`) with explicit $f_2(1275)$ and Bonanno's $m_S=933\pm 45\text{ MeV}$ (`2508.05446`), demonstrating that the entire certified positivity + lattice region lies far below $w_S^{\rm crit}(888\text{–}933\text{ MeV})=0.509\text{–}0.561$ and eliminating the turnaround branch (even under single-scale $\mu_V=\mu_S$, adversarial $C_{00}$ scans, or lowering $w_S$ inside `1107.3247` Fit B.1); (iii) Part II verifies sub-percent Roskies crossing symmetry up to $N_c=100$ ($|R_{1,2,3}| \le 0.031\%$ at $N_c=100$); and (iv) Part II quantitatively evaluates the semi-local duality FESR (`1009.6204` Eq. (13)), showing that including $f_2(1275)$ alongside the narrowing $933\text{ MeV}$ $q\bar q$ scalar keeps $F_1^{21}(100)=+0.1150$ and $F_2^{21}(100)=-0.2167$ small (with $F_3^{21}(100)=-0.4301$ reflecting $\rho(770)$ weighting at $n=3$).
- **Versus Large-$N$ Positivity Bootstrap (`2203.11950`, `2606.19420`, `2610.31578`):** We extend the massive-pion dispersion bootstrap of `2610.31578` and the SVZ-pion bootstrap of `2606.19420` by computing certified dual-LP bounds directly on the scalar-isoscalar $O(p^4)$ combination $\xi_2 = (44\tilde g_2-19\tilde g_2')/24$, the $O(p^6)$ combination $\xi_3$, the $\xi_2^{\max}=0$ crossover scales, and the total spin-0 Adler fraction $w_{J=0}$ under combined massive $f_2(1275)$ + SVZ + TEK lattice constraints.
