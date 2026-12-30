# Summary of Revisions for PC-000770 (Response to Issue #11593 Review — Round 2)

This document details how each of the three numbered reviewer requests on Physics Commons Issue #11593 (`revision-2`, 2026-12-29) has been addressed across `SOLUTION.md`, `verify.py`, and the synchronized GitHub Issue replacement text below. All reported numbers are reproduced by running `verify.py` from `/tmp` with `python3 -W error` (exit code `0`, zero warnings, runtime `37.5 s`).

---

## Reviewer Request 1: Synchronize Issue #11593 Text & Materials with Revisions

**Reviewer critique:**
> *Please update the issue text to match your revision: the "Earlier submissions this builds on" field still states a strict VLF bound of about 2\*dt/K = 0.43 d and says the March 2015 2D edges are consistent with Baker et al. (2016), both of which SOLUTION.md now corrects.*

**Exact changes made:**
1. **Audited `SOLUTION.md` end-to-end:** Confirmed zero leftover claims of a strict VLF bound $2\Delta t/K = 0.43\text{ d}$, zero claims that baseline March 2015 Full 2D matches Baker et al. (2016), and zero claims of a 20-month Baker-vs.-Ozeke "resolution".
2. **Made `SOLUTION.md` sections truncation-safe:** Tightened `## Which open part` to **`1,459` chars (`< 1,500`)** and `## Result` to **`3,493` chars (`< 3,500`)**, and removed `###` subheadings inside `## Sources` so automated GitHub Issue ingestion neither truncates mid-LaTeX nor splits `### Sources used` into spurious headings.
3. **Provided exact drop-in GitHub Issue & Materials replacement blocks below** (including an updated Issue Title removing `"Min-of-max Fokker-Planck law for the inner edge"` and `"VLF timescale bound"`, `< 1,500`-char `### Which open part does this address?`, `< 2,500`-char `### Earlier submissions this builds on`, `< 3,500`-char `### Result`, cleaned `### Sources used`, and `PC-000770/README.md` sync instructions).

---

## Reviewer Request 2: Withdraw the 20-Month Baker vs. Ozeke Timescale "Resolution" & Replace with an Honest Boundary-Forcing / Loss-Rate Sensitivity Audit

**Reviewer critique:**
> *Please withdraw or re-establish the 20-month "resolution" of the Baker versus Ozeke timescale question: with losses your run reaches L = 2.40 (Ozeke) and 2.52 (BA2000), inside the observed L of about 2.8, using a constant outer boundary and a running maximum, whereas Ozeke et al. (2018) explicitly included chorus and hiss lifetimes, drove the boundary with observed flux, found no penetration inside 2.8 and reported that the depth is not a strong function of the loss rates.*

**Exact changes made:**
1. **Withdrew the Round-1 "resolution" claim completely (`SOLUTION.md` Result §3, Which open part, Derivation §4, Verification Module 4b, Comparison §2; `verify.py` Module 4b):**
   - Explicitly withdrew the claim that our constant-boundary 20-month run "resolves" Baker (2014) vs. Ozeke (2018), removed the `"Multi-Storm Memory-Reset Theorem"` label, and retracted the mischaracterization that Ozeke et al. (2018) "implicitly relied" on empirical losses.
   - Directly credited Ozeke et al. (2018) (full text `PMC5945634` and Supplementary Information `41467_2018_4162_MOESM1_ESM.pdf` directly opened and read): they **explicitly included** empirical plasmaspheric hiss (Orlova et al. 2016) and chorus (Gu et al. 2012) lifetimes inside/outside Carpenter & Anderson (1992)'s $L_{pp}(Kp)$, **drove $L = 6$ with time-varying observed Van Allen Probes MagEIS/REPT flux**, found **no penetration inside $L \approx 2.8$** for both Ozeke (2014) and BA2000, and explicitly swept lifetimes across $\tau \times 4$ and $\tau / 4$ in Supplementary Fig. 2, concluding that penetration depth is **not a strong function of the assumed loss rates**.
2. **Fixed a numerical Crank-Nicolson boundary overshoot in `verify.py` Module 4b and added an episodic outer-boundary + $\tau$-sweep sensitivity audit:**
   - Diagnosed and fixed a numerical artifact in Round 1's `substeps=1` Crank-Nicolson 638-day run, where a boundary oscillation at $Kp = 7.67$ drove $\max f = 1.504$ at $L = 5.975$ (artificially shifting relative $10^{-4}$ edges from $2.34/2.47$ to $2.40/2.52$). Replaced Module 4b's integrator with an L-stable, discrete-maximum-principle-preserving Backward Euler solver (`run_1d_kp_be`, `substeps=4`, strictly verified $\max f \le 1.000000$).
   - Evaluated both **constant outer boundary $f_{\text{out}} \equiv 1$** and a **stylized episodic storm/decay outer boundary** (mean $0.233$: main-phase drop to $10^{-4}$ for $Kp \ge 4.7$, $2\text{--}3\text{ d}$ recovery pulse to $1.0$, $5\text{ d}$ quiet decay toward $10^{-3}$) across `Loss OFF`, `QL hiss (~240 d)`, and $\tau_{\text{emp}} \times 4 / \times 1 / \div 4$ for Ozeke, BA2000, and Liu 2016:
     - **Constant $f_{\text{out}} \equiv 1$ (running-max $10^{-4}$):** Loss OFF gives $1.66$ (Ozeke) / $1.95$ (BA2000) / $2.14$ (Liu); nominal empirical loss ($\tau \times 1$) gives **$2.34$ (Ozeke) / $2.47$ (BA2000)** (still inside $2.8$!) and $3.17$ (Liu); even $\tau / 4$ still reaches $2.71$ (Ozeke) / $2.65$ (BA2000). This demonstrates plainly that **constant-boundary losses alone do not reproduce the observed $L \approx 2.8$ barrier**.
     - **Episodic $f_{\text{out}}(t)$ (nominal $\tau \times 1$):** Running-max $10^{-4}$ retracts to $2.58$ (Ozeke) / $2.65$ (BA2000) / $3.30$ (Liu); running-max $10^{-3}$ sits at **$2.90 / 2.89 / 3.62$**; and 31-day snapshot median $10^{-4}$ edges (analogous to Ozeke et al. 2018 Fig. 2) sit at **$2.85$ (Ozeke) / $2.88$ (BA2000) / $3.39$ (Liu)**, while lossless diffusion ($\tau = \infty$) still creeps to $1.77 / 2.04$.
   - Explicitly scoped Module 4b as an unassimilated boundary-forcing and loss-rate sensitivity diagnostic rather than a data-driven reproduction or resolution of Ozeke et al. (2018).

---

## Reviewer Request 3: Make the Stated Regime Classifier 100% Identical to `verify.py`

**Reviewer critique:**
> *Please make the regime classifier you state agree with the one in verify.py: the code assigns Regime III only when the uncoupled edge is below L = 2.6, a threshold not given in SOLUTION.md, so your own table labels a case with chorus index 40 as Regime II although the text says a chorus index of at least 1 separates Regime III.*

**Exact changes made:**
1. **Explicitly stated the exact 4-branch classifier and operational threshold $L_{\text{bar}} \equiv 2.6$ verbatim in `SOLUTION.md` (Result §1, Derivation §5, Verification Module 7) and implemented it via `classify_uncoupled_regime` with named constant `L_BAR = 2.6` in `verify.py` (Module 7):**
   - Let $L_{\text{tl}} \equiv \max(L_{\text{diff}}, L_{\text{loss}})$, $L_{\text{chorus}} \equiv \max(L_{pp}, L_{\text{res}})$ if $\mathcal{C}_{\text{ch}} \ge 1$ else $\infty$, and $L_{\text{edge}}^{\text{uncoupled}} \equiv \min(L_{\text{tl}}, L_{\text{chorus}})$, with operational barrier-breach threshold **$L_{\text{bar}} \equiv 2.6$** (anchored to Baker et al. 2014, 2016's intact inner edge $L \approx 2.6\text{--}2.8$):
     - **Regime I (Intact, Diffusion-Limited):** $L_{\text{edge}}^{\text{uncoupled}} \ge 2.6$ and $L_{\text{diff}} > L_{\text{loss}}$ (leading-order $\mathrm{Da}_{\text{path}} < 1/2$).
     - **Regime II (Intact, Loss-Limited):** $L_{\text{edge}}^{\text{uncoupled}} \ge 2.6$ and $L_{\text{loss}} \ge L_{\text{diff}}$ (leading-order $\mathrm{Da}_{\text{path}} \gtrsim 1/2$).
     - **Regime IIIa (ULF-Diffusion Breach):** $L_{\text{edge}}^{\text{uncoupled}} < 2.6$ and $L_{\text{tl}} \le L_{\text{chorus}}$ (can occur even when $\mathcal{C}_{\text{ch}} < 1$, i.e. $L_{\text{chorus}} = \infty$).
     - **Regime IIIb (Chorus-Driven Breach):** $L_{\text{edge}}^{\text{uncoupled}} < 2.6$ and $L_{\text{chorus}} < L_{\text{tl}}$ (requiring simultaneously $\mathcal{C}_{\text{ch}} \ge 1$, $\max(L_{pp}, L_{\text{res}}) < 2.6$, and $L_{\text{chorus}} < L_{\text{tl}}$).
2. **Updated Module 7 table & assertions:**
   - Added explicit $\mathcal{C}_{\text{ch}}$ and $\mathrm{Da}_{\text{path}}$ columns directly to the Module 7 table in `SOLUTION.md` and added the `Superstorm (5.2 MeV, Kp=8.5, 2 d, dep=1x)` row ($\mathcal{C}_{\text{ch}} = 0.23 < 1 \implies$ `IIIa:ULF-Breach` for Ozeke vs. intact `I:Diff-Limited` for Liu 2016).
   - Explicitly explained the `Mod storm (0.5 MeV, Kp=5.5, 2 d)` row ($\mathcal{C}_{\text{ch}} = 40.06 \ge 1$): because $L_{pp} = 3.07 \ge L_{\text{bar}} = 2.6$, chorus acts only in the outer belt outside the un-eroded plasmapause, leaving $L_{\text{edge}}^{\text{uncoupled}} = 3.07/3.04 \ge 2.6$ intact in **Regime II** ($L_{\text{loss}} \ge L_{\text{diff}}$, $\mathrm{Da}_{\text{path}} = 1.44\text{--}1.45$).
   - Added programmatic assertions in `verify.py` verifying 1-to-1 agreement of every row across all three $D_{LL}$ models with the 4-branch specification.

---

## GitHub Issue & Materials Sync Instructions (for publisher)

Update **Issue #11593** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11593`) and the pinned materials repository (`PC-000770/`) using the exact verified drop-in blocks below before posting `/recheck`.

### 1. Updated Issue Title
```text
[PC-770] Solution: Analytical and 2D Fokker-Planck theory of the ultrarelativistic radiation belt inner cutoff: four-branch regime classifier, coupled two-step penetration law, and leading-order loss crossover
```

### 2. Replacement for `### Which open part does this address?` (`1,459` chars, `< 1,500`)
```markdown
PC-000770 asks what quantitative balance among finite-time ULF radial diffusion, plasmaspheric wave losses, and eroded-plasmapause chorus acceleration governs the position, steepness, and breakdown of Earth's ultrarelativistic outer-belt inner edge. Five quantitative gaps remained open:

1. **Closed-form laws & 2D coupling:** Ozeke et al. (2018) reproduced the $L \approx 2.8$ cutoff numerically in 1D without closed-form laws for $L_{\text{diff}}$, fixed-$\mu \to$ fixed-$E$ steepening, the diffusion-loss crossover, or inward diffusion from an interior chorus source.
2. **Boundary forcing, losses & dropouts:** How main-phase dropouts lock $Kp \sim 7.7\text{--}8.3$ barriers near $L \approx 2.8$, and how constant vs. episodic outer-boundary forcing interacts with multi-week losses over 20 months, remained unquantified.
3. **Chorus breakdown threshold & cutoff:** No criterion separated superstorms with bulk multi-MeV chorus acceleration inside $L \approx 2.8$ (May 2024; Miyoshi et al. 2026) from ordinary storms, nor derived $L_{\text{res}}$ and two-step inward diffusion.
4. **$Kp > 6$ ULF extrapolation:** Empirical $D_{LL}(Kp)$ fits ($Kp \le 5\text{--}6$) diverge at $Kp = 9$, leaving unquantified how ULF saturation shifts the 2D radial-vs.-chorus balance.
5. **Storm-time $Dst$ inflation:** Exact $L \leftrightarrow L^*$ expansion, betatron deceleration, and chorus resonance shifts at $Dst = -412\text{ nT}$ remained unquantified analytically.
```

### 3. Replacement for `### Earlier submissions this builds on` (`2,464` chars, `< 2,500`)
```markdown
**Prior Physics Commons submissions:** Only **Issue #11593** (`TianyuCodings`, 2026-12-28), the earlier version of this work (updated through Revision Round 2).

1. **Baker et al. (2014, 2016, 2019) & Foster et al. (2016):**
   - Analytical and 1D/radial-only results reproduce the $\gtrsim 4$-decade cliff over $0.5\,R_E$ near $L \approx 2.8$ ($4.3\text{--}6.9\text{ dec}/R_E$) without a VLF loss wall or multi-year electrostatic diffusion.
   - From Theorem 4 ($\mathrm{Da}_{\text{path}}|_{\Xi=K} = \sqrt{\mathrm{Da}_K/2}$), linear VLF scattering requires the leading-order crossover $\tau_{\text{crit}} \simeq 4\Delta t/K \approx 0.87\text{ d}$ at $5.2$ MeV ($\Delta t = 2\text{ d}$; exact PDE $\tau_{\text{eq}} = 0.677\text{ d}$)—an asymptotic estimate, not a strict bound, still $\sim 10^2\times$ faster than quasilinear VLF scattering of $>1$ MeV electrons.
   - **March 2015 discrepancy with Baker et al. (2016):** Baker et al. (2016) report a barrier from $L \approx 2.6$ ($<3$ MeV) to $L > 2.8$ ($>7.7$ MeV). Our radial-only run gives $2.76/2.73/2.75$ ($2.0/3.4/5.2$ MeV), while baseline statistical $Kp$-driven Full 2D gives $2.11/2.23/2.60$—a genuine $0.4\text{--}0.5\,R_E$ over-penetration discrepancy at $2.0\text{--}3.4$ MeV traced to statistical `Lpp_OBM` holding $L_{pp}=2.30$ + deep seeds ($L_{pp}\ge 3.0$, near Baker 2016's $3.1$, gives $2.54/2.62/2.69$).

2. **Ozeke et al. (2018), Claudepierre et al. (2020a,b, 2022), Sun et al. (2025/2026) & Miyoshi et al. (2026):**
   - We confirm Ozeke et al. (2018)'s single-storm diffusion-limited barrier ($-0.074\,R_E$ loss-OFF shift in Mar 2015) and **withdraw** our Round-1 claim of "resolving" Baker vs. Ozeke over 20 months: Ozeke et al. (2018) explicitly included Orlova (2016) hiss + Gu (2012) chorus lifetimes, drove $L=6$ with observed Van Allen Probes flux, found no penetration inside $2.8$, and showed weak loss sensitivity across $\tau/4$–$4\tau$ (Supp Fig. 2). Our unassimilated 638-day L-stable diagnostic shows constant-$f_{\text{out}}$ nominal loss still reaches $2.34$/$2.47$ (Ozeke/BA2000), while episodic boundary decay shifts 31-day medians to $2.85/2.88$.
   - Beyond Ozeke et al. (2018), we derive Theorems 1–4, an exact 4-branch classifier ($L_{\text{bar}}=2.6$), coupled two-step 2D penetration ($L_{\text{2-step}}$ matching sharp-gate May 2024 2D within $0.031\,R_E$), $L^0$ chorus scaling and $L_{\text{res}}=2.42$, $Kp>6$ saturation sweeps, and $Dst=-412\text{ nT}$ inflation.
```

### 4. Replacement for `### Result` (`3,493` chars, `< 3,500`)
Copy the entire `## Result` section verbatim from `SOLUTION.md` (fits cleanly under 3,500 chars with zero mid-LaTeX truncation).

### 5. Replacement for `### Sources used` & `PC-000770/README.md` Sync
- Copy `## Sources` from `SOLUTION.md` into `### Sources used` (uses bold lead-ins instead of `###` subheadings so it does not split into a sibling GitHub Issue section; now includes verified DOIs for Orlova et al. 2016 `10.1002/2015JA021878` and Gu et al. 2012 `10.1029/2012GL052519` plus Ozeke et al. 2018 Supplementary Information `41467_2018_4162_MOESM1_ESM.pdf`).
- Update `### Materials` to the new pinned commit URL containing revised `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and regenerated `verify_output.txt`.
- Sync `PC-000770/README.md` (if present in the materials repo) to match the updated Issue Title and `## Result` above, removing any stale references to `0.43 d`, `"strict VLF bound"`, `"Multi-Storm Memory-Reset Theorem"`, `"Resolution of Baker vs. Ozeke"`, or March 2015 2D consistency with Baker et al. (2016).
