# PC-000531: Defining and Predicting Random Close Packing of Hard Spheres

## Result

We prove three mathematical results (algebraic, quadrature, stationary-phase, LP certificates) and run a 3D hard-sphere study ($N=128,256$; 45 packings) across 6 platforms (`P0`–`P5`: baseline, $10^{-14}\text{--}10^{-12}$ perturbations, `maxcor`/`gtol` shifts):

1. **Thm 1 (Null-$Q_1\text{--}Q_6$ FCC Polycrystal).**
   Let $(t_1,t_2,t_3)\approx(0.7504,0.1785,0.0711)$ solve $t^3-t^2+\frac{1}{5}t-\frac{1}{105}=0$, $\hat{\mathbf{u}}=(\sqrt{t_1},\sqrt{t_2},\sqrt{t_3})$, $R_0\hat{\mathbf{u}}=\hat{\mathbf{e}}_z$. A 7-grain FCC polycrystal ($L_g\gg\sigma$, $R_k=R_z(2\pi k/7)R_0$) gives $\phi\to\phi_{\mathrm{fcc}}=0.74048$ and $Q_1=\dots=Q_6=0$ ($<10^{-14}$), yet keeps global $Q_8=0.2348$, $Q_{10}=0.0045$, $Q_{12}=0.1965$, and radial $T\to 1$ (Torquato et al. 2000). Thus $Q_1\text{--}Q_6$ alone cannot bound $\phi<\phi_{\mathrm{fcc}}$ and $Q_6\not\equiv T$, without proving local metrics mandatory.

2. **Thm 2 ($C^2$-Contact Asymptotics of $\tau$ & Counterexample).**
   For isotropic 3D jammed packings ($z_e>0$, $F(x)=xh_{\mathrm{nc}}(x)$) with **(A1)** $F\in L^1\cap L^2(1,\infty)$, **(A2)** $h_{\mathrm{nc}}(x)=a(x)(x-1)^{-\alpha}+r(x)$ on $(1,1+\delta]$ ($\alpha\in(0,1/2)$, $a,r\in C^2([1,1+\delta])$, $c_\alpha=a(1)$, $b=r(1)$), **(A3)** $F\in W^{1,1}(1+\delta/2,\infty)$: $\tau=+\infty$, $\tau_{\mathrm{nc}}<\infty$ iff $\alpha<1/2$, and as $Q=K\sigma\to\infty$,
   $$\tau_{\mathrm{trunc}}(K)=\frac{z_e^2}{144\phi^2}\!\left(Q-\frac{\sin 2Q}{2}\right)+\frac{z_e c_\alpha\Gamma(1-\alpha)\sin(\pi\alpha/2)}{3\phi\alpha}Q^\alpha+\tau_{\mathrm{nc}}+\frac{\pi z_e(b-1)}{6\phi}-\frac{4c_\alpha^2\Gamma(1-\alpha)^2}{1-2\alpha}Q^{-(1-2\alpha)}+O(Q^{-(1-\alpha)}).$$
   Verified to $K\sigma=6400$ for $b\in\{0,1,-0.5,2\}$ (ratio $\approx 4^{1-\alpha}=2.257$) and $\tau_{\mathrm{Gauss}}(\epsilon)$. Smoothness is essential: $u^{1/2}\sin(u^{-12})\chi(u)$ meets Hölder ($\eta=0.5$) and Dini bounds yet has Parseval tail $\pi 12^{2/13}Q^{-2/13}\approx 4.604Q^{-2/13}$ ($2/13=0.15385<1-2\alpha=0.17462$, verified to $0.003\%$). At fixed $z_e$, $\tau_{\mathrm{trunc}}(K;\phi_1)>\tau_{\mathrm{trunc}}(K;\phi_2)$ ($\phi_1<\phi_2$) holds for large $K\sigma$, and for $K\sigma\ge 10$ only on tested models ($b\in\{0,1\}$, $A=0.35$, $\beta=\gamma=4$, $z_e=6$).

3. **Thm 3A (Voronoi Bound) & Sec 3B (EOS Audit).**
   The Bernoulli Lune Lemma ($\mathrm{diam}(\Omega_d)\le\sigma$ on $[1,2/\sqrt{3}]$) proves $\phi\le\Phi_{\mathrm{BM}}[z_e,g_{2,\mathrm{nc}}]$ (Thue–Tóth in $d=2$; $\frac{(z-2)^2}{z(z-1)}$ in $d=3$). Conditional $\Phi_{\mathrm{BM}}(3)=0.63946$ needs $g_{2,\mathrm{nc}}\le 1$ (violated by Thm 2) and does **not** bound RCP. Sec 3B adds $B_2\text{--}B_{10}$ Padé roots ($0.6753\text{--}0.6934$) and LP crystal checks to Chen & Ni (`2201.06129`).

4. **Cross-Platform Ranges (`P0`–`P5`, 45 Packings).**
   Jamming $95.6\text{--}100\%$ (`43–45/45`); for $f_{\mathrm{cr7}}\le 0.01$, `veto0-ohern` is $+0.0030\text{--}0.0066$ ($1.9\text{--}3.7\sigma$, $N=128$) and $+0.0043\text{--}0.0066$ ($2.5\text{--}4.2\sigma$, $N=256$; `veto0` $[0.6380,0.6383]$); rotated `pcryst_256` stay isostatic ($z_b\le 6.05$, 0 FCC) below $\phi_{\mathrm{mix}}$ ($f_{\mathrm{cr7}}\in[0.27,0.96]$, $\phi_J\in[0.6375,0.6751]$); $\tau_{\mathrm{Gauss}}/\tau_{\mathrm{asym}}\in[1.058,1.071]$; $\phi_J<\Phi_{\mathrm{BM}}$ (slack $+0.030\text{--}0.038$).

## Claim

partial result

Specifically, we prove: (i) an algebraic 7-orientation FCC polycrystal annihilating global $Q_1\text{--}Q_6$ while preserving global $Q_8\approx 0.235$, $Q_{12}\approx 0.196$, and radial $T\to 1$; (ii) the rigorous $C^2$-contact asymptotic expansion of $\tau_{\text{trunc}}(K)$ and $\tau_{\text{Gauss}}(\epsilon)$ with sharp $O(Q^{-(1-\alpha)})$ remainder, the explicit $u^{1/2}\sin(u^{-12})$ counterexample proving derivative regularity is needed, and model-specific $K\sigma\ge 10$ fixed-$z$ ordering; (iii) a parameter-free $d$-dimensional Bernoulli–Markov Voronoi lune inequality $\phi\le\Phi_{\text{BM}}[z_{\text{eff}},g_{2,\text{nc}}]$ (clarifying that its conditional $g_{2,\text{nc}}\le 1$ value $0.63946286$ does not bound RCP); and (iv) cross-platform-stable finite-$N$ ($N=128,256$) multi-protocol density ranges under an intensive local crystallinity criterion. A thermodynamic-limit ($N\to\infty$) derivation of the amorphous jammed density supremum remains open.

## Which open part

PC-531 asks whether $\phi\approx 0.64$ for 3D frictionless hard spheres follows from a quantitative disorder-and-jamming criterion, what partial crystallinity must be specified, and when protocols agree (Torquato et al. 2000; Jin & Yoshino 2021; Zaccone 2022). We address four pieces:

1. **Order-metric scopes (Thms 1–2):** Thm 1 shows global $Q_1\text{--}Q_6$ miss 7-grain FCC polycrystals ($\phi\to\phi_{\mathrm{fcc}}$) while global $Q_8, Q_{12}$ and radial $T\to 1$ detect them ($Q_6\not\equiv T$, without proving local metrics mandatory). Thm 2 proves $C^2$-contact asymptotics of regularized $\tau$, shows via $u^{1/2}\sin(u^{-12})$ why Hölder/Dini regularity fails in Parseval tails, and isolates finite $\tau_{\mathrm{nc}}$.
2. **Voronoi-lune bound (Thm 3A):** Proves $\phi\le\Phi_{\mathrm{BM}}[z_e,g_{2,\mathrm{nc}}]$ while clarifying $\Phi_{\mathrm{BM}}(3)=0.63946$ assumes $g_{2,\mathrm{nc}}\le 1$ and does not bound RCP.
3. **EOS & crystal checks (Sec 3B):** Extends Chen & Ni (`2201.06129`) on Zaccone (2022) to $B_2\text{--}B_{10}$ Padé EOSs and LP crystal-rigidity checks, respecting Song–Wang–Makse's $z\le 6$ domain.
4. **Cross-platform protocol ranges (Part 4):** Establishes 6-platform density ranges for O'Hern, BRO, crystal-vetoed annealing, and rotated-seed partial crystals under $f_{\mathrm{cr7}}\le 0.01$.

## Derivation

### 1. Proof of Theorem 1 (7-Orientation Null-$Q_1\text{--}Q_6$ FCC Polycrystal, Global $Q_8, Q_{12}$, and Radial $T$)

For unit bond vectors $\hat{\mathbf{r}}_b \in S^2$ and angular momentum $\ell \ge 1$, define global bond-averaged spherical harmonics $\bar{q}_{\ell m} = \frac{1}{N_b}\sum_{b=1}^{N_b} Y_{\ell m}(\hat{\mathbf{r}}_b)$ and rotationally invariant Steinhardt order parameters
$$Q_\ell = \sqrt{\frac{4\pi}{2\ell + 1}\sum_{m=-\ell}^{\ell} |\bar{q}_{\ell m}|^2}.$$
The 12 nearest-neighbor unit bond vectors of FCC, $\mathcal{B}_{\text{fcc}} = \frac{1}{\sqrt{2}}\{(\pm 1,\pm 1,0), (\pm 1,0,\pm 1), (0,\pm 1,\pm 1)\}$, carry full octahedral symmetry $O_h$. Inversion symmetry forces $Q_\ell^{\text{fcc}} = 0$ for all odd $\ell$, and cubic symmetry forces $Q_2^{\text{fcc}} = 0$. For $\ell = 4$ and $\ell = 6$, the $O_h$-invariant harmonic subspace is one-dimensional ($Q_4^{\text{fcc}} = 0.19094065$, $Q_6^{\text{fcc}} = 0.57452426$).

Let $R_0 \in SO(3)$ map a crystal-frame unit vector $\hat{\mathbf{u}} = (u_1, u_2, u_3) \in S^2$ to $\hat{\mathbf{e}}_z$, and form an equal-volume polycrystal of $M = 7$ macroscopic FCC grains of linear size $L_g \gg \sigma$ with orientations $R_k = R_z(2\pi k/7) R_0$ ($k = 0,\dots,6$). Averaging $\bar{q}_{\ell m}(R_k)$ over $k = 0,\dots,6$ multiplies the $m$-th component by $\frac{1}{7}\sum_{k=0}^6 e^{-2\pi i m k/7}$, which equals $1$ when $7 \mid m$ and $0$ otherwise. For every $\ell \le 6$, $|m| \le 6 < 7$, so all $m \neq 0$ components cancel identically, leaving only the zonal ($m=0$) coefficient:
$$\bar{q}_{\ell 0}(R_0) \propto \frac{1}{12}\sum_{\hat{\mathbf{b}}\in\mathcal{B}_{\text{fcc}}} P_\ell(\hat{\mathbf{b}}\cdot\hat{\mathbf{u}}).$$
Writing $t_i = u_i^2$, $e_1 = \sum t_i = 1$, $e_2 = t_1 t_2 + t_2 t_3 + t_3 t_1$, and $e_3 = t_1 t_2 t_3$:
- $\ell = 4$: $\frac{1}{12}\sum_{\hat{\mathbf{b}}\in\mathcal{B}_{\text{fcc}}} P_4(\hat{\mathbf{b}}\cdot\hat{\mathbf{u}}) = \frac{35}{48}(e_2 - \frac{1}{5}) = 0 \iff e_2 = \frac{1}{5}$ ($\sum u_i^4 = \frac{3}{5}$).
- $\ell = 6$: $\frac{1}{12}\sum_{\hat{\mathbf{b}}\in\mathcal{B}_{\text{fcc}}} P_6(\hat{\mathbf{b}}\cdot\hat{\mathbf{u}}) = -\frac{3003}{128}(e_3 - \frac{1}{11}e_2 + \frac{2}{231}) = 0 \implies e_3 = \frac{1}{55} - \frac{2}{231} = \frac{1}{105}$.

By Vieta's formulas, $t_1, t_2, t_3$ are the roots of $t^3 - t^2 + \frac{1}{5}t - \frac{1}{105} = 0$, whose discriminant $\Delta = \frac{32}{18375} > 0$ and alternating coefficients guarantee three real positive roots $(0.75038355, 0.17852201, 0.07109444)$. Hence $Q_1 = \dots = Q_6 = 0$ identically in the bulk limit $L_g/\sigma \to \infty$, while $\phi(L_g) = \phi_{\text{fcc}} - O(\sigma/L_g) \to \frac{\pi}{3\sqrt{2}} \approx 0.74048049$.

**Non-vanishing global invariants ($Q_8, Q_{12}$, and $T$):**
- For $\ell \ge 7$, both $m = 0$ and $m = \pm 7$ survive the 7-fold cyclic average, and $\hat{\mathbf{u}}$ does not annihilate the $\ell = 8, 10, 12$ cubic harmonics: $Q_8 = 0.23482691$ (single FCC: $0.40391456$), $Q_{10} = 0.00450044$ (single FCC: $0.01285704$), and $Q_{12} = 0.19645177$ (single FCC: $0.60008302$), while odd $\ell = 7, 9, 11$ remain $0$ by inversion symmetry.
- Torquato, Truskett & Debenedetti (2000, Eq. 2) also used the global radial translational order parameter
  $$T = \left|\frac{\sum_{i=1}^{N_C} (n_i - n_i^{\text{ideal}})}{\sum_{i=1}^{N_C} (n_i^{\text{FCC}} - n_i^{\text{ideal}})}\right|,$$
  with $N_C = 7$ spherical shells of width $\delta = 0.196\sigma$ around the first 7 FCC shell radii (denominator $36.3918$ at $\phi_{\text{fcc}}$). Because radial pair distances are strictly rotation-invariant, every sphere in the interior of any rotated FCC grain at distance $> \sqrt{7}\sigma$ from a grain boundary has $n_i = n_i^{\text{FCC}}$, giving $T = 1 - O(\sigma/L_g) \to 1$. Hence vanishing of global $Q_1\text{--}Q_6$ does **not** prove local metrics are required; it proves strictly that global $Q_1\text{--}Q_6$ alone cannot bound density below $\phi_{\text{fcc}}$ and that $Q_6$ and $T$ are not equivalent across all jammed states. $\square$

---

### 2. Rigorous Proof of Corrected Theorem 2 ($C^2$ Contact Regularity, Explicit Boundary Terms, Counterexample, and Ordering Scope)

In $d = 3$ dimensions, the pair-correlation order metric of Torquato, Zhang & Stillinger (2015, *Phys. Rev. X* **5**, 021020, Sec. VII.C, Eqs. 80–81) is
$$\tau \equiv \frac{1}{\sigma^3}\int_{\mathbb{R}^3} [g_2(\mathbf{r}) - 1]^2\, d\mathbf{r} = \frac{1}{(2\pi)^3 \rho^2 \sigma^3}\int_{\mathbb{R}^3} [S(\mathbf{k}) - 1]^2\, d\mathbf{k}, \qquad \rho\sigma^3 = \frac{6\phi}{\pi}.$$
For an isotropic jammed monodisperse hard-sphere packing, write $x = r/\sigma$, $q = k\sigma$, $F(x) := x h_{\text{nc}}(x)$, and decompose
$$h(x) = -\mathbf{1}_{[0,1)}(x) + \frac{z_{\text{eff}}}{24\phi}\delta(x - 1) + h_{\text{nc}}(x)\mathbf{1}_{(1,\infty)}(x),$$
giving $S(q) - 1 = \Delta S_{\text{core}}(q) + \Delta S_{\text{con}}(q) + \Delta S_{\text{nc}}(q)$ with
$$\Delta S_{\text{core}}(q) = -24\phi\frac{\sin q - q\cos q}{q^3}, \qquad \Delta S_{\text{con}}(q) = z_{\text{eff}}\frac{\sin q}{q}, \qquad \Delta S_{\text{nc}}(q) = \frac{24\phi}{q}\int_1^\infty F(x)\sin(qx)\,dx.$$

#### 2.1 Regularity Hypotheses (A1)–(A3)
We assume:
- **(A1) Global integrability:** $F(x) = x h_{\text{nc}}(x) \in L^1(1,\infty) \cap L^2(1,\infty)$. (Since $x \ge 1$, $h_{\text{nc}} \in L^1 \cap L^2$ and $\tau_{\text{nc}} = \frac{4\pi}{3} + 4\pi\int_1^\infty F(x)^2\,dx < \infty$.)
- **(A2) Near-contact $C^2$ decomposition:** There exist $\delta > 0$, $\alpha \in (0, 1/2)$, and functions $a, r \in C^2([1, 1+\delta])$ such that
  $$h_{\text{nc}}(x) = a(x)(x - 1)^{-\alpha} + r(x) \qquad \text{for all } x \in (1, 1+\delta],$$
  with $c_\alpha := a(1)$ and $b := r(1)$. *(Remark: setting $a(x)\equiv c_\alpha$ yields $h_{\text{nc}}(x)=c_\alpha(x-1)^{-\alpha}+r(x)$ with $r\in C^2([1,1+\delta])$, while allowing $a \in C^2([1, 1+\delta])$ simultaneously covers exponentially damped physical models $A(x-1)^{-\alpha}e^{-\beta(x-1)} + b e^{-\gamma(x-1)}$, whose naive remainder $A(x-1)^{-\alpha}(e^{-\beta(x-1)}-1) \sim -A\beta(x-1)^{1-\alpha}$ is not $C^1$ at $x=1$.)*
- **(A3) Far-field Sobolev regularity:** $F \in W^{1,1}(1+\delta/2, \infty)$, i.e., $F$ is locally absolutely continuous on $[1+\delta/2, \infty)$ with $F, F' \in L^1(1+\delta/2, \infty)$ (which implies $\lim_{x\to\infty} F(x) = 0$).

Choose a smooth partition cutoff $\chi \in C^\infty([1, \infty))$ with $0 \le \chi \le 1$, $\chi \equiv 1$ on $[1, 1+\delta/2]$, and $\chi \equiv 0$ on $[1+\delta, \infty)$. Split $F = F_{\text{loc}} + F_{\text{far}}$ where $F_{\text{loc}} := \chi F$ and $F_{\text{far}} := (1-\chi) F$. Then:
1. $F_{\text{far}} \in W^{1,1}(1+\delta/2, \infty)$ with $F_{\text{far}}(1+\delta/2) = 0$ and $\lim_{x\to\infty} F_{\text{far}}(x) = 0$.
2. With $u = x - 1 \in (0, \delta]$, $F_{\text{loc}}(1+u) = \tilde{a}(u) u^{-\alpha} + \tilde{r}(u)$, where $\tilde{a}(u) := (1+u)\chi(1+u)a(1+u)$ and $\tilde{r}(u) := (1+u)\chi(1+u)r(1+u)$ both belong to $C^2([0, \delta])$, satisfy $\tilde{a}(0) = c_\alpha$ and $\tilde{r}(0) = b$, and vanish together with their first two derivatives at $u = \delta$ ($\tilde{a}(\delta)=\tilde{a}'(\delta)=\tilde{a}''(\delta)=\tilde{r}(\delta)=\tilde{r}'(\delta)=\tilde{r}''(\delta)=0$).

#### 2.2 Step-by-Step Proof of $\tau_{\text{trunc}}(K)$ ($Q = K\sigma$)
Expand $\tau_{\text{trunc}}(K) = \frac{1}{72\phi^2}\int_0^Q q^2[\Delta S_{\text{core}} + \Delta S_{\text{con}} + \Delta S_{\text{nc}}]^2 dq = \tau_{cc} + \tau_{c,\text{core}} + \tau_{c,\text{nc}} + \tau_{\text{reg}}$:

1. **Step 1 ($\tau_{cc}$):** Exact for all $Q > 0$:
   $$\tau_{cc}(Q) = \frac{z_{\text{eff}}^2}{72\phi^2}\int_0^Q \sin^2 q\,dq = \frac{z_{\text{eff}}^2}{144\phi^2}\!\left(Q - \frac{\sin 2Q}{2}\right).$$

2. **Step 2 ($\tau_{c,\text{core}}$):** Using $\int_0^Q \sin q \sin(qx)\,dq = \frac{1}{2}\!\left[\frac{\sin(Q(1-x))}{1-x} - \frac{\sin(Q(1+x))}{1+x}\right]$,
   $$\tau_{c,\text{core}}(Q) = -\frac{z_{\text{eff}}}{3\phi}\int_0^1 x\left[\frac{\sin(Q(1-x))}{1-x} - \frac{\sin(Q(1+x))}{1+x}\right]dx = -\frac{\pi z_{\text{eff}}}{6\phi} + O(Q^{-1}),$$
   since $\int_0^1 (1-u)\frac{\sin(Qu)}{u}\,du = \operatorname{Si}(Q) - \frac{1-\cos Q}{Q} = \frac{\pi}{2} + O(Q^{-1})$ and $\frac{x}{1+x}\in C^1([0,1])$ gives $O(Q^{-1})$ by one integration by parts (IBP).

3. **Step 3 ($\tau_{c,\text{nc}}$):** By (A1), $F \in L^1(1,\infty)$, so Fubini's theorem holds for every finite $Q > 0$:
   $$\tau_{c,\text{nc}}(Q) = \frac{z_{\text{eff}}}{3\phi}\int_1^\infty F(x)\left[\frac{\sin(Q(x-1))}{x-1} - \frac{\sin(Q(x+1))}{x+1}\right]dx.$$
   - *Far-field $F_{\text{far}}$:* On $[1+\delta/2,\infty)$, $G_\pm(x) := \frac{F_{\text{far}}(x)}{x\pm 1} \in W^{1,1}(1+\delta/2,\infty)$ with $G_\pm(1+\delta/2) = \lim_{x\to\infty} G_\pm(x) = 0$. One IBP gives $\left|\int_{1+\delta/2}^\infty G_\pm(x)\sin(Q(x\pm 1))\,dx\right| \le Q^{-1}\|G_\pm'\|_{L^1} = O(Q^{-1})$.
   - *Near-contact $(x+1)$ part:* On $[0,\delta]$, $\frac{\tilde{r}(u)}{2+u} \in C^1([0,\delta])$ vanishes at $\delta$, giving $O(Q^{-1})$ by one IBP. For $A_+(u) := \frac{\tilde{a}(u)}{2+u} \in C^1([0,\delta])$, split $A_+(u) = A_+(0) + [A_+(u) - A_+(0)]$. The constant part gives $A_+(0)Q^{-(1-\alpha)}\int_0^{Q\delta} t^{-\alpha}\sin(2Q+t)\,dt = O(Q^{-(1-\alpha)})$ (since $\int_0^M t^{-\alpha}\cos t\,dt$ and $\int_0^M t^{-\alpha}\sin t\,dt$ are uniformly bounded for $0<\alpha<1$). The remainder $g_+(u) := [A_+(u) - A_+(0)]u^{-\alpha}$ satisfies $g_+(0)=0$ and $|g_+'(u)| \le (1+\alpha)\|A_+'\|_\infty u^{-\alpha} \in L^1(0,\delta)$, so $g_+ \in W^{1,1}(0,\delta)$ and one IBP yields $O(Q^{-1})$.
   - *Near-contact $(x-1)$ part:* Write $\tilde{a}(u) = c_\alpha + \psi_a(u)$ and $\tilde{r}(u) = b + \psi_r(u)$ with $\psi_a, \psi_r \in C^2([0,\delta])$ and $\psi_a(0) = \psi_r(0) = 0$. By Taylor's theorem with integral remainder, the difference quotients
     $$q_a(u) := \frac{\psi_a(u)}{u} = \int_0^1 \psi_a'(su)\,ds, \qquad q_r(u) := \frac{\psi_r(u)}{u} = \int_0^1 \psi_r'(su)\,ds$$
     belong to **$C^1([0,\delta])$** with continuous derivatives $q_{a,r}'(u) = \int_0^1 s\,\psi_{a,r}''(su)\,ds$. Integrating $\frac{F_{\text{loc}}(1+u)}{u}\sin(Qu)$ term-by-term on $(0,\delta)$:
     - $c_\alpha\int_0^\delta u^{-1-\alpha}\sin(Qu)\,du = c_\alpha Q^\alpha\!\left[\int_0^\infty t^{-1-\alpha}\sin t\,dt - \int_{Q\delta}^\infty t^{-1-\alpha}\sin t\,dt\right] = c_\alpha\frac{\Gamma(1-\alpha)\sin(\pi\alpha/2)}{\alpha}Q^\alpha + O(Q^{-1})$ (one IBP bounds the tail by $O((Q\delta)^{-1-\alpha})$, so multiplying by $Q^\alpha$ leaves $O(Q^{-1})$ and zero $O(1)$ constant);
     - $b\int_0^\delta \frac{\sin(Qu)}{u}\,du = b\,\operatorname{Si}(Q\delta) = \frac{\pi}{2}b + O(Q^{-1})$, which multiplied by $\frac{z_{\text{eff}}}{3\phi}$ gives $+\frac{\pi z_{\text{eff}} b}{6\phi} + O(Q^{-1})$;
     - $\int_0^\delta q_a(u) u^{-\alpha}\sin(Qu)\,du = q_a(0)\int_0^\delta u^{-\alpha}\sin(Qu)\,du + \int_0^\delta [q_a(u)-q_a(0)]u^{-\alpha}\sin(Qu)\,du = O(Q^{-(1-\alpha)}) + O(Q^{-1})$ (same $W^{1,1}(0,\delta)$ IBP bound since $q_a \in C^1([0,\delta])$);
     - $\int_0^\delta q_r(u)\sin(Qu)\,du = O(Q^{-1})$ by one IBP since $q_r \in C^1([0,\delta])$.
   Combining Steps 2 and 3 gives
   $$\tau_{c,\text{core}}(Q) + \tau_{c,\text{nc}}(Q) = \frac{z_{\text{eff}}c_\alpha\Gamma(1-\alpha)\sin(\pi\alpha/2)}{3\phi\alpha}Q^\alpha + \frac{\pi z_{\text{eff}}(b-1)}{6\phi} + O\!\left(Q^{-(1-\alpha)}\right).$$

4. **Step 4 ($\tau_{\text{reg}}$ — rigorous Fourier decay and explicit contact boundary terms):**
   By (A1), $h_{\text{core}} + h_{\text{nc}} \in L^2(\mathbb{R}^3)$, so Parseval's theorem gives
   $$\tau_{\text{reg}}(Q) = \tau_{\text{nc}} - \frac{1}{72\phi^2}\int_Q^\infty \left\{q[\Delta S_{\text{core}}(q) + \Delta S_{\text{nc}}(q)]\right\}^2 dq.$$
   For $q \ge 1$, evaluate $q\,\Delta S_{\text{core}}(q)$ and $q\,\Delta S_{\text{nc}}(q) = 24\phi[I_{\text{sing}}(q) + I_{\text{reg}}(q) + I_{\text{far}}(q)]$:
   - *Hard core:* $q\,\Delta S_{\text{core}}(q) = 24\phi\frac{\cos q}{q} - 24\phi\frac{\sin q}{q^2} = \frac{24\phi\cos q}{q} + O(q^{-2})$.
   - *Far-field $I_{\text{far}}(q) := \int_{1+\delta/2}^\infty F_{\text{far}}(x)\sin(qx)\,dx$:* Since $F_{\text{far}} \in W^{1,1}(1+\delta/2,\infty)$ vanishes at both endpoints, one IBP gives $|I_{\text{far}}(q)| \le q^{-1}\|F_{\text{far}}'\|_{L^1} = O(q^{-1})$.
   - *Regular contact part $I_{\text{reg}}(q) := \int_0^\delta \tilde{r}(u)\sin(q(1+u))\,du$:* Since $\tilde{r} \in C^2([0,\delta])$ with $\tilde{r}(0) = b$ and $\tilde{r}(\delta) = \tilde{r}'(\delta) = 0$, integrating by parts **twice** yields the exact contact boundary expansion at $x = 1$:
     $$I_{\text{reg}}(q) = \left[-\frac{\tilde{r}(u)\cos(q(1+u))}{q}\right]_0^\delta + \left[\frac{\tilde{r}'(u)\sin(q(1+u))}{q^2}\right]_0^\delta - \frac{1}{q^2}\int_0^\delta \tilde{r}''(u)\sin(q(1+u))\,du = \frac{b\cos q}{q} - \frac{\tilde{r}'(0)\sin q}{q^2} + O(q^{-2}) = O(q^{-1}).$$
     *(Sign consistency check: in $q[\Delta S_{\text{core}} + \Delta S_{\text{reg}}] = \frac{24\phi(b+1)\cos q}{q} + O(q^{-2})$, the boundary term vanishes precisely when $b = -1 = h(1^-)$, i.e., when the jump $h(1^+) - h(1^-) = b + 1$ across $x = 1$ vanishes!)*
   - *Singular contact part $I_{\text{sing}}(q) := \int_0^\delta [c_\alpha + \psi_a(u)]u^{-\alpha}\sin(q(1+u))\,du$:* Writing $\int_0^\delta u^{-\alpha}\sin(q(1+u))\,du = \int_0^\infty - \int_\delta^\infty$:
     - The improper integral evaluates exactly to $c_\alpha\Gamma(1-\alpha)q^{-(1-\alpha)}\cos\!\left(q - \frac{\pi\alpha}{2}\right)$.
     - One IBP on $-\,c_\alpha\int_\delta^\infty u^{-\alpha}\sin(q(1+u))\,du$ gives $-\frac{c_\alpha\delta^{-\alpha}\cos(q(1+\delta))}{q} + O(q^{-2})$.
     - Since $g_a(u) := \psi_a(u)u^{-\alpha} \in W^{1,1}(0,\delta)$ with $g_a(0)=0$ and $g_a(\delta) = -c_\alpha\delta^{-\alpha}$, one IBP gives $+\frac{c_\alpha\delta^{-\alpha}\cos(q(1+\delta))}{q} + \frac{1}{q}\int_0^\delta g_a'(u)\cos(q(1+u))\,du = O(q^{-1})$ (the $\delta$-boundary terms cancel identically!).

   Therefore there exists a constant $C > 0$ such that for all $q \ge 1$,
   $$q[\Delta S_{\text{core}}(q) + \Delta S_{\text{nc}}(q)] = 24\phi\,c_\alpha\Gamma(1-\alpha)\,q^{-(1-\alpha)}\cos\!\left(q - \frac{\pi\alpha}{2}\right) + R(q), \qquad |R(q)| \le \frac{C}{q}.$$
   Squaring and integrating $\frac{1}{72\phi^2}\int_Q^\infty \{\cdots\}^2 dq$ (using $\frac{(24\phi)^2}{72\phi^2} = 8$ and $\cos^2\theta = \frac{1}{2} + \frac{1}{2}\cos 2\theta$):
   - *Leading squared term:* $4c_\alpha^2\Gamma(1-\alpha)^2\int_Q^\infty q^{-(2-2\alpha)}[1 + \cos(2q-\pi\alpha)]\,dq = \frac{4c_\alpha^2\Gamma(1-\alpha)^2}{1-2\alpha}Q^{-(1-2\alpha)} + O(Q^{-(2-2\alpha)})$ (oscillatory part bounded by one IBP).
   - *Cross term with $R(q)$:* bounded by $C_1\int_Q^\infty q^{-(2-\alpha)}\,dq = O(Q^{-(1-\alpha)})$.
   - *$R(q)^2$ term:* bounded by $C_2\int_Q^\infty q^{-2}\,dq = O(Q^{-1})$.

   Because $0 < \alpha < 1/2$ implies $1 - 2\alpha < 1 - \alpha < \min(1, 2 - 2\alpha)$, combining Steps 1–4 establishes the corrected expansion of Theorem 2 with the **sharp rigorous remainder $O(Q^{-(1-\alpha)}) = o(Q^{-(1-2\alpha)})$** (explaining why our numerical quadrature residuals at $K\sigma = 1600 \to 6400$ shrink by $2.09\text{--}2.32\times \approx 4^{1-\alpha} = 2.257$). Under the weaker Dini condition alone ($\int_1^{1+\delta} \frac{|r(x)-b|}{x-1}\,dx < \infty$), Steps 1–3 still converge to $\tau_{\text{nc}} + \frac{\pi z_{\text{eff}}(b-1)}{6\phi} + o(1)$, without resolving the $Q^{-(1-2\alpha)}$ Parseval tail.

   **Real-space Gaussian broadening ($\tau_{\text{Gauss}}(\epsilon)$):** Convolving $x^2 g_2(x)$ with $G_\epsilon(x) = \frac{1}{\sqrt{2\pi}\epsilon}e^{-x^2/(2\epsilon^2)}$ yields leading peak $\frac{\sqrt{\pi}}{288\epsilon}\frac{z_{\text{eff}}^2}{\phi^2}$, singular cross term $C_G\epsilon^{-\alpha}$ ($C_G = \frac{\pi z_{\text{eff}}c_\alpha}{3\phi}\frac{2^{-\alpha}}{2\sqrt{\pi}}\Gamma(\frac{1-\alpha}{2})$), and—via $\int_{-\infty}^\infty G_1(t)\frac{1}{2}\operatorname{erfc}(\mp t/\sqrt{2})\,dt = \frac{1}{2}$—the same midpoint jump constant $+\frac{\pi z_{\text{eff}}(b-1)}{6\phi}$.

#### 2.3 Counterexample Demonstrating Necessity of Contact Derivative Regularity
To prove why pointwise Hölder/Dini regularity on $r(x)$ does **not** imply the $o(Q^{-(1-2\alpha)})$ remainder, consider the explicit counterexample (pointed out in review): with $u = x - 1$,
$$h_{\text{nc}}^{\text{ce}}(1+u) = \left[c_\alpha u^{-\alpha} + b + u^{1/2}\sin(u^{-12})\right]\chi(u),$$
where $\chi \in C_c^\infty([0,\infty))$ satisfies $\chi \equiv 1$ on $[0, 0.7]$ and $\chi \equiv 0$ on $[1.0, \infty)$. Then $h_{\text{nc}}^{\text{ce}}$ satisfies global $L^1\cap L^2$ integrability, the Dini condition, the pointwise Hölder bound $|r(1+u)-b| \le u^{1/2}$ with $\eta = 0.5 > 1 - 2\alpha = 0.17462$, and bounded variation on $[1+\delta, \infty)$ for every $\delta > 0$. However, in Step 4 the oscillatory term produces $q\,\Delta S_{\text{osc}}(q) = 24\phi\,I_{\text{osc}}(q)$ with
$$I_{\text{osc}}(q) = \int_0^1 (1+u)u^{1/2}\chi(u)\sin(u^{-12})\sin(q(1+u))\,du = \frac{1}{2}\int_0^1 (1+u)u^{1/2}\chi(u)[\cos\Phi_-(u) - \cos\Phi_+(u)]\,du,$$
where $\Phi_\pm(u) = q(1+u) \pm u^{-12}$. While $\Phi_-'(u) = q + 12 u^{-13} > 0$ has no stationary point, $\Phi_+(u)$ has a unique non-degenerate stationary point inside $(0, 0.7)$ for $q > 12(0.7)^{-13}$:
$$u_0(q) = \left(\frac{12}{q}\right)^{1/13}, \qquad \Phi_+''(u_0) = 156\,u_0^{-14} = 156\cdot 12^{-14/13} q^{14/13} > 0.$$
By stationary phase (and IBP away from $u_0$, where substitution $s = u^{-12}$ bounds $(0, u_0/2)$ by $O(q^{-27/26})$),
$$I_{\text{osc}}(q) = -C_{\text{sp}}(1+u_0)\,q^{-15/26}\cos\!\left(q(1+u_0) + u_0^{-12} + \frac{\pi}{4}\right) + o\!\left(q^{-15/26}\right), \qquad C_{\text{sp}} = \sqrt{\frac{\pi}{312}}\,12^{15/26} \approx 0.42082565.$$
Squaring and integrating into the Step-4 Parseval tail gives
$$\frac{(24\phi)^2}{72\phi^2}\int_Q^\infty I_{\text{osc}}(q)^2\,dq = 4 C_{\text{sp}}^2 \int_Q^\infty q^{-15/13}\,dq\,(1 + o(1)) = \pi\cdot 12^{2/13}\,Q^{-2/13}\,(1 + o(1)) \approx 4.60445\,Q^{-2/13}.$$
Since $\frac{2}{13} \approx 0.15385 < 1 - 2\alpha \approx 0.17462$, the oscillatory remainder's missing Parseval tail decays strictly **more slowly** than $Q^{-(1-2\alpha)}$ (more generally, $u^\eta\sin(u^{-p})$ gives tail $\Theta(Q^{-(2\eta+1)/(p+1)})$ for any $\eta > 0, p > 0$). Direct numerical integration in `verify.py` confirms both $I_{\text{osc}}(q)$ and the phase-averaged Parseval tail density $8\langle I_{\text{osc}}^2\rangle q^{15/13}$ to `< 0.003%` (`ratio = 0.99997–1.00002`) for $q \in [5\times 10^4, 10^6]$.

#### 2.4 Scope of Fixed-$z$ Density Inversion
For general isotropic packings satisfying (A1)–(A3) at fixed $z_{\text{eff}} > 0$ and $\phi_1 < \phi_2$, the leading $O(Q)$ term $\frac{z_{\text{eff}}^2}{144\phi^2}Q$ forces $\tau_{\text{trunc}}(K; \phi_1) > \tau_{\text{trunc}}(K; \phi_2)$ **asymptotically for sufficiently large $K\sigma$** (with limiting ratio $(\phi_2/\phi_1)^2$). The concrete finite cutoff threshold **$K\sigma \ge 10$** holds specifically for the two tested fixed-$h_{\text{nc}}$ analytic models ($A=0.35$, $\beta=\gamma=4$, $b\in\{0,1\}$, $z=6$, $\phi=0.64$ vs $0.66$) verified in `verify.py`, and is **not** claimed as a universal cutoff for arbitrary distributions. $\square$

---

### 3. Proof of Theorem 3A (Bernoulli–Markov Voronoi Lune Inequality) and Section 3B Notes

For any stationary (or finite periodic) $d$-dimensional hard-sphere packing ($d \ge 2$, diameter $\sigma = 2R$, volume fraction $\phi$), let $\ell(\hat{\mathbf{s}})$ be the distance along a uniformly random ray $\hat{\mathbf{s}} \in S^{d-1}$ from a typical sphere center $\mathbf{0}$ to the boundary of its Voronoi cell $V(\mathbf{0})$. Since $\ell(\hat{\mathbf{s}}) \ge R$ everywhere and $\mathbb{E}[\operatorname{Vol}(V(\mathbf{0}))] = v_d R^d/\phi$,
$$\frac{1}{\phi} = \mathbb{E}\!\left[\left(\frac{\ell(\hat{\mathbf{s}})}{R}\right)^d\right] = 1 + d\int_1^\infty u^{d-1} P_>(u)\,du, \qquad P_>(u) := \mathbb{P}(\ell(\hat{\mathbf{s}}) > uR) = \mathbb{P}(N(\Omega_d(u)) = 0),$$
where $\Omega_d(u) := B_d(uR\hat{\mathbf{s}}, uR) \setminus B_d(\mathbf{0}, 2R)$ is the open Voronoi-exclusion lune.

**Bernoulli Lune Lemma:** Writing $\hat{\mathbf{s}} = \hat{\mathbf{e}}_1$, the boundary spheres $|\mathbf{x}| = 2R$ and $|\mathbf{x} - uR\hat{\mathbf{e}}_1| = uR$ intersect on the $(d-2)$-sphere $\{x_1 = 2R/u,\; |\mathbf{y}| = 2R\sqrt{1 - u^{-2}}\}$ of diameter $2\sigma\sqrt{1 - u^{-2}}$. For $1 \le u \le \sqrt{2}$, $uR \le 2R/u$, so $\Omega_d(u)$ lies inside the cap $\{x_1 \ge 2R/u\}$ of $B_d(uR\hat{\mathbf{e}}_1, uR)$ and has Euclidean diameter $2\sigma\sqrt{1 - u^{-2}}$. On $u \in [1, 2/\sqrt{3}]$, $\operatorname{diam}(\Omega_d(u)) \le \sigma$, forcing $N(\Omega_d(u)) \in \{0, 1\}$ almost surely and $P_>(u) = 1 - \mathbb{E}[N(\Omega_d(u))]$ with equality. For all $u \ge 1$, Markov's inequality gives $P_>(u) \ge \max(0, 1 - \mathbb{E}[N(\Omega_d(u))])$, with Campbell–Slivnyak expectation
$$\mathbb{E}[N(\Omega_d(u))] = z_{\text{eff}} f_{\text{cap},d}(u^{-1}) + d 2^d \phi\int_1^u x^{d-1} f_{\text{cap},d}(x/u)\,g_{2,\text{nc}}(x\sigma)\,dx, \qquad f_{\text{cap},d}(c) = \frac{1}{2} I_{1-c^2}\!\left(\frac{d-1}{2}, \frac{1}{2}\right).$$
Substituting into $\frac{1}{\phi} = 1 + d\int_1^\infty u^{d-1} P_>(u)\,du$ yields the unconditional packing inequality $\phi \le \Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$.

- **Contacts-only closed forms ($g_{2,\text{nc}} = 0$ on $(1, u_*]$):** In $d=2$, $f_{\text{cap},2}(c) = \frac{\arccos c}{\pi}$ gives $\phi \le \frac{\pi}{z\tan(\pi/z)}$ ($\frac{\pi}{2\sqrt{3}} = 0.906900$ at $z=6$, zero slack). In $d=3$, $f_{\text{cap},3}(c) = \frac{1-c}{2}$ gives $u_* = \frac{z}{z-2}$ and $\phi \le \frac{(z-2)^2}{z(z-1)}$ ($\frac{25}{33} = 0.757576$ at $z=12$, within $2.31\%$ of $\phi_{\text{fcc}}$).
- **Conditional uncorrelated-bulk threshold $\Phi_{\text{BM}}(d)$:** Only under the extra hypothesis $g_{2,\text{nc}}(x\sigma) \le 1$ on $(1, u_*]$ does the bulk term reduce to $\phi v_{\text{lune},d}(u)$, giving $\Phi_{\text{BM}}(3) = 0.63946286$ ($u_* = 1.296118$) at $z = 6$. Because Theorem 2's near-contact divergence $g_{2,\text{nc}}(x\sigma) \sim c_\alpha(x-1)^{-\alpha} \to +\infty$ violates $g_{2,\text{nc}} \le 1$ near contact, real jammed packings have $\Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}] \approx 0.663\text{--}0.671 > 0.63946$; thus $0.63946286$ is **not** a bound on RCP (its valid content is the contrapositive: any $z_{\text{eff}}=6$ packing denser than $0.63946286$ must have $g_{2,\text{nc}} > 1$ on a set of positive measure inside $(\sigma, 1.296118\sigma]$).
- **Song, Wang & Makse (`0808.2186`, Eqs. 38–41; `0808.2196` Sec. 4.1):** SWM's factorized contact term $P_C(c) = \exp(-\frac{\sqrt{3}}{2} z(1 - 1/c))$ has initial slope $-\frac{\sqrt{3}}{2} z$ ($-5.1962$ at $z=6$), which is $\sqrt{3} \approx 1.7321\times$ steeper than the exact Bernoulli Lune Lemma slope $-\frac{1}{2} z$ ($-3.0000$). SWM explicitly restrict geometrical coordination to $Z(\mu) \le z \le 6$, excluding $z > 6$ crystals.

**Section 3B (Supplementary Audit of Zaccone 2022 and Crystal Rigidity):**
Supplementing Chen & Ni (`2201.06129`), Charbonneau & Morse (`2201.07629`), Blumenfeld (`2201.10550`), and Kranz (`2204.13901`), evaluating Zaccone's FCC-calibrated relation $\frac{\phi g(\phi)}{\phi_{\text{fcc}} g(\phi_{\text{fcc}})} = \frac{6}{12}$ across Clisby & McCoy's (2006) $B_2\text{--}B_{10}$ Padé approximants raises the root from $0.658963$ (PY virial) to $0.675344$ (Padé $[4/4]$), $0.677377$ (Carnahan–Starling), $0.680860$ (PY compressibility), $0.687440$ (Padé $[5/3]$), and $0.693446$ (Padé $[3/5]$). Along strictly jammed isolated-vacancy FCC branches ($\phi(z) = \frac{12}{24-z}\phi_{\text{fcc}}$, certified via Farkas-Lemma LP + SVD for $k=1,3,5,7$ vacancies in FCC(32)), $d\phi/dz|_{12} = \phi_{\text{fcc}}/12 = 0.061707$ is $6.98\times$ steeper than Zaccone-PY ($0.008845$) and $8.97\times$ steeper than Zaccone-CS ($0.006878$). Diluted crystals are not random packings and do not refute amorphous-only theories. We also confirm via LP+SVD that unreinforced tunneled FCC ($6\times 6\times 3$, $N=72$) fails first-order collective jamming (rank $211/213$), reinforced tunneled FCC (`3x3x6`, `3x3x9`) is strictly first-order jammed, simple cubic ($N=8$, $z=6$) is not collectively jammed (rank $12/21$), and $L1_2$ (3/4-FCC, $N=24$, $z=8$) has a strict isotropic self-stress with first-order rank $63/69$ (second-order/prestress-stable per Torquato & Stillinger 2007).

---

### 4. Multi-Protocol 3D Hard-Sphere Methodology & Cross-Platform Stability Analysis

All 45 configurations ($N = 128$: 10 `ohern`, 10 `veto0`, 5 `bro015`; $N = 256$: 8 `ohern`, 8 `veto0`, 4 `pcryst`) are generated sequentially in one process (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, canonical `np.lexsort` pair ordering) using four protocols: (1) `ohern` (O'Hern et al. 2003 rapid quench via FIRE + L-BFGS-B secant bracketing to $U/N \in [10^{-12}, 2\times 10^{-10}]$, $\|\nabla U\|_\infty < 10^{-9}$, with up to 3 avalanche recovery attempts); (2) `bro015` (Wilken et al. 2023 Biased Random Organization at $\epsilon = 0.015$); (3) `veto0` (5000-step Langevin compression at $T_{\text{eff}} = 6\times 10^{-4}$ with periodic $f_{\text{cr7}} = 0$ veto rewinds); and (4) `pcryst` (seeded partial-crystal annealing). Collective jamming is certified via iterative Farkas-Lemma LP rattler pruning and harmonic dynamical-matrix eigenvalues ($|\lambda_{1..3}| < 10^{-6}$, $\lambda_4 > 10^{-6}$). Local order uses global $Q_6$, Lechner–Dellago $\langle\bar{q}_6\rangle$, Voronoi-weighted $q_6^{\text{Vor}}$ (Mickel et al. 2013), and coherent crystalline fraction $f_{\text{cr7}}$ (enforcing the intensive amorphous threshold $f_{\text{cr7}} \le 0.01$).

**Diagnosis of cross-machine trajectory divergence and structural fixes:**
1. *Chaotic inherent-structure basin switching:* Soft-sphere energy minimization from disordered states traverses saddle manifolds with positive Lyapunov exponent, so $O(10^{-15}\text{--}10^{-13})$ rounding differences across CPU SIMD/FMA instruction sets, BLAS libraries (OpenBLAS vs. MKL vs. Accelerate), or SciPy L-BFGS-B builds switch individual packings into neighboring jammed basins (shifting single-packing $\phi_J$ by $\pm 0.005$ and occasionally creating/eliminating a finite-size 2-sphere buckler zero mode with $N_c = 3N_b - 3$). Therefore single-trajectory numbers (such as exact `44/45` vs `45/45` or a single-machine `dphi`) are **not** cross-machine constants; only ensemble distributions and cross-platform ranges are stable scientific observables.
2. *Elimination of periodic-box perfect-FCC runaway in `pcryst_256`:* In the previous submission, embedding an **axis-aligned** FCC seed in an $N = 256 = 4\times 4^3$ cubic periodic box created exact periodic commensurability, allowing $10^{-13}$ rounding drift during Langevin annealing to flip a seed into a defect-free periodic $4\times 4\times 4$ FCC crystal ($f_{\text{cr7}} = 1.00, \phi = 0.74048, z = 12$). Applying a fixed incommensurate rotation $R_{\text{rot}} = R_z(0.41)R_y(0.73)R_x(0.59) \in SO(3)$ to the FCC seed eliminates periodic registration topologically: across all 6 simulated platforms (21 jammed realizations), zero packings snap to $z=12$ FCC ($z_b \le 6.049$ everywhere), and all remain defective isostatic partial crystals strictly below the two-phase mixing bound $\phi_{\text{mix}}(f_{\text{cr7}})$.

## Verification

`verify.py` uses **only** Python 3 stdlib, `numpy`, and `scipy` (no network). Running twice consecutively from `/workspace/submission/PC-000531/` via
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B -W error verify.py`
exited with **code 0**, zero warnings, in **190.9s** (also verified under `OMP_NUM_THREADS=4`, with **bit-for-bit identical output** outside the two wall-clock timing lines).

**Cross-platform perturbation stability suite (`P0`–`P5`, 6 simulated platforms):** To characterize cross-machine stability directly, we ran the exact 45-packing ensemble across 6 distinct numerical environments: `P0` (baseline `verify.py`), `P1`/`P2`/`P3` (initial coordinate perturbations $10^{-14}, 10^{-13}, 10^{-12}$), `P4` (`maxcor=15` + $10^{-13}$ pert), and `P5` (`maxcor=25`, $5\times$ `gtol` + $10^{-13}$ pert). **All 6/6 platforms passed 100% of assertions in `verify.py`**, yielding the following stable cross-platform ranges:

| Observable (45-packing ensemble) | Baseline `verify.py` (`P0`) | Cross-Platform Range (`P0`–`P5`, 6 platforms) | Median (`P0`–`P5`) |
|---|---|---|---|
| Runtime (1 CPU core) | `190.9s` | `185–261s` | `222s` |
| Certified collectively jammed | `43/45` (`95.6%`) | `43–45/45` (`95.6–100%`) | `44/45` |
| $N=128$ `ohern` ($f_{\text{cr7}}\le 0.01$) | `0.63159 ± 0.00086` (`sd=0.00272`) | `[0.62951, 0.63303]` | `0.63159` |
| $N=128$ `veto0` ($f_{\text{cr7}}\le 0.01$) | `0.63628 ± 0.00098` (`sd=0.00311`) | `[0.63591, 0.63642]` | `0.63606` |
| $N=128$ `veto0 - ohern` ($f_{\text{cr7}}\le 0.01$) | `+0.00469 ± 0.00131` (`3.6σ`) | `[+0.00303, +0.00657]` (`1.9–3.7σ`) | `+0.00463` |
| $N=128$ `bro015` (5/5 jammed all 6) | `0.62865 ± 0.00158` (`sd=0.00353`) | `[0.62654, 0.62895]` | `0.62837` |
| $N=256$ `ohern` ($f_{\text{cr7}}\le 0.01$) | `0.63195 ± 0.00179` (`sd=0.00439`) | `[0.63137, 0.63389]` | `0.63228` |
| $N=256$ `veto0` ($f_{\text{cr7}}\le 0.01$) | `0.63800 ± 0.00091` (`sd=0.00256`) | `[0.63799, 0.63831]` | `0.63817` |
| $N=256$ `veto0 - ohern` ($f_{\text{cr7}}\le 0.01$) | `+0.00606 ± 0.00201` (`3.0σ`) | `[+0.00428, +0.00662]` (`2.5–4.2σ`) | `+0.00594` |
| Rotated `pcryst_256`: `f_cr7` span | `0.285–0.914` (`3/4` jammed) | min `[0.273, 0.297]`, max `[0.402, 0.961]` | `0.287–0.912` |
| Rotated `pcryst_256`: $\phi_J$ & max $z_b$ | `0.6375–0.6706`, $z_b\le 6.008$ | $\phi_J$ `[0.6375, 0.6751]`, $z_b \le 6.049$ (0 FCC) | `0.6376–0.6710` |
| Thm 2 single-packing $\tau_{\text{Gauss}}(0.0005)/\tau_{\text{asym}}$ | `1.0598 ± 0.0035` (`r=0.8688`) | `[1.0582, 1.0709]` (`r` in `[0.461, 0.869]`) | `1.0616` |
| Thm 2 `oh - vt` $\tau_{\text{Gauss}}(0.05)$ / `(0.0005)` | `-0.53 ± 0.21` / `+20.1 ± 9.7` | `[-0.69, -0.41]` / `[+6.7, +20.1]` (large `sd`) | `-0.54` / `+7.9` |
| Thm 3A Voronoi lune slack (`bernErr`/`rayErr`) | `[+0.0299, +0.0372]` (`<=0.0026`/`0.0011`) | `[+0.0299, +0.0384]` (`<=0.0035`/`0.0017`) | `+0.030–0.037` |

Complete verbatim output of `verify.py` (baseline single-core realization `P0`):

```text
==============================================================================
PART 1: THEOREM 1 — 7-ORIENTATION NULL-Q1..Q6 FCC POLYCRYSTAL & HIGHER ORDER
==============================================================================
Single FCC crystal: phi_fcc = 0.74048049, Q4 = 0.19094065, Q6 = 0.57452426
45-deg z-rotation pair overlap <q6(0), q6(Rz(pi/4))>/||q6||^2 = -0.7500000000 (exact -3/4)
5-cube icosahedral compound: Q4 = 1.949e-16, Q6 = 0.33684471
Cubic roots (t1, t2, t3) = (0.75038355, 0.17852201, 0.07109444)
Unit axis u = (0.86624682, 0.42251865, 0.26663540)
Vieta checks: sum(u_i^2)=1.000000000000, sum(u_i^4)=0.600000000000 (3/5), prod(u_i^2)=0.009523809524 (1/105)
7-orientation FCC polycrystal global Steinhardt invariants Q_1 .. Q_12:
  l= 1: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 2: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 3: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 4: Q_l(7-grain) =   0.00000000  (single FCC: 0.19094065)
  l= 5: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 6: Q_l(7-grain) =   0.00000000  (single FCC: 0.57452426)
  l= 7: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l= 8: Q_l(7-grain) =   0.23482691  (single FCC: 0.40391456)
  l= 9: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l=10: Q_l(7-grain) =   0.00450044  (single FCC: 0.01285704)
  l=11: Q_l(7-grain) =   0.00000000  (single FCC: 0.00000000)
  l=12: Q_l(7-grain) =   0.19645177  (single FCC: 0.60008302)
Torquato et al. (2000) radial order T on 7-grain FCC (N_C=7, delta=0.196):
  Shell denominator sum(n_FCC - n_ideal) = 36.3918; interior T = 1.0000 (T = 1 - O(sigma/L_g) -> 1)
  Conclusion: Q_1..Q_6 vanish while global Q_8=0.2348, Q_12=0.1965, T -> 1 remain > 0.

==============================================================================
PART 2: THEOREM 2 — C^2 CONTACT ASYMPTOTICS OF TAU(K) & COUNTEREXAMPLE
==============================================================================

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (+0.00)*exp(-4.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 10.12802388 | +pi*z*b/(6*phi) = +0.00000000 | combined pi*z*(b-1)/(6*phi) = -4.90873852
  K= 100.0: total=   79.2259 vs corr=   79.8841 (err=-0.6581, uncorr_err=-0.6581) | cn_const_est=-0.2553 (exact +0.0000)
  K= 400.0: total=  275.3334 vs corr=  275.6262 (err=-0.2928, uncorr_err=-0.2928) | cn_const_est=-0.1222 (exact +0.0000)
  K=1600.0: total= 1030.6296 vs corr= 1030.7614 (err=-0.1319, uncorr_err=-0.1319) | cn_const_est=-0.0560 (exact +0.0000)
  K=6400.0: total= 4000.2022 vs corr= 4000.2633 (err=-0.0611, uncorr_err=-0.0611) | cn_const_est=-0.0273 (exact +0.0000)
  Decay ratio |err(1600)/err(6400)| = 2.159 (sharp O(Q^-(1-alpha)) ratio 4^(1-alpha) = 2.257)

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (+1.00)*exp(-4.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 16.71637153 | +pi*z*b/(6*phi) = +4.90873852 | combined pi*z*(b-1)/(6*phi) = +0.00000000
  K= 100.0: total=   90.1128 vs corr=   91.3811 (err=-1.2683, uncorr_err=+3.6404) | cn_const_est=+4.5525 (exact +4.9087)
  K= 400.0: total=  286.6078 vs corr=  287.1233 (err=-0.5155, uncorr_err=+4.3932) | cn_const_est=+4.7648 (exact +4.9087)
  K=1600.0: total= 1042.0378 vs corr= 1042.2585 (err=-0.2208, uncorr_err=+4.6880) | cn_const_est=+4.8472 (exact +4.9087)
  K=6400.0: total= 4011.6623 vs corr= 4011.7604 (err=-0.0981, uncorr_err=+4.8106) | cn_const_est=+4.8798 (exact +4.9087)
  Decay ratio |err(1600)/err(6400)| = 2.250 (sharp O(Q^-(1-alpha)) ratio 4^(1-alpha) = 2.257)

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (-0.50)*exp(-3.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 8.32652107 | +pi*z*b/(6*phi) = -2.45436926 | combined pi*z*(b-1)/(6*phi) = -7.36310778
  K= 100.0: total=   75.2289 vs corr=   75.6282 (err=-0.3992, uncorr_err=-2.8536) | cn_const_est=-2.6748 (exact -2.4544)
  K= 400.0: total=  271.1775 vs corr=  271.3704 (err=-0.1929, uncorr_err=-2.6473) | cn_const_est=-2.5696 (exact -2.4544)
  K=1600.0: total= 1026.4153 vs corr= 1026.5056 (err=-0.0903, uncorr_err=-2.5447) | cn_const_est=-2.5086 (exact -2.4544)
  K=6400.0: total= 3995.9641 vs corr= 3996.0074 (err=-0.0433, uncorr_err=-2.4977) | cn_const_est=-2.4812 (exact -2.4544)
  Decay ratio |err(1600)/err(6400)| = 2.086 (sharp O(Q^-(1-alpha)) ratio 4^(1-alpha) = 2.257)

Model h_nc(x) = 0.35*(x-1)^(-0.41269)*exp(-4.0*(x-1)) + (+2.00)*exp(-5.0*(x-1)) at z=6.0, phi=0.64:
  tau_nc = 24.65784418 | +pi*z*b/(6*phi) = +9.81747704 | combined pi*z*(b-1)/(6*phi) = +4.90873852
  K= 100.0: total=  102.2083 vs corr=  104.2314 (err=-2.0230, uncorr_err=+7.7945) | cn_const_est=+9.2983 (exact +9.8175)
  K= 400.0: total=  299.1994 vs corr=  299.9735 (err=-0.7741, uncorr_err=+9.0433) | cn_const_est=+9.6362 (exact +9.8175)
  K=1600.0: total= 1054.7902 vs corr= 1055.1087 (err=-0.3186, uncorr_err=+9.4989) | cn_const_est=+9.7464 (exact +9.8175)
  K=6400.0: total= 4024.4733 vs corr= 4024.6106 (err=-0.1373, uncorr_err=+9.6801) | cn_const_est=+9.7860 (exact +9.8175)
  Decay ratio |err(1600)/err(6400)| = 2.319 (sharp O(Q^-(1-alpha)) ratio 4^(1-alpha) = 2.257)

Counterexample verification: r_osc(1+u) = u^(1/2) * sin(u^(-12)) * chi(u) (Holder eta=0.5, not C^1):
  Exponents: Parseval tail 2/13 = 0.15385 < 1 - 2*alpha = 0.17462 (violates o(Q^-(1-2*alpha)))
  Analytical stationary-phase amplitude C_sp = 0.42082565; tail coeff pi*12^(2/13) = 4.60444995
  Peak q=  50000.4 (u0=0.5267): I_osc_num=+1.2496784e-03 vs sp_pred=+1.2496763e-03 (ratio=1.00000)
  Peak q= 200001.4 (u0=0.4734): I_osc_num=+5.4202923e-04 vs sp_pred=+5.4203041e-04 (ratio=1.00000)
  Peak q=1000000.4 (u0=0.4183): I_osc_num=+2.0585815e-04 vs sp_pred=+2.0585616e-04 (ratio=1.00001)
  Tail density q0=  50000: 8*<I_osc^2>*q^(15/13) = 1.651018 vs pred 1.651071 (ratio=0.99997)
  Tail density q0= 200000: 8*<I_osc^2>*q^(15/13) = 1.537823 vs pred 1.537853 (ratio=0.99998)
  Tail density q0=1000000: 8*<I_osc^2>*q^(15/13) = 1.424954 vs pred 1.424929 (ratio=1.00002)

Gaussian real-space cross-term verification (singular coeff C_G = 2.227871):
  b=+0.0, eps=0.0100: num=  +9.7040, pred=  +9.9941 (err=-0.2901)
  b=+0.0, eps=0.0020: num= +23.9032, pred= +24.0466 (err=-0.1434)
  b=+0.0, eps=0.0005: num= +46.3048, pred= +46.4001 (err=-0.0953)
  b=+1.0, eps=0.0100: num= +14.4509, pred= +14.9029 (err=-0.4520)
  b=+1.0, eps=0.0020: num= +28.7788, pred= +28.9553 (err=-0.1765)
  b=+1.0, eps=0.0005: num= +51.2052, pred= +51.3088 (err=-0.1036)

Model-specific fixed-z inversion check (tested fixed-h_nc models ONLY: z=6, A=0.35, beta=gamma=4, b in {0,1}):
  [b=0] K= 10.0: tau(0.64)=  10.3708 > tau(0.66)=  10.0086 (ratio=1.0362, lim=1.0635)
  [b=0] K= 20.0: tau(0.64)=  20.1595 > tau(0.66)=  19.3534 (ratio=1.0417, lim=1.0635)
  [b=0] K= 50.0: tau(0.64)=  43.7885 > tau(0.66)=  41.7481 (ratio=1.0489, lim=1.0635)
  [b=0] K=100.0: tau(0.64)=  79.2260 > tau(0.66)=  75.2300 (ratio=1.0531, lim=1.0635)
  [b=1] K= 10.0: tau(0.64)=  18.1978 > tau(0.66)=  17.7178 (ratio=1.0271, lim=1.0635)
  [b=1] K= 20.0: tau(0.64)=  29.6586 > tau(0.66)=  28.7166 (ratio=1.0328, lim=1.0635)
  [b=1] K= 50.0: tau(0.64)=  54.2435 > tau(0.66)=  52.0608 (ratio=1.0419, lim=1.0635)
  [b=1] K=100.0: tau(0.64)=  90.1129 > tau(0.66)=  85.9712 (ratio=1.0482, lim=1.0635)

==============================================================================
PART 3A: THEOREM 3A — d-DIMENSIONAL BERNOULLI-MARKOV VORONOI LUNE BOUNDS
==============================================================================
Exact d=3 contacts-only rational bound phi <= (z-2)^2 / (z*(z-1)):
  z= 4: u*=2.0000, phi <=    1/3 = 0.333333
  z= 6: u*=1.5000, phi <=   8/15 = 0.533333
  z= 7: u*=1.4000, phi <=  25/42 = 0.595238
  z= 8: u*=1.3333, phi <=   9/14 = 0.642857
  z=10: u*=1.2500, phi <=  32/45 = 0.711111
  z=12: u*=1.2000, phi <=  25/33 = 0.757576

Contacts-only bound on optimal close-packed lattices (2nd shell at sqrt(2) > u*):
  d= 2 A2 (hex)  (z=  6): u*=1.154701 < sqrt(2) | phi_exact=0.906900 <= Phi_0=0.906900 (ratio=1.0000)
  d= 3 FCC/HCP   (z= 12): u*=1.200000 < sqrt(2) | phi_exact=0.740480 <= Phi_0=0.757576 (ratio=1.0231)
  d= 4 D4        (z= 24): u*=1.207622 < sqrt(2) | phi_exact=0.616850 <= Phi_0=0.632749 (ratio=1.0258)
  d= 8 E8        (z=240): u*=1.236745 < sqrt(2) | phi_exact=0.253670 <= Phi_0=0.265002 (ratio=1.0447)

Conditional isostatic (z=2d) uncorrelated-bulk threshold Phi_BM(d) [holds ONLY if g2_nc <= 1 on (1, u*]]:
    d  z=2d      Phi_BM(d)   2^d*Phi_BM        u_*
    2     4     0.84758064      3.39032   1.225039
    3     6     0.63946286      5.11570   1.296118
    4     8     0.45295170      7.24723   1.343422
    5    10     0.30853626      9.87316   1.378426
    6    12     0.20507491     13.12479   1.405343
    8    16     0.08728247     22.34431   1.442778
   10    20     0.03671657     37.59777   1.465209
   12    24     0.01569869     64.30182   1.477400
   16    32     0.00315754    206.93230   1.482933
   20    40     0.00071520    749.94530   1.477036
  NOTE: Because Theorem 2's quasi-contact singularity gives g2_nc(x) -> +inf as x -> 1+,
  real jammed packings violate g2_nc <= 1 near contact; 0.63946286 is NOT a bound on RCP.
  SWM (2008, arXiv:0808.2186 Eq. 41) contact slope at u->1+: (sqrt(3)/2)*z = 5.1962
  vs exact Bernoulli Lune Lemma slope (1/2)*z = 3.0000 (SWM is sqrt(3)=1.7321x steeper).

==============================================================================
PART 3B: SUPPLEMENTARY QUANTITATIVE AUDIT OF ZACCONE (2022) & CRYSTAL RIGIDITY
==============================================================================
Zaccone (2022) eq. phi*g(phi)/(phi_fcc*g(phi_fcc)) = 6/12 across 3D fluid EOS hierarchy:
  PY virial (Zaccone 2022)  : g(0.494)=4.8704 | phi_RCP = 0.658963
  Pade [4/4] (B2..B10)      : g(0.494)=5.8192 | phi_RCP = 0.675344
  Carnahan-Starling         : g(0.494)=5.8122 | phi_RCP = 0.677377
  PY compressibility        : g(0.494)=6.2832 | phi_RCP = 0.680860
  Pade [5/3] (B2..B10)      : g(0.494)=5.8285 | phi_RCP = 0.687440
  Pade [3/5] (B2..B10)      : g(0.494)=5.8296 | phi_RCP = 0.693446

Slope d(phi)/dz at Zaccone's FCC anchor z=12: isolated-vacancy FCC = 0.061707 vs Zaccone-PY = 0.008845 (ratio 6.98x), Zaccone-CS = 0.006878 (ratio 8.97x)
Note: Chen & Ni (arXiv:2201.06129) already noted EOS dependence & SC z=6 crystal (phi_SC=0.523599);
diluted crystals are NOT random packings, and Song-Wang-Makse (2008, arXiv:0808.2196 Sec. 4.1)
explicitly restrict their geometrical coordination number to z <= 6 (excluding z > 6 crystals).

Farkas-Lemma LP + SVD first-order rigidity checks on crystal subpackings (cf. Torquato & Stillinger 2007):
  FCC (N=32)                 : phi=0.740480, z=12.0000, strict_1st=True
  FCC(32)-1 isolated vac     : phi=0.717340, z=11.6129, strict_1st=True (Zaccone-PY=0.7370, diff=+0.0196)
  FCC(32)-3 isolated vac     : phi=0.671060, z=10.7586, strict_1st=True (Zaccone-PY=0.7287, diff=+0.0576)
  FCC(32)-5 isolated vac     : phi=0.624780, z=9.7778, strict_1st=True (Zaccone-PY=0.7180, diff=+0.0933)
  FCC(32)-7 isolated vac     : phi=0.578500, z=8.6400, strict_1st=True (Zaccone-PY=0.7038, diff=+0.1253)
  Unreinf tunneled 6x6x3 (N=72): phi=0.493654, z=7.0000, coll_1st=False (211/213), strict_1st=False
  Reinf tunneled 3x3x6   (N=39): phi=0.534791, z=8.0000, coll_1st=True (114/114), strict_1st=True
  Reinf tunneled 3x3x9   (N=57): phi=0.521079, z=7.6842, coll_1st=True (168/168), strict_1st=True
  Simple Cubic (N=8)         : phi=0.523599, z=6.0000, coll_1st=False (rank 12/21)
  L1_2 3/4-FCC (N=24)        : phi=0.555360, z=8.0000, rank_coll=63/69, strict_stress=True (2nd-order/prestress-stable per T&S 2007)

==============================================================================
PART 4: DETERMINISTIC 3D HARD-SPHERE MULTI-PROTOCOL ENSEMBLE (SINGLE-CORE)
==============================================================================
Generating & certifying 45 3D monodisperse hard-sphere packings (1 process, deterministic)...
Finished 45 packings in 188.9s!

Tag            N   nJam    phi_J      sd     sem    z_b    f_r     Q6  q6_bar  q6_Vor   f_cr7  f<=1%
----------------------------------------------------------------------------------------------------
ohern_128    128 10/10   0.63159 0.00272 0.00086  5.976 0.0187 0.0882  0.1739  0.4101  0.0000 10/10 
bro015_128   128  5/5    0.62865 0.00353 0.00158  5.987 0.0109 0.0963  0.1760  0.4095  0.0000  5/5  
veto0_128    128 10/10   0.63628 0.00311 0.00098  5.973 0.0141 0.1055  0.1823  0.4114  0.0016 10/10 
ohern_256    256  7/8    0.63269 0.00447 0.00169  6.005 0.0140 0.0720  0.1796  0.4041  0.0028  6/7  
veto0_256    256  8/8    0.63800 0.00256 0.00091  6.007 0.0161 0.0746  0.1803  0.4120  0.0015  8/8  
pcryst_256   256  3/4    0.64915 0.01858 0.01073  6.003 0.0195 0.3041  0.3451  0.4654  0.4974  0/3  

Total certified collectively jammed: 43/45 (95.6%)

Intensive amorphous criterion (jammed=True AND f_cryst_7 <= 0.01) protocol separation (mean +- SEM, [sd]):
  N=128: ohern=0.63159+-0.00086 [sd=0.00272, n=10] vs veto0=0.63628+-0.00098 [sd=0.00311, n=10] | dphi=+0.00469+-0.00131 (3.6 sigma)
  N=256: ohern=0.63195+-0.00179 [sd=0.00439, n=6] vs veto0=0.63800+-0.00091 [sd=0.00256, n=8] | dphi=+0.00606+-0.00201 (3.0 sigma)

N=256 certified collectively jammed density envelope vs local crystallinity (n=18):
  f_cr7 <= 0.00 (n=10): phi_J in [0.62926 (ohern_256), 0.64058 (veto0_256, f_cr7=0.0000, q6_bar=0.1867, q6_Vor=0.4184)]
  f_cr7 <= 0.01 (n=14): phi_J in [0.62710 (ohern_256), 0.64058 (veto0_256, f_cr7=0.0000, q6_bar=0.1867, q6_Vor=0.4184)]
  f_cr7 <= 0.05 (n=15): phi_J in [0.62710 (ohern_256), 0.64058 (veto0_256, f_cr7=0.0000, q6_bar=0.1867, q6_Vor=0.4184)]
  f_cr7 <= 0.50 (n=17): phi_J in [0.62710 (ohern_256), 0.64058 (veto0_256, f_cr7=0.0000, q6_bar=0.1867, q6_Vor=0.4184)]
  f_cr7 <= 0.95 (n=18): phi_J in [0.62710 (ohern_256), 0.67058 (pcryst_256, f_cr7=0.9141, q6_bar=0.4740, q6_Vor=0.5178)]
  f_cr7 <= 1.00 (n=18): phi_J in [0.62710 (ohern_256), 0.67058 (pcryst_256, f_cr7=0.9141, q6_bar=0.4740, q6_Vor=0.5178)]

Incommensurately rotated partially crystalline N=256 packings vs two-phase mixing bound (phi_am=0.63800, phi_fcc=0.74048):
  seed=82011: phi_J=0.63939 <= phi_mix=0.66422 | z_b=5.992 f_r=0.0195 | Q6=0.2252 q6_bar=0.2812 q6_Vor=0.4400 f_cr7=0.2852
  seed=83008: phi_J=0.63749 <= phi_mix=0.66496 | z_b=6.008 f_r=0.0234 | Q6=0.2254 q6_bar=0.2801 q6_Vor=0.4385 f_cr7=0.2930
  seed=82003: phi_J=0.67058 <= phi_mix=0.73040 | z_b=6.008 f_r=0.0156 | Q6=0.4616 q6_bar=0.4740 q6_Vor=0.5178 f_cr7=0.9141

Real-packing Theorem 2 check (N=256, amorphous f_cr7 <= 0.01: ohern n=6, veto0 n=8):
  Single-packing contact-peak scaling at eps=0.0005 across all n=14 amorphous packings:
    Pearson corr(tau_Gauss, sqrt(pi)/(288*eps)*(z_eff/phi)^2) = 0.8688
    Mean ratio tau_Gauss / tau_asym = 1.0598 +- 0.0035 [sd=0.0131]
    Mean subleading excess (tau_Gauss - tau_asym) = +63.58 +- 3.47 [sd=12.97]
  Ensemble-averaged per-packing tau_Gauss(eps) comparison (ohern vs veto0, mean +- SEM [sd]):
    eps=0.0500: oh=   17.50+- 0.17 [sd= 0.41] | vt=   18.03+- 0.13 [sd= 0.37] | diff=  -0.53+- 0.21 (-2.47 sigma)
    eps=0.0100: oh=   72.21+- 0.34 [sd= 0.84] | vt=   71.87+- 0.22 [sd= 0.61] | diff=  +0.34+- 0.41 (+0.83 sigma)
    eps=0.0020: oh=  306.40+- 0.92 [sd= 2.26] | vt=  301.85+- 1.03 [sd= 2.90] | diff=  +4.56+- 1.38 (+3.31 sigma)
    eps=0.0005: oh= 1142.07+- 7.42 [sd=18.18] | vt= 1121.95+- 6.22 [sd=17.58] | diff= +20.12+- 9.68 (+2.08 sigma)

Real-packing Theorem 3A check: Bernoulli-Markov Voronoi lune bound on N=256 packings:
  ohern_256   (seed=72100): phi_J=0.62710 <= Phi_BM=0.66264 (slack=+0.03553) | bernErr=0.0016, rayErr=0.0007, f_cr7=0.0078, tau_nc=11.546
  ohern_256   (seed=72101): phi_J=0.62932 <= Phi_BM=0.66444 (slack=+0.03512) | bernErr=0.0022, rayErr=0.0004, f_cr7=0.0000, tau_nc=12.040
  veto0_256   (seed=72200): phi_J=0.63388 <= Phi_BM=0.66574 (slack=+0.03186) | bernErr=0.0019, rayErr=0.0004, f_cr7=0.0039, tau_nc=11.840
  pcryst_256  (seed=83008): phi_J=0.63749 <= Phi_BM=0.67471 (slack=+0.03722) | bernErr=0.0017, rayErr=0.0003, f_cr7=0.2930, tau_nc=20.908
  pcryst_256  (seed=82011): phi_J=0.63939 <= Phi_BM=0.67481 (slack=+0.03542) | bernErr=0.0011, rayErr=0.0006, f_cr7=0.2852, tau_nc=19.692
  veto0_256   (seed=72201): phi_J=0.64058 <= Phi_BM=0.67052 (slack=+0.02994) | bernErr=0.0026, rayErr=0.0011, f_cr7=0.0000, tau_nc=13.357
  pcryst_256  (seed=82003): phi_J=0.67058 <= Phi_BM=0.70359 (slack=+0.03301) | bernErr=0.0025, rayErr=0.0007, f_cr7=0.9141, tau_nc=64.334

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 190.9s!
==============================================================================
```

## Sources

Every source below was downloaded as a full PDF into `/workspace/work/PC-000531/pdfs/` and opened directly:

1. S. Torquato, T. M. Truskett, and P. G. Debenedetti, *"Is Random Close Packing of Spheres Well Defined?"*, *Phys. Rev. Lett.* **84**, 2064–2067 (2000). arXiv: [cond-mat/0003416](https://arxiv.org/pdf/cond-mat/0003416).
2. Y. Jin and H. Yoshino, *"A jamming plane of sphere packings"*, *Proc. Natl. Acad. Sci. USA* **118**, e2021794118 (2021). arXiv: [2003.10814](https://arxiv.org/pdf/2003.10814).
3. A. Zaccone, *"Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$"*, *Phys. Rev. Lett.* **128**, 028002 (2022). arXiv: [2201.04541](https://arxiv.org/pdf/2201.04541). (Erratum *Phys. Rev. Lett.* **129**, 039901(E) (2022) discussed in Chen & Ni, `arXiv:2201.06129v4` Addendum.)
4. D. Chen and R. Ni, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022, v4 with Addendum). arXiv: [2201.06129](https://arxiv.org/pdf/2201.06129).
5. P. Charbonneau and P. K. Morse, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022). arXiv: [2201.07629](https://arxiv.org/pdf/2201.07629).
6. R. Blumenfeld, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022, v4 with Addendum). arXiv: [2201.10550](https://arxiv.org/pdf/2201.10550).
7. W. T. Kranz, *"Comment on 'Explicit Analytical Solution for Random Close Packing in $d=2$ and $d=3$'"* (2022, v3). arXiv: [2204.13901](https://arxiv.org/pdf/2204.13901).
8. C. Song, P. Wang, Y. Jin, and H. A. Makse, *"Jamming I: A volume function for jammed matter"*, *Physica A* **389**, 4497–4509 (2010) (extended Part I of Song, Wang & Makse, *Nature* **453**, 629 (2008)). arXiv: [0808.2186](https://arxiv.org/pdf/0808.2186).
9. P. Wang, C. Song, Y. Jin, and H. A. Makse, *"Jamming II: Edwards' statistical mechanics of random packings of hard spheres"*, *Physica A* **389**, 4510–4527 (2010) (extended Part II of Song, Wang & Makse, *Nature* **453**, 629 (2008)). arXiv: [0808.2196](https://arxiv.org/pdf/0808.2196).
10. C. S. O'Hern, L. E. Silbert, A. J. Liu, and S. R. Nagel, *"Jamming at zero temperature and zero applied stress: The epitome of disorder"*, *Phys. Rev. E* **68**, 011306 (2003). arXiv: [cond-mat/0304421](https://arxiv.org/pdf/cond-mat/0304421).
11. A. Donev, S. Torquato, F. H. Stillinger, and R. Connelly, *"A linear programming algorithm to test for jamming in hard-sphere packings"*, *J. Comput. Phys.* **197**, 139–166 (2004). arXiv: [cond-mat/0208502](https://arxiv.org/pdf/cond-mat/0208502).
12. S. Torquato and F. H. Stillinger, *"Toward the jamming threshold of sphere packings: Tunneled crystals"*, *J. Appl. Phys.* **102**, 093511 (2007). arXiv: [0707.4263](https://arxiv.org/pdf/0707.4263).
13. S. Torquato, G. Zhang, and F. H. Stillinger, *"Ensemble Theory for Stealthy Hyperuniform Disordered Ground States"*, *Phys. Rev. X* **5**, 021020 (2015) (defines $\tau$ in Sec. VII.C, Eqs. 80–81). arXiv: [1503.06436](https://arxiv.org/pdf/1503.06436).
14. P. Charbonneau, J. Kurchan, G. Parisi, P. Urbani, and F. Zamponi, *"Fractal free energy landscapes in structural glasses"*, *Nat. Commun.* **5**, 3725 (2014). arXiv: [1404.6809](https://arxiv.org/pdf/1404.6809).
15. N. Clisby and B. M. McCoy, *"Ninth and Tenth Order Virial Coefficients for Hard Spheres in $D$ Dimensions"*, *J. Stat. Phys.* **122**, 15–57 (2006). arXiv: [cond-mat/0503525](https://arxiv.org/pdf/cond-mat/0503525).
16. W. Lechner and C. Dellago, *"Accurate determination of crystal structures based on averaged local bond order parameters"*, *J. Chem. Phys.* **129**, 114707 (2008). arXiv: [0806.3345](https://arxiv.org/pdf/0806.3345).
17. S. C. Kapfer, W. Mickel, K. Mecke, and G. E. Schröder-Turk, *"Jammed spheres: Minkowski tensors reveal onset of local crystallinity"*, *Phys. Rev. E* **85**, 030301(R) (2012). arXiv: [1201.6570](https://arxiv.org/pdf/1201.6570).
18. W. Mickel, S. C. Kapfer, G. E. Schröder-Turk, and K. Mecke, *"Shortcomings of the bond orientational order parameters for the analysis of disordered particulate matter"*, *J. Chem. Phys.* **138**, 044501 (2013). arXiv: [1209.6180](https://arxiv.org/pdf/1209.6180).
19. S. Wilken, A. Z. Guo, D. Levine, and P. M. Chaikin, *"Dynamical Approach to the Jamming Problem"*, *Phys. Rev. Lett.* **131**, 238202 (2023). arXiv: [2212.09913](https://arxiv.org/pdf/2212.09913).

## Comparison with known results

Round 2 revision of issue `#11576` (no earlier PC-531 submissions). Relative to the literature:

| Topic | Published Record | Contribution & Scope Here (`verify.py`) |
|---|---|---|
| **Global $Q_\ell, T$** | Torquato et al. (*PRL* **84**, 2064 (2000)) used global $Q_6$ and radial $T$ ($\phi_{\mathrm{MRJ}}\approx 0.64$). | **Thm 1:** 7-grain FCC polycrystal ($t^3-t^2+\frac{1}{5}t-\frac{1}{105}=0$) has $Q_1=\dots=Q_6=0$ at $\phi\to 0.74048$, while global $Q_8=0.2348$, $Q_{12}=0.1965$, $T\to 1$ survive—proving $Q_1\text{--}Q_6$ insufficient and $Q_6\not\equiv T$, not local metrics mandatory. |
| **Metric $\tau$** | Torquato et al. (*PRX* **5**, 021020 (2015)) defined $\tau$; Charbonneau et al. (*Nat. Commun.* 2014) found $\alpha=0.41269<1/2$. | **Thm 2:** $C^2$-contact asymptotics of $\tau_{\mathrm{trunc}}(K)$, $\tau_{\mathrm{Gauss}}(\epsilon)$ with jump $+\frac{\pi z_e(b-1)}{6\phi}$ and $O(Q^{-(1-\alpha)})$ error; verifies $u^{1/2}\sin(u^{-12})$'s $\Theta(Q^{-2/13})$ tail; $K\sigma\ge 10$ ordering for tested $b\in\{0,1\}$ models; 6-platform $\tau_{\mathrm{Gauss}}(0.0005)/\tau_{\mathrm{asym}}\in[1.058,1.071]$. |
| **Voronoi / SWM** | Song, Wang & Makse (*Nature* 2008; `0808.2186`, `0808.2196`) restrict $z\le 6$ with $P_C=\exp(-\frac{\sqrt{3}}{2}z(1-1/c))$, $\phi(6)=0.6340$. | **Thm 3A:** Unconditional $\phi\le\Phi_{\mathrm{BM}}[z_e,g_{2,\mathrm{nc}}]$ (exact on $[1,2/\sqrt{3}]$; slack $+0.030\text{--}0.038$ at $N=256$); SWM slope is $\sqrt{3}\times$ steeper; $\Phi_{\mathrm{BM}}(3)=0.63946$ requires $g_{2,\mathrm{nc}}\le 1$ (violated by Thm 2) and does **not** bound RCP. |
| **Zaccone & crystals** | Zaccone (*PRL* 2022) got $0.6590$ (PY); Chen & Ni (`2201.06129`) showed EOS dependence & SC crystal; Torquato & Stillinger (*JAP* 2007) studied tunneled FCC & $L1_2$. | **Sec 3B** (supplementary audit): $B_2\text{--}B_{10}$ Padé roots ($0.6753\text{--}0.6934$), $6.98\times$/$8.97\times$ vacancy-FCC slopes at $z=12$, and LP+SVD checks of tunneled FCC and $L1_2$. |
| **Protocols** | O'Hern et al. (*PRE* 2003), Kapfer et al. (*PRE* 2012, $\phi_c\approx 0.649$), Jin & Yoshino (*PNAS* 2021), Wilken et al. (*PRL* 2023). | **Part 4:** 6-platform ranges (45 packings, $95.6\text{--}100\%$ jammed): $N=256$ `veto0 - ohern` $\in[+0.0043,+0.0066]$ at $f_{\mathrm{cr7}}\le 0.01$; rotated `pcryst_256` stay isostatic ($z_b\le 6.05$, zero FCC) below $\phi_{\mathrm{mix}}$. |
