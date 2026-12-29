# Summary of Revisions for PC-000746 (Issue #11583)

This document lists every numbered reviewer request from GitHub issue `#11583` together with the exact analytical, code, numerical, and textual changes implemented in `SOLUTION.md` and `verify.py`, plus four additional mathematical, data, and bibliographic corrections discovered during the revision audit.

---

## Reviewer Request 1: Cubic-Damping Factor of 2 and Spurious 1.7–2.0x Fourth-Cumulant Enhancement

**Reviewer request:**
> Please correct the cubic-damping factor of 2: with your definition of $E(k)$, $D_\beta$ is $\beta$ (not $2\beta$) times $\operatorname{Re}\langle \hat{\mathbf{u}}^* \cdot \widehat{|\mathbf{u}|^2\mathbf{u}}\rangle$ summed over the shell, and the Gaussian value $2\alpha_{\mathrm{eff}} E(k)$ equals $8\beta E_{\mathrm{tot}} E(k)$, whereas `Db_ratio` in `verify.py` divides by $4\beta E_{\mathrm{tot}} E(k)$; with the right denominator the `2D-CubicBeta` and `2D-TTSH` ratios are about $0.89$ and $0.99$ rather than $1.78$ and $1.98$, so the claimed $1.7\text{--}2.0\times$ fourth-cumulant enhancement should be withdrawn and the code and text updated.

**Changes made:**
1. **Equation fixes in `SOLUTION.md` (`## Result` and `## Derivation` §1, Criterion C2):**
   - Corrected the spectral shell cubic-dissipation definition from
     $$D_\beta(k) = 2\beta \sum_{|\mathbf{q}|\in\mathrm{shell}\,k} \operatorname{Re}\langle \hat{\mathbf{u}}^*(\mathbf{q})\cdot \widehat{|\mathbf{u}|^2\mathbf{u}}(\mathbf{q})\rangle \quad (\text{old})$$
     to
     $$D_\beta(k) = \beta \sum_{|\mathbf{q}|\in\mathrm{shell}\,k} \operatorname{Re}\langle \hat{\mathbf{u}}^*(\mathbf{q})\cdot \widehat{|\mathbf{u}|^2\mathbf{u}}(\mathbf{q})\rangle \quad (\text{new}),$$
     explicitly noting that since $E(k) = \frac{1}{2}\sum_{\mathrm{shell}}\langle|\hat{\mathbf{u}}(\mathbf{q})|^2\rangle$, $\partial_t(\frac{1}{2}|\hat{\mathbf{u}}|^2) = \operatorname{Re}(\hat{\mathbf{u}}^*\cdot\partial_t\hat{\mathbf{u}})$ gives prefactor $2$ on linear terms ($2\alpha E(k)$, $2\nu k^2 E(k)$) and prefactor $\beta$ on the cubic term.
   - Explicitly displayed the Gaussian shell value $D_\beta^{\mathrm{Gauss}}(k) = 2\alpha_{\beta,\mathrm{eff}} E(k) = \frac{4(d+2)}{d}\beta E_{\mathrm{tot}} E(k)$, which equals **$8\beta E_{\mathrm{tot}} E(k)$ in 2D** (matching Mukherjee et al., Nat. Phys. 2023, Eq. B8) and **$\frac{20}{3}\beta E_{\mathrm{tot}} E(k)$ in 3D**.
   - Also corrected a real-space Wick contraction index typo in old `SOLUTION.md` line 85 (old: `2<u_i(x) u_j(x')><u_j(x) u_i(x')>`; new: `2<u_i(x') u_j(x)><u_j(x) u_i(x)>`, using single-point isotropy $\langle u_j(\mathbf{x})u_i(\mathbf{x})\rangle = \frac{1}{d}\langle|\mathbf{u}|^2\rangle\delta_{ij}$).
2. **Code fixes in `verify.py`:**
   - **Module 1 (lines 145–200):** Replaced the previous single-point Monte Carlo check with a direct **Fourier-space shell verification** of $D_\beta(k) / D_\beta^{\mathrm{Gauss}}(k)$ on synthetic divergence-free isotropic Gaussian velocity fields in both 2D ($64^2$, 300 realizations) and 3D ($32^3$, 80 realizations), yielding `1.0009` in 2D (denominator $8\beta E_{\mathrm{tot}} E$) and `1.0032` in 3D (denominator $\frac{20}{3}\beta E_{\mathrm{tot}} E$), asserted within $\pm 0.02$ of `1.0000`.
   - **Module 2 (line 504):** Fixed `Db_ratio` denominator from `4.0 * beta * E_tot * np.sum(Ek[k1:k2+1])` to `8.0 * beta * E_tot * np.sum(Ek[k1:k2+1])`, and tightened assertions (lines 629, 633) from `0.8 < Db_ratio < 2.5` to `0.75 < Db_ratio < 1.15` (`2D-CubicBeta`) and `0.85 < Db_ratio < 1.15` (`2D-TTSH`).
   - **Module 3 (line 916):** Added `Db_ratio_3d` with the 3D Gaussian denominator `(20.0 / 3.0) * beta * E_tot * np.sum(Ek[k1:k2+1])` for `3D-CubicBeta`, asserted in `(0.55, 1.25)` (line 1023).
3. **Claim withdrawn & old vs. new numbers:**
   - **Withdrawn claim:** Completely withdrew the erroneous claim that fourth-cumulant non-Gaussianity enhances $D_\beta(k)$ to $1.7\text{--}2.0\times$ its Gaussian value.
   - **Old vs. new numbers:**
     | Quantity | Old (wrong denominator) | New (corrected denominator) |
     |---|---|---|
     | 2D synthetic Gaussian Fourier check | (not computed in Fourier space) | `1.0009` ($D_\beta / (8\beta E_{\mathrm{tot}} E)$) |
     | 3D synthetic Gaussian Fourier check | (not computed in Fourier space) | `1.0032` ($D_\beta / (\frac{20}{3}\beta E_{\mathrm{tot}} E)$) |
     | `2D-CubicBeta` `Db_ratio` | `1.78` | **`0.895`** |
     | `2D-TTSH` `Db_ratio` | `1.98` | **`0.988`** |
     | `3D-CubicBeta` `Db_ratio3d` | (not computed) | **`0.710`** |
   - Revised interpretation: the quasi-normal Gaussian closure reproduces $D_\beta(k)$ within $\sim 1\%$ in `2D-TTSH` and within $11\text{--}29\%$ (modest sub-Gaussian suppression) in the narrow-band forced `2D-CubicBeta` and `3D-CubicBeta` runs.

---

## Reviewer Request 2: Restate Claims Going Beyond the Derivation (C3 Finite-$R$, TTSH, Necessity vs. Sufficiency)

**Reviewer request:**
> Please restate the claims that go beyond the derivation: the C3 'if and only if $p > 1$' is false at finite scale ratio $R$ (for $p = 1$, taking $\Pi_0 = \Pi(k_1)$, the leakage over $[k_1, R k_1]$ is $\ln R / \ln(k_1/k_a)$, which is below $0.2$ for $R = 10$ once $k_1/k_a$ exceeds about $10^5$); the TTSH 'structurally impossible' conclusion does not follow, since $\mathrm{Fr}_\beta(k_1)$ falls as $k_1^{-2/3}$ and the lower bound on $\beta\langle u^2\rangle$ assumes a non-negative net Swift–Hohenberg injection that is not shown; and C1–C4 should not be called necessary and sufficient without a sufficiency proof.

**Changes made:**
1. **Criterion C3 restated with exact finite-$R$ formulas (`SOLUTION.md` `## Result` & `## Derivation` §1; `verify.py` Module 1 lines 124–143):**
   - **Withdrawn claim:** Removed "a constant-flux inertial range exists if and only if $p > 1$".
   - **New derivation & assertions:** Normalizing by incoming flux $\Pi_0 = \Pi(k_1) = \int_{k_a}^{k_1} I(q)\,dq$ for $I(k) = I_0 (k/k_a)^{-p}$ ($k \ge k_a$) over $[k_1, R k_1]$ yields all three finite-$R$ regimes explicitly:
     - $p > 1$: $\mathcal{I}_{\mathrm{leak}} = \frac{(k_a/k_1)^{p-1}(1 - R^{-(p-1)})}{1 - (k_a/k_1)^{p-1}}$ (UV-convergent; supports arbitrarily wide $R \to \infty$ at finite $k_1/k_a \ge (1 + \varepsilon_{\mathrm{flux}}^{-1})^{1/(p-1)}$).
     - $p = 1$: $\mathcal{I}_{\mathrm{leak}} = \frac{\ln R}{\ln(k_1/k_a)} \le \varepsilon_{\mathrm{flux}} \iff k_1/k_a \ge R^{1/\varepsilon_{\mathrm{flux}}}$ (possible at finite $R$, requiring exponential scale separation $k_1/k_a \ge 1.0\times 10^5$ for $R=10, \varepsilon_{\mathrm{flux}}=0.20$).
     - $p < 1$: $\mathcal{I}_{\mathrm{leak}} = \frac{R^{1-p}-1}{1 - (k_a/k_1)^{1-p}} > R^{1-p} - 1$ for all $k_1 > k_a$, strictly impossible at any $k_1/k_a$ once $p \le p_{\min}(R, \varepsilon_{\mathrm{flux}}) := 1 - \frac{\ln(1+\varepsilon_{\mathrm{flux}})}{\ln R}$ (`0.9208` for $R=10, \varepsilon_{\mathrm{flux}}=0.20$).
   - Clarified that $p > 1$ is necessary for UV-convergent forcing and arbitrarily wide $R \to \infty$ at fixed $k_1/k_a$, whereas at finite $R$ the impossibility threshold is $p \le p_{\min}(R, \varepsilon_{\mathrm{flux}})$. All three formulas and thresholds are verified against `scipy.integrate.quad` to $\le 4.44\times 10^{-16}$ in Module 1.
2. **TTSH argument narrowed and corrected (`SOLUTION.md` `## Result`, `## Derivation` §1, `## Comparison with known results`):**
   - **Withdrawn claims:** Removed "making constant-flux K41 structurally impossible in TTSH" and removed the unjustified lower bound $\beta\langle|\mathbf{u}|^2\rangle \ge |\alpha|/\kappa_u$.
   - **New statement:** Wrote the exact global energy balance $\beta\kappa_u\langle|\mathbf{u}|^2\rangle = |\alpha| + \langle|\mathbf{u}|^2\rangle^{-1}\int_0^\infty 2(\Gamma_0 k^2 - \Gamma_2 k^4)E(k)\,dk$, explicitly noting both caveats: (i) the Swift–Hohenberg integral has indefinite sign (positive below $\sqrt{\Gamma_0/\Gamma_2}$, negative above), and (ii) $\mathrm{Fr}_\beta(k_1) \propto k_1^{-2/3}$ decreases with $k_1$. Concluded accurately that Criterion C2 provides a quantitative diagnostic explaining why standard bacterial-turbulence TTSH parameter regimes (such as Mukherjee et al. 2023 and our `2D-TTSH` run with $\mathrm{Fr}_\beta = 0.72, D_{\beta,\mathrm{leak}} = 18.03, D_{\alpha,\mathrm{leak}} = 9.55$) exhibit non-constant flux, without claiming unconditional impossibility across all asymptotic limits of TTSH parameter space.
3. **Necessity vs. sufficiency corrected (`SOLUTION.md` throughout, including `## Which open part`):**
   - **Withdrawn claim:** Removed "necessary and sufficient (under K41 self-similarity)".
   - **New framing:** Stated C1–C4 everywhere as **necessary self-consistency conditions** under a K41 self-similar ansatz, explicitly explaining in `## Derivation` §1 and `## Which open part` that while bounding total integrated leakage $\mathcal{I}_{\mathrm{leak}} + \mathcal{D}_\alpha + \mathcal{D}_{\alpha_p} + \mathcal{D}_\beta + \mathcal{D}_\nu \le \varepsilon_{\mathrm{flux}}$ guarantees flux constancy $\delta_\Pi \le \varepsilon_{\mathrm{flux}}$ given $\Pi(k_1) \neq 0$, a dynamical sufficiency proof that a given active PDE realizes $E(k) \propto k^{-5/3}$ remains open.

---

## Reviewer Request 3: 2D and 3D Simulations, Leakage $\le 0.20$, $\langle S_{av}\rangle$, and 3D Lagrangian Tracking

**Reviewer request:**
> Please revise the statement that the criteria are directly verified in 2D and 3D simulations with Lagrangian tracking: the 3D module in `verify.py` tracks no particles, the `2D-K41` friction leakage (`0.36`) and `3D-K41` viscous leakage (`0.51`) exceed your `0.20` tolerance, and the `2D-K41` $\langle S_{av}\rangle$ (`0.44`) is half the predicted `0.88`, so either add runs that meet the stated conditions or describe the simulations as qualitative illustrations.

**Changes made (we implemented genuine 2D and 3D runs meeting $\le 0.20$ leakage with simultaneous 2D and 3D Lagrangian tracking, kept finite-Re/linear-drag control runs, AND honestly documented the finite-resolution scope):**
1. **Generalized C1 and C2 to explain the old leakage violations quantitatively (`SOLUTION.md` `## Derivation` §1; `verify.py` Module 1 lines 93–122):**
   - Derived the closed-form leakage bounds for $m$-th order hyperviscosity $-\nu_{2m}(-\nabla^2)^m\mathbf{u}$ and $p$-th order hypofriction $-\alpha_p(-\nabla^2)^{-p}\mathbf{u}$.
   - Demonstrated why the old $128^2$ linear-friction run (`p=0`, needing $k_1/k_\alpha \ge 455.7$ at $R=5, C_K=6$) and old $48^3$ Newtonian run (`m=1`, needing $k_\eta/k_2 \ge 5.04$ at $R=3, C_K=1.5$) *necessarily* exceeded $0.20$ leakage, whereas biharmonic hypofriction ($p=2$, lowering $k_1/k_{\alpha,2}$ from $455.7$ to **`1.73`**) in 2D and triharmonic hyperviscosity ($m=3$) in 3D isolate dissipation cleanly outside the inertial window even at $128^2$ and $64^3$.
2. **2D suite upgraded (`verify.py` Module 2, lines 250–645):**
   - Upgraded `2D-K41` and `2D-Galilean2` ($N=128^2$, $k\in[4,18]$, $R=4.5$) to biharmonic hypofriction ($p=2, \alpha_2 = 1.2, \alpha = 0$) and kept the old linear-friction case explicitly as `2D-LinearAlpha` ($\alpha=0.06$) to verify C2's linear-drag prediction (`Da_leak = 0.36 > 0.20`, depressing `<Sav>` to `+0.546` vs `+0.861`).
   - Added explicit `Dn_leak` and `Dh_leak` tracking and assertions (`<= 0.20`) in `verify.py`.
   - **Old vs. new `2D-K41` numbers:**
     | Metric | Old `2D-K41` ($\alpha=0.06$) | New `2D-K41` ($p=2, \alpha_2=1.2$) |
     |---|---|---|
     | $\delta_\Pi$ | `0.181` | **`0.027`** ($\le 0.20$) |
     | Total spectral leakage ($I+D_\alpha+D_{\mathrm{hypo}}+D_\beta+D_\nu$) | `0.36+` (exceeded `0.20`) | **`0.023`** (`0.00/0.00/0.019/0.00/0.004`, all $\le 0.20$) |
     | $\langle S_3^{\mathrm{tot}}/r\rangle$ vs. pred $-2\Pi/\lambda$ | `+0.651` vs `+0.876` (26% off) | **`+0.696` vs `+0.741`** (6.1% diff) |
     | $\langle S_{av}\rangle$ vs. pred $-2\Pi/\lambda$ | `+0.440` vs `+0.876` (50% off) | **`+0.677` vs `+0.741`** (8.6% diff) |
     | `2D-Galilean2` $\langle S_{av}\rangle$ vs. pred | `+0.230` vs `+0.388` (41% off) | **`+0.285` vs `+0.326`** (12.6% diff; total leak `0.014`) |
3. **3D suite upgraded with $64^3$ hyperviscous `3D-K41` AND genuine 3D Lagrangian tracking (`verify.py` Module 3, lines 655–1026):**
   - Added trilinear 3D velocity interpolation (`_trilinear_vec3`) and simultaneous 3D Lagrangian particle tracking ($160$ particles at $\mathrm{St}=0.00, 0.30, 1.00$ in `3D-K41`; $120$ particles at $\mathrm{St}=0.00$ in `3D-Newt-FinRe`), plus isotropic forcing (including Hermitian-symmetric $k_z=0$ modes) and degeneracy-compensated isotropic 3D spectra $E_{\mathrm{iso}}(k)$.
   - Replaced the old $48^3$ Newtonian `3D-K41` (renamed and retained as `3D-Newt-FinRe` to illustrate C1's finite-Re Newtonian leakage `0.49 > 0.20`) with a $64^3$ $m=3$ hyperviscous `3D-K41` run ($k\in[3,9]$, $R=3.0$) that strictly meets both $\delta_\Pi \le 0.20$ and all leakages $\le 0.20$.
   - **Old vs. new `3D-K41` numbers:**
     | Metric | Old `3D-K41` ($48^3, m=1$) | New `3D-K41` ($64^3, m=3$) |
     |---|---|---|
     | $\delta_\Pi$ | `0.227` (exceeded `0.20`) | **`0.085`** ($\le 0.20$) |
     | Viscous leakage $D_\nu / |\Pi|$ | `0.51` (exceeded `0.20`) | **`0.14`** ($\le 0.20$; $I_{\mathrm{leak}} = 0.00$) |
     | $\langle S_3^{\mathrm{tot}}/r\rangle$ vs. pred $-\frac{4}{3}\Pi$ | `-0.512` vs `-0.512` | **`-0.693` vs `-0.791`** (12.4% diff) |
     | $\langle S_{av}\rangle$ vs. pred $-2\Pi$ | `-0.672` vs `-0.769` | **`-0.999` vs `-1.186`** (15.8% diff) |
     | 3D Lagrangian tracking ($\mathrm{St}=0$) | **None** | **$160$ tracers**: $k_v=3.08, k_a=4.91$, $p_{\zeta_2}=0.946$ (vs Eul $\zeta_2=0.949$) |
     | 3D Lagrangian caustic test ($\mathrm{St}=0.30, 1.00$) | **None** | $p_{\zeta_2}: 0.946 \to 0.683 \to \mathbf{0.484}$ |
4. **Honest finite-resolution caveats stated explicitly in `SOLUTION.md` (`## Which open part`, `## Verification`):**
   - Explicitly noted the modest inertial scale ratios ($R = 4.5$ in 2D, $R = 3.0$ in 3D), the use of biharmonic hypofriction / $m=3$ hyperviscosity to localize sinks on $128^2$/$64^3$ grids, the mild $m=3$ pre-dissipation bottleneck + $k=3$ discrete-shell transition flattening the $k\in[3,9]$ 3D isotropic slope to `-1.287` (`[4,9]` slope `-1.566`), and the finite 3D tracking horizon ($T_{\mathrm{meas}} \approx 7.3 T_L$, $\mathrm{St}=0$ MSD slope `1.42`).
5. **Single-core runtime optimization:**
   - Replaced 2-evaluation Heun RK2 with 1-evaluation IF-AB3 in Modules 2–3, used `scipy.fft(..., workers=1)`, restricted real-space structure-function lags to the inertial range, and eliminated redundant complex exponential recomputations in Module 4, so the expanded 5-module suite (including $64^3$ 3D + 3D Lagrangian tracking + `2D-LinearAlpha` + `3D-Newt-FinRe`) runs deterministically on a **single CPU core** in **147.13 s** (`< 5 min`, exit `0`, zero warnings).

---

## Additional Corrections Found During Audit

1. **Theorem 3 collisional sink partition (`SOLUTION.md` `## Result` & `## Derivation` §3 Part 2; `verify.py` Module 5 lines 1404–1465):**
   - Old `SOLUTION.md` lines 24 and 136 stated that 2-body contact flux carries fraction $\frac{2}{N-1}$ and 3-body jumps carry fraction $\frac{N-2}{N-1}$ (which summed to $\frac{N}{N-1} \neq 1$).
   - Fixed to the exact total collisional pair-KE dissipation rate $-\frac{2N}{N-1}\epsilon_{\mathrm{coll}}$, partitioned into **$\frac{2}{N}$** via the 2-body contact flux $-\frac{4}{N-1}\epsilon_{\mathrm{coll}}$ and **$\frac{N-2}{N}$** via 3-body jumps $-\frac{2(N-2)}{N-1}\epsilon_{\mathrm{coll}}$ (exact sum $= 1$). Directly verified in Module 5 for $N=50, e=0.5$: measured 2-body fraction `0.040000` matches `2/50 = 0.040000` to $< 10^{-12}$.
2. **Exact vector extraction of Bourgoin et al. (PRX 2020) Fig. 4(d) (`SOLUTION.md` & `verify.py` Module 1 lines 208–223):**
   - Replaced visually digitized data (`+0.476` at $6.5\text{ mm}$, crossing zero near $11.0\text{ mm}$) with exact 17-point vector coordinates extracted directly from `Sau_30.pdf` in the `arXiv:1911.05780` source archive (`+0.394` at $6.22\text{ mm}$, $+0.154$ at $8.40\text{ mm}$, $+0.040$ at $9.29\text{ mm}$, crossing zero near $9.6\text{ mm}$ with $-0.076$ at $10.27\text{ mm}$ and $-0.312$ at $16.95\text{ mm}$), and explicitly noted the unmeasured near-contact $g(r)$ caveat.
3. **Bibliographic accuracy (`SOLUTION.md` `## Sources`):**
   - Corrected author initials for Bonn et al., Nature Physics (2026) from `Z. Ma, I. Bantysh, X. Feng` to `T. Ma, O. Bantysh, W. Feng` (verified directly against `arXiv:2609.39348` `main.tex`).
   - Limited `## Sources` strictly to the 12 sources downloaded, opened, and read directly during this revision.
4. **Language discipline:**
   - Removed overstated terms ("necessary and sufficient", "structurally impossible", casual uses of "exact") across `SOLUTION.md`, keeping all claims strictly within what is proved or numerically measured.
