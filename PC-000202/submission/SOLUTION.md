# PC-202 (PC-000202): Multi-Family AME2026+NUBASE2026 Bayesian Bounds on the Location, Shell Strength, and Competing-Channel Half-Lives of Superheavy Nuclei near $N = 184$

## Result

Conditioning 13 published global nuclear mass models spanning all five major nuclear-structure families (7 Skyrme HFB EDFs from FRIB BMEX, TALYS/ULB `BSkG3`, Gogny `D1M`, `BCPM`, Covariant DFT `DRHBc/PC-PK1`, and macroscopic-microscopic `FRDM12` & `WS4`) simultaneously on direct binding energies ($Z \ge 98$) and floating $\alpha$-decay $Q_\alpha$ chains ($Z \ge 100$) from **AME2026** (Huang et al., Oct–Dec 2026) via a Linear-Operator Universal-Kriging Gaussian Process (**LO-GP**), and combining them with **NUBASE2026** (Kondev et al., 2026) $\alpha$/$\beta^-$/EC systematics and a 3-regime spontaneous-fission (SF) ensemble (`ETB-2026`, `ETFSI-HW`, and microscopic 3D ATDHFB `BSkG3`, audited under three distinct `BSkG3` treatments), we obtain the following calibrated quantitative bounds for the $N \approx 184$ superheavy region (verified in full by standalone `verify.py`, embedded payload SHA-256 `d0d64ca9096ba295`):

1. **True Temporal Blind Validation (AME2020 $\to$ AME2026)**: Trained strictly on AME2020, the LO-GP ensemble predicts all **13 newly measured 2021–2026 $Z \ge 104$ $Q_\alpha$ values** in AME2026 (including $^{291}\text{Fl}$ at $N=177$, $^{288,289}\text{Lv}$, $^{286}\text{Mc}$, $^{276}\text{Ds}$) with blind RMS **`0.130 MeV`** (`LOO-Stacking`, 90% coverage `92.3%`, mean LPD `+0.532`), **`0.123 MeV`** (`Tempered-BMA`, 90% coverage `100.0%`), and **`0.109 MeV`** (`Equal-Family`, 90% coverage `100.0%`), beating the best individual raw model (`WS4` `0.221 MeV`, `UNEDF1` `0.247 MeV`, `UNEDF2` `0.265 MeV`, `BSkG3` `0.302 MeV`). On the 14 newly measured NUBASE2026 $Z \ge 104$ $\alpha$ emitters, Qi et al. (2009) UDL + empirical NUBASE2020 parity hindrance achieves **`0.757 dex`** blind RMS.
2. **Primary-Data Audits of Official 2026 Nuclear Tables & `BSkG3` $\beta_{20} = 0.50$ Search-Window Edge**:
   - **Two $1000\times$ (`s` vs `ms`) unit errata in `NUBASE2026`**: $^{264}\text{Hs}$ (`0.7 s 0.3`, +3.34 dex UDL excess; primary measurement $0.63^{+0.34}_{-0.16}\text{ ms}$ compiled in Ackermann, `arXiv:2501.04053`; corrected to `0.7 ms` preserving NUBASE's rounded digits) and $^{286}\text{Mc}$ (`80 s 60`, +3.75 dex UDL excess; primary measurement $20^{+98}_{-9}\text{ ms}$, Oganessian et al., *Phys. Rev. C* **106**, 064306 (2022), compiled in `arXiv:2501.04053`). Excluding vs correcting these two points shifts empirical parity hindrances by only `0.014 dex` ($h_{\rm ee}$) and `0.063 dex` ($h_{\rm oo}$).
   - **Full audit of `BSkG3` $\beta_{20} \le 0.50$ search-window edge & superdeformed shape coexistence**: In Sánchez-Fernández, Ryssens & Goriely (`arXiv:2611.34413`, Nov 2026, §II.2), the fission-path entrance point $s_{\rm in}$ is defined programmatically as *"the absolute minimum of the PES up to $\beta_{20} = 0.50$."* Whereas all 9 other global mass tables with tabulated $\beta_2$ keep $N=184$ spherical ($|\beta_2| \le 0.04$) for $Z=108\text{--}120$ (the remaining 3 BMEX tables `UNEDF2`, `D1M`, `BCPM` omit a $\beta_2$ column), `BSkG3` develops a competing prolate superdeformed pocket ($\beta_{20} \approx 0.44\text{--}0.56$) behind only a tiny residual outer barrier ($B_f^{\rm outer} \approx 0.1\text{--}1.6\text{ MeV}$; e.g., in TALYS `Ds.fis` for $^{294}\text{Ds}$, the spherical GS at $\beta_{20}=0.000$ is separated by a $4.32\text{ MeV}$ inner barrier at $\beta_{20}=0.243$ from a superdeformed minimum at $\beta_{20}=0.474$ lying just $+0.058\text{ MeV}$ higher, followed by a $1.05\text{ MeV}$ outer hump). Across the 143-cell island box ($106 \le Z \le 118, 178 \le N \le 188$), `hfbpath_bskg3/*.fis` covers 119 cells (24 missing at $Z=117\text{--}118$ and $^{294,295}\text{Lv}$) with a sharp bimodal split and **zero** cells in $0.072 < \beta_{20,\rm in} < 0.440$: 66 near-spherical ($|\beta_{20,\rm in}| \le 0.072$), 1 oblate ($^{302}\text{Mc}$, $-0.313$), and **52 prolate superdeformed ($\beta_{20,\rm in} \ge 0.440$, 49 in $N \ge 182$, $\log_{10} T_{\rm SF}^{\rm cal} \in [-20.54, -8.24]$)** — of which **25 cells sit at or past the $\beta_{20} = 0.50$ search-window edge ($\beta_{20,\rm in} \in [0.498, 0.541]$, 22 in $N \ge 182$, $\log_{10} T_{\rm SF}^{\rm cal} \in [-20.54, -14.10]$)**, including $^{293}\text{Rg}$ ($0.501, B_f=0.74\text{ MeV}, S=2.52, -18.10$), $^{294}\text{Cn}$ ($0.501, 0.63, 2.20, -18.41$), $^{296}\text{Cn}$ ($0.500, 0.61, 2.18, -18.42$), $^{297}\text{Nh}$ ($0.500, 0.65, 2.39, -18.22$), $^{297}\text{Fl}$ ($0.500, 0.29, 1.26, -19.32$), $^{298}\text{Fl}$ ($0.500, 0.41, 1.41, -19.17$), and $^{300}\text{Lv}$ ($0.502, 0.59, 2.49, -18.12$). Because $s_{\rm in}$ lands outside the $4\text{--}5\text{ MeV}$ inner barrier right at the automated cutoff — while adjacent nuclei toggle erratically back to the spherical branch ($^{295}\text{Cn}$ has $\beta_{20,\rm in}=0.000, B_f=4.31\text{ MeV}, S=23.98, +2.72$ with $E_{\rm fis} - E_{\rm mass} = +2.292\text{ MeV}$, and similar $+1.87\text{ to }+2.22\text{ MeV}$ `.fis`-vs-`.mass` jumps occur at $^{291,292}\text{Rg}$ and $^{293}\text{Cn}$; $^{299}\text{Mc}$ exits its spherical barrier at $\beta_{20,\rm out}=0.438$ while its `.mass` minimum sits at $\beta_2 = +0.510 > 0.50$) — **these $\sim 10^{-19}\text{ s}$ `BSkG3` edge values cannot be justified as reliable ground-state lifetimes of spherical $N \approx 184$ nuclei**. Below we therefore report complete location probabilities and credible intervals under **all three `BSkG3` SF treatments**: (a) raw published `BSkG3` (`T_Mix(raw)`, worst-case shape-coexistence envelope), (b) `BSkG3` edge/SD cells replaced with `ETB-2026` (`T_Mix(e50)` for $\beta_{20,\rm in} \ge 0.495$ and `T_Mix(sd44)` for $\beta_{20,\rm in} \ge 0.440$, which agree to $\le 0.1\%$ on even-even and $\le 0.6\%$ on all-parities), and (c) `BSkG3` excluded uniformly (`T_Mix(noB)`: 2-regime `ETB-2026` 56.25% + `ETFSI-HW` 43.75%, avoiding hybrid bias against spherical-branch $^{294}\text{Ds}$).
3. **Shell-Closure Strength and Absence of $^{208}\text{Pb}$-Like Mutual Enhancement (MEM)**:
   - **$N = 184$ neutron shell gap is robust and weakens monotonically with $Z$**: Under AME2026 LOO-Stacking (`UNEDF1` 66.0%, `WS4` 22.6%, `UNEDF2` 11.4%), at $Z=114$, $\delta_{2n}(184) = \mathbf{2.18 \pm 0.37\text{ MeV}}$ vs non-magic neighbors $\delta_{2n}(180) = 0.04 \pm 0.37\text{ MeV}$ and $\delta_{2n}(186) = 0.72 \pm 0.38\text{ MeV}$, decreasing monotonically from $2.31 \pm 0.70\text{ MeV}$ ($Z=108$) to $1.95 \pm 0.36\text{ MeV}$ ($Z=120$).
   - **$Z = 114$ proton gap is modest and model-bimodal**: $\delta_{2p}(114, 184) = \mathbf{1.96 \pm 0.86\text{ MeV}}$ (vs $^{208}\text{Pb}$ $\delta_{2p} = 6.61\text{ MeV}$). **All 11 microscopic EDFs** give modest $\delta_{2p}(114, 184) \in [1.26, 2.21]\text{ MeV}$, whereas both macro-micro models predict nearly twice as much (`FRDM12` $3.18$, `WS4` $3.47\text{ MeV}$).
   - **Cross-family absence of $^{208}\text{Pb}$-like MEM at $^{298}\text{Fl}$**: Using Jiang et al.'s (Nov 2026, `arXiv:2611.09099`) $\alpha$-linked diagnostic $\Delta_{\rm pn}(Z,N) = \delta_\alpha - \delta_{2n} - \delta_{2p}$, AME2026 gives $\Delta_{\rm pn}(^{208}\text{Pb}) = -3.16\text{ MeV}$ (a $-1.27\text{ MeV}$ dip below $N=124, 128$ neighbors). At $^{298}\text{Fl}$, BMA+LO-GP yields $\Delta_{\rm pn}(114, 184) = \mathbf{-1.31 \pm 0.42\text{ MeV}}$ vs $-1.21 \pm 0.38$ ($Z=112$) and $-1.19 \pm 0.38$ ($Z=116$) — a dip of only $-0.11\text{ MeV}$, and **all 11 microscopic EDFs individually yield flat or positive dips** along both $N=184$ ($Z$-dip $\in [-0.02, +0.18]\text{ MeV}$) and $Z=114$ ($N$-dip $\in [-0.01, +0.23]\text{ MeV}$).
4. **High-$Z$ ($Z = 118\text{--}126, N = 184$) $\alpha$-Decay Ceiling**: Even setting $T_{\rm SF} \to \infty$, Coulomb repulsion caps $\alpha$-decay half-lives sharply above $Z=116$:
   - **$^{302}\text{Og}$ ($Z=118$)**: $Q_\alpha = 10.83\ [10.14, 12.20]\text{ MeV}$, $\log_{10}(T_{1/2}^\alpha/\text{s}) = -0.84\ [-4.35, +1.29]$ (median `145 ms`, 95% upper bound `19.4 s` under LOO-Stacking; `3.52e3 s` Tempered-BMA, `254 s` Equal-Family).
   - **$^{304}120$ ($Z=120$, 12 models)**: $Q_\alpha = 11.73\ [11.07, 12.97]\text{ MeV}$, $\log_{10}(T_{1/2}^\alpha/\text{s}) = \mathbf{-2.55\ [-5.46, -0.64]}$ (median **`2.8 ms`**, 95% upper bound **`0.23 s`** LOO-Stacking; `9.97 s` Equal-Family; `81.6 s` Tempered-BMA).
   - **$^{306}122$, $^{308}124$, $^{310}126$**: Only `WS4` and `FRDM12` extend past $Z=120$; on the spherical branch (`WS4` LO-GP), median $T_{1/2}^\alpha$ plunges to **`234 ns`** ($Z=122$, 95% $\le 2.0\ \mu\text{s}$), **`20 ns`** ($Z=124$, 95% $\le 158\text{ ns}$), and **`0.26 ns`** ($Z=126$, 95% $\le 1.8\text{ ns}$). (`FRDM12` shows a prolate shape jump $\beta_2 = +0.426$ at $^{310}126$ that lowers raw $Q_\alpha$ to $10.98\text{ MeV}$ only by destroying the spherical $Z=126$ shell barrier.) Hence **any proton shell closure at $Z=120\text{--}126$ cannot host long-lived isotopes**.
5. **SF-Independent Upper Limits vs Full Three-Channel ($\alpha$, SF, $\beta^-$/EC) Credible Bounds & Posterior Locations $P(Z^*, N^*)$ Over BOTH $N = 182\text{--}188$ and $N = 178\text{--}188$**:
   - **Single $\beta^-$/EC stability corridor**: Strictly $\beta$-stable in 97–100% of draws at $^{290}\text{Ds}, ^{294}\text{Cn}, ^{296}\text{Cn}, ^{298}\text{Fl}$ (and $56\text{--}91\%$ at $^{289}\text{Ds}, ^{292,294}\text{Ds}, ^{295}\text{Cn}, ^{296}\text{Fl}$ under LOO-Stacking/TempBMA), while $Z \le 108$ ($^{292}\text{Hs}$, $P(\beta\text{-stable}) = 0.2\%$ Stack, `12.3%` TempBMA) and $N \ge 185$ rapidly $\beta^-$-decay.
   - **SF-independent mass-controlled upper envelope** $\max \log_{10} T_{1/2}^{\alpha+\beta}$ ($T_{\rm SF} \to \infty$, primary LOO-Stacking):
     - **$N = 182\text{--}188$ core**: Even-even median **`+9.76`** (`182 yr`), 90% CI **`[+7.46, +13.12]`** (`334 d`–`4.18e5 yr`), 99% **`+14.66`** (`1.45e7 yr`); All-parities median **`+9.85`** (`224 yr`), 90% CI **`[+7.61, +13.13]`** (`1.3 yr`–`4.27e5 yr`), 99% **`+14.66`** (`1.46e7 yr`).
     - **$N = 178\text{--}188$ full box**: Even-even median **`+10.57`** (`1.18e3 yr`), 90% CI **`[+8.52, +13.69]`**, 99% **`+15.30`** (`6.25e7 yr`); All-parities median **`+10.64`** (`1.38e3 yr`), 90% CI **`[+8.64, +13.70]`**, 99% **`+15.30`** (`6.25e7 yr`).
     - Under LOO-Stacking, nuclear masses alone disfavor primordial terrestrial survival ($\gtrsim 10^8\text{--}10^9\text{ yr} \approx 10^{15.5\text{--}16.5}\text{ s}$) at $>99\%$ credibility even if SF were completely suppressed. (Under Tempered-BMA and Equal-Family, low-$Q_\alpha$ outliers `UNEDF0`/`DRHBc` push the SF-free 95% tail to `+16.90`–`+19.50` before SF caps it back below `+12.25`, i.e., `5.64e4 yr`.)
   - **Full three-channel ($\alpha$, SF, $\beta^-$/EC) two-sided 90% credible bounds and location probabilities $P(Z^*, N^*)$ across BOTH neutron ranges and ALL THREE `BSkG3` treatments** (note: `T_Mix(e50)` [25 strict edge cells $\beta_{20,\rm in}\ge 0.495$ replaced by `ETB`] and `T_Mix(sd44)` [all 52 SD cells $\beta_{20,\rm in}\ge 0.440$ replaced by `ETB`] are identical on even-even and agree within $\le 0.6\%$ on all-parities):

   **Table A — Narrower Near-$N=184$ Core ($106 \le Z \le 118,\; 182 \le N \le 188$):**

| Parity | Weighting | `T_Mix(raw)` Med [90% CI] & Top $P(Z^*, N^*)$ | `T_Mix(sd44)` (BSkG3 SD$\to$ETB) Med [90% CI] & Top $P(Z^*, N^*)$ | `T_Mix(noB)` (ETB+ETFSI, no BSkG3) Med [90% CI] & Top $P(Z^*, N^*)$ |
| :--- | :--- | :--- | :--- | :--- |
| **Even-Even** | **LOO-Stacking** | **`+6.44`** (`32 d`) `[+2.26, +9.91]`<br>**$^{294}\text{Ds}$ (26.5%)**, $^{296}\text{Cn}$ (17.5%), $^{298}\text{Fl}$ (13.1%), $^{292}\text{Ds}$ (11.9%) | **`+6.63`** (`49 d`) `[+2.73, +9.92]`<br>**$^{294}\text{Ds}$ (25.3%)**, $^{296}\text{Cn}$ (24.6%), **$^{298}\text{Fl}$ (18.7%)**, $^{292}\text{Ds}$ (10.4%) | **`+6.91`** (`94 d`) `[+2.94, +10.07]`<br>**$^{294}\text{Ds}$ (30.7%)**, $^{296}\text{Cn}$ (22.3%), $^{298}\text{Fl}$ (16.4%), $^{292}\text{Ds}$ (12.4%) |
| **Even-Even** | Tempered-BMA | **`+6.52`** (`38 d`) `[+2.32, +10.72]`<br>**$^{294}\text{Ds}$ (20.2%)**, $^{296}\text{Cn}$ (16.7%), $^{298}\text{Fl}$ (12.8%), $^{292}\text{Ds}$ (10.3%) | **`+6.74`** (`64 d`) `[+2.68, +10.75]`<br>**$^{296}\text{Cn}$ (22.2%; e50 22.3%)**, $^{294}\text{Ds}$ (19.1%), $^{298}\text{Fl}$ (17.7%), $^{294}\text{Cn}$ (9.3%) | **`+6.97`** (`108 d`) `[+2.79, +10.95]`<br>**$^{294}\text{Ds}$ (23.3%)**, $^{296}\text{Cn}$ (20.8%), $^{298}\text{Fl}$ (15.9%), $^{294}\text{Cn}$ (11.2%) |
| **Even-Even** | Equal-Family | **`+6.27`** (`22 d`) `[+2.24, +10.31]`<br>**$^{294}\text{Ds}$ (17.8%)**, $^{296}\text{Cn}$ (16.3%), $^{292}\text{Hs}$ (13.1%), $^{298}\text{Fl}$ (11.0%) | **`+6.45`** (`33 d`) `[+2.57, +10.35]`<br>**$^{296}\text{Cn}$ (20.6%; e50 20.7%)**, $^{294}\text{Ds}$ (16.9%), $^{298}\text{Fl}$ (14.8%), $^{292}\text{Hs}$ (11.2%) | **`+6.60`** (`46 d`) `[+2.61, +10.41]`<br>**$^{294}\text{Ds}$ (20.8%)**, $^{296}\text{Cn}$ (20.1%), $^{298}\text{Fl}$ (14.0%), $^{292}\text{Hs}$ (9.6%) |
| **All Parities** | **LOO-Stacking** | **`+7.39`** (`284 d`) `[+3.96, +10.36]`<br>**$^{294}\text{Ds}$ (13.5%)**, $^{295}\text{Cn}$ (13.1%), $^{293}\text{Rg}$ (10.1%), $^{297}\text{Fl}$ (7.5%) | **`+7.58`** (`1.2 yr`) `[+5.37, +10.39]`<br>**$^{294}\text{Ds}$ (12.9%)**, $^{293}\text{Rg}$ (12.5%; e50 13.1%), $^{297}\text{Fl}$ (10.3%), $^{295}\text{Cn}$ (10.1%) | **`+7.74`** (`1.7 yr`) `[+5.51, +10.52]`<br>**$^{294}\text{Ds}$ (15.8%)**, $^{293}\text{Rg}$ (12.6%), $^{295}\text{Cn}$ (12.0%), $^{297}\text{Fl}$ (9.3%) |
| **All Parities** | Tempered-BMA | **`+7.61`** (`1.3 yr`) `[+4.05, +11.84]`<br>**$^{295}\text{Cn}$ (14.0%)**, $^{297}\text{Nh}$ (9.2%), $^{294}\text{Ds}$ (8.1%), $^{297}\text{Fl}$ (7.1%) | **`+7.85`** (`2.2 yr`) `[+5.12, +11.94]`<br>**$^{297}\text{Nh}$ (13.0%; e50 13.7%)**, $^{295}\text{Cn}$ (11.1%), $^{297}\text{Fl}$ (10.0%), $^{293}\text{Rg}$ (8.1%) | **`+8.02`** (`3.3 yr`) `[+5.26, +12.19]`<br>**$^{295}\text{Cn}$ (13.2%)**, $^{297}\text{Nh}$ (11.5%), $^{294}\text{Ds}$ (9.3%), $^{297}\text{Fl}$ (8.9%) |
| **All Parities** | Equal-Family | **`+7.30`** (`231 d`) `[+4.08, +11.44]`<br>**$^{295}\text{Cn}$ (9.4%)**, $^{293}\text{Ds}$ (7.8%), $^{292}\text{Hs}$ (7.7%), $^{297}\text{Fl}$ (7.5%) | **`+7.51`** (`1.0 yr`) `[+4.82, +11.53]`<br>**$^{297}\text{Fl}$ (10.2%; e50 10.5%)**, $^{297}\text{Nh}$ (8.9%), $^{295}\text{Cn}$ (7.5%), $^{296}\text{Cn}$ (6.8%) | **`+7.64`** (`1.4 yr`) `[+4.93, +11.71]`<br>**$^{297}\text{Fl}$ (9.3%)**, $^{295}\text{Cn}$ (9.0%), $^{297}\text{Nh}$ (8.1%), $^{294}\text{Ds}$ (7.9%) |

   **Table B — Wider Island Box ($106 \le Z \le 118,\; 178 \le N \le 188$, explicitly including $^{289,291}\text{Ds}$ and $^{291,293}\text{Cn}$):**

| Parity | Weighting | `T_Mix(raw)` Med [90% CI] & Top $P(Z^*, N^*)$ | `T_Mix(sd44)` (BSkG3 SD$\to$ETB) Med [90% CI] & Top $P(Z^*, N^*)$ | `T_Mix(noB)` (ETB+ETFSI, no BSkG3) Med [90% CI] & Top $P(Z^*, N^*)$ | $N$-band Share `178–181 / 182–184 / 185–188` (`raw` $\to$ `sd44` / `noB`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Even-Even** | **LOO-Stacking** | **`+6.70`** (`58 d`) `[+2.97, +9.95]`<br>**$^{294}\text{Ds}$ (21.8%)**, $^{296}\text{Cn}$ (14.6%), $^{298}\text{Fl}$ (9.6%), $^{288}\text{Hs}$ (8.5%), $^{292}\text{Ds}$ (8.2%) | **`+6.80`** (`73 d`) `[+3.20, +9.97]`<br>**$^{294}\text{Ds}$ (21.6%)**, $^{296}\text{Cn}$ (19.4%), $^{298}\text{Fl}$ (13.6%), $^{292}\text{Ds}$ (8.1%), $^{294}\text{Cn}$ (8.0%) | **`+7.01`** (`118 d`) `[+3.43, +10.08]`<br>**$^{294}\text{Ds}$ (26.5%)**, $^{296}\text{Cn}$ (18.6%), $^{298}\text{Fl}$ (11.9%), $^{294}\text{Cn}$ (10.0%), $^{292}\text{Ds}$ (9.8%) | `28.0 / 71.9 / 0.0%` $\to$ `21.6 / 78.3 / 0.0%` (`noB`: `18.0 / 82.0 / 0.0%`) |
| **Even-Even** | Tempered-BMA | **`+6.78`** (`70 d`) `[+3.03, +10.76]`<br>**$^{294}\text{Ds}$ (15.8%)**, $^{296}\text{Cn}$ (13.8%), $^{298}\text{Fl}$ (9.8%), $^{294}\text{Cn}$ (8.3%), $^{288}\text{Hs}$ (7.7%) | **`+6.90`** (`92 d`) `[+3.19, +10.78]`<br>**$^{296}\text{Cn}$ (17.7%)**, $^{294}\text{Ds}$ (15.6%), $^{298}\text{Fl}$ (13.4%), $^{294}\text{Cn}$ (8.4%), $^{292}\text{Ds}$ (6.6%) | **`+7.08`** (`139 d`) `[+3.33, +10.96]`<br>**$^{294}\text{Ds}$ (19.3%)**, $^{296}\text{Cn}$ (17.2%), $^{298}\text{Fl}$ (12.1%), $^{294}\text{Cn}$ (10.4%), $^{292}\text{Ds}$ (8.2%) | `27.4 / 68.6 / 4.1%` $\to$ `21.8 / 73.8 / 4.4%` (`noB`: `18.6 / 76.4 / 5.0%`) |
| **Even-Even** | Equal-Family | **`+6.59`** (`45 d`) `[+2.93, +10.39]`<br>**$^{294}\text{Ds}$ (13.2%)**, $^{296}\text{Cn}$ (12.8%), $^{292}\text{Hs}$ (8.9%), $^{298}\text{Fl}$ (8.0%), $^{288}\text{Hs}$ (7.1%) | **`+6.67`** (`54 d`) `[+3.07, +10.43]`<br>**$^{296}\text{Cn}$ (15.4%)**, $^{294}\text{Ds}$ (13.1%), $^{298}\text{Fl}$ (10.7%), $^{292}\text{Hs}$ (8.4%), $^{290}\text{Ds}$ (6.3%) | **`+6.77`** (`68 d`) `[+3.17, +10.43]`<br>**$^{294}\text{Ds}$ (16.2%)**, $^{296}\text{Cn}$ (15.6%), $^{298}\text{Fl}$ (10.2%), $^{290}\text{Ds}$ (7.9%), $^{292}\text{Hs}$ (7.7%) | `29.0 / 63.5 / 7.4%` $\to$ `24.8 / 67.2 / 8.0%` (`noB`: `21.8 / 68.9 / 9.3%`) |
| **All Parities** | **LOO-Stacking** | **`+7.78`** (`1.9 yr`) `[+4.96, +10.45]`<br>**$^{294}\text{Ds}$ (9.9%)**, **$^{291}\text{Ds}$ (9.1%)**, $^{295}\text{Cn}$ (8.5%), **$^{289}\text{Ds}$ (8.0%)**, $^{293}\text{Rg}$ (7.4%) | **`+7.86`** (`2.3 yr`) `[+5.71, +10.47]`<br>**$^{294}\text{Ds}$ (9.8%)**, $^{293}\text{Rg}$ (8.9%), $^{295}\text{Cn}$ (7.9%), $^{297}\text{Fl}$ (7.6%), **$^{289}\text{Ds}$ (7.4%)**, **$^{291}\text{Ds}$ (6.9%)** | **`+8.04`** (`3.5 yr`) `[+5.94, +10.60]`<br>**$^{294}\text{Ds}$ (12.1%)**, $^{295}\text{Cn}$ (9.5%), $^{293}\text{Rg}$ (9.2%), **$^{289}\text{Ds}$ (9.0%)**, **$^{291}\text{Ds}$ (6.7%)** | `41.7 / 58.1 / 0.2%` $\to$ `30.9 / 68.9 / 0.2%` (`noB`: `32.4 / 67.5 / 0.2%`) |
| **All Parities** | Tempered-BMA | **`+8.03`** (`3.4 yr`) `[+4.98, +11.95]`<br>**$^{295}\text{Cn}$ (9.0%)**, **$^{291}\text{Ds}$ (8.1%)**, **$^{289}\text{Ds}$ (7.1%)**, $^{297}\text{Nh}$ (7.0%), $^{294}\text{Ds}$ (5.6%) | **`+8.17`** (`4.7 yr`) `[+5.55, +12.03]`<br>**$^{297}\text{Nh}$ (10.1%)**, $^{295}\text{Cn}$ (8.4%), $^{297}\text{Fl}$ (7.6%), **$^{289}\text{Ds}$ (6.7%)**, **$^{291}\text{Ds}$ (6.1%)**, $^{293}\text{Rg}$ (5.9%) | **`+8.30`** (`6.3 yr`) `[+5.77, +12.25]`<br>**$^{295}\text{Cn}$ (10.1%)**, $^{297}\text{Nh}$ (8.6%), **$^{289}\text{Ds}$ (8.1%)**, $^{294}\text{Ds}$ (6.7%), $^{297}\text{Fl}$ (6.4%) | `39.6 / 54.3 / 6.1%` $\to$ `29.8 / 63.1 / 7.1%` (`noB`: `30.6 / 62.1 / 7.3%`) |
| **All Parities** | Equal-Family | **`+7.92`** (`2.6 yr`) `[+5.01, +11.92]`<br>**$^{289}\text{Ds}$ (8.3%)**, **$^{291}\text{Ds}$ (7.7%)**, $^{289}\text{Hs}$ (7.3%), $^{295}\text{Cn}$ (5.5%), $^{297}\text{Fl}$ (4.9%) | **`+8.02`** (`3.3 yr`) `[+5.43, +11.99]`<br>**$^{289}\text{Ds}$ (8.0%)**, $^{297}\text{Fl}$ (6.9%), $^{289}\text{Hs}$ (6.7%), **$^{291}\text{Ds}$ (6.5%)**, $^{297}\text{Nh}$ (5.9%) | **`+8.11`** (`4.1 yr`) `[+5.57, +12.07]`<br>**$^{289}\text{Ds}$ (9.9%)**, **$^{291}\text{Ds}$ (6.9%)**, $^{295}\text{Cn}$ (6.2%), $^{297}\text{Fl}$ (6.1%), $^{297}\text{Nh}$ (5.2%) | `46.1 / 43.7 / 10.3%` $\to$ `39.3 / 49.0 / 11.7%` (`noB`: `39.0 / 48.4 / 12.6%`) |

   - **Updated physical conclusion on location $(Z^*, N^*)$ and longevity**: Rather than a single sharp peak confined strictly to $N \ge 182$ (or to $^{298}\text{Fl}$), three-channel competition ($\alpha$, SF, $\beta^-$/EC) produces a **broad, flat longevity plateau spanning $Z = 110\text{--}114$ and $N = 179\text{--}184$**:
     - Among **even-even** nuclei, `64%–82%` of posterior probability concentrates at $N = 182\text{--}184$ on two co-leaders — **$^{294}\text{Ds}$** (`13%–31%`) and **$^{296}\text{Cn}$** (`13%–25%`), whose #1 ordering swaps depending on whether `BSkG3`'s edge cells are replaced with `ETB` (`296Cn` leads under Tempered-BMA & Equal-Family) or omitted uniformly (`294Ds` and `296Cn` remain near-tied) — with **$^{298}\text{Fl}$** third (`8%–19%`, rising from `13.1%` to `18.7%` under LOO-Stacking $N \ge 182$ when `BSkG3` edge cells are replaced).
     - Across **all parities**, odd-nucleon SF hindrance adds `+0.9` to `+1.3 dex` to the median peak lifetime (reaching `+7.30` to `+8.30`, i.e. **`0.6–6.3 yr` median**, 90% CI **`~1 d` to `~10^3–5.6e4 yr`** over $N = 178\text{--}188$ and **`~2.5 h` to `~4.9e4 yr`** over $N \ge 182$) and distributes posterior probability across BOTH the **$N = 182\text{--}184$ ridge** (**$^{294}\text{Ds}, ^{295}\text{Cn}, ^{293}\text{Rg}, ^{297}\text{Nh}, ^{297}\text{Fl}$**, holding `44%–69%` of probability) AND the **$N = 179\text{--}181$ odd-$N$ Ds/Hs flank** (**$^{289}\text{Ds}, ^{291}\text{Ds}$**, holding `13%–17%` combined and placing 1st or 2nd under all three weightings in raw `T_Mix` and remaining 1st under Equal-Family in all SF treatments; $N=178\text{--}181$ holds `30%–46%` total). No individual nuclide exceeds `10%–12%` all-parity posterior probability over $N = 178\text{--}188$.
6. **Quantitative Comparison with Karpov et al. (2012) ($^{291}\text{Cn}, ^{293}\text{Cn} \sim 100\text{ yr}$)**:
   - Over the wider $N = 178\text{--}188$ window that includes Karpov et al.'s (2012, *Int. J. Mod. Phys. E* **21**, 1250013) leading isotopes, our AME2026+NUBASE2026 ensemble revises **$^{291}\text{Cn}$ ($N=179$)** down to median $\log_{10} T_{1/2}^{\rm tot} = \mathbf{+3.2\ [-1.2, +5.4]}$ (`26 min`, 95% $\le 2.9\text{ d}$ LOO-Stacking; `+3.4 [-0.2, +5.5]` `noB`; $P_{\rm win} = 0.0\%\text{--}0.7\%$) and **$^{293}\text{Cn}$ ($N=181$)** down to median $\mathbf{+4.6\ [-0.1, +7.2]}$ (`11 h`, 95% $\le 0.5\text{ yr}$ LOO-Stacking; `+4.3 [-0.2, +7.9]` = up to `2.5 yr` Tempered-BMA; $P_{\rm win} = 1.5\%\text{--}3.4\%$).
   - **Diagnosed cause**: Direct AME2026 audit of `FRDM12` (direct successor to Karpov et al.'s unconditioned `FRDM95` mass table) reveals a systematic negative $Q_\alpha$ bias at $Z = 112\text{--}114$ (`-0.413 MeV` across 30 $Z \ge 112$ nuclides; `-0.63 MeV` at $^{287}\text{Cn}$; `-0.966 MeV` mean across all 8 measured $^{284\text{--}291}\text{Fl}$ isotopes, including `-0.95 MeV` at $^{291}\text{Fl}$). Raw `FRDM12` gives $Q_\alpha(^{291}\text{Cn}) = 7.64\text{ MeV}$ ($T_\alpha^{\rm VS} = 18.9\text{ yr}$) and $Q_\alpha(^{293}\text{Cn}) = 7.38\text{ MeV}$ ($251\text{ yr}$), whereas AME2026 LO-GP raises $Q_\alpha$ to $8.62\text{ MeV}$ and $8.23\text{ MeV}$ (cutting $T_\alpha$ by 3–5 decades), and modern `ETB-2026`/`BSkG3` barriers give shorter $N=179,181$ SF lifetimes than Karpov's Eq. (19) fitted to Smolańczuk (1995/1997). Consequently, AME2026 conditioning shifts the $N = 179, 181$ contenders two protons down from $^{291,293}\text{Cn}$ onto $^{289,291}\text{Ds}$, while keeping $N = 182\text{--}184$ equally or more competitive.

---

## Claim

partial result

Experimental synthesis currently terminates at $N = 177$ ($^{291}\text{Fl}, ^{293}\text{Lv}, ^{294}\text{Ts}$; Ackermann, `arXiv:2501.04053`), seven neutrons below $N = 184$, even as $^{50}\text{Ti}+{}^{244}\text{Pu}\to{}^{290}\text{Lv}$ campaigns open pathways toward $Z=120$ (Gates et al., `arXiv:2407.16079`), and spontaneous-fission tunneling lifetimes retain irreducible multi-decade theoretical uncertainty from collective inertia and spherical-vs-superdeformed shape coexistence. Consequently, the problem cannot be closed experimentally from existing data alone. This contribution provides an empirically calibrated, AME2026+NUBASE2026-conditioned multi-family Bayesian bound on all three quantitative components of PC-202: shell-closure strength ($\delta_{2n}, \delta_{2p}, \Delta_{\rm pn}$), posterior location $P(Z^*, N^*)$ across both even-even and odd-nucleon candidates over both $N = 178\text{--}188$ and $N = 182\text{--}188$ (explicitly accounting for the `BSkG3` $\beta_{20}=0.50$ search-window edge), and separated SF-independent upper limits vs two-sided three-channel ($\alpha$, SF, $\beta^-$/EC) credible bounds.

---

## Which open part

Originally posed by Myers & Swiatecki (recounted in Myers 1983) and highlighted as Item 13 of Ginzburg's (2003) *physical minimum*, the modern superheavy "island of longevity" debate — reviewed in Giuliani et al. (2019), Holmbeck, Sprouse & Mumpower (2023, `arXiv:2304.01850`, §2.1), Smits et al. (2023/2024, Box 1), and Wikipedia (2026) — asks PC-202 to:
1. Determine whether shell-stabilized enhancement occurs near $N = 184$ and resolve the competing proton-shell predictions across $Z = 114\text{--}126$;
2. Identify which $(Z^*, N^*)$ yield the longest-lived isotopes there; and
3. Quantify how large their half-lives are against competing $\alpha$, spontaneous fission, and $\beta^\pm$/EC decay channels.

This work addresses all three open quantitative questions simultaneously by:
- Quantifying calibrated AME2026 multi-family posteriors for $\delta_{2n}(Z, 184)$, $\delta_{2p}(Z, 184)$, and the $\alpha$-linked mutual-enhancement/suppression indicator $\Delta_{\rm pn}(Z, 184)$ across all 13 models (showing a robust $N=184$ neutron closure, a modest bimodal $Z=114$ proton gap, and cross-family absence of $^{208}\text{Pb}$-like MEM across all 11 microscopic EDFs);
- Establishing tight, SF-independent mass-controlled upper limits on $T_{1/2}^{\alpha+\beta}$ across $Z = 106\text{--}126, N \approx 184$ that rule out long-lived isotopes at $Z = 120\text{--}126$ and disfavor primordial survival ($\gtrsim 10^8\text{ yr}$) under LOO-Stacking; and
- Computing two-sided 90% credible intervals and posterior peak probabilities $P(Z^*, N^*)$ under full three-channel competition ($\alpha$, SF, $\beta^-$/EC) for both even-even and all-parity nuclides over both $N = 178\text{--}188$ and $N \ge 182$, propagating multi-decade SF inertia/barrier uncertainty and auditing the `BSkG3` $\beta_{20} = 0.50$ search-window edge explicitly.

---

## Derivation

### 1. Standardized Multi-Family Data & Atomic Electron-Binding Consistency
To span the systematic spread documented in prior Skyrme and Covariant DFT superheavy surveys (Agbemava et al., `arXiv:1510.07909`, `arXiv:1704.06334`; Olsen & Nazarewicz, `arXiv:1811.00427`; Taninah et al., `arXiv:2011.13368`; Holmbeck et al., `arXiv:2304.01850`), we compile official published tables from all five global nuclear-structure model families:
- **7 Skyrme HFB EDFs** (`UNEDF0`, `UNEDF1`, `UNEDF2`, `SLY4`, `SKMS`, `SKP`, `SV` [SV-min]) from FRIB BMEX (`massexplorer/bmex-db`);
- **1 Brussels-Skyrme HFB EDF** (`BSkG3`, Grams et al., *EPJA* **59**, 270, 2023, `arXiv:2307.14276`) from TALYS/BRUSLIB (`structure/masses/hfb/*.mass`, matching `-Egs` in `hfbpath_bskg3/*.fis` plus atomic electron binding $B_{\rm el}(Z)$ to $\sim 2\text{--}3\text{ keV}$ except at four branch-switching nuclei $^{291,292}\text{Rg}$ and $^{293,295}\text{Cn}$);
- **2 Finite-Range / Microscopic EDFs** (Gogny `D1M` and `BCPM`) from FRIB BMEX;
- **1 Covariant DFT** (`DRHBc` with `PC-PK1`) from the DRHBc Mass Table Collaboration (`drhbctable.jcnp.org`; Zhang et al., ADNDT **144**, 101488, 2022; Guo et al., ADNDT **158**, 101661, 2024);
- **2 Macroscopic-Microscopic models** (`FRDM12` from BMEX; `WS4` from `imqmd.com`, Wang et al., PLB **734**, 215, 2014).

The 10 EDF tables that tabulate bare nuclear binding energies (`UNEDF0/1/2`, `SLY4`, `SKMS`, `SKP`, `SV`, `D1M`, `BCPM`, `DRHBc`) are standardized to atomic binding energies using the AME electronic binding formula (Lunney, Pearson & Thibault, Rev. Mod. Phys. **75**, 1021, 2003):
$$B_{\rm at}(Z, N) = B_{\rm nuc}(Z, N) + B_{\rm el}(Z), \qquad B_{\rm el}(Z) = 14.4381\times 10^{-6}\,Z^{2.39} + 1.55468\times 10^{-12}\,Z^{5.35}\ \text{MeV},$$
matching `BSkG3`, `FRDM12`, `WS4`, and AME2026 atomic binding energies $B_{\rm at}(Z,N) = Z M_{\rm H} + N M_n - \Delta M(Z,N)$ ($M_{\rm H}=7.288971064$, $M_n=8.07131806$, $B_\alpha=28.29566\text{ MeV}$; note that because the universal-kriging linear $Z$-trend absorbs smooth $B_{\rm el}(Z)$ differences, LO-GP $Q_\alpha$ and $\delta_{2p}$ posteriors at $^{298}\text{Fl}$ shift by $<0.01\text{ MeV}$ even if $B_{\rm el}(Z)$ were omitted).

### 2. Linear-Operator Universal-Kriging Gaussian Process (LO-GP)
Superheavy chains above $Z = 110$ are experimentally "floating": their absolute masses are unmeasured, whereas their $\alpha$-decay energies $Q_\alpha(Z, N) = B_{\rm at}(Z-2, N-2) + B_\alpha - B_{\rm at}(Z, N)$ are directly measured to $\sim 20\text{--}80\text{ keV}$ (74 directly measured non-`#` values for $Z \ge 104$ in AME2026, including 30 for $Z \ge 112$ up to $N=177$). Rather than discarding floating chains or fitting $Q_\alpha$ separately from $B_{\rm at}$ (which breaks thermodynamic consistency among $Q_\alpha, Q_{\beta^-}, Q_{\rm EC}, \delta_{2n}, \delta_{2p}$), for each model $m$ we model the atomic binding-energy discrepancy field $r_m(Z, N) = B_{\rm at}^{\rm exp}(Z,N) - B_{\rm at}^{(m)}(Z,N)$ as a universal-kriging GP:
$$r_m(\mathbf{x}) \sim \mathcal{GP}\!\left(\boldsymbol{\phi}(\mathbf{x})^\top \boldsymbol{\beta}_m,\; k_m(\mathbf{x}, \mathbf{x}')\right), \quad \boldsymbol{\phi}(Z, N) = \left[1,\; \frac{Z-110}{10},\; \frac{N-170}{10}\right]^\top,$$
$$k_m\big((Z,N),(Z',N')\big) = \eta_m^2 \exp\!\left[-\frac{(Z-Z')^2}{2\ell_{Z,m}^2} - \frac{(N-N')^2}{2\ell_{N,m}^2}\right] + \tau_m^2\,\delta_{(Z,N),(Z',N')}.$$
We assemble a joint observation vector $\mathbf{y}_m = H_m \mathbf{r}_m + \boldsymbol{\varepsilon}$ combining (i) all directly measured AME binding energies for $Z \ge 98$ (rows of $H_m$ with $+1$ at $(Z,N)$) and (ii) all directly measured non-redundant $Q_\alpha$ values for $Z \ge 100$ whose endpoints are not both directly measured (rows of $H_m$ with $+1$ at $(Z-2,N-2)$ and $-1$ at $(Z,N)$), with experimental variance $\sigma_{{\rm exp},i}^2 = \max(u_i, 0.005\text{ MeV})^2$. Hyperparameters $(\eta_m, \ell_{Z,m}, \ell_{N,m}, \tau_m)$ are fitted by maximizing the profile marginal log-likelihood with weakly informative log-normal length-scale priors ($\ln \ell_Z \sim \mathcal{N}(\ln 4, 1)$, $\ln \ell_N \sim \mathcal{N}(\ln 6, 1)$).

For any target grid $\mathbf{x}_*$, universal-kriging conditioning yields a closed-form joint multivariate Gaussian posterior $B_{\rm at}^* \mid \mathbf{y}_m \sim \mathcal{N}(\boldsymbol{\mu}_m^*, \Sigma_m^*)$ with
$$\boldsymbol{\mu}_m^* = \mathbf{B}_m^* + \Phi_* \hat{\boldsymbol{\beta}}_m + K_{*y} K_{yy}^{-1}(\mathbf{y}_m - X_{\rm obs}\hat{\boldsymbol{\beta}}_m), \qquad \Sigma_m^* = K_{**} - K_{*y} K_{yy}^{-1} K_{y*} + R_*^\top (X_{\rm obs}^\top K_{yy}^{-1} X_{\rm obs})^{-1} R_*,$$
where $K_{yy} = H_m K_{oo} H_m^\top + \mathrm{diag}(\sigma_{\rm exp}^2)$, $X_{\rm obs} = H_m \Phi_o$, and $R_* = \Phi_*^\top - X_{\rm obs}^\top K_{yy}^{-1} K_{y*}$. Every mass-derived observable ($Q_\alpha, Q_{\beta^-}, Q_{\rm EC}, \delta_{2n}, \delta_{2p}, \Delta_{\rm pn}$) is a linear functional $\mathbf{c}^\top \mathbf{B}_{\rm at}^* + c_0$, preserving full cross-nuclide and cross-channel covariance.

### 3. Multi-Model Weighting Schemes & Temporal Blind Validation
Leave-one-out predictive means and variances on the superheavy $Q_\alpha$ observations ($Z \ge 104$) are evaluated analytically via Dubrule's (1983; *J. Int. Assoc. Math. Geol.* **15**, 687) universal-kriging LOO identity (verified against brute-force LOO refits in `verify.py` to $<10^{-14}$) using $Q = K_{yy}^{-1} - K_{yy}^{-1} X_{\rm obs}(X_{\rm obs}^\top K_{yy}^{-1} X_{\rm obs})^{-1} X_{\rm obs}^\top K_{yy}^{-1}$:
$$e_{i,\rm LOO} = \frac{(Q\mathbf{y}_m)_i}{Q_{ii}}, \qquad v_{i,\rm LOO} = \frac{1}{Q_{ii}}, \qquad \mathrm{LPD}_{m,i} = -\frac{1}{2}\!\left[\ln(2\pi v_{i,\rm LOO}) + \frac{e_{i,\rm LOO}^2}{v_{i,\rm LOO}}\right].$$
To guard against prior-weighting sensitivity, all posteriors are computed under three distinct weighting schemes over the common $Z \ge 104$ LOO observation set:
1. **LOO-Stacking** (Yao, Vehtari, Simpson & Gelman, *Bayesian Anal.* **13**, 917, 2018; primary): maximizes $\sum_i \ln(\sum_m w_m p_{m,i})$ over the simplex (verified to satisfy KKT global optimality to $<5\times 10^{-7}$). On AME2026 it selects `UNEDF1` (`0.6600`), `WS4` (`0.2258`), and `UNEDF2` (`0.1142`) — combining 77.4% microscopic Skyrme EDFs with 22.6% macro-micro `WS4`.
2. **Tempered Predictive BMA**: $w_m \propto \exp(\overline{\mathrm{LPD}}_m)$, keeping all 13 models active (`0.0173` for `DRHBc` up to `0.1009` for `UNEDF1`).
3. **Equal-Family Hierarchical BMA**: assigns equal $1/5$ prior weight to each of the 5 nuclear-structure families (`Skyrme`, `BSkG3`, `Gogny/BCPM`, `CDFT`, `MacroMicro`) with tempered within-family weights (`BSkG3` `0.2000`, `DRHBc` `0.2000`, `WS4` `0.1134`, `BCPM` `0.1086`, `D1M` `0.0914`, `FRDM12` `0.0866`, plus the 7 Skyrme models summing to `0.2000`).

### 4. Shell Diagnostics & Competing Decay-Channel Models
- **Two-nucleon gaps & $\alpha$-linked MEM/MSM diagnostic** (Jiang et al., `arXiv:2611.09099`, Nov 2026):
  $$\delta_{2n}(Z,N) = 2B(Z,N) - B(Z,N+2) - B(Z,N-2), \qquad \delta_{2p}(Z,N) = 2B(Z,N) - B(Z+2,N) - B(Z-2,N),$$
  $$\Delta_{\rm pn}(Z,N) = \big[Q_\alpha(Z+2,N+2) - Q_\alpha(Z,N)\big] - \delta_{2n}(Z,N) - \delta_{2p}(Z,N).$$
- **$\alpha$ decay**: Qi et al. (PRL 103, 072501, 2009) Universal Decay Law (UDL) plus empirical NUBASE2026 parity hindrances ($n = 73$ $Z \ge 104$ emitters after correcting the two documented `s`/`ms` errata at $^{264}\text{Hs}$ and $^{286}\text{Mc}$):
  $$\log_{10}(T_{1/2}^\alpha/\text{s}) = 0.4314\,\chi - 0.4087\,\rho - 25.7725 + h_{p_Z,p_N} + \varepsilon_\alpha,$$
  with $(h_{\rm ee}, h_{\rm eo}, h_{\rm oe}, h_{\rm oo}) = (+0.102, +0.620, +0.630, +1.291)$ and residual standard deviations $(0.322, 0.668, 0.621, 0.746)$ dex. Cross-checking against Sobiczewski, Patyk & Ćwiok (Phys. Lett. B **224**, 1, 1989; Viola–Seaborg parameterization used in Karpov et al. 2012) along $Z=110\text{--}120, N=184$ shows agreement within $\max|\Delta \log_{10} T_{1/2}^\alpha| = 0.376\text{ dex}$.
- **$\beta^-$ and EC/$\beta^+$ decay**: Heavy-nuclei empirical Sargent laws fitted directly to NUBASE2026+AME2026:
  $$\log_{10}(T_{1/2}^{\beta^-}/\text{s}) = 3.82 - 5.14\log_{10} Q_{\beta^-} - 0.91\,I_{\rm ee} + 1.71\,I_{\rm oo} + \varepsilon_{\beta^-} \qquad (Z \ge 82,\; n=108,\; \sigma = 1.11\text{ dex}),$$
  $$\log_{10}(T_{1/2}^{\rm EC}/\text{s}) = 4.13 - 4.21\log_{10} Q_{\rm EC} - 0.92\,I_{\rm ee} + 1.82\,I_{\rm oo} + 0.15 + \varepsilon_{\rm EC} \qquad (Z \ge 90,\; n=60,\; \sigma = 1.28\text{ dex}),$$
  where the $+0.15\text{ dex}$ shift incorporates the relativistic Dirac-Hartree-Fock lepton-wavefunction reduction of superheavy EC rates ($\lesssim 40\%$ at $Z=118$, i.e. up to $+0.22\text{ dex}$) found by Ravlić, Schwerdtfeger & Nazarewicz (`arXiv:2503.14613`, 2025; building on `arXiv:2409.04620`).
- **Spontaneous fission (3-regime ensemble + `BSkG3` edge/exclusion sensitivity)**: Benchmarked against all 54 NUBASE2026 $Z \ge 104$ SF partial half-lives (including $^{284}\text{Cn}$, $\log_{10} T_{\rm SF}^{\rm exp} = -0.93$), we combine three distinct SF regimes covering the full published barrier/inertia range (cf. barrier and tensor-interaction sensitivities in `arXiv:1704.06334`, `arXiv:2011.13368`, and Rodríguez-Guzmán et al., `arXiv:2608.12199`):
  1. **`ETB-2026` (45% weight)**: Xie, Wang & Ren (`arXiv:2512.21453`, 2026; built on `WS4+DB` barriers `arXiv:2404.14014`, $B_f(^{298}\text{Fl}) = 5.20\text{ MeV}$), achieving `RMS = 1.44 dex` on $Z \ge 104$ ($^{284}\text{Cn}$ pred `-1.00`).
  2. **`ETFSI-HW` (35% weight)**: High-barrier regime (`ETFSI` barriers $B_f = 6.0\text{--}8.2\text{ MeV}$ along $N=184$) mapped via a fixed physical Hill-Wheeler barrier slope $2\pi/(\hbar\omega\ln 10) = 2.72875\text{ dex/MeV}$ ($\hbar\omega = 1.0\text{ MeV}$) plus empirical NUBASE2026 parity specialization ($h_{\rm eo}=+3.63, h_{\rm oe}=+2.61, h_{\rm oo}=+3.68$) and $Z \ge 110$ inertia anchor (`RMS(Z>=110) = 2.44 dex`, $^{284}\text{Cn}$ pred `-2.03`).
  3. **`BSkG3-ATDHFB` (20% weight, evaluated under three explicit treatments)**: Microscopic 3D $(\beta_{20}, \beta_{22}, \beta_{30})$ least-action paths and ATDHFB inertias (`arXiv:2611.34413`, Nov 2026, Eqs. (11), (12), (16), $n = 10^{20.38}\text{ s}^{-1} \Rightarrow \log_{10}(\ln 2 / n) = -20.54$) with a single global action-scaling (inertia-renormalization) parameter $\alpha_{\rm in} = 1.117$ ($S \to \alpha_{\rm in} S$, i.e. $\mathcal{M}_{\rm eff} \to \alpha_{\rm in}^2 \mathcal{M}_{\rm eff} = 1.25\,\mathcal{M}_{\rm eff}$) fitted on $Z \ge 104$ (improving raw `RMS = 3.34 dex` to `2.57 dex`; $^{284}\text{Cn}$ `-4.24`). Because 52 of the 119 `BSkG3` island cells jump onto a prolate superdeformed entrance state ($\beta_{20,\rm in} \ge 0.440$, including 25 right at/past the $\beta_{20} = 0.50$ search-window cutoff of `arXiv:2611.34413` §II.2), collapsing $T_{\rm SF}^{\rm cal}$ to $10^{-20.5}\text{--}10^{-14.1}\text{ s}$ while sparing spherical-branch neighbors (`294Ds`, `292Ds`, `295Cn`, `289Ds`, `291Ds`), we compute all posteriors under:
     - **`T_Mix(raw)`**: raw published `BSkG3` values (with `ETB-2026` only for the 24 cells missing from `.fis` at $Z=117\text{--}118$ and $^{294,295}\text{Lv}$);
     - **`T_Mix(e50)` and `T_Mix(sd44)`**: replacing the 25 strict window-edge cells ($\beta_{20,\rm in} \ge 0.495$) or all 52 superdeformed-GS cells ($\beta_{20,\rm in} \ge 0.440$) with `ETB-2026` (noting a subtle asymmetry: this upgrades $^{296}\text{Cn}$ and $^{298}\text{Fl}$ to `ETB` while keeping $^{294}\text{Ds}$ at spherical-branch `BSkG3` `+0.07`, which flips the even-even leader from $^{294}\text{Ds}$ to $^{296}\text{Cn}$ under Tempered-BMA & Equal-Family and raises $^{298}\text{Fl}$ under LOO-Stacking from `13.1%` to `18.7%`); and
     - **`T_Mix(noB)`**: omitting `BSkG3` uniformly across all 143 cells (2-regime mixture `ETB-2026` 56.25% + `ETFSI-HW` 43.75%), eliminating both the edge-of-window collapse and the hybrid `BSkG3`/`ETB` mismatch across neighboring nuclides.
  Extrapolation uncertainty beyond the $N = 173$ SF data horizon grows as $\sigma_{\rm SF}(N) = \sqrt{\sigma_{\rm cal}^2 + [0.30\,\max(0, N - 173)]^2}$ (reaching $\sim 3.6\text{--}4.2\text{ dex}$ at $N = 184$, decomposed 70% globally correlated + 30% nuclide-local). Joint $M = 15{,}000$ Cholesky Monte Carlo draws over the entire $106 \le Z \le 118, 178 \le N \le 188$ island propagate all mass, decay-law, and SF-regime correlations simultaneously into $T_{1/2}^{\rm tot} = (T_\alpha^{-1} + T_{\beta^-}^{-1} + T_{\rm EC}^{-1} + T_{\rm SF}^{-1})^{-1}$, evaluated cleanly over both the $N = 182\text{--}188$ core and the wider $N = 178\text{--}188$ box.

---

## Verification

The standalone script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; CWD-independent; unchanged embedded zlib+base64 payload verified by SHA-256 `d0d64ca9096ba295`) reproduces every number and asserts all headline claims and revision checks.

**Command & execution status**:
```bash
python3 verify.py
# Exit code: 0 (verified CWD-independent under `python3 -W error`)
```

**Actual verbatim output**:
```text
====================================================================================================
PC-000202 (PC-202) STANDALONE VERIFICATION — AME2026 + NUBASE2026 MULTI-FAMILY BAYESIAN ANALYSIS
Embedded payload verified (SHA-256 = d0d64ca9096ba295...)
====================================================================================================

[1] 208Pb AME2026 MEM Benchmark: d2n=4.98, d2p=6.61, Delta_pn(208Pb)=-3.16 MeV (dip -1.27 MeV)
    Raw 13-model AME2026 Q_alpha RMS [MeV] (Z>=104 n=74 [SKMS:72, SV:73], Z>=112 n=30, NEW_2026 n=13):
      UNEDF0   (Skyrme    ): RMS104=0.669 (n=74), RMS112=0.958, RMS_new26=0.595
      UNEDF1   (Skyrme    ): RMS104=0.275 (n=74), RMS112=0.357, RMS_new26=0.247
      UNEDF2   (Skyrme    ): RMS104=0.304 (n=74), RMS112=0.390, RMS_new26=0.265
      SLY4     (Skyrme    ): RMS104=0.418 (n=74), RMS112=0.544, RMS_new26=0.464
      SKMS     (Skyrme    ): RMS104=0.849 (n=72), RMS112=0.894, RMS_new26=0.864
      SKP      (Skyrme    ): RMS104=0.426 (n=74), RMS112=0.519, RMS_new26=0.331
      SV       (Skyrme    ): RMS104=0.371 (n=73), RMS112=0.487, RMS_new26=0.295
      BSkG3    (BSkG3     ): RMS104=0.291 (n=74), RMS112=0.359, RMS_new26=0.302
      D1M      (Gogny/BCPM): RMS104=0.377 (n=74), RMS112=0.350, RMS_new26=0.305
      BCPM     (Gogny/BCPM): RMS104=0.336 (n=74), RMS112=0.274, RMS_new26=0.319
      DRHBc    (CDFT      ): RMS104=0.872 (n=74), RMS112=1.213, RMS_new26=0.722
      FRDM12   (MacroMicro): RMS104=0.517 (n=74), RMS112=0.662, RMS_new26=0.576
      WS4      (MacroMicro): RMS104=0.222 (n=74), RMS112=0.261, RMS_new26=0.221
    FRDM12 AME2026 Q_alpha bias audit (Karpov et al. 2012 FRDM95 context):
      Z>=112 mean bias=-0.413 MeV; Fl(Z=114, n=8) mean=-0.966 MeV (291Fl=-0.95, 287Cn=-0.63 MeV)
      FRDM12 raw Qa: 291Cn=7.64 MeV (Karpov-VS log10 T_a=+8.78, 18.9 yr); 293Cn=7.38 MeV (log10 T_a=+9.90, 251 yr)

[2] NUBASE2026 Primary-Data Audit (UDL residuals):
    264Hs raw NUBASE2026 log10(T_a)=+0.00 -> excess over UDL = +3.34 dex (1000x s/ms typo; 0.7 ms / primary 0.63 ms)
    286Mc raw NUBASE2026 log10(T_a)=+1.90 -> excess over UDL = +3.75 dex (1000x s/ms typo; Oganessian2022=20 ms)
    Alpha UDL+hindrance (n=73): h_ee=+0.102 (sd=0.322), h_eo=+0.620 (sd=0.668), h_oe=+0.630 (sd=0.621), h_oo=+1.291 (sd=0.746)
    Errata exclusion vs correction sensitivity: |dh_ee|=0.014 dex, |dh_oo|=0.063 dex
    Alpha temporal blind test (n=14 new NUBASE2026 emitters): RMS = 0.757 dex
    Beta- Sargent (Z>=82, n=108): 3.82 -5.14*logQ -0.91*I_ee +1.71*I_oo (sd=1.11)
    EC/b+ Sargent (Z>=90, n=60): 4.13 -4.21*logQ -0.92*I_ee +1.82*I_oo + 0.15 DHF (sd=1.28)
    SF Z>=104 (n=54): ETB-2026 RMS=1.44, MAA-2025(n=53) RMS=1.36, BSkG3_raw RMS=3.34, BSkG3_cal(alpha=1.117) RMS=2.57
    ETFSI-HW (n=54, hw=1.0 MeV): h_eo=+3.63, h_oe=+2.61, h_oo=+3.68, Z>=110_shift=+3.30, RMS(Z>=110)=2.44 dex
    Benchmark 284Cn (exp=-0.93): ETB=-1.00, MAA=-0.80, ETFSI_HW=-2.03, BSkG3_cal=-4.24 (raw=-5.94)
    BSkG3 search-window (beta20<=0.50) & shape-coexistence audit over 143-cell box (Z=106..118, N=178..188):
      Present=119/143 (missing=24): near-sph(|b20|<=0.072)=66, oblate=1, gap(0.072<b20<0.44)=0, SD(b20>=0.44)=52 [49 in N>=182], strict-edge(b20>=0.495)=25 [22 in N>=182]
      SD log10(T_SF_cal) range: [-20.54, -8.24] (strict-edge >=0.495: [-20.54, -14.10])
      .fis vs .mass energy-branch jumps (>0.05 MeV): [('291Rg', 2.217), ('292Rg', 1.871), ('293Cn', 2.081), ('295Cn', 2.292)]
      289Ds  (110,179): fis_b20=+0.072, Bf=4.45, S=24.55, logT_raw= +0.78, logT_cal= +3.27, ETB=+7.40, dE(mass-fis)=-0.003
      291Ds  (110,181): fis_b20=+0.032, Bf=4.78, S=27.57, logT_raw= +3.41, logT_cal= +6.21, ETB=+7.46, dE(mass-fis)=-0.002
      294Ds  (110,184): fis_b20=-0.000, Bf=4.32, S=21.25, logT_raw= -2.08, logT_cal= +0.07, ETB=+5.39, dE(mass-fis)=-0.002
      293Rg  (111,182): fis_b20=+0.501, Bf=0.74, S= 2.52, logT_raw=-18.36, logT_cal=-18.10, ETB=+5.24, dE(mass-fis)=-0.003
      291Cn  (112,179): fis_b20=+0.072, Bf=4.84, S=23.15, logT_raw= -0.43, logT_cal= +1.92, ETB=+2.79, dE(mass-fis)=-0.003
      293Cn  (112,181): fis_b20=+0.032, Bf=5.09, S=25.97, logT_raw= +2.02, logT_cal= +4.66, ETB=+4.01, dE(mass-fis)=+2.081
      294Cn  (112,182): fis_b20=+0.501, Bf=0.63, S= 2.20, logT_raw=-18.63, logT_cal=-18.41, ETB=+1.66, dE(mass-fis)=-0.003
      295Cn  (112,183): fis_b20=+0.000, Bf=4.31, S=23.98, logT_raw= +0.29, logT_cal= +2.72, ETB=+5.48, dE(mass-fis)=+2.292
      296Cn  (112,184): fis_b20=+0.500, Bf=0.61, S= 2.18, logT_raw=-18.64, logT_cal=-18.42, ETB=+4.63, dE(mass-fis)=-0.002
      297Nh  (113,184): fis_b20=+0.500, Bf=0.65, S= 2.39, logT_raw=-18.47, logT_cal=-18.22, ETB=+8.99, dE(mass-fis)=-0.002
      297Fl  (114,183): fis_b20=+0.500, Bf=0.29, S= 1.26, logT_raw=-19.45, logT_cal=-19.32, ETB=+11.18, dE(mass-fis)=-0.002
      298Fl  (114,184): fis_b20=+0.500, Bf=0.41, S= 1.41, logT_raw=-19.32, logT_cal=-19.17, ETB=+6.45, dE(mass-fis)=-0.003
      299Mc  (115,184): fis_b20=-0.000, Bf=4.95, S=17.81, logT_raw= -5.07, logT_cal= -3.26, ETB=+8.91, dE(mass-fis)=-0.002
      300Lv  (116,184): fis_b20=+0.502, Bf=0.59, S= 2.49, logT_raw=-18.37, logT_cal=-18.12, ETB=+2.91, dE(mass-fis)=-0.002
    Published N=184 barriers Bf [MeV] (WS4+DB / ETFSI / HFB-14 / BSkG3) & ETB log10(T_SF):
      292Hs : WS4+DB= 1.95, ETFSI= 5.60, HFB14= 1.38, BSkG3= 4.26 | ETB_SF= +3.80
      294Ds : WS4+DB= 2.14, ETFSI= 6.00, HFB14= 2.50, BSkG3= 4.32 | ETB_SF= +5.39
      296Cn : WS4+DB= 3.38, ETFSI= 6.50, HFB14= 2.69, BSkG3= 0.61 | ETB_SF= +4.63
      297Nh : WS4+DB= 4.17, ETFSI= 6.70, HFB14= 2.52, BSkG3= 0.65 | ETB_SF= +8.99
      298Fl : WS4+DB= 5.20, ETFSI= 7.50, HFB14=  -- , BSkG3= 0.41 | ETB_SF= +6.45
      299Mc : WS4+DB= 4.97, ETFSI= 8.20, HFB14=  -- , BSkG3= 4.95 | ETB_SF= +8.91
      300Lv : WS4+DB= 4.86, ETFSI= 7.70, HFB14=  -- , BSkG3= 0.59 | ETB_SF= +2.91
      302Og : WS4+DB= 4.78, ETFSI= 7.40, HFB14=  -- , BSkG3=  --  | ETB_SF= +0.08

[3] True Temporal Blind Validation (LO-GP trained strictly on AME2020 -> 13 new AME2026 SHN Q_alpha):
    LOO-Stacking : Blind RMS=0.130 MeV, Bias=+0.044 MeV, Cov68= 76.9%, Cov90= 92.3%, MeanLPD=+0.532
    Tempered-BMA : Blind RMS=0.123 MeV, Bias=+0.018 MeV, Cov68=100.0%, Cov90=100.0%, MeanLPD=+0.377
    Equal-Family : Blind RMS=0.109 MeV, Bias=+0.049 MeV, Cov68=100.0%, Cov90=100.0%, MeanLPD=+0.284

[4] Full AME2026 LO-GP + BMA Shell-Gap & Delta_pn Posteriors at N=184:
    Math checks: Dubrule LOO vs brute-force max|de|=2.20e-15, max|dv|=4.16e-17; Stacking KKT max=+4.84e-07
    AME2026 LOO-Stacking weights: [('UNEDF1', 0.66), ('WS4', 0.2258), ('UNEDF2', 0.1142)]
    AME2026 Tempered-BMA weights: [('UNEDF1', 0.1009), ('WS4', 0.0971), ('UNEDF0', 0.097), ('UNEDF2', 0.0951), ('SV', 0.0883), ('BCPM', 0.079), ('SKP', 0.0769), ('FRDM12', 0.0741), ('SLY4', 0.0724), ('SKMS', 0.0679), ('BSkG3', 0.0674), ('D1M', 0.0665), ('DRHBc', 0.0173)]
    AME2026 Equal-Family weights: [('BSkG3', 0.2), ('DRHBc', 0.2), ('WS4', 0.1134), ('BCPM', 0.1086), ('D1M', 0.0914), ('FRDM12', 0.0866), ('UNEDF1', 0.0337), ('UNEDF0', 0.0324), ('UNEDF2', 0.0318), ('SV', 0.0295), ('SKP', 0.0257), ('SLY4', 0.0242), ('SKMS', 0.0227)]
    Per-model raw 298Fl (Z=114, N=184) shell gaps & Delta_pn MEM dip [MeV]:
      UNEDF0   (Skyrme    ): d2n=2.79, d2p=1.85, Dpn=-1.17, Zdip=+0.00, Ndip=+0.07, b2=   0.0
      UNEDF1   (Skyrme    ): d2n=2.25, d2p=1.48, Dpn=-1.15, Zdip=-0.00, Ndip=+0.09, b2=   0.0
      UNEDF2   (Skyrme    ): d2n=1.65, d2p=1.79, Dpn=-1.13, Zdip=+0.01, Ndip=+0.12, b2=     -
      SLY4     (Skyrme    ): d2n=3.09, d2p=1.52, Dpn=-1.18, Zdip=+0.01, Ndip=+0.14, b2=  -0.0
      SKMS     (Skyrme    ): d2n=2.29, d2p=2.21, Dpn=-1.10, Zdip=+0.01, Ndip=+0.17, b2=   0.0
      SKP      (Skyrme    ): d2n=1.73, d2p=1.26, Dpn=-1.19, Zdip=-0.02, Ndip=+0.07, b2=   0.0
      SV       (Skyrme    ): d2n=1.94, d2p=1.50, Dpn=-1.17, Zdip=+0.00, Ndip=+0.09, b2=   0.0
      BSkG3    (BSkG3     ): d2n=0.42, d2p=1.38, Dpn=-1.26, Zdip=+0.05, Ndip=-0.01, b2=  0.51
      D1M      (Gogny/BCPM): d2n=2.36, d2p=1.41, Dpn=-1.26, Zdip=-0.00, Ndip=+0.23, b2=     -
      BCPM     (Gogny/BCPM): d2n=1.11, d2p=1.40, Dpn=-1.19, Zdip=+0.09, Ndip=+0.19, b2=     -
      DRHBc    (CDFT      ): d2n=2.63, d2p=1.41, Dpn=-1.04, Zdip=+0.18, Ndip=+0.10, b2=   0.0
      FRDM12   (MacroMicro): d2n=1.49, d2p=3.18, Dpn=-1.25, Zdip=+0.02, Ndip=+0.02, b2=   0.0, d2p(120)=1.69
      WS4      (MacroMicro): d2n=2.10, d2p=3.47, Dpn=-1.65, Zdip=-0.43, Ndip=-0.19, b2=-0.005, d2p(120)=1.89, d2p(126)=1.06
    Z=114 neutron gap vs N (LOO-Stacking): d2n(180)=0.04+/-0.37, d2n(184)=2.18+/-0.37, d2n(186)=0.72+/-0.38 MeV
    Nuclide    |     Qa Stack (90% CI) |   Qa TempBMA (90% CI) |   d2n Stack |   d2p Stack |   Dpn Stack
    Z=108 A=292 |  6.36 [ 5.73,  6.95] |  6.41 [ 5.14,  7.26] |  2.31+/-0.70 |  1.26+/-0.32 | -1.13+/-0.38
    Z=110 A=294 |  7.07 [ 6.51,  7.59] |  7.10 [ 5.86,  8.20] |  2.27+/-0.53 |  1.30+/-0.32 | -1.16+/-0.37
    Z=112 A=296 |  7.81 [ 7.30,  8.35] |  7.80 [ 6.59,  8.72] |  2.23+/-0.42 |  1.36+/-0.32 | -1.21+/-0.38
    Z=114 A=298 |  8.60 [ 8.03,  9.25] |  8.66 [ 7.51,  9.53] |  2.18+/-0.37 |  1.96+/-0.86 | -1.31+/-0.42
    Z=116 A=300 |  9.81 [ 9.15, 11.05] |  9.87 [ 8.55, 11.28] |  2.02+/-0.39 |  1.58+/-0.32 | -1.19+/-0.38
    Z=118 A=302 | 10.81 [10.14, 12.19] | 10.76 [ 9.42, 12.63] |  1.96+/-0.37 |  1.46+/-0.32 | -1.22+/-0.37
    Z=120 A=304 | 11.72 [11.06, 12.97] | 11.59 [10.16, 13.68] |  1.95+/-0.36 |   (Z=120)   |   (Z=120)  

[5] MULTI-CHANNEL ISLAND POSTERIOR — LOO-Stacking (AME2026) (M=15000)
  -- EVEN-EVEN: CORE N=182..188 vs FULL N=178..188 (Raw BSkG3 / Edge>=0.50->ETB / SD>=0.44->ETB / No-BSkG3) --
     Core(N>=182)   T_ab       : med=+9.76 [+7.46, +13.12], 99%=+14.66 (1.45e+07 yr) | [('294Ds', 49.8), ('292Ds', 27.0), ('290Hs', 10.3), ('296Cn', 10.0), ('294Cn', 1.3)]
     Core(N>=182)   T_ETB      : med=+6.15 [+2.08, +9.67] | [('294Ds', 36.7), ('298Fl', 22.4), ('296Cn', 20.3), ('292Ds', 12.2), ('290Hs', 3.2)]
     Core(N>=182)   T_ETFSI    : med=+7.57 [+5.16, +10.40] | [('296Cn', 24.8), ('294Ds', 23.4), ('294Cn', 22.7), ('292Ds', 12.8), ('298Fl', 8.5)]
     Core(N>=182)   T_BSkG3raw : med=+4.11 [+1.61, +7.94] | [('290Hs', 35.9), ('292Hs', 19.2), ('288Sg', 15.8), ('290Sg', 10.7), ('294Ds', 9.5)]
     Core(N>=182)   T_Mix(raw) : med=+6.44 [+2.26, +9.91] | [('294Ds', 26.5), ('296Cn', 17.5), ('298Fl', 13.1), ('292Ds', 11.9), ('290Hs', 8.7), ('294Cn', 8.3)]
     Core(N>=182)   T_Mix(e50) : med=+6.63 [+2.73, +9.92] | [('294Ds', 25.3), ('296Cn', 24.6), ('298Fl', 18.7), ('292Ds', 10.4), ('294Cn', 8.8), ('290Hs', 4.2)]
     Core(N>=182)   T_Mix(sd44): med=+6.63 [+2.73, +9.92] | [('294Ds', 25.3), ('296Cn', 24.6), ('298Fl', 18.7), ('292Ds', 10.4), ('294Cn', 8.8), ('290Hs', 4.2)]
     Core(N>=182)   T_Mix(noB) : med=+6.91 [+2.94, +10.07] | [('294Ds', 30.7), ('296Cn', 22.3), ('298Fl', 16.4), ('292Ds', 12.4), ('294Cn', 10.6), ('296Fl', 3.8)]
     Full(178..188) T_ab       : med=+10.57 [+8.52, +13.69], 99%=+15.30 (6.25e+07 yr) | [('294Ds', 33.1), ('286Hs', 19.9), ('292Ds', 11.0), ('284Sg', 10.0), ('288Hs', 9.9)]
     Full(178..188) T_ETB      : med=+6.37 [+2.72, +9.70] | [('294Ds', 29.7), ('298Fl', 14.9), ('296Cn', 14.4), ('290Ds', 14.2), ('292Ds', 8.1)]
     Full(178..188) T_ETFSI    : med=+7.59 [+5.21, +10.40] | [('296Cn', 23.9), ('294Ds', 23.1), ('294Cn', 21.9), ('292Ds', 12.0), ('298Fl', 7.9)]
     Full(178..188) T_BSkG3raw : med=+5.24 [+2.27, +8.91] | [('288Hs', 23.8), ('286Hs', 15.3), ('284Sg', 13.1), ('290Hs', 12.8), ('286Sg', 10.4)]
     Full(178..188) T_Mix(raw) : med=+6.70 [+2.97, +9.95] | [('294Ds', 21.8), ('296Cn', 14.6), ('298Fl', 9.6), ('288Hs', 8.5), ('292Ds', 8.2), ('294Cn', 7.8)]
     Full(178..188) T_Mix(e50) : med=+6.80 [+3.20, +9.97] | [('294Ds', 21.6), ('296Cn', 19.4), ('298Fl', 13.6), ('292Ds', 8.1), ('294Cn', 8.0), ('290Ds', 7.1)]
     Full(178..188) T_Mix(sd44): med=+6.80 [+3.20, +9.97] | [('294Ds', 21.6), ('296Cn', 19.4), ('298Fl', 13.6), ('292Ds', 8.1), ('294Cn', 8.0), ('290Ds', 7.1)]
     Full(178..188) T_Mix(noB) : med=+7.01 [+3.43, +10.08] | [('294Ds', 26.5), ('296Cn', 18.6), ('298Fl', 11.9), ('294Cn', 10.0), ('292Ds', 9.8), ('290Ds', 8.8)]
     Full(178..188) N-bands (178-181 / 182-184 / 185-188): raw=(28.0, 71.9, 0.0), sd44=(21.6, 78.3, 0.0), noB=(18.0, 82.0, 0.0)
  -- ALL-PARITIES: CORE N=182..188 vs FULL N=178..188 (Raw BSkG3 / Edge>=0.50->ETB / SD>=0.44->ETB / No-BSkG3) --
     Core(N>=182)   T_ab       : med=+9.85 [+7.61, +13.13], 99%=+14.66 (1.46e+07 yr) | [('294Ds', 45.3), ('292Ds', 22.4), ('290Hs', 9.6), ('296Cn', 8.0), ('293Rg', 6.0)]
     Core(N>=182)   T_ETB      : med=+7.23 [+5.16, +9.92] | [('294Ds', 17.1), ('297Fl', 13.4), ('297Nh', 11.2), ('295Nh', 9.7), ('296Nh', 7.7)]
     Core(N>=182)   T_ETFSI    : med=+8.36 [+6.45, +10.92] | [('295Cn', 19.5), ('293Rg', 19.5), ('294Ds', 14.3), ('296Cn', 9.4), ('295Nh', 8.1)]
     Core(N>=182)   T_BSkG3raw : med=+5.00 [+2.91, +8.33] | [('295Cn', 17.5), ('290Hs', 15.4), ('292Mt', 11.5), ('293Ds', 11.1), ('290Bh', 9.2)]
     Core(N>=182)   T_Mix(raw) : med=+7.39 [+3.96, +10.36] | [('294Ds', 13.5), ('295Cn', 13.1), ('293Rg', 10.1), ('297Fl', 7.5), ('295Nh', 7.1), ('297Nh', 6.0)]
     Core(N>=182)   T_Mix(e50) : med=+7.55 [+5.26, +10.38] | [('293Rg', 13.1), ('294Ds', 12.9), ('297Fl', 11.0), ('295Nh', 10.5), ('295Cn', 10.2), ('297Nh', 10.0)]
     Core(N>=182)   T_Mix(sd44): med=+7.58 [+5.37, +10.39] | [('294Ds', 12.9), ('293Rg', 12.5), ('297Fl', 10.3), ('295Cn', 10.1), ('295Nh', 9.7), ('297Nh', 8.8)]
     Core(N>=182)   T_Mix(noB) : med=+7.74 [+5.51, +10.52] | [('294Ds', 15.8), ('293Rg', 12.6), ('295Cn', 12.0), ('297Fl', 9.3), ('295Nh', 9.0), ('296Cn', 7.4)]
     Full(178..188) T_ab       : med=+10.64 [+8.64, +13.70], 99%=+15.30 (6.25e+07 yr) | [('294Ds', 30.5), ('286Hs', 18.4), ('284Sg', 9.6), ('292Ds', 8.7), ('288Hs', 8.6)]
     Full(178..188) T_ETB      : med=+7.64 [+5.58, +10.06] | [('294Ds', 11.8), ('289Ds', 11.4), ('287Mt', 11.0), ('297Fl', 8.9), ('291Ds', 7.2)]
     Full(178..188) T_ETFSI    : med=+8.49 [+6.71, +10.96] | [('295Cn', 17.1), ('293Rg', 15.8), ('294Ds', 12.7), ('296Cn', 7.3), ('291Ds', 6.7)]
     Full(178..188) T_BSkG3raw : med=+6.26 [+3.85, +9.22] | [('291Ds', 18.6), ('288Hs', 9.6), ('293Cn', 7.4), ('286Hs', 5.9), ('292Rg', 5.2)]
     Full(178..188) T_Mix(raw) : med=+7.78 [+4.96, +10.45] | [('294Ds', 9.9), ('291Ds', 9.1), ('295Cn', 8.5), ('289Ds', 8.0), ('293Rg', 7.4), ('287Mt', 5.4)]
     Full(178..188) T_Mix(e50) : med=+7.85 [+5.64, +10.46] | [('294Ds', 9.8), ('293Rg', 9.2), ('297Fl', 8.0), ('295Cn', 7.9), ('289Ds', 7.4), ('291Ds', 7.2)]
     Full(178..188) T_Mix(sd44): med=+7.86 [+5.71, +10.47] | [('294Ds', 9.8), ('293Rg', 8.9), ('295Cn', 7.9), ('297Fl', 7.6), ('289Ds', 7.4), ('291Ds', 6.9)]
     Full(178..188) T_Mix(noB) : med=+8.04 [+5.94, +10.60] | [('294Ds', 12.1), ('295Cn', 9.5), ('293Rg', 9.2), ('289Ds', 9.0), ('291Ds', 6.7), ('297Fl', 6.2)]
     Full(178..188) N-bands (178-181 / 182-184 / 185-188): raw=(41.7, 58.1, 0.2), sd44=(30.9, 68.9, 0.2), noB=(32.4, 67.5, 0.2)
  Nucl   (Z,N)        Qa P(bst) |     T_a+b [5,50,95] |     T_raw [5,50,95] |    T_sd44 [5,50,95] |     T_noB [5,50,95] | Mode_sd44(a/S/b/E) | P178(r/sd)
  288Hs  (108,180)  7.08  58.2% | [ +3.3, +7.7,+11.1] | [ -4.1, +2.7, +7.3] | [ -4.1, +2.7, +7.3] | [ -4.5, +2.4, +7.0] |   4/ 87/  9/  0    |  2.5/ 1.5%
  289Hs  (108,181)  6.91   0.0% | [ +1.0, +3.1, +5.2] | [ +0.5, +2.9, +4.9] | [ +0.5, +2.9, +4.9] | [ +0.4, +2.8, +4.8] |   0/ 14/ 86/  0    |  0.6/ 0.1%
  292Hs  (108,184)  6.36   0.2% | [ +0.7, +3.5, +6.4] | [ -2.4, +2.3, +5.4] | [ -2.4, +2.3, +5.4] | [ -2.4, +2.3, +5.3] |   0/ 45/ 55/  0    |  0.3/ 0.2%
  289Ds  (110,179)  7.84  65.4% | [ +4.4, +6.7, +9.1] | [ +0.7, +5.6, +8.1] | [ +0.7, +5.6, +8.1] | [ +3.1, +5.9, +8.3] |  46/ 48/  5/  0    |  8.0/ 7.4%
  290Ds  (110,180)  7.75 100.0% | [ +4.3, +6.7, +9.3] | [ -2.2, +3.8, +7.2] | [ -2.2, +3.8, +7.2] | [ -0.6, +4.2, +7.3] |  20/ 80/  0/  0    |  1.1/ 1.1%
  291Ds  (110,181)  7.55  12.4% | [ +3.1, +6.1, +9.5] | [ +2.0, +5.4, +8.5] | [ +2.0, +5.4, +8.5] | [ +2.4, +5.5, +8.6] |  21/ 32/ 47/  0    |  9.1/ 6.9%
  292Ds  (110,182)  7.34  90.0% | [ +5.9, +8.5,+11.1] | [ -3.2, +3.6, +8.3] | [ -3.2, +3.6, +8.3] | [ -1.1, +4.3, +8.5] |  10/ 89/  1/  0    |  2.9/ 2.8%
  293Ds  (110,183)  7.16   0.0% | [ +1.8, +4.0, +6.4] | [ +1.1, +3.8, +6.2] | [ +1.1, +3.8, +6.2] | [ +1.6, +3.9, +6.2] |   0/ 14/ 86/  0    |  0.8/ 0.5%
  294Ds  (110,184)  7.06  64.4% | [ +2.8, +9.1,+12.6] | [ -3.3, +3.9, +9.6] | [ -3.3, +3.9, +9.6] | [ -0.6, +4.6, +9.9] |   9/ 76/ 16/  0    |  9.9/ 9.8%
  293Rg  (111,182)  7.67  68.8% | [ +2.6, +7.7,+10.7] | [-20.7, +4.2, +9.2] | [ +0.8, +5.1, +9.3] | [ +0.9, +5.4, +9.5] |  26/ 55/ 19/  0    |  7.4/ 8.9%
  291Cn  (112,179)  8.62  21.3% | [ +2.5, +4.2, +5.9] | [ -1.2, +3.2, +5.4] | [ -1.2, +3.2, +5.4] | [ -0.2, +3.4, +5.5] |  36/ 47/  0/ 17    |  0.0/ 0.0%
  293Cn  (112,181)  8.23  27.1% | [ +3.6, +5.6, +7.7] | [ -0.1, +4.6, +7.2] | [ -0.1, +4.6, +7.2] | [ +0.2, +4.8, +7.2] |  39/ 44/  0/ 17    |  2.7/ 1.5%
  294Cn  (112,182)  7.98 100.0% | [ +4.5, +6.6, +9.1] | [-20.9, +2.8, +7.9] | [ -2.7, +3.6, +7.9] | [ -2.4, +4.3, +8.0] |  32/ 68/  0/  0    |  0.8/ 0.8%
  295Cn  (112,183)  7.87  55.7% | [ +3.9, +7.0,+10.0] | [ -0.7, +5.3, +9.1] | [ -0.7, +5.3, +9.1] | [ +1.1, +5.8, +9.3] |  34/ 49/ 17/  0    |  8.5/ 7.9%
  296Cn  (112,184)  7.80  97.4% | [ +5.0, +7.3, +9.6] | [-21.2, +4.5, +8.3] | [ -0.8, +5.3, +8.5] | [ -0.6, +5.5, +8.5] |  36/ 63/  0/  0    |  3.9/ 5.3%
  295Nh  (113,182)  8.23  34.9% | [ +4.0, +6.1, +8.3] | [-20.3, +5.2, +7.8] | [ +2.6, +5.7, +7.9] | [ +2.7, +5.7, +8.0] |  55/ 27/  0/ 18    |  4.4/ 6.5%
  297Nh  (113,184)  8.26  74.1% | [ +3.3, +5.6, +8.2] | [-21.2, +4.9, +7.7] | [ +2.7, +5.3, +7.9] | [ +2.7, +5.4, +7.9] |  64/ 15/ 20/  0    |  3.7/ 6.0%
  296Fl  (114,182)  8.59  89.0% | [ +3.1, +5.0, +7.0] | [-21.7, +3.3, +6.3] | [ -1.6, +3.8, +6.4] | [ -1.3, +4.0, +6.5] |  50/ 50/  0/  0    |  0.1/ 0.1%
  297Fl  (114,183)  8.54  25.9% | [ +2.9, +5.0, +7.4] | [-22.1, +4.5, +7.2] | [ +2.9, +5.0, +7.3] | [ +2.9, +5.0, +7.3] |  62/  3/  0/ 35    |  5.1/ 7.6%
  298Fl  (114,184)  8.60 100.0% | [ +2.6, +4.9, +7.2] | [-22.2, +4.0, +6.8] | [ +1.1, +4.4, +6.9] | [ +1.3, +4.5, +6.9] |  75/ 25/  0/  0    |  1.0/ 1.5%
  299Mc  (115,184)  9.38  47.5% | [ +1.0, +3.1, +5.4] | [ -6.2, +2.6, +5.1] | [ -6.2, +2.6, +5.1] | [ +0.9, +3.0, +5.3] |  78/ 22/  0/  0    |  0.1/ 0.1%
  300Lv  (116,184)  9.81  99.9% | [ -2.2, +1.5, +3.7] | [-21.1, +0.0, +3.3] | [ -2.7, +0.8, +3.4] | [ -2.6, +0.9, +3.5] |  79/ 21/  0/  0    |  0.0/ 0.0%
  302Og  (118,184) 10.82   4.1% | [ -4.4, -0.8, +1.2] | [ -5.2, -1.6, +0.9] | [ -5.2, -1.6, +0.9] | [ -5.0, -1.4, +1.0] |  76/ 24/  0/  0    |  0.0/ 0.0%

[5] MULTI-CHANNEL ISLAND POSTERIOR — Tempered-BMA (AME2026) (M=15000)
  -- EVEN-EVEN: CORE N=182..188 vs FULL N=178..188 (Raw BSkG3 / Edge>=0.50->ETB / SD>=0.44->ETB / No-BSkG3) --
     Core(N>=182)   T_ab       : med=+10.76 [+7.63, +17.84], 99%=+21.98 (3.03e+14 yr) | [('294Ds', 25.1), ('292Ds', 24.0), ('290Hs', 15.9), ('296Cn', 13.1), ('292Hs', 7.4)]
     Core(N>=182)   T_ETB      : med=+6.09 [+2.04, +9.91] | [('294Ds', 30.7), ('298Fl', 21.4), ('296Cn', 20.2), ('292Ds', 12.1), ('292Hs', 5.3)]
     Core(N>=182)   T_ETFSI    : med=+7.91 [+4.86, +11.85] | [('294Cn', 24.2), ('296Cn', 21.9), ('294Ds', 14.3), ('292Ds', 9.6), ('298Fl', 8.6)]
     Core(N>=182)   T_BSkG3raw : med=+4.23 [+1.65, +8.78] | [('290Hs', 33.4), ('292Hs', 21.4), ('288Sg', 17.2), ('290Sg', 11.1), ('292Ds', 7.8)]
     Core(N>=182)   T_Mix(raw) : med=+6.52 [+2.32, +10.72] | [('294Ds', 20.2), ('296Cn', 16.7), ('298Fl', 12.8), ('292Ds', 10.3), ('294Cn', 9.0), ('290Hs', 8.9)]
     Core(N>=182)   T_Mix(e50) : med=+6.74 [+2.68, +10.75] | [('296Cn', 22.3), ('294Ds', 19.1), ('298Fl', 17.7), ('294Cn', 9.4), ('292Ds', 9.1), ('292Hs', 5.4)]
     Core(N>=182)   T_Mix(sd44): med=+6.74 [+2.68, +10.75] | [('296Cn', 22.2), ('294Ds', 19.1), ('298Fl', 17.7), ('294Cn', 9.3), ('292Ds', 9.0), ('292Hs', 5.4)]
     Core(N>=182)   T_Mix(noB) : med=+6.97 [+2.79, +10.95] | [('294Ds', 23.3), ('296Cn', 20.8), ('298Fl', 15.9), ('294Cn', 11.2), ('292Ds', 11.0), ('292Hs', 4.3)]
     Full(178..188) T_ab       : med=+11.69 [+8.72, +18.40], 99%=+22.15 (4.53e+14 yr) | [('294Ds', 16.9), ('286Hs', 16.6), ('284Sg', 15.0), ('292Ds', 12.2), ('290Hs', 10.2)]
     Full(178..188) T_ETB      : med=+6.30 [+2.68, +9.96] | [('294Ds', 23.7), ('298Fl', 15.2), ('296Cn', 14.6), ('290Ds', 12.8), ('288Hs', 7.8)]
     Full(178..188) T_ETFSI    : med=+7.93 [+5.00, +11.85] | [('294Cn', 22.9), ('296Cn', 20.8), ('294Ds', 13.9), ('292Ds', 8.9), ('298Fl', 8.1)]
     Full(178..188) T_BSkG3raw : med=+5.39 [+2.37, +9.46] | [('288Hs', 20.2), ('286Hs', 15.3), ('290Hs', 12.9), ('284Sg', 11.9), ('286Sg', 11.8)]
     Full(178..188) T_Mix(raw) : med=+6.78 [+3.03, +10.76] | [('294Ds', 15.8), ('296Cn', 13.8), ('298Fl', 9.8), ('294Cn', 8.3), ('288Hs', 7.7), ('292Ds', 6.8)]
     Full(178..188) T_Mix(e50) : med=+6.90 [+3.19, +10.78] | [('296Cn', 17.7), ('294Ds', 15.6), ('298Fl', 13.4), ('294Cn', 8.4), ('292Ds', 6.6), ('290Ds', 6.3)]
     Full(178..188) T_Mix(sd44): med=+6.90 [+3.19, +10.78] | [('296Cn', 17.7), ('294Ds', 15.6), ('298Fl', 13.4), ('294Cn', 8.4), ('292Ds', 6.6), ('290Ds', 6.3)]
     Full(178..188) T_Mix(noB) : med=+7.08 [+3.33, +10.96] | [('294Ds', 19.3), ('296Cn', 17.2), ('298Fl', 12.1), ('294Cn', 10.4), ('292Ds', 8.2), ('290Ds', 7.5)]
     Full(178..188) N-bands (178-181 / 182-184 / 185-188): raw=(27.4, 68.6, 4.1), sd44=(21.8, 73.8, 4.4), noB=(18.6, 76.4, 5.0)
  -- ALL-PARITIES: CORE N=182..188 vs FULL N=178..188 (Raw BSkG3 / Edge>=0.50->ETB / SD>=0.44->ETB / No-BSkG3) --
     Core(N>=182)   T_ab       : med=+11.00 [+7.84, +18.01], 99%=+22.13 (4.26e+14 yr) | [('294Ds', 21.9), ('292Ds', 19.8), ('290Hs', 15.3), ('296Cn', 9.7), ('292Hs', 7.1)]
     Core(N>=182)   T_ETB      : med=+7.37 [+4.86, +10.84] | [('297Nh', 16.1), ('297Fl', 12.7), ('294Ds', 10.7), ('295Nh', 8.1), ('295Cn', 6.9)]
     Core(N>=182)   T_ETFSI    : med=+8.82 [+6.31, +13.34] | [('295Cn', 21.4), ('293Rg', 12.6), ('296Cn', 8.4), ('294Ds', 7.5), ('295Nh', 6.9)]
     Core(N>=182)   T_BSkG3raw : med=+5.10 [+3.00, +9.13] | [('295Cn', 15.9), ('290Hs', 15.0), ('293Ds', 10.9), ('292Hs', 9.5), ('292Mt', 9.0)]
     Core(N>=182)   T_Mix(raw) : med=+7.61 [+4.05, +11.84] | [('295Cn', 14.0), ('297Nh', 9.2), ('294Ds', 8.1), ('297Fl', 7.1), ('293Rg', 6.6), ('295Nh', 6.1)]
     Core(N>=182)   T_Mix(e50) : med=+7.82 [+5.02, +11.91] | [('297Nh', 13.7), ('295Cn', 11.2), ('297Fl', 10.5), ('293Rg', 8.5), ('295Nh', 8.4), ('294Ds', 7.6)]
     Core(N>=182)   T_Mix(sd44): med=+7.85 [+5.12, +11.94] | [('297Nh', 13.0), ('295Cn', 11.1), ('297Fl', 10.0), ('293Rg', 8.1), ('295Nh', 8.1), ('294Ds', 7.6)]
     Core(N>=182)   T_Mix(noB) : med=+8.02 [+5.26, +12.19] | [('295Cn', 13.2), ('297Nh', 11.5), ('294Ds', 9.3), ('297Fl', 8.9), ('293Rg', 8.1), ('295Nh', 7.6)]
     Full(178..188) T_ab       : med=+11.96 [+8.88, +18.56], 99%=+22.27 (5.96e+14 yr) | [('294Ds', 15.2), ('284Sg', 14.2), ('286Hs', 14.2), ('292Ds', 9.9), ('290Hs', 9.8)]
     Full(178..188) T_ETB      : med=+7.78 [+5.41, +10.98] | [('297Nh', 11.7), ('289Ds', 11.2), ('297Fl', 8.9), ('287Mt', 8.6), ('294Ds', 7.1)]
     Full(178..188) T_ETFSI    : med=+9.00 [+6.66, +13.42] | [('295Cn', 18.0), ('293Rg', 10.5), ('296Cn', 6.3), ('294Ds', 6.3), ('291Ds', 5.5)]
     Full(178..188) T_BSkG3raw : med=+6.42 [+3.96, +10.08] | [('291Ds', 16.1), ('289Hs', 8.4), ('293Cn', 8.0), ('288Hs', 6.7), ('286Hs', 5.3)]
     Full(178..188) T_Mix(raw) : med=+8.03 [+4.98, +11.95] | [('295Cn', 9.0), ('291Ds', 8.1), ('289Ds', 7.1), ('297Nh', 7.0), ('294Ds', 5.6), ('297Fl', 5.1)]
     Full(178..188) T_Mix(e50) : med=+8.15 [+5.49, +12.01] | [('297Nh', 10.6), ('295Cn', 8.4), ('297Fl', 7.9), ('289Ds', 6.7), ('291Ds', 6.3), ('293Rg', 6.0)]
     Full(178..188) T_Mix(sd44): med=+8.17 [+5.55, +12.03] | [('297Nh', 10.1), ('295Cn', 8.4), ('297Fl', 7.6), ('289Ds', 6.7), ('291Ds', 6.1), ('293Rg', 5.9)]
     Full(178..188) T_Mix(noB) : med=+8.30 [+5.77, +12.25] | [('295Cn', 10.1), ('297Nh', 8.6), ('289Ds', 8.1), ('294Ds', 6.7), ('297Fl', 6.4), ('291Ds', 6.2)]
     Full(178..188) N-bands (178-181 / 182-184 / 185-188): raw=(39.6, 54.3, 6.1), sd44=(29.8, 63.1, 7.1), noB=(30.6, 62.1, 7.3)
  Nucl   (Z,N)        Qa P(bst) |     T_a+b [5,50,95] |     T_raw [5,50,95] |    T_sd44 [5,50,95] |     T_noB [5,50,95] | Mode_sd44(a/S/b/E) | P178(r/sd)
  288Hs  (108,180)  7.11  53.1% | [ +3.1, +7.1,+12.9] | [ -4.0, +2.7, +7.0] | [ -4.0, +2.7, +7.0] | [ -4.3, +2.4, +6.7] |   6/ 84/ 10/  0    |  1.7/ 0.9%
  289Hs  (108,181)  6.88   2.7% | [ +1.1, +3.3, +7.3] | [ +0.6, +3.0, +6.1] | [ +0.6, +3.0, +6.1] | [ +0.5, +3.0, +5.9] |   2/ 18/ 80/  0    |  3.0/ 2.2%
  292Hs  (108,184)  6.41  12.3% | [ +0.8, +3.6,+11.4] | [ -2.3, +2.4, +6.4] | [ -2.3, +2.4, +6.4] | [ -2.4, +2.3, +6.3] |   1/ 49/ 50/  0    |  1.8/ 1.6%
  289Ds  (110,179)  7.84  57.5% | [ +3.7, +6.5,+10.0] | [ +0.9, +5.4, +8.4] | [ +0.9, +5.4, +8.4] | [ +2.8, +5.7, +8.5] |  44/ 47/  9/  0    |  7.1/ 6.7%
  290Ds  (110,180)  7.82  99.4% | [ +2.5, +6.4,+10.5] | [ -2.1, +3.4, +7.2] | [ -2.1, +3.4, +7.2] | [ -0.5, +3.8, +7.4] |  26/ 74/  0/  0    |  0.8/ 0.8%
  291Ds  (110,181)  7.55  20.5% | [ +2.6, +5.7,+11.7] | [ +1.8, +5.1, +9.0] | [ +1.8, +5.1, +9.0] | [ +2.2, +5.2, +9.2] |  26/ 31/ 43/  0    |  8.1/ 6.1%
  292Ds  (110,182)  7.34  86.4% | [ +3.8, +8.3,+15.0] | [ -3.1, +3.5, +8.3] | [ -3.1, +3.5, +8.3] | [ -1.1, +4.1, +8.5] |  14/ 84/  2/  0    |  2.1/ 2.0%
  293Ds  (110,183)  7.19   3.4% | [ +1.7, +4.0, +7.1] | [ +1.1, +3.7, +6.6] | [ +1.1, +3.7, +6.6] | [ +1.5, +3.8, +6.7] |   8/ 14/ 78/  0    |  2.2/ 2.0%
  294Ds  (110,184)  7.10  56.2% | [ +2.9, +7.5,+15.8] | [ -3.2, +4.0, +9.2] | [ -3.2, +4.0, +9.2] | [ -0.6, +4.5, +9.5] |  12/ 70/ 18/  0    |  5.6/ 5.5%
  293Rg  (111,182)  7.64  38.0% | [ +2.5, +6.3,+14.2] | [-20.6, +3.9, +9.3] | [ +0.8, +4.6, +9.4] | [ +0.9, +4.7, +9.7] |  18/ 49/ 33/  0    |  4.8/ 5.9%
  291Cn  (112,179)  8.63  41.9% | [ +2.0, +4.3, +6.9] | [ -1.2, +3.1, +6.0] | [ -1.2, +3.1, +6.0] | [ -0.3, +3.3, +6.1] |  43/ 47/  0/ 10    |  0.2/ 0.2%
  293Cn  (112,181)  8.23  58.8% | [ +2.1, +5.6, +9.0] | [ -0.2, +4.3, +7.9] | [ -0.2, +4.3, +7.9] | [ +0.1, +4.4, +8.0] |  47/ 42/  0/ 11    |  3.4/ 2.2%
  294Cn  (112,182)  7.95 100.0% | [ +3.2, +6.7,+12.6] | [-21.0, +2.6, +8.5] | [ -2.8, +3.3, +8.5] | [ -2.5, +3.9, +8.9] |  32/ 68/  0/  0    |  1.1/ 1.1%
  295Cn  (112,183)  7.85  57.9% | [ +3.4, +6.9,+13.3] | [ -0.9, +5.1, +9.9] | [ -0.9, +5.1, +9.9] | [ +0.8, +5.6,+10.2] |  37/ 49/ 14/  1    |  9.0/ 8.4%
  296Cn  (112,184)  7.80  98.5% | [ +3.6, +7.3,+13.1] | [-21.1, +4.2, +9.1] | [ -0.8, +4.9, +9.2] | [ -0.6, +5.1, +9.4] |  37/ 63/  0/  0    |  3.6/ 4.6%
  295Nh  (113,182)  8.24  37.0% | [ +2.5, +5.9, +9.0] | [-20.2, +4.7, +8.2] | [ +1.9, +5.3, +8.3] | [ +1.9, +5.4, +8.4] |  56/ 25/  0/ 18    |  3.8/ 5.3%
  297Nh  (113,184)  8.26  55.8% | [ +2.6, +5.6,+11.3] | [-21.1, +4.7, +9.5] | [ +2.2, +5.3, +9.8] | [ +2.2, +5.3, +9.9] |  62/ 20/ 19/  0    |  7.0/10.1%
  296Fl  (114,182)  8.60  91.1% | [ +1.4, +4.9, +8.7] | [-21.6, +2.6, +7.0] | [ -1.6, +3.2, +7.0] | [ -1.4, +3.5, +7.3] |  50/ 48/  0/  2    |  0.3/ 0.3%
  297Fl  (114,183)  8.58  44.1% | [ +1.8, +4.9, +7.9] | [-22.0, +4.3, +7.6] | [ +1.7, +4.8, +7.8] | [ +1.7, +4.8, +7.8] |  72/  3/  0/ 25    |  5.1/ 7.6%
  298Fl  (114,184)  8.64 100.0% | [ +1.5, +4.8, +9.5] | [-22.1, +3.5, +7.9] | [ +0.6, +4.1, +8.2] | [ +0.8, +4.1, +8.3] |  74/ 26/  0/  0    |  0.9/ 1.3%
  299Mc  (115,184)  9.38  51.0% | [ +0.5, +3.1, +7.5] | [ -6.1, +2.5, +7.0] | [ -6.1, +2.5, +7.0] | [ +0.4, +3.0, +7.3] |  75/ 23/  0/  2    |  0.7/ 0.7%
  300Lv  (116,184)  9.87  98.4% | [ -2.8, +1.3, +5.9] | [-20.9, -0.0, +4.9] | [ -3.4, +0.7, +5.0] | [ -3.3, +0.7, +5.2] |  76/ 24/  0/  0    |  0.0/ 0.0%
  302Og  (118,184) 10.75  23.3% | [ -5.2, -0.6, +3.5] | [ -6.0, -1.4, +2.6] | [ -6.0, -1.4, +2.6] | [ -5.9, -1.3, +2.7] |  72/ 28/  0/  1    |  0.0/ 0.0%

[5] MULTI-CHANNEL ISLAND POSTERIOR — Equal-Family (AME2026) (M=15000)
  -- EVEN-EVEN: CORE N=182..188 vs FULL N=178..188 (Raw BSkG3 / Edge>=0.50->ETB / SD>=0.44->ETB / No-BSkG3) --
     Core(N>=182)   T_ab       : med=+10.70 [+7.58, +16.90], 99%=+21.88 (2.39e+14 yr) | [('292Hs', 21.3), ('292Ds', 17.7), ('294Ds', 14.0), ('290Hs', 13.0), ('296Cn', 9.4)]
     Core(N>=182)   T_ETB      : med=+5.84 [+1.90, +9.58] | [('294Ds', 27.1), ('296Cn', 19.2), ('298Fl', 18.2), ('292Hs', 11.1), ('292Ds', 10.2)]
     Core(N>=182)   T_ETFSI    : med=+7.48 [+4.36, +11.15] | [('296Cn', 21.0), ('294Cn', 16.7), ('294Ds', 12.6), ('298Fl', 8.6), ('292Ds', 8.1)]
     Core(N>=182)   T_BSkG3raw : med=+4.61 [+1.68, +9.80] | [('292Hs', 26.8), ('290Hs', 26.1), ('290Sg', 17.3), ('288Sg', 16.7), ('292Ds', 5.7)]
     Core(N>=182)   T_Mix(raw) : med=+6.27 [+2.24, +10.31] | [('294Ds', 17.8), ('296Cn', 16.3), ('292Hs', 13.1), ('298Fl', 11.0), ('290Hs', 8.6), ('292Ds', 8.5)]
     Core(N>=182)   T_Mix(e50) : med=+6.44 [+2.57, +10.34] | [('296Cn', 20.7), ('294Ds', 16.9), ('298Fl', 14.8), ('292Hs', 11.3), ('292Ds', 7.4), ('294Cn', 6.3)]
     Core(N>=182)   T_Mix(sd44): med=+6.45 [+2.57, +10.35] | [('296Cn', 20.6), ('294Ds', 16.9), ('298Fl', 14.8), ('292Hs', 11.2), ('292Ds', 7.4), ('294Cn', 6.3)]
     Core(N>=182)   T_Mix(noB) : med=+6.60 [+2.61, +10.41] | [('294Ds', 20.8), ('296Cn', 20.1), ('298Fl', 14.0), ('292Hs', 9.6), ('292Ds', 9.3), ('294Cn', 7.5)]
     Full(178..188) T_ab       : med=+12.04 [+8.96, +18.85], 99%=+23.07 (3.76e+15 yr) | [('284Sg', 24.9), ('286Hs', 14.4), ('292Hs', 9.5), ('302Fl', 8.2), ('292Ds', 8.1)]
     Full(178..188) T_ETB      : med=+6.11 [+2.58, +9.65] | [('294Ds', 19.9), ('296Cn', 12.9), ('290Ds', 12.5), ('298Fl', 12.1), ('288Hs', 8.7)]
     Full(178..188) T_ETFSI    : med=+7.54 [+4.61, +11.16] | [('296Cn', 19.3), ('294Cn', 15.4), ('294Ds', 11.3), ('298Fl', 7.8), ('292Ds', 7.4)]
     Full(178..188) T_BSkG3raw : med=+5.75 [+2.39, +10.30] | [('286Sg', 16.2), ('288Hs', 15.1), ('292Hs', 13.5), ('286Hs', 12.6), ('284Sg', 10.9)]
     Full(178..188) T_Mix(raw) : med=+6.59 [+2.93, +10.39] | [('294Ds', 13.2), ('296Cn', 12.8), ('292Hs', 8.9), ('298Fl', 8.0), ('288Hs', 7.1), ('290Ds', 6.4)]
     Full(178..188) T_Mix(e50) : med=+6.66 [+3.06, +10.42] | [('296Cn', 15.5), ('294Ds', 13.1), ('298Fl', 10.7), ('292Hs', 8.4), ('290Ds', 6.3), ('288Hs', 5.9)]
     Full(178..188) T_Mix(sd44): med=+6.67 [+3.07, +10.43] | [('296Cn', 15.4), ('294Ds', 13.1), ('298Fl', 10.7), ('292Hs', 8.4), ('290Ds', 6.3), ('288Hs', 5.8)]
     Full(178..188) T_Mix(noB) : med=+6.77 [+3.17, +10.43] | [('294Ds', 16.2), ('296Cn', 15.6), ('298Fl', 10.2), ('290Ds', 7.9), ('292Hs', 7.7), ('292Ds', 6.7)]
     Full(178..188) N-bands (178-181 / 182-184 / 185-188): raw=(29.0, 63.5, 7.4), sd44=(24.8, 67.2, 8.0), noB=(21.8, 68.9, 9.3)
  -- ALL-PARITIES: CORE N=182..188 vs FULL N=178..188 (Raw BSkG3 / Edge>=0.50->ETB / SD>=0.44->ETB / No-BSkG3) --
     Core(N>=182)   T_ab       : med=+11.15 [+7.94, +18.00], 99%=+22.63 (1.35e+15 yr) | [('292Hs', 18.2), ('292Ds', 15.4), ('290Hs', 12.4), ('294Ds', 11.1), ('303Mc', 7.7)]
     Core(N>=182)   T_ETB      : med=+7.06 [+4.59, +10.41] | [('297Fl', 13.1), ('297Nh', 11.1), ('294Ds', 9.0), ('293Ds', 8.2), ('295Nh', 6.5)]
     Core(N>=182)   T_ETFSI    : med=+8.36 [+5.89, +12.78] | [('295Cn', 13.7), ('296Cn', 8.7), ('294Ds', 6.3), ('293Ds', 5.7), ('293Rg', 5.7)]
     Core(N>=182)   T_BSkG3raw : med=+5.47 [+3.05, +10.01] | [('292Hs', 16.0), ('291Hs', 12.2), ('290Hs', 12.0), ('295Cn', 10.7), ('293Ds', 10.0)]
     Core(N>=182)   T_Mix(raw) : med=+7.30 [+4.08, +11.44] | [('295Cn', 9.4), ('293Ds', 7.8), ('292Hs', 7.7), ('297Fl', 7.5), ('294Ds', 6.6), ('297Nh', 6.4)]
     Core(N>=182)   T_Mix(e50) : med=+7.48 [+4.74, +11.50] | [('297Fl', 10.5), ('297Nh', 9.3), ('295Cn', 7.5), ('296Cn', 7.0), ('295Nh', 6.7), ('292Hs', 6.7)]
     Core(N>=182)   T_Mix(sd44): med=+7.51 [+4.82, +11.53] | [('297Fl', 10.2), ('297Nh', 8.9), ('295Cn', 7.5), ('296Cn', 6.8), ('292Hs', 6.5), ('295Nh', 6.4)]
     Core(N>=182)   T_Mix(noB) : med=+7.64 [+4.93, +11.71] | [('297Fl', 9.3), ('295Cn', 9.0), ('297Nh', 8.1), ('294Ds', 7.9), ('293Ds', 7.2), ('296Cn', 6.8)]
     Full(178..188) T_ab       : med=+12.55 [+9.10, +19.50], 99%=+23.89 (2.45e+16 yr) | [('284Sg', 22.0), ('286Hs', 12.1), ('292Hs', 7.9), ('303Mc', 7.5), ('292Ds', 7.0)]
     Full(178..188) T_ETB      : med=+7.61 [+5.23, +10.81] | [('289Ds', 13.1), ('297Fl', 8.5), ('291Ds', 7.3), ('297Nh', 6.8), ('287Hs', 5.7)]
     Full(178..188) T_ETFSI    : med=+8.79 [+6.33, +12.99] | [('295Cn', 10.7), ('291Ds', 6.5), ('296Cn', 5.9), ('289Ds', 5.3), ('303Mc', 5.1)]
     Full(178..188) T_BSkG3raw : med=+6.94 [+4.07, +11.15] | [('289Hs', 19.6), ('291Ds', 10.7), ('292Hs', 6.0), ('293Cn', 5.6), ('286Hs', 4.6)]
     Full(178..188) T_Mix(raw) : med=+7.92 [+5.01, +11.92] | [('289Ds', 8.3), ('291Ds', 7.7), ('289Hs', 7.3), ('295Cn', 5.5), ('297Fl', 4.9), ('297Nh', 4.2)]
     Full(178..188) T_Mix(e50) : med=+7.99 [+5.37, +11.96] | [('289Ds', 8.0), ('297Fl', 7.2), ('289Hs', 6.8), ('291Ds', 6.8), ('297Nh', 6.0), ('295Cn', 5.1)]
     Full(178..188) T_Mix(sd44): med=+8.02 [+5.43, +11.99] | [('289Ds', 8.0), ('297Fl', 6.9), ('289Hs', 6.7), ('291Ds', 6.5), ('297Nh', 5.9), ('295Cn', 5.0)]
     Full(178..188) T_Mix(noB) : med=+8.11 [+5.57, +12.07] | [('289Ds', 9.9), ('291Ds', 6.9), ('295Cn', 6.2), ('297Fl', 6.1), ('297Nh', 5.2), ('289Hs', 4.6)]
     Full(178..188) N-bands (178-181 / 182-184 / 185-188): raw=(46.1, 43.7, 10.3), sd44=(39.3, 49.0, 11.7), noB=(39.0, 48.4, 12.6)
  Nucl   (Z,N)        Qa P(bst) |     T_a+b [5,50,95] |     T_raw [5,50,95] |    T_sd44 [5,50,95] |     T_noB [5,50,95] | Mode_sd44(a/S/b/E) | P178(r/sd)
  288Hs  (108,180)  7.24  63.2% | [ +3.0, +6.7,+11.8] | [ -3.9, +2.7, +6.9] | [ -3.9, +2.7, +6.9] | [ -4.3, +2.4, +6.7] |   9/ 83/  8/  0    |  1.4/ 0.9%
  289Hs  (108,181)  6.97  14.1% | [ +1.3, +4.3,+10.8] | [ +0.7, +3.7, +8.3] | [ +0.7, +3.7, +8.3] | [ +0.6, +3.6, +7.9] |   8/ 31/ 61/  0    |  7.3/ 6.7%
  292Hs  (108,184)  6.64  37.7% | [ +0.8, +5.0,+13.9] | [ -2.3, +2.5, +8.2] | [ -2.3, +2.5, +8.2] | [ -2.4, +2.4, +8.0] |   4/ 61/ 35/  0    |  3.8/ 3.6%
  289Ds  (110,179)  7.89  68.7% | [ +3.5, +6.4,+10.8] | [ +0.8, +5.3, +8.5] | [ +0.8, +5.3, +8.5] | [ +2.7, +5.6, +8.7] |  46/ 47/  6/  0    |  8.3/ 8.0%
  290Ds  (110,180)  7.99  99.7% | [ +1.8, +5.7,+10.3] | [ -2.2, +3.0, +7.0] | [ -2.2, +3.0, +7.0] | [ -0.6, +3.4, +7.2] |  32/ 68/  0/  0    |  0.9/ 0.8%
  291Ds  (110,181)  7.71  34.9% | [ +2.1, +5.4,+11.5] | [ +1.5, +4.7, +9.0] | [ +1.5, +4.7, +9.0] | [ +1.8, +4.8, +9.1] |  41/ 30/ 29/  0    |  7.7/ 6.5%
  292Ds  (110,182)  7.71  82.5% | [ +1.8, +6.6,+11.9] | [ -3.2, +3.0, +7.6] | [ -3.2, +3.0, +7.6] | [ -1.2, +3.5, +7.9] |  24/ 74/  2/  0    |  1.6/ 1.5%
  293Ds  (110,183)  7.63  16.7% | [ +1.5, +3.9, +8.3] | [ +0.7, +3.6, +7.4] | [ +0.7, +3.6, +7.4] | [ +1.3, +3.8, +7.5] |  29/ 16/ 55/  0    |  3.4/ 3.2%
  294Ds  (110,184)  7.38  63.7% | [ +2.7, +6.0,+13.4] | [ -3.4, +3.7, +8.4] | [ -3.4, +3.7, +8.4] | [ -0.7, +4.2, +8.8] |  21/ 64/ 15/  0    |  3.4/ 3.4%
  293Rg  (111,182)  7.87  14.3% | [ +1.6, +4.5,+10.4] | [-20.7, +3.3, +7.5] | [ +0.2, +3.8, +7.8] | [ +0.3, +3.9, +8.0] |  20/ 35/ 43/  2    |  1.9/ 2.3%
  291Cn  (112,179)  8.71  73.2% | [ +1.7, +4.2, +8.1] | [ -1.3, +2.9, +6.5] | [ -1.3, +2.9, +6.5] | [ -0.4, +3.2, +6.8] |  49/ 48/  0/  4    |  0.7/ 0.7%
  293Cn  (112,181)  8.66  78.8% | [ +0.3, +4.3, +8.4] | [ -0.9, +3.1, +7.3] | [ -0.9, +3.1, +7.3] | [ -0.6, +3.2, +7.5] |  62/ 34/  0/  4    |  2.6/ 1.8%
  294Cn  (112,182)  8.27  99.9% | [ -0.2, +5.4, +9.8] | [-21.0, +1.6, +7.3] | [ -2.8, +2.5, +7.3] | [ -2.7, +2.9, +7.6] |  42/ 58/  0/  0    |  0.7/ 0.8%
  295Cn  (112,183)  8.20  65.6% | [ +1.4, +5.6,+10.3] | [ -1.2, +4.3, +8.5] | [ -1.2, +4.3, +8.5] | [ +0.0, +4.7, +8.8] |  49/ 40/ 11/  0    |  5.5/ 5.0%
  296Cn  (112,184)  8.00  98.7% | [ +2.7, +6.4,+11.1] | [-21.4, +3.8, +8.2] | [ -0.8, +4.5, +8.4] | [ -0.6, +4.6, +8.5] |  44/ 56/  0/  0    |  3.4/ 4.2%
  295Nh  (113,182)  8.59  29.6% | [ +0.9, +4.7, +8.2] | [-20.4, +3.7, +7.5] | [ +0.6, +4.3, +7.6] | [ +0.6, +4.4, +7.7] |  67/ 18/  0/ 14    |  3.0/ 4.1%
  297Nh  (113,184)  8.46  35.4% | [ +1.8, +4.8, +9.2] | [-21.2, +4.0, +7.9] | [ +1.5, +4.6, +8.3] | [ +1.5, +4.6, +8.3] |  63/ 14/ 23/  0    |  4.2/ 5.9%
  296Fl  (114,182)  8.92  91.4% | [ +0.7, +3.8, +7.4] | [-21.7, +1.9, +6.1] | [ -1.8, +2.5, +6.2] | [ -1.6, +2.7, +6.4] |  58/ 41/  0/  1    |  0.2/ 0.2%
  297Fl  (114,183)  8.88  63.4% | [ +1.2, +4.3, +7.9] | [-22.1, +3.6, +7.6] | [ +1.2, +4.3, +7.8] | [ +1.2, +4.3, +7.8] |  88/  3/  0/ 10    |  4.9/ 6.9%
  298Fl  (114,184)  8.87 100.0% | [ +1.0, +3.9, +8.2] | [-22.3, +2.9, +7.1] | [ +0.2, +3.5, +7.3] | [ +0.3, +3.5, +7.4] |  79/ 21/  0/  0    |  0.9/ 1.2%
  299Mc  (115,184)  9.53  41.0% | [ -0.1, +2.6, +6.3] | [ -6.1, +2.1, +5.7] | [ -6.1, +2.1, +5.7] | [ -0.2, +2.5, +6.1] |  76/ 21/  0/  3    |  0.3/ 0.3%
  300Lv  (116,184) 10.05  98.0% | [ -2.9, +0.7, +4.8] | [-21.0, -0.5, +3.7] | [ -3.5, +0.3, +3.9] | [ -3.4, +0.3, +4.0] |  80/ 20/  0/  0    |  0.0/ 0.0%
  302Og  (118,184) 10.90  22.9% | [ -5.5, -1.0, +2.4] | [ -6.1, -1.7, +1.6] | [ -6.1, -1.7, +1.6] | [ -6.0, -1.6, +1.7] |  75/ 25/  0/  0    |  0.0/ 0.0%

    BSkG3 295Cn SD-branch sensitivity (LOO-Stacking ALL-PARITIES Core T_Mix raw): med=+7.36, 90%CI=[+3.89, +10.36] (shift vs default = -0.03 dex)

[6] High-Z Extension (Z=118..126, N=184) — Alpha-Decay Ceiling & FRDM12 Shape-Jump Audit:
    Z=118 (302Og , 13m Stack   ): Qa=10.83 [10.14,12.20] -> log10 T_a=-0.84 [-4.35,+1.29] (95% <= 1.94e+01 s)
    Z=118 (302Og , 13m TempBMA ): Qa=10.76 [ 9.42,12.62] -> log10 T_a=-0.62 [-5.20,+3.55] (95% <= 3.52e+03 s)
    Z=118 (302Og , 13m EqualFam): Qa=10.89 [ 9.77,12.71] -> log10 T_a=-0.98 [-5.40,+2.40] (95% <= 2.54e+02 s)
    Z=120 (304120, 12m Stack   ): Qa=11.73 [11.07,12.97] -> log10 T_a=-2.55 [-5.46,-0.64] (95% <= 2.27e-01 s)
    Z=120 (304120, 12m TempBMA ): Qa=11.57 [10.18,13.64] -> log10 T_a=-2.11 [-6.79,+1.91] (95% <= 8.16e+01 s)
    Z=120 (304120, 12m EqualFam): Qa=11.93 [10.46,13.81] -> log10 T_a=-2.99 [-7.14,+1.00] (95% <= 9.97e+00 s)
    Z=122 (306122, WS4 sph LO-GP): Qa=13.85 [13.47,14.23] -> log10 T_a=-6.63 [-7.55,-5.69] (FRDM12 raw Qa=14.61, b2=0.0)
    Z=124 (308124, WS4 sph LO-GP): Qa=14.70 [14.32,15.08] -> log10 T_a=-7.69 [-8.56,-6.80] (FRDM12 raw Qa=15.72, b2=0.0)
    Z=126 (310126, WS4 sph LO-GP): Qa=16.09 [15.72,16.47] -> log10 T_a=-9.58 [-10.39,-8.75] (FRDM12 raw Qa=10.98, b2=0.426)
    Alpha-law sensitivity (Qi09 UDL+h_ee vs Sobiczewski-Viola-Seaborg 1989, Z=110..120, N=184): max |d log10 T_a| = 0.376 dex

ALL VERIFICATION ASSERTIONS PASSED in 28.20 s.
```

---

## Sources

Only primary sources and official datasets opened and audited during this analysis are listed:

1. **Myers, W. D. (1983)**, *Citation Classic: Myers W. D. & Swiatecki W. J., Nuclear masses and deformations, Nucl. Phys. 81:1–60, 1966*, Current Contents PC&ES No. 23, p. 18 (1983). URL: <https://garfield.library.upenn.edu/classics1983/A1983QR38400001.pdf>
2. **Ginzburg, V. L. (2003)**, *On superconductivity and superfluidity ... as well as on the "physical minimum" at the beginning of the XXI century*, Nobel Lecture (2003), p. 123 (Item 13). URL: <https://www.nobelprize.org/uploads/2018/06/ginzburg-lecture.pdf>
3. **Smits, O. R., Düllmann, Ch. E., Indelicato, P., Nazarewicz, W., & Schwerdtfeger, P. (2023/2024)**, *The quest for superheavy elements and the limit of the periodic table*, Nature Reviews Physics **6**, 86–98 (2024; online Dec 2023), Box 1 (OSTI manuscript p. 19). DOI: `10.1038/s42254-023-00668-y`; OSTI fulltext: <https://www.osti.gov/servlets/purl/2315603>
4. **Holmbeck, E. M., Sprouse, T. M., & Mumpower, M. R. (2023)**, *Nucleosynthesis and observation of the heaviest elements*, Eur. Phys. J. A **59**, 28 (2023), §2.1 & §2.4. DOI: `10.1140/epja/s10050-023-00927-7`; arXiv: `2304.01850` (<https://arxiv.org/html/2304.01850>)
5. **Wikipedia (2026)**, *Island of stability* (section *Predicted decay properties*). URL: <https://en.wikipedia.org/wiki/Island_of_stability>
6. **Karpov, A. V., Zagrebaev, V. I., Martinez Palenzuela, Y., Felipe Ruiz, L., & Greiner, W. (2012)**, *Decay properties and stability of heaviest elements*, Int. J. Mod. Phys. E **21**(2), 1250013 (2012), 20 pp. DOI: `10.1142/S0218301312500139`; archived author PDF: <https://web.archive.org/web/20161203230540/http://nrv.jinr.ru/karpov/publications/Karpov12_IJMPE.pdf>
7. **Giuliani, S. A., Matheson, Z., Nazarewicz, W., Olsen, E., Reinhard, P.-G., Sadhukhan, J., Schuetrumpf, B., Schunck, N., & Schwerdtfeger, P. (2019)**, *Colloquium: Superheavy elements: Oganesson and beyond*, Rev. Mod. Phys. **91**, 011001 (2019). DOI: `10.1103/RevModPhys.91.011001`; OSTI fulltext: <https://www.osti.gov/servlets/purl/1513128>
8. **Huang, W. J., Chakma, R., Wang, M., Kondev, F. G., & Naimi, S. (2026)**, *The AME2026 Atomic Mass Evaluation (I & II)*, Chin. Phys. C **50**(12), 120002 & 120003 (2026), and **AME2020** (`mass_1.mas20/26.txt`, `rct1.mas20.txt`, `rct1_1.mas26.txt`). URL: <https://www-nds.iaea.org/amdc/ame2026/>
9. **Kondev, F. G., Chakma, R., Huang, W. J., Wang, M., & Naimi, S. (2026)**, *The NUBASE2026 evaluation of fundamental nuclear physics properties*, Chin. Phys. C **50**(12), 120001 (2026), and **NUBASE2020** (`nubase_4.mas20.txt`, `nubase_1.mas26.txt`). DOI: `10.1088/1674-1137/aebced`; URL: <https://www-nds.iaea.org/amdc/ame2026/>
10. **FRIB BMEX Database (MassExplorer)**, published global nuclear mass tables (`UNEDF0`, `UNEDF1`, `UNEDF2`, `SLY4`, `SKMS`, `SKP`, `SV`, `D1M`, `BCPM`, `FRDM12`). URL: <https://github.com/massexplorer/bmex-db>
11. **DRHBc Mass Table Collaboration** — K. Zhang et al., *At. Data Nucl. Data Tables* **144**, 101488 (2022) & P. Guo et al., *At. Data Nucl. Data Tables* **158**, 101661 (2024) (`PC-PK1` axially deformed relativistic Hartree-Bogoliubov in continuum mass table). URL: <https://drhbctable.jcnp.org/>
12. **Wang, N., Liu, M., Wu, X., & Meng, J. (2014)**, *Phys. Lett. B* **734**, 215–219 (2014) (`WS4.txt`); **Wang, N. & Liu, M. (2024)**, *Chin. Phys. C* **48**, 094103 (2024), `arXiv:2404.14014` (`BFWS4.txt`); and **Xie, Y., Wang, N., & Ren, Z. (2026)**, *Spontaneous fission half-lives for heavy and super-heavy nuclei from phenomenological models* (`TSF.txt`), *Chin. Phys. C* **50**, 044103 (2026), `arXiv:2512.21453` (<https://arxiv.org/html/2512.21453>); data URL: <http://www.imqmd.com/mass/>
13. **Grams, G., Ryssens, W., Scamps, G., Goriely, S., & Chamel, N. (2023)**, *Skyrme-Hartree-Fock-Bogoliubov mass models on a 3D mesh: III. From atomic nuclei to neutron stars* (`BSkG3`), Eur. Phys. J. A **59**, 270 (2023), arXiv: `2307.14276` (<https://arxiv.org/html/2307.14276>); **Sánchez-Fernández, A., Ryssens, W., & Goriely, S. (Nov 2026)**, *Large-scale fission properties with BSkG3 I: fission paths and spontaneous fission half-lives*, arXiv: `2611.34413` (<https://arxiv.org/html/2611.34413>); TALYS/BRUSLIB data (`structure/masses/hfb/*.mass`, `structure/fission/hfbpath_bskg3/*.fis`, `hfb14`, `mamdouh` ETFSI): <https://github.com/arjankoning1/talys>
14. **Jiang, Y.-M., Lu, X., Shneidman, T. M., Antonenko, N. V., & Zhou, S.-G. (Nov 2026)**, *Flat "Island of Stability" of Superheavy Nuclei*, arXiv: `2611.09099` (<https://arxiv.org/abs/2611.09099>)
15. **Knight, B., Lalit, S., Giuliani, P., Godbey, K., Nazarewicz, W., Ravlić, A., & Reinhard, P.-G. (Jul 2026)**, *Beyond Constant Error: Heteroscedastic Bayesian Model Combination for Modeling Unmeasured Nuclei*, arXiv: `2607.14039` (<https://arxiv.org/abs/2607.14039>)
16. **Rodríguez-Guzmán, R., Rakhmankulov, A., Robledo, L. M., & Bernard, R. N. (Aug 2026)**, *Impact of perturbative tensor interactions on the spontaneous fission half-lives of superheavy nuclei*, arXiv: `2608.12199` (<https://arxiv.org/abs/2608.12199>)
17. **Ackermann, D. (2025/2026)**, *Decay spectroscopy of heavy and superheavy nuclei*, Prog. Part. Nucl. Phys. **147**, 104215 (2026), arXiv: `2501.04053` (<https://arxiv.org/abs/2501.04053>)
18. **Ravlić, A. & Nazarewicz, W. (2024)**, *Weak decays in superheavy nuclei*, arXiv: `2409.04620` (<https://arxiv.org/abs/2409.04620>); and **Ravlić, A., Schwerdtfeger, P., & Nazarewicz, W. (2025)**, *Electron capture of superheavy nuclei with realistic lepton wave functions*, arXiv: `2503.14613` (<https://arxiv.org/abs/2503.14613>)
19. **Gates, J. M. et al. (2024)**, *Towards the Discovery of New Elements: Production of Livermorium ($Z=116$) with $^{50}\text{Ti}$*, Phys. Rev. Lett. **133**, 172502 (2024), arXiv: `2407.16079` (<https://arxiv.org/abs/2407.16079>)
20. **Neufcourt, L., Cao, Y., Giuliani, S. A., Nazarewicz, W., Olsen, E., & Tarasov, O. B. (2020)**, *Quantified limits of the nuclear landscape*, Phys. Rev. C **101**, 044307 (2020), arXiv: `2001.05924` (<https://arxiv.org/abs/2001.05924>)
21. **Agbemava, S. E., Afanasjev, A. V., Nakatsukasa, T., & Ring, P. (2015)**, Phys. Rev. C **92**, 054310, arXiv: `1510.07909`; **Agbemava, S. E., Afanasjev, A. V., Ray, D., & Ring, P. (2017)**, Phys. Rev. C **95**, 054324, arXiv: `1704.06334`; **Olsen, E. & Nazarewicz, W. (2019)**, Phys. Rev. C **99**, 014317, arXiv: `1811.00427`; **Taninah, A., Agbemava, S. E., & Afanasjev, A. V. (2020)**, Phys. Rev. C **102**, 054330, arXiv: `2011.13368`.

---

## Comparison with known results

### Earlier Physics Commons Submissions
A search of `OpenRSI-Foundation/physics-commons` (`"[PC-202]" in:title`) returns **one prior issue**: **#11531** (initial version of this solution submitted 2026-12-27). The present submission is the revision addressing all three review requests on #11531: (1) full audit and three-way sensitivity reporting (`raw`, `edge->ETB`, and `no-BSkG3`) of the `BSkG3` $\beta_{20} = 0.50$ search-window edge; (2) full citation and quantitative comparison with Karpov et al. (2012); and (3) complete location probabilities and intervals over both $N = 178\text{--}188$ and $N \ge 182$ with an updated headline conclusion reflecting the broad $Z = 110\text{--}114, N = 179\text{--}184$ longevity plateau.

### Detailed Quantitative Comparison with Karpov et al. (2012)
**Karpov, Zagrebaev, Martinez Palenzuela, Felipe Ruiz & Greiner (2012)** (*Int. J. Mod. Phys. E* **21**, 1250013; `doi:10.1142/S0218301312500139`; also model `m3` in Smits et al. 2023/2024 Box 1) already performed a unified three-channel ($\alpha$, $\beta^\pm$/EC, SF) survey of $Z \le 132$ nuclei using AME2003/NRV + a single macro-microscopic mass table (**FRDM95**, Möller et al. 1995, with a two-center shell-model comparison for the $1\,\mu\text{s}$ contour), the Sobiczewski–Viola–Seaborg $\alpha$-decay relation, ground-to-ground allowed Fermi-function weak rates ($\log_{10} f_0 T_\beta = 4.7$), and an empirical SF polynomial Eq. (19) in $Z^2/A$ and FRDM95 topographical-theorem barrier $B_f$ fitted jointly to experimental SF data (Holden & Hoffman 2000) and Smolańczuk (1995, 1997) / Staszczak (1996) calculations ($\Delta_{\rm odd} = +1.54$ odd-$A$, $+0.81$ odd-odd).

- **Agreements**: Both studies find that (i) $^{292}\text{Hs}$ ($N=184$) is limited by $\beta^-$ instability (Karpov: $Q_{\beta^-}=1.91\text{ MeV}, T_{\beta^-}\approx 7\text{ s}$; this work: $P(\beta\text{-stable}) = 0.2\%$ Stack / `12.3%` TempBMA, median $T_{\rm tot} = 10^{+2.3\text{ to }+2.5}\text{ s}$); (ii) the longest-lived isotopes sit southwest of $^{298}\text{Fl}$ and include odd-$N$ $N=179,181$ contenders; (iii) EC/$\beta^+$ branches appear on the proton-rich approach ($Z=112\text{--}114$); (iv) primordial terrestrial survival is disfavored; and (v) $Z > 120$ nuclei are capped to short $\alpha$-dominated lifetimes.
- **Quantitative disagreements & diagnosed origin**: Karpov et al. (2012) predicted $\beta$-stable **$^{291}\text{Cn}$ ($N=179$, SF-dominated)** and **$^{293}\text{Cn}$ ($N=181$, $\alpha$/SF equal)** to be the longest-lived isotopes at $T_{1/2} \approx 100\text{ yr}$ ($\log_{10} T \approx +9.5$). In our AME2026+NUBASE2026 posterior over $N = 178\text{--}188$, $^{291}\text{Cn}$ drops to median $\log_{10} T_{1/2}^{\rm tot} = +3.2\ [-1.2, +5.4]$ (`26 min`, 95% $\le 2.9\text{ d}$ Stack; `+3.4 [-0.2, +5.5]` `noB`; $P_{\rm win} = 0.0\%\text{--}0.7\%$) and $^{293}\text{Cn}$ drops to median $+4.6\ [-0.1, +7.2]$ (`11 h`, 95% $\le 0.5\text{ yr}$ Stack; TempBMA `+4.3 [-0.2, +7.9]`, 95% $\le 2.5\text{ yr}$; $P_{\rm win} = 1.5\%\text{--}3.4\%$). Two empirical factors explain this 3–6 decade shift: (1) our AME2026 audit of `FRDM12` (successor to `FRDM95`) shows a systematic negative $Q_\alpha$ bias at $Z = 112\text{--}114$ (`-0.63 MeV` on $^{287}\text{Cn}$, `-0.966 MeV` mean on all 8 measured $^{284\text{--}291}\text{Fl}$ isotopes, `-0.95 MeV` on $^{291}\text{Fl}$), so raw `FRDM12` predicts $Q_\alpha = 7.64\text{ MeV}$ ($^{291}\text{Cn}$, $T_\alpha^{\rm VS} = 18.9\text{ yr}$) and $7.38\text{ MeV}$ ($^{293}\text{Cn}$, $251\text{ yr}$), whereas AME2026 LO-GP raises $Q_\alpha$ to $8.62$ and $8.23\text{ MeV}$, reducing $T_\alpha$ by 3–5 decades; and (2) modern `ETB-2026`/`WS4+DB` ($B_f \approx 3.8\text{--}3.9\text{ MeV}$) and `BSkG3` barriers yield shorter $N=179,181$ SF lifetimes at Cn than Karpov's FRDM95 Eq. (19), shifting the $N=179,181$ contenders two protons down to $^{289}\text{Ds}$ and $^{291}\text{Ds}$.
- **What is genuinely new relative to Karpov et al. (2012)**:
  1. Conditioning on **AME2026 + NUBASE2026** (14 years of new superheavy measurements up to $N=177$, with a demonstrated AME2020$\to$AME2026 blind $Q_\alpha$ RMS of `0.109–0.130 MeV` and audit of two $1000\times$ NUBASE2026 unit errata);
  2. **Multi-family Bayesian uncertainty quantification** across 13 mass models spanning all 5 nuclear-structure families (11 microscopic EDFs + 2 macro-micro) and 3 calibrated SF regimes (including Nov 2026 3D ATDHFB `BSkG3` with explicit edge-artifact auditing), replacing single-model FRDM95 point estimates with calibrated 90% credible intervals, separated SF-independent mass upper limits, and posterior location probabilities $P(Z^*, N^*)$ across three weighting schemes;
  3. **Empirical downward revision of $^{291,293}\text{Cn}$ and identification of a flat $Z = 110\text{--}114, N = 179\text{--}184$ plateau** rather than a sharp peak at $^{291,293}\text{Cn}$;
  4. **Cross-family shell-gap and MEM diagnostics** ($\delta_{2n}, \delta_{2p}, \Delta_{\rm pn}$) establishing that all 11 microscopic EDFs lack $^{208}\text{Pb}$-like mutual enhancement at $^{298}\text{Fl}$; and
  5. **Empirical NUBASE2026 weak-decay Sargent regressions with odd-even pairing shifts, $\pm 1.1\text{--}1.3\text{ dex}$ scatter propagation, and Ravlić et al. (2025) relativistic DHF EC reduction**, moving beyond Karpov et al.'s fixed allowed $\log_{10} f_0 T = 4.7$.

### Comparison with Broader Published Literature (through December 2026)

| Published Study | Scope & Data Baseline | Published Numbers / Findings | What This Work Adds |
| :--- | :--- | :--- | :--- |
| **Karpov et al. (2012)**, *IJMPE* **21**, 1250013 (`10.1142/S0218301312500139`) | Single macro-micro model (`FRDM95`, + TCSM contour) on AME2003/NRV; $\alpha$, allowed $\beta$/EC, empirical Eq. (19) SF | Point estimates: $^{291,293}\text{Cn}$ longest-lived at $\sim 100\text{ yr}$; $^{292}\text{Hs}$ $\beta^-$-unstable ($\sim 7\text{ s}$); $Z>120$ $<1\,\mu\text{s}$; no UQ or EDFs | Conditions 13 models (all 5 families) on AME2026+NUBASE2026 (blind $Q_\alpha$ RMS `0.11–0.13 MeV`), diagnoses FRDM's `-0.63` to `-0.97 MeV` $Z=112\text{--}114$ $Q_\alpha$ bias revising $^{291,293}\text{Cn}$ down 3–6 decades, propagates 3-regime SF + weak UQ, and quantifies $P(Z^*, N^*)$ across a broad $Z=110\text{--}114, N=179\text{--}184$ plateau |
| **Smits et al. (2023/2024)**, *Nat. Rev. Phys.* **6**, 86 (Box 1) | Review of 6 uncalibrated single-model half-life calculations (`m1`–`m6`, including `m3` = Karpov 2012); $^{284}\text{Cn}$ SF benchmark | Models disagree over **11 decades** on $^{284}\text{Cn}$ and show no consensus on $(Z^*, N^*)$ or dominant mode; qualitative call for BMA + weak decays | Implements an AME2026+NUBASE2026-calibrated multi-family BMA+LO-GP combining $\alpha$, SF, and $\beta^-$/EC; narrows $^{284}\text{Cn}$ across calibrated frameworks to `-0.80` to `-4.24` (exp `-0.93`) and quantifies two-sided 90% CIs and $P(Z^*, N^*)$ |
| **Neufcourt et al. (2020)**, *PRC* **101**, 044307 (`2001.05924`) | 11 global mass models + GP/BMA on AME2016/AME2018 | Drip-line limits ($7759$ bound nuclei $Z \le 119$); no floating-$Q_\alpha$ linear-operator conditioning, no SF/weak half-life competition near $N=184$ | Adds `BSkG3`, `DRHBc/PC-PK1`, `WS4` (13 models, 5 families), joint direct-mass + floating-$Q_\alpha$ LO-GP conditioned on **AME2026**, true 2020$\to$2026 blind test (`0.109–0.130 MeV` RMS), and full 3-channel half-life bounds |
| **Knight et al. (Jul 2026)**, `arXiv:2607.14039` | 6 DFT models (`DD-PC1/X`, `DD-ME2`, `UNEDF1/2`, `Fy(IVP)`) with heteroscedastic BMC on **AME2020** | Separation energies and $Q_\alpha$ on even-$Z$ Sn-region chains ($Z=46\text{--}52, N=40\text{--}130$) on AME2020; does not treat superheavy nuclei ($Z\ge 104$), `BSkG3`/`WS4`/`FRDM12`/Gogny, AME2026, fission barriers, SF, or weak competition | Applies multi-family Bayesian UQ to the superheavy $Z=104\text{--}126$ region conditioned on Dec 2026 **AME2026+NUBASE2026** across all 5 nuclear-structure families (13 models), audits two $1000\times$ NUBASE2026 errata, and propagates full $\alpha$/SF/$\beta^-$/EC competition |
| **Jiang et al. (Nov 2026)**, `arXiv:2611.09099` | Single CEDF (`DD-PC1` MDC-RMF) on 292 even-even nuclei | Flat barrier plateau $B_f \approx 4\text{--}5.5\text{ MeV}$ near $^{304}120$; introduces $\Delta_{\rm pn}$ MSM signature in RMF | Tests $\Delta_{\rm pn}(114, 184)$ across **all 13 models**: finds **11/11 microscopic EDFs** show flat/suppressed $\Delta_{\rm pn}$ dips $\in [-0.02, +0.18]\text{ MeV}$ (vs $-1.27\text{ MeV}$ at $^{208}\text{Pb}$), and shows Coulomb $\alpha$-decay caps $^{304}120$ at median `2.8 ms` (95% $\le 0.23\text{ s}$ LOO-Stacking) regardless of $B_f$ |
| **Sánchez-Fernández et al. (Nov 2026)**, `arXiv:2611.34413` | Single EDF (`BSkG3`) 3D ATDHFB paths & inertias ($Z \le 118$) | Demonstrates $>10$-decade inertia sensitivity in SF; raw `BSkG3` has `3.34 dex` RMS on $Z \ge 104$; defines $s_{\rm in}$ up to $\beta_{20} = 0.50$ | Integrates inertia-calibrated `BSkG3` ($\alpha_{\rm in}=1.117$, `RMS = 2.57 dex`) into a 3-regime SF ensemble alongside `ETB-2026` (`1.44 dex`) and `ETFSI-HW` (`2.44 dex`), audits all 52 superdeformed (25 $\beta_{20}\ge 0.495$ window-edge) island cells and 4 `.fis`-vs-`.mass` jumps, and reports complete `raw`, `edge->ETB`, and `no-BSkG3` ensembles |
| **Xie, Wang & Ren (2026)**, `arXiv:2512.21453` | Phenomenological `ETB` SF model (`WS4+DB` barriers) on NUBASE2020 | Avg $\lvert\Delta \log_{10} T_{\rm SF}\rvert = 0.800$ on 79 SF nuclei; `ETB` alone predicts $T_{\rm SF}(^{298}\text{Fl}) = 10^{+6.45}\text{ s}$ | Benchmarks `ETB-2026` (`n=54`, `RMS = 1.44 dex`) & `MAA-2025` (`n=53`, `RMS = 1.36 dex`) on NUBASE2026 $Z \ge 104$ SF nuclides and couples SF with joint $\alpha$ and $\beta^-$/EC posteriors (showing $\alpha$ decay caps $^{298}\text{Fl}$ at median $10^{+4.9}\text{ s}$, shifting the peak onto the $Z=110\text{--}114, N=179\text{--}184$ plateau) |
| **Ravlić & Nazarewicz (2024/2025)**, `2409.04620`, `2503.14613` | Relativistic EDF+QRPA + DHF lepton wave functions ($Z=101\text{--}118$) | First-forbidden $1^-$ transitions dominate; realistic DHF wave functions reduce EC rates by up to $40\%$ at $Z=118$ (up to $+0.22\text{ dex}$; typical $\sim +0.15\text{ dex}$ across $Z=110\text{--}118$) | Incorporates the $+0.15\text{ dex}$ DHF EC shift directly into heavy-nuclei weak competition along $N \approx 184$, explicitly bounding the $\beta$-stability corridor ($Z=110\text{--}114$) that sets the SF-independent upper envelope |
