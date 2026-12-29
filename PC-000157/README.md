# PC-157: Does neutrinoless double beta decay occur?

## Result

We establish four interlocking theoretical, algorithmic-audit, and phenomenological results on the observability, multi-operator cancellation structure, and 2026 *ab initio* effective-field-theory (EFT) constraints for neutrinoless double-beta ($0\nu\beta\beta$) decay (PC-000157), conditional on the leading-order (LO) 32-operator Low-Energy EFT (LEFT) Master Formula of Cirigliano et al. (2018) and the 2025–2026 experimental and *ab initio* nuclear-theory record:

1. **Exact 4-Square Helicity–Chirality Factorization, Exact $S$-Wave Sum Rule, and NME/LEC-Independent No-Cancellation Floors (Theorem 1).**
   Rewriting the 5-subamplitude LO LEFT amplitude $(\mathcal{A}_\nu,\mathcal{A}_R,\mathcal{A}_E,\mathcal{A}_{m_e},\mathcal{A}_M)$ in the four linearly independent Dirac bilinears $(\mathbf{1},\gamma_0,\gamma_5,\gamma_0\gamma_5)$ via $P_R+P_L=\mathbf{1}$ proves an exact pointwise double-differential 4-square identity in $(E_1,\cos\theta)$ for *any* relativistic $S_{1/2}$ radial Dirac wavefunctions $(g_{-1},f_{+1})$ and yields an exact rank-4 chiral block-diagonalization of the integrated decay rate:
   $$\left(T_{1/2}^{0\nu}(a)\right)^{-1} = g_A^4 \left[
   \begin{pmatrix}\mathcal{B}_{+,a}\\\mathcal{A}_{E,a}\end{pmatrix}^\dagger
   \begin{pmatrix}\tfrac{1}{2}G_{04} & -G_{03}\\ -G_{03} & 4G_{02}\end{pmatrix}_a
   \begin{pmatrix}\mathcal{B}_{+,a}\\\mathcal{A}_{E,a}\end{pmatrix}
   + I_{gg,a}\big|\mathcal{B}_{-,a}+2\mathcal{A}_{M,a}\big|^2
   + I_{ff,a}\big|\mathcal{B}_{-,a}-2\mathcal{A}_{M,a}\big|^2
   \right],$$
   where $\mathcal{B}_+=\mathcal{A}_\nu+\mathcal{A}_R+2\mathcal{A}_{m_e}$, $\mathcal{B}_-=\mathcal{A}_\nu-\mathcal{A}_R$, $I_{gg}=\tfrac{1}{8}(G_{09}+G_{06})>0$, and $I_{ff}=\tfrac{1}{8}(G_{09}-G_{06})>0$. Three immediate consequences follow:
   - **Exact $S$-wave sum rule & correction of a sign-flip bug in `nuDoBe` (2023) Scheme B:** For any spherical Coulomb potential, the six LO EFT phase-space factors satisfy $G_{04}^{\mathrm{EFT}}+\tfrac{1}{2}G_{09}^{\mathrm{EFT}}=2G_{01}$, $0<G_{04}^{\mathrm{EFT}}<G_{01}$, $2G_{01}<G_{09}^{\mathrm{EFT}}<4G_{01}$, and $|G_{06}^{\mathrm{EFT}}|<G_{09}^{\mathrm{EFT}}$. We show that `nuDoBe` (`arXiv:2304.05415`) substitutes Štefánik et al.'s $p_{1/2}$-wave $g_{04}$ times $9/2$, which accidentally satisfies the sum rule in Scheme A (max relative error $3.51\times 10^{-10}$ across all 35 isotopes, at quadrature precision) but violates it across all 35 isotopes in Scheme B (by up to $+10.86\%$ in $^{238}$U), suppressing the chiral interference factor $(G_{01}-G_{04})$ by factors of $3.07\times$ ($^{136}$Xe), $2.86\times$ ($^{130}$Te), $2.36\times$ ($^{100}$Mo), and $4.13\times$ ($^{238}$U) and **inverting its sign** for $^{150}$Nd ($G_{04}^{\mathrm{nuDoBe,B}}/G_{01}=1.0306>1$ vs. exact $0.9498$).
   - **Exact zero-rate locus & NME/LEC-independent Schur-complement interference floors:** Because both blocks are strictly positive definite for every nucleus ($\Delta_1=2G_{02}G_{04}-G_{03}^2>0$ from the pointwise determinant $16\frac{(E_1-E_2)^2}{m_e^2}g_1^2f_1^2g_2^2f_2^2>0$, and $I_{gg},I_{ff}>0$), a single-isotope zero rate requires $\mathcal{A}_E=\mathcal{A}_M=0$ and $\mathcal{A}_R=\mathcal{A}_\nu=-\mathcal{A}_{m_e}$ (simultaneously nonzero dim-9 right-handed scalar AND dim-6 $C_{VL,VR}^{(6)}$). Independently of *all* nuclear matrix elements (NMEs), *all* low-energy constants (LECs), and *all* complex phases:
     - All 8 RH scalar dim-9 operators ($\mathcal{A}_R$) weaken $|\mathcal{A}_\nu|$ by at most $0.51\%$ in $^{136}$Xe ($\eta_R=0.9899$ Scheme A; $0.9932$ Scheme B) and $0.82\%$ in $^{76}$Ge.
     - All 16 non-$\mathcal{A}_\nu$ dim-9 operators simultaneously ($\mathcal{A}_R,\mathcal{A}_M$) weaken $|\mathcal{A}_\nu|$ by at most $1.140\times$ in $^{136}$Xe ($1.111\times$ Scheme B) and $1.179\times$ in $^{76}$Ge ($1.165\times$ Scheme B).
     - All dim-5 + dim-7 SMEFT + dim-9 vector operators simultaneously ($\mathcal{A}_E,\mathcal{A}_{m_e},\mathcal{A}_M$ arbitrary, $\mathcal{A}_R=0$) weaken $|\mathcal{A}_\nu|$ by at most $1.723\times$ in $^{136}$Xe ($1.660\times$ Scheme B) and $1.808\times$ in $^{76}$Ge ($1.776\times$ Scheme B).
     - Even with **all 32 LEFT operators active simultaneously**, a single isotope unconditionally bounds $|\mathcal{A}_E|$ (to within $1.055\times$ in $^{136}$Xe, $1.061\times$ in $^{76}$Ge) and $|\mathcal{A}_M|$ (to within $1.278\times$ in $^{136}$Xe, $1.357\times$ in $^{76}$Ge). Because only $(C_{VL}^{(6)},C_{VR}^{(6)})$ enter $\mathcal{A}_E$ and $\mathcal{A}_{m_e}$, two isotopes close the rank-4 null mode $\mathbf{v}_0=(1,1,0,-1,0)^T$ across all 32 operators away from a narrow LEC hyperplane, yielding full-32-operator bounds on $|\mathcal{A}_\nu(^{136}\mathrm{Xe})|$ within $1.89\text{--}6.14\times$ of the single-operator bound (at $g_{VL,VR}^E=0$).

2. **First Complete 24-Operator Dim-9 LEFT Exclusion Table with Converged 2026 *Ab Initio* VS-IMSRG NMEs & Exact Algebraic Resolution of Ishidoshiro (2026).**
   Combining the converged 2026 *ab initio* VS-IMSRG short-range NMEs of Todd et al. (`arXiv:2604.22727`, PRL 137, 092501, 2026; $\Delta_{\mathrm{GO}}$ and $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$) with 2025–2026 experimental limits (KamLAND-Zen 800 $^{136}$Xe $>3.8\times 10^{26}$ yr, LEGEND-200+GERDA+MJD $^{76}$Ge $>1.9\times 10^{26}$ yr, CUORE $^{130}$Te $>3.5\times 10^{25}$ yr, CUPID-0 $^{82}$Se $>4.6\times 10^{24}$ yr), corrected Scheme B PSFs, and 1-loop QCD RGEs to $\mu=m_W=80$ GeV, we obtain the first complete *ab initio* single-operator exclusion table across all 7 dim-9 LEFT operator families (all 24 operators): $\Lambda(m_W)=v|C^{(9)}(m_W)|^{-1/5}>10.18\text{--}10.39$ TeV ($C_{5L/R}^{(9)}$), $7.97\text{--}8.14$ TeV ($C_{4L/R}^{(9)}$), $7.23\text{--}7.39$ TeV ($C_{2L/R}^{(9)(\prime)}$), $5.60\text{--}5.72$ TeV ($C_{3L/R}^{(9)(\prime)}$), $4.11\text{--}4.36$ TeV ($C_{1L/R}^{(9)(\prime)}$), $4.25\text{--}4.50$ TeV ($C_{6,8}^{(9)(\prime)}$), and $3.74\text{--}3.95$ TeV ($C_{7,9}^{(9)(\prime)}$) at benchmark LECs (with the $+5\%$ inclusive radiative correction of `arXiv:2610.28742` tightening $|C^{(9)}|$ by $2.41\%$ and raising $\Lambda$ by $0.49\%$). Unlike light-neutrino exchange, *ab initio* dim-9 bounds match or exceed phenomenological SM and IBM2 because large constructive short-range tensor NMEs ($M_{T,\mathrm{sd}}^{AP}/M_{GT,\mathrm{sd}}^{AP}\in[+0.79,+1.29]$) compensate the $79.2\text{--}83.6\%$ internal cancellation inside $M_{\pi\pi,\mathrm{sd}}=\tfrac{1}{2}M_{\mathrm{sd}}^{AP}+M_{\mathrm{sd}}^{PP}$.
   In addition, we reproduce every benchmark and ratio spread of Ishidoshiro (`arXiv:2607.04932`) and prove algebraically that both headline dim-9 instabilities are artifacts of `nuDoBe`'s default `unknown_LECs=False`: a $97.76\%$ accidental cancellation in QRPA $^{136}$Xe at $g_6^{NN}=g_V^{\pi N}=1$ causes the $29.09\times$ ($716.11\times$ Ge/Xe) $C_6^{(9)}$ spread, while setting $g_1^{\pi N}=g_1^{NN}=0$ isolates $M_{\mathrm{sd}}^{PP}$ and triggers a $93.10\%$ tensor sign-flip cancellation in IBM2 $^{100}$Mo that causes the $108.07\times$ ($475.42\times$ Mo/Xe) $C_{1L}^{(9)}$ spread (which collapses to $3.36\times$ and $5.12\times$ when `unknown_LECs=True`).

3. **Universal Near-Rank-1 Collapse of the Short-Range NME Matrix & Exact Multi-Isotope Chebyshev Minimax Blind-Spot Bounds (Theorem 2).**
   Across $(^{76}\mathrm{Ge},{}^{82}\mathrm{Se},{}^{130}\mathrm{Te},{}^{136}\mathrm{Xe})$, the $4\times 3$ short-range nuclear matrix $[\mathbf{M}_{\pi\pi,\mathrm{sd}},\mathbf{M}_{\mathrm{sd}}^{AP},\mathbf{M}_{F,\mathrm{sd}}]$ is universally collinear across all six many-body methods, most severely in 2026 *ab initio* $\Delta_{\mathrm{GO}}$ (pairwise angles $0.52^\circ,1.47^\circ,1.97^\circ$; $\sigma_2/\sigma_1=0.0146$; $\kappa=1107.9$) and $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$ ($1.44^\circ,2.85^\circ,3.77^\circ$; $\sigma_2/\sigma_1=0.0277$; $\kappa=132.1$). We prove exact closed-form 1D and 2D Chebyshev minimax bounds for multi-isotope non-observation constraints under unknown LECs: whereas *any single isotope* admits an exact zero inside the $\mathcal{O}(1)$ NDA LEC box for all 24 dim-9 operators ($\Lambda_{\min}^{(1\text{-iso})}=0$), combining all four isotopes at central *ab initio* NMEs rescues strictly nonzero guaranteed scales $\Lambda_{\min}^{(4\text{-iso})}=1.83\text{--}2.13$ TeV for $C_{1L/R}^{(9)}$ (1D $g_1^{\pi N}$ weakening $56.4\times/35.7\times$; 2D Todd et al. box weakening $114.4\times/72.6\times$, $\Lambda_{\min}=1.59\text{--}1.85$ TeV), $4.50\text{--}4.89$ TeV for $C_{5L/R}^{(9)}$ ($59.3\times/43.4\times$), and $1.99\text{--}2.32$ TeV for $C_{6,8}^{(9)}$ ($44.4\times/27.4\times$). However, the 4-isotope zero-locus half-spread ($3.2\text{--}4.1\%$ in $\Delta_{\mathrm{GO}}$, $5.3\text{--}9.0\%$ in $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$) lies strictly inside the published $21\text{--}35\%$ $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$ NME uncertainties, creating a common $1\sigma$ simultaneous 4-isotope blind interval ($g_1^{\pi N}\in[1.025,1.463]$, $g_V^{\pi N}/g_6^{NN}\in[0.539,0.819]$) unless lattice QCD determines the unknown $\pi N/NN$ LECs or uncorrelated inter-isotope NME ratio errors drop below $\sim 3\%$.

4. **First Matched 2026 *Ab Initio* Multi-Isotope $m_{\beta\beta}$ Bounds Under Same-Chirality Dim-9 Destructive Interference.**
   Combining the 2026 *ab initio* light-exchange NMEs of Shickele et al. (`arXiv:2606.09288`) with Todd et al.'s (`arXiv:2604.22727`) short-range NMEs across $(^{76}\mathrm{Ge},{}^{130}\mathrm{Te},{}^{136}\mathrm{Xe})$ using Kotila–Iachello phase-space factors, we find that the *ab initio* light-vs.-short-range separation angle is $\theta(\mathbf{M}_\nu,\mathbf{M}_{\pi\pi,\mathrm{sd}})=8.19^\circ$ ($\Delta_{\mathrm{GO}}$) and $14.27^\circ$ ($\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$)—a $4\text{--}12\times$ improvement over phenomenological models ($1.22^\circ$ SM, $1.73^\circ$ CDFT, $2.12^\circ$ IBM2, $4.77^\circ$ QRPA)—cutting the destructive-interference weakening factor on $m_{\beta\beta}$ from $20\text{--}70\times$ down to $5.8\text{--}10.6\times$. Even so, for next-generation ton-scale experiments (LEGEND-1000 $1.3\times 10^{28}$ yr, nEXO $1.35\times 10^{28}$ yr, SNO+ $2\times 10^{26}$ yr), a single fine-tuned same-chirality dim-9 operator still lifts the guaranteed multi-isotope $m_{\beta\beta}$ upper bound from $15.2$ meV to $88.0\text{--}127.3$ meV ($66.2\text{--}94.6$ meV in $L_2$), above the entire NuFIT 6.0 inverted-ordering band $[18.30,48.48]$ meV ($3\sigma$: $[14.41,49.30]$ meV). Together with Theorem 1, this sharply isolates same-chirality $\Delta L=2$ dim-9 (or dim-6 scalar/tensor) interference inside $\mathcal{A}_\nu$ as the *sole* LO LEFT loophole capable of hiding an inverted-ordering Majorana neutrino from next-generation multi-isotope searches.

**What is NOT proved:** Whether $0\nu\beta\beta$ occurs in nature (or whether neutrinos are Majorana vs. Dirac) cannot be settled theoretically and remains an open experimental question. Theorem 1 applies strictly within the LO $S_{1/2}$-wave LEFT Master Formula (`arXiv:1806.02780`); subleading $P_{1/2}$-wave corrections ($\mathcal{O}(p_e R)\sim 5\%$), N2LO chiral nuclear currents, and light sterile neutrinos with $m_N\lesssim m_\pi$ lie outside LO LEFT. All numerical exclusion bounds are conditional on EFT scale separation ($\Lambda\gg m_W$), the published 2025–2026 experimental 90% C.L./C.I. half-life limits, and the published 2026 *ab initio* NMEs.

## Claim

partial result

## Which open part

PC-000157 asks whether $0\nu\beta\beta$ occurs at a nonzero rate in candidate nuclei such as $^{76}$Ge or $^{136}$Xe, noting explicitly that *"the rate is mechanism-dependent, and limits on an isotope's half-life bound the rate only over the sensitivity reached."* While the ultimate existence of $0\nu\beta\beta$ is an experimental question, a central open theoretical and phenomenological problem on the path to interpreting current null results and next-generation ton-scale searches is **mechanism-dependent cancellation and multi-isotope identifiability**:

1. Which subsets of the 32-operator LO LEFT $\Delta L=2$ operator basis can destructively cancel a nonzero light-Majorana amplitude $\mathcal{A}_\nu$ (or each other), and what exact NME- and LEC-independent bounds survive arbitrary multi-operator interference?
2. What constraints do 2025–2026 $0\nu\beta\beta$ half-life limits place across *all 24* short-range dim-9 LEFT operators using the first converged 2026 *ab initio* VS-IMSRG short-range NMEs (`arXiv:2604.22727`, which analyzed only the heavy sterile neutrino operator $C_{1L}^{(9)}$), and what is the true mathematical origin of the extreme ($200\text{--}716\times$) dim-9 instabilities reported in 2026 (`arXiv:2607.04932`)?
3. Given unknown hadronic $\pi N$ and $NN$ LECs and finite *ab initio* NME uncertainties, can a multi-isotope program ($^{76}$Ge, $^{82}$Se, $^{130}$Te, $^{136}$Xe) guarantee strictly nonzero exclusion bounds on dim-9 LNV scales and on $m_{\beta\beta}$ under simultaneous dim-5 + dim-9 interference?

We resolve all three open theoretical/phenomenological sub-questions rigorously within LO LEFT.

## Derivation

### 1. Proof of Theorem 1 (Exact 4-Square Helicity–Chirality Factorization, $S$-Wave Sum Rule, and Schur-Complement Interference Floors)

Start from the LO 32-operator LEFT transition amplitude of Cirigliano et al. (`arXiv:1806.02780`, Eq. (4.3)):
$$\mathcal{A} = \frac{g_A^2 G_F^2 m_e}{\pi R_A} \Big[
\mathcal{A}_\nu \bar{u}(k_1) P_R C \bar{u}^T(k_2)
+ \mathcal{A}_R \bar{u}(k_1) P_L C \bar{u}^T(k_2)
+ \mathcal{A}_E \frac{E_1-E_2}{m_e}\bar{u}(k_1)\gamma_0 C\bar{u}^T(k_2)
+ \mathcal{A}_{m_e}\bar{u}(k_1) C \bar{u}^T(k_2)
+ \mathcal{A}_M \bar{u}(k_1)\gamma_0\gamma_5 C \bar{u}^T(k_2)
\Big].$$
Using $P_R=\frac{1}{2}(\mathbf{1}+\gamma_5)$ and $P_L=\frac{1}{2}(\mathbf{1}-\gamma_5)$, the five subamplitudes collapse algebraically onto four linearly independent Dirac bilinears:
$$\mathcal{A} = \frac{g_A^2 G_F^2 m_e}{\pi R_A}\left[
\underbrace{\frac{\mathcal{B}_+}{2}\bar{u}_1 C\bar{u}_2^T + \mathcal{A}_E\frac{E_1-E_2}{m_e}\bar{u}_1\gamma_0 C\bar{u}_2^T}_{\text{even-}\gamma_5\text{ (couples }g_1 f_2,\; f_1 g_2\text{)}}
+ \underbrace{\frac{\mathcal{B}_-}{2}\bar{u}_1\gamma_5 C\bar{u}_2^T + \mathcal{A}_M \bar{u}_1\gamma_0\gamma_5 C\bar{u}_2^T}_{\text{odd-}\gamma_5\text{ (couples }g_1 g_2,\; f_1 f_2\text{)}}
\right],$$
where $\mathcal{B}_+ \equiv \mathcal{A}_\nu + \mathcal{A}_R + 2\mathcal{A}_{m_e}$ and $\mathcal{B}_- \equiv \mathcal{A}_\nu - \mathcal{A}_R$. Consequently, the 5-vector $\mathbf{v}_0=(1,1,0,-1,0)^T$ annihilates $\mathcal{A}$ identically before squaring (for every nucleus, electron energy, angle, and Coulomb potential).

In the $S_{1/2}$-wave radial Dirac spinor basis at the nuclear surface $r=R_A$ with real components $g_i\equiv g_{-1}(E_i,R_A)$ and $f_i\equiv f_{+1}(E_i,R_A)$, define $p_i^\pm \equiv g_i^2 \pm f_i^2$ and $c_i \equiv g_i f_i$. Matching the six electron trace factors $b_{0k}$ of `arXiv:1806.02780` Eq. (A.5) to the relativistic $S_{1/2}$ wavefunction bilinears of Štefánik et al. (`arXiv:1506.07145`, Sec. IV.B) gives the six exact $S$-wave differential phase-space integrands (including the $\cos\theta$ angular terms):
$$\begin{aligned}
\tilde{g}_{01} &= p_1^+ p_2^+ - 4c_1 c_2 \cos\theta, &
\tilde{g}_{04}^{\mathrm{EFT}} &= p_1^+ p_2^+ - p_1^- p_2^- - 4c_1 c_2 \cos\theta, \\
\tilde{g}_{02} &= \frac{(E_1-E_2)^2}{2m_e^2}\bigl(p_1^+ p_2^+ - p_1^- p_2^- + 4c_1 c_2 \cos\theta\bigr), &
\tilde{g}_{03} &= \frac{E_1-E_2}{m_e}\bigl(p_1^+ p_2^- - p_2^+ p_1^-\bigr), \\
\tilde{g}_{06}^{\mathrm{EFT}} &= 2\bigl(p_1^+ p_2^- + p_2^+ p_1^-\bigr), &
\tilde{g}_{09}^{\mathrm{EFT}} &= 2\bigl(p_1^+ p_2^+ + p_1^- p_2^- + 4c_1 c_2 \cos\theta\bigr).
\end{aligned}$$

**Proof of the Exact $S$-Wave Sum Rule.** Averaging over $\cos\theta\in[-1,1]$ eliminates the $c_1 c_2\cos\theta$ terms, leaving:
$$g_{01} = p_1^+ p_2^+, \qquad g_{04}^{\mathrm{EFT}} = 2(g_1^2 f_2^2 + f_1^2 g_2^2), \qquad g_{09}^{\mathrm{EFT}} = 4(g_1^2 g_2^2 + f_1^2 f_2^2), \qquad g_{06}^{\mathrm{EFT}} = 4(g_1^2 g_2^2 - f_1^2 f_2^2).$$
Because $p_1^+ p_2^+ = (g_1^2+f_1^2)(g_2^2+f_2^2) = (g_1^2 g_2^2 + f_1^2 f_2^2) + (g_1^2 f_2^2 + f_1^2 g_2^2)$, it holds **pointwise** and therefore after integration over $E_1\in[m_e,\Delta M-m_e]$ with positive measure $d\mu = p_1 p_2 E_1 E_2\,dE_1$ that:
$$G_{04}^{\mathrm{EFT}} + \frac{1}{2} G_{09}^{\mathrm{EFT}} = 2 G_{01}, \qquad G_{01} - \frac{1}{2} G_{04}^{\mathrm{EFT}} = \frac{1}{4} G_{09}^{\mathrm{EFT}}.$$
For any attractive spherical Coulomb potential ($|g_{-1}|>|f_{+1}|>0$ on $(m_e,\Delta M-m_e)$), $p_1^- p_2^- = (g_1^2-f_1^2)(g_2^2-f_2^2)>0$, which proves $0 < G_{04}^{\mathrm{EFT}} < G_{01}$, $2 G_{01} < G_{09}^{\mathrm{EFT}} < 4 G_{01}$, and $|G_{06}^{\mathrm{EFT}}| < G_{09}^{\mathrm{EFT}}$ identically.

**Proof of the Double-Differential 4-Square Identity.** Substituting $\mathcal{A}_\nu = \tfrac{1}{2}(\mathcal{B}_+ + \mathcal{B}_-) - \mathcal{A}_{m_e}$ and $\mathcal{A}_R = \tfrac{1}{2}(\mathcal{B}_+ - \mathcal{B}_-) - \mathcal{A}_{m_e}$ into the Master Formula integrand of `arXiv:1806.02780` Eq. (A.6), all $\mathcal{A}_{m_e}$-only terms drop out and the remaining quadratic form splits into even and odd blocks with $\xi\equiv 2(E_1-E_2)/m_e$:
$$\begin{aligned}
\mathcal{Q}(E_1,\cos\theta) &= \Big[\tfrac{1}{2}\tilde{g}_{04}^{\mathrm{EFT}}|\mathcal{B}_+|^2 - 2\tilde{g}_{03}\operatorname{Re}(\mathcal{B}_+\mathcal{A}_E^*) + 4\tilde{g}_{02}|\mathcal{A}_E|^2\Big]
+ \Big[\bigl(\tilde{g}_{01}-\tfrac{1}{2}\tilde{g}_{04}^{\mathrm{EFT}}\bigr)|\mathcal{B}_-|^2 + \tilde{g}_{06}^{\mathrm{EFT}}\operatorname{Re}(\mathcal{B}_-\mathcal{A}_M^*) + \tilde{g}_{09}^{\mathrm{EFT}}|\mathcal{A}_M|^2\Big] \\
&= \cos^2\!\tfrac{\theta}{2}\,\big|(g_1 f_2 - f_1 g_2)\mathcal{B}_+ + (g_1 f_2 + f_1 g_2)\xi\mathcal{A}_E\big|^2
 + \sin^2\!\tfrac{\theta}{2}\,\big|(g_1 f_2 + f_1 g_2)\mathcal{B}_+ + (g_1 f_2 - f_1 g_2)\xi\mathcal{A}_E\big|^2 \\
&\quad + \cos^2\!\tfrac{\theta}{2}\,\big|(g_1 g_2 - f_1 f_2)\mathcal{B}_- + 2(g_1 g_2 + f_1 f_2)\mathcal{A}_M\big|^2
 + \sin^2\!\tfrac{\theta}{2}\,\big|(g_1 g_2 + f_1 f_2)\mathcal{B}_- + 2(g_1 g_2 - f_1 f_2)\mathcal{A}_M\big|^2.
\end{aligned}$$
Integrating over $\cos\theta\in[-1,1]$ cancels the $\cos\theta$ cross-terms and gives the single-electron energy spectrum:
$$\frac{d\Gamma}{dE_1} \propto g_1^2 f_2^2 |\mathcal{B}_+ + \xi\mathcal{A}_E|^2 + f_1^2 g_2^2 |\mathcal{B}_+ - \xi\mathcal{A}_E|^2 + g_1^2 g_2^2 |\mathcal{B}_- + 2\mathcal{A}_M|^2 + f_1^2 f_2^2 |\mathcal{B}_- - 2\mathcal{A}_M|^2.$$
Integrating over $E_1$ yields the integrated block-diagonal formula stated in `## Result`, with $I_{gg}=\int g_1^2 g_2^2\,d\mu = \tfrac{1}{8}(G_{09}+G_{06})>0$ and $I_{ff}=\int f_1^2 f_2^2\,d\mu = \tfrac{1}{8}(G_{09}-G_{06})>0$. The pointwise $2\times 2$ even-block matrix $\mathbf{h}^{(+)}(E_1)$ has determinant $\det\mathbf{h}^{(+)}(E_1) = 16\frac{(E_1-E_2)^2}{m_e^2} g_1^2 f_1^2 g_2^2 f_2^2 > 0$ on $(m_e,\Delta M-m_e)\setminus\{\Delta M/2\}$; by Minkowski's determinant inequality for sums of positive-definite $2\times 2$ matrices, the integrated even block satisfies $\Delta_1 \equiv 2 G_{02} G_{04} - G_{03}^2 > 0$ strictly for every nucleus. Therefore the $5\times 5$ phase-space matrix $\mathbf{G}_a$ has **exact rank 4**, unique null vector $\mathbf{v}_0=(1,1,0,-1,0)^T$, and $(T_{1/2}^{0\nu}(a))^{-1}=0 \iff \mathcal{A}_E=\mathcal{A}_M=0,\;\mathcal{B}_+=\mathcal{B}_-=0 \iff \mathcal{A}_E=\mathcal{A}_M=0,\;\mathcal{A}_R=\mathcal{A}_\nu=-\mathcal{A}_{m_e}$.

**Proof of the Exact Schur-Complement Interference Floors.**
For any Hermitian quadratic form $x^\dagger \mathbf{H} x$ with fixed $x_0$ and free subvector $x_F$ on a positive-definite block $\mathbf{H}_{FF}\succ 0$, $\min_{x_F} x^\dagger \mathbf{H} x = |x_0|^2 (\mathbf{H}_{00} - \mathbf{H}_{0F}\mathbf{H}_{FF}^{-1}\mathbf{H}_{F0})$. Applying this directly to our decoupled blocks:
1. *$\mathcal{A}_\nu$ vs. arbitrary $\mathcal{A}_R$ ($\mathcal{A}_E=\mathcal{A}_{m_e}=\mathcal{A}_M=0$):* Minimize $\tfrac{1}{2}G_{04}|\mathcal{A}_\nu+\mathcal{A}_R|^2 + \tfrac{1}{4}G_{09}|\mathcal{A}_\nu-\mathcal{A}_R|^2$ over $\mathcal{A}_R\in\mathbb{C}$ (harmonic mean of $\tfrac{1}{2}G_{04}$ and $\tfrac{1}{4}G_{09}=G_{01}-\tfrac{1}{2}G_{04}$):
   $$\eta_R \equiv \min_{\mathcal{A}_R\in\mathbb{C}} \frac{(T_{1/2}^{0\nu})^{-1}}{g_A^4 G_{01}|\mathcal{A}_\nu|^2} = \frac{4(\tfrac{1}{2}G_{04})(G_{01}-\tfrac{1}{2}G_{04})}{G_{01}\cdot G_{01}} = \frac{G_{04}}{G_{01}}\left(2-\frac{G_{04}}{G_{01}}\right).$$
2. *$\mathcal{A}_\nu$ vs. arbitrary $(\mathcal{A}_R,\mathcal{A}_M)$ ($\mathcal{A}_E=\mathcal{A}_{m_e}=0$):* Minimizing the odd block over $\mathcal{A}_M\in\mathbb{C}$ yields $\min_{\mathcal{A}_M}\bigl(I_{gg}|\mathcal{B}_-+2\mathcal{A}_M|^2+I_{ff}|\mathcal{B}_--2\mathcal{A}_M|^2\bigr)=\lambda_M|\mathcal{B}_-|^2$ with $\lambda_M \equiv \frac{4 I_{gg} I_{ff}}{I_{gg}+I_{ff}} = \frac{G_{09}^2-G_{06}^2}{4 G_{09}} > 0$. Minimizing $\tfrac{1}{2}G_{04}|\mathcal{A}_\nu+\mathcal{A}_R|^2 + \lambda_M|\mathcal{A}_\nu-\mathcal{A}_R|^2$ over $\mathcal{A}_R\in\mathbb{C}$ yields:
   $$\eta_{RM} = \frac{2 G_{04} \lambda_M}{G_{01}(\tfrac{1}{2}G_{04} + \lambda_M)} = \frac{2 G_{04}(G_{09}^2 - G_{06}^2)}{G_{01}(2 G_{04} G_{09} + G_{09}^2 - G_{06}^2)}.$$
3. *$\mathcal{A}_\nu$ vs. arbitrary $(\mathcal{A}_E,\mathcal{A}_{m_e},\mathcal{A}_M)$ with $\mathcal{A}_R=0$ (all dim-5 + dim-7 SMEFT + dim-9 vector operators):* Setting $\mathcal{A}_{m_e}=-\tfrac{1}{2}\mathcal{A}_\nu$ and $\mathcal{A}_E=0$ kills the entire even block, while $\mathcal{B}_-=\mathcal{A}_\nu$ is unaffected by $(\mathcal{A}_E,\mathcal{A}_{m_e})$; minimizing the odd block over $\mathcal{A}_M$ leaves the exact floor:
   $$\eta_{\mathrm{SMEFT7}} = \frac{\lambda_M}{G_{01}} = \frac{G_{09}^2 - G_{06}^2}{4 G_{01} G_{09}}.$$
4. *Unconditional all-32-operator single-isotope bounds on $(\mathcal{A}_E,\mathcal{A}_M,\mathcal{B}_+,\mathcal{B}_-)$:* Minimizing the even block over $\mathcal{B}_+$ (or $\mathcal{A}_E$) and the odd block over $\mathcal{B}_-$ (or $\mathcal{A}_M$) yields, for *arbitrary* simultaneous values of all 32 LEFT Wilson coefficients:
   $$|\mathcal{A}_E| \le \sqrt{\frac{G_{04}}{2 g_A^4 \Delta_1 T_{1/2}}},\quad
   |\mathcal{A}_M| \le \sqrt{\frac{G_{09}}{g_A^4 (G_{09}^2 - G_{06}^2) T_{1/2}}},\quad
   |\mathcal{B}_+| \le \sqrt{\frac{4 G_{02}}{g_A^4 \Delta_1 T_{1/2}}},\quad
   |\mathcal{B}_-| \le \sqrt{\frac{4 G_{09}}{g_A^4 (G_{09}^2 - G_{06}^2) T_{1/2}}}.$$
5. *Closing the rank-4 null mode with two isotopes:* Out of all 32 LEFT operators, only $(C_{VL}^{(6)},C_{VR}^{(6)})$ enter $\mathcal{A}_{E,a} = M_{EL,a} C_{VL}^{(6)} + M_{ER,a} C_{VR}^{(6)}$ and $\mathcal{A}_{m_e,a} = M_{m_e L,a} C_{VL}^{(6)} + M_{m_e R,a} C_{VR}^{(6)}$. For any two isotopes $(a,b)$ with $\mathbf{K}_E(a,b) = \begin{pmatrix}M_{EL,a} & M_{ER,a}\\ M_{EL,b} & M_{ER,b}\end{pmatrix}$ invertible, $|\mathcal{A}_{E,a}|\le B_{E,a}$ and $|\mathcal{A}_{E,b}|\le B_{E,b}$ imply $|\mathcal{A}_{m_e,a}| = |\mathbf{w}^\top \mathcal{A}_E(a,b)| \le |w_a|B_{E,a}+|w_b|B_{E,b} \equiv B_{m_e,a}^{\mathrm{glob}}$ where $\mathbf{w}=\mathbf{K}_E(a,b)^{-\top}(M_{m_e L,a},M_{m_e R,a})^\top$. By the triangle inequality on $\mathcal{B}_{\pm,a}$, $|\mathcal{A}_{\nu,a}|,|\mathcal{A}_{R,a}| \le \tfrac{1}{2}(B_{+,a}+B_{-,a})+B_{m_e,a}^{\mathrm{glob}}$ across the entire 32-operator space (singular only near the fine-tuned LEC hyperplane $g_{VL}^E+g_{VR}^E \approx -\tfrac{g_V^2}{3} M_F/M_{F,\mathrm{sd}}\in[-0.288,-0.135]$ where $M_{EL}+M_{ER}\approx 0$).

**Origin of the `nuDoBe` Scheme B Bug.** In `nuDoBe` (`arXiv:2304.05415`, `src/PSFs.py` L294 and `src/EFT.py` L651), `g_04` is taken from Štefánik et al. (`arXiv:1506.07145` Eq. (51)), which is Doi's $p_{1/2}$-wave interference function $g_{04}^{\mathrm{Doi}}=\tfrac{1}{3m_e R}(-C_{ss}^-(1)C_{sp}^-(2)+C_{ss}^+(1)C_{sp}^+(2)+(1\leftrightarrow 2))-\tfrac{1}{9}g_{03}$, and rescaled by $C_4=9/2$. Under Scheme A's approximate uniform-charge $p$-wave wavefunctions ($g_{+1}=f_{+1}[\tfrac{\alpha Z}{2}+\tfrac{(E+m_e)R}{3}]$, $f_{-1}=-g_{-1}[\tfrac{\alpha Z}{2}+\tfrac{(E-m_e)R}{3}]$), the $\alpha Z/2$ terms cancel algebraically and $\tfrac{9}{2}g_{04}^{\mathrm{Doi}}$ collapses identically to $g_{04}^{\mathrm{EFT}}=C_{ss}^+(1)C_{ss}^+(2)-C_{ss}^-(1)C_{ss}^-(2)$ (and $\tfrac{9}{2}h_{04}^{\mathrm{Doi}}=h_{01}$). Under Scheme B's exact point-like Dirac wavefunctions, $g_{+1},f_{-1}$ experience additional relativistic Coulomb enhancement, breaking this accidental identity across all 35 isotopes and pushing $\tfrac{9}{2}G_{04}^{\mathrm{Doi}}>G_{01}$ in $^{150}$Nd ($1.0306$). Replacing $G_{04}$ with the exact $S$-wave identity $G_{04}^{\mathrm{EFT}}=2G_{01}-\tfrac{1}{2}G_{09}^{\mathrm{EFT}}$ (and $h_{04}^{\mathrm{EFT}}=h_{01}$) restores the sum rule and rank-4 positivity for all 35 isotopes. (We likewise note that Table II of `arXiv:1806.02780`, taken from Horoi & Neacsu `arXiv:1706.05391`, slightly violates $G_{09}>2G_{01}$ in $^{136}$Xe, $2.8<3.0$, due to Horoi & Neacsu's mismatched screening parameters $s_f=94.5$ for $G_{01}$ vs. $s_f=92.0$ for $G_{02\text{--}09}$.)

### 2. Full 24-Operator Dim-9 LEFT Formulation with 2026 *Ab Initio* NMEs & Diagnosis of Ishidoshiro (2026)

From `arXiv:1806.02780` Eqs. (4.7)–(4.12) and (4.18), the nucleon mass $m_N^2$ cancels identically in both dim-9 subamplitudes:
$$\begin{aligned}
\mathcal{A}_{\nu}^{(9)} &= \frac{1}{m_e v}\left[
-\frac{1}{2} C_{\pi\pi L}^{(9)} M_{\pi\pi,\mathrm{sd}}
+ \frac{m_\pi^2}{2} C_{\pi N L}^{(9)} M_{\mathrm{sd}}^{AP}
- \frac{2 m_\pi^2}{g_A^2} C_{NN L}^{(9)} M_{F,\mathrm{sd}}^{\mathrm{bare}}
\right], \qquad \mathcal{A}_{R}^{(9)} = \mathcal{A}_{\nu}^{(9)}\big|_{L\to R}, \\
\mathcal{A}_{M}^{(9)} &= \frac{m_\pi^2}{m_e v}\left[
-\frac{2}{g_A^2}\bigl(g_6^{NN} C_V^{(9)} + g_7^{NN}\tilde{C}_V^{(9)}\bigr) M_{F,\mathrm{sd}}^{\mathrm{bare}}
+ \frac{1}{2}\bigl(g_V^{\pi N} C_V^{(9)} + \tilde{g}_V^{\pi N}\tilde{C}_V^{(9)}\bigr) M_{\mathrm{sd}}^{AP}
\right],
\end{aligned}$$
where $M_{\mathrm{sd}}^{AP}\equiv M_{GT,\mathrm{sd}}^{AP}+M_{T,\mathrm{sd}}^{AP}$, $M_{\mathrm{sd}}^{PP}\equiv M_{GT,\mathrm{sd}}^{PP}+M_{T,\mathrm{sd}}^{PP}$, $M_{\pi\pi,\mathrm{sd}}\equiv \tfrac{1}{2}M_{\mathrm{sd}}^{AP}+M_{\mathrm{sd}}^{PP}$, and in Todd et al. (`arXiv:2604.22727` Table I), $M_{F,\mathrm{sd}}^{\mathrm{tab}} = -(g_V/g_A)^2 M_{F,\mathrm{sd}}^{\mathrm{bare}}$ (with $g_A=1.27$, $g_V=1$), so $-\tfrac{2}{g_A^2} M_{F,\mathrm{sd}}^{\mathrm{bare}} = +2 M_{F,\mathrm{sd}}^{\mathrm{tab}}$. For $C_{1L}^{(9)}$, the $\tfrac{1}{2}M_{\mathrm{sd}}^{AP}$ terms from $C_{\pi\pi L}^{(9)} = -\tfrac{5}{3} m_\pi^2 g_1^{\pi\pi} C_{1L}^{(9)}$ and $C_{\pi N L}^{(9)} = (g_1^{\pi N}-\tfrac{5}{6}g_1^{\pi\pi})C_{1L}^{(9)}$ cancel identically, leaving:
$$\mathcal{A}_{\nu}^{(9)}[C_{1L}^{(9)}] = \frac{m_\pi^2}{m_e v} C_{1L}^{(9)}\left[\frac{5}{6} g_1^{\pi\pi} M_{\mathrm{sd}}^{PP} + \frac{1}{2} g_1^{\pi N} M_{\mathrm{sd}}^{AP} + 2 g_1^{NN} M_{F,\mathrm{sd}}^{\mathrm{tab}}\right],$$
matching Eq. (3) of `arXiv:2604.22727`. One-loop QCD running from $\mu=m_W=80$ GeV to $\mu=2$ GeV (`arXiv:1806.02780` App. D, integrated numerically with quark thresholds) gives $U_1 = 0.8160$, $U_{23}=\begin{pmatrix}1.6178 & -0.2743\\ -0.0686 & 0.5893\end{pmatrix}$, $U_{45}=\begin{pmatrix}0.9034 & 0\\ 0.4505 & 2.2550\end{pmatrix}$, and $U_{67}=\begin{pmatrix}1.2589 & -0.1498\\ -0.0674 & 0.7759\end{pmatrix}$.

**Algebraic Diagnosis of Ishidoshiro (`arXiv:2607.04932`).**
- *For $C_6^{(9)}$:* At `nuDoBe`'s default $g_6^{NN}=g_V^{\pi N}=1$ (`unknown_LECs=False`), the two terms in $\mathcal{A}_M^{(9)}$ have ratio $\frac{g_A^2}{4}\frac{M_{\mathrm{sd}}^{AP}}{M_{F,\mathrm{sd}}^{\mathrm{bare}}} = 0.9776$ in QRPA $^{136}$Xe ($M_{\mathrm{sd}}^{AP}=-3.682$, $M_{F,\mathrm{sd}}^{\mathrm{bare}}=-1.521$), causing a $97.76\%$ cancellation that suppresses the $^{136}$Xe rate by $1998\times$ and drives the $29.09\times$ benchmark spread, $202.58\times$ $^{100}\mathrm{Mo}/^{136}\mathrm{Xe}$ ratio spread, and $716.11\times$ $^{76}\mathrm{Ge}/^{136}\mathrm{Xe}$ ratio spread.
- *For $C_{1L}^{(9)}$:* Under `unknown_LECs=False`, `nuDoBe` sets $g_1^{\pi N}=g_1^{NN}=0$, leaving only $M_{\mathrm{sd}}^{PP}=M_{GT,\mathrm{sd}}^{PP}+M_{T,\mathrm{sd}}^{PP}$. In `IBM2.csv`, $^{100}$Mo has $M_{GT,\mathrm{sd}}^{PP}=+0.303$ and $M_{T,\mathrm{sd}}^{PP}=-0.283$ (opposite tensor sign to $^{76}$Ge, $^{82}$Se, $^{130}$Te, $^{136}$Xe), producing a $93.10\%$ cancellation ($M_{\mathrm{sd}}^{PP}=+0.0209$) that drives the $108.07\times$ benchmark spread and $475.42\times$ $^{100}\mathrm{Mo}/^{136}\mathrm{Xe}$ ratio spread. Enabling `unknown_LECs=True` ($g_1^{\pi N}=g_1^{NN}=1$) immediately collapses these to $3.36\times$ and $5.12\times$.

### 3. Proof of Theorem 2 (Exact Chebyshev Minimax Blind-Spot Bounds)

Consider $m$ isotopes with experimental non-observation bounds $w_a |\mathcal{M}_a(\mathbf{g})| \cdot |C| \le 1$ ($a=1,\dots,m$), where $w_a = g_A^2\sqrt{G_a T_{1/2,a}^{\mathrm{lim}}}$ and $\mathcal{M}_a(\mathbf{g}) = c_{0,a} + \sum_{k=1}^p g_k d_{k,a}$ is affine in $p$ unknown real LECs $\mathbf{g}\in\mathcal{B}\subset\mathbb{R}^p$. The **strictly guaranteed multi-isotope upper bound** on $|C|$ valid over the entire LEC region $\mathcal{B}$ (requiring no statistical combination assumption across experiments) is $|C|_{\mathrm{guar}} = 1 / \Phi_{\mathcal{B}}$, where
$$\Phi_{\mathcal{B}} \equiv \min_{\mathbf{g}\in\mathcal{B}} \max_{a=1,\dots,m} \big|c_a + \sum_{k=1}^p g_k d_{k,a}\big|, \qquad c_a \equiv w_a c_{0,a},\;\; d_{k,a} \equiv w_a d_{k,a}.$$
This is a convex linear program ($\min t$ subject to $-t \le c_a + \sum_k g_k d_{k,a} \le t$, $\mathbf{g}\in\mathcal{B}$). By LP strong duality (Carathéodory / Chebyshev equioscillation), for unbounded $\mathcal{B}=\mathbb{R}^p$ (and whenever the unconstrained optimum lies inside $\mathcal{B}$):
- **Case $p=1$ ($m\ge 2$):** The dual LP maximizes $\sum_a y_a c_a$ subject to $\sum_a y_a d_a = 0$, $\sum_a |y_a|\le 1$, whose extreme points have support of size 2 ($y_a d_a + y_b d_b = 0$, $|y_a|+|y_b|=1$), giving the exact closed form:
  $$\Phi_{\mathbb{R}} = \max_{1\le a < b \le m} \frac{|c_a d_b - c_b d_a|}{|d_a| + |d_b|}.$$
  (Note that for complex $z\in\mathbb{C}$ with real $c_a,d_a$, as in dim-5 + dim-9 interference in $\mathcal{A}_\nu$, $|c_a + (x+iy)d_a|^2 = (c_a+xd_a)^2 + y^2 d_a^2 \ge (c_a+xd_a)^2$, so the complex minimum equals the real minimum identically.)
- **Case $p=2$ ($m\ge 3$):** Extreme points of the dual LP ($\sum_a y_a d_{1,a}=\sum_a y_a d_{2,a}=0$, $\sum_a |y_a|\le 1$) have support of size 3, yielding the exact $3\times 3$ determinant formula:
  $$\Phi_{\mathbb{R}^2} = \max_{1\le a < b < c \le m} \frac{\left|\det\begin{pmatrix}c_a & d_{1,a} & d_{2,a}\\ c_b & d_{1,b} & d_{2,b}\\ c_c & d_{1,c} & d_{2,c}\end{pmatrix}\right|}{|D_{bc}| + |D_{ca}| + |D_{ab}|}, \qquad D_{ab} \equiv d_{1,a} d_{2,b} - d_{2,a} d_{1,b}.$$
- **Quadratic ($L_2$) counterpart ($p=1$):** $\min_{g\in\mathbb{R}}\|\mathbf{c}+g\mathbf{d}\|_2 = \|\mathbf{c}\|_2\sin\theta(\mathbf{c},\mathbf{d})$, directly linking multi-isotope minimax suppression to the nuclear collinearity angle $\theta$.

Applying this theorem to Todd et al.'s 2026 *ab initio* short-range NMEs (`arXiv:2604.22727` Table I) reveals why all 24 dim-9 operators suffer severe multi-isotope blind spots: the normalized $4\times 3$ matrix $[\hat{\mathbf{M}}_{\pi\pi,\mathrm{sd}},\hat{\mathbf{M}}_{\mathrm{sd}}^{AP},\hat{\mathbf{M}}_{F,\mathrm{sd}}]$ has $\sigma_2/\sigma_1=0.0146$ ($\kappa=1107.9$) for $\Delta_{\mathrm{GO}}$ and $\sigma_2/\sigma_1=0.0277$ ($\kappa=132.1$) for $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$, forcing the exact single-isotope zeros across all four isotopes into a narrow $3.2\text{--}9.0\%$ band inside the $\mathcal{O}(1)$ NDA LEC box.

## Verification

All algebraic identities, literature audits, RGE integrations, and numerical bounds are independently verified by the standalone script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, runtime $\approx 4.2$ s, exit code `0`):

1. **Theorem 1 & `nuDoBe` Scheme B Audit:**
   - Double-differential 4-square exact identity verified over 2000 random complex configurations in $(E_1,E_2,g_1,f_1,g_2,f_2,\cos\theta,\mathcal{A})$: max relative error $3.95\times 10^{-14}$.
   - Exact $S$-wave sum rule $G_{04}^{\mathrm{EFT}}+\tfrac{1}{2}G_{09}^{\mathrm{EFT}}=2G_{01}$ verified across all 35 isotopes: `nuDoBe` Scheme A max relative deviation $3.51\times 10^{-10}$ (quadrature tolerance); `nuDoBe` Scheme B fails across all 35 isotopes by up to $+10.86\%$ ($^{238}$U), distorting $(G_{01}-G_{04})$ by $+0.846$ ($^{76}$Ge), $+0.634$ ($^{82}$Se), $+0.424$ ($^{100}$Mo), $+0.349$ ($^{130}$Te), $+0.326$ ($^{136}$Xe), $+0.242$ ($^{238}$U), and **$-0.609$** ($^{150}$Nd, sign flip: $G_{04}^{\mathrm{code}}/G_{01}=1.0306$ vs. exact $0.9498$).
   - Exact rank-4 spectrum, $\Delta_1>0$, $I_{gg},I_{ff}>0$, and all five Schur-complement floors verified against direct quadratic minimization to $<10^{-12}$ across all 35 isotopes in both Scheme A and corrected Scheme B:

| Isotope | $\eta_R$ (A / B) | $1/\sqrt{\eta_{RM}}$ (A / B) | $1/\sqrt{\eta_{\mathrm{SMEFT7}}}$ (A / B) | $1/\sqrt{\eta_E^{\mathrm{all32}}}$ (A) | $1/\sqrt{\eta_M^{\mathrm{all32}}}$ (A) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| $^{48}$Ca | 0.9980 / 0.9981 | 1.057 / 1.055 | 1.542 / 1.538 | 1.025 | 1.114 |
| $^{76}$Ge | 0.9838 / 0.9859 | 1.179 / 1.165 | 1.808 / 1.776 | 1.061 | 1.357 |
| $^{82}$Se | 0.9942 / 0.9951 | 1.101 / 1.093 | 1.640 / 1.620 | 1.041 | 1.203 |
| $^{100}$Mo | 0.9944 / 0.9956 | 1.100 / 1.088 | 1.638 / 1.610 | 1.042 | 1.201 |
| $^{130}$Te | 0.9906 / 0.9935 | 1.134 / 1.108 | 1.710 / 1.654 | 1.053 | 1.267 |
| $^{136}$Xe | 0.9899 / 0.9932 | 1.140 / 1.111 | 1.723 / 1.660 | 1.055 | 1.278 |
| $^{150}$Nd | 0.9958 / 0.9975 | 1.087 / 1.066 | 1.609 / 1.562 | 1.039 | 1.174 |

   - Full-32-operator 2-isotope closure of the rank-4 null mode at $g_{VL,VR}^E=0$ (Scheme A, 2025–2026 limits): $|C_{VR}^{(6)}|\le 3.58\times 10^{-6}$ (CDFT), $4.98\times 10^{-6}$ (IBM2), $1.92\times 10^{-6}$ (QRPA), $8.43\times 10^{-6}$ (SM); full-32-operator $|\mathcal{A}_\nu(^{136}\mathrm{Xe})|/$single-op $\le 6.14$ (CDFT), $4.75$ (IBM2), $1.89$ (QRPA), $4.37$ (SM).

2. **Ishidoshiro (2026) Audit & First Complete 24-Operator 2026 *Ab Initio* Dim-9 Table:**
   - Exact reproduction of `arXiv:2607.04932`: spreads $2.22$ ($m_{\beta\beta}$), $4.24$ ($3L^{(9)}$), $29.09$ ($6^{(9)}$), $108.07$ ($1L^{(9)}$); ratio spreads Ge/Xe $2.93, 2.47, 716.11, 2.49$ and Mo/Xe $1.22, 4.95, 202.58, 475.42$.
   - Complete 2026 *ab initio* dim-9 single-operator limits at $\mu=m_W=80$ GeV (corrected Scheme B PSFs, 2025–2026 limits; benchmark LECs from `arXiv:1806.02780` / `arXiv:2304.05415`: lattice $g_i^{\pi\pi}$, $g_1^{NN}=(1+3g_A^2)/4=1.4597$, $g_1^{\pi N}=g_{2..5}^{NN}=g_V^{\pi N}=0$, $g_6^{NN}=g_7^{NN}=1$):

| Dim-9 Family (24 ops) | $\Delta_{\mathrm{GO}}$ $|C(m_W)|_{\max}$ | $\Lambda(m_W)$ [TeV] | $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$ $|C(m_W)|_{\max}$ | $\Lambda(m_W)$ [TeV] | SM $|C(m_W)|_{\max}$ | IBM2 $|C(m_W)|_{\max}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| $C_{1L/R}^{(9)(\prime)}$ (4) | $7.719\times 10^{-7}$ | 4.11 | $5.722\times 10^{-7}$ | 4.36 | $7.501\times 10^{-7}$ | $1.343\times 10^{-6}$ |
| $C_{2L/R}^{(9)(\prime)}$ (4) | $4.546\times 10^{-8}$ | 7.23 | $4.091\times 10^{-8}$ | 7.39 | $7.480\times 10^{-8}$ | $7.545\times 10^{-8}$ |
| $C_{3L/R}^{(9)(\prime)}$ (4) | $1.630\times 10^{-7}$ | 5.60 | $1.467\times 10^{-7}$ | 5.72 | $2.683\times 10^{-7}$ | $2.706\times 10^{-7}$ |
| $C_{4L/R}^{(9)}$ (2) | $2.800\times 10^{-8}$ | 7.97 | $2.520\times 10^{-8}$ | 8.14 | $4.608\times 10^{-8}$ | $4.648\times 10^{-8}$ |
| $C_{5L/R}^{(9)}$ (2) | $8.260\times 10^{-9}$ | 10.18 | $7.434\times 10^{-9}$ | 10.39 | $1.359\times 10^{-8}$ | $1.371\times 10^{-8}$ |
| $C_{6,8}^{(9)(\prime)}$ (4) | $6.497\times 10^{-7}$ | 4.25 | $4.909\times 10^{-7}$ | 4.50 | $5.567\times 10^{-7}$ | $9.705\times 10^{-7}$ |
| $C_{7,9}^{(9)(\prime)}$ (4) | $1.236\times 10^{-6}$ | 3.74 | $9.341\times 10^{-7}$ | 3.95 | $1.059\times 10^{-6}$ | $1.847\times 10^{-6}$ |

3. **Theorem 2 — Short-Range Collinearity & Exact Minimax Blind-Spot Bounds:**
   - 4-isotope matrix $[\mathbf{M}_{\pi\pi,\mathrm{sd}},\mathbf{M}_{\mathrm{sd}}^{AP},\mathbf{M}_{F,\mathrm{sd}}]$ collinearity verified across all 6 NME sets: $\Delta_{\mathrm{GO}}$ ($0.52^\circ,1.47^\circ,1.97^\circ;\,\kappa=1107.9$), $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$ ($1.44^\circ,2.85^\circ,3.77^\circ;\,\kappa=132.1$), CDFT ($0.75^\circ,1.49^\circ,1.11^\circ;\,\kappa=227.9$), IBM2 ($0.85^\circ,4.88^\circ,4.40^\circ;\,\kappa=199.8$), QRPA ($1.95^\circ,4.65^\circ,6.54^\circ;\,\kappa=306.6$), SM ($1.21^\circ,1.93^\circ,1.24^\circ;\,\kappa=160.8$).
   - Closed-form 1D pair-determinant and 2D triple-determinant Chebyshev minimax formulas verified against `scipy.optimize.linprog` to $<10^{-10}$ relative error:
     - $\Delta_{\mathrm{GO}}$: $C_{1L/R}^{(9)}$ 1D $g_1^{\pi N*}=+1.2608$, weakening $56.4\times$ ($\Lambda_{\min}=1.83$ TeV); 2D Todd box $g^*=(+0.750,+0.730)$, weakening $114.4\times$ ($\Lambda_{\min}=1.59$ TeV; unbounded 2D $16{,}925\times$); $C_{2..5}^{(9)}$ weakening $59.3\times$ ($C_{5L/R}$ $\Lambda_{\min}=4.50$ TeV at $g_5^{NN*}/(4\pi)^2=-0.381$); $C_{6..9}^{(9)}$ weakening $44.4\times$ ($C_{6,8}$ $\Lambda_{\min}=1.99$ TeV at $(g_V^{\pi N}/g_6^{NN})^*=+0.7006$).
     - $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$: $C_{1L/R}^{(9)}$ 1D $g_1^{\pi N*}=+1.2402$, weakening $35.7\times$ ($\Lambda_{\min}=2.13$ TeV); 2D Todd box $g^*=(+0.745,+0.730)$, weakening $72.6\times$ ($\Lambda_{\min}=1.85$ TeV; unbounded 2D $2{,}724\times$); $C_{2..5}^{(9)}$ weakening $43.4\times$ ($C_{5L/R}$ $\Lambda_{\min}=4.89$ TeV at $g_5^{NN*}/(4\pi)^2=-0.318$); $C_{6..9}^{(9)}$ weakening $27.4\times$ ($C_{6,8}$ $\Lambda_{\min}=2.32$ TeV at $(g_V^{\pi N}/g_6^{NN})^*=+0.6784$).
     - $1\sigma$ NME overlap test: in $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$, all four isotopes simultaneously overlap on $g_1^{\pi N}\in[1.025,1.463]$ and $g_V^{\pi N}/g_6^{NN}\in[0.539,0.819]$.

4. **Matched 2026 *Ab Initio* Dim-5 ($m_{\beta\beta}$) + Same-Chirality Dim-9 Interference:**
   - NuFIT 6.0 (`arXiv:2410.05380`) IO band at $m_{\mathrm{lightest}}=0$: $[18.30,48.48]$ meV (best-fit), $[14.41,49.30]$ meV ($3\sigma$).
   - 2026 *ab initio* $(^{76}\mathrm{Ge},{}^{130}\mathrm{Te},{}^{136}\mathrm{Xe})$ separation angles & Chebyshev minimax $m_{\beta\beta}$ bounds (Kotila–Iachello $G^{0\nu}$; midpoint $M_\nu=[2.59,1.96,1.49]$):
     - $\Delta_{\mathrm{GO}}$ vs. $M_{\pi\pi,\mathrm{sd}}$: $\theta=8.19^\circ$; current $90.3\to 953.8$ meV ($10.6\times$; $[lo,hi]$ envelope $918.0\text{--}992.5$ meV); next-gen $15.2\to 127.3$ meV ($8.4\times$; $L_2$: $12.4\to 94.6$ meV; $[lo,hi]$ envelope $122.5\text{--}132.4$ meV).
     - $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$ vs. $M_{\pi\pi,\mathrm{sd}}$: $\theta=14.27^\circ$; current $90.3\to 666.0$ meV ($7.4\times$; $[lo,hi]$ $635.8\text{--}699.3$ meV); next-gen $15.2\to 88.0$ meV ($5.8\times$; $L_2$: $12.4\to 66.2$ meV; $[lo,hi]$ $84.0\text{--}92.4$ meV).
     - Phenomenological comparison ($M_\nu$ with contact vs. $M_{\pi\pi,\mathrm{sd}}$): CDFT $1.73^\circ$ ($58.1\times$/$46.3\times$), IBM2 $2.12^\circ$ ($30.7\times$/$25.2\times$), QRPA $4.77^\circ$ ($20.4\times$/$16.6\times$), SM $1.22^\circ$ ($69.6\times$/$69.4\times$).

## Sources

All sources below were retrieved and directly inspected:

- W. H. Furry, *On Transition Probabilities in Double Beta-Disintegration*, Phys. Rev. **56**, 1184 (1939), <https://doi.org/10.1103/PhysRev.56.1184> (bibliographic/abstract record retrieved via CrossRef DOI API; full text behind APS paywall).
- S. R. Elliott & P. Vogel, *Double Beta Decay*, Annu. Rev. Nucl. Part. Sci. **52**, 115 (2002), <https://arxiv.org/abs/hep-ph/0202264>.
- D. Štefánik, R. Dvornický, F. Šimkovic, & P. Vogel, *Reexamining the light neutrino exchange mechanism of the $0\nu\beta\beta$ decay with left- and right-handed leptonic and hadronic currents*, Phys. Rev. C **92**, 055502 (2015), <https://arxiv.org/abs/1506.07145>.
- M. Horoi & A. Neacsu, *Analysis of mechanisms that could contribute to neutrinoless double-beta decay*, Phys. Rev. D **98**, 035008 (2018), <https://arxiv.org/abs/1706.05391>.
- V. Cirigliano, W. Dekens, J. de Vries, M. L. Graesser, & E. Mereghetti, *Neutrinoless double beta decay in chiral effective field theory: lepton number violation at dimension seven*, JHEP **12** (2017) 082, <https://arxiv.org/abs/1708.09390>.
- V. Cirigliano, W. Dekens, J. de Vries, M. L. Graesser, & E. Mereghetti, *A neutrinoless double beta decay master formula from effective field theory*, JHEP **12** (2018) 097, <https://arxiv.org/abs/1806.02780>.
- L. Gráf, M. Lindner, & O. Scholer, *Unraveling the $0\nu\beta\beta$ decay mechanisms*, Phys. Rev. D **106**, 035022 (2022), <https://arxiv.org/abs/2204.10845>.
- O. Scholer, J. de Vries, & L. Gráf, *$\nu$DoBe — A Python tool for neutrinoless double beta decay*, JHEP **08** (2023) 043, <https://arxiv.org/abs/2304.05415> (and public repository <https://github.com/OScholer/nudobe>, files `src/EFT.py`, `src/PSFs.py`, `src/NMEs.py`, `src/RGE.py`, `src/constants.py`, `PSFs/PSFs_A.csv`, `PSFs/PSFs_B.csv`, `NMEs/{CDFT,IBM2,QRPA,SM}.csv`).
- A. Belley, T. Miyagi, S. R. Stroberg, & J. D. Holt, *Ab initio calculations of neutrinoless $\beta\beta$ decay refine neutrino mass limits*, <https://arxiv.org/abs/2307.15156> (2023); A. Belley et al., *Ab Initio Uncertainty Quantification of Neutrinoless Double-Beta Decay in $^{76}$Ge*, Phys. Rev. Lett. **132**, 182502 (2024), <https://arxiv.org/abs/2308.15634>.
- CUORE Collaboration (D. Q. Adams et al.), *Constraints on lepton number violation with the 2 tonne$\cdot$year CUORE dataset*, Science (2025), <https://arxiv.org/abs/2404.04453>.
- KamLAND-Zen Collaboration (S. Abe et al.), *Search for Majorana Neutrinos with the Complete KamLAND-Zen Dataset*, Phys. Rev. Lett. **135**, 262501 (2025), <https://arxiv.org/abs/2406.11438>.
- I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro, & T. Schwetz, *NuFIT-6.0: updated global analysis of three-flavor neutrino oscillations*, JHEP **12** (2024) 216, <https://arxiv.org/abs/2410.05380>.
- LEGEND Collaboration (N. Abgrall et al.), *First Results on the Search for Lepton Number Violating Neutrinoless Double-$\beta$ Decay with the LEGEND-200 Experiment*, Phys. Rev. Lett. **136**, 022701 (2025), <https://arxiv.org/abs/2505.10440>.
- A. Giuliani, *Neutrinoless Double Beta Decay*, Physics and the Cosmos **1**(1), 6 (2026), <https://arxiv.org/abs/2604.13696>.
- A. Todd, T. Shickele, A. Belley, L. Jokiniemi, & J. D. Holt, *Ab initio short-range nuclear matrix elements for neutrinoless double-beta decay*, Phys. Rev. Lett. **137**, 092501 (2026), <https://arxiv.org/abs/2604.22727>.
- T. Shickele, L. Jokiniemi, A. Belley, & J. D. Holt, *Global limits on Majorana neutrino masses from ab initio nuclear theory*, Phys. Rev. D **114**, 013007 (2026), <https://arxiv.org/abs/2606.09288>.
- K. Ishidoshiro, *Beyond Half-Life Limits: Robust Operator-Level Interpretation of Multi-Isotope Neutrinoless Double-Beta Decay*, <https://arxiv.org/abs/2607.04932> (2026).
- J. de Vries, E. Mereghetti, O. el Morabit, & S. Sandner, *Radiative corrections to double-$\beta$ decay in heavy-nucleus effective field theory*, <https://arxiv.org/abs/2610.28742> (2026).
- L. Coraggio, J. de Vries, H. Hergert, E. Mereghetti, & S. Pastore, *Effective field theory of neutrinoless double beta decay*, <https://arxiv.org/abs/2612.04528> (2026).

## Comparison with known results

- **Relative to Cirigliano et al. (`arXiv:1806.02780`) and Gráf–Lindner–Scholer (`arXiv:2204.10845`):** Those works derived the 32-operator LO LEFT Master Formula and studied single-operator bounds and pairwise isotope/spectral discrimination, but did not establish the exact double-differential 4-square helicity–chirality factorization, the exact $S$-wave sum rule $G_{04}^{\mathrm{EFT}}+\tfrac{1}{2}G_{09}^{\mathrm{EFT}}=2G_{01}$, the exact rank-4 nullspace characterization, or the closed-form NME- and LEC-independent Schur-complement interference floors ($\eta_R,\eta_{RM},\eta_{\mathrm{SMEFT7}},\eta_E^{\mathrm{all32}},\eta_M^{\mathrm{all32}}$) and 2-isotope 32-operator closure of the null mode. In addition, Table 4 of `arXiv:1806.02780` used 2018 experimental limits and phenomenological SM NMEs ($\Lambda_{5L/R}^{(9)}(m_W)>8.0$ TeV), whereas we update all 24 dim-9 LEFT operators with 2025–2026 limits and converged 2026 *ab initio* NMEs ($\Lambda_{5L/R}^{(9)}(m_W)>10.18\text{--}10.39$ TeV).
- **Relative to `nuDoBe` (`arXiv:2304.05415`):** We identify and provide a one-line exact fix ($G_{04}^{\mathrm{EFT}}=2G_{01}-\tfrac{1}{2}G_{09}^{\mathrm{EFT}}$) for a previously unreported bug in `nuDoBe`'s Scheme B phase-space table (`PSFs_B.csv` / `PSFs.py`), which misuses Štefánik et al.'s $p_{1/2}$-wave $g_{04}$ and thereby distorts $(G_{01}-G_{04})$ by $2.4\text{--}4.1\times$ in heavy isotopes and inverts its sign in $^{150}$Nd ($G_{04}/G_{01}=1.0306>1$).
- **Relative to Ishidoshiro (`arXiv:2607.04932`):** We reproduce every reported benchmark and ratio spread and refute the interpretation of $6^{(9)}$ ($29.09\times/716.11\times$) and $1L^{(9)}$ ($108.07\times/475.42\times$) as intrinsic dim-9 instability classes, proving both arise from `nuDoBe`'s `unknown_LECs=False` default triggering single-isotope accidental cancellations ($97.76\%$ in QRPA $^{136}$Xe; $93.10\%$ in IBM2 $^{100}$Mo).
- **Relative to Todd et al. (`arXiv:2604.22727`, PRL 137, 092501, 2026) and Shickele et al. (`arXiv:2606.09288`, PRD 114, 013007, 2026):** Todd et al. computed converged *ab initio* short-range NMEs and applied them only to a single heavy sterile neutrino ($C_{1L}^{(9)}$), plotting an empirical LEC uncertainty band without a minimax or multi-operator analysis; Shickele et al. derived global *ab initio* bounds exclusively for pure light-Majorana exchange ($m_{\beta\beta}<77\text{--}132$ meV, next-gen $7.4\text{--}13.1$ meV) without nonstandard interference. We extend both papers by (i) delivering the complete 24-operator *ab initio* dim-9 exclusion table at $\mu=2$ GeV and $\mu=m_W$, (ii) proving the near-rank-1 collapse ($\kappa=1107.9$ in $\Delta_{\mathrm{GO}}$) and exact 4-isotope Chebyshev minimax LEC blind-spot bounds (showing $1\sigma$ simultaneous 4-isotope overlap in $\mathrm{N}^3\mathrm{LO}_{\mathrm{LNL}}$), and (iii) combining both 2026 *ab initio* datasets to obtain the first matched multi-isotope $m_{\beta\beta}$ bounds under simultaneous dim-5 + same-chirality dim-9 destructive interference, proving both a $4\text{--}12\times$ stronger separation angle than phenomenology and the persistence of an inverted-ordering hiding loophole at $88\text{--}127$ meV for next-generation ton-scale experiments.
- **Earlier Physics Commons submissions:** Verified via the GitHub Issues API (`OpenRSI-Foundation/physics-commons`, queries `"[PC-157]"`, `"PC-157"`, and `"PC-000157"` in title) that zero prior solution submissions or challenges exist for PC-000157 (the lone lexical match `#7858` is for PC-141).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-094 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
