# Revision Round-2 Summary & Point-by-Point Response to Reviewers — PC-000785 (Issue #11602)

This Round-2 revision addresses both reviewer requests on [Physics Commons Issue #11602](https://github.com/OpenRSI-Foundation/physics-commons/issues/11602#issuecomment-8191532264). Every analytical proof, exact time-domain first-passage convolution identity, transient numerical stress test, LiP-MS fold-change check, constructive counterexample, nucleation horizon, and 12-compartment linear program is reproduced by `verify.py` (stdlib + `numpy` + `scipy` only, no network, `< 3 s`, exit code `0`, zero warnings under `python3 -W error`).

---

## Response to Round-2 Point 1: Whole Submission Sync (`PC-000785/README.md` + Issue #11602 Body & `Advances`)

**Reviewer critique:** *"Please make the whole submission match the revision: README.md in the pinned folder is still the earlier write-up (with the 82.64% and 17.36% bounds, the RfaH floor and no persistent chaperone-delivered compartment), and the issue's Advances text still says Regime II traps are at least 15.14% under H_cat, although your revised Theorem 3 gives 0% there unless x6b = 0 is also assumed."*

**Exact stale content identified and audited:**
1. **Stale pinned `PC-000785/README.md` (at commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`):**
   - Lines 26–29 & 151–174: Still contained the Round-0 10-compartment LP (omitting persistent chaperone-delivered compartments $x_{6b}, x_{8b}$), Tier 1 $f_{\text{II,sol}} \in [15.14\%, 26.64\%]$ under $\mathcal{H}_{\text{cat}}$ without excluding $x_{6b}$, withdrawn Tier 2 headline bounds **$f_{\text{eq}} \in [82.64\%, 99.98\%]$** and **$f_{\text{meta}} \in [0.02\%, 17.36\%]$** (Porter & Looger 2018), and the removed **RfaH $1/4{,}300 = 0.023\%$ *E. coli* lower floor** (lines 27, 29, 32, 161, 171–172).
   - Lines 22, 31, 122–126, 177: Still treated Tsuboyama et al.'s $4.75\text{ kcal/mol}$ Group 0/1 cutoff as a small-domain stability ceiling and claimed Class A ($L \le 70\text{ aa}$) **$f_{\text{eq}}^{(A)} \approx 95\%\text{–}100\%$** (plus unverified `2,429` protein count for Tarbox et al. 2025 on lines 33 & 179, and `R_spont = 67%` $\to$ `8.14%–19.64%` on line 174).
   - Line 245 (`**Advances Over Published Literature:**`): Still claimed Regime II entanglement traps *"comprise at least $15.14\%$ of soluble E. coli proteins under $\mathcal{H}_{\text{cat}}$ at $R_{\text{spont}} = 60\%$"*.
2. **Stale & mid-word-truncated live GitHub Issue `#11602` body:**
   - `### Which open part does this address?`: Still Round-0 text and mid-word truncated at `"upper bound on $G_N \ge G_U$ metastabi"` (1,500-char cap).
   - `### Earlier submissions this builds on` / `**Advances Over Published Literature:**`: Still Round-0 text stating *"no prior published submissions"*, STILL claiming *"Regime II entanglement traps, which comprise at least $15.14\%$ of soluble E. coli proteins under $\mathcal{H}_{\text{cat}}$ at $R_{\text{spont}} = 60\%$"* (contradicting revised Theorem 3, which gives **$0.00\%$** under apyrase Tiers 1a/1b unless **$x_{6b} = 0$** is also assumed in Tier 1c), and mid-word truncated at `"Regime IVa)—whi"` (2,500-char cap).
   - `### Result`: Updated in Round 1, but mid-word truncated at `"Applying Theorem 1.2 withou"` (3,500-char cap), cutting off the $20.99\%$ bound, Theorem 1.3, Theorem 2, and Theorem 3.
   - `### Sources used`: Still Round-0 31-item list (missing Zuber 2019, Yadav 2026, Xia 2026) and mid-word truncated at item 11 `"https://do"` (3,000-char cap).

**How addressed:**
1. Audited and synchronized every section of `submission/SOLUTION.md` so **zero stale claims remain anywhere**.
2. Sized the issue-synced sections of `submission/SOLUTION.md` strictly below GitHub's truncation caps so no mid-word truncation can occur: `## Result` = **3,494 chars** (`< 3,500`), `## Which open part` = **1,480 chars** (`< 1,500`), and `## Comparison with known results` = **2,398 chars** (`< 2,494`, fitting under 2,500 even with a `"None. "` prefix).
3. Provided verbatim publisher drop-in blocks below for **every** Issue `#11602` section (including a `< 2,950`-char `### Sources used` block) AND explicit replacement instructions for **`PC-000785/README.md`** in `TianyuCodings/physics-commons-solutions`.

---

## Response to Round-2 Point 2: Two Unproved Steps in the $20.99\%$ Bound (5-Min Transient with $k_{MN} \ge 0$ & LiP-MS Native-Majority Bridge)

**Reviewer critique:** *"The 20.99% bound applies Theorem 1.2 to 5-minute LiP-MS calls, but your proof covers the steady state (and transients only for passive networks or with no direct M to N conversion), and a refoldable call (fewer than two peptides changed more than twofold) does not by itself show a native majority; please either prove these two steps or state both as explicit assumptions wherever the bound is quoted."*

**How addressed (combining a new exact all-time theorem with strict explicit-assumption hygiene):**
1. **Step A — 5-Minute Transient Bound with Arbitrary $k_{M_j N} \ge 0$ (New Theorem 1.2b + Explicit Condition C3):**
   - **What is now PROVED analytically for ALL $t \ge 0$, ALL $n$-state pure-unfoldase networks, and ARBITRARY $k_{M_j N} \ge 0$ (`SOLUTION.md` §1.2b, `verify.py` §1B-ii):** Setting $q_i(t) = e^{\beta G_i} P_{U \to i}(t)$ ($i \ne U$) and using passive detailed balance $k_{ji} e^{-\beta G_j} = k_{ij} e^{-\beta G_i}$ yields $\frac{d\mathbf{q}_{-U}}{dt} = A\mathbf{q}_{-U} + P_{U \to U}(t)\mathbf{b}$, where $A$ is the $(n-1)\times(n-1)$ backward sub-generator on $V \setminus \{U\}$ killed upon entering $U$, $b_i = k_{iU}$, and $r_i = k_{\text{ch},i} \ge 0$. Comparing Duhamel's solution $e^{-\beta\Delta_N}P_{U \to N}(t) = \int_0^t P_{U \to U}(t-s)[e^{As}\mathbf{b}]_N\,ds$ against the strong-Markov first-passage decomposition $P_{N \to U}(t) = \int_0^t P_{U \to U}(t-s)[e^{As}(\mathbf{b}+\mathbf{r})]_N\,ds$ gives the exact identity (verified by adaptive quadrature across 40 random $n = 3\text{–}7$ dense networks to max relative error **$1.020 \times 10^{-15}$**):
     $$P_{N \to U}(t) - e^{-\beta\Delta_N} P_{U \to N}(t) \;=\; \int_0^t P_{U \to U}(t - s)\, \big[e^{As}\mathbf{r}\big]_N\, ds \;\ge\; 0 \quad \Longrightarrow \quad P_{U \to N}(t) \;\le\; e^{\beta\Delta_N} P_{N \to U}(t) \;\le\; e^{\beta\Delta_N} \quad (\forall\, t \ge 0).$$
     Consequently, **for every Regime IVa state with $G_N > G_U + RT\ln 2$ ($0.4107\text{ kcal/mol}$ at $25^\circ\text{C}$; $0.4272\text{ kcal/mol}$ at $37^\circ\text{C}$), $P_{U \to N}(t) < 1/2$ holds unconditionally for ALL $t \ge 0$ without assuming steady state and for arbitrary direct conversion $k_{M_j N} \ge 0$** (and taking $t \to \infty$ immediately recovers the steady-state Matrix-Tree bound).
   - **Transparent status of the narrow $0 \le G_N - G_U \le RT\ln 2$ ($0.41\text{ kcal/mol}$) boundary strip:** The sharper bound $P_{U \to N}(t) \le e^{\beta\Delta_N}/(1 + e^{\beta\Delta_N})$ (which extends down to $G_N = G_U$) is proved analytically for all $t \ge 0$ on arbitrary $n$-state passive networks and arbitrary $n$-state pure-unfoldase networks with $k_{M_j N} = 0$, and at NESS for arbitrary $n$-state pure-unfoldase networks with $k_{M_j N} \ge 0$. On finite-$t$ pure-unfoldase networks with $k_{M_j N} > 0$, our identity reduces the sharper bound to $P_{U \to N}(t) + P_{N \to U}(t) \le 1$; numerical stress tests across $50{,}000$ exact 3-state networks (including $228$ complex-eigenvalue damped-oscillatory systems; max excess $-4.109 \times 10^{-11}$) and $1{,}500$ $n = 4\text{–}6$ dense networks (max excess $-9.190 \times 10^{-4}$; $\max[P_{U\to N}+P_{N\to U}-1] = -1.177 \times 10^{-3}$) find zero violations, but we do **not** claim an analytical general-$n$ proof of $P_{U \to N}(t) + P_{N \to U}(t) \le 1$. Therefore, we state **Condition (C3)** (5-min NESS equilibration or $k_{M_j N} = 0$ on the $0 \le G_N - G_U \le 0.41\text{ kcal/mol}$ strip; automatic for $G_N > G_U + 0.41\text{ kcal/mol}$) explicitly **everywhere** the $20.99\%$ bound is quoted.
2. **Step B — LiP-MS Refoldable Call $\implies$ Native Majority $P_N > 1/2$ (Explicit Condition C4):**
   - Verified verbatim from To et al. (2022, `PMC9860312`) that a protein ($\ge 2$ quantified peptides) is called *nonrefoldable* if $\ge 2$ peptides differ $> 2$-fold at $P < 0.01$ (Welch's $t$-test; $87\text{–}89\%$ replicate protein-call agreement), and *refoldable* otherwise ($< 2$ peptides changed $> 2$-fold).
   - Demonstrated quantitatively (`SOLUTION.md` §1.2c, `verify.py` §1C-ii) why this operational call does **not** mathematically imply $P_N > 1/2$: for a tryptic peptide with native intensity $a_N$ and non-native intensity $a_{\text{non}} = \gamma a_N$, the refolded/native ratio $R_p = P_N + \gamma(1 - P_N)$ stays within the $2$-fold cutoff ($R_p \ge 0.5$) whenever $P_N \ge \max(0, (0.5 - \gamma)/(1 - \gamma))$—so even at $\gamma = 0$, $P_N = 0.50$ lies on the cutoff, at $\gamma = 0.30$ a non-majority $P_N = 0.40$ gives $R_p = 0.58$ ($1.72$-fold $\le 2$-fold), and at $\gamma \ge 0.50$ even $P_N = 0$ never crosses $2$-fold.
   - Split the boundary conditions cleanly into **(C1)–(C4)** and stated **both** (C3) (5-min NESS/$k_{M_j N}=0$ kinetic bridge on $0 \le G_N - G_U \le 0.41\text{ kcal/mol}$, automatic above $+0.41\text{ kcal/mol}$) and (C4) (LiP-MS refoldable call $< 2$ peptides $> 2$-fold $\implies P_N(5\text{ min}) > 1/2$, plus soluble-cohort representativeness) **every single time** `20.99%` / `165/786` / `79.01%` / `621/786` / `24.01%` is quoted in `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`) and in the Issue `#11602` drop-ins below.

---

## GitHub Issue #11602 & Pinned Folder `PC-000785/README.md` Sync Instructions (for publisher)

> **Action checklist before commenting `/recheck` on Issue `#11602`:**
> 1. **Overwrite `PC-000785/README.md`** in `TianyuCodings/physics-commons-solutions` with the full revised `submission/SOLUTION.md` (or with the concise pointer README in §5 below) so no stale Round-0 text remains anywhere in the pinned folder.
> 2. **Re-run `python3 -I submission/verify.py > verify_output.txt`** and commit `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, `verify_output.txt`, and the synced `PC-000785/README.md`.
> 3. **Update `### Materials` in Issue `#11602`** to the new pinned commit URL (`https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-000785`).
> 4. **Update the Issue `#11602` body** using the exact drop-in replacements below (every section is verified strictly below GitHub's truncation caps so zero mid-word truncation occurs).

### 1. Verified Issue Title (keep unchanged)
```text
[PC-785] Solution: Bulk refoldability does not identify thermodynamic global minimality of native states: four-regime kinetic identifiability analysis
```

### 2. Verbatim Drop-In for `### Which open part does this address?` (1,480 chars `< 1,500`)
```markdown
Physics Commons **PC-000785** (Levinthal 1968, 1969; Anfinsen 1973; Govindarajan & Goldstein 1998) asks for the fraction of naturally occurring foldable protein native states occupying the global intramolecular free-energy minimum versus kinetically trapped metastable basins across proteome classes.

Although 2021–2026 LiP-MS studies (To et al. 2021, 2022, 2023; Tarbox et al. 2025; Yadav et al. 2026; Xia et al. 2026; Ren, Wu & Fried 2026) showed pervasive bulk non-refoldability ($33\text{–}40\%$ spontaneously in *E. coli*; $13.36\%$ chaperone-nonrefolders), converting refoldability into thermodynamic global-minimality prevalences remained open because bulk assays conflate aggregation, Regime II traps, Regime III dark metastability, and transient ($x_{6a}$) or persistent ($x_{6b}$) chaperone-rescued Regime IVb states. We provide: (i) identifiability theorems covering refolding, two-state kinetics, proteolysis, and apyrase assays; (ii) a rate-free bound $f_{\text{IVa}}\;(G_N \ge G_U) \le 20.99\%$ (95% CI upper $24.01\%$) from To et al.'s (2022) 5-min DnaK cohort under explicit Conditions (C1)–(C4)—pure/full unfolding to $U$, 5-min NESS/$k_{M_j N}=0$ bridge on $0 \le G_N - G_U \le 0.41\text{ kcal/mol}$ (automatic above $+0.41\text{ kcal/mol}$), and LiP-MS refoldable-call ($<2$ peptides $>2$-fold) $\implies P_N > 1/2$; (iii) Regime IVa/III length horizons across natural stabilities; (iv) tight 12-compartment LP intervals; and (v) a minimal four-stage protocol.
```

### 3. Verbatim Drop-In for `### Earlier submissions this builds on` (2,398 chars `< 2,494`)
```markdown
**Earlier Physics Commons Submissions:**
Only **Issue `#11602`** (earlier versions of this work) addresses PC-785. Relative to Round 0/1, this revision: (i) proves **Theorem 1.2(b)** ($P_{U \to N}(t) \le e^{\beta\Delta_N} P_{N \to U}(t) \le e^{\beta\Delta_N}$ for all $t \ge 0$, all $n$, arbitrary $k_{M_j N} \ge 0$, barring $P_{U \to N}(t) > 1/2$ unconditionally for $G_N > G_U + 0.41\text{ kcal/mol}$) while stating both **(C3)** (5-min NESS/$k_{M_j N}=0$ on $0 \le G_N - G_U \le 0.41\text{ kcal/mol}$) and **(C4)** (LiP-MS refoldable call $<2$ peptides $>2$-fold $\implies P_N > 1/2$) wherever $20.99\%$ is quoted; and (ii) syncs every section to our 12-compartment LP ($x_{6b}, x_{8b}$; $0.00\%$ *E. coli* floor removing RfaH per Zuber 2019; withdrawing $82.64\%/17.36\%$ and Class A $95\text{–}100\%$).

**Advances Over Published Literature:**
1. **Beyond Govindarajan & Goldstein (1998):** Replaces 16-residue 2D lattices with continuous physical landscapes calibrated to proteome-wide datasets, yielding nucleation horizons and tight LP bounds.
2. **Beyond LiP-MS Refolding Studies (To et al. 2021, 2022, 2023; Tarbox 2025; Yadav 2026; Xia 2026; Ren et al. 2026):** Those studies measure bulk refolding irreversibility ($33\text{–}40\%$ spontaneously in *E. coli*; $13.36\%$ chaperone-nonrefolders) and kinetic stability (PGK), not thermodynamic global minimality. Under revised Theorem 3, apyrase persistence alone (Tiers 1a/1b) gives **$f_{\text{II,sol}} \ge 0.00\%$** and $f_{\text{eq}}, f_{\text{meta}} \in [0\%, 100\%]$ because persistent chaperone-delivered traps ($x_{6b}$) survive apyrase; **$f_{\text{II,sol}} \ge 15.14\%$ holds only under Tier 1c when $x_{6b} = 0$ is also assumed**. Theorem 1.2 applied to To et al.'s (2022) 5-min DnaK cohort gives $f_{\text{IVa}}\;(G_N \ge G_U) \le 20.99\%$ (95% CI upper $24.01\%$) under explicit Conditions (C1)–(C4): pure/full unfolding to $U$, 5-min NESS/$k_{M_j N}=0$ bridge on $0 \le G_N - G_U \le 0.41\text{ kcal/mol}$, and LiP-MS refoldable-call ($<2$ peptides $>2$-fold) $\implies P_N > 1/2$.
3. **Beyond Goloubinoff et al. (2018), Garbuzynskiy et al. (2013), and Tsuboyama et al. (2023):** Proves an $n$-state pure-unfoldase dichotomy (including apyrase-resistant $x_{6b}$) and stability-coupled Regime III horizons showing natural Group 1 domains ($>4.75\text{ kcal/mol}$; 64-aa CI2 at $7.77\text{ kcal/mol}$) exceed the 24-h ceiling.
```

### 4. Verbatim Drop-In for `### Result` (3,494 chars `< 3,500`), `### Claim`, and `### Sources used` (`< 2,950` chars)

**`### Result`:**
```markdown
We separate **bulk refoldability** and **post-ATP persistence** from **intramolecular global minimality** ($G_N = \min_{\Omega_{\text{intra}}} G$):

1. **Identifiability, Pure-Unfoldase Bounds & Persistent Delivery (Thm 1):**
   On a finite $n$-state landscape $\{U,N,M_1,\dots,M_K\}$ ($G_U\equiv 0, G_N=-\Delta_N$) with passive detailed balance:
   - **Non-Identifiability (1.1):** Bulk refolding, two-state kinetics, proteolysis, and $(U,N)$ history independence are neither necessary nor sufficient for $G_N=G_{\min}$ (Regime II traps fail refolding; Regime III serpin-like states give $Y_{\text{spont}}(2\text{ h})>0.99$, $S_{\text{bio}}(2\text{ h})>0.99999$).
   - **Pure-Unfoldase NESS & All-Time Bounds (1.2):** Under pure ATP unfolding $k_{\text{ch},i}\ge 0$ on $i\to U$ ($i\ne U$) with arbitrary $k_{M_j N}\ge 0$: (a) at NESS, $P_N^{\text{NESS}}/P_U^{\text{NESS}}\le e^{\beta\Delta_N}\implies P_N^{\text{NESS}}\le e^{\beta\Delta_N}/(1+e^{\beta\Delta_N})$; (b) for all $t\ge 0$, exact first-passage asymmetry $P_{N\to U}(t)-e^{-\beta\Delta_N}P_{U\to N}(t)=\int_0^t P_{U\to U}(t-s)[e^{As}\mathbf{r}]_N\,ds\ge 0$ proves $P_{U\to N}(t)\le e^{\beta\Delta_N}$ unconditionally (barring $P_{U\to N}(t)>1/2$ for all $t\ge 0$ when $G_N>G_U+0.41$ kcal/mol), while $P_{U\to N}(t)\le e^{\beta\Delta_N}/(1+e^{\beta\Delta_N})$ holds for all $t\ge 0$ on passive or $k_{M_j N}=0$ networks. On To et al.'s (2022, Fig. 5E) 5-min *E. coli* cohort ($N=786$, $621/786=79.01\%$ DnaK+) under four explicit assumptions—**(C1)** pure unfoldase into $U$, **(C2)** full unfolding to $U$, **(C3)** 5-min NESS or $k_{M_j N}=0$ on $0\le G_N-G_U\le 0.41$ kcal/mol (automatic above $+0.41$ kcal/mol), and **(C4)** LiP-MS native-majority bridge ($<2$ peptides $>2$-fold $\implies P_N(5\text{ min})>1/2$) plus cohort representativeness—this gives **$f_{\text{IVa}}(G_N\ge G_U)\le 165/786=20.99\%$** (95% CI $[18.19\%,24.01\%]$).
   - **Persistent Delivery (1.3):** Selective $M$-unfolding creates apyrase-resistant Regime IVb traps ($x_{6b}$) when $\Delta_N\gtrsim 3.36$ kcal/mol (5 min$\to$24 h; e.g., $G_N=-10RT, G_M=-15RT$: $Y_{\text{chap}}(5\text{ min})=99.51\%$, $P_N^{\text{post-ATP}}(24\text{ h})=89.68\%$), needing two-sided annealing or $\Delta G$ assays to separate from $x_2$.

2. **Nucleation Horizons (Thm 2):**
   With $B_{\text{mid}}(L)\le 1.5 L^{2/3}$ ($\tau_0=10$ ns, $25^\circ$C): Regime IVa needs $L\ge 70.9/79.2/90.1/118.7$ aa ($10^3$ s/2 h/24 h/1.2 yr). Regime III 24-h ceilings (Tsuboyama's $4.75$ kcal/mol is an assay cutoff, not a ceiling; 64-aa CI2 has $7.77$ kcal/mol, $\tau_{\max}=8.40\text{–}11.49$ d) are $52.7/66.9$ aa ($4.75$), $34.8/54.1$ aa (CI2), and $14.9/34.7$ aa ($11.85$ kcal/mol), barring any $f_{\text{eq}}^{(A)}\approx 95\text{–}100\%$ floor on $L\le 70$ aa.

3. **12-Compartment LP (Thm 3):**
   With *E. coli* floor $=0\%$ (RfaH removed, Zuber 2019; 0 serpins; PGK kinetic-only, Xia 2026) and $x_{6b},x_{8b}$ included: **Tier 0** & **Tier 1a** (apyrase only) give $f_{\text{IVa}}\le 20.99\%$ (CI $\le 24.01\%$, C1–C4), $f_{\text{IV}}\le 40\%$, $f_{\text{II,sol}}\in[0\%,26.64\%]$, $f_{\text{eq}},f_{\text{meta}}\in[0\%,100\%]$; **Tier 1b** (apyrase + no GroEL IVa trap) gives $f_{\text{IVa}}\le 13.36\%$, $f_{\text{II,sol}},f_{\text{eq}}\ge 0\%$; only **Tier 1c** ($x_{6b}=0$ also assumed) gives $f_{\text{II,sol}},f_{\text{eq}}\ge 15.14\%$, $f_{\text{IV}}\le 13.36\%$. Withdrawn: $82.64\%/17.36\%$ (hypothetical $f_{\text{III}}\le 4\%$ alone gives $f_{\text{eq}}\ge 56.00\%$).
```

**`### Claim`:** `partial result`

**`### Sources used` (compact complete index — 2,436 chars `< 3,000`; full titled bibliography in `submission/SOLUTION.md`):**
```markdown
Full titled bibliography in `submission/SOLUTION.md` (§Sources). All 35 verified primary sources:
1. Levinthal (1968) *J. Chim. Phys.* 65:44–45, doi:10.1051/jcp/1968650044
2. Levinthal (1969) *Univ. Ill. Bull.* 67(41):22–24 (Gatech PDF)
3. Anfinsen (1973) *Science* 181:223–230, doi:10.1126/science.181.4096.223
4. Finkelstein & Badretdinov (1997) *Fold. Des.* 2:115–121, doi:10.1016/S1359-0278(97)00016-3
5. Govindarajan & Goldstein (1998) *PNAS* 95:5545–5549, PMC20414
6. Sohl et al. (1998) *Nature* 395:817–819, doi:10.1038/27470
7. Jaswal et al. (2002) *Nature* 415:343–346, doi:10.1038/415343a
8. Bryan (2002) *Chem. Rev.* 102:4805–4816, doi:10.1021/cr010190b
9. Irving et al. (2002) *Mol. Biol. Evol.* 19:1881–1890, doi:10.1093/oxfordjournals.molbev.a004012
10. Maxwell et al. (2005) *Protein Sci.* 14:602–616, PMC2279278
11. Ekman et al. (2005) *J. Mol. Biol.* 348:231–243, doi:10.1016/j.jmb.2005.02.007
12. Law et al. (2006) *Genome Biol.* 7:216, PMC1779521
13. Xia et al. (2007) *PNAS* 104:17329–17334, doi:10.1073/pnas.0705417104
14. Ghosh & Dill (2009) *PNAS* 106:10649–10654, PMC2705543
15. Milo et al. (2010) *NAR* 38:D750–D753 (BNID 100059/107871/109527), PMC2808940
16. Ingolia et al. (2011) *Cell* 147:789–802, PMC3225288
17. Tsutsui et al. (2012) *PNAS* 109:4467–4472, PMC3311335
18. Burmann et al. (2012) *Cell* 150:291–303, PMC3430373
19. Garbuzynskiy et al. (2013) *PNAS* 110:147–150, PMC3538272
20. Goloubinoff et al. (2018) *Nat. Chem. Biol.* 14:388–395, doi:10.1038/s41589-018-0013-8
21. Giri Rao & Gosavi (2018) *PNAS* 115:1998–2003, PMC5834667
22. Porter & Looger (2018) *PNAS* 115:5968–5973, PMC6003340
23. Zuber et al. (2019) *Nat. Commun.* 10:702, PMC6370827
24. To et al. (2021) *JACS* 143:11435–11448, PMC8650709
25. Nissley et al. (2022) *Nat. Commun.* 13:3081, PMC9163053
26. To et al. (2022) *PNAS* 119:e2210536119, PMC9860312
27. Tsuboyama et al. (2023) *Nature* 620:434–444, PMC10412457
28. To et al. (2023) *bioRxiv*, doi:10.1101/2023.06.25.546465
29. Rana et al. (2024) *J. Mol. Biol.* 436:168459, doi:10.1016/j.jmb.2024.168459
30. Jiang et al. (2025) *Sci. Adv.* 11:eads7379, PMC11908495
31. Tarbox et al. (2025) *Sci. Adv.* 11:eadt3778, PMC12248298
32. Yadav et al. (2026) *Mol. Syst. Biol.* 22:9, PMC12759075
33. Xia et al. (2026) *JACS* 148:4645–4659, PMC13263995
34. Ren, Wu & Fried (2026) *Acc. Chem. Res.* 59:4224–4239, doi:10.1021/acs.accounts.6c00820
35. Physics Commons Issue #11602 (2026)
```

### 5. Replacement for Pinned `PC-000785/README.md` in `TianyuCodings/physics-commons-solutions`
Either **(recommended)** overwrite `PC-000785/README.md` directly with the full contents of `submission/SOLUTION.md` (followed by `## Reproduce` and `## Provenance`), **or** replace `PC-000785/README.md` with the synced pointer block below so zero Round-0 text remains in the pinned folder:

```markdown
# PC-785: Prevalence of equilibrium versus metastable native protein states

The current, authoritative write-up (Revision Round 2) is in [`submission/SOLUTION.md`](submission/SOLUTION.md), with point-by-point revision notes in [`submission/CHANGES.md`](submission/CHANGES.md) and full numerical verification in [`submission/verify.py`](submission/verify.py) (output in [`verify_output.txt`](verify_output.txt)).

## Summary of Current Revision (Round 2)
- **Theorem 1 (Identifiability, Pure-Unfoldase NESS & All-Time Bounds, Persistent Chaperone Delivery):** Proves exact all-time first-passage asymmetry $P_{U \to N}(t) \le e^{\beta\Delta_N} P_{N \to U}(t) \le e^{\beta\Delta_N}$ for arbitrary $n$-state pure-unfoldase networks with $k_{M_j N} \ge 0$ (ruling out $P_{U \to N}(t) > 1/2$ unconditionally for $G_N > G_U + 0.41\text{ kcal/mol}$), and derives $f_{\text{IVa}}\;(G_N \ge G_U) \le 165/786 = 20.99\%$ (95% CI $[18.19\%, 24.01\%]$) on To et al.'s (2022) 5-min DnaK cohort under explicit Conditions (C1)–(C4) (pure/full unfolding to $U$, 5-min NESS/$k_{M_j N}=0$ bridge on $0 \le G_N - G_U \le 0.41\text{ kcal/mol}$, and LiP-MS refoldable-call $<2$ peptides $>2$-fold $\implies P_N(5\text{ min}) > 1/2$). Demonstrates apyrase-resistant persistent chaperone-delivered metastability ($x_{6b}$).
- **Theorem 2 (Nucleation Horizons):** Stability-independent Regime IVa horizons ($70.9/79.2/90.1/118.7\text{ aa}$) and stability-coupled Regime III horizons across realistic natural single-domain stabilities ($4.75\text{ kcal/mol}$ is Tsuboyama et al.'s Group 0/1 assay cutoff, not a ceiling; 64-aa CI2 at $7.77\text{ kcal/mol}$ lies above the 24-h horizon; no broad $f_{\text{eq}}^{(A)} \approx 95\text{–}100\%$ claim is made).
- **Theorem 3 (12-Compartment LP):** Incorporates $x_{6b}, x_{8b}$ and sets the verified *E. coli* lower floor to $0.00\%$ (RfaH removed per Zuber et al. 2019; 0 serpins; PGK kinetic-only per Xia et al. 2026). Under apyrase persistence alone (Tiers 1a/1b), $f_{\text{II,sol}}, f_{\text{eq}} \ge 0.00\%$ and $f_{\text{IV}} \le 40.00\%$; $f_{\text{II,sol}} \ge 15.14\%$ holds only under Tier 1c when $x_{6b} = 0$ is also assumed. Earlier $82.64\%/17.36\%$ empirical bounds are withdrawn.

## Reproduce
`python3 -I submission/verify.py` (standard library, numpy, scipy; no network).
```

---

## Continuity Log: Round-1 Revisions Retained in Full
- **12-compartment LP & Theorem 1.3 ($x_{6b}, x_{8b}$):** Retains the full constructive realization at $G_U=0, G_N=-10\,RT, G_M=-15\,RT$ ($Y_{\text{chap}}(5\text{ min})=99.51\%$, $P_N^{\text{post-ATP}}(24\text{ h})=89.68\%$, $\tau_{\text{decay}}=228.7\text{ h}$, $-7\,RT$ annealing collapse to $P_M = 99.32\%$), Tiers 0/1a/1b/1c, and hypothetical Scenarios S1 ($f_{\text{eq}} \ge 56.00\%$) and S2 ($f_{\text{eq}} \ge 82.64\%$).
- **Withdrawal of $82.64\%/17.36\%$ headline bounds & removal of RfaH floor:** Retains $0.00\%$ *E. coli* floor (Zuber et al. 2019; Irving et al. 2002; Xia et al. 2026) and Porter & Looger (2018) withdrawal.
- **Correction of Tsuboyama et al. (2023) $4.75\text{ kcal/mol}$ cutoff & withdrawal of Class A $95\text{–}100\%$:** Retains all revised Regime III horizons across $3.00\text{–}15.00\text{ kcal/mol}$, CI2 ($7.77\text{ kcal/mol}$, $\tau_{\max}=8.40\text{–}11.49\text{ d}$), ubiquitin ($8.17\text{ kcal/mol}$), Garbuzynskiy max ($11.85\text{ kcal/mol}$), and barrierless thresholds ($14.60/15.77/17.24\text{ kcal/mol}$).
