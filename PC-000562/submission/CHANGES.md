# Revision Summary for PC-000562 (Issue #11876)

**Suggested revised issue title (explicitly conditional per Reviewer Request 2):**
`[PC-562] Solution: Conditional BdG and T-matrix bounds on multiorbital d+d pairing (for quasiparticle splitting > 0.218 meV) and equal-freedom two-band comparison of s++ and s+- in CeCu2Si2`

---

## Response to Reviewer Request 1
> *Please either compute the low-temperature specific heat of your $s_{++}$ model, compare it with the data and test $s_{++}$ and $s_\pm$ with the same freedom (including the magnetic pair-breaking term and coupling ratios you set by hand for $s_{++}$), or drop the statements that $s_{++}$ is the sole candidate and uniquely reconciles all specific-heat, penetration-depth and irradiation data, presenting it as one illustrative fit (noting that Takenaka et al. concluded the irradiation defects are nonmagnetic).*

We implemented **both** halves of the request:

1. **Exact low-temperature specific heat $C_e(T)/(\gamma_N T)$ computed and compared with Kittaka (2014/2016) & Yamashita (2017):**
   - Implemented the cutoff-independent Eilenberger / Luttinger–Ward free-energy functional $\Delta\Omega(T)$ with 16-point Gauss–Legendre + Euler–Maclaurin tails in `verify.py` (`Ce_exact_em`), benchmarked against exact single-gap BCS quadrature (`err = 1.99e-7`, $\Delta C/(\gamma_N T_c) = 1.4238$ at $0.999\,T_c$), Abrikosov–Gor'kov real-axis DOS (`err = 6.24e-6`), and two-band real-axis SCTMA DOS across all models (`err <= 1.50e-4`).
   - Computed full pristine ($T_c/T_{c0} = 0.90$) and clean ($T_c/T_{c0} = 1.00$) $C_e(T)/(\gamma_N T)$ curves at $T/T_c \in \{0.06, 0.08, 0.10, 0.15, 0.20, 0.30, 0.50\}$ and $\Delta C/(\gamma_N T_c)$ against Yamashita *et al.* (`1703.02800`: $C_e/\gamma_N T \approx 0.020, 0.040, 0.27$ at $T/T_c = 0.08, 0.10, 0.20$) and Kittaka *et al.* (`1307.3499`, `1608.00680`: $\Delta C/\gamma T_c \approx 1.0\text{--}1.25$):
     - **Previous $s_{++}$ Fit B** ($\langle\lambda\rangle = 0.70\lambda_{\max}$, $f_m = 0.123$): pristine $C_e/(\gamma_N T) = (0.015, 0.045, 0.173, 0.313)$ at $(0.08, 0.10, 0.15, 0.20)\,T_c$, $\Delta C/(\gamma_N T_c) = 1.007$.
     - **All-attractive $s_{++}$ Fit A** ($V_{22} N_2 = +0.0665 > 0$, $\langle\lambda\rangle = 0.90\lambda_{\max}$, $f_m = 0.18$): pristine $C_e/(\gamma_N T) = (0.005, 0.019, 0.108, 0.238)$, $\Delta C/(\gamma_N T_c) = 1.028$.
     - **Purely nonmagnetic $s_{++}$** ($\langle\lambda\rangle = 0.70\lambda_{\max}, f_m = 0$): pristine $C_e(0.08\,T_c)/(\gamma_N T) = 0.002$ ($11\times$ below Yamashita's $0.020$).
     - **Equal-freedom pristine $s_\pm$** ($\langle\lambda\rangle = 0$, $f_m = 0, 0.123, 0.18$): pristine $C_e(0.08\,T_c)/(\gamma_N T) = 0.082, 0.077, 0.075$ ($\sim 4\times$ above Yamashita's $0.020$), rising to $0.534\text{--}0.557$ under irradiation.
2. **Equal-freedom test of $s_{++}$ and $s_\pm$ (identical uniform magnetic pair-breaking fraction $f_m$ and $\Gamma_{\mathrm{intra}} = 3S$):**
   - Tested all 36 Kittaka-box isotropic two-band $s_\pm$ models across 6 uniform magnetic pair-breaking fractions $f_m \equiv \Gamma_m/(\Gamma_m + \Gamma_{\mathrm{inter}}) \in \{0, 0.123, 0.18, 0.30, 0.60, 1.0\}$ (216 configurations, identical $\Gamma_{\mathrm{intra}} = 3S$): **0/216** satisfy Takenaka's $n(0.25) \ge 3.1$ across all doses (max $\min n = 2.725$ overall; `2.018` in the Kittaka core $w_1 \le 0.75$; max `2.886` across sensitivity to $w_{\rho,1} \in \{0.2, 0.5, 0.8\}$ and $\Gamma_{\mathrm{intra}}/S \in \{1, 3, 10\}$).
   - Also tested $s_{++}$ across the identical $f_m \in \{0, 0.123, 0.18, 0.30, 0.60, 1.0\}$ grid, showing that large $f_m$ ($0.60\text{--}1.0$) destroys band 2 in $s_{++}$ as well ($\min n = 1.84\text{--}2.08$), while a finite intermediate window ($f_m \approx 0.12\text{--}0.25$) keeps $s_{++}$ gapped because nonmagnetic $\Gamma_{\mathrm{inter}}$ provides same-sign proximity protection to band 2.
3. **Explicit disclosure of nonmagnetic defect tension & withdrawal of uniqueness claims:**
   - Proved analytically that under strictly nonmagnetic scattering ($\Gamma_m = 0$), any all-attractive two-band $s_{++}$ matrix ($V_{11}, V_{12}, V_{22} \ge 0$) obeys $\langle\lambda\rangle/\lambda_{\max} \ge 1 - w_2(1-r_\Delta)^2 = 0.8633$ (for $w_1=0.65, r_\Delta = +0.375$), saturating at $T_c(\infty)/T_{c0} \ge 0.6100, 0.5720, 0.5276, 0.4727$ ($\omega_c/T_{c0} = 20, 30, 50, 100$) — above Takenaka's $0.45$; explicitly disclosed that the previous submission's $\langle\lambda\rangle = 0.70\lambda_{\max}$ matrix had a repulsive $V_{22} N_2 = -0.2958 < 0$, and that at $\Gamma_m = 0$ even that matrix drives $\Delta_{\mathrm{fit}}(0.20)/T_c$ upward ($0.619 \to 1.537$) and collapses pristine $C_e(0.08\,T_c)/(\gamma_N T) = 0.0018$.
   - Explicitly noted Takenaka *et al.*'s (`1705.06075`) conclusion that 2.5 MeV electron-irradiation defects are nonmagnetic ($\mu \lesssim 0.5\,\mu_B$ from absence of a Curie upturn down to $30\text{ mK}$).
   - **Dropped** all claims that $s_{++}$ is the *"sole candidate"* or *"uniquely reconciles all specific-heat, penetration-depth, and irradiation data"*; both $s_{++}$ trajectories (Fit A with $V_{22} > 0$, Fit B with $V_{22} < 0$) are now presented transparently as **illustrative phenomenological fits** requiring a small uniform $\Gamma_m > 0$.

---

## Response to Reviewer Request 2
> *For the $d+d$ exclusion, please justify that the 30 meV crystal-field level splitting or the 60 meV DFT band separation is the splitting of the heavy quasiparticle bands entering your Bogoliubov-de Gennes model, or state the result (including in the title) as conditional on that splitting exceeding your 0.218 meV bound, and say that Nica and Si already note nodes at larger splitting and that Li et al. (arXiv:1801.01690) had already set aside the $d+d$ interband component for $\mathrm{CeCu_2Si_2}$ because of the 60 meV separation.*

1. **Stated explicitly as conditional (including in the title):**
   - Revised the title, `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` to state the $d+d$ BdG exclusion explicitly as **conditional on the renormalized heavy-quasiparticle band splitting satisfying $\delta E_{\mathrm{qp}} > 0.218\text{ meV}$** (at $T_c = 0.65\text{ K}$; $0.202\text{ meV}$ at $T_c = 0.60\text{ K}$).
2. **Quantitative analysis of heavy-quasiparticle band renormalization $\delta E_{\mathrm{qp}}$:**
   - Explicitly acknowledged that Li *et al.*'s $60\text{ meV}$ separation comes from bare DFT+$U$ without Kondo renormalization.
   - Analyzed three correlated electronic-structure benchmarks from downloaded primary papers: Zwicknagl's renormalized band structure (`2010.01836` Fig. 5a–c, showing a single $\Gamma_7^{(1)}$ doublet at $E_F$ on $X$–$P$–$u$ while excited $\Gamma_6/\Gamma_7^{(2)}$ bands stay at $+25\text{--}30\text{ meV}$ and nearby bands at $10\text{--}25\text{ meV}$), Tutchton *et al.*'s GWA+CFS (`2412.18183` Tables I–II, showing orbital-selective $Z(\Gamma_7^{(1)}) = 0.47 \to 0$ while $Z(\Gamma_6) = 0.96\text{--}0.99$ and $Z(\Gamma_7^{(2)}) = 0.96\text{--}0.97$ remain unrenormalized), and Wu *et al.*'s $10\text{ K}$ ARPES (`2105.12394`, $c$-$f$ hybridization $V \approx 18\text{ meV}$).
   - Added a complete scale table in `verify.py` and `SOLUTION.md` spanning $\delta E_{\mathrm{qp}} = 60, 30, 15, 1.72\;(k_B T_K), 1.20\;(Z=1/50), 0.60\;(Z=1/100), 0.30\;(Z=1/200), 0.218, 0.062, 0\text{ meV}$, showing that $C_e(0.08\,T_c)/(\gamma_N T) = 0.1293\text{--}0.1322$ ($6.5\times$ experiment) and $w_{\mathrm{FS}} \ge 0.9893$ hold down to $\delta E_{\mathrm{qp}} = 0.30\text{ meV}$, and that evading the ceiling requires uniform renormalization $Z < 1/275$ (of $60\text{ meV}$) or $Z < 1/137$ (of $30\text{ meV}$) on *both* paired bands simultaneously.
3. **Explicit credit to prior work:**
   - Explicitly stated in `## Result`, `## Derivation`, and `## Comparison with known results` that **Nica, Yu & Si (`1703.03170`, Eq. (7)) and Nica & Si (`1911.13274`, Results A & SI Note 5)** had already noted that away-from-FS nodes can appear at larger band splitting, and that **Li *et al.* (`1801.01690`)** had already set aside the $d+d$ interband component for $\mathrm{CeCu_2Si_2}$ because the $60\text{ meV}$ separation cuts off the weak-coupling interband Cooper logarithm as $\sim 1/\delta$, clarifying precisely what Theorem 1 adds beyond both (exact phenomenological BdG ceiling $\delta E_{\mathrm{qp}} < 0.218\text{ meV}$, exact $\omega = 0$ node position/weight, and enhanced linear nodal DOS).

---

## Response to Reviewer Request 3
> *Please limit the other two exclusions to what is shown: the $s\Gamma_3$ Ce-vacancy result needs the $\Gamma_6$ partner to be a conduction state unaffected by a Ce defect, whereas Nica and Si (arXiv:1911.13274) also allow $f$-$f$ pairing with an excited Ce $4f$ $\Gamma_6$ state, and the $s_\pm$ result is a 36-model scan of isotropic two-gap models rather than an exclusion of every $s_\pm$ state.*

1. **Exact scope of Theorem 2B ($s\Gamma_3$ Ce-vacancy bound):**
   - Explicitly separated all three realizations allowed by Nica & Si (`1911.13274`, Results: $\mathrm{CeCu_2Si_2}$) in `SOLUTION.md` and `verify.py`:
     - **Pure $f$-$c$ realization** (Cu-derived $\Gamma_6^-$ conduction state unaffected by a Ce defect, $V_6 = 0$): $\Gamma_{\mathrm{pb}}/\Gamma_{\mathrm{avg}} = 1.0000$, $g_c = 1.764$ at $B = 0$.
     - **Hybridized $f$-$c$ realization** ($p_f = 6\%$ Ce $4f$ admixture from Amorese *et al.* `2010.01836`, $V_6 = 0.06\,V_7$): $g_c = 2.00$ (Born), $2.15$ ($V_7 = 1$), $5.55$ ($V_7 = 5$), approaching phase-shift locking ($g_c = 356.6$) only in the extreme unitary limit $\pi\bar{N} p_f V_7 \gg 1$.
     - **Pure $f$-$f$ realization** (excited Ce $4f$ $\Gamma_6$ partner, $\hat{\Xi} = \Xi_0 - \Xi_3$, also permitted by Nica & Si `1911.13274`): Ce vacancy gives $V_7 \approx V_6 \implies \delta_7 \approx \delta_6 \implies \Gamma_{\mathrm{pb}} = 0$, **Anderson-protected at $B = 0$**. Stated explicitly that Theorem 2B does *not* exclude the $f$-$f$ realization at $B = 0$, which is instead constrained at finite splitting $\delta E_{\mathrm{qp}} = 2B$ by Theorem 1 (conditional on $\delta E_{\mathrm{qp}} > 0.218\text{ meV}$) and Theorem 2A.
2. **Exact scope of Theorem 4B ($s_\pm$ scan):**
   - Relabeled the exclusion throughout as a scan over **isotropic two-band $s_\pm$ models with uniform magnetic pair-breaking $\Gamma_m \ge 0$** (expanded from 36 to 216 configurations: 36 Kittaka-box coupling matrices $\times$ 6 uniform $f_m \in [0, 1]$, plus sensitivity to $w_{\rho,1} \in \{0.2, 0.5, 0.8\}$, $\Gamma_{\mathrm{intra}}/S \in \{1, 3, 10\}$, and $\eta_T > 0$; 0/216 pass $n(0.25) \ge 3.1$), explicitly noting that it does **not** unconditionally exclude every conceivable $s_\pm$ state.
   - Explicitly enumerated what lies outside the scan and verified the band-selective magnetic loophole in `verify.py` ($\Gamma_{m,1} > 0, \Gamma_{m,2} = 0, \Gamma_{\mathrm{inter}} = 0$ keeps both bands gapped at $T_c/T_{c0} = 0.45$ with $\Gamma_{m,1}/\Delta_1 = 0.53 < 1$ and $|\Delta_2|/T_c = 0.926$), alongside anisotropic/multi-sheet ($\ge 3$-band) $s_\pm$ and strong-coupling/inhomogeneous disorder beyond dilute weak-coupling SCTMA.

---

## Additional Verification & Citation Fixes
- **Bibliographic accuracy:** Corrected Amorese *et al.* (`arXiv:2010.01836`) journal reference from `PRL 125, 236401` to `Phys. Rev. B 102, 245146 (2020)`, corrected equation citations for Nica, Yu & Si (`1703.03170`, Eq. (5) & Eq. (7)) and Wang *et al.* (`1210.7474`, Eqs. (3)–(4)), and pruned `## Sources` strictly to the 21 locally downloaded and read primary arXiv sources.
- **Numerical hygiene:** Upgraded `verify.py` to a cutoff-independent weak-coupling SCTMA engine (`L_T = L00 + ln(Tc0/T)` + 16-point Gauss–Legendre + Euler–Maclaurin tails for gaps, superfluid density, and specific heat). Verified `cd /tmp && python3 -W error /workspace/submission/PC-000562/verify.py` exits `0` in `78.9 s` with zero warnings and deterministic output.
