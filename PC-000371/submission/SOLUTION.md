# Quantitative Bounds, Phase-Formula Audits, and Non-Perturbative Speckle Analysis of the $^{133}\text{Cs}$–$^{87}\text{Rb}$ Recoil $\alpha$ Discrepancy (PC-000371)

## Result

We establish five quantitative advances constraining the $>5\sigma$ discrepancy between the UC Berkeley $^{133}\text{Cs}$ (Parker *et al.*, 2018) and LKB Paris $^{87}\text{Rb}$ (Morel *et al.*, 2020) atom-interferometry determinations of the fine-structure constant $\alpha$, verified deterministically in `< 2 s` by [verify.py](file:///workspace/submission/PC-000371/verify.py):

1. **Post-2024 QED-Resolved Covariance-Propagated Tension Decomposition:** Propagating the full CODATA 2022 / AME2020 covariance (cancellation of shared $R_\infty$ and $A_r(e)$, mass correlation $r(A_r(^{87}\text{Rb}), A_r(^{133}\text{Cs})) = +0.1032$) gives
   $$\alpha^{-1}(\text{Rb-20}) = 137.035\,999\,205\,19(1104), \qquad \alpha^{-1}(\text{Cs-18}) = 137.035\,999\,045\,47(2777),$$
   $$\Delta\alpha^{-1} = \alpha^{-1}(\text{Rb-20}) - \alpha^{-1}(\text{Cs-18}) = 159.718(29.754)\times 10^{-9}\quad (5.368\sigma),$$
   corresponding to $(\alpha_{\rm Cs} - \alpha_{\rm Rb})/\alpha = +1.1655(2171)\ \text{ppb}$ and $((h/m_u)_{\rm Cs} - (h/m_u)_{\rm Rb})/(h/m_u) = +2.3310(4342)\ \text{ppb}$. Reconciling the two recoil values via the $^{133}\text{Cs}/^{87}\text{Rb}$ mass ratio alone requires a $-2.331\ \text{ppb}$ ($24.9\sigma$) shift ($288.6\ \text{eV}$ in $^{133}\text{Cs}$ or $188.7\ \text{eV}$ in $^{87}\text{Rb}$). Combining Volkov (2024) and the Aoyama–Hayakawa–Hirayama–Nio (AHHN, 2025) Set V VEGAS resolution yields the consensus 5-loop QED coefficient $A_1^{(10)} = 5.885(54)$, which converts Fan *et al.* (2023) $a_e$ to $\alpha^{-1}(a_e) = 137.035\,999\,1595(155)$ — placing $a_e$ in **$+2.41\sigma$ tension with Rb-20** (sharpened from $+2.04\sigma$ under AHKN 2019) and **$+3.59\sigma$ tension with Cs-18** ($+1.99\sigma$ and $+3.66\sigma$ with lattice-QCD LO-HVP). Any BSM shift $\Delta a_e$ cannot reconcile Cs-18 with Rb-20 because both recoil determinations are QED-independent.
2. **Path-Integral & 60-Digit Finite-$c$ Audits (Identifying Three Printed Errors in Parker 2018):**
   - *Five-pulse wavevector formula (Parker 2018 Supp. Sec. 3, Supp. p. 6 / arXiv PDF p. 21):* Path-integral differentiation shows $\partial\Phi/\partial(\delta k_1/k) = 0$ identically, cancellation of all $T_1', T_2'$ terms when $\delta k_3 = \delta k_4$, and linear-in-$T$ slope weights at $(n=5, N=125)$ of $0.00\%$ (Pulse 1), $0.96\%$ (Pulse 2), $48.08\%$ (Bloch), $0.96\%$ (Pulse 3), and $50.00\%$ (Pulse 4). Parker's printed Supp. p. 6 formula leaves a non-cancelling uniform-$\delta k$ residual of $-16 n N \omega_r T_2'(\delta k/k)$ ($-9.0\%$ of $2\Phi_0$ at $T=80\ \text{ms}, T_2'=15\ \text{ms}$). Evaluated on Parker's Fig. S4 apodized beam with ballistic cloud expansion, this error biases a linear-in-$T$ slope fit by only $-0.0077$ to $-0.0415\ \text{ppb}$ (whereas single-$T$ division at $T=80\ \text{ms}$ would shift $\alpha$ by $-0.116$ to $-0.771\ \text{ppb}$).
   - *Gravity-gradient formula (Parker 2018 Supp. Sec. 4A, Supp. p. 9 / arXiv PDF p. 24):* $O(\gamma)$ path integration confirms the $n^2$ and $nN$ brackets of Zhong *et al.* (2020, `arXiv:1901.03487`) **Eq. (6)** (within the phase expression of **Eq. (5)**) to relative error $4.31\times 10^{-8}$, and shows Parker Supp. p. 9 omits $3TT_1' + 6T_1'T_2'$ in the $n^2$ bracket ($+0.2117\ \text{ppb}$ error at $N=0$, dropping to $+0.0081\ \text{ppb}$ at $N=125$ and $+0.0052\ \text{ppb}$ at $N=200$, negligible).
   - *60-digit retarded-phase / relativistic-action audit:* Reproduces Parker Sec. 10 $\Phi_{\delta k}$ ($+4.190858\ \text{ppb}$ in $h/m$, $-0.058749\ \text{ppb}$ pure $\omega_m/c$) and Sec. 15 Doppler ($-6.671282\ \text{ppb}$ at $v_0 = 2\ \text{m/s}$), bounds dual-Bloch shift ($+4.5\times 10^{-9}\ \text{ppb}$), mirror-height invariance ($-7.4\times 10^{-7}\ \text{ppb}$), and $v^4/(8c^2)$ action ($-3.2\times 10^{-8}\ \text{ppb}$). For Morel (2020), even with asymmetric atomic-elevator velocities ($v_0(+1)=-8.0\ \text{m/s}$, $v_0(-1)=-1.5\ \text{m/s}$), all $O(v_0/c)$ and $O(\beta/c)$ terms cancel in Eq. (3) to $+0.039258\ \text{ppb}$ in $h/m$ ($+0.019629\ \text{ppb}$ in $\alpha$), reducing to $+1.01\times 10^{-6}\ \text{ppb}$ once the $15\ \text{kHz}$ zero-velocity Raman recoil shift $2v_r/c$ is included in $k_R$.
3. **Non-Perturbative Paraxial Speckle Identity, Restricted Sign Conditions, & Bounded Sensitivity Analysis:** For any smooth non-vanishing scalar paraxial field $E = A e^{i\phi}$ ($I = A^2$) on a periodic or localized transverse domain and any smooth weighting $P(I)\ge 0$, integration by parts yields two equivalent forms of the exact identity
   $$\langle P(I)\,\delta k_{\rm rel}\rangle = -\frac{1}{k^2}\left\langle I P'(I)|\nabla_\perp\ln A|^2\right\rangle + \frac{1}{2k^2}\left\langle P(I)\left(|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2\right)\right\rangle = \frac{1}{k^2}\left\langle\left(\frac{1}{2}P(I) - I P'(I)\right)|\nabla_\perp\ln A|^2\right\rangle - \frac{1}{2k^2}\left\langle P(I)|\nabla_\perp\phi|^2\right\rangle$$
   (verified via 2D FFT paraxial Helmholtz propagation to relative error $1.5\times 10^{-16}\text{--}1.3\times 10^{-6}$). Equal unweighted means $\langle|\nabla_\perp\ln A|^2\rangle = \langle|\nabla_\perp\phi|^2\rangle$ do **not** eliminate the $P(I)$-weighted second term (verified by a periodic 1D counterexample with $P = I^{0.05}$ yielding $\langle P\,\delta k\rangle/\langle P\rangle = +3.3339$). Restricting the sign claim and bounding the second term explicitly gives:
   - **Parker (2018) Bloch-selected speckle:** $\langle P\,\delta k_{\rm rel}\rangle \le 0$ (opposite sign to $\alpha_{\rm Cs} > \alpha_{\rm Rb}$) holds **unconditionally** (no field assumptions) whenever $I P'(I)/P(I) \ge 1/2$ across the field support — satisfied by Parker's pure Landau–Zener Floquet survival $P_{125}(U_0)$ for all $U_0 \le 14.58\,E_r$ ($P_{125} \le 0.9497$), covering Parker's $I_c = 0.85 \pm 0.05\,I_0$ ($U_0 \approx 13.0 \pm 0.8\,E_r$) regime — and **in expectation for any monotonic $P'(I)\ge 0$** (even $P = I^{0.05}$ or saturated plateaus) for a uniform carrier plus stationary, zero-mean, zero-tilt circularly symmetric complex Gaussian (Rician/Rayleigh) speckle, where $\mathbb{E}[|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2 \mid I] \equiv 0$. Dropping *both* conditions (adversarial pure amplitude modulation $\nabla_\perp\phi \equiv 0$ and flat saturated $P' \equiv 0$), the second form of the IBP identity bounds any positive stationary weak-speckle Bloch shift under Parker's CCD limit $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ to $\le +0.0066\ \text{ppb}$ for all $l \ge 15\,\mu\text{m}$ and $\le +0.0535\ \text{ppb}$ at $l = 5\,\mu\text{m}$. We also identify an omitted survival denominator $D = 1 - (I_c/I_0)^{w_0^2/(4\sigma_c^2)}$ ($1/D = 1.52\times$ at $\sigma_c = 0.6\ \text{mm}$, $13.05\times$ at $\sigma_c = 2.2\ \text{mm}$) in Parker Supp. p. 7's analytic formula.
   - **Morel (2020) Bloch-selected speckle (re-analysis — NOT an independent confirmation):** Because Morel's Extended Data Fig. 4b plots *relative* atom number normalized to $1.0$ at $I/I_{\max}=1.0$ (where the $40\%$ atom loss at $50\%$ intensity gives $N(0.5)/N(1.0) = 0.60$ and the standard operating condition $I/I_{\max}=0.90$ corresponds to $r_{0.9} \equiv N(0.9)/N(1.0) \approx 0.96\text{--}0.975$) without reporting the absolute maximum survival $\eta_{\max} \le 1$, uniform-beam Bade–Stein differential scaling from Morel's own $-1.0\ \text{ppb}$ ($h/m$) reduced-intensity test spans $-0.0843$ to $-0.0384\ \text{ppb}$ in $\alpha$ at $\eta_{\max}=1$ ($r_{0.9}\in[0.95,0.98]$), but widens to $-0.426\ \text{ppb}$ ($\eta_{\max}=0.80$) and $-1.161\ \text{ppb}$ ($\eta_{\max}=0.50$). However, modeling the gradual loss across $I/I_{\max}\in[0.5,1.0]$ as a radially varying Gaussian beam + cloud uses the normalization-invariant identity $S_{\rm Bloch}(I_0) = d\ln N_{\rm rel}/d\ln I_0$ (independent of $\eta_{\max}$), yielding operating-point shifts of $[-0.353, -0.052]\ \text{ppb}$ (multiplicative speckle) or $[-0.149, -0.028]\ \text{ppb}$ (additive speckle) across $r_{0.9}\in[0.95, 0.98]$ ($[-0.191, -0.028]\ \text{ppb}$ for $r_{0.9}\ge 0.96$). Independently, our Floquet calculation shows Morel's Config D ($N_B=250, \tau_{\rm osc}=24\,\mu\text{s}$) lowers the $50\%$ Landau–Zener threshold to $U_c(D)=15.13\,E_r$ vs. $U_c(A)=21.97\,E_r$ ($0.689\times$), predicting a $33\text{--}71\%$ reduction of any Bloch-selected speckle bias between Config A and Config D ($0.38\text{--}0.82\ \text{ppb}$ if a full $-1.166\ \text{ppb}$ bias existed in Config A), which is disfavored by the $\sim 0.15\ \text{ppb}$ agreement across configurations in Morel Fig. 3c.
4. **30-State Multi-Port $n=5$ Bragg TDSE — Identification & Bound of the Sub-Filter Pulse-4 Overdrive Speckle Channel:** 30-state $n=5$ Bragg TDSE propagation (Parker *et al.* 2016 Eq. (3), reproducing Fig. 4 & Table I's $\Omega_{\pi/2} = 7.806\,\omega_r$ at $\tau=14.5\,\mu\text{s}$ vs. published $7.81\,\omega_r$, and the parasitic $n_p=1$ minimum $|p_1|^2 = 8.29\times 10^{-5}$ at $\tau=17.0\,\mu\text{s}$) shows that at Parker's nominal $109\,\mu\text{s}$ width, the Pulse-4 interference contrast weight $W_4(I) = 2|t_4||r_4|$ has steep *negative* logarithmic slope $d\ln W_4/d\ln I = -0.223, -0.713, -1.570$ at $I/I_{\pi/2} = 1.00, 1.02, 1.05$ ($14.2\times$ stronger than Morel's $n=1$ Raman at $1.02\,I_{\pi/2}$). Because Pulse 4 carries $50.0\%$ of the linear-in-$T$ phase slope, under stationary circularly symmetric weak speckle over-driving $I_0/I_{\pi/2} > 1.04$ flips $S_4 = \langle u W_4'\rangle/\langle W_4\rangle$ negative ($S_4 = -1.175$ at $1.10$ for $\sigma_c = 2.2\ \text{mm}$ on the Fig. S4 apodized beam), generating **positive** extra recoil $\delta\alpha/\alpha > 0$ — the *same sign* as $\alpha_{\rm Cs} > \alpha_{\rm Rb}$ — while remaining invisible to Parker's Fig. S5 Bloch-power scan. Using 2D transfer functions for Parker's $5\times 5$ CCD boxcar filter ($31.25\,\mu\text{m}$) and 2D Maxwell–Boltzmann thermal averaging ($v_{\rm th}=5.00\ \text{mm/s}$: $d_{\rm Bloch}=40.0\,\mu\text{m}$ vs. $d_{\rm Bragg}=0.545\,\mu\text{m}$), Parker's filtered CCD bound $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ caps this channel at $\delta\alpha_{\rm Bragg4} \le +0.0467\ \text{ppb}$ (cancelled by Bloch to $+0.0013\ \text{ppb}$ net) for all correlation scales $l \ge 15\,\mu\text{m}$, leaving **only** the sub-filter high-$q$ corner $l \sim 5\text{--}10\,\mu\text{m}$ (where boxcar suppression is $21\text{--}151\times$, Bloch thermal smoothing is $4\text{--}8\times$, and Bragg sees $99.2\text{--}99.8\%$ unsmoothed; up to $+0.99\ \text{ppb}$ gross / $+0.63\ \text{ppb}$ net at $l=5\,\mu\text{m}, I_0/I_{\pi/2}=1.10$ with $\sigma_I \le 0.15\%$) experimentally unconstrained and directly testable via a Pulse-4 intensity scan across $I_4/I_{\pi/2}\in[0.90, 1.15]$.
5. **Open-Boundary Wannier–Stark Floquet Multi-Band Bloch TDSE Audit:** Reproduces Parker Fig. S5 ($P_{125} = 0.2205$ at $U_0=10\,E_r$, $0.7149$ at $12\,E_r$) and Morel Extended Data Fig. 4b's $50\%$-power threshold ($P_{500} = 0.5045$ at $U_0=22\,E_r$, $0.9813$ at $30\,E_r$). Non-adiabatic phase gradients are $d\phi_{\rm WS}/d\ln U_0 = -201.30\ \text{rad}$ (Parker at $10\,E_r$, $+22.6\%$ above Parker Sec. 6's $-164.22\ \text{rad}$ adiabatic estimate) and $-525.29\ \text{rad}$ (Morel at $44\,E_r$ vs. Morel Eq. (5) tight-binding $-471.51\ \text{rad}$, with Mathieu offset $-0.2607\,E_r$), bounding vertical-gradient Bloch light-shift systematics to $\le 0.0013\ \text{ppb}$ (Parker, $10\%$ lattice imbalance at $z_R=35\ \text{m}$) and $\le 0.00021\ \text{ppb}$ tight-binding error ($0.0021\ \text{ppb}$ unaveraged full shift, Morel at $z_R=96.7\ \text{m}$).

## Claim

`partial result`

**Scope and honesty statement:** PC-000371 is an open experimental metrology anomaly ($5.368\sigma$ between Parker *et al.* 2018 and Morel *et al.* 2020). No theoretical reanalysis without new laboratory recoil or atomic-mass measurements can establish which experiment (or whether both) contains an unmeasured hardware fault, nor provide a new measured value of $\alpha$. Accordingly, this submission is explicitly a **partial result**: it delivers restricted non-perturbative paraxial speckle sign theorems and explicit distribution-free bounds, audited phase-formula corrections, 60-digit relativistic kinematic exclusions, Floquet/TDSE systematic bounds, an updated post-AHHN24 tension decomposition, a 12-class quantitative elimination matrix with explicit caveats, and a concrete experimental diagnostic targeting the remaining unconstrained sub-filter Bragg-overdrive window.

## Which open part

We address the theoretical and systematic-analysis part of PC-000371: *identifying which proposed physical mechanisms and published equations can or cannot account for the $+1.1655(2171)\ \text{ppb}$ ($\Delta\alpha/\alpha$) mismatch between the 2018 $^{133}\text{Cs}$ and 2020 $^{87}\text{Rb}$ recoil determinations without violating the experiments' published internal consistency checks, and establishing the post-2024 QED-resolved three-way comparison against the electron magnetic anomaly $a_e$ (Fan et al. 2023).*

What remains open experimentally (as of December 2026) is: (i) an independent sub-$0.1\ \text{ppb}$ recoil determination of $\alpha$ (e.g., Berkeley OSCI $^{133}\text{Cs}$, LKB upgraded $^{87}\text{Rb}$, or single-photon Sr/Yb clock interferometry); (ii) direct high-resolution ($l \lesssim 5\,\mu\text{m}$) wavefront/speckle characterization and Pulse-4 Bragg intensity scans on the Berkeley apparatus, plus full CCD/absolute-efficiency data for Morel (2020); and (iii) an independent sub-$0.05\ \text{ppb}$ Penning-trap re-measurement of $A_r(^{133}\text{Cs})/A_r(^{87}\text{Rb})$.

## Derivation

### 1. Post-2024 Covariance-Propagated Tension Decomposition

Using $\alpha^2 = \frac{2 R_\infty}{c}\frac{A_r(X)}{A_r(e)}\frac{h}{m(X)}$ with CODATA 2022 inputs (Mohr *et al.*, *Rev. Mod. Phys.* **97**, 025002, 2025; `arXiv:2409.03787`, Tables I, XVI, XXIII):
- $h/m(^{87}\text{Rb}) = 4.591\,359\,258\,90(65)\times 10^{-9}\ \text{m}^2\,\text{s}^{-1}$ ($u_r = 1.416\times 10^{-10}$, Morel 2020);
- $h/m(^{133}\text{Cs}) = 3.002\,369\,472\,1(12)\times 10^{-9}\ \text{m}^2\,\text{s}^{-1}$ ($u_r = 3.997\times 10^{-10}$, Parker 2018);
- $A_r(^{87}\text{Rb}) = 86.909\,180\,529\,1(65)$ ($u_r = 7.479\times 10^{-11}$), $A_r(^{133}\text{Cs}) = 132.905\,451\,958\,5(86)$ ($u_r = 6.471\times 10^{-11}$), correlation $r(A_r(^{87}\text{Rb}), A_r(^{133}\text{Cs})) = +0.1032$;
- $A_r(e) = 5.485\,799\,090\,441(97)\times 10^{-4}$ ($u_r = 1.768\times 10^{-11}$), $R_\infty = 10\,973\,731.568\,157(12)\ \text{m}^{-1}$ ($u_r = 1.094\times 10^{-12}$), $c = 299\,792\,458\ \text{m}\,\text{s}^{-1}$ (SI exact).

In the recoil ratio $\alpha(\text{Cs})/\alpha(\text{Rb}) = \sqrt{\frac{A_r(^{133}\text{Cs})\,h/m(^{133}\text{Cs})}{A_r(^{87}\text{Rb})\,h/m(^{87}\text{Rb})}}$, the shared inputs $R_\infty$ and $A_r(e)$ cancel identically, and the positive AME2020 mass correlation reduces the relative variance to
$$u_r^2\!\left(\frac{(h/m_u)_{\rm Cs}}{(h/m_u)_{\rm Rb}}\right) = u_r^2(h/m_{\rm Cs}) + u_r^2(h/m_{\rm Rb}) + u_r^2(A_{r,\rm Cs}) + u_r^2(A_{r,\rm Rb}) - 2 r_{\rm Rb,Cs} u_r(A_{r,\rm Cs}) u_r(A_{r,\rm Rb}),$$
yielding $u_r(\Delta\alpha/\alpha) = 0.2171\ \text{ppb}$ and $\Delta\alpha^{-1} = 159.718(29.754)\times 10^{-9}$ ($5.368\sigma$, vs. $5.345\sigma$ uncorrelated and $5.49\sigma$ with originally published masses). Explaining the $+2.3310\ \text{ppb}$ mismatch in $h/m_u$ purely via $A_r(^{133}\text{Cs})/A_r(^{87}\text{Rb})$ (whose correlated relative uncertainty is $0.0937\ \text{ppb}$) requires a $24.9\sigma$ mass error ($\Delta m c^2 = 288.6\ \text{eV}$ in $^{133}\text{Cs}$ or $188.7\ \text{eV}$ in $^{87}\text{Rb}$).

For $a_e$, inverting $a_e(\alpha) = \sum_{n=1}^5 C_e^{(2n)}(\alpha/\pi)^n + a_e(\text{weak}) + a_e(\text{had})$ against Fan *et al.* (2023) $a_e(\text{exp}) = 1.159\,652\,180\,59(13)\times 10^{-3}$ with CODATA 2022 coefficients (Table XVI: $C_e^{(2)}=0.5$, $C_e^{(4)}=-0.328\,478\,444\,00$, $C_e^{(6)}=1.181\,234\,017$, $C_e^{(8)}=-1.911\,322\,138\,91(88)$, $A_2^{(10)}(m_e/m_\mu)=-0.003\,82(39)$, $a_e(\text{weak})=0.030\,53(23)\times 10^{-12}$, $a_e(\text{had},e^+e^-)=1.693(12)\times 10^{-12}$):
- Volkov (2024, `arXiv:2404.00649`) obtained lepton-loop $-0.9377(35)$ and Set V $6.828(60)$, total $A_1^{(10)} = 5.891(61)$.
- AHHN (`arXiv:2412.06473`, *Phys. Rev. D* **111**, L031902, 2025) traced the $5\sigma$ Set V discrepancy to VEGAS sampling bias in 98 diagrams with one 2nd-order self-energy subdiagram (85 of 98 decreased, summing to $-0.8032(717)$), revising Set V to $6.800(128)$.
- Inverse-variance combination of Set V ($6.8230(543)$) with lepton-loop ($-0.9377(35)$) gives **$A_1^{(10)}[\text{consensus}] = 5.8853(544)$**, lowering the theory uncertainty in $\alpha^{-1}(a_e)$ to $1.51\times 10^{-9}$ (vs. $15.39\times 10^{-9}$ experimental, total $15.46\times 10^{-9}$):

| $A_1^{(10)}$ / HVP Input | $A_1^{(10)}$ | $\alpha^{-1}(a_e, \text{Fan 23})$ | Tension vs. Rb-20 | Tension vs. Cs-18 |
| :--- | :---: | :---: | :---: | :---: |
| AHKN 2019 | $6.737(159)$ | $137.035\,999\,1663(155)$ | $+2.04\sigma$ | $+3.80\sigma$ |
| CODATA 2022 (expanded) | $6.080(160)$ | $137.035\,999\,1610(155)$ | $+2.32\sigma$ | $+3.63\sigma$ |
| Volkov 2024 | $5.891(61)$ | $137.035\,999\,1595(155)$ | $+2.40\sigma$ | $+3.59\sigma$ |
| **AHHN24 + Volkov24 consensus** | **$5.885(54)$** | **$137.035\,999\,1595(155)$** | **$+2.41\sigma$** | **$+3.59\sigma$** |
| Consensus + Lattice HVP ($1.893(62)\times 10^{-12}$) | $5.885(54)$ | $137.035\,999\,1647(170)$ | $+1.99\sigma$ | $+3.66\sigma$ |

### 2. Path-Integral & 60-Digit Relativistic Phase Audits

#### 2.1 Five-Pulse Wavevector Sensitivity (Parker 2018 Supp. Sec. 3, Supp. p. 6 / PDF p. 21)
For the simultaneous conjugate asymmetric Ramsey–Bordé geometry (`U_L`: $[+2nk_1, 0, +2Nk_B, 0, +2nk_4]$, `U_R`: $[0, +2nk_2, +2Nk_B, +2nk_3, 0]$, `L_L`: $[+2nk_1, -2nk_2, -2Nk_B, -2nk_3, 0]$, `L_R`: $[0, 0, -2Nk_B, 0, -2nk_4]$ at times $0, T, T+T_1', T+T_1'+T_2', 2T+T_1'+T_2'$), evaluating the classical action plus laser phase and Storey–Cohen-Tannoudji separation phase $-\bar p(z_L - z_R)$ for $\Phi = \Phi_U - \Phi_L$ gives $\Phi_0 = 16n(n+N)\omega_r T$ and first-order sensitivities (verified by complex-step differentiation to relative error $9.79\times 10^{-16}$):
$$\delta\Phi = 8n^2\omega_r T\frac{\delta k_2}{k} + 16nN\omega_r T\frac{\delta k_B}{k} + \left[8n^2\omega_r T - 8n^2\omega_r(T_1'+T_2') - 16nN\omega_r T_2'\right]\frac{\delta k_3}{k}$$
$$\qquad\quad + \left[16n(n+N)\omega_r T + 8n^2\omega_r(T_1'+T_2') + 16nN\omega_r T_2'\right]\frac{\delta k_4}{k}.$$
Notice $\partial\Phi/\partial(\delta k_1/k) \equiv 0$, all $T_1', T_2'$ terms cancel identically when $\delta k_3 = \delta k_4$, and the five coefficients sum identically to $2\Phi_0 = 32n(n+N)\omega_r T$. Crucially, for linear-in-$T$ slope extraction at $(n=5, N=125)$, **Pulse 4 carries $50.00\%$** and **Bloch carries $48.08\%$** of the total wavevector sensitivity.

In contrast, Parker (2018) Supp. Sec. 3 (Supp. p. 6 / arXiv PDF p. 21) prints $-16n^2\omega_r T_1' - 16nN\omega_r(T_1'+T_2')$ on $\delta k_3$ and $+16n^2\omega_r T_1' + 16nN\omega_r T_1'$ on $\delta k_4$, which fails to cancel by $-16nN\omega_r T_2'(\delta k/k)$ even for a uniform constant shift $\delta k$. Because this residual is $T$-independent at fixed $T_1', T_2'$, evaluating the Gouy shift $\frac{1}{2k^2}\Delta_\perp A/A$ on Parker's Fig. S4 apodized beam with ballistic cloud expansion ($\sigma_0 = 0.6\ \text{mm}$, $t_{\rm launch}=120\ \text{ms}$, $T\in\{5,10,20,40,60,80\}\ \text{ms}$) shows that a linear-in-$T$ slope fit absorbs almost all of the printed error (leaving only $-0.0077$ to $-0.0415\ \text{ppb}$), whereas single-$T$ division at $T=80\ \text{ms}$ would err by $-0.1164$ to $-0.7713\ \text{ppb}$.

#### 2.2 Gravity Gradient (Parker 2018 Supp. Sec. 4A, Supp. p. 9 / PDF p. 24) & Table 1 Sign Check
Solving the harmonic trajectory $z'' = \gamma z$ across all four arms yields the $O(\gamma)$ phase (matching Zhong *et al.* 2020, `arXiv:1901.03487`, **Eq. (5)** and **Eq. (6)** to relative error $4.31\times 10^{-8}$ for $N=0, 125, 200$):
$$\Delta\Phi_\gamma = \frac{4}{3}n^2\omega_r T\gamma\left[2T^2 + 3T(T_1'+T_2') + 3(T_1'+T_2')^2\right] + \frac{8}{3}nN\omega_r T\gamma\left[T^2 + 3TT_2' + 3T_2'^2\right].$$
In Zhong *et al.* (`arXiv:1901.03487`, which contains equations (1)–(7)), Eq. (5) writes $\Phi = -2nT[\omega_m - 8\omega_r(n+N) - \omega_r\gamma C_{IJ,T}] + \phi_{IJ}$ and Eq. (6) gives $C_{BD,T} = \frac{2}{3}n(2T^2 + 3TT' + 3T'^2) + \frac{4}{3}N(T^2 + 3TT_2' + 3T_2'^2)$ with $T' = T_1' + T_2'$; multiplying $C_{BD,T}$ by $2n\omega_r T\gamma$ reproduces the brackets above. Parker (2018) Supp. Sec. 4A (Supp. p. 9 / PDF p. 24) prints $n[2T^2 + 3TT_2' + 3(T_1'^2+T_2'^2)]$, omitting $3TT_1' + 6T_1'T_2'$ (which breaks $T'=T_1'+T_2'$ invariance at $N=0$). At $\gamma = 3.08\times 10^{-6}\ \text{s}^{-2}, T=80\ \text{ms}, T_1'=5\ \text{ms}, T_2'=15\ \text{ms}$, the omitted term is $+0.2117\ \text{ppb}$ at $N=0$, but shrinks by $n/(n+N)$ to $+0.0081\ \text{ppb}$ ($N=125$) and $+0.0052\ \text{ppb}$ ($N=200$). Separately, Parker Table 1 (arXiv PDF p. 11) lists `Gouy phase` ($-2.60\ \text{ppb}$) and `Beam Alignment` ($+0.05\ \text{ppb}$) with opposite signs despite both reducing $k_{\rm eff}$; however, Parker's Fig. S6 comparison of the apodized vs. unapodized $5.7\ \text{mm}$ Gaussian beam (whose Gouy shifts differ by $1.47\ \text{ppb}$ yet agree within $1\sigma$) confirms the physical Gouy sign was correctly applied in the data analysis.

#### 2.3 60-Digit Finite-$c$, Chirp, Doppler, and Relativistic-Action Audit
Using 60-digit `Decimal` arithmetic on the retarded phases $\phi_{\rm up}(z,t) = -\int_0^{t-z/c}\omega_1(t')dt'$ and $\phi_{\rm dn}(z,t) = -\int_0^{t-(2z_M-z)/c}(\omega_2(t')+s\omega_m)dt'$ (with Parker's constant-sum ramp $\omega_1(t)+\omega_2(t)=2\omega_L$, $s=-1$ Upper, $s=+1$ Lower) and the relativistic action correction $+\frac{m}{8c^2}\int v^4 dt$:
- **Parker (2018):** Pure $\omega_m/c$ gives $-0.058749\ \text{ppb}$ in $h/m$; gravitational $\Phi_{\delta k}$ ($g=9.8\ \text{m/s}^2$) gives $+4.190858\ \text{ppb}$ (with or without ramp); Doppler ($v_0=2\ \text{m/s}$) gives $-6.671282\ \text{ppb} = -v_0/c$ (matching Sec. 10 & Sec. 15). Dual-ramp Bloch frequency shifts cancel between Upper and Lower to $+4.49\times 10^{-9}\ \text{ppb}$; mirror position $z_M\in[1.6, 5.0]\ \text{m}$ changes $\Phi$ by $-7.4\times 10^{-7}\ \text{ppb}$; $v^4/(8c^2)$ action shifts $h/m$ by $-3.2\times 10^{-8}\ \text{ppb}$.
- **Morel (2020):** Solving the retarded-phase Ramsey–Bordé root $\Phi(\delta\omega_{\rm step})=0$ across all four spectra $(\epsilon_R=\pm 1, \epsilon_B=\pm 1)$ even with highly asymmetric atomic-elevator velocities ($v_0(+1)=-8.0\ \text{m/s}$, $v_0(-1)=-1.5\ \text{m/s}$) reproduces the $\sim 1.0\ \text{Hz}$ $\epsilon_R$-asymmetry of Fig. 3a ($+14\,256\,800.01\ \text{Hz}$ vs. $-14\,256\,801.00\ \text{Hz}$) and cancels all $O(v_0/c)$ and $O(\beta/c)$ terms to $+0.039258\ \text{ppb}$ in $h/m$ ($+0.019629\ \text{ppb}$ in $\alpha$). Subtracting $2v_r/c = +0.039257\ \text{ppb}$ (the $15\ \text{kHz}$ Raman recoil shift absorbed in Morel's zero-velocity $k_R$) leaves $+1.01\times 10^{-6}\ \text{ppb}$. Relativistic and finite-$c$ kinematics are therefore excluded at $< 0.02\ \text{ppb}$ in both experiments.

### 3. Non-Perturbative Speckle Identity, Sign Conditions, Morel Re-Analysis, and $n=5$ Bragg TDSE

#### 3.1 Non-Perturbative Integration-by-Parts (IBP) Identity, Counterexample, and Three Sufficient / Bounded Conditions
In the paraxial scalar Helmholtz approximation (Bade *et al.* 2018, `arXiv:1712.04023`, Eq. (1); Morel *et al.* 2020, Eq. (12)), writing $E(\mathbf{r}_\perp,z) = A e^{i\phi}$ ($A > 0$, $I = A^2$), the local relative photon momentum shift is $\delta k_{\rm rel} = \frac{1}{2k^2}\left(\frac{\Delta_\perp A}{A} - |\nabla_\perp\phi|^2\right)$. Multiplying by any smooth weighting $P(I)\ge 0$ and integrating by parts on a periodic or localized domain (vanishing boundary flux):
$$\left\langle P(I)\frac{\Delta_\perp A}{A}\right\rangle = -\left\langle \nabla_\perp\!\left(\frac{P(I)}{A}\right)\cdot\nabla_\perp A\right\rangle = -2\left\langle I P'(I)|\nabla_\perp\ln A|^2\right\rangle + \left\langle P(I)|\nabla_\perp\ln A|^2\right\rangle.$$
Substituting into $\langle P(I)\,\delta k_{\rm rel}\rangle$ gives two algebraically equivalent forms of the **non-perturbative identity** (requiring neither Gaussian statistics nor $\sigma_I \ll 1$):
$$\langle P(I)\,\delta k_{\rm rel}\rangle = -\frac{1}{k^2}\left\langle I P'(I)|\nabla_\perp\ln A|^2\right\rangle + \frac{1}{2k^2}\left\langle P(I)\left(|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2\right)\right\rangle \tag{IBP-1}$$
$$\qquad\qquad\quad = \frac{1}{k^2}\left\langle\left(\frac{1}{2}P(I) - I P'(I)\right)|\nabla_\perp\ln A|^2\right\rangle - \frac{1}{2k^2}\left\langle P(I)|\nabla_\perp\phi|^2\right\rangle. \tag{IBP-2}$$
Verified on a $256\times 256$ 2D FFT angular-spectrum propagated speckle field ($l=120\,\mu\text{m}, z=0.50\ \text{m}, \sigma_I=12.74\%$): relative error is $1.65\times 10^{-15}$ ($P=1$), $1.51\times 10^{-16}$ ($P=I$), $1.34\times 10^{-6}$ (monotonic Bloch $P'(I)>0 \implies -71.80\ \text{ppb}$), and $1.16\times 10^{-11}$ (over-driven Bragg $P'(I)<0 \implies +45.53\ \text{ppb}$). (When a spatially varying atomic cloud density $\rho(\mathbf{r}_\perp)$ is included explicitly inside the integral, an additional cross-term $-\frac{1}{2k^2}\langle P(I)\,\nabla_\perp\rho\cdot\nabla_\perp\ln A\rangle$ appears; for a centered cloud on a macroscopic carrier $E_0$ plus stationary zero-mean speckle, its carrier part is the standard negative Gouy shift and its stationary speckle expectation vanishes identically because $\mathbb{E}[g(\chi)\nabla\chi] = \nabla\mathbb{E}[G(\chi)] = 0$.)

**Why equal unweighted gradient means are NOT sufficient (Counterexample):** In Eq. (IBP-1), the condition $\langle|\nabla_\perp\ln A|^2\rangle = \langle|\nabla_\perp\phi|^2\rangle$ does **not** force the second term $T_2 = \frac{1}{2k^2}\langle P(I)(|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2)\rangle/\langle P(I)\rangle$ to vanish, because $P(I)$ can have a positive covariance with $|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2$. For the 1D periodic field on $x\in[0,2\pi)$ with $k=1$, $w(x)=\frac{1}{2}(1+\tanh(6\cos x))$, $\ln A = 3(2w-1) + 0.3 w\cos 20x$, and $\phi = c(1-w)\cos 20x$ with $c = 0.569357$ fixing $\langle|\nabla\ln A|^2\rangle = \langle|\nabla\phi|^2\rangle = 30.7780$, `verify.py` confirms that $P(I) = I^{0.05}$ yields $T_1 = -1.6123$, $T_2 = +4.9462$, and $\langle P\,\delta k_{\rm rel}\rangle/\langle P\rangle = +3.3339 > 0$. Thus, any sign exclusion for Bloch-selected speckle requires either a stronger condition on $P(I)$, a justified statistical condition on the field, or an explicit quantitative bound on $T_2$. We establish all three:

1. **Condition 1 — Unconditional (Distribution-Free) Super-Square-Root Sign Theorem:** From Eq. (IBP-2), because $-\frac{1}{2k^2}\langle P(I)|\nabla_\perp\phi|^2\rangle \le 0$ for every field, **no statistical assumption on $E$ is needed** whenever
   $$\frac{d\ln P(I)}{d\ln I} = \frac{I P'(I)}{P(I)} \ge \frac{1}{2} \quad \text{across the support of } I \quad \Longleftrightarrow \quad \frac{d}{dI}\!\left(\frac{P(I)}{\sqrt{I}}\right) \ge 0,$$
   in which case $\langle P(I)\,\delta k_{\rm rel}\rangle/\langle P(I)\rangle \le 0$ unconditionally. On the counterexample field itself, evaluating $P = I^p$ confirms the sharp transition at $p = 1/2$: $+0.0338$ ($p=0.49$), $-0.1813$ ($p=0.50$, with $U_1 \equiv 0$), $-0.3949$ ($p=0.51$), and $-9.5908$ ($p=1.00$).
   *Application & caveats for Parker (2018):* Using our Wannier–Stark Floquet survival $P_{125}(U_0)$ (Module 4A, $N=125, \tau_B=8\ \text{ms}$), $d\ln P_{125}/d\ln U_0$ decreases monotonically from $+19.97$ ($U_0=9\,E_r, P_{125}=0.044$) and $+11.15$ ($10\,E_r, P_{125}=0.221$) to $+1.53$ ($13\,E_r, P_{125}=0.854$) and crosses $1/2$ at **$U_0 = 14.58\,E_r$ ($P_{125} = 0.9497$)**. Because Parker Supp. Sec. 3 reports $I_c = 0.85 \pm 0.05\,I_0$ (with $50\%$ Floquet threshold $U_c \approx 11.05\,E_r \implies U_0 \approx 13.0 \pm 0.8\,E_r$, consistent with Fig. S5's ensemble Bloch efficiency $0.08\text{--}0.35$), pure Landau–Zener Bloch selection lies inside the $I P'/P \ge 1/2$ regime. *Caveat:* Condition 1 alone does not cover a locally saturated peak ($U_0 > 14.58\,E_r$) or strong single-photon scattering loss $e^{-\alpha_{\rm sc} I}$ that lowers $d\ln P/d\ln I$ below $1/2$.
2. **Condition 2 — Circularly Symmetric Complex Gaussian (Rician/Rayleigh) Speckle Theorem:** Note the exact complex identity
   $$|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2 = \operatorname{Re}\!\left[\frac{(\nabla_\perp E)\cdot(\nabla_\perp E)}{E^2}\right].$$
   If the beam consists of a uniform coherent carrier plus stationary, zero-mean, zero-tilt circularly symmetric complex Gaussian scattered light, $E(\mathbf{r}_\perp) = E_0 + E_s(\mathbf{r}_\perp)$ (Goodman's standard model for stray light from chamber walls/dust interfering with the main beam, as traced in Parker Supp. Sec. 4B — valid for *any* contrast $\sigma_s/|E_0|$ from weak Rician to fully developed Rayleigh $E_0=0$), then $\mathbb{E}[E_s(\mathbf{r})E_s(\mathbf{r}')]=0$ and $\nabla\Gamma_s(0)=0$ imply that $\nabla_\perp E_s$ is jointly Gaussian with and uncorrelated from — hence statistically independent of — $E_s$ (and therefore of $E$ and $I$), with $\mathbb{E}[(\nabla_\perp E_s)\cdot(\nabla_\perp E_s)] = 0$. Conditioning on $E$ yields
   $$\mathbb{E}\!\left[|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2 \;\middle|\; I\right] = 0 \quad (\forall I > 0) \quad \Longrightarrow \quad \mathbb{E}\!\left[P(I)\left(|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2\right)\right] = 0$$
   for *every* weighting $P(I)$ (with $P(I)/I$ integrable at $I=0$), including $P=I^{0.05}$ and saturated plateaus, so $P'(I)\ge 0 \implies \mathbb{E}[P(I)\,\delta k_{\rm rel}] \le 0$. `verify.py` confirms this across 40 Rician realizations at $\sigma_s \in \{0.005, 0.05, 0.20\}$ with $P = I^{0.05}$ ($\mathbb{E}[T_2]$ consistent with $0$ within $1\sigma$, $|z|\le 0.99$, while $\mathbb{E}[T_1]<0$ dominates). For a slowly varying macroscopic beam $E_0(\mathbf{r}_\perp)$ ($w_0 \gg l$), $\mathbb{E}[(\nabla_\perp E)^2\mid E_s] = (\nabla_\perp E_0)^2$ isolates the calibrated macroscopic Gouy/curvature background plus a speckle-envelope cross-term suppressed by $(l/w_0)^2 \sim 10^{-3}$.
   *Physical applicability & caveat for Parker's beam:* For small-scale speckle ($l \lesssim 100\,\mu\text{m}$) propagating $z \sim 0.5\text{--}1.6\ \text{m}$ from the fiber/apodizer/chamber walls to the atoms, the Fresnel parameter $z / (k l^2) \gtrsim 7\text{--}20 \gg 1$ mixes amplitude and phase fluctuations (verified in `verify.py` for both pure amplitude and pure phase screens at $l=80\,\mu\text{m}$, $z_l = k l^2 = 4.72\ \text{cm}$: at $z/z_l = 0$ or the Talbot focus $z/z_l = 0.5$, $P=I^{0.05}$ can yield a positive shift $+13.49\ \text{ppb}$ or $+0.71\ \text{ppb}$, whereas for $z/z_l = 5\text{--}10$ both screens settle to negative shifts $-0.56$ to $-0.95\ \text{ppb}$). However, near-field deterministic aberrations ($z \lesssim k l^2$) need not satisfy circular Gaussian statistics.
3. **Condition 3 — Distribution-Free Quantitative Upper Bound on Positive Speckle Bias:** Dropping *all* field-symmetry assumptions and even allowing $\nabla_\perp\phi \equiv 0$ and flat saturated $P'(I)\equiv 0$, Eq. (IBP-2) implies for any $P'(I)\ge 0$:
   $$\frac{\langle P(I)\,\delta k_{\rm rel}\rangle}{\langle P(I)\rangle} \le \frac{1}{k^2\langle P\rangle}\left\langle\left(\frac{1}{2}P(I) - I P'(I)\right)_+ |\nabla_\perp\ln A|^2\right\rangle \le \frac{1}{2k^2}\frac{\langle P(I)|\nabla_\perp\ln A|^2\rangle}{\langle P(I)\rangle}.$$
   For stationary weak intensity fluctuations ($|\nabla_\perp\ln A|^2 \approx \frac{1}{4}|\nabla_\perp\eta|^2$, $\langle|\nabla_\perp\eta|^2\rangle = |r_I^{(2)}|$), taking the worst-case $P'=0$ and weighting by Bloch's slope share $f_B = 0.4808$ and 8 ms thermal smoothing $T_{\rm Bloch}(l)$ under Parker's CCD bound $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ gives
   $$\left(\frac{\delta\alpha_{\rm Bloch}}{\alpha}\right)_{\rm max,+} = f_B\,\frac{|r_{I,\rm filt}^{(2)}|}{8 k_{\rm Cs}^2}\,\frac{T_{\rm Bloch}(l)}{T_{\rm box}(l)} \le \begin{cases} +0.0066\ \text{ppb} & (l \ge 15\,\mu\text{m}), \\ +0.0140\ \text{ppb} & (l = 10\,\mu\text{m}), \\ +0.0535\ \text{ppb} & (l = 5\,\mu\text{m}), \end{cases}$$
   more than $20\times$ below the $+1.166\ \text{ppb}$ Cs–Rb discrepancy even at $l = 5\,\mu\text{m}$ (if amplitude gradients were adversarially confined solely to a surviving sub-area $f_{\rm surv} = \langle P\rangle/P_{\max}$, the ceiling scales by $1/f_{\rm surv}$, still $\le +0.066\ \text{ppb}$ for $l \ge 15\,\mu\text{m}, f_{\rm surv}=0.10$, while requiring unphysical spatial segregation that does not survive propagation $z \gg k l^2$).

#### 3.2 Morel (2020) Speckle Sensitivity & Internal Scaling Re-Analysis (No Claim of Independent Confirmation)
In Morel (2020), Bloch-selected speckle biases $\alpha_{\rm raw}(\text{Rb})$ *negative* (the same sign as $\alpha_{\rm Cs} > \alpha_{\rm Rb}$), and Morel Table 1 applies a $+0.039 \pm 0.019\ \text{ppb}$ correction on $\alpha$ ($(+7.8 \pm 3.8)\times 10^{-11}$ on $h/m$, Methods p. 9), calibrated using a Monte Carlo simulation tuned to the reduced-intensity test of Extended Data Fig. 4b (adding $2\%$ noise at $50\,\mu\text{m}$ scale to CCD images). **Crucial methodological caveat:** scaling from Morel's own reduced-intensity test ($-1.0\ \text{ppb}$ in $h/m$, i.e. $-0.50\ \text{ppb}$ in $\alpha$, at $50\%$ intensity) is an *internal scaling consistency check*, **not** an independent confirmation of Morel's correction. Furthermore, three subtleties must be accounted for explicitly:

1. **Relative vs. absolute survival & uniform-beam Bade–Stein sensitivity:** Morel Methods p. 9 states *"for a reduction of 50% of the intensity of the laser, there is a reduction of 40% of the number of atoms and a systematic effect of about 1 ppb"*, and Extended Data Fig. 4b plots **`Relative number of atoms`** normalized to $1.0$ at $I/I_{\max} = 1.0$. At the standard operating condition ($I/I_{\max} = 0.90$), Extended Data Fig. 4b shows $r_{0.9} \equiv N(0.9)/N(1.0) \approx 0.96$ (experiment) to $\approx 0.975$ (Monte Carlo curve), while the absolute maximum survival $\eta_{\max} = \eta(1.0) \le 1$ is **not reported**. Thus $\eta(0.5) = 0.60\,\eta_{\max}$ and $\eta(0.9) = r_{0.9}\,\eta_{\max}$. Moreover, because Extended Data Fig. 4b references `0.0 ppb` near $I/I_{\max}=1.0$, the observed shift is the *differential* shift $\Delta_{\rm obs} = \delta\alpha(0.5) - \delta\alpha(1.0) \approx -0.50\ \text{ppb}$. In the uniform-beam Bade–Stein inverse-Mills model ($\lambda(\eta) = \frac{1}{\sqrt{2\pi}\eta}\exp(-x_c^2/2)$, $x_c = \sqrt{2}\operatorname{erfinv}(1-2\eta)$):
   $$\delta\alpha(0.9) = \Delta_{\rm obs}\,\frac{\lambda(r_{0.9}\,\eta_{\max})}{\lambda(0.60\,\eta_{\max}) - \lambda(\eta_{\max})}.$$
   Evaluating this across $\eta_{\max} \in [0.50, 1.00]$ and $r_{0.9} \in [0.95, 0.98]$:
   - At $\eta_{\max} = 1.00$: $\delta\alpha/\alpha = \mathbf{-0.0843\ \text{ppb}}$ ($r_{0.9}=0.95$), $-0.0697\ \text{ppb}$ ($0.96$), $-0.0545\ \text{ppb}$ ($0.97$), $-0.0384\ \text{ppb}$ ($0.98$).
   - At $\eta_{\max} = 0.90$: $-0.2468$ to $-0.2075\ \text{ppb}$; at $\eta_{\max} = 0.80$: $-0.4260$ to $-0.3892\ \text{ppb}$; at $\eta_{\max} = 0.50$: **$-1.1607$ to $-1.1270\ \text{ppb}$**!
   Hence, **without an independent constraint on $\eta_{\max}$, the uniform-beam Bade–Stein formula cannot by itself exclude a $\sim 1\ \text{ppb}$ bias or fix $\eta = 0.98$**.

2. **Radially varying beam + cloud model (exact normalization-invariant log-slope identity):** Physically, a $40\%$ atom loss spread gradually across $I/I_{\max} \in [0.5, 1.0]$ cannot be generated by $2\%$ speckle on a uniform beam (whose sharp Landau–Zener transition spans $\Delta I/I \sim 4\%$); it reflects the finite atomic cloud sampling the radial intensity profile of the $w_0 = 4.9\ \text{mm}$ beam across the Landau–Zener threshold $I_c$. For *any* beam profile $I_{\rm bg}(\mathbf{r}) = I_0 f(\mathbf{r})$ and cloud density $\rho(\mathbf{r})$ with $N(I_0) = \int \rho(\mathbf{r})\,P(I_0 f(\mathbf{r}))\,d^2r$, the speckle sensitivity factor satisfies the exact identity
   $$S_{\rm Bloch}(I_0) \equiv \frac{\langle I_{\rm bg} P'(I_{\rm bg})\rangle}{\langle P(I_{\rm bg})\rangle} = \frac{d\ln N(I_0)}{d\ln I_0} = \frac{d\ln N_{\rm rel}(I_0)}{d\ln I_0},$$
   in which any unknown absolute survival factor $\eta_{\max}$ cancels identically! Fitting the Gaussian-beam/Gaussian-cloud survival shape $N_{\rm rel}(I) = [1 - (u_c/I)^\beta]/[1 - u_c^\beta]$ to Extended Data Fig. 4b ($N_{\rm rel}(0.50) = 0.60$, $N_{\rm rel}(0.90) = r_{0.9} \in [0.95, 0.98]$; the observed intermediate values $N_{\rm rel}(0.70)\approx 0.85, N_{\rm rel}(0.80)\approx 0.93$ match $r_{0.9}\approx 0.96\text{--}0.975$ best) gives $\eta_{\max} = 1 - u_c^\beta \in [0.582, 0.952]$ ($0.787\text{--}0.926$ for $r_{0.9}\in[0.96,0.975]$) and differential operating-point shifts:

| $r_{0.9} = N(0.9)/N(1.0)$ | Fitted $(u_c, \beta)$ | Implied $\eta_{\max}$ | Predicted $(N_{0.7}, N_{0.8})$ | $\delta\alpha(0.9)$ mult. (ppb) | $\delta\alpha(0.9)$ add. (ppb) | Config D/A reduction ($1 - S_D/S_A$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $0.950$ | $(0.255, 0.64)$ | $0.582$ | $(0.816, 0.890)$ | $-0.3531$ | $-0.1493$ | $32.7\%$ ($0.38\ \text{ppb}$) |
| $0.960$ | $(0.307, 1.31)$ | $0.787$ | $(0.839, 0.908)$ | $-0.1907$ | $-0.0914$ | $45.5\%$ ($0.53\ \text{ppb}$) |
| $0.970$ | $(0.348, 2.11)$ | $0.893$ | $(0.865, 0.928)$ | $-0.1038$ | $-0.0534$ | $58.1\%$ ($0.68\ \text{ppb}$) |
| $0.975$ | $(0.366, 2.59)$ | $0.926$ | $(0.879, 0.938)$ | $-0.0746$ | $-0.0393$ | $64.3\%$ ($0.75\ \text{ppb}$) |
| $0.980$ | $(0.382, 3.15)$ | $0.952$ | $(0.895, 0.948)$ | $-0.0516$ | $-0.0277$ | $70.6\%$ ($0.82\ \text{ppb}$) |

3. **Independent Config A vs. Config D acceleration-scaling cross-check (Morel Extended Data Table 1 & Fig. 3c):** Independently of Extended Data Fig. 4b's $50\%$ amplitude normalization, Morel recorded datasets across four configurations, including Config A ($N_B=500, \tau_B=6\ \text{ms}, \tau_{\rm osc}=12\,\mu\text{s}$) and Config D ($N_B=250, \tau_B=6\ \text{ms}, \tau_{\rm osc}=24\,\mu\text{s}$), which share identical total Bloch duration $\tau_B = 6\ \text{ms}$ (identical transverse thermal averaging) and identical fractional sensitivity $\delta\alpha/\alpha = \frac{1}{2}\delta k_B/k_B$, while halving the lattice acceleration. Our Floquet solver (Module 3B-iii) finds $50\%$ Landau–Zener thresholds $U_c(A) = 21.97\,E_r$, $U_c(C) = 20.44\,E_r$, and $U_c(D) = 15.13\,E_r$ ($U_c(D)/U_c(A) = 0.689$, equivalent to $1.45\times$ higher effective intensity in Config D). In the radial-beam model, this reduces Bloch-selected speckle bias by **$32.7\text{--}70.6\%$** between Config A and Config D — implying a **$0.38\text{--}0.82\ \text{ppb}$** discrepancy between Config A and Config D if a full $-1.166\ \text{ppb}$ bias were present in Config A (caveat: shorter longitudinal displacement $\Delta z \approx 0.9\ \text{cm}$ vs. $1.8\ \text{cm}$ in Config D vs. $z_l = k l^2 \approx 2\ \text{cm}$ at $l=50\,\mu\text{m}$ slightly moderates longitudinal averaging). Morel Fig. 3c shows all four configurations consistent to $\sim 0.15\ \text{ppb}$ (reduced $\chi^2 = 1.4$), disfavoring a $1.166\ \text{ppb}$ Bloch-selected speckle bias in Morel while leaving exact independent verification of the $0.039\ \text{ppb}$ value dependent on Morel's unpublished CCD profiles and absolute $\eta_{\max}$.

#### 3.3 Parker Sec. 3 Formula Audit, Fig. S4 Apodized Profile, & Boxcar/Thermal Transfer Functions
For stationary circularly symmetric weak speckle with 2D Laplacian $r_I^{(2)} = \nabla_\perp^2 C_\eta(0) = -4\sigma_I^2/l^2$, Eq. (IBP-1) (with Condition 2, $T_2 = 0$) gives $\langle\delta k_{\rm rel}\rangle_P = +\frac{r_I^{(2)}}{4k^2} S_P$ where $S_P = \langle I_{\rm bg} P'(I_{\rm bg})\rangle/\langle P(I_{\rm bg})\rangle$. For a Gaussian beam $I_{\rm bg}(r) = I_0 e^{-2r^2/w_0^2}$, cloud width $\sigma_c$, and step selection $P = \Theta(I - I_c)$ ($\beta = w_0^2/(4\sigma_c^2)$, $u_c = I_c/I_0$), the conditional average over surviving atoms requires dividing by the survival fraction $D = 1 - u_c^\beta$, yielding $\langle\delta k_{\rm rel}\rangle = \frac{r_I^{(2)}w_0^2}{16k^2\sigma_c^2}\frac{u_c^\beta}{1-u_c^\beta}$ (multiplicative speckle; $u_c^{\beta-1}/(1-u_c^\beta)$ for additive constant-variance speckle). Parker (2018) Supp. p. 7 (arXiv PDF p. 22) omits $D$ ($1/D = 1.52\times$ at $\sigma_c = 0.6\ \text{mm}$, $13.05\times$ at $\sigma_c = 2.2\ \text{mm}$). Digitizing Parker's actual apodized beam profile (Fig. S4) gives a flat-top fit $I_{\rm apod}(r) = e^{-2(r/w)^2}(1 + 1.958(r/w)^2 + 0.460(r/w)^4)$ ($w = 2.075\ \text{mm}$, max residual $0.80\%$; super-Gaussian $p=3.007, w=2.870\ \text{mm}$), on which $S_{\rm Bloch}(\sigma_c=2.2\ \text{mm}, u_c=0.85) = +3.410$.

For a Gaussian speckle power spectrum $S_I(\mathbf{q}) \propto e^{-q^2 l^2 / 4}$, Parker's $5\times 5$ pixel ($L = 31.25\,\mu\text{m}$) CCD boxcar filter attenuates $r_I^{(2)}$ by $T_{\rm box}(l) = \frac{I_0(L/l)\,I_2(L/l)}{I_0(0)\,I_2(0)}$ with $I_{2m}(\rho) = \int_0^\infty x^{2m} e^{-x^2}\operatorname{sinc}_{\rm rad}^2(\rho x)\,dx$. Over pulse duration $\tau$, 2D Maxwell–Boltzmann thermal motion ($v_{\rm th} = \sqrt{k_B T/m_{\rm Cs}} = 5.002\ \text{mm/s}$ at $0.4\,\mu\text{K}$, $d_{\rm th}=v_{\rm th}\tau$) attenuates $r_I^{(2)}$ by $T_{\rm th}(l, d_{\rm th}) = 2\int_0^\infty x^3 e^{-x^2} F_{\rm th}(2x d_{\rm th}/l)\,dx$, where $F_{\rm th}(u) = \frac{\sqrt{2\pi}}{u}\operatorname{erf}(u/\sqrt{2}) - \frac{2}{u^2}(1-e^{-u^2/2})$ in closed form. Because $d_{\rm Bloch}(8\ \text{ms}) = 40.02\,\mu\text{m} \gg d_{\rm Bragg}(109\,\mu\text{s}) = 0.545\,\mu\text{m}$, short-scale speckle at $l = 5\text{--}10\,\mu\text{m}$ is suppressed $21\text{--}151\times$ by the CCD filter and $4\text{--}8\times$ during Bloch oscillations, yet remains $99.2\text{--}99.8\%$ unsmoothed during Bragg pulses.

#### 3.4 30-State Multi-Port $n=5$ Bragg TDSE & Pulse-4 Overdrive Channel
Solving the 1D 30-state multi-port $n=5$ Bragg TDSE ($m\in[-12,17]$, $E_m = 4m(m-5)\hbar\omega_r$, $V(t) = 2\Omega\exp(-t^2/(2\tau^2))$, Parker *et al.* 2016, `arXiv:1609.06344`, **Eq. (3)**) by Strang splitting reproduces $\Omega_{\pi/2} = 7.806\,\omega_r$ at $\tau=14.5\,\mu\text{s}$ (Parker 2016 **Fig. 4 & Table I**: $7.81\,\omega_r$) and the parasitic $n_p=1$ minimum $|p_1|^2 = 8.29\times 10^{-5}$ at $\tau=17.0\,\mu\text{s}$ ($6\tau=102\,\mu\text{s}$), with $\Omega_{\pi/2} = 7.574\,\omega_r$ at Parker's nominal $6\tau = 109\,\mu\text{s}$. Because $n=5$ Bragg Rabi frequency scales steeply ($\sim I^5$ perturbatively), the Pulse-4 interference contrast weight $W_4(I) = 2|t_4(I)||r_4(I)|$ has a negative logarithmic slope already at nominal intensity: $d\ln W_4/d\ln I = -0.223, -0.713, -1.570$ at $I/I_{\pi/2} = 1.00, 1.02, 1.05$ ($14.2\times$ stronger than Morel's $n=1$ Raman pulse $-0.0504$ at $1.02$). Integrating $S_4 = \langle u W_4'(u)\rangle/\langle W_4(u)\rangle$ over Parker's Fig. S4 apodized beam weighted by Bloch ($I_{\rm bg}\ge 0.85$) and three prior Bragg pulses ($W^3$) shows $S_4$ flips negative for $I_0/I_{\pi/2} > 1.04$ ($\sigma_c=2.2\ \text{mm}$, reaching $-1.175$ at $1.10$) or $>1.02$ ($\sigma_c=0.6\ \text{mm}$, reaching $-1.937$ at $1.10$).

Using Pulse 4's slope weight $f_4 = 0.5000$ and Bloch's $f_B = 0.4808$ under the stationary circularly symmetric weak-speckle model (Condition 2, $T_2 = 0$) and Parker's filtered CCD ceiling $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ at $I_0/I_{\pi/2}=1.10, \sigma_c=2.2\ \text{mm}$:

| $l\ (\mu\text{m})$ | $T_{\rm box}(31.25\,\mu\text{m})$ | $T_{\rm Bloch}(8\ \text{ms})$ | $T_{\rm Bragg}(109\,\mu\text{s})$ | $\sigma_{I,\max}$ | $\delta\alpha_{\rm Bragg4}/\alpha$ (ppb) | $\delta\alpha_{\rm Bloch}/\alpha$ (ppb) | $\delta\alpha_{\rm net}/\alpha$ (ppb) | Cond. 3 adv.+ Bloch bound (ppb) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $5.0$ | $0.00660$ ($151.4\times$) | $0.13099$ | $0.99218$ | $0.152\%$ | $+0.9904$ | $-0.3649$ | $+0.6255$ | $+0.0535$ |
| $10.0$ | $0.04759$ ($21.0\times$) | $0.24665$ | $0.99802$ | $0.113\%$ | $+0.1383$ | $-0.0954$ | $+0.0429$ | $+0.0140$ |
| $15.0$ | $0.14113$ ($7.1\times$) | $0.34766$ | $0.99912$ | $0.099\%$ | $+0.0467$ | $-0.0453$ | $+0.0013$ | $+0.0066$ |
| $20.0$ | $0.27285$ ($3.7\times$) | $0.43506$ | $0.99950$ | $0.095\%$ | $+0.0242$ | $-0.0293$ | $-0.0052$ | $+0.0043$ |
| $30.0$ | $0.51985$ ($1.9\times$) | $0.57427$ | $0.99978$ | $0.103\%$ | $+0.0127$ | $-0.0203$ | $-0.0076$ | $+0.0030$ |

Thus, for all resolved scales $l \ge 15\,\mu\text{m}$, Pulse-4 Bragg speckle is bounded to $\le +0.047\ \text{ppb}$ (and cancelled by Bloch). Only in the sub-filter window $l \lesssim 5\text{--}10\,\mu\text{m}$ with $I_0/I_{\pi/2}\gtrsim 1.05\text{--}1.10$ can this mechanism produce $+0.1\text{--}1.0\ \text{ppb}$ positive bias (invisible to Parker Fig. S5's Bloch-power scan, directly testable by scanning Pulse-4 intensity across $I_4/I_{\pi/2}\in[0.90, 1.15]$).

### 4. Open-Boundary Wannier–Stark Floquet Multi-Band Bloch TDSE Audit

In the accelerated blue-detuned optical lattice $H(q) = \operatorname{diag}((q+2m)^2 + U_0/2) - (U_0/4)T_{\rm mat}$ (in $E_r = \hbar\omega_r$ units, $m\in[-22,22]$), we construct the 1-period open-boundary Wannier–Stark Floquet operator $F = S U_1$ (where $(S\psi)_m = \psi_{m-1}$ shifts the Brillouin zone and absorbs Landau–Zener continuum leakage at $+M_{\rm trunc}$) via 160-step Strang splitting and extract the dominant ground-band Wannier–Stark resonance $\lambda_{\rm WS}$ ($P_N = |\lambda_{\rm WS}|^{2N}$, $\phi_{\rm WS} = N\arg\lambda_{\rm WS}$):
- **Parker (2018) Cs ($N=125, \tau_B=8\ \text{ms}, s_{\rm osc}=0.8309$):** $P_{125} = 0.0019, 0.2205, 0.7149$ at $U_0 = 8, 10, 12\,E_r$ (consistent with Parker Fig. S5's threshold $I_c/I_0\approx 0.85$). At $U_0=10\,E_r$, $d\phi_{\rm WS}/d\ln U_0 = -201.30\ \text{rad}$ ($+22.6\%$ above Parker Sec. 6's $-164.22\ \text{rad}$ adiabatic estimate). Because upper and lower arms have identical separation $2nv_r T$ at $t_B$, the uniform vertical gradient $|d\ln I/dz| = 2z/z_R^2 = 4.90\times 10^{-4}\ \text{m}^{-1}$ ($z_R=35\ \text{m}, z=0.3\ \text{m}$) cancels between $\Phi_U$ and $\Phi_L$; the curvature term is $7.55\times 10^{-6}\ \text{ppb}$ and even a $10\%$ upper/lower lattice intensity imbalance gives only **$0.00129\ \text{ppb} < 0.003\ \text{ppb}$** (single-IF uncancelled bound: $0.0129\ \text{ppb}$).
- **Morel (2020) Rb ($N=500, \tau_B=6\ \text{ms}, s_{\rm osc}=0.2843$):** $P_{500} = 0.5045, 0.9813, 0.9997$ at $U_0 = 22, 30, 44\,E_r$ (matching the $50\%$-power Landau–Zener threshold at $22\,E_r$ for nominal operating depth $44\,E_r \approx 45\,E_r$ as in Cladé *et al.* 2019). At $U_0=44\,E_r$, $d\phi_{\rm WS}/d\ln U_0 = -525.29\ \text{rad}$ vs. Morel Eq. (5) tight-binding $-471.51\ \text{rad}$ (Mathieu ground-band energy sits $-0.2607\,E_r$ below $\sqrt{U_0}$, matching $-\frac{1}{4}-\frac{1}{16\sqrt{44}} = -0.2594\,E_r$). With Morel's $z_R = \pi w_0^2/\lambda = 96.7\ \text{m}$ ($|d\ln I/dz| = 6.42\times 10^{-5}\ \text{m}^{-1}$ at $z=0.3\ \text{m}$) and $dz_R = 2v_r T_R = 0.235\ \text{mm}$, the full unaveraged shift is $0.00209\ \text{ppb}$ and the tight-binding error is **$0.00021\ \text{ppb} < 0.002\ \text{ppb}$**.

### 5. Quantitative 12-Class Systematic Elimination Matrix

| # | Systematic / Input Class | Max Possible $|\delta\alpha/\alpha|$ or Tension | Sign vs. Cs > Rb ($+1.166\ \text{ppb}$) | Status & Primary Constraint |
| :---: | :--- | :---: | :---: | :--- |
| 1 | 5-loop QED $A_1^{(10)}$ / Hadronic HVP | $0.00\ \text{ppb}$ on Cs–Rb | Cannot move Cs–Rb | **Excluded** (recoil is QED-independent; AHHN24 resolves $A_1^{(10)}=5.885(54)$) |
| 2 | BSM $\Delta a_e$ | $0.00\ \text{ppb}$ on Cs–Rb | Cannot move Cs–Rb | **Excluded** for Cs–Rb (affects only $a_e$ vs. recoil) |
| 3 | Atomic mass ratio $A_r(^{133}\text{Cs})/A_r(^{87}\text{Rb})$ | Requires $24.9\sigma$ ($189\text{--}289\ \text{eV}$) | Either | **Strongly disfavored** (unreplicated Penning-trap systematic would need $25\sigma$) |
| 4 | Finite-$c$, Doppler, laser chirp, $v^4/(8c^2)$ | $< 0.02\ \text{ppb}$ (both) | N/A | **Excluded** (Module 2C 60-digit retarded-phase audit) |
| 5 | Parker Supp. Sec. 3 & 4A printed formulas | $\le 0.042\ \text{ppb}$ (slope); $0.008\ \text{ppb}$ (GG) | Wrong / negligible | **Excluded** under $T$-slope fit (single-$T$ division would give $-0.12\text{--}-0.77\ \text{ppb}$) |
| 6 | Non-adiabatic Bloch light shift / Mathieu error | $\le 0.0013\ \text{ppb}$ (Cs); $\le 0.0002\ \text{ppb}$ (Rb) | Negligible | **Excluded** (Module 4 Wannier–Stark Floquet TDSE) |
| 7 | Monotonic Bloch-selected speckle — Parker (Cs) | $\delta\alpha \le 0$ under Cond. 1 ($U_0\le 14.58\,E_r$) or Cond. 2 (Rician); Cond. 3 adv. positive bound $\le +0.0066\ \text{ppb}$ ($l\ge 15\,\mu\text{m}$), $\le +0.0535\ \text{ppb}$ ($l=5\,\mu\text{m}$) | **Opposite sign** under Cond. 1–2; $>20\times$ too small even under Cond. 3 | **Excluded under Cond. 1–2 / bounded to $\le +0.054\ \text{ppb}$ under Cond. 3** (Module 3A & 3C; requires spatial segregation + saturated $P'$ + near-field $\nabla\phi\approx 0$ to exceed) |
| 8 | Monotonic Bloch-selected speckle — Morel (Rb) | Radial-beam scaling: $[-0.353, -0.028]\ \text{ppb}$ ($r_{0.9}\in[0.95,0.98]$); uniform-beam Bade–Stein: $[-0.084,-0.038]\ \text{ppb}$ at $\eta_{\max}=1$ but up to $-1.16\ \text{ppb}$ if $\eta_{\max}=0.50$ | Right sign; Config D/A check disfavors $1.17\ \text{ppb}$ ($0.38\text{--}0.82\ \text{ppb}$ signature vs. $\sim 0.15\ \text{ppb}$ scatter) | **Tightly constrained, NOT independently confirmed** (Module 3B; radial-beam scaling $3.3\text{--}6\times$ too small, Config D/A Floquet check disfavors full gap; absolute verification requires unpublished CCD profiles & $\eta_{\max}$) |
| 9 | Cold-cloud refractive index ($n-1$) — blue detuned | $n-1 < 0$ for $\Delta > 0$ ($\le 0.03\ \text{ppb}$ Cs, $<10^{-3}$ Rb) | Opposite sign in Cs | **Excluded** (blue detuning gives $\delta k < 0$; density tests null in both) |
| 10 | Macroscopic Gouy / wavefront curvature | Tested via Parker Fig. S6 & Morel $N_B, T_R$ | Constrained | **Tightly constrained** (requires unmodeled $T$-linear or $N_B$-linear wavefront fault) |
| 11 | Parker Bragg diffraction phase / parasitic paths | Tested via $T$-extrapolation & $N$-scaling | Constrained | **Partially constrained** ($T$-independent $\Phi_0$ cancels; only $d\Phi_0/dT$ survives, $\pm 0.08\ \text{ppb}$) |
| 12 | **Sub-filter ($l\lesssim 5\text{--}10\,\mu\text{m}$) Pulse-4 $n=5$ Bragg overdrive speckle (Parker)** | **$\le +0.047\ \text{ppb}$ ($l\ge 15\,\mu\text{m}$); up to $+0.63\text{--}+0.99\ \text{ppb}$ ($l=5\,\mu\text{m}, I_0/I_{\pi/2}=1.10$)** | **Right sign ($>0$)** | **Narrow unconstrained corner** — invisible to Bloch-power scan; directly testable via Pulse-4 intensity scan |

## Verification

All calculations, counterexamples, bounds, and assertions are verified by the standalone script [verify.py](file:///workspace/submission/PC-000371/verify.py) (Python 3 standard library, `numpy`, and `scipy` only; no network calls; no external files; deterministic RNG seeds `42` and `123`).

Command executed:
```bash
python3 -W error /workspace/submission/PC-000371/verify.py
```

Observed exit status: `0` (zero warnings under `-W error`, wall-clock runtime: `1.94 s`). Recorded output:
```text
==============================================================================
MODULE 1: CODATA 2022 + POST-2024 QED-RESOLVED TENSION DECOMPOSITION
==============================================================================
alpha^-1(Rb-20, CODATA22) = 137.03599920519 (11.04e-9)   [u_r = 80.54 ppt]
alpha^-1(Cs-18, CODATA22) = 137.03599904547 (27.77e-9)   [u_r = 202.64 ppt]
Delta alpha^-1 (Rb - Cs)  = 159.718(29.754)e-9  -> 5.368 sigma (correlated)
                            uncorrelated u = 29.882e-9 (5.345 sigma); orig pub = 5.49 sigma
Fractional mismatch:  (alpha_Cs - alpha_Rb)/alpha   = +1.1655(0.2171) ppb
                      ((h/m_u)_Cs - (h/m_u)_Rb)/... = +2.3310(0.4342) ppb
Mass-ratio shift alone to bridge gap: -2.331 ppb = 24.9 sigma
  Equivalent binding/mass error: 288.6 eV in 133Cs, or 188.7 eV in 87Rb

5-loop QED Set V consensus (Volkov24 + AHHN24): 6.8230(54e-3)
Total A_1^(10) consensus (with lepton loops):   5.8853(54e-3)

3-Way Comparison vs. Fan et al. (2023) a_e:
  Model                | A1^(10)      | alpha^-1(a_e)          |  vs Rb-20 |  vs Cs-18
  AHKN 2019            |  6.737(159) | 137.0359991663( 155) |    +2.04s |    +3.80s
  CODATA 2022 (exp.)   |  6.080(160) | 137.0359991610( 155) |    +2.32s |    +3.63s
  Volkov 2024          |  5.891( 61) | 137.0359991595( 155) |    +2.40s |    +3.59s
  AHHN24+Volkov24      |  5.885( 54) | 137.0359991595( 155) |    +2.41s |    +3.59s
  Consensus+LatHVP     |  5.885( 54) | 137.0359991647( 170) |    +1.99s |    +3.66s

  Consensus a_e uncertainty budget: exp = 15.39e-9, theory = 1.51e-9, total = 15.46e-9
  BSM shift a_e(exp)-a_e(SM): vs Rb-20 = +0.386e-12; vs Cs-18 = -0.963e-12
  (Note: BSM Delta a_e cannot resolve Rb-20 vs Cs-18 because both recoil measurements are QED-independent.)

==============================================================================
MODULE 2: PATH-INTEGRAL & 60-DIGIT FINITE-C / DOPPLER / CHIRP AUDIT
==============================================================================
2A. 5-pulse wavevector sensitivity (Parker 2018 Supp. Sec. 3, Supp. p. 6 / PDF p. 21):
    Max path-integral vs. analytical error:  9.79e-16
    Slope weights at n=5, N=125:  Pulse 1 = 0.00%, Pulse 2 = 0.96%, Bloch = 48.08%, Pulse 3 = 0.96%, Pulse 4 = 50.00%
    Parker Supp. p. 6 printed uniform-dk residual: -0.09014 * 2Phi_0 (= -16 n N wr T2' / (32 n(n+N) wr T))
    T1'=2ms, T2'=8ms, sv=1.5mm/s    : slope err = -0.0077 ppb | single-T(80ms) err = -0.1164 ppb
    T1'=2ms, T2'=8ms, sv=5.0mm/s    : slope err = -0.0103 ppb | single-T(80ms) err = -0.1354 ppb
    T1'=5ms, T2'=45ms, sv=5.0mm/s   : slope err = -0.0415 ppb | single-T(80ms) err = -0.7713 ppb

2B. Gravity-gradient O(gamma) path integral (Parker 2018 Supp. Sec. 4A, Supp. p. 9 / PDF p. 24):
    Exact n^2 & nN brackets (matching Zhong et al. 2020, arXiv:1901.03487, Eq. (6)) verified for N=0,125,200 (rel err 4.31e-08)
    Parker Supp. p. 9 omitted (3TT1'+6T1'T2') impact (gamma=3.08e-6 s^-2, T=80ms, T1'=5ms, T2'=15ms):
      at N=0:   +0.2117 ppb in alpha
      at N=125: +0.0081 ppb in alpha | at N=200: +0.0052 ppb in alpha (negligible)

2C. 60-digit retarded-phase / Doppler / frequency-chirp / relativistic-action audit:
    Parker (2018) pure wm/c (v0=0, g=0, no ramp):             -0.058749 ppb in h/m
    Parker (2018) Sec. 10 Phi_(dk) (v0=0, g=9.8, with ramp):  +4.190858 ppb in h/m (no-ramp: +4.190858)
    Parker (2018) Sec. 15 Doppler (v0=2m/s vs 0):             -6.671282 ppb in h/m (-v0/c = -6.671282)
    Parker (2018) dual-Bloch shift residual:                  +4.487e-09 ppb in h/m
    Parker (2018) mirror z_M (1.6m vs 5.0m) invariance:       -7.415e-07 ppb in h/m
    Parker (2018) relativistic v^4/(8c^2) action shift:       -3.187e-08 ppb in h/m
    Morel  (2020) asymmetric elevator (v0=-8.0 vs -1.5 m/s):  df(+1,+1)=+14256800.01 Hz, df(-1,+1)=-14256801.00 Hz
    Morel  (2020) 4-spectrum raw finite-c residual:           +0.039258 ppb in h/m (+0.019629 ppb in alpha)
    Morel  (2020) after zero-v Raman k_R (2 v_r/c = 0.039257 ppb): +1.009e-06 ppb in h/m

==============================================================================
MODULE 3: NON-PERTURBATIVE SPECKLE IDENTITY, CONDITIONS, MOREL AUDIT & BRAGG TDSE
==============================================================================
3A. Non-perturbative paraxial IBP identity (2D FFT Helmholtz, l=120um, z=0.50m, sig_I=12.74%):
    Uniform P(I) = 1          : LHS =    -0.377 ppb | RHS =    -0.377 ppb (T1=   -0.00, T2= -0.38) | rel_err = 1.65e-15
    Flux    P(I) = I          : LHS =   -21.888 ppb | RHS =   -21.888 ppb (T1=  -21.54, T2= -0.35) | rel_err = 1.51e-16
    Monotonic Bloch P'(I)>0   : LHS =   -71.800 ppb | RHS =   -71.800 ppb (T1=  -71.44, T2= -0.36) | rel_err = 1.34e-06
    Over-driven Bragg P'(I)<0 : LHS =   +45.531 ppb | RHS =   +45.531 ppb (T1=  +45.99, T2= -0.46) | rel_err = 1.16e-11

    [Counterexample to equal-unweighted-means corollary (k=1, periodic 2*pi)]:
      c_scale = 0.569357, <|dlnA|^2> = <|dphi|^2> = 30.7780
      P = I^0.05: <P dk>/<P> =  +3.3339 (T1= -1.6123, T2= +4.9462 | U1=+14.5104, U2=-11.1765)
      P = I^0.25: <P dk>/<P> =  +5.2722 (T1= -7.1080, T2=+12.3802 | U1= +7.1080, U2= -1.8358)
      P = I^0.49: <P dk>/<P> =  +0.0338 (T1=-11.2652, T2=+11.2989 | U1= +0.2299, U2= -0.1961)
      P = I^0.50: <P dk>/<P> =  -0.1813 (T1=-11.4234, T2=+11.2422 | U1= +0.0000, U2= -0.1813)
      P = I^0.51: <P dk>/<P> =  -0.3949 (T1=-11.5814, T2=+11.1865 | U1= -0.2271, U2= -0.1678)
      P = I^1.00: <P dk>/<P> =  -9.5908 (T1=-19.1447, T2= +9.5539 | U1= -9.5723, U2= -0.0184)

    [Condition 1 — Unconditional sign (I P'/P >= 1/2) on Parker Cs Floquet P_125(U0)]:
      U0= 9.0 Er: P_125 = 0.04412, d(ln P_125)/d(ln U0) = +19.971 (PASS >= 0.5)
      U0=10.0 Er: P_125 = 0.22053, d(ln P_125)/d(ln U0) = +11.154 (PASS >= 0.5)
      U0=11.0 Er: P_125 = 0.48869, d(ln P_125)/d(ln U0) =  +5.947 (PASS >= 0.5)
      U0=12.0 Er: P_125 = 0.71487, d(ln P_125)/d(ln U0) =  +3.053 (PASS >= 0.5)
      U0=13.0 Er: P_125 = 0.85359, d(ln P_125)/d(ln U0) =  +1.528 (PASS >= 0.5)
      U0=14.0 Er: P_125 = 0.92616, d(ln P_125)/d(ln U0) =  +0.754 (PASS >= 0.5)
      U0=14.5 Er: P_125 = 0.94704, d(ln P_125)/d(ln U0) =  +0.529 (PASS >= 0.5)
      U0=15.0 Er: P_125 = 0.96142, d(ln P_125)/d(ln U0) =  +0.369 (below 0.5)
      Exact crossing d(ln P_125)/d(ln U0) = 0.5 at U0 = 14.58 Er (P_125 = 0.9497)

    [Condition 2 — Circularly symmetric Rician speckle (E[|grad ln A|^2 - |grad phi|^2 | I] = 0, P = I^0.05)]:
      sig_s=0.005 (40 runs): E[T1]=  -0.0032 ppb | E[T2]= +0.0003 +/- 0.0003 ppb (|z|=0.99) | E[tot]=  -0.0029 ppb
      sig_s=0.050 (40 runs): E[T1]=  -0.3207 ppb | E[T2]= +0.0197 +/- 0.0267 ppb (|z|=0.74) | E[tot]=  -0.3010 ppb
      sig_s=0.200 (40 runs): E[T1]=  -5.3244 ppb | E[T2]= -0.0118 +/- 0.5242 ppb (|z|=0.02) | E[tot]=  -5.3362 ppb
    [Fresnel propagation mixing check (l=80um, z_l = k l^2 = 4.72 cm, P = I^0.05)]:
      Amp screen (1+a)        : z/z_l= 0.0: +13.49ppb | z/z_l= 0.5:  -2.20ppb | z/z_l= 5.0:  -0.56ppb | z/z_l=10.0:  -0.67ppb
      Phase screen exp(i phi) : z/z_l= 0.0: -14.92ppb | z/z_l= 0.5:  +0.71ppb | z/z_l= 5.0:  -0.95ppb | z/z_l=10.0:  -0.86ppb

3B. Morel (2020) Speckle Sensitivity & Internal Scaling Re-Analysis (NOT independent confirmation):
    (i) Uniform-beam Bade-Stein differential calibration (da(0.5) - da(1.0) = -0.50 ppb in alpha):
        eta_max=0.50 (eta50=0.30): r09=0.95:-1.1607 | r09=0.96:-1.1494 | r09=0.97:-1.1382 | r09=0.98:-1.1270
        eta_max=0.70 (eta50=0.42): r09=0.95:-0.6312 | r09=0.96:-0.6194 | r09=0.97:-0.6076 | r09=0.98:-0.5958
        eta_max=0.80 (eta50=0.48): r09=0.95:-0.4260 | r09=0.96:-0.4137 | r09=0.97:-0.4015 | r09=0.98:-0.3892
        eta_max=0.90 (eta50=0.54): r09=0.95:-0.2468 | r09=0.96:-0.2338 | r09=0.97:-0.2207 | r09=0.98:-0.2075
        eta_max=0.95 (eta50=0.57): r09=0.95:-0.1644 | r09=0.96:-0.1508 | r09=0.97:-0.1370 | r09=0.98:-0.1228
        eta_max=1.00 (eta50=0.60): r09=0.95:-0.0843 | r09=0.96:-0.0697 | r09=0.97:-0.0545 | r09=0.98:-0.0384
    (ii) Radial-beam normalization-invariant model fitted to Ext. Data Fig. 4b (N_rel(0.5)=0.60, N_rel(0.9)=r09):
        r09=0.950: uc=0.255, beta=0.64, eta_max=0.582 (N07=0.816, N08=0.890) | mult=-0.3531 ppb, add=-0.1493 ppb
        r09=0.960: uc=0.307, beta=1.31, eta_max=0.787 (N07=0.839, N08=0.908) | mult=-0.1907 ppb, add=-0.0914 ppb
        r09=0.970: uc=0.348, beta=2.11, eta_max=0.893 (N07=0.865, N08=0.928) | mult=-0.1038 ppb, add=-0.0534 ppb
        r09=0.975: uc=0.366, beta=2.59, eta_max=0.926 (N07=0.879, N08=0.938) | mult=-0.0746 ppb, add=-0.0393 ppb
        r09=0.980: uc=0.382, beta=3.15, eta_max=0.952 (N07=0.895, N08=0.948) | mult=-0.0516 ppb, add=-0.0277 ppb
    (iii) Morel Config A vs. D Floquet 50% LZ thresholds: U_c(A)=21.97 Er, U_c(C)=20.44 Er, U_c(D)=15.13 Er (ratio D/A = 0.689):
        r09=0.950: S_D/S_A = 0.673 -> 32.7% reduction in Config D (0.38 ppb visible if 1.166 ppb bias existed in Config A)
        r09=0.960: S_D/S_A = 0.545 -> 45.5% reduction in Config D (0.53 ppb visible if 1.166 ppb bias existed in Config A)
        r09=0.970: S_D/S_A = 0.419 -> 58.1% reduction in Config D (0.68 ppb visible if 1.166 ppb bias existed in Config A)
        r09=0.975: S_D/S_A = 0.357 -> 64.3% reduction in Config D (0.75 ppb visible if 1.166 ppb bias existed in Config A)
        r09=0.980: S_D/S_A = 0.294 -> 70.6% reduction in Config D (0.82 ppb visible if 1.166 ppb bias existed in Config A)

3C. Parker (2018) Fig. S4 fit, Sec. 3 survival denominator, transfer functions, & Condition 3 bound:
    Fig. S4 Super-Gaussian fit: w = 2.870 mm, p = 3.007
    Fig. S4 Apodized HG fit:    w = 2.075 mm, c2 = 1.958, c4 = 0.460 (max |res| = 0.80%)
    Parker Supp. p. 7 formula (w0=3.082 mm, Ic/I0=0.85, rI2=-2.44e-9 um^-2):
      sig_c=0.6mm: D=0.658 (1/D=1.52x) | printed=-0.0298 ppb | with D (add)=-0.0453 ppb | with D (mult)=-0.0385 ppb
      sig_c=2.2mm: D=0.077 (1/D=13.05x) | printed=-0.0060 ppb | with D (add)=-0.0781 ppb | with D (mult)=-0.0664 ppb
    Thermal speed v_th(Cs, 0.4 uK) = 5.002 mm/s -> d_Bloch(8ms) = 40.02 um, d_Bragg(109us) = 0.545 um
     l (um) | T_box(31.25um) |  1/T_box | T_Bloch(8ms) | T_Bragg(109us) | Cond.3 adv+(ppb)
        5.0 |        0.00660 |   151.4x |      0.13099 |        0.99218 |          +0.0535
       10.0 |        0.04759 |    21.0x |      0.24665 |        0.99802 |          +0.0140
       15.0 |        0.14113 |     7.1x |      0.34766 |        0.99912 |          +0.0066
       20.0 |        0.27285 |     3.7x |      0.43506 |        0.99950 |          +0.0043
       30.0 |        0.51985 |     1.9x |      0.57427 |        0.99978 |          +0.0030
       50.0 |        0.77786 |     1.3x |      0.74846 |        0.99992 |          +0.0026

3D. 30-state multi-port n=5 Bragg TDSE (Parker 2016 Eq. (3); Pulse-4 extra-recoil channel):
    Benchmark (Parker 2016 Fig. 4 & Table I, tau=14.5us): Omega_(pi/2) = 7.806 w_r (published: 7.81 w_r)
    Parasitic n_p=1 zero (tau=17.0us, 6tau=102us): Omega_(pi/2) = 7.663 w_r, |p_1|^2 = 8.29e-05
    Nominal 109us width  (tau=18.2us, 6tau=109us): Omega_(pi/2) = 7.574 w_r, |p_1|^2 = 2.26e-03
    d(ln W4)/d(ln I) at I/I_(pi/2) = 1.00, 1.02, 1.05: -0.223, -0.713, -1.570
    Compare Morel n=1 Raman at 1.02 I_(pi/2):          -0.0504 (14.2x weaker)
    Apodized Fig. S4 Bloch sensitivity (sig_c=2.2mm, Ic/I0=0.85): S_Bloch = +3.410
    Pulse-4 Bragg sensitivity S4 (under stationary circularly symmetric speckle, S4 < 0 => da/a > 0):
      sig_c=0.6mm (Bloch+W^3): 1.00:+0.328 | 1.02:-0.059 | 1.04:-0.478 | 1.08:-1.415 | 1.10:-1.937
      sig_c=2.2mm (Bloch+W^3): 1.00:+0.677 | 1.02:+0.347 | 1.04:-0.003 | 1.08:-0.764 | 1.10:-1.175
    CCD-constrained Pulse-4 Bragg vs. Bloch shifts (I0/I_(pi/2)=1.10, sig_c=2.2mm, S4=-1.175):
     l (um) |  sig_I_max | da_Bragg4 (ppb) | da_Bloch (ppb) | da_net (ppb)
        5.0 |     0.152% |         +0.9904 |        -0.3649 |      +0.6255
       10.0 |     0.113% |         +0.1383 |        -0.0954 |      +0.0429
       15.0 |     0.099% |         +0.0467 |        -0.0453 |      +0.0013
       20.0 |     0.095% |         +0.0242 |        -0.0293 |      -0.0052
       30.0 |     0.103% |         +0.0127 |        -0.0203 |      -0.0076

==============================================================================
MODULE 4: WANNIER-STARK FLOQUET MULTI-BAND BLOCH TDSE AUDIT
==============================================================================
4A. Parker (2018) Cs Wannier-Stark Floquet TDSE (N=125, tau_B=8ms, s_osc=0.8309):
     U0 (Er) |        P_1 |    P_125 | E0_avg (Er) |  phi_WS(125) |  dphi/d(lnU0)
        8.00 |  0.9511804 |   0.0019 |      2.5464 |     -230.815 |       -196.28 rad
       10.00 |  0.9879787 |   0.2205 |      2.8848 |     -275.161 |       -201.30 rad
       12.00 |  0.9973184 |   0.7149 |      3.1899 |     -312.386 |       -207.59 rad
    Adiabatic estimate at U0=10Er: -164.22 rad vs. Floquet: -201.30 rad (+22.6% non-adiabatic)
    Vertical-gradient Bloch light shift (z_R=35m, z=0.3m, |dlnI/dz|=4.90e-04/m):
      single-IF: 0.01286 ppb | conjugate 10%-imbalance bound: 0.00129 ppb | curvature term: 7.55e-06 ppb (<0.003 ppb)

4B. Morel (2020) Rb Wannier-Stark Floquet TDSE (N=500, tau_B=6ms, s_osc=0.2843):
     U0 (Er) |        P_1 |    P_500 | E0_avg-sqrt(U0) |  phi_WS(500) |  dphi/d(lnU0)
       22.00 |  0.9986325 |   0.5045 |         -0.2662 |     -522.262 |       -468.80 rad
       30.00 |  0.9999622 |   0.9813 |         -0.2634 |     -667.752 |       -475.89 rad
       44.00 |  0.9999995 |   0.9997 |         -0.2607 |     -858.347 |       -525.29 rad
    Morel Eq. (5) tight-binding dphi/d(lnU0) at 44Er = -471.51 rad vs Floquet = -525.29 rad
    Mathieu - sqrt(U0) ground-band offset:             -0.2607 E_r
    Rayleigh-range vertical gradient (w0=4.9mm, z_R=96.7m, z=0.3m): |dlnI/dz|=6.42e-05/m
    Full Bloch light shift (unaveraged): 0.00209 ppb | tight-binding error: 0.00021 ppb (<0.002 ppb)

==============================================================================
MODULE 5: SUMMARY ASSERTIONS
==============================================================================
  [PASS] Correlated Cs-18 vs Rb-20 mismatch:        5.368 sigma (+1.1655 ppb in alpha)
  [PASS] Post-2024 AHHN24+Volkov24 a_e tensions:    +2.41s (Rb-20), +3.59s (Cs-18)
  [PASS] Parker Supp. Sec. 3 & 4A (Zhong Eq. (6)) & 60-digit finite-c audit verified
  [PASS] Speckle IBP counterexample (+3.3339), Conditions 1-3 (U0<=14.58 Er, Rician E[T2]=0, adv+ <=0.0066 ppb)
  [PASS] Morel speckle sensitivity (uniform-beam eta_max dependence, radial-beam [-0.353, -0.028] ppb, Config D/A check)
  [PASS] 30-state n=5 Bragg TDSE (Parker 2016 Eq. (3), Fig. 4) & Wannier-Stark Floquet bounds verified

ALL ASSERTIONS PASSED (wall-clock runtime: 1.94 s)
```

## Sources

Only directly opened and inspected primary sources are cited:

1. L. Morel, Z. Yao, P. Cladé, and S. Guellati-Khélifa, *Determination of the fine-structure constant with an accuracy of 81 parts per trillion*, *Nature* **588**, 61–65 (2020), author manuscript: <https://hal.science/hal-03107990/file/main.pdf> (`doi:10.1038/s41586-020-2964-7`).
2. R. H. Parker, C. Yu, W. Zhong, B. Estey, and H. Müller, *Measurement of the fine-structure constant as a test of the Standard Model*, *Science* **360**, 191–195 (2018), with complete Supplementary Materials: <https://arxiv.org/abs/1812.04130> (`doi:10.1126/science.aap7706`).
3. X. Fan, T. G. Myers, B. A. D. Sukra, and G. Gabrielse, *Measurement of the Electron Magnetic Moment*, *Phys. Rev. Lett.* **130**, 071801 (2023): <https://arxiv.org/abs/2209.13084> (`doi:10.1103/PhysRevLett.130.071801`).
4. P. J. Mohr, D. B. Newell, B. N. Taylor, and E. Tiesinga, *CODATA Recommended Values of the Fundamental Physical Constants: 2022*, *Rev. Mod. Phys.* **97**, 025002 (2025): <https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf> and LaTeX source <https://arxiv.org/abs/2409.03787> (`doi:10.1103/RevModPhys.97.025002`).
5. S. Volkov, *Calculation of the total 10th order QED contribution to the lepton magnetic moments*, *Phys. Rev. D* **110**, 036001 (2024): <https://arxiv.org/abs/2404.00649> (`doi:10.1103/PhysRevD.110.036001`).
6. T. Aoyama, M. Hayakawa, A. Hirayama, and M. Nio, *Verification of the tenth-order QED contribution to the anomalous magnetic moment of the electron from diagrams without fermion loops*, *Phys. Rev. D* **111**, L031902 (2025): <https://arxiv.org/abs/2412.06473> (`doi:10.1103/PhysRevD.111.L031902`).
7. S. Bade, L. Djadaojee, M. Andia, P. Cladé, and S. Guellati-Khélifa, *Observation of Extra Photon Recoil in a Distorted Optical Field*, *Phys. Rev. Lett.* **121**, 073603 (2018): <https://arxiv.org/abs/1712.04023> (`doi:10.1103/PhysRevLett.121.073603`).
8. R. H. Parker, C. Yu, B. Estey, W. Zhong, E. Huang, and H. Müller, *Controlling the multiport nature of Bragg diffraction in atom interferometry*, *Phys. Rev. A* **94**, 053618 (2016): <https://arxiv.org/abs/1609.06344> (`doi:10.1103/PhysRevA.94.053618`).
9. W. Zhong, R. H. Parker, Z. Pagel, C. Yu, and H. Müller, *Offset simultaneous conjugate atom interferometers*, *Phys. Rev. A* **101**, 053622 (2020): <https://arxiv.org/abs/1901.03487> (`doi:10.1103/PhysRevA.101.053622`).
10. P. Cladé, F. Nez, F. Biraben, and S. Guellati-Khélifa, *State of the art in the determination of the fine-structure constant and the ratio $h/m_u$*, *C. R. Physique* **20**, 77–91 (2019): <https://arxiv.org/abs/1901.01990> (`doi:10.1016/j.crhy.2018.12.003`).
11. L. Morel, Z. Yao, P. Cladé, and S. Guellati-Khélifa, *Velocity-dependent phase shift in a light-pulse atom interferometer*, <https://arxiv.org/abs/2006.14354>.
12. GitHub issues on `OpenRSI-Foundation/physics-commons` for `PC-371` / `PC-000371`: Issue `#6237` (`[Review] PC-371: Cs and Rb recoil determinations of α`, opened 2026-12-24 by `shiy1022`, <https://github.com/OpenRSI-Foundation/physics-commons/issues/6237>) and Issue `#11548` (prior submission and reviewer revision requests, <https://github.com/OpenRSI-Foundation/physics-commons/issues/11548>).

## Comparison with known results

- **CODATA 2022 (Mohr *et al.* 2025) & 2024–2025 5-loop QED (Volkov 2024; AHHN 2025):** CODATA 2022 bridged the AHKN–Volkov tension using an expanded $A_1^{(10)} = 6.08(16)$ and applied a $2.5\times$ expansion factor across all six $\alpha$-related inputs to recommend $\alpha^{-1} = 137.035\,999\,177(21)$. Incorporating the AHHN (2025) resolution of the 98 Set V integrals yields the post-CODATA consensus $A_1^{(10)} = 5.885(54)$, sharpening the Fan (2023) $a_e$ vs. Rb-20 tension from $+2.04\sigma$ (AHKN 2019) and $+2.32\sigma$ (CODATA 2022) to $+2.41\sigma$ while leaving $a_e$ vs. Cs-18 at $+3.59\sigma$, alongside the correlated Cs–Rb tension of $5.368\sigma$ ($+1.1655\ \text{ppb}$ in $\alpha$).
- **Parker *et al.* (2018) & Zhong *et al.* (2020):** Beyond the published error budget ($-4.58\pm 0.12\ \text{ppb}$ systematic, $\pm 0.20\ \text{ppb}$ total), we identify and quantify three previously unflagged printed errors in Parker (2018) (the non-cancelling $T_1', T_2'$ terms in Supp. Sec. 3, Supp. p. 6 / PDF p. 21; the omitted $3TT_1'+6T_1'T_2'$ terms in Supp. Sec. 4A, Supp. p. 9 / PDF p. 24 — corrected in Zhong *et al.* `arXiv:1901.03487` Eq. (6); and the omitted survival denominator $D = 1-(I_c/I_0)^{w_0^2/(4\sigma_c^2)}$ in Supp. p. 7 / PDF p. 22's speckle formula, plus the Table 1 Gouy/alignment sign-convention mismatch), confirm all finite-$c$/Doppler/chirp kinematics to $<10^{-6}\ \text{ppb}$, and replace Parker Sec. 6's static $160\ \text{rad}$ Bloch light-shift estimate with a Wannier–Stark Floquet calculation ($-201.30\ \text{rad}$, bounding the conjugate systematic to $\le 0.0013\ \text{ppb}$).
- **Morel *et al.* (2020) & Bade *et al.* (2018):** Bade *et al.* (2018) derived the paraxial local wavevector and perturbative Gaussian speckle correlations; we upgrade this to a non-perturbative integration-by-parts identity valid for arbitrary smooth fields and selection weights $P(I)$, explicitly show via counterexample why equal unweighted gradient means do not imply a sign obstruction, establish restricted sufficient sign conditions (super-square-root $I P'/P \ge 1/2$ unconditionally, and circularly symmetric complex Gaussian Rician speckle in expectation) together with an adversarial distribution-free upper bound on Parker's Bloch speckle ($\le +0.0066\ \text{ppb}$ for $l \ge 15\,\mu\text{m}$, $\le +0.0535\ \text{ppb}$ at $l=5\,\mu\text{m}$), and replace any claim of independently confirming Morel's $+0.039\pm 0.019\ \text{ppb}$ correction with a transparent sensitivity analysis showing both the $\eta_{\max}$-dependence of uniform-beam Bade–Stein scaling and the normalization-invariant radial-beam / Config A-vs.-D Floquet constraints. We also verify Morel's 4-spectrum finite-$c$ cancellation (even for asymmetric elevator velocities) and non-adiabatic Mathieu/Floquet Bloch bounds ($\le 0.00021\ \text{ppb}$ tight-binding error).
- **Newly quantified mechanism beyond prior analyses:** Combining 30-state $n=5$ Bragg TDSE dynamics with 2D $5\times 5$ CCD boxcar and Maxwell–Boltzmann thermal transfer functions identifies the Pulse-4 Bragg overdrive speckle channel — showing both that under circularly symmetric weak speckle it is bounded to $\le +0.047\ \text{ppb}$ for $l\ge 15\,\mu\text{m}$ and that only the sub-filter window $l\lesssim 5\text{--}10\,\mu\text{m}$ with $I_0/I_{\pi/2}\gtrsim 1.05\text{--}1.10$ can produce a right-sign positive bias invisible to Parker's Bloch-power scan, giving a concrete experimental test.
- **Earlier GitHub submissions on `OpenRSI-Foundation/physics-commons`:** Searching `"PC-371"` and `"PC-000371"` returned community review issue `#6237` (opened 2026-12-24 by `shiy1022`, noting that settling the anomaly requires new lab measurements and recommending quantitative bounds on named systematics from published parameters) and our prior submission `#11548`, whose three reviewer revision requests are addressed in full here and documented in [CHANGES.md](file:///workspace/submission/PC-000371/CHANGES.md).
