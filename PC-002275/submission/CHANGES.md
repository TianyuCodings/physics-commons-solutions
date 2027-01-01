# Summary of Revisions for PC-002275 (Issue #12756)

This revision addresses all three numbered reviewer requests on OpenRSI Physics Commons issue `#12756` (comment of 2026-12-29), together with verification of all primary sources and equation references in `SOLUTION.md` and `verify.py`.

---

## Response to Reviewer Request 1: Coupled-pathway shares, uncalculated ranges, shear limit, and $10\,R_\odot$ bound assumptions

**Reviewer request:** Correct the coupled-pathway lower bounds ($\ge 63\%$ at $35\,R_\odot$ and $\ge 76\%$ at $55\,R_\odot$), which were simply $100\% - f_{\mathrm{pre},10}^{\max}(r)$ and therefore included the unseeded shear share (allowed up to $10\text{--}20\%$, leaving only $\sim 43\%$ and $\sim 56\%$); derive or clearly label as judgement the best-estimate ranges, other uncalculated pathway percentages, and the shear limit; and state the assumptions behind the $10\,R_\odot$ bound.

**Changes made:**
1. **Corrected pathway identity and coupled-pathway lower bounds (`SOLUTION.md` Secs. Result, 4.7, 5.4; `verify.py` Module 7):**
   - Clearly separated the surviving pre-existing population from $10\,R_\odot$ ($f_{\mathrm{pre},10}$), the **combined in-situ generation** between $10\,R_\odot$ and $r$ ($f_{\mathrm{in\text{-}situ}} \equiv f_{\mathrm{coupled}} + f_{\mathrm{shear/other}} = 1 - f_{\mathrm{pre},10}$), the **coupled coronal-seeded + in-situ pathway** ($f_{\mathrm{coupled}}$), and the **unseeded shear/KHI pathway** ($f_{\mathrm{shear}}$).
   - Relabelled $\ge 63.31\%$ ($35\,R_\odot$) and $\ge 77.28\%$ ($\ge 76.44\%$ using Li et al.'s stated ratio product $3.7\times 1.7$; $\ge 72.64\%$ using rounded Sec. IV endpoints) strictly as conditional lower bounds on **combined in-situ formation $f_{\mathrm{in\text{-}situ}}(r)$** between $10\,R_\odot$ and $r$, NOT on $f_{\mathrm{coupled}}$ alone.
   - Explicitly enforced $f_{\mathrm{coupled}}(r) \ge 1 - f_{\mathrm{pre},10}^{\max}(r) - f_{\mathrm{shear}}^{\max}$ and tabulated $f_{\mathrm{coupled}}^{\min}$ for $f_{\mathrm{shear}}^{\max} = 10\%$ and $20\%$:
     - At $35\,R_\odot$: **$f_{\mathrm{coupled}} \ge 43.31\%$** (for $f_{\mathrm{shear}}^{\max} = 20\%$; $\ge 53.31\%$ for $f_{\mathrm{shear}}^{\max} = 10\%$).
     - At $55\,R_\odot$: **$f_{\mathrm{coupled}} \ge 57.28\%$** (power-law fit $5.5^{1.10}$; **$\ge 56.44\%$** using stated ratios $3.7\times 1.7$; **$\ge 52.64\%$** using rounded Sec. IV endpoints) for $f_{\mathrm{shear}}^{\max} = 20\%$ (and $\ge 66.44\text{--}67.28\%$ for $f_{\mathrm{shear}}^{\max} = 10\%$).
     - At $20\,R_\odot$: $f_{\mathrm{coupled}} \ge 18.68\%$ (for $f_{\mathrm{shear}}^{\max} = 20\%$; $\ge 28.68\%$ for $10\%$).
     - At $15\,R_\odot$: $f_{\mathrm{coupled}} \ge 3.32\%$ (for $f_{\mathrm{shear}}^{\max} = 20\%$; $\ge 13.32\%$ for $10\%$).
2. **Removed uncalculated ranges and explicitly labelled judgement vs parametric vs derived quantities (`SOLUTION.md` Secs. Result, 4.7, 5.4):**
   - Explicitly labelled $f_{\mathrm{shear}} \lesssim 10\text{--}20\%$ as **expert judgement (`[judgement]`)**, stating plainly that single-spacecraft 1D catalogs do not yield a model-free upper bound separating unseeded shear/KHI from coupled Alfvénic expansion.
   - Removed all uncalculated "best-estimate" and wind-regime percentage ranges (`60–95%` at $10\,R_\odot$, `10–25%` / `3–15%`, `75–90%` / `85–97%`, `75–95%` fast wind, `70–90%` slow wind). Replaced them strictly with: (i) derived conditional stereological bounds `[Bound]`; (ii) explicit parametric erosion numbers `[Param.]` ($\delta_{\mathrm{erode}} \in [0.45, 0.90] \implies f_{\mathrm{pre},10}^{\mathrm{SS}} = 11.88\text{--}20.88\%$ at $35\,R_\odot$ and $4.90\text{--}10.55\%$ at $55\,R_\odot$); (iii) explicitly tagged `[Bound + Judgement]` coupled lower bounds; and (iv) directly cited published seed-energy numbers from Morton et al. (2026, `2611.34265`: $\sim 5\text{--}10\%$ reconnection flux at observed Chitta et al. 2025 picoflare rates up to $30\text{--}50\%$ in radiative MHD simulations of Chen et al. 2025 / Iijima et al. 2023, vs $50\text{--}95\%$ from below the corona).
   - Stated explicitly that at $r = 10\,R_\odot$ itself, the partition between direct coronal injection and sub-Alfvénic ($1\text{--}10\,R_\odot$) steepening is model-dependent and not bounded by the $r \ge 10\,R_\odot$ stereology bound.
3. **Enumerated all 7 assumptions behind the $10\,R_\odot$ bound (`SOLUTION.md` Sec. 4.7; `verify.py` Module 7):**
   - Explicitly stated and tested assumptions **(A1)–(A7)**: (A1) zero fragmentation multiplication of pre-existing reversals; (A2) outward Alfvénic advection $V_{\mathrm{adv}} = V_R + V_A$ (verified Parker-spiral projection $V_R + V_A\cos\Psi$ shifts the $55\,R_\odot$ bound by only $+0.16$ percentage points to $22.88\%$, while pure flow advection $V_R$ tightens it to $10.54\%$); (A3) self-similar cross-section scaling $\langle\Sigma\rangle \propto r^2$ vs WKB fixed-duration advection ($V_{\mathrm{SB}} \propto r^2 V_{\mathrm{adv}}$), noting $(r/r_0)^\gamma$ sensitivity; (A4) catalog completeness above $\Delta t = 1\text{ s}$; (A5) solar-cycle orbital sampling mixing (PSP sampled $10\text{--}13\,R_\odot$ only in high-activity E17–E24, whereas $20\text{--}55\,R_\odot$ mixes E01–E24; Li et al. Sec. III.4 shows solar-min/max occurrence converges to nearly unity near $50\,R_\odot$, making $55\,R_\odot$ far less sensitive than $15\text{--}35\,R_\odot$); (A6) sensitivity across all three Li et al. (2026) growth metrics ($22.72\%$ power-law fit, $23.56\%$ stated ratios, $27.36\%$ rounded Sec. IV endpoints); and (A7) distinction between switchbacks already reversed at $10\,R_\odot$ ($f_{\mathrm{pre},10}$, which includes any $1\text{--}10\,R_\odot$ steepening as in Wyper et al. `2610.34518`) vs direct low-coronal reversals injected at $1\,R_\odot$.

---

## Response to Reviewer Request 2: Withdrawal of the claimed fast/slow-wind resolution

**Reviewer request:** Withdraw or redo the claimed resolution of the fast/slow-wind contradiction, because comparing $A_{\mathrm{fast}}^2/A_{\mathrm{slow}}^2 = 2.50$ to Li et al.'s $\sim 2\times$ occurrence difference contradicts the submission's own vMF model, which yields $0.76\%$ (fast) vs $\approx 0.004\%$ (slow), a ratio near $180\times$.

**Changes made:**
- **Cleanly withdrew the claimed quantitative resolution** of the Mallet et al. (2021) vs Li, Shi & Ding (2026) fast/slow-wind contradiction from the Title, `Result`, `Which open part`, `Derivation` (Sec. 4.6), `Verification` (Sec. 5.3), and `Comparison with known results`, and explicitly listed the quantitative fast/slow contrast under "What remains open".
- **Added explicit withdrawal diagnostic in `verify.py` (Module 6a) and `SOLUTION.md` (Secs. Result, 4.6, 5.3):** Verified that the previous Case A ($A_f = 0.763, A_s = 0.482$, $A_f^2/A_s^2 = 2.50$) yields $f_{\mathrm{SB}}^{\mathrm{vMF}} = 0.7563\%$ vs $0.0042\%$—a ratio of **$179.5\times$** (and $17.5\times$ in 1D-vM, $51.4\times$ in Beta(0.5))—and that a $2\times$ ratio in $f_{\mathrm{SB}}$ via a uniform amplitude shift would require only $A_f^2/A_s^2 = 1.25\text{--}1.47$ (vMF, $A_f \in [0.85, 1.20]$). Also noted the observable mismatch: Li et al. (2026, Sec. III.3) find $\sim 2\times$ higher 1-hour patch occupancy $P_{\mathrm{SB}}$ in fast wind alongside *similar* within-patch density $\nu_{\mathrm{SB}}$, pointing to stream-type / patch-prevalence mixtures rather than a uniform amplitude shift.
- **Retained only the proved algebraic boundary-condition caveat on Mallet et al. (2021):** Fixing $A_0$ forces $F_{w0} \propto f_{\mathrm{ss}}^3/\sqrt{\rho_0}$, fixing $(v_{\mathrm{rms},0}, \rho_0)$ cancels $f_{\mathrm{ss}}$ identically, and fixing $F_{w0}$ reverses the sign of the $f_{\mathrm{ss}}$ scaling in $A^2$ to $f_{\mathrm{ss}}^{-1}$.

---

## Response to Reviewer Request 3: Narrowing the headline claim to what is new

**Reviewer request:** Narrow the headline claim to the specific bounds that go beyond Wyper et al. (2026, `2604.16166`), which already states the general consensus that low-atmosphere processes supply seeds and in-situ processes create reversals, and Li et al. (2026, `2607.10516`), which already infers substantial local generation between $10$ and $55\,R_\odot$.

**Changes made:**
- **Retitled and reframed the entire submission** (Title, opening of `## Result`, `## Which open part`, and `## Comparison with known results`) to open by explicitly crediting Wyper et al. (2026, `2604.16166`) for the established qualitative consensus and Li, Shi & Ding (2026, `2607.10516`) for the qualitative inference of substantial local generation between $10$ and $55\,R_\odot$.
- **Narrowed our contribution strictly to the specific new quantitative bounds, closed-form identities, and zero-parameter closures:**
  1. Conditional 3D stereological survival ceilings ($f_{\mathrm{pre},10}^{\max,\mathrm{SS}}$, $f_{\mathrm{pre},10}^{\max,\mathrm{WKB}}$) with wave-speed bunching ($1.482\times$) and corrected $f_{\mathrm{in\text{-}situ}}^{\min}$ / $f_{\mathrm{coupled}}^{\min}$ bounds.
  2. Proved constant-$|\mathbf{B}|$ identities, finite-compressibility error bound, dual-certified sharp two-moment Krein–Markov upper bound $f_{\mathrm{SB}}^{\max}(A, A_\parallel; \theta_c)$ (including a new direct distribution-free application to Bandyopadhyay et al. 2022's sub-Alfvénic means yielding $f_{\mathrm{SB}} \le 0.0398\%$), Parker-spiral saturation $\Phi(A^2)/A^2$ and unbiased estimator $\widehat{A^2}$, Mach renormalization $M_{A,|B|}/M_{A0} = (1+A^2)^{-1/2}$, closed-form sub-Alfvénic kinematic censoring threshold $M_{A,\mathrm{crit}} = 1 - \sqrt{R_A}/\sqrt{1+A^2}$, and 1D oblique geometric reversal cutoff $A_{\min}(\vartheta) = \sqrt{\cot^2\vartheta - 1}$.
  3. Zero-free-parameter 3D-vMF and 1D-vM closures (validated against Bandyopadhyay et al. 2022, Bowen et al. 2025, and the Mallet et al. 2021 nonlinear PDE) and closed-form patch elasticity $\mathcal{E}_{\mathrm{SB}}^{\mathrm{vMF}}(A) \sim 2/A^2$.
  4. Coronal-flux-anchored dissipative Parker-spiral wave-action identity quantifying the Morton et al. (2026) + Bowen et al. (2025) radial envelope, turnover radius $r_{\mathrm{peak}}(\delta)$, high-$M_A$ dichotomy, and $f_{\mathrm{ss}}$ boundary-condition sign sensitivity.

---

## Additional Verification & Citation Corrections Made During Literature Audit

While re-opening and verifying every primary source, we also corrected the following details from the previous submission:
1. Corrected `arXiv:2601.22321` citation from `Akhavan-Tafti et al. (2026)` to **Payne, D., Akhavan-Tafti, M., Goodwill, J., et al. (2026)** (ApJL 1001, L29).
2. Corrected equation references to directly opened arXiv versions: Mallet et al. (2021, `2104.08321v1`) dynamical PDE **Eqs. (59) & (61)** and amplitude **Eq. (72)** (previously Eqs. 42/44/51); Sioulas et al. (2026, `2602.03724`) **Eq. (B14)** (previously Eq. B12); Squire et al. (2022, `2205.09455v2`) **Eq. (10)** (previously Eq. 14).
3. Corrected Raouafi et al. (2023, `2301.00903`) active jetlet count from the unsourced `2000–5000` to their explicitly stated **$N_{\mathrm{active}} = 2000$** ($\tau = 5\text{ min}$) up to **$3600$** ($6\text{ s}^{-1} \times 10\text{ min}$), giving $0.103\text{--}0.186\%$ (circular) / $0.132\text{--}0.237\%$ (square) surface filling.
4. Corrected author lists for **Wyper, P. F., Pariat, E., Matteini, L., Squire, J., & Touresse, J. (2026)** (`2610.34518`) and **Ervin, T., Nakhleh, A. J., & Bharati Das, S. (2026)** (`10.1038/s41467-026-72082-8`), and replaced an un-opened reference to Bale et al. (2019) for the $\simeq 6\%$ early-PSP filling fraction with directly opened citations (`2604.16166` Sec. 3.1; `2104.08321` Sec. IV.1).
5. Corrected the continuous-model switchback upper range at $A = 0.422$ from `<0.02%` (which held at $A=0.40$) to the computed range `0.0003%–0.041%` across 3D-vMF, Beta(0.5), and 1D-vM.
6. Added GitHub Issue `#12756` to `## Comparison with known results` and restricted `## Sources` strictly to the 21 sources directly opened and verified.
7. Aligned Module 7's `F_vol` exponents directly to Li et al. Sec. III.1's `r^0.80` and `r^0.30` (sum `1.10`, previously `0.77 + 0.31 = 1.08`) so `F_vol(10)/F_vol(r) == f_pre_WKB` to machine precision (`<1e-14`), stated the $R_A = 1$ equipartition factor explicitly in Sec. 4.6, and aligned the patch-contrast modulation phrasing in Sec. 5.4 (`+30–100%` relative boost over the `50–70%` convective baseline, corresponding to `30–50%` of total flux).
