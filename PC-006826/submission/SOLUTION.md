# Intrinsic Screening, Equilibrium-Synthesis Bounds, and Decompression Constraints for Ambient-Pressure Superconductivity Above 77 K in Conventional Hydrides

## Result

We establish quantitative DFT/DFPT screening classifications, equilibrium-synthesis bounds, and decompression constraints on conventional superconductivity above $77\text{ K}$ in a crystalline hydride at ambient pressure ($\sim 1\text{ bar}$), covering (a) the **39,002-hydride Alexandria 2025.08.11 3D PBEsol DFPT archive** (47 `imag=False` entries with reported $\max(T_c^{\text{AD}}, T_c^{\text{El}})(\mu^*=0.10)\ge 77\text{ K}$), (b) an **explicitly named list of external 2022–2026 predictions** (including anharmonic $\text{RbPH}_3$ and $\text{ThWH}_{12}$), and (c) **12 high-pressure decompression benchmarks** anchored on A15 $\text{LaH}_{5.75-x}$ (Osmond et al., *PRL* 2026):

1. **Separated Intrinsic-Ambient vs. Equilibrium-Synthesis Audit of Alexandria 2025.08.11 (47 Entries):**
   - *Coarse DFPT & 21/47 WS8-Unresolved Entries:* Reproducing raw coarse-grid QE DFPT frequencies across all 47/47 crystals to $\max|\Delta\omega|=0.004275\text{ cm}^{-1}$, Wigner–Seitz $8\times 8\times 8$ (WS8) Fourier interpolation flags **21/47** entries ($\omega_{\min}^{\text{WS8}}<-15\text{ cm}^{-1}$, strictly off-coarse in 21/21 cases), leaving **26/47** WS8-clean. Because explicit off-mesh QE DFPT was not run here, all **21 WS8-flagged entries are reported as dynamically unresolved rather than failed**—illustrated by bcc `PdH4` (`agm071021503`), where Alexandria's $3^3$ PBEsol WS8 yields $-362.5\text{ cm}^{-1}$ at $H=(0.5,0.5,0.5)$ whereas Li et al. (`arXiv:2511.04222`, PBE $6^3$ mesh including $H$) report a **dynamically stable** softened real-frequency mode at $H$ (before 300 K AIMD decomposition).
   - *Independent Artifacts, Born Elasticity, and Cutoff-Invariant Eliashberg (All 47/47):* Across all 47/47 `a2F.dos5` spectra, **20/47** have negative bins ($<-10^{-6}$; `Al2Pt2H8` has strictly negative QE $\lambda=-10.60\to -0.66$, 494 negative bins, $T_c^{\text{ME}}(0.16)=0.0\text{ K}$) and **6/47** have soft-mode-pole inflation (`Li2AgH6`: $\lambda_{\text{QE}}=109.9\to 58.4$, $\omega_{\ln}=2.82\text{ K}$). Cubic Born instability appears under both `NO_ASR` and `SIMPLE_ASR` in WS8-clean `AuLiNa2H6` ($C_{11}=-69.87$, $C'=-75.60\text{ GPa}$, $G_V=-11.1\text{ GPa}$) and WS8-flagged `Zn2IrH6` ($C_{44}=-30.87\text{ GPa}$), with ultrasoft elasticity in `Li2AuH6` ($K_V=G_V=11.3\text{ GPa}$). Solving cutoff-invariant Matsubara Eliashberg ($\omega_c=2000\text{ meV}$, $0.14\%$ drift to $3000\text{ meV}$) separates two tiers:
     - *Intrinsic ambient filters (`WS8-clean` + Born + $T_c^{\text{ME}}(\mu^*=0.16,\text{dos5})\ge 77\text{ K}$):* **6/26** WS8-clean entries survive—five previously unexamined Kubas perovskites $A^+[M(\eta^2\text{-H}_2)_3]^-$ (`KPtH6` $125.0\text{ K}$, `RbNiH6` $98.6\text{ K}$, `RbPtH6` $96.5\text{ K}$, `CsNiH6` $94.1\text{ K}$, `CsPtH6` $93.6\text{ K}$) and `Li2CuH6` ($77.9\text{ K}$)—dropping to **2/26** at `dos10`. Independently among the **21 WS8-unresolved** entries, **19/21 already drop $<77\text{ K}$** at `ME_d5(0.16)` (only soft-pole/PIMD-collapsed `Li2AgH6` $84.9\text{ K}$ and WS8-flagged `Li2BH6` $83.3\text{ K}$ exceed $77\text{ K}$; 0/21 at `dos10`). Across **all 47/47**, **0/47** reach $77\text{ K}$ at the narrow-band RPA benchmark $\mu^*=0.25$ ($\max 66.5\text{ K}$, $\max\mu^*_{77}=0.232$; material-specific RPA $\mu$ is uncomputed for the 6 survivors).
     - *Equilibrium $0$–$50$ GPa synthesis limits:* **0/5 Kubas perovskites** are equilibrium-synthesizable in $0$–$50$ GPa (`+221.5..+469.7 meV/at` above MatPES 50 GPa at $K_V^{\text{DFPT}}$, `+78.5..+309.6 meV/at` at $0.7K_V$; `CsPtH6` closed across $0$–$50$ GPa at 1000 K). Soft, borderline `Li2CuH6` ($K_V=23.3$ GPa, `ME_d5(0.16)=77.9 K`, `dos10=62.9 K`) has rigid-solid $P_{\text{syn}}=\infty$ but is compressible-EOS unresolved at 50 GPa (`-6.7..+70.5 meV/at`). Because PC-6826 permits **metastable** phases, these static filters bound **equilibrium synthesis only** and do **not** exclude hypothetical non-equilibrium routes; instead we quantify all 6 survivors' metastable barriers ($\Delta G_{\text{out}}\equiv -\Delta G_{\text{rxn}} = +490.4\text{..}+791.8$ meV/H at 300 K / $+357.2\text{..}+658.6$ meV/H at 77 K, competing polymorphs, and $2.23$–$3.94\times$ smearing collapse).

2. **Explicitly Named External 2022–2026 Predictions (No Blanket Exclusion Claim):**
   We make **no** claim that all published ambient-pressure predictions above $77\text{ K}$ fail. Within our named external list:
   - *Named predictions with established barriers:* `PtH4` (`arXiv:2511.04222`: Li et al. ME `62 K < 77 K` at $\mu^*=0.15$; raw $E_{\text{hull}}=205.6$ meV/at, $+126.2$ meV/at above $2.31$ eV-gap $I4_1md$, rigid $P_{\text{syn}}=\infty$), `PdH4`/`AuH4` (300 K AIMD decomp.), `Li2AuH6`/`Li2AgH6` (50–80 K PIMD collapse, Ding et al. *PRB* 2026), `BaSiH8` (SSCHA $p_{\text{dyn}}=20$ GPa; ambient semiconductor isomerization, Semenok et al. `arXiv:2603.14051`), `LaBH8` ($77$ GPa), and `LaBeH8` ($P_{\min}\approx 80$ GPa).
   - *Unrefuted anharmonic theoretical candidates (outside Alexandria `imag=False`):*
     - **$R3m$ $\text{RbPH}_3$ (Dangić et al., *Comput. Mater. Today* **8**, 100043, 2025; `arXiv:2411.03822`):** Harmonically `imag=True` in Alexandria (`agm002496340`); ZPE on-hull at $30$ GPa; **clears full *ab initio* RPA Eliashberg theory at 0 GPa** ($\mu_{\text{RPA}}=0.39\implies\mathbf{90}$ K iso., $\mathbf{94.3}$ K multiband). Open hurdles: $3^3$ 4th-order SSCHA convergence, $30$ GPa cliff (`+0.696..+0.830` eV/H @ 300 K) & ambient $2.37$ eV-gap $P1$ insulator `agm011137465`, PIMD/$E_a$, synthesis.
     - **$\text{ThWH}_{12}$ (Ma et al., `arXiv:2612.34676`, Dec 2026):** Claimed anharmonically stable at 0 GPa (`95–102` K, $P_{\text{hull}}\approx 32$ GPa, $\Delta G_{\text{out}}=+0.714\text{..}+0.856$ eV/H @ 300 K); open hurdles: $E_a$, RPA $\mu^*$, PIMD, $^{232}\text{Th}$ radioactivity.
   - *Outside this audit:* Other external predictions (`Mg2IrH6`, doped `MgAlFeH6`, `SrAuH3`) are not evaluated here.

3. **Gibbs–Duhem Decompression Front-Loading (12 Benchmarks) & Cryogenic Barrier Floor:**
   - Stitched Joubert–Loubeyre–NIST $\text{H}_2$ EOS ($\le 1.13\%$ diff over $10$–$100$ GPa), calibrated on MatPES 50 GPa La–H DFT and Osmond et al.'s 53 GPa A15 cell ($a=6.4254(7)\text{ \AA}$, $\bar{v}_{\text{H}}^{\text{inc}}=1.854\text{ \AA}^3/\text{H}$; $v_{\text{H}0}\in[2.0,2.8]\text{ \AA}^3/\text{H}$), shows **47.6%–57.8% of the $150\text{ GPa}\to 1\text{ bar}$ penalty at 300 K occurs below 30 GPa**. Inverting Osmond et al.'s A15 $6c$ SIT (94 GPa) gives $\Delta G_{\text{out}}^{6c}(300\text{ K})=+1.054\text{..}+1.421$ eV/H (`+0.943..+1.310` @ 77 K); ternary alloying to 67 GPa cuts this by only **10.6%–14.4%**.
   - Limiting **fractional H loss** ($f_{\text{SC}}=M_t/M_\infty=\Delta x/x_0=0.05$) over 1 day @ 77 K in a two-sided slab ($L=1\,\mu\text{m}$, $D_0=10^{-3}\text{ cm}^2/\text{s}$) requires **$E_a\ge 0.202$ eV** (bracket `[0.157, 0.248]` eV; `>= 0.242` eV for 1 yr; `>= 0.788` eV for 1 d @ 300 K).

## Claim

**`partial result`** — Experimental realization of a bulk $T_c > 77\text{ K}$ conventional hydride at $\sim 1\text{ bar}$ remains open, and finite DFT/DFPT archives cannot exclude non-equilibrium metastable synthesis routes, anharmonically stabilized phases omitted by harmonic filters, or unsearched chemistries. Within the **39,002-hydride Alexandria 2025.08.11 archive**, an **explicitly named list of external 2022–2026 predictions** (including unrefuted anharmonic candidates $\text{RbPH}_3$ and $\text{ThWH}_{12}$), and **12 high-pressure decompression benchmarks**, we show:
1. **6 / 26** WS8-clean Alexandria hydrides pass intrinsic ambient-pressure filters (Born elasticity + cutoff-invariant `ME_d5(0.16) >= 77 K`), **0 / 47** reach $77\text{ K}$ at the RPA benchmark scale $\mu^* = 0.25$, **21 / 47** remain dynamically unresolved pending explicit off-mesh DFPT (with **19 / 21** independently $<77\text{ K}$ at $\mu^*=0.16$), and **0 / 5 Kubas perovskites** are accessible via **equilibrium synthesis** in $0\text{--}50\text{ GPa}$ on MatPES 50 GPa (while soft, borderline `Li2CuH6` is rigid-solid $P_{\text{syn}}=\infty$ yet compressible-EOS unresolved at 50 GPa, and non-equilibrium metastable routes remain logically open and bounded by ambient outgassing and competing polymorphs).
2. Decompression front-loading ($47.6\%\text{--}57.8\%$ below $30\text{ GPa}$) quantifies the H-loss cliff across 12 benchmarks—including $\text{RbPH}_3$ ($30\text{ GPa}$) and $\text{ThWH}_{12}$ ($32\text{ GPa}$)—and defines the four-constraint experimental window for ambient-pressure retention above $77\text{ K}$.

## Which open part

Physics Commons problem **PC-6826** (`PC-006826`) asks whether a crystalline hydride—thermodynamically stable or metastable on the measurement timescale—can be synthesized and retained at $\sim 1\text{ bar}$ with bulk conventional $T_c > 77\text{ K}$. We resolve two theoretical/phenomenological sub-questions left open in 2024–2026:
1. **Bottom-up audit of Alexandria 2025.08.11 and named external predictions:** Separating intrinsic ambient-pressure filters from static equilibrium-synthesis bounds across all 47 `imag=False` $\ge 77\text{ K}$ Alexandria hydrides (including five previously unexamined Kubas perovskites and all 21 WS8-unresolved entries), and placing named external predictions—including anharmonic $\text{RbPH}_3$ and $\text{ThWH}_{12}$—on a common quantitative scale.
2. **Top-down decompression retention limit (Osmond et al. *PRL* 2026):** Quantifying why heavy-atom framework recovery (A15 $\text{LaH}_{5.75-x}$ to $4\text{ GPa}$, $\text{Mg}_2\text{RhH}_6$ to $0.66\text{ GPa}$, $\text{BaSiH}_8$ to $0\text{ GPa}$) still loses superconductivity above $77\text{ K}$, measuring how weakly ternary alloying reduces the outgassing cliff, and establishing the cryogenic kinetic barrier floor for retention.

Experimental synthesis, hydrogen-stoichiometry verification, explicit off-mesh DFPT / converged 4th-order SSCHA / PIMD checks, and bulk ambient superconductivity above $77\text{ K}$ remain open.

## Derivation

### 1. Full 47-Entry DFPT Reproduction, WS8 Unresolved Flags, Artifacts, and Born Elasticity

Screening Alexandria 2025.08.11 (39,002 hydrides computed in QE PBEsol DFPT) for `imag=False` and $\max(T_c^{\text{AD}}, T_c^{\text{El}})(\mu^*=0.10) \ge 77.0\text{ K}$ yields **47** structures. Harmonically unstable phases requiring quantum anharmonic stabilization—such as cubic $Pm\bar{3}m$ $\text{RbPH}_3$ (`agm002496340`, `imag=True` in shard 41)—are excluded upstream by the archive's harmonic filter and assessed in Section 3.

#### 1.1 Coarse-Grid DFPT Reproduction & 21/47 WS8-Flagged (Dynamically Unresolved) Entries
For all 47 crystals, we reconstruct raw real-space force constants $\Phi_{\alpha\beta}(i,j;\mathbf{R})$ on $\mathbf{q}_{\text{coarse}}$ ($3^3$ for 45/47; $2^3$ for `Al2Pt2H8`; $3\times 3\times 2$ for `AuLi2SmH8`) and diagonalize $D_{i\alpha,j\beta}(\mathbf{q}) = (M_i M_j)^{-1/2}\sum_{\mathbf{R}}\Phi_{\alpha\beta}(i,j;\mathbf{R})e^{-2\pi i\mathbf{q}\cdot\mathbf{R}}$ prior to ASR. Across all 47/47 crystals and all published irreducible coarse $\mathbf{q}$-points, reconstructed frequencies match raw QE DFPT eigenvalues to $\max|\Delta\omega| = \mathbf{0.004275\text{ cm}^{-1}}$.

Applying translational ASR ($\Phi(i,i;\mathbf{0}) \leftarrow \Phi(i,i;\mathbf{0}) - \sum_{j,\mathbf{R}}\Phi(i,j;\mathbf{R})$) and Wigner–Seitz (WS) minimum-image mapping with boundary-degeneracy weights $w = 1/N_{\text{deg}}$, we interpolate $D(\mathbf{q})$ on an $8\times 8\times 8$ grid (WS8). Exactly **21/47 (44.7%)** structures are flagged with $\omega_{\min}^{\text{WS8}} < -15\text{ cm}^{-1}$—strictly off-coarse in **21/21** cases because odd $3^3$ meshes omit zone-boundary half-integer wavevectors such as $R/H=(\frac{1}{2},\frac{1}{2},\frac{1}{2})$ and $X/M=(\frac{1}{2},0,0)$—while **26/47** are WS8-clean.

Because WS8 is Fourier interpolation only and explicit off-mesh QE DFPT was not run here, **all 21 WS8-flagged entries are classified as dynamically unresolved rather than failed**:
- **`PdH4` (`agm071021503`, $Im\bar{3}m$):** Alexandria's $3^3$ PBEsol mesh ($a=4.0537\text{ \AA}$, coarse $\omega_{\min}=-16.7\text{ cm}^{-1}$) interpolates to $\mathbf{-362.5\text{ cm}^{-1}}$ at $H=(0.5,0.5,0.5)$. However, Li et al. (`arXiv:2511.04222`, *JMCC* **14**, 20017, 2026) ran PBE DFPT on a $6\times 6\times 6$ $q$-mesh explicitly containing $H$ ($a=4.0822\text{ \AA}$) and reported a **dynamically stable** spectrum with a softened *real-frequency* Kohn-anomaly mode at $H$ ($250\text{--}580\text{ cm}^{-1}$, $45\%$ of $\lambda=2.21$). This demonstrates WS8 flags cannot be declared confirmed dynamical failures. Independently, Li et al.'s 300 K AIMD ($20\text{ ps}$, $270$ atoms) shows H diffusion and structural decomposition of `PdH4`, and Alexandria's PBEsol `a2F.dos5` gives $T_c^{\text{ME}}(0.16)=71.0\text{ K}<77\text{ K}$.
- **`KZnH3` (`agm006658547`, $Pm\bar{3}m$):** $\omega_{\min}^{\text{WS8}}=\mathbf{-428.1\text{ cm}^{-1}}$ at $(0.5,0.5,0.5)$ (coarse $+24.1\text{ cm}^{-1}$). Although sole MatPES 50 GPa composition match (`agm085382835`), it independently yields $T_c^{\text{ME}}(0.16)=\mathbf{51.4\text{ K}}$ with soft-mode inflation ($\lambda_{\text{QE,dos5}}=5.8$, $\omega_{\ln}=85.7\text{ K}$).
- Complete diagnostics for all 21 WS8-unresolved entries appear in Table 2.

#### 1.2 Negative-$\lambda$ and Soft-Mode-Pole Artifacts in QE $\alpha^2 F(\omega)$ (All 47/47)
Auditing raw QE `broadening` tables (`dos1–dos10`) and `a2F.dos5` across all **47/47** entries reveals major numerical artifacts independent of WS8:
- **`Al2Pt2H8` (`agm006689387`, reported $T_c^{\text{El}}=99.7\text{ K}$, $\lambda_{\text{Alex}}=+1.97$):** Raw QE gives strictly **negative** $\lambda$ across all ten broadenings ($\lambda(\text{dos1})=\mathbf{-10.60}$ to $\lambda(\text{dos10})=\mathbf{-0.66}$); signed `a2F.dos5` integration ($\omega>10\text{ cm}^{-1}$) yields $\lambda_{\text{signed}}=\mathbf{-1.57}$ with **494 negative bins** ($<-10^{-6}$) down to $-8.95$, giving $T_c^{\text{ME}}(0.16)=\mathbf{0.0\text{ K}}$.
- **`Li2AgH6` (`agm006188332`, reported $136.3\text{ K}$):** Near-zero soft-mode pole yields $\lambda_{\text{QE}}=\mathbf{109.9}\to\mathbf{70.2}\to\mathbf{58.4}$ ($\omega_{\ln}=\mathbf{2.82\text{ K}}$), truncated to $\lambda_{\text{Alex}}=9.17$ by the lower cutoff, while Ding et al. (*PRB* 2026) find total lattice collapse in 50–80 K MD/PIMD.
- Overall, **20/47** entries contain negative spectral bins ($<-10^{-6}$) in `a2F.dos5` and **6/47** suffer soft-mode-pole inflation ($\lambda_{\text{QE,dos5}}>5$, $\omega_{\ln}<100\text{ K}$: `Li2AgH6`, `Na2HgH6`, both `RbInH3`, `KZnH3`, `Li2BH6`).

#### 1.3 Acoustic Voigt Moduli and Cubic Born Mechanical Instability (`AuLiNa2H6` and `Zn2IrH6`)
For all 47 crystals, we extract rotation-invariant Voigt moduli $(K_V^{\text{DFPT}}, G_V^{\text{DFPT}})$ from finite-difference Christoffel acoustic tensors $\boldsymbol{\Gamma}(\hat{\mathbf{q}}) = \rho[D_{\text{ac}}(q_2\hat{\mathbf{q}})-D_{\text{ac}}(q_1\hat{\mathbf{q}})]/(q_2^2-q_1^2)$ averaged over a 64-point Fibonacci sphere ($q_1=0.015, q_2=0.030\text{ Bohr}^{-1}$), projecting onto the unit longitudinal displacement $\hat{\mathbf{q}}$:
$$K_V = \frac{5}{3}\langle \hat{\mathbf{q}}\cdot\boldsymbol{\Gamma}(\hat{\mathbf{q}})\cdot\hat{\mathbf{q}}\rangle - \frac{2}{3}\langle \mathrm{Tr}\,\boldsymbol{\Gamma}(\hat{\mathbf{q}})\rangle, \qquad G_V = \frac{1}{2}\langle \mathrm{Tr}\,\boldsymbol{\Gamma}(\hat{\mathbf{q}}) - \hat{\mathbf{q}}\cdot\boldsymbol{\Gamma}(\hat{\mathbf{q}})\cdot\hat{\mathbf{q}}\rangle.$$
Christoffel acoustic analysis along $[100]$, $[110]$, $[111]$ ($q\in[0.005,0.015]\text{ Bohr}^{-1}$; small $O(q^4)$ dispersion in the unstable branches slightly shifts $(K_V, G_V)$ between the two $q$-windows, e.g., $G_V = -11.1$ vs. $-17.6\text{ GPa}$ for `AuLiNa2H6`, leaving all Born sign violations unchanged) uncovers:
1. **WS8-clean $Fm\bar{3}m$ `AuLiNa2H6` (`agm007315828`):** Despite $\omega_{\min}^{\text{WS8}}=0.0\text{ cm}^{-1}$ and raw $\Gamma$ modes $+0.75\text{ cm}^{-1}$ (optical gap $122.8\text{ cm}^{-1}$), it violates cubic Born stability under both `NO_ASR` ($C_{11}=\mathbf{-84.60}$, $C'=\mathbf{-87.94}$, $C_{12}=+91.28$, $C_{44}=+23.17\text{ GPa}$, $K_V=32.1$, $G_V=-13.5$, $[111]$ TA $=-51.96\text{ GPa}$) and `SIMPLE_ASR` ($C_{11}=\mathbf{-69.87}$, $C'=\mathbf{-75.60}$, $C_{12}=+81.34$, $C_{44}=+21.06\text{ GPa}$, $K_V=30.5$, $G_V=-11.1$, $[111]$ TA $=-44.25\text{ GPa}$). The $[110]$ TA$_1$ branch dips to $\mathbf{-16.13\text{ cm}^{-1}}$ at $q=0.060\text{ Bohr}^{-1}$ (inside the $1/8$ mesh spacing), matching QE `a2F.dos5` $\omega_{\min}=\mathbf{-15.24\text{ cm}^{-1}}$ ($-0.000139\text{ Ry}$).
2. **WS8-flagged $Fm\bar{3}m$ `Zn2IrH6` (`agm002216148`):** Violates $C_{44}>0$ under both `NO_ASR` ($C_{44}=\mathbf{-29.74\text{ GPa}}$) and `SIMPLE_ASR` ($C_{11}=+204.88$, $C'=+34.79$, $C_{12}=+135.29$, $C_{44}=\mathbf{-30.87\text{ GPa}}$, $G_V=-2.7\text{ GPa}$). Among other WS8-flagged entries, `CuKSnH6` ($G_V=-5.4\text{ GPa}$) and `CsSbH3` ($G_V=-0.2\text{ GPa}$) have negative acoustic shear moduli.
3. **Ultrasoft `Li2AuH6` (`agm006188337`):** $K_V^{\text{DFPT}}=G_V^{\text{DFPT}}=\mathbf{11.3\text{ GPa}}$, consistent with zero-point H diffusion and $23.6\%$ H–H dimerization ($T_c\to 22\text{ K}$) in 50–80 K PIMD (Ding et al. *PRB* 2026). (Trigonal `GeLiZnH6` and `In2NaH6` also exhibit small-$q$ $[001]$ pockets of $-14.5$ and $-10.3\text{ cm}^{-1}$ and already drop $<77\text{ K}$ at $\mu^*=0.16$.)

---

### 2. Cutoff-Invariant Matsubara Migdal–Eliashberg Audit Across All 47/47 Entries

Alexandria's tabulated `TcEliashberg` fixes $\mu^*(\omega_c)$ without Morel–Anderson rescaling, inflating $T_c(\mu^*=0.16)$ by $7\text{--}22\text{ K}$. For **all 47/47** entries (`a2F.dos5` and `a2F.dos10` from Alexandria 2025.08.11), we solve the unstrided linearized isotropic Matsubara Migdal–Eliashberg eigenvalue equation, retaining uniform $d\omega$ prior to the $10\text{ cm}^{-1}$ ($1.24\text{ meV}$) cutoff and rescaling
$$\frac{1}{\mu^*(\omega_c)} = \frac{1}{\mu^*(\omega_{\ln})} - \ln\!\left(\frac{\omega_c}{\omega_{\ln}}\right), \qquad \omega_c = 2 N \pi k_B T \approx 2000\text{ meV}.$$
Cross-checking `CsPtH6` at $\omega_c=2000$ vs. $3000\text{ meV}$ verifies **0.14%** drift ($93.61$ vs. $93.47\text{ K}$ at $\mu^*=0.16$). At $\mu^*=0.16$, `0/47` entries hit the Morel–Anderson Landau pole ($\min[1/\mu^*-\ln(\omega_c/\omega_{\ln})] = 0.704$); at $\mu^*=0.25$, `32/47` low-$\omega_{\ln}$ entries reach the pole and clamp at $\mu(\omega_c)=50$ (the infinite-repulsion saturation limit at $\omega_c=2000\text{ meV}$), whereas `0/6` WS8-clean top survivors clamp ($\min = 0.097$ for `Li2CuH6`).

#### 2.1 The 26 WS8-Clean Entries (Table 1)
- At **$\mu^*=0.16$ (`dos5`)**, **20/26** drop below $77\text{ K}$—including `Li2AuH6` ($75.3\text{ K}$), `GeLiZnH6` ($72.5\text{ K}$), `KAlH3` ($70.1\text{ K}$), `Al2OsH7` ($65.7\text{ K}$), `AuLi2PmH8` ($64.2\text{ K}$), `AuLiNa2H6` ($63.6\text{ K}$), `SrBe4H12` ($63.6\text{ K}$), `NaZn4H8` ($63.3\text{ K}$), `AuCaLiH6` ($61.2\text{ K}$), `K2AlH4` ($60.7\text{ K}$), and `Mg2PtH6` ($59.7\text{ K}$).
- Strictly **6/26** survive intrinsic ambient filters (Table 1): five previously unexamined $Pm\bar{3}m$/$R\bar{3}m$ stretched-$\text{H}_2$ Kubas perovskites $A^+[M(\eta^2\text{-H}_2)_3]^-$ ($d_{\text{HH}}=1.063\text{--}1.147\text{ \AA}$, reported $T_c^{\text{El}}(0.10)=129.5\text{--}155.1\text{ K}$) and `Li2CuH6`. At `dos10` ($\mu^*=0.16$), only **2/26** remain $\ge 77\text{ K}$ (`KPtH6` $78.1\text{ K}$, `RbNiH6` $79.4\text{ K}$).
- At the narrow-band RPA Coulomb benchmark scale of Bozier & Pickard (`arXiv:2610.12563`: $\mu_{\text{RPA}}=0.24$ in $\text{LaSc}_2\text{H}_{24}$, $0.30$ in $\text{H}_3\text{S}$, $0.33$ in $\text{YSbH}_6$, $0.62$ [$\mu^*_{\text{ME}}\approx 0.39$] in $\text{Mg}_2\text{IrH}_6$), **0/26** reach $77\text{ K}$ at $\mu^*=0.25$ ($\max 66.5\text{ K}$, $\max\mu^*_{77}=0.232$; material-specific RPA $\mu$ is uncomputed for these 6 phases).

**Table 1. All 6 / 26 WS8-clean Alexandria hydrides surviving intrinsic ambient-pressure filters ($T_c^{\text{ME}}(\mu^*=0.16, \text{dos5}) \ge 77\text{ K}$), with equilibrium-synthesis limits and ambient metastable barriers.**

| ID | Formula | Motif & $d_{\text{HH}}$ (\AA) | $K_V$ (GPa) | `ME_d5` ($0.10/0.16/0.25$) [K] | $\mu^*_{77}$ | `d10` ($0.16$) [K] | $\lambda_{\text{d1}}/\lambda_{\text{d10}}$ | $E_{\text{hull}}^{\text{raw}}$ (meV/at) | Eq. $P_{\text{syn}}$ | MatPES-50 ($K_V/0.7K_V$) | $\Delta G_{\text{out}}$ ($300/77$ K, meV/H) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `agm003770109` | $\text{KPtH}_6$ | Kubas $R\bar{3}m$, `1.147` | `48.4` | `168.0 / 125.0 / 66.5` | `0.232` | `78.1` | `2.81x` | `148.1` | $\infty$ (`+94.2`) | `+379.6 / +223.9` | `+554.1 / +420.8` |
| `agm007357923` | $\text{RbNiH}_6$ | Kubas $Pm\bar{3}m$, `1.063` | `60.3` | `137.5 / 98.6 / 47.9` | `0.196` | `79.4` | `2.23x` | `180.7` | `11.5` GPa | `+410.1 / +275.4` | `+791.8 / +658.6` |
| `agm003770106` | $\text{RbPtH}_6$ | Kubas $Pm\bar{3}m$, `1.139` | `56.0` | `142.0 / 96.5 / 38.2` | `0.187` | `62.6` | `3.26x` | `139.0` | $\infty$ (`+9.3`) | `+469.7 / +309.6` | `+529.9 / +396.7` |
| `agm011714464` | $\text{CsNiH}_6$ | Kubas $Pm\bar{3}m$, `1.064` | `56.6` | `132.7 / 94.1 / 43.8` | `0.188` | `72.1` | `2.76x` | `180.6` | `15.5` GPa | `+221.5 / +78.5` | `+640.7 / +507.5` |
| `agm003770107` | $\text{CsPtH}_6$ | Kubas $Pm\bar{3}m$, `1.147` | `53.9` | `140.5 / 93.6 / 34.0` | `0.182` | `58.1` | `3.94x` | `124.2` | `7.0` GPa | `+304.0 / +138.3` | `+490.4 / +357.2` |
| `agm006188328` | $\text{Li}_2\text{CuH}_6$ | $Fm\bar{3}m$, `2.152` | `23.3` | `103.2 / 77.9 / 45.0` | `0.162` | `62.9` | `1.52x` | `258.4` | $\infty^*$ (`+190.0`) | `-6.7 / -114.3`$\dagger$ | `+740.6 / +607.4` |

*Table 1 notes: $\Delta G_{\text{out}} \equiv -\Delta G_{\text{rxn}}(\text{H-loss}) > 0$ matches Table 3. $^*$Rigid-solid $P_{\text{syn}}=\infty$ breaks down for soft `Li2CuH6` ($K_V=23.3$ GPa) under finite compressibility: $^\dagger E_{\text{hull}}^{50} = -6.7$ meV/at at $K_V$ (`+70.5` at $1.3K_V$; BM3 $K'=3.5/4.0/4.5$: `-52.6/-6.7/+26.5` meV/at; unresolved pending direct 50 GPa DFT).*

#### 2.2 Independent Audit of All 21 WS8-Unresolved Entries (Table 2)
Independently of WS8 interpolation, **19/21** WS8-unresolved entries already fall below $77\text{ K}$ at $T_c^{\text{ME}}(\mu^*=0.16, \text{dos5})$ (Table 2). Only **2/21** exceed $77\text{ K}$ at `dos5` (and **0/21** at `dos10` or $\mu^*=0.25$): soft-pole/PIMD-collapsed `Li2AgH6` ($84.9\text{ K}$ `dos5`, $72.7\text{ K}$ `dos10`, $71.3\text{ K}$ saturated at $\mu^*=0.25$) and soft-pole/WS8-flagged `Li2BH6` ($83.3\text{ K}$ `dos5`, $75.3\text{ K}$ `dos10`, $57.3\text{ K}$ saturated at $\mu^*=0.25$, 42 negative bins, $E_{\text{hull}}^{\text{raw}}=432.4\text{ meV/at}$, $\Delta G_{\text{out}} = +4051.1/+3917.9\text{ meV/H}$ at $300/77\text{ K}$ to `LiBH4+LiH+H2`). Across **all 47/47 combined**, **0 / 47** reach $77\text{ K}$ at $\mu^*=0.25$.

**Table 2. Independent audit of all 21 / 47 WS8-flagged (dynamically unresolved) Alexandria entries, ordered by $T_c^{\text{ME}}(\mu^*=0.16, \text{dos5})$.**

| ID | Formula | $\omega_{\min}^{\text{WS8}}$ ($\text{cm}^{-1}$) @ $\mathbf{q}_{\min}$ | `ME_d5` ($0.10/0.16/0.25$) [K] | `d10` ($0.16$) [K] | $E_{\text{hull}}^{\text{raw}}$ (meV/at) | Eq. $P_{\text{syn}}$ | Independent Diagnostics |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `agm006188332` | $\text{Li}_2\text{AgH}_6$ | $-36.3$ `(0.5,0.125,0.875)` | `121.7 / 84.9 / 71.3` | `72.7` | `374.8` | $\infty$ | Soft pole ($\lambda=70.2,\omega_{\ln}=2.8$ K); PIMD collapse [Ding 2026] |
| `agm006188326` | $\text{Li}_2\text{BH}_6$ | $-183.0$ `(0.75,0.5,0.25)` | `110.5 / 83.3 / 57.3` | `75.3` | `432.4` | `28.0` GPa | Soft pole ($\lambda=5.6,\omega_{\ln}=90.1$ K); MatPES-50 `+216.7/+146.9` meV/at; `+4.05` eV/H |
| `agm071021503` | $\text{PdH}_4$ | $-362.5$ `(0.5,0.5,0.5)` | `95.8 / 71.0 / 46.0` | `66.8` | `381.1` | $\infty$ | PBE $6^3$ stable soft $H$-mode; 300 K AIMD decomp. [Li 2026] |
| `agm002216148` | $\text{Zn}_2\text{IrH}_6$ | $-18.5$ `(0.125,0.125,0)` | `102.6 / 69.0 / 41.3` | `38.8` | `228.1` | $\infty$ | Born $C_{44}=-30.9$ (`SIMPLE_ASR`), $-29.7$ GPa (`NO_ASR`) |
| `agm005506691` | $\text{RbInH}_3$ | $-152.4$ `(0.5,0.5,0.5)` | `88.3 / 65.8 / 53.9` | `63.5` | — | — | Soft pole ($\lambda=9.8,\omega_{\ln}=47.5$ K) |
| `agm002486576` | $\text{RbInH}_3$ | $-35.3$ `(0.5,0.5,0.625)` | `90.5 / 65.6 / 56.1` | `63.2` | `138.3` | `5.0` GPa | Soft pole ($\lambda=10.3,\omega_{\ln}=55.8$ K) |
| `agm007231595` | $\text{AuLi}_2\text{SmH}_8$ | $-20.8$ `(0,0.5,0.5)` | `89.6 / 63.9 / 39.1` | `47.3` | `233.0` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm006188443` | $\text{Na}_2\text{HgH}_6$ | $-153.6$ `(0.25,0.75,0.5)` | `87.8 / 58.9 / 49.4` | `53.8` | `423.1` | $\infty$ | Soft pole ($\lambda=15.7,\omega_{\ln}=13.9$ K) |
| `agm005828830` | $\text{HgPbH}_6$ | $-316.0$ `(0,0.5,0)` | `82.6 / 56.8 / 37.9` | `49.5` | `522.4` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm007071154` | $\text{CuLiNdH}_6$ | $-185.6$ `(0,0,0.5)` | `76.7 / 53.2 / 32.9` | `42.3` | `201.8` | `91.5` GPa | `ME_d5(0.16) < 77 K` |
| `agm005097980` | $\text{CuLaLiH}_6$ | $-89.5$ `(0.375,0.375,0.5)` | `75.1 / 52.5 / 33.9` | `40.8` | `177.4` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm002494797` | $\text{NaGaH}_3$ | $-56.5$ `(0.125,0.125,0.125)` | `75.2 / 51.9 / 30.3` | `49.5` | `177.8` | `11.5` GPa | `ME_d5(0.16) < 77 K` |
| `agm006658547` | $\text{KZnH}_3$ | $-428.1$ `(0.5,0.5,0.5)` | `69.4 / 51.4 / 39.9` | `50.4` | `124.1` | `6.5` GPa | Soft pole ($\lambda=5.8,\omega_{\ln}=85.7$ K); sole MatPES-50 match |
| `agm003732200` | $\text{CsSbH}_3$ | $-20.8$ `(0,0.875,0.875)` | `77.2 / 49.8 / 18.7` | `37.1` | — | — | Acoustic $G_V=-0.2$ GPa |
| `agm006196001` | $\text{Al}_2\text{RuH}_7$ | $-34.9$ `(0,0.75,0)` | `72.2 / 49.2 / 33.9` | `42.7` | `396.2` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm007049769` | $\text{CuMgSrH}_6$ | $-163.7$ `(0,0,0.5)` | `68.3 / 49.2 / 33.5` | `49.9` | `205.6` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm002490658` | $\text{KTlH}_3$ | $-83.7$ `(0.5,0.5,0.5)` | `71.1 / 49.2 / 35.3` | `48.0` | `229.9` | `24.0` GPa | `ME_d5(0.16) < 77 K` |
| `agm006912450` | $\text{GaInLiH}_6$ | $-146.0$ `(0,0.5,0.5)` | `70.8 / 46.4 / 26.4` | `33.4` | `238.5` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm007107221` | $\text{CuLiPmH}_6$ | $-83.0$ `(0,0,0.5)` | `69.8 / 46.1 / 23.5` | `36.8` | `210.6` | $\infty$ | `ME_d5(0.16) < 77 K` |
| `agm006877513` | $\text{CuKSnH}_6$ | $-30.9$ `(0,0.875,0)` | `68.4 / 43.6 / 24.4` | `41.5` | `335.3` | `36.0` GPa | Acoustic $G_V=-5.4$ GPa |
| `agm006689387` | $\text{Al}_2\text{Pt}_2\text{H}_8$ | $-75.1$ `(0.25,0.75,0.75)` | `2.2 / 0.0 / 0.0` | `0.0` | `323.0` | $\infty$ | Neg. QE $\lambda$ ($-10.6\to -0.66$, 494 neg. bins) |

---

### 3. Equilibrium-Synthesis Limits (0–50 GPa), Metastable Barriers, and Named External Predictions

All hulls use raw uncorrected VASP PBE 2025 total energies with consistent molecular $\text{H}_2$ (`agm073370398`, $-3.3920776\text{ eV/H}$), cross-checked against correction-free MatPES 0 and 50 GPa hulls (formation energies for `Cs2PtH6`, `Rb2NiH6`, `Cs2NiH6`, `K6Al4H18` agree between PBE 2025 and MatPES 0 GPa to $\max|\Delta\Delta H_f|=\mathbf{7.9\text{ meV/at}}$). Because PC-6826 permits **metastable** phases, these static hull and synthesis-pressure calculations strictly bound **equilibrium thermodynamic synthesis** in $0\text{--}50\text{ GPa}$ and do **not** exclude hypothetical non-equilibrium routes to the 6 intrinsic survivors in Table 1.

#### 3.1 Equilibrium-Synthesis Limits (45 OPTIMADE Entries & 6 Intrinsic Survivors)
1. **Raw PBE 2025 Hull & Rigid-Solid $P_{\text{syn}}$:** **0/45** OPTIMADE-matched entries lie on the raw 0 GPa hull ($E_{\text{hull}}^{\text{raw}}=124.1\text{--}522.4\text{ meV/at}$). Under $\Delta G(P,T)=E_{\text{hull}}^{\text{raw}}+\Delta V_{\text{solids}}P - w_{\text{H}_2}\Delta\mu_{\text{H}}(P,T)$ with our stitched $\text{H}_2$ EOS, **32/45** have rigid-solid equilibrium $P_{\text{syn}}=\infty$, including `KPtH6` ($\min\Delta G_{300\text{ K}}=+94.2\text{ meV/at}$), `RbPtH6` ($+9.3\text{ meV/at}$), and `Li2CuH6` ($+190.0\text{ meV/at}$).
2. **MatPES 50 GPa Interception Across ALL 6 Intrinsic Survivors + `Li2BH6*`:** Using same-POTCAR MatPES $\Delta H_{\text{el}}(50\text{ GPa})$ (`Li`/`Cu`/`B` refs from `matpes_mp_convex_hull.json.bz2`) and BM2 at $K_V^{\text{DFPT}}$, **all 5 Kubas perovskites** sit far above 50 GPa facets (`KPtH4+H2`, `RbPtH4+H2`, `CsPtH4+H2`, `Cs3NiH6+NiH2+H2`, `RbH5+NiH`): **+379.6** (`KPtH6`), **+469.7** (`RbPtH6`), **+304.0** (`CsPtH6`), **+221.5** (`CsNiH6`), and **+410.1** meV/at (`RbNiH6`), remaining `+223.9`, `+309.6`, `+138.3`, `+78.5`, `+275.4` meV/at at $0.7K_V$—closing **0/5 Kubas perovskites** at 50 GPa. Likewise, WS8-unresolved `Li2BH6*` ($K_V=76.4$ GPa) sits **+216.7** (`+146.9` at $0.7K_V$) meV/at above insulating `LiBH4+LiH+H2`. Conversely, for **soft `Li2CuH6`** ($K_V=23.3$ GPa), rigid-solid $P_{\text{syn}}=\infty$ breaks down under finite compressibility: against `LiCuH2+Li3CuH4+H2`, BM2 gives `-6.7` (`-114.3` at $0.7K_V$, `+70.5` at $1.3K_V$) and BM3 ($K'=3.5/4.0/4.5$) spans **-52.6 / -6.7 / +26.5** meV/at, leaving `Li2CuH6` equilibrium-unresolved at 50 GPa pending direct DFT (while already borderline: `ME_d5(0.16)=77.9 K`, `dos10=62.9 K`, $G_V=10.9$ GPa).
3. **$0\text{--}50\text{ GPa}$ Closure of `CsPtH6`:** Fitting `CsPtH4` compression ($V_0=16.373$ `agm007358713` to $V_{50}=8.44\text{ \AA}^3/\text{at}$ `agm007367454`) gives $K_0^{\text{eff}}=\mathbf{19.9\text{ GPa}}$; combining `0.75 CsPtH4 + 0.25 H2` with `0.5625 Cs2PtH6 + 0.0625 Pt + 0.375 H2` closes `CsPtH6` across $0\text{--}50\text{ GPa}$ at $1000\text{ K}$ ($\min\Delta G=\mathbf{+50.2\text{ to }+71.9\text{ meV/at}}$ stitched, and $\mathbf{+48.7\text{ to }+64.2\text{ meV/at}}$ under pure Joubert(1000 K), across $K_0(\text{Cs}_2\text{PtH}_6)\in[18,35]\text{ GPa}$).

#### 3.2 Physical Barriers Confronting Hypothetical Metastable Routes to the 6 Intrinsic Survivors
Any non-equilibrium route to `KPtH6`, `RbNiH6`, `RbPtH6`, `CsNiH6`, `CsPtH6`, or `Li2CuH6` faces four obstacles:
- **Ambient $\text{H}_2$-outgassing driving forces ($\Delta G_{\text{out}} \equiv -\Delta G_{\text{rxn}} > 0$, unified with Section 4) along pre-dimerized Kubas pairs ($1.063\text{--}1.147\text{ \AA}$):** $+490.4\text{ to }+791.8\text{ meV/H}$ at $300\text{ K}$ and $+357.2\text{ to }+658.6\text{ meV/H}$ at $77\text{ K}$ across all 6 survivors (Table 1; `Li2CuH6` is also soft, $K_V=23.3$, $G_V=10.9\text{ GPa}$).
- **Competing lower-energy polymorphs:** `KPtH6` $+59.8\text{ meV/at}$ above $Pm$ `agm104864187`; `RbPtH6` $+25.7\text{ meV/at}$ above $C2/m$ `agm005786533` and $+8.8\text{ meV/at}$ above $2.53\text{ eV}$-gap insulator `agm007361898`; `RbNiH6` $+33.3\text{ meV/at}$ above $P4/mmm$ `agm006673678` and $+24.8\text{ meV/at}$ above $1.33\text{ eV}$-gap insulator `agm007361873`; `CsNiH6` $+19.2\text{ meV/at}$ above $Pmmm$ `agm091480054` (and `KAlH3`, $70.1\text{ K}$, $+163.4\text{ meV/at}$ above $2.77\text{ eV}$-gap $Imm2$ `agm005838825`).
- **Smearing collapse & uncomputed RPA/PIMD:** $\lambda_{\text{d1}}/\lambda_{\text{d10}}=2.23\text{--}3.94\times$ in the five Kubas phases (4/6 drop $<77\text{ K}$ at `dos10`); none reach $77\text{ K}$ at $\mu^*=0.25$, and SSCHA/PIMD stability is untested.

#### 3.3 Explicitly Named External 2022–2026 Ambient-Pressure $>77\text{ K}$ Predictions
Rather than making any sweeping claim over all published predictions, we restrict our external assessment strictly to the named systems below:
1. **Named predictions facing established barriers:**
   - **Bcc $Im\bar{3}m$ $M\text{H}_4$ (`PtH4`, `PdH4`, `AuH4`; Li et al., *JMCC* **14**, 20017, 2026, `arXiv:2511.04222`):** In Li et al.'s own $6^3$ PBE Table 1, `PtH4` already falls to **$62\text{ K}<77\text{ K}$ at $\mu^*=0.15$** ($84/79/62\text{ K}$ at $\mu^*=0.10/0.13/0.15$), has raw PBE 2025 $E_{\text{hull}}=\mathbf{205.6\text{ meV/at}}$ ($+126.2\text{ meV/at}$ above $2.31\text{ eV}$-gap $I4_1md$ `agm005545058`), rigid equilibrium $P_{\text{syn}}=\infty$ ($\min\Delta G_{300\text{ K}}=+75.8\text{ meV/at}$), and $+78.9\text{ meV/at}$ above `PtH2+H2` on MatPES 50 GPa ($K_0=90\text{ GPa}$; $-4.6\text{ meV/at}$ at $0.7 K_0$). While `PtH4` survives 20 ps 300 K AIMD, `PdH4` ($381.1\text{ meV/at}$ raw, $+304.1\text{ meV/at}$ at 50 GPa) and `AuH4` ($432\text{ meV/at}$) diffuse/decompose in Li et al.'s 300 K AIMD.
   - **`Li2AuH6`, `Li2AgH6` (Gao et al. *Nat. Commun.* 2025):** Equilibrium $P_{\text{syn}}=\infty$ ($231.9, 374.8\text{ meV/at}$), `Li2AuH6` $K_V=11.3\text{ GPa}$ and $T_c^{\text{ME}}(0.16)=75.3\text{ K}$, and 50–80 K PIMD collapses `Li2AgH6` completely and drops `Li2AuH6` to $22\text{ K}$ (Ding et al. *PRB* 2026).
   - **`BaSiH8`, `LaBH8`, `LaBeH8`:** SSCHA shifts $p_{\text{dyn}}$ to $20\text{ GPa}$ (`BaSiH8`, Lucrezi 2023) and $77\text{ GPa}$ (`LaBH8`, Belli & Errea 2022); experiment finds `LaBeH8` $P_{\min}\approx 80\text{ GPa}$ (Song 2023) and ambient-recovered `BaSiH8` becomes a non-superconducting degenerate semiconductor below $40\text{ GPa}$ (Semenok `arXiv:2603.14051`).
2. **Named unrefuted anharmonic-stabilization theoretical candidates (outside Alexandria `imag=False`):**
   - **$R3m$ $\text{RbPH}_3$ (Dangić et al., *Comput. Mater. Today* **8**, 100043, 2025; `arXiv:2411.03822`):** Cubic $Pm\bar{3}m$ `agm002496340` is harmonically unstable (`imag=True` in Alexandria shard 41, $+403.3\text{ meV/at}$ DB hull). With SSCHA quantum anharmonicity, $Pm\bar{3}m\to R3m$ occurs near $20\text{ GPa}$ ($17.5\text{--}23.9\text{ GPa}$), and harmonic ZPE puts $R3m$ on-hull at $30\text{ GPa}$ ($-3\text{ meV/at}$ at $0\text{ K}$, $-7\text{ meV/at}$ at $1000\text{ K}$, vs. $+33\text{ meV/at}$ BOES at $25\text{ GPa}$ against solid-state $\frac{3}{5}\text{RbPH}_2+\frac{1}{5}\text{P}+\frac{1}{5}\text{Rb}_2\text{PH}_9$). Crucially, `RbPH3` **already clears full *ab initio* RPA Coulomb + variable-DOS Eliashberg theory at $0\text{ GPa}$** (elk-FLAPW $\mu_{\text{RPA}}=0.39\implies\mu^*=0.26\implies 101\text{ K}$; explicit $W(\varepsilon,\varepsilon')$ gives **$\mathbf{90\text{ K}}$ isotropic / $\mathbf{94.3\text{ K}}$ 3-band multiband** vs. $126\text{ K}$ at $\mu^*=0.14$). Four open hurdles remain: (i) *4th-order SSCHA convergence at $0\text{ GPa}$* (SM Sec. C: $2^3$ 4th-order stabilizes commensurate modes but gives imaginary interpolated off-grid modes $\sim -150\text{ cm}^{-1}$, while $3^3$ auxiliary phonons interpolate stably but RAM limits omitted the 4th-order term, leaving 3rd-order Hessian modes to $\sim -430\text{ cm}^{-1}$); (ii) *$30\text{ GPa}$ decompression scale & ambient insulator competition* (generic H-loss cliff $+0.696\text{--}0.830\text{ eV/H}$ at $300\text{ K}$ / $+0.585\text{--}0.719\text{ eV/H}$ at $77\text{ K}$, noting the $25\text{--}30\text{ GPa}$ hull facet is solid-state while ambient $2.37\text{ eV}$-gap insulating $P1$ `agm011137465` sits $9.8\text{ meV/at}$ above the Alexandria hull); (iii) *untested non-Gaussian PIMD & H-migration barrier $E_a$*; and (iv) *no experimental synthesis yet*.
   - **CsCl-type $\text{ThWH}_{12}$ (Ma et al., `arXiv:2612.34676`, Dec 2026):** Claimed anharmonically stable at $0\text{ GPa}$ ($95\text{--}102\text{ K}$, $P_{\text{hull}}\approx 32\text{ GPa}$); open hurdles: untested $E_a$, RPA $\mu^*$ (Th-$5f$/W-$5d$ and $T_{2u}$ H states), PIMD, and $^{232}\text{Th}$ radioactivity.
3. **Explicitly outside this audit:** $\text{Mg}_2\text{IrH}_6$ (Dolui 2024; Sanna 2024; Hansen 2024; Bozier & Pickard 2026 RPA $\mu=0.62\implies\mu^*_{\text{ME}}\approx 0.39$, $-40\text{ K}$ suppression), carrier-doped $\text{MgAlFeH}_6$ (Xu 2026), and $\text{SrAuH}_3$ (Li 2024) are outside Alexandria `imag=False` and not evaluated in our script.

---

### 4. Gibbs–Duhem Decompression Front-Loading Law and Osmond et al. (*PRL* 2026) Across 12 Benchmarks

Integrating the Gibbs–Duhem relation $\partial(\mu_{\text{H}}^{\text{H}_2}-\mu_{\text{H}}^{\text{site}})/\partial P = v_{\text{H}}^{\text{H}_2}(P,T)-\bar{v}_{\text{H}}^{\text{site}}(P)$ from $P_0=1\text{ bar}$ to the equilibrium occupancy/stabilization pressure $P_{\text{eq}}$ gives the ambient H-vacancy emission driving force ($\text{MH}_x\to\text{MH}_{x-\delta}+\frac{\delta}{2}\text{H}_2$):
$$\Delta G_{\text{out}}(1\text{ bar}, T; P_{\text{eq}}) = \big[\mu_{\text{H}}^{\text{H}_2}(P_{\text{eq}}, T) - \mu_{\text{H}}^{\text{H}_2}(1\text{ bar}, T)\big] - \int_{1\text{ bar}}^{P_{\text{eq}}} \bar{v}_{\text{H}}^{\text{site}}(P)\,dP.$$

1. **Stitched $\text{H}_2$ EOS & $\bar{v}_{\text{H}}^{\text{site}}(P)$ Calibration:** Stitching Joubert (2010) fluid $\text{H}_2$ ($P\le 10$ GPa) to Loubeyre et al.'s (1996) $300$ K Vinet solid isotherm ($P>10$ GPa; $\le 1.13\%$ diff over $10$–$100$ GPa; using this $300$ K isotherm above 10 GPa makes the $300\to 77$ K shift uniformly $0.111$ eV/H, within $\le 0.030$ eV/H of pure Joubert for $P_{\text{eq}}\le 100$ GPa) with NIST-JANAF entropy ($<0.3\%$), calibrated on MatPES 50 GPa La–H DFT ($\text{LaH}_3\to 4.5$: **1.701**, $\text{LaH}_{4.5}\to 7$: **2.610 $\text{\AA}^3/\text{H}$**) and Osmond et al.'s 53 GPa A15 cell ($a=6.4254(7)\text{ \AA}$, $V=33.160\text{ \AA}^3/\text{La}$, $\bar{v}_{\text{H}}^{\text{inc}}=\mathbf{1.854\text{ \AA}^3/\text{H}}$ vs. $\text{LaH}_3$), confirms $v_{\text{H}0}\in[2.0,2.8]\text{ \AA}^3/\text{H}$ (BM2 $K_{\text{H}}=100$ GPa, $1.55$–$2.17\text{ \AA}^3/\text{H}$ at 50 GPa).
2. **Low-Pressure Front-Loading Law:** Above $100\text{ GPa}$, $v_{\text{H}}^{\text{H}_2}\approx\bar{v}_{\text{H}}^{\text{site}}$, whereas below $30\text{ GPa}$ it diverges logarithmically into gas phase ($k_B T\ln(P/P_0)$). Thus **47.6% ($v_{\text{H}0}=2.0$), 51.7% ($2.4$), to 57.8% ($2.8\text{ \AA}^3/\text{H}$) of the entire $150\text{ GPa}\to 1\text{ bar}$ outgassing penalty at $300\text{ K}$ occurs in the final $30\text{ GPa}\to 1\text{ bar}$**.
3. **Osmond et al. (*PRL* 2026) Inversion & 12-Benchmark Map (Table 3):** In A15 $\text{LaH}_{5.75-x}$, $24k$ sites ($3\text{ H/La}$) persist to $4\text{ GPa}$, $16i$ sites ($2\text{ H/La}$) empty below $75\text{ GPa}$, and superconducting $6c$ sites ($0.75\text{ H/La}$) undergo a reversible SIT at $P_{\text{SIT}}=94\text{ GPa}$ ($T_c=98\to 0\text{ K}$), giving $\Delta G_{\text{out}}^{6c}(300\text{ K})=\mathbf{+1.054\text{ to }+1.421\text{ eV/H}}$ ($+0.943\text{--}1.310\text{ eV/H}$ at $77\text{ K}$). Ternary alloying down to $67\text{ GPa}$ ($(\text{La,Ce})_4\text{H}_{23}$, Wang et al. *JACS* 2026) cuts this cliff by only **10.6%–14.4%**, and cooling $300\to 77\text{ K}$ saves only $0.111\text{ eV/H}$. Both unrefuted anharmonic candidates—$\text{RbPH}_3$ ($30\text{ GPa}$, $+0.696\text{--}0.830\text{ eV/H}$ at $300\text{ K}$) and $\text{ThWH}_{12}$ ($32\text{ GPa}$, $+0.714\text{--}0.856\text{ eV/H}$)—sit directly above experimental $\text{Mg}_2\text{RhH}_6$ ($28.3\text{ GPa}$) and $\text{BaSiH}_8$ ($25.0\text{ GPa}$), making cryogenic kinetic retention ($E_a$) decisive.

**Table 3. Unified Gibbs–Duhem H-vacancy outgassing driving force across 12 experimental and predicted high-pressure benchmarks ($v_{\text{H}0}\in[2.0,2.8]\text{ \AA}^3/\text{H}$, $K_{\text{H}}=100\text{ GPa}$).**

| Benchmark System | $P_{\text{eq}}$ (GPa) | $T_c$ (K) | $\Delta\mu_{\text{H}}(300\text{ K})$ | $\Delta G_{\text{out}}(300\text{ K})$ [eV/H] | $\Delta G_{\text{out}}(77\text{ K})$ [eV/H] | Observed / Predicted Decompression Regime |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| $\text{BaSiH}_8$ (Semenok Mar 2026) | `25.0` | `0` (`<40` GPa) | `1.043` | `+0.646 .. +0.760` | `+0.536 .. +0.649` | Recovered to 1 bar; H-isomerization SIT `<40` GPa |
| $\text{Mg}_2\text{RhH}_6$ (Wu JACS 2026) | `28.3` | `29` (`53` GPa) | `1.125` | `+0.680 .. +0.807` | `+0.569 .. +0.697` | FCC intact to 0.66 GPa; H-loss SIT at 28.34 GPa |
| $\text{RbPH}_3$ (Dangić 2025, pred.) | `30.0` | `94.3` (RPA) | `1.165` | `+0.696 .. +0.830` | `+0.585 .. +0.719` | Unrefuted anharmonic 0 GPa pred.; $3^3$ 4th-ord./$E_a$/PIMD open |
| $\text{ThWH}_{12}$ (Ma Dec 2026, pred.) | `32.0` | `95–102` | `1.212` | `+0.714 .. +0.856` | `+0.603 .. +0.745` | Unrefuted anharmonic 0 GPa pred.; $E_a$/RPA/PIMD open; $^{232}\text{Th}$ |
| $\text{YSbH}_6$ (Caussé Mar 2026, pred.) | `50.0` | `100` (RPA) | `1.591` | `+0.848 .. +1.060` | `+0.737 .. +0.950` | A15 $P_{\text{dyn}} = 20$ GPa ($E_{\text{hull}}\approx 100$ meV/at @ 50 GPa) |
| A15 $(\text{La,Ce})_4\text{H}_{23}$ (Wang 2026) | `67.0` | `78` (`89` GPa) | `1.903` | `+0.942 .. +1.217` | `+0.832 .. +1.106` | Lowest experimental A15 `>77` K synthesis pressure |
| $\text{LaBH}_8$ (Belli 2022, SSCHA) | `77.0` | `126` | `2.071` | `+0.988 .. +1.297` | `+0.877 .. +1.187` | Quantum anharmonic lattice collapse `<77` GPa |
| $\text{LaBeH}_8$ (Song 2023) | `80.0` | `110` | `2.120` | `+1.001 .. +1.320` | `+0.890 .. +1.210` | Experimental dynamical limit $P_{\min} \approx 80$ GPa |
| A15 $\text{LaH}_{5.75-x}$ (Osmond 2026) | `94.0` | `98` (`94` GPa) | `2.338` | `+1.054 .. +1.421` | `+0.943 .. +1.310` | A15 intact to 4 GPa; $6c$ H-vacancy SIT at 94 GPa |
| $\text{LaH}_{10}$ (Minkov 2025) | `120.0` | `191` ($C2/m$) | `2.711` | `+1.134 .. +1.584` | `+1.023 .. +1.474` | Reversible $Fm\bar{3}m \to C2/m$ distortion `<138` GPa |
| $\text{H}_3\text{S}$ (Drozdov / Einaga) | `150.0` | `203` | `3.099` | `+1.203 .. +1.745` | `+1.092 .. +1.634` | $Im\bar{3}m \to R3m$ symmetry-breaking distortion `<150` GPa |
| $\text{CaH}_{6-\delta}$ (Jia / Zhao 2026) | `165.0` | `215` | `3.280` | `+1.231 .. +1.817` | `+1.120 .. +1.706` | H-loss SIT `<165` GPa ($\delta\le 0.45$), shear collapse `<125` GPa |

---

### 5. Quantitative Four-Constraint Experimental Feasibility Window

For a free-standing crystalline slab of thickness $L$ (two-sided outgassing, half-thickness $h=L/2$), Crank's short-time Fickian diffusion law gives the **fractional** hydrogen loss $f_{\text{SC}} \equiv M_t/M_\infty = \Delta x / x_0 = (4/L)\sqrt{D t/\pi}$ with $D(T)=D_0 e^{-E_a/k_B T}$. Requiring $\tau_{\text{SC}}=\pi f_{\text{SC}}^2 L^2/(16 D(T)) \ge t_{\text{hold}}$ for a $5\%$ fractional H-loss limit ($f_{\text{SC}}=0.05$, i.e. $\sim 0.29\text{ H/La}$ in A15 $\text{LaH}_{5.75}$) yields:
$$E_a \ge k_B T \ln\!\left(\frac{16\,D_0\,t_{\text{hold}}}{\pi\,f_{\text{SC}}^2\,L^2}\right).$$
For $L=1\,\mu\text{m}$ and $D_0=10^{-3}\text{ cm}^2/\text{s}$, 1-day retention at $77\text{ K}$ requires **$E_a \ge 0.202\text{ eV}$** (bracket $[0.157, 0.248]\text{ eV}$ for $L\in[0.1,10]\,\mu\text{m}$, $D_0\in[10^{-4},10^{-2}]\text{ cm}^2/\text{s}$; 1 year at $77\text{ K}$: $\ge 0.242\text{ eV}$; 1 day at $300\text{ K}$: $\ge 0.788\text{ eV}$). *Sensitivity:* an *absolute* stoichiometry drop $\Delta x=0.05$ in $x_0=5.75$ ($f_{\text{SC}}=0.0087$) raises the 1-day floor to $0.226\text{ eV}$ at $77\text{ K}$ ($0.879\text{ eV}$ at $300\text{ K}$); a one-sided substrate-backed film lowers the $77\text{ K}$ floor by $k_B T\ln 4 = 0.009\text{ eV}$.

Synthesizing Sections 1–4 isolates four simultaneous constraints for any future ambient-pressure $T_c>77\text{ K}$ hydride:
1. **Thermodynamic or Non-Equilibrium Route:** $P_{\text{eq}}\lesssim 10\text{--}20$ GPa ($\Delta G_{\text{out}}(77\text{ K})\lesssim 0.4\text{--}0.5$ eV/H)—empirically illustrated by $\text{Mg}_4\text{Pt}_3\text{H}_6$, synthesized at $8.6$–$24.4$ GPa and retained at 1 bar with $T_c = 2.9$ K by Lu et al. (*PRB* 2025, `arXiv:2505.22546`), far below 77 K—or a $w_{\text{H}_2}=0$ solid-state precursor ($\Delta V_{\text{solids}}<0$), or an explicit non-equilibrium route bypassing competing insulators.
2. **Cryogenic Kinetic & Anti-Dimerization Floor:** $E_a\gtrsim 0.20\text{--}0.25\text{ eV}$ at $77\text{ K}$ ($\ge 0.79\text{ eV}$ at $300\text{ K}$) plus rigid covalent confinement ($d_{\text{HH}}\gtrsim 1.4\text{ \AA}$) suppressing proton-tunneling dimerization and covalent isomerization.
3. **Dense-BZ Dynamical & Born Elastic Robustness:** Positive harmonic or converged 4th-order anharmonic phonons across zone boundaries and small-$q$ shells ($q<0.1\text{ Bohr}^{-1}$), positive Born constants ($C_{11}, C', C_{44}>0$), and $K_V\gtrsim 35\text{--}50\text{ GPa}$.
4. **RPA-Coulomb-Robust Pairing:** Cutoff-invariant or full *ab initio* RPA Eliashberg pairing maintaining $T_c>77\text{ K}$ at $\mu^*_{77}\ge 0.20\text{--}0.25$ across broadening (`dos5`–`dos10`) and anharmonic renormalization.

## Verification

All numerical claims (47/47 DFPT/artifacts/Eliashberg, Born elasticity, raw/MatPES-50 equilibrium hulls, polymorph/outgassing barriers, 12 decompression benchmarks, Fickian barrier floor) are reproduced offline from `data/pc6826_bundle.json.gz` (2.6 MB, CC-BY-4.0) by `verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero network, CWD-independent; explicit off-mesh QE DFPT was not run, and all 21 WS8-flagged entries are asserted as dynamically unresolved).

Command executed from `/tmp` with warnings elevated to errors:
```bash
cd /tmp && python3 -u -W error /workspace/submission/PC-006826/verify.py
```

Verbatim output (exit code `0`, runtime `48.69 s`):
```text
==========================================================================
PC-006826 VERIFICATION SUITE (OFFLINE, STDLIB + NUMPY + SCIPY ONLY)
==========================================================================
Dataset: 39002 Alexandria hydrides -> 47 imag=False with max(Tc_AD, Tc_El)(mu*=0.10) >= 77 K (a2F: 47/47)

--- SECTION 1: 47/47 QE DFPT Coarse Reproduction, WS8 Flags (Unresolved), Artifacts & Born Elasticity ---
  Coarse DFPT frequency reproduction (47/47 crystals): max_err = 0.004275 cm^-1
  WS8 Fourier-interpolation flagged (<-15 cm^-1, DYNAMICALLY UNRESOLVED pending explicit DFPT): 21/47 (strictly off-coarse: 21/21); WS8-clean: 26/47
  QE a2F.dos5 audit (47/47): 20/47 have negative bins (<-1e-6); 6/47 have soft-mode-pole inflation (QE d5 lam>5 & w_ln<100 K).
  Flagged examples: KZnH3=-428.1, PdH4=-362.5 cm^-1 @ [0.5, 0.5, 0.5] (note: Li et al. 2511.04222 PBE 6^3 DFPT reports stable softened H-mode, 300 K AIMD decomposes);
    Al2Pt2H8 QE lambda=-10.60..-0.66 (signed dos5=-1.57, 494 neg bins down to -8.95 vs Alex +1.97);
    Li2AgH6 soft-mode pole QE lambda=109.9..58.4, w_ln=2.82 K.

  Born mechanical stability checks (Christoffel acoustic slopes, NO_ASR and SIMPLE_ASR):
    Fm-3m AuLiNa2H6 (WS8-clean) (agm007315828):
      NO_ASR    : C11=-84.60, C'=-87.94, C12=+91.28, C44=+23.17 GPa (K_V=32.1, G_V=-13.5, [111]TA=-51.96 GPa)
      SIMPLE_ASR: C11=-69.87, C'=-75.60, C12=+81.34, C44=+21.06 GPa (K_V=30.5, G_V=-11.1, [111]TA=-44.25 GPa)
    Fm-3m Zn2IrH6 (WS8-flagged) (agm002216148):
      NO_ASR    : C11=+197.15, C'=+37.23, C12=+122.69, C44=-29.74 GPa (K_V=133.2, G_V=1.2, [111]TA=+14.95 GPa)
      SIMPLE_ASR: C11=+204.88, C'=+34.79, C12=+135.29, C44=-30.87 GPa (K_V=151.8, G_V=-2.7, [111]TA=+12.95 GPa)
  AuLiNa2H6 [110] TA1 @ q=0.060 Bohr^-1: -16.13 cm^-1 (QE a2F.dos5 w_min=-15.24 cm^-1).
  Ultrasoft Li2AuH6: K_V=11.3, G_V=11.3 GPa.

--- SECTION 2: Cutoff-Invariant Matsubara Eliashberg Audit (ALL 47/47: 26 WS8-Clean + 21 WS8-Unresolved) ---
  Cutoff invariance check (CsPtH6, mu*=0.16, wc=2000 vs 3000 meV): 93.61 vs 93.47 K (0.14% drift)
  Landau-pole check (wc=2000 meV): 0/47 clamp at mu*=0.16 (min dm=0.704); 32/47 clamp at mu*=0.25 (0/6 WS8-clean survivors clamp, min dm=0.097 for Li2CuH6).
  [26 WS8-clean] Intrinsic ambient survivors at ME(mu*=0.16, dos5) >= 77 K: 6/26 (20/26 drop <77 K; 2/26 remain >=77 K at dos10):
    agm003770109 H6K1Pt1    d_HH=1.147 A K_V= 48.4 GPa | ME_d5(0.10/0.16/0.25)=168.0/125.0/66.5 K (mu77=0.232) | ME_d10(0.16)= 78.1 K (lam d1/d10=2.81x)
    agm007357923 H6Ni1Rb1   d_HH=1.063 A K_V= 60.3 GPa | ME_d5(0.10/0.16/0.25)=137.5/ 98.6/47.9 K (mu77=0.196) | ME_d10(0.16)= 79.4 K (lam d1/d10=2.23x)
    agm003770106 H6Pt1Rb1   d_HH=1.139 A K_V= 56.0 GPa | ME_d5(0.10/0.16/0.25)=142.0/ 96.5/38.2 K (mu77=0.187) | ME_d10(0.16)= 62.6 K (lam d1/d10=3.26x)
    agm011714464 Cs1H6Ni1   d_HH=1.064 A K_V= 56.6 GPa | ME_d5(0.10/0.16/0.25)=132.7/ 94.1/43.8 K (mu77=0.188) | ME_d10(0.16)= 72.1 K (lam d1/d10=2.76x)
    agm003770107 Cs1H6Pt1   d_HH=1.147 A K_V= 53.9 GPa | ME_d5(0.10/0.16/0.25)=140.5/ 93.6/34.0 K (mu77=0.182) | ME_d10(0.16)= 58.1 K (lam d1/d10=3.94x)
    agm006188328 Cu1H6Li2   d_HH=2.152 A K_V= 23.3 GPa | ME_d5(0.10/0.16/0.25)=103.2/ 77.9/45.0 K (mu77=0.162) | ME_d10(0.16)= 62.9 K (lam d1/d10=1.52x)
  [26 WS8-clean] At RPA benchmark scale ME(mu*=0.25, dos5) >= 77 K: 0/26 (max Tc=66.5 K, max mu*_77=0.232).
  [21 WS8-unresolved] Independent audit: 19/21 drop <77 K at ME_d5(0.16); only 2/21 exceed 77 K (0/21 at dos10 or mu*=0.25):
    ID           Formula       WS8   ME_d5(10/16/25)   d10 Eh_raw   Psyn
    agm006188332 Ag1H6Li2    -36.3 121.7/ 84.9/ 71.3  72.7  374.8    inf
    agm006188326 B1H6Li2    -183.0 110.5/ 83.3/ 57.3  75.3  432.4   28.0
    agm071021503 H4Pd1      -362.5  95.8/ 71.0/ 46.0  66.8  381.1    inf
    agm002216148 H6Ir1Zn2    -18.5 102.6/ 69.0/ 41.3  38.8  228.1    inf
    agm005506691 H3In1Rb1   -152.4  88.3/ 65.8/ 53.9  63.5    ---    ---
    agm002486576 H3In1Rb1    -35.3  90.5/ 65.6/ 56.1  63.2  138.3    5.0
    agm007231595 Au1H8Li2Sm1  -20.8  89.6/ 63.9/ 39.1  47.3  233.0    inf
    agm006188443 H6Hg1Na2   -153.6  87.8/ 58.9/ 49.4  53.8  423.1    inf
    agm005828830 H6Hg1Pb1   -316.0  82.6/ 56.8/ 37.9  49.5  522.4    inf
    agm007071154 Cu1H6Li1Nd1 -185.6  76.7/ 53.2/ 32.9  42.3  201.8   91.5
    agm005097980 Cu1H6La1Li1  -89.5  75.1/ 52.5/ 33.9  40.8  177.4    inf
    agm002494797 Ga1H3Na1    -56.5  75.2/ 51.9/ 30.3  49.5  177.8   11.5
    agm006658547 H3K1Zn1    -428.1  69.4/ 51.4/ 39.9  50.4  124.1    6.5
    agm003732200 Cs1H3Sb1    -20.8  77.2/ 49.8/ 18.7  37.1    ---    ---
    agm006196001 Al2H7Ru1    -34.9  72.2/ 49.2/ 33.9  42.7  396.2    inf
    agm007049769 Cu1H6Mg1Sr1 -163.7  68.3/ 49.2/ 33.5  49.9  205.6    inf
    agm002490658 H3K1Tl1     -83.7  71.1/ 49.2/ 35.3  48.0  229.9   24.0
    agm006912450 Ga1H6In1Li1 -146.0  70.8/ 46.4/ 26.4  33.4  238.5    inf
    agm007107221 Cu1H6Li1Pm1  -83.0  69.8/ 46.1/ 23.5  36.8  210.6    inf
    agm006877513 Cu1H6K1Sn1  -30.9  68.4/ 43.6/ 24.4  41.5  335.3   36.0
    agm006689387 Al2H8Pt2    -75.1   2.2/  0.0/  0.0   0.0  323.0    inf
  [ALL 47/47 COMBINED] At RPA benchmark scale ME(mu*=0.25, dos5) >= 77 K: 0/47.

--- SECTION 3: Equilibrium-Synthesis Limits (Raw PBE 2025, MatPES 50 GPa) & Metastable Barriers ---
  Validated Joubert vs Loubeyre H2 EOS (max diff 10-100 GPa = 1.13%) & NIST-JANAF (<0.3%).
  Raw PBE 2025 equilibrium convex hull (45/47 OPTIMADE entries): 0/45 on-hull, 32/45 rigid-solid equilibrium P_syn=inf.
  Equilibrium-synthesis limit on the 6 WS8-clean ME(0.16) survivors:
    3 blocked by rigid-solid equilibrium P_syn=inf: KPtH6 (minG=+94.2), RbPtH6 (+9.3), Li2CuH6 (+190.0 meV/at).
  Cross-database PBE2025 vs MatPES-0GPa calibration (4 ternaries): max |ddH_f| = 7.9 meV/at.
  Same-POTCAR MatPES 50 GPa equilibrium interception (ALL 6 intrinsic survivors + Li2BH6* + PdH4 + PtH4):
    KPtH6   (K=48.4 GPa): Eh50(K)=+379.6, Eh50(0.7K)=+223.9 meV/at
    RbPtH6  (K=56.0 GPa): Eh50(K)=+469.7, Eh50(0.7K)=+309.6 meV/at
    CsPtH6  (K=53.9 GPa): Eh50(K)=+304.0, Eh50(0.7K)=+138.3 meV/at
    CsNiH6  (K=56.6 GPa): Eh50(K)=+221.5, Eh50(0.7K)= +78.5 meV/at
    RbNiH6  (K=60.3 GPa): Eh50(K)=+410.1, Eh50(0.7K)=+275.4 meV/at
    Li2CuH6 (K=23.3 GPa): BM2 Eh50(K/0.7K/1.3K)=  -6.7/-114.3/ +70.5; BM3(K'=3.5/4.0/4.5)=-52.6/ -6.7/+26.5 meV/at (EOS-unresolved)
    Li2BH6* (K=76.4 GPa): Eh50(K)=+216.7, Eh50(0.7K)=+146.9 meV/at
    PdH4    (K=80.0 GPa): Eh50(K)=+304.1, Eh50(0.7K)=+219.5 meV/at
    PtH4    (K=90.0 GPa): Eh50(K)= +78.9, Eh50(0.7K)=  -4.6 meV/at
  CsPtH6 equilibrium 0-50 GPa @ 1000 K (K_CsPtH4=19.9 GPa): CLOSED across K_Cs2PtH6=18..35 GPa (stitched: +50.2..+71.9; pure Joubert: +48.7..+64.2 meV/at).
  Lower-energy same-comp polymorphs (metastable competition): KPtH6 +59.8 (Pm), RbPtH6 +25.7 (C2/m) / +8.8 (2.53 eV ins.), RbNiH6 +33.3 (P4/mmm) / +24.8 (1.33 eV ins.), CsNiH6 +19.2 (Pmmm), KAlH3 +163.4 meV/at (2.77 eV ins.).
  Ambient H2-outgassing driving forces (dG_out = -dG_rxn > 0, matching Sec. 4 convention):
    KPtH6   : dG_out(300 K)= +554.1 meV/H, dG_out(77 K)= +420.8 meV/H (w_H2=0.3750)
    RbNiH6  : dG_out(300 K)= +791.8 meV/H, dG_out(77 K)= +658.6 meV/H (w_H2=0.2857)
    RbPtH6  : dG_out(300 K)= +529.9 meV/H, dG_out(77 K)= +396.7 meV/H (w_H2=0.3750)
    CsNiH6  : dG_out(300 K)= +640.7 meV/H, dG_out(77 K)= +507.5 meV/H (w_H2=0.3750)
    CsPtH6  : dG_out(300 K)= +490.4 meV/H, dG_out(77 K)= +357.2 meV/H (w_H2=0.3750)
    Li2CuH6 : dG_out(300 K)= +740.6 meV/H, dG_out(77 K)= +607.4 meV/H (w_H2=0.4444)
    Li2BH6* : dG_out(300 K)=+4051.1 meV/H, dG_out(77 K)=+3917.9 meV/H (w_H2=0.1111)
  Named external Im-3m PtH4 (arXiv:2511.04222): Eh_raw=205.6 meV/at, +126.2 meV/at above 2.31 eV-gap I41md, rigid equilibrium min_dG(300K)=+75.8 meV/at, Li et al. ME(0.15)=62 K < 77 K.
  Named external R3m RbPH3 (arXiv:2411.03822, CMT 2025): UNREFUTED anharmonic candidate outside Alexandria imag=False (agm002496340 imag=True); P_syn=30 GPa (ZPE), full ab initio RPA Eliashberg Tc=90 K (iso) / 94.3 K (multiband) @ 0 GPa; competing ambient P1 insulator agm011137465 (2.37 eV gap, 9.8 meV/at above DB hull).
  => Bottom-up Verdict (Alexandria 2025.08.11, 39,002 hydrides):
     Intrinsic ambient filters (WS8-clean + Born + ME_d5(0.16)>=77 K): 6 / 26 survive (KPtH6, RbNiH6, RbPtH6, CsNiH6, CsPtH6, Li2CuH6).
     Dynamically unresolved by coarse DFPT (WS8-flagged): 21 / 47 (19/21 drop <77 K at ME_d5(0.16); only soft-pole/PIMD-collapsed Li2AgH6 & WS8-flagged Li2BH6 exceed 77 K).
     RPA Coulomb benchmark (ME_d5(0.25)>=77 K): 0 / 47 across all entries (0/26 WS8-clean, max 66.5 K).
     Equilibrium 0-50 GPa synthesis (MatPES 50 GPa): 0 / 5 Kubas perovskites accessible (+221.5..+469.7 meV/at at K_V; +78.5..+309.6 at 0.7 K_V);
       borderline soft Li2CuH6 (K_V=23.3 GPa, ME16=77.9 K, dos10=62.9 K) is rigid-solid P_syn=inf but finite-compressibility unresolved (-6.7..+70.5 meV/at at 50 GPa); non-equilibrium routes remain unexcluded.

--- SECTION 4: Gibbs-Duhem Decompression Front-Loading Law, Osmond (2026) & 12 Benchmarks ---
  La-H incremental v_bar_H(50 GPa): LaH3->4.5 = 1.701, LaH4.5->7 = 2.610 A^3/H;
  Osmond 53 GPa A15 (a=6.4254 A, V=33.160 A^3/La): incremental v_bar_H vs LaH3 = 1.854 A^3/H (confirms v_H0 in [2.0, 2.8] A^3/H).
  Decompression Front-Loading Fraction (final 30->1 bar / full 150->1 bar, 300 K): 47.6% (v_H0=2.0), 51.7% (2.4), 57.8% (2.8 A^3/H).

  Benchmark                       P_eq    Tc dMu300  dG_out(300K) [eV/H]   dG_out(77K) [eV/H]
  BaSiH8 (Semenok Mar 2026)       25.0   0.0  1.043  [+0.646 .. +0.760]   [+0.536 .. +0.649]
  Mg2RhH6 (Wu JACS 2026)          28.3  29.0  1.125  [+0.680 .. +0.807]   [+0.569 .. +0.697]
  RbPH3 (Dangic 2025 pred)        30.0  94.3  1.165  [+0.696 .. +0.830]   [+0.585 .. +0.719]
  ThWH12 (Ma Dec 2026 pred)       32.0  98.5  1.212  [+0.714 .. +0.856]   [+0.603 .. +0.745]
  YSbH6 (Causse Mar 2026 pred)    50.0 100.0  1.591  [+0.848 .. +1.060]   [+0.737 .. +0.950]
  A15 (La,Ce)4H23 (Wang 2026)     67.0  78.0  1.903  [+0.942 .. +1.217]   [+0.832 .. +1.106]
  LaBH8 (Belli 2022 SSCHA)        77.0 126.0  2.071  [+0.988 .. +1.297]   [+0.877 .. +1.187]
  LaBeH8 (Song/Mishra)            80.0 110.0  2.120  [+1.001 .. +1.320]   [+0.890 .. +1.210]
  A15 LaH5.75-x (Osmond 2026)     94.0  98.0  2.338  [+1.054 .. +1.421]   [+0.943 .. +1.310]
  LaH10 (Minkov 2025 C2/m)       120.0 191.0  2.711  [+1.134 .. +1.584]   [+1.023 .. +1.474]
  H3S (Drozdov/Einaga)           150.0 203.0  3.099  [+1.203 .. +1.745]   [+1.092 .. +1.634]
  CaH6-x (Jia/Zhao 2026)         165.0 215.0  3.280  [+1.231 .. +1.817]   [+1.120 .. +1.706]
  300 K Loubeyre isotherm note: 300->77 K shift is uniform 0.111 eV/H (within <=0.030 eV/H of pure Joubert for P_eq<=100 GPa).

  Osmond A15 6c -> ternary (La,Ce)4H23 (94->67 GPa) outgassing drop: only 10.6%–14.4% (<15%).
  RbPH3 (30 GPa) dG_out = [+0.696..+0.830] eV/H @ 300 K ([+0.585..+0.719] @ 77 K); ThWH12 (32 GPa) = [+0.714..+0.856] @ 300 K ([+0.603..+0.745] @ 77 K).
  Cryogenic 77 K Fickian barrier floor (two-sided slab, fractional loss f_SC = Delta_x/x_0 = 0.05):
    1 day @ 77 K: E_a >= 0.202 eV (L=1 um, D0=1e-3 cm^2/s; bracket [0.157..0.248] eV); 1 yr: >= 0.242 eV; 300 K (1 day): >= 0.788 eV.
    Sensitivity: if absolute Delta_x=0.05 in x_0=5.75 (f_SC=0.0087), 1-day floor rises to 0.226 eV @ 77 K (0.879 eV @ 300 K); one-sided film lowers 77 K floor by 0.009 eV.

ALL PC-006826 CHECKS AND ASSERTIONS PASSED in 48.69 s.
```

## Sources

Prior Physics Commons submissions for `PC-6826` / `PC-006826` on `OpenRSI-Foundation/physics-commons` (checked via GitHub API on 2026-12-29): **1 prior issue** (`#11976`, https://github.com/OpenRSI-Foundation/physics-commons/issues/11976, of which this submission is the revision); **0 other submissions**.

### Primary Problem & Literature (Directly Opened or Verified)
1. **Osmond, I., et al.** *Hydrogen Vacancy Induced Superconductivity Collapse in A15 Lanthanum Hydride*, Phys. Rev. Lett. **136**, 086102 (2026). https://doi.org/10.1103/8b43-4dvw
2. **Hansen, M. F., et al.** *Synthesis of $\text{Mg}_2\text{IrH}_5$: A potential pathway to high-$T_c$ hydride superconductivity at ambient pressure*, Phys. Rev. B **110**, 214513 (2024). https://doi.org/10.1103/PhysRevB.110.214513 | https://arxiv.org/abs/2406.09538
3. **Wu, L., et al.** *Superconducting Hydride $\text{Mg}_2\text{RhH}_6$ Experimentally Achieved at Lower Pressure*, J. Am. Chem. Soc. **148**, 36854 (2026). https://arxiv.org/abs/2608.15745
4. **Lu, W., et al.** *Prediction and synthesis of $\text{Mg}_4\text{Pt}_3\text{H}_6$: A superconducting complex transition metal hydride stabilized at ambient pressure*, Phys. Rev. B **112**, 094513 (2025). https://doi.org/10.1103/hkx1-lytx | https://arxiv.org/abs/2505.22546
5. **Li, X., Xu, W., Shi, J., Liu, H., Fang, Y.-W., Cui, W., Li, Y., & Marques, M. A. L.** *Predicted high-$T_c$ superconductivity above 130 K in metastable cubic $M\text{H}_4$ compounds at ambient pressure*, J. Mater. Chem. C **14**, 20017 (2026). https://doi.org/10.1039/d6tc01827k | https://arxiv.org/abs/2511.04222
6. **Dangić, Đ., Fang, Y.-W., Cerqueira, T. F. T., Sanna, A., Novoa, T., Gao, H., Marques, M. A. L., & Errea, I.** *Ambient pressure high temperature superconductivity in $\text{RbPH}_3$ facilitated by ionic anharmonicity*, Comput. Mater. Today **8**, 100043 (2025). https://doi.org/10.1016/j.commt.2025.100043 | https://arxiv.org/abs/2411.03822
7. **Semenok, D. V., et al.** *Superhydrides on the way to ambient pressure: Weak localization and persistent X-ray photoconductivity in $\text{BaSiH}_8$* (2026). https://arxiv.org/abs/2603.14051
8. **Minkov, V. S., et al.** *Long-term stability of superconducting metal superhydrides* (2025/2026). https://arxiv.org/abs/2507.08009
9. **Ding, Y., Chen, H., & Shi, J.** *Kinetic instability and superconductivity in $\text{Li}_2\text{AuH}_6$ and $\text{Li}_2\text{AgH}_6$ at ambient pressure*, Phys. Rev. B **114**, 014508 (2026). https://doi.org/10.1103/w7rx-sknt | https://arxiv.org/abs/2604.12367
10. **Gao, K., et al.** *The maximum $T_c$ of conventional superconductors at ambient pressure*, Nat. Commun. **16**, 8253 (2025). https://doi.org/10.1038/s41467-025-63702-w | https://arxiv.org/abs/2502.18281
11. **Bozier, K., & Pickard, C. J.** *Enhanced Coulomb pseudopotentials in high-pressure hydrides from first principles* (2026). https://arxiv.org/abs/2610.12563
12. **Ma, H., et al.** *Packing-Guided Design of Hypervalent Hydrides for High-Temperature Superconductivity at Reduced Pressures* (Dec 2026). https://arxiv.org/abs/2612.34676
13. **Pires, P. R., et al.** *Machine learning driven exploration of hydride superconductors at ambient pressure*, Comput. Mater. Today **10**, 100052 (2026). https://doi.org/10.1016/j.commt.2026.100052 (via OpenAlex)
14. **Caussé, M., et al.** *Metastability and high-$T_c$ superconductivity in A15-type ternary hydride $\text{YSbH}_6$ at moderate pressure*, Phys. Rev. B **113**, 094521 (2026). https://doi.org/10.1103/9f4v-4bvs | https://arxiv.org/abs/2512.19901
15. **Lucrezi, R., et al.** *Quantum lattice dynamics and their importance in ternary superhydride clathrates*, Commun. Phys. **6**, 298 (2023). https://doi.org/10.1038/s42005-023-01413-8 | https://arxiv.org/abs/2212.09789
16. **Belli, F., & Errea, I.** *Impact of ionic quantum fluctuations on the thermodynamic stability and superconductivity of $\text{LaBH}_8$*, Phys. Rev. B **106**, 134509 (2022). https://doi.org/10.1103/PhysRevB.106.134509 | https://arxiv.org/abs/2206.07439
17. **Zhao, W., et al.** *Revisiting phase stability and superconductivity in Ca–H superhydrides with anharmonic effects*, Phys. Rev. B **113**, 174526 (2026). https://doi.org/10.1103/f2gj-48tg | https://arxiv.org/abs/2512.03721; **Jia, X., et al.** Phys. Rev. B **114**, 144512 (2026). https://doi.org/10.1103/ng2f-ldwh (via OpenAlex)
18. **Wang, Y., et al.** *$Pm\bar{3}n$ $(\text{La,Ce})_4\text{H}_{23}$ Phase: A Low-Pressure Hydride Superconductor near Liquid-Nitrogen Temperature*, J. Am. Chem. Soc. **148**, 24000 (2026). https://doi.org/10.1021/jacs.6c04117 (via OpenAlex)
19. **Song, Y., et al.** *Stoichiometric Ternary Superhydride $\text{LaBeH}_8$ as a New Template for High-Temperature Superconductivity at 110 K under 80 GPa*, Phys. Rev. Lett. **130**, 266001 (2023). https://doi.org/10.1103/PhysRevLett.130.266001 (via OpenAlex)
20. **Drozdov, A. P., et al.** Nature **525**, 73 (2015), https://doi.org/10.1038/nature14964; **Einaga, M., et al.** Nat. Phys. **12**, 835 (2016), https://doi.org/10.1038/nphys3760 (via OpenAlex)
21. **External predictions cited as outside this audit (via OpenAlex):** **Dolui, K., et al.** Phys. Rev. Lett. **132**, 166001 (2024), https://doi.org/10.1103/PhysRevLett.132.166001; **Sanna, A., et al.** npj Comput. Mater. **10**, 44 (2024), https://doi.org/10.1038/s41524-024-01214-9; **Xu, H., et al.** npj Comput. Mater. **12**, 183 (2026), https://doi.org/10.1038/s41524-026-02040-x; **Li, B., et al.** Phys. Rev. B **110**, 214504 (2024), https://doi.org/10.1103/PhysRevB.110.214504.

### Public Databases & Standard EOS/Thermochemistry References
22. **Alexandria Materials Database** (PBE 2025, QE PBEsol 2025.08.11, MatPES 0 & 50 GPa, CC-BY-4.0): https://alexandria.icams.rub.de/datasets.html | https://alexandria.icams.rub.de/pbe/v1/structures
23. **Joubert, J.-M.** Int. J. Hydrogen Energy **35**, 2104 (2010), https://doi.org/10.1016/j.ijhydene.2010.01.006; **Loubeyre, P., et al.** Nature **383**, 702 (1996), https://doi.org/10.1038/383702a0 (via OpenAlex); **Chase, M. W.** *NIST-JANAF Thermochemical Tables* (4th ed., 1998), https://janaf.nist.gov/.

## Comparison with known results

1. **High-Throughput Ambient Hydride Screening (Pires et al. 2026; Li et al. `2511.04222`; Gao et al. 2025):**
   Auditing all 47/47 Alexandria 2025.08.11 `imag=False` $\ge 77\text{ K}$ entries—while reporting the 21 WS8-flagged entries as **dynamically unresolved** pending explicit off-mesh DFPT (consistent with Li et al.'s $6^3$ PBE stable soft $H$-mode in `PdH4`)—shows that **6/26** WS8-clean entries clear intrinsic ambient filters at $\mu^*=0.16$ (`dos5`), **0/47** survive the RPA benchmark $\mu^*=0.25$, **19/21** WS8-unresolved entries independently fall $<77\text{ K}$ at $\mu^*=0.16$, and **0/5 Kubas perovskites** are equilibrium-synthesizable in $0\text{--}50\text{ GPa}$ on MatPES 50 GPa (with soft, borderline `Li2CuH6` rigid-solid $P_{\text{syn}}=\infty$ yet compressible-EOS unresolved at 50 GPa, and non-equilibrium metastable routes unexcluded but confronted by $+490\text{ to }+792\text{ meV/H}$ ambient outgassing, competing polymorphs, and $2.23\text{--}3.94\times$ smearing collapse).
2. **Unrefuted Anharmonic Candidates ($\text{RbPH}_3$, $\text{ThWH}_{12}$) & Decompression Experiments (Osmond et al. 2026; Wu et al. 2026; Semenok et al. 2026):**
   Harmonic archives omit anharmonic candidates like $R3m$ $\text{RbPH}_3$ (`arXiv:2411.03822`, full RPA Eliashberg $90\text{--}94.3\text{ K}$ at $0\text{ GPa}$) and $\text{ThWH}_{12}$ (`arXiv:2612.34676`, $95\text{--}102\text{ K}$). Placing both on our 12-benchmark Gibbs–Duhem scale alongside A15 $\text{LaH}_{5.75-x}$ ($94\text{ GPa}$), $(\text{La,Ce})_4\text{H}_{23}$ ($67\text{ GPa}$, only $10.6\%\text{--}14.4\%$ cliff reduction due to $47.6\%\text{--}57.8\%$ front-loading below $30\text{ GPa}$), $\text{Mg}_2\text{RhH}_6$ ($28.3\text{ GPa}$), and $\text{BaSiH}_8$ ($25.0\text{ GPa}$) shows $P_{\text{syn}}\approx 30\text{--}32\text{ GPa}$ still incurs $+0.59\text{--}0.86\text{ eV/H}$ outgassing cliffs ($77\text{--}300\text{ K}$), pinpointing converged $3^3$ 4th-order SSCHA Hessians, PIMD/isomerization stability, and cryogenic barriers $E_a\ge 0.202\text{ eV}$ as the decisive next tests.
