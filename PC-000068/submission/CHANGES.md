# Changes Made in Revision 1 of PC-000068 (Issue #11475)

This revision addresses every reviewer request on GitHub issue `#11475` (`OpenRSI-Foundation/physics-commons`), including the automatic arXiv citation check, plus additional primary-source accuracy checks uncovered during our audit. Every updated number is independently reproduced and asserted in `/workspace/submission/PC-000068/verify.py`.

### Suggested Updated Issue Title (Withdrawing Heavy-Metal Exclusion)
- **Previous framing**: Excluded the pure-iron / Heavy-Metal scenario (`arXiv:2504.11985`) based on Auger's four-bin dipole slope ($\beta = 0.97 \pm 0.21$).
- **Revised framing**: *Matched-bin $\ge 8\text{ EeV}$ dipole consistency and AugerPrime discriminant for Heavy-Metal vs. mixed UHECR sources, post-GWTC-4.0 BNS energetics, and parameter-free Markov–Poynting steady-source rigidity ceilings* (all claims excluding the iron-dominated Heavy-Metal scenario have been **completely withdrawn** from `SOLUTION.md` and `verify.py`).

---

## Request 1: Compare Model with Auger Dipole Data Strictly in the Same Energy Bins (`arXiv:2408.05292`, Table 1)

- **What changed**:
  - Replaced the mismatched comparison against Auger's four-bin slope ($\beta_{4\text{-bin}} = 0.97 \pm 0.21$, which includes the $4\text{--}8\text{ EeV}$ bin at $1.7^{+0.8}_{-0.5}\%$) with matched-bin fits restricted strictly to $\ge 8\text{ EeV}$ using Table 1 of `arXiv:2408.05292`:
    - $8\text{--}16\text{ EeV}$ ($N = 36{,}658$, mean $10.82\text{ EeV}$, median $10.33\text{ EeV}$): $d = 6.5^{+1.2}_{-0.9}\%$ ($d_\perp = 5.7^{+1.0}_{-0.9}\%$, $d_z = -3.1 \pm 1.4\%$).
    - $16\text{--}32\text{ EeV}$ ($N = 10{,}282$, mean $21.29\text{ EeV}$, median $20.19\text{ EeV}$): $d = 9.4^{+2.6}_{-1.9}\%$ ($d_\perp = 5.9^{+2.0}_{-1.8}\%$, $d_z = -7 \pm 3\%$).
    - $\ge 32\text{ EeV}$ ($N = 2{,}738$, mean $44.87\text{ EeV}$, median $40.33\text{ EeV}$): $d = 17^{+5}_{-4}\%$ ($d_\perp = 11^{+4}_{-3}\%$, $d_z = -13 \pm 5\%$).
  - Implemented direct two-bin propagation ($8\text{--}16 \to {\ge 32}\text{ EeV}$), three-bin weighted least squares ($\ge 8\text{ EeV}$), and Auger's exact 3D-Gaussian marginalized likelihood (`arXiv:1808.03579` §4.1) on both bin means and bin medians (confirming that our four-bin 3D-ML cross-check reproduces Auger's published $0.97 \pm 0.21$: $0.961$ means / $0.990$ medians).
  - Recomputed both the sigma tension of the idealized sharp pure-N$\to$pure-Fe transition and all minimum CNO and Si fractions above $32\text{ EeV}$ using the matched-bin targets ($\beta_{2\text{-bin}} = 0.676 \pm 0.218 \implies 2\sigma$ lower bound $0.240$, $1\sigma$ lower bound $0.458$, central $0.676$).

| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Observational dipole slope benchmark | $\beta_{4\text{-bin}} = 0.97 \pm 0.21$ (included $4\text{--}8\text{ EeV}$) | **$\beta_{2\text{-bin}} = 0.676 \pm 0.218$** ($^{+0.229}_{-0.210}$ asym.; $0.706 \pm 0.228$ medians); **$\beta_{3\text{-WLS}} = 0.659 \pm 0.222$** ($\chi^2 = 0.10$); **$\beta_{3\text{-ML}} = 0.591 \pm 0.246$** ($0.611 \pm 0.257$ medians) |
| Idealized sharp pure-N$\to$pure-Fe tension ($10.82 \to 44.87\text{ EeV}$, $\beta_{\max} \in [0.305, 0.388]$, $\alpha=1.0$) | $2.77\text{--}3.17\sigma$ ($3.52\text{--}4.10\sigma$ at $12 \to 40\text{ EeV}$) | **$1.32\text{--}1.70\sigma$** vs. $\beta_{2\text{-bin}}$ ($1.22\text{--}1.59\sigma$ vs. 3-WLS; $0.82\text{--}1.16\sigma$ vs. 3-ML; $1.68\text{--}1.98\sigma$ at $\alpha = 0.8$) |
| $2\sigma$ / $1\sigma$ dipole slope targets | $0.55$ ($2\sigma$) / $0.76$ ($1\sigma$) | **$0.240$ ($2\sigma$) / $0.458$ ($1\sigma$) / $0.676$ (central)** |
| Min. CNO fraction ($R_{\rm cut}=1.585\text{ EV}$, sharp N$\to$Fe+X) | $2.8\text{--}7.3\%$ ($2\sigma$) / $7.1\text{--}15.5\%$ ($1\sigma$) | **$0\%$ ($2\sigma$)** / **$1.3\text{--}4.4\%$ ($1\sigma$)** / $5.2\text{--}11.9\%$ (central) |
| Min. CNO fraction ($R_{\rm cut}=4.0\text{ EV}$, sharp N$\to$Fe+X) | $2.1\text{--}6.4\%$ ($2\sigma$) / $6.6\text{--}15.2\%$ ($1\sigma$) | **$0\%$ ($2\sigma$)** / **$0.4\text{--}3.3\%$ ($1\sigma$)** / $4.6\text{--}11.4\%$ (central) |
| Min. Si fraction if CNO absent ($R_{\rm cut}=4.0\text{ EV}$, sharp N$\to$Fe+X) | $21.3\text{--}52.3\%$ ($2\sigma$) | **$0\%$ ($2\sigma$)** / **$4.6\text{--}27.0\%$ ($1\sigma$)** |

---

## Request 2: Use the Published Composition of the Heavy-Metal Model (`arXiv:2504.11985`) and Withdraw the Exclusion

- **What changed**:
  - Replaced the unphysical pure-$^{14}\text{N}$ approximation in $8\text{--}16\text{ EeV}$ with the actual published Heavy-Metal compositions from `arXiv:2504.11985` (§3, Fig. 3, Appendix B Tables 1 and 2), where $^{56}\text{Fe}$ is dominant at all energies and $^{14}\text{N}$ reaches only $\sim 30\text{--}50\%$ near $10\text{ EeV}$ (flux-averaged $8\text{--}16\text{ EeV}$ fractions: $51.3\%\;\text{Fe}, 36.3\%\;\text{N}$ for Sibyll 2.3d Table 1; $50.7\%\;\text{Fe}, 40.0\%\;\text{N}$ for Sibyll 2.3d Table 2; $61.1\%\;\text{Fe}, 18.2\%\;\text{N}$ for QGSJet II-04 Table 1; $58.3\%\;\text{Fe}, 19.0\%\;\text{N}$ for QGSJet II-04 Table 2).
  - Re-ran our propagation functions with (a) the reviewer's two-species benchmark ($30\text{--}50\%\;\text{N} + 50\text{--}70\%\;\text{Fe}$ at $10.82\text{ EeV} \to 100\%\;\text{Fe}$ at $44.87\text{ EeV}$, $\gamma = -1, R_{\rm cut} = 1.585\text{ EV}, p_{\rm cut}=1, m=0$, $g_{\rm GMF}=0$, $\alpha \in [0.8, 1.0]$), (b) the full 14-model systematic propagation sweep at $40\%\;\text{N}+60\%\;\text{Fe} \to 100\%\;\text{Fe}$, and (c) full four-species bin-integrated runs of Appendix B Tables 1 and 2 (pure $^{56}\text{Fe}$ enforced above $32\text{ EeV}$, $R_{p,\rm He} = 5\text{ EV}$).
  - **Completely withdrew the exclusion of the iron-dominated / Heavy-Metal scenario** everywhere in `SOLUTION.md` and `verify.py` (Result, Claim, Which open part, Derivation, Verification, Comparison with known results).
  - Retained and sharpened the two diagnostics that genuinely survive: (i) the super-$100\text{ EeV}$ cutoff-steepness bound ($p_{\rm cut}=2$ fails by $28.3\times$; exact match at $p_{\rm cut} = 1.376$), and (ii) the **inverted AugerPrime mass-stratified dipole discriminant** ($d_{\rm N}/d_{\rm Fe} = 2.83\text{--}6.21\times$ in $8\text{--}16\text{ EeV}$ and $3.00\text{--}6.66\times$ in $16\text{--}32\text{ EeV}$ collapsing to $1.0\times$ above $32\text{--}40\text{ EeV}$ for Heavy-Metal, vs. $6.3\text{--}12.0\times$ [up to $16.9\times$] above $32\text{ EeV}$ for Fe+CNO mixtures).

| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| $8\text{--}16\text{ EeV}$ composition assumed for Heavy-Metal | $100\%$ pure $^{14}\text{N}$ (erroneous) | Published `arXiv:2504.11985` mixtures: $50\text{--}61\%\;\text{Fe}$, $18\text{--}40\%\;\text{N}$ (benchmark $30\text{--}50\%\;\text{N} + 50\text{--}70\%\;\text{Fe}$) |
| Heavy-Metal dipole slope $\beta(8\text{--}16 \to {\ge 32}\text{ EeV})$ (2-species, $\gamma=-1, R_{\rm cut}=1.585\text{ EV}, g_{\rm GMF}=0, \alpha \in [0.8, 1.0]$) | $\le 0.388$ (sharp pure-N$\to$Fe) | **$0.566\text{--}0.865$** ($30\%\;\text{N}$: $0.715\text{--}0.865$; $40\%\;\text{N}$: $0.637\text{--}0.768$; $50\%\;\text{N}$: $0.566\text{--}0.682$; all within $\le 0.87\sigma$ of $0.676 \pm 0.218$) |
| Heavy-Metal 14-model systematic sweep ($40\%\;\text{N}+60\%\;\text{Fe} \to 100\%\;\text{Fe}$) | Not computed for published mixture | **$0.571\text{--}0.749$ ($\alpha=0.8$) / $0.690\text{--}0.883$ ($\alpha=1.0$)** — consistent within $1\sigma$ in all 14 models |
| Full 4-species bin-integrated Appendix B runs (pure Fe $\ge 32\text{ EeV}$) | Not computed | **$\beta(8\text{--}16 \to {\ge 32}) = 0.562\text{--}0.766$**; Sibyll 2.3d power-law matches all 3 bins ($d(16\text{--}32)/d(8\text{--}16) = 1.57\text{--}2.03$ vs. obs $1.45$) |
| Verdict on Heavy-Metal scenario | Excluded at $2.8\text{--}4.1\sigma$ | **Consistent with $\ge 8\text{ EeV}$ dipole growth; exclusion completely withdrawn** |
| Heavy-Metal $I(>100)/I(>40)$ ($p_{\rm cut}=1$ / $p_{\rm cut}=2$ / exact $p_{\rm cut}$) | $9.87\%$ / $0.090\%$ ($28.4\times$ deficit) / not given | **$9.73\%$ / $0.090\%$ ($28.3\times$ deficit) / exact match $p_{\rm cut} = 1.376$** (refined integration grid) |

---

## Request 3: Correct Source-Density Lower Bound, BNS Ultra-Heavy Scope, and Telescope Array Citation

### 3A. Updated Source-Density Lower Bound (`arXiv:2312.02645`: $n_{\min} = 10^{-3.5}\text{ Mpc}^{-3}$ for Negligible EGMF)
- Replaced $n_{\min} = 5\times 10^{-4}\text{ Mpc}^{-3}$ with Bister & Farrar's exact 99% CL lower bound **$n_{\min} = 10^{-3.5}\text{ Mpc}^{-3} \approx 3.162\times 10^{-4}\text{ Mpc}^{-3}$** (`arXiv:2312.02645` Table 1 & §5.2, explicitly scoped to the negligible-EGMF regime $\beta_{\rm EGMF} \lesssim 0.1\text{ nG Mpc}^{1/2}$).
- Recomputed every transient EGMF deflection lower bound (including both standard $\sqrt{2/3}$ and `arXiv:2312.02645` Eq. 6 Kolmogorov turbulence $\beta_{\rm EGMF}$) and every Markov–Poynting steady-source rigidity ceiling (explicitly showing $n_{\min}^{-1/2}$ relaxation if finite EGMF $\beta_{\rm EGMF} \gtrsim 0.3$ permits sparser sources).
- Also corrected primary mechanical power densities directly from Murase & Fukugita (`arXiv:1806.04194`): galaxy cluster accretion shock power density $\dot{\varepsilon}_{\rm cl} = 3.0\times 10^{47}\text{ erg Mpc}^{-3}\text{ yr}^{-1}$ (previously $1.0\times 10^{47}$) and AGN UFO range $\dot{\varepsilon}_{\rm UFO} = 6.3\times 10^{46}\text{--}1.0\times 10^{47}\text{ erg Mpc}^{-3}\text{ yr}^{-1}$.

| Quantity | Previous ($n_{\min} = 5\times 10^{-4}\text{ Mpc}^{-3}$) | Revised ($n_{\min} = 10^{-3.5} \approx 3.162\times 10^{-4}\text{ Mpc}^{-3}$) |
| :--- | :--- | :--- |
| Transient $\theta_{\rm EGMF}$ ($D=100\text{ Mpc}$): GWTC-4.0 BNS ($250 / 77 / 43.6 / 7.6$) | $\ge 0.28^\circ / \text{---} / 0.68^\circ / 1.63^\circ$ | **$\ge 0.23^\circ / 0.41^\circ / 0.54^\circ / 1.29^\circ$** ($\beta_{\rm EGMF} \ge 0.0026\text{--}0.015$ std / $0.0048\text{--}0.027$ Kolm $\ll 0.1$) |
| Transient $\theta_{\rm EGMF}$ ($D=100\text{ Mpc}$): lGRBs ($1.0$) / Jetted TDEs ($0.3$) | $\ge 4.49^\circ$ / $\ge 8.19^\circ$ | **$\ge 3.57^\circ$** / **$\ge 6.51^\circ$** ($\beta_{\rm EGMF} \ge 0.041\text{--}0.137$) |
| Markov–Poynting ceiling: Starburst superwinds (fid. / max) | $R_0 \le 0.04\text{--}0.24\text{ EV}$ ($E_{\max,\rm Fe} \le 1.0\text{--}6.2\text{ EeV}$) | **$R_0 \le 0.05\text{--}0.30\text{ EV}$** ($E_{\max,\rm Fe} \le 1.2\text{--}7.8\text{ EeV}$; $\le 0.53\text{ EV}$ at $n=10^{-4}$) |
| Markov–Poynting ceiling: Galaxy clusters ($n_{\min}$ / $n_{\rm cl}=10^{-5}$ / $10^{-6}$) | $R_0 \le 0.07\text{ EV}$ / $0.49\text{ EV}$ / --- | **$R_0 \le 0.15\text{ EV}$ / $0.84\text{ EV}$ ($21.9\text{ EeV}$) / $2.67\text{ EV}$** (with `1806.04194` $\dot{\varepsilon}_{\rm cl} = 3\times 10^{47}$) |
| Markov–Poynting ceiling: AGN UFOs ($\sigma_B = 0.1$ / $1.0$) | $R_0 \le 0.62\text{ EV}$ / $1.95\text{ EV}$ | **$R_0 \le 0.62\text{--}0.78\text{ EV}$ / $1.95\text{--}2.45\text{ EV}$** ($E_{\max,\rm Fe} \le 50.6\text{--}63.7\text{ EeV}$) |
| Markov–Poynting ceiling: Radio-AGN/LERG ($1.41\text{--}5.0\times 10^{32}\text{ W Mpc}^{-3}$) | $R_0 \le 2.76\text{--}5.19\text{ EV}$ ($E_{\max,\rm Fe} \le 71.7\text{--}135.1\text{ EeV}$) | **$R_0 \le 3.47\text{--}6.53\text{ EV}$** ($E_{\max,\rm Fe} \le 90.2\text{--}169.8\text{ EeV}$; $9.01\text{ EV}$ at `1806.04194` $3\times 10^{47}$) |

### 3B. Corrected BNS Ultra-Heavy Energetics Scope & Secondary Emissivity Corrections
- **Ultra-heavy ($\ge 100\text{ EeV}$, $^{130}\text{Te}$) BNS threshold**: Previously claimed a $2\times 10^{50}\text{ erg}$ kilonova budget was "fully viable under GWTC-4.0" based only on the geometric midpoint ($43.6\text{ Gpc}^{-3}\text{ yr}^{-1}$, $1.58\times$ margin). Now explicitly derived the exact critical merger rate **$\mathcal{R}_{\rm crit} = 27.59\text{ Gpc}^{-3}\text{ yr}^{-1}$** ($m=1.5$; **$30.34\text{ Gpc}^{-3}\text{ yr}^{-1}$** at $m=0$), showing that the $2\times 10^{50}\text{ erg}$ budget covers $100\%$ of the ultra-heavy component **only for $\mathcal{R}_{\rm BNS} \ge 27.6\text{ Gpc}^{-3}\text{ yr}^{-1}$** ($2.79\times$ margin at the GWTC-4.0 median $77$, $9.06\times$ at $250$), whereas over $[7.6, 27.6)\text{ Gpc}^{-3}\text{ yr}^{-1}$ it falls short by up to **$3.63\times$** (covering $27.5\%$ at $7.6\text{ Gpc}^{-3}\text{ yr}^{-1}$, where $7.26\times 10^{50}\text{ erg}$ is required). Also added the published GWTC-4.0 median rate $\mathcal{R}_{\rm BNS} = 77\text{ Gpc}^{-3}\text{ yr}^{-1}$ (`arXiv:2508.18083`) throughout Pillar 2 (giving $f_{\rm jet} \le 1.15\%$ and $f_{\rm KN} \le 7.6\%$ at $\ge 5\text{ EeV}$).
- **Primary-source emissivity accuracy fixes**:
  - Updated Auger `arXiv:1612.07155` Table 1 combined-fit reference emissivity from $5.15\times 10^{44}$ to the exact Table 1 value **$4.99\times 10^{44}\text{ erg Mpc}^{-3}\text{ yr}^{-1}$** (updating per-merger energy range from $[1.64\times 10^{51},\; 5.38\times 10^{52}]$ to **$[1.58\times 10^{51},\; 5.21\times 10^{52}]\text{ erg}$**).
  - Recomputed Heavy-Metal local emissivity above $5\text{ EeV}$ using the published `arXiv:2504.11985` Table 2 Sibyll 2.3d power-law composition: **$1.999\times 10^{44}\text{ erg Mpc}^{-3}\text{ yr}^{-1}$** (previously $2.311\times 10^{44}$ from an idealized proxy).

### 3C. Automatic arXiv Citation Check & Full Citation Audit
- **Fixed wrong Telescope Array Amaterasu citation**: Replaced erroneous `arXiv:2311.11055` (unrelated healthcare ML paper) with the correct Telescope Array Collaboration Amaterasu paper **`arXiv:2311.14231`** (*Science* **382**, 903, *"An extremely energetic cosmic ray observed by a surface detector array"*).
- **Verified every single arXiv ID in `## Sources` via `https://export.arxiv.org/api/query`**: All **37/37** arXiv IDs cited in `SOLUTION.md` were queried against the live arXiv API and checked for exact title and author match (**0 mismatches**), all 37 are explicitly cited in the body text, and every cited paper was directly opened/inspected (PDF, LaTeX source, or arXiv API metadata/abstract) during this revision. Removed uninspected or unused citations from the previous list.
