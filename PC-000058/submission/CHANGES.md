# Summary of Revisions for PC-000058 (Issue #11469)

Every point raised by the reviewers on GitHub issue #11469 has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Withdraw or qualify causal conclusions

1. **Withdrew the claim that $\beta_{\sigma|M_{\rm sph}}^{\rm obs} > 2$ rules out non-causal assembly:**
   - *Before:* Claimed that any observed $\beta_{\sigma|\mathbf{X}}^{\rm obs} > 2$ "rules out pure mass-only/non-causal assembly."
   - *After:* Narrowed to the exact statistical conclusion: under joint normality and log-concave $r_{\rm infl}$-selection, $\beta_{\sigma|M_{\rm sph}}^{\rm obs} > 2$ rules out **only** the narrow conditional-independence null $\beta_{\sigma|M_{\rm sph}}^{\rm true} = 0$ ($M_{\rm BH}\perp\!\!\!\perp\sigma\mid M_{\rm sph}$). Added a general constructive proof in `## Derivation` (Section 2) showing that **any** positive-definite Gaussian covariance $\Sigma \succ 0$ is reproduced identically by a purely non-causal latent common-cause model $\mathbf{Y} = \Lambda\mathbf{H} + \boldsymbol{\varepsilon}$ with zero direct edges among observed variables, and verified in `verify.py` that even a **1-factor scalar latent common cause** ($q=1$) reproduces Shankar et al. (2025)'s ETG intrinsic covariance $S_{\rm int}$ ($\beta_{\sigma|M_{\rm sph}} = 3.15 > 2$) to machine precision ($\max|S_{\rm 1f}-S_{\rm int}| = 2.78\times 10^{-17}$, $\boldsymbol{\lambda}=(0.9111,0.1735,0.7276)$, positive $\mathrm{SD}(\boldsymbol{\varepsilon}) = (0.219, 0.061, 0.346)$ dex) as well as LTG $S_{\rm int}$ ($3.47\times 10^{-18}$, $\mathrm{SD}(\boldsymbol{\varepsilon}) = (0.407, 0.094, 0.217)$ dex). Stated explicitly that causal interpretation requires untestable structural assumptions (causal sufficiency + acyclicity $(s,m)\to M$).

2. **Relabeled direct-$\sigma$ and $M_{\rm sph}$ percentages as regression shares (not causal shares):**
   - *Before:* Described ETG 59.4–79.5% / 20.5–40.6% and LTG 56.7–87.4% splits as "direct $\sigma$-coupling", "$M_{\rm sph}$-mediated coupling", and "channel partition."
   - *After:* Relabeled throughout `SOLUTION.md` and `verify.py` as **partial-$\sigma$ regression shares** ($\beta_{\sigma|M_{\rm sph}}/\beta_{\rm tot}$) and **$M_{\rm sph}$-projected regression shares** ($\beta_{M_{\rm sph}|\sigma}\gamma_{M_{\rm sph}|\sigma}/\beta_{\rm tot}$), and variance components as **projected-$M_{\rm sph}$** and **residual conditional** variance shares, explicitly clarifying they are algebraic Schur-complement regression quantities rather than causal shares.

3. **Withdrew the verdict that the published causal reversal is an artifact; reported 7-node compelled masses and matched-sample sensitivity honestly:**
   - *Before:* Claimed the morphological causal reversal (Jin et al. 2025; Davis et al. 2026) is "proved" to be a "non-identifiable artifact" and that switching to Shankar et al.'s structural quintuple "eliminates the reversal completely."
   - *After:*
     - Prominently reported our exact 7-node compelled-edge masses in both `## Result` and `## Verification`, explicitly noting that they remain clearly asymmetric: $M_\bullet\to\sigma_0$ vs $\sigma_0\to M_\bullet$ compelled masses are **`0.2054` vs `0.0567`** in spirals ($N=28$), **`0.1247` vs `0.7285`** in ellipticals ($N=35$), **`0.1754` vs `0.6288`** in S0s ($N=38$), and **`0.1657` vs `0.4085`** in uncensored ellipticals (`E_det`, $N=20$).
     - Explicitly noted that the Shankar 5-node comparison changes **both sample and variables** (dropping star-formation proxies `sSFR` and `W2-W3`), and added **exact matched-sample 5-node enumeration tests** in `verify.py` on the identical overlapping galaxies (35 E, 25 S, 69 ETG):
       - Matched 35 E: `Davis5 E` `comp(sig->M)=0.659, comp(M->sig)=0.121, UNDIR=20.5%` $\to$ `Jin5_NoSF E` (dropping `sSFR`/`W2-W3`) `0.270 / 0.134, UNDIR=57.9%` $\to$ `Shankar5 E` `0.162 / 0.090, UNDIR=73.0%`.
       - Matched 25 S: `Matched Jin5_Davis S` `0.032 / 0.065, UNDIR=88.5%` vs `Matched Shankar5 S` `0.096 / 0.100, UNDIR=78.0%` (full `Shankar5 LTG (26)` adding `NGC 5055`: `0.052 / 0.052, UNDIR=76.7%`).
       - Matched 69 ETG: `Matched Jin5_Davis ETG` `0.364 / 0.076, UNDIR=56.0%` vs `Shankar5 ETG` `0.080 / 0.072, UNDIR=84.8%`.
     - Replaced the "artifact" verdict with the balanced conclusion that $z=0$ BGe causal discovery is **heavily diluted by Markov non-identifiability and strongly sensitive to censoring, variable choice, sample composition, and latent/selection violations—neither establishing nor definitively refuting a physical reversal**.

4. **Reported the $N=28$ latent-hub result alongside $N=500$:**
   - *Before:* Reported only the $N=500$ latent-hub simulation (`0.647 ± 0.066`, `100% > 0.5`) in `SOLUTION.md` while omitting the $N=28$ output from `verify.py`.
   - *After:* Reported **both** side-by-side in `## Result`, `## Verification`, and `verify.py` (with explicit assertions for both):
     - **$N=28$** (50 trials): $P(M_\bullet\to\sigma_0) = \mathbf{0.383 \pm 0.185}$ (`comp=0.069`) vs $P(\sigma_0\to M_\bullet) = 0.236 \pm 0.106$ (`comp=0.069`), `UNDIR=0.482`, **above $0.5$ in only `32%` of trials**.
     - **$N=500$** (50 trials): $P(M_\bullet\to\sigma_0) = \mathbf{0.647 \pm 0.066}$ (`comp=0.026`) vs $P(\sigma_0\to M_\bullet) = 0.353 \pm 0.066$ (`comp=0.006`), `UNDIR=0.967`, **above $0.5$ in `100%` of trials**.

---

## Request 2: Restate Davis et al. (2026) and King (2026) corrections as conditional results

1. **Davis et al. (2026) `-1.05 dex` shift restated as conditional and prior-dependent:**
   - *Before:* Labeled the $-1.05$ dex shift on the 12 Maiolino et al. (2024) high-$z$ JWST galaxies "purely an algebraic-inversion bias" / "spurious downward bias."
   - *After:* Explicitly proved and verified in Proposition 3 and `verify.py` that under $M_\bullet\to\sigma_0$ ($s\mid M \sim \mathcal{N}(\alpha+\beta_{s|M}M,\sigma_{s|M}^2)$), the algebraically inverted estimator $\hat M_{\rm inv}(s) = (s-\alpha)/\beta_{s|M}$ is the flat-prior MLE and is **strictly unbiased at every fixed true $M$** ($\mathbb{E}[\hat M_{\rm inv}(s)\mid M] = M$, conditional SD $= 0.667$ dex for Davis Eq. 3 / $0.890$ dex for spiral OLS). Derived the general target-prior Bayes MMSE formula $\hat M_{\rm Bayes}(s) = w_{\rm tgt}\hat M_{\rm inv}(s) + (1-w_{\rm tgt})\mu_M^{\rm tgt}$ and showed explicitly that the **$-1.05$ dex** median difference (or $-0.87$ dex using Davis's own Hyper-Fit forward SD) arises **conditionally when applying the local $z=0$ spiral mass prior** ($\mu_M=7.26, \sigma_M=0.73$) to high-$z$ hosts, and is **not shown to be spurious**:
     - Local spiral prior ($\mu_M=7.26, \sigma_M=0.73$): $-1.05$ dex (OLS forward) / $-0.87$ dex (Davis Hyper-Fit forward).
     - Lower-mass high-$z$ prior ($\mu_M=6.00, \sigma_M=0.73$): $-0.29$ dex (both).
     - Very low-mass prior ($\mu_M=5.50, \sigma_M=0.73$): $+0.01$ dex (OLS) / $-0.06$ dex (Hyper-Fit).
     - Broad prior ($\sigma_M=2.00$): $-0.13$ dex (OLS) / $-0.19$ dex (Hyper-Fit).
     - Flat/uninformative prior ($\sigma_M\to\infty$): $0.00$ dex (Hyper-Fit).

2. **Corrected King (2026) attribution and framed $\sigma^5$ and $\sigma^2$ slopes as consequences of assumed clearing-radius laws:**
   - *Before:* Claimed "King (2026) evaluated $M = M_\sigma e^{t/t_S}$ using a constant-$M$ outflow speed to claim three parallel $\sigma^4$ sequences" and stated our coupled ODE "refutes King (2026)'s 'three parallel $\sigma^4$ tracks'."
   - *After:* Opened and verified both King (2026, `arXiv:2602.13382`) and Zubovas & King (2012b, MNRAS 426, 2751, `arXiv:1208.1380`). Corrected the attribution everywhere: **King (2026) does not present an outflow-speed calculation**; he cites Zubovas & King (2012b) for the three parallel $M\propto\sigma^4$ tracks and adopts a clearing time of order two Salpeter times ($t\sim 2 t_S \implies M_\sigma({\rm BCE}) \sim e^2 M_\sigma \simeq 7.5 M_\sigma$), while also noting De Nicola et al. (2025)'s $M\text{--}R_c$ scouring correlation. Framed our coupled King–Pounds (2015, Eq. 46) ODE attractor ($R(t) = (81/10)^{1/3}v_{e,0}t_S e^{t/(3t_S)}$, $M_{\rm final}\propto \sigma^2 R_{\rm clear}^3$) explicitly as **conditional consequences of assumed continuous-driving clearing-radius scaling laws $R_{\rm clear}(\sigma)$**: $R_{\rm clear}\propto\sigma^{2/3}$ gives parallel $\sigma^4$ tracks (verified in `verify.py`: slope `4.038`), $R_{\rm clear}\propto R_{\rm vir}\propto\sigma$ steepens toward $\sigma^5$ (`4.651–4.969`), and $R_{\rm clear}=\text{const}$ flattens toward $\sigma^2$ (`2.120–2.931`).

---

## Request 3: Narrow and credit Theorem 1 + correct '285 local galaxies'

1. **Narrowed and credited Theorem 1 (now Proposition 1):**
   - *Before:* Called "Exact Distribution-Free Selection-Bias Precision Theorem" and claimed $\kappa_{\rm sel} > 0$ for "*any* sphere-of-influence selection function $w(\mathbf{a}^\top\mathbf{Y})$" / "*any* distance distribution $p(D)$."
   - *After:*
     - Credited explicitly to **Pearson (1903)**, **Aitken (1935)**, and **Lawley (1943)** for the multivariate Gaussian selection covariance update, **Sherman & Morrison (1950)** for the rank-1 inverse precision shift, and **Brascamp & Lieb (1976)** / **Saumard & Wellner (2014, `arXiv:1404.5886`)** for the log-concavity variance-reduction inequality.
     - Removed "distribution-free" everywhere and stated explicitly in the proposition itself that it **assumes joint normality** of $\mathbf{Y} \sim \mathcal{N}(\boldsymbol{\mu}, \Sigma)$.
     - Stated the **log-concavity condition for $\kappa_{\rm sel} > 0$ directly inside Proposition 1** (noting that $\log D$ having a log-concave density—e.g. 3D Euclidean volume or log-normal $D$—suffices by Pr\'ekopa's theorem, whereas arbitrary bimodal distance laws do not).
     - Added the reviewer's exact bimodal non-log-concave counterexample to both `SOLUTION.md` and `verify.py`: for $u\sim\mathcal{N}(0,1)$ and $w(u)=0.03+0.97\cdot\mathbf{1}[u>2]$, exact integration gives $\mathrm{Var}(u\mid S=1) = \mathbf{1.999966} > 1$ and $\kappa_{\rm sel} = \mathbf{-0.499991} < 0$; realized physically via a two-shell bimodal distance distribution in 3D Gaussian MC (`500,000` galaxies), verifying that $\kappa_{\rm sel} < 0$ *inflates* conditional variance (`0.350 -> 0.441` for `Pure sig^4`) and pushes $\beta_{\sigma|M_{\rm sph}}$ *away* from $2$ (`+3.997 -> +5.219`, breaking the lower bound) while still matching $\Omega_{\rm sel} = \Omega + \kappa_{\rm sel}\mathbf{a}\mathbf{a}^\top$.

2. **Corrected '285 local galaxies' via exact catalog name deduplication:**
   - *Before:* Stated "285 local dynamical/active galaxies" (summing overlapping catalog rows $101+95+40+16+33 = 285$).
   - *After:* Added `verify_catalog_deduplication()` in `verify.py` (with explicit assertions) and updated `SOLUTION.md` everywhere to report **285 catalog rows representing 169 distinct local galaxies** across the five local compilations (Jin25: 101; Shankar25: 95, 94 overlapping Jin25; Winkel24: 40, 1 overlapping [`NGC 3227`]; DeNicola25: 16, 0 overlapping; Dullo26: 33, 21 overlapping Jin25/Shankar25), plus 12 high-$z$ JWST galaxies with $\sigma_0$ estimates from Davis et al. (2026, Table 2).

---

## Citation & Verification Audit

- Every one of the **29 arXiv IDs** in `## Sources` was queried against `http://export.arxiv.org/api/query` (0 title/author mismatches) and opened from its downloaded primary LaTeX/PDF source in `work/PC-000058/papers/`.
- `python3 /workspace/submission/PC-000058/verify.py` runs standalone with Python 3 stdlib + `numpy` + `scipy` only (zero network access) and exits with code `0` in **20.7 s**.
