# Revision Summary (CHANGES.md) — PC-006556 (Issue #11964)

This revision directly addresses all three reviewer requests from `OpenRSI-Foundation/physics-commons#11964` (`pc-intake:revision-1`), plus three factual/numerical bugs uncovered during the full code audit. Every number below is live-reproduced by [verify.py](file:///workspace/submission/PC-006556/verify.py) (exit code 0, CWD-independent via `Path(__file__).resolve().parent`).

---

## Reviewer Request 1: Withdraw/qualify "strict obstructions for 50/53, including all three named examples" and report bulk-modulus sensitivity for each named example

- **Claim withdrawn & replaced:** Removed all claims of `"strict obstructions for 50/53, including all three named examples"` from `## Result`, `## Claim`, and `## Derivation`. Replaced with a transparent classification separating (a) EOS-independent $0\text{ GPa}$ flags, (b) EOS-dependent nominal obstructions, (c) bulk-modulus-sensitive / unresolved candidates requiring direct finite-$P$ DFT, and (d) the 3 prioritized non-radioactive positive-$U$ $Fm\bar{3}m$ $X_2M\text{H}_6$ targets.
- **Dual EOS calibration added (`verify.py` Section 3):**
  - *In-sample BM2 calibration (known $V_{50}$, 12 persistent MatPES hydrides):* Fixed a unit-cell multiplicity bug on `Sr2H6Pt` (`agm003222650`, $Z_0 = 18$ atoms divided by $Z_{50} = 9$ atoms in the previous script), correcting the 12-hydride MAE from **`12.6 meV/at`** (old) to **`6.7 meV/at`** ($\text{RMSE} = 10.0$, $\max = 28.0\text{ meV/at}$ on LiH), and **`14.1 meV/at`** across 5 cross-database hydrides.
  - *Out-of-sample DFPT-$K_V \to 50\text{ GPa}$ benchmark (5 hydrides on MatPES 50 GPa):* Newly computed; shows **$\text{MAE} = 50.0\text{ meV/at}$** (range $-99.4\text{ to }+47.6\text{ meV/at}$), with 0 GPa DFPT $K_V$ systematically softer than finite-$P$ stiffness across all Mg–TM hydrides (`Mg2IrH6` $-99.4$, `Mg2PtH4` $-47.2$, `Mg2NiH6` $-42.7\text{ meV/at}$).
- **Named Example #1 — $\text{Mg}_2\text{IrH}_6$ (`verify.py` Section 4a):**
  - *Old:* Reported only MatPES-fit $K_6=83.9$ / $K_5=65.0$ / $K_7^{\text{FCC}}=84.0\text{ GPa}$, claiming closed window at $+10.6 / +11.2\text{ meV/at}$ ($300/1000\text{ K}$).
  - *New:* Reclassified as **bulk-modulus-sensitive / marginally bypassed** (NOT a strict BM2 obstruction). Live-computed full table showing:
    - Pairing DFPT $\text{Mg}_2\text{IrH}_5$ (`agm006138393`, $53.7\text{ GPa}$, explicitly noting it is a more open polymorph at $v_{\text{pa}}=10.78\text{ \AA}^3/\text{at}$ than $I4mm$ `agm005867299` at $9.09\text{ \AA}^3/\text{at}$) and DFPT $\text{Mg}_2\text{IrH}_6$ ($62.8\text{ GPa}$) with $K_7^{\text{FCC}}=84.0\text{ GPa}$ makes $\text{Mg}_2\text{IrH}_6$ **favorable** across **`[29.6, 50.0] GPa`** at $1000\text{ K}$ ($\min\Delta G = \mathbf{-8.3\text{ meV/at}}$ topotactically; **$-19.1\text{ meV/at}$** over `[29.5, 50.0] GPa` full-hull), confirming the reviewer's exact observation.
    - Consistent DFPT-scale (`53.7, 62.8, 62.8`), DFPT + stiffer H7 (`53.7, 62.8, 70.0`), equal stiffness (`83.9`), rigid solids, and previous MatPES-fit (`65.0, 83.9, 84.0`) yield closed margins of $+5.0\text{ to }+17.3\text{ meV/at}$—still comparable to in-sample ($6.7\text{--}14.1\text{ meV/at}$) and well below out-of-sample ($50.0\text{ meV/at}$) EOS uncertainty.
    - Retains the EOS-independent $P=0$ negative curvature ($U_{\text{eff}}^{\text{FCC}} = -0.2131\text{ eV/H}$, $0\text{ GPa}$ disproportionation margin $+11.8\text{ meV/at}$), unfavorable harmonic ZPE ($+103.0\text{ meV/H}$), steepest 1-bar outgassing ($-813.7\text{ meV/H}$), and experimental conversion to $\text{Mg}_2\text{IrH}_7$ (Sinha *et al.* 2026).
- **Named Example #2 — $\text{Mg}_2\text{PtH}_6$ (`verify.py` Section 4b):**
  - *Old:* Claimed "triply obstructed" based primarily on Group-9/10 $K_0=80\text{ GPa}$ ($+67.0/+103.0\text{ meV/at}$), while citing unfloored DFPT $K_V=56.8\text{ GPa}$ ($-24.9/+9.4\text{ meV/at}$) only in passing without comparing $+9.4$ against the calibration error or varying $K(\text{Mg}_2\text{PtH}_4)$.
  - *New:* Reclassified as **bulk-modulus-sensitive at high $P$** (NOT strictly obstructed). Live-computed 7-row sensitivity sweep across $K(\text{Mg}_2\text{PtH}_6) \in \{56.85, 60.6, 65.0, 80.0\text{ GPa}\}$ and $K(\text{Mg}_2\text{PtH}_4) \in \{79.8\text{ (DFPT)}, 87.9\text{ (MatPES-fit)}, 101.8\text{ (prev)}\}$:
    - Previous DFPT + hardcoded (`56.85`, `101.8`): **$-24.7\text{ meV/at}$** ($[39.0, 50.0]\text{ GPa}$, $300\text{ K}$) / **$+9.7\text{ meV/at}$** ($1000\text{ K}$; $-24.9/+9.4$ when rounding $56.847 \to 56.8\text{ GPa}$).
    - DFPT + MatPES-fit (`56.85`, `87.9`): $-10.0$ ($[46.5, 50.0]\text{ GPa}$) / $+24.3\text{ meV/at}$.
    - Consistent DFPT (`56.85`, `79.8`): $+12.0$ ($300\text{ K}$, within calibration error) / $+46.4\text{ meV/at}$ ($1000\text{ K}$).
    - Global-Zen + MatPES-fit (`60.6`, `87.9`): $+8.8 / +43.1\text{ meV/at}$.
    - Moderate stiff (`65.0`, `87.9`) to Group-9/10 analogy (`80.0`, `87.9`): $+28.7\text{ to }+85.7$ ($300\text{ K}$) / $+63.1\text{ to }+120.1\text{ meV/at}$ ($1000\text{ K}$).
    - Cubic vs insulating $P2_1/c$ crossover reported across $K_6 \in [56.85, 80.0]$: $P_{\text{poly}} = 18.5\text{--}24.4\text{ GPa}$ (old text cited $14.2\text{ GPa}$ without $K_0$ dependence).
- **Named Example #3 — $\text{KInH}_3$ (`verify.py` Section 4c):**
  - *Old:* Tested only fixed $K(\text{KInH}_3) = 30.0\text{ GPa}$ across three competitor brackets.
  - *New:* Swept $K(\text{KInH}_3) \in \{20.0, 25.0, 30.0, 35.0\text{ GPa}\}$ across all three competitor brackets with explicit $V_{50}/V_{50}^{\text{Zen}}$ ratios (`0.924, 0.983, 1.032, 1.074`), plus full-hull BM2 ($+68.0/+125.2\text{ meV/at}$) and exact linear concavity upper bound ($+4.7/+90.1\text{ meV/at}$) at DFPT $30.0\text{ GPa}$. Shows strong obstruction for all $K_0 \ge 30.0\text{ GPa}$ ($V_{50}/V_{50}^{\text{Zen}} \ge 1.032$, consistent with the K/Rb/Cs-hydride MatPES-50 median $1.039$), narrowing to $+3.7\text{ meV/at}$ at $K_0 = 25.0\text{ GPa}$ ($V_{50}/V_{50}^{\text{Zen}} = 0.983 < 0.990$ K-hydride floor) and flipping negative at $20.0\text{ GPa}$.

---

## Reviewer Request 2: Compute all unsupported verdicts or mark them as untested, and report the unprinted 50 GPa values below the MatPES competing hull

- **Unprinted 50 GPa (0 K, extrapolated) values now printed for all 19 Stage 1–2 survivors (`verify.py` Section 3):** Explicitly reports all 5 remaining phases below the MatPES 50 GPa competing hull under global Zen-floored $K_{\text{phys}}$:
  - `K2HgAuH6`: **`-415.2 meV/at`** (`K_phys = 16.7 GPa`)
  - `Na2AuH6`: **`-83.9 meV/at`** (`K_phys = 23.3 GPa`)
  - `K2LiCuH6`: **`-43.1 meV/at`** (`K_phys = 21.1 GPa`)
  - `Mg2PdH6`: **`-34.6 meV/at`** (`K_phys = 61.0 GPa`, `[DFPT UNTESTED]`)
  - `Ga2RuH6`: **`-18.4 meV/at`** (`K_phys = 50.5 GPa`, `K_V^DFPT = -1.8 GPa < 0`)
- **All 12 "remaining" phases now live-computed over $0\text{--}50\text{ GPa}$ at $300\text{ K}$ & $1000\text{ K}$ (`verify.py` Section 4e):**
  - *Old:* Asserted all 12 were intercepted at $1000\text{ K}$ without computing them in `verify.py` (including an unsupported `+18.6 to +61.9 meV/at` claim for `K2HgAuH6`).
  - *New:* Full multi-phase $0\text{--}50\text{ GPa}$ LP convex-hull calculation across global Zen floor (BM2 + exact concavity upper bound) and cation-class Zen median yields:
    - **7/12 closed across all tested brackets at $300\text{ K}$ & $1000\text{ K}$:** `Mg2SrPtH8` ($+122.3/+127.8$), `Na2AgH6` ($+78.2/+79.3$), `Mg2BaPtH8` ($+113.9/+140.4$), `Li2CuH6` ($+71.5/+123.0$), `K2InAgH6` ($+27.5/+75.2$), `NaPdH3` SG 227 ($+134.0/+134.0$), `Na2SiPdH6` ($+113.9/+113.9\text{ meV/at}$).
    - **2/12 closed at $1000\text{ K}$ but EOS-sensitive at $0\text{--}300\text{ K}$:** `Ga2RuH6` ($-7.1/+55.4\text{ meV/at}$ global-Zen; $+209.1\text{ meV/at}$ class-median; plus $K_V^{\text{DFPT}}=-1.8\text{ GPa}<0$) and `Mg2PdH6` ($-12.6/+21.7\text{ meV/at}$ global-Zen; $+122.1\text{ meV/at}$ class-median; **DFPT-untested**).
    - **3/12 open even at $1000\text{ K}$ under global Zen floor & explicitly marked EOS-sensitive / unresolved without direct 50 GPa DFT:** `K2HgAuH6` (`-307.9` global-Zen vs `+66.9 meV/at` K-class median), `Na2AuH6` (`-77.7` vs `+89.1 meV/at`), `K2LiCuH6` (`-43.1` vs `+148.5 meV/at`).
- **Full-hull pressure windows now live-computed for all 5 $X_2M\text{H}_6$ systems (`verify.py` Section 4d):**
  - *Old:* Reported full-hull windows in the table (`14–27 / 23–27` for `Al2ReH6`, `12–45 / 20–45` for `Mg2RhH6`, `22–>50 / 27–>50` for `Al2MnH6`, `~18 / closed` for `Al2TcH6`) without computing them in `verify.py`.
  - *New:* Live-computed across consistent $K_0$ brackets in `verify.py`:
    - `Al2ReH6`: `[13.5, 28.0]` ($-16.7$) / `[21.5, 28.0] GPa` ($-8.0\text{ meV/at}$) with matched DFPT $128.6\text{ GPa}$; `[13.5, 44.0]` ($-20.7$) / `[21.5, 44.0] GPa` ($-14.3\text{ meV/at}$) with tabulated `extra_pbe` $K_0$.
    - `Mg2RhH6`: `[9.5, 50.0]` / `[15.0, 50.0]` (DFPT $65.6$), `[10.5, 47.0]` / `[18.0, 47.0]` (Group-9 $80.0$), and **`[12.0, 35.5]` / `[25.0, 35.5] GPa`** using Wu *et al.* (2026) experimental EOS ($96.1/83.5\text{ GPa}$).
    - `Al2MnH6`: `[20.5, 50.0]` / `[27.5, 50.0]` (MatPES-fit $126.7$) and `[22.5, 50.0]` / `[32.0, 50.0] GPa` (matched DFPT $144.6\text{ GPa}$).
    - `Al2TcH6`: `[15.5, 19.5]` ($-5.1$) / Closed ($+9.3\text{ meV/at}$) with matched DFPT $134.1\text{ GPa}$; `[15.5, 23.0]` ($-7.5$) / Closed ($+3.8\text{ meV/at}$) with tabulated `extra_pbe` $K_0$.
- **$R\bar{3}m$ (SG 166) $X_2M\text{H}_7$ comparison now live-computed (`verify.py` Section 4d):**
  - *Old:* `verify.py` loaded `E7r, V7r` for `X2MH7(166)` on line 656 but never used them.
  - *New:* Live-computes $\Delta V_{6\to 7}^{R\bar{3}m}$ ($+15.29\text{ to }+28.05\text{ \AA}^3/\text{H}$), $R\bar{3}m \to Fm\bar{3}m$ transition pressures ($7.6\text{--}21.2\text{ GPa}$), and $R\bar{3}m$ destabilization pressures vs $X_2M\text{H}_6+\tfrac{1}{2}\text{H}_2$ ($3.9\text{--}18.6\text{ GPa}$ at $300\text{ K}$, $1.4\text{--}14.9\text{ GPa}$ at $1000\text{ K}$) for all 5 $X_2M\text{H}_6$ systems, and includes `X2MH7(166)` directly in the full-hull LP.
- **Explicit UNTESTED flags:** Marked `Mg2PdH6`, `NaPdH3` (SG 227), and `Li2CuGaH6` as **DFPT-untested** (absent from `dfpt_raw`), and marked direct 50 GPa DFT and $X_2M\text{H}_7$ competition as **untested** for all 12 remaining phases (and `Mg2PtH6` / `KInH3`).

---

## Reviewer Request 3: Restate the "Volume-Turnover No-Go Theorem" with the missing condition

- **Mathematical restatement (`SOLUTION.md` §3):** Restated as the **Single-Crossing Volume-Turnover No-Go Criterion**, explicitly adding the required hypothesis that $\Delta V_{\text{rxn}}(P,T) \equiv \Delta V_{\text{solids}}(P) - \nu_{\text{H}} v_{\text{H}}(P,T)$ satisfies single-crossing (quasiconvexity) on $[0, P_{\max}]$—changing sign at most once, from $-$ to $+$—and explaining why $\Delta V_{\text{solids}}(P) > 0$ and $\partial_P v_{\text{H}} < 0$ alone fail when $\Delta V_{\text{solids}}'(P) < 0$ (and specifying the additional tail condition $\Delta V_{\text{rxn}} \ge 0\ \forall P \ge P^*$ for global $[0,\infty)$ non-stabilizability).
- **Live verification & concrete in-catalog counterexample (`verify.py` Section 3):** Implemented exact analytical `joubert_vH_A3(P, T)` (verified against finite differences to $<10^{-5}\text{ \AA}^3/\text{H}$) and audited sign changes and monotonicity of $\Delta V_{\text{rxn}}(P, 300\text{ K})$ across all 53 multinaries on $[0, 150\text{ GPa}]$:
  - *Rigid solids:* 53/53 strictly convex (0 non-monotonic), 18/18 No-Go satisfy single-crossing globally on $[0, \infty)$.
  - *Nominal BM2 (Zen-floored):* **37/53** have non-monotonic $\Delta V_{\text{rxn}}(P)$; **25/26** No-Go phases satisfy single-crossing on $[0, 150\text{ GPa}]$, while **1/26 (`Na2AuH4`)** explicitly violates single-crossing with **two sign changes** `[(-1, +1), (+1, -1)]` (local min $+67.1\text{ meV/at}$ at $10.6\text{ GPa}$, local max $+68.5\text{ meV/at}$ at $26.4\text{ GPa}$, $+52.1\text{ meV/at}$ at $150\text{ GPa}$, crossing zero at $222.0\text{ GPa}$ under BM2 extrapolation).
  - *Adversarial BM2:* 3/3 No-Go phases satisfy single-crossing on $[0, 150\text{ GPa}]$.

---

## Additional Factual / Code Corrections Caught During Audit

1. **Corrected `Mg2PtH6` 0 GPa raw facet stoichiometry:** Previous `SOLUTION.md` misread Alexandria formula `Mg4(HPt)3` (`agm006359380`, SG 10) as Lu *et al.*'s $Im\bar{3}m$ $\text{Mg}_4\text{Pt}_3\text{H}_6$. Corrected to $\text{Mg}_4\text{Pt}_3\text{H}_3$ (`0.222 MgH2 + 0.370 Mg4(HPt)3 + 0.407 H2`), noting Lu *et al.* (2025) independently discovered $Im\bar{3}m$ $\text{Mg}_4\text{Pt}_3\text{H}_6$, pushing $\text{Mg}_2\text{PtH}_6$ to $\sim 220\text{ meV/at}$ above the 0 GPa hull.
2. **Corrected adversarial No-Go 3-phase list:** Previous `SOLUTION.md` listed `Li2CuGaH6, Na2PdIrH6, Na2MgCuH6`, whereas the actual script output is **`K2AlCdH6, Li2CuGaH6, Na2MgCuH6`** (now asserted directly in `verify.py`).
3. **Corrected minor rounding & path handling:** `Zr2HfH8` $T_c(\mu^*=0.16)$ updated from `18.1 K` to exact `18.2 K`; updated bundle loader in `verify.py` to `Path(__file__).resolve().parent / "data" / "pc6556_bundle.json.gz"`.
