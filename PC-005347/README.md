# PC-5347: Precision tests of free-space nuclear forces in finite nuclei and near nuclear saturation

## Result

We establish an exact first-order Hartree–Fock nuclear-matter and in-medium two-nucleon ($2N$) decomposition of the complete N$^4$LO chiral three-nucleon contact interaction in the 2026 spectroscopic basis $S_{1,\dots,13}$ of Solà Cava et al. (`arXiv:2607.26958`), resolve two open issues in the late-2026 N$^4$LO nuclear-matter literature (`arXiv:2608.06610`), prove a quantitative free-space $A \le 3$ calibration blind-spot obstruction and Coester-slope no-go bound for N$^4$LO contacts at nuclear saturation, and execute a unified Bayesian multi-system residual audit across the 2015–2026 chiral EFT benchmark suite.

Specifically, using two independent methods (direct 64-dimensional antisymmetrized 3-nucleon plane-wave traces and exact algebraic transformation $E = M^{-1} S$ verified to $<10^{-14}$), we prove:

1. **Exact arbitrary-asymmetry ($\alpha$) Hartree–Fock equation of state in $S_{1,\dots,13}$**: For proton/neutron Fermi momenta $(k_p, k_n)$ in the Bochum/Witała convention $V_{\mathrm{3N}} = +\sum_{i\neq j\neq k} E_m O_m$ (`arXiv:2607.26958` Appendix A),
   $$\frac{E_{\mathrm{ANM}}^{\mathrm{N}^4\mathrm{LO,ct}}(k_p, k_n)}{A} = \frac{1}{30\pi^4(k_p^3+k_n^3)}\Big[A_3(k_p^{11}+k_n^{11}) + A_p(k_p^8 k_n^3 + k_n^8 k_p^3) + A_n(k_p^6 k_n^5 + k_n^6 k_p^5)\Big],$$
   with exact non-negative rational channel weights:
   $$A_3 = S_{12} + 2 S_{13}, \qquad A_p = 2S_1 + \tfrac{1}{2}S_2 + \tfrac{4}{3}S_5 + S_6 + \tfrac{8}{3}S_8 + 2S_9 + 3S_{11} + \tfrac{2}{3}S_{12} + \tfrac{4}{3}S_{13}, \qquad A_n = S_2 + \tfrac{2}{3}S_5 + \tfrac{4}{3}S_8 + \tfrac{1}{3}S_{12} + \tfrac{2}{3}S_{13}.$$
   All four off-diagonal channel-mixing couplings ($S_3, S_4, S_7, S_{10}$) vanish identically at all densities $\rho$ and asymmetries $\alpha \in [0,1]$. In the symmetric ($\alpha=0$), pure-neutron ($\alpha=1$), and quadratic/quartic symmetry-energy limits:
   $$\frac{E_{\mathrm{SNM}}^{\mathrm{N}^4\mathrm{LO,ct}}}{A} = +\frac{k_f^8}{60\pi^4}\big(4S_1 + 3S_2 + 4S_5 + 2S_6 + 8S_8 + 4S_9 + 6S_{11} + 4S_{12} + 8S_{13}\big), \qquad \frac{E_{\mathrm{PNM}}^{\mathrm{N}^4\mathrm{LO,ct}}}{N} = +\frac{k_{f,n}^8}{30\pi^4}\big(S_{12} + 2S_{13}\big),$$
   $$E_{\mathrm{sym},2}^{\mathrm{N}^4\mathrm{LO,ct}}(\rho) = \frac{k_f^8}{30\pi^4}\Big[4(S_{12}+2S_{13}) - \tfrac{4}{9}\big(2S_1 + \tfrac{9}{2}S_2 + 4S_5 + S_6 + 8S_8 + 2S_9 + 3S_{11}\big)\Big], \qquad L^{\mathrm{N}^4\mathrm{LO,ct}} = 8 E_{\mathrm{sym},2}^{\mathrm{N}^4\mathrm{LO,ct}}, \qquad K_{\mathrm{sym}}^{\mathrm{N}^4\mathrm{LO,ct}} = 40 E_{\mathrm{sym},2}^{\mathrm{N}^4\mathrm{LO,ct}}.$$

2. **Resolution of two concrete discrepancies in `arXiv:2608.06610` (Oct 2026)**:
   - *Exact PNM vanishing*: Sammarruca & Ajagbonna (`arXiv:2608.06610`, Sec. 5) reported that the first-order PNM energy from the spectroscopic fit of `arXiv:2607.26958` was "vanishingly small at first order, but this observation is under current investigation." Because $A_3 \equiv S_{12} + 2S_{13}$ has identically zero projection onto all eleven $T=1/2$ couplings $S_{1,\dots,11}$, setting the elastic-$Nd$-inaccessible $T=3/2$ couplings $S_{12}=S_{13}=0$ makes the first-order PNM energy **identically zero** by isospin/Pauli symmetry.
   - *Exact convention dictionary & overall sign flip*: Girlanda–Kievsky–Viviani (GKV) and Kaiser (`arXiv:1810.09412`, *PRC* **103**, 054002 (2021)) define $V_{\mathrm{3N}}^{\mathrm{GKV}} = -\sum E_i^{\mathrm{GKV}} O_i^{\mathrm{GKV}}$, whereas Witała et al. (`arXiv:2203.08499`) and Solà Cava et al. (`arXiv:2607.26958`, Appendix A) define $V_{\mathrm{3N}}^{\mathrm{B}} = +\sum E_i^{\mathrm{B}} O_i^{\mathrm{B}}$, related exactly by $E_i^{\mathrm{GKV}} = -E_i^{\mathrm{B}}$ ($i \in \{1,\dots,6,9,\dots,13\}$) and $E_{7,8}^{\mathrm{GKV}} = +2 E_{7,8}^{\mathrm{B}}$ (we also document that Eq. (2.1) of `arXiv:2607.26958` misprints $\boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j$ for $E_8$, whereas Appendix A and Eq. (2.11) use $\boldsymbol{\tau}_j\cdot\boldsymbol{\tau}_k$). Inserting Bochum/Witała LECs directly into Kaiser's formulas without the minus sign flips the entire first-order energy: the true `WGS22` first-order energy at $\rho_0 = 0.16\,\mathrm{fm}^{-3}$ is **$-41.311\,\mathrm{MeV}$** (SNM) and **$-81.024\,\mathrm{MeV}$** (PNM) (collapse, not $+41.3/+81.0\,\mathrm{MeV}$ repulsion), while the `arXiv:2607.26958` Table 5 (col. 4) fit yields **$E_{\mathrm{SNM}}/A(\rho_0) = +0.1829 \pm 0.5125\,\mathrm{MeV}$** (1$\sigma$ quadrature in $S_i$; linear worst-case $\pm 1.0765\,\mathrm{MeV}$) and $E_{\mathrm{sym},2}(\rho_0) = -0.4359 \pm 0.3950\,\mathrm{MeV}$ ($L = -3.49 \pm 3.16\,\mathrm{MeV}$) when $s_2=s_{12}=s_{13}=0$.

3. **Exact species-resolved in-medium $2N$ partial waves $V_{\mathrm{med}}(\rho_p, \rho_n)$ and spin-orbit/pairing channels**:
   - In pure neutron matter, **all** eleven $T=1/2$ couplings vanish identically across every partial wave, leaving $V_{\mathrm{med}}^{\mathrm{PNM}}({}^1S_0)/\rho_n = \frac{6}{5}(S_{12}+2S_{13})k_{f,n}^2$, ${}^3P_0 = 6S_{12}p^2$, ${}^3P_1 = (4S_{12}+2S_{13})p^2$, ${}^3P_2 = 6S_{13}p^2$, zero tensor force ($V_T^{\mathrm{PNM}}\equiv 0$), and pure spin-orbit $V_{\mathrm{med}}^{\mathrm{PNM,LS}}/\rho_n = (S_{12}-S_{13})\,i(\boldsymbol{\sigma}_1+\boldsymbol{\sigma}_2)\cdot(\mathbf{q}\times\mathbf{p})$.
   - $S_4$ vanishes identically across all $\mathbf{P}=0$ in-medium $2N$ partial waves (acting only at nonzero pair center-of-mass momentum $\mathbf{P}\neq 0$); $S_3$ acts exclusively in ${}^3D_1\text{--}{}^3S_1$ tensor mixing ($2S_3(\rho_p+\rho_n)p'^2$); and $S_1, S_2$ form an exact mirror pair ($S_1$ controls ${}^1S_0(p^2)$ and ${}^3S_1(k_f^2)$, whereas the elastic-$Nd$-blind $S_2$ controls ${}^1S_0(k_{f,p}^2)$ pairing and ${}^3S_1(p^2)$).
   - For the constrained $T=1/2$ fit of `arXiv:2607.26958`, the SNM in-medium 2-body spin-orbit strength is **$W_{\mathrm{2N}}^{\mathrm{eff,SNM}}(\rho_0) = +18.21 \pm 4.71\,\mathrm{MeV}\cdot\mathrm{fm}^5$** ($3.87\sigma$ attractive), while the unconstrained $T=3/2$ blind spot ($s_{12}, s_{13}\sim\mathcal{N}(0,1)$) adds $\pm 13.87\,\mathrm{MeV}\cdot\mathrm{fm}^5$ in SNM and $\pm 20.80\,\mathrm{MeV}\cdot\mathrm{fm}^5$ in PNM, directly affecting the isovector evolution of $0f/1p$ spin-orbit splittings in neutron-rich Ca isotopes.

4. **Quantitative $A \le 3$ free-space calibration blind-spot obstruction & Coester-slope no-go bound**:
   - Elastic $Nd$ scattering (and $A=3$ bound states in the isospin limit) leaves **three** Hartree–Fock-active N$^4$LO contact LECs completely unconstrained ($s_2, s_{12}, s_{13}$; alongside 6 $T=3/2$ combinations of the 16 subleading $D$-like LECs in `arXiv:2602.12879`). Under conservative naturalness priors $s_2, s_{12}, s_{13} \stackrel{\mathrm{i.i.d.}}{\sim} \mathcal{N}(0,1^2)$ (the 9 fitted $s_i$ in `arXiv:2607.26958` have RMS $2.535$), the irreducible blind-spot $1\sigma$ uncertainties at $\rho_0 = 0.16\,\mathrm{fm}^{-3}$ are $\sigma_{\mathrm{blind}}(E_{\mathrm{SNM}}/A) = \pm 1.480\,\mathrm{MeV}$, $\sigma_{\mathrm{blind}}(K_\infty) = \pm 59.2\,\mathrm{MeV}$, $\sigma_{\mathrm{blind}}(E_{\mathrm{PNM}}/N) = \pm 4.454\,\mathrm{MeV}$, $\sigma_{\mathrm{blind}}(E_{\mathrm{sym},2}) = \pm 2.875\,\mathrm{MeV}$, $\sigma_{\mathrm{blind}}(L) = \pm 23.00\,\mathrm{MeV}$, and $\sigma_{\mathrm{blind}}(K_{\mathrm{sym}}) = \pm 115.0\,\mathrm{MeV}$.
   - Propagated nonlinearly onto the published N$^3$LO EMN 450 and 500 SNM EOS (`arXiv:2004.07805` Tables 1–2), $\pm 1\sigma$ blind-spot variations span $\Delta n_0 = 0.0520\,\mathrm{fm}^{-3}$ ($n_0\in[0.1504,0.2024]$) and $\Delta E_0 = 3.684\,\mathrm{MeV}$ for EMN 450 (and $0.0588\,\mathrm{fm}^{-3}$, $3.548\,\mathrm{MeV}$ for EMN 500)—2.6–4.6$\times$ wider than the entire 95% empirical saturation interval of `arXiv:2405.02748`.
   - Furthermore, because any first-order N$^4$LO contact shifts SNM along the negative Coester slope $dE_0/dn_0 = -K_\infty/(24 n_0) < 0$ ($-72.2$ and $-62.4\,\mathrm{MeV}\cdot\mathrm{fm}^3$ for EMN 450/500), **no** choice of the 13 N$^4$LO contact LECs at first order can move EMN 450 or 500 into empirical saturation compatibility: $\min D^2 = 25.54$ ($\max p_{\mathrm{SetA}\,t_9} = 0.00235$) for EMN 450 and $\min D^2 = 39.42$ ($\max p = 0.00051$) for EMN 500 (even with the full GP-B N$^3$LO EFT truncation covariance included: $\min D^2_{\mathrm{mm}} = 12.00, p \le 0.00247$ and $16.68, p \le 0.00024$).

5. **Unified Bayesian multi-system residual audit (2015–2026)**:
   - Against Drischler et al.'s (`arXiv:2405.02748`) bivariate Student-$t_{\nu=9}$ empirical saturation distribution, **zero** strictly hold-out ($A\le 4$) chiral Hamiltonians saturate within the 99.9% CR; full-covariance GP-B N$^3$LO EMN 450/500 fail at $p_{\mathrm{HPD}} = 0.0065$ and $0.0011$ (orthogonal ellipse orientation: $\rho_{\mathrm{th}} \approx -0.92$ vs $\rho_{\mathrm{emp}} = +0.34$); $\Delta\mathrm{NNLO}(394)$ `PPD_many` (non-hold-out, $A\le 16$) is compatible in SNM ($p_{\mathrm{HPD}}=0.3426$) but fails mid-shell $^{41\text{--}47}\mathrm{Ca}$ pairing gaps $\Delta^{(3)}$ by $4.56\text{--}6.95\sigma$ (`arXiv:2601.20942`); and the closest non-hold-out Oct 2026 candidate $\mathrm{N}^3\mathrm{LO}_{\mathrm{Texas}}$ (`arXiv:2512.11723`, $(0.1580\,\mathrm{fm}^{-3}, -16.46\,\mathrm{MeV})$, $p_{\mathrm{SetA}\,t_9}=0.0356$) still exhibits a $-34.5\%$ deficit in $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52} = 0.3469\,\mathrm{fm}^2$ vs experiment $0.530(5)\,\mathrm{fm}^2$ (joining a universal $-34.5\%$ to $-65.7\%$ shortfall across every 2024–2026 Hamiltonian, with Spearman rank correlation $\rho_S = +0.9429$ in `arXiv:2512.20454` showing a strict Pareto trade-off between deeper $E(^{48}\mathrm{Ca})$ binding and worse $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52}$).

## Claim

partial result

## Which open part

Problem **PC-005347** (posed in Machleidt & Sammarruca, *Prog. Part. Nucl. Phys.* **137**, 104117 (2024), `arXiv:2402.14032`, Sec. 6.1.1 & 6.2) asks whether a consistent chiral EFT Hamiltonian constrained strictly by free-space scattering and few-nucleon observables can simultaneously predict finite-nucleus bulk and spectroscopic observables (such as along the Ca isotopic chain) and symmetric nuclear-matter saturation within combined experimental, EFT, and many-body uncertainties as chiral and many-body orders increase.

Constructing a new symmetry-preserving regularized N$^3$LO/N$^4$LO 2NF+3NF Hamiltonian (`arXiv:2312.13932`) and performing converged ab initio many-body calculations (IMSRG(3)/CCSDT-3/MBPT(4)) across $^{40\text{--}70}\mathrm{Ca}$ and nuclear matter remains open and requires large-scale HPC many-body codes and tens of gigabytes of 3NF matrix elements. Our contribution resolves three specific open theoretical and diagnostic sub-problems directly governing PC-005347:

1. **Structural free-space calibration requirement at N$^4$LO**: Proving exactly which N$^4$LO 3NF spectroscopic couplings enter arbitrary-asymmetry nuclear matter, symmetry energy, and in-medium $2N$ pairing/spin-orbit/tensor partial waves, and demonstrating quantitatively that **strictly $A\le 3$ free-space calibration is structurally insufficient** to make PC-005347 predictive at N$^4$LO—requiring $A=4$ $T=1$ scattering (e.g., $p\text{-}{}^3\mathrm{He}$ / $n\text{-}{}^3\mathrm{H}$) to constrain the $T=3/2$ couplings $(S_{12}, S_{13})$ plus breakup/$^4\mathrm{He}$ constraints for $S_2$.
2. **Correction and exact resolution of late-2026 N$^4$LO nuclear-matter discrepancies**: Explaining the unexplained PNM vanishing and correcting the overall sign-convention mismatch between Kaiser (`arXiv:1810.09412`, PRC 103, 054002) and Bochum/Witała (`arXiv:2203.08499`, `arXiv:2607.26958`) in `arXiv:2608.06610`.
3. **Exact quantitative status of PC-005347 through December 2026**: Establishing rigorous hold-out-separated Bayesian compatibility $p$-values (exact heavy-tailed $t_9$ convolutions) and Ca-chain differential/superfluidity residuals across the complete 2015–2026 chiral EFT record, including the newly released `arXiv:2512.11723`, `arXiv:2512.20454`, `arXiv:2601.08199`, and `arXiv:2601.20942` datasets.

## Derivation

### 1. Operator Basis, Convention Dictionary, and Spectroscopic Transformation

In `arXiv:2607.26958` (Appendix A) and `arXiv:2203.08499` (Appendix A), the 13 subleading N$^4$LO chiral 3NF contact operators are written with momenta $\mathbf{q}_i = \mathbf{p}_i' - \mathbf{p}_i$ and $\mathbf{K}_i = \frac{1}{2}(\mathbf{p}_i' + \mathbf{p}_i)$ as
$$V_{\mathrm{3N}}^{\mathrm{B}} = +\sum_{i\neq j\neq k} \Big[ E_1^{\mathrm{B}} \mathbf{q}_i^2 + E_2^{\mathrm{B}} \mathbf{q}_i^2 \boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j + E_3^{\mathrm{B}} \mathbf{q}_i^2 \boldsymbol{\sigma}_i\cdot\boldsymbol{\sigma}_j + E_4^{\mathrm{B}} \mathbf{q}_i^2 \boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j \boldsymbol{\sigma}_i\cdot\boldsymbol{\sigma}_j$$
$$+ (E_5^{\mathrm{B}} + E_6^{\mathrm{B}} \boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j)(3\,\mathbf{q}_i\cdot\boldsymbol{\sigma}_i\,\mathbf{q}_i\cdot\boldsymbol{\sigma}_j - \mathbf{q}_i^2 \boldsymbol{\sigma}_i\cdot\boldsymbol{\sigma}_j) + i(E_7^{\mathrm{B}} + E_8^{\mathrm{B}} \boldsymbol{\tau}_j\cdot\boldsymbol{\tau}_k)\,\mathbf{q}_i\times(\mathbf{K}_i-\mathbf{K}_j)\cdot(\boldsymbol{\sigma}_i+\boldsymbol{\sigma}_j)$$
$$+ (E_9^{\mathrm{B}} + E_{10}^{\mathrm{B}} \boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j)\,\mathbf{q}_i\cdot\boldsymbol{\sigma}_i\,\mathbf{q}_j\cdot\boldsymbol{\sigma}_j + (E_{11}^{\mathrm{B}} + E_{12}^{\mathrm{B}} \boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j + E_{13}^{\mathrm{B}} \boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_k)\,\mathbf{q}_i\cdot\boldsymbol{\sigma}_j\,\mathbf{q}_j\cdot\boldsymbol{\sigma}_i \Big],$$
where dimensionless LECs are defined via $E_m = e_m / (F_\pi^4 \Lambda_\chi^3)$ and $S_m = s_m / (F_\pi^4 \Lambda_\chi^3)$ with $F_\pi = 92.4\,\mathrm{MeV}$ and $\Lambda_\chi = 700\,\mathrm{MeV}$. Note that Eq. (2.1) of `arXiv:2607.26958` contains a typographical $\boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j$ in the $E_8$ term, whereas Appendix A (where $V_{E_8}^{(1)}$ is partial-wave decomposed) and Eq. (2.11) (which defines the spectroscopic basis $S = M E^{\mathrm{B}}$) use $\boldsymbol{\tau}_j\cdot\boldsymbol{\tau}_k$, matching Girlanda–Kievsky–Viviani (GKV, `arXiv:2601.19033` Eq. (2)).

By contrast, GKV (`arXiv:2601.19033` Eq. (1)–(2)) and Kaiser (`arXiv:1810.09412`, *PRC* **103**, 054002 (2021), cited in `arXiv:2608.06610`) use $\mathbf{k}_i = \mathbf{p}_i - \mathbf{p}_i' = -\mathbf{q}_i$, $\mathbf{Q}_i = \mathbf{K}_i$, an **overall minus sign** $V_{\mathrm{3N}}^{\mathrm{GKV}} = -\sum E_m^{\mathrm{GKV}} O_m^{\mathrm{GKV}}$, and an additional factor of $\frac{1}{2}$ on $O_7, O_8$. Since $\mathbf{k}_i^2 = +\mathbf{q}_i^2$ and $\mathbf{k}_i \times (\mathbf{Q}_i - \mathbf{Q}_j) = -\mathbf{q}_i \times (\mathbf{K}_i - \mathbf{K}_j)$, equating $V_{\mathrm{3N}}^{\mathrm{GKV}} = V_{\mathrm{3N}}^{\mathrm{B}}$ yields the exact one-to-one dictionary:
$$E_m^{\mathrm{GKV/Kaiser}} = -E_m^{\mathrm{Bochum/WGS}} \quad (m \in \{1,\dots,6,9,\dots,13\}), \qquad E_{7,8}^{\mathrm{GKV/Kaiser}} = +2\,E_{7,8}^{\mathrm{Bochum/WGS}}.$$
We independently confirm this dictionary two ways: (i) in the triton (`arXiv:2607.26958` Table 1 & `arXiv:2203.08499` Table 1), $\langle V_{E_1}^{\mathrm{B}} \rangle_{{}^3\mathrm{H}} = +0.348\,\mathrm{MeV} > 0$ and $\langle V_{S_1} \rangle_{{}^3\mathrm{H}} = +0.098\,\mathrm{MeV} > 0$ (matching the positive-definite diagonal channel $\langle {}^2S_{1/2}|V|{}^2S_{1/2}\rangle = 24\pi^2[-E + S_1(Q_1^2+Q_1'^2)+\dots]$), whereas the leading attractive contact $c_E=+1$ gives $\langle V_E\rangle_{{}^3\mathrm{H}} = -1.4294\,\mathrm{MeV} < 0$; and (ii) our direct spin-orbit evaluation of $V_{\mathrm{med}}^{\mathrm{SNM}}/\rho$ reproduces every single Kaiser coefficient ($\frac{7}{4} E_7^{\mathrm{GKV}} - \frac{9}{4} E_8^{\mathrm{GKV}} - \frac{1}{2} E_9^{\mathrm{GKV}} - \frac{3}{2} E_{10}^{\mathrm{GKV}} + \frac{1}{2} E_{11}^{\mathrm{GKV}} + \frac{3}{2} E_{12}^{\mathrm{GKV}}$ isoscalar, $+\frac{1}{2} E_{13}^{\mathrm{GKV}}$ isovector) and $E_1^{\mathrm{GKV}}(\frac{6}{5}k_f^2 + 2p^2 - 3q^2)$ to $<10^{-12}$ **if and only if** this exact dictionary is applied.

Furthermore, evaluating the $13\times 13$ transformation $S = M E^{\mathrm{B}}$ from Eq. (2.11) and its explicit inverse $E^{\mathrm{B}} = M^{-1} S$ from Appendix C of `arXiv:2607.26958` gives $\|M M^{-1} - I\|_\infty = 1.25 \times 10^{-15}$ and reproduces all 13 triton expectation values in `arXiv:2607.26958` Table 1 via $\langle V_S \rangle_{{}^3\mathrm{H}} = (M^{-1})^T \langle V_E \rangle_{{}^3\mathrm{H}}$ to within $0.0013\,\mathrm{MeV}$ (matching 3-decimal table rounding).

### 2. Exact Arbitrary-Asymmetry Hartree–Fock Energy $E_{\mathrm{ANM}}(k_p, k_n)/A$

Consider spin-unpolarized, isospin-asymmetric nuclear matter with proton density $\rho_p = k_p^3/(3\pi^2)$, neutron density $\rho_n = k_n^3/(3\pi^2)$, total density $\rho = \rho_p + \rho_n$, and asymmetry $\alpha = (\rho_n - \rho_p)/\rho$, so $k_{n,p} = k_f (1 \pm \alpha)^{1/3}$ where $k_f = (3\pi^2\rho/2)^{1/3}$. The exact first-order Hartree–Fock energy density of $V_{\mathrm{3N}}^{\mathrm{B}}$ is
$$\frac{E_{\mathrm{HF}}}{V} = \frac{1}{6} \sum_{t_0,t_1,t_2 \in \{p,n\}} \int_{|\mathbf{k}_0|\le k_{t_0}} \frac{d^3 k_0}{(2\pi)^3} \int_{|\mathbf{k}_1|\le k_{t_1}} \frac{d^3 k_1}{(2\pi)^3} \int_{|\mathbf{k}_2|\le k_{t_2}} \frac{d^3 k_2}{(2\pi)^3} \sum_{\pi \in S_3} \operatorname{sgn}(\pi)\,\operatorname{Tr}_{t_0 t_1 t_2}\!\Big[V_{\mathrm{3N}}^{\mathrm{B}}(\mathbf{k}; \mathbf{k}_\pi)\, U_\pi\Big],$$
where $U_\pi$ is the exact $64\times 64$ spin-isospin permutation matrix on $(\mathbb{C}^2_{\mathrm{spin}}\otimes \mathbb{C}^2_{\mathrm{iso}})^{\otimes 3}$. Because $V_{\mathrm{3N}}^{\mathrm{B}}$ is homogeneous of degree 2 in the three momenta and the Fermi balls are isotropic, cross terms $\langle \mathbf{k}_a\cdot\mathbf{k}_b\rangle = 0$ ($a\neq b$) vanish and $\langle k_{a,\mu} k_{a,\nu}\rangle = \frac{1}{5} k_{t_a}^2 \delta_{\mu\nu}$ is integrated **exactly** by the 6-point cubature $\{\pm\sqrt{3/5}\,k_{t_a}\hat{\mathbf{e}}_\mu\}$.

By charge symmetry ($p\leftrightarrow n$) and permutation invariance, the 8 isospin triples collapse into three invariant traces: $T_3$ (from $ppp$ and $nnn$), $T_p$ (majority-species momentum $k_p^2$ in $ppn$ and $k_n^2$ in $pnn$), and $T_n$ (minority-species momentum $k_n^2$ in $ppn$ and $k_p^2$ in $pnn$). Defining $A_3 = \frac{30}{432} T_3$, $A_p = \frac{90}{432} T_p$, $A_n = \frac{90}{432} T_n$, and dividing by $\rho = (k_p^3+k_n^3)/(3\pi^2)$ gives
$$\frac{E_{\mathrm{ANM}}^{\mathrm{N}^4\mathrm{LO,ct}}(k_p, k_n)}{A} = \frac{1}{30\pi^4(k_p^3+k_n^3)}\Big[A_3(k_p^{11}+k_n^{11}) + A_p(k_p^8 k_n^3 + k_n^8 k_p^3) + A_n(k_p^6 k_n^5 + k_n^6 k_p^5)\Big].$$
Direct evaluation in the Bochum operator basis yields:
- $A_3 = -2E_1^{\mathrm{B}} - 2E_2^{\mathrm{B}} + E_9^{\mathrm{B}} + E_{10}^{\mathrm{B}} + E_{11}^{\mathrm{B}} + E_{12}^{\mathrm{B}} + E_{13}^{\mathrm{B}}$,
- $A_p = -4E_1^{\mathrm{B}} - 2E_2^{\mathrm{B}} - 6E_3^{\mathrm{B}} - 12E_4^{\mathrm{B}} + 2E_9^{\mathrm{B}} + 6E_{10}^{\mathrm{B}} + 2E_{11}^{\mathrm{B}} + 6E_{12}^{\mathrm{B}} - 4E_{13}^{\mathrm{B}}$,
- $A_n = -2E_2^{\mathrm{B}} - 6E_4^{\mathrm{B}} + 2E_{10}^{\mathrm{B}} + 2E_{12}^{\mathrm{B}}$,
- $C_{\mathrm{SNM}} \equiv \frac{1}{3}(A_3 + A_p + A_n) = -2E_1^{\mathrm{B}} - 2E_2^{\mathrm{B}} - 2E_3^{\mathrm{B}} - 6E_4^{\mathrm{B}} + E_9^{\mathrm{B}} + 3E_{10}^{\mathrm{B}} + E_{11}^{\mathrm{B}} + 3E_{12}^{\mathrm{B}} - E_{13}^{\mathrm{B}}$,

which matches Kaiser (*PRC* **103**, 054002 (2021); `arXiv:2608.06610`, Sec. II.B & Sec. III, first-order $E/A$ and $E/N$ equations) for every single operator with the exact overall minus sign $E_m^{\mathrm{GKV}} = -E_m^{\mathrm{B}}$.

Applying the exact transformation $E^{\mathrm{B}} = M^{-1} S$ yields the channel-diagonal spectroscopic table (every entry verified to $<10^{-12}$):

| LEC | $T, J^P$ | $A_3$ (PNM) | $A_p$ ($k_p^8 k_n^3$) | $A_n$ ($k_p^6 k_n^5$) | $C_{\mathrm{SNM}}$ | $c_{\mathrm{sym},2}$ | $c_{\mathrm{sym},4}$ | Elastic $Nd$? |
|---|---|---|---|---|---|---|---|---|
| $S_1$ | $\frac{1}{2}, \frac{1}{2}^+$ | $0$ | $2$ | $0$ | $\frac{2}{3}$ | $-\frac{8}{9}$ | $-\frac{260}{243}$ | Constrained |
| $S_2$ | $\frac{1}{2}, \frac{1}{2}^+$ | $0$ | $\frac{1}{2}$ | $1$ | $\frac{1}{2}$ | $-2$ | $+\frac{35}{81}$ | **Blind (redundant)** |
| $S_5$ | $\frac{1}{2}, \frac{1}{2}^-$ | $0$ | $\frac{4}{3}$ | $\frac{2}{3}$ | $\frac{2}{3}$ | $-\frac{16}{9}$ | $-\frac{20}{81}$ | Constrained |
| $S_6$ | $\frac{1}{2}, \frac{1}{2}^-$ | $0$ | $1$ | $0$ | $\frac{1}{3}$ | $-\frac{4}{9}$ | $-\frac{130}{243}$ | Constrained |
| $S_8$ | $\frac{1}{2}, \frac{3}{2}^-$ | $0$ | $\frac{8}{3}$ | $\frac{4}{3}$ | $\frac{4}{3}$ | $-\frac{32}{9}$ | $-\frac{40}{81}$ | Constrained |
| $S_9$ | $\frac{1}{2}, \frac{3}{2}^-$ | $0$ | $2$ | $0$ | $\frac{2}{3}$ | $-\frac{8}{9}$ | $-\frac{260}{243}$ | Constrained |
| $S_{11}$ | $\frac{1}{2}, \frac{5}{2}^-$ | $0$ | $3$ | $0$ | $1$ | $-\frac{4}{3}$ | $-\frac{130}{81}$ | Constrained |
| $S_{12}$ | $\frac{3}{2}, \frac{1}{2}^-$ | $1$ | $\frac{2}{3}$ | $\frac{1}{3}$ | $\frac{2}{3}$ | $+4$ | $+\frac{80}{243}$ | **Blind ($T=\frac{3}{2}$)** |
| $S_{13}$ | $\frac{3}{2}, \frac{3}{2}^-$ | $2$ | $\frac{4}{3}$ | $\frac{2}{3}$ | $\frac{4}{3}$ | $+8$ | $+\frac{160}{243}$ | **Blind ($T=\frac{3}{2}$)** |

All four off-diagonal couplings ($S_3, S_4, S_7, S_{10}$) have identically zero entries across the entire table because Hartree–Fock is a trace. All 9 diagonal entries are strictly positive, consistent with variational trace positivity of diagonal spectroscopic projectors (`arXiv:2607.26958` Eq. (2.13)). The physical vanishing $A_n = 0$ for the $S=\frac{3}{2}$ quartet channels $S_6, S_9, S_{11}$ follows from Pauli exclusion in $ppn$: $S=\frac{3}{2}$ forces $s_{pp}=1$ with $t_{pp}=1$, requiring odd $l_{pp}=1$ so all relative $P$-wave momentum resides on the like-nucleon pair ($k_p^2$), never on the minority spectator ($k_n^2$). For $T=\frac{3}{2}$ ($S_{12}, S_{13}$), isospin symmetry enforces $A_3 : A_p : A_n = 1 : \frac{2}{3} : \frac{1}{3}$ and $S_{13}/S_{12} = (2\cdot\frac{3}{2}+1)/(2\cdot\frac{1}{2}+1) = 2$.

Expanding $\frac{1}{2}[(1+\alpha)^{a/3}(1-\alpha)^{b/3} + (1-\alpha)^{a/3}(1+\alpha)^{b/3}]$ around $\alpha=0$ yields exact Taylor weights $(\frac{44}{9}, -\frac{4}{9}, -\frac{16}{9})$ at $\mathcal{O}(\alpha^2)$ and $(\frac{110}{243}, -\frac{130}{243}, +\frac{170}{243})$ at $\mathcal{O}(\alpha^4)$ for $(A_3, A_p, A_n)$, producing the exact symmetry-energy coefficients $c_{\mathrm{sym},2}, c_{\mathrm{sym},4}$ in the table (in units of $\frac{k_f^8}{30\pi^4}$). Every $T=3/2$ channel enters $E_{\mathrm{sym},2}$ **positively** ($+4S_{12}+8S_{13}$), while every $T=1/2$ channel enters **negatively**. Because $E_{\mathrm{sym},2}(\rho) \propto k_f^8 \propto \rho^{8/3}$, exact logarithmic differentiation gives $L = 3\rho \partial_\rho E_{\mathrm{sym},2} = 8 E_{\mathrm{sym},2}$ and $K_{\mathrm{sym}} = 9\rho^2 \partial_\rho^2 E_{\mathrm{sym},2} = 40 E_{\mathrm{sym},2}$.

### 3. Species-Resolved In-Medium $2N$ Potential $V_{\mathrm{med}}(\rho_p, \rho_n)$ and Hartree–Fock Sum Rule

Using the exact 3-body antisymmetrizer factorization $\mathcal{A}_6 = (1 - P_{13} - P_{23})(1 - P_{12})$, closing nucleon 3 over species $s \in \{p, n\}$ (with $V_{\mathrm{ball},s}/\rho_s = \frac{1}{2}$) and normalizing the 2-body antisymmetrizer as $\frac{1}{2}(1 - P_{12})$ defines the antisymmetrized normal-ordered in-medium $2N$ potential per unit species density:
$$\frac{V_{\mathrm{med}}^{(s),A}(\mathbf{p}_1',\mathbf{p}_2';\mathbf{p}_1,\mathbf{p}_2)}{\rho_s} = \frac{1}{4}\Big\langle \operatorname{Tr}_{s_3, t_3=s}\!\Big[V_{\mathrm{3N}}^{\mathrm{B}}(1 - P_{13} - P_{23})(1 - P_{12})\Big]\Big\rangle_{|\mathbf{k}_3|\le k_{f,s}}.$$
Projecting $V_{\mathrm{med}}^{(s),A}$ at $\mathbf{P}=\mathbf{p}_1+\mathbf{p}_2=0$ via exact 6-point Gauss–Legendre quadrature onto all non-vanishing partial waves (${}^1S_0, {}^3S_1, {}^3D_1\text{--}{}^3S_1, {}^1P_1, {}^3P_{0,1,2}$) and decomposing ${}^3P_J = V_C + \langle\mathbf{L}\cdot\mathbf{S}\rangle_J V_{LS} + \langle S_{12}\rangle_J V_T$ (with $\langle\mathbf{L}\cdot\mathbf{S}\rangle_J = \{-2,-1,+1\}$ and $\langle S_{12}\rangle_J = \{-4,+2,-\frac{2}{5}\}$), then transforming into $S_{1,\dots,13}$, gives exact closed-form partial waves:

- **$nn$ pair with neutron spectator (per $\rho_n$, i.e. complete PNM)**: **all eleven $T=1/2$ couplings vanish identically**;
  $$V_{nn}^{(n)}({}^1S_0) = \frac{6}{5}(S_{12}+2S_{13})\rho_n k_{f,n}^2, \qquad V_{nn}^{(n)}({}^3P_C) = 2(S_{12}+2S_{13})\rho_n p^2, \qquad V_{nn}^{(n)}({}^3P_{LS}) = 2(S_{13}-S_{12})\rho_n p^2, \qquad V_{nn}^{(n)}({}^3P_T) \equiv 0.$$
  Equivalently, $V_{nn}^{(n)}({}^3P_0) = 6S_{12}\rho_n p^2$, $V_{nn}^{(n)}({}^3P_1) = (4S_{12}+2S_{13})\rho_n p^2$, $V_{nn}^{(n)}({}^3P_2) = 6S_{13}\rho_n p^2$. Since $V = +W_{\mathrm{2N}}\,i(\boldsymbol{\sigma}_1+\boldsymbol{\sigma}_2)\cdot(\mathbf{q}\times\mathbf{p})$ gives $V({}^3P_{LS}) = -2W_{\mathrm{2N}}$, the PNM in-medium spin-orbit strength is strictly $W_{\mathrm{2N}}^{\mathrm{PNM}} = (S_{12}-S_{13})\rho_n$.
- **$nn$ pair with proton spectator (per $\rho_p$)**:
  - ${}^1S_0$: $8 S_1 \rho_p p^2 + \big(\frac{6}{5}S_2 + \frac{4}{5}S_5 + \frac{8}{5}S_8 + \frac{2}{5}S_{12} + \frac{4}{5}S_{13}\big)\rho_p k_{f,p}^2$,
  - ${}^3P_C$: $\big(\frac{4}{3}S_5 + \frac{4}{3}S_6 + \frac{8}{3}S_8 + \frac{8}{3}S_9 + 4 S_{11} + \frac{2}{3}S_{12} + \frac{4}{3}S_{13}\big)\rho_p p^2$,
  - ${}^3P_{LS}$: $\big(-\frac{4}{3}S_5 - \frac{5}{3}S_6 + \frac{2\sqrt{2}}{3}S_7 + \frac{4}{3}S_8 - \frac{4}{3}S_9 + \frac{4\sqrt{5}}{3}S_{10} + 3 S_{11} - \frac{2}{3}S_{12} + \frac{2}{3}S_{13}\big)\rho_p p^2$,
  - ${}^3P_T$: $\big(-\frac{5}{6}S_6 + \frac{5\sqrt{2}}{3}S_7 + \frac{4}{3}S_9 - \frac{2\sqrt{5}}{3}S_{10} - \frac{1}{2}S_{11}\big)\rho_p p^2$.
  (For $pp$ pairs, exchange $\rho_p \leftrightarrow \rho_n$; note the exact Clebsch–Gordan factor $1/3$ for $S_{12}, S_{13}$ relative to $nn$-with-$n$!)
- **$np(T=0)$ pair with proton or neutron spectator (per $\rho_s$)**:
  - ${}^3S_1$: $3 S_2 \rho_s p^2 + \big(\frac{4}{5}S_1 + \frac{2}{5}S_5 + \frac{2}{5}S_6 + \frac{4}{5}S_8 + \frac{4}{5}S_9 + \frac{6}{5}S_{11}\big)\rho_s k_{f,s}^2$,
  - ${}^3D_1\text{--}{}^3S_1$: $2 S_3 \rho_s p'^2$ (**sole channel where $S_3$ enters**),
  - ${}^1P_1$: $(6 S_5 + 12 S_8)\rho_s p^2$.
- **Exact $S_4$ isolation & $\mathbf{P}^2$ Galilean-breaking recoil sum rule**: $S_4$ vanishes identically across all 14 $\mathbf{P}=0$ partial-wave functions (on-shell and off-shell), entering only at $\mathbf{P}\neq 0$. Integrating the $\mathbf{P}=0$ PNM partial waves over the Fermi sea gives $\frac{k_{f,n}^8}{36\pi^4}(S_{12}+2S_{13}) = \frac{5}{6} E_{\mathrm{PNM}}/N$; adding the explicitly extracted $\mathbf{P}^2$ medium-recoil trace reproduces both $A_3$ (PNM) and $C_{\mathrm{SNM}}$ (SNM) identically to $<10^{-12}$ for all 13 spectroscopic couplings.

Converting to Skyrme spin-orbit units via $u_{W_0} = (\hbar c)^8 \rho_0 / (F_\pi^4 \Lambda_\chi^3) = 14.7106\,\mathrm{MeV}\cdot\mathrm{fm}^5$ at $\rho_0 = 0.16\,\mathrm{fm}^{-3}$, the constrained $T=1/2$ fit of `arXiv:2607.26958` Table 5 produces an attractive SNM 2-body spin-orbit strength $W_{\mathrm{2N}}^{\mathrm{eff,SNM}}(\rho_0) = +18.21 \pm 4.71\,\mathrm{MeV}\cdot\mathrm{fm}^5$ ($3.87\sigma$; note that in the un-rearranged Hartree–Fock single-particle spin-orbit field, $V_{\mathrm{med}}$ enters with weight $\frac{1}{2}$ relative to a genuine 2NF, whereas it enters with weight $1$ in the normal-ordered 2-body Hamiltonian). Meanwhile, the elastic-$Nd$-blind $T=3/2$ combination $(s_{12}-s_{13})$ adds $\pm 13.87\,\mathrm{MeV}\cdot\mathrm{fm}^5$ in SNM and $\pm 20.80\,\mathrm{MeV}\cdot\mathrm{fm}^5$ in PNM for independent $s_{12}, s_{13}\sim\mathcal{N}(0,1)$.

### 4. Quantitative $A \le 3$ Blind-Spot Obstruction and Coester-Slope No-Go Bound

With $F_\pi = 92.4\,\mathrm{MeV}$, $\Lambda_\chi = 700\,\mathrm{MeV}$, and $\rho_0 = 0.16\,\mathrm{fm}^{-3}$ ($k_{f,0} = 263.04\,\mathrm{MeV}$, $k_{f,n,0} = 331.41\,\mathrm{MeV}$), the dimensional prefactors are $\frac{k_{f,0}^8}{10\pi^4 F_\pi^4 \Lambda_\chi^3} = 0.9410\,\mathrm{MeV}$ (SNM), $\frac{k_{f,n,0}^8}{30\pi^4 F_\pi^4 \Lambda_\chi^3} = 1.9917\,\mathrm{MeV}$ (PNM), and $\frac{k_{f,0}^8}{30\pi^4 F_\pi^4 \Lambda_\chi^3} = 0.3137\,\mathrm{MeV}$ ($E_{\mathrm{sym},2}$). Because the three elastic-$Nd$-blind LECs $(s_2, s_{12}, s_{13})$ enter with coefficients $(\frac{1}{2}, \frac{2}{3}, \frac{4}{3})$ in $C_{\mathrm{SNM}}$, $(0, 1, 2)$ in $A_3$, and $(-2, 4, 8)$ in $c_{\mathrm{sym},2}$, independent natural priors $s_2, s_{12}, s_{13} \sim \mathcal{N}(0,1^2)$ (conservative by $2.53\times$ relative to the RMS $2.535$ of the 9 fitted $s_i$ in `arXiv:2607.26958` Table 5) yield irreducible blind-spot $1\sigma$ uncertainties:
$$\sigma_{\mathrm{blind}}(E_{\mathrm{SNM}}/A) = \frac{\sqrt{89}}{6}(0.9410) = 1.480\,\mathrm{MeV}, \qquad \sigma_{\mathrm{blind}}(E_{\mathrm{PNM}}/N) = \sqrt{5}(1.9917) = 4.454\,\mathrm{MeV},$$
$$\sigma_{\mathrm{blind}}(E_{\mathrm{sym},2}) = \sqrt{84}(0.3137) = 2.875\,\mathrm{MeV}, \qquad \sigma_{\mathrm{blind}}(L) = 23.00\,\mathrm{MeV}, \qquad \sigma_{\mathrm{blind}}(K_{\mathrm{sym}}) = 115.0\,\mathrm{MeV}.$$

For any background SNM equation of state $E_{\mathrm{bg}}(n)$ saturating at $(n_0, E_0)$ with incompressibility $K_\infty = 9 n_0^2 E_{\mathrm{bg}}''(n_0)$, adding a first-order N$^4$LO contact perturbation $\Delta E(n) = \epsilon (n/n_0)^{8/3}$ shifts the saturation point at leading order by $\Delta E_0 = +\epsilon$ (by the envelope theorem) and $\Delta n_0 = -\frac{8\epsilon/(3 n_0)}{K_\infty/(9 n_0^2)} = -\frac{24 n_0}{K_\infty}\epsilon$, locking the saturation trajectory to the strictly negative Coester slope
$$\frac{d E_0}{d n_0} = -\frac{K_\infty}{24 n_0} < 0.$$
Fitting smooth degree-4 polynomials (max fit residual $<0.016\,\mathrm{MeV}$) to the exact published N$^3$LO EMN 450 and 500 SNM tables of Drischler et al. (`arXiv:2004.07805` Tables 1–2) gives unperturbed minima $(0.1709\,\mathrm{fm}^{-3}, -14.712\,\mathrm{MeV}, K_\infty=295.9\,\mathrm{MeV})$ (slope $-72.2\,\mathrm{MeV}\cdot\mathrm{fm}^3$) and $(0.1675\,\mathrm{fm}^{-3}, -14.128\,\mathrm{MeV}, K_\infty=250.9\,\mathrm{MeV})$ (slope $-62.4\,\mathrm{MeV}\cdot\mathrm{fm}^3$). Because both interactions sit in the **too-dense and underbound** quadrant relative to Drischler et al.'s empirical saturation center $(0.157\,\mathrm{fm}^{-3}, -15.97\,\mathrm{MeV})$, the vector to empirical saturation has **positive** slope ($\Delta E_0/\Delta n_0 \approx +90\text{ to }+175\,\mathrm{MeV}\cdot\mathrm{fm}^3$), nearly orthogonal to the negative $\rho^{8/3}$ trajectory. Minimizing the Mahalanobis distance $D^2$ over all $\epsilon \in [-3, +3]\,\mathrm{MeV}$ keeping $n_0 \in [0.065, 0.205]\,\mathrm{fm}^{-3}$ yields a strict first-order no-go bound: $\min D^2 = 25.54$ ($\max p_{\mathrm{SetA}\,t_9} = 0.00235$) for EMN 450 and $\min D^2 = 39.42$ ($\max p = 0.00051$) for EMN 500. Even after adding the full published GP-B N$^3$LO EFT truncation covariance $\Sigma_{\mathrm{GP\text{-}B}}$ (`arXiv:2004.07805` Eqs. (11)–(12), which itself tilts along the negative Coester slope with $\rho \approx -0.92$), the moment-matched tension remains $\min D^2_{\mathrm{mm}} = 12.00$ ($p \le 0.00247$) for EMN 450 and $\min D^2_{\mathrm{mm}} = 16.68$ ($p \le 0.00024$) for EMN 500.

### 5. Unified Bayesian Empirical-Saturation & Calcium-Chain Residual Audit

For Drischler et al.'s (`arXiv:2405.02748`) empirical saturation distributions—Set A Skyrme+RMF bivariate $t_{\nu=9}(\mu,\Psi)$ with $\mu=(0.157, -15.97)$, $\Psi=[[0.005^2, 0.017^2],[0.017^2, 0.17^2]]$; Set B $t_9$ with $\mu=(0.158, -15.96)$, $\Psi=[[0.005^2, 0.019^2],[0.019^2, 0.19^2]]$; and Skyrme-only $t_{17}$—exact point-estimate tail probabilities follow $p = (1 + D^2/\nu)^{-\nu/2}$. For full-covariance Gaussian theory PPDs $X_{\mathrm{th}} \sim \mathcal{N}(\mu_{\mathrm{th}}, \Sigma_{\mathrm{th}})$, writing $X_{\mathrm{emp}} = \mu_{\mathrm{emp}} + Z/\sqrt{W/\nu}$ ($W\sim\chi^2_\nu$) yields the exact marginal density of $\Delta = X_{\mathrm{th}} - X_{\mathrm{emp}}$ via 32-point Gauss–Laguerre quadrature over $W$, from which we compute the exact invariant highest-posterior-density (HPD) compatibility $p$-value $p_{\mathrm{HPD}} = P_\Delta(p_\Delta(\Delta) \le p_\Delta(0))$ using $2\times 10^5$ Monte Carlo draws.

Combining the exact saturation audit with the downloaded Zenodo datasets (`arXiv:2512.11723`, `arXiv:2512.20454`, `arXiv:2601.08199`) and published Ca tables (`arXiv:2411.16014`, `arXiv:2509.24671`, `arXiv:2601.20942`)—strictly distinguishing true free-space hold-out interactions from interactions calibrated to $A\ge 14$ or SNM—establishes that no published chiral EFT Hamiltonian passes simultaneous consistency:
- **Strictly hold-out ($A\le 4$)**: LENPIC SMS (`arXiv:2206.13303`) underpredicts $^{40,48}\mathrm{Ca}$ radii by $\sim 0.5\,\mathrm{fm}$; $\Delta\mathrm{NNLO}(450)$ saturates at $(0.1827, -17.18)$ ($p_{\mathrm{SetA}\,t_9} < 10^{-4}$); `1.8/2.0 (EM)` (SRG-inconsistent) saturates at $(0.191, -17.2)$ ($p < 10^{-4}$), underpredicts $R_{\mathrm{ch}}(^{48}\mathrm{Ca})$ by $3.26\sigma$ even under full SVD-EFT UQ (`arXiv:2509.24671`), and gives $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52} = 0.2603\,\mathrm{fm}^2$ at IMSRG(3)-$N^7$ (`arXiv:2411.16014`, $-50.9\%$ vs exp $0.530(5)\,\mathrm{fm}^2$).
- **Non-hold-out ($A\ge 14$ or SNM calibrated)**: GP-B EMN 450/500 fail empirical saturation at $p_{\mathrm{HPD}} = 0.0065$ and $0.0011$ (and underbind Ca by $\sim 2\,\mathrm{MeV}/A$ in `arXiv:1904.12611`); `Hüther` (`arXiv:1911.04955`, `arXiv:2005.01958`) fails to saturate SNM altogether; $\Delta\mathrm{NNLO}_{\mathrm{GO}}(394)$ sacrifices free-space $NN$ ($\chi^2/\mathrm{datum} \approx 20\text{--}33$, `arXiv:2107.06452`) and saturates at $(0.1680, -16.91)$ ($p=0.0002$); `PPD_many` (`arXiv:2212.13203`) passes SNM ($p_{\mathrm{HPD}}=0.3426$) but fails mid-shell $^{41\text{--}47}\mathrm{Ca}$ $\Delta^{(3)}$ by $4.56\text{--}6.95\sigma$ (`arXiv:2601.20942`); `Idaho local+lnl` (`arXiv:2601.08199`, no SNM computed) gives $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52} = 0.2433\,\mathrm{fm}^2$ ($-54.1\%$); `EMN+F_2` (`arXiv:2512.20454`) gives $0.3017$ (N$^2$LO) and $0.3466\,\mathrm{fm}^2$ (N$^3$LO) with a strictly monotonic Pareto anti-correlation against $E(^{48}\mathrm{Ca})$ (Spearman $\rho_S = +0.9429$, Pearson $r = +0.7414$); and $\mathrm{N}^3\mathrm{LO}_{\mathrm{Texas}}$ (`arXiv:2512.11723`, calibrated to $^{16}\mathrm{O}$ and validated/selected on $^{22,24}\mathrm{O}, {}^{40,48}\mathrm{Ca}$, $(0.1580, -16.46)$, $p_{\mathrm{SetA}\,t_9}=0.0356$) gives $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52} = 0.3469\,\mathrm{fm}^2$ ($-34.5\%$ shortfall).

## Verification

All analytical identities, convention mappings, species-resolved partial waves, Hartree–Fock sum rules, nonlinear saturation-shift bounds, Gauss–Laguerre Bayesian compatibility convolutions, and Zenodo/table Ca-chain residuals are independently verified by `/workspace/submission/PC-005347/verify.py` (Python 3 using only stdlib + `numpy` + `scipy`, zero network access, `python3 -B -W error` exits `0` in $18.59\,\mathrm{s}$ with zero warnings). Key automated assertions passed:

- **Basis transformation & external triton check**: $\|M M_{\mathrm{AppC}}^{-1} - I\|_\infty = 1.250\times 10^{-15}$; $\max_i |\langle V_{S_i}\rangle_{{}^3\mathrm{H}}^{\mathrm{calc}} - \langle V_{S_i}\rangle_{{}^3\mathrm{H}}^{\mathrm{Tab.1}}| = 0.0013\,\mathrm{MeV}$.
- **Direct 64-dim ANM HF trace**: Exact agreement ($<10^{-12}$) with all closed-form rational expressions for $(A_3, A_p, A_n)$, $C_{\mathrm{SNM}}$, $C_{\mathrm{PNM}} \equiv S_{12}+2S_{13}$, $E_{\mathrm{sym},2}$, $E_{\mathrm{sym},4}$, and exact Taylor check at $\alpha=0.01$ ($<10^{-10}$).
- **Convention audit & `arXiv:2608.06610` reproduction**: Exact reproduction of Table `EvA` ($-0.7220$ vs $-0.7219\,\mathrm{MeV}$), Table `EN` ($+81.024\,\mathrm{MeV}$ under Kaiser's sign vs true Bochum $-81.024\,\mathrm{MeV}$), GKV/Kaiser spin-orbit $V_{\mathrm{med}}$ coefficients ($<10^{-12}$), and exact vanishing of PNM ($-2.1\times 10^{-15}\,\mathrm{MeV}$) for the `arXiv:2607.26958` Table 5 fit.
- **Species-resolved $V_{\mathrm{med}}(\rho_p,\rho_n)$ & exact sum rules**: Exact partial-wave formulas across $nn$-with-$p$, $nn$-with-$n$ (PNM), and $np(T=0)$ ($<10^{-12}$), exact $S_4$ vanishing at $\mathbf{P}=0$ across all 14 partial-wave projections, and exact recovery of both $A_3$ and $C_{\mathrm{SNM}}$ from $\mathbf{P}=0$ partial waves plus $\mathbf{P}^2$ medium recoil ($<10^{-12}$).
- **Blind-spot & Coester no-go bounds**: Exact $\sigma_{\mathrm{blind}}$ values, nonlinear shifted saturation intervals on published N$^3$LO EMN 450/500 tables, and both point-estimate and GP-B-covariance no-go bounds ($p \le 0.00247$ and $p \le 0.00024$).
- **Unified Bayesian saturation & Ca audit**: Exact $t_9$/$t_{17}$ tail probabilities across 12 point-estimate Hamiltonians and 3 full-covariance PPDs, exact $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52}$ deficits ($-34.5\%$ to $-65.7\%$), Vernik Pareto monotonicity ($\rho_S = +0.9429$), Plies $3.26\sigma$ $^{48}\mathrm{Ca}$ $R_{\mathrm{ch}}$ tension, and Scalesi $4.56\text{--}6.95\sigma$ mid-shell Ca $\Delta^{(3)}$ tension.

Verbatim stdout from `python3 -B -W error /workspace/submission/PC-005347/verify.py`:

```text
==============================================================================
1. SPECTROSCOPIC BASIS TRANSFORMATION & TRITON TABLE 1 CROSS-CHECK (2607.26958)
==============================================================================
  max |M @ Minv_AppC - I|          = 1.250e-15  [PASS]
  max |<V_S>_3H - Table 1 (2607)|  = 0.0013 MeV (3-decimal table rounding)  [PASS]

==============================================================================
2. FIRST-PRINCIPLES ARBITRARY-ALPHA ANM EOS & SYMMETRY ENERGY IN S_{1..13}
==============================================================================
  Exact ANM EOS coefficients (A_3, A_p, A_n), C_SNM, C_PNM, E_sym,2, E_sym,4 VERIFIED to <1e-12! [PASS]
  Exact identity C_PNM = S_12 + 2 S_13 (all 11 T=1/2 LECs vanish identically) [PASS]
  Exact vanishing of off-diagonal LECs (S_3, S_4, S_7, S_10) for ALL alpha in [0,1] [PASS]

==============================================================================
3. GKV/KAISER VS BOCHUM/WGS CONVENTION AUDIT & CORRECTED 2608.06610 RESULTS
==============================================================================
  Prefactors at rho_0=0.16 fm^-3: SNM=0.9410 MeV, PNM=1.9917 MeV, Sym=0.3137 MeV
  Leading c_E=0.13 SNM E/A(0.16): -0.7220 MeV (2608.06610 Table EvA: -0.7219 MeV) [PASS]
  WGS22 in 2608.06610 (wrong sign): SNM=+41.311 MeV, PNM=+81.024 MeV
  WGS22 TRUE Bochum sign:           SNM=-41.311 MeV, PNM=-81.024 MeV
  2607.26958 Tab.5 (s2=s12=s13=0) TRUE sign:
    SNM E/A(0.16)     = +0.1829 ± 0.5125 MeV (1sig quad; linear bound ±1.0765 MeV)
    PNM E/N(0.16)     = -2.1e-15 MeV (IDENTICALLY ZERO!)
    E_sym,2(0.16)     = -0.4359 ± 0.3950 MeV  =>  L = -3.49 ± 3.16 MeV

==============================================================================
4. SPECIES-RESOLVED IN-MEDIUM 2N PARTIAL WAVES V_med(rho_p, rho_n) IN S_{1..13}
==============================================================================
  Exact GKV/Kaiser <-> Bochum/WGS dictionary (E_i^GKV=-E_i^B; E_{7,8}^GKV=+2 E_{7,8}^B) VERIFIED! [PASS]
  Exact species-resolved partial-wave tables (nn-p, nn-n/PNM, np T=0) VERIFIED to <1e-12! [PASS]
  Exact HF sum rules (P=0 partial waves + P^2 recoil = exact A_3 & C_SNM) VERIFIED to <1e-12! [PASS]
  PNM P=0 partial-wave fraction = 5/6 exact (remaining 1/6 from P^2 Galilean-breaking recoil) [PASS]
  In-medium spin-orbit W_2N^eff(rho_0) [unit = 14.7106 MeV fm^5]:
    SNM T=1/2 (2607.26958 Tab.5): +18.21 ± 4.71 MeV fm^5 (3.87 sigma attractive!)
    T=3/2 blind-spot 1sig (s12,s13 ~ N(0,1)): SNM ±13.87 MeV fm^5, PNM ±20.80 MeV fm^5

==============================================================================
5. FREE-SPACE A<=3 BLIND-SPOT OBSTRUCTION & COESTER-SLOPE NO-GO BOUND (EMN N3LO)
==============================================================================
  RMS of the 9 fitted s_i in 2607.26958 Table 5 = 2.535 (so sigma_nat=1 is conservative by 2.53x!)
  Irreducible A<=3 blind-spot 1sig uncertainties at rho_0=0.16 fm^-3 (s_2, s_12, s_13 ~ N(0,1)):
    sigma_blind(E_SNM/A) = ±1.480 MeV   (sigma_blind(K_inf) = ±59.2 MeV)
    sigma_blind(E_PNM/N) = ±4.454 MeV
    sigma_blind(E_sym,2) = ±2.875 MeV  (sigma_blind(L) = ±23.00 MeV, sigma_blind(K_sym) = ±115.0 MeV)
  EMN 450 N3LO: unpert (n0=0.1709, E0=-14.712, K=295.9 MeV, slope -K/(24n0)=-72.2 MeV fm^3)
    +-1sig blind span: n0 in [0.1504, 0.2024] (width 0.0520 fm^-3), E0 in [-16.910, -13.227] (width 3.684 MeV)
    Point no-go bound:    min D^2=25.54, max p(SetA t9)=0.00235 at eps=-0.54 MeV
    GP-B cov no-go bound: min D^2_mm=12.00, max p_mm=0.00247 at eps=-0.21 MeV
  EMN 500 N3LO: unpert (n0=0.1675, E0=-14.128, K=250.9 MeV, slope -K/(24n0)=-62.4 MeV fm^3)
    +-1sig blind span: n0 in [0.1458, 0.2046] (width 0.0588 fm^-3), E0 in [-16.290, -12.742] (width 3.548 MeV)
    Point no-go bound:    min D^2=39.42, max p(SetA t9)=0.00051 at eps=-0.85 MeV
    GP-B cov no-go bound: min D^2_mm=16.68, max p_mm=0.00024 at eps=-0.57 MeV

==============================================================================
6. UNIFIED BAYESIAN EMPIRICAL SATURATION & CALCIUM CHAIN AUDIT (2015-2026)
==============================================================================
  --- Point-estimate saturation vs Drischler et al. 2024 ---
    DeltaNNLO(450) CCD(T)      [Hold-out (A<=4)   ] (0.1827, -17.18): pA=0.0000 (CR 100.0%), pB=0.0000, pSkyr=0.0000
    1.8/2.0 (EM) MBPT3         [SRG-inc (A<=4)    ] (0.1910, -17.20): pA=0.0000 (CR 100.0%), pB=0.0000, pSkyr=0.0000
    N2LO EMN 450 MBPT3         [Non-HO (SNM-fit)  ] (0.1670, -15.80): pA=0.1837 (CR  81.6%), pB=0.2480, pSkyr=0.1652
    N2LO EMN 500 MBPT3         [Non-HO (SNM-fit)  ] (0.1650, -14.50): pA=0.0000 (CR 100.0%), pB=0.0001, pSkyr=0.0000
    1.8/2.0 (EM7.5) MBPT3      [SRG-inc (16O-fit) ] (0.1710, -17.60): pA=0.0000 (CR 100.0%), pB=0.0000, pSkyr=0.0000
    1.8/2.0 (sim7.5) MBPT3     [SRG-inc (16O-fit) ] (0.1720, -17.50): pA=0.0000 (CR 100.0%), pB=0.0000, pSkyr=0.0000
    DeltaNLO_GO(450) MBPT3     [Non-HO (SNM,badNN)] (0.1760, -17.40): pA=0.0000 (CR 100.0%), pB=0.0000, pSkyr=0.0000
    DeltaNNLO_GO(450) MBPT3    [Non-HO (SNM,badNN)] (0.1740, -18.00): pA=0.0000 (CR 100.0%), pB=0.0000, pSkyr=0.0000
    DeltaNNLO_GO(394) MBPT3    [Non-HO (SNM,badNN)] (0.1650, -16.90): pA=0.0004 (CR 100.0%), pB=0.0006, pSkyr=0.0000
    DeltaNNLO_GO(394) CCD(T)   [Non-HO (SNM,badNN)] (0.1680, -16.91): pA=0.0002 (CR 100.0%), pB=0.0004, pSkyr=0.0000
    NNLO_sat CCD(T)            [Non-HO (O/C,badNN)] (0.1748, -16.71): pA=0.0003 (CR 100.0%), pB=0.0004, pSkyr=0.0000
    N3LO_Texas Lam-CCD(T)      [Non-HO (16O+Ca)   ] (0.1580, -16.46): pA=0.0356 (CR  96.4%), pB=0.0558, pSkyr=0.0214
  --- Full-covariance PPD saturation vs Drischler et al. 2024 ---
    GP-B EMN 500 N3LO (2004.07805)   (rho=-0.918): SetA p_HPD=0.0011 (d2_mm=17.00), SetB p_HPD=0.0020, Skyr p_HPD=0.0002
    GP-B EMN 450 N3LO (2004.07805)   (rho=-0.923): SetA p_HPD=0.0065 (d2_mm=11.61), SetB p_HPD=0.0104, Skyr p_HPD=0.0022
    DeltaNNLO(394) PPD_many (2212)   (rho=-0.705): SetA p_HPD=0.3426 (d2_mm=2.18), SetB p_HPD=0.3512, Skyr p_HPD=0.3373
  --- Universal Calcium delta<R_ch^2>^{48,52} deficit (Exp = 0.530 ± 0.005 fm^2) ---
    1.8/2.0 (EM) IMSRG(2) [2411.16014 Tab.1]      : 0.2656 fm^2  (deficit -0.2644 fm^2, -49.9%)
    1.8/2.0 (EM) IMSRG(3)-N7 [2411.16014 Tab.1]   : 0.2603 fm^2  (deficit -0.2697 fm^2, -50.9%)
    Idaho local+local [2601.08199 Zenodo fig3]    : 0.1820 fm^2  (deficit -0.3480 fm^2, -65.7%)
    Idaho local+lnl [2601.08199 Zenodo fig3]      : 0.2433 fm^2  (deficit -0.2867 fm^2, -54.1%)
    EMN N2LO+F2 16O-refit [2512.20454 Zenodo]     : 0.3017 fm^2  (deficit -0.2283 fm^2, -43.1%)
    EMN N3LO+F2 16O-refit [2512.20454 Zenodo]     : 0.3466 fm^2  (deficit -0.1834 fm^2, -34.6%)
    N3LO_Texas SR-IMSRG(3f2) [2512.11723 Zenodo]  : 0.3469 fm^2  (deficit -0.1831 fm^2, -34.5%)
  Vernik (2512.20454) E(48Ca) vs delta<R_ch^2>^48,52: Pearson r=+0.7414, Spearman rho=+0.9429 (strictly monotonic at N2LO & N3LO!) [PASS]
  Scalesi (2601.20942) mid-shell 41-47Ca Delta^(3) underprediction: z in [4.56, 6.95] sigma [PASS]
  Plies (2509.24671) 1.8/2.0(EM) 48Ca R_ch SVD-EFT (E2): 3.288(+0.058/-0.048) vs 3.477 fm => 3.26 sigma [PASS]

==============================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in 18.59 s!
==============================================================================
```

## Sources

Every source listed below was opened and verified directly from arXiv LaTeX/PDF sources or Zenodo datasets:

1. R. Machleidt and F. Sammarruca, *Recent advances in chiral EFT based nuclear forces and their applications*, Prog. Part. Nucl. Phys. **137**, 104117 (2024), https://arxiv.org/abs/2402.14032, DOI: `10.1016/j.ppnp.2024.104117` (posed problem: Sec. 6.1.1 & 6.2).
2. J. Solà Cava, A. A. Filin, S. Heihoff, H. P. Huesmann, and E. Epelbaum, *Spectroscopic basis for short-range three-nucleon forces* (2026), https://arxiv.org/abs/2607.26958.
3. F. Sammarruca and T. Ajagbonna, *Revised analysis of the strengths of the contact potential at N$^4$LO through nuclear and neutron matter* (2026), https://arxiv.org/abs/2608.06610.
4. E. Filandri, L. Girlanda, and Y. Capitani, *Partial-wave decomposition of isospin-projected subleading three-nucleon contact interactions* (2026), https://arxiv.org/abs/2601.19033.
5. H. Witała, J. Golak, and R. Skibiński, *Significance of chiral three-nucleon force contact terms for understanding of elastic nucleon-deuteron scattering*, Phys. Rev. C **105**, 054004 (2022), https://arxiv.org/abs/2203.08499, DOI: `10.1103/PhysRevC.105.054004`.
6. N. Kaiser and V. Niessner, *Density-dependent NN-interaction from subleading chiral 3N-forces: short-range terms and relativistic corrections*, Phys. Rev. C **98**, 054002 (2018), https://arxiv.org/abs/1810.09412.
7. H. P. Huesmann, H. Krebs, and E. Epelbaum, *Subleading $D$-like Three-Nucleon Interactions* (2026), https://arxiv.org/abs/2602.12879.
8. H. Krebs and E. Epelbaum, *Towards consistent nuclear interactions from chiral Lagrangians II: Symmetry preserving regularization* (2024), https://arxiv.org/abs/2312.13932.
9. D. F. Ramírez Jiménez, S. Heihoff, J. Golak, E. Epelbaum, H. Krebs et al., *Challenging chiral EFT with tritium beta decay* (2026), https://arxiv.org/abs/2606.26926.
10. E. Epelbaum, A. M. Gasparyan, J. Gegelia, D. Hog, and H. Krebs, *Scrutiny of the new class of three-nucleon forces* (2025/2026), https://arxiv.org/abs/2512.14117.
11. C. Drischler, P. G. Giuliani, S. Bezoui, J. Piekarewicz, and F. Viens, *A Bayesian mixture model approach to quantifying the empirical nuclear saturation point*, Phys. Rev. C **110**, 044320 (2024), https://arxiv.org/abs/2405.02748.
12. C. Drischler, J. A. Melendez, R. J. Furnstahl, and D. R. Phillips, *Quantifying uncertainties and correlations in the nuclear-matter equation of state*, Phys. Rev. C **102**, 054315 (2020), https://arxiv.org/abs/2004.07805.
13. C. Drischler, K. Hebeler, and A. Schwenk, *Chiral interactions up to next-to-next-to-next-to-leading order and nuclear saturation*, Phys. Rev. Lett. **122**, 042501 (2019), https://arxiv.org/abs/1710.08220.
14. F. Marino, W. G. Jiang, and S. J. Novario, *Diagrammatic ab initio methods for infinite nuclear matter with modern chiral interactions*, Phys. Rev. C **110**, 054322 (2024), https://arxiv.org/abs/2407.17098.
15. F. Alp, Y. Dietz, K. Hebeler, and A. Schwenk, *Equation of state and Fermi liquid properties of dense matter based on chiral effective field theory interactions*, Phys. Rev. C **112**, 055802 (2025), https://arxiv.org/abs/2504.18259.
16. W. G. Jiang, C. Forssén, T. Djärv, and G. Hagen, *Nuclear-matter saturation and symmetry energy within $\Delta$-full chiral effective field theory*, Phys. Rev. C **109**, L061302 (2024), https://arxiv.org/abs/2212.13203.
17. B. S. Hu, A. Ekström, C. Forssén, G. Hagen, W. G. Jiang, T. Miyagi, and T. Papenbrock, *Neutron drip line in calcium isotopes from a chiral interaction* ($\mathrm{N}^3\mathrm{LO}_{\mathrm{Texas}}$, rev. Oct 2026), https://arxiv.org/abs/2512.11723; Zenodo dataset DOI: `10.5281/zenodo.18065745`.
18. M. Heinz, T. Miyagi, S. R. Stroberg, A. Tichai, K. Hebeler, and A. Schwenk, *Improved structure of calcium isotopes from ab initio calculations*, Phys. Rev. C **111**, 034311 (2025), https://arxiv.org/abs/2411.16014.
19. T. Plies, M. Heinz, and A. Schwenk, *Bayesian uncertainty quantification of chiral nucleon-nucleon interactions in finite nuclei* (2026), https://arxiv.org/abs/2509.24671.
20. M. Companys Franzke, A. Tichai, K. Hebeler, and A. Schwenk, *Hartree-Fock emulators for nuclei: Application to charge radii of $^{48,52}\mathrm{Ca}$* (2026), https://arxiv.org/abs/2510.08362.
21. U. Vernik, K. Hebeler, and A. Schwenk, *Impact of quark-mass-dependent three-nucleon forces on medium-mass and heavy nuclei* (2026), https://arxiv.org/abs/2512.20454; Zenodo dataset DOI: `10.5281/zenodo.20119597`.
22. R. Z. Hu, J. G. Li, S. Q. Fan, and F. R. Xu, *Ab initio calculations with local chiral interactions*, Phys. Rev. C **114**, 014313 (2026), https://arxiv.org/abs/2601.08199; Zenodo dataset DOI: `10.5281/zenodo.18516408`.
23. A. Scalesi, A. Ekström, C. Forssén, and G. Hagen, *Chiral interactions and superfluidity in the calcium isotopic chain* (2026), https://arxiv.org/abs/2601.20942.
24. P. Demol, U. Vernik, T. Duguet, and A. Tichai, *Charge radii along the tin isotopic chain from ab initio Bogoliubov coupled-cluster theory*, Phys. Lett. B **878**, 140524 (2026), https://arxiv.org/abs/2602.22030.
25. P. Arthuis, K. Hebeler, and A. Schwenk, *Neutron-rich nuclei and neutron skins from chiral low-resolution interactions* (2024/2026), https://arxiv.org/abs/2401.06675.
26. P. Maris et al. (LENPIC Collaboration), *Nuclear properties with semilocal momentum-space regularized chiral interactions beyond N$^2$LO*, Phys. Rev. C **106**, 064002 (2022), https://arxiv.org/abs/2206.13303.
27. W. G. Jiang et al., *Accurate bulk properties of nuclei from $A=2$ to $\infty$ from potentials with $\Delta$ isobars*, Phys. Rev. C **102**, 054301 (2020), https://arxiv.org/abs/2006.16774.
28. Y. Nosyk, D. R. Entem, and R. Machleidt, *Nucleon-nucleon potentials from $\Delta$-full chiral EFT and implications*, Phys. Rev. C **104**, 054001 (2021), https://arxiv.org/abs/2107.06452.
29. J. Hoppe, C. Drischler, K. Hebeler, A. Schwenk, and J. Simonis, *Probing chiral interactions up to next-to-next-to-next-to-leading order in medium-mass nuclei*, Phys. Rev. C **100**, 024318 (2019), https://arxiv.org/abs/1904.12611.
30. T. Hüther, K. Vobig, K. Hebeler, R. Machleidt, and R. Roth, *Family of Chiral Two- plus Three-Nucleon Interactions for Accurate Nuclear Structure Studies*, Phys. Lett. B **808**, 135651 (2020), https://arxiv.org/abs/1911.04955.
31. F. Sammarruca and R. Millerson, *Exploring the relationship between nuclear matter and finite nuclei with chiral two- and three-nucleon forces*, Phys. Rev. C **102**, 034313 (2020), https://arxiv.org/abs/2005.01958.
32. A. Ekström et al., *Accurate nuclear radii and binding energies from a chiral interaction*, Phys. Rev. C **91**, 051301(R) (2015) [Erratum Phys. Rev. C **109**, 059901 (2024)], https://arxiv.org/abs/1502.04682.
33. T. Fukui, G. De Gregorio, and A. Gargano, *Impact of tensor-rank components of chiral three-nucleon forces on the single-particle structure of calcium isotopes* (2026), https://arxiv.org/abs/2607.14458.
34. OpenRSI Physics Commons Issue #8311 (`challenge-upheld`, Dec 2026), https://github.com/OpenRSI-Foundation/physics-commons/issues/8311.

## Comparison with known results

**Earlier submissions on Physics Commons**: Verified via the GitHub Issues API (`OpenRSI-Foundation/physics-commons`) that **0 prior solution submissions** exist for `PC-5347` / `PC-005347`; the sole matching issue is closed metadata challenge `#8311` (`challenge-upheld`, Dec 2026), which corrected erroneous claims attributing nuclear-matter calculations to `arXiv:2601.08199` (finite nuclei only) and doubling the Hamiltonian count in `arXiv:2602.22030` (3 Hamiltonians benchmarked on Sn, not 6).

1. **Relative to Solà Cava et al. (`arXiv:2607.26958`, Jul 2026) and Filandri et al. (`arXiv:2601.19033`, Jan 2026)**: Those works introduced the spectroscopic basis $S_{1,\dots,13}$ and performed partial-wave fits exclusively in the 3-nucleon sector ($^3\mathrm{H}$ and elastic $Nd$ scattering), without computing any nuclear-matter equation of state or in-medium $2N$ interaction. We extend their spectroscopic basis directly into arbitrary-asymmetry nuclear matter ($E_{\mathrm{ANM}}, E_{\mathrm{SNM}}, E_{\mathrm{PNM}}, E_{\mathrm{sym},2}, E_{\mathrm{sym},4}, L, K_{\mathrm{sym}}$) and species-resolved in-medium $2N$ partial waves ($V_{\mathrm{med}}(\rho_p,\rho_n)$), proving the exact channel-isolation rules ($S_4=0$ at $\mathbf{P}=0$; $S_3$ isolated to ${}^3D_1\text{--}{}^3S_1$; $S_1\leftrightarrow S_2$ pairing/effective-range duality; PNM strictly governed by $S_{12}, S_{13}$) and correcting the typographical $\boldsymbol{\tau}_i\cdot\boldsymbol{\tau}_j$ for $E_8$ in Eq. (2.1) of `arXiv:2607.26958`.
2. **Relative to Sammarruca & Ajagbonna (`arXiv:2608.06610`, Oct 2026) and Kaiser (`arXiv:1810.09412`, *PRC* **103**, 054002 (2021))**: Kaiser derived SNM/PNM energies and $V_{\mathrm{med}}$ solely in the GKV operator basis $E_{1,\dots,13}^{\mathrm{GKV}}$; Sammarruca & Ajagbonna converted the `arXiv:2607.26958` spectroscopic fit back into $e_i$ numerically, encountered an unexplained near-zero PNM result ("under current investigation"), and plugged Bochum/Witała $E_i^{\mathrm{B}}$ values into Kaiser's GKV-signed equations without the required overall minus sign. Our exact transformation resolves the PNM vanishing identically ($C_{\mathrm{PNM}} \equiv S_{12}+2S_{13}$), establishes the exact GKV-vs-Bochum dictionary (reversing the sign of `WGS22` from $+41.3/+81.0$ to $-41.3/-81.0\,\mathrm{MeV}$ and of `arXiv:2607.26958` SNM to $+0.183 \pm 0.513\,\mathrm{MeV}$), eliminates off-diagonal error contamination ($S_3, S_4, S_7, S_{10}$), and proves quantitatively why the elastic-$Nd$-blind triplet $(s_2, s_{12}, s_{13})$ introduces irreducible uncertainties exceeding the empirical saturation width by $2.6\text{--}4.6\times$, while the $\rho^{8/3}$ Coester slope prevents any first-order N$^4$LO contact from fixing underbound-overdense N$^3$LO EMN 450/500 EOSs.
3. **Relative to Drischler et al. (`arXiv:2405.02748`), Marino et al. (`arXiv:2407.17098`), Alp et al. (`arXiv:2504.18259`), Hu et al. (`arXiv:2512.11723`), Vernik et al. (`arXiv:2512.20454`), and Scalesi et al. (`arXiv:2601.20942`)**: Prior studies evaluated individual subsets of interactions or observables visually or without exact heavy-tailed $t_9$ convolutions. We unify the full 2015–2026 suite under a single hold-out-separated Bayesian criterion, providing the first exact Gauss–Laguerre HPD compatibility $p$-values for GP-B EMN 450/500 and `PPD_many`, extracting the unreported $\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52} = 0.3469\,\mathrm{fm}^2$ ($-34.5\%$) directly from the $\mathrm{N}^3\mathrm{LO}_{\mathrm{Texas}}$ Zenodo archive, quantifying the monotonic $E(^{48}\mathrm{Ca})$–$\delta\langle R_{\mathrm{ch}}^2\rangle^{48,52}$ Pareto trade-off ($\rho_S = +0.9429$) in `arXiv:2512.20454`, and linking the $4.56\text{--}6.95\sigma$ Ca pairing deficit (`arXiv:2601.20942`) and isovector spin-orbit evolution directly to the elastic-$Nd$-blind N$^4$LO couplings $(S_2, S_{12}, S_{13})$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-095 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
