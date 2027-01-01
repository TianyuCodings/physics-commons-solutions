# Revision Log for PC-002021 (PC-2021, Issue `#12751`)

This document records how each of the three numbered reviewer requests on GitHub Issue `#12751` was addressed in `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: Correct the P5 Headline Bound and Withdraw Overstated `<0.4%`, `<1e-5`, and `>99.6%` Claims

**Reviewer comment:**
> 1. Please correct the headline bound: at unit quenching probability your channel P5 equals $G_{eh}/n_{\mathrm{Th}} = 4.6\times 10^{-2}\text{ s}^{-1}$, about $2.9$ times the observed $1.6\times 10^{-2}\text{ s}^{-1}$ (the quoted $4.6\times 10^{-5}$ assumes a probability of $10^{-3}$, and even then P1 to P5 sum to $0.59\%$, while `verify.py` tests the $0.4\%$ limit on P1 to P4 only), so please withdraw or restate the `'<0.4% even at unit probability'`, `'<1e-5'` and `'>99.6% mobile carriers'` claims in the title and text, with every assumption they rest on.

**Changes made:**
- **Withdrawn everywhere (title, `## Result`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py`):** Removed all occurrences of `"<0.4% even at unit probability"`, `"<1e-5 physically"`, and `">99.6% mobile carriers"`. Replaced the title with *"Quantitative Prompt-Channel Bounds, Carrier-Budget Constraints, and Kinetic Audit for X-Ray-Induced Quenching of $^{229\mathrm{m}}$Th in CaF$_2$"*.
- **Clean separation of local/non-migrating channels (P1–P4, P5a) vs. bulk-concentrated transient STEs (P5b) with every assumption explicit:**
  - **Before:** Lumped P1–P5 together under a claimed `"<0.4% even at unit probability"` and `"<1e-5 physically"`, while `verify.py` line 182 asserted `<0.004` on P1–P4 only and omitted P5 (which was $0.288\%$ at $P_q = 10^{-3}$, bringing P1–P5 to $0.591\%$, and $288\%$ at $P_q = 1$). Also mischaracterized P4 as a unit-probability bound rather than an empirical laser-scaling estimate, and left P4 ($1.28\times 10^{-5}$) and P5 ($2.88\times 10^{-3}$) exceeding the claimed `"<1e-5"`.
  - **After (`SOLUTION.md` Sec. A.2, `verify.py` Sec. `[2]`):**
    - Explicitly separates **Group (a): Local / non-migrating channels**—P1 ($2.70\times 10^{-5}$ depth-averaged; $3.66\times 10^{-5}$ entrance face, $P_q = 1$), P2 ($0.111\%$ at $W_{\mathrm{eh}} = 30\text{ eV}$, $0.133\%$ at $25\text{ eV}$, $0.278\%$ at $E_g = 12\text{ eV}$, $P_q = 1$, assuming uncorrelated Th dopants and Bethe $90/38$ scaling), P3 ($T_{\max} = 2.98\text{ eV}$ [$3.47\text{ eV}$ at $29.19\text{ keV}$] $< E_d$; $0.188\%$ [$0.225\%$ at $25\text{ eV}$] at $Y_{\mathrm{FP}} = 1$), P4 (explicitly labeled an **empirical scaling bound** to Schaden 2025's $280\text{ nm}$ LIQ: $1.28\times 10^{-5}$ nominal, $7.69\times 10^{-5}$ with $3\times$ TIR and $50\%$ overlap loss, $0.134\%$ at the $\eta_{\mathrm{scint}} = 100\%$ ceiling), and P5a (immobile first-shell STE without migration: $0.188\%$ at $P_q = 1$, showing immobile STEs would need $R_{\mathrm{immob}} = 2.75\text{ nm}$ [$2{,}130$ formula units] to match $W_q^{\mathrm{obs}}$). Their exact sums are reported and asserted in `verify.py`: **P1–P4 $= 0.303\%$** ($0.363\%$ at $25\text{ eV}$) and **P1–P4 + P5a $= 0.491\%$** ($0.588\%$ at $25\text{ eV}$).
    - Explicitly isolates **Group (b): Bulk-concentrated transient STE channel P5b**, stating prominently in both `## Result` and `## Derivation` Sec. A.2 (and asserting in `verify.py`) that **at unit probability ($P_q = 1$), $W_{\mathrm{P5b}} = G_{\mathrm{eh}}/n_{\mathrm{Th}} = 4.645\times 10^{-2}\text{ s}^{-1} = 2.88\,W_q^{\mathrm{obs}}$** ($[2.40, 3.46]\,W_q^{\mathrm{obs}}$ for $W_{\mathrm{eh}} \in [25, 36]\text{ eV}$), so unit probability does **not** exclude P5b. Explicitly tabulates the conditional probability threshold ($P_{\mathrm{IC}}^{\mathrm{STE}} \ge 0.347 \implies \Gamma_{\mathrm{IC}} \ge 5.32\times 10^5\text{ s}^{-1}$ at $\tau_{\mathrm{STE}} = 1\,\mu\text{s}$ to supply $100\%$ of $W_q^{\mathrm{obs}}$), the conditional sum **P1–P4 + P5b $= 0.591\%$** at $\Gamma_{\mathrm{IC}} = 10^3\text{ s}^{-1}$ ($P_q = 9.99\times 10^{-4}$) and **$0.889\%$** at $\Gamma_{\mathrm{IC}} = 2.04\times 10^3\text{ s}^{-1}$ ($M1+E2$), plus the independent opposite-temperature-sign conflict.

---

## Reviewer Request 2: Withdraw Invalid Pure-Electron-Trap Falsification and Post-Hoc $3.11\sigma$ Claim; Run Valid Isotonic Bootstrap and Scope Theorem 1

**Reviewer comment:**
> 2. Please withdraw the claim that the yield data falsify pure electron trapping (and so require a hole trap), or support it with a valid test: a monotone curve fits your 11 points with chi-square $10.08$, which in a parametric bootstrap we ran gives $p$ of about $0.06$ to $0.25$, the $3.11\sigma$ figure compares points chosen after seeing the data, and Theorem 1 covers only the steady state of one particular rate model.

**Changes made:**
- **Withdrawn everywhere:** Removed every claim that the Guan (2026a) yield data falsify pure electron trapping, rule out monotone curves, or prove that a hole trap is required, and withdrew the raw post-hoc $3.11\sigma$ pairwise test as evidence of non-monotonicity.
- **Valid nonparametric PAVA isotonic regression + parametric bootstrap (`SOLUTION.md` Sec. A.5, `verify.py` Sec. `[5]`):**
  - **Before:** Reported only $\chi^2_{\mathrm{iso}} = 10.08$ without any $p$-value, paired with the post-hoc $3.11\sigma$ contrast between $(-50, -60\,^\circ\text{C})$ and $(-80, -90\,^\circ\text{C})$ as a claimed "non-parametric falsification".
  - **After:** Implemented exact weighted Pool Adjacent Violators Algorithm (PAVA) isotonic regression and parametric bootstraps in `verify.py`:
    - 11-pt cryogenic $N_0(T)$ (Table S1): $\chi^2_{\mathrm{iso}} = 10.08$ (6 blocks), parametric bootstrap ($N = 20{,}000$) gives **$p = 0.0604$** under the isotonic MLE null and **$p = 0.2514$** under the least-favorable flat null (reproducing the reviewer's $p \approx 0.06\text{--}0.25$ directly!).
    - Look-elsewhere-corrected global max warm-vs-cold dip test ($N = 10{,}000$): verifies that $z_{\max} = 3.114$ is literally the global post-hoc maximum across all contiguous block pairs on 11 points, yielding **$p = 0.0645$** under the least-favorable flat null ($p = 0.0248$ vs. isotonic MLE null)—not rejecting monotonicity at $95\%$ CL.
    - 9-pt $\tau_{\mathrm{ir}}(T)$ (Table S3): $\chi^2_{\mathrm{iso}} = 1.29$, bootstrap **$p = 0.6608$**.
    - Joint 20-pt nonparametric monotone fit ($\tau_{\mathrm{ir}} + N_0$ with common $\epsilon R$): $\chi^2_{\mathrm{iso,joint}} = 11.66$, bootstrap **$p = 0.2620$** ($N = 1{,}000$).
- **Explicit parametric monotone pure-electron-trap baselines added (`SOLUTION.md` Sec. B.1–B.2, `verify.py` Sec. `[6]`):**
  - Added strictly monotonic steady-state 1-electron-trap models obeying Theorem 1 directly to the 20-point comparison table: **M0a** (fixed P3 $E_3 = 0.125\text{ eV}$ + Triplet STE, 5 params, 0 fitted $E_a$: $\chi^2 = 18.38/15$, **$p = 0.2432$**, $\mathrm{BIC} = 33.36$), **M0b** (fixed P1 $E_1 = 0.115\text{ eV}$ + Triplet STE: $\chi^2 = 18.98/15$, **$p = 0.2147$**, $\mathrm{BIC} = 33.96$), and **M0c** (free $E_t$ + Triplet STE: $\chi^2 = 13.36/14$, **$p = 0.4986$**, $\mathrm{BIC} = 31.33$). This confirms directly that pure electron trapping is statistically compatible with current data, while clearly showing the conditional BIC preference ($\Delta\mathrm{BIC} = -11.0$ to $-11.6$ vs. M0a/M0b) of the testable P5 Schön–Klasens alternative M2 ($\chi^2 = 7.36/15$, $\mathrm{BIC} = 22.34$).
- **Theorem 1 strictly scoped (`SOLUTION.md` Sec. A.5, `verify.py` Sec. `[5]`):**
  - Restated Theorem 1 explicitly as a steady-state property of the specific coupled single-carrier multi-trap rate model with temperature-independent $(G, c_i, R_0, \alpha)$ and $\gamma_i'(T) > 0$.
  - Explicitly enumerated the physical ways single-carrier kinetics can violate monotonicity outside Theorem 1's hypotheses, and added an explicit numerical scope-boundary counterexample in `verify.py` (a single electron trap with thermally activated capture barrier $E_{\mathrm{cap}} = 0.25\text{ eV}$ during $900\text{ s}$ transient pumping yielding $\langle n_e(-60\,^\circ\text{C})\rangle = 0.4432 < \langle n_e(-80\,^\circ\text{C})\rangle = 0.4450$).

---

## Reviewer Request 3: Explicitly Credit Guan et al. (`arXiv:2505.03852`) for the Core Pathway and Restrict Claimed Advances

**Reviewer comment:**
> 3. Please state clearly that the core pathway (X-ray-generated electrons migrating to Th sites and de-exciting the isomer by internal conversion that returns the electron to the conduction band) was already proposed by Guan et al. (`arXiv:2505.03852`, abstract and quenching-model discussion), and limit the claimed advance to what you add to it.

**Changes made:**
- **Opening of `## Result`:** The very first sentence now explicitly credits **Guan et al. (2026a, `arXiv:2505.03852`, Abstract, Quenching model, and Fig. 5)** for already proposing the core mobile-electron migration $\to$ capture at Th sites $\to$ defect-to-conduction-band IC pathway (as well as **Morgan et al., 2025 `arXiv:2411.15641` Eq. 19** and **Terhune et al., 2025 `arXiv:2412.08998`** for the solid-state defect$\to$CB IC formulation).
- **Delimited claimed advances (`## Result`, `## Which open part`, `## Comparison with known results`):** Restricted all claimed contributions strictly to what is newly added beyond `2505.03852` and `2609.38843`:
  1. NIST SRD 126 quantitative bounds separating local/non-migrating channels (P1–P4, P5a) from bulk-concentrated transient STEs (P5b) with explicit assumptions and $\Gamma_{\mathrm{IC}}$ thresholds.
  2. Bulk carrier-budget dwell-time constraint ($\eta_{\mathrm{eff}} = 0.32\text{--}0.89 \implies \tau_{\mathrm{dwell}} \gtrsim \Gamma_{\mathrm{IC}}^{-1} \sim 0.5\text{--}8\text{ ms}$ including Bilous 2018 $E2/M1$) and Onsager-radius Coulomb capture link between Hiraki (2026) *Science*'s $8.40\times$ Site 1 / Site 2 quenching ratio and Rehn (2026)'s $0e$ vs. Hiraki (2026)'s $+4e$ Site 2 assignment.
  3. Zero-parameter Randall–Wilkins TL$\to$afterglow checks ($\tau_{\mathrm{P5}}(-80\,^\circ\text{C}) = 675.7\text{ s}$, $\tau_{\mathrm{P8}}(+25\,^\circ\text{C}) = 70.0\text{ s}$), scoped steady-state Theorem 1, valid PAVA parametric bootstrap monotonicity audit, and the conditional, falsifiable two-carrier Schön–Klasens P5 hole-trap hypothesis ($+10.9\text{ K}$ upward shift of $T_{\mathrm{dip}}$ at $3\times$ flux).
  4. Vector-extracted cross-platform $E_a$ comparison ($0.0337\pm 0.0076\text{ eV}$ LIQ vs. $0.0333\pm 0.0065\text{ eV}$ XIQ, $0.04\sigma$) and the *X2*-only internal flux-slope discrepancy ($3.5\text{--}7.8\times$, $3.37\sigma$; $2.83\sigma$ on bandwidth-matched 2-point ratio alone) resolved without cross-crystal spot-size mixing via sublinear recombination ($\alpha = 0.75\text{--}0.81$) plus 4-site Site 2 enrichment ($58.6\% \to 90.0\%$).

---

## Additional Rigor Improvements Made During Verification
- Corrected Morgan et al. (2025, `arXiv:2411.15641`) equation citation from Eq. (14) to **Eq. (19)** directly from the arXiv HTML source.
- Replaced approximate visual digitization of Schaden et al. (2025, Fig. 4) and Guan et al. (2026a, Fig. 2b) with exact vector coordinates extracted from the arXiv PDF vector streams (`F4_tau_vs_T_fit_all.pdf` and `Fig2.pdf`), eliminating cross-crystal *Basso*/*X2* spot-area mixing in the Section `[7]` flux-scaling fit.
- Verified that `SOLUTION.md` follows the required seven-section structure with scoped, evidence-backed claims throughout, and confirmed that `verify.py` executes standalone with zero warnings under `python3 -W error`.
