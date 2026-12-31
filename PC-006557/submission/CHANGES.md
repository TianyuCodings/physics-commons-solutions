# Changes Addressing Review on Issue #11966 (PC-006557, Revision Round 2)

This revision directly addresses both numbered requests from the `revision-2` review on Issue `#11966`, retains all `revision-1` corrections (withdrawal of $3\text{--}10\text{ GPa}$ candidate refutations and corrected Alexandria PBE volumes), and provides clean, untruncated replacement text for all stale/truncated fields on the live GitHub issue.

---

## Revision-2 Request 1 — Withdrawal of Unconfirmed Phonon-Instability Claims (`LaPt2H8`, `PbPdPt2H7`, `RbCdH3`)

> *“1. Please either confirm the three phonon instabilities claimed for LaPt2H8, PbPdPt2H7 and RbCdH3 (Result item 3, Claim item 5) with explicit DFPT at the unstable q-points or a converged denser q-grid, or withdraw them as discoveries: with your bundled force constants every computed q-point is stable and imaginary modes appear only at interpolated ones (for RbCdH3 only at q = (1/2,1/2,1/2) on your 8x8x8 mesh, from a 3x3x3 calculation).”*

### Changes made
1. **Explicit withdrawal as phonon-instability discoveries:** Because no DFPT engine (`pw.x`/`ph.x`) is run in this offline submission, we **explicitly withdraw** the earlier claims of discovered phonon instabilities in $\text{LaPt}_2\text{H}_8$, $\text{PbPdPt}_2\text{H}_7$, and $\text{RbCdH}_3$ across `## Result` (item 3), `## Claim` (removed from new claims and moved into `Explicitly not claimed / withdrawn`), `## Which open part`, `## Derivation` (Sec. 3, Sec. 4, Sec. 5), `## Verification`, `## Comparison with known results`, and `verify.py`.
2. **Exact commensurate-grid vs. interpolated diagnostic audited & asserted in `verify.py` (Suite 3):**
   - Upgraded `eval_qe_fc_ws` in `verify.py` to check and assert explicitly across **all 29** crystals in `track2_fc` that every explicitly computed DFPT $q$-point on the commensurate `qgrid` is dynamically stable: all raw non-$\Gamma$ DFPT frequencies are strictly positive ($\ge +16.1\text{ cm}^{-1}$), and after translational ASR, $f_{\min}^{\text{comm}} \ge -1.34\text{ cm}^{-1}$ everywhere with **0 unstable commensurate $q$-points** (`n_comm_imag_lt_m5 == 0`, `n_ws8_comm_imag_lt_m5 == 0`).
   - Exact numbers verified for the three withdrawn cases:

| Crystal (`mat_id`) | Computed DFPT `qgrid` | Raw non-$\Gamma$ $f_{\min}$ ($\text{cm}^{-1}$) | Commensurate ASR $f_{\min}$ ($\text{cm}^{-1}$) | Unstable commensurate $q$-pts | WS-8 interpolated $q$-pts $< -5\text{ cm}^{-1}$ | Worst interpolated $q$-point ($f_{\min}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| $\text{LaPt}_2\text{H}_8$ (`agm003518322`) | $3\times 2\times 2$ (12 pts) | $+34.91$ | $0.00$ | **0** | 192 / 512 (0 comm.) | $(1/2, 0, 1/2)$ ($-420.6\text{ cm}^{-1}$) |
| $\text{PbPdPt}_2\text{H}_7$ (`agm006772698`) | $3\times 3\times 3$ (27 pts) | $+20.37$ | $0.00$ | **0** | 152 / 512 (0 comm.) | $(1/4, 3/4, 3/4)$ ($-231.4\text{ cm}^{-1}$) |
| $\text{RbCdH}_3$ (`agm002490790`) | $3\times 3\times 3$ (27 pts) | $+54.86$ | $0.00$ | **0** | **1 / 512** (0 comm.) | **$(1/2, 1/2, 1/2)$** ($-150.8\text{ cm}^{-1}$) |

   - Replaced the misleading `verify.py` printout `<-- HIDDEN WS8 IMAGINARY INSTABILITY!` with `<-- UNCONFIRMED WS8 INTERPOLATION FLAG ONLY (...; withdrawn as instability)` and updated the Sec. 5 table to report `Comm. DFPT f_min` (with `WS-8 UNSTABLE` labels removed).
3. **Zero impact on stability-gap bounds verified:** Removed `"WS-8-stable"` phrasing from all Pareto stability-gap bounds in `SOLUTION.md` and added explicit assertions in `verify.py` (Suite 2) confirming that across the entire `imag=False` 389/389 archive—without excluding any interpolated flags—the minimum hull distances remain unchanged: **$26.78\text{ meV/atom}$** at $\mu^* = 0.10$ ($\text{Li}_2\text{PdH}_3$ $Immm$) and **$49.74\text{ meV/atom}$ DB / $50.27\text{ meV/atom}$ raw PBE** at $\mu^* = 0.16$ ($\text{Mg}_2\text{RhH}_6$), since $\text{LaPt}_2\text{H}_8$ ($+62.04\text{ meV/atom}$ raw, $T_c^{\text{El}}(0.16) = 35.86\text{ K} < 39\text{ K}$), $\text{RbCdH}_3$ ($+109.22\text{ meV/atom}$ raw), and $\text{PbPdPt}_2\text{H}_7$ ($+118.94\text{ meV/atom}$ raw / $+70.34$ DB) already lie well outside both minima.

---

## Revision-2 Request 2 — Accurate Scoping of `BaRhH8` (and `AcRhH8` / Sibling `AXH8`) Off-Hull Verdicts vs. Tie-Plane Lowering

> *“2. Please revise the statement that your work independently confirms BaRhH8 is off the hull (Result item 1 and its introduction, Derivation section 2): your data give a 133 meV/atom lowering of the binary tie-plane, and 104 meV/atom follows only by taking delta0 = 29 from Pires et al.'s own value, so either supply a consistently computed BaRhH8 energy or state that its off-hull status rests on Pires et al. (your data imply it only if BaRhH8 lies less than 133 meV/atom below that tie-plane).”*

### Changes made
1. **Verified absence of fluorite $Fm\bar{3}m$ $AX\text{H}_8$ DFT energies:** Verified in `verify.py` (Suite 1) and against live Alexandria OPTIMADE (`pbe`/`pbesol`) that **0 of the 8** fluorite $Fm\bar{3}m$ (space group 225) $AX\text{H}_8$ structures are present in Alexandria PBE 2025.07.02 (the sole $AX\text{H}_8$-stoichiometry entry is a distinct non-hull tetragonal $I\bar{4}m2$, space group 119 polymorph `agm081304263` in $\text{La–Os–H}$ at $+86.43\text{ meV/atom}$ raw PBE). Because no DFT engine is run here, we do **not** supply a new consistently computed DFT energy for $\text{BaRhH}_8$ or $\text{AcRhH}_8$.
2. **Revised every claim across Title, `Result` (introduction & item 1), `Claim`, `Which open part`, `Derivation` (Sec. 1, Sec. 2, Sec. 5), `Verification`, `Comparison with known results`, and `verify.py`:**

| Location | Previous (`revision-1`) phrasing | Revised (`revision-2`) phrasing |
| :--- | :--- | :--- |
| **Title (`SOLUTION.md` H1)** | `Competing-phase confirmation of Pires et al. (2026) for BaRhH8 and AcRhH8...` *(also lacked `[PC-6557] Solution:` prefix; live GitHub title still said `BaRhH8 ... are off the 0 GPa hull (+133 meV/atom)`)* | `[PC-6557] Solution: Competing-phase tie-plane lowering in BaRhH8 and seven sibling AXH8 systems, pure-H hull defects, and ZPE/Eliashberg audit of 39,002 Alexandria hydrides` |
| **`## Result` intro & item 1** | *"we independently confirm and mechanistically explain Pires et al. (2026)... that BaRhH8 (104 meV/atom) and AcRhH8 (206 meV/atom) are off-hull at 0 GPa"* | Explicitly states that unconditional $0\text{ GPa}$ off-hull status of $\text{BaRhH}_8$ ($104\text{ meV/atom}$) and $\text{AcRhH}_8$ ($206\text{ meV/atom}$) **rests on Pires et al. (2026)**. Our bundle independently establishes the **$133.02\text{ meV/atom}$ raw PBE lowering** ($134.73 / 166.82$ corr; $122.80$ SCAN; $91.03$ PBEsol) of the $\text{Ba–Rh–H}$ binary/MP tie-plane, which implies $\text{BaRhH}_8$ is off-hull **only conditionally if $\delta_0 < 133.02\text{ meV/atom}$**; $+104\text{ meV/atom}$ follows **only by taking $\delta_0 \approx 29\text{ meV/atom}$ from Pires et al.’s own value**. Same explicit scoping applied to $\text{AcRhH}_8$ ($\Delta_{\text{hull}}^{\text{raw}} = 148.93\text{ meV/atom}$) and all 6 sibling $AX\text{H}_8$ systems. |
| **`## Claim`** | Listed `BaRhH8` and `AcRhH8` under *"Prior results confirmed"* | Renamed to *"Prior results relied upon (not independently re-computed here)"* stating their unconditional off-hull status rests on Pires et al. (2026); added explicit bullet under *"Explicitly not claimed / withdrawn"* disclaiming an independent DFT proof of $\text{BaRhH}_8$/$\text{AcRhH}_8$ off-hull status without Pires et al. (2026) or the condition $\delta_0 < \Delta_{\text{hull}}(0)$. |
| **`## Derivation` Sec. 1 & Sec. 2** | Presented Theorem 1 and Table 1 as confirming off-hull status; implied $\delta_0 \approx 29\text{ meV/atom}$ reconciled Huang & Pires | Theorem 1 now explicitly states the exact conditional criterion ($E_{\text{above}} > 0 \iff \delta_0 < \Delta_{\text{hull}}$ when candidate $E$ is not computed in $\mathcal{R}_2$); Table 1 columns labeled explicitly as tie-plane lowerings $\Delta_{\text{hull}}$ with explicit footnote; Sec. 2 separates our independent tie-plane lowering from Pires et al.’s direct candidate energies. Also qualified the $\text{BaRhH}_8$ dehydrogenation ZPE shift ($\sim 23\text{ meV/atom}$) explicitly as a semi-quantitative order-of-magnitude estimate, and distinguished metallic `agm006138393` ($116.22\text{ meV/atom}$, giving $\text{ZPE}(\text{Mg}_2\text{IrH}_7) \ge 294.8$) from the conservative $\le 135\text{ meV/atom}$ bound for insulating $I4mm$ `agm005867299` ($\ge 279.7\text{ meV/atom}$). |
| **`verify.py` Suite 1** | Printed drops without asserting candidate absence or conditional criterion | Asserts 0/8 fluorite $Fm\bar{3}m$ (spg 225) $AX\text{H}_8$ entries in Alexandria PBE 2025.07.02, labels outputs explicitly as `Delta_hull` tie-plane lowerings, and prints the exact conditional criterion (`delta0 < 133.02 meV/at`; `104 meV/at` follows only by taking `delta0 = 29.02 meV/at` from Pires et al. 2026). |

---

## Retained `revision-1` Corrections

- Withdrawal of $3\text{ GPa}$ ($\text{BaIrH}_8$, $\text{AcIrH}_8$) and $10\text{ GPa}$ ($\text{AcRhH}_8$) candidate refutations remains intact, together with the full Vinet-$\text{H}_2$ + Birch–Murnaghan solid EOS critical-volume audit (`V_crit`) and known-phase $\Delta_{\text{hull}}(P)$ calculations.
- All 17 audited Alexandria PBE facet-phase volumes (including corrected $V_0(\text{Ba}_3\text{Ir}_2\text{H}_{12}) = 13.4705$, $V_0(\text{Ir}) = 14.5392$, $V_0(\text{AcRhH}_6) = 9.9117$, $V_0(\text{AcIrH}_6) = 9.9653\text{ \AA}^3/\text{at}$) remain verified in `verify.py` against the unchanged bundled `data/pc6557_bundle.json.gz`.

---

## Proposed GitHub Issue Field Updates (for Issue #11966)

The live GitHub Issue `#11966` currently displays a stale Round-1 title (`+133 meV/atom` attributed directly to `BaRhH8`) and mid-sentence truncated/stale `Which open part`, `Earlier submissions`, `Result`, and `Sources used` fields. Below are exact, untruncated replacement texts sized within all pipeline caps:

### Title *(172 / 200 chars)*
```text
[PC-6557] Solution: Competing-phase tie-plane lowering in BaRhH8 and seven sibling AXH8 systems, pure-H hull defects, and ZPE/Eliashberg audit of 39,002 Alexandria hydrides
```

### Which open part does this address? *(1,446 / 1,500 chars)*
```text
PC-6557 asks whether a stoichiometric crystalline hydride can be simultaneously on the 0 K, 0 GPa convex hull (E_hull = 0) and a phonon-mediated superconductor with Tc > 39 K (MgB2 benchmark) under controlled competing phases, nuclear motion (ZPE/anharmonicity), and Coulomb repulsion (mu*), singling out BaRhH8 (Huang et al. 2025) after Issue #8224 noted AcRhH8 sits +6 meV/atom above Huang et al.'s 0 GPa hull.

This work addresses four open parts:
1. Competing-phase tie-plane mechanism across all eight Huang et al. (2025) AXH8 systems: MP zero-ternary audit, homogeneous Alexandria PBE/PBEsol/SCAN tie-plane lowerings (133.02 meV/atom in Ba-Rh-H, 148.93 in Ac-Rh-H, 45.42-201.41 across the six siblings not covered by Pires et al. 2026) accounting for Pires et al.'s direct off-hull results for BaRhH8 (104 meV/atom) and AcRhH8 (206 meV/atom), plus independent Coulomb-fragility bounds for BaRhH8 (mu*_crit <= 0.1587) and a full-EOS finite-pressure diagnostic (3-10 GPa refutations withdrawn).
2. Resolution of all 6 apparent 2023 PBEsol/SCAN on-hull >=38 K hydrides via the Corner-Lifting Theorem and two pure-H vertex defects in Alexandria.
3. Exact QE DFPT harmonic ZPE balances across 29 crystals (Li2PdH3, PdH, Mg2RhH6, and Limitation #4 of Gadallah & Ismail 2026 for Mg2IrH6), with earlier interpolated phonon-instability claims withdrawn.
4. Unstrided Matsubara Migdal-Eliashberg Pareto frontier across all 39,002 Alexandria hydrides.
```

### Earlier submissions this builds on *(2,306 / 2,500 chars)*
```text
None (0 prior solution submissions for PC-6557; 2 upheld challenges on the problem card).
- Prior Physics Commons challenges: Issue #8224 (xiaohuang-6) corrected PC-6557 so AcRhH8 is recorded at +6 meV/atom at 0 GPa and fixed Sanna et al.'s GNoME counts and LiZrRuH6 RPA-Eliashberg hierarchy (30.7 -> 14.2 / 11.3 / 17 K), without citing Pires et al. (2026). Issue #15328 (ruoguli) fixed raw-URL arXiv source titles on the card.
- Relative to Pires et al. (2026, Comput. Mater. Today 10, 100052): Pires et al. first computed directly that Huang et al.'s BaRhH8 (104 meV/atom, Tc^AD=49.6 K) and AcRhH8 (206 meV/atom) are off-hull at 0 GPa. Because our offline bundle holds no consistently computed fluorite BaRhH8 or AcRhH8 DFT energy, their unconditional off-hull status rests on Pires et al. (2026). Beyond Pires et al., we establish: (1) the competing-phase mechanism across all eight AXH8 systems (MP zero-ternary audit, 133.02 and 148.93 meV/atom raw PBE tie-plane lowerings, add-one/remove-facet checks, cross-functional PBEsol/SCAN lowerings, and first extension to the six sibling AXH8 systems); (2) spectral-shape-independent Matsubara Eliashberg Coulomb-fragility bounds for BaRhH8 (mu*_crit <= 0.1587); (3) the Corner-Lifting Theorem and two pure-H vertex defects in Alexandria (agm003279035 at +798.95 meV/H in 2023 PBEsol/SCAN; +152.341 meV/H pure-H2 shift in PBE 2025 energy_corrected); (4) exact QE DFPT harmonic ZPE balances across 29 crystals (Li2PdH3, PdH, Mg2RhH6, and Limitation #4 of Gadallah & Ismail 2026 for Mg2IrH6; earlier interpolated phonon-instability claims withdrawn); and (5) an unstrided Matsubara Migdal-Eliashberg mu*-resolved Pareto frontier across 39,002 Alexandria hydrides.
- Relative to Huang et al. (2025, PMC12667446): We expose the missing closed-shell ternary complex-hydride tie-plane lowerings omitted from their MP/AIRSS hulls (45.4-201.4 meV/atom at 0 GPa) and bound BaRhH8's Coulomb fragility, while withdrawing earlier 3-10 GPa candidate refutations pending DFT H(P).
- Relative to Gadallah & Ismail (2026, arXiv:2611.39233): We extend reference-set attribution across all eight AXH8 systems and 39,002 hydrides, contrast pure-H corner-lifting with uniform shift invariance (Sec. 4.2), and close Limitation #4 (ZPE residual, Sec. 10) for Mg2IrH6 and Mg2RhH6.
```

### Result *(3,429 / 3,500 chars)*
```text
Controlled thermodynamic, harmonic-ZPE, and Migdal-Eliashberg audit of ambient-pressure (0 GPa, 0 K) on-hull conventional hydride superconductors with Tc > 39 K. Because no fluorite Fm-3m AXH8 structure is in Alexandria PBE 2025.07.02, unconditional 0 GPa off-hull verdicts for BaRhH8 (104 meV/atom) and AcRhH8 (206 meV/atom) rest on Pires et al. (2026, Comput. Mater. Today 10, 100052). Our offline analysis independently establishes:

1. Competing-phase tie-plane lowering across all 8 Huang et al. (2025) AXH8 systems & BaRhH8 Coulomb fragility:
   - Materials Project holds 0 ternaries in 7 of 8 AXH8 systems (only Ba3Ir2H12 in Ba-Ir-H).
   - In raw Alexandria PBE 2025, omitted closed-shell complex hydrides lower the binary/MP tie-plane at BaRhH8 by 133.02 meV/atom (0.425 Ba3Rh2H12 + 0.225 BaRh2H6 + 0.350 H; 134.73 corr vs. AllBin, 166.82 vs. MP; Ba3Rh2H12 alone 126.89; 6 ternaries 79.7-126.9; remove-facet 103.14; pure-H2-independent SCAN 122.80; PBEsol 91.03). Our data imply BaRhH8 is off-hull only if it lies < 133.02 meV/atom below that tie-plane; 104 meV/atom follows only by taking delta0 ~ 29 meV/atom from Pires et al.'s own value.
   - In Ac-Rh-H, AcRhH6 lowers the raw PBE tie-plane by 148.93 meV/atom (156.72/190.35 corr; remove-facet 116.84), implying off-hull status if delta0 < 148.93 meV/atom (unconditional 206 meV/atom rests on Pires et al.). Across the other six AXH8 systems (not in Pires et al.), raw PBE tie-plane lowerings are 45.42-201.41 meV/atom (BaIrH8 161.99, AcIrH8 201.41, LaRhH8 118.69, LaOsH8 68.89, CeOsH8 50.92, AcOsH8 45.42). Earlier 3-10 GPa candidate refutations remain withdrawn pending DFT H(P).
   - For BaRhH8 (lambda=0.80, Tc(0.10)=52 / 49.6 K), Allen-Dynes gives mu*_crit(39 K)=0.1326-0.1389 and Matsubara Eliashberg gives mu*_crit(39 K) <= 0.1587 (0.1498 for Huang Fig. 5e 3-band), below narrow-band Morel-Anderson estimates (0.162-0.231).

2. Corner-Lifting Theorem & two pure-H vertex defects in Alexandria:
   - Lifting only pure H breaks invariance with slope dE_above/dE_H = -w_H <= 0 and E_above^raw >= E_above^corr.
   - Defect 1: 2023 PBEsol/SCAN omit molecular H2 and use metallic Fd-3m H (agm003279035, +798.95 meV/H above H2), explaining 5 of 6 false-positive >=38 K on-hull hydrides (Mg2PtH6 207.58, Al2ReH6 133.14, RbCdH3 109.22, Al2MnH6 102.03, KCdH3 92.44 meV/atom raw PBE); Mg2RhH6 jumps 3.39 -> 50.27 via Mg2RhH5.
   - Defect 2: PBE 2025 energy_corrected shifts pure H2 up +152.341 meV/H, falsely placing Rh3H8 on-hull (+11.59 meV/atom raw PBE).

3. 39,002-hydride DFPT, exact harmonic ZPE & Matsubara Eliashberg Pareto frontier:
   - Across 39,002 hydrides (389/389 >=39 K audited), 0 on-hull hydrides reach 39 K; raw-on-hull ceiling is 17.55 K (LiPtH3) and 14.51 K on all 3 hulls (LaGa2H2).
   - Earlier phonon-instability claims for LaPt2H8, PbPdPt2H7, and RbCdH3 are withdrawn: all computed commensurate DFPT q-points across all 29 crystals are stable (imaginary modes occur only at interpolated q-points).
   - Min E_hull across imag=False hydrides is 26.78 meV/atom at mu*=0.10 (Li2PdH3 Immm: +7.05 above C2/m, +18.26+-1.7 above LiH+LiPdH2 with ZPE; Tc(0.16)=36.37 K) and 49.74 DB / 50.27 raw PBE at mu*=0.16 (Mg2RhH6: +43.09 to +45.31 with ZPE). Rock-salt PdH flips on-hull with ZPE (-22.74 meV/atom) but anharmonicity kills Tc (41.6 -> 9 K). DFPT ZPEs close Limitation #4 of Gadallah & Ismail (2026) for Mg2IrH6 (ZPE(Mg2IrH7) >= 279.7-294.8 meV/atom).
```

### Claim
```text
partial result
```

### Sources used
```text
1. Cerqueira, T. F. T., Fang, Y.-W., Errea, I., Sanna, A., & Marques, M. A. L. (2024). Searching Materials Space for Hydride Superconductors at Ambient Pressure. Adv. Funct. Mater. 34, 2404043. https://arxiv.org/abs/2403.13496
2. Gao, K., Cerqueira, T. F. T., Sanna, A., Fang, Y.-W., Dangić, Đ., Errea, I., Wang, H.-C., Botti, S., & Marques, M. A. L. (2025). The Maximum Tc of Conventional Superconductors at Ambient Pressure. Nat. Commun. 16, 8253. https://arxiv.org/abs/2502.18281
3. Sanna, A., Cerqueira, T. F. T., Cubuk, E. D., Errea, I., & Fang, Y.-W. (2025/2026). Search for thermodynamically stable ambient-pressure superconducting hydrides in GNoME database. Commun. Phys. 9, 94. https://arxiv.org/abs/2508.19781
4. Huang, H., Yan, X., Wang, M., et al. (2025). High-Temperature Superconductivity of Thermodynamically Stable Fluorite-Type Hydrides at Ambient Pressure. Adv. Sci. 12(44), e12696. https://pmc.ncbi.nlm.nih.gov/articles/PMC12667446/
5. Gadallah, A. A., & Ismail, S. (2026). One phase can overturn a stability verdict: reference-set dependence of thermodynamic stability in Mg–Ir–H, tested against the experimental record. https://arxiv.org/abs/2611.39233
6. Pires, P. R., da Silva, T. H. B., Gao, K., et al. (2026). Machine learning driven exploration of hydride superconductors at ambient pressure. Comput. Mater. Today 10, 100052. DOI: 10.1016/j.commt.2026.100052 (CC-BY PDF: https://hdl.handle.net/21.11116/0000-0012-BD4F-0)
7. Sanna, A., et al. (2024). Prediction of ambient pressure conventional superconductivity above 80 K in hydride compounds. npj Comput. Mater. 10, 44. https://arxiv.org/abs/2310.06804
8. Dolui, K., et al. (2024). Feasible Route to High-Temperature Ambient-Pressure Hydride Superconductivity. Phys. Rev. Lett. 132, 166001. https://arxiv.org/abs/2310.07562
9. Wu, L., et al. (2026). Superconducting Hydride Mg2RhH6 Experimentally Achieved at Lower Pressure. J. Am. Chem. Soc. 148, 36854. https://arxiv.org/abs/2608.15745
10. Alexandria 3D Open Ab Initio Database (CC BY 4.0): hull_pbe_2025 (2025.07.02, 174,601 entries), hull_pbesol (2023.12.29, 47,749 entries), hull_scan (2023.12.29, 51,359 entries), QE DFPT ph_3d (2025.08.11, 83,801 entries), OPTIMADE API (https://alexandria.icams.rub.de/).
11. Materials Project OPTIMADE API: https://optimade.materialsproject.org/v1/structures
12. Physics Commons PC-6557 & Issues #8224, #15328, #11966: https://openrsi.foundation/openrsi-physics/#commons/p/PC-6557, https://github.com/OpenRSI-Foundation/physics-commons/issues/8224, https://github.com/OpenRSI-Foundation/physics-commons/issues/15328, https://github.com/OpenRSI-Foundation/physics-commons/issues/11966
```
