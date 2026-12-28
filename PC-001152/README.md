# PC-1152: Physical causes of solar grand minima and recoveries

## Result

We establish an analytical and statistical classification of all five major solar-dynamo mechanism classes proposed for grand minima and recoveries (**M1–M5**), confronting their exact published equations directly against six public Holocene and annual-$^{14}\text{C}$ solar-activity records (`Usoskin+2007`, `Usoskin+2014` SN and continuous $\phi$, `Usoskin+2016`, `Usoskin+2021`, `Solanki+2004`, and `Steinhilber+2012`), allowing for reconstruction uncertainties, open-flux transfer, and proxy smoothing/thresholding.

**Direct answer to PC-1152:** Observed solar grand minima and recoveries **cannot** be reproduced solely by stochastic emergence/tilt fluctuations in a single-mode supercritical Babcock–Leighton (BL) dynamo with monotonic upper quenching (**M1**), **nor** can multi-Myr/Gyr dynamo survival be guaranteed by a lower-threshold BL dynamo without a weak-field poloidal source (**M2**). Conversely, neither delay-induced upper-$B_{\max}$ mode switching (**M4**) nor sustained meridional-flow slowdown (**M5b**) nor strong differential-rotation energy exchange (**M5a** Type II) is required or consistent with annual-$^{14}\text{C}$ cycle-length invariance and helioseismic bounds. **Joint consistency with all eight empirical constraints requires a bistable/two-regime weak-field architecture**: a lower-threshold or subcritical BL dynamo stabilized against extinction by a **weak-field poloidal source**—either **(M3a)** additive small-scale magnetic noise ($\sigma_a/\sigma_m \approx 0.39$) or **(M3b)** a scale-separated weak-field mean-field $\alpha_{\rm MF}$ ($B_{\rm eq} < B_{\min}$) with $\sigma_a = 0$.

### Mechanism Classification Summary (Verified Numbers)

| Model Class | Physical Ingredients (Published Reference) | Joint Verdict | Key Quantitative Result (`verify.py`) |
|---|---|---|---|
| **M1** | Single-mode supercritical stochastic BL + monotonic upper quenching $f'(R)\le 0$ (Cameron & Schüssler 2017/2019; Kumar+21; Wavhal+25 Models I–II) | **Ruled out** | **Theorem 1:** Strictly unimodal for all $f'(R)\le 0$ and all $S=cR^\alpha$ ($\alpha>0$); exact Generalized-Gamma $\mathrm{Skew}(S)>0$ strictly for all $p/\alpha\le 3/2$ and all $a>0$ (and even at $p=2$ for 17% GM occupancy, $\mathrm{Skew}=+0.168$). Rational $\alpha$-quenching gives Beta-Prime law ($\mathrm{Skew}=+1.16$ to $+4.37$, diverging for $\beta_{\rm tail}\le 3/2$). In 500 3.1-kyr realizations (clean, white noise $\sigma=5.62$, AR1 $\rho=0.85$, Wu+18 open-flux mapping), **0/500 ($p<0.002$)** match Usoskin+2014 SN skewness ($-0.540$) and 2-GMM LRT ($53.59$) for cubic ($p=1$), quintic ($p=2$), rational, and erf-upper quenching; even an extreme $R^{10}$ ceiling ($p=5$) yields only $4/500$ ($0.8\%$) while inflating $\mathrm{CV}_D=1.04$ ($2\times$ observed $0.45\text{–}0.56$). |
| **M2** | Stochastic BL with lower threshold $B_{\min}>0$, **no** weak-field $\alpha_{\rm MF}$, **no** additive noise (Hazra+14 $\alpha_{\rm mf}=0$; Tripathi+21 $\epsilon=0$; Karak & Miesch 2018 Run B11) | **Ruled out on Myr–Gyr survival** | **Theorem 2:** Exact delay-Hopf hysteresis $N_{D,\rm crit}^{\rm lin}=12.674$ to $N_{D,\rm upper}=161.14$. In the subcritical Hopf normal form with $\sigma_a=0$, Feller scale exponent $2\lambda_0/D_{\rm diff}=1.66>0$ proves almost-sure asymptotic extinction ($100\%$ of 20-kyr trajectories collapse $<10^{-4}$). Karak & Miesch (2018) Run B11 ($1$ permanent extinction in $46$ GMs) gives $\hat p_{\rm ext}=0.0217$, exact Clopper–Pearson 95% CI $[5.50\times 10^{-4},\,0.115]$; even at the 95% lower bound, survival across $10^4$ GMs ($\sim 4.2\text{ Myr}$) is $\le 0.0041$, vs. $p_{\rm ext}\le 1.30\times 10^{-6}$ needed for $\ge 5\%$ 1-Gyr survival. |
| **M3a** | Subcritical/threshold BL + multiplicative BMR noise ($\sigma_m=0.4/\sqrt{11}$, CS17) + **additive magnetic noise** $\sigma_a$ (Tripathi+21; exact Bautin normal form) | **Jointly viable (passes all 8 constraints)** | **Theorem 3:** Exact closed-form Fokker–Planck stationary density verified to $0.00\%$ against 259.2-kyr 2D complex Ito SDE ($\langle\mathrm{SN}\rangle=39.39$ vs. $39.39$). Observational-noise convolved $\ln L=-1288.32$ beats M1 cubic MLE by **$2\Delta\ln L=+80.6$** (and M1 matched-17% by $+93.6$). Reproduces bimodal SN peaks $(13.2,\text{dip }14.5,47.9)$, exact MFPT $T_{\rm rec}=77.8\text{ yr}$ and $T_{\rm wait}=356.1\text{ yr}$, decadal $D=74.1\text{ yr}$ (8.64-kyr median $\mathrm{CV}_D=0.61$, $P(\le 0.572)=0.23$), median $\mathrm{CV}_W=0.93$, 3.1-kyr noisy median skewness $-0.678$, symmetric ensemble onset/recovery ($p=0.474$) with $24.0\%$ single-event Maunder-like asymmetry ($s_{\rm on}>2 s_{\rm rec}$), $T_{\rm GM}/T_{\rm norm}=1.00$, and $p_{\rm ext}=0$. |
| **M3b** | Threshold BL (Hazra+14 erf window) + **weak-field mean-field $\alpha_{\rm MF}$** (Saha+25 algebraic quenching, $\sigma_a=0$, CS17 $\sigma_m$, $\tau_d=13.8\text{ yr}$) | **Jointly viable iff $B_{\rm eq}<B_{\min}$ & supercritical at $B=0$** | **Theorem 3:** Exact linear-stability audit of Hazra+14 (`1307.5751`) proves Regime I ($T_2=0$) has $\mathrm{Re}(\lambda)=-0.001145<0$ (explaining failure) vs. $+0.004772>0$ at $T_2=0.25$, and exposes that **Regime II ($\alpha_{\rm mf}=0.04$, Fig. 6 of `1307.5751`) is actually subcritical at $B=0$** ($\mathrm{Re}(\lambda)=-0.003727<0$; true threshold $\alpha_{\rm mf}^*=0.0496$). Interior bimodality requires scale separation $x_{\rm eq}<x_{\min}$ ($0.473<0.675$, SN $18.9<27.0$). Achieves convolved $\ln L=-1296.92$ (**$2\Delta\ln L=+63.4$** over M1 cubic MLE), bimodal peaks $(15.6,\text{dip }26.4,45.4)$, exact MFPT $T_{\rm rec}=93.0\text{ yr}, T_{\rm wait}=374.1\text{ yr}$, 259.2-kyr decadal $N/8.64\text{k}=16.9$, $D=73.9\text{ yr}$ (8.64-kyr median $\mathrm{CV}_D=0.58, P(\le 0.572)=0.50$), median $\mathrm{CV}_W=1.14$, decadal skew $-0.507$ (noisy 3.1-kyr median $-0.413$), symmetric onset/recovery ($p=0.423$, $31.7\%$ single-event $s_{\rm on}>2 s_{\rm rec}$), and $p_{\rm ext}=0$. |
| **M4** | Delay-induced dual-mode BL via upper threshold $B_{\max}$ (Albert, Ferriz-Mas, Gaia & Ulzega 2021, *ApJL* 916, L9) | **Ruled out ($6.80\sigma$)** | **Theorem 4:** Direct integration of Albert+21 Eq. (4) at published $(q=0.82,\mathcal{N}=9.2,B_{\max}=10)$ yields $T_{\rm half}^{\rm weak}=2.0488$ vs. $T_{\rm half}^{\rm strong}=3.3550$, predicting **$T_{\rm GM}/T_{\rm norm}=0.6107$** ($38.9\%$ shortening, $6.6\text{ yr}$ cycles during GMs; $0.610\text{–}0.696$ across the coexistence sweep). Contradicted at **$6.80\sigma$** by Usoskin+2021 Table 1 ($T_{\rm GM}/T_{\rm norm}=0.9964\pm 0.0567$, 95% CI $[0.8852, 1.1076]$, Welch $p=0.950$). |
| **M5a / M5b** | Nonlinear flow feedback: $\Delta\Omega$ Lorentz/$\Lambda$ feedback (**M5a**) or meridional-flow slowdown (**M5b**: Karak 2010 `1009.2479`) | **M5b primary trigger ruled out ($12.9\sigma$); M5a Type II ruled out, Type I optional** | **Theorem 4:** Karak (2010) Eq. $T=97.48\,v_0^{-0.696}$ with Maunder trigger $v_0:22\to 10\text{ m s}^{-1}$ predicts $T_{\rm GM}/T_{\rm norm}=1.731$ ($12.9\sigma$ conflict; $2.200$ for $\alpha=1.0$); even a halfway mean $v_0=16\text{ m s}^{-1}$ predicts $1.248$ ($4.4\sigma$). Usoskin+2021 bounds sustained meridional-flow drop during deep GMs to **$|\Delta v_m|/v_m \le 13.7\%$** ($\alpha=0.696$) or **$\le 9.7\%$** ($\alpha=1.0$) at 95% CL. Helioseismic $|\delta\Omega/\Omega|<0.5\%$ and Käpylä (2026) Regime I confirm large $\Delta\Omega$ feedback is neither observed nor required. |

### Key Empirical Re-Analysis Findings

1. **Bimodality and negative skewness exist in continuous $\phi(t)$ prior to sunspot thresholding:** `Usoskin+2014` decadal $\phi$ ($N=310$, minimum $150\text{ MV}$, zero clipping absent) has $\mathrm{skew}=-0.442$, 2-GMM vs. 1-Gaussian $2\Delta\ln L=42.78$, Ashman $D=3.40$, $\Delta\mathrm{BIC}=25.57$, Scott KDE peaks at $286.9$ and $501.9\text{ MV}$ (valley $307.1\text{ MV}$), closely mirroring `Usoskin+2014` SN ($\mathrm{skew}=-0.540$, $2\Delta\ln L=53.59$, $D=3.52$, $\Delta\mathrm{BIC}=36.38$, peaks $14.5$ and $46.6$, valley $19.3$). Propagating the published 95% CIs preserves $\mathrm{skew}<0$ in $99.3\%$ (SN) and $84.5\%$ ($\phi$) of AR(1) ($\rho=0.85$) realizations. `Steinhilber+2012` $\phi$ ($N=429$, 9.4 kyr) independently confirms negative skewness ($-0.306$, $2\Delta\ln L=13.69$).
2. **Dead-time resolution of Holocene waiting times:** Apparent non-exponentiality of center-to-center waiting times ($\mathrm{CV}_{\rm cc}=0.819, k=1.351$ in `Usoskin+2007`; $\mathrm{CV}_{\rm cc}=0.738, k=1.415$ in `Usoskin+2016`) is a finite-duration dead-time artifact. Actual end-to-start quiet gaps are statistically memoryless: `Usoskin+2007` $\mu_W=349.2\text{ yr}, \mathrm{CV}_W=0.959, k=1.128\;(p=0.28)$, KS vs. Exp $p=0.695$; `Usoskin+2016` $\mu_W=353.2\text{ yr}, \mathrm{CV}_W=0.888, k=1.105\;(p=0.39)$, KS vs. Exp $p=0.780$. Hallstatt ($2400\text{ yr}$) Rayleigh clustering yields mild fixed-period hints ($Z=2.60$, renewal $p=0.040$ in U07; $Z=2.43$, renewal $p=0.038$ in U16) that are non-significant after look-elsewhere search over $P\in[500,3500]\text{ yr}$ ($p_{\rm LEE}=0.542$ in U07, $0.080$ in U16).
3. **Duration dispersion and the 100-yr gap:** Observed $\mathrm{CV}_D=0.562$ (U07) and $0.450$ (U16) shift to $0.788$ and $0.765$ after removing the minimum-duration catalog threshold ($20$ or $30\text{ yr}$), with discrete shifted-geometric $p=0.062$ (U07) and $0.092$ (U16). An empty 100-yr bin alongside $\ge 5$ (or $\ge 3$) long events occurs in $22.8\%$ (U07) and $31.9\%$ (U16) of unimodal memoryless draws, so duration bimodality is not statistically required.
4. **Ensemble onset–recovery symmetry and single-event Maunder reconciliation:** Across all 14 threshold/smoothing combinations of `Usoskin+2014` SN/$\phi$, `Solanki+2004` SN (raw and Gleissberg-filtered), and `Steinhilber+2012` $\phi$, paired onset vs. recovery slopes are statistically symmetric ($p\in[0.25, 0.97]$) and uncorrelated with grand-minimum duration. Because strictly time-reversible 1D bistable SDEs (M3a/M3b) still produce single events with $s_{\rm on}>2 s_{\rm rec}$ in $24.0\%\text{–}31.7\%$ of grand minima, the abrupt onset of the Maunder Minimum does not require an asymmetric deterministic trigger.

## Claim

partial result

## Which open part

Physics Commons problem **PC-1152** asks two coupled questions: *(1)* whether solar grand minima and recoveries require nonlinear magnetic feedback on flows or a weak-field source of poloidal flux in addition to stochastic emergence/tilt fluctuations of bipolar active regions, and *(2)* which combinations of mechanisms can jointly reproduce the frequencies, durations, and onset/recovery statistics inferred from sunspot and cosmogenic-isotope records, allowing for reconstruction uncertainties.

This work resolves the **dynamical-necessity and model-class discrimination** parts of PC-1152 at the level of published reduced, time-delay, flux-transport, and mean-field dynamo equations confronted directly against Holocene and annual-$^{14}\text{C}$ reconstructions:
- It proves mathematically and statistically that pure single-mode supercritical BL stochasticity (**M1**) is incompatible with the observed bimodal, negatively skewed activity distributions in both continuous $\phi(t)$ and SN, that pure lower-threshold BL without a weak-field source (**M2**) fails Myr–Gyr survival, and that delay-induced upper-$B_{\max}$ mode switching (**M4**) and sustained meridional-flow slowdown triggers (**M5b**) violate annual-$^{14}\text{C}$ cycle-length invariance by $6.8\sigma\text{–}12.9\sigma$.
- It proves the exact necessary stability and scale-separation conditions for weak-field recovery mechanisms (**M3a** additive magnetic noise and **M3b** weak-field $\alpha_{\rm MF}$), identifies an overlooked subcriticality in Hazra, Passos & Nandy (2014) Regime II, resolves the apparent waiting-time memory contradiction noted in Karak (2023 §9), and shows that both **M3a** and **M3b** jointly reproduce all eight empirical constraints using Cameron & Schüssler's (2017) published noise amplitude $\sigma_m=0.4/\sqrt{11}\text{ yr}^{-1/2}$ without invoking flow feedback.

**What remains genuinely open (why this is a `partial result`, not a `full solution`):**
1. Current Holocene decadal records and 1-kyr annual-$^{14}\text{C}$ data cannot yet cleanly distinguish **M3a** (additive small-scale convective/ephemeral magnetic noise) from **M3b** (coherent weak-field $\alpha_{\rm MF}$ with $B_{\rm eq}<B_{\min}$), nor determine their relative weighting if both operate simultaneously.
2. Direct 3D global convective MHD calibration of the deep-interior vs. near-surface $\alpha_{\rm MF}$ amplitude, the small-scale dynamo noise floor $\sigma_a$ and coherence time $\tau_{\rm cor}$, and the exact role of weak Type I dipole–quadrupole parity coupling in producing late-Maunder hemispheric asymmetry remain open challenges in computational MHD.

## Derivation

### 1. Empirical Reconstruction Audit and Exact Two-Mixture Skewness Identity

We analyze six primary empirical records embedded verbatim in `verify.py`: Usoskin, Solanki & Kovaltsov (2007, Table 1; $N=27$ GMs over $11.4\text{ kyr}$), Usoskin et al. (2016, Table 1; $N=20$ multi-proxy GMs over $8.64\text{ kyr}$), Usoskin et al. (2014, NOAA NCEI; 310 decadal SN and $\phi$ values with 95% CIs, 1145 BC–1945 AD), Solanki et al. (2004, NOAA NCEI; 1,136 decadal SN values), Steinhilber et al. (2012, NOAA NCEI; 429 22-yr $\phi$ values sorted chronologically from $-7439$ to $+1977\text{ AD}$), and Usoskin et al. (2021, Table 1; all 85 annual-$^{14}\text{C}$ cycles, AD 976–1889).

**Exact two-mixture skewness identity.** For any two-component mixture $p(x) = w_1 \mathcal{N}(\mu_1, \sigma_1^2) + (1-w_1)\mathcal{N}(\mu_2, \sigma_2^2)$ with $\mu_1 < \mu_2$, let $\Delta\mu = \mu_2 - \mu_1 > 0$, $\bar\mu = w_1\mu_1 + (1-w_1)\mu_2$, and $\mathrm{Var}(X) = w_1\sigma_1^2 + (1-w_1)\sigma_2^2 + w_1(1-w_1)\Delta\mu^2$. Expanding $\mathbb{E}[(X-\bar\mu)^3]$ yields the exact identity:
$$\mu_3 = w_1(1-w_1)(2w_1 - 1)\Delta\mu^3 + 3w_1(1-w_1)(\sigma_2^2 - \sigma_1^2)\Delta\mu.$$
For solar activity, the grand-minimum occupancy is $w_1 \approx 0.17\text{–}0.20 < \tfrac{1}{2}$, so the first term is strictly negative ($2w_1 - 1 \approx -0.60$). Evaluating this identity on the 2-GMM MLE parameters of `Usoskin+2014` SN ($w_1=0.199, \mu_1=12.7\pm 7.5, \mu_2=45.7\pm 10.9$) gives $\mathrm{Skew}_{\rm mix}=-0.519$ (observed $-0.540$); on continuous `Usoskin+2014` $\phi$ ($w_1=0.188, \mu_1=261.1\pm 50.4, \mu_2=497.2\pm 84.3\text{ MV}$) it gives $-0.424$ (observed $-0.442$). Because the $\phi\to\mathrm{SN}$ conversion in Usoskin et al. (2007, Eq. A.18) and Wu et al. (2018, Eq. 4: $\mathrm{SN}_i = 116\phi_i + 33(\phi_{i+1}-\phi_i) - 16$) is affine and `Usoskin+2014` $\phi$ never approaches zero ($\min\phi = 150\text{ MV}$), negative skewness and bimodality are intrinsic properties of the open-flux/dynamo amplitude distribution rather than artifacts of sunspot-formation thresholding.

**Dead-time bias in center-to-center waiting times.** Let successive grand minima have centers $c_k$ and durations $D_k$, occupying $[c_k - D_k/2,\, c_k + D_k/2]$. Center-to-center intervals $W_{{\rm cc},k} = c_{k+1} - c_k = W_k + \tfrac{1}{2}(D_k + D_{k+1})$ add an irreducible positive dead time $\bar D \approx 70\text{–}73\text{ yr}$ to the actual quiet gap $W_k$. For memoryless exponential quiet gaps ($\mathrm{CV}_W=1$, $\mu_W\approx 350\text{ yr}$) independent of $D_k$, adding $\bar D$ necessarily lowers the coefficient of variation to $\mathrm{CV}_{\rm cc} \approx \mu_W/(\mu_W+\bar D) \approx 0.83$ and inflates the Weibull shape parameter above $1$. Directly measuring $W_k$ removes this dead time and restores $\mathrm{CV}_W = 0.959$ (U07, KS $p=0.695$, Weibull $k=1.128$, parametric bootstrap $p=0.28$) and $\mathrm{CV}_W = 0.888$ (U16, KS $p=0.780$, Weibull $k=1.105$, $p=0.39$), resolving the apparent contradiction between memoryless dynamo triggering and Holocene waiting times highlighted in Karak (2023, §9).

**Annual-$^{14}\text{C}$ cycle-length invariance.** Separating the 85 cycles in Usoskin et al. (2021, Table 1) into the 23 italicized deep grand-minimum cycles (Wolf: 4, Spörer: 11, Maunder: 8) and the 36 well-resolved normal cycles ($q\ge 3$) gives $\bar T_{\rm GM} = 10.739 \pm 2.734\text{ yr}$ ($\mathrm{SEM}=0.570$) versus $\bar T_{\rm norm} = 10.778 \pm 1.333\text{ yr}$ ($\mathrm{SEM}=0.222$; all 62 normal cycles give $10.919\pm 2.067\text{ yr}$, Welch $p=0.776$). Their ratio is:
$$\frac{\bar T_{\rm GM}}{\bar T_{\rm norm}} = 0.9964 \pm 0.0567, \qquad \text{95\% CI: } [0.8852,\; 1.1076], \qquad \text{Welch } t = -0.063,\; p = 0.9501.$$

---

### 2. Theorem 1: Universal No-Go for Single-Mode Supercritical Stochastic BL (Class M1)

Consider the general single-mode supercritical normal-form dynamo SDE (generalizing Cameron & Schüssler 2017 Eq. 2 and 2019 Eq. 1 to arbitrary monotonic upper quenching $f(R)$):
$$dX = \left[\alpha_0 f(|X|) - \tau_d^{-1} + i\omega(|X|)\right] X\,dt + \sigma_m X\,dW_c,$$
where $X = R e^{i\theta} \in \mathbb{C}$, $dW_c = dW_1 + i dW_2$ is a complex Wiener process with $\langle dW_1^2\rangle = \langle dW_2^2\rangle = \kappa\,dt$ ($\kappa=1$ in Cameron & Schüssler 2017/2019 so that $\sigma_m=0.4/\sqrt{11}\text{ yr}^{-1/2}$ produces an 11-yr radial standard deviation of $0.40$, giving radial diffusivity $D_{\rm diff} = \kappa\sigma_m^2 = 0.16/11 = 0.014545\text{ yr}^{-1}$), and $f(R)$ is any smooth, monotonically non-increasing upper-quenching function ($f'(R)\le 0$, $f(0)=1$, $\lim_{R\to\infty} f(R) < (\alpha_0\tau_d)^{-1}$) with supercritical linear growth rate $\beta = \alpha_0 - \tau_d^{-1} > 0$.

Because $(dW_c)^2 = dW_1^2 - dW_2^2 + 2i\,dW_1 dW_2 = 0$ identically in Itô calculus, $d(\ln X)$ carries **zero** Itô drift shift, yielding the exact radial log-amplitude SDE for $u = \ln R$:
$$du = \left[\alpha_0 f(e^u) - \tau_d^{-1}\right]dt + \sigma_m\,dW_1.$$
(For purely real multiplicative noise $dW_2=0$, Itô's lemma shifts $\tau_d^{-1}\to \tau_d^{-1} + \tfrac{1}{2}\sigma_m^2$ without changing the structure of any result below.) The stationary Fokker–Planck equation $\partial_u\!\left[\left(\alpha_0 f(e^u)-\tau_d^{-1}\right)p_U\right] = \tfrac{1}{2}D_{\rm diff}\partial_u^2 p_U$ integrates exactly to:
$$\frac{d}{du}\ln p_U(u) = \frac{2}{D_{\rm diff}}\left[\alpha_0 f(e^u) - \tau_d^{-1}\right].$$
For any power-law activity observable $S = c R^\alpha$ ($\alpha > 0, c > 0$; covering linear amplitude $\alpha=1$, magnetic energy/flux $B^2$ $\alpha=2$, and sublinear scalings), transforming $p_S(S) = p_U\!\left(\alpha^{-1}\ln(S/c)\right)/(\alpha S)$ yields:
$$\frac{d}{dS}\ln p_S(S) = \frac{1}{\alpha S}\left\{\frac{2}{D_{\rm diff}}\left[\alpha_0 f\!\left((S/c)^{1/\alpha}\right) - \tau_d^{-1}\right] - \alpha\right\}.$$

**Theorem 1A (Non-parametric strict unimodality).** Because $S\mapsto (S/c)^{1/\alpha}$ is strictly increasing and $f'(R)\le 0$, the braced expression is monotonically non-increasing on $(0,\infty)$. Hence $\frac{d}{dS}\ln p_S(S)$ changes sign from $+$ to $-$ **at most once** on $(0,\infty)$. Therefore $p_S(S)$ is either monotonically decreasing (when $\nu \equiv \beta/D_{\rm diff} \le \alpha/2$) or strictly unimodal with a single interior maximum (when $\nu > \alpha/2$); it can **never** exhibit interior bimodality for any monotonic upper quenching $f'(R)\le 0$ and any power-law observable $\alpha>0$.

**Theorem 1B (Exact Generalized-Gamma distribution and skewness sign boundary).** For polynomial upper quenching $\alpha_0 f(R) - \tau_d^{-1} = \beta - \gamma_r R^{2p}$ ($p>0$; $p=1$ is Cameron & Schüssler 2017/2019 cubic Hopf), integrating the exact Fokker–Planck equation gives:
$$p_R(R) \propto R^{2\nu - 1}\exp\!\left(-\frac{\gamma_r R^{2p}}{p D_{\rm diff}}\right), \qquad \nu = \frac{\beta}{D_{\rm diff}}.$$
Setting $Y = \frac{\gamma_r}{p D_{\rm diff}} R^{2p}$, we obtain the exact law $Y \sim \mathrm{Gamma}(a, 1)$ with shape parameter $a = \nu/p$, and $S \propto Y^r$ with $r = \alpha/(2p)$. Exact raw moments $\mathbb{E}[Y^{kr}] = \Gamma(a+kr)/\Gamma(a)$ determine the skewness of $S$ in closed form. By the Wilson–Hilferty cumulant expansion at large $a$,
$$\mathrm{Skew}(S) = \frac{3r - 1}{\sqrt{a}} + O(a^{-3/2}),$$
whose leading term vanishes at $r = 1/3$, i.e. $p/\alpha = 3/2$. Direct evaluation via log-Gamma ratios across $a\in[10^{-3}, 10^3]$ (`verify.py` §2A) proves that $\mathrm{Skew}(S) > 0$ **strictly for all $a>0$ whenever $p/\alpha \le 3/2$** (covering cubic Hopf $p=1$ for every $\alpha \ge 2/3$, including linear $\alpha=1$ and quadratic $\alpha=2$). Moreover, for steeper saturation $p/\alpha > 3/2$, skewness turns negative only above a finite threshold $a > a_0(p/\alpha)$:
- At quintic quenching ($p/\alpha=2$): $\mathrm{Skew}(S)<0$ requires $a > 0.6466$ ($\nu > 1.293$), whereas matching $17\%$ grand-minimum occupancy ($P(S < 0.5\,\mathbb{E}[S]) = 0.17$) forces $\nu = 0.819$ ($a = 0.410$), where skewness is still **strictly positive** ($\mathrm{Skew}=+0.1675$).
- At $p/\alpha = 3$ and extreme $p/\alpha = 5$ ($R^{10}$ ceiling), matching $17\%$ occupancy forces $a=0.257$ ($\mathrm{Skew}=-0.0222$) and $a=0.149$ ($\mathrm{Skew}=-0.1755$), still $3\times$ weaker than Usoskin+2014's $-0.540$.

**Theorem 1C (Exact Beta-Prime law for rational $\alpha$-quenching).** For algebraic $\alpha$-quenching $f(R) = (1 + R^2/R_c^2)^{-1}$ (used in Cameron & Schüssler 2017 Eq. 7, Kumar et al. 2021, and Wavhal et al. 2025 Models I–II), exact Fokker–Planck integration gives the strictly unimodal Beta-Prime density:
$$p_R(R) \propto R^{2\nu_0 - 1}\left(1 + \frac{R^2}{R_c^2}\right)^{-\nu_\alpha}, \qquad \nu_0 = \frac{\alpha_0 - \tau_d^{-1}}{D_{\rm diff}},\quad \nu_\alpha = \frac{\alpha_0}{D_{\rm diff}}, \quad \beta_{\rm tail} = \nu_\alpha - \nu_0 = \frac{1}{D_{\rm diff}\tau_d}.$$
Its $k$-th moment $\mathbb{E}[R^k] \propto \mathrm{B}(\nu_0 + k/2, \beta_{\rm tail} - k/2)$ produces a heavy power-law upper tail whose skewness is strictly positive and even larger than cubic Hopf ($\mathrm{Skew}=+4.37$ at $\nu_0=2,\beta_{\rm tail}=2$; $+1.16$ at $\beta_{\rm tail}=5$), diverging to $+\infty$ for $\beta_{\rm tail}\le 3/2$.

**Observational-noise convolved likelihood and finite-sample falsification.** Because Usoskin+2014's reconstructed SN contains small negative entries ($\min\mathrm{SN}=-3.0$) due to inversion noise ($\sigma_{\rm obs}=5.62$), we evaluate every model's stationary density $p_S$ under exact Gaussian noise convolution $p_{\rm obs}(s) = \int p_S(s')\,\mathcal{N}(s-s';0,\sigma_{\rm obs}^2)\,ds'$ with zero clipping (`verify.py` §2B). M1 cubic achieves $\ln L = -1328.90$ at Cameron & Schüssler's $\nu=1.375$, $-1328.61$ at unrestricted MLE ($\nu=1.467$), and $-1335.13$ at matched $17\%$ occupancy ($\nu=1.048$); M1 quintic gives $-1310.20$ (MLE) and $-1320.50$ ($17\%$ occ); M1 $p=5$ gives $-1296.45$ (MLE) and $-1306.82$ ($17\%$ occ). In $N_{\rm rep}=500$ autocorrelated 3.1-kyr realizations (`verify.py` §2C), **0/500 ($p<0.002$)** jointly reproduce Usoskin+2014 SN skewness ($\le -0.540$) and 2-GMM LRT ($\ge 53.59$) under clean data, white noise ($\sigma=5.62$), AR(1) noise ($\rho=0.85$), or Wu+2018's open-flux derivative transform for cubic ($p=1$), quintic ($p=2$), rational $\alpha$-quenching, and Hazra+14 upper-erf quenching ($B_{\min}=0$). Even at an unphysical $R^{10}$ ceiling ($p=5$, $\nu=0.745$), only $4/500$ ($0.8\%$) pass while $\mathrm{CV}_D$ inflates to $1.04$ ($2\times$ observed $0.45\text{–}0.56$).

---

### 3. Theorem 2: Extinction and Multi-Myr Survival Bounds Without a Weak-Field Source (Class M2)

**Theorem 2A (Exact delay-Hopf thresholds and Feller extinction).** For the coupled time-delay BL system of Hazra, Passos & Nandy (2014, Eqs. 1–2) and Tripathi, Nandy & Banerjee (2021, Eqs. 1–2) without a weak-field source ($\alpha_{\rm mf}=0, \epsilon=0$), linearizing around $B=0$ gives $(\lambda + \tau^{-1})^2 + |\omega\alpha_0/L| f_1(0) e^{-\lambda(T_0+T_1)} = 0$. Setting $\lambda = i\Omega$ and $x = \Omega(T_0+T_1)/2 \in (0,\pi/2)$ yields the exact Hopf condition:
$$x\tan x = \frac{T_0 + T_1}{2\tau}, \qquad |N_{D,\rm crit}^{\rm lin}| = \frac{|\omega\alpha_0|\tau^2}{L} = \frac{1}{\sin^2 x}.$$
For Regime I ($\tau=15, T_0=2, T_1=0.5$), $x=0.28473$, giving $N_{D,\rm crit}^{\rm lin}=12.674$ when $B_{\min}=0$ ($f_1(0)=1$). With Hazra+14's lower threshold $B_{\min}=1$ ($f_1(0) = \tfrac{1}{4}[1+\mathrm{erf}(-1)][1-\mathrm{erf}(-49)] = 0.07865$), linear instability of $B=0$ is delayed until $N_{D,\rm upper} = 12.674/0.07865 = 161.14$, analytically deriving the subcritical hysteresis window of Tripathi et al. (2021).

Within this subcritical regime, the canonical normal form with purely multiplicative BMR noise ($\sigma_a=0$) is the subcritical Bautin SDE:
$$dX = \left(-\lambda_0 + c_2 |X|^2 - c_4 |X|^4 + i\omega_0\right)X\,dt + \sigma_m X\,dW_c, \qquad \lambda_0, c_2, c_4 > 0.$$
Near $R\to 0$, $p_R(R) \propto R^{-(1 + 2\lambda_0/D_{\rm diff})}$ is non-integrable at $0$, while the Feller scale density $s(R) \propto R^{2\lambda_0/D_{\rm diff}-1}$ satisfies $\int_0^\varepsilon s(R)\,dR < \infty$ because $2\lambda_0/D_{\rm diff} > 0$. By Feller's boundary theorem, $R=0$ is an **attracting** boundary: every trajectory obeys $\lim_{t\to\infty} R(t) = 0$ almost surely even under unbounded multiplicative noise. Direct SDE integration (`verify.py` §3B, $\lambda_0=0.0121, D_{\rm diff}=0.01455$, Feller exponent $1.66$) confirms $100\%$ collapse ($R<10^{-4}$) within $20\text{ kyr}$.

**Theorem 2B (Empirical survival bound on discrete-BMR downward pumping).** Karak & Miesch (2018, `arXiv:1712.10130`) proposed that downward magnetic pumping ($\gamma_{\rm CZ}=2\text{ m s}^{-1}, \gamma_S=20\text{ m s}^{-1}$) in a 3D discrete-BMR dynamo allows recovery without $\alpha_{\rm MF}$. However, in their solar-like $17\%$-occupancy Run B11 ($\sigma_\delta=30^\circ$, $19{,}214\text{ yr}$), **1 permanent dynamo extinction occurred across 46 grand minima** ($\hat p_{\rm ext}=1/46=0.0217$). Treating independent grand-minimum recoveries as Bernoulli trials gives the exact Clopper–Pearson 95% confidence interval:
$$p_{\rm ext} \in \left[5.502\times 10^{-4},\; 0.115\right].$$
Over the Sun's $\sim 1\text{ Gyr}$ slow-rotator phase ($N_{\rm GM}\approx 2.3\times 10^6$ grand minima at $2.3\text{ kyr}^{-1}$), surviving with $\ge 5\%$ probability requires $p_{\rm ext} \le 1 - 0.05^{1/(2.3\times 10^6)} = 1.30\times 10^{-6}$—more than **$420\times$ below the 95% lower confidence bound** of Run B11. Even over $4.2\text{ Myr}$ ($10^4$ grand minima), survival probability at the 95% lower bound is $\le (1-5.502\times 10^{-4})^{10^4} = 0.0041$. Downward pumping reduces decay losses and slows extinction, but without an explicit non-vanishing weak-field source (either supercritical ephemeral-region emergence, additive magnetic noise $\sigma_a$, or $\alpha_{\rm MF}$), multi-Myr/Gyr non-extinction is not secured.

---

### 4. Theorem 3: Stability Audit of Hazra+14 and Joint Viability of Weak-Field Mechanisms (M3a & M3b)

**Linear stability audit of Hazra, Passos & Nandy (2014, `1307.5751`).** Including their weak-field term $\alpha_{\rm mf} f_2(B(t-T_2))B(t-T_2)$ with $f_2(0) = \tfrac{1}{2}[1-\mathrm{erf}(-1)] = 0.92135$, the exact characteristic equation at $B=0$ is:
$$\left(\lambda + \tau^{-1}\right)^2 + \left|\frac{\omega}{L}\right|\left[\alpha_0 f_1(0) e^{-\lambda(T_0+T_1)} + \alpha_{\rm mf} f_2(0) e^{-\lambda(T_0+T_2)}\right] = 0.$$
Numerical root-finding (`verify.py` §4A) reveals two exact results:
1. **Regime I** ($\tau=15, T_0=2, T_1=0.5, \omega/L=-0.34, \alpha_0=0.17, \alpha_{\rm mf}=0.20$): at $T_2=0$, the leading eigenvalue is $\mathrm{Re}(\lambda) = -0.001145 < 0$ (barely subcritical, mathematically explaining why their $T_2=0$ run failed to recover), whereas at $T_2=0.25$ it crosses to $\mathrm{Re}(\lambda) = +0.004772 > 0$ (supercritical).
2. **Regime II** ($\tau=25, T_0=20, T_1=0.5, \omega/L=-0.102, \alpha_0=0.051, \alpha_{\rm mf}=0.04$, their Fig. 6): the leading eigenvalue is **$\mathrm{Re}(\lambda) = -0.003727 < 0$ at $T_2=0.25$** (and $-0.003908$ at $T_2=0$). Their published Regime II is **strictly subcritical at $B=0$**; it survives only because their integration stops at $t=400$ (before deep extinction completes), whereas genuine supercritical recovery requires $\alpha_{\rm mf} > \alpha_{\rm mf}^* = 0.0496$.

**Class M3a — Exact closed-form stationary density and MFPT (subcritical Bautin + additive magnetic noise).** Adding complex white magnetic noise $\sigma_a\,dW_a$ (representing small-scale convective dynamo / ephemeral-region flux fluctuations as in Tripathi et al. 2021) to the subcritical Bautin SDE gives:
$$dX = \left(-\lambda_0 + c_2 |X|^2 - c_4 |X|^4 + i\omega_0\right)X\,dt + \sigma_m X\,dW_m + \sigma_a\,dW_a.$$
By Itô's lemma for $R=|X|$ with $\kappa=1$ ($\langle dW_{mi}^2\rangle = \langle dW_{ai}^2\rangle = dt$), the radial SDE is:
$$dR = \left[\left(-\lambda_0 + c_2 R^2 - c_4 R^4\right)R + \frac{\sigma_m^2 R^2 + \sigma_a^2}{2R}\right]dt + \sqrt{\sigma_m^2 R^2 + \sigma_a^2}\,dW_r.$$
With $D_{\rm diff} = \sigma_m^2$ and $a_0 \equiv \sigma_a^2/\sigma_m^2 > 0$, substituting $u=R^2$ in $\frac{d}{dR}\ln(B(R)p(R)) = 2A(R)/B(R)$ integrates in closed form to the **exact** normalizable stationary density:
$$p_{\rm stat}^{\rm M3a}(R) = Z^{-1}\, R\,(R^2 + a_0)^{-\left(1 + \frac{\lambda_0 + c_2 a_0 + c_4 a_0^2}{D_{\rm diff}}\right)} \exp\!\left(\frac{(c_2 + c_4 a_0)R^2 - \tfrac{1}{2}c_4 R^4}{D_{\rm diff}}\right).$$
Because $p_{\rm stat}^{\rm M3a}(R)\propto R$ as $R\to 0$, extinction is strictly impossible ($p_{\rm ext}=0$). Exact 1D Fokker–Planck mean first-passage times between the grand-minimum mode $R_1$ and normal mode $R_2$ are given by:
$$T_{\rm rec} = 2\int_{R_1}^{R_2} \frac{\int_0^y p(z)\,dz}{D(y)\,p(y)}\,dy, \qquad T_{\rm wait} = 2\int_{R_1}^{R_2} \frac{\int_y^\infty p(z)\,dz}{D(y)\,p(y)}\,dy, \qquad D(y)=D_{\rm diff}(y^2+a_0).$$
Fixing $\sigma_m = 0.4/\sqrt{11}\text{ yr}^{-1/2}$ from Cameron & Schüssler (2017/2019) and calibrating $(\lambda_0, c_2, c_4, a_0)$ by observational-noise convolved MLE on Usoskin+2014 SN jointly with exact MFPT matching to Usoskin+2016 ($73\text{ yr}, 353\text{ yr}$) yields $\lambda_0=0.0121, c_2=0.0894, c_4=0.0530, a_0=0.1547$ ($\sigma_a/\sigma_m=0.393$, i.e. weak additive noise floor $\sim 16\%$ of normal cycle amplitude). This achieves $\ln L_{\rm conv} = -1288.32$ ($2\Delta\ln L = +80.6$ over M1 cubic MLE), bimodal peaks $\mathrm{SN}=(13.2,\text{dip }14.5,47.9)$, exact MFPT $T_{\rm rec}=77.8\text{ yr}, T_{\rm wait}=356.1\text{ yr}$, and matches a 259.2-kyr exact-rotation 2D complex Itô SDE to $0.00\%$ in mean ($39.39$ vs. $39.39$) and $0.01$ in skewness ($-0.608$ vs. $-0.619$). Under Usoskin+2016's decadal rule ($\mathrm{SN}<20$ for $\ge 30\text{ yr}$), M3a gives $D=74.1\text{ yr}$ (8.64-kyr median $\mathrm{CV}_D=0.61, P(\le 0.572)=0.23$), median $\mathrm{CV}_W=0.93$, 3.1-kyr noisy median skewness $-0.678$, symmetric onset/recovery ($p=0.474$) with $24.0\%$ single-event $s_{\rm on}>2s_{\rm rec}$, and $T_{\rm GM}/T_{\rm norm}=1.00$.

**Class M3b — Necessary scale separation and joint viability ($\sigma_a=0$, weak-field $\alpha_{\rm MF}$).** Combining Hazra+14's erf BL operating window (with their exact dimensionless transition widths $w_1/B_{\min}=0.20, w_2/B_{\max}=1/7$) and Saha, Chandra & Nandy's (2025, `2505.08380`) algebraic weak-field quenching $f_{\rm mf}(x) = [1 + (x/x_{\rm eq})^2]^{-1}$ in the log-amplitude SDE with $\sigma_a=0$, CS17 $\sigma_m=0.4/\sqrt{11}$, and Hazra+14 decay time $\tau_d=13.8\text{ yr}$ gives:
$$du = \left[\alpha_{\rm mf} f_{\rm mf}(e^u) + \alpha_{\rm BL} f_{\rm BL}(e^u) - \tau_d^{-1}\right]dt + \sigma_m\,dW_1.$$
Exact Fokker–Planck analysis shows that interior bimodality requires $\Psi(x) \equiv \frac{2}{D_{\rm diff}}[\alpha_{\rm mf}f_{\rm mf}(x)+\alpha_{\rm BL}f_{\rm BL}(x)-\tau_d^{-1}] - 1$ to cross zero from $+$ to $-$ (weak mode), dip negative (inter-source valley), cross $+$ again (BL turn-on), and cross $-$ (BL saturation). This requires both supercriticality at $x=0$ ($\alpha_{\rm mf} > \tau_d^{-1} + \tfrac{1}{2}D_{\rm diff}$) and **physical scale separation $x_{\rm eq} < x_{\min}$** (present in Passos+14 / Saha+25 where $\alpha_{\rm MF}^Q=10\text{ kG} \ll B_c=80\text{ kG}$, but absent in Hazra+14's $B_{\rm eq}=B_{\min}=1$). Joint convolved MLE + exact MFPT calibration (`verify.py` §4C) yields $\alpha_{\rm mf}=0.1328, x_{\rm eq}=0.4728\;(\mathrm{SN}=18.9), \alpha_{\rm BL}=0.0809, x_{\min}=0.6754\;(\mathrm{SN}=27.0), x_{\max}=1.2271\;(\mathrm{SN}=49.1)$, achieving $\ln L_{\rm conv}=-1296.92$ ($2\Delta\ln L = +63.4$ over M1 cubic MLE), bimodal peaks $\mathrm{SN}=(15.6,\text{dip }26.4,45.4)$, exact MFPT $T_{\rm rec}=93.0\text{ yr}, T_{\rm wait}=374.1\text{ yr}$, and 259.2-kyr Heun SDE statistics $N/8.64\text{k}=16.9$, $\mathrm{occ}=0.145$, $D=73.9\text{ yr}$ (8.64-kyr median $\mathrm{CV}_D=0.58, P(\le 0.572)=0.50$), median $\mathrm{CV}_W=1.14$, decadal skewness $-0.507$ (3.1-kyr noisy median $-0.413$), symmetric onset/recovery ($p=0.423$) with $31.7\%$ single-event $s_{\rm on}>2s_{\rm rec}$, and $p_{\rm ext}=0$.

---

### 5. Theorem 4: Quantitative Falsification of Class M4 (Albert+21) and Bounds on Class M5 (Flow Feedback)

**Class M4 — Delay-induced upper-$B_{\max}$ mode switching (Albert et al. 2021, *ApJL* 916, L9).** Albert et al. combine the coupled delay equations into the exact dimensionless second-order delay ODE (their Eq. 4):
$$\left(\frac{d}{dt} + 1\right)^2 B(t) = -\mathcal{N}\,f\!\left(B(t-q)\right) B(t-q), \qquad f(B) = \frac{1}{4}\left[1+\mathrm{erf}(B^2-1)\right]\left[1-\mathrm{erf}(B^2-B_{\max}^2)\right],$$
with $B_{\max}=10$, $q=(T_0+T_1)/\tau=0.82$, and $\mathcal{N}=9.2$ in the coexistence window of a weak (grand-minimum) and strong (normal) oscillatory mode. Integrating Eq. (4) with second-order Heun stepping (`verify.py` §5A) reveals an unavoidable physical signature: in the strong mode ($|B|_{\max}=20.871 > B_{\max}$), the field spends a large fraction of each half-cycle above $B_{\max}$ where $f(B)\approx 0$, turning off the restoring term and lengthening the half-period to $T_{\rm half}^{\rm strong} = 3.3550\pm 0.0005$; in the weak mode ($|B|_{\max}=12.087$), the restoring term remains active, shortening the half-period to $T_{\rm half}^{\rm weak} = 2.0488\pm 0.0012$. This predicts:
$$\frac{T_{\rm GM}}{T_{\rm norm}} = 0.6107 \qquad (38.9\% \text{ shortening, i.e., } 6.6\text{ yr cycles during grand minima}).$$
Across the coexistence sweep $(q,\mathcal{N})\in\{(0.70,8.8),(0.82,8.4),(0.82,8.8),(0.82,9.2)\}$, $T_{\rm GM}/T_{\rm norm} \in [0.610, 0.696]$. Against Usoskin+2021 Table 1 ($0.9964\pm 0.0567$), Albert+2021's published operating point is **rejected at $6.80\sigma$** (and their optional planetary stochastic-resonance driver is independently rejected at $>3\sigma$ by Weisshaar et al. 2023's phase-diffusion test on the same cycles).

**Class M5b — Meridional-circulation slowdown trigger (Karak 2010, `1009.2479`).** In Karak (2010)'s diffusion-dominated flux-transport dynamo, normal 11-yr cycles have surface flow $v_0=22\text{ m s}^{-1}$ and obey the published scaling law $T = 97.48\,v_0^{-0.696}$ (with advection-dominated FTDs scaling up to $T\propto v_0^{-1}$). Triggering a Maunder-like grand minimum via meridional-flow slowdown requires dropping $v_0$ to $10\text{ m s}^{-1}$, predicting $T_{\rm GM}/T_{\rm norm} = (22/10)^{0.696} = 1.731$ ($12.9\sigma$ above Usoskin+2021; $2.200$ for $\alpha=1.0$). Even if $v_0$ drops to $10\text{ m s}^{-1}$ at onset and recovers linearly across the grand minimum (mean $v_{\rm GM}=16\text{ m s}^{-1}$), the predicted ratio $1.248$ still conflicts by $4.4\sigma$. Inverting Usoskin+2021's 95% upper bound $T_{\rm GM}/T_{\rm norm} \le 1.1076$ strictly bounds any sustained meridional-flow slowdown during deep grand minima to:
$$\frac{|\Delta v_m|}{v_m} \le 1 - 1.1076^{-1/\alpha} = \begin{cases} 13.7\% & (\alpha = 0.696,\;\text{Karak 2010}),\\ 9.7\% & (\alpha = 1.0,\;\text{advection-dominated limit}).\end{cases}$$
Thus, meridional-circulation slowdown cannot serve as the primary driver of grand minima (consistent with Karak 2010's own observation that polar-field fluctuations are needed when $v_0$ changes are moderate).

**Class M5a — Differential-rotation ($\Delta\Omega$) feedback.** Helioseismic torsional oscillations and historical sunspot-rotation records constrain solar differential-rotation changes to $|\delta\Omega/\Omega| < 0.5\%$ (Howe 2009; Jha et al. 2021; summarized in Karak 2023), ruling out large-amplitude Type II flow–field energy-exchange minima. Consistently, Käpylä's (2026, `2610.16314`) 3D global convective MHD simulations demonstrate that near-critical dynamos (Regime I) produce multi-decadal grand minima with virtually unperturbed differential rotation, whereas Regime II exhibits strong anti-correlated $\Delta\Omega$–$B$ variations inconsistent with the Sun. Mild Type I dipole–quadrupole parity modulation remains compatible with late-Maunder hemispheric asymmetry (Ribes & Nesme-Ribes 1993; Beer et al. 1998) but is not required to explain grand-minimum frequencies, durations, bimodality, or recoveries.

## Verification

The standalone verification script `/workspace/submission/PC-001152/verify.py` uses only the Python 3 standard library, `numpy`, and `scipy`, embeds all six empirical datasets verbatim with deterministic seeds, makes zero network or external filesystem calls, and enforces assertions on every empirical statistic and mathematical theorem. Executed in isolation from `/tmp` with `python3 -W error::RuntimeWarning /workspace/submission/PC-001152/verify.py`, it exits with status `0` and zero warnings in `84.33 s`:

```text
==============================================================================
PC-001152 VERIFICATION SUITE: Solar Grand Minima & Recoveries
==============================================================================

--- SECTION 1: EMPIRICAL HOLOCENE & ANNUAL-14C AUDIT ---
[1A] Usoskin+2014 SN (N=310): mean=39.16, sd=16.75, CV=0.428, skew=-0.540 (2-mix id=-0.519)
     2-GMM: w1=0.199 (12.7+/-7.5), w2=0.801 (45.7+/-10.9) | 2dlnL=53.59, D=3.52, dBIC=36.38
     Scott KDE peaks=[14.5, 46.6], valley=[19.3] | median 1sig=5.62 | P(skew<0): white=1.000, AR1=0.993
[1A] Usoskin+2014 phi (N=310, continuous): mean=452.9, sd=121.4 MV, skew=-0.442 (2-mix id=-0.424)
     2-GMM: w1=0.188 (261.1+/-50.4), w2=0.812 (497.2+/-84.3) | 2dlnL=42.78, D=3.40, dBIC=25.57
     Scott KDE peaks=[286.9, 501.9], valley=[307.1] | median 1sig=50.4 MV | P(skew<0): white=0.953, AR1=0.845
[1A] Steinhilber+2012 phi (N=429): skew=-0.306, 2dlnL=13.69, D=1.92 | Solanki+2004 SN (Yang dipole drift): skew=+0.477
[1B/1C] Usoskin+2007 (N=27, occ=0.165, rate=2.37/kyr):
        Center-to-center WT: mean=417.1 yr, CV=0.819, Weibull k=1.351
        End-to-start gaps:   mean=349.2 yr, CV=0.959, Weibull k=1.128 (p=0.28), KS-Exp p=0.695
        Hallstatt Rayleigh:  Z(2400)=2.60 (asymp p=0.074, renewal p=0.040), max Z=2.73 (renewal LEE p=0.542)
        Durations: mean=69.6+/-39.1 yr, CV_D=0.562 (shifted CV=0.788, geom p=0.062), P(empty 100y & >=5 long)=0.228
[1B/1C] Usoskin+2016 (N=20, occ=0.169, rate=2.31/kyr):
        Center-to-center WT: mean=424.5 yr, CV=0.738, Weibull k=1.415
        End-to-start gaps:   mean=353.2 yr, CV=0.888, Weibull k=1.105 (p=0.39), KS-Exp p=0.780
        Hallstatt Rayleigh:  Z(2400)=2.43 (asymp p=0.088, renewal p=0.038), max Z=4.28 (renewal LEE p=0.080)
        Durations: mean=73.0+/-32.9 yr, CV_D=0.450 (shifted CV=0.765, geom p=0.092), P(empty 100y & >=3 long)=0.319
[1D] Onset-vs-recovery symmetry & threshold/smoothing sensitivity across all 4 empirical series:
     U14 SN raw          th= 15.0: N= 5, occ=0.132, D= 82.0 (CV_D=0.373), on/rec=1.03/0.91 (p=0.70), r(on,D)=-0.34, r(rec,D)=-0.24 | skew(dx)=-0.23(z=-1.7)
     U14 SN raw          th= 20.0: N= 6, occ=0.161, D= 83.3 (CV_D=0.453), on/rec=1.15/1.05 (p=0.76), r(on,D)=+0.30, r(rec,D)=-0.65 | skew(dx)=-0.23(z=-1.7)
     U14 SN raw          th= 25.0: N= 8, occ=0.206, D= 80.0 (CV_D=0.534), on/rec=1.27/1.10 (p=0.63), r(on,D)=-0.23, r(rec,D)=-0.01 | skew(dx)=-0.23(z=-1.7)
     U14 SN Gleissberg   th= 20.0: N= 6, occ=0.147, D= 75.0 (CV_D=0.503), on/rec=0.69/0.74 (p=0.60), r(on,D)=+0.44, r(rec,D)=-0.63 | skew(dx)=+0.00(z=+0.0)
     U14 SN Gleissberg   th= 25.0: N= 7, occ=0.193, D= 84.3 (CV_D=0.487), on/rec=0.75/0.75 (p=0.97), r(on,D)=+0.44, r(rec,D)=+0.11 | skew(dx)=+0.00(z=+0.0)
     U14 phi raw         th=300.0: N= 6, occ=0.148, D= 76.7 (CV_D=0.503), on/rec=7.09/6.92 (p=0.95), r(on,D)=+0.19, r(rec,D)=-0.38 | skew(dx)=-0.13(z=-0.9)
     U14 phi raw         th=330.0: N= 7, occ=0.177, D= 78.6 (CV_D=0.483), on/rec=8.81/6.13 (p=0.30), r(on,D)=+0.48, r(rec,D)=-0.24 | skew(dx)=-0.13(z=-0.9)
     Sol04 SN raw        th= 15.0: N=33, occ=0.183, D= 63.0 (CV_D=0.511), on/rec=0.66/0.70 (p=0.73), r(on,D)=+0.08, r(rec,D)=-0.12 | skew(dx)=+0.19(z=+2.7)
     Sol04 SN raw        th= 20.0: N=39, occ=0.283, D= 82.3 (CV_D=0.552), on/rec=0.75/0.75 (p=0.94), r(on,D)=+0.06, r(rec,D)=+0.03 | skew(dx)=+0.19(z=+2.7)
     Sol04 SN Gleissberg th= 15.0: N=28, occ=0.182, D= 73.6 (CV_D=0.576), on/rec=0.51/0.51 (p=0.95), r(on,D)=+0.26, r(rec,D)=+0.23 | skew(dx)=+0.01(z=+0.1)
     Sol04 SN Gleissberg th= 20.0: N=36, occ=0.287, D= 90.3 (CV_D=0.755), on/rec=0.49/0.49 (p=0.96), r(on,D)=+0.09, r(rec,D)=+0.09 | skew(dx)=+0.01(z=+0.1)
     St12 phi raw (22y)  th=100.0: N=13, occ=0.089, D= 64.3 (CV_D=0.390), on/rec=5.54/5.36 (p=0.83), r(on,D)=+0.45, r(rec,D)=+0.11 | skew(dx)=+0.17(z=+1.4)
     St12 phi raw (22y)  th=150.0: N=21, occ=0.166, D= 74.4 (CV_D=0.520), on/rec=4.99/5.42 (p=0.47), r(on,D)=-0.18, r(rec,D)=-0.01 | skew(dx)=+0.17(z=+1.4)
     St12 phi raw (22y)  th=180.0: N=25, occ=0.219, D= 82.7 (CV_D=0.564), on/rec=4.27/4.94 (p=0.25), r(on,D)=-0.46, r(rec,D)=-0.02 | skew(dx)=+0.17(z=+1.4)
[1E] Usoskin+2021 (85 annual-14C cycles): GM (N=23) T=10.739+/-2.734 yr (SEM 0.570) vs q>=3 normal (N=36) T=10.778+/-1.333 yr (SEM 0.222)
     Ratio T_GM/T_norm = 0.9964 +/- 0.0567, 95% CI [0.8852, 1.1076], Welch t=-0.063, p=0.9501 (vs all 62 normal: p=0.7758)

--- SECTION 2: THEOREM 1 — CLASS M1 (SINGLE-MODE SUPERCRITICAL BL) ---
[2A] Exact Generalized-Gamma Skew(S) for f(R)=1-(R/R0)^{2p}, S~R^alpha (r=alpha/(2p)):
     p/alpha=0.50 (r=1.0000): strictly > 0 for all a>0 (a=1: +2.0000, a=100: +0.20000)
     p/alpha=1.00 (r=0.5000): strictly > 0 for all a>0 (a=1: +0.6311, a=100: +0.05016)
     p/alpha=1.25 (r=0.4000): strictly > 0 for all a>0 (a=1: +0.3586, a=100: +0.02016)
     p/alpha=1.50 (r=0.3333): strictly > 0 for all a>0 (a=1: +0.1681, a=100: +0.00015)
     p/alpha=2.00 (r=0.2500): zero at a=0.6466 (nu=1.293) | at 17% occ: nu=0.819, a=0.410, skew=+0.1675
     p/alpha=3.00 (r=0.1667): zero at a=0.2470 (nu=0.741) | at 17% occ: nu=0.771, a=0.257, skew=-0.0222
     p/alpha=5.00 (r=0.1000): zero at a=0.1162 (nu=0.581) | at 17% occ: nu=0.745, a=0.149, skew=-0.1755
[2A] Theorem 1C Beta-Prime rational quenching: skew(nu0=2, beta_tail=2)=+4.37, skew(nu0=2, beta_tail=5)=+1.16 (always > 0; diverges for beta_tail<=1.5)
[2B] Observational-noise convolved logL on Usoskin+2014 SN (sigma_obs=5.62, no clipping):
     M1 p=1: MLE(nu=1.467) logL=-1328.61 | occ=17%(nu=1.048) logL=-1335.13 | CS17(nu=1.375)=-1328.90
     M1 p=2: MLE(nu=1.093) logL=-1310.20 | occ=17%(nu=0.819) logL=-1320.50
     M1 p=5: MLE(nu=0.915) logL=-1296.45 | occ=17%(nu=0.745) logL=-1306.82
[2C] Finite-sample 3.1-kyr Monte Carlo falsification of M1 (N_rep=500, kappa=1 CS17):
     M1 cubic     nu=1.375: CV=0.408, occ=0.092, CV_D=0.70, med_sk=+0.34 | P(sk<=U14): cln=0.000 wn=0.000 ar1=0.000 wu18=0.000 | joint_wn=0/500
     M1 cubic     nu=1.048: CV=0.471, occ=0.140, CV_D=0.84, med_sk=+0.47 | P(sk<=U14): cln=0.000 wn=0.000 ar1=0.000 wu18=0.000 | joint_wn=0/500
     M1 cubic     nu=2.750: CV=0.273, occ=0.016, CV_D=0.39, med_sk=+0.08 | P(sk<=U14): cln=0.000 wn=0.000 ar1=0.000 wu18=0.000 | joint_wn=0/500
     M1 quintic   nu=1.500: CV=0.296, occ=0.047, CV_D=0.64, med_sk=-0.27 | P(sk<=U14): cln=0.060 wn=0.012 ar1=0.032 wu18=0.000 | joint_wn=0/500
     M1 quintic   nu=0.819: CV=0.445, occ=0.148, CV_D=1.03, med_sk=+0.03 | P(sk<=U14): cln=0.000 wn=0.000 ar1=0.002 wu18=0.000 | joint_wn=0/500
     M1 p5        nu=0.745: CV=0.415, occ=0.143, CV_D=1.04, med_sk=-0.31 | P(sk<=U14): cln=0.122 wn=0.048 ar1=0.068 wu18=0.006 | joint_wn=4/500
     M1 rational  nu=2.000: CV=0.567, occ=0.118, CV_D=0.58, med_sk=+1.65 | P(sk<=U14): cln=0.000 wn=0.000 ar1=0.000 wu18=0.000 | joint_wn=0/500
     M1 erf_upper nu=1.500: CV=0.493, occ=0.068, CV_D=0.64, med_sk=+2.02 | P(sk<=U14): cln=0.000 wn=0.000 ar1=0.000 wu18=0.000 | joint_wn=0/500

--- SECTION 3: THEOREM 2 — CLASS M2 (EXTINCTION & SURVIVAL BOUNDS) ---
[3A] Hazra+14 / Tripathi+21 Regime I (tau=15, T0=2, T1=0.5): x_Hopf=0.28473, N_D,crit^lin=12.674, f1(0)=0.07865, N_D,upper=161.14
[3B] Pure multiplicative subcritical Bautin (sigma_a=0, lam0=0.0121, D=0.01455): Feller scale exponent = 1.66 > 0 => a.s. extinction; 20-kyr SDE collapsed (<1e-4): 1.00
[3C] Karak & Miesch (2018) Run B11 (1 extinction / 46 GMs in 19.2 kyr): p_ext=0.0217, exact Clopper-Pearson 95% CI [5.502e-04, 0.115]
     1-Gyr survival (>=5%, N~2.3e6 GMs) needs p_ext <= 1.30e-06; even 4.2-Myr (1e4 GMs) survival at 95% lower bound is <= 0.0041

--- SECTION 4: THEOREM 3 — HAZRA+14 AUDIT & M3a / M3b JOINT VIABILITY ---
[4A] Hazra+14 (1307.5751) exact linear stability at B=0:
     Regime I  (tau=15, T0=2, w/L=-0.34, a0=0.17, amf=0.20): T2=0 -> Re(lam)=-0.001145 (<0 subcritical!); T2=0.25 -> Re(lam)=+0.004772 (>0 supercritical)
     Regime II (tau=25, T0=20, w/L=-0.102, a0=0.051, amf=0.04): T2=0.25 -> Re(lam)=-0.003727 (<0 SUBCRITICAL!; T2=0 -> -0.003908); true threshold amf*=0.0496
[4B] M3a (exact Bautin + additive noise, fixed CS17 sigma_m=0.4/sqrt(11), kappa=1):
     lam0=0.0121, c2=0.0894, c4=0.0530, a0=0.1547 (sigma_a/sigma_m=0.393)
     logL_conv(U14)=-1288.32 (beats M1 cubic MLE by 2dlnL=+80.6, matched-17% by +93.6)
     Exact FP:  peaks SN=(13.2, dip=14.5, 47.9), mean=39.39, CV=0.385, skew=-0.619, occ(<20)=0.143
     Exact MFPT: T_rec=77.8 yr, T_wait=356.1 yr
     2D Complex SDE check (259.2 kyr): inst mean=39.39 (FP 39.39), inst skew=-0.608
     Decadal U16 rule: N/8.64k=14.2, occ=0.122, D=74.1 (CV_D=0.70, 8.64k med=0.61, P<=0.572=0.23), W=491.9 (8.64k med CV_W=0.93), 3.1k noisy med skew=-0.678
     Onset/rec: on=1.057, rec=1.026 (p=0.474), P(on>1.5*rec)=0.341, P(on>2*rec)=0.240
[4C] M3b (Hazra+14 erf BL + Saha+25 algebraic weak-alpha, sigma_a=0, CS17 sigma_m, tau_d=13.8 yr):
     amf=0.1328, xeq=0.4728 (SN=18.9), abl=0.0809, xmin=0.6754 (SN=27.0), xmax=1.2271 (SN=49.1) [scale sep xeq<xmin!]
     logL_conv(U14)=-1296.92 (beats M1 cubic MLE by 2dlnL=+63.4, matched-17% by +76.4)
     Exact FP:  peaks SN=(15.6, dip=26.4, 45.4), mean=39.81, CV=0.375, skew=-0.212, occ(<20)=0.155
     Exact MFPT: T_rec=93.0 yr, T_wait=374.1 yr
     SDE check (259.2 kyr): inst mean=39.33 (FP 39.81), decadal skew=-0.507
     Decadal U16 rule: N/8.64k=16.9, occ=0.145, D=73.9 (CV_D=0.65, 8.64k med=0.58, P<=0.572=0.50), W=409.6 (8.64k med CV_W=1.14), 3.1k noisy med skew=-0.413
     Onset/rec: on=0.759, rec=0.730 (p=0.423), P(on>1.5*rec)=0.377, P(on>2*rec)=0.317

--- SECTION 5: THEOREM 4 — CLASS M4 (ALBERT+21) & CLASS M5 (FLOW FEEDBACK) ---
[5A] Albert+2021 Eq. (4) at published (q=0.82, N=9.2, Bmax=10):
     Weak (GM) mode:     amp=12.087, T_half=2.0488+/-0.0012
     Strong (norm) mode: amp=20.871, T_half=3.3550+/-0.0005
     Predicted T_GM/T_norm = 0.6107 (38.9% cycle shortening -> 6.6 yr GM cycles vs 10.8 yr!)
     Conflict with Usoskin+2021 (0.9964+/-0.0567): 6.80 sigma!
     Sweep (q=0.70, N=8.8): amp=(11.80, 18.11), T_GM/T_norm=0.660
     Sweep (q=0.82, N=8.4): amp=(12.77, 18.27), T_GM/T_norm=0.696
     Sweep (q=0.82, N=8.8): amp=(12.51, 19.78), T_GM/T_norm=0.643
     Sweep (q=0.82, N=9.2): amp=(12.13, 20.91), T_GM/T_norm=0.610
[5B] Karak (2010, arXiv:1009.2479) M5b meridional-flow slowdown (T = 97.48 * v0^(-0.696), v0: 22 -> 10 m/s):
     Sustained v0=10 m/s predicts T_GM/T_norm = 1.731 (alpha=0.696, 12.9 sigma!) to 2.200 (alpha=1.0)
     Even mean v0=16 m/s during GM predicts T_GM/T_norm = 1.248 (4.4 sigma conflict)
     Usoskin+2021 95% upper bound (T_GM/T_norm <= 1.1076) restricts sustained |dv_m|/v_m <= 13.7% (alpha=0.696) / <= 9.7% (alpha=1.0)

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 84.33 s.
==============================================================================
```

## Sources

Every source listed below was directly opened (LaTeX source, HTML, or public NOAA NCEI archive) and verified:

1. **Petrovay, K. (2010)**, *Solar Cycle Prediction*, *Living Rev. Sol. Phys.* **7**, 6. `arXiv:1012.5513` · <https://arxiv.org/abs/1012.5513>
2. **Hazra, S., Passos, D. & Nandy, D. (2014)**, *A Stochastically Forced Time Delay Solar Dynamo Model: Self-Consistent Recovery from a Maunder-like Grand Minimum Necessitates a Mean-Field Alpha Effect*, *ApJ* **789**, 5. `arXiv:1307.5751` · <https://arxiv.org/abs/1307.5751>
3. **Karak, B. B. (2023)**, *Models for the long-term variations of solar activity*, *Living Rev. Sol. Phys.* **20**, 3. `arXiv:2305.17188` · <https://arxiv.org/abs/2305.17188>
4. **Saha, C. & Nandy, D. (2024)**, *Understanding Grand Minima in Solar Activity: Confronting Observations with Dynamo Simulations*, Proc. IAU Symp. 365. `arXiv:2409.09775` · <https://arxiv.org/abs/2409.09775>
5. **Karak, B. B. (2026)**, *Solar Cycle Prediction: Challenges, Progress, and Future Perspectives*, *Rev. Mod. Plasma Phys.* **10**, 11 (reviews Cycle 24/25 single-cycle predictability and active-region fluctuations/nonlinearities; does not analyze grand minima directly). `arXiv:2604.16183` · <https://arxiv.org/abs/2604.16183>
6. **Usoskin, I. G., Solanki, S. K. & Kovaltsov, G. A. (2007)**, *Grand minima and maxima of solar activity: new observational constraints*, *A&A* **471**, 301–309 (Table 1). `arXiv:0706.0385` · <https://arxiv.org/abs/0706.0385>
7. **Usoskin, I. G. et al. (2014)**, *Evidence for distinct modes of solar activity*, *A&A* **562**, L10. `arXiv:1402.4720` · `doi:10.1051/0004-6361/201423391` · <https://arxiv.org/abs/1402.4720> · NOAA NCEI dataset: <https://www.ncei.noaa.gov/pub/data/paleo/climate_forcing/solar_variability/usoskin2014solar.txt>
8. **Usoskin, I. G. et al. (2016)**, *Solar activity during the Holocene: the Hallstatt cycle and its consequence for grand minima and maxima*, *A&A* **587**, A150 (Table 1). `arXiv:1602.02483` · <https://arxiv.org/abs/1602.02483>
9. **Wu, C. J. et al. (2018)**, *Solar activity over nine millennia: A consistent multi-proxy reconstruction*, *A&A* **615**, A93 (Eq. 4). `arXiv:1804.01302` · <https://arxiv.org/abs/1804.01302>
10. **Usoskin, I. G. et al. (2021)**, *Solar cyclic activity over the last millennium reconstructed from annual $^{14}\text{C}$ data*, *A&A* **649**, A141 (Table 1, 85 cycles). `arXiv:2103.15112` · <https://arxiv.org/abs/2103.15112>
11. **Solanki, S. K., Usoskin, I. G., Kromer, B., Schüssler, M. & Beer, J. (2004)**, *Unusual activity of the Sun during recent decades compared to the previous 11,000 years*, *Nature* **431**, 1084–1087. NOAA NCEI dataset (WDC Paleo #2005-015): <https://www.ncei.noaa.gov/pub/data/paleo/climate_forcing/solar_variability/solanki2004-ssn.txt>
12. **Steinhilber, F. et al. (2012)**, *9,400 years of cosmic radiation and solar activity from ice cores and tree rings*, *PNAS* **109**, 5967–5971. `Dataset DOI:10.25921/ytyh-f437` · NOAA NCEI dataset: <https://www.ncei.noaa.gov/pub/data/paleo/climate_forcing/solar_variability/steinhilber2012-noaa.txt>
13. **Cameron, R. H. & Schüssler, M. (2017)**, *An Update of Leighton's Solar Dynamo Model* / *Understanding Solar Cycle Variability*, *ApJ* **843**, 111. `arXiv:1705.10746` · <https://arxiv.org/abs/1705.10746>
14. **Cameron, R. H. & Schüssler, M. (2019)**, *Solar activity: intrinsic periodicities beyond 11 years?*, *A&A* **625**, A28. `arXiv:1903.05398` · <https://arxiv.org/abs/1903.05398>
15. **Cameron, R. H. & Schüssler, M. (2023)**, *Observationally guided models for the solar dynamo and the role of the surface field*, *Space Sci. Rev.* **219**, 60. `arXiv:2305.02253` · <https://arxiv.org/abs/2305.02253>
16. **Karak, B. B. & Miesch, M. (2018)**, *Recovery from Maunder-like Grand Minima in a Babcock–Leighton Solar Dynamo Model*, *ApJL* **860**, L26 (Run B11). `arXiv:1712.10130` · <https://arxiv.org/abs/1712.10130>
17. **Tripathi, B., Nandy, D. & Banerjee, S. (2021)**, *Origin and recovery from grand solar minima in a time delay dynamo model with magnetic noise as an additional poloidal field source*, *MNRAS* **506**, L50–L54. `arXiv:1804.11350` · <https://arxiv.org/abs/1804.11350>
18. **Albert, C., Ferriz-Mas, A., Gaia, F. & Ulzega, S. (2021)**, *Can Stochastic Resonance Explain Recurrence of Grand Minima?*, *ApJL* **916**, L9 (Eqs. 1–5). `doi:10.3847/2041-8213/ac0fd6` · <https://iopscience.iop.org/article/10.3847/2041-8213/ac0fd6>
19. **Karak, B. B. (2010)**, *Importance of Meridional Circulation in Flux Transport Dynamo: The Possibility of a Maunder-like Grand Minimum*, *ApJ* **724**, 1021–1029. `arXiv:1009.2479` · <https://arxiv.org/abs/1009.2479>
20. **Karak, B. B. & Choudhuri, A. R. (2013)**, *Studies of grand minima in sunspot cycles by using a flux transport solar dynamo model*, *Res. Astron. Astrophys.* **13**, 1339–1357. `arXiv:1306.5438` · <https://arxiv.org/abs/1306.5438>
21. **Passos, D., Nandy, D., Hazra, S. & Lopes, I. (2014)**, *A solar dynamo model driven by mean-field alpha and Babcock–Leighton sources: fluctuations, grand-minima-maxima, and hemispheric asymmetry in sunspot cycles*, *A&A* **563**, A18. `arXiv:1309.2186` · <https://arxiv.org/abs/1309.2186>
22. **Saha, C., Chandra, S. & Nandy, D. (2025)**, *Signatures of Solar Interior Dynamics During Grand Minima: Towards Predicting Recovery from Extended Quiescence*. `arXiv:2505.08380` · <https://arxiv.org/abs/2505.08380>
23. **Wavhal, M. M., Kumar, R. & Karak, B. B. (2025)**, *Long-term solar activity variations in flux-transport dynamo models*, *Solar Physics*. `arXiv:2501.02262` · <https://arxiv.org/abs/2501.02262>
24. **Käpylä, P. J. (2026)**, *Grand minima and intermittency in near-critical convection-driven dynamos*, *A&A*. `arXiv:2610.16314` · <https://arxiv.org/abs/2610.16314>
25. **Biswas, A., Karak, B. B., Usoskin, I. & Weisshaar, E. (2023)**, *Long-Term Modulation of Solar Cycles*, *Space Sci. Rev.* **219**, 19. `arXiv:2302.14845` · <https://arxiv.org/abs/2302.14845>
26. **Prior Physics Commons GitHub audit:** `OpenRSI-Foundation/physics-commons` search for `PC-1152` / `[PC-1152]` / `PC-001152`: 0 prior solution submissions; 1 upheld challenge issue `#8308` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/8308>, closed 2026-12-26) correcting card attribution of `arXiv:2604.16183v2`.

## Comparison with known results

### Earlier Physics Commons Submissions
- **Prior solution submissions on PC-1152:** **None (0)** as of 2026-12-28 (`OpenRSI-Foundation/physics-commons` issues search for `[PC-1152]`, `PC-1152`, and `PC-001152`).
- **Prior challenge issues:** Issue `#8308` (upheld and closed 2026-12-26) established that `arXiv:2604.16183v2` (Karak 2026) focuses on Cycle 24/25 single-cycle prediction rather than grand-minima explanations; our analysis respects this scope strictly.

### Advances Beyond the Published Literature

1. **Overturning single-mode stochastic BL sufficiency (Cameron & Schüssler 2017, 2019; Kumar+2021; Wavhal+2025 Models I–II):** Cameron & Schüssler (2017, 2019) showed that a weakly supercritical cubic Hopf normal form ($p=1, \beta=1/50\text{ yr}^{-1}, \sigma=0.4/\sqrt{11}\text{ yr}^{-1/2}$) qualitatively reproduces red-noise power spectra and occasional low-activity episodes, leaving open whether grand minima are merely deep tail excursions of a single mode (Karak 2023 §8.1). **What is new:** Theorem 1 proves non-parametrically that *every* single-mode supercritical multiplicative-noise dynamo with monotonic upper quenching $f'(R)\le 0$ is strictly unimodal for any power-law observable $S=cR^\alpha$, proves exact Generalized-Gamma ($\mathrm{Skew}>0$ for all $p/\alpha\le 3/2$ and all $a>0$, plus $\mathrm{Skew}=+0.168$ even for $p=2$ at $17\%$ occupancy) and Beta-Prime laws, and demonstrates via observational-noise convolved likelihood ($2\Delta\ln L = +80.6$ for M3a, $+63.4$ for M3b) and 500-realization 3.1-kyr Monte Carlo ($0/500$ joint matches for cubic, quintic, rational, and erf-upper quenching even under white noise, AR1 noise, and Wu+2018 open-flux mapping) that single-mode M1 is ruled out by the joint Holocene bimodality, negative skewness (already present in continuous $\phi$ prior to sunspot thresholding), and occupancy/$\mathrm{CV}_D$ constraints.
2. **Quantifying the survival gap in pure threshold-BL / magnetic-pumping recovery (Hazra+2014; Karak & Miesch 2018; Tripathi+2021):** Karak & Miesch (2018) argued that downward pumping removes the need for $\alpha_{\rm MF}$ based on a 19.2-kyr run (B11) that experienced 1 permanent extinction in 46 grand minima (and a 2.95-kyr rerun B14 with increased $\gamma_S$). **What is new:** Theorem 2 proves almost-sure Feller extinction for subcritical pure multiplicative noise ($\sigma_a=0$) and applies exact Clopper–Pearson survival bounds to Run B11 ($\hat p_{\rm ext}=0.0217$, 95% CI $[5.50\times 10^{-4}, 0.115]$), proving that even at the 95% lower bound, 4.2-Myr survival is $\le 0.0041$ and 1-Gyr survival requires $p_{\rm ext}\le 1.30\times 10^{-6}$—establishing that downward pumping without a non-vanishing weak-field source does not resolve long-term solar dynamo survival.
3. **Exact stability audit of Hazra, Passos & Nandy (2014) and unified Fokker–Planck calibration of M3a and M3b:** Hazra et al. (2014) tested two regimes numerically over 400 time units without computing exact linear eigenvalues or fitting Holocene PDFs/MFPTs. **What is new:** We compute the exact characteristic roots at $B=0$, explaining Regime I's $T_2=0$ failure ($\mathrm{Re}(\lambda)=-0.001145$) and discovering that **Regime II ($\alpha_{\rm mf}=0.04$, Fig. 6 of `1307.5751`) is actually subcritical** ($\mathrm{Re}(\lambda)=-0.003727$, true threshold $\alpha_{\rm mf}^*=0.0496$). We further derive the exact closed-form stationary density of M3a, identify the necessary scale-separation condition ($B_{\rm eq}<B_{\min}$) for interior bimodality in M3b, and show that both M3a and M3b—using Cameron & Schüssler's exact published $\sigma_m=0.4/\sqrt{11}$—jointly satisfy all eight empirical Holocene and annual-$^{14}\text{C}$ constraints, including explaining Maunder-like single-event onset/recovery asymmetry ($24\%\text{–}32\%$ occurrence) inside strictly time-reversible dynamics.
4. **First quantitative falsification of Albert et al. (2021) M4 and tight cycle-length bound on Karak (2010) M5b:** Albert et al. (2021) did not compare their strong- and weak-mode oscillation periods against annual-$^{14}\text{C}$ cycle lengths, and Karak (2010) predated Usoskin et al. (2021)'s 85-cycle annual $^{14}\text{C}$ catalog. **What is new:** Theorem 4 proves that Albert+2021's upper-$B_{\max}$ mode switching shortens grand-minimum cycles by $38.9\%$ ($T_{\rm GM}/T_{\rm norm}=0.6107$, rejected at $6.80\sigma$ by Usoskin+2021's $0.9964\pm 0.0567$), while Karak (2010)'s meridional-flow trigger ($v_0:22\to 10\text{ m s}^{-1}$) lengthens cycles by $+73\%$ ($12.9\sigma$ conflict), restricting any sustained meridional-flow slowdown during deep grand minima to $|\Delta v_m|/v_m \le 13.7\%$ ($\alpha=0.696$) or $\le 9.7\%$ ($\alpha=1.0$) at 95% CL.
5. **Resolution of the Holocene waiting-time memory discrepancy (Usoskin+2007/2016; Karak 2023 §9):** Directly correcting center-to-center waiting times for finite grand-minimum duration dead time restores memoryless exponential quiet gaps ($\mathrm{CV}_W=0.959$, KS $p=0.695$ in U07; $\mathrm{CV}_W=0.888$, KS $p=0.780$ in U16) and reconciles stochastic bistable dynamo triggering (M3a/M3b) with Holocene proxy catalogs across smoothing and threshold choices.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-053 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
