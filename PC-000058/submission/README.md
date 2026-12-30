# PC-58 (`PC-000058`): Physical Origin of the Black-Hole Mass–Stellar Velocity Dispersion Relation

Revised submission materials for Physics Commons **PC-58** (GitHub issue `#11469`), replacing the unrevised initial write-up.

## Files in This Submission

- **[`submission/SOLUTION.md`](submission/SOLUTION.md)** — Full revised write-up: executive results, exact proofs (Propositions 1–3, constructive latent common-cause equivalence, and coupled King–Pounds shell ODE), full verification tables, 33 verified primary sources, and literature comparison.
- **[`submission/verify.py`](submission/verify.py)** — Standalone verification script (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; exits with code `0` and zero warnings under `python3 -W error -I`).
- **[`submission/CHANGES.md`](submission/CHANGES.md)** — Complete revision log addressing Rounds 1 and 2 review comments, including drop-in replacement text for GitHub issue `#11469`.
- **[`verify_output.txt`](verify_output.txt)** — Reference stdout from running `submission/verify.py`.

## Summary of Revised Results

All analytical propositions and cross-catalog empirical tests are verified in `submission/verify.py` across five overlapping local compilations totaling **285 catalog rows representing 169 distinct local galaxies** after exact name deduplication (Jin et al. 2025: 101; Shankar et al. 2025: 95, 94 overlapping; Winkel et al. 2024: 40, 1 overlapping; De Nicola et al. 2025: 16, 0 overlapping; Dullo 2026: 33, 21 overlapping) plus 12 high-$z$ JWST galaxies with $\sigma_0$ estimates tabulated in Davis et al. (2026, Table 2).

1. **Proposition 1 — Pearson–Aitken–Sherman–Morrison Selection Lemma under Joint Normality and Log-Concave Selection:**
   - Assuming **joint normality** $\mathbf{Y} = (\log M_{\rm BH}, \log\sigma, \mathbf{X}^\top)^\top \sim \mathcal{N}(\boldsymbol{\mu}, \Sigma)$ ($\Omega = \Sigma^{-1} \succ 0$) and sphere-of-influence ($r_{\rm infl}$) selection $w(u)$ acting solely through $u = \mathbf{a}^\top\mathbf{Y} = \log(M_{\rm BH}/\sigma^2)$ with $\mathbf{a} = (1, -2, \mathbf{0}^\top)^\top$, combining the Pearson–Aitken (1903, 1935) multivariate Gaussian selection update with the Sherman–Morrison (1950) rank-1 inverse yields $\Omega_{\rm sel} = \Omega + \kappa_{\rm sel}\mathbf{a}\mathbf{a}^\top$ where $\kappa_{\rm sel} = \mathrm{Var}(u\mid S=1)^{-1} - \mathrm{Var}(u)^{-1}$ and $\tau_{\rm sel} = \kappa_{\rm sel}\epsilon_{\rm int}^2 > -1$.
   - **Sign condition ($\kappa_{\rm sel} > 0$) requires variance reduction (sufficient condition: log-concave non-constant $w(u)$):** Guaranteed by Brascamp–Lieb (1976, Theorem 4.1) whenever $\log D$ has a log-concave density (e.g., 3D Euclidean volume or log-normal $D$), but **not** for arbitrary selection or bimodal distance laws: for $u \sim \mathcal{N}(0, 1)$ and $w(u) = 0.03 + 0.97\cdot\mathbf{1}[u > 2]$, exact integration yields $\mathrm{Var}(u\mid S=1) = 2.000 > 1$ and $\kappa_{\rm sel} = -0.500 < 0$, which inflates scatter and pushes $\beta_{\sigma|\mathbf{X}}$ *away* from $2$.
   - **Scope under joint normality and log-concave ($\kappa_{\rm sel} > 0$) selection:** Pairwise residuals are not selection-invariant ($\beta_{\sigma|\mathbf{X}}$ shifts toward $2$, $\beta_{X_k|\sigma,\mathbf{X}_{-k}}$ attenuates by $(1+\tau_{\rm sel})^{-1}$); pure $r_{\rm infl}$-selection preserves $\beta_{M_{\rm sph}|\sigma} = 0$; positive definiteness of $\Omega_{\rm true}$ imposes $\tau_{\rm sel} < \tau_{\rm sel}^{\max} \equiv \epsilon_{\rm obs}^2 / (V_u^{\rm obs} - \epsilon_{\rm obs}^2)$; and observing $\beta_{\sigma|\mathbf{X}}^{\rm obs} > 2$ rules out **only** the narrow statistical null $\beta_{\sigma|\mathbf{X}}^{\rm true} = 0$ — it does **not** rule out non-causal assembly via latent common causes.

2. **EIV Partial-Regression and Scatter Budget, Latent Common-Cause Equivalence, and CLT Test (Shankar et al. 2025, $N=95$):**
   - Across 6 error models and $0\text{--}50\%$ $V_u$ shrinkage, early-type galaxies (ETGs, $N=69$; baseline $\beta_{\rm tot} = 4.68\pm 0.31$, $\beta_{\sigma|M_{\rm sph}} = 3.15\pm 0.44$ [$P>2$: $99.2\%$], $\beta_{M_{\rm sph}|\sigma} = 0.41\pm 0.10$, $\tau_{\rm sel}^{\max} = 0.401$) retain **59.4–79.5%** partial-$\sigma$ and **20.5–40.6%** $M_{\rm sph}$-projected **regression shares** (algebraic Schur-complement shares, not causal shares without untestable structural assumptions), while late-type/spiral galaxies (LTGs, $N=26$; $\beta_{\sigma|M_{\rm sph}} = 1.32\pm 1.94$, $\beta_{M_{\rm sph}|\sigma} = 1.20\pm 0.56$) retain **56.7–87.4%** $M_{\rm sph}$-projected regression shares.
   - **Constructive non-causal equivalence:** Even a **1-factor scalar latent common-cause model** (zero direct causal edges among $M_{\rm BH}, \sigma, M_{\rm sph}$) reproduces Shankar et al.'s ETG and LTG intrinsic covariances to machine precision ($2.78\times 10^{-17}$ and $3.47\times 10^{-18}$).
   - **Dry-merger CLT test:** ETG $M_{\rm BH}\text{--}M_{\rm sph}$ intrinsic scatter stays flat across three equal-size mass terciles ($d\log\epsilon/d\log M_{\rm sph} = -0.05$ vs $-0.50$ pure equal-mass CLT; $6.65\times$ above CLT in the top tercile).

3. **Causal-Discovery Sensitivity Audit and Conditional Prior-Dependent Inversion (Propositions 2 & 3):**
   - Exact 7-node rank-layer DP ($1{,}138{,}779{,}265$ DAGs) and exact 5-node enumeration ($29{,}281$ DAGs, $8{,}782$ MECs) show that undirected $k$-star $K_{1,k}$ multiplicity forces $P(M_\bullet\to X_i \mid K_{1,k}) = k/(k+1)$ ($0.800$ for $k=4$), leaving $68.4\%$ (7-node) and $91.4\%$ (5-node) of spiral connected mass unoriented.
   - **Honest compelled-edge splits and sensitivity:** In 7 nodes, compelled-edge masses stay clearly asymmetric across morphologies (`M->sig` vs `sig->M`: `0.2054` vs `0.0567` in S [$N=28$], `0.1247` vs `0.7285` in E [$N=35$], `0.1754` vs `0.6288` in S0 [$N=38$], and `0.1657` vs `0.4085` in 20 uncensored E after removing 15 WISE sSFR upper-limit galaxies where `P(sSFR->M)` drops `0.7749 -> 0.0860`). Matched-sample 5-node variable substitution shows strong sensitivity to omitting `sSFR` (matched-35 E `comp(sig->M)` drops `0.659 -> 0.270 -> 0.162`). A zero-feedback latent common-cause hub yields $P(M_\bullet\to\sigma_0) = 0.383\pm 0.185$ ($32\% > 0.5$) at $N=28$ vs $0.647\pm 0.066$ ($100\% > 0.5$) at $N=500$, and $r_{\rm infl}$-selection inflates compelled $\sigma\to M_\bullet$ mass $5.6\times$. Thus $z=0$ BGe neither proves nor refutes a physical causal reversal.
   - **Conditional prior-dependent Bayes vs fixed-$M$-unbiased inversion (Proposition 3):** Under $M_\bullet\to\sigma_0$, Davis et al. (2026)'s algebraically inverted estimator is **strictly unbiased at every fixed true $M$** ($\mathrm{SD} = 0.67$ dex for Davis Eq. 3). The $-1.05$ dex median shift ($-0.87$ dex using Davis's Hyper-Fit forward SD; $1/r^2 = 2.495\times$ local MSE ratio) on the 12 high-$z$ hosts is **conditional on applying the local $z=0$ spiral mass prior** ($\mu_M=7.26, \sigma_M=0.73$) and shrinks to $-0.29$, $+0.01/-0.06$, or $0.00$ dex under lower-mass or flat priors (it is not shown to be spurious).

4. **Coupled King–Pounds Energy-Driven Shell ODE (Conditional Clearing-Radius Consequences) and Multi-Catalog $\Delta_4$ Regimes:**
   - King (2026) cites Zubovas & King (2012b) for three parallel $M\propto\sigma^4$ tracks and adopts $t\sim 2t_S$ ($M_\sigma({\rm BCE}) \sim e^2 M_\sigma \simeq 7.5 M_\sigma$) without presenting an outflow-speed calculation, while noting De Nicola et al. (2025)'s $M\text{--}R_c$ scouring correlation.
   - Integrating King & Pounds (2015, Eq. 46) continuously with $M(t) = M_\sigma e^{t/t_S}$ yields the exact hypersonic self-similar attractor $R(t) = B v_{e,0} t_S e^{t/(3t_S)}$, $B = (81/10)^{1/3} \approx 2.008299$, and $M_{\rm final} \propto \sigma^2 R_{\rm clear}^3$. As direct conditional consequences of the assumed clearing-radius law: $R_{\rm clear}\propto\sigma^{2/3}$ yields parallel $\sigma^4$ tracks ($\beta_{\rm eff} = 4.038$); $R_{\rm clear}\propto R_{\rm vir}\propto\sigma$ steepens toward Silk–Rees $\sigma^5$ ($4.651\text{--}4.969$); and fixed $R_{\rm clear}$ flattens toward $\sigma^2$ ($2.120\text{--}2.931$).
   - Empirically, $85.7\%$ of Jin et al. spirals and $77.5\%$ of Winkel et al. active AGNs lie below $M_\sigma$; field ETGs sit near $M_\sigma$; Dullo (2026) core-Sérsic residuals track core break radius $R_b$ ($r=+0.84, p=1.4\times 10^{-9}$); and De Nicola et al. (2025) BCGs ($\Delta_4 = +0.847\pm 0.058$ dex) flatten to slope $1.85\text{--}2.15$ with median core mass deficit $M_{\rm def}/M_{\rm BH} = 0.92$.

## Reproduce

```bash
python3 -W error -I submission/verify.py
```

Requires Python 3 standard library, `numpy`, and `scipy` only (no network access; runs in `~21–30 s` and exits with code `0`).

## Provenance

Revised through Rounds 1 and 2 in response to Physics Commons review comments on issue `#11469`. Full derivation, verification tables, and all 33 verified citations are in [`submission/SOLUTION.md`](submission/SOLUTION.md); revision history and issue-body updates are in [`submission/CHANGES.md`](submission/CHANGES.md).
