# PC-371: Discrepancy between cesium and rubidium recoil determinations of α

# Quantitative Bounds, Exact Phase-Formula Audits, and Non-Perturbative Speckle Analysis of the $^{133}\text{Cs}$–$^{87}\text{Rb}$ Recoil $\alpha$ Discrepancy (PC-000371)

## Result

We establish five quantitative advances constraining the $>5\sigma$ discrepancy between the UC Berkeley $^{133}\text{Cs}$ (Parker *et al.*, 2018) and LKB Paris $^{87}\text{Rb}$ (Morel *et al.*, 2020) atom-interferometry determinations of the fine-structure constant $\alpha$, verified deterministically in `0.80 s` by [verify.py](file:///workspace/submission/PC-000371/verify.py):

1. **Post-2024 QED-Resolved Covariance-Propagated Tension Decomposition:** Propagating the full CODATA 2022 / AME2020 covariance (exact cancellation of shared $R_\infty$ and $A_r(e)$, mass correlation $r(A_r(^{87}\text{Rb}), A_r(^{133}\text{Cs})) = +0.1032$) gives
   $$\alpha^{-1}(\text{Rb-20}) = 137.035\,999\,205\,19(1104), \qquad \alpha^{-1}(\text{Cs-18}) = 137.035\,999\,045\,47(2777),$$
   $$\Delta\alpha^{-1} = \alpha^{-1}(\text{Rb-20}) - \alpha^{-1}(\text{Cs-18}) = 159.718(29.754)\times 10^{-9}\quad (5.368\sigma),$$
   corresponding to $(\alpha_{\rm Cs} - \alpha_{\rm Rb})/\alpha = +1.1655(2171)\ \text{ppb}$ and $((h/m_u)_{\rm Cs} - (h/m_u)_{\rm Rb})/(h/m_u) = +2.3310(4342)\ \text{ppb}$. Reconciling the two recoil values via the $^{133}\text{Cs}/^{87}\text{Rb}$ mass ratio alone requires a $-2.331\ \text{ppb}$ ($24.9\sigma$) shift ($288.6\ \text{eV}$ in $^{133}\text{Cs}$ or $188.7\ \text{eV}$ in $^{87}\text{Rb}$). Combining Volkov (2024) and the December 2024 / 2025 Aoyama–Hayakawa–Hirayama–Nio (AHHN) Set V VEGAS resolution yields the consensus 5-loop QED coefficient $A_1^{(10)} = 5.885(54)$, which converts Fan *et al.* (2023) $a_e$ to $\alpha^{-1}(a_e) = 137.035\,999\,1595(155)$ — placing $a_e$ in **$+2.41\sigma$ tension with Rb-20** (sharpened from $+2.04\sigma$ under AHKN 2019) and **$+3.59\sigma$ tension with Cs-18** ($+1.99\sigma$ and $+3.66\sigma$ with lattice-QCD LO-HVP). Any BSM shift $\Delta a_e$ cannot reconcile Cs-18 with Rb-20 because both recoil determinations are QED-independent.
2. **Exact Path-Integral & 60-Digit Finite-$c$ Audits (Identifying Three Printed Errors in Parker 2018):**
   - *Five-pulse wavevector formula (Parker 2018 Supp. Sec. 3, p. 21):* Exact path-integral differentiation proves $\partial\Phi/\partial(\delta k_1/k) = 0$ identically, exact cancellation of all $T_1', T_2'$ terms when $\delta k_3 = \delta k_4$, and linear-in-$T$ slope weights at $(n=5, N=125)$ of $0.00\%$ (Pulse 1), $0.96\%$ (Pulse 2), $48.08\%$ (Bloch), $0.96\%$ (Pulse 3), and $50.00\%$ (Pulse 4). Parker's printed p. 21 formula leaves a non-cancelling uniform-$\delta k$ residual of $-16 n N \omega_r T_2'(\delta k/k)$ ($-9.0\%$ of $2\Phi_0$ at $T=80\ \text{ms}, T_2'=15\ \text{ms}$). Evaluated on Parker's Fig. S4 apodized beam with ballistic cloud expansion, this error biases a linear-in-$T$ slope fit by only $-0.0077$ to $-0.0415\ \text{ppb}$ (whereas naive single-$T$ division at $T=80\ \text{ms}$ would shift $\alpha$ by $-0.116$ to $-0.771\ \text{ppb}$).
   - *Gravity-gradient formula (Parker 2018 Supp. Sec. 4A, p. 24):* Exact $O(\gamma)$ path integration confirms the $n^2$ and $nN$ brackets of Zhong *et al.* (2020) Eqs. (316–317) to relative error $4.3\times 10^{-8}$ and shows Parker p. 24 omits $3TT_1' + 6T_1'T_2'$ in the $n^2$ bracket ($+0.2117\ \text{ppb}$ error at $N=0$, dropping to $+0.0081\ \text{ppb}$ at $N=125$ and $+0.0052\ \text{ppb}$ at $N=200$, negligible).
   - *60-digit retarded-phase / relativistic-action audit:* Reproduces Parker Sec. 10 $\Phi_{\delta k}$ ($+4.190858\ \text{ppb}$ in $h/m$, $-0.058749\ \text{ppb}$ pure $\omega_m/c$) and Sec. 15 Doppler ($-6.671282\ \text{ppb}$ at $v_0 = 2\ \text{m/s}$), bounds dual-Bloch shift ($+4.5\times 10^{-9}\ \text{ppb}$), mirror-height invariance ($-7.4\times 10^{-7}\ \text{ppb}$), and $v^4/(8c^2)$ action ($-3.2\times 10^{-8}\ \text{ppb}$). For Morel (2020), even with asymmetric atomic-elevator velocities ($v_0(+1)=-8.0\ \text{m/s}$, $v_0(-1)=-1.5\ \text{m/s}$), all $O(v_0/c)$ and $O(\beta/c)$ terms cancel in Eq. (3) to $+0.039258\ \text{ppb}$ in $h/m$ ($+0.019629\ \text{ppb}$ in $\alpha$), reducing to $+1.0\times 10^{-6}\ \text{ppb}$ once the $15\ \text{kHz}$ zero-velocity Raman recoil shift $2v_r/c$ is included in $k_R$.
3. **Exact Non-Perturbative Paraxial Speckle Sign Theorem & Bounds:** For any scalar paraxial field $E = A e^{i\phi}$ ($I = A^2$) on a periodic or localized transverse domain and any smooth weighting $P(I)$, integration by parts proves the exact identity
   $$\langle P(I)\,\delta k_{\rm rel}\rangle = -\frac{1}{k^2}\left\langle I P'(I)\frac{|\nabla_\perp A|^2}{A^2}\right\rangle + \frac{1}{2k^2}\left\langle P(I)\left(\frac{|\nabla_\perp A|^2}{A^2} - |\nabla_\perp\phi|^2\right)\right\rangle$$
   (verified via 2D FFT paraxial Helmholtz propagation to relative error $1.5\times 10^{-16}\text{--}1.3\times 10^{-6}$). For developed speckle ($\langle|\nabla_\perp\ln A|^2\rangle = \langle|\nabla_\perp\phi|^2\rangle$), any monotonically increasing Bloch survival $P'(I)\ge 0$ strictly enforces $\langle\delta k_{\rm speckle}\rangle \le 0$. Consequently:
   - Unmodeled Bloch-selected speckle in **Parker (2018)** biases raw $\alpha(\text{Cs})$ *low* — the **opposite sign** to the $+1.166\ \text{ppb}$ Cs–Rb mismatch. We also identify an omitted survival denominator $D = 1 - (I_c/I_0)^{w_0^2/(4\sigma_c^2)}$ ($1/D = 1.52\times$ at $\sigma_c = 0.6\ \text{mm}$, $13.05\times$ at $\sigma_c = 2.2\ \text{mm}$) in Parker p. 22's analytic formula.
   - In **Morel (2020)**, Bloch-selected speckle has the right sign, but Bade–Stein inverse-Mills universality calibrated directly to Morel Extended Data Fig. 4b ($-1.0\ \text{ppb}$ in $h/m$ at $50\%$ intensity, $\eta = 0.60$) constrains the operating-point bias to $\delta\alpha/\alpha \in [-0.0697, -0.0209]\ \text{ppb}$ for $\eta\in[0.96, 0.99]$ ($-0.0384\ \text{ppb}$ at $\eta = 0.98$, matching Morel's $+0.039\pm 0.019\ \text{ppb}$ correction; $>16\times$ too small to explain $1.166\ \text{ppb}$).
4. **30-State Multi-Port $n=5$ Bragg TDSE — Identification & Bound of the Sub-Filter Pulse-4 Overdrive Speckle Channel:** Exact 30-state $n=5$ Bragg TDSE propagation (reproducing Parker 2016 Fig. 3's $\Omega_{\pi/2} = 7.806\,\omega_r$ at $\tau=14.5\,\mu\text{s}$ and the parasitic $n_p=1$ zero $|p_1|^2 = 8.29\times 10^{-5}$ at $\tau=17.0\,\mu\text{s}$) shows that at Parker's nominal $109\,\mu\text{s}$ width, the Pulse-4 interference contrast weight $W_4(I) = 2|t_4||r_4|$ has steep *negative* logarithmic slope $d\ln W_4/d\ln I = -0.223, -0.713, -1.570$ at $I/I_{\pi/2} = 1.00, 1.02, 1.05$ ($14.2\times$ stronger than Morel's $n=1$ Raman at $1.02\,I_{\pi/2}$). Because Pulse 4 carries $50.0\%$ of the linear-in-$T$ phase slope, over-driving $I_0/I_{\pi/2} > 1.04$ flips $S_4 = \langle u W_4'\rangle/\langle W_4\rangle$ negative ($S_4 = -1.175$ at $1.10$ for $\sigma_c = 2.2\ \text{mm}$ on the Fig. S4 apodized beam), generating **positive** extra recoil $\delta\alpha/\alpha > 0$ — the *same sign* as $\alpha_{\rm Cs} > \alpha_{\rm Rb}$ — while remaining invisible to Parker's Fig. S5 Bloch-power scan. Using exact 2D transfer functions for Parker's $5\times 5$ CCD boxcar filter ($31.25\,\mu\text{m}$) and 2D Maxwell–Boltzmann thermal averaging ($v_{\rm th}=5.00\ \text{mm/s}$: $d_{\rm Bloch}=40.0\,\mu\text{m}$ vs. $d_{\rm Bragg}=0.545\,\mu\text{m}$), Parker's filtered CCD bound $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ rigorously caps this channel at $\delta\alpha_{\rm Bragg4} \le +0.0467\ \text{ppb}$ (cancelled by Bloch to $+0.0013\ \text{ppb}$ net) for all correlation scales $l \ge 15\,\mu\text{m}$, leaving **only** the sub-filter high-$q$ corner $l \sim 5\text{--}10\,\mu\text{m}$ (where boxcar suppression is $21\text{--}151\times$, Bloch thermal smoothing is $4\text{--}8\times$, and Bragg sees $99.2\text{--}99.8\%$ unsmoothed; up to $+0.99\ \text{ppb}$ gross / $+0.63\ \text{ppb}$ net at $l=5\,\mu\text{m}, I_0/I_{\pi/2}=1.10$ with $\sigma_I \le 0.15\%$) experimentally unconstrained and directly testable via a Pulse-4 intensity scan across $I_4/I_{\pi/2}\in[0.90, 1.15]$.
5. **Exact Open-Boundary Wannier–Stark Floquet Multi-Band Bloch TDSE Audit:** Reproduces Parker Fig. S5 ($P_{125} = 0.2205$ at $U_0=10\,E_r$, $0.7149$ at $12\,E_r$) and Morel Extended Data Fig. 4b ($P_{500} = 0.5045$ at $U_0=22\,E_r$, $0.9813$ at $30\,E_r$). Exact non-adiabatic phase gradients are $d\phi_{\rm WS}/d\ln U_0 = -201.30\ \text{rad}$ (Parker at $10\,E_r$, $+22.6\%$ above Parker Sec. 6's $-164.2\ \text{rad}$ adiabatic estimate) and $-525.29\ \text{rad}$ (Morel at $44\,E_r$ vs. Morel Eq. 5 tight-binding $-471.51\ \text{rad}$, with exact Mathieu offset $-0.2607\,E_r$), strictly bounding vertical-gradient Bloch light-shift systematics to $\le 0.0013\ \text{ppb}$ (Parker, $10\%$ lattice imbalance at $z_R=35\ \text{m}$) and $\le 0.00021\ \text{ppb}$ tight-binding error ($0.0021\ \text{ppb}$ unaveraged full shift, Morel at $z_R=96.7\ \text{m}$).

## Claim

`partial result`

**Scope and honesty statement:** PC-000371 is an open experimental metrology anomaly ($5.368\sigma$ between Parker *et al.* 2018 and Morel *et al.* 2020). No theoretical reanalysis without new laboratory recoil or atomic-mass measurements can prove which experiment (or whether both) contains an unmeasured hardware fault, nor establish a new measured value of $\alpha$. Accordingly, this submission is explicitly a **partial result**: it delivers exact mathematical sign theorems, audited phase-formula corrections, 60-digit relativistic kinematic exclusions, exact Floquet/TDSE systematic bounds, an updated post-AHHN24 tension decomposition, a 12-class quantitative elimination matrix narrowing the space of viable explanations, and a concrete experimental diagnostic targeting the remaining unconstrained sub-filter Bragg-overdrive window.

## Which open part

We address the theoretical and systematic-analysis part of PC-000371: *identifying which proposed physical mechanisms and published equations can or cannot account for the $+1.1655(2171)\ \text{ppb}$ ($\Delta\alpha/\alpha$) mismatch between the 2018 $^{133}\text{Cs}$ and 2020 $^{87}\text{Rb}$ recoil determinations without violating the experiments' published internal consistency checks, and establishing the post-2024 QED-resolved three-way comparison against the electron magnetic anomaly $a_e$ (Fan et al. 2023).*

What remains open experimentally (as of December 2026) is: (i) an independent sub-$0.1\ \text{ppb}$ recoil determination of $\alpha$ (e.g., Berkeley OSCI $^{133}\text{Cs}$, LKB upgraded $^{87}\text{Rb}$, or single-photon Sr/Yb clock interferometry); (ii) direct high-resolution ($l \lesssim 5\,\mu\text{m}$) wavefront/speckle characterization and Pulse-4 Bragg intensity scans on the Berkeley apparatus; and (iii) an independent sub-$0.05\ \text{ppb}$ Penning-trap re-measurement of $A_r(^{133}\text{Cs})/A_r(^{87}\text{Rb})$.

## Derivation

### 1. Post-2024 Covariance-Propagated Tension Decomposition

Using $\alpha^2 = \frac{2 R_\infty}{c}\frac{A_r(X)}{A_r(e)}\frac{h}{m(X)}$ with CODATA 2022 inputs (`arXiv:2409.03787`, Tables `tab:rmass20`, `tab:ccpdata`):
- $h/m(^{87}\text{Rb}) = 4.591\,359\,258\,90(65)\times 10^{-9}\ \text{m}^2\,\text{s}^{-1}$ ($u_r = 1.416\times 10^{-10}$, Morel 2020);
- $h/m(^{133}\text{Cs}) = 3.002\,369\,472\,1(12)\times 10^{-9}\ \text{m}^2\,\text{s}^{-1}$ ($u_r = 3.997\times 10^{-10}$, Parker 2018);
- $A_r(^{87}\text{Rb}) = 86.909\,180\,529\,1(65)$ ($u_r = 7.479\times 10^{-11}$), $A_r(^{133}\text{Cs}) = 132.905\,451\,958\,5(86)$ ($u_r = 6.471\times 10^{-11}$), correlation $r(A_r(^{87}\text{Rb}), A_r(^{133}\text{Cs})) = +0.1032$;
- $A_r(e) = 5.485\,799\,090\,441(97)\times 10^{-4}$ ($u_r = 1.768\times 10^{-11}$), $R_\infty = 10\,973\,731.568\,157(12)\ \text{m}^{-1}$ ($u_r = 1.094\times 10^{-12}$), $c = 299\,792\,458\ \text{m}\,\text{s}^{-1}$ exact.

In the recoil ratio $\alpha(\text{Cs})/\alpha(\text{Rb}) = \sqrt{\frac{A_r(^{133}\text{Cs})\,h/m(^{133}\text{Cs})}{A_r(^{87}\text{Rb})\,h/m(^{87}\text{Rb})}}$, the shared inputs $R_\infty$ and $A_r(e)$ cancel identically, and the positive AME2020 mass correlation reduces the relative variance to
$$u_r^2\!\left(\frac{(h/m_u)_{\rm Cs}}{(h/m_u)_{\rm Rb}}\right) = u_r^2(h/m_{\rm Cs}) + u_r^2(h/m_{\rm Rb}) + u_r^2(A_{r,\rm Cs}) + u_r^2(A_{r,\rm Rb}) - 2 r_{\rm Rb,Cs} u_r(A_{r,\rm Cs}) u_r(A_{r,\rm Rb}),$$
yielding $u_r(\Delta\alpha/\alpha) = 0.2171\ \text{ppb}$ and $\Delta\alpha^{-1} = 159.718(29.754)\times 10^{-9}$ ($5.368\sigma$, vs. $5.345\sigma$ uncorrelated and $5.49\sigma$ with originally published masses). Explaining the $+2.3310\ \text{ppb}$ mismatch in $h/m_u$ purely via $A_r(^{133}\text{Cs})/A_r(^{87}\text{Rb})$ (whose correlated relative uncertainty is $0.0937\ \text{ppb}$) requires a $24.9\sigma$ mass error ($\Delta m c^2 = 288.6\ \text{eV}$ in $^{133}\text{Cs}$ or $188.7\ \text{eV}$ in $^{87}\text{Rb}$).

For $a_e$, inverting $a_e(\alpha) = \sum_{n=1}^5 C_e^{(2n)}(\alpha/\pi)^n + a_e(\text{weak}) + a_e(\text{had})$ against Fan *et al.* (2023) $a_e(\text{exp}) = 1.159\,652\,180\,59(13)\times 10^{-3}$ with CODATA 2022 coefficients ($C_e^{(2)}=0.5$, $C_e^{(4)}=-0.328\,478\,444\,00$, $C_e^{(6)}=1.181\,234\,017$, $C_e^{(8)}=-1.911\,322\,138\,91(88)$, $A_2^{(10)}(m_e/m_\mu)=-0.003\,82(39)$, $a_e(\text{weak})=0.030\,53(23)\times 10^{-12}$, $a_e(\text{had},e^+e^-)=1.693(12)\times 10^{-12}$):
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

### 2. Exact Path-Integral & 60-Digit Relativistic Phase Audits

#### 2.1 Five-Pulse Wavevector Sensitivity (Parker 2018 Supp. Sec. 3, p. 21)
For the simultaneous conjugate asymmetric Ramsey–Bordé geometry (`U_L`: $[+2nk_1, 0, +2Nk_B, 0, +2nk_4]$, `U_R`: $[0, +2nk_2, +2Nk_B, +2nk_3, 0]$, `L_L`: $[+2nk_1, -2nk_2, -2Nk_B, -2nk_3, 0]$, `L_R`: $[0, 0, -2Nk_B, 0, -2nk_4]$ at times $0, T, T+T_1', T+T_1'+T_2', 2T+T_1'+T_2'$), evaluating the exact classical action plus laser phase and Storey–Cohen-Tannoudji separation phase $-\bar p(z_L - z_R)$ for $\Phi = \Phi_U - \Phi_L$ gives $\Phi_0 = 16n(n+N)\omega_r T$ and exact first-order sensitivities (verified by complex-step differentiation to relative error $9.79\times 10^{-16}$):
$$\delta\Phi_{\rm exact} = 8n^2\omega_r T\frac{\delta k_2}{k} + 16nN\omega_r T\frac{\delta k_B}{k} + \left[8n^2\omega_r T - 8n^2\omega_r(T_1'+T_2') - 16nN\omega_r T_2'\right]\frac{\delta k_3}{k}$$
$$\qquad\quad + \left[16n(n+N)\omega_r T + 8n^2\omega_r(T_1'+T_2') + 16nN\omega_r T_2'\right]\frac{\delta k_4}{k}.$$
Notice $\partial\Phi/\partial(\delta k_1/k) \equiv 0$, all $T_1', T_2'$ terms cancel identically when $\delta k_3 = \delta k_4$, and the five coefficients sum exactly to $2\Phi_0 = 32n(n+N)\omega_r T$. Crucially, for linear-in-$T$ slope extraction at $(n=5, N=125)$, **Pulse 4 carries $50.00\%$** and **Bloch carries $48.08\%$** of the total wavevector sensitivity.

In contrast, Parker (2018) Supp. Sec. 3 (p. 21) prints $-16n^2\omega_r T_1' - 16nN\omega_r(T_1'+T_2')$ on $\delta k_3$ and $+16n^2\omega_r T_1' + 16nN\omega_r T_1'$ on $\delta k_4$, which fails to cancel by $-16nN\omega_r T_2'(\delta k/k)$ even for a uniform constant shift $\delta k$. Because this residual is $T$-independent at fixed $T_1', T_2'$, evaluating the Gouy shift $\frac{1}{2k^2}\Delta_\perp A/A$ on Parker's Fig. S4 apodized beam with ballistic cloud expansion ($\sigma_0 = 0.6\ \text{mm}$, $t_{\rm launch}=120\ \text{ms}$, $T\in\{5,10,20,40,60,80\}\ \text{ms}$) shows that a linear-in-$T$ slope fit absorbs almost all of the printed error (leaving only $-0.0077$ to $-0.0415\ \text{ppb}$), whereas single-$T$ division at $T=80\ \text{ms}$ would err by $-0.1164$ to $-0.7713\ \text{ppb}$.

#### 2.2 Gravity Gradient (Parker 2018 Supp. Sec. 4A, p. 24) & Table 1 Sign Check
Solving the exact harmonic trajectory $z'' = \gamma z$ across all four arms yields the exact $O(\gamma)$ phase (matching Zhong *et al.* 2020 Eqs. 309, 316–317 to relative error $4.31\times 10^{-8}$ for $N=0, 125, 200$):
$$\Delta\Phi_\gamma = \frac{4}{3}n^2\omega_r T\gamma\left[2T^2 + 3T(T_1'+T_2') + 3(T_1'+T_2')^2\right] + \frac{8}{3}nN\omega_r T\gamma\left[T^2 + 3TT_2' + 3T_2'^2\right].$$
Parker (2018) p. 24 prints $n[2T^2 + 3TT_2' + 3(T_1'^2+T_2'^2)]$, omitting $3TT_1' + 6T_1'T_2'$ (which breaks $T'=T_1'+T_2'$ invariance at $N=0$). At $\gamma = 3.08\times 10^{-6}\ \text{s}^{-2}, T=80\ \text{ms}, T_1'=5\ \text{ms}, T_2'=15\ \text{ms}$, the omitted term is $+0.2117\ \text{ppb}$ at $N=0$, but shrinks by $n/(n+N)$ to $+0.0081\ \text{ppb}$ ($N=125$) and $+0.0052\ \text{ppb}$ ($N=200$). Separately, Parker Table 1 (p. 11) lists `Gouy phase` ($-2.60\ \text{ppb}$) and `Beam Alignment` ($+0.05\ \text{ppb}$) with opposite signs despite both reducing $k_{\rm eff}$; however, Parker's Fig. S6 comparison of the apodized vs. unapodized $5.7\ \text{mm}$ Gaussian beam (whose Gouy shifts differ by $1.47\ \text{ppb}$ yet agree to $\sim 0.3\pm 0.4\ \text{ppb}$) confirms the physical Gouy sign was correctly applied in the data analysis.

#### 2.3 60-Digit Exact Finite-$c$, Chirp, Doppler, and Relativistic-Action Audit
Using 60-digit `Decimal` arithmetic on the exact retarded phases $\phi_{\rm up}(z,t) = -\int_0^{t-z/c}\omega_1(t')dt'$ and $\phi_{\rm dn}(z,t) = -\int_0^{t-(2z_M-z)/c}(\omega_2(t')+s\omega_m)dt'$ (with Parker's constant-sum ramp $\omega_1(t)+\omega_2(t)=2\omega_L$, $s=-1$ Upper, $s=+1$ Lower) and the relativistic action correction $+\frac{m}{8c^2}\int v^4 dt$:
- **Parker (2018):** Pure $\omega_m/c$ gives $-0.058749\ \text{ppb}$ in $h/m$; gravitational $\Phi_{\delta k}$ ($g=9.8\ \text{m/s}^2$) gives $+4.190858\ \text{ppb}$ (with or without ramp); Doppler ($v_0=2\ \text{m/s}$) gives $-6.671282\ \text{ppb} = -v_0/c$ (all matching Sec. 10 & Sec. 15 to 7 digits). Dual-ramp Bloch frequency shifts cancel between Upper and Lower to $+4.49\times 10^{-9}\ \text{ppb}$; mirror position $z_M\in[1.6, 5.0]\ \text{m}$ changes $\Phi$ by $-7.4\times 10^{-7}\ \text{ppb}$; $v^4/(8c^2)$ action shifts $h/m$ by $-3.2\times 10^{-8}\ \text{ppb}$.
- **Morel (2020):** Solving the exact retarded-phase Ramsey–Bordé root $\Phi(\delta\omega_{\rm step})=0$ across all four spectra $(\epsilon_R=\pm 1, \epsilon_B=\pm 1)$ even with highly asymmetric atomic-elevator velocities ($v_0(+1)=-8.0\ \text{m/s}$, $v_0(-1)=-1.5\ \text{m/s}$) reproduces the $\sim 1.0\ \text{Hz}$ $\epsilon_R$-asymmetry of Fig. 3a ($+14\,256\,800.01\ \text{Hz}$ vs. $-14\,256\,801.00\ \text{Hz}$) and cancels all $O(v_0/c)$ and $O(\beta/c)$ terms to $+0.039258\ \text{ppb}$ in $h/m$ ($+0.019629\ \text{ppb}$ in $\alpha$). Subtracting $2v_r/c = +0.039257\ \text{ppb}$ (the $15\ \text{kHz}$ Raman recoil shift absorbed in Morel's zero-velocity $k_R$) leaves $+1.01\times 10^{-6}\ \text{ppb}$. Relativistic and finite-$c$ kinematics are therefore excluded at $< 0.02\ \text{ppb}$ in both experiments.

### 3. Exact Non-Perturbative Speckle Sign Theorem, Transfer Functions, and $n=5$ Bragg TDSE

#### 3.1 Exact Non-Perturbative Integration-by-Parts (IBP) Identity & Sign Corollary
In the paraxial scalar Helmholtz approximation (Bade *et al.* 2018, `arXiv:1712.04023`), writing $E(\mathbf{r}_\perp,z) = A e^{i\phi}$ ($I = A^2$), the local relative photon momentum shift is $\delta k_{\rm rel} = \frac{1}{2k^2}\left(\frac{\Delta_\perp A}{A} - |\nabla_\perp\phi|^2\right)$. Multiplying by any smooth intensity weight $P(I)$ and integrating by parts on a periodic or localized domain (vanishing boundary flux):
$$\left\langle P(I)\frac{\Delta_\perp A}{A}\right\rangle = -\left\langle \nabla_\perp\!\left(\frac{P(I)}{A}\right)\cdot\nabla_\perp A\right\rangle = -\left\langle \left(2A P'(I) - \frac{P(I)}{A}\right)\frac{|\nabla_\perp A|^2}{A}\right\rangle = -2\left\langle I P'(I)\frac{|\nabla_\perp A|^2}{A^2}\right\rangle + \left\langle P(I)\frac{|\nabla_\perp A|^2}{A^2}\right\rangle.$$
Substituting into $\langle P(I)\,\delta k_{\rm rel}\rangle$ yields the **exact non-perturbative identity** (requiring neither Gaussian statistics nor $\sigma_I \ll 1$):
$$\langle P(I)\,\delta k_{\rm rel}\rangle = -\frac{1}{k^2}\left\langle I P'(I)\frac{|\nabla_\perp A|^2}{A^2}\right\rangle + \frac{1}{2k^2}\left\langle P(I)\left(\frac{|\nabla_\perp A|^2}{A^2} - |\nabla_\perp\phi|^2\right)\right\rangle.$$
Verified on a $256\times 256$ 2D FFT angular-spectrum propagated speckle field ($l=120\,\mu\text{m}, z=0.50\ \text{m}, \sigma_I=12.74\%$): relative error is $1.65\times 10^{-15}$ ($P=1$), $1.51\times 10^{-16}$ ($P=I$), $1.34\times 10^{-6}$ (monotonic Bloch $P'(I)>0 \implies -71.80\ \text{ppb}$), and $1.16\times 10^{-11}$ (over-driven Bragg $P'(I)<0 \implies +45.53\ \text{ppb}$).

**Sign Obstruction Corollary:** For developed speckle ($\langle|\nabla_\perp\ln A|^2\rangle = \langle|\nabla_\perp\phi|^2\rangle$), the second term vanishes and any monotonically increasing survival $P'(I) \ge 0$ strictly enforces $\langle\delta k_{\rm rel}\rangle_P \le 0$. Because raw extracted $\alpha$ satisfies $\alpha_{\rm raw} = \alpha_{\rm true}(1 + \delta k_{\rm rel})$:
- **Parker (2018):** Unmodeled Bloch-selected speckle biases $\alpha_{\rm raw}(\text{Cs})$ *negative* (too low) — the **wrong sign** to explain $\alpha(\text{Cs-18}) > \alpha(\text{Rb-20})$ by $+1.166\ \text{ppb}$. Correcting unmodeled Bloch speckle in Parker can only *widen* the discrepancy.
- **Morel (2020):** Bloch-selected speckle biases $\alpha_{\rm raw}(\text{Rb})$ *negative* (right sign), but for Gaussian speckle with step efficiency $\eta$, Bade–Stein universality gives $\langle\delta k_{\rm rel}\rangle_\eta \propto -\lambda(\eta)$ where $\lambda(\eta) = \frac{1}{\sqrt{2\pi}\eta}\exp(-x_c^2/2)$, $x_c = \sqrt{2}\operatorname{erfinv}(1-2\eta)$ is the inverse Mills ratio. Calibrating directly to Morel Extended Data Fig. 4b ($-1.0\ \text{ppb}$ in $h/m$, i.e. $-0.50\ \text{ppb}$ in $\alpha$, at $50\%$ intensity where $\eta = 0.60$, $\lambda(0.60)=0.6439$) yields $\delta\alpha/\alpha = -0.0697\ \text{ppb}$ ($\eta=0.96$), **$-0.0384\ \text{ppb}$ ($\eta=0.98$, matching Morel Table 1's $+0.039\pm 0.019\ \text{ppb}$ correction)**, and $-0.0209\ \text{ppb}$ ($\eta=0.99$) — more than $16\times$ below $1.166\ \text{ppb}$.

#### 3.2 Parker Sec. 3 Formula Audit, Fig. S4 Apodized Profile, & Boxcar/Thermal Transfer Functions
For stationary speckle with 2D Laplacian $r_I^{(2)} = \nabla_\perp^2 C_\eta(0) = -4\sigma_I^2/l^2$, the exact IBP identity gives $\langle\delta k_{\rm rel}\rangle_P = +\frac{r_I^{(2)}}{4k^2} S_P$ where $S_P = \langle I_{\rm bg} P'(I_{\rm bg})\rangle/\langle P(I_{\rm bg})\rangle$. For a Gaussian beam $I_{\rm bg}(r) = I_0 e^{-2r^2/w_0^2}$, cloud width $\sigma_c$, and step selection $P = \Theta(I - I_c)$ ($\beta = w_0^2/(4\sigma_c^2)$, $u_c = I_c/I_0$), the conditional average over surviving atoms requires dividing by the survival fraction $D = 1 - u_c^\beta$, yielding $\langle\delta k_{\rm rel}\rangle = \frac{r_I^{(2)}w_0^2}{16k^2\sigma_c^2}\frac{u_c^\beta}{1-u_c^\beta}$ (multiplicative speckle; $u_c^{\beta-1}/(1-u_c^\beta)$ for additive constant-variance speckle). Parker (2018) p. 22 omits $D$ ($1/D = 1.52\times$ at $\sigma_c = 0.6\ \text{mm}$, $13.05\times$ at $\sigma_c = 2.2\ \text{mm}$). Digitizing Parker's actual apodized beam profile (Fig. S4) gives an accurate flat-top fit $I_{\rm apod}(r) = e^{-2(r/w)^2}(1 + 1.958(r/w)^2 + 0.460(r/w)^4)$ ($w = 2.075\ \text{mm}$, max residual $0.80\%$; super-Gaussian $p=3.007, w=2.870\ \text{mm}$), on which $S_{\rm Bloch}(\sigma_c=2.2\ \text{mm}, u_c=0.85) = +3.410$.

For a Gaussian speckle power spectrum $S_I(\mathbf{q}) \propto e^{-q^2 l^2 / 4}$, Parker's $5\times 5$ pixel ($L = 31.25\,\mu\text{m}$) CCD boxcar filter attenuates $r_I^{(2)}$ by $T_{\rm box}(l) = \frac{I_0(L/l)\,I_2(L/l)}{I_0(0)\,I_2(0)}$ with $I_{2m}(\rho) = \int_0^\infty x^{2m} e^{-x^2}\operatorname{sinc}_{\rm rad}^2(\rho x)\,dx$. Over pulse duration $\tau$, 2D Maxwell–Boltzmann thermal motion ($v_{\rm th} = \sqrt{k_B T/m_{\rm Cs}} = 5.002\ \text{mm/s}$ at $0.4\,\mu\text{K}$, $d_{\rm th}=v_{\rm th}\tau$) attenuates $r_I^{(2)}$ by $T_{\rm th}(l, d_{\rm th}) = 2\int_0^\infty x^3 e^{-x^2} F_{\rm th}(2x d_{\rm th}/l)\,dx$, where $F_{\rm th}(u) = \frac{\sqrt{2\pi}}{u}\operatorname{erf}(u/\sqrt{2}) - \frac{2}{u^2}(1-e^{-u^2/2})$ is exact in closed form. Because $d_{\rm Bloch}(8\ \text{ms}) = 40.02\,\mu\text{m} \gg d_{\rm Bragg}(109\,\mu\text{s}) = 0.545\,\mu\text{m}$, short-scale speckle at $l = 5\text{--}10\,\mu\text{m}$ is suppressed $21\text{--}151\times$ by the CCD filter and $4\text{--}8\times$ during Bloch oscillations, yet remains $99.2\text{--}99.8\%$ unsmoothed during Bragg pulses.

#### 3.3 Exact 30-State Multi-Port $n=5$ Bragg TDSE & Pulse-4 Overdrive Channel
Solving the 1D 30-state multi-port $n=5$ Bragg TDSE ($m\in[-12,17]$, $E_m = 4m(m-5)\hbar\omega_r$, $V(t) = 2\Omega\exp(-t^2/(2\tau^2))$, Parker 2016 Eq. 98) by Strang splitting reproduces $\Omega_{\pi/2} = 7.806\,\omega_r$ at $\tau=14.5\,\mu\text{s}$ (Parker 2016 Fig. 3: $7.81\,\omega_r$) and the parasitic $n_p=1$ zero $|p_1|^2 = 8.29\times 10^{-5}$ at $\tau=17.0\,\mu\text{s}$ ($6\tau=102\,\mu\text{s}$), with $\Omega_{\pi/2} = 7.574\,\omega_r$ at Parker's nominal $6\tau = 109\,\mu\text{s}$. Because $n=5$ Bragg Rabi frequency scales steeply ($\sim I^5$ perturbatively), the Pulse-4 interference contrast weight $W_4(I) = 2|t_4(I)||r_4(I)|$ has a negative logarithmic slope already at nominal intensity: $d\ln W_4/d\ln I = -0.223, -0.713, -1.570$ at $I/I_{\pi/2} = 1.00, 1.02, 1.05$ ($14.2\times$ stronger than Morel's $n=1$ Raman pulse $-0.0504$ at $1.02$). Integrating $S_4 = \langle u W_4'(u)\rangle/\langle W_4(u)\rangle$ over Parker's Fig. S4 apodized beam weighted by Bloch ($I_{\rm bg}\ge 0.85$) and three prior Bragg pulses ($W^3$) shows $S_4$ flips negative for $I_0/I_{\pi/2} > 1.04$ ($\sigma_c=2.2\ \text{mm}$, reaching $-1.175$ at $1.10$) or $>1.02$ ($\sigma_c=0.6\ \text{mm}$, reaching $-1.937$ at $1.10$).

Using Pulse 4's exact slope weight $f_4 = 0.5000$ and Bloch's $f_B = 0.4808$ under Parker's filtered CCD ceiling $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ at $I_0/I_{\pi/2}=1.10, \sigma_c=2.2\ \text{mm}$:

| $l\ (\mu\text{m})$ | $T_{\rm box}(31.25\,\mu\text{m})$ | $T_{\rm Bloch}(8\ \text{ms})$ | $T_{\rm Bragg}(109\,\mu\text{s})$ | $\sigma_{I,\max}$ | $\delta\alpha_{\rm Bragg4}/\alpha$ (ppb) | $\delta\alpha_{\rm Bloch}/\alpha$ (ppb) | $\delta\alpha_{\rm net}/\alpha$ (ppb) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $5.0$ | $0.00660$ ($151.4\times$) | $0.13099$ | $0.99218$ | $0.152\%$ | $+0.9904$ | $-0.3649$ | $+0.6255$ |
| $10.0$ | $0.04759$ ($21.0\times$) | $0.24665$ | $0.99802$ | $0.113\%$ | $+0.1383$ | $-0.0954$ | $+0.0429$ |
| $15.0$ | $0.14113$ ($7.1\times$) | $0.34766$ | $0.99912$ | $0.099\%$ | $+0.0467$ | $-0.0453$ | $+0.0013$ |
| $20.0$ | $0.27285$ ($3.7\times$) | $0.43506$ | $0.99950$ | $0.095\%$ | $+0.0242$ | $-0.0293$ | $-0.0052$ |
| $30.0$ | $0.51985$ ($1.9\times$) | $0.57427$ | $0.99978$ | $0.103\%$ | $+0.0127$ | $-0.0203$ | $-0.0076$ |

Thus, for all resolved scales $l \ge 15\,\mu\text{m}$, Pulse-4 Bragg speckle is bounded to $\le +0.047\ \text{ppb}$ (and cancelled by Bloch). Only in the sub-filter window $l \lesssim 5\text{--}10\,\mu\text{m}$ with $I_0/I_{\pi/2}\gtrsim 1.05\text{--}1.10$ can this mechanism produce $+0.1\text{--}1.0\ \text{ppb}$ positive bias (invisible to Parker Fig. S5's Bloch-power scan, directly testable by scanning Pulse-4 intensity across $I_4/I_{\pi/2}\in[0.90, 1.15]$).

### 4. Exact Open-Boundary Wannier–Stark Floquet Multi-Band Bloch TDSE Audit

In the accelerated blue-detuned optical lattice $H(q) = \operatorname{diag}((q+2m)^2 + U_0/2) - (U_0/4)T_{\rm mat}$ (in $E_r = \hbar\omega_r$ units, $m\in[-22,22]$), we construct the exact 1-period open-boundary Wannier–Stark Floquet operator $F = S U_1$ (where $(S\psi)_m = \psi_{m-1}$ shifts the Brillouin zone and absorbs Landau–Zener continuum leakage at $+M_{\rm trunc}$) via 160-step Strang splitting and extract the dominant ground-band Wannier–Stark resonance $\lambda_{\rm WS}$ ($P_N = |\lambda_{\rm WS}|^{2N}$, $\phi_{\rm WS} = N\arg\lambda_{\rm WS}$):
- **Parker (2018) Cs ($N=125, \tau_B=8\ \text{ms}, s_{\rm osc}=0.8309$):** $P_{125} = 0.0019, 0.2205, 0.7149$ at $U_0 = 8, 10, 12\,E_r$ (reproducing Parker Fig. S5's threshold $I_c/I_0\approx 0.85$). At $U_0=10\,E_r$, exact $d\phi_{\rm WS}/d\ln U_0 = -201.30\ \text{rad}$ ($+22.6\%$ above Parker Sec. 6's $-164.22\ \text{rad}$ adiabatic estimate). Because upper and lower arms have identical separation $2nv_r T$ at $t_B$, the uniform vertical gradient $|d\ln I/dz| = 2z/z_R^2 = 4.90\times 10^{-4}\ \text{m}^{-1}$ ($z_R=35\ \text{m}, z=0.3\ \text{m}$) cancels between $\Phi_U$ and $\Phi_L$; the curvature term is $7.55\times 10^{-6}\ \text{ppb}$ and even a $10\%$ upper/lower lattice intensity imbalance gives only **$0.00129\ \text{ppb} < 0.003\ \text{ppb}$** (single-IF uncancelled bound: $0.0129\ \text{ppb}$).
- **Morel (2020) Rb ($N=500, \tau_B=6\ \text{ms}, s_{\rm osc}=0.2843$):** $P_{500} = 0.5045, 0.9813, 0.9997$ at $U_0 = 22, 30, 44\,E_r$ (matching Extended Data Fig. 4b's $50\%$-power survival). At $U_0=44\,E_r$, exact $d\phi_{\rm WS}/d\ln U_0 = -525.29\ \text{rad}$ vs. Morel Eq. (5) tight-binding $-471.51\ \text{rad}$ (exact Mathieu ground-band energy sits $-0.2607\,E_r$ below $\sqrt{U_0}$, matching $-\frac{1}{4}-\frac{1}{16\sqrt{44}} = -0.2594\,E_r$). With Morel's $z_R = \pi w_0^2/\lambda = 96.7\ \text{m}$ ($|d\ln I/dz| = 6.42\times 10^{-5}\ \text{m}^{-1}$ at $z=0.3\ \text{m}$) and $dz_R = 2v_r T_R = 0.235\ \text{mm}$, the full unaveraged shift is $0.00209\ \text{ppb}$ and the tight-binding error is **$0.00021\ \text{ppb} < 0.002\ \text{ppb}$**.

### 5. Quantitative 12-Class Systematic Elimination Matrix

| # | Systematic / Input Class | Max Possible $|\delta\alpha/\alpha|$ or Tension | Sign vs. Cs > Rb ($+1.166\ \text{ppb}$) | Status & Primary Constraint |
| :---: | :--- | :---: | :---: | :--- |
| 1 | 5-loop QED $A_1^{(10)}$ / Hadronic HVP | $0.00\ \text{ppb}$ on Cs–Rb | Cannot move Cs–Rb | **Excluded** (recoil is QED-independent; AHHN24 resolves $A_1^{(10)}=5.885(54)$) |
| 2 | BSM $\Delta a_e$ | $0.00\ \text{ppb}$ on Cs–Rb | Cannot move Cs–Rb | **Excluded** for Cs–Rb (affects only $a_e$ vs. recoil) |
| 3 | Atomic mass ratio $A_r(^{133}\text{Cs})/A_r(^{87}\text{Rb})$ | Requires $24.9\sigma$ ($189\text{--}289\ \text{eV}$) | Either | **Strongly disfavored** (unreplicated Penning-trap systematic would need $25\sigma$) |
| 4 | Finite-$c$, Doppler, laser chirp, $v^4/(8c^2)$ | $< 0.02\ \text{ppb}$ (both) | N/A | **Excluded** (Module 2C 60-digit exact retarded-phase audit) |
| 5 | Parker Supp. Sec. 3 & 4A printed formulas | $\le 0.042\ \text{ppb}$ (slope); $0.008\ \text{ppb}$ (GG) | Wrong / negligible | **Excluded** under $T$-slope fit (single-$T$ division would give $-0.12\text{--}-0.77\ \text{ppb}$) |
| 6 | Non-adiabatic Bloch light shift / Mathieu error | $\le 0.0013\ \text{ppb}$ (Cs); $\le 0.0002\ \text{ppb}$ (Rb) | Negligible | **Excluded** (Module 4 Wannier–Stark Floquet TDSE) |
| 7 | Monotonic Bloch-selected speckle — Parker (Cs) | Strictly $\delta\alpha \le 0$ | **Opposite sign** | **Excluded by exact IBP Sign Theorem** (Module 3A) |
| 8 | Monotonic Bloch-selected speckle — Morel (Rb) | $[-0.070, -0.021]\ \text{ppb}$ ($\eta\in[0.96,0.99]$) | Right sign, $>16\times$ too small | **Excluded** (Module 3B Bade–Stein calibration to Ext. Data Fig. 4b) |
| 9 | Cold-cloud refractive index ($n-1$) — blue detuned | $n-1 < 0$ for $\Delta > 0$ ($\le 0.03\ \text{ppb}$ Cs, $<10^{-3}$ Rb) | Opposite sign in Cs | **Excluded** (blue detuning gives $\delta k < 0$; density tests null in both) |
| 10 | Macroscopic Gouy / wavefront curvature | Tested via Parker Fig. S6 & Morel $N_B, T_R$ | Constrained | **Tightly constrained** (requires unmodeled $T$-linear or $N_B$-linear wavefront fault) |
| 11 | Parker Bragg diffraction phase / parasitic paths | Tested via $T$-extrapolation & $N$-scaling | Constrained | **Partially constrained** ($T$-independent $\Phi_0$ cancels; only $d\Phi_0/dT$ survives, $\pm 0.08\ \text{ppb}$) |
| 12 | **Sub-filter ($l\lesssim 5\text{--}10\,\mu\text{m}$) Pulse-4 $n=5$ Bragg overdrive speckle (Parker)** | **$\le +0.047\ \text{ppb}$ ($l\ge 15\,\mu\text{m}$); up to $+0.63\text{--}+0.99\ \text{ppb}$ ($l=5\,\mu\text{m}, I_0/I_{\pi/2}=1.10$)** | **Right sign ($>0$)** | **Narrow unconstrained corner** — invisible to Bloch-power scan; directly testable via Pulse-4 intensity scan |

## Verification

All calculations and assertions are verified by the standalone script [verify.py](file:///workspace/submission/PC-000371/verify.py) (Python 3 standard library, `numpy`, and `scipy` only; no network calls; no external files; deterministic RNG seed `42`).

Command executed:
```bash
python3 -W error /workspace/submission/PC-000371/verify.py
```

Observed exit status: `0` (zero warnings under `-W error`, wall-clock runtime: `0.80 s`). Exact recorded output:
```text
==============================================================================
MODULE 1: CODATA 2022 + POST-2024 QED-RESOLVED TENSION DECOMPOSITION
==============================================================================
alpha^-1(Rb-20, CODATA22) = 137.03599920519 (11.04e-9)   [u_r = 80.54 ppt]
alpha^-1(Cs-18, CODATA22) = 137.03599904547 (27.77e-9)   [u_r = 202.64 ppt]
Delta alpha^-1 (Rb - Cs)  = 159.718(29.754)e-9  -> 5.368 sigma (exact correlated)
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
MODULE 2: EXACT PATH-INTEGRAL & 60-DIGIT FINITE-C / DOPPLER / CHIRP AUDIT
==============================================================================
2A. Exact 5-pulse wavevector sensitivity (Parker 2018 Supp. Sec. 3, p. 21 audit):
    Max path-integral vs. analytical error:  9.79e-16 (exact cancellation verified)
    Slope weights at n=5, N=125:  Pulse 1 = 0.00%, Pulse 2 = 0.96%, Bloch = 48.08%, Pulse 3 = 0.96%, Pulse 4 = 50.00%
    Parker p. 21 printed uniform-dk residual: -0.09014 * 2Phi_0 (= -16 n N wr T2' / (32 n(n+N) wr T))
    T1'=2ms, T2'=8ms, sv=1.5mm/s    : slope err = -0.0077 ppb | single-T(80ms) err = -0.1164 ppb
    T1'=2ms, T2'=8ms, sv=5.0mm/s    : slope err = -0.0103 ppb | single-T(80ms) err = -0.1354 ppb
    T1'=5ms, T2'=45ms, sv=5.0mm/s   : slope err = -0.0415 ppb | single-T(80ms) err = -0.7713 ppb

2B. Exact gravity-gradient O(gamma) path integral (Parker 2018 Supp. Sec. 4A, p. 24 audit):
    Exact n^2 & nN brackets (matching Zhong et al. 2020 Eqs. 316-317) verified for N=0,125,200 (rel err 4.31e-08)
    Parker p. 24 omitted (3TT1'+6T1'T2') impact (gamma=3.08e-6 s^-2, T=80ms, T1'=5ms, T2'=15ms):
      at N=0:   +0.2117 ppb in alpha
      at N=125: +0.0081 ppb in alpha | at N=200: +0.0052 ppb in alpha (negligible)

2C. 60-digit exact finite-c / Doppler / frequency-chirp / relativistic-action audit:
    Parker (2018) pure wm/c (v0=0, g=0, no ramp):             -0.058749 ppb in h/m
    Parker (2018) Sec. 10 Phi_(dk) (v0=0, g=9.8, with ramp):  +4.190858 ppb in h/m (no-ramp: +4.190858)
    Parker (2018) Sec. 15 Doppler (v0=2m/s vs 0):             -6.671282 ppb in h/m (-v0/c = -6.671282)
    Parker (2018) dual-Bloch shift residual:                  +4.487e-09 ppb in h/m
    Parker (2018) mirror z_M (1.6m vs 5.0m) invariance:       -7.415e-07 ppb in h/m
    Parker (2018) relativistic v^4/(8c^2) action shift:       -3.187e-08 ppb in h/m
    Morel  (2020) asymmetric elevator (v0=-8.0 vs -1.5 m/s):  df(+1,+1)=+14256800.01 Hz, df(-1,+1)=-14256801.00 Hz
    Morel  (2020) 4-spectrum raw finite-c residual:           +0.039258 ppb in h/m (+0.019629 ppb in alpha)
    Morel  (2020) after zero-v Raman k_R (2 v_r/c = 0.039257 ppb): +1.009e-06 ppb in h/m (EXACT CANCELLATION)

==============================================================================
MODULE 3: NON-PERTURBATIVE SPECKLE THEOREM, TRANSFER FUNCTIONS & n=5 BRAGG TDSE
==============================================================================
3A. Exact non-perturbative paraxial IBP identity (2D FFT Helmholtz, l=120um, z=0.50m, sig_I=12.74%):
    Uniform P(I) = 1          : LHS =    -0.377 ppb | RHS =    -0.377 ppb (term1=   -0.00, term2= -0.38) | rel_err = 1.65e-15
    Flux    P(I) = I          : LHS =   -21.888 ppb | RHS =   -21.888 ppb (term1=  -21.54, term2= -0.35) | rel_err = 1.51e-16
    Monotonic Bloch P'(I)>0   : LHS =   -71.800 ppb | RHS =   -71.800 ppb (term1=  -71.44, term2= -0.36) | rel_err = 1.34e-06
    Over-driven Bragg P'(I)<0 : LHS =   +45.531 ppb | RHS =   +45.531 ppb (term1=  +45.99, term2= -0.46) | rel_err = 1.16e-11

3B. Morel (2020) Bade-Stein universal speckle bound (calibrated to Ext. Data Fig. 4b: -1.0 ppb h/m at eta=0.60):
    Inverse Mills ratio at calibration point eta=0.60: lambda(0.60) = 0.6439
    Operating survival eta = 0.95: lambda = 0.1086 -> delta_alpha/alpha = -0.0843 ppb (Morel Table 1 correction: +0.039 +/- 0.019 ppb)
    Operating survival eta = 0.96: lambda = 0.0898 -> delta_alpha/alpha = -0.0697 ppb (Morel Table 1 correction: +0.039 +/- 0.019 ppb)
    Operating survival eta = 0.98: lambda = 0.0494 -> delta_alpha/alpha = -0.0384 ppb (Morel Table 1 correction: +0.039 +/- 0.019 ppb)
    Operating survival eta = 0.99: lambda = 0.0269 -> delta_alpha/alpha = -0.0209 ppb (Morel Table 1 correction: +0.039 +/- 0.019 ppb)

3C. Parker (2018) Fig. S4 fit, Sec. 3 survival denominator, & exact boxcar/thermal transfer functions:
    Fig. S4 Super-Gaussian fit: w = 2.870 mm, p = 3.007
    Fig. S4 Apodized HG fit:    w = 2.075 mm, c2 = 1.958, c4 = 0.460 (max |res| = 0.80%)
    Parker p. 22 formula (w0=3.082 mm, Ic/I0=0.85, rI2=-2.44e-9 um^-2):
      sig_c=0.6mm: D=0.658 (1/D=1.52x) | printed=-0.0298 ppb | with D (add)=-0.0453 ppb | with D (mult)=-0.0385 ppb
      sig_c=2.2mm: D=0.077 (1/D=13.05x) | printed=-0.0060 ppb | with D (add)=-0.0781 ppb | with D (mult)=-0.0664 ppb
    Thermal speed v_th(Cs, 0.4 uK) = 5.002 mm/s -> d_Bloch(8ms) = 40.02 um, d_Bragg(109us) = 0.545 um
     l (um) | T_boxcar(31.25um) |  1/T_box |  T_Bloch(8ms) | T_Bragg(109us)
        5.0 |           0.00660 |   151.4x |       0.13099 |        0.99218
       10.0 |           0.04759 |    21.0x |       0.24665 |        0.99802
       15.0 |           0.14113 |     7.1x |       0.34766 |        0.99912
       20.0 |           0.27285 |     3.7x |       0.43506 |        0.99950
       30.0 |           0.51985 |     1.9x |       0.57427 |        0.99978
       50.0 |           0.77786 |     1.3x |       0.74846 |        0.99992

3D. Exact 30-state multi-port n=5 Bragg TDSE (Pulse-4 extra-recoil speckle channel):
    Benchmark (Parker 2016 Fig. 3, tau=14.5us): Omega_(pi/2) = 7.806 w_r (published: 7.81 w_r)
    Parasitic n_p=1 zero (tau=17.0us, 6tau=102us): Omega_(pi/2) = 7.663 w_r, |p_1|^2 = 8.29e-05
    Nominal 109us width  (tau=18.2us, 6tau=109us): Omega_(pi/2) = 7.574 w_r, |p_1|^2 = 2.26e-03
    d(ln W4)/d(ln I) at I/I_(pi/2) = 1.00, 1.02, 1.05: -0.223, -0.713, -1.570
    Compare Morel n=1 Raman at 1.02 I_(pi/2):          -0.0504 (14.2x weaker)
    Apodized Fig. S4 Bloch sensitivity (sig_c=2.2mm, Ic/I0=0.85): S_Bloch = +3.410
    Pulse-4 Bragg sensitivity S4 (negative S4 => POSITIVE delta_alpha/alpha > 0):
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
MODULE 4: EXACT WANNIER-STARK FLOQUET MULTI-BAND BLOCH TDSE AUDIT
==============================================================================
4A. Parker (2018) Cs Wannier-Stark Floquet TDSE (N=125, tau_B=8ms, s_osc=0.8309):
     U0 (Er) |        P_1 |    P_125 | E0_avg (Er) |  phi_WS(125) |  dphi/d(lnU0)
        8.00 |  0.9511804 |   0.0019 |      2.5464 |     -230.815 |       -196.28 rad
       10.00 |  0.9879787 |   0.2205 |      2.8848 |     -275.161 |       -201.30 rad
       12.00 |  0.9973184 |   0.7149 |      3.1899 |     -312.386 |       -207.59 rad
    Adiabatic estimate at U0=10Er: -164.22 rad vs. exact Floquet: -201.30 rad (+22.6% non-adiabatic)
    Vertical-gradient Bloch light shift (z_R=35m, z=0.3m, |dlnI/dz|=4.90e-04/m):
      single-IF: 0.01286 ppb | conjugate 10%-imbalance bound: 0.00129 ppb | curvature term: 7.55e-06 ppb (<0.003 ppb)

4B. Morel (2020) Rb Wannier-Stark Floquet TDSE (N=500, tau_B=6ms, s_osc=0.2843):
     U0 (Er) |        P_1 |    P_500 | E0_avg-sqrt(U0) |  phi_WS(500) |  dphi/d(lnU0)
       22.00 |  0.9986325 |   0.5045 |         -0.2662 |     -522.262 |       -468.80 rad
       30.00 |  0.9999622 |   0.9813 |         -0.2634 |     -667.752 |       -475.89 rad
       44.00 |  0.9999995 |   0.9997 |         -0.2607 |     -858.347 |       -525.29 rad
    Morel Eq. (5) tight-binding dphi/d(lnU0) at 44Er = -471.51 rad vs exact = -525.29 rad
    Exact Mathieu - sqrt(U0) ground-band offset:       -0.2607 E_r
    Rayleigh-range vertical gradient (w0=4.9mm, z_R=96.7m, z=0.3m): |dlnI/dz|=6.42e-05/m
    Full Bloch light shift (unaveraged): 0.00209 ppb | tight-binding error: 0.00021 ppb (<0.002 ppb)

==============================================================================
MODULE 5: SUMMARY ASSERTIONS
==============================================================================
  [PASS] Exact correlated Cs-18 vs Rb-20 mismatch:   5.368 sigma (+1.1655 ppb in alpha)
  [PASS] Post-2024 AHHN24+Volkov24 a_e tensions:     +2.41s (Rb-20), +3.59s (Cs-18)
  [PASS] Parker Supp. Sec. 3 & 4A printed errors & 60-digit finite-c cancellation verified
  [PASS] Non-perturbative IBP speckle theorem, Morel <=0.073 ppb bound, & n=5 Bragg TDSE verified
  [PASS] Wannier-Stark Floquet Bloch TDSE bounds (<0.003 ppb Cs, <0.002 ppb Rb) verified

ALL ASSERTIONS PASSED (wall-clock runtime: 0.80 s)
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
12. GitHub issue search on `OpenRSI-Foundation/physics-commons` for `PC-371` / `PC-000371`, returning Issue `#6237` (`[Review] PC-371: Cs and Rb recoil determinations of α`, opened 2026-12-24 by `shiy1022`): <https://github.com/OpenRSI-Foundation/physics-commons/issues/6237>.

## Comparison with known results

- **CODATA 2022 (Mohr *et al.* 2025) & 2024–2025 5-loop QED (Volkov 2024; AHHN 2025):** CODATA 2022 bridged the AHKN–Volkov tension using an expanded $A_1^{(10)} = 6.08(16)$ and applied a $2.5\times$ expansion factor across all six $\alpha$-related inputs to recommend $\alpha^{-1} = 137.035\,999\,177(21)$. Incorporating the December 2024 / 2025 AHHN resolution of the 98 Set V integrals yields the post-CODATA consensus $A_1^{(10)} = 5.885(54)$, sharpening the Fan (2023) $a_e$ vs. Rb-20 tension from $+2.04\sigma$ (AHKN 2019) and $+2.32\sigma$ (CODATA 2022) to $+2.41\sigma$ while leaving $a_e$ vs. Cs-18 at $+3.59\sigma$, alongside the exact correlated Cs–Rb tension of $5.368\sigma$ ($+1.1655\ \text{ppb}$ in $\alpha$).
- **Parker *et al.* (2018) & Zhong *et al.* (2020):** Beyond the published error budget ($-4.58\pm 0.12\ \text{ppb}$ systematic, $\pm 0.20\ \text{ppb}$ total), we identify and quantify three previously unflagged printed errors in Parker (2018) (the non-cancelling $T_1', T_2'$ terms in Supp. Sec. 3 p. 21, the omitted $3TT_1'+6T_1'T_2'$ terms in Supp. Sec. 4A p. 24 — silently corrected in Zhong *et al.* Eq. 316 — and the omitted survival denominator $D = 1-(I_c/I_0)^{w_0^2/(4\sigma_c^2)}$ in p. 22's speckle formula, plus the Table 1 Gouy/alignment sign-convention mismatch), confirm all finite-$c$/Doppler/chirp kinematics to $<10^{-6}\ \text{ppb}$, and replace Parker Sec. 6's static $160\ \text{rad}$ Bloch light-shift estimate with an exact Wannier–Stark Floquet calculation ($-201.30\ \text{rad}$, bounding the conjugate systematic to $\le 0.0013\ \text{ppb}$).
- **Morel *et al.* (2020) & Bade *et al.* (2018):** Bade *et al.* (2018) derived the paraxial local wavevector and perturbative Gaussian speckle correlations; we upgrade this to an exact non-perturbative integration-by-parts identity valid for arbitrary field statistics and arbitrary smooth selection weights $P(I)$, proving a strict sign obstruction excluding monotonic Bloch speckle in Parker (2018), independently confirming Morel's $+0.039\pm 0.019\ \text{ppb}$ speckle correction via inverse-Mills calibration ($-0.0384\ \text{ppb}$ at $\eta=0.98$, $|\delta\alpha/\alpha|\le 0.070\ \text{ppb}$ for $\eta\ge 0.96$), and verifying both Morel's 4-spectrum finite-$c$ cancellation (even for asymmetric elevator velocities) and non-adiabatic Mathieu/Floquet Bloch bounds ($\le 0.00021\ \text{ppb}$ tight-binding error).
- **Newly quantified mechanism beyond all prior analyses:** Combining exact 30-state $n=5$ Bragg TDSE dynamics with exact 2D $5\times 5$ CCD boxcar and Maxwell–Boltzmann thermal transfer functions identifies the Pulse-4 Bragg overdrive speckle channel — showing both that it is strictly bounded to $\le +0.047\ \text{ppb}$ for $l\ge 15\,\mu\text{m}$ and that only the sub-filter window $l\lesssim 5\text{--}10\,\mu\text{m}$ with $I_0/I_{\pi/2}\gtrsim 1.05\text{--}1.10$ can produce a right-sign positive bias invisible to Parker's Bloch-power scan, giving a concrete experimental test.
- **Earlier GitHub submissions on `OpenRSI-Foundation/physics-commons`:** Searching `"PC-371"` and `"PC-000371"` returned **zero earlier solution submissions** and **one community review issue** (`#6237`, opened 2026-12-24 by `shiy1022`), which noted that the discrepancy cannot be settled without new lab measurements and suggested narrowing to quantitative bounds on named systematics from published parameters. This submission directly answers that call with verified mathematical bounds, exact phase-formula audits, TDSE/Floquet calculations, and a concrete experimental diagnostic.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-054 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
