# Revision 2 Summary for PC-000069 (GitHub Issue #11476)

This document addresses **Reviewer Request 1 (Revision Round 2)** on GitHub issue `#11476`, documents the stale-content audit of the live issue body and the pinned `PC-000069/README.md`, provides exact drop-in replacement text for every affected issue section, and records additional primary-source and mathematical audit refinements made to `SOLUTION.md`, `verify.py`, and `README.md`.

---

## 1. Response to Reviewer Request 1 (Synchronizing Issue #11476 & Pinned README)

### Audit of Stale and Truncated Content in Live Issue #11476 (and Pinned `README.md`)

Inspecting live issue `#11476` (updated `2026-12-29T13:39:28Z`) and its linked materials commit `8dde17012caa795e9907b72f9722a1b3fca47a7e` revealed **five** stale or truncated surfaces left behind after Revision 1:

1. **`### Which open part does this address?`** *(stale Round-0 text, truncated mid-word at 1,500 chars: `...from a time-depend`)* — still claims *"strict composition, calorimetric, diffuse-$\gamma$, and anisotropy/multiplicity exclusion bounds that rule out ordinary SNRs, rare Type IIb/IIn SNRs (for a Galactic-wide knee), unmixed hydrogen-depleted Wolf-Rayet accelerators (Cygnus X-3 inner-wind type), a radially uniform 200 kpc GWTS origin for the 0.34–3.3 PeV light knee, dense ($N_{\rm act}\ge 50$) steady populations"*, and quotes *"required $\gtrsim 20\times$ local diffusion suppression"*.
2. **`### Earlier submissions this builds on`** *(stale Round-0 text, truncated mid-sentence at 2,506 chars: `...pure double-power-law propagation origin of`)* — still quotes *"strict upper bound"*, $\eta_{{\rm He}/p,R}^{(2)}\in[0.100,0.236]$ ($\le 0.337$), $(n_{\rm He}/n_p)_{\rm src}\le 0.124/0.059$, $\le 11.5\text{--}18.7\%$, $+26.7\text{--}28.1\%$, $15\text{--}17\%$, $\xi_{\rm in}\le 0.413$, $\xi_{\rm out}\le 0.521$, $f_{\rm GWTS}\le 0.332$ ($5.9\sigma$), $20.6\text{--}44.2\times$, and *"strictly forcing local diffusion suppression $D_{\rm loc}(1.6\text{ PV})\le 2.11\times 10^{29}\text{ cm}^2\text{ s}^{-1}$"*.
3. **`### Result`** *(updated to Round-1 text, but truncated mid-word at 3,500 chars: `...Cygnus X-3's WN 4–6 inn`)* — cuts off Constraints 2, 3, 4, and the Synthesis completely on the GitHub issue page.
4. **`### Sources used`** *(stale Round-0 list, truncated mid-entry at item 14: `Phys. Rev. Lett. **115**, `)* — still contains removed entries (`arXiv:2305.17030`, Aguilar et al. 2015 He) and the obsolete arXiv mismatch warning for `arXiv:1811.00313` (which was already removed in Revision 1).
5. **Pinned `PC-000069/README.md`** *(57,181 bytes at `8dde17012caa795e9907b72f9722a1b3fca47a7e`)* — completely stale; still contains the entire Round-0 write-up (`Theorem 1–4`, mixed QGSJET-II-04/EPOS-LHC fits, $L_{p+{\rm He}}^{(2)}=6.53\times 10^{38}\text{ erg s}^{-1}$, $\xi_{\rm in}\le 0.413$, $\xi_{\rm out}\le 0.521$, $f_{\rm GWTS}\le 0.332$ at $5.9\sigma$, $D_{\rm loc}\le 2.11\times 10^{29}\text{ cm}^2\text{ s}^{-1}$, rare Type IIb/IIn and $N_{\rm act}\ge 50$ exclusions, and `arXiv:1811.00313`).

### Old (Live Issue #11476 / Pinned README) vs. New (Revised Submission) Summary Table

| Item / Claim | Stale Live Issue #11476 & Pinned `README.md` | Revised `SOLUTION.md` / `README.md` (Verified by `verify.py`) |
| :--- | :--- | :--- |
| Framing / wording | "strict" exclusions, "strictly forced", "Theorem 1–4" | Model-conditional `Constraint 1–4` |
| Component-2 $\eta_{{\rm He}/p,R}^{(2)}$ (EPOS-LHC) | $[0.100, 0.236]$ (box $\le 0.337$); mixed HIM fits | $[0.129, 0.233]$ ($0.214$ at $1\text{ PV}$; HIM $0.214\text{--}0.281$; box $\le 0.361$) |
| Source plasma $(n_{\rm He}/n_p)_{\rm src}$ | $[0.059, 0.124]$ kin. / $[0.025, 0.059]$ C17 | $[0.089, 0.135]$ kin. / $[0.032, 0.058]$ C17 (EPOS-LHC) |
| Unmixed WR p+He cap | $\le 11.5\text{--}18.7\%$ | $\le 11.7\%$ (EPOS) to $\le 19.8\text{--}20.5\%$ (SIBYLL/box); $0\%$ protons |
| Component-2 $L_{p+{\rm He}}^{(2)}$ ($\delta_h=1/3$, $\xi=1$) | $6.53\times 10^{38}\text{ erg s}^{-1}$ (broad band only) | $8.87\times 10^{38}$ (broad band); $5.07\times 10^{38}$ ($0.3\text{--}3.3\text{ PeV}$) |
| Rare Type IIb/IIn (Type II$^*$) SNRs | "strict" calorimetric exclusion ($3.6\text{--}19.8\times$ deficit) | **Exclusion withdrawn**; $1.07\text{--}1.34\times$ at $3\times 10^{51}\text{ erg}$, meets/exceeds at $10^{52}\text{ erg}$ II$^*$; **conditionally viable** |
| Diffuse $\gamma$-ray He boost (100 TeV) | $+26.7\text{--}28.1\%$ ($15\text{--}17\%$ tighter $\xi_{\rm in}$) | $+27.3\text{--}29.5\%$ ($16\text{--}18\%$ tighter $\xi_{\rm in}$) |
| Diffuse $\gamma$-ray $2\sigma$ caps (EPOS-LHC) | $\xi_{\rm in}\le 0.413$, $\xi_{\rm out}\le 0.521$ | **$\xi_{\rm in}\le 0.384$, $\xi_{\rm out}\le 0.480$** stat ($\le 0.535, \le 0.880$ stat+sys) |
| 200 kpc GWTS (`arXiv:2301.08902`) | $f_{\rm GWTS}\le 0.332$ ($5.9\sigma$ exclusion) | **Exclusion withdrawn**; actual Fig. 5 bump adds $<1.6\%$ in $30\text{--}200\text{ TeV}$ ($\Delta\alpha=+0.008$), **fully consistent** (post-knee $10\text{--}40\text{ PV}$) |
| Local diffusion bound ($R_c=1.5\text{ kpc}$) | "strictly forced" $D_{\rm loc}\le 2.11\times 10^{29}\text{ cm}^2\text{ s}^{-1}$ | Exact $4\times$ finite-cocoon bound $D_{\rm loc}\le 5.35\times 10^{28}\text{ cm}^2\text{ s}^{-1}$ ($\eta_D\ge 81.5$, $\delta\le 1.6\times 10^{-3}$; matches $D_{\rm Cyg}=5.25\times 10^{28}$) |
| Multiplicity ($N_{\rm act}\ge 50$) | "strict" exclusion of dense $N_{\rm act}\ge 50$ populations | **Geometry-dependent**: $0.5\text{ kpc}$ local cavity favors sparse $N_{\rm act}=3$ ($0.95\%\to 0\%$ at $N_{\rm act}\ge 50$), whereas $1.5\text{ kpc}$ local cavity peaks at **$N_{\rm act}=100$ ($5.68\%$)** |
| Stale `arXiv:1811.00313` warning | Present in Issue `### Sources used` and `README.md` | Removed completely; all 37 sources verified |

---

## 2. Exact Drop-In Replacement Text for GitHub Issue #11476

To prevent truncation by the GitHub issue field caps observed in `#11476` (1,500 chars for *Which open part*, 2,500 chars for *Earlier submissions*, 3,500 chars for *Result*), the corresponding sections of `SOLUTION.md` fit completely within those exact budgets (`1,473`, `2,315`, and `3,481` characters, respectively) with zero omitted headline results.

### Drop-in replacement for `### Which open part does this address?` (1,473 chars — verbatim `## Which open part` of `SOLUTION.md`)

PC-69 asks which Galactic accelerators supply cosmic rays near and above the ~3.5–4 PeV knee and whether their population and propagation match local data. Using LHAASO proton (`arXiv:2505.14447`), helium (`arXiv:2511.05013`), all-particle (`arXiv:2403.10010`), Cygnus Bubble (`arXiv:2310.10100`), and diffuse $\gamma$-ray (`arXiv:2305.05372`, `arXiv:2411.16021`) data, we establish four model-conditional constraints: (i) dual-crossover He/p inversion requiring H-rich source plasma across all three LHAASO hadronic models; (ii) matched-band B/C calorimetry at $\xi_{\rm gal}<1$ showing rare energetic Type IIb/IIn (II$^*$) SNRs are not excluded; (iii) p+He diffuse $\gamma$-ray caps plus verification that Mukhopadhyay et al.'s wind-modulated GWTS bump (`arXiv:2301.08902`) is consistent with KM2A to 1 PeV; and (iv) self-consistent two-zone diffusion proving a $4\times$ tighter finite-cocoon dipole bound and showing steady homogeneous transport fails while local suppression restores viability with geometry-dependent multiplicity.

Still open (NOT proved here):
1. Discriminating among the three conditionally viable H-rich classes (microquasars, compact YMSCs, rare Type IIn/II$^*$ SNRs) and identifying nearby knee source(s).
2. Whether $\gamma$/dipole tension reflects two-zone suppression, bursts, non-Fickian/vector-canceling transport (`arXiv:2611.20542`), or flatter B/C ($\delta_h\sim 0.2$).
3. Origin of 10–100 PeV heavy knees and ISM entrainment in WR jets.

### Drop-in replacement for `### Earlier submissions this builds on` (2,315 chars — verbatim `## Comparison with known results` of `SOLUTION.md`)

No other Physics Commons submissions exist for PC-69 (`PC-000069`) on `github.com/OpenRSI-Foundation/physics-commons` beyond issue `#11476` revised here. Relative to the published 2025–2026 literature:

1. **Beyond LHAASO Helium (`arXiv:2511.05013`) and Evoli (`arXiv:2610.28751`)**: Using verbatim Table 1 (`arXiv:2505.14447`) and Table S2 (`arXiv:2511.05013`) fits across all three consistent hadronic models—checked within $\le 4.3\%$ against binned Tables S5 and S3—we invert the dual p–He crossovers to show a rigidity-universal Component 2 requires H-rich solar/ISM plasma ($(n_{\rm He}/n_p)_{\rm src}\in[0.089,0.135]$ kinematic; $[0.032,0.058]$ with `arXiv:1704.08252`), conditionally capping unmixed WR donor winds (`arXiv:2512.16638`) at $0\%$ of protons and $\le 11.7\text{--}20.5\%$ of p+He.
2. **Beyond Espinosa Castro et al. (`arXiv:2506.06593`), Prévotat et al. (`arXiv:2507.10823`), and Mukhopadhyay et al. (`arXiv:2301.08902`)**: Adding `arXiv:2511.05013` helium boosts 100 TeV Component-2 emissivity by $+27.3\text{--}29.5\%$ and yields EPOS-LHC $2\sigma$ caps $\xi_{\rm in}\le 0.384$, $\xi_{\rm out}\le 0.480$ stat ($0.535, 0.880$ stat+sys; HIM/binned stat $\xi_{\rm in}\le 0.349\text{--}0.460$). We verify Mukhopadhyay et al.'s wind-modulated GWTS bump (`arXiv:2301.08902`, Fig. 5) adds $<1.6\%$ in 30–200 TeV and stays consistent with KM2A to 631 TeV, and show via matched-band (0.3–3.3 PeV) calorimetry at $\xi\in[0.384,0.480]$ that rare Type IIb/IIn (II$^*$) SNRs (`arXiv:2007.04294`) are not excluded ($1.07\text{--}1.34\times$ at $3\times 10^{51}$ erg; exceeding demand at $10^{52}$ erg).
3. **Beyond Kaci et al. (`arXiv:2510.01369`), Yue et al. (`arXiv:2601.17851`), and Liu (`arXiv:2611.20542`)**: Coupling p+He diffuse $\gamma$-rays with IceTop's 1.6 PeV dipole in homogeneous and self-consistent two-zone 3D halo transport shows steady homogeneous transport fails ($0/4{,}000$), proves a $4\times$ tighter finite-cocoon bound ($D_{\rm loc}\le 5.35\times 10^{28}$ cm$^2$/s at $R_c=1.5$ kpc, matching Cygnus Bubble `arXiv:2310.10100`), and shows geometry-dependent multiplicity (highest at $N_{\rm act}=100$, $5.68\%$, in a 1.5 kpc local cavity vs. sparse $N_{\rm act}=3$ in a 0.5 kpc cavity), leaving H-rich microquasars, compact YMSCs, and rare Type IIn/II$^*$ SNRs conditionally viable.

### Drop-in replacement for `### Result` (3,481 chars — verbatim `## Result` of `SOLUTION.md`)

Combining LHAASO all-particle (`2403.10010`), proton (`2505.14447`, Tab. 1), helium/proton (`2511.05013`, Tabs. S2, S3, S5), and diffuse $\gamma$ (`2305.05372`, `2411.16021`) data with AMS-02/DAMPE/B-C/Be-B and IceTop's 1.6 PeV dipole (`1603.01227`), we derive four model-conditional constraints across five PeVatron classes and all three LHAASO hadronic models (EPOS-LHC primary; QGSJET-II-04, SIBYLL 2.3d brackets):

1. **Dual-Crossover He/p Inversion (Constraint 1)**: For a rigidity-ordered two-population knee ($R_{h,{\rm He}}>R_{h,p}$), unbroken Component 1 gives an upper bound $\eta_{{\rm He}/p,R}^{(2)}=0.296$ (5–95% $[0.264,0.333]$, max $0.361$; 1,123 models). EPOS-LHC DBPL fits over $R_{c1}\in[0.3\,{\rm PV},\infty)$ yield $\eta_{{\rm He}/p,R}^{(2)}\in[0.129,0.233]$ ($0.214$ at 1 PV; $0.240$ QGSJET, $0.281$ SIBYLL; $\le 4.3\%$ vs. binned Tables S5/S3), giving H-rich solar/ISM plasma: $(n_{\rm He}/n_p)_{\rm src}\in[0.089,0.135]$ kinematic ($[0.032,0.058]$ with $(A/Z)^2$ enhancement, `1704.08252`). Unmixed WR winds (`2512.16638`) supply 0% of protons and $\le 11.7$–$20.5\%$ of p+He ($\le 39.5\%$ zero-He cap) unless entraining ISM.

2. **Matched-Band B/C Calorimetry (Constraint 2)**: Thin-disk B/C cancellation ($\delta_h=1/3$, EPOS-LHC) gives $L_{p+{\rm He}}^{(2)}=8.87\times 10^{38}\xi_{\rm gal}$ erg/s (broad band) and $5.07\times 10^{38}\xi_{\rm gal}=(1.95$–$2.44)\times 10^{38}$ erg/s in matched 0.3–3.3 PeV at $\xi\in[0.384,0.480]$. **Rare Type IIb/IIn (II$^*$) SNRs are not excluded**: $3\times 10^{51}$ erg ($1.82\times 10^{38}$) falls short by only 1.07–1.34×, and $10^{52}$ erg II$^*$ (`2007.04294`, $5.06\times 10^{38}$–$1.11\times 10^{39}$) meets/exceeds demand; compact YMSCs ($2.40\times 10^{38}$, 0.98–1.23× demand) and $N_{\rm act}\sim 10$ H-rich microquasars ($2.08\times 10^{38}$–$1.60\times 10^{39}$) also suffice.

3. **p+He Diffuse $\gamma$-Rays & Actual GWTS (Constraint 3)**: LHAASO helium boosts 100 TeV Component-2 emissivity by +27.3–29.5%; $\xi_{\rm gal}=1$ yields $\alpha_\gamma=-2.66$ to $-2.69$ vs. KM2A $-2.99$ (7.5–8.4$\sigma$ stat / 3.7–4.2$\sigma$ stat+sys inner), requiring EPOS-LHC $2\sigma$ $\xi_{\rm in}\le 0.384$, $\xi_{\rm out}\le 0.480$ stat ($\le 0.535, 0.880$ stat+sys; HIM/binned stat $\xi_{\rm in}\le 0.349$–$0.460$). The wind-modulated GWTS bump (`2301.08902`, Fig. 5) adds $<1.6\%$ in 30–200 TeV ($\Delta\alpha=+0.008$) and is **consistent** as a post-knee (10–40 PV) component.

4. **Diffuse-$\gamma$ vs. Dipole & Two-Zone Transport (Constraint 4)**: Steady homogeneous isotropic (0/4,000) and anisotropic ($\le 1$/4,000) transport fail. A finite source cocoon enforces a 4× tighter bound $\delta_{\min}=f_2\frac{12(1-\eta_D^{-1})D_{\rm loc}}{c R_c}$, requiring $D_{\rm loc}\le 5.35\times 10^{28}$ cm$^2$/s ($\eta_D\ge 81.5$) at $R_c=1.5$ kpc for $\delta\le 1.6\times 10^{-3}$ (matching $D_{\rm Cyg}=5.25\times 10^{28}$, `2310.10100`). Self-consistent two-zone MC yields **geometry-dependent multiplicity**: a 0.5 kpc cavity favors $N_{\rm act}=3$ (0.95% $\to$ 0% at $N_{\rm act}\ge 50$), whereas a 1.5 kpc cavity peaks at $N_{\rm act}=100$ (5.68%); dilute $D_{\rm Cyg}$ cocoons ($N_{\rm act}=3$–20) give 0.40–2.73% unmasked (0.70–5.88% masked).

**Synthesis**: **H-rich microquasars**, **ISM-dominated compact YMSCs**, and **rare Type IIn/II$^*$ SNRs** remain conditionally viable for the 0.34–3.3 PeV knee; ordinary SNRs and unmixed WR winds are disfavored for the proton knee; steady homogeneous transport fails.

### Note on `### Sources used` and `### Materials` (`README.md`)
- **`### Sources used`**: Replace with the verified 37-entry `## Sources` list in `submission/SOLUTION.md` (removing `arXiv:2305.17030`, Aguilar et al. 2015 He, and the obsolete `arXiv:1811.00313` mismatch banner).
- **`PC-000069/README.md`**: Replace the stale 57 KB Round-0 `README.md` at repository root with the clean `README.md` supplied in this submission directory (which summarizes only the verified Revision-2 numbers and points to `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and `verify_output.txt`).

---

## 3. Additional Deep-Audit Refinements in `SOLUTION.md` and `verify.py` (Revision 2)

A full line-by-line audit of `SOLUTION.md`, `verify.py`, and all 37 downloaded primary sources caught and fixed the following remaining subtle issues from Revision 1:

1. **`arXiv:2511.05013` Supplement table numbering**: Direct inspection of `2511.05013/supplement.tex` (compiled via `\input{supplement.tex}` with `\renewcommand{\thetable}{S\arabic{table}}`) confirmed that **Table S4** (`tab:sys_he`) is the systematic-uncertainty table, whereas the iteratively updated 19-bin proton spectrum is **Table S5** (`tab:proton`). All `Table S4` / `Tables S2–S4` / `Tables S4/S3` references across `SOLUTION.md` and `verify.py` were corrected to **Table S5** (`Tables S2, S3, and S5` / `Tables S5 and S3`). All $19\times 3\times 2=114$ flux values in `TAB_P` and `TAB_HE` match `supplement.tex` to machine precision ($\le 2.6\times 10^{-16}$).
2. **Compact YMSC inverted supply/demand wording**: Revision 1 wrote that compact YMSCs supply `$2.40\times 10^{38}\text{ erg s}^{-1}$ ($0.81\text{--}1.02\times$ demand)` when `0.81–1.02×` was actually `demand / supply` (`1.95e38/2.40e38 = 0.81`, `2.44e38/2.40e38 = 1.02`). Corrected everywhere to `$0.98\text{--}1.23\times$ demand` (i.e., `demand/supply = 0.81–1.02×`), and updated `verify.py` to print both ratios explicitly.
3. **Model IIb unmasked $P(\mathrm{BOTH})$ range for $N_{\rm act}=3\text{--}20$**: Revision 1's `## Result` cited `0.40–2.93%` for dilute $N_{\rm act}=3\text{--}20$, conflating the $N_{\rm act}=50$ unmasked peak (`2.93%`) with the $N_{\rm act}=3\text{--}20$ range (`0.40–2.73%`). Corrected to `0.40–2.73%` for $N_{\rm act}=3\text{--}20$ (peaking at `2.93%` at $N_{\rm act}=50$).
4. **DBPL vs. binned Tables S5/S3 $\eta_{{\rm He}/p,R}^{(2)}$ precision & outer-Galaxy sigmas**:
   - Exact DBPL vs. binned S5/S3 differences at $R_{c1}=1.0\text{ PV}$ are `+1.08%` (EPOS-LHC), `+2.32%` (QGSJET-II-04), and `-4.21%` (SIBYLL 2.3d); updated `$\le 4\%$` to `$\le 4.3\%$` (max `4.21%`) and added an explicit print/assert in `verify.py`.
   - Printed outer-Galaxy $\xi_{\rm gal}=1$ tensions explicitly in `verify.py` (`4.4–4.9σ` stat-only, `2.2–2.4σ` stat+sys across $R_{c1}$) and updated `SOLUTION.md` (`4.4–4.8σ` $\to$ `4.4–4.9σ`).
5. **Mathematical & citation precision**:
   - Section 1.2: distinguished the pre-cutoff Component-1 normalization ratio $r_{E,0}^{(1)}(E_{h,p})\equiv A_{{\rm He},1}/A_{p1}$ (matching `r1` in `verify.py`) from the post-cutoff flux ratio for finite $R_{c1}$.
   - Section 2: explicitly stated the broad-band integration windows ($0.1\text{--}30\text{ PeV}$ for p, $0.1\text{--}50\text{ PeV}$ for He).
   - Section 4.1 & 4.3: explicitly noted $\eta_D>2$ for the interior cocoon minimum $r_*<R_c$ and the exact $(\eta_D-1)R_c/(2H)\approx \eta_D R_c/(2H)$ cocoon diffuse-$\gamma$ load factor.
   - Cygnus X-3 donor description aligned verbatim to `arXiv:2512.16638` (*helium-rich Wolf-Rayet donor wind*, without attributing the `WN 4–6` spectral subtype directly to `2512.16638`).
   - Updated Crossref-verified journal citations in `## Sources` (`arXiv:2601.17851` $\to$ *Astrophys. J.* **998**, 264 (2026); `arXiv:2611.20542` $\to$ *Mod. Phys. Lett. A*, 2730001 (2026); full page ranges for `2102.09217` and `2211.11625`), and removed Revision-1 meta-labels (`(REQUEST 2 FIX)`) from `verify.py` stdout.

---

## 4. Verification Status

`python3 -W error -I submission/verify.py` completes cleanly with exit code `0`, zero warnings, deterministic seed `2026`, runtime `82.41 s`, and all quantitative checks and assertions passing.
