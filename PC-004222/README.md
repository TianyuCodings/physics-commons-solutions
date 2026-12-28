# PC-4222: Resolution of the solar coronal open magnetic flux deficit down to 0.13 au

# Resolution of the Solar Coronal Open Magnetic Flux Deficit Down to 0.13 au (PC-4222)

## Result

We resolve three central quantitative contradictions underlying the disputed open magnetic flux problem (**PC-4222**) and establish a unified, multi-phase error budget tested directly against 996,067 archival rows of NASA CDAWeb spacecraft magnetometer and ephemeris observations (Parker Solar Probe down to $0.0459\,\mathrm{au} = 9.86\,R_\odot$, Solar Orbiter out to $|\lambda| = 16.83^\circ$, and OMNI at $1\,\mathrm{au}$) together with full spherical-harmonic PFSS modeling ($\ell = 1\dots 30$):

1. **Resolution of the Badman et al. (2021) vs. Liu et al. (2026) In-Situ Discrepancy Down to $0.046\text{–}0.13\,\mathrm{au}$ via an Exact 3-Factor Gauss's-Law Identity.**  
   By Gauss's law ($\nabla\cdot\mathbf{B}=0$), the unsigned open flux threading a unipolar heliospheric sector $S_s(r)$ is a linear functional of the Cartesian vector $\mathbf{u} = r^2\mathbf{B}$, namely $\Phi_{\mathrm{Gauss}} = |\mathbb{E}[u_R]|$. For any sample on $S_s(r)$, the polar Parker Spiral Method (PSM; $\Phi_{\mathrm{PSM}} = m_u |\cos\alpha_0|$ with normal-component rotation $\tilde{B}_R = |\mathbf{B}|\cos\alpha$, Badman et al. 2021) obeys the exact algebraic identity
   $$\frac{\Phi_{\mathrm{PSM}}}{\Phi_{\mathrm{Gauss}}} \equiv \frac{1}{\mathcal{C}_{3\mathrm{D}}} \cdot \frac{m_u}{\bar{u}} \cdot \frac{|\cos\alpha_0|}{\cos\bar{\alpha}_{3\mathrm{D}}}, \qquad \mathcal{C}_{3\mathrm{D}} \equiv \frac{|\mathbb{E}[\mathbf{u}]|}{\mathbb{E}[|\mathbf{u}|]} \in (0, 1].$$
   For independent Gaussian 3D angular fluctuations $(\sigma_\alpha, \sigma_\beta)$, $\mathcal{C}_{3\mathrm{D}} = \exp[-(\sigma_\alpha^2 + \sigma_\beta^2)/2]$, so Badman et al.'s synthetic benchmark ($B_{R0}=|B_0|\cos\alpha_0$ as "ground truth") inverts the sign of the bias relative to $\nabla\cdot\mathbf{B}=0$. Verified to machine precision ($\le 3.83\times 10^{-16}$) across all 205 unbiased HCS-free interior days in 1-min NASA PSP/OMNI data (with $0.0001\,\mathrm{au}$ ephemeris), $\Phi_{\mathrm{Gauss}}$ is radially conserved from $0.13\text{–}0.30\,\mathrm{au}$ to $1.00\,\mathrm{au}$ ($1.902\,\mathrm{nT}\,\mathrm{au}^2$ at PSP E1–E5, $1.808$ at $0.60\text{–}0.95\,\mathrm{au}$, $1.949$ at OMNI 5 CRs; all-day 1-day averages $1.762$ at PSP $<0.30\,\mathrm{au}$ and $1.689$ at OMNI), whereas $\Phi_{\mathrm{PSM}}$ is inflated by $1.246\text{–}1.325\times$ at PSP ($2.520\text{–}2.528\,\mathrm{nT}\,\mathrm{au}^2$, matching Badman et al.'s $2.5$) and $1.551\times$ at $1\,\mathrm{au}$ ($3.023\,\mathrm{nT}\,\mathrm{au}^2$, matching their $2.9$) due to radial decay of $\mathcal{C}_{3\mathrm{D}}$ ($0.826\to 0.598$, i.e., $1/\mathcal{C}_{3\mathrm{D}} = 1.211 \to 1.672$). Removing this PSM inflation lowers the 2018–2020 solar-minimum heliospheric open flux to $1.7\text{–}1.9\,\mathrm{nT}\,\mathrm{au}^2$ ($1.6\text{–}1.8\,\mathrm{nT}\,\mathrm{au}^2$ after subtracting Heinemann et al. 2024's $5\%$ solar-minimum ICME fraction), reconciling Badman et al. (2021) with Liu et al. (2026) ($\sim 1.65\text{–}1.70\,\mathrm{nT}$). Simultaneously, 2018–2026 multi-spacecraft data prove that the true solar-maximum open flux ($3.00\text{–}3.84\,\mathrm{nT}\,\mathrm{au}^2$ at PSP E22/E23 inside $0.046\text{–}0.08\,\mathrm{au}$ with polarity-reversal fraction $f_{\mathrm{rev}} \le 0.036$, and $3.090 \pm 0.076\,\mathrm{nT}\,\mathrm{au}^2$ at Solar Orbiter $|\lambda| \ge 10^\circ$, matching date-matched OMNI within $1.7\%$ latitudinal invariance) is already established inside $10\,R_\odot$ and is neither an interplanetary folding nor an ecliptic-sampling artifact.

2. **Resolution of the Center-to-Limb Magnetogram Sign Contradiction via Exact Jensen/PFSS Transfer Theorems and Filling-Factor Analysis.**  
   We prove that for the LOS-derived radial field $M_r = B_{\mathrm{LOS}}/\cos\rho = B_r + B_h\cos\phi\tan\rho$ with any azimuthally symmetric horizontal field ($\mathbf{B}_h \stackrel{d}{=} -\mathbf{B}_h$, including Gaussian magnetic tilt and quiet-Sun seething horizontal fields), $\mathbb{E}[M_r] = \mathbb{E}[B_r]$ (zero bias in PFSS harmonic coefficients) and $\mathbb{E}[|M_r|] \ge \mathbb{E}[|B_r|]$ strictly (overestimation, never underestimation), refuting the tilt-underestimation interpretation of Liu et al. (2026) Sec. 3.2.2. Instead, unresolved vertical flux tubes ($f<1$) inverted under HMI's fixed filling factor ($f_{\mathrm{inv}}=1$) yield the single-parameter law $B_r^{\mathrm{obs}}/M_r^{\mathrm{obs}} = 1 + k x^2$ ($x=\sin\rho$), which fits all 16 annuli ($x \le 0.80$) of Liu et al. (2026) Table 1 with $k = 1.3816$ ($\mathrm{RMS}=0.0422$, implying $f \in [0.18, 0.35]$), confirming that HMI vector `Br` and `rescaled Mr` incorporate $1/\sqrt{f}$ transverse-field inflation. Using exact spherical-harmonic PFSS center-to-limb amplification integrals verified by full $\ell = 1\dots 30$ spectral PFSS ($B_0 \in \{0^\circ, 7.25^\circ\}$, $R_{ss} \in \{2.0, 2.5\}\,R_\odot$), we prove why Liu et al.'s limb-peaked curve boosts solar minimum by $1.533\times$ while collapsing to $1.047\times$ at solar maximum ($\mathrm{Max/Min} = 0.683$), and show that matching HMI's $\sim 1''$ optical PSF ($\sim 762\,\mathrm{km}$) flips Sinjan et al. (2024)'s radiative-transfer curve from limb-peaked ($\mathrm{Max/Min}=0.813$) to center-peaked ($\mathrm{Max/Min}=1.133$, SolMin $1.642\times$, SolMax $1.860\times$), quantitatively unifying Sinjan et al. (2024) with Petrie et al. (2025) (SolMin $1.610\text{–}1.643\times$, SolMax $1.971\text{–}2.113\times$).

3. **Exact Gauss-Law Duty-Cycle Bound on Coronal-Hole Perimeter Layers and Unified Multi-Phase Closure Budget.**  
   Any dynamically open coronal-hole boundary strip with time-averaged open fraction $\bar{f}_{\mathrm{open}} < 1$ (required to remain EUV-bright) contributes at most $\bar{f}_{\mathrm{open}}\Phi_{\mathrm{perim}}(w)$ to instantaneous open flux; reproducing Arge et al. (2024) and Leisner et al. (2026)'s full-cell count ($w_{\mathrm{eff}} = 1^\circ\text{–}2^\circ$, $\bar{f}_{\mathrm{open}}\equiv 1$) requires physical boundary width $w_{\mathrm{phys}} \ge w_{\mathrm{eff}}/\bar{f}_{\mathrm{open}} = 2^\circ\text{–}8^\circ$ for $\bar{f}_{\mathrm{open}}\in[0.25,0.50]$, while providing negligible flux at solar minimum. Testing all candidate mechanisms across five benchmark PFSS ($R_{ss}=2.5\,R_\odot$) epochs spanning solar minimum, solar maximum / 2014 pole reversal, and a 22-year cycle average (CR 2098, PSP E1–E5, Oct 2014, CR 2163, and 2000–2022 Frost et al. 2022 / Rice & Yeates 2026) demonstrates that **no single mechanism closes the deficit across all phases** (each leaves a $15\text{–}150\%$ shortfall in at least one phase), whereas the **multiplicative combination** of three independently constrained contributions—(i) Gauss-law folding and ICME cleanup of in-situ data, (ii) radiative-transfer + PSF magnetogram calibration ($K_{\mathrm{mag}} \approx 1.55\text{–}1.73$ at minimum, $1.82\text{–}2.05$ at maximum; Petrie et al. 2025; PSF-matched Sinjan et al. 2024), and (iii) eclipse-constrained non-potential coronal outflow opening ($K_{\mathrm{out}} = 0.76/0.55 = 1.382$; Rice & Yeates 2026)—predicts $K_{\mathrm{mag}} K_{\mathrm{out}} \approx 2.14\text{–}2.39$ (minimum) to $2.51\text{–}2.83$ (maximum), closing all five benchmark epochs within $\pm 15\%$ (and the zero-free-parameter CR 2163 and 22-year benchmarks within $4\text{–}7\%$).

## Claim

partial result

## Which open part

This partial result rigorously resolves the major inter-study contradictions on in-situ heliospheric open-flux estimation down to $0.046\text{–}0.13\,\mathrm{au}$, center-to-limb magnetogram calibration sign and solar-cycle transfer, and coronal-hole perimeter flux conservation, and closes the multi-phase HMI PFSS ($R_{ss}=2.5\,R_\odot$) open-flux budget to within $\pm 15\%$ across solar minimum and maximum without free tuning parameters. The problem statement asks to determine which contributions from (a) magnetic-map calibration and polar coverage, (b) coronal-hole boundaries and temporarily open flux / non-potential coronal opening, and (c) biases in the heliospheric estimate are needed to explain the solar coronal open magnetic flux deficit down to $0.13\,\mathrm{au}$ and across phases of the solar cycle, resolving the dispute among Linker et al. (2017), Badman et al. (2021), Heinemann et al. (2024), and Liu et al. (2026).

This submission resolves four specific open sub-questions within PC-4222:
1. **Why Badman et al. (2021) found $2.5\text{–}2.9\,\mathrm{nT}\,\mathrm{au}^2$ while Liu et al. (2026) found $\sim 1.65\,\mathrm{nT}$ on the exact same 2018–2020 solar-minimum interval**, and whether a real in-situ radial excess exists between $0.046\text{–}0.13\,\mathrm{au}$ and $1\,\mathrm{au}$ or across latitudes ($|\lambda| \le 16.8^\circ$).
2. **Why published magnetogram center-to-limb calibrations disagree in sign** (Wang et al. 2022 & Petrie et al. 2025 center-peaked vs. Liu et al. 2026 & pixel-binned Sinjan et al. 2024 limb-peaked), why Liu et al.'s `rescaled Mr` and `Br` diverge from `Mr` at solar minimum yet collapse together at solar maximum, and whether magnetic-field tilt or filling-factor $f_{\mathrm{inv}}=1$ drives the observed $B_r/M_r$ curve.
3. **What exact conservation bound constrains dynamically open coronal-hole perimeter layers** (Arge et al. 2024; Leisner et al. 2026) when required to remain EUV-bright.
4. **Which minimal combination of independently constrained mechanisms is necessary and sufficient** to close the deficit across both solar minimum and solar maximum / polar-reversal phases without violating eclipse morphology or heliospheric conservation.

What remains open beyond this partial result: (i) end-to-end radiative-MHD calibration extended to HMI VFISV vector inversions, GONG, and SOLIS/VSM across full active-region and polar-cap field-strength distributions; (ii) direct high-latitude Solar Orbiter SO/PHI polar-cap vector magnetography at solar minimum (expected 2027–2029, following Calchetti et al. 2025's solar-maximum pass); and (iii) global time-dependent 3D MHD quantification of the residual $\sim 10\text{–}25\%$ discrepancy during deep solar-maximum polar-reversal nulls (e.g., 2012–2013) where interchange reconnection and CME-opened flux may contribute on top of calibrated magnetograms and steady outflow opening.

## Derivation

Throughout, we use the standard equivalent $1\,\mathrm{au}$ radial field normalization
$$|B_{r,1\,\mathrm{au}}| \equiv \frac{\Phi_{\mathrm{open}}}{4\pi (1\,\mathrm{au})^2}, \qquad 1\,\mathrm{nT}\,\mathrm{au}^2 = 4\pi (1.495978707\times 10^{11}\,\mathrm{m})^2 \times 10^{-9}\,\mathrm{T} = 2.812294\times 10^{14}\,\mathrm{Wb} = 2.812294\times 10^{22}\,\mathrm{Mx}.$$

### 1. Exact Gauss's-Law Decomposition of Heliospheric In-Situ Estimators

#### 1.1 Exact Linear Flux Conservation vs. Polar-Mode Inflation

Let $S_+(r)$ and $S_-(r)$ denote the positive (anti-sunward) and negative (sunward) open-field magnetic sectors on the heliocentric sphere $S(r)$ separated by the heliospheric current sheet (HCS), neglecting magnetic disconnection across the HCS and closed ICME loops (treated separately via Heinemann et al. 2024's ICME fractions). Applying Gauss's theorem ($\nabla\cdot\mathbf{B}=0$) to the volume between the coronal source boundary $r_0$ and radius $r$ bounded laterally by the HCS flux surface (where $\mathbf{B}\cdot\mathbf{n}_{\mathrm{HCS}}=0$), the true unsigned open flux is identically
$$\Phi_{\mathrm{open}} = \sum_{s\in\{+,-\}} \left|\iint_{S_s(r)} r^2 B_R(r,\theta,\phi)\,d\Omega\right|.$$
Inside a unipolar sector $S_s(r)$, let $\mathbf{u} \equiv r^2 \mathbf{B} = (u_R, u_T, u_N)$ be the $r^2$-scaled RTN magnetic field vector, with magnitude $u = |\mathbf{u}|$, R–T projection $u_{RT} = \sqrt{u_R^2 + u_T^2}$, R–T clock angle $\alpha = \mathrm{atan2}(u_T, u_R)$, and out-of-plane elevation angle $\beta = \arcsin(u_N / u)$ so that
$$u_R = u\cos\alpha\cos\beta, \qquad u_T = u\sin\alpha\cos\beta, \qquad u_N = u\sin\beta.$$
For any divergence-free folded magnetic flux tube (including constant-$|\mathbf{B}|$ Alfvénic switchbacks) of cross-section $dA_0$ and field strength $B_0$ crossing the sphere $r=\mathrm{const}$ at $2k+1$ legs with radial inclination angles $\theta_j$, each crossing subtends spherical area $dA_j = dA_0 / |\cos\theta_j|$ and carries radial field $B_{R,j} = B_0\cos\theta_j$. Hence:
- Signed sector integral: $\sum_j B_{R,j}\,dA_j = \sum_j \mathrm{sgn}(\cos\theta_j)\,B_0\,dA_0 = +B_0\,dA_0$ (exact fold cancellation, independent of fold amplitude or number of reversals).
- Unsigned integral: $\sum_j |B_{R,j}|\,dA_j = (2k+1) B_0\,dA_0$ (counts every folded leg $2k+1$ times, inflating the estimate by $1 + 2\Phi_{\mathrm{rev}}/\Phi_{\mathrm{open}}$).

Therefore, the exact Gauss-law sector-interior open-flux density is the linear Cartesian average $\Phi_{\mathrm{Gauss}} = |\mathbb{E}[u_R]|$.

By contrast, Badman et al. (2021, Sec. 2.3 & Appendix A) perform two nonlinear operations before averaging: (i) rotating the normal component into the R–T plane via $\tilde{u}_R = u\cos\alpha = u_R/\cos\beta$, and (ii) forming 1D histograms of $u=|\mathbf{u}|$ and $\alpha$ to evaluate the polar Parker Spiral Method estimator
$$\Phi_{\mathrm{PSM}} \equiv m_u |\cos\alpha_0|, \qquad m_u \equiv \mathrm{mode}(u), \qquad \alpha_0 \equiv \mathrm{mode}(\alpha).$$
Defining the mean Cartesian vector $\bar{\mathbf{u}} \equiv \mathbb{E}[\mathbf{u}] = (\bar{u}_R, \bar{u}_T, \bar{u}_N)$, the mean scalar magnitude $\bar{u} \equiv \mathbb{E}[u]$, the **3D directional coherence**
$$\mathcal{C}_{3\mathrm{D}} \equiv \frac{|\bar{\mathbf{u}}|}{\bar{u}} \in (0, 1],$$
and the mean-vector radial direction cosine $\cos\bar{\alpha}_{3\mathrm{D}} \equiv |\bar{u}_R| / |\bar{\mathbf{u}}|$, we have $|\bar{u}_R| = \bar{u}\,\mathcal{C}_{3\mathrm{D}}\cos\bar{\alpha}_{3\mathrm{D}}$, yielding the **exact algebraic 3-factor identity**:
$$\frac{\Phi_{\mathrm{PSM}}}{\Phi_{\mathrm{Gauss}}} \equiv \frac{m_u |\cos\alpha_0|}{|\bar{u}_R|} = \underbrace{\frac{1}{\mathcal{C}_{3\mathrm{D}}}}_{\text{3D angular-chord inflation}} \cdot \underbrace{\frac{m_u}{\bar{u}}}_{\text{magnitude-skew factor}} \cdot \underbrace{\frac{|\cos\alpha_0|}{\cos\bar{\alpha}_{3\mathrm{D}}}}_{\text{mode-vs-mean spiral angle}}. \tag{1}$$
Furthermore, $\mathcal{C}_{3\mathrm{D}}$ separates explicitly into in-plane (R–T) rotational coherence $\mathcal{C}_{2\mathrm{D}} \equiv \sqrt{\bar{u}_R^2+\bar{u}_T^2}/\mathbb{E}[u_{RT}]$ and out-of-plane ($B_N$) projection $\langle\cos\beta\rangle_{\mathrm{eff}} \equiv \mathbb{E}[u_{RT}]/\bar{u}$ via $\mathcal{C}_{3\mathrm{D}} = \mathcal{C}_{2\mathrm{D}}\langle\cos\beta\rangle_{\mathrm{eff}} / \cos\bar{\beta}_{\mathrm{vec}}$, where $\cos\bar{\beta}_{\mathrm{vec}} = \sqrt{\bar{u}_R^2+\bar{u}_T^2}/|\bar{\mathbf{u}}| \approx 1$ in the ecliptic.

#### 1.2 Analytical Inversion of Badman et al. (2021) Sec. 2.4–2.6

Consider Badman et al. (2021)'s own synthetic model (Sec. 2.4): independent fluctuations in $u$, $\alpha \sim \mathcal{N}(\alpha_0, \sigma_\alpha^2)$, and $\beta \sim \mathcal{N}(0, \sigma_\beta^2)$. Evaluating the characteristic functions $\mathbb{E}[\cos(\alpha-\alpha_0)] = e^{-\sigma_\alpha^2/2}$ and $\mathbb{E}[\cos\beta] = e^{-\sigma_\beta^2/2}$ gives
$$\bar{u}_R = \bar{u}\cos\alpha_0\,e^{-(\sigma_\alpha^2 + \sigma_\beta^2)/2}, \qquad \bar{u}_T = \bar{u}\sin\alpha_0\,e^{-(\sigma_\alpha^2 + \sigma_\beta^2)/2}, \qquad \bar{u}_N = 0,$$
so $\cos\bar{\alpha}_{3\mathrm{D}} = |\cos\alpha_0|$ identically and
$$\mathcal{C}_{3\mathrm{D}} = \exp\!\left[-\frac{\sigma_\alpha^2 + \sigma_\beta^2}{2}\right], \qquad \frac{\Phi_{\mathrm{PSM}}}{\Phi_{\mathrm{Gauss}}} = \frac{m_u}{\bar{u}}\,\exp\!\left[+\frac{\sigma_\alpha^2 + \sigma_\beta^2}{2}\right]. \tag{2}$$
In Sec. 2.4–2.6, Badman et al. defined $B_{R0} = |B_0|\cos\alpha_0$ as "ground truth" and interpreted the Cartesian shrinkage $|\bar{\mathbf{u}}| < \bar{u}$ (and Cartesian vector pre-averaging, Sec. 2.3 & Appendix C) as an artificial underestimation by the mean. Equation (2) proves the exact opposite: **Cartesian vector averaging of $u_R$ is Gauss's law**; the factor $\exp[-(\sigma_\alpha^2+\sigma_\beta^2)/2]$ is the exact geometric projection required because Alfvénic and turbulent vectors fluctuate on a sphere of radius $u$, not along a chord. Even using Badman et al.'s own Fig. 5 2D clock-angle widths ($\sigma_\alpha = 0.56\,\mathrm{rad}$ at $0.13\,\mathrm{au}$ rising to $0.90\,\mathrm{rad}$ at $1.0\,\mathrm{au}$), Eq. (2) predicts $1/\mathcal{C}_{2\mathrm{D}} = 1.170\times$ at $0.13\,\mathrm{au}$ and $1.499\times$ at $1.0\,\mathrm{au}$; adding the observed 3D normal-component dispersion ($\sigma_\beta = 0.356\,\mathrm{rad}$ at PSP E1–E5, $0.489\,\mathrm{rad}$ at OMNI $1\,\mathrm{au}$) yields $1/\mathcal{C}_{3\mathrm{D}} = 1.226\times$ (observed $1.211\times$) at PSP and $1.658\times$ (observed $1.672\times$) at $1\,\mathrm{au}$, agreeing with real spacecraft data to within $1.2\%$.

#### 1.3 Direct Test on Archival NASA CDAWeb Multi-Spacecraft Data ($0.046\text{–}1.00\,\mathrm{au}$)

We analyze 20 NASA CDAWeb HAPI datasets (996,067 rows total, 55.72 MB; exact HAPI URLs and raw SHA-256 digests archived in `reduced_spacecraft_summary.json` and generated via `/workspace/work/PC-004222/fetch_cdaweb_data.sh` and `reduce_cdaweb_data.py`), pairing 1-min and 1-hr magnetometer data (`PSP_FLD_L2_MAG_RTN_1MIN`, `OMNI_HRO_1MIN`, `PSP_COHO1HR_MERGED_MAG_PLASMA`, `SOLO_COHO1HR_MERGED_MAG_PLASMA`, `OMNI2_H0_MRG1HR`) with $0.0001\,\mathrm{au}$ 1-hr cubic-spline interpolated ephemerides (`PSP_HELIO1HR_POSITION`, `SOLO_HELIO1HR_POSITION`, `EARTH_HELIO1HR_POSITION`). Using high-precision ephemerides avoids up to $18.7\%$ $R^2$ rounding error present in 2-decimal `COHO1HR` distances at $0.046\,\mathrm{au}$ and $\pm 3.3\%$ seasonal Earth eccentricity effects.

To isolate unipolar sector interiors without conditioning on each day's own fluctuation amplitude (which would bias $\mathcal{C}_{3\mathrm{D}}$ upward), we apply an **unbiased neighbor-polarity selection rule**: UTC day $d$ (requiring $\ge 600$ valid 1-min points) is retained as HCS-free interior if and only if days $d-1$, $d$, and $d+1$ are all valid and share the same sign of $\langle R^2 B_R\rangle$. Pooled interior distributions (aligning sectors via $\mathbf{u} \mapsto s_d \mathbf{u}$ to preserve Parker spiral handedness, directly mirroring Badman et al. 2021 Fig. 7) give:

| Regime (unbiased HCS-free interior) | $N_d$ | $\langle R\rangle$ [au] | $\Phi_{\mathrm{Gauss}}$ | 1-min $\langle|u_R|\rangle$ | $f_{\mathrm{rev}}$ | App-A signed | $\Phi_{\mathrm{PSM}}$ | $\Phi_{\mathrm{PSM}}/\Phi_{\mathrm{Gauss}}$ | $1/\mathcal{C}_{3\mathrm{D}}$ | $m_u/\bar{u}$ | $|\cos\alpha_0|/\cos\bar{\alpha}_{3\mathrm{D}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PSP E22 (Dec 2024 SC25 max) | 1 | 0.084 | **3.412** | 3.412 | 0.000 | 3.510 | 3.582 | 1.050 | 1.040 | 1.005 | 1.004 |
| PSP E17 (Sep 2023 turbulent/HCS) | 1 | 0.066 | **1.049** | 2.102 | 0.275 | 1.065 | 2.411 | 2.299 | 2.131 | 1.075 | 1.004 |
| PSP E1–E3 (2018–2019 min) | 30 | 0.193 | **2.029** | 2.072 | 0.031 | 2.134 | 2.528 | 1.246 | 1.215 | 1.017 | 1.008 |
| PSP E1–E5 (2018–2020 min) | 48 | 0.188 | **1.902** | 1.939 | 0.030 | 2.001 | 2.520 | 1.325 | 1.211 | 1.085 | 1.009 |
| PSP Cruise 3–4 ($0.30\text{–}0.60\,\mathrm{au}$) | 9 | 0.481 | **1.522** | 1.680 | 0.108 | 1.711 | 1.803 | 1.185 | 1.600 | 0.940 | 0.788 |
| PSP Cruise 3–4 ($0.60\text{–}0.95\,\mathrm{au}$) | 40 | 0.876 | **1.808** | 2.240 | 0.177 | 1.980 | 2.678 | 1.481 | 1.726 | 0.830 | 1.033 |
| OMNI $1\,\mathrm{au}$ (5 CRs E1–E5 min) | 76 | 1.000 | **1.949** | 2.506 | 0.187 | 2.145 | 3.023 | 1.551 | 1.672 | 0.835 | 1.111 |

*(All flux values in $\mathrm{nT}\,\mathrm{au}^2$. Day-averaged PSM means are $2.528$ for E1–E3, $2.363$ for E1–E5 [$1.243\times$], $2.787$ for Cruise $0.60\text{–}0.95\,\mathrm{au}$ [$1.555\times$], and $3.032$ for OMNI 5 CRs [$1.551\times$]. Exact 3-factor identity Eq. (1) holds with max relative error $3.83\times 10^{-16}$ across all 205 individual days and $3.00\times 10^{-16}$ across all pooled regimes.)*

Three physical conclusions follow directly from this table and the companion 1-hr multi-spacecraft analysis:
1. **Complete reconciliation of Badman et al. (2021) and Liu et al. (2026):** Our pooled PSM directly reproduces Badman et al. (2021) Fig. 7 ($2.52\,\mathrm{nT}\,\mathrm{au}^2$ at PSP $<0.3\,\mathrm{au}$ vs. their $2.5$; $3.02\,\mathrm{nT}\,\mathrm{au}^2$ at $1\,\mathrm{au}$ vs. their Wind $2.9$). On the exact same samples, Gauss's law gives a radially flat flux ($1.902$ at $0.188\,\mathrm{au}$, $1.808$ at $0.876\,\mathrm{au}$, $1.949$ at $1.000\,\mathrm{au}$—all within $\pm 5\%$). Including HCS-crossing days (which slightly cancel across sector boundaries in 24-hr means), all-day 1-day averages over Badman et al.'s interval (2018-10-31 to 2020-06-30) yield $1.689\,\mathrm{nT}\,\mathrm{au}^2$ at OMNI (raw $|B_x| = 1.695\,\mathrm{nT}$, matching Liu et al. 2026 Fig. 6's $\sim 1.65\text{–}1.70\,\mathrm{nT}$) and $1.762\,\mathrm{nT}\,\mathrm{au}^2$ at PSP $<0.30\,\mathrm{au}$ (date-matched OMNI $1.854$, ratio $0.950$). Averaging-timescale curves $\langle |\langle R^2 B_R\rangle_\tau|\rangle$ ($\tau = 1\,\mathrm{min}\to 24\,\mathrm{hr}$) confirm that PSP E1–E5 is nearly flat ($1.884\to 1.823\,\mathrm{nT}\,\mathrm{au}^2$) while $1\,\mathrm{au}$ OMNI drops from $2.287$ ($1\,\mathrm{min}$) onto the same conserved plateau ($1.644$ at $24\,\mathrm{hr}$). The lognormal right-skew of $|\mathbf{B}|$ at $1\,\mathrm{au}$ ($m_u/\bar{u}=0.835$) partially masks $1/\mathcal{C}_{3\mathrm{D}}=1.672$, yet leaves a net $+55\%$ PSM inflation.
2. **Multi-year conservation down to $0.046\,\mathrm{au}$ ($9.86\,R_\odot$):** Over 2020–2025 (6 years), all three spacecraft agree within $1.3\%$: OMNI $2.440$, PSP ($<0.30\,\mathrm{au}$) $2.422$, Solar Orbiter $2.409\,\mathrm{nT}\,\mathrm{au}^2$. Over 2018–2025, date-matched PSP $<0.30\,\mathrm{au}$ ($N=355\,\mathrm{d}$) gives $2.281$ vs. OMNI $2.339\,\mathrm{nT}\,\mathrm{au}^2$ (ratio $0.975$); inside $R<0.13\,\mathrm{au}$ ($N=86\,\mathrm{d}$, $\langle R\rangle=0.0897\,\mathrm{au}$), PSP gives $2.293$ vs. date-matched OMNI $2.456\,\mathrm{nT}\,\mathrm{au}^2$ (ratio $0.933$, matching Heinemann et al. 2024's $\sim 7\%$ ICME + residual 1-day fold contribution at $1\,\mathrm{au}$). During Cycle 25 maximum ultra-close perihelia ($R < 0.08\,\mathrm{au}$, $R_{\min}=0.0459\,\mathrm{au} = 9.86\,R_\odot$), 6-hr Gauss-law blocks give $3.003\,\mathrm{nT}\,\mathrm{au}^2$ ($f_{\mathrm{rev}}=0.036$) in E22 (Dec 2024) and $3.839\,\mathrm{nT}\,\mathrm{au}^2$ ($f_{\mathrm{rev}}=0.029$) in E23 (Mar 2025), proving that the $\sim 3.0\text{–}3.8\,\mathrm{nT}\,\mathrm{au}^2$ solar-maximum open flux already exists inside $10\,R_\odot$ with negligible folding.
3. **Out-of-ecliptic latitudinal invariance in 2025–2026:** On Solar Orbiter's inclined orbit ($|\lambda| \ge 10^\circ$, $N=268\,\mathrm{d}$, 2025-03-07 to 2026-05-18, $\langle|\lambda|\rangle=14.26^\circ$, $\max=16.83^\circ$, $\langle R\rangle=0.625\,\mathrm{au}$), 1-day Gauss flux is $3.090 \pm 0.076\,\mathrm{nT}\,\mathrm{au}^2$ vs. date-matched ecliptic OMNI ($|\lambda|\le 7.25^\circ$) $3.297 \pm 0.113\,\mathrm{nT}\,\mathrm{au}^2$ (ratio $0.9372$), compared to Solar Orbiter's 2025–2026 equatorial segments ($|\lambda|<5^\circ$, $N=155\,\mathrm{d}$: $2.922$ vs. date-matched OMNI $3.172$, ratio $0.9214$). The latitudinal ratio is $0.9372/0.9214 = 1.0171$ ($+1.7\%$), ruling out ecliptic bias as the cause of solar-maximum open-flux surges.

---

### 2. Exact Jensen & PFSS Center-to-Limb Transfer Theorems and Filling-Factor Analysis

#### 2.1 Exact Jensen/Symmetry Theorem Refuting Tilt-Induced Underestimation of $M_r$

At heliocentric angle $\rho$ ($x = \sin\rho$, $\mu = \cos\rho$), the true line-of-sight field is $B_{\mathrm{LOS}} = B_r\cos\rho + B_h\cos\phi\sin\rho$, where $B_h$ is the horizontal field magnitude and $\phi$ is its azimuth relative to the observer's limb-ward direction. Thus the radial-approximation map is
$$M_r \equiv \frac{B_{\mathrm{LOS}}}{\cos\rho} = B_r + B_h\cos\phi\,\tan\rho. \tag{3}$$
**Theorem 2.1.** *For any joint distribution of $(B_r, B_h, \phi)$ in which the horizontal projection is azimuthally symmetric ($\mathbf{B}_h \stackrel{d}{=} -\mathbf{B}_h$ conditional on $B_r$, including any isotropic Gaussian tilt about the radial direction or quiet-Sun seething horizontal fields):*
1. *Signed expectation:* $\mathbb{E}[M_r \mid B_r] = B_r + \mathbb{E}[B_h\cos\phi \mid B_r]\tan\rho = B_r$, so $\mathbb{E}[M_r] = \mathbb{E}[B_r]$ **identically** (zero bias in all PFSS spherical-harmonic coefficients $g_{\ell m}, h_{\ell m}$, which are linear functionals of signed $B_r$).
2. *Unsigned expectation:* By Jensen's inequality applied to the convex function $t \mapsto |t|$,
   $$\mathbb{E}[|M_r| \mid B_r] = \mathbb{E}\!\left[\tfrac{1}{2}|B_r + B_h\cos\phi\tan\rho| + \tfrac{1}{2}|B_r - B_h\cos\phi\tan\rho| \;\Big|\; B_r\right] \ge |B_r|,$$
   with closed-form azimuthal average $\frac{2}{\pi}\big(a\arcsin(a/b) + \sqrt{b^2-a^2}\big) > a$ whenever $b = |B_h|\tan\rho > a = |B_r|$.

For the exact Gaussian tilt model of Liu et al. (2026) Sec. 3.2.2 ($\mathrm{FWHM}=85^\circ$), exact quadrature gives $\mathbb{E}[M_r]/\mathbb{E}[B_r] = 1.000000000000000$ at all $x$, while $\mathbb{E}[|M_r|]/\mathbb{E}[|B_r|] = 1.0072, 1.0241, 1.0882, 1.2202$ at $x = 0.4, 0.6, 0.8, 0.9$ (strict overestimation by $|M_r|$, never underestimation). Therefore, magnetic-field inclination or seething horizontal fields cannot physically cause $M_r$ to underestimate true $B_r$ in PFSS models.

#### 2.2 Weak-Field Filling-Factor Mechanism ($f_{\mathrm{inv}}=1$) Explaining Liu et al. (2026) Table 1

Consider unresolved vertical kilogauss flux tubes of true strength $B_{\mathrm{true}}$ occupying fractional pixel area $f \in (0, 1)$, inverted under HMI VFISV's fixed unity filling factor ($f_{\mathrm{inv}}=1$; as noted as needing further investigation in Liu et al. 2026 Sec. 3.2.2). In the weak-to-moderate Zeeman regime, circular polarization scales linearly with magnetic flux ($V \propto f B_{\mathrm{LOS}}$) whereas linear polarization scales quadratically with transverse field ($\sqrt{Q^2+U^2} \propto f B_{\mathrm{trans}}^2$), so the inverted components scale as
$$B_{\mathrm{LOS}}^{\mathrm{obs}} = \eta_{\mathrm{LOS}}(\mu)\, f B_{\mathrm{true}}\cos\rho, \qquad B_{\mathrm{trans}}^{\mathrm{obs}} = \eta_{\mathrm{tr}}(\mu)\,\sqrt{f}\,B_{\mathrm{true}}\sin\rho,$$
where $\eta_{\mathrm{LOS}}(\mu)$ and $\eta_{\mathrm{tr}}(\mu)$ are radiative-transfer/PSF response factors. Constructing the vector radial component $B_r^{\mathrm{obs}} = B_{\mathrm{LOS}}^{\mathrm{obs}}\cos\rho + B_{\mathrm{trans}}^{\mathrm{obs}}\sin\rho$ and dividing by $M_r^{\mathrm{obs}} = B_{\mathrm{LOS}}^{\mathrm{obs}}/\cos\rho$ yields the center-to-limb relation
$$\frac{B_r^{\mathrm{obs}}}{M_r^{\mathrm{obs}}} = \cos^2\rho + \frac{\eta_{\mathrm{tr}}(\mu)}{\eta_{\mathrm{LOS}}(\mu)\sqrt{f}}\sin^2\rho = 1 + k(\mu)\,x^2, \qquad k(\mu) \equiv \frac{\eta_{\mathrm{tr}}(\mu)}{\eta_{\mathrm{LOS}}(\mu)\sqrt{f}} - 1. \tag{4}$$
Fitting Eq. (4) with a **single constant parameter** $k$ to all 16 annuli ($x \le 0.80$) of Liu et al. (2026) Table 1 yields $k = 1.3816$ with $\mathrm{RMS} = 0.0422$ (compared to $\mathrm{RMS} = 0.0277$ for their 3-parameter quadratic $0.916 + 0.096x + 1.435x^2$), implying physically realistic unresolved magnetic filling factors $f = (\eta_{\mathrm{tr}}/\eta_{\mathrm{LOS}})^2 / (1+k)^2 = 0.176$ (for $\eta_{\mathrm{tr}}=\eta_{\mathrm{LOS}}$) to $0.346$ (for $\eta_{\mathrm{tr}}/\eta_{\mathrm{LOS}}=1.4$). Beyond $x \approx 0.81$, the observed Table 1 ratio turns over ($1.825 \to 1.363$ at $x=0.927$) as disambiguation noise and foreshortening degrade $B_{\mathrm{trans}}^{\mathrm{obs}}$. Crucially, Eq. (4) shows that `HMI Br` and `rescaled Mr` inherit an **instrumental $1/\sqrt{f}$ transverse-field inflation** (and in `HMI Br` / `Composite` solar-minimum polar caps, where the $|B_r| > 135\,\mathrm{G}$ mask covers the poles, radial-acute disambiguation rectifies noisy $B_{\mathrm{trans}}$ into an even larger $\sim 2\times$ polar boost beyond Table 1's $1.47\times$).

#### 2.3 Exact Spherical-Harmonic PFSS Center-to-Limb Transfer Theorem

In a PFSS model with photospheric radius $R_\odot = 1$ and source-surface radius $x_s = R_{ss}/R_\odot$, expanding $B_r(1,\theta,\phi) = \sum_{\ell\ge 1, m} a_{\ell m} Y_{\ell m}(\theta,\phi)$ yields source-surface flux density $x_s^2 B_r(x_s,\theta,\phi) = \sum_{\ell,m} W_\ell(x_s) a_{\ell m} Y_{\ell m}(\theta,\phi)$ with exact radial attenuation weight
$$W_\ell(x_s) = \frac{2\ell+1}{(\ell+1)x_s^\ell + \ell x_s^{-(\ell+1)}}. \tag{5}$$
At $x_s = 2.5$, $W_1 = 0.5814$, $W_2 = 0.2649$, $W_3 = 0.1119$ ($W_3/W_1 = 0.1924$), so dipole harmonics dominate the open flux. Applying any symmetric center-to-limb calibration factor $C(x)$ to a central-meridian synoptic map ($x = \sin|\lambda - B_0|$; at $B_0=0$, $x = |z|$ with $z = \cos\theta = \sin\lambda$) multiplies each spherical harmonic mode through the exact linear mode-coupling matrix $\mathcal{M}_{\ell,\ell'}^{(m)}[C] = \int_{-1}^1 \bar{P}_\ell^m(z)\bar{P}_{\ell'}^m(z) C(|z|)\,dz$. For pure dipole harmonics, the exact diagonal amplification factors are
$$\mathcal{A}_{\mathrm{ax}}[C] = 3\int_0^1 z^2 C(z)\,dz \quad (\ell=1, m=0), \qquad \mathcal{A}_{\mathrm{eq}}[C] = \frac{3}{2}\int_0^1 (1-z^2) C(z)\,dz \quad (\ell=1, |m|=1). \tag{6}$$
Because $W_3/W_1 = 0.1924$, off-diagonal $\ell=1\leftrightarrow 3$ coupling is suppressed to $\sim 1\text{–}5\%$ for HMI-like curves. Full spectral PFSS calculations ($\ell = 1\dots 30$, split-hemisphere 128-node Gauss-Legendre quadrature validating pure axial dipole open flux to $5.55\times 10^{-17}$) applied to realistic solar-minimum ($B_r \propto \mathrm{sgn}(z)|z|^7$ polar caps) and solar-maximum (six tilted Hale active-region bipoles at $|\lambda| \in [14^\circ, 22^\circ]$) topologies yield:

| Center-to-Limb Calibration Law $C(x)$ | $\mathcal{A}_{\mathrm{ax}}$ | $\mathcal{A}_{\mathrm{eq}}$ | PFSS SolMin ($B_0=0^\circ$) | SolMin ($B_0=7.25^\circ$) | PFSS SolMax ($B_0=0^\circ$) | SolMax ($B_0=7.25^\circ$) | Max/Min |
|---|---:|---:|---:|---:|---:|---:|---:|
| Liu et al. (2026) Table 1 (`rescaled Mr`) | 1.543 | 1.228 | **1.533** | 1.534 | **1.047** | 1.078 | **0.683** |
| Petrie et al. (2025) conservative ($2.0\to 1.5$) | 1.731 | 1.922 | **1.610** | 1.616 | **1.971** | 1.967 | **1.225** |
| Petrie et al. (2025) photosphere-matched ($2.15\to 1.5$) | 1.801 | 2.049 | **1.643** | 1.651 | **2.113** | 2.107 | **1.286** |
| Wang et al. (2022) / Ulrich (1992) ($4.5-2.5x^2$) | 3.000 | 4.000 | **2.469** | 2.496 | **4.293** | 4.264 | **1.738** |
| Sinjan et al. (2024) Fig. 5, 362 km no-PSF (HMI bin) | 1.499 | 1.346 | **1.612** | 1.615 | **1.310** | 1.314 | **0.813** |
| Sinjan et al. (2024) Fig. 5, 762 km PSF-matched (FDT) | 1.665 | 1.804 | **1.642** | 1.653 | **1.860** | 1.853 | **1.133** |

*(Varying $B_0$ to $\pm 7.25^\circ$ changes ratios by $<3.5\%$; varying $R_{ss}$ from $2.5$ to $2.0\,R_\odot$ changes ratios by $<1.5\%$. Sinjan et al. 2024 curves are digitized directly from Fig. 5, MILOS Fe I 6173 Å, mean of $\langle B_z\rangle = 50$ and $100\,\mathrm{G}$.)*

This table resolves two core literature contradictions at once:
1. **Why Liu et al. (2026) Fig. 6 splits at minimum yet collapses at maximum:** Because `rescaled Mr` is near $1.0$ in active-region latitudes ($|\lambda|\le 25^\circ$) and rises toward the limb, its full-$\ell$ PFSS ratio is $1.533\times$ at solar minimum (explaining the observed Fig. 6 jump from $\sim 0.90$ to $\sim 1.35\,\mathrm{nT}$) but only $1.047\times$ at solar maximum ($\mathrm{Max/Min}=0.683$).
2. **Resolution of the Sinjan et al. (2024) vs. Petrie et al. (2025) center-to-limb sign contradiction:** Sinjan et al.'s "SDO/HMI" curve (green, Fig. 5) applies $362\,\mathrm{km}$ pixel binning *without* optical aperture diffraction PSF, giving high disk-center recovery ($\eta(\mu=1) \approx 0.775$) and limb-peaked correction ($\mathrm{Max/Min} = 0.813$). Once HMI's $\sim 1''$ ($\sim 725\,\mathrm{km}$) optical PSF is matched—represented directly in Sinjan et al. Fig. 5 by the $762\,\mathrm{km}$ SO/PHI-FDT curve ($\eta(\mu=1) \approx 0.525 \to \eta(\mu=0.5) \approx 0.635 \to \eta(\mu=0.25) \approx 0.610$)—the disk-center response drops due to unresolved opposite-polarity/flux-tube cancellation, flipping the curve to center-peaked ($\mathrm{Max/Min} = 1.133$, SolMin $1.642\times$, SolMax $1.860\times$) and agreeing closely with Petrie et al. (2025)'s end-to-end SOPHISM+RH simulation ($1.61\text{–}1.64\times$ SolMin, $1.97\text{–}2.11\times$ SolMax; exact CR 2163 PFSS jump $6.0/3.3 = 1.818\times$). Meanwhile, Wang et al. (2022)'s Ulrich (1992) saturation curve (as formulated in Wang, Ulrich, & Harvey 2022 Sec. 2: $\delta^{-1}(\rho)=4.5-2.5\sin^2\rho$, giving $2.47\times$ min and $4.29\times$ max) applies to magnetically saturated Fe I 5250.2 Å instruments (MWO/WSO), not HMI Fe I 6173 Å.

---

### 3. Exact Duty-Cycle Bound on Coronal-Hole Perimeter Layers & Unified Multi-Phase Budget

#### 3.1 Exact Gauss-Law Duty-Cycle Bound on Dynamic CH Boundary Strips

Arge et al. (2024) and Leisner et al. (2026) obtain agreement with OMNI across 35 years by summing photospheric magnetic flux over both bidirectionally open coronal-hole cells and *inward-only perimeter cells* of WSA grid width $w_{\mathrm{eff}} = 1^\circ\text{–}2^\circ$ adjacent to active regions, interpreting this finite-grid flux excess as a dynamically open, EUV-bright CH boundary layer. By Gauss's law, however, open magnetic flux at any instant $t$ equals the photospheric integral strictly over field lines that are open *at instant $t$*. For a dynamic perimeter strip $\mathcal{B}_w$ of physical angular width $w$ whose pixels spend a time-averaged fraction $\bar{f}_{\mathrm{open}} \in (0, 1)$ open (requiring $\bar{f}_{\mathrm{open}} \lesssim 0.5$ to remain EUV-bright via closed-loop plasma replenishment), the time-averaged open flux contributed by $\mathcal{B}_w$ satisfies the exact inequality
$$\langle\Phi_{\mathrm{open}}(\mathcal{B}_w)\rangle_t = \iint_{\mathcal{B}_w} \bar{f}_{\mathrm{open}}(\theta,\phi)\,|B_r(\theta,\phi)|\,R_\odot^2\,d\Omega \le \bar{f}_{\mathrm{open}}^{\max}\,\Phi_{\mathrm{perim}}(w). \tag{7}$$
Because $\Phi_{\mathrm{perim}}(w) \propto w$ for narrow strips around active-region CH boundaries (and Leisner et al. 2026 confirm $\Phi_{\mathrm{perim}}$ scales monotonically with grid spacing $\Delta$, vanishing as $\Delta \to 0$), matching their $100\%$-counted ($\bar{f}_{\mathrm{open}}\equiv 1$) flux at $w_{\mathrm{eff}} = 1^\circ\text{–}2^\circ$ with a genuinely partially open strip requires true physical width
$$w_{\mathrm{phys}} \ge \frac{w_{\mathrm{eff}}}{\bar{f}_{\mathrm{open}}}. \tag{8}$$
For $\bar{f}_{\mathrm{open}} \in [0.25, 0.50]$, $w_{\mathrm{phys}} \ge 2^\circ\text{–}8^\circ$ ($24\text{–}97\,\mathrm{Mm}$), well beyond a narrow separatrix layer. Moreover, at solar minimum—when active regions are absent and CH perimeter flux is negligible (Arge et al. 2024)—uncalibrated HMI LOS, GONG, and VSM maps still exhibit a $1.8\text{–}2.5\times$ open-flux deficit. Likewise, Heinemann et al. (2024)'s surface-area bound shows that supplying the Oct 2014 peak $\Phi = 1.0\times 10^{15}\,\mathrm{Wb}$ from uncalibrated quiet-Sun/CH fields ($B_{\mathrm{CH}} = 2.5\text{–}3.0\,\mathrm{G}$) would require $3.33\text{–}4.00\times 10^{12}\,\mathrm{km}^2$ ($54.8\text{–}65.8\%$ of the total solar surface $4\pi R_\odot^2 = 6.08\times 10^{12}\,\mathrm{km}^2$, vs. observed $12\text{–}16\%$).

#### 3.2 Unified Multi-Phase Closure Audit (Raw HMI LOS PFSS $R_{ss}=2.5\,R_\odot$)

We now test every individual mechanism and their physically constrained multiplicative combination against five benchmark epochs for raw SDO/HMI LOS PFSS ($R_{ss}=2.5\,R_\odot$)—using **zero fitted free parameters**:
- **Heliospheric cleaning:** Gauss-law unipolar/1-day or electron-strahl folding removal, minus Heinemann et al. (2024)'s published ICME flux-rope fractions ($5\%$ at solar minimum, $9\%$ at Cycle 24 maximum; already removed in Heinemann et al.'s Oct 2014 value $10.0\times 10^{14}\,\mathrm{Wb} = 3.556\,\mathrm{nT}\,\mathrm{au}^2$).
- **Physical HMI magnetogram calibration $K_{\mathrm{mag}}$:** From Petrie et al. (2025) and PSF-matched Sinjan et al. (2024) (Table in Sec. 2.3): $K_{\mathrm{mag}} \in [1.55, 1.73]$ at solar minimum, $[1.82, 2.05]$ at solar maximum, and $[1.68, 1.92]$ cycle-averaged.
- **Eclipse-constrained coronal outflow opening $K_{\mathrm{out}}$:** From Rice & Yeates (2026, Sec. V.4, 12 total solar eclipses, $R_{ss}=2.5\,R_\odot$), PFSS leaves a $45\%$ shortfall ($\mathrm{PFSS}/\mathrm{OSF}=0.55$) while eclipse-optimized Outflow Fields reduce it to $24\%$ ($\mathrm{Outflow}/\mathrm{OSF}=0.76$), giving the purely observational coronal opening ratio $K_{\mathrm{out}} = 0.76/0.55 = 1.3818$. (Rice & Yeates 2026 Sec. IV scaled HMI by the Liu et al. 2012 $1.4\times$ factor to match MDI, so relative to raw unscaled HMI their 22-year in-situ OSF benchmark [using the Frost et al. 2022 strahl-corrected dataset as plotted in Rice & Yeates 2026 Figs. 5 & 11] corresponds to required boost $R_{\mathrm{req}} = 1.40/0.55 = 2.545$.)

| Benchmark Epoch | Phase | Cleaned Obs [$\mathrm{nT}\,\mathrm{au}^2$] | Raw HMI PFSS($2.5$) | Required $R_{\mathrm{req}}$ | Outflow Only ($K_{\mathrm{out}}$) | Liu `rescl-Mr` $\times K_{\mathrm{out}}$ | $K_{\mathrm{mag}} \times K_{\mathrm{out}}$ [range] | Residual $R_{\mathrm{req}}/(K_{\mathrm{mag}} K_{\mathrm{out}})$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| CR 2098 (Jun–Jul 2010; Linker+2017) | Min/Rise | 1.605 | 0.655 | **2.45** | 1.38 | 2.12 | **2.27** [2.14, 2.39] | **1.08** |
| PSP E1–E5 (2018–2020; CDAWeb + Liu+2026) | Deep Min | 1.807 | 0.900 | **2.01** | 1.38 | 2.12 | **2.27** [2.14, 2.39] | **0.89** |
| Oct 2014 Peak (Heinemann+2024 + Liu+2026) | Max/Rev | 3.556 | 1.550 | **2.29** | 1.38 | 1.45 | **2.67** [2.51, 2.83] | **0.86** |
| CR 2163 (May 2015; Petrie+2025 + CDAWeb) | Max/Dec | 2.760 | 1.173 | **2.35** | 1.38 | 1.45 | **2.67** [2.51, 2.83] | **0.88** |
| 2000–2022 22-yr Avg (Frost+2022; Rice+2026) | All | — | — | **2.55** | 1.38 | 1.78 | **2.49** [2.32, 2.65] | **1.02** |

Two **zero-eyeballing** benchmark tests stand out:
- **CR 2163 (May 2015):** Multiplying Petrie et al. (2025)'s published calibrated PFSS($2.5\,R_\odot$) value ($6.0\times 10^{22}\,\mathrm{Mx} = 2.133\,\mathrm{nT}$, $K_{\mathrm{mag}} = 1.818$) by Rice & Yeates (2026)'s published $K_{\mathrm{out}} = 1.382$ predicts **$2.948\,\mathrm{nT}\,\mathrm{au}^2$**, compared to our NASA CDAWeb OMNI CR 2163 1-day Gauss flux of **$3.033\,\mathrm{nT}\,\mathrm{au}^2$** ($-2.8\%$) and ICME-cleaned **$2.760\,\mathrm{nT}\,\mathrm{au}^2$** ($+6.8\%$).
- **22-year full-cycle average (2000–2022):** Combining the midpoint of our PSF-matched Sinjan et al. (2024) and conservative Petrie et al. (2025) cycle-averaged calibration ($K_{\mathrm{mag,cyc}} = 1.771$) with $K_{\mathrm{out}} = 1.382$ predicts **$2.447\times$** vs. the published Frost et al. (2022) / Rice & Yeates (2026) unscaled-HMI required ratio **$2.545\times$** (residual $+4.0\%$).

Conversely, **every single-mechanism explanation fails decisively**:
- *Heliospheric bias alone* leaves a $2.0\text{–}2.5\times$ deficit at solar minimum (raw HMI) and $2.3\text{–}2.4\times$ at solar maximum, proved down to $0.046\,\mathrm{au}$ ($f_{\mathrm{rev}}\le 0.036$) and out to $|\lambda|=16.8^\circ$.
- *Eclipse-constrained coronal outflow alone* ($1.38\times$) leaves $31\text{–}46\%$ missing across all phases.
- *Magnetogram calibration alone* ($1.55\text{–}2.05\times$) leaves $15\text{–}35\%$ missing across all phases (e.g., Petrie et al. 2025's calibrated CR 2163 PFSS $2.133\,\mathrm{nT}$ still falls $23\%$ below ICME-cleaned $2.760\,\mathrm{nT}$).
- *Liu et al. (2026) `rescaled Mr` even combined with $K_{\mathrm{out}}$* gives only $1.45\times$ at solar maximum, leaving a $1.58\text{–}1.62\times$ deficit in Oct 2014 and CR 2163.
- *CH perimeter layers alone* (Arge et al. 2024; Leisner et al. 2026) fail at solar minimum and violate Eq. (8) unless $w_{\mathrm{phys}} \ge 2^\circ\text{–}8^\circ$.
- Note also the direct EUV CH-overlay benchmark in Linker et al. (2021) for CR 2101 (Sep 2010): raw HMI EUV-detected CH flux is $1.54\text{–}1.90\times 10^{22}\,\mathrm{Mx}$ ($0.55\text{–}0.68\,\mathrm{nT}$) vs. strahl-cleaned $1.71\,\mathrm{nT}$ ($R_{\mathrm{req}} = 2.53\text{–}3.12$, or $2.40\text{–}2.97$ after $5\%$ ICME removal); applying $K_{\mathrm{mag}} \approx 1.64$ plus Linker et al. (2021)'s own MHD CH-obscuration/boundary detection loss ($1/0.737 = 1.357$) yields $2.23\times$, closing CR 2101 within $8\text{–}25\%$ without unphysical CH expansion. During deep polar-reversal nulls (e.g., 2012–2013 in Liu et al. 2026 Fig. 6, where raw HMI `Mr` dipped to $0.45\text{–}0.75\,\mathrm{nT}$ vs. OMNI $1.8\text{–}2.2\,\mathrm{nT}$), $K_{\mathrm{mag}} K_{\mathrm{out}} \approx 2.7\text{–}2.9$ still leaves a $\sim 10\text{–}25\%$ residual where transient interchange reconnection and CME-opened flux can act as a secondary contributor.

## Verification

All analytical identities, Monte Carlo tests, exact quadrature proofs, full $\ell = 1\dots 30$ spectral PFSS integrations, NASA CDAWeb multi-spacecraft statistics, and multi-phase error-budget assertions are independently verified offline by [`verify.py`](./verify.py) (Python 3 stdlib + `numpy` + `scipy` only, zero network access, runtime $0.32\,\mathrm{s}$, exit code `0`), reading the SHA-256-verified compact dataset [`reduced_spacecraft_summary.json`](./reduced_spacecraft_summary.json) (`174,084` bytes, SHA-256 `9cfa1186c09a4943de83bc62ea1d8fe021ab7fabc6e0fe92f03d1fbea10487e9`).

The raw NASA CDAWeb HAPI download and deterministic reduction pipeline is preserved in `/workspace/work/PC-004222/fetch_cdaweb_data.sh` and `/workspace/work/PC-004222/reduce_cdaweb_data.py`, with exact HAPI URLs, UTC intervals, quality filters (`>= 600` 1-min pts/day, `>= 12` 1-hr pts/day, fill-value rejection, unbiased neighbor-polarity HCS-free rule, $0.0001\,\mathrm{au}$ cubic-spline ephemerides), and SHA-256 digests for all 20 raw CSV files stored inside `reduced_spacecraft_summary.json`.

Summary of assertions passed in `verify.py`:
- **Module 0 (Provenance):** Exact JSON SHA-256 match, 20 raw CDAWeb files audited (996,067 rows, 55.72 MB), unit conversion $1\,\mathrm{nT}\,\mathrm{au}^2 = 2.812294\times 10^{14}\,\mathrm{Wb}$ verified.
- **Module 1 (Analytic & MC Gauss-Law Audit):** Exact 3-factor identity verified to $\le 3.5\times 10^{-16}$ on $N=400{,}000$ synthetic 3D Gaussian/lognormal realizations; analytical $1/\mathcal{C}_{3\mathrm{D}}$ verified at Badman et al. Fig. 5 parameters ($1.170\times, 1.499\times$) and observed 3D widths ($1.226\times, 1.658\times$); exact divergence-free S-fold tube cut confirms exact signed flux conservation ($10.000000$) vs. $3.0\times$ unsigned overcounting.
- **Module 2 (Real 1-Min CDAWeb 0.046–1.00 au):** Exact 3-factor identity Eq. (1) asserted to $< 10^{-14}$ on all 205 individual HCS-free interior days (max error $3.83\times 10^{-16}$) and all pooled regimes (max error $3.00\times 10^{-16}$); radial conservation of $\Phi_{\mathrm{Gauss}}$ ($1.902$ vs. $1.949$, within $3\%$), PSM inflation ($1.246\text{–}1.551\times$), and ultra-close E22/E23 flux ($3.003, 3.839\,\mathrm{nT}\,\mathrm{au}^2$ at $R_{\min}=0.0459\,\mathrm{au}$, $f_{\mathrm{rev}}\le 0.036$) asserted.
- **Module 3 (Multi-Year & Out-of-Ecliptic Conservation):** OMNI benchmark validation (`CR 2163` raw 1-hr $3.540\,\mathrm{nT}$ matching Petrie et al. 2025 Fig. 17's $3.54\,\mathrm{nT}$; `Badman E1–E5` OMNI 1-day $1.689\,\mathrm{nT}\,\mathrm{au}^2$); 6-yr 3-spacecraft agreement within $2\%$; Solar Orbiter $|\lambda|\ge 10^\circ$ ($N=268\,\mathrm{d}$) vs. $|\lambda|<5^\circ$ ($N=155\,\mathrm{d}$) latitudinal invariance asserted within $3\%$ ($+1.71\%$).
- **Module 4 (Jensen & Filling Factor):** Exact quadrature verifies $\mathbb{E}[M_r]/\mathbb{E}[B_r] = 1$ to $<10^{-14}$ and $\mathbb{E}[|M_r|]/\mathbb{E}[|B_r|] > 1$ strictly for all $x>0$ ($\mathrm{FWHM}=85^\circ$); 1-parameter filling-factor fit to Liu et al. (2026) Table 1 verified ($k=1.3816$, $\mathrm{RMS}=0.0422$).
- **Module 5 (PFSS Transfer Matrix & Full $\ell=1\dots 30$ Spectral PFSS):** Pure axial dipole PFSS verified to $5.55\times 10^{-17}$; all 6 calibration laws verified at $B_0 \in \{0^\circ, 7.25^\circ\}$ ($<3.5\%$ tilt sensitivity), confirming opposite solar-cycle signatures of Liu et al. ($\mathrm{Max/Min}=0.683$) vs. Petrie et al. ($1.225\text{–}1.286$) and PSF-driven sign reversal of Sinjan et al. ($0.813 \to 1.133$).
- **Module 6 (Perimeter Bound & Multi-Phase Budget):** Exact CH perimeter duty-cycle bound ($w_{\mathrm{phys}} \ge 2^\circ\text{–}8^\circ$), Oct 2014 surface-area bound ($54.8\text{–}65.8\%$), zero-free-parameter CR 2163 ($2.948$ vs. $2.760\text{–}3.033\,\mathrm{nT}\,\mathrm{au}^2$) and 22-yr ($2.447$ vs. $2.545$) closures, all five epoch residuals within $\pm 15\%$, and failure of every single-mechanism model asserted.

Verbatim output from `python3 /workspace/submission/PC-004222/verify.py`:

```text
==============================================================================
MODULE 0: OFFLINE REDUCED NASA CDAWEB DATA INTEGRITY & PROVENANCE
==============================================================================
  Verified reduced_spacecraft_summary.json (174,084 bytes, SHA-256=9cfa1186c09a4943...)
  Raw NASA CDAWeb HAPI provenance: 20 CSV files, 996,067 rows, 55.72 MB
  Exact unit conversion: 1 nT au^2 = 2.812294e+14 Wb = 2.812294e+22 Mx

==============================================================================
MODULE 1: EXACT 3D GAUSS-LAW IDENTITY & SYNTHETIC SWITCHBACK / PSM AUDIT
==============================================================================
  Badman Fig.5 2D @ 0.13 au (s_a=0.56, s_b=0.00):
    1/C_3D_exact = 1.1698 (MC 1.1700), m_B/E[B] = 0.9316, PSM/Gauss(sym B) = 1.1698x, PSM/Gauss(lognorm B) = 1.0901x (3-factor err=2.0e-16)
  Badman Fig.5 2D @ 1.00 au (s_a=0.90, s_b=0.00):
    1/C_3D_exact = 1.4993 (MC 1.4987), m_B/E[B] = 0.6813, PSM/Gauss(sym B) = 1.4993x, PSM/Gauss(lognorm B) = 1.0198x (3-factor err=2.2e-16)
  Observed 3D PSP E1-E5 (s_a=0.530, s_b=0.356):
    1/C_3D_exact = 1.2261 (MC 1.2261), m_B/E[B] = 0.9131, PSM/Gauss(sym B) = 1.2261x, PSM/Gauss(lognorm B) = 1.1192x (3-factor err=0.0e+00)
  Observed 3D OMNI 1 au (s_a=0.879, s_b=0.489):
    1/C_3D_exact = 1.6584 (MC 1.6583), m_B/E[B] = 0.7584, PSM/Gauss(sym B) = 1.6584x, PSM/Gauss(lognorm B) = 1.2571x (3-factor err=3.5e-16)
  Exact divergence-free S-fold tube cut: signed_flux = 10.000000 (true 10.000000), unsigned_flux = 30.000000 (3.0x overcount!)

==============================================================================
MODULE 2: REAL NASA CDAWEB 1-MIN EXACT 3-FACTOR VERIFICATION (0.046-1.00 AU)
==============================================================================
  Regime                 | N_d | <R>   | Gauss  | 1m|Br| | f_rev | AppAs  | PSM    | PSM/G  | 1/C3D  | m/u   | ca/cb
  psp_e22                |   1 | 0.084 |  3.412 |  3.412 | 0.000 |  3.510 |  3.582 |  1.050 |  1.040 | 1.005 | 1.004  [dayMean G=3.412, PSM=3.584]
  psp_e17                |   1 | 0.066 |  1.049 |  2.102 | 0.275 |  1.065 |  2.411 |  2.299 |  2.131 | 1.075 | 1.004  [dayMean G=1.049, PSM=2.397]
  psp_e1_e3              |  30 | 0.193 |  2.029 |  2.072 | 0.031 |  2.134 |  2.528 |  1.246 |  1.215 | 1.017 | 1.008  [dayMean G=2.029, PSM=2.528]
  psp_e1_e5              |  48 | 0.188 |  1.902 |  1.939 | 0.030 |  2.001 |  2.520 |  1.325 |  1.211 | 1.085 | 1.009  [dayMean G=1.902, PSM=2.363]
  psp_cr34_mid           |   9 | 0.481 |  1.522 |  1.680 | 0.108 |  1.711 |  1.803 |  1.185 |  1.600 | 0.940 | 0.788  [dayMean G=1.631, PSM=2.363]
  psp_cr34_out           |  40 | 0.876 |  1.808 |  2.240 | 0.177 |  1.980 |  2.678 |  1.481 |  1.726 | 0.830 | 1.033  [dayMean G=1.792, PSM=2.787]
  omni_5cr               |  76 | 1.000 |  1.949 |  2.506 | 0.187 |  2.145 |  3.023 |  1.551 |  1.672 | 0.835 | 1.111  [dayMean G=1.955, PSM=3.032]
  Exact 3-factor identity verified on ALL 205 HCS-free interior days (max rel err = 3.83e-16) and ALL pooled regimes (max rel err = 3.00e-16).
  Ultra-close (<0.08 au, min 0.0459 au = 9.86 R_sun): E22 Gauss_6h=3.003 (f_rev=0.036), E23 Gauss_6h=3.839 (f_rev=0.029) nT au^2
  Averaging-timescale curves <| <R^2 B_R>_tau |> [nT au^2] (tau = 1m -> 1h -> 6h -> 12h -> 24h):
    psp_e22       : 1m:3.289 -> 60m:3.279 -> 360m:3.210 -> 720m:3.198 -> 1440m:3.209
    psp_e1_e5     : 1m:1.884 -> 60m:1.845 -> 360m:1.833 -> 720m:1.829 -> 1440m:1.823
    psp_cr34_out  : 1m:2.140 -> 60m:1.963 -> 360m:1.702 -> 720m:1.591 -> 1440m:1.476
    omni_5cr      : 1m:2.287 -> 60m:2.114 -> 360m:1.854 -> 720m:1.740 -> 1440m:1.644

==============================================================================
MODULE 3: MULTI-YEAR MULTI-SPACECRAFT CONSERVATION & OUT-OF-ECLIPTIC TEST
==============================================================================
  CR 2098 OMNI: R^2 1d=1.680, raw|Bx| 1d=1.627, 1h=2.053 (Linker+2017: 1.67 / 2.07)
  CR 2163 OMNI: R^2 1d=3.033, raw|Bx| 1d=2.981, raw 1h=3.540 (Petrie+2025 Fig.17: 3.54)
  Badman E1-E5 (2018-10-31..2020-06-30): OMNI 1d=1.689 (raw 1.695, Liu+2026 ~1.65-1.70), PSP<0.3au 1d=1.762 vs date-matched OMNI=1.854
  8-yr (2018-2025): OMNI=2.264, PSP<0.3au=2.281 (date-matched OMNI=2.339, ratio=0.975)
  6-yr (2020-2025): OMNI=2.440, PSP<0.3au=2.422, SolO=2.409
  2025 SC25 surge:  OMNI=3.381, PSP<0.3au=3.156, SolO=3.186
  SolO out-of-ecliptic |lat|>=10 deg (N=268d, <|lat|>=14.26 deg, max=16.83 deg): SolO=3.090+-0.076 vs OMNI=3.297+-0.113 (ratio=0.9372)
  SolO 2025-2026 |lat|<5 deg (N=155d): SolO=2.922 vs OMNI=3.172 (ratio=0.9214) => latitudinal ratio hi/lo = 1.0171 (+1.71%)
  PSP R<0.13 au (N=86d, <R>=0.0897 au): PSP=2.293 vs OMNI=2.456 (ratio=0.9333)

==============================================================================
MODULE 4: EXACT JENSEN THEOREM ON M_r & FILLING-FACTOR LAW (LIU+2026 TABLE 1)
==============================================================================
  Exact Quadrature Verification of Jensen Theorem (Gaussian tilt FWHM=85 deg):
    x = 0.0: E[M_r]/E[B_r] = 1.000000000000000, E[|M_r|]/E[|B_r|] = 1.000000
    x = 0.4: E[M_r]/E[B_r] = 1.000000000000000, E[|M_r|]/E[|B_r|] = 1.007222
    x = 0.6: E[M_r]/E[B_r] = 1.000000000000000, E[|M_r|]/E[|B_r|] = 1.024076
    x = 0.8: E[M_r]/E[B_r] = 1.000000000000000, E[|M_r|]/E[|B_r|] = 1.088215
    x = 0.9: E[M_r]/E[B_r] = 1.000000000000000, E[|M_r|]/E[|B_r|] = 1.220158
  Liu+2026 Table 1 (16 annuli x<=0.80):
    1-param filling-factor law y = 1 + 1.3816 x^2: RMS = 0.0422 (3-param quad RMS = 0.0277)
    Implied filling factor f = (eta_tr/eta_los)^2 / (1+k)^2: 0.176 (ratio=1.0) to 0.346 (ratio=1.4)

==============================================================================
MODULE 5: EXACT PFSS SPHERICAL-HARMONIC CENTER-TO-LIMB TRANSFER & FULL-L TEST
==============================================================================
  Exact PFSS source-surface transfer weights (Rss=2.5): W1=0.5814, W2=0.2649, W3=0.1119 (W3/W1=0.1924)
  Full-l PFSS axial-dipole validation: err = 5.55e-17
  Law                    | A_ax   | A_eq   | PFSS_Min | B0=7.25 | PFSS_Max | B0=7.25 | Max/Min
  Liu+2026 Table 1       |  1.543 |  1.228 |   1.5333 |  1.5340 |   1.0466 |  1.0780 |   0.683
  Petrie+2025 (2.0-1.5)  |  1.731 |  1.922 |   1.6096 |  1.6163 |   1.9714 |  1.9671 |   1.225
  Petrie+2025 (2.15-1.5) |  1.801 |  2.049 |   1.6425 |  1.6513 |   2.1129 |  2.1073 |   1.286
  Wang+2022 / Ulrich92   |  3.000 |  4.000 |   2.4692 |  2.4959 |   4.2925 |  4.2635 |   1.738
  Sinjan24 no-PSF 362km  |  1.499 |  1.346 |   1.6120 |  1.6154 |   1.3104 |  1.3137 |   0.813
  Sinjan24 PSF ~762km    |  1.665 |  1.804 |   1.6416 |  1.6525 |   1.8595 |  1.8530 |   1.133

==============================================================================
MODULE 6: CH PERIMETER DUTY-CYCLE BOUND & UNIFIED MULTI-PHASE CLOSURE AUDIT
==============================================================================
  CH perimeter duty-cycle bound: matching w_eff=1-2 deg (100% counted) with partially open
    EUV-bright strip (f_open=0.25-0.50) requires true physical width w_phys >= 2-8 deg.
  Oct 2014 area bound (Phi=1e15 Wb, B_CH=2.5 G): A_req=4.00e12 km^2 (65.8% of solar surface)
  Oct 2014 area bound (Phi=1e15 Wb, B_CH=3.0 G): A_req=3.33e12 km^2 (54.8% of solar surface)

  Rice & Yeates (2026) eclipse-constrained coronal outflow factor: K_out = 0.76/0.55 = 1.3818
  EXACT zero-free-parameter CR 2163 test: raw HMI=1.173, Petrie-cal=2.133 (K_mag=1.818),
    Petrie-cal * K_out = 2.948 nT au^2 vs OMNI 1d=3.033 (ICME-clean=2.760) -> residual 0.936
  EXACT 22-yr (2000-2022) Frost+2022/Rice+2026 test: R_req(raw HMI)=2.545, K_mag_cyc(1.771) * K_out(1.382) = 2.447 -> residual 1.040

  Benchmark Epoch              | Obs_cln | RawHMI | R_req | Outflow | Liu*Out | Mag*Out [lo, hi]   | Resid
  CR 2098 (2010 min/rise)      |   1.605 |  0.655 |  2.45 |    1.38 |    2.12 |  2.27 [2.14,2.39] |  1.08
  PSP E1-E5 (2018-2020 min)    |   1.807 |  0.900 |  2.01 |    1.38 |    2.12 |  2.27 [2.14,2.39] |  0.89
  Oct 2014 (SC24 reversal)     |   3.556 |  1.550 |  2.29 |    1.38 |    1.45 |  2.67 [2.51,2.83] |  0.86
  CR 2163 (May 2015 max/dec)   |   2.760 |  1.173 |  2.35 |    1.38 |    1.45 |  2.67 [2.51,2.83] |  0.88
  2000-2022 22-yr avg (raw)    |   2.545 |  1.000 |  2.55 |    1.38 |    1.78 |  2.49 [2.32,2.65] |  1.02

==============================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in 0.32 s (exit 0).
==============================================================================
```

## Sources

All sources below were opened and verified directly from primary text/LaTeX/HTML/figures:

1. **Linker, J. A., Caplan, R. M., Downs, C., et al. (2017)**, *The Open Flux Problem*, Astrophys. J. 848:70, `https://arxiv.org/abs/1708.02342` (Abstract, Tables 1–2, Sec. 4: CR 2098 PFSS $0.62\text{–}0.83\,\mathrm{nT}$, HMI LOS $0.65\text{–}0.66\,\mathrm{nT}$, HMI Vector $0.80\,\mathrm{nT}$, ACE strahl $1.69\,\mathrm{nT}$, OMNI 1-day $1.67\,\mathrm{nT}$).
2. **Badman, S. T., Bale, S. D., Rouillard, A. P., et al. (2021)**, *Measurement of the open magnetic flux in the inner heliosphere down to 0.13AU*, Astron. Astrophys. 650:A18, `https://arxiv.org/abs/2009.06844` (Secs. 2.3–2.6, 3.2–3.4, Figs. 4–10, Table 1, Appendices A–C: PSM $2.5^{+0.3}_{-0.6}\,\mathrm{nT}\,\mathrm{au}^2$ at PSP $<0.3\,\mathrm{au}$ and $2.7\text{–}2.9\,\mathrm{nT}\,\mathrm{au}^2$ at STEREO-A/Wind $1\,\mathrm{au}$, ADAPT PFSS $1.2\text{–}1.8\,\mathrm{nT}\,\mathrm{au}^2$).
3. **Linker, J. A., Heinemann, S. G., Temmer, M., et al. (2021)**, *Coronal Hole Detection and Open Magnetic Flux*, Astrophys. J. 918:21, `https://arxiv.org/abs/2103.05837` (Secs. III–IV: CR 2101 strahl-cleaned $1.71\,\mathrm{nT}$, full-Sun CH flux $0.43\text{–}0.77\,\mathrm{nT}$, MHD PSI-MIDM recovery $73.7\%$).
4. **Wang, Y.-M., Ulrich, R. K., & Harvey, J. W. (2022)**, *Magnetograph Saturation and the Open Flux Problem*, Astrophys. J. 926:113, `https://doi.org/10.3847/1538-4357/ac4491` (Sec. 2: Ulrich 1992 saturation $\delta^{-1}(\rho)=4.5-2.5\sin^2\rho$, cross-observatory dipole discrepancies).
5. **Badman, S. T., Brooks, D. H., Poirier, N., et al. (2022)**, *Constraining Global Coronal Models with Multiple Independent Observables*, Astrophys. J. 932:135, `https://arxiv.org/abs/2201.11818` (PSP E1–E3 multi-metric PFSS tension).
6. **Raouafi, N. E., Matteini, L., Squire, J., et al. (2023)**, *Parker Solar Probe: Four Years of Discoveries at Solar Cycle Minimum*, Space Sci. Rev. 219:8, `https://arxiv.org/abs/2301.02727` (Sec. 5.1: persistence of open flux deficit down to $0.13\,\mathrm{au}$).
7. **Yoshida, M., Shimizu, T., & Toriumi, S. (2023)**, *Which Component of Solar Magnetic Field Drives the Evolution of Interplanetary Magnetic Field over the Solar Cycle?*, Astrophys. J. 950:156, `https://doi.org/10.3847/1538-4357/acd053` (HMI LOS PFSS deficit and Nov 2014 equatorial dipole surge).
8. **Heinemann, S. G., Owens, M. J., Temmer, M., et al. (2024)**, *On the Origin of the sudden Heliospheric Open Magnetic Flux Enhancement during the 2014 Pole Reversal*, Astrophys. J. 965:151, `https://arxiv.org/abs/2402.12805` (Secs. II.4, III.1, IV: 1995–2022 folded/ICME audit [$5\%$ min, $9\%$ C24 max], Oct 2014 cleaned OMF $10\times 10^{14}\,\mathrm{Wb}$, CH flux $14\text{–}32\%$, PFSS $36\text{–}76\%$, surface-area bound).
9. **Arge, C. N., Leisner, A., Wallace, S., & Henney, C. J. (2024)**, *Proposed Resolution to the Solar Open Magnetic Flux Problem*, Astrophys. J. 964:115, `https://arxiv.org/abs/2304.07649` (Secs. III–IV: WSA $2^\circ$ inward-only CH perimeter-cell flux).
10. **Sinjan, J., Solanki, S. K., Hirzberger, J., Riethmüller, T. L., & Przybylski, D. (2024)**, *Magnetograms underestimate even unipolar magnetic flux nearly everywhere on the solar disk*, Astron. Astrophys. 690:A341, `https://arxiv.org/abs/2407.08368` (Sec. 6.1, Fig. 5: MURaM + SPINOR/MILOS Fe I 6173 Å, SDO/HMI 362 km pixel-binned vs. SO/PHI-FDT 762 km retrieval efficiency $\eta(\mu)$).
11. **Petrie, G. J. D., Blanco Rodríguez, J., Martínez Pillet, V., Uitenbroek, H., & Scherrer, P. H. (2025)**, *Calibrating HMI Magnetograms Using an End-to-end Magnetograph Model*, Astrophys. J. Suppl. Ser. 278:55, `https://doi.org/10.3847/1538-4365/adcf9f` (Secs. 4–6, Figs. 10, 14–17: MURaM + RH + SOPHISM quiet-Sun calibration $>2\times$ at $\mu=1$ to $>1.5\times$ at $\mu=0.25$; CR 2163 PFSS($2.5\,R_\odot$) $3.3\to 6.0\times 10^{22}\,\mathrm{Mx}$, OMNI 1-hr $3.54\,\mathrm{nT}$).
12. **Calchetti, D., Solanki, S. K., Hirzberger, J., et al. (2025)**, *The first out-of-ecliptic observations of the polar magnetic field of the Sun*, arXiv preprint `https://arxiv.org/abs/2512.03611` (Mar–Apr 2025 SO/PHI-HRT polar flux densities at $|\lambda|=15.6^\circ\text{–}16.7^\circ$ and $\mu<0.25$ foreshortening loss).
13. **Liu, Y., Arge, C. N., Jones, S. I., Leisner, A., Chen, R., & Hoeksema, J. T. (2026)**, *Synoptic Maps of Solar Magnetic Field and Open Magnetic Flux*, Astrophys. J. 1000:1, `https://doi.org/10.3847/1538-4357/ae472d` (Secs. 3.2–4, Table 1, Figs. 3–6: HMI `Mr`, `rescaled Mr`, `Br`, and `Composite` PFSS vs. OMNI 2010–2024).
14. **Leisner, A., Arge, C. N., Liu, Y., Antiochos, S. K., Wallace, S., & Zhang, J. (2026)**, *The Effect of Spatial Resolution on the Wang–Sheeley–Arge Model Unsigned Open Flux Prediction*, Astrophys. J. 1000:113, `https://doi.org/10.3847/1538-4357/ae45a0` (35-yr WSA resolution study $0.75^\circ\text{–}5^\circ$, convergence to outer-boundary flux as $\Delta\to 0$).
15. **Rice, O. E. K., & Yeates, A. R. (2026)**, *Global Coronal Equilibria with Solar Wind Outflow II – Optimizing the Outflow Model*, Astrophys. J., `https://arxiv.org/abs/2603.22159` (Secs. IV–V.4, Figs. 5 & 11: 12 eclipses vs. Frost et al. 2022 OSF 2000–2022; $R_{ss}=2.5\,R_\odot$ shortfall reduced from $45\%$ [PFSS] to $24\%$ [Outflow] using MDI + $1.4\times$-scaled HMI).
16. **Wu, Z., et al. (2026)**, *A Non-Spherical Model for the Solar Coronal Magnetic Field*, Astrophys. J., `https://arxiv.org/abs/2604.01028` (concave NSSS beneath helmet streamers).
17. **Wang, S., Shen, F., Yang, Y., Feng, X., & He, J. (2026)**, *Optimization Algorithm for Determining the Source Surface Radius Based on Parker Solar Probe in situ Measurements from Encounters 1 to 19*, arXiv preprint `https://arxiv.org/abs/2607.00459` (conflicting solar-cycle trend of flux-matched vs. eclipse-matched spherical $R_{ss}$).
18. **NASA CDAWeb HAPI Archival Spacecraft Datasets** (`https://cdaweb.gsfc.nasa.gov/hapi/data`): `PSP_FLD_L2_MAG_RTN_1MIN`, `PSP_COHO1HR_MERGED_MAG_PLASMA`, `PSP_HELIO1HR_POSITION`, `SOLO_COHO1HR_MERGED_MAG_PLASMA`, `SOLO_HELIO1HR_POSITION`, `OMNI_HRO_1MIN`, `OMNI2_H0_MRG1HR`, `EARTH_HELIO1HR_POSITION` (exact URLs, time windows, and SHA-256 digests recorded in `reduced_spacecraft_summary.json`).

## Comparison with known results

- **Prior Physics Commons submissions:** Verified via GitHub API searches on `OpenRSI-Foundation/physics-commons` (`PC-4222` and `PC-004222` in title) that there are **0 prior submissions** for PC-4222 / PC-004222.
- **Versus Badman et al. (2021) (A&A 650:A18, `arXiv:2009.06844`):** Badman et al. concluded that heliospheric open flux down to $0.13\,\mathrm{au}$ is $\Phi_H = 2.5^{+0.3}_{-0.6}\,\mathrm{nT}\,\mathrm{au}^2$ (rising to $2.7\text{–}2.9\,\mathrm{nT}\,\mathrm{au}^2$ at $1\,\mathrm{au}$), attributing lower 1D means to "underestimation" by vector fluctuations. Our exact 3-factor Gauss-law identity Eq. (1) proves the opposite sign: Badman et al.'s PSM and Appendix A $B_N$-rotation systematically *overestimate* Gauss-law flux by $1.246\text{–}1.325\times$ at PSP $<0.3\,\mathrm{au}$ and $1.551\times$ at $1\,\mathrm{au}$ due to radial decay of 3D directional coherence $\mathcal{C}_{3\mathrm{D}}$ ($0.826\to 0.598$). Correcting this bias brings the 2018–2020 PSP inner-heliospheric flux down to $1.76\text{–}1.90\,\mathrm{nT}\,\mathrm{au}^2$ ($1.6\text{–}1.8\,\mathrm{nT}\,\mathrm{au}^2$ ICME-cleaned), matching contemporaneous $1\,\mathrm{au}$ OMNI ($1.69\text{–}1.95\,\mathrm{nT}\,\mathrm{au}^2$) and Liu et al. (2026) while eliminating Badman et al.'s residual radial rise from $0.13$ to $1\,\mathrm{au}$.
- **Versus Liu et al. (2026) (ApJ 1000:1, `doi:10.3847/1538-4357/ae472d`):** Liu et al. attributed their empirical $B_r/M_r$ curve (Table 1) to non-radial magnetic tilt and seething horizontal fields (Sec. 3.2.2), and argued that `HMI Br` closes the deficit at solar minimum while failing by $\sim 2\times$ at solar maximum. Our Theorem 2.1 disproves the tilt-underestimation mechanism (proving $\mathbb{E}[M_r]=\mathbb{E}[B_r]$ and $\mathbb{E}[|M_r|]\ge\mathbb{E}[|B_r|]$), Eq. (4) demonstrates that Table 1 matches HMI's $f_{\mathrm{inv}}=1$ filling-factor inflation $1 + 1.382 x^2$, and our full-$\ell$ PFSS transfer calculation explains quantitatively why their limb-peaked curve boosts solar minimum by $1.533\times$ yet collapses to $1.047\times$ at solar maximum—leaving a $\sim 1.6\times$ solar-maximum shortfall even after adding eclipse-constrained coronal outflow.
- **Versus Sinjan et al. (2024) (`arXiv:2407.08368`), Petrie et al. (2025) (`doi:10.3847/1538-4365/adcf9f`), and Wang et al. (2022) (`doi:10.3847/1538-4357/ac4491`):** Published magnetogram calibrations appeared mutually contradictory in center-to-limb slope sign. We show that matching HMI's $\sim 1''$ optical PSF reconciles Sinjan et al. (2024) ($762\,\mathrm{km}$ FDT curve: $1.64\times$ SolMin, $1.86\times$ SolMax) with Petrie et al. (2025) ($1.61\text{–}1.64\times$ SolMin, $1.97\text{–}2.11\times$ SolMax), while separating both from MWO/WSO Fe I 5250 Å saturation (Wang et al. 2022: $2.47\times$ SolMin, $4.29\times$ SolMax). Furthermore, unlike Petrie et al. (2025) alone (whose calibrated CR 2163 PFSS of $2.133\,\mathrm{nT}$ still fell $23\text{–}30\%$ short of OMNI 1-day/ICME-cleaned flux), combining their calibration with Rice & Yeates (2026)'s eclipse-constrained outflow factor ($1.382\times$) closes CR 2163 to within $3\text{–}7\%$ without violating coronal morphology.
- **Versus Heinemann et al. (2024) (`arXiv:2402.12805`), Arge et al. (2024) (`arXiv:2304.07649`), Leisner et al. (2026) (`doi:10.3847/1538-4357/ae45a0`), and Rice & Yeates (2026) (`arXiv:2603.22159`):** We extend Heinemann et al.'s 2014 pole-reversal conclusion into Cycle 25 using PSP E22/E23 ($0.046\,\mathrm{au}$) and out-of-ecliptic Solar Orbiter ($|\lambda|=10^\circ\text{–}17^\circ$), confirming the high solar-maximum open flux is real down to $10\,R_\odot$ and out of the ecliptic. We derive the exact Gauss-law duty-cycle bound Eq. (8) constraining Arge et al. / Leisner et al.'s perimeter-layer hypothesis ($w_{\mathrm{phys}} \ge 2^\circ\text{–}8^\circ$), and show that combining Rice & Yeates (2026)'s eclipse-constrained coronal outflow ($1.382\times$) with PSF-inclusive radiative-transfer HMI calibration ($1.55\text{–}2.05\times$) resolves the $24\%$ residual left open by Rice & Yeates (2026) (which had only used Liu et al. 2012's $1.4\times$ MDI/HMI scaling), closing all five multi-phase PFSS($2.5\,R_\odot$) benchmarks to within $\pm 15\%$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-079 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
