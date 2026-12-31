## Result

No laser–electron collision experiment through December 2026 has yet measured nonlinear trident ($e^- \to e^- e^- e^+$) in a short-pulse ($\xi \gtrsim 1$) regime where the one-step (off-shell intermediate photon plus final-electron Pauli exchange) contribution rivals the two-step (sequential nonlinear Compton + Breit–Wheeler) process. Consequently, an empirical detection or exclusion measurement remains unperformed. Within this open landscape, we establish **two quantitative theoretical and phenomenological results**—along with explicit negative / narrowing results on where simplified approximations fail—directly governing experimental detection of the one-step contribution:

### 1. Exact CCF Strong-Field QED Reanalysis & 2D-Lattice Crystal-Cascade Modeling of CERN NA63 (`arXiv:2307.03464`)

Replacing CERN NA63's Weizsäcker–Williams (WW) virtual-photon model (`2307.03464` Eqs. (14), (17)–(19)) with the exact tree-level constant-crossed-field (CCF) direct plus exchange one-step differential rates (`1711.04344`, `1912.11017`, `2605.12479`), and propagating $200\text{ GeV}$ electrons through a full 2D-lattice Boris-pusher crystal cascade (including Peng 1996 / Doyle–Turner axial continuum potentials, multi-photon radiation reaction, incoherent Bethe–Heitler + Kelner processes, secondary-lepton energy loss, and spectrometer acceptance), establishes three findings—including an explicit **withdrawal** of claims about NA63 Fig. 10's high-energy excess:

1. **Model-independent local sign-reversal theorem (refuting NA63's $\sim 10\%$ WW accuracy claim):** In exact tree-level CCF QED, the integrated direct one-step rate $I_{1,\rm dir}(\chi)$ is strictly negative below $\chi_*^{\rm dir} = 23.07$ and the total one-step rate $I_{1,\rm tot}(\chi) = I_{1,\rm dir}(\chi) + I_{1,\rm ex}(\chi)$ (including negative final-electron Pauli exchange) remains strictly negative below $\chi_*^{\rm tot} = 27.20$ (evaluated on our $12\times 12\times 18$ CCF spline; consistent with `1711.04344` Fig. 6). In contrast, NA63's WW rate $I_{\rm WW}(\chi; k_{b_{\min}}=1.0)$ is strictly positive for all $\chi > 0$:
   - $\chi = 0.5$: $I_{1,\rm tot} = -3.5374\times 10^{-7}$ vs. $I_{\rm WW} = +6.7800\times 10^{-5}$ ($I_{\rm WW}/I_{1,\rm tot} = -191.66$);
   - $\chi = 1.0$: $I_{1,\rm tot} = -1.0163\times 10^{-4}$ vs. $I_{\rm WW} = +1.8848\times 10^{-3}$ ($I_{\rm WW}/I_{1,\rm tot} = -18.55$);
   - $\chi = 2.4$ (Ge$\langle 110\rangle$ $300\text{ K}$ peak): $I_{1,\rm tot} = -2.8850\times 10^{-3}$ ($\text{dir} = -1.880\times 10^{-3}$, $\text{ex} = -1.005\times 10^{-3}$) vs. $I_{\rm WW} = +1.9575\times 10^{-2}$ (**opposite sign, $6.79\times$ larger**);
   - $\chi = 4.0$ (Ge$\langle 110\rangle$ $100\text{ K}$ peak): $I_{1,\rm tot} = -7.3857\times 10^{-3}$ vs. $I_{\rm WW} = +4.6577\times 10^{-2}$ (**opposite sign, $6.31\times$ larger**);
   - $\chi = 13.0$ (W$\langle 111\rangle$ $300\text{ K}$ peak): $I_{1,\rm tot} = -1.2375\times 10^{-2}$ vs. $I_{\rm WW} = +1.6941\times 10^{-1}$ (**opposite sign, $13.69\times$ larger**).
   Because every crystal trajectory in Ge$\langle 110\rangle$ ($300\text{ K}$ or $100\text{ K}$) and W$\langle 111\rangle$ ($300\text{ K}$) samples $0 < \chi(\mathbf{r}_\perp, E) \le 13.16 < \chi_*^{\rm tot}$, replacing NA63's positive WW kernel with exact CCF direct+exchange QED reverses the sign of the total coherent one-step shift and reduces its magnitude by $6.3\times\text{--}8.3\times$ after trajectory averaging, refuting NA63's assertion (`2307.03464` Sec. III.B) that WW agrees within $\sim 10\%$ of a consistent QED treatment.
2. **2D-lattice crystal-cascade reproduction of bulk yields and energy loss, and withdrawal of Fig. 10 high-energy excess claims:** Our Peng (1996) / Doyle–Turner 2D continuum potentials reproduce NA63's published potential depths and peak fields ($U_{\rm depth} = 217.3\text{ eV}, \chi_{\max} = 2.37$ vs. NA63 $215\text{ eV}, 2.4$ for Ge$\langle 110\rangle$ $300\text{ K}$, with cell average $\langle\chi\rangle = 0.161 \ll \chi_{\max}$; $\chi_{\max} = 4.04$ for Ge$\langle 110\rangle$ $100\text{ K}$; $\chi_{\max} = 13.16$ for W$\langle 111\rangle$ $300\text{ K}$). Propagating $60{,}000$ electrons through $400\,\mu\text{m}$ Ge$\langle 110\rangle$ ($300\text{ K}$) eliminates the $\sim 700\times$ overprediction of naive uniform-field estimates:
   - Primary electron energy loss: $24.0\%$ lose $>90\text{ GeV}$ (aligned) vs. $1.2\%$ (amorphous), consistent with NA63 Fig. 2 ($\sim 24\text{--}28\%$);
   - Accepted two-step+incoherent yield: $4.1731\times 10^{-4}$ (amorphous, NA63 $5.31\times 10^{-4}$) and $7.5159\times 10^{-3}$ (aligned, NA63 $6.49\times 10^{-3}$, ratio $1.16\times$ before NA63's unpublished 8-plane MIMOSA pixel-merging/tracking efficiency);
   - Total aligned WW shift: $+6.459\times 10^{-5}$ ($+0.86\%$) vs. NA63's $+6.06\times 10^{-5}$ ($+0.93\%$), with Bins 3–5 ($66.7\text{--}133.3\text{ GeV}$) matching NA63 closely ($+1.30\%, +1.99\%, +1.79\%$ vs. NA63 $+1.71\%, +1.36\%, +2.02\%$);
   - **Critical discrepancy in Fig. 10 Bins 6–8 ($133.3\text{--}200.0\text{ GeV}$) — conclusion withdrawn:** Even an analytic **zero-energy-loss, $100\%$-acceptance** static spatial average of NA63's published WW formula (`2307.03464` Eqs. (14), (17)–(18)) yields only $4.13\times 10^{-6}$ in Bin 7 ($155.6\text{--}177.8\text{ GeV}$) and $2.03\times 10^{-7}$ in Bin 8 ($177.8\text{--}200.0\text{ GeV}$), which are **$1.47\times$ and $7.32\times$ below** NA63's published accepted WW curve shifts ($6.07\times 10^{-6}$ and $1.48\times 10^{-6}$). With full $400\,\mu\text{m}$ radiation loss and acceptance, our crystal cascade yields WW shifts of $+2.41\%$ ($3.61\times 10^{-6}$) in Bin 6 and $+1.30\%$ ($4.34\times 10^{-7}$) in Bin 7 versus NA63's $+11.48\%$ ($1.32\times 10^{-5}$) and $+29.86\%$ ($6.07\times 10^{-6}$). Because our independent implementation of NA63's published formulas does not reproduce NA63's WW curve in Bins 6–8 (which depends on NA63's private simulation sampler and full 8-plane MIMOSA track-reconstruction/hit-merging code), we **withdraw all quantitative conclusions regarding NA63's Fig. 10 ($155.6\text{--}177.8\text{ GeV}$) excess**.
3. **Qualified crystal-cascade one-step estimates (replacing withdrawn uniform-field $\epsilon_1$ values):** Using our 2D-lattice crystal-cascade model with surrogate spectrometer acceptance (explicitly qualified as a surrogate-acceptance cascade estimate, not an exact reproduction of NA63's Fig. 14 curves):
   - $400\,\mu\text{m}$ Ge$\langle 110\rangle$ ($300\text{ K}$): $\epsilon_{\rm WW} = +0.86\%$ ($+6.459\times 10^{-5}$) vs. $\epsilon_{\rm QED} = \mathbf{-0.12\%}$ ($-9.055\times 10^{-6}$; $\text{dir} = -5.71\times 10^{-6}$, $\text{ex} = -3.35\times 10^{-6}$; $\text{WW}/\text{QED} = -7.13$);
   - $50\,\mu\text{m}$ Ge$\langle 110\rangle$ ($100\text{ K}$, $N=120\text{k}$): base $3.0015\times 10^{-4}$ (NA63 Fig. 14 top $3.87\times 10^{-4}$), $\epsilon_{\rm WW} = +12.42\%$ (NA63 $+6.32\%$) vs. $\epsilon_{\rm QED} = \mathbf{-1.98\%}$ ($-5.930\times 10^{-6}$; $\text{WW}/\text{QED} = -6.29$);
   - $10\,\mu\text{m}$ W$\langle 111\rangle$ ($300\text{ K}$, $N=120\text{k}$): base $5.0532\times 10^{-4}$ (NA63 Fig. 14 bottom $3.03\times 10^{-4}$), $\epsilon_{\rm WW} = +18.07\%$ (NA63 $+9.18\%$) vs. $\epsilon_{\rm QED} = \mathbf{-2.17\%}$ ($-1.097\times 10^{-5}$; $\text{WW}/\text{QED} = -8.32$).

### 2. Nuisance-Profiled Short-Pulse Discriminability & Exact Finite-Pulse Beyond-LCFA Refutation of the LCFA-Baseline Window

Evaluating linearly polarized Gaussian pulses $a(\phi) = \xi_0 \sin\phi\,e^{-(\phi/\mathcal{T})^2}$ ($\lambda = 800\text{ nm}$, $\mathcal{T} = 2\tau_{\rm FWHM}[\text{fs}]$) with both (i) exact CCF direct+exchange one-step + nonlocal LCFA two-step (plane-wave and 3D Gaussian focal-spot averaged, $\beta = w_0^2/(2\sigma_e^2) = 1.0$) and (ii) **exact finite-pulse plane-wave Volkov 1D-FFT two-step** ($\mathbb{P}_{2,\rm exact}$) and exact finite-pulse $\mathbb{P}^{11}$ spectra, after **identical $(\xi + \text{linear positron tilt})$ profiling**, establishes three quantitative conclusions—explicitly **dropping** the claim that an LCFA-baseline joint-spectrum window clears detector systematics without calibration:

1. **Systematics no-go for total yield and 1D positron-tilt collapse (within LCFA):**
   - For total-yield detection at $5\sigma$, $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = |\epsilon_1|/(5 S_\xi)$ is $0.015\%\text{--}0.016\%$ at LUXE-like parameters ($16.5\text{ GeV}, 30\text{ fs}, \xi_0=5$; $\epsilon_1 = -0.65\%$ to $-0.72\%$) and only $0.069\%\text{--}0.413\%$ even at $50\text{--}250\text{ GeV}$, $3\text{--}5\text{ fs}$, $\xi_0 = 5\text{--}10$—far tighter than typical few-percent laser-amplitude uncertainties.
   - Profiling an unconstrained linear positron efficiency slope $f(s_3) \propto e^{c(s_3 - \bar{s}_3)}$ together with peak $\xi$ collapses 1D positron spectral residuals $\Delta_{\rm rms}^{(1\mathrm{D})}(\xi+\text{tilt})$ to $0.003\%\text{--}0.005\%$ at $16.5\text{ GeV}, 30\text{ fs}$ and $0.035\%\text{--}0.278\%$ across $50\text{--}250\text{ GeV}$, $3\text{--}5\text{ fs}$.
   - Measuring the 2D joint spectrum $p(s_1, s_2)$ lifts this positron-tilt degeneracy by a statistical information gain $G_t = D_{\rm KL}^{\rm prof}[e^+e^-e^-] / D_{\rm KL}^{\rm prof}[e^+] = \mathbf{43.7\times\text{--}81.8\times}$ across all $3\text{--}5\text{ fs}$ benchmarks ($22.2\times\text{--}41.3\times$ at $16.5\text{ GeV}, 30\text{ fs}$), raising LCFA-model 2D residuals to $\mathbf{0.593\%\text{--}2.037\%}$ at $100\text{--}250\text{ GeV}$, $3\text{--}4\text{ fs}$, $\xi_0 = 5\text{--}10$ ($N_{e^+}^{\min}(5\sigma) = 6.03\times 10^4\text{--}7.10\times 10^5$).
2. **Decisive refutation of the calibration-free LCFA-baseline window claim (exact finite-pulse two-step vs. LCFA after identical $(\xi+\text{tilt})$ profiling):** Comparing the exact finite-pulse plane-wave two-step spectrum $\mathbb{P}_{2,\rm exact}(s_1, s_2)$ directly against the LCFA two-step baseline $\mathbb{P}_{2,\rm LCFA}(s_1, s_2)$ across **all six** short-pulse benchmarks (`50–250 GeV`, `3–5 fs`, $\xi_0 = 5, 10$) after the exact same $(\xi + \text{tilt})$ profiling shows that **the LCFA two-step modeling error exceeds the entire one-step signal by $3.6\times\text{--}15.2\times$ in 2D and $4.4\times\text{--}26.8\times$ in 1D**:

   | Benchmark (PW, $\lambda=800\text{ nm}$) | $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA}$ | 1D $(\xi+t)$ LCFA err vs. 1-step | 2D $(\xi+t)$ LCFA err vs. 1-step | Best-fit $\delta\xi_{2\mathrm{D},t}$ | Analytic $\text{NLO}_{P_1}$ |
   | :--- | :---: | :---: | :---: | :---: | :---: |
   | `50 GeV + 5 fs` ($\xi_0=5, \chi_0=2.97$) | $1.0089$ ($+0.89\%$) | $0.61\%$ vs. $0.035\%$ ($17.2\times$) | **$4.47\%$** vs. $0.294\%$ (**$15.2\times$**) | $-2.11\%$ | $0.76\%$ |
   | `100 GeV + 4 fs` ($\xi_0=5, \chi_0=5.94$) | $0.9260$ ($-7.40\%$) | $2.13\%$ vs. $0.079\%$ ($26.8\times$) | **$5.44\%$** vs. $0.651\%$ (**$8.4\times$**) | $-6.53\%$ | $0.39\%$ |
   | `250 GeV + 3 fs` ($\xi_0=5, \chi_0=14.84$) | $0.7850$ ($-21.50\%$) | $1.30\%$ vs. $0.234\%$ ($5.6\times$) | **$8.15\%$** vs. $1.978\%$ (**$4.1\times$**) | $-15.21\%$ | $0.17\%$ |
   | `100 GeV + 4 fs` ($\xi_0=10, \chi_0=11.87$) | $0.9316$ ($-6.84\%$) | $0.57\%$ vs. $0.066\%$ ($8.7\times$) | **$3.30\%$** vs. $0.593\%$ (**$5.6\times$**) | $-5.19\%$ | $0.05\%$ |
   | `250 GeV + 3 fs` ($\xi_0=10, \chi_0=29.68$) | $0.8387$ ($-16.13\%$) | $1.04\%$ vs. $0.235\%$ ($4.4\times$) | **$6.73\%$** vs. $1.883\%$ (**$3.6\times$**) | $-10.66\%$ | $0.02\%$ |
   | `250 GeV + 4 fs` ($\xi_0=10, \chi_0=29.68$) | $0.8360$ ($-16.40\%$) | $1.17\%$ vs. $0.177\%$ ($6.6\times$) | **$6.21\%$** vs. $1.429\%$ (**$4.3\times$**) | $-11.54\%$ | $0.02\%$ |

   **Physical mechanism:** At $E_e = 100\text{--}250\text{ GeV}$ ($b_0 = 1.19\text{--}2.97$) and $\xi_0 = 5\text{--}10$, the active two-step probability peaks at soft pairs ($s_3 \sim 0.05\text{--}0.20$) accompanied by a fast recoil electron ($s_1 \sim 0.5\text{--}0.9$, $r_1 = s_1^{-1} - 1 \ll 1$). There, the nonlinear-Compton formation phase $\Delta\phi_{f,1} = [b_0/(\xi_0^2 r_1)]^{1/3}$ reaches $0.36\text{--}1.02\text{ rad}$ at $\xi_0 = 5$ ($0.23\text{--}0.64\text{ rad}$ at $\xi_0 = 10$), strongly violating the LCFA (`1808.10339`, `1912.11017` Sec. III): exact nonlinear Compton emission is suppressed relative to LCFA by $-11.7\%$ to $-60.4\%$ ($\xi_0 = 5$) and $-6.3\%$ to $-34.7\%$ ($\xi_0 = 10$) at $s_1 = 0.50\text{--}0.90$. Because this infrared suppression strongly tilts the two-electron sharing variable $t = s_1/(1-s_3)$ at fixed $s_3$, neither $\xi$-profiling nor positron-tilt profiling can absorb it. Consequently, we **drop the claim that an LCFA-baseline joint-spectrum window at $3\text{--}4\text{ fs}, \xi_0 = 5\text{--}10$ clears $1\%\text{--}2\%$ detector systematics without calibration**: any measurement in this regime **must** replace the LCFA two-step baseline with the exact finite-pulse two-step prediction $H_0^{\rm exact}$ (which itself depends on pulse duration $\mathcal{T}$, envelope shape, and CEP, reintroducing calibration requirements on pulse structure) and account for beyond-LCFA one-step corrections.
3. **One-step LCFA error bounds (three-part decomposition):**
   - **Exact finite-pulse vs. LCFA for $\mathbb{P}_{\rm dir}^{11}$ and $\mathbb{P}_{\rm ex}^{11}$:** Because $\mathbb{P}^{11}$ depends only on the combined frequency $w_{12} = (r_1 + r_2)/(2 b_0) \ge 2/b_0$ (bounded away from the infrared), our exact Volkov 1D-FFT evaluation confirms clean $\mathcal{O}(1/a_0^2)$ convergence at $\mathcal{T} = \pi, \chi=1, s_i=1/3$ ($+134.84\%, +29.14\%, +6.94\%, +1.37\%$ at $a_0 = 1, 2, 4, 8$) and tight full-2D-simplex active $L_2$ LCFA errors of only **$1.32\%\text{--}2.51\%$** across `50–250 GeV, 3–5 fs, xi0 = 5–10` (total integral errors $-1.92\%$ to $+1.20\%$).
   - **Analytic NLO $1/a_0^2$ saddle-point gradient bound away from the IR (`1711.04344` Eqs. (605), (627)):** For $\mathbb{P}_{\rm dir}^{22\to 1}$ and $\mathbb{P}_{\rm ex}^{22}$, the leading gradient correction $\delta_{\rm NLO} = \frac{8\zeta}{15 a_0^2 \chi_0}$ ($\zeta = 1 + 6/\mathcal{T}^2$) is small: $0.17\%\text{--}0.76\%$ at $\xi_0 = 5$ and $0.02\%\text{--}0.05\%$ at $\xi_0 = 10$.
   - **Infrared beyond-LCFA caveat for $\mathbb{P}_{\rm dir}^{22\to 1}$:** Because the dominant one-step term $\mathbb{P}_{\rm dir}^{22\to 1}$ shares the same soft-Compton vertex $w_1 = r_1/(2 b_0)$ and $1/q_1^2$ corner near $s_1 \to 1$ as $\mathbb{P}_2$ (`1912.11017` Sec. III), it incurs the same $\mathcal{O}(10\%\text{--}60\%)$ infrared beyond-LCFA suppression (plus $\mathcal{O}(1/a_0)$ spectral oscillations) in the soft-$s_3$ peak. Since $|\epsilon_1| \sim 0.8\%\text{--}4.0\%$, even a $30\%\text{--}50\%$ beyond-LCFA fractional shift in $\mathbb{P}_1$ induces a $\sim 0.3\%\text{--}1.5\%$ shift in the total spectrum—smaller than the $3.30\%\text{--}8.15\%$ two-step LCFA error, yet still large enough that quantitative extraction of $\mathbb{P}_1$ requires full beyond-LCFA plane-wave trident modeling (`1912.11017`).

## Claim

partial result

## Which open part

Physics Commons problem `PC-7473` asks whether an experimentally measured positron (or joint lepton) momentum spectrum from a short-pulse ($\xi \gtrsim 1$) laser–electron collision with independently measured beam and laser parameters can establish, beyond experimental uncertainties, a deviation from the two-step prediction that agrees with (or excludes) the full one-step plus two-step QED prediction.

- **What remains open:**
  1. Performing the short-pulse laser–electron trident experiment itself and obtaining real positron or joint-lepton data (through December 2026, no dataset exists: SLAC E-144 operated at $\xi \approx 0.36\text{--}0.40$ with picosecond pulses; CERN NA63 measured $200\text{ GeV}$ electrons in a $400\,\mu\text{m}$ Ge crystal; FACET-II E-320, DESY LUXE, and multi-PW all-optical facilities have not yet reported laser–electron nonlinear trident measurements).
  2. Computing the full exact beyond-LCFA finite-pulse one-step spectrum $\mathbb{P}_{\rm dir}^{22\to 1} + \mathbb{P}_{\rm dir}^{12} + \mathbb{P}_{\rm ex}^{12} + \mathbb{P}_{\rm ex}^{22}$ over the entire 2D simplex at $100\text{--}250\text{ GeV}$, $3\text{--}4\text{ fs}$, $\xi_0 = 5\text{--}10$ (including 3D focal-spot and pulse-envelope uncertainties) to establish whether a calibrated exact-baseline analysis can still isolate $\mathbb{P}_1$ at $\ge 5\sigma$.
  3. Reproducing NA63's Fig. 10 Bins 6–8 ($133.3\text{--}200.0\text{ GeV}$) WW shift and exact Fig. 14 absolute yields requires NA63's unpublished simulation sampler and 8-plane MIMOSA track-reconstruction/hit-merging code.
- **Which open sub-questions this partial result resolves:**
  1. **Model-independent CCF QED vs. WW refutation & crystal-cascade reanalysis of CERN NA63 (`2307.03464`):** We prove that exact tree-level CCF direct+exchange QED has the opposite sign and $6.3\times\text{--}192\times$ smaller local magnitude than NA63's positive WW model across all crystal fields $\chi \le 13.2 < \chi_*^{\rm tot} = 27.20$ (and $-6.3\times$ to $-8.3\times$ after full 2D-lattice Boris-pusher crystal-cascade propagation with radiation reaction and acceptance), refuting NA63's $\sim 10\%$ WW accuracy claim and showing that our full crystal cascade reproduces NA63's primary energy loss, bulk aligned/amorphous yields, and Fig. 10 Bins 3–5 while revealing an unexplained $1.47\times\text{--}7.32\times$ deficit of NA63's own published WW formula relative to NA63's Fig. 10 Bins 7–8 curves even at zero energy loss and $100\%$ acceptance.
  2. **Structural 2D-vs-1D nuisance-profiling gain & exact beyond-LCFA no-go for LCFA baselines in short pulses:** We establish both the systematics no-go for total-yield and 1D positron-only spectroscopy under $(\xi + \text{linear tilt})$ profiling ($G_t = 43.7\times\text{--}81.8\times$ 2D-over-1D information gain at $3\text{--}5\text{ fs}$) **and** prove by direct exact finite-pulse Volkov 1D-FFT computation that LCFA two-step baselines fail by $3.30\%\text{--}8.15\%$ after identical $(\xi+\text{tilt})$ profiling—$3.6\times\text{--}15.2\times$ larger than the one-step signal itself—due to infrared nonlinear-Compton LCFA breakdown at high $b_0$, while bounding the LCFA error of $\mathbb{P}^{11}$ ($1.32\%\text{--}2.51\%$ active $L_2$), NLO $1/a_0^2$ gradient terms ($0.02\%\text{--}0.76\%$), and infrared $\mathbb{P}_{\rm dir}^{22\to 1}$ corrections.

## Derivation

We work in natural units $\hbar = c = m_e = 1$ with $\alpha = 1/137.035999084$, initial electron lightfront parameter $b_0 = \frac{2\omega E_e}{m_e^2}$ (for head-on collision with laser photon energy $\omega = 1.5498\text{ eV}$ at $\lambda = 800\text{ nm}$), classical nonlinearity $\xi_0 = a_0 = e E_0/(m_e\omega)$, and peak quantum nonlinearity $\chi_0 = a_0 b_0$. Final-state lightfront momentum fractions are $s_1, s_2$ (two indistinguishable electrons) and $s_3 = 1 - s_1 - s_2$ (positron) on the simplex $\Delta = \{s_1 > 0, s_2 > 0, s_1 + s_2 < 1\}$, with $q_i = 1 - s_i$, $r_1 = s_1^{-1} - 1$, $r_2 = s_2^{-1} + s_3^{-1}$, $\kappa_{01} = s_1 + s_1^{-1}$, and $\kappa_{23} = s_2/s_3 + s_3/s_2$.

### 1. Exact Tree-Level CCF Direct and Exchange Differential Rates & Airy Precision

In a constant crossed field of phase extent $\Delta\phi$, the exact symmetrized tree-level differential probability per simplex area $\mathrm{d}s_1\mathrm{d}s_2$ (including identical-electron factor $1/2$) decomposes into two-step $\mathcal{O}((a_0\Delta\phi)^2)$ and one-step $\mathcal{O}(a_0\Delta\phi)$ parts (`1303.1356`, `1711.04344`, `2605.12479`):
$$\frac{\mathrm{d}^2\mathbb{P}}{\mathrm{d}s_1\mathrm{d}s_2} = \alpha^2\left[(a_0\Delta\phi)^2 R_2(s_1, s_2; \chi) + (a_0\Delta\phi)\big(R_{1,\rm dir}(s_1, s_2; \chi) + R_{1,\rm ex}(s_1, s_2; \chi)\big)\right].$$

- **Overflow-free, cancellation-free $\mathrm{Ai}_1(x) = \int_x^\infty \mathrm{Ai}(t)\,\mathrm{d}t$:** Standard library implementations of $\frac{1}{3} - \int_0^x \mathrm{Ai}(t)\,\mathrm{d}t$ suffer catastrophic cancellation for $x \ge 5$. For $x \in [2, 110]$ we evaluate the smoothly varying scaled function $g(x) = \mathrm{Ai}_1(x)\,e^{\frac{2}{3}x^{3/2}} x^{3/4}$ using 20-point Gauss–Laguerre quadrature of `scipy.special.airye` interpolated by a cubic spline in $\ln x$; for $x \in [-8, 2]$ we use a cumulative 8-point Gauss–Legendre antiderivative spline anchored at $x = 2$. Against direct `scipy.integrate.quad` on $[-4, 8]$, this achieves maximum relative error $4.312\times 10^{-13}$.
- **Direct two-step and one-step (`2605.12479` Eqs. (1351)–(1365)):** With $z_1 = \big(\frac{1-k}{k\chi}\big)^{2/3}$, $z_2 = \big(\frac{1-k}{r s_3 \chi}\big)^{2/3}$, $\kappa = (r s_3/k)^{1/3}$, and the Airy bilinear kernel $Q(\rho; k, r, \chi) = K_{++}\mathrm{Ai}'_1\mathrm{Ai}'_2 + K_{-+}\mathrm{Ai}_{1,1}\mathrm{Ai}'_2 + K_{+-}\mathrm{Ai}'_1\mathrm{Ai}_{1,2} + K_{--}\mathrm{Ai}_{1,1}\mathrm{Ai}_{1,2} + K_{00}\mathrm{Ai}_1\mathrm{Ai}_2$ evaluated at $(z_1 + \rho, z_2 - \kappa\rho)$:
  $$w_{\rm dir}^{2\rm st}(k, r) = \frac{\pi}{2}\left(\frac{1-k}{k\chi}\right)^{1/3} Q(0), \qquad w_{\rm dir}^{1\rm st}(k, r) = \int_0^\infty \frac{Q(\rho) + Q(-\rho) - 2 Q(0)}{\rho^2}\,\mathrm{d}\rho,$$
  with exact analytic tail $-2 Q(0)/\rho_{\max}$ above the adaptive cutoff $\rho_{\max}$ and $R_{2,1\rm dir}(s_1, s_2; \chi) = \frac{1}{2\chi}[w_{\rm dir}(s_1, s_2) + w_{\rm dir}(s_2, s_1)]$. At $\chi = 0.2$, $\int_\Delta R_{1,\rm dir}$ matches Dinu & Torgrimsson's small-$\chi$ expansion (`1711.04344` Eqs. (A10)–(A11)) to ratio $1.000002$.
- **Exchange one-step $R_{1,\rm ex} = R_{\rm ex}^{11} + R_{\rm ex}^{12} + R_{\rm ex}^{22}$ (`1711.04344` Secs. III–IV, `1912.11017` App. B):**
  - $R_{\rm ex}^{11}(s_1, s_2; \chi) = \frac{2}{\pi}\frac{s_1 s_2 s_3}{q_1^2 q_2^2}\big(\frac{r_1+r_2}{8\chi}\big)^{1/3}[Z\,\mathrm{Ai}_1(Z) + \mathrm{Ai}'(Z)]$ with $Z = [(r_1+r_2)/\chi]^{2/3}$.
  - $R_{\rm ex}^{12}$ is integrated along the exact cubic steepest-descent hyperbola $z(t) = t + i\sqrt{4 + t^2/3}$ ($t = 2\sinh u$), where $\mathrm{Im}[i(z + z^3/12)] \equiv 0$ identically.
  - $R_{\rm ex}^{22}$ is evaluated in the unit-Jacobian coordinates $\phi_1 = -\frac{W+U}{2}$, $\phi_3 = -\frac{W-U}{2}$, $\phi_2 = \frac{W-V}{2}$, $\phi_4 = \frac{W+V}{2}$ ($U, V > 0$) shifted along $W = t_w + i\epsilon$ ($0 < \epsilon < 2\sqrt{3}$), yielding $10^8 R_{\rm ex}^{22}(1/3,1/3,\chi=1)/a_0 = -2.32764$ (`1711.04344` Fig. 9: $-2.328$) with contour invariance $5.39\times 10^{-6}$ between $\epsilon = 2.0$ and $\epsilon = 2.5$.
- **Smooth ratio spline:** On a $12\times 12$ symmetric Gauss–Legendre simplex grid $(s_3, t)$ with $s_1 = (1-s_3)t, s_2 = (1-s_3)(1-t)$ and 18 log-spaced $\chi \in [0.12, 48.0]$, we spline the smooth $\mathcal{O}(1)$ ratios $\rho_{\rm dir/ex} = R_{1,\rm dir/ex}/R_2$ in $\ln\chi$, removing the exponential Airy suppression identically.
- **NA63 Weizsäcker–Williams rate (`2307.03464` Eqs. (14), (17)–(19)):** Using Jackson Eq. (15.55) with $b_{\min} = \lambdabar_C/2$ ($x_J = x/2$, correcting the typographical $K_0^2 - K_0^2 \to K_1^2 - K_0^2$ in `2307.03464` Eq. (17)) and unpolarized LCFA pair conversion (`2307.03464` Eq. (11)):
  $$R_{\rm WW}(s_1, s_2; \chi) = \frac{1}{2}\left[\frac{1}{x^2\chi}\frac{2}{\pi x}\left(x_J K_0(x_J)K_1(x_J) - \frac{1}{2}x_J^2(K_1^2(x_J) - K_0^2(x_J))\right)\!\left(\mathrm{Ai}_1(z_2) - \kappa_{23}\frac{\mathrm{Ai}'(z_2)}{z_2}\right) + (s_1 \leftrightarrow s_2)\right]_{x=1-s_1}.$$

### 2. 2D-Lattice Crystal Cascade, Radiation Reaction & Acceptance Model for CERN NA63

To test NA63's crystal curves properly (addressing the uniform-field breakdown where $\chi_{\max} = 2.4$ overpredicts the $400\,\mu\text{m}$ yield by $\sim 700\times$), we construct the full periodic 2D transverse unit cell from Peng (1996) 5-Gaussian relativistic Hartree–Fock atomic scattering factors (`Ge` $Z=32$ diamond $\langle 110\rangle$, $a=5.6579\text{ \AA}$, $d=a/\sqrt{2}$, 4 strings/cell, thermal amplitude $\rho=0.118\text{ \AA}$ at $300\text{ K}$ and $0.080\text{ \AA}$ at $100\text{ K}$; `W` $Z=74$ bcc $\langle 111\rangle$, $a=3.1652\text{ \AA}$, $d=\sqrt{3}a/2$, 2 strings/cell, $\rho=0.076\text{ \AA}$):
$$U(\mathbf{r}_\perp) = \frac{2 e^2 a_0}{d}\sum_{\text{strings } s}\sum_{i=1}^5 \frac{a_i}{C_i}\exp\!\left(-\frac{|\mathbf{r}_\perp - \mathbf{r}_s|^2}{C_i}\right), \qquad C_i = \frac{b_i}{4\pi^2} + \rho^2,$$
with local thermally smeared nuclear density enhancement $\eta_n(\mathbf{r}_\perp) = \frac{A_{\rm cell}/N_{\rm str}}{\pi\rho^2}\sum_s e^{-|\mathbf{r}_\perp - \mathbf{r}_s|^2/\rho^2}$ (`2307.03464` Eq. (8)).

- **Analytic zero-loss static upper bound on Fig. 10 Bins 3–8:** Ignoring primary energy loss and spectrometer acceptance cuts, the maximum possible WW yield in pair-energy bin $k$ ($s_{\rm pair} = s_3 + \min(s_1, s_2) \in [k/9, (k+1)/9]$) for a $200\text{ GeV}$ electron traversing $L = 400\,\mu\text{m}$ Ge$\langle 110\rangle$ ($300\text{ K}$) is
  $$Y_{{\rm WW}, k}^{\rm ub} = \left\langle \frac{\alpha^2 m_e}{\lambdabar_C E_0}\,\chi_{200}(\mathbf{r}_\perp)\,L \int_{\Delta_k} R_{\rm WW}(s_1, s_2; \chi_{200}(\mathbf{r}_\perp))\,\mathrm{d}s_1\mathrm{d}s_2 \right\rangle_{\mathbf{r}_\perp},$$
  giving $4.13\times 10^{-6}$ (Bin 7) and $2.03\times 10^{-7}$ (Bin 8) vs. NA63's published accepted curve differences $6.07\times 10^{-6}$ ($1.47\times$ higher) and $1.48\times 10^{-6}$ ($7.32\times$ higher).
- **Full 2D-lattice Boris-pusher Monte Carlo cascade:** Primary $200\text{ GeV}$ electrons (incident divergence $\sigma_{\theta_x} = \sigma_{\theta_y} = 105\,\mu\text{rad}$, uniform transverse impact parameter) are propagated in step size $\mathrm{d}z = 0.20\,\mu\text{m}$ ($400\,\mu\text{m}$ Ge), $0.06\,\mu\text{m}$ ($50\,\mu\text{m}$ Ge), or $0.025\,\mu\text{m}$ ($10\,\mu\text{m}$ W) with:
  1. 2D leapfrog (Boris) deflection in the periodic continuum field $\mathbf{E}_\perp(\mathbf{r}_\perp)$ plus locally weighted Highland multiple Coulomb scattering $\theta_{\rm mcs} = \frac{0.0136\text{ GeV}}{E}\sqrt{\eta_n \mathrm{d}z / (2 X_0)}$;
  2. Coherent LCFA radiation (`2307.03464` Eq. (9)) and locally weighted incoherent Bethe–Heitler bremsstrahlung ($x > 0.005$) updating the primary electron energy at every emission;
  3. Downstream propagation of every emitted photon ($E_\gamma > 1\text{ GeV}$) through the same crystal lattice with coherent LCFA pair production (`2307.03464` Eq. (11)), incoherent Bethe–Heitler conversion ($\frac{7}{9}\eta_n \mathrm{d}z / X_0$), and $0.7\%\,X_0$ downstream converter background (`400 µm Ge` runs), plus incoherent Kelner (1967) direct trident (`2307.03464` Eq. (29) & App. B);
  4. Secondary $e^+$ and $e^-$ propagation through the remaining crystal thickness (including radiative energy loss and deflection) and variance-reduced importance-sampled direct trident injection (boosted by $M = 25\text{--}35\times$ on a shared importance proposal $q(s_1, s_2) = (|R_{\rm WW}| + |R_{1,\rm dir} + R_{1,\rm ex}|)(1 + 12 s_{\rm pair}^4)$ so WW and exact CCF QED are evaluated on identical post-creation secondary trajectories with zero sign-reweighting bias);
  5. Surrogate spectrometer acceptance matching NA63 Secs. IV–V: at most 1 trident per event, vertical/angular cuts $\theta_{\rm vert} \le 500\,\mu\text{rad}$ and $|\Delta\boldsymbol{\theta}_i| \le 500\,\mu\text{rad}$, smooth low-energy tracking turn-on $[1 + e^{-(E - 5.5\text{ GeV})/1.5\text{ GeV}}]^{-1}$, momentum-curvature smearing $\sigma(1/E) = \sqrt{(0.01/E)^2 + (0.066/200\text{ GeV})^2}$, and total-energy cut $E_+ + E_1 + E_2 < 235\text{ GeV}$.

### 3. Finite-Pulse LCFA+Exchange Framework & Poisson–Asimov Nuisance Profiling

For $a(\phi) = \xi_0 \sin\phi\,e^{-(\phi/\mathcal{T})^2}$, $|a'(\phi)|$ is strictly even, so the nonlocal polarized LCFA two-step integral (`1711.04344` Eq. (481)) factorizes identically into products of 1D phase integrals:
$$\frac{\mathrm{d}^2\mathbb{P}_{2,\rm LCFA}}{\mathrm{d}s_1\mathrm{d}s_2} = \frac{\alpha^2}{4 b_0^2}\left[-\frac{1}{q_1^2}\big(I_{C,A}(s_1) I_{{\rm BW},A}(s_2, s_3) + I_{C,B}(s_1) I_{{\rm BW},B}(s_2, s_3)\big) + (s_1 \leftrightarrow s_2)\right],$$
where $I_{C,A} = \int \mathrm{d}\phi\,[\mathrm{Ai}_1(\xi_1) + \kappa_{01}\mathrm{Ai}'(\xi_1)/\xi_1]$, $I_{C,B} = \int \mathrm{d}\phi\,\mathrm{Ai}'(\xi_1)/\xi_1$, $I_{{\rm BW},A} = \int \mathrm{d}\phi\,[\mathrm{Ai}_1(\xi_2) - \kappa_{23}\mathrm{Ai}'(\xi_2)/\xi_2]$, $I_{{\rm BW},B} = \int \mathrm{d}\phi\,\mathrm{Ai}'(\xi_2)/\xi_2$ (matching $M_2(\chi,\chi)/(2\chi^2) = R_2(\chi)$ to $1.61\times 10^{-15}$). The local LCFA+exchange one-step pulse spectrum is $\frac{\mathrm{d}^2\mathbb{P}_1}{\mathrm{d}s_1\mathrm{d}s_2} = \alpha^2 \int \mathrm{d}\phi\,|a'(\phi)|[R_{1,\rm dir}(\chi(\phi)) + R_{1,\rm ex}(\chi(\phi))]$, and 3D Gaussian transverse focal-spot averaging uses $\langle\mathbb{P}\rangle_{\rm focal}(\xi_0; \beta) = \beta \int_0^1 u^{\beta-1}\mathbb{P}_{\rm pw}(\xi_0 u)\,\mathrm{d}u$ ($\beta = w_0^2/(2\sigma_e^2)$).

For an inhomogeneous Poisson counting experiment testing any target spectrum $p_{\rm sig}(x)$ against the LCFA two-step baseline family $p_0^{\rm tilt}(x; \xi', c) = p_{2,\rm LCFA}(x; \xi') e^{c(s_3 - \bar{s}_3)} / Z(\xi', c)$ (where $\bar{s}_3 = \mathbb{E}_{p_{\rm sig}}[s_3]$), the calibration-free Asimov profile log-likelihood ratio ($N_{e^+} \to \infty$ prior-free limit) yields the strictly convex inner optimization
$$D_{\rm KL}^{\rm prof, tilt} = \min_{\xi'} \left[D_{\rm KL}\big(p_{\rm sig} \,\big\|\, p_{2,\rm LCFA}(\cdot; \xi')\big) + \min_{c \in \mathbb{R}} \ln \mathbb{E}_{p_{2,\rm LCFA}(\cdot; \xi')}\!\big[e^{c(s_3 - \bar{s}_3)}\big]\right],$$
with effective RMS shape residual $\Delta_{\rm rms}(\xi+\text{tilt}) = \sqrt{2 D_{\rm KL}^{\rm prof, tilt}}$, minimum $5\sigma$ positron count $N_{e^+}^{\min}(5\sigma) = 25 / (2 D_{\rm KL}^{\rm prof, tilt})$, and 2D-over-1D information gain $G_t = D_{\rm KL}^{\rm prof, tilt}[e^+e^-e^-] / D_{\rm KL}^{\rm prof, tilt}[e^+]$. Applying the **exact same profiling functional** to (i) $p_{\rm sig} = p_{\rm full, LCFA} \propto \mathbb{P}_{2,\rm LCFA} + \mathbb{P}_{1,\rm LCFA}$ and (ii) $p_{\rm sig} = p_{2,\rm exact} \propto \mathbb{P}_{2,\rm exact}$ compares the genuine one-step signal and the LCFA two-step modeling error on an identical statistical footing.

### 4. Exact Finite-Pulse Volkov 1D-FFT Two-Step & $\mathbb{P}^{11}$ Engine

For an antisymmetric pulse $a(-\phi) = -a(\phi)$, the exact plane-wave two-step probability (`1711.04344` Eqs. (420), (424), (434), (447); `1912.11017` App. B) factorizes exactly in both longitudinal and transverse polarization channels:
$$\frac{\mathrm{d}^2\mathbb{P}_{2,\rm exact}}{\mathrm{d}s_1\mathrm{d}s_2} = \frac{1}{4}\left[\frac{\alpha^2}{\pi^2 b_0^2 q_1^2}\big(-u_C(w_1, \kappa_{01})\,u_{\rm BW}(w_2, \kappa_{23}) - p_C(w_1)\,p_{\rm BW}(w_2)\big) + (s_1 \leftrightarrow s_2)\right],$$
where $w_1 = r_1/(2 b_0)$, $w_2 = r_2/(2 b_0)$. Using Parseval's theorem over transverse momentum $\mathbf{p}_\perp = (p_x, p_y)$ (`1912.11017` Sec. II), each polarized building block reduces from a singular 2D $(\phi_1, \phi_2)$ integral to a manifestly positive, non-singular 1D Fourier integral over $[-L, L]$ ($L = 3.1\mathcal{T}$):
$$A_n(\Omega; p_x, w) = \int_{-L}^{L} a(\phi)^n\,\exp\!\Big[i\Omega\phi + i w\big(I_2(\phi) - 2 p_x I_1(\phi)\big)\Big]\,\mathrm{d}\phi \qquad (n = 1, 2),$$
where $I_1(\phi) = \int_0^\phi a(u)\,\mathrm{d}u$ and $I_2(\phi) = \int_0^\phi a(u)^2\,\mathrm{d}u$ are evaluated analytically in overflow-free Faddeeva (`wofz`) form (verified to $1.26\times 10^{-15}$ against `scipy.integrate.quad`), $\Omega = w(1 + p_x^2 + p_y^2)$, and gauge invariance (integration by parts on the compactly supported pulse) gives the exact regularized $n=0$ amplitude $A_0 = (2 p_x A_1 - A_2)/(\Omega/w)$ and $B_x = p_x A_0 - A_1$. Integrating $(|A_0|^2, |B_x|^2, p_y^2 |A_0|^2)$ over $p_x \in [0, a_0 + p_{x,\rm tail}]$ and uncapped quadratically clustered $p_y \in [0, p_{y,\rm max}]$ (with per-$p_x$ Nyquist sampling $2\pi/\mathrm{d}\phi > 1.25\,w[(p_x+a_0)^2 + 1 + p_{y,\rm max}^2]$ across the full unaliased FFT spectrum) gives the positive integrals $(J_0, J_x, J_y)(w)$ and
$$u_C = -\frac{w_1}{2\pi}\left[J_0 - \frac{\kappa_{01}}{2}(J_0 + J_x + J_y)\right], \quad u_{\rm BW} = -\frac{w_2}{2\pi}\left[J_0 + \frac{\kappa_{23}}{2}(J_0 + J_x + J_y)\right], \quad p_{C,\rm BW} = \frac{w_{1,2}}{2\pi}(J_x - J_y).$$
Crucially, the exact finite-pulse instantaneous one-step terms $\mathbb{P}_{\rm dir}^{11}$ and $\mathbb{P}_{\rm ex}^{11}$ (`1711.04344` Eq. (325)) are given identically by the exact same positive integral $J_y(w_{12})$ at $w_{12} = (r_1 + r_2)/(2 b_0)$:
$$\frac{\mathrm{d}^2\mathbb{P}_{\rm ex}^{11}}{\mathrm{d}s_1\mathrm{d}s_2} = -\frac{2\alpha^2}{\pi^3}\frac{s_1 s_2 s_3}{q_1^2 q_2^2}\,w_{12}^2\,J_y(w_{12}), \qquad \frac{\mathrm{d}^2\mathbb{P}_{\rm dir}^{11}}{\mathrm{d}s_1\mathrm{d}s_2} = -\left(\frac{q_2^2}{q_1^2} + \frac{q_1^2}{q_2^2}\right)\frac{\mathrm{d}^2\mathbb{P}_{\rm ex}^{11}}{\mathrm{d}s_1\mathrm{d}s_2}.$$
Independent cross-checks validate this 1D-FFT Volkov engine against direct 2D $(\phi_1, \phi_2)$ real-axis + $\mathrm{Si}/\mathrm{Ci}$-tail quadrature at $\mathcal{T} = \pi, s_i = 1/3$ to $0.34\%\text{--}0.42\%$ ($a_0 = 1, b_0 = 1.0$: $2.093507\times 10^{-7}$ vs. $2.084850\times 10^{-7}$; $a_0 = 2, b_0 = 0.5$: $4.122581\times 10^{-7}$ vs. $4.108471\times 10^{-7}$), and grid-coarsening checks at `100GeV+4fs (xi5)` and `250GeV+3fs (xi10)` confirm $2.86\times 10^{-3}\text{--}3.30\times 10^{-3}$ total convergence with zero skipped nodes and zero Gibbs/aliasing outliers across the active 2D simplex.

## Verification

All numerical tables, analytic identities, crystal-cascade simulations, LCFA nuisance-profiling metrics, exact finite-pulse Volkov 1D-FFT comparisons, infrared NLC diagnostics, and one-step LCFA bounds are reproduced by `verify.py` (offline Python 3 using only stdlib, `numpy`, and `scipy`; runtime **`131.0 s`**; exit code `0`; zero warnings). Complete verbatim stdout:

```text
PC-007473 Revised Verification Suite (stdlib + numpy + scipy only; N_WORKERS=10)

========================================================================================
SUITE 1: Core SFQED Airy/CCF Engine, Small-chi Asymptotics, Exchange & Exact Volkov Check
========================================================================================
  [1a] Ai1 max relative error on [-4, 8] vs integrate.quad: 4.312e-13
  [1b] Nonlocal M2(chi,chi)/(2 chi^2) vs R2_dir max rel diff: 1.61e-15
  [1c] Small-chi (chi=0.2) I1_dir / DT_Eqs(A10-A11): 1.000002
  [1d] 10^8 R_ex^22(1/3,1/3,chi=1)/a0 = -2.32764 (1711.04344 Fig.9: -2.328), contour diff=5.39e-06
  [1e] Exact wofz pulse antiderivatives max rel err (T=pi,10,60): 1.26e-15
  [1f] Exact Volkov 1D-FFT vs direct 2D (T=pi, a0=1, b0=1.0, s=1/3): FFT=2.093507e-07, 2D=2.084850e-07 (rel=4.15e-03)
  [1f] Exact Volkov 1D-FFT vs direct 2D (T=pi, a0=2, b0=0.5, s=1/3): FFT=4.122581e-07, 2D=4.108471e-07 (rel=3.43e-03)
  [1g] Built 12x12x18 CCF ratio spline in 1.0s (Suite 1 total: 1.5s)

========================================================================================
SUITE 2: CERN NA63 (arXiv:2307.03464) Crystal Cascade & Exact CCF vs WW Reanalysis
========================================================================================
  [2a] Peng (1996) / Doyle-Turner 2D continuum potentials (200 GeV e-):
       Ge110_300K: U_depth=217.3 eV, chi_max= 2.37, <chi>=0.161
       Ge110_100K: U_depth=285.4 eV, chi_max= 4.04, <chi>=0.176
       W111_300K : U_depth=840.8 eV, chi_max=13.16, <chi>=0.475
  [2b] Local exact CCF direct+exchange vs NA63 WW rate ratio (model-independent theorem):
       chi= 0.5: I_WW=+6.7800e-05 | I_QED=-3.5374e-07 (dir=-2.278e-07, ex=-1.259e-07) | WW/QED=-191.66
       chi= 1.0: I_WW=+1.8848e-03 | I_QED=-1.0163e-04 (dir=-6.331e-05, ex=-3.832e-05) | WW/QED=-18.55
       chi= 2.4: I_WW=+1.9575e-02 | I_QED=-2.8850e-03 (dir=-1.880e-03, ex=-1.005e-03) | WW/QED=-6.79
       chi= 4.0: I_WW=+4.6577e-02 | I_QED=-7.3857e-03 (dir=-4.922e-03, ex=-2.464e-03) | WW/QED=-6.31
       chi=10.0: I_WW=+1.3746e-01 | I_QED=-1.3325e-02 (dir=-8.699e-03, ex=-4.625e-03) | WW/QED=-10.32
       chi=13.0: I_WW=+1.6941e-01 | I_QED=-1.2375e-02 (dir=-7.602e-03, ex=-4.773e-03) | WW/QED=-13.69
       chi=20.0: I_WW=+2.2681e-01 | I_QED=-7.2711e-03 (dir=-2.717e-03, ex=-4.554e-03) | WW/QED=-31.19
       chi=26.5: I_WW=+2.7796e-01 | I_QED=-7.7594e-04 (dir=+3.393e-03, ex=-4.169e-03) | WW/QED=-358.23
       chi=30.0: I_WW=+3.0727e-01 | I_QED=+3.2771e-03 (dir=+7.234e-03, ex=-3.957e-03) | WW/QED=+93.76
       Exact CCF sign crossovers: chi_*^dir = 23.07, chi_*^tot = 27.20
  [2c] Zero-loss static spatial-avg WW bound (400 um Ge): tot=1.172e-04 | Bin7=4.13e-06 vs NA63 6.07e-06 (1.47x) | Bin8=2.03e-07 vs NA63 1.48e-06 (7.32x)
  [2d] Full 2D-lattice Boris-pusher crystal cascade + acceptance MC (pure NumPy, 10 workers):
       Ge110_300K (Am, L=400um) [N=60000,  0.9s]: base=4.1731e-04 | WW=+0.000e+00 ( +0.00%) | QED=+0.000e+00 ( +0.00% | dir=+0.00e+00, ex=+0.00e+00) | WW/QED=+0.00 | e- lost>90GeV=1.2%
       Ge110_300K (Al, L=400um) [N=60000, 17.9s]: base=7.5159e-03 | WW=+6.459e-05 ( +0.86%) | QED=-9.055e-06 ( -0.12% | dir=-5.71e-06, ex=-3.35e-06) | WW/QED=-7.13 | e- lost>90GeV=24.0%
       Ge110_100K (Al, L= 50um) [N=120000,  5.7s]: base=3.0015e-04 | WW=+3.727e-05 (+12.42%) | QED=-5.930e-06 ( -1.98% | dir=-3.90e-06, ex=-2.03e-06) | WW/QED=-6.29 | e- lost>90GeV=3.0%
       W111_300K  (Al, L= 10um) [N=120000,  2.4s]: base=5.0532e-04 | WW=+9.133e-05 (+18.07%) | QED=-1.097e-05 ( -2.17% | dir=-7.06e-06, ex=-3.91e-06) | WW/QED=-8.32 | e- lost>90GeV=2.5%
       400 um Ge Fig. 10 Bins 3-8 (Crystal MC vs NA63 published curves):
         Bin 3 [ 66.7, 88.9]: base=1.32e-03 (NA63 1.17e-03) | WW=1.72e-05 (+1.30%, NA63 2.00e-05 /  +1.71%) | QED=-2.40e-06 (-0.18%)
         Bin 4 [ 88.9,111.1]: base=1.02e-03 (NA63 8.46e-04) | WW=2.02e-05 (+1.99%, NA63 1.15e-05 /  +1.36%) | QED=-3.14e-06 (-0.31%)
         Bin 5 [111.1,133.3]: base=5.31e-04 (NA63 4.16e-04) | WW=9.52e-06 (+1.79%, NA63 8.40e-06 /  +2.02%) | QED=-1.62e-06 (-0.31%)
         Bin 6 [133.3,155.6]: base=1.50e-04 (NA63 1.15e-04) | WW=3.61e-06 (+2.41%, NA63 1.32e-05 / +11.48%) | QED=-4.80e-07 (-0.32%)
         Bin 7 [155.6,177.8]: base=3.33e-05 (NA63 2.03e-05) | WW=4.34e-07 (+1.30%, NA63 6.07e-06 / +29.86%) | QED=-2.80e-08 (-0.08%)
         Bin 8 [177.8,200.0]: base=0.00e+00 (NA63 2.11e-06) | WW=5.59e-08 (   N/A, NA63 1.48e-06 / +70.43%) | QED=-1.26e-09 (   N/A)
  [Suite 2 runtime: 27.3s]

========================================================================================
SUITE 3: Short-Pulse LCFA Discriminability & (xi + tilt) Nuisance Profiling (1D vs 2D)
========================================================================================
  LUXE 16.5GeV 30fs xi5 PW   | chi0= 0.98 | eps1= -0.65% | Sxi=8.70 (dxi_5s=0.015%) | 1D(xi/xi+t)=(0.061/0.003%) | 2D(xi/xi+t)=(0.063/0.022%) | N1_t=2.07e+10 N2_t=5.02e+08 G_t=41.3x
  LUXE 16.5GeV 30fs xi5 FVA  | chi0= 0.98 | eps1= -0.72% | Sxi=9.29 (dxi_5s=0.016%) | 1D(xi/xi+t)=(0.066/0.005%) | 2D(xi/xi+t)=(0.067/0.023%) | N1_t=1.07e+10 N2_t=4.80e+08 G_t=22.2x
  50GeV+5fs  xi5  PW         | chi0= 2.97 | eps1= -3.32% | Sxi=4.60 (dxi_5s=0.144%) | 1D(xi/xi+t)=(0.450/0.035%) | 2D(xi/xi+t)=(0.508/0.294%) | N1_t=2.00e+08 N2_t=2.89e+06 G_t=69.3x
  100GeV+4fs xi5  PW         | chi0= 5.94 | eps1= -3.79% | Sxi=3.45 (dxi_5s=0.220%) | 1D(xi/xi+t)=(0.714/0.079%) | 2D(xi/xi+t)=(0.909/0.651%) | N1_t=3.97e+07 N2_t=5.89e+05 G_t=67.3x
  100GeV+4fs xi5  FVA        | chi0= 5.94 | eps1= -4.87% | Sxi=3.74 (dxi_5s=0.260%) | 1D(xi/xi+t)=(0.822/0.104%) | 2D(xi/xi+t)=(1.005/0.686%) | N1_t=2.32e+07 N2_t=5.32e+05 G_t=43.7x
  250GeV+3fs xi5  PW         | chi0=14.84 | eps1= -3.87% | Sxi=2.57 (dxi_5s=0.302%) | 1D(xi/xi+t)=(1.645/0.234%) | 2D(xi/xi+t)=(2.473/1.978%) | N1_t=4.56e+06 N2_t=6.39e+04 G_t=71.4x
  250GeV+3fs xi5  FVA        | chi0=14.84 | eps1= -5.74% | Sxi=2.78 (dxi_5s=0.413%) | 1D(xi/xi+t)=(1.832/0.278%) | 2D(xi/xi+t)=(2.610/2.037%) | N1_t=3.23e+06 N2_t=6.03e+04 G_t=53.6x
  100GeV+4fs xi10 PW         | chi0=11.87 | eps1= -1.61% | Sxi=2.74 (dxi_5s=0.117%) | 1D(xi/xi+t)=(0.514/0.066%) | 2D(xi/xi+t)=(0.749/0.593%) | N1_t=5.81e+07 N2_t=7.10e+05 G_t=81.8x
  250GeV+3fs xi10 PW         | chi0=29.68 | eps1= -1.01% | Sxi=2.23 (dxi_5s=0.091%) | 1D(xi/xi+t)=(1.301/0.235%) | 2D(xi/xi+t)=(2.236/1.883%) | N1_t=4.53e+06 N2_t=7.05e+04 G_t=64.3x
  250GeV+4fs xi10 PW         | chi0=29.68 | eps1= -0.77% | Sxi=2.23 (dxi_5s=0.069%) | 1D(xi/xi+t)=(0.983/0.177%) | 2D(xi/xi+t)=(1.695/1.429%) | N1_t=7.97e+06 N2_t=1.22e+05 G_t=65.1x
  250GeV+4fs xi10 FVA        | chi0=29.68 | eps1= -1.62% | Sxi=2.36 (dxi_5s=0.138%) | 1D(xi/xi+t)=(1.106/0.212%) | 2D(xi/xi+t)=(1.778/1.460%) | N1_t=5.56e+06 N2_t=1.17e+05 G_t=47.4x
  [Suite 3 runtime: 21.9s]

========================================================================================
SUITE 4: Exact Finite-Pulse Two-Step vs LCFA (xi+tilt Profiled) & One-Step LCFA Bounds
========================================================================================
  [4a] Exact finite-pulse two-step vs LCFA after IDENTICAL (xi + tilt) profiling:
       50GeV+5fs  (xi5, PW)   | ex/L=1.0089 ( +0.89%) | act=[0.794,1.074]
         1D(xi+t): LCFA_err= 0.61% vs 1-step=0.035% (17.2x) | 2D(xi+t): LCFA_err= 4.47% vs 1-step=0.294% (15.2x) | dxi_2Dt= -2.11% | NLO_P1=0.76% [2.1s]
       100GeV+4fs (xi5, PW)   | ex/L=0.9260 ( -7.40%) | act=[0.613,1.085] conv_tot=3.30e-03
         1D(xi+t): LCFA_err= 2.13% vs 1-step=0.079% (26.8x) | 2D(xi+t): LCFA_err= 5.44% vs 1-step=0.651% ( 8.4x) | dxi_2Dt= -6.53% | NLO_P1=0.39% [3.9s]
       250GeV+3fs (xi5, PW)   | ex/L=0.7850 (-21.50%) | act=[0.153,1.075]
         1D(xi+t): LCFA_err= 1.30% vs 1-step=0.234% ( 5.6x) | 2D(xi+t): LCFA_err= 8.15% vs 1-step=1.978% ( 4.1x) | dxi_2Dt=-15.21% | NLO_P1=0.17% [2.8s]
       100GeV+4fs (xi10, PW)  | ex/L=0.9316 ( -6.84%) | act=[0.490,1.027]
         1D(xi+t): LCFA_err= 0.57% vs 1-step=0.066% ( 8.7x) | 2D(xi+t): LCFA_err= 3.30% vs 1-step=0.593% ( 5.6x) | dxi_2Dt= -5.19% | NLO_P1=0.05% [20.4s]
       250GeV+3fs (xi10, PW)  | ex/L=0.8387 (-16.13%) | act=[0.386,1.049] conv_tot=2.86e-03
         1D(xi+t): LCFA_err= 1.04% vs 1-step=0.235% ( 4.4x) | 2D(xi+t): LCFA_err= 6.73% vs 1-step=1.883% ( 3.6x) | dxi_2Dt=-10.66% | NLO_P1=0.02% [16.7s]
       250GeV+4fs (xi10, PW)  | ex/L=0.8360 (-16.40%) | act=[0.388,1.042]
         1D(xi+t): LCFA_err= 1.17% vs 1-step=0.177% ( 6.6x) | 2D(xi+t): LCFA_err= 6.21% vs 1-step=1.429% ( 4.3x) | dxi_2Dt=-11.54% | NLO_P1=0.02% [16.0s]
  [4b] Infrared nonlinear Compton LCFA breakdown (Delta_phi_f = [b0/(a0^2 * r1)]^(1/3)):
       100GeV+4fs s1=0.50 (r1=1.000): xi0= 5: dphi_f=0.36 rad, ex/LCFA=0.8832 (-11.7%) | xi0=10: dphi_f=0.23 rad, ex/LCFA=0.9370 ( -6.3%)
       100GeV+4fs s1=0.90 (r1=0.111): xi0= 5: dphi_f=0.75 rad, ex/LCFA=0.5218 (-47.8%) | xi0=10: dphi_f=0.47 rad, ex/LCFA=0.6531 (-34.7%)
       250GeV+3fs s1=0.50 (r1=1.000): xi0= 5: dphi_f=0.49 rad, ex/LCFA=0.8298 (-17.0%) | xi0=10: dphi_f=0.31 rad, ex/LCFA=0.8475 (-15.2%)
       250GeV+3fs s1=0.90 (r1=0.111): xi0= 5: dphi_f=1.02 rad, ex/LCFA=0.3963 (-60.4%) | xi0=10: dphi_f=0.64 rad, ex/LCFA=0.6680 (-33.2%)
  [4c] Exact finite-pulse P_dir^{11} & P_ex^{11} LCFA error bounds:
       Validation O(1/a0^2) convergence (T=pi, chi=1, s1=s2=s3=1/3):
         a0=1.0: 1e7*P_dir11 ex=+0.04274 vs LCFA=+0.01820 (ex/L=2.34840, err=+134.84%)
         a0=2.0: 1e7*P_dir11 ex=+0.04701 vs LCFA=+0.03640 (ex/L=1.29142, err=+29.14%)
         a0=4.0: 1e7*P_dir11 ex=+0.07786 vs LCFA=+0.07280 (ex/L=1.06940, err= +6.94%)
         a0=8.0: 1e7*P_dir11 ex=+0.14760 vs LCFA=+0.14561 (ex/L=1.01370, err= +1.37%)
       Full 2D-simplex P^{11} LCFA errors at discovery-window benchmarks:
         50GeV+5fs  (xi5)  : dir11 err=+0.27%, ex11 err=+0.32%, active L2=1.32%
         100GeV+4fs (xi5)  : dir11 err=+1.20%, ex11 err=+1.05%, active L2=2.01%
         250GeV+3fs (xi5)  : dir11 err=-1.16%, ex11 err=-1.92%, active L2=1.61%
         100GeV+4fs (xi10) : dir11 err=-0.58%, ex11 err=-0.01%, active L2=2.51%
  [Suite 4 runtime: 80.2s]

========================================================================================
ALL SUITES PASSED CLEANLY! Total runtime: 131.0s
========================================================================================
```

## Sources

All sources below were directly downloaded and inspected verbatim:

1. G. Sarri et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, Eur. Phys. J. Plus **140**, 1151 (2025), <https://arxiv.org/abs/2504.02608>.
2. V. Dinu and G. Torgrimsson, *The trident process in laser pulses*, Phys. Rev. D **101**, 056017 (2020), <https://arxiv.org/abs/1912.11017>.
3. C. F. Nielsen et al. (CERN NA63 Collaboration), *Differential Measurement of Trident Production in Strong Electromagnetic Fields*, Phys. Rev. D **108**, 052013 (2023), <https://arxiv.org/abs/2307.03464>.
4. C. F. Nielsen et al. (CERN NA63 Collaboration), *Precision Measurement of Trident Production in Strong Electromagnetic Fields*, Phys. Rev. Lett. **130**, 071601 (2023), <https://arxiv.org/abs/2211.02390>.
5. M. Selivanov, A. A. Mironov, M. A. Alexeenko, and A. M. Fedotov, *Cutting rules in strong-field QED*, (2026), <https://arxiv.org/abs/2605.12479>.
6. V. Dinu and G. Torgrimsson, *Trident pair production in plane waves: Coherence, exchange, and spacetime inhomogeneity*, Phys. Rev. D **97**, 036021 (2018), <https://arxiv.org/abs/1711.04344>.
7. A. Ilderton, B. King, and D. Seipt, *Extended locally constant field approximation for nonlinear Compton scattering*, Phys. Rev. A **99**, 042121 (2019), <https://arxiv.org/abs/1808.10339>.
8. B. King and H. Ruhl, *Trident pair production in a constant crossed field*, Phys. Rev. D **88**, 013005 (2013), <https://arxiv.org/abs/1303.1356>.
9. C. F. Nielsen et al., *Radiation reaction near the classical limit in aligned crystals*, Phys. Rev. D **102**, 052004 (2020), <https://arxiv.org/abs/2008.10411>.
10. A. Di Piazza, T. N. Wistisen, M. Tamburini, and U. I. Uggerhøj, *Testing strong field QED close to the fully nonperturbative regime using aligned crystals*, Phys. Rev. Lett. **124**, 044801 (2020), <https://arxiv.org/abs/1911.04749>.
11. L.-M. Peng, G. Ren, S. L. Dudarev, and M. J. Whelan, *Robust parameterization of elastic and absorptive electron atomic scattering factors*, Acta Cryst. A **52**, 257–276 (1996), <https://doi.org/10.1107/S0108767395014371> (tabulated coefficients verified via <https://raw.githubusercontent.com/cctbx/cctbx_project/master/cctbx/eltbx/electron_scattering/peng1996.cpp>).
12. H. Abramowicz et al. (LUXE Collaboration), *Technical Design Report for the LUXE Experiment*, Eur. Phys. J. ST **233**, 1709 (2024), <https://arxiv.org/abs/2308.00515>.

## Comparison with known results

- **Prior Physics Commons submissions:** This submission revises our earlier submission on GitHub Issue `#15114` (`OpenRSI-Foundation/physics-commons`) to address both reviewer requests in full; no other Physics Commons submissions exist for `PC-7473`.
- **Comparison with CERN NA63 (`2307.03464`):** NA63 used the strictly positive Weizsäcker–Williams approximation (omitting interference and exchange) and claimed $\sim 10\%$ agreement with a consistent QED treatment. Our exact CCF direct+exchange calculation refutes that claim in both sign and magnitude across the entire crystal field range ($\chi \le 13.2 < \chi_*^{\rm tot} = 27.20$). Going beyond the naive uniform-field model of our earlier draft (which overpredicted $400\,\mu\text{m}$ Ge two-step yields by $\sim 700\times$), our full 2D-lattice Boris-pusher crystal cascade reproduces NA63's continuum potentials, primary energy loss ($24.0\%$), bulk aligned/amorphous yields ($1.16\times$ before private MIMOSA efficiency), total WW shift ($+0.86\%$ vs. $+0.93\%$), and Fig. 10 Bins 3–5, while revealing that NA63's own published WW formula falls $1.47\times\text{--}7.32\times$ short of NA63's published Fig. 10 Bins 7–8 WW shifts even at zero energy loss and $100\%$ acceptance—prompting our explicit withdrawal of conclusions regarding the Fig. 10 excess and explicit qualification of our crystal-cascade Fig. 14 estimates.
- **Comparison with Dinu & Torgrimsson (`1711.04344`, `1912.11017`), Ilderton, King & Seipt (`1808.10339`), and Selivanov et al. (`2605.12479`):** Our CCF engine reproduces `1711.04344` Eqs. (A10)–(A11) to $2\times 10^{-6}$, Fig. 9 to $0.02\%$, and Fig. 6's sign crossover, while adopting `2605.12479`'s differential cutting formula. By executing exact finite-pulse Volkov 1D-FFT two-step and $\mathbb{P}^{11}$ calculations directly at the $50\text{--}250\text{ GeV}$, $3\text{--}5\text{ fs}$, $\xi_0 = 5\text{--}10$ benchmarks and applying the exact same $(\xi + \text{tilt})$ nuisance profiling, we confirm quantitatively the infrared LCFA breakdown diagnosed in `1808.10339` and `1912.11017` Sec. III and prove that it swamps the LCFA-predicted one-step signal by $3.6\times\text{--}15.2\times$ in 2D, overturning the previous claim that an LCFA-baseline window clears detector systematics without calibration.
