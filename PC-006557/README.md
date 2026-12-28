# PC-6557: Existence of thermodynamically stable on-hull conventional hydride superconductors with high Tc at ambient pressure

## Result

We provide a controlled thermodynamic, lattice-dynamical, and Migdal–Eliashberg assessment of the existence of ambient-pressure ($P = 0\text{ GPa}$, $T = 0\text{ K}$) on-hull ($E_{\text{hull}} = 0$) stoichiometric crystalline hydride superconductors with $T_c > 39\text{ K}$ (the $\text{MgB}_2$ benchmark), resolving the independent validation of **$\text{BaRhH}_8$** and all seven sibling fluorite-type $AX\text{H}_8$ phases predicted by Huang et al. (2025) and establishing the complete stability–$T_c$ Pareto frontier across all **39,002** hydrides in the 83,801-entry Alexandria DFPT archive (2025.08.11):

1. **Overturn of $\text{BaRhH}_8$ and all eight Huang et al. (2025) fluorite $AX\text{H}_8$ candidates ($0\text{--}10\text{ GPa}$):**
   - **Root cause:** Materials Project contains **zero** ternary phases in 7 of the 8 $AX\text{H}_8$ chemical systems ($\text{Ba–Rh–H}$, $\text{Ac–Rh–H}$, $\text{Ac–Ir–H}$, $\text{La–Rh–H}$, $\text{La–Os–H}$, $\text{Ce–Os–H}$, $\text{Ac–Os–H}$) and only experimentally synthesized $\text{Ba}_3\text{Ir}_2\text{H}_{12}$ in $\text{Ba–Ir–H}$.
   - **Exact single-phase overturn & cross-functional stability disproof for $\text{BaRhH}_8$:** Inside homogeneous Alexandria PBE 2025 (764 entries, 181 compositions), the ternary convex hull drops below the Materials Project / all-binary tie-plane ($0.30\,\text{BaH}_2 + 0.10\,\text{Rh} + 0.60\,\text{H}$) by **$+133.02\text{ meV/atom}$** in 100% raw uncorrected PBE ($0.425\,\text{Ba}_3\text{Rh}_2\text{H}_{12} + 0.225\,\text{BaRh}_2\text{H}_6 + 0.350\,\text{H}$; $+166.82\text{ meV/atom}$ in Alexandria corrected PBE vs. MP, $+134.73\text{ meV/atom}$ vs. all binaries). A single closed-shell 18-$e^-$ insulator—$\text{Ba}_3\text{Rh}_2\text{H}_{12}$ (`agm006249720`, $P\bar{3}m1$, $E_g = 2.79\text{ eV}$, isostructural to experimentally synthesized $\text{Ba}_3\text{Ir}_2\text{H}_{12}$)—produces **$+126.89\text{ meV/atom}$** (95.4% of the total drop) alone; five other individual ternaries ($\text{BaRhH}_5$, $\text{BaRhH}_4$, $\text{Ba}_2\text{RhH}_6$, $\text{Ba}_4\text{Rh}_3\text{H}_{12}$, $\text{Ba}_2\text{RhH}_7$) each independently drop the hull by $79.7\text{--}103.1\text{ meV/atom}$; and deleting **both** primary facet ternaries still leaves a **$+103.14\text{ meV/atom}$** drop ($0.70\,\text{BaRhH}_5 + 0.30\,\text{H}$). The instability holds across exchange-correlation functionals: meta-GGA **SCAN** gives a **$+122.80\text{ meV/atom}$** drop via the pure-$\text{H}_2$-independent reaction $0.3\,\text{BaH}_2 + 0.3\,\text{RhH}_2 + 0.4\,\text{H} \to 0.6\,\text{BaRhH}_4 + 0.4\,\text{H}$ ($\Delta w_{\text{H}} \equiv 0$, even without $\text{Ba}_3\text{Rh}_2\text{H}_{12}$), and **PBEsol** gives **$+91.03\text{ meV/atom}$** ($0.45\,\text{Ba}_2\text{RhH}_6 + 0.05\,\text{Rh} + 0.50\,\text{H}$). Dehydrogenation ZPE ($w_{\text{H}_2} = 0.350$) adds a further destabilizing shift of $\sim +20\text{--}25\text{ meV/atom}$. This reconciles Huang et al.'s $0\text{ meV/atom}$ claim with Pires et al.'s (2026) $104\text{ meV/atom}$ value.
   - **Refutation of all 7 sibling $AX\text{H}_8$ systems and their $3\text{--}10\text{ GPa}$ stabilization claims:** All 7 siblings suffer raw PBE hull drops of **$45.42\text{--}201.41\text{ meV/atom}$** ($73.26\text{--}244.49\text{ meV/atom}$ corrected vs. all binaries): $\text{AcRhH}_8$ ($148.93\text{ raw} / 190.35\text{ corr vs. MP}$, reconciling Huang $+6 \to$ Pires $206\text{ meV/atom}$), $\text{BaIrH}_8$ ($161.99\text{ raw} / 192.46\text{ corr}$ via synthesized $\text{Ba}_3\text{Ir}_2\text{H}_{12}$; PBEsol $142.26$, SCAN $202.74\text{ meV/atom}$), $\text{AcIrH}_8$ ($201.41$), $\text{LaRhH}_8$ ($118.69$; PBEsol $82.04$, SCAN $96.98$), $\text{LaOsH}_8$ ($68.89$), $\text{CeOsH}_8$ ($50.92$), and $\text{AcOsH}_8$ ($45.42\text{ meV/atom}$). Integrating the experimental Loubeyre (1996) / Silvera (1980) solid-$\text{H}_2$ Vinet EOS bounds the maximum $P\Delta V$ stabilization from $\text{H}_2$ compression at $\le 76.8\text{ meV/atom}$ for $\text{BaIrH}_8$ at $3\text{ GPa}$ ($\ll 162.0$), $\le 38.4\text{ meV/atom}$ for $\text{AcIrH}_8$ at $3\text{ GPa}$ ($\ll 201.4$), and $\le 94.6\text{ meV/atom}$ for $\text{AcRhH}_8$ at $10\text{ GPa}$ ($\ll 148.9\text{--}206$), refuting Huang et al.'s claimed $3\text{ GPa}$ and $10\text{ GPa}$ convex-hull stabilization pressures.
   - **Independent Coulomb fragility of $\text{BaRhH}_8$:** Even ignoring its $>100\text{ meV/atom}$ instability, for $\lambda = 0.80$ with Huang et al.'s $T_c^{\text{El}}(\mu^*=0.10) = 52.0\text{ K}$ (Pires et al. $T_c^{\text{AD}} = 49.6\text{ K}$), Allen–Dynes gives $\mu^*_{\text{crit}}(39\text{ K}) = 0.1327\text{--}0.1389$ across $\omega_2/\omega_{\log} \in [1.0, 1.4]$, and exact linearized Matsubara Migdal–Eliashberg gives $\mu^*_{\text{crit}}(39\text{ K}) = 0.1498$ for the Huang Fig. 5e 3-band spectral structure and $\le 0.1587$ even for an extremal single Einstein delta peak ($T_c(\mu^*=0.16) = 36.69\text{--}38.73\text{ K} < 39\text{ K}$ across all spectral shapes). Because $\text{BaRhH}_8$'s Fermi level lies in a narrow, pseudogapped metallic manifold ($W \approx 2.8\text{ eV}$, Huang Fig. 4e), Morel–Anderson renormalization yields $\mu^* \approx 0.16\text{--}0.20 > \mu^*_{\text{crit}}$.

2. **Exact Corner-Lifting Theorem & discovery of two pure-H reference defects in Alexandria:**
   - Contrasting uniform reference-shift invariance (Gadallah & Ismail 2026, Sec. 4.2), displacing **only** the pure-H vertex by $\Delta E_{\text{H}} > 0$ breaks invariance with exact slope $\partial E_{\text{hull}}/\partial E_{\text{H}} = -w_{\text{H}} \le 0$ (and $E_{\text{hull}}^{\text{raw}} \ge E_{\text{hull}}^{\text{corr}}$ universally by convexity for all unshifted solid hydrides).
   - **Defect 1 (Alexandria 2023 PBEsol & SCAN missing molecular $\text{H}_2$):** The sole pure-H hull entry in both 2023 hulls is diamond-cubic metallic atomic H (`agm003279035`, $Fd\bar{3}m$, $d_{\text{HH}} = 1.2756\text{ \AA}$), which lies **$+798.95\text{ meV/H}$** above molecular $\text{H}_2$ (`agm073370398`, $P\bar{1}$, $d_{\text{HH}} = 0.750\text{ \AA}$) in raw PBE. This single missing polymorph fully accounts for 5 of the 6 false-positive 2023 PBEsol/SCAN $>38\text{ K}$ "on-hull" hydrides ($\text{Mg}_2\text{PtH}_6$ $207.58$, $\text{Al}_2\text{ReH}_6$ $133.14$, $\text{RbCdH}_3$ $109.22$, $\text{Al}_2\text{MnH}_6$ $102.03$, $\text{KCdH}_3$ $92.44\text{ meV/atom}$ in raw PBE), while the 6th ($\text{Mg}_2\text{RhH}_6$) jumps from $3.39 \to 50.27\text{ meV/atom}$ upon adding the missing ternary competitor $\text{Mg}_2\text{RhH}_5$ (`agm005941475`).
   - **Defect 2 (Alexandria PBE 2025 `energy_corrected` $+152.341\text{ meV/H}$ pure-$\text{H}_2$ shift):** Lifting only pure $\text{H}_2$ by $+152.341\text{ meV/H}$ creates spurious H-rich competitors ($\text{NaH}_7$, $\text{KH}_7$, $\text{MgH}_6$, $\text{CdH}_4$), falsely places $\text{Rh}_3\text{H}_8$ ($T_c^{\text{El}} = 9.12\text{ K}$) on-hull (actually **$+11.59\text{ meV/atom}$** off the raw PBE hull), and artificially lowers reported $E_{\text{hull}}$ of H-releasing candidates ($\text{LaPt}_2\text{H}_8$: $32.99 \to 62.04$; $\text{NaPt}_4\text{H}_{12}$: $39.51 \to 68.00$; $\text{PbPdPt}_2\text{H}_7$: $70.34 \to 118.94$; $\text{Mg}_2\text{NiH}_5$: $66.04 \to 79.43$; $\text{Na}_2\text{AuH}_4$: $62.22 \to 78.52\text{ meV/atom}$ in raw PBE).

3. **Exhaustive 39,002-hydride DFPT, Wigner–Seitz $8\times 8\times 8$ ZPE/stability, and unstrided Matsubara Eliashberg Pareto frontier:**
   - Across all **83,801** Alexandria DFPT entries (**39,002** hydrides, **6,120** with `imag=False`, **389/389** with $\max(T_c^{\text{AD}}, T_c^{\text{El}})(0.10) \ge 39\text{ K}$ audited 100%), **zero** strictly on-hull hydrides reach $39\text{ K}$ on Alexandria PBE 2025 (174,601 hull entries, raw or corrected).
   - **Strict on-hull $T_c$ ceiling:** Only **3** dynamically stable hydrides remain strictly on the raw PBE 2025 hull with $T_c \ge 10\text{ K}$: $\text{LiPtH}_3$ ($T_c^{\text{El}}(0.10)=17.55\text{ K}$, $10.59\text{ K}$ at $\mu^*=0.16$; reaction energy $-1.96\text{ meV/atom}$, absent from SCAN hull), $\text{LaGa}_2\text{H}_2$ ($T_c^{\text{El}}(0.10)=14.51\text{ K}$, $-9.58\text{ meV/atom}$, the **highest-$T_c$ hydride strictly on-hull across all three functionals PBE, PBEsol, and SCAN**), and $\text{Nb}_2\text{OsH}_2$ ($T_c^{\text{El}}(0.10)=13.92\text{ K}$, $-1.58\text{ meV/atom}$).
   - **Hidden dense-BZ dynamical instabilities:** Exact Wigner–Seitz $8\times 8\times 8$ Fourier interpolation of QE real-space `force_constants` (verified to $\le 0.0054\text{ cm}^{-1}$ against DFPT eigenvalues across all 29 audited crystals) reveals massive imaginary phonon instabilities in three top candidates that passed Alexandria's coarse-grid `imag=False` screen: **$\text{LaPt}_2\text{H}_8$** ($-420.6\text{ cm}^{-1}$), **$\text{PbPdPt}_2\text{H}_7$** ($-231.4\text{ cm}^{-1}$), and **$\text{RbCdH}_3$** ($-150.8\text{ cm}^{-1}$).
   - **Exact stability gap including DFPT ZPE & Coulomb screening:**
     - At $\mu^* = 0.10$, the global minimum raw PBE hull distance for any $\ge 39\text{ K}$ hydride is **$26.78\text{ meV/atom}$** ($\text{Li}_2\text{PdH}_3$ $Immm$, `agm006435966`, $T_c^{\text{El}}(0.10) = 45.38\text{ K}$, $\mu^*_{\text{crit}}(39\text{ K}) = 0.1408$, $T_c^{\text{El}}(0.16) = 36.37\text{ K} < 39\text{ K}$). Exact DFPT harmonic ZPE ($102.94\text{ meV/atom}$) leaves $Immm$ $\text{Li}_2\text{PdH}_3$ **$+7.05\text{ meV/atom}$ above its own $C2/m$ polymorph** (`agm005602559`, $107.32\text{ meV/atom}$, $T_c^{\text{El}} = 14.19\text{ K}$) and **$+18.26 \pm 1.7\text{ meV/atom}$ above $\frac{1}{3}\text{LiH} + \frac{2}{3}\text{LiPdH}_2$** (exact DFPT ZPE of on-hull $\text{LiPdH}_2$ $= 104.69\text{ meV/atom}$).
     - Rock-salt $\text{PdH}$ (`agm006250728`, $+34.88\text{ meV/atom}$ above zinc-blende `agm003077110`, $T_c^{\text{El}} = 1.46\text{ K}$) is the **sole** high-$T_c$ entry where harmonic DFPT ZPE ($44.53$ vs. $102.15\text{ meV/atom}$) closes the static hull gap to **$-22.74\text{ meV/atom}$** (reproducing experimental rock-salt stability), yet those exact soft harmonic H modes drive anharmonic hardening that suppresses $T_c$ from harmonic $41.63\text{ K}$ to experimental $9\text{ K}$ (Errea et al. 2013).
     - Requiring both WS-8 dynamical stability and $T_c^{\text{El}}(\mu^*=0.16) \ge 39\text{ K}$ raises the global minimum raw PBE hull distance to **$50.27\text{ meV/atom}$** ($49.74\text{ meV/atom}$ DB) in $\text{Mg}_2\text{RhH}_6$ (`agm002153628`, $T_c^{\text{El}}(0.16) = 40.65\text{ K}$, $\mu^*_{\text{crit}} = 0.1691$; ZPE-inclusive **$+43.09\text{ to }+45.31\text{ meV/atom}$** against $\frac{8}{9}\text{Mg}_2\text{RhH}_5 + \frac{1}{9}\text{H}_2$), followed by $\text{Mg}_2\text{NiH}_5$ ($79.43\text{ meV/atom}$ raw) and $\text{Mg}_2\text{IrH}_6$ ($85.49\text{ meV/atom}$, where exact DFPT ZPEs quantitatively close Limitation #4 of Gadallah & Ismail 2026).

## Claim

partial result

*(Universal mathematical non-existence across the entire infinite chemical space of unexplored stoichiometric hydrides cannot be proved from finite ab initio databases; however, we quantitatively overturn the sole claimed on-hull $T_c > 39\text{ K}$ ambient-pressure candidate $\text{BaRhH}_8$ and all seven sibling fluorite $AX\text{H}_8$ phases across $0\text{--}10\text{ GPa}$, uncover and prove two pure-H reference defects in Alexandria, and establish the first complete raw-hull, ZPE-inclusive, WS-8-audited, and Matsubara-Eliashberg-audited stability–$T_c$ frontier across 39,002 hydrides.)*

## Which open part

PC-6557 asks whether there exists a stoichiometric crystalline hydride that is simultaneously on the zero-temperature, ambient-pressure convex hull ($E_{\text{hull}} = 0$) and a conventional phonon-mediated superconductor with $T_c > 39\text{ K}$ under controlled treatment of **(i) competing phases and reference sets**, **(ii) nuclear motion (ZPE and anharmonicity)**, and **(iii) the effective Coulomb interaction ($\mu^*$)**, explicitly singling out **$\text{BaRhH}_8$** (Huang et al. 2025) as the sole candidate claimed to meet both targets in one calculation and requiring independent validation (especially after Physics Commons Issue `#8224` clarified that $\text{AcRhH}_8$ lies $6\text{ meV/atom}$ above the hull at $0\text{ GPa}$).

This work directly resolves four open parts of PC-6557:
1. **Independent validation of $\text{BaRhH}_8$ and all 7 sibling fluorite $AX\text{H}_8$ candidates** via exact homogeneous-DFT reference-set audits, explicit single-phase overturns, cross-functional (PBE / PBEsol / SCAN) checks, solid-$\text{H}_2$ $P\Delta V$ enthalpy bounds at $3\text{--}10\text{ GPa}$, dehydrogenation ZPE analysis, and spectral-shape-independent Matsubara Eliashberg Coulomb-fragility bounds.
2. **Resolution of apparent cross-functional on-hull counterexamples** (all 6 hydrides with $T_c \ge 38\text{ K}$ lying on Alexandria's 2023 PBEsol/SCAN hulls) via the exact **Corner-Lifting Theorem** and discovery of the missing molecular-$\text{H}_2$ polymorph defect in 2023 PBEsol/SCAN plus the $+152.341\text{ meV/H}$ pure-$\text{H}_2$ shift in PBE 2025 `energy_corrected`.
3. **Controlled ZPE and dense-BZ dynamical-stability audit** directly from QE DFPT real-space force constants across the entire top Pareto frontier—including resolving Limitation #4 (uncalculated ZPE residual) of Gadallah & Ismail (`arXiv:2611.39233`) for $\text{Mg}_2\text{IrH}_6$ and $\text{Mg}_2\text{RhH}_6$, testing whether ZPE closes the $26.78\text{ meV/atom}$ gap of $\text{Li}_2\text{PdH}_3$ or the $34.88\text{ meV/atom}$ gap of rock-salt $\text{PdH}$, and uncovering hidden dense-BZ imaginary modes.
4. **Controlled $\mu^*$-resolved Matsubara Migdal–Eliashberg and Gaussian-smearing audit** of all strictly on-hull and top near-hull hydrides in the 39,002-hydride Alexandria DFPT archive.

What remains open is the existential question outside currently explored ternary/quaternary crystal prototypes (e.g., undiscovered large-cell multinary hydrides absent from Alexandria/GNoME/MP, or non-standard electronic mechanisms where strong electron–phonon coupling avoids both closed-shell complex-hydride phase separation and soft-mode anharmonic collapse).

## Derivation

### 1. Homogeneous Convex-Hull LP, Corner-Lifting Theorem, and Reference-Set Monotonicity

For a chemical system of $d$ elements with candidate composition vector $\mathbf{x} \in \Delta^{d-1}$ ($\sum_{e=1}^d x_e = 1$) and reference set $\mathcal{R} = \{(\mathbf{x}_i, E_i)\}$ evaluated strictly within a **single homogeneous DFT functional and pseudopotential set** (never mixing energies across functionals or codes), the equilibrium convex hull energy per atom at $\mathbf{x}$ is the linear program
$$E_{\text{hull}}(\mathcal{R}; \mathbf{x}) = \min_{\mathbf{w} \ge 0} \left\{ \sum_{i \in \mathcal{R}} w_i E_i \;\middle|\; \sum_{i \in \mathcal{R}} w_i \mathbf{x}_i = \mathbf{x},\; \sum_{i \in \mathcal{R}} w_i = 1 \right\},$$
and the hull distance of a phase $(\mathbf{x}, E)$ is $E_{\text{above}}(\mathcal{R}) = E - E_{\text{hull}}(\mathcal{R}; \mathbf{x})$.

**Theorem 1 (Monotonicity Lower Bound; Gadallah & Ismail 2026).** If $\mathcal{R}_1 \subseteq \mathcal{R}_2$, then $E_{\text{hull}}(\mathcal{R}_2; \mathbf{x}) \le E_{\text{hull}}(\mathcal{R}_1; \mathbf{x})$. Hence, whenever an authors' screening claims $E(\mathbf{x}) \le E_{\text{hull}}(\mathcal{R}_1; \mathbf{x})$ using an incomplete set $\mathcal{R}_1$ (such as Materials Project + partial binaries), any strict drop $\Delta_{\text{hull}} = E_{\text{hull}}(\mathcal{R}_1; \mathbf{x}) - E_{\text{hull}}(\mathcal{R}_2; \mathbf{x}) > 0$ computed inside a larger homogeneous DFT database $\mathcal{R}_2$ lowers the tie-plane at $\mathbf{x}$ by $\Delta_{\text{hull}}$; for a candidate sitting at depth $\delta_0 \ge 0$ below the binary tie-plane, its true hull distance in $\mathcal{R}_2$ satisfies $E_{\text{above}}(\mathcal{R}_2) = \Delta_{\text{hull}} - \delta_0$.

**Theorem 2 (Pure-Element Corner-Lifting vs. Composition-Linear Shift Invariance).** Under a uniform composition-linear reference shift $E_i \mapsto E_i + \sum_e x_{i,e} \Delta \mu_e$ applied to **all** entries $i \in \mathcal{R}$ and the target, $E_{\text{above}}$ is identically invariant ($\Delta E_{\text{above}} = 0$). By contrast, replacing **only** the pure-H vertex energy by $E_{\text{H}}' = E_{\text{H}} + \Delta E_{\text{H}}$ ($\Delta E_{\text{H}} > 0$) while leaving all compound energies $E_i$ ($i \neq \text{H}$) unshifted produces a new reference set $\mathcal{R}'$ whose convex hull $h(\Delta E_{\text{H}}) = E_{\text{hull}}(\mathcal{R}'; \mathbf{x})$ is concave and non-decreasing in $\Delta E_{\text{H}}$ with subgradient given by the LP optimal pure-H weight $w_{\text{H}} \in [0, x_{\text{H}}]$:
$$\frac{\partial E_{\text{above}}(\mathcal{R}')}{\partial E_{\text{H}}} = -w_{\text{H}} \le 0, \qquad 0 \le E_{\text{above}}(\mathcal{R}) - E_{\text{above}}(\mathcal{R}') \le x_{\text{H}} \Delta E_{\text{H}}.$$
*Proof:* Let $\mathbf{w}^*(\Delta E_{\text{H}})$ be optimal for $h(\Delta E_{\text{H}})$. Because $h(\Delta E_{\text{H}}) = \min_{\mathbf{w} \in \mathcal{P}(\mathbf{x})} \bigl[\sum_i w_i E_i + w_{\text{H}}\Delta E_{\text{H}}\bigr]$ is a pointwise minimum of affine functions of $\Delta E_{\text{H}}$ with slopes $w_{\text{H}} \in [0, x_{\text{H}}]$, Danskin's theorem immediately gives $\partial h / \partial (\Delta E_{\text{H}}) = w_{\text{H}}^* \in [0, x_{\text{H}}]$, so $E_{\text{above}}(\mathcal{R}) - E_{\text{above}}(\mathcal{R}') = h(\Delta E_{\text{H}}) - h(0) = \int_0^{\Delta E_{\text{H}}} w_{\text{H}}^*(s)\,ds \in [0, x_{\text{H}} \Delta E_{\text{H}}]$. In particular, **lowering** an artificially shifted pure-H vertex back to raw DFT ($\Delta E_{\text{H}} \to 0$) can **only increase or preserve** $E_{\text{above}}$ for every unshifted solid hydride ($E_{\text{above}}^{\text{raw}} \ge E_{\text{above}}^{\text{corr}}$ identically). $\square$

### 2. Track 1: Complete Overturn of $\text{BaRhH}_8$ and All Eight Fluorite $AX\text{H}_8$ Systems

Querying Materials Project OPTIMADE (`https://optimade.materialsproject.org/v1/structures`) reveals **0 ternary compositions** in 7 of the 8 $AX\text{H}_8$ systems and only $\text{Ba}_3\text{Ir}_2\text{H}_{12}$ in $\text{Ba–Ir–H}$ (which Huang et al. omitted at $0\text{--}3\text{ GPa}$). Evaluating the exact homogeneous LP across all 8 systems in Alexandria PBE 2025 (`energy_total` raw with lowest solid molecular $\text{H}_2$ `agm073370398`, $E_{\text{raw}} = -3.392078\text{ eV/atom}$, $d_{\text{HH}} = 0.750\text{ \AA}$, $E_g = 8.73\text{ eV}$; and `energy_corrected` where pure $\text{H}_2$ is shifted by $+152.341\text{ meV/H}$ to $-3.2397365\text{ eV/atom}$) gives:

| System | Alex PBE entries / comps | Raw PBE drop vs. AllBin (meV/at) | Raw PBE drop vs. MP (meV/at) | Corr PBE drop vs. AllBin / MP (meV/at) | Raw drop after removing ALL facet ternaries (meV/at) | Full Raw PBE Decomposition Facet at $AX\text{H}_8$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **$\text{BaRhH}_8$** | 764 / 181 | **133.02** | **133.02** | 134.73 / 166.82 | **103.14** | $0.425\,\text{Ba}_3\text{Rh}_2\text{H}_{12} + 0.225\,\text{BaRh}_2\text{H}_6 + 0.350\,\text{H}$ |
| **$\text{AcRhH}_8$** | 522 / 157 | **148.93** | **148.93** | 156.72 / 190.35 | **116.84** | $0.800\,\text{AcRhH}_6 + 0.200\,\text{H}$ |
| **$\text{BaIrH}_8$** | 749 / 172 | **161.99** | 0.00* | 192.46 / 0.00* | **106.24** | $0.567\,\text{Ba}_3\text{Ir}_2\text{H}_{12} + 0.033\,\text{Ir} + 0.400\,\text{H}$ |
| **$\text{AcIrH}_8$** | 495 / 145 | **201.41** | **201.41** | 244.49 / 247.12 | **133.14** | $0.800\,\text{AcIrH}_6 + 0.200\,\text{H}$ |
| **$\text{LaRhH}_8$** | 772 / 177 | **118.69** | **118.69** | 128.02 / 160.11 | **111.54** | $0.800\,\text{LaRhH}_6 + 0.200\,\text{H}$ |
| **$\text{LaOsH}_8$** | 693 / 167 | **68.89** | **68.89** | 99.36 / 99.36 | 0.00 | $0.700\,\text{LaOsH}_5 + 0.300\,\text{H}$ |
| **$\text{CeOsH}_8$** | 656 / 163 | **50.92** | **50.92** | 81.39 / 81.39 | 12.57 | $0.700\,\text{CeOsH}_5 + 0.300\,\text{H}$ |
| **$\text{AcOsH}_8$** | 485 / 145 | **45.42** | **45.42** | 73.26 / 75.89 | 0.00 | $0.700\,\text{AcOsH}_5 + 0.300\,\text{H}$ |

*\*Materials Project already contains experimentally synthesized $\text{Ba}_3\text{Ir}_2\text{H}_{12}$ ($P\bar{3}m1$, $E_g = 3.09\text{ eV}$), giving $0.00\text{ meV/atom}$ drop vs. MP and proving Huang et al. did not include it at $0\text{--}3\text{ GPa}$.*

**Universal electronic mechanism:** In every system, the fluorite metallic $AX\text{H}_8$ phase is destroyed by closed-shell $18\text{-}e^-$ / $16\text{-}e^-$ insulating complex hydrides ($\text{Ba}_3\text{Rh}_2\text{H}_{12}$ $E_g = 2.79\text{ eV}$, $\text{Ba}_3\text{Ir}_2\text{H}_{12}$ $E_g = 3.09\text{ eV}$, $\text{AcRhH}_6$ $E_g = 2.24\text{ eV}$, $\text{AcIrH}_6$ $E_g = 3.03\text{ eV}$, $\text{LaRhH}_6$ $E_g = 1.86\text{ eV}$, $\text{LaOsH}_5$ $E_g = 1.49\text{ eV}$, $\text{AcOsH}_5$ $E_g = 1.18\text{ eV}$). For $\text{BaRhH}_8$, adding **any single one** of six individual ternaries to the MP baseline overturns stability by $79.7\text{--}126.9\text{ meV/atom}$: $+\text{Ba}_3\text{Rh}_2\text{H}_{12}$ ($126.89$), $+\text{BaRhH}_5$ ($103.14$), $+\text{BaRhH}_4$ ($99.55$), $+\text{Ba}_2\text{RhH}_6$ ($90.08$), $+\text{Ba}_4\text{Rh}_3\text{H}_{12}$ ($85.06$), and $+\text{Ba}_2\text{RhH}_7$ ($79.72\text{ meV/atom}$). This also cleanly reconciles Huang et al. (2025) with Pires et al. (2026): if $\text{BaRhH}_8$ sits $\sim 29\text{ meV/atom}$ below the binary tie-plane, the $+133.0\text{ meV/atom}$ ternary hull drop places it at $+104\text{ meV/atom}$ (Pires et al. p. 9), and for $\text{AcRhH}_8$, $+6\text{ meV/atom}$ (Huang) $+ 190.4\text{ meV/atom}$ (corrected drop) $\approx 196\text{--}206\text{ meV/atom}$ (Pires et al. p. 9).

**Cross-functional confirmation (PBEsol & meta-GGA SCAN):** In Alexandria's 2023 SCAN hull, the binary-to-ternary reaction at $\text{BaRhH}_8$ composition
$$0.3\,\text{BaH}_2 + 0.3\,\text{RhH}_2 + 0.4\,\text{H} \;\longrightarrow\; 0.6\,\text{BaRhH}_4 + 0.4\,\text{H}$$
has **identical pure-H weight on both sides ($\Delta w_{\text{H}} \equiv 0$)**, making its **$+122.80\text{ meV/atom}$** drop completely immune to the 2023 pure-H reference defect (even though $\text{Ba}_3\text{Rh}_2\text{H}_{12}$ is absent from 2023 SCAN!). With molecular $\text{H}_2$ restored ($-0.80\text{ eV/H}$ below metallic H), PBEsol 2023 gives **$+91.03\text{ meV/atom}$** for $\text{BaRhH}_8$ ($0.45\,\text{Ba}_2\text{RhH}_6 + 0.05\,\text{Rh} + 0.50\,\text{H}$), **$+142.26\text{ meV/atom}$** for $\text{BaIrH}_8$ (SCAN: **$+202.74\text{ meV/atom}$**), and **$+82.04\text{ meV/atom}$** for $\text{LaRhH}_8$ (SCAN: **$+96.98\text{ meV/atom}$**).

**Exact $P\Delta V$ refutation at $3\text{ GPa}$ and $10\text{ GPa}$:** Because the Gibbs enthalpy difference evolves as $\Delta H(P) = \Delta E(0) + \int_0^P [V_{AX\text{H}_8}(P') - V_{\text{facet}}(P')]\,dP'$, and the non-H solid volumes of the dense competing complex hydrides ($V(\text{Ba}_3\text{Ir}_2\text{H}_{12}) = 9.04$, $V(\text{Ir}) = 14.33$, $V(\text{AcRhH}_6) = 9.96\text{ \AA}^3/\text{atom}$) are comparable to fluorite $AX\text{H}_8$ ($V \sim 6\text{--}8\text{ \AA}^3/\text{atom}$), the overwhelmingly dominant pressure-stabilization term is compression of the released molecular $\text{H}_2$ ($w_{\text{H}} \int_0^P V_{\text{H}}(P')\,dP'$). Integrating the experimental Vinet EOS of solid $\text{H}_2$ from Loubeyre et al. (1996; $V_0 = 25.433\text{ cm}^3/\text{mol}_{\text{H}_2}$, $K_0 = 0.162\text{ GPa}$, $K_0' = 6.813$) and Silvera (1980; $V_0 = 23.140\text{ cm}^3/\text{mol}_{\text{H}_2}$, $K_0 = 0.186\text{ GPa}$, $K_0' = 7.0$) gives:
- $\int_0^{3\text{ GPa}} V_{\text{H}}\,dP = 182.6\text{--}192.0\text{ meV/H}$ $\implies$ maximum $\text{H}_2$ stabilization at $3\text{ GPa}$ is **$76.8\text{ meV/atom}$** for $\text{BaIrH}_8$ ($w_{\text{H}} = 0.400$; $\ll 161.99\text{ meV/atom}$ raw PBE / $202.74\text{ meV/atom}$ SCAN) and **$38.4\text{ meV/atom}$** for $\text{AcIrH}_8$ ($w_{\text{H}} = 0.200$; $\ll 201.41\text{ meV/atom}$).
- $\int_0^{10\text{ GPa}} V_{\text{H}}\,dP = 455.8\text{--}472.8\text{ meV/H}$ $\implies$ maximum $\text{H}_2$ stabilization at $10\text{ GPa}$ is **$94.6\text{ meV/atom}$** for $\text{AcRhH}_8$ ($w_{\text{H}} = 0.200$; $\ll 148.93\text{ meV/atom}$ raw PBE / $206\text{ meV/atom}$ Pires).
Thus Huang et al.'s claimed convex-hull stabilization pressures ($3\text{ GPa}$ for $\text{BaIrH}_8$, $\text{AcIrH}_8$ and $10\text{ GPa}$ for $\text{AcRhH}_8$) are thermodynamically impossible against the ternary complex-hydride facets.

**Opposite-sign dehydrogenation ZPE destabilization:** In complex hydrides, each crystal-bound H atom contributes three stiff optical modes ($\bar{\omega}_{\text{H}} \approx 1000\text{--}1250\text{ cm}^{-1}$, giving $\sim 185\text{--}220\text{ meV/H}$; verified directly by our exact DFPT ZPE of $\text{Ba}_2\text{RhH}_6$ $= 129.88\text{ meV/atom} \approx 188\text{ meV/H}$ and Huang Fig. 5e's $\text{BaRhH}_8$ H-bands at $600\text{--}1000$ and $1250\text{--}1900\text{ cm}^{-1}$), whereas released molecular $\text{H}_2$ carries only $135\text{--}155\text{ meV/H}$ (one stretch at $4340\text{ cm}^{-1}$ plus soft lattice librons). Dehydrogenating $0.350\,\text{H}$ from $\text{BaRhH}_8$ therefore lowers the product ZPE by $\sim 0.350 \times (210 - 145) \approx 23\text{ meV/atom}$, pushing $\text{BaRhH}_8$ even **further** above the convex hull.

### 3. Track 1B: Database Pure-H Defects & Resolution of All 6 PBEsol/SCAN 2023 False Positives

Scanning all **83,801** entries of Alexandria `ph_3d` (2025.08.11) yields **39,002** hydrides, **6,120** with `imag=False`, **6,111** with $\alpha^2 F(\omega)$, **249** with $T_c^{\text{AD}}(0.10) \ge 39\text{ K}$, and **389** with $\max(T_c^{\text{AD}}, T_c^{\text{El}})(0.10) \ge 39\text{ K}$. Cross-matching against Alexandria's three hulls initially reveals **0** on-hull $\ge 39\text{ K}$ hydrides in PBE 2025, yet **6** hydrides with $T_c^{\text{El}}(0.10) \ge 38.5\text{ K}$ sitting on the 2023 PBEsol and/or SCAN hulls ($\text{Mg}_2\text{PtH}_6$, $\text{Mg}_2\text{RhH}_6$, $\text{RbCdH}_3$, $\text{Al}_2\text{MnH}_6$, $\text{Al}_2\text{ReH}_6$, $\text{KCdH}_3$).

Direct inspection of `hull_pbesol.json.bz2` (47,749 entries) and `hull_scan.json.bz2` (51,359 entries) exposes **Defect 1**: molecular $\text{H}_2$ is completely absent, and the **sole** pure-H entry is metallic diamond-cubic H (`agm003279035`, $Fd\bar{3}m$, $d_{\text{HH}} = 1.2756\text{ \AA}$, $E_{\text{raw}}^{\text{PBE}} = -2.593123\text{ eV/atom}$), lying **$+798.95\text{ meV/H}$** above molecular $\text{H}_2$ (`agm073370398`). By Theorem 2, lifting pure H by $+799\text{ meV/H}$ stabilizes any phase with $w_{\text{H}} \ge 0.22$ by $\ge 175\text{ meV/atom}$. Restricting Alexandria PBE 2025 **only to compositions already present in PBEsol 2023** (while keeping molecular $\text{H}_2$) cleanly separates Defect 1 from newly discovered 2025 ternary competitors:

| False-Positive 2023 Hydride (`mat_id`) | 2023 Hull(s) | $T_c^{\text{El}}(0.10)$ (K) | PBE 2025 DB corr (meV/at) | **RAW PBE 2025** (meV/at) | RAW PBE @ 2023 comps (meV/at) | $w_{\text{H}}$ (raw) | Primary Failure Mechanism |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| $\text{Mg}_2\text{PtH}_6$ (`agm002154264`) | PBEsol | 86.31 | 191.78 | **207.58** | 207.54 | 0.407 | **Defect 1** ($w_{\text{H}} \Delta E_{\text{H}} \approx 325\text{ meV/at}$) |
| $\text{Al}_2\text{ReH}_6$ (`agm002374193`) | PBEsol | 39.56 | 90.11 | **133.14** | 133.14 | 0.667 | **Defect 1** ($w_{\text{H}} \Delta E_{\text{H}} \approx 533\text{ meV/at}$) |
| $\text{RbCdH}_3$ (`agm002490790`) | PBEsol, SCAN | 51.81 | 90.92 | **109.22** | 106.88 | 0.219 | **Defect 1** ($175\text{ meV/at}$) **+ WS-8 imag** ($-150.8\text{ cm}^{-1}$) |
| $\text{Al}_2\text{MnH}_6$ (`agm002374192`) | PBEsol | 41.03 | 102.03 | **102.03** | 97.39 | 0.000* | **Defect 1** (at 2023 comps $w_{\text{H}}>0$) + $\text{MnAl}_2\text{H}_7$ |
| $\text{KCdH}_3$ (`agm002153253`) | PBEsol, SCAN | 38.73 | 73.88 | **92.44** | 90.95 | 0.219 | **Defect 1** ($175\text{ meV/at}$) |
| $\text{Mg}_2\text{RhH}_6$ (`agm002153628`) | PBEsol, SCAN | 53.74 | 49.74 | **50.27** | 3.39 | 0.111 | **Missing ternary competitor** $\text{Mg}_2\text{RhH}_5$ (`agm005941475`) |

Similarly, **Defect 2** in Alexandria PBE 2025 `energy_corrected` applies a `ManualEnergyAdjustment` of **$+152.341\text{ meV/H}$** to pure $\text{H}_2$ while leaving solid hydrides unshifted ($|\text{corr}| < 10^{-5}\text{ eV}$). By Theorem 2, removing this gas shift increases $E_{\text{hull}}$ of every H-releasing phase, knocking $\text{Rh}_3\text{H}_8$ (`agm005536596`, $9.12\text{ K}$) off the raw hull ($0.00 \to +11.59\text{ meV/atom}$ against $\text{Rh} + \text{H}_2$) and dramatically raising the true raw-PBE instability of $\text{LaPt}_2\text{H}_8$ ($32.99 \to 62.04$), $\text{NaPt}_4\text{H}_{12}$ ($39.51 \to 68.00$), $\text{Na}_2\text{AuH}_4$ ($62.22 \to 78.52$), $\text{Mg}_2\text{NiH}_5$ ($66.04 \to 79.43$), and $\text{PbPdPt}_2\text{H}_7$ ($70.34 \to 118.94\text{ meV/atom}$).

### 4. Track 2: Exact QE Force-Constants Wigner–Seitz $8\times 8\times 8$ Phonons & Harmonic ZPE Balances

From the raw QE `q2r.x` interatomic force-constant tensors $\Phi_{i\alpha, j\beta}(\mathbf{R})$ (Fortran $(n_3, n_2, n_1)$ ordering) and atomic masses $M_i$ stored in `ph_3d`, we verify exact reproduction of every DFPT dynamical-matrix eigenvalue at all irreducible $q$-points ($\max |\Delta\omega| \le 0.0054\text{ cm}^{-1}$ across all 29 audited crystals), enforce translational acoustic sum rules, apply QE `matdyn.x` Wigner–Seitz minimum-image wrapping inside the `qgrid` supercell, and diagonalize the interpolated dynamical matrix on a uniform $8\times 8\times 8$ ($512$ $q$-point) Brillouin-zone mesh to obtain:
$$E_{\text{ZPE}} = \frac{1}{2 N_q N_{\text{at}}} \sum_{\mathbf{q} \in \text{WS-8}} \sum_{\nu=1}^{3 N_{\text{at}}} \hbar \max(\omega_{\mathbf{q}\nu}, 0).$$

Four quantitative physical results emerge directly from these exact DFPT force constants:
1. **Hidden dense-BZ dynamical instabilities:** Three prominent near-hull $\ge 39\text{ K}$ candidates that passed Alexandria's coarse-grid `imag=False` check exhibit severe imaginary modes on the WS-8 mesh: **$\text{LaPt}_2\text{H}_8$** (`agm003518322`, $f_{\min}^{\text{WS8}} = -420.6\text{ cm}^{-1}$), **$\text{PbPdPt}_2\text{H}_7$** (`agm006772698`, $-231.4\text{ cm}^{-1}$), and **$\text{RbCdH}_3$** (`agm002490790`, $-150.8\text{ cm}^{-1}$).
2. **Global minimum-$E_{\text{hull}}$ $\ge 39\text{ K}$ candidate ($\text{Li}_2\text{PdH}_3$ $Immm$, `agm006435966`, $26.78\text{ meV/atom}$):** Exact DFPT ZPE gives $E_{\text{ZPE}}(Immm) = 102.94\text{ meV/atom}$ vs. $107.32\text{ meV/atom}$ for its own lower-energy $C2/m$ polymorph (`agm005602559`, static $+15.35\text{ meV/atom}$, $T_c^{\text{El}} = 14.19\text{ K}$), leaving $Immm$ **$+7.05\text{ meV/atom}$ above $C2/m$** even with ZPE. Against its exact decomposition facet $\frac{1}{3}\text{LiH} + \frac{2}{3}\text{LiPdH}_2$, on-hull $I4_1/amd$ $\text{LiPdH}_2$ (`agm003612676`) has exact DFPT ZPE $= 104.69\text{ meV/atom}$; closing the hull would require an unphysical $\text{ZPE}(\text{LiH}) \ge 179.8\text{ meV/atom}$ ($0.360\text{ eV/f.u.}$), whereas rock-salt $\text{LiH}$ has $\text{ZPE} \approx 125 \pm 5\text{ meV/atom}$, leaving $Immm$ $\text{Li}_2\text{PdH}_3$ at **$+18.26 \pm 1.7\text{ meV/atom}$**.
3. **Rock-salt $\text{PdH}$ ZPE–anharmonicity paradox:** Static PBE places rock-salt $\text{PdH}$ (`agm006250728`, $Fm\bar{3}m$) $+34.88\text{ meV/atom}$ above zinc-blende $\text{PdH}$ (`agm003077110`, $F\bar{4}3m$, $T_c^{\text{El}} = 1.46\text{ K}$). Exact DFPT harmonic ZPEs are $44.53\text{ meV/atom}$ (rock-salt) vs. $102.15\text{ meV/atom}$ (zinc-blende; $\Delta E_{\text{ZPE}} = -57.62\text{ meV/atom}$), flipping rock-salt $\text{PdH}$ to **$-22.74\text{ meV/atom}$** below zinc-blende (reproducing experimental rock-salt stability!). Crucially, this is the **only** high-$T_c$ hydride in the entire archive where harmonic ZPE closes the static hull gap—and the exact same anomalously soft harmonic H modes ($\text{ZPE} = 44.5\text{ meV/atom}$, less than half of typical hydrides) drive Errea et al.'s (2013) giant anharmonic hardening that suppresses $T_c$ from harmonic $41.63\text{ K}$ to experimental $9\text{ K}$.
4. **Closing Limitation #4 of Gadallah & Ismail (`2611.39233`) for $\text{Mg}_2\text{RhH}_6$ and $\text{Mg}_2\text{IrH}_6$:**
   - For **$\text{Mg}_2\text{RhH}_6$** (raw PBE $+50.27\text{ meV/atom}$ against $\frac{8}{9}\text{Mg}_2\text{RhH}_5 + \frac{1}{9}\text{H}_2$), exact DFPT ZPEs for both solids ($127.63$ vs. $132.29\text{ meV/atom}$) plus $\text{H}_2$ ($135\text{--}155\text{ meV/H}$) yield $\Delta E_{\text{ZPE}} = -4.96\text{ to }-7.18\text{ meV/atom}$, leaving $\text{Mg}_2\text{RhH}_6$ at **$+43.09\text{ to }+45.31\text{ meV/atom}$** (matching Wu et al. 2026's experimental requirement of $\ge 30\text{ GPa}$).
   - For **$\text{Mg}_2\text{IrH}_6$** (raw & corrected PBE $+85.49\text{ meV/atom}$ against $\frac{4}{9}\text{Mg}_2\text{IrH}_5 + \frac{5}{9}\text{Mg}_2\text{IrH}_7$), exact DFPT gives $\text{ZPE}(\text{Mg}_2\text{IrH}_6) = 129.91\text{ meV/atom}$ and $\text{ZPE}(\text{Mg}_2\text{IrH}_5) = 116.22\text{ meV/atom}$ (even allowing $\le 135\text{ meV/atom}$ for the semiconducting $I4mm$ ground state). Closing $+85.49\text{ meV/atom}$ via ZPE alone would require $\text{ZPE}(\text{Mg}_2\text{IrH}_7) \ge 279.7\text{ meV/atom}$ ($\approx 400\text{ meV/H}$, more than double the $129.9\text{--}135.5\text{ meV/atom}$ of $[\text{IrH}_6]^{3-}$ complex hydrides), proving ZPE cannot stabilize $\text{Mg}_2\text{IrH}_6$ onto the ambient hull.

### 5. Track 3: Exact Unstrided Matsubara Migdal–Eliashberg Audit & $\text{BaRhH}_8$ Coulomb Fragility

We solve the exact linearized isotropic Matsubara Migdal–Eliashberg eigenvalue problem (Allen & Dynes 1975, Eqs. 5–8) on the **full unstrided** `a2F.dos6` ($0.030\text{ Ry}$) frequency grid (avoiding van Hove spike aliasing), symmetrized on the positive Matsubara axis $\omega_n = (2n+1)\pi T$:
$$\lambda(m) = 2 \int_{\omega_{\text{IR}}}^{\infty} \frac{\alpha^2 F(\omega)\,\omega}{\omega^2 + (2\pi T m)^2}\,d\omega, \qquad Z(n) = 1 + \frac{1}{2n+1}\!\left[\lambda(0) + 2\sum_{j=1}^n \lambda(j)\right],$$
$$\tilde{K}_{nm}(T,\mu^*) = \frac{\lambda(|n-m|) + \lambda(n+m+1) - 2\mu^*(\omega_c)}{\sqrt{(2n+1)Z(n)\,(2m+1)Z(m)}}, \qquad \rho_{\max}\bigl(\tilde{K}(T_c, \mu^*)\bigr) = 1.$$
At Alexandria's reference cutoff $\omega_c = 500\text{ meV} = 5802.25\text{ K}$ ($\omega_{\text{IR}} = 10\text{ cm}^{-1}$), our solver matches Alexandria's Fortran `eliashberg.x` to $0.00\text{--}0.15\text{ K}$ across the audited archive and satisfies Morel–Anderson cutoff invariance $1/\mu^*(\omega_c) = 1/\mu^*(\omega_0) + \ln(\omega_0/\omega_c)$ between $\omega_c = 500\text{ meV}$ and $\omega_c = 10\,\omega_{\max}$ to $\le 0.35\text{ K}$.

| Hydride (`mat_id`) | Status | Raw PBE $E_{\text{hull}}$ (meV/at) | WS-8 $f_{\min}$ ($\text{cm}^{-1}$) | WS-8 ZPE (meV/at) | $\lambda$ / $\omega_{\log}$ (K) | $T_c^{\text{El}}(0.10)$ (K) | $T_c^{\text{El}}(0.16)$ (K) | $T_c^{\text{El}}(0.20)$ (K) | $\mu^*_{\text{crit}}(39\text{ K})$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\text{LiPtH}_3$** (`agm002493455`) | On raw PBE, PBEsol | **$-1.96$** | $0.0$ | 104.77 | 0.61 / 685 | **17.55** | 10.59 | 7.53 | 0.002 |
| **$\text{LaGa}_2\text{H}_2$** (`agm002279336`) | **On ALL 3 hulls** | **$-9.58$** | $0.0$ | 72.47 | 0.85 / 259 | **14.51** | 11.05 | 9.38 | 0.000 |
| **$\text{Nb}_2\text{OsH}_2$** (`agm002924088`) | On raw PBE, SCAN | **$-1.58$** | $0.0$ | 105.38 | 1.09 / 157 | **13.92** | 11.75 | 10.68 | 0.000 |
| $\text{Rh}_3\text{H}_8$ (`agm005536596`) | Off raw PBE (Defect 2) | $+11.59$ | $0.0$ | 139.83 | 0.61 / 411 | 9.12 | 5.36 | 3.79 | 0.000 |
| **$\text{Li}_2\text{PdH}_3$** $Immm$ (`agm006435966`) | #1 min $E_{\text{hull}}$ ($\ge 39\text{ K}$) | $+26.78$ | $0.0$ | 102.94 | 1.18 / 444 | **45.38** | **36.37** | 31.82 | **0.1408** |
| $\text{K}_2\text{Pd}_2\text{H}_6$ (`agm006647173`) | #2 min $E_{\text{hull}}$ | $+31.81$ | $-6.5$ | 110.12 | 0.93 / 546 | 42.31* | **31.28** | 25.66 | **0.1160** |
| $\text{H}_4\text{Pd}_4$ $P4_2/mnm$ (`agm004467204`) | PdH soft-H anharm. | $+32.71$ | $0.0$ | 45.73 | 1.33 / 346 | 41.23 | **35.63** | 32.64 | **0.1221** |
| $\text{PdH}$ $Fm\bar{3}m$ (`agm006250728`) | ZPE flips; expt $9\text{ K}$ | $+34.88$ | $0.0$ | 44.53 | 1.47 / 311 | 41.63 | **36.36** | 33.59 | **0.1281** |
| **$\text{Mg}_2\text{RhH}_6$** (`agm002153628`) | **#1 at $\mu^*=0.16$** | **$+50.27$** | $0.0$ | 127.63 | 0.93 / 787 | **53.74** | **40.65** | 33.79 | **0.1691** |
| $\text{LaPt}_2\text{H}_8$ (`agm003518322`) | **WS-8 UNSTABLE** | $+62.04$ | **$-420.6$** | 138.45 | 1.65 / 232 | 43.55 | 35.86 | 31.95 | 0.1331 |
| $\text{NaPt}_4\text{H}_{12}$ (`agm006489445`) | Off raw PBE | $+68.00$ | $-1.0$ | 107.58 | 1.33 / 313 | 40.55 | 32.37 | 28.25 | 0.1098 |
| $\text{Mg}_2\text{NiH}_5$ (`agm006383260`) | #2 at $\mu^*=0.16$ | $+79.43$ | $-0.9$ | 125.55 | 1.23 / 524 | 54.70 | 45.05 | 40.02 | 0.2096 |
| $\text{Mg}_2\text{IrH}_6$ (`agm002153623`) | #3 at $\mu^*=0.16$ | $+85.49$ | $0.0$ | 129.91 | 1.12 / 635 | 60.65 | 47.39 | 40.71 | 0.2114 |
| $\text{PbPdPt}_2\text{H}_7$ (`agm006772698`) | **WS-8 UNSTABLE** | $+118.94$ | **$-231.4$** | 95.80 | 2.94 / 122 | 48.79 | 41.82 | 38.29 | 0.1918 |

*\*Alexandria DB reports $37.52\text{ K}$ ($27.30\text{ K}$ at $\mu^*=0.16$) for $\text{K}_2\text{Pd}_2\text{H}_6$; both fall well below $39\text{ K}$ by $\mu^*=0.12\text{--}0.16$ and show severe smearing drift ($113.7 \to 22.8\text{ K}$ across $0.005\text{--}0.050\text{ Ry}$).*

**Independent Coulomb fragility of $\text{BaRhH}_8$:** Fixing Huang et al.'s $\lambda = 0.80$ and $T_c^{\text{El}}(\mu^*=0.10) = 52.0\text{ K}$ (or Pires et al.'s $T_c^{\text{AD}}(0.10) = 49.6\text{ K}$), we bound $\mu^*_{\text{crit}}(39\text{ K})$ across extremal spectral distributions without assuming a single ad hoc $\alpha^2 F(\omega)$:
- **Allen–Dynes ($\omega_2/\omega_{\log} \in [1.0, 1.4]$):** $\mu^*_{\text{crit}}(39\text{ K}) = \mathbf{0.1326\text{--}0.1330}$ (Pires $49.6\text{ K}$) and $\mathbf{0.1385\text{--}0.1389}$ (Huang $52.0\text{ K}$).
- **Exact Matsubara Eliashberg ($T_c(0.10)=52.0\text{ K}$):** $\mu^*_{\text{crit}} = \mathbf{0.1498}$ ($T_c(0.16) = 36.69\text{ K}$) for the Huang Fig. 5e 3-band shape, $\mathbf{0.1520}$ ($37.30\text{ K}$) for a broad flat spectrum ($300\text{--}1900\text{ cm}^{-1}$), and **$\le 0.1587$** ($T_c(0.16) = 38.73\text{ K} < 39\text{ K}$) even for the theoretical upper-bound extremal single Einstein delta peak.
- **Morel–Anderson narrow-band screening:** In Huang Fig. 4e, $\text{BaRhH}_8$ displays a narrow metallic band manifold ($W \approx 2.8\text{ eV}$) separated by a deep pseudogap ($-2.3$ to $-3.4\text{ eV}$) from the Rh-$d$ bands—analogous to $\text{LiZrRuH}_6$ (Sanna et al. 2025) and $\text{Mg}_2\text{IrH}_6$. With $E_{\text{eff}} \approx W/2 \in [1.0, 2.0]\text{ eV}$, $\omega_c \approx 0.23\text{ eV}$, and typical $\mu_{\text{bare}} \approx 0.25\text{--}0.35$, $\mu^* = \mu_{\text{bare}} / [1 + \mu_{\text{bare}}\ln(E_{\text{eff}}/\omega_c)] = \mathbf{0.162\text{--}0.231} > \mu^*_{\text{crit}}(39\text{ K})$. Thus $\text{BaRhH}_8$ fails **both** the convex-hull stability requirement ($>100\text{ meV/atom}$ unstable) and the controlled Coulomb-renormalized $T_c > 39\text{ K}$ requirement.

## Verification

All convex-hull linear programs, add-one/remove-one overturns, cross-functional checks, solid-$\text{H}_2$ Vinet $P\Delta V$ integrals, Corner-Lifting derivatives, 389/389 Pareto checks, 29 raw QE `force_constants` Wigner–Seitz $8\times 8\times 8$ phonon/ZPE calculations, and 26 full unstrided Matsubara Migdal–Eliashberg solves (plus $\text{BaRhH}_8$ extremal spectral bounds) are reproduced offline from the bundled CC BY 4.0 data (`data/pc6557_bundle.json.gz`, **0.98 MB**) by [`verify.py`](file:///workspace/submission/PC-006557/verify.py) using only Python 3 stdlib, `numpy`, and `scipy` with zero network access.

Executing `cd /tmp && python3 /workspace/submission/PC-006557/verify.py` exits with code **0** in **29.43 s** (verbatim output):

```text
====================================================================================
PC-006557 OFFLINE VERIFICATION SUITE (stdlib + numpy + scipy only, zero network)
====================================================================================

[SUITE 1] Track 1: Reference-Set, Single-Phase Overturn, Cross-Functional & P*dV Audit of AXH8
  BaRhH8 : raw(vs AllBin)=133.02 | raw(vs MP)=133.02 | corr(vs AllBin)=134.73 | rm_facet=103.14 meV/at | facet: 0.350 H + 0.225 BaH6Rh2 + 0.425 Ba3H12Rh2
    BaRhH8 top-6 single-phase add-one overturns (raw PBE vs MP):
      +Ba3H12Rh2  (agm006249720, gap=2.79 eV) -> 126.89 meV/at
      +BaH5Rh     (agm006652476, gap=1.24 eV) -> 103.14 meV/at
      +BaH4Rh     (agm002280315, gap=0.00 eV) ->  99.55 meV/at
      +Ba2H6Rh    (agm002153670, gap=0.00 eV) ->  90.08 meV/at
      +Ba4H12Rh3  (agm006359157, gap=0.00 eV) ->  85.06 meV/at
      +Ba2H7Rh    (agm006206275, gap=2.51 eV) ->  79.72 meV/at
  AcRhH8 : raw(vs AllBin)=148.93 | raw(vs MP)=148.93 | corr(vs AllBin)=156.72 | rm_facet=116.84 meV/at | facet: 0.200 H + 0.800 AcH6Rh
  BaIrH8 : raw(vs AllBin)=161.99 | raw(vs MP)=  0.00 | corr(vs AllBin)=192.46 | rm_facet=106.24 meV/at | facet: 0.033 Ir + 0.400 H + 0.567 Ba3H12Ir2
  AcIrH8 : raw(vs AllBin)=201.41 | raw(vs MP)=201.41 | corr(vs AllBin)=244.49 | rm_facet=133.14 meV/at | facet: 0.200 H + 0.800 AcH6Ir
  LaRhH8 : raw(vs AllBin)=118.69 | raw(vs MP)=118.69 | corr(vs AllBin)=128.02 | rm_facet=111.54 meV/at | facet: 0.200 H + 0.800 H6LaRh
  LaOsH8 : raw(vs AllBin)= 68.89 | raw(vs MP)= 68.89 | corr(vs AllBin)= 99.36 | rm_facet=  0.00 meV/at | facet: 0.300 H + 0.700 H5LaOs
  CeOsH8 : raw(vs AllBin)= 50.92 | raw(vs MP)= 50.92 | corr(vs AllBin)= 81.39 | rm_facet= 12.57 meV/at | facet: 0.300 H + 0.700 CeH5Os
  AcOsH8 : raw(vs AllBin)= 45.42 | raw(vs MP)= 45.42 | corr(vs AllBin)= 73.26 | rm_facet=  0.00 meV/at | facet: 0.300 H + 0.700 AcH5Os

  Cross-functional PBEsol 2023 & SCAN 2023 AXH8 drops (raw_db vs restored mol-H2 -0.80 eV/H):
    pbesol_2023 BaRhH8 : raw_db= 88.77 | molH2= 91.03 meV/at | dw_H=+0.100 | facet=[(0.45, 'Ba2H6Rh'), (0.05, 'Rh'), (0.5, 'H2')]
    pbesol_2023 BaIrH8 : raw_db=227.96 | molH2=142.26 meV/at | dw_H=+0.200 | facet=[(0.567, 'Ba3(H6Ir)2'), (0.033, 'Ir'), (0.4, 'H2')]
    pbesol_2023 LaRhH8 : raw_db=  0.00 | molH2= 82.04 meV/at | dw_H=+0.100 | facet=[(0.6, 'LaH4Rh'), (0.4, 'H2')]
    scan_2023   BaRhH8 : raw_db=105.94 | molH2=122.80 meV/at | dw_H=-0.000 | facet=[(0.6, 'BaH4Rh'), (0.4, 'H2')]
    scan_2023   BaIrH8 : raw_db=279.52 | molH2=202.74 meV/at | dw_H=+0.200 | facet=[(0.567, 'Ba3(H6Ir)2'), (0.4, 'H2'), (0.033, 'Ir')]
    scan_2023   LaRhH8 : raw_db=  0.13 | molH2= 96.98 meV/at | dw_H=-0.100 | facet=[(0.6, 'LaH4Rh'), (0.4, 'H2')]

  Exact P*dV upper bounds (Loubeyre 1996 & Silvera 1980 solid-H2 Vinet EOS):
    int_0^3GPa  V_H dP = 182.6–192.0 meV/H -> max H2 PV gain: BaIrH8(3GPa)=76.8 << 162.0; AcIrH8(3GPa)=38.4 << 201.4 meV/at
    int_0^10GPa V_H dP = 455.8–472.8 meV/H -> max H2 PV gain: AcRhH8(10GPa)=94.6 << 148.9 (raw) / 206 (Pires) meV/at

[SUITE 2] Track 1B: Pure-H Vertex Defects, Corner-Lifting Theorem & 389-Hydride Pareto Audit
  Defect 1 (PBEsol/SCAN 2023): sole H entry is metallic Fd-3m agm003279035 (d_HH=1.2756 A), +798.95 meV/H above molecular H2!
  Defect 2 (PBE 2025 energy_corrected): shifts pure H2 up by +152.341 meV/H (solid hydrides unshifted)!

  Exact RAW PBE vs DB_corr E_hull & 2023-comp ablation (6 false positives + 4 on-hull + top near-hull):
    Mg2PtH6        (agm002154264): DB_corr=191.78 | RAW_PBE=+207.58 | @2023_comps=207.54 | w_H=0.407
    Mg2RhH6        (agm002153628): DB_corr= 49.74 | RAW_PBE= +50.27 | @2023_comps=  3.39 | w_H=0.111
    RbCdH3         (agm002490790): DB_corr= 90.92 | RAW_PBE=+109.22 | @2023_comps=106.88 | w_H=0.219
    Al2MnH6        (agm002374192): DB_corr=102.03 | RAW_PBE=+102.03 | @2023_comps= 97.39 | w_H=0.000
    Al2ReH6        (agm002374193): DB_corr= 90.11 | RAW_PBE=+133.14 | @2023_comps=133.14 | w_H=0.667
    KCdH3          (agm002153253): DB_corr= 73.88 | RAW_PBE= +92.44 | @2023_comps= 90.95 | w_H=0.219
    Li2PdH3_Immm   (agm006435966): DB_corr= 26.78 | RAW_PBE= +26.78 | @2023_comps=  7.91 | w_H=0.000
    Li2PdH3_C2m    (agm005602559): DB_corr= 15.35 | RAW_PBE= +15.35 | w_H=0.000
    K2Pd2H6        (agm006647173): DB_corr= 30.51 | RAW_PBE= +31.81 | w_H=0.100
    H4Pd4_P42mnm   (agm004467204): DB_corr= 32.71 | RAW_PBE= +32.71 | w_H=0.000
    LaPt2H8        (agm003518322): DB_corr= 32.99 | RAW_PBE= +62.04 | w_H=0.409
    PdH_rs_Fm3m    (agm006250728): DB_corr= 34.88 | RAW_PBE= +34.88 | w_H=0.000
    NaPt4H12       (agm006489445): DB_corr= 39.51 | RAW_PBE= +68.00 | w_H=0.529
    Na2AuH4        (agm002153449): DB_corr= 62.22 | RAW_PBE= +78.52 | w_H=0.357
    Mg2NiH5        (agm006383260): DB_corr= 66.04 | RAW_PBE= +79.43 | w_H=0.125
    K2AuH4         (agm002153389): DB_corr= 67.47 | RAW_PBE= +75.12 | w_H=0.143
    PbPdPt2H7      (agm006772698): DB_corr= 70.34 | RAW_PBE=+118.94 | w_H=0.621
    Mg2IrH6        (agm002153623): DB_corr= 85.49 | RAW_PBE= +85.49 | w_H=0.000
    LiPtH3         (agm002493455): DB_corr=  0.00 | RAW_PBE=  -1.96 | w_H=0.120
    LaGa2H2        (agm002279336): DB_corr=  0.00 | RAW_PBE=  -9.58 | w_H=0.127
    Nb2OsH2        (agm002924088): DB_corr=  0.00 | RAW_PBE=  -1.58 | w_H=0.000
    Rh3H8          (agm005536596): DB_corr=  0.00 | RAW_PBE= +11.59 | w_H=0.727
    PdH_zb         (agm003077110): DB_corr=  0.00 | RAW_PBE= -91.19 | w_H=0.500
    Mg2RhH5        (agm005941475): DB_corr=  0.00 | RAW_PBE=  -6.96 | w_H=0.000
    Mg2RhH7        (agm006205740): DB_corr=  0.00 | RAW_PBE=  +0.95 | w_H=0.200
    Mg2IrH5        (agm005867299): DB_corr=  0.00 | RAW_PBE= -10.74 | w_H=0.000
    Mg2IrH7        (agm006193077): DB_corr=  0.00 | RAW_PBE=  -7.93 | w_H=0.000
    Ba2RhH6        (agm002153670): DB_corr=  0.00 | RAW_PBE= -35.80 | w_H=0.000
    Ba2IrH6        (agm002153562): DB_corr=  0.00 | RAW_PBE= -21.51 | w_H=0.000

  Full 389/389 (>=39 K) Pareto Audit: 0 on-hull; min E_hull(mu*=0.10) = 26.78 meV/at (Li2PdH3);
    min E_hull(Tc_El(0.16)>=39 K) = 49.74 meV/at DB (agm002153628 H6Mg2Rh, 50.27 meV/at raw PBE)!

[SUITE 3] Track 2: Exact QE Force-Constants Wigner-Seitz 8x8x8 BZ Interpolation & ZPE Audit
  PbPdPt2H7      (agm006772698): dfpt_err=0.0032 cm-1 | ZPE(comm= 95.89, ws8= 95.80) meV/at | fmin_ws8= -231.4 cm-1  <-- HIDDEN WS8 IMAGINARY INSTABILITY!
  RbCdH3         (agm002490790): dfpt_err=0.0032 cm-1 | ZPE(comm= 86.77, ws8= 86.76) meV/at | fmin_ws8= -150.8 cm-1  <-- HIDDEN WS8 IMAGINARY INSTABILITY!
  LaPt2H8        (agm003518322): dfpt_err=0.0054 cm-1 | ZPE(comm=138.59, ws8=138.45) meV/at | fmin_ws8= -420.6 cm-1  <-- HIDDEN WS8 IMAGINARY INSTABILITY!
  (all 29 crystals verified; max DFPT self-test error = 0.0054 cm^-1)

  ZPE Balance Highlights (max DFPT self-test error across 29 crystals = 0.0054 cm^-1):
    1. Li2PdH3 (Immm vs C2/m polymorph): static +11.43 -> ZPE-incl +7.05 meV/at (still above C2/m!)
       Li2PdH3 (Immm vs LiH+LiPdH2): ZPE-incl +18.26 meV/at (closing hull would need ZPE(LiH) >= 179.8 meV/at!)
    2. Rock-salt PdH vs zinc-blende PdH: static +34.88 + dZPE (-57.62) = -22.74 meV/at (flips on-hull; anharmonicity kills Tc 41.6->9 K!)
    3. Mg2RhH6 vs 8/9 Mg2RhH5 + 1/9 H2(135-155 meV/H): static +50.27 -> ZPE-incl +43.09 to +45.31 meV/at
    4. Mg2IrH6 vs 4/9 Mg2IrH5 + 5/9 Mg2IrH7: closing +85.49 meV/at requires unphysical ZPE(Mg2IrH7) >= 279.7 meV/at!

[SUITE 4] Track 3: Exact Unstrided Matsubara Migdal-Eliashberg Audit & BaRhH8 Coulomb Fragility
  LiPtH3        : lam=0.61 wlog=  685 K | El(0.10)=17.55 (db=17.461, wc10=17.22) | El(0.16)=10.59 | El(0.20)= 7.53 | mu*39=0.0019 | dos1..10=74.9..14.3 K
  LaGa2H2       : lam=0.85 wlog=  259 K | El(0.10)=14.51 (db=14.526, wc10=14.47) | El(0.16)=11.05 | El(0.20)= 9.38 | mu*39=0.0000
  Nb2OsH2       : lam=1.09 wlog=  157 K | El(0.10)=13.92 (db=13.964, wc10=13.90) | El(0.16)=11.75 | El(0.20)=10.68 | mu*39=0.0000
  Rh3H8         : lam=0.61 wlog=  411 K | El(0.10)= 9.12 (db=9.115 , wc10= 9.02) | El(0.16)= 5.36 | El(0.20)= 3.79 | mu*39=0.0000
  Li2PdH3_Immm  : lam=1.18 wlog=  444 K | El(0.10)=45.38 (db=45.38 , wc10=45.07) | El(0.16)=36.37 | El(0.20)=31.82 | mu*39=0.1408 | dos1..10=72.4..37.5 K
  Mg2RhH6       : lam=0.93 wlog=  787 K | El(0.10)=53.74 (db=53.309, wc10=52.93) | El(0.16)=40.65 | El(0.20)=33.79 | mu*39=0.1691 | dos1..10=102.2..33.6 K
  Mg2IrH6       : lam=1.12 wlog=  635 K | El(0.10)=60.65 (db=60.483, wc10=59.80) | El(0.16)=47.39 | El(0.20)=40.71 | mu*39=0.2114 | dos1..10=138.5..35.1 K

  BaRhH8 Independent Coulomb-Fragility Bounds (lambda=0.80, Huang Tc_El=52.0 K / Pires Tc_AD=49.6 K):
    Allen-Dynes (w2/wlog=1.0): mu*_crit(Pires 49.6K)=0.1330 | mu*_crit(Huang 52.0K)=0.1389
    Allen-Dynes (w2/wlog=1.3): mu*_crit(Pires 49.6K)=0.1327 | mu*_crit(Huang 52.0K)=0.1385
    Matsubara ME [Extremal single Einstein]: mu*_crit(39K)=0.1587 | Tc(0.16)=38.73 K | Tc(0.20)=31.76 K
    Matsubara ME [Huang Fig.5e 3-band     ]: mu*_crit(39K)=0.1498 | Tc(0.16)=36.69 K | Tc(0.20)=29.03 K
    Matsubara ME [Broad flat 300-1900cm-1 ]: mu*_crit(39K)=0.1520 | Tc(0.16)=37.30 K | Tc(0.20)=29.72 K
    Morel-Anderson (mu_bare=0.30, w_c=0.23 eV): E_eff=2.0 eV -> mu*=0.182; E_eff=1.5 eV -> mu*=0.192 (> mu*_crit)

====================================================================================
ALL SUITES PASSED (0 assertion failures) in 29.43 s!
====================================================================================
```

## Sources

All primary literature and public databases directly opened and analyzed for this work:

1. **Cerqueira, T. F. T., Fang, Y.-W., Errea, I., Sanna, A., & Marques, M. A. L. (2024).** *Searching Materials Space for Hydride Superconductors at Ambient Pressure.* Adv. Funct. Mater. 34, 2404043. https://arxiv.org/abs/2403.13496
2. **Gao, K., Cerqueira, T. F. T., Sanna, A., Fang, Y.-W., Dangić, Đ., Errea, I., Wang, H.-C., Botti, S., & Marques, M. A. L. (2025).** *The Maximum $T_{\mathrm{c}}$ of Conventional Superconductors at Ambient Pressure.* Nat. Commun. 16, 8253. https://arxiv.org/abs/2502.18281
3. **Sanna, A., Cerqueira, T. F. T., Cubuk, E. D., Errea, I., & Fang, Y.-W. (2025/2026).** *Search for thermodynamically stable ambient-pressure superconducting hydrides in GNoME database.* Commun. Phys. 9, 94. DOI: `10.1038/s42005-026-02552-4`; https://arxiv.org/abs/2508.19781
4. **Huang, H., Yan, X., Wang, M., et al. (2025).** *High-Temperature Superconductivity of Thermodynamically Stable Fluorite-Type Hydrides at Ambient Pressure.* Adv. Sci. 12, e12696. DOI: `10.1002/advs.202512696`; https://pmc.ncbi.nlm.nih.gov/articles/PMC12667446/
5. **Gadallah, A. A., & Ismail, S. (2026).** *One phase can overturn a stability verdict: reference-set dependence of thermodynamic stability in Mg–Ir–H, tested against the experimental record.* arXiv preprint. https://arxiv.org/abs/2611.39233
6. **Pires, da Silva, Gao, Hiorth, Cerqueira, Cavignac, De Breuck, Wang, Dangić, Fang, Sanna, Cui, Errea, Törmä, & Marques (2026).** *Machine learning driven exploration of hydride superconductors at ambient pressure.* Comput. Mater. Today 10, 100052. DOI: `10.1016/j.commt.2026.100052` (CC-BY PDF via Max Planck PuRe: https://hdl.handle.net/21.11116/0000-0012-BD4F-0).
7. **Sanna, A., Cerqueira, T. F. T., Fang, Y.-W., Errea, I., Ludwig, A., & Marques, M. A. L. (2024).** *Prediction of ambient pressure conventional superconductivity above 80 K in hydride compounds.* npj Comput. Mater. 10, 44. https://arxiv.org/abs/2310.06804
8. **Dolui, K., Conway, L. J., Heil, C., Strobel, T. A., Prasankumar, R., & Pickard, C. J. (2024).** *Feasible Route to High-Temperature Ambient-Pressure Hydride Superconductivity.* Phys. Rev. Lett. 132, 166001. https://arxiv.org/abs/2310.07562
9. **Wu et al. (2026).** *Superconducting Hydride Mg2RhH6 Experimentally Achieved at Lower Pressure.* J. Am. Chem. Soc. 148, 36854. https://arxiv.org/abs/2608.15745
10. **Alexandria 3D Open Ab Initio Database (CC BY 4.0, Schmidt, Wang, Cerqueira, Botti, & Marques):** `hull_pbe_2025` (2025.07.02, 174,601 entries), `hull_pbesol` (2023.12.29, 47,749 entries), `hull_scan` (2023.12.29, 51,359 entries), QE DFPT `ph_3d` archive (2025.08.11, 83,801 entries), and OPTIMADE API (`https://alexandria.icams.rub.de/`).
11. **Materials Project OPTIMADE API:** `https://optimade.materialsproject.org/v1/structures` (queried live to audit ternary coverage in all 8 $AX\text{H}_8$ systems).
12. **Physics Commons PC-6557 & Challenge Issue #8224:** https://openrsi.foundation/openrsi-physics/#commons/p/PC-6557 and https://github.com/OpenRSI-Foundation/physics-commons/issues/8224 (1 upheld challenge; 0 prior solution submissions as of 2026-12-27).
13. **Standard theory & EOS parameter references cited in derivations (standard textbook/EOS equations and published parameters verified via opened sources and cross-checked):** Allen, P. B. & Dynes, R. C. (1975), Phys. Rev. B 12, 905, DOI `10.1103/PhysRevB.12.905`; Morel, P. & Anderson, P. W. (1962), Phys. Rev. 125, 1263, DOI `10.1103/PhysRev.125.1263`; Errea, I., Calandra, M., & Mauri, F. (2013), Phys. Rev. Lett. 111, 177002, DOI `10.1103/PhysRevLett.111.177002` (cited in Refs. 1, 7); Loubeyre, P., et al. (1996), Nature 383, 702, DOI `10.1038/383702a0`; Silvera, I. F. (1980), Rev. Mod. Phys. 52, 393, DOI `10.1103/RevModPhys.52.393`.

## Comparison with known results

- **Prior Physics Commons submissions:** As of 2026-12-27, there are **0** prior solution submissions for PC-6557 and **1** upheld challenge (Issue `#8224`, GitHub user `xiaohuang-6`), which corrected the problem card so $\text{AcRhH}_8$ is recorded at $+6\text{ meV/atom}$ at $0\text{ GPa}$ and fixed Sanna et al.'s GNoME filter counts and $\text{LiZrRuH}_6$ RPA-Eliashberg hierarchy ($30.7 \to 14.2 / 11.3 / 17\text{ K}$), leaving $\text{BaRhH}_8$ as the sole remaining claimed on-hull $T_c > 39\text{ K}$ candidate. Issue `#8224` did not cite Pires et al. (2026).
- **Relative to Huang et al. (2025, `PMC12667446`):** We quantitatively overturn their central claim that $\text{BaRhH}_8$ is thermodynamically stable on the $0\text{ GPa}$ convex hull with $T_c = 52\text{ K}$, and further refute their $3\text{ GPa}$ ($\text{BaIrH}_8$, $\text{AcIrH}_8$) and $10\text{ GPa}$ ($\text{AcRhH}_8$) stabilization pressures via exact ternary complex-hydride facets, cross-functional PBE/PBEsol/SCAN audits, solid-$\text{H}_2$ Vinet $P\Delta V$ bounds, dehydrogenation ZPE destabilization, and spectral-shape-independent Coulomb fragility ($\mu^*_{\text{crit}} \le 0.1587$).
- **Relative to Pires et al. (2026, *Comput. Mater. Today* 10, 100052):** Pires et al. (missed by the PC-6557 problem card) were the first to report single-number hull distances for $\text{BaRhH}_8$ ($104\text{ meV/atom}$, $T_c^{\text{AD}}(0.10) = 49.6\text{ K}$) and $\text{AcRhH}_8$ ($206\text{ meV/atom}$), and noted that none of their $>600$ screened hydrides with $T_c^{\text{AD}}(0.10) \ge 20\text{ K}$ lies on the hull. Going substantially beyond Pires et al., we: (1) identify the exact missing closed-shell $18\text{-}e^-$ competing phases, single-phase add-one overturns, and remove-all-facet robustness across **all eight** $AX\text{H}_8$ systems (reconciling $0 \to 104$ and $6 \to 206\text{ meV/atom}$); (2) prove cross-functional instability in PBEsol and pure-$\text{H}_2$-independent SCAN ($+122.80\text{ meV/atom}$) plus $P\Delta V$ refutation at $3\text{--}10\text{ GPa}$; (3) expose two pure-H reference defects in Alexandria (`agm003279035` in 2023 PBEsol/SCAN and the $+152.341\text{ meV/H}$ pure-$\text{H}_2$ gas shift in PBE 2025 `energy_corrected`); (4) compute exact QE Wigner–Seitz $8\times 8\times 8$ harmonic ZPEs and uncover three hidden dense-BZ imaginary phonon instabilities ($\text{LaPt}_2\text{H}_8$, $\text{PbPdPt}_2\text{H}_7$, $\text{RbCdH}_3$); and (5) replace fixed $\mu^*=0.10$ Allen–Dynes with exact unstrided Matsubara Migdal–Eliashberg across $\mu^* \in [0.10, 0.25]$ and Gaussian broadenings.
- **Relative to Gadallah & Ismail (2026, `arXiv:2611.39233`):** We extend their single-system (`Mg–Ir–H`) reference-set methodology across all eight $AX\text{H}_8$ systems and 39,002 hydrides, prove the exact **Corner-Lifting Theorem** contrasting missing pure-element polymorphs against their uniform shift-invariance result (Sec. 4.2), and quantitatively resolve their explicit Limitation #4 (uncalculated ZPE residual, Sec. 10) for both $\text{Mg}_2\text{IrH}_6$ and $\text{Mg}_2\text{RhH}_6$ directly from DFPT real-space force constants.
- **Relative to Cerqueira et al. (`2403.13496`), Gao et al. (`2502.18281`), and Sanna et al. (`2508.19781`):** Consistent with Sanna et al.'s finding that GNoME on-hull screening caps out at $17\text{ K}$ ($\text{LiZrRuH}_6$ multiband RPA), our exhaustive raw-PBE + Matsubara-Eliashberg audit of the 39,002-hydride Alexandria archive establishes an even sharper global on-hull ceiling ($17.55\text{ K}$ in $\text{LiPtH}_3$ at $\mu^*=0.10$, $14.51\text{ K}$ in cross-functionally on-hull $\text{LaGa}_2\text{H}_2$) and demonstrates that every $\ge 39\text{ K}$ candidate surviving WS-8 dynamical stability and realistic $\mu^* \ge 0.16$ lies at least **$50.27\text{ meV/atom}$** ($43.1\text{--}45.3\text{ meV/atom}$ including DFPT ZPE) above the ambient-pressure convex hull.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-035 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
