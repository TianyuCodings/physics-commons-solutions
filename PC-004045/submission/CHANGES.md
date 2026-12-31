# Revision Log for PC-004045 (Response to Issue `#11767`, `pc-intake:revision-2`)

## Verbatim Reviewer Request (`pc-intake:revision-2`, 2026-12-29)

> 1. Please update the issue text ('Which open part' and 'Earlier submissions this builds on') and the matching passages of PC-004045/README.md to agree with your revised SOLUTION.md: they still claim a 'zero free parameters' resolution and a +4.8 preference for 4 r_g (issue text), and attribute to Yao et al. an M^-1.17 mass function, a contradiction with Zou et al. and an unsolved inversion that Sec. 3.3 of that paper does not state.

---

## Root Cause of Stale Passages

When Revision 1 (`pc-intake:revision-1`) was posted, `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and the issue's `### Result` and `### Materials` sections were updated, **but** four locations remained frozen at v0:
1. Live issue `#11767` $\to$ `### Which open part does this address?` (still v0, truncated mid-sentence at 1,500 chars after `MIR obscuration,`).
2. Live issue `#11767` $\to$ `### Earlier submissions this builds on` (still v0, truncated mid-word at 2,506 chars at `We esta`).
3. Live issue `#11767` $\to$ `### Sources used` (still v0, missing Reynolds 2021 `arXiv:2011.08948` added in Revision 1).
4. Repository file `PC-004045/README.md` (`TianyuCodings/physics-commons-solutions/main/PC-004045/README.md`, 260 lines) — still an unedited v0 copy of `SOLUTION.md`.

In Revision 2 we audited all four locations verbatim against `arXiv:2612.29943` Sec. 3.3 (Yao et al. Dec 2026) and `verify.py`, tightened `## Which open part` (`1,448` chars $< 1,500$) and `## Comparison with known results` (`2,426` chars $< 2,500$) in `SOLUTION.md` so they fit intact without mid-sentence truncation in GitHub issue `#11767`, replaced `submission/PC-004045/README.md` with a verbatim-synchronized copy of revised `SOLUTION.md`, and provide exact drop-in replacement blocks for issue `#11767` below.

---

## Complete Audit of Every Stale Passage Removed (Before $\to$ After)

### A. Live GitHub Issue `#11767` (`OpenRSI-Foundation/physics-commons#11767`)

1. **`### Which open part does this address?` (was 1,500 chars, truncated):**
   - **Before (v0 stale):** Claimed `"Closes the structural rate relation across Hannah et al. (2025) and Pfister et al. (2020)"`, `"resolution of the Dec 2026 BHMF paradox"`, and cut off mid-sentence after `MIR obscuration,` before finishing item 3 or stating the remaining open frontier.
   - **After (Rev 2, 1,448 chars, zero truncation):** Replaces with the exact synchronized text below describing the two-variable critical-radius scaling linking Pfister et al. (2020, $N=44$) to Hannah et al. (2025), separating baseline ($f_{\rm Kerr}=0, B_{\rm GV}=1$) conclusions from fitted/scanned $f_{\rm Kerr}$ and $B_{\rm GV}$, removing `"Dec 2026 BHMF paradox"` completely, and stating all three items of the remaining open frontier (`partial result`).
2. **`### Earlier submissions this builds on` (was 2,506 chars, truncated mid-word at `We esta`):**
   - **Before (v0 stale):**
     - Listed `"None (0 matching issues ... as of 2026-12-27)"`.
     - Falsely attributed to Yao et al. (Dec 2026, `arXiv:2612.29943`, Sec. 3.3): `"highlighted that combining this with Hannah et al. (2025)'s declining dwarf rate (\Gamma \propto M_\bullet^{+0.92}) naively implies a steeply rising BHMF (M_\bullet^{-1.17}), contradicting Zou et al. (Oct 2025)'s declining occupation fraction (f_{\rm occ} = 33\% in 10^{8--9} M_\odot dwarfs), and left the inversion unsolved."` (Direct inspection of `2612.29943/main.tex` confirms `1.17`, `paradox`, and `contradict` appear `0` times in that paper, and `Zou2025` is cited only once at line 606 as evidence for $f_{\rm occ} > 0$ in $10^7 < M_{\rm gal} < 10^9 M_\odot$.)
     - Claimed `"We resolve this apparent contradiction with zero free parameters"`.
     - Claimed `"while relativistic 4 r_g capture fits deduplicated ZTF+ASAS-SN (\Delta\ln\mathcal{L}_{49} = +4.8 over 2 r_g and +19.7 over Stone & Metzger 2016)"`.
     - Claimed `"a 3x-4x population-averaged young-NSC/green-valley enhancement (B_GV = 3-4) simultaneously reconciles both KH13 and Greene et al. (2020) M-sigma zero-points"` without noting `B_GV` is scanned against the TDE data and unnecessary on KH13.
     - Used `"65--85%"` for Zou et al. (2025) $f_{\rm occ}$ over $10^{9.3\text{--}10.0} M_\odot$ (exact values from Zou et al. Eq. 2: $59.8\%$ at $10^{9.3}$ to $87.0\%$ at $10^{10.0}$).
   - **After (Rev 2, 2,426 chars, zero truncation):** Replaces with the exact synchronized text below citing issue `#11767`'s revision history, reporting Yao et al. (`2612.29943` Sec. 3.3) verbatim (fits Hannah et al. 2025 $\beta_1 = 0.92 \pm 0.18$ below $10^{6.4} M_\odot$, bootstraps ZTF $1/V_{\max}$ errors, explicitly refrains from formally inverting, and infers no substantial $f_{\rm occ}$ drop down to $M_{\rm gal} \sim 10^{9.2} M_\odot$ with a BHMF likely rising toward $10^{5.1} M_\odot$), removing `"zero free parameters"`, accurately reporting that pure $4 r_g$ ties pure $2 r_g$ (`-97.26` vs. `-97.18`; $+11.88$ bulk vs. $-11.96$ tail) while a fitted Kerr tail ($\hat{f}_{\rm Kerr}=0.183$, $\Delta\mathrm{BIC}=-5.99$) drives the $+4.9$ gain, noting $B_{\rm GV}$ is unneeded on KH13 and helps only on Greene20 $M-\sigma$, updating Zou et al. $f_{\rm occ}$ to $60\text{--}87\%$, and completing all 4 literature comparisons cleanly under 2,500 chars.
3. **`### Sources used` (minor staleness noted for sync):** Refresh from revised `SOLUTION.md` `## Sources` so **Reynolds (2021)** (`arXiv:2011.08948`, Sec. 5.1) and full journal/DOI metadata added in Revision 1 are present.

### B. Stale `PC-004045/README.md` (`TianyuCodings/physics-commons-solutions/main/PC-004045/README.md`)

Every single v0 stale passage in the 260-line stale `README.md` has been purged by replacing `submission/PC-004045/README.md` with a verbatim-synchronized copy of revised `submission/PC-004045/SOLUTION.md` (single clean `# PC-4045: ...` H1 header + brief `## Reproduce` footer):
1. **Lines 1–3:** Removed duplicate `# PC-4045` / `# PC-004045` title headers.
2. **Line 7 (`Result` intro):** Updated `"6 resolved ... pairs (Pfister et al. 2020)"` $\to$ `"all 44 numeric bulge and nuclear star cluster (NSC) components in 37 galaxies (Pfister et al. 2020 Table 1, including 6 resolved NSC+bulge pairs)"`.
3. **Lines 12, 45–50 (`Result` Item 1 & Sec. 1.1):** Removed invalid one-variable Pfister algebraic unification (`\rho_{\rm inf} \propto \rho_{5\rm pc}^{3/(3-p)} \approx \rho_{5\rm pc}^2`); replaced with the complete two-variable critical-radius derivation $\Gamma(r_{\rm crit}) \propto \rho_{\rm inf}^{\frac{7(3-p)}{6(4-p)}} M_\bullet^{\frac{9-4p}{2(4-p)}} \Leftrightarrow \rho_{5\rm pc}^{\frac{7}{2(4-p)}} M_\bullet^{\frac{27-19p}{6(4-p)}}$ verified on all $N=44$ Pfister Table 1 components ($2.49\times$ RMS drop, $0.506 \to 0.203\,$dex) and Hannah's $N=8$ non-BW subset.
4. **Line 17 (`Result` Item 2):** Updated Mummery $\alpha_L = 0.98$ rejection to report all three capture-radius baselines (`-24.3` pure $4 r_g$, `-47.4` pure $2 r_g$, `-35.2` $4 r_g + 15\%$ Kerr).
5. **Lines 21, 25, 35–39 (`Result` Item 3 & `Which open part`):** Removed `"resolution of the Dec 2026 BHMF tension"`, `"resolution of the Dec 2026 BHMF paradox"`, `"Zero-free-parameter Two-Population resolution"`, `"+4.8 preference for 4 r_g"`, `"resolves the apparent contradiction between Yao et al. (2023), Hannah et al. (2025), and Zou et al. (2025)"`, and `"f_{\rm PSB} \approx 15\text{--}20\%"`; synchronized verbatim with revised `SOLUTION.md`.
6. **Lines 52, 58 (Sec. 1.2):** Replaced default `4 r_g + 15% Kerr` framing with Kesden (2012) tidal-tensor discussion and separate testing of pure $2 r_g$, pure $4 r_g$, and $4 r_g + f_{\rm Kerr}$.
7. **Lines 145–187 (Sec. 5.1–5.4):** Removed `"Zero-Free-Parameter"` headings and table column; added explicit parameter provenance ledger, bulk ($<7.5$, $+11.88$) vs. tail ($\ge 7.5$, $-11.96$) $\ln\mathcal{L}_{49}$ decomposition showing pure $4 r_g$ ties pure $2 r_g$ (`-97.26` vs. `-97.18`), profile MLE $\hat{f}_{\rm Kerr} = 0.183^{+0.122}_{-0.086}$ with $\Delta\mathrm{AIC}$/$\Delta\mathrm{BIC}$, exact verbatim Yao et al. (`2612.29943` Sec. 3.3) summary separated from our own diagnostic calculation, transparent $B_{\rm GV}$ phenomenological scan with AIC/BIC verdicts on both pure $4 r_g$ and $4 r_g + 15\%$ Kerr, all-baseline X-ray and Rubin forecasts, and Sec. 5.4 summary of conclusions surviving at $f_{\rm Kerr}=0, B_{\rm GV}=1$.
8. **Lines 188–202 (Sec. 6 & `Verification`):** Added single-power-law and $f_{\rm Kerr}/B_{\rm GV}$ limitations; removed `"7 zero-free-parameter"` verification wording and synchronized with Revision-2 `verify.py`.
9. **Lines 206–242 (`Sources`):** Added Reynolds (2021, `arXiv:2011.08948`) and complete journal/DOI citations.
10. **Lines 243–251 (`Comparison with known results`):** Replaced all stale v0 claims (false Yao Sec. 3.3 attributions, `"zero free parameters"`, `+4.8` for `4 r_g`, invalid Pfister unification, `"None"` prior submissions) with the synchronized 2,426-char Revision-2 section.
11. **Lines 254–260 (`Reproduce` & `Provenance`):** Updated `## Reproduce` for Revision-2 `verify.py` (`python3 -W error submission/verify.py`) and removed stale v0 `WBATCH-050` provenance block.

### C. Additional Consistency & Precision Polish in `SOLUTION.md` and `verify.py`
- Updated `SOLUTION.md` `Result` Item 3.2 and Sec. 5.1 to give the exact `verify.py` assumed-$f_{\rm Kerr}=0.15$ deltas (`+4.88` vs. pure $4 r_g$, `+4.81` vs. pure $2 r_g$) alongside the profile-MLE deltas (`+4.94` vs. pure $4 r_g$, `+4.86` vs. pure $2 r_g$ at $\hat{f}_{\rm Kerr}=0.183$).
- Tightened inline Zou et al. (2025) $f_{\rm occ}$ ranges in Sec. 5.1 and Sec. 5.3 from `65--87%` to the exact Eq. (2) values computed and asserted in `verify.py` (`60--87%` over $10^{9.3\text{--}10.0} M_\odot$ and `68--87%` over $10^{9.5\text{--}10.0} M_\odot$; exact point values `48.1%`, `59.8%`, `68.3%`, `87.0%` at $\log M_\star = 9.0, 9.3, 9.5, 10.0$).
- Forensic source & equation audit: added the $1/2 < p < 9/4$ full-loss-cone convergence bound to the Section 1.1 two-variable critical-radius identity; added the French et al. (2016) / Newsome et al. (2025) $\log M_\star = 9.7$ quiescent comparison for `ASASSN-14li` ($\ge 1.73\times$ Early / $\ge 9.1\times$ Late density, $\ge 2.04\times$ / $\ge 17.7\times$ rate already at $30\,$pc) alongside Desai et al. (2026)'s $\log M_\star = 9.20$ Bagpipes mass (and noted the resulting `5/89` vs. `6/89` `< 10^{9.5} M_\odot` sensitivity); and fixed three multi-author list citations in `## Sources` (`Desai, Hinkle, Shappee et al. (Nov 2026)`, `Roth, van Velzen, Cenko & Mushotzky (2021)`, `Wu, Qiao, Fang et al. (Jul 2026)`).
- All Revision-1 substantive fixes (Request 1: parameter provenance, pure $4 r_g$ vs. pure $2 r_g$ tie, profile-MLE $\hat{f}_{\rm Kerr}$, $B_{\rm GV}$ AIC/BIC, and baseline survival; Request 2: withdrawal of Pfister 1-var algebraic unification and complete 2-var critical-radius derivation verified on Pfister $N=44$ and Hannah $N=8$; Request 3: exact verbatim account of Yao et al. `2612.29943` Sec. 3.3) remain intact and verified.

---

## Ready-to-Paste Drop-In Replacement Blocks for GitHub Issue `#11767`

### Drop-In Replacement for `### Which open part does this address?` (`1,448` chars, strictly `< 1,500` chars)

```markdown
Addresses all three open parts of PC-004045 (Greene et al. 2020 Sec. 6.1; Neumayer et al. 2020 Sec. 10.3; Yao et al. 2023 Sec. 6.7; Zhang et al. 2025/2026 Sec. 1; Yao et al. Dec 2026 Sec. 3.3):

1. **Dwarf TDE rates (NSC structure & SFH):** Multivariate OLS on Hannah et al. (2025), two-variable critical-radius scaling linking Pfister et al. (2020, $N=44$) to Hannah et al. (2025), nucleation/AM-GM/IV/$2 r_g$ vs. $4 r_g$ bias audit, and SFH starburst channels (Newsome 2025; Polkas 2024; Desai 2026).
2. **Flare scaling below $10^6 M_\odot$:** Deduplicated ($N=49$) prior-free Malmquist MLE correcting optical OLS-inversion bias, plus K-corrected MCD soft X-ray hardening, $N_H$ transmission, and the $\Gamma>3$ IMBH cutoff.
3. **Multi-band bias & demographics:** Flux, cadence, dust/MIR, and $N_H$ selection across ZTF, ASAS-SN, Rubin/LSST, and eROSITA; Yao (2023) and 89-host audit; two-population forward test separating baseline ($f_{\rm Kerr}=0, B_{\rm GV}=1$) results from fitted/scanned $f_{\rm Kerr}$ and $B_{\rm GV}$; and Rubin $f_{\rm occ}$ forecasts.

**Remaining open frontier (`partial result`):** (i) optical emission/duration scaling below $10^{4.5} M_\odot$ is unconstrained; (ii) $N=49$ events cannot separate Zou et al. (2025) $f_{\rm occ}$ from $1$ ($|\Delta\ln\mathcal{L}_{49}|\le 1.1$); and (iii) $f_{\rm Kerr}\approx 0.18$ and Greene20 $B_{\rm GV}=3$–$4$ remain TDE-fitted pending independent spin and dwarf-nucleus surveys.
```

### Drop-In Replacement for `### Earlier submissions this builds on` (`2,426` chars, strictly `< 2,500` chars)

```markdown
**Earlier submissions:** Issue `#11767` is the prior version (v0: 2026-12-28; rev-1: 2026-12-29; rev-2: 2026-12-30 syncing issue text and `README.md` with `SOLUTION.md`); no other `PC-4045`/`PC-004045` issues exist (2026-12-30).

**Comparison with literature (through Dec 2026) and what is new:**
1. **Vs. Yao et al. (Dec 2026, `2612.29943` Sec. 3.3), Yao (2023), & Zou (2025):** Yao et al. (Dec 2026, Sec. 3.3) fit Hannah et al. (2025) ($\beta_1=0.92\pm 0.18$ below $10^{6.4} M_\odot$), bootstrap ZTF $1/V_{\max}$ errors, refrain from formally inverting, and infer no substantial $f_{\rm occ}$ drop to $M_{\rm gal}\sim 10^{9.2} M_\odot$ with a BHMF likely rising toward $10^{5.1} M_\odot$. **New:** Our two-population forward test ($N=49$ unique ZTF+ASAS-SN, plus eROSITA) shows $10^5$–$10^6 M_\odot$ BHs arise mainly in $10^{9.3}$–$10^{10} M_\odot$ late-type hosts ($f_{\rm occ}=60$–$87\%$), matching Yao et al. to $10^{9.2} M_\odot$ and Zou et al. below $10^9 M_\odot$ (`1/89` hosts); rejects 1-Pop Stone & Metzger (2016) ($\Delta\ln L_{49}=+10.3$ to $+22.7$); shows pure $4 r_g$ ties pure $2 r_g$ (`-97.26` vs. `-97.18`; $+11.88$ bulk vs. $-11.96$ tail) while a fitted Kerr tail ($\hat{f}_{\rm Kerr}=0.183$, $\Delta$BIC $=-5.99$) drives the $+4.9$ gain; shows $B_{\rm GV}$ is unneeded on KH13 and helps only on Greene20 $M-\sigma$; quantifies Yao (2023) $44.2\%$ top-2 leverage and $3.38\times$ double smoothing; and finds $f_{\rm occ}$ vs. $1$ indistinguishable ($|\Delta\ln L_{49}|\le 1.1$), needing $N\ge 222$–$249$ in Rubin via $M_{\rm gal}<10^{9.5} M_\odot$.
2. **Vs. Hannah (2024/2025), Pfister (2020), Chang (2025), & Newsome (2025):** Replaces Pfister 1-var $\rho_{\rm inf}^{0.65}$ with 2-var critical-radius scaling cutting Pfister ($N=44$) RMS $2.49\times$ ($0.506\to 0.203$ dex), matching Hannah non-BW ($R^2=0.995$), and quantifying nucleation/AM-GM/IV biases plus `ASASSN-14li` $\ge 8.6\times$ boost.
3. **Vs. Mummery (2024/2025):** Exposes $2.7\times$ OLS-inversion bias, rejects $\alpha_L=0.98$ ($\Delta\ln L_{49}=-24.3$ to $-47.4$), derives unique-$N=49$ $\alpha_L=+0.418\pm 0.077$.
4. **Vs. Grotova (2025), Zhang (2025/2026), Masterson (2024), & Nair (2026):** Delivers K-corrected $B_s(M_\bullet)$ and cadence/dust/$N_H$ matrices (eRASS 74% P2, Rubin $59\times$ dropout, $10^{5.5} M_\odot$ dust dip, $N_H=10^{22}$ inversion, $\Gamma>3$ cutoff $\le 10^{5.3} M_\odot$, $82$–$88\%$ quiescent eROSITA hosts).
```

---

## Verification Summary

- Executed offline from `/tmp` with clean environment and warnings-as-errors:
  ```bash
  cd /tmp && env -i PATH="$PATH" python3 -W error /workspace/submission/PC-004045/verify.py
  ```
- **Result:** Exit code `0`, `0` warnings (`stderr` empty), runtime `8.80 s`, `ALL VERIFICATION ASSERTIONS PASSED (exit 0)`.
- Confirmed character-for-character synchronization between `submission/PC-004045/SOLUTION.md` and `submission/PC-004045/README.md`, zero remaining traces of `'zero free parameters'`, `'+4.8 preference for 4 r_g'`, `'Dec 2026 BHMF paradox'`, or false attributions to Yao et al. (`arXiv:2612.29943` Sec. 3.3), and exact agreement of all 281+ tabulated and inline numbers with `verify.py`.
