# Summary of Round-2 Revisions for PC-000490 (Issue #11572)

This document summarizes how every Round-2 reviewer request on Physics Commons Issue `#11572` (`<!-- pc-intake:revision-2 -->`) has been addressed in the revised `SOLUTION.md` and `verify.py`, listing withdrawn/corrected claims, newly proved theorems, exact old vs. new numbers, bibliographic fixes, and exact synchronization blocks for Issue `#11572` and parent `PC-000490/README.md`. All calculations are reproduced by `/workspace/submission/PC-000490/verify.py` (Python 3 stdlib + `numpy` + `scipy`, no network, deterministic seed `20260490`, runtime $\approx 5.63\text{ s}$, exit status `0`).

---

## Round-2 Reviewer Request 1: Correct Static Non-Identifiability Claim (Theorem 1 & Result) and Include Static Internal Atomic Coordinates (Diffraction)

> *Reviewer request:* "1. Please correct the static non-identifiability claim (Theorem 1 and the Result): static internal atomic coordinates, measurable by diffraction, are not invariant under your basis mixing even though C55 is (they differ between two bases with the same Schur complement), so either include them in the identifiability analysis or restrict the claim to observables derived from the strain-only free energy and drop the statement that no single-composition static measurement can separate the excitonic and optical-phonon sectors."

### Claims Withdrawn / Corrected
- **Dropped:** The overbroad statement that "no single-composition static measurement can separate $\psi_e$ from $\mathbf{Q}$" (and the claim that *all* single-composition static equilibrium observables are $GL(N+1,\mathbb{R})$-invariant).
- **Done BOTH rigorously:**
  1. **Theorem 1a (Strain-Only $GL(N+1,\mathbb{R})$ Invariance):** Restricted exact $GL(N+1,\mathbb{R})$ invariance strictly to observables derived solely from the **strain-only effective free energy** $F_{\text{eff}}(\varepsilon_5; T) = \frac{1}{2}C_{55}(T)\varepsilon_5^2$ ($C_{55}(T)$, $S'_{11}(T)$, $T_c$, $\varepsilon_5(T)$, $\Delta C_p(T)$, $\eta(\varepsilon_5, T)$, and pure shear-stress susceptibility $\chi_{\varepsilon\sigma} = 1/C_{55}(T)$).
  2. **Theorem 1b (New — Static Internal Atomic Coordinates via Diffraction):** Explicitly included the physical $B_{2g}$ internal atomic coordinates $\mathbf{Q} \in \mathbb{R}^N$ (measurable by X-ray, neutron, or electron diffraction) via the internal-strain ratio $\mathbf{r}(T) = \mathbf{Q}_{\text{eq}}(\varepsilon_5, T)/\varepsilon_5 = \Pi_Q M(T)^{-1}\boldsymbol{\Lambda} = D_O^{-1}\boldsymbol{\Lambda}_O + \frac{\widetilde{\lambda}}{\widetilde{a}_e(T)}D_O^{-1}\mathbf{v}$ and shear-stress susceptibility $\boldsymbol{\chi}_{Q\sigma}(T) = \mathbf{r}(T)/C_{55}(T)$, proving and verifying numerically (`verify.py` Block 1) what diffraction breaks and what remains degenerate.

### Old vs. New Results (`SOLUTION.md` Sec. 1; `verify.py` Block 1)

| Item | Previous Submission (Round 1) | Revised Submission (Round 2) |
|---|---|---|
| Scope of $GL(N+1,\mathbb{R})$ invariance | Claimed for all single-composition static equilibrium observables; stated "no single-composition static thermodynamic measurement can separate $\psi_e$ from $\mathbf{Q}$" | **Restricted strictly (Theorem 1a)** to observables derived solely from the strain-only free energy $F_{\text{eff}}(\varepsilon_5; T)$ ($C_{55}$ invariance verified to $8.34\times 10^{-14}$ across 50 random $GL(4,\mathbb{R})$ bases); overbroad static non-identifiability statement **dropped** |
| Static diffraction $\mathbf{r}(T) = \mathbf{Q}_{\text{eq}}/\varepsilon_5$ under $GL(N+1,\mathbb{R})$ | Omitted | **Proved non-invariant (Theorem 1b)**: general $P \in GL(4,\mathbb{R})$ changes $\mathbf{r}(T)$ by $34\%\text{--}417\%$ while leaving $C_{55}(T)$ unchanged; exact closed form $\mathbf{r}(T) = \mathbf{r}_\infty + \mathbf{c}/(T - T^*)$ verified to $3.47\times 10^{-16}$ |
| Exact residual gauge group with diffraction | Not derived | **Proved**: $(N+1)$-dim parabolic subgroup $G_{\text{diff}} = \{P = \begin{pmatrix}\alpha & \mathbf{u}^T \\ \mathbf{0} & I_N\end{pmatrix}\}$ ($\psi'_e = \alpha\psi_e + \mathbf{u}^T\mathbf{Q}$, $\mathbf{Q}' = \mathbf{Q}$), leaving $(C_{55}, \mathbf{r}, \boldsymbol{\chi}_{Q\sigma})$ simultaneously invariant (verified to $3.12\times 10^{-13}$ across 50 random draws) |
| Unknown-$D_O$ vs. Known-$D_O$ stressed diffraction ($T > T_c$) | Not analyzed | **Unknown $D_O$:** exact $N$-parameter phonon-stiffness scaling ($\kappa_i > 0$) preserves $T$-independent bare couplings and $(C_{55}(T), \mathbf{r}(T))$ (verified to $5.20\times 10^{-16}$, shifting $T_e$: $137.0\to 141.3\text{ K}$). **Known $D_O$ ($\widetilde{\lambda} \ne 0$):** exact closed-form inversion of $(C_{55}(T), \mathbf{r}(T))$ uniquely recovers $(C_{55}^0, T_e, \mathbf{v}/\sqrt{a_e}, \boldsymbol{\Lambda}_O, \lambda_{eS}/\sqrt{a_e})$ up to one global $\mathrm{sgn}(\widetilde{\lambda})$ (verified to $3.94\times 10^{-16}$) |
| Zero-stress spontaneous diffraction $\mathbf{Q}(T)/\varepsilon_5(T)$ ($T < T_c$) | Not analyzed | **Proved (harmonic $\mathbf{Q}, \varepsilon_5$):** $\mathbf{Q}_{\text{eq}}(T)/\varepsilon_{5,\text{eq}}(T) \equiv \mathbf{r}(T_S) = \mathbf{r}_\infty + \mathbf{c}/(T_S - T^*)$ is constant below $T_S$ (verified to $2.42\times 10^{-16}$), differs from pure-FE $\mathbf{r}_\infty$ (by $172.3\%$ in Block 1), and approaches $\mathbf{r}(T_S)$ as $T\to T_S^-$ even with quartic lattice anharmonicity ($O(T_S-T)$ drift), still providing only $N$ constants rather than $2N$ and leaving an $N$-dim nullspace with $C_{55}(T)$ alone |

---

## Round-2 Reviewer Request 2: Withdraw or Prove "Minimal and Complete" / "Breaks All Degeneracies" for the Four-Probe Set

> *Reviewer request:* "2. Please withdraw or prove the statement that your four-probe set is minimal and complete and breaks all degeneracies: no proof is given, and Section 2 itself says that any static probe of the low-temperature gap sees only the combined lattice plus excitonic gap, and it does not show how the proposed spatially or momentum-resolved spectroscopy gets around this."

### Claims Withdrawn / Replaced
- **Explicitly withdrawn:** All claims that any four-probe equilibrium set is "minimal and complete" or "breaks all degeneracies" (removed from `Result`, `Derivation`, and `Comparison with known results`).
- **Replaced with an explicit Parameter-to-Observable Jacobian-Rank Audit (Theorem 2; `verify.py` Block 2):** Computed exact numerical SVD ranks and nullities for every individual probe and probe combination across the 7-parameter $N=2$ Landau coupling vector $\boldsymbol{\theta} = (C_{55}^0, T_e, v_1, v_2, \Lambda_{O1}, \Lambda_{O2}, \lambda_{eS})$ (known $D_O$), the 5-parameter ferroelastic model, the effective pairing sum $(V_{\text{Coul}}, \Delta V_{\text{ph}}) \mapsto V_{\text{eff}}$, and the static low-$T$ gap sum $(\Delta_{\text{lat}}, \Delta_{\text{ex}}) \mapsto \Delta_0$.
- **Honest resolution of the static low-$T$ gap limitation:** Explicitly proved that static equilibrium gap spectroscopy (ARPES, optical conductivity, and surface-Se STM/STS at shear domain walls and charge puddles) has Jacobian $J = [1, 1]$ (**rank 1/2**, nullity 1) and does **not** separate $\Delta_{\text{ex}}$ from $\Delta_{\text{lat}}$ without independently calibrated deformation potentials $(g_i, g_\varepsilon)$ + diffraction $(Q_i, \varepsilon_5)$, ultrafast nonequilibrium separation (tr-ARPES + MeV-UED + pump-probe Raman), or a symmetry-selecting external field (e.g., high-$B$ orthorhombic loop-current phase).

### Old vs. New Results (`SOLUTION.md` Sec. 2; `verify.py` Block 2)

| Probe / Map | Previous Submission (Round 1) | Revised Submission (Round 2 — Exact SVD Rank) |
|---|---|---|
| Equilibrium four-probe quartet | Claimed "minimal complete equilibrium observable set" that "breaks all degeneracies" | **Withdrawn.** Replaced with explicit Jacobian-rank ledger |
| $C_{55}(T)$ alone / Clamped Raman alone | Qualitative only | **3/7** (nullity 4) each in $\boldsymbol{\theta} \in \mathbb{R}^7$ (Raman is **10/10** in its own Fano parameters, $\kappa = 56.8$) |
| $C_{55}(T)$ + Clamped Raman | Qualitative only | **5/7** (nullity 2: $C_{55}^0, \boldsymbol{\Lambda}_O, \lambda_{eS}$ remain coupled inside $\widetilde{C}_{55}^0, \widetilde{\lambda}$) |
| $C_{55}(T)$ + Spontaneous $\mathbf{Q}(T)/\varepsilon_5(T)$ ($T < T_S$) | Omitted | **5/7** (nullity 2: adds $N=2$ constants $\mathbf{r}(T_S)$) |
| $C_{55}(T)$ + Raman + Spontaneous $\mathbf{Q}(T)/\varepsilon_5(T)$ | Omitted | **7/7** (full local rank, $\kappa = 723.8$, modulo discrete $\mathbb{Z}_2^2$ Raman sign flips) |
| $C_{55}(T)$ + Stressed $\mathbf{r}(T)$ ($T > T_S$, known $D_O$) | Omitted | **7/7** (full rank, $\kappa = 9736.9$; resolves relative signs of $\mathbf{v}, \boldsymbol{\Lambda}_O, \lambda_{eS}$ too) |
| Single-$x$ ferroelastic $C_{55}(T)$ (5 params) | Qualitative only | Formally **5/5** but $\kappa = 4.3\times 10^6$ (practically degenerate without multi-$x$ tuning) |
| Static gap $(\Delta_{\text{lat}}, \Delta_{\text{ex}}) \mapsto \Delta_0$ & pairing $(V_{\text{Coul}}, \Delta V_{\text{ph}}) \mapsto V_{\text{eff}}$ | Claimed ARPES + STM breaks degeneracy despite Sec. 2 saying static probes see only $\Delta_{\text{lat}} + \Delta_{\text{ex}}$ | **1/2** (nullity 1) each — explicitly stated as **statically unidentifiable**; detailed why surface-Se STM (Bae 2025) cannot prove bulk $Q_{\text{Ta}} = 0$ or isolate screening from doping |

---

## Round-2 Reviewer Request 3: Stop Calling the $88.3\times$ Deficit an "Internal Inconsistency of Rosenberg et al." and Add Bare-$C_{55}^0$ Sensitivity

> *Reviewer request:* "3. Please stop calling the 88.3 times deficit an internal inconsistency of Rosenberg et al.: the 104,859 J/mol/K model value uses the bare C55 that you take from Kurihara's V-doped crystals (and describe as unmeasured for undoped samples), while the supplement in arXiv:2504.10837 states no numerical value for it, so please present the factor as conditional on that input."

### Claims Withdrawn / Corrected
- **Removed everywhere:** Every characterization of the $88.3\times$ ratio as an "internal inconsistency" or "internal discrepancy" of Rosenberg et al. (`arXiv:2504.10837`).
- **Explicitly presented as conditional on bare $C_{55}^0$:** Noted explicitly that `arXiv:2504.10837` Supplement Sec. C cites Kurihara [S1] for elastic constants without printing any numerical value for bare $C_o$ ($C_{55}^0$), so $104{,}859\text{ J mol}^{-1}\text{K}^{-1}$ ($88.3\times$ Fig. S3) is strictly conditional on adopting Kurihara's 4.8% V-doped $C_{55}^0 = 2.78\times 10^{10}\text{ Pa}$.
- **Separated $C_{55}^0$-independent vs. $C_{55}^0$-conditional audits & added full sensitivity table (`SOLUTION.md` Sec. 3.2; `verify.py` Block 3):**
  - Strictly **$C_{55}^0$-independent** cross-sample deficit: Fig. S3 Maxwell slope $1187.5\text{ J mol}^{-1}\text{K}^{-1}$ vs. near-$T_S$ calorimetry+XRD Ehrenfest slopes $13{,}875\text{--}24{,}098\text{ J mol}^{-1}\text{K}^{-1}$ ($11.7\times\text{--}20.3\times$; baseline-subtracted integral entropy $10.6\times\text{--}13.7\times$).
  - **Explicit bare-$C_{55}^0$ sensitivity table for $T_S - T^* = 28\text{ K}$** showing both $1\times$ thresholds and all published benchmarks:

| Bare $C_{55}^0$ Scenario (for $T_S - T^* = 28\text{ K}$) | $C_{55}^0$ ($10^{10}\text{ Pa}$) | Bare $v_s^0$ (m/s) | Implied $(dC_{55,\text{mol}}/dT)_{T_S^+}$ (J/mol/K) | Ratio vs. Fig. S3 | Ratio vs. $7\text{ K}$ / $4\text{ K}$ Ehrenfest UB |
|---|---|---|---|---|---|
| **$1\times$ Fig. S3 threshold** (matches $4750$) | **$0.0315$** | **$201.9$** | $1{,}187.5$ | **$1.0\times$** | $0.06\times$ / $0.05\times$ |
| **$1\times$ Ehrenfest $\phi^6$ LB** (matches $\Delta C_p$ LB) | **$0.3592$** | **$682.0$** | $13{,}547.0$ | $11.4\times$ | $0.69\times$ / $0.56\times$ |
| **$1\times$ Ehrenfest $7\text{ K}$ LB–UB** (matches $\Delta C_p$) | **$0.3679\text{--}0.5170$** | **$690.2\text{--}818.3$** | $13{,}875\text{--}19{,}500$ | $11.7\times\text{--}16.4\times$ | **$0.71\times\text{--}1.00\times$** / $0.58\times\text{--}0.81\times$ |
| **$1\times$ Ehrenfest $4\text{ K}$ LB–UB** (matches $\Delta C_p$) | **$0.4546\text{--}0.6389$** | **$767.3\text{--}909.6$** | $17{,}146\text{--}24{,}098$ | $14.4\times\text{--}20.3\times$ | $0.88\times\text{--}1.24\times$ / **$0.71\times\text{--}1.00\times$** |
| Nakano DFPT low ($8.7\text{ meV}\cdot\text{\AA}$) | $1.3489$ | $1321.8$ | $50{,}879.5$ | $42.8\times$ | $2.61\times$ / $2.11\times$ |
| Nakano DFPT high ($11.2\text{ meV}\cdot\text{\AA}$) | $2.2355$ | $1701.6$ | $84{,}322.0$ | $71.0\times$ | $4.32\times$ / $3.50\times$ |
| **Kurihara V-doped ultrasound** (adopted ref.) | **$2.7800$** | **$1897.5$** | **$104{,}859.2$** | **$88.3\times$** | **$5.38\times$ / $4.35\times$** |
| Nakano $200\text{ K}$ IXS ($13.7\text{ meV}\cdot\text{\AA}$) | $3.3449$ | $2081.4$ | $126{,}167.0$ | $106.2\times$ | $6.47\times$ / $5.24\times$ |

(Symmetrically for Volkov $\Delta T = 90\text{ K}$, $1\times$ Fig. S3 needs $0.1012\times 10^{10}\text{ Pa}$ [$v_s^0 = 362.0\text{ m/s}$], whereas $1\times$ near-$T_S$ Ehrenfest UBs need $C_{55}^0 = 1.66\text{--}2.05\times 10^{10}\text{ Pa}$, inside Nakano's DFPT range $1.35\text{--}2.24\times 10^{10}\text{ Pa}$.)

---

## Additional Citation & Parameter Corrections Audited Against Primary PDFs

- `arXiv:2509.09620`: Corrected first author from `M. Kang et al.` to **Z. Kang et al.** (Zhibo Kang).
- `arXiv:2102.07912` (Ye et al., PRB 104, 045102, 2021): Corrected citations from `Table II`, `Fig. 12`, `Sec. IV.E` to **Table IV**, **Fig. 16**, **Sec. V.E**.
- `arXiv:2104.07032` (Volkov et al., PRB 104, L241103, 2021): Corrected ferroelastic equation reference from `Eq. S8` to **Eq. (3) & Suppl. Eqs. (S15)–(S16)**.
- `arXiv:2203.06817` (Chen et al., PRR 5, 043089, 2023): Corrected ARPES 1D tight-binding band citation from `Eqs. (259)–(260)` to **Eqs. (8)–(9)**.
- `arXiv:1803.00274` (Nakano et al., PRB 2018) and `arXiv:2504.10837` (Rosenberg et al., PRL 2026): Listed both published journal titles and arXiv preprint titles.
- `verify.py` Block 3: Updated $C_{44}, C_{66}$ in the anisotropic Bond-rotation test matrix to Kurihara et al. Table II values ($0.72, 1.61\times 10^{10}\text{ Pa}$; leaves $S_{A1g}, C_{\text{eff}}, S'_{11}, \gamma'$ identically unchanged).

---

## Issue Text and README.md Synchronization

> **Important upload note:** GitHub Issue `#11572` and the parent `PC-000490/README.md` currently contain stale Round-0/Round-1 text (including truncated summaries and superseded claims). On upload, **both GitHub Issue `#11572` and parent `PC-000490/README.md` MUST be synchronized directly from `submission/SOLUTION.md`** using the exact verified blocks below (all verified strictly within GitHub uploader limits: `Which open part` $= 1363 \le 1400$ chars [cap 1500], `Result` $= 3340 \le 3350$ chars [cap 3500], `Comparison with known results` $= 2297 \le 2400$ chars [cap 2500]).

### Exact Revised Title
`Identifiability Limits, Static Diffraction Audit, and Multi-Probe Analysis of the Ta2NiSe5 B2g Transition`

### Exact Revised Claim
`partial result`

### Exact Revised `Which open part` (1363 / 1400 chars)
PC-000490 asks in thermal equilibrium for $\mathrm{Ta_2NiSe_5}$: (1) which observables separate many-body excitonic condensation from band hybridization and lattice distortion, and (2) what are the quantitative electronic, electron–phonon, and intrinsic lattice weights in $T_c \approx 326\text{--}328$ K and $\Delta_0 \approx 160$ meV.

We address four gaps left open through 2026: (i) identifiability theory distinguishing strain-only $GL(N+1,\mathbb{R})$ invariance, static diffraction of internal coordinates $\mathbf{Q}$, dynamical Raman, and rank-1/2 static-gap degeneracy; (ii) algebraic, elastic, and conditional bare-$C_{55}^0$ audits of the elastocaloric (Rosenberg 2026) vs. Raman/IXS/ultrasound/Ehrenfest tension; (iii) conditional 4-channel $T_c(x)$ bounds and microscopic $V$/$g_1$ audits (Chen 2023, Z. Kang 2026); and (iv) broken-symmetry Fock super-additivity and forward vs. input-conditioned gap sensitivity.

This is a **partial result** because four tasks remain open: (1) direct ultrasonic $C_{55}(T)$ (with bare $C_{55}^0$) and co-located calorimetry+XRD on undoped $x=0$ and $x=1$ crystals; (2) mounting-independent elastocaloric calibration; (3) non-perturbative calculation of $\Pi_{\rm eff}/\Pi_0 < 0.242$ and $V_{\rm Coul}$ vs. $\Delta V_{\rm ph}$; and (4) dynamical GW+BSE gap decomposition without fixing $\Delta_{\rm lat}$ by input.

### Exact Revised `Result` (3340 / 3350 chars)
Equilibrium identifiability, Jacobian-rank, conditional bare-$C_{55}^0$, and $B_{2g}$ decomposition results for bulk Ta$_2$NiSe$_5$ ($T_c\approx 326$–328 K, $\Delta_0\approx 160$ meV):

1. **Identifiability Theorems (Part 1):**
   - **Strain-Only Invariance (Thm. 1a):** Observables from $F_{\rm eff}(\varepsilon_5;T)=\frac{1}{2}C_{55}\varepsilon_5^2$ ($C_{55},S'_{11},T_c,\varepsilon_5,\Delta C_p,\eta$) depend solely on $C_{55}=\widetilde{C}_{55}^0-\widetilde{\lambda}^2/\widetilde{a}_e$ and are $GL(N+1,\mathbb{R})$-invariant. We expose four errors in Rosenberg (`2504.10837`, Sec. B) and a destructive-interference counterexample ($T_S=T^*$).
   - **Static Diffraction of $\mathbf{Q}$ (Thm. 1b):** Static atomic displacements break $GL(N+1,\mathbb{R})$: $\mathbf{r}(T)=\mathbf{Q}_{\rm eq}/\varepsilon_5=D_O^{-1}\boldsymbol{\Lambda}_O+(\widetilde{\lambda}/\widetilde{a}_e)D_O^{-1}\mathbf{v}$ leaves the $(N+1)$-dim parabolic group $G_{\rm diff}$ ($\psi'_e=\alpha\psi_e+\mathbf{u}^T\mathbf{Q},\mathbf{Q}'=\mathbf{Q}$), or $N$-param $D_O$-scaling. With known $D_O$, stressed $(C_{55},\mathbf{r}(T))$ ($T>T_c$) inverts all couplings (rank 7/7, $N=2$); spontaneous $\mathbf{Q}/\varepsilon_5=\mathbf{r}(T_S)$ (harmonic $T<T_S$) fixes $N$ constants (rank 5/7 with $C_{55}$; 7/7 mod $\mathbb{Z}_2^N$ with Raman).
   - **Jacobian-Rank Audit (Thm. 2):** Clamped Raman fixes $\{\omega_{pi},\gamma_{pi},v_i^2,\Omega_e(T)\}$ (rank 10/10, mod $\mathbb{Z}_2^N$) but not strain couplings (rank 5/7 with $C_{55}$). Both $(V_{\rm Coul},\Delta V_{\rm ph})\mapsto V_{\rm eff}$ and $(\Delta_{\rm lat},\Delta_{\rm ex})\mapsto\Delta_0$ have rank 1/2: no static probe of $\Delta_0$ (ARPES, surface-Se STM) separates $\Delta_{\rm ex}$ from $\Delta_{\rm lat}$ without calibrated deformation potentials or ultrafast probes.
   - **Hartree Neutrality:** K-dosing fillings ($0.1530,0.1540$) bound only $|\Delta V_{\rm ani}|\le 130.3$ meV (compatible with Mazza's 0.9 eV).

2. **Elastic & Conditional Bare-$C_{55}^0$ Audit (Thms. 3–4):**
   - Series epoxy shifts $T_{\rm app}$ up ($r_{\rm ep}=2.96$–3.12, inverted from 307 K) yet leaves the $T_S^+$ peak invariant at $4(dC_{55,\rm mol}/dT)_{T_S^+}$ (27.5–28.1x Fig. S3 at Kurihara's $C_{55}^0$).
   - Fig. S3 gives $C_{55}^0$-indep. slope 1187.5 J/mol/K, 11.7–20.3x below Ehrenfest slopes (13,875–24,098). Since `2504.10837` Sec. C omits bare $C_o$, $T^*=298$ K depends on $C_{55}^0$: 1x Fig. S3 needs $0.0315\times 10^{10}$ Pa (202 m/s); 1x Ehrenfest $\Delta C_p$ needs $0.359$–$0.639\times 10^{10}$ Pa (682–910 m/s); DFPT gives 42.8–71.0x; Kurihara's $2.78\times 10^{10}$ Pa gives 104,859 J/mol/K (88.3x Fig. S3, 4.4–5.5x Ehrenfest UBs). Ferroelasticity lowers Volkov's slope to 23,241–25,680.

3. **$T_c$ & $\Delta_0$ Decomposition (Part 2):**
   - Crediting Volkov (`2007.07344`) for 137/101/90 K, we split the 101.6 K optical shift (36.4%/63.6%), bound $\Delta T_{\rm FE}\le 35.7$ K (MC 28.0 [19.2,35.7] K; $\Delta T_{\rm ac,bare}=58.9$ [41.2,81.0] K), and show Z. Kang's $|g_1|=73$ meV needs $\Pi_{\rm eff}/\Pi_0<0.242$.
   - Broken-symmetry Fock is super-additive: forward $V_c(137\text{ K})=531.3$ meV at $\Delta_{\rm lat}=90$ meV gives 232.8 meV ($+72.8$ meV overshoot); matching 160 meV across $\Delta_{\rm lat}=40$–101 meV is input-conditioned ($V_{\rm sx}=565.1$–277.8 meV, RPA $T_{\rm ex}=175.3$–2.9 K).

### Exact Revised `Comparison with known results` (2297 / 2400 chars)
1. **Versus Rosenberg et al. (PRL 136, 046503, 2026; `2504.10837`):** We document four errors in Suppl. Sec. B, disprove the small-coupling inference via destructive interference, flag the near-unstable $C_{\rm off}=5\times 10^{10}$ Pa ($\gamma'(360)=-0.819$) and $C_{55}(T)$ typo ($-9.64\,C_o$) in Sec. C, and prove series epoxy leaves the $T_S^+$ peak invariant at $4(dC_{55,\rm mol}/dT)_{T_S^+}$ ($27.5\times\text{--}28.1\times$ Fig. S3 at Kurihara's $C_{55}^0$). Fig. S3's $C_{55}^0$-independent slope (1187.5 J/mol/K) sits $11.7\times\text{--}20.3\times$ below near-$T_S$ Ehrenfest slopes; because Sec. C states no bare $C_o$, the $88.3\times$ factor for $T^*=298$ K ($104{,}859$ J/mol/K) is conditional on Kurihara's V-doped $C_{55}^0=2.78\times 10^{10}$ Pa ($1\times$ Fig. S3 needs $0.0315\times 10^{10}$ Pa; $1\times$ Ehrenfest $\Delta C_p$ needs $0.359\text{--}0.639\times 10^{10}$ Pa).
2. **Versus Volkov (`2007.07344`, `2104.07032`), Ye (`2102.07912`), K. Kim (`2007.08212`):** The 3-channel $T_c$ split (137, 101, 90 K) and ferroelastic $C_{55}^{\rm bare}(T)$ (Eq. 3/S15–S16) are credited to Volkov et al. Beyond them, we prove Thms. 1a–1b (strain-only $GL(N+1,\mathbb{R})$ invariance vs. static diffraction of $\mathbf{Q}$) and the multi-probe Jacobian-rank audit, expose the Ehrenfest vs. Raman/IXS tension (partially lowered by Ferroelastic Slope-Reduction and DFPT $C_{55}^0$), split $B_{2g}^{(1)}/B_{2g}^{(2)}$ (36.4%/63.6%), and bound $\Delta T_{\rm FE}\le 35.7$ K using Zhang (PRL 2026) and Ye Fig. 16.
3. **Versus Chen (`2203.06817`, `2309.07111`) and Z. Kang (`2509.09620`):** Neutrality cancellation reframes Chen's bound as $|\Delta V_{\rm ani}|\le 130.3$ meV (compatible with Mazza's 0.9 eV); ARPES RPA proves Kang's $|g_1|=73$ meV requires $\Pi_{\rm eff}/\Pi_0<0.242$ at 360 K.
4. **Versus DFT/$G_0W_0$ & STM (Windgätter 2021, Subedi 2020, Tang 2025, Bae 2025):** Broken-symmetry $-W\rho_{cv}$ obeys strict super-additivity; forward $V_c(137\text{ K})$ overshoots 160 meV (232.8 meV at $\Delta_{\rm lat}=90$ meV), while static probes of $\Delta_0$ (including surface-Se STM) remain rank 1/2 in $(\Delta_{\rm lat},\Delta_{\rm ex})$.
5. **Versus prior Physics Commons submission:** Round-2 revision of Issue `#11572` addressing all three Round-2 requests (see `CHANGES.md`).
