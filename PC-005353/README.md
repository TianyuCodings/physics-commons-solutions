# PC-5353: Convergence of the chiral nuclear force expansion at N3LO with explicit Delta(1232) isobar degrees of freedom

# PC-5353: Convergence of the Chiral Nuclear Force Expansion at N³LO with Explicit Δ(1232) Isobar Degrees of Freedom

## Result

Explicit $\Delta(1232)$ isobar degrees of freedom in the small-scale expansion (SSE, counting $\Delta \equiv M_\Delta - \bar{M}_N = 293.0817\text{ MeV}$ as a soft scale) do **not** universally improve the convergence of chiral effective field theory ($\chi$EFT) at fourth order (N$^3$LO, $\mathcal{O}(\epsilon^4)$). Comparing $\Delta$-less and $\Delta$-full $\chi$EFT through N$^3$LO under consistent regulators, consistent heavy-baryon Roy–Steiner $\pi N$ low-energy constants (LECs), and identical low-energy fits reveals a sharp **order- and sector-dependent dichotomy** established by four quantitative results:

1. **Exact First Derivation and Evaluation of All Six N$^3$LO ($\epsilon^4$) $\Delta$-Full Ring Three-Nucleon Forces (3NFs) — Sign Reversal and Convergence Breakdown in the 3NF Ring Sector**:
   - Using the method of unitary transformations (MUT) / time-ordered perturbation theory (TOPT), we prove that five of the six N$^3$LO $\Delta$-full ring topologies ($\Delta\text{-WT-WT}$, $\Delta\text{-}N\text{-WT}$, $\Delta\Delta\text{-WT}$, $\Delta\Delta N$, $\Delta\Delta\Delta$) have zero three-nucleon $\eta$-space cuts and are strictly irreducible and unitarily unambiguous. In the sixth topology ($\Delta NN$), minimal Okubo TOPT generates an extra non-1D-Wick term $A_{DC}(w_1,w_2,w_3,\Delta)$, which is **identically cancelled** ($\text{ratio} = -1.000000000000$) by the KGE18 (`arXiv:1803.09613`, Appendix A Eq. (A.2)) renormalizability-constrained $\eta$-space unitary transformation $\delta V = -[S_{\rm FM}^\Delta, V_{\rm OPE}]$, with all remaining free UT parameters ($\alpha_{29}^\Delta, \alpha_{11}^\Delta$) dropping out identically. Thus all six N$^3$LO $\Delta$-full ring 3NFs are 100% unitarily unambiguous.
   - Because the double-$\Delta$ ring $\Delta\Delta N$ contains a single nucleon propagator generating a $2\pi\delta(l_0)$ pinch with no $NNN$ cut, its even part ($\Delta\Delta N_{\rm even}$) is **$\pi$-enhanced** ($1/(64\pi^3)$ vs. $1/(128\pi^4)$ for $1\Delta$) and purely algebraic in coordinate space, with exact pure-scalar component
     $$V_{\Delta\Delta N}^{\rm scalar} = +\frac{g_A^2 h_A^4 M_\pi^7}{36\pi^3 \Delta^2 F_\pi^6}(\vec\nabla_{12}\cdot\vec\nabla_{23})(\vec\nabla_{23}\cdot\vec\nabla_{31})(\vec\nabla_{31}\cdot\vec\nabla_{12})\, U_1(x_{12})U_1(x_{23})U_1(x_{31}),$$
     which is strictly orthogonal to the entire $1\Delta$ ring ($|\cos(\Delta\Delta N_{\rm even}, 1\Delta)| = 3.5\times 10^{-17}$) and comparable to or larger than $1\Delta$ across nuclear distances ($\|2\Delta\|/\|1\Delta\| = 1.217, 1.068, 0.948$ at $r = 1.0, 1.5, 2.0\text{ fm}$ for $h_A = 1.40, F_\pi = 92.2\text{ MeV}$; $1.115, 0.978, 0.868$ for $h_A = 1.34, F_\pi = 92.4\text{ MeV}$). Finite-$\Delta$ dynamics simultaneously enhances $1\Delta$ by $1.515\text{–}2.126\times$ over static $1/\Delta$ saturation while suppressing $3\Delta$ by $0.492\text{–}0.719\times$.
   - On equilateral triangles ($h_A=1.40, F_\pi=92.2\text{ MeV}$, N$^4$LO Roy–Steiner LECs), the multi-$\Delta$ rings completely **flip the sign** of the ring 3NF in the $^3$H ($S=1/2, T=1/2$) channel from repulsive (`+109.1, +3.490, +0.261 MeV` in $\Delta$-less N$^4$LO at $r=1.0, 1.5, 2.0\text{ fm}$) to strongly attractive (`-115.1, -1.966, -0.078 MeV` in $\Delta$-full N$^3$LO) and amplify pure-neutron $3n$ ($S=1/2, T=3/2$) attraction by $2.1\text{–}3.3\times$ (`-471.9, -10.085, -0.582 MeV` vs. `-143.4, -4.768, -0.369 MeV`). This sharply contrasts with the longest-range 2PE 3NF (`arXiv:1803.09613`), where $\Delta$-full NLO (Fujita–Miyazawa) captures $103\%$ of NNLO $\mathcal{A}(200)$ and $\Delta$-full N$^3$LO agrees with $\Delta$-less N$^3$LO to $1.3\%$ in $\mathcal{B}(200)$ and $7.9\%$ in $\mathcal{A}(200)$.
   - As an independent published-literature correction verified during benchmarking, we prove that KGE13 (`arXiv:1302.2872`, Phys. Rev. C 87, 054007 (2013)) Appendix A in momentum space is exact, whereas its coordinate-space Eq. (4.6) omits the $-2 U_1^s(x_{31})$ term in $\nabla_{31}^2 U_2^s(x_{31}) = (1+s^2)U_2^s(x_{31}) - 2 U_1^s(x_{31})$, causing a $13\text{–}45\%$ discrepancy at $r=1\text{–}2\text{ fm}$ that vanishes as $\mathcal{O}(1/r)$.

2. **Exact All-Six-Amplitude NNLO Spectral-Function-Regularization (SFR) $1/\tilde\Lambda$ Cutoff-Sensitivity Theorem**:
   - Extending Chen–Peng–Lyu–Long (`arXiv:2407.17069`, Commun. Theor. Phys. 76, 095301 (2024)) from NLO to NNLO and N$^3$LO across all six static two-pion-exchange (2PE) amplitudes ($V_C, W_C, V_S=-q^2 V_T, W_S=-q^2 W_T, V_T, W_T$), we derive the exact closed-form $q^4/\tilde\Lambda$ and $q^2/\tilde\Lambda$ residual coefficients at NNLO (verified to $<10^{-5}$):
     - $V_C$: $a_4^{\Delta\text{-full}} = +4493.65\text{ GeV}^{-5}$ vs. $a_4^{\Delta\text{-less}} = +2480.76\text{ GeV}^{-5}$ (**$1.811\times$ larger** in $\Delta$-full). Resonance saturation $c_3^{\rm dl} = c_3^\Delta - \frac{4h_A^2}{9\Delta}$ cancels the $1\Delta$ box identically against $c_3^{\rm dl}$, proving that the entire $+81.1\%$ excess comes from the NLO double-$\Delta$ box ($+\frac{h_A^4}{54\pi\Delta f_\pi^4} = +1069.19$) and the **$\Delta$-independent** NNLO $\Delta$-triangle ($-\frac{h_A^2 c_3^\Delta}{6\pi f_\pi^4} = +935.29$).
     - $W_T$: $a_2^{\Delta\text{-full}} = +359.99\text{ GeV}^{-3}$ vs. $a_2^{\Delta\text{-less}} = +279.46\text{ GeV}^{-3}$ (**$1.288\times$ larger**); $W_C$: $0 \to +502.63\text{ GeV}^{-5}$; $V_T$: $0 \to +376.98\text{ GeV}^{-3}$.
   - At realistic $\tilde\Lambda \in [0.6, 1.0]\text{ GeV}$ ($q=250\text{ MeV}$), unabsorbed $\mathcal{O}(Q^4+)$ SFR spreads are **$1.15\text{–}2.26\times$ larger** in $\Delta$-full at NNLO across all six amplitudes, crossing over to smaller in $V_C$ ($0.87\times$) and $W_T$ ($0.78\times$) **only at N$^3$LO** once $Q^4$ contacts absorb the $1/\tilde\Lambda$ polynomial tail.

3. **Consistent-Regulator LO–N$^3$LO NN Scattering Convergence & BUQEYE Bayesian Breakdown Scale $\Lambda_b$ (46 Audited Potentials)**:
   - Using an exact Lippmann–Schwinger / Blankenbecler–Sugar partial-wave solver validated against all four published potentials of Nosyk–Entem–Machleidt (`arXiv:2107.06452`) to $\le 3\text{ eV}$ on $B_d$ and $\le 0.005^\circ$ on all phase shifts, we fit 46 consistent-regulator ($f(p',p)=\exp[-(p'/\Lambda)^4-(p/\Lambda)^4]$) LO–N$^3$LO potentials across $\Lambda\in\{450,500,550\}\text{ MeV}$ and $\tilde\Lambda\in\{650,700,1000\}\text{ MeV}$, explicitly bracketing the unpublished finite-$\Delta$ two-loop $\bar d_i(\Delta)$ 2PE piece across $\eta_{\rm sat}\in[0.0, 1.3]$ (total sensitivity $<0.02^\circ$ in $S+P$ and $D$ waves, because the complete $c_i^2$ football $(c_i^\Delta + c_i(\Delta))^2$ is already present via $(c_i^\Delta)^2 + 2c_i^\Delta c_i(\Delta) + c_i(\Delta)^2$).
   - Nonperturbative NN scattering directly confirms the SFR theorem: on $D+F+G$ waves ($100\text{–}200\text{ MeV}$), the ratio $\Delta_{\tilde\Lambda}/\text{EKM}$ is $3.5\times$ worse in $\Delta$-full at NLO ($1.633$ vs. $0.465$) and $2.3\times$ worse at NNLO ($4.523$ vs. $1.975$), crossing over at N$^3$LO to $0.770$ ($\Delta$-full) vs. $0.843$ ($\Delta$-less). Nonlocal cutoff spreads $\Delta_\Lambda/\text{EKM}$ on all 18 waves drop identically to $0.173$ ($\Delta$-full) and $0.172$ ($\Delta$-less) at N$^3$LO.
   - BUQEYE Bayesian inference (`arXiv:1904.10581` Eq. (B15), $m_\pi^{\rm eff}=200\text{ MeV}$, $\Lambda=500\text{ MeV}$) reveals an **N$^3$LO reversal**:
     - Through NNLO ($n=2,3$), $\Delta$-full displays an apparent $+164\text{ MeV}$ ($+30\%$) higher breakdown scale across all 18 waves: $\Lambda_b^{\Delta\text{-full}} = 714\,[675, 755]\text{ MeV}$ ($\bar c = 2.30$) vs. $\Lambda_b^{\Delta\text{-less}} = 550\,[524, 577]\text{ MeV}$ ($\bar c = 3.64$), reproducing the anomalously small NLO$\to$NNLO shift diagnosed by Svensson–Ekström–Forssén (`arXiv:2304.02004`).
     - Including N$^3$LO ($n=2,3,4$), **87% of that apparent advantage collapses**: across all 18 waves, $\Lambda_b^{\Delta\text{-full}} = 521\,[504, 539]\text{ MeV}$ vs. $\Lambda_b^{\Delta\text{-less}} = 499\,[482, 517]\text{ MeV}$ ($+22\text{ MeV}$, stable across $\Lambda=450,500,550\text{ MeV}$: `506 vs 478`, `521 vs 499`, `544 vs 518 MeV`). In low-$J$ $S+P+D$ waves, both theories are statistically indistinguishable (`498 [478, 519]` vs. `500 [479, 522] MeV`, both driven by large $c_4 \approx 13.4\text{–}16.1$). Only the pure parameter-free peripheral $F+G$ waves retain a genuine $+82\text{ MeV}$ ($+16.5\%$) advantage: `579 [546, 615]` vs. `497 [471, 524] MeV`.

4. **Validated 5-Channel Faddeev $^3$H Benchmark and First-Ever Evaluation of N$^3$LO Multi-$\Delta$ Ring 3NFs in $^3$H**:
   - Using a momentum-space 5-channel Faddeev solver validated on the Malfliet–Tjon I–III benchmark ($B_d = 2.2307\text{ MeV}$, $B_t = 8.536\text{ MeV}$, variational $|\langle H\rangle + B_t| < 0.001\text{ MeV}$), we compute all 24 LO–N$^3$LO 2NF-only $^3$H binding energies ($\Lambda=450,500,550\text{ MeV}$, variational check $|\langle H\rangle + B_t| \le 1.6\text{ keV}$ on every model). In the 2NF-only sector, $\Delta$-full N$^3$LO exhibits markedly smaller cutoff spread ($\Delta_\Lambda B_t = 0.131\text{ MeV}$: `8.89, 8.87, 8.76 MeV`) than $\Delta$-less N$^3$LO ($\Delta_\Lambda B_t = 0.891\text{ MeV}$: `7.68, 7.83, 8.58 MeV`).
   - Evaluating exact 5-channel coordinate-space expectations $\langle \Psi_{^3\text{H}}^{\rm 5ch} | f_{\rm loc}(R_0) V_{\rm 3N} | \Psi_{^3\text{H}}^{\rm 5ch} \rangle$ across $R_0 \in \{0.9, 1.0, 1.1, 1.2\}\text{ fm}$ reveals a stark 3NF divergence:
     - **2PE 3NF converges smoothly**: $\Delta$-full NLO Fujita–Miyazawa supplies `-0.612 MeV` ($72\%$ of NNLO) at $R_0=1.0\text{ fm}$, and $\Delta$-full vs. $\Delta$-less N$^3$LO agree to $2.3\%$ (`-0.774` vs. `-0.791 MeV`).
     - **Ring 3NF breaks convergence at N$^3$LO**: $\Delta$-less N$^3$LO ($Q^4$) is tiny (`+0.036 MeV` at $R_0=1.0\text{ fm}$) and $\Delta$-less N$^4$LO ($Q^4+Q^5_{\rm RS}$) is strongly **repulsive** (`+1.016, +0.574, +0.352, +0.231 MeV`), whereas $\Delta$-full N$^3$LO is strongly **attractive** (`-0.917, -0.457, -0.246, -0.144 MeV` for $h_A=1.40$; `-0.649, -0.320, -0.170, -0.098 MeV` for $h_A=1.34$), driven by the $\pi$-enhanced double-$\Delta$ ring $\Delta\Delta N_{\rm even}$ (`-2.066, -1.067, -0.596, -0.362 MeV`) and triple-$\Delta$ ring (`-0.369, -0.185, -0.100, -0.059 MeV`) overcoming $1\Delta$ (`+1.109, +0.581, +0.331, +0.204 MeV`).
     - The net N$^3$LO $\Delta$-full minus N$^4$LO $\Delta$-less ring shift is **`-1.933, -1.031, -0.598, -0.375 MeV`** across $R_0=0.9\text{–}1.2\text{ fm}$ (robust to $3.5\%$ when evaluated on the $\Delta$-less N$^3$LO wave function: `-1.067 MeV` at $R_0=1.0\text{ fm}$) — **$6\text{–}15\times$ larger** than the expected N$^3$LO $^3$H truncation error ($\sim 0.06\text{–}0.15\text{ MeV}$). By the empirical Phillips-line slope $d({}^2a_{nd})/dB({}^3\text{H}) \approx -0.78\text{ fm/MeV}$, an uncompensated $\sim 1.03\text{ MeV}$ $^3$H shift corresponds to $\Delta({}^2a_{nd}) \approx -0.80\text{ fm}$ prior to $c_D/c_E$ refitting — while in pure neutron matter ($T=3/2$), where $c_E$ vanishes by Pauli exclusion and the $3n$ ring attraction is $2\text{–}3\times$ stronger, no leading 3N contact exists to absorb the multi-$\Delta$ ring enhancement.

## Claim

partial result

## Which open part

Physics Commons problem PC-5353 (posed by Machleidt & Sammarruca, `arXiv:2402.14032` Sec. 2.4; progress in Krebs–Gasparyan–Epelbaum, `arXiv:1803.09613` Sec. VII, and Chen–Peng–Lyu–Long, `arXiv:2407.17069`) asks whether $\Delta$-full $\chi$EFT converges better than $\Delta$-less $\chi$EFT when complete 2NFs and 3NFs through fourth order (N$^3$LO) are compared with consistent regulators and comparable fits on NN scattering and 3N benchmarks. Through December 2026, four major open bottlenecks blocked a quantitative answer:
1. **Missing intermediate-range N$^3$LO $\Delta$-full 3NFs**: Only the longest-range 2PE topology at $\mathcal{O}(\epsilon^4)$ had been derived (`arXiv:1803.09613`); all six ring topologies (1$\Delta$, 2$\Delta$, 3$\Delta$) and the $2\pi\text{-}1\pi$ topology were unpublished (`1803.09613` Sec. VII). **We completely resolve the ring 3NF sector** (exact derivation, UT-cancellation proof, coordinate-space evaluation, and first-ever expectation values in realistic $^3$H) and leave the $2\pi\text{-}1\pi$ N$^3$LO $\Delta$-full topology open.
2. **SFR cutoff-sensitivity mechanism beyond NLO**: `arXiv:2407.17069` analyzed only leading NLO $V_C$ in perturbative $D,F$ waves. **We completely resolve this through NNLO and N$^3$LO across all six 2PE amplitudes** both analytically ($1/\tilde\Lambda$ theorem) and nonperturbatively in full Lippmann–Schwinger NN scattering.
3. **Absence of a consistent-regulator LO–N$^3$LO NN & BUQEYE $\Lambda_b$ comparison**: Published $\Delta$-full fits stopped at NNLO (`arXiv:1707.09028`, `2006.16774`, `2107.06452`, `2304.02004`). **We perform the first consistent-regulator LO–N$^3$LO comparison and BUQEYE $\Lambda_b$ extraction** across 46 potentials, while transparently bracketing the unpublished finite-$\Delta$ 2-loop $\Delta$-2PE diagrams (and $1/M_N$ $\Delta$-2PE) to $<0.02^\circ$.
4. **3N binding and scattering at N$^3$LO with $\Delta$**: **We provide the first LO–N$^3$LO 5-channel Faddeev $^3$H 2NF convergence benchmark plus perturbative 5-channel expectations of both 2PE and all six N$^3$LO multi-$\Delta$ ring 3NFs** (and the Phillips-line $^2a_{nd}$ estimate), while explicitly leaving full 34-channel nonperturbative 3NF Faddeev + $nd$ breakup scattering with refitted $c_D, c_E$ and the missing $2\pi\text{-}1\pi$ 3NF as open future work.

*(Summary of remaining open parts for full closure of PC-5353: the unpublished N$^3$LO $\Delta$-full $2\pi\text{-}1\pi$ 3NF, exact finite-$\Delta$ 2-loop $\Delta$-2PE diagrams, and 34-channel nonperturbative 3NF Faddeev/$nd$ breakup calculations.)*

## Derivation

### 1. Exact Derivation of All Six N$^3$LO ($\epsilon^4$) $\Delta$-Full Ring 3NFs

#### 1.1 Heavy-Baryon Ring Representation and Benchmark Anchor
In heavy-baryon $\chi$EFT (dimensionless units $M_\pi = F_\pi = 1$, restored by multiplying coordinate-space matrices by $M_\pi^7/F_\pi^6$), a three-pion ring diagram connects three labeled nucleons $1, 2, 3$ via pions $l_1$ ($2\leftrightarrow 3$, displacement $\vec x_{23}$), $l_2$ ($3\leftrightarrow 1$, $\vec x_{31}$), and $l_3$ ($1\leftrightarrow 2$, $\vec x_{12}$), with Euclidean loop energy $l_0 = is$ and modified Yukawa mass $a(s) = \sqrt{1+s^2}$ on $U_1^s(x) = e^{-a(s)x}/x$. Every baryon insertion along nucleon $j$ reduces to a $3\times 3$ isospin $\times$ $4\times 4$ momentum-derivative $\times$ $16$-component spin-isospin blob tensor $B_j(s)$ built from five elementary constant templates:
- Weinberg–Tomozawa ($\nu=0$): $B_{\rm WT}(s) = \frac{i}{2}s\, \epsilon^{bac}\tau^c$;
- Subleading $\pi N$ contact ($\nu=2$): $B_{c_i}(s) = i[\delta^{ba}(-4c_1 - 2(c_2+c_3)s^2 - 2c_3 \vec k_{\rm out}\cdot\vec k_{\rm in}) + c_4 \epsilon^{bac}\tau^c (\vec k_{\rm in}\times\vec k_{\rm out})\cdot\vec\sigma]$;
- Heavy-baryon nucleon pole ($\nu=0$, odd and even parts):
  $$B_{N,{\rm odd}}(s) = \frac{i g_A^2}{2s}\Big[\delta^{ba}(\vec k_{\rm out}\times\vec k_{\rm in})\cdot\vec\sigma + \epsilon^{bac}\tau^c(\vec k_{\rm out}\cdot\vec k_{\rm in})\Big], \qquad B_{N,{\rm even}} = 2\pi\delta(l_0)\,\frac{g_A^2}{4}\Big[\delta^{ba}(\vec k_{\rm out}\cdot\vec k_{\rm in}) + \epsilon^{bac}\tau^c(\vec k_{\rm in}\times\vec k_{\rm out})\cdot\vec\sigma\Big];$$
- Exact finite-$\Delta$ heavy-baryon pole ($\nu=0$, summing direct $+i/(is-\Delta)$ and crossed $+i/(-is-\Delta)$):
  $$B_\Delta(s) = \frac{2i h_A^2 \Delta}{\Delta^2+s^2}\Big[\frac{4}{9}\delta^{ba}(\vec k_{\rm out}\cdot\vec k_{\rm in}) + \frac{1}{9}\epsilon^{bac}\tau^c(\vec k_{\rm in}\times\vec k_{\rm out})\cdot\vec\sigma\Big] - \frac{4i h_A^2 s}{9(\Delta^2+s^2)}\Big[\delta^{ba}(\vec k_{\rm out}\times\vec k_{\rm in})\cdot\vec\sigma + \epsilon^{bac}\tau^c(\vec k_{\rm out}\cdot\vec k_{\rm in})\Big].$$

In the $\Delta\to\infty$ static limit, $B_\Delta^{\rm odd}(s)\to 0$ and $B_\Delta^{\rm even}(s) \to i[\frac{8h_A^2}{9\Delta}\delta^{ba}(\vec k_{\rm out}\cdot\vec k_{\rm in}) + \frac{2h_A^2}{9\Delta}\epsilon^{bac}\tau^c(\vec k_{\rm in}\times\vec k_{\rm out})\cdot\vec\sigma]$, reproducing $B_{c_i}$ identically with the exact resonance-saturation LECs (`1803.09613` Eq. (4.13)) $c_1(\Delta)=0$, $c_2(\Delta)=-c_3(\Delta)=2c_4(\Delta)=\frac{4h_A^2}{9\Delta}$. Benchmarking $V_{\rm 3N} = \frac{-i}{128\pi^4}\int_{-\infty}^\infty ds\, \sum_{\rm assign} \mathcal{C}[B_1(s),B_2(s),B_3(s); G_1^s,G_2^s,G_3^s]$ directly against KGE13 (`1302.2872`) Eq. (4.8) ($c_i\text{-WT-WT}$) and Eq. (4.7) ($c_i\text{-}N\text{-WT}$) verifies the prefactor and all 64$\times$64 spin-isospin entries to $4.7\times 10^{-22}$ and $1.7\times 10^{-20}$, respectively.

#### 1.2 Irreducibility and Unitary-Unambiguity Theorem (Exact Cancellation of $A_{DC}$)
Five of the six N$^3$LO $\Delta$-full ring topologies — (i) $\Delta\text{-WT-WT}$, (ii) $\Delta\text{-}N\text{-WT}$, (iii) $\Delta\Delta\text{-WT}$, (iv) $\Delta\Delta N$, and (v) $\Delta\Delta\Delta$ — contain at most one nucleon propagator and cannot admit a zero-pion, zero-$\Delta$ three-nucleon intermediate cut in $\eta$-space. Consequently they are 100% irreducible and free of unitary-transformation ambiguity.

In the sixth topology, $\Delta NN$ (6 vertices, 720 time orderings), a single reducible $NNN$ cut separates the two-vertex OPEP block $\{v_{2a},v_{3a}\}$ from the four-vertex Fujita–Miyazawa block $\{v_{1a},v_{1b},v_{2b},v_{3b}\}$. Evaluating all 720 orderings with the exact minimal Okubo 6-vertex MUT weight ($-1/(E_1 E_2 E_3 E_4 E_5)$ for zero cuts; $+\frac{1}{2}\sum_{j=1}^4 e_j^{-1}/\prod_{j=1}^4 e_j$ for one cut) and decomposing into even ($D_1+C_1$) and odd ($D_1-C_1$) $\Delta$ combinations gives three exact pieces (verified numerically to $<1.9\times 10^{-18}$ across random $(w_1,w_2,w_3,\Delta)$):
1. **Even-$\Delta$ piece**: $\frac{1}{2}(T_{DDD}+T_{CDD}) = -\frac{1}{2}(T_{DDC}+T_{CDC}) = J_{\rm even}$, matching the 1D Hadamard-subtracted Euclidean integral $\int \frac{ds}{2\pi s^2}\big[\frac{\Delta/(\Delta^2+s^2)}{(s^2+w_1^2)(s^2+w_2^2)(s^2+w_3^2)} - \frac{1}{\Delta w_1^2 w_2^2 w_3^2}\big]$ to $10^{-13}$.
2. **Odd-$\Delta$ diagonal piece**: $A_{DD} = \frac{1}{2}(T_{DDD}-T_{CDD}) = +\frac{1}{2\Delta^2 w_1^2 w_2^2 w_3^2}$, matching the exact $\epsilon\to 0^+$ regulated Lorentzian limit $\int ds\, \frac{s}{\Delta^2+s^2}\frac{2\epsilon}{s^2+\epsilon^2}\frac{s}{s^2+\epsilon^2} = \frac{\pi}{\Delta^2}$ (giving coordinate-space prefactor $+\frac{1}{128\pi^3}$ at $s=0$).
3. **Odd-$\Delta$ off-diagonal non-1D-Wick piece**:
   $$A_{DC}(w_1,w_2,w_3,\Delta) \equiv \frac{1}{2}(T_{DDC} - T_{CDC}) = \frac{(w_3 - w_2)(\Delta + 2w_2 + 2w_3)}{8 w_1^2 w_2^2 w_3^2 (w_2+w_3)\Delta(\Delta+w_2)(\Delta+w_3)}.$$
   Now apply the $\eta$-space unitary transformation $U = \exp(\sum_{k=1}^{13}\alpha_k^\Delta S_k^\Delta)$ of Krebs–Gasparyan–Epelbaum (`1803.09613`, Appendix A, Eq. (A.1)), which generates $\delta V_{\Delta NN} = -[S_{\rm FM}^\Delta, V_{\rm OPE}(2,3)]$. Because Hermitian conjugation swaps direct and crossed $\Delta$ orderings ($D_1^\dagger = C_1$), each generator $S_k^\Delta = T_k - T_k^\dagger$ acts strictly on the odd combination $(O_{D_1}-O_{C_1})$ with antisymmetric energy coefficient $f_k(w_2,w_3,\Delta)-f_k(w_3,w_2,\Delta)$. Imposing the 23 renormalizability constraints of `1803.09613` Eq. (A.2) expresses all 13 coefficients $\alpha_1^\Delta\dots\alpha_{13}^\Delta$ in terms of just two unconstrained parameters $(\alpha_{29}^\Delta, \alpha_{11}^\Delta)$:
   $$\alpha_1^\Delta=\alpha_2^\Delta=-2\alpha_{29}^\Delta-\tfrac{1}{4},\quad \alpha_3^\Delta=\alpha_4^\Delta=2\alpha_{29}^\Delta-\tfrac{1}{4},\quad \alpha_5^\Delta=\alpha_{11}^\Delta,\quad \alpha_6^\Delta=\alpha_{11}^\Delta+2\alpha_{29}^\Delta+\tfrac{1}{4},$$
   $$\alpha_7^\Delta=\alpha_{10}^\Delta=\alpha_{13}^\Delta=\tfrac{1}{4}-2\alpha_{29}^\Delta,\quad \alpha_8^\Delta=\alpha_{13}^\Delta-\tfrac{1}{2},\quad \alpha_9^\Delta=0,\quad \alpha_{12}^\Delta=-4\alpha_{29}^\Delta.$$
   Evaluating $\sum_{k=1}^{13}\alpha_k^\Delta[T_k(w_2,w_3,\Delta)-T_k(w_3,w_2,\Delta)] / (4 w_1^2 w_2 w_3)$ proves that both free parameters $\alpha_{29}^\Delta$ and $\alpha_{11}^\Delta$ cancel identically and the sum equals **$-A_{DC}(w_1,w_2,w_3,\Delta)$ to 15 digits** (`ratio = -1.000000000000`). Thus $A_{DC}$ is removed identically by renormalizability, leaving all six N$^3$LO $\Delta$-full ring 3NFs completely unambiguous.

#### 1.3 $\pi$-Enhancement and Exact Closed-Form Scalar Component of $\Delta\Delta N_{\rm even}$
In the double-$\Delta$ ring $\Delta\Delta N$, taking the $\epsilon\to 0^+$ limit of $B_N^{\rm reg}(s,\epsilon)$ separates the odd-$N$ 1D Wick integral from the even-$N$ pinch $\int ds\,\frac{2i\epsilon}{s^2+\epsilon^2} = 2\pi i$, yielding prefactor $\frac{-i}{128\pi^4}(2\pi i) = +\frac{1}{64\pi^3}$ at $s=0$ — enhanced by a factor of $2\pi$ relative to the $1/(128\pi^4)$ non-pinched rings. Summing the three nucleon placements of $N$ on the identity spin-isospin channel ($\delta^{bc}\delta^{ca}\delta^{ab}=3$, $(2i h_A^2/\Delta)^2(4/9)^2(g_A^2/4)\cdot 3 = -\frac{16}{27}g_A^2 h_A^4/\Delta^2$, momentum factor $(-i)^6=-1$) gives the exact closed-form pure-scalar potential:
$$V_{\Delta\Delta N}^{\rm scalar} = +\frac{g_A^2 h_A^4 M_\pi^7}{36\pi^3 \Delta^2 F_\pi^6}(\vec\nabla_{12}\cdot\vec\nabla_{23})(\vec\nabla_{23}\cdot\vec\nabla_{31})(\vec\nabla_{31}\cdot\vec\nabla_{12})\, U_1(x_{12})U_1(x_{23})U_1(x_{31}),$$
which matches $\frac{1}{64}\text{Tr}(M_{\Delta\Delta N_{\rm even}})$ to `0.00e+00 MeV` (`-0.155785 MeV` at $r=2.0\text{ fm}$, $h_A=1.34, F_\pi=92.4\text{ MeV}$). Because every $1\Delta$ ring term contains an odd number of $\Delta$ insertions ($B_\Delta^{\rm even}$ paired with $B_N^{\rm odd}\times B_N^{\rm odd}$ or $B_{\rm WT}$, or $B_\Delta^{\rm odd}$ paired with $B_N^{\rm even} B_N^{\rm odd}$), $\Delta\Delta N_{\rm even}$ has strictly orthogonal spin-isospin tensor structure to the entire $1\Delta$ sector ($|\cos(\Delta\Delta N_{\rm even}, 1\Delta)| = 3.5\times 10^{-17}$).

#### 1.4 Erratum in KGE13 (`arXiv:1302.2872`) Coordinate-Space Eq. (4.6)
When integrating the $Q^5$ $\Delta$-less $c_i+N+N$ ring by parts over $s$ using $\frac{1}{s}\frac{d}{ds}U_1^s(x) = -U_2^s(x)$ where $U_2^s(x) = e^{-a(s)x}/a(s)$, replacing $\vec l_{31}^2 = -\nabla_{31}^2$ acting on $U_2^s(x_{31})$ satisfies the exact differential identity
$$\nabla^2 U_2^s(x) = (1+s^2)\,U_2^s(x) - 2\,U_1^s(x) \qquad (x > 0),$$
verified numerically to $2.7\times 10^{-20}$. While KGE13 Appendix A in momentum space is exact (matching our Hadamard Wick calculation to $4.8\times 10^{-18}$), KGE13 coordinate-space Eq. (4.6) replaces $\nabla_{31}^2 U_2^s(x_{31}) \to (1+s^2)U_2^s(x_{31})$ as if $U_2^s$ obeyed the Helmholtz equation of $U_1^s$, omitting $-2 U_1^s(x_{31})$. Since $U_1^s(x)/U_2^s(x) = a(s)/x$, this produces a $13.3\%$ ($c_1$), $18.0\%$ ($c_3$), and $45.4\%$ ($c_4$) discrepancy at $r\sim 1.5\text{ fm}$ that decays strictly as $\mathcal{O}(1/\lambda)$ under $\vec x \to \lambda\vec x$. Our $\Delta$-less N$^4$LO ring evaluations use the exact Hadamard-Wick formula agreeing with KGE13 Appendix A.

---

### 2. Exact All-Six-Amplitude NNLO SFR $1/\tilde\Lambda$ Cutoff-Sensitivity Theorem

From the exact SFR loop functions (`2107.06452` Eqs. (A.8)–(A.15); `nucl-th/0703087` Eqs. (2.4)–(2.12)), applying $-\tilde\Lambda^2 \frac{\partial}{\partial\tilde\Lambda}$ in the $\tilde\Lambda\to\infty$ limit gives
$$\lim_{\tilde\Lambda\to\infty}\left(-\tilde\Lambda^2\frac{\partial}{\partial\tilde\Lambda}\right)\big[L(q;\tilde\Lambda),\, A(q;\tilde\Lambda),\, D(q;\tilde\Lambda),\, H(q;\tilde\Lambda)\big] = \left[0,\; -\frac{1}{2},\; -\frac{\pi}{2\Delta},\; 0\right].$$
Substituting these exact limits into the NLO + NNLO $\Delta$-less and $\Delta$-full 2PE potentials yields the leading unabsorbed $\mathcal{O}(Q^4)$ $1/\tilde\Lambda$ cutoff-sensitivity coefficients ($a_4 q^4/\tilde\Lambda$ for $V_C, W_C$; $a_2 q^2/\tilde\Lambda$ for $V_T, W_T$; with $V_S = -q^2 V_T, W_S = -q^2 W_T$):

| Amplitude | $\Delta$-less NNLO Exact Formula | Value | $\Delta$-full NNLO Exact Formula | Value | Ratio $\Delta$-full/$\Delta$-less |
|---|---|---:|---|---:|---:|
| $V_C$ ($q^4/\tilde\Lambda$, GeV$^{-5}$) | $-\dfrac{3 g_A^2 c_3^{\rm dl}}{32\pi f_\pi^4}$ | $+2480.76$ | $-\dfrac{3 g_A^2 c_3^\Delta}{32\pi f_\pi^4} + \dfrac{g_A^2 h_A^2}{24\pi\Delta f_\pi^4} + \dfrac{h_A^4}{54\pi\Delta f_\pi^4} - \dfrac{h_A^2 c_3^\Delta}{6\pi f_\pi^4}$ | $+4493.65$ | **$1.811\times$** |
| $W_C$ ($q^4/\tilde\Lambda$, GeV$^{-5}$) | $0$ | $0.00$ | $\dfrac{g_A^2 h_A^2}{72\pi\Delta f_\pi^4} - \dfrac{h_A^4}{324\pi\Delta f_\pi^4}$ | $+502.63$ | $\infty$ |
| $V_T$ ($q^2/\tilde\Lambda$, GeV$^{-3}$) | $0$ | $0.00$ | $\dfrac{g_A^2 h_A^2}{96\pi\Delta f_\pi^4} - \dfrac{h_A^4}{432\pi\Delta f_\pi^4}$ | $+376.98$ | $\infty$ |
| $W_T$ ($q^2/\tilde\Lambda$, GeV$^{-3}$) | $+\dfrac{g_A^2 c_4^{\rm dl}}{64\pi f_\pi^4}$ | $+279.46$ | $+\dfrac{g_A^2 c_4^\Delta}{64\pi f_\pi^4} + \dfrac{g_A^2 h_A^2}{288\pi\Delta f_\pi^4} + \dfrac{h_A^4}{2592\pi\Delta f_\pi^4} + \dfrac{c_4^\Delta h_A^2}{144\pi f_\pi^4}$ | $+359.99$ | **$1.288\times$** |

Notice the crucial structural mechanism: under exact resonance saturation $c_3^{\rm dl} = c_3^\Delta - \frac{4h_A^2}{9\Delta}$ and $c_4^{\rm dl} = c_4^\Delta + \frac{2h_A^2}{9\Delta}$, the first two terms of $a_4^{\Delta\text{-full}}[V_C]$ (`+446.67 + 2042.50 = +2489.17`) reproduce $a_4^{\Delta\text{-less}}[V_C]$ (`+2480.76`) to $0.3\%$, and similarly for $W_T$ (`+109.95 + 170.21 = +280.16` vs. `+279.46`). Thus the entire $+81.1\%$ ($V_C$) and $+28.8\%$ ($W_T$) excess cutoff sensitivity at NNLO comes from two genuinely new $\Delta$-full pieces: the NLO double-$\Delta$ box (`+1069.19` in $V_C$, `+22.27` in $W_T$) and the **$\Delta$-independent** NNLO $\Delta$-triangle (`+935.29` in $V_C$, `+57.56` in $W_T$, where $\Delta$ in the prefactor cancels $1/\Delta$ in $D(q;\tilde\Lambda)$). Because all four coefficients are polynomial of order $\mathcal{O}(Q^4)$, they cannot be absorbed by NLO/NNLO contact terms, explaining why unabsorbed SFR spreads at $q=250\text{ MeV}$ ($\tilde\Lambda\in[0.6,1.0]\text{ GeV}$) are $1.53\times$ ($V_C$), $2.26\times$ ($W_C$), $1.76\times$ ($V_T$), and $1.15\times$ ($W_T$) larger in $\Delta$-full at NNLO, and drop below $\Delta$-less in $V_C$ ($0.87\times$) and $W_T$ ($0.78\times$) **only at N$^3$LO** once $Q^4$ contacts absorb the $q^4/\tilde\Lambda$ and $q^2/\tilde\Lambda$ tails.

---

### 3. Consistent-Regulator LO–N$^3$LO NN Potentials and BUQEYE Bayesian Analysis

To eliminate regulator and fitting-protocol mismatches, both $\Delta$-less and $\Delta$-full NN potentials use identical physical constants (`2402.14032` Table 1), identical HBChPT Roy–Steiner $\pi N$ LECs (`2402.14032` Table 2), identical nonlocal regulators $f(p',p) = \exp[-(p'/\Lambda)^4 - (p/\Lambda)^4]$ ($\Lambda\in\{450,500,550\}\text{ MeV}$, $\tilde\Lambda\in\{650,700,1000\}\text{ MeV}$), and identical channel-by-channel fitting windows to empirical $np$ phase shifts (`1711.08821` Tables 13–17 & `1703.05454` Table 6): LO ($1\text{–}25\text{ MeV}$, 2 contacts), NLO ($1\text{–}100\text{ MeV}$, 9 contacts), NNLO ($1\text{–}150\text{ MeV}$, 9 contacts), N$^3$LO ($1\text{–}200\text{ MeV}$, 24 contacts), with exact $B_d = 2.224575\text{ MeV}$ and $1\text{ MeV}$ $^1S_0$ $\cot\delta$ constrained at all orders. All $F$ and $G$ waves ($^1F_3, ^3F_2, ^3F_3, ^3F_4, ^3G_3, \epsilon_3$) and $T_{\rm lab} = 250\text{ MeV}$ are 100% out-of-sample predictions.

For N$^3$LO 2PE, the $c_i^2$ football diagram (`1411.5335` Eqs. (D.1)–(D.2)) is evaluated via its exact subtracted dispersion relation (`1411.5335` Eq. (2.2), removing only redundant $Q^0,Q^2,Q^4$ polynomials absorbed by contacts) together with the exact 2-loop 2PE spectral integrals (`1411.5335` Eqs. (D.3)–(D.6)) and $1/M_N$ relativistic + spin-orbit corrections (`1411.5335` Eqs. (D.13)–(D.18)). Crucially, in $\Delta$-full N$^3$LO 2PE, the entire quadratic $c_i^2$ structure $(c_i^\Delta + c_i(\Delta))^2$ is **already exact and complete** via the N$^3$LO nucleonic football $(c_i^\Delta)^2$, the NNLO $\Delta$-triangle $2 c_i^\Delta c_i(\Delta)$, and the NLO $2\Delta$-box $c_i(\Delta)^2$. Only the finite-$\Delta$ two-loop $\bar d_i(\Delta)$ diagrams (and $1/M_N$ $\Delta$ corrections) remain unpublished in the literature; we bracket them via $V_{\rm 2L}^{\Delta\text{-full}} = V_{\rm 2L}(d_i^\Delta) + \eta_{\rm sat}[V_{\rm 2L}(d_i^{\rm dl}) - V_{\rm 2L}(d_i^\Delta)]$ across $\eta_{\rm sat} \in \{0.0, 0.7, 1.0, 1.3\}$ and verify that the entire bracket shifts N$^3$LO phase shifts by less than $0.02^\circ$.

Order-by-order expansion coefficients $c_n(p) = [y_n(p) - y_{n-1}(p)] / [y_{\rm ref}(p) Q(p)^n]$ with $Q(p) = \max(p, m_\pi^{\rm eff})/\Lambda_b$ ($m_\pi^{\rm eff} = 200\text{ MeV}$) are analyzed with the exact BUQEYE conjugate inverse-$\chi^2$ marginal likelihood (`1904.10581` Eq. (B15), $\nu_0 = 1, \tau_0 = 1$) to obtain exact posteriors $p(\Lambda_b \mid \{y_n\})$ both through NNLO ($n=2,3$) and through N$^3$LO ($n=2,3,4$).

---

### 4. Validated 5-Channel Momentum-Space Faddeev $^3$H Solver and Coordinate-Space 3NF Evaluation

We solve the coupled 5-channel ($^1S_0\text{-}S$, $^3S_1\text{-}S$, $^3D_1\text{-}S$, $^3S_1\text{-}D$, $^3D_1\text{-}D$; $J^\pi=\frac{1}{2}^+, T=\frac{1}{2}$) momentum-space Faddeev bound-state equation $\psi = G_0(E)\,t(E)\,P\,\psi$ with exact spin-isospin-orbital recoupling kernel $G_{\alpha\alpha'}(q,q',x)$ constructed directly in 64-dimensional spin-isospin space $\times$ spherical harmonics (zero hardcoded 6j/9j signs), using uniform mapped cubic splines in $u = \arctan(p/p_s)$ to eliminate Runge oscillation and exact Glöckle normalization $3\langle\psi|\Psi\rangle = 1$ ($\Psi = (1+P)\psi$). Every chiral 2NF solution is checked independently via the exact variational identity $3\langle\psi|H_0|\Psi\rangle + 3\langle\Psi|V_{23}|\Psi\rangle = -B_t$ (verified to $\le 1.6\text{ keV}$ across all 24 models).

Transforming $\Psi_\alpha(p,q)$ via 2D spherical Bessel transforms $j_0, j_2$ to reduced coordinate-space radial functions $u_\alpha(r,\rho)$ constructs the full 64-component spin-isospin wave function $\tilde\Phi(r,\rho,\cos\theta)$ at every triangle $(\vec r_{12}, \vec r_{23}, \vec r_{31})$, allowing direct exact evaluation of local 3NF expectations
$$\langle V_{\rm 3N} \rangle_{R_0} = \frac{16\pi^2}{\mathcal{N}_r}\int dr\,d\rho\int_0^1 d(\cos\theta)\, \prod_{i<j}\Big[1 - e^{-(r_{ij}/R_0)^4}\Big]\, \tilde\Phi^\dagger(r,\rho,\cos\theta)\, V_{\rm 3N}(\vec r_{12},\vec r_{23},\vec r_{31})\, \tilde\Phi(r,\rho,\cos\theta)$$
across $R_0 \in \{0.9, 1.0, 1.1, 1.2\}\text{ fm}$ for both the 2PE 3NF (NLO FM, NNLO, N$^3$LO with consistent effective Roy–Steiner LECs) and the complete ring 3NF ($\Delta$-less N$^3$LO $Q^4$, $\Delta$-less N$^4$LO $Q^4+Q^5_{\rm RS}$, and all six newly derived N$^3$LO $\Delta$-full ring 3NFs $Q^4 + 1\Delta + 2\Delta + 3\Delta$).

## Verification

All analytical identities, validation benchmarks, and numerical tables are reproduced and programmatically asserted in the self-contained script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls; verified with `python3 -W error verify.py`, exit code `0`, zero warnings, ~176–224 s depending on load).

### Table 1: Suite 1 & 2 Benchmarks and Equilateral N$^3$LO $\Delta$-Full Ring 3NFs (`hA = 1.40, Fpi = 92.2 MeV`, N$^4$LO RS LECs)

- **Suite 1 exact checks**: 6-vertex Okubo TOPT vs. closed-form $A_{DC}$, $A_{DD}$, and Hadamard $J_{\rm even}$ (`max err < 2e-18`, `< 1e-12`); KGE18 UT cancellation ratio = `-1.000000000000` independent of $(\alpha_{29}^\Delta, \alpha_{11}^\Delta)$; KGE13 Eq. (4.6) identity $|\nabla^2 U_2^s - [(1+s^2)U_2^s - 2U_1^s]| < 10^{-14}$.
- **Suite 2 exact checks**: Static $\Delta\to\infty$ decoupling `max |1Delta(static) - Q5(c_sat)| = 5.05e-14 MeV`; max Hermiticity error `0.00e+00`; analytic $V_{\Delta\Delta N}^{\rm scalar}$ vs. $\frac{1}{64}\text{Tr}(M_{\Delta\Delta N_{\rm even}})$ (`-0.155785 MeV`, `diff = 0.00e+00`); orthogonality $|\cos(\Delta\Delta N_{\rm even}, 1\Delta)| = 3.47\times 10^{-17}$; KGE13 basis rank `20/22` (equilateral), `22/22` (scalene), projection relative residual `1.01e-13`.

| $r$ (fm) | $\|2\Delta\|/\|1\Delta\|$ | $\|3\Delta\|/\|1\Delta\|$ | $1\Delta / 1\Delta_{\rm stat}$ | $3\Delta / 3\Delta_{\rm stat}$ | $^3$H ($\Delta$-less N$^4$LO) | $^3$H ($\Delta$-full N$^3$LO) | $3n_{1/2}$ ($\Delta$-less N$^4$LO) | $3n_{1/2}$ ($\Delta$-full N$^3$LO) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1.0$ | $1.217$ | $0.235$ | $2.126$ | $0.492$ | $+109.125$ | $-115.081$ | $-143.392$ | $-471.899$ |
| $1.5$ | $1.068$ | $0.183$ | $1.710$ | $0.629$ | $+3.490$ | $-1.966$ | $-4.768$ | $-10.085$ |
| $2.0$ | $0.948$ | $0.144$ | $1.515$ | $0.719$ | $+0.261$ | $-0.078$ | $-0.369$ | $-0.582$ |
| $3.0$ | $0.766$ | $0.094$ | $1.332$ | $0.822$ | $+0.005$ | $-0.000$ | $-0.007$ | $-0.007$ |

*(Values in MeV. For large-$N_c$ parameters $h_A=1.34, F_\pi=92.4\text{ MeV}$ of `1803.09613`, the same qualitative sign flip and enhancement persist: at $r=1.5\text{ fm}$, $\|2\Delta\|/\|1\Delta\| = 0.978$, $^3\text{H}$ flips from `+3.445` to `-1.343 MeV`, and $3n_{1/2}$ strengthens from `-4.706` to `-8.676 MeV`.)*

### Table 2: Consistent-Regulator LO–N$^3$LO NN Scattering & Deuteron Benchmarks ($\Lambda=500\text{ MeV}, \tilde\Lambda=700\text{ MeV}$)

- **Solver validation (`2107.06452`, all 4 published potentials)**: $\max|\Delta B_d| = 3\text{ eV}$, $\max|\Delta\delta| = 0.005^\circ$, exact match on $r_{\rm str}, Q, P_D$ to $0.001\text{ fm}, 0.000\text{ fm}^2, 0.00\%$.
- **Unpublished finite-$\Delta$ 2-loop bracket ($\eta_{\rm sat}\in\{0.0, 0.7, 1.0, 1.3\}$)**: $S+P$ RMS varies across `0.374–0.390°` (`0.016°`), $D$ across `0.410–0.436°` (`0.026°`), $F+G$ across `0.707–0.718°` (`0.011°`).

| Model | $S+P$ ($\le 200$) | $D$ ($\le 200$) | $F+G$ ($\le 250$) | All ($250$, OOS) | $A_S$ (fm$^{-1/2}$) | $\eta$ | $r_{\rm str}$ (fm) | $Q$ (fm$^2$) | $P_D$ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $\Delta$-less LO | $12.129^\circ$ | $2.223^\circ$ | $0.529^\circ$ | $13.973^\circ$ | $0.8531$ | $0.0303$ | $1.913$ | $0.311$ | $7.33$ |
| $\Delta$-less NLO | $3.091^\circ$ | $2.471^\circ$ | $0.496^\circ$ | $7.447^\circ$ | $0.8741$ | $0.0268$ | $1.953$ | $0.276$ | $3.69$ |
| $\Delta$-less NNLO | $1.266^\circ$ | $1.277^\circ$ | $0.527^\circ$ | $4.084^\circ$ | $0.8794$ | $0.0265$ | $1.960$ | $0.277$ | $3.85$ |
| $\Delta$-less N$^3$LO | $0.392^\circ$ | $0.460^\circ$ | $0.732^\circ$ | $3.345^\circ$ | $0.8855$ | $0.0257$ | $1.968$ | $0.276$ | $5.09$ |
| $\Delta$-full LO | $12.129^\circ$ | $2.223^\circ$ | $0.529^\circ$ | $13.973^\circ$ | $0.8531$ | $0.0303$ | $1.913$ | $0.311$ | $7.33$ |
| $\Delta$-full NLO | $1.888^\circ$ | $1.537^\circ$ | $0.510^\circ$ | $5.266^\circ$ | $0.8784$ | $0.0266$ | $1.959$ | $0.276$ | $3.70$ |
| $\Delta$-full NNLO | $2.112^\circ$ | $1.153^\circ$ | $0.570^\circ$ | $6.370^\circ$ | $0.8807$ | $0.0266$ | $1.962$ | $0.278$ | $3.86$ |
| $\Delta$-full N$^3$LO | $0.386^\circ$ | $0.415^\circ$ | $0.709^\circ$ | $3.219^\circ$ | $0.8848$ | $0.0258$ | $1.971$ | $0.263$ | $2.75$ |
| Empirical | — | — | — | — | $0.8846$ | $0.0256$ | $1.975$ | $0.286$ | — |

### Table 3: Cutoff ($\Lambda\in[450,550]$) & SFR ($\tilde\Lambda\in[650,1000]$) Spreads vs. EKM Errors, and BUQEYE $\Lambda_b$

| Wave Set & Order | $\Delta$-less $\Delta_\Lambda/\text{EKM}$ | $\Delta$-full $\Delta_\Lambda/\text{EKM}$ | $\Delta$-less $\Delta_{\tilde\Lambda}/\text{EKM}$ | $\Delta$-full $\Delta_{\tilde\Lambda}/\text{EKM}$ |
|---|---:|---:|---:|---:|
| All 18 waves ($100\text{–}200$), NLO | $0.207$ | $0.220$ | $0.077$ | $0.406$ |
| All 18 waves ($100\text{–}200$), NNLO | $0.411$ | $0.491$ | $1.013$ | $1.060$ |
| All 18 waves ($100\text{–}200$), N$^3$LO | $0.172$ | $0.173$ | $0.376$ | $0.305$ |
| $D+F+G$ ($100\text{–}200$), NLO | $1.967$ | $1.773$ | $0.465$ | **$1.633$ ($3.5\times$)** |
| $D+F+G$ ($100\text{–}200$), NNLO | $2.372$ | $3.706$ | $1.975$ | **$4.523$ ($2.3\times$)** |
| $D+F+G$ ($100\text{–}200$), N$^3$LO | $0.547$ | $0.612$ | $0.843$ | **$0.770$ (crossover)** |

| BUQEYE Posterior (`1904.10581` Eq. B15, $\Lambda=500\text{ MeV}$) | $\Delta$-less $\Lambda_b$ (MeV) | $\Delta$-less $\bar c(600)$ | $\Delta$-full $\Lambda_b$ (MeV) | $\Delta$-full $\bar c(600)$ | Shift $\Delta\Lambda_b$ |
|---|---:|---:|---:|---:|---:|
| All 18 waves ($50\text{–}200$), through NNLO ($n=2,3$) | $550\,[524, 577]$ | $3.64$ | $714\,[675, 755]$ | $2.30$ | $+164\text{ MeV}$ ($+30\%$) |
| All 18 waves ($50\text{–}200$), through N$^3$LO ($n=2,3,4$) | $499\,[482, 517]$ | $8.42$ | $521\,[504, 539]$ | $6.77$ | **$+22\text{ MeV}$ ($+4.4\%$)** |
| Low-$J$ $S+P+D$ ($50\text{–}200$), through N$^3$LO ($n=2,3,4$) | $500\,[479, 522]$ | $9.95$ | $498\,[478, 519]$ | $8.07$ | **$-2\text{ MeV}$ (identical)** |
| Peripheral $F+G$ ($100\text{–}250$), through NNLO ($n=2,3$) | $633\,[589, 680]$ | $1.34$ | $871\,[807, 940]$ | $0.82$ | $+238\text{ MeV}$ ($+38\%$) |
| Peripheral $F+G$ ($100\text{–}250$), through N$^3$LO ($n=2,3,4$) | $497\,[471, 524]$ | $3.85$ | $579\,[546, 615]$ | $2.65$ | **$+82\text{ MeV}$ ($+16.5\%$)** |

### Table 4: Validated 5-Channel Faddeev $^3$H 2NF Binding Energies and Exact 3NF Expectations (MeV)

- **Faddeev benchmark**: Malfliet–Tjon I–III $B_d = 2.2299\text{ MeV}$ (published `2.2307 MeV`), $B_t = 8.5337\text{ MeV}$ (published `8.536 MeV`, converging to `8.5355 MeV` on a finer grid; $|\langle H\rangle + B_t| = 0.0005\text{ MeV}$). Variational check $|\langle H\rangle + B_t| \le 1.6\text{ keV}$ across all 24 chiral 2NF models.

| 2NF-Only Model | $\Lambda=450$ | $\Lambda=500$ | $\Lambda=550$ | Spread $\Delta_\Lambda B_t$ | Variational $\langle H\rangle + B_t$ (500) |
|---|---:|---:|---:|---:|---:|
| $\Delta$-less LO | $10.2258$ | $9.2381$ | $8.1478$ | $2.0780$ | $+0.00160$ |
| $\Delta$-less NLO | $8.8134$ | $8.6312$ | $8.3649$ | $0.4484$ | $+0.00035$ |
| $\Delta$-less NNLO | $8.7051$ | $8.5602$ | $8.4350$ | $0.2701$ | $+0.00102$ |
| $\Delta$-less N$^3$LO | $7.6844$ | $7.8342$ | $8.5757$ | $0.8913$ | $+0.00152$ |
| $\Delta$-full LO | $10.2258$ | $9.2381$ | $8.1478$ | $2.0780$ | $+0.00160$ |
| $\Delta$-full NLO | $8.7577$ | $8.6235$ | $8.5030$ | $0.2547$ | $+0.00096$ |
| $\Delta$-full NNLO | $8.5685$ | $8.4044$ | $8.2587$ | $0.3098$ | $+0.00119$ |
| $\Delta$-full N$^3$LO | $8.8872$ | $8.8717$ | $8.7563$ | **$0.1309$** | $+0.00080$ |

| Exact 5-Channel $\langle \Psi_{^3\text{H}} | f_{\rm loc}(R_0) V_{\rm 3N} | \Psi_{^3\text{H}} \rangle$ (`dfull_N3LO(500)`) | $R_0=0.9\text{ fm}$ | $R_0=1.0\text{ fm}$ | $R_0=1.1\text{ fm}$ | $R_0=1.2\text{ fm}$ | $R_0$ Spread |
|---|---:|---:|---:|---:|---:|
| 2PE 3NF: $\Delta$-full NLO (FM) | $-0.7684$ | $-0.6115$ | $-0.4999$ | $-0.4030$ | $0.3655$ |
| 2PE 3NF: $\Delta$-less NNLO (RS) | $-1.0670$ | $-0.8518$ | $-0.6968$ | $-0.5617$ | $0.5054$ |
| 2PE 3NF: $\Delta$-full NNLO (RS) | $-1.0701$ | $-0.8543$ | $-0.6988$ | $-0.5633$ | $0.5068$ |
| 2PE 3NF: $\Delta$-less N$^3$LO (RS) | $-0.9915$ | $-0.7914$ | $-0.6473$ | $-0.5217$ | $0.4699$ |
| 2PE 3NF: $\Delta$-full N$^3$LO (RS) | $-0.9691$ | $-0.7735$ | $-0.6327$ | $-0.5099$ | $0.4592$ |
| Ring 3NF: $\Delta$-less N$^3$LO ($Q^4$) | $+0.0542$ | $+0.0363$ | $+0.0250$ | $+0.0174$ | $0.0368$ |
| Ring 3NF: $\Delta$-less N$^4$LO ($Q^4+Q^5_{\rm RS}$) | $+1.0162$ | $+0.5739$ | $+0.3522$ | $+0.2311$ | $0.7851$ |
| Ring 3NF: $\Delta$-full $1\Delta$ (exact) | $+1.1094$ | $+0.5812$ | $+0.3306$ | $+0.2038$ | $0.9056$ |
| Ring 3NF: $\Delta$-full $2\Delta$ (exact) | $-1.7109$ | $-0.8892$ | $-0.5010$ | $-0.3059$ | $1.4050$ |
| $\quad\hookrightarrow \Delta\Delta N_{\rm even}$ ($\pi$-enhanced) | $-2.0664$ | $-1.0666$ | $-0.5964$ | $-0.3618$ | $1.7046$ |
| Ring 3NF: $\Delta$-full $3\Delta$ (exact) | $-0.3693$ | $-0.1852$ | $-0.1002$ | $-0.0590$ | $0.3103$ |
| Ring 3NF: **TOTAL $\Delta$-full N$^3$LO** ($h_A=1.40$) | **$-0.9166$** | **$-0.4569$** | **$-0.2456$** | **$-0.1438$** | $0.7728$ |
| Ring 3NF: **NET SHIFT** $\Delta$-full(N$^3$LO) $-$ $\Delta$-less(N$^4$LO) | **$-1.9328$** | **$-1.0308$** | **$-0.5977$** | **$-0.3748$** | $1.5579$ |
| Ring 3NF: TOTAL $\Delta$-full N$^3$LO ($h_A=1.34$) | $-0.6493$ | $-0.3199$ | $-0.1696$ | $-0.0980$ | $0.5513$ |

*(Wave-function sensitivity check on `dless_N3LO(500)` at $R_0=1.0\text{ fm}$: Ring $\Delta$-less N$^4$LO = `+0.5117 MeV`, Ring $\Delta$-full N$^3$LO = `-0.5550 MeV`, net shift = `-1.0667 MeV` vs. `-1.0308 MeV` — consistent to $3.5\%$.)*

## Sources

All parameters, analytic potentials, benchmarks, and statistical formulas are taken strictly from the following opened primary sources:

1. **R. Machleidt & F. Sammarruca**, *Recent advances in chiral EFT based nuclear forces and their applications*, Prog. Part. Nucl. Phys. **137**, 104117 (2024), [`arXiv:2402.14032`](https://arxiv.org/abs/2402.14032) — Sec. 2.4, Table 1 (physical constants), Table 2 (HBChPT Roy–Steiner $\pi N$ LECs).
2. **H. Krebs, A. M. Gasparyan, & E. Epelbaum**, *Three-nucleon force in chiral EFT with explicit $\Delta(1232)$ degrees of freedom: Longest-range contributions at fourth order*, Phys. Rev. C **98**, 014003 (2018), [`arXiv:1803.09613`](https://arxiv.org/abs/1803.09613) — Eqs. (4.13)–(4.15) (resonance saturation), Eqs. (5.2)–(5.5) ($\mathcal{A}_\Delta^{(4)}, \mathcal{B}_\Delta^{(4)}$), Appendix A Eqs. (A.1)–(A.2) ($\eta$-space UT generators & 23 renormalizability constraints), Sec. VII.
3. **H. Chen, R. Peng, S. Lyu, & B. Long**, *Enhancement of deltaful two-pion exchange nuclear forces*, Commun. Theor. Phys. **76**, 095301 (2024), DOI: [`10.1088/1572-9494/ad5716`](https://doi.org/10.1088/1572-9494/ad5716), [`arXiv:2407.17069`](https://arxiv.org/abs/2407.17069) — Eq. (17) (NLO $q^4/\tilde\Lambda$ SFR scaling of $V_C$).
4. **H. Krebs, E. Epelbaum, & U.-G. Meißner**, *Nuclear forces with $\Delta$-excitations up to next-to-next-to-leading order I: peripheral nucleon-nucleon waves*, Eur. Phys. J. A **32**, 127 (2007), [`arXiv:nucl-th/0703087`](https://arxiv.org/abs/nucl-th/0703087) — Eqs. (2.4)–(2.13) (SFR NLO & NNLO $\Delta$-full 2PE 2NF).
5. **E. Epelbaum, H. Krebs, & U.-G. Meißner**, *$\Delta$-excitations and the three-nucleon force*, Nucl. Phys. A **806**, 65 (2008), [`arXiv:0712.1969`](https://arxiv.org/abs/0712.1969) — Table 1 (NNLO 2PE 3NF equivalence).
6. **V. Bernard, E. Epelbaum, H. Krebs, & U.-G. Meißner**, *Subleading contributions to the chiral three-nucleon force I & II*, Phys. Rev. C **77**, 064004 (2008), [`arXiv:0712.1967`](https://arxiv.org/abs/0712.1967), and Phys. Rev. C **84**, 054001 (2011), [`arXiv:1108.3816`](https://arxiv.org/abs/1108.3816) — $\Delta$-less N$^3$LO ($Q^4$) 3NF.
7. **H. Krebs, A. Gasparyan, & E. Epelbaum**, *Chiral three-nucleon force at N$^4$LO I: Longest-range contributions*, Phys. Rev. C **85**, 054006 (2012), [`arXiv:1203.0067`](https://arxiv.org/abs/1203.0067) — Eqs. (3.1)–(3.2), (3.15); and *II: Intermediate-range contributions*, Phys. Rev. C **87**, 054007 (2013), [`arXiv:1302.2872`](https://arxiv.org/abs/1302.2872) — Eqs. (4.1)–(4.2), (4.6)–(4.8), (5.1) (22-operator local 3NF basis), Appendix A.
8. **D. R. Entem, N. Kaiser, R. Machleidt, & Y. Nosyk**, *Peripheral nucleon-nucleon scattering at fifth order of chiral perturbation theory*, Phys. Rev. C **91**, 014002 (2015), [`arXiv:1411.5335`](https://arxiv.org/abs/1411.5335) — Eq. (2.2) (subtracted dispersion integrals), Appendix D (N$^3$LO football, 2-loop, and $1/M_N$ 2PE).
9. **N. Kaiser**, *Three-pion exchange nucleon-nucleon potentials with virtual $\Delta$-isobar excitation*, Eur. Phys. J. A **51**, 126 (2015), [`arXiv:1504.05131`](https://arxiv.org/abs/1504.05131) — static-$\Delta$ 3PE 2NF context.
10. **D. R. Entem, R. Machleidt, & Y. Nosyk** (EMN17), *High-quality two-nucleon potentials up to fifth order of the chiral expansion*, Phys. Rev. C **96**, 024004 (2017), [`arXiv:1703.05454`](https://arxiv.org/abs/1703.05454) — Table 6 ($^3G_3$ empirical phase shifts), Tables 12–13 (deuteron & triton benchmarks).
11. **P. Reinert, H. Krebs, & E. Epelbaum** (RKE18), *Semilocal momentum-space regularized chiral two-nucleon potentials up to fifth order*, Eur. Phys. J. A **54**, 86 (2018), [`arXiv:1711.08821`](https://arxiv.org/abs/1711.08821) — Tables 13–17 (empirical $np$ phase shifts).
12. **Y. Nosyk, D. R. Entem, & R. Machleidt**, *Nucleon-nucleon potentials from $\Delta$-full chiral effective-field-theory and implications*, Phys. Rev. C **104**, 054001 (2021), [`arXiv:2107.06452`](https://arxiv.org/abs/2107.06452) — Tables I–IV, Appendices A–C (exact benchmark potentials $\Delta$NNLO(450/394)$_{\rm GO/Rf}$).
13. **A. Ekström, G. Hagen, T. D. Morris, T. Papenbrock, & P. D. Schwartz**, *$\Delta$ isobars and nuclear saturation*, Phys. Rev. C **97**, 024332 (2018), [`arXiv:1707.09028`](https://arxiv.org/abs/1707.09028), and **W. G. Jiang et al.**, Phys. Rev. C **102**, 054301 (2020), [`arXiv:2006.16774`](https://arxiv.org/abs/2006.16774) — $\Delta$NNLO potentials and 3N binding context.
14. **J. A. Melendez, S. Wesolowski, & R. J. Furnstahl**, Phys. Rev. C **96**, 024003 (2017), [`arXiv:1704.03308`](https://arxiv.org/abs/1704.03308), and **J. A. Melendez, R. J. Furnstahl, D. R. Phillips, M. T. Pratola, & S. Wesolowski**, *Quantifying correlated truncation errors in effective field theory*, Phys. Rev. C **100**, 044001 (2019), [`arXiv:1904.10581`](https://arxiv.org/abs/1904.10581) — Eq. (B15) (exact BUQEYE marginal likelihood for $\Lambda_b$).
15. **I. Svensson, A. Ekström, & C. Forssén**, *Inference of the low-energy constants in $\Delta$-full chiral effective field theory including a correlated truncation error*, Phys. Rev. C **107**, 014001 (2023), [`arXiv:2304.02004`](https://arxiv.org/abs/2304.02004) — Bayesian truncation-error tension at $\Delta$NNLO.

## Comparison with known results

- **Against Machleidt & Sammarruca (`2402.14032` Sec. 2.4)**: Confirms their assessment that $\Delta$-full and $\Delta$-less NN descriptions are essentially equivalent at NNLO (with $\Delta$-full improving NLO), and quantitatively answers their open question for N$^3$LO: in the 2NF sector, $\Delta$-full does **not** raise the global breakdown scale appreciably at N$^3$LO ($+22\text{ MeV}$ overall, $-2\text{ MeV}$ in $S+P+D$, $+82\text{ MeV}$ in peripheral $F+G$), whereas in the 3NF ring sector the multi-$\Delta$ loops they anticipated are even more disruptive than expected — reversing the sign of the $^3$H ring expectation via the $\pi$-enhanced $\Delta\Delta N_{\rm even}$ topology and producing a $-1.03\text{ MeV}$ shift ($R_0=1.0\text{ fm}$) that overwhelms N$^3$LO truncation errors.
- **Against Krebs–Gasparyan–Epelbaum (`1803.09613` Sec. VI–VII & `1302.2872`)**: Reproduces KGE18's conclusion that the N$^3$LO $\Delta$-full **2PE 3NF** converges rapidly and matches $\Delta$-less N$^3$LO/N$^4$LO to $1.3\text{–}7.9\%$ ($2.3\%$ in $^3$H), while solving the intermediate-range **ring 3NF** left open in `1803.09613` Sec. VII and proving that the ring sector behaves oppositely: $\Delta\Delta N_{\rm even}$ is strictly orthogonal to $1\Delta$, exceeds $1\Delta$ in norm at $r\le 1.5\text{ fm}$, and cannot be captured by single-$\Delta$ resonance saturation of $c_i$ at $\Delta$-less N$^4$LO. Also identifies and quantifies the omitted $-2U_1^s(x_{31})$ term in `1302.2872` coordinate-space Eq. (4.6).
- **Against Chen–Peng–Lyu–Long (`2407.17069`)**: Generalizes their NLO $V_C$ $q^4/\tilde\Lambda$ result to exact closed-form NNLO formulas for all six 2PE amplitudes and confirms their physical enhancement mechanism nonperturbatively in $D+F+G$ NN scattering ($\Delta_{\tilde\Lambda}/\text{EKM}$ is $3.5\times$ larger at NLO and $2.3\times$ larger at NNLO in $\Delta$-full), while proving that the excess cutoff sensitivity is absorbed by $Q^4$ contacts at N$^3$LO (where $\Delta_{\tilde\Lambda}$ crosses over to smaller in $\Delta$-full).
- **Against Svensson–Ekström–Forssén (`2304.02004`)**: Resolves their NNLO truncation-error puzzle. At NNLO ($n=2,3$), our BUQEYE analysis reproduces the anomalously small $c_3$ and inflated apparent $\Lambda_b = 714\text{ MeV}$ ($\Delta$-full) vs. $550\text{ MeV}$ ($\Delta$-less); advancing to N$^3$LO ($n=2,3,4$) reveals a large fourth-order correction ($c_4 \approx 11.3\text{–}13.4$) that collapses $\Lambda_b^{\Delta\text{-full}}$ to $521\text{ MeV}$ ($498\text{ MeV}$ in $S+P+D$), showing that the NNLO breakdown-scale boost was largely an artifact of the shifted NLO$\to$NNLO cancellation rather than a true increase in the low-$J$ EFT breakdown scale.
- **Earlier Physics Commons submissions**: A search of `OpenRSI-Foundation/physics-commons` for `[PC-5353]` / `[PC-005353]` in issue titles returned 0 earlier submissions.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-038 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
