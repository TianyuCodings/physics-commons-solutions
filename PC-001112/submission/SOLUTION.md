## Result

We derive and evaluate an oxidation-state-free, 3D-structure-based crystal synthesizability potential $\Psi_0(\mathcal{C})$ computed directly from raw atomic geometry—lattice matrix $L \in \mathbb{R}^{3\times 3}$, fractional coordinates $\{\mathbf{f}_i\}$, and atomic numbers $\{Z_i\}$—together with universal elemental covalent radii (Cordero et al. 2008) and Pauling electronegativities. Using Minkowski lattice reduction with integer unimodular tracking, integer Hermite Normal Form (HNF) primitive-cell reduction with circular-mean orbit merging, complete Euclidean-ball neighbor shells with $C^2$ smooth finite-support cutoffs, tie-free species-resolved point-distance distributions (PDD), and smooth-weighted reciprocal-sphere planar cleavage, every descriptor in $\Psi_0$ is independent of cell presentation—invariant to machine precision under 3D rotations and reflections $O(3)$, origin translations, unimodular basis changes $GL(3,\mathbb{Z})$, integer supercell replications, and atom index permutations (verified across 150 Materials Project audit crystals: $0/150$ changing by $> 10^{-9}$, max descriptor change $\le 2.84 \times 10^{-14}$, max $\Psi_0$ change $\le 7.55 \times 10^{-15}$; noting that discrete orbit-clustering thresholds remain step functions for hypothetical structures sitting within machine epsilon of a threshold). The score requires neither DFT slab calculations, formal oxidation-state assignment, nor ionic-radius lookup.

Combining three dimensionless statistical-mechanical mechanisms with zero fitted numerical weights yields the core structural potential $\Psi_{0,\text{core}}$, the extended six-term potential $\Psi_{0,\text{full}}$, and the purely local ablation $\Psi_{0,\text{loc}}$ (removing symmetry multiplicity $\ln\bar{m}$):
$$\Psi_{0,\text{core}}(\mathcal{C}) \;=\; \underbrace{\ln \bar{m}}_{\text{I: Assembly}} \;+\; \underbrace{\big(d_{\text{cage}} - 2\,\Phi_{\text{dis}}^{\max}\big)}_{\text{II: Order–disorder resistance}} \;+\; \underbrace{\Big(\tfrac{1}{3}\ln \max(\lambda_{\min}, 10^{-3}) - \ln\!\big(1 + \tfrac{\hat{\gamma}_W}{\gamma_0}\big)\Big)}_{\text{III: 3D rigidity–cleavage CNT ratio}},$$
$$\Psi_{0,\text{full}}(\mathcal{C}) \;=\; \Psi_{0,\text{core}}(\mathcal{C}) + \Delta_{\text{shell}} - \sigma_{\text{strain}}, \qquad \Psi_{0,\text{loc}}(\mathcal{C}) \;=\; \Psi_{0,\text{full}}(\mathcal{C}) - \ln\bar{m},$$
where $\gamma_0 = 0.10\text{ \AA}^{-2}$, $\bar{m} = N_{\text{prim}}/k_{\text{sym}} = \eta_{\text{prim}}^{-1} \ge 1$ is the primitive-cell orbit multiplicity, $d_{\text{cage}}$ is the capped minimum inter-species 8-neighbor PDD cage separation, $\Phi_{\text{dis}}^{\max}$ is the order–disorder antisite collapse susceptibility, $\lambda_{\min}$ is the softest eigenvalue of the 3D Einstein cage-stiffness tensor, $\hat{\gamma}_W$ is the reciprocal-sphere broken-bond Wulff surface-energy estimator, $\Delta_{\text{shell}}$ is the coordination-shell gap, and $\sigma_{\text{strain}} = \ln(1 + c_{\text{strain}}/0.05)$ is the log steric contact strain. When thermodynamic convex-hull distance $E_{\text{hull}} \ge 0$ is available, adding the Boltzmann-scaled thermodynamic term ($E_0 = 25\text{ meV/atom} \approx k_B T_{\text{room}}$) gives the zero-fitted-weight thermostructural score
$$\Psi_0^{\text{th}}(\mathcal{C}) \;=\; -\ln\!\left(1 + \frac{\max(E_{\text{hull}}, 0)}{E_0}\right) + \Psi_0(\mathcal{C}).$$
Alongside the zero-fitted-weight formulas, we evaluate chemical-system-grouped out-of-fold linear combinations (`Phys-6`, 6 structural invariants; `Phys-10` for within-composition polymorph pairs).

**Scope of empirical performance and evaluation protocol (retrospective benchmarks, not a blind test):** The functional form of $\Psi_0$ was developed on the labelled Materials Project (MP) dataset (`N = 130,418` valid crystals from Zenodo `24925791`), and the external laboratory transfer set from Di Gianluca, Hamlin et al. (Nov 2026, Zenodo `24119590`, `N = 34` arc-melted ternaries) was inspected during development prior to the final write-up; accordingly, neither MP nor Hamlin is claimed as a blind test. Performance relative to thermodynamic screening by $-E_{\text{hull}}$ is sharply regime-dependent:

1. **Where structure-only $\Psi_0$ ties or trails $-E_{\text{hull}}$ (explicit limitations):**
   - **Full MP overall ($N = 130{,}418$):** Structure-only $\Psi_{0,\text{core}}$ ($0.7546$) and $\Psi_{0,\text{full}}$ ($0.7530$) statistically **tie** $-E_{\text{hull}}$ ($0.7484$; chemsys-clustered bootstrap $\Delta = +0.0062$ $[-0.0043, +0.0170]$, $p = 0.25$ and $\Delta = +0.0046$ $[-0.0058, +0.0148]$, $p = 0.37$).
   - **Within fixed space groups (`W-SG`):** Structure-only $\Psi_{0,\text{core}}$ ($0.6351$), $\Psi_{0,\text{full}}$ ($0.6467$), and $\Psi_{0,\text{loc}}$ ($0.6444$) **trail** $-E_{\text{hull}}$ ($0.7048$).
   - **Same-composition polymorph pairs ($22{,}350$ pairs / $3{,}812$ formulas Label A; $17{,}502$ / $3{,}350$ Clean Label C):** Structure-only $\Psi_{0,\text{core}}$ ($63.29\%$ Label A / $65.02\%$ Clean C) **trails** $-E_{\text{hull}}$ ($71.42\%$ / $72.09\%$). Pairwise-CV structure-only `Phys-10` reaches $71.29\%$ (A) / $73.05\%$ (C), approximately matching $-E_{\text{hull}}$.
   - **Retrospective external Hamlin et al. (Nov 2026) 34-target arc-melting set (no weights fitted on Hamlin; not blind):** Structure-only $\Psi_{0,\text{core}}$ ($0.5962$), $\Psi_{0,\text{full}}$ ($0.6827$, $p = 0.065$), and $\Psi_{0,\text{loc}}$ ($0.7163$, $p = 0.035$) **trail** signed DFT hull depth `-hull_rest_meV` ($0.8221$, $p = 2.6\times 10^{-3}$), though they exceed clipped 0 K $-E_{\text{hull}}$ ($0.5769$, tied at $0$ for $30/34$ targets) and MP-trained `Trivial-5` ($0.4904$) and `PRIS-2` ($0.4423$), both of which fall below random.
2. **Where structure-only $\Psi_0$ clearly outperforms $-E_{\text{hull}}$:**
   - **On-hull phases ($E_{\text{hull}} = 0$):** $\Psi_{0,\text{core}}$ ($0.6878$) and $\Psi_{0,\text{full}}$ ($0.6874$) vs $-E_{\text{hull}}$ ($0.5000$, completely uninformative; $\Delta = +0.1878$ $[+0.1804, +0.1952]$, $p < 10^{-300}$).
   - **Metastable gray zone ($0 < E_{\text{hull}} \le 0.10\text{ eV/atom}$):** $\Psi_{0,\text{core}}$ ($0.7669$, $\Delta = +0.0835$ $[+0.0720, +0.0968]$, $p = 4.2\times 10^{-38}$) and $\Psi_{0,\text{full}}$ ($0.7654$, $\Delta = +0.0820$, $p = 6.6\times 10^{-36}$) vs $-E_{\text{hull}}$ ($0.6834$).
   - **High-energy metastable phases ($E_{\text{hull}} > 0.10\text{ eV/atom}$):** $\Psi_{0,\text{core}}$ ($0.7390$) and $\Psi_{0,\text{full}}$ ($0.7423$, $\Delta = +0.2799$ $[+0.2577, +0.3085]$, $p = 7.4\times 10^{-99}$) vs $-E_{\text{hull}}$ ($0.4624$, where hull energy inverts).
   - **Chronologically clean retrospective ICSD deposition-order gray-zone holdouts (`ICSD < 450,000`, $q = 0.6, 0.7, 0.8, 0.9$):** Auditing Aydın (Dec 2026)'s ICSD numbering reveals that codes `600,001–700,000` ($N = 5{,}221$, median $\text{APF} = 0.789$ vs $0.549$ for `1–450,000`) reflect the retrospective Pauling File / Pearson's Handbook intermetallic import, inflating `Trivial-5` to $0.8161$ at $q = 0.9$. On the chronologically clean split (`ICSD < 450,000`), `Trivial-5` drops to $0.6127$–$0.6890$, whereas structure-only $\Psi_{0,\text{full}}$ reaches **$0.7663$–$0.7901$** vs $-E_{\text{hull}}$ **$0.6839$–$0.7190$** ($q = 0.8$: $0.7812$ vs $0.7024$, $\Delta = +0.0788$ $[+0.0605, +0.0981]$, $p = 4.3\times 10^{-16}$).
3. **Combining structure with $E_{\text{hull}}$ ($\Psi_0^{\text{th}}$ and CV-fitted `Phys-6+Eh` / `Phys-10+Eh`):**
   - **Full MP & LOEO:** Zero-fitted-weight $\Psi_{0,\text{core}}^{\text{th}}$ ($0.8101$, $\Delta = +0.0617$ $[+0.0573, +0.0662]$, $p = 5.6\times 10^{-168}$) and $\Psi_{0,\text{full}}^{\text{th}}$ ($0.8111$, $\Delta = +0.0627$, $p = 2.3\times 10^{-174}$) gain $\approx +0.06$ AUROC over $-E_{\text{hull}}$ ($0.7484$), achieve $0.8306$ / $0.8312$ on Clean Label C, gain $+0.023$–$0.030$ within space groups (`W-SG`: $0.7276$ / $0.7343$ vs $0.7048$, while `Trivial-5 + E_hull` $0.6971$ and `PRIS-2 + E_hull` $0.6840$ both degrade below $-E_{\text{hull}}$), and beat $-E_{\text{hull}}$ on **80/80 periodic-table elements** in Leave-One-Element-Out evaluation (mean $0.8078$ / $0.8094$ vs $0.7400$). OOF-CS `Phys-6 + E_hull` reaches $0.8199$ overall ($+0.0715$ vs $-E_{\text{hull}}$, $+0.0289$ vs `Trivial-5 + E_hull`, $+0.0238$ vs `PRIS-2 + E_hull`), $0.8075$ in the gray zone ($+0.1241$), and $0.8317$ on Clean Chron. ICSD $q = 0.8$ (AUPRC $0.1616$ vs $0.0984$). `Local-6 + E_hull` (without $\ln\bar{m}$) reaches `W-SG` $= 0.7415$ ($+0.0367$ over $-E_{\text{hull}}$).
   - **Same-composition polymorph pairs (modest gains):** Adding $E_{\text{hull}}$ to $\Psi_{0,\text{core}}$ improves formula-balanced pair accuracy by $+2.45\text{ pp}$ (Label A: $73.87\%$ vs $71.42\%$, $p = 3.8\times 10^{-5}$) and $+2.94\text{ pp}$ (Clean C: $75.04\%$ vs $72.09\%$, $p = 1.9\times 10^{-6}$), while top-20%-confidence accuracy rises from $80.00\%$ / $78.88\%$ to $91.71\%$ / $92.50\%$. Pairwise-CV `Phys-10 + E_hull` reaches $75.33\%$ (A, $+3.90\text{ pp}$) / $76.54\%$ (C, $+4.44\text{ pp}$), compared with published in-sample `PU-CGCNN CLscore` ($65.44\%$ / $66.69\%$ on the $N = 98{,}453$ overlap).
   - **Retrospective external Hamlin et al. (Nov 2026) transfer:** Adding $\Psi_{0,\text{full}}$ or $\Psi_{0,\text{loc}}$ to signed DFT hull depth (`-hull_rest_meV / 25 meV`, baseline $0.8221$ all-34 / $0.8750$ vs disordered collapse, tie-averaged P@8 $= 0.500$) increases point AUROC to $0.8413 / 0.9000$ (P@8 $= 0.625$) and $0.8510 / 0.9250$ (P@8 $= 0.500$), respectively; given $N = 34$ (8 positives), paired stratified bootstrap 95% CIs on the gain over hull depth span zero ($+0.0192$ $[-0.0433, +0.0913]$ and $+0.0288$ $[-0.0240, +0.0962]$). On the 3 DFT-discrepant laboratory polymorph pairs, $\Psi_{0,\text{full}}$ ranks the experimentally formed phase higher in 3/3 cases: `GdPt2Ge` ($Pnma$ exp $+0.528$ vs $Cmcm$ OQMD $-0.251$), metastable `YCoSi` ($Pnma$ $+31.3\text{ meV/atom}$ exp $-0.215$ vs $P4/nmm$ DFT GS $-0.354$), and metastable `YCoSi3` ($Cmmm$ $+7.5\text{ meV/atom}$ exp $+0.455$ vs $I4mm$ DFT GS $-0.708$, with $4.2\times$ lower $\hat{\gamma}_W = 0.0630$ vs $0.2671$).
4. **Mechanistic Validation (DFT Wulff Surfaces & Navrotsky–Zeng CNT Sign Flip) and Pure-Phosphorus Audit (Hittorf's Violet Phosphorus Paradox Remains Open):**
   - Across all $N = 127$ MP crystals with DFT Wulff slab energies, $\hat{\gamma}_W$ achieves **Spearman $\rho = 0.8894$ ($p = 2.51 \times 10^{-44}$)** and reproduces Zeng et al. (2024)'s $\text{LiTiOPO}_4$ metastable crossover ($\hat{\gamma}_{\min}(t)/\hat{\gamma}_{\min}(o) = 0.8366$ vs DFT $44.85/58.65 = 0.7647$) without DFT slab calculations.
   - Across $130{,}418$ MP crystals, $\hat{\gamma}_W$ exhibits the Navrotsky–Zeng CNT sign flip: conditioned on $E_{\text{hull}}$ (standardized `Phys-6+Eh` weight $-0.394$ overall / $-0.346$ gray zone, opposite to $+\ln\lambda_{\min}$ at $+0.416 / +0.347$) and across all metastable phases with $E_{\text{hull}} > 0.10\text{ eV/atom}$, lower $\hat{\gamma}_W$ favors realization ($-\ln(1+\hat{\gamma}_W/\gamma_0)$ AUROC $= 0.6295$ vs $-E_{\text{hull}} = 0.4624$).
   - **Pure-phosphorus audit and withdrawal of Hittorf's violet phosphorus claim:** Our method does **not** resolve Oganov's Hittorf violet phosphorus paradox (Oganov 2018, pp. 649, 656; Deringer et al. 2018). First, although thermal PDD coarsening collapses the raw Wyckoff entropy of Hittorf's violet phosphorus (`mp-568348`, 84 atoms, $P2/c$) from $I_G = I_{\text{split}} = 4.39\text{ bits/atom}$ to $I_{\text{split}}^{\text{th}} = 0.00\text{ bits/atom}$, **`I_split_th` is not a term in any $\Psi_0$ score** ($\Psi_{0,\text{core}}$, $\Psi_{0,\text{full}}$, $\Psi_{0,\text{loc}}$, or `Phys-6`), and in our own MP feature table (`N = 12` pure-P polymorphs: 7 experimental, 5 theoretical) `I_split_th = 0.00` for **4 of 5 theoretical** pure-P structures as well as **6 of 7 experimental** ones (pure-P $\text{AUROC}(-I_{\text{split}}^{\text{th}}) = 0.5429$; full-MP $\text{AUROC} = 0.5186$, vanishing for $42.3\%$ of experimental and $38.8\%$ of theoretical crystals). Hence its vanishing for Hittorf phosphorus has no discriminatory power for why that phase forms. Second, evaluating $\Psi_0$ itself (using only its actual terms) across the $N = 12$ MP pure-P polymorphs yields pure-P AUROC $= 0.6857$ ($\Psi_{0,\text{core}}$), $0.6286$ ($\Psi_{0,\text{full}}$), and $0.6857$ ($\Psi_{0,\text{loc}}$) vs $0.6000$ for $-E_{\text{hull}}$, and **on all three structure-only potentials Hittorf's violet phosphorus ranks below an unrealized theoretical 4-atom $Pmna$ (SG 53) polymorph**: Hittorf P ranks **3rd of 12** on $\Psi_{0,\text{core}}$ ($+2.592$ vs experimental black P `mp-157` $+2.689$ and theoretical $Pmna$ $+2.667$), **3rd of 12** on $\Psi_{0,\text{full}}$ ($+3.013$ vs $+3.138$ and $+3.116$), and **5th of 12** on $\Psi_{0,\text{loc}}$ ($+1.627$ vs theoretical $Pmna$ $+1.730$). It ranks **1st of 12** on $\Psi_{0,\text{core}}^{\text{th}}$ / $\Psi_{0,\text{full}}^{\text{th}}$ ($+2.592$ / $+3.013$, AUROC $= 0.6857$) only because MP PBE DFT (without dispersion corrections) assigns `mp-568348` $E_{\text{hull}} = 0.0000\text{ eV/atom}$ below black phosphorus ($+0.0202\text{ eV/atom}$), whereas in experiment and dispersion-corrected DFT Hittorf's violet phosphorus is metastable. Explaining why complex metastable tubular/polymeric covalent allotropes such as Hittorf's violet phosphorus form selectively over lower-energy alternatives therefore remains **open**.

## Claim

partial result

*(Explicit scope boundary: this is a partial result, not a full solution. Static 3D crystal geometry cannot capture precursor-dependent reaction pathways, synthesis temperature/atmosphere/pressure schedules, or kinetic trapping in molecular/organic crystals, and neither $\Psi_0$ nor $I_{\text{split}}^{\text{th}}$ resolves Oganov's Hittorf violet phosphorus paradox. Furthermore, structure-only $\Psi_0$ ties $-E_{\text{hull}}$ on full MP overall and trails $-E_{\text{hull}}$ within fixed space groups, on same-composition polymorph pairs, and relative to signed DFT hull depth on the Hamlin set; its clear standalone advantage over $-E_{\text{hull}}$ occurs in the on-hull, gray-zone, high-energy metastable ($>0.10\text{ eV/atom}$), and clean retrospective chronological ICSD regimes, while combining $\Psi_0$ with $E_{\text{hull}}$ provides $+0.06$ AUROC overall and $+2.5$–$2.9\text{ pp}$ on polymorph pairs. Neither MP nor Hamlin is claimed as a blind test.)*

## Which open part

This work addresses the inorganic 3D-structure core of **PC-001112** as posed by Oganov (2018) and restated as open by Hunnisett et al. (2024), Zhou et al. (2025), and Schlesinger & Bartel (2026), and extends earlier work by **Issue #7399** and **Song, Law & Cheng (Nov 2026, PRIS/PSS)**:

1. **Issue #7399** derived a finite-barrier inversion bound strictly inside a synthetic 1D Becker–Döring chain with prescribed $(\gamma_k, \kappa_k, D_k)$, explicitly leaving open how to compute physical synthesizability descriptors directly from real 3D crystal coordinates and evaluate them retrospectively on real crystal databases and laboratory outcomes.
2. **Song, Law & Cheng (Nov 2026, `arXiv:2609.01209v2`)** discovered 8 plausibility laws (PRIS) and a 6-term continuous score (PSS), but 4 of 6 PSS terms require formal oxidation states and Shannon ionic radii (reducing charge-free intermetallics and elements to `v_atom` and `eta_site`, i.e., `PRIS-2`), PSS trailed DFT $E_{\text{hull}}$ on overall same-composition polymorph ranking ($68.1\%$ vs $75.0\%$), and PSS did not model inter-species order–disorder collapse, 3D Einstein cage stiffness, or broken-bond Wulff cleavage energy.
3. **Schlesinger & Bartel (2026)** and **Aydın (Dec 2026)** documented that existing black-box PU-ML synthesizability models overestimate synthesizability relative to thermodynamic selectivity or suffer database/leakage artifacts, while $-E_{\text{hull}}$ degrades in the gray zone ($0.6834$) and inverts above $0.10\text{ eV/atom}$ ($0.4624$).
4. **Remaining open parts** not solved here: **Oganov's Hittorf violet phosphorus paradox** (explaining why complex metastable tubular/polymeric covalent allotropes such as 84-atom $P2/c$ Hittorf phosphorus form selectively over lower-energy alternatives; Oganov 2018 p. 656; Deringer et al. 2018), precursor-dependent solid-state reaction-pathway barriers (e.g., Schlesinger & Bartel's $\Gamma_{\text{opt}}$ coupled with epitaxial nucleation), organic/molecular conformational polymorphism (Hunnisett et al. 2024; Zhou et al. 2025), truly prospective blind experimental screening campaigns, and full *ab initio* anharmonic free energies and diffusion kinetics across $(T, P, \mu)$.

## Derivation

Every term in $\Psi_0(\mathcal{C})$ is computed directly from raw crystal geometry in `crystal_physics.py` and `verify.py`. We explicitly distinguish **proved mathematical identities** from **mean-field / harmonic / CNT physical models** and credit previously published ingredients.

### 1. Cell-Presentation-Independent Representation ($O(3) \times \text{Translation} \times GL(3,\mathbb{Z}) \times \text{Supercell} \times S_N$)

Given a crystal $\mathcal{C} = (L, \{\mathbf{f}_i\}_{i=1}^N, \{Z_i\}_{i=1}^N)$ with row-vector lattice matrix $L \in \mathbb{R}^{3\times 3}$, fractional coordinates $\mathbf{f}_i \in [0,1)^3$, and atomic numbers $Z_i$:

1. **Minkowski reduction with integer unimodular tracking:** We apply LLL reduction ($\delta = 0.99$) followed by greedy 3D Minkowski shortening over $\{-1,0,1\}^3$ combinations while tracking the exact integer unimodular matrix $U \in GL(3,\mathbb{Z})$ and its exact integer inverse $U^{-1} = \det(U)\,\mathrm{adj}(U) \in GL(3,\mathbb{Z})$, setting $L_{\text{red}} = U L$ and $\mathbf{f}_i^{\text{red}} = (\mathbf{f}_i U^{-1}) \bmod 1$. In a Minkowski-reduced basis, the true periodic minimum-image distance for any fractional difference $\Delta\mathbf{f} \in [-0.5, 0.5)^3$ is guaranteed to occur among the 27 shifts $\{-1,0,1\}^3$.
2. **Integer-HNF translational primitive reduction:** Let $g_{\text{all}} = \gcd_s(c_s)$ be the greatest common divisor of species counts. If $g_{\text{all}} > 1$, by Lagrange's theorem any finite translation subgroup $G \le (\mathbb{R}/\mathbb{Z})^3$ acting freely on every species has order $m \mid g_{\text{all}}$ and consists of rational vectors $\mathbf{t} \in (\frac{1}{m}\mathbb{Z}/\mathbb{Z})^3$. Candidate translations from the rarest species (screened at $2.5\,\delta_{\text{prim}}$) are snapped to exact rationals $\mathbf{t} = \mathbf{p}/m$, verified under 27-shift minimum-image distance against all atoms within $\delta_{\text{prim}} = 0.01\text{ \AA}$, and checked for group closure mod $m$. Taking the exact $3\times 3$ upper-triangular integer Hermite Normal Form $H$ of $\begin{pmatrix} m I_3 \\ \{m \mathbf{t}\} \end{pmatrix}$ ($\det H = m^2$) defines $L_{\text{prim,raw}} = \frac{1}{m} H L_{\text{red}}$ (volume $V/m$) and Minkowski-reduced $L_{\text{prim}} = W L_{\text{prim,raw}}$ ($W \in GL(3,\mathbb{Z})$), such that $T = L_{\text{red}} L_{\text{prim}}^{-1} = (m H^{-1}) W^{-1} \in \mathbb{Z}^{3\times 3}$ is an **exact integer matrix** with $|\det T| = m$. Mapping $\mathbf{f}_i^{\text{prim}} = (\mathbf{f}_i^{\text{red}} T) \bmod 1$ eliminates origin-shift wrap errors even for slightly noisy DFT-relaxed supercells, and merging each $m$-element orbit via its circular (Fréchet) mean $\frac{1}{2\pi}\mathrm{atan2}(\sum \sin 2\pi \mathbf{f}, \sum \cos 2\pi \mathbf{f}) \bmod 1$ ensures permutation and shift invariance.
3. **Complete Euclidean-ball neighbor shells and $C^2$ smooth cutoffs:** Rather than truncating at a fixed neighbor count $k$ (which slices equidistant symmetry shells) or capping image replications, we build all lattice shifts satisfying $\|\mathbf{n} L_{\text{prim}}\| \le R_{\text{cut}} + \sum_{m=1}^3 \|\mathbf{a}_m\|$ and iteratively expand $R_{\text{cut}}$ (initialized at $\max(7.7,\; 3 R_{\max}+2.7,\; 8.2,\; 2.3 v_{\text{atom}}^{1/3}+1.5)\text{ \AA}$) until every atom has $\ge 12$ neighbors, its full $2.5 d_{i,\min}$ Hoppe shell, and its complete 12th reduced-distance shell strictly inside $R_{\text{cut}}$. All radial cutoffs use the $C^2$ quintic smoothstep complement $f_c(x; r_{\text{on}}, r_{\text{off}}) = 1 - (10 t^3 - 15 t^4 + 6 t^5)$ with $t = \mathrm{clip}((x - r_{\text{on}})/(r_{\text{off}} - r_{\text{on}}), 0, 1)$.

For each pair $(i, j)$ with Euclidean distance $d_{ij} = \|\mathbf{r}_{ij}\|$ and covalent-radius sum $r_{ij}^0 = R_i + R_j$ (Cordero et al. 2008), we define the reduced contact distance $\rho_{ij} = d_{ij} / r_{ij}^0$, the true minimum reduced contact distance $\rho_{i,\min} = \min_{j \neq i} \rho_{ij}$ (invariant under multi-species distance ties), and the smooth-cutoff Pauling/Brown bond order
$$w_{ij} \;=\; \exp\!\left(\mathrm{clip}\!\left(\frac{r_{ij}^0 - d_{ij}}{0.37},\, -15,\, 5\right)\right) f_c\!\big(d_{ij};\; 1.5 r_{ij}^0 + 1.5,\; 1.5 r_{ij}^0 + 2.5\big).$$
Each atom's Hoppe effective coordination number $\text{ECoN}_i$ is converged to $|\Delta l_{\text{av}}| < 10^{-12}$ over all neighbors with $d_{ij} \le 2.5 d_{i,\min}$ (where $\exp(1 - 2.5^6) < 10^{-100}$, avoiding finite-$k$ shell truncation).

### 2. Mechanism I: Symmetry-Replicated Assembly & Thermal-Scale Motif Entropy

For each primitive-cell atom $i \in \{1,\dots,N_{\text{prim}}\}$, let $\mathbf{d}_i = (d_{i,(1)} \le \dots \le d_{i,(12)})$ be its 12 shortest Euclidean neighbor distances, let $\mathbf{p}_i = (\rho_{i,(1)} \le \dots \le \rho_{i,(12)})$ be its 12 shortest reduced distances over the complete ball, and for each species $s$ present in the crystal let $\mathbf{d}_i^{(s)} \in \mathbb{R}^6$ be its 6 shortest distances to species-$s$ neighbors, continuously clamped and padded at the crystal-invariant radius $r_{\text{sym}} = \min(R_{\text{cut}} - 10^{-4},\; \max(8.0,\; \max_k d_{k,(12)} + 0.5))$. Because every coordinate of $\mathbf{d}_i$, $\mathbf{p}_i$, and $\mathbf{d}_i^{(s)}$ is an order statistic of single-species or all-species distances from a complete Euclidean sphere, all three fingerprints are continuous and free of cross-species tie-breaking or rounding discontinuities.

Within each element $z$, we define two undirected equivalence graphs:
- **Thermal motif graph $E_{\text{th}}$:** $(u, v) \in E_{\text{th}}$ iff $\|\mathbf{p}_{u,:8} - \mathbf{p}_{v,:8}\|_\infty \le \varepsilon_{\text{th}} = 0.08$ ($\approx 0.15\text{–}0.20\text{ \AA}$, typical melting-scale RMS displacement).
- **Fine symmetry graph $E_{\text{sym}}$:** $(u, v) \in E_{\text{sym}}$ iff $(u, v) \in E_{\text{th}}$ **and** $\|\mathbf{v}_u^{\text{sym}} - \mathbf{v}_v^{\text{sym}}\|_\infty \le \varepsilon_{\text{sym}} = 0.02\text{ \AA}$, where $\mathbf{v}_u^{\text{sym}} = [\mathbf{d}_u,\, \{\mathbf{d}_u^{(s)}\}_s]$.

Taking connected components yields $k_{\text{sym}}$ fine orbits of sizes $\{m_1,\dots,m_{k_{\text{sym}}}\}$ and $k_{\text{th}} \le k_{\text{sym}}$ thermal clusters of sizes $\{M_c\}$. Two mathematical identities follow directly:
- **Identity 1 (Shannon Chain Rule & Unclamped Thermal Coarsening):** With $p_j = m_j / N_{\text{prim}}$ and elemental mole fractions $f_s = N_s / N_{\text{prim}}$, Krivovichev's structural information $I_G$ (known) decomposes identically into stoichiometric entropy plus excess site splitting:
  $$I_G(\mathcal{C}) \;\equiv\; -\sum_{j=1}^{k_{\text{sym}}} p_j \log_2 p_j \;=\; \underbrace{-\sum_s f_s \log_2 f_s}_{H_{\text{stoich}}(\mathcal{C})} \;+\; \underbrace{\sum_s f_s \, H(\text{orbit} \mid Z = s)}_{I_{\text{split}}(\mathcal{C})}.$$
  Because $E_{\text{sym}} \subseteq E_{\text{th}}$ by construction, every fine orbit is a subset of a thermal cluster; by the data-processing inequality, $0 \le I_{\text{split}}^{\text{th}}(\mathcal{C}) \le I_{\text{split}}(\mathcal{C})$ holds identically without clamping. *(Role and empirical limitation of $I_{\text{split}}^{\text{th}}$: $I_{\text{split}}^{\text{th}}$ is **not** a term in $\Psi_{0,\text{core}}$, $\Psi_{0,\text{full}}$, $\Psi_{0,\text{loc}}$, or `Phys-6`; it enters only as a standalone entropy diagnostic and as one of 10 features in pairwise `Phys-10`. Empirically, $-I_{\text{split}}^{\text{th}}$ is nearly uninformative on its own—AUROC $= 0.5186$ across full MP and $0.5429$ across the 12 MP pure-phosphorus polymorphs, vanishing for $4/5$ theoretical and $6/7$ experimental pure-P structures—so it does not explain why Hittorf's violet phosphorus forms.)*
- **Identity 2 (Jensen Multiplicity Inequality):** Defining the mean primitive orbit multiplicity $\bar{m}(\mathcal{C}) \equiv N_{\text{prim}} / k_{\text{sym}} = \eta_{\text{prim}}^{-1} \ge 1$ (where $\eta_{\text{prim}} = k_{\text{sym}}/N_{\text{prim}}$ generalizes the distinct-site fraction of Law 7 / PSS in Song, Law & Cheng, Nov 2026), convexity of $x \mapsto x\ln x$ gives
  $$\mathbb{E}_i[\ln m_i] \;=\; \sum_{j=1}^{k_{\text{sym}}} \frac{m_j}{N_{\text{prim}}}\ln m_j \;=\; \ln N_{\text{prim}} - I_G \ln 2 \;\ge\; \ln\!\left(\frac{N_{\text{prim}}}{k_{\text{sym}}}\right) \;=\; \ln \bar{m}(\mathcal{C}) \;\ge\; 0,$$
  with equality iff all orbits have equal multiplicity.

### 3. Mechanism II: Order–Disorder Configurational Collapse ($\Phi_{\text{dis}}^{\max}$, $d_{\text{cage}}$, $\Delta_{\text{shell}}$)

*(New structural invariants absent from PRIS/PSS and Krivovichev $I_G$.)*

In an ordered multi-component crystal with distinct species $A \neq B$ at mole fractions $x_A, x_B > 0$ (relative fractions $f_A = x_A/(x_A+x_B)$, $f_B = 1 - f_A$), randomizing $A$ and $B$ onto a shared disordered sublattice yields per-sublattice-atom ideal mixing entropy $h_2(f_A) = -(f_A\ln f_A + f_B\ln f_B) \in (0, \ln 2]$. In a mean-field antisite model, the ordering enthalpy $\Delta E_{\text{ord}}(A,B)$ becomes small whenever $A$ and $B$ occupy geometrically nearly indistinguishable local coordination cages **and** are chemically interchangeable in the Hume–Rothery sense (small covalent radius mismatch and electronegativity difference).

We quantify cross-species geometric cage separation from the 8-neighbor raw PDD $L_1$ distance and Hoppe ECoN difference:
$$d_{\text{cage}}(A,B) \;=\; \min_{i \in A,\, j \in B} \frac{1}{8}\sum_{k=1}^8 \big|d_{i,(k)} - d_{j,(k)}\big|, \qquad d_{\text{ECoN}}(A,B) \;=\; \min_{i \in A,\, j \in B} \big|\text{ECoN}_i - \text{ECoN}_j\big|,$$
$$d_{\text{cage}}(\mathcal{C}) \;=\; \min\!\Big(1.5,\; \min_{A \neq B} d_{\text{cage}}(A,B)\Big)$$
(setting $d_{\text{cage}} = 1.5$ for single-element phases where binary antisite mixing cannot occur). With natural physical scales $\sigma_g = 0.25\text{ \AA}$, $\sigma_c = 2.0$, $\sigma_r = 0.15$ (Hume–Rothery 15% size-factor limit, relative to $\bar{R}_{AB} = \frac{1}{2}(R_A + R_B)$), and $\sigma_\chi = 0.40$ (Pauling scale), we define
$$s_{\text{geom}}(A,B) = \exp\!\left(-\frac{d_{\text{cage}}(A,B)^2}{\sigma_g^2} - \frac{d_{\text{ECoN}}(A,B)^2}{\sigma_c^2}\right), \qquad s_{\text{HR}}(A,B) = \exp\!\left(-\frac{(R_A - R_B)^2}{(\sigma_r \bar{R}_{AB})^2} - \frac{(\chi_A - \chi_B)^2}{\sigma_\chi^2}\right),$$
$$\Phi_{\text{dis}}^{\max}(\mathcal{C}) \;=\; \max_{A \neq B}\big[h_2(f_A)\, s_{\text{geom}}(A,B)\, s_{\text{HR}}(A,B)\big] \;\in\; [0, \ln 2].$$
The factor of $2$ in $-2\Phi_{\text{dis}}^{\max}$ places $\Phi_{\text{dis}}^{\max}$ on the $\mathcal{O}(1)$ scale of $\ln\bar{m}$. We also define the dimensionless coordination-shell gap from the first 12 sorted distances,
$$\Delta_{\text{shell}}(\mathcal{C}) \;=\; \mathrm{clip}\!\left(\frac{1}{N_{\text{prim}}}\sum_{i=1}^{N_{\text{prim}}} \max_{1 \le k < 12}\frac{d_{i,(k+1)} - d_{i,(k)}}{\max(d_{i,(k)}, 0.1)},\; 0,\; 2\right).$$

### 4. Mechanism III: 3D Einstein Cage Rigidity, Reciprocal-Sphere Broken-Bond Wulff Estimator, and CNT Sign Flip

#### (a) 3D Einstein Cage-Stiffness Tensor $\lambda_{\min}$ & Contact Strain $\sigma_{\text{strain}}$
In a central-force harmonic model with bond stiffness $w_{ij}$ along unit vector $\hat{\mathbf{u}}_{ij} = \mathbf{r}_{ij}/d_{ij}$, the local $3\times 3$ Einstein restoring-force tensor on atom $i$ is positive semi-definite:
$$K_i \;=\; \sum_{j \in \mathcal{N}(i)} w_{ij}\, \hat{\mathbf{u}}_{ij} \hat{\mathbf{u}}_{ij}^T, \qquad \mathrm{Tr}(K_i) \;=\; \sum_{j \in \mathcal{N}(i)} w_{ij} \quad\text{(identity)}.$$
Its eigenvalues $0 \le \lambda_{i,1} \le \lambda_{i,2} \le \lambda_{i,3}$ (floored at $10^{-8}$) are $O(3)$-invariant, and $\lambda_{\min}(\mathcal{C}) \equiv \min_i \lambda_{i,1}$ measures resistance to the softest local floppy/rattling mode (floored at $10^{-3}$ inside $\ln\lambda_{\min}$). Contact-length mismatch relative to covalent sums is measured by $c_{\text{strain}}(\mathcal{C}) = \frac{1}{N_{\text{prim}}}\sum_{i=1}^{N_{\text{prim}}}(\rho_{i,\min} - 1)^2$ and $\sigma_{\text{strain}}(\mathcal{C}) = \ln(1 + c_{\text{strain}}(\mathcal{C})/0.05)$.

#### (b) Zero-DFT Reciprocal-Sphere Broken-Bond Wulff Estimator $\hat{\gamma}_W$
*(New zero-DFT structural estimator.)*

Each directed bond $e = (i \to j + \mathbf{n})$ receives a $C^2$-smooth finite-support cleavage energy weight incorporating Pauling's electronegativity ionicity boost:
$$e_{ij} \;=\; w_{ij}\, f_c\!\big(d_{ij};\; 1.25 r_{ij}^0 + 0.25,\; 1.55 r_{ij}^0 + 0.50\big)\,\big(1 + 0.5(\chi_i - \chi_j)^2\big).$$
Let $B = (L_{\text{prim}}^{-1})^T$ be the reciprocal basis ($B L_{\text{prim}}^T = I$). Because $\mathbf{G}_{\mathbf{h}} \cdot \mathbf{a}_m = h_m$, every primitive reciprocal lattice vector ($\gcd(|h|,|k|,|l|) = 1$, canonical half-space) inside a Euclidean sphere $\|\mathbf{G}_{\mathbf{h}}\| \le G_{\max}$ satisfies the Cauchy–Schwarz integer bound $|h_m| \le \lfloor G_{\max} \|\mathbf{a}_m\| \rfloor$. Let $G_{(13)}$ be the 13th smallest primitive reciprocal norm (a continuous $O(3)\times GL(3,\mathbb{Z})$ invariant). We enumerate **all** primitive half-space directions inside $\|\mathbf{G}_{\mathbf{h}}\| \le 1.25\,G_{(13)}$ and assign each direction the smooth radial weight $w(\mathbf{h}) = f_c(\|\mathbf{G}_{\mathbf{h}}\|;\; 0.95 G_{(13)},\; 1.25 G_{(13)})$.

For each direction $\mathbf{h}$ (planar area $A_{\mathbf{h}} = V_{\text{prim}} \|\mathbf{G}_{\mathbf{h}}\|$), the cut count of a plane $\mathbf{f}\cdot\mathbf{h} \equiv t \pmod 1$ is piecewise constant between consecutive atomic plane projections $p_m = (\mathbf{f}_m\cdot\mathbf{h}) \bmod 1$ on $S^1 = \mathbb{R}/\mathbb{Z}$. Evaluating at the exact midpoint $t_k$ of every non-degenerate inter-atomic circular gap ($> 10^{-7}$, including the wrap-around gap) eliminates origin-shift boundary artifacts:
$$\hat{\gamma}(\mathbf{h}) \;=\; \min_{t_k} \frac{1}{4 A_{\mathbf{h}}} \sum_{\text{directed bonds } e} e_e\,\big(\lfloor b_e - t_k\rfloor - \lfloor a_e - t_k\rfloor\big),$$
where $a_e = \min(\mathbf{f}_i\cdot\mathbf{h},\, (\mathbf{f}_j+\mathbf{n})\cdot\mathbf{h})$, $b_e = \max(\mathbf{f}_i\cdot\mathbf{h},\, (\mathbf{f}_j+\mathbf{n})\cdot\mathbf{h})$, and the factor $1/4$ accounts for undirected bond double-counting ($1/2$) and creation of two cleaved surfaces ($1/2$). Setting $\hat{\gamma}_{\text{safe}}(\mathbf{h}) = \max(\hat{\gamma}(\mathbf{h}), 10^{-4})$ yields the minimum cleavage energy and smooth Wulff inverse-energy-weighted surface estimator:
$$\hat{\gamma}_{\min} = \min_{\mathbf{h}} \hat{\gamma}(\mathbf{h}), \qquad \hat{\gamma}_W = \frac{\sum_{\mathbf{h}} w(\mathbf{h})\, \hat{\gamma}_{\text{safe}}(\mathbf{h})^{-2}}{\sum_{\mathbf{h}} w(\mathbf{h})\, \hat{\gamma}_{\text{safe}}(\mathbf{h})^{-3}}.$$

#### (c) CNT Crossover Sign Flip & Cube-Root Rigidity–Cleavage Ratio $\mathcal{R}_{\text{CNT}}$
In Classical Nucleation Theory (Sun et al. 2016; Zeng et al. 2024), the homogeneous nucleation barrier for a phase $\alpha$ with bulk metastability $E_{\text{hull}}(\alpha) \ge 0$, atomic density $n_\alpha = v_{\text{atom}}^{-1}$, and surface energy $\gamma_\alpha$ under supersaturation $\Delta\mu > E_{\text{hull}}(\alpha)$ is $\Delta G^*(\alpha) = \frac{16\pi}{3}\gamma_\alpha^3 / [n_\alpha^2 (\Delta\mu - E_{\text{hull}}(\alpha))^2]$. Consequently:
1. **Navrotsky–Zeng sign flip:** Unconditionally, $\gamma_\alpha$ tracks bulk cohesive bond density; conditioned on $E_{\text{hull}}$, out-nucleating a ground state $\beta$ requires $\frac{\gamma_\alpha / n_\alpha^{2/3}}{\gamma_\beta / n_\beta^{2/3}} < (1 - E_{\text{hull}}(\alpha)/\Delta\mu)^{2/3} < 1$, inverting the sign of $\hat{\gamma}_W$ so that lower $\hat{\gamma}_W$ favors experimental realization.
2. **Cube-root rigidity–cleavage ratio:** Because $\lambda_{\min}$ and $\hat{\gamma}_W$ both scale with overall bond strength while $\gamma$ enters $\Delta G^*$ cubed, $\mathcal{R}_{\text{CNT}}(\mathcal{C}) = \frac{1}{3}\ln\max(\lambda_{\min}, 10^{-3}) - \ln(1 + \hat{\gamma}_W / \gamma_0)$ cancels bond-density chemistry confounds while rewarding stiff 3D internal cages with low-energy cleavage facets.

### 5. Oxidation-State-Free Charge-Neutral Wolf Madelung Potential (For Within-Composition `Phys-10`)

Defining zero-mean electronegativity proxy charges $q_i = \bar{\chi} - \chi_i$ ($\bar{\chi} = \frac{1}{N_{\text{prim}}}\sum_i \chi_i$) satisfies cell charge neutrality $\sum_i q_i = 0$ identically for every composition. The shifted-potential Wolf sum (Wolf et al. 1999; $\alpha = 0.25\text{ \AA}^{-1}$, $R_c = 7.5\text{ \AA}$, continuously vanishing at $R_c$), normalized by $14.399645\, q_{\text{rms}}^2 / (2\bar{R}_{\text{cell}})$, yields the dimensionless electrostatic stabilization ratio $E_{\text{Mad}}^{\text{norm}}$ (0 for elements). It is excluded from cross-chemistry $\Psi_0$ to avoid intermetallic-vs-oxide confounding and included in within-composition `Phys-10`, where stoichiometry and $q_{\text{rms}}$ are fixed.

## Verification

All invariance checks, analytical identities, live raw-geometry audits, pure-phosphorus checks, and empirical benchmarks are reproduced completely offline by [verify.py](verify.py) (Python 3 stdlib + `numpy` + `scipy` only, zero network, using [crystal_physics.py](crystal_physics.py) and the $16.6\text{ MB}$ CC-BY-4.0 data bundle in `data/`).

Running `python3 -I -W error verify.py` (tested CWD-independently from `/tmp`) completes with zero warnings in **85.3 s** and exits with code **0**. Verbatim output:

```text
====================================================================================================
PC-001112 OFFLINE VERIFICATION SUITE (stdlib + numpy + scipy ONLY, ZERO network)
====================================================================================================

[SUITE 1] E(3), GL(3,Z), Supercell & Permutation Invariance + Analytical Identities
  Max abs error across all 38 invariants on GdPt2Ge (Pnma, N=16):
    rot=3.20e-14 | refl=4.62e-14 | trans=1.42e-14 | GL(3,Z)=2.84e-14 | 2x1x1=1.42e-14 | non-diag sup=2.84e-14 | perm=7.11e-15
  150-crystal invariance audit (all 18 stored features & Psi0_core/full/loc, 9.4s):
    rot   : >1e-9 count =   0/150 (0.0%) | max|d_feat| = 2.84e-14 | max|d_Psi0| = 7.55e-15
    tr    : >1e-9 count =   0/150 (0.0%) | max|d_feat| = 7.55e-15 | max|d_Psi0| = 6.22e-15
    skew  : >1e-9 count =   0/150 (0.0%) | max|d_feat| = 2.49e-14 | max|d_Psi0| = 6.88e-15
    sup211: >1e-9 count =   0/150 (0.0%) | max|d_feat| = 2.84e-14 | max|d_Psi0| = 5.33e-15
  Analytical identities across N=130418 crystals:
    Shannon chain rule max|I_G - (H_stoich + I_split)| = 8.88e-16
    Thermal coarsening max(I_split_th - I_split)       = 0.00e+00 (<= 0, unclamped)
    Jensen multiplicity max(ln(m_bar) - E[ln m_i])     = 3.55e-15 (<= 0)
    3D Einstein trace max|Tr(K_i) - sum w_ij|          = 1.07e-14
    Wolf Madelung exact charge neutrality |sum q_i|    = 2.66e-15

[SUITE 2] Live Raw-Geometry Extraction Audit (500 MP Crystals vs 130,418-Row Table)
  500/500 raw MP crystals extracted live in 5.8s; max|live - table| = 0.00e+00 (>1e-11: 0/500)

[SUITE 3] Live Raw-Geometry Mechanistic Validation (DFT Wulff Slabs, LiTiOPO4) & Pure-P Audit
  MP DFT Wulff surface energy (N=127 live): Spearman rho = 0.8894 (p = 2.51e-44), Pearson r = 0.7381
  mp-568348  (Hittorf violet P (84 atoms, P2/c, exp)      ): Np=84 I_G=4.39 I_th=0.00 mbar= 4.0 gm=0.0007 gw=0.0007
  mp-1198724 (Triclinic fibrous red P (42 atoms, P-1, exp)): Np=42 I_G=4.39 I_th=0.00 mbar= 2.0 gm=0.0000 gw=0.0001
  mp-157     (Black phosphorus (4 atoms, Cmce, exp)       ): Np= 4 I_G=0.00 I_th=0.00 mbar= 4.0 gm=0.0000 gw=0.0001
  mp-1094075 (Hypothetical P (10 atoms, Pm, theo)         ): Np=10 I_G=2.52 I_th=2.12 mbar= 1.7 gm=0.0000 gw=0.0001
  mp-6668    (o-LiTiOPO4 ground state (Pnma, exp)         ): Np=32 I_G=2.75 I_th=1.20 mbar= 4.6 gm=0.2381 gw=0.3055
  mp-559441  (t-LiTiOPO4 metastable (P-1, +13.4 meV, exp) ): Np=32 I_G=4.00 I_th=1.95 mbar= 2.0 gm=0.1992 gw=0.2959
  Zeng et al. (2024) LiTiOPO4 ratio gamma_min(t)/gamma_min(o) = 0.8366 (DFT: 44.85/58.65 = 0.7647)

  Pure-phosphorus polymorph audit (N=12 MP pure-P: 7 exp, 5 theo; Hittorf paradox NOT resolved):
    I_split_th == 0 (not a term in Psi0): 6/7 exp and 4/5 theo (pure-P AUROC(-I_split_th)=0.5429; full-MP=0.5186, zeros 42.3% exp / 38.8% theo)
    Pure-P AUROC (N=12): -E_hull=0.6000 | Psi0_core=0.6857 | Psi0_full=0.6286 | Psi0_loc=0.6857 | Psi0_core+Eh=0.6857 | Psi0_full+Eh=0.6857
    Hittorf violet P (mp-568348) rank/12: Psi0_core=#3 (+2.592), Psi0_full=#3 (+3.013), Psi0_loc=#5 (+1.627) -- behind theo SG53 Pmna (#2 +2.667 / #2 +3.116 / #3 +1.730);
      ranks #1 on Psi0_core+Eh (+2.592) & #1 on Psi0_full+Eh (+3.013) ONLY because MP PBE assigns Ehull=0.0000.
    Rk Type  SG Np  Ehull  I_G I_th mbar    g_w   PsiC   PsiF   PsiL PsiF+E  Note
     1 EXP   64  4 0.0202 0.00 0.00  4.0 0.0001 +2.689 +3.138 +1.752 +2.546  mp-157
     2 THEO  53  4 0.0540 0.00 0.00  4.0 0.0001 +2.667 +3.116 +1.730 +1.966  theo-SG53 (Pmna)
     3 EXP   13 84 0.0000 4.39 0.00  4.0 0.0007 +2.592 +3.013 +1.627 +3.013  mp-568348
     4 EXP   12  8 0.1546 1.50 1.50  2.7 0.0001 +2.220 +2.905 +1.924 +0.933  ICSD=154318
     5 EXP    2 42 0.0022 4.39 0.00  2.0 0.0001 +1.969 +2.382 +1.689 +2.298  mp-1198724
     6 EXP  166  2 0.1126 0.00 0.00  2.0 0.0350 +1.816 +1.948 +1.255 +0.242  ICSD=53301
     7 THEO  74  2 0.0935 0.00 0.00  2.0 0.0375 +1.777 +1.938 +1.245 +0.382  idx=76926
     8 THEO   6 10 0.0864 2.52 2.12  1.7 0.0001 +1.706 +2.114 +1.603 +0.620  mp-1094075
     9 EXP  221  1 0.1888 0.00 0.00  1.0 0.0523 +1.087 +1.188 +1.188 -0.958  ICSD=98121
    10 THEO  64  4 0.8730 0.00 0.00  4.0 0.0001 +0.583 +1.625 +0.239 -1.956  idx=129564
    11 EXP  129  4 3.5190 1.00 0.00  2.0 0.0000 -0.109 -3.739 -4.432 -8.693  ICSD=29124
    12 THEO 225  1 3.5178 0.00 0.00  1.0 0.0000 -0.803 -4.753 -4.753 -9.707  idx=119034

[SUITE 4] Full Audited Materials Project (N=130,418 valid / 135,193 total; 4,756 corrupt excluded)
  Criterion                          | All    CleanC W-CS   (ne,N) W-SG   (ne,SG) | OnHul  Gray   Abv.1 
  ----------------------------------------------------------------------------------------------------------------
  -E_hull (DFT baseline)             | 0.7484 0.7623 0.7075 0.7496 0.7048 0.7099  | 0.5000 0.6834 0.4624
  ln|P| (point-group order)          | 0.6185 0.6381 0.6422 0.6331 0.5000 0.5000  | 0.4681 0.6495 0.5623
  ln(m_bar) = -ln(eta_prim) [0-fit]  | 0.7216 0.7462 0.6534 0.7219 0.5464 0.5674  | 0.6346 0.7311 0.7373
  PRIS-2 (v_atom, eta_site) [CV]     | 0.7283 0.7546 0.6398 0.7114 0.5659 0.5789  | 0.6374 0.7412 0.7343
  PRIS-2 + E_hull [CV]               | 0.7961 0.8189 0.7300 0.7999 0.6840 0.7099  | 0.6371 0.7807 0.6760
  Trivial-5 (sg,ns,ne,v,IG) [CV]     | 0.7210 0.7455 0.6529 0.6904 0.5279 0.5571  | 0.6498 0.7285 0.6845
  Trivial-5 + E_hull [CV]            | 0.7909 0.8115 0.7291 0.7806 0.6971 0.7123  | 0.6520 0.7712 0.6204
  Psi0_loc (NO m_bar, 0-fit)         | 0.6727 0.6845 0.5602 0.6460 0.6444 0.6311  | 0.6495 0.6839 0.6410
  Psi0_core (4-mech, 0-fit)          | 0.7546 0.7781 0.6500 0.7342 0.6351 0.6361  | 0.6878 0.7669 0.7390
  Psi0_full (6-term, 0-fit)          | 0.7530 0.7753 0.6481 0.7269 0.6467 0.6405  | 0.6874 0.7654 0.7423
  Psi0_core + E_hull [0-fit]         | 0.8101 0.8306 0.7348 0.8005 0.7276 0.7354  | 0.6878 0.8025 0.6632
  Psi0_full + E_hull [0-fit]         | 0.8111 0.8312 0.7297 0.7994 0.7343 0.7377  | 0.6874 0.8012 0.6726
  Local-6 (NO m_bar, struct CV)      | 0.7119 0.7307 0.6173 0.6893 0.6407 0.6416  | 0.6692 0.7164 0.6403
  Local-6 + E_hull (NO m_bar, CV)    | 0.7949 0.8133 0.7184 0.7783 0.7415 0.7389  | 0.6592 0.7677 0.6526
  Phys-6 (struct ONLY, CV)           | 0.7680 0.7946 0.6638 0.7527 0.6338 0.6409  | 0.6843 0.7751 0.7512
  Phys-6 + E_hull (CV)               | 0.8199 0.8429 0.7369 0.8091 0.7379 0.7413  | 0.6813 0.8075 0.7277

  Chemistry-class AUROC (0=Intermetallics, 1=Oxides/Halides, 2=Chalc/Pnict/Carb/Sil):
    -E_hull                  | Metal=0.7624  OxHal=0.6909  ChPn=0.7855
    Psi0_core (0-fit)        | Metal=0.7632  OxHal=0.7650  ChPn=0.6652
    Psi0_full (0-fit)        | Metal=0.7730  OxHal=0.7671  ChPn=0.6630
    Psi0_full+Eh (0-fit)     | Metal=0.8446  OxHal=0.7804  ChPn=0.8007
    Phys-6+Eh (CV)           | Metal=0.8521  OxHal=0.8034  ChPn=0.8068
  CNT sign flip: -log_gamma_w AUROC on Eh>0.10 = 0.6295 (vs -E_hull 0.4624);
    Standardized Phys-6+Eh weights (All / Gray): log_m_bar=+0.562/+0.653, phi_dis_max=-0.449/-0.495, cage_dist=+0.184/+0.186, log_lam_min=+0.416/+0.347, log_gamma_w=-0.394/-0.346, shell_gap=+0.152/+0.034, neg_log_eh=+0.856/+0.577

  Head-to-head vs Published PU-CGCNN CLscore (overlap N=98453):
    -E_hull (DFT baseline)                   | All=0.7348 Gray=0.6775 PolyF(A)=70.74% PolyF(C)=71.24%
    Published PU-CGCNN CLscore (in-sample!)  | All=0.9342 Gray=0.9326 PolyF(A)=65.44% PolyF(C)=66.69%
    PRIS-2 (v_atom, eta_site) [CV]           | All=0.7041 Gray=0.7333 PolyF(A)=59.05% PolyF(C)=59.21%
    Psi0_core (0-fit struct ONLY)            | All=0.7407 Gray=0.7651 PolyF(A)=62.96% PolyF(C)=64.23%
    Psi0_core + E_hull (0-fit)               | All=0.7965 Gray=0.7997 PolyF(A)=72.39% PolyF(C)=73.35%
    Phys-6 + E_hull (CV)                     | All=0.8018 Gray=0.8011 PolyF(A)=71.75% PolyF(C)=72.64%

  Leave-One-Element-Out (LOEO) CV across 80 periodic-table elements:
    -E_hull                  | mean=0.7400 med=0.7436 min=0.5768 beats -E_hull=0/80
    Psi0_core (0-fit)        | mean=0.7545 med=0.7567 min=0.6320 beats -E_hull=47/80
    Psi0_full (0-fit)        | mean=0.7564 med=0.7616 min=0.6525 beats -E_hull=47/80
    Psi0_core+Eh (0-fit)     | mean=0.8078 med=0.8141 min=0.6499 beats -E_hull=80/80
    Psi0_full+Eh (0-fit)     | mean=0.8094 med=0.8131 min=0.6607 beats -E_hull=80/80
    Trivial-5 (LOEO)         | mean=0.7091 med=0.7141 min=0.4851 beats -E_hull=21/80
    Phys-6 (LOEO)            | mean=0.7641 med=0.7681 min=0.5747 beats -E_hull=53/80
    Phys-6+Eh (LOEO)         | mean=0.8157 med=0.8191 min=0.6435 beats -E_hull=79/80

[SUITE 5] Retrospective Chronological ICSD Deposition-Order Gray-Zone Holdout (0 < E_hull <= 0.10 eV/atom)
  ICSD block audit: [1..450k] N=30403, med_APF=0.549 | [600k..700k Pauling File] N=5221, med_APF=0.789

  --- Chronological Clean (ICSD < 450,000) ---
    q=0.6 (ICSD<=107856, hidden=4181/48563): -Eh=0.6839 | Triv5=0.6146 | PRIS2+Eh=0.7944 | Psi0_full=0.7663 | Psi0_full+Eh=0.8047 | Phys6+Eh=0.8067 (AUPRC 0.2551 vs 0.1623, P@500 0.328 vs 0.218)
    q=0.7 (ICSD<=174121, hidden=3136/47518): -Eh=0.6959 | Triv5=0.6127 | PRIS2+Eh=0.8091 | Psi0_full=0.7691 | Psi0_full+Eh=0.8121 | Phys6+Eh=0.8173 (AUPRC 0.2089 vs 0.1327, P@500 0.252 vs 0.172)
    q=0.8 (ICSD<=247138, hidden=2091/46473): -Eh=0.7024 | Triv5=0.6293 | PRIS2+Eh=0.8199 | Psi0_full=0.7812 | Psi0_full+Eh=0.8230 | Phys6+Eh=0.8317 (AUPRC 0.1616 vs 0.0984, P@500 0.180 vs 0.136)
    q=0.9 (ICSD<=410899, hidden=1046/45428): -Eh=0.7190 | Triv5=0.6890 | PRIS2+Eh=0.8335 | Psi0_full=0.7901 | Psi0_full+Eh=0.8356 | Phys6+Eh=0.8500 (AUPRC 0.1026 vs 0.0557, P@500 0.126 vs 0.076)

  --- Aydin Exact (All ICSD) ---
    q=0.6 (ICSD<=183004, hidden=4957/49339): -Eh=0.6822 | Triv5=0.7065 | PRIS2+Eh=0.8063 | Psi0_full=0.7814 | Psi0_full+Eh=0.8164 | Phys6+Eh=0.8132 (AUPRC 0.2938 vs 0.1799, P@500 0.348 vs 0.218)
    q=0.7 (ICSD<=260017, hidden=3718/48100): -Eh=0.6830 | Triv5=0.7466 | PRIS2+Eh=0.8106 | Psi0_full=0.7911 | Psi0_full+Eh=0.8234 | Phys6+Eh=0.8103 (AUPRC 0.2392 vs 0.1416, P@500 0.288 vs 0.176)
    q=0.8 (ICSD<=420614, hidden=2479/46861): -Eh=0.6712 | Triv5=0.7901 | PRIS2+Eh=0.8061 | Psi0_full=0.7951 | Psi0_full+Eh=0.8225 | Phys6+Eh=0.7814 (AUPRC 0.1521 vs 0.0913, P@500 0.180 vs 0.098)
    q=0.9 (ICSD<=619360, hidden=1240/45622): -Eh=0.6658 | Triv5=0.8161 | PRIS2+Eh=0.8036 | Psi0_full=0.8011 | Psi0_full+Eh=0.8240 | Phys6+Eh=0.7805 (AUPRC 0.0887 vs 0.0451, P@500 0.130 vs 0.044)

[SUITE 6] Formula-Balanced Same-Composition Polymorph Pairs (5-Fold Chemsys CV)

  --- Label A (all exp vs theo): 22350 pairs across 3812 unique compositions ---
    -E_hull (DFT baseline)           | Form=71.42%  Pair=72.70%  Top20F=80.00%  |dE|<=50=63.52%
    PRIS-2 (v_atom, eta_site) [CV]   | Form=69.35%  Pair=62.11%  Top20F=86.87%  |dE|<=50=65.62%
    Psi0_core (0-fit struct ONLY)    | Form=63.29%  Pair=58.19%  Top20F=81.35%  |dE|<=50=60.77%
    Psi0_core + E_hull (0-fit)       | Form=73.87%  Pair=69.05%  Top20F=91.71%  |dE|<=50=66.22%
    Phys-10 (struct ONLY, pair CV)   | Form=71.29%  Pair=63.85%  Top20F=91.06%  |dE|<=50=65.23%
    Phys-10 + E_hull (pair CV)       | Form=75.33%  Pair=70.02%  Top20F=92.27%  |dE|<=50=67.13%
      Bootstrap Psi0_core+Eh (0-fit) vs -E_hull : d=+2.45 pp [+1.29, +3.57] z=+4.1 p=3.80e-05
      Bootstrap Phys-10+Eh vs -E_hull           : d=+3.90 pp [+2.73, +5.07] z=+6.5 p=6.68e-11
      Bootstrap Phys-10 (struct) vs PRIS-2      : d=+1.95 pp [+0.94, +2.92] z=+3.7 p=1.97e-04

  --- Clean Label C (exp&id vs theo&noid): 17502 pairs across 3350 unique compositions ---
    -E_hull (DFT baseline)           | Form=72.09%  Pair=72.90%  Top20F=78.88%  |dE|<=50=64.45%
    PRIS-2 (v_atom, eta_site) [CV]   | Form=72.07%  Pair=67.94%  Top20F=88.62%  |dE|<=50=67.90%
    Psi0_core (0-fit struct ONLY)    | Form=65.02%  Pair=61.06%  Top20F=82.26%  |dE|<=50=62.47%
    Psi0_core + E_hull (0-fit)       | Form=75.04%  Pair=69.81%  Top20F=92.50%  |dE|<=50=67.53%
    Phys-10 (struct ONLY, pair CV)   | Form=73.05%  Pair=67.46%  Top20F=91.40%  |dE|<=50=66.94%
    Phys-10 + E_hull (pair CV)       | Form=76.54%  Pair=71.60%  Top20F=93.67%  |dE|<=50=68.31%
      Bootstrap Psi0_core+Eh (0-fit) vs -E_hull : d=+2.94 pp [+1.67, +4.14] z=+4.8 p=1.91e-06
      Bootstrap Phys-10+Eh vs -E_hull           : d=+4.44 pp [+3.20, +5.69] z=+6.8 p=1.08e-11
      Bootstrap Phys-10 (struct) vs PRIS-2      : d=+0.99 pp [-0.08, +2.01] z=+1.8 p=6.52e-02

[SUITE 7] Live Raw-Geometry Retrospective Transfer on Hamlin et al. (Nov 2026, 34 Lab Tests; no Hamlin fit, not blind)
  Criterion (no Hamlin fit, tie-avg P@8)     | All34   p(All)   | vsDisord p(Dis)   | P@8   
  --------------------------------------------------------------------------------------------
  -E_hull_clipped (0 K MP standard)          | 0.5769  1.30e-01 | 0.5500   2.17e-01 | 0.267
  -hull_rest_meV (DFT hull depth)            | 0.8221  2.57e-03 | 0.8750   3.11e-03 | 0.500
  MP-trained Trivial-5 (sg,ns,ne,v,IG)       | 0.4904  5.40e-01 | 0.4375   6.83e-01 | 0.125
  MP-trained PRIS-2 (v_atom, eta_site)       | 0.4423  6.91e-01 | 0.4000   7.70e-01 | 0.125
  MP-trained Phys-6 (struct ONLY)            | 0.6346  1.35e-01 | 0.7625   3.38e-02 | 0.375
  MP-trained Local-6 (NO m_bar)              | 0.7212  3.19e-02 | 0.8625   4.27e-03 | 0.500
  Psi0_core (0-fit struct ONLY)              | 0.5962  2.18e-01 | 0.6750   1.18e-01 | 0.250
  Psi0_full (0-fit struct ONLY)              | 0.6827  6.49e-02 | 0.7250   6.10e-02 | 0.375
  Psi0_loc (0-fit, NO m_bar)                 | 0.7163  3.51e-02 | 0.8250   1.03e-02 | 0.375
  DFT hull_depth/25meV + Psi0_full (0-fit)   | 0.8413  1.39e-03 | 0.9000   1.53e-03 | 0.625
  DFT hull_depth/25meV + Psi0_loc (0-fit)    | 0.8510  9.95e-04 | 0.9250   6.86e-04 | 0.500
  [Diag] Order-Disorder (-2*Phi+dc+sh)       | 0.7019  4.62e-02 | 0.8750   3.11e-03 | 0.375
  [Diag] shell_gap alone (0-fit)             | 0.8606  7.03e-04 | 0.9875   4.57e-05 | 0.500
  [Diag] DFT hull_depth/25 + Order-Dis       | 0.8846  2.72e-04 | 0.9500   2.74e-04 | 0.625
  Paired bootstrap (DFT hull_depth/25 + Psi0_full - hull_depth, N=34): d=+0.0192 95% CI [-0.0433, +0.0913]
  Paired bootstrap (DFT hull_depth/25 + Psi0_loc - hull_depth, N=34): d=+0.0288 95% CI [-0.0240, +0.0962]

  Live 3/3 DFT-discrepant laboratory polymorph battles in Hamlin et al. (2026):
    GdPt2Ge  (Pnma (#62) exp vs Cmcm (#63) OQMD             ): Psi0 exp=+0.528 vs GS=-0.251 (d=+0.779; gw 0.3626 vs 0.3754)
    YCoSi    (Pnma (#62, +31.3 meV) exp vs P4/nmm (#129) DFT GS): Psi0 exp=-0.215 vs GS=-0.354 (d=+0.139; gw 0.4726 vs 0.3425)
    YCoSi3   (Cmmm (#65, +7.5 meV) exp vs I4mm (#107) DFT GS): Psi0 exp=+0.455 vs GS=-0.708 (d=+1.163; gw 0.0630 vs 0.2671)

[SUITE 8] Exact Chemsys-Clustered Bootstrap 95% CIs (B=500) & Paired Significance
  Full MP: Psi0_core (0-fit) vs -E_hull              | 0.7546 vs 0.7484 | d=+0.0062 [-0.0043, +0.0170] z=+1.2 p=2.48e-01
  Full MP: Psi0_full (0-fit) vs -E_hull              | 0.7530 vs 0.7484 | d=+0.0046 [-0.0058, +0.0148] z=+0.9 p=3.69e-01
  Full MP: Psi0_core+Eh (0-fit) vs -E_hull           | 0.8101 vs 0.7484 | d=+0.0617 [+0.0573, +0.0662] z=+27.6 p=5.63e-168
  Full MP: Psi0_full+Eh (0-fit) vs -E_hull           | 0.8111 vs 0.7484 | d=+0.0627 [+0.0582, +0.0671] z=+28.2 p=2.26e-174
  Full MP: Phys-6 (CV) vs -E_hull                    | 0.7680 vs 0.7484 | d=+0.0196 [+0.0112, +0.0291] z=+4.3 p=1.74e-05
  Full MP: Phys-6+Eh (CV) vs -E_hull                 | 0.8199 vs 0.7484 | d=+0.0715 [+0.0663, +0.0769] z=+27.1 p=1.49e-161
  Full MP: Phys-6+Eh (CV) vs Trivial-5+Eh            | 0.8199 vs 0.7909 | d=+0.0289 [+0.0261, +0.0316] z=+20.6 p=2.11e-94
  Full MP: Phys-6+Eh (CV) vs PRIS-2+Eh               | 0.8199 vs 0.7961 | d=+0.0238 [+0.0215, +0.0261] z=+19.9 p=2.49e-88
  On-Hull: Psi0_core (0-fit) vs -E_hull              | 0.6878 vs 0.5000 | d=+0.1878 [+0.1804, +0.1952] z=+50.8 p=0.00e+00
  Gray Zone: Psi0_core (0-fit) vs -E_hull            | 0.7669 vs 0.6834 | d=+0.0835 [+0.0720, +0.0968] z=+12.9 p=4.16e-38
  Gray Zone: Psi0_full (0-fit) vs -E_hull            | 0.7654 vs 0.6834 | d=+0.0820 [+0.0702, +0.0959] z=+12.5 p=6.61e-36
  Gray Zone: Psi0_full+Eh (0-fit) vs -E_hull         | 0.8012 vs 0.6834 | d=+0.1178 [+0.1092, +0.1285] z=+24.3 p=3.85e-130
  Gray Zone: Phys-6+Eh (CV) vs -E_hull               | 0.8075 vs 0.6834 | d=+0.1241 [+0.1148, +0.1356] z=+23.1 p=1.62e-118
  Metastable >0.10: Psi0_full (0-fit) vs -E_hull     | 0.7423 vs 0.4624 | d=+0.2799 [+0.2577, +0.3085] z=+21.1 p=7.38e-99
  Clean Chron. ICSD q=0.8: Psi0_full (0-fit) vs -E_hull | 0.7812 vs 0.7024 | d=+0.0788 [+0.0605, +0.0981] z=+8.1 p=4.27e-16
  Clean Chron. ICSD q=0.8: Psi0_full+Eh (0-fit) vs -E_hull | 0.8230 vs 0.7024 | d=+0.1206 [+0.1074, +0.1343] z=+17.3 p=1.04e-66
  Clean Chron. ICSD q=0.8: Phys-6+Eh vs -E_hull      | 0.8317 vs 0.7024 | d=+0.1293 [+0.1179, +0.1432] z=+20.5 p=1.00e-93
  Clean Chron. ICSD q=0.8: Phys-6+Eh vs PRIS-2+Eh    | 0.8317 vs 0.8199 | d=+0.0118 [+0.0068, +0.0165] z=+4.7 p=2.88e-06

====================================================================================================
ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in 85.3s (exit 0).
====================================================================================================
```

**Additional stress tests (outside `verify.py` runtime budget):**
- Composite invariance across all 673 bundled structures (`500 audit + 127 DFT Wulff + 34 Hamlin + 6 classic + 6 battles`) under 3 simultaneous random $O(3) \times GL(3,\mathbb{Z}) \times \text{translation} \times S_N$ transformations: $0/2{,}019$ failures $> 10^{-11}$, global max relative error $1.58 \times 10^{-13}$.
- Random $2{,}000$-crystal invariance audit sampled across the full $130{,}418$-crystal MP dataset under simultaneous $O(3) \times GL(3,\mathbb{Z}) \times \text{translation} \times S_N$ and $2\times 1\times 1$ supercell doubling: $0/2{,}000$ failures $> 10^{-9}$ (global max relative error $1.66 \times 10^{-10}$, arising solely from `intra_lam_std` on a single 1D-planar structure with floored eigenvalue $\lambda_1 = 10^{-8}$).
- Cross-platform rounding simulation ($10^{-14}$ random perturbations to both $L$ and $\mathbf{f}$ across all 673 bundled crystals): $0/673$ jumps $> 10^{-10}$, max relative difference $3.66 \times 10^{-12}$.

**Data integrity & methodological notes:**
- Of $135{,}193$ rows in the Zenodo `24925791` `mp.parquet`, $4{,}756$ rows have upstream coordinate serialization corruption and $19$ valid-geometry rows lack finite `energy_above_hull`, leaving $N = 130{,}418$ valid crystals ($35{,}648$ experimental, $94{,}770$ theoretical). All $130{,}418$ rows of `data/mp_benchmark_130418.npz` were regenerated directly from `mp.parquet` with `do_primitive=True` on every crystal.
- On Hamlin et al. (2026), all 34 targets were pre-selected by high-throughput DFT as small-cell ordered ternary intermetallics, so macroscopic multiplicity $\ln\bar{m}$ is uninformative while local sublattice order–disorder collapse governs failure. All three variants ($\Psi_{0,\text{core}}, \Psi_{0,\text{full}}, \Psi_{0,\text{loc}}$) are reported side by side; `shell_gap` and the order–disorder sub-term are explicitly marked as post-hoc component diagnostics (`[Diag]`).

## Sources

Only sources directly opened and inspected during this work are listed:

1. **Oganov, A. R. (2018)**, *"Crystal structure prediction: reflections on present status and challenges"*, *Faraday Discussions* **211**, 643–660 (pp. 644, 649, 656–657). DOI: `10.1039/c8fd90033g`, URL: `https://uspex-team.org/static/file/Oganov_faraday_discussions.pdf`.
2. **Deringer, V. L., Proserpio, D. M., Csányi, G., & Pickard, C. J. (2018)**, *"Data-driven learning and prediction of inorganic crystal structures"*, *Faraday Discussions* **211**, 45–59. DOI: `10.1039/c8fd00034d`.
3. **Merchant, A., Batzner, S., Schoenholz, S. S., Aykol, M., Cheon, G., & Cubuk, E. D. (2023)**, *"Scaling deep learning for materials discovery"* (GNoME), *Nature* **624**, 80–85. DOI: `10.1038/s41586-023-06735-9`.
4. **Hunnisett, L. M. et al. (2024)**, *"The seventh blind test of crystal structure prediction: structure generation methods"* and *"structure ranking methods"*, *Acta Crystallogr. B* **80**, 517–547 & 548–574. DOIs: `10.1107/s2052520624007492`, `10.1107/s2052520624008679`.
5. **Zhou, D., Bier, I., Santra, B., Jacobson, L. D., Wu, C., Garaizar Suarez, A., Almaguer, B. R., Yu, H., Abel, R., Friesner, R. A., & Wang, L. (2025)**, *"A robust crystal structure prediction method to support small molecule drug development with large scale validation and blind study"*, *Nature Communications* **16**, 2210. DOI: `10.1038/s41467-025-57479-1`.
6. **Schlesinger, J., Hjaltason, S., Szymanski, N. J., & Bartel, C. J. (2026)**, *"Thermodynamic assessment of machine learning models for solid-state synthesis prediction"*, *Materials Horizons* **13**, 8188–8202. DOI: `10.1039/d6mh00209a`, arXiv: `2602.04075`.
7. **Zeng, Y., Szymanski, N. J., He, T., Jun, K., Gallington, L. C., Huo, H., Bartel, C. J., Ouyang, B., & Ceder, G. (2024)**, *"Selective formation of metastable polymorphs in solid-state synthesis"*, *Science Advances* **10**, eadj5431. DOI: `10.1126/sciadv.adj5431`, arXiv: `2309.05800`.
8. **Amariamir, S., George, J., & Benner, P. (2025)**, *"SynCoTrain: a dual classifier PU-learning framework for synthesizability prediction"*, *Digital Discovery* **4**, 1437–1448. DOI: `10.1039/d4dd00394b`, arXiv: `2411.12011`.
9. **Song, Z., Lu, S., Ju, M., Zhou, Q., & Wang, J. (2025)**, *"Accurate prediction of synthesizability and precursors of 3D crystal structures via large language models"* (CSLLM; arXiv preprint title: *"Is Large Language Model All You Need to Predict the Synthesizability and Precursors of Crystal Structures?"*), *Nature Communications* **16**, 6530. DOI: `10.1038/s41467-025-61778-y`, arXiv: `2407.07016`.
10. **Ebrahimzadeh, D., Sharif, S., & Banad, Y. M. (2026)**, *"Synthesizability Prediction of Crystalline Structures with Structure-Aware Feature Learning and Uncertainty Quantification"* (SyntheFormer). arXiv: `2510.19251v2`.
11. **Song, Z., Law, H., & Cheng, L. (Nov 2026)**, *"Autonomous discovery of new structure-plausibility laws for explainable and rapid crystal diagnosis and screening"* (PRIS / PSS). arXiv: `2609.01209v2`.
12. **Di Gianluca, G. D., Grossmann, J., Niedel, J., Esquivel, J., Crossman, M., Miniati, T., Jean, M., Li, Z., Prakash, P., Valentini, A., Kim, J. S., Geisler, B., Hennig, R. G., Hirschfeld, P. J., Stewart, G. R., & Hamlin, J. J. (Nov 2026)**, *"Experimental Evaluation of High-Throughput Structure Predictions"*. arXiv: `2611.09671v2`, Zenodo dataset (CC-BY-4.0): `https://doi.org/10.5281/zenodo.24119590`.
13. **Aydın, A. (Dec 2026)**, *"Regime-dependent validity of thermodynamic stability as a synthesizability proxy: an audit of experimental labels, data leakage, and deposition-order evaluation in the Materials Project"*, *J. Phys.: Mater.* Zenodo dataset & code (CC-BY-4.0): `https://doi.org/10.5281/zenodo.24925791`.
14. **Physics Commons Issue #7399** (Xiao Huang, accepted Dec 2026; earlier partial submission on PC-1112): `https://github.com/OpenRSI-Foundation/physics-commons/issues/7399`.
15. **Physics Commons Issue #11638** (earlier revision of this submission, `needs-changes`): `https://github.com/OpenRSI-Foundation/physics-commons/issues/11638`.

*(Classical reference tables and background equations cited inline via the above papers: Cordero et al. 2008 covalent radii; Pauling electronegativities; Wolf et al., J. Chem. Phys. 110, 8254, 1999; Sun et al., Sci. Adv. 2, e1600225, 2016; Jang et al. PU-CGCNN / CLscore, J. Am. Chem. Soc. 142, 18836, 2020, whose pre-published CLscore column is included in the MP audit dataset.)*

## Comparison with known results

### Separation of Known Ingredients vs. New Contributions
- **Known / published ingredients used or benchmarked against:** Krivovichev's structural information $I_G$; Song, Law & Cheng (`2609.01209v2`)'s distinct-site fraction $\eta_{\text{site}} = 1/\bar{m}$ and atomic volume (`PRIS-2`); Cordero covalent radii, Pauling electronegativities, and Hume–Rothery 15% size-factor scale; Hoppe ECoN; shifted-potential Wolf electrostatic summation; and the Classical Nucleation Theory metastable crossover framework (Sun et al. 2016; Zeng et al. `2309.05800`).
- **New contributions:**
  1. A **cell-presentation-independent, oxidation-state-free 3D physical potential $\Psi_0(\mathcal{C})$** combining symmetry-replicated assembly, 3D inter-species order–disorder cage collapse ($\Phi_{\text{dis}}^{\max}, d_{\text{cage}}, \Delta_{\text{shell}}$), and the cube-root Einstein-rigidity / broken-bond Wulff cleavage ratio $\mathcal{R}_{\text{CNT}}$, verified invariant to $< 10^{-13}$ across 150 audit crystals under $O(3)$, origin shifts, $GL(3,\mathbb{Z})$ basis changes, and supercells.
  2. The **zero-DFT reciprocal-sphere planar-cut broken-bond Wulff surface-energy estimator $\hat{\gamma}_W$** ($\rho = 0.8894$ vs DFT Wulff slabs across $N = 127$ MP crystals) and empirical confirmation of the Navrotsky–Zeng CNT sign flip across $130{,}418$ MP crystals.
  3. **Exact unclamped subgraph thermal coarsening identity ($0 \le I_{\text{split}}^{\text{th}} \le I_{\text{split}}$)** and an explicit pure-phosphorus audit ($N = 12$ MP pure-P polymorphs) showing that $I_{\text{split}}^{\text{th}}$ is excluded from $\Psi_0$, vanishes for $4/5$ theoretical and $6/7$ experimental pure-P phases, and neither $I_{\text{split}}^{\text{th}}$ nor structure-only $\Psi_0$ resolves Oganov's Hittorf violet phosphorus paradox (which remains open).
  4. **Oxidation-state-free charge-neutral Wolf Madelung potential ($E_{\text{Mad}}^{\text{norm}}$)** applicable across all inorganic chemistries for within-composition polymorph ranking (`Phys-10`).
  5. **Audit of the `600,001–700,000` Pauling-File intermetallic block** in Aydın (Dec 2026)'s chronological ICSD deposition-order protocol and unified retrospective evaluation across MP regimes, polymorph pairs, and Hamlin et al. (Nov 2026).

### Quantitative Comparison Table

| Method / Published Record | Scope / Evaluation Regime | Full MP AUROC (All / Gray / $>0.10$ / On-Hull) | Within-SG (`W-SG`) | Clean Chron. ICSD Gray-Zone ($q=0.8$) | Same-Comp. Polymorphs (FormAcc A / C) | Retrospective Lab Arc-Melting (Hamlin 2026: All34 / vsDisord; not blind) |
|---|---|---|---|---|---|---|
| **Issue #7399** (Huang, Dec 2026) | Synthetic 1D Becker–Döring chain only | N/A | N/A | N/A | N/A | N/A |
| **DFT $-E_{\text{hull}}$** (Aydın Dec 2026; reproduced) | Full DFT convex hull | $0.7484$ / $0.6834$ / $0.4624$ / $0.5000$ | **$0.7048$** | $0.7024$ (AUPRC $0.0984$) | $71.42\%$ / $72.09\%$ (Top20F $80.0\%$ / $78.9\%$) | Clipped: $0.5769$ / $0.5500$; **Hull depth: $0.8221$ / $0.8750$** |
| **Trivial-5** (`sg,ns,ne,v,IG`, 5-fold CS CV) | MP metadata + $I_G$ (dev set) | $0.7210$ / $0.7285$ / $0.6845$ / $0.6498$ (`+Eh`: $0.7909$) | $0.5279$ (`+Eh`: $0.6971$) | $0.6293$ | — | $0.4904$ / $0.4375$ (P@8 $0.125$; below random) |
| **PRIS / PSS** (Song, Law & Cheng, Nov 2026, `2609.01209v2`) | Ionic subset (6-term PSS); charge-free `PRIS-2` (`v_atom, eta_site`, CV) | `PRIS-2`: $0.7283$ / $0.7412$ / $0.7343$ / $0.6374$ (`+Eh`: $0.7961$) | $0.5659$ (`+Eh`: $0.6840$) | `PRIS-2+Eh`: $0.8199$ | Published ionic PSS: $68.1\%$ (vs $75.0\%$ $E_{\text{hull}}$); `PRIS-2`: $69.35\%$ / $72.07\%$ | `PRIS-2`: $0.4423$ / $0.4000$ (P@8 $0.125$; below random) |
| **PU-CGCNN CLscore** (Jang et al. 2020) | 470k-param GNN (in-sample on MP overlap $N=98{,}453$) | $0.9342$ (in-sample) | — | Published temporal (`2510.19251v2` T1): $0.7253$ (AUPRC $0.0358$) | $65.44\%$ / $66.69\%$ | Not evaluated |
| **SyntheFormer / SynCoTrain** (`2510.19251v2` Table 1) | Neural nets on 2019–2025 MP temporal split ($N=12{,}784$) | — | — | Published temporal: $0.7350$ / $0.6971$ (AUPRC $0.099$ / $0.0259$) | Not evaluated | Not evaluated |
| **This work: $\Psi_{0,\text{core}}$ / $\Psi_{0,\text{full}}$ (0-fit, structure ONLY)** | Zero DFT, zero fitted weights (developed on MP) | $\Psi_{0,\text{core}}$: $0.7546$ (ties $-E_{\text{hull}}$) / **$0.7669$** / **$0.7390$** / **$0.6878$**; $\Psi_{0,\text{full}}$: $0.7530$ / **$0.7654$** / **$0.7423$** / **$0.6874$** | $0.6351$ / $0.6467$ (trails $-E_{\text{hull}}$; $\Psi_{0,\text{loc}}$: $0.6444$) | $\Psi_{0,\text{full}}$: **$0.7812$** ($+0.0788, p=4.3\times 10^{-16}$) | $\Psi_{0,\text{core}}$: $63.29\%$ / $65.02\%$ (trails $-E_{\text{hull}}$) | $\Psi_{0,\text{core}}$: $0.5962$ / $0.6750$; $\Psi_{0,\text{full}}$: $0.6827$ / $0.7250$; $\Psi_{0,\text{loc}}$: $0.7163$ / $0.8250$ (all trail hull depth $0.8221$) |
| **This work: $\Psi_0^{\text{th}}$ (0-fit + $E_{\text{hull}}$)** | Zero fitted weights + Boltzmann $E_{\text{hull}}$ | $\Psi_{0,\text{core}}^{\text{th}}$: **$0.8101$** ($+0.0617$, 80/80 LOEO) / **$0.8025$** / $0.6632$ / **$0.6878$**; $\Psi_{0,\text{full}}^{\text{th}}$: **$0.8111$** / **$0.8012$** / $0.6726$ / **$0.6874$** | **$0.7276$** / **$0.7343$** ($+0.023$–$0.030$ vs $-E_{\text{hull}}$) | $\Psi_{0,\text{full}}^{\text{th}}$: **$0.8230$** ($+0.1206, p=1.0\times 10^{-66}$) | $\Psi_{0,\text{core}}^{\text{th}}$: **$73.87\%$ / $75.04\%$** ($+2.45$ / $+2.94\text{ pp}$; Top20F $91.7\%$ / $92.5\%$) | With hull depth: $0.8413$ / $0.9000$ ($\Psi_{0,\text{loc}}$: $0.8510$ / $0.9250$; 95% CI vs hull depth includes 0); 3/3 lab battles |
| **This work: `Phys-6` / `Phys-10` (5-fold CS CV)** | 6 (or 10) physical 3D invariants, OOF-CS on MP | `Phys-6`: $0.7680$; `Phys-6+Eh`: **$0.8199$** / **$0.8075$** / $0.7277$ / $0.6813$ (79/80 LOEO) | `Phys-6+Eh`: **$0.7379$** (`Local-6+Eh`: **$0.7415$**) | `Phys-6+Eh`: **$0.8317$** (AUPRC $0.1616$, $p=1.0\times 10^{-93}$) | `Phys-10`: $71.29\%$ / $73.05\%$; `Phys-10+Eh`: **$75.33\%$ / $76.54\%$** ($+3.90$ / $+4.44\text{ pp}$; Top20F $92.3\%$ / $93.7\%$) | MP-trained `Local-6`: $0.7212$ / $0.8625$ (P@8 $0.500$) |
