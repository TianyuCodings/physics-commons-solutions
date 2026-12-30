# Changes Addressing Reviewer Requests on Issue #11466 (PC-000055)

This document records all changes made in **Revision Round 2** (in direct response to the 2026-12-29 review on Issue `#11466`), along with additional mathematical/numerical/literature audit refinements and the preserved provenance from **Revision Round 1** (2026-12-28 review).

---

## Revision Round 2 (Addressing 2026-12-29 Reviewer Comment on Issue `#11466`)

### Round-2 Reviewer Request 1: Sync Issue `#11466` Sections to Revised `SOLUTION.md`

> *1. Please update the issue's 'Which open part does this address?' and 'Comparison with Best Published 2024–2026 Results' sections to match your revised SOLUTION.md, because they still state the superseded 4.0–31.6 sigma exclusions, 'model-independent quantitative bounds', the old 0.519–0.657% floors, amplification by 1/f_p under unpolarised or thermal dilution, and the earlier steady-disc-only comparison with Chatterjee and Bhattacharya.*

#### Stale Items Audited on Live Issue `#11466` (as of commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`)
Inspection of the live GitHub Issue `#11466` body confirmed that the Round-1 update replaced only `### Result` and `### Materials`, leaving the following Round-0 text intact (and truncated mid-sentence):
1. **`### Which open part does this address?`** still stated:
   - `"via dilution by a steady polarized outer disc (Chatterjee & Bhattacharya 2026)"` (steady-disc-only framing);
   - `"thermal/unpolarized outer-disc dilution actually worsens the discrepancy by 1/f_p"` (unqualified $1/f_p$ claim on combined modulation);
   - `"4.0\sigma--31.6\sigma at i = 38^\circ--48^\circ"` (superseded exclusions from the removed `compton_slab_tau1` and `chandra_ld` laws);
   - truncated mid-word at `"and hits a ma"`.
2. **`### Earlier submissions this builds on`** still stated `"None"` with the Round-0 search note, rather than noting Issue `#11466`'s revision history.
3. **`### Comparison with Best Published 2024–2026 Results`** still stated:
   - under Ingram et al. (2015): `"unpolarized or thermal Chandrasekhar outer-disc dilution p_s <= 0 *increases* polarization modulation by 1/f_p rather than reducing it"`;
   - under Zhao et al. (2024): `"model-independent quantitative bounds"`, `"A_{pol,tot,5} >= 0.519%--0.657%"`, and `"4.0\sigma--31.6\sigma exclusion for p_s <= 0 at i = 38^\circ--48^\circ"`;
   - under Chatterjee & Bhattacharya (2026): `"proposed via GRMC simulations that a steady, bright polarized outer disc dilutes polarization modulation..."`, truncated mid-sentence at `"regardless of its "`.
4. **`### Sources used`** still contained the Round-0 24-entry list (truncated mid-line at `#14`) rather than the audited 14-entry list in `submission/SOLUTION.md`.

#### How Addressed (Concise, Truncation-Free Drop-In Issue Body Replacements)
Both `## Which open part` and `## Comparison with known results` in [`SOLUTION.md`](SOLUTION.md) have been audited so they contain zero stale Round-0 phrasing. Because live GitHub Issue `#11466` previously truncated `Which open part` at 1,500 chars, `Earlier submissions / Comparison` at 2,500 chars, and `Result` at 3,500 chars, we also supply exact concise, non-truncated drop-in blocks verified under both LF and CRLF line endings:

- **Concise drop-in for Issue `#11466` `### Which open part does this address?` (1,464 chars LF / 1,467 CRLF $\le 1{,}500$):**

```markdown
PC-55 asks whether frame-dragging precession of a tilted inner flow drives Type-C QPOs or other dynamics set the modulation. We derive exact analytical and conditional nonlinear bounds testing axisymmetric rigid precession against IXPE's null modulation in Swift J1727.8–1613 (Zhao+24) and jet-inclination scaling (Vincentelli+26), separating stationary dilution, coronal depolarization, misaligned-disc reflection (Chatterjee & Bhattacharya 26), and intrinsic feedback (Mastichiadis 26):
1. **Dilution-invariance (Thms 1, 2a):** No stationary background preserves (a_I, P_bar) while reducing A_pol below B_GR*P_bar*a_I (or P_bar*a_I on x>=0 iff B<=0; nonlinear A_PD,5=0.7110% at p_0=0). Unpolarized/thermal dilution (p_{s,||}<=0) amplifies A_PA by >=1/f_p and increases A_pol by strictly <1/f_p when B<=0.
2. **Conditional Swift J1727 bounds (Thms 2b, 3):** Across 6 literature/GR ray-traced laws at i=38–48 deg (p_s<=0), Newtonian slabs are excluded at 5.85–23.3 sigma, raw I_ST85 and GR Compton flows are flux-infeasible for beta<=20 deg, full-domain Parseval floors give A_pol,tot,5 in [0.552%, 0.815%], and +1 sigma PA at 48 deg needs |s_I|>=5.63.
3. **Three surviving channels (Thms 4a, 4b):** (i) intrinsic modulation (eta_int>=45–89%); (ii) in-phase fixed-PA reflection (|psi_r|<=25–33 deg, alpha_r>=9.7–12.5%); or (iii) phase-dependent misaligned-disc reflection (A_pflux,r,5>=0.24–0.41%; A_Ur,5/I_bar>=0.89–1.66%), plus warping, |s_I|>=5.6, or i>=70 deg.
```

- **Concise drop-in for Issue `#11466` `### Earlier submissions this builds on` + `### Comparison with Best Published 2024–2026 Results` (2,383 chars LF / 2,389 CRLF $\le 2{,}500$):**

```markdown
None (GitHub search confirms Issue #11466 is the sole PC-55 submission; revised in Rounds 1-2).

### Comparison with Best Published 2024-2026 Results
- **Ingram et al. (2015, 1505.00015):** Simulated Kerr ray-traced ST85 hot-flow precession and noted dilution by steady disc emission. *New:* Thm 1 proves f_p and beta cancel identically at fixed (a_I, P_bar), giving A_pol >= B_GR*P_bar*a_I (A_pol >= P_bar*a_I on x>=0 iff B<=0), with p_{s,||}<=0 amplifying A_PA by >=1/f_p and increasing A_pol by strictly <1/f_p (B<=0). Schwarzschild ray-tracing reproduces ~2.5% rms at 48 deg, beta=10 deg and shows raw I_ST85 and GR ST85 are flux-infeasible for Swift J1727 at beta<=20 deg.
- **Zhao et al. (2024, 2401.08970):** Found null IXPE modulation in Swift J1727 (A_PD=0.2+/-0.2%, A_PA=1.4+1.6/-1.0 deg at sigma_I=12.3%, P_bar=4.28%). *New:* Conditional bounds with 5-bin sinc(1/5)=0.9355, nonlinear p_0=0 floor A_PD,5=0.7110%, six literature/GR laws (5.85-23.3 sigma for Newtonian slabs at 38-48 deg, p_s<=0; flux-infeasibility for raw/GR Compton flows at beta<=20 deg), full-domain Parseval floors A_pol,tot,5 in [0.552%, 0.815%], and parametric threshold |s_I|>=5.63 at 48 deg.
- **Chatterjee & Bhattacharya (2026, 2610.26769, 2610.28938):** GRMC Paper II attributes suppression to 3 mechanisms: (1) coronal Compton depolarization (A: 11.0->6.9->2.3%), (2) phase-dependent reflection off a misaligned outer disc (Comp. B, halving inner-disc DOP mod 1.01->0.55%), and (3) steady outer-disc dilution (Comp. C, broadband composite 0.093% DOP, 0.3 deg AOP around -47.5 deg). *New:* Thms 1, 2a, 4b prove steady dilution (C) cannot evade B_GR*P_bar*a_I and depolarization alone stops at A_PD,5=0.7110%; thus phase-dependent reflection (B) is essential, requiring 2-8 keV A_pflux,r,5 >= 0.240-0.407% (and A_Ur,5/I_bar >= 0.888-1.658% for Newtonian slabs if p_0=P_bar).
- **Vincentelli et al. (2026, 2605.27510) & Mastichiadis (2026, 2604.22643):** V26 overlaid VPI13 curves (beta=5-20 deg) on jet-inclination rms scaling; M26 modeled non-precessing radiative-feedback QPOs. *New:* Both GR Compton flows and raw I_ST85 are flux-infeasible in Swift J1727 at 38-48 deg, beta<=20 deg (while ing15_muI_newt at 48 deg, beta=10 deg needs f_p=0.969, p_s,req=137%>100%); Thm 4a gives intrinsic floor eta_int>=45.3-88.8%, and conditional IGR J17091-3624 (Ewing+25, 2503.22665) floors A_pol>=0.70-6.97%.
```

- **Concise drop-in for Issue `#11466` `### Result` (3,485 chars LF / 3,489 CRLF $\le 3{,}500$):**

```markdown
Four analytical and nonlinear-numerical theorems govern joint flux and linear-polarization modulation of a rigidly precessing axisymmetric flow/corona superposed with a stationary background, fixed-PA co-modulated component, or phase-dependent reflector, applied conditionally across six literature and exact Schwarzschild ray-traced laws to Swift J1727.8-1613 (Zhao et al. 2024) and IGR J17091-3624 (Ewing et al. 2025):
1. **Theorem 1 (Stokes Flux-Polarization-Dilution Trade-Off):** With x=p_p(mu_0)/P_bar, c=1-kappa/s_I, c_a=2*alpha'/s_I, d=2/(s_I*sin^2 i), A=c^2+c_a^2+d^2, B=c*cos(2*chi_t)+c_a*sin(2*chi_t), both f_p and beta cancel identically at leading order: A_pol^2/(P_bar*a_I)^2 = A*x^2 - 2*B*x + 1 >= B_GR^2 = d^2/A. Over x>=0, the exact minimum is sqrt(1-[max(0,B)]^2/A), so A_pol >= P_bar*a_I holds for all x>=0 iff B<=0 (e.g. kappa>=s_I>0, cos(2*chi_t)>=0, and alpha'=0 or chi_t=0; counterexample s_I=kappa=1.5, alpha'=1, i=48 deg, 2*chi_t=45 deg, x=0.124 gives 0.9398<1). For p_{s,||}<=0 (x>=1/f_p>=1), A_PA(x)=|x|*A_PA(1) is amplified by >=1/f_p, whereas A_pol(x)/A_pol(1) is strictly amplified yet strictly <1/f_p whenever B<=0 and x>1 (counterexample f_p=0.25 gives 3.7068<4 while A_PA ratio is 4.0000).
2. **Theorem 2 (Nonlinear All-Orders & Conditional Finite-beta Closure):** At p_p=0 with constant (Q_s,U_s), exact all-orders dilution gives A_PD,1=(2*P_bar/a_I)((1-a_I^2)^{-1/2}-1) > P_bar*a_I (Swift J1727 5-bin A_PD,5=0.7110% vs linear 0.6965%). Across six laws (`ing15_I_raw`, `ing15_muI_newt`, Schwarzschild ray-traced `ing15_ST85_GR` & `vpi13_Compton_GR`, `lambert_newt`, exact Chandrasekhar `chandra_exact`) over beta in [2,82] deg at i in {38,48,60} deg: raw `ing15_I_raw` has s_I<0 at 38-48 deg and is flux-infeasible for all beta at 48 deg (max rms 11.31%<12.30%); across the 5 flux-feasible laws, non-wrapping min A_pol,5 is 0.588-1.506% and full-domain all-harmonics Parseval floors are A_pol,tot,5 in [0.552%, 0.815%] (cont. [0.640%, 1.169%]) vs observed ~0.454%.
3. **Theorem 3 (Conditional Swift J1727 Constraints & Vincentelli+26):** At i=48 deg, alpha'=0, p_s<=0, A_PA,5 >= 16.88 deg/|s_I|, so matching +1 sigma PA (3.0 deg) needs |s_I|>=5.63 (vs <=2.30 for standard laws). At i=38-48 deg, p_s<=0, Newtonian slabs are excluded at 5.85-23.3 sigma (`chandra_exact`, `lambert_newt`, `ing15_muI_newt`), while raw `ing15_I_raw` and both GR Compton flows are strictly flux-infeasible for beta in {10,15,20} deg (at 48 deg, beta=10 deg, `ing15_muI_newt` needs f_p=0.969, making p_0=0 impossible with p_s,req=137%>100%). Tension drops <1.1 sigma at i=74 deg for 4 models.
4. **Theorems 4a & 4b (Three-Channel Classification & IGR J17091):** For constant-PD, fixed-PA co-modulated components (Thm 4a), free p_0 gives A_pol >= B_algn*P_bar*a_I*max(|sin psi_m|, 1-|y_m|), while p_0>=0, c<=0 gives |sin psi_m| unconditionally and (1-y_m) for p_m>=P_bar or 0<=alpha_m<=1: fixed-PA reflection (p_r=20%) needs |psi_r|<=24.55-33.16 deg, alpha_r>=9.69-12.51%, or intrinsic fraction eta_int>=80.9-88.8% (p_0>=P_bar; 59.1-76.0% at +1 sigma PA; 45.3-58.4% free background). Dropping fixed-PA (Thm 4b), phase-dependent misaligned-disc reflection can cancel A_pol identically but needs 2-8 keV A_pflux,r,5>=0.240-0.387% (>=0.407% at p_0=0) and A_Ur,5/I_bar>=0.888-1.658% (Newtonian slabs, p_0=P_bar). For IGR J17091-3624 (i=60-70 deg, sigma_I=10-15%), conditional rigid precession predicts A_pol>=0.81-6.97% (p_s<=0) and >=0.70-1.93% (arbitrary stationary background).
```

---

### Round-2 Reviewer Request 2: Replace Stale `PC-000055/README.md` and Link New Commit

> *2. Please also replace PC-000055/README.md in the linked folder, which is still the previous write-up with the mislabelled angular law and the old exclusions, with the revised text or a short pointer to submission/SOLUTION.md, and link the new commit.*

#### How Addressed
- Verified that `PC-000055/README.md` at commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` was still the entire Round-0 write-up containing the removed `compton_slab_tau1` ($\mu(1 - e^{-1/\mu})$) law, `chandra_ld` proxy, missing $\alpha' = 0$ hypothesis, old $1/f_p$ claim on $A_{\text{pol}}$, old $4.0\sigma\text{--}31.6\sigma$ exclusions, old $0.519\%\text{--}0.657\%$ floors, old $158.8\%$ $\beta = 15^\circ$ figure, and old steady-disc-only Chatterjee & Bhattacharya comparison.
- Authored a clean, concise replacement [`README.md`](README.md) (to be published at `PC-000055/README.md` in the new repository commit) that points directly to `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md` and summarizes **only** the revised conditional theorems and verified numbers, with zero stale Round-0 text.
- **Publisher action when posting `/recheck`:** Copy `README.md` to `PC-000055/README.md` alongside the updated `submission/` files (`SOLUTION.md`, `verify.py`, `CHANGES.md`), update Issue `#11466`'s `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Comparison with Best Published 2024–2026 Results`, `### Result`, `### Sources used`, and `### Materials` with the new pinned commit URL, and post `/recheck`.

---

### Additional Audit Refinements Caught in Revision Round 2

A complete line-by-line mathematical, computational, and primary-literature audit of the Round-1 submission (`SOLUTION.md`, `verify.py`, and all 13 opened arXiv `.tex` sources) caught and fixed four subtle precision issues:

1. **Exact domain of Theorem 4a's $1 - y_m$ flux-fraction floor (`SOLUTION.md` Result & Derivation Sec. 4; `verify.py [2]`):**
   - Round 1 stated $A_{\text{pol}} \ge \mathcal{B}_+\,\overline{P}\,a_I\max(|\sin\psi_m|, 1 - y_m)$ with $\mathcal{B}_+ = \mathcal{B}_{\text{algn}}$ for $p_0 \in \mathbb{R}$ and $\mathcal{B}_+ = 1$ for *all* $\alpha_m \ge 0$ and $p_m \in \mathbb{R}$ when $c \le 0, p_0 \ge 0$.
   - Audit caught two edge-case violations: (i) when $y_m < 0$ ($p_m < 0$), $\sqrt{1 - 2y_m\cos\psi_m + y_m^2} \ge 1 - |y_m|$ rather than $1 - y_m$; (ii) when $c \le 0, p_0 \ge 0$ and $0 \le p_m < \overline{P}$ with $\alpha_m > 1$ (e.g., $p_m = 0, \alpha_m = 2, \psi_m = 0, c = -2, d = 2 \implies A_{\text{pol}} = \mathcal{B}_{\text{algn}} = 0.7071 < 1 = 1 - y_m$ at $p_0 = 0.25 > 0$).
   - **Fix:** Theorem 4a now states the exact, universally valid bounds:
     - Free $p_0 \in \mathbb{R}$: $A_{\text{pol}} \ge \mathcal{B}_{\text{algn}}\,\overline{P}\,a_I\max(|\sin\psi_m|,\; 1 - |y_m|)$ for all $\alpha_m \ge 0, p_m \in \mathbb{R}$.
     - Physical sign $p_0 \ge 0$ with $c \le 0, \tilde{\chi} = 0$: the phase-lag floor $A_{\text{pol}} \ge \overline{P}\,a_I\,|\sin\psi_m|$ holds unconditionally for **all** $\alpha_m \ge 0, p_m \in \mathbb{R}$, while the flux-fraction floor $A_{\text{pol}} \ge \overline{P}\,a_I(1 - y_m)$ holds rigorously whenever $p_m \ge \overline{P}$ (all $\alpha_m \ge 0$, covering co-modulated aligned reflection $p_r = 20\% > \overline{P}$ and constant-PD intrinsic modulation $p_m = \overline{P}$) or more generally whenever $p_m \ge 0$ and $0 \le \alpha_m \le 1$. Verified over 100,000 random trials in `verify.py [2]`. (All Swift J1727.8–1613 numbers are unaffected because $p_r = 20\% > \overline{P} = 4.28\%$ and $p_m = \overline{P}$ both satisfy $p_m \ge \overline{P}$.)
2. **Theorem 1 saturation & $B > \frac{1}{2}(1 + 1/x)$ precision (`SOLUTION.md` Result & Derivation Sec. 3):** Clarified that the unconstrained $\mathcal{B}_{\text{GR}}$ minimum over $(x, \tilde{\chi}) \in \mathbb{R} \times [0, \pi)$ is achieved at both $(x_*, \tilde{\chi}_*)$ and its sign–PA gauge partner $(-x_*, \tilde{\chi}_* + \pi/2 \bmod \pi)$ (and at $x_* = 0$ for arbitrary $\tilde{\chi}$ when $c = c_\alpha = 0$), and explicitly noted that $A_{\text{pol}}(x)/A_{\text{pol}}(1) > x$ when $B > \frac{1}{2}(1 + 1/x)$.
3. **Self-consistent Case B table in `verify.py [5]`:** Separated `x_c2` (minimizing $\Delta\chi^2$, aligned with `APD5%`, `APA5deg`, `chi2`, `2dof sig` on each row) from `min Apol5%` (minimized separately over $x \ge 1 - q_{s,\max}$), resolving the minor row-level mismatch on the two $s_I < 0, q_{s,\max} = 1$ rows (`ing15_I_raw` and `vpi13_Compton_GR`, where $x_{\chi^2} = 0.024, 0.059$ vs. $x_{A_{\text{pol}}} = 0.018, 0.051$, corresponding to $q_s \ge 94\%\text{--}98\%$).
4. **Primary-literature verification across all 13 arXiv `.tex` sources (`SOLUTION.md` Sources & Comparison):**
   - Corrected exact arXiv titles for Chatterjee & Bhattacharya (2026) Papers I & II (`2610.26769`, `2610.28938`) and Ewing et al. (2025) (`2503.22665`).
   - Refined Chatterjee & Bhattacharya (2026) Paper II's AOP description directly from Secs. 4.1–4.3: $\text{AOP} \approx \pm 90^\circ$ perpendicular to the spin axis in inclination scans, and $\text{AOP} \approx -47.5^\circ$ (amplitude $0.3^\circ$) with $\text{DOP} \approx 2.80\%$ ($A = 0.0926 \pm 0.009\%$) in the $10^{-2}\text{--}10^3\text{ keV}$ composite precession scan at $i = 60^\circ$ (Fig. 12).
   - Refined Vincentelli et al. (2026, `arXiv:2605.27510`) phrasing directly from Sec. 4 / Fig. 5: overlaid VPI13 precessing-slab curves for $\beta \in \{5^\circ, 10^\circ, 15^\circ, 20^\circ\}$, finding overall agreement for $\beta \lesssim 20^\circ$ with 5 of 10 systems above $\beta = 10^\circ$ (and Swift J1727.8–1613 listed with $i_{\text{jet}} < 67^\circ$ in Table 1).
   - Removed local sandbox path references from `## Sources` and `## Verification`.

---

## Revision Round 1 Provenance (2026-12-28 Review — All 3 Substantive Points Preserved)

1. **Round-1 Request 1 (Two corrections to Theorem 1):** Added the exact $x \ge 0$ minimum $\sqrt{1 - [\max(0, B)]^2/A}$, proving $A_{\text{pol}} \ge \overline{P}\,a_I$ on $x \ge 0$ iff $B \le 0$ (requiring e.g. $\alpha' = 0$ or $\tilde{\chi} = 0$ when $\kappa \ge s_I > 0, \cos 2\tilde{\chi} \ge 0$), and separated $A_{\text{PA}}(x) = |x|\,A_{\text{PA}}(1)$ ($\ge 1/f_p$ amplification) from $A_{\text{pol}}(x)/A_{\text{pol}}(1) < x$ for $B \le 0, x > 1$. Both counterexamples explicitly verified in `verify.py [3]` ($0.939757 < 1$ vs. $1.043851 \ge 1$; $3.706820 < 4$ while $A_{\text{PA}}(4)/A_{\text{PA}}(1) = 4.000000$).
2. **Round-1 Request 2 (Conditional Swift J1727.8–1613 bounds & literature / ray-traced laws):** Removed the mislabeled VPI13 Eq. 9 optical-synchrotron law (`compton_slab_tau1`) and `chandra_ld` proxy; implemented an exact Schwarzschild geodesic ray-tracing + parallel-transported Stokes solver (lensing Jacobian verified to $8.444 \times 10^{-8}$) and Chandrasekhar $H_l, H_r$ solver across six models (`ing15_I_raw`, `ing15_muI_newt`, `ing15_ST85_GR`, `vpi13_Compton_GR`, `lambert_newt`, `chandra_exact`); made all Swift J1727.8–1613 exclusions explicitly conditional with parametric threshold $|s_I| \ge 5.63$ at $i = 48^\circ$ for $p_s \le 0$.
3. **Round-1 Request 3 (Narrowed Theorem 4, new Theorem 4b, and accurate Chatterjee & Bhattacharya 2026 comparison):** Explicitly restricted Theorem 4a to constant-PD, fixed-PA co-modulated components; added Theorem 4b for arbitrary phase-dependent reflected Stokes parameters (proving exact cancellation is achievable and deriving exact 2–8 keV polarized-flux and cross-Stokes budgets); expanded the conclusion to three surviving channels; and credited all three suppression mechanisms of Chatterjee & Bhattacharya (2026) Paper II.

### Summary Table: Original (`Round 0`) vs. Revised (`Rounds 1–2`) Numbers (Swift J1727.8–1613, $i = 48^\circ$ unless noted)

| Quantity | Round 0 (Superseded) | Revised (Rounds 1–2) |
|---|---|---|
| `compton_slab_tau1` ($\mu(1 - e^{-1/\mu})$) | $31.6\sigma, 14.4\sigma$ ($38^\circ, 48^\circ$); $\beta=15^\circ$: $p_{s,\text{req}} = 158.8\%$ | **Removed** (identified as VPI13 Eq. 9 optical synchrotron law) |
| `ing15_I_raw` (Ingram et al. 2015 Sec. 3.1 $I_{\text{ST85}}$) | *Not computed* | $s_I(38^\circ, 48^\circ) = -0.433, -0.143$; **flux-infeasible for all $\beta \in [2^\circ, 82^\circ]$ at $48^\circ$** (max $11.31\% < 12.30\%$) |
| `ing15_muI_newt` ($\mu\,I_{\text{ST85}}(\mu)$) | *Not computed* | $p_s \le 0$: $23.3\sigma\text{--}8.14\sigma$ ($38^\circ\text{--}48^\circ$); at $48^\circ, \beta = 10^\circ$: $f_p = 0.969$, $p_{s,\text{req}} = 137.0\% > 100\%$, $A_{\text{PA},5}(p_s=0) = 12.73^\circ$ |
| `ing15_ST85_GR` (Schwarzschild ST85, $6\text{--}20\,R_g$) | *Not computed* | **Flux-infeasible for all $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ at $38^\circ\text{--}48^\circ$**; all-$\beta$ $A_{\text{pol,tot},5} \ge 0.612\%$ at $48^\circ$ |
| `vpi13_Compton_GR` (Schwarzschild VPI13, $3\text{--}30\,R_S$) | *Not computed* | **Flux-infeasible for all $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ at $38^\circ\text{--}60^\circ$**; all-$\beta$ $A_{\text{pol,tot},5} \ge 0.805\%$ at $48^\circ$ |
| `lambert_newt` ($F_p = \mu, p_p \propto 1 - \mu^2$) | $15.13\sigma, 7.44\sigma$; all-$\beta$ $0.593\%$ | $15.13\sigma, 7.44\sigma$; refined 81-pt $\beta$-grid gives all-$\beta$ $A_{\text{pol,tot},5} \ge 0.592\%$ at $48^\circ$ |
| `chandra_exact` (vs. old `chandra_ld` proxy) | Proxy: $4.03\sigma$, all-$\beta$ $0.519\%$ | Exact $(F_{\text{Ch}}, p_{\text{Ch}})$: $5.85\sigma$ ($10.75\sigma$ at $38^\circ$), all-$\beta$ $0.632\%$ at $48^\circ$ |
| Nonlinear finite-$\beta$ Parseval floors ($38^\circ\text{--}60^\circ$) | All-$\beta$ $A_{\text{pol,tot},5} \in [0.519\%, 0.657\%]$ | Five flux-feasible laws: non-wrapping $[0.588\%, 1.506\%]$, all-$\beta$ $A_{\text{pol,tot},5} \in [0.552\%, 0.815\%]$ (cont. $[0.640\%, 1.169\%]$) |
| Phase-dependent misaligned-disc reflection (Thm 4b) | *Not treated* | Exact cancellation possible; requires $A_{\text{pflux},r,5} \ge 0.240\%\text{--}0.407\%$ ($A_{\tilde{U}_r,5}/\overline{I} \ge 0.888\%\text{--}1.658\%$ for Newtonian slabs at $p_0 = \overline{P}$) |
| IGR J17091–3624 predictions ($60^\circ\text{--}70^\circ$) | Lambertian only ($0.93\%\text{--}2.88\%$) | Conditional across 5 slab/GR laws: $A_{\text{pol}}(x=1) \ge 0.81\%\text{--}6.97\%$, $A_{\text{pol}}(\mathcal{B}_{\text{GR}}) \ge 0.70\%\text{--}1.93\%$ |
