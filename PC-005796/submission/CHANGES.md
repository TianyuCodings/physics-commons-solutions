# Changes in Revision 1 (Addressing Review on Issue #12942)

This document lists each numbered reviewer request from Physics Commons issue `#12942` (PC-5796 / PC-005796) and documents the exact analytical, numerical, and textual changes made in `SOLUTION.md` and `verify.py`.

---

## Point 1: Superbubble ($n_0 = 0.01\,\mathrm{cm^{-3}}$) Cutoffs, $42\times$ Fe/H Split, and $11.78\times$ H/Fe Bias

### Reviewer request
> Please withdraw or recompute the superbubble ($n = 0.01\,\mathrm{cm^{-3}}$) cutoffs, the $42\times$ Fe/H split and the $11.78\times$ H/Fe bias, because they are controlled by the $0.01\,\mathrm{MeV/n}$ lower limit of your number integral rather than by a physical cutoff in the spectrum (the H value of $0.006\,\mathrm{MeV/n}$ even lies below that limit). Rerunning `verify.py`'s H and Fe calculation with a limit of $0.03$ or $0.1\,\mathrm{MeV/n}$ moves the H cutoff to $0.030$ or $0.10\,\mathrm{MeV/n}$, the Fe cutoff from $0.26$ to $0.52$ or $0.79\,\mathrm{MeV/n}$, and $B(\mathrm{H/Fe})$ from $11.78$ to $6.7$ or $4.2$ (the Fe/H split falls from $42\times$ to about $17\times$ or $8\times$), so any replacement needs a physically justified lower energy and the conclusions that rest on these numbers need revising.

### Exact changes made
1. **Withdrawn spurious `B6_HIM_Tat21` ($n_0 = 0.01\,\mathrm{cm^{-3}}, T_0 = 4\times 10^6\,\mathrm{K}$) cutoffs and artifact-driven ratios:**
   - Removed the old `B6_HIM_Tat21` claims of $E_{\rm eff,Tat}(\mathrm{H,He,O,Fe}) = 0.006, 0.006, 0.101, 0.260\,\mathrm{MeV/n}$, the $42.4\times$ Fe/H split, the $11.78\times$ H/Fe bias, the $N_{\rm H}(>0.01)/N_{\rm PL}(>0.1) = 5.291$ artifact, and the $0.01\,\mathrm{MeV/n}$-inflated $9.2\times$ HIM partial-ionization Fe shift (`2.38 -> 0.26 MeV/n`).
   - Fixed a bug in `verify.py`'s `find_fcross` function that previously clamped uncrossed thresholds to the grid boundary (`0.02 MeV/n`, producing false `E_f50 = 0.02` and `E_f10 = 0.02` entries for `B6_HIM_Tat21`). It now strictly returns `NaN` (`none`) when $f_{\rm norm}(E)$ never crosses $0.50$ or $0.10$.
2. **Physical explanation and integral-limit-independent replacement diagnostics:**
   - Explained why `B6_HIM_Tat21` has **no intrinsic Coulomb/transport cutoff** for $\mathrm{H}$ or $\mathrm{He}$ above the thermal-leakage injection scale: hot-plasma Chandrasekhar suppression ($W_e \propto \beta^3$ below the thermal-electron-speed match energy $E_{{\rm th},e} = (m_p/m_e) k_B T_e \approx 0.63\,\mathrm{MeV/n}$ at $4\times 10^6\,\mathrm{K}$) keeps $f_{\rm norm}(\mathrm{H}) \ge 0.897$ and $f_{\rm norm}(\mathrm{He}) \ge 1.000$ everywhere down to $0.01\,\mathrm{MeV/n}$, while $\mathrm{C\text{–}Fe}$ exhibit only a partial, non-terminal dip ($E_{f50} = 0.72, 1.36, 1.85, 1.69, 1.76\,\mathrm{MeV/n}$; $f_{\rm norm,\min} = 0.375, 0.201, 0.111, 0.123, 0.101$, never crossing $10\%$) above a rebounding sub-$0.1\,\mathrm{MeV/n}$ power-law tail whose number integral diverges as $E_{\min}^{-0.6}$. Also explained why values below $E_{\min}$ (previously $0.006 < 0.01$ for H; $0.072 < 0.10$ for He at $E_{\min}=0.1$) occur whenever $f_{\rm norm} > 1$ below $1\,\mathrm{GeV/n}$.
   - Replaced the spurious `B6_HIM_Tat21` integral cutoffs with **integral-limit-independent diagnostics**: $E_{f50}$ (`none`, `none`, `1.36`, `1.76 MeV/n` for H, He, O, Fe), $f_{\rm norm,\min}$ (`0.897, 1.000, 0.201, 0.101`), fixed-energy differential flux ratios $R_{\rm diff}(\mathrm{H/Fe}; E) = 12.18\times, 7.38\times, 3.74\times, 2.26\times, 1.46\times$ at $E = 0.10, 0.29, 1.01, 2.85, 9.88\,\mathrm{MeV/n}$, and the integral-limit-independent Fe partial-ionization shift (`S10_HIM_BareQ` vs. `B6_HIM_Tat21`: $E_{f50}$ lowered $2.75\times$ from $4.83$ to $1.76\,\mathrm{MeV/n}$; $f_{\rm norm,\min}$ lifted $21\times$ from $0.0048$ to $0.1014$).
3. **Standardized lower integration bound to Tatischeff et al.'s physical lower limit ($E_{\min} = 0.10\,\mathrm{MeV/n}$) + explicit $E_{\min} \in [0.01, 1.0]\,\mathrm{MeV/n}$ sensitivity table (`[6a]`):**
   - For all benchmarks with genuine intrinsic turnovers (`B1–B5`, `S6`, `B7_DenseSB_n005`), standardized $E_{\rm eff,Tat}$ and $B(\mathrm{H/Fe})$ to $E_{\min} = 0.10\,\mathrm{MeV/n}$ and proved $<1\%$ $E_{\min}$-sensitivity across $[0.01, 0.10]\,\mathrm{MeV/n}$ for `B1–B4` (and $<22\%$ across $\mathrm{H,He,O,Fe}$ for `B7_DenseSB_n005`).
   - Quarantine-tabulated the conditional `B6_HIM_Tat21` integral metrics across $E_{\min} = 0.01, 0.03, 0.10, 0.30, 1.00\,\mathrm{MeV/n}$ in `verify.py` section `[6a]` and `SOLUTION.md` Result Conclusion 2.

### Old vs. New Numbers (Point 1)

| Quantity | Old Submission ($E_{\min}=0.01$) | Revised Submission |
| :--- | :--- | :--- |
| `B6_HIM` $E_{f50}(\mathrm{H,He,O,Fe})$ [MeV/n] | `0.02, 0.02, 1.36, 1.76` (clamped) | `none, none, 1.36, 1.76` ($f_{\rm norm,\min}=0.90, 1.00, 0.20, 0.10$) |
| `B6_HIM` $E_{f10}(\mathrm{H,He,O,Fe})$ [MeV/n] | `0.02, 0.02, 0.02, 0.02` (clamped) | `none, none, none, none` (never crosses 10%) |
| `B6_HIM` $E_{\rm eff,Tat}(\mathrm{H,O,Fe})$ [MeV/n] | `0.006, 0.101, 0.260` (claimed cutoff) | **Withdrawn** as physical cutoff; explicitly `$E_{\min}$-controlled`: `0.030/0.274/0.517` ($E_{\min}=0.03$), `0.101/0.497/0.793` ($E_{\min}=0.10$), `0.340/0.865/1.227` ($E_{\min}=0.30$), `0.819/1.339/1.801` ($E_{\min}=1.0$) |
| `B6_HIM` Fe/H split & $B(\mathrm{H/Fe})$ | `42.4x` split, `11.78x` bias | **Withdrawn** as intrinsic metrics; conditional values at $E_{\min}=0.03/0.10/0.30/1.0$: Fe/H `17.0x / 7.89x / 3.60x / 2.20x`, $B(\mathrm{H/Fe})$ `6.68x / 4.16x / 2.57x / 1.89x`; replaced by $R_{\rm diff}(\mathrm{H/Fe}) = 12.18\times / 7.38\times / 3.74\times / 2.26\times$ at $0.10 / 0.29 / 1.01 / 2.85\,\mathrm{MeV/n}$ |
| `B6_HIM` vs `S10_HIM_BareQ` Fe shift | `9.2x` (`2.38 -> 0.26` at $E_{\min}=0.01$) | `2.75x` in $E_{f50}$ (`4.83 -> 1.76 MeV/n`), `21x` in $f_{\rm norm,\min}$ (`0.0048 -> 0.1014`), `3.70x` in conditional $E_{\rm Tat}(0.1)$ (`2.94 -> 0.79`) |
| `B7_DenseSB_n005` $E_{\rm eff,Tat}(\mathrm{H,He,O,Fe})$ | `1.35, 1.03, 3.77, 6.71` ($E_{\min}=0.01$) | `1.63, 1.25, 4.04, 7.26` ($E_{\min}=0.10$); split `4.45x` (old `4.97x`); $B(\mathrm{H/Fe}) = 2.80\times$ (old `3.00x`); intrinsic $E_{f50} = 2.52, 2.12, 5.93, 11.8\,\mathrm{MeV/n}$ unchanged |
| Radiative ISM (`B1–B5`, `S6`) $B(\mathrm{H/Fe})$ | `1.83–2.79x` ($E_{\min}=0.01$) | `1.84–2.81x` ($E_{\min}=0.10$); `B1–B4` $E_{\rm eff,Tat}(\mathrm{H})$ shifts by $<0.6\%$ (`25.87->25.93`, `30.43->30.49`, `6.94->6.98`, `11.42->11.43`), `B5` O/Fe `114.1->125.2`, `181.6->193.9`, `S6` H/O/Fe `5.97->6.49`, `24.5->32.7`, `59.3->63.8` |

---

## Point 2: Claim that Superbubble Remnants or Galactic Mixture Resolve/Reproduce Voyager 1 Slopes

### Reviewer request
> Please remove or correct the claim that superbubble remnants or the Galactic mixture resolve or naturally reproduce the Voyager 1 low-energy slopes: your composite with $a_{\rm SB} = 0.72$ to $0.80$ gives 3 to 30 MeV/n slopes of about 3.8 for O and 4.15 to 4.18 for He, against $3.32\,(+0.18, -0.24)$ and $3.98\,(+0.08, -0.20)$, and your dense superbubble alone (H 3.68, He 3.69, O 2.72) also falls outside the observed ranges.

### Exact changes made
1. **Removed all claims of reproducing/resolving Voyager 1 / Tatischeff et al. (2021) Table 2 slopes** from `## Result`, `## Comparison with known results`, and `verify.py`.
2. **Added an honest, multi-band quantitative comparison (`[6c]` in `verify.py`, Result Conclusion 4, and Comparison Section 2):**
   - Directly opened and cited Cummings et al. (2016, ApJ 831, 18) alongside Tatischeff et al. (2021, Table 2) and Peron et al. (2026, Sec. 2.2), explicitly distinguishing observed Voyager 1 LIS from propagation-deconvolved source injection slopes.
   - Tabulated slopes in three bands—$3\text{–}30\,\mathrm{MeV/n}$, $10\text{–}100\,\mathrm{MeV/n}$, and $3\text{–}160\,\mathrm{MeV/n}$—for all individual benchmarks (`B1`, `B3`, `B4`, `B5`, `S6`, `B6_HIM`, `B7_DenseSB_n005`) and the $a_{\rm SB}\cdot\mathrm{HIM} + (1-a_{\rm SB})\cdot\mathrm{WIM}$ composite ($a_{\rm SB}=0.00\text{–}1.00$), with explicit `IN`/`OUT` flags against Tatischeff et al. Table 2's $1\sigma$ ranges ($\mathrm{H}: [4.07, 4.13]$, $\mathrm{He}: [3.78, 4.06]$, $\mathrm{O}: [3.08, 3.50]$).
   - Added explicit assertions in `verify.py` verifying that neither the $a_{\rm SB}=0.72\text{–}0.80$ composite (He `4.15–4.18`, O `3.80–3.82` in $3\text{–}30\,\mathrm{MeV/n}$) nor `B7_DenseSB_n005` alone (H `3.68`, He `3.69`, O `2.72` in $3\text{–}30\,\mathrm{MeV/n}$; `4.22, 4.23, 3.88` in $10\text{–}100\,\mathrm{MeV/n}$) falls within the $1\sigma$ intervals simultaneously.
   - Clearly separated what *is* captured (qualitative ordering $\gamma(\mathrm{H})\approx\gamma(\mathrm{He}) > \gamma(\mathrm{O}) > \gamma(\mathrm{Fe})$ from $Q_{\rm eff}^2/A$ Coulomb losses, and severe over-flattening in radiative ISM SNRs) from what remains open (coupling curved SNR release spectra to Galactic ISM propagation, interstellar ionization losses, species-dependent $\gamma_{\rm h.e.}$, and discrete-source stochasticity below $\sim 100\,\mathrm{MeV/n}$).

### Old vs. New Statements (Point 2)

| Model | Old Claim | Revised Assessment (Exact Slopes in `3-30` / `10-100` / `3-160 MeV/n`) |
| :--- | :--- | :--- |
| Composite $a_{\rm SB}=0.72\text{–}0.80$ | "naturally generates ... matching Tatischeff et al. Table 2" | **Does NOT match Table 2:** `3-30`: H `4.13–4.16`, He `4.15–4.18` (OUT vs $3.98^{+0.08}_{-0.20}$), O `3.80–3.82` (OUT vs $3.32^{+0.18}_{-0.24}$); `10-100`: H `4.23–4.27`, He `4.24–4.27`, O `4.14–4.18` (all OUT) |
| `B7_DenseSB_n005` alone | Merged into bracketed claim matching Table 2 | **Does NOT match Table 2:** `3-30`: H `3.68`, He `3.69`, O `2.72` (all three below $1\sigma$); `10-100`: H `4.22`, He `4.23`, O `3.88` (all three above $1\sigma$); `3-160`: H `4.01` ($3\sigma$ low), He `4.02`, O `3.44` (strongly curved, not a single power law below $E_{\rm break}$) |

---

## Point 3: Universal Case-B Recombination Stopping Floor and Stated 15–30% Agreement

### Reviewer request
> Please drop or restate the universal Case-B recombination stopping floor and its stated 15 to 30% agreement with the transport runs, since your own results fall well below it: for H the floor is 24.6 to 25.8 MeV/n in the WIM and WNM cases, while the 50% turnovers are 9.1 and 14.5 MeV/n and the effective cutoffs 6.9 and 11.4 MeV/n, and the run with the Tatischeff et al. diffusion law gives 13.0 and 6.0 MeV/n against a fiducial floor of 28.4 MeV/n. The bound on the recombination electron column for shell-resident ions does not by itself set a minimum energy for the released spectrum, which your own cooling solution fills in below that energy.

### Exact changes made
1. **Dropped "universal stopping floor" and dropped the false "15–30% agreement" claim everywhere** in `SOLUTION.md` and `verify.py`.
2. **Restated Theorem 2 precisely as a *Shell-Recombination Electron Column Bound and Characteristic Stopping Scale* $E_{\rm rec}(Z,A)$:**
   - Kept the mathematically exact ODE inequality on the **shell's** free-electron column $\Sigma_{\rm rec}(x_i) = \int_{t_{\rm cool}}^{t(x_i)} n_{\rm sh} x_i\,dt \ge \alpha_B^{-1}(T_{\rm sh})\ln(1/x_i)$ and the resulting characteristic shell-resident Coulomb stopping scale $E_{\rm rec}(Z,A)$ ($28.4, 24.6, 25.8, 39.6\,\mathrm{MeV/n}$ for H in Fiducial, WIM, WNM, W44; $16.0\,\mathrm{MeV/n}$ for pure zero-UV Case-B).
   - Explicitly stated that $E_{\rm rec}(Z,A)$ is a characteristic upper scale for ions confined in the shell over the full recombination window—**not** a minimum-energy floor for the released spectrum.
3. **Quantified why and by how much the transport runs fill in below $E_{\rm rec}$ (new Section `[3b]` in `verify.py`, Derivation Sec. 3 & 4):**
   - Derived exact Theorem 3 pure-cooling fill-in ratios ($E_{f50}/E_* = 1.346$, $E_{f10}/E_* = 0.385$, $24.2\%$ of surviving ions below $E_*$ for $s=1.6$).
   - Tabulated exact ratios $E_{f50}/E_{\rm rec}$ and $E_{\rm eff,Tat}(0.1)/E_{\rm rec}$ for all six radiative runs (`B1–B5`, `S6`) for both `tot_rel` and `esc_cont`, explaining the four physical pathways below $E_{\rm rec}$: continuous Coulomb cooling fill-in, hot-cavity buffering (WIM `esc_cont` H ratio `1.79` vs. `tot_rel` `0.37`), late-time injection / fast upstream escape (WNM `0.56/0.44` and `S6` `0.46/0.23`), and Brown–Moak partial stripping for Fe (`0.64–0.90`).

### Old vs. New Numbers & Framing (Point 3)

| Run (`tot_rel`, H) | $E_{\rm rec}(\mathrm{H})$ [MeV/n] | Old Framing | Revised Exact Ratios: $E_{f50}/E_{\rm rec}$ & $E_{\rm Tat}(0.1)/E_{\rm rec}$ |
| :--- | :---: | :--- | :--- |
| `B1_Fiducial_Active` | `28.4` | "universal floor ... matching PDE within 15–30%" | `1.15` (`32.6/28.4`) & `0.91` (`25.9/28.4`) |
| `B2_Fiducial_Quenched` | `28.4` | (same) | `1.34` (`38.0/28.4`) & `1.07` (`30.5/28.4`) |
| `B3_WIM_Active` | `24.6` | (contradicted floor claim) | **`0.37`** (`9.06/24.6`) & **`0.28`** (`6.98/24.6`) [vs. `esc_cont` `1.79` & `1.64` -> cavity buffering] |
| `B4_WNM_Active` | `25.8` | (contradicted floor claim) | **`0.56`** (`14.5/25.8`) & **`0.44`** (`11.4/25.8`) [neutral upstream bypass] |
| `B5_W44_Active` | `39.6` | (same) | `1.13` (`44.9/39.6`) & **`0.53`** (`21.1/39.6`) |
| `S6_Fid_Tat21Diff` | `28.4` | (contradicted floor claim) | **`0.46`** (`13.0/28.4`) & **`0.23`** (`6.49/28.4`; `0.21` at $E_{\min}=0.01$) [fast $\beta^{-0.5}$ bypass] |

---

## Additional Metadata & Citation Fixes
- Verified all 16 cited sources directly from their archival LaTeX e-print or published PDF files, correcting exact titles and DOIs for Cristofari (2025, arXiv:2510.18763), Petruk et al. (2026, arXiv:2510.21988), Zirakashvili & Ptuskin (2022, arXiv:2112.09419), Sarkar et al. (2021, arXiv:2010.00477), Cristofari et al. (2021, arXiv:2103.02375), and Cristofari et al. (2026, arXiv:2610.08474, A&A 715, A53), and adding Cummings et al. (2016, ApJ 831, 18) for direct Voyager 1 LISM reference.
- Updated `## Comparison with known results` Section 1 to accurately reflect that GitHub issue `#12942` is the prior version of this submission.
