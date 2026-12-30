# Summary of Changes for PC-002297 (Revision Round 2 of Issue #11701)

This revision directly addresses both reviewer requests from Revision Round 2 (`pc-intake:revision-2`) on GitHub Issue #11701, synchronizes every GitHub issue field with `SOLUTION.md`, completely replaces `PC-002297/README.md`, and confirms full reproducibility of `verify.py`.

---

## Response to Reviewer Request 1: Synchronize Issue Title, `Which open part`, `Earlier submissions this builds on`, and `Result` with Revised `SOLUTION.md`

**Reviewer request:** Bring the issue title, `'Which open part'` and `'builds on'` text in line with the revised `SOLUTION.md`: remove `'0 of 12'` / `'0/12'` and `'resolves the observational status through December 2026'`, drop the claims that `arXiv:2609.38694` missed these points and that there are excess thermal X-rays, and state which tests are unconditional and which depend on your timing and low-state assumptions.

**Changes made:**
- **Audited live GitHub Issue #11701 & eliminated all Round-0 drift and field truncations:** Confirmed that Round 1 had left Issue #11701's title, `Which open part does this address?`, and `Earlier submissions this builds on` at Round 0 (retaining `'0 of 12'`, `'0/12'`, `'resolves the observational status through December 2026'`, `'contradictions missed in 2609.38694'`, and `'excess thermal X-rays'`), and that Round 1's `Result` had been truncated mid-word at 3,500 characters on GitHub before reaching the viscous-timescale test, conditional extensions, or assembly bounds.
- **Tightened `SOLUTION.md` syncable sections below GitHub field limits (zero truncation):**
  - **Issue Title** (130 chars): Replaced the old `'(0 of 12)'` title with `[PC-2297] Solution: Quantitative test of the repeating partial-TDE model for ESO 243-49 HLX-1 and non-nuclear IMBH assembly bounds`.
  - **`## Which open part`** (1386 chars $\le 1400$): Removed `'0 of 12'`/`'0/12'` and `'resolves the observational status through December 2026'`; explicitly separated **unconditional** soft-state and assembly results from **conditional** timing and 2022 low-state results, and explicitly stated that 2022 Chandra $L_X$ is not over-predicted.
  - **`## Comparison with known results`** / **`### Earlier submissions this builds on`** (2392 chars $\le 2400$): Credited `arXiv:2609.38694` Sec. 4.2 (soft-state restriction) and Sec. 4.3 (Eqs. 23–25, Fig. 9 orbital-energy calculation, variable $\tau_{\rm form}$ and failed-disk return hypotheses); removed all claims that `arXiv:2609.38694` missed these points or produced excess thermal X-rays; explicitly separated unconditional soft-state additions from conditional timing and low-state additions.
  - **`## Result`** (3380 chars $\le 3400$): Condensed to fit cleanly below GitHub's 3,500-char limit so every unconditional test, every conditional extension, the 2022 Chandra 90% CI compatibility result, and the non-nuclear assembly bounds display untruncated on Issue #11701.
- **Additional precision & terminology fixes verified from primary arXiv LaTeX sources (`1703.10728`, `1911.09678`, `2009.01075`, `2609.38694`, `2607.26137`):**
  - Corrected the section citation for Kaaret, Feng & Roberts (2017, `arXiv:1703.10728`) in `SOLUTION.md` Sec. 1 from `Sec. 6` to `Sec. 7` (*Intermediate-Mass Black Hole Candidates*).
  - Standardized the Sec. 4.3 timing hypothesis terminology to `failed-disk return` (matching `2609.38694` Sec. 4.3) and updated `verify.py` section headers to explicitly label `UNCONDITIONAL TEST I/II` vs `CONDITIONAL TEST I/II`, setting `OPENBLAS_NUM_THREADS=1` by default (`OPENBLAS_NUM_THREADS=1 python3 -I verify.py` from `/tmp` exits `0` in `2.83 s`).

---

## Response to Reviewer Request 2: Replace `PC-002297/README.md` & Point Issue #11701 to the New Pinned Commit

**Reviewer request:** Replace or remove `PC-002297/README.md` in the materials, which still presents the earlier version (the `'0 of 12'` count and the 2022 Chandra X-ray over-prediction), and point the issue to the new pinned commit.

**Changes made:**
- **Completely replaced `PC-002297/README.md`:** Generated a fresh `README.md` directly from the Revision Round 2 `SOLUTION.md` (delivered in `submission/PC-002297/README.md` and `work/PC-002297/README.md` for repository root placement at `PC-002297/README.md`). Every trace of the Round-0 `'0 of 12'` / `'0/12'` count, `'12-Candidate'` matrix, `'resolves the observational status through December 2026'`, `'contradictions missed in 2609.38694'`, `'excess thermal X-rays'`, and `'2022 Chandra X-ray over-prediction'` has been completely removed, and all unconditional vs. conditional distinctions and reproduction commands (`OPENBLAS_NUM_THREADS=1 python3 -I submission/verify.py`) are 100% synchronized with `SOLUTION.md` and `verify.py`.
- **Pinned commit update (for publishing step):** Upon committing the replaced `PC-002297/README.md` and updated `PC-002297/submission/{SOLUTION.md, verify.py, CHANGES.md}` to `TianyuCodings/physics-commons-solutions`, update Issue #11701's `### Materials` URL (and revision reply comment) to point to the new pinned commit hash (superseding `3128a13ae34c635b7106a495d130c779cededd6a`).

---

## Verbatim Ready-to-Sync Replacement Blocks for GitHub Issue #11701

### Updated Issue Title

```text
[PC-2297] Solution: Quantitative test of the repeating partial-TDE model for ESO 243-49 HLX-1 and non-nuclear IMBH assembly bounds
```

### Updated `### Which open part does this address?` (1386 chars)

PC-002297 asks whether any off-nuclear X-ray source hosts a $10^2$–$10^5\,M_\odot$ black hole formed outside a galactic nucleus and fed by a bound stellar companion, how to constrain its mass and origin, and which assembly channel explains it.

We test Yu, Mummery & Guolo (2026, `arXiv:2609.38694`)'s repeating partial-TDE model for ESO 243-49 HLX-1 and bound non-nuclear IMBH assembly:
- **Unconditional (within `2609.38694`'s soft-state fit):** (1) Its $0.5\,M_\odot$ MS donor lies below the Roche/hydrodynamic stripping cutoff ($\beta=0.1049$ vs $\beta_{\min}=0.4762$; excluded at $2.78$–$3.53\sigma$; $R_\star\ge 3.07\,R_\odot(M_\star/M_\odot)^{1/3}$); (2) fitted $t_{\rm visc}=19$–$33$ d at $r_0=6000\,r_g$ violates thin-disk vertical balance ($\alpha_{\rm req}=70.7$–$167.1$, $P(\alpha_{\rm req}>1)=99.92\%$). Independently, NR GW-recoil and VMS winds bound non-nuclear assembly to $[500,6000]\,M_\odot$ ($Z\lesssim 0.25\,Z_\odot$).
- **Conditional:** If flare intervals track orbital periods (extending `2609.38694` Sec. 4.3), evolved donors inflate E6–E8 jumps to $0.72$–$5.86\,GM_\star/R_\star$; if the cooling outer disk is extrapolated to 2022, `FitTeD` under-predicts F140LP ($2.51\times$) and reddens vs. observed bluing ($3.74$–$4.75\sigma$), while 2022 Chandra $L_X$ is not over-predicted.
- **Open:** Confirming a $[500,6000]\,M_\odot$ source and HLX-1's origin/driver.

### Updated `### Earlier submissions this builds on` (2392 chars)

- **Earlier Physics Commons submissions:** No other PC-002297 submissions exist besides earlier versions of issue #11701, which this revision supersedes.
- **Yu, Mummery & Guolo (2026, `arXiv:2609.38694`):** Fitted HLX-1's 2009–2017 soft-state X-rays and Sept. 2010 HST SED with `FitTeD` ($M_\bullet = 10^{4.5\pm 0.2}\,M_\odot$, $r_0 = 2.8\times 10^{13}$ cm, $t_{\rm visc} = 19$–$33$ d), inferred a $0.5\,M_\odot$ MS donor, restricted their thin-disk X-ray model to $L_{\rm bol}/L_{\rm Edd} \gtrsim 0.2$ (Sec. 4.2), and already computed MS orbit-to-orbit energy changes in Sec. 4.3 (Eqs. 23–25, Fig. 9), noting the E7–E8 difficulty and proposing variable disk-formation delays $\tau_{\rm form}$ or a failed-disk return. **Added here:**
  - *Unconditional (soft-state fit):* (1) A $0.5\,M_\odot$ MS donor has $\beta = 0.1049 < \beta_{\min} = 0.4762$ ($\log_{10}(\Delta E_{\rm tide}/E_{\rm bind}) = -35.53$, $97.6\times$ above $\bar{\rho}_\star \le 0.0485\ \mathrm{g\,cm^{-3}}$), excluded at $2.78$–$3.53\sigma$ and stripping-unstable (`2504.18614`); (2) soft-state $t_{\rm visc} = 19$–$33$ d at $r_0 = 6000\,r_g$ requires $\alpha_{\rm req} = 70.7$–$167.1$ ($P(\alpha_{\rm req}>1) = 99.92\%$).
  - *Conditional (timing, extending Sec. 4.3):* Evolved-donor normalization ($R_\star \ge 3.07\,R_\odot$) inflates E6–E8 jumps $3.30$–$9.43\times$ to $0.72$–$5.86\,GM_\star/R_\star$ (if flare intervals track orbital periods); we also compute GR precession ($R_{\rm SI}/r_{\rm ap} = 0.99996$), Peters GW drift, and limits on Sec. 4.3's failed-disk return ($139$ d deficit) and $\tau_{\rm form}$ drift ($+557$ d $= 1.47\,P_{\rm orb}$).
  - *Conditional (2022 low-state, vs. Soria et al. 2026 `arXiv:2607.26137`):* Stacked `FitTeD` $L_X = 1.06\times 10^{40}\ \mathrm{erg\,s^{-1}}$ lies inside Soria+26's `diskbb` and power-law 90% CIs (consistent with 2022 Chandra flux); extrapolating the cooling outer disk to 2022 gives a $2.51$–$2.81\times$ F140LP deficit and $3.74$–$4.75\sigma$ UV color reversal worsened monotonically by inner truncation.
- **Kaaret+17 (`1703.10728`), Greene+20 (`1911.09678`), Guolo 2026 (`2602.12970`):** We couple NR GW-recoil (`1605.01067`), scouring (`2602.23431`), and Vink/Rantala+26 VMS winds (`2601.07917`) to bound non-nuclear assembly to $[500, 6000]\,M_\odot$ ($Z \lesssim 0.25\,Z_\odot$) with a non-exhaustive sourced candidate summary marking undetermined criteria.

### Updated `### Result` (3380 chars)

No off-nuclear X-ray source is confirmed to meet all four PC-002297 criteria—(C1) off-nuclear X-ray host, (C2) $M_\bullet\in[10^2,10^5]\,M_\odot$, (C3) bound companion, (C4) non-nuclear origin. We test Yu, Mummery & Guolo (2026, `arXiv:2609.38694`)'s repeating partial-TDE model for ESO 243-49 HLX-1—separating **unconditional** soft-state tests from **conditional** timing and low-state extensions—and bound non-nuclear assembly (`verify.py`):

1. **Unconditional tests (within `2609.38694`'s soft-state fit):**
   - *Tidal-stripping cutoff:* 3D Hill-limit integration gives $\beta_{\rm RLOF}=0.4582$–$0.5464$, bracketing Ryu+20 (`2001.03502`) $\beta_{\min}=0.4762$. At median $(M_\bullet=3.162\times 10^4\,M_\odot, r_0=2.8\times 10^{13}$ cm, $r_p=r_0/2)$, their $0.5\,M_\odot$ MS donor has $\beta=0.1049$ ($4.5\times$ below $\beta_{\min}$) and $\log_{10}(\Delta E_{\rm tide}/E_{\rm bind})=-35.53$. Enforcing $\beta\ge 0.4762$ sets $\bar{\rho}_\star\le 0.0485\ \mathrm{g\,cm^{-3}}$ ($R_\star\ge 3.07\,R_\odot(M_\star/M_\odot)^{1/3}$), exceeded $97.6\times$ by $0.5\,M_\odot$ MS. Propagating $r_0/R_t=12^{+8}_{-5}$ and 2D $\rho=-0.70$ excludes $0.5\,M_\odot$ MS at **$2.78$–$3.53\sigma$** ($\ge 2.07\sigma$ at $\rho=0$); convective donors ($\lesssim 0.7\,M_\odot$) face runaway stripping (`2504.18614`).
   - *Soft-state viscous timescale ($r_0=6000\,r_g$):* Vertical balance gives $H/R=0.0062$–$0.0077$ (steady $\dot{M}_{\rm Edd}$ $t_{\rm visc}=2828$–$7119$ d), so fitted $t_{\rm visc}=19.07$–$32.83$ d requires **$\alpha_{\rm req}=70.7$–$167.1$** ($\ge 39.9$ for $|\mu|\le 0.5$; $P(\alpha_{\rm req}>1)=99.92\%$) or $H/R\ge 0.112$–$0.147$ ($\alpha=0.3$).

2. **Conditional extensions (timing & low-state assumptions):**
   - *Orbital timing (if flare intervals track orbital periods):* Crediting `2609.38694` Sec. 4.3 (Eqs. 23–25, Fig. 9), evolved donors ($R_\star\ge 3.07\,R_\odot$) inflate E6–E8 jumps $3.30$–$9.43\times$ to **$0.72$–$2.05\,GM_\star/R_\star$** ($3.5\,R_\odot$ SG) and **$2.06$–$5.86\,GM_\star/R_\star$** ($10\,R_\odot$ RGB); GR precession is weak ($R_{\rm SI}/r_{\rm ap}=0.99996$); a failed-disk return in E7–E8 has a $139$ d deficit ($2\times 474>809$ d), and fixed $P_{\rm orb}=380$ d needs $+557$ d ($1.47\,P_{\rm orb}$) $\tau_{\rm form}$ drift.
   - *2022 HST + Chandra (`2607.26137`; if outer disk is extrapolated):* Stacked `FitTeD` fits 2010 HST within $2$–$4\%$, and 2022 $L_X=1.06\times 10^{40}\ \mathrm{erg\,s^{-1}}$ lies within Soria+26's `diskbb`/power-law 90% CIs (**no X-ray over-prediction**; $L_{\rm bol}/L_{\rm Edd}=0.016$, soft-state exit). Extrapolating the outer disk to 2022 gives a **$2.51\times$** F140LP deficit ($2.81\times$ Soria+26), UV **reddening** vs. bluing (**$3.74$–$4.75\sigma$**), and $T(r_0)=4550$ K; inner truncation ($50$–$2000\,r_g$) worsens both ($2.53$–$422\times$, $3.82$–$30.8\sigma$).

3. **Assembly & Discovery Window:** NR GW-recoil (`1605.01067`) gives $P_{\rm surv}<10^{-4}$ for unseeded growth ($v_{\rm esc}\le 150\ \mathrm{km\,s^{-1}}$), requiring $M_{\rm seed}\gtrsim 500\,M_\odot$; Vink/Rantala+26 VMS winds cap runaway collapse at **$5717\,M_\odot$** ($0.01\,Z_\odot$) to **$258\,M_\odot$** ($1\,Z_\odot$), while five $\ge 10^4\,M_\odot$ IMBHs exceed $6000\,M_\odot$ by $2.8$–$15.2\times$, isolating a **$[500,6000]\,M_\odot$** ($Z\lesssim 0.25\,Z_\odot$) window ($H/R\le 0.028$, $t_{\rm visc}=69$–$258$ d).
