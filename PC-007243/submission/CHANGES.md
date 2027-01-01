# Revision Summary for PC-007243 (Addressing Issue #13065 Review)

This document details every change made in response to the two reviewer requests on GitHub issue `#13065`, along with additional error-propagation and bibliographic corrections identified during re-audit.

---

## Reviewer Request 1

> *Please withdraw or correct the claim that +56 K of the quantum split is an extrapolation artifact: your own N=360 values give D2508 minus M29 splits of 550.6 K classical and 610.5 K quantum, and applying the same one-point quantum shift to both models still widens the split by about 60 K, while agreement of the free-energy shifts on the 1800 K coexistence line does not determine the shift in T_c.*

### What was withdrawn and corrected

- **Withdrawn claim:** Completely removed the prior claim that $+56$ K of the $+439$ K quantum split is an extrapolation artifact of comparing a 2-point quantum fit (`M29`) against a 1-point rigid shift (`D2508`), and removed the inference that $1.26\%$ agreement of $\Delta F_Q$ at $1800$ K implies equal $\Delta T_c^Q$.
- **Corrected classical-vs-quantum split audit (`SOLUTION.md` Result item 2, Which open part item 2, Section 4.1 item 4, Section 4.2; `verify.py` Module 1c & Module 2d):**
  - Directly at $N = 360$ (zero extrapolation), the decoded `D2508 - M29` split is **$550.64 \pm 16.11$ K** classical vs **$610.54 \pm 11.18$ K** quantum — **already widened by $+59.90 \pm 19.61$ K ($+3.06\sigma$)** due to $\Delta T_Q^{\text{M29}}(360) = -67.47 \pm 15.42$ K vs $\Delta T_Q^{\text{D2508}}(360) = -7.57 \pm 12.11$ K.
  - Applying the **exact same 1-point rigid shift at $N = 360$ symmetrically to both models** gives `M29` Q $= 2027.75$ K (only $-3.43$ K below the 2-point fit $2031.18$ K) and `D2508` Q $= 2470.47$ K, yielding a split of $442.71$ K — **still widening by $+59.90$ K** relative to the $382.81$ K classical split ($3.43$ K wider than the published $+56.47$ K).
  - Applying **fixed classical FSS slopes symmetrically to both models** gives `M29` Q $= 2045.53$ K vs `D2508` Q $= 2475.10$ K (split $429.57$ K, widening $+46.76$ K; or $+46.29$ K using $N = 360$ only for both).
  - Exact algebraic cancellation in the published $N \to \infty$ widening ($\hat{a}_{\text{D2508}}^{\text{cl}}$ cancels identically) yields $+56.47 \pm 71.70$ K statistical SE (with `M29`'s $N = 576$ shift at $-33.48 \pm 27.84$ K and no `D2508` quantum data for $N > 360$), showing that the thermodynamic-limit widening is not a 2-pt vs 1-pt artifact yet remains statistically and systematically unresolved without $N \ge 576$ PIMD data for both models.
  - Explicitly clarified the thermodynamic distinction: $\Delta F_Q(T) = -\Delta P_Q \Delta v_{\text{avg}}$ (reported across all shared Table 2 temperatures: $-13.88, -12.15, -11.14$ meV/atom for `M29` and $-12.31, -12.36, -8.69$ meV/atom for `D2508`, agreeing to $1.26\%$ at $1800$ K) shifts only the first-order coexistence chemical-potential balance ($\Delta P_Q(T)$) and **does not determine $\Delta T_c^Q$**, which is governed by the second derivative ($\partial^2 f / \partial \rho^2 = 0$, excess mixing free-energy curvature) near each model's respective $(T_c, \rho_c)$.

---

## Reviewer Request 2

> *Please remove the claim that each r > L96/2 mechanism is large enough to explain up to 100% of the split, and the receptive-field explanation of M29's steeper finite-size slope, or restate them as untested hypotheses with the question left unanswered: neither potential was evaluated, the quoted tail energies are not differences between the two models, the QMC finite-size residual is a property of the training data shared by both potentials, and by your own account multi-layer DPA3 also reaches well beyond its single-layer cutoff.*

### What was withdrawn, removed, and restated

- **Withdrawn claim 1 (100% attribution bounds):** Completely removed the claims that three $r > L_{96}/2$ mechanisms are "each large enough to explain up to $100\%$ of the $383$ K classical split" (including the dispersion "upper-bound demixing scale $-\frac{1}{4} u_{\text{disp}} = 19.8\text{--}27.4$ meV/atom" presented as a bound on the split).
- **Withdrawn claim 2 (receptive-field explanation of `M29`'s steeper FSS slope):** Completely removed the claim that `M29`'s 2-hop receptive field ($2 r_c = 7.0\,\text{\AA}$) explains its $2.254\times$ steeper classical FSS slope ($L_{\text{eff}} = 4.19\,\text{\AA}$ vs `D2508`'s $2.81\,\text{\AA}$) and the pre-asymptotic break at $N = 360$. Explicitly noted that multi-layer DPA3 (Zhang et al., arXiv:2506.01686) also has a multi-hop receptive field extending well beyond its single-layer cutoff $r_c = 3.0\,\text{\AA}$, and that layer counts for `M29` and `D2508` are not reported in arXiv:2611.25178.
- **Explicit status of the second open question (`Result`, `Claim`, `Which open part`, Sections 4.4–4.6):** Stated clearly and prominently that **the question "how much of the $\sim 440$ K and $18$ GPa split comes from proton separations $r > L_{96}/2$?" remains quantitatively UNANSWERED**, because neither trained potential (`M29`, `D2508`) nor the QMC dataset is publicly released, neither potential was evaluated, and four confounding differences (architecture, single-layer cutoff, unreported layer depth, and loss weight $\lambda = 140$ vs $20\,\text{\AA}^{-2}$) vary simultaneously.
- **Clear separation of geometric facts, reference-model physical scales, and shared QMC dataset bias:**
  - *1-hop aliasing geometry (Section 4.4):* Kept strictly as a proved 1-hop geometric theorem ($V_{\text{alias}} = 2\pi(r_c - L/2)^2(2r_c + L/2)$, giving $9.9\text{--}16.0$ vs $0.16\text{--}1.11$ aliased atoms in 1 hop and $N_{\text{train}} > \rho(2r_c)^3 = 186\text{--}206$ for zero 1-hop aliasing), while noting that multi-hop message passing wraps around $L_{96}$ in **both** architectures and that any impact on $\Delta T_c$ is an **untested hypothesis**.
  - *Idealized dispersion and RPA Friedel tails (Section 4.5, items 1–2):* Explicitly labeled as **total interaction scales of idealized reference pair potentials, NOT inter-model differences $E_{\text{M29}} - E_{\text{D2508}}$**, and not bounds on the split.
  - *QMC electronic FSC residual at $N = 96$ (Section 4.5, item 3):* Explicitly reclassified as a **shared systematic property of the common 96-proton training dataset** (relevant to the common shift of the true $N \to \infty$ QMC critical point relative to the melting line, not directly an inter-model split between `M29` and `D2508`), with any differential coupling via omitted force FSC and $\lambda = 140$ vs $20\,\text{\AA}^{-2}$ explicitly framed as an **untested hypothesis**.

---

## Additional Mathematical & Bibliographic Corrections Made During Re-Audit

| Item | Previous Submission | Revised Submission | Reason |
|---|---|---|---|
| `D2508` Q 1-pt rigid shift SE | $\pm 17.58$ K (unsc), $\pm 19.52$ K ($\chi^2$-sc), $\pm 19.7$ K (with $\theta$); $\sigma(P_c) = 0.9$ GPa | **$\pm 20.41$ K** (unsc), **$\pm 23.87$ K** ($\chi^2$-sc), **$\pm 24.0$ K** (with $\theta$); **$\sigma(P_c) = 1.1$ GPa** | Exact covariance-aware propagation: $\hat{a}_{\text{cl}}$ has weight $c_{a,0} = -0.7292 < 0$ on $T_c^{\text{cl}}(360)$, inducing positive $\text{Cov}(\hat{a}_{\text{cl}}, -T_c^{\text{cl}}(360)) = +53.91\text{ K}^2$ omitted by independent-sum propagation. |
| `M29` Q fixed-classical-slope sensitivity SE | $\pm 19.1$ K (used unscaled classical slope SE), $\sigma(P_c) = 1.1$ GPa | **$\pm 31.2$ K** ($\chi^2$-scaled classical slope SE; $\pm 19.1$ K unscaled noted), **$\sigma(P_c) = 1.8$ GPa**; sensitivity $1\sigma$ env $[2014, 2495]$ K, $[125.9, 146.0]$ GPa | Consistent $\chi^2$-scaling of `M29`'s classical slope uncertainty ($\chi^2/\text{dof} = 6.16/2$) and direct Table 2 evaluation of $P_c = 144.2$ GPa. |
| Quantum H potential-inclusive $1\sigma$ envelope | $[1961, 2490]$ K, $[126.1, 149.0]$ GPa | **$[1961, 2495]$ K**, **$[125.9, 149.0]$ GPa** (DL unchanged at $2256 \pm 220$ K, $135.6 \pm 9.0$ GPa; midpoint $\pm$ half-spread also reported) | Reflects exact covariance-aware `D2508` Q uncertainty ($\pm 24.0$ K, $\pm 1.1$ GPa) and explicit $k=2$ single-dof caveat on DL $\tau$. |
| Clausius-Clapeyron check against SI Table 6 | Not performed | Added in Section 4.2 & `verify.py` Module 2b | Cross-checks Table 2 $dP_t/dT$ against directly measured $N=2592$ latent heats ($Q = 40\text{--}80$ meV/atom). |
| Holzmann et al. (2016) table citation | Cited as "Table I" | Corrected to **Table IV** (noting Slater-Jastrow-backflow at $1200$ K) | Verified directly from `1603.03957/fse_hydrogen_12.tex` (`\label{h_t1200}` is Table IV; Table I is bcc solid H). |
| Tenti et al. (2025, `arXiv:2502.02447`) authors | Erroneously listed Tirelli & Sorella | Corrected to **G. Tenti, B. Jäckl, K. Nakano, M. Rupp, and M. Casula** | Verified directly from `2502.02447/main.tex` and `2611.25178/main.bbl`. |
| Unpublished tarball file `Error_gdr_vs_cutoff.pdf` | Cited alongside Fig. 9 of `2412.14953` | Removed citation of unpublished file; cite published Fig. 9 (`energy_error_cutoff_radius.pdf`) only | Verified directly from `2412.14953/main.tex`. |
| Unopened references (`0711.0921`, `2112.11099`) | Listed in `Sources` | Removed; added verified `2206.07697` (Batatia et al., MACE) | Every source in `Sources` was directly downloaded, opened, and inspected. |
