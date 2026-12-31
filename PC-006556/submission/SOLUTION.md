# [PC-6556] Solution: Ab initio thermodynamic, phonon, and Eliashberg audit of 53 metastable Cerqueira hydrides for ambient-pressure retention

## Result

Offline audit of all **53 metastable ($E_\text{hull}>0$, $T_c>20$ K) multinary hydrides** (6 binaries separate) from Cerqueira *et al.* (*AFM* 2024, `arXiv:2403.13496`), via raw Alexandria PBE 2025 & MatPES 0/50 GPa hulls, live $8^3$ Wigner–Seitz (WS8) phonons & Matsubara Eliashberg solves across all 62 QE DFPT crystals (coarse err $\le 0.00592$ cm$^{-1}$), BM2 ($K'=4$) EOS, and real-gas/solid H$_2$ thermodynamics:

1. **0 GPa baseline & H$_2$ shift:** Alexandria's $+152.341$ meV/H pure-H$_2$ shift puts 40/40 adducts ($d_\text{HH}<0.90$ Å) on the corrected hull (0/40 raw PBE 2025; 0/417 MatPES-0) and understates $E_\text{hull}$ for **43/53** multinaries up to $+101.6$ meV/at (matching MatPES-0 within 0.7–7.3 meV/at on 8 flagships); **22/53** have lower polymorphs (**9/53 insulating**).
2. **Phonons & Eliashberg (50/53 tested; 3/53 untested: `Mg2PdH6`, catalog `NaPdH3` `agm003068400`, `Li2CuGaH6`):**
   - **Zero confirmed coarse instabilities:** **0/50** tested multinaries (0/5 binaries) have non-$\Gamma$ imaginary modes (min $+8.7$ cm$^{-1}$). None of `TiHMg3`, `Cs2NaSnH6`, `Rb2AlHgH6`, `Pb2CuRuH6` is $<-20$ cm$^{-1}$ on the $3^3$ grid; `K2InCuH6` ($-23.3$) and `Na2MgCuH6` ($-38.0$ cm$^{-1}$) are negative only in pre-ASR $\Gamma$ translations; `Na2MgCuH6`/`Rb2AlHgH6` vanish ($0.0$) under crystal ASR. All WS8 dips are **unconfirmed interpolation flags** eliminating **zero phases**.
   - **Three-broadening Eliashberg ($\mu^*=0.16$, `dos2/dos6/dos10`):** $<20$ K: `dos2` **4/50**, `dos6` **11/50**, `dos10` **19/50**. Of the 11 `dos6` dropouts, **3/11** stay $<20$ K at all three (`Li2AuH2` 17.9/14.3/9.8, `Na3Pd2H9` 18.3/16.1/10.4, `AlHgH3` 19.5/16.7/17.4 K); **8/11** are broadening-sensitive (`Mg2NiH6` 15.8/15.9/22.0, `Na2CdCuH6` 23.8/16.1/14.1, `Ga2OsH6` 21.2/17.3/15.8, `Na2PdIrH6` 30.5/18.0/13.2, `Zr2HfH8` 21.0/18.2/18.7, `K2AgCdH6` 30.0/19.0/17.2, `PbOsH3` 26.6/19.7/12.3, `CsBePtH6` 31.4/19.9/16.1 K). $Pm\bar{3}m$ NaPdH$_3$ (`agm002496294`, 40.9/2.5/0.0 K) is auxiliary **outside** the catalog, not one of the 11.
3. **Volume-Turnover & EOS error:** With $\Delta V_\text{rxn}$ single-crossing ($-\to +$), **18/53** (rigid), **26/53** (nominal BM2, $[0,150]$ GPa: 25/26 single-crossing + `Na2AuH4` multi-crossing), and **3/53** (adversarial) fail vs 0 GPa facets. In-sample BM2 MAE is 6.7 meV/at (14.1 cross-DB) vs out-of-sample DFPT-$K_V\to 50$ GPa **MAE $=50.0$ meV/at**.
4. **Full-hull 0–50 GPa (all 27/53 non-No-Go; none skipped):** `KInH3` closed for $K_0\ge 30$ GPa; `Mg2IrH6`/`Mg2PtH6` $K_0$-sensitive; of 20 remaining, 12/20 closed (incl. `Cs2NaSnH6`, `Pb2CuRuH6`, `Li2AuH2`, `AlHgH3`; `Na3Pd2H9` $+3.4$ inside EOS MAE), 2/20 closed @ 1000 K (`Ga2RuH6`, `Mg2PdH6`), `Mg2NiH6` on MatPES-50 (marginal $T_c$), 5/20 (`K2HgAuH6`, `Na2AuH6`, `K2LiCuH6`, `K2InCuH6`, `Ga2OsH6`) EOS-unresolved.
5. **Confirmed targets vs unresolved Al$_2$ReH$_6$:** High-$P$ stability is confirmed for **Mg$_2$RhH$_6$** (exp. 30–74 GPa, Wu *et al.* 2026; $T_c(0.16)=73.7/40.6/23.1$ K; $\le 77$ K quench cuts outgassing $-611.6\to -478.4$ meV/H) and **Al$_2$MnH$_6$** (MatPES-50 on-hull, pseudo $-46.4$ meV/at; $2\text{AlH}_3+\text{Mn}$ $\Delta H=-303.6$ meV/at; $<50$ GPa onset & Al$_2$MnH$_7$ unresolved). **Al$_2$ReH$_6$** leads 0 GPa metrics ($U_\text{eff}^\text{FCC}=+0.3312$ eV/H, $-337.5/-470.7$ meV/H), but its BM2 windows (8–21 meV/at; $+1.8$ closed at $+20\%$ stiffening) sit inside the 50.0 meV/at EOS MAE and are **unresolved pending direct finite-$P$ DFT**.

## Claim

**partial result**

This work provides a fully reproducible, offline-verified *ab initio* thermodynamic, dynamical, and Eliashberg audit of all 53 Cerqueira *et al.* (2024) metastable multinary hydrides, cleanly separating: (i) EOS-independent $0\text{ GPa}$ diagnostics (43/53 pure-$\text{H}_2$ hull distortion, 22/53 lower same-composition polymorphs with 9/53 insulating, 0/50 confirmed coarse-grid non-$\Gamma$ phonon instabilities alongside unconfirmed WS8 Fourier-interpolation flags that eliminate zero phases, three-broadening $\mu^*=0.16$ Eliashberg dropout counts of `4/50` at `dos2`, `11/50` at `dos6`, `19/50` at `dos10` with only `3/11` `dos6` dropouts staying $<20\text{ K}$ across all three broadenings vs `8/11` broadening-sensitive and 3/53 DFPT-untested catalog phases including `NaPdH3` `agm003068400`, plus 18/53 rigid-solid Volume-Turnover No-Go); (ii) EOS-dependent high-pressure obstructions with explicit bulk-modulus sensitivity and exact single-crossing verification (26/53 nominal BM2 0 GPa-facet No-Go, `KInH3` closed for $K_0\ge 30\text{ GPa}$, and 12/20 remaining non-No-Go phases closed across tested brackets); (iii) EOS-sensitive / unresolved candidates whose high-pressure accessibility requires direct finite-$P$ DFT within the $50.0\text{ meV/at}$ out-of-sample EOS error—explicitly including **$\text{Al}_2\text{ReH}_6$** (margins $8\text{--}21\text{ meV/at}$), named examples $\text{Mg}_2\text{IrH}_6$ and $\text{Mg}_2\text{PtH}_6$, $\text{Al}_2\text{TcH}_6$, the below-$50\text{ GPa}$ onset (and `Al2MnH7` competition) of $\text{Al}_2\text{MnH}_6$, and soft-cation phases `K2HgAuH6`, `Na2AuH6`, `K2LiCuH6`, `K2InCuH6`, `Ga2OsH6`, `Mg2PdH6`, `Na3Pd2H9`; and (iv) concrete experimental paths anchored by already-synthesized $\text{Mg}_2\text{RhH}_6$ (cryogenic $\le 77\text{ K}$ decompression) and exact MatPES-50-confirmed $\text{Al}_2\text{MnH}_6$ ($2\text{AlH}_3+\text{Mn}$ at $50\text{ GPa}$). The experimental synthesis/decompression/bulk-$T_c$ verification and direct finite-pressure DFT + off-grid DFPT checks remain open.

## Which open part

The following components of PC-006556 remain open after this work:

1. **Experimental cryogenic quench & synthesis:** Cryogenic ($\le 77\text{ K}$) decompression of Wu *et al.*'s synthesized $\text{Mg}_2\text{RhH}_6$ to $1\text{ bar}$ to test kinetic trapping against H loss, and solid-state $2\text{AlH}_3+\text{Mn}\to\text{Al}_2\text{MnH}_6$ near $50\text{ GPa}$ with cryogenic quench.
2. **Ambient-pressure identity & bulk superconductivity:** Synchrotron XRD/neutron/Raman phase identification at $1\text{ bar}$ and bulk $T_c>20\text{ K}$ via zero resistance plus Meissner/AC-susceptibility shielding.
3. **Direct finite-pressure DFT for EOS-unresolved phases:** With $50.0\text{ meV/at}$ out-of-sample BM2 MAE, direct finite-$P$ DFT hulls are needed to settle **$\text{Al}_2\text{ReH}_6$** ($10\text{--}45\text{ GPa}$, BM2 margins $8\text{--}21\text{ meV/at}$), below-$50\text{ GPa}$ $\text{Al}_2\text{MnH}_6$, $\text{Mg}_2\text{IrH}_6$, $\text{Mg}_2\text{PtH}_6$, `K2HgAuH6`, `Na2AuH6`, `K2LiCuH6`, `K2InCuH6`, `Ga2OsH6`, `Mg2PdH6`, and `Na3Pd2H9`.
4. **Off-grid DFPT/frozen-phonon & beyond-harmonic checks:** Direct DFPT/frozen-phonon checks at WS8-flagged $\mathbf{q}$-points (`Cs2NaSnH6`, `K2InCuH6`, `TiHMg3`, `Pb2CuRuH6`, `Ga2RuH6`, `ZrH3`), missing DFPT for `Mg2PdH6`/`NaPdH3`(`agm003068400`)/`Li2CuGaH6`, NEB H-release barriers, SSCHA anharmonicity, and *ab initio* RPA $\mu^*$ / Mn-$3d$ spin fluctuations.

## Derivation

### 1. Catalog Scope and Stage-0 0 GPa Convex Hull Audit

Tables 1–2 of Cerqueira *et al.* (*Adv. Funct. Mater.* **34**, 2404043, 2024; `arXiv:2403.13496`) list 59 ambient-pressure hydride candidates with Allen–Dynes $T_c^{\text{AD}}(\mu^*=0.10) > 20\text{ K}$: **53 multinary hydrides** (28 ternaries + 25 quaternaries) and **6 binaries** ($\text{PdH}$, $\text{Be}_8\text{H}$, $\text{Al}_4\text{H}$, $\text{InH}$, $\text{InH}_3$, $\text{ZrH}_3$, where $\text{PdH}$ is experimentally known at $T_c \approx 9\text{ K}$, $\text{ZrH}_3$ is experimentally reported at $11.6\text{ K}$ and carries an unconfirmed off-grid WS8 interpolation flag at $-53.5\text{ cm}^{-1}$ with positive coarse non-$\Gamma$ modes $\ge +41.5\text{ cm}^{-1}$, $\text{InH}_3$ has a simple-ASR $K_V=-0.3\text{ GPa}$ vs crystal-ASR $+2.2\text{ GPa}$, and $\text{Al}_4\text{H}/\text{InH}/\text{InH}_3$ drop below $20\text{ K}$ at $\mu^*=0.16$ on `dos6`/`dos10` while staying $25.3\text{--}45.9\text{ K}$ on `dos2`). All 53 multinary `agm` IDs are extracted directly from the LaTeX source of `arXiv:2403.13496`; for the two entries replaced in Alexandria PBE 2025 OPTIMADE, $\text{Al}_2\text{TcH}_6$ (`agm005682975`, retained in QE DFPT) maps to PBE 2025 polymorph `agm006477232` (SG 12) and $\text{Li}_2\text{CuGaH}_6$ (`agm004959278`) maps to lowest-energy PBE 2025 polymorph `agm007393353` (SG 1, gap $1.95\text{ eV}$), providing a lower bound on $E_{\text{hull}}$ for $\text{Li}_2\text{CuGaH}_6$.

For every target composition $\mathbf{x}$, the 0 GPa convex-hull energy $E_{\text{hull}}(\mathbf{x})$ is solved via exact linear programming (LP):
$$E_{\text{plane}}(\mathbf{x}) = \min_{\mathbf{w} \ge 0} \left\{ \sum_j w_j E_j \;\middle|\; \sum_j w_j \mathbf{x}_j = \mathbf{x} \right\}, \qquad E_{\text{hull}} = E_{\text{cand}} - E_{\text{plane}}(\mathbf{x}).$$
In Alexandria PBE 2025 (`hull_pbe_2025`), an empirical compatibility shift raises pure $\text{H}_2$ (`agm073370398`, $E_{\text{raw}} = -3.392078\text{ eV/H}$) by $\Delta E_{\text{H}} = +152.341\text{ meV/H}$ to $E_{\text{corr}} = -3.239736\text{ eV/H}$ without shifting hydride compounds. By LP duality, lifting the pure-H vertex artificially lowers $E_{\text{hull}}$ of every $\text{H}_2$-releasing phase by $0 < \Delta E_{\text{hull}} \le w_{\text{H}}^{\text{raw}} \Delta E_{\text{H}}$ and places **40/40** weakly bound physisorbed molecular-$\text{H}_2$ adducts ($d_{\text{HH}} < 0.90\text{ \AA}$) spuriously on the corrected hull.

Re-solving the exact LP on **raw uncorrected PBE 2025** removes **40/40** adducts (0/40 remain on the raw hull) and increases $E_{\text{hull}}$ for **43/53** Cerqueira multinaries by up to $+101.6\text{ meV/at}$. Independent cross-validation against the correction-free **Alexandria MatPES 0 GPa** hull (`matpes_p000_hull`, VASP PBE, $680\text{ eV}$, spin-polarized, no $+U$, no empirical shifts; De Breuck *et al.* 2026; 0/417 molecular-$\text{H}_2$ adducts) agrees with raw PBE 2025 to **$0.7\text{--}7.3\text{ meV/at}$** across all eight flagship systems ($\text{Al}_2\text{MnH}_6$ $102.0/103.5$, $\text{Al}_2\text{ReH}_6$ $133.1/132.1$, $\text{Al}_2\text{TcH}_6$ $161.1/154.7$, $\text{Mg}_2\text{RhH}_6$ $50.3/49.6$, $\text{Mg}_2\text{IrH}_6$ $85.5/87.1$, $\text{Mg}_2\text{PtH}_6$ $207.6/204.6$, $\text{KInH}_3$ $138.7/146.0$, $\text{Mg}_2\text{NiH}_6$ $116.9/112.9\text{ meV/at}$). In Alexandria PBE 2025, the exact raw 0 GPa facet of $\text{Mg}_2\text{PtH}_6$ is `0.222 MgH2 + 0.370 Mg4(HPt)3 + 0.407 H2`, where `agm006359380` (`Mg4(HPt)3`, SG 10) has stoichiometry $\text{Mg}_4\text{Pt}_3\text{H}_3$—distinct from the $Im\bar{3}m$ $\text{Mg}_4\text{Pt}_3\text{H}_6$ ($T_c=2.9\text{ K}$) synthesized by Lu *et al.* (*PRB* 2025), which places $\text{Mg}_2\text{PtH}_6$ even higher ($\sim 220\text{ meV/at}$ above the 0 GPa hull).

A complete 53/53 same-composition polymorph query of Alexandria PBE 2025 shows **22/53** Cerqueira multinaries lie above a lower-energy polymorph at $0\text{ GPa}$, including **9/53 wide-gap insulators** ($E_g = 0.77\text{--}2.54\text{ eV}$): $\text{AlHgH}_3$ ($+276.6\text{ meV/at}$, $2.09\text{ eV}$), $\text{Ga}_2\text{RuH}_6$ ($+151.8$, $0.77\text{ eV}$), $\text{Li}_2\text{CuH}_6$ ($+140.7$, $1.77\text{ eV}$), $\text{Mg}_2\text{PtH}_6$ ($+140.5$, $1.85\text{ eV}$), $\text{Ga}_2\text{OsH}_6$ ($+132.2$, $1.42\text{ eV}$), $\text{Mg}_2\text{PdH}_6$ ($+99.8$, $2.54\text{ eV}$), $\text{KInH}_3$ ($+43.7$, $1.31\text{ eV}$), $\text{Na}_2\text{LiCuH}_6$ ($+10.9$, $1.03\text{ eV}$), and $\text{K}_2\text{InCuH}_6$ ($+3.5$, $1.09\text{ eV}$).

### 2. Track 2: Exact QE DFPT Phonons (Coarse Grid vs. Unconfirmed WS8 Interpolation Flags), Voigt Bulk Moduli, ZPE, and All-Three-Broadening Matsubara Migdal–Eliashberg Audit

From the Alexandria 2025.08.11 QE DFPT archive, **50/53** Cerqueira multinaries, **5/6** Cerqueira binaries, and **7** auxiliary competing/calibration crystals ($Pm\bar{3}m$ $\text{NaPdH}_3$ `agm002496294`, $\text{Mg}_2\text{RhH}_5$ `agm005941475`, $\text{Mg}_2\text{IrH}_5$ `agm006138393`, $\text{Mg}_2\text{PtH}_4$ `agm006408195`, $\text{LiPdH}_2$ `agm003612676`, fcc Al `agm002133236`, hcp Mg `agm003273446`)—**62 crystals in total**—have full real-space interatomic force-constant tensors $C_{i\alpha, j\beta}(\mathbf{R})$ and Eliashberg spectral functions $\alpha^2 F(\omega)$ at three double-$\delta$ Gaussian broadenings (`a2F.dos2`, `a2F.dos6`, `a2F.dos10`, corresponding to $0.010, 0.030, 0.050\text{ Ry}$). All lookups are strictly keyed by catalog `agm_id`. The **3/53 DFPT-untested** Cerqueira multinaries are:
- $\text{Mg}_2\text{PdH}_6$ (`agm002153626`, SG 225),
- **Catalog $\text{NaPdH}_3$ (`agm003068400`, SG 227, $Fd\bar{3}m$)**—which has **no DFPT data** in the archive and must be strictly distinguished from the separate lower-energy on-hull competing polymorph $Pm\bar{3}m$ $\text{NaPdH}_3$ (`agm002496294`, SG 221, $-187.5\text{ meV/at}$ lower at $0\text{ GPa}$, outside the 53-entry catalog),
- $\text{Li}_2\text{CuGaH}_6$ (`agm004959278`).

#### 2.1 Coarse-Grid DFPT Stability vs. Unconfirmed WS8 Fourier-Interpolation Flags

Before enforcing translational acoustic sum rules (ASR), Fourier-transforming $C(\mathbf{R})$ onto every coarse DFPT $\mathbf{q}$-point reproduces all 62 crystals' dynamical eigenvalues to a global maximum error of **$0.00592\text{ cm}^{-1}$**. Auditing the computed raw coarse DFPT grids directly reveals:
- **Zero confirmed non-$\Gamma$ coarse-grid instabilities across all 50/53 tested multinaries (and all 5/6 binaries):** At every computed non-$\Gamma$ $\mathbf{q}$-point on the coarse DFPT grids, **100% of modes are strictly positive** ($\ge +8.7\text{ cm}^{-1}$ across all 50 multinaries, lowest on `Ga2RuH6`; $\ge +25.7\text{ cm}^{-1}$ across all 5 binaries).
- **Explicit check on `TiHMg3`, `Cs2NaSnH6`, `Rb2AlHgH6`, `Pb2CuRuH6` (plus `K2InCuH6`, `Na2MgCuH6`):** On the computed $3\times 3\times 3$ grid, **none** of `TiHMg3` ($+2.5 / +22.5\text{ cm}^{-1}$), `Cs2NaSnH6` ($+18.0 / +32.0$), `Rb2AlHgH6` ($+10.9 / +19.5$), or `Pb2CuRuH6` ($-17.7 / +27.6\text{ cm}^{-1}$) is below $-20\text{ cm}^{-1}$. Moreover, the negative raw coarse frequencies on `K2InCuH6` ($-23.3\text{ cm}^{-1}$) and `Na2MgCuH6` ($-38.0\text{ cm}^{-1}$) occur **solely in the three pre-ASR $\Gamma$-point acoustic translation modes** (just as in `Al2MnH6` $-25.6$, `Mg2RhH6` $-23.2$, and `Li2CuH6` $-31.4\text{ cm}^{-1}$), vanishing to $0.00\text{ cm}^{-1}$ upon ASR enforcement, while all non-$\Gamma$ coarse modes are $+61.8$ and $+62.7\text{ cm}^{-1}$.
- **ASR-scheme sensitivity (`simple` vs. symmetric `crystal` ASR):** Standard QE `simple` ASR ($C_{ii}(\mathbf{0}) \leftarrow C_{ii}(\mathbf{0}) - \sum_{j,\mathbf{R}} C_{ij}(\mathbf{R})$) subtracts the entire ASR residual from the on-site $\mathbf{R}=\mathbf{0}$ term (which shifts non-$\Gamma$ $\mathbf{q}$-points too), whereas symmetric `crystal` ASR (iterative projection enforcing $\sum_{j,\mathbf{R}} C_{ij}(\mathbf{R}) = 0$ and $C_{i\alpha,j\beta}(\mathbf{R}) = C_{j\beta,i\alpha}(-\mathbf{R})$) preserves the exact positive non-$\Gamma$ coarse eigenvalues. Comparing both schemes on the Wigner–Seitz $8\times 8\times 8$ (WS8) mesh shows that **two of the six simple-ASR flags (`Na2MgCuH6` and `Rb2AlHgH6`) vanish completely ($0.0\text{ cm}^{-1}$) under crystal ASR**, and `Pb2CuRuH6` rises to $-19.9\text{ cm}^{-1}$ (above $-20\text{ cm}^{-1}$):

| Phase (`agm_id`) | Coarse Grid | Raw $\Gamma$ Min ($\text{cm}^{-1}$) | Raw Non-$\Gamma$ Min ($\text{cm}^{-1}$) | WS8 (`simple` ASR) ($\text{cm}^{-1}$) | WS8 (`crystal` ASR) ($\text{cm}^{-1}$) | Off-Grid $\mathbf{q}_{\min}$ (`simple`) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Cs2NaSnH6` (`agm002153654`) | $3\times 3\times 3$ | $+18.0$ | $+32.0$ | $-237.3$ | $-139.6$ | $[0.5, 0.5, 0.0]$ | Unconfirmed interpolation flag (NOT eliminated) |
| `K2InCuH6` (`agm004929677`) | $3\times 3\times 3$ | $-23.3$* | $+61.8$ | $-179.2$ | $-156.6$ | $[0.5, 0.5, 0.5]$ | Unconfirmed interpolation flag (NOT eliminated) |
| `TiHMg3` (`agm002495459`) | $3\times 3\times 3$ | $+2.5$ | $+22.5$ | $-149.9$ | $-53.1$ | $[0.5, 0.5, 0.0]$ | Unconfirmed interpolation flag (NOT eliminated) |
| `Na2MgCuH6` (`agm004929626`) | $3\times 3\times 3$ | $-38.0$* | $+62.7$ | $-55.8$ | $0.0$ | $[0.0, 0.5, 0.0]$ | Simple-ASR artifact; unconfirmed flag (NOT eliminated) |
| `Rb2AlHgH6` (`agm004984647`) | $3\times 3\times 3$ | $+10.9$ | $+19.5$ | $-27.4$ | $0.0$ | $[0.25, 0.75, 0.5]$ | Simple-ASR artifact; unconfirmed flag (NOT eliminated) |
| `Pb2CuRuH6` (`agm004927040`) | $3\times 3\times 3$ | $-17.7$ | $+27.6$ | $-24.8$ | $-19.9$ | $[0.125, 0.125, 0.875]$ | Unconfirmed interpolation flag (NOT eliminated) |
| `Ga2RuH6` (`agm005683457`) | $3\times 3\times 3$ | $-18.1$ | $+8.7$ | $-16.8$ | $-24.8$ | $[0.125, 0.875, 0.0]$ | Unconfirmed interpolation flag (NOT eliminated) |
| `ZrH3` (`agm001282320`, binary) | $4\times 4\times 4$ | $-5.8$ | $+41.5$ | $-53.5$ | $-53.4$ | $[0.375, 0.0, 0.0]$ | Binary; unconfirmed interpolation flag |

*\*Pre-ASR $\Gamma$ acoustic translation modes; vanish to $0.00\text{ cm}^{-1}$ upon ASR enforcement (lowest $\Gamma$ optical modes are $+145.3$ and $+144.7\text{ cm}^{-1}$).* Accordingly, **all WS8 dips are labeled strictly as unconfirmed Fourier-interpolation flags requiring explicit DFPT or frozen-phonon verification at the off-grid $\mathbf{q}$-points, and ZERO phases are eliminated on phonon grounds.**

#### 2.2 Voigt Acoustic Bulk Moduli $K_V^{\text{DFPT}}$ and Harmonic ZPE Balance

Projecting the three acoustic eigenvectors of the WS-interpolated dynamical matrix onto the unit longitudinal mode $\mathbf{u}_L(\hat{\mathbf{q}})$ over a 64-point Fibonacci sphere at $q_1 = 0.015$ and $q_2 = 0.030\text{ bohr}^{-1}$ gives $K_V = \tfrac{5}{3}\langle\rho v_L^2\rangle - \tfrac{2}{3}\langle\mathrm{Tr}\,\Gamma\rangle$ (`simple` / `crystal` ASR): $\text{Al}_2\text{MnH}_6$ $144.6/146.1$, $\text{Al}_2\text{TcH}_6$ $134.1/134.7$, $\text{Al}_2\text{ReH}_6$ $128.6/128.7$, auxiliary $Pm\bar{3}m$ $\text{NaPdH}_3$ $95.8$, $\text{Mg}_2\text{PtH}_4$ (`agm006408195`) $79.8$, $\text{Mg}_2\text{NiH}_6$ $70.3/69.3$, $\text{Mg}_2\text{RhH}_5$ (`agm005941475`) $65.9$, $\text{Mg}_2\text{RhH}_6$ $65.6/67.1$, $\text{Mg}_2\text{IrH}_6$ $62.8/63.4$, $\text{Mg}_2\text{PtH}_6$ $56.8/57.8$, $\text{Mg}_2\text{IrH}_5$ (`agm006138393`, $v_{\text{pa}}=10.78\text{ \AA}^3/\text{at}$, a more open polymorph than $I4mm$ `agm005867299` at $9.09\text{ \AA}^3/\text{at}$) $53.7$, and $\text{KInH}_3$ $30.0/29.8\text{ GPa}$. Two multinaries show negative interpolated acoustic $K_V$ under simple ASR: $\text{Ga}_2\text{OsH}_6$ ($-17.2\text{ GPa}$ simple / $-14.9\text{ GPa}$ crystal) and $\text{Ga}_2\text{RuH}_6$ ($-1.8\text{ GPa}$ simple / $+0.9\text{ GPa}$ crystal); because these derive from $3\times 3\times 3$ Fourier interpolation rather than direct finite-strain elastic-tensor DFT, neither is used to suppress Stage-3 thermodynamic auditing. With $\tfrac{1}{4} h\nu_{\text{H}_2} = 136.42\text{ meV/H}$, the harmonic hydrogenation ZPE balance is favorable for $\text{Mg}_2\text{RhH}_5 \to \text{Mg}_2\text{RhH}_6$ ($\Delta\text{ZPE} = -46.0\text{ meV/H}$) and unfavorable for $\text{Mg}_2\text{IrH}_5 \to \text{Mg}_2\text{IrH}_6$ ($\Delta\text{ZPE} = +103.0\text{ meV/H}$, using DFPT `agm006138393`).

#### 2.3 All-Three-Broadening (`dos2`, `dos6`, `dos10`) Linearized Matsubara Migdal–Eliashberg Audit

Solving the exact unstrided symmetric Matsubara gap eigenvalue problem at $\omega_c = 5802.25\text{ K}$ ($0.5\text{ eV}$; Morel–Anderson cutoff-invariant at $\omega_c'=10\omega_{\max}$ to $\le 1.41\text{ K}$ / $1.80\%$) across **all three** archived $\alpha^2 F$ broadenings (`a2F.dos2`, `a2F.dos6`, `a2F.dos10`) at $\mu^*=0.10$ and elevated $\mu^*=0.16$ (motivated by *ab initio* RPA $\mu^*$ enhancement in hydrides, Bozier & Pickard 2026; plus exact rank-1 secular $\mu^*_{\text{crit}}$ for $T_c=20\text{ K}$) across all 50/53 DFPT-tested Cerqueira multinaries yields:
- **Counts below $20\text{ K}$ at $\mu^*=0.16$:** `dos2`: **4/50** (`Mg2NiH6`, `Li2AuH2`, `Na3Pd2H9`, `AlHgH3`); `dos6`: **11/50**; `dos10`: **19/50**.
- **Of the 11 `dos6` dropouts, ONLY 3/11 remain strictly below $20\text{ K}$ at ALL THREE broadenings (`dos2`, `dos6`, AND `dos10`)**, while **8/11 are broadening-sensitive** (exceeding $20\text{ K}$ at `dos2` or `dos10`):

| Phase (`agm_id`) | `dos2` $T_c(0.10/0.16)$ ($\mu^*_{\text{crit}}$) | `dos6` $T_c(0.10/0.16)$ ($\mu^*_{\text{crit}}$) | `dos10` $T_c(0.10/0.16)$ ($\mu^*_{\text{crit}}$) | Three-Broadening Verdict ($\mu^*=0.16$) |
| :--- | :---: | :---: | :---: | :--- |
| **`Li2AuH2`** (`agm002153052`) | $25.3 / \mathbf{17.9}$ ($0.141$) | $20.7 / \mathbf{14.3}$ ($0.106$) | $15.1 / \mathbf{9.8}$ ($0.062$) | **ALL-3 $< 20\text{ K}$ (broadening-robust)** |
| **`Na3Pd2H9`** (`agm005611460`) | $26.5 / \mathbf{18.3}$ ($0.145$) | $24.1 / \mathbf{16.1}$ ($0.127$) | $17.0 / \mathbf{10.4}$ ($0.081$) | **ALL-3 $< 20\text{ K}$ (broadening-robust)** |
| **`AlHgH3`** (`agm002493244`) | $28.5 / \mathbf{19.5}$ ($0.156$) | $24.9 / \mathbf{16.7}$ ($0.133$) | $25.8 / \mathbf{17.4}$ ($0.139$) | **ALL-3 $< 20\text{ K}$ (broadening-robust)** |
| `Mg2NiH6` (`agm002153625`) | $25.5 / \mathbf{15.8}$ ($0.131$) | $25.5 / \mathbf{15.9}$ ($0.131$) | $32.8 / 22.0$ ($0.174$) | Broadening-sensitive ($>20\text{ K}$ at `dos10`) |
| `Na2CdCuH6` (`agm004928403`) | $33.7 / 23.8$ ($0.190$) | $24.7 / \mathbf{16.1}$ ($0.130$) | $22.3 / \mathbf{14.1}$ ($0.114$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| `Ga2OsH6` (`agm005683659`) | $28.0 / 21.2$ ($0.174$) | $22.9 / \mathbf{17.3}$ ($0.127$) | $21.0 / \mathbf{15.8}$ ($0.109$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| `Na2PdIrH6` (`agm004930563`) | $39.5 / 30.5$ ($0.270$) | $25.1 / \mathbf{18.0}$ ($0.140$) | $19.4 / \mathbf{13.2}$ ($0.095$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| `Zr2HfH8` (`agm005945812`) | $27.0 / 21.0$ ($0.173$) | $23.6 / \mathbf{18.2}$ ($0.137$) | $24.3 / \mathbf{18.7}$ ($0.143$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| `K2AgCdH6` (`agm004928433`) | $40.3 / 30.0$ ($0.250$) | $27.1 / \mathbf{19.0}$ ($0.152$) | $24.9 / \mathbf{17.2}$ ($0.135$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| `PbOsH3` (`agm002493550`) | $37.0 / 26.6$ ($0.216$) | $28.2 / \mathbf{19.7}$ ($0.157$) | $18.2 / \mathbf{12.3}$ ($0.087$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| `CsBePtH6` (`agm005096309`) | $40.3 / 31.4$ ($0.284$) | $27.0 / \mathbf{19.9}$ ($0.159$) | $22.4 / \mathbf{16.1}$ ($0.120$) | Broadening-sensitive ($>20\text{ K}$ at `dos2`) |
| *Auxiliary (NOT in catalog):*<br>$Pm\bar{3}m$ `NaPdH3` (`agm002496294`) | $57.9 / 40.9$ ($0.276$) | $7.3 / 2.5$ ($0.031$) | $3.7 / 0.0$ ($0.003$) | *Separate on-hull SG 221 polymorph; catalog `NaPdH3` (`agm003068400`, SG 227) has NO DFPT* |

- **Additional 9/50 `dos10`-only dropouts** ($T_c(0.16) \ge 20\text{ K}$ at `dos2` & `dos6`, $< 20\text{ K}$ at `dos10`): `Al2MnH6` ($64.0/30.1/13.9\text{ K}$), `Pb2CuRuH6` ($43.3/22.6/14.1$), `K2HgAuH6` ($37.6/24.6/15.0$), `Na2CuH6` ($29.3/22.7/16.6$), `Na2MgCuH6` ($30.3/23.4/17.0$), `K2AlCdH6` ($27.4/21.3/18.2$), `Al2ReH6` ($53.3/29.6/19.1$), `TiHMg3` ($43.0/26.1/19.1$), and `Na2AuH6` ($32.8/25.4/19.9\text{ K}$). By contrast, `Mg2RhH6` ($73.7/40.6/23.1\text{ K}$), `Al2TcH6` ($64.7/39.3/26.6\text{ K}$), `Mg2IrH6` ($98.7/47.4/25.1\text{ K}$), `Mg2PtH6` ($103.7/72.9/76.4\text{ K}$), and `KInH3` ($43.5/62.2/56.8\text{ K}$) stay $>20\text{ K}$ across all three broadenings.
- **Explicit correction:** In Revision 1, Result 2 mistakenly listed the auxiliary on-hull $Pm\bar{3}m$ $\text{NaPdH}_3$ polymorph (`agm002496294`) inside the parenthetical of the 11 catalog dropouts. Here we verify by exact `agm_id` assertion that catalog `NaPdH3` (`agm003068400`, SG 227) has **no DFPT data** and `agm002496294` is strictly an auxiliary competing polymorph outside the 53-entry catalog.

### 3. Track 1: Single-Crossing Volume-Turnover No-Go Criterion and Dual 50 GPa EOS Calibration

Consider forming candidate $C$ from its 0 GPa raw decomposition facet $\sum_i w_i S_i + \nu_{\text{H}}\text{H} \to C$ ($\nu_{\text{H}} \ge 0$). Its reaction Gibbs free energy at $(P,T)$ is
$$\Delta G_{\text{rxn}}(P,T) = E_{\text{hull}}^{\text{raw}}(0) + \int_0^P \Delta V_{\text{solids}}(P')\,dP' - \nu_{\text{H}}\,\Delta\mu_{\text{H}}(P,T), \qquad \Delta V_{\text{solids}}(P) \equiv V_C(P) - \sum_i w_i V_i(P),$$
where $\Delta\mu_{\text{H}}(P,T)$ uses the analytical Joubert (2010) real-gas/fluid $\text{H}_2$ EOS (Hagelstein 2015, Table 4, Eqs. 5 & 19; $T\to 0$ fallback via the Loubeyre *et al.* 1996 solid-$\text{H}_2$ Vinet EOS; $v_{\text{H}}(P,T) = \partial\Delta\mu_{\text{H}}/\partial P > 0$ verified against finite differences to $<10^{-5}\text{ \AA}^3/\text{H}$, with $\mu_{\text{H}}^{\text{ideal}}(1\text{ bar}, 300\text{ K}) = -159.24\text{ meV/H}$ and $\mu_{\text{H}}^{\text{ideal}}(1\text{ bar}, 77\text{ K}) = -26.06\text{ meV/H}$). Its pressure derivative is $\partial_P \Delta G_{\text{rxn}} = \Delta V_{\text{rxn}}(P,T) \equiv \Delta V_{\text{solids}}(P) - \nu_{\text{H}}\,v_{\text{H}}(P,T)$.

**Proposition (Single-Crossing Volume-Turnover No-Go Criterion):** Because compressible solids have pressure-dependent $\Delta V_{\text{solids}}(P)$, $\Delta V_{\text{solids}}(P) > 0$ and $\partial_P v_{\text{H}}(P,T) < 0$ alone do **not** guarantee convexity or a unique global minimum, since $\partial_P^2 \Delta G_{\text{rxn}} = \Delta V_{\text{solids}}'(P) - \nu_{\text{H}}\partial_P v_{\text{H}}$ can turn negative at high $P$ when $\Delta V_{\text{solids}}'(P) < 0$. The exact sufficient condition on $[0, P_{\max}]$ is **single-crossing (quasiconvexity)**:
> Suppose there exists $P^* \in [0, P_{\max}]$ such that $\Delta V_{\text{rxn}}(P,T) \le 0$ for all $P \in [0, P^*]$ and $\Delta V_{\text{rxn}}(P,T) \ge 0$ for all $P \in [P^*, P_{\max}]$ (equivalently, $\Delta V_{\text{rxn}}(\cdot, T)$ changes sign at most once on $[0, P_{\max}]$, from $-$ to $+$). *(Strict convexity $\partial_P \Delta V_{\text{rxn}} > 0$ is stronger and holds automatically for rigid solids $\Delta V_{\text{solids}}' \equiv 0$ when $\nu_{\text{H}}>0$.)* Then $\Delta G_{\text{rxn}}(\cdot, T)$ is unimodal on $[0, P_{\max}]$ and attains its minimum on $[0, P_{\max}]$ at $P^*$; hence $\Delta G_{\text{rxn}}(P^*,T) > 0$ guarantees $\Delta G_{\text{rxn}}(P,T) > 0$ for all $P \in [0, P_{\max}]$. Global $[0,\infty)$ non-stabilizability additionally requires $\Delta V_{\text{rxn}}(P,T) \ge 0$ for all $P \ge P^*$.

**Dual 50 GPa BM2 calibration & cation-class Zen volume bounds:**
- **In-sample BM2 calibration (known $V_{50}$):** Across all **12 persistent MatPES hydrides**, BM2 ($K'=4$) with exact $K_0(V_0,V_{50})$ achieves **$\text{MAE} = 6.7\text{ meV/at}$** ($\text{RMSE} = 10.0$, $\max = 28.0\text{ meV/at}$ on LiH), and **$\text{MAE} = 14.1\text{ meV/at}$** across 5 cross-database hydrides ($\text{Mg}_2\text{IrH}_6$ $-20.0$, $\text{Mg}_2\text{NiH}_6$ $-16.3$, $\text{Mg}_2\text{PtH}_4$ $-18.9$, $\text{Al}_2\text{MnH}_6$ $-9.1$, $Pm\bar{3}m$ $\text{NaPdH}_3$ $+6.1\text{ meV/at}$).
- **Out-of-sample $K_V^{\text{DFPT}} \to 50\text{ GPa}$ benchmark (unknown $V_{50}$):** Replacing $K_{\text{fit}}$ with 0 GPa QE DFPT acoustic $K_V^{\text{DFPT}}$ across the same 5 cross-database hydrides yields **$\text{MAE} = 50.0\text{ meV/at}$** ($\text{Mg}_2\text{IrH}_6$ $-99.4$, $\text{Mg}_2\text{PtH}_4$ $-47.2$, $\text{Mg}_2\text{NiH}_6$ $-42.7$, $Pm\bar{3}m$ $\text{NaPdH}_3$ $+47.6$, $\text{Al}_2\text{MnH}_6$ $+13.0\text{ meV/at}$). **Any high-pressure BM2 stabilization or closure margin smaller than $\sim 50\text{ meV/at}$ without direct finite-pressure DFT must therefore be treated symmetrically as EOS-unresolved.**
- **84-hydride MatPES 50 GPa Zen bounds:** Global $V_{50}/V_{50}^{\text{Zen}} \in [0.836, 1.090]$ (median $0.923$): **K/Rb/Cs** ($n=12$) $[0.990, 1.090]$ (median $1.039$); **Na** ($n=13$) $[0.894, 0.968]$ ($0.926$); **Li** ($n=8$) $[0.847, 0.941]$ ($0.881$); **Mg/Ca/Sr/Ba** ($n=43$) $[0.836, 1.063]$ ($0.908$); **Other** ($n=8$) $[0.866, 0.961]$ ($0.940$).

**Live audit of the Single-Crossing Criterion across all 53 multinaries ($300\text{ K}$, $[0, 150\text{ GPa}]$):**
- **Rigid solids:** **18/53** non-stabilizable; **18/18** single-crossing, **0/53** non-monotonic $\Delta V_{\text{rxn}}$ (strict global $[0,\infty)$ No-Go).
- **Nominal BM2 (global `0.836` Zen floor):** **37/53** non-monotonic $\Delta V_{\text{rxn}}(P)$; **26/53** non-stabilizable on $[0, 150\text{ GPa}]$, of which **25/26** satisfy single-crossing, while **1/26 (`Na2AuH4`)** violates single-crossing with two sign changes ($-\to +\to -$): local min $+67.1\text{ meV/at}$ at $10.6\text{ GPa}$, local max $+68.5\text{ meV/at}$ at $26.4\text{ GPa}$, $+52.1\text{ meV/at}$ at $150\text{ GPa}$, and BM2 zero-crossing at $222.0\text{ GPa}$.
- **Adversarial softness bracket ($0.70 K_0^{\text{cand}} / 1.30 K_0^{\text{fac}}$):** **3/53** (`K2AlCdH6`, `Li2CuGaH6`, `Na2MgCuH6`, all 3/3 single-crossing) remain non-stabilizable.

Because we **stop eliminating phases on unconfirmed WS8 Fourier-interpolation flags and broadening-sensitive `dos6` cutoffs**, **all 27/53 non-No-Go multinaries** advance to the Stage-3 full-hull $0\text{--}50\text{ GPa}$ audit (alongside an explicit full-hull verification of the 3 relabeled WS8-flagged No-Go phases `TiHMg3`, `Rb2AlHgH6`, `Na2MgCuH6`). Three catalog phases appear directly on the exact MatPES 50 GPa DFT hull (`hull_matpes_p050`): `Mg2IrH6` (`agm002153623`, pseudo-hull $-137.4\text{ meV/at}$ below `MgH2+H2+MgH2Ir`, though `m50` omits $Fm\bar{3}m$ `Mg2IrH7`), `Al2MnH6` (`agm002374192`, pseudo-hull **$-46.4\text{ meV/at}$** below `0.889 MnAl2H5 + 0.111 H2`; `m50` also omits `Al2MnH7`, though unlike negative-$U$ `Mg2IrH6`, positive-$U$ `Al2MnH6` still beats `0.5 Al2MnH5 + 0.5 Al2MnH7(225)` in BM2 at $-13.3\text{ meV/at}$ for $K_{\text{fit}}=126.7\text{ GPa}$), and `Mg2NiH6` (`agm082052020`, SG 225 twin of `agm002153625`, pseudo-hull **$-12.0\text{ meV/at}$** below `0.167 MgH2 + 0.056 H2 + 0.778 Mg3Ni2H9`).

### 4. Track 3: Full-Hull $0\text{--}50\text{ GPa}$ Audit, Named-Example & $\text{Al}_2\text{ReH}_6$ Sensitivity, $R\bar{3}m$ $X_2M\text{H}_7$ Comparison, and Complete 27-Phase Accounting

For every non-No-Go candidate we solve the full multi-phase Gibbs convex hull over $P \in [0.5, 50.0\text{ GPa}]$ at $300\text{ K}$ and $1000\text{ K}$ against all adduct-free `hull_pbe25` phases, `extra_pbe25_phases`, pure $\text{H}_2$ (Joubert EOS), and all formation-enthalpy-aligned `hull_matpes_p050` competitors (excluding self and cross-ID same-phase twins) propagated backward via both BM2 and the exact EOS-free concavity upper bound $H_{\text{eq}}(P) \le H(50) - (50-P)V(50)$.

#### 4.1 Bulk-Modulus Sensitivity of All Three Named PC-006556 Examples

1. **$\text{Mg}_2\text{IrH}_6$ (`agm002153623`, *bulk-modulus-sensitive / marginally bypassed*):** EOS-independent $P=0$ curvature is $U_{\text{eff}}^{\text{FCC}} = -0.2131\text{ eV/H}$ ($0\text{ GPa}$ disproportionation margin $+11.8\text{ meV/at}$). Consistent equal or DFPT-scaled moduli give closed margins ($+5.7\text{ to }+17.3\text{ meV/at}$ at $1000\text{ K}$, well inside the $50.0\text{ meV/at}$ out-of-sample EOS MAE), whereas pairing DFPT moduli for $\text{Mg}_2\text{IrH}_5$ (`agm006138393`, $53.7\text{ GPa}$) and $\text{Mg}_2\text{IrH}_6$ ($62.8\text{ GPa}$) with MatPES-like $K_7^{\text{FCC}}=84.0\text{ GPa}$ opens a window across $[29.6,50.0]\text{ GPa}$ ($-8.3\text{ meV/at}$ topotactically; $-19.1\text{ meV/at}$ over $[29.5,50.0]\text{ GPa}$ full-hull). Negative $P=0$ curvature, unfavorable harmonic ZPE ($+103.0\text{ meV/H}$), steepest 1-bar outgassing ($-813.7\text{ meV/H}$), and experimental conversion of $\text{Mg}_2\text{IrH}_5 \to Fm\bar{3}m\;\text{Mg}_2\text{IrH}_7$ near $40\text{ GPa}$ (Sinha *et al.* 2026) disfavor high-$P$ synthesis, while BM2 extrapolation alone does not strictly obstruct it.

| $\text{Mg}_2\text{IrH}_6$ pairing $(K_5, K_6, K_7^{\text{FCC}})$ (GPa) | Topo $\min\Delta G$ 300/1000 K (meV/at) | Topo 1000 K window | Full-hull @ 1000 K (meV/at) |
| :--- | :---: | :---: | :---: |
| Previous script (`65.0`, `83.9`, `84.0`) | $+13.3 / +17.3$ | None | $+17.3$ (Closed) |
| **DFPT H5/H6 + MatPES H7 (`53.7`, `62.8`, `84.0`)** | **$+2.3 / -8.3$** | **$[29.6, 50.0]$** | **$-19.1$ ($[29.5, 50.0]$)** |
| Consistent DFPT-scale (`53.7`, `62.8`, `62.8`) | $+11.4 / +13.1$ | None | $+13.0$ (Closed) |
| DFPT + stiffer H7 (`53.7`, `62.8`, `70.0`) | $+8.8 / +7.5$ | None | $+5.7$ (Closed) |
| Equal stiffness (`83.9`, `83.9`, `83.9`) | $+7.7 / +5.9$ | None | $+10.0$ (Closed) |
| Rigid solids ($\infty, \infty, \infty$) | $+7.2 / +5.0$ | None | — |

2. **$\text{Mg}_2\text{PtH}_6$ (`agm002154264`, *bulk-modulus-sensitive at high $P$, strongly off-hull at $0\text{ GPa}$*):** Sits $+207.6\text{ meV/at}$ above raw PBE 2025 `MgH2 + Mg4Pt3H3 + H2` ($\sim 220\text{ meV/at}$ in Lu *et al.* 2025) and $+140.5\text{ meV/at}$ above insulating $P2_1/c$ ($E_g=1.85\text{ eV}$, $P_{\text{poly}}=18.5\text{--}24.4\text{ GPa}$). Against $I4/mmm$ $\text{Mg}_2\text{PtH}_4$ + $\text{H}_2$, DFPT $K_V=56.85\text{ GPa}$ gives $-24.7 / +9.7\text{ meV/at}$ ($K_4=101.8$), $-10.0 / +24.3\text{ meV/at}$ ($K_4=87.9$ MatPES-fit), and $+12.0 / +46.4\text{ meV/at}$ ($K_4=79.8$ consistent DFPT)—all within or near the $50.0\text{ meV/at}$ out-of-sample EOS MAE; only stiffer Group-9/10 moduli ($K_6=65\text{--}80\text{ GPa}$) give strong closure ($+28.7\text{ to }+85.7$ at $300\text{ K}$, $+63.1\text{ to }+120.1\text{ meV/at}$ at $1000\text{ K}$).
3. **$\text{KInH}_3$ (`agm002490653`, *strongly obstructed for $K_0\ge 30\text{ GPa}$, explicit softness threshold near $25\text{ GPa}$*):** At DFPT $K_V=30.0\text{ GPa}$ ($V_{50}/V_{50}^{\text{Zen}}=1.032$, matching the K/Rb/Cs-hydride median $1.039$), $\min\Delta G = +32.0\text{ to }+50.1$ ($300\text{ K}$) / $+97.3\text{ to }+98.6\text{ meV/at}$ ($1000\text{ K}$) across `soft`/`real`/`stiff` competitor brackets (full-hull BM2 $+68.0/+125.2\text{ meV/at}$, exact concavity upper bound $+4.7/+90.1\text{ meV/at}$, $+118.1\text{ meV/at}$ at exact MatPES 50 GPa). Softening below $K_0 = 25.0\text{ GPa}$ ($V_{50}/V_{50}^{\text{Zen}} = 0.983 < 0.990$ K-hydride floor) narrows $\min\Delta G$ to $+3.7\text{ meV/at}$ and flips negative at $20.0\text{ GPa}$ ($-140.3\text{ meV/at}$).

#### 4.2 Group-7 vs. Group-9 $X_2M\text{H}_6$: Explicit $R\bar{3}m$ $X_2M\text{H}_7$ Comparison & Unresolved $\text{Al}_2\text{ReH}_6$ EOS Sensitivity

Applying the **$50.0\text{ meV/at}$ out-of-sample EOS uncertainty standard symmetrically** to all five $X_2M\text{H}_6$ systems separates **directly confirmed high-pressure stability** ($\text{Mg}_2\text{RhH}_6$ by experiment + finite-$P$ DFT in Wu *et al.* 2026; $\text{Al}_2\text{MnH}_6$ on the exact MatPES 50 GPa DFT hull) from **EOS-extrapolated / unresolved high-pressure windows** ($\text{Al}_2\text{ReH}_6$, $\text{Al}_2\text{TcH}_6$, $\text{Mg}_2\text{IrH}_6$, and the below-$50\text{ GPa}$ onset of $\text{Al}_2\text{MnH}_6$):

| Phase ($Fm\bar{3}m$) | $U_{\text{eff}}^{\text{FCC}}$ (eV/H) | $R\bar{3}m$ $\Delta V_{6\to 7}$ / $P_{R\bar{3}m\to\text{FCC}}$ / destab 300,1000 K | Full-Hull 300 K / 1000 K BM2 Windows & $\min\Delta G$ (meV/at) | $\Delta G_{\text{out}}(1\text{ bar})$ 77/300 K (meV/H) | $T_c^{\text{El}}(\mu^*=0.16)$ `d2/d6/d10` (K) | High-$P$ Stability Status |
| :--- | :---: | :---: | :--- | :---: | :---: | :--- |
| **$\text{Mg}_2\text{RhH}_6$** (Priority #1) | $+0.2602$ | $+28.05$ / $7.6$ / $>3.9, 1.4$ | DFPT `65.6`: $[9.5,50]$ ($-29.4$) / $[15.0,50]$ ($-29.4$)<br>Grp-9 `80`: $[10.5,47]$ ($-17.2$) / $[18.0,47]$ ($-16.3$)<br>Wu exp `96.1/83.5`: $[12.0,35.5]$ ($-11.9$) / $[25.0,35.5]$ ($-4.4$) | $-478.4$ / $-611.6$ | **$73.7 / 40.6 / 23.1$** | **CONFIRMED experimentally ($30\text{--}74\text{ GPa}$, Wu *et al.* 2026)** |
| **$\text{Al}_2\text{MnH}_6$** (Priority #2) | $+0.1733$ | $+16.20$ / $21.2$ / $>18.6, 14.9$ | MatPES-fit `126.7`: $[20.5,50]$ ($-13.3$) / $[27.5,50]$ ($-13.3$)<br>DFPT `144.6`: $[22.5,50]$ ($-5.3$) / $[32.0,50]$ ($-4.4$) | $-604.7$ / $-737.9$ | $64.0 / 30.1 / 13.9$ | **CONFIRMED at 50 GPa (exact MatPES-50 on-hull, pseudo $-46.4\text{ meV/at}$); below-50 GPa onset EOS-unresolved** |
| **$\text{Al}_2\text{ReH}_6$** (Top 0 GPa candidate; **HP UNRESOLVED**) | **$+0.3312$** | $+15.75$ / $16.5$ / $>14.9, 11.0$ | DFPT `128.6`: $[13.5,28.0]$ ($-16.7$) / $[21.5,28.0]$ ($-8.0$)<br>Tab `extra` $K$: $[13.5,44.0]$ ($-20.7$) / $[21.5,44.0]$ ($-14.3$)<br>Soft H6 (`-20%`): $[12.5,50.0]$ ($-24.7$) / $[20.0,50.0]$ ($-21.6$)<br>**Stiff H6 (`+20%`): $[14.0,21.5]$ ($-11.2$) / CLOSED ($+1.8$)**<br>**Stiff `150` vs `110`: $[14.0,19.0]$ ($-7.3$) / CLOSED ($+6.4$)** | **$-337.5$ / $-470.7$** | $53.3 / 29.6 / 19.1$ | **UNRESOLVED pending direct finite-$P$ DFT** (margins $8\text{--}21\text{ meV/at} \ll 50\text{ meV/at}$ EOS MAE; closes under $+20\%$ stiffening) |
| $\text{Al}_2\text{TcH}_6$* | $+0.1978$ | $+15.29$ / $16.4$ / $>16.2, 11.9$ | DFPT `134.1`: $[15.5,19.5]$ ($-5.1$) / Closed ($+9.3$)<br>Tab `extra` $K$: $[15.5,23.0]$ ($-7.5$) / Closed ($+3.8$) | $-409.5$ / $-542.7$ | $64.7 / 39.3 / 26.6$ | **UNRESOLVED** (within $50\text{ meV/at}$ EOS MAE; radioactive Tc) |
| $\text{Mg}_2\text{IrH}_6$ | $-0.2131$ | $+27.88$ / $8.9$ / $>8.2, 6.1$ | Bulk-modulus-sensitive: $-19.1\text{ to }+17.3$ @ $1000\text{ K}$ (§4.1) | $-680.5$ / $-813.7$ | $98.7 / 47.4 / 25.1$ | **UNRESOLVED by BM2 alone**; bypassed to $\text{Mg}_2\text{IrH}_7$ in exp. (Sinha *et al.* 2026) |

*\*Radioactive Tc.* Why are **$\text{Al}_2\text{ReH}_6$'s pressure windows explicitly unresolved**? Unlike $\text{Mg}_2\text{RhH}_6$ (synthesized experimentally at $30\text{--}74\text{ GPa}$) and $\text{Al}_2\text{MnH}_6$ (directly on the exact MatPES 50 GPa DFT hull), neither $\text{Al}_2\text{ReH}_6$ nor $\text{Al}_2\text{ReH}_5$/$\text{Al}_2\text{ReH}_7$ has direct finite-pressure DFT in `hull_matpes_p050`. All nominal BM2 margins for $\text{Al}_2\text{ReH}_6$ ($-8.0\text{ to }-20.7\text{ meV/at}$) are $2.4\times\text{--}6.3\times$ smaller than our $50.0\text{ meV/at}$ out-of-sample DFPT-$K_V \to 50\text{ GPa}$ EOS MAE—the exact same regime in which we treat $\text{Mg}_2\text{IrH}_6$ ($-19.1\text{ to }+17.3\text{ meV/at}$) as unresolved—and a modest $+20\%$ relative stiffening of $\text{Al}_2\text{ReH}_6$ ($154.3$ vs $128.6\text{ GPa}$) already closes its $1000\text{ K}$ full-hull window ($+1.8\text{ meV/at}$). Thus, while $\text{Al}_2\text{ReH}_6$ remains the top EOS-independent $0\text{ GPa}$ target (highest $U_{\text{eff}}^{\text{FCC}}=+0.3312\text{ eV/H}$, lowest 1-bar outgassing $-337.5\text{ meV/H}$ at $77\text{ K}$, exothermic solid-state $2\text{AlH}_3+\text{Re}$ above $1.76\text{ GPa}$ giving $-138.9\text{ meV/at}$ at $25\text{ GPa}$), direct finite-pressure DFT of the Al–Re–H convex hull at $10\text{--}45\text{ GPa}$ is required before experimental synthesis is warranted. By contrast, cryogenic ($\le 77\text{ K}$) decompression of already-synthesized $\text{Mg}_2\text{RhH}_6$ (reducing 1-bar outgassing by $+133.18\text{ meV/H}$ from $-611.6$ to $-478.4\text{ meV/H}$, with $T_c(0.16)>20\text{ K}$ across all three broadenings) and solid-state $2\text{AlH}_3+\text{Mn}\to\text{Al}_2\text{MnH}_6$ at $50\text{ GPa}$ (exact MatPES-50 $\Delta H=-303.6\text{ meV/at}$, $\Delta V=-3.25\text{ \AA}^3/\text{f.u.}$, noting `m50` omits $\text{Al}_2\text{MnH}_7$ while positive $U_{\text{eff}}^{\text{FCC}}=+0.1733\text{ eV/H}$ keeps closed-stoichiometry disproportionation uphill in BM2, and Mn-$3d$ spin fluctuations plus `dos10` $13.9\text{ K}$ sensitivity remain open) do not depend on BM2 extrapolation for high-pressure stability against the MatPES-50 hull.

#### 4.3 Complete $0\text{--}50\text{ GPa}$ Full-Hull Audit of All 20 Remaining Non-No-Go Phases (Plus 3 WS8-Flagged No-Go Cross-Checks)

Because ZERO phases are eliminated by unconfirmed WS8 interpolation flags or broadening-sensitive `dos6` cutoffs, all **20 remaining non-No-Go phases** (the 12 previously audited, plus the 3 relabeled WS8 non-No-Go phases `Cs2NaSnH6`, `Pb2CuRuH6`, `K2InCuH6`, plus the 5 `dos6`-dropout non-No-Go phases `Li2AuH2`, `Na3Pd2H9`, `AlHgH3`, `Mg2NiH6`, `Ga2OsH6`) are live-computed across $0\text{--}50\text{ GPa}$ at $300\text{ K}$ and $1000\text{ K}$ (for all 20 except `Mg2NiH6`, direct 50 GPa DFT and $X_2M\text{H}_7$ competitors are absent from the bundle):

| Phase | $E_{\text{hull}}^{50}(0\text{ K})$ (meV/at) | Global-Zen $K$ (GPa): 300 K / 1000 K (meV/at) | Exact Concavity Bound @ 1000 K | Class-Median $K$: 1000 K (meV/at) | Verified Status & Flags |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `K2HgAuH6` | $-415.2$ | `16.7`: $-307.9 / -307.9$ ($[14.0,50]$) | $-307.9$ | `37.2`: $+66.9$ | **EOS-sensitive / unresolved** (needs direct 50 GPa DFT) |
| `Na2AuH6` | $-83.9$ | `23.3`: $-83.9 / -77.7$ ($[34.5,50]$) | $-77.7$ | `34.3`: $+89.1$ | **EOS-sensitive / unresolved** (needs direct 50 GPa DFT) |
| `Ga2OsH6` | $-80.3$ | `50.7`: $-117.2 / -14.2$ ($[48.0,50]$) | $-14.2$ | `88.5`: $+141.6$ | **EOS-sensitive / unresolved**; $K_V=-17.2/-14.9\text{ GPa}$, `d6`-sens $T_c(0.16)=21.2/17.3/15.8\text{ K}$, ins. poly |
| `K2InCuH6` | $-43.8$ | `39.1`: $-33.6 / -32.5$ ($[21.0,50]$) | $-66.3$ | `47.4`: $+24.9$ | **EOS-sensitive / unresolved**; unconfirmed WS8 flag ($-179.2/-156.6$), ins. poly ($+3.5$) |
| `K2LiCuH6` | $-43.1$ | `21.1`: $-43.1 / -43.1$ ($[36.0,50]$) | $-43.1$ | `34.2`: $+148.5$ | **EOS-sensitive / unresolved** (needs direct 50 GPa DFT) |
| `Mg2PdH6` | $-34.6$ | `61.0`: $-12.6 / +21.7$ (Closed) | $+21.7$ | `91.9`: $+122.1$ | **Closed @ 1000 K (margin $<50\text{ meV/at}$ EOS error); DFPT UNTESTED** ($+99.8$ ins. poly) |
| `Ga2RuH6` | $-18.4$ | `50.5`: $-7.1 / +55.4$ (Closed) | $+55.4$ | `88.0`: $+209.1$ | **Closed @ 1000 K / EOS-sens @ 300 K**; WS8 flag ($-16.8/-24.8$), $K_V=-1.8/+0.9$, ins. poly |
| `Na3Pd2H9` | $-8.0$ | `33.6`: $+3.4 / +3.4$ (Closed) | $+3.4$ | `41.6`: $+87.5$ | **Closed (all brackets; $+3.4$ within EOS error); ALL-3 $<20\text{ K}$** ($18.3/16.1/10.4\text{ K}$) |
| `Mg2NiH6` | **$0.0$** (`on50`) | `78.4` (`K_fit`): $-31.4 / -22.8$ ($[30,50]$) | $-45.9$ | `110.2`: $+35.4$ | **ON exact MatPES-50 hull (pseudo $-12.0$)**; marginal `d6`-sens $T_c(0.16)=15.8/15.9/22.0\text{ K}$ |
| `Cs2NaSnH6` | $+0.8$ | `19.5`: $+83.4 / +122.2$ | $+103.5$ | `23.5`: $+148.3$ | **Closed across all tested brackets**; unconfirmed WS8 flag ($-237.3/-139.6$) |
| `Pb2CuRuH6` | $+45.0$ | `82.6`: $+33.0 / +77.6$ | $+77.6$ | `82.6`: $+77.6$ | **Closed across all tested brackets**; unconfirmed WS8 flag ($-24.8/-19.9$) |
| `Li2AuH2` | $+71.9$ | `42.8`: $+71.9 / +78.3$ | $+77.5$ | `43.5`: $+84.6$ | **Closed across all tested brackets; ALL-3 $<20\text{ K}$** ($17.9/14.3/9.8\text{ K}$) |
| `Mg2SrPtH8` | $+71.9$ | `39.8`: $+122.3 / +127.8$ | $+127.8$ | `40.7`: $+129.7$ | **Closed across all tested brackets** |
| `Na2AgH6` | $+78.2$ | `22.7`: $+78.2 / +79.3$ | $+79.3$ | `33.3`: $+244.4$ | **Closed across all tested brackets** |
| `Mg2BaPtH8` | $+87.4$ | `38.8`: $+113.9 / +140.4$ | $+140.4$ | `38.8`: $+140.4$ | **Closed across all tested brackets** |
| `Li2CuH6` | $+89.9$ | `32.5`: $+71.5 / +123.0$ | $+123.0$ | `40.0`: $+181.9$ | **Closed across all tested brackets** ($+140.7\text{ meV/at}$ ins. poly) |
| `K2InAgH6` | $+97.6$ | `43.6`: $+27.5 / +75.2$ | $+74.1$ | `43.6`: $+75.2$ | **Closed across all tested brackets** |
| `NaPdH3` (SG 227) | $+134.0$ | `35.9`: $+134.0 / +134.0$ | $+134.0$ | `42.7`: $+206.1$ | **Closed across all tested brackets** ($+187.5$ above $Pm\bar{3}m$); **DFPT UNTESTED** |
| `Na2SiPdH6` | $+191.2$ | `79.9`: $+113.9 / +113.9$ | $+74.0$ | `79.9`: $+113.9$ | **Closed across all tested brackets** |
| `AlHgH3` | $+364.8$ | `72.2`: $+317.5 / +317.5$ | $+238.1$ | `72.2`: $+317.5$ | **Closed across all tested brackets; ALL-3 $<20\text{ K}$** ($19.5/16.7/17.4\text{ K}$; ins. poly) |

Additionally, cross-checking the 3 relabeled WS8-flagged phases that already failed Nominal BM2 0 GPa-facet No-Go confirms all three are strongly closed in the full $0\text{--}50\text{ GPa}$ hull across all brackets: `TiHMg3` ($+319.1/+319.1\text{ meV/at}$), `Rb2AlHgH6` ($+134.6/+154.1\text{ meV/at}$; class median $+154.8$), and `Na2MgCuH6` ($+155.2/+155.2\text{ meV/at}$).

## Verification

All calculations are live-reproduced from scratch without network access by [verify.py](file:///workspace/submission/PC-006556/verify.py) (Python 3 stdlib + `numpy` + `scipy` only, `OPENBLAS_NUM_THREADS=1`) using the bundled raw CC-BY-4.0 DFT/DFPT dataset [pc6556_bundle.json.gz](file:///workspace/submission/PC-006556/data/pc6556_bundle.json.gz) (5.5 MB, loaded via `Path(__file__).resolve().parent / "data" / "pc6556_bundle.json.gz"`). Verified CWD-independent under `python3 -W error` from `/tmp`, `/workspace`, and `/workspace/submission/PC-006556` (exit code 0, runtime ~57–64 s). Complete verbatim stdout:

```text
================================================================================
PC-006556 OFFLINE VERIFICATION: 53 CERQUEIRA ET AL. (2024) MULTINARY HYDRIDES
================================================================================

[1] Stage-0 Convex Hull Baseline & Molecular-H2 Distortion Audit:
    Alexandria PBE 2025 pure-H2 shift: +152.341 meV/H (E_raw=-3.392078, E_corr=-3.239736 eV/H)
    Physisorbed molecular-H2 adducts (d_HH < 0.90 A): 40/40 on corrected hull -> 0/40 on raw hull (MatPES 0 GPa: 0/417)
    53/53 Multinaries: 43/53 H2-distorted (max +101.6 meV/at); 22/53 above same-comp polymorph (9/53 insulating)
    Cross-validation Raw PBE 2025 vs correction-free MatPES 0 GPa:
      Al2MnH6 : PBE25_corr=102.0 -> PBE25_raw=102.0 vs MatPES_0=103.5 meV/at (diff=+1.5)
      Al2ReH6 : PBE25_corr= 90.1 -> PBE25_raw=133.1 vs MatPES_0=132.1 meV/at (diff=-1.0)
      Al2TcH6 : PBE25_corr= 90.7 -> PBE25_raw=161.1 vs MatPES_0=154.7 meV/at (diff=-6.4)
      Mg2RhH6 : PBE25_corr= 49.7 -> PBE25_raw= 50.3 vs MatPES_0= 49.6 meV/at (diff=-0.7)
      Mg2IrH6 : PBE25_corr= 85.5 -> PBE25_raw= 85.5 vs MatPES_0= 87.1 meV/at (diff=+1.6)
      Mg2PtH6 : PBE25_corr=191.8 -> PBE25_raw=207.6 vs MatPES_0=204.6 meV/at (diff=-2.9)
      KInH3   : PBE25_corr=114.6 -> PBE25_raw=138.7 vs MatPES_0=146.0 meV/at (diff=+7.3)
      Mg2NiH6 : PBE25_corr= 93.1 -> PBE25_raw=116.9 vs MatPES_0=112.9 meV/at (diff=-4.1)
    Exact PBE 2025 raw 0 GPa facet of Mg2PtH6: 0.222 MgH2 + 0.370 Mg4(HPt)3 + 0.407 H2 (note Mg4(HPt)3 = Mg4Pt3H3, SG 10)

[2] Track 2 Exact QE DFPT Audit (live-recomputed across all 62 raw crystals):
    Completed 62 crystals in 18.1s | Max coarse DFPT error = 0.00592 cm^-1
    DFPT coverage: 50/53 multinaries present; UNTESTED (no DFPT, 3/53): [('Mg2PdH6', 'agm002153626'), ('NaPdH3', 'agm003068400'), ('Li2CuGaH6', 'agm004959278')]
    Computed coarse-grid DFPT stability: 0/50 tested multinaries (and 0/5 binaries) have any non-Gamma imaginary mode
      (lowest non-Gamma coarse frequency across all 50 multinaries = +8.7 cm^-1 on Ga2RuH6; binaries = +25.7 cm^-1)
    Unconfirmed WS8 Fourier-interpolation flags (<-20 cm^-1 under simple OR crystal ASR; NOT used to eliminate phases):
      Phase       agm_id        qgrid     |  raw_G  raw_nG | WS8_simp WS8_crys | q_min(simp)
      Cs2NaSnH6   agm002153654  [3, 3, 3] |  +18.0   +32.0 |   -237.3   -139.6 | [0.5, 0.5, 0.0]
      K2InCuH6    agm004929677  [3, 3, 3] |  -23.3   +61.8 |   -179.2   -156.6 | [0.5, 0.5, 0.5]
      TiHMg3      agm002495459  [3, 3, 3] |   +2.5   +22.5 |   -149.9    -53.1 | [0.5, 0.5, 0.0]
      Na2MgCuH6   agm004929626  [3, 3, 3] |  -38.0   +62.7 |    -55.8     -0.0 | [0.0, 0.5, 0.0]
      ZrH3        agm001282320  [4, 4, 4] |   -5.8   +41.5 |    -53.5    -53.4 | [0.375, 0.0, 0.0] [binary]
      Rb2AlHgH6   agm004984647  [3, 3, 3] |  +10.9   +19.5 |    -27.4     -0.0 | [0.25, 0.75, 0.5]
      Pb2CuRuH6   agm004927040  [3, 3, 3] |  -17.7   +27.6 |    -24.8    -19.9 | [0.125, 0.125, 0.875]
      Ga2RuH6     agm005683457  [3, 3, 3] |  -18.1    +8.7 |    -16.8    -24.8 | [0.125, 0.875, 0.0]
      Note: None of TiHMg3 (+2.5/+22.5), Cs2NaSnH6 (+18.0/+32.0), Rb2AlHgH6 (+10.9/+19.5), Pb2CuRuH6 (-17.7/+27.6)
            is below -20 cm^-1 on the computed 3x3x3 grid; K2InCuH6 (-23.3/+61.8) and Na2MgCuH6 (-38.0/+62.7) have
            negative raw values ONLY in pre-ASR Gamma translation modes, and Na2MgCuH6 & Rb2AlHgH6 vanish (0.0 cm^-1)
            under symmetric crystal ASR. Zero phases are eliminated by WS8 interpolation.
    Interpolated DFPT acoustic bulk-modulus flags K_V <= 0 (simple / crystal ASR; NOT used to suppress Stage-3 audit):
      Ga2RuH6   : K_V(simple) =   -1.8 GPa, K_V(crystal) =   +0.9 GPa
      Ga2OsH6   : K_V(simple) =  -17.2 GPa, K_V(crystal) =  -14.9 GPa
    Matsubara Migdal-Eliashberg audit across ALL THREE a2F broadenings (mu*=0.16; Morel-Anderson drift <= 1.41 K / 1.80%):
      Counts < 20 K among 50/53 DFPT-tested multinaries: dos2=4/50, dos6=11/50, dos10=19/50
      Of the 11 dos6 dropouts, ONLY 3/11 stay < 20 K at ALL THREE broadenings (dos2, dos6, dos10); 8/11 are broadening-sensitive:
      Phase        agm_id        | dos2 Tc10/16 (mc)  | dos6 Tc10/16 (mc)  | dos10 Tc10/16 (mc) | Class
      Li2AuH2      agm002153052  |  25.3/ 17.9 (0.141) |  20.7/ 14.3 (0.106) |  15.1/  9.8 (0.062) | ALL-3 < 20 K
      Mg2NiH6      agm002153625  |  25.5/ 15.8 (0.131) |  25.5/ 15.9 (0.131) |  32.8/ 22.0 (0.174) | BROADENING-SENSITIVE
      Na3Pd2H9     agm005611460  |  26.5/ 18.3 (0.145) |  24.1/ 16.1 (0.127) |  17.0/ 10.4 (0.081) | ALL-3 < 20 K
      Na2CdCuH6    agm004928403  |  33.7/ 23.8 (0.190) |  24.7/ 16.1 (0.130) |  22.3/ 14.1 (0.114) | BROADENING-SENSITIVE
      AlHgH3       agm002493244  |  28.5/ 19.5 (0.156) |  24.9/ 16.7 (0.133) |  25.8/ 17.4 (0.139) | ALL-3 < 20 K
      Ga2OsH6      agm005683659  |  28.0/ 21.2 (0.174) |  22.9/ 17.3 (0.127) |  21.0/ 15.8 (0.109) | BROADENING-SENSITIVE
      Na2PdIrH6    agm004930563  |  39.5/ 30.5 (0.270) |  25.1/ 18.0 (0.140) |  19.4/ 13.2 (0.095) | BROADENING-SENSITIVE
      Zr2HfH8      agm005945812  |  27.0/ 21.0 (0.173) |  23.6/ 18.2 (0.137) |  24.3/ 18.7 (0.143) | BROADENING-SENSITIVE
      K2AgCdH6     agm004928433  |  40.3/ 30.0 (0.250) |  27.1/ 19.0 (0.152) |  24.9/ 17.2 (0.135) | BROADENING-SENSITIVE
      PbOsH3       agm002493550  |  37.0/ 26.6 (0.216) |  28.2/ 19.7 (0.157) |  18.2/ 12.3 (0.087) | BROADENING-SENSITIVE
      CsBePtH6     agm005096309  |  40.3/ 31.4 (0.284) |  27.0/ 19.9 (0.159) |  22.4/ 16.1 (0.120) | BROADENING-SENSITIVE
    Additional 9/50 multinaries with Tc(0.16) >= 20 K at dos2 & dos6 but < 20 K at dos10:
      Al2MnH6      agm002374192  |  79.1/ 64.0 (0.590) |  41.0/ 30.1 (0.242) |  21.8/ 13.9 (0.112) | dos10-only < 20 K
      Pb2CuRuH6    agm004927040  |  55.2/ 43.3 (0.436) |  30.0/ 22.6 (0.189) |  19.2/ 14.1 (0.093) | dos10-only < 20 K
      K2HgAuH6     agm004930514  |  50.9/ 37.6 (0.301) |  35.0/ 24.6 (0.199) |  22.5/ 15.0 (0.117) | dos10-only < 20 K
      Na2CuH6      agm002153639  |  41.0/ 29.3 (0.231) |  32.7/ 22.7 (0.181) |  25.2/ 16.6 (0.133) | dos10-only < 20 K
      Na2MgCuH6    agm004929626  |  38.5/ 30.3 (0.286) |  30.4/ 23.4 (0.200) |  22.9/ 17.0 (0.127) | dos10-only < 20 K
      K2AlCdH6     agm004984504  |  34.0/ 27.4 (0.268) |  27.2/ 21.3 (0.177) |  23.8/ 18.2 (0.138) | dos10-only < 20 K
      Al2ReH6      agm002374193  |  65.8/ 53.3 (0.530) |  39.6/ 29.6 (0.248) |  27.4/ 19.1 (0.152) | dos10-only < 20 K
      TiHMg3       agm002495459  |  47.9/ 43.0 (0.600) |  29.7/ 26.1 (0.358) |  22.0/ 19.1 (0.139) | dos10-only < 20 K
      Na2AuH6      agm002153637  |  46.0/ 32.8 (0.251) |  36.8/ 25.4 (0.200) |  29.9/ 19.9 (0.159) | dos10-only < 20 K
    Auxiliary competing polymorph (NOT in 53-entry catalog; catalog NaPdH3 agm003068400 SG 227 has NO DFPT):
      NaPdH3(221)  agm002496294  |  57.9/ 40.9 (0.276) |   7.3/  2.5 (0.031) |   3.7/  0.0 (0.003) | AUXILIARY (on-hull SG 221)
    Flagship & Group-7/9 X2MH6 DFPT summary (K_V simple/crystal, ZPE, Tc(0.10) & Tc(0.16) across dos2/dos6/dos10):
      Mg2RhH6   : K_V= 65.6/ 67.1 GPa, ZPE=127.6 meV/at | Tc10= 89.9/ 53.7/ 33.6 | Tc16= 73.7/ 40.6/ 23.1 K
      Al2MnH6   : K_V=144.6/146.1 GPa, ZPE=137.3 meV/at | Tc10= 79.1/ 41.0/ 21.8 | Tc16= 64.0/ 30.1/ 13.9 K
      Al2ReH6   : K_V=128.6/128.7 GPa, ZPE=132.1 meV/at | Tc10= 65.8/ 39.6/ 27.4 | Tc16= 53.3/ 29.6/ 19.1 K
      Al2TcH6   : K_V=134.1/134.7 GPa, ZPE=128.1 meV/at | Tc10= 77.8/ 50.2/ 35.8 | Tc16= 64.7/ 39.3/ 26.6 K
      Mg2IrH6   : K_V= 62.8/ 63.4 GPa, ZPE=129.9 meV/at | Tc10=116.3/ 60.7/ 35.1 | Tc16= 98.7/ 47.4/ 25.1 K
      Mg2PtH6   : K_V= 56.8/ 57.8 GPa, ZPE=105.5 meV/at | Tc10=117.3/ 86.3/ 90.5 | Tc16=103.7/ 72.9/ 76.4 K
      KInH3     : K_V= 30.0/ 29.8 GPa, ZPE= 75.3 meV/at | Tc10= 54.5/ 74.3/ 68.7 | Tc16= 43.5/ 62.2/ 56.8 K
      Mg2NiH6   : K_V= 70.3/ 69.3 GPa, ZPE=127.1 meV/at | Tc10= 25.5/ 25.5/ 32.8 | Tc16= 15.8/ 15.9/ 22.0 K
    Auxiliary competing DFPT K_V: Mg2RhH5(agm005941475)=65.9, Mg2IrH5(agm006138393, v_pa=10.78)=53.7, Mg2PtH4(agm006408195)=79.8 GPa
    Exact harmonic ZPE reaction balance: Mg2RhH5->6 = -46.0 meV/H (favorable), Mg2IrH5->6 = +103.0 meV/H (unfavorable)

[3] Track 1 EOS Calibration, Zen Volume Bounds & Volume-Turnover No-Go Audit:
    In-sample MatPES 0->50 GPa BM2 calibration (12 persistent hydrides, known V50): MAE = 6.7, RMSE = 10.0, max = 28.0 meV/at
    Out-of-sample 0->50 GPa DFPT-K_V vs in-sample K_fit benchmark (5 hydrides on MatPES 50 GPa):
      Mg2IrH6    : K_fit= 83.9 vs K_DFPT= 62.8 GPa -> err(K_fit)= -20.0, err(K_DFPT)= -99.4 meV/at
      Mg2NiH6    : K_fit= 78.4 vs K_DFPT= 70.3 GPa -> err(K_fit)= -16.3, err(K_DFPT)= -42.7 meV/at
      Mg2PtH4    : K_fit= 87.9 vs K_DFPT= 79.8 GPa -> err(K_fit)= -18.9, err(K_DFPT)= -47.2 meV/at
      Al2MnH6    : K_fit=126.7 vs K_DFPT=144.6 GPa -> err(K_fit)=  -9.1, err(K_DFPT)= +13.0 meV/at
      NaPdH3(221): K_fit= 83.4 vs K_DFPT= 95.8 GPa -> err(K_fit)=  +6.1, err(K_DFPT)= +47.6 meV/at
    5-hydride cross-DB summary: MAE(K_fit) = 14.1 meV/at | MAE(K_DFPT) = 50.0 meV/at (max 99.4 meV/at)
    84 MatPES 50 GPa multinary hydrides: global V50/V50_Zen in [0.836, 1.090] (median 0.923)
      Cation class K/Rb/Cs     (n=12): [0.990, 1.090], median = 1.039
      Cation class Na          (n=13): [0.894, 0.968], median = 0.926
      Cation class Li          (n= 8): [0.847, 0.941], median = 0.881
      Cation class Mg/Ca/Sr/Ba (n=43): [0.836, 1.063], median = 0.908
      Cation class Other       (n= 8): [0.866, 0.961], median = 0.940
    Volume-Turnover No-Go & Single-Crossing Audit (300 K, P in [0, 150 GPa]):
      Rigid solids       : 18/53 No-Go | single-crossing=18/18 | non-monotonic dV_rxn=0/53 (global [0,inf) No-Go)
      Nominal BM2 (Zen)  : 26/53 No-Go | single-crossing=25/26 | non-monotonic dV_rxn=37/53
        -> Concrete multi-crossing counterexample: Na2AuH4 (dV_rxn crossings [(-1, 1), (1, -1)]: local min +67.1 @10.6 GPa, local max +68.5 @26.4 GPa, +52.1 @150 GPa, crosses 0 @ 222.0 GPa!)
      Adversarial (0.7/1.3):  3/53 No-Go (['K2AlCdH6', 'Li2CuGaH6', 'Na2MgCuH6']) | single-crossing=3/3
    All 27/53 non-No-Go multinaries advanced to Stage 3 (ZERO excluded by unconfirmed WS8 flags or broadening-sensitive dos6 cutoffs):
      K2HgAuH6   : K_cand= 15.0, K_phys= 16.7 GPa | Eh50(0K)= -415.2 meV/at (on50=False) | fac50=[('HgAu', 0.2), ('KH5', 0.6), ('KH', 0.2)]
      Mg2RhH6    : K_cand= 65.6, K_phys= 65.6 GPa | Eh50(0K)= -176.1 meV/at (on50=False) | fac50=[('MgH2Rh', 0.444), ('MgH2', 0.333), ('H2', 0.222)]
      Al2ReH6    : K_cand=128.6, K_phys=128.6 GPa | Eh50(0K)= -105.9 meV/at (on50=False) | fac50=[('AlH3', 0.444), ('AlRe', 0.089), ('AlReH5', 0.467)]
      Al2TcH6    : K_cand=134.1, K_phys=134.1 GPa | Eh50(0K)=  -99.6 meV/at (on50=False) | fac50=[('AlH3', 0.762), ('TcH', 0.19), ('Al2Tc', 0.048)]
      Na2AuH6    : K_cand= 14.1, K_phys= 23.3 GPa | Eh50(0K)=  -83.9 meV/at (on50=False) | fac50=[('NaAu3', 0.148), ('NaH9', 0.185), ('NaH3', 0.667)]
      Ga2OsH6    : K_cand= 10.0, K_phys= 50.7 GPa | Eh50(0K)=  -80.3 meV/at (on50=False) | fac50=[('H2', 0.667), ('Ga2Os', 0.333)] [KV=-17.2; Tc16<20K(d6-sens)]
      K2InCuH6   : K_cand= 39.1, K_phys= 39.1 GPa | Eh50(0K)=  -43.8 meV/at (on50=False) | fac50=[('In2Cu', 0.1), ('KH5', 0.6), ('KH', 0.2), ('InCu2', 0.1)] [WS8-interp-flag]
      K2LiCuH6   : K_cand= 21.1, K_phys= 21.1 GPa | Eh50(0K)=  -43.1 meV/at (on50=False) | fac50=[('KH5', 0.338), ('KH', 0.287), ('Li3CuH4', 0.2), ('Li(CuH)3', 0.175)]
      Mg2PdH6    : K_cand= 57.2, K_phys= 61.0 GPa | Eh50(0K)=  -34.6 meV/at (on50=False) | fac50=[('MgH2', 0.667), ('HPd', 0.222), ('H2', 0.111)] [DFPT UNTESTED]
      Ga2RuH6    : K_cand= 10.0, K_phys= 50.5 GPa | Eh50(0K)=  -18.4 meV/at (on50=False) | fac50=[('Ga2Ru', 0.333), ('H2', 0.667)] [WS8-interp-flag; KV=-1.8]
      Na3Pd2H9   : K_cand= 33.6, K_phys= 33.6 GPa | Eh50(0K)=   -8.0 meV/at (on50=False) | fac50=[('NaH3Pd', 0.714), ('NaH3', 0.286)] [Tc16<20K(all3)]
      Mg2IrH6    : K_cand= 62.8, K_phys= 62.8 GPa | Eh50(0K)=   +0.0 meV/at (on50=True ) | fac50=[('Mg2H6Ir', 1.0)]
      Al2MnH6    : K_cand=144.6, K_phys=144.6 GPa | Eh50(0K)=   +0.0 meV/at (on50=True ) | fac50=[('Mn(AlH3)2', 1.0)]
      Mg2NiH6    : K_cand= 70.3, K_phys= 71.3 GPa | Eh50(0K)=   +0.0 meV/at (on50=True ) | fac50=[('Mg2NiH6', 1.0)] [Tc16<20K(d6-sens)]
      Cs2NaSnH6  : K_cand= 19.5, K_phys= 19.5 GPa | Eh50(0K)=   +0.8 meV/at (on50=False) | fac50=[('CsH', 0.4), ('Sn', 0.1), ('NaH9', 0.167), ('NaH3', 0.333)] [WS8-interp-flag]
      Mg2PtH6    : K_cand= 56.8, K_phys= 60.6 GPa | Eh50(0K)=   +6.3 meV/at (on50=False) | fac50=[('Mg2H4Pt', 0.778), ('H2', 0.222)]
      Pb2CuRuH6  : K_cand= 82.6, K_phys= 82.6 GPa | Eh50(0K)=  +45.0 meV/at (on50=False) | fac50=[('Cu3H4Ru', 0.267), ('H8Ru3', 0.244), ('Pb', 0.2), ('H2', 0.289)] [WS8-interp-flag]
      Li2AuH2    : K_cand= 42.8, K_phys= 42.8 GPa | Eh50(0K)=  +71.9 meV/at (on50=False) | fac50=[('LiHAu', 0.6), ('LiH', 0.4)] [Tc16<20K(all3)]
      Mg2SrPtH8  : K_cand= 39.8, K_phys= 39.8 GPa | Eh50(0K)=  +71.9 meV/at (on50=False) | fac50=[('Mg2H4Pt', 0.324), ('Sr2H6Pt', 0.333), ('MgH2', 0.222), ('SrH12', 0.12)]
      Na2AgH6    : K_cand= 17.9, K_phys= 22.7 GPa | Eh50(0K)=  +78.2 meV/at (on50=False) | fac50=[('Ag', 0.111), ('NaH3', 0.889)]
      Mg2BaPtH8  : K_cand= 38.8, K_phys= 38.8 GPa | Eh50(0K)=  +87.4 meV/at (on50=False) | fac50=[('Mg2H4Pt', 0.583), ('BaH2', 0.125), ('BaH6', 0.292)]
      Li2CuH6    : K_cand= 23.3, K_phys= 32.5 GPa | Eh50(0K)=  +89.9 meV/at (on50=False) | fac50=[('LiCuH2', 0.222), ('Li3CuH4', 0.444), ('H2', 0.333)]
      K2InAgH6   : K_cand= 43.6, K_phys= 43.6 GPa | Eh50(0K)=  +97.6 meV/at (on50=False) | fac50=[('KH5', 0.6), ('In2Ag3', 0.143), ('KH', 0.2), ('In3Ag', 0.057)]
      KInH3      : K_cand= 30.0, K_phys= 30.0 GPa | Eh50(0K)= +118.1 meV/at (on50=False) | fac50=[('KH5', 0.6), ('KH', 0.2), ('In', 0.2)]
      NaPdH3     : K_cand= 35.9, K_phys= 35.9 GPa | Eh50(0K)= +134.0 meV/at (on50=False) | fac50=[('NaH3Pd', 1.0)] [DFPT UNTESTED]
      Na2SiPdH6  : K_cand= 79.9, K_phys= 79.9 GPa | Eh50(0K)= +191.2 meV/at (on50=False) | fac50=[('NaH3Pd', 0.25), ('Na2SiH6', 0.675), ('SiPd2', 0.075)]
      AlHgH3     : K_cand= 72.2, K_phys= 72.2 GPa | Eh50(0K)= +364.8 meV/at (on50=False) | fac50=[('AlH3', 0.8), ('Hg', 0.2)] [Tc16<20K(all3)]
    Exact MatPES 50 GPa DFT pseudo-hull depths (depth below competing 50 GPa hull excluding self):
      Mg2IrH6  (agm002153623): exact 50 GPa E_hull = 0.0, pseudo-hull = -137.4 meV/at vs [('MgH2', 0.333), ('H2', 0.222), ('MgH2Ir', 0.444)]
      Al2MnH6  (agm002374192): exact 50 GPa E_hull = 0.0, pseudo-hull =  -46.4 meV/at vs [('MnAl2H5', 0.889), ('H2', 0.111)]
      Mg2NiH6  (agm082052020): exact 50 GPa E_hull = 0.0, pseudo-hull =  -12.0 meV/at vs [('MgH2', 0.167), ('H2', 0.056), ('Mg3Ni2H9', 0.778)]

[4] Track 3 Full-Hull 0-50 GPa Audit, Named Examples, Al2ReH6 Sensitivity & Remaining Phases:

    [4a] Named Example #1 — Mg2IrH6 Bulk-Modulus Sensitivity (0-50 GPa):
      EOS-independent P=0 curvature: U_eff^FCC = -0.2131 eV/H (0 GPa disproportionation margin = +11.8 meV/at)
      Prev script (K5=65, K6=83.9 MatPES, K7f=84)    | topo 300/1000K: +13.3/+17.3 (1000K win=NONE) | full-hull@1000K: +17.3 (CLOSED)
      DFPT H5/H6 + MatPES H7 (53.7, 62.8, 84.0)      | topo 300/1000K:  +2.3/ -8.3 (1000K win=[29.6,50.0]) | full-hull@1000K: -19.1 ([29.5,50.0])
      Consistent DFPT-scale (K5=53.7, K6=K7f=62.8)   | topo 300/1000K: +11.4/+13.1 (1000K win=NONE) | full-hull@1000K: +13.0 (CLOSED)
      DFPT + stiffer H7 (53.7, 62.8, 70.0)           | topo 300/1000K:  +8.8/ +7.5 (1000K win=NONE) | full-hull@1000K:  +5.7 (CLOSED)
      Equal stiffness (K5=K6=K7f=83.9)               | topo 300/1000K:  +7.7/ +5.9 (1000K win=NONE) | full-hull@1000K: +10.0 (CLOSED)
      Rigid solids (K=inf)                           | topo 300/1000K:  +7.2/ +5.0 (1000K win=NONE)

    [4b] Named Example #2 — Mg2PtH6 Bulk-Modulus Sensitivity (0-50 GPa):
      Prev DFPT+hardcoded (K6=56.8, K4=101.8): min dG =  -24.7 (300K, [39.0,50.0]) /   +9.7 meV/at (1000K)
      DFPT+MatPES-fit     (K6=56.8, K4=87.9) : min dG =  -10.0 (300K, [46.5,50.0]) /  +24.3 meV/at (1000K)
      Consistent DFPT     (K6=56.8, K4=79.8) : min dG =  +12.0 (300K, CLOSED     ) /  +46.4 meV/at (1000K)
      Global-Zen+MatPES   (K6=60.6, K4=87.9) : min dG =   +8.8 (300K, CLOSED     ) /  +43.1 meV/at (1000K)
      Moderate stiff      (K6=65.0, K4=87.9) : min dG =  +28.7 (300K, CLOSED     ) /  +63.1 meV/at (1000K)
      Group-9/10 analogy  (K6=80.0, K4=87.9) : min dG =  +85.7 (300K, CLOSED     ) / +120.1 meV/at (1000K)
      Prev Group-9/10     (K6=80.0, K4=101.8): min dG =  +67.0 (300K, CLOSED     ) / +103.0 meV/at (1000K)
      Cubic vs insulating P2_1/c crossover (K_ins=45 GPa): P_poly = 18.5 GPa (at K6=56.8) to 24.4 GPa (at K6=80.0)

    [4c] Named Example #3 — KInH3 Bulk-Modulus Sensitivity (0-50 GPa):
      K(KInH3)=20.0 GPa (V50/Vzen=0.924): 300K/1000K min dG -> soft=-140.3/-140.0 | real=-140.3/-140.3 | stiff=-140.3/-140.3
      K(KInH3)=25.0 GPa (V50/Vzen=0.983): 300K/1000K min dG -> soft=+3.7/+4.0 | real=+3.7/+3.7 | stiff=+3.7/+3.7
      K(KInH3)=30.0 GPa (V50/Vzen=1.032): 300K/1000K min dG -> soft=+50.1/+98.6 | real=+43.3/+98.3 | stiff=+32.0/+97.3
      K(KInH3)=35.0 GPa (V50/Vzen=1.074): 300K/1000K min dG -> soft=+60.2/+135.7 | real=+54.8/+132.8 | stiff=+45.3/+125.5
      KInH3 full-hull (K=30.0 DFPT): BM2=+68.0/+125.2 | Exact concavity bound=+4.7/+90.1 meV/at

    [4d] Group-7 vs Group-9 X2MH6 Topotactic Curvature, R-3m X2MH7 & Full-Hull 0-50 GPa Windows:
      H2 1-bar gas-entropy shift: 300 K = -159.24 meV/H, 77 K = -26.06 meV/H (77 K cryogenic gain = +133.18 meV/H)
      Mg2RhH6 : U_eff^FCC=+0.2602 eV/H | topo [P56,P67] @300K=[10.4,23.3], @1000K=[17.7,31.8] GPa | dG_out(77/300K)=-478.4/-611.6 meV/H
                R-3m(166) X2MH7: dV(6->7r)=+28.05 A^3/H | P(R-3m->FCC)= 7.6 GPa | R-3m destab vs H6+H >  3.9 (300K) /  1.4 GPa (1000K)
                Full-hull [Matched DFPT 65.6 ]: 300K=-29.4 [ 9.5,50.0] | 1000K=-29.4 [15.0,50.0]
                Full-hull [Group-9 K=80      ]: 300K=-17.2 [10.5,47.0] | 1000K=-16.3 [18.0,47.0]
                Full-hull [Wu exp 96.1/83.5  ]: 300K=-11.9 [12.0,35.5] | 1000K= -4.4 [25.0,35.5]
      Al2MnH6 : U_eff^FCC=+0.1733 eV/H | topo [P56,P67] @300K=[18.1,28.2], @1000K=[26.6,38.5] GPa | dG_out(77/300K)=-604.7/-737.9 meV/H
                R-3m(166) X2MH7: dV(6->7r)=+16.20 A^3/H | P(R-3m->FCC)=21.2 GPa | R-3m destab vs H6+H > 18.6 (300K) / 14.9 GPa (1000K)
                Full-hull [MatPES-fit 126.7  ]: 300K=-13.3 [20.5,50.0] | 1000K=-13.3 [27.5,50.0]
                Full-hull [Matched DFPT 144.6]: 300K= -5.3 [22.5,50.0] | 1000K= -4.4 [32.0,50.0]
      Al2ReH6 : U_eff^FCC=+0.3312 eV/H | topo [P56,P67] @300K=[ 7.0,20.8], @1000K=[13.0,31.2] GPa | dG_out(77/300K)=-337.5/-470.7 meV/H
                R-3m(166) X2MH7: dV(6->7r)=+15.75 A^3/H | P(R-3m->FCC)=16.5 GPa | R-3m destab vs H6+H > 14.9 (300K) / 11.0 GPa (1000K)
                Full-hull [Matched DFPT 128.6]: 300K=-16.7 [13.5,28.0] | 1000K= -8.0 [21.5,28.0]
                Full-hull [Tabulated extra K ]: 300K=-20.7 [13.5,44.0] | 1000K=-14.3 [21.5,44.0]
                Full-hull [Soft H6 (-20%)    ]: 300K=-24.7 [12.5,50.0] | 1000K=-21.6 [20.0,50.0]
                Full-hull [Stiff H6 (+20%)   ]: 300K=-11.2 [14.0,21.5] | 1000K= +1.8 CLOSED     
                Full-hull [Stiff 150 vs 110  ]: 300K= -7.3 [14.0,19.0] | 1000K= +6.4 CLOSED     
                -> EOS VERDICT (Point 3): UNRESOLVED pending direct finite-P DFT! All nominal margins (8.0-20.7 meV/at)
                   lie well inside the 50.0 meV/at out-of-sample EOS MAE, and +20% stiffening closes the 1000 K window.
      Al2TcH6 : U_eff^FCC=+0.1978 eV/H | topo [P56,P67] @300K=[ 9.9,16.6], @1000K=[17.2,25.2] GPa | dG_out(77/300K)=-409.5/-542.7 meV/H
                R-3m(166) X2MH7: dV(6->7r)=+15.29 A^3/H | P(R-3m->FCC)=16.4 GPa | R-3m destab vs H6+H > 16.2 (300K) / 11.9 GPa (1000K)
                Full-hull [Matched DFPT 134.1]: 300K= -5.1 [15.5,19.5] | 1000K= +9.3 CLOSED     
                Full-hull [Tabulated extra K ]: 300K= -7.5 [15.5,23.0] | 1000K= +3.8 CLOSED     
      Mg2IrH6 : U_eff^FCC=-0.2131 eV/H | topo [P56,P67] @300K=[23.1,11.2], @1000K=[39.9,18.3] GPa | dG_out(77/300K)=-680.5/-813.7 meV/H
                R-3m(166) X2MH7: dV(6->7r)=+27.88 A^3/H | P(R-3m->FCC)= 8.9 GPa | R-3m destab vs H6+H >  8.2 (300K) /  6.1 GPa (1000K)
      EXACT MatPES 50 GPa solid-state 2 AlH3(62) + Mn -> Al2MnH6: dH = -303.6 meV/at, dV = -3.25 A^3/f.u.
      PBE25 solid-state 2 AlH3(R-3c) + Mn -> Al2MnH6: exothermic > 0.19 GPa, dH(25 GPa) = -213.2 meV/at
      PBE25 solid-state 2 AlH3(R-3c) + Re -> Al2ReH6: exothermic > 1.76 GPa, dH(25 GPa) = -138.9 meV/at

    [4e] Complete 0-50 GPa Full-Hull Audit of All 20 Remaining Non-No-Go Phases (300 K & 1000 K):
         (Zero phases skipped for unconfirmed WS8 flags or broadening-sensitive dos6 dropouts!)
      K2HgAuH6   (Eh50_0K=-415.2): Glob(K=16.7) 300/1000K=-307.9/-307.9 ([14.0,50.0]) | Lin1000K=-307.9 | ClsMed(K=37.2) 1000K= +66.9 -> EOS-SENSITIVE (UNRESOLVED)
      Na2AuH6    (Eh50_0K= -83.9): Glob(K=23.3) 300/1000K= -83.9/ -77.7 ([34.5,50.0]) | Lin1000K= -77.7 | ClsMed(K=34.3) 1000K= +89.1 -> EOS-SENSITIVE (UNRESOLVED)
      Ga2OsH6    (Eh50_0K= -80.3): Glob(K=50.7) 300/1000K=-117.2/ -14.2 ([48.0,50.0]) | Lin1000K= -14.2 | ClsMed(K=88.5) 1000K=+141.6 -> EOS-SENSITIVE (UNRESOLVED) [KV=-17.2/-14.9; Tc16<20K(d6-sens)]
      K2InCuH6   (Eh50_0K= -43.8): Glob(K=39.1) 300/1000K= -33.6/ -32.5 ([21.0,50.0]) | Lin1000K= -66.3 | ClsMed(K=47.4) 1000K= +24.9 -> EOS-SENSITIVE (UNRESOLVED) [WS8-flag]
      K2LiCuH6   (Eh50_0K= -43.1): Glob(K=21.1) 300/1000K= -43.1/ -43.1 ([36.0,50.0]) | Lin1000K= -43.1 | ClsMed(K=34.2) 1000K=+148.5 -> EOS-SENSITIVE (UNRESOLVED)
      Mg2PdH6    (Eh50_0K= -34.6): Glob(K=61.0) 300/1000K= -12.6/ +21.7 (CLOSED     ) | Lin1000K= +21.7 | ClsMed(K=91.9) 1000K=+122.1 -> CLOSED@1000K / EOS-sens@300K [DFPT=UNTESTED]
      Ga2RuH6    (Eh50_0K= -18.4): Glob(K=50.5) 300/1000K=  -7.1/ +55.4 (CLOSED     ) | Lin1000K= +55.4 | ClsMed(K=88.0) 1000K=+209.1 -> CLOSED@1000K / EOS-sens@300K [WS8-flag; KV=-1.8/0.9]
      Na3Pd2H9   (Eh50_0K=  -8.0): Glob(K=33.6) 300/1000K=  +3.4/  +3.4 (CLOSED     ) | Lin1000K=  +3.4 | ClsMed(K=41.6) 1000K= +87.5 -> CLOSED (all brackets) [Tc16<20K(all3)]
      Mg2NiH6    (Eh50_0K=  +0.0): Glob(K=78.4) 300/1000K= -31.4/ -22.8 ([30.0,50.0]) | Lin1000K= -45.9 | ClsMed(K=110.2) 1000K= +35.4 -> ON MATPES-50 HULL (pseudo -12.0); Tc16 d2/d6/d10=15.8/15.9/22.0 K [Tc16<20K(d6-sens)]
      Cs2NaSnH6  (Eh50_0K=  +0.8): Glob(K=19.5) 300/1000K= +83.4/+122.2 (CLOSED     ) | Lin1000K=+103.5 | ClsMed(K=23.5) 1000K=+148.3 -> CLOSED (all brackets) [WS8-flag]
      Pb2CuRuH6  (Eh50_0K= +45.0): Glob(K=82.6) 300/1000K= +33.0/ +77.6 (CLOSED     ) | Lin1000K= +77.6 | ClsMed(K=82.6) 1000K= +77.6 -> CLOSED (all brackets) [WS8-flag]
      Li2AuH2    (Eh50_0K= +71.9): Glob(K=42.8) 300/1000K= +71.9/ +78.3 (CLOSED     ) | Lin1000K= +77.5 | ClsMed(K=43.5) 1000K= +84.6 -> CLOSED (all brackets) [Tc16<20K(all3)]
      Mg2SrPtH8  (Eh50_0K= +71.9): Glob(K=39.8) 300/1000K=+122.3/+127.8 (CLOSED     ) | Lin1000K=+127.8 | ClsMed(K=40.7) 1000K=+129.7 -> CLOSED (all brackets)
      Na2AgH6    (Eh50_0K= +78.2): Glob(K=22.7) 300/1000K= +78.2/ +79.3 (CLOSED     ) | Lin1000K= +79.3 | ClsMed(K=33.3) 1000K=+244.4 -> CLOSED (all brackets)
      Mg2BaPtH8  (Eh50_0K= +87.4): Glob(K=38.8) 300/1000K=+113.9/+140.4 (CLOSED     ) | Lin1000K=+140.4 | ClsMed(K=38.8) 1000K=+140.4 -> CLOSED (all brackets)
      Li2CuH6    (Eh50_0K= +89.9): Glob(K=32.5) 300/1000K= +71.5/+123.0 (CLOSED     ) | Lin1000K=+123.0 | ClsMed(K=40.0) 1000K=+181.9 -> CLOSED (all brackets)
      K2InAgH6   (Eh50_0K= +97.6): Glob(K=43.6) 300/1000K= +27.5/ +75.2 (CLOSED     ) | Lin1000K= +74.1 | ClsMed(K=43.6) 1000K= +75.2 -> CLOSED (all brackets)
      NaPdH3     (Eh50_0K=+134.0): Glob(K=35.9) 300/1000K=+134.0/+134.0 (CLOSED     ) | Lin1000K=+134.0 | ClsMed(K=42.7) 1000K=+206.1 -> CLOSED (all brackets) [DFPT=UNTESTED]
      Na2SiPdH6  (Eh50_0K=+191.2): Glob(K=79.9) 300/1000K=+113.9/+113.9 (CLOSED     ) | Lin1000K= +74.0 | ClsMed(K=79.9) 1000K=+113.9 -> CLOSED (all brackets)
      AlHgH3     (Eh50_0K=+364.8): Glob(K=72.2) 300/1000K=+317.5/+317.5 (CLOSED     ) | Lin1000K=+238.1 | ClsMed(K=72.2) 1000K=+317.5 -> CLOSED (all brackets) [Tc16<20K(all3)]
      Summary of 20 remaining non-No-Go phases: 12/20 closed across all brackets (incl. Cs2NaSnH6, Pb2CuRuH6, Li2AuH2, Na3Pd2H9, AlHgH3),
        2/20 closed at 1000 K / EOS-sens at 0-300 K (Ga2RuH6, Mg2PdH6), 1/20 on exact MatPES-50 hull with marginal Tc (Mg2NiH6),
        5/20 EOS-sensitive / unresolved at 1000 K without direct 50 GPa DFT (K2HgAuH6, Na2AuH6, K2LiCuH6, K2InCuH6, Ga2OsH6).
    Cross-check of the 3 relabeled WS8-flagged phases that already failed Nominal BM2 No-Go (full-hull 0-50 GPa):
      TiHMg3    : Glob(K=57.7) 300/1000K=+319.1/+319.1 | ClsMed(K=57.7) 1000K=+319.1 -> CLOSED (all brackets)
      Rb2AlHgH6 : Glob(K=34.4) 300/1000K=+134.6/+154.1 | ClsMed(K=34.7) 1000K=+154.8 -> CLOSED (all brackets)
      Na2MgCuH6 : Glob(K=53.7) 300/1000K=+155.2/+155.2 | ClsMed(K=53.7) 1000K=+155.2 -> CLOSED (all brackets)

================================================================================
ALL ASSERTIONS PASSED (exit 0) in 57.29s.
================================================================================
```

## Sources

1. T. F. T. Cerqueira *et al.*, *Searching Materials Space for Hydride Superconductors at Ambient Pressure*, *Adv. Funct. Mater.* **34**, 2404043 (2024), DOI `10.1002/adfm.202404043`, [arXiv:2403.13496](https://arxiv.org/abs/2403.13496).
2. W. Lu *et al.*, *Prediction and Synthesis of $\text{Mg}_4\text{Pt}_3\text{H}_6$: A Metallic Complex Transition Metal Hydride Stabilized at Ambient Pressure*, *Phys. Rev. B* **112**, 094513 (2025), DOI `10.1103/hkx1-lytx`, [arXiv:2505.22546](https://arxiv.org/abs/2505.22546).
3. L. Wu *et al.*, *Superconducting Hydride $\text{Mg}_2\text{RhH}_6$ Experimentally Achieved at Lower Pressure*, *J. Am. Chem. Soc.* **148**, 36854 (2026), DOI `10.1021/jacs.6c08889`, [arXiv:2608.15745](https://arxiv.org/abs/2608.15745).
4. K. Gao *et al.*, *The Maximum $T_c$ of Conventional Superconductors at Ambient Pressure*, *Nat. Commun.* **16**, 8253 (2025), DOI `10.1038/s41467-025-63702-w`, [arXiv:2502.18281](https://arxiv.org/abs/2502.18281).
5. S. Sinha *et al.*, *High-pressure stabilization of $\text{Mg}_2\text{IrH}_7$: Structural proximity to high-$T_c$ superconductivity* (2026), [arXiv:2602.23675](https://arxiv.org/abs/2602.23675).
6. A. A. Gadallah and S. Ismail, *One phase can overturn a stability verdict: reference-set dependence of thermodynamic stability in Mg-Ir-H, tested against the experimental record* (2026), [arXiv:2611.39233](https://arxiv.org/abs/2611.39233).
7. P.-P. De Breuck *et al.*, *Pressure-transferable universal machine-learning potentials: the WBM-MatPES benchmark and Tuga-FF* (2026), [arXiv:2610.14891](https://arxiv.org/abs/2610.14891), and CC-BY-4.0 Alexandria PBE 2025, MatPES 0 & 50 GPa, and 2025.08.11 QE DFPT archives (`https://alexandria.icams.rub.de/`).
8. K. Bozier and C. J. Pickard, *Enhanced Coulomb pseudopotentials in high-pressure hydrides from first principles* (2026), [arXiv:2610.12563](https://arxiv.org/abs/2610.12563).
9. P. L. Hagelstein, *Equation of State and Fugacity Models for $\text{H}_2$ and for $\text{D}_2$*, *J. Condensed Matter Nucl. Sci.* **16**, 23–45 (2015) (reproducing J.-M. Joubert, *Int. J. Hydrogen Energy* **35**, 2104–2111, 2010, DOI `10.1016/j.ijhydene.2010.01.006`); P. Loubeyre *et al.*, *X-ray diffraction and equation of state of hydrogen at megabar pressures*, *Nature* **383**, 702–704 (1996), DOI `10.1038/383702a0`.

## Comparison with known results

- **Prior Physics Commons submissions:** A GitHub API search of `OpenRSI-Foundation/physics-commons` for `[PC-6556]` returned only Issue **#11964** (earlier revisions of this submission). This Revision Round 2 directly addresses all three reviewer requests on #11964 (`pc-intake:revision-2`; see `CHANGES.md` for itemized old-vs-new tables).
- **Cerqueira *et al.* (*Adv. Funct. Mater.* 2024) and Gao *et al.* (*Nat. Commun.* 2025):** Cerqueira *et al.* evaluated catalog stability strictly at $0\text{ GPa}$, $0\text{ K}$ (PBEsol), while Gao *et al.* checked only $\text{Li}_2\{\text{Ag,Au}\}\text{H}_6$ to $50\text{ GPa}$ and left high-pressure synthesis plus ambient-pressure quenching open. Auditing all 53 Cerqueira multinaries in Alexandria PBE 2025 removes its $+152.341\text{ meV/H}$ pure-$\text{H}_2$ shift (understating $E_{\text{hull}}$ for 43/53), shows 0/50 confirmed non-$\Gamma$ coarse-grid phonon instabilities (relabeling all WS8 dips as unconfirmed Fourier-interpolation flags and eliminating zero phases), reports all 11 `dos6` $\mu^*=0.16$ dropouts across all three $\alpha^2 F$ broadenings (only 3/11 stay $<20\text{ K}$ at `dos2`, `dos6`, `dos10`; catalog `NaPdH3` `agm003068400` has no DFPT), audits the Single-Crossing Volume-Turnover Criterion across all 53 multinaries, and evaluates $0\text{--}50\text{ GPa}$ full hulls for all 27 non-No-Go phases.
- **Lu *et al.* (*PRB* 2025), Sinha *et al.* (2026), Wu *et al.* (*JACS* 2026), and Gadallah & Ismail (2026):** Our raw PBE 2025 / MatPES 0 GPa hull distances for $\text{Mg}_2\text{PtH}_6$ ($207.6/204.6\text{ meV/at}$) and $\text{Mg}_2\text{IrH}_6$ ($85.5/87.1\text{ meV/at}$) match Lu *et al.* ($\sim 220\text{ meV/at}$, with $Im\bar{3}m$ $\text{Mg}_4\text{Pt}_3\text{H}_6$) and Gadallah & Ismail ($85.49\text{ meV/at}$). Applying the $50.0\text{ meV/at}$ out-of-sample EOS MAE symmetrically shows BM2 alone leaves high-$P$ windows unresolved for $\text{Mg}_2\text{IrH}_6$, $\text{Mg}_2\text{PtH}_6$, and $\text{Al}_2\text{ReH}_6$ ($8\text{--}21\text{ meV/at}$ margins), anchoring immediate experiments on Wu *et al.*'s already-synthesized $\text{Mg}_2\text{RhH}_6$ (cryogenic $\le 77\text{ K}$ decompression) and MatPES-50-confirmed $\text{Al}_2\text{MnH}_6$ ($2\text{AlH}_3+\text{Mn}$), with direct finite-$P$ DFT of Al–Re–H required for $\text{Al}_2\text{ReH}_6$.
