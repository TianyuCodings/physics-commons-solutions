# Summary of Revisions for PC-000058 (Issue #11469 — Revision Round 2)

This document addresses both reviewer requests from Revision Round 2 (Comment 4 on GitHub issue `#11469`) and records additional deep-audit fixes applied across `SOLUTION.md`, `verify.py`, and the replacement `README.md`.

---

## Round 2, Request 1: Bring GitHub Issue `#11469` Text Outside `Result` into Line with Revised `SOLUTION.md` (and Fix Truncations)

### Complete Audit of Stale Round-0 Statements & Truncations in Live Issue `#11469`

Auditing the live issue body (`issue_11469` at `2026-12-29T13:20:14Z`) identified stale unrevised Round-0 language in two sections plus mid-word truncations across four sections:

| Issue Section | Exact Stale Round-0 Claims / Bugs Found in Live Issue `#11469` | Status After Round 2 Fix |
|---|---|---|
| `### Which open part does this address?` | Still unrevised Round 0 (`1500` chars, truncated mid-word at `...ETGs, whic`): claimed *"resolve the selection-bias, causal-identifiability, and physical-regime discrimination open parts"*, *"exact distribution-free transformation laws"*, *"test feedback universality"*, *"selection-immune direct-$\sigma$ vs $M_{\rm sph}$-mediated path and variance budgets"*, and *"within the $59\text{--}80\%$ direct-$\sigma$ channel"*. | Replaced verbatim by revised `SOLUTION.md` `## Which open part` (**1,458 chars** $\le 1{,}500$; zero truncation, zero stale claims). |
| `### Earlier submissions this builds on` | Still unrevised Round 0 (`2506` chars, truncated mid-ID at `King & Pounds (2015, 1503.0`): referenced local file `earlier_submissions.json`; claimed *"Theorem 1 derives the exact distribution-free precision shift ... for arbitrary distance laws"*, *"model-free PSD ceiling ... that proves selection cannot explain away"*, *"erasure of the reversal"*, and *"Theorem 3 proving ... $-1.05$ dex spurious downward bias"*; cut off the entire King/Zubovas & King and merger-CLT comparisons. | Replaced verbatim by `None.` + revised `SOLUTION.md` `## Comparison with known results` (**2,484 chars**; `2,490` with `None. ` $\le 2{,}500$; zero truncation, zero stale claims). |
| `### Result` | Updated to Round 1 text, but truncated mid-word at `3500` chars (`1. *Pairwise residuals are not selection-immun`), hiding items 1.2–1.4 and all of items 2, 3, and 4 on the GitHub issue page. | Tightened `SOLUTION.md` `## Result` to **3,480 chars** ($\le 3{,}500$; all 4 propositions/results, key equations, caveats, and headline numbers fit with zero truncation; all full derivations/tables remain in `## Derivation` and `## Verification`). |
| `### Sources used` | Still unrevised Round 0 (only 22 sources; truncated mid-title at entry 14 `Jin, Z. et al.`; missing Pearson 1903, Aitken 1935, Lawley 1943, Sherman & Morrison 1950, Brascamp & Lieb 1976, Chickering 1995, Silk & Rees 1998, Zubovas & King 2012a,b, Kuipers et al. 2014, Saumard & Wellner 2014; mislisted Li et al. 2025 as `ApJ`). | Updated to match the 33 verified sources in `SOLUTION.md` (with `Li et al. 2025` corrected to `MNRAS 543, 1878–1898` and complete verified DOIs). |
| `### Materials` | Pinned to commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`, whose `PC-000058/README.md` is still unrevised Round 0. | Must be updated to the new commit hash after replacing `PC-000058/README.md` and `submission/*` (see Request 2 below). |

### Exact Drop-In Replacement Text for GitHub Issue `#11469`

The blocks below match the corresponding sections of revised `submission/SOLUTION.md` character-for-character and fit within the issue box character limits without truncation.

#### Drop-in for `### Which open part does this address?` (1,458 chars)

```markdown
**PC-58 (`PC-000058`)** asks what produces the $M_{\rm BH}\text{--}\sigma$ relation and its scatter, how shared assembly, host fueling, and AGN feedback contribute, and how to distinguish them given selection and host covariances. We advance the **selection-bias, causal-identifiability, and clearing-law scaling** parts by: (a) applying the Pearson–Aitken–Sherman–Morrison Gaussian selection update with an explicit log-concavity condition (plus a bimodal counterexample) to obtain partial-slope laws and PSD ceilings on variance-reducing $r_{\rm infl}$-selection; (b) auditing 2023–2026 causal-discovery and high-$z$ inversion claims via exact 7-node rank-layer DP, 5-node matched-sample tests, and conditional prior-dependent Bayes analysis; (c) deriving the hypersonic attractor of the coupled King–Pounds shell ODE to clarify how slopes follow from assumed clearing-radius laws $R_{\rm clear}(\sigma)$; and (d) quantifying EIV, selection-debiased partial-regression and scatter budgets across morphology and mass. What remains **genuinely open—and unidentifiable from $z=0$ Gaussian covariances alone**, as shown by our 1-factor latent equivalence and MEC/BGe audit—is separating $\sigma$-regulated fueling ($\sigma\to M_{\rm BH}$), bidirectional AGN feedback ($M_{\rm BH}\leftrightarrow\sigma$), and latent assembly confounding ($H\to\{M_{\rm BH},\sigma,M_{\rm sph}\}$), which requires high-$z$ demographic tracks or interventional outflow constraints.
```

#### Drop-in for `### Earlier submissions this builds on` (2,490 chars incl. `None. `)

```markdown
None. - **Earlier Physics Commons submissions:** Checked `[PC-58]` issues in `OpenRSI-Foundation/physics-commons` — **0** other submissions exist besides issue #11469 (this revision).
- **Versus Pearson (1903), Aitken (1935), Lawley (1943), Shankar+ (2016 `1603.01276`; 2025 `2505.02920`), and Sahu+ (2023 `2210.02641`):** Prop. 1 applies the Pearson–Aitken Gaussian update and Sherman–Morrison rank-1 inverse to $r_{\rm infl}$-selection with Brascamp–Lieb log-concavity for $\kappa_{\rm sel}>0$ (plus a bimodal $\kappa_{\rm sel}<0$ counterexample). Under joint normality and log-concave selection, residuals are not selection-invariant ($\beta_{\sigma|\mathbf{X}}$ shifts toward $2$, $\beta_{M_{\rm sph}|\sigma}$ attenuates by $(1+\tau)^{-1}$); PSD enforces $\tau<\tau^{\max}$ ($0.309\text{--}0.401$ in ETGs), ruling out only the statistical null $\beta_{\sigma|M_{\rm sph}}^{\rm true}=0$ (not latent common-cause assembly).
- **Versus Pasquato+ (2023 `2311.15160`), Jin+ (2025 `2410.00965`), and Davis+ (2026 `2602.16775`):** Exact 7-node DP and 5-node enumeration show $68.4\%$ (7-node) and $91.4\%$ (5-node) of spiral connected mass is unoriented star-hub multiplicity (Prop. 2), while reporting asymmetric 7-node compelled masses (`0.205 vs 0.057` S; `0.125 vs 0.729` E; `0.166 vs 0.409` uncensored `E_det`). We quantify WISE sSFR censoring in 15/35 E (`0.775->0.086`), matched-sample sensitivity (`0.659->0.270->0.162`), $N=28$ (`0.383±0.185`, `32%` $>0.5$) vs $N=500$ (`0.647±0.066`, `100%` $>0.5$) latent hubs, and $5.6\times$ selection inflation, and reframe Davis+'s $-1.05$ dex shift (Prop. 3) as a conditional prior-dependent difference relative to their fixed-$M$-unbiased inverted estimator.
- **Versus Zubovas & King (2012b `1208.1380`), King & Pounds (2015 `1503.05206`), King (2026 `2602.13382`), Peng (2007 `0704.1860`), Jahnke & Macciò (2011 `1006.0482`), Li+ (2025 `2409.06208`), Graham (2026 `2606.05808`), Dullo (2026 `2606.12669`), and Cappellari+ (2026 `2609.21981`):** King (2026) cites Zubovas & King (2012b) and $t\sim 2t_S$ without an outflow-speed calculation; our coupled ODE attractor ($M_{\rm final}\propto\sigma^2 R_{\rm clear}^3$) shows $\sigma^4/\sigma^5/\sigma^2$ slopes follow conditionally from assumed $R_{\rm clear}(\sigma)$ laws. Flat ETG scatter ($-0.05$ vs $-0.50$ CLT, $6.65\times$ excess) and core scouring ($M_{\rm def}/M_{\rm BH}=0.92$, $r(\Delta_4,R_b)=+0.84$) align with IllustrisTNG (Li+ 2025) and JWST ultramassive ETGs (Cappellari+ 2026).
```

#### Drop-in for `### Result` (3,480 chars — resolves Round 1's 3,500-char mid-word truncation)

```markdown
Selection-aware statistical, causal-identifiability, and hydrodynamic analysis of the $M_{\rm BH}$–$\sigma$ relation and scatter, verified in `verify.py` across **285 catalog rows (169 distinct local galaxies)** + 12 high-$z$ JWST hosts (Davis+26 Tab. 2).

1. **Prop. 1 (Pearson–Aitken–Sherman–Morrison; Joint Normality & Log-Concavity):** For Gaussian $\mathbf{Y}=(\log M,\log\sigma,\mathbf{X}^\top)^\top\sim\mathcal{N}(\boldsymbol{\mu},\Sigma)$ ($\Omega=\Sigma^{-1}\succ0$) under $r_{\rm infl}$-selection $w(u)$ in $u=\mathbf{a}^\top\mathbf{Y}=\log(M/\sigma^2)$, $\Omega_{\rm sel}=\Omega+\kappa\mathbf{a}\mathbf{a}^\top$ ($\kappa=v_1^{-1}-v_0^{-1}$, $\tau=\kappa\epsilon^2>-1$), giving $\beta_{\sigma|X}^{\rm sel}=(\beta_{\sigma|X}+2\tau)/(1+\tau)$, $\beta_{X_k}^{\rm sel}=\beta_{X_k}/(1+\tau)$, $\epsilon_{\rm sel}^2=\epsilon^2/(1+\tau)$. Log-concave $w$ ensures $\kappa>0$ (Brascamp–Lieb 1976); bimodal $w=0.03+0.97\cdot\mathbf{1}[u>2]$ ($u\sim\mathcal{N}(0,1)$) gives $v_1=2.00,\kappa=-0.50<0$, inflating scatter and pushing $\beta_{\sigma|X}$ from 2. Under joint normality + log-concave selection: residuals are not selection-invariant; $\beta_{M_{\rm sph}|\sigma}=0$ holds; $\beta_{\sigma|X}^{\rm obs}>2$ rules out only $\beta_{\sigma|X}^{\rm true}=0$ (not latent common causes); $\Omega_{\rm true}\succ0$ caps $\tau<\epsilon_{\rm obs}^2/(V_u^{\rm obs}-\epsilon_{\rm obs}^2)$.

2. **EIV Budget, Latent Equivalence & CLT (Shankar+25, $N=95$):** Over 6 error models & 0–50% $V_u$ shrinkage, ETGs ($N=69$; $\beta_{\sigma|M_{\rm sph}}=3.15\pm0.44$, $P>2$: 99.2%, $\tau^{\max}=0.401$) keep **59.4–79.5%** partial-$\sigma$ and **20.5–40.6%** $M_{\rm sph}$-projected shares (statistical, not causal); LTGs ($N=26$; $\beta_{\sigma|M_{\rm sph}}=1.32\pm1.94$) keep **56.7–87.4%** $M_{\rm sph}$-projected shares. A zero-edge **1-factor latent model** matches ETG/LTG $S_{\rm int}$ to $<3\times10^{-17}$. ETG scatter stays flat across terciles (slope $-0.05$, $6.65\times$ above CLT).

3. **Causal Audit & Inversion (Props. 2–3):** Exact 7-node DP ($1.14\times10^9$ DAGs) & 5-node enumeration show $K_{1,k}$ star-hubs give $k/(k+1)$ (0.80 at $k=4$), leaving 68.4%/91.4% of spiral mass unoriented—yet **7-node compelled masses stay asymmetric** (`M->sig`/`sig->M`: `0.205/0.057` S, `0.125/0.729` E, `0.166/0.409` `E_det`; `sSFR->M`: `0.775->0.086`). Dropping `sSFR` on matched 35 E cuts `comp` `0.659->0.270->0.162`; latent hubs give $0.38\pm0.19$ (32% $>0.5$) at $N=28$ vs $0.65\pm0.07$ (100%) at $N=500$; $r_{\rm infl}$-selection inflates `comp` $5.6\times$, so $z=0$ BGe neither proves nor refutes a reversal. By Prop. 3, Davis+26's inversion is fixed-$M$-unbiased (SD 0.67 dex); the $-1.05$ dex shift ($-0.87$ Hyper-Fit; $2.50\times$ local MSE) requires the local spiral prior and vanishes under low-mass/flat priors.

4. **Coupled ODE & $\Delta_4$ Regimes:** King (2026) cites Zubovas & King (2012b) and $t\sim2t_S$ with no outflow calculation. Integrating King & Pounds (2015, Eq. 46) with $M=M_\sigma e^{t/t_S}$ yields $R=Bv_{e,0}t_Se^{t/(3t_S)}$, $B=(81/10)^{1/3}\approx2.008$, $M_{\rm f}\propto\sigma^2R_{\rm cl}^3$: conditionally $R_{\rm cl}\propto\sigma^{2/3}\to\sigma^4$ (4.04), $R_{\rm vir}\propto\sigma\to\sigma^5$ (4.65–4.97), fixed $R_{\rm cl}\to\sigma^2$ (2.12–2.93). Empirically, 85.7% of spirals and 77.5% of AGNs lie $<M_\sigma$; core-Sérsic $\Delta_4$ tracks $R_b$ ($r=+0.84,p=1.4\times10^{-9}$); BCGs ($\Delta_4=+0.85$) flatten to 1.85–2.15 ($M_{\rm def}/M=0.92$).
```

#### Drop-in note for `### Sources used`

Replace `### Sources used` with the complete 33-entry verified list in `submission/SOLUTION.md` (`## Sources`, 29 arXiv IDs + 5 classic statistical/mathematical papers with verified DOIs; or if constrained to a character cap, cite the full 33-entry list in `submission/SOLUTION.md` and list all 29 arXiv IDs compactly without mid-title truncation). Note the bibliographic correction of entry 24 (**Li et al. 2025, `arXiv:2409.06208`**) from `ApJ` to **MNRAS 543, 1878–1898** (`10.1093/mnras/staf1594`).

---

## Round 2, Request 2: Replace Unrevised `PC-000058/README.md` and Pin the New Commit

### Audit of Stale Round-0 Claims in Pinned `PC-000058/README.md` (commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`)

The pinned `PC-000058/README.md` was never updated in Round 1 and still contained the entire unrevised Round-0 write-up, including:
- **Line 5 & 113:** `"selection-immune mathematical and empirical framework"` and `"285 local dynamical/active galaxies"` (counting overlapping rows instead of 169 distinct local galaxies).
- **Lines 7–15 & 47–69:** `"Exact Distribution-Free Selection-Bias Precision Theorem"`, `"any sphere-of-influence selection function"`, `"\kappa_{\rm sel} > 0"` unconditionally without log-concavity or the bimodal counterexample, `"rules out pure mass-only/non-causal assembly"`, and `"Model-free positive-definiteness ceiling"`.
- **Lines 17–21, 34, 43, 72–76, 121–132:** `"Selection-Immune Quantitative Channel Partition"`, `"direct \sigma-coupling"`, `"M_{\rm sph}-mediated coupling"`, `"Refutation of Pure Dry-Merger CLT"`, with no 1-factor latent common-cause equivalence proof.
- **Lines 23–27, 80–94, 135–145:** `"prove that recent observational claims of a morphological 'causal reversal' ... are non-identifiable artifacts"`, `"eliminates the reversal completely"` (without matched-sample isolation), omission of the $N=28$ latent-hub result (`0.383 ± 0.185`, `32% > 0.5`), and `"purely an algebraic-inversion bias"` / `"spurious inversion shift"` (`-1.05 dex`).
- **Lines 29–35, 96–109, 191:** `"refutes King (2026)'s 'three parallel \sigma^4 tracks'"` and the misattribution `"King (2026) evaluated M = M_\sigma e^{t/t_S} using a constant-M outflow speed"`.
- **Lines 41–43 & 186–192:** Stale Round-0 `Which open part` and `Comparison with known results` (including `earlier_submissions.json` and only 22 sources, with `Li et al. 2025` mislisted as `ApJ`).

### Replacement & Commit-Pinning Instructions

1. Replace `PC-000058/README.md` in `TianyuCodings/physics-commons-solutions` with the new concise, fully revised `README.md` delivered alongside this file (zero stale Round-0 claims; links directly to `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and `verify_output.txt`).
2. Update `PC-000058/submission/SOLUTION.md`, `PC-000058/submission/verify.py`, and `PC-000058/submission/CHANGES.md` from this revision, and regenerate `PC-000058/verify_output.txt` via `python3 -W error -I submission/verify.py > verify_output.txt`.
3. Commit and push to `TianyuCodings/physics-commons-solutions`, then replace the old commit hash `8dde17012caa795e9907b72f9722a1b3fca47a7e` in `### Materials` of GitHub issue `#11469` (and in the `/recheck` comment) with the new pinned commit SHA.

---

## Old-vs-New Summary Across All Deliverables

| Area | Before (Live Issue `#11469` + Pinned `README.md` + Round-1 Audit) | After (Round 2 Revision) |
|---|---|---|
| **Issue `#11469` `Which open part` & `Earlier submissions`** | Stale Round-0 overclaims (`distribution-free`, `arbitrary distance`, `model-free`, `selection-immune`, `feedback universality`, `erasure of the reversal`, `spurious -1.05 dex`, `earlier_submissions.json`) + truncated mid-word at `1500` / `2506` chars. | Exact drop-in text matching revised `SOLUTION.md` (`1,458` and `2,484` chars — zero truncation, zero stale claims). |
| **Issue `#11469` `Result`** | Truncated mid-word at `3500` chars inside Proposition 1 (`selection-immun`). | Tightened `SOLUTION.md` `## Result` to `3,480` chars — all 4 results, equations, caveats, and headline numbers fit with zero truncation. |
| **Pinned `PC-000058/README.md`** | Unrevised Round-0 write-up (`\kappa>0` for any selection, `"rules out pure mass-only/non-causal assembly"`, `"non-identifiable artifacts"`, `"refutes King (2026)"`). | Replaced by concise, fully revised `README.md` linking to `submission/{SOLUTION.md,verify.py,CHANGES.md}` and summarizing only verified conditional results. |
| **`SOLUTION.md` Bibliography & Formatting** | `Li et al. (2025)` mislisted as `ApJ`; missing published vols/DOIs for Jin25, Winkel24/25, De Nicola25/26, Davis26, Lawley 1943, Sherman & Morrison 1950, Brascamp & Lieb 1976; LaTeX text escapes (`S\'ersic`, `Pr\'ekopa`, `Macci\`o`); `SLC_1(v_0,1)` notation; `Maiolino+24` unclarified as tabulated via Davis26 Table 2. | `Li et al. (2025)` corrected to `MNRAS 543, 1878–1898` (`10.1093/mnras/staf1594`); all published vols/DOIs verified via Crossref & arXiv API; clean UTF-8 diacritics; self-contained Brascamp–Lieb curvature statement; Maiolino+24 explicitly attributed via opened Davis+26 Table 2; full ETG/LTG scatter-budget breakdown preserved in `## Verification`. |
| **`verify.py` Audit & Cleanliness** | Residual Round-0 names `verify_theorem1_selection` and `# PART 3: THEOREM 2 ... & THEOREM 3`; Winkel24 40-row subset comment imprecise. | Renamed to `verify_proposition1_selection` and `PROPOSITION 2 ... & PROPOSITION 3`; clarified Winkel24 40-row complete virial-product/BLR + bulge-$\sigma_\star$ subset; re-verified all 285+12 embedded rows against extracted primary arXiv LaTeX tables (**0 mismatches**); confirmed `cd /tmp && python3 -W error -I verify.py` exits `0` with zero warnings in `20.7 s` (bit-for-bit identical numerical outputs). |

---

## Continuity Note: Round 1 Substantive Revisions Preserved

All substantive Round 1 revisions remain intact in `SOLUTION.md`, `verify.py`, and the new `README.md`:
1. **Proposition 1** credited to Pearson (1903), Aitken (1935), Lawley (1943), Sherman & Morrison (1950), and Brascamp & Lieb (1976) / Saumard & Wellner (2014); joint normality and log-concavity stated explicitly with the exact bimodal counterexample ($w(u)=0.03+0.97\cdot\mathbf{1}[u>2] \implies \mathrm{Var}=2.000,\kappa=-0.500$).
2. **Causal claims qualified:** $\beta_{\sigma|M_{\rm sph}}^{\rm obs}>2$ rules out only the statistical null $\beta_{\sigma|M_{\rm sph}}^{\rm true}=0$ (constructive 1-factor latent common-cause model matches Shankar ETG/LTG $S_{\rm int}$ to $2.8\times 10^{-17}/3.5\times 10^{-18}$); regression shares labeled as statistical rather than causal; 7-node compelled masses reported honestly (`0.205 vs 0.057` S, `0.125 vs 0.729` E, `0.166 vs 0.409` uncensored `E_det`); matched-sample 5-node tests and both $N=28$ (`0.383±0.185`, `32% > 0.5`) and $N=500$ (`0.647±0.066`, `100% > 0.5`) latent-hub simulations included.
3. **Davis et al. (2026) and King (2026) framed conditionally:** Fixed-$M$ unbiasedness of Davis Eq. (3) proven (Proposition 3), with the $-1.05$ dex shift shown to depend on applying the local spiral mass prior; King (2026)'s citation of Zubovas & King (2012b) and $t\sim 2t_S$ accurately attributed, with $\sigma^4/\sigma^5/\sigma^2$ slopes framed as consequences of assumed $R_{\rm clear}(\sigma)$ laws; exact deduplication (`285 rows = 169 distinct local galaxies + 12 high-z`) verified.
