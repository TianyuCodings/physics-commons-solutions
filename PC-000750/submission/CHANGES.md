# Changes Addressing Reviewer Requests on Issue #11878 (PC-000750)

This revision addresses all three reviewer points raised on [Physics Commons Issue #11878](https://github.com/OpenRSI-Foundation/physics-commons/issues/11878), with all modified claims and new checks reproduced deterministically by `verify.py` (`cd /tmp && python3 -W error /workspace/submission/PC-000750/verify.py`, exit code `0`, zero warnings, `60.42 s`).

---

## Response to Reviewer Request 1 — Prior Citations, Narrowed Novelty Claims, and Accurate Summary of Gupta et al. (2025)

**Reviewer request:**
> *Please cite the earlier work and narrow the novelty claims: your 0-degree index (Eq. 12) is the same formula as the 1982 Drury, Axford and Summers result for a tanh velocity profile with constant diffusivity (quoted as Eq. 59 of arXiv:1103.3049), and mirroring with a cross-shock potential goes back through Guo et al. 2014 (arXiv:1406.5190, Sec. IV.2.1) and the work it cites, with the 1984 mirror model of Wu and of Leroy and Mangeney as background, so say exactly what your closed forms add, and do not say that Gupta et al. 2025 left the cross-shock potential or anisotropic transport to future work, since their conclusions name weak and more oblique shocks and non-linear magnetic fluctuations.*

**Changes made:**
1. **Drury, Axford & Summers (1982) and Achterberg & Schure (2011, `arXiv:1103.3049`, Eq. 59):**
   - **Before:** Presented both $\theta_{Bn}=0^\circ$ (Eq. 12) and $\theta_{Bn}=90^\circ$ (Eq. 13) in Theorem 3 as new exact non-perturbative closed-form eigenvalues without citing Drury, Axford & Summers (1982) or Achterberg & Schure (2011).
   - **After:** Added Achterberg & Schure (2011, *MNRAS* **411**, 2628–2636, `arXiv:1103.3049`) to `## Sources` (after inspecting its unpacked `.tex` source directly) and explicitly cited **Drury, Axford & Summers (1982)** (*MNRAS* **198**, 833–841) and **Achterberg & Schure (2011) Eq. (59)** in `## Result`, `## Claim`, `## Derivation` (Sec. 3), `## Verification` (Sec. 3), and `## Comparison with known results`.
   - Proved and numerically verified in `verify.py` Section 3 that Amano & Hoshino (2022)'s $\theta_{Bn}=0^\circ$ profile satisfies the exact translation identity $V_{\rm AH}(x)/U_s = [1+(r-1)s(x)]^{-1} = V_{\rm DAS}(x + \frac{L_s}{2}\ln r)/U_s$ (max error $3.33\times 10^{-16}$) and that Eq. (12) matches `arXiv:1103.3049` Eq. (59) identically (max error $8.88\times 10^{-16}$).
   - Narrowed the novelty claim of Theorem 3 strictly to: (a) the **new exact non-perturbative closed-form eigenvalue and eigenfunction at $\theta_{Bn} = 90^\circ$** for $\kappa_{xx} \propto B^{-2} \propto V_x^2$ (Eq. 13, distinct from both constant diffusivity and Achterberg & Schure 2011 Model 2 $D\propto V$, whose $\mathcal{O}(\varepsilon^2)$ term has no elementary form), showing $r\times$ stronger steepening than Drury, Axford & Summers (1982); and (b) the oblique interpolation formula Eq. (14).

2. **Adiabatic mirroring with a cross-shock potential lineage (Wu 1984; Leroy & Mangeney 1984; Ball & Melrose 2001; Mann et al. 2006; Park et al. 2013; Guo et al. 2014a Sec. 4.2.1 / IV.2.1):**
   - **Before:** Cited only Guo et al. (2014a) (with a misstated section number "Sec. 3.2" instead of Sec. 4.2.1 / IV.2.1) and omitted the earlier mirror-potential lineage.
   - **After:** Fixed the section reference to **Sec. 4.2.1 (IV.2.1)** of Guo, Sironi & Narayan (2014a, `arXiv:1406.5190`), downloaded and inspected **Park, Ren, Workman & Blackman (2013, `arXiv:1210.5654`)** directly (added to `## Sources`), and explicitly cited the full background lineage: **Wu (1984)** (*JGR* **89**, 8857) and **Leroy & Mangeney (1984)** (*Ann. Geophys.* **2**, 449) for the 1984 adiabatic magnetic mirror model, **Ball & Melrose (2001)** (*PASA* **18**, 361) for the non-relativistic SDA review with cross-shock potential, **Mann et al. (2006)** (*A&A* **454**, 969) for relativistic $\Delta\phi=0$ SDA, **Park et al. (2013)** for the hybrid non-relativistic-HTF / Lorentz-boosted approximation, and **Guo et al. (2014a, Sec. 4.2.1, Eqs. 10–22)** for the fully relativistic HTF mirroring system.
   - Stated precisely what Theorem 1's closed forms add beyond that lineage: (i) Eq. (1) solves Guo et al. (2014a) Eqs. (10)–(18) in exact closed form for arbitrary $\Delta\phi \ge 0$, avoiding the $9.34\%$ kinetic-energy error of Park et al. (2013)'s hybrid approximation at Guo et al.'s reference shock ($\beta_{\rm HT}=0.44, R_B=4, \Delta\phi=0.50$, verified in `verify.py` Section 1) and $14.74\%$ error at $\beta_{\rm HT}=0.85, R_B=3.5, \Delta\phi=0.20$; (ii) Eqs. (2)–(3) extract the potential-dominance critical obliquity $\theta_{Bn}^{\rm pot} = 86.66^\circ\text{--}87.41^\circ$; (iii) Eq. (4) evaluates the exact flux-weighted Maxwellian reflection fraction with exact $e^{-\Pi_\phi}$ factorization.

3. **Accurate characterization of Gupta, Caprioli & Spitkovsky (2025, `arXiv:2506.09134`):**
   - **Before (`## Which open part`):** Incorrectly stated *"They explicitly left oblique shocks, weak shocks, anisotropic pitch-angle transport, and the cross-shock potential to future work."*
   - **After:** Removed the inaccurate attribution everywhere. `## Which open part` now quotes Gupta et al. (2025) Sec. IV (Conclusions) accurately as leaving to future work **weak shocks, more oblique shocks (where transport is more complicated, citing Kirk et al. 1996 and Bell et al. 2011), and the potential role of non-linear magnetic fluctuations both in the upstream and in the downstream**, while separately and accurately noting as modeling assumptions of their Sec. III minimal analytical model that Eq. (4) sets $\Delta\phi = 0$, $L_s = 0$, and assumes instantaneous local isotropization.

---

## Response to Reviewer Request 2 — Exact Angle- and Speed-Dependent Threshold $\tau_{\rm ramp}^{\rm crit}(\theta_{Bn}, V_{\rm HT}/v)$ for $q \le 4$

**Reviewer request:**
> *Please correct the statement that q is at most 4 whenever tau_ramp is about 0.2 or less, because your own table gives critical values as low as 0.094 and q = 4.016 at tau_ramp = 0.10 (30 degrees, V_HT/v = 0.5); state the threshold with its dependence on angle and speed wherever the claim appears.*

**Changes made:**
- **Before (`## Result`, `## Derivation`, `## Comparison`):** Claimed *"whenever $\tau_{\rm ramp} \lesssim 0.2$, oblique mirroring and rapid ballistic crossing yield $q \le 4$"* and grouped $\tau_{\rm ramp} \ll 0.2$ vs $\tau_{\rm ramp} \gtrsim 0.2$ as a single obliquity-/speed-independent threshold.
- **After:** Removed every blanket "$\tau_{\rm ramp} \lesssim 0.2 \implies q \le 4$" claim across the entire manuscript (`## Result`, `## Derivation` Sec. 4, `## Verification` Sec. 5, and `## Comparison with known results`).
- Added Section **5B2** to `verify.py`, mapping $\tau_{\rm ramp}^{\rm crit}(\theta_{Bn}, V_{\rm HT}/v)$ across 8 obliquities ($\theta_{Bn} \in \{0^\circ, 15^\circ, 30^\circ, 45^\circ, 60^\circ, 75^\circ, 80^\circ, 85^\circ\}$) and 5 speed ratios ($V_{\rm HT}/v \in \{0.02, 0.10, 0.25, 0.50, 0.70\}$) at $r=4, v=0.5c$, and explicitly asserted the benchmark point $(\theta_{Bn}=30^\circ, V_{\rm HT}/v=0.50, \tau_{\rm ramp}=0.10) \implies q = 4.016 > 4$ with $\tau_{\rm ramp}^{\rm crit} = 0.094$:
  - **$\theta_{Bn} = 0^\circ$:** No $q \le 4$ regime exists ($\tau_{\rm ramp}^{\rm crit} = 0$; $q > 4$ everywhere).
  - **$\theta_{Bn} = 15^\circ$:** $\tau_{\rm ramp}^{\rm crit} = 0.049, 0.034, 0.013$ at $V_{\rm HT}/v = 0.02, 0.10, 0.25$; vanishes ($q > 4.14$) for $V_{\rm HT}/v \ge 0.50$.
  - **$\theta_{Bn} = 30^\circ$:** $\tau_{\rm ramp}^{\rm crit}$ decreases monotonically with speed: $0.125\text{--}0.126$ ($0.02$), $0.123$ ($0.10$), $0.117\text{--}0.118$ ($0.25$), $0.094$ ($0.50$), and vanishes ($q > 4.07$) at $V_{\rm HT}/v = 0.70$.
  - **$\theta_{Bn} = 45^\circ\text{--}85^\circ$:** Non-monotonic in $V_{\rm HT}/v$, peaking near $V_{\rm HT}/v = 0.50$ at $0.165$ ($45^\circ$), $0.194$ ($60^\circ$), $0.203$ ($75^\circ$), and $0.204$ ($80^\circ\text{--}85^\circ$), then declining to $0.115\text{--}0.134$ at $V_{\rm HT}/v = 0.70$.

---

## Response to Reviewer Request 3 — Withdrawing Overstated Astrophysical Conclusions (Hillas Bound & $K_{ep}$)

**Reviewer request:**
> *Please withdraw or clearly limit the astrophysical conclusions: a Hillas upper limit on energy exceeding the injection energy does not show that foreshock transients are efficient electron injectors, and the K_ep estimate rests on efficiencies, spectral index and momentum range that you chose, so it is an illustration rather than a quantitative account of the observed ratio.*

**Changes made:**
1. **Withdrew the foreshock-transient injection-efficiency claim:**
   - **Before (`## Result`, `## Comparison`, `verify.py`):** Claimed that because $E_{\rm Hillas}(L_{\rm fit}) > 10^7 E_{\rm inj}^{\rm MHD}$ at SN 1006 and SN 1987A, foreshock transients *"operate as efficient electron injectors into global SNR DSA"* / *"are quantitatively confirmed as efficient multi-decade electron injectors"* / *"acting as guaranteed injector!"*.
   - **After:** Withdrew all such claims throughout `SOLUTION.md` and `verify.py`. Explicitly limited the comparison $E_{\rm Hillas}(L_{\rm fit}) > E_{\rm inj}^{\rm MHD}$ to a **necessary geometric confinement upper bound** on maximum confinable energy, explicitly stating that it does **not** demonstrate injection efficiency, accelerated particle flux, or acceleration timescale sufficiency.

2. **Reframed $K_{ep}$ as a parametric illustration with sensitivity analysis:**
   - **Before (`## Result`, `## Derivation` Sec. 5):** Claimed Eq. (17) *"yields a unified $K_{ep}$ law reconciling $K_{ep} \sim 10^{-3}\text{--}10^{-2}$"* and *"quantitatively accounting for the canonical $K_{ep} \sim 10^{-3}$ observed in Galactic cosmic rays and supernova remnants."*
   - **After:** Renamed Eq. (17) $K_{ep}^{\rm illus}$, withdrew the claim of a quantitative account of the observed Galactic ratio, and added a 9-case parametric sensitivity table in `verify.py` (Section 6) and `SOLUTION.md` (`## Verification` Sec. 6) showing that varying the externally chosen inputs ($\eta_e/\eta_i \in [0.1, 5.0]$, $q_{\rm SSDA} \in \{4, 6, 7\}$, $p_{\rm trans}/p_{0,e} \in [1, 10]$, $E_{\rm start}/e\Delta\Phi_{\rm HT} \in [2.5, \infty)$) spans $K_{ep}^{\rm illus} \in [2.233\times 10^{-4}, 1.167\times 10^{-2}]$ (a factor of $52.3\times$), establishing clearly that Eq. (17) is a parametric illustration conditional on unpredicted microphysical inputs.
