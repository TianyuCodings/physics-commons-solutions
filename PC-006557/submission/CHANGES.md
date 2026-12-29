# Changes Addressing Review on Issue #11966 (PC-006557)

This revision directly addresses both numbered requests from the `revision-1` review on Issue `#11966`, plus additional bundle-consistency checks discovered during full self-audit.

---

## Reviewer Request 1 — Priority Attribution to Pires et al. (2026) and Explicit Scope of New Claims

> *“1. Please revise the title, Result and Claim so that the off-hull status of BaRhH8 and AcRhH8 is presented as confirming Pires et al. (2026), which your own comparison says reported it first, rather than as a new overturn, and state exactly which results (for example the competing phases and the other six AXH8 systems) you claim as new.”*

### Changes made
- **Title revised** (added as H1 heading in `SOLUTION.md` and recommended GitHub issue title):
  - **Old:** `[PC-6557] Solution: BaRhH8 and seven sibling fluorite hydrides are off the 0 GPa hull (+133 meV/atom); audit of 39,002 Alexandria hydrides`
  - **New:** `[PC-6557] Solution: Competing-phase confirmation of Pires et al. (2026) for BaRhH8 and AcRhH8, extension to six sibling AXH8 systems, and ZPE/Eliashberg audit of 39,002 Alexandria hydrides`
- **`## Result` revised:**
  - Item 1 now explicitly opens by framing the $0\text{ GPa}$ thermodynamic instability of $\text{BaRhH}_8$ and $\text{AcRhH}_8$ as **independent confirmation and mechanistic explanation of Pires et al. (2026)** (*Comput. Mater. Today* 10, 100052, p. 9), who first reported their off-hull energies ($104\text{ meV/atom}$ and $206\text{ meV/atom}$) relative to Huang et al. (2025).
  - Replaced all “overturn of $\text{BaRhH}_8$” phrasing across `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` with confirmation/mechanistic decomposition framing for $\text{BaRhH}_8$ and $\text{AcRhH}_8$.
- **`## Claim` revised:**
  - Retained claim type `partial result`, now explicitly partitioned into three unambiguous subsections:
    1. **Prior results confirmed:** $0\text{ GPa}$ off-hull status of $\text{BaRhH}_8$ and $\text{AcRhH}_8$ (first reported by Pires et al. 2026).
    2. **Specific results claimed as new:**
       - Exact competing decomposition facets, Materials Project zero-ternary coverage audit, single-phase add-one attribution (6 individual ternaries dropping the $\text{BaRhH}_8$ hull by $79.7\text{--}126.9\text{ meV/atom}$, led by $\text{Ba}_3\text{Rh}_2\text{H}_{12}$ at $126.89\text{ meV/atom}$), remove-all-facet robustness ($103.14$ and $116.84\text{ meV/atom}$), cross-functional PBEsol ($+91.03\text{ meV/atom}$) and pure-$\text{H}_2$-independent SCAN ($+122.80\text{ meV/atom}$, $\Delta w_{\text{H}} \equiv 0$) verification, and dehydrogenation ZPE destabilization ($\sim +20\text{--}25\text{ meV/atom}$) explaining and reconciling Huang et al. ($0 / +6\text{ meV/atom}$) with Pires et al. ($104 / 206\text{ meV/atom}$);
       - First reference-set audit and $0\text{ GPa}$ binary-to-ternary hull-depression analysis across the **other six** $AX\text{H}_8$ systems ($\text{BaIrH}_8$, $\text{AcIrH}_8$, $\text{LaRhH}_8$, $\text{LaOsH}_8$, $\text{CeOsH}_8$, $\text{AcOsH}_8$: $45.42\text{--}201.41\text{ meV/atom}$ raw PBE, $73.26\text{--}244.49\text{ meV/atom}$ corrected PBE, plus PBEsol/SCAN checks), none of which were analyzed by Pires et al. (2026);
       - Spectral-shape-independent Matsubara Migdal–Eliashberg Coulomb-fragility bounds for $\text{BaRhH}_8$ ($\mu^*_{\text{crit}}(39\text{ K}) \le 0.1587$);
       - Exact **Corner-Lifting Theorem** and discovery/resolution of two pure-H vertex defects in Alexandria (`agm003279035` at $+798.95\text{ meV/H}$ in 2023 PBEsol/SCAN, accounting for 5 of 6 false-positive $>38\text{ K}$ “on-hull” hydrides; $+152.341\text{ meV/H}$ `energy_corrected` shift in PBE 2025);
       - Exact QE Wigner–Seitz $8\times 8\times 8$ dense-BZ phonon/ZPE audit across 29 crystals (discovering three hidden dense-BZ imaginary phonon instabilities in $\text{LaPt}_2\text{H}_8$, $\text{PbPdPt}_2\text{H}_7$, and $\text{RbCdH}_3$, and resolving harmonic ZPE balances for $\text{Li}_2\text{PdH}_3$, rock-salt $\text{PdH}$, $\text{Mg}_2\text{RhH}_6$, and Limitation #4 of Gadallah & Ismail 2026 for $\text{Mg}_2\text{IrH}_6$);
       - Exact unstrided Matsubara Migdal–Eliashberg $\mu^*$-resolved stability–$T_c$ Pareto frontier across all 39,002 Alexandria hydrides.
    3. **Explicitly not claimed / withdrawn:** universal non-existence outside finite DFT archives, and any finite-pressure ($3\text{ GPa}$, $10\text{ GPa}$, or $24\text{--}35\text{ GPa}$) refutation of Huang et al.’s $AX\text{H}_8$ phases (withdrawn under Request 2).

---

## Reviewer Request 2 — Withdrawal of Invalid $3\text{ GPa}$ / $10\text{ GPa}$ Refutation, Full $H(P)$ EOS Audit, and Volume Corrections

> *“2. The 3 and 10 GPa refutation is not a bound, because it keeps only the H2 compression term and drops the integral of V(competing solids) minus V(AXH8); for AcRhH8 your own numbers (competing solids 0.8 x 9.91 = 7.93 cubic angstroms per candidate atom against V(AXH8) of 6 to 8) mean the dropped term can exceed the remaining margin at 10 GPa (roughly when V(AcRhH8) is below 7, on a static zero-pressure-volume estimate), so please compute H(P) for the candidate and facet phases at the claimed pressures, or withdraw the claim where this cannot be done, and correct V(Ba3Ir2H12), which your bundle gives as 13.47, not 9.04, cubic angstroms per atom.”*

### Changes made
1. **Explicit withdrawal of the $3\text{ GPa}$ and $10\text{ GPa}$ candidate refutation claims:**
   - Removed all claims refuting Huang et al.’s $3\text{ GPa}$ ($\text{BaIrH}_8$, $\text{AcIrH}_8$) and $10\text{ GPa}$ ($\text{AcRhH}_8$) stabilization pressures across Title, `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
   - Because DFT-computed $H(P)$, $V(P)$, and $B_0$ for the fluorite $Fm\bar{3}m$ $AX\text{H}_8$ candidates and their competing ternary facets are not available in Alexandria or Huang et al. (2025) (and cannot be recomputed in an offline Python verification suite), the sign of $\Delta H(P) = H_{AX\text{H}_8}(P) - H_{\text{facet}}(P)$ at $3\text{ GPa}$ and $10\text{ GPa}$ cannot be proved rigorously here and is explicitly withdrawn.
2. **Complete $\Delta H(P)$ EOS & critical-volume diagnostic added to `SOLUTION.md` and `verify.py`:**
   - Replaced the invalid $\text{H}_2$-only bound with the exact full enthalpy decomposition
     $$\Delta H(P) = \Delta E(0) + \int_0^P \bigl[V_{AX\text{H}_8}(p) - V_{\text{solids}}(p)\bigr]\,dp - w_{\text{H}}\int_0^P V_{\text{H}}(p)\,dp$$
     evaluated using both the experimental Loubeyre (1996) / Silvera (1980) Vinet EOS for solid $\text{H}_2$ and 3rd-order Birch–Murnaghan EOS (`bm3_integral_meV`) for solids across $B_0 \in \{40, 80, 150, \infty\}\text{ GPa}$ ($B_0' = 4$).
   - **Exact verification of sign indeterminacy for $\text{AcRhH}_8$ at $10\text{ GPa}$:** with $V_{\text{solids}}(0) = 0.800 \times 9.9117 = 7.929\text{ \AA}^3/\text{cand-at}$ and $0.200\int_0^{10} V_{\text{H}}\,dp = 91.17\text{--}94.56\text{ meV/atom}$, the dropped solid integral turns $\Delta H(10\text{ GPa}) \le 0$ whenever $V_0(\text{AcRhH}_8) \le V_{\text{crit}}$:
     - $V_{\text{crit}} = 7.06\text{ \AA}^3/\text{at}$ static ($7.01$ at $B_0 = 80/80\text{ GPa}$; $7.51$ at $B_{\text{cand}}=40, B_{\text{sol}}=150\text{ GPa}$) against raw-PBE drop $148.93\text{ meV/atom}$,
     - $V_{\text{crit}} = 6.96\text{ \AA}^3/\text{at}$ static ($6.91$ at $80/80$; $7.40$ at $40/150$) adding Huang’s $+6\text{ meV/atom}$ ($154.93\text{ meV/atom}$),
     - $V_{\text{crit}} = 6.14\text{ \AA}^3/\text{at}$ static ($6.05$ at $80/80$; $6.50$ at $40/150$) even against Pires et al.’s $206\text{ meV/atom}$.
     Since $V_0 \in [6.0, 7.5]\text{ \AA}^3/\text{at}$ lies squarely within the plausible $Fm\bar{3}m$ fluorite hydride volume range, $\Delta H(10\text{ GPa})$ cannot be bounded positive without explicit DFT $H(P)$.
   - **Conditional diagnostic for $\text{BaIrH}_8$ and $\text{AcIrH}_8$ at $3\text{ GPa}$:** tabulated alongside the exact unknown zero-pressure binary-hull depth $\delta_0 = E_{\text{bin}}(0) - E_{AX\text{H}_8}(0)$ (for $\text{BaIrH}_8$, $V_{\text{solids}}(0) = 8.118\text{ \AA}^3/\text{cand-at}$, giving $V_{\text{crit}} = 3.57\text{ \AA}^3/\text{at}$ if $\delta_0 = 0$, rising to $5.12\text{ \AA}^3/\text{at}$ if $\delta_0 = 29\text{ meV/atom}$ as in $\text{BaRhH}_8$; for $\text{AcIrH}_8$, $V_{\text{solids}}(0) = 7.972\text{ \AA}^3/\text{cand-at}$, giving $V_{\text{crit}} < 0$ if $\delta_0 = 0$ but still unproved without $\delta_0$ and DFT $H(P)$).
   - **Valid known-phase finite-pressure result retained:** computed the exact binary-to-ternary hull depression $\Delta_{\text{hull}}(P) = H_{\text{bin}}(P) - H_{\text{full}}(P)$ using **only** phases with known Alexandria PBE energies and volumes (extended in `data/pc6557_bundle.json.gz` from 12 to 19 phases to include all binary and ternary facet solids), showing that the omitted ternary facets remain deeply below the binary tie-plane at $3\text{ GPa}$ ($\text{BaIrH}_8$: $172.8\text{--}184.1\text{ meV/atom}$; $\text{AcIrH}_8$: $220.4\text{--}232.1\text{ meV/atom}$) and $10\text{ GPa}$ ($\text{AcRhH}_8$: $144.1\text{--}230.2\text{ meV/atom}$), explicitly noting that this motivates DFT $H(P)$ re-checks without by itself bounding $H_{AX\text{H}_8}(P) - H_{\text{full}}(P)$.
3. **Corrected ALL facet-phase volumes directly against `data/pc6557_bundle.json.gz` (and asserted all 17 facet volumes in `verify.py`):**

| Phase (`mat_id`) | Previous `SOLUTION.md` ($\text{\AA}^3/\text{at}$) | Corrected Bundle / Alexandria PBE Value ($\text{\AA}^3/\text{at}$) |
| :--- | :---: | :---: |
| $\text{Ba}_3\text{Ir}_2\text{H}_{12}$ (`agm003221338`) | ~~9.04~~ *(transcription error)* | **13.47** (`13.470548`) |
| $\text{Ir}$ (`agm003284823`) | ~~14.33~~ *(transcription error)* | **14.54** (`14.539199`) |
| $\text{AcRhH}_6$ (`agm005786724`) | ~~9.96~~ *(swapped with $\text{AcIrH}_6$)* | **9.91** (`9.911692`) |
| $\text{AcIrH}_6$ (`agm005747510`) | *(not listed)* | **9.97** (`9.965285`) |

---

## Additional Consistency & Reproducibility Fixes (Self-Audit)
- **Table 1 bundle counts synchronized with `data/pc6557_bundle.json.gz` and asserted in `verify.py`:** updated stale entry/composition counts for five systems to match the exact bundled 2025.07.02 Alexandria PBE snapshot (`BaIrH8`: `749/172` $\to$ `519/123`; `AcIrH8`: `495/145` $\to$ `355/112`; `LaOsH8`: `693/167` $\to$ `533/115`; `CeOsH8`: `656/163` $\to$ `407/115`; `AcOsH8`: `485/145` $\to$ `296/93`).
- **Electronic band-gap wording refined:** clarified that 7 of the 8 $AX\text{H}_8$ systems have wide-gap ($1.18\text{--}3.09\text{ eV}$) insulating primary ternary competitors, whereas $\text{CeOsH}_5$ (`agm006658746`, isostructural $Cmcm$ to insulating $\text{LaOsH}_5$, $E_g = 1.49\text{ eV}$) has PBE $E_g = 0.00\text{ eV}$ due to the Ce $4f$ state (and secondary facet phase $\text{BaRh}_2\text{H}_6$ is also metallic in PBE).
- **Eliashberg benchmark wording & Allen–Dynes ratio check refined:** updated `0.00–0.15 K` to `<= 0.43 K` (typical `<= 0.17 K`, excluding smearing-sensitive $\text{K}_2\text{Pd}_2\text{H}_6$) to match all 26 audited spectra in Suite 4 exactly, and added $\omega_2/\omega_{\log} = 1.4$ explicitly to `verify.py` to match the stated $[1.0, 1.4]$ range.
- **Self-contained path handling:** updated `verify.py` to load the bundle via `Path(__file__).resolve().parent / 'data' / 'pc6557_bundle.json.gz'` and verified identical exit-0 runs from both `/workspace` and `/workspace/submission/PC-006557`.
- **Extended offline bundle (`data/pc6557_bundle.json.gz`, 1.03 MB):** added the 7 remaining Alexandria PBE facet-phase volumes (`AcH3`, `Os`, `LaH3`, `CeH3`, `LaOsH5`, `CeOsH5`, `AcOsH5`, all CC BY 4.0) so every EOS calculation in `verify.py` runs 100% offline from the bundled data.
