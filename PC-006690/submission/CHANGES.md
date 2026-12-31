# Changes Addressing Reviewer Requests on Issue #11971 (PC-006690)

This revision directly addresses all three numbered reviewer requests from Issue `#11971` (Comment 2, `pc-intake:revision-1`), updating `SOLUTION.md` and `verify.py`.

---

## Request 1: Actual Measured Operators, Boosted Kinematics, and Joint $(A, J, D)$ Finite-Volume Correction

**Reviewer request:**
> "Please compute the finite-volume correction for the operators and kinematics that were actually measured, or withdraw the corrected D(0) values: in arXiv:2310.08484 Eqs. (27)-(28) the tau1 irrep includes T44 and tau3 includes T14, T24 and T34, and D is obtained from a joint A, J, D fit over boosted momenta, whereas your irrep check uses T11+T22-2T33 and T12 only and the bins are corrected with a Breit-frame spatial-trace ratio (at m=(1,1,0) your own table gives -0.113 for the trace against -0.225 and -0.076 for your two projections)."

**How addressed:**
1. **Derived and implemented full 4D covariant $\mathcal{O}(p^3)+\mathcal{O}(p^4)$ ($c_1, c_2, c_3$) boosted-frame finite-volume BChPT** for all ten spacetime EMT components $\Delta_L T^{\mu\nu}(p, p'; L)$ (including Euclidean $T_{44} \leftrightarrow T^{00}$ in $\tau_1^{(3)}$ and $T_{j4} \leftrightarrow -i T_{0j}$ in $\tau_3^{(6)}$), arbitrary boosted on-shell four-momenta $(p, p')$, all four spin channels $(s, s')$, and the exact finite-volume LSZ pole-residue and rest-mass ($m_{N,L} = 0.9040\text{ GeV}$) subtraction.
   - Verified **10/10** exact matches to all printed kinematic coefficients $(t, K^A, K^B, K^D)$ on `testbumps_irrep1.pdf` and `testbumps_irrep2.pdf` of arXiv:2310.08484 using Eqs. (27)–(28) and $a m_N = 0.4169$.
   - Verified the exact 4D boosted off-forward Ward–Takahashi identities ($\mathcal{O}(p^3)$ residual $1.69\times 10^{-10}$; $\mathcal{O}(p^4)$ $c_1, c_2, c_3$ individually $1.02\times 10^{-16}, 1.50\times 10^{-18}, 3.14\times 10^{-18}$, including the spin-dependent $c_2$ tadpole derived directly from the spin-connection variation in arXiv:2006.05890 Eq. (11)), exact 48-element $O_h$ spinor-Lorentz orbit covariance ($1.63\times 10^{-11}$), pure scalar mass-shift cancellation ($7.58\times 10^{-11}$), and the **boosted anisotropic Virial theorem** at $\vec{p} = \frac{2\pi}{L}(1,0,-1)$ ($\Delta_L E(\vec{p}) = +1.3180\text{ MeV}$, $-22.3\%$ vs. rest $+1.6960\text{ MeV}$; $\Delta_L T^{11,33}/(2E) = +1.9470\text{ MeV}$, $-34.3\%$ vs. $+2.9643\text{ MeV}$; $\Delta_L T^{22}/(2E) = +2.5499\text{ MeV}$, $-14.0\%$, matching $-L_i \partial_{L_i}\Delta_L E(\vec{p}; \vec{L})$ to $<10^{-6}\text{ MeV}$; $\Delta_L T^{0i}_{\mathrm{fwd}} = 0$).
2. **Computed actual-operator joint-$(A, J, D)$ FV shifts across all 301 unique $O_h$ boosted orbits enforcing the actual arXiv:2310.08484 two-point momentum cut $|\vec{p}|^2, |\vec{p}'|^2 \le 10(2\pi/L)^2$**, covering **all 33 connected bins** ($Q^2 \le 2.00\text{ GeV}^2$, 175 orbits) and **gluon/disconnected Bins 0–10** ($Q^2 \le 0.48\text{ GeV}^2$, 198 orbits):
   - **Connected Bin 0 ($Q^2 = 0.0724\text{ GeV}^2$, Yao LECs)**: $\tau_1 = -0.2415$, $\tau_3 = -0.0350$ ($6.9\times$ smaller because spatial off-diagonal $\tau_3^{(6)}$ has $K^D = 0$ at $|\vec{\Delta}|^2 = 1$, leaving only boosted $T_{j4}$), combined OLS $= -0.2089$ ($c$-bin uniform $-0.2220$; Siemens $-0.1879$) vs. previous Breit-frame spatial trace $-0.2852$ (Virial pole $-0.2743$ at $m_{N,L}$).
   - **Gluon/disconnected Bin 0 (Yao LECs)**: $\tau_1 = -0.2310$, $\tau_3 = -0.0167$ ($13.8\times$ smaller), combined OLS $= -0.1893$ ($c$-bin uniform $-0.2198$; Siemens $-0.1706$), agreeing closely with connected kinematics across Bins 0–10 ($0.60\text{--}0.82\times$ the Virial pole) and matching published $Q^2$ bin centers to $\sim 0.0002\text{--}0.003\text{ GeV}^2$.
   - **Breit-frame cross-check with Eqs. (27)–(28)**: At $(1,1,0)$, exact 4D Eqs. (27)–(28) gives $\tau_1 = -0.2357$, $\tau_3 = -0.0710$, combined $= -0.1122$ (cf. HB trace $-0.1130$).
3. **Withdrew the earlier Breit-frame-corrected $D(0) = -3.60 \pm 0.60$ and $+0.183 \pm 0.031_{\mathrm{FV}}$ shift**, replacing it with the actual boosted-operator envelope across all connected (exact 33-bin) and gluon, $\tau_1$/$\tau_3$/combined, $c$-bin weighting, Yao/Siemens, and high-$Q^2$ ($Q^2 > 0.5\text{ GeV}^2$) chiral-tail-damping variants:
   - Combined $\tau_1+\tau_3$ shift on $z(k=2, t_{\max}=4.0)$: $[+0.1093, +0.1406]$ (full single-irrep/weighting/tail-damping envelope $[+0.0843, +0.2001]$), adopted as $\Delta_{\mathrm{FV}} D(0) = +0.1250 \pm 0.0751_{\mathrm{FV}}$ (and $+0.1304 \pm 0.0821_{\mathrm{FV}}$ on $z(k=2, t_{\max}=2.0)$). Because arXiv:2310.08484 does not release $\mathrm{Cov}(\mathbf{ME}_t)$, we state explicitly that a unique bin-by-bin correction is not uniquely fixed from published data, and also report the **chiral-only benchmark with no FV subtraction** ($-3.577$) right alongside the boosted-FV-adjusted baseline ($-3.451$).
4. **Updated the ETMC (`arXiv:2607.20337`) forecasts using actual rest-sink ($\vec{p}' = \mathbf{0}$) Eqs. (27)–(28) joint-$(A, J, D)$ calculations**: Because ETMC uses $\vec{p}' = \mathbf{0}$ for connected 3pt functions, the full Casimir–Virial enhancement survives without boost damping: $\Delta_L D(1,0,0) = -0.2239$ (`B64`), $-0.1860$ (`C80`), $-0.1771$ (`D96`), $-0.1840$ (`E112`) for Yao LECs ($-0.2023$ to $-0.1608$ Siemens; $\Delta_L A \le +0.0038$, $\Delta_L J \le +0.0010$), with strong $(1,1,0)$ irrep splitting (`B64`: $\tau_1 = -0.2101$, $\tau_3 = -0.0661$).

---

## Request 2: Withdrawal of the $>55\%$ Threshold-Subtraction Claim and Revision of $\sigma_{t\to 0}$

**Reviewer request:**
> "Please revise the claim that the threshold-subtracted z-expansion cuts the extrapolation bias by more than 55% and the t->0 uncertainty based on it: the subtraction shifts D(0) by a fixed -0.089 whatever the data, much of the quoted gain comes from changing t_max from 4 to 2 GeV^2, your dispersive test curves contain the spectral function being subtracted, and for a tripole-shaped truth with Lambda = 1.0 GeV (close to your own tripole fit) the subtraction makes the bias larger."

**How addressed:**
1. **Explicitly withdrew** the $>55\%$ bias-reduction claim and the narrow $\pm 0.143_{t\to 0}$ systematic uncertainty.
2. **Proved and verified the exact data-independent linearity shift** $\Delta_{\mathrm{sub}} = d(0) - \mathbf{w}_0^T \mathbf{d}$: $-0.089075$ for $(\Lambda_{\mathrm{cut}} = 0.65\text{ GeV}, t_{\max} = 2.0\text{ GeV}^2)$, $-0.149228$ for $(0.55, 2.0)$, $+0.034788$ for $(0.75, 2.0)$, and $-0.139281$ for $(0.65, 4.0)$.
3. **Explicitly separated $t_{\max}: 4.0 \to 2.0\text{ GeV}^2$ from ChPT subtraction**: On `Disp-ChPT Soft (-3.40)`, changing $t_{\max}$ alone shifts the noiseless bias from $+0.338$ to $+0.232$ ($-0.106$, or **$54.3\%$** of the total $-0.195$ change), while ChPT(0.65) subtraction contributes only the fixed $-0.089$ ($+0.232 \to +0.143$).
4. **Expanded the benchmark to 14 diverse ground truths (including non-ChPT resonance dispersive curves, meson-dominance models, dipole, four tripoles, quadpole, and exact $z(k=2)$) plus 500-trial noisy Monte Carlo on 3 contrasting truths** (`Disp-ChPT Soft (-3.40)`, `Tripole L=1.00 (-2.70)`, and `Non-ChPT ResDisp (-3.40)`):
   - Showed explicitly that ChPT(0.65) subtraction **worsens** the bias on **9/14 truths**, including **`Tripole L=1.00 (-2.70)`** (noiseless bias `-0.396` for `z2(4.0)` $\to$ `-0.489` for `z2(2.0)` $\to$ **`-0.579`** for `ChPT(0.65)+z2(2.0)`; noisy MC RMSE degrading `0.662 -> 0.745 -> 0.805` and $1\sigma$ coverage dropping `56.4% -> 52.4% -> 47.8%`).
5. **Switched primary estimator to plain unconstrained $z(k=2, t_{\max}=4.0)$** (matching arXiv:2310.08484 Table I and giving the most balanced minimax bias across dispersive $+0.338$ and tripole $\Lambda=1.0\text{ GeV}$ $-0.396$) and **increased the $t \to 0$ systematic uncertainty by $3\times$ from $\pm 0.143$ to $\pm 0.432_{t\to 0}$** (the 5-ansatz fit half-spread across Tripole $-2.692$ through ChPT+$z$ $-3.557$; $\pm 0.489$ for the `z(k=2, tmax=2.0)` variant).

---

## Request 3: Uncorrelated-Bin Disclosure in Headline Result and Correlated Audit of the Single-Irrep Offset

**Reviewer request:**
> "Please state with the headline result that +-0.60 assumes uncorrelated bins (your own correlated tests give a statistical error of 0.81 to 0.88 instead of 0.58), and either support the -3.75 sigma irrep difference with a treatment of bin correlations or withdraw the statement that it isolates and confirms a discretization or renormalization effect."

**How addressed:**
1. **Prominent headline disclosure of uncorrelated vs. correlated-bin statistical errors**:
   - The headline result in `SOLUTION.md` (`## Result`) now explicitly labels the diagonal-covariance error as assuming uncorrelated $t$-bins and reports all three statistical error scales side by side:
     - Primary baseline (`z(k=2, tmax=4.0)`):
       $$D(0) = -3.451 \pm 0.542_{\mathrm{stat,uncorr}}\,[\text{pub.\ full-cov: } 0.580;\text{ corr.\ }\rho_0=0.3\text{--}0.5\text{: } 0.763\text{--}0.830] \pm 0.432_{t\to 0} \pm 0.075_{\mathrm{FV}} \pm 0.064_\chi$$
       giving combined uncertainties **`-3.45 ± 0.70` (uncorrelated bins)**, **`-3.45 ± 0.73` (published full-covariance stat)**, and **`-3.45 ± (0.88–0.94)` (correlated-bin stress test)**.
     - Variant (`z(k=2, tmax=2.0)`): explicitly lists **`±0.577` (uncorrelated)** vs. **`±0.811–0.884` (correlated $\rho_0 = 0.3\text{--}0.5$)**, yielding `-3.56 ± 0.76` (uncorr) $\mid$ `±(0.95–1.02)` (corr).
   - Added an explicit calibration table of $\rho_{ij} = \rho_0 e^{-|Q_i^2-Q_j^2|/\ell}$ against arXiv:2310.08484 Table I/III's published full-covariance $D_{\mathrm{tot}}, D_g, D_q$ uncertainties and $\chi^2/\mathrm{dof}$.
2. **Withdrew the claim that the $-3.75\sigma$ irrep difference isolates and confirms a discretization or renormalization effect**, and added a full correlated audit across all 33 bins and the FV-free $Q^2 \ge 1.0\text{ GeV}^2$ subset (13 bins):
   - Incorporating only the known 100%-bin-correlated RI-MOM renormalization-matrix uncertainties from arXiv:2310.08484 Eq. (42) ($\tau_1^{(3)}: 1.056(27), 0.067(71), -0.169(22), 1.68(18)$; $\tau_3^{(6)}: 1.039(28), 0.081(19), -0.180(23), 1.625(48)$) via exact positive-definite variance decomposition $\Sigma = (\sigma_{\mathrm{stat}}\sigma_{\mathrm{stat}}^T \odot R_{\mathrm{bin}}) + C_R$ lowers all-bin $D_q$ significance from $-3.75\sigma$ to $-3.36\sigma$ (GLS; $D_{\mathrm{tot}}$: $-3.49\sigma \to -2.86\sigma$).
   - Adding moderate bin-to-bin correlations ($\rho_{\mathrm{bin}} \in [0.2, 0.5]$, $\ell \in [0.3, 0.5]\text{ GeV}^2$, $\rho_{\mathrm{irrep}} = 0$) drops all-bin $D_q$ significance to **`-2.16` to `-2.51 sigma`** (GLS; `-2.30 sigma` at $\rho_{\mathrm{bin}}=0.3, \ell=0.3$ plus Eq. (42) $R$-corr) and **`-1.62` to `-2.56 sigma`** (diagonal-weighted mean), and to **`-1.46 sigma`** for long-range $\ell = 10\text{ GeV}^2$.
   - At $Q^2 \ge 1.0\text{ GeV}^2$ (13 bins), significance drops from $-2.21\sigma$ ($D_q$) / $-2.31\sigma$ ($D_{\mathrm{tot}}$) to **`-1.65` to `-1.82 sigma`** (GLS; **`-1.15` to `-1.66 sigma`** diag-wt) for $D_q$ and **`-1.93` to `-2.06 sigma`** (GLS; **`-1.20` to `-1.73 sigma`** diag-wt) for $D_{\mathrm{tot}}$.
   - Quantified the competing effect of unknown positive cross-irrep correlation $\rho_{\mathrm{irrep}} > 0$ from shared gauge configurations ($-2.89\sigma$ to $-3.46\sigma$ for all-bin $D_q$ at $\rho_{\mathrm{bin}}=0.3, \rho_{\mathrm{irrep}}=0.3\text{--}0.5$), concluding that the offset is suggestive rather than statistically confirmed without the unpublished joint covariance matrix.

---

## Additional Quality & Verification Updates
- Removed two uninspected references (`arXiv:1810.07589`, `arXiv:1908.10706`) from `## Sources` and added `arXiv:2307.11707` (directly inspected for Eqs. (27)–(28) and $\mathbb{RK}_t$ operator/kinematic conventions), ensuring every listed source was directly downloaded and read in full, and verified all cited equation numbers directly against the downloaded arXiv LaTeX sources (`2006.05890` Eq. (11), `2310.08484` Eqs. (27)–(28), (32), and (42), `2602.19267` Eq. (19)).
- Updated `## Comparison with known results` to reference Issue `#11971` and revised all table entries to match the new numbers.
- Verified `verify.py` offline from `/tmp` with `python3 -W error verify.py`: exit code `0`, zero warnings, runtime `62.21 s` (`< 90 s`), stdlib + `numpy` + `scipy` only, zero external file reads, and 100% verbatim stdout match in `SOLUTION.md`.
