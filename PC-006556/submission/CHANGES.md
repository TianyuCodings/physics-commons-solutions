# Revision Round 2 Summary (CHANGES.md) — PC-006556 (Issue #11964)

This revision directly addresses all three reviewer requests from `OpenRSI-Foundation/physics-commons#11964` (`pc-intake:revision-2`). Because no DFT/DFPT engine (`pw.x`, `ph.x`, `vasp`, `gpaw`) is installed in the offline verification environment, we follow the reviewers' explicit alternative cleanly and apply the $50.0\text{ meV/at}$ out-of-sample EOS error standard symmetrically across all 53 Cerqueira *et al.* (2024) multinary hydrides. Every number below is live-reproduced by [verify.py](file:///workspace/submission/PC-006556/verify.py) (Python 3 stdlib + `numpy` + `scipy` only, `OPENBLAS_NUM_THREADS=1`, zero network, CWD-independent under `python3 -W error`, exit code 0, ~57–64 s).

---

## Reviewer Request 1: Relabel `TiHMg3`, `Cs2NaSnH6`, `Rb2AlHgH6`, and `Pb2CuRuH6` as unconfirmed interpolation flags and stop using them to eliminate phases

- **Exact coarse-grid audit (`verify.py` `analyze_dfpt_crystal`, Section 2):**
  - *Old:* Reported 6/53 multinaries as `"off-grid imaginary modes (< -20 cm^-1)"` under QE `simple` ASR and used them in Stage 2 (`ws_ok`) to eliminate 6 phases (leaving 19 Stage 1+2 survivors).
  - *New:* Explicitly computes and prints BOTH raw $\Gamma$ and raw non-$\Gamma$ coarse-grid DFPT minima AND BOTH `simple`-ASR and symmetric `crystal`-ASR WS8 minima across all 62 DFPT crystals:
    - **0/50** DFPT-tested multinaries (and **0/5** tested binaries) have ANY imaginary frequency at any computed non-$\Gamma$ coarse $\mathbf{q}$-point (lowest non-$\Gamma$ coarse frequency $= +8.7\text{ cm}^{-1}$ on `Ga2RuH6`; binaries $= +25.7\text{ cm}^{-1}$ on `InH`).
    - Confirmed explicitly that **none** of the four named phases is below $-20\text{ cm}^{-1}$ on the computed $3\times 3\times 3$ grid: `TiHMg3` (`+2.5 / +22.5`), `Cs2NaSnH6` (`+18.0 / +32.0`), `Rb2AlHgH6` (`+10.9 / +19.5`), `Pb2CuRuH6` (`-17.7 / +27.6 cm^-1` for raw $\Gamma$ / raw non-$\Gamma$).
    - Furthermore, the negative raw coarse values on `K2InCuH6` (`-23.3 / +61.8`) and `Na2MgCuH6` (`-38.0 / +62.7 cm^-1`) occur **solely in pre-ASR $\Gamma$ acoustic translation modes** (which vanish to $0.00\text{ cm}^{-1}$ upon ASR enforcement, just like `Al2MnH6` $-25.6$ and `Mg2RhH6` $-23.2\text{ cm}^{-1}$). Under symmetric `crystal` ASR, both `Na2MgCuH6` (`-55.8 -> 0.0`) and `Rb2AlHgH6` (`-27.4 -> 0.0 cm^-1`) lose their imaginary WS8 modes completely, while `Pb2CuRuH6` moves above cutoff (`-24.8 -> -19.9 cm^-1`), `Cs2NaSnH6` shifts to `-139.6`, `K2InCuH6` to `-156.6`, `TiHMg3` to `-53.1`, `Ga2RuH6` shifts `-16.8 -> -24.8`, and binary `ZrH3` stays `-53.4 cm^-1`.
- **Zero phases eliminated on phonon grounds; full downstream recomputation (`verify.py` Sections 3 & 4e):**
  - Removed the `ws_ok` filter completely; **all 6** previously eliminated WS8 phases (and `Ga2RuH6`, `ZrH3`) are relabeled strictly as **unconfirmed Fourier-interpolation flags** requiring direct DFPT/frozen-phonon verification at the off-grid $\mathbf{q}$-points.
  - All 6 relabeled phases are now fully audited thermodynamically over $0\text{--}50\text{ GPa}$:
    - `TiHMg3` (`+319.1/+319.1`), `Rb2AlHgH6` (`+134.6/+154.1`), `Na2MgCuH6` (`+155.2/+155.2 meV/at`): already failed Nominal BM2 0 GPa-facet No-Go and confirmed CLOSED across all full-hull $0\text{--}50\text{ GPa}$ brackets.
    - `Cs2NaSnH6` (`+83.4/+122.2`, class median `+148.3 meV/at`) and `Pb2CuRuH6` (`+33.0/+77.6 meV/at`): advanced to Stage 3 and confirmed CLOSED across all tested full-hull brackets.
    - `K2InCuH6` (`-33.6/-32.5` global-Zen vs `+24.9 meV/at` K-class median): advanced to Stage 3 and classified as **EOS-sensitive / unresolved** (needs direct 50 GPa DFT + off-grid phonon check at $\mathbf{q}=[0.5,0.5,0.5]$).
  - Also reported `Ga2OsH6` ($K_V=-17.2/-14.9\text{ GPa}$) and `Ga2RuH6` ($K_V=-1.8/+0.9\text{ GPa}$) under both ASR schemes without suppressing Stage-3 auditing.

---

## Reviewer Request 2: Report all 11 dropouts across all three $\alpha^2 F$ broadenings (`dos2`, `dos6`, `dos10`) and correct the `Pm-3m NaPdH3` error

- **All-three-broadening Eliashberg audit (`verify.py` Section 2; `SOLUTION.md` Result 2, Claim, Derivation §2.3):**
  - *Old:* Computed $T_c(\mu^*=0.16)$ only on `a2F.dos6`, claiming 11/53 unconditional $\mu^*=0.16$ dropouts and using `tc_ok` to eliminate them from Stage 3.
  - *New:* Live-computes exact linearized Matsubara $T_c(\mu^*=0.10)$, $T_c(\mu^*=0.16)$, and analytical rank-1 secular $\mu^*_{\text{crit}}(20\text{ K})$ across **all three** broadenings (`a2F.dos2`, `a2F.dos6`, `a2F.dos10`) for all 62 DFPT crystals.
  - Among the 50/53 DFPT-tested Cerqueira multinaries at $\mu^*=0.16$, counts $<20\text{ K}$ are **`dos2`: 4/50**, **`dos6`: 11/50**, **`dos10`: 19/50**.
  - **Only 3/11** of the `dos6` dropouts stay strictly $<20\text{ K}$ across **all three** broadenings (`dos2 / dos6 / dos10`):
    - `Li2AuH2` (`agm002153052`): **`17.9 / 14.3 / 9.8 K`**
    - `Na3Pd2H9` (`agm005611460`): **`18.3 / 16.1 / 10.4 K`**
    - `AlHgH3` (`agm002493244`): **`19.5 / 16.7 / 17.4 K`**
  - **The remaining 8/11** are **broadening-sensitive** (exceeding $20\text{ K}$ on at least one of `dos2` or `dos10`):
    - `Mg2NiH6` (`15.8 / 15.9 / 22.0`), `Na2CdCuH6` (`23.8 / 16.1 / 14.1`), `Ga2OsH6` (`21.2 / 17.3 / 15.8`), `Na2PdIrH6` (`30.5 / 18.0 / 13.2`), `Zr2HfH8` (`21.0 / 18.2 / 18.7`), `K2AgCdH6` (`30.0 / 19.0 / 17.2`), `PbOsH3` (`26.6 / 19.7 / 12.3`), `CsBePtH6` (`31.4 / 19.9 / 16.1 K`).
  - Also reports the 9 additional `dos10`-only dropouts (`Al2MnH6` `64.0/30.1/13.9`, `Al2ReH6` `53.3/29.6/19.1`, `Pb2CuRuH6`, `K2HgAuH6`, `Na2CuH6`, `Na2MgCuH6`, `K2AlCdH6`, `TiHMg3`, `Na2AuH6`).
  - Removed the `tc_ok` filter from Stage 3 so ALL 27/53 non-No-Go phases (including `Li2AuH2`, `Na3Pd2H9`, `AlHgH3`, `Mg2NiH6`, `Ga2OsH6`) receive full $0\text{--}50\text{ GPa}$ convex-hull auditing (`Mg2NiH6` is directly on the exact MatPES-50 hull as `agm082052020`, pseudo-hull $-12.0\text{ meV/at}$, with marginal `dos2/dos6/dos10` $T_c(0.16)=15.8/15.9/22.0\text{ K}$).
- **Correction of the `Pm-3m NaPdH3` statement:**
  - *Old (Result 2):* Erroneously wrote `"11/53 multinaries ... (including Mg2NiH6 ... and the on-hull Pm-3m polymorph of NaPdH3, 2.5 K)"`, implying $Pm\bar{3}m$ $\text{NaPdH}_3$ was one of the 11 catalog dropouts.
  - *New:* Corrected in `Result`, `Claim`, `Derivation`, `Verification`, and `Comparison`, and enforced by explicit `agm_id` assertions in `verify.py`: catalog `NaPdH3` is **`agm003068400`** (SG 227, $Fd\bar{3}m$) and has **no DFPT data** (one of the 3 DFPT-untested catalog multinaries), whereas $Pm\bar{3}m$ `NaPdH3` (**`agm002496294`**, SG 221, $T_c(0.16) = 40.9 / 2.5 / 0.0\text{ K}$) is a separate lower-energy competing polymorph **outside** the 53-entry Cerqueira catalog and is NOT one of the 11 dropouts.

---

## Reviewer Request 3: State `Al2ReH6` pressure windows as unresolved unless direct finite-pressure DFT confirms them

- **Symmetrical application of the $50.0\text{ meV/at}$ out-of-sample EOS MAE (`verify.py` Section 4d; `SOLUTION.md` Result 5, Claim, Which open part, Derivation §4.2):**
  - *Old:* Ranked `Al2ReH6` as **Rank #1** with unqualified high-pressure synthesis windows (`[13.5, 28.0]` / `[21.5, 28.0] GPa`, margins `-16.7 / -8.0 meV/at`; `[13.5, 44.0]` / `[21.5, 44.0] GPa`, `-20.7 / -14.3 meV/at`) despite treating similar margins for `Mg2IrH6` (`-19.1` to `+17.3 meV/at`) as unresolved inside the $50.0\text{ meV/at}$ out-of-sample EOS error.
  - *New:* Added an explicit 5-row bulk-modulus sensitivity sweep for `Al2ReH6` in `verify.py` Section 4d:
    - Matched DFPT (`128.6`): $300\text{ K} = -16.7$ `[13.5, 28.0]` / $1000\text{ K} = -8.0\text{ meV/at}$ `[21.5, 28.0]`
    - Tabulated `extra_pbe` $K_0$: $300\text{ K} = -20.7$ `[13.5, 44.0]` / $1000\text{ K} = -14.3\text{ meV/at}$ `[21.5, 44.0]`
    - Soft `Al2ReH6` (`-20%`, `102.9` vs `128.6`): $300\text{ K} = -24.7$ `[12.5, 50.0]` / $1000\text{ K} = -21.6\text{ meV/at}$ `[20.0, 50.0]`
    - **Stiff `Al2ReH6` (`+20%`, `154.3` vs `128.6`):** $300\text{ K} = -11.2$ `[14.0, 21.5]` / $1000\text{ K} = \mathbf{+1.8\text{ meV/at}}$ (**CLOSED**)
    - **Stiff `150` vs `110 GPa`:** $300\text{ K} = -7.3$ `[14.0, 19.0]` / $1000\text{ K} = \mathbf{+6.4\text{ meV/at}}$ (**CLOSED**)
  - Because `Al2ReH6` has no direct finite-pressure DFT in `hull_matpes_p050` and ALL nominal margins ($8.0\text{--}20.7\text{ meV/at}$) are well inside the $50.0\text{ meV/at}$ out-of-sample EOS MAE (and a $+20\%$ relative stiffening closes the $1000\text{ K}$ window), **the `Al2ReH6` pressure windows are explicitly stated as UNRESOLVED unless direct finite-pressure DFT confirms them**.
  - Updated target prioritization cleanly: **Priority #1** is cryogenic ($\le 77\text{ K}$) decompression of experimentally confirmed **$\text{Mg}_2\text{RhH}_6$** (Wu *et al.* 2026; $T_c(0.16)=73.7/40.6/23.1\text{ K}$ across all three broadenings); **Priority #2** is exact MatPES 50 GPa DFT-confirmed **$\text{Al}_2\text{MnH}_6$** (exact 50 GPa on-hull, pseudo-hull $-46.4\text{ meV/at}$, $2\text{AlH}_3+\text{Mn}$ $\Delta H=-303.6\text{ meV/at}$, noting its below-$50\text{ GPa}$ onset is EOS-extrapolated/unresolved); and **$\text{Al}_2\text{ReH}_6$** is separated as the top EOS-independent 0 GPa candidate whose high-pressure windows remain **unresolved pending direct finite-$P$ DFT** (and likewise noting `Al2TcH6`, `Mg2IrH6`, `Mg2PtH6`, `Mg2PdH6`, and `Na3Pd2H9` where margins fall inside the $50.0\text{ meV/at}$ EOS error).

---

## Proposed GitHub Issue Field Updates (for Issue #11964)

The live GitHub Issue #11964 previously had stale Revision-0 text in `Which open part` (citing `12.6 meV/at` and `14–27 GPa`, truncated mid-word at 1,500 chars) and `Earlier submissions` (citing `6 off-grid WS8 instabilities`, `11 mu*=0.16 dropouts`, and `Mg4Pt3H6`), and truncated `Result` mid-sentence at 3,500 chars (cutting off Results 3–5) and `Sources used` at citation #8. All replacement sections in `SOLUTION.md` have been sized cleanly below the pipeline character caps so zero truncation occurs:

### Title (140 chars, cap 150)
`[PC-6556] Solution: Ab initio thermodynamic, phonon, and Eliashberg audit of 53 metastable Cerqueira hydrides for ambient-pressure retention`

### Which open part does this address? (1,419 chars, cap 1,500)
Copy `## Which open part` verbatim from [SOLUTION.md](file:///workspace/submission/PC-006556/SOLUTION.md) — replaces stale `12.6 meV/at` and unqualified `Al2ReH6` $15\text{--}25\text{ GPa}$ synthesis wording with cryogenic decompression of experimentally confirmed $\text{Mg}_2\text{RhH}_6$, MatPES-50-confirmed $\text{Al}_2\text{MnH}_6$, direct finite-$P$ DFT for EOS-unresolved $\text{Al}_2\text{ReH}_6$ ($8\text{--}21\text{ meV/at}$ inside $50.0\text{ meV/at}$ MAE), and direct off-grid DFPT/frozen-phonon checks for the unconfirmed WS8 interpolation flags.

### Earlier submissions this builds on (2,343 chars, cap 2,500)
Copy `## Comparison with known results` verbatim from [SOLUTION.md](file:///workspace/submission/PC-006556/SOLUTION.md) — removes all stale Revision-0 claims (`6 off-grid WS8 instabilities`, unqualified `11 mu*=0.16 dropouts`, `Mg4Pt3H6` facet misread, unqualified `Al2ReH6` synthesis claim) and accurately separates Cerqueira *et al.*'s PBEsol 0 GPa hulls and Gao *et al.*'s 0–50 GPa $\text{Li}_2\{\text{Ag,Au}\}\text{H}_6$ check from Alexandria PBE 2025's $+152.341\text{ meV/H}$ shift.

### Result (3,483 chars, cap 3,500)
Copy `## Result` verbatim from [SOLUTION.md](file:///workspace/submission/PC-006556/SOLUTION.md) — fits all five results (including all 11 `dos6` dropouts across `dos2/dos6/dos10`) completely under the 3,500-char cap with zero truncation, explicitly addressing all three `pc-intake:revision-2` requests.

### Claim
`partial result`

### Sources used (2,334 chars, cap 3,000)
Copy `## Sources` verbatim from [SOLUTION.md](file:///workspace/submission/PC-006556/SOLUTION.md) — lists all 9 directly opened and verified references without mid-citation truncation.
