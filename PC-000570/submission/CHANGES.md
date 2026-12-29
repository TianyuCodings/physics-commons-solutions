# Revision Changes for PC-000570 (Issue #11578)

Every numbered reviewer request from GitHub issue `#11578` has been investigated directly in the code and physics model, with code fixes, new diagnostics, and narrowed/withdrawn claims reflected across `/workspace/submission/PC-000570/SOLUTION.md` and `/workspace/submission/PC-000570/verify.py`. All numbers below are reproduced deterministically by `verify.py` on a single CPU core (`254.6 s`, exit `0`, zero warnings with `-W error`).

---

## Response to Reviewer Request 1: Transport Inputs, $\Gamma(x)$ Sign Discrepancy, and Scope Narrowing

> *"Please revise the transport claim: verify.py enters p, the gap, the broadening $\Gamma$ and $T_N$ by hand for each composition, and the typed $\Gamma$ rises with $x$ ($0.04$ to $0.18\text{ eV}$) while the $\Gamma$ from your alloy calculation, which your $l/d$ ratio uses, falls ($0.19$ to $0.14\text{ eV}$). Using your routine at $100\text{ K}$ with the alloy-stage $p$ and $\Gamma$ (interpolated in $x$, same gap), we get $R_H \approx -0.44$ instead of $+4.70 \times 10^{-9}\,\mathrm{m}^3/\mathrm{C}$ at $x = 0.07$ and $-0.57$ instead of $+1.31$ at $x = 0.09$. Either derive these inputs from the model and report the outcome, or describe this stage as a calculation with chosen inputs and drop the zero-parameter, quantitative-account claim for transport."*

### Changes Made
1. **Reproduced and reported the raw-$\Gamma_{1/2}$ failure explicitly (Part 5B of `verify.py`, Table 3 of `SOLUTION.md`):**
   - Interpolating the alloy-stage $p_{\mathrm{f.u.}}(x)$ and raw paramagnetic CPA scattering rate $\Gamma_{1/2}(x) = -\mathrm{Im}\,\Sigma_{\mathrm{coh},J_{1/2}}(i\eta)$ ($0.184\text{ eV}$ at $x=0.07$, $0.174\text{ eV}$ at $x=0.09$, falling with $x$) into the $100\text{ K}$ Moyal–Kubo routine with the same Slater gaps ($\Delta_{\mathrm{AF}} = 0.24, 0.20\text{ eV}$) gives **$R_H = -0.43 \times 10^{-9}\,\mathrm{m}^3/\mathrm{C}$ at $x=0.07$** and **$-0.57 \times 10^{-9}\,\mathrm{m}^3/\mathrm{C}$ at $x=0.09$** (matching the reviewer's $-0.44, -0.57$), and remains negative at every composition ($x = 0.07\text{--}0.18$).
   - **Physical diagnosis:** Raw paramagnetic $-\mathrm{Im}\,\Sigma_{\mathrm{coh}}(i\eta)$ is dominated at low $x$ by the paramagnetic Mott gap-opening pole ($0.232\text{ eV}$ at $x=0$). Inserting it into a Slater-AFM band double-counts correlation damping and smears out the folded $X$-point hole pockets once $\Gamma \gtrsim 0.45\,\Delta_{\mathrm{AF}}$.
2. **Derived consistent alloy-stage low-energy broadenings $\Gamma_{\mathrm{dis}}(x)$ and $\Gamma_{\mathrm{QP}}(x)$ (Parts 4A & 5B):**
   - Added a 2D single-band lattice-CPA elastic disorder solver on the alloy's self-consistent Ewald+DMFT potential distribution $\{\varepsilon_i^{\mathrm{eff}}\}$ (`solve_2d_disorder_cpa`), yielding an elastic scattering rate $\Gamma_{\mathrm{dis}}(x)$ that **rises** with $x$ as charge-transfer dipole disorder grows: $0.000$ ($x=0.00$) $\to 0.017$ ($0.05$) $\to 0.031$ ($0.11$) $\to 0.045$ ($0.15$) $\to 0.065$ ($0.25$) $\to 0.077\text{ eV}$ ($0.35$).
   - Computed the quasiparticle broadening $\Gamma_{\mathrm{QP}}(x) = Z_{1/2}\Gamma_{1/2}$ ($0.034 \to 0.041\text{ eV}$ for $x=0.05\text{--}0.25$).
   - Coupled Part 5B/5D directly to interpolated alloy $p_{\mathrm{f.u.}}(x)$, $\lambda_0(x)$, and $\Gamma_{\mathrm{dis}}(x) + \Gamma_{\mathrm{QP}}(x)$ ($0.056 \to 0.091\text{ eV}$ across $x=0.07 \to 0.18$), with $k$-mesh upgraded from `Nk=32` to converged `Nk=48` (verified against `Nk=64`).
3. **Mapped the $(\Delta_{\mathrm{AF}}, \Gamma)$ parameter space and bare-band optical-gap mismatch (Part 5C):**
   - Explicitly tested Xu *et al.*'s (2020) optical Slater-gap scale $2\Delta \simeq 0.16\text{ eV}$ ($\Delta_{\mathrm{AF}} = 0.08\text{ eV}$) at $x=0.07$ ($p_{\mathrm{f.u.}}=0.052$): on the unrenormalized Watanabe band, $R_H$ stays negative ($-1.17$ to $-0.55$) across $\Gamma = 0.03\text{--}0.18\text{ eV}$, demonstrating that obtaining $R_H > 0$ on the bare band requires $\Delta_{\mathrm{AF}} \gtrsim 0.16\text{--}0.24\text{ eV}$ ($2\text{--}3\times$ larger than the optical half-gap, plausibly because unmodeled quasiparticle narrowing $Z_{1/2}W$ enhances $\Delta_{\mathrm{AF}}/(Z_{1/2}W)$).
4. **Dropped the zero-parameter and quantitative-account claims for transport:**
   - Because $\Delta_{\mathrm{AF}}(x,T)$ and $T_N(x)$ are **not** derived from the paramagnetic ED-DMFT + CPA alloy stage, Part 5 is explicitly relabeled throughout `SOLUTION.md` and `verify.py` as a **semi-empirical, mechanism-level calculation with chosen phenomenological magnetic-gap inputs**.

| Transport Quantity ($100\text{ K}$) | Previous Submission (hand-typed $p, \Delta_{\mathrm{AF}}, \Gamma$; claimed zero-fit) | Revised Submission (alloy $p_{\mathrm{f.u.}}, \lambda_0$; chosen $\Delta_{\mathrm{AF}}$; labeled semi-empirical) |
|---|---|---|
| $x=0.07$ ($\Delta_{\mathrm{AF}}=0.24$) | $p=0.06, \Gamma=0.04$: $R_H=+4.70, S=+43.3$ | Raw $\Gamma_{1/2}=0.184$: **$R_H=-0.43, S=+9.0$** [fails]; $\Gamma_{\mathrm{dis}}+\Gamma_{\mathrm{QP}}=0.056$: **$R_H=+3.01, S=+35.7$** |
| $x=0.07$ (Xu scale $\Delta_{\mathrm{AF}}=0.08$) | Not tested | $\Gamma=0.03\text{--}0.18$: **$R_H=-1.17 \to -0.55$** (explicit bare-band gap mismatch) |
| $x=0.09$ ($\Delta_{\mathrm{AF}}=0.20$) | $p=0.08, \Gamma=0.06$: $R_H=+1.31, S=+23.9$ | Raw $\Gamma_{1/2}=0.174$: **$R_H=-0.57, S=+7.4$** [fails]; $\Gamma_{\mathrm{dis}}+\Gamma_{\mathrm{QP}}=0.061$: **$R_H=+1.29, S=+28.7$** |
| Opposite-sign window ($R_H < 0, S > 0$) | $x=0.10$: $R_H=-0.22$ [$+0.39$], $S=+15.3$ | $x=0.12$: $R_H=-0.54$ [$-0.04$], $S=+12.0$ |
| $x=0.16$ residual Slater ($\Delta_{\mathrm{AF}}=0.06$) | Separate check ($p=0.12, \Gamma=0.05$): $R_H=-0.66, S=-3.1$ | Alloy $p=0.099, \Gamma_{\mathrm{dis}}=0.047$: $R_H=-0.75, S=-3.5$ |
| $x=0.18$ PM plateau ($T=50\text{--}400\text{ K}$) | $R_H=-0.56\to -0.48$, $S=+1.1\to +10.5$ | $R_H=-0.64\to -0.58$, $S=+1.0\to +9.9$ |

---

## Response to Reviewer Request 2: Ru Valence Anomaly ($\mathrm{Ru}^{4.42+} \to \mathrm{Ru}^{4+}$) and Classical 0.407 Percolation Attribution

> *"Please correct or justify the Ru claim: your output gives a Ru valence of $4.42$ at $x = 0.05$ and $4.14$ at $x = 0.15$ (electrons move from Ru to Ir), which the write-up does not report and which conflicts with Ru being locked near $4+$. Please also state that the $0.407$ threshold comes from classical site percolation and is not a result of the DMFT and alloy calculation."*

### Changes Made
1. **Diagnosed the root cause of the previous $\nu_{\mathrm{Ru}} = 4.419, 4.137$ anomaly (Parts 1 & 4E):**
   - The previous code mixed inconsistent interaction conventions: $t_{2g}$–$t_{2g}$ cRPA for Ir and Rh (Martins *et al.*, 2017), but Mravlje *et al.*'s (2011) empirically enhanced DMFT Hund's coupling $\mathcal{J}_{\mathrm{Ru}} = 0.40\text{ eV}$ ($\mathcal{U}_{\mathrm{Ru}} = 2.30\text{ eV}$) for Ru (whereas Mravlje *et al.*'s footnote notes their cRPA value was $J = 0.25\text{ eV}$).
   - Because $d^3$ is the high-spin $S=3/2$ half-filled Hund's state, the $d^4 \to d^3$ removal level relative to FLL double counting satisfies $\mu^-_{\mathrm{Ru}} - \Delta_{\mathrm{Ru}}^{\mathrm{bare}} \approx -\frac{1}{2}\mathcal{U} + 3\mathcal{J} + \Delta E_1$. Inflating $\mathcal{J}$ from cRPA $0.26\text{ eV}$ to $0.40\text{ eV}$ (and lowering $\mathcal{U}$ from $2.56$ to $2.30\text{ eV}$) raised $\mu^-_{\mathrm{Ru}}$ by **$+0.5503\text{ eV}$** (from $-0.6213\text{ eV}$ to $-0.0711\text{ eV}$), close enough to the Ir midgap ($+0.3169\text{ eV}$) that bath hybridization and positive Ewald Madelung feedback drove spurious Ru $\to$ Ir electron transfer ($\nu_{\mathrm{Ru}} = 4.364, 4.098$ in diagnostic Part 4E).
2. **Fixed Ru parameters to consistent $t_{2g}$–$t_{2g}$ cRPA across all three species (Parts 1, 2, 4D, 4E):**
   - Adopted Vaugier, Jiang & Biermann (2012, Table VII) $t_{2g}$–$t_{2g}$ cRPA for $\mathrm{Sr}_2\mathrm{RuO}_4$ ($\mathcal{U}_{\mathrm{Ru}} = 2.56\text{ eV}, \mathcal{J}_{\mathrm{Ru}} = 0.26\text{ eV}$; same Biermann-group cRPA convention as Martins *et al.*, 2017) with $\lambda_{\mathrm{Ru}} = 0.161\text{ eV}$ (Martins *et al.*, 2017 Table 1). Also fixed the stoichiometric $\mathrm{Sr}_2\mathrm{RuO}_4$ benchmark in Part 2 to undistorted $I4/mmm$ $\varepsilon_{xy} = 0.0\text{ eV}$ and proper FLL $\mu$ initialization (`n_J = (1.653, 1.777, 0.587)`, `Z_J = (0.144, 0.257, 0.154)`).
   - **Verified locking across all 4 Ru compositions (explicitly reported in `SOLUTION.md` Table 2):** $\nu_{\mathrm{Ru}} = 3.973, 3.980, 4.014, 4.020$ and $p_{\mathrm{f.u.}} = +0.001, +0.003, -0.004, -0.009$ at $x = 0.05, 0.15, 0.30, 0.45$. Replacing Vaugier cRPA with Mravlje's cRPA ($\mathcal{U}=2.30, \mathcal{J}=0.25\text{ eV}$) confirms the same locking ($\nu_{\mathrm{Ru}} = 3.979, 3.995$).
   - **Corrected Ru disorder and SOC comparison using pole-free high-frequency observables:** Replaced low-frequency $\mathrm{Re}\,\Sigma(i\eta)$ (which diverges across the Ir Mott pole in Ru alloys, causing the spurious previous `stdV = 0.709 eV` and `leff = 1.464 eV`) with high-frequency static $\lambda_{\mathrm{stat}}$ and $\mathrm{std}(V_{\mathrm{stat}})$ from $\Sigma(i\omega_{\max})$. We withdraw the previous "$4.7\times$ stronger electrostatic disorder in Ru" claim: static dipole disorder is actually *smaller* in $\mathrm{Ru}^{4+}$-locked alloys than in charge-transferring Rh alloys ($\mathrm{std}(V_{\mathrm{stat}}) = 0.117$ vs. $0.265\text{ eV}$ at $x=0.15$), while Ru genuinely yields $2.7\times$ stronger paramagnetic $J_{1/2}$ scattering ($\Gamma_{1/2} = 0.426$ vs. $0.156\text{ eV}$), $3\times$ weaker static SOC dilution, and $f_{\mathrm{Ru}}(E_F) = 0.86$ at $x=0.45$.
3. **Explicitly attributed $0.40725$ to classical 2D square-lattice site percolation:**
   - Stated prominently in `## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`, and `verify.py` Part 3 that $x_p^{\mathrm{nn+nnn}} = 1 - p_c^{\mathrm{nn}} = 0.40725395(3)$ is the known **classical 2D square-lattice site percolation threshold** (Feng, Deng & Blöte, PRE 78, 031136 (2008), `arXiv:0901.1370`; previously invoked for $\mathrm{Sr}_2\mathrm{Ir}_{1-x}\mathrm{Ru}_x\mathrm{O}_4$ by Yuan *et al.*, 2015 and Brouet *et al.*, 2021)—**not** a result derived from the DMFT/alloy calculation—and noted the unmodeled $I4_1/acd \to I4/mmm$ structural transition near $x_{\mathrm{Ru}} \approx 0.50$.

| Ru Alloy Observable | Previous Submission (mixed DMFT $\mathcal{J}=0.40\text{ eV}$) | Revised Submission (consistent cRPA $\mathcal{U}=2.56, \mathcal{J}=0.26\text{ eV}$) |
|---|---|---|
| Atomic $\mu^-_{\mathrm{Ru}}$, $\mu^+_{\mathrm{Ru}}$, $U_{\mathrm{eff}}^{\mathrm{Ru}}$ | $-0.0705, +1.3913, 1.4617\text{ eV}$ | **$-0.6213, +1.5320, 2.1534\text{ eV}$** |
| $\nu_{\mathrm{Ru}}(x=0.05, 0.15, 0.30, 0.45)$ | $4.419, 4.137, 4.035, 4.013$ (unreported!) | **$3.973, 3.980, 4.014, 4.020$** (locked near $4+$) |
| $p_{\mathrm{f.u.}}(x=0.05, 0.15, 0.30, 0.45)$ | $-0.021, -0.020, -0.011, -0.006$ | **$+0.001, +0.003, -0.004, -0.009$** |
| $\Gamma_{1/2}(0.15)$ & $f_{\mathrm{Ru}}(E_F, 0.45)$ | $0.652\text{ eV}$ ($4.1\times$ Rh); $0.71$ | **$0.426\text{ eV}$ ($2.7\times$ Rh); $0.86$** |
| Potential disorder at $x=0.15$ | $\mathrm{std}(V) = 0.709\text{ eV}$ (claimed "$4.7\times$ Rh") | $\mathrm{std}(V_{\mathrm{stat}}) = 0.117\text{ eV}$ (smaller than Rh's $0.265\text{ eV}$; claim withdrawn) |
| $x_p^{\mathrm{nn+nnn}} = 0.40725$ attribution | Presented alongside DMFT/alloy results | Explicitly attributed to classical 2D site percolation (Feng *et al.*, 2008) |

---

## Response to Reviewer Request 3: Re-entrant Insulator, $l/d$, Participation Ratio, $\mathrm{Sr}_2\mathrm{RhO}_4$ Placeholder, and Explicit Disagreements

> *"Please support or withdraw the re-entrant insulator and overall quantitative-agreement claims: your $l/d$ ratio rises steadily from $0.70$ to $2.50$ between $x = 0.05$ and $0.70$, the participation ratio is lower at $x = 0.05$ ($0.045$) than at $x = 0.45$ to $0.70$ ($0.087$), and $l/d = 0.20$ for metallic $\mathrm{Sr}_2\mathrm{RhO}_4$ comes from a placeholder hole spacing. Deviations such as a Rh valence of $3.34$ against your quoted $3.17 \pm 0.03$ at $x = 0.11$ should also be stated as disagreements."*

### Changes Made
1. **Withdrew the re-entrant insulator claim and the overall quantitative-agreement claim:**
   - Explicitly stated in `## Result`, `## Which open part`, and `## Comparison with known results` that our single-site Hartree–Ewald DMFT + CPA model **does not produce a re-entrant insulating transition**: $l_{\mathrm{CPA}}/d$ rises monotonically from $0.70$ ($x=0.05$) to $2.51$ ($x=0.70$), disagreeing with Louat *et al.*'s (2018) ARPES downturn of $l(x)$ above $x=0.20$ and Qi *et al.*'s (2012) bulk variable-range-hopping re-entrant insulator ($0.24 < x < 0.85$).
2. **Fixed two mathematical bugs in the real-space participation ratio and added $L=12, 16, 24$ finite-size scaling:**
   - **Bug 1:** Previous code formed `H_rs = np.diag(eps_eff) + Z_12 * H_kin`, violating the $\omega=0$ pole equation $G^{-1}(0) = -\mathrm{diag}(\varepsilon_i^{\mathrm{eff}}) - H_{\mathrm{kin}}$ by multiplying $H_{\mathrm{kin}}$ by $Z_{1/2}$ without multiplying $\varepsilon_i^{\mathrm{eff}}$ by $Z_{1/2}$—artificially inflating disorder/bandwidth by $1/Z_{1/2}$ (most severely at $x=0.05$, where $Z_{1/2}$ is smallest).
   - **Bug 2:** Previous code selected `idx_ef = np.argsort(np.abs(ev_rs))[:20]` (states near $E=0$), which sampled localized band-tail states at $x=0.05$ (`PR_Z = 0.045`) rather than the actual half-filled band center (`N^2 // 2`).
   - **Fix (`realspace_pr_consistent`):** Evaluated `H_rs = np.diag(eps_eff) + H_kin` over the 20 eigenstates centered at `N^2 // 2` across $L = 12, 16, 24$. Result: $\mathrm{PR}_{\mathrm{cons}}(L=12/16/24)$ stays extended at $x=0.05$ ($0.340/0.351/0.340$) and $x=0.90$ ($0.347/0.336/0.330$), showing only a modest dip at the $x=0.45$ electrostatic disorder peak ($0.296/0.299/0.250$)—confirming **no strong Anderson localization** in the model.
3. **Removed the `d_hole = 99.9` placeholder bug for undoped $\mathrm{Sr}_2\mathrm{IrO}_4$ and metallic $\mathrm{Sr}_2\mathrm{RhO}_4$:**
   - Restricted $d = a/\sqrt{\pi p_{\mathrm{f.u.}}}$ and $l_{\mathrm{CPA}}/d$ strictly to the doped-Ir-LHB regime ($0 < x < 1$, $p_{\mathrm{f.u.}} > 0.005$); both $x=0.00$ and $x=1.00$ now output `d = N/A, l/d = N/A` (with explicit note that metallic $\mathrm{Sr}_2\mathrm{RhO}_4$ has carrier spacing $d \sim a/\sqrt{\pi} \approx 2.2\,\text{\AA}$, giving $l/d \sim 9$).
4. **Explicitly documented all quantitative disagreements with experiment (Table 1 and text of `SOLUTION.md`):**
   - $\nu_{\mathrm{Rh}}(0.11) = 3.332$ vs. Chikara $L_3$-edge $3.17 \pm 0.03$ ($+0.162$, $>5\sigma$);
   - $\nu_{\mathrm{Rh}}(0.15) = 3.361$ vs. Chikara $K$-edge $3.23 \pm 0.06$ ($+0.131$, $>2\sigma$; vs. $L_3$-edge $3.38\pm 0.03$ at $x=0.16$);
   - $\nu_{\mathrm{Rh}}(0.45) = 3.683$ vs. Chikara $K$-edge $3.77 \pm 0.02$ ($-0.087$, $>4\sigma$; vs. $L_3$-edge $3.61\pm 0.08$);
   - $\nu_{\mathrm{Rh}}(0.70) = 3.838$ vs. Chikara $K$-edge $3.93 \pm 0.03$ ($-0.092$, $>3\sigma$; vs. $L_3$-edge $3.83\pm 0.03$);
   - $p_{\mathrm{f.u.}}(x)$ peak shifted from $x \approx 0.25$ ($0.139$) to $x \approx 0.45$ ($0.143$) and $\sim 2\times$ excess at $x=0.70$ ($0.113$ vs. $0.049\text{--}0.064$);
   - Monotonic rise of $l_{\mathrm{CPA}}/d$ ($0.70 \to 2.51$) and absence of re-entrant localization.

| Rh Alloy Observable | Previous Submission | Revised Submission |
|---|---|---|
| $x=0.05$ PR | `PR_Z = 0.045` (band-tail + $1/Z$ bug) | $\mathrm{PR}_{\mathrm{cons}}(12/16/24) = 0.340/0.351/0.340$ |
| $x=0.45$ PR & localization claim | `PR_Z = 0.087` (claimed re-entrant insulator) | $\mathrm{PR}_{\mathrm{cons}}(12/16/24) = 0.296/0.299/0.250$ (claim withdrawn) |
| $x=0.70$ $l/d$ & PR | $l/d = 2.50$, `PR_Z = 0.087` | $l_{\mathrm{CPA}}/d = 2.51$ (explicitly noted as disagreeing with ARPES), $\mathrm{PR}_{\mathrm{cons}}(12/16/24) = 0.329/0.311/0.286$ |
| $x=1.00$ ($\mathrm{Sr}_2\mathrm{RhO}_4$) $d, l/d$ | `d = 99.9A, l/d = 0.20` (placeholder bug) | `d = N/A, l/d = N/A` (actual metallic $l/d \sim 9$) |
| $\nu_{\mathrm{Rh}}(0.11)$ vs. Chikara $L_3$ | `3.339` vs. `3.17 +- 0.03` (not flagged) | `3.332` vs. `3.17 +- 0.03` (explicitly flagged as $+0.162$, $>5\sigma$ disagreement) |
| $\lambda_{\mathrm{Rh}}$ check ($0.191$ vs. $0.161\text{ eV}$) | Not checked | Checked in Part 4C: $\nu_{\mathrm{Rh}}(0.05, 0.15, 0.45) = 3.188, 3.386, 3.703$ ($+0.020\text{--}0.025$ shift) |

---

## Additional Audit Fixes (Citations, Experimental Data, and Numerical Convergence)

1. **Corrected misattributed author lists and removed unopened references (`## Sources`):**
   - Fixed Chikara *et al.* (2017, `arXiv:1612.05579`) author list to *S. Chikara, G. Fabbris, J. Terzic, G. Cao, D. Khomskii, and D. Haskel* (previous draft had pasted Chikara 2015's author list).
   - Fixed Louat *et al.* (2018, `arXiv:1801.01459`) first author initial to *A. Louat* (previously `J.-B. Louat`).
   - Fixed Bertinshaw *et al.* (2020, `arXiv:2003.10343`) author list to *J. Bertinshaw, J. K. Kim, J. Porras, K. Ueda, N. H. Sung, A. Efimenko, A. Bombardi, Jungho Kim, B. Keimer, and B. J. Kim*.
   - Removed unopened/unverified citations (`arXiv:2503.19408`, `arXiv:2610.33196`, `arXiv:1702.07070`) and added the primary percolation reference Feng, Deng & Blöte (2008, `arXiv:0901.1370`); all 19 cited sources were downloaded and inspected directly.
   - Corrected Chikara *et al.*'s (2017) $K$-edge Rh valence at $x=0.70$ from `3.91` to `3.93 +- 0.03` (and $x=0.15, 0.35$ to `3.23 +- 0.06, 3.66 +- 0.05`) directly from Fig. 1(c) of `arXiv:1612.05579`.
2. **Numerical convergence & wording upgrades:**
   - Replaced `CubicSpline` with monotonicity-preserving `PchipInterpolator` on refined response grids (11 knots for Rh, 9 for Ru) and increased Ewald iteration budget with adaptive step damping, reducing Rh Ewald residuals from $2.5\times 10^{-3}$ to $\le 8.2\times 10^{-5}$ across all compositions.
   - Upgraded Part 5 Moyal–Kubo $k$-mesh from `Nk=32` to converged `Nk=48` (verified against `Nk=64`).
   - Removed loose uses of "exact", "first-principles", and "definitive" throughout `SOLUTION.md` and `verify.py`.
