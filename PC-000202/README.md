# PC-202: Location and strength of shell-stabilized superheavy nuclei

# PC-202 (PC-000202): Multi-Family AME2026+NUBASE2026 Bayesian Bounds on the Location, Shell Strength, and Competing-Channel Half-Lives of Superheavy Nuclei near $N = 184$

## Result

Conditioning 13 published global nuclear mass models spanning all five major nuclear-structure families (7 Skyrme HFB EDFs from FRIB BMEX, TALYS/ULB `BSkG3`, Gogny `D1M`, `BCPM`, Covariant DFT `DRHBc/PC-PK1`, and macroscopic-microscopic `FRDM12` & `WS4`) simultaneously on direct binding energies ($Z \ge 98$) and floating $\alpha$-decay $Q_\alpha$ chains ($Z \ge 100$) from **AME2026** (Huang et al., Oct–Dec 2026) via a Linear-Operator Universal-Kriging Gaussian Process (**LO-GP**), and combining them with **NUBASE2026** (Kondev et al., 2026) $\alpha$/$\beta^-$/EC systematics and a 3-regime spontaneous-fission (SF) ensemble (`ETB-2026`, `ETFSI-HW`, and microscopic 3D ATDHFB `BSkG3`), we obtain the following calibrated quantitative bounds for the $N \approx 184$ superheavy region (verified in full by standalone `verify.py`, payload SHA-256 `d0d64ca9096ba295`):

1. **True Temporal Blind Validation (AME2020 $\to$ AME2026)**: Trained strictly on AME2020, the LO-GP ensemble predicts all **13 newly measured 2021–2026 $Z \ge 104$ $Q_\alpha$ values** in AME2026 (including $^{291}\text{Fl}$ at $N=177$, $^{288,289}\text{Lv}$, $^{286}\text{Mc}$, $^{276}\text{Ds}$) with blind RMS **`0.130 MeV`** (`LOO-Stacking`, 90% coverage `92.3%`, mean LPD `+0.532`), **`0.123 MeV`** (`Tempered-BMA`, 90% coverage `100.0%`), and **`0.109 MeV`** (`Equal-Family`, 90% coverage `100.0%`), beating the best individual raw model (`WS4` `0.221 MeV`, `UNEDF1` `0.247 MeV`, `UNEDF2` `0.265 MeV`, `BSkG3` `0.302 MeV`). On the 14 newly measured NUBASE2026 $Z \ge 104$ $\alpha$ emitters, Qi et al. (2009) UDL + empirical NUBASE2020 parity hindrance achieves **`0.757 dex`** blind RMS (`0.707 dex` excluding $^{286}\text{Mc}$).
2. **Primary-Data Audits of Official 2026 Nuclear Tables**:
   - **Two $1000\times$ (`s` vs `ms`) unit errata in `NUBASE2026`**: $^{264}\text{Hs}$ (`0.7 s 0.3`, +3.34 dex UDL excess; primary measurement $0.63^{+0.34}_{-0.16}\text{ ms}$ compiled in Ackermann, `arXiv:2501.04053`; corrected to `0.7 ms` preserving NUBASE's rounded digits, with `0.63 ms` shifting $h_{\rm ee}$ by only `0.0025 dex`) and $^{286}\text{Mc}$ (`80 s 60`, +3.75 dex UDL excess; primary measurement $20^{+98}_{-9}\text{ ms}$, Oganessian et al., *Phys. Rev. C* **106**, 064306 (2022), compiled in `arXiv:2501.04053`). Excluding vs correcting these two points shifts empirical parity hindrances by only `0.014 dex` ($h_{\rm ee}$) and `0.063 dex` ($h_{\rm oo}$).
   - **Shape-coexistence instability in Nov 2026 `BSkG3`**: Whereas all 9 other mass tables with tabulated $\beta_2$ keep $N=184$ spherical ($|\beta_2| \le 0.04$) for $Z=108\text{--}120$ (the remaining 3 BMEX tables `UNEDF2`, `D1M`, `BCPM` omit a $\beta_2$ column), `BSkG3` `.mass` predicts prolate superdeformed ($\beta_2 = +0.46\text{ to }+0.54$) ground states for $Z=110\text{--}118, N=184$. In `BSkG3` 3D fission paths (`hfbpath_bskg3/*.fis`, minimum search $\beta_{20} \le 0.50$), $^{294,296}\text{Cn}, ^{298}\text{Fl}, ^{300}\text{Lv}$ start inside the superdeformed well ($\beta_{20,\rm in} = 0.50$, $B_f = 0.41\text{--}0.63\text{ MeV}$, $S = 1.41\text{--}2.20$, collapsing $T_{\rm SF}$ by $>20$ decades to $\sim 10^{-19}\text{ s}$), whereas $^{294}\text{Ds}, ^{295}\text{Cn}, ^{299}\text{Mc}$ start at the spherical well ($\beta_{20,\rm in} = 0.00$, $B_f = 4.31\text{--}4.95\text{ MeV}$, $S = 17.81\text{--}23.98$). At $^{295}\text{Cn}$, the spherical `.fis` energy (`-2100.349 MeV`) lies `2.292 MeV` above the superdeformed `.mass` minimum (`-2102.641 MeV`); overriding $^{295}\text{Cn}$ to the superdeformed branch shifts our all-parity island median by only `-0.03 dex`.
3. **Shell-Closure Strength and Absence of $^{208}\text{Pb}$-Like Mutual Enhancement (MEM)**:
   - **$N = 184$ neutron shell gap is robust and weakens monotonically with $Z$**: Under AME2026 LOO-Stacking (`UNEDF1` 66.0%, `WS4` 22.6%, `UNEDF2` 11.4%), at $Z=114$, $\delta_{2n}(184) = \mathbf{2.18 \pm 0.37\text{ MeV}}$ vs non-magic neighbors $\delta_{2n}(180) = 0.04 \pm 0.37\text{ MeV}$ and $\delta_{2n}(186) = 0.72 \pm 0.38\text{ MeV}$, decreasing monotonically from $2.31 \pm 0.70\text{ MeV}$ ($Z=108$) to $1.95 \pm 0.36\text{ MeV}$ ($Z=120$).
   - **$Z = 114$ proton gap is modest and model-bimodal**: $\delta_{2p}(114, 184) = \mathbf{1.96 \pm 0.86\text{ MeV}}$ (vs $^{208}\text{Pb}$ $\delta_{2p} = 6.61\text{ MeV}$). **All 11 microscopic EDFs** give modest $\delta_{2p}(114, 184) \in [1.26, 2.21]\text{ MeV}$, whereas both macro-micro models predict nearly twice as much (`FRDM12` $3.18$, `WS4` $3.47\text{ MeV}$).
   - **Cross-family absence of $^{208}\text{Pb}$-like MEM at $^{298}\text{Fl}$**: Using Jiang et al.'s (Nov 2026, `arXiv:2611.09099`) $\alpha$-linked diagnostic $\Delta_{\rm pn}(Z,N) = \delta_\alpha - \delta_{2n} - \delta_{2p}$, AME2026 gives $\Delta_{\rm pn}(^{208}\text{Pb}) = -3.16\text{ MeV}$ (a $-1.27\text{ MeV}$ dip below $N=124, 128$ neighbors). At $^{298}\text{Fl}$, BMA+LO-GP yields $\Delta_{\rm pn}(114, 184) = \mathbf{-1.31 \pm 0.42\text{ MeV}}$ vs $-1.21 \pm 0.38$ ($Z=112$) and $-1.19 \pm 0.38$ ($Z=116$) — a dip of only $-0.11\text{ MeV}$, and **all 11 microscopic EDFs individually yield flat or positive dips** along both $N=184$ ($Z$-dip $\in [-0.02, +0.18]\text{ MeV}$) and $Z=114$ ($N$-dip $\in [-0.01, +0.23]\text{ MeV}$).
4. **High-$Z$ ($Z = 118\text{--}126, N = 184$) $\alpha$-Decay Ceiling**: Even setting $T_{\rm SF} \to \infty$, Coulomb repulsion caps $\alpha$-decay half-lives sharply above $Z=116$:
   - **$^{302}\text{Og}$ ($Z=118$)**: $Q_\alpha = 10.83\ [10.14, 12.20]\text{ MeV}$, $\log_{10}(T_{1/2}^\alpha/\text{s}) = -0.84\ [-4.35, +1.29]$ (median `145 ms`, 95% upper bound `19.4 s` under LOO-Stacking; `3.5e3 s` Tempered-BMA, `254 s` Equal-Family).
   - **$^{304}120$ ($Z=120$, 12 models)**: $Q_\alpha = 11.73\ [11.07, 12.97]\text{ MeV}$, $\log_{10}(T_{1/2}^\alpha/\text{s}) = \mathbf{-2.55\ [-5.46, -0.64]}$ (median **`2.8 ms`**, 95% upper bound **`0.23 s`** LOO-Stacking; `10.0 s` Equal-Family; `81.6 s` Tempered-BMA).
   - **$^{306}122$, $^{308}124$, $^{310}126$**: Only `WS4` and `FRDM12` extend past $Z=120$; on the spherical branch (`WS4` LO-GP), median $T_{1/2}^\alpha$ plunges to **`234 ns`** ($Z=122$, 95% $\le 2.0\ \mu\text{s}$), **`20 ns`** ($Z=124$, 95% $\le 158\text{ ns}$), and **`0.26 ns`** ($Z=126$, 95% $\le 1.8\text{ ns}$). (`FRDM12` shows a prolate shape jump $\beta_2 = +0.426$ at $^{310}126$ that lowers raw $Q_\alpha$ to $10.98\text{ MeV}$ only by destroying the spherical $Z=126$ shell barrier.) Hence **any proton shell closure at $Z=120\text{--}126$ cannot host long-lived isotopes**.
5. **SF-Independent Upper Bounds vs Full Three-Channel ($\alpha$, SF, $\beta^-$/EC) Credible Bounds & Location $(Z^*, N^*)$ on the $N \ge 182$ Core ($106 \le Z \le 118, 182 \le N \le 188$)**:
   - **Single $\beta^-$/EC stability corridor**: Strictly $\beta$-stable in 97–100% of draws at $^{294}\text{Cn}, ^{296}\text{Cn}, ^{298}\text{Fl}$ (and $56\text{--}90\%$ at $^{292,294}\text{Ds}, ^{295}\text{Cn}, ^{297}\text{Nh}, ^{296}\text{Fl}$), while $Z \le 108$ ($^{292}\text{Hs}$, $P(\beta\text{-stable}) = 0.2\%$) and $N \ge 185$ rapidly $\beta^-$-decay.
   - **SF-independent mass-controlled upper envelope** $\max_{\text{core}} \log_{10} T_{1/2}^{\alpha+\beta}$ ($T_{\rm SF} \to \infty$, primary LOO-Stacking):
     - **Even-even**: median **`+9.76`** (`182 yr`), 90% CI **`[+7.46, +13.12]`** (`334 d` to `4.2e5 yr`), 99% upper bound **`+14.66`** (`1.45e7 yr`).
     - **All parities**: median **`+9.85`** (`224 yr`), 90% CI **`[+7.61, +13.13]`** (`1.3 yr` to `4.3e5 yr`), 99% upper bound **`+14.66`** (`1.46e7 yr`).
     - Under LOO-Stacking, nuclear masses alone rule out primordial survival ($\gtrsim 10^8\text{--}10^9\text{ yr} \approx 10^{15.5\text{--}16.5}\text{ s}$) at $>99\%$ credibility even if spontaneous fission were completely suppressed. (Under Tempered-BMA and Equal-Family, medians stay modest at `+10.70` to `+11.15`, though low-$Q_\alpha$ outliers `UNEDF0`/`DRHBc` push the SF-free 95% tail to `+16.90`–`+18.01` before SF caps it back below `+11.84`.)
   - **Full three-channel ($\alpha$, SF, $\beta^-$/EC) two-sided 90% credible bounds** (3-regime SF mixture `T_Mix` + correlated extrapolation error $\sqrt{\sigma_{\rm cal}^2 + (0.30\,\Delta N)^2}$ across all 3 mass-weighting schemes):

| Parity Scope ($N \ge 182$ Core) | Weighting Scheme | SF-Free $\log_{10} T_{1/2}^{\alpha+\beta}$ Med [90% CI] | Full 3-Ch `T_ETB` Med [90% CI] | Full 3-Ch `T_Mix` Med [90% CI] | Top Posterior Location $P(Z^*, N^*)$ (`T_Mix`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Even-Even** | **LOO-Stacking** | `+9.76` `[+7.46, +13.12]` | `+6.15` `[+2.08, +9.67]` | **`+6.44`** (**`32 d`**) **`[+2.26, +9.91]`** (`3 min`–`258 yr`) | **$^{294}\text{Ds}$ (26.5%)**, $^{296}\text{Cn}$ (17.5%), $^{298}\text{Fl}$ (13.1%), $^{292}\text{Ds}$ (11.9%) |
| **Even-Even** | Tempered-BMA | `+10.76` `[+7.63, +17.84]` | `+6.09` `[+2.04, +9.91]` | **`+6.52`** (**`38 d`**) **`[+2.32, +10.72]`** (`3.5 min`–`1.7e3 yr`) | **$^{294}\text{Ds}$ (20.2%)**, $^{296}\text{Cn}$ (16.7%), $^{298}\text{Fl}$ (12.8%), $^{292}\text{Ds}$ (10.3%) |
| **Even-Even** | Equal-Family | `+10.70` `[+7.58, +16.90]` | `+5.84` `[+1.90, +9.58]` | **`+6.27`** (**`22 d`**) **`[+2.24, +10.31]`** (`2.9 min`–`647 yr`) | **$^{294}\text{Ds}$ (17.8%)**, $^{296}\text{Cn}$ (16.3%), $^{292}\text{Hs}$ (13.1%), $^{298}\text{Fl}$ (11.0%) |
| **All Parities** | **LOO-Stacking** | `+9.85` `[+7.61, +13.13]` | `+7.23` `[+5.16, +9.92]` | **`+7.39`** (**`284 d`**) **`[+3.96, +10.36]`** (`2.5 h`–`726 yr`) | **$^{294}\text{Ds}$ (13.5%)**, **$^{295}\text{Cn}$ (13.1%)**, $^{293}\text{Rg}$ (10.1%), $^{297}\text{Fl}$ (7.5%) |
| **All Parities** | Tempered-BMA | `+11.00` `[+7.84, +18.01]` | `+7.37` `[+4.86, +10.84]` | **`+7.61`** (**`1.3 yr`**) **`[+4.05, +11.84]`** (`3.1 h`–`2.2e4 yr`) | **$^{295}\text{Cn}$ (14.0%)**, $^{297}\text{Nh}$ (9.2%), $^{294}\text{Ds}$ (8.1%), $^{297}\text{Fl}$ (7.1%) |
| **All Parities** | Equal-Family | `+11.15` `[+7.94, +18.00]` | `+7.06` `[+4.59, +10.41]` | **`+7.30`** (**`231 d`**) **`[+4.08, +11.44]`** (`3.3 h`–`8.7e3 yr`) | **$^{295}\text{Cn}$ (9.4%)**, $^{293}\text{Ds}$ (7.8%), $^{292}\text{Hs}$ (7.7%), $^{297}\text{Fl}$ (7.5%) |

   - **Key physical shift**: Including odd-$A$ and odd-odd nuclei with NUBASE2026 odd-nucleon SF hindrance boosts the full 3-channel median peak lifetime by **$\sim +1.0\text{ decade}$** across every weighting scheme (`+0.95` to `+1.09 dex`), shifting the island of longest longevity southwest of $Z=114$ onto the **$Z = 110\text{--}114, N = 182\text{--}184$** corridor (specifically **$^{294}\text{Ds}, ^{296}\text{Cn}, ^{298}\text{Fl}$** among even-even nuclei and **$^{295}\text{Cn}, ^{294}\text{Ds}, ^{293}\text{Rg}, ^{297}\text{Nh}, ^{297}\text{Fl}$** overall), where $\alpha$ decay, SF, and $\beta^-$/EC jointly balance. Extending the search down to $N=178\text{--}188$ raises the median maximum by only `+0.26` to `+0.62 dex` (due to slower $\alpha$ decay in $N=178\text{--}181$ odd-$A$ nuclei where SF barriers are still moderate).

---

## Claim

partial result

Experimental synthesis currently terminates at $N = 177$ ($^{291}\text{Fl}, ^{293}\text{Lv}, ^{294}\text{Ts}$; Ackermann, `arXiv:2501.04053`), seven neutrons below $N = 184$, even as $^{50}\text{Ti}+{}^{244}\text{Pu}\to{}^{290}\text{Lv}$ campaigns open pathways toward $Z=120$ (Gates et al., `arXiv:2407.16079`), and spontaneous-fission tunneling lifetimes retain irreducible multi-decade theoretical uncertainty from collective inertia and spherical-vs-superdeformed shape coexistence. Consequently, the problem cannot be closed experimentally from existing data alone. This contribution provides an empirically calibrated, AME2026+NUBASE2026-conditioned multi-family Bayesian bound on all three quantitative components of PC-202: shell-closure strength ($\delta_{2n}, \delta_{2p}, \Delta_{\rm pn}$), posterior location $P(Z^*, N^*)$ across both even-even and odd-nucleon candidates for $Z = 106\text{--}126$, and separated SF-independent upper limits vs two-sided three-channel ($\alpha$, SF, $\beta^-$/EC) credible bounds.

---

## Which open part

Originally posed by Myers & Swiatecki (recounted in Myers 1983) and highlighted as Item 13 of Ginzburg's (2003) *physical minimum*, the modern superheavy "island of longevity" debate — reviewed in Giuliani et al. (2019), Holmbeck, Sprouse & Mumpower (2023, `arXiv:2304.01850`, §2.1), Smits et al. (2023/2024, Box 1), and Wikipedia (2026) — asks PC-202 to:
1. Determine whether shell-stabilized enhancement occurs near $N = 184$ and resolve the competing proton-shell predictions across $Z = 114\text{--}126$;
2. Identify which $(Z^*, N^*)$ yield the longest-lived isotopes there; and
3. Quantify how large their half-lives are against competing $\alpha$, spontaneous fission, and $\beta^\pm$/EC decay channels.

This work addresses all three open quantitative questions simultaneously by:
- Quantifying calibrated AME2026 multi-family posteriors for $\delta_{2n}(Z, 184)$, $\delta_{2p}(Z, 184)$, and the $\alpha$-linked mutual-enhancement/suppression indicator $\Delta_{\rm pn}(Z, 184)$ across all 13 models (showing a robust $N=184$ neutron closure, a modest bimodal $Z=114$ proton gap, and cross-family absence of $^{208}\text{Pb}$-like MEM across all 11 microscopic EDFs);
- Establishing tight, SF-independent mass-controlled upper limits on $T_{1/2}^{\alpha+\beta}$ across $Z = 106\text{--}126, N \approx 184$ that exclude long-lived isotopes at $Z = 120\text{--}126$ and exclude primordial survival ($\gtrsim 10^8\text{ yr}$) under LOO-Stacking; and
- Computing honest two-sided 90% credible intervals and posterior peak probabilities $P(Z^*, N^*)$ under full three-channel competition ($\alpha$, SF, $\beta^-$/EC) for both even-even and all-parity nuclides, explicitly propagating multi-decade SF inertia/barrier uncertainty and shape-coexistence risk.

---

## Derivation

### 1. Standardized Multi-Family Data & Atomic Electron-Binding Consistency
To span the systematic spread documented in prior Skyrme and Covariant DFT superheavy surveys (Agbemava et al., `arXiv:1510.07909`, `arXiv:1704.06334`; Olsen & Nazarewicz, `arXiv:1811.00427`; Taninah et al., `arXiv:2011.13368`; Holmbeck et al., `arXiv:2304.01850`), we compile official published tables from all five global nuclear-structure model families:
- **7 Skyrme HFB EDFs** (`UNEDF0`, `UNEDF1`, `UNEDF2`, `SLY4`, `SKMS`, `SKP`, `SV` [SV-min]) from FRIB BMEX (`massexplorer/bmex-db`);
- **1 Brussels-Skyrme HFB EDF** (`BSkG3`) from TALYS/BRUSLIB (`structure/masses/hfb/*.mass`, matching `-Egs` in `hfbpath_bskg3/*.fis` plus atomic electron binding $B_{\rm el}(Z)$ to $\sim 2\text{ keV}$);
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
  with $(h_{\rm ee}, h_{\rm eo}, h_{\rm oe}, h_{\rm oo}) = (+0.102, +0.620, +0.630, +1.291)$ and residual standard deviations $(0.322, 0.668, 0.621, 0.746)$ dex. Cross-checking against Sobiczewski, Patyk & Ćwiok (Phys. Lett. B **224**, 1, 1989; Viola–Seaborg parameterization) along $Z=110\text{--}120, N=184$ shows agreement within $\max|\Delta \log_{10} T_{1/2}^\alpha| = 0.376\text{ dex}$.
- **$\beta^-$ and EC/$\beta^+$ decay**: Heavy-nuclei empirical Sargent laws fitted directly to NUBASE2026+AME2026:
  $$\log_{10}(T_{1/2}^{\beta^-}/\text{s}) = 3.82 - 5.14\log_{10} Q_{\beta^-} - 0.91\,I_{\rm ee} + 1.71\,I_{\rm oo} + \varepsilon_{\beta^-} \qquad (Z \ge 82,\; n=108,\; \sigma = 1.11\text{ dex}),$$
  $$\log_{10}(T_{1/2}^{\rm EC}/\text{s}) = 4.13 - 4.21\log_{10} Q_{\rm EC} - 0.92\,I_{\rm ee} + 1.82\,I_{\rm oo} + 0.15 + \varepsilon_{\rm EC} \qquad (Z \ge 90,\; n=60,\; \sigma = 1.28\text{ dex}),$$
  where the $+0.15\text{ dex}$ shift incorporates the relativistic Dirac-Hartree-Fock lepton-wavefunction reduction of superheavy EC rates ($\lesssim 40\%$ at $Z=118$, i.e. up to $+0.22\text{ dex}$) found by Ravlić, Schwerdtfeger & Nazarewicz (`arXiv:2503.14613`, 2025; building on `arXiv:2409.04620`).
- **Spontaneous fission (3-regime ensemble)**: Benchmarked against all 54 NUBASE2026 $Z \ge 104$ SF partial half-lives (including $^{284}\text{Cn}$, $\log_{10} T_{\rm SF}^{\rm exp} = -0.93$), we combine three distinct SF regimes covering the full published barrier/inertia range (cf. barrier and tensor-interaction sensitivities in `arXiv:1704.06334`, `arXiv:2011.13368`, and Rodríguez-Guzmán et al., `arXiv:2608.12199`):
  1. **`ETB-2026` (45% weight)**: Xie, Wang & Ren (`arXiv:2512.21453`, 2026; built on `WS4+DB` barriers `arXiv:2404.14014`, $B_f(^{298}\text{Fl}) = 5.20\text{ MeV}$), achieving `RMS = 1.44 dex` on $Z \ge 104$ ($^{284}\text{Cn}$ pred `-1.00`).
  2. **`ETFSI-HW` (35% weight)**: High-barrier regime (`ETFSI` barriers $B_f = 6.0\text{--}8.2\text{ MeV}$ along $N=184$) mapped via a fixed physical Hill-Wheeler barrier slope $2\pi/(\hbar\omega\ln 10) = 2.72875\text{ dex/MeV}$ ($\hbar\omega = 1.0\text{ MeV}$) plus empirical NUBASE2026 parity specialization ($h_{\rm eo}=+3.63, h_{\rm oe}=+2.61, h_{\rm oo}=+3.68$) and $Z \ge 110$ inertia anchor (`RMS(Z>=110) = 2.44 dex`, $^{284}\text{Cn}$ pred `-2.03`).
  3. **`BSkG3-ATDHFB` (20% weight)**: Microscopic 3D $(\beta_{20}, \beta_{22}, \beta_{30})$ least-action paths and ATDHFB inertias (`arXiv:2611.34413`, Nov 2026, Eqs. (11), (12), (16), $n = 10^{20.38}\text{ s}^{-1} \Rightarrow \log_{10}(\ln 2 / n) = -20.54$) with a single global action-scaling (inertia-renormalization) parameter $\alpha_{\rm in} = 1.117$ ($S \to \alpha_{\rm in} S$, i.e. $\mathcal{M}_{\rm eff} \to \alpha_{\rm in}^2 \mathcal{M}_{\rm eff} = 1.25\,\mathcal{M}_{\rm eff}$) fitted on $Z \ge 104$ (improving raw `RMS = 3.34 dex` to `2.57 dex`; $^{284}\text{Cn}$ `-4.24`), explicitly propagating `BSkG3`'s superdeformed-GS barrier-collapse risk. (For the 24 cells at $Z=117\text{--}118$ and $Z=116, N=178\text{--}179$ outside `BSkG3`'s `.fis` $N$-range, `ETB-2026` is substituted; those $\alpha$-dominated cells never maximize island longevity.)
  Extrapolation uncertainty beyond the $N = 173$ SF data horizon grows as $\sigma_{\rm SF}(N) = \sqrt{\sigma_{\rm cal}^2 + [0.30\,\max(0, N - 173)]^2}$ (reaching $\sim 3.6\text{--}4.2\text{ dex}$ at $N = 184$, decomposed 70% globally correlated + 30% nuclide-local). Joint $M = 15{,}000$ Cholesky Monte Carlo draws over the entire $106 \le Z \le 118, 178 \le N \le 188$ island propagate all mass, decay-law, and SF-regime correlations simultaneously into $T_{1/2}^{\rm tot} = (T_\alpha^{-1} + T_{\beta^-}^{-1} + T_{\rm EC}^{-1} + T_{\rm SF}^{-1})^{-1}$.

---

## Verification

The standalone script `/workspace/submission/PC-000202/verify.py` (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; CWD-independent; embedded zlib+base64 payload verified by SHA-256 `d0d64ca9096ba295`) reproduces every number and asserts all headline claims.

**Command & execution status**:
```bash
cd /tmp && python3 /workspace/submission/PC-000202/verify.py
# Exit code: 0 (runtime: 16.96 s)
```

**Actual verbatim output**:
```text
================================================================================================
PC-000202 (PC-202) STANDALONE VERIFICATION — AME2026 + NUBASE2026 MULTI-FAMILY BAYESIAN ANALYSIS
Embedded payload verified (SHA-256 = d0d64ca9096ba295...)
================================================================================================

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
    BSkG3 shape-coexistence (.fis vs .mass) audit at N=182..184:
      294Cn: fis_b20=0.50, Bf=0.63, S=2.20 | 296Cn: fis_b20=0.50, Bf=0.61, S=2.18, dE(mass-fis)=-0.002 MeV
      295Cn: fis_b20=0.00, Bf=4.31, S=23.98, dE(mass-fis)=+2.292 MeV (mass b2=+0.49 SD lies 2.29 MeV below sph .fis!)
      298Fl: fis_b20=0.50, Bf=0.41, S=1.41 | 299Mc: fis_b20=-0.00, Bf=4.95, S=17.81, dE(mass-fis)=-0.002 MeV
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
  -- EVEN-EVEN (N>=182 Core vs Full N=178..188 Box) --
     Core(N>=182) MAX log10(T_ab):  med=+9.76, 90%CI=[+7.46, +13.12], 99%=+14.66 (1.45e+07 yr)
     Core(N>=182) MAX log10(T_ETB): med=+6.15, 90%CI=[+2.08, +9.67]
     Core(N>=182) MAX log10(T_Mix): med=+6.44, 90%CI=[+2.26, +9.91]
     Full(N>=178) MAX log10(T_Mix): med=+6.70, 90%CI=[+2.97, +9.95]
     Core(N>=182) P(Z*,N*) T_ab:    [('294Ds', 49.8), ('292Ds', 27.0), ('290Hs', 10.3), ('296Cn', 10.0), ('294Cn', 1.3)]
     Core(N>=182) P(Z*,N*) T_ETB:   [('294Ds', 36.7), ('298Fl', 22.4), ('296Cn', 20.3), ('292Ds', 12.2), ('290Hs', 3.2)]
     Core(N>=182) P(Z*,N*) T_ETFSI: [('296Cn', 24.8), ('294Ds', 23.4), ('294Cn', 22.7), ('292Ds', 12.8), ('298Fl', 8.5)]
     Core(N>=182) P(Z*,N*) T_BSkG3: [('290Hs', 35.9), ('292Hs', 19.2), ('288Sg', 15.8), ('290Sg', 10.7), ('294Ds', 9.5)]
     Core(N>=182) P(Z*,N*) T_Mix:   [('294Ds', 26.5), ('296Cn', 17.5), ('298Fl', 13.1), ('292Ds', 11.9), ('290Hs', 8.7)]
  -- ALL-PARITIES (N>=182 Core vs Full N=178..188 Box) --
     Core(N>=182) MAX log10(T_ab):  med=+9.85, 90%CI=[+7.61, +13.13], 99%=+14.66 (1.46e+07 yr)
     Core(N>=182) MAX log10(T_ETB): med=+7.23, 90%CI=[+5.16, +9.92]
     Core(N>=182) MAX log10(T_Mix): med=+7.39, 90%CI=[+3.96, +10.36]
     Full(N>=178) MAX log10(T_Mix): med=+7.78, 90%CI=[+4.96, +10.45]
     Core(N>=182) P(Z*,N*) T_ab:    [('294Ds', 45.3), ('292Ds', 22.4), ('290Hs', 9.6), ('296Cn', 8.0), ('293Rg', 6.0)]
     Core(N>=182) P(Z*,N*) T_ETB:   [('294Ds', 17.1), ('297Fl', 13.4), ('297Nh', 11.2), ('295Nh', 9.7), ('296Nh', 7.7)]
     Core(N>=182) P(Z*,N*) T_ETFSI: [('295Cn', 19.5), ('293Rg', 19.5), ('294Ds', 14.3), ('296Cn', 9.4), ('295Nh', 8.1)]
     Core(N>=182) P(Z*,N*) T_BSkG3: [('295Cn', 17.5), ('290Hs', 15.4), ('292Mt', 11.5), ('293Ds', 11.1), ('290Bh', 9.2)]
     Core(N>=182) P(Z*,N*) T_Mix:   [('294Ds', 13.5), ('295Cn', 13.1), ('293Rg', 10.1), ('297Fl', 7.5), ('295Nh', 7.1)]
  Nucl   (Z,N)     P(b-st) |  T_a+b UP [5,50,95] |     T_ETB [5,50,95] |     T_Mix [5,50,95] |   P(a/SF/b-/EC)
  292Hs  (108,184)    0.2% | [ +0.7, +3.5, +6.4] | [ -2.1, +2.3, +5.2] | [ -2.4, +2.3, +5.4] |   0/ 45/ 55/  0
  292Ds  (110,182)   90.0% | [ +5.9, +8.5,+11.1] | [ -1.3, +3.7, +7.9] | [ -3.2, +3.6, +8.3] |  10/ 89/  1/  0
  294Ds  (110,184)   64.4% | [ +2.8, +9.1,+12.6] | [ -0.5, +4.4, +9.5] | [ -3.3, +3.9, +9.6] |   9/ 76/ 16/  0
  293Rg  (111,182)   68.8% | [ +2.6, +7.7,+10.7] | [ +0.2, +4.3, +8.4] | [-20.7, +4.2, +9.2] |  23/ 61/ 15/  0
  294Cn  (112,182)  100.0% | [ +4.5, +6.6, +9.1] | [ -3.4, +1.7, +6.0] | [-20.9, +2.8, +7.9] |  30/ 70/  0/  0
  295Cn  (112,183)   55.7% | [ +3.9, +7.0,+10.0] | [ +0.0, +4.8, +8.2] | [ -0.7, +5.3, +9.1] |  34/ 49/ 17/  0
  296Cn  (112,184)   97.4% | [ +5.0, +7.3, +9.6] | [ -1.4, +4.5, +8.0] | [-21.2, +4.5, +8.3] |  31/ 69/  0/  0
  295Nh  (113,182)   34.9% | [ +4.0, +6.1, +8.3] | [ +2.0, +5.4, +7.6] | [-20.3, +5.2, +7.8] |  46/ 39/  0/ 15
  297Nh  (113,184)   74.1% | [ +3.3, +5.6, +8.2] | [ +2.5, +5.3, +7.8] | [-21.2, +4.9, +7.7] |  52/ 32/ 16/  0
  296Fl  (114,182)   89.0% | [ +3.1, +5.0, +7.0] | [ -2.3, +2.6, +5.6] | [-21.7, +3.3, +6.3] |  45/ 54/  0/  0
  297Fl  (114,183)   25.9% | [ +2.9, +5.0, +7.4] | [ +2.9, +5.0, +7.3] | [-22.1, +4.5, +7.2] |  50/ 22/  0/ 28
  298Fl  (114,184)  100.0% | [ +2.6, +4.9, +7.2] | [ +0.4, +4.2, +6.7] | [-22.2, +4.0, +6.8] |  62/ 38/  0/  0
  299Mc  (115,184)   47.5% | [ +1.0, +3.1, +5.4] | [ +0.8, +3.0, +5.2] | [ -6.2, +2.6, +5.1] |  78/ 22/  0/  0
  300Lv  (116,184)   99.9% | [ -2.2, +1.5, +3.7] | [ -3.2, +0.4, +3.1] | [-21.1, +0.0, +3.3] |  65/ 35/  0/  0
  302Og  (118,184)    4.1% | [ -4.4, -0.8, +1.2] | [ -5.9, -2.1, +0.7] | [ -5.2, -1.6, +0.9] |  76/ 24/  0/  0

[5] MULTI-CHANNEL ISLAND POSTERIOR — Tempered-BMA (AME2026) (M=15000)
  -- EVEN-EVEN (N>=182 Core vs Full N=178..188 Box) --
     Core(N>=182) MAX log10(T_ab):  med=+10.76, 90%CI=[+7.63, +17.84], 99%=+21.98 (3.03e+14 yr)
     Core(N>=182) MAX log10(T_ETB): med=+6.09, 90%CI=[+2.04, +9.91]
     Core(N>=182) MAX log10(T_Mix): med=+6.52, 90%CI=[+2.32, +10.72]
     Full(N>=178) MAX log10(T_Mix): med=+6.78, 90%CI=[+3.03, +10.76]
     Core(N>=182) P(Z*,N*) T_ab:    [('294Ds', 25.1), ('292Ds', 24.0), ('290Hs', 15.9), ('296Cn', 13.1), ('292Hs', 7.4)]
     Core(N>=182) P(Z*,N*) T_ETB:   [('294Ds', 30.7), ('298Fl', 21.4), ('296Cn', 20.2), ('292Ds', 12.1), ('292Hs', 5.3)]
     Core(N>=182) P(Z*,N*) T_ETFSI: [('294Cn', 24.2), ('296Cn', 21.9), ('294Ds', 14.3), ('292Ds', 9.6), ('298Fl', 8.6)]
     Core(N>=182) P(Z*,N*) T_BSkG3: [('290Hs', 33.4), ('292Hs', 21.4), ('288Sg', 17.2), ('290Sg', 11.1), ('292Ds', 7.8)]
     Core(N>=182) P(Z*,N*) T_Mix:   [('294Ds', 20.2), ('296Cn', 16.7), ('298Fl', 12.8), ('292Ds', 10.3), ('294Cn', 9.0)]
  -- ALL-PARITIES (N>=182 Core vs Full N=178..188 Box) --
     Core(N>=182) MAX log10(T_ab):  med=+11.00, 90%CI=[+7.84, +18.01], 99%=+22.13 (4.26e+14 yr)
     Core(N>=182) MAX log10(T_ETB): med=+7.37, 90%CI=[+4.86, +10.84]
     Core(N>=182) MAX log10(T_Mix): med=+7.61, 90%CI=[+4.05, +11.84]
     Full(N>=178) MAX log10(T_Mix): med=+8.03, 90%CI=[+4.98, +11.95]
     Core(N>=182) P(Z*,N*) T_ab:    [('294Ds', 21.9), ('292Ds', 19.8), ('290Hs', 15.3), ('296Cn', 9.7), ('292Hs', 7.1)]
     Core(N>=182) P(Z*,N*) T_ETB:   [('297Nh', 16.1), ('297Fl', 12.7), ('294Ds', 10.7), ('295Nh', 8.1), ('295Cn', 6.9)]
     Core(N>=182) P(Z*,N*) T_ETFSI: [('295Cn', 21.4), ('293Rg', 12.6), ('296Cn', 8.4), ('294Ds', 7.5), ('295Nh', 6.9)]
     Core(N>=182) P(Z*,N*) T_BSkG3: [('295Cn', 15.9), ('290Hs', 15.0), ('293Ds', 10.9), ('292Hs', 9.5), ('292Mt', 9.0)]
     Core(N>=182) P(Z*,N*) T_Mix:   [('295Cn', 14.0), ('297Nh', 9.2), ('294Ds', 8.1), ('297Fl', 7.1), ('293Rg', 6.6)]
  Nucl   (Z,N)     P(b-st) |  T_a+b UP [5,50,95] |     T_ETB [5,50,95] |     T_Mix [5,50,95] |   P(a/SF/b-/EC)
  292Hs  (108,184)   12.3% | [ +0.8, +3.6,+11.4] | [ -2.1, +2.3, +6.1] | [ -2.3, +2.4, +6.4] |   1/ 49/ 50/  0
  292Ds  (110,182)   86.4% | [ +3.8, +8.3,+15.0] | [ -1.2, +3.6, +7.9] | [ -3.1, +3.5, +8.3] |  14/ 84/  2/  0
  294Ds  (110,184)   56.2% | [ +2.9, +7.5,+15.8] | [ -0.5, +4.4, +9.2] | [ -3.2, +4.0, +9.2] |  12/ 70/ 18/  0
  293Rg  (111,182)   38.0% | [ +2.5, +6.3,+14.2] | [ +0.3, +4.1, +8.2] | [-20.6, +3.9, +9.3] |  16/ 57/ 28/  0
  294Cn  (112,182)  100.0% | [ +3.2, +6.7,+12.6] | [ -3.5, +1.6, +6.0] | [-21.0, +2.6, +8.5] |  30/ 70/  0/  0
  295Cn  (112,183)   57.9% | [ +3.4, +6.9,+13.3] | [ -0.0, +4.6, +8.5] | [ -0.9, +5.1, +9.9] |  37/ 49/ 14/  1
  296Cn  (112,184)   98.5% | [ +3.6, +7.3,+13.1] | [ -1.4, +4.2, +8.3] | [-21.1, +4.2, +9.1] |  32/ 68/  0/  0
  295Nh  (113,182)   37.0% | [ +2.5, +5.9, +9.0] | [ +1.5, +5.0, +7.9] | [-20.2, +4.7, +8.2] |  47/ 38/  0/ 15
  297Nh  (113,184)   55.8% | [ +2.6, +5.6,+11.3] | [ +2.0, +5.2, +9.4] | [-21.1, +4.7, +9.5] |  50/ 34/ 15/  0
  296Fl  (114,182)   91.1% | [ +1.4, +4.9, +8.7] | [ -2.3, +2.2, +5.7] | [-21.6, +2.6, +7.0] |  45/ 53/  0/  2
  297Fl  (114,183)   44.1% | [ +1.8, +4.9, +7.9] | [ +1.7, +4.8, +7.7] | [-22.0, +4.3, +7.6] |  57/ 22/  0/ 20
  298Fl  (114,184)  100.0% | [ +1.5, +4.8, +9.5] | [ +0.3, +3.8, +7.7] | [-22.1, +3.5, +7.9] |  61/ 39/  0/  0
  299Mc  (115,184)   51.0% | [ +0.5, +3.1, +7.5] | [ +0.4, +3.0, +7.1] | [ -6.1, +2.5, +7.0] |  75/ 23/  0/  2
  300Lv  (116,184)   98.4% | [ -2.8, +1.3, +5.9] | [ -3.6, +0.3, +4.4] | [-20.9, -0.0, +4.9] |  64/ 36/  0/  0
  302Og  (118,184)   23.3% | [ -5.2, -0.6, +3.5] | [ -6.3, -1.8, +1.8] | [ -6.0, -1.4, +2.6] |  72/ 28/  0/  1

[5] MULTI-CHANNEL ISLAND POSTERIOR — Equal-Family (AME2026) (M=15000)
  -- EVEN-EVEN (N>=182 Core vs Full N=178..188 Box) --
     Core(N>=182) MAX log10(T_ab):  med=+10.70, 90%CI=[+7.58, +16.90], 99%=+21.88 (2.39e+14 yr)
     Core(N>=182) MAX log10(T_ETB): med=+5.84, 90%CI=[+1.90, +9.58]
     Core(N>=182) MAX log10(T_Mix): med=+6.27, 90%CI=[+2.24, +10.31]
     Full(N>=178) MAX log10(T_Mix): med=+6.59, 90%CI=[+2.93, +10.39]
     Core(N>=182) P(Z*,N*) T_ab:    [('292Hs', 21.3), ('292Ds', 17.7), ('294Ds', 14.0), ('290Hs', 13.0), ('296Cn', 9.4)]
     Core(N>=182) P(Z*,N*) T_ETB:   [('294Ds', 27.1), ('296Cn', 19.2), ('298Fl', 18.2), ('292Hs', 11.1), ('292Ds', 10.2)]
     Core(N>=182) P(Z*,N*) T_ETFSI: [('296Cn', 21.0), ('294Cn', 16.7), ('294Ds', 12.6), ('298Fl', 8.6), ('292Ds', 8.1)]
     Core(N>=182) P(Z*,N*) T_BSkG3: [('292Hs', 26.8), ('290Hs', 26.1), ('290Sg', 17.3), ('288Sg', 16.7), ('292Ds', 5.7)]
     Core(N>=182) P(Z*,N*) T_Mix:   [('294Ds', 17.8), ('296Cn', 16.3), ('292Hs', 13.1), ('298Fl', 11.0), ('290Hs', 8.6)]
  -- ALL-PARITIES (N>=182 Core vs Full N=178..188 Box) --
     Core(N>=182) MAX log10(T_ab):  med=+11.15, 90%CI=[+7.94, +18.00], 99%=+22.63 (1.35e+15 yr)
     Core(N>=182) MAX log10(T_ETB): med=+7.06, 90%CI=[+4.59, +10.41]
     Core(N>=182) MAX log10(T_Mix): med=+7.30, 90%CI=[+4.08, +11.44]
     Full(N>=178) MAX log10(T_Mix): med=+7.92, 90%CI=[+5.01, +11.92]
     Core(N>=182) P(Z*,N*) T_ab:    [('292Hs', 18.2), ('292Ds', 15.4), ('290Hs', 12.4), ('294Ds', 11.1), ('303Mc', 7.7)]
     Core(N>=182) P(Z*,N*) T_ETB:   [('297Fl', 13.1), ('297Nh', 11.1), ('294Ds', 9.0), ('293Ds', 8.2), ('295Nh', 6.5)]
     Core(N>=182) P(Z*,N*) T_ETFSI: [('295Cn', 13.7), ('296Cn', 8.7), ('294Ds', 6.3), ('293Ds', 5.7), ('293Rg', 5.7)]
     Core(N>=182) P(Z*,N*) T_BSkG3: [('292Hs', 16.0), ('291Hs', 12.2), ('290Hs', 12.0), ('295Cn', 10.7), ('293Ds', 10.0)]
     Core(N>=182) P(Z*,N*) T_Mix:   [('295Cn', 9.4), ('293Ds', 7.8), ('292Hs', 7.7), ('297Fl', 7.5), ('294Ds', 6.6)]
  Nucl   (Z,N)     P(b-st) |  T_a+b UP [5,50,95] |     T_ETB [5,50,95] |     T_Mix [5,50,95] |   P(a/SF/b-/EC)
  292Hs  (108,184)   37.7% | [ +0.8, +5.0,+13.9] | [ -2.2, +2.4, +7.7] | [ -2.3, +2.5, +8.2] |   4/ 61/ 35/  0
  292Ds  (110,182)   82.5% | [ +1.8, +6.6,+11.9] | [ -1.4, +3.2, +7.3] | [ -3.2, +3.0, +7.6] |  24/ 74/  2/  0
  294Ds  (110,184)   63.7% | [ +2.7, +6.0,+13.4] | [ -0.6, +4.1, +8.5] | [ -3.4, +3.7, +8.4] |  21/ 64/ 15/  0
  293Rg  (111,182)   14.3% | [ +1.6, +4.5,+10.4] | [ -0.2, +3.5, +6.9] | [-20.7, +3.3, +7.5] |  17/ 46/ 36/  2
  294Cn  (112,182)   99.9% | [ -0.2, +5.4, +9.8] | [ -3.5, +1.2, +5.4] | [-21.0, +1.6, +7.3] |  38/ 62/  0/  0
  295Cn  (112,183)   65.6% | [ +1.4, +5.6,+10.3] | [ -0.6, +4.1, +7.6] | [ -1.2, +4.3, +8.5] |  49/ 40/ 11/  0
  296Cn  (112,184)   98.7% | [ +2.7, +6.4,+11.1] | [ -1.3, +3.9, +7.8] | [-21.4, +3.8, +8.2] |  37/ 63/  0/  0
  295Nh  (113,182)   29.6% | [ +0.9, +4.7, +8.2] | [ +0.5, +4.1, +7.3] | [-20.4, +3.7, +7.5] |  55/ 33/  0/ 11
  297Nh  (113,184)   35.4% | [ +1.8, +4.8, +9.2] | [ +1.4, +4.5, +8.1] | [-21.2, +4.0, +7.9] |  50/ 31/ 19/  0
  296Fl  (114,182)   91.4% | [ +0.7, +3.8, +7.4] | [ -2.4, +1.8, +5.2] | [-21.7, +1.9, +6.1] |  50/ 49/  0/  1
  297Fl  (114,183)   63.4% | [ +1.2, +4.3, +7.9] | [ +1.2, +4.3, +7.8] | [-22.1, +3.6, +7.6] |  70/ 23/  0/  7
  298Fl  (114,184)  100.0% | [ +1.0, +3.9, +8.2] | [ -0.1, +3.3, +6.9] | [-22.3, +2.9, +7.1] |  64/ 36/  0/  0
  299Mc  (115,184)   41.0% | [ -0.1, +2.6, +6.3] | [ -0.2, +2.5, +5.9] | [ -6.1, +2.1, +5.7] |  76/ 21/  0/  3
  300Lv  (116,184)   98.0% | [ -2.9, +0.7, +4.8] | [ -3.7, -0.0, +3.4] | [-21.0, -0.5, +3.7] |  66/ 34/  0/  0
  302Og  (118,184)   22.9% | [ -5.5, -1.0, +2.4] | [ -6.4, -2.2, +1.0] | [ -6.1, -1.7, +1.6] |  75/ 25/  0/  0

    BSkG3 295Cn SD-branch sensitivity (LOO-Stacking ALL-PARITIES Core T_Mix): med=+7.36, 90%CI=[+3.89, +10.36] (shift vs default = -0.03 dex)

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

ALL VERIFICATION ASSERTIONS PASSED in 16.96 s.
```

---

## Sources

Only primary sources and official datasets opened and audited during this analysis are listed:

1. **Myers, W. D. (1983)**, *Citation Classic: Myers W. D. & Swiatecki W. J., Nuclear masses and deformations, Nucl. Phys. 81:1–60, 1966*, Current Contents PC&ES No. 23, p. 18 (1983). URL: <https://garfield.library.upenn.edu/classics1983/A1983QR38400001.pdf>
2. **Ginzburg, V. L. (2003)**, *On superconductivity and superfluidity ... as well as on the "physical minimum" at the beginning of the XXI century*, Nobel Lecture (2003), p. 123 (Item 13). URL: <https://www.nobelprize.org/uploads/2018/06/ginzburg-lecture.pdf>
3. **Smits, O. R., Düllmann, Ch. E., Indelicato, P., Nazarewicz, W., & Schwerdtfeger, P. (2023/2024)**, *The quest for superheavy elements and the limit of the periodic table*, Nature Reviews Physics **6**, 86–98 (2024; online Dec 2023), Box 1 (OSTI manuscript p. 19). DOI: `10.1038/s42254-023-00668-y`; OSTI fulltext: <https://www.osti.gov/servlets/purl/2315603>
4. **Holmbeck, E. M., Sprouse, T. M., & Mumpower, M. R. (2023)**, *Nucleosynthesis and observation of the heaviest elements*, Eur. Phys. J. A **59**, 28 (2023), §2.1. DOI: `10.1140/epja/s10050-023-00927-7`; arXiv: `2304.01850` (<https://arxiv.org/html/2304.01850>)
5. **Wikipedia (2026)**, *Island of stability* (section *Predicted decay properties*). URL: <https://en.wikipedia.org/wiki/Island_of_stability>
6. **Giuliani, S. A., Matheson, Z., Nazarewicz, W., Olsen, E., Reinhard, P.-G., Sadhukhan, J., Schuetrumpf, B., Schunck, N., & Schwerdtfeger, P. (2019)**, *Colloquium: Superheavy elements: Oganesson and beyond*, Rev. Mod. Phys. **91**, 011001 (2019). DOI: `10.1103/RevModPhys.91.011001`; OSTI fulltext: <https://www.osti.gov/servlets/purl/1513128>
7. **Huang, W. J., Chakma, R., Wang, M., Kondev, F. G., & Naimi, S. (2026)**, *The AME2026 Atomic Mass Evaluation (I & II)*, Chin. Phys. C **50**(12), 120002 & 120003 (2026), and **AME2020** (`mass_1.mas20/26.txt`, `rct1.mas20.txt`, `rct1_1.mas26.txt`). URL: <https://www-nds.iaea.org/amdc/ame2026/>
8. **Kondev, F. G., Chakma, R., Huang, W. J., Wang, M., & Naimi, S. (2026)**, *The NUBASE2026 evaluation of fundamental nuclear physics properties*, Chin. Phys. C **50**(12), 120001 (2026), and **NUBASE2020** (`nubase_4.mas20.txt`, `nubase_1.mas26.txt`). DOI: `10.1088/1674-1137/aebced`; URL: <https://www-nds.iaea.org/amdc/ame2026/>
9. **FRIB BMEX Database (MassExplorer)**, published global nuclear mass tables (`UNEDF0`, `UNEDF1`, `UNEDF2`, `SLY4`, `SKMS`, `SKP`, `SV`, `D1M`, `BCPM`, `FRDM12`). URL: <https://github.com/massexplorer/bmex-db>
10. **DRHBc Mass Table Collaboration** — K. Zhang et al., *At. Data Nucl. Data Tables* **144**, 101488 (2022) & P. Guo et al., *At. Data Nucl. Data Tables* **158**, 101661 (2024) (`PC-PK1` axially deformed relativistic Hartree-Bogoliubov in continuum mass table). URL: <https://drhbctable.jcnp.org/>
11. **Wang, N., Liu, M., Wu, X., & Meng, J. (2014)**, *Phys. Lett. B* **734**, 215–219 (2014) (`WS4.txt`); **Wang, N. & Liu, M. (2024)**, *Chin. Phys. C* **48**, 094103 (2024), `arXiv:2404.14014` (`BFWS4.txt`); and **Xie, Y., Wang, N., & Ren, Z. (2026)**, *Spontaneous fission half-lives for heavy and super-heavy nuclei from phenomenological models* (`TSF.txt`), *Chin. Phys. C* **50**, 044103 (2026), `arXiv:2512.21453` (<https://arxiv.org/html/2512.21453>); data URL: <http://www.imqmd.com/mass/>
12. **Sánchez-Fernández, A., Ryssens, W., & Goriely, S. (Nov 2026)**, *Large-scale fission properties with BSkG3 I: fission paths and spontaneous fission half-lives*, arXiv: `2611.34413` (<https://arxiv.org/html/2611.34413>); TALYS/BRUSLIB data (`masses_hfb/*.mass`, `hfbpath_bskg3/*.fis`, `barriers_bskg3.dat`, `hfb14`, `mamdouh` ETFSI): <https://github.com/arjankoning1/talys>
13. **Jiang, Y.-M., Lu, X., Shneidman, T. M., Antonenko, N. V., & Zhou, S.-G. (Nov 2026)**, *Flat "Island of Stability" of Superheavy Nuclei*, arXiv: `2611.09099` (<https://arxiv.org/html/2611.09099>)
14. **Knight, B., Lalit, S., Giuliani, P., Godbey, K., Nazarewicz, W., Ravlić, A., & Reinhard, P.-G. (Jul 2026)**, *Beyond Constant Error: Heteroscedastic Bayesian Model Combination for Modeling Unmeasured Nuclei*, arXiv: `2607.14039` (<https://arxiv.org/html/2607.14039>)
15. **Rodríguez-Guzmán, R., Rakhmankulov, A., Robledo, L. M., & Bernard, R. N. (Aug 2026)**, *Impact of perturbative tensor interactions on the spontaneous fission half-lives of superheavy nuclei*, arXiv: `2608.12199` (<https://arxiv.org/html/2608.12199>)
16. **Ackermann, D. (2025/2026)**, *Decay spectroscopy of heavy and superheavy nuclei*, Prog. Part. Nucl. Phys. **147**, 104215 (2026), arXiv: `2501.04053` (<https://arxiv.org/html/2501.04053>)
17. **Ravlić, A. & Nazarewicz, W. (2024)**, *Weak decays in superheavy nuclei*, arXiv: `2409.04620` (<https://arxiv.org/html/2409.04620>); and **Ravlić, A., Schwerdtfeger, P., & Nazarewicz, W. (2025)**, *Electron capture of superheavy nuclei with realistic lepton wave functions*, arXiv: `2503.14613` (<https://arxiv.org/html/2503.14613>)
18. **Gates, J. M. et al. (2024)**, *Towards the Discovery of New Elements: Production of Livermorium ($Z=116$) with $^{50}\text{Ti}$*, Phys. Rev. Lett. **133**, 172502 (2024), arXiv: `2407.16079` (<https://arxiv.org/html/2407.16079>)
19. **Neufcourt, L., Cao, Y., Giuliani, S. A., Nazarewicz, W., Olsen, E., & Tarasov, O. B. (2020)**, *Quantified limits of the nuclear landscape*, Phys. Rev. C **101**, 044307 (2020). arXiv: `2001.05924` (<https://arxiv.org/html/2001.05924>)
20. **Agbemava, S. E., Afanasjev, A. V., Nakatsukasa, T., & Ring, P. (2015)**, Phys. Rev. C **92**, 054310, arXiv: `1510.07909`; **Agbemava, S. E., Afanasjev, A. V., Ray, D., & Ring, P. (2017)**, Phys. Rev. C **95**, 054324, arXiv: `1704.06334`; **Olsen, E. & Nazarewicz, W. (2019)**, Phys. Rev. C **99**, 014317, arXiv: `1811.00427`; **Taninah, A., Agbemava, S. E., & Afanasjev, A. V. (2020)**, Phys. Rev. C **102**, 054330, arXiv: `2011.13368`.

---

## Comparison with known results

### Earlier Physics Commons Submissions
A search of the `OpenRSI-Foundation/physics-commons` GitHub repository on 2026-12-27 (`"[PC-202]"`, `"PC-202"`, `"PC-000202"` in titles and issue bodies) returned **zero earlier submissions** for PC-202 / PC-000202.

### Comparison with Best Published Literature (through December 2026)

| Published Study | Scope & Data Baseline | Published Numbers / Findings | What This Work Adds |
| :--- | :--- | :--- | :--- |
| **Smits et al. (2023/2024)**, *Nat. Rev. Phys.* **6**, 86 (Box 1) | Review of 6 uncalibrated single-model half-life calculations (`m1`–`m6`); $^{284}\text{Cn}$ SF benchmark | Models disagree over **11 decades** on $^{284}\text{Cn}$ and show no consensus on $(Z^*, N^*)$ or dominant mode; qualitative call for BMA + weak decays | Implements an AME2026+NUBASE2026-calibrated multi-family BMA+LO-GP combining $\alpha$, SF, and $\beta^-$/EC; narrows $^{284}\text{Cn}$ across calibrated frameworks to `-0.80` to `-4.24` (exp `-0.93`) and quantifies two-sided 90% CIs and $P(Z^*, N^*)$ |
| **Neufcourt et al. (2020)**, *PRC* **101**, 044307 (`2001.05924`) | 11 global mass models + GP/BMA on AME2016/AME2018 | Drip-line limits ($7759$ bound nuclei $Z \le 119$); no floating-$Q_\alpha$ linear-operator conditioning, no SF/weak half-life competition near $N=184$ | Adds `BSkG3`, `DRHBc/PC-PK1`, `WS4` (13 models, 5 families), joint direct-mass + floating-$Q_\alpha$ LO-GP conditioned on **AME2026**, true 2020$\to$2026 blind test (`0.109–0.130 MeV` RMS), and full 3-channel half-life bounds |
| **Knight et al. (Jul 2026)**, `arXiv:2607.14039` | 6 DFT models (`DD-PC1/X`, `DD-ME2`, `UNEDF1/2`, `Fy(IVP)`) with heteroscedastic BMC on **AME2020** | Separation energies and $Q_\alpha$ up to $Z=120$ on AME2020; does not include `BSkG3`/`WS4`/`FRDM12`/Gogny, AME2026, fission barriers, SF, or weak competition | Conditions on Dec 2026 **AME2026+NUBASE2026**, expands to all 5 nuclear-structure families (13 models), audits two $1000\times$ NUBASE2026 errata, and propagates full $\alpha$/SF/$\beta^-$/EC competition |
| **Jiang et al. (Nov 2026)**, `arXiv:2611.09099` | Single CEDF (`DD-PC1` MDC-RMF) on 292 even-even nuclei | Flat barrier plateau $B_f \approx 4\text{--}5.5\text{ MeV}$ near $^{304}120$; introduces $\Delta_{\rm pn}$ MSM signature in RMF | Tests $\Delta_{\rm pn}(114, 184)$ across **all 13 models**: finds **11/11 microscopic EDFs** show flat/suppressed $\Delta_{\rm pn}$ dips $\in [-0.02, +0.18]\text{ MeV}$ (vs $-1.27\text{ MeV}$ at $^{208}\text{Pb}$), and shows Coulomb $\alpha$-decay caps $^{304}120$ at median `2.8 ms` (95% $\le 0.23\text{ s}$ LOO-Stacking) regardless of $B_f$ |
| **Sánchez-Fernández et al. (Nov 2026)**, `arXiv:2611.34413` | Single EDF (`BSkG3`) 3D ATDHFB paths & inertias ($Z \le 118$) | Demonstrates $>10$-decade inertia sensitivity in SF; raw BSkG3 has `3.34 dex` RMS on $Z \ge 104$ | Integrates inertia-calibrated `BSkG3` ($\alpha_{\rm in}=1.117$, `RMS = 2.57 dex`) into a 3-regime SF ensemble alongside `ETB-2026` (`1.44 dex`) and `ETFSI-HW` (`2.44 dex`), and audits `BSkG3`'s $\beta_{20}\le 0.50$ shape-coexistence switching (including the `2.292 MeV` `.mass` vs `.fis` discrepancy at $^{295}\text{Cn}$) |
| **Xie, Wang & Ren (2026)**, `arXiv:2512.21453` | Phenomenological `ETB` SF model (`WS4+DB` barriers) on NUBASE2020 | Avg $|\Delta \log_{10} T_{\rm SF}| = 0.800$ on 79 SF nuclei; `ETB` alone predicts $T_{\rm SF}(^{298}\text{Fl}) = 10^{+6.45}\text{ s}$ | Benchmarks `ETB-2026` (`n=54`, `RMS = 1.44 dex`) & `MAA-2025` (`n=53`, `RMS = 1.36 dex`) on NUBASE2026 $Z \ge 104$ SF nuclides and couples SF with joint $\alpha$ and $\beta^-$/EC posteriors (showing $\alpha$ decay caps $^{298}\text{Fl}$ at median $10^{+4.9}\text{ s}$, shifting the island peak to $^{294}\text{Ds}$, $^{296}\text{Cn}$, and odd-$A$ $^{295}\text{Cn}, ^{293}\text{Rg}, ^{297}\text{Nh}, ^{297}\text{Fl}$) |
| **Ravlić & Nazarewicz (2024/2025)**, `2409.04620`, `2503.14613` | Relativistic EDF+QRPA + DHF lepton wave functions ($Z=101\text{--}118$) | First-forbidden $1^-$ transitions dominate; realistic DHF wave functions reduce EC rates by up to $40\%$ at $Z=118$ (up to $+0.22\text{ dex}$; typical $\sim +0.15\text{ dex}$ across $Z=110\text{--}118$) | Incorporates the $+0.15\text{ dex}$ DHF EC shift directly into heavy-nuclei weak competition along $N \approx 184$, explicitly bounding the $\beta$-stability corridor ($Z=110\text{--}114$) that sets the SF-independent upper envelope |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-037 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
