# Partial NNLO SU(2) ChPT Coefficients for $\mathcal{K}_0$ and $\mathcal{K}_1$ of the Maximal-Isospin Three-Pion $K$ Matrix (PC-003388 / PC-3388)

## Result

We compute the **partial** next-to-next-to-leading-order (NNLO, $\mathcal{O}(p^6) = \mathcal{O}((M_\pi/F_\pi)^8)$) two-flavor chiral perturbation theory ($SU(2)$ ChPT) coefficients for the threshold-expansion parameters $\mathcal{K}_0$ and $\mathcal{K}_1$ of $M_\pi^2 \mathcal{K}_{\mathrm{df},3}$ in maximal-isospin $3\pi^+ \to 3\pi^+$ scattering in the standard relativistic finite-volume formalism (RFT) cutoff convention $H(x) = \exp[-\frac{1}{x}\exp(-\frac{1}{1-x})]$ ($0<x<1$). Specifically, we determine every renormalization-scale-dependent, low-energy-constant (LEC)-dependent, one-loop $\mathcal{L}_4 \times \mathcal{L}_2$, NNLO bull's-head RFT subtraction, and IR-finite smooth subthreshold-$\rho$ RFT coefficient, while leaving the $\mu$- and LEC-independent pure two-loop $\mathcal{L}_2$-only finite constants $(\kappa^2 c_{0,\mathrm{2L}}^{\mathrm{fin}}, \kappa^2 c_{1,\mathrm{2L}}^{\mathrm{fin}})$ (including the pure-$\mathcal{L}_2$ three-exchange ladder $\mathcal{D}^{\mathrm{3-exch}}$, middle-leg $\bar J(s_r)$ bull's-head cut, above-threshold $\rho^2$ subtractions, and for $\mathcal{K}_1$ the $\Delta\ln\Delta$-singular $\mathcal{O}(\Delta)$ piece of $\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}$) uncomputed and symbolic ($\kappa \equiv (16\pi^2)^{-1}$, $L \equiv \kappa\ln(M_\pi^2/\mu^2)$). Because $c_{0,\mathrm{2L}}^{\mathrm{fin}}$ and $c_{1,\mathrm{2L}}^{\mathrm{fin}}$ are not yet computed, we do **not** report full NNLO totals, $|\text{NNLO}/\text{NLO}|$ convergence ratios, breakdown pion masses, or lattice-agreement conclusions.

In addition, we resolve completely the one-loop $\ell_3^r$ discrepancy in the two-to-two $\pi\pi$ benchmark between dimensional-regularization calculations ($E_{b_1,3} = +6, E_{b_2,3} = -10$) and the numbers $(+15, -18)$ printed in Appendix D of `hep-ph/9707291`, proving by exact $d = 4 - 2\epsilon$ algebra in two parametrizations (and confirming against Bijnens & Lu `arXiv:1102.0172` at $n=2$) that $(+6, -10)$ is exact and that our six-pion $\ell_3^r$ coefficients and single logarithms are unaffected.

### 1. Master NNLO Decomposition for $\mathcal{K}_0$ and $\mathcal{K}_1$

Writing $\mathcal{K}_X = \mathcal{K}_X^{\mathrm{LO}} + \mathcal{K}_X^{\mathrm{NLO}} + \mathcal{K}_X^{\mathrm{NNLO}}$ with $\mathcal{K}_X^{\mathrm{NNLO}} = (M_\pi/F_\pi)^8 \widehat{\mathcal{K}}_X^{\mathrm{NNLO}}$, the NNLO reduced coefficient decomposes rigorously into two separately renormalization-scale-invariant ($\mu$-independent) blocks plus two smooth $\mathcal{O}(\kappa^2)$ constants:
$$\widehat{\mathcal{K}}_X^{\mathrm{NNLO}} = \underbrace{\left[\mathcal{K}_X^{(c)}(\mu) + \mathcal{K}_X^{(\ell\ell)}(\mu) + A_{X,2} L^2 + \sum_{j=1}^4 B_{X,j}\,\ell_j^r(\mu) L + \sum_{j=1}^4 E_{X,j}^{\mathcal{M}_3}\,\kappa\ell_j^r(\mu) + A_{X,1}^{\mathcal{M}_3}\,\kappa L\right]}_{\text{cutoff-independent }\mathcal{M}_3 - \mathcal{D}^{\mathrm{1-exch}}\text{ ($\mu$-invariant)}} + \underbrace{\left[\sum_{j=1}^4 E_{X,j}^{\mathrm{BH}}\,\kappa\ell_j^r(\mu) + A_{X,1}^{\mathrm{BH}}\,\kappa L\right]}_{-\operatorname{Re}\mathcal{D}^{\mathrm{NNLO,BH}}\text{ ($\mu$-invariant)}} + \kappa^2 c_{X,\rho}^{\mathrm{RFT}} + \kappa^2 c_{X,\mathrm{2L}}^{\mathrm{fin}},$$
where every term **except** $\kappa^2 c_{X,\mathrm{2L}}^{\mathrm{fin}}$ is computed and verified below:

1. **Exact $\mathcal{O}(p^6)$ LEC dependence $\mathcal{K}_X^{(c)}(\mu)$ and decomposition into known $2\pi$/$M_\pi$/$F_\pi$ combinations vs. new 6-pion LECs:**
   In the Bijnens–Colangelo–Ecker (BCE) basis $\mathcal{L}_6^{SU(2)} = \frac{1}{F^2}\sum_{i=1}^{53} c_i P_i$ (`hep-ph/9902437`, `hep-ph/9907333`), all 20 nonvanishing $c_i^r(\mu)$ coefficients (verified identical across `exp` and `Weinberg` parametrizations and across independent kinematic families) decompose algebraically into the known NNLO $F_\pi, M_\pi^2$, and $\pi\pi$ combinations $(r_F^r, r_M^r, r_1^r\text{--}r_6^r)$ plus **four** genuinely new 6-pion LEC combinations ($X_{6,1} \equiv c_{24}^r+c_{25}^r+c_{26}^r$, $X_{6,2} \equiv 3c_{24}^r+4c_{25}^r+3c_{26}^r$, $X_{6,3} \equiv c_4^r+2c_{13}^r$, $X_{6,4} \equiv c_6^r-c_{17}^r-2c_{18}^r$):
   $$\mathcal{K}_0^{(c)} = -24 r_F^r - 12 r_M^r - 18 r_1^r + 36 r_2^r - 1152 r_4^r + 576 r_6^r + 192(c_6^r - c_{17}^r - 2c_{18}^r) + 576(c_{24}^r + c_{25}^r + c_{26}^r),$$
   $$\mathcal{K}_1^{(c)} = -36 r_F^r - 18 r_M^r + 9 r_1^r + 90 r_2^r - 150 r_3^r - 2958 r_4^r + 3600 r_6^r + 192(c_4^r + 2c_{13}^r) + 288(c_6^r - c_{17}^r - 2c_{18}^r) + 576(3c_{24}^r + 4c_{25}^r + 3c_{26}^r).$$
   In leading large-$N_c$ resonance saturation (`hep-ph/0603205` Appendix D, `tab:RESCi`), all leading $G_V^2/M_V^4$, $c_d^2/M_S^4$, $(g_1^V)^2/M_V^2$, $\lambda_2^A$, $\lambda^{V}$, $\lambda^{VA}$, $\lambda^{SV}_2$, and $\lambda^{VV}$ terms cancel identically in $X_{6,1} = c_{24}^r+c_{25}^r+c_{26}^r$, leaving only subleading scalar-resonance couplings and the exact $SU(3)\to SU(2)$ kaon-loop matching of `0903.0801`. We also obtain exact $c_i^r$, $\ell_j^r\ell_k^r$, $A_{X,2}$, and $B_{X,j}$ for $\mathcal{K}_2, \mathcal{K}_{\mathrm{A}}, \mathcal{K}_{\mathrm{B}}$.

2. **Exact $\ell_j^r\ell_k^r$, double-logarithm $A_{X,2} L^2$, and $\ell_j^r L$ ($B_{X,j}$) coefficients:**
   $$\mathcal{K}_0^{(\ell\ell)} = 1152\ell_1^r\ell_2^r - 1728\ell_1^r\ell_4^r + 1152(\ell_2^r)^2 + 288\ell_2^r\ell_3^r - 2592\ell_2^r\ell_4^r + 144(\ell_3^r)^2 - 360\ell_3^r\ell_4^r + 252(\ell_4^r)^2,$$
   $$\mathcal{K}_1^{(\ell\ell)} = 288(\ell_1^r)^2 + 3888\ell_1^r\ell_2^r + 72\ell_1^r\ell_3^r - 3672\ell_1^r\ell_4^r + 4608(\ell_2^r)^2 + 468\ell_2^r\ell_3^r - 7020\ell_2^r\ell_4^r - 216\ell_3^r\ell_4^r + 378(\ell_4^r)^2,$$
   $$A_{0,2} = -64, \quad B_{0,(1..4)} = (-1200,\,-816,\,-312,\,+522); \qquad A_{1,2} = \frac{1687}{2}, \quad B_{1,(1..4)} = (-7542,\,-8301,\,-996,\,+2088).$$
   All 15 renormalization-group (RG) zero-checks ($\ell_5^r, \ell_6^r, \ell_7^r$ cancel identically across $\mathcal{K}_0, \mathcal{K}_1, \mathcal{K}_2, \mathcal{K}_{\mathrm{A}}, \mathcal{K}_{\mathrm{B}}$) and all one-loop $\mathcal{L}_4 \times \mathcal{L}_2$ UV poles ($-B_{X,j}$) match to 8–9 significant digits.

3. **Exact rational one-loop $\mathcal{L}_4 \times \mathcal{L}_2$ finite coefficients $E_{X,j}^{\mathcal{M}_3}$, cutoff-dependent NNLO bull's-head subtraction $E_{X,j}^{\mathrm{BH}}$ (including nonzero middle-leg $d$-wave), complete single-logarithm $A_{X,1}^{\mathrm{tot}}$, and IR-finite smooth subthreshold-$\rho$ RFT integrals $c_{X,\rho}^{\mathrm{RFT}}$:**
   - Cutoff-independent 6-pion 1-loop finite coefficients (verified pointwise `Weinberg == sigma` to $2.0\times 10^{-11}$ in full mode and $2.8\times 10^{-11}$ in pure-even mode across $\varepsilon \in \{0.0903, 0.1355\}$, with the exact analytic even/odd continuation split isolating exact rational threshold coefficients to 8–10 significant digits):
     $$E_{0,(1..4)}^{\mathcal{M}_3} = (-848,\,+128,\,-276,\,+234), \qquad A_{0,1}^{\mathcal{M}_3} = -\frac{1943}{3} = -647.667,$$
     $$E_{1,(1..4)}^{\mathcal{M}_3} = \left(-\frac{37204}{5},\,-\frac{25661}{5},\,-\frac{13977}{10},\,+\frac{19443}{10}\right) = (-7440.8,\,-5132.2,\,-1397.7,\,+1944.3), \qquad A_{1,1}^{\mathcal{M}_3} = -\frac{40541}{40} = -1013.525,$$
     matching the live 7-node Chebyshev pure-even extractions (`verify.py` Part 5: $-7440.800054, -5132.200006, -1397.699926$, alongside the NLO benchmark $+324.0499986$ vs. exact $+\frac{6481}{20} = +324.05$, relative error $4.4\times 10^{-9}$).
   - Exact cutoff-dependent NNLO bull's-head subtraction $-\operatorname{Re}\mathcal{D}^{\mathrm{NNLO,BH}}$ (in $\kappa \ell_j^r$ and $\kappa L$ units, including middle-leg $d$-wave contributions $(-28.751, -14.375, 0, 0)$ for $\mathcal{K}_0$ and $(-161.473, -80.737, 0, 0)$ for $\mathcal{K}_1$):
     $$E_{0,(1..4)}^{\mathrm{BH}} = (+4066.661,\,+4356.549,\,+862.038,\,-1047.912), \qquad A_{0,1}^{\mathrm{BH}} = -866.539,$$
     $$E_{1,(1..4)}^{\mathrm{BH}} = (+13281.105,\,+17336.225,\,+1434.513,\,-3299.585), \qquad A_{1,1}^{\mathrm{BH}} = -4334.046.$$
     Combining both blocks gives the total single-logarithm coefficients $A_{0,1}^{\mathrm{tot}} = -1514.205$ and $A_{1,1}^{\mathrm{tot}} = -5347.571$.
   - IR-finite, smooth subthreshold-$\rho$ RFT integral-equation terms (for $\mathcal{K}_0$: $-\mathcal{T}_0^{(2)} + [\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\} + \text{h.c.}]_{\Delta=0}$; for $\mathcal{K}_1$: strictly-$C^1$ $-\mathcal{T}_1^{(2)}$ only, because $\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}$ has an exact $+\frac{9\sqrt{3}}{128\pi^3}\Delta\ln\Delta$ IR divergence at $\mathcal{O}(\Delta)$ that cancels only against $\operatorname{Re}\mathcal{M}_3^{\mathrm{2L}}$ and is therefore folded into $c_{1,\mathrm{2L}}^{\mathrm{fin}}$):
     $$c_{0,\rho}^{\mathrm{RFT}} = +370.846\quad (+0.014871\,\text{in }(F_\pi/M_\pi)^8), \qquad c_{1,\rho}^{\mathrm{RFT}} = +814.992\quad (+0.032682\,\text{in }(F_\pi/M_\pi)^8).$$

### 2. Resolution of the One-Loop $\ell_3^r$ Mismatch in the $2\to 2$ Check

We prove (Derivation Sec. 2.1 and `verify.py` Part 2) that the exact $\mathcal{O}(\ell_3^r\cdot\text{1-loop})$ coefficients of the two-pion scattering amplitude $A(s,t,u) = x_2(s-1) + \cdots + x_2^3(b_1^{\mathrm{NNLO}} + b_2^{\mathrm{NNLO}} s + \cdots)$ are
$$b_1|_{\ell_3^r} = -4\ell_3^r L + 6\kappa\ell_3^r, \qquad b_2|_{\ell_3^r} = -10\ell_3^r L - 10\kappa\ell_3^r \qquad \Longrightarrow \qquad E_{b_1,3} = +6, \quad E_{b_2,3} = -10,$$
with RG single-logarithm coefficients $A_{b_1,1} = -\frac{49}{27}$ and $A_{b_2,1} = -\frac{95}{54}$. This is established independently by four methods:
1. An exact, self-contained 5-diagram $d = 4 - 2\epsilon$ calculation in the $\sigma$ parametrization (zero tensor integrals, exact 1PI UV-pole cancellation against BCE `hep-ph/9907333`);
2. An exact $d = 4 - 2\epsilon$ calculation in the exponential parametrization $U = \exp(i\vec\tau\cdot\vec\phi/F)$ (different diagram values, identical total);
3. Our 5D dimensional-regularization engine (`verify.py` Part 5a) in both `Weinberg` and `sigma` parametrizations ($< 10^{-8}$);
4. The later general-$SU(n)$ two-loop meson-meson calculation by Bijnens & Lu (`arXiv:1102.0172`, JHEP 03 (2011) 028, Appendix B.1), whose exact rational reduction at $n=2$ (`verify.py` Part 2, verifying all four $SU(2)$ redundancy/null-space relations) matches `hep-ph/9707291` on all other $\kappa\ell_j^r, L^2, \ell_j^r L, \bar J$ and pure two-loop terms while giving $E_{b_1,3} = +6, E_{b_2,3} = -10$ and $A_{b_1,1} = -49/27, A_{b_2,1} = -95/54$.

The numbers $E_{b_1,3} = +15, E_{b_2,3} = -18$ and $A_{b_1,1} = +\frac{47}{108}, A_{b_2,1} = -\frac{203}{54}$ printed in Appendix D of `hep-ph/9707291` (and reproduced in `hep-ph/0103088` Eq. (B.3)) differ from the exact result by the **RG-invariant** polynomial
$$\Delta A_{\mathrm{BCEGS}-\mathrm{BL11}}(s,t,u) = x_2^3\,\kappa\left(\ell_3^r(\mu) + \frac{1}{4}L\right)(9 - 8s) = -\frac{1}{4}x_2^3\,\kappa^2\,\bar\ell_3(9 - 8s),$$
which is why both pairs satisfy the Master Two-Loop RG identity identically and why the discrepancy shifted physical $\pi\pi$ scattering lengths by only $\Delta a_0^0 = +0.00019$ ($+0.09\%$) and $\Delta a_0^2 = -0.00007$ ($+0.15\%$). Because our 5D dimensional-regularization engine already produced the exact $(+6, -10)$ on $2\to 2$ (the error resided in Appendix D of `hep-ph/9707291` and in our previous Part 2 table, not in our 5D engine), **all six-pion $\ell_3^r$ coefficients ($E_{0,3}^{\mathcal{M}_3} = -276$, $E_{1,3}^{\mathcal{M}_3} = -\frac{13977}{10} = -1397.7$), single logarithms ($A_{0,1}^{\mathcal{M}_3} = -\frac{1943}{3}$, $A_{1,1}^{\mathcal{M}_3} = -\frac{40541}{40} = -1013.525$), and numerical tables are completely unaffected.**

### 3. Evaluation of Computed Partial Pieces at $\mu = 0.77\text{ GeV}$

Using published $\mathcal{O}(p^6)$ LEC inputs at $\mu = 0.77\text{ GeV}$ (Derivation Sec. 5: **Set A** combining BE14 `1405.6488`, BCEGS `hep-ph/9707291` Sec. 5.1.4, GHIS `0903.0801`, and CEKPR `hep-ph/0603205`; **Set B** using BE14 Table 4 + `0903.0801` + CEKPR resonance estimates), the tree-level $\mathcal{O}(p^6)$ LEC combinations evaluate to:
$$\mathcal{K}_0^{(c)}(0.77\text{ GeV}) = +0.1425 \pm 0.1154\,(2\pi) \pm 0.0442\,(6\pi) = +0.1425 \pm 0.1235\;\;(\text{Set A}), \qquad +0.0777\;\;(\text{Set B}),$$
$$\mathcal{K}_1^{(c)}(0.77\text{ GeV}) = +0.4807 \pm 0.2975\,(2\pi) \pm 0.1266\,(6\pi) = +0.4807 \pm 0.3233\;\;(\text{Set A}), \qquad +0.3446\;\;(\text{Set B}).$$

The tables below display the **individual computed partial NNLO pieces** at $\mu = 0.77\text{ GeV}$ (with $\bar\ell_{1..4} = (-0.4, 4.3, 3.07, 4.02)$) alongside the LO and fixed-$\mu$ NLO reference terms and the exact prefactor $(M_\pi/F_\pi)^8 \kappa^2$ multiplying the uncomputed constant $c_{X,\mathrm{2L}}^{\mathrm{fin}}$ at the physical point and representative CLS (`2106.05590`, `2502.14348`, `2502.17976`) and ETMC (`2008.03035`) pion masses:

#### $\mathcal{K}_0$: Individual Computed Partial NNLO Pieces ($\mu = 0.77\text{ GeV}$, $c_{0,\mathrm{2L}}^{\mathrm{fin}}$ Uncomputed)

| Point | $M_\pi$ [MeV] | $M_\pi/F_\pi$ | $\mathcal{K}_0^{\mathrm{LO}}$ | $\mathcal{K}_0^{\mathrm{NLO}}$ | $\mathcal{K}_0^{(c)}$ (A) | $\pm\delta c$(A) | $\mathcal{K}_0^{(c)}$ (B) | $\ell\ell$ | $L^2{+}\ell L$ | $\text{1L}_{\mathcal{M}_3}$ | BH | $\rho$ | $(M_\pi/F_\pi)^8\kappa^2$ [coeff. of $c_{0,\mathrm{2L}}^{\mathrm{fin}}$] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Phys** | 139.6 | 1.514 | $+94.5$ | $-31.9$ | $+3.9$ | $3.4$ | $+2.1$ | $+0.2$ | $-3.9$ | $+3.2$ | $+1.2$ | $+0.4$ | $0.001106$ |
| **E250** (CLS) | 129.5 | 1.493 | $+89.4$ | $-30.5$ | $+3.5$ | $3.0$ | $+1.9$ | $+0.2$ | $-3.7$ | $+3.0$ | $+1.2$ | $+0.4$ | $0.000988$ |
| **D200** (CLS) | 201.5 | 2.208 | $+427.7$ | $-247.2$ | $+80.4$ | $69.7$ | $+43.9$ | $+3.8$ | $-59.6$ | $+55.0$ | $+10.5$ | $+8.4$ | $0.022638$ |
| **N200** (CLS) | 282.8 | 2.964 | $+1389.3$ | $-1124.3$ | $+848.7$ | $735.9$ | $+463.1$ | $+40.2$ | $-449.6$ | $+475.9$ | $-29.7$ | $+88.6$ | $0.238883$ |
| **N203** (CLS) | 345.8 | 3.433 | $+2500.2$ | $-2251.2$ | $+2748.6$ | $2383.5$ | $+1499.7$ | $+130.1$ | $-1131.6$ | $+1339.6$ | $-366.2$ | $+286.9$ | $0.773661$ |
| **cA2.09** (ETMC) | 134.0 | 1.445 | $+78.5$ | $-24.7$ | $+2.7$ | $2.4$ | $+1.5$ | $+0.1$ | $-2.8$ | $+2.3$ | $+0.9$ | $+0.3$ | $0.000764$ |
| **cA2.30** (ETMC) | 242.0 | 2.411 | $+608.4$ | $-368.9$ | $+162.8$ | $141.2$ | $+88.8$ | $+7.7$ | $-101.7$ | $+100.5$ | $+6.7$ | $+17.0$ | $0.045817$ |
| **cA2.60** (ETMC) | 340.0 | 3.161 | $+1796.6$ | $-1395.1$ | $+1419.4$ | $1230.8$ | $+774.5$ | $+67.2$ | $-598.1$ | $+700.5$ | $-177.4$ | $+148.2$ | $0.399518$ |

#### $\mathcal{K}_1$: Individual Computed Partial NNLO Pieces ($\mu = 0.77\text{ GeV}$, $c_{1,\mathrm{2L}}^{\mathrm{fin}}$ Uncomputed)

| Point | $M_\pi$ [MeV] | $M_\pi/F_\pi$ | $\mathcal{K}_1^{\mathrm{LO}}$ | $\mathcal{K}_1^{\mathrm{NLO}}$ | $\mathcal{K}_1^{(c)}$ (A) | $\pm\delta c$(A) | $\mathcal{K}_1^{(c)}$ (B) | $\ell\ell$ | $L^2{+}\ell L$ | $\text{1L}_{\mathcal{M}_3}$ | BH | $\rho$ | $(M_\pi/F_\pi)^8\kappa^2$ [coeff. of $c_{1,\mathrm{2L}}^{\mathrm{fin}}$] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Phys** | 139.6 | 1.514 | $+141.8$ | $-108.8$ | $+13.3$ | $8.9$ | $+9.5$ | $+0.1$ | $-2.4$ | $+8.6$ | $+10.6$ | $+0.9$ | $0.001106$ |
| **E250** (CLS) | 129.5 | 1.493 | $+134.0$ | $-104.1$ | $+11.8$ | $8.0$ | $+8.5$ | $+0.1$ | $-1.8$ | $+7.8$ | $+10.1$ | $+0.8$ | $0.000988$ |
| **D200** (CLS) | 201.5 | 2.208 | $+641.5$ | $-840.4$ | $+271.4$ | $182.5$ | $+194.5$ | $+1.9$ | $-76.7$ | $+158.3$ | $+145.2$ | $+18.4$ | $0.022638$ |
| **N200** (CLS) | 282.8 | 2.964 | $+2083.9$ | $-3803.1$ | $+2863.5$ | $1926.1$ | $+2052.7$ | $+19.9$ | $-878.3$ | $+1505.9$ | $+830.9$ | $+194.7$ | $0.238883$ |
| **N203** (CLS) | 345.8 | 3.433 | $+3750.2$ | $-7579.0$ | $+9273.8$ | $6237.9$ | $+6647.9$ | $+64.5$ | $-2693.6$ | $+4561.5$ | $+1341.1$ | $+630.5$ | $0.773661$ |
| **cA2.09** (ETMC) | 134.0 | 1.445 | $+117.8$ | $-84.2$ | $+9.2$ | $6.2$ | $+6.6$ | $+0.1$ | $-1.5$ | $+6.0$ | $+7.6$ | $+0.6$ | $0.000764$ |
| **cA2.30** (ETMC) | 242.0 | 2.411 | $+912.6$ | $-1251.0$ | $+549.2$ | $369.4$ | $+393.7$ | $+3.8$ | $-166.8$ | $+303.3$ | $+221.2$ | $+37.3$ | $0.045817$ |
| **cA2.60** (ETMC) | 340.0 | 3.161 | $+2695.0$ | $-4698.9$ | $+4789.0$ | $3221.3$ | $+3433.0$ | $+33.3$ | $-1401.7$ | $+2369.3$ | $+751.1$ | $+325.6$ | $0.399518$ |

For each ensemble, the complete NNLO contribution is $\mathcal{K}_X^{\mathrm{NNLO}} = (\text{sum of the computed partial pieces above}) + (M_\pi/F_\pi)^8 \kappa^2 c_{X,\mathrm{2L}}^{\mathrm{fin}}$. Because $c_{0,\mathrm{2L}}^{\mathrm{fin}}$ and $c_{1,\mathrm{2L}}^{\mathrm{fin}}$ are uncomputed (and no derived mathematical bound on their magnitudes is established here), determining whether $|\mathcal{K}_X^{\mathrm{NNLO}}| < |\mathcal{K}_X^{\mathrm{NLO}}|$ or whether $\mathcal{K}_1^{\mathrm{LO}+\mathrm{NLO}+\mathrm{NNLO}}$ agrees with lattice QCD values requires computing $c_{0,\mathrm{2L}}^{\mathrm{fin}}$ and $c_{1,\mathrm{2L}}^{\mathrm{fin}}$ first.

## Claim

partial result

## Which open part

This work addresses the open problem posed in `arXiv:2303.13206` and restated as open in `arXiv:2504.00586` and `arXiv:2601.04147`: computing the NNLO ($\mathcal{O}(p^6)$) $SU(2)$ ChPT corrections to $\mathcal{K}_0$ and $\mathcal{K}_1$ in the standard RFT cutoff convention $H(x)$, determining their dependence on the new $\mathcal{O}(p^6)$ LECs $c_i^r$, and testing convergence and lattice agreement at the physical point and lattice pion masses.

**What is completed and verified here:**
1. Complete $\mathcal{O}(p^6)$ LEC dependence $\mathcal{K}_X^{(c)}(\mu)$ (all 26 pure-pion operators $P_1\text{--}P_{26}$) and exact algebraic decomposition into $(r_F^r, r_M^r, r_1^r\text{--}r_6^r)$ plus the 4 new 6-pion LEC combinations $(X_{6,1}\text{--}X_{6,4})$, verified invariant across field parametrizations and kinematic families.
2. Complete quadratic NLO-LEC terms $\mathcal{K}_X^{(\ell\ell)}(\mu)$, exact chiral double-logarithms $A_{X,2} L^2$, and exact $\ell_j^r(\mu) L$ cross-terms $B_{X,j}$ for all five threshold parameters $\mathcal{K}_0, \mathcal{K}_1, \mathcal{K}_2, \mathcal{K}_{\mathrm{A}}, \mathcal{K}_{\mathrm{B}}$.
3. Complete exact rational one-loop $\mathcal{L}_4 \times \mathcal{L}_2$ 6-pion finite coefficients $E_{X,j}^{\mathcal{M}_3}$ ($j=1\text{--}4$) and exact RG-locked cutoff-independent single-logarithms $A_{X,1}^{\mathcal{M}_3}$ for $\mathcal{K}_0$ and $\mathcal{K}_1$ (confirmed to 8–10 significant digits), together with a complete proof resolving the $2\to 2$ $\ell_3^r$ discrepancy ($E_{b_1,3} = +6, E_{b_2,3} = -10$) against `hep-ph/9707291` Appendix D and `arXiv:1102.0172`.
4. Complete cutoff-dependent NNLO RFT bull's-head subtraction $-\operatorname{Re}\mathcal{D}^{\mathrm{NNLO,BH}}$ ($E_{X,j}^{\mathrm{BH}}$ and $A_{X,1}^{\mathrm{BH}}$, including the nonzero middle-leg $d$-wave contribution) and IR-finite smooth subthreshold-$\rho$ RFT integral-equation terms $c_{X,\rho}^{\mathrm{RFT}}$, verified $\mu$-independent to $< 10^{-12}$.
5. Evaluation of $\mathcal{K}_X^{(c)}(0.77\text{ GeV})$ from published LEC inputs (`hep-ph/9707291` Sec. 5.1.4, `hep-ph/0603205` Appendix D, `0903.0801`, `1405.6488` Sec. 3.2 & Tables 3–4) and tabulation of each individual computed partial NNLO piece alongside the exact $(M_\pi/F_\pi)^8 \kappa^2$ prefactor of the uncomputed pure two-loop constants.

**What remains open (making this strictly a `partial result`):**
- **The pure two-loop $\mathcal{L}_2$-only finite constants $(\kappa^2 c_{0,\mathrm{2L}}^{\mathrm{fin}}, \kappa^2 c_{1,\mathrm{2L}}^{\mathrm{fin}})$:** These arise from the genuine two-loop $\mathcal{L}_2$-only 6-pion Feynman diagrams (sunset, double-triangle, box-bubble, two-loop ladder) minus the pure-$\mathcal{L}_2$ three-exchange ladder $\mathcal{D}^{\mathrm{3-exch}}$, the middle-leg unitarity-cut $\bar J(s_r)$ bull's-head subtraction (whose $\ln\Delta$ IR divergence cancels only against $\mathcal{M}_3^{\mathrm{2L}} - \mathcal{D}^{\mathrm{3-exch}}$), the above-threshold $\rho(\bm p)\rho(\bm k)$ unitarity subtractions (whose non-analytic $\sqrt{\Delta_i'\Delta_j}$ cancels against two-bubble cuts in $\operatorname{Re}\mathcal{M}_3^{\mathrm{2L}}$), and for $\mathcal{K}_1$ the $\mathcal{O}(\Delta)$ piece of $\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}$ (whose exact $+\frac{9\sqrt{3}}{128\pi^3}\Delta\ln\Delta$ IR divergence cancels only against $\operatorname{Re}\mathcal{M}_3^{\mathrm{2L}}$). Because $c_{0,\mathrm{2L}}^{\mathrm{fin}}$ and $c_{1,\mathrm{2L}}^{\mathrm{fin}}$ are not yet computed, the questions of total NNLO magnitude relative to NLO and agreement of the full NNLO prediction with lattice QCD values of $\mathcal{K}_1$ remain open.

## Derivation

### 1. Threshold Expansion and RFT Decomposition at NNLO

Following Hansen & Sharpe (`1504.04248`), Bijnens & Husek (`2107.06291`, NLO six-pion amplitude), and Baeza-Ballesteros et al. (`2303.13206`), for $3\pi^+(k_1,k_2,k_3) \to 3\pi^+(p_1,p_2,p_3)$ with $P = \sum k_i = \sum p_i$ and $\Delta = (P^2 - 9M_\pi^2)/(9M_\pi^2)$:
$$M_\pi^2 \mathcal{K}_{\mathrm{df},3} = \mathcal{K}_0 + \mathcal{K}_1 \Delta + \mathcal{K}_2 \Delta^2 + \mathcal{K}_{\mathrm{A}} \Delta_{\mathrm{A}} + \mathcal{K}_{\mathrm{B}} \Delta_{\mathrm{B}} + \mathcal{O}(\Delta^3),$$
with $\mathcal{M}_{\mathrm{df},3} = \mathcal{M}_3 - \mathcal{S}\{\mathcal{D}^{(u,u)}\}$ and $\mathcal{M}_{\mathrm{df},3} = \mathcal{S}\{\mathcal{L}^{(u,u)} \mathcal{T} \mathcal{R}^{(u,u)}\}$ in the standard smooth cutoff $H(x) = \exp[-\exp(-1/(1-x))/x]$ ($0 < x < 1$, $H=0$ for $x\le 0$, $H=1$ for $x\ge 1$). Expanding the RFT integral equations systematically to $\mathcal{O}(1/F_\pi^8)$ (NNLO):
$$\begin{aligned}
\mathcal{K}_{\mathrm{df},3}^{\mathrm{NNLO}} &= \operatorname{Re}\!\left[\mathcal{M}_3^{\mathrm{NNLO}} - \mathcal{D}^{\mathrm{1-exch,NNLO}}\right] - \operatorname{Re}\mathcal{D}^{\mathrm{BH,NNLO}} + \operatorname{Re}\mathcal{D}^{\mathrm{3-exch,NNLO}} \\
&\quad + \frac{1}{3}\int_r \left(\mathcal{K}_{\mathrm{df},3}^{\mathrm{LO}}\right)^2 \rho_{\mathrm{sub}}(\bm r) + \sum_{i=1}^3\int_r \mathcal{D}^{(u,u)\mathrm{LO}}(\bm p_i,\bm r)\rho_{\mathrm{sub}}(\bm r)\mathcal{K}_{\mathrm{df},3}^{\mathrm{LO}} + (\bm p \leftrightarrow \bm k) + \text{(above-threshold }\rho^2\text{ terms)}.
\end{aligned}$$
Here $\mathcal{D}^{\mathrm{1-exch,NNLO}} = -\mathcal{S}\{\mathcal{M}_2^{\mathrm{LO}} G^\infty \mathcal{M}_2^{\mathrm{NNLO}} + \mathcal{M}_2^{\mathrm{NNLO}} G^\infty \mathcal{M}_2^{\mathrm{LO}} + \mathcal{M}_2^{\mathrm{NLO}} G^\infty \mathcal{M}_2^{\mathrm{NLO}}\}$ removes every one-pion-exchange pole, and $\mathcal{D}^{\mathrm{BH,NNLO}} = \mathcal{S}\{\mathcal{M}_2^{\mathrm{NLO}} G^\infty \mathcal{M}_2^{\mathrm{LO}} G^\infty \mathcal{M}_2^{\mathrm{LO}} + \mathcal{M}_2^{\mathrm{LO}} G^\infty \mathcal{M}_2^{\mathrm{NLO}} G^\infty \mathcal{M}_2^{\mathrm{LO}} + \mathcal{M}_2^{\mathrm{LO}} G^\infty \mathcal{M}_2^{\mathrm{LO}} G^\infty \mathcal{M}_2^{\mathrm{NLO}}\}$ is the $\mathcal{O}(1/F_\pi^8)$ bull's-head subtraction.

### 2. Exact Two-Loop RG Theorem, Resolution of the $2\to 2$ $\ell_3^r$ Mismatch, and Complete Tree-Level $\mathcal{O}(p^6)$ Calculation

Under $\mu \frac{d}{d\mu}\ell_j^r(\mu) = -\kappa\gamma_j$ ($\gamma = (\frac{1}{3},\frac{2}{3},-\frac{1}{2},2,-\frac{1}{6},-\frac{1}{3},0)$), $\mu \frac{dL}{d\mu} = -2\kappa$, and the BCE two-loop RG equations (`hep-ph/9907333` Eqs. (4.5)–(4.6), (4.10)–(4.12), Table 2 / `tab:2f`):
$$\mu\frac{dc_i^r(\mu)}{d\mu} = \kappa\left[2\gamma_i^{(1)} + \sum_j \gamma_{ij}^{(L)}\ell_j^r(\mu)\right], \qquad \sum_j \gamma_{ij}^{(L)}\gamma_j = 2\gamma_i^{(2)},$$
exact scale invariance $\mu\frac{d}{d\mu}\widehat{\mathcal{K}}_X^{\mathrm{NNLO}} = 0$ of the cutoff-independent amplitude $\mathcal{M}_3 - \mathcal{D}^{\mathrm{1-exch}}$ uniquely determines $B_{X,j}$, $A_{X,2}$, and $A_{X,1}^{\mathcal{M}_3}$ in closed form from the tree coefficients $\alpha_{X,i}$ (of $c_i^r$), $q_{X,jk}$ (of $\ell_j^r\ell_k^r$), and 1-loop $\mathcal{L}_4\times\mathcal{L}_2$ finite coefficients $E_{X,j}^{\mathcal{M}_3}$ (of $\kappa\ell_j^r$):
$$B_{X,j} = \frac{1}{2}\left[\sum_i \alpha_{X,i}\gamma_{ij}^{(L)} - \sum_{k} (1+\delta_{jk}) q_{X,jk}\gamma_k\right], \qquad A_{X,2} = -\frac{1}{4}\sum_{j=1}^4 B_{X,j}\gamma_j, \qquad A_{X,1}^{\mathcal{M}_3} = \sum_i \alpha_{X,i}(16\pi^2\gamma_i^{(1)}) - \frac{1}{2}\sum_{j=1}^4 E_{X,j}^{\mathcal{M}_3}\gamma_j,$$
together with the three non-trivial zero-checks $\sum_i \alpha_{X,i}\gamma_{ij}^{(L)} = 0$ for $j = 5, 6, 7$ (which enter $c_i^r$ running but cannot appear in pure-pion scattering).

#### 2.1. Exact Resolution of the $2\to 2$ One-Loop $\ell_3^r$ Mismatch ($E_{b_1,3} = +6, E_{b_2,3} = -10$)

To resolve the mismatch between our 5D dimensional-regularization $2\to 2$ benchmark ($E_{b_1,3} = +6, E_{b_2,3} = -10$) and Appendix D of `hep-ph/9707291` ($+15, -18$), we evaluate the $\mathcal{O}(\ell_3^r\cdot\text{1-loop})$ part of $A(s,t,u) = \mathcal{M}(\pi_1\pi_1 \to \pi_2\pi_2)$ directly in $d = 4 - 2\epsilon$ dimensions in the $\sigma$ parametrization $U = \sqrt{1 - \phi^2/F^2} + i\vec\tau\cdot\vec\phi/F$:

1. **Exact absorption of $\ell_3$ into $m^2$ and momentum-independent vertices:** Since $\langle\chi_+\rangle = 4M^2\sqrt{1-\phi^2/F^2}$, the $\ell_3$ operator is purely quadratic in $\phi$:
   $$\mathcal{L}_4\big|_{\ell_3} = \frac{\ell_3}{16}\langle\chi_+\rangle^2 = \ell_3 M^4\left(1 - \frac{\phi^2}{F^2}\right) = \text{const} - \frac{1}{2}\delta\,\phi^2, \qquad \delta \equiv \frac{2\ell_3 M^4}{F^2}.$$
   Defining the exact propagator mass $m^2 \equiv M^2 + \delta$ (so $M^2 = m^2 - \delta$) eliminates every $\ell_3$ vertex and shifts the $\mathcal{L}_2$ mass expansion purely into momentum-independent vertices:
   $$\Delta V_4^{abcd} = +\frac{\delta}{F^2}(\delta^{ab}\delta^{cd} + \delta^{ac}\delta^{bd} + \delta^{ad}\delta^{bc}), \qquad \Delta\mathcal{L}_6 = +\frac{\delta}{16 F^4}(\phi^2)^3.$$
   Crucially, because $\Delta V_4$ carries zero loop-momentum dependence, **no tensor bubble integrals $J_2, J_3$ and no $1/(d-1)$ dimensional-regularization shifts appear at $\mathcal{O}(\ell_3)$**.

2. **Exact 1-loop $M_\pi^2/M^2$ and $F_\pi/F$ in $d = 4 - 2\epsilon$:** Let $I_1(m^2) = \int \frac{d^d k}{(2\pi)^d}\frac{i}{k^2-m^2} = m^2(P + L_m)$ and $J(q^2) = -i\int\frac{d^d k}{(2\pi)^d}[(k^2-m^2)((k-q)^2-m^2)]^{-1} = \bar J(q^2) - (P + L_m + \kappa)$, where $P = 2\lambda_{\mathrm{GL}}$ and $L_m = \kappa\ln(m^2/\mu^2)$. The 1-loop self-energy is $\Sigma(p^2) = (-p^2 + \frac{3}{2}m^2 - \frac{5}{2}\delta)I_1(m^2)/F^2$, giving $Z_\sigma = 1 - I_1(m^2)/F^2$ and
   $$\frac{M_\pi^2}{M^2} = 1 + 2\ell_3 x_0 + \left(\frac{1}{2} - 3\ell_3 x_0\right)x_0(P + L_m) + r_M x^2 + \mathcal{O}(\ell_3^2),$$
   while the axial current in the $\sigma$ parametrization is independent of $M^2$ and $\ell_3$, giving $F_\pi/F = 1 + \ell_4 x_0 - (m^2/M^2)x_0(P + L_m)$. Converting bare $x_0 = M^2/F^2$ to physical $x = M_\pi^2/F_\pi^2$ and $L = \kappa\ln(M_\pi^2/\mu^2)$, the $\mathcal{O}(\ell_3^r)$ shift cancels identically in $m^2/M_\pi^2 = 1 - \frac{1}{2}(P+L)x + \mathcal{O}(x^2)$ and hence in $L_m = L + \mathcal{O}(x L)$ (zero $\kappa\ell_3^r$!). Substituting $\ell_3 = \ell_3^r - \frac{1}{4}P$ and $x_0 = x[1 + (-2\ell_3^r + 2\ell_4^r - \frac{5}{2}L)x]$ cancels the $P$ pole identically against $r_M$ ($+1 - 1 - 3 + 3 = 0$) and yields
   $$\frac{M_\pi^2}{M^2}\Big|_{\ell_3^r\text{-1L}} = -9\ell_3^r L + 0\cdot\kappa\ell_3^r, \qquad \frac{F_\pi}{F}\Big|_{\ell_3^r\text{-1L}} = 0\cdot\ell_3^r L + 0\cdot\kappa\ell_3^r,$$
   in exact agreement with `hep-ph/9707291` Secs. 4.1–4.2 and `0910.5424` Sec. 5.

3. **Exact 5-diagram bare 1-loop $\mathcal{O}(\delta)$ amplitude ($m^2 = 1, F = 1, s+t+u = 4$):**
   - $s$-bubble: $\delta[(4s - 3)J(s) - 2 I_1]$;
   - $t$-bubble: $\delta[(2 - t)J(t) - 2 I_1]$;
   - $u$-bubble: $\delta[(2 - u)J(u) - 2 I_1]$;
   - 6-pion tadpole from $\Delta\mathcal{L}_6 = +\frac{\delta}{16}(\phi^2)^3$: $+\frac{21}{2}\delta I_1$;
   - Wave-function renormalization $Z_\sigma^2 A_{\mathrm{tree}}|_{\mathcal{O}(\delta I_1)}$ (with $Z_\sigma^2 = 1 - 2 I_1$ and $A_{\mathrm{tree}} = s - m^2 + \delta$): $-2\delta I_1$.

   Summing all five gives $\Delta A_{\mathrm{1L}}^{\mathrm{bare}} = \delta[(4s-3)J(s) + (2-t)J(t) + (2-u)J(u) + \frac{5}{2}I_1]$. With $\delta = 2\ell_3^r$ and $(4s-3)+(2-t)+(2-u) = 5s - 3$, substituting $J = \bar J - (P + L + \kappa)$ and $I_1 = P + L$ gives:
   $$\Delta A_{\mathrm{1L}}^{\mathrm{bare}} = 2\ell_3^r\left[(4s-3)\bar J(s) + (2-t)\bar J(t) + (2-u)\bar J(u)\right] + (11 - 10s)\ell_3^r(P + L) + (6 - 10s)\kappa\ell_3^r.$$
   The 1PI UV pole $(11 - 10s)\ell_3^r P$ cancels identically against the BCE `hep-ph/9907333` 1PI counterterm $-\frac{1}{2}[(\Delta C_{b_1,3} - \Delta C_{M,3} + 2\Delta C_{F,3}) + s(\Delta C_{b_2,3} - 2\Delta C_{F,3})]\ell_3^r P = (-11 + 10s)\ell_3^r P$.

4. **Tree conversion $(s_{\mathrm{phys}} - M^2)/F^2 = x(F_\pi^2/F^2)(s - M^2/M_\pi^2)$:** Since $m^2/M_\pi^2$ and $F_\pi^2/F^2$ have zero $\mathcal{O}(\ell_3^r)$ shift at NLO inside the $\mathcal{L}_2$-only 1-loop amplitude, the only remaining $\mathcal{O}(\ell_3^r\cdot\text{1-loop})$ contribution comes from expanding the tree term using $M^2/M_\pi^2 = 1 - m_1 x + (m_1^2 - m_2)x^2$ and $F_\pi^2/F^2 = 1 + 2(\ell_4^r - L)x + \cdots$, which adds $(-11 - 4)\ell_3^r L + 0\cdot\kappa\ell_3^r = -15\ell_3^r L$. Adding this to step 3 yields the exact result:
   $$b_1|_{\ell_3^r} = -4\ell_3^r L + 6\kappa\ell_3^r, \qquad b_2|_{\ell_3^r} = -10\ell_3^r L - 10\kappa\ell_3^r.$$

5. **Independent checks and comparison with the literature:**
   - **Exponential parametrization $U = \exp(i\vec\tau\cdot\vec\phi/F)$:** Here $\Delta V_4$ is identical, $\Delta\mathcal{L}_6 = -\frac{\delta}{48 F^4}(\phi^2)^3$, $Z_{\mathrm{exp}} = 1 + \frac{2}{3}I_1/F^2$, and the off-shell $\mathcal{L}_2$ 4-point vertex receives an external-leg mass shift $-\frac{4}{3}(M_\pi^2 - m^2) \supset +\frac{10}{3}\delta I_1$. The $I_1$ contributions from $(s, t, u\text{-bubbles}, \text{6-pt tadpole}, Z_{\mathrm{exp}}^2, \text{external-leg shift})$ are $\frac{8}{3} - \frac{2}{3} - \frac{2}{3} - \frac{7}{2} + \frac{4}{3} + \frac{10}{3} = +\frac{5}{2}$, identical to the $\sigma$ parametrization (`verify.py` Part 2).
   - **Bijnens & Lu (`arXiv:1102.0172`, JHEP 03 (2011) 028, Appendix B.1):** Reducing their full two-loop general-$SU(n)$ meson-meson amplitude $A(s,t,u) = C(s,t,u) + B(s,t,u) + B(t,u,s) - B(u,s,t)$ at $n = 2$ in exact rational arithmetic (`verify.py` Part 2 `verify_bl11_n2_exact()`, via $\ell_1 = -2L_0 + 4L_1 + 2L_3$, $\ell_2 = 4(L_0 + L_2)$, $\ell_3 = 4(-2L_4 - L_5 + 4L_6 + 2L_8)$, $\ell_4 = 4(2L_4 + L_5)$, verifying all four $SU(2)$ redundancy/null-space identities) matches `hep-ph/9707291` on the pure two-loop amplitude to machine precision and on every $L^2, \ell_j^r L, \kappa\ell_{1,2,4}^r, \bar J$ term, while obtaining **$E_{b_1,3} = +6, E_{b_2,3} = -10$** and **$A_{b_1,1} = -\frac{49}{27}, A_{b_2,1} = -\frac{95}{54}$**. (Note that `1102.0172` uses the GL85 $\mathcal{L}_4$ basis with $\hat L_{11} = 0$ rather than the GL84 basis $\hat L_{11} = -\ell_4/4$ of `hep-ph/9707291`; by the equations of motion, `hep-ph/9907333` Sec. 3.1, this shifts only $\ell_4^r\ell_j^r$ and $K_i^r \leftrightarrow c_i^r$, never $\kappa\ell_3^r$ or $\kappa L$.)
   - **Why `hep-ph/9707291` Appendix D passed our earlier RG test:** Appendix D's $(+15, -18)$ and $(+\frac{47}{108}, -\frac{203}{54})$ (also copied into `hep-ph/0103088` Eq. (B.3), even after the erratum `Nucl. Phys. B 517 (1998) 639`) differ from the exact values by $\Delta E_3 = (+9, -8)$ and $\Delta A_1 = (+\frac{9}{4}, -2) = -\frac{1}{2}\gamma_3\Delta E_3$. Because $\mu\frac{d}{d\mu}(\ell_3^r + \frac{1}{4}L) = 0$, the difference $\Delta A = x_2^3\kappa(\ell_3^r + \frac{1}{4}L)(9 - 8s) = -\frac{1}{4}x_2^3\kappa^2\bar\ell_3(9 - 8s)$ is identically $\mu$-independent, and numerically tiny ($\Delta a_0^0 = +0.00019$, $\Delta a_0^2 = -0.00007$).
   - **Consequence for the six-pion calculation:** Our 5D dimensional-regularization engine (`verify.py` Part 5) was already exact (`+6, -10` on $2\to 2$); therefore none of the six-pion $E_{X,3}^{\mathcal{M}_3}$, $A_{X,1}^{\mathcal{M}_3}$, or partial-piece tables are affected. All 8 published NNLO $SU(2)$ observables ($F_\pi/F, M_\pi^2/M^2, b_1\text{--}b_6$, with exact $b_1, b_2$ from `1102.0172`) now pass the Master Two-Loop RG Theorem in `verify.py` Part 2 with 100% exact rational agreement.

#### 2.2. Complete Tree-Level $\mathcal{O}(p^6)$ 6-Pion Engine

To compute $\alpha_{X,i}$ and $q_{X,jk}$ directly from $\mathcal{L}_2 + \mathcal{L}_4 + \mathcal{L}_6$, we implement a bitmask-polynomial Feynman-rule engine (`verify.py` Part 3) expanding the chiral coset $u(\phi) = \sqrt{1 - \frac{x}{4}g(x)^2} + i\frac{\phi\cdot\tau}{2F}g(x)$ ($x = \phi^2/F^2$) in two independent parametrizations (`exp` and `Weinberg`) up to 6 fields, computing off-shell 2-, 4-, and 6-point vertices of $\mathcal{L}_2$, $\mathcal{L}_4$, and all 26 pure-pion operators $P_1\text{--}P_{26}$ of $\mathcal{L}_6$, applying physical $M_\pi, F_\pi, Z_\pi$ renormalization and exact 9-channel OPE subtraction (including $s$- and $d$-wave on-shell $\mathcal{M}_2^{I=2}$ projections), and extracting $(\mathcal{K}_0,\mathcal{K}_1,\mathcal{K}_2,\mathcal{K}_{\mathrm{A}},\mathcal{K}_{\mathrm{B}})$ via complex Cauchy contour integration around $\Delta = 0$ across kinematic families `(1, 2, 3)` of `2303.13206`.

The resulting exact integer coefficients are:
- **$\mathcal{K}_0^{(c)}$**: $-4608 c_1^r + 8064 c_2^r + 11520 c_3^r - 1728 c_4^r - 2880 c_5^r + 6912 c_6^r + 2304(c_7^r+2c_8^r+c_9^r) - 2304(c_{10}^r+2c_{11}^r) - 9216 c_{12}^r + 3456 c_{13}^r + 2304 c_{14}^r - 3456 c_{16}^r - 2304(c_{17}^r+2c_{18}^r) + 576(c_{24}^r+c_{25}^r+c_{26}^r)$.
- **$\mathcal{K}_1^{(c)}$**: $-15264 c_1^r + 36864 c_2^r + 39744 c_3^r - 3600 c_4^r - 8640 c_5^r + 17856 c_6^r + 2304(c_7^r+2c_8^r+c_9^r) - 22464 c_{12}^r + 6336 c_{13}^r + 2304 c_{14}^r - 5184 c_{16}^r + 1728 c_{24}^r + 2304 c_{25}^r + 1728 c_{26}^r$.
- **Higher threshold parameters** (also verified identical across `exp` and `Weinberg`):
  - $\mathcal{K}_2$: $A_{2,2} = +3402$, $B_{2,(1..4)} = (-14895, -\frac{38889}{2}, 0, +2160)$, $\sum\alpha_i(16\pi^2\gamma_i^{(1)}) = -\frac{12973}{8}$.
  - $\mathcal{K}_{\mathrm{A}}$: $A_{\mathrm{A},2} = +435$, $B_{\mathrm{A},(1..4)} = (-\frac{3573}{2}, -\frac{6165}{4}, +18, -54)$, $\sum\alpha_i(16\pi^2\gamma_i^{(1)}) = +\frac{187}{8}$.
  - $\mathcal{K}_{\mathrm{B}}$: $A_{\mathrm{B},2} = +\frac{3087}{4}$, $B_{\mathrm{B},(1..4)} = (-4887, -3159, 0, +324)$, $\sum\alpha_i(16\pi^2\gamma_i^{(1)}) = +\frac{225}{8}$.

### 3. Exact NNLO Cutoff-Dependent RFT Bull's-Head Subtraction and Subthreshold-$\rho$ Integrals

In the bull's-head diagram $\mathcal{D}^{\mathrm{BH,NNLO}}$, inserting the polynomial part of $\mathcal{M}_2^{I=2,\mathrm{NLO}}(s, t, u)$—parametrized in terms of $Q = (s-4M_\pi^2)/(4M_\pi^2)$ and the $d$-wave angular factor $d_{\mathrm{fac}} = (\bm p_r^*\cdot\bm k_r^*)^2 - \frac{1}{3}p_r^{*2}k_r^{*2}$ as $c_0 + c_1 Q + c_2 Q^2 + f_2 d_{\mathrm{fac}}$—gives:
- **Outer (left/right) legs:** Because external pairs have $q_{2,p}^{*2} \propto \Delta_p$, outer-leg $d$-wave scattering starts at $\mathcal{O}(\Delta^2)$ and vanishes identically in $\mathcal{K}_0$ and $\mathcal{K}_1$, while outer-leg $s$-wave multiplies the NLO bull's-head integral: $D_0^{\mathrm{LR}} = -c_0 D_0^{\mathrm{NLO}}$, $D_1^{\mathrm{LR}} = -c_0 D_1^{\mathrm{NLO}} - \frac{3}{4}(c_1 - 2 c_0) D_0^{\mathrm{NLO}}$.
- **Middle leg:** Even at threshold ($\Delta = 0$), the integrated spectator momentum $\bm r$ runs over $z \in (0, 1/\sqrt{3})$ with $s_r = 4(1 - 3z^2)$, so $p_r^*, k_r^* = \mathcal{O}(z) \neq 0$ and the **middle-leg $d$-wave contributes non-trivially to both $\mathcal{K}_0$ and $\mathcal{K}_1$**. Evaluating the angular average over the icosahedral 12-vertex spherical 5-design on $S^2$ with exact order-2 truncated Taylor arithmetic in $\Delta = p^2$ and IBP Hadamard finite parts ($H_{00}, H_{20}, H_{40}, H_{01}$ of `2303.13206`) yields the four universal middle-leg basis integrals (`verify.py` Part 4, verified isotropic `Family 1 == Family 2` to $< 10^{-11}$):
  - `1`: $(D_0, D_1) = (-0.2587331183,\,-0.4475576677)$,
  - `Q`: $(-0.1471325816,\,-0.6468404742)$,
  - `Q^2`: $(+0.0285664260,\,-0.0725000732)$,
  - `d_fac`: $(+0.0113791909,\,+0.0639088735)$.

Because $\mathcal{M}_2^{I=2,\mathrm{NLO}}$ satisfies $\mu\frac{d}{d\mu}\mathcal{M}_2^{I=2,\mathrm{NLO}} = 0$ term by term in $(c_0,c_1,c_2,f_2)$, $-\operatorname{Re}\mathcal{D}^{\mathrm{NNLO,BH}}(\ell_j^r, L)$ is independently $\mu$-invariant ($A_{X,1}^{\mathrm{BH}} = -\frac{1}{2}\sum_{j=1}^4 E_{X,j}^{\mathrm{BH}}\gamma_j$, checked to $8.9\times 10^{-16}$ and $3.6\times 10^{-15}$), and the $\ell_4^r$ coefficient obeys the exact scaling identity $E_{X,4}^{\mathrm{BH}}\kappa = 6(-\operatorname{Re}\mathcal{D}_X^{\mathrm{NLO}})$ (checked to $6.9\times 10^{-14}$ and $4.1\times 10^{-12}$).

For the subthreshold-$\rho$ RFT terms (`1504.04248` Eqs. (A6)–(A7), with cutoff $H(\bm k)$ in Eqs. (A9)–(A10)), $\rho_{\mathrm{sub}}(x_r) = +H(x_r)\sqrt{1-x_r}/(32\pi\sqrt{x_r})$ on $0 < x_r < 1$. Changing variables to $u = 1 - x_r \in (0, 1)$, the $-\mathcal{T}^{(2)} = (108 + 324\Delta) I_\rho(\Delta) + \mathcal{O}(\Delta^2)$ term is strictly $C^1$ at $\Delta = 0$, and differentiating analytically under the integral sign gives:
$$I_\rho(0) = \int_0^1 du\,\frac{u\sqrt{3+u}}{288\pi^3}\frac{H(1-u)}{\sqrt{1-u}} = 7.0784654\times 10^{-5}, \qquad I_\rho'(0) = \int_0^1 du\,\frac{9 - 3u - 4u^2}{1152\pi^3\sqrt{3+u}}\frac{H(1-u)}{\sqrt{1-u}} = 9.0260901\times 10^{-5},$$
$$\implies -\mathcal{T}_0^{(2)} = +190.635\,\kappa^2, \qquad -\mathcal{T}_1^{(2)} = +814.992\,\kappa^2.$$
For the cross term $\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}$, the threshold value ($\Delta = 0$) is strictly $C^\infty$-smooth and IR-finite,
$$\left[\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}\right]_{\Delta=0} = \frac{9}{16\pi^3}\int_0^1 du\,\frac{(1-2u)\sqrt{3+u}}{\sqrt{1-u}}\,H(1-u)^2 = +180.211\,\kappa^2 \implies c_{0,\rho}^{\mathrm{RFT}} = +370.846.$$
At $\mathcal{O}(\Delta)$, however, the exchange propagator denominator $a = -\frac{8}{3}u - 3\Delta + \mathcal{O}(u\Delta)$ combined with $r = \sqrt{\frac{4}{3}u + 2\Delta + \mathcal{O}(u^2)}$ produces an integrand $\propto \frac{1}{u}(1 - \frac{7\Delta}{8u})(1 + \frac{3\Delta}{4u}) = \frac{1}{u} - \frac{\Delta}{8u^2}$ on $\Delta \ll u \ll 1$, generating an **exact IR logarithmic singularity**
$$\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.} = +180.211\,\kappa^2 + \frac{9\sqrt{3}}{128\pi^3}\,\Delta\ln\Delta + \mathcal{O}(\Delta), \qquad \frac{9\sqrt{3}}{128\pi^3\kappa^2} = +97.9452$$
(verified numerically in `verify.py` Part 4 across $p \in \{10^{-3}, 10^{-4}\}$ to $+97.9446\,\kappa^2$). Because the above-threshold real part of $\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{above}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}$ is purely $\mathcal{O}(\Delta)$ without $\Delta\ln\Delta$, this IR logarithm cancels only against two-loop six-pion diagrams in $\operatorname{Re}\mathcal{M}_3^{\mathrm{2L}}$; therefore **only** the strictly-$C^1$ $-\mathcal{T}_1^{(2)}$ piece enters $c_{1,\rho}^{\mathrm{RFT}} = +814.992$, while the $\mathcal{O}(\Delta)$ part of $\mathcal{S}\{\mathcal{D}^{\mathrm{LO}}\rho_{\mathrm{sub}}\mathcal{K}^{\mathrm{LO}}\}+\text{h.c.}$ is folded into $c_{1,\mathrm{2L}}^{\mathrm{fin}}$. Similarly, the polynomial pure-$\kappa$ part of $\mathcal{M}_2^{\mathrm{1L}}$ inside $-\operatorname{Re}\mathcal{D}^{\mathrm{NNLO,BH}}$ is not separated from $\bar J(s_r)$ (whose threshold constant $\bar J(4M_\pi^2) = 2\kappa$ cancels and reverses the sign of the polynomial piece $-3\kappa + 4\kappa = +\kappa$, while $\bar J(s_r) - \bar J(4M_\pi^2) \propto -\sqrt{3}\pi z$ generates the $+\frac{9\sqrt{3}\kappa}{8\pi}\ln\Delta$ IR divergence canceling $\mathcal{M}_3^{\mathrm{2L}} - \mathcal{D}^{\mathrm{3-exch}}$); hence the entire pure-$\mathcal{L}_2$ two-loop remainder is kept unsplit inside the uncomputed constant $\kappa^2 c_{X,\mathrm{2L}}^{\mathrm{fin}}$.

### 4. One-Loop $\mathcal{L}_4 \times \mathcal{L}_2$ 6-Pion Calculation in 5D Dimensional Regularization

To compute $E_{X,j}^{\mathcal{M}_3}$ ($j=1,2,3$) and verify all UV poles $-B_{X,j}$ directly from Feynman diagrams (extending the NLO six-pion calculations of `2107.06291` and `2303.13206` to $\mathcal{L}_4\times\mathcal{L}_2$), we build an exact 5D ($d = 4 - 2\epsilon$) dimensional-regularization 1-loop engine (`verify.py` Part 5) using:
- Vectorized off-shell 4-, 6-, and 8-pion vertices in both `Weinberg` and `sigma` parametrizations,
- Exact 600-cell 120-point spherical 11-design on $S^3$ (integrating loop-momentum tensors up to degree 10, covering degree-8 $\mathcal{L}_4\times\mathcal{L}_2\times\mathcal{L}_2$ triangles) on a unit-ball Chebyshev–Lobatto radial grid (`cond(V) = 5.06e3`) with exact 5D $(r_\parallel^2)^a(\mu_\perp^2)^b$ dimensional-regularization rational ($R_2$) weights,
- Exact extended-precision (`np.longdouble`) shifted-variable quadratic Feynman-parameter integrators contracted in the orthogonal Chebyshev $T_k(2t-1)$ basis (`build_analytic_dimreg_weights`) for all bubbles and bull's-head triangles,
- **Exact analytic even/odd continuation split at subthreshold Family 1 kinematics ($\Delta = -\varepsilon^2 < 0$):** Every bubble and triangle has strictly positive Feynman denominator $\Delta_C > 0$, and because all one-loop contributions enter linearly in the quadratic-moment integral $R_0 = (\operatorname{atan2}(s_b,\delta) - \operatorname{atan2}(s_a,\delta))/\delta = \frac{\pi}{\delta} + \frac{\arctan(\delta/s_a)-\arctan(\delta/s_b)}{\delta}$ ($s_a < 0 < s_b$, $\delta = \mathcal{O}(\varepsilon)$), dropping the odd $\pi/\delta$ piece projects directly onto the strictly even-in-$\varepsilon$ analytic part $\frac{1}{2}[F(+\varepsilon) + F(-\varepsilon)] = \mathcal{K}_0 - \mathcal{K}_1\varepsilon^2 + \mathcal{O}(\varepsilon^4)$ (computed jointly with $F_{\mathrm{full}}$ in a single pass and verified parametrization-invariant `Weinberg == sigma` to $2.0\times 10^{-11}$ in full mode and $2.8\times 10^{-11}$ in pure-even mode across $\varepsilon \in \{0.0903, 0.1355\}$, with exact $O(3)$ reflection symmetry $R_y$: $y\to -y$, swapping $p_2 \leftrightarrow p_3$ on Family 1 reducing independent diagrams $15\to 11$ bubbles, $15\to 9$ triangles, and $9\to 6$ OPE channels without approximation), while the complementary odd part $F_{\mathrm{full}} - F_{\mathrm{even}} = c_{-1}/\varepsilon + c_1\varepsilon + \cdots$ isolates the exact $1/\varepsilon$ bull's-head threshold residue ratios $(-24,-24,-6)$ to $< 10^{-6}$. Because every threshold-expanded 1-loop integral of $\mathcal{M}_3 - \mathcal{D}^{\mathrm{1-exch}}$ involves only rational invariants ($s_{ij}=4M_\pi^2$, $t_{ij}=0$, and $Q(z) = (1-2z)^2$ with zero $\ln 3$), all $E_{X,j}^{\mathcal{M}_3}$ are strictly rational; the 7-node Chebyshev pure-even fit on $u = \varepsilon^2 \in [0.0015, 0.025]$ nails the NLO benchmark $(+39, +\frac{6481}{20} = +324.05)$ to $4.4\times 10^{-9}$ relative and determines exact rational $E_{1,(1..3)}^{\mathcal{M}_3} = (-\frac{37204}{5}, -\frac{25661}{5}, -\frac{13977}{10})$ (and $A_{1,1}^{\mathcal{M}_3} = -\frac{40541}{40} = -1013.525$) to 8–9 significant digits.

In the Gasser–Leutwyler / BCE (`hep-ph/9907333`) basis, $\ell_4$ enters $\mathcal{L}_4$ purely through $\frac{\ell_4}{4}\langle D_\mu\chi^\dagger D^\mu U + \text{h.c.}\rangle$ (matching $\hat L_{11} = -\ell_4/4$), which vanishes identically on-shell in pure-pion vertices after physical $Z_\pi, F_\pi$ renormalization and enters $\mathcal{M}_3^{\mathrm{1L}}$ solely through the $1/F_\pi^6$ rescaling of the NLO amplitude (with zero $\kappa\ell_4^r$ correction to $M_\pi^2$ or $F_\pi$ at two loops), fixing $E_{0,4}^{\mathcal{M}_3} = 6 \times 39 = +234$ and $E_{1,4}^{\mathcal{M}_3} = 6 \times \frac{6481}{20} = +1944.3$ analytically.

### 5. Published $\mathcal{O}(p^6)$ LEC Evaluation of $\mathcal{K}_X^{(c)}(0.77\text{ GeV})$

All couplings are dimensionless ($c_i^r, C_i^r$ scaled by $F_\pi^2$ as in `hep-ph/9907333`, `0903.0801`, `1405.6488`, with naive dimensional analysis (NDA) scale $C_0 = \kappa^2 \approx 40\times 10^{-6}$):
- **Known $2\pi$/$M_\pi$/$F_\pi$ LECs:** In **Set A**, $r_5^r = (1.5\pm 0.4)\times 10^{-4}$ and $r_6^r = (0.40\pm 0.04)\times 10^{-4}$ (`1405.6488` Sec. 3.2); $r_1^r = -0.6(6)$, $r_2^r = +1.3(1.3)$, $r_3^r = -1.7(1.7)$, $r_4^r = -1.0(1.0)$ (all $\times 10^{-4}$, BCEGS `hep-ph/9707291` Sec. 5.1.4 with conservative $\pm 100\%$ errors); $r_F^r = (-0.13 \pm 1.0)\times 10^{-4}$ and $r_M^r = (+0.04 \pm 1.0)\times 10^{-4}$ centered on BE14 (`1405.6488` Table 4).
- **New 6-pion LEC combinations:**
  - $X_{6,1} = c_{24}^r+c_{25}^r+c_{26}^r = x_3+x_4+x_5$: In `hep-ph/0603205` Appendix D (`tab:RESCi`), every leading resonance contribution ($G_V^2/M_V^4, c_d^2/M_S^4, (g_1^V)^2/M_V^2, \lambda_2^A, \lambda^{V}, \lambda^{VA}, \lambda^{SV}_2, \lambda^{VV}$) cancels identically in $C_{40}+C_{42}+C_{44}+C_{46}+C_{47}$; exact $SU(3)\to SU(2)$ kaon-loop matching (`0903.0801` Tables I–III with BE14 Table 3 $L_1^r\text{--}L_4^r$, $M_K=495\text{ MeV}$, $F=86.2\text{ MeV}$) gives $X_{6,1} = -1.37\times 10^{-6}$, assigned NDA error $\pm\sqrt{3}\,C_0 = \pm 69.2\times 10^{-6}$.
  - $X_{6,2} = 3X_{6,1} + c_{25}^r$: Leading resonance exchange gives $c_{25}^{\mathrm{res}} = \frac{G_V^2 F_\pi^2}{4 M_V^4} - \frac{c_d^2 F_\pi^2}{2 M_S^4} = +20.23\times 10^{-6}$ ($M_V=775, G_V=65, M_S=983, c_d=32\text{ MeV}$); adding $x_4^{(K)} = -5.17\times 10^{-6}$ (`0903.0801`) yields $c_{25}^r = +15.05(40.10)\times 10^{-6}$ and $X_{6,2} = +10.94\times 10^{-6}$.
  - $X_{6,3} = c_4^r+2c_{13}^r = C_5^r+2C_6^r+2C_7^r+C_8^r+2C_{25}^r = -5.00\times 10^{-6}$ (BE14 Table 4, error $\pm\sqrt{5}\,C_0$).
  - $X_{6,4} = c_6^r-c_{17}^r-2c_{18}^r = C_{12}^r+2C_{13}^r-C_{31}^r-2C_{32}^r = -5.20\times 10^{-6}$ (BE14 Table 4, error $\pm\sqrt{6}\,C_0$, easily covering $r_{S3}^r = -8c_6^r \approx 1.5\times 10^{-4}$ of `1405.6488` Sec. 3.2).
- **Resulting $\mathcal{K}_X^{(c)}(0.77\text{ GeV})$ in $(F_\pi/M_\pi)^8$ units:**
  $$\mathcal{K}_0^{(c)}\text{ (Set A)} = +0.1425 \pm 0.1154\,(2\pi) \pm 0.0442\,(6\pi) = +0.1425 \pm 0.1235 \qquad (\text{Set B: }+0.0777),$$
  $$\mathcal{K}_1^{(c)}\text{ (Set A)} = +0.4807 \pm 0.2975\,(2\pi) \pm 0.1266\,(6\pi) = +0.4807 \pm 0.3233 \qquad (\text{Set B: }+0.3446).$$
  For the partial-piece tables in Result Sec. 3 we use fixed-$\mu$ physical $M_\pi$ ($a = 0.06426\text{ fm}$ on CLS `2106.05590`/`2502.14348`/`2502.17976`, giving $M_\pi = 129.5, 201.5, 282.8, 345.8\text{ MeV}$) so $\mu$-invariance holds identically at every pion mass.

## Verification

The standalone script `/workspace/submission/PC-003388/verify.py` uses **only** Python 3 standard library, `numpy`, and `scipy` (no `sympy`, no `numba`, no network, no external files). Running `cd /tmp && python3 /workspace/submission/PC-003388/verify.py` (under default environment variables; the script sets single-threaded BLAS/OpenMP defaults internally before importing `numpy`) completed with **exit code 0**, zero warnings, in **25.16 s**. Verbatim verified output:

```text
========================================================================================
PART 1: REPRODUCTION OF LO & NLO CHPT BENCHMARKS (arXiv:2303.13206)
========================================================================================
  D0: computed = -5.6347658926e-02, 2303.13206 Eq.(3.2) = -5.6347658900e-02, rel_err = 4.59e-10
  D1: computed = +1.2958968085e-01, 2303.13206 Eq.(3.2) = +1.2958968100e-01, rel_err = 1.13e-09
  D2: computed = +4.3220237060e-01, 2303.13206 Eq.(3.2) = +4.3220237000e-01, rel_err = 1.39e-09
  DA: computed = +9.0727378685e-04, 2303.13206 Eq.(3.2) = +9.0727389000e-04, rel_err = 1.14e-07
  DB: computed = +1.6239476291e-04, 2303.13206 Eq.(3.2) = +1.6239474700e-04, rel_err = 9.80e-08
  Physical point (M_pi=139.57, F_pi=92.2 MeV):
    K_0: LO=+94.520, NLO=-31.896, LO+NLO=+62.624 (2303.13206 Tab.1: 94.52, -31.9, +62.6)
    K_1: LO=+141.779, NLO=-108.807, LO+NLO=+32.972 (2303.13206 Tab.1: 141.78, -108.8, +33.0)
  Part 1 passed in 0.00s.

========================================================================================
PART 2: WEINBERG CONSISTENCY, 2->2 l_3^r RESOLUTION & MASTER TWO-LOOP RG THEOREM
========================================================================================
  [OK] All 26 pure-pion BCE operators satisfy sum_j gamma_{ij}^(L) gamma_j == 2 gamma_i^(2) EXACTLY.
  [OK] Exact d=4-2*eps 2->2 O(l_3) proof (sigma == exp, 1PI UV poles cancel to 0):
       E_{b1,3} = +6, E_{b2,3} = -10.
  [OK] Exact Fraction reduction of Bijnens & Lu (arXiv:1102.0172 App. B.1) at n=2 (all 4 SU(2) redundancy checks OK):
       E_{b1,3}=6, E_{b2,3}=-10, A_{b1,1}=-49/27, A_{b2,1}=-95/54 (all E_1..E_4 & A_1 in b_1..b_6 verified).
  [OK] Master RG Theorem verified on all 8 NNLO SU(2) observables (b_1, b_2 exact: A1 = -49/27, -95/54).
  [OK] hep-ph/9707291 App. D differs ONLY by RG-invariant Delta A = x_2^3*kap*(l_3^r + L/4)*(9 - 8s)
       (Delta E_3=(+9,-8), Delta A_1=(+9/4,-2) => Delta a_0^0=+0.00019, Delta a_0^2=-0.00007). (0.01s)

========================================================================================
PART 3: NNLO TREE-LEVEL c_i^r, l_j^r*l_k^r, DOUBLE-LOGS & LEC DECOMPOSITION
========================================================================================
  [OK] Parametrization invariance (exp == Weinberg) verified 100% identically for all 5 K_X!
  [OK] Exact decomposition of K_0^(c) & K_1^(c) into (r_F,r_M,r_1..r_6) + (X_61..X_64) verified!
  K0: 3 BCE zero-checks OK | A2=     -64 | B=['-1200', '-816', '-312', '522'] | dC_g1=-1330/3
  K1: 3 BCE zero-checks OK | A2=  1687/2 | B=['-7542', '-8301', '-996', '2088'] | dC_g1=-5012/3
  K2: 3 BCE zero-checks OK | A2=    3402 | B=['-14895', '-38889/2', '0', '2160'] | dC_g1=-12973/8
  KA: 3 BCE zero-checks OK | A2=     435 | B=['-3573/2', '-6165/4', '18', '-54'] | dC_g1=187/8
  KB: 3 BCE zero-checks OK | A2=  3087/4 | B=['-4887', '-3159', '0', '324'] | dC_g1=225/8
  Part 3 passed in 10.61s.

========================================================================================
PART 4: EXACT NNLO RFT BULL'S-HEAD SUBTRACTION & SUBTHRESHOLD-RHO INTEGRALS
========================================================================================
  [OK] NLO Re D^BH verified vs 2303.13206 Eq.(4.31): diff=(+3.44e-14, -2.03e-12)
  Basis mid[1 ]: D0=-0.2587331183, D1=-0.4475576677, fam1-fam2=(+0.0e+00, +5.5e-12)
  Basis mid[Q ]: D0=-0.1471325816, D1=-0.6468404742, fam1-fam2=(+0.0e+00, -2.3e-14)
  Basis mid[Q2]: D0=+0.0285664260, D1=-0.0725000732, fam1-fam2=(+0.0e+00, -1.5e-15)
  Basis mid[d ]: D0=+0.0113791909, D1=+0.0639088735, fam1-fam2=(+0.0e+00, +6.5e-16)
  l1 : -Re D0 = +25.7524334 ( +4066.661*kap, d= -28.751*kap) | -Re D1 = +84.1035798 (+13281.105*kap, d=-161.473*kap)
  l2 : -Re D0 = +27.5881711 ( +4356.549*kap, d= -14.375*kap) | -Re D1 = +109.7829254 (+17336.225*kap, d= -80.737*kap)
  l3 : -Re D0 =  +5.4589187 (  +862.038*kap, d=  -0.000*kap) | -Re D1 =  +9.0841602 ( +1434.513*kap, d=  -0.000*kap)
  l4 : -Re D0 =  -6.6359794 ( -1047.912*kap, d=  -0.000*kap) | -Re D1 = -20.8948634 ( -3299.585*kap, d=  -0.000*kap)
  L  : -Re D0 =  -5.4874202 (  -866.539*kap, d=  +9.584*kap) | -Re D1 = -27.4456683 ( -4334.046*kap, d= +53.824*kap)
  [OK] l_4 == 6*(-Re D^NLO) & exact BH mu-invariance verified (diff=(+8.88e-16, -3.55e-15)).
  Smooth subthreshold-rho RFT (exact analytic I_rho(0)=7.0784654e-05, I_rho'(0)=9.0260901e-05):
    K_0 (-T^(2) + S{D^LO rho K^LO}+h.c.): +0.01487149 (+370.846*kap^2 = +190.635 + 180.211)
    K_1 (-T^(2) only, strictly C^1):       +0.03268241 (+814.992*kap^2)
    [OK] Verified O(Delta*ln Delta) IR divergence of S{D^LO rho K^LO}+h.c.: +97.9446*kap^2 vs exact +97.9452*kap^2 (folded into c_{1,2L}^fin).
  Part 4 passed in 0.03s.

========================================================================================
PART 5: 5D DIM-REG 6-PION 1-LOOP L_4 x L_2 ENGINE (sigma + Weinberg cross-check)
========================================================================================
  [OK] 2-pt & 4-pt NNLO 1-loop l_1, l_2, l_3 poles & finite parts match exact d=4-2*eps (Part 2) & arXiv:1102.0172 to <1e-8 (W==S; l_3 fin = (+6, -10)).
  [OK] Pointwise Weinberg == sigma across all 9 channels at ep=(0.0903,0.1355): full=1.99e-11, even=2.80e-11
  UV pole LO  : K0=  +18.0000000 (exact    +18.0), K1=   +27.000000 (exact    +27.0)
  UV pole NLO : K0= -111.0000000 (exact   -111.0), K1=  -384.000002 (exact   -384.0)
  UV pole l1  : K0=+1199.9999999 (exact  +1200.0), K1= +7541.999959 (exact  +7542.0)
  UV pole l2  : K0= +816.0000000 (exact   +816.0), K1= +8300.999995 (exact  +8301.0)
  UV pole l3  : K0= +312.0000001 (exact   +312.0), K1=  +996.000058 (exact   +996.0)
  NLO fin bench: K0= +39.00000000 (exact +39), K1= +324.0499986 (exact +6481/20=+324.05, rel=4.40e-09)
  [OK] Exact 1/ep bull's-head threshold residue ratios (l1,l2,l3)/NLO = (-24, -24, -6) verified to <1e-6!
  Extracted E_M3 (K_0): l1= -848.0000001 (-848), l2=+128.0000000 (+128), l3=-275.9999999 (-276), l4=+234 -> A1_M3=-647.666667 (-1943/3)
  Extracted E_M3 (K_1): l1= -7440.800054 (-37204/5=-7440.8), l2= -5132.200006 (-25661/5=-5132.2),
                        l3= -1397.699926 (-13977/10=-1397.7), l4=+19443/10=+1944.3 -> A1_M3=-1013.525000 (-40541/40)
  Part 5 passed in 14.50s.

========================================================================================
PART 6: PARTIAL NNLO ASSEMBLY, RG INVARIANCE & PUBLISHED O(p^6) LEC EVALUATION
========================================================================================
  K_0 log coeffs: A2=-64.0, A1_M3=-647.667, A1_BH=-866.539, A1_TOT=-1514.205
  K_1 log coeffs: A2=+843.5, A1_M3=-1013.525, A1_BH=-4334.046, A1_TOT=-5347.571
  [OK] RG mu-invariance K_0 ( 500.0 vs 770 MeV): |dM3|=0.00e+00, |dBH|=0.00e+00
  [OK] RG mu-invariance K_0 (1000.0 vs 770 MeV): |dM3|=4.55e-13, |dBH|=0.00e+00
  [OK] RG mu-invariance K_1 ( 500.0 vs 770 MeV): |dM3|=9.09e-13, |dBH|=1.71e-13
  [OK] RG mu-invariance K_1 (1000.0 vs 770 MeV): |dM3|=4.55e-13, |dBH|=0.00e+00
  New 6-pion LEC inputs (10^-6): X_61=-1.37, c_25=+15.05 (res=+20.23, x4_K=-5.17), X_62=+10.94, X_63=-5.00, X_64=-5.20
  K_0^(c)(0.77): Set A = +0.1425 +/- 0.1154(2pi) +/- 0.0442(6pi) = +0.1425 +/- 0.1235 | Set B = +0.0777
  K_1^(c)(0.77): Set A = +0.4807 +/- 0.2975(2pi) +/- 0.1266(6pi) = +0.4807 +/- 0.3233 | Set B = +0.3446

--- K_0 COMPUTED PARTIAL NNLO PIECES AT mu = 0.77 GeV (c_{0,2L}^fin UNCOMPUTED) ---
Point        Mpi   M/F |      LO      NLO |  c_i(A) +-c(A)  c_i(B) |    l*l    L2+lL    1L_M3      BH    rho | (M/F)^8*k^2
Phys       139.6 1.514 |   +94.5    -31.9 |    +3.9    3.4    +2.1 |   +0.2     -3.9     +3.2    +1.2   +0.4 |    0.001106
E250(CLS)  129.5 1.493 |   +89.4    -30.5 |    +3.5    3.0    +1.9 |   +0.2     -3.7     +3.0    +1.2   +0.4 |    0.000988
D200(CLS)  201.5 2.208 |  +427.7   -247.2 |   +80.4   69.7   +43.9 |   +3.8    -59.6    +55.0   +10.5   +8.4 |    0.022638
N200(CLS)  282.8 2.964 | +1389.3  -1124.3 |  +848.7  735.9  +463.1 |  +40.2   -449.6   +475.9   -29.7  +88.6 |    0.238883
N203(CLS)  345.8 3.433 | +2500.2  -2251.2 | +2748.6 2383.5 +1499.7 | +130.1  -1131.6  +1339.6  -366.2 +286.9 |    0.773661
cA2.09(ET) 134.0 1.445 |   +78.5    -24.7 |    +2.7    2.4    +1.5 |   +0.1     -2.8     +2.3    +0.9   +0.3 |    0.000764
cA2.30(ET) 242.0 2.411 |  +608.4   -368.9 |  +162.8  141.2   +88.8 |   +7.7   -101.7   +100.5    +6.7  +17.0 |    0.045817
cA2.60(ET) 340.0 3.161 | +1796.6  -1395.1 | +1419.4 1230.8  +774.5 |  +67.2   -598.1   +700.5  -177.4 +148.2 |    0.399518
  Note: Full K_0^NNLO = (sum of computed pieces above) + (M_pi/F_pi)^8 * kappa^2 * c_{0,2L}^fin.

--- K_1 COMPUTED PARTIAL NNLO PIECES AT mu = 0.77 GeV (c_{1,2L}^fin UNCOMPUTED) ---
Point        Mpi   M/F |      LO      NLO |  c_i(A) +-c(A)  c_i(B) |    l*l    L2+lL    1L_M3      BH    rho | (M/F)^8*k^2
Phys       139.6 1.514 |  +141.8   -108.8 |   +13.3    8.9    +9.5 |   +0.1     -2.4     +8.6   +10.6   +0.9 |    0.001106
E250(CLS)  129.5 1.493 |  +134.0   -104.1 |   +11.8    8.0    +8.5 |   +0.1     -1.8     +7.8   +10.1   +0.8 |    0.000988
D200(CLS)  201.5 2.208 |  +641.5   -840.4 |  +271.4  182.5  +194.5 |   +1.9    -76.7   +158.3  +145.2  +18.4 |    0.022638
N200(CLS)  282.8 2.964 | +2083.9  -3803.1 | +2863.5 1926.1 +2052.7 |  +19.9   -878.3  +1505.9  +830.9 +194.7 |    0.238883
N203(CLS)  345.8 3.433 | +3750.2  -7579.0 | +9273.8 6237.9 +6647.9 |  +64.5  -2693.6  +4561.5 +1341.1 +630.5 |    0.773661
cA2.09(ET) 134.0 1.445 |  +117.8    -84.2 |    +9.2    6.2    +6.6 |   +0.1     -1.5     +6.0    +7.6   +0.6 |    0.000764
cA2.30(ET) 242.0 2.411 |  +912.6  -1251.0 |  +549.2  369.4  +393.7 |   +3.8   -166.8   +303.3  +221.2  +37.3 |    0.045817
cA2.60(ET) 340.0 3.161 | +2695.0  -4698.9 | +4789.0 3221.3 +3433.0 |  +33.3  -1401.7  +2369.3  +751.1 +325.6 |    0.399518
  Note: Full K_1^NNLO = (sum of computed pieces above) + (M_pi/F_pi)^8 * kappa^2 * c_{1,2L}^fin.

  Part 6 passed in 0.00s.

========================================================================================
ALL 6 VERIFICATION PARTS PASSED SUCCESSFULLY! Total runtime: 25.16s
========================================================================================
```

## Sources

- Physics Commons Problem PC-3388 (PC-003388), *Next-to-next-to-leading chiral correction to the maximal-isospin three-pion K matrix*, <https://openrsi.foundation/openrsi-physics/#commons/p/PC-3388>
- J. Baeza-Ballesteros, J. Bijnens, T. Husek, F. Romero-López, S. R. Sharpe, and M. Sjö, *The isospin-3 three-particle K-matrix at NLO in ChPT*, JHEP 05 (2023) 187, <https://arxiv.org/abs/2303.13206>
- F. Romero-López, *Three-hadron dynamics from lattice QCD*, PoS(CD2024) 007 (2026), <https://arxiv.org/abs/2504.00586>
- S. R. Sharpe, *Three-particle scattering amplitudes from lattice QCD*, PoS(LATTICE2025) 021 (2026), <https://arxiv.org/abs/2601.04147>
- S. M. Dawid et al., *QCD predictions for physical multimeson scattering amplitudes*, Phys. Rev. Lett. 135 (2025) 021903, <https://arxiv.org/abs/2502.14348>
- S. M. Dawid et al., *Two- and three-meson scattering amplitudes with physical quark masses from lattice QCD*, Phys. Rev. D 112 (2025) 014505, <https://arxiv.org/abs/2502.17976>
- T. D. Blanton et al., *Interactions of two and three mesons including higher partial waves from lattice QCD*, JHEP 10 (2021) 023, <https://arxiv.org/abs/2106.05590>
- M. Fischer et al. (ETMC), *Scattering of two and three physical pions at maximal isospin from lattice QCD*, Eur. Phys. J. C 81 (2021) 436, <https://arxiv.org/abs/2008.03035>
- J. Bijnens and T. Husek, *Six-pion amplitude*, Phys. Rev. D 104 (2021) 054046, <https://arxiv.org/abs/2107.06291>
- J. Bijnens, G. Colangelo, and G. Ecker, *The Mesonic Chiral Lagrangian of Order $p^6$*, JHEP 02 (1999) 020, <https://arxiv.org/abs/hep-ph/9902437>
- J. Bijnens, G. Colangelo, and G. Ecker, *Renormalization of Chiral Perturbation Theory to Order $p^6$*, Annals Phys. 280 (2000) 100, <https://arxiv.org/abs/hep-ph/9907333>
- J. Bijnens, G. Colangelo, G. Ecker, J. Gasser, and M. E. Sainio, *Pion-pion scattering at low energy*, Nucl. Phys. B 508 (1997) 263 [Erratum: Nucl. Phys. B 517 (1998) 639], <https://arxiv.org/abs/hep-ph/9707291>
- G. Colangelo, J. Gasser, and H. Leutwyler, *$\pi\pi$ scattering*, Nucl. Phys. B 603 (2001) 125, <https://arxiv.org/abs/hep-ph/0103088>
- J. Bijnens and J. Lu, *Technicolor and other QCD-like theories at next-to-next-to-leading order*, JHEP 11 (2009) 116, <https://arxiv.org/abs/0910.5424>
- J. Bijnens and J. Lu, *Meson-meson Scattering in QCD-like Theories*, JHEP 03 (2011) 028, <https://arxiv.org/abs/1102.0172>
- V. Cirigliano, G. Ecker, M. Eidemüller, R. Kaiser, A. Pich, and J. Portolés, *Towards a consistent estimate of the chiral low-energy constants*, Nucl. Phys. B 753 (2006) 139, <https://arxiv.org/abs/hep-ph/0603205>
- J. Gasser, C. Haefeli, M. A. Ivanov, and M. Schmid, *Integrating out strange quarks in ChPT: terms at order $p^6$*, Phys. Lett. B 675 (2009) 49, <https://arxiv.org/abs/0903.0801>
- J. Bijnens and G. Ecker, *Mesonic low-energy constants*, Ann. Rev. Nucl. Part. Sci. 64 (2014) 149, <https://arxiv.org/abs/1405.6488>
- M. T. Hansen and S. R. Sharpe, *Expressing the three-particle finite-volume spectrum in terms of the three-to-three scattering amplitude*, Phys. Rev. D 92 (2015) 114509, <https://arxiv.org/abs/1504.04248>

## Comparison with known results

- **Prior GitHub submissions:** Issue `#12803` on `OpenRSI-Foundation/physics-commons` is the previous submission on PC-3388, which this revision updates in full (addressing both review points; see `CHANGES.md`). No other prior submissions exist for PC-3388.
- **Comparison with NLO ChPT (`arXiv:2107.06291`, `arXiv:2303.13206`):** Our `verify.py` reproduces every published NLO Hadamard bull's-head remainder $\mathcal{D}_0\text{--}\mathcal{D}_{\mathrm{B}}$ (`Eq. (3.2)`) to $10^{-10}\text{--}10^{-7}$ relative error and Table 1 at the physical point ($\mathcal{K}_0^{\mathrm{LO+NLO}} = +62.6$, $\mathcal{K}_1^{\mathrm{LO+NLO}} = +33.0$). Beyond `2303.13206`—which stopped at NLO and left the NNLO calculation open (`2504.00586`, `2601.04147`)—we derive the complete $\mathcal{O}(p^6)$ $c_i^r$ dependence (and its exact separation into known $2\pi$/$M_\pi$/$F_\pi$ combinations plus 4 new 6-pion LECs), quadratic $\ell_j^r\ell_k^r$ terms, exact double- and single-logarithms, exact rational 1-loop $\mathcal{L}_4\times\mathcal{L}_2$ finite coefficients, cutoff-dependent NNLO bull's-head subtraction (identifying the nonzero middle-leg $d$-wave contribution), and IR-finite smooth subthreshold-$\rho$ RFT terms.
- **Comparison with two-loop $2\to 2$ ChPT (`hep-ph/9707291`, `hep-ph/0103088`, `1102.0172`, `hep-ph/9907333`):** Our exact $d = 4 - 2\epsilon$ proof ($\sigma$ and exponential parametrizations), direct exact `Fraction` reduction of Bijnens & Lu (`1102.0172` Appendix B.1 at $n=2$), and 5D dimensional-regularization check (`Weinberg` and `sigma`) agree completely on $E_{b_1,3} = +6, E_{b_2,3} = -10$ and $A_{b_1,1} = -49/27, A_{b_2,1} = -95/54$, resolving the discrepancy with Appendix D of `hep-ph/9707291` (copied into `hep-ph/0103088` Eq. (B.3), even after `Nucl. Phys. B 517 (1998) 639`) as an RG-invariant polynomial shift $\Delta A = x_2^3\kappa(\ell_3^r + \frac{1}{4}L)(9-8s)$ of negligible phenomenological impact ($\Delta a_0^0 = +0.00019$, $\Delta a_0^2 = -0.00007$).
- **Status relative to lattice QCD (`2106.05590`, `2008.03035`, `2502.14348`, `2502.17976`):** While lattice extractions of $\mathcal{K}_0$ and $\mathcal{K}_1$ across CLS ($M_\pi \approx 130\text{--}346\text{ MeV}$) and ETMC ($M_\pi \approx 134\text{--}340\text{ MeV}$) motivate this problem, a quantitative comparison of total NNLO ChPT with lattice QCD—as well as any determination of $|\mathcal{K}_X^{\mathrm{NNLO}}/\mathcal{K}_X^{\mathrm{NLO}}|$ or chiral breakdown masses—cannot be concluded until the remaining pure two-loop finite constants $c_{0,\mathrm{2L}}^{\mathrm{fin}}$ and $c_{1,\mathrm{2L}}^{\mathrm{fin}}$ are computed.
