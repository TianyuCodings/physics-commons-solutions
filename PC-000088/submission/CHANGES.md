# Revision Summary for Physics Commons PC-88 (Issue `#11417`)

This revision (Round 2, replying to `pc-intake:revision-2`) addresses both reviewer requests in full while preserving all Round 1 (`pc-intake:revision-1`) corrections. All four submission deliverables (`README.md`, `SOLUTION.md`, `verify.py`, `CHANGES.md`) are mutually consistent, every primary source has been verified directly from arXiv LaTeX/API and CrossRef metadata, and `verify.py` exits `0` cleanly in isolation.

---

## Revision Round 2 (`pc-intake:revision-2`)

### Response to Reviewer Request 1: Replacement of Stale `PC-000088/README.md`

> **Reviewer Request 1:** *Please replace or remove PC-000088/README.md, which at the pinned version still states all the points from the earlier requests: recovery of both Omega_p(R) and gamma(R) with a 9.3 to 32.5 times improvement (near lines 13, 73 and 132), that axisymmetric radial drift only shifts the even-in-y flux (line 56), and that FIRE-2 mode pairs explain the Du et al. super-rotating spirals and the F2 = 0 pole explains the Fedorov et al. discrepancy (lines 18 and 22).*

#### Audit of Removed Stale Lines from Pinned `PC-000088/README.md` (`b59bdc949818dd6220e33925561f7d1ec94caeb3`)
Inspection of the live pinned `PC-000088/README.md` (182 lines) confirmed that it had not been updated during Revision Round 1 and retained the pre-revision write-up verbatim. Every stale line has been removed by completely replacing `README.md`:

- **Lines 13, 73, 132, 170:** Removed the withdrawn claim of simultaneous nonparametric recovery of both $\Omega_p(R)$ and $\gamma(R)$ via regularized 2-field Volterra inversion and the withdrawn `9.3–32.5×` RMS error reduction (`6.749 -> 0.724` and `6.069 -> 0.187`).
- **Line 56:** Removed the incorrect parenthetical claiming axisymmetric radial mass drift adds an even-in-$x$ term shifting only the even-in-$y$ flux.
- **Lines 18, 136, 171:** Removed the overclaimed assertion that FIRE-2 $m=2$ mode pairs explain the TNG50 super-rotating spirals reported by Du et al. (2026); replaced with the scoped FIRE-2 decomposition (25/83 already super-corotating in one mode vs. 8/83 purely beating-induced) and an explicit statement that TNG50 beating remains an untested conjecture.
- **Lines 22, 104, 140, 172:** Removed the overclaimed assertion that the $F_2 = 0$ pole explains why Fedorov et al. (2026)'s radial-amplitude solution (Eq. 16, which contains only $F_1$ and assumed $A = 112.4\ (\mathrm{km\,s^{-1}})^2$) differs from their amplitude-ratio solution (Eq. 11), as well as the wrong table number (`Table 2` $\to$ `Table 4 / Sec. 4.3 & Sec. 7.2`).
- **Lines 21, 41, 147–163, 169–173:** Removed the missing normalization factor in $|Z_1|^2 - |Z_3|^2$, unrevised pre-Round-1 author orders and commented-out Du et al. title, overstated `improvement of the published record` claim, and uncalibrated novelty wording omitting Debattista, Gerhard & Sevenster (2002).

#### Replacement Made
- Created a clean, concise, 100% synchronized replacement `README.md` that points directly to `submission/SOLUTION.md` as the canonical write-up, `submission/verify.py` for reproduction, and `submission/CHANGES.md` for full revision history, explicitly cites Debattista, Gerhard & Sevenster (2002, Sec. 2.3, Eqs. 12–13), scopes novelty strictly to what goes beyond prior work, and contains zero withdrawn pre-revision claims.

---

### Response to Reviewer Request 2: Citation of Debattista, Gerhard & Sevenster (2002) & Narrowing of Novelty Claim

> **Reviewer Request 2:** *Please cite Debattista, Gerhard & Sevenster 2002 (arXiv:astro-ph/0203375, Section 2, Eqs. 12-13), which already carries an exponential growth term through the Tremaine-Weinberg equation for the Milky Way, and limit the novelty claim in the write-up and the issue to what goes beyond it, such as the snapshot-computable form of the growth integral, the straight-bar bias and the single-mode degeneracy.*

#### Primary-Source Verification of Debattista, Gerhard & Sevenster (2002)
Downloaded and read the primary arXiv LaTeX source (`mwgps.tex` from `arXiv:astro-ph/0203375`) and verified published bibliographic metadata via CrossRef (`MNRAS 334, 355–368`, `doi:10.1046/j.1365-8711.2002.05500.x`):
- In **Section 2.3 ("More complicated density distributions", item 3 *Growing amplitudes*, `mwgps.tex` lines 613–648)**, Debattista, Gerhard & Sevenster (2002) replace the stationary Milky Way density ansatz by $\mu(x,y,t) = \mu_0(\rho) + \mu_1(\rho,\psi-\Omega_p t)e^{\alpha t}$ (constant $\Omega_p, \alpha$, $\partial_t\mu_0 = 0$), writing the time derivative in **Eq. (12)** and propagating the exponential growth term $\alpha\mu_1$ through the 2D Sun-centered polar $(R,l)$ Tremaine–Weinberg continuity integration to obtain **Eq. (13)**:
  $$\Omega_p R_0 \mathcal{P} + \alpha \int_0^{\infty}\int_0^{2\pi} R\,g(R)\,\mu_1\,dl\,dR = \mathcal{K}, \qquad f(R) \equiv R\,\frac{\partial g}{\partial R}.$$
- As they note immediately below Eq. (13), this Milky Way expression contains both $f(R)$ and $g(R)$ and therefore requires heliocentric distance data to solve; lacking distances for their OH/IR stars, they estimated growth interference qualitatively via the order-of-magnitude ratio $|A_1/A_0| = |\alpha|/(2\Omega_p)$.

#### Exact Scope of Novelty (Strictly Beyond Debattista, Gerhard & Sevenster 2002)
We explicitly disclaim novelty for introducing an exponential growth/damping term into the Tremaine–Weinberg continuity equation. Across `SOLUTION.md`, `README.md`, `CHANGES.md`, and the proposed Issue `#11417` metadata below, novelty in Theorems 1–2 and Corollaries 1–2 is restricted strictly to what goes beyond Debattista, Gerhard & Sevenster (2002, Sec. 2.3, Eqs. 12–13):
1. **External-galaxy single-snapshot-computable 1D slit Volterra form of the growth integral (Theorem 1):** Using the zero-mean photometric azimuthal antiderivative $\mathcal{J}_\phi[\delta\Sigma] = \sum_{m\ge 1}\frac{1}{m}[A_{c,m}\sin(m\phi) - A_{s,m}\cos(m\phi)]$, the 2D half-plane growth integral $\pm\iint_{D_\pm(y)}\gamma(R)\delta\Sigma\,dx'\,dy'$ collapses into the 1D straight-slit integral $-\int_{-\infty}^\infty x\,\gamma(R)\mathcal{J}_\phi[\delta\Sigma](x,y)\,dx = -\int_{|y|}^\infty \gamma(R)\Delta_x\mathcal{J}_\phi[\delta\Sigma](R,y)\,R\,dR$, directly computable from a single external-galaxy photometric snapshot without requiring 3D heliocentric distances, and generalized simultaneously to radially varying $(\Omega_p(R), \gamma(R))$ and nonzero axisymmetric radial mass drift $W_{\rm drift}(y)$.
2. **Exact single-mode nonparametric gauge degeneracy & closed-form Abel inversion of $J_2(R)$ (Theorem 2a):** Proof that for any single $m$-mode (with $u_{R,\rm eff}=0$), every slit integral $W(y)$ depends on $(\Omega_p(R), \gamma(R))$ solely through $J_m(R)$ ($J_2 = \Omega_p\sin\psi + \frac{1}{2}\gamma\cos\psi$), leaving $(\Omega_p + f\cos\psi, \gamma - mf\sin\psi)$ in the exact nullspace for arbitrary $f(R)$ and proving that only $J_2(R)$ is nonparametrically recoverable via closed-form Abel inversion.
3. **Exact straight-bar collinearity & bias law vs. parametric wound-spiral identifiability (Theorem 2b):** Proof that for any straight $m$-fold bar ($\psi = -m\phi_b = \mathrm{const}$), $Q(y) = -\frac{\cot(m\phi_b)}{m}P(y)$ (even $m$; or $+\frac{\tan(m\phi_b)}{m}P(y)$ for odd $m$), making bar growth strictly unidentifiable from parallel external-galaxy TW slits even for constant $(\Omega_p, \gamma)$ and yielding a zero-residual classic TW line with exact biased slope $\Omega_p^{\rm TW} = \Omega_p - \frac{\gamma}{m}\cot(m\phi_b)$ (immune to $\gamma$ at $\phi_b=45^\circ$ for $m=2$, artificially elevated at $45^\circ < \phi_b < 90^\circ$), whereas wound spirals ($\psi'(R)\neq 0$) are uniquely identifiable without regularization under stated constant or low-order parametric models.
4. **Axisymmetric radial mass-drift parity, bias laws, $L^\infty$ sensitivity bounds, and 3-parameter PA/proportional-drift estimator (Corollary 2)**, plus **Corollary 1** correcting Du et al. (2026, Appendix C.4) and the independent kinematic/interference/chemodynamical **Theorems 3–6**.

#### Concrete Edits Made Across Deliverables
- **`SOLUTION.md`:**
  - Cited Debattista, Gerhard & Sevenster (2002, MNRAS 334, 355–368; `arXiv:astro-ph/0203375`, Sec. 2.3, Eqs. 12–13) explicitly in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources` (entry 1 of 16 primary papers), and `## Comparison with known results`.
  - Updated `## Claim` from `improvement of the published record` to `partial result` (matching Issue `#11417` and honest scope).
  - Narrowed all novelty statements in `## Result`, `## Which open part`, and `## Comparison with known results` to strictly what goes beyond Debattista, Gerhard & Sevenster (2002).
- **`README.md`:** Replaced completely with a concise, fully synchronized overview citing Debattista, Gerhard & Sevenster (2002) and free of all stale Round 1 claims.
- **`verify.py`:** Added Check **1d** directly verifying (i) Debattista, Gerhard & Sevenster (2002, Sec. 2.3, Eq. 13) in Sun-centered $(R_{\rm sun}, l)$ coordinates on exact continuity-satisfying growing bar and growing spiral models (`rel_err = 1.906e-11` and `5.158e-10`, with nontrivial growth-term fraction `|alpha*G/K| = 0.0521` and `0.5184`), and (ii) Theorem 1's 2D half-plane $\to$ 1D snapshot-computable slit growth-integral reduction for radially varying $\gamma(R)$ at $y_0 = -2.5, +1.0, +2.5, +5.0$ kpc (`rel_err = 1.825e-16`, `2.944e-15`, `0.000e+00`, `9.483e-16`).

#### Round-3 Adversarial Audit Refinements
An independent line-by-line mathematical and code audit identified and corrected the following subtle issues before final verification:
1. **Finite-pitch steady quadrature-deviation sign fix (Theorem 5, `verify.py` Check 6 & `SOLUTION.md`):** In the steady finite-pitch check for Fedorov et al. (2026) O–B stars at $|\nu|=0.6, \alpha=12.1^\circ$, the two `atan2` angles were previously added (`+`, yielding `37.6°`) rather than subtracted (`|atan2(2*Om*tan(a), w_D) - atan2(w_D*tan(a), B)|`), as confirmed directly from the exact complex Euler velocity ratio $\tilde u_R/\tilde u_\phi = (2\Omega\tan\alpha + i\omega_D)/(-\kappa^2/(2\Omega) + i\omega_D\tan\alpha)$. Corrected in `verify.py` and `SOLUTION.md` to the exact value **$\delta_{90} = 16.7^\circ$** (which vanishes identically at $|\nu|=1$, further strengthening the rejection of steady far-from-corotation QSS waves against the observed $\delta_{90} = 85^\circ$).
2. **Theorem 2b general-$m$ injectivity proof (`SOLUTION.md`):** Replaced the loose appeal to Titchmarsh's convolution theorem on unbounded rapidly decaying disks with **Mellin-transform uniqueness** ($K_m(t) = \pm\sqrt{1-t^2}\,U_{m-1}(t)$ has meromorphic Mellin transform $\mathcal{M}_m(s) \sim \pm m\sqrt{\pi/2}\,s^{-3/2}$ as $s\to+\infty$ with only finitely many isolated zeros in $\mathrm{Re}(s)>0$; Titchmarsh's theorem additionally applies on compactly supported disks $R \le R_{\max}$), and added the explicit odd-$m$ constant bar gauge shift $(-f\sin m\phi_b, +m f\cos m\phi_b)$.
3. **Corollary 2 disk-plane vs. sky-plane PA error distinction (`SOLUTION.md` & `verify.py` Check 3b):** Clarified that rigid $(x,y)$ rotation corresponds to a deprojected disk-plane slit-orientation error ($\beta_{\rm PA} = \sin\delta\mathrm{PA}$), while a sky-plane PA error $\delta\mathrm{PA}_{\rm sky}$ at inclination $i$ combines the $x'$ projection with an integration-by-parts $R$-deprojection cross-term to yield the identical template $S_{\rm PA}(y)$ with $\beta_{\rm PA} = \delta\mathrm{PA}_{\rm sky}/\cos i + O(\delta\mathrm{PA}_{\rm sky}^2)$ (verified numerically in `verify.py`).
4. **Hardened assertions & 1-ULP rounding bounds:** Added nontriviality assertion `|alpha*G/K| > 0.04` in Check 1d and shearing-pulse assertion on `res_shear` in Check 7 (`verify.py`); corrected 1-ULP bound roundings (`<= 2.94e-15` $\to$ `<= 2.95e-15` for `2.944e-15`, `README.md` $L^\infty$ bounds `4.435–4.441` / `7.801–9.360`, and `max` qualifiers in the Verification table); removed a container-internal path leak in `CHANGES.md` and supplied ready-to-paste compact Issue `#11417` replacement blocks strictly under GitHub's truncation limits (`### Result` `< 3,500` chars; `### Sources used` `< 3,000` chars).

---

## Summary of Revision Round 1 (`pc-intake:revision-1`) Changes Preserved

All three Round 1 fixes remain intact in `SOLUTION.md`, `README.md`, and `verify.py`:
1. **Nonparametric $(\Omega_p(R), \gamma(R))$ recovery withdrawn:** Proved single-mode gauge nullspace (`max|W_shift-W|/max|W| = 2.122e-15` for $m=2$, `4.436e-15` for $m=3$), half-rank deficiency of the 2-field quadrature operator ($\sigma_{N_r+1}/\sigma_1 = 8.848\times 10^{-17}$), regularizer-blindness under an $f=15\ \mathrm{km\,s^{-1}\,kpc^{-1}}$ gauge shift, closed-form Abel inversion of $J_2(R)$ alone (`RMS rel_err = 1.383e-03`), and restricted simultaneous $(\Omega_p, \gamma)$ recovery to stated finite-dimensional parametric families (unregularized OLS for $p=2,3,4$ with $\kappa_F = 1.07, 3.01, 3.61$).
2. **Axisymmetric radial mass drift $u_R(R)$ parity & bias corrected:** Generalized Theorem 1 with $W_{\rm drift}(y) = y\int \Sigma_0 u_{R,\rm eff}/R\,dx$, proved in Corollary 2 that both $W_{\rm drift,0}(y)$ and $\delta W_{\rm drift,1}(y)$ are strictly **odd in $y$** (same parity as $P, Q$ for even $m$), derived the Abel shift $\Delta J_2(R)$, advection shift, OLS biases for $u_R = -5\ \mathrm{km\,s^{-1}}$, $L^\infty$ sensitivity-kernel bounds, and 3-parameter PA/proportional-drift estimator ($\rho(S_{\rm PA}, S_{\rm drift}) = -0.991197$).
3. **Fedorov et al. (2026) Eq. 16 & Du et al. (2026) TNG50 overclaims withdrawn / labeled as conjecture:** Verified Fedorov et al. Eq. 16 contains only $F_1$ and assumed $A = 112.4\ (\mathrm{km\,s^{-1}})^2$ (scoped Theorem 5 to Eq. 11 warm-disk ill-conditioning and mutual incompatibility of steady LSK Eqs. 11 and 16 at fixed $A$, leaving the physical cause as an open conjecture); verified Du et al. analyze TNG50 galaxies (ID 477328 $m=3$-dominated, tidally disturbed ID 117254 $m=1$-dominated), decomposed FIRE-2 super-rotating pairs into 25/83 already super-corotating vs. 8/83 purely beating-induced, and labeled beating in non-tidal TNG50 spirals as an untested conjecture.

---

## Issue & Repository Metadata Updates

Auditing the live GitHub Issue `#11417` (`OpenRSI-Foundation/physics-commons/issues/11417`) and pinned repository (`TianyuCodings/physics-commons-solutions` at commit `b59bdc949818dd6220e33925561f7d1ec94caeb3`) revealed the following stale or truncated items that MUST be updated when posting the Revision Round 2 commit and commenting `/recheck`:

1. **Repository file replacement (`TianyuCodings/physics-commons-solutions`):**
   - Overwrite the **top-level** `PC-000088/README.md` with the revised `README.md` from this submission (in Round 1, only `PC-000088/submission/*` was updated while top-level `PC-000088/README.md` remained pre-revision).
   - Update `PC-000088/submission/SOLUTION.md`, `PC-000088/submission/verify.py`, and `PC-000088/submission/CHANGES.md`, and regenerate `PC-000088/verify_output.txt` from `python3 -I -W error submission/verify.py`.
   - Update the `### Materials` link in Issue `#11417` from commit `b59bdc949818dd6220e33925561f7d1ec94caeb3` to the new pinned commit SHA.

2. **Issue `#11417` Title (currently overstates novelty & omits parametric qualification):**
   - *Current live title:* `[PC-88] Solution: Tremaine-Weinberg with a growth term: a straight bar's growth is unidentifiable (Ω_TW = Ω_p - (γ/m)cot mφ_b), a wound spiral's is not`
   - *Recommended replacement title:*
     `[PC-88] Solution: External-galaxy growth-term TW Volterra form (beyond Debattista+2002): single-mode degeneracy, straight-bar bias (Ω_TW = Ω_p - (γ/m)cot mφ_b), and parametric spiral identifiability`

3. **Issue `#11417` `### Which open part does this address?` (ready-to-paste replacement):**

```markdown
PC-88 asks (A) which physical processes drive spiral arms in different galactic disks, and (B) what kinematic and chemical observables distinguish persistent single-$\Omega_p$ density waves from transient/dynamic arms or bar/companion-driven patterns.

**Already established prior to this submission (not claimed as novel):** Debattista, Gerhard & Sevenster (2002, MNRAS 334, 355–368; `arXiv:astro-ph/0203375`, Sec. 2.3, Eqs. 12–13) already carried an exponential growth/damping term $\mu_1 e^{\alpha t}$ through the 2D Milky Way Tremaine–Weinberg continuity equation ($\Omega_p R_0 \mathcal{P} + \alpha \iint R g(R)\mu_1\,dl\,dR = \mathcal{K}$).

**Advanced strictly beyond prior work here:** (1) External-galaxy snapshot-computable 1D slit Volterra form of the growth integral via $\mathcal{J}_\phi[\delta\Sigma]$ with radially varying $(\Omega_p(R), \gamma(R))$ and axisymmetric radial drift $W_{\rm drift}(y)$ (Theorem 1) plus correction of Du et al. (2026, App. C.4) (Corollary 1); (2) exact single-mode nonparametric gauge non-identifiability vs. Abel inversion of $J_2(R)$ (Theorem 2a); (3) exact straight-bar collinearity & bias $\Omega_p^{\rm TW} = \Omega_p - (\gamma/m)\cot(m\phi_b)$ vs. parametric wound-spiral identifiability (Theorem 2b); (4) odd-in-$y$ radial-drift parity, biases, $L^\infty$ bounds, and 3-parameter PA/drift estimator (Corollary 2); and (5) two-mode beating on FIRE-2/PHANGS, complex-$\nu$ finite-pitch kinematics & warm-disk $x_{\rm crit} = 1.545127$, and chemodynamical NGC 6754 / *Gaia* DR3 CBE diagnostics (Theorems 3–6). Still open: population census for (A), practical IFU application with mixed-$m$ patterns and general $u_R(R)$, TNG50 multi-snapshot mode decomposition, and the physical cause of Fedorov et al. (2026) RGB Eq. 16 vs. Eq. 11.
```

4. **Issue `#11417` `### Result` (currently TRUNCATED mid-word at 3,500 chars; ready-to-paste compact replacement strictly `< 3,500` chars):**

```markdown
Building on Debattista, Gerhard & Sevenster (2002, Sec. 2.3, Eqs. 12–13; `arXiv:astro-ph/0203375`), who already carried an exponential growth term $\mu_1 e^{\alpha t}$ through the 2D Milky Way TW equation (requiring distances $R$), six theorems, two corollaries, and tests on FIRE-2, PHANGS-ALMA, *Gaia* DR3, and NGC 6754 establish what goes strictly beyond prior work (`submission/SOLUTION.md`, `submission/verify.py`):

1. **External-Galaxy Growth TW Volterra Form, Degeneracy, Bar Bias & Drift (Thms. 1–2, Cors. 1–2):**
   - *Thm. 1 & Cor. 1:* Writing $\delta\Sigma=\partial_\phi\mathcal{J}_\phi$ collapses the 2D half-plane growth integral into the 1D slit form $W(y)=\int_{|y|}^\infty[\Omega_p\Delta_x\Sigma-\gamma\Delta_x\mathcal{J}_\phi]R\,dR+W_{\rm drift}(y)$, $W_{\rm drift}=y\int\Sigma_0 u_{R,\rm eff}\,dx/R$ (2D-to-1D err $\le 2.95\times 10^{-15}$; DGS Eq. 13 err $\le 5.16\times 10^{-10}$). Setting $\gamma=u_{R,\rm eff}=0$ proves Meidt+08 Eq. 1 exact and fixes an extraneous $1/\sqrt{r^2-y^2}$ factor in Du+26 App. C.4 (19–62% mock-disk error).
   - *Thm. 2a (Degeneracy):* For one $m$-mode ($u_{R,\rm eff}=0$), $W(y)$ depends on $(\Omega_p,\gamma)$ only via $J_m(R)$ ($J_2=\Omega_p\sin\psi+\frac{1}{2}\gamma\cos\psi$); shifting by $(f\cos\psi,-mf\sin\psi)$ (even $m$) leaves all slits invariant ($2.1\times 10^{-15}$). Nonparametric $(\Omega_p,\gamma)$ cannot both be recovered (rank $\le N_r$, $\sigma_{N_r+1}/\sigma_1=8.85\times 10^{-17}$); only $J_2(R)$ is recoverable (Abel err $1.38\times 10^{-3}$).
   - *Thm. 2b (Bar vs. spirals):* For a straight $m$-bar ($\psi=-m\phi_b$), $Q=-\frac{\cot(m\phi_b)}{m}P$ (even $m$), making growth unidentifiable even for constant $(\Omega_p,\gamma)$ with bias $\Omega_p^{\rm TW}=\Omega_p-(\gamma/m)\cot(m\phi_b)$. Wound spirals ($\psi'\neq 0$) allow unregularized recovery of low-order parametric models ($\kappa_F=1.07,3.01,3.61$ for $p=2,3,4$ at $m=2,\alpha=20^\circ$).
   - *Cor. 2 (Drift & PA):* Axisymmetric $u_R(R)$ adds $u_R y/R$ to $v_y$, injecting odd-in-$y$ flux (same parity as $P,Q$, even $m$) biasing both $\Omega_p,\gamma$. A 3p fit ($S_{\rm PA}$) cuts PA scatter 2.1–13.2× ($u_R=0$) and absorbs $u_R\propto V_c$; general $u_R(R)$ obeys $L^\infty$ bounds ($|\Delta\Omega_p|\le 4.435$–$4.441\,u_{\max}$, $|\Delta\gamma|\le 7.801$–$9.360\,u_{\max}$).
2. **Beating (Thm. 3):** Duty cycles on 68 FIRE-2 $m=2$ episodes (Quinn+26; 83 pairs: $T_{\rm beat}=245$ Myr, 33/83 with $\Omega_p^{\rm eff}>\Omega_c$ [25 already super-corotating + 8 beating-only], 32/83 retrograde) & PHANGS model (Querejeta+25). *Conjecture:* FIRE-2 $m=2$ pairs do not establish beating in TNG50 (Du+26).
3. **Complex-$\nu$ Kinematics (Thms. 4–5):** $|Z_1|^2-|Z_3|^2$ proves corotation/Lindblad $p_{31}$ invariance & corotation $\Delta\psi_{13}$ split (Kostiuk+26). LSK $F_2$ crosses zero for $x>x_{\rm crit}=1.545127$, reproducing Fedorov+26 RGB Eq. 11 ($\Omega_p^\mp=24.41/25.63$, Table 4) & incompatibility with Eq. 16 at $A=112.4$ (*caveat:* Eq. 16 uses only $F_1,A$; cause open); O–B fit gives $\tau_e=75.6$ Myr (43.1–151.4; steady $\delta_{90}=16.7^\circ$ at $|\nu|=0.6$).
4. **Chemodynamics (Thm. 6):** NGC 6754 gives $\tau_{\rm eff}=55.0$ Myr (31.4–122.2), $|\Omega-\Omega_p|\le 3.76$ vs. 9.88 km s$^{-1}$ kpc$^{-1}$; CBE $\Pi_{\rm blur}\propto k_R^{-3}$ unifies stellar [Fe/H] ($|\Delta\phi|=1.8^\circ$–$2.5^\circ$) with gas dipoles, predicting $-13.0^\circ$ to $-14.8^\circ$ for 0–3 Gyr stars.
```

5. **Issue `#11417` `### Claim`:**
   - Keep `partial result` (now matching `SOLUTION.md` and `README.md`).

6. **Issue `#11417` `### Sources used` (currently TRUNCATED at 3,000 chars and stale; ready-to-paste compact replacement strictly `< 3,000` chars, removing the stale correction note):**

```markdown
All 16 primary papers verified from arXiv e-prints & CrossRef (full titles in `submission/SOLUTION.md`):
1. Debattista, Gerhard & Sevenster (2002), MNRAS 334, 355–368 — https://arxiv.org/abs/astro-ph/0203375 (`doi:10.1046/j.1365-8711.2002.05500.x`)
2. Dobbs & Baba (2014), PASA 31, e035 — https://arxiv.org/abs/1407.5062 (`doi:10.1017/pasa.2014.31`)
3. Sánchez-Menguiano, Sánchez, Kawata, Chemin, Pérez, Ruiz-Lara, et al. (2016), ApJL 830, L40 — https://arxiv.org/abs/1610.00440 (`doi:10.3847/2041-8205/830/2/L40`)
4. Sellwood & Masters (2022), ARA&A 60, 73–120 — https://arxiv.org/abs/2110.05615 (`doi:10.1146/annurev-astro-052920-104505`)
5. Quinn, Loebman, Daniel, Beraldo e Silva, Wetzel, Debattista, et al. (2026), ApJ 997, 363 — https://arxiv.org/abs/2507.22793
6. Meidt, Rand, Merrifield, Shetty & Vogel (2008), ApJ 688, 224–236 — https://arxiv.org/abs/0807.1902 (`doi:10.1086/591516`)
7. Sellwood & Carlberg (2022), MNRAS 517, 2610–2621 — https://arxiv.org/abs/2209.14256 (`doi:10.1093/mnras/stac2817`)
8. Dehnen, Semczuk & Schönrich (2023), MNRAS 518, 2712–2718 — https://arxiv.org/abs/2211.00674 (`doi:10.1093/mnras/stac3184`)
9. Pfenniger, Saha & Wu (2023), A&A 673, A36 — https://arxiv.org/abs/2302.02682 (`doi:10.1051/0004-6361/202245463`)
10. Borodina, Williams, Sormani, Meidt & Schinnerer (2023), MNRAS 524, 3437–3445 — https://arxiv.org/abs/2306.17780 (`doi:10.1093/mnras/stad2068`)
11. Debattista, Khachaturyants, Amarante, Carr, Beraldo e Silva & Laporte (2025), MNRAS 537, 1620–1645 — https://arxiv.org/abs/2402.08356
12. Querejeta, Meidt, Cao, Colombo, Emsellem, García-Burillo, et al. (2025), A&A — https://arxiv.org/abs/2509.01668
13. Jurado, Hawkins, Hunt, Hackshaw, Filion, Frankel, et al. (2026) — https://arxiv.org/abs/2601.02494
14. Du, Wang, Ge & Guo (2026), RAA — https://arxiv.org/abs/2603.05287 (`doi:10.1088/1674-4527/ae4e92`)
15. Kostiuk, Zozulia, Marchuk, Gusev, Chugunov & Smirnova (2026), MNRAS — https://arxiv.org/abs/2610.38633 (`doi:10.1093/mnras/stag2064`)
16. Fedorov, Akhmetov, Dmytrenko, Velichko, Odynets, Zheleznyak, et al. (2026) — https://arxiv.org/abs/2611.20973
17. Physics Commons Issue `#11417` — https://github.com/OpenRSI-Foundation/physics-commons/issues/11417
```

7. **Issue `#11417` `### Notes` (ready-to-paste replacement removing superseded pre-Round-1 caveats):**

```markdown
**Active open caveats & verification notes:**
1. *Practical IFU usability (`verify.py` Check 3):* Under the full Borodina et al. (2023) error budget (5% flux, 10 km/s velocity, $\delta\mathrm{PA}=1^\circ$), the 3-parameter PA/proportional-drift estimator still yields $\gamma = 3.38 \pm 7.92\ \mathrm{km\,s^{-1}\,kpc^{-1}}$ for true $\gamma=5$, and arbitrary radially varying axisymmetric drift $u_R(R)$ not proportional to $V_c(R)$ remains bounded by $L^\infty$ sensitivity kernels unless modeled or independently bounded.
2. *Corollary 1 (Du et al. 2026, App. C.4):* The 19–62% discrepancy is computed on our own mock disk (not a figure reported by Du et al.); Meidt et al. (2008, Eq. 1) has an $r\,dr$ kernel while Du et al. (`arXiv:2603.05287v3`, `eq:radial_tw_original`) write $r/\sqrt{r^2-y^2}\,dr$.
3. *Open conjectures:* Neither the FIRE-2 $m=2$ mode-pair statistics (Theorem 3) nor the warm-disk $F_2=0$ pole (Theorem 5, since Fedorov et al. Eq. 16 depends only on $F_1$ and assumed $A=112.4$) establishes the physical origin of TNG50 super-rotating spirals or Fedorov et al.'s RGB Eq. 16 vs. Eq. 11 difference.
4. *Applied parameter dependence:* Numerical outputs (FIRE-2 pair counts, NGC 6754 $\tau_{\rm eff}$, Milky Way $\Pi_{\rm blur}$) depend on explicitly stated overlap cuts and fiducial inputs.
5. *Reproduction:* `submission/verify.py` (stdlib, `numpy`, `scipy` only; no network) reproduces all reported numbers (`python3 -I -W error submission/verify.py`, exit `0`, zero warnings). Full derivation in `submission/SOLUTION.md`.
```
