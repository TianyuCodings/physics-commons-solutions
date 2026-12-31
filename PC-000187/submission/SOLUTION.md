# End-2026 Correlated Synthesis and Audit of First-Row CKM Unitarity (PC-187): Reproducing arXiv:2611.18843 Eq. (56) |Vud| and Auditing Wu–Novario, Neutron, and Kaon Systematics

## Result

Correlated Dec 2026 audit of first-row CKM unitarity (full tables in `## Derivation`):

1. **Superallowed EFT $|V_{ud}|$ Reproducing `arXiv:2611.18843` Eq. (56), SVD & CVC**: Adding Dec 2026 $Z^0\alpha^2$ QED (`2612.02397`) to the 11-nucleus `2D` fit yields $|V_{ud}|=0.97418(48)$ [disp], **reproducing `arXiv:2611.18843` Eq. (56) ($0.97420(48)$) to $-0.00002$ with identical error** (lattice $g_V$ `2510.27648`: $0.97425(47)$); conservative Eq. (57) is $0.9739(6)$. `2C` SVD isolates one soft mode ($\kappa=27.6/44.2$, $\text{VIF}=104/192$), driving the Xayavong $\delta_C$ (`2508.18189`) sign-flip ($-0.00026$ in `0C` vs. $+0.00122$–$0.00148$ in `2C`; $-0.00011$ in `2D`); CVC excludes pure $(1+2T_z)$ shifts ($p\le0.0006$).
2. **Wu (`2612.03502`) vs. Novario (`2611.18843`) Uncorrected Control & Refit**: Proves $\Lambda$-invariance violation ($+34.7\times10^{-3}$ at $^{54}$Co) and decomposes all 6 omissions (incl. $L_0^{\rm sub}$) to $<0.08\times10^{-3}$. **The 6 corrections do not resolve the gap**: with the same $\sigma=1$ prior (`2D`), **uncorrected Wu `EM` already gives $0.97334$ on 8-ov (Novario `EM`: $0.97345$) and $0.97349$ on 7-ov (Novario `EM`: $0.97376$)**, so 8-ov agreement already exists before corrections. All 6 slash $\chi^2$ ($5.76\to1.49$ on 11-nuc `2A`; $5.03\to1.46$ on 8-ov `2D`), lower unconstrained `EM` $|V_{ud}|$ ($0.97305\to0.97250$), and nudge `2D` `EM` to $0.97343$ [8-ov] / $0.97366$–$0.97374$ [7-ov]. $\le0.00010$ agreement is specific to `EM` with that prior (`SAT` diffs $0.00014$–$0.00022$); **unconstrained overlap fits differ by $0.0010$–$0.0015$** within large errors; $^{14}$O drives the remaining shift ($+0.00058$ `EM`, $+0.00023$ `SAT`).
3. **Neutron & Joint `2C`+$n$**: PDG 2026 Neutron Listing + `2611.34804` Eq. (41) gives $|V_{ud}^n|=0.97396(41)$ [disp]/$0.97403(40)$ [lat] (UCN$\tau$25+PERKEO-III) and $0.97439(86)$ (PDG26 avg). Joint `2C`+best $n$ yields $0.97393(40)$ [disp]/$0.97400(39)$ [lat] ($93.1\%$ neutron weight), fixing $|V_{ud}|$ from $n$ to bound $g_V$-independent LECs $\tilde g_{Vp}^{NN}=+1.67(1.16)/+0.94(1.77)$, $\tilde g_{Vn}^{NN}=-1.29(89)/-0.71(1.49)$.
4. **Schur-Complement $\chi^2_{\rm SM}(\rho_{\rm lat})$ & LEFT/SMEFT**: $\chi^2_{\rm SM}=\chi^2_{\rm meson}(\rho_{\rm lat})+\chi^2_{\beta\text{-}K}$. Pure-meson tension ($\rho_{\rm lat}=0$; $[-0.5,+0.5]$) is **$3.04\sigma$ ($2.69$–$3.58\sigma$)** for `FLAG Nf=2+1+1` lat-IB ($2.74\sigma$ ChPT-IB; $2.59\sigma$ PDG26), **vs. $1.83\sigma$ ($1.57$–$2.30\sigma$) for `FLAG Nf=2+1`**. Against $K_{\ell3}$ ($2+1+1/2+1$), $\Delta_{\rm CKM}^{(1)}$ is $1.4/1.2\sigma$ (Novario $0.9739(6)$), $1.1/0.9\sigma$ (`EFT 2D`), and **$2.0/1.6\sigma$ (Joint `2C`+best $n$ [disp])**. Strange $\epsilon_R^{(s)}\simeq-4.6\times10^{-3}$ follows from `2208.11707` Eq. (11); 2026 $|V_{ud}|$ shrinks $\epsilon_R^d$, favoring $\epsilon_R^{(s)}$ ($\Delta\text{AIC}\approx-7$) for `2+1+1`, while `2+1` SM has $p=0.10$–$0.19$ ($|\Delta\text{AIC}|\le1.35$).

**Bottom Line**: 2026 data neither establish BSM violation nor close PC-187; the verdict hinges on `Nf=2+1+1` vs. `Nf=2+1` ($1.8\sigma$ at $\rho_{\rm lat}=0$), $\rho_{\rm lat}$, $K_{\mu3}/K_{\mu2}$, and neutron decay.

## Claim

partial result

Headline superallowed `2D` $|V_{ud}| = 0.97418(48)$ [disp] reproduces `arXiv:2611.18843` Eq. (56) (`0.97420(48)`) to within $-2.2\times 10^{-5}$ with identical total uncertainty; this work is a reproducible end-2026 covariance synthesis and methodological audit (SVD/CVC diagnostics, uncorrected-vs-corrected Wu–Novario control refits, neutron-anchored LEC constraints, and Schur-complement `Nf=2+1+1` vs. `Nf=2+1` sensitivity).

## Which open part

PC-187 asks whether independent decays and improved nuclear, radiative, and hadronic corrections reconcile $|V_{ud}|^2+|V_{us}|^2+|V_{ub}|^2=1$ (PDG 2026 Eq. (67.21): $0.9983(7)$; §12.4: $0.9984(7)$) or leave a robust deficit.

This work is a **reproducible Dec 2026 synthesis and methodological audit** (partial result, not an anomaly resolution):
1. Reproducing `arXiv:2611.18843` Eq. (56) ($0.97420(48)$) and auditing sensitivity to Dec 2026 QED, lattice $g_V$, Xayavong $\delta_C$, PDG 2026 neutron data, $\rho_{\rm lat}$, and `FLAG Nf=2+1+1` vs. `Nf=2+1` ($1.8\sigma$ meson floor at $\rho_{\rm lat}=0$).
2. Deriving exact 11-nucleus SVD/CVC collinearity bounds, the Xayavong `2C` sign-flip, and neutron-anchored ($93\%$ Fisher weight) $g_V$-independent LEC constraints.
3. Auditing Wu *et al.* (`2612.03502`) vs. Novario *et al.* (`2611.18843`) via uncorrected-control and 6-corrected Zenodo refits across $\sigma=1$ prior and unconstrained subsets (showing 8-nucleus `EM` `2D` agreement is essentially already present without corrections, while $^{14}\text{O}$ drives the remaining shift).

**Remaining open**: independent $N_f=2+1+1$ $f_+(0)$ and $\rho_{\rm lat}$ (`2603.02994`), $K_{\mu 3}/K_{\mu 2}$ (NA62), neutron $\tau_n/\lambda$, pion $\beta$ (PIONEER), and *ab initio* $\bar\delta_C$ / $^{14}\text{O}$ VS-IMSRG.

## Derivation

### 1. Superallowed $0^+\to 0^+$ EFT Master Formula, Benchmark Reproduction, and End-2026 Extensions

In the multiscale nuclear EFT of Novario *et al.* (`arXiv:2611.18843` Eqs. (2), (6)–(9), (14)–(15), (26), (50)–(51)), the partial half-life $t_i$ of a superallowed $0^+\to 0^+$ transition obeys
$$\frac{1}{t_i} = \frac{2 G_F^2 |V_{ud}|^2}{K}\,\overline{P}_i(\mu_{\rm ext})\,(1 + \bar{\delta}_{{\rm NS},i})(1 - \bar{\delta}_{C,i}), \qquad \overline{P}_i(\mu_{\rm ext}) \equiv \left[C_{\rm eff}^{(g_V)}(\mu_{\rm ext})\right]^2 \bar{f}_i(\mu_{\rm ext})\,[1 + \bar{\delta}'_{R,i}(\mu_{\rm ext})],$$
(matching `2611.18843` Eq. (2), `2612.03502` Eqs. (2)/(S34), and `verify.py`; the traditional Hardy–Towner additive form $(1+\delta_{{\rm NS},i}-\delta_{C,i})$ differs only at $\mathcal{O}(10^{-5})$), where $K = 2\pi^3\ln 2 / m_e^5 = 8120.27618\times 10^{-10}\,\text{GeV}^{-4}\,\text{s}$, $G_F = 1.1663788\times 10^{-5}\,\text{GeV}^{-2}$, and
$$\bar{\delta}_{{\rm NS},i}(\tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN}) = \delta_{{\rm NS},i}^{(0)}(0,0) + \overline{\delta_{{\rm NS},i}^E} + d_{p,i}\,\tilde{g}_{Vp}^{NN} + d_{n,i}\,\tilde{g}_{Vn}^{NN},$$
with $M_{\rm F}^{(0)} = \sqrt{2}$, $R_{A,i} = 1.2 A_i^{1/3}\,\text{fm}$, $E_{0,i} = \mathcal{Q}_{{\rm EC},i} - m_e$, and matching scale $\mu_{\pi,i} = (\hbar c / R_i) e^{1/2-\gamma_E}$ ($R_i = \sqrt{5/3}\,R_{\rm ch,d}^{\rm exp}$):
$$\delta_{{\rm NS},i}^{(0)}(0,0) = \frac{2\alpha}{g_V(\mu_{\pi,i})\sqrt{2}}\left(M_{{\rm GT},p}^{\rm mag} + M_{{\rm GT},n}^{\rm mag} + M_{{\rm T},p}^{\rm mag} + M_{{\rm T},n}^{\rm mag} + M_{{\rm LS},p}\right) + \frac{2\alpha^2}{\sqrt{2}}\left(M_{{\rm F},p}^+ + M_{{\rm F},p}^{+,\rm 3b}\right),$$
$$d_{N,i} = \frac{2\alpha}{g_V(\mu_{\pi,i})\sqrt{2}} M_{{\rm GT},N}^{\rm CT}, \qquad \overline{\delta_{{\rm NS},i}^E} = -\frac{2\alpha}{\sqrt{2}}\frac{R_{A,i} E_{0,i}}{\hbar c}\,\tilde{f}_{E,i}\,M_{{\rm F},p}^E.$$
Here $g_V(\mu_{\pi,i})$ is evolved from $g_V(m_n)$ via the NLL QED anomalous dimension (`2611.18843` Eqs. (11)–(13)) $\gamma^{(g_V)}|_{Z=0} = -\frac{3\alpha}{4\pi} + (\frac{\alpha}{\pi})^2(\frac{5\tilde{n}}{24}+\frac{5}{32}-\frac{\pi^2}{6})$ with $\tilde{n}=2$ for $m_\mu < \mu \le m_n$ and $\tilde{n}=1$ for $\mu \le m_\mu$. Using the published tables of `arXiv:2611.18843` (Tables 1–8 and Table 15), we verify that $\overline{\mathcal{P}}_i t_i \equiv \overline{P}_i t_i (1 + \overline{\delta_{{\rm NS},i}^E} + \delta_{{\rm NS},i}^{(0)}|_{\alpha^2})$ reproduces **Table 15** (`tab:phase4`) to $\le 0.31\,\text{s}$ ($< 0.01\%$) across all 12 transitions, and that our nonlinear $\chi^2$ fits reproduce **Tables 9–10** (`0C`, `1C`, `2C`, `2D`) to within $0.2\text{--}5.5\times 10^{-5}$ in $|V_{ud}|$ (`2D EM`: $0.97431(47)$ vs. $0.97430(47)$; `2D SAT`: $0.97409(41)$ vs. $0.97409(41)$; `EM`/`SAT` average **Eq. (56)**: $0.97420(48)$ vs. published $0.97420(44)_{\rm stat}(12)_{g_V}(1)_\mu(5)_{\rm CC}(9)_U(11)_\chi = 0.9742(5)$). Novario *et al.*'s **Eq. (57)** (and `2611.18830` Eq. (8)) further adopt the conservative value $|V_{ud}^{0^+}| = 0.9739(6)$ (average of EFT and HT `0C` fits with LEC scan $\pm 0.0006$ over $[-1,1]$); we track both Eq. (56) and Eq. (57) side-by-side throughout:

| Superallowed / $\beta$-Decay $\vert V_{ud}\vert$ Benchmark | $\vert V_{ud}\vert$ | Notes / Relation to Published Work |
|---|---|---|
| PDG 2026 §67 Eq. (67.4) (HT20) | $0.97367(32)$ | Traditional nuclear evaluation |
| **Novario *et al.* `2611.18843` Eq. (57) / `2611.18830` Eq. (8)** | **$0.9739(6)$** | **Conservative published EFT value** (EFT/HT `0C` avg + $[-1,1]$ LEC scan) |
| Novario *et al.* `2611.18843` Eq. (56) (`2D`, disp) | $0.97420(48)$ | Published EM/SAT `2D` average ($\sigma_{\rm prior}=1$ on LECs) |
| `EFT 2D` + Crosas26 $Z^0\mathcal{O}(\alpha^2)$ + HT20 [disp] | $0.97418(48)$ | Reproduces `2611.18843` Eq. (56) to $-2.2\times 10^{-5}$, identical total error |
| `EFT 2D` + Crosas26 $Z^0\mathcal{O}(\alpha^2)$ + HT20 [lat NLL$_s$] | $0.97425(47)$ | $+5.0\times 10^{-5}$ above Eq. (56) from lattice $g_V(m_n)$ (`2510.27648`) |
| `EFT 2D` + Crosas26 + XSN25 $\delta_C$ [disp / lat] | $0.97407(57)$ / $0.97414(56)$ | Untruncated shell-model $\delta_C$ (`2508.18189` Table 2) |
| Neutron-only best $n$ (UCN$\tau$25 + PERKEO-III) [disp / lat] | $0.97396(41)$ / $0.97403(40)$ | Complete two-loop QED (`2611.34804` Eq. (41)) + `2501.17916` Eq. (28) |
| Joint `2C` (0-prior) + best $n$ [disp / lat] | $0.97393(40)$ / $0.97400(39)$ | $93.1\%$ neutron Fisher weight; anchors $\vert V_{ud}\vert$ from $n$ to fit LECs |
| Neutron-only PDG 2026 UCN+$\lambda$ avg [disp / lat] | $0.97439(86)$ / $0.97447(86)$ | PDG 2026 Neutron Listing (`rpp2026-list-n.pdf`, missing from §67) |
| Joint `2C` (0-prior) + PDG 2026 $n$ avg [disp / lat] | $0.97419(77)$ / $0.97426(77)$ | $73.9\%$ neutron Fisher weight |

We quantify three post-November-13-2026 / alternative inputs on the 11-transition fit (excluding $^{10}\text{C}$):
1. **Complete $Z^0\mathcal{O}(\alpha^2)$ ultrasoft QED corrections**: Multiplying each $\overline{P}_i$ by $\overline{P}_i(\alpha,\alpha^2 Z,\alpha^2)/\overline{P}_i(\alpha,\alpha^2 Z)$ from Crosas & Mereghetti (`arXiv:2612.02397` Table 1, in the identical $\overline{\text{MS}}_\chi$ scheme; $+2.1\text{--}4.5\times 10^{-5}$ across the 12 transitions within Table 1 rounding: $+2.1\times 10^{-5}$ for $^{10}\text{C}$, $+3.7\times 10^{-5}$ for $^{54}\text{Co}$) shifts $|V_{ud}|$ by only $-2.2\times 10^{-5}$ in the `2D` average (`0.97420(48) -> 0.97418(48)`, identical total uncertainty) and $-3\text{ to }-4\times 10^{-5}$ in `2C`. Cross-checking with $\langle\delta^{(2,0)}\rangle(\mu_L = 2E_0) \in [+1.33, +2.85]\times 10^{-5}$ of Cao, Hill, Plestid, and Vander Griend (`arXiv:2611.34804` Table 2) agrees to $\le 1\times 10^{-5}$.
2. **NLL$_s$ lattice vs. dispersive $\gamma W$-box**: Switching from dispersive $g_V(m_n) = 1.01143(12)$ ($\Delta_R^V = 2.451(25)\%$) to Moretti, Gorbahn, and Jäger's NLL$_s$ lattice $\gamma W$-box $g_V(m_n) = 1.011355(24)_{\rm pert}(74)_{\rm lat}$ ($\Delta_R^V = 2.436(16)\%$, `arXiv:2510.27648v2` Eqs. (24)–(25)) shifts $|V_{ud}|$ upward by $+7.2\times 10^{-5}$ (`0.97418(48) -> 0.97425(47)`, $+5.0\times 10^{-5}$ relative to Eq. (56)) and trims $\sigma_{g_V}$ from $12\times 10^{-5}$ to $8\times 10^{-5}$.
3. **Untruncated shell-model $\delta_C$ (Xayavong–Smirnova–Nowacki 2025, `arXiv:2508.18189` Table 2)**: Replacing HT20 $\delta_C$ with $\delta_{C1}+\delta_{C2}$ reduces $\delta_C$ in heavier $T_z=0$ transitions ($^{38m}\text{K}$: $0.628 \to 0.518\%$, $^{42}\text{Sc}$: $0.690 \to 0.515\%$, $^{50}\text{Mn}$: $0.660 \to 0.507\%$, $^{54}\text{Co}$: $0.770 \to 0.544\%$). While this lowers $|V_{ud}|$ by $-2.6\times 10^{-4}$ (`EM`) / $-2.1\times 10^{-4}$ (`SAT`) in `0C`, it **flips sign** to $+1.22\times 10^{-3}$ (`EM`: $0.97363 \to 0.97486(159)$) and $+1.48\times 10^{-3}$ (`SAT`: $0.97355 \to 0.97503(211)$) in unconstrained `2C`, because heavier $T_z=0$ nuclei carry the largest $M_{{\rm GT},n}^{\rm CT}$ ($0.103\text{--}0.127$ vs. $0.043$ in $^{14}\text{O}$), pulling $\tilde{g}_{Vn}^{NN}$ more negative ($-1.17 \to -2.38$ `EM`, $-0.52 \to -2.35$ `SAT`) and shifting $(\tilde{g}_{Vp}^{NN}, V_{ud})$ along the collinear valley. Under the `2D` prior, the net shift is damped to $-1.1\times 10^{-4}$ ($0.97407(57)$ [disp] / $0.97414(56)$ [lat]).

### 2. Fisher/SVD Collinearity Eigenstructure and CVC-Constrained Unitarity Bounds

Linearizing the log-rate observable for the 11 transitions in `2C` around the best fit defines
$$y_i \equiv \frac{1}{2}\ln\frac{K}{2 G_F^2\, \overline{P}_i t_i (1-\bar{\delta}_{C,i})(1+\bar{\delta}_{{\rm NS},i}^{(0,0)})} = \ln V_{ud} + \frac{1}{2}\tilde{d}_{p,i}\,\tilde{g}_{Vp}^{NN} + \frac{1}{2}\tilde{d}_{n,i}\,\tilde{g}_{Vn}^{NN} + \varepsilon_i,$$
with $\tilde{d}_{N,i} = d_{N,i}/(1+\bar{\delta}_{{\rm NS},i}^{(0,0)})$ and weighted design matrix $A_w = W^{1/2} X S$, where $S = \text{diag}(10^{-3}, 1, 1)$ puts $\theta = (10^3 \delta\ln V_{ud}, \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN})$ on $\mathcal{O}(1)$ footing. The singular-value decomposition $A_w = U \Sigma V^T$ gives:
- **`1.8/2.0 (EM)`**: $\Sigma = \text{diag}(9.0981, 1.2367, 0.3292)$, $\kappa = s_1/s_3 = 27.64$; $\text{VIF} = (F)_{jj}(F^{-1})_{jj} = (104.15, 78.75, 7.89)$; soft right singular vector $v_3 = (+0.4156, -0.8991, -0.1372)$.
- **`NNLO_sat`**: $\Sigma = \text{diag}(8.6888, 0.7929, 0.1964)$, $\kappa = 44.23$; $\text{VIF} = (191.50, 147.83, 11.76)$; $v_3 = (+0.3366, -0.9331, -0.1269)$.

Profiling over $\tilde{g}_{Vn}^{NN}$ gives the exact linear response and conditional error:
$$\frac{\partial \widehat{V}_{ud}}{\partial \tilde{g}_{Vp}^{NN}} = \frac{\text{Cov}(V_{ud}, \tilde{g}_{Vp}^{NN})}{\text{Var}(\tilde{g}_{Vp}^{NN})} = \begin{cases} -4.405\times 10^{-4}\ \text{per unit }\tilde{g}_{Vp}^{NN},\quad \sigma(V_{ud}|\tilde{g}_{Vp}^{NN}) = 3.122\times 10^{-4} & (\text{EM}),\\ -3.464\times 10^{-4}\ \text{per unit }\tilde{g}_{Vp}^{NN},\quad \sigma(V_{ud}|\tilde{g}_{Vp}^{NN}) = 3.796\times 10^{-4} & (\text{SAT}). \end{cases}$$

Minimizing $\chi^2(c; V_{ud} = 0.97474)$ for a hypothetical shift $\Delta(\delta_{\rm NS}-\delta_C)_i = c\,f(Z_i, T_{z,i})$ lifting `0C` EFT $|V_{ud}|$ to the $K_{\ell 3}$ ($N_f=2+1+1$) unitarity target $0.97474$:
- Pure isospin-splitting $f = 1 + 2T_z$ is excluded by CVC: $\chi^2 = 30.74$ ($\Delta\chi^2 = +24.52$, $p = 0.0006$) for `EM`, and $\chi^2 = 36.64$ ($\Delta\chi^2 = +34.41$, $p = 0.0001$) for `SAT`.
- Pure quadratic $f = (Z/20)^2$ incurs $\Delta\chi^2 = +8.84$ (`EM`) and $+16.34$ (`SAT`, $p = 0.0461$).
- Universal $f = 1$ ($c_0 = -1.30\times 10^{-3}$ `EM`, $-1.48\times 10^{-3}$ `SAT`) and EFT contact terms ($\tilde{g}_{Vp}^{NN} = -1.52$ `EM` / $-2.26$ `SAT`, or $\tilde{g}_{Vn}^{NN} = -1.68$ `EM` / $-2.29$ `SAT`) incur $\Delta\chi^2 \le 2.32$ ($\tilde{g}_{Vn}^{NN}$ reduces `EM` $\chi^2$ from $6.21$ to $2.81$).

### 3. Analytical Audit and Uncorrected-vs-Corrected Control Refit of Wu *et al.* (`arXiv:2612.03502`) vs. Novario *et al.* (`arXiv:2611.18843`)

#### 3.1 Subtraction-scale ($\Lambda$) invariance theorem and complete 6-correction decomposition
In the consistent chiral EFT (`arXiv:2611.18843` Eqs. (6)–(9), (15), (49)) for $\beta^+$ decay with $\ell \equiv \ln(\mu_\pi/\Lambda)$, $\mu_\pi = R^{-1} e^{1/2-\gamma_E}$, $M_{{\rm F},p}^+ = -Z\sqrt{2}\ln(e^{\langle\log r_{jk}\rangle}\Lambda)$, and $M_{{\rm F},p}^{+,\rm 3b} = -\frac{Z(Z-1)}{2}\sqrt{2}\ln(\langle r_{ijk}\rangle \Lambda)$, the $\mathcal{O}(\alpha^2)$ matching and nuclear-matrix-element sum is strictly $\Lambda$-independent:
$$\left(\frac{\Delta\Gamma}{\Gamma}\right)_{\alpha^2}^{\rm EFT} = 2 Z C_\delta^{\rm EFT} + 2 Z(Z-1) C_\delta^{\rm 3b,EFT} + \frac{2\alpha^2}{\sqrt{2}}\big(M_{{\rm F},p}^+ + M_{{\rm F},p}^{+,\rm 3b}\big) = -\alpha^2 Z\left(2\ln\frac{e^{\langle\log r_{jk}\rangle}}{R} - \frac{3}{4}\right) - \alpha^2 Z(Z-1)\left(\ln\frac{\langle r_{ijk}\rangle}{R} - \frac{1}{2}\right),$$
giving $\partial\ln\Gamma^{\rm EFT}/\partial\ln\Lambda = 0$ identically (verified numerically to $5.20\times 10^{-14}$).

In contrast, Wu *et al.* (`arXiv:2612.03502v2`) retain the `Cirigliano:2024msg` matching formula in **Eq. (S23)** — including the $Z(Z-1)(\ell + \gamma_E - \frac{3}{4})$ counterterm — while omitting $M_{{\rm F},p}^{+,\rm 3b}$ from **Eq. (3)** and dividing $\alpha^2 M_{{\rm F},p}^+$ and $\overline{\delta_{\rm NS}^E}$ by $g_V$ (**Eqs. (3)–(4), (S21)**):
$$\left(\frac{\Delta\Gamma}{\Gamma}\right)_{\alpha^2}^{\rm Wu} = -\alpha^2 Z\left(2\ell + 2\gamma_E - \frac{13}{8}\right) - \alpha^2 Z(Z-1)\left(\ell + \gamma_E - \frac{3}{4}\right) + \frac{2\alpha^2}{g_V(\mu_\pi)\sqrt{2}} M_{{\rm F},p}^+,$$
yielding the exact uncanceled subtraction-scale dependence
$$\frac{\partial\ln\Gamma_i^{\rm Wu}}{\partial\ln\Lambda} = \alpha^2 Z_i(Z_i - 1) + 2\alpha^2 Z_i\left(1 - \frac{1}{g_V(\mu_{\pi,i})}\right),$$
which reaches $+34.66\times 10^{-3}$ for $^{54}\text{Co}$ ($Z=26$, $+2.40\%$ per factor-of-2 shift in $\Lambda$) and $+67.16\times 10^{-3}$ for $^{74}\text{Rb}$ ($Z=36$; $+67.10\times 10^{-3}$ from the 3-body term plus $+0.07\times 10^{-3}$ from the $1/g_V$ factor).

Evaluating all six phase-space and EFT differences $(\text{EFT}_{\rm Novario} - \text{Wu})$ — (i) $C_\delta, C_\delta^{\rm 3b}$ finite constants, (ii) $\mathcal{O}(\alpha^2 Z)$ ultrasoft QED, (iii) omitted 3-body Fermi $M_{{\rm F},p}^{+,\rm 3b}$ (using Novario Table 6 `EM`-consistent density v2 or `EM+SAT`-adopted values on the 8 overlap nuclei, and Eq. (49) scaling for $^{22}\text{Mg}, ^{62}\text{Ga}, ^{74}\text{Rb}$), (iv) removing the spurious $1/g_V$ division on $\overline{\delta_{\rm NS}^E}$ and $\alpha^2 M_{{\rm F},p}^+$, (v) $R_W^{\rm anch}$ in $C^{\rm sub}$ plus recoil $R(E_0)$, and (vi) $L_0^{\rm sub}$ (`2611.18843` **App. B.3**, restoring Wilkinson's positron $b_{1,-1}=0.0701, b_{1,0}=-0.002308, b_{1,1}=0.07936, b_{2,0}=0.066463$ from Hayen *et al.* RMP 2018 Table II) plus the single-nucleon $g_V$ running shift ($1.01494 \to 1.014848$, $-0.181\times 10^{-3}$) — reproduces the exact $\overline{P}_{\rm Novario}/\overline{P}_{\rm Wu} - 1$ ratio across all 8 overlapping nuclei to $0.005\text{--}0.077\times 10^{-3}$ (e.g., at $^{26m}\text{Al}$: exact $+3.310\times 10^{-3}$ vs. model $+3.371\times 10^{-3}$; at $^{54}\text{Co}$: exact $+14.062\times 10^{-3}$ vs. model $+14.088\times 10^{-3}$, with $\langle\Delta L_0^{\rm sub}\rangle = +0.595\times 10^{-3}$ at $^{26m}\text{Al}$ and $+3.402\times 10^{-3}$ at $^{54}\text{Co}$). On $^{26m}\text{Al}$, the complete 6-correction net rate shift is only $-0.247\times 10^{-3}$ (`EM` 3b, $\Delta|V_{ud}| = +1.20\times 10^{-4}$) or $-0.488\times 10^{-3}$ (adopted 3b, $+2.37\times 10^{-4}$), because positive $L_0^{\rm sub}$ partially cancels the negative 3-body Fermi term.

#### 3.2 Complete Zenodo-data control audit: uncorrected Wu vs. 6-corrected Wu vs. Novario (`EM` & `SAT`)
From Wu *et al.*'s official Zenodo dataset (`doi:10.5281/zenodo.24856624`, `superallowed_decay_data.xlsx`), we first reproduce both published 11-transition unconstrained global fits (Eqs. (S31)–(S36)) to 6–7 digits: `1.8/2.0 (EM)` gives $|V_{ud}| = 0.973054(803)$ [published $0.97305(80)$; $\tilde g_p = +0.34(1.23), \tilde g_n = +0.56(87), \chi^2/\text{dof} = 5.76/8$], and $\Delta\text{NNLO}_{\rm GO}(394)$ gives $0.973498(920)$ [published $0.97350(92)$; $\tilde g_p = -1.00(1.43), \tilde g_n = +0.55(1.06), \chi^2/\text{dof} = 7.65/8$].

To attribute the Wu–Novario differences accurately without conflating the effect of the $\sigma=1$ prior with the effect of the six EFT corrections, we report **side-by-side** (a) the **uncorrected Wu control** (without the six corrections), (b) **Wu + all 6 corrections** (`EM` 3b and adopted 3b, propagating 3-body NME errors), and (c) **Novario *et al.* (`1.8/2.0 (EM)` and `NNLO_sat`, CCSDT-1)** on the identical 8-nucleus overlap (`10C, 26mAl, 26Si, 34Cl, 34Ar, 46V, 50Mn, 54Co`) and 7-nucleus overlap (excluding $^{10}\text{C}$), under **both** the $\sigma=1$ Gaussian prior (`2D`) **and** unconstrained (`2A`/`2C`) fits, plus the full 11-nucleus sets and $^{14}\text{O}$ bridge:

| Subset & Fit Prescription | $\vert V_{ud}\vert$ | $\tilde g_p$ | $\tilde g_n$ | $\chi^2/\text{dof}$ | $\Delta\vert V_{ud}\vert$ vs. Nov `EM` / `SAT` |
|---|---|---|---|---|---|
| **8-overlap, $\sigma=1$ prior (`2D`)** | | | | | |
| **Wu `EM` UNCORRECTED (control)** | **$0.97334(53)$** | $+0.06(0.78)$ | $+0.26(0.65)$ | $5.03/7$ | **$-0.00011$ / $-0.00029$** |
| Wu `EM` + 6 corr [`EM` 3b] | $0.97343(59)$ | $+0.20(0.88)$ | $+0.26(0.72)$ | **$1.46/7$** | $-0.00002$ / $-0.00021$ |
| Wu `EM` + 6 corr [Ad 3b] | $0.97345(59)$ | $+0.47(0.88)$ | $+0.37(0.72)$ | $4.63/7$ | $+0.00000$ / $-0.00018$ |
| Wu $\Delta\text{NNLO}_{\rm GO}$ UNCORR $\to$ +6 corr [`EM` 3b] | $0.97342(53) \to 0.97339(58)$ | $-0.44 \to -0.02$ | $+0.38 \to +0.44$ | $5.98 \to 1.57/7$ | $-0.00004 \to -0.00006$ (`EM`) |
| **Novario `EM` (CCSDT-1, `2D`)** | **$0.97345(60)$** | $+0.19(0.95)$ | $+0.53(0.89)$ | $3.85/5^*$ | — |
| Novario `SAT` (CCSDT-1, `2D`) | $0.97364(50)$ | $-0.01(0.98)$ | $+0.51(0.95)$ | $4.83/5^*$ | — |
| **8-overlap, UNCONSTRAINED (`2A`/`2C`)** | | | | | |
| **Wu `EM` UNCORRECTED (control)** | **$0.97314(82)$** | $+0.25(1.28)$ | $+0.48(0.89)$ | $4.89/5$ | **$+0.00197$ / $+0.00239$** |
| **Wu `EM` + 6 corr [`EM` 3b]** | **$0.97262(129)$** | $+1.41(2.08)$ | $+0.91(1.20)$ | **$0.94/5$** | **$+0.00145$ / $+0.00187$** |
| Wu `EM` + 6 corr [Ad 3b] | $0.97185(128)$ | $+3.02(2.08)$ | $+1.56(1.21)$ | $2.62/5$ | $+0.00068$ / $+0.00110$ |
| **Novario `EM` (CCSDT-1, `2C`)** | **$0.97117(173)$** | $+3.04(3.03)$ | $+3.05(2.01)$ | $1.65/5$ | — |
| Novario `SAT` (CCSDT-1, `2C`) | $0.97075(231)$ | $+2.93(5.27)$ | $+5.95(3.28)$ | $1.82/5$ | — |
| **7-overlap (no $^{10}$C), $\sigma=1$ prior (`2D`)** | | | | | |
| **Wu `EM` UNCORRECTED (control)** | **$0.97349(57)$** | $+0.08(0.78)$ | $+0.02(0.73)$ | $4.52/6$ | **$-0.00026$ / $-0.00039$** |
| Wu `EM` + 6 corr [`EM` 3b] | $0.97366(65)$ | $+0.21(0.88)$ | $-0.09(0.82)$ | **$0.64/6$** | $-0.00010$ / $-0.00022$ |
| Wu `EM` + 6 corr [Ad 3b] | $0.97374(65)$ | $+0.49(0.88)$ | $-0.07(0.82)$ | $3.32/6$ | $-0.00001$ / $-0.00014$ |
| Wu $\Delta\text{NNLO}_{\rm GO}$ UNCORR $\to$ +6 corr [`EM` 3b] | $0.97356(56) \to 0.97360(61)$ | $-0.41 \to +0.04$ | $+0.13 \to +0.08$ | $5.37 \to 0.55/6$ | $-0.00020 \to -0.00016$ (`EM`) |
| **Novario `EM` (CCSDT-1, `2D`)** | **$0.97376(64)$** | $+0.24(0.95)$ | $+0.03(0.95)$ | $1.74/4^*$ | — |
| Novario `SAT` (CCSDT-1, `2D`) | $0.97388(52)$ | $+0.06(0.98)$ | $+0.07(0.98)$ | $1.21/4^*$ | — |
| **7-overlap (no $^{10}$C), UNCONSTRAINED (`2C`)** | | | | | |
| **Wu `EM` UNCORRECTED (control)** | **$0.97341(93)$** | $+0.21(1.29)$ | $+0.08(1.10)$ | $4.51/4$ | **$+0.00111$ / $+0.00104$** |
| **Wu `EM` + 6 corr [`EM` 3b]** | **$0.97328(158)$** | $+1.00(2.15)$ | $+0.08(1.67)$ | **$0.43/4$** | **$+0.00098$ / $+0.00091$** |
| Wu `EM` + 6 corr [Ad 3b] | $0.97252(158)$ | $+2.61(2.15)$ | $+0.72(1.67)$ | $2.09/4$ | $+0.00022$ / $+0.00015$ |
| **Novario `EM` (CCSDT-1, `2C`)** | **$0.97230(230)$** | $+2.61(3.09)$ | $+1.16(3.23)$ | $1.09/4$ | — |
| Novario `SAT` (CCSDT-1, `2C`) | $0.97237(289)$ | $+2.24(5.31)$ | $+2.31(5.06)$ | $0.93/4$ | — |
| **Full sets & $^{14}$O bridge (`1.8/2.0 (EM)` unless noted)** | | | | | |
| Wu `EM` 11-nuc UNCORR (`2A` pub. / `2D` prior=1) | $0.97305(80)$ / $0.97330(53)$ | $+0.34$ / $+0.09$ | $+0.56$ / $+0.30$ | $5.76/8$ / $5.96/10$ | — |
| Wu `EM` 11-nuc + 6 corr [`EM` 3b] (`2A` / `2D`) | $0.97250(123)$ / $0.97338(59)$ | $+1.46$ / $+0.22$ | $+1.08$ / $+0.34$ | $1.49/8$ / $2.18/10$ | — |
| Wu `EM` 10-nuc (no $^{10}$C) UNCORR $\to$ +6 corr (`2D`) | $0.97344(57) \to 0.97359(64)$ | $+0.10 \to +0.22$ | $+0.08 \to +0.02$ | $5.51 \to 1.46/9$ | — |
| Novario `EM` 7-ov + $\{^{38m}\text{K}, ^{42}\text{Sc}, ^{38}\text{Ca}\}$ (`2D`) | $0.97374(63)$ | $+0.29(0.94)$ | $+0.08(0.93)$ | $2.00/7^*$ | $-0.00002$ vs. 7-ov |
| **Novario `EM` / `SAT` 7-ov + $^{14}\text{O}$ ONLY (`2D`)** | **$0.97434(48)$ / $0.97411(41)$** | $+0.33$ / $+0.10$ | $-0.93$ / $-0.35$ | $3.64/5^*$ / $1.74/5^*$ | **$+0.00058$ / $+0.00023$ vs. 7-ov** |
| **Novario `EM` / `SAT` Full 11 (`2D`, Eq. (56) avg $0.97420(48)$)** | **$0.97431(47)$ / $0.97409(41)$** | $+0.37$ / $+0.12$ | $-0.88$ / $-0.30$ | $3.91/8^*$ / $2.08/8^*$ | — |

*(Note: $^*$Novario's `2D` $\text{dof} = N - 3$ convention vs. Wu-refit $N + 2 - 3 = N - 1$ counting the 2 Gaussian priors; raw $\chi^2$ values are directly comparable.)*

This control audit establishes five unambiguous conclusions:
1. **The 8-nucleus `2D` agreement is essentially already present *without* the six corrections**: applying the same $\sigma=1$ prior to **uncorrected** Wu `EM` yields **$0.97334(53)$** on the 8-overlap — already within $-0.00011$ of Novario `EM` ($0.97345(60)$) — and **$0.97349(57)$** on the 7-overlap ($-0.00026$ below Novario `EM` $0.97376(64)$). Adding all six corrections nudges 8-ov `2D` by only $+0.00009$ (`EM` 3b: $0.97343$) / $+0.00011$ (`Ad` 3b: $0.97345$), and nudges 7-ov `2D` by $+0.00017$ (`EM` 3b: $0.97366$) / $+0.00025$ (`Ad` 3b: $0.97374$). (For $\Delta\text{NNLO}_{\rm GO}$, adding the 6 corrections even nudges 8-ov `2D` slightly downward from $0.97342$ to $0.97339$.)
2. **What the six corrections actually do**: They restore exact $\Lambda$-invariance and **dramatically improve goodness of fit** across every dataset ($\chi^2$ drops by $3\text{--}7\times$ with `EM`-consistent 3-body NMEs: $5.76\to 1.49$ on 11-nuc `2A`, $5.03\to 1.46$ on 8-ov `2D`, $4.52\to 0.64$ on 7-ov `2D`, and $7.65\to 1.16$ on $\Delta\text{NNLO}_{\rm GO}$ `2A`), confirming the six omitted terms are physically necessary. However, they do **not** resolve the Wu–Novario $|V_{ud}|$ gap: in unconstrained fits they pull $\tilde g_p$ upward along the $\rho\simeq -0.95$ valley and **lower** $|V_{ud}|$ ($0.97305 \to 0.97250$ on 11-nuc `EM`; $0.97314 \to 0.97262$ on 8-ov `EM`).
3. **Exact scope of the $\le 0.00010$ agreement vs. unconstrained spread**: Agreement to $\le 0.00010$ between Wu + 6 corrections and Novario holds **specifically for the `1.8/2.0 (EM)` interaction with the $\sigma=1$ (`2D`) prior** ($-0.00002$ to $+0.00000$ on 8-ov; $-0.00010$ to $-0.00001$ on 7-ov). Against Novario `NNLO_sat` (`2D`), differences are $0.00018\text{--}0.00021$ (8-ov) and $0.00014\text{--}0.00022$ (7-ov). Crucially, on the **exact same 8- and 7-nucleus subsets without the $\sigma=1$ prior (unconstrained `2A`/`2C`)**, corrected Wu `EM` [`EM` 3b] and Novario `EM` **differ by $0.0010$ to $0.0015$** ($+0.00145$ on 8-ov: $0.97262(129)$ vs. $0.97117(173)$; $+0.00098$ on 7-ov: $0.97328(158)$ vs. $0.97230(230)$; and $+0.00197$ / $+0.00111$ for uncorrected Wu vs. Novario `EM`), consistent within the large unconstrained uncertainties ($\sigma \simeq 0.0008\text{--}0.0023$).
4. **Why $^{14}\text{O}$ drives the remaining shift to Novario's full `2D` fit**: Adding $\{^{38m}\text{K}, ^{42}\text{Sc}, ^{38}\text{Ca}\}$ to Novario's 7-overlap changes `2D EM` by only $-0.00002$ ($0.97376 \to 0.97374$), whereas adding $^{14}\text{O}$ alone — absent from Wu *et al.*'s dataset — jumps `2D EM` by **$+5.80\times 10^{-4}$** ($0.97376 \to 0.97434$, pulling $\tilde g_n$ from $+0.03$ to $-0.93$) and `2D SAT` by $+2.28\times 10^{-4}$ ($0.97388 \to 0.97411$, average $+4.04\times 10^{-4}$).
5. **Summary attribution**: The `~0.00115` difference between Wu *et al.*'s published unconstrained `EM` result (`0.97305(80)`) and Novario *et al.*'s Eq. (56) (`0.97420(48)`) is **not** resolved by the six EFT corrections; it reflects predominantly (a) **prior choice** (unconstrained `2A` vs. $\sigma=1$ `2D` prior, $+0.00025$ on 11-nuc and $+0.00021$ on 8-ov uncorrected Wu) and $^{10}\text{C}$ exclusion ($+0.00014$ on 11$\to$10 nuc, $+0.00015$ on 8$\to$7 ov), (b) **Novario's inclusion of $^{14}\text{O}$** ($+0.00058$ `EM` / $+0.00023$ `SAT`), and (c) subleading many-body (`VS-IMSRG` vs. `CCSDT-1`) and EFT-correction differences.

### 4. End-2026 Free Neutron $|V_{ud}^n|$ and Neutron-Anchored Joint Superallowed (`2C`) + Neutron Fit

Using the QFT factorization master formula of Vander Griend, Cao, Hill, and Plestid (`arXiv:2501.17916v2` **Eq. (28)**) updated with the exact finite-electron-mass two-loop $\mathcal{O}(\alpha^2)$ static correction $\delta_{R,\rm static}(\mu_{\rm UV}=\Delta) = 29.199(1)\times 10^{-3}$ (`arXiv:2611.34804v1` **Eq. (41)**; cross-checked against `arXiv:2612.02397` Table 1) and $\delta_{\rm recoil}+\delta_{\rm rad.rec.} = -2.14\times 10^{-3}$:
$$\tau_n\,|V_{ud}^n|^2 (1 + 3\lambda^2)\,[1 + \Delta_R(\Delta)]\,[1 + 27.059(1)\times 10^{-3}] = 5263.284(17)\,\text{s},$$
with $\overline{\text{MS}}$ matching (`2501.17916v2` **Eq. (35)**) $1 + \Delta_R(\Delta) = R(\Delta, m_p)\,[1 + \Delta_R^V - 11\alpha/(8\pi)]$, $R(\Delta, m_p) = 1.0234650$. PDG 2026 §67 (Eq. (67.6)) still quotes PDG 2022 neutron inputs ($\tau_n = 879.4(6)\,\text{s}$, $g_A = 1.2756(13)$), omitting PDG 2026's own June 2026 Neutron Listing (`rpp2026-list-n.pdf`: $\tau_n^{\rm UCN} = 878.3(4)\,\text{s}$, `MUSEDINOVIC 25` UCN$\tau$ $877.82(29)\,\text{s}$, $\lambda = -1.2753(13)$, `MAERKISCH 19` PERKEO-III $-1.27641(56)$). Updating with the 2026 Neutron Listing yields $|V_{ud}^n| = 0.97439(86)$ [disp] / $0.97447(86)$ [lat] (PDG 2026 UCN+$\lambda$ avg), and $0.97396(41)$ [disp] / $0.97403(40)$ [lat] (UCN$\tau$ 2025 + PERKEO-III); by contrast, the beam lifetime (`YUE 13`, $887.7(2.2)\,\text{s}$) + PERKEO-III gives $0.96852(126)$ [disp], while aSPECT ($\lambda = -1.2677(28)$) + UCN$\tau$ 2025 gives $0.97950(180)$ [disp].

In the SM (and under universal $u\leftrightarrow d$ vector-current shifts), free neutron decay and superallowed $0^+\to 0^+$ decays share the exact single-nucleon coupling $|V_{ud}| g_V(m_n)$, whereas neutron decay has $\tilde{g}_{Vp}^{NN} = \tilde{g}_{Vn}^{NN} = 0$. Minimizing the joint 12-observable objective at fixed $g_V(m_n)$ and propagating $\delta g_V(m_n)$, $\mu$-variation, CC truncation, and $U$-subtraction externally:
$$\chi^2_{\rm joint}(V_{ud}, \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN}; g_V) = \left(\frac{V_{ud} - V_{ud}^n(g_V)}{\sigma_{\rm exp+LD}(V_{ud}^n)}\right)^2 + \chi^2_{\rm 2C}(V_{ud}, \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN}; g_V),$$
yields $|V_{ud}^{\rm joint}| = 0.97393(40)$ [disp] / $0.97400(39)$ [lat] (with UCN$\tau$25+PERKEO-III) and $0.97419(77)$ [disp] / $0.97426(77)$ [lat] (with PDG 2026 UCN+$\lambda$ avg). Exact Fisher weights $w_n = \sigma_{\rm exp+LD}^{-2}(V_{ud}^n) / [\sigma_{\rm exp+LD}^{-2}(V_{ud}^n) + \sigma^{-2}(V_{ud}^{\rm 2C})]$ give $w_n = 91.1\%$ (`EM`) / $95.0\%$ (`SAT`) ($93.1\%$ avg) for best-$n$ and $68.2\%$ (`EM`) / $79.7\%$ (`SAT`) ($73.9\%$ avg) for PDG26-$n$. Thus the joint fit does **not** independently tighten $|V_{ud}|$ beyond neutron decay ($0.97393(40)$ vs. $0.97396(41)$); rather, fixing $|V_{ud}|$ from neutron decay breaks the $v_3$ degeneracy and cancels $g_V(m_n)$ to leading order ($\sigma_{g_V}(\tilde{g}_{Vp}^{NN}) \le 3\times 10^{-4}$, $\sigma_{g_V}(\tilde{g}_{Vn}^{NN}) \le 7.1\times 10^{-4}$), extracting $\Delta_R^V$-independent empirical constraints $\tilde{g}_{Vp}^{NN} = +1.67 \pm 1.16$ (`EM`), $+0.94 \pm 1.77$ (`SAT`) and $\tilde{g}_{Vn}^{NN} = -1.29 \pm 0.89$ (`EM`), $-0.71 \pm 1.49$ (`SAT`) directly from superallowed data without a theoretical prior.

### 5. Exact Schur-Complement Decomposition of $\chi^2_{\rm SM}(\rho_{\rm lat})$ Across `FLAG Nf=2+1+1` & `Nf=2+1` and LEFT/SMEFT Model Selection

For $(V_{ud}^\beta, V_{us}^{K_{\ell 3}}, r_{K_{\ell 2}})$ ($r_{K_{\ell 2}} \equiv |V_{us}/V_{ud}|_{K_{\ell 2}/\pi_{\ell 2}}$) with kaon covariance
$$\Sigma_K(\rho_{\rm lat}) = \begin{pmatrix} \sigma_{K_{\ell 3},\rm exp}^2 + \sigma_{K_{\ell 3},\rm lat}^2 & \rho_{\rm lat}\,\sigma_{K_{\ell 3},\rm lat}\,\sigma_{r,\rm lat} \\ \rho_{\rm lat}\,\sigma_{K_{\ell 3},\rm lat}\,\sigma_{r,\rm lat} & \sigma_{r,\rm exp}^2 + \sigma_{r,\rm lat}^2 \end{pmatrix},$$
$\text{Corr}(V_{us,\rm lat}^{K_{\ell 3}}, r_{\rm lat}) = +\rho_{\rm lat} \equiv \text{Corr}(f_+(0), f_K/f_\pi)$ since both scale inversely with their lattice denominators. Expanding $\chi^2_K(V_{us})$ around the pure-meson minimum $\widehat{V}_{us}^{\rm meson}(\rho_{\rm lat})$ under $V_{ud}(V_{us}) = \sqrt{1 - V_{us}^2 - |V_{ub}|^2}$ and completing the square gives the orthogonal Schur-complement identity (exact to machine precision, $< 10^{-12}$, in the linearized Gaussian model around $\widehat{V}_{us}^{\rm meson}$, while the exact nonlinear sum $\chi^2_{\rm SM,min} = \chi^2_{\rm meson} + \chi^2_{\beta\text{-}K}$ holds identically to $< 10^{-13}$ and matches the analytic quadratic Schur term to $< 1.6\times 10^{-3}$ across all datasets and $\rho_{\rm lat}$):
$$\chi^2_{\rm SM,min} = \chi^2_{\rm meson}(\rho_{\rm lat}) + \frac{\big[V_{ud}^\beta - \widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat})\big]^2}{\sigma^2(V_{ud}^\beta) + \sigma^2(\widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat}))} \ge \chi^2_{\rm meson}(\rho_{\rm lat}).$$
Because $\partial\Delta_{\rm CKM}^{(3)}/\partial V_{us}^{K_{\ell 3}} = 2V_{us}^{K_{\ell 3}}(1 + r_{K_{\ell 2}}^{-2}) > 0$ and $\partial\Delta_{\rm CKM}^{(3)}/\partial r_{K_{\ell 2}} = -2(V_{us}^{K_{\ell 3}})^2 r_{K_{\ell 2}}^{-3} < 0$ have opposite signs, $\rho_{\rm lat} > 0$ strictly increases $\chi^2_{\rm meson}(\rho_{\rm lat})$ across all four kaon datasets, while the overall significance depends sharply on **`FLAG Nf=2+1+1` vs. `FLAG Nf=2+1`** (here `FLAG 2024 lat-IB` pairs PDG 2026 Eq. (67.11) $|V_{us}|f_+(0)=0.21656(35)$ with FLAG 2024 $f_+(0)=0.9698(17)$ and lat-IB $|V_{us}/V_{ud}|=0.23131(45)$; substituting FLAG 2024 Eq. (65)'s older $0.21654(41)$ shifts the lat-IB meson floor slightly from $3.04\sigma$ to $2.92\sigma$ at $\rho_{\rm lat}=0$, $2.61\text{--}3.38\sigma$ for $[-0.5,+0.5]$):

| Kaon / Lattice Input Set | Pure-Meson Floor $\sqrt{\chi^2_{\rm meson}}$ ($\rho_{\rm lat} = 0$) | Range for $\rho_{\rm lat}\in[-0.5, +0.5]$ | $\rho_{\rm lat} = +0.75$ | $\Delta_{\rm CKM}^{(3)}$ ($\rho_{\rm lat}=0$) [$10^{-3}$] |
|---|---|---|---|---|
| **FLAG 2024 lat-IB ($N_f=2+1+1$)** | **$3.04\sigma$** ($\chi^2=9.27, p=0.0023$) | $2.69\text{--}3.58\sigma$ | $3.99\sigma$ | $-18.15(5.91)$ [$3.07\sigma$] |
| **FLAG 2024 ChPT-IB ($N_f=2+1+1$)** | **$2.74\sigma$** ($\chi^2=7.51, p=0.0061$) | $2.46\text{--}3.15\sigma$ | $3.44\sigma$ | — |
| **PDG 2026 §67 ($N_f=2+1+1$)** | **$2.59\sigma$** ($\chi^2=6.70, p=0.0097$) | $2.27\text{--}3.09\sigma$ | $3.49\sigma$ | — |
| **FLAG 2024 ($N_f=2+1$)** | **$1.83\sigma$** ($\chi^2=3.35, p=0.0672$) | **$1.57\text{--}2.30\sigma$** | $2.72\sigma$ | $-16.51(8.95)$ [$1.85\sigma$] |

| $\vert V_{ud}\vert$ Scenario | $\vert V_{ud}\vert$ | $\Delta_{\rm CKM}^{(1)}$ [$10^{-3}$] ($N_f=2+1+1$ / $N_f=2+1$) | $\Delta_{\rm CKM}^{(2)}$ [$10^{-3}$] ($N_f=2+1+1$ / $N_f=2+1$) | $\chi^2_{\beta\text{-}K}$ at $\rho=0$ ($2+1+1$ / $2+1$) |
|---|---|---|---|---|
| PDG 2026 §67 (HT20) | $0.97367(32)$ | $-2.09(67)$ [$3.1\sigma$] / $-1.88(71)$ [$2.7\sigma$] | $-1.23(69)$ [$1.8\sigma$] / $-1.09(73)$ [$1.5\sigma$] | $5.59$ / $4.59$ |
| **Novario26 Eq. (57) (conserv.)** | **$0.97390(60)$** | **$-1.64(1.19)$ [$1.4\sigma$] / $-1.43(1.22)$ [$1.2\sigma$]** | **$-0.76(1.25)$ [$0.6\sigma$] / $-0.62(1.27)$ [$0.5\sigma$]** | **$0.82$ / $0.67$** |
| Novario26 Eq. (56) (`2D` pub.) | $0.97420(48)$ | $-1.05(96)$ [$1.1\sigma$] / $-0.85(99)$ [$0.9\sigma$] | $-0.14(1.00)$ [$0.1\sigma$] / $-0.01(1.04)$ [$0.0\sigma$] | $0.26$ / $0.16$ |
| `EFT 2D` + Crosas26 [disp] | $0.97418(48)$ | $-1.10(96)$ [$1.1\sigma$] / $-0.89(99)$ [$0.9\sigma$] | $-0.18(1.00)$ [$0.2\sigma$] / $-0.05(1.04)$ [$0.0\sigma$] | $0.31$ / $0.20$ |
| `EFT 2D` + Crosas26 [lat] | $0.97425(47)$ | $-0.96(95)$ [$1.0\sigma$] / $-0.75(98)$ [$0.8\sigma$] | $-0.04(99)$ [$0.0\sigma$] / $+0.10(1.02)$ [$0.1\sigma$] | $0.17$ / $0.09$ |
| **Joint `2C`+best $n$ [disp]** | **$0.97393(40)$** | **$-1.58(81)$ [$2.0\sigma$] / $-1.37(84)$ [$1.6\sigma$]** | **$-0.69(84)$ [$0.8\sigma$] / $-0.56(88)$ [$0.6\sigma$]** | **$1.63$ / $1.28$** |
| Joint `2C`+best $n$ [lat] | $0.97400(39)$ | $-1.44(79)$ [$1.8\sigma$] / $-1.23(82)$ [$1.5\sigma$] | $-0.54(82)$ [$0.7\sigma$] / $-0.41(86)$ [$0.5\sigma$] | $1.27$ / $0.97$ |
| Neutron PDG26 UCN+$\lambda$ [disp] | $0.97439(86)$ | $-0.68(1.70)$ [$0.4\sigma$] / $-0.47(1.71)$ [$0.3\sigma$] | $+0.26(1.78)$ [$0.1\sigma$] / $+0.39(1.80)$ [$0.2\sigma$] | $0.00$ / $0.00$ |

In LEFT (`arXiv:2208.11707` Eqs. (8)–(11), `arXiv:2311.00021` App. A.2), keeping leading $\mathcal{O}(v^2/\Lambda^2)$ BSM shifts with $\Delta\epsilon_R \equiv \epsilon_R^s - \epsilon_R^d$, pure right-handed currents obey
$$\Delta_{\rm CKM}^{(1)} = 2\epsilon_R^d + 2\Delta\epsilon_R |V_{us}|^2, \qquad \Delta_{\rm CKM}^{(2)} = 2\epsilon_R^d - 2\Delta\epsilon_R |V_{us}|^2, \qquad \Delta_{\rm CKM}^{(3)} = 2\epsilon_R^d + 2\Delta\epsilon_R(2 - |V_{us}|^2).$$
Cirigliano *et al.* `2208.11707` **Eq. (11)** already obtained $\epsilon_R = -0.69(27)\times 10^{-3}$ and $\Delta\epsilon_R = -3.9(1.6)\times 10^{-3}$, whose sum $\epsilon_R^s = \epsilon_R + \Delta\epsilon_R = -4.59\times 10^{-3}$ already yields the strange right-handed coupling. Updating the 2-parameter inversion and 1-parameter AIC model selection (`Univ_eL/eR`, `Strange_eRs`, `Pseudo_DeP`) to end-2026 inputs shows:
- **Under `FLAG 2024 lat-IB (Nf=2+1+1)`**: $\epsilon_R^s$ remains $-4.7$ to $-5.0(1.5)\times 10^{-3}$ (matching `2208.11707` Eq. (11)), while $\epsilon_R^d$ shrinks toward zero across 2026 $|V_{ud}|$ values ($-6.0(6.1)\times 10^{-4}$ for Novario conservative $0.9739(6)$, $-3.2(4.9)\times 10^{-4}$ for `EFT 2D` [disp], $-5.7(4.0)\times 10^{-4}$ for Joint `2C`+best $n$ [disp]). Thus 1-parameter universal $\epsilon_L^{\rm eff}/\epsilon_R$ yields weak/penalized AIC ($\Delta\text{AIC} = -0.22$ for Novario $0.9739(6)$, $+0.93$ for `EFT 2D`, $-0.80$ for Joint `2C`+best $n$ [disp] at $\rho_{\rm lat}=0$), whereas strange-only $\epsilon_R^s$ reduces 2-dof SM $\chi^2 = 9.27\text{--}10.90$ to $0.01\text{--}1.98$ ($\Delta\text{AIC} = -6.92$ to $-7.26$ at $\rho_{\rm lat}=0$, $-10.37$ to $-10.83$ at $\rho_{\rm lat}=+0.50$).
- **Under `FLAG 2024 (Nf=2+1)`**: The SM already fits acceptably at $\rho_{\rm lat}=0$ ($\chi^2 = 3.35\text{--}4.63$, $p = 0.099\text{--}0.187$ across Novario $0.9739(6)$, `EFT 2D`, Joint `2C`+best $n$, and Neutron PDG26), with $\epsilon_R^s = -4.2(2.3)\times 10^{-3}$ at only $1.8\sigma$ ($\Delta\text{AIC} = -1.27$ to $-1.35$; $2.3\sigma$, $\Delta\text{AIC} = -3.15$ to $-3.28$ at $\rho_{\rm lat}=+0.50$). Thus neither unitarity violation nor BSM model preference is robust across lattice flavor ensembles. Against HFLAV/PDG26 hadronic $\tau$ decays ($|V_{us}| = 0.2208(14)$), the deficit is $2.7\sigma$ for Joint `2C`+best $n$ [disp] ($2.1\sigma$ for Novario $0.9739(6)$, $2.0\sigma$ for `EFT 2D`), while BESIII's $\Lambda\to p e^-\bar\nu_e$ extraction ($0.2339(41)$) pulls $+1.4\text{--}1.8\sigma$ above unitarity ($+2.6\sigma$ above $K_{\ell 3}$).

## Verification

`verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; zero network calls; clean under `python3 -B -W error verify.py`, exit code `0`, runtime `~10–12 s`) reproduces every number in `SOLUTION.md` and `CHANGES.md` and enforces automated assertions checking:
1. Exact reproduction of `arXiv:2611.18843` Table 15 (`tab:phase4`, $\overline{\mathcal{P}} t$ to $< 0.35\,\text{s}$ across all 12 nuclei), Tables 9–10 (`0C`, `1C`, `2C`, `2D` to $< 6\times 10^{-5}$), and Eq. (56) (`0.97420(48)`).
2. Numerical Hessian step-size convergence ($\epsilon$ vs. $\epsilon/2$ to `< 1e-4` relative tolerance) and linearized SVD vs. nonlinear Hessian covariance agreement (`< 1.5%`).
3. Exact $\Lambda$-invariance of the consistent EFT ($5.20\times 10^{-14}$) vs. exact match to Wu *et al.*'s $\Lambda$-violation derivative (`+34.6601e-3` at $^{54}\text{Co}$; `+67.1622e-3` at $^{74}\text{Rb}$).
4. Exact reproduction of Wu *et al.*'s published Zenodo global fits (`1.8/2.0 (EM)` `0.973054(803)`, $\chi^2=5.764$; $\Delta\text{NNLO}_{\rm GO}(394)$ `0.973498(920)`, $\chi^2=7.653$), phase-space 6-piece agreement with $\overline{P}_{\rm Novario}/\overline{P}_{\rm Wu} - 1$ to `< 0.08e-3` across all 8 overlap nuclei, **side-by-side uncorrected Wu control (`0.97334` on 8-ov vs. Novario `EM` `0.97345`; `0.97349` on 7-ov vs. Novario `EM` `0.97376`) vs. 6-corrected Wu and Novario `EM`/`SAT` under both $\sigma=1$ prior and unconstrained fits (confirming `0.0010–0.0015` unconstrained overlap differences)**, and $^{14}\text{O}$ leverage (`+5.80e-4` for `EM`).
5. Exact neutron master-formula normalization (`5263.284 s`), `2501.17916v2` Eq. (35) $\Delta_R(\Delta)$ check (`45.03e-3`), and $g_V(m_n)$-invariance of empirical LECs in the joint `2C`+neutron fit ($\sigma_{g_V}(\tilde g_{Vp}^{NN}) \le 3\times 10^{-4}$, $\sigma_{g_V}(\tilde g_{Vn}^{NN}) \le 7.1\times 10^{-4}$; both `< 10^{-3}`).
6. Exact Schur-complement decomposition verified across all 4 kaon sets (including `FLAG Nf=2+1`), 8 $|V_{ud}|$ benchmarks, and $\rho_{\rm lat}\in[-0.5,+0.75]$: exact nonlinear sum $|\chi^2_{\rm meson} + \chi^2_{\beta\text{-}K} - \chi^2_{\rm SM}| < 10^{-13}$, exact machine-precision linearized Gaussian Schur identity (`7.70e-13 < 1e-11`), nonlinear curvature drift $|\chi^2_{\beta\text{-}K}^{\rm exact} - \chi^2_{\beta\text{-}K}^{\rm Schur}| \le 1.56\times 10^{-3} < 2\times 10^{-3}$, plus the $\sigma(V_{ud}^\beta)\to\infty$ limit (`< 1e-10`).

Exact verbatim stdout of `python3 -B -W error verify.py`:

```text
================================================================================
1. BENCHMARK REPRODUCTION OF NOVARIO ET AL. (arXiv:2611.18843)
================================================================================
Table 15 (tab:phase4, Pbar*t) max |calc - tab| across 12 nuclei: 0.31 s (< 0.01% rounding)
  EFT (0C) EM : calc=0.97413( 12)  pub=0.97413( 13)  diff=-0.2e-5  chi2/dof=0.63
  EFT (0C) SAT: calc=0.97404( 12)  pub=0.97405( 13)  diff=-0.8e-5  chi2/dof=0.22
  EFT (1C) EM : calc=0.97386( 18)  pub=0.97387( 18)  diff=-0.6e-5  chi2/dof=0.23
  EFT (1C) SAT: calc=0.97392( 20)  pub=0.97393( 21)  diff=-0.6e-5  chi2/dof=0.19
  EFT (2C) EM : calc=0.97366(125)  pub=0.97361(127)  diff=+5.5e-5  chi2/dof=0.25  gp=+2.28(2.75)  gn=-1.18(0.86)  rho_Vp=-0.968
  EFT (2C) SAT: calc=0.97359(169)  pub=0.97357(171)  diff=+1.6e-5  chi2/dof=0.21  gp=+1.97(4.76)  gn=-0.54(1.36)  rho_Vp=-0.975
  EFT (2D) EM : calc=0.97431( 47)  pub=0.97430( 47)  diff=+0.8e-5  chi2/dof=0.49  gp=+0.37(0.94)  gn=-0.88(0.62)  rho_Vp=-0.838
  EFT (2D) SAT: calc=0.97409( 41)  pub=0.97409( 41)  diff=+0.3e-5  chi2/dof=0.26  gp=+0.12(0.98)  gn=-0.30(0.78)  rho_Vp=-0.777

================================================================================
2. END-2026 SUPERALLOWED EFT: Z^0 O(a^2) QED, XSN25 dC, NLL_s gV, SVD & CVC
================================================================================

(a) Incremental impact of post-Nov-13-2026 updates on EFT fits (11 transitions):
  Variant (0C):
    Novario26 baseline    : EM=0.97413(12) [c2/10=0.63] | SAT=0.97404(12) [c2/10=0.22]
    +Crosas26 Z0a2        : EM=0.97411(12) [c2/10=0.62] | SAT=0.97402(12) [c2/10=0.22]
    +CHPV26 Z0a2          : EM=0.97412(12) [c2/10=0.63] | SAT=0.97404(12) [c2/10=0.22]
    +Crosas26 + XSN25 dC  : EM=0.97385(20) [c2/10=0.45] | SAT=0.97381(20) [c2/10=0.23]
    +Crosas26 + Lat gV    : EM=0.97418(12) [c2/10=0.62] | SAT=0.97409(12) [c2/10=0.22]
    +Crosas26+XSN25+Lat   : EM=0.97392(20) [c2/10=0.45] | SAT=0.97388(20) [c2/10=0.23]
  Variant (2C):
    Novario26 baseline    : EM=0.97366(125) gp=+2.28 gn=-1.18 | SAT=0.97359(169) gp=+1.97 gn=-0.54
    +Crosas26 Z0a2        : EM=0.97363(125) gp=+2.29 gn=-1.17 | SAT=0.97355(169) gp=+1.99 gn=-0.52
    +CHPV26 Z0a2          : EM=0.97367(125) gp=+2.26 gn=-1.19 | SAT=0.97359(169) gp=+1.93 gn=-0.55
    +Crosas26 + XSN25 dC  : EM=0.97486(159) gp=-0.00 gn=-2.38 | SAT=0.97503(211) gp=-1.45 gn=-2.35
    +Crosas26 + Lat gV    : EM=0.97371(125) gp=+2.30 gn=-1.17 | SAT=0.97362(169) gp=+1.99 gn=-0.52
    +Crosas26+XSN25+Lat   : EM=0.97493(159) gp=-0.00 gn=-2.38 | SAT=0.97510(211) gp=-1.45 gn=-2.35
  Variant (2D):
    Novario26 baseline    : EM=0.97431( 47) gp=+0.37 gn=-0.88 | SAT=0.97409( 41) gp=+0.12 gn=-0.30
    +Crosas26 Z0a2        : EM=0.97429( 47) gp=+0.37 gn=-0.88 | SAT=0.97407( 41) gp=+0.12 gn=-0.30
    +CHPV26 Z0a2          : EM=0.97430( 47) gp=+0.37 gn=-0.89 | SAT=0.97409( 41) gp=+0.12 gn=-0.30
    +Crosas26 + XSN25 dC  : EM=0.97419( 55) gp=+0.08 gn=-0.87 | SAT=0.97395( 47) gp=-0.01 gn=-0.41
    +Crosas26 + Lat gV    : EM=0.97436( 47) gp=+0.37 gn=-0.88 | SAT=0.97414( 41) gp=+0.12 gn=-0.30
    +Crosas26+XSN25+Lat   : EM=0.97426( 55) gp=+0.08 gn=-0.88 | SAT=0.97402( 47) gp=-0.01 gn=-0.41

(b) Full EFT (2D) EM/SAT-averaged error budgets (reproducing 2611.18843 Eq. 56):
  Novario26 baseline (Eq. 56) : Vud=0.97420(44)st(12)gV(1)mu(4)CC(9)U(11)chi => TOT=48x10^-5
  EFT2D+Crosas26+HT20 [disp]  : Vud=0.97418(44)st(12)gV(1)mu(4)CC(9)U(11)chi => TOT=48x10^-5
  EFT2D+Crosas26+XSN25[disp]  : Vud=0.97407(51)st(12)gV(1)mu(3)CC(17)U(12)chi => TOT=57x10^-5
  EFT2D+Crosas26+HT20 [lat]   : Vud=0.97425(44)st( 8)gV(1)mu(4)CC(9)U(11)chi => TOT=47x10^-5
  EFT2D+Crosas26+XSN25[lat]   : Vud=0.97414(51)st( 8)gV(1)mu(3)CC(17)U(12)chi => TOT=56x10^-5
  Shift from Novario26 Eq. (56) baseline: +Crosas26 [disp] = -2.2x10^-5 (+Lat gV = +5.0x10^-5)
  Note: Novario26 Eq. (57) / 2611.18830 Eq. (8) conservative published value = 0.97390(60).

(c) Exact Fisher/SVD eigenstructure of 11-transition EFT (2C, +Crosas26, HT20, disp):
  EM : s = [9.0981, 1.2367, 0.3292], kappa = 27.64
       VIF = [lnVud:104.15, gp:78.75, gn:7.89]
       soft mode v3 = [+0.4156 (1e3 dlnVud), -0.8991 (gp), -0.1372 (gn)]
       exact profile dVud/dgp = -4.405e-4, sigma(Vud|gp) = 3.122e-4, Vud(gp=0) = 0.97464(31)
  SAT: s = [8.6888, 0.7929, 0.1964], kappa = 44.23
       VIF = [lnVud:191.50, gp:147.83, gn:11.76]
       soft mode v3 = [+0.3366 (1e3 dlnVud), -0.9331 (gp), -0.1269 (gn)]
       exact profile dVud/dgp = -3.464e-4, sigma(Vud|gp) = 3.796e-4, Vud(gp=0) = 0.97424(38)

(d) CVC-constrained unitarity restoration bounds (11 transitions, EFT 0C+Crosas26):
  [EM] Target Vud_unit(Kl3) = 0.97474 (baseline 0C chi2=6.21, dof=10):
    Universal c0          : c=-0.00130, mean_shift=-1.298e-3, chi2= 6.25 (dchi2= +0.04, p=0.7937)
    Linear c1*(Z/20)      : c=-0.00212, mean_shift=-1.870e-3, chi2= 6.60 (dchi2= +0.38, p=0.7627)
    Quadratic c2*(Z/20)^2 : c=-0.00211, mean_shift=-1.792e-3, chi2=15.06 (dchi2= +8.84, p=0.1300)
    LEC gp * dp_i         : c=-1.52351, mean_shift=-1.389e-3, chi2= 8.53 (dchi2= +2.32, p=0.5771)
    LEC gn * dn_i         : c=-1.68341, mean_shift=-1.634e-3, chi2= 2.81 (dchi2= -3.41, p=0.9856)
    Isospin cT*(1+2Tz)    : c=-0.00037, mean_shift=-0.101e-3, chi2=30.74 (dchi2=+24.52, p=0.0006)
  [SAT] Target Vud_unit(Kl3) = 0.97474 (baseline 0C chi2=2.23, dof=10):
    Universal c0          : c=-0.00148, mean_shift=-1.476e-3, chi2= 2.22 (dchi2= -0.00, p=0.9943)
    Linear c1*(Z/20)      : c=-0.00224, mean_shift=-1.976e-3, chi2= 7.28 (dchi2= +5.06, p=0.6987)
    Quadratic c2*(Z/20)^2 : c=-0.00213, mean_shift=-1.804e-3, chi2=18.57 (dchi2=+16.34, p=0.0461)
    LEC gp * dp_i         : c=-2.26332, mean_shift=-1.581e-3, chi2= 3.18 (dchi2= +0.96, p=0.9768)
    LEC gn * dn_i         : c=-2.28919, mean_shift=-1.673e-3, chi2= 3.56 (dchi2= +1.33, p=0.9652)
    Isospin cT*(1+2Tz)    : c=-0.00002, mean_shift=-0.007e-3, chi2=36.64 (dchi2=+34.41, p=0.0001)

================================================================================
3. COMPLETE AUDIT & CONTROL REFIT: WU ET AL. (2612.03502) VS NOVARIO ET AL. (2611.18843)
================================================================================

(a) Exact Lambda-invariance verification (54Co, Z=26; 74Rb, Z=36):
  True EFT d(ln Gamma)/d(ln Lambda) = 5.20e-14 (exact zero)
  Wu et al. 54Co d(ln Gamma)/d(ln Lambda) = +34.6601e-3 (analytic: +34.6601e-3)
  Wu et al. 74Rb d(ln Gamma)/d(ln Lambda) = +67.1622e-3 (3-body: +67.0967e-3 + 2-body 1/gV: +0.0655e-3)

(b) Complete 6-correction decomposition (EFT_Novario - Wu26) across all 11 Wu transitions [10^-3]:
Nucl   Z  P_ex-1   P_mod  L0sub   3b_EM   3b_ad   1/gV |  Sum5_ad  Net6_EM  Net6_ad | dVud6_EM dVud6_ad
10C    5  +0.679  +0.602 +0.057  -0.783  -0.828 +0.013 |   -0.089   -0.091   -0.136 |   +0.44e-4   +0.66e-4
22Mg  11  +2.822  +2.822 +0.496  -3.134  -3.379 +0.076 |   -0.796   -0.236   -0.481 |   +1.15e-4   +2.34e-4
26mAl 12  +3.310  +3.371 +0.595  -3.645  -3.886 +0.088 |   -0.841   -0.247   -0.488 |   +1.20e-4   +2.37e-4
26Si  13  +3.810  +3.848 +0.736  -4.345  -4.722 +0.110 |   -1.319   -0.425   -0.802 |   +2.07e-4   +3.90e-4
34Cl  16  +5.601  +5.623 +1.168  -6.236  -6.702 +0.167 |   -1.899   -0.468   -0.935 |   +2.28e-4   +4.55e-4
34Ar  17  +6.235  +6.259 +1.362  -7.124  -7.832 +0.197 |   -2.558   -0.692   -1.400 |   +3.37e-4   +6.82e-4
46V   22 +10.072 +10.098 +2.367 -11.635 -12.652 +0.317 |   -4.423   -1.246   -2.263 |   +6.07e-4  +11.01e-4
50Mn  24 +12.024 +12.029 +2.860 -13.277 -14.535 +0.380 |   -4.805   -0.873   -2.131 |   +4.25e-4  +10.37e-4
54Co  26 +14.062 +14.088 +3.402 -14.663 -16.191 +0.448 |   -4.875   -0.152   -1.681 |   +0.74e-4   +8.18e-4
62Ga  30 +18.292 +18.292 +4.643 -21.209 -23.149 +0.606 |   -8.713   -2.311   -4.251 |  +11.25e-4  +20.69e-4
74Rb  36 +25.909 +25.909 +6.842 -31.470 -34.280 +0.883 |  -14.149   -4.678   -7.488 |  +22.77e-4  +36.45e-4

(c) Complete refits of Wu et al. Zenodo data: UNCORRECTED controls vs ALL 6 corrections (11, 10, 8, 7 transitions):
  Wu EM  11-nuc UNCORR (unconst 2A)           : Vud=0.97305( 80.3)  gp=+0.34(1.23)  gn=+0.56(0.87)  chi2= 5.76/8
  Wu EM  11-nuc UNCORR (prior=1 2D)           : Vud=0.97330( 52.7)  gp=+0.09(0.77)  gn=+0.30(0.64)  chi2= 5.96/10
  Wu EM  11-nuc UNCORR (g=0 0A)               : Vud=0.97352(  7.9)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 6.18/10
  Wu EM  11-nuc + 6 corr EM-3b (unconst 2A)   : Vud=0.97250(122.6)  gp=+1.46(1.92)  gn=+1.08(1.17)  chi2= 1.49/8
  Wu EM  11-nuc + 6 corr EM-3b (prior=1 2D)   : Vud=0.97338( 58.9)  gp=+0.22(0.87)  gn=+0.34(0.71)  chi2= 2.18/10
  Wu EM  11-nuc + 6 corr EM-3b (g=0 0A)       : Vud=0.97366( 12.4)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 2.43/10
  Wu EM  11-nuc + 6 corr Ad-3b (unconst 2A)   : Vud=0.97171(122.4)  gp=+2.99(1.92)  gn=+1.83(1.17)  chi2= 4.41/8
  Wu EM  11-nuc + 6 corr Ad-3b (prior=1 2D)   : Vud=0.97338( 58.8)  gp=+0.50(0.86)  gn=+0.50(0.71)  chi2= 6.83/10
  Wu EM  10-nuc (no 10C) UNCORR (2C)          : Vud=0.97329( 90.9)  gp=+0.30(1.24)  gn=+0.22(1.06)  chi2= 5.46/7
  Wu EM  10-nuc (no 10C) UNCORR (2D)          : Vud=0.97344( 56.6)  gp=+0.10(0.77)  gn=+0.08(0.72)  chi2= 5.51/9
  Wu EM  10-nuc (no 10C) + 6 corr EM-3b (2C)  : Vud=0.97298(151.0)  gp=+1.15(2.00)  gn=+0.49(1.59)  chi2= 1.20/7
  Wu EM  10-nuc (no 10C) + 6 corr EM-3b (2D)  : Vud=0.97359( 64.0)  gp=+0.22(0.87)  gn=+0.02(0.80)  chi2= 1.46/9
  Wu EM   8-ov UNCORR (unconst)               : Vud=0.97314( 82.0)  gp=+0.25(1.28)  gn=+0.48(0.89)  chi2= 4.89/5
  Wu EM   8-ov UNCORR (prior=1 2D)            : Vud=0.97334( 53.1)  gp=+0.06(0.78)  gn=+0.26(0.65)  chi2= 5.03/7
  Wu EM   8-ov UNCORR (g=0)                   : Vud=0.97353(  7.9)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 5.18/7
  Wu EM   8-ov + 6 corr EM-3b (unconst)       : Vud=0.97262(128.5)  gp=+1.41(2.08)  gn=+0.91(1.20)  chi2= 0.94/5
  Wu EM   8-ov + 6 corr EM-3b (prior=1 2D)    : Vud=0.97343( 59.2)  gp=+0.20(0.88)  gn=+0.26(0.72)  chi2= 1.46/7
  Wu EM   8-ov + 6 corr Ad-3b (unconst)       : Vud=0.97185(128.3)  gp=+3.02(2.08)  gn=+1.56(1.21)  chi2= 2.62/5
  Wu EM   8-ov + 6 corr Ad-3b (prior=1 2D)    : Vud=0.97345( 59.2)  gp=+0.47(0.88)  gn=+0.37(0.72)  chi2= 4.63/7
  Wu EM   7-ov (no 10C) UNCORR (unconst 2C)   : Vud=0.97341( 93.2)  gp=+0.21(1.29)  gn=+0.08(1.10)  chi2= 4.51/4
  Wu EM   7-ov (no 10C) UNCORR (prior=1 2D)   : Vud=0.97349( 57.2)  gp=+0.08(0.78)  gn=+0.02(0.73)  chi2= 4.52/6
  Wu EM   7-ov (no 10C) UNCORR (g=0 0C)       : Vud=0.97353(  8.0)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 4.53/6
  Wu EM   7-ov (no 10C) + 6 corr EM-3b (2C)   : Vud=0.97328(158.2)  gp=+1.00(2.15)  gn=+0.08(1.67)  chi2= 0.43/4
  Wu EM   7-ov (no 10C) + 6 corr EM-3b (2D)   : Vud=0.97366( 64.5)  gp=+0.21(0.88)  gn=-0.09(0.82)  chi2= 0.64/6
  Wu EM   7-ov (no 10C) + 6 corr Ad-3b (2C)   : Vud=0.97252(157.9)  gp=+2.61(2.15)  gn=+0.72(1.67)  chi2= 2.09/4
  Wu EM   7-ov (no 10C) + 6 corr Ad-3b (2D)   : Vud=0.97374( 64.5)  gp=+0.49(0.88)  gn=-0.07(0.82)  chi2= 3.32/6
  Wu EM   7-ov (no 10C) + 6 corr EM-3b (0C)   : Vud=0.97368( 12.8)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 0.72/6
  Wu GO  11-nuc UNCORR (unconst 2A)           : Vud=0.97350( 92.0)  gp=-1.00(1.43)  gn=+0.55(1.06)  chi2= 7.65/8
  Wu GO  11-nuc UNCORR (prior=1 2D)           : Vud=0.97340( 53.0)  gp=-0.41(0.81)  gn=+0.39(0.70)  chi2= 8.28/10
  Wu GO  11-nuc + 6 corr EM-3b (unconst 2A)   : Vud=0.97262(136.6)  gp=+0.72(2.19)  gn=+1.39(1.42)  chi2= 1.16/8
  Wu GO  11-nuc + 6 corr EM-3b (prior=1 2D)   : Vud=0.97337( 57.4)  gp=-0.03(0.88)  gn=+0.48(0.76)  chi2= 1.80/10
  Wu GO   8-ov UNCORR (prior=1 2D)            : Vud=0.97342( 53.3)  gp=-0.44(0.82)  gn=+0.38(0.71)  chi2= 5.98/7
  Wu GO   8-ov + 6 corr EM-3b (prior=1 2D)    : Vud=0.97339( 57.6)  gp=-0.02(0.90)  gn=+0.44(0.77)  chi2= 1.57/7
  Wu GO   7-ov (no 10C) UNCORR (prior=1 2D)   : Vud=0.97356( 56.2)  gp=-0.41(0.82)  gn=+0.13(0.78)  chi2= 5.37/6
  Wu GO   7-ov (no 10C) + 6 corr EM-3b (2D)   : Vud=0.97360( 61.1)  gp=+0.04(0.90)  gn=+0.08(0.85)  chi2= 0.55/6

(d) Apples-to-apples Novario et al. (CCSDT-1) fits on identical 8-ov / 7-ov subsets & 14O bridge:
  Nov EM  8-overlap                  (0C): Vud=0.97378( 18.0)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 4.23/7
  Nov EM  8-overlap                  (2C): Vud=0.97117(172.5)  gp=+3.04(3.03)  gn=+3.05(2.01)  chi2= 1.65/5
  Nov EM  8-overlap                  (2D): Vud=0.97345( 59.9)  gp=+0.19(0.95)  gn=+0.53(0.89)  chi2= 3.85/5
  Nov SAT 8-overlap                  (0C): Vud=0.97382( 18.0)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 5.12/7
  Nov SAT 8-overlap                  (2C): Vud=0.97075(231.2)  gp=+2.93(5.27)  gn=+5.95(3.28)  chi2= 1.82/5
  Nov SAT 8-overlap                  (2D): Vud=0.97364( 49.9)  gp=-0.01(0.98)  gn=+0.51(0.95)  chi2= 4.83/5
  Nov EM  7-overlap (no 10C)         (0C): Vud=0.97386( 18.7)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 1.81/6
  Nov EM  7-overlap (no 10C)         (2C): Vud=0.97230(230.2)  gp=+2.61(3.09)  gn=+1.16(3.23)  chi2= 1.09/4
  Nov EM  7-overlap (no 10C)         (2D): Vud=0.97376( 63.5)  gp=+0.24(0.95)  gn=+0.03(0.95)  chi2= 1.74/4
  Nov SAT 7-overlap (no 10C)         (0C): Vud=0.97392( 18.7)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 1.21/6
  Nov SAT 7-overlap (no 10C)         (2C): Vud=0.97237(288.9)  gp=+2.24(5.31)  gn=+2.31(5.06)  chi2= 0.93/4
  Nov SAT 7-overlap (no 10C)         (2D): Vud=0.97388( 51.5)  gp=+0.06(0.98)  gn=+0.07(0.98)  chi2= 1.21/4
  Nov EM  7-ov + 38mK + 42Sc + 38Ca  (0C): Vud=0.97389( 17.0)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 2.10/9
  Nov EM  7-ov + 38mK + 42Sc + 38Ca  (2D): Vud=0.97374( 62.7)  gp=+0.29(0.94)  gn=+0.08(0.93)  chi2= 2.00/7
  Nov EM  7-ov + 14O                 (0C): Vud=0.97414( 12.8)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 6.00/7
  Nov EM  7-ov + 14O                 (2D): Vud=0.97434( 47.7)  gp=+0.33(0.94)  gn=-0.93(0.65)  chi2= 3.64/5
  Nov SAT 7-ov + 14O                 (0C): Vud=0.97404( 12.8)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 1.95/7
  Nov SAT 7-ov + 14O                 (2D): Vud=0.97411( 41.0)  gp=+0.10(0.98)  gn=-0.35(0.79)  chi2= 1.74/5
  Nov EM  Full 11 (Novario baseline) (0C): Vud=0.97413( 12.2)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 6.26/10
  Nov EM  Full 11 (Novario baseline) (2D): Vud=0.97431( 47.2)  gp=+0.37(0.94)  gn=-0.88(0.62)  chi2= 3.91/8
  Nov SAT Full 11 (Novario baseline) (0C): Vud=0.97404( 12.2)  gp=+0.00(0.00)  gn=+0.00(0.00)  chi2= 2.25/10
  Nov SAT Full 11 (Novario baseline) (2D): Vud=0.97409( 40.9)  gp=+0.12(0.98)  gn=-0.30(0.78)  chi2= 2.08/8

(e) Side-by-side Wu/Novario control audit (uncorrected vs corrected, sigma=1 prior vs unconstrained):
  [8-ov, sigma=1 prior (2D)]
    Wu EM UNCORR (control)  : 0.97334(53.1)  chi2=5.03 | diff vs Nov EM = -0.00011, vs Nov SAT = -0.00029
    Wu EM +6corr (EM-3b)    : 0.97343(59.2)  chi2=1.46 | diff vs Nov EM = -0.00002, vs Nov SAT = -0.00021 (shift from control = +0.00009)
    Wu EM +6corr (Ad-3b)    : 0.97345(59.2)  chi2=4.63 | diff vs Nov EM = +0.00000, vs Nov SAT = -0.00018 (shift from control = +0.00011)
    Novario EM  (2D)        : 0.97345(59.9)  chi2=3.85
    Novario SAT (2D)        : 0.97364(49.9)  chi2=4.83
  [8-ov, UNCONSTRAINED (2A/2C)]
    Wu EM UNCORR (control)  : 0.97314( 82.0) chi2=4.89 | diff vs Nov EM = +0.00197, vs Nov SAT = +0.00239
    Wu EM +6corr (EM-3b)    : 0.97262(128.5) chi2=0.94 | diff vs Nov EM = +0.00145, vs Nov SAT = +0.00187
    Wu EM +6corr (Ad-3b)    : 0.97185(128.3) chi2=2.62 | diff vs Nov EM = +0.00068, vs Nov SAT = +0.00110
    Novario EM  (2C)        : 0.97117(172.5) chi2=1.65
    Novario SAT (2C)        : 0.97075(231.2) chi2=1.82
  [7-ov (no 10C), sigma=1 prior (2D)]
    Wu EM UNCORR (control)  : 0.97349(57.2)  chi2=4.52 | diff vs Nov EM = -0.00026, vs Nov SAT = -0.00039
    Wu EM +6corr (EM-3b)    : 0.97366(64.5)  chi2=0.64 | diff vs Nov EM = -0.00010, vs Nov SAT = -0.00022 (shift from control = +0.00017)
    Wu EM +6corr (Ad-3b)    : 0.97374(64.5)  chi2=3.32 | diff vs Nov EM = -0.00001, vs Nov SAT = -0.00014 (shift from control = +0.00025)
    Novario EM  (2D)        : 0.97376(63.5)  chi2=1.74
    Novario SAT (2D)        : 0.97388(51.5)  chi2=1.21
  [7-ov (no 10C), UNCONSTRAINED (2C)]
    Wu EM UNCORR (control)  : 0.97341( 93.2) chi2=4.51 | diff vs Nov EM = +0.00111, vs Nov SAT = +0.00104
    Wu EM +6corr (EM-3b)    : 0.97328(158.2) chi2=0.43 | diff vs Nov EM = +0.00098, vs Nov SAT = +0.00091
    Wu EM +6corr (Ad-3b)    : 0.97252(157.9) chi2=2.09 | diff vs Nov EM = +0.00022, vs Nov SAT = +0.00015
    Novario EM  (2C)        : 0.97230(230.2) chi2=1.09
    Novario SAT (2C)        : 0.97237(288.9) chi2=0.93
  Wu GO 2D diffs vs Nov EM: 8-ov UNCORR=-0.00004 -> +6corr=-0.00006 | 7-ov UNCORR=-0.00020 -> +6corr=-0.00016
  14O-only leverage on 7-ov (2D): EM = +5.80x10^-4, SAT = +2.28x10^-4 (avg = +4.04x10^-4)

(f) Term-by-term NME comparison: VS-IMSRG (Wu, 1/gV fixed) vs CCSDT-1 (Novario) [both 1.8/2.0 EM, 10^-3]:
Nucl  |   GT+T+LS (Wu / CC / CC-Wu) |   dE (Wu / CC_ad / diff) |   dp (Wu / CC / diff) |   dn (Wu / CC / diff)
10C   |  -3.359 /  -2.801 /  +0.558 | +1.023 / +1.018 / -0.005 | +0.893 / +0.833 / -0.060 | +0.302 / +0.457 / +0.155
26mAl |  +0.577 /  +0.612 /  +0.035 | +6.077 / +6.158 / +0.082 | +0.666 / +0.690 / +0.024 | +1.330 / +1.076 / -0.254
26Si  |  -2.780 /  -2.380 /  +0.400 | +7.581 / +7.564 / -0.017 | +1.279 / +1.056 / -0.224 | +0.647 / +0.680 / +0.033
34Cl  |  +0.135 /  -0.492 /  -0.627 | +11.458 / +11.495 / +0.037 | +0.571 / +0.721 / +0.149 | +1.178 / +1.025 / -0.153
34Ar  |  -2.502 /  -2.223 /  +0.278 | +13.500 / +13.685 / +0.184 | +1.125 / +1.015 / -0.110 | +0.552 / +0.720 / +0.168
46V   |  +0.045 /  -0.423 /  -0.468 | +21.612 / +22.631 / +1.018 | +0.963 / +0.964 / +0.001 | +1.469 / +1.187 / -0.282
50Mn  |  +0.024 /  -0.464 /  -0.488 | +25.817 / +27.019 / +1.202 | +0.913 / +1.025 / +0.112 | +1.461 / +1.238 / -0.223
54Co  |  +0.020 /  -0.485 /  -0.505 | +30.447 / +31.281 / +0.834 | +0.846 / +1.065 / +0.220 | +1.422 / +1.289 / -0.134

================================================================================
4. END-2026 FREE NEUTRON |Vud| & PRIOR-FREE JOINT SUPERALLOWED (2C) + NEUTRON FIT
================================================================================

(a) End-2026 Free Neutron |Vud^n| (CHPV26 Eq. 41 O(a^2) QED + MGJ26 NLL_s g_V):
  [g_V = disp]:
    PDG26 UCN avg + PDG26 lam avg   : 0.97439( 86) [tau: 22, lam: 82, gV:12, QED:0]
    PDG26 all(UCN+beam) + PDG26 lam : 0.97423( 90) [tau: 33, lam: 82, gV:12, QED:0]
    UCNtau25 + PERKEO-III (best)    : 0.97396( 41) [tau: 16, lam: 35, gV:12, QED:0]
    PDG26 UCN avg + PERKEO-III      : 0.97369( 43) [tau: 22, lam: 35, gV:12, QED:0]
    UCNtau25 + aSPECT (Beck 20)     : 0.97950(180) [tau: 16, lam:179, gV:12, QED:0]
    UCNtau25 + aCORN (Wietfeldt 24) : 0.97727(389) [tau: 16, lam:389, gV:12, QED:0]
    Beam (Yue 13) + PERKEO-III      : 0.96852(126) [tau:120, lam: 35, gV:12, QED:0]
  [g_V = lat]:
    PDG26 UCN avg + PDG26 lam avg   : 0.97447( 86) [tau: 22, lam: 82, gV: 8, QED:0]
    PDG26 all(UCN+beam) + PDG26 lam : 0.97430( 89) [tau: 33, lam: 82, gV: 8, QED:0]
    UCNtau25 + PERKEO-III (best)    : 0.97403( 40) [tau: 16, lam: 35, gV: 8, QED:0]
    PDG26 UCN avg + PERKEO-III      : 0.97376( 43) [tau: 22, lam: 35, gV: 8, QED:0]
    UCNtau25 + aSPECT (Beck 20)     : 0.97957(180) [tau: 16, lam:179, gV: 8, QED:0]
    UCNtau25 + aCORN (Wietfeldt 24) : 0.97734(389) [tau: 16, lam:389, gV: 8, QED:0]
    Beam (Yue 13) + PERKEO-III      : 0.96859(125) [tau:120, lam: 35, gV: 8, QED:0]

(b) Joint Correlated Fit: Unconstrained Superallowed EFT (2C, ZERO LEC prior) + Free Neutron:
  [disp g_V | UCNtau25+PERKEO-III] (Neutron-only = 0.97396(41); neutron Fisher weight on Vud: EM=91.1%, SAT=95.0%, avg=93.1%):
    EM  HT20 : Vud=0.97393(37)st(12)gV(1)mu( 2)CC( 3)U => TOT=39e-5 [c2/9=0.23]
               gp=+1.67(1.05)st(0.0002)gV(0.47)CC(0.19)U => TOT=1.16 | gn=-1.29(0.89) [gV:0.0005]
    SAT HT20 : Vud=0.97394(38)st(12)gV(1)mu( 4)CC( 2)U => TOT=40e-5 [c2/9=0.19]
               gp=+0.94(1.49)st(0.0003)gV(0.94)CC(0.12)U => TOT=1.77 | gn=-0.71(1.49) [gV:0.0007]
    EM  XSN25: Vud=0.97401(38)st(12)gV(1)mu( 1)CC( 2)U => TOT=40e-5 [c2/9=0.16]
               gp=+1.67(1.45)st(0.0002)gV(0.13)CC(0.21)U => TOT=1.47 | gn=-1.98(1.22) [gV:0.0004]
    EM/SAT avg (HT20): Vud = 0.97393(40)  (chi spread = 0.4e-5)
  [disp g_V | PDG26 UCN+lam avg] (Neutron-only = 0.97439(86); neutron Fisher weight on Vud: EM=68.2%, SAT=79.7%, avg=73.9%):
    EM  HT20 : Vud=0.97415(71)st(12)gV(3)mu(15)CC(11)U => TOT=74e-5 [c2/9=0.25]
               gp=+1.19(1.65)st(0.0001)gV(0.76)CC(0.35)U => TOT=1.85 | gn=-1.39(0.96) [gV:0.0004]
    SAT HT20 : Vud=0.97422(76)st(12)gV(3)mu(21)CC(10)U => TOT=81e-5 [c2/9=0.21]
               gp=+0.15(2.34)st(0.0000)gV(1.44)CC(0.33)U => TOT=2.77 | gn=-0.85(1.59) [gV:0.0007]
    EM  XSN25: Vud=0.97450(75)st(12)gV(2)mu( 0)CC( 7)U => TOT=76e-5 [c2/9=0.14]
               gp=+0.71(1.94)st(0.0000)gV(0.22)CC(0.31)U => TOT=1.98 | gn=-2.21(1.29) [gV:0.0003]
    EM/SAT avg (HT20): Vud = 0.97419(77)  (chi spread = 3.6e-5)
  [lat g_V | UCNtau25+PERKEO-III] (Neutron-only = 0.97403(40); neutron Fisher weight on Vud: EM=91.1%, SAT=95.0%, avg=93.1%):
    EM  HT20 : Vud=0.97400(37)st( 8)gV(1)mu( 2)CC( 3)U => TOT=38e-5 [c2/9=0.23]
               gp=+1.67(1.05)st(0.0002)gV(0.47)CC(0.19)U => TOT=1.16 | gn=-1.29(0.89) [gV:0.0003]
    SAT HT20 : Vud=0.97401(38)st( 8)gV(1)mu( 4)CC( 2)U => TOT=39e-5 [c2/9=0.19]
               gp=+0.94(1.49)st(0.0002)gV(0.94)CC(0.12)U => TOT=1.77 | gn=-0.71(1.49) [gV:0.0005]
    EM  XSN25: Vud=0.97408(38)st( 8)gV(1)mu( 1)CC( 2)U => TOT=39e-5 [c2/9=0.16]
               gp=+1.68(1.45)st(0.0001)gV(0.13)CC(0.21)U => TOT=1.47 | gn=-1.98(1.22) [gV:0.0003]
    EM/SAT avg (HT20): Vud = 0.97400(39)  (chi spread = 0.4e-5)
  [lat g_V | PDG26 UCN+lam avg] (Neutron-only = 0.97447(86); neutron Fisher weight on Vud: EM=68.2%, SAT=79.7%, avg=73.9%):
    EM  HT20 : Vud=0.97422(71)st( 8)gV(3)mu(15)CC(11)U => TOT=73e-5 [c2/9=0.25]
               gp=+1.19(1.65)st(0.0001)gV(0.76)CC(0.35)U => TOT=1.85 | gn=-1.39(0.96) [gV:0.0003]
    SAT HT20 : Vud=0.97430(76)st( 8)gV(3)mu(21)CC(10)U => TOT=80e-5 [c2/9=0.21]
               gp=+0.16(2.34)st(0.0000)gV(1.44)CC(0.33)U => TOT=2.77 | gn=-0.85(1.59) [gV:0.0004]
    EM  XSN25: Vud=0.97457(75)st( 8)gV(2)mu( 0)CC( 7)U => TOT=76e-5 [c2/9=0.14]
               gp=+0.71(1.94)st(0.0000)gV(0.22)CC(0.31)U => TOT=1.98 | gn=-2.21(1.29) [gV:0.0002]
    EM/SAT avg (HT20): Vud = 0.97426(77)  (chi spread = 3.6e-5)

================================================================================
5. SCHUR-COMPLEMENT ORTHOGONAL DECOMPOSITION & LEFT/SMEFT MODEL SELECTION
================================================================================

(a) Exact Schur-complement decomposition chi2_SM = chi2_meson(rho_lat) + chi2_beta-K:
  [FLAG 2024 lat-IB (Nf=2+1+1)]
    rho=-0.50: Vud_m=0.97446( 6) | chi2_m= 7.25(2.69s, p=0.0071) | chi2_bK: PDG=5.86 Nov57=0.86 Nov56=0.29 EFTd=0.34 EFTl=0.19 Jntd=1.73 Jntl=1.36 nPDG=0.01
    rho=+0.00: Vud_m=0.97445( 8) | chi2_m= 9.27(3.04s, p=0.0023) | chi2_bK: PDG=5.59 Nov57=0.82 Nov56=0.26 EFTd=0.31 EFTl=0.17 Jntd=1.63 Jntl=1.27 nPDG=0.00
    rho=+0.25: Vud_m=0.97444( 8) | chi2_m=10.76(3.28s, p=0.0010) | chi2_bK: PDG=5.42 Nov57=0.79 Nov56=0.24 EFTd=0.29 EFTl=0.15 Jntd=1.57 Jntl=1.21 nPDG=0.00
    rho=+0.50: Vud_m=0.97442( 9) | chi2_m=12.84(3.58s, p=0.0003) | chi2_bK: PDG=5.20 Nov57=0.75 Nov56=0.21 EFTd=0.26 EFTl=0.13 Jntd=1.48 Jntl=1.14 nPDG=0.00
    rho=+0.75: Vud_m=0.97441( 9) | chi2_m=15.91(3.99s, p=0.0001) | chi2_bK: PDG=4.90 Nov57=0.70 Nov56=0.18 EFTd=0.22 EFTl=0.10 Jntd=1.36 Jntl=1.03 nPDG=0.00
  [FLAG 2024 ChPT-IB (Nf=2+1+1)]
    rho=-0.50: Vud_m=0.97447( 7) | chi2_m= 6.03(2.46s, p=0.0140) | chi2_bK: PDG=6.00 Nov57=0.90 Nov56=0.32 EFTd=0.37 EFTl=0.22 Jntd=1.81 Jntl=1.43 nPDG=0.01
    rho=+0.00: Vud_m=0.97446( 8) | chi2_m= 7.51(2.74s, p=0.0061) | chi2_bK: PDG=5.76 Nov57=0.87 Nov56=0.29 EFTd=0.34 EFTl=0.20 Jntd=1.73 Jntl=1.36 nPDG=0.01
    rho=+0.25: Vud_m=0.97446( 9) | chi2_m= 8.56(2.92s, p=0.0034) | chi2_bK: PDG=5.62 Nov57=0.84 Nov56=0.28 EFTd=0.33 EFTl=0.19 Jntd=1.67 Jntl=1.31 nPDG=0.01
    rho=+0.50: Vud_m=0.97445( 9) | chi2_m= 9.94(3.15s, p=0.0016) | chi2_bK: PDG=5.45 Nov57=0.81 Nov56=0.26 EFTd=0.31 EFTl=0.17 Jntd=1.61 Jntl=1.25 nPDG=0.00
    rho=+0.75: Vud_m=0.97444(10) | chi2_m=11.86(3.44s, p=0.0006) | chi2_bK: PDG=5.23 Nov57=0.77 Nov56=0.23 EFTd=0.28 EFTl=0.15 Jntd=1.52 Jntl=1.17 nPDG=0.00
  [PDG 2026 Sec. 67 (Nf=2+1+1)]
    rho=-0.50: Vud_m=0.97451( 7) | chi2_m= 5.15(2.27s, p=0.0233) | chi2_bK: PDG=6.60 Nov57=1.02 Nov56=0.41 EFTd=0.47 EFTl=0.30 Jntd=2.07 Jntl=1.67 nPDG=0.02
    rho=+0.00: Vud_m=0.97450( 8) | chi2_m= 6.70(2.59s, p=0.0097) | chi2_bK: PDG=6.39 Nov57=1.00 Nov56=0.39 EFTd=0.45 EFTl=0.28 Jntd=2.01 Jntl=1.61 nPDG=0.02
    rho=+0.25: Vud_m=0.97450( 9) | chi2_m= 7.88(2.81s, p=0.0050) | chi2_bK: PDG=6.26 Nov57=0.98 Nov56=0.38 EFTd=0.44 EFTl=0.27 Jntd=1.96 Jntl=1.57 nPDG=0.01
    rho=+0.50: Vud_m=0.97449( 9) | chi2_m= 9.57(3.09s, p=0.0020) | chi2_bK: PDG=6.11 Nov57=0.96 Nov56=0.36 EFTd=0.42 EFTl=0.26 Jntd=1.91 Jntl=1.52 nPDG=0.01
    rho=+0.75: Vud_m=0.97448(10) | chi2_m=12.19(3.49s, p=0.0005) | chi2_bK: PDG=5.91 Nov57=0.92 Nov56=0.34 EFTd=0.39 EFTl=0.24 Jntd=1.83 Jntl=1.45 nPDG=0.01
  [FLAG 2024 (Nf=2+1)]
    rho=-0.50: Vud_m=0.97441( 9) | chi2_m= 2.45(1.57s, p=0.1172) | chi2_bK: PDG=4.86 Nov57=0.69 Nov56=0.18 EFTd=0.22 EFTl=0.10 Jntd=1.35 Jntl=1.02 nPDG=0.00
    rho=+0.00: Vud_m=0.97440(12) | chi2_m= 3.35(1.83s, p=0.0672) | chi2_bK: PDG=4.59 Nov57=0.67 Nov56=0.16 EFTd=0.20 EFTl=0.09 Jntd=1.28 Jntl=0.97 nPDG=0.00
    rho=+0.25: Vud_m=0.97440(13) | chi2_m= 4.10(2.02s, p=0.0429) | chi2_bK: PDG=4.44 Nov57=0.65 Nov56=0.16 EFTd=0.19 EFTl=0.09 Jntd=1.24 Jntl=0.93 nPDG=0.00
    rho=+0.50: Vud_m=0.97439(14) | chi2_m= 5.28(2.30s, p=0.0216) | chi2_bK: PDG=4.26 Nov57=0.63 Nov56=0.14 EFTd=0.18 EFTl=0.08 Jntd=1.19 Jntl=0.88 nPDG=0.00
    rho=+0.75: Vud_m=0.97438(15) | chi2_m= 7.42(2.72s, p=0.0065) | chi2_bK: PDG=4.03 Nov57=0.60 Nov56=0.12 EFTd=0.16 EFTl=0.07 Jntd=1.11 Jntl=0.82 nPDG=0.00
  [Sensitivity: pure FLAG24 Eq. (65) 0.21654(41) + lat-IB]: chi2_m(rho=0)=8.54 (2.92s; rho in [-0.5,+0.5]: 2.61-3.38s)
  Schur checks across all sets/rho: max |c2m+c2bK-c2SM|=0.00e+00, max linearized Gaussian Schur residual=7.70e-13, max nonlinear curvature drift=1.56e-03

(b) Unitarity invariants Delta_CKM^(1,2,3) & exact 2-param (eR_d, eR_s, DeR) extraction (rho_lat=0):
    Benchmark Cirigliano et al. (2208.11707 Eq. 11): eR = -6.9(2.7)e-4, DeR = -39(16)e-4 => eR_s = eR + DeR = -45.9e-4

  [FLAG 2024 lat-IB (Nf=2+1+1)]:
    Pure-meson Delta_CKM^(3) (rho=-0.50): -18.147(6.684)x10^-3 (2.72 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.00): -18.147(5.913)x10^-3 (3.07 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.25): -18.147(5.487)x10^-3 (3.31 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.50): -18.147(5.026)x10^-3 (3.61 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.75): -18.147(4.517)x10^-3 (4.02 sigma)
  Scenario                          |         Vud |   D_CKM^(1)[1e-3] |   D_CKM^(2)[1e-3] |  eR_d[1e-4] |   eR_s[1e-4] |    DeR[1e-4]
  PDG 2026 Sec. 67 (HT20)           | 0.97367(32) | -2.09(0.67) [3.1s] | -1.23(0.69) [1.8s] |  -8.3(3.3) | -50.7(15.4) | -42.4(15.2)
  Novario26 Eq. (57) (conserv.)     | 0.97390(60) | -1.64(1.19) [1.4s] | -0.76(1.25) [0.6s] |  -6.0(6.1) | -49.5(15.6) | -43.5(15.4)
  Novario26 Eq. (56) (2D pub.)      | 0.97420(48) | -1.05(0.96) [1.1s] | -0.14(1.00) [0.1s] |  -3.0(4.9) | -48.1(15.5) | -45.0(15.3)
  EFT 2D+Crosas26+HT20 [disp]       | 0.97418(48) | -1.10(0.96) [1.1s] | -0.18(1.00) [0.2s] |  -3.2(4.9) | -48.2(15.5) | -44.9(15.3)
  EFT 2D+Crosas26+HT20 [lat]        | 0.97425(47) | -0.96(0.95) [1.0s] | -0.04(0.99) [0.0s] |  -2.5(4.8) | -47.8(15.4) | -45.3(15.3)
  Neutron-only best n [disp]        | 0.97396(41) | -1.53(0.83) [1.8s] | -0.64(0.86) [0.7s] |  -5.5(4.1) | -49.3(15.4) | -43.8(15.2)
  Joint 2C+best n [disp, 0prior]    | 0.97393(40) | -1.58(0.81) [2.0s] | -0.69(0.84) [0.8s] |  -5.7(4.0) | -49.4(15.4) | -43.7(15.2)
  Joint 2C+best n [lat, 0prior]     | 0.97400(39) | -1.44(0.79) [1.8s] | -0.54(0.82) [0.7s] |  -5.0(3.9) | -49.0(15.4) | -44.0(15.2)
  Joint 2C+PDG26 n [disp, 0prior]   | 0.97419(77) | -1.08(1.52) [0.7s] | -0.16(1.60) [0.1s] |  -3.1(7.8) | -48.1(15.7) | -45.0(15.6)
  Neutron PDG26 UCN+lam [disp]      | 0.97439(86) | -0.68(1.70) [0.4s] | +0.26(1.78) [0.1s] |  -1.1(8.7) | -47.1(15.8) | -46.0(15.7)

  [FLAG 2024 (Nf=2+1)]:
    Pure-meson Delta_CKM^(3) (rho=-0.50): -16.510(10.454)x10^-3 (1.58 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.00): -16.510(8.947)x10^-3 (1.85 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.25): -16.510(8.089)x10^-3 (2.04 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.50): -16.510(7.129)x10^-3 (2.32 sigma)
    Pure-meson Delta_CKM^(3) (rho=+0.75): -16.510(6.017)x10^-3 (2.74 sigma)
  Scenario                          |         Vud |   D_CKM^(1)[1e-3] |   D_CKM^(2)[1e-3] |  eR_d[1e-4] |   eR_s[1e-4] |    DeR[1e-4]
  PDG 2026 Sec. 67 (HT20)           | 0.97367(32) | -1.88(0.71) [2.7s] | -1.09(0.73) [1.5s] |  -7.5(3.4) | -46.1(23.1) | -38.6(23.0)
  Novario26 Eq. (57) (conserv.)     | 0.97390(60) | -1.43(1.22) [1.2s] | -0.62(1.27) [0.5s] |  -5.2(6.1) | -44.9(23.2) | -39.7(23.1)
  Novario26 Eq. (56) (2D pub.)      | 0.97420(48) | -0.85(0.99) [0.9s] | -0.01(1.04) [0.0s] |  -2.2(4.9) | -43.4(23.1) | -41.3(23.0)
  EFT 2D+Crosas26+HT20 [disp]       | 0.97418(48) | -0.89(0.99) [0.9s] | -0.05(1.04) [0.0s] |  -2.4(4.9) | -43.5(23.1) | -41.1(23.0)
  EFT 2D+Crosas26+HT20 [lat]        | 0.97425(47) | -0.75(0.98) [0.8s] | +0.10(1.02) [0.1s] |  -1.7(4.9) | -43.2(23.1) | -41.5(23.0)
  Neutron-only best n [disp]        | 0.97396(41) | -1.32(0.86) [1.5s] | -0.51(0.90) [0.6s] |  -4.6(4.2) | -44.6(23.1) | -40.0(23.0)
  Joint 2C+best n [disp, 0prior]    | 0.97393(40) | -1.37(0.84) [1.6s] | -0.56(0.88) [0.6s] |  -4.9(4.1) | -44.8(23.1) | -39.9(23.0)
  Joint 2C+best n [lat, 0prior]     | 0.97400(39) | -1.23(0.82) [1.5s] | -0.41(0.86) [0.5s] |  -4.1(4.0) | -44.4(23.1) | -40.3(23.0)
  Joint 2C+PDG26 n [disp, 0prior]   | 0.97419(77) | -0.87(1.54) [0.6s] | -0.03(1.62) [0.0s] |  -2.3(7.8) | -43.5(23.3) | -41.2(23.3)
  Neutron PDG26 UCN+lam [disp]      | 0.97439(86) | -0.47(1.71) [0.3s] | +0.39(1.80) [0.2s] |  -0.2(8.7) | -42.5(23.4) | -42.2(23.3)

(c) 1-Parameter LEFT/SMEFT Model Selection (BOTH FLAG24 Nf=2+1+1 lat-IB AND FLAG24 Nf=2+1):

  === [FLAG 2024 lat-IB (Nf=2+1+1)] ===
  [rho_lat = +0.00]:
    PDG26 HT20             | SM: chi2=14.86 (p=0.0006)
      Univ_eL/eR   : chi2= 7.66, dchi2= 7.20, dAIC= -5.20, param=-0.882(0.329)x10^-3 (2.68s)
      Strange_eRs  : chi2= 6.34, dchi2= 8.51, dAIC= -6.51, param=-4.492(1.541)x10^-3 (2.92s)
      Pseudo_DeP   : chi2= 9.78, dchi2= 5.08, dAIC= -3.08, param=-6.867(3.060)x10^-3 (2.24s)
    Novario26 conserv.     | SM: chi2=10.09 (p=0.0065)
      Univ_eL/eR   : chi2= 7.86, dchi2= 2.22, dAIC= -0.22, param=-0.889(0.596)x10^-3 (1.49s)
      Strange_eRs  : chi2= 0.98, dchi2= 9.10, dAIC= -7.10, param=-4.653(1.544)x10^-3 (3.01s)
      Pseudo_DeP   : chi2= 1.89, dchi2= 8.20, dAIC= -6.20, param=-8.996(3.158)x10^-3 (2.85s)
    EFT2D+Crosas [disp]    | SM: chi2= 9.57 (p=0.0083)
      Univ_eL/eR   : chi2= 8.50, dchi2= 1.07, dAIC= +0.93, param=-0.499(0.481)x10^-3 (1.04s)
      Strange_eRs  : chi2= 0.44, dchi2= 9.14, dAIC= -7.14, param=-4.660(1.543)x10^-3 (3.02s)
      Pseudo_DeP   : chi2= 1.30, dchi2= 8.28, dAIC= -6.28, param=-8.977(3.137)x10^-3 (2.86s)
    Joint 2C+bestn [disp]  | SM: chi2=10.90 (p=0.0043)
      Univ_eL/eR   : chi2= 8.10, dchi2= 2.80, dAIC= -0.80, param=-0.672(0.401)x10^-3 (1.67s)
      Strange_eRs  : chi2= 1.98, dchi2= 8.92, dAIC= -6.92, param=-4.604(1.543)x10^-3 (2.98s)
      Pseudo_DeP   : chi2= 3.82, dchi2= 7.09, dAIC= -5.09, param=-8.231(3.107)x10^-3 (2.65s)
    Joint 2C+bestn [lat]   | SM: chi2=10.54 (p=0.0051)
      Univ_eL/eR   : chi2= 8.24, dchi2= 2.30, dAIC= -0.30, param=-0.594(0.392)x10^-3 (1.52s)
      Strange_eRs  : chi2= 1.58, dchi2= 8.95, dAIC= -6.95, param=-4.611(1.542)x10^-3 (2.99s)
      Pseudo_DeP   : chi2= 3.32, dchi2= 7.22, dAIC= -5.22, param=-8.297(3.103)x10^-3 (2.67s)
    Neutron PDG26 [disp]   | SM: chi2= 9.27 (p=0.0097)
      Univ_eL/eR   : chi2= 8.45, dchi2= 0.82, dAIC= +1.18, param=-0.758(0.836)x10^-3 (0.91s)
      Strange_eRs  : chi2= 0.01, dchi2= 9.26, dAIC= -7.26, param=-4.693(1.544)x10^-3 (3.04s)
      Pseudo_DeP   : chi2= 0.16, dchi2= 9.11, dAIC= -7.11, param=-9.548(3.181)x10^-3 (3.00s)
  [rho_lat = +0.50]:
    PDG26 HT20             | SM: chi2=18.04 (p=0.0001)
      Univ_eL/eR   : chi2=10.61, dchi2= 7.43, dAIC= -5.43, param=-0.902(0.331)x10^-3 (2.73s)
      Strange_eRs  : chi2= 6.25, dchi2=11.79, dAIC= -9.79, param=-4.488(1.309)x10^-3 (3.43s)
      Pseudo_DeP   : chi2= 9.78, dchi2= 8.26, dAIC= -6.26, param=-7.493(2.619)x10^-3 (2.86s)
    Novario26 conserv.     | SM: chi2=13.59 (p=0.0011)
      Univ_eL/eR   : chi2=10.78, dchi2= 2.81, dAIC= -0.81, param=-0.997(0.594)x10^-3 (1.68s)
      Strange_eRs  : chi2= 0.98, dchi2=12.61, dAIC=-10.61, param=-4.652(1.312)x10^-3 (3.55s)
      Pseudo_DeP   : chi2= 1.89, dchi2=11.70, dAIC= -9.70, param=-9.149(2.690)x10^-3 (3.40s)
    EFT2D+Crosas [disp]    | SM: chi2=13.10 (p=0.0014)
      Univ_eL/eR   : chi2=11.72, dchi2= 1.38, dAIC= +0.62, param=-0.566(0.482)x10^-3 (1.17s)
      Strange_eRs  : chi2= 0.43, dchi2=12.66, dAIC=-10.66, param=-4.659(1.311)x10^-3 (3.55s)
      Pseudo_DeP   : chi2= 1.30, dchi2=11.80, dAIC= -9.80, param=-9.135(2.674)x10^-3 (3.42s)
    Joint 2C+bestn [disp]  | SM: chi2=14.32 (p=0.0008)
      Univ_eL/eR   : chi2=11.20, dchi2= 3.13, dAIC= -1.13, param=-0.712(0.403)x10^-3 (1.77s)
      Strange_eRs  : chi2= 1.96, dchi2=12.37, dAIC=-10.37, param=-4.601(1.310)x10^-3 (3.51s)
      Pseudo_DeP   : chi2= 3.82, dchi2=10.51, dAIC= -8.51, param=-8.554(2.653)x10^-3 (3.22s)
    Joint 2C+bestn [lat]   | SM: chi2=13.98 (p=0.0009)
      Univ_eL/eR   : chi2=11.40, dchi2= 2.58, dAIC= -0.58, param=-0.632(0.393)x10^-3 (1.61s)
      Strange_eRs  : chi2= 1.57, dchi2=12.41, dAIC=-10.41, param=-4.609(1.310)x10^-3 (3.52s)
      Pseudo_DeP   : chi2= 3.32, dchi2=10.66, dAIC= -8.66, param=-8.605(2.650)x10^-3 (3.25s)
    Neutron PDG26 [disp]   | SM: chi2=12.84 (p=0.0016)
      Univ_eL/eR   : chi2=11.41, dchi2= 1.43, dAIC= +0.57, param=-0.987(0.827)x10^-3 (1.19s)
      Strange_eRs  : chi2= 0.01, dchi2=12.83, dAIC=-10.83, param=-4.693(1.312)x10^-3 (3.58s)
      Pseudo_DeP   : chi2= 0.16, dchi2=12.68, dAIC=-10.68, param=-9.579(2.706)x10^-3 (3.54s)

  === [FLAG 2024 (Nf=2+1)] ===
  [rho_lat = +0.00]:
    PDG26 HT20             | SM: chi2= 7.94 (p=0.0189)
      Univ_eL/eR   : chi2= 2.77, dchi2= 5.17, dAIC= -3.17, param=-0.774(0.341)x10^-3 (2.27s)
      Strange_eRs  : chi2= 4.76, dchi2= 3.18, dAIC= -1.18, param=-4.149(2.329)x10^-3 (1.78s)
      Pseudo_DeP   : chi2= 7.02, dchi2= 0.92, dAIC= +1.08, param=-4.291(4.495)x10^-3 (0.95s)
    Novario26 conserv.     | SM: chi2= 4.02 (p=0.1340)
      Univ_eL/eR   : chi2= 2.91, dchi2= 1.11, dAIC= +0.89, param=-0.641(0.607)x10^-3 (1.06s)
      Strange_eRs  : chi2= 0.71, dchi2= 3.31, dAIC= -1.31, param=-4.244(2.332)x10^-3 (1.82s)
      Pseudo_DeP   : chi2= 1.38, dchi2= 2.64, dAIC= -0.64, param=-7.637(4.723)x10^-3 (1.62s)
    EFT2D+Crosas [disp]    | SM: chi2= 3.55 (p=0.1692)
      Univ_eL/eR   : chi2= 3.14, dchi2= 0.42, dAIC= +1.58, param=-0.317(0.491)x10^-3 (0.65s)
      Strange_eRs  : chi2= 0.23, dchi2= 3.32, dAIC= -1.32, param=-4.252(2.333)x10^-3 (1.82s)
      Pseudo_DeP   : chi2= 0.80, dchi2= 2.75, dAIC= -0.75, param=-7.714(4.670)x10^-3 (1.65s)
    Joint 2C+bestn [disp]  | SM: chi2= 4.63 (p=0.0985)
      Univ_eL/eR   : chi2= 2.96, dchi2= 1.68, dAIC= +0.32, param=-0.533(0.412)x10^-3 (1.29s)
      Strange_eRs  : chi2= 1.36, dchi2= 3.27, dAIC= -1.27, param=-4.217(2.331)x10^-3 (1.81s)
      Pseudo_DeP   : chi2= 2.64, dchi2= 1.99, dAIC= +0.01, param=-6.470(4.600)x10^-3 (1.41s)
    Joint 2C+bestn [lat]   | SM: chi2= 4.32 (p=0.1156)
      Univ_eL/eR   : chi2= 3.01, dchi2= 1.30, dAIC= +0.70, param=-0.459(0.402)x10^-3 (1.14s)
      Strange_eRs  : chi2= 1.03, dchi2= 3.28, dAIC= -1.28, param=-4.223(2.331)x10^-3 (1.81s)
      Pseudo_DeP   : chi2= 2.23, dchi2= 2.09, dAIC= -0.09, param=-6.617(4.591)x10^-3 (1.44s)
    Neutron PDG26 [disp]   | SM: chi2= 3.35 (p=0.1873)
      Univ_eL/eR   : chi2= 3.23, dchi2= 0.12, dAIC= +1.88, param=-0.301(0.856)x10^-3 (0.35s)
      Strange_eRs  : chi2= 0.00, dchi2= 3.35, dAIC= -1.35, param=-4.270(2.333)x10^-3 (1.83s)
      Pseudo_DeP   : chi2= 0.07, dchi2= 3.28, dAIC= -1.28, param=-8.612(4.780)x10^-3 (1.80s)
  [rho_lat = +0.50]:
    PDG26 HT20             | SM: chi2= 9.54 (p=0.0085)
      Univ_eL/eR   : chi2= 4.36, dchi2= 5.18, dAIC= -3.18, param=-0.791(0.348)x10^-3 (2.28s)
      Strange_eRs  : chi2= 4.56, dchi2= 4.98, dAIC= -2.98, param=-4.136(1.854)x10^-3 (2.23s)
      Pseudo_DeP   : chi2= 7.02, dchi2= 2.52, dAIC= -0.52, param=-5.792(3.659)x10^-3 (1.58s)
    Novario26 conserv.     | SM: chi2= 5.91 (p=0.0520)
      Univ_eL/eR   : chi2= 4.54, dchi2= 1.37, dAIC= +0.63, param=-0.712(0.609)x10^-3 (1.17s)
      Strange_eRs  : chi2= 0.70, dchi2= 5.21, dAIC= -3.21, param=-4.240(1.858)x10^-3 (2.28s)
      Pseudo_DeP   : chi2= 1.38, dchi2= 4.53, dAIC= -2.53, param=-8.025(3.788)x10^-3 (2.12s)
    EFT2D+Crosas [disp]    | SM: chi2= 5.46 (p=0.0652)
      Univ_eL/eR   : chi2= 4.92, dchi2= 0.54, dAIC= +1.46, param=-0.363(0.495)x10^-3 (0.73s)
      Strange_eRs  : chi2= 0.22, dchi2= 5.24, dAIC= -3.24, param=-4.249(1.858)x10^-3 (2.29s)
      Pseudo_DeP   : chi2= 0.80, dchi2= 4.66, dAIC= -2.66, param=-8.077(3.759)x10^-3 (2.15s)
    Joint 2C+bestn [disp]  | SM: chi2= 6.47 (p=0.0394)
      Univ_eL/eR   : chi2= 4.65, dchi2= 1.82, dAIC= +0.18, param=-0.562(0.417)x10^-3 (1.35s)
      Strange_eRs  : chi2= 1.32, dchi2= 5.15, dAIC= -3.15, param=-4.210(1.857)x10^-3 (2.27s)
      Pseudo_DeP   : chi2= 2.64, dchi2= 3.82, dAIC= -1.82, param=-7.247(3.719)x10^-3 (1.95s)
    Joint 2C+bestn [lat]   | SM: chi2= 6.16 (p=0.0459)
      Univ_eL/eR   : chi2= 4.74, dchi2= 1.42, dAIC= +0.58, param=-0.487(0.408)x10^-3 (1.19s)
      Strange_eRs  : chi2= 1.00, dchi2= 5.16, dAIC= -3.16, param=-4.217(1.857)x10^-3 (2.27s)
      Pseudo_DeP   : chi2= 2.23, dchi2= 3.94, dAIC= -1.94, param=-7.345(3.714)x10^-3 (1.98s)
    Neutron PDG26 [disp]   | SM: chi2= 5.28 (p=0.0713)
      Univ_eL/eR   : chi2= 4.99, dchi2= 0.29, dAIC= +1.71, param=-0.455(0.851)x10^-3 (0.53s)
      Strange_eRs  : chi2= 0.00, dchi2= 5.28, dAIC= -3.28, param=-4.269(1.859)x10^-3 (2.30s)
      Pseudo_DeP   : chi2= 0.07, dchi2= 5.21, dAIC= -3.21, param=-8.676(3.821)x10^-3 (2.27s)

(d) End-2026 |Vus| channels vs Unitarity across Vud benchmarks:
  [Novario26 Eq. (57) conserv. 0.97390(60)] -> |Vus|_unit = 0.22694(257)
    K_l3 (FLAG24 Nf=2+1+1)        : 0.22330( 53) | vs unitarity: -1.38s | vs K_l3(2+1+1): +0.00s
    K_l3 (FLAG24 Nf=2+1)          : 0.22377( 75) | vs unitarity: -1.18s | vs K_l3(2+1+1): +0.50s
    K_l2/pi_l2 (FLAG24 2+1+1 IB)  : 0.22527( 46) | vs unitarity: -0.64s | vs K_l3(2+1+1): +2.80s
    K_l2/pi_l2 (FLAG24 2+1)       : 0.22557( 74) | vs unitarity: -0.51s | vs K_l3(2+1+1): +2.49s
    HFLAV/PDG26 hadronic tau      : 0.22080(140) | vs unitarity: -2.10s | vs K_l3(2+1+1): -1.67s
    BESIII Nature26 Lambda+LQCD   : 0.23390(410) | vs unitarity: +1.44s | vs K_l3(2+1+1): +2.56s
  [Joint 2C+best n [disp]      0.97393(40)] -> |Vus|_unit = 0.22680(170)
    K_l3 (FLAG24 Nf=2+1+1)        : 0.22330( 53) | vs unitarity: -1.97s | vs K_l3(2+1+1): +0.00s
    K_l3 (FLAG24 Nf=2+1)          : 0.22377( 75) | vs unitarity: -1.63s | vs K_l3(2+1+1): +0.50s
    K_l2/pi_l2 (FLAG24 2+1+1 IB)  : 0.22528( 45) | vs unitarity: -0.87s | vs K_l3(2+1+1): +2.85s
    K_l2/pi_l2 (FLAG24 2+1)       : 0.22558( 73) | vs unitarity: -0.66s | vs K_l3(2+1+1): +2.51s
    HFLAV/PDG26 hadronic tau      : 0.22080(140) | vs unitarity: -2.73s | vs K_l3(2+1+1): -1.67s
    BESIII Nature26 Lambda+LQCD   : 0.23390(410) | vs unitarity: +1.60s | vs K_l3(2+1+1): +2.56s
  [EFT 2D+Crosas26 [disp]      0.97418(48)] -> |Vus|_unit = 0.22575(207)
    K_l3 (FLAG24 Nf=2+1+1)        : 0.22330( 53) | vs unitarity: -1.14s | vs K_l3(2+1+1): +0.00s
    K_l3 (FLAG24 Nf=2+1)          : 0.22377( 75) | vs unitarity: -0.90s | vs K_l3(2+1+1): +0.50s
    K_l2/pi_l2 (FLAG24 2+1+1 IB)  : 0.22534( 45) | vs unitarity: -0.19s | vs K_l3(2+1+1): +2.92s
    K_l2/pi_l2 (FLAG24 2+1)       : 0.22563( 73) | vs unitarity: -0.05s | vs K_l3(2+1+1): +2.57s
    HFLAV/PDG26 hadronic tau      : 0.22080(140) | vs unitarity: -1.98s | vs K_l3(2+1+1): -1.67s
    BESIII Nature26 Lambda+LQCD   : 0.23390(410) | vs unitarity: +1.78s | vs K_l3(2+1+1): +2.56s

ALL ASSERTIONS PASSED. Runtime: 8.84 s.
```

## Sources

All primary sources below were opened and verified directly from official PDFs, arXiv LaTeX e-print sources, live arXiv API records, or official Zenodo data archives (one source per item; all arXiv titles and author lists verified verbatim against arXiv records):

1. E. Blucher, G. D'Ambrosio, W. J. Marciano, *$V_{ud}, V_{us}$, the Cabibbo Angle and CKM Unitarity* (§67 in F. Takahashi *et al.*, Particle Data Group, *Review of Particle Physics*, Int. J. Mod. Phys. A **41**, 2630011 (2026); `rpp2026-rev-vud-vus.pdf`, Eqs. (67.4)–(67.21)): <https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-vud-vus.pdf>
2. A. Ceccucci, Z. Ligeti, Y. Sakai, *CKM Quark-Mixing Matrix* (§12 in F. Takahashi *et al.*, Particle Data Group, *Review of Particle Physics*, Int. J. Mod. Phys. A **41**, 2630011 (2026); `rpp2026-rev-ckm-matrix.pdf`, Eqs. (12.7)–(12.12), §12.4): <https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-ckm-matrix.pdf>
3. F. Takahashi *et al.* (Particle Data Group), *Neutron Particle Listing* (*Review of Particle Physics*, Int. J. Mod. Phys. A **41**, 2630011 (2026); `rpp2026-list-n.pdf`, June 1, 2026): <https://ccwww.kek.jp/pdg/2026/listings/rpp2026-list-n.pdf>
4. C.-Y. Seng, M. Gorchtein, H. H. Patel, M. J. Ramsey-Musolf, *Reduced hadronic uncertainty in the determination of $V_{ud}$*, Phys. Rev. Lett. **121**, 241804 (2018), `arXiv:1807.10197v2`: <https://arxiv.org/abs/1807.10197>
5. DOE/NSF Nuclear Science Advisory Committee (NSAC), *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science* (Ch. 6, pp. 85–86, Fig. 6.7): <https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf>
6. S. Novario, G. Chambers-Wall, V. Cirigliano, W. Dekens, J. de Vries, S. Gandolfi, M. Hoferichter, E. Mereghetti, *Determination of $V_{ud}$ from superallowed $\beta$ decays using effective field theory* (Nov 13, 2026), `arXiv:2611.18830v1` (Eq. (8)): <https://arxiv.org/abs/2611.18830>
7. S. Novario, G. Chambers-Wall, V. Cirigliano, W. Dekens, J. de Vries, S. Gandolfi, M. Hoferichter, E. Mereghetti, *Ab initio calculations of $\bar\delta_{\rm NS}$ and extraction of $V_{ud}$ using effective field theory* (Nov 13, 2026), `arXiv:2611.18843v1` (Eqs. (2), (6)–(9), (11)–(15), (26), (49)–(51), (56)–(57), (75), (80), Tables 1–15, App. B.3): <https://arxiv.org/abs/2611.18843>
8. A. N. Wu, W. D. Wang, H. H. Li, K. H. Li, L. Y. Shen, J. G. Li, *Ab Initio Systematics of Nuclear Radiative Corrections to Superallowed Beta Decays: Implications for $V_{ud}$* (Dec 2026), `arXiv:2612.03502v2` (Eqs. (2)–(4), (S21), (S23), (S31)–(S36), Table S1): <https://arxiv.org/abs/2612.03502>
9. A. N. Wu, W. D. Wang, H. H. Li, K. H. Li, L. Y. Shen, J. G. Li, *Zenodo Data Repository for Superallowed Beta Decay Nuclear Radiative Corrections* (`superallowed_decay_data.xlsx`): <https://doi.org/10.5281/zenodo.24856624>
10. V. Cirigliano, A. Crivellin, M. Hoferichter, M. Moulson, *Scrutinizing CKM unitarity with a new measurement of the $K_{\mu 3}/K_{\mu 2}$ branching fraction*, Phys. Lett. B **838**, 137748 (2023), `arXiv:2208.11707v2` (Eqs. (8)–(11)): <https://arxiv.org/abs/2208.11707>
11. Y. Aoki *et al.* (FLAG Collaboration), *FLAG Review 2024*, Phys. Rev. D **113**, 014508 (2026), `arXiv:2411.04268v3`: <https://arxiv.org/abs/2411.04268>
12. P. Vander Griend, Z. Cao, R. Hill, R. Plestid, *The Fermi function and the neutron's lifetime*, Phys. Lett. B **868**, 139678 (2025), `arXiv:2501.17916v2` (Eqs. (28), (35)): <https://arxiv.org/abs/2501.17916>
13. Z. Cao, R. J. Hill, R. Plestid, P. Vander Griend, *QED corrections to neutron and nuclear $\beta$-decay at order $\alpha^2$* (Nov 25, 2026), `arXiv:2611.34804v1` (Eq. (41), Table 2): <https://arxiv.org/abs/2611.34804>
14. Ò. L. Crosas, E. Mereghetti, *$O(\alpha^2)$ ultrasoft-photon corrections to neutron and nuclear beta decays* (Dec 1, 2026), `arXiv:2612.02397v1` (Table 1): <https://arxiv.org/abs/2612.02397>
15. Z. Cao, R. J. Hill, R. Plestid, P. Vander Griend, *The $Z\alpha^2$ correction to superallowed beta decays in effective field theory and implications for $|V_{ud}|$*, `arXiv:2511.05446v1`: <https://arxiv.org/abs/2511.05446>
16. Ò. L. Crosas, E. Mereghetti, *Radiative corrections to superallowed beta decays at $\mathcal{O}(\alpha^2 Z)$*, `arXiv:2511.05481v2`: <https://arxiv.org/abs/2511.05481>
17. F. Moretti, M. Gorbahn, S. Jäger, *Beyond Leading Logarithms in $g_V$: The Semileptonic Weak Hamiltonian at $\mathcal{O}(\alpha\,\alpha_s^2)$*, `arXiv:2510.27648v2` (Eqs. (24)–(25)): <https://arxiv.org/abs/2510.27648>
18. L. Xayavong, N. A. Smirnova, F. Nowacki, *New shell-model calculations of the $\delta_C$ correction to superallowed $0^+\rightarrow 0^+$ nuclear $\beta$ decay and standard-model implications*, `arXiv:2508.18189v1` (Table 2): <https://arxiv.org/abs/2508.18189>
19. V. Cirigliano, M. Hoferichter, N. Valori, *Pion $\beta$ decay and $\tau\to\pi\pi\nu_\tau$ beyond leading logarithms*, Phys. Rev. Lett. **137**, 051902 (2026), `arXiv:2602.11253v2`: <https://arxiv.org/abs/2602.11253>
20. V. Cirigliano, W. Dekens, J. de Vries, S. Gandolfi, M. Hoferichter, E. Mereghetti, *Ab-initio electroweak corrections to superallowed $\beta$ decays and their impact on $V_{ud}$*, Phys. Rev. C **110**, 055502 (2024), `arXiv:2405.18464v2` (App. G): <https://arxiv.org/abs/2405.18464>
21. L. Hayen, N. Severijns, K. Bodek, X. Mougeot, D. Rozpedzik, *High precision analytical description of the allowed $\beta$ spectrum shape*, Rev. Mod. Phys. **90**, 015008 (2018), `arXiv:1709.07530v2` (Table II): <https://arxiv.org/abs/1709.07530>
22. V. Cirigliano, W. Dekens, J. de Vries, E. Mereghetti, T. Tong, *Anomalies in global SMEFT analyses: a case study of first-row CKM unitarity*, `arXiv:2311.00021v1`: <https://arxiv.org/abs/2311.00021>
23. M. Ablikim *et al.* (BESIII Collaboration), *Exploring baryon semi-leptonic decays through polarization and entanglement*, Nature **657**, 92–97 (2026), `arXiv:2509.09266v3` ($|V_{us}|_{\rm LQCD} = 0.2339(41)$): <https://arxiv.org/abs/2509.09266>
24. R. Merino *et al.* (Fermilab Lattice and MILC Collaborations), *Kaon leptonic and semileptonic decays with $N_f=2+1+1$ HISQ fermions*, `arXiv:2603.02994v1`: <https://arxiv.org/abs/2603.02994>

## Comparison with known results

- **Earlier Physics Commons submissions**: Querying `OpenRSI-Foundation/physics-commons` for `[PC-187]` and `PC-000187` returns only issue `#11520` (prior version of this submission; Revision 1 & 2 updates detailed in `CHANGES.md`).
- **vs. Novario *et al.* (`2611.18843`, `2611.18830`)**: Our dispersive `2D` fit $0.97418(48)$ **reproduces `2611.18843` Eq. (56) ($0.97420(48)$)** to $-2.2\times 10^{-5}$ with identical total error ($0.97425(47)$ with lattice $g_V$); conservative Eq. (57) $0.9739(6)$ is shown side-by-side everywhere. Incremental additions are the exact SVD/CVC eigenstructure ($\kappa=27.64/44.23$, $\text{VIF}=104.2/191.5$), Xayavong `2C` sign-flip, and neutron-anchored ($93.1\%$ Fisher weight) $g_V$-independent LEC bounds (whose $|V_{ud}|=0.97393(40)$ essentially equals neutron-only $0.97396(41)$).
- **vs. Wu *et al.* (`2612.03502v2`)**: Proves the $\Lambda$-invariance violation and refits Zenodo data (`10.5281/zenodo.24856624`) with both the **uncorrected control** and all 6 corrections. The 6 corrections slash $\chi^2$ ($5.76\to 1.49$ on 11-nuc `2A`) but do **not** resolve the Wu–Novario gap: with the same $\sigma=1$ prior, uncorrected Wu `EM` already gives $0.97334$ on 8-ov (Novario `EM`: $0.97345$) and $0.97349$ on 7-ov (Novario `EM`: $0.97376$). Agreement to $\le 0.00010$ after corrections holds specifically for `EM` with that prior (`SAT` differs by $0.00014\text{--}0.00022$), while unconstrained fits on the same subsets differ by $0.0010\text{--}0.0015$ within large uncertainties; $^{14}\text{O}$ drives the remaining shift to Novario's full `2D`.
- **vs. Cirigliano *et al.* (`2208.11707` Eq. (11)), FLAG 2024 (`2411.04268`), PDG 2026 (§67, §12)**: Strange $\epsilon_R^{(s)}\simeq -4.6\times 10^{-3}$ already follows from `2208.11707` Eq. (11) ($\epsilon_R+\Delta\epsilon_R=-4.59\times 10^{-3}$). Updates PDG 2026 §67 with its June 2026 Neutron Listing, isolates $\chi^2_{\rm meson}(\rho_{\rm lat})$ for **both** `FLAG Nf=2+1+1` ($2.7\text{--}3.6\sigma$ for $\rho_{\rm lat}\in[-0.5,+0.5]$) **and** `FLAG Nf=2+1` ($1.83\sigma$ at $\rho_{\rm lat}=0$, $1.57\text{--}2.30\sigma$ for $[-0.5,+0.5]$), and flags the $2.0\sigma$ dispersive Joint `2C`+best-$n$ deficit with $K_{\ell 3}$ ($N_f=2+1+1$).
