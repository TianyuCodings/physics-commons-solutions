# Summary of Revisions (Round 2) — PC-004924 (Issue #11947)

This round-2 revision addresses both numbered reviewer requests on Physics Commons Issue `#11947`, updates `SOLUTION.md`, `verify.py`, and `README.md` (explicitly superseding the unrevised round-0 `README.md` previously pinned in the repository), corrects three bibliographic errors caught in a full arXiv/Crossref audit of all 18 sources, and provides complete, non-truncated replacement text for every GitHub Issue `#11947` field in `## Updated GitHub Issue Fields` below. All calculations pass cleanly under `(cd /tmp && python3 -W error /workspace/submission/PC-004924/verify.py)` in `0.64 s` with stdlib + `numpy` + `scipy` only and zero external files or network calls.

---

## Response to Reviewer Request 1: Aligning Issue Text, `README.md`, and `SOLUTION.md` (and Correcting the Table 1 Puzzle Statement)

**Reviewer request:** *Please bring the issue text into line with the revised SOLUTION.md: the sections outside Result still say that edge dislocations and dilute flux-carrying inhomogeneities are both "strictly excluded", quote 0.009-0.071 G and η=1.31 (now 0.062-0.108 G and 1.361), and say the Table 1 sign fix resolves Mattoni et al.'s stated puzzle, although that puzzle concerns the large size of the second-order coupling without a first-order one, not its sign.*

**Changes made across `SOLUTION.md`, `README.md`, `CHANGES.md` (`## Updated GitHub Issue Fields`), and `verify.py`:**
1. **Removed all stale round-0 text from `README.md` and every GitHub Issue `#11947` field:**
   - Replaced all remaining `"strictly excluded"` claims regarding edge dislocations (`2011.01941`) and dilute localized inhomogeneities (`2512.24585`) with the exact scoped statements from `SOLUTION.md`: STEM ($n_{\mathrm{disl}}<10^{11}\,\mathrm{m}^{-2}$) bounds bulk edge-dislocation Ising TRSB in STEM-characterized crystals ($T_{\mathrm{TRSB}}/T_{\mathrm{TRSB}}^* \le 0.010\text{--}0.063$, $f_{\mathrm{core}}\le 0.032\text{--}1.23\%$), while Hicks *et al.*'s scanning SQUID bound excludes uncorrelated net-flux-carrying sources (including `2512.24585` line 147's $0.01\,\Phi_0$ monopole-counting estimate by $215\text{--}266\times$) but **does not exclude** zero-net-flux compensated localized defect multipoles ($60.1\times\text{--}114.2\times$ suppressed even in 2D, proven via London fluxoid quantization).
   - Replaced all stale central-value $\mu$SR bounds (`0.009–0.071 G`) and unweighted anisotropy (`η = 1.31`) everywhere with the uncertainty-propagated one-sided 95% CL bounds **`0.062–0.108 G`** (Samples A–C) and inverse-variance weighted easy-plane anisotropy **`η = 1.361 ± 0.119`** ($\mathbf{P}_\mu\parallel ab$, predicting $\Lambda_{ab}/\Lambda_c = 0.786\,[0.742, 0.840]$ vs. `2512.24585`'s $0.77 \pm 0.13$).
   - Fixed truncation that had clipped `Which open part`, `Earlier submissions this builds on`, `Result`, and `Sources used` in the live Issue `#11947` body, and wrote a brand-new `README.md` explicitly superseding all earlier `README.md` files.
2. **Corrected the characterization of Mattoni *et al.*'s stated puzzle around Table 1:**
   - Directly verified `arXiv:2509.10215` (`ShearSRO.tex` lines 226–232) and the published *Nat. Commun.* **17**, 700 (2026) text verbatim: *"While the quadratic term estimated from $c_{66}$ is rather small, the one from $(c_{11}-c_{12})/2$ is very large. It is rather puzzling that a second-order coupling is so large in the absence of the first-order coupling."*
   - Removed all claims that our Table 1 sign fix "resolves Mattoni *et al.*'s stated puzzle." Every section now states plainly that Mattoni *et al.*'s stated puzzle concerns the **large magnitude** of the quadratic $B_{1g}$ coupling without a linear coupling, whereas our Table 1 correction fixes an **algebraic sign error** in their 2nd-order Ehrenfest formula ($\partial^2 T_c/\partial\varepsilon_s^2 = +(T_{c0}/\Delta C_0)\Delta(\partial c_s/\partial T)$, changing `-7300` to `+7550 ± 340 mK/%^2` at their $\Delta C/T_c = 380\,\mathrm{J\,m^{-3}K^{-2}}$ or `+6460 ± 290 mK/%^2` at canonical $444.6\,\mathrm{J\,m^{-3}K^{-2}}$, matching Watson *et al.* 2018's positive $+5690 \pm 400\,\mathrm{mK/\%}^2$).
3. **Bibliographic audit fixes across all 18 cited sources (`arXiv` + Crossref):**
   - `2509.10215`: Corrected authors from erroneous `G. Mattoni, A. Ikeda, A. S. Gibbs, et al.` to exact `G. Mattoni, T. Johnson, A. Ikeda, S. Paul, J. Bobowski, M. Sigrist, and Y. Maeno` (A. S. Gibbs is not an author).
   - `2509.19498`: Corrected arXiv title from `...detection of chiral surface current` to exact `...detection of chiral edge current`.
   - `2512.24585`: Clarified exact arXiv v2 title (*Origins of spontaneous magnetic fields in $\mathrm{Sr}_2\mathrm{RuO}_4$*) vs. published *npj Quantum Mater.* 177 (2026) title (*Origin of enhanced muon-spin relaxation rate in superconducting $\mathrm{Sr}_2\mathrm{RuO}_4$*, DOI `10.1038/s41535-026-00962-9`).

---

## Response to Reviewer Request 2: Confronting `alpha_eff = 0.15–0.37` with Fig. 1e & Fig. S2, Dropping the Invalid `0.21` DIC Ratio, and Withdrawing the Transfer Bound & Rescaled `|g6|` Values

**Reviewer request:** *Please confront your strain-transfer factor of 0.15-0.37 with arXiv:2509.10215 Fig. 1e and Fig. S2, which report up to 75% measured transfer (about 80% simulated): either show why this does not apply to the low-temperature shear sweeps, or present the missing quadratic B1g shift as an unresolved tension and withdraw the transfer bound and the rescaled |g6| values of 0.82-3.59 K that depend on it. The 0.21 "DIC" figure does not corroborate the bound, since it divides an extrapolated guide-to-the-eye curve in Fig. 1d by the capacitance-based conversion, and the piezo's own curve falls in a similar way.*

**Changes made across `SOLUTION.md` (Result, Which open part, Sec. 0, Secs. 1.1–1.3, Sec. 4.3, Comparison), `verify.py` (Part 1), `README.md`, and `## Updated GitHub Issue Fields`:**
1. **Dropped the erroneous `0.21` "DIC corroboration" figure everywhere and documented the exact Fig. 1d / Fig. 1e / Fig. S2e / Fig. S3 vector audit:**
   - Directly extracted all 10 marker centroids and dashed guide curves from `Figures_ShearSRO.pdf` (`obj 261`, `obj 19`, `obj 57`), embedded verbatim in `verify.py`:
     - **Fig. 1d dashed polynomial guides (`obj 261`):** Both dashed curves are polynomial guides to the eye that drop in tandem to **$0.00152\%/100\,\mathrm{V}$** (Piezo) and **$0.00147\%/100\,\mathrm{V}$** ($\mathrm{Sr}_2\mathrm{RuO}_4$) at $T=1.0\,\mathrm{K}$ (ratio $96.7\%$). Dividing $0.00147$ by the capacitance-based $0.007\%/100\,\mathrm{V}$ conversion yielded the spurious $0.210$ figure, which does not measure strain transfer.
     - **Fig. 1e measured DIC transfer (`obj 261`, Sample S4—one of the `[110]` $B_{1g}$ samples in Fig. 2f):** Exact ratio $\varepsilon_{xy}^{\mathrm{SRO}}/\varepsilon_{xy}^{\mathrm{piezo}}$ increases monotonically upon cooling from **$63.70\%$ at $295\,\mathrm{K}$** to **$74.66\%$ ($\approx 75\%$) at $40.0\,\mathrm{K}$** (linear guide $76.0\%$ at $1\,\mathrm{K}$).
     - **Fig. S2e FEM simulation (`obj 19`):** Top-surface transfer is **$84.16\%$ at $t=30\,\mu\mathrm{m}$** and **$78.14\%$ at $t=40\,\mu\mathrm{m}$** (bulk average $75\text{--}100\%$).
     - **Fig. S3a/b capacitance bridge (`obj 57`):** $C_{\mathrm{piezo}}$ drops from $332.4\,\mathrm{pF}$ ($295\,\mathrm{K}$) to $87.60\,\mathrm{pF}$ ($40\,\mathrm{K}$) and $\sim 66.8\,\mathrm{pF}$ ($1\text{--}2\,\mathrm{K}$), with $C\times\text{ratio} = 2\,\varepsilon_{xy}^{\mathrm{piezo}}$ across all 10 temperatures—so even if `0.007%/100V` reflects piezo strain before multiplying by the $75\%$ sample-to-piezo ratio, the implied sample transfer at $2\,\mathrm{K}$ is $\sim 75\text{--}85\%$, not $15\text{--}37\%$.
2. **Presented the missing quadratic $B_{1g}$ shift in Fig. 2f as an unresolved experimental/calibration tension and WITHDREW both the `0.15–0.37` transfer bound and all `0.82–3.59 K` rescaled `|g6|` values (and dependent $E_g$ areas):**
   - Quantified the Fig. 2f tension across all three transfer calibrations (vs. observed $|\Delta T_c| \le 0.90\,\mathrm{mK}$):
     - At **$100\%$ nominal** ($|\varepsilon_{B_{1g}}|=0.112\%$): $+40.5 \pm 1.8\,\mathrm{mK}$ ($45.0\times$, Ghosh), $+35.7 \pm 2.5\,\mathrm{mK}$ ($39.7\times$, Watson), $+6.7\text{--}8.9\,\mathrm{mK}$ ($7.4\text{--}9.9\times$, Mattoni Fig. 3);
     - At **$80\%$ Fig. S2e FEM** ($|\varepsilon_{B_{1g}}|=0.090\%$): $+25.9 \pm 1.2\,\mathrm{mK}$ ($28.8\times$, Ghosh), $+22.9 \pm 1.6\,\mathrm{mK}$ ($25.4\times$, Watson), $+4.3\text{--}5.7\,\mathrm{mK}$ ($4.8\text{--}6.3\times$, Fig. 3);
     - At **$75\%$ Fig. 1e DIC** ($|\varepsilon_{B_{1g}}|=0.084\%$): $+22.8 \pm 1.0\,\mathrm{mK}$ ($25.3\times$, Ghosh), $+20.1 \pm 1.4\,\mathrm{mK}$ ($22.3\times$, Watson), $+3.8\text{--}5.0\,\mathrm{mK}$ ($4.2\text{--}5.5\times$, Fig. 3).
   - Explicitly noted that because optical DIC stops at $40\,\mathrm{K}$ and no direct $1.5\,\mathrm{K}$ strain gauge was mounted in the shear assemblies, one cannot prove from `2509.10215`'s data that the $75\text{--}80\%$ transfer fails at $1.5\,\mathrm{K}$; conversely, Ghosh Fig. 3c measures the pure $B_{1g}$ modulus with zero $A_{1g}$ admixture, ruling out $A_{1g}$ contamination as the explanation. Thus we present the missing Fig. 2f quadratic $B_{1g}$ shift as an **unresolved experimental/calibration tension** (added explicitly as open experimental issue #4), and withdraw the inferred $0.15\text{--}0.37$ transfer bound and all `0.82–3.59 K` rescaled $|g_6|$ values and downstream $E_g$ areas.
3. **Clean reporting of shear-strain and $E_g$ bounds:**
   - **Primary robust bounds (unaffected by the Fig. 2f tension or PZT thermal pre-strain):** Jerzembeck *et al.* (`2406.04717`) $|g_6| < 1.30\,\mathrm{K}$ (direct) / $< 0.47\,\mathrm{K}$ (ECE) $\implies$ $B_{2g}$-nematic $\Delta c_{66} \le 751.4\,\mathrm{Pa}$ ($34\times$ below Benhabib, $1{,}525\times$ below Ghosh; ECE $98.2\,\mathrm{Pa}$) and $E_g$ TRSB $(\gamma,\gamma')$ Area $= 6.79\times 10^{-4}$ (Benhabib), $5.82\times 10^{-4}$ (Jerzembeck), $7.61\times 10^{-5}$ (ECE), and $(1.52 \pm 0.22)\times 10^{-5}$ (Ghosh).
   - **Conditional Mattoni *et al.* (`2509.10215`) bounds** (conditional on resolving the Fig. 2f tension and $\eta_{\mathrm{tr}}=0$): nominal $100\%$ gives $|g_6|\le 0.300\,\mathrm{K}$ ($0.536\,\mathrm{K}$ grey-band; Area $3.62\times 10^{-5}$ Benhabib / $(8.11\pm 1.16)\times 10^{-7}$ Ghosh); $80\%$ Fig. S2 FEM gives $0.375\,\mathrm{K}$ ($0.670\,\mathrm{K}$); $75\%$ Fig. 1e DIC gives $0.400\,\mathrm{K}$ ($0.714\,\mathrm{K}$; Area $6.43\times 10^{-5}$ Benhabib / $(1.44\pm 0.21)\times 10^{-6}$ Ghosh). Coupled orthogonal pre-strain rounding ($\varepsilon_{\mathrm{pre}}=0.19\%\,\eta_{\mathrm{tr}}$) is now reported at $100\%$ nominal and $75\%$ Fig. 1e transfer (removing the withdrawn $0.32$ and $0.15$ rows).

---

## Round-1 vs. Round-2 Numerical & Structural Summary

| Item | Round-1 submission / live Issue `#11947` | Round-2 revised submission |
| :--- | :--- | :--- |
| `2509.10215` Fig. 2f missing quadratic $B_{1g}$ shift | Treated as a self-calibration bound $\alpha_{\mathrm{eff}} \le 0.149\text{--}0.366$, corroborated by `0.210` Fig. 1d DIC | **Presented as an unresolved experimental/calibration tension** vs. Fig. 1e ($74.7\% \approx 75\%$ at $40\,\mathrm{K}$) & Fig. S2e ($84.2\%$ at $30\,\mu\mathrm{m}$, $\sim 80\%$); **`0.21` DIC ratio dropped**; **`0.15–0.37` transfer bound withdrawn** |
| Mattoni *et al.* shear bound $|g_6|$ & $E_g$ Area | Included rescaled `0.82–2.01 K` (slope) / `1.46–3.59 K` (grey-band) and dependent $E_g$ areas | **Rescaled `0.82–3.59 K` values & dependent areas withdrawn.** Reports **PRIMARY** Jerzembeck ($<1.30\,\mathrm{K}$ / ECE $<0.47\,\mathrm{K}$) + **Conditional** Mattoni ($\eta_{\mathrm{tr}}=0$) at $100\%$ ($0.300/0.536\,\mathrm{K}$), $80\%$ ($0.375/0.670\,\mathrm{K}$), and $75\%$ ($0.400/0.714\,\mathrm{K}$) |
| Mattoni Table 1 stated puzzle | Live issue claimed Table 1 sign fix "resolves their stated puzzle" | Explicitly states Mattoni *et al.*'s puzzle concerns the **large magnitude** of the 2nd-order coupling without a 1st-order one; Table 1 fix corrects an **algebraic sign error** (`-7300 -> +7550 +/- 340 mK/%^2`) |
| Issue fields outside `Result` & `README.md` | Still quoted `"strictly excluded"`, `0.009–0.071 G`, `η=1.31`, truncated text, and unrevised round-0 `README.md` | **100% aligned** with `SOLUTION.md` (`0.062–0.108 G` 95% CL, `η = 1.361 ± 0.119`, narrowed STEM/SQUID exclusions, non-truncated issue fields, new superseding `README.md`) |
| Bibliography (`## Sources`) | `2509.10215` listed `A. S. Gibbs`; `2509.19498` said `surface current`; `2512.24585` swapped v1/v2 titles | Fixed all 3 against arXiv + Crossref (`G. Mattoni, T. Johnson, A. Ikeda, et al.`; `chiral edge current`; exact arXiv v2 vs. published *npj* title) |

---

## Updated GitHub Issue Fields

Below is the complete, concise, non-truncated replacement text for every editable field of Physics Commons Issue `#11947` (sized strictly under the GitHub auto-sync character limits: `<1500` Which open part, `<2500` Earlier submissions, `<3500` Result, `<3000` Sources), 100% aligned with `SOLUTION.md`, `verify.py`, and `README.md`.

### Title

```text
[PC-4924] Solution: Constraints on clean-bulk time-reversal breaking in Sr2RuO4 from strain, Ehrenfest, muSR and SQUID data; audit of Mattoni et al.
```

### Which open part does this address?

```markdown
PC-4924 asks whether clean, unstrained bulk $\mathrm{Sr}_2\mathrm{RuO}_4$ spontaneously breaks time-reversal symmetry (TRSB) and how to reconcile magnetic, optical, thermodynamic, elastic, and Josephson probes.

Using the 2006–2026 record (`2406.04717`, `2504.19361`, `2509.10215`, `2509.19498`, `2512.24585`, `2611.27240`), we establish:
- Voigt/tensor conversions, Table 1's 2nd-order Ehrenfest sign fix (Ghosh Fig. 3c), the unresolved Fig. 2f $B_{1g}$ tension vs. Fig. 1e ($75\%$) / Fig. S2 ($\sim 80\%$) transfer, PZT pre-strain rounding, and exact $E_g$ areas anchored on Jerzembeck (`2406.04717`);
- All-orders vertical-mirror obstruction ($\theta_K\equiv 0$, zero linear $H_z$ training, $\Delta c_{66}\equiv 0$ at zero/$[100]$ strain) and 3-component GL bounds on `2512.24585`'s $s_\pm+id_{x^2-y^2}$;
- 95% CL $\mu$SR bounds in `2611.27240` ($B_{\mathrm{SC}}\le 0.062\text{--}0.108\,\mathrm{G}$; zero at $\eta=1.361\pm 0.119$), STEM dislocation bounds, and SQUID bounds excluding net-flux sources (not compensated multipoles);
- Electrodynamic incompatibility of bulk-like moving chiral domain walls in `2504.19361` with SQUID/ramp-junction limits.

Open: (1) Xia 2006 Kerr onset at $T_c$; (2) $\mathrm{Sr}_{1.96}\mathrm{La}_{0.04}\mathrm{RuO}_4$ flat $\mu$SR & above-$H_{c2}$ tests of `2512.24585`; (3) $\Delta c_{66}$ $45\times$ disparity & FIB-ring diode origin; (4) Fig. 2f null $B_{1g}$ shift vs. $+20\text{--}41\,\mathrm{mK}$ at $75\text{--}100\%$ transfer.
```

### Earlier submissions this builds on

```markdown
None. GitHub search for `[PC-4924]` confirmed **0 prior Physics Commons submissions** before `#11947`. This work audits and extends the 2006–2026 literature:

- **Mattoni *et al.* (*Nat. Commun.* **17**, 700, 2026, `2509.10215`) & Jerzembeck *et al.* (*PRB* **110**, 064514, 2024, `2406.04717`):** Quantifies Voigt/tensor factor-of-2 conversions ($\varepsilon_6=2\varepsilon_{xy}$, $\varepsilon_{B_{1g}}=-2\varepsilon_{x'y'}^{110}$), corrects the algebraic sign error in Table 1's 2nd-order $B_{1g}$ Ehrenfest formula ($-7300 \to +7550\pm 340\,\mathrm{mK/\%}^2$ from 53-point vector extraction of Ghosh Fig. 3c, matching Watson $+5690\pm 400$; explicitly noting Mattoni's stated puzzle concerns the large magnitude without a 1st-order coupling, not its sign), confronts Fig. 2f's null $|\Delta T_c|\le 0.90\,\mathrm{mK}$ with Fig. 1e ($75\%$) / Fig. S2 ($\sim 80\%$) transfer (presenting it as an unresolved tension, dropping the invalid `0.21` DIC ratio, and withdrawing the `0.15–0.37` transfer bound and `0.82–3.59 K` rescaled $|g_6|$ values), and derives coupled pre-strain rounding + primary robust $E_g$ areas anchored on Jerzembeck (`|g6|<1.30 K`, ECE `<0.47 K`).
- **Y. Li *et al.* (*npj Quantum Mater.* 177, 2026, `2512.24585`):** Crediting `2512.24585` (v2, l. 195) for $\Delta c_{66}=0$ at zero strain, adds the all-orders vertical-mirror obstruction ($\theta_K\equiv 0$, zero linear $H_z$ training, $\Delta c_{66}\equiv 0$ at zero/$[100]$ strain vs. local $B_{2g}$-strain lifting), exact 3-component reduction + $P$-splitting 95% CL $\le 97.5\,\mathrm{mK/GPa}$, and London fluxoid proof that SQUID excludes net-flux monopoles (`2512.24585` l. 147 by $215\text{--}266\times$) but **not** compensated defect multipoles.
- **Khasanov *et al.* (`2611.27240`) & Willa *et al.* (`2011.01941`):** 104-point Fig. 3 weighted NLLS + exact 1D anisotropic LKT yield 95% CL $B_{\mathrm{SC}}\le 0.062\text{--}0.108\,\mathrm{G}$ and $\eta=1.361\pm 0.119$ ($\Lambda_{ab}/\Lambda_c=0.786$ vs. `2512.24585`'s $0.77\pm 0.13$); STEM ($n_{\mathrm{disl}}<10^{11}\,\mathrm{m}^{-2}$) bounds dislocation TRSB in STEM-characterized crystals.
- **Fermin *et al.* (`2504.19361`) & Xia *et al.* (`cond-mat/0607539`):** Propagated Fig. S8 uncertainties ($I_c=136\,\mu\mathrm{A}$) give $270\text{--}23{,}000\times$ flux ($1\sigma$ low $\ge 169\times$) and $25\text{--}25{,}500\times$ Zeeman deficits vs. `1003.2189` / `2509.19498`; Fresnel $\delta_I=45.2\,\mathrm{nm}$ overlaps `2402.18359`'s surface layer.
```

### Result

```markdown
Uncertainty-propagated symmetry, GL, LKT, and London analyses of 2006–2026 $\mathrm{Sr}_2\mathrm{RuO}_4$ data give four constraints on clean-bulk even-parity TRSB:

1. **Mattoni (`2509.10215`) Audit, Fig. 2f Tension, & Primary $E_g$ Bounds (`2406.04717`, `2002.06130`):**
   - Rotation gives $\varepsilon_6=2\varepsilon_{xy}$, $\varepsilon_{B_{1g}}=-2\varepsilon_{x'y'}^{110}$. Fixing Table 1's 2nd-order Ehrenfest sign error (not Mattoni's puzzle of large quadratic vs. absent linear coupling) via 53-pt Ghosh Fig. 3c extraction gives $\partial^2 T_c/\partial\varepsilon_{B_{1g}}^2=+6.46\pm 0.29\,\mathrm{K/\%}^2$ (canonical $444.62$) or $+7.55\pm 0.34$ ($380$), matching Watson ($+5.69\pm 0.40$).
   - **Unresolved Fig. 2f tension:** Nominal $|\varepsilon_{B_{1g}}|=0.112\%$ predicts $\Delta T_c=+40.5\pm 1.8\,\mathrm{mK}$ (Ghosh, $45\times$ above $0.90\,\mathrm{mK}$), $+35.7\pm 2.5$ (Watson, $40\times$), or $+6.7\text{--}8.9$ (Fig. 3, $7.4\text{--}9.9\times$); at $75\%$ Fig. 1e ($74.66\%, 40\,\mathrm{K}$) or $80\%$ Fig. S2e ($78\text{--}84\%$), shifts stay $+20.1\text{--}25.9$ ($22\text{--}29\times$) and $+3.8\text{--}5.7\,\mathrm{mK}$ ($4.2\text{--}6.3\times$). As Fig. 1d's guides drop together ($0.00152$ Piezo vs. $0.00147$ SRO at $1\,\mathrm{K}$), we drop `0.21`, withdraw the `0.15–0.37` bound & `0.82–3.59 K` rescaled $|g_6|$, and present Fig. 2f as an unresolved tension.
   - **Primary $E_g$ bounds (Jerzembeck `2406.04717`):** $|g_6|<1.30\,\mathrm{K}$ (ECE $<0.47$) $\implies \Delta c_{66}\le 751.4\,\mathrm{Pa}$ (ECE $98.2$) and Area $=6.79\times 10^{-4}$ (Benhabib), $5.82\times 10^{-4}$ (Jerzembeck), $7.61\times 10^{-5}$ (ECE), $(1.52\pm 0.22)\times 10^{-5}$ (Ghosh). Conditional Mattoni ($\eta_{\mathrm{tr}}=0$): $|g_6|\le 0.300/0.536$ ($100\%$), $0.375/0.670$ ($80\%$), $0.400/0.714\,\mathrm{K}$ ($75\%$).

2. **All-Orders Mirror Obstruction & 3-Component GL on $s_\pm+id_{x^2-y^2}$ (`2512.24585`):**
   - **Thm. 2A:** Uniform $A_{1g}^{\oplus N_s}\oplus B_{1g}^{\oplus N_d}$ preserves $\sigma_{xz},\sigma_{yz}$ to all orders $\implies \Delta c_{66},\theta_K\equiv 0$ and zero linear $H_z$ training at zero/$[100]$ strain (lifted locally by $B_{2g}$ strain). **Thm. 2B:** 2-component reduction, $\mathcal{O}(1)$ split jump ($63.3\%$), 95% CL $P$-splitting $\le 97.5\,\mathrm{mK/GPa}$.

3. **Anisotropic LKT (`2611.27240`), STEM (`2011.01941`), & SQUID (`1003.2189`, `2512.24585`):**
   - 104-pt Fig. 3 NLLS ($\Delta\Lambda^{\mathrm{ZF}}/\Delta\Lambda^{\mathrm{TF}}=1.471\pm 0.058$) + 1D LKT give **95% CL $B_{\mathrm{SC}}\le 0.062\text{--}0.108\,\mathrm{G}$**; **$\eta=1.361\pm 0.119$** ($\mathbf{P}_\mu\parallel ab$, $\Lambda_{ab}/\Lambda_c=0.786$ vs. $0.77\pm 0.13$) explains $100\%$ of $\Delta\Lambda^{\mathrm{ZF}}$.
   - STEM ($n_{\mathrm{disl}}<10^{11}\,\mathrm{m}^{-2}$) bounds dislocation TRSB ($\le 0.010\text{--}0.063\,T_{\mathrm{TRSB}}^*$). SQUID excludes net-flux sources (`2512.24585` l. 147 by $215\text{--}266\times$), **not** compensated multipoles ($60\text{--}114\times$ suppressed) or 3D dipoles ($148\times$ below).

4. **Fermin Rings (`2504.19361`) & Kerr (`cond-mat/0607539`):**
   - Chiral-flux fits need $B_{\mathrm{int}}=5.4\text{--}12.9\,\mathrm{G}$ ($270\text{--}23{,}000\times$ above `1003.2189`/`2509.19498`, $1\sigma$ low $\ge 169\times$); Zeeman DW rotation falls $25\text{--}25{,}500\times$ short of $E_J,E_{\mathrm{DW}}$. Fresnel $\delta_I=45.2\,\mathrm{nm}$ overlaps `2402.18359`'s $10\text{--}70\,\mathrm{nm}$ layer.
```

### Claim

```text
partial result
```

### Sources used

```markdown
All 18 sources below were inspected directly and verified against arXiv and Crossref:

1. Y. Maeno, S. Yonezawa, A. Ramires, JPSJ 93, 062001 (2024), https://arxiv.org/abs/2402.12117
2. G. Mattoni, T. Johnson, A. Ikeda, S. Paul, J. Bobowski, M. Sigrist, Y. Maeno, Nat. Commun. 17, 700 (2026), DOI 10.1038/s41467-025-67307-1, https://arxiv.org/abs/2509.10215
3. R. Fermin, M. Rog, G. Stam et al., Commun. Phys. (2026), DOI 10.1038/s42005-026-02926-8, https://arxiv.org/abs/2504.19361
4. Y. Li, R. Khasanov, P. Chekhonin et al., *Origins of spontaneous magnetic fields in Sr2RuO4* (npj Quantum Mater. 177, 2026, DOI 10.1038/s41535-026-00962-9), https://arxiv.org/abs/2512.24585
5. R. Khasanov, T. J. Hicken, J. A. Krieger et al., *Normal-state exponential muSR in Sr2RuO4* (Nov. 2026), https://arxiv.org/abs/2611.27240
6. Z. Li, Y. A. Ying, B. M. Zakrzewski et al., *Ramp Josephson junctions ... detection of chiral edge current* (2025), https://arxiv.org/abs/2509.19498
7. F. Jerzembeck, Y.-S. Li, G. Palle et al., PRB 110, 064514 (2024), https://arxiv.org/abs/2406.04717
8. S. Ghosh, A. Shekhter, F. Jerzembeck et al., Nat. Phys. 17, 199 (2021), https://arxiv.org/abs/2002.06130
9. S. Benhabib, C. Lupien, I. Paul et al., Nat. Phys. 17, 194 (2021), https://arxiv.org/abs/2002.05916
10. C. W. Hicks, J. R. Kirtley, T. M. Lippman et al., PRB 81, 214501 (2010), https://arxiv.org/abs/1003.2189
11. C. A. Watson, A. S. Gibbs, A. P. Mackenzie, C. W. Hicks, K. A. Moler, PRB 98, 094521 (2018), https://arxiv.org/abs/1807.07197
12. S. Kashiwaya, K. Saitoh, H. Kashiwaya et al., PRB 100, 094530 (2019), https://arxiv.org/abs/1907.03939
13. J. Xia, Y. Maeno, P. T. Beyersdorf, M. M. Fejer, A. Kapitulnik, PRL 97, 167002 (2006), https://arxiv.org/abs/cond-mat/0607539
14. R. Willa, M. Hecker, R. M. Fernandes, J. Schmalian, PRB 104, 024511 (2021), https://arxiv.org/abs/2011.01941
15. E. Mueller, Y. Iguchi, C. Watson et al., PRB 108, 144501 (2023), https://arxiv.org/abs/2306.13737
16. G. Palle, C. Hicks, R. Valentí et al., PRB 108, 094516 (2023), https://arxiv.org/abs/2304.07182
17. Y.-S. Li, N. Kikugawa, D. A. Sokolov et al., PNAS 118, e2020492118 (2021), https://arxiv.org/abs/2103.02295
18. R. Fittipaldi, R. Hartmann, M. T. Mercaldo et al., Nat. Commun. 12, 5792 (2021), DOI 10.1038/s41467-021-26020-5, https://arxiv.org/abs/2402.18359
```
