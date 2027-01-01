# Revision Summary for PC-007242 (Issue #13064)

## Response to Reviewer Request #1

> **Reviewer comment (#13064):**
> *"1. Please remove or redo the 'superlinear cot(Theta_H) window' claim (Result item 4 and the Section 5 table): T_tr is defined in your Result as a departure of rho_xx or cot(Theta_H) from its B=0 temperature law, so the B-independent band-structure scale |mu|/2 is not T_tr(B). To keep the row, derive the field-induced departure from the zero-field cot(Theta_H) in that window and show that it applies as B goes to 0."*

### What was changed and why

We agree with the reviewer's critique: in the previous submission, labeling the $B$-independent band-structure crossover $T_{\mathrm{cr}} \sim |\mu|/2$ of Valentinis et al. (`arXiv:2511.01030`) as $T_{\mathrm{tr}}$ was inconsistent with our definition of $T_{\mathrm{tr}}(B)$ as a **field-induced** departure from the $B \to 0$ temperature law ($\rho_{xx}(T,0)$ or $[B\cot\Theta_H]_0(T)$).

We explicitly derived and numerically verified the true field-induced $\mathcal{O}(B^2)$ (and all-orders semiclassical + exact finite-$T$ Hofstadter Kubo–Bastin) departure from $[B\cot\Theta_H]_0(T)$ and $\rho_{xx}(T,0)$ across the intermediate-$T$ superlinear-$\cot\Theta_H$ window ($0.1t \lesssim T \lesssim t$), proving that it **does not apply as $B \to 0$**: both departures vanish uniformly as $\mathcal{O}((eBt)^2/\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})^2) \to 0$ throughout the window, so weak fields never terminate the superlinear window and the true $T_{\mathrm{tr}}(B)$ always drops below $|\mu|/2$ into the low-$T$ MFL regime (Row 1). Accordingly, we **removed** the superlinear-$\cot\Theta_H$ row from the Section 5 weak-field regime table, **redid** Result item 4, added the explicit derivation in **Section 3.1** and a clarifying remark in **Section 5**, and added **Module 8** to `verify.py`.

---

### Exact Old vs. New Changes

#### 1. `SOLUTION.md` — `## Result` (opening sentence & item 4)
- **Old (line 5):** `...from a fractional departure \delta_{\mathrm{tr}} of \rho_{xx}(T,B) or \cot\Theta_H(T,B) from its B=0 temperature law...`
- **New:** Clarified the normalized zero-field Hall-angle observable: `...of \rho_{xx}(T,B) or B\cot\Theta_H(T,B) from its B \to 0 temperature law...`
- **Old (item 4):**
  > `The coincidence also fails in the intermediate superlinear-\cot\Theta_H window of Valentinis et al. (arXiv:2511.01030), where T_{\mathrm{tr}} is pinned to the B-independent bandstructure scale T_{\mathrm{cr}} \sim |\mu|/2 while T_{\mathrm{th}}(B) \propto B/\ln(1/B)...`
- **New (item 4):**
  > `In particular, the intermediate-temperature superlinear-\cot\Theta_H window (0.1t \lesssim T \lesssim t) of Valentinis et al. (arXiv:2511.01030) terminates on cooling at the B-independent band-structure scale T_{\mathrm{cr}} \sim |\mu|/2 already present in the B \to 0 law [B\cot\Theta_H]_0(T), so T_{\mathrm{cr}} is not T_{\mathrm{tr}}(B); deriving the true \mathcal{O}(B^2) field-induced departure from [B\cot\Theta_H]_0(T) and \rho_{xx}(T,0) across this window (Section 3.1) shows that both vanish uniformly as \mathcal{O}((eBt)^2/\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})^2) \to 0 as B \to 0, so weak fields never end the superlinear window and the true T_{\mathrm{tr}}(B) always lies below |\mu|/2 in the low-T MFL regime (T_{\mathrm{tr}}(B) \propto B/\ln\ln(1/B), item 1).`

#### 2. `SOLUTION.md` — `## Derivation`, new **Section 3.1**
- Added **Section 3.1 ("Field-Induced Departure in the Intermediate-$T$ Square-Lattice Superlinear-$\cot\Theta_H$ Window (`arXiv:2511.01030`)")**, deriving:
  - The energy-integrated finite-$T$ Chambers conductivity across $\epsilon \in (-4t, 4t)$ (including thermal smearing across the Van Hove energy $\epsilon = 0$).
  - The exact momentum-space moments $M_p(\epsilon) = \frac{1}{2}\int_{\mathrm{BZ}}\frac{d^2k}{(2\pi)^2}\delta(\epsilon-\varepsilon_{\mathbf{k}})\mathrm{Re}[v_+^*(i D_B)^p v_+]$, with exact particle–hole parity $M_p(-\epsilon) = (-1)^p M_p(\epsilon)$ and Van Hove regularity $M_0(0) = \frac{4t}{\pi^2}$, $M_2(0) = \frac{16t^3}{3\pi^2}$, $M_{1,3}(0) = 0$.
  - The $\mathcal{O}(B^2)$ field-induced fractional departures $C_\rho(T)(eB)^2$ and $C_H(T)(eB)^2$ with $C_\rho(T) = \mathcal{I}_2/\mathcal{I}_0 - (\mathcal{I}_1/\mathcal{I}_0)^2$ and $C_H(T) = \mathcal{I}_3/\mathcal{I}_1 - \mathcal{I}_2/\mathcal{I}_0$, proving that the $\mathcal{O}(|\mu|/T)$ electron–hole cancellation cancels identically in $\mathcal{I}_3/\mathcal{I}_1$ (and non-perturbatively in $\Gamma/t$ via bipartite sublattice symmetry of $H_{\mathrm{Hof}}(B)$), yielding the uniform bound $\sup_{T \in [T_{\mathrm{cr}}, T_{\mathrm{cl}}]} |\Delta(B\cot\Theta_H)/[B\cot\Theta_H]_0| = \mathcal{O}((eBt)^2/\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})^2) \to 0$ as $B \to 0$.

#### 3. `SOLUTION.md` — `## Derivation`, **Section 5 Table & Remark**
- **Old table (6 rows):** Included the erroneous row:
  `| **Square-lattice superlinear-\cot\Theta_H window** (arXiv:2511.01030, 0.1t \lesssim T \lesssim t) | T_{\mathrm{cr}} \sim |\mu|/2 (B-independent) | \propto B / \ln(1/B) | \propto B / \ln(1/B) \to 0 | Fails |`
- **New table (5 rows):** **Removed** that row from the $B \to 0$ regime table (and updated the table column header to `$T_{\mathrm{tr}}(B)$ ($\rho_{xx}, B\cot\Theta_H$)`). Added an explicit **Remark on the intermediate-$T$ superlinear-$\cot\Theta_H$ window (`arXiv:2511.01030`)** right beneath the table explaining why it does not constitute a separate $B \to 0$ regime and instead falls into Row 1 as $B \to 0$.

#### 4. `verify.py` & `SOLUTION.md` — `## Verification` (new **Module 8** & Module 6 check)
- Added **Module 8** to `verify.py` (total runtime ~8.5 s single-threaded from `/tmp`, standard library + `numpy` + `scipy` only, exit code 0), which numerically verifies:
  1. Exact Van Hove limits at $\epsilon = -10^{-3}t$: $M_0 = 0.405281$ ($4/\pi^2 = 0.405285$), $M_2 = 0.540387$ ($16/(3\pi^2) = 0.540380$), $M_1 = 0.00176$, $M_3 = -0.00541$.
  2. Exact finite-$T$ Hofstadter Kubo–Bastin diagonalization vs. all-orders finite-$T$ Chambers right inside the superlinear window ($\mu = -0.2t$, $T = 0.25t$, $\Gamma = 0.25t$, $q \in \{50, 70, 90, 110\}$): $\sigma_{xx}^{\mathrm{Hof}}/\sigma_{xx}^{\mathrm{Ch}} \in [0.99853, 0.99919]$, `dMR` agreement to `< 0.0002`, and clean $\mathcal{O}(B^2)$ convergence toward $C_\rho = +21.8894$, $C_H = -32.7582$.
  3. Full YSYK scan ($\lambda = 0.10, a_0 = 4.0, \Lambda_q = 6.0, \mu = -0.2t, \delta = 0.05$) across $B \in [10^{-6}, 3\times 10^{-2}]$, showing that the maximum field-induced departure in the superlinear window $[0.10t, 0.45t]$ vanishes strictly as $B^2$ (`1.763e-01` at $B=3\times 10^{-2}$ down to `3.035e-10` at $B=10^{-6}$) while the true $T_{\mathrm{tr},H}(B)$ drops strictly below $|\mu|/2$ into the low-$T$ MFL regime ($n_{\cot\Theta_H}^{(0)}|_{T_{\mathrm{tr},H}}: 1.2303 \to 0.9589 \to 0.9815$; $T_{\mathrm{th},S}/T_{\mathrm{tr},H}: 0.01281 \to 0.01163$).
- Added a direct numerical check in **Module 6** verifying exact parabolic Landau-level Hall oscillation suppression $|d_{xy}/d_{xx}| = 0.00840$ vs. $(\Gamma/\omega_c)^2 = 0.01000$ at $\Gamma/\omega_c = 0.10$.

#### 5. Citation & Equation-Number Audit (bonus hygiene fixes against opened arXiv sources)
- Fixed equation-number citations to match the directly opened arXiv TeX sources exactly:
  - `arXiv:2103.08615`: `Eqs. (8.13), (D16)` $\to$ `Sec. VIII Eq. (8.20) and App. B Eq. (B.9)`; `Eq. (8.15)` $\to$ `Sec. VIII Eq. (8.21)`; `Eqs. (8.16)–(8.18)` $\to$ `Sec. VIII Eqs. (8.28)–(8.29) and App. B.5`.
  - `arXiv:2308.01956`: `Eqs. (2.43)–(2.45)` $\to$ `Sec. II.F.2–3, Eqs. (2.46)–(2.48)`; `Eq. (2.49)` $\to$ `Eq. (2.52)`; `Eq. (2.50)` $\to$ `Eq. (2.53)`.
  - `arXiv:1712.05026`: `Eq. (3.15)` $\to$ `Sec. IV.A Eq. (4.11)`.
- Cited `arXiv:2501.07792` (Source #10) explicitly in `## Comparison with known results` so every listed source is both directly opened and cited in the text, and updated the GitHub Issues API check date to `2027-01-01` referencing Issue #13064.
