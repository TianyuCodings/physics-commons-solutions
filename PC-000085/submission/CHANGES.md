# Summary of Revisions for PC-000085 (GitHub Issue #11484)

This revision directly addresses all three reviewer requests posted on Physics Commons issue `#11484` (`needs-changes`), incorporating primary-source verifications from 12 newly downloaded and opened papers (`arXiv:2104.02079`, `arXiv:1912.01699`, `arXiv:2502.06553`, `arXiv:1508.04434`, `arXiv:1812.05569`, `arXiv:2105.11584`, `arXiv:1612.03939`, `arXiv:2103.02127`, `arXiv:1902.01417`, `arXiv:2504.20158`, `arXiv:2506.18759`, `arXiv:1501.01623`) alongside all 22 previously opened sources, full 10-simulation extraction from `arXiv:2606.09979` Fig. 5 (`Plot_FFLOP_number_*.ps`), and a fully updated standalone `verify.py`.

---

## Request 1: IC 348 Aperture Matching, KS Statistical Power, and Flyby-Yield Logic (`arXiv:2606.09979`)

**Reviewer request:** Withdraw or re-derive the claim that aperture matching reverses both IC 348 conclusions; distinguish the mismatched KS power (`3.1–6.5%`, Cycle 3 ejecta vs. all 495 members) from the matched Cycle 3 comparison (`22–44%` for $N=9$–$11$, `65–85%` for $N=30$); recognize that a flyby shortfall supports rather than reverses Parker & Alves de Oliveira's conclusion that H-type objects are unlikely to be ejected planets; compare against their `9` H-type objects (not just `36` PMOs); justify the occurrence factor (`0.06–0.15`) and the single-snapshot FOV retention fraction.

### Specific Changes Made

1. **Withdrew the false claim that aperture matching "reverses both IC 348 conclusions":**
   - Removed "reverses both conclusions simultaneously" and "dual failure" from `SOLUTION.md`.
   - Stated explicitly that the aperture- and occurrence-matched flyby shortfall **supports and independently reinforces** Parker & Alves de Oliveira's overarching conclusion (iv) that IC 348's H-type objects are unlikely to be flyby-ejected planets, while overturning specifically their intermediate abundance-match claim (ii) that $5$–$15$ simulated $5\,\text{au}$ planets match the observed `9` H-types.
2. **Separated mismatched vs. properly matched spatial power (1000 MC trials in `verify.py` Section `A4`):**
   - Explicitly contrasted `arXiv:2606.09979`'s mismatched test (Cycle 3 ejecta vs. all 495 members: KS2 power $3.0\%$–$8.9\%$ at $N=9$–$11$, $14.7\%$–$26.9\%$ at $N=30$, $21.8\%$–$30.9\%$ at $N=36$) against the **properly matched Cycle 3 comparison** (Cycle 3 ejecta vs. $N=376$ Cycle 3 members):
     - **$N=9$–$11$:** two-sided KS power **$24.1\%$–$48.0\%$** ($37.6\%$–$61.4\%$ one-sided KS, $39.0\%$–$68.1\%$ one-sided Mann–Whitney) across Uniform-in-C3, `sim05`-matched Plummer $a_{\rm ej}=2.0\,\text{pc}$, and Plummer $a_{\rm ej}=1.5\,\text{pc}$ — substantially higher than the mismatched test, though still limited for $9$–$11$ objects.
     - **$N=30$–$36$:** two-sided KS power **$64.1\%$–$92.4\%$** ($77.6\%$–$97.0\%$ one-sided KS, $80.9\%$–$98.2\%$ one-sided MW).
     - `arXiv:2606.09979`'s $\Lambda_{\rm MSR}<0.5$ threshold remains at **$0.0\%$ power** across all models and $N$.
3. **Added new direct empirical tests on the real IC 348 Cycle 3 data (`verify.py` Sections `A2` and `A3b`):**
   - Demonstrated that inside Cycle 3 ($N=376$), `arXiv:2606.09979`'s incomplete `H9` subset actually yields a spurious matched KS $p=0.0156$ due to omitting the two high-density core H-types (`LRL 11001`/`11003`); restoring them returns $p=0.1399$ (`H11`) / $p=0.2524$ (`H10d`).
   - Tested real IC 348 objects directly against dispersed halos inside Cycle 3: `H10d` ($N=10$) alone cannot reject a 100% dispersed halo (one-sided MW $p(r)=0.140$–$0.346$, $p(\Sigma_{10})=0.167$–$0.333$), whereas all **$36$ Cycle 3 PMOs directly reject a 100% dispersed halo** (MW $p(r)=1.74\times 10^{-4}$ Uniform-in-C3, $1.85\times 10^{-3}$ Plummer $a_{\rm ej}=2.0\,\text{pc}$, $9.25\times 10^{-3}$ Plummer $a_{\rm ej}=1.5\,\text{pc}$; preserved outside the $r<0.25\,\text{pc}$ `LRL 1` glare core for $N=31$: $p=3.51\times 10^{-4}, 2.85\times 10^{-3}, 1.18\times 10^{-2}$). Boundary-reflected radial mixture likelihoods outside $r\ge 0.25\,\text{pc}$ yield $f_{\rm disp}^{\rm MLE}=0.00$ across all three models with 95% credible upper limits $f_{\rm disp} < 0.66, 0.82, 0.91$ (exact 5-bin multinomial cross-check: $<0.60, 0.77, 0.86$).
4. **Replaced the single-snapshot retention fraction and unjustified `0.06–0.15` occurrence factor (`verify.py` Section `A5`, extended `pc85_audit_data.json`):**
   - **10-run ensemble extraction & multi-model FOV retention:** Digitized all 10 realizations from `arXiv:2606.09979` Fig. 5 (`Plot_FFLOP_number_IC_SP_C1F1p3BS1J{E,J,N}10.ps`, $t=0$–$10\,\text{Myr}$ in $0.2\,\text{Myr}$ steps). For $a_p=5\,\text{au}$ at $3\,\text{Myr}$, the 10-run `<5 pc` mean is **$8.10$** (median $7.5$, range $3$–$16$) of $20.40$ total ($39.7\%$), decaying to $6.10$ at $5\,\text{Myr}$ and $5.40$ at $10\,\text{Myr}$ ($66.7\%$ cluster-bound + $33.3\%$ unbound escapers in transit). Calibrating a ballistic escaper + bound-Plummer two-component model ($a_b=1.0$–$2.0\,\text{pc}$) to this 10-run curve yields **$f_{\rm FOV} = 0.192$–$0.370$** (consistent with `sim05`'s $1.76/9 = 19.6\%$, 68% CI $[11.8\%, 38.4\%]$, 95% CP $[2.8\%, 60.0\%]$), plus the absolute zero-dispersion ceiling $376/495 = 0.760$.
   - **IMF-weighted $f_{\rm gp}$ derivation:** Integrated `arXiv:2606.09979`'s exact Maschberger (2013) IMF over $[0.1,3.0]\,M_\odot$ ($81.4\%$ M, $14.4\%$ FGK, $4.2\%$ BA) weighted by directly opened exoplanet surveys (`arXiv:2502.06553` Table 2, `arXiv:1508.04434`, `arXiv:1812.05569`, `arXiv:2105.11584`, `arXiv:2503.11597`), replacing the ad-hoc `0.06–0.15` with **$f_{\rm gp}(\ge 1\,M_{\rm Jup}) = 0.037$–$0.080$** (and generous sub-Jovian-inclusive ceiling $f_{\rm gp}(\ge 0.1\,M_{\rm Jup}) = 0.105$–$0.135$).
   - **Explicit comparison against `9` H-types, `10` independent H-types, and `36` PMOs:** The $a_p=5\,\text{au}$ yield inside Cycle 3 is **$0.036$–$0.444$ FFPs** across `5–15` ($0.058$–$0.240$ at the 10-run mean $8.10$; $\le 0.75$ even including sub-Jovians; $\le 0.49$–$0.91$ even at zero dispersion $f_{\rm FOV}=0.760$) — a **$20\times$–$252\times$ deficit vs. `9` H-types** (`2606.09979`'s target), $23\times$–$280\times$ vs. `10` independent H-types, and $81\times$–$1009\times$ vs. `36` Cycle 3 PMOs (with $a_p=30\,\text{au}$ similarly yielding $0.01$–$0.60$ FFPs).

---

## Request 2: Bound-Survivor Ceiling, Poleski et al. (`2104.02079`), Moe & Kratter (`1912.01699`), and `arXiv:2601.03820` Sec. 4.3

**Reviewer request:** Correct the bound-survivor ceiling: `1.4/star` (Poleski et al. 2021, `arXiv:2104.02079`) applies only to wide-orbit ($\sim 5$–$15\,\text{au}$) ice giants, not all separations; `0.35/star` is not stated in `arXiv:2601.03820` and must be explicitly derived from Moe & Kratter (`arXiv:1912.01699`) or removed; withdraw the $F_{\rm ej} = 0.82$–$0.95$ and `"model-independent"` claims, particularly as `arXiv:2601.03820` Sec. 4.3 explicitly notes that flybys or tides can raise $F_{\rm ej}$ well above $0.5$ for massive secondaries.

### Specific Changes Made

1. **Withdrew all three invalid claims:**
   - Removed Poleski et al.'s `1.4/star` as an all-separation bound-planet cap.
   - Removed the unattributed `0.35/star` figure previously attributed to `arXiv:2601.03820` (confirmed by direct text search that `2601.03820` cites Moe & Kratter qualitatively at line 653 without quoting `0.35/star`).
   - Removed the `"model-independent"` bound-survivor label and the invalid unconditional thresholds $F_{\rm ej} \ge 0.820$–$0.948$ (and removed the corresponding column from the dust-budget table).
2. **Corrected bound-planet budgets from directly opened primary sources (`verify.py` Section `B5`):**
   - Explicitly stated Poleski et al. (`arXiv:2104.02079` Table 2)'s exact scope: $N_{\rm tot}=1.39^{+0.92}_{-0.59}\,\text{star}^{-1}$ strictly for wide-orbit ($2<s<6$, $\approx 5$–$15\,\text{au}$) ice giants/giants ($10^{-4}<q<0.033$), not all separations or terrestrial/super-Earth masses.
   - Adopted the all-separation bound-planet inventory inside $a\lesssim 12\,\text{au}$ over $0.33$–$6660\,M_\oplus$ directly from `arXiv:2303.08280` Sec. 5: $f_{\rm wide}=1.1^{+0.6}_{-0.3}\,\text{star}^{-1}$ ($0.7$–$12\,\text{au}$, `arXiv:1612.03939`) plus $f_{\rm close}=2.5\pm 0.3\,\text{star}^{-1}$ ($a\lesssim 0.6$–$0.8\,\text{au}$, `arXiv:1902.01417`, `arXiv:1501.01623`), totaling **$f_{\rm bound}(a\lesssim 12\,\text{au})=3.6^{+0.7}_{-0.4}\,\text{star}^{-1}$**.
3. **Derived the binary close-planet survivor budget transparently from Moe & Kratter (2021, `arXiv:1912.01699`):**
   - Integrated `arXiv:1912.01699`'s continuous binary suppression factor $S_{\rm bin}(a_b)$ ($S_{10}=0.15^{+0.17}_{-0.12}$, $a_{\rm hi}=200^{+200}_{-120}\,\text{au}$) over `arXiv:2203.10066` Tables 1–2 and the Chabrier (2005) system IMF, obtaining $\langle S_{\rm bin}\rangle_{<200}=0.273\,[0.183,0.393]$ and $F_{\rm no\,pl}=0.180\,[0.150,0.203]$.
   - Using $n_{\rm field}=n_{\rm single}(1-F_{\rm no\,pl})$, derived **$N_{\rm close,in\,bin}(<0.8\,\text{au})=0.206\,[0.142,0.286]\,\text{star}^{-1}$** around $a_b<200\,\text{au}$ binary primaries, and (under the stated assumption that MK21's suppression curve extends across $a<12\,\text{au}$, supported by `arXiv:2506.18759`) **$N_{\rm in\,bin}(<12\,\text{au})=0.296\,[0.204,0.412]\,\text{star}^{-1}$** (explicitly noting secondary-star S-type orbits at most double this to $\lesssim 0.59\,\text{star}^{-1}$).
4. **Replaced with separation-matched conditional accounting incorporating `arXiv:2601.03820` Sec. 4.3 and Table 1:**
   - Explicitly cited `arXiv:2601.03820` Sec. 4.3 (line 409) on flybys/tides unbinding wide survivors around massive secondaries (raising $F_{\rm ej}\gg 0.5$) and `arXiv:2503.11597` on wide ($a\gtrsim 10$–$15\,\text{au}$) survivors registering as $\mu$FFPs.
   - Formulated the exact conditional inner-survivor identity $N_{\rm surv,in}(a\lesssim 12\,\text{au}) = (f_{\rm ret,in}/F_{\mu\rm FFP})\,N_{\mu\rm FFP}^{\rm GI}$ and applied it directly to `arXiv:2601.03820` Table 1 (`5/9` ejected + `2/9` wide P-type at $150$–$500\,\text{au}$ $\implies F_{\mu\rm FFP}=7/9=0.778$; `2/9` inner S-type at $3$–$6\,\text{au}$ $\implies f_{\rm ret,in}/F_{\mu\rm FFP}=2/7=0.286$), yielding $5.17\,[1.98,15.42]\,\text{star}^{-1}$ ($0.33$–$30\,M_\oplus$) or $1.82\,[0.74,3.43]\,\text{star}^{-1}$ ($1$–$30\,M_\oplus$) at $3$–$6\,\text{au}$.
   - Reported explicit conditional upper limits on $f_{\rm ret,in}/F_{\mu\rm FFP}$ against Suzuki+16/Sumi+23 snow-line ($1.1\,\text{star}^{-1}$: $\le 0.061$ / $\le 0.173$), Sumi+23 all-star total $<12\,\text{au}$ ($3.6\,\text{star}^{-1}$: $\le 0.199$ / $\le 0.565$), and MK21-suppressed binary $<12\,\text{au}$ ($0.296\,\text{star}^{-1}$: $\le 0.016$ / $\le 0.046$), with all caveats (destruction $f_{\rm dest}$, wide stripping, partial GI contribution) stated transparently.

---

## Request 3: Removal / Relabeling of the Claimed Formation-Channel Decomposition (`f_star`)

**Reviewer request:** Remove or clearly relabel the claimed formation-channel decomposition ($f_{\rm star}$), which only compares an extrapolated brown-dwarf power law with an extrapolated $\mu$FFP power law with "direct collapse" and "disk ejection" assigned by assumption rather than tested against spatial or multiplicity data.

### Specific Changes Made

1. **Completely removed the claimed five-regime formation-channel fraction table (`f_star`)** from `SOLUTION.md` (and removed the `f_star` channel-fraction computation from `verify.py` Section `C2`).
2. **Strictly relabeled the $M_{\rm cross}$ calculation** as an **empirical mass-function power-law intersection and IMF-baseline sensitivity diagnostic**, explicitly stating in both `SOLUTION.md` and `verify.py` that equating the extrapolated BD and $\mu$FFP power laws assigns formation channels by assumption and does *not* measure direct-collapse vs. disk-ejection fractions (while crediting `arXiv:2503.11597` Table 2 for prior point-estimate microlensing component integrals).
3. **Preserved and sharpened the genuinely observational contributions of Pillar C:**
   - Unbinned IC 348 Cycle 3 MLE substellar slopes ($\alpha_3=-0.168$ all, $-0.353$ confirmed) and Chabrier system-IMF underprediction ($23.4\times$ in $[1,5)\,M_{\rm Jup}$, $6.7\times$ in $[5,13)\,M_{\rm Jup}$, shifting empirical $M_{\rm cross}$ from $0.57$–$1.45\,M_{\rm Jup}$ up to $5.12\,M_{\rm Jup}$).
   - Resolution of the NGC 1333 vs. IC 348 $[1,4)\,M_{\rm Jup}$ cutoff tension ($P(0)=23.0\%$–$51.3\%$).
   - Exact Clopper–Pearson / Fisher multiplicity audit of `arXiv:2506.14380` (`0/80` 68% Jeffreys $1.22\%$ vs. 95% CP $4.51\%$) and Hut–Bahcall orbital-velocity / ionization survival analysis of all six observed wide young PMO binaries vs. post-NIRSpec ONC JuMBOs (`arXiv:2507.03679`, `arXiv:2507.11786`), paired with our new direct spatial halo test on real IC 348 Cycle 3 PMOs (Section `A3b`).
4. **Source hygiene:** Audited `## Sources` so every single listed paper (35 references) was directly opened from primary arXiv LaTeX/PostScript/PDF or Zenodo sources in this revision (removing `arXiv:2410.10406`, which was not opened, and adding all 12 newly opened primary references).
