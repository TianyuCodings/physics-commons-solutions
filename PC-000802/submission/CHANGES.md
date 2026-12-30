# Revision Round 2 Summary (`CHANGES.md`) — PC-000802 (Issue #11603)

This Round-2 revision addresses the reviewer's request on Issue `#11603` (`pc-intake:revision-2`) in full, synchronizes all sections of `SOLUTION.md` and `verify.py`, and provides exact, untruncated drop-in replacement blocks so the publisher can synchronize the live GitHub issue body (`### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, `### Sources used`, and `### Materials`) and `PC-000802/README.md` with the revised `SOLUTION.md`.

---

## Round-2 Request 1: Synchronize Issue `#11603` sections with revised `SOLUTION.md` & make state-3-only hydrolysis assumption explicit on every quoted smFRET bound

- **Reviewer point (`pc-intake:revision-2`):**
  > *"Please update the issue's 'Which open part does this address?' and 'Earlier submissions this builds on' sections to match your revised SOLUTION.md, as they still say the work explains why Cdc37, Aha1 and Sba1 are jointly required and proves that Aha1's twofold ATPase increase cannot cross the 1 kBT threshold (claims your revision withdraws), and where those sections quote the smFRET-derived bounds, please state that they also assume hydrolysis only from closed state 3."*

### Root Cause Diagnosis (Live Issue `#11603` Audit)

Inspecting the live GitHub Issue `#11603` JSON (`issue_11603.json`) confirmed that Round 1 updated `### Result` and `### Materials`, leaving `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Sources used` from the initial pre-revision submission (and truncated mid-sentence at 1,500 / 2,500 / 3,500 / 3,000 characters):

1. **Stale text currently in live Issue `#11603` `### Which open part does this address?`** (1,500 chars, truncated at `3. It formalizes the transiti`):
   - Quoted verbatim: *"It derives microscopic-rate-independent lower bounds within the localized-exchange 8-state prism topology linking the published smFRET cycle affinities of Vollmar et al. (2024) ($|\Delta G_{\text{obs}}| = 2.1\,k_B T$) and Ratzke et al. (2014) ($> 3.0\,k_B T$) to Hsp90's tether-severing branching ratio $\Gamma_{\text{sev}}$ and mechanochemical coupling stoichiometry $\eta_{\text{mech}}$, explaining quantitatively why only $10.5\%\text{–}15\%$ (or $8.4\%\text{–}20\%$ across $\Delta\mu_{\text{ATP}} \in [15, 25]\,k_B T$) of $\Delta\mu_{\text{ATP}}$ appears in the conformational loop **and why Cdc37, Aha1, and Sba1 are jointly required**, while quantifying sensitivity to multi-site open-state exchange and non-Markovian coarse-graining."*
   - **Defects:** (i) Retained the withdrawn *"why Cdc37, Aha1, and Sba1 are jointly required"* claim; (ii) omitted the **hydrolysis only from closed state 3 ($3_T \leftrightarrow 3_D$)** assumption on the smFRET-derived bounds (and omitted closed-state-2 hydrolysis relaxation); (iii) omitted H. Xu (2020); (iv) truncated mid-word at `3. It formalizes the transiti`.

2. **Stale text currently in live Issue `#11603` `### Earlier submissions this builds on`** (2,506 chars, truncated at `3. **Advancing beyond De Los Rios & Barducci (2014) and Goloubinoff et al. (2018):** `):
   - Quoted verbatim: *"Theorem 2 provides the closed-form mechanochemical stoichiometry ($\eta_{\text{mech}} = p_A^T - p_A^D$) and two-sided leakage bounds on the localized-exchange 8-state prism, inverting $2.1\,k_B T$ and $3.0\,k_B T$ into microscopic-rate-independent lower bounds within that topology ($\Gamma_{\text{sev}} > 7.17$ and $> 19.09$; $\phi_{\text{hyd}} > 87.8\%$ and $> 95.0\%$, insensitive to $\Delta\mu_{\text{ATP}} \in [15, 25]\,k_B T$ to $3.06\times 10^{-7}$), showing that logarithmic leakage compression accounts for the $8.4\%\text{–}20\%$ apparent affinity capture, **proving why Aha1's $2\times$ ATPase increase alone ($\le \ln 2 = 0.693\,k_B T$) cannot cross the $1\,k_B T$ threshold without Sba1 and Cdc37**, and clarifying explicitly how multi-site open-state exchange relaxes the single-edge bound."*
   - **Defects:** (i) Retained the withdrawn *"proving why Aha1's $2\times$ ATPase increase alone ($\le \ln 2 = 0.693\,k_B T$) cannot cross the $1\,k_B T$ threshold without Sba1 and Cdc37"* claim and misattributed Vollmar et al.'s $2.6\text{ min}^{-1}$ ATPase rate; (ii) quoted $\Gamma_{\text{sev}} > 7.17$, $> 19.09$ and $\phi_{\text{hyd}} > 87.8\%$, $> 95.0\%$ as conditional only on localized open-state exchange without stating that they **also assume ATP hydrolysis exclusively from closed state 3 ($3_T \leftrightarrow 3_D$)**; (iii) omitted comparison with H. Xu (2020); (iv) truncated mid-section at item 3.

3. **Additional sync items spotted in `issue_11603.json`:**
   - `### Sources used` is still from the initial submission (missing H. Xu 2020 as Ref. 6 and truncated mid-entry at Ref. 11).
   - `### Result` is truncated mid-LaTeX at 3,500 chars (`($0.9123\text{`).
   - Issue **Title** (`[PC-802] Solution: Nonequilibrium Markov-network account of the Hsp90 ATPase paradox: leakage-capped affinity and client-class requirement matrix`) was audited and confirmed accurate (no withdrawn claims).

### Changes Applied Across `SOLUTION.md` and `verify.py`

1. **`## Which open part` in `SOLUTION.md` tightened to 1,493 characters (untruncated even under a 1,500-char cap):**
   - Explicitly quotes the smFRET-derived bounds ($\Gamma_{\text{sev}} > 7.17$ / $\phi_{\text{hyd}} > 87.8\%$ for $2.1\,k_B T$ and $\Gamma_{\text{sev}} > 19.09$ / $\phi_{\text{hyd}} > 95.0\%$ for $> 3.0\,k_B T$) and explicitly states: *"These single-edge bounds **assume both state-0-only open exchange ($0_D \leftrightarrow 0_T$) and hydrolysis only from closed state 3 ($3_T \leftrightarrow 3_D$)**; we quantify relaxation under closed-state-2 hydrolysis ($2_T \leftrightarrow 2_D$), state-1 exchange, and non-Markovian lumping."*
   - Contains zero withdrawn Aha1 / $1\,k_B T$ / joint-requirement claims, cites H. Xu (2020), and retains all three numbered contributions plus the experimental gaps explaining why the claim is `partial result`.
2. **Line-by-line audit of every quoted smFRET-derived bound across `SOLUTION.md`:**
   - `## Result` (Theorem 2 bullets for $1.0\,k_B T \implies \Gamma_{\text{sev}} > 1.718$, $2.1\,k_B T \implies \Gamma_{\text{sev}} > 7.166$, and $>3.0\,k_B T \implies \Gamma_{\text{sev}} > 19.086$): made **every individual bullet** explicitly state *"conditional on both state-0-only open exchange ($0_D \leftrightarrow 0_T$) and hydrolysis exclusively from closed state $3$ ($3_T \leftrightarrow 3_D$)"*.
   - `## Result` Summary Transition-Requirement Matrix (row 2): tightened to *"conditional on both state-0-only open exchange and hydrolysis only from closed state 3; relaxed if state 2 hydrolyzes or state 1 exchanges"*.
   - `## Verification` (Item 3, first bullet): explicitly states *"assuming both state-0-only open exchange $0_D \leftrightarrow 0_T$ AND hydrolysis only from closed state 3, $3_T \leftrightarrow 3_D$"*.
   - `## Comparison with known results` (Item 1.2 on Xu 2020 vs. Theorem 2, Item 3 on Ratzke/Vollmar, and Item 6.3 Falsifiable Prediction #3): tightened every single mention so that all quoted bounds explicitly state **both** assumptions (localized state-0-only open exchange AND hydrolysis exclusively from closed state 3), and Item 3 explicitly reiterates that a twofold ATPase shift ($\le \ln 2 = 0.693\,k_B T$) does *not* prevent crossing $1.0\,k_B T$ and does *not* prove joint requirement of Cdc37, Aha1, and Sba1.
   - Zero instances of any withdrawn claim remain anywhere in `SOLUTION.md` or `verify.py`.
3. **Primary-literature precision polish (verified directly from downloaded XML/HTML):**
   - Re-verified all six core primary sources (`arXiv:2308.16629` / `PMC11687934`, `PMC10148809`, `PMC10794413`, `PMC12280139`, `PMC12669725`, `PMC7642271`).
   - Refined `## Comparison with known results` Item 1.1 wording for `T171A`/`E372K` from *"clamp-destabilizing suppressors"* to *"clamp-tuning suppressors (`T171A`/`E372K`, modulating nucleotide-pocket/lid/R380-loop dynamics back into the viable window without restoring ATPase activity; Reidy et al. 2023; Reidy & Masison 2025)"* to match Reidy & Masison (2025) Fig. 3 (where `E372K` rescues both under-clamped `R32A` and `E33A` via R380-loop/lid modulation).
   - Updated `verify.py` header to `Revision 2` and confirmed all numerical values match `SOLUTION.md` verbatim.

---

## GitHub Issue & Materials Sync Instructions (for publisher)

Please apply the following updates to Issue `#11603` (and the linked materials repo) before commenting `/recheck`:

### 1. Replace `### Which open part does this address?` in Issue `#11603` with (1,493 chars — verbatim match to `SOLUTION.md` `## Which open part`, fits under 1,500-char limit without truncation):

```markdown
This work provides a theoretical nonequilibrium Markov-network partial resolution of PC-000802 (Silbermann et al. 2024; Vollmar et al. 2024; Reidy & Masison 2025), extending Xu (2020):

1. **Tether-severing vs. directionality:** Separates structural clamp-tether severing ($\mathcal{E}=1$, kinetic catalysis) from thermodynamic directionality ($|\Delta G_{\text{obs}}|>0$, $\mathcal{E}>1$), reconciling Reidy et al. (2023), Reidy & Masison (2025), Vollmar et al. (2024), Kirschke et al. (2014), and Tian et al. (2025).
2. **smFRET stoichiometry & conditional bounds:** Derives exact Kirchhoff stoichiometries ($\eta_{\text{mech}}$) and bounds linking Vollmar et al. (2024) ($2.1\,k_B T$) and Ratzke et al. (2014) ($>3.0\,k_B T$) to $\Gamma_{\text{sev}} > 7.17$ ($\phi_{\text{hyd}} > 87.8\%$) and $\Gamma_{\text{sev}} > 19.09$ ($\phi_{\text{hyd}} > 95.0\%$). These single-edge bounds **assume both state-0-only open exchange ($0_D \leftrightarrow 0_T$) and hydrolysis only from closed state 3 ($3_T \leftrightarrow 3_D$)**; we quantify relaxation under closed-state-2 hydrolysis ($2_T \leftrightarrow 2_D$), state-1 exchange, and non-Markovian lumping.
3. **Client duality & outsourcing:** Formalizes $C_T$/$C_D$ enrichment duality and external driving (CK2/PP5 PTM cycling; Hsp70/Hsp90 GR counter-pumping).

**Still open (`partial result`):** Microscopic rate measurements, multicolor smFRET localization of hydrolysis ($2$ vs. $3$) and exchange ($0$ vs. $1$), and `E33A` $\pm$ CK2/PP5 assays.
```

### 2. Replace `### Earlier submissions this builds on` in Issue `#11603` with (2,470 chars — verbatim match to `SOLUTION.md` `## Comparison with known results`, fits under 2,500-char limit without truncation):

```markdown
None (no earlier independent Physics Commons submission exists for PC-802; GitHub search returns only #11603). Relative to published literature:

1. **H. Xu (2020), *Biophys. J.* 119, 1538 (`PMC7642271`):** Xu built a thermodynamically consistent mass-action model of ATP-driven Hsp90 activation of v-Src (Cdc37 $d$-state selectivity, Aha1's competing roles, zero-flux/sequestration proofs). Beyond Xu (2020), we add: (i) Thm 1B's Sabatier Goldilocks window for post-2020 `E33A` viability and `T171A`/`E372K` clamp-tuning rescue; (ii) Thm 2's 8-state smFRET conductance law and conditional bounds; (iii) Thm 3's $C_T$/$C_D$ duality (explaining Xu's Table 1: $\widetilde{\Gamma}_{\text{sev}}^m/\widetilde{\Gamma}_{\text{sev}}^d = 4.73, \Delta\Phi = +1.555\,k_B T$; unifying ADP-bound PINK1, Tian et al. 2025) and tether-severing boundary; and (iv) Thm 4's external driving (CK2/PP5 PTM cycling; Hsp70/Hsp90 GR counter-pumping).
2. **Reidy et al. (2023) & Reidy & Masison (2025):** Thm 1A proves pure exchange preserves detailed balance ($\Delta G_{\text{obs}}=0, \mathcal{E}=1$); Thm 1B quantifies the bounded `E33A` window; Thm 4 explains external in vivo driving (CK2/PP5 or Hop-bridged Hsp70) without Hsp90 hydrolysis.
3. **Ratzke et al. (2012, 2014) & Vollmar et al. (2024):** Thm 2 derives exact stoichiometry ($\eta_{\text{mech}} = p_A^T - p_A^D$) and conditional bounds linking $|\Delta G_{\text{obs}}| = 2.1\,k_B T$ (Vollmar et al. 2024; ATPase $2.6\pm 0.3\text{ min}^{-1}$ for all five components Hsp90+Ste11+Cdc37+Aha1+Sba1 together) and $>3.0\,k_B T$ (Ratzke et al. 2014) to $\Gamma_{\text{sev}} > 7.17$ ($\phi_{\text{hyd}} > 87.8\%$) and $\Gamma_{\text{sev}} > 19.09$ ($\phi_{\text{hyd}} > 95.0\%$). **Both bounds assume localized state-0-only open exchange ($0_D \leftrightarrow 0_T$) AND hydrolysis exclusively from closed state 3 ($3_T \leftrightarrow 3_D$)**; with state-0-only exchange, state-2 hydrolysis ($2_T \leftrightarrow 2_D$) still reproduces $J_{\text{hyd}}=2.60\text{ min}^{-1}$ and $\Delta G_{\text{obs}}=2.257\,k_B T$ at $k_{\text{hyd},2}/k_{30}^T=1.80$. Moreover, a twofold ATPase shift ($\le \ln 2$) does *not* prevent crossing $1\,k_B T$ and does *not* prove joint requirement of Cdc37, Aha1, and Sba1.
4. **De Los Rios & Barducci (2014) & Goloubinoff et al. (2018):** Thm 3 separates symmetric tether-severing ($>4{,}200\times$ speedup at $\mathcal{E}=1$) from genuine client enrichment ($\mathcal{E} \neq 1$) via the $C_T$/$C_D$ duality.
```

### 3. Concise Untruncated Drop-In for `### Result` (`< 3,500` chars, avoids mid-LaTeX truncation; full equations & matrix in `submission/SOLUTION.md`):

```markdown
We reconcile the eukaryotic Hsp90 ATPase paradox (Panaretou+ 1998; Obermann+ 1998; Silbermann+ 2024) via four proved Markov-network theorems ($\Delta\mu_{\text{ATP}}\approx 20\,k_B T$, $\Phi(\Gamma;\Delta\mu)\equiv k_B T\ln[(1+\Gamma)/(1+\Gamma e^{-\beta\Delta\mu})]$), building on De Los Rios & Barducci (2014), Goloubinoff+ (2018), and Xu (2020):

1. **Thm 1 (Equilibrium Closure & Goldilocks Window):** (1A) Pure nucleotide exchange ($k_{\text{hyd}}=k_{\text{syn}}=0$, stationary chemostats, no external ATPase/PTM coupling) gives identically $\mathcal{A}(\mathcal{C})=0$, $\Delta G_{\text{obs}}=0$, $J_{\text{conf}}=0$, and $\mathcal{E}=1$. (1B) Structural $\gamma$-P$_i$–R380 clamping ($\Delta G_{\text{tether}}$, Reidy & Masison 2025) catalyzes sink turnover inside a **bounded Goldilocks window** ($[2.37,7.62]\,k_B T$ at $k_{\min}=0.25\text{ min}^{-1}$ for yeast `E33A`), failing at under-clamping (`D79N`/`R380A`) and over-clamping (`E33A`+p23); hydrolysis ($k_{\text{hyd}}>0$) removes the upper ceiling ($v_\infty=0.9123/1.4857\text{ min}^{-1}$ at $k_{\text{hyd}}=1.3/2.6\text{ min}^{-1}$).
2. **Thm 2 (8-State smFRET Prism & Conditional Bounds):** Assuming **both** state-0-only open exchange ($0_D\leftrightarrow 0_T$) **and** closed-state-3-only hydrolysis ($3_T\leftrightarrow 3_D$), Kirchhoff reduction yields $\eta_{\text{mech}}=p_A^T-p_A^D\in(-1,1)$ and $-\Phi(G_B^T/G_B^D)<\Delta G_{\text{obs}}<k_B T\ln[1+\Gamma_{\text{sev}}(1-e^{-\beta\Delta\mu_{\text{ATP}}})]$ ($\Gamma_{\text{sev}}=k_{\text{hyd}}/k_{30}^T$). Conditional on **both** assumptions, $|\Delta G_{\text{obs}}|=1.0,2.1$ (Vollmar+ 2024 five-component complex, ATPase $2.6\pm 0.3\text{ min}^{-1}$) and $>3.0\,k_B T$ (Ratzke+ 2014 +p23) give $\Gamma_{\text{sev}}>1.718,7.166,19.086$ ($\phi_{\text{hyd}}>63.21\%,87.75\%,95.02\%$). Doubling $\Gamma_{\text{sev}}$ ($\le\ln 2$) does *not* prevent crossing $1\,k_B T$ ($1\to 2$: $0.6931\to 1.0986\,k_B T$) and does *not* prove Cdc37/Aha1/Sba1 joint requirement. State-2 hydrolysis ($2_T\leftrightarrow 2_D$, state-0 exchange only) violates the single-edge bound in $6.17\%$ of trials and matches Vollmar's $J_{\text{hyd}}=2.60\text{ min}^{-1},\Delta G_{\text{obs}}=2.257\,k_B T$ at $k_{\text{hyd},2}/k_{30}^T=1.80$ (state-1 exchange: $7.13\%$).
3. **Thm 3 ($C_T$/$C_D$ Duality & Tether-Severing):** $k_B T\ln\mathcal{E}_{\max}^{(C_T)}=\Phi(\widetilde{\Gamma}_{\text{sev}}^M)-\Phi(\widetilde{\Gamma}_{\text{sev}}^U)$ (GR, Ste11, Xu's v-Src $\widetilde{\Gamma}_{\text{sev}}^m/\widetilde{\Gamma}_{\text{sev}}^d=4.73$) vs. sign-reversed $k_B T\ln\mathcal{E}_{\max}^{(C_D)}=\Phi(\Lambda_{\text{cap}}^U)-\Phi(\Lambda_{\text{cap}}^M)$ (ADP-bound PINK1, Tian+ 2025). At symmetry, $\mathcal{E}=1$ identically despite $4{,}203.4\times$ MFPT speedup.
4. **Thm 4 (Outsourcing):** (4A) On `E33A`, maturation-unmasked CK2/PP5 dephosphorylation of Cdc37-pS13 restores $\mathcal{E}>1$ ($2.994$ open-PP5, $158.46$ closed-PP5; client-free PP5 gives $\mathcal{E}=1$). (4B) Exact Schur-complement GR counter-pumping $\mathcal{E}_{\text{tot}}=(w_{\text{sol}}+w_{70}\mathcal{E}_{70}+w_{90}\mathcal{E}_{90})/(w_{\text{sol}}+w_{70}+w_{90})$ explains in vitro `E47A` stall ($96.0\%$ trapped), `WT` rescue ($\mathcal{E}=1.6907$), and in vivo `E33A`+suppressor+NEF recovery (Hop-bridged $\mathcal{E}=1.1085$). Full details: `submission/SOLUTION.md`.
```

### 4. Additional Issue & Materials Sync Checklist
- **Issue Title:** Keep `[PC-802] Solution: Nonequilibrium Markov-network account of the Hsp90 ATPase paradox: leakage-capped affinity and client-class requirement matrix` (verified accurate; contains no withdrawn claims).
- **`### Claim`:** Keep `partial result`.
- **`### Result`:** Replace with Section 3 above (`< 3,500` chars) or sync cleanly without mid-LaTeX truncation.
- **`### Sources used`:** Re-sync from revised `SOLUTION.md` `## Sources` so H. Xu (2020) appears as Ref. 6 (live issue still reflects pre-Round-1 sources without Xu 2020).
- **`### Materials`:** Update pinned commit link to the Round-2 revision commit of `TianyuCodings/physics-commons-solutions/.../PC-000802`.
- **`PC-000802/README.md` (in `TianyuCodings/physics-commons-solutions`):** Sync if it still holds pre-revision text so no withdrawn claims or unqualified smFRET bounds remain anywhere in the materials repository.

---

## Prior Round-1 Changes (Retained Intact)

All three Round-1 reviewer points (`pc-intake:revision-1`) remain completely satisfied in `SOLUTION.md` and `verify.py`:
1. Withdrew the false Aha1 twofold-ATPase / $1\,k_B T$ crossing and Cdc37/Aha1/Sba1 joint-requirement claims; verified explicitly that $\Gamma_{\text{sev}}: 1 \to 2$ lifts $B_{\text{fwd}}$ from $0.6931$ to $1.0986\,k_B T$ and $k_{\text{hyd}}: 0.4 \to 0.8\text{ min}^{-1}$ lifts $\Delta G_{\text{obs}}$ from $0.7309$ to $1.0505\,k_B T$; attributed $2.6 \pm 0.3\text{ min}^{-1}$ to all five components (Hsp90 + Ste11 + Cdc37 + Aha1 + Sba1) together and benchmarked `Cdc37+Ste11+Aha1+ATP (no Sba1)` at $2.20\text{ ATP/min}$ (Vollmar et al. 2024 Fig. 4).
2. Added full analytical and Monte Carlo scope verification for closed-state-2 hydrolysis ($2_T \leftrightarrow 2_D$) with exchange strictly at state $0$ ($307/4{,}975 = 6.17\%$ exceed $B_{\text{fwd}}$, $27$ with $\Delta G_{\text{obs}} > 2.1\,k_B T$ & $k_{\text{hyd},2}/k_{30}^T < 7.17$; joint state-2+3: $151/4{,}965 = 3.04\%$, $15$ with $\Delta G_{\text{obs}} > 2.1\,k_B T$ & ratio $< 7.17$; explicit benchmark $J_{\text{hyd}} = 2.60\text{ ATP/min}$, $\Delta G_{\text{obs}} = 2.257\,k_B T$ at $k_{\text{hyd},2}/k_{30}^T = 1.80$) and corrected Falsifiable Prediction #3.
3. Cited, compared against, and quantitatively cross-checked H. Xu, *Biophysical Journal* **119**, 1538–1549 (2020) (`PMC7642271`, Table 1 v-Src rates: $\widetilde{\Gamma}_{\text{sev}}^m/\widetilde{\Gamma}_{\text{sev}}^d = 4.73$, $\Delta\Phi = +1.555\,k_B T$, $p_{\text{rel}}(m)/p_{\text{rel}}(d) = 24.34\times$).

---

## Verification Runtime & Consistency Audit

- Ran `python3 -W error verify.py`: **exit code `0`**, zero warnings, stdlib + `numpy` only, no network, deterministic RNG seeds, runtime `~4.8 s`.
- Verified every single number and section heading (`## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`) in `SOLUTION.md` against `verify.py` output.
