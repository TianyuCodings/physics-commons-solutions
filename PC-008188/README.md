# PC-8188: Hydrogen tunneling in the proposed N₂ capture and cleavage steps of Mo-nitrogenase

# Hydrogen Tunneling in the Proposed N$_2$ Capture and N–N Cleavage Steps of Mo-Nitrogenase (PC-008188 / PC-8188)

## Result

Using the exact 490/491-atom and active-core reactant, transition-state (TS), and product DFT Cartesian coordinates and classical barrier heights published by Dance (*ChemBioChem* 2026, `PMC13398036`, Scheme 1 and Supporting Information `CBIC-27-e70429-s002.pdf`), we quantify the quantum hydrogen tunneling transmission coefficient $\kappa_{\rm tun}(T) = k_{\rm quant}(T)/k_{\rm class}(T)$ at enzyme-turnover temperatures ($T = 293.15\text{–}310.15\text{ K}$), isolate the dynamical influence of the coupled N, Fe, and S heavy-atom motion, and compare directly against the experimental Mo-nitrogenase turnover rate ($k_{\rm cat} \approx 1.0\text{ s}^{-1}$, $\Delta G^\ddagger_{\rm exp} = 17.45\text{ kcal mol}^{-1}$ at $298.15\text{ K}$):

1. **Exact Mass-Weighted Inertia Decomposition (Heavy Atoms Dominate Both Barriers):**
   - **Pathway 1 — N$_2$ Capture** (`pre-capture` $\to$ `Fe2-brNH-NH-Fe6H`; $V^\ddagger = 26, 28, 29\text{ kcal mol}^{-1}$, $\Delta E = -15, -14, -14\text{ kcal mol}^{-1}$ across electronic states `47(1/2)`, `35(3/2)`, `47(3/2)`):
     - In Eckart/Kabsch mass-weighted coordinates, the active-core (24–26 atoms: FeMo-co + substrate) arc length is $\Delta s_1(R\to\text{TS}) = 5.015\text{–}6.719\text{ amu}^{1/2}\text{\AA}$ ($5.271\text{–}7.247$ full 490-atom model) and $\Delta s_2(\text{TS}\to P) = 4.289\text{–}4.713\text{ amu}^{1/2}\text{\AA}$ ($6.867\text{–}7.324$ full model).
     - The transferring hydrogen `7Hn` (`H366`, Fe7 $\to$ N$_a$) carries only **$1.09\text{–}1.88\%$** of the $R\to\text{TS}$ active-core mass-weighted squared displacement ($2.69\text{–}2.99\%$ of the quadratic-Lagrange TS tangent $\hat{\mathbf{t}}_{\rm TS}$; all H atoms: $1.11\text{–}1.93\%$ $R\to\text{TS}$). **Heavy atoms carry $98.1\text{–}98.9\%$** of the $R\to\text{TS}$ inertia: **N = $65.2\text{–}80.4\%$**, **Fe = $9.2\text{–}15.0\%$**, **S = $8.1\text{–}18.7\%$** (giving an H-normalized effective mass $m_{\rm eff}^{\rm (H)} = 53.6\text{–}92.7\text{ amu}$ on $R\to\text{TS}$, $33.7\text{–}37.4\text{ amu}$ on $\hat{\mathbf{t}}_{\rm TS}$).
     - Critically, the second transferring hydrogen `S2BH` (`H368`, S2B $\to$ N$_b$) **has not begun transferring at the TS** ($r_{\rm S2B-H} = 1.364\text{–}1.366\text{ \AA}$ in $R$ vs $1.364\text{–}1.377\text{ \AA}$ at TS; $|\Delta r| < 0.015\text{ \AA}$) and transfers entirely downhill post-TS, providing no tunneling assistance across the barrier. Meanwhile, the donor–acceptor separation $d(\text{Fe7–N}_a)$ must compress by $0.82\text{–}1.05\text{ \AA}$ ($3.78\text{–}3.94\text{ \AA} \to 2.89\text{–}2.99\text{ \AA}$) and $\text{N}\equiv\text{N}$ stretches from $1.112\text{–}1.114\text{ \AA}$ to $1.165\text{–}1.181\text{ \AA}$.
   - **Pathway 2 — N–N Bond Cleavage to First NH$_3$** (`S2BH-Fe2-brNH-NH2-Fe6H` $\to$ `S2BH-Fe2-brNH-Fe6NH3`; $V^\ddagger = 34, 32, 32, 34\text{ kcal mol}^{-1}$, $\Delta E = -30, -37, -37, -35\text{ kcal mol}^{-1}$ across `35(1/2)`, `35(3/2)`, `47(3/2)`, `47(1/2)`):
     - Active-core arc length is $\Delta s_1 = 2.275\text{–}2.923\text{ amu}^{1/2}\text{\AA}$ ($2.566\text{–}3.162$ full 491-atom model) and $\Delta s_2 = 4.368\text{–}5.024\text{ amu}^{1/2}\text{\AA}$ ($4.826\text{–}5.509$ full model). *(Data audit finding: Dance's SI p.299 for `47, S=1/2` accidentally duplicates the p.293 TS coordinate block under the product header despite distinct spin densities and filenames; the three complete triplets `35(1/2)`, `35(3/2)`, `47(3/2)` are intact.)*
     - Transferring hydrogen `6Hx` (`H365`, Fe6 $\to$ N$_b$) carries **$8.42\text{–}12.33\%$** of active-core $R\to\text{TS}$ $\Delta s_{\rm MW}^2$ ($5.35\text{–}8.20\%$ of $\hat{\mathbf{t}}_{\rm TS}$), while **Fe ($54.8\text{–}60.8\%$)** (`Fe6` recoils $0.20\text{–}0.28\text{ \AA}$ toward `Cc`, contracting $r_{\rm Cc-Fe6}$ from $2.18\text{–}2.23\text{ \AA}$ to $1.94\text{–}1.98\text{ \AA}$), **N ($23.7\text{–}26.5\%$, rising to $53.4\text{–}58.7\%$ on $\hat{\mathbf{t}}_{\rm TS}$)** ($r_{\rm N-N}$ ruptures $1.36\text{–}1.38 \to 1.70\text{–}1.72 \to 2.68\text{–}2.75\text{ \AA}$), and **S ($5.5\text{–}7.5\%$)** carry **$87.3\text{–}91.1\%$** of $R\to\text{TS}$ inertia ($m_{\rm eff}^{\rm (H)} = 8.2\text{–}12.0\text{ amu}$ on $R\to\text{TS}$, $12.3\text{–}18.8\text{ amu}$ on $\hat{\mathbf{t}}_{\rm TS}$). At the TS, `H365` is already nearly bonded to N$_b$ ($r_{\rm N_b-H} = 1.101\text{–}1.143\text{ \AA}$) and deflects by $\theta_{\rm H} = 95.5^\circ\text{–}110.5^\circ$ post-TS, riding as a bound passenger on the departing $\text{NH}_3$.
   - **Contrast with Control Step** (`Fe2-brNH2-Fe6H` $\to$ `Fe6NH3`, second $\text{NH}_3$ formation, $V^\ddagger = 21\text{ kcal mol}^{-1}$, no N–N cleavage): `H367` carries **$43.43\%$** of core $R\to\text{TS}$ inertia ($m_{\rm eff}^{\rm (H)} = 2.3\text{ amu}$), heavy-atom progress at the TS is only $t_Q = 0.06$ (vs $0.53\text{–}0.64$ in Pathway 1 and $0.26\text{–}0.27$ with large orthogonal Fe6 recoil in Pathway 2), and $\frac{1}{2}(r_{\rm D-H}-r_{\rm A-H}) = -0.010\text{ \AA}$ (symmetric H transfer).

2. **Quantum Tunneling Rate Enhancement $\kappa_{\rm tun}(T)$ at $T = 293\text{–}310\text{ K}$:**
   - **Along the 1D Coupled MEP (no corner-cutting):** Verified identically by exact 1D numerical Schrödinger log-derivative scattering and exact analytic asymmetric Eckart integration:
     - **Pathway 1:** $\nu^\ddagger_{\rm MEP} = 270\text{–}321\text{ cm}^{-1}$ ($T_c = 62\text{–}74\text{ K} \ll 298\text{ K}$) $\implies$ **$\kappa_{\rm 1D,MEP}(298.15\text{ K}) = 1.06\text{–}1.18$** ($\Delta\Delta G^\ddagger_{\rm tun} = 0.03\text{–}0.10\text{ kcal mol}^{-1}$; even under a $2\times$-sharpened plateau sensitivity test, $\kappa = 1.60\text{–}2.06$, $\Delta\Delta G^\ddagger = 0.28\text{–}0.43\text{ kcal mol}^{-1}$; $\text{KIE}_{\rm MEP} = 1.003\text{–}1.005$). Heavy-atom inertia suppresses 1D MEP tunneling by **$3.9\times 10^5\text{ to }6.3\times 10^7\times$** relative to the frozen-heavy pure-H arc limit.
     - **Pathway 2:** $\nu^\ddagger_{\rm MEP} = 476\text{–}576\text{ cm}^{-1}$ ($T_c = 109\text{–}132\text{ K}$) $\implies$ **$\kappa_{\rm 1D,MEP}(298.15\text{ K}) = 1.26\text{–}1.64$** ($\Delta\Delta G^\ddagger_{\rm tun} = 0.14\text{–}0.29\text{ kcal mol}^{-1}$; $2\times$-sharpened: $\kappa = 5.58\text{–}21.8$, $\Delta\Delta G^\ddagger = 1.02\text{–}1.83\text{ kcal mol}^{-1}$; $\text{KIE}_{\rm MEP} = 1.019\text{–}1.042$). Heavy-atom inertia suppresses 1D MEP tunneling by **$2.2\times 10^6\text{ to }8.3\times 10^6\times$** relative to the frozen-heavy pure-H arc limit.
   - **Full 2D Coupled Corner-Cutting (ZCT, LCT, Continuously Refined 2D Maupertuis–Jacobi Instanton, Direct Canonical 2D Ring-Polymer Instanton with Exact Fluctuation Determinant, and Independent 2D EVB Cross-Check):**
     - Corner-cutting recovers substantial pure-H tunneling **above the heavy-atom gating threshold** $E_{\rm gate}^{\rm iso}$, but heavy-atom gating strictly limits the rate enhancement. Across physically realistic coupled barriers ($\nu^\ddagger_{\rm 2D} = 1400\text{–}1800\text{ cm}^{-1}$, isoenergetic heavy-atom gating fraction $f_{\rm iso} = E_{\rm gate}^{\rm iso}/V^\ddagger \in [0.45, 0.80]$, consistent with Morse N–N stretching energy $6.55\text{ kcal mol}^{-1}$ [$25\%$] in P1 and $18.52\text{ kcal mol}^{-1}$ [$58\%$] in P2 plus Fe–N/Fe–C reorganization):
       - **Pathway 1 (`47(1/2)`, $V^\ddagger = 26\text{ kcal mol}^{-1}$, $T = 298.15\text{ K}$):** **$\kappa_{\rm 2D}(298\text{ K}) \approx 5\text{–}80$** (specifically $10.2\text{–}52.1$ at $f_{\rm iso}=0.55$, $\nu^\ddagger_{\rm 2D}=1400\text{–}1800\text{ cm}^{-1}$; direct 2D RPI $14.6\text{–}56.4$ over $f_{\rm iso}=0.50\text{–}0.80$; independent 2D EVB RPI $54.0$ at $f_{\rm gate}=0.55$), corresponding to **$\Delta\Delta G^\ddagger_{\rm tun} \approx 0.9\text{–}2.6\text{ kcal mol}^{-1}$** (ranging $35.6\text{–}62.2$ over $310\text{–}293\text{ K}$ at $\nu^\ddagger_{\rm 2D}=1800\text{ cm}^{-1}$, $\text{KIE}_{\rm 2D} = 3.0\text{–}8.4$).
       - **Pathway 2 (`35(3/2)`/`35(1/2)`, $V^\ddagger = 32\text{–}34\text{ kcal mol}^{-1}$, $T = 298.15\text{ K}$):** **$\kappa_{\rm 2D}(298\text{ K}) \approx 11\text{–}203$** (specifically $14.5\text{–}173$ at $f_{\rm iso}=0.55$, $\nu^\ddagger_{\rm 2D}=1400\text{–}1800\text{ cm}^{-1}$; direct 2D RPI $46.5\text{–}166$ over $f_{\rm iso}=0.50\text{–}0.80$; independent 2D EVB RPI $186$ at $f_{\rm gate}=0.55$), corresponding to **$\Delta\Delta G^\ddagger_{\rm tun} \approx 1.4\text{–}3.2\text{ kcal mol}^{-1}$** (ranging $80.7\text{–}182$ over $310\text{–}293\text{ K}$ at $\nu^\ddagger_{\rm 2D}=1800\text{ cm}^{-1}$, $\text{KIE}_{\rm 2D} = 3.6\text{–}17.4$).

3. **Resolution of the Kinetic Discrepancy with Measured NH$_3$ Production — Strongly Negative:**
   - **Hydrogen tunneling CANNOT resolve (and only modestly eases) the discrepancy with measured Mo-nitrogenase ammonia production** ($k_{\rm cat} \approx 1.0\text{ s}^{-1}$, $\Delta G^\ddagger_{\rm exp} = 17.45\text{ kcal mol}^{-1}$ at $298.15\text{ K}$):
     - Classical Eyring rates are $k_{\rm TST}(298.15\text{ K}) = 5.4\times 10^{-7}$ to $3.4\times 10^{-9}\text{ s}^{-1}$ for Pathway 1 (requiring $\kappa_{\rm req} = 1.8\times 10^6\text{ to }2.9\times 10^8$, $\Delta\Delta G^\ddagger_{\rm req} = 8.55\text{–}11.55\text{ kcal mol}^{-1}$) and $2.2\times 10^{-11}$ to $7.4\times 10^{-13}\text{ s}^{-1}$ for Pathway 2 (requiring $\kappa_{\rm req} = 4.6\times 10^{10}\text{ to }1.3\times 10^{12}$, $\Delta\Delta G^\ddagger_{\rm req} = 14.55\text{–}16.55\text{ kcal mol}^{-1}$).
     - Including full 2D corner-cutting tunneling ($\nu^\ddagger_{\rm 2D} = 1800\text{ cm}^{-1}$, $f_{\rm iso} = 0.55$) yields $k_{\rm quant}(298.15\text{ K}) = 2.8\times 10^{-5}\text{ to }2.3\times 10^{-7}\text{ s}^{-1}$ for Pathway 1 (**$4.6\text{–}6.6$ orders of magnitude too slow**) and $3.0\times 10^{-9}\text{ to }1.3\times 10^{-10}\text{ s}^{-1}$ for Pathway 2 (**$8.5\text{–}9.9$ orders of magnitude too slow**). Even adding a generous $-2.0\text{ kcal mol}^{-1}$ ZPE allowance still leaves Pathway 1 $> 10^3\times$ too slow and Pathway 2 $> 10^7\times$ too slow (by contrast, the same model brings the Control step $V^\ddagger=21\text{ kcal mol}^{-1}$ to $k_{\rm quant} = 0.33\text{ s}^{-1}$, $9.8\text{ s}^{-1}$ with ZPE — fully consistent with $1\text{ s}^{-1}$).
     - **PES-Independent Heavy-Atom-Gating Ceiling & KIE Falsification Bound:** Even in the unphysical zero-gating pure-H limit ($f_{\rm iso} = 0$), matching $1.0\text{ s}^{-1}$ at $298.15\text{ K}$ via tunneling requires $\nu^\ddagger_{\rm H} \ge 2540\text{–}2950\text{ cm}^{-1}$ (Pathway 1) and $\ge 3280\text{–}3541\text{ cm}^{-1}$ (Pathway 2), which would simultaneously force an astronomical room-temperature tunneling isotope effect of $\text{KIE}_{\rm tun} = 1.98\times 10^3\text{ to }1.98\times 10^4$ — sharply contradicted by the experimental $\text{D}_2\text{O}$ solvent isotope insensitivity of total nitrogenase product-formation rate (MacArdle & Rees 2022, `PMC9706557`). Thus, the kinetic discrepancy must originate primarily in electronic-structure / DFT barrier overestimation (PBE/DNP overbinding, static correlation, or protein/QM-MM environment effects) or an alternative lower-barrier mechanistic pathway, not omitted H-atom tunneling.

## Claim

partial result

**Justification of claim scope:** This work delivers exact mass-weighted reaction-path kinematics and elemental inertia decompositions directly from Dance's full 490/491-atom and active-core DFT structures, exact 1D numerical Schrödinger and analytic Eckart tunneling factors, full 2D multidimensional corner-cutting rates (ZCT, LCT, continuously refined 2D Maupertuis–Jacobi instanton, and direct canonical 2D ring-polymer instanton with exact fluctuation determinant across two independent 2D PES families), and PES-independent heavy-atom-gating and KIE falsification bounds establishing that H tunneling cannot resolve the turnover discrepancy. It is a `partial result` (rather than a `full solution`) because Dance's SI does not include the full 490-atom DFT Hessian matrices or intermediate IRC structures, so exact ab initio normal-mode frequencies ($\omega^\ddagger$), exact DFT heavy-vs-H gating energy splits, and on-the-fly full-dimensional DFT/QM-MM ring-polymer instanton trajectories remain open computational tasks.

## Which open part

Addresses the entire open question posed in Dance (*ChemBioChem* 2026a, `PMC13398036`, Sections 6.6, 7.3, 8; *ChemBioChem* 2026b, `PMC13717048`, Discussion) and summarized in PC-8188:
1. Quantifying $\kappa_{\rm tun}(T) = k_{\rm quant}(T)/k_{\rm class}(T)$ at enzyme turnover temperatures ($293\text{–}310\text{ K}$) for both the N$_2$-capture (`pre-capture` $\to$ `Fe2-brNH-NH-Fe6H`) and N–N-cleavage (`S2BH-Fe2-brNH-NH2-Fe6H` $\to$ `S2BH-Fe2-brNH-Fe6NH3`) pathways.
2. Quantifying the exact kinematic and dynamical suppression caused by the coupled motion of the substrate N atoms and active-site Fe and S atoms.
3. Determining rigorously whether H-atom quantum tunneling can bridge the gap between Dance's classical barriers ($26\text{–}29$ and $32\text{–}34\text{ kcal mol}^{-1}$) and experimental Mo-nitrogenase $\text{NH}_3$ production ($k_{\rm cat} \approx 1\text{ s}^{-1}$).

## Derivation

### 1. Exact Mass-Weighted Reaction-Path Kinematics and Inertia Decomposition

Let $\mathbf{R}, \mathbf{T}, \mathbf{P} \in \mathbb{R}^{N \times 3}$ denote the exact DFT Cartesian coordinates of the reactant, transition state, and product from Dance (2026a) `CBIC-27-e70429-s002.pdf` (using Dance's official Fe numbering from p.1: `Fe1=Fe143`, `Fe2=Fe140`, `Fe3=Fe141`, `Fe4=Fe142`, `Fe5=Fe139`, `Fe6=Fe145`, `Fe7=Fe144`). Using exact monoisotopic atomic masses ($m_{\rm H} = 1.007825$, $m_{\rm D} = 2.014102$, $m_{\rm C} = 12.0$, $m_{\rm N} = 14.003074$, $m_{\rm O} = 15.994915$, $m_{\rm S} = 31.972071$, $m_{\rm Fe} = 55.934938$, $m_{\rm Mo} = 97.905405\text{ amu}$), we align $\mathbf{R}$ and $\mathbf{P}$ onto $\mathbf{T}$ via mass-weighted Kabsch–Eckart superposition so that the Eckart zero-translation and zero-angular-momentum conditions hold identically:
$$\sum_{A=1}^N m_A \Delta\mathbf{r}_A = \mathbf{0}, \qquad \sum_{A=1}^N m_A\,\mathbf{r}_A^{\rm TS} \times \Delta\mathbf{r}_A = \mathbf{0}.$$
In mass-weighted coordinates $\mathbf{x}_A = \sqrt{m_A}\,\mathbf{r}_A$ ($\text{amu}^{1/2}\text{\AA}$), the reactant-to-TS, TS-to-product, and chord lengths are:
$$\Delta s_1 = \|\mathbf{x}_{\rm TS} - \mathbf{x}_R\|, \qquad \Delta s_2 = \|\mathbf{x}_P - \mathbf{x}_{\rm TS}\|, \qquad \Delta s_{\rm chord} = \|\mathbf{x}_P - \mathbf{x}_R\|.$$
To separate genuine catalytic-site inertia from distant protein/water relaxation drift (such as a Val70 methyl rotation in Pathway 1 $\text{TS}\to P$), we analyze both the full 490/491-atom model and the strict 24–26-atom catalytic core (`7 Fe + Mo + Cc + 10 S + reacting N + reacting/adjacent H`), which accounts for $87\text{–}97\%$ of full-model $\Delta s_1^2$.

From the three-point mass-weighted trajectory $\mathbf{x}(-\Delta s_1) = \mathbf{x}_R$, $\mathbf{x}(0) = \mathbf{x}_{\rm TS}$, $\mathbf{x}(+\Delta s_2) = \mathbf{x}_P$, the unique quadratic-Lagrange (minimum-curvature) unit tangent $\hat{\mathbf{t}}_{\rm TS}$ and normal path curvature $\kappa_{\rm path}$ at the TS are:
$$\mathbf{t}_{\rm TS} = \frac{\Delta s_2}{\Delta s_1 + \Delta s_2}\frac{\mathbf{x}_{\rm TS} - \mathbf{x}_R}{\Delta s_1} + \frac{\Delta s_1}{\Delta s_1 + \Delta s_2}\frac{\mathbf{x}_P - \mathbf{x}_{\rm TS}}{\Delta s_2}, \qquad \hat{\mathbf{t}}_{\rm TS} = \frac{\mathbf{t}_{\rm TS}}{\|\mathbf{t}_{\rm TS}\|},$$
$$\mathbf{k}_{\rm TS} = \frac{2}{\Delta s_1 + \Delta s_2}\left(\frac{\mathbf{x}_P - \mathbf{x}_{\rm TS}}{\Delta s_2} - \frac{\mathbf{x}_{\rm TS} - \mathbf{x}_R}{\Delta s_1}\right), \qquad \kappa_{\rm path} = \frac{\|\mathbf{k}_{\rm TS} - (\mathbf{k}_{\rm TS}\cdot\hat{\mathbf{t}}_{\rm TS})\hat{\mathbf{t}}_{\rm TS}\|}{\|\mathbf{t}_{\rm TS}\|^2}.$$
Because kinetic energy along any coupled path parameterized by the Cartesian displacement $r_{\rm H}$ of the transferring hydrogen satisfies $T = \frac{1}{2}\sum_A m_A \|\dot{\mathbf{r}}_A\|^2 = \frac{1}{2} m_{\rm eff}^{\rm (H)} \dot{r}_{\rm H}^2$, the exact H-normalized effective mass and coupled-vs-pure-H imaginary frequency scaling are:
$$m_{\rm eff}^{\rm (H)} = \frac{m_{\rm H}}{f_{\rm H_{xfer}}}, \qquad f_{\rm H_{xfer}} = \frac{m_{\rm H}\|\Delta\mathbf{r}_{\rm H}\|^2}{\sum_A m_A \|\Delta\mathbf{r}_A\|^2}, \qquad \frac{\omega^\ddagger_{\rm coupled}}{\omega^\ddagger_{\rm H\text{-}only}} = \sqrt{f_{\rm H_{xfer}}}.$$

**Summary of Extracted Active-Core Kinematics (verified in `verify.py` Section 1):**

| Pathway / State | $V^\ddagger$ / $\Delta E$ (kcal/mol) | $\Delta s_1$ / $\Delta s_2$ ($\text{amu}^{1/2}\text{\AA}$) | $s_Q/s_{\rm H}$ ($R\to\text{TS}$) | $t_Q$ | $f_{\rm H_{xfer}}$ ($R\to\text{TS}$ / $\hat{\mathbf{t}}_{\rm TS}$) | Heavy $R\to\text{TS}$: N / Fe / S (%) | $m_{\rm eff}^{\rm (H)}$ ($R\to\text{TS}$ / $\hat{\mathbf{t}}_{\rm TS}$, amu) | $\theta_{\rm H}$ ($^\circ$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **P1** `47(1/2)` | $26 / -15$ | $6.719 / 4.713$ | $8.67$ | $0.64$ | $1.31\% / 2.91\%$ | $65.2 / 14.4 / 18.7$ | $76.8 / 34.6$ | $49.4$ |
| **P1** `35(3/2)` | $28 / -14$ | $5.015 / 4.684$ | $7.23$ | $0.53$ | $1.88\% / 2.99\%$ | $80.4 / 9.2 / 8.1$ | $53.6 / 33.7$ | $30.4$ |
| **P1** `47(3/2)` | $29 / -14$ | $6.080 / 4.289$ | $9.54$ | $0.62$ | $1.09\% / 2.69\%$ | $66.9 / 15.0 / 16.6$ | $92.7 / 37.4$ | $41.1$ |
| **P2** `35(1/2)` | $34 / -30$ | $2.275 / 4.368$ | $2.67$ | $0.27$ | $12.33\% / 8.20\%$ | $26.1 / 54.8 / 5.6$ | $8.2 / 12.3$ | $95.5$ |
| **P2** `35(3/2)` | $32 / -37$ | $2.822 / 4.992$ | $3.25$ | $0.26$ | $8.64\% / 5.35\%$ | $23.7 / 60.8 / 5.5$ | $11.7 / 18.8$ | $110.5$ |
| **P2** `47(3/2)` | $32 / -37$ | $2.923 / 5.024$ | $3.30$ | $0.26$ | $8.42\% / 6.13\%$ | $26.5 / 55.5 / 7.5$ | $12.0 / 16.4$ | $101.0$ |
| **CTRL** `47(1)` | $21 / -26$ | $1.935 / 5.747$ | $1.14$ | $0.06$ | $43.43\% / 43.85\%$ | $5.2 / 23.5 / 25.4$ | $2.3 / 2.3$ | $35.3$ |

Three structural findings immediately dictate the tunneling physics:
1. **Sequential post-TS second H transfer in Pathway 1:** `S2B–H368` stays fixed at $1.364\text{–}1.377\text{ \AA}$ at the TS and transfers only downhill after the saddle (`S2B–H368` $\to 2.20\text{–}2.34\text{ \AA}$, `Nb–H368` $\to 1.04\text{ \AA}$). Simultaneously, `N422` ($N_a$) translates $1.02\text{–}1.23\text{ \AA}$ and `N424` ($N_b$) translates $0.51\text{–}0.69\text{ \AA}$ to compress $d(\text{Fe7–N}_a)$ from $3.78\text{–}3.94\text{ \AA}$ to $2.89\text{–}2.99\text{ \AA}$ while stretching `Na–Nb` ($1.113 \to 1.165\text{–}1.181\text{ \AA}$).
2. **Octet-gated N–N rupture and Fe6 recoil in Pathway 2:** In reactant `S2BH-Fe2-brNH-NH2-Fe6H`, `N373` (`Nb`) is already 4-coordinate saturated ($\text{Fe6–NH}_2\text{–NH–Fe2}$). Forming the new `Nb–H365` bond requires an $S_N2$-like Walden inversion expelling `Na` (`N372–N373`: $1.36\text{–}1.38 \to 1.70\text{–}1.72 \to 2.68\text{–}2.75\text{ \AA}$) accompanied by a $0.20\text{–}0.28\text{ \AA}$ recoil of `Fe6` (`55.93 amu`) toward `Cc` ($2.18\text{–}2.23 \to 1.94\text{–}1.98\text{ \AA}$). Because `H365` already reaches $r_{\rm N_b-H} = 1.10\text{–}1.14\text{ \AA}$ at the TS, its post-TS displacement turns by $\theta_{\rm H} = 95.5^\circ\text{–}110.5^\circ$ as it rides along with the departing $\text{NH}_3$.
3. **Diagnostic contrast with the Control step (`Fe2-brNH2-Fe6H` $\to$ `Fe6NH3`):** Because no N–N bond ruptures, heavy atoms barely move pre-TS ($t_Q = 0.06$, `Fe6` moves $0.019\text{ \AA}$), leaving a symmetric H-transfer TS with $43.4\%$ pure-H inertia ($m_{\rm eff}^{\rm (H)} = 2.3\text{ amu}$).

---

### 2. Exact 1D Quantum Tunneling Along the Coupled MEP vs Frozen-Heavy Limit

Along a 1D reaction coordinate $s$ in mass-weighted units ($\mu \equiv 1\text{ amu}$), the exact quantum transmission coefficient relative to classical TST is:
$$\kappa_{\rm 1D}(T) = \beta e^{\beta V_1} \int_{E_{\min}}^\infty P(E)\,e^{-\beta E}\,dE, \qquad \Delta\Delta G^\ddagger_{\rm tun}(T) = k_B T \ln \kappa_{\rm tun}(T),$$
where $V_1 = V^\ddagger$, $V_2 = V^\ddagger - \Delta E$, and $E_{\min} = \max(0, V_1 - V_2) = 0$ (both pathways are strongly exothermic). We evaluate $P(E)$ by two independent exact quantum methods:
1. **Exact Analytic Asymmetric Eckart Barrier (Eckart 1930):** For $V(s) = A y/(1+y) + B y/(1+y)^2$ with $y = e^{s/L_e}$, $A = V_1 - V_2$, $B = (\sqrt{V_1}+\sqrt{V_2})^2$, and peak curvature $F^\ddagger = (\omega^\ddagger)^2 = 2V_1 V_2/(B L_e^2)$,
   $$P_{\rm Eckart}(E) = \frac{\cosh[2\pi(\alpha_1+\alpha_2)] - \cosh[2\pi(\alpha_1-\alpha_2)]}{\cosh[2\pi(\alpha_1+\alpha_2)] + \cosh(2\pi\delta)},$$
   with $2\pi\alpha_1 = \frac{4\pi}{\hbar\omega^\ddagger}\sqrt{\frac{V_1 V_2 E}{B}}$, $2\pi\alpha_2 = \frac{4\pi}{\hbar\omega^\ddagger}\sqrt{\frac{V_1 V_2 (E+V_2-V_1)}{B}}$, and $2\pi\delta = \pi\sqrt{16 V_1 V_2/(\hbar\omega^\ddagger)^2 - 1}$.
2. **Exact 1D Numerical Schrödinger Scattering Solver (Log-Derivative Riccati Propagation):** Solving $-\frac{\hbar^2}{2}\psi'' + V(s)\psi = E\psi$ backward from outgoing wave $y(s_R) = i k_R$ via exact piecewise-constant hyperbolic/trigonometric Möbius updates tracking $\operatorname{Re}(y)$ and $\ln\operatorname{Im}(y)$ separately (eliminating floating-point cancellation down to $P \sim 10^{-300}$). On Eckart ($V_1=26, V_2=41, \nu^\ddagger=1500\text{ cm}^{-1}$), this reproduces $P_{\rm Eckart}(E)$ from $5.08\times 10^{-18}$ to $0.9998$ with maximum relative error $6.09\times 10^{-5}$.

Applying the numerical Schrödinger solver to the exact finite-width asymmetric cubic-Hermite barrier anchored directly to $(-\Delta s_1, 0, +\Delta s_2)$ ($V(s) = V_1(1 - 3u^2 - 2u^3)$ on $[-\Delta s_1, 0]$ with peak curvature $6V_1/\Delta s_1^2$, and analogously on $[0, \Delta s_2]$) matches analytic Eckart at the same curvature within $0.2\text{–}3.6\%$ across all 7 structures (confirming barrier-shape invariance). Because coupled heavy-atom arc lengths are large ($\Delta s_1 + \Delta s_2 = 9.7\text{–}11.4\text{ amu}^{1/2}\text{\AA}$ in P1; $6.6\text{–}7.9\text{ amu}^{1/2}\text{\AA}$ in P2), the coupled MEP imaginary frequencies are small ($\nu^\ddagger_{\rm MEP} = 270\text{–}321\text{ cm}^{-1}$, $T_c = 62\text{–}74\text{ K}$ in P1; $476\text{–}576\text{ cm}^{-1}$, $T_c = 109\text{–}132\text{ K}$ in P2). Consequently, 1D coupled MEP tunneling is tiny:
- **Pathway 1:** $\kappa_{\rm 1D,MEP}(298.15\text{ K}) = 1.06\text{–}1.18$ ($1.60\text{–}2.06$ even if the barrier is $2\times$ sharper due to a flat $\text{N}_2$ approach plateau).
- **Pathway 2:** $\kappa_{\rm 1D,MEP}(298.15\text{ K}) = 1.26\text{–}1.64$ ($5.58\text{–}21.8$ if $2\times$ sharper).
- By contrast, freezing all heavy atoms ($m_{\rm heavy} \to \infty$) over the H-only arc length gives $\kappa_{\rm H\text{-}only} = 4.3\times 10^5\text{–}7.4\times 10^7$ (P1) and $3.0\times 10^6\text{–}1.4\times 10^7$ (P2) — demonstrating a **$10^5\text{–}10^7$-fold suppression of 1D MEP tunneling by N, Fe, and S inertia**. Because H carries only $2.7\text{–}8.2\%$ of the TS tangent, $\text{H}\to\text{D}$ substitution alters $\nu^\ddagger_{\rm MEP}$ by $<4\%$, yielding $\text{KIE}_{\rm MEP} = 1.003\text{–}1.005$ (P1) and $1.019\text{–}1.042$ (P2).

---

### 3. Multidimensional 2D Corner-Cutting, Instanton Action, and Exact 2D RPI

Because 1D MEP theory forbids heavy–light corner-cutting (Marcus & Coltrin 1977), we project the active core into the orthonormal 2D mass-weighted subspace $(q, Q)$ spanned by the transferring H ($q$) and the collective heavy-atom displacement ($Q$, with $\Delta Q = s_{Q,\rm chord} = 8.09\text{–}9.14\text{ amu}^{1/2}\text{\AA}$ in P1 and $5.38\text{–}5.85\text{ amu}^{1/2}\text{\AA}$ in P2). We test **two independent 2D PES families** to verify model independence:

1. **Model 1 — Heavy-Atom-Gated 2D Eckart-Reorganization PES (`GatedEckart2D`):**
   $$V(q, Q) = [1 - \sigma(q)]\,V_R(Q) + \sigma(q)\,V_P(Q) + B_{\rm H}\,\sigma(q)[1 - \sigma(q)], \qquad \sigma(q) = \frac{1}{1 + e^{-q/L_{\rm H}}},$$
   with $V_R(Q) = \frac{1}{2} F_Q Q^2$ and $V_P(Q) = \Delta E + \frac{1}{2} F_Q (Q - \Delta Q)^2$. This surface possesses **exact closed-form stationary points and gating energetics**:
   - Total reorganization sum $\lambda_Q + B_{\rm H} = (\sqrt{V_1} + \sqrt{V_2})^2$, where $\lambda_Q = \frac{1}{2} F_Q \Delta Q^2 = (\sqrt{E_{\rm gate}^{\rm iso}} + \sqrt{E_{\rm gate}^{\rm iso} - \Delta E})^2$ fixes the exact isoenergetic heavy-atom crossing $V_R(Q_{\rm iso}) = V_P(Q_{\rm iso}) = E_{\rm gate}^{\rm iso} \equiv f_{\rm iso} V_1$.
   - Exact index-1 saddle point at $s^\ddagger = \frac{1}{2} + \frac{\Delta E}{2(\lambda_Q + B_{\rm H})} = \frac{\sqrt{V_1}}{\sqrt{V_1}+\sqrt{V_2}}$, $Q^\ddagger = s^\ddagger \Delta Q$, $q^\ddagger = L_{\rm H}\ln\!\frac{s^\ddagger}{1-s^\ddagger}$, with exact barrier height $V(q^\ddagger, Q^\ddagger) = V_1$ and exact analytic Hessian.
   - We sweep both **(i) fixed 2D saddle curvature** $\nu_{\rm 2D}^\ddagger \in \{1400, 1800\}\text{ cm}^{-1}$ (spanning realistic enzymatic/organometallic M–H $\to$ N–H transfer barriers) and **(ii) fixed geometry-anchored H-jump width** $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$ (matching the shortest fixed-TS-heavy-atom H-jump $\Delta r_{\rm H}^{\rm gated} \approx 0.53\text{ \AA}$) and $L_{\rm H} = 0.20\text{ amu}^{1/2}\text{\AA}$ (full H arc) across $f_{\rm iso} \in [0, 0.80]$.

2. **Model 2 — Calibrated Two-State Harmonic Empirical Valence Bond PES (`CalibratedEVB2D`):**
   $$V_{\rm EVB}(q, Q) = \frac{V_R + V_P}{2} - \sqrt{\left(\frac{V_R - V_P}{2}\right)^2 + \Delta_{\rm el}^2} - V_{\min},$$
   anchored to Dance's full H arc $\Delta q = s_{{\rm H},1} + s_{{\rm H},2}$, heavy chord $\Delta Q$, bare H stretch $\nu_q = 2000\text{ cm}^{-1}$, and calibrated to exact $(V_1, \Delta E, V_{\rm heavy}(Q^\ddagger) = f_{\rm gate} V_1)$.

On these 2D surfaces we compute and cross-verify **four multidimensional tunneling methods**:
- **ZCT:** WKB action along the exact 2D steepest-descent MEP integrated down to $V_R + 0.005$ and $V_P + 0.005\text{ kcal mol}^{-1}$ (zero truncation).
- **LCT:** Exact optimization over straight-line corner-cutting chords connecting the reactant ($V \le E$) and product ($V \le E$) turning curves (48-point Gauss-Legendre quadrature). *(Note: Liu–Truhlar SCT was also evaluated and exhibits its well-known overshoot in the large-curvature regime $|\kappa(s)| t(s) > 1$; LCT, 2D Maupertuis instanton, and direct 2D RPI remain well-behaved and quantitatively consistent.)*
- **Exact 2D Maupertuis–Jacobi Microcanonical Instanton:** Global minimization of the Riemannian action $W_{\rm 2D}(E) = \min_{\gamma:\mathcal{R}_E\to\mathcal{P}_E}\int_\gamma \sqrt{2(V-E)}\,\|d\mathbf{z}\|$ via 16-neighbor Dijkstra initialization followed by continuous L-BFGS-B spline refinement with 12-point Gauss-Legendre sub-quadrature per segment, then exact Kemble thermal integration $\kappa_{\rm 2D}(T) = \beta e^{\beta V_1}\int P_{\rm 2D}(E)e^{-\beta E}\,dE$.
- **Direct Canonical 2D Ring-Polymer Instanton (RPI, Richardson 2018):** Exact damped Newton-Raphson solution of $\nabla S_E[\mathbf{z}_0,\dots,\mathbf{z}_N] = \mathbf{0}$ ($N = 48$, full closed ring $P = 96$ beads), computing both $S_E^{\rm RPI}/\hbar$ and the full 2D fluctuation-determinant rate enhancement:
  $$\kappa_{\rm RPI}(T) = \sqrt{\frac{2\pi P B_P}{\beta\hbar^2}}\,\left[\frac{\prod_{j=1}^{2P-1} \eta_j^{\rm ref}}{\prod_{j=1}^{2P-1} |\eta_j^{\rm inst}|}\right]^{1/2} \exp\!\left(\beta V_1 - \frac{S_E^{\rm RPI}}{\hbar}\right), \qquad B_P = \sum_{k=0}^{P-1} \|\mathbf{z}_{k+1} - \mathbf{z}_k\|^2.$$
  Validated on pure 1D asymmetric Eckart ($V_1=26, V_2=41, \nu^\ddagger=1800\text{ cm}^{-1}, T=298.15\text{ K}$): single negative mode, zero-mode eigenvalue $1.72\times 10^{-11}$, and $\kappa_{\rm RPI} = 916.08$ vs exact Eckart $963.06$ (ratio $0.951$, standard 5% semiclassical accuracy). Across all 2D gated cases, $S_E^{\rm RPI}/\hbar$ agrees with the Legendre transform $\min_E[\beta E + 2W_{\rm 2D}(E)/\hbar]$ to **$0.01\text{–}0.2\%$**, variational inequalities $\kappa_{\rm ZCT} \le \kappa_{\rm LCT} \le \kappa_{\rm 2D}$ hold everywhere, and the exact 2D transverse fluctuation determinant modestly reduces $\kappa_{\rm RPI}$ by $\sim 10\text{–}20\%$ relative to microcanonical $\kappa_{\rm 2D}$.

**Crucial physical result of the 2D instanton trajectories:** In every coupled case, the optimal instanton climbs thermally in $Q$ to $Q_{\rm in} \approx 3.83\text{–}3.94\text{ amu}^{1/2}\text{\AA}$ (Pathway 1, $Q^\ddagger = 4.05$) and $Q_{\rm in} \approx 2.05\text{–}2.17\text{ amu}^{1/2}\text{\AA}$ (Pathway 2, $Q^\ddagger = 2.27\text{–}2.37$), tunnels only $\Delta Q_{\rm tun} = 0.06\text{–}0.30\text{ amu}^{1/2}\text{\AA}$ in the heavy coordinate while H cuts sharply across $q$, and yields:
- At fixed realistic $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$ ($T=298.15\text{ K}$), increasing $f_{\rm iso}$ from $0 \to 0.50 \to 0.80$ reduces $\kappa_{\rm 2D}$ from $875 \to 63.9 \to 17.3$ (RPI: $916 \to 56.4 \to 14.6$) in Pathway 1 and from $2991 \to 164 \to 61.2$ (RPI: $3151 \to 134 \to 46.5$) in Pathway 2 (`35(3/2)`).
- At fixed physical H-jump width ($L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$, sharp gated jump), heavy-atom gating collapses $\kappa_{\rm 2D}$ by **$5\text{–}8$ orders of magnitude**: from $2.9\times 10^7$ ($f_{\rm iso}=0$) down to $80.9$ ($f_{\rm iso}=0.50$) and $4.4$ ($f_{\rm iso}=0.80$) in Pathway 1, and from $1.1\times 10^{11}$ ($f_{\rm iso}=0$) down to $954$ ($f_{\rm iso}=0.50$), $86.3$ ($f_{\rm iso}=0.65$), and $15.5$ ($f_{\rm iso}=0.80$) in Pathway 2.
- **Model independence (`CalibratedEVB2D` cross-check at $f_{\rm gate}=0.55$):** EVB RPI gives $\kappa = 54.0$ ($\Delta\Delta G^\ddagger = 2.36\text{ kcal mol}^{-1}$) for Pathway 1 and $\kappa = 185.9$ ($\Delta\Delta G^\ddagger = 3.10\text{ kcal mol}^{-1}$) for Pathway 2 (`35(1/2)`), matching `GatedEckart2D` ($\kappa = 52.1$, $2.34\text{ kcal mol}^{-1}$ for P1; $\kappa = 173.2$, $3.05\text{ kcal mol}^{-1}$ for P2) within **$0.05\text{ kcal mol}^{-1}$**.

---

### 4. Exact Heavy-Atom-Gating Upper Bound Theorem, Chemical Energetics, and KIE Falsification

**Theorem (PES-Independent Heavy-Atom-Gating Ceiling).** Let $V(\mathbf{q}, \mathbf{Q})$ be any smooth Born–Oppenheimer PES partitioned into light H coordinate(s) $\mathbf{q}$ and heavy-atom coordinates $\mathbf{Q}$, with reactant minimum $0$, saddle height $V^\ddagger$, and adiabatic reactant/product heavy-atom floors $V_R(\mathbf{Q}) = \min_{\mathbf{q}\in\Omega_R} V(\mathbf{q},\mathbf{Q})$ and $V_P(\mathbf{Q}) = \min_{\mathbf{q}\in\Omega_P} V(\mathbf{q},\mathbf{Q})$. Define the **isoenergetic heavy-atom gating threshold**
$$E_{\rm gate}^{\rm iso} \equiv \min_{\mathbf{Q}}\max\!\big(V_R(\mathbf{Q}),\, V_P(\mathbf{Q})\big).$$
For any tunneling path without heavy-atom tunneling ($\Delta\mathbf{Q}_{\rm forb} = \mathbf{0}$), energy conservation requires $E \ge E_{\rm gate}^{\rm iso}$ so that both reactant entry and product exit are classically allowed at the same heavy-atom geometry $\mathbf{Q}$. Even in the singular $m_{\rm H} \to 0$ limit ($P_{\rm H}(E) \equiv 1$ for all $E \ge E_{\rm gate}^{\rm iso}$),
$$\kappa_{\rm tun}^{\rm no\text{-}heavy\text{-}tun}(T) = \beta e^{\beta V^\ddagger}\int_{E_{\rm gate}^{\rm iso}}^\infty P_{\rm H}(E)\,e^{-\beta E}\,dE \;\le\; \exp\!\Big(\beta\big(V^\ddagger - E_{\rm gate}^{\rm iso}\big)\Big) \;\Longleftrightarrow\; \Delta G^\ddagger_{\rm eff}(T) \ge E_{\rm gate}^{\rm iso}.$$
For finite $m_{\rm H} = 1.0078\text{ amu}$, writing $E = E_{\rm gate}^{\rm iso} + \epsilon_{\rm H}$ tightens this to $\kappa_{\rm tun}^{\rm no\text{-}heavy\text{-}tun}(T) \le \kappa_{\rm 1D,H}(T;\, V^\ddagger - E_{\rm gate}^{\rm iso}, \nu_{\rm H}^\ddagger)$, while heavy-atom tunneling below $E_{\rm gate}^{\rm iso}$ adds at most a small factor ($\sim 1.1\text{–}1.5$) because $T_{c,Q} \lesssim 70\text{–}130\text{ K} \ll 298\text{ K}$ (verified directly by our 2D RPI trajectories).

**Chemical bounds on $E_{\rm gate}^{\rm iso}$ directly from Dance's geometries:**
- **Pathway 1:** Stretching the $\text{N}\equiv\text{N}$ triple bond ($D_e = 228\text{ kcal mol}^{-1}$, $\nu = 2359\text{ cm}^{-1}$, $k = 3304\text{ kcal mol}^{-1}\text{\AA}^{-2}$) by $+0.069\text{ \AA}$ alone costs $E_{\rm Morse} = 6.55\text{ kcal mol}^{-1}$ ($25.2\%$ of $V^\ddagger = 26\text{ kcal mol}^{-1}$), before adding Fe–N Pauli crowding, Fe6/Fe7–Cc stretching, and Fe–S deformation; Marcus minimum reorganization is $\lambda_{\min} = (\sqrt{26}+\sqrt{41})^2 = 132.3\text{ kcal mol}^{-1}$.
- **Pathway 2:** Stretching the $\text{N–N}$ single bond ($D_e = 65\text{ kcal mol}^{-1}$, $\nu = 1050\text{ cm}^{-1}$, $k = 655\text{ kcal mol}^{-1}\text{\AA}^{-2}$) by $+0.340\text{ \AA}$ alone costs $E_{\rm Morse} = 18.52\text{ kcal mol}^{-1}$ ($57.9\%$ of $V^\ddagger = 32\text{ kcal mol}^{-1}$), and $\lambda_{\min} = (\sqrt{32}+\sqrt{69})^2 = 195.0\text{ kcal mol}^{-1}$ far exceeds the Fe–H bond dissociation energy ($\sim 60\text{–}70\text{ kcal mol}^{-1}$), confirming that heavy-atom reorganization carries $\gtrsim 55\text{–}70\%$ of the barrier (matching Dance's own qualitative attribution to breaking `Na–Nb` and `Fe6–H`).

**Clarification of Dance's AADH analogy and KIE falsification:**
Dance (2026a, Section 6.6) referenced Masgrau et al. (2006) (AADH, tunneling $\sim 10\text{ kcal mol}^{-1}$ below the barrier top) and estimated barrier reductions in $\text{kcal mol}^{-1}$ directly from $V^\ddagger - E^*$. However, because the transmission probability at the representative tunneling energy $E^*$ is exponentially small ($P(E^*) \approx e^{-2W(E^*)/\hbar}$), the actual effective activation free-energy lowering is strictly smaller:
$$\Delta\Delta G^\ddagger_{\rm tun} \approx (V^\ddagger - E^*) - k_B T \cdot \frac{2W(E^*)}{\hbar} \ll V^\ddagger - E^*.$$
For example, on Eckart ($V_1=34, V_2=64, \nu^\ddagger=1500\text{ cm}^{-1}$), tunneling peaks $10.2\text{ kcal mol}^{-1}$ below the barrier top ($E^* = 23.8\text{ kcal mol}^{-1}$), yet $\kappa = 83.4$, giving $\Delta\Delta G^\ddagger_{\rm tun} = 2.62\text{ kcal mol}^{-1}$ (not $10.2\text{ kcal mol}^{-1}$). Finally, even if one forced $f_{\rm iso} = 0$ (zero heavy-atom gating) and increased $\nu^\ddagger_{\rm H}$ until $k_{\rm quant}(298.15\text{ K}) = 1.0\text{ s}^{-1}$, this requires $\nu^\ddagger_{\rm H} \ge 2540\text{–}2950\text{ cm}^{-1}$ (Pathway 1) and $\ge 3280\text{–}3541\text{ cm}^{-1}$ (Pathway 2), forcing $\text{KIE}_{\rm tun} = 1.98\times 10^3\text{ to }1.98\times 10^4$ — contradicting the measured lack of dramatic $\text{D}_2\text{O}$ shutdown of Mo-nitrogenase turnover (MacArdle & Rees 2022, `PMC9706557`).

## Verification

The standalone verification script `/workspace/submission/PC-008188/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero external files; embeds verbatim active-core coordinates from Dance 2026a `CBIC-27-e70429-s002.pdf`) was executed from `/tmp` with `PYTHONPATH=""`:

```bash
cd /tmp && PYTHONPATH="" python3 /workspace/submission/PC-008188/verify.py
```

Exact observed output (exit code `0`, elapsed `156.95 s`):

```text
================================================================================================
SECTION 1: EXACT MASS-WEIGHTED KINEMATICS & INERTIA DECOMPOSITION (DANCE 2026a SI)
================================================================================================

[P1_47_1/2] V1=26.0, dE=-15.0 kcal/mol | Core N=26 (Full N=490)
  MW arc (core): s1=6.719, s2=4.713, s1+s2=11.433, chord=9.250 amu^(1/2)*A [Full model: s1=7.247, s2=7.285]
  H vs Heavy (core): sH(R->TS)=0.770, sH(TS->P)=0.823, sQ(R->TS)=6.675, sQ(R->P)=9.136 | sQ/sH(R->TS)=8.67 | t_Q=0.64 | ang_H=49.4 deg
  R->TS inertia (% of s1^2): H366= 1.31%, allH= 1.49%, N= 65.2%, Fe= 14.4%, S= 18.7% | m_eff^(H)=76.8 amu
  TS tangent (% of t_hat^2): H366= 2.91%, allH= 5.16%, N= 39.4%, Fe= 31.4%, S= 22.7% | m_eff_tan=34.6 amu | kappa_path=0.316
  Bonds: Fe144-H366=1.502->1.789->2.774 A | N422-H366=2.796->1.308->1.033 A | D-A=3.938->2.891->3.217 A | ang(D-H-A)=130.3->137.4->106.1 deg | dr_H_gated=0.525 A
  P1 secondary: S2B-H368=1.366->1.369->2.202 A (untransferred at TS!) | Na-Nb=1.112->1.181->1.326 A

[P1_35_3/2] V1=28.0, dE=-14.0 kcal/mol | Core N=25 (Full N=490)
  MW arc (core): s1=5.015, s2=4.684, s1+s2=9.700, chord=8.209 amu^(1/2)*A [Full model: s1=5.271, s2=6.867]
  H vs Heavy (core): sH(R->TS)=0.688, sH(TS->P)=0.773, sQ(R->TS)=4.968, sQ(R->P)=8.087 | sQ/sH(R->TS)=7.23 | t_Q=0.53 | ang_H=30.4 deg
  R->TS inertia (% of s1^2): H366= 1.88%, allH= 1.93%, N= 80.4%, Fe=  9.2%, S=  8.1% | m_eff^(H)=53.6 amu
  TS tangent (% of t_hat^2): H366= 2.99%, allH= 4.46%, N= 53.8%, Fe= 24.7%, S= 16.0% | m_eff_tan=33.7 amu | kappa_path=0.307
  Bonds: Fe144-H366=1.473->1.812->2.790 A | N422-H366=2.542->1.332->1.029 A | D-A=3.802->2.987->3.231 A | ang(D-H-A)=141.0->143.1->106.1 deg | dr_H_gated=0.610 A
  P1 secondary: S2B-H368=1.364->1.377->2.339 A (untransferred at TS!) | Na-Nb=1.114->1.165->1.329 A

[P1_47_3/2] V1=29.0, dE=-14.0 kcal/mol | Core N=24 (Full N=490)
  MW arc (core): s1=6.080, s2=4.289, s1+s2=10.369, chord=9.005 amu^(1/2)*A [Full model: s1=6.480, s2=7.324]
  H vs Heavy (core): sH(R->TS)=0.634, sH(TS->P)=0.784, sQ(R->TS)=6.047, sQ(R->P)=8.907 | sQ/sH(R->TS)=9.54 | t_Q=0.62 | ang_H=41.1 deg
  R->TS inertia (% of s1^2): H366= 1.09%, allH= 1.11%, N= 66.9%, Fe= 15.0%, S= 16.6% | m_eff^(H)=92.7 amu
  TS tangent (% of t_hat^2): H366= 2.69%, allH= 4.84%, N= 45.7%, Fe= 28.4%, S= 20.1% | m_eff_tan=37.4 amu | kappa_path=0.256
  Bonds: Fe144-H366=1.486->1.774->2.744 A | N422-H366=2.480->1.332->1.030 A | D-A=3.777->2.931->3.207 A | ang(D-H-A)=143.3->140.9->107.5 deg | dr_H_gated=0.556 A
  P1 secondary: S2B-H368=1.364->1.364->2.272 A (untransferred at TS!) | Na-Nb=1.113->1.177->1.327 A

[P2_35_1/2] V1=34.0, dE=-30.0 kcal/mol | Core N=25 (Full N=491)
  MW arc (core): s1=2.275, s2=4.368, s1+s2=6.643, chord=5.538 amu^(1/2)*A [Full model: s1=2.566, s2=4.826]
  H vs Heavy (core): sH(R->TS)=0.799, sH(TS->P)=1.101, sQ(R->TS)=2.130, sQ(R->P)=5.384 | sQ/sH(R->TS)=2.67 | t_Q=0.27 | ang_H=95.5 deg
  R->TS inertia (% of s1^2): H365=12.33%, allH=12.74%, N= 26.1%, Fe= 54.8%, S=  5.6% | m_eff^(H)=8.2 amu
  TS tangent (% of t_hat^2): H365= 8.20%, allH= 9.66%, N= 53.4%, Fe= 33.1%, S=  3.3% | m_eff_tan=12.3 amu | kappa_path=0.492
  Bonds: Fe145-H365=1.508->1.754->2.792 A | N373-H365=2.153->1.143->1.023 A | D-A=1.898->1.939->2.100 A | ang(D-H-A)=59.4->81.1->39.1 deg | dr_H_gated=0.256 A
  P2 heavy-bond rupture: Na-Nb=1.382->1.698->2.679 A | Cc-Fe6=2.181->1.983->2.003 A

[P2_35_3/2] V1=32.0, dE=-37.0 kcal/mol | Core N=25 (Full N=491)
  MW arc (core): s1=2.822, s2=4.992, s1+s2=7.814, chord=5.955 amu^(1/2)*A [Full model: s1=3.162, s2=5.509]
  H vs Heavy (core): sH(R->TS)=0.830, sH(TS->P)=1.058, sQ(R->TS)=2.698, sQ(R->P)=5.854 | sQ/sH(R->TS)=3.25 | t_Q=0.26 | ang_H=110.5 deg
  R->TS inertia (% of s1^2): H365= 8.64%, allH= 8.93%, N= 23.7%, Fe= 60.8%, S=  5.5% | m_eff^(H)=11.7 amu
  TS tangent (% of t_hat^2): H365= 5.35%, allH= 7.34%, N= 57.8%, Fe= 31.6%, S=  2.7% | m_eff_tan=18.8 amu | kappa_path=0.576
  Bonds: Fe145-H365=1.515->1.804->2.648 A | N373-H365=2.228->1.130->1.025 A | D-A=1.903->1.988->2.074 A | ang(D-H-A)=57.4->81.8->46.1 deg | dr_H_gated=0.293 A
  P2 heavy-bond rupture: Na-Nb=1.363->1.716->2.748 A | Cc-Fe6=2.231->1.953->2.079 A

[P2_47_3/2] V1=32.0, dE=-37.0 kcal/mol | Core N=25 (Full N=491)
  MW arc (core): s1=2.923, s2=5.024, s1+s2=7.947, chord=5.959 amu^(1/2)*A [Full model: s1=3.149, s2=5.391]
  H vs Heavy (core): sH(R->TS)=0.848, sH(TS->P)=1.100, sQ(R->TS)=2.797, sQ(R->P)=5.826 | sQ/sH(R->TS)=3.30 | t_Q=0.26 | ang_H=101.0 deg
  R->TS inertia (% of s1^2): H365= 8.42%, allH= 9.40%, N= 26.5%, Fe= 55.5%, S=  7.5% | m_eff^(H)=12.0 amu
  TS tangent (% of t_hat^2): H365= 6.13%, allH= 8.50%, N= 58.7%, Fe= 29.5%, S=  2.3% | m_eff_tan=16.4 amu | kappa_path=0.596
  Bonds: Fe145-H365=1.530->1.811->2.752 A | N373-H365=2.240->1.101->1.024 A | D-A=1.890->2.004->2.058 A | ang(D-H-A)=56.5->83.2->38.9 deg | dr_H_gated=0.282 A
  P2 heavy-bond rupture: Na-Nb=1.375->1.703->2.721 A | Cc-Fe6=2.224->1.943->2.070 A

[CTRL_47_1] V1=21.0, dE=-26.0 kcal/mol | Core N=23 (Full N=486)
  MW arc (core): s1=1.935, s2=5.747, s1+s2=7.681, chord=6.227 amu^(1/2)*A [Full model: s1=2.667, s2=6.885]
  H vs Heavy (core): sH(R->TS)=1.275, sH(TS->P)=1.200, sQ(R->TS)=1.455, sQ(R->P)=5.763 | sQ/sH(R->TS)=1.14 | t_Q=0.06 | ang_H=35.3 deg
  R->TS inertia (% of s1^2): H367=43.43%, allH=45.71%, N=  5.2%, Fe= 23.5%, S= 25.4% | m_eff^(H)=2.3 amu
  TS tangent (% of t_hat^2): H367=43.85%, allH=45.72%, N=  4.7%, Fe= 30.9%, S= 18.5% | m_eff_tan=2.3 amu | kappa_path=0.487
  Bonds: Fe145-H367=1.502->1.530->2.626 A | N370-H367=2.556->1.549->1.022 A | D-A=1.984->2.025->2.090 A | ang(D-H-A)=50.8->82.2->48.3 deg | dr_H_gated=0.524 A

================================================================================================
SECTION 2: EXACT 1D QUANTUM TUNNELING (SCHRODINGER VALIDATION & COUPLED MEP VS PURE-H)
================================================================================================
  1D Schrodinger vs Analytic Eckart (P = 5e-18 to 0.99): max_rel_err = 6.09e-05 [PASS]

  1D Coupled Active-Core MEP vs Frozen-Heavy Pure-H Limit at T = 298.15 K:
  State       nu_Hrm  Tc(K)  SchHrm  EckHrm   Eck5%   Eck2x  KIEMEP | nuHarc     k_Harc   Suppress
  P1_47_1/2      270   61.8   1.057   1.076   1.117   1.603   1.003 |   2384   4.34e+05   3.88e+05
  P1_35_3/2      321   73.6   1.105   1.109   1.178   2.055   1.005 |   2669   1.47e+07   1.25e+07
  P1_47_3/2      310   70.9   1.083   1.101   1.159   1.898   1.004 |   2790   7.35e+07   6.34e+07
  P2_35_1/2      576  132.0   1.414   1.414   1.640  21.817   1.042 |   2375   1.35e+07   8.25e+06
  P2_35_3/2      486  111.2   1.281   1.273   1.414   6.077   1.019 |   2385   7.34e+06   5.19e+06
  P2_47_3/2      476  109.0   1.268   1.260   1.397   5.578   1.021 |   2312   3.03e+06   2.17e+06
  CTRL_47_1      447  102.4   1.182   1.226   1.264   2.934   1.076 |   1485   3.57e+01   2.82e+01

================================================================================================
SECTION 3: MULTIDIMENSIONAL 2D CORNER-CUTTING (ZCT, LCT, 2D INSTANTON, DIRECT 2D RPI, EVB)
================================================================================================
  3A. Exact 2D RPI Validation on Asymmetric Eckart (V1=26, V2=41, nu=1800, T=298.15 K):
      S_RPI/hbar=39.9432, ev_zero=1.72e-11, nneg=1 | kappa_RPI=916.08 vs Exact Eckart=963.06 (ratio=0.951) [PASS]

  3B. Coupled 2D Tunneling Hierarchy at Fixed Saddle Curvature nu_2D# = 1800 cm^-1 (T = 298.15 K):

  [P1_47_1/2] V1=26, dE=-15 kcal/mol, dQ_core=9.136 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00   874.85   874.85   874.85   4.01   916.08  39.943  39.983   88.07  0.00-> 0.00
   0.30   7.80   119.88   140.98   143.23   2.94   129.03  41.522  41.557   18.23  3.83-> 3.89
   0.50  13.00    54.12    63.39    63.93   2.46    56.42  42.149  42.216    9.18  3.88-> 3.97
   0.65  16.90    29.27    33.61    34.24   2.09    29.49  42.612  42.617    5.54  3.91-> 4.02
   0.80  20.80    15.17    16.98    17.33   1.69    14.60  43.070  43.066    3.25  3.94-> 4.06

  [P2_35_3/2] V1=32, dE=-37 kcal/mol, dQ_core=5.854 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00  2991.28  2991.28  2991.28   4.74  3150.50  48.933  48.952  267.24  0.00-> 0.00
   0.30   9.60   223.68   323.26   330.47   3.44   286.96  50.980  51.019   34.06  2.13-> 2.28
   0.50  16.00   116.13   159.08   163.67   3.02   133.82  51.602  51.581   17.65  2.15-> 2.35
   0.65  20.80    73.93    95.54    98.77   2.72    77.19  52.043  52.086   10.52  2.16-> 2.40
   0.80  25.60    49.27    58.96    61.15   2.44    46.46  52.458  52.438    6.14  2.17-> 2.45

  [P2_35_1/2] V1=34, dE=-30 kcal/mol, dQ_core=5.384 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00  3910.57  3910.57  3910.57   4.90  4125.36  52.073  52.102  343.31 -0.00->-0.00
   0.30  10.20   310.63   414.52   408.20   3.56   369.57  54.140  54.266   40.96  2.05-> 2.21
   0.50  17.00   152.57   197.70   203.13   3.15   166.23  54.798  54.770   20.98  2.06-> 2.28
   0.65  22.10    94.70   117.48   120.48   2.84    94.54  55.258  55.311   12.12  2.07-> 2.32
   0.80  27.20    61.88    72.75    74.67   2.56    57.04  55.681  55.679    7.01  2.07-> 2.37

  3C. Geometry-Anchored 2D Instanton (Fixed Physical H-Jump Width L_H, T = 298.15 K):

  P1_47_1/2 gated L_H=0.15:
    f_iso=0.00 (Eg= 0.00, nu2D#= 2906 cm^-1): kappa_2D=   2.94e+07 (ddG=10.19 kcal/mol) | KIE_2D= 2177.54
    f_iso=0.30 (Eg= 7.80, nu2D#= 2191 cm^-1): kappa_2D=   1.79e+03 (ddG= 4.44 kcal/mol) | KIE_2D=   57.29
    f_iso=0.50 (Eg=13.00, nu2D#= 1851 cm^-1): kappa_2D=   8.09e+01 (ddG= 2.60 kcal/mol) | KIE_2D=   10.20
    f_iso=0.65 (Eg=16.90, nu2D#= 1560 cm^-1): kappa_2D=   1.51e+01 (ddG= 1.61 kcal/mol) | KIE_2D=    3.93
    f_iso=0.80 (Eg=20.80, nu2D#= 1223 cm^-1): kappa_2D=   4.43e+00 (ddG= 0.88 kcal/mol) | KIE_2D=    1.95

  P1_47_1/2 H-arc L_H=0.20:
    f_iso=0.00 (Eg= 0.00, nu2D#= 2180 cm^-1): kappa_2D=   4.89e+04 (ddG= 6.40 kcal/mol) | KIE_2D=  722.82
    f_iso=0.30 (Eg= 7.80, nu2D#= 1645 cm^-1): kappa_2D=   5.43e+01 (ddG= 2.37 kcal/mol) | KIE_2D=   10.37
    f_iso=0.50 (Eg=13.00, nu2D#= 1393 cm^-1): kappa_2D=   1.06e+01 (ddG= 1.40 kcal/mol) | KIE_2D=    3.60
    f_iso=0.65 (Eg=16.90, nu2D#= 1181 cm^-1): kappa_2D=   4.57e+00 (ddG= 0.90 kcal/mol) | KIE_2D=    2.13
    f_iso=0.80 (Eg=20.80, nu2D#=  946 cm^-1): kappa_2D=   2.46e+00 (ddG= 0.53 kcal/mol) | KIE_2D=    1.49

  P2_35_3/2 gated L_H=0.15:
    f_iso=0.00 (Eg= 0.00, nu2D#= 3445 cm^-1): kappa_2D=   1.09e+11 (ddG=15.06 kcal/mol) | KIE_2D= 9565.94
    f_iso=0.30 (Eg= 9.60, nu2D#= 2437 cm^-1): kappa_2D=   6.05e+04 (ddG= 6.52 kcal/mol) | KIE_2D=  313.88
    f_iso=0.50 (Eg=16.00, nu2D#= 2069 cm^-1): kappa_2D=   9.54e+02 (ddG= 4.06 kcal/mol) | KIE_2D=   39.39
    f_iso=0.65 (Eg=20.80, nu2D#= 1774 cm^-1): kappa_2D=   8.63e+01 (ddG= 2.64 kcal/mol) | KIE_2D=    9.93
    f_iso=0.80 (Eg=25.60, nu2D#= 1466 cm^-1): kappa_2D=   1.55e+01 (ddG= 1.63 kcal/mol) | KIE_2D=    3.55

  P2_35_3/2 H-arc L_H=0.20:
    f_iso=0.00 (Eg= 0.00, nu2D#= 2584 cm^-1): kappa_2D=   5.84e+07 (ddG=10.60 kcal/mol) | KIE_2D=13372.78
    f_iso=0.30 (Eg= 9.60, nu2D#= 1836 cm^-1): kappa_2D=   4.49e+02 (ddG= 3.62 kcal/mol) | KIE_2D=   41.44
    f_iso=0.50 (Eg=16.00, nu2D#= 1571 cm^-1): kappa_2D=   3.90e+01 (ddG= 2.17 kcal/mol) | KIE_2D=    7.92
    f_iso=0.65 (Eg=20.80, nu2D#= 1368 cm^-1): kappa_2D=   1.16e+01 (ddG= 1.45 kcal/mol) | KIE_2D=    3.51
    f_iso=0.80 (Eg=25.60, nu2D#= 1168 cm^-1): kappa_2D=   5.15e+00 (ddG= 0.97 kcal/mol) | KIE_2D=    2.08

  CTRL_47_1 H-arc L_H=0.27:
    f_iso=0.00 (Eg= 0.00, nu2D#= 1562 cm^-1): kappa_2D=   5.91e+01 (ddG= 2.42 kcal/mol) | KIE_2D=   13.07
    f_iso=0.30 (Eg= 6.30, nu2D#= 1111 cm^-1): kappa_2D=   4.19e+00 (ddG= 0.85 kcal/mol) | KIE_2D=    2.12
    f_iso=0.50 (Eg=10.50, nu2D#=  966 cm^-1): kappa_2D=   2.76e+00 (ddG= 0.60 kcal/mol) | KIE_2D=    1.64
    f_iso=0.65 (Eg=13.65, nu2D#=  861 cm^-1): kappa_2D=   2.19e+00 (ddG= 0.46 kcal/mol) | KIE_2D=    1.42
    f_iso=0.80 (Eg=16.80, nu2D#=  764 cm^-1): kappa_2D=   1.84e+00 (ddG= 0.36 kcal/mol) | KIE_2D=    1.28

  3D. Independent 2D PES Cross-Check (Two-State EVB using Dance's Full H Arc sH1+sH2, T = 298.15 K):
  [P1_47_1/2] dq_arc=1.593, dQ=9.136, V1=26, dE=-15:
    f_gate=0.40 (nu2D#= 1751 cm^-1): kappa_EVB_RPI=  373.78 (ddG=3.51 kcal/mol, S=40.65, Q:4.03->4.10)
    f_gate=0.55 (nu2D#= 1568 cm^-1): kappa_EVB_RPI=   53.98 (ddG=2.36 kcal/mol, S=42.68, Q:4.13->4.21)
    f_gate=0.70 (nu2D#= 1369 cm^-1, near/above Tc): kappa_Eck=  8.37 (ddG=1.26 kcal/mol)
    f_gate=0.85 (nu2D#= 1135 cm^-1, near/above Tc): kappa_Eck=  3.37 (ddG=0.72 kcal/mol)
  [P2_35_1/2] dq_arc=1.900, dQ=5.384, V1=34, dE=-30:
    f_gate=0.40 (nu2D#= 1774 cm^-1): kappa_EVB_RPI= 2499.01 (ddG=4.64 kcal/mol, S=52.40, Q:2.20->2.36)
    f_gate=0.55 (nu2D#= 1606 cm^-1): kappa_EVB_RPI=  185.88 (ddG=3.10 kcal/mol, S=55.11, Q:2.26->2.45)
    f_gate=0.70 (nu2D#= 1435 cm^-1, near/above Tc): kappa_Eck= 12.71 (ddG=1.51 kcal/mol)
    f_gate=0.85 (nu2D#= 1256 cm^-1, near/above Tc): kappa_Eck=  4.67 (ddG=0.91 kcal/mol)

  3E. Enzyme-Turnover Temperature Dependence (293.15 - 310.15 K, f_iso = 0.55, nu_2D# = 1400 & 1800 cm^-1):
  [P1_47_1/2] nu_2D#=1400 cm^-1 (Tc=320.6 K):
    T=293.15 K: kappa_2D(H)=  11.33 (ddG=1.41 kcal/mol) | kappa_2D(D)=  3.12 | KIE_2D= 3.63
    T=298.15 K: kappa_2D(H)=  10.19 (ddG=1.38 kcal/mol) | kappa_2D(D)=  2.98 | KIE_2D= 3.41
    T=303.15 K: kappa_2D(H)=   9.23 (ddG=1.34 kcal/mol) | kappa_2D(D)=  2.86 | KIE_2D= 3.23
    T=310.15 K: kappa_2D(H)=   8.12 (ddG=1.29 kcal/mol) | kappa_2D(D)=  2.71 | KIE_2D= 3.00
  [P1_47_1/2] nu_2D#=1800 cm^-1 (Tc=412.2 K):
    T=293.15 K: kappa_2D(H)=  62.17 (ddG=2.41 kcal/mol) | kappa_2D(D)=  7.38 | KIE_2D= 8.42
    T=298.15 K: kappa_2D(H)=  52.10 (ddG=2.34 kcal/mol) | kappa_2D(D)=  6.78 | KIE_2D= 7.69
    T=303.15 K: kappa_2D(H)=  44.13 (ddG=2.28 kcal/mol) | kappa_2D(D)=  6.26 | KIE_2D= 7.05
    T=310.15 K: kappa_2D(H)=  35.55 (ddG=2.20 kcal/mol) | kappa_2D(D)=  5.64 | KIE_2D= 6.30
  [P2_35_3/2] nu_2D#=1400 cm^-1 (Tc=320.6 K):
    T=293.15 K: kappa_2D(H)=  16.73 (ddG=1.64 kcal/mol) | kappa_2D(D)=  3.62 | KIE_2D= 4.62
    T=298.15 K: kappa_2D(H)=  14.54 (ddG=1.59 kcal/mol) | kappa_2D(D)=  3.42 | KIE_2D= 4.25
    T=303.15 K: kappa_2D(H)=  12.77 (ddG=1.53 kcal/mol) | kappa_2D(D)=  3.25 | KIE_2D= 3.93
    T=310.15 K: kappa_2D(H)=  10.82 (ddG=1.47 kcal/mol) | kappa_2D(D)=  3.04 | KIE_2D= 3.56
  [P2_35_3/2] nu_2D#=1800 cm^-1 (Tc=412.2 K):
    T=293.15 K: kappa_2D(H)= 181.86 (ddG=3.03 kcal/mol) | kappa_2D(D)= 10.43 | KIE_2D=17.43
    T=298.15 K: kappa_2D(H)= 140.33 (ddG=2.93 kcal/mol) | kappa_2D(D)=  9.31 | KIE_2D=15.07
    T=303.15 K: kappa_2D(H)= 110.19 (ddG=2.83 kcal/mol) | kappa_2D(D)=  8.38 | KIE_2D=13.15
    T=310.15 K: kappa_2D(H)=  80.70 (ddG=2.71 kcal/mol) | kappa_2D(D)=  7.33 | KIE_2D=11.01

================================================================================================
SECTION 4: HEAVY-ATOM-GATING UPPER BOUND, MORSE ESTIMATES, KIE FALSIFICATION & TURNOVER
================================================================================================
  4A. Chemical heavy-atom stretch benchmarks:
      P1 N===N stretch (+0.069 A): k=3304 kcal/(mol*A^2), E_Morse = 6.55 kcal/mol (25.2% of V#=26); Marcus lam_min = 132.3 kcal/mol
      P2 N-N   stretch (+0.340 A): k=655 kcal/(mol*A^2), E_Morse = 18.52 kcal/mol (57.9% of V#=32); Marcus lam_min = 195.0 kcal/mol

  4B. Turnover Comparison at T = 298.15 K (k_B*T/h = 6.212e+12 s^-1, k_exp = 1.0 s^-1 -> dG#_exp = 17.45 kcal/mol):
  Pathway / State   V#  k_TST(s^-1)      k_req  k_2D(1800)  k_quant(s^-1)   k_q+ZPE(2)  Gap(dec)
  P1_47_1/2        26    5.434e-07   1.84e+06        52.1      2.831e-05    8.279e-04      4.55
  P1_35_3/2        28    1.858e-08   5.38e+07        66.3      1.233e-06    3.604e-05      5.91
  P1_47_3/2        29    3.436e-09   2.91e+08        66.4      2.281e-07    6.670e-06      6.64
  P2_35_3/2        32    2.173e-11   4.60e+10       140.3      3.050e-09    8.918e-08      8.52
  P2_47_3/2        32    2.173e-11   4.60e+10       138.3      3.007e-09    8.792e-08      8.52
  P2_35_1/2        34    7.432e-13   1.35e+12       173.2      1.287e-10    3.764e-09      9.89
  CTRL_47_1        21    2.513e-03   3.98e+02       133.1      3.344e-01    9.778e+00      0.48

  4C. KIE Falsification Bound (Pure-H Zero-Gating Limit Required to Reach k_quant = 1.0 s^-1 at 298.15 K):
      P1 47(1/2) [V#=26, dE=-15]: requires pure-H nu# >=   2540 cm^-1 (Tc=  582 K) -> forces KIE_tun =   1.98e+03
      P1 47(3/2) [V#=29, dE=-14]: requires pure-H nu# >=   2950 cm^-1 (Tc=  675 K) -> forces KIE_tun =   6.25e+03
      P2 35(3/2) [V#=32, dE=-37]: requires pure-H nu# >=   3280 cm^-1 (Tc=  751 K) -> forces KIE_tun =   1.38e+04
      P2 35(1/2) [V#=34, dE=-30]: requires pure-H nu# >=   3541 cm^-1 (Tc=  811 K) -> forces KIE_tun =   1.98e+04

================================================================================================
ALL VERIFICATION CHECKS PASSED (elapsed: 156.95 s)
================================================================================================
```

## Sources

Only sources actually opened (full text or verified EuropePMC/OpenAlex abstract and bibliographic record) during this investigation are listed below; standard analytical tunneling frameworks (Eckart 1930 barrier, Marcus–Coltrin corner-cutting, ZCT/LCT) and secondary citations from Dance (2026a) are referenced by name in the text without listing unopened paywalled articles here:

1. **Dance, I. (2026a).** *A Proposed Complete-Cycle Mechanism for Conversion of N2 to NH3 by Mo-Nitrogenase.* ChemBioChem **27**, e70429. DOI: `10.1002/cbic.70429` | URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC13398036/> (full article text, Scheme 1, Figures 8–9, and Supporting Information `CBIC-27-e70429-s001.pdf` and `CBIC-27-e70429-s002.pdf` extracted text and Cartesian coordinates opened in full).
2. **Dance, I. (2026b).** *Explorations of the Hydrogenation of D2 by Nitrogenase.* ChemBioChem **27**, e70570. DOI: `10.1002/cbic.70570` | URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC13717048/> (full article text and SI `CBIC-27-e70570-s001.pdf` opened in full).
3. **MacArdle, S. G. & Rees, D. C. (2022).** *Solvent Deuterium Isotope Effects of Substrate Reduction by Nitrogenase from Azotobacter vinelandii.* J. Am. Chem. Soc. (2022). DOI: `10.1021/jacs.2c07574` | URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC9706557/> (full text XML opened via EuropePMC; confirms total product-formation rate is largely insensitive to $\text{D}_2\text{O}$, with H/D incorporation isotope effects $1.4\pm 0.05$ for $\text{C}_2\text{H}_4$, $4.2\pm 0.1$ for $\text{H}_2$, and $4.4\pm 0.1$ for $\text{CH}_4$).
4. **Dance, I. (2024a).** *The activating capture of N2 at the active site of Mo–nitrogenase.* Dalton Transactions **53**, 14193–14211. DOI: `10.1039/d4dt01866d` | URL: <https://doi.org/10.1039/d4dt01866d> (abstract and bibliographic record opened via OpenAlex/EuropePMC; full text paywalled).
5. **Dance, I. (2024b).** *The mechanism of Mo-nitrogenase: from N2 capture to first release of NH3.* Dalton Transactions **53**, 19360–19377. DOI: `10.1039/d4dt02606c` | URL: <https://doi.org/10.1039/d4dt02606c> (abstract and bibliographic record opened via EuropePMC; full text paywalled).
6. **Harris, D. F., Badalyan, A., & Seefeldt, L. C. (2022).** *Mechanistic Insights into Nitrogenase FeMo-Cofactor Catalysis Through a Steady-State Kinetic Model.* Biochemistry **61**, 2131–2137. DOI: `10.1021/acs.biochem.2c00415` | URL: <https://doi.org/10.1021/acs.biochem.2c00415> (abstract opened via EuropePMC; verifies $k = 1 \pm 0.1\text{ s}^{-1}$ for bound $\text{N}_2$ reduction; also cited in `PMC13398036`).
7. **Masgrau, L., Roujeinikova, A., Johannissen, L. O., et al. (2006).** *Atomic Description of an Enzyme Reaction Dominated by Proton Tunneling.* Science **312**, 237–241. DOI: `10.1126/science.1126002` | URL: <https://doi.org/10.1126/science.1126002> (abstract opened via EuropePMC; verifies $\sim 0.6\text{ \AA}$ AADH proton tunneling benchmark cited by Dance 2026a).
8. **Richardson, J. O. (2018).** *Perspective: Ring-polymer instanton theory.* J. Chem. Phys. **148**, 200901. DOI: `10.1063/1.5028352` | URL: <https://doi.org/10.1063/1.5028352> (abstract opened via EuropePMC; ring-polymer instanton theory).

## Comparison with known results

1. **Earlier Physics Commons Submissions:** GitHub API searches of `OpenRSI-Foundation/physics-commons` for both `"PC-8188"` and `"PC-008188"` (plus web search) confirmed **zero earlier submissions** or partial solutions.
2. **Comparison with Dance (2024a, 2024b, 2026a, 2026b):**
   - Dance (2024a, `10.1039/d4dt01866d`) qualitatively separated H-atom and heavy-atom components along an N$_2$-capture trajectory, and Dance (2026a, `PMC13398036`; 2026b, `PMC13717048`) left quantitative tunneling rates as an explicit open question while noting that heavy-atom motion of N/S/Fe may diminish tunneling and suggesting H tunneling might still be more influential than his crude AADH-based heuristic (which yielded a $\sim 4\text{ kcal mol}^{-1}$ estimate only for the second $\text{NH}_3$ formation step `Fe2-brNH2-Fe6H -> Fe6NH3`, here verified as our Control step).
   - **What is genuinely new here:** (i) First exact Eckart-frame mass-weighted inertia decompositions across all published spin/broken-symmetry states of both pathways and the control step (revealing $98.1\text{–}98.9\%$ heavy-atom inertia and untransferred `S2BH` at the TS in Pathway 1, $87.3\text{–}91.1\%$ Fe/N/S inertia and $\theta_{\rm H} > 95^\circ$ passenger deflection in Pathway 2, vs $43.4\%$ pure-H inertia and $t_Q=0.06$ in the Control step — plus identifying the p.299 SI duplicate erratum for Pathway 2 `47, S=1/2`); (ii) first quantitative 1D exact Schrödinger/Eckart and 2D coupled corner-cutting instanton/RPI/LCT/EVB transmission coefficients $\kappa_{\rm tun}(T)$ and H/D KIEs at $293\text{–}310\text{ K}$; (iii) correcting the conflation of representative tunneling depth $V^\ddagger - E^*$ with effective free-energy lowering $\Delta\Delta G^\ddagger_{\rm tun}$; and (iv) proving via the PES-independent Heavy-Atom-Gating Ceiling and KIE falsification bound that H-atom tunneling yields only $\kappa_{\rm 2D} \sim 5\text{–}80$ ($\Delta\Delta G^\ddagger \approx 0.9\text{–}2.6\text{ kcal mol}^{-1}$) for Pathway 1 and $\sim 11\text{–}203$ ($\Delta\Delta G^\ddagger \approx 1.4\text{–}3.2\text{ kcal mol}^{-1}$) for Pathway 2 — leaving $4.6\text{–}6.6$ (P1) and $8.5\text{–}9.9$ (P2) orders of magnitude unresolved against experimental $1\text{ s}^{-1}$ turnover (Harris et al. 2022; cited with Harris et al. 2025 in Dance 2026a, `PMC13398036`).
3. **Remaining Open Computational Work:** Full 490-atom DFT Hessian calculations (to obtain exact ab initio $\omega^\ddagger$ and $\Delta\text{ZPE}^\ddagger$), on-the-fly ab initio DFT/QM-MM ring-polymer instanton or VTST-SCT/$\mu$OMT calculations along Dance's exact PBE/DNP surface, and independent multi-functional / QM-MM re-evaluation of the classical barrier heights (as also urged by Dance 2026a, Section 7.3) remain open.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-127 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
