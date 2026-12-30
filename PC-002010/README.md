# PC-2010: Exponential versus power-law in-medium suppression of the U(1)_A-breaking instanton interaction

## Result

We establish the operator renormalization, matching-prescription dependence, high-scale two-loop dilute-instanton-gas (DIGA) asymptotics, exponential-versus-power-law switching scales, intermediate-density constraints, and continuum-lattice-anchored thermal crossover benchmark for the matched colour-singlet six-quark Kobayashi–Maskawa–'t Hooft (KMT) Wilson coefficient $K_S(T,\mu_q;\mu_R)$ of
$$\Delta \mathcal{L}_{\rm eff}^{(6)} = K_S(T,\mu_q;\mu_R)\,\mathcal{O}_S(\mu_R) + K_T(T,\mu_q;\mu_R)\,\mathcal{O}_T(\mu_R) + \text{h.c.}, \qquad \mathcal{O}_S \equiv \det_{i,j}\!\big[(\bar q_R)_i (q_L)_j\big]$$
in $N_c = 3$, $N_f = 3$ QCD at fixed $\overline{\mathrm{MS}}$ renormalization scale $\mu_R = 2\text{ GeV}$ ($\Lambda_{\overline{\mathrm{MS}}}^{(3)} = 332\text{ MeV}$, $\alpha_s(2\text{ GeV}) = 0.293608$).

1. **Closed two-operator basis and one-loop QCD anomalous dimension matrix $\Gamma^{(0)}$:** By Schur–Weyl duality on $\mathrm{Sym}^3(\bar{\mathbf{3}}_c \otimes \mathbf{2}_L) = (\overline{\mathbf{10}}_c, j=\frac{3}{2}) \oplus (\mathbf{8}_c, j=\frac{1}{2})$, the $SU(3)_L\times SU(3)_R$-invariant, $U(1)_A$-violating, colour-singlet, Lorentz-scalar dimension-9 basis is strictly two-dimensional, spanned by $\mathcal{O}_S$ and $\mathcal{O}_T = \frac{1}{6}\epsilon_{i_1 i_2 i_3}\epsilon_{j_1 j_2 j_3}(\bar q_{R,i_1} q_{L,j_1})(\bar q_{R,i_2}\sigma_{\mu\nu} q_{L,j_2})(\bar q_{R,i_3}\sigma^{\mu\nu} q_{L,j_3})$ ($\sigma_{\mu\nu}=\frac{i}{2}[\gamma_\mu,\gamma_\nu]$). Closed-form $SU(3)$ Weingarten matching gives $\vec c_{\rm inst} = (\frac{7}{240}, -\frac{1}{320})$ and $\mathcal{C}_{3,3}^{(S)} = (2\pi)^6\frac{7}{240} = \frac{28\pi^6}{15} \approx 1794.5932$. Computing all 15 one-loop gluon-exchange diagrams in general $R_\xi$ gauge yields the gauge-invariant anomalous dimension matrix ($\mu\frac{d\vec K}{d\mu} = \Gamma^{(0)T}\frac{\alpha_s}{4\pi}\vec K$)
   $$\Gamma^{(0)}_{N_f=3,\rm KMT}(N_c) = \begin{pmatrix} -9N_c - 18 + \frac{9}{N_c} & \frac{3}{2} + \frac{3}{N_c} \\ -24 + \frac{48}{N_c} & -N_c - 14 + \frac{9}{N_c} \end{pmatrix} \xrightarrow{N_c=3} \begin{pmatrix} -42 & \frac{5}{2} \\ -8 & -14 \end{pmatrix}.$$
   Inter-bilinear colour-swap exchange shifts $\Gamma^{(0)}_{11}$ from the naive $3\gamma_m^{(0)} = -24$ to $-42$ (an $\mathcal{O}(N_c^0)$ enhancement of $-6$ per antisymmetric flavour pair). Its eigenvalues $\lambda_\pm = -28 \pm 4\sqrt{11} \approx (-14.733501, -41.266499)$ give RG exponents $p_\mp = \frac{14 \pm 2\sqrt{11}}{9} \approx (2.292583, 0.818528)$, onto which $99.534\%$ of the instanton vertex projects:
   $$U_{S\leftarrow\rm inst}(\mu_R,\mu_m) = \left(\frac{1}{2} + \frac{23}{14\sqrt{11}}\right) r^{p_-} + \left(\frac{1}{2} - \frac{23}{14\sqrt{11}}\right) r^{p_+}, \qquad r = \frac{\alpha_s(\mu_R)}{\alpha_s(\mu_m)}.$$
   At fixed $\mu_R$, this fixes the asymptotic high-scale logarithmic exponent to
   $$K_S(T,\mu_q;\mu_R) \propto \Lambda^9\,\mathcal{M}^{-14}\!\left[\ln(\mathcal{M}/\Lambda)\right]^{p_{\rm log}}, \qquad p_{\rm log} = 2N_c - \frac{\beta_1}{2\beta_0} + p_- = 4 + \frac{2\sqrt{11}}{9} \approx 4.737028$$
   (versus naive one-loop $6$, two-loop $\beta_1$-only $22/9\approx 2.4444$, and naive $3\gamma_m$ $34/9\approx 3.7778$), where $\mathcal{M} = \pi T$ or $\mu_q$.

2. **Quantitative matching-prescription dependence at finite $T$ and $\mu_q$:** While both prescriptions share the universal $T^{-14}$, $\mu_q^{-14}$ power laws and $p_{\rm log} = 4 + 2\sqrt{11}/9$, the relative normalization depends sharply on how the six external quark legs are matched:
   - *Prescription I (on-shell / zero virtuality $\tilde p^2 = (\omega+i\mu_q)^2+\vec p^2 = 0$, including the $T=0$ Fermi surface $p_4=0, |\vec p|=\mu_q$):* $\mathcal{F}\equiv 1$. The dimensionless one-loop integrals are $I_{\rm on}^{(K)} = \int_0^\infty d\lambda\,\lambda^{13} e^{-3\lambda^2 - 12 A_{\rm BN}(\lambda)} = 0.29003913$ ($\lambda_{\rm peak}=1.5189$) and $I_{\mu,\rm on}^{(K)} = \frac{40}{243} = 0.16460905$ ($y_{\rm peak}=\sqrt{13/6}=1.4720$). The non-Debye $-12A_{\rm BN}(\lambda)$ term enhances $K_S$ by $+76.20\%$, giving $K_S(T,0)/K_S(0,\pi T) \to 1.7620$. Using Boccaletti–Nógrádi $A_{\rm BN}$ over Gross–Pisarski–Yaffe (GPY) $A_{\rm GPY}$ shifts $K_S$ by $+7.38\%$, while correcting $c_2^{\rm PV}\to c_2^{\overline{\rm MS}}$ shifts it by $-8.69\%$ (net $-1.95\%$).
   - *Prescription II (minimal-momentum Euclidean off-shell matching, $\vec p = \vec 0$):* At $T>0,\mu_q=0$ ($\omega_0 = \pi T$), the amputated Harrington–Shepard caloron zero-mode form factor $\mathcal{F}_T(\lambda)$ decreases monotonically from $1$ with analytical asymptote $\lim_{\lambda\to\infty}\lambda\mathcal{F}_T(\lambda) = c_\infty = 1.22267619$, yielding $I_{\rm Mat}^{(K)} = 0.01330306$ ($\lambda_{\rm peak} = 1.3315$) — a **$21.802\times$ suppression** relative to Prescription I (and $2.125\times$ larger than naive vacuum form-factor matching). At $T=0,\mu_q>0$ ($p_4=0,\vec p=\vec 0$), we prove the closed-form identity
     $$\mathcal{F}_\mu(y) = 2z^2\big[I_0(z)K_0(z) - I_1(z)K_1(z)\big] + 2I_1(z)K_1(z), \qquad z = \frac{\rho\mu_q}{2},$$
     which exceeds $1$ on $0 < y < 2.4315$ (peaking at $1.134869$ for $y=1.1431$, with asymptote $3/y$), giving $I_{\mu,\rm off}^{(K)} = 0.31637335$ — a **$1.9220\times$ enhancement** over Prescription I. Switching from Prescription I to II swings $K_S(T,0)/K_S(0,\pi T)$ by **$41.90\times$** (from $1.7620$ to $0.04205$) and shifts the equal-magnitude contour $K_S(T,0)=K_S(0,\mu_{\rm eq})$ from $\mu_{\rm eq}/T \approx 3.01$ ($0.959\,\pi$) to $\approx 4.00$ ($1.27\,\pi$).

3. **Two-loop RG-invariant DIGA magnitudes and domain of validity:** Evaluating the $\mathcal{O}(\alpha_s^2)$-scale-invariant two-loop DIGA + one-loop operator-RG expression at $\mu_R = 2\text{ GeV}$ (Prescription I, $\mu_m = \kappa\sqrt{(\pi T)^2+\mu_q^2}$, $\kappa\in[0.5,2.0]$):
   - At $\mu_q = 0$: $K_S = 3.047\times 10^{-2}\text{ GeV}^{-5}$ ($T=0.50\text{ GeV}$, spread $2.38\times$, $\alpha_s(\rho_*^{-1})=0.423$), $3.103\times 10^{-4}\text{ GeV}^{-5}$ ($0.75\text{ GeV}$, spread $1.80\times$, $\alpha_s=0.324$), $1.034\times 10^{-5}\text{ GeV}^{-5}$ ($1.00\text{ GeV}$, spread $1.59\times$, $\alpha_s=0.280$), $1.285\times 10^{-11}\text{ GeV}^{-5}$ ($3.00\text{ GeV}$, spread $1.26\times$), $2.398\times 10^{-18}\text{ GeV}^{-5}$ ($10.0\text{ GeV}$, where $\alpha_{\rm eff} = -\partial\ln K_S/\partial\ln T = 13.03$ is still $0.97$ below $14$ because $p_{\rm log}=4.737$).
   - At $T = 0$: $K_S = 3.069\times 10^{-2}\text{ GeV}^{-5}$ ($\mu_q=1.50\text{ GeV}$, spread $2.23\times$, $\alpha_s=0.426$), $1.240\times 10^{-3}\text{ GeV}^{-5}$ ($2.00\text{ GeV}$, spread $1.87\times$, $\alpha_s=0.349$), $1.073\times 10^{-5}\text{ GeV}^{-5}$ ($3.00\text{ GeV}$, spread $1.56\times$, $\alpha_s=0.281$), $3.561\times 10^{-12}\text{ GeV}^{-5}$ ($10.0\text{ GeV}$, $\beta_{\rm eff} = 12.71$).
   - Physical current strange mass $m_s(2\text{ GeV})=93.6\text{ MeV}$ (massive Debye screening + Dunne–Hur–Lee–Min determinant) gives only $-5.2\%$ at $T=0.25\text{ GeV}$ / $\mu_q=0.75\text{ GeV}$ and $<0.5\%$ by $T=1\text{ GeV}$ / $\mu_q=3\text{ GeV}$.
   - Requiring weak coupling at the dominant instanton size ($\alpha_s(\rho_*^{-1})\le 0.35$ and factor-2 scale spread $<2\times$) places perturbative DIGA validity at **$T \gtrsim 0.66\text{ GeV}$** ($\mu_q=0$) and **$\mu_q \gtrsim 2.0\text{ GeV}$** ($\mu_B \gtrsim 6.0\text{ GeV}$, $T=0$).

4. **Exponential-versus-power-law switching theorem and intermediate real density:**
   - Because $K_S$ carries $\rho^9$ over the reduced instanton density $n_1$ and $\rho^6$ over $\chi_{\rm top}$, its DIGA saddle point is **$1.351\times$ larger** than $\chi_{\rm top}$ and **$1.776\times$ larger** than $n_1$ at finite $T$ ($1.363\times$ and $1.803\times$ at $T=0,\mu_q>0$). For vacuum mean radius $\bar\rho_0 = 0.33\text{ fm}$ ($0.30\text{ fm}$), the geometric switching scale ($\rho_*^{(K)} = \bar\rho_0$) lies at $T_{\rm switch}^{(K)} = 289.1\text{ MeV}$ ($318.0\text{ MeV}$) vs $214.0\text{ MeV}$ for $\chi_{\rm top}$ and $162.8\text{ MeV}$ for $n_1$, and at $\mu_{q,\rm switch}^{(K)} = 880.2\text{ MeV}$ ($968.2\text{ MeV}$) at $T=0$.
   - Crucially, the $\rho^9$ weight has **two opposite effects**: in the IR-regulated low-$T/\mu_q$ regime it raises $\langle\rho\rangle_{\rm vac}$ and accelerates initial fractional drop (in Pisarski–Rennecke's Appendix I model, lowering the $10\%$-survival scale by $31\%$ from $T_{10\%}^{(n)}=245.5\text{ MeV}$, $\mu_{10\%}^{(n)}=738.4\text{ MeV}$ to $T_{10\%}^{(K)}=170.2\text{ MeV}$, $\mu_{10\%}^{(K)}=512.3\text{ MeV}$), while in the high-$T/\mu_q$ regime it **delays** the onset of asymptotic power-law DIGA by $1.78\times$.
   - Comparing four canonical IR regulators calibrated to $\langle\rho\rangle_K(0)=0.33\text{ fm}$: fixed-$\rho$ exponential ($\alpha_{\rm eff}\propto T^2$) tracks smooth distributions below $T\approx 200\text{ MeV}$ but collapses unphysically above $T\approx 300\text{ MeV}$ ($\alpha_{\rm eff}=14.0$ at $0.30\text{ GeV}$, $40.1$ at $0.50\text{ GeV}$); size-integrated distributions transition to DIGA power-law scaling ($K_{\rm IR}/K_{\rm DIGA}=50\%/90\%$) at $T=273/342\text{ MeV}$ (sharp cutoff), $430/717\text{ MeV}$ (ILM $\rho^4$ repulsion), and $912/2389\text{ MeV}$ (Gaussian IR screening), and at $\mu_q = 832/1046\text{ MeV}$, $1310/2189\text{ MeV}$, $2781/7286\text{ MeV}$ at $T=0$.
   - At $T=0$ and intermediate real density: the **Silver Blaze theorem** enforces $K_S(0,\mu_q;\mu_R) \equiv K_S(0,0;\mu_R)$ for $0 \le \mu_q < \mu_q^{\rm onset} = (M_N - B_{\rm nuc})/3 \approx 308\text{ MeV}$, ruling out naive Gaussian $\exp(-3\bar\rho_0^2\mu_q^2)$ (which erroneously drops by $48.2\%$–$54.9\%$ before nuclear matter even forms). Between $\mu_q^{\rm onset}\approx 308\text{ MeV}$ and the dynamical strange constituent-mass threshold $M_s^*\sim 450\text{--}550\text{ MeV}$, absence of a strange Fermi sea reduces Debye screening by $33\%$ ($2\rho^2\mu_q^2$ vs $3\rho^2\mu_q^2$), enhancing $K_S$ by $1.41\times\text{--}2.01\times$ (fixed-$\rho$) or up to $(3/2)^7 = 17.09\times$ (1-loop DIGA at $M_s^*=500\text{ MeV}$).

5. **Continuum-lattice-anchored bridge across $T = 290\text{--}3000\text{ MeV}$ and audit of published literature:**
   - Using the normalization-canceling instanton-moment identity
     $$K_S^{\rm bridge}(T;\mu_R) = \frac{14\pi^6}{15}\frac{\chi_{\rm top}^{\rm lat}(T)}{m_u(\mu_R)m_d(\mu_R)m_s(\mu_R)}\langle\rho^6\rangle_\chi(T)\,\mathcal{R}_{\rm RG}(T;\mu_R) = K_{\rm lat}(T)\,K_S^{\rm DIGA}(T;\mu_R)$$
     — where $\mathcal{R}_{\rm RG} \sim r^{p_- + 4/3} = r^{(26+2\sqrt{11})/9} = r^{3.6259}$ (the quark-mass RG factor $r^{-4/3}$ in $\chi_{\rm top}$ *adds* to $p_-$, rather than canceling) and $\langle\rho^6\rangle_\chi \ge \langle\rho^2\rangle_\chi^3$ by Hölder's inequality (saturated within $1.88\text{--}1.96\times$ by DIGA) — anchored to continuum BMWc Supplementary Table S7 (`arXiv:1606.07494`), we find $K_{\rm lat}(T) \approx 5.85\text{--}6.40$ across $T = 290\text{--}1000\text{ MeV}$ (reproducing BMWc's $K(500\text{ MeV})=6.1(1.1)(0.7)$ at $5.97$). This yields $K_S^{\rm bridge}(T;2\text{ GeV})$ falling monotonically from $42.03\text{ GeV}^{-5}$ ($290\text{ MeV}$, $\sim 18\times$ below the vacuum NJL/ILM scale $|K_{\rm HK}|=740.6\text{ GeV}^{-5}$, $K_{\rm ILM}=694.1\text{ GeV}^{-5}$) through $0.1819\text{ GeV}^{-5}$ ($500\text{ MeV}$) and $6.421\times 10^{-5}\text{ GeV}^{-5}$ ($1000\text{ MeV}$) to $4.978\times 10^{-11}\text{ GeV}^{-5}$ ($3000\text{ MeV}$), with local exponent $\alpha_{\rm bridge}$ rising smoothly from $9.32$ ($290\text{--}350\text{ MeV}$) to $11.90$ ($860\text{--}1000\text{ MeV}$) and $13.36$ ($2500\text{--}3000\text{ MeV}$). Below $T \approx 250\text{ MeV}$, lattice chiral-response measurements (`arXiv:2611.09150`) and mesonic FRG (`arXiv:2311.02186`) indicate non-monotonic crossover behavior before steep high-$T$ suppression sets in around $T\sim 250\text{--}320\text{ MeV}$.
   - We identify and quantify three concrete discrepancies in the listed progress literature: (i) Fejős & Patkós (`arXiv:2311.02186`, Sec. IV.B, Eq. (11) and footnote 2) impose $a(T)\propto T^{-5}$ ($|Q|=1$) and $b(T)\propto T^{-14}$ ($|Q|=2$) above $T_c$, omitting the quark zero-mode factors $\rho^{3N_f Q} = \rho^{9Q}$ and overestimating the matched UV couplings by $38.4\times$ ($1.48\times 10^3\times$) at $1.5\,T_c$ and $512\times$ ($2.62\times 10^5\times$) at $2\,T_c$; (ii) `arXiv:2112.14903`, Sec. IV.C, Eq. (23) uses the $N_f=2$ screening coefficient $8/3$ instead of $N_f=3$ coefficient $3$; (iii) Pisarski & Rennecke (`arXiv:1910.14052`, App. C Eq. (C7) and App. G Eqs. (G10)–(G11)) drop a factor of $1/2$ in $\varphi_R\varphi_R^\dagger = \frac{1}{2}\mathbb{P}_R$ when using normalized $\varphi_R^\dagger\varphi_R=1$, inflating $\kappa_{1,\rm LO}$ by $2^{N_f}=8$ (and $\kappa_2$ by $2^{2N_f}=64$).

## Claim

partial result

## Which open part

PC-2010 asks to determine the $(T,\mu_q)$ dependence of the matched three-flavour six-quark KMT coefficient $K_S(T,\mu_q;\mu_R)$ at a stated renormalization scale and fixed matching prescription, establish its magnitude and trend near the thermal chiral crossover and at intermediate real density, and determine where the high-scale dilute-instanton-gas ($T^{-14}$ or $\mu_q^{-14}$ up to logarithms) estimate describes it.

This submission resolves the following previously open parts:
- **Fixed-scale operator renormalization and matching prescription definition:** Complete one-loop QCD anomalous dimension matrix $\Gamma^{(0)}$ of the two-operator six-quark KMT basis, one-loop-matched asymptotic logarithmic exponent $p_{\rm log} = 4 + 2\sqrt{11}/9$, and quantitative evaluation of on-shell versus minimal-momentum Euclidean matching at finite $T$ and $\mu_q$ (including the closed-form zero-momentum finite-$\mu_q$ form factor $\mathcal{F}_\mu(y)$).
- **Controlled high-$(T,\mu_q)$ evaluation and onset boundaries:** Two-loop RG-invariant + operator-RG evaluation of $K_S(T,\mu_q;2\text{ GeV})$ across the $(T,\mu_q)$ plane with Boccaletti–Nógrádi $\overline{\mathrm{MS}}$ corrections and physical strange-quark mass, proving where perturbative DIGA applies ($T\gtrsim 0.66\text{ GeV}$, $\mu_q \gtrsim 2.0\text{ GeV}$), quantifying the $1.35\times\text{--}1.78\times$ onset delay of $K_S$ relative to $\chi_{\rm top}$ and $n_1$, and establishing the exponential-to-power-law switching theorem across canonical IR regulators.
- **Rigorous constraints at intermediate real density and lattice-anchored thermal bridge:** $T=0$ Silver Blaze plateau ($\mu_q < 308\text{ MeV}$), strange constituent-mass screening threshold ($M_s^*\sim 450\text{--}550\text{ MeV}$), normalization-canceling lattice-to-KMT bridge across $T=290\text{--}3000\text{ MeV}$ (confronting vacuum NJL/ILM scales and auditing `arXiv:2311.02186` and `arXiv:1910.14052`).

What remains genuinely open (hence the claim is strictly `partial result`):
- **Nonperturbative determination at intermediate real density ($\mu_q \in [308, 1500]\text{ MeV}$, $T\lesssim 150\text{ MeV}$):** Sign-problem-free lattice QCD is unavailable here, and because $\alpha_s(\rho_*^{-1}) > 0.45$ and instanton interactions / diquark pairing / strange-mass melting are nonperturbative, no controlled QCD curve exists between the Silver Blaze boundary and weak-coupling DIGA ($\mu_q \gtrsim 2\text{ GeV}$).
- **Direct lattice extraction of $K_S$ inside the strongly coupled thermal crossover ($T \in [120, 260]\text{ MeV}$):** Our lattice-to-KMT bridge relies on the dilute-instanton proportionality $K_S \propto \chi_{\rm top}\langle\rho^6\rangle_\chi$, which becomes reliable only once topological fluctuations dilute above $T\sim 250\text{--}300\text{ MeV}$; below $250\text{ MeV}$ a direct lattice calculation of six-quark anomalous correlators (or QCD-FRG with dynamical gluons and quarks) is still needed.
- **Complete two-loop finite-$(T,\mu_q)$ instanton perturbation theory:** Explaining the persistent lattice-to-DIGA normalization factor $K_{\rm lat} \approx 6$ at $T = 300\text{--}1000\text{ MeV}$ perturbatively requires a full two-loop thermal/dense instanton calculation (including $\mathcal{O}(\alpha_s)$ matching of the six-quark vertex and thermal determinant), which remains uncomputed.

## Derivation

### 1. Two-Operator Basis, $SU(3)$ Weingarten Matching, and One-Loop Anomalous Dimension Matrix

For $N_c = 3$, $N_f = 3$, consider local dimension-9, $SU(3)_L \times SU(3)_R$-invariant, $U(1)_A$-violating, colour-singlet, Lorentz-scalar operators of chirality $(\bar q_R)^3 (q_L)^3$. Because flavour indices are contracted with $\epsilon^{i_1 i_2 i_3}\epsilon^{j_1 j_2 j_3}$, Grassmann anticommutation forces the three $\bar q_R$ legs (and independently the three $q_L$ legs) to be totally **symmetric** under joint exchange of colour and Weyl-spinor indices. Each $\bar q_R$ transforms in $V = \bar{\mathbf{3}}_c \otimes \mathbf{2}_L$ ($\dim V = 6$), so the symmetric cube decomposes by Schur–Weyl duality as
$$\mathrm{Sym}^3(\bar{\mathbf{3}}_c \otimes \mathbf{2}_L) = \big(\mathrm{Sym}^3\bar{\mathbf{3}}_c \otimes \mathrm{Sym}^3\mathbf{2}_L\big) \oplus \big(\mathbb{S}_{(2,1)}\bar{\mathbf{3}}_c \otimes \mathbb{S}_{(2,1)}\mathbf{2}_L\big) = \big(\overline{\mathbf{10}}_c, j=\tfrac{3}{2}\big) \oplus \big(\mathbf{8}_c, j=\tfrac{1}{2}\big),$$
with dimensions $10\cdot 4 + 8\cdot 2 = 56 = \binom{6+3-1}{3}$. Pairing with the conjugate representation $(\mathbf{10}_c, j=\tfrac{3}{2}) \oplus (\mathbf{8}_c, j=\tfrac{1}{2})$ of $(q_L)^3$ yields by Schur's lemma **strictly two** colour-singlet, Lorentz-scalar invariants:
$$\mathcal{O}_S = \det_{i,j}\!\big[(\bar q_R)_i (q_L)_j\big] = \frac{1}{6}\epsilon_{i_1 i_2 i_3}\epsilon_{j_1 j_2 j_3} (\bar q_{R,i_1} q_{L,j_1})(\bar q_{R,i_2} q_{L,j_2})(\bar q_{R,i_3} q_{L,j_3}),$$
$$\mathcal{O}_T = \frac{1}{6}\epsilon_{i_1 i_2 i_3}\epsilon_{j_1 j_2 j_3} (\bar q_{R,i_1} q_{L,j_1})(\bar q_{R,i_2}\sigma_{\mu\nu} q_{L,j_2})(\bar q_{R,i_3}\sigma^{\mu\nu} q_{L,j_3}), \qquad \sigma_{\mu\nu} = \frac{i}{2}[\gamma_\mu,\gamma_\nu].$$
The orthogonal Schur–Weyl basis is $\mathcal{O}_{10} = \frac{1}{2}\mathcal{O}_S + \frac{1}{8}\mathcal{O}_T$, $\mathcal{O}_8 = \frac{1}{2}\mathcal{O}_S - \frac{1}{8}\mathcal{O}_T$. Every colour-octet contraction closes linearly onto $\{\mathcal{O}_S,\mathcal{O}_T\}$; e.g. for $N_c=3$,
$$\mathcal{O}_{\rm oct} \equiv \frac{1}{6}\epsilon_{i_1 i_2 i_3}\epsilon_{j_1 j_2 j_3}(\bar q_{R,i_1} T^a q_{L,j_1})(\bar q_{R,i_2} T^a q_{L,j_2})(\bar q_{R,i_3} q_{L,j_3}) = \frac{1}{12}\mathcal{O}_S + \frac{1}{16}\mathcal{O}_T.$$

Integrating the single-instanton $SU(2)$-embedded zero-mode projector $P_{c\alpha;d\beta} = \epsilon_{c\alpha}\epsilon_{d\beta}$ ($c,d\in\{1,2\}$) over the $SU(3)$ colour orientation $U$ with the $k=3$ Weingarten weights $\mathrm{Wg}(1^3) = \frac{7}{120}$, $\mathrm{Wg}(2,1) = -\frac{1}{40}$, $\mathrm{Wg}(3) = \frac{1}{60}$ reproduces Schäfer & Shuryak (`hep-ph/9610451`, Sec. IV.F) and Schäfer (`hep-ph/0201189`, Eq. (4)):
$$\vec c_{\rm inst} = \left(\frac{7}{240},\; -\frac{1}{320}\right) \text{ in } \{\mathcal{O}_S,\mathcal{O}_T\}, \qquad \mathcal{C}_{3,3}^{(S)} = (2\pi)^6\frac{7}{240} = \frac{28\pi^6}{15} \approx 1794.5932.$$
(In `arXiv:1910.14052`, App. C Eq. (C7) defines $\varphi_R^{\alpha c} = \frac{1}{\sqrt{2}}(0,\epsilon)^T$ so $\varphi_R^\dagger\varphi_R=1$ and $\nu=\sqrt{2}/\pi$, but App. G Eqs. (G10)–(G11) write $\varphi_R^{\alpha a}(\varphi_R^\dagger)^{a\beta} = \mathbb{P}_R^{\alpha\beta}$ instead of $\frac{1}{2}\mathbb{P}_R^{\alpha\beta}$, introducing an extraneous factor $2^{N_f}=8$ in $\kappa_{1,\rm LO}$ [Eq. (G7)] and $2^{2N_f}=64$ in $\kappa_2$ [Eq. (G25)].)

To obtain the one-loop QCD anomalous dimension matrix $\Gamma^{(0)}$ in $D=4-2\epsilon$ dimensions with general covariant gauge parameter $\xi$ (propagator $D_{\mu\nu}(k) = \frac{-i}{k^2}[g_{\mu\nu} - (1-\xi)k_\mu k_\nu / k^2]$), we evaluate the UV pole of all $\binom{6}{2} = 15$ one-loop gluon-exchange diagrams (9 $\bar q$–$q$, 3 $q$–$q$, and 3 $\bar q$–$\bar q$ pairs) plus the six external leg wave-function counterterms ($-3 C_F \xi$). The UV-divergent Lorentz kernel of any exchange is governed by $A_{\alpha\beta\mu\nu}(\xi) = \frac{1}{4}\eta_{\alpha\beta}\eta_{\mu\nu} - \frac{1-\xi}{24}(\eta_{\alpha\beta}\eta_{\mu\nu} + \eta_{\alpha\mu}\eta_{\beta\nu} + \eta_{\alpha\nu}\eta_{\beta\mu})$. Contracting the full colour tensors $T^a \otimes T^a$ and chiral Dirac blocks onto the symmetrized 12-index basis tensors yields $\partial_\xi \Gamma^{(0)} = 0$ identically (verified numerically for $\xi \in \{0, 1, 2.5, -1.7\}$ to $<10^{-12}$) and closed-form general-$N_c$ matrix:
$$\Gamma^{(0)}_{N_f=3,\rm KMT}(N_c) = \begin{pmatrix} -9N_c - 18 + \frac{9}{N_c} & \frac{3}{2} + \frac{3}{N_c} \\ -24 + \frac{48}{N_c} & -N_c - 14 + \frac{9}{N_c} \end{pmatrix}, \qquad \Gamma^{(0)}(N_c=3) = \begin{pmatrix} -42 & \frac{5}{2} \\ -8 & -14 \end{pmatrix}.$$
In the orthogonal Schur–Weyl basis $\{\mathcal{O}_{10}, \mathcal{O}_8\}$, $\Gamma^{(0)}_{\rm SW} = \begin{pmatrix} -24 & -20 \\ -8 & -32 \end{pmatrix}$. As an independent cross-check, running the identical 1-loop engine on the four-quark $\Delta S=2$ $Q_{1,2}^{\rm SLL}$ basis reproduces Buras, Misiak & Urban (`hep-ph/0005183`, Eq. (2.18)) to $<10^{-12}$ for $N_c = 3, 4, 5$.

The physical origin of the large diagonal shift $\Gamma^{(0)}_{11} = -42$ compared to naive $3\gamma_m^{(0)} = -18 C_F = -24$ is the colour-swap term $-\frac{1}{2N_c}\delta_{ab}\delta_{cd} + \frac{1}{2}\delta_{ad}\delta_{cb}$ in $T^a_{ab}T^a_{cd}$: in an antisymmetric flavour determinant, inter-bilinear gluon exchange between any pair of distinct bilinears adds $-6$ (independent of $N_c$!) to $\Gamma^{(0)}_{11}$, and there are $\binom{3}{2} = 3$ pairs ($-24 + 3(-6) = -42$).

Solving $\mu\frac{d\vec K}{d\mu} = \Gamma^{(0)T}\frac{\alpha_s}{4\pi}\vec K$ with $\beta_0 = 9$ yields closed-form eigenvalues $\lambda_\pm = -28 \pm 4\sqrt{11}$, RG exponents $p_\mp = -\lambda_\mp / (2\beta_0) = \frac{14 \pm 2\sqrt{11}}{9}$, and closed-form scalar-determinant RG evolution along the instanton vector $\vec c_{\rm inst} = \frac{7}{240}(1, -\frac{3}{28})$:
$$U_{S\leftarrow\rm inst}(\mu_R,\mu_m) = W_- r^{p_-} + W_+ r^{p_+}, \qquad W_\pm = \frac{1}{2} \mp \frac{23}{14\sqrt{11}}, \qquad r \equiv \frac{\alpha_s(\mu_R)}{\alpha_s(\mu_m)}.$$
Numerically $W_- = 0.99534007$, $W_+ = 0.00465993$, $p_- = 2.292583$, $p_+ = 0.818528$. Compared with naive $3\gamma_m$ running ($r^{4/3}$), full two-operator mixing enhances $K_S(\mu_R)$ by $1.472\times$ at $r=1.5$, $1.939\times$ at $r=2$, and $2.858\times$ at $r=3$. Combining this with the two-loop reduced instanton density scaling $(\frac{2\pi}{\alpha_s(\mu_m)})^{2N_c} e^{-2\pi/\alpha_s(\mu_m)} \sim (\Lambda/\mu_m)^{\beta_0}[\ln(\mu_m/\Lambda)]^{2N_c - \beta_1/(2\beta_0)}$ yields the asymptotic high-scale logarithmic power at fixed $\mu_R$:
$$p_{\rm log} = 2N_c - \frac{\beta_1}{2\beta_0} + p_- = 6 - \frac{32}{9} + \frac{14 + 2\sqrt{11}}{9} = 4 + \frac{2\sqrt{11}}{9} \approx 4.737028.$$

---

### 2. Finite-$(T,\mu_q)$ Zero-Mode Matching Prescriptions

The six-quark Wilson coefficient is extracted from the amputated six-point correlator in the Harrington–Shepard (HS) caloron background, which brings six factors of the amputated normalized quark zero mode $\mathcal{F}(p; \rho, T, \mu_q) = \frac{1}{-2\pi\rho}\, S_0^{-1}(p)\,\tilde\psi_0(p)$ (normalized so $\mathcal{F} \to 1$ as $p\to 0$ in vacuum).

- **Prescription I (on-shell / zero virtuality $\tilde p^2 = (\omega + i\mu_q)^2 + \vec p^2 = 0$):** By the $1/x^3$ long-distance asymptotics of the singular-gauge zero mode (proved explicitly on the $T=0$ Fermi surface $p_4=0, |\vec p|=\mu_q$ by Schäfer `hep-ph/0201189` App. A and holding for any light-cone continuation $\tilde p^2 = 0$), the amputated residue is strictly $\mathcal{F}_{\rm on} \equiv 1$ for all $\rho, T, \mu_q$.
  In the one-loop massless HS background (`arXiv:1406.6911`, `arXiv:2001.03383`), the thermal screening factor for $N_c=N_f=3$ is $\exp[-3\lambda^2 - 12 A(\lambda) - 3\rho^2\mu_q^2]$ with $\lambda = \pi\rho T$ (using Boccaletti–Nógrádi's parametrization $-12A_{\rm BN}(\lambda) = p_0\ln(1+p_1\lambda^2+p_2\lambda^4+p_3\lambda^6+p_4\lambda^8)$, accurate to $2\times 10^{-4}$). The dimensionless one-loop integrals are
  $$I_{\rm on}^{(K)} = \int_0^\infty d\lambda\,\lambda^{13} e^{-3\lambda^2 - 12A_{\rm BN}(\lambda)} = 0.29003913, \qquad I_{\mu,\rm on}^{(K)} = \int_0^\infty dy\,y^{13} e^{-3y^2} = \frac{6!}{2\cdot 3^7} = \frac{40}{243} = 0.16460905.$$
  The ratio $I_{\rm on}^{(K)}/I_{\mu,\rm on}^{(K)} = 1.7620$ reflects the $+76.20\%$ non-Debye enhancement from $-12A_{\rm BN}(\lambda)$ at $\lambda_{\rm peak} = 1.5189$. Comparing $A_{\rm BN}$ against GPY's $A_{\rm GPY}$ gives $+7.38\%$, while correcting the Pauli–Villars constant $c_2^{\rm PV} = 0.291746$ to $c_2^{\overline{\rm MS}} = -4\zeta'(-1) - \frac{67}{396} - \frac{1}{3}\ln 2 = 0.26144360$ (`arXiv:2001.03383`, $\Delta c_2 = -1/33$) multiplies $d_{\overline{\rm MS}}$ by $e^{-3/33} = e^{-1/11} = 0.91310$ ($-8.69\%$), for a net shift of $-1.95\%$.

- **Prescription II (minimal-momentum Euclidean off-shell matching, $\vec p = \vec 0$):**
  1. *Finite $T$, $\mu_q = 0$ ($\omega_0 = \pi T, \vec p = \vec 0$):* From the analytical periodic HS zero mode $\psi_0(r,t) = \frac{1}{2\pi\rho}\sqrt{\Pi}\,\not\partial(\Phi/\Pi)\gamma_-\varepsilon$ with $\Pi(r,t) = 1 + \frac{\pi\rho^2 T}{r}\frac{\sinh(2\pi r T)}{\cosh(2\pi r T)-\cos(2\pi t T)}$ and $\Phi(r,t) = (\Pi - 1)\frac{\cos(\pi t T)}{\cosh(\pi r T)}$ (`arXiv:1109.2709`, `arXiv:1305.1241`), amputating with $i\omega_0 = i\pi T$ gives (setting $T=1, \rho=\lambda/\pi$):
     $$\mathcal{F}_T(\lambda) = -\frac{2}{\rho^2}\int_0^{1/2} dt\,\sin(\pi t)\int_0^\infty dr\,r^2\sqrt{\Pi(r,t)}\,\partial_t\!\left(\frac{\Phi(r,t)}{\Pi(r,t)}\right).$$
     As $\lambda\to 0$, $\mathcal{F}_T(\lambda) \to F_{\rm vac}(\lambda)$ (verified at $\lambda=0.05$: $0.996571$ vs $0.996510$). As $\lambda\to\infty$, $\Pi \sim \rho^2\frac{\pi}{r}\frac{\sinh(2\pi r)}{\cosh(2\pi r)-\cos(2\pi t)}$ and $\partial_t(\Phi/\Pi) \to -\pi\sin(\pi t)/\cosh(\pi r)$, giving the analytical slow $1/\lambda$ decay
     $$\lim_{\lambda\to\infty} \lambda\,\mathcal{F}_T(\lambda) = c_\infty = 2\pi^2 \int_0^{1/2} dt\,\sin^2(\pi t)\int_0^\infty dr\,\frac{r^2}{\cosh(\pi r)}\sqrt{\frac{\pi}{r}\frac{\sinh(2\pi r)}{\cosh(2\pi r)-\cos(2\pi t)}} = 1.22267619$$
     (in stark contrast to $F_{\rm vac}(\lambda) \sim 6/\lambda^3$). Inserting $[\mathcal{F}_T(\lambda)]^6$ yields $I_{\rm Mat}^{(K)} = 0.01330306$ ($\lambda_{\rm peak} = 1.3315$, $\langle\lambda\rangle = 1.3649$) — a **$21.802\times$ suppression** relative to Prescription I (and $2.125\times$ larger than using $[F_{\rm vac}(\lambda)]^6$).
  2. *Finite $\mu_q$, $T = 0$ ($p_4 = 0, \vec p = \vec 0$):* From Schäfer (`hep-ph/0201189` App. A), the $T=0$ finite-$\mu_q$ zero-mode Fourier transform at $p_4 = 0, |\vec p|\to 0$ evaluates in closed form via modified Bessel functions at $z = \rho\mu_q/2 = y/2$:
     $$\mathcal{F}_\mu(y) = 2z^2\big[I_0(z)K_0(z) - I_1(z)K_1(z)\big] + 2I_1(z)K_1(z).$$
     Unlike the Euclidean Matsubara mode, imaginary shift $p_4 \to p_4 + i\mu_q$ *enhances* the off-shell zero-mode residue above unity on $0 < y < 2.4315$, peaking at $\mathcal{F}_\mu(1.1431) = 1.134869$ before decaying as $3/y$ at large $y$. Integrating $[\mathcal{F}_\mu(y)]^6$ yields $I_{\mu,\rm off}^{(K)} = 0.31637335$ — a **$1.9220\times$ enhancement** over Prescription I.

  Combining both effects, the dimensionless ratio $K_S(T,0)/K_S(0,\pi T)$ shifts by **$21.802 \times 1.9220 = 41.90\times$** between Prescriptions I ($1.7620$) and II ($0.04205$).

---

### 3. Two-Loop RG-Invariant + Operator-RG DIGA Evaluation at Fixed $\mu_R = 2\text{ GeV}$

Using the 4-loop $\overline{\mathrm{MS}}$ running coupling $\alpha_s(\mu)$ ($\Lambda_{\overline{\mathrm{MS}}}^{(3)} = 332\text{ MeV} \implies \alpha_s(2\text{ GeV}) = 0.293608$; note Bazavov et al.'s $\alpha_s(1.5\text{ GeV})=0.336$ corresponds to $\Lambda_{\overline{\mathrm{MS}}}^{(3)} = 316.96\text{ MeV}$, within $1\sigma$), we combine Ringwald & Schrempp's two-loop RG-invariant reduced instanton density (`hep-lat/9903039`, Eq. (3)), corrected with Boccaletti–Nógrádi's $d_{\overline{\rm MS}} = \frac{2e^{5/6}}{\pi^2(N_c-1)!(N_c-2)!}e^{-1.5113743 N_c + 0.2614436 N_f}$ (`arXiv:2001.03383`, Eq. (3.3)), with our two-mode one-loop operator RG factor at matching scale $\mu_m = \kappa\sqrt{(\pi T)^2 + \mu_q^2}$ ($\kappa = 1$, varied across $[0.5, 2.0]$):
$$K_S^{\rm DIGA}(T,\mu_q;\mu_R) = \mathcal{C}_{3,3}^{(S)}\, D_{2\ell}^{\rm pref}(\mu_m)\sum_{a\in\{-,+\}} W_a \left(\frac{\alpha_s(\mu_R)}{\alpha_s(\mu_m)}\right)^{p_a}\!\int_0^\infty d\rho\,\rho^4\, (\rho\mu_m)^{\beta_0 + \left(\beta_1 - 4N_c\beta_0 + \lambda_a\right)\frac{\alpha_s(\mu_m)}{4\pi}}\,e^{-S_{\rm med}(\rho;T,\mu_q)}\,[\mathcal{F}]^6,$$
where $D_{2\ell}^{\rm pref}(\mu_m) = d_{\overline{\rm MS}}\left(\frac{2\pi}{\alpha_s(\mu_m)}\right)^{2N_c}e^{-2\pi/\alpha_s(\mu_m)}$. Both the instanton density and each operator eigenmode cancel $\partial/\partial\ln\mu_m$ identically through $\mathcal{O}(\alpha_s)$, leaving strictly $\mathcal{O}(\alpha_s^2)$ scale variation. Including the physical current strange mass $m_s(2\text{ GeV}) = 93.6\text{ MeV}$ (run at 1-loop to $\mu_m$) modifies the strange Debye screening coefficient to $c_s = T^2\int_0^\infty du\,(E + u^2/E)[n_F(E-\mu_q/T)+n_F(E+\mu_q/T)]$ ($E=\sqrt{u^2+m_s^2/T^2}$, reducing to $\mu_q\sqrt{\mu_q^2-m_s^2}\,\Theta(\mu_q-m_s)$ at $T=0$) and adds the Dunne–Hur–Lee–Min (`hep-th/0410190`) renormalized mass determinant factor $\exp[(m_s\rho)^2(\ln(m_s\rho)+\gamma_E-\ln 2)]$.

Key quantitative results (Prescription I, $\mu_R = 2\text{ GeV}$):

| $T$ [GeV] ($\mu_q=0$) | $K_S$ [$\text{GeV}^{-5}$] | $\kappa\in[0.5,2]$ spread | $\rho_*$ [fm] | $\alpha_s(\rho_*^{-1})$ | $\alpha_{\rm eff}$ | $m_s$ shift |
|---:|---:|---:|---:|---:|---:|---:|
| $0.30$ | $4.946\times 10^{0}$ | — | $0.2742$ | $0.745$ | $8.52$ | $-3.92\%$ |
| $0.42$ | $1.955\times 10^{-1}$ | $2.57\times$ | $0.2042$ | $0.491$ | $10.39$ | $-2.22\%$ |
| $0.50$ | $3.047\times 10^{-2}$ | $2.38\times$ | $0.1738$ | $0.423$ | $10.90$ | $-1.63\%$ |
| $0.75$ | $3.103\times 10^{-4}$ | $1.80\times$ | $0.1181$ | $0.324$ | $11.65$ | $-0.77\%$ |
| $1.00$ | $1.034\times 10^{-5}$ | $1.59\times$ | $0.0894$ | $0.280$ | $11.98$ | $-0.45\%$ |
| $2.00$ | $2.112\times 10^{-9}$ | $1.34\times$ | $0.0454$ | $0.212$ | $12.48$ | $-0.12\%$ |
| $3.00$ | $1.285\times 10^{-11}$ | $1.26\times$ | $0.0304$ | $0.186$ | $12.67$ | $-0.05\%$ |
| $5.00$ | $1.890\times 10^{-14}$ | $1.20\times$ | $0.0184$ | $0.162$ | $12.85$ | $-0.02\%$ |
| $10.00$ | $2.398\times 10^{-18}$ | $1.15\times$ | $0.0092$ | $0.138$ | $13.03$ | $-0.01\%$ |

| $\mu_q$ [GeV] ($T=0$) | $K_S$ [$\text{GeV}^{-5}$] | $\kappa\in[0.5,2]$ spread | $\rho_*$ [fm] | $\alpha_s(\rho_*^{-1})$ | $\beta_{\rm eff}$ | $m_s$ shift |
|---:|---:|---:|---:|---:|---:|---:|
| $0.90$ | $4.621\times 10^{0}$ | — | $0.2745$ | $0.746$ | $8.21$ | $-4.01\%$ |
| $1.50$ | $3.069\times 10^{-2}$ | $2.23\times$ | $0.1753$ | $0.426$ | $10.83$ | $-1.68\%$ |
| $2.00$ | $1.240\times 10^{-3}$ | $1.87\times$ | $0.1336$ | $0.349$ | $11.43$ | $-1.00\%$ |
| $3.00$ | $1.073\times 10^{-5}$ | $1.56\times$ | $0.0904$ | $0.281$ | $11.96$ | $-0.47\%$ |
| $5.00$ | $2.134\times 10^{-8}$ | $1.37\times$ | $0.0549$ | $0.227$ | $12.36$ | $-0.18\%$ |
| $10.00$ | $3.561\times 10^{-12}$ | $1.24\times$ | $0.0278$ | $0.181$ | $12.71$ | $-0.05\%$ |

Weak-coupling validity ($\alpha_s(\rho_*^{-1}) \le 0.35$) sets in at **$T = 657.4\text{ MeV}$** ($\mu_q=0$) and **$\mu_q = 1993.5\text{ MeV}$** ($T=0$). Along the equal-magnitude contour $K_S(T,0) = K_S(0,\mu_{\rm eq})$, $\mu_{\rm eq}/T$ stays nearly constant at $3.002\text{--}3.013$ ($0.956\text{--}0.959\,\pi$) in Prescription I and $4.092\text{--}3.991$ ($1.302\text{--}1.270\,\pi$) in Prescription II across $T \in [0.5, 5]\text{ GeV}$. At mixed $(T,\mu_q)$, e.g. $T=0.50\text{ GeV}$, $K_S(T,\mu_q)/K_S(T,0)$ drops to $0.811$ ($\mu_q=0.3\text{ GeV}$), $0.568$ ($0.5\text{ GeV}$), $0.135$ ($1.0\text{ GeV}$), and $3.15\times 10^{-3}$ ($2.0\text{ GeV}$). Because $p_{\rm log} = 4.737$ is positive and large, the effective exponent $\alpha_{\rm eff}(T) = 14 - p_{\rm log}/\ln(\pi T/\Lambda) + \mathcal{O}(\ln^{-2})$ approaches $14$ very slowly from below (reaching only $13.03$ at $T=10\text{ GeV}$).

---

### 4. Exponential-vs-Power-Law Switching Theorem and Intermediate Real Density

For any IR-regulated instanton size distribution $n_{\rm IR}(\rho) = n_{\rm UV}(\rho) f_{\rm IR}(\rho)$, the thermal integral $\int d\rho\,\rho^{p} f_{\rm IR}(\rho) e^{-3(\pi\rho T)^2 - 12A(\pi\rho T)}$ exhibits a universal crossover governed by whether the thermal DIGA saddle point $\rho_* = \lambda_*(p)/(\pi T)$ lies above or below the vacuum IR scale $\bar\rho_0$:
- **Observable scale hierarchy:** For $N_c=N_f=3$, $p=4$ ($n_1$), $p=7$ ($\chi_{\rm top}$), and $p=13$ ($K_S$, on-shell), giving $\lambda_* = 0.8552, 1.1241, 1.5189$ (and $y_* = \sqrt{p/6} = 0.8165, 1.0801, 1.4720$ at $T=0$). Thus the geometric switching scale $\rho_* = \bar\rho_0$ is **$1.3512\times$ higher** for $K_S$ than for $\chi_{\rm top}$ and **$1.7761\times$ higher** than for $n_1$ at finite $T$ ($1.3628\times$ and $1.8028\times$ at finite $\mu_q$): for $\bar\rho_0 = 0.33\text{ fm}$ ($0.30\text{ fm}$), $T_{\rm switch}^{(K)} = 289.1\text{ MeV}$ ($318.0\text{ MeV}$) vs $214.0\text{ MeV}$ for $\chi_{\rm top}$ and $162.8\text{ MeV}$ for $n_1$, and $\mu_{q,\rm switch}^{(K)} = 880.2\text{ MeV}$ ($968.2\text{ MeV}$).
- **Dual effect of the $\rho^9$ factor (re-evaluating `arXiv:1910.14052` App. I):** Reproducing Pisarski & Rennecke's 2-loop running-$g(\rho\Lambda)$ model yields their published $10\%$-survival values for unweighted $n_1$: $T_{10\%}^{(n)} = 0.712\Lambda = 236.5\text{ MeV}$, $\mu_{10\%}^{(n)} = 2.442\Lambda = 810.8\text{ MeV}$ ($N_f=2$) and $T_{10\%}^{(n)} = 0.740\Lambda = 245.5\text{ MeV}$, $\mu_{10\%}^{(n)} = 2.224\Lambda = 738.4\text{ MeV}$ ($N_f=3$). Including the mandatory quark zero-mode weight $\rho^{3N_f}=\rho^9$ for $K_S$ increases the vacuum mean radius from $0.264\text{ fm}$ to $0.348\text{ fm}$, **lowering** the $10\%$-survival scales by $30.7\%$ ($30.6\%$) to $T_{10\%}^{(K)} = 0.513\Lambda = 170.2\text{ MeV}$ and $\mu_{10\%}^{(K)} = 1.543\Lambda = 512.3\text{ MeV}$, while simultaneously pushing the high-scale power-law DIGA onset **up** by $1.78\times$.
- **Four-regulator switching benchmark:** Calibrating (0) fixed-$\rho$ delta $\delta(\rho-\bar\rho_0)$, (1) sharp IR cutoff $\rho\le\rho_{\max}$, (2) ILM repulsion $e^{-(\rho/\rho_4)^4}$, and (3) Gaussian IR screening $e^{-(\rho/\rho_G)^2}$ to the same $\langle\rho\rangle_K(0)=0.33\text{ fm}$:
  - For $T \le 200\text{ MeV}$, all four agree to within $\sim 30\%$ on quasi-Gaussian suppression ($\alpha_{\rm eff} = 3.0\text{--}6.1$).
  - Above $T \approx 300\text{ MeV}$, fixed-$\rho$ Gaussian breaks down catastrophically ($\alpha_{\rm eff} = 14.03$ at $0.30\text{ GeV}$, $40.08$ at $0.50\text{ GeV}$, $163.89$ at $1.00\text{ GeV}$), whereas smooth size-integrated distributions converge to pure DIGA ($K_{\rm IR}/K_{\rm DIGA} = 50\% / 90\%$) at $T = 273.0 / 341.9\text{ MeV}$ (sharp cutoff), $429.6 / 717.0\text{ MeV}$ (ILM $\rho^4$), and $912.2 / 2388.5\text{ MeV}$ (Gaussian IR, where $K_{\rm Gauss}/K_0 = [1 + 3\rho_G^2(\pi^2 T^2+\mu_q^2)]^{-7}$ in the Debye approximation), and at $\mu_q = 832 / 1046\text{ MeV}$, $1310 / 2189\text{ MeV}$, $2781 / 7286\text{ MeV}$ at $T=0$.
- **Intermediate real density ($T=0$, $\mu_q \in [0, 1.5]\text{ GeV}$):**
  1. *Silver Blaze constraint:* Because QCD has a mass gap to the lowest baryon state, $K_S(0,\mu_q;\mu_R) \equiv K_S(0,0;\mu_R)$ identically for $0 \le \mu_q < \mu_q^{\rm onset} = (M_N - B_{\rm nuc})/3 \approx 308\text{ MeV}$. Naive Gaussian ansatzes $\exp(-3\bar\rho_0^2\mu_q^2)$ violate this theorem by dropping $48.2\%$ ($\bar\rho_0=0.30\text{ fm}$) to $54.9\%$ ($0.33\text{ fm}$) already at $\mu_q = 308\text{ MeV}$. (By contrast, Chen et al.'s `arXiv:0901.2407` critical-surface fit $\mu_0 = 253\text{--}379\text{ MeV}$ applies at $T \approx T_c$, where thermal baryons lift the Silver Blaze plateau.)
  2. *Strange constituent-mass threshold:* Between nuclear onset ($\mu_q \approx 308\text{ MeV}$) and the strange Fermi-sea onset ($\mu_q \sim M_s^* \approx 450\text{--}550\text{ MeV}$, e.g. Hatsuda–Kunihiro NJL set quoted in Baym et al. `arXiv:1707.04966` Sec. 2.5, $M_s(0)\simeq 528\text{ MeV}$), strange quarks do not screen colour-electric fields. The Debye screening exponent drops to $\Delta S_{\rm Debye}/\rho^2 = 2\mu_q^2 + \mu_q\sqrt{\mu_q^2-M_s^{*2}}\,\Theta(\mu_q-M_s^*)$ (a $33\%$ reduction below $M_s^*$). At $M_s^*=500\text{ MeV}$, this enhances $K_S$ relative to massless $N_f=3$ screening by $1.41\times$ ($\mu_q=350\text{ MeV}$), $2.01\times$ ($500\text{ MeV}$), $1.57\times$ ($600\text{ MeV}$), and $1.45\times$ ($1000\text{ MeV}$) at fixed $\bar\rho_0=0.33\text{ fm}$, and by $(3/2)^7 = 17.086\times$ ($\le 500\text{ MeV}$), $3.096\times$ ($600\text{ MeV}$), $1.861\times$ ($750\text{ MeV}$), and $1.377\times$ ($1000\text{ MeV}$) in one-loop size-integrated DIGA. Together with $\alpha_s(\rho_*^{-1}) > 0.42$ for $\mu_q < 1.5\text{ GeV}$, this proves weak-coupling $N_f=3$ DIGA does not describe intermediate-density nuclear or neutron-star-core matter ($\mu_q \sim 300\text{--}600\text{ MeV}$).

---

### 5. Lattice-Anchored Thermal Crossover Bridge and Audit of `arXiv:2311.02186`

In the dilute-instanton regime ($\mu_q=0$, $T \gtrsim 290\text{ MeV}$), comparing $\chi_{\rm top}(T) = 2\int d\rho\, D(\rho) S_T(\rho,T)\,\rho^3\prod_{f=u,d,s} m_f(\mu_m)$ (`arXiv:2001.03383`, Eqs. (2.2)–(2.6)) with $K_S(T;\mu_R)$ cancels the overall instanton normalization (including the empirical lattice-to-DIGA $K$-factor!) and yields the dilute-instanton bridge identity:
$$K_S^{\rm bridge}(T;\mu_R) = \frac{\mathcal{C}_{3,3}^{(S)}}{2}\,\frac{\chi_{\rm top}^{\rm lat}(T)}{m_u(\mu_R) m_d(\mu_R) m_s(\mu_R)}\,\langle\rho^6\rangle_\chi(T)\,\mathcal{R}_{\rm RG}(T;\mu_R) = K_{\rm lat}(T)\,K_S^{\rm DIGA}(T;\mu_R),$$
where $\frac{\mathcal{C}_{3,3}^{(S)}}{2} = \frac{14\pi^6}{15}$, $K_{\rm lat}(T) \equiv \chi_{\rm top}^{\rm lat}(T)/\chi_{\rm top}^{\rm DIGA,3f}(T)$, and $\mathcal{R}_{\rm RG}(T;\mu_R) \simeq r^{p_- + 4/3} = r^{(26+2\sqrt{11})/9} = r^{3.625917}$ (the quark-mass running factor $[m(\mu_m)/m(\mu_R)]^3 = r^{-4/3}$ in the denominator adds $+4/3$ to $p_-$, preserving one-loop RG invariance of the $\ln(T/\Lambda)$ exponent: $(6-\frac{32}{9}-\frac{4}{3}) + (p_- + \frac{4}{3}) = p_{\rm log}$). By Hölder's inequality for any positive instanton size distribution, $\langle\rho^6\rangle_\chi \ge \langle\rho^2\rangle_\chi^3$; in two-loop DIGA, $\langle\rho^6\rangle_\chi/\langle\rho^2\rangle_\chi^3 = 1.881\text{--}1.961$ across $T=290\text{--}3000\text{ MeV}$, giving a tight model-independent lower bound.

Anchoring to continuum BMWc Supplementary Table S7 (`arXiv:1606.07494`, $T=290\text{--}3000\text{ MeV}$) with consistent $\mu_R=2\text{ GeV}$ quark masses ($m_s=93.6\text{ MeV}$, $m_s/m_{ud}=27.63$, isospin factor $\frac{4m_um_d}{(m_u+m_d)^2}=0.88$, which cancels identically between Table S7 and $m_um_dm_s = 9.4525\times 10^{-7}\text{ GeV}^3$):

| $T$ [MeV] | $\chi_{\rm BMWc}$ [$\text{GeV}^4$] | $K_{\rm lat}$ | $K_S^{\rm DIGA}$ [$\text{GeV}^{-5}$] | $K_S^{\rm bridge}$ [$\text{GeV}^{-5}$] | $\langle\rho^2\rangle_\chi^{1/2}$ [fm] | $\mathcal{R}_{\rm RG}$ | $\alpha_{\rm bridge}$ (interval) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| $290$ | $1.177\times 10^{-7}$ | $6.40$ | $6.568\times 10^{0}$ | $4.203\times 10^{1}$ | $0.2458$ | $0.051$ | — |
| $350$ | $2.759\times 10^{-8}$ | $5.99$ | $1.215\times 10^{0}$ | $7.280\times 10^{0}$ | $0.2056$ | $0.112$ | $9.32$ |
| $420$ | $6.930\times 10^{-9}$ | $5.85$ | $1.955\times 10^{-1}$ | $1.144\times 10^{0}$ | $0.1724$ | $0.203$ | $10.15$ |
| $500$ | $1.909\times 10^{-9}$ | $5.97$ | $3.047\times 10^{-2}$ | $1.819\times 10^{-1}$ | $0.1454$ | $0.327$ | $10.55$ |
| $600$ | $4.906\times 10^{-10}$ | $6.08$ | $4.021\times 10^{-3}$ | $2.445\times 10^{-2}$ | $0.1216$ | $0.502$ | $11.01$ |
| $720$ | $1.261\times 10^{-10}$ | $6.23$ | $4.987\times 10^{-4}$ | $3.109\times 10^{-3}$ | $0.1016$ | $0.732$ | $11.31$ |
| $860$ | $3.241\times 10^{-11}$ | $6.20$ | $6.227\times 10^{-5}$ | $3.862\times 10^{-4}$ | $0.0853$ | $1.016$ | $11.74$ |
| $1000$ | $1.025\times 10^{-11}$ | $6.21$ | $1.034\times 10^{-5}$ | $6.421\times 10^{-5}$ | $0.0734$ | $1.311$ | $11.90$ |
| $1500$ | $4.176\times 10^{-13}$ | $5.67$ | $7.482\times 10^{-8}$ | $4.246\times 10^{-7}$ | $0.0491$ | $2.384$ | $12.49$ ($1200\text{--}1500$) |
| $2100$ | $2.696\times 10^{-14}$ | $4.90$ | $1.148\times 10^{-9}$ | $5.624\times 10^{-9}$ | $0.0352$ | $3.645$ | $12.97$ ($1800\text{--}2100$) |
| $3000$ | $1.351\times 10^{-15}$ | $3.87$ | $1.285\times 10^{-11}$ | $4.978\times 10^{-11}$ | $0.0247$ | $5.423$ | $13.36$ ($2500\text{--}3000$) |

*(Note: BMWc Supplementary Table S7 includes dynamical charm above $T\sim 250\text{ MeV}$ and bottom above $1\text{--}2\text{ GeV}$, each adding $+1/3$ to the high-$T$ slope of $\chi_{\rm top}$; Petreczky–Schadler–Sharma `arXiv:1606.03145` find charm alters $\chi_{\rm top}$ by $\sim 11\%$ at $1\text{ GeV}$, and the charm+bottom threshold accounts for most of the gentle drift of $K_{\rm lat}$ from $6.21$ at $1\text{ GeV}$ to $3.87$ at $3\text{ GeV}$ and the $\sim 0.4\text{--}0.7$ excess of $\alpha_{\rm bridge}$ over pure $N_f=3$ DIGA above $1.2\text{ GeV}$.)*

Connecting to the vacuum and thermal crossover ($T \le 290\text{ MeV}$):
- Vacuum NJL (Hatsuda–Kunihiro parameter set in `hep-ph/9401310`, `arXiv:0901.2407`, `arXiv:1707.04966`, $g_D = -9.29\Lambda_{\rm NJL}^{-5}$ at $\Lambda_{\rm NJL}=631.4\text{ MeV}$) gives $|K_{\rm HK}| = 8|g_D| = 740.6\text{ GeV}^{-5}$, closely matching the instanton-liquid value $K_{\rm ILM} = \mathcal{C}_{3,3}^{(S)} n_I \bar\rho_0^6 / (M^*)^3 = 694.1\text{ GeV}^{-5}$ ($n_I = 0.5\text{ fm}^{-4}, \bar\rho_0 = 0.33\text{ fm}, M^*=350\text{ MeV}$; note both are low-scale effective schemes, not $\overline{\mathrm{MS}}$ at $2\text{ GeV}$). By $T = 290\text{ MeV}$, $K_S^{\rm bridge} = 42.03\text{ GeV}^{-5}$ (on-shell) or $1.928\text{ GeV}^{-5}$ (off-shell Matsubara) — already suppressed by $\sim 18\times$ to $\sim 380\times$ relative to vacuum, consistent with FASTSUM's effective $U(1)_A$ restoration scale $T_{U(1)_A} = 319(22)\text{ MeV}$ (`arXiv:2604.11916`) and Kotov–Lombardo–Trunin's DIGA-slope onset above $T\sim 250\text{--}300\text{ MeV}$ (`arXiv:2502.15407`).
- Across the crossover itself ($T \in [140, 220]\text{ MeV}$), Ding et al. (`arXiv:2611.09150`) measure the chiral response $\mathcal{C}_{\rm top} = \partial\ln\chi_{\rm top}/\partial\ln m_\ell$ rising from $\sim 1$ toward $2$ ($\mathcal{C}_{\rm top}=1.81(10)$ in continuum at $211\text{ MeV}$), causing the effective local amplitude $A_{\rm eff} = \chi_{\rm top} H^{-\mathcal{C}_{\rm top}}$ to peak near $T_{\rm pc}$ before falling above $T_{\rm pc}$, qualitatively mirroring the mesonic-FRG crossover strengthening found by Fejős & Patkós (`arXiv:2311.02186`).
- **Audit of Fejős & Patkós (`arXiv:2311.02186` & `arXiv:2112.14903`):** Above $T_c \approx 160\text{ MeV}$, `arXiv:2311.02186` Sec. IV.B Eq. (11) imposes $a(T)/a(0) = (T_c/T)^5$ (and footnote 2 gives $b(T)/b(0)=(T_c/T)^{14}$ for $|Q|=2$). Those exponents ($4-\beta_0 = -5$ and $4-2\beta_0 = -14$) correspond to unweighted bosonic instanton densities and omit the quark zero-mode factors $\rho^{3N_f Q} = \rho^{9Q}$, which yield $T^{-14}$ for $|Q|=1$ six-quark KMT matching and $T^{-32}$ for $|Q|=2$ local twelve-quark matching (`arXiv:1910.14052`, App. G, Eq. (G25)). Relative to $T^{-14}$ ($T^{-32}$), Eq. (11) overestimates the UV anomaly input by $38.4\times$ ($1.48\times 10^3\times$) at $T=1.5\,T_c = 240\text{ MeV}$, $512.0\times$ ($2.62\times 10^5\times$) at $2\,T_c = 320\text{ MeV}$, and $1.97\times 10^4\times$ ($3.87\times 10^8\times$) at $3\,T_c = 480\text{ MeV}$. In addition, `arXiv:2112.14903` Sec. IV.C Eq. (23) applied the $N_f=2$ Debye factor $8/3$ rather than the $N_f=3$ factor $3$.

## Verification

All analytical identities, matrices, eigenvalues, form-factor integrals, two-loop RG-invariant DIGA tables, four-regulator switching curves, Silver Blaze / strange-mass bounds, lattice-to-KMT bridge values, and published-paper audits are reproduced directly by `verify.py` (Python 3 with `numpy` and `scipy` only, zero network or external file dependencies). Executing `python3 -W error verify.py` from an isolated temporary directory exits with code `0` in `~11 s` with zero warnings.

Concise excerpt of `verify.py` stdout:
```text
============================================================================
MODULE A: OPERATOR BASIS, SU(3) WEINGARTEN MATCHING, AND 1-LOOP QCD ADM
============================================================================
BMU (hep-ph/0005183 Eq. 2.18) 4-quark cross-check passed to <1e-12 for Nc = 3, 4, 5 (xi=0,1).
Color-octet closure verified: O_oct = 0.083333*O_S + 0.062500*O_T (rational 1/12, 1/16; residual 2.74e-16)
SU(3) Weingarten matching verified to 4.60e-16: c_inst = (0.02916667, -0.00312500) = (7/240, -1/320), C_{3,3}^(S) = 28*pi^6/15 = 1794.5932
One-loop Nc=3 ADM Gamma^(0) = [[-42, 5/2], [-8, -14]] (xi-independent to <1e-12; Nc=4 formula also verified)
Eigenvalues: lam_- = -41.266499, lam_+ = -14.733501
RG exponents: p_- = 2.292583, p_+ = 0.818528
Instanton projection: U_S(r) = 0.99534007*r^2.292583 + 0.00465993*r^0.818528
Asymptotic log exponent p_log = 4 + 2*sqrt(11)/9 = 4.737028 (naive 1-loop: 6.000, 2-loop beta1-only: 2.4444, naive 3*gamma_m: 3.7778)

============================================================================
MODULE B: FINITE-(T, mu_q) CALORON ZERO-MODE MATCHING PRESCRIPTIONS
============================================================================
F_T(0.05)=0.996571 vs F_vac(0.05)=0.996510; large-lam asymptote c_inf = 1.22267619
F_mu(y) peak = 1.134869 at y = 1.1431; crosses 1 at y = 2.4315; asymptote 3/y verified
On-shell (Prescr. I):  I_on^(K) = 0.29003913 (lam_pk=1.5189, <lam>=1.5459), I_mu,on^(K) = 40/243 = 0.16460905 (y_pk=1.4720)
Off-shell (Prescr. II): I_Mat^(K) = 0.01330306 (lam_pk=1.3315, <lam>=1.3649; suppression = 21.802x; vs F_vac: 2.125x)
                        I_mu,off^(K) = 0.31637335 (enhancement = 1.9220x)
-12A_BN enhancement: +76.20% | BN vs GPY: +7.38% | c2_MSbar vs c2_PV: -8.69% | net: -1.95%
K_S(T,0)/K_S(0,pi*T): Prescr. I = 1.7620, Prescr. II = 0.04205 (total prescription swing = 41.90x)

============================================================================
MODULE C: 2-LOOP RGI + 1-LOOP OPERATOR-RG DIGA AT FIXED mu_R = 2 GeV
============================================================================
4-loop alpha_s(2 GeV) = 0.293608, alpha_s(1.5 GeV) = 0.345819; Bazavov alpha_s(1.5)=0.336 -> Lambda^(3) = 316.96 MeV
Perturbative validity (alpha_s(1/rho_*) = 0.35): T = 657.4 MeV, mu_q = 1993.5 MeV
  T=1.00 GeV: on-shell mu_eq/T = 3.0092 (0.9578*pi) | off-shell mu_eq/T = 4.0343 (1.2842*pi)

============================================================================
MODULE D: SWITCHING THEOREM, PR20 AUDIT, SILVER BLAZE & STRANGE THRESHOLD
============================================================================
  Hierarchy ratios: T_sw(K/chi)=1.3512, T_sw(K/n_1)=1.7761 | mu_sw(K/chi)=1.3628, mu_sw(K/n_1)=1.8028
  Nf=3: n_1 (<rho>=0.264 fm): T_10%=0.740*Lam (245.5 MeV), mu_10%=2.224*Lam (738.4 MeV)
        K_S (<rho>=0.348 fm): T_10%=0.513*Lam (170.2 MeV), mu_10%=1.543*Lam (512.3 MeV) [shift: -30.7% / -30.6%]
  Sharp cutoff : 50%/90% DIGA at T = 273.0/ 341.9 MeV | mu_q =  832/1046 MeV
  ILM rho^4    : 50%/90% DIGA at T = 429.6/ 717.0 MeV | mu_q = 1310/2189 MeV
  Gaussian IR  : 50%/90% DIGA at T = 912.2/2388.5 MeV | mu_q = 2781/7286 MeV
T=0 Silver Blaze (mu_q < 308 MeV): naive Gaussian violates plateau by 48.2% (rho=0.30 fm) / 54.9% (rho=0.33 fm)

============================================================================
MODULE E: LATTICE-TO-KMT BRIDGE (BMWc 2016) & AUDIT OF 2311.02186 / 1910.14052
============================================================================
Lattice-bridge RG exponent: p_- + 4/3 = (26 + 2*sqrt(11))/9 = 3.625917
   290 |      1.177e-07 |   6.40 |   6.568e+00 |   4.203e+01 |      0.2458 |  0.051 |  1.961
   500 |      1.909e-09 |   5.97 |   3.047e-02 |   1.819e-01 |      0.1454 |  0.327 |  1.917
  1000 |      1.025e-11 |   6.21 |   1.034e-05 |   6.421e-05 |      0.0734 |  1.311 |  1.896
  3000 |      1.351e-15 |   3.87 |   1.285e-11 |   4.978e-11 |      0.0247 |  5.423 |  1.881
ALL ASSERTIONS PASSED IN 11.21 s.
```

## Sources

All sources listed below were directly downloaded and inspected in full:

1. K. Fukushima & T. Hatsuda, *The phase diagram of dense QCD*, Rep. Prog. Phys. 74, 014001 (2011), https://arxiv.org/abs/1005.4814
2. G. Baym, T. Hatsuda, T. Kojo, P. D. Powell, Y. Song & T. Takatsuka, *From hadrons to quarks in neutron stars: a review*, Rep. Prog. Phys. 81, 056902 (2018), https://arxiv.org/abs/1707.04966
3. R. D. Pisarski & F. Rennecke, *The Myriad Uses of Instantons*, Phys. Rev. D 101, 114019 (2020), https://arxiv.org/abs/1910.14052
4. G. Fejős & A. Patkós, *Thermal behavior of effective $U_A(1)$ anomaly couplings in reflection of higher topological sectors*, Phys. Rev. D 109, 036035 (2024), https://arxiv.org/abs/2311.02186
5. G. Fejős & A. Patkós, *Backreaction of mesonic fluctuations on the axial anomaly at finite temperature*, Phys. Rev. D 105, 096007 (2022), https://arxiv.org/abs/2112.14903
6. T. Schäfer & E. V. Shuryak, *Instantons in QCD*, Rev. Mod. Phys. 70, 323 (1998), https://arxiv.org/abs/hep-ph/9610451
7. T. Schäfer, *Instanton Effects in QCD at High Baryon Density*, Phys. Rev. D 65, 094033 (2002), https://arxiv.org/abs/hep-ph/0201189
8. T. Hatsuda & T. Kunihiro, *QCD phenomenology based on a chiral effective Lagrangian*, Phys. Rept. 247, 221 (1994), https://arxiv.org/abs/hep-ph/9401310
9. A. J. Buras, M. Misiak & J. Urban, *Two-loop QCD anomalous dimensions of flavour-changing four-quark operators within and beyond the Standard Model*, Nucl. Phys. B 586, 397 (2000), https://arxiv.org/abs/hep-ph/0005183
10. A. Ringwald & F. Schrempp, *Confronting Instanton Perturbation Theory with QCD Lattice Results*, Phys. Lett. B 459, 249 (1999), https://arxiv.org/abs/hep-lat/9903039
11. D. T. Son, M. A. Stephanov & A. R. Zhitnitsky, *Instanton interactions in dense-matter QCD*, Phys. Lett. B 510, 167 (2001), https://arxiv.org/abs/hep-ph/0103099
12. G. V. Dunne, J. Hur, C. Lee & H. Min, *Precise Quark Mass Dependence of Instanton Determinant*, Phys. Rev. Lett. 94, 072001 (2005), https://arxiv.org/abs/hep-th/0410190
13. N. Yamamoto, *Instanton-induced crossover in dense QCD*, JHEP 12 (2008) 060, https://arxiv.org/abs/0810.2293
14. J.-W. Chen, K. Fukushima, H. Kohyama, K. Ohnishi & U. Raha, *$U_A(1)$ Anomaly in Hot and Dense QCD and the Critical Surface*, Phys. Rev. D 80, 054012 (2009), https://arxiv.org/abs/0901.2407
15. M. Cristoforetti, *Instanton fermionic zero mode at finite temperature and chemical potential*, Phys. Rev. D 84, 114502 (2011), https://arxiv.org/abs/1109.2709
16. F. Bruckmann, R. Rödl & T. Sulejmanpasic, *Topological zero modes at nonzero chemical potential*, Phys. Rev. D 88, 054501 (2013), https://arxiv.org/abs/1305.1241
17. C. P. Korthals Altes & A. Sastre, *The thermal instanton determinant in compact form*, Phys. Rev. D 90, 125002 (2014), https://arxiv.org/abs/1406.6911; and *Caloron correction to the effective potential in thermal gluodynamics*, https://arxiv.org/abs/1501.00474
18. G. Grilli di Cortona, E. Hardy, J. Pardo Vega & G. Villadoro, *The QCD axion, precisely*, JHEP 01 (2016) 034, https://arxiv.org/abs/1511.02867
19. P. Petreczky, H.-P. Schadler & S. Sharma, *The topological susceptibility in finite temperature QCD and axion cosmology*, Phys. Lett. B 762, 498 (2016), https://arxiv.org/abs/1606.03145
20. S. Borsanyi et al. (BMWc), *Calculation of the axion mass based on high-temperature lattice quantum chromodynamics*, Nature 539, 69 (2016), https://arxiv.org/abs/1606.07494
21. A. Boccaletti & D. Nógrádi, *The semi-classical approximation at high temperature revisited*, JHEP 03 (2020) 045, https://arxiv.org/abs/2001.03383
22. R. D. Pisarski & F. Rennecke, *The chiral phase transition and the axial anomaly*, https://arxiv.org/abs/2401.06130
23. A. Yu. Kotov, M. P. Lombardo & A. Trunin, *Topological observables and $\theta$ dependence in high temperature QCD from lattice simulations*, https://arxiv.org/abs/2502.15407
24. F. Giacosa et al., *Chiral anomaly: from vacuum to Columbia plot*, https://arxiv.org/abs/2601.03710
25. G. Aarts et al. (FASTSUM), *On the effective restoration of $U(1)_A$ symmetry at finite temperature*, https://arxiv.org/abs/2604.11916
26. H.-T. Ding et al., *Chiral Response of QCD Topology across the Thermal Crossover*, https://arxiv.org/abs/2611.09150

## Comparison with known results

### Earlier GitHub submissions for PC-2010
Exhaustive queries of `OpenRSI-Foundation/physics-commons` via the GitHub Search API (title searches for `"[PC-2010]"` and `"[PC-002010]"`, body search for `"PC-2010"`, broad `"instanton"` search) and direct GitHub HTML search returned **zero (0) earlier submissions** for PC-2010 (all 5 title hits from `"[PC-2010]"` were false positives matching `PC` and `2010` separately in unrelated problems). Adjacent distinct problems exist (`PC-3734` `#12830` on $\chi_{\rm top}$ DIGA onset, `PC-3735` `#13881` on the real-$\mu$ HS nonzero-mode determinant, `PC-3736` `#8104`/`#11751` on $N_f=2$ $|Q|=2$ vacuum couplings, `PC-13894` `#8097` on hot-QCD $\chi_{\rm top}$, `PC-2009` `#11688` on the critical-surface curvature); none address the matched three-flavour six-quark KMT operator $\mathcal{O}_S$ or overlap with our novel contributions (we explicitly credit `arXiv:1406.6911` for the twisted-BC HS nonzero-mode determinant).

### Comparison with the best published record
- **Fukushima & Hatsuda (`1005.4814`), Schäfer (`hep-ph/0201189`), Baym et al. (`1707.04966`):** Posed the exponential vs. $T^{-14}/\mu_q^{-14}$ question and evaluated tree-level/unrenormalized instanton couplings at floating $\rho^{-1}$ without operator renormalization to a fixed $\mu_R$. We supply the first closed-form 1-loop QCD anomalous dimension matrix $\Gamma^{(0)}$ of the two-operator six-quark KMT basis (revealing the $-18$ colour-swap shift and asymptotic logarithmic exponent $p_{\rm log} = 4 + 2\sqrt{11}/9 \approx 4.737$), quantitative finite-$(T,\mu_q)$ zero-mode prescription dependence ($41.90\times$ swing in $K_S(T,0)/K_S(0,\pi T)$, plus closed-form $\mathcal{F}_\mu(y)$), and four-regulator switching thresholds.
- **Pisarski & Rennecke (`1910.14052`):** Reported $10\%$-survival evaporation scales $T_I^{3fl} \approx 246\text{ MeV}$, $\mu_I^{3fl} \approx 737\text{ MeV}$ strictly for the *unweighted* reduced instanton density $\int d\rho\, n_1$, using PV $c_2 = 0.291746$ and GPY $A(\lambda)$, and carried an unintended $2^{N_f}=8$ normalization factor in App. G Eqs. (G10)–(G11) ($\kappa_{1,\rm LO}$). We quantify the dual impact of the mandatory $\rho^9$ KMT weight (lowering $T_{10\%}^{(K)}$ to $170.2\text{ MeV}$ and $\mu_{10\%}^{(K)}$ to $512.3\text{ MeV}$ in their own model while pushing asymptotic DIGA onset *up* by $1.78\times$), apply Boccaletti–Nógrádi's corrected $c_2^{\overline{\rm MS}}$ and $A_{\rm BN}(\lambda)$ to $K_S$ ($+7.38\%$ and $-8.69\%$, net $-1.95\%$), and correct the App. G normalization factor.
- **Fejős & Patkós (`2311.02186`, `2112.14903`):** Solved $N_f=3$ mesonic FRG flows for $|Q|=1,2$ showing crossover strengthening below $T_c$, but imposed $a(T)\propto T^{-5}$ and $b(T)\propto T^{-14}$ above $T_c$ (omitting $\rho^{9Q}$ and overestimating the matched UV couplings by $38\times\text{--}512\times$ for $|Q|=1$ and $1.5\times 10^3\times\text{--}2.6\times 10^5\times$ for $|Q|=2$ at $1.5\text{--}2\,T_c$), and used $8/3$ instead of $3$ in `2112.14903` Sec. IV.C Eq. (23). Our RG-matched DIGA and lattice-anchored bridge supply the physically matched UV boundary condition above $T_c$.
- **Continuum lattice QCD (`1606.07494`, `1606.03145`, `2502.15407`, `2604.11916`, `2611.09150`):** Established $\chi_{\rm top}(T)$ across $T=100\text{--}3000\text{ MeV}$, the $K_{\rm lat} \approx 6$ normalization excess at $500\text{ MeV}$, $\mathcal{C}_{\rm top}$ crossover reorganization at $211\text{ MeV}$, and effective $U(1)_A$ restoration at $T_{U(1)_A}=319(22)\text{ MeV}$, without translating $\chi_{\rm top}$ into the fixed-scale matched six-quark coefficient $K_S(T,0;\mu_R)$. Our normalization-canceling bridge formula (with one-loop RG factor $\mathcal{R}_{\rm RG}\sim r^{3.626}$ and Hölder lower bound) provides the first quantitative extraction of $K_S(T,0;2\text{ GeV})$ anchored directly to continuum lattice $\chi_{\rm top}(T)$ across $290\text{--}3000\text{ MeV}$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-146 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
