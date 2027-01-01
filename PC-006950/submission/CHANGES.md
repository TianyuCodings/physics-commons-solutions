# Revision Summary for PC-006950 (Issue #12990)

This revision addresses both numbered reviewer requests on issue `#12990` in full, updating both `SOLUTION.md` and `verify.py` and re-verifying all primary literature (including Source Data from Ambadi Thody et al., 2024).

---

## Response to Reviewer Request 1: Theorem 1 Packing Bound & Uncapped Recomputations

**Reviewer request:**
> 1. Please correct the packing bound in Theorem 1: dividing by the mass of an equimolar ten-enzyme set bounds PPAT only if all ten enzymes condense in the same fraction, whereas PPAT alone gives `min(1, rho_max V_cond / M_PPAT)`, which reaches 1 at 30 bodies of 300 nm diameter, so either justify co-condensation at equal fractions with evidence or recompute the headline gain ranges, the attribution table, the 0-10% share of the intact-cell ratio and the required per-PPAT factor of 27-126 without that cap (your own uncapped ranges are 0.50-1.99 for n=1 and 0.25-4.00 for n=2).

**What was checked in the primary literature:**
- Empirical purinosome literature does **not** justify equal condensed fractions or 1:1 equimolar ten-enzyme co-condensation as an unconditional bound on PPAT:
  - Endogenous HeLa copy numbers span $15.4\times$ (`PPAT` $4.94\times 10^5$ copies, $M_{\rm PPAT} = 0.04707\,\text{pg}$ vs. `PAICS` $7.59\times 10^6$ copies; Itzhak et al., 2016).
  - Live-cell FRAP separates a slow core complex (`PPAT, GART, PFAS`, $0.007\text{–}0.009\,\mu\text{m}^2/\text{s}$) from faster peripheral enzymes (`PAICS, ADSL`, $0.018\text{–}0.019\,\mu\text{m}^2/\text{s}$) and highly dynamic `ATIC` ($0.075\,\mu\text{m}^2/\text{s}$; Kyoung et al., 2015; Pedley et al., 2022 *JBC*, which explicitly notes equimolar distribution is a modeling assumption).
  - Pareek et al. (2021 *Mol. Cell*) explicitly list purinosome stoichiometry as unresolved and note that cluster channeling relieves fixed 1:1 stoichiometry.

**Exact changes made:**
1. **Corrected Theorem 1 (`Derivation §1`, `Result #1`, `verify.py`):**
   - Restated Theorem 1 as the exact general multi-enzyme mass budget $\sum_{k=1}^K f_k M_k + M_{\rm other,I} \le \rho_{\max} V_{\rm cond}$ plus the **unconditional single-species bound** $f_{\rm PPAT} \le f_{\rm PPAT}^{\rm single}(\phi, \rho_{\max}) = \min(1, \rho_{\max} V_{\rm cond} / M_{\rm PPAT})$.
   - Confirmed explicitly that $f_{\rm PPAT}^{\rm single}$ equals $0.0751\text{–}0.1126$ at lower endogenous geometry ($N_p = 10, d = 150\,\text{nm}$), $0.6952$ ($200\,\text{mg/mL}$) to **$1.000$** ($300\,\text{mg/mL}$) at nominal geometry ($N_p = 20, d = 250\,\text{nm}$), and **$1.000$** across $160\text{–}300\,\text{mg/mL}$ at upper endogenous geometry ($N_p = 30, d = 300\,\text{nm}$), saturating $f_{\rm PPAT}^{\rm single} = 1$ at $d = 215.4\text{–}282.2\,\text{nm}$ for $N_p = 20\text{–}30$.
   - Relegated all multi-enzyme packing limits (`core-3 eq`, `core-6 eq`, `10-enzyme eq`, and equal-fraction `all-11`) to explicitly labeled, model-dependent conditional special cases.
2. **Recomputed ALL headline gains, Monte Carlo distributions, intact-cell shares, required $A_I$, attribution table, and Peeples–Rosen comparison WITHOUT the equimolar-10 cap** (and also verified Theorem 4's reaction–diffusion bounds up to equimolar-6 at $300\,\text{mg/mL}$ and 100% pure-species $300\,\text{mg/mL}$ ceilings):

| Quantity | Previous submission (equimolar-10 capped, $f_{\rm PPAT} \le 0.204$) | Revised submission (uncapped / single-species $f_{\rm PPAT}^{\rm single} \le 1.000$) |
|---|---|---|
| Unconditional steric bound $f_{\rm PPAT}$ ($N_p=20\text{–}30, d=250\text{–}300\,\text{nm}$) | $0.0525\text{–}0.2040$ (`M_eq10`) | **$0.6952\text{–}1.0000$** (nom) and **$1.0000$** (upper, $160\text{–}300\,\text{mg/mL}$); MC median $0.537$, $19.5\%$ at $1.000$ |
| Passive gain $\mathcal{E}_{\rm MA}$ on $p_{\rm PRPP} \in [0.5, 2.0]$ ($\kappa=1$) | $0.898\text{–}1.202$ ($n_H=1$); $0.847\text{–}1.612$ ($n_H=2$) | **$0.501\text{–}1.989$** ($n_H=1$); **$0.250\text{–}4.000$** ($n_H=2$) |
| Passive gain $\mathcal{E}_{\rm MA}$ on non-ATPase phospho buffer proxy $[0.14, 1.5]$ ($\kappa=1$) | *(not separated)* | **$0.141\text{–}1.496$** ($n_H=1$); **$0.020\text{–}2.250$** ($n_H=2$) |
| Passive gain $\mathcal{E}_{\rm MA}$ on full uncorrected buffer range $[0.14, 35]$ ($\kappa=1$) | *(replaced by $\sqrt{35}=5.92$)* | **$0.141\text{–}29.46$** ($n_H=1$, nom $21.5\times$); **$0.020\text{–}1180$** ($n_H=2$, nom $852\times$) |
| Passive gain with mobility slowdown ($\kappa \in [1/7, 1/4]$) on $p_{\rm PRPP} \in [0.14, 2.0]$ | $0.811\text{–}0.974$ ($n_H=1$); $0.803\text{–}1.000$ ($n_H=2$) | **$0.020\text{–}0.962$** ($n_H=1$); **$0.003\text{–}1.000$** ($n_H=2$) — still $\le 1.000$ without steric cap! |
| Required per-PPAT $A_I$ for $R_{\rm ch/diff} = 7$ | $27.3\text{–}126.4\times$ (forced by `eq10` cap) | **$\ge 3.07\times$** at nom $200\,\text{mg/mL}$ ($f=0.695$); **no steric lower bound $>1$** at nom $300\,\text{mg/mL}$ or upper $300\,\text{nm}$ ($f=1.0$; $A_I=1$ at $f=0.875$); **$3.77\text{–}5.17\times$** from Sha 2026 + Pareek 2020 ($f=0.575\text{–}0.650$, now sterically feasible at nominal $250\,\text{nm}$!); $27.3\text{–}126.4\times$ kept only as labeled `eq10` reference |
| Share of intact-cell flux explained by passive co-partitioning | Unconditional "$0\text{–}10\%$ ($n_H=1$) / $0\text{–}20\%$ ($n_H=2$)" | **Explicitly conditional on $(p_{\rm PRPP}, n_H, \kappa)$:** at $p \in [0.14, 1.5], \kappa=1$, $0\text{–}8.3\%$ ($n_H=1$) / $0\text{–}21\%$ ($n_H=2$) of $7\times$ excess ($0\text{–}18\%$ / $0\text{–}45\%$ of $2.8\times$ MTM1-KO excess at $f=0.65$); at $p \in [0.5, 2.0], \kappa=1$, $0\text{–}16.5\%$ ($n_H=1$) / $0\text{–}50\%$ ($n_H=2$) of $7\times$ excess (up to $100\%$ of $2.91\times$ at $p=2, n_H=2, f=0.637$); $0\%$ throughout $[0.14, 2.0]$ with crowding slowdown $\kappa \in [1/7, 1/4]$; **invariant $0\%$** of isotope disequilibrium, AICAR hotspots, and branchpoint shift at all $(f_{\rm PPAT}, p_{\rm PRPP})$ |
| Peeples & Rosen $\mu=3$ intrinsic $K_M$ shift ($p_S=1, n_H=1$) | $1.07\times$ (MC 90% CI $[1.02, 1.20]$, `eq10`) | **$2.89\times$** at $f=1$; MC median **$1.93\times$** (90% CI $[1.28, 2.90]$ under $f_{\rm PPAT}^{\rm single}$) |
| Theorem 4 5-PRA / AICAR / $P_{\rm chain}$ checks | Evaluated only at `eq10@200` ($E_I = 262.9\,\mu\text{M}$) | Also verified up to `eq6@300` ($629.6\,\mu\text{M}$: $P_{\rm chain} \le 6.0\times 10^{-9}$) and **100% pure GART/PPAT at $300\,\text{mg/mL}$** (5-PRA rescue $<1.004\text{–}1.008\times$; AICAR free molecules $\le 8.05$ vs. $\ge 10^6$, $\tau_{\rm res} \ge 3.88\,\text{s}$) |

---

## Response to Reviewer Request 2: Correcting Ambadi Thody et al. (2024) & Conditional $p_{\rm PRPP}$ Analysis

**Reviewer request:**
> 2. Please correct the use of Ambadi Thody et al. (2024): the roughly twofold compression of log partition coefficients in cell lysate and extract was measured on the drug library, not on natural metabolites, so the extract-corrected range and metabolome-wide ceiling for PRPP are not measured values, and the passive gain should be stated as conditional on an assumed PRPP partition coefficient, showing how it changes over a justified range including the uncorrected buffer values.

**Primary-source audit performed:**
- Downloaded and inspected Ambadi Thody et al. (*Nat. Chem.* 16, 1794–1802, 2024, `PMC11527791`) together with its Supplementary Tables 2 & 7 (`MOESM3_ESM.xlsx`, `MOESM8_ESM.xlsx`) and Source Data for Figs. 1 & 4 (`Figure_1C_Combined_PC_Data.csv`, `Figure_4_Data_Plotted.xlsx`).
- Confirmed directly:
  1. Figure 4 (U2OS lysate & *Xenopus* oocyte extract) tested **549 FDA drug-library compounds and ZERO natural metabolites** from Supplementary Table 2.
  2. **PRPP was not in the 199-metabolite library** (and the three sugar-phosphate entries did not yield quantified PCs in Supp. Table 7).
  3. What *is* directly measured in simple buffer is the SUMOSIM metabolite range **$p_S \in [0.14, 35]$** (main text p. 1795; $N=66$ quantified metabolites: median $0.82$, 90th percentile $2.01$) and exact buffer PCs for purine/phosphorylated species (`IMP` $0.98\text{–}1.21$; `GMP` $0.16\text{–}1.26$; `AMP` $0.55\text{–}1.08$ in non-ATPase condensates SUMOSIM/SH3PRM/cGASDNA vs. $26.3$ in ATPase Dhh1; `GlcNAc-1-P` $0.85$; `UDP-D-glucose` $1.30$; `sn-glycerol-3-phosphate` $1.34\text{–}1.35$).

**Exact changes made:**
1. **Removed all unmeasured "extract-corrected" claims:**
   - Removed the claim that $p_{\rm PRPP} \in [0.5, 2.0]$ is an "extract-corrected polar metabolite range" and removed the claim that $p_{\rm PRPP} \le \sqrt{35} = 5.92$ is an "absolute metabolome-wide extract ceiling." Whenever the drug-compression extrapolation $[\sqrt{0.14}, \sqrt{35}] = [0.374, 5.916]$ is mentioned for cross-reference, it is explicitly labeled as an *unmeasured drug-library extrapolation*.
   - Also corrected **Section 5 (allosteric PPAT nucleotide-feedback relief)**, replacing the unmeasured "cell-extract exclusion floor $\sqrt{0.14} = 0.374$" ($1.65\times$) with the **actual measured buffer nucleotide PCs** from Ambadi Thody et al. (2024): `IMP` ($1.21 \implies 0.91\times$), `GMP` ($0.69 \implies 1.21\times$ in SUMOSIM; $0.158 \implies 2.56\times$ in SH3PRM), `AMP` ($0.61 \implies 1.28\times$ in SUMOSIM; $0.55 \implies 1.36\times$ in SH3PRM), parametric $p_{\rm nuc} = 0.50$ ($1.42\times$), and the SUMOSIM metabolite buffer floor $0.14$ ($2.73\times$).
2. **Stated passive gain explicitly as conditional on assumed $p_{\rm PRPP}$ across the full uncorrected buffer range (`Table 1`, `Table 2`, `Derivation §2 & §5`, `verify.py`):**
   - Added **Table 1** showing exact uncapped ($f_{\rm PPAT} = 1$), Sha-reconciled ($f_{\rm PPAT} = 0.60$), mobility-penalized ($\kappa \in [1/7, 1/4]$), and conditional `eq10` ($f = 0.204$) passive gains for both $n_H = 1$ and $n_H = 2$ at 10 discrete values spanning $p_{\rm PRPP} \in \{0.14, 0.5, 1.0, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0, 35.0\}$.
   - Added **exact critical $p_{\rm PRPP}^*$ inversions** (`brentq` in `verify.py`) specifying the exact PRPP partitioning required for passive co-partitioning alone to match:
     - $A_I = \kappa \mathcal{M}_I/\mathcal{M}_{II} = 3.77\text{–}5.17\times$ (Sha 2026 + Pareek 2020): $p_{\rm PRPP}^* = 3.98\text{–}5.61$ ($n_H=1, \kappa=1$; while $v_I/v_{\rm homo} = \mathcal{M}_I$ and $\mathcal{E}_{\rm tot}$ are strictly capped below $1+\sigma_{\rm hi}^{-1}=4.92 < 5.17$ at cancer $\sigma = 0.255$) or $1.94\text{–}2.28$ ($n_H=2, \kappa=1$), rising to $20.5\text{–}104.3$ ($n_H=1$; $107.5$ for $v_I/v_{\rm homo}=5.17$) or $3.89\text{–}6.05$ ($n_H=2$) under crowding slowdown $\kappa \in [1/7, 1/4]$;
     - $\mathcal{E}_{\rm tot} = 7.0\times$ at $f_{\rm PPAT} = 1, \kappa = 1$: $p_{\rm PRPP}^* = 7.89$ ($n_H = 1$) or $2.65$ ($n_H = 2$);
     - Break-even $\mathcal{E}_{\rm MA,mob} > 1$ under $\kappa \in [1/7, 1/4]$: $p_{\rm PRPP}^* > 4.24\text{–}7.89$ ($n_H = 1$) or $> 2.00\text{–}2.65$ ($n_H = 2$).
   - Updated Monte Carlo propagation in `verify.py` (`N = 20,000`) to evaluate conditional distributions at fixed $p_{\rm PRPP} \in \{0.14, 0.5, 1.5, 2.0, 5.0, 10.0, 35.0\}$ rather than sampling from an unmeasured extract-compressed range.

---

## Final Verification Check

- Executed `cd /tmp && python3 -W error /workspace/submission/PC-006950/verify.py`: exited `0` with zero warnings in `0.06 s` (Python 3 stdlib + `numpy` + `scipy` only, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, zero network access).
