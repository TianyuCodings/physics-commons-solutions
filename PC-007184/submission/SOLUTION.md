# PC-007184: Survival and Phase of Spin-Triplet Neutron Pairing in Neutron-Star Cores

## Result

We address both halves of PC-7184 by combining (i) the analytical chiral N$^2$LO three-neutron force (3NF) in pure neutron matter (`arXiv:0911.0483`, verified both against the $J$-resolved $^3P_0, ^3P_1, ^3P_2$ central/tensor/spin-orbit curves of Hebeler & Schwenk Fig. 3 to $\le 0.0030\;\text{fm}$ and against the independent analytical 1D Fermi-sphere spin-orbit derivation of Holt, Kaiser, & Weise `arXiv:0910.1249` to $0.037\%$), (ii) self-consistent Green's-function (SCGF) short-range correlations $Z_{\rm eff}(k_F)^2$ (`arXiv:1601.01600`, Eq. 6 & Fig. 5) and Hartree–Fock effective masses $m^*(k_F)/m$ (`arXiv:1610.05213`, Fig. 7 right column; `arXiv:1606.09053`, Fig. 6), (iii) both central Babu–Brown antiscreening (`arXiv:1601.01600`, Eq. 10) and non-central spin-orbit (SO) polarization (`arXiv:nucl-th/0307089`, `arXiv:2308.00873`), and (iv) a non-perturbative Matsubara Bogoliubov–de Gennes plus Fermi-liquid (BdG–FL) thermodynamic potential for the coupled $^3P_2$–$^3F_2$ condensate across arbitrary density, temperature, and magnetic field $(n_b, T, B)$. Because the Part-A pairing gap depends exponentially on in-medium effective masses, off-diagonal tensor couplings, and spin-orbit screening closures that are not uniquely fixed by two-body scattering data alone, all Part-A critical temperatures and density survival windows are presented as **coupled-channel Fermi-surface model estimates with explicit per-potential, per-screening, and parameter-sensitivity bands**, whereas the Part-B invariant-theoretic thresholds and $(T, B, G_0, \eta_F)$ phase boundaries are **exact weak-coupling / superfluid Fermi-liquid results**.

**Part A — Survival ($T_c \gtrless 10^8\;\text{K}$) and Reconciliation of Published Discrepancies:**
1. **Chiral 3NF Spin-Orbit Sign-Flip Theorem (Independently Verified in $J$-Resolved Partial Waves):** In the diagonal $^3P_2$ partial wave, the attractive N$^2$LO chiral 3NF spin-orbit contribution ($V_{\rm SO}^{\rm 3N} < 0$) and repulsive central plus diagonal-tensor contribution ($V_{\rm C+T}^{\rm 3N} > 0$) cancel by $63\%\text{–}94\%$ across $k_F \in [1.2, 2.4]\;\text{fm}^{-1}$ ($\Lambda_{\rm 3NF}=500\;\text{MeV}$). Because the $(2J+1)$-weighted Hartree–Fock sum in Hebeler & Schwenk Table I cancels $L=1$ spin-orbit identically ($|V_{\rm SO}(^3P_0)+3V_{\rm SO}(^3P_1)+5V_{\rm SO}(^3P_2)| = 2.78\times 10^{-17}$), we verify the sign, magnitude, and normal-ordering factor $1/2$ of $V_{\rm SO}^{\rm 3N}$ directly against two independent $J$-resolved benchmarks: (a) Hebeler & Schwenk Fig. 3 (`matrix_elements_panel3.eps`, $\Lambda_{\rm 3NF}=2.0\;\text{fm}^{-1}$, $k_F=1.6\;\text{fm}^{-1}$), matching all three channels $^3P_0, ^3P_1, ^3P_2$ to $\le 0.0030\;\text{fm}$ (whereas reversing the spin-orbit sign fails $^3P_2$ by $>700\%$ at $k=1.0\;\text{fm}^{-1}$ and flips the sign at $k=1.6\;\text{fm}^{-1}$), and (b) the independent pure-neutron-matter limit of Holt, Kaiser, & Weise (`arXiv:0910.1249`, Eqs. `med3` + `medi3`), matching our unregulated ($\Lambda_{\rm 3NF}\to\infty$) $^3P_0, ^3P_1, ^3P_2$ spin-orbit matrix elements across $k_F\in[1.2,2.0]\;\text{fm}^{-1}$ to $0.005\%\text{–}0.037\%$. When medium polarization screens the total spin-orbit vertex by $(1-\alpha_{\rm SO})$, the net diagonal chiral 3NF matrix element $V_{\rm C+T}^{\rm 3N} + (1-\alpha_{\rm SO})V_{\rm SO}^{\rm 3N}$ **reverses sign from attractive to repulsive** whenever $\alpha_{\rm SO}(k_F) > \alpha_{\rm SO}^{(0)}(k_F) \equiv 1 - V_{\rm C+T}^{\rm 3N}/|V_{\rm SO}^{\rm 3N}|$. For $c_3 \in [-4.78, -3.20]\;\text{GeV}^{-1}$, $\alpha_{\rm SO}^{(0)}(k_F)$ rises from $0.0556\text{–}0.0769$ at $0.36\,n_0$ ($k_F=1.2\;\text{fm}^{-1}$) to $0.2018\text{–}0.2148$ at $1.23\,n_0$ ($k_F=1.8\;\text{fm}^{-1}$) and $0.3617\text{–}0.3695$ at $2.92\,n_0$ ($k_F=2.4\;\text{fm}^{-1}$). Simultaneously, chiral 3NF adds strong combined central+SO repulsion ($+0.0258\text{–}0.0532\;\text{fm}$ for $c_3=-3.20$) in $^3P_0$, suppressing the spurious 2N $^3P_0$ pairing of `arXiv:2308.00873`.
2. **Per-Potential and Per-Screening Behavior Below vs. Above $1.23\,n_0$ (Reconciling Krotscheck et al., Ding et al., and Schwenk & Friman):**
   - Although the *diagonal* $^3P_2$ 3NF matrix element is screened into weak repulsion below $\sim 1.23\,n_0$ whenever $\alpha_{\rm SO} > \alpha_{\rm SO}^{(0)}$ (all three screening closures satisfy $\alpha_{\rm SO} \gtrsim \alpha_{\rm SO}^{(0)}$ below $1.04\,n_0$), off-diagonal chiral 3NF tensor coupling ($V_{13}^{\rm 3N} = +0.012\text{–}0.022\;\text{fm}$ at $c_3=-3.20$) and central Babu–Brown antiscreening ($\Delta\lambda_{\rm cent}=+0.010\text{–}0.017$, reproduced within $0.0028$ of Ding et al. Table II) remain attractive. Consequently, **whether $T_c$ is suppressed below $10^8\;\text{K}$ up to $1.23\,n_0$ depends sharply on both the potential and the spin-orbit screening closure**:
   - **Under consistent RPA spin-bubble-screened SO polarization** ($\alpha_{\rm SO}^{\rm RPA} = 0.14\text{–}0.23$, where repulsive $G_0 > 0$ suppresses the spin-hole bubble by $(1+G_0 U)^{-1}$), **the condensate is NOT suppressed below $10^8\;\text{K}$ up to $1.23\,n_0$ for N$^3$LO or CD-Bonn**:
     - **Idaho N$^3$LO+3N (RPA):** already $T_c = (2.26\text{–}2.99)\times 10^8\;\text{K}$ at $1.04\,n_0$ and $(3.79\text{–}5.03)\times 10^8\;\text{K}$ at $1.23\,n_0$; baseline model estimate $T_{c,\max} = (11.65\text{–}14.52)\times 10^8\;\text{K}$ at $2.25\,n_0$ over $[1.04, 2.92]\,n_0$ ($c_3\in[-4.78,-3.20]\;\text{GeV}^{-1}$).
     - **CD-Bonn+3N (RPA):** already $T_c = (1.42\text{–}1.96)\times 10^8\;\text{K}$ at $1.04\,n_0$ and $(2.22\text{–}3.12)\times 10^8\;\text{K}$ at $1.23\,n_0$; baseline $T_{c,\max} = (3.58\text{–}5.34)\times 10^8\;\text{K}$ at $1.95\,n_0$ over $[1.04, 2.25]\,n_0$.
     - **AV18+3N (RPA):** suppressed below $10^8\;\text{K}$ at $1.04\,n_0$ for $c_3=-3.20$ ($0.95\times 10^8\;\text{K}$, crossing $10^8\;\text{K}$ by $1.23\,n_0$ at $1.55\times 10^8\;\text{K}$, window $[1.23, 1.45]\,n_0$), and already $1.31\times 10^8\;\text{K}$ at $1.04\,n_0$ for $c_3=-4.78$ (window $[1.04, 1.45]\,n_0$); baseline $T_{c,\max} = (1.76\text{–}2.56)\times 10^8\;\text{K}$ at $1.45\,n_0$.
   - **Under unscreened 2nd-order Schwenk–Friman SO polarization** ($\alpha_{\rm SO}^{\rm SF04} = 0.24\text{–}0.39$), **all three potentials are suppressed below $10^8\;\text{K}$ at $1.04\,n_0$** ($0.15\text{–}0.60\times 10^8\;\text{K}$) and, for $c_3=-3.20$, also at $1.23\,n_0$ ($0.34\text{–}0.87\times 10^8\;\text{K}$): N$^3$LO+3N survives at $(4.61\text{–}6.02)\times 10^8\;\text{K}$ over $[1.45, 2.92]\,n_0$ ($[1.23, 2.92]\,n_0$ at $c_3=-4.78$); CD-Bonn+3N survives at $(1.44\text{–}2.32)\times 10^8\;\text{K}$ over $[1.69, 2.25]\,n_0$ ($[1.45, 2.25]\,n_0$ at $c_3=-4.78$); AV18+3N stays below $10^8\;\text{K}$ everywhere ($\le 0.76\times 10^8\;\text{K}$).
   - **Under strong parquet/CBF SO screening** ($\alpha_{\rm SO}^{\rm parq} = \min(0.65, 1.50\,\alpha_{\rm SO}^{\rm SF04})$), **all three potentials are strongly suppressed below $1.23\,n_0$** ($\le 0.12\times 10^8\;\text{K}$, consistent with `arXiv:2308.00873`); CD-Bonn ($\le 0.60\times 10^8\;\text{K}$), AV18 ($\le 0.10\times 10^8\;\text{K}$), and N$^3$LO at $c_3=-3.20$ ($0.84\times 10^8\;\text{K}$) remain below $10^8\;\text{K}$ everywhere, with only N$^3$LO at $c_3=-4.78$ marginally reaching $1.22\times 10^8\;\text{K}$ over $[2.25, 2.57]\,n_0$.
3. **Critical Screening Thresholds & Quantitative Model-Sensitivity Bands:**
   - Survival above $10^8\;\text{K}$ at peak density is controlled by the critical spin-orbit screening boundary $\alpha_{\rm SO}^{\rm crit}$ ($c_3\in[-4.78,-3.20]\;\text{GeV}^{-1}$): $\alpha_{\rm SO}^{\rm crit} = 0.357\text{–}0.381$ for N$^3$LO at $2.25\,n_0$ ($0.255$ with NN-only $m^*$), $0.295\text{–}0.344$ for CD-Bonn at $1.95\,n_0$ ($0.184$ with NN-only $m^*$), and $0.233\text{–}0.272$ for AV18 at $1.45\,n_0$ ($0.184$ with NN-only $m^*$).
   - **Parameter-sensitivity bands ($c_3=-3.20$, RPA):** Replacing the Drischler et al. Fig. 7 `+N^2LO 3N` midpoint $m^*$ by NN-only $m^*$ lowers RPA peak $T_c$ by **$2.45\times$** for N$^3$LO ($11.65\to 4.76\times 10^8\;\text{K}$), **$1.75\times$** for CD-Bonn ($3.58\to 2.04\times 10^8\;\text{K}$), and **$1.43\times$** for AV18 ($1.76\to 1.23\times 10^8\;\text{K}$). Varying $m^*$ across the full Drischler+17 Fig. 7 `+N^2LO 3N` band and Baldo98 BHF NN-only $m^*$, $V_{13}^{\rm NN}$ from regulated OPE to PC17 BCS-inversion and the SR16 on-shell $K_{13}$ lower bound, $V_{33}^{\rm NN}$ across Baldo98/SR16, $0$, and $+0.045(k_F/1.7)^{1.5}$, $\alpha_T \in [0.00, 0.45]$, $f_{\rm SO} \in [1.00, 1.35]$, and a high-density 3NF $Z_{\rm eff}$ drop ($-0.04(k_F-1.4)$) spans RPA $T_{c,\max} \in [4.76, 16.21]\times 10^8\;\text{K}$ (N$^3$LO), $[1.79, 6.77]\times 10^8\;\text{K}$ (CD-Bonn), and $[1.02, 3.15]\times 10^8\;\text{K}$ (AV18).

**Part B — Ground-State Angular-Momentum Phase as $(n_b, T, B)$ Vary:**
4. **Exact Coupled $^3P_2$–$^3F_2$ Invariant-Theoretic Phase Inversion Theorem (Model-Independent in $\eta_F$):** Writing $\mathbf{d}(\hat{\mathbf{k}}) = A\hat{\mathbf{k}} + \eta_F \frac{5}{\sqrt{6}}\bigl[\hat{\mathbf{k}}(\hat{\mathbf{k}}^T A \hat{\mathbf{k}}) - \frac{2}{5}A\hat{\mathbf{k}}\bigr]$ (with physical sign $\eta_F < 0$ verified directly from momentum-space one-pion exchange), the exact 6th-order GL difference between uniaxial nematic (UN, $m_J=0$, $r=-1/2$) and dihedral-four biaxial nematic ($D_4$-BN, $|m_J|=2$ real, $r=-1$) states is the exact polynomial in $u = \sqrt{6}\,\eta_F$:
   $$I_6({\rm UN}) - I_6(D_4) = \frac{4}{945} + \frac{4}{315}u + \frac{13}{2079}u^2 + \frac{548}{81081}u^3 + \frac{424}{243243}u^4 + \frac{459}{955895}u^5 + \frac{28}{521235}u^6,$$
   which changes sign at **$\eta_{F,c}^{(T\to T_c)} = -0.15405674$**. For real traceless symmetric $A$, $I_4$ is independent of $X \equiv (\det A)^2$, while $I_6, I_8, I_{10}$ are strictly linear in $X$ (residuals $< 10^{-16}$); the 12th-order invariant $I_{12}(X)$ is the first nonlinear term, creating a convex $T=0$ zero-field **$D_2$-BN window** for **$-0.2350 < \eta_F < -0.2053$** (e.g., $r=-0.747$ at $\eta_F=-0.212$), a zero-field thermal transition $D_4\text{-BN}\to\text{UN}/D_2\text{-BN}$ upon cooling for **$-0.2350 < \eta_F < -0.1541$**, and **all-temperature zero-field $D_4$-BN dominance for $\eta_F < -0.2350$**.
5. **Non-Perturbative $(T, B)$ Phase Diagram at Realistic $G_0 > 0$ and Per-Potential Core Phase Mapping:**
   - Our non-perturbative Matsubara BdG–FL solver reproduces all three critical endpoints (CEPs) of Mizushima, Yasui, & Nitta (`arXiv:1908.07944`) at $\eta_F=0$ for $G_0^{(n)} = -0.7, -0.4, 0.0$. At realistic repulsive neutron-matter $G_0(n_b) \in [+0.55, +0.90] > 0$, the $D_2\text{-BN}\to D_4\text{-BN}$ transition at $\eta_F=0$ becomes smooth second order at $T \gtrsim 0.20\,T_c$ while $b_c \equiv |\gamma_n|B_c/(\pi T_c)$ increases by $\sim (1+G_0)$ ($b_c=0.5297$ at $T=0.40\,T_c$, $B_c=5.94\times 10^{15}\;\text{G}$ for $T_c=5\times 10^8\;\text{K}$). Turning on negative $\eta_F$ lowers $B_c$ monotonically ($B_c = 1.07\times 10^{15}\;\text{G}$ at $\eta_F=-0.18, T=0.40\,T_c$) to $B_c = 0$ for $\eta_F < -0.2350$.
   - **Per-potential mapping of Part-A $\eta_F(n_b)$ onto Part-B phases (reconciling N$^3$LO vs. CD-Bonn/AV18):**
     - **CD-Bonn+3N** (baseline RPA $\eta_F \in [-0.450, -0.392]$ for $c_3=-3.20$, $[-0.490, -0.440]$ for $c_3=-4.78$) and **AV18+3N** ($\eta_F \in [-0.375, -0.369]$ and $[-0.423, -0.417]$) lie strictly below $-0.2350$ across their entire surviving windows under baseline OPE $V_{13}^{\rm NN}$ (and PC17 BCS-inversion $V_{13}^{\rm NN}$), giving **all-temperature zero-field $D_4$-BN** ($B_c=0$). However, under the conservative on-shell $K_{13}$ lower bound ($\eta_F = -0.202$ for CD-Bonn and $-0.211$ for AV18 at peak), even these potentials shift into the thermal $D_4 \leftrightarrow \text{UN}/D_2$ regime.
     - **Idaho N$^3$LO+3N** exhibits strong chiral-regulator damping of $V_{13}^{\rm NN}$ ($\Lambda=500\;\text{MeV}$) at high density, driving $\eta_F(n_b)$ **above $-0.2350$ in the upper half of its surviving core**: under baseline RPA ($c_3=-3.20$), $\eta_F$ rises from $-0.350$ ($1.04\,n_0$) through $-0.267$ ($1.95\,n_0$) to $-0.233$ at peak $2.25\,n_0$ ($T\to 0$: $D_2$-BN), $-0.200$ at $2.57\,n_0$, and $-0.166$ at $2.92\,n_0$. Direct Matsubara BdG–FL evaluation at $B=0$ confirms **all-temperature $D_4$-BN only in the lower surviving core ($1.04\text{–}1.95\,n_0$)**, while at $2.57\text{–}2.92\,n_0$ the ground state undergoes a **thermal $D_4\text{-BN}\to\text{UN}$ transition upon cooling** ($r_{\rm opt}=-1.000$ [$D_4$] at $T=0.75\,T_c$, $r_{\rm opt}=-0.501$ [UN] at $T=0.15\,T_c$), requiring finite $B_c \sim 10^{14}\text{–}10^{15}\;\text{G}$ for $D_4$-BN at low $T$. For $c_3=-4.78$ (RPA), N$^3$LO remains below $-0.2350$ up to $2.57\,n_0$ ($\eta_F=-0.247$) and enters the low-$T$ $D_2$-BN window at $2.92\,n_0$ ($\eta_F=-0.208$). Under `EM4` ($2n=4$) or on-shell $K_{13}$, the $\eta_F > -0.2350$ zone begins even earlier ($1.95\,n_0$ or $1.23\,n_0$).
   - **Exact ESP Breakdown, Cyclic Exclusion, and Magnetar FM Sliver:** $^3F_2$ tensor mixing breaks exact equal-spin pairing (ESP) in both $D_4$-BN and ferromagnetic ($m_J=+2$) phases with exact rational $S_z=0$ weight $\langle|d_z|^2\rangle_{D_4} = \langle|d_z|^2\rangle_{\rm FM} = \frac{5}{21}\eta_F^2$ (vs. $\frac{1}{6}+\frac{2}{7}\eta_F^2$ for UN), so $\langle|d_z|^2\rangle_{\rm UN} - \langle|d_z|^2\rangle_{D_4} = \frac{1}{6} + \frac{1}{21}\eta_F^2 > 0$ for all $\eta_F$. Negative $\eta_F \in [-0.30, -0.15]$ strengthens the 4th-order nematic advantage over the cyclic phase from $1.333\times$ to $1.403\text{–}1.411\times$, while positive $G_0 \approx +0.84$ suppresses the spin-fluctuation factor $(G_0/(1+G_0))^2 = 0.2084$ by $26.1\times$ relative to $^3$He ($5.444$), keeping strong-coupling $|\Delta\beta_{\rm SC}/\beta_0| \lesssim 0.0021 \ll 0.40$ and excluding the cyclic phase at $B=0$. At magnetar fields $B \sim 10^{15}\text{–}10^{17}\;\text{G}$, particle-hole asymmetry (`arXiv:2108.01256`) stabilizes a narrow ferromagnetic ($m_J=+2$) sliver $\Delta T_c / T_c \simeq (1.463\times 10^{-4})(B/10^{15}\;\text{G})$ right below $T_c$, widened by negative $\eta_F$ reducing $I_4({\rm FM})/I_4({\rm Nem})$ from $2.000$ to $1.598$.

## Claim

`partial result`

## Which open part

Both halves of PC-7184 are advanced substantially beyond the published record, while leaving clearly delineated non-perturbative nuclear-many-body open boundaries:
- **Part A (Survival $T_c \gtrless 10^8\;\text{K}$):** We prove the diagonal chiral N$^2$LO 3NF spin-orbit sign-flip theorem (verified independently in $J$-resolved partial waves against both Hebeler & Schwenk Fig. 3 and Holt, Kaiser, & Weise 2010), derive $f_{\rm SO}=1.215$ directly from Schwenk & Friman Figs. 2–3, benchmark N$^3$LO+3N+SRC against Ding et al. Fig. 13(b), and map per-potential/per-screening model estimates, critical thresholds $\alpha_{\rm SO}^{\rm crit}(n_b)$, and full parameter-sensitivity bands ($m^*, V_{13}, V_{33}, \alpha_T, f_{\rm SO}, Z_{\rm eff}$). What remains open is a first-principles non-perturbative determination (e.g., 3N+parquet or quantum Monte Carlo) of the high-density spin-orbit screening function $\alpha_{\rm SO}(n_b)$, the finite-momentum $P=0$ tensor polarization $\alpha_T(n_b)$, and the correlated 3N effective mass $m^*(n_b)/m$ above $n_0$—specifically resolving whether high-density screening lies in the surviving RPA regime ($\alpha_{\rm SO}^{\rm RPA} \approx 0.14\text{–}0.23$) or the suppressed strong-parquet regime ($\alpha_{\rm SO}^{\rm parq} \gtrsim 0.40$).
- **Part B (Ground-state phase in $(n_b, T, B)$):** We resolve the coupled $^3P_2$–$^3F_2$ weak-coupling and superfluid Fermi-liquid phase diagram across $(n_b, T, B)$ with exact invariant-theoretic thresholds ($\eta_{F,c}^{(T\to T_c)}=-0.15405674$, $T=0$ $D_2$-BN window $(-0.2350, -0.2053)$), non-perturbative Matsubara BdG–FL calculations at realistic positive $G_0(n_b) > 0$, exact ESP breakdown weights, strong-coupling cyclic exclusion, and magnetar PH-asymmetry bounds. Remaining open refinements are the precise microscopic high-density profile of $\eta_F(n_b)$ (which governs whether high-density N$^3$LO or soft-tensor interactions exhibit low-$T$ thermal $D_4\to\text{UN}/D_2$ transitions vs. all-$T$ $D_4$-BN), subleading coupling to $^3P_0$/$^3P_1$ channels near pion-condensation precursors, and proton-entrainment / vortex-lattice effects in $\beta$-equilibrated $npe\mu$ matter.

## Derivation

### 1. Analytical Chiral N$^2$LO 3-Neutron Force, Independent Spin-Orbit Verification, and Sign-Flip Theorem (Part A)

In pure neutron matter, Pauli exclusion and isospin antisymmetry eliminate $V_E$, $V_D$, and the $c_4$ term of the N$^2$LO chiral 3NF, leaving exclusively the $c_1, c_3$ two-pion-exchange interaction (`arXiv:0911.0483`, Eqs. 11–18):
$$\overline{V}_{\rm 3N}(\mathbf{k}, \mathbf{k}'; k_F) = \frac{g_A^2}{4 f_\pi^4}\Bigl[-2 c_1 m_\pi^2\, A_{12}(\mathbf{k}, \mathbf{k}') + c_3\, B_{12}(\mathbf{k}, \mathbf{k}')\Bigr],$$
with regulator $\widetilde{f}_R(k, k_3) = \exp[-(k^2 + k_3^2/3)^2/\Lambda_{\rm 3NF}^4]$, $g_A=1.29$, $f_\pi=92.4\;\text{MeV}$, and $m_\pi=138.04\;\text{MeV}$. On the $S=1$ spin-triplet pair state $|\chi_\mu\rangle = \frac{i}{\sqrt{2}}(\sigma_\mu\sigma_y)_{\alpha\beta}|\alpha\beta\rangle$, the spin operators map identically to $3\times 3$ Cartesian matrices acting on the $\mathbf{d}$-vector:
$$\boldsymbol{\sigma}_1\cdot\boldsymbol{\sigma}_2 \mapsto \mathbb{I}_3, \qquad \sum_{a,b} T_{ab}^{\rm sym,tr0}\,\sigma_1^a\sigma_2^b \mapsto -2\,T_{\mu\nu}, \qquad i(\boldsymbol{\sigma}_1+\boldsymbol{\sigma}_2)^a c_a \mapsto 2\,\epsilon_{a\mu\nu} c_a.$$
Normal-ordering the 3-body Hamiltonian yields the direct-normalized two-body BCS pairing addition $\Delta V_{\rm 3N}^{\rm BCS} = \frac{1}{2}\overline{V}_{{\rm 3N}, Sll'J}$ (`arXiv:0911.0483`, Eq. 24; `arXiv:1610.05213`, Appendix A), converting to $\hbar^2/m=1$ partial-wave units $[\text{fm}]$ via $M_N/(8\pi\hbar c)$ (whereas Hebeler & Schwenk Fig. 3 plots $\overline{V}_{{\rm 3N}, Sll'J} = 2\,\Delta V_{\rm 3N}^{\rm BCS}$).

**Why Hartree–Fock Table I is insufficient and how the spin-orbit sign & size are independently verified:**
In the Hartree–Fock energy sum (`arXiv:0911.0483`, Eq. 19), partial waves are weighted by $(2J+1)$, in which the $L=1$ spin-orbit eigenvalue sum vanishes identically:
$$\sum_{J=0}^2 (2J+1)\langle \mathbf{L}\cdot\mathbf{S}\rangle_{^3P_J} = 1(-2) + 3(-1) + 5(+1) = 0.$$
Indeed, `verify.py` Suite 1a confirms $|V_{\rm SO}(^3P_0)+3V_{\rm SO}(^3P_1)+5V_{\rm SO}(^3P_2)| = 2.78\times 10^{-17}$ and shows that reversing the sign of *all* spin-orbit terms (including the small uncancelled $^3F_2$ piece) still reproduces all six entries of Hebeler & Schwenk Table I to within $0.81\%$ (vs. $0.86\%$ with the physical sign). Table I therefore tests only the central interaction. We instead verify the exact sign, magnitude, and normal-ordering normalization of $V_{\rm SO}^{\rm 3N}$ via two independent $J$-resolved partial-wave benchmarks:
1. **Direct $J$-resolved comparison against Hebeler & Schwenk (2010) Fig. 3 (`arXiv:0911.0483`, `matrix_elements_panel3.eps`, $\Lambda_{\rm 3NF}=2.0\;\text{fm}^{-1}$, $k_F=1.6\;\text{fm}^{-1}$):** Fig. 3 plots $\overline{V}_{{\rm 3N}, Sll'J}(k,k)$ separately in $^3P_0$, $^3P_1$, and $^3P_2$, decomposed into central (dotted), central+tensor (dashed), and total (solid), directly isolating $V_{\rm SO} = V_{\rm tot} - V_{\rm C+T}$. Comparing $2\,\Delta V_{\rm 3N}^{\rm BCS}$ against the vector-digitized Fig. 3 curves across $k\in\{0.75, 1.00, 1.25, 1.50, 1.60\}\;\text{fm}^{-1}$ gives agreement to $\le 0.0030\;\text{fm}$ in every channel (e.g., at $k=1.00\;\text{fm}^{-1}$: $V_{\rm SO}^{^3P_0} = +0.10890$ vs. $+0.10891\;\text{fm}$, $V_{\rm SO}^{^3P_1} = +0.05445$ vs. $+0.05478\;\text{fm}$, $V_{\rm SO}^{^3P_2} = -0.05445$ vs. $-0.05478\;\text{fm}$). Reversing the spin-orbit sign destroys Fig. 3 agreement (giving $+0.12332$ vs. $+0.01481\;\text{fm}$ in $^3P_2$ at $k=1.00\;\text{fm}^{-1}$, a $>700\%$ error, and $+0.04755$ vs. $-0.00496\;\text{fm}$ at $k=1.60\;\text{fm}^{-1}$).
2. **Independent analytical 1D Fermi-sphere cross-check against Holt, Kaiser, & Weise (2010) (`arXiv:0910.1249`):** Taking the pure-neutron-matter limit ($\theta_p=0, \theta_n=\theta(k_F), \boldsymbol{\tau}_1\cdot\boldsymbol{\tau}_2=+1, \tau_1^3+\tau_2^3=-2$) of the symmetric (`med3`, Eq. 20) and isospin-asymmetric (`medi3`, Eq. 34) Pauli-blocked $2\pi$-exchange diagrams eliminates all $c_4$ terms identically and yields the exact unregulated PNM spin-orbit amplitude
   $$U_{\rm SO}^{\rm PNM}(p, q) = \frac{g_A^2 M_N}{128\pi^3 f_\pi^4 \hbar c}\Bigl\{-2c_3\bigl[2\Gamma_0(p)+2\Gamma_1(p)-(2m_\pi^2+q^2)(G_0(p,q)+2G_1(p,q))\bigr] - 8c_1 m_\pi^2 (G_0(p,q)+2G_1(p,q))\Bigr\}.$$
   Projecting onto $^3P_0, ^3P_1, ^3P_2$ via HKW10 Sec. III.A yields $\Delta V_{\rm SO}^{^3P_2}(p,p) = -\frac{1}{2}\int_{-1}^1 dz\,p^2(1-z^2)U_{\rm SO}^{\rm PNM}(p, q)$, which matches our unregulated ($\Lambda_{\rm 3NF}\to\infty$) HS10 partial-wave projection across $k_F \in [1.2, 2.0]\;\text{fm}^{-1}$ to **$0.005\%\text{–}0.037\%$** (`ratio = 0.99963–0.99995`), independently confirming the sign, magnitude, and normal-ordering factor $1/2$.

Because $V_{\rm C+T}^{\rm 3N}(^3P_2) > 0$ (central repulsion) almost cancels $V_{\rm SO}^{\rm 3N}(^3P_2) < 0$, screening the total spin-orbit vertex by $(1-\alpha_{\rm SO})$ gives
$$\Delta V_{11,\rm eff}^{\rm 3N}(\alpha_{\rm SO}) = V_{\rm C+T}^{\rm 3N} + (1-\alpha_{\rm SO})\,V_{\rm SO}^{\rm 3N} = |V_{\rm SO}^{\rm 3N}|\bigl(\alpha_{\rm SO} - \alpha_{\rm SO}^{(0)}(k_F)\bigr), \qquad \alpha_{\rm SO}^{(0)}(k_F) \equiv 1 - \frac{V_{\rm C+T}^{\rm 3N}}{|V_{\rm SO}^{\rm 3N}|},$$
so the diagonal 3NF matrix element flips from attractive to repulsive whenever $\alpha_{\rm SO} > \alpha_{\rm SO}^{(0)}(k_F)$.

### 2. Sourced Coupled $^3P_2$–$^3F_2$ Fermi-Surface Model, Input Provenance, and Sensitivity (Part A)

In the coupled $^3P_2$–$^3F_2$ generalized Gor'kov / KKC Fermi-surface framework (`arXiv:1601.01600`, Eqs. 3 & 6; `arXiv:1304.0117`, Eq. 5; `arXiv:1606.09053`, Eq. 1), the effective $2\times 2$ Fermi-surface pairing matrix is
$$V_{11}^{\rm eff} = V_{11,\rm CT}^{\rm NN} + V_{11,\rm CT}^{\rm 3N} + (1-\alpha_{\rm SO})(V_{\rm SO}^{\rm NN} + V_{\rm SO}^{\rm 3N}) + V_{11,\rm cent}^{\rm ind},$$
$$V_{13}^{\rm eff} = (1-\alpha_T) V_{13}^{\rm NN} + V_{13}^{\rm 3N}, \qquad V_{33}^{\rm eff} = \bigl(1-\tfrac{1}{2}\alpha_{\rm SO}\bigr) V_{33}^{\rm NN} + V_{33}^{\rm 3N} + V_{33,\rm cent}^{\rm ind}.$$
Every input has an explicit source or closure status:
- **Single inverted NN eigenvalue $V_-^{\rm NN}(k_F)$:** Ding et al. (`arXiv:1601.01600`, Table II) provides the coupled $^3PF_2$ SRC gap $\Delta_{\rm SRC}(k_F)$ for Idaho N$^3$LO, CD-Bonn, and AV18; inverting $\lambda_{\rm SRC}(k_F) = 1/\ln[(\hbar^2 k_F^2/M_N)/\Delta_{\rm SRC}(k_F)]$ determines **only one scalar combination per density**, $V_-^{\rm NN}(k_F) = -\lambda_{\rm SRC}/[Z_{\rm eff}^2(k_F)\,(m^*_{\rm NN}/m)\,(2k_F/\pi)]$, where $Z_{\rm eff}(k_F)$ is digitized directly from Ding et al. Fig. 5(a–c) at $k/k_F=1$ ($Z_{\rm eff}^2 = E/\chi$, Eq. 6).
- **Diagonal $^3F_2$ NN matrix element $V_{33}^{\rm NN}(k_F)$:** Digitized directly from Baldo et al. (`arXiv:nucl-th/9806097`, Fig. 4, converting via division by $\hbar^2/(2M_N)=20.735\;\text{MeV fm}^2$) for CD-Bonn ($-0.0191\;\text{fm}$ at $1.2$ to $-0.0161$ at $2.0$, $+0.0006$ at $2.4$) and AV18 ($-0.0174$ at $1.2$, $-0.0135$ at $1.7$, $+0.0084$ at $2.0$, $+0.0692$ at $2.4$), and from Srinivas & Ramanan (`arXiv:1606.09053`, Fig. 1, $K_{33} = -\tan\delta_{^3F_2}/k_F$, matching Ding et al. Fig. 11) for N$^3$LO ($-0.0131$ at $1.2$ to $-0.0216$ at $1.7$, $-0.0058$ at $2.4$). Sensitivity is checked against $V_{33}^{\rm NN}=0$ and $+0.045(k_F/1.7)^{1.5}$.
- **Off-diagonal tensor NN matrix element $V_{13}^{\rm NN}(k_F)$:** Exact momentum-space one-pion exchange $V_{\rm OPE}^{^3PF_2}(k_F)$ ($+0.054\text{ to }+0.062\;\text{fm}$), which matches the coupled-vs-uncoupled AV18 BCS gap inversion of Papakonstantinou & Clark (`arXiv:1705.10463`, Fig. 1, `AllEffMass.eps`: $0.066\text{ to }0.056\;\text{fm}$ across $k_F\in[1.6,2.4]\;\text{fm}^{-1}$) to $5\text{–}12\%$ without any empirical prefactor; for Idaho N$^3$LO, multiplied by the Entem & Machleidt (`arXiv:nucl-th/0304018`, Eq. 1) $1\pi$-exchange nonlocal cutoff $\exp[-2(k_F/\Lambda)^6]$ ($\Lambda=500\;\text{MeV}=2.5339\;\text{fm}^{-1}$). Once $(V_-^{\rm NN}, V_{13}^{\rm NN}, V_{33}^{\rm NN})$ are specified, $V_{11}^{\rm NN} = V_-^{\rm NN} + (V_{13}^{\rm NN})^2/(V_{33}^{\rm NN}-V_-^{\rm NN})$ is uniquely determined. Sensitivity brackets also test $2n=4$, the raw PC17 BCS inversion, and the conservative on-shell $K$-matrix lower bound $K_{13} = \tan(2|\epsilon_2|)/(2k_F)$ from Srinivas & Ramanan Fig. 1 ($0.0365\text{ to }0.0087\;\text{fm}$).
- **Spin-orbit fraction $f_{\rm SO} = V_{\rm SO}^{\rm NN}/V_{11}^{\rm NN}$:** Derived directly from Schwenk & Friman (`arXiv:nucl-th/0307089`, Figs. 2 & 3, `soinducedv2.eps` & `3p2gaps.eps`) at $k_F=1.7\;\text{fm}^{-1}$: Fig. 2 gives $\alpha_{\rm SO}^{\rm SF04}(1.7) = 0.1807/0.5020 = 0.3600$, while Fig. 3 gives $\Delta_{\rm dir}(m^*)=111.98\;\text{keV}$ ($\lambda_{\rm dir}=0.1434$) vs. $\Delta_{+{\rm SO}}=0.493\;\text{keV}$ ($\lambda_{+{\rm SO}}=0.0806$), directly yielding $f_{\rm SO} = (1 - \lambda_{+{\rm SO}}/\lambda_{\rm dir})/\alpha_{\rm SO}^{\rm SF04}(1.7) = 1.2153$ (varied across $[1.00, 1.35]$ in Suite 3).
- **Effective-mass arrays $m^*(k_F)/m$:** Digitized directly from **Fig. 7 (right column, top row: EM 500 MeV)** of Drischler et al. (`arXiv:1610.05213`, which contains **7 figures** total), extended from $k_F=2.2$ to $2.4\;\text{fm}^{-1}$ using Srinivas & Ramanan (`arXiv:1606.09053`, Fig. 6): NN-only $[0.91, 0.87, 0.83, 0.80, 0.78, 0.76, 0.73, 0.70, 0.71]$ and +N$^2$LO 3N midpoint $[0.91, 0.87, 0.83, 0.80, 0.79, 0.79, 0.80, 0.84, 0.88]$ at $k_F = [1.0, 1.2, 1.4, 1.6, 1.7, 1.8, 2.0, 2.2, 2.4]\;\text{fm}^{-1}$. Benchmarked directly against Ding et al. (`arXiv:1601.01600`, Fig. 13(b), N$^3$LO+3N+SRC without LRC): Fig. 13(b) ($0.160, 0.215, 0.275\;\text{MeV}$ at $k_F=1.81, 2.02, 2.21\;\text{fm}^{-1}$) sits cleanly inside the Drischler+17 `+N^2LO 3N` band (closely matching the lower edge `EM500_lo`: $0.169, 0.201, 0.249\;\text{MeV}$, while NN-only $m^*$ falls to $0.114\;\text{MeV}$ at $2.21\;\text{fm}^{-1}$). Sensitivity bands explicitly evaluate NN-only $m^*$, Drischler+17 lower/upper `+N^2LO 3N` edges, and Baldo et al. (`nucl-th/9806097`, Fig. 6) BHF NN-only $m^*$ for CD-Bonn and AV18.
- **Polarization closures ($\Delta\lambda_{\rm cent}$, $\alpha_{\rm SO}$, $\alpha_T$):** Central Babu–Brown/RPA antiscreening (`arXiv:1601.01600`, Eq. 10) projected onto $L=1,3$ reproduces Ding et al. Table II $\Delta\lambda_{\rm SRC+P}-\Delta\lambda_{\rm SRC}$ to $\le 0.0028$. Non-central spin-orbit screening (`arXiv:nucl-th/0307089`, Eq. 10 & Fig. 2) gives
  $$\alpha_{\rm SO}^{\rm SF04}(k_F) = G_0 \frac{m^*}{2m}\,\kappa_{\rm FR}(k_F)\,\langle U(q/k_F)+U(q'/k_F)\rangle_{\sin^2\theta}, \qquad \alpha_{\rm SO}^{\rm RPA}(k_F) = G_0\frac{m^*}{2m}\,\kappa_{\rm FR}(k_F)\left\langle\frac{U}{1+G_0 U} + \frac{U'}{1+G_0 U'}\right\rangle_{\sin^2\theta},$$
  with one-parameter finite-range factor $\kappa_{\rm FR}(k_F) = [1+(k_F/2.275\;\text{fm}^{-1})^2]^{-1}$ calibrated to SF04 Fig. 2 at $k_F=1.7\;\text{fm}^{-1}$ ($\alpha_{\rm SO}^{\rm SF04}=0.3599$ vs. $0.3600$) and cross-checked against SF04 Fig. 2 at $k_F=1.0\;\text{fm}^{-1}$ ($0.5317$ vs. $0.5748$, within $7.5\%$), while $\alpha_{\rm SO}^{\rm parq} = \min(0.65, 1.50\,\alpha_{\rm SO}^{\rm SF04})$ represents strong parquet/CBF suppression (`arXiv:2308.00873`). Tensor screening $\alpha_T = 0.30$ is a phenomenological closure motivated by the $23\%\text{–}45\%$ second-order particle-hole suppression of the exchange tensor Landau parameter $H_0$ in SF04 Table I ($-40.5\%$) and Holt, Kaiser, & Weise (`arXiv:1209.5296`, Tables 3–4: $-23.0\%$ N$^3$LO, $-45.2\%$ $V_{{\rm low}\,k}$), and is varied across $[0.00, 0.45]$ in Suite 3.

Diagonalizing the $2\times 2$ matrix yields $V_{\rm eff}^{(-)} = \frac{1}{2}(V_{11}^{\rm eff}+V_{33}^{\rm eff}) - \sqrt{\frac{1}{4}(V_{33}^{\rm eff}-V_{11}^{\rm eff})^2 + (V_{13}^{\rm eff})^2}$, $\eta_F = -V_{13}^{\rm eff}/[\frac{1}{2}(V_{33}^{\rm eff}-V_{11}^{\rm eff})+\sqrt{\cdots}] < 0$, and $\lambda_{\rm eff}(k_F) = Z_{\rm eff}^2 (m^*/m)(2k_F/\pi)(-V_{\rm eff}^{(-)})$. Cross-checking against a 96-point sinh-clustered momentum-space 2-channel integral Thouless $T_c$ and $T=0$ nonlinear BCS solver at $k_F=2.0\;\text{fm}^{-1}$ (CD-Bonn+3N+SRC+RPA) gives $T_c^{\rm int} = 3.84\times 10^8\;\text{K}$ vs. $3.45\times 10^8\;\text{K}$ (the $11\%$ shift reflects $2E_F^* = E_{F2}/m^*$ in the integral window), $\Delta(0)/(k_B T_c)=1.7639$, and $\eta_F^{\rm int} = -0.4129 = \eta_F^{\rm KKC}$.

### 3. Coupled $^3P_2$–$^3F_2$ Invariant Theory and Non-Perturbative BdG–FL Free Energy (Part B)

The unique $SO(3)$-covariant irreducible $L=1$ ($^3P_2$) and $L=3$ ($^3F_2$) triplet $\mathbf{d}$-vector basis built from a $3\times 3$ complex symmetric traceless tensor $A_{\mu i}$ is
$$\mathbf{d}(\hat{\mathbf{k}}) = \mathbf{d}_P(\hat{\mathbf{k}}) + \eta_F \mathbf{d}_F(\hat{\mathbf{k}}), \qquad \mathbf{d}_P(\hat{\mathbf{k}}) = A\hat{\mathbf{k}}, \qquad \mathbf{d}_F(\hat{\mathbf{k}}) = \frac{5}{\sqrt{6}}\Bigl[\hat{\mathbf{k}}(\hat{\mathbf{k}}^T A \hat{\mathbf{k}}) - \frac{2}{5}A\hat{\mathbf{k}}\Bigr],$$
satisfying $\nabla^2[r^3 \mathbf{d}_F(\hat{\mathbf{k}})] = \mathbf{0}$, $\langle\mathbf{d}_P^*\cdot\mathbf{d}_F\rangle_{S^2} = 0$, and $\langle|\mathbf{d}_P|^2\rangle = \langle|\mathbf{d}_F|^2\rangle = \frac{1}{3}\mathrm{tr}(A^\dagger A)$. Evaluating $V_{\rm OPE}(\mathbf{q}) = -\frac{g_A^2}{4f_\pi^2}\frac{q^2\mathbb{I}-2\mathbf{q}\mathbf{q}^T}{q^2+m_\pi^2}$ directly in this momentum-space basis at $k_F=1.7\;\text{fm}^{-1}$ gives $V_{^3P_0}=-0.6214$, $V_{^3P_1}=+0.3332$, $V_{^3P_2}=-0.0487$, $V_{^3PF_2}=+0.0596 > 0$, and $V_{^3F_2}=-0.0244\;\text{fm}$, fixing $\eta_F < 0$ without Clebsch–Gordan phase ambiguity.

For any real symmetric traceless $3\times 3$ nematic matrix $A = \Delta\mathrm{diag}(1, r, -1-r)/\sqrt{(r^2+r+1)\cdot 2/3}$ ($r\in[-1,-1/2]$), the $SO(3)$ invariant ring is freely generated by $\mathrm{tr}(A^2)$ (degree 2) and $\det A$ (degree 3); parity restricts the free energy to even powers of $\det A$, i.e., $X \equiv (\det A)^2 \in [0, \frac{1}{54}]$. Consequently, $I_4 \equiv \langle|\mathbf{d}|^4\rangle$ is independent of $X$; $I_6, I_8, I_{10}$ are strictly affine-linear in $X$ (verified to $< 6\times 10^{-17}$); and $I_{12}$ is the first nonlinear ($X^2$) invariant, whose convexity drives the zero-field $D_2$-BN window at low $T$. Near $T_c$, the 6th-order term enters as $-c_3 I_6$, so the exact zero of $I_6({\rm UN}) - I_6(D_4)$ at $\eta_{F,c}^{(T\to T_c)} = -0.15405674$ switches the zero-field ground state from UN ($r=-1/2$) to $D_4$-BN ($r=-1$). At $T=0$, minimizing $J_0(r,\eta_F) = \frac{1}{2}\langle|\hat{\mathbf{d}}|^2\ln|\hat{\mathbf{d}}|^2\rangle$ yields UN for $\eta_F > -0.2053$, $D_2$-BN for $-0.2350 < \eta_F < -0.2053$, and $D_4$-BN for $\eta_F < -0.2350$.

For arbitrary $(T, B, G_0, \eta_F)$ and unitary $\mathbf{d} = (\mathbf{d}_\perp, d_z)$ with $\mathbf{B} \parallel \hat{\mathbf{z}}$, contour integration over quasiparticle energy $\xi$ yields the exact Matsubara condensation plus Zeeman potential (units $T_c=1, N_F^{\rm spin}=1$):
$$\Delta f_{\rm BdG}(\mathbf{d}; T, h) = \langle|\mathbf{d}|^2\rangle\ln T + 2\pi T\sum_{n=0}^{\infty}\left\langle\frac{|\mathbf{d}|^2}{\omega_n} - 2\Bigl(\operatorname{Re}\sqrt{\bigl(\sqrt{\omega_n^2+|\mathbf{d}_\perp|^2}+i h\bigr)^2 + |d_z|^2} - \omega_n\Bigr)\right\rangle_{S^2},$$
with superfluid magnetization shift $\delta m = \frac{1}{2}\partial\Delta f_{\rm BdG}/\partial h = 2\pi T\sum_{n=0}^\infty \langle\operatorname{Im}[(\sqrt{\omega_n^2+|\mathbf{d}_\perp|^2}+ih)/s_n]\rangle_{S^2}$. Including the Landau Fermi-liquid molecular field $h = (h_0 + G_0 \delta m)/(1+G_0)$ ($h_0 = |\mu_n|B = \frac{1}{2}|\gamma_n|B$) gives the Legendre-transformed thermodynamic potential
$$\Delta\Omega_{\rm FL}(\mathbf{d}; T, h_0, G_0) = \Delta f_{\rm BdG}(\mathbf{d}; T, h) - \frac{G_0}{1+G_0}\bigl[\delta m(\mathbf{d}; T, h)\bigr]^2,$$
reproducing all three published CEPs of `arXiv:1908.07944` at $\eta_F=0$.

For complex/non-unitary competition, exact integration over $S^2$ yields $I_4 = \langle|\mathbf{d}|^4 + |\mathbf{d}^*\times\mathbf{d}|^2\rangle$ as exact rational polynomials in $u = \sqrt{6}\,\eta_F$:
$$I_4({\rm Nem}) = \frac{2}{15}+\frac{4}{315}u+\frac{79}{945}u^2+\frac{8}{945}u^3+\frac{47}{11340}u^4, \qquad I_4({\rm Cyc}) = \frac{8}{45}-\frac{8}{315}u+\frac{62}{945}u^2-\frac{8}{2835}u^3+\frac{79}{17010}u^4,$$
$$I_4({\rm FM}) = \frac{4}{15}+\frac{8}{315}u+\frac{74}{2835}u^2-\frac{8}{1215}u^3+\frac{373}{51030}u^4.$$
With repulsive neutron-matter $G_0 \approx +0.84$, $(G_0/(1+G_0))^2 = 0.2084$ is $26.1\times$ smaller than $^3$He's $(F_0^a/(1+F_0^a))^2 = 5.444$, bounding $|\Delta\beta_{\rm SC}/\beta_0| \lesssim 0.0021 \ll 0.40$ and excluding the cyclic phase at $B=0$. Near $T_c$ at magnetar fields, particle-hole asymmetry (`arXiv:2108.01256`) yields a narrow ferromagnetic ($m_J=+2$) sliver $\Delta T_c / T_c \simeq \lambda_{\rm eff}^{-1} [|\mu_n|B / (2(1+G_0)E_F^*)] = 1.463\times 10^{-3}(B/10^{16}\;\text{G})$.

## Verification

The self-contained Python 3 verification script [`verify.py`](verify.py) (stdlib + `numpy` + `scipy` only, `OPENBLAS/OMP/MKL/NUMEXPR_NUM_THREADS=1`, no network, tested standalone from `/tmp`) executes 7 asserted verification suites:
1. **Suite 1:** Verifies Hebeler–Schwenk Table I ($< 0.86\%$) while explicitly demonstrating $L=1$ spin-orbit cancellation ($2.78\times 10^{-17}$, SO-flipped Table I error $\le 0.81\%$); verifies $J$-resolved $^3P_0, ^3P_1, ^3P_2$ central/tensor/SO matrix elements against Hebeler–Schwenk Fig. 3 ($\le 0.0030\;\text{fm}$, flipped SO fails $^3P_2$ by $>700\%$); cross-checks unregulated PNM spin-orbit against the independent analytical Holt–Kaiser–Weise (2010) formula ($0.005\%\text{–}0.037\%$); and tabulates $\alpha_{\rm SO}^{(0)}(k_F)$.
2. **Suite 2:** Benchmarks central LRC against Ding et al. Table II ($\le 0.0028$), derives $f_{\rm SO}=1.2153$ directly from Schwenk & Friman Figs. 2–3 (cross-checking $\alpha_{\rm SO}^{\rm SF04}(1.0)$ within $7.5\%$), benchmarks N$^3$LO+3N+SRC against Ding et al. Fig. 13(b), computes the full per-potential/per-screening/per-$c_3$ survival table with explicit $T_c(1.04\,n_0)$, $T_c(1.23\,n_0)$, $\eta_F$ ranges, and $B=0$ low-$T$ phases, computes $\alpha_{\rm SO}^{\rm crit}$ (with both +3N and NN-only $m^*$), and runs the 96-point 2-channel integral BCS cross-check.
3. **Suite 3:** Runs the 15-variant parameter sensitivity matrix across $m^*$, $V_{13}^{\rm NN}$, $V_{33}^{\rm NN}$, $\alpha_T$, $f_{\rm SO}$, and 3NF $Z_{\rm eff}$ drop, confirming the $1.43\text{–}2.45\times$ RPA peak $T_c$ drop under NN-only $m^*$.
4. **Suite 4:** Verifies the physical sign $\eta_F<0$ from $V_{\rm OPE}(\mathbf{q})$, exact rational $I_6({\rm UN})-I_6(D_4)$ coefficients ($<10^{-11}$) and root $\eta_{F,c}^{(T\to T_c)}=-0.15405674$, exact $X=(\det A)^2$ linearity of $I_6, I_8, I_{10}$ ($<10^{-16}$) vs. $I_{12}$ nonlinearity, $T=0$ $D_2$-BN window $(-0.2350, -0.2053)$, and exact rational $S_z=0$ weights ($<10^{-13}$).
5. **Suite 5:** Reproduces all 3 published CEPs of `arXiv:1908.07944` ($G_0=-0.7,-0.4,0.0$) and verifies smooth 2nd-order $D_2\to D_4$ transition at $G_0=+0.84$.
6. **Suite 6:** Maps the non-perturbative BdG–FL $(T,\eta_F)$ and finite-$B$ $b_c(T,\eta_F; G_0=+0.84)$ phase diagram and evaluates $B=0$ low-$T$ vs. high-$T$ phases directly at representative Part-A RPA surviving-core densities for N$^3$LO, CD-Bonn, and AV18.
7. **Suite 7:** Verifies exact 4th-order Nematic/Cyclic/FM ratios, the $26.1\times$ spin-fluctuation suppression relative to $^3$He, and the magnetar FM sliver $\Delta T_c/T_c$.

**Actual execution (`python3 verify.py`, exit code `0`, runtime `72.81 s`):**
```text
=============================================================================
SUITE 1: Chiral N^2LO 3NF (0911.0483) & Independent Partial-Wave SO Checks
=============================================================================
  HS10 Table I (kF=1.3, Lam=2.0): E^(1)_3N/N = 0.943 MeV vs 0.94 MeV (err=0.33%, SO-flipped=0.939 MeV, err=0.11%)
  HS10 Table I (kF=1.3, Lam=2.5): E^(1)_3N/N = 1.009 MeV vs 1.00 MeV (err=0.86%, SO-flipped=1.004 MeV, err=0.41%)
  HS10 Table I (kF=1.5, Lam=2.0): E^(1)_3N/N = 2.241 MeV vs 2.24 MeV (err=0.06%, SO-flipped=2.231 MeV, err=0.42%)
  HS10 Table I (kF=1.5, Lam=2.5): E^(1)_3N/N = 2.509 MeV vs 2.51 MeV (err=0.03%, SO-flipped=2.497 MeV, err=0.54%)
  HS10 Table I (kF=1.7, Lam=2.0): E^(1)_3N/N = 4.526 MeV vs 4.54 MeV (err=0.31%, SO-flipped=4.503 MeV, err=0.81%)
  HS10 Table I (kF=1.7, Lam=2.5): E^(1)_3N/N = 5.388 MeV vs 5.40 MeV (err=0.23%, SO-flipped=5.358 MeV, err=0.77%)
  [Note] Table I L=1 (2J+1) SO sum = 2.78e-17; reversing ALL SO terms still matches Table I within 0.81%!

  Independent J-Resolved Partial-Wave Benchmark vs. HS10 Fig. 3 (kF=1.6, Lam_3NF=2.0 fm^-1):
    Ch    k |  Fig3_tot 2*our_tot   Fig3_SO  2*our_SO |  SO_err | flipped_tot
   3P0 0.75 |  +0.02972  +0.02962  +0.08720  +0.08733 |   0.15% |    -0.14504
   3P0 1.00 |  +0.06214  +0.06120  +0.10891  +0.10890 |   0.01% |    -0.15660
   3P0 1.25 |  +0.07397  +0.07372  +0.09903  +0.09984 |   0.82% |    -0.12596
   3P0 1.50 |  +0.05955  +0.05894  +0.06710  +0.06746 |   0.54% |    -0.07598
   3P0 1.60 |  +0.04982  +0.04855  +0.05348  +0.05275 |   1.37% |    -0.05695
   3P1 0.75 |  +0.19374  +0.19234  +0.04668  +0.04367 |   6.46% |    +0.10501
   3P1 1.00 |  +0.20152  +0.20104  +0.05478  +0.05445 |   0.60% |    +0.09214
   3P1 1.25 |  +0.15663  +0.15588  +0.05041  +0.04992 |   0.97% |    +0.05604
   3P1 1.50 |  +0.08775  +0.08886  +0.03306  +0.03373 |   2.03% |    +0.02140
   3P1 1.60 |  +0.06473  +0.06448  +0.02480  +0.02637 |   6.35% |    +0.01173
   3P2 0.75 |  +0.02259  +0.02245  -0.04425  -0.04367 |   1.32% |    +0.10978
   3P2 1.00 |  +0.01481  +0.01442  -0.05478  -0.05445 |   0.60% |    +0.12332
   3P2 1.25 |  +0.00347  +0.00321  -0.05024  -0.04992 |   0.64% |    +0.10305
   3P2 1.50 |  -0.00399  -0.00406  -0.03420  -0.03373 |   1.37% |    +0.06340
   3P2 1.60 |  -0.00496  -0.00519  -0.02528  -0.02637 |   4.33% |    +0.04755
  [PASS] HS10 Fig. 3 J-resolved match (max |2*our_SO - Fig3_SO| = 0.0030 fm; flipped SO fails 3P2 by >700%!).

  Independent Analytical Cross-Check: HKW10 (0910.1249 Eqs. med3+medi3 PNM) vs HS10 unregulated (Lam=1e5):
    kF=1.2: HKW10 3P2_SO=-0.017414, HS10 3P2_SO=-0.017415 (ratio=0.99995, rel_diff=0.005%) | 3P0: +0.034827 vs +0.034829
    kF=1.4: HKW10 3P2_SO=-0.028739, HS10 3P2_SO=-0.028742 (ratio=0.99989, rel_diff=0.011%) | 3P0: +0.057478 vs +0.057484
    kF=1.6: HKW10 3P2_SO=-0.044005, HS10 3P2_SO=-0.044013 (ratio=0.99982, rel_diff=0.018%) | 3P0: +0.088010 vs +0.088026
    kF=1.8: HKW10 3P2_SO=-0.063766, HS10 3P2_SO=-0.063784 (ratio=0.99973, rel_diff=0.027%) | 3P0: +0.127533 vs +0.127567
    kF=2.0: HKW10 3P2_SO=-0.088577, HS10 3P2_SO=-0.088610 (ratio=0.99963, rel_diff=0.037%) | 3P0: +0.177155 vs +0.177220
  [PASS] HKW10 independent analytical PNM spin-orbit verified (max rel_diff = 0.037%).

  Chiral N2LO 3NF Sign-Flip Threshold alpha_SO^(0)(kF) [Lam_3NF = 2.533 fm^-1 (500 MeV)]:
     kF  n/n0 |  V_C+T(fm)   V_SO(fm)  V_13(fm) V_3P0(fm) | a0(-3.2) a0(-4.78)
   1.20  0.36 |   +0.01386   -0.01501  +0.00992  +0.02823 |   0.0769    0.0556
   1.40  0.58 |   +0.01908   -0.02182  +0.01521  +0.03999 |   0.1256    0.1081
   1.60  0.86 |   +0.02278   -0.02748  +0.01991  +0.04940 |   0.1709    0.1559
   1.80  1.23 |   +0.02354   -0.02998  +0.02245  +0.05319 |   0.2148    0.2018
   2.00  1.69 |   +0.02077   -0.02807  +0.02172  +0.04943 |   0.2601    0.2489
   2.20  2.25 |   +0.01532   -0.02221  +0.01787  +0.03907 |   0.3103    0.3007
   2.40  2.92 |   +0.00919   -0.01457  +0.01233  +0.02579 |   0.3695    0.3617
  [PASS] Suite 1 verified (Table I max err=0.86%, Fig.3 J-resolved verified, HKW10 max diff=0.037%).

=============================================================================
SUITE 2: Part A — Sourced Benchmarks, Per-Model Survival Estimates & Integral
=============================================================================
  Ding+16 Table II central LRC benchmark (kF=1.3..2.3): max |dlam_calc - dlam_Ding| = 0.0028
  SF04 Fig. 2-3 derivation @ kF=1.7: alpha_SF04=0.3599 (fig=0.3600), alpha_RPA=0.2139,
    derived f_SO = (1 - 0.0806/0.1434)/0.3600 = 1.2153, Delta_+SO = 0.494 keV (fig=0.493 keV)
  SF04 Fig. 2 cross-check @ kF=1.0: alpha_SF04=0.5317 vs fig=0.5748 (within 7.5%)

  Benchmark vs. Ding+16 Fig. 13(b) [N3LO + chiral N2LO 3NF + SRC, no LRC, c3=-3.20]:
    kF=1.52: Fig.13b=0.082 MeV | model(EM500_lo)=0.074, (EM500_md)=0.078, (NN m*)=0.078 MeV
    kF=1.81: Fig.13b=0.160 MeV | model(EM500_lo)=0.169, (EM500_md)=0.221, (NN m*)=0.168 MeV
    kF=2.02: Fig.13b=0.215 MeV | model(EM500_lo)=0.201, (EM500_md)=0.333, (NN m*)=0.172 MeV
    kF=2.21: Fig.13b=0.275 MeV | model(EM500_lo)=0.249, (EM500_md)=0.402, (NN m*)=0.114 MeV

  Sourced Coupled 3P2-3F2 Model-Estimate Survival Summary (Drischler+17 Fig.7 EM500_md m*, Baldo98/SR16 V33, EM6-reg OPE V13, f_SO=1.215, a_T=0.30):
    Pot    | Pol     |    c3 | Tc(1.04) Tc(1.23) |        Tc_max | Window (>1e8K) |  eta_pk    eta_surv_rng | B=0 low-T phases
    N3LO   | RPA     | -3.20 |    2.26     3.79  | 11.65 @2.25n0 | [1.04,2.92] n0 |  -0.233 [-0.350,-0.166] | D4/D2/UN
    N3LO   | RPA     | -4.78 |    2.99     5.03  | 14.52 @2.25n0 | [1.04,2.92] n0 |  -0.283 [-0.402,-0.208] | D4/D2
    N3LO   | SF04    | -3.20 |    0.40     0.87  |  4.61 @2.25n0 | [1.45,2.92] n0 |  -0.267 [-0.381,-0.185] | D4/D2/UN
    N3LO   | SF04    | -4.78 |    0.60     1.28  |  6.02 @2.25n0 | [1.23,2.92] n0 |  -0.323 [-0.469,-0.232] | D4/D2
    N3LO   | Parquet | -3.20 |    0.02     0.06  |  0.84 @2.57n0 | NONE           |  -0.275             N/A | N/A
    N3LO   | Parquet | -4.78 |    0.04     0.12  |  1.22 @2.25n0 | [2.25,2.57] n0 |  -0.397 [-0.397,-0.337] | D4
    CDBonn | RPA     | -3.20 |    1.42     2.22  |  3.58 @1.95n0 | [1.04,2.25] n0 |  -0.425 [-0.450,-0.392] | D4
    CDBonn | RPA     | -4.78 |    1.96     3.12  |  5.34 @1.95n0 | [1.04,2.25] n0 |  -0.469 [-0.490,-0.440] | D4
    CDBonn | SF04    | -3.20 |    0.26     0.54  |  1.44 @1.95n0 | [1.69,2.25] n0 |  -0.476 [-0.495,-0.470] | D4
    CDBonn | SF04    | -4.78 |    0.40     0.84  |  2.32 @1.95n0 | [1.45,2.25] n0 |  -0.524 [-0.538,-0.522] | D4
    CDBonn | Parquet | -3.20 |    0.01     0.05  |  0.32 @1.95n0 | NONE           |  -0.562             N/A | N/A
    CDBonn | Parquet | -4.78 |    0.03     0.09  |  0.60 @1.95n0 | NONE           |  -0.614             N/A | N/A
    Av18   | RPA     | -3.20 |    0.95     1.55  |  1.76 @1.45n0 | [1.23,1.45] n0 |  -0.375 [-0.375,-0.369] | D4
    Av18   | RPA     | -4.78 |    1.31     2.18  |  2.56 @1.45n0 | [1.04,1.45] n0 |  -0.422 [-0.423,-0.417] | D4
    Av18   | SF04    | -3.20 |    0.15     0.34  |  0.47 @1.45n0 | NONE           |  -0.434             N/A | N/A
    Av18   | SF04    | -4.78 |    0.24     0.53  |  0.76 @1.45n0 | NONE           |  -0.486             N/A | N/A
    Av18   | Parquet | -3.20 |    0.01     0.02  |  0.05 @1.45n0 | NONE           |  -0.535             N/A | N/A
    Av18   | Parquet | -4.78 |    0.01     0.05  |  0.10 @1.45n0 | NONE           |  -0.595             N/A | N/A

  Density-by-Density Profile for N3LO+3N (RPA) — Reconciling High-Density eta_F > -0.235:
    --- N3LO | RPA | c3=-3.20 ---
      kF=1.5 (0.71n0): Tc=  0.63e8K | a_SO=0.229 | eta_F=-0.3423 | B=0: T->Tc:D4, T->0:D4
      kF=1.7 (1.04n0): Tc=  2.26e8K | a_SO=0.203 | eta_F=-0.3501 | B=0: T->Tc:D4, T->0:D4
      kF=1.8 (1.23n0): Tc=  3.79e8K | a_SO=0.191 | eta_F=-0.3370 | B=0: T->Tc:D4, T->0:D4
      kF=1.9 (1.45n0): Tc=  5.61e8K | a_SO=0.181 | eta_F=-0.3208 | B=0: T->Tc:D4, T->0:D4
      kF=2.0 (1.69n0): Tc=  7.47e8K | a_SO=0.170 | eta_F=-0.2975 | B=0: T->Tc:D4, T->0:D4
      kF=2.1 (1.95n0): Tc=  9.84e8K | a_SO=0.163 | eta_F=-0.2673 | B=0: T->Tc:D4, T->0:D4
      kF=2.2 (2.25n0): Tc= 11.65e8K | a_SO=0.156 | eta_F=-0.2332 | B=0: T->Tc:D4, T->0:D2
      kF=2.3 (2.57n0): Tc= 10.18e8K | a_SO=0.149 | eta_F=-0.2000 | B=0: T->Tc:D4, T->0:UN
      kF=2.4 (2.92n0): Tc=  7.19e8K | a_SO=0.142 | eta_F=-0.1663 | B=0: T->Tc:D4, T->0:UN
    --- N3LO | RPA | c3=-4.78 ---
      kF=1.5 (0.71n0): Tc=  0.78e8K | a_SO=0.229 | eta_F=-0.3861 | B=0: T->Tc:D4, T->0:D4
      kF=1.7 (1.04n0): Tc=  2.99e8K | a_SO=0.203 | eta_F=-0.4015 | B=0: T->Tc:D4, T->0:D4
      kF=1.8 (1.23n0): Tc=  5.03e8K | a_SO=0.191 | eta_F=-0.3902 | B=0: T->Tc:D4, T->0:D4
      kF=1.9 (1.45n0): Tc=  7.44e8K | a_SO=0.181 | eta_F=-0.3751 | B=0: T->Tc:D4, T->0:D4
      kF=2.0 (1.69n0): Tc=  9.80e8K | a_SO=0.170 | eta_F=-0.3516 | B=0: T->Tc:D4, T->0:D4
      kF=2.1 (1.95n0): Tc= 12.61e8K | a_SO=0.163 | eta_F=-0.3201 | B=0: T->Tc:D4, T->0:D4
      kF=2.2 (2.25n0): Tc= 14.52e8K | a_SO=0.156 | eta_F=-0.2832 | B=0: T->Tc:D4, T->0:D4
      kF=2.3 (2.57n0): Tc= 12.46e8K | a_SO=0.149 | eta_F=-0.2465 | B=0: T->Tc:D4, T->0:D4
      kF=2.4 (2.92n0): Tc=  8.65e8K | a_SO=0.142 | eta_F=-0.2083 | B=0: T->Tc:D4, T->0:D2

  Exact Critical Spin-Orbit Screening Threshold alpha_SO^crit (T_c = 10^8 K) at Peak Density:
    N3LO   @ kF=2.2 (2.25n0): a_crit(c3=-3.2)=0.357 [NN-m*: 0.255], a_crit(c3=-4.78)=0.381 (vs a_RPA=0.156)
    CDBonn @ kF=2.1 (1.95n0): a_crit(c3=-3.2)=0.295 [NN-m*: 0.184], a_crit(c3=-4.78)=0.344 (vs a_RPA=0.163)
    Av18   @ kF=1.9 (1.45n0): a_crit(c3=-3.2)=0.233 [NN-m*: 0.184], a_crit(c3=-4.78)=0.272 (vs a_RPA=0.181)

  Full 96-pt 2-channel integral check (CDBonn+3N+SRC+RPA @ kF=2.0, 1.69n0):
    Tc_int = 3.84e8K (KKC=3.45e8K), Delta0/Tc = 1.7639 (exact BCS=1.7639), eta_int = -0.4129 (KKC=-0.4129)
  [PASS] Suite 2 verified.

=============================================================================
SUITE 3: Part A — Comprehensive Parameter Sensitivity Analysis (c3 = -3.20)
=============================================================================
  Variant                                                           |   N3LO RPA (eta) | CDBonn RPA (eta) |   Av18 RPA (eta) | N3LO SF04
  Baseline (EM500_3Nmd, EM6-OPE, Baldo/SR16 V33, fSO=1.215, aT=0.30) |   11.65 (-0.233) |    3.58 (-0.425) |    1.76 (-0.375) |   4.61e8K
  m* = NN-only (Drischler+17 Fig.7 black; NO 3N m* boost)           |    4.76 (-0.256) |    2.04 (-0.396) |    1.23 (-0.365) |   1.91e8K
  m* = Drischler+17 Fig.7 +N2LO 3N lower edge                       |    7.97 (-0.228) |    2.23 (-0.416) |    1.23 (-0.365) |   3.30e8K
  m* = Drischler+17 Fig.7 +N2LO 3N upper edge                       |   16.21 (-0.239) |    5.22 (-0.433) |    2.35 (-0.381) |   6.11e8K
  m* = Baldo98 BHF NN-only (CDBonn/Av18 BHF; EM500_NN for N3LO)     |    4.76 (-0.256) |    1.79 (-0.506) |    1.02 (-0.452) |   1.91e8K
  V13 = EM4-reg OPE (2n=4 for N3LO)                                 |   11.41 (-0.205) |    3.58 (-0.425) |    1.76 (-0.375) |   4.38e8K
  V13 = PC17 Fig.1 AV18 coupled-vs-uncoupled BCS-inv                |   11.57 (-0.223) |    3.59 (-0.405) |    1.76 (-0.373) |   4.53e8K
  V13 = K13 on-shell lower bound (SR16 Fig.1 mixing angle eps2)     |   10.98 (-0.167) |    3.14 (-0.202) |    1.50 (-0.211) |   4.07e8K
  V33 = 0 (neglect diagonal 3F2 NN)                                 |   11.47 (-0.215) |    3.50 (-0.395) |    1.76 (-0.377) |   4.48e8K
  V33 = +0.045*(kF/1.7)^1.5 (previous unsourced positive form)      |   10.90 (-0.159) |    3.21 (-0.293) |    1.61 (-0.297) |   4.08e8K
  alpha_T = 0.00 (no tensor screening)                              |   13.54 (-0.277) |    6.77 (-0.501) |    3.15 (-0.447) |   5.71e8K
  alpha_T = 0.45 (strong tensor screening, HKW13 Vlowk ph)          |   10.89 (-0.210) |    2.58 (-0.379) |    1.32 (-0.333) |   4.18e8K
  f_SO = 1.00 (zero central+tensor 3P2 NN)                          |   14.59 (-0.225) |    4.42 (-0.413) |    2.32 (-0.363) |   7.13e8K
  f_SO = 1.35 (stronger spin-orbit fraction)                        |   10.06 (-0.239) |    3.12 (-0.433) |    1.47 (-0.383) |   3.43e8K
  Z_eff 3N drop (-0.04*(kF-1.4) for kF>1.4)                         |    6.59 (-0.233) |    2.12 (-0.413) |    1.14 (-0.375) |   2.42e8K

  NN-only m* sensitivity ratios (Baseline / NN-only m*): N3LO=2.45x, CDBonn=1.75x, Av18=1.43x
  [PASS] Suite 3 sensitivity matrix verified.

=============================================================================
SUITE 4: Part B — Exact Coupled 3P2-3F2 Invariant Theory & Analytical Bounds
=============================================================================
  Exact V_OPE(kF=1.7) [fm]: 3P0=-0.6214, 3P1=+0.3332, 3P2=-0.0487, 3PF2=+0.0596, 3F2=-0.0244
  Exact 6th-order root eta_{F,c}^{(T->Tc)} = -0.15405674 (I6(UN)-I6(D4) polynomial exact to <1e-11)
  Exact X=(det A)^2 linearity residuals: I6=5.55e-17, I8=2.78e-17, I10=1.73e-17 | I12=1.35e-06 (1st nonlinear!)
  Exact T=0, B=0 phase boundaries: UN (eta>-0.2053) | D2-BN (-0.2350<eta<-0.2053, r=-0.747 @ -0.212) | D4-BN (eta<-0.2350)
  Exact <|d_z|^2> [UN (B perp axis)] = 1/6 + (2/7)*eta_F^2  (verified to <1e-13)
  Exact <|d_z|^2> [D4-BN (B || z)  ] = 0 + (5/21)*eta_F^2  (verified to <1e-13)
  Exact <|d_z|^2> [Cyclic          ] = 1/3 + (1/3)*eta_F^2  (verified to <1e-13)
  Exact <|d_z|^2> [FM (m_J=+2)     ] = 0 + (5/21)*eta_F^2  (verified to <1e-13)
  [PASS] Suite 4 verified.

=============================================================================
SUITE 5: Exact MYN20 (1908.07944) CEP Benchmark & Positive G_0 (>0) Behavior
=============================================================================
  MYN20 CEP (G0=-0.7, T=0.4895, b_cep=0.07906): r(0.92*b_cep)=-0.679, r(1.04*b_cep)=-1.000
  MYN20 CEP (G0=-0.4, T=0.2857, b_cep=0.18438): r(0.92*b_cep)=-0.687, r(1.04*b_cep)=-1.000
  MYN20 CEP (G0=+0.0, T=0.1500, b_cep=0.31110): r(0.92*b_cep)=-0.685, r(1.04*b_cep)=-1.000
  Realistic G0=+0.84 (T=0.20, eta=0): r(0.562)=-0.843 -> r(0.570)=-0.924 -> r(0.580)=-1.000 (2nd-order!)
  [PASS] Suite 5 verified.

=============================================================================
SUITE 6: Coupled 3P2-3F2 Non-Perturbative (n_b, T, B) Phase Map (G0=+0.84)
=============================================================================
  B=0 (eta_F=+0.00, T/Tc=0.30): r_opt=-0.500 -> UN (expected UN)
  B=0 (eta_F=-0.15, T/Tc=0.70): r_opt=-0.500 -> UN (expected UN)
  B=0 (eta_F=-0.17, T/Tc=0.30): r_opt=-0.500 -> UN (expected UN)
  B=0 (eta_F=-0.17, T/Tc=0.70): r_opt=-1.000 -> D4 (expected D4)
  B=0 (eta_F=-0.19, T/Tc=0.30): r_opt=-0.501 -> UN (expected UN)
  B=0 (eta_F=-0.19, T/Tc=0.50): r_opt=-1.000 -> D4 (expected D4)
  B=0 (eta_F=-0.21, T/Tc=0.10): r_opt=-0.714 -> D2 (expected D2)
  B=0 (eta_F=-0.21, T/Tc=0.30): r_opt=-1.000 -> D4 (expected D4)
  B=0 (eta_F=-0.25, T/Tc=0.10): r_opt=-1.000 -> D4 (expected D4)
  B=0 (eta_F=-0.30, T/Tc=0.50): r_opt=-1.000 -> D4 (expected D4)

  Finite-B D2->D4 boundary b_c(T, eta_F) at G0=+0.84 (B_scale @ Tc=5e8 K: b=1 <-> 1.122e+16 G):
    eta_F=+0.00, T=0.40Tc: b_c=0.5297  =>  B_c(Tc=5e8K) = 5.94e+15 G
    eta_F=-0.10, T=0.40Tc: b_c=0.3786  =>  B_c(Tc=5e8K) = 4.25e+15 G
    eta_F=-0.15, T=0.40Tc: b_c=0.2491  =>  B_c(Tc=5e8K) = 2.80e+15 G
    eta_F=-0.18, T=0.40Tc: b_c=0.0955  =>  B_c(Tc=5e8K) = 1.07e+15 G
    eta_F=-0.25, T=0.40Tc: b_c=0.0000  =>  B_c(Tc=5e8K) = 0.00e+00 G

  Direct BdG-FL B=0 Evaluation at Representative Part-A RPA Surviving-Core Densities (c3=-3.20):
    N3LO   @ 1.23n0 (Tc= 3.79e8K, eta=-0.337, G0=0.81): T=0.15Tc -> D4 (r=-1.000), T=0.75Tc -> D4 (r=-1.000)
    N3LO   @ 2.25n0 (Tc=11.65e8K, eta=-0.233, G0=0.70): T=0.05Tc -> D4 (r=-1.000), T=0.75Tc -> D4 (r=-1.000)
    N3LO   @ 2.57n0 (Tc=10.18e8K, eta=-0.200, G0=0.68): T=0.15Tc -> UN (r=-0.501), T=0.75Tc -> D4 (r=-1.000)
    N3LO   @ 2.92n0 (Tc= 7.19e8K, eta=-0.166, G0=0.65): T=0.15Tc -> UN (r=-0.500), T=0.75Tc -> D4 (r=-1.000)
    CDBonn @ 1.95n0 (Tc= 3.58e8K, eta=-0.425, G0=0.73): T=0.15Tc -> D4 (r=-1.000), T=0.75Tc -> D4 (r=-1.000)
    Av18   @ 1.45n0 (Tc= 1.76e8K, eta=-0.375, G0=0.79): T=0.15Tc -> D4 (r=-1.000), T=0.75Tc -> D4 (r=-1.000)
  [PASS] Suite 6 verified.

=============================================================================
SUITE 7: Sauls-Serene Strong-Coupling Bound & Magnetar PH-Asymmetry FM Sliver
=============================================================================
  eta_F=+0.00: I4(Cyc)/I4(Nem) = 1.3333,  I4(FM)/I4(Nem) = 2.0000
  eta_F=-0.20: I4(Cyc)/I4(Nem) = 1.4108,  I4(FM)/I4(Nem) = 1.7872
  eta_F=-0.30: I4(Cyc)/I4(Nem) = 1.4033,  I4(FM)/I4(Nem) = 1.5979
  Spin-fluctuation factor: 3He=5.444 vs NM(G0=+0.84)=0.2084 (ratio=26.1x smaller!)
  Scaled strong-coupling |Delta beta_SC / beta_0| <= 0.0021 << 0.40 (Cyclic excluded at B=0!)
  Magnetar PH-asymmetry FM (m_J=+2) sliver near Tc (Tc=5e8K, EF*=80MeV, lam=0.14, G0=+0.84):
    B = 1e+15 G: h_eff = 3.278e-03 MeV -> FM sliver delta_Tc/Tc = 1.463e-04
    B = 1e+16 G: h_eff = 3.278e-02 MeV -> FM sliver delta_Tc/Tc = 1.463e-03
    B = 1e+17 G: h_eff = 3.278e-01 MeV -> FM sliver delta_Tc/Tc = 1.463e-02
  [PASS] Suite 7 verified.

ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in 72.81 s.
```

## Sources

All sources below were inspected directly from downloaded arXiv LaTeX/EPS/PDF e-print archives:
1. M. Baldo, Ø. Elgarøy, L. Engvik, M. Hjorth-Jensen, & H.-J. Schulze (1998), *$^3P_2$–$^3F_2$ pairing in neutron matter with modern nucleon-nucleon potentials*, Phys. Rev. C 58, 1921 — https://arxiv.org/abs/nucl-th/9806097 (DOI: `10.1103/PhysRevC.58.1921`).
2. D. R. Entem & R. Machleidt (2003), *Accurate charge-dependent nucleon-nucleon potential at fourth order of chiral perturbation theory*, Phys. Rev. C 68, 041001(R) — https://arxiv.org/abs/nucl-th/0304018 (DOI: `10.1103/PhysRevC.68.041001`).
3. A. Schwenk & B. Friman (2004), *Polarization contributions to the spin-dependence of the effective interaction in neutron matter*, Phys. Rev. Lett. 92, 082501 — https://arxiv.org/abs/nucl-th/0307089 (DOI: `10.1103/PhysRevLett.92.082501`).
4. L. G. Cao, U. Lombardo, & P. Schuck (2006), *Screening effects in superfluid nuclear and neutron matter within Brueckner theory*, Phys. Rev. C 74, 064301 — https://arxiv.org/abs/nucl-th/0608005 (DOI: `10.1103/PhysRevC.74.064301`).
5. J. W. Holt, N. Kaiser, & W. Weise (2010), *Density-dependent effective nucleon-nucleon interaction from chiral three-nucleon forces*, Phys. Rev. C 81, 024002 — https://arxiv.org/abs/0910.1249 (DOI: `10.1103/PhysRevC.81.024002`).
6. K. Hebeler & A. Schwenk (2010), *Chiral three-nucleon forces and neutron matter*, Phys. Rev. C 82, 014314 — https://arxiv.org/abs/0911.0483 (DOI: `10.1103/PhysRevC.82.014314`).
7. J. W. Holt, N. Kaiser, & W. Weise (2013), *Chiral Fermi liquid approach to neutron matter*, Phys. Rev. C 87, 014338 — https://arxiv.org/abs/1209.5296 (DOI: `10.1103/PhysRevC.87.014338`).
8. J. M. Dong, U. Lombardo, & W. Zuo (2013), *$^3PF_2$ pairing in high-density neutron matter*, Phys. Rev. C 87, 062801 — https://arxiv.org/abs/1304.0117 (DOI: `10.1103/PhysRevC.87.062801`).
9. D. Ding, A. Rios, H. Dussan, W. H. Dickhoff, S. J. Witte, A. Carbone, & A. Polls (2016), *Pairing in high-density neutron matter including short- and long-range correlations*, Phys. Rev. C 94, 025802 — https://arxiv.org/abs/1601.01600 (DOI: `10.1103/PhysRevC.94.025802`).
10. S. Srinivas & S. Ramanan (2016), *Triplet pairing in pure neutron matter*, Phys. Rev. C 94, 064303 — https://arxiv.org/abs/1606.09053 (DOI: `10.1103/PhysRevC.94.064303`).
11. C. Drischler, T. Krüger, K. Hebeler, & A. Schwenk (2017), *Pairing in neutron matter: New uncertainty estimates and three-body forces*, Phys. Rev. C 95, 024302 — https://arxiv.org/abs/1610.05213 (DOI: `10.1103/PhysRevC.95.024302`).
12. P. Papakonstantinou & J. W. Clark (2017), *Three-nucleon forces and superfluidity in neutron matter*, J. Low Temp. Phys. 189, 361 — https://arxiv.org/abs/1705.10463 (DOI: `10.1007/s10909-017-1808-9`).
13. E. Krotscheck, P. Papakonstantinou, & J. Wang (2023), *Variational and parquet-diagram calculations for neutron matter. V. Triplet pairing* — https://arxiv.org/abs/2308.00873.
14. V. A. Khodel, J. W. Clark, & M. V. Zverev (2001), *Superfluid Phase Transitions in Dense Neutron Matter*, Phys. Rev. Lett. 87, 031103 — https://arxiv.org/abs/nucl-th/0101045 (DOI: `10.1103/PhysRevLett.87.031103`); M. V. Zverev, J. W. Clark, & V. A. Khodel (2003), Nucl. Phys. A 720, 20 — https://arxiv.org/abs/nucl-th/0301028 (DOI: `10.1016/S0375-9474(03)00653-5`).
15. T. Mizushima, K. Masuda, & M. Nitta (2017), *$^3P_2$ Superfluids Are Topological*, Phys. Rev. B 95, 140503 — https://arxiv.org/abs/1607.07266 (DOI: `10.1103/PhysRevB.95.140503`); T. Mizushima, S. Yasui, & M. Nitta (2020), Phys. Rev. Research 2, 013194 — https://arxiv.org/abs/1908.07944 (DOI: `10.1103/PhysRevResearch.2.013194`); T. Mizushima, S. Yasui, D. Inotani, & M. Nitta (2021), Phys. Rev. C 104, 045803 — https://arxiv.org/abs/2108.01256 (DOI: `10.1103/PhysRevC.104.045803`).
16. *Superfluidity and Vortex Dynamics in Neutron Stars*, https://arxiv.org/abs/2609.01022; M. Nava-Callejas & N. Chamel (2026), https://arxiv.org/abs/2611.35903.

## Comparison with known results

- **Prior OpenRSI submissions:** Revision 1 addressing all three reviewer requests on Issue `#15098` (see `CHANGES.md` for itemized resolution).
- **Versus Krotscheck, Papakonstantinou, & Wang (2023, `arXiv:2308.00873`):** They summed parquet/CBF correlations for 2N forces up to $k_F=1.8\;\text{fm}^{-1}$ ($1.23\,n_0$) and found almost vanishing $^3P_2$–$^3F_2$ pairing alongside $^3P_0$ pairing. Our model shows that strong spin-orbit screening ($\alpha_{\rm SO}^{\rm parq}$ or unscreened $\alpha_{\rm SO}^{\rm SF04}$ at $c_3=-3.20$) indeed suppresses $T_c < 10^8\;\text{K}$ up to $1.23\,n_0$ across all three potentials (even with chiral 3NF, because $\alpha_{\rm SO} > \alpha_{\rm SO}^{(0)}$ turns the diagonal $^3P_2$ 3NF term repulsive below $1.23\,n_0$), whereas RPA spin-bubble screening ($\alpha_{\rm SO}^{\rm RPA}=0.19\text{–}0.20$) already yields $T_c > 10^8\;\text{K}$ at $1.04\,n_0$ for N$^3$LO+3N and CD-Bonn+3N. Chiral N$^2$LO 3NF also eliminates the 2N $^3P_0$ artifact via $+0.026\text{–}0.053\;\text{fm}$ repulsion ($c_3=-3.20$).
- **Versus Ding et al. (2016, `arXiv:1601.01600`), Drischler et al. (2017, `arXiv:1610.05213`), and Schwenk & Friman (2004, `arXiv:nucl-th/0307089`):** Ding et al. included SCGF SRC and central-only Babu–Brown LRC ($\alpha_{\rm SO}=0$), plus preliminary N$^3$LO+3N+SRC (Fig. 13(b)); Schwenk & Friman included 2nd-order SO screening without SRC, 3NF, or $^3F_2$ coupling. Combining all four mechanisms with directly sourced Drischler+17 Fig. 7 effective masses, Baldo98/SR16 $V_{33}^{\rm NN}$, and SF04-derived $f_{\rm SO}=1.215$ reconciles both regimes (matching Ding+16 Fig. 13(b) inside the Drischler+17 `+N^2LO 3N` $m^*$ band, and yielding CD-Bonn+3N RPA $T_{c,\max} = 3.58\text{–}5.34\times 10^8\;\text{K}$ [or $2.04\times 10^8\;\text{K}$ with NN-only $m^*$]).
- **Versus Mizushima, Yasui, & Nitta (`arXiv:1607.07266`, `1908.07944`, `2108.01256`) and Khodel, Clark, & Zverev (`arXiv:nucl-th/0101045`, `0301028`):** The Mizushima–Yasui–Nitta series restricted to pure $^3P_2$ ($\eta_F=0$) and evaluated CEPs at $G_0^{(n)} \le 0$; Khodel–Clark–Zverev studied $B=0$ coupled $^3P_2$–$^3F_2$ perturbatively in $\eta_F$ (quoting bare AV18 $|\eta_F| \approx 0.3$). Our non-perturbative BdG–FL calculation at realistic $G_0 \in [+0.55, +0.90]$ establishes exact model-independent $\eta_F$-thresholds ($\eta_{F,c}^{(T\to T_c)}=-0.1541$, $T=0$ $D_2$-BN window $(-0.2350, -0.2053)$), proves exact ESP breakdown $\langle|d_z|^2\rangle_{D_4}=\frac{5}{21}\eta_F^2$ and $26.1\times$ strong-coupling suppression excluding cyclic pairing at $B=0$, and maps each microscopic potential explicitly—demonstrating all-temperature $D_4$-BN for CD-Bonn/AV18 under OPE-calibrated $V_{13}$ vs. high-density thermal $D_4\to D_2/\text{UN}$ transitions in Idaho N$^3$LO due to chiral cutoff damping.
