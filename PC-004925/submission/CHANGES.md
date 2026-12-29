# Changes in Revision of PC-004925 (Issue #11791)

This revision addresses every reviewer request on GitHub issue `#11791` and corrects several additional citation and numerical discrepancies uncovered during direct verification of all 15 primary sources.

---

## Response to Reviewer Request 1 (Elastocaloric Bound & Horizontal-Boundary Loophole)

**Reviewer request**: Derive the elastocaloric bound from a quantitative analysis of the temperature dependence (with noise, background drift, and transition broadening) rather than a hardcoded $5\%$ constant, noting that Extended Data Fig. 1a–d of Li *et al.* (2022) show only $1.0, 1.2, 1.4, 1.6\text{ K}$ and change by about $5\%$ between neighboring temperatures—or withdraw the bound, the claim that the horizontal-boundary loophole is closed, and all thresholds on $K_2$ and $\Delta C_2$ that depend on it.

**Changes made**:
- **Withdrawn**:
  - Removed the hardcoded `delta_frac_lim = 0.05` experimental elastocaloric limit from `verify.py` and `SOLUTION.md`.
  - Withdrew the experimental bounds $r_2 \le 5.26\%$ (horizontal), $r_2 \le 6.86\%$ (arbitrary slope), and $\Delta C_2/(\gamma_n T_2) \le 0.0289\text{--}0.0377$ (Hu 2026) / $\le 0.0184\text{--}0.0240$ (Li 2021).
  - Withdrew the claim that Li *et al.* (2022) closes the horizontal-boundary elastocaloric loophole (now explicitly listed under **What remains open** in `## Which open part`).
  - Withdrew all elastocaloric-derived secondary kurtosis thresholds from `SOLUTION.md` and `verify.py` (old: $K_2 \ge 16.6\text{--}24.8$ horizontal and $K_2 \ge 12.7\text{--}19.1$ arbitrary slope at van Hove; $K_2 \ge 12.5\text{--}14.0$ and $9.6\text{--}10.7$ at $p=-0.05$). All reported experimental $K_2$ thresholds now rest **solely** on the published AC calorimetry upper limit of Li *et al.* (2021) ($\eta \le 5\%$).
- **Retained & generalized**:
  - Retained the model-independent adiabatic Ehrenfest identity and generalized it to include the thermally coupled unstrained-end dilution factor $\alpha_{\rm th} \equiv C_{\rm strain,+}/(C_{\rm strain,+} + C_{\rm unstrained})$ from Hu *et al.* (2026, Eq. 3): $\Delta_2 \eta_{\rm meas} = \frac{\alpha_{\rm th} r_2}{1 + \alpha_{\rm th} r_2}(dT_2/d\varepsilon - \eta_{\rm meas,+})$, verified to max relative error $2.37\times 10^{-9}$ ($\alpha_{\rm th}=1$) and $2.52\times 10^{-9}$ ($\alpha_{\rm th}=0.6$).
  - Added an explicit quantitative diagnostic showing *why* Extended Data Fig. 1a–d of Li *et al.* (2022) cannot establish a bound: at the $5\%$ calorimetry threshold ($\Delta C_1/(\gamma_n T_1) \in [0.80, 1.30]$, $C_+/C_n = 0.55$), the predicted step is $6.78\text{--}10.57\%$ (ideal $\alpha_{\rm th}=1$) or $4.18\text{--}6.62\%$ ($\alpha_{\rm th}=0.6$) for $dT_2/d\varepsilon = 0$, and $5.28\text{--}8.23\%$ (ideal) or $3.26\text{--}5.16\%$ ($\alpha_{\rm th}=0.6$) for an arbitrary smooth slope—comparable to the $\sim 5\%$ smooth drift already present between neighboring $0.2\text{ K}$ isotherms in Extended Data Fig. 1a–d.
  - Replaced the experimental bound with a parametric sensitivity table ($r_2(\epsilon_{\rm ECE}, \alpha_{\rm th})$ for hypothetical calibrated limits $\epsilon_{\rm ECE} \in \{1\%, 2\%, 5\%, 10\%\}$) clearly labeled as a diagnostic for future fixed-strain $T$-sweep analyses.

---

## Response to Reviewer Request 2 (Audit of Røising *et al.*, `arXiv:2209.03896`)

**Reviewer request**: Correct the mis-signed bracket location to Eq. (12) (not Eq. 13); recognize that `2209.03896`'s numerical results come from minimizing Eq. (8) with Eqs. (9)–(11), so this misprint does not support claiming their conclusion depends on it; and correct the $50\text{ mK}$ smearing test to Fig. 16 (not Fig. 14), where the jump is described as resolvable at least for some strain values.

**Changes made**:
- **Equation numbers corrected**: Changed `Eq. (13)` $\to$ **Eq. (12)** for the mis-signed bracket (`+\beta_{ab}` for `-\beta_{ab}`), and `Eqs. (13)–(14)` $\to$ **Eqs. (12)–(13)** for writing $T_c/T_{\rm TRSB}$ in place of $T_{c1}/T_{c2}$ under the linearized-$\alpha$ assumption.
- **Scope of misprint corrected**: Withdrew the claim that Røising *et al.*'s conclusions or numerical results depend on the Eq. (12) misprint. Explicitly documented and numerically verified in `verify.py` (`[2f](1)`) that minimizing Eq. (8) via Eqs. (B13)–(B14) with Eqs. (9)–(11) and Eq. (A6) (as stated in `2209.03896` Sec. III B and Figs. 7–8) has **no sign error** and produces a strictly positive jump ($\eta_{\rm GL} = +5.47\%$ vs. exact BCS $4.55\%$ on our normalized $p=-0.05$ harmonic $s'+id_{xy}$ proxy).
- **Balanced GL-vs-BCS comparison**: Expanded `[2f](2)` to document *both* competing errors of constant-$\beta(T_{c1})$ GL at large splitting $T_2 \ll T_1$: primary-gap overshoot ($+45.6\%$ at $1.18/2.20$, $+80.9\%$ at $1.20/3.50$ on isotropic gaps, suppressing $\mathcal{I}(z)$ by $3.35\times$ and $47.32\times$) AND omission of the low-$T$ growth of $\beta(T) \propto T^{-2}$, which inflates the slope factor $B_{\rm GL}$ and causes direct Eq. (8)–(11) GL to *overestimate* $\eta$ on nodal three-band $d+ig$ ($2.59\times$ at $p=-0.05$: $27.30\%$ vs. BCS $10.54\%$; $3.17\times$ at $p=-0.075$: $14.85\%$ vs. BCS $4.68\%$). Also updated bare $T_{c2}^{\rm GL}$ on our $p=-0.05$ harmonic proxy from `2.05 K` (the exact BCS value `2.050 K`) to distinguish `T_{c2}^{GL} = 2.080 K` vs. BCS `2.050 K`.
- **Figure number and quotation corrected**: Changed `Fig. 14` $\to$ **Fig. 16** for the $\sigma = 50\text{ mK}$ smearing test (noting Fig. 14 is the zero-strain band-resolved gap redistribution plot), and quoted verbatim that Røising *et al.* describe the second jump in Fig. 16 as resolvable *"for both the $s'+id_{xy}$ and the $d_{x^2-y^2}+ig_{xy(x^2-y^2)}$ order parameters, at least for some strain values"* (visibly $p=-0.02, -0.03$ in Fig. 16(a), where realistic broadening from Li *et al.* 2021 is $\sigma_\mu = 21.6\text{--}22.0\text{ mK}$).

---

## Response to Reviewer Request 3 (Bare-$T_{c2}$ Cap as Explicit Model Assumption)

**Reviewer request**: Justify the cap on bare $T_{c2}$ ($1.4\text{--}1.5\text{ K}$) or state it explicitly as a model assumption, noting that mirror symmetry makes the partner vanish on the van Hove line but does not fix how its pairing interaction changes with strain; limit the conclusions resting on this cap (including the statement that no smooth bulk harmonic can satisfy the bound) strictly to the model actually computed.

**Changes made**:
- **Explicit model assumption**: Stated prominently in `## Result`, `## Which open part`, `## Derivation` (Sec. 2.3), and `## Comparison with known results` that $T_{c2}(\varepsilon) \le 1.4\text{--}1.5\text{ K}$ is a **fixed-interaction (non-increasing $V_2(\varepsilon)$) model assumption**. Clarified explicitly that $M_x$ mirror symmetry keeps the bare DOS pairing weight $N(\varepsilon)\langle f_2^2\rangle_{\rm FS}$ flat to $\pm 1.2\%$ up to $p = -0.075$, but does **not** constrain how the microscopic pairing interaction $V_2(\varepsilon)$ evolves with $[100]$ strain.
- **Narrowed claims**: Replaced the previous unqualified statement *"incompatible with any smooth bulk harmonic"* (and removed *"violating mirror symmetry"* in the `2209.03896` audit) with conclusions strictly scoped to the computed fixed-interaction weak-coupling model ($T_{c2} \le 1.4\text{--}1.5\text{ K}$): within this model class, satisfying the $5\%$ calorimetry bound requires $K_2 \ge 7.9\text{--}12.0$ ($T_{c2} \le 1.5\text{ K}$) or $11.1\text{--}17.3$ ($T_{c2} \le 1.4\text{ K}$), corresponding to $f_{\rm eff} \equiv 1/K_2 \le 5.8\text{--}12.6\%$, which excludes smooth three-band lattice harmonics ($K_2 \in [1.27, 2.69]$).
- **Added parametric relaxation over bare $T_{c2}$** (`verify.py` `[2d]` and `SOLUTION.md` Sec. 2.3 table): Quantified explicitly what happens when $V_2(\varepsilon)$ is allowed to increase with strain at van Hove ($T_1 = 3.5\text{ K}, T_2 = 1.2\text{ K}$):
  - Scanned bare $T_{c2} \in [1.30, 2.50]\text{ K}$, showing $K_{2,\min}(\eta \le 5\%)$ drops to $2.5$ at $T_{c2} = 1.846\text{--}1.917\text{ K}$ and to $2.0$ at $T_{c2} = 1.913\text{--}1.972\text{ K}$, while the universal bound vanishes at $T_{c2}^{\rm crit} = 2.839, 3.036, 3.351\text{ K}$ (for $\Delta C_1/(\gamma_n T_1) = 0.80, 1.00, 1.30$).
  - Computed the weak-coupling pairing-interaction increase $\Delta V_2/V_2(0)$ needed to raise bare $T_{c2}$ from $1.40\text{ K}$ to $1.90\text{--}3.09\text{ K}$ at fixed DOS weight: $+5.6\text{--}15.9\%$ ($\omega_c = 400\text{ K}$) to $+7.5\text{--}22.0\%$ ($\omega_c = 100\text{ K}$), explicitly recognizing this as an open weak-coupling loophole (subject to fine-tuning $V_2(\varepsilon)$ against primary-gap repulsion so $T_2(\varepsilon)$ remains nearly horizontal).

---

## Additional Direct-Source Accuracy Corrections

During full verification of all 15 primary sources, we caught and fixed five additional minor inaccuracies from the prior submission:
1. **Hydrostatic $dT_{\rm TRSB}/dP$ slope (Sec. 3.4 & `verify.py` `[3d]`)**: Corrected the upper hydrostatic slope from `-0.43 K/GPa` (which mistakenly used $T_{\rm BTRS}(0) = 1.5\text{ K}$ instead of batch C171's $1.27(3)\text{ K}$ in `arXiv:2512.24585`) to the verified published values $-0.29(5)\text{ K/GPa}$ (Grinenko *et al.* Nat. Commun. **12**, 3920 (2021), `arXiv:2103.03600`, newly opened and added to `## Sources`) and $-0.263(36)\text{ K/GPa}$ (`arXiv:2512.24585`, $1.27(3) \to 0.91(4)\text{ K}$ at $1.37(3)\text{ GPa}$). The predicted pure-volume $[100]$ drift updates from `-0.068 to -0.133 K/GPa` to `-0.081 to -0.090 K/GPa` ($1\sigma$ band `-0.068 to -0.105 K/GPa`), consistent within $1.15\sigma$ (old: $0.9\sigma$) of Grinenko *et al.* (2021, `arXiv:2001.08152`) Samples C $\to$ F ($-0.266 \pm 0.152\text{ K/GPa}$).
2. **Li *et al.* (2021) SI equation reference**: Updated `Li et al. (2021, Eq. S6)` $\to$ `Li et al. (2021, arXiv:2103.02295, SI Appendix "Strain inhomogeneity", Eq. (S4))` matching the arXiv TeX numbering directly.
3. **Bibliographic fixes in `## Sources`**:
   - Palle *et al.* (2023): corrected article number `094508` $\to$ `094516` (`Phys. Rev. B 108, 094516 (2023)`).
   - Mattoni *et al.* (2026): corrected third author `M. S. Ikeda` $\to$ `A. Ikeda` (Atsutoshi Ikeda).
   - Y. Li *et al.* (2026): updated title to published arXiv/journal title *"Origins of spontaneous magnetic fields in $\text{Sr}_2\text{RuO}_4$"*.
   - Added opened source Grinenko *et al.* Nat. Commun. **12**, 3920 (2021) (`arXiv:2103.03600`), and updated GitHub issue comparison to cite `#8236` and `#11791`.
4. **Terminology audit**: Removed unqualified uses of `"exact"` (replacing with `"closed-form"`, `"analytical"`, `"model-independent"`, `"certified"`, etc.) and ensured `"first-principles"` and `"definitive"` do not appear anywhere in `SOLUTION.md`.
5. **Tight-binding SOC notation**: Clarified that the off-diagonal SOC element $\lambda/2 = 22.5\text{ meV}$ corresponds to `2209.03896` Table II's $\lambda = 45\text{ meV}$ under the standard $\lambda\mathbf{L}\cdot\mathbf{S} = (\lambda/2)\mathbf{L}\cdot\boldsymbol{\sigma}$ convention, reproducing the closed $p=0$ Fermi surface of `2209.03896` Fig. 3 and its Lifshitz crossing $p_{\rm vH} = -0.07685$ vs. $-0.076$.
