# Revision Summary for PC-002889 (Issue #11728)

This revision addresses all three points raised in Review Comment #2 on `OpenRSI-Foundation/physics-commons#11728`. Every updated number is reproduced by `/workspace/submission/PC-002889/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network, runtime 53.04 s, exit code 0).

## Recommended Revised Submission Title
- **Old title (Issue #11728):** `[PC-2889] Solution: Early Milky Way r-process: GWTC-6.0 BNS mergers leave a non-BNS fraction of heavy r-process of 0.95 [0.85, 0.99] at present day`
- **New title:** `[PC-2889] Solution: Early Milky Way r-process: GWTC-6.0 BNS mergers leave a present-day non-BNS heavy-r fraction of 0.83–0.92 (0.88 [0.61, 0.97] at C_SFH=2.61) and require a prompt metal-poor halo source`

---

## Reviewer Request 1: Correct per-DTD & per-kick $f_{\mathrm{prompt}}([\mathrm{Fe/H}]<-2.5)$ bounds; drop "all" and "prior-independently" where they do not hold

**What changed:**
- Dropped the overbroad claims in `## Which open part`, `## Result`, and `## Comparison with known results` that *all* constant-efficiency DTDs require $f_{\mathrm{prompt}}([\mathrm{Fe/H}]<-2.5) > 0.85$–$0.87$ *prior-independently*.
- Expanded `verify.py` Module 3E (and the `## Derivation` table) from 8 configurations to the complete **32-configuration `(DTD x GWTC-6.0 Rate x Kick)` matrix** covering all seven constant-efficiency DTDs (`D1`, `D1b`, `D2`, `D2b`, `D3`, `D4`, `D5`) plus `D3 + POSYDON M03` ($\mathcal{E}_Z = 9.8$), both rate models (`Default CBC-6`, `PixelPop`), and both kick assumptions ($\sigma_{\mathrm{kick}} = 50$ and $0\,\mathrm{km\,s}^{-1}$), plus 16 dataset cross-checks (`Verbatim_RPA179`, `Brauer_R14`) and 8 nuisance-grid refinement stability checks (all $|\Delta\mathrm{LB}_{2s}| \le 0.037$).
- Replaced blanket "prior-independent(ly)" phrasing with exact wording: the frequentist profile-likelihood bounds impose **no prior on $f_{\mathrm{prompt}}$ itself**, while remaining conditional on the GWTC-6.0 rate model, DTD, $\sigma_{\mathrm{kick}}$, $\mathcal{E}_Z$, and profiled nuisance domains.

**Old vs. New Numbers (Brauer+21 RPA, two-sided / one-sided 95% profile-likelihood lower bounds on $f_{\mathrm{prompt}}([\mathrm{Fe/H}]<-2.5)$):**

| Configuration ($\mathcal{E}_Z = 1$ unless noted) | Old (Issue #11728) | New (Revised `SOLUTION.md` & `verify.py`) |
|---|---|---|
| Headline claim (Default CBC-6, constant $\mathcal{E}_Z$) | "all constant-efficiency BNS DTDs ... $>0.85$–$0.87$, prior-independently" | **$0.570$–$0.896$** at $50\,\mathrm{km\,s}^{-1}$; **$0.297$–$0.592$** at $0\,\mathrm{km\,s}^{-1}$ (non-zero $f_{\mathrm{prompt}} > 0$ at 95% CL across all 7 DTDs & both kicks) |
| `D3` POSYDON $40\,\mathrm{Myr}$ (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | Not run in `infer_fp` | **$>0.896\;/\;>0.589$** (1s: $>0.914\;/\;>0.707$) |
| `D1b` $t^{-1}$ $40\,\mathrm{Myr}$ (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | Not run in `infer_fp` | **$>0.895\;/\;>0.592$** (1s: $>0.912\;/\;>0.703$) |
| `D2` Khadkikar GP med (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | $>0.873$ ($50\,\mathrm{km\,s}^{-1}$ only) | **$>0.873\;/\;>0.563$** (1s: $>0.899\;/\;>0.595$) |
| `D2b` Khadkikar GP fast90 (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | Not run in `infer_fp` | **$>0.778\;/\;>0.422$** (1s: $>0.828\;/\;>0.476$) |
| `D1` $t^{-1}$ $10\,\mathrm{Myr}$ (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | $>0.773$ ($50\,\mathrm{km\,s}^{-1}$ only) | **$>0.773\;/\;>0.511$** (1s: $>0.798\;/\;>0.581$) |
| `D4` Beniamini–Piran $t^{-5/7}$ (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | Not run in `infer_fp` | **$>0.707\;/\;>0.431$** (1s: $>0.790\;/\;>0.553$) |
| `D5` Maoz–Nakar 18-DNS (Default, $50 / 0\,\mathrm{km\,s}^{-1}$) | Not run in `infer_fp` | **$>0.570\;/\;>0.297$** (1s: $>0.637\;/\;>0.461$) |
| PixelPop constant $\mathcal{E}_Z$ range ($50 / 0\,\mathrm{km\,s}^{-1}$) | Only `D2` ($50\,\mathrm{km\,s}^{-1}$: $>0.724$) and `D5` ($0\,\mathrm{km\,s}^{-1}$: $>0.052$) | **$0.366$–$0.805$** at $50\,\mathrm{km\,s}^{-1}$; **$0.052$–$0.381$** at $0\,\mathrm{km\,s}^{-1}$ |
| `D3` POSYDON + `M03` ($\mathcal{E}_Z=9.8$, Default/PixelPop, $0\,\mathrm{km\,s}^{-1}$) | $50\,\mathrm{km\,s}^{-1}$ only ($>0.367 / >0.119$) | Added $0\,\mathrm{km\,s}^{-1}$: **$>0.026$** (Default) and **$0.000$** (PixelPop, $\Delta\chi^2(0)=2.5$) |

---

## Reviewer Request 2: Revise title and headline from $C_{\mathrm{SFH}}=1$ to a justified $C_{\mathrm{SFH}}$ interval

**What changed:**
- Computed both Madau–Dickinson (2014) $C_{\mathrm{MD14}}$ and calibrated Milky Way $C_{\mathrm{MW}}$ across all seven DTDs in Module 2 (`C_MD14` $\in [1.80, 3.62]$, `C_MW` $\in [2.15, 4.49]$, with calibrated Milky Way POSYDON `D3` giving $C_{\mathrm{SFH}} = 2.61$ and `D2` GP MD14 giving $2.56$).
- Revised the proposed title, `## Result` headline, `## Which open part`, Module 1 table, and `## Comparison with known results` to lead with the justified physical interval **$C_{\mathrm{SFH}} \in [1.80, 3.62]$** and the calibrated Milky Way POSYDON benchmark **$C_{\mathrm{SFH}} = 2.61$**, moving $C_{\mathrm{SFH}} = 1.00$ strictly to a clearly labeled constant-rate reference row in the sensitivity table.
- Updated Module 4's fiducial residual MW Eu mass from $0.85 \times 41.24 = 35.05\,M_\odot$ to $0.880 \times 41.24 = 36.30\,M_\odot$ (anchored directly to Default CBC-6 at $C_{\mathrm{SFH}}=2.61$, bracketing $[34.39, 37.83]\,M_\odot$ over $C_{\mathrm{SFH}} \in [1.80, 3.62]$).

**Old vs. New Numbers (MW+CGM, $m_{\mathrm{ej,heavy}} = 0.010\,M_\odot$):**

| Quantity | Old (Issue #11728) | New (Revised `SOLUTION.md` & `verify.py`) |
|---|---|---|
| Title / Headline $f_{\mathrm{non\text{-}BNS}}(z=0)$ | $0.95\;[0.85, 0.99]$ ($C_{\mathrm{SFH}}=1$ only in title) | **$0.834$–$0.917$** over $C_{\mathrm{SFH}} \in [1.80, 3.62]$; **$0.880\;[0.612, 0.971]$** at MW POSYDON $C_{\mathrm{SFH}}=2.61$ |
| Default CBC-6 at $C_{\mathrm{SFH}} = 1.80 / 2.61 / 3.62$ | Only $C_{\mathrm{SFH}} = 1, 2, 3$ tabulated | **$0.917\;[0.732, 0.980]$** / **$0.880\;[0.612, 0.971]$** / **$0.834\;[0.462, 0.959]$** ($P(\text{close}) = 0.0003 / 0.0015 / 0.0057$) |
| Default CBC-6 $\Pi_{\mathrm{req}}$ (50% / 95% CL) at $C_{\mathrm{SFH}} = 1.80 / 2.61 / 3.62$ | $21.80\times/6.72\times$ ($C=1$) to $7.27\times/2.24\times$ ($C=3$) | **$12.11\times/3.74\times$** ($1.80$), **$8.35\times/2.58\times$** ($2.61$), **$6.02\times/1.86\times$** ($3.62$) |
| PixelPop at $C_{\mathrm{SFH}} = 1.80 / 2.61 / 3.62$ | Only $C_{\mathrm{SFH}} = 1, 2, 3$ tabulated | **$0.824\;[0.370, 0.968]$** / **$0.745\;[0.087, 0.954]$** / **$0.647\;[0.000, 0.936]$** ($P(\text{close}) = 0.0123 / 0.0391 / 0.0909$) |
| Default + An+26 ($\pm 0.25\,\mathrm{dex}$) $P(\text{close})$ | $\le 0.0062$ (at $C=3$) | $\le 0.0036$ ($C=2.61$) / $\le 0.0116$ ($C=3.62$) |

---

## Reviewer Request 3: Enforce uniform 5-gate site screening, fix direct-horizon collapsar rate/yields per `arXiv:2611.21788`, and soften "ruled out"

**What changed:**
- **Uniform Gate 2 enforcement (`<N_r> in [2, 5]`) + direct discrete halo simulator cross-check:** Added explicit columns for $\langle N_r\rangle$ and Gate 2 PASS/FAIL at **both** $M_{\mathrm{mix}} = 3\times 10^7$ and $10^8\,M_\odot$, cross-checked directly with Module 3's discrete halo simulator ($\chi^2_{\mathrm{halo}}$ against $\chi^2_{95\%}(3) = 7.815$):
  - **2D Aligned Dipole `35OC-RsN` (`5d`):** Reclassified from "Conditionally viable" to **Fails Gate 2 across $M_{\mathrm{mix}} \le 10^8\,M_\odot$ & 2D artifact** ($\langle N_r\rangle = 0.43$ [$\chi^2 = 229.7$] at $3\times 10^7\,M_\odot$ and $1.43$ [$\chi^2 = 14.7 > 7.815$] at $10^8\,M_\odot$, with 3D counterpart `S` $21\times$ lower in Eu).
  - **Proto-Magnetar `NS-B4e15 \nu 2e51` (`6a0`, `6a1`, `6a2`):** Replaced the single $t=2\,\mathrm{s}$ "viable" row with an explicit duration breakdown (`t = 0.5, 1.0, 2.0, 20 s`) and derived the exact Gate 2 duration windows ($t_{\mathrm{acc}} \in [0.28, 0.69]\,\mathrm{s}$ at $M_{\mathrm{mix}}=3\times 10^7\,M_\odot$ [exceeding the beamed LGRB rate $10^{-3}\,\mathrm{CCSN}^{-1}$ while below Ic-BL $10^{-2}$], and $[0.92, 2.29]\,\mathrm{s}$ at $M_{\mathrm{mix}}=10^8\,M_\odot$ via $A>190$; $[0.17, 0.42]\,\mathrm{s}$ and $[0.57, 1.41]\,\mathrm{s}$ via $X_{\mathrm{La}}$). Explicitly marks $t=2.0\,\mathrm{s}$ as **FAIL** on Gate 2 at $M_{\mathrm{mix}}=3\times 10^7\,M_\odot$ ($\langle N_r\rangle = 0.69$, $\chi^2 = 81.3$) and **PASS** on Gate 2 only at $M_{\mathrm{mix}} \approx 10^8\,M_\odot$ ($\langle N_r\rangle = 2.29$, $\chi^2 = 2.0$). Also tightened Gate 4 (Ret II) `PASS` strictly to $[6.63\times 10^{-5}, 6.63\times 10^{-4}]\,M_\odot$ (matching $M_{\mathrm{H}} = 10^6$–$10^7\,M_\odot$).
- **Direct-horizon collapsars (`arXiv:2611.21788`):**
  - Removed the misapplied $10^{-5}\,\mathrm{CCSN}^{-1}$ IMBH/GW231123 rate ceiling and marked Gate 5 as **`UNCON`** (unconstrained observationally), explicitly quoting `arXiv:2611.21788` Sec. IV.6 that the GW231123-like merger rate ($0.08^{+0.19}_{-0.07}\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$) samples only the merging-binary subset of the parent population.
  - Adopted `arXiv:2611.21788` Sec. IV.6's directly computed SkyNet Eu yields (`P_S`: $M_{\mathrm{Eu}} = 1.90\times 10^{-6}\,M_\odot$, $[\mathrm{Eu/Fe}]_{\mathrm{ej}} = +0.27$; `P_W`: $M_{\mathrm{Eu}} = 8.00\times 10^{-8}\,M_\odot$, $[\mathrm{Eu/Fe}]_{\mathrm{ej}} = -0.43$) alongside the earlier solar-lanthanide proxy (`2a'`: $5.90\times 10^{-6}\,M_\odot$, $+0.76$).
- **Softened "Ruled out" consistently:** Replaced all blanket "Ruled out" labels with gate-specific, conditional assessments ("Disfavored by current microphysics" vs. "Disfavored as primary halo/Ret II source under current yields; plausible minor contributor" vs. "Fails Gate 2 across $M_{\mathrm{mix}}\le 10^8$" vs. "Conditionally viable within narrow $(M_{\mathrm{mix}}, t_{\mathrm{acc}})$ window"), explicitly stating Issa & Gottlieb's caveats on $M_{\mathrm{Fe}}$/BH-growth uncertainties and minor $r$-I enrichment.

**Old vs. New Site-Screening Entries:**

| Site | Old (Issue #11728) | New (Revised `SOLUTION.md` & `verify.py`) |
|---|---|---|
| `2a` Dir-Hor Collapsar `P_S` (`2611.21788`) | $5.90\times 10^{-6}\,M_\odot$ (La proxy), $[\mathrm{Eu/Fe}]=+0.76$, Rate FAIL ($>500\times$ vs $10^{-5}$), **Ruled out** | **$1.90\times 10^{-6}\,M_\odot$** (direct SkyNet), **$[\mathrm{Eu/Fe}]=+0.27$** (Fe FAIL), $\langle N_r\rangle = 16.78 / 55.94$ (G2 FAIL/FAIL), Rate **UNCON** (GW231123 subset caveat), **Disfavored as primary (minor $r$-I plausible)** (solar-La proxy `2a'` also shown) |
| `2b` Dir-Hor Collapsar `P_W` (`2611.21788`) | $4.64\times 10^{-7}\,M_\odot$, $+0.34$, Rate FAIL, **Ruled out** | **$8.00\times 10^{-8}\,M_\odot$** (direct SkyNet), **$-0.43$** (Fe FAIL), Rate **UNCON**, **Disfavored as primary** |
| `5d` 2D Aligned Dipole `35OC-RsN` | $\langle N_r\rangle = 0.41$ ($3\times 10^7$), called **Conditionally viable** | $\langle N_r\rangle = 0.43 / 1.43$ ($3\times 10^7 / 10^8$), Gate 2 **FAIL / FAIL**, discrete $\chi^2 = 229.7 / 14.7$, **Fails Gate 2 across $M_{\mathrm{mix}}\le 10^8$ & 2D artifact** |
| `6a` Proto-Magnetar `NS-B4e15 \nu 2e51` ($t=2\,\mathrm{s}$) | $\langle N_r\rangle = 0.66$ ($3\times 10^7$), Ret II PASS, called **Conditionally viable ($t\sim 1$–$5\,\mathrm{s}$)** | $\langle N_r\rangle = 0.69 / 2.29$ ($3\times 10^7 / 10^8$), Gate 2 **FAIL / PASS**, discrete $\chi^2 = 81.3 / 2.0$, Ret II **MARG** (via $A>190$; PASS via $X_{\mathrm{La}}$), **Conditionally viable ONLY at $M_{\mathrm{mix}}\approx 10^8$** ($t\in [0.92, 2.29]\,\mathrm{s}$ at $10^8$; $[0.28, 0.69]\,\mathrm{s}$ at $3\times 10^7$ exceeds LGRB rate) |
