# Summary of Revisions for PC-000085 (GitHub Issue #11484 — Revision Round 2)

This Revision Round 2 submission directly addresses all three reviewer requests posted on Physics Commons issue `#11484` (`pc-intake:revision-2`), based on direct verbatim verification of `arXiv:2601.03820` (`FFP-Nayakshin.tex`, Secs. 4.2, 4.3, 6.2, 6.3, Table 1, and Figs. 7a–c), `arXiv:2606.09979`, `arXiv:2303.05522`, `arXiv:1012.5915`, all 34 cited arXiv papers (with exact arXiv API record titles verified), GitHub issue `#11484`, and `TianyuCodings/physics-commons-solutions/main/PC-000085/README.md`.

---

## Reviewer Point 1: Issue & Repository Sync (Title, "Earlier submissions this builds on", `README.md`)

**Reviewer request:** The issue's section `"Earlier submissions this builds on"` still states earlier claims that the revised write-up drops (aperture matching `"reverses both conclusions"`, `3.1-6.5%` KS power, the two-orders-of-magnitude exclusion against `36` PMOs, and the `F_ej >= 0.82-0.95` bound-survivor threshold); make it, and the title's comparison with `36` PMOs rather than the `9` H-type objects, consistent with the revised write-up.

### Specific Changes Made
1. **Audited GitHub issue `#11484` and top-level `PC-000085/README.md`:** Confirmed that issue `#11484`'s Title, `### Which open part does this address?`, `### Earlier submissions this builds on`, and the top-level repository `PC-000085/README.md` still contained stale Round-0 text (`0.06-0.44 vs 36 observed PMOs`, `"reverses both conclusions simultaneously"`, `3.1%–6.5% KS power`, `"two orders of magnitude"`, `F_ej >= 0.82–0.95`, `multi-channel mass-range decomposition`, `Poleski+21 1.4/star`, `0.35/star`, `f_star`), and that `### Which open part`, `### Earlier submissions`, and `### Result` were also truncated mid-sentence on the issue.
2. **Shortened `SOLUTION.md` summary sections below GitHub truncation limits:**
   - `## Which open part`: `1187` chars (`<1200` chars).
   - `## Result`: `3265` chars (`<3300` chars).
   - `## Comparison with known results`: `2312` chars (`<2350` chars).
3. **Aligned Title, `SOLUTION.md`, `README.md`, and drop-in sync blocks 100%:** Every reference to the flyby yield now compares explicitly against `arXiv:2606.09979`'s target **`9` H-type objects** (`0.036–0.444` FFPs, a `20x–252x` deficit reinforcing their overarching conclusion against flyby-ejected H-types), reports matched Cycle 3 KS2 power (`24.1%–48.0%` at `N=9–11`, `64.1%–92.4%` at `N=30–36`), and eliminates all dropped Round-0 claims (`reverses both conclusions`, `3.1–6.5%`, `0.06–0.44 vs 36 PMOs`, `F_ej >= 0.82–0.95`, `f_star`).
4. **Verified all 34 arXiv record titles verbatim** against the arXiv API (`## Sources` in `SOLUTION.md`), resolving all four automated arXiv title flags noted on issue `#11484` (`2308.01335`, `2409.04624`, `2507.11786`, `2610.22246`) and minor title/author variations across the remaining references.
5. **Provided complete, truncation-safe drop-in replacement text** for issue `#11484` and repository `README.md` in `## Required GitHub Issue & Repository Sync` below.

---

## Reviewer Point 2: Withdrawal of Claim That $q_{\rm crit,shear} = \sqrt{12}\,N_{\rm mig}^{-3/2}$ Reproduces FARGO-ADSG's $32$–$64\,M_{\rm J}$ Transition

**Reviewer request:** Withdraw or re-derive the statement that $q_{\rm crit,shear} = \sqrt{12}\,N_{\rm mig}^{-3/2}$ reproduces the `FARGO-ADSG` ejection transition at $32$–$64\,M_{\rm J}$: Sec. 6.3 of `arXiv:2601.03820` reports ejections once the secondary exceeds $4\,M_{\rm J}$, and $32$–$64\,M_{\rm J}$ refers only to ejection of the outermost ($140$–$200\,\text{au}$) planets, while the formula gives $\sim 310, 110, 39\,M_{\rm J}$ at $N_{\rm mig} = 5, 10, 20$.

### Specific Changes Made
1. **Verified `arXiv:2601.03820` Sec. 6.3 (`FFP-Nayakshin.tex`, lines 604–644) and Figs. 7a–c verbatim:**
   - Confirmed line 640: *"We observe that planet ejections occur only when the secondary mass exceeds $4\,M_{\rm J}$"* (`0%` at $0.5$–$2\,M_{\rm J}$, onset at $4\,M_{\rm J}$, $8\,M_{\rm J}$ ejecting $>50\%$ of inner $a_0\le 10\,\text{au}$ planets and $\sim 13\%$ of $15$–$75\,\text{au}$, $16\,M_{\rm J}$ ejecting $>40\%$ of both).
   - Confirmed line 642: $32$–$64\,M_{\rm J}$ refers specifically to the **outermost ($140$–$200\,\text{au}$) planets** (P1 and P2, exceeding $50\%$ at $64\,M_{\rm J}$), while $32$–$64\,M_{\rm J}$ companions stall too far out to eject inner $6$–$10\,\text{au}$ planets (`0%`).
2. **Withdrew the false match claim everywhere (`SOLUTION.md`, `README.md`, `verify.py`, issue sync text):**
   - **Old:** *"yielding $q_{\rm crit,shear}=\sqrt{12}\,N_{\rm mig}^{-3/2}$ ($0.310, 0.110, 0.039$ at $N_{\rm mig}=5,10,20$), matching `arXiv:2601.03820`'s own `FARGO-ADSG` transition ($32$–$64\,M_{\rm Jup}$)."*
   - **New:** Retained the exact $(2\pi)^2 = 39.48\times$ algebra audit of Sec. 4.2 line 370 and the single-pass circular-shear scaling $q_{\rm crit,shear} = \sqrt{12}\,N_{\rm mig}^{-3/2}$, now reporting its exact masses for $M_* = 1\,M_\odot$ ($1047.56\,M_{\rm Jup}$): **$324.6, 114.8, 40.6\,M_{\rm Jup}$** ($\approx 310, 110, 39\,M_{\rm Jup}$ at $10^3\,M_{\rm J}/M_\odot$) at $N_{\rm mig} = 5, 10, 20$, and **explicitly stating that it does *not* reproduce Sec. 6.3's fixed-mass `FARGO-ADSG` transition** (onset $>4\,M_{\rm Jup}$; $32$–$64\,M_{\rm Jup}$ only for $140$–$200\,\text{au}$).
3. **Added the physical stalling-residence and Hill-radius analysis (`SOLUTION.md` Sec. 2.1, `verify.py` Sec. `B1`):** Showed from Fig. 7a (`sec_motion.png`) why single-pass $N_{\rm mig}=5$–$10$ fails for stalled companions: $4$–$8\,M_{\rm Jup}$ secondaries plunge through $15$–$75\,\text{au}$ in $2$–$3\,\text{kyr}$ (ejecting only $0\%$–$13\%$) and then stall near $3.5\,\text{au}$ for $\sim 10\,\text{kyr}$ ($\sim 1500$ orbits), while $16\,M_{\rm Jup}$ stalls at $\sim 15\,\text{au}$ for $\sim 7\,\text{kyr}$ ($\sim 120$ orbits; at $N_{\rm eff}=50$–$150$, $q_{\rm crit,shear}$ drops to $10.3$–$2.0\,M_{\rm Jup}$), and $64\,M_{\rm Jup}$ stalls near $70\,\text{au}$ ($R_{\rm H}=19.1\,\text{au}$, $a_s+3.5\,R_{\rm H}=136.9\,\text{au}$) where its exterior instability zone reaches $140$–$200\,\text{au}$.

---

## Reviewer Point 3: Withdrawal of Table-1 Inner-Survivor Overproduction Conclusion & Exact Binomial Uncertainty

**Reviewer request:** The inner-survivor prediction (`5.17` or `1.82` per star) takes its `2/7` ratio from `2` of `9` test planets in the single illustrative run of Table 1, whose radii and masses the paper calls `"rather arbitrary"`, and omits binomial small-sample uncertainty (the exact 95% range for `2/9` is `~3–60%`, allowing values below the `1.1/star` reference); withdraw the overproduction conclusion or present it strictly as an illustration of that one run with full uncertainty.

### Specific Changes Made
1. **Verified `arXiv:2601.03820` Sec. 6.2 & Table 1 verbatim (`FFP-Nayakshin.tex`, lines 494–531):** Directly quoted line 530 (*"both radial locations and masses of the planets are chosen rather arbitrary"*) and line 494 (*"just one simulation exemplifying this 'typical' outcome"*).
2. **Withdrew the Table-1 overproduction conclusion everywhere (`SOLUTION.md`, `README.md`, `verify.py`, issue sync text):**
   - **Old:** Quoted `5.17 [1.98, 15.42]/star` ($0.33$–$30\,M_\oplus$) and `1.82 [0.74, 3.43]/star` ($1$–$30\,M_\oplus$) propagating only Sumi+23's 68% interval and concluding Table 1 exceeds Suzuki+16's `1.1/star` and MK21's `0.296/star`.
   - **New (`verify.py` Sec. `B5`, `SOLUTION.md` Sec. 2.3):** Separated our general conditional population-level target limits on $f_{\rm ret,in}/F_{\mu\rm FFP}$ ($\le 0.061 / 0.173$ vs. $1.1\,\text{star}^{-1}$, $\le 0.199 / 0.565$ vs. $3.6\,\text{star}^{-1}$, $\le 0.016 / 0.046$ vs. $0.296\,\text{star}^{-1}$) from the **single-run Table 1 illustration**, adding exact small-sample uncertainty for `k=2` of `n=9`:
     - Exact Clopper–Pearson 95% CI on $f_{\rm ret,in}$ (`2/9`): **`[2.81%, 60.01%]`** $\implies r = f_{\rm ret,in}/(1-f_{\rm ret,in}) = 0.286$, exact 95% CP **`[0.0290, 1.5006]`**.
     - Propagated at Sumi+23 medians (binomial 95% CP alone): **`[0.52, 27.13]/star`** (point `5.17`, $0.33$–$30\,M_\oplus$) and **`[0.18, 9.57]/star`** (point `1.82`, $1$–$30\,M_\oplus$) — extending well below `1.1/star` (and below `0.296/star` for $1$–$30\,M_\oplus$).
     - Joint Monte Carlo propagation (Jeffreys $\mathrm{Beta}(2.5, 7.5)$ × Sumi+23 $10^5$-draw posterior): median `5.45`, 68% `[1.46, 19.83]`, 95% **`[0.36, 81.95]/star`** ($P(<1.1)=11.5\%$, $P(<3.6)=37.3\%$) for $0.33$–$30\,M_\oplus$; median `1.78`, 68% `[0.54, 4.99]`, 95% **`[0.15, 13.35]/star`** ($P(<1.1)=33.5\%$, $P(<3.6)=74.9\%$, $P(<0.296)=7.4\%$) for $1$–$30\,M_\oplus$ (uniform $\mathrm{Beta}(3,8)$ cross-check: 95% `[0.47, 89.93]` and `[0.19, 14.48]/star`).
   - Explicitly stated that **Table 1 cannot establish inner-survivor overproduction** and that testing these conditional population targets requires full population syntheses over physically motivated initial architectures.

---

## Required GitHub Issue & Repository Sync

To bring GitHub issue `#11484` and the materials repository into 100% alignment with this Revision Round 2 submission (with zero stale Round-0/Round-1 text and zero truncation), apply the following exact drop-in replacements:

### 1. Repository Sync (`TianyuCodings/physics-commons-solutions`)
- **Replace the top-level `PC-000085/README.md`** verbatim with `submission/README.md` (the current top-level `README.md` still contains withdrawn Round-0 claims).
- Sync `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, `submission/README.md`, `submission/ic348.txt`, and `submission/pc85_audit_data.json`.

### 2. Issue `#11484` Title (Drop-In Replacement)
```text
[PC-85] Solution: IC 348 spatial-test audit (Sigma10 biased low 16.9%), Cycle 3 flyby yield 0.036-0.444 vs 9 H-type objects, and GI binary/IMF constraints
```

### 3. Issue `#11484` Section `### Which open part does this address?` (Drop-In Replacement — 1187 chars, `<1200` safe)
```markdown
Physics Commons **PC-85 (`PC-000085`)** (`arXiv:1012.5915`; restated open `arXiv:2303.05522`, `arXiv:2606.09979`, `arXiv:2610.22246`; GI-binary model `arXiv:2601.03820`) asks how young brown dwarfs and free-floating planetary-mass objects divide between direct collapse and circumstellar disk ejection. We resolve three defects in the 2023–2026 literature:

1. **IC 348 & NGC 1333 spatial/flyby tests (`arXiv:2606.09979`, `arXiv:2308.01335`):** Auditing projections, sample omissions, matched JWST Cycle 3 power, empirical halo limits, and IMF-weighted flyby yields vs. IC 348's `9` H-types.
2. **GI binary ejection analytics & budgets (`arXiv:2601.03820`):** Auditing Sec. 4.2 vs. Sec. 6.3, Class 0/I dust-conversion demands, and conditional inner bound-survivor accounting.
3. **Substellar IMF & multiplicity (`arXiv:2408.12639`, `arXiv:2506.08969`, `arXiv:2506.14380`, `arXiv:2507.11786`):** Reconciling NGC 1333 with IC 348, isolating Chabrier system-IMF bias, and computing exact 95% multiplicity bounds and ionization times.

Direct channel-fraction measurements ($1$–$13\,M_{\rm Jup}$), wide-orbit lens fractions, the opacity floor, and GI-binary population syntheses remain open.
```

### 4. Issue `#11484` Section `### Earlier submissions this builds on` (Drop-In Replacement — 2319 chars, `<2350` safe)
```markdown
None.

- **Prior Physics Commons submissions:** Confirmed **0 earlier accepted submissions** for `PC-85` (`PC-000085`) via GitHub issue search (`#11484` is this submission under revision).
- **Versus Parker & Alves de Oliveira (`arXiv:2606.09979`, `arXiv:2308.01335`):** We identify four defects in `arXiv:2606.09979` (omitted $\cos\delta_0$ at $315\,\text{pc}$ biasing $\Sigma_{10}$ low by $16.9\%$, two omitted core H-types, double-counted binary `LRL 11043/11044`, Appendix A mass typo) and a $29.2\times$ aperture mismatch vs. JWST Cycle 3 NIRCam. Matched Cycle 3 KS2 power is $24.1\%$–$48.0\%$ ($39.0\%$–$68.1\%$ MW1) at $N=9$–$11$ ($\Lambda_{\rm MSR}<0.5$: $0.0\%$), so `H10d` cannot reject a dispersed halo ($p=0.140$–$0.346$), whereas all $36$ PMOs reach $74.3\%$–$98.2\%$ power and reject a 100% dispersed halo ($p=1.74\times 10^{-4}$–$9.25\times 10^{-3}$; 95% UL $f_{\rm disp}<0.66$–$0.91$). Calibrating all 10 runs ($f_{\rm FOV}=0.192$–$0.370$) and IMF-weighted giant-planet rates ($f_{\rm gp}=0.037$–$0.080$) gives $0.036$–$0.444$ $5\,\text{au}$ FFPs in Cycle 3 ($20\times$–$252\times$ below the **`9` H-type objects**), overturning their intermediate abundance-match claim while reinforcing their conclusion against flyby-ejected H-types.
- **Versus Nayakshin et al. (`arXiv:2601.03820`):** We fix the $(2\pi)^2=39.48\times$ error in Sec. 4.2 line 370 and show single-pass $q_{\rm crit,shear}=\sqrt{12}\,N_{\rm mig}^{-3/2}$ ($325, 115, 41\,M_{\rm Jup}$ at $N_{\rm mig}=5,10,20$) does *not* reproduce Sec. 6.3's `FARGO-ADSG` transition (onset $>4\,M_{\rm Jup}$; $32$–$64\,M_{\rm Jup}$ only for $140$–$200\,\text{au}$). We derive $f_{\rm bin}(<200\,\text{au})=0.247$, top-quartile Class 0 $\epsilon_{\rm solid}=32.8\%$–$60.5\%$, and general conditional targets on $f_{\rm ret,in}/F_{\mu\rm FFP}$ (Table 1's arbitrary `2/9` run has 95% CP $2.8\%$–$60.0\%$ and places no upper bound on GI-binary viability).
- **Versus `arXiv:2503.11597`, `arXiv:2303.05522`, `arXiv:2408.12639`, `arXiv:2506.14380`:** We add IC 348 MLE slopes ($\alpha_3=-0.168$/$-0.353$), reconcile NGC 1333 ($P(0)=23.0\%$–$51.3\%$), isolate Chabrier system-IMF bias ($M_{\rm cross}=5.12$ vs. $0.57$–$1.45\,M_{\rm Jup}$, strictly empirical), clarify Upper Sco's 95% CP bound ($4.51\%$), and unify ionization survival for six wide PMO binaries.
```

### 5. Issue `#11484` Section `### Result` (Drop-In Replacement — 3265 chars, `<3300` safe)
```markdown
We audit three pillars on young brown dwarf (BD) and free-floating planetary-mass object (PMO) origins across $0.33\,M_\oplus$–$75\,M_{\rm Jup}$ (`arXiv:2606.09979`, `arXiv:2308.01335`, `arXiv:2601.03820`, `arXiv:2506.14380`):

1. **IC 348 (`arXiv:2606.09979`) & NGC 1333 (`arXiv:2308.01335`) spatial/flyby audit:**
   - All 495 points in `arXiv:2606.09979` match `ic348.txt` without $\cos\delta_0=0.8466$ at 315 pc (ratio 1.00002, $\sigma=0.00016$ dex), biasing $\Sigma_{10}$ low by 16.9% (true median at 313 pc: 110.90 vs. 95 $\mathrm{pc}^{-2}$); they also omitted two core H-types (`LRL 11001`/`11003`), double-counted `LRL 11043/11044` ($\Lambda_{\rm MSR}$ $1.477\to 1.601$), and misprinted max H-type mass ($9.3\times 10^{-2}$ vs. $1.24\times 10^{-2}\,M_\odot$).
   - Calibrating `arXiv:2506.08969` gives a $2.686\,\mathrm{pc}^2$ Cycle 3 field ($29.2\times$ smaller than $r<5$ pc; 376/495 members, 11/11 H-types; `H10d` $\Lambda_{\rm MSR}=0.984$). BDs (43) and PMOs (36) match ($p=0.908$) with $2\times$ glare depletion inside $r<0.25$ pc of `LRL 1` ($p=0.0058$). Matched KS2 power is 24.1%–48.0% (39.0%–68.1% MW1) at $N=9$–11 and 64.1%–92.4% at $N=30$–36 ($\Lambda_{\rm MSR}<0.5$: 0.0%). `H10d` cannot reject a dispersed halo ($p=0.140$–0.346), while all 36 PMOs do ($p=1.74\times 10^{-4}$–$9.25\times 10^{-3}$; 95% UL $f_{\rm disp}<0.66$–0.91).
   - Ten-run FOV calibration (0.192–0.370) and IMF-weighted giant-planet rates (0.037–0.080) give **0.036–0.444** 5 au FFPs in Cycle 3 ($20\times$–$252\times$ below the **9 H-types**; 0.01–0.60 at 30 au), overturning their abundance-match claim while reinforcing their conclusion against flyby-ejected H-types.

2. **GI binary ejection (`arXiv:2601.03820`):**
   - Omitting $2\pi$ in line 370 inflates laminar Eq. (10) by $(2\pi)^2=39.48\times$. Single-pass shear scaling $q_{\rm crit,shear}=\sqrt{12}\,N_{\rm mig}^{-3/2}$ (325, 115, 41 $M_{\rm Jup}$ at $N_{\rm mig}=5,10,20$ for $1\,M_\odot$) does *not* match Sec. 6.3's `FARGO-ADSG` transition (onset $>4\,M_{\rm Jup}$; 32–64 $M_{\rm Jup}$ only for 140–200 au), which reflects gap-stalling residence time.
   - IMF-weighted $f_{\rm bin}(<200\text{ au})=0.247$ requires $260.0\,M_\oplus$/binary at $F_{\rm ej}=0.50$ ($\epsilon_{\rm solid}=32.8\%$–60.5% even in top-quartile Class 0 discs). Integrating `arXiv:1912.01699` gives binary budgets 0.206 ($<0.8$ au) and 0.296/star ($<12$ au), setting conditional targets $f_{\rm ret,in}/F_{\mu\rm FFP}\le 0.061$–0.173 (vs. 1.1/star). Table 1's arbitrary 2/9 run (95% CP 2.8%–60.0%) illustrates 0.52–27.13 (0.33–30 $M_\oplus$) or 0.18–9.57/star (1–30 $M_\oplus$), spanning below 1.1/star and placing no upper bound on GI-binary viability.

3. **Substellar IMF & multiplicity (`arXiv:2506.08969`, `arXiv:2408.12639`, `arXiv:2506.14380`, `arXiv:2507.11786`):**
   - IC 348 MLE ($\alpha_3=-0.168$/$-0.353$) exceeds Chabrier's system IMF by $23.4\times$/$6.7\times$, shifting empirical $M_{\rm cross}$ from 0.57–1.45 to $5.12\,M_{\rm Jup}$ (baseline diagnostic, not a channel measurement). NGC 1333's null $<4\,M_{\rm Jup}$ has $P(0)=23.0\%$–51.3%. Upper Sco 0/80 is 1.22% (68% Jeffreys) vs. 4.51% (95% CP); six wide PMO binaries have $v_{\rm orb}=0.295$–0.667 km/s and $\tau_{\rm ion}=2.9$–458 Myr vs. 7.0–19.9 kyr in ONC.
```
