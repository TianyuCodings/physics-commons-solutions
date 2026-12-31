# PC-001033: Lepton Universality Tests in Charged- and Neutral-Current Beauty Decays

## Result

Using published experimental measurements, official CERN HFLAV ICHEP 2026 per-source systematic correlation blocks, Dispersive Matrix BGL form factors, $q^2$-dependent non-local hadronic parameterizations, published experimental correlation matrices (including CMS HEPData `10.17182/hepdata.154898` and LHCb `2010.06011`), QED radiative corrections, and 1-loop SMEFT renormalization-group (RG) evolution through December 2026, we evaluate lepton flavor universality (LFU) across both beauty-decay classes and establish the following quantitative results:

1. **Neutral-current $b \to s \ell^+ \ell^-$ ($\mu$ vs. $e$): No nonuniversal term is required, both in a 34-observable pure-LFU test and in global 4WC/8WC fits under both Model-Dependent (`MD`) and consistent single-amplitude Data-Driven (`DD`) hadronic frameworks, while incorporating LHCb `2502.10291` strongly breaks the $(C_9^e, C_{10}^e)$ circle and mirror degeneracies.**
   - **Pure-LFU global test (34 matched LFU observables across 7 beauty decay modes:** 20 LFU ratios including LHCb 2025 $R_{K\pi\pi}^{-1}$ [`2412.11645`], LHCb 2026 high-$q^2$ $R_{K^{*0}}$ [`2604.08631`], LHCb 2025 high-$q^2$ $R_K$ [`2505.03483`], LHCb 2024 $R_\phi^{-1}$ [`2410.13748`], CMS 2024 $R_K$ [`2401.07090`], LHCb `2212.09152`/`2212.09153` with its $4\times 4$ total correlation matrix, `2110.09501`, `1912.08139`, Belle `1908.01848`/`1904.02440`; plus 8 LHCb 2025 angular LFU differences $Q_i$ [`2502.10291`] and 6 Belle $Q_{4,5}$ [`1612.05014`], with $1\%$ QED radiative uncertainty [`1605.07633`]):
     $$\chi^2_{\mathrm{SM}}/\mathrm{dof} = 31.59/34 \quad (p = 0.5863),$$
     $$\Delta C_9^{\mu-e} = -0.102\ \big(\text{68\%: }[-0.237,+0.029],\ \text{95\%: }[-0.371,+0.152]\big),$$
     $$\Delta C_{10}^{\mu-e} = +0.112\ \big(\text{68\%: }[-0.003,+0.229]\big), \qquad \Delta C_9^{\mu-e} = -\Delta C_{10}^{\mu-e} = -0.055\ \big(\text{95\%: }[-0.178,+0.065]\big).$$
     Varying the QED radiative uncertainty across $0\%$, $1\%$ uncorrelated, and $1\%$ fully correlated shifts every interval endpoint by $\le 0.004$.
   - **Relation to LHCb's own `2502.10291` fit and pure electron-only $(C_9^e, C_{10}^e)$ extraction:** LHCb's own paper (`arXiv:2502.10291`, Sec. 8) already fitted their $[1.1,6.0]\text{ GeV}^2$ $B^0\to K^{*0}e^+e^-$ angular data alongside five low-$q^2$ bins of $K^{*0}\mu^+\mu^-$ (`2003.04831`) while fixing $C_{10}^{e,\mu}$ and right-handed coefficients to SM, finding a negative shift in $C_9^e$ of order $-1$ at $>2\sigma$ (with nonlocal nuisances) and a muon–electron difference $\Delta C_9$ from $Q_i$ compatible with zero within $1\sigma$. In our `MD` (`LCSR+DM`) framework, fitting `2502.10291` alone in 1D ($C_{10}^e = 0$) gives $\Delta C_9^e = -1.452\ [-1.781,-1.102]_{68\%}$ ($3.53\sigma$; larger than LHCb's $>2\sigma$ because nonlocal nuisances are absent in `MD`). Extending to a 2D $(C_9^e, C_{10}^e)$ fit of 15 strictly electron observables (zero muon data: `2502.10291` $S_i^{ee}$, `2010.06011` with its published $4\times 4$ correlation matrix and $CP$-odd $A_T^{\mathrm{Im}}=0$, and central-$q^2$ $e^+e^-$ differential branching fractions from `2212.09153` and `2410.13748`, using a fixed correlated $15\times 15$ BGL Monte Carlo theory covariance) gives $\chi^2_{\mathrm{SM}}/\mathrm{dof} = 35.09/15$ ($p=0.0024$) $\to \chi^2_{\min} = 13.82$ ($\Delta\chi^2 = 21.27$, $4.22\sigma$ pull),
     $$\Delta C_9^e = -1.297\ \big(\text{95\%: }[-1.941,-0.622]\big), \qquad \Delta C_{10}^e = -0.027\ \big(\text{95\%: }[-0.557,+0.587]\big),$$
     while excluding the entire sign-flipped mirror half-plane $C_{10}^{\mathrm{tot},e} \ge 0$ ($\Delta C_{10}^e \ge +4.175$) by $\Delta\chi^2 = +18.12$ ($4.26\sigma$).
   - **Controlled A$\to$B$\to$C degeneracy-breaking ablation (`MD` and consistent single-amplitude `DD`) with wide non-truncated profiles and published CMS `2411.11820` + LHCb `2010.06011` correlations:**
     - **Model-Dependent (`MD`, $h_\lambda=0$, up to 98 obs):** Without electron angular data (`MD-A`, 61 obs), every electron observable is an integrated rate ratio, leaving an exact $C_{10}^{\mathrm{tot},e} \leftrightarrow -C_{10}^{\mathrm{tot},e}$ mirror symmetry ($\Delta\chi^2_{\mathrm{mirror}} = 0.00$). Adding `2502.10291` + `2010.06011` (`MD-B`, 73 obs) and CMS `2411.11820` (with HEPData $8\times 8$ statistical correlations) + $R_{K\pi\pi}^{-1}$ (`MD-C`, 98 obs) excludes the mirror half-plane by $\Delta\chi^2 = +18.14$ ($4.26\sigma$, `MD-B`) and $+18.50$ ($4.30\sigma$, `MD-C`; $+15.69$, $3.96\sigma$ for `LQCD-only DM`), and cuts every SM-branch electron/LFUV 68% and 95% width by **50.5%–58.0%** (`MD-A` $\to$ `MD-C`: $\Delta C_9^{\mu-e}$ 95% width $2.728 \to 1.224$ [$-55.1\%$]; $\Delta C_{10}^{\mu-e}$ 95% width $1.717 \to 0.722$ [$-58.0\%$]). Global LFU holds everywhere: $\Delta\chi^2_{\mathrm{LFU}} = 1.83$ ($0.84\sigma$, `LCSR+DM`) / $2.29$ ($1.00\sigma$, `LQCD-only DM`), and in the 8WC `MD` fit with right-handed operators (96 obs), 4-dof $\Delta\chi^2_{\mathrm{LFU}} = 3.56$ ($p = 0.4686$, $0.72\sigma$).
     - **Consistent single-amplitude Data-Driven (`DD`, 16-parameter $h_\lambda(q^2), h_K(q^2)$ applied identically to angular observables, muon branching fractions, and LFU ratios over the single sub-$J/\psi$ kinematic domain $q^2 \le 8.12\text{ GeV}^2$, plus $\mathcal{B}(B_s\to\mu^+\mu^-)$; $n = 56/68/93$ for `DD-A/B/C`):** Using wide outward-marching multi-sheet profiles (zero grid-boundary hits, explicitly enveloping both normal and sign-flipped $B\to K$ $h_K^{(1)}$ basins and all four $(C_9^e, C_{10}^e)$ circle sectors), we find that `DD-A` has a finite, continuous $\sim 6.9\text{–}9.1$-unit (`LCSR+DM`) or $\sim 9.9\text{–}14.1$-unit (`LQCD-only DM`) ring around the $(C_9^e, C_{10}^e)$ circle (whose global minimum sits at the $C_{10}^{\mathrm{tot},e} = 0$ apex, $\Delta C_{10}^e \approx +4.175$). Under **`LCSR+DM`**, adding `2502.10291` (`DD-A` $\to$ `DD-B` $\to$ `DD-C`) excludes the entire $C_{10}^{\mathrm{tot},e} \ge 0$ half-plane by $\Delta\chi^2 = +12.98$ ($3.60\sigma$, `DD-B`) and $+12.05$ ($3.47\sigma$, `DD-C`) and collapses the unrestricted 95% confidence widths by **80.9%–91.9%** ($C_{10}^e$: $8.987 \to 1.083 \to 1.050$ [$-88.3\%$]; $\Delta C_9^{\mu-e}$: $6.936 \to 1.435 \to 1.327$ [$-80.9\%$]; $\Delta C_{10}^{\mu-e}$: $9.123 \to 0.768 \to 0.743$ [$-91.9\%$]). Under consistent `DD-C` (`LCSR+DM`, $q^2 \le 8.12\text{ GeV}^2$), LFU remains compatible with the SM at $\Delta\chi^2_{\mathrm{LFU}} = 4.54$ (**$1.63\sigma$**; spanning $1.38\sigma$ for $q^2 \le 6.0\text{ GeV}^2$, $1.58\sigma$ for $q^2 < 8.0\text{ GeV}^2$, and $1.67\sigma\text{–}1.80\sigma$ in the 98-obs hybrid high-$q^2$ checks). Under **`LQCD-only DM`**, dropping LCSR form-factor precision while floating 16 hadronic parameters breaks the continuous 9.9–14.1-unit `DD-A` ring into **three disconnected 95% islands in every 1D projection** (cutting total 95% allowed measure by **52.1%–53.6%**): the global minimum sits on the SM branch ($\chi^2 = 72.43$, $\Delta C_9^{\mu-e}=+0.581, \Delta C_{10}^{\mu-e}=+0.357$; $\Delta\chi^2_{\mathrm{LFU}} = 3.16$, $1.26\sigma$), but three secondary basins remain allowed at 95% CL—`Apex-` ($\chi^2=72.54$, $\Delta\chi^2=+0.11$), `Apex+` ($\chi^2=74.90$, $\Delta\chi^2=+2.47$), and `Mirror` ($\chi^2=76.13$, $\Delta\chi^2=+3.70$)—requiring tighter low-$q^2$ lattice form factors and higher-precision $e^+e^-$ angular data to eliminate without LCSR.

2. **Charged-current $b \to c \ell^- \bar\nu_\ell$ ($\tau$ vs. $e,\mu$): Suggestive excess ($3.41\sigma$ 3D / $3.73\sigma$ 2D) in the official HFLAV ICHEP 2026 Nominal average, dropping to $1.63\sigma$ / $2.00\sigma$ in the Augmented average (+BaBar SL), and spanning $1.03\sigma$–$4.60\sigma$ across 7 form-factor sets $\times$ 5 datasets; not yet decisive.**
   - **7+-digit reproduction of all four official CERN HFLAV ICHEP 2026 CoCo averages** directly from the 13 CERN JSON inputs (using CoCo's `AVG` arithmetic-mean inter-experiment correlation rule):
     - 2D Nominal: $R(D) = 0.3590(240)$, $R(D^*) = 0.2798(107)$, $\rho = -0.3709$, $\chi^2/\mathrm{dof} = 17.656/15$ ($p = 0.2812$), $Z_{\mathrm{SM}} = 3.730\sigma$.
     - 2D Augmented (+BaBar SL): $R(D) = 0.3369(223)$, $R(D^*) = 0.2619(95)$, $\rho = -0.5056$, $\chi^2/\mathrm{dof} = 33.406/17$ ($p = 0.0100$), $Z_{\mathrm{SM}} = 1.997\sigma$.
     - 3D Nominal: $R(D) = 0.3590(240)$, $R(D^*) = 0.2798(107)$, $P_\tau(D^*) = -0.2984(4809)$, $\chi^2/\mathrm{dof} = 17.720/16$ ($p = 0.3406$), $Z_{\mathrm{SM}} = 3.406\sigma$ (2D: $3.727\sigma$).
     - 3D Augmented: $R(D) = 0.3369(223)$, $R(D^*) = 0.2619(95)$, $P_\tau(D^*) = -0.3883(4803)$, $\chi^2/\mathrm{dof} = 33.454/18$ ($p = 0.0147$), $Z_{\mathrm{SM}} = 1.633\sigma$ (2D: $1.996\sigma$).
   - **Forensic audit of official HFLAV JSONs (`dsscomp`/`DssComp` case-sensitivity split):** Because CoCo matches systematic names case-sensitively, the $D^{**}$ composition systematic is split into `dsscomp` (6 analyses) and `DssComp` (4 analyses). Unifying them preserves strict positive-definiteness ($\lambda_{\min} = 3.43\times 10^{-4}$ Nom / $1.71\times 10^{-4}$ Aug), improves internal $\chi^2$ ($17.720 \to 17.028$ Nom; $33.454 \to 33.175$ Aug), and shifts $Z_{2\mathrm{D}}$ from $3.727\sigma \to 3.771\sigma$ (Nom) and $1.996\sigma \to 1.969\sigma$ (Aug). Zeroing all cross-experiment correlations shifts $Z_{2\mathrm{D}}$ by only $+0.07\sigma$ (Nom) / $+0.10\sigma$ (Aug), showing that `#8088`'s Peelle's-Pertinent-Puzzle collapse under uniform scalar $f_{\mathrm{corr}}$ does not occur in the actual per-source HFLAV covariance.
   - **3D extension of Serao, Capolupo, & Pisacane (`2612.02076`):** The 3D Augmented $\chi^2 = 33.4540/18$ splits orthogonally into BaBar hadronic-vs-SL tag contrast $17.7599/2$ ($p = 1.391\times 10^{-4}$, $3.81\sigma$) + other within-collaboration $7.7168/9$ ($p = 0.5629$) + between-collaboration $7.9773/7$ ($p = 0.3346$). Across all strictly PSD systematic-only BaBar cross-covariances (continuously polished over the Schur-complement cone), $Q_{\mathrm{tot}} \in [25.449, 58.990]$ ($p \le 0.1130$) and $Z_{2\mathrm{D}} \in [0.670\sigma, 2.662\sigma]$. Finite-sample unknown-dispersion intervals $I_\tau$ match all four 2D intervals of `2612.02076` to 4 decimals and generalize to 3D (`Nom Indep [0,0.2286]`, `Nom Shared [0,0.3331]`, `Aug Indep [0,0.2306]`, `Aug Shared [0,0.2417]`). Projecting 3D $I_\tau$ onto multi-operator WET on wide non-truncated grids (zero boundary hits, resolving both quadratic branches of $C_T$ and the secondary $\mathcal{B}(B_c\to\tau\nu)\le 0.60$-allowed branch of $C_{S_R}$ under Shared dispersion, with $C_{V_L}$ on the LHC-allowed $1+C_{V_L}>0$ branch) confirms that $C_i = 0$ re-enters the 95% confidence set for every single operator ($C_{V_L}, C_{S_R}, C_T, S_1$) once unknown inter-analysis dispersion is admitted.
   - **Global 7-observable CC WET/LQ fits** (combining 3D HFLAV with $R(J/\psi) = 0.5475\pm 0.1124$ [$+2.56\sigma$ vs. HPQCD-25, incorporating LHCb `2606.10018`], $F_L(D^*) = 0.4784\pm 0.0537$ [$+0.27\sigma$], $R(\Lambda_c) = 0.2420\pm 0.0759$ [$-1.08\sigma$; updated sum rule predicts $0.3670(121)$ Nom / $0.3438(103)$ Aug], and $R(X_{\tau/\ell}) = 0.2280\pm 0.0394$ [$+0.13\sigma$]; plus LHCb 2025 $R(D^{**0}_{1,2}) = 0.1300\pm 0.0374$ [$+0.94\sigma$]): Nominal favors $C_{V_L} = +0.0622\ [+0.0467,+0.0774]$ ($3.93\sigma$), $S_1 = +0.1501$ ($3.98\sigma$), $U_1$ ($3.63\sigma$), or complex $R_2$ ($3.62\sigma$); Augmented lowers every pull to $1.60\sigma$–$2.41\sigma$ ($C_{V_L} = +0.0307$, $2.25\sigma$). Unsubtracted QED radiative corrections (`1803.05881` + `2512.05186`) further reduce $Z_{2\mathrm{D}}$ to $3.060\sigma$ (Nom) / $1.258\sigma$ (Aug).

3. **Simultaneous 1-loop RG global SMEFT synthesis (CC + NC $\Delta C_9^U$ + $b\to s\nu\bar\nu$ + $b\to s\tau^+\tau^-$ + LHC high-$p_T$, evaluated across all 8 combinations of $\Lambda \in \{2,5\}\text{ TeV} \times \{\text{Nominal, Augmented}\} \times \{\text{LCSR\_MD, DD}\}$):**
   - Pure $\mathcal{O}_{\ell q}^{(3)}$ ($W'/S_3$) fails ($\chi^2 = 68.73$ vs. SM $89.80$ at $\Lambda = 5\text{ TeV}$, `Nom + LCSR_MD`) because tree-level $b\to s\nu\bar\nu$ overshoots $R_{K^*}^\nu < 2.7$ ($R_{K^*}^\nu = 3.49$).
   - Pure 1-parameter $U_1$ ($C_{23}^{(1)}=C_{23}^{(3)}$) at $\Lambda = 5\text{ TeV}$ (`Nom + LCSR_MD`) lowers global $\chi^2$ from $89.80 \to 20.57$ ($\Delta\chi^2 = 69.23$, $8.32\sigma$) via the 1-loop $\tau$-loop photon penguin ($C_9^U = -0.872$) and 1-loop $W$-vertex mixing ($R_K^\nu = R_{K^*}^\nu = 1.74$), predicting $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-) = 5.8\times 10^{-5}$ ($4.3\times$ below LHCb `2510.13716`).
   - Under `Augmented + LCSR_MD`, pure $U_1$ exhibits a sharp internal conflict ($\chi^2_{\mathrm{CC}} = 17.2$ at $\Lambda = 5\text{ TeV}$, worse than SM $14.00$) because `MD` demands $C_9^U \approx -1.16$ while Augmented CC prefers $\epsilon_L \approx +0.031$; breaking $C_{23}^{(1)}=C_{23}^{(3)}$ or adding $\mathcal{O}_{\ell d}$ (`Full 3p`) relieves the conflict ($\chi^2 = 19.39$ Aug / $12.55$ Nom) and matches $R_K^\nu \approx 3.3\text{–}3.4$ with $R_{K^*}^\nu \approx 1.5\text{–}1.8 < 2.7$.
   - **Matched-$\Lambda$ scenario-by-scenario separation in $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-)$ between `MD` ($\tau$-penguin NP) and `DD` (charm-loop $C_9^U$):** At the global minimum (Solution 1, constructive $b\to s\nu\bar\nu$ interference) across the 5 viable SMEFT scenarios ($U_1$, Gen LH, $U_1+\mathcal{O}_{\ell d}$, $U_1+C_{33}^{(3)}$, Full 3p), the scenario-by-scenario `MD`/`DD` ratio is:
     - **Nominal CC:** **$1.99\text{–}3.52\times$** at $\Lambda = 2\text{ TeV}$ (`MD`: $[6.3\text{–}8.4]\times 10^{-5}$ vs. `DD`: $[2.4\text{–}3.5]\times 10^{-5}$) and **$1.83\text{–}3.09\times$** at $\Lambda = 5\text{ TeV}$ (`MD`: $[5.8\text{–}7.6]\times 10^{-5}$ vs. `DD`: $[2.4\text{–}3.4]\times 10^{-5}$);
     - **Augmented CC:** **$3.02\text{–}9.01\times$** at $\Lambda = 2\text{ TeV}$ (`MD`: $[3.5\text{–}5.6]\times 10^{-5}$ vs. `DD`: $[0.6\text{–}1.3]\times 10^{-5}$) and **$3.03\text{–}8.56\times$** at $\Lambda = 5\text{ TeV}$ (`MD`: $[3.4\text{–}5.4]\times 10^{-5}$ vs. `DD`: $[0.6\text{–}1.3]\times 10^{-5}$; specifically $3.03\text{–}4.08\times$ for $U_1$, $U_1+\mathcal{O}_{\ell d}$, $U_1+C_{33}^{(3)}$, Full 3p, and $8.56\times$ for Gen LH).
     - *Overcompensation branch caveat (`2609.40072` Solution 2):* In the two multi-operator scenarios where $C_{23}^{(1)}$ floats independently of $C_{23}^{(3)}$ (`Gen LH` and `Full 3p`), `DD` also admits a near-degenerate $b\to s\nu\bar\nu$ sign-flipped branch ($C_L^{\nu_\tau} \to -C_L^{\nu_\tau}$, sitting $\Delta\chi^2 = 0.01\text{–}0.20$ above Solution 1) with larger $|C_{23}^{(1)}|$ and $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-)$, which narrows the `MD`/`DD` separation to $1.37\text{–}1.95\times$ (Nom) and $2.21\text{–}3.31\times$ (Aug) in those two scenarios while leaving the $U_1$, $U_1+\mathcal{O}_{\ell d}$, and $U_1+C_{33}^{(3)}$ ratios unaffected.

## Claim

improvement of the published record

## Which open part

PC-001033 is partially resolved, with an earlier accepted Physics Commons submission (GitHub Issue `#8088`, accepted December 2026) and 2025–2026 published analyses (`2502.10291`, `2508.09986`, `2607.03531`, `2609.40072`, `2611.15869`, `2612.02076`). This submission advances three specific technical and empirical limitations left unresolved by those works:

1. **Consistent global 4WC/8WC neutral-current degeneracy-breaking analysis extending LHCb `2502.10291`, Ciuchini et al. (`2607.03531`), Hurth et al. (`2508.09986`), and `#8088`:**
   - LHCb (`2502.10291`, Sec. 8) already fitted their $[1.1,6.0]\text{ GeV}^2$ $K^{*0}e^+e^-$ angular observables together with low-$q^2$ $K^{*0}\mu^+\mu^-$ (`2003.04831`), finding a shift in $C_9^e$ of order $-1$ at $>2\sigma$ and a $\mu$–$e$ difference $\Delta C_9$ compatible with zero within $1\sigma$, but fixed $C_{10}^{e,\mu}$ and right-handed WCs to SM and did not incorporate the remaining LFU ratios, CMS `2411.11820`, or $B_s\to\mu^+\mu^-$. Hurth et al. (`2508.09986`) included `2502.10291` and CMS `2411.11820` only in LFU-universal NP fits. Ciuchini et al. (`2607.03531`) included CMS `2411.11820`, Belle `1612.05014`, and LHCb `2512.18053` (and an 8WC fit in Appendix D), but omitted `2502.10291`, `2010.06011`, `2412.11645`, `2410.13748`, `2505.03483`, `2604.08631`, `2401.07090`, and `1912.08139`. Submission `#8088` omitted `2502.10291`, `2010.06011`, `2411.11820`, `2412.11645`, and `1612.05014`, left the $(C_9^e, C_{10}^e)$ circle degeneracy unresolved (`#8088` Open Item iv), and approximated `DD` with a 6-parameter constant-$q^2$ proxy.
   - Our combined fit goes beyond LHCb `2502.10291` and the above references by: (i) floating all four left-handed WCs $(C_9^\mu, C_{10}^\mu, C_9^e, C_{10}^e)$ (and eight WCs with right-handed $C_{9,10}^{\prime\mu,e}$) simultaneously; (ii) incorporating all 20 matched LFU ratios across 7 modes, `2502.10291`, `2010.06011` (with its $4\times 4$ correlation matrix and $CP$-odd $A_T^{\mathrm{Im}}=0$), CMS `2411.11820` (with HEPData $8\times 8$ statistical correlation matrices), $B\to K\mu\mu$, $B_s\to\phi\mu\mu$, and $B_s\to\mu\mu$; (iii) extracting $(C_9^e, C_{10}^e)$ purely from 15 electron observables ($4.22\sigma$ pull with a fixed correlated $15\times 15$ BGL MC theory covariance); and (iv) performing a controlled A$\to$B$\to$C ablation with wide multi-sheet profiles under both `MD` and consistent single-amplitude 16-parameter $h_\lambda(q^2), h_K(q^2)$ `DD` ($q^2 \le 8.12\text{ GeV}^2$), quantifying mirror-branch exclusion ($>4.2\sigma$ `MD`, $>3.4\sigma$ `DD` LCSR), 81%–92% 95%-ring collapse under `LCSR+DM`, and resolving the multi-island structure (`SM`, `Apex-`, `Apex+`, `Mirror`) surviving at 95% CL in `LQCD-only DM` `DD`.
2. **Official CERN HFLAV ICHEP 2026 per-source 3D covariance, forensic `dsscomp`/`DssComp` audit, and 3D multi-operator WET extension of `2612.02076` (advancing `#8088` and `2612.02076`):**
   - `#8088` approximated HFLAV cross-experiment correlations via a scalar $f_{\mathrm{corr}} = 0.05$; Serao, Capolupo, & Pisacane (`2612.02076`) analyzed the 2D $(R(D), R(D^*))$ plane and projected $I_\tau$ only onto a 1D scale factor $\kappa$.
   - We reproduce all four official HFLAV ICHEP 2026 averages to $>7$ digits from the 13 CERN JSONs, identify and quantify the `dsscomp`/`DssComp` case-sensitivity split, and extend `2612.02076`'s orthogonal split, systematic-only PSD BaBar cross-covariance bound (which `2612.02076` evaluated locally in 2D, extended here to global 3D $Q_{\mathrm{tot}}$ and $Z_{2\mathrm{D}}$), and finite-sample $I_\tau$ dispersion intervals to 3D $(R(D), R(D^*), P_\tau(D^*))$ projected onto multi-operator WET ($C_{V_L}, C_{S_R}, C_T, S_1$).
3. **Simultaneous 1-loop RG global SMEFT likelihood fit across all four flavor and collider probes (extending `#8088` Section 5 and `2609.40072`):**
   - `#8088` performed only an analytic tree-level $\mathcal{O}_{\ell q}^{(3)}$ check, while Baltà et al. (`2609.40072`) evaluated fixed benchmark points without a global profiled likelihood coupling HFLAV Nominal/Augmented CC to degeneracy-broken `MD`/`DD` NC fits.
   - We perform the simultaneous 1-loop RG likelihood fit across all 8 combinations of $\Lambda \in \{2,5\}\text{ TeV} \times \{\text{Nominal, Augmented}\} \times \{\text{LCSR\_MD, DD}\}$ and 6 SMEFT scenarios (including high-$p_T$ collider constraints contextualized within the Energy Frontier program [`2211.11084`]), exposing the Augmented-CC conflict in pure $U_1$ under `MD` and establishing the matched-scale scenario-by-scenario `MD`/`DD` separation in $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-)$ (together with its `2609.40072` Solution 2 overcompensation branch caveat).

**What remains genuinely open (requiring future experimental data or nonperturbative lattice calculations):** (i) experimental resolution of the BaBar SL-vs-hadronic tag discrepancy and full Belle II / LHCb Run 3 measurements of $R(D^{(*)})$, $P_\tau(D^*)$, $F_L(D^*)$, $R(\Lambda_c)$, and $D^{**}$ lineshapes; (ii) nonperturbative lattice QCD+QED radiative corrections for $b\to c\ell\nu$ and $b\to s\ell^+\ell^-$; (iii) lattice determination of non-local $b\to s c\bar c$ correlators and tighter low-$q^2$ lattice form factors + higher-precision $B^0\to K^{*0}e^+e^-$ angular data to resolve both the universal $\Delta C_9^U$ question and the multi-island (`Apex-`, `Apex+`, `Mirror`) degeneracy in `LQCD-only DD` without LCSR; and (iv) experimental observation of $B^0\to K^{*0}\nu\bar\nu$, $B\to K^{(*)}\tau^+\tau^-$, and HL-LHC / future-collider high-$p_T$ $\tau\tau$ tails (`2211.11084`).

## Derivation

All formulas and numerical results below are reproduced identically by `/workspace/submission/PC-001033/verify.py`, which embeds all 13 official CERN HFLAV ICHEP 2026 JSON input files, all 7 BGL posterior tables from `arXiv:2607.03531` Appendix B, official CMS `2411.11820` HEPData tables and $8\times 8$ statistical correlation matrices (`doi:10.17182/hepdata.154898.v1/t2,t10–t12`), official LHCb `2010.06011` Sec. 10 $4\times 4$ correlations, and all verified experimental tables from primary arXiv LaTeX sources.

---

### Pillar 1: Charged-Current ($b \to c \ell^- \bar\nu_\ell$) Global Covariance, 3D Dispersion Audit, and WET/LQ Fits

#### 1.1 Official HFLAV ICHEP 2026 CoCo Per-Source Covariance Engine and `dsscomp`/`DssComp` Audit

Each of the 13 official CERN HFLAV ICHEP 2026 JSON files (`babar_input.json`, `babar_b_input.json`, `belle_a_input.json`, `belle_b_input.json`, `belle_b_tau_input.json`, `belle_c_input.json`, `lhcb_a_input.json`, `lhcb_b_input.json`, `lhcb_c_input.json`, `belleII_had_input_new.json`, `belleII_sl_input.json`, `belleII_had_tau_input.json`, `belleII_had_tau_RDstOnly_input.json`) encodes a ResultSet $r$ with parameter vector $y^{(r)}$ (subsets of $\{R(D), R(D^*), P_\tau(D^*)\}$), statistical covariance $\Sigma^{(r)}_{\mathrm{stat}}$, and named systematic error vectors $s^{(r,\alpha)}$ with internal correlation matrices $R^{(r,\alpha)}$. Across two distinct ResultSets $r \neq r'$ sharing an identical systematic name $\alpha$, the HFLAV CoCo engine (`strategy: AVG`) builds the cross-covariance block as:
$$\Sigma^{(r,r';\alpha)}_{ab} = s^{(r,\alpha)}_a\, s^{(r',\alpha)}_b\, \rho_{\mathrm{inter}}(p_a, p_b; r, r', \alpha),$$
where $\rho_{\mathrm{inter}} = +1$ if $p_a = p_b$, and for $p_a \neq p_b$ equals the arithmetic average of the intra-ResultSet off-diagonal correlations present in $r$ and $r'$:
$$\rho_{\mathrm{inter}}(p_a, p_b) = \begin{cases} \frac{1}{2}(c_r + c_{r'}) & \text{if both } r, r' \text{ contain } (p_a, p_b), \\ c_r \text{ (or } c_{r'}) & \text{if only one contains } (p_a, p_b), \\ 0 & \text{if neither contains } (p_a, p_b), \end{cases}$$
where the third branch reproduces CoCo's sentinel `10` rule verified directly against `logfile_ichep2026_3D_RDRDst.txt`. Generalized least squares (GLS) solves $\hat\theta = (X^\top \Sigma^{-1} X)^{-1} X^\top \Sigma^{-1} y$ with covariance $C_{\hat\theta} = (X^\top \Sigma^{-1} X)^{-1}$ and residual $Q = (y - X\hat\theta)^\top \Sigma^{-1} (y - X\hat\theta)$.

Against the official HFLAV ICHEP 2026 SM benchmark $(R(D)_{\mathrm{SM}}, R(D^*)_{\mathrm{SM}}, P_\tau(D^*)_{\mathrm{SM}}) = (0.296\pm 0.004,\, 0.254\pm 0.005,\, -0.497\pm 0.007)$, our engine reproduces all four official CERN HFLAV ICHEP 2026 logfiles to $>7$ significant digits:

| Official HFLAV ICHEP 2026 Fit | $R(D)$ | $R(D^*)$ | $P_\tau(D^*)$ | $\rho_{12}$ | $\chi^2/\mathrm{dof}$ ($p$) | $Z_{\mathrm{SM}}$ |
|---|---:|---:|---:|---:|---:|---:|
| 2D Nominal (10 sets) | $0.3590(240)$ | $0.2798(107)$ | — | $-0.3709$ | $17.656/15$ ($0.2812$) | $3.730\sigma$ |
| 2D Augmented (+BaBar SL) | $0.3369(223)$ | $0.2619(95)$ | — | $-0.5056$ | $33.406/17$ ($0.0100$) | $1.997\sigma$ |
| 3D Nominal (10 sets) | $0.3590(240)$ | $0.2798(107)$ | $-0.2984(4809)$ | $-0.3709$ | $17.720/16$ ($0.3406$) | $3.406\sigma$ (2D: $3.727\sigma$) |
| 3D Augmented (11 sets) | $0.3369(223)$ | $0.2619(95)$ | $-0.3883(4803)$ | $-0.5056$ | $33.454/18$ ($0.0147$) | $1.633\sigma$ (2D: $1.996\sigma$) |

**Forensic `dsscomp`/`DssComp` audit:** Inspecting all systematic keys across the 13 CERN JSONs reveals that the $D^{**}$ composition systematic is named lowercase `dsscomp` in 6 ResultSets (`belle_a`, `belle_c`, `belleII_had`, `belleII_sl`, `babar`, `babar_b`) and CamelCase `DssComp` in 4 ResultSets (`lhcb_a`, `lhcb_b`, `belle_b`, `belleII_had_tau`). Because CoCo string-matches case-sensitively, these two groups are treated as uncorrelated ($0\%$) instead of $100\%$ correlated across the same $B\to D^{**}\ell\nu$ modeling source:

| Covariance Variant | $R(D)$ | $R(D^*)$ | $\chi^2$ | $Z_{2\mathrm{D}}$ | $Z_{3\mathrm{D}}$ | $\lambda_{\min}(\Sigma)$ |
|---|---:|---:|---:|---:|---:|---:|
| **3D Nominal — Official HFLAV** | $0.3590(240)$ | $0.2798(107)$ | $17.720$ | $3.727\sigma$ | $3.406\sigma$ | $>0$ |
| 3D Nominal — Unified `dsscomp`+`DssComp` | $0.3557(243)$ | $0.2826(112)$ | $17.028$ | $3.771\sigma$ | $3.446\sigma$ | $3.43\times 10^{-4}$ |
| 3D Nominal — Zero ALL cross-expt corr | $0.3611(232)$ | $0.2788(101)$ | $17.818$ | $3.796\sigma$ | $3.480\sigma$ | $>0$ |
| **3D Augmented — Official HFLAV** | $0.3369(223)$ | $0.2619(95)$ | $33.454$ | $1.996\sigma$ | $1.633\sigma$ | $>0$ |
| 3D Augmented — Unified `dsscomp`+`DssComp` | $0.3344(227)$ | $0.2632(99)$ | $33.175$ | $1.969\sigma$ | $1.603\sigma$ | $1.71\times 10^{-4}$ |
| 3D Augmented — Zero ALL cross-expt corr | $0.3376(214)$ | $0.2620(89)$ | $33.121$ | $2.094\sigma$ | $1.738\sigma$ | $>0$ |

Zeroing all cross-experiment correlations shifts $Z_{2\mathrm{D}}$ by only $+0.07\sigma$ (Nom) and $+0.10\sigma$ (Aug), demonstrating that `#8088`'s Peelle's-Pertinent-Puzzle drop ($3.65\sigma \to 1.39\sigma$) under uniform $f_{\mathrm{corr}}\in[0,0.70]$ does not occur under the actual rank-structured per-source HFLAV covariance.

#### 1.2 $7 \times 5$ SM/Form-Factor $\times$ Dataset 3D Tension Matrix

Using the 3D HFLAV per-source covariance across 5 datasets—Nominal (10), Augmented (11), No-BaBar (9), Nom+LHCb26 (11, adding preliminary LHCb Run 2 hadronic $\tau$ $R(D)=0.351\pm 0.089\pm 0.072\pm 0.025$, $R(D^*)=0.258\pm 0.026\pm 0.023\pm 0.020$, $\rho=-0.35$ quoted in `2611.15869`), and Aug+LHCb26 (12)—against 7 published SM form-factor benchmarks:

| SM / FF Benchmark | Nominal (10) | Augmented (11) | No-BaBar (9) | Nom+LHCb26 (11) | Aug+LHCb26 (12) |
|---|---:|---:|---:|---:|---:|
| *Averages ($R(D), R(D^*)$)* | *0.3590, 0.2798* | *0.3369, 0.2619* | *0.3515, 0.2730* | *0.3591, 0.2783* | *0.3375, 0.2617* |
| *Internal $\chi^2/\mathrm{dof}$ ($p$)* | *17.72/16 (0.341)* | *33.45/18 (0.015)* | *11.04/14 (0.683)* | *18.07/18 (0.451)* | *33.47/20 (0.030)* |
| HFLAV 2026 (2D / 3D) | $3.73 / 3.41\sigma$ | $2.00 / 1.63\sigma$ | $2.79 / 2.44\sigma$ | $3.71 / 3.39\sigma$ | $2.04 / 1.68\sigma$ |
| Bernlochner HQET (`2206.11281`) | $4.60 / 4.30\sigma$ | $2.94 / 2.59\sigma$ | $3.57 / 3.24\sigma$ | $4.60 / 4.30\sigma$ | $3.00 / 2.65\sigma$ |
| Bordone HQE Pure (`2507.03569`) | $3.21 / 2.87\sigma$ | $1.39 / 1.03\sigma$ | $2.27 / 1.92\sigma$ | $3.18 / 2.85\sigma$ | $1.43 / 1.07\sigma$ |
| Bordone HQE+Exp (`2507.03569`) | $4.12 / 3.80\sigma$ | $2.31 / 1.95\sigma$ | $3.08 / 2.74\sigma$ | $4.11 / 3.79\sigma$ | $2.36 / 2.00\sigma$ |
| FLAG 2024 ($2+1$, `2411.04268`) | $3.47 / 3.14\sigma$ | $1.78 / 1.42\sigma$ | $2.57 / 2.22\sigma$ | $3.45 / 3.12\sigma$ | $1.82 / 1.46\sigma$ |
| FLAG 2024 Mixed (`2411.04268`) | $2.31 / 1.98\sigma$ | $1.38 / 1.04\sigma$ | $1.77 / 1.43\sigma$ | $2.34 / 2.01\sigma$ | $1.45 / 1.10\sigma$ |
| HPQCD Mixed (`2304.03137`) | $2.35 / 2.02\sigma$ | $1.37 / 1.03\sigma$ | $1.79 / 1.45\sigma$ | $2.37 / 2.05\sigma$ | $1.43 / 1.09\sigma$ |

Across the full 35-cell matrix, the SM tension spans **$1.03\sigma$ to $4.60\sigma$** (3D: $1.03\sigma$–$4.30\sigma$).

#### 1.3 3D Orthogonal Residual Decomposition, Systematic-Only PSD BaBar Bound, and 3D Finite-Sample $I_\tau$ WET Projection

Extending Serao, Capolupo, & Pisacane (`2612.02076`) from 2D to the full 3D $(R(D), R(D^*), P_\tau(D^*))$ Augmented covariance ($N = 21$ entries, $\mathrm{dof} = 18$), nested GLS projections onto the common mean ($X_0$), collaboration-level means ($X_c$), and BaBar-tag-split means ($X_{bs}$) yield the exact orthogonal identity:
$$Q_{\mathrm{tot}} = 33.4540/18\ (p = 0.01470) = \underbrace{Q_{\mathrm{BaBar}}}_{17.7599/2\ (p=1.391\times 10^{-4},\,3.81\sigma)} + \underbrace{Q_{\mathrm{other\,within}}}_{7.7168/9\ (p=0.5629)} + \underbrace{Q_{\mathrm{between}}}_{7.9773/7\ (p=0.3346)}.$$
Because BaBar's hadronic-tag (`1205.5442`) and SL-tag (`babar_b_input.json`) datasets are statistically disjoint, their unknown cross-covariance $K$ lies inside the systematic-only Schur-complement cone $K = S_a^{1/2} U \mathrm{diag}(s_1, s_2) V^\top S_b^{1/2}$ ($|s_i| < 1$) subject to $\lambda_{\min}(\Sigma(K)) > 0$ (which `2612.02076` evaluated for the 2D local BaBar tag test, extended here via grid search plus continuous Nelder–Mead polishing to the 3D global residual $Q_{\mathrm{tot}}$ and $Z_{2\mathrm{D}}$):
$$Q_{\mathrm{tot}} \in [25.449,\, 58.990] \quad (p \le 0.1130), \qquad Z_{2\mathrm{D}} \in [0.670\sigma,\, 2.662\sigma].$$

Adding unknown relative dispersion $\tau \ge 0$ via $\Sigma(\tau) = \Sigma + \tau^2 B$ (with $B_{\mathrm{Indep}}$ diagonal in $\theta_{\mathrm{SM},p}^2$ and $B_{\mathrm{Shared}}$ block-constant within each collaboration-parameter pair), the finite-sample $97.5\%$ dispersion interval $I_\tau = \{\tau \ge 0 : q_{\nu, 0.0125} \le W(\tau) \le q_{\nu, 0.9875}\}$ reproduces all four 2D intervals of `2612.02076` to 4 decimals (`2D Nom Indep [0, 0.2503]`, `2D Nom Shared [0, 0.4037]`, `2D Aug Indep [0.0123, 0.2478]`, `2D Aug Shared [0, 0.3017]`) and yields the 3D intervals:
- **3D Nominal:** $I_\tau^{\mathrm{Indep}} = [0.0000,\, 0.2286]$ ($\nu = 16$), $I_\tau^{\mathrm{Shared}} = [0.0000,\, 0.3331]$ ($\nu = 7$);
- **3D Augmented:** $I_\tau^{\mathrm{Indep}} = [0.0000,\, 0.2306]$ ($\nu = 18$), $I_\tau^{\mathrm{Shared}} = [0.0000,\, 0.2417]$ ($\nu = 7$).

Projecting $I_\tau$ onto multi-operator WET Wilson coefficients via the finite-sample $95.06\%$ product-coverage condition $\min_{\tau\in I_\tau} G_\tau(\vec C) \le q_{3, 0.975} = 9.3484$ (vs. fixed $\tau = 0$: $G_0(\vec C) \le q_{3, 0.95} = 7.8147$, subject to $\mathcal{B}(B_c\to\tau\nu)\le 0.60$, evaluated on 51 $\tau$ points and wide 801–1301-point grids verified to have zero endpoint hits; $C_{V_L}$ is restricted to the LHC-allowed $1+C_{V_L}>0$ branch, while both quadratic branches of $C_T$ and the secondary $\mathcal{B}(B_c\to\tau\nu)\le 0.60$-allowed branch of $C_{S_R}$ are resolved):

| 3D Dataset & Dispersion Model | $C_{V_L}$ (real, $1+C_{V_L}>0$) | $C_{S_R}$ (real) | $C_T$ (real) | $S_1: C_{S_L}=-8.9\,C_T$ |
|---|---|---|---|---|
| 3D Nominal — Fixed ($\tau=0$) | $[+0.024, +0.104]$ | $[+0.076, +0.248]$ | $\emptyset$ (excl. at 95% CL) | $[+0.057, +0.247]$ |
| 3D Nominal — Indep ($I_\tau$) | $[-0.017, +0.167]$ | $[-0.042, +0.350]$ | $[-0.049, +0.016] \cup [+0.293, +0.370]$ | $[-0.039, +0.352]$ |
| 3D Nominal — Shared ($I_\tau$) | $[-0.093, +0.254]$ | $[-1.426, -1.296] \cup [-0.208, +0.442]$ | $[-0.084, +0.111] \cup [+0.197, +0.405]$ | $[-0.207, +0.455]$ |
| 3D Augmented — Fixed ($\tau=0$) | $[-0.005, +0.066]$ | $[-0.012, +0.198]$ | $[-0.024, +0.004]$ | $[-0.011, +0.169]$ |
| 3D Augmented — Indep ($I_\tau$) | $[-0.025, +0.150]$ | $[-0.058, +0.328]$ | $[-0.046, +0.022] \cup [+0.291, +0.360]$ | $[-0.054, +0.322]$ |
| 3D Augmented — Shared ($I_\tau$) | $[-0.089, +0.175]$ | $[-1.426, -1.306] \cup [-0.192, +0.340]$ | $[-0.062, +0.088] \cup [+0.236, +0.367]$ | $[-0.196, +0.340]$ |

Thus, while pure real $C_T$ is excluded at 95% CL under fixed-covariance 3D Nominal, admitting unknown inter-analysis dispersion $I_\tau$ brings the Standard Model ($C_i = 0$) inside the 95% confidence set for every 1-operator scenario in both Nominal and Augmented data.

#### 1.4 Additional CC Channels, $R(\Lambda_c)$ Sum-Rule Matrix, Global 7-Observable WET/LQ Fits, and QED Sensitivity

Combining all additional published CC channels:
- **$R(J/\psi)$ (3 measurements:** LHCb `1711.05623` $0.71\pm 0.17\pm 0.18$, CMS `2510.21559` $0.49\pm 0.26$, and LHCb `2606.10018` $0.51\pm 0.12\pm 0.08$): **$0.5475 \pm 0.1124$**, **$+2.56\sigma$** above HPQCD-25 `2503.15090` SM $0.2597(27)$.
- **$F_L(D^*)$ (Belle `1903.03102` $0.60\pm 0.08\pm 0.04$ + LHCb PRD 110 `2311.05224` $0.41\pm 0.06\pm 0.03$):** **$0.4784 \pm 0.0537$** vs. SM $0.464(3)$ ($+0.27\sigma$).
- **$R(\Lambda_c)$ (LHCb `2201.03497`):** $0.2420 \pm 0.0759$ vs. SM $0.324(4)$ ($-1.08\sigma$). Updating the heavy-quark sum rule $R(\Lambda_c)/R(\Lambda_c)_{\mathrm{SM}} = 0.280\,R(D)/R(D)_{\mathrm{SM}} + 0.720\,R(D^*)/R(D^*)_{\mathrm{SM}}$ (`2405.06062`) across all 7 FF sets yields $R(\Lambda_c)^{\mathrm{SR}} = 0.3670(121)$ ($+1.63\sigma$ above LHCb) for HFLAV Nominal and $0.3438(103)$ ($+1.33\sigma$) for Augmented (ranging from $0.3262$ [`FLAG Mixed` Aug, $+1.09\sigma$] to $0.3752$ [`Bernlochner` Nom, $+1.74\sigma$]).
- **$R(X_{\tau/\ell})$ (Belle II `2311.07248`):** $0.2280 \pm 0.0394$ vs. SM $0.223(5)$ ($+0.13\sigma$).
- **$R(D^{**0}_{1,2})$ (LHCb 2025 `2501.14943`):** $0.1300 \pm 0.0374$ vs. SM $0.09(2)$ ($+0.94\sigma$).

Using the `2405.06062` / `1811.09603` / `1905.08253` WET master formulas at $\mu_b = 4.18\text{ GeV}$ (with $R(J/\psi)$ tensor coefficient $c_T^{J/\psi} = 14.7$ from `2405.06062`, RG ratios $S_1: C_{S_L}=-8.9\,C_T$ and $R_2: C_{S_L}=+8.4\,C_T$, and $\mathcal{B}(B_c\to\tau\nu) = (0.6/27.1)\,|1+C_{V_L}-C_{V_R}-4.35(C_{S_L}-C_{S_R})|^2$ bounded at $0.60/0.30/0.10$) in the 7-observable global CC fit ($R(D), R(D^*), P_\tau(D^*), F_L(D^*), R(J/\psi), R(\Lambda_c), R(X_{\tau/\ell})$):

| CC WET / LQ Scenario ($\mu = m_b$, $\mathcal{B}_{B_c}<0.60$) | Nominal Best Fit [68%] | $\chi^2_{\min}$ (Pull) | Augmented Best Fit [68%] | $\chi^2_{\min}$ (Pull) |
|---|---|---|---|---|
| SM (7 obs) | $0$ | $24.95$ ($3.36\sigma$) | $0$ | $14.00$ ($1.95\sigma$) |
| $C_{V_L}$ (real) | $+0.0622\ [+0.0467,+0.0774]$ | $9.54$ ($3.93\sigma$) | $+0.0307\ [+0.0172,+0.0441]$ | $8.95$ ($2.25\sigma$) |
| $C_{V_R}$ (real) | $-0.0326\ [-0.0570,-0.0076]$ | $23.26$ ($1.30\sigma$) | $-0.0112\ [-0.0340,+0.0122]$ | $13.77$ ($0.48\sigma$) |
| $C_{S_L}$ (real) | $+0.1517\ [+0.1060,+0.1950]$ | $15.31$ ($3.11\sigma$) | $+0.0974\ [+0.0536,+0.1387]$ | $9.39$ ($2.15\sigma$) |
| $C_{S_R}$ (real) | $+0.1593\ [+0.1183,+0.1987]$ | $11.82$ ($3.62\sigma$) | $+0.0950\ [+0.0562,+0.1322]$ | $8.41$ ($2.36\sigma$) |
| $C_T$ (real) | $-0.0238\ [-0.0312,-0.0162]$ | $16.05$ ($2.98\sigma$) | $-0.0117\ [-0.0186,-0.0045]$ | $11.45$ ($1.60\sigma$) |
| $S_1$: $C_{S_L}=-8.9\,C_T$ (real) | $+0.1501\ [+0.1149,+0.1840]$ | $9.09$ ($3.98\sigma$) | $+0.0811\ [+0.0484,+0.1125]$ | $8.20$ ($2.41\sigma$) |
| $R_2$: $C_{S_L}=+8.4\,C_T$ (complex) | $-0.0440 + 0.5078\,i$ | $8.70$ ($3.62\sigma$) | $-0.0026 + 0.3547\,i$ | $8.19$ ($1.92\sigma$) |
| $U_1$: $(C_{V_L}, C_{S_R})$ (real) | $(+0.0444, +0.0663)$ | $8.65$ ($3.63\sigma$) | $(+0.0133, +0.0641)$ | $8.10$ ($1.94\sigma$) |
| $C_{S_L}$ (complex, $\mathcal{B}_{B_c}=0.495/0.209$) | $-0.4788 + 0.8236\,i$ | $9.05$ ($3.57\sigma$) | $-0.1651 + 0.5853\,i$ | $8.10$ ($1.94\sigma$) |

Tightening $\mathcal{B}(B_c\to\tau\nu)<0.10$ leaves $C_{V_L}, C_{S_R}, S_1, U_1$ unaffected ($\mathcal{B}_{B_c}\le 0.063$), moderately penalizes complex $R_2$ in Nominal ($\chi^2: 8.70 \to 10.18$, $3.42\sigma$), and affects complex $C_{S_L}$ most strongly ($\chi^2: 9.05 \to 13.05$, $3.01\sigma$). Including unsubtracted soft-photon/Coulomb QED corrections (`1803.05881`: $+3.5\%$ on $R(D)$, $+1.0\%$ on $R(D^*)$) plus $1\%$ structure-dependent radiative uncertainty (`2512.05186`) lowers $Z_{2\mathrm{D}}$ from $3.727\sigma \to 3.143\sigma \to 3.060\sigma$ (Nominal) and $1.996\sigma \to 1.304\sigma \to 1.258\sigma$ (Augmented).

---

### Pillar 2: Neutral-Current ($b \to s \ell^+ \ell^-$) Degeneracy-Breaking Global Analysis

#### 2.1 Dispersive Matrix BGL Form Factors, Correlation Accounting, and Single-Amplitude Non-Local $h_\lambda(q^2)$

We reconstruct all $B\to K$, $B\to K^*$, and $B_s\to\phi$ form factors directly from the 7 BGL posterior tables in `arXiv:2607.03531` Appendix B (both `LCSR+DM` and `LQCD-only DM`), enforcing kinematic relations at $q^2=0$ ($f_+(0)=f_0(0)$, $T_1(0)=T_2(0)$, $F_2(0)=\frac{2}{m_B^2-m_V^2}F_1(0)$) and $q^2_{\max}=(m_B-m_V)^2$ ($F_1(q^2_{\max})=(m_B-m_V)f(q^2_{\max})$, $T_0(q^2_{\max})=T_2(q^2_{\max})$) to $<10^{-12}$. Using SM Wilson coefficients at $\mu_b = 4.18\text{ GeV}$ ($C_7^{\mathrm{eff}} = -0.304$, $C_9^{\mathrm{SM}} = +4.075$, $C_{10}^{\mathrm{SM}} = -4.175$, $C_{L,\nu}^{\mathrm{SM}} = -6.32$, Buras–Münz charm-loop weight $3C_1+C_2 = 0.338$ in $Y(q^2)$, $m_b^{\mathrm{pole}} = 4.80\text{ GeV}$, $\alpha_e(0) = 1/137.036$), the 16-point Gauss–Legendre helicity engine (verified to $<10^{-14}$ between the reference and vectorized batched implementations) passes all internal benchmarks:
- 16-pt vs. 48-pt quadrature convergence $< 10^{-6}$;
- Flavio SM LFU ratios (`2212.09153` Table 1) to $< 10^{-3}$: $R_K[1.1,6.0]=1.0007$, $R_{K^*}[0.1,1.1]=0.9832$, $R_{K^*}[1.1,6.0]=0.9964$;
- `2607.03531` Table 1 $b\to s\nu\bar\nu$ normalization: $\mathcal{B}(B^+\to K^+\nu\bar\nu) = 3.938\times 10^{-6}$ (vs. `2607.03531` $3.95(14)\times 10^{-6}$).

**Explicit experimental correlation accounting across every dataset:**
- **LHCb `2212.09153` ($R_K, R_{K^*}$):** Published $4\times 4$ total correlation matrix (Fig. 26) $+$ $1\%$ QED radiative error (`1605.07633`).
- **LHCb `2003.04831` ($K^{*0}\mu\mu$, 4 bins $<6\text{ GeV}^2$):** Published $8\times 8$ statistical correlation matrices (Supplemental Material Tables 11–14) $+$ diagonal systematic variances (no systematic correlation matrix is published).
- **CMS `2411.11820` ($K^{*0}\mu\mu$, 3 bins $<6\text{ GeV}^2$):** Official 3-decimal central values, separate stat/syst uncertainties, and $8\times 8$ statistical correlation matrices from HEPData (`doi:10.17182/hepdata.154898.v1/t2,t10–t12`), mapped to the LHCb convention ($P_4^{\prime\mathrm{LHCb}} = +\frac{1}{2}P_4^{\prime\mathrm{CMS}}$, $P_6^{\prime\mathrm{LHCb}} = -P_6^{\prime\mathrm{CMS}}$, $P_8^{\prime\mathrm{LHCb}} = -\frac{1}{2}P_8^{\prime\mathrm{CMS}}$, flipping rows/columns for $P_6', P_8'$; strictly PSD with $\lambda_{\min} = 0.407, 0.338, 0.528$) $+$ diagonal systematic variances (no systematic correlation matrix is published).
- **LHCb `2502.10291` ($K^{*0}e^+e^-$ in $[1.1,6.0]\text{ GeV}^2$):** Published $8\times 8$ statistical AND systematic correlation matrices (Appendix E, Tables 12–15) for the $S$-basis angular observables used in the global fit. In the separate pure-LFU $Q_i$ test, the published electron $P$-basis systematic correlation matrix applies directly (muon systematics are negligible per `2502.10291` Sec. 8), while the published electron $P$-basis statistical correlation matrix is used as a proxy because no separate $Q_i$ statistical correlation matrix is published.
- **LHCb `2010.06011` ($K^{*0}e^+e^-$ in $[0.0008,0.257]\text{ GeV}^2$):** Published $4\times 4$ fit correlation matrix from Sec. 10 ($\lambda_{\min} = 0.893$) applied to the statistical uncertainties $+$ diagonal systematic variances. Because $A_T^{\mathrm{Im}} = -2 P_3^{CP} = \sin(2\chi)\sin(\phi_L - \phi_R)$ (`2010.06011` Eq. (2)) is a $CP$ asymmetry sensitive to weak phases, it vanishes identically for real Wilson coefficients and $CP$-conserving strong phases $h_\lambda(q^2)$ (and is evaluated as $A_T^{\mathrm{Im}} = 0$ in our predictions while retaining the full $4\times 4$ experimental covariance).
- **Differential branching fractions (`1403.8044`, `2401.07090`, `2105.14007`), $\mathcal{B}(B_s^0\to\mu^+\mu^-) = (3.48\pm 0.35)\times 10^{-9}$ (combining LHCb `2108.09283` and CMS `2212.10311`), disjoint independent LFU ratios, and Belle $Q_{4,5}$ (`1612.05014`):** Treated as experimentally uncorrelated because no inter-bin experimental covariance matrices are published; theoretical form-factor and $1.8\%$ CKM $|V_{tb}V_{ts}^*|$ correlations across all 77 non-LFU observables are included via 350 correlated Monte Carlo draws from the `2607.03531` BGL covariance matrices.

**Consistent single-amplitude Data-Driven (`DD`) parameterization and kinematic domain:** Following `2607.03531` Eqs. (9)–(13) (`eq:hlambda`–`eq:HV_K`), we add the non-local charm-loop correlators $h_\lambda(q^2)$ ($\lambda \in \{-,+,0\}$) and $h_K(q^2)$ directly to the vector helicity amplitudes (fixing $h_-^{(0)} \equiv -\Delta C_7 = 0$):
$$\Delta H_V^-(q^2) = -16\pi^2\frac{m_B^2}{q^2}\big(h_-^{(2)} q^4\big) - h_-^{(1)}\widetilde{V}_{L-}^V, \qquad \Delta H_V^+(q^2) = -16\pi^2\frac{m_B^2}{q^2}\big(h_+^{(0)} + h_+^{(1)} q^2 + h_+^{(2)} q^4\big) - h_-^{(1)}\widetilde{V}_{L+}^V,$$
$$\Delta H_V^0(q^2) = -16\pi^2\frac{m_B^2}{q^2}\sqrt{q^2}\big(h_0^{(0)} + h_0^{(1)} q^2\big) - h_-^{(1)}\widetilde{V}_{L0}^V, \qquad \Delta H_V^P(q^2) = -16\pi^2\frac{m_B^2}{q^2}\frac{\sqrt{\lambda_K q^2}}{2 m_B^3}\big(h_K^{(1)} + h_K^{(2)} q^2\big) - h_-^{(1)}\widetilde{V}_L^P,$$
where $\mathrm{Re}(h_-^{(1)})$ is absorbed into the lepton-universal shift $\Delta C_9^U$, leaving 15 additional real hadronic parameters ($\mathrm{Im}(h_-^{(1)}) \equiv -\mathrm{Im}\,\Delta C_9^U$, 6 complex vector-meson coefficients $h_-^{(2)}, h_+^{(0,1,2)}, h_0^{(0,1)}$, and 2 real $B\to K$ coefficients $h_K^{(1,2)}$ — totaling 16 real hadronic parameters vs. the 18 parameters in `2607.03531` Appendix C Table 13 `tab:hlambda`, which additionally floats complex $h_-^{(0)}$), weakly regularized by broad zero-centered Gaussian priors scaled to `tab:hlambda`. Because $B\to K\ell^+\ell^-$ depends only on $|F_V(q^2)|^2 + |F_A(q^2)|^2$, the broad $h_K^{(1)}$ prior admits a secondary sign-flipped $\mathrm{Re}(F_V) < 0$ basin around $h_K^{(1)} \sim +10\times 10^{-3}$; our global search and profile scans therefore explicitly explore and envelope both $h_K^{(1)}$ sheets as well as multiple $\mathrm{Im}\,\Delta C_9^U$ phases and all four $(C_9^e, C_{10}^e)$ circle sectors. Because this Taylor expansion in $q^2$ is valid only below the charmonium threshold ($q^2 < m_{J/\psi}^2 \approx 9.6\text{ GeV}^2$), our **primary consistent `DD` fit** applies the **same** amplitude $(C_{9,10}^\ell, h_\lambda(q^2), h_K(q^2))$ uniformly to **all** angular observables, muon branching fractions, **and** muon/electron LFU ratios over the explicitly restricted sub-$J/\psi$ kinematic domain **$q^2 \le 8.12\text{ GeV}^2$** (together with $\mathcal{B}(B_s\to\mu^+\mu^-)$, which has no charm loop), omitting the 5 high-$q^2$ ($>14\text{ GeV}^2$) LFU ratios ($n = 56/68/93$ for `DD-A/B/C`). We explicitly test sensitivity to the $q^2$ cutoff ($q^2 \le 6.0$, $q^2 < 8.0$, $q^2 \le 8.12\text{ GeV}^2$, and 98-obs hybrid high-$q^2$ checks) in Sec. 2.4 below.

#### 2.2 Pure-LFU Global Fit (34 Matched Observables across 7 Modes)

| Pure-LFU Configuration | $\chi^2_{\mathrm{SM}}/\mathrm{dof}$ ($p$) | $\Delta C_9^{\mu-e}$ [68% / 95%] | $\Delta C_{10}^{\mu-e}$ [68%] | $\Delta C_9^{\mu-e}=-\Delta C_{10}^{\mu-e}$ [95%] |
|---|---:|---|---|---|
| 19 ratios (no $K\pi\pi$, QED 1%) | $15.96/19$ ($0.6596$) | $-0.093$ $[-0.235,+0.044]$ / $[-0.376,+0.170]$ | $+0.082$ $[-0.033,+0.199]$ | $-0.043$ $[-0.168,+0.078]$ |
| 20 ratios (+`2412.11645` $R_{K\pi\pi}^{-1}$) | $18.53/20$ ($0.5529$) | $-0.125$ $[-0.267,+0.012]$ / $[-0.409,+0.139]$ | $+0.110$ $[-0.004,+0.228]$ | $-0.059$ $[-0.183,+0.062]$ |
| 28 obs (+8 LHCb `2502.10291` $Q_i$) | $25.57/28$ ($0.5966$) | $-0.093$ $[-0.228,+0.037]$ / $[-0.361,+0.159]$ | $+0.117$ $[+0.002,+0.234]$ | $-0.055$ $[-0.178,+0.066]$ |
| **34 obs (+6 Belle `1612.05014` $Q$, QED 1%)** | **$31.59/34$ ($0.5863$)** | **$-0.102$ $[-0.237,+0.029]$ / $[-0.371,+0.152]$** | **$+0.112$ $[-0.003,+0.229]$** | **$-0.055$ $[-0.178,+0.065]$** |
| 34 obs (QED 0%) | $31.69/34$ ($0.5814$) | $-0.103$ $[-0.237,+0.027]$ / $[-0.369,+0.148]$ | $+0.112$ $[-0.001,+0.228]$ | $-0.055$ $[-0.177,+0.063]$ |
| 34 obs (QED 1% fully correlated) | $31.60/34$ ($0.5860$) | $-0.102$ $[-0.239,+0.031]$ / $[-0.374,+0.155]$ | $+0.112$ $[-0.004,+0.232]$ | $-0.055$ $[-0.180,+0.067]$ |

#### 2.3 Benchmark Against LHCb `2502.10291` Sec. 8 & Pure Electron-Only $(C_9^e, C_{10}^e)$ Extraction

LHCb (`2502.10291`, Sec. 8 & Fig. 8) already fitted their $[1.1,6.0]\text{ GeV}^2$ $K^{*0}e^+e^-$ angular observables together with five low-$q^2$ bins of `2003.04831` $K^{*0}\mu^+\mu^-$ (using local form factors and $z$-expanded nonlocal nuisances, fixing $C_{10}^{e,\mu}$ and right-handed WCs to SM), obtaining a negative shift in $C_9^e$ of order $-1$ at $>2\sigma$ (correlated at $\sim 40\%$ with $C_9^\mu$) and a separate 1D $Q_i$-only $\Delta C_9$ scan compatible with zero within $1\sigma$. As a direct benchmark in our `MD` (`LCSR+DM`) framework, fitting `2502.10291`'s 8 $S_i^{ee}$ observables alone with $C_{10}^e = 0$ yields $\chi^2_{\mathrm{SM}} = 19.32/8 \to 6.89$ at $\Delta C_9^e = -1.452\ [-1.781,-1.102]_{68\%}$ ($3.53\sigma$; larger than LHCb's $>2\sigma$ because nonlocal nuisance parameters are absent in `MD`).

Going beyond LHCb's fixed-$C_{10}$ analysis, a **2D $(C_9^e, C_{10}^e)$ fit to 15 strictly electron observables (zero muon data)**—`2502.10291` ($S_i^{ee}$, full $8\times 8$ stat+syst covariance), `2010.06011` ($F_L, A_T^{\mathrm{Re}}, A_T^{(2)}, A_T^{\mathrm{Im}}$ with its published $4\times 4$ correlation matrix and $A_T^{\mathrm{Im}}=0$), and central-$q^2$ $e^+e^-$ differential branching fractions (`2212.09153`, `2410.13748`), evaluated with a fixed correlated $15\times 15$ BGL Monte Carlo theory covariance (free of parameter-dependent variance bias)—gives:
$$\chi^2_{\mathrm{SM}}/\mathrm{dof} = 35.09/15\ (p = 0.0024) \;\longrightarrow\; \chi^2_{\min} = 13.82 \quad (\Delta\chi^2 = 21.27,\ \mathbf{4.22\sigma}),$$
$$\Delta C_9^e = -1.297\ \big(\text{68\%: }[-1.625,-0.961],\ \text{95\%: }[-1.941,-0.622]\big), \qquad \Delta C_{10}^e = -0.027\ \big(\text{68\%: }[-0.305,+0.273],\ \text{95\%: }[-0.557,+0.587]\big),$$
and excludes the entire sign-flipped mirror half-plane $C_{10}^{\mathrm{tot},e} \ge 0$ ($\Delta C_{10}^e \ge +4.175$) by $\Delta\chi^2 = +18.12$ ($4.26\sigma$).

#### 2.4 Controlled A/B/C Ablation in Global 4WC (`MD` & Consistent Single-Amplitude `DD`) and 8WC Fits

We perform a controlled ablation across three nested datasets: **A** (`MD`: 61 obs; `DD` $q^2 \le 8.12\text{ GeV}^2$: 56 obs — LHCb `2003.04831`, `1403.8044`, CMS `2401.07090`, `2105.14007`, LFU ratios, $\mathcal{B}(B_s\to\mu\mu)$, no `2502.10291`, no CMS `2411.11820`), **B** (`MD`: 73 obs; `DD`: 68 obs — A $+$ `2502.10291` $+$ `2010.06011`), and **C** (`MD`: 98 obs; `DD`: 93 obs — B $+$ CMS `2411.11820` $+$ `2412.11645` $R_{K\pi\pi}^{-1}$). Every profile likelihood is computed via wide outward-marching Levenberg–Marquardt scans with multi-sheet branch-wise lower envelopes and midpoint bracket refinement, asserting zero grid-boundary hits everywhere.

**Model-Dependent (`MD`, $h_\lambda = 0$) 4WC ablation (with CMS HEPData + LHCb `2010.06011` correlations):**

| `MD` Configuration ($n_{\mathrm{obs}}$) | $\chi^2_{\mathrm{SM}}$ | $\chi^2_{2\mathrm{WC-U}}$ | $\chi^2_{4\mathrm{WC}}$ | $\Delta\chi^2_{\mathrm{LFU}}$ ($Z$) | $\Delta\chi^2_{\mathrm{mirror}}$ ($C_{10}^{\mathrm{tot},e}\ge 0$) | $C_9^e$ [95% (w)] | $C_{10}^e$ [95% (w)] | $\Delta C_9^{\mu-e}$ [95% (w)] | $\Delta C_{10}^{\mu-e}$ [95% (w)] |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| **MD-A** LCSR (61) | 114.42 | 70.48 | 70.06 | 0.43 ($0.24\sigma$) | **0.00** ($0.00\sigma$) | $-1.118$ $[{-2.581},{+0.233}]$ (2.814) | $+0.045$ $[{-0.640},{+1.178}]$ (1.818) | $+0.026$ $[{-1.270},{+1.459}]$ (2.728) | $+0.075$ $[{-1.020},{+0.696}]$ (1.717) |
| **MD-B** LCSR (73) | 130.29 | 79.68 | 78.44 | 1.23 ($0.61\sigma$) | **+18.14** ($4.26\sigma$) | $-1.391$ $[{-2.001},{-0.769}]$ (1.232) | $-0.103$ $[{-0.523},{+0.365}]$ (0.888) | $+0.288$ $[{-0.345},{+0.928}]$ (1.273) | $+0.216$ $[{-0.188},{+0.573}]$ (0.761) |
| **MD-C** LCSR (98) | 177.53 | 116.98 | 115.15 | 1.83 ($0.84\sigma$) | **+18.50** ($4.30\sigma$) | $-1.411$ $[{-2.018},{-0.794}]$ (1.224) | $-0.122$ $[{-0.534},{+0.336}]$ (0.869) | $+0.310$ $[{-0.300},{+0.924}]$ (1.224) | $+0.248$ $[{-0.139},{+0.582}]$ (0.722) |
| **MD-A** LQCD (61) | 79.99 | 60.02 | 59.55 | 0.47 ($0.27\sigma$) | **0.00** ($0.00\sigma$) | $-1.095$ $[{-2.808},{+0.521}]$ (3.329) | $-0.032$ $[{-0.764},{+1.365}]$ (2.129) | $+0.022$ $[{-1.435},{+1.637}]$ (3.073) | $+0.076$ $[{-1.250},{+0.785}]$ (2.035) |
| **MD-C** LQCD (98) | 124.26 | 103.93 | 101.65 | 2.29 ($1.00\sigma$) | **+15.69** ($3.96\sigma$) | $-1.417$ $[{-2.231},{-0.568}]$ (1.663) | $-0.245$ $[{-0.675},{+0.267}]$ (0.941) | $+0.401$ $[{-0.273},{+1.076}]$ (1.349) | $+0.304$ $[{-0.117},{+0.693}]$ (0.811) |

In `MD-A`, the SM branch ($\Delta C_{10}^e = +0.045$) and its exact mirror twin ($\Delta C_{10}^e = +8.305$) are equally favored ($\Delta\chi^2_{\mathrm{mirror}} = 0.00$), separated by a $\Delta\chi^2 \approx +13.6$ barrier at $C_{10}^{\mathrm{tot},e} = 0$. Adding `2502.10291` + `2010.06011` (`A→B`) excludes the mirror branch at $4.26\sigma$ ($4.30\sigma$ in `MD-C`, $3.96\sigma$ in `MD-C LQCD`) and shrinks every SM-branch 68% and 95% width by **50.5%–58.0%** (`MD-A` $\to$ `MD-B` $\to$ `MD-C` 95% widths: $C_9^e$ $2.814 \to 1.232$ [$-56.2\%$] $\to 1.224$ [$-56.5\%$]; $C_{10}^e$ $1.818 \to 0.888$ [$-51.2\%$] $\to 0.869$ [$-52.2\%$]; $\Delta C_9^{\mu-e}$ $2.728 \to 1.273$ [$-53.4\%$] $\to 1.224$ [$-55.1\%$]; $\Delta C_{10}^{\mu-e}$ $1.717 \to 0.761$ [$-55.7\%$] $\to 0.722$ [$-58.0\%$]).

**Consistent single-amplitude Data-Driven (`DD`, 16-param $h_\lambda(q^2), h_K(q^2)$, domain $q^2 \le 8.12\text{ GeV}^2 + B_s\to\mu^+\mu^-$) 4WC ablation:**

| `DD` Configuration ($n_{\mathrm{obs}}$) | $\chi^2_{\mathrm{SM+DD}}$ | $\chi^2_{\mathrm{U+DD}}$ | $\chi^2_{\mathrm{4WC+DD}}$ (SM br.) | $\Delta\chi^2_{\mathrm{LFU}}$ ($Z$) | $\Delta\chi^2_{\mathrm{mirror}}$ | $C_{10}^e$ [95% (total w)] | $\Delta C_9^{\mu-e}$ [95% (total w)] | $\Delta C_{10}^{\mu-e}$ [95% (total w)] |
|---|---:|---:|---:|---:|---:|---|---|---|
| **DD-A** LCSR (56) | 47.77 | 43.29 | 38.67 (41.21) | 4.63 ($1.65\sigma$) | **0.00** ($0.00\sigma$) | $+4.175$ $[{-0.318},{+8.668}]$ (8.987) | $+5.356$ $[{-0.593},{+6.343}]$ (6.936) | $-3.779$ $[{-8.481},{+0.642}]$ (9.123) |
| **DD-B** LCSR (68) | 55.38 | 50.93 | 48.58 | 2.35 ($1.02\sigma$) | **+12.98** ($3.60\sigma$) | $+0.296$ $[{-0.315},{+0.769}]$ (1.083) | $+0.169$ $[{-0.440},{+0.995}]$ (1.435) | $+0.100$ $[{-0.176},{+0.592}]$ (0.768) |
| **DD-C** LCSR (93) | 93.71 | 87.33 | 82.79 | 4.54 ($1.63\sigma$) | **+12.05** ($3.47\sigma$) | $+0.146$ $[{-0.337},{+0.713}]$ (1.050) | $+0.492$ $[{-0.188},{+1.140}]$ (1.327) | $+0.317$ $[{-0.059},{+0.684}]$ (0.743) |
| **DD-A** LQCD (56) | 34.48 | 33.76 | 31.08 (31.14) | 2.68 ($1.12\sigma$) | **0.00** ($0.00\sigma$) | $+4.174$ $[{-0.776},{+9.128}]$ (9.904) | $-4.644$ $[{-6.633},{+7.457}]$ (14.090) | $-4.048$ $[{-9.156},{+0.911}]$ (10.066) |
| **DD-C** LQCD (93) | 76.57 | 75.59 | 72.43 | 3.16 ($1.26\sigma$) | **+0.11** ($0.33\sigma$) | $-0.149$ $[{-0.704},{+0.554}]\cup[{+2.819},{+6.067}]\cup[{+8.211},{+8.452}]$ (4.747) | $+0.581$ $[{-5.495},{-2.792}]\cup[{-0.704},{+1.420}]\cup[{+4.091},{+6.012}]$ (6.747) | $+0.357$ $[{-8.319},{-7.979}]\cup[{-5.887},{-2.637}]\cup[{-0.207},{+0.878}]$ (4.674) |

Key physics findings from the consistent wide-grid multi-sheet `DD` analysis:
1. **Collapse of the finite `DD-A` circle ring:** In `DD-A` (without electron angular data), floating $h_\lambda(q^2), h_K(q^2)$ eliminates the $\Delta\chi^2$ barrier at $C_{10}^{\mathrm{tot},e} = 0$ ($\Delta C_{10}^e = +4.175$), merging the SM branch and mirror branch into one finite, continuous 95% ring spanning $6.9\text{–}9.1$ units (`LCSR+DM`) or $9.9\text{–}14.1$ units (`LQCD-only DM`) — bounded externally by the integrated LFU ratios and Gaussian priors on $h_\lambda(q^2)$. Under **`LCSR+DM`**, adding `2502.10291` (`DD-A` $\to$ `DD-B` $\to$ `DD-C`) excludes the entire $C_{10}^{\mathrm{tot},e} \ge 0$ half-plane by $+12.98$ ($3.60\sigma$) in `DD-B` and $+12.05$ ($3.47\sigma$) in `DD-C`, collapsing the unrestricted 95% widths by **80.9%–91.9%** ($C_{10}^e$: $8.987 \to 1.083 \to 1.050$ [$-88.3\%$]; $\Delta C_9^{\mu-e}$: $6.936 \to 1.435 \to 1.327$ [$-80.9\%$]; $\Delta C_{10}^{\mu-e}$: $9.123 \to 0.768 \to 0.743$ [$-91.9\%$]) and 68% widths by **79.5%–95.0%**. In `DD-C` (`LCSR`), $C_{10}^\mu = +0.463\ [+0.277,+0.656]_{68\%}$, $\mathrm{Re}(h_-^{(1)}) = +0.864$, $\mathrm{Re}(h_K^{(2)}) = +9.29\times 10^{-4}$, and $\mathrm{Re}(h_-^{(2)}) = +0.32\times 10^{-5}$. (Note: in `DD-B`, the secondary flipped-$F_V$ basin at $h_K^{(1)} \approx +10.8\times 10^{-3}$ sits $\Delta\chi^2 = 0.60$ below the normal-$F_V$ basin $h_K^{(1)} \approx +0.8\times 10^{-3}$, whereas in `DD-C` the normal-$F_V$ basin $h_K^{(1)} \approx +2.1\times 10^{-3}$ is the global minimum by $0.64$; both sheets are enveloped in all reported intervals.)
2. **Resolved multi-island structure in `LQCD-only DM` `DD`:** When LCSR low-$q^2$ form-factor constraints are dropped (`DD-C LQCD`), `2502.10291` breaks the continuous 9.9–14.1-unit ring into **three disconnected 95% islands in every 1D projection** (reducing total allowed 95% measure by **52.1%–53.6%**): the global minimum sits on the SM branch at $(C_{10}^e = -0.149, \Delta C_9^{\mu-e} = +0.581, \Delta C_{10}^{\mu-e} = +0.357)$ ($\chi^2 = 72.43$, $\Delta\chi^2_{\mathrm{LFU}} = 3.16$, $1.26\sigma$), while three secondary circle basins remain allowed at 95% CL — `Apex-` ($\chi^2 = 72.54$, $\Delta\chi^2 = +0.11$, $C_{10}^e \approx +4.35, \Delta C_9^{\mu-e} \approx -3.99$, allowed at 68% CL), `Apex+` ($\chi^2 = 74.90$, $\Delta\chi^2 = +2.47$, $C_{10}^e \approx +4.27, \Delta C_9^{\mu-e} \approx +5.03$), and `Mirror` ($\chi^2 = 76.13$, $\Delta\chi^2 = +3.70$, $C_{10}^e \approx +8.35, \Delta C_9^{\mu-e} \approx -0.02$). Geometrically, `Apex-` and `Apex+` project onto the central island of $C_{10}^e / \Delta C_{10}^{\mu-e}$ while `SM` and `Mirror` project onto the central island of $\Delta C_9^{\mu-e}$, illustrating why tighter low-$q^2$ lattice form factors and Run 3 / Belle II $K^{*0}e^+e^-$ angular precision are needed for an LCSR-independent `DD` closure.
3. **Physical origin of the consistent `DD` LFU pull ($1.63\sigma$) and $q^2$-cutoff sensitivity:** Applying $h_K(q^2)$ and $\mathrm{Im}\,C_9^U$ inside the low-$q^2$ LFU ratios reduces the effective vector amplitude $\mathrm{Re}(C_{9,\mathrm{eff}})$ in $B\to K\ell\ell$; as a result, positive $\Delta C_9^{\mu-e} \approx +0.49$ no longer cancels the rate reduction from positive $\Delta C_{10}^{\mu-e} \approx +0.32$, allowing $(\Delta C_9^{\mu-e}>0, \Delta C_{10}^{\mu-e}>0)$ to simultaneously improve `2502.10291` and the slightly-below-unity low-$q^2$ LFU ratios ($R_{K_S}, R_{K^{*+}}, R_\phi^{-1}, R_{K\pi\pi}^{-1}$). Sensitivity across $q^2$ cutoffs (`LCSR+DM`):

| `DD-C` $q^2$-Domain & Covariance Variant ($n_{\mathrm{obs}}$) | $\chi^2_{\mathrm{SM+DD}}$ | $\chi^2_{\mathrm{U+DD}}$ | $\chi^2_{\mathrm{4WC+DD}}$ | $\Delta\chi^2_{\mathrm{LFU}}$ ($Z$) | $\Delta C_9^{\mu-e}$ | $\Delta C_{10}^{\mu-e}$ |
|---|---:|---:|---:|---:|---:|---:|
| Strict $q^2 \le 6.0\text{ GeV}^2$, pub. corr (91) | 90.90 | 84.52 | 80.93 | 3.59 ($1.38\sigma$) | $+0.493$ | $+0.279$ |
| Strict $q^2 < 8.0\text{ GeV}^2$, pub. corr (92) | 93.46 | 87.08 | 82.73 | 4.34 ($1.58\sigma$) | $+0.487$ | $+0.314$ |
| **Primary strict $q^2 \le 8.12\text{ GeV}^2$, pub. corr (93)** | **93.71** | **87.33** | **82.79** | **4.54 ($1.63\sigma$)** | **$+0.492$** | **$+0.317$** |
| Hybrid $\le 8.12\text{ GeV}^2$ + pert. high-$q^2$, pub. corr (98) | 95.63 | 89.25 | 84.00 | 5.25 ($1.80\sigma$) | $+0.613$ | $+0.281$ |
| Hybrid $< 8.0\text{ GeV}^2$ + pert. high-$q^2$, pub. corr (98) | 95.63 | 89.25 | 84.37 | 4.88 ($1.71\sigma$) | $+0.591$ | $+0.281$ |
| Hybrid $< 8.0\text{ GeV}^2$ + pert. high-$q^2$, diag. CMS (98) | 94.90 | 89.13 | 84.41 | 4.72 ($1.67\sigma$) | $+0.572$ | $+0.273$ |

All consistent `DD` variants remain compatible with LFU within $1.38\sigma$–$1.80\sigma$ (and $1.02\sigma$ in `DD-B`, $1.26\sigma$ in `DD-C LQCD`), with the CMS HEPData correlations shifting the $<8.0\text{ GeV}^2$ hybrid LFU pull by only $+0.04\sigma$ ($1.67\sigma \to 1.71\sigma$).

In the **extended 8WC global fit** (`MD`, `LCSR+DM`, published correlations, 96 obs excluding non-exclusive $R_{pK}$/$R_{K\pi\pi}^{-1}$): SM $\chi^2 = 174.19 \to$ 4WC-U $111.16$ (yielding $C_9^{\prime U} = +0.123 \pm 0.299$, passed directly into Pillar 3) $\to$ 8WC $107.60$, giving a 4-dof LFU test $\Delta\chi^2_{\mathrm{LFU}} = 3.56$ ($p = 0.4686$, **$0.72\sigma$**), with $C_9^\mu = -1.146\pm 0.149$, $C_{10}^\mu = +0.150\pm 0.172$, $\Delta C_9^{\mu-e} = +0.553\pm 0.377$, $\Delta C_{10}^{\mu-e} = +0.219\pm 0.158$, $C_9^{\prime\mu} = +0.188\pm 0.297$, $C_{10}^{\prime\mu} = -0.088\pm 0.152$, $\Delta C_9^{\prime\mu-e} = +0.560\pm 0.755$, and $\Delta C_{10}^{\prime\mu-e} = +0.472\pm 0.381$ (all four LFUV combinations consistent with zero at 95% CL).

---

### Pillar 3: Simultaneous 1-Loop RG Global SMEFT Likelihood Fit

In the Warsaw basis at UV scale $\Lambda \in \{2, 5\}\text{ TeV}$, we consider third-generation-coupled semileptonic operators $\mathcal{O}_{\ell q}^{(1)[3323]}$, $\mathcal{O}_{\ell q}^{(3)[3323]}$, $\mathcal{O}_{\ell d}^{[3323]}$, and $\mathcal{O}_{\ell q}^{(3)[3333]}$ following `arXiv:2609.40072` (reproducing Scenario 1 at $\Lambda = 5\text{ TeV}$, $C_{23} = -0.0445\text{ TeV}^{-2}$: $\epsilon_L = +0.0641$, $C_9^U = -0.610$, $R_K^\nu = R_{K^*}^\nu = 1.476$, $\mathcal{B}(B^+\to K^+\tau^+\tau^-) = 3.41\times 10^{-5}$):
- **Charged-current matching ($\mu_b$):**
  $$C_{V_L} \equiv \epsilon_L = -\frac{1}{\sqrt{2}\,G_F}\!\left[\frac{V_{cs}}{V_{cb}}\, C_{\ell q}^{(3)[23]} + C_{\ell q}^{(3)[33]}\right], \qquad \kappa \equiv \frac{R(D^{(*)})}{R(D^{(*)})_{\mathrm{SM}}} = (1 + \epsilon_L)^2,$$
  with Wilson coefficients $C_i$ in $\text{GeV}^{-2}$ (reported in tables in $\text{TeV}^{-2}$).
- **Neutral-current $b\to s\tau^+\tau^-$ & 1-loop $\tau$-loop photon penguin ($\mu_b$):**
  $$C_9^{\tau,\mathrm{NP}} = -C_{10}^{\tau,\mathrm{NP}} = \frac{1}{2 N_{\mathrm{WET}}}\big(C_{\ell q}^{(1)[23]} + C_{\ell q}^{(3)[23]}\big), \qquad C_9^{\prime\tau,\mathrm{NP}} = -C_{10}^{\prime\tau,\mathrm{NP}} = \frac{1}{2 N_{\mathrm{WET}}} C_{\ell d}^{[23]},$$
  $$C_9^{U,\mathrm{NP}}(\mu_b) = -\frac{\alpha_e(\mu_b)}{3\pi}\ln\!\left(\frac{\Lambda^2}{\mu_b^2}\right) C_9^{\tau,\mathrm{NP}}, \qquad C_9^{\prime U,\mathrm{NP}}(\mu_b) = -\frac{\alpha_e(\mu_b)}{3\pi}\ln\!\left(\frac{\Lambda^2}{\mu_b^2}\right) C_9^{\prime\tau,\mathrm{NP}},$$
  where $N_{\mathrm{WET}} = \frac{4 G_F}{\sqrt{2}} V_{tb} V_{ts}^* \frac{\alpha_e(\mu_b)}{4\pi}$ ($\alpha_e(\mu_b) = 1/133$), coupled directly to the interpolated $\Delta\chi^2_{\mathrm{NC}}(C_9^U)$ profile and fitted $C_9^{\prime U} = +0.123 \pm 0.299$ exported from Pillar 2 (`LCSR_MD`, where SM $C_9^U = 0$ pays $\Delta\chi^2 = 59.80$, vs. `DD`, where $\Delta\chi^2_{\mathrm{NC}}(C_9^U) = 0$ because $h_-^{(1)}$ absorbs $C_9^U$).
- **Neutrino channels $b\to s\nu\bar\nu$ including 1-loop $W$-vertex RG mixing:**
  $$\Delta C_L^{\nu_\tau} = \frac{1}{2 N_{\mathrm{WET}}}\big(C_{\ell q}^{(1)[23]} - C_{\ell q}^{(3)[23]}\big) + \frac{3}{4\sqrt{2}\,G_F \sin^2\theta_W\, V_{tb} V_{ts}^*}\ln\!\left(\frac{m_W^2}{\Lambda^2}\right)\big(C_{\ell q}^{(1)[23]} + C_{\ell q}^{(3)[23]}\big), \qquad \Delta C_R^{\nu_\tau} = \frac{1}{2 N_{\mathrm{WET}}} C_{\ell d}^{[23]},$$
  fitted to $R_K^\nu = 3.29\pm 1.02$ (combining Belle II `2311.14647` + BaBar/Belle vs. DM SM $3.95(14)\times 10^{-6}$) and Belle `1702.03224` 90% CL upper bound $R_{K^*}^\nu < 2.7$ (with $\eta_{K^*} = 3.33$ splitting $R_K^\nu$ from $R_{K^*}^\nu$ whenever $C_{\ell d}\neq 0$).
- **All four 2025–2026 $b\to s\tau^+\tau^-$ 90% CL upper limits + LHC high-$p_T$ bounds:** Following `2609.40072`, Belle+Belle II $\mathcal{B}(B^+\to K^+\tau^+\tau^-) < 5.6\times 10^{-4}$ (`2603.24437`), LHCb $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-) < 2.5\times 10^{-4}$ and $\mathcal{B}(B_s^0\to\phi\tau^+\tau^-) < 4.1\times 10^{-4}$ (`2510.13716`), LHCb $\mathcal{B}(B_s^0\to\tau^+\tau^-) < 5.2\times 10^{-3}$ (90% CL from `1703.02508`; 95% CL is $6.8\times 10^{-3}$), plus LHC high-$p_T$ $\tau\tau$/mono-$\tau$ limits (`1811.07920`, `2211.11084`, `2609.40072`, reported explicitly as `lhc=` in `verify.py`).

**Matched-$\Lambda$ global 1-loop RG SMEFT fit summary ($\Lambda = 5\text{ TeV}$ across all four `CC` $\times$ `NC` combinations; complete $\Lambda = 2, 5\text{ TeV}$ tables in `verify.py` output):**

| Setup & SMEFT Scenario ($\Lambda = 5\text{ TeV}$) | Best-Fit $C$ [TeV$^{-2}$] | $\chi^2_{\mathrm{tot}}$ ($\chi^2_{\mathrm{CC}}, \chi^2_{\mathrm{NC}}, \chi^2_\nu$) | Pull ($\Delta\chi^2$) | $\epsilon_L$ | $C_9^U$ | $R_K^\nu / R_{K^*}^\nu$ | $\mathcal{B}(B^0\to K^{*0}\tau\tau)$ |
|---|---|---:|---:|---:|---:|---:|---:|
| **Nom + `LCSR_MD`** (SM $\chi^2=89.80$) | | | | | | | |
| Pure $\mathcal{O}_{\ell q}^{(3)}$ (1p) | $[-0.0184]$ | $68.73$ ($14.8, 48.1, 5.8$) | $4.59\sigma$ ($21.06$) | $+0.0264$ | $-0.126$ | $3.49 / 3.49$ | $0.3\times 10^{-5}$ |
| $U_1$: $C_{23}^{(1)}=C_{23}^{(3)}$ (1p) | $[-0.0637]$ | $20.57$ ($13.3, 4.0, 2.8$) | $8.32\sigma$ ($69.23$) | $+0.0916$ | $-0.872$ | $1.74 / 1.74$ | **$5.8\times 10^{-5}$** |
| Gen LH: $(C_{23}^{(1)}, C_{23}^{(3)})$ (2p) | $[-0.0946, -0.0522]$ | $14.50$ ($10.3, 1.1, 2.5$) | $8.40\sigma$ ($75.29$) | $+0.0752$ | $-1.005$ | $2.31 / 2.31$ | **$7.6\times 10^{-5}$** |
| $U_1 + \mathcal{O}_{\ell d}$ (2p) | $[-0.0621, +0.0106]$ | $17.71$ ($12.8, 4.4, 0.1$) | $8.21\sigma$ ($72.09$) | $+0.0894$ | $-0.851$ | $3.31 / 1.26$ | **$6.2\times 10^{-5}$** |
| $U_1 + U(2)\ C_{33}^{(3)}$ (2p) | $[-0.0657, +0.1126]$ | $19.62$ ($12.4, 3.2, 2.8$) | $8.09\sigma$ ($70.18$) | $+0.0877$ | $-0.900$ | $1.78 / 1.78$ | **$6.2\times 10^{-5}$** |
| Full 3p $(C_1, C_3, C_{\ell d})$ | $[-0.0930, -0.0530, -0.0085]$ | $12.55$ ($10.4, 1.4, 0.2$) | $8.28\sigma$ ($77.25$) | $+0.0763$ | $-1.000$ | $3.31 / 1.48$ | **$6.9\times 10^{-5}$** |
| **Nom + `DD`** (SM $\chi^2=29.99$) | | | | | | | |
| $U_1$: $C_{23}^{(1)}=C_{23}^{(3)}$ (1p) | $[-0.0446]$ | $13.09$ ($9.6, 0.0, 3.4$) | $4.11\sigma$ ($16.90$) | $+0.0641$ | $-0.610$ | $1.48 / 1.48$ | **$3.0\times 10^{-5}$** |
| Gen LH: $(C_{23}^{(1)}, C_{23}^{(3)})$ (2p) | $[-0.0363, -0.0427]$ | $12.15$ ($9.5, 0.0, 2.5$) | $3.82\sigma$ ($17.84$) | $+0.0615$ | $-0.541$ | $2.16 / 2.16$ | **$2.4\times 10^{-5}$** |
| $U_1 + \mathcal{O}_{\ell d}$ (2p) | $[-0.0426, +0.0129]$ | $9.72$ ($9.5, 0.0, 0.0$) | $4.11\sigma$ ($20.27$) | $+0.0613$ | $-0.583$ | $3.27 / 1.12$ | **$3.4\times 10^{-5}$** |
| $U_1 + U(2)\ C_{33}^{(3)}$ (2p) | $[-0.0449, +0.0096]$ | $13.08$ ($9.6, 0.0, 3.4$) | $3.70\sigma$ ($16.91$) | $+0.0641$ | $-0.616$ | $1.48 / 1.48$ | **$3.1\times 10^{-5}$** |
| Full 3p $(C_1, C_3, C_{\ell d})$ | $[-0.0428, -0.0426, +0.0131]$ | $9.72$ ($9.5, 0.0, 0.0$) | $3.79\sigma$ ($20.27$) | $+0.0613$ | $-0.585$ | $3.27 / 1.12$ | **$3.4\times 10^{-5}$** |
| **Aug + `LCSR_MD`** (SM $\chi^2=78.85$) | | | | | | | |
| $U_1$: $C_{23}^{(1)}=C_{23}^{(3)}$ (1p) | $[-0.0478]$ | $32.74$ (**$17.2$**, $12.1, 3.3$) | $6.79\sigma$ ($46.11$) | $+0.0688$ | $-0.655$ | $1.52 / 1.52$ | **$3.4\times 10^{-5}$** |
| Gen LH: $(C_{23}^{(1)}, C_{23}^{(3)})$ (2p) | $[-0.0825, -0.0401]$ | $21.05$ ($13.1, 4.9, 2.8$) | $7.30\sigma$ ($57.80$) | $+0.0578$ | $-0.840$ | $2.54 / 2.54$ | **$5.4\times 10^{-5}$** |
| $U_1 + \mathcal{O}_{\ell d}$ (2p) | $[-0.0474, +0.0124]$ | $29.36$ ($17.0, 12.1, 0.0$) | $6.72\sigma$ ($49.49$) | $+0.0683$ | $-0.650$ | $3.29 / 1.15$ | **$4.0\times 10^{-5}$** |
| $U_1 + U(2)\ C_{33}^{(3)}$ (2p) | $[-0.0536, +0.1977]$ | $30.04$ ($15.7, 8.6, 3.1$) | $6.67\sigma$ ($48.81$) | $+0.0651$ | $-0.734$ | $1.60 / 1.60$ | **$4.2\times 10^{-5}$** |
| Full 3p $(C_1, C_3, C_{\ell d})$ | $[-0.0808, -0.0402, -0.0069]$ | $19.39$ ($13.1, 5.4, 0.6$) | $7.17\sigma$ ($59.45$) | $+0.0579$ | $-0.829$ | $3.44 / 1.79$ | **$4.9\times 10^{-5}$** |
| **Aug + `DD`** (SM $\chi^2=19.04$) | | | | | | | |
| $U_1$: $C_{23}^{(1)}=C_{23}^{(3)}$ (1p) | $[-0.0229]$ | $13.17$ ($9.0, 0.0, 4.2$) | $2.42\sigma$ ($5.87$) | $+0.0330$ | $-0.314$ | $1.22 / 1.22$ | **$1.0\times 10^{-5}$** |
| Gen LH: $(C_{23}^{(1)}, C_{23}^{(3)})$ (2p) | $[-0.0120, -0.0212]$ | $11.46$ ($8.9, 0.0, 2.5$) | $2.28\sigma$ ($7.59$) | $+0.0306$ | $-0.227$ | $2.16 / 2.16$ | **$0.6\times 10^{-5}$** |
| $U_1 + \mathcal{O}_{\ell d}$ (2p) | $[-0.0212, +0.0156]$ | $8.99$ ($8.9, 0.0, 0.0$) | $2.72\sigma$ ($10.05$) | $+0.0306$ | $-0.291$ | $3.26 / 1.12$ | **$1.3\times 10^{-5}$** |
| $U_1 + U(2)\ C_{33}^{(3)}$ (2p) | $[-0.0234, +0.0128]$ | $13.16$ ($9.0, 0.0, 4.1$) | $1.94\sigma$ ($5.88$) | $+0.0330$ | $-0.321$ | $1.22 / 1.22$ | **$1.0\times 10^{-5}$** |
| Full 3p $(C_1, C_3, C_{\ell d})$ | $[-0.0195, -0.0212, +0.0140]$ | $8.99$ ($8.9, 0.0, 0.0$) | $2.36\sigma$ ($10.05$) | $+0.0305$ | $-0.279$ | $3.27 / 1.10$ | **$1.2\times 10^{-5}$** |

**Matched-scale scenario-by-scenario `MD` / `DD` separation ratios in $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-)$ (global-minimum Solution 1):**

| Scale & CC Dataset | $U_1$ (1p) | Gen LH (2p) | $U_1 + \mathcal{O}_{\ell d}$ (2p) | $U_1 + C_{33}^{(3)}$ (2p) | Full 3p | Range (5 Viable Scenarios) |
|---|---:|---:|---:|---:|---:|---:|
| $\Lambda = 2\text{ TeV}$, Nominal | $2.11\times$ | $3.52\times$ | $1.99\times$ | $2.24\times$ | $2.28\times$ | **$1.99\text{–}3.52\times$** |
| $\Lambda = 5\text{ TeV}$, Nominal | $1.92\times$ | $3.09\times$ | $1.83\times$ | $2.00\times$ | $2.02\times$ | **$1.83\text{–}3.09\times$** |
| $\Lambda = 2\text{ TeV}$, Augmented | $3.60\times$ | $9.01\times$ | $3.02\times$ | $4.37\times$ | $4.26\times$ | **$3.02\text{–}9.01\times$** |
| $\Lambda = 5\text{ TeV}$, Augmented | $3.43\times$ | $8.56\times$ | $3.03\times$ | $4.08\times$ | $4.04\times$ | **$3.03\text{–}8.56\times$** |

*Near-degenerate $b\to s\nu\bar\nu$ overcompensation branch (`2609.40072` Solution 2):* When $C_{23}^{(1)}$ floats independently of $C_{23}^{(3)}$ (`Gen LH` and `Full 3p`) under `DD` (where $\Delta\chi^2_{\mathrm{NC}}(C_9^U)=0$), reversing the sign of $C_L^{\nu_\tau}$ produces a near-degenerate local minimum ($\Delta\chi^2 = 0.01\text{–}0.20$ above Solution 1) with larger $|C_{23}^{(1)}|$ and $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-)$: `Gen LH` Sol. 2 gives $5.4\times 10^{-5}$ ($\Lambda=2\text{ TeV}$ Nom, `MD/DD` $= 1.56\times$), $5.5\times 10^{-5}$ ($5\text{ TeV}$ Nom, $1.37\times$), $2.4\times 10^{-5}$ ($2\text{ TeV}$ Aug, $2.34\times$), and $2.5\times 10^{-5}$ ($5\text{ TeV}$ Aug, $2.21\times$); `Full 3p` Sol. 2 gives $3.9\times 10^{-5}$ ($1.95\times$), $4.0\times 10^{-5}$ ($1.72\times$), $1.5\times 10^{-5}$ ($3.31\times$), and $1.6\times 10^{-5}$ ($3.11\times$). The constrained $U_1$, $U_1+\mathcal{O}_{\ell d}$, and $U_1+C_{33}^{(3)}$ scenarios have no Solution 2 branch.

## Verification

All numerical tables, statistical tests, profile likelihoods, covariance audits, and SMEFT fits in this document are reproduced end-to-end by the self-contained verification script `/workspace/submission/PC-001033/verify.py` (Python `3.12.16`, `numpy 2.2.6`, `scipy 1.15.3`, standard library + `numpy` + `scipy` only, zero network calls, zero external file reads; single-threaded BLAS configured internally, with the 5 independent `DD` fits dispatched across $\le 5$ forked worker processes when available).

**Execution command (verified from `/tmp` with `-W error` to confirm zero warnings and zero path dependence):**
```bash
cd /tmp && python3 -W error /workspace/submission/PC-001033/verify.py
```

**Observed result:** Exit code `0`, **zero warnings**, total wall-clock runtime **`106.74s`** (`1m 47s`, well below the 5-minute limit), with all embedded automated assertions passing:
1. 7+-digit match to all 4 official CERN HFLAV ICHEP 2026 CoCo logfiles (2D/3D, Nominal/Augmented) $+$ strict positive-definiteness of the unified `dsscomp`+`DssComp` covariance;
2. 3D orthogonal residual identity ($<10^{-10}$), 4-decimal match to all four 2D $I_\tau$ intervals in `arXiv:2612.02076`, and zero grid-boundary hits across all 24 Pillar 1 3D $I_\tau$ WET projections;
3. BGL kinematic identities ($<10^{-12}$), 16/48-point Gauss–Legendre quadrature convergence ($<10^{-6}$), Flavio SM $R_K/R_{K^*}$ benchmarks ($<10^{-3}$), `2607.03531` Table 1 $\mathcal{B}(B^+\to K^+\nu\bar\nu) = 3.938\times 10^{-6}$, strict positive-definiteness of all 13 embedded experimental correlation matrices, and $<10^{-14}$ agreement between the vectorized batched helicity engine and the reference `bk_rate`/`bv_obs` evaluators;
4. Zero grid-boundary hits across all pure-electron, `MD`, and consistent single-amplitude `DD` multi-sheet profile intervals; mirror-branch exclusion at $>4.2\sigma$ (`MD-B/C`) and $>3.4\sigma$ (`DD-B/C` LCSR); $>50\%$ SM-branch width reduction in `MD` and $>80\%$ 95%-ring collapse in `DD` LCSR; full two-apex ring coverage in `DD-A` LQCD ($w_{95} > 13.5$) and complete 3-island 95% CL resolution in `DD-C` LQCD;
5. Reproduction of `arXiv:2609.40072` Scenario 1 at $\Lambda = 5\text{ TeV}$ ($\epsilon_L=+0.0641$, $C_9^U=-0.610$, $R_K^\nu=R_{K^*}^\nu=1.476$, $\mathcal{B}(B^+\to K^+\tau^+\tau^-)=3.41\times 10^{-5}$).

**Verbatim captured output of `python3 -W error /workspace/submission/PC-001033/verify.py`:**
```text
==========================================================================================
PILLAR 1: CHARGED-CURRENT b -> c l nu (OFFICIAL HFLAV ICHEP 2026 + WET/LQ + DISPERSION)
==========================================================================================

--- 1.1 Official HFLAV ICHEP 2026 Reproduction ---
  2D Nominal    : RD=0.3590(0.0240) RD*=0.2798(0.0107) rho12=-0.3709 chi2/dof=17.656/15 (p=0.2812) Z_SM=3.730s
  2D Augmented  : RD=0.3369(0.0223) RD*=0.2619(0.0095) rho12=-0.5056 chi2/dof=33.406/17 (p=0.0100) Z_SM=1.997s
  3D Nominal    : RD=0.3590(0.0240) RD*=0.2798(0.0107) Ptau=-0.2984(0.4809) rho12=-0.3709 chi2/dof=17.720/16 (p=0.3406) Z_SM=3.406s
  3D Augmented  : RD=0.3369(0.0223) RD*=0.2619(0.0095) Ptau=-0.3883(0.4803) rho12=-0.5056 chi2/dof=33.454/18 (p=0.0147) Z_SM=1.633s
  [ASSERT PASSED] 7+ digit match to all 4 official CERN HFLAV ICHEP 2026 CoCo logs.

--- 1.2 Per-Source HFLAV Correlation Audit & dsscomp/DssComp Case-Split ---
  [3D Nominal]
    Official HFLAV          : RD=0.3590(0.0240) RD*=0.2798(0.0107) chi2=17.720 Z2D=3.727 Z3D=3.406
    Unified dsscomp+DssComp : RD=0.3557(0.0243) RD*=0.2826(0.0112) chi2=17.028 Z2D=3.771 Z3D=3.446 (min_eig=3.43e-04)
    Zero ALL cross-expt corr: RD=0.3611(0.0232) RD*=0.2788(0.0101) chi2=17.818 Z2D=3.796 Z3D=3.480
  [3D Augmented]
    Official HFLAV          : RD=0.3369(0.0223) RD*=0.2619(0.0095) chi2=33.454 Z2D=1.996 Z3D=1.633
    Unified dsscomp+DssComp : RD=0.3344(0.0227) RD*=0.2632(0.0099) chi2=33.175 Z2D=1.969 Z3D=1.603 (min_eig=1.71e-04)
    Zero ALL cross-expt corr: RD=0.3376(0.0214) RD*=0.2620(0.0089) chi2=33.121 Z2D=2.094 Z3D=1.738

--- 1.3 7 SM/FF Benchmarks x 5 Datasets (3D HFLAV Covariance) ---
  Nominal(10)    : RD=0.3590(0.0240) RD*=0.2798(0.0107) Ptau=-0.2984(0.4809) rho12=-0.3709 chi2/dof=17.720/16 (p=0.3406)
  Augmented(11)  : RD=0.3369(0.0223) RD*=0.2619(0.0095) Ptau=-0.3883(0.4803) rho12=-0.5056 chi2/dof=33.454/18 (p=0.0147)
  No-BaBar(9)    : RD=0.3515(0.0253) RD*=0.2730(0.0114) Ptau=-0.3325(0.4812) rho12=-0.3783 chi2/dof=11.038/14 (p=0.6830)
  Nom+LHCb26(11) : RD=0.3591(0.0235) RD*=0.2783(0.0104) Ptau=-0.3056(0.4807) rho12=-0.3692 chi2/dof=18.068/18 (p=0.4512)
  Aug+LHCb26(12) : RD=0.3375(0.0219) RD*=0.2617(0.0093) Ptau=-0.3893(0.4801) rho12=-0.4994 chi2/dof=33.471/20 (p=0.0299)
  Tension Z_SM (2D / 3D):
    HFLAV 2026               : 3.73/3.41 | 2.00/1.63 | 2.79/2.44 | 3.71/3.39 | 2.04/1.68
    Bernlochner HQET (2206)  : 4.60/4.30 | 2.94/2.59 | 3.57/3.24 | 4.60/4.30 | 3.00/2.65
    Bordone HQE Pure (2507)  : 3.21/2.87 | 1.39/1.03 | 2.27/1.92 | 3.18/2.85 | 1.43/1.07
    Bordone HQE+Exp (2507)   : 4.12/3.80 | 2.31/1.95 | 3.08/2.74 | 4.11/3.79 | 2.36/2.00
    FLAG 2024 (2+1)          : 3.47/3.14 | 1.78/1.42 | 2.57/2.22 | 3.45/3.12 | 1.82/1.46
    FLAG 2024 Mixed          : 2.31/1.98 | 1.38/1.04 | 1.77/1.43 | 2.34/2.01 | 1.45/1.10
    HPQCD Mixed (2304)       : 2.35/2.02 | 1.37/1.03 | 1.79/1.45 | 2.37/2.05 | 1.43/1.09

--- 1.4 3D Orthogonal Split, Syst-Only PSD BaBar Bound & 3D I_tau WET Projection ---
  3D Augmented Split: Total=33.4540/18 (p=0.01470) = BaBar(17.7599/2, p=1.391e-04, 3.81s) + OtherWithin(7.7168/9, p=0.5629) + Between(7.9773/7, p=0.3346)
  3D Syst-only PSD BaBar Bound: Q_tot in [25.449, 58.990] (p <= 0.1130), Z_2D in [0.670s, 2.662s]
  I_tau 2D Nominal   | Indep  (dof=15): [0.0000, 0.2503]
  I_tau 2D Nominal   | Shared (dof= 6): [0.0000, 0.4037]
  I_tau 2D Augmented | Indep  (dof=17): [0.0123, 0.2478]
  I_tau 2D Augmented | Shared (dof= 6): [0.0000, 0.3017]
  I_tau 3D Nominal   | Indep  (dof=16): [0.0000, 0.2286]
  I_tau 3D Nominal   | Shared (dof= 7): [0.0000, 0.3331]
  I_tau 3D Augmented | Indep  (dof=18): [0.0000, 0.2306]
  I_tau 3D Augmented | Shared (dof= 7): [0.0000, 0.2417]
  [ASSERT PASSED] 4-decimal match to all four 2612.02076 2D I_tau intervals.
  3D Finite-Sample Projected 95% WET Intervals (wide grids, zero boundary hits; G_t<=q_{3,0.975}, fixed<=q_{3,0.95}; C_VL on LHC-allowed 1+C_VL>0 branch):
    3D Nominal   | Fixed(0): C_VL=[+0.024,+0.104] C_SR=[+0.076,+0.248] C_T=empty S_1=[+0.057,+0.247] 
    3D Nominal   | Indep   : C_VL=[-0.017,+0.167] C_SR=[-0.042,+0.350] C_T=[-0.049,+0.016] U [+0.293,+0.370] S_1=[-0.039,+0.352] 
    3D Nominal   | Shared  : C_VL=[-0.093,+0.254] C_SR=[-1.426,-1.296] U [-0.208,+0.442] C_T=[-0.084,+0.111] U [+0.197,+0.405] S_1=[-0.207,+0.455] 
    3D Augmented | Fixed(0): C_VL=[-0.005,+0.066] C_SR=[-0.012,+0.198] C_T=[-0.024,+0.004] S_1=[-0.011,+0.169] 
    3D Augmented | Indep   : C_VL=[-0.025,+0.150] C_SR=[-0.058,+0.328] C_T=[-0.046,+0.022] U [+0.291,+0.360] S_1=[-0.054,+0.322] 
    3D Augmented | Shared  : C_VL=[-0.089,+0.175] C_SR=[-1.426,-1.306] U [-0.192,+0.340] C_T=[-0.062,+0.088] U [+0.236,+0.367] S_1=[-0.196,+0.340] 
  [ASSERT PASSED] Zero grid-boundary hits across all 24 Pillar 1 3D I_tau WET intervals.

--- 1.5 Additional CC Channels, R(Lambda_c) Sum-Rule Matrix & Global WET/LQ Fits ---
  R(J/psi) avg (3 meas, incl. 2606.10018): 0.5475 +/- 0.1124 vs HPQCD-25 0.2597(0.0027) [+2.56s]
  F_L(D*)  avg (Belle + LHCb PRD110)     : 0.4784 +/- 0.0537 vs SM 0.464(0.003) [+0.27s]
  R(Lambda_c) LHCb (2201.03497)          : 0.2420 +/- 0.0759 vs SM 0.324(0.004) [-1.08s]
  R(X_tau/l) Belle II (2311.07248)       : 0.2280 +/- 0.0394 vs SM 0.223(0.005) [+0.13s]
  R(D**_1,2) LHCb (2501.14943)           : 0.1300 +/- 0.0374 vs SM 0.09(0.02) [+0.94s]
  Updated R(Lambda_c) Sum-Rule Matrix (2405.06062):
    HFLAV 2026               : Nom: 0.3670(0.0121) [+1.63s] | Aug: 0.3438(0.0103) [+1.33s]
    Bernlochner HQET (2206)  : Nom: 0.3752(0.0117) [+1.74s] | Aug: 0.3515(0.0098) [+1.43s]
    Bordone HQE Pure (2507)  : Nom: 0.3599(0.0115) [+1.54s] | Aug: 0.3371(0.0097) [+1.24s]
    Bordone HQE+Exp (2507)   : Nom: 0.3692(0.0113) [+1.66s] | Aug: 0.3459(0.0095) [+1.36s]
    FLAG 2024 (2+1)          : Nom: 0.3637(0.0120) [+1.58s] | Aug: 0.3407(0.0102) [+1.29s]
    FLAG 2024 Mixed          : Nom: 0.3482(0.0167) [+1.37s] | Aug: 0.3262(0.0149) [+1.09s]
    HPQCD Mixed (2304)       : Nom: 0.3500(0.0168) [+1.39s] | Aug: 0.3278(0.0151) [+1.11s]

  Global CC Fit (Nominal(10), 7 obs, SM chi2=24.950, p=7.7436e-04, 3.36s):
    [Bc<0.60] C_VL (real)             : p=[+0.0622] 68%=[+0.0467,+0.0774] chi2= 9.54 dchi2=15.41 pull=3.93s BR_Bc=0.025
    [Bc<0.60] C_VR (real)             : p=[-0.0326] 68%=[-0.0570,-0.0076] chi2=23.26 dchi2= 1.69 pull=1.30s BR_Bc=0.024
    [Bc<0.60] C_SL (real)             : p=[+0.1517] 68%=[+0.1060,+0.1950] chi2=15.31 dchi2= 9.64 pull=3.11s BR_Bc=0.003
    [Bc<0.60] C_SR (real)             : p=[+0.1593] 68%=[+0.1183,+0.1987] chi2=11.82 dchi2=13.13 pull=3.62s BR_Bc=0.063
    [Bc<0.60] C_T (real)              : p=[-0.0238] 68%=[-0.0312,-0.0162] chi2=16.05 dchi2= 8.90 pull=2.98s BR_Bc=0.022
    [Bc<0.60] S_1: C_SL=-8.9 C_T (r)  : p=[+0.1501] 68%=[+0.1149,+0.1840] chi2= 9.09 dchi2=15.86 pull=3.98s BR_Bc=0.003
    [Bc<0.60] R_2: C_SL=+8.4 C_T (c)  : p=[-0.0440,+0.5078] chi2= 8.70 dchi2=16.25 pull=3.62s BR_Bc=0.139
    [Bc<0.60] U_1: (C_VL, C_SR) real  : p=[+0.0444,+0.0663] chi2= 8.65 dchi2=16.30 pull=3.63s BR_Bc=0.039
    [Bc<0.60] C_SL (complex)          : p=[-0.4788,+0.8236] chi2= 9.05 dchi2=15.90 pull=3.57s BR_Bc=0.495
    [Bc<0.30] R_2: C_SL=+8.4 C_T (c)  : p=[-0.0440,+0.5078] chi2= 8.70 dchi2=16.25 pull=3.62s BR_Bc=0.139
    [Bc<0.30] C_SL (complex)          : p=[-0.2287,+0.7112] chi2=10.01 dchi2=14.94 pull=3.45s BR_Bc=0.300
    [Bc<0.10] R_2: C_SL=+8.4 C_T (c)  : p=[-0.0063,+0.4277] chi2=10.18 dchi2=14.77 pull=3.42s BR_Bc=0.100
    [Bc<0.10] C_SL (complex)          : p=[+0.0281,+0.4450] chi2=13.05 dchi2=11.90 pull=3.01s BR_Bc=0.100

  Global CC Fit (Augmented(11), 7 obs, SM chi2=14.001, p=5.1170e-02, 1.95s):
    [Bc<0.60] C_VL (real)             : p=[+0.0307] 68%=[+0.0172,+0.0441] chi2= 8.95 dchi2= 5.05 pull=2.25s BR_Bc=0.024
    [Bc<0.60] C_VR (real)             : p=[-0.0112] 68%=[-0.0340,+0.0122] chi2=13.77 dchi2= 0.23 pull=0.48s BR_Bc=0.023
    [Bc<0.60] C_SL (real)             : p=[+0.0974] 68%=[+0.0536,+0.1387] chi2= 9.39 dchi2= 4.61 pull=2.15s BR_Bc=0.007
    [Bc<0.60] C_SR (real)             : p=[+0.0950] 68%=[+0.0562,+0.1322] chi2= 8.41 dchi2= 5.59 pull=2.36s BR_Bc=0.044
    [Bc<0.60] C_T (real)              : p=[-0.0117] 68%=[-0.0186,-0.0045] chi2=11.45 dchi2= 2.55 pull=1.60s BR_Bc=0.022
    [Bc<0.60] S_1: C_SL=-8.9 C_T (r)  : p=[+0.0811] 68%=[+0.0484,+0.1125] chi2= 8.20 dchi2= 5.80 pull=2.41s BR_Bc=0.009
    [Bc<0.60] R_2: C_SL=+8.4 C_T (c)  : p=[-0.0026,+0.3547] chi2= 8.19 dchi2= 5.81 pull=1.92s BR_Bc=0.075
    [Bc<0.60] U_1: (C_VL, C_SR) real  : p=[+0.0133,+0.0641] chi2= 8.10 dchi2= 5.90 pull=1.94s BR_Bc=0.037
    [Bc<0.60] C_SL (complex)          : p=[-0.1651,+0.5853] chi2= 8.10 dchi2= 5.90 pull=1.94s BR_Bc=0.209
    [Bc<0.30] R_2: C_SL=+8.4 C_T (c)  : p=[-0.0026,+0.3547] chi2= 8.19 dchi2= 5.81 pull=1.92s BR_Bc=0.075
    [Bc<0.30] C_SL (complex)          : p=[-0.1651,+0.5853] chi2= 8.10 dchi2= 5.90 pull=1.94s BR_Bc=0.209
    [Bc<0.10] R_2: C_SL=+8.4 C_T (c)  : p=[-0.0026,+0.3547] chi2= 8.19 dchi2= 5.81 pull=1.92s BR_Bc=0.075
    [Bc<0.10] C_SL (complex)          : p=[-0.0227,+0.4182] chi2= 8.48 dchi2= 5.52 pull=1.86s BR_Bc=0.100

  CC QED Radiative Sensitivity (1803.05881 + 2512.05186):
    Nominal(10)   | Baseline                    : Z_2D = 3.727s
    Nominal(10)   | 1803.05881 (+3.5% D, +1% D*): Z_2D = 3.143s
    Nominal(10)   | +2512.05186 (1% SD err)     : Z_2D = 3.060s
    Augmented(11) | Baseline                    : Z_2D = 1.996s
    Augmented(11) | 1803.05881 (+3.5% D, +1% D*): Z_2D = 1.304s
    Augmented(11) | +2512.05186 (1% SD err)     : Z_2D = 1.258s

==========================================================================================
PILLAR 2: NEUTRAL-CURRENT b -> s l+ l- (PUBLISHED CORR + CONSISTENT DD + WIDE PROFILES)
==========================================================================================
  [ASSERT PASSED] BGL identities (<1e-12), 16/48-pt quad (<1e-6), Flavio SM R_K/R_K* (<1e-3), B->Knunu=3.938e-6, all 13 corr matrices PSD, batched engine <1e-14.

--- 2.1 Pure-LFU Global Fit (Up to 34 Matched LFU Observables across 7 Modes) ---
  [19 ratios (no Kpipi, QED 1%)] SM chi2/dof=15.96/19 (p=0.6596)
    dC9=-0.093 68%=[-0.235,+0.044] 95%=[-0.376,+0.170] | dC10=+0.082 68%=[-0.033,+0.199] | LL=-0.043 68%=[-0.107,+0.019] 95%=[-0.168,+0.078]
  [20 ratios (+2412.11645 Kpipi, QED 1%)] SM chi2/dof=18.53/20 (p=0.5529)
    dC9=-0.125 68%=[-0.267,+0.012] 95%=[-0.409,+0.139] | dC10=+0.110 68%=[-0.004,+0.228] | LL=-0.059 68%=[-0.122,+0.003] 95%=[-0.183,+0.062]
  [28 LFU obs (20 ratios + 8 LHCb25 Qi)] SM chi2/dof=25.57/28 (p=0.5966)
    dC9=-0.093 68%=[-0.228,+0.037] 95%=[-0.361,+0.159] | dC10=+0.117 68%=[+0.002,+0.234] | LL=-0.055 68%=[-0.117,+0.007] 95%=[-0.178,+0.066]
  [34 LFU obs (+6 Belle Q, QED 1%)] SM chi2/dof=31.59/34 (p=0.5863)
    dC9=-0.102 68%=[-0.237,+0.029] 95%=[-0.371,+0.152] | dC10=+0.112 68%=[-0.003,+0.229] | LL=-0.055 68%=[-0.117,+0.007] 95%=[-0.178,+0.065]
  [34 LFU obs (QED 0%)] SM chi2/dof=31.69/34 (p=0.5814)
    dC9=-0.103 68%=[-0.237,+0.027] 95%=[-0.369,+0.148] | dC10=+0.112 68%=[-0.001,+0.228] | LL=-0.055 68%=[-0.117,+0.006] 95%=[-0.177,+0.063]
  [34 LFU obs (QED 1% corr)] SM chi2/dof=31.60/34 (p=0.5860)
    dC9=-0.102 68%=[-0.239,+0.031] 95%=[-0.374,+0.155] | dC10=+0.112 68%=[-0.004,+0.232] | LL=-0.055 68%=[-0.118,+0.007] 95%=[-0.180,+0.067]

--- 2.2 Pure Electron-Only Extraction (15 obs + 2502.10291-only 1D Benchmark) ---
  2502.10291-only 1D (C10^e=0, MD): SM=19.32/8 -> min=6.89, dC9^e=-1.452 68%=[-1.781,-1.102] (pull=3.53s; cf. LHCb Sec.8 >2s w/ nonlocal nuisance)
  15-obs Electron-Only (fixed 15x15 BGL MC cov + 2010.06011 corr): SM=35.09/15 (p=0.0024) -> min=13.82 (dchi2=21.27, pull=4.22s)
    dC9^e  = -1.297 68%=[-1.625,-0.961] 95%=[-1.941,-0.622]
    dC10^e = -0.027 68%=[-0.305,+0.273] 95%=[-0.557,+0.587] | mirror half-plane (C10_tot^e>=0) excl dchi2=+18.12 (4.26s)

--- 2.3 Controlled A/B/C Degeneracy-Breaking 4WC Global Fits (MD, Published Corr) ---
  [MD-A: No 2502.10291, No CMS24 (LCSR) (61 obs)] SM=114.42 | 1WC C9^U=-1.137 (chi2=71.19, pull=6.57s) | 2WC-U=(-1.092,+0.121) chi2=70.48 | 4WC=70.06 | LFU dchi2=0.43 (0.24s) | Mirror dchi2=+0.00 (0.00s)
    C9_mu   =-1.092 | 68%=[-1.272,-0.912] (w=0.361) | 95%=[-1.446,-0.738] (w=0.708)
    C10_mu  =+0.120 | 68%=[-0.024,+0.267] (w=0.291) | 95%=[-0.158,+0.413] (w=0.571)
    C9_e    =-1.118 | 68%=[-1.843,-0.421] (w=1.423) | 95%=[-2.581,+0.233] (w=2.814)
    C10_e   =+0.045 | 68%=[-0.344,+0.545] (w=0.889) | 95%=[-0.640,+1.178] (w=1.818)
    dC9_me  =+0.026 | 68%=[-0.646,+0.733] (w=1.379) | 95%=[-1.270,+1.459] (w=2.728)
    dC10_me =+0.075 | 68%=[-0.401,+0.433] (w=0.834) | 95%=[-1.020,+0.696] (w=1.717)
  [MD-B: +2502.10291 & 2010.06011 (LCSR) (73 obs)] SM=130.29 | 1WC C9^U=-1.188 (chi2=80.15, pull=7.08s) | 2WC-U=(-1.158,+0.098) chi2=79.68 | 4WC=78.44 | LFU dchi2=1.23 (0.61s) | Mirror dchi2=+18.14 (4.26s)
    C9_mu   =-1.103 | 68%=[-1.282,-0.925] (w=0.357) | 95%=[-1.453,-0.753] (w=0.701)
    C10_mu  =+0.113 | 68%=[-0.030,+0.259] (w=0.289) | 95%=[-0.164,+0.403] (w=0.567)
    C9_e    =-1.391 | 68%=[-1.701,-1.078] (w=0.623) | 95%=[-2.001,-0.769] (w=1.232)
    C10_e   =-0.103 | 68%=[-0.321,+0.128] (w=0.449) | 95%=[-0.523,+0.365] (w=0.888)
    dC9_me  =+0.288 | 68%=[-0.034,+0.612] (w=0.646) | 95%=[-0.345,+0.928] (w=1.273)
    dC10_me =+0.216 | 68%=[+0.019,+0.401] (w=0.382) | 95%=[-0.188,+0.573] (w=0.761)
  [MD-C: FULL (+2502 +CMS24 +Kpipi LCSR) (98 obs)] SM=177.53 | 1WC C9^U=-1.157 (chi2=117.72, pull=7.73s) | 2WC-U=(-1.137,+0.118) chi2=116.98 | 4WC=115.15 | LFU dchi2=1.83 (0.84s) | Mirror dchi2=+18.50 (4.30s)
    C9_mu   =-1.102 | 68%=[-1.248,-0.954] (w=0.294) | 95%=[-1.387,-0.810] (w=0.577)
    C10_mu  =+0.126 | 68%=[-0.011,+0.266] (w=0.277) | 95%=[-0.140,+0.404] (w=0.544)
    C9_e    =-1.411 | 68%=[-1.720,-1.100] (w=0.620) | 95%=[-2.018,-0.794] (w=1.224)
    C10_e   =-0.122 | 68%=[-0.336,+0.104] (w=0.440) | 95%=[-0.534,+0.336] (w=0.869)
    dC9_me  =+0.310 | 68%=[+0.000,+0.621] (w=0.621) | 95%=[-0.300,+0.924] (w=1.224)
    dC10_me =+0.248 | 68%=[+0.060,+0.423] (w=0.363) | 95%=[-0.139,+0.582] (w=0.722)
  [MD-A_LQCD: No 2502, No CMS24 (LQCD) (61 obs)] SM=79.99 | 1WC C9^U=-1.124 (chi2=60.09, pull=4.46s) | 2WC-U=(-1.074,+0.046) chi2=60.02 | 4WC=59.55 | LFU dchi2=0.47 (0.27s) | Mirror dchi2=+0.00 (0.00s)
    C9_mu   =-1.073 | 68%=[-1.420,-0.744] (w=0.676) | 95%=[-1.774,-0.443] (w=1.331)
    C10_mu  =+0.045 | 68%=[-0.122,+0.220] (w=0.342) | 95%=[-0.277,+0.395] (w=0.672)
    C9_e    =-1.095 | 68%=[-1.949,-0.265] (w=1.684) | 95%=[-2.808,+0.521] (w=3.329)
    C10_e   =-0.032 | 68%=[-0.455,+0.552] (w=1.007) | 95%=[-0.764,+1.365] (w=2.129)
    dC9_me  =+0.022 | 68%=[-0.734,+0.818] (w=1.552) | 95%=[-1.435,+1.637] (w=3.073)
    dC10_me =+0.076 | 68%=[-0.473,+0.476] (w=0.949) | 95%=[-1.250,+0.785] (w=2.035)
  [MD-C_LQCD: FULL (LQCD) (98 obs)] SM=124.26 | 1WC C9^U=-1.124 (chi2=103.99, pull=4.50s) | 2WC-U=(-1.085,+0.040) chi2=103.93 | 4WC=101.65 | LFU dchi2=2.29 (1.00s) | Mirror dchi2=+15.69 (3.96s)
    C9_mu   =-1.016 | 68%=[-1.338,-0.706] (w=0.633) | 95%=[-1.659,-0.418] (w=1.240)
    C10_mu  =+0.059 | 68%=[-0.104,+0.228] (w=0.333) | 95%=[-0.255,+0.399] (w=0.654)
    C9_e    =-1.417 | 68%=[-1.832,-0.993] (w=0.838) | 95%=[-2.231,-0.568] (w=1.663)
    C10_e   =-0.245 | 68%=[-0.470,-0.001] (w=0.470) | 95%=[-0.675,+0.267] (w=0.941)
    dC9_me  =+0.401 | 68%=[+0.059,+0.743] (w=0.683) | 95%=[-0.273,+1.076] (w=1.349)
    dC10_me =+0.304 | 68%=[+0.101,+0.501] (w=0.400) | 95%=[-0.117,+0.693] (w=0.811)
  MD SM-Branch Width Shrinkage (A -> B [e+e- only] -> C [full]; mirror twin also excl. at >4.2s in B/C):
    C9_e    : 68% 1.423 -> 0.623 (+56.2%) -> 0.620 (+56.5%) | 95% 2.814 -> 1.232 (+56.2%) -> 1.224 (+56.5%)
    C10_e   : 68% 0.889 -> 0.449 (+49.5%) -> 0.440 (+50.5%) | 95% 1.818 -> 0.888 (+51.2%) -> 0.869 (+52.2%)
    dC9_me  : 68% 1.379 -> 0.646 (+53.2%) -> 0.621 (+55.0%) | 95% 2.728 -> 1.273 (+53.4%) -> 1.224 (+55.1%)
    dC10_me : 68% 0.834 -> 0.382 (+54.2%) -> 0.363 (+56.6%) | 95% 1.717 -> 0.761 (+55.7%) -> 0.722 (+58.0%)
  [ASSERT PASSED] Zero MD boundary hits; mirror branch excluded at >4.2s; >50% SM-branch width shrinkage; LFU <1.5s.

--- 2.4 Consistent Single-Amplitude DD 16-Param h_lambda(q^2) Fits (Domain: q^2 <= 8.12 GeV^2 + Bs->mumu) ---
  [DD-A: No 2502.10291, No CMS24 (LCSR) (56 obs)] SM+DD=47.77 | U+DD=43.29 | 4WC+DD=38.67 (SM-branch local min=41.21) | LFU dchi2=4.63 (1.65s) | Mirror dchi2=+0.00 (0.00s)
    Re(h_-^(1))=+1.205, Re(h_K^(2))=+3.77e-4, Re(h_-^(2))=-0.53e-5
    C10_mu  =+0.396 | 68%=[+0.205,+0.595] (w=0.390) | 95%=[+0.028,+0.794] (w=0.765)
    C10_e   =+4.175 | 68%=[+0.239,+8.111] (w=7.872) | 95%=[-0.318,+8.668] (w=8.987)
    dC9_me  =+5.356 | 68%=[+2.462,+5.855] (w=3.393) | 95%=[-0.593,+6.343] (w=6.936)
    dC10_me =-3.779 | 68%=[-7.756,+0.148] (w=7.904) | 95%=[-8.481,+0.642] (w=9.123)
  [DD-B: +2502.10291 & 2010.06011 (LCSR) (68 obs)] SM+DD=55.38 | U+DD=50.93 | 4WC+DD=48.58 | LFU dchi2=2.35 (1.02s) | Mirror dchi2=+12.98 (3.60s)
    Re(h_-^(1))=+1.328, Re(h_K^(2))=+5.40e-4, Re(h_-^(2))=-0.68e-5
    C10_mu  =+0.395 | 68%=[+0.206,+0.593] (w=0.387) | 95%=[+0.030,+0.791] (w=0.761)
    C10_e   =+0.296 | 68%=[-0.017,+0.534] (w=0.552) | 95%=[-0.315,+0.769] (w=1.083)
    dC9_me  =+0.169 | 68%=[-0.040,+0.567] (w=0.607) | 95%=[-0.440,+0.995] (w=1.435)
    dC10_me =+0.100 | 68%=[-0.032,+0.359] (w=0.391) | 95%=[-0.176,+0.592] (w=0.768)
  [DD-C: FULL (+2502 +CMS24 +Kpipi LCSR) (93 obs)] SM+DD=93.71 | U+DD=87.33 | 4WC+DD=82.79 | LFU dchi2=4.54 (1.63s) | Mirror dchi2=+12.05 (3.47s)
    Re(h_-^(1))=+0.864, Re(h_K^(2))=+9.29e-4, Re(h_-^(2))=+0.32e-5
    C10_mu  =+0.463 | 68%=[+0.277,+0.656] (w=0.379) | 95%=[+0.104,+0.849] (w=0.745)
    C10_e   =+0.146 | 68%=[-0.098,+0.430] (w=0.528) | 95%=[-0.337,+0.713] (w=1.050)
    dC9_me  =+0.492 | 68%=[+0.125,+0.820] (w=0.695) | 95%=[-0.188,+1.140] (w=1.327)
    dC10_me =+0.317 | 68%=[+0.096,+0.494] (w=0.397) | 95%=[-0.059,+0.684] (w=0.743)
  [DD-A_LQCD: No 2502, No CMS24 (LQCD) (56 obs)] SM+DD=34.48 | U+DD=33.76 | 4WC+DD=31.08 (SM-branch local min=31.14) | LFU dchi2=2.68 (1.12s) | Mirror dchi2=+0.00 (0.00s)
    Re(h_-^(1))=+1.824, Re(h_K^(2))=+1.64e-4, Re(h_-^(2))=-1.89e-5
    C10_mu  =+0.126 | 68%=[-0.069,+0.368] (w=0.436) | 95%=[-0.248,+0.578] (w=0.826)
    C10_e   =+4.174 | 68%=[-0.325,+8.675] (w=9.000) | 95%=[-0.776,+9.128] (w=9.904)
    dC9_me  =-4.644 | 68%=[-5.660,-2.629] U [-0.200,+0.285] U [+1.636,+6.581] (w=8.461) | 95%=[-6.633,+7.457] (w=14.090)
    dC10_me =-4.048 | 68%=[-8.580,+0.478] (w=9.058) | 95%=[-9.156,+0.911] (w=10.066)
  [DD-C_LQCD: FULL (LQCD) (93 obs)] SM+DD=76.57 | U+DD=75.59 | 4WC+DD=72.43 | LFU dchi2=3.16 (1.26s) | Mirror dchi2=+0.11 (0.33s)
    Re(h_-^(1))=+1.850, Re(h_K^(2))=+7.19e-4, Re(h_-^(2))=-1.62e-5
    C10_mu  =+0.208 | 68%=[-0.014,+0.414] (w=0.429) | 95%=[-0.200,+0.622] (w=0.822)
    C10_e   =-0.149 | 68%=[-0.417,+0.248] U [+3.629,+5.098] (w=2.134) | 95%=[-0.704,+0.554] U [+2.819,+6.067] U [+8.211,+8.452] (w=4.747)
    dC9_me  =+0.581 | 68%=[-4.656,-3.405] U [-0.187,+0.999] (w=2.437) | 95%=[-5.495,-2.792] U [-0.704,+1.420] U [+4.091,+6.012] (w=6.747)
    dC10_me =+0.357 | 68%=[-4.931,-3.454] U [+0.028,+0.577] (w=2.026) | 95%=[-8.319,-7.979] U [-5.887,-2.637] U [-0.207,+0.878] (w=4.674)
  Consistent DD Unrestricted Width Shrinkage (LCSR: DD-A -> DD-B -> DD-C; LQCD: DD-A -> DD-C total allowed measure):
    LCSR C10_e   : 68% 7.872 -> 0.552 (+93.0%) -> 0.528 (+93.3%) | 95% 8.987 -> 1.083 (+87.9%) -> 1.050 (+88.3%)
    LCSR dC9_me  : 68% 3.393 -> 0.607 (+82.1%) -> 0.695 (+79.5%) | 95% 6.936 -> 1.435 (+79.3%) -> 1.327 (+80.9%)
    LCSR dC10_me : 68% 7.904 -> 0.391 (+95.1%) -> 0.397 (+95.0%) | 95% 9.123 -> 0.768 (+91.6%) -> 0.743 (+91.9%)
    LQCD C10_e   : 95% 9.904 -> 4.747 (+52.1%) [3 disconnected 95% islands]
    LQCD dC9_me  : 95% 14.090 -> 6.747 (+52.1%) [3 disconnected 95% islands]
    LQCD dC10_me : 95% 10.066 -> 4.674 (+53.6%) [3 disconnected 95% islands]
  [ASSERT PASSED] Zero DD grid-boundary hits; LCSR mirror half-plane excluded at >3.4s (>80% 95% ring collapse); LQCD-only DD multi-island structure fully resolved.

--- 2.4b DD q^2-Domain Sensitivity & Reviewer Consistency Cross-Check (LCSR) ---
  Strict q^2 <= 6.0 GeV^2 (pub corr)            (n=91): SM=90.90 U=84.52 4WC=80.93 | LFU dchi2=3.59 (1.38s) | dC9=+0.493, dC10=+0.279
  Strict q^2 <  8.0 GeV^2 (pub corr)            (n=92): SM=93.46 U=87.08 4WC=82.73 | LFU dchi2=4.34 (1.58s) | dC9=+0.487, dC10=+0.314
  Primary strict q^2 <= 8.12 GeV^2 (pub corr)   (n=93): SM=93.71 U=87.33 4WC=82.79 | LFU dchi2=4.54 (1.63s) | dC9=+0.492, dC10=+0.317
  Hybrid <=8.12 GeV^2 + pert high-q^2 (pub)     (n=98): SM=95.63 U=89.25 4WC=84.00 | LFU dchi2=5.25 (1.80s) | dC9=+0.613, dC10=+0.281
  Hybrid <8.0 GeV^2 + pert high-q^2 (pub)       (n=98): SM=95.63 U=89.25 4WC=84.37 | LFU dchi2=4.88 (1.71s) | dC9=+0.591, dC10=+0.281
  Hybrid <8.0 GeV^2 + pert high-q^2 (diag)      (n=98): SM=94.90 U=89.13 4WC=84.41 | LFU dchi2=4.72 (1.67s) | dC9=+0.572, dC10=+0.273

--- 2.5 Extended 8WC Global Fit (MD, LCSR DM, Published Corr, excl. non-exclusive RH ratios) ---
  8WC (96 obs): SM=174.19 | 4WC-U=111.16 (C9p_U=+0.123+/-0.299) | 8WC=107.60 | 4-dof LFU dchi2=3.56 (p=0.4686, 0.72s)
    C9_mu     = -1.146 +/- 0.149  (95%: [-1.438, -0.854])
    C10_mu    = +0.150 +/- 0.172  (95%: [-0.188, +0.487])
    dC9_me    = +0.553 +/- 0.377  (95%: [-0.187, +1.293])
    dC10_me   = +0.219 +/- 0.158  (95%: [-0.092, +0.529])
    C9p_mu    = +0.188 +/- 0.297  (95%: [-0.394, +0.770])
    C10p_mu   = -0.088 +/- 0.152  (95%: [-0.386, +0.210])
    dC9p_me   = +0.560 +/- 0.755  (95%: [-0.921, +2.041])
    dC10p_me  = +0.472 +/- 0.381  (95%: [-0.275, +1.219])

==========================================================================================
PILLAR 3: SIMULTANEOUS 1-LOOP RG GLOBAL SMEFT FIT (CC + NC + b->snunu + b->stautau + LHC)
==========================================================================================
  [ASSERT PASSED] 2609.40072 Scenario 1 identity (Lam=5 TeV, C23=-0.0445): eps_L=+0.0641, C9^U=-0.610, RK_nu=RK*_nu=1.476, B(Ktt)=3.41e-5.

  [Lam=2 TeV | CC=Nominal   | NC=LCSR_MD] SM chi2=89.80 (CC=24.95, NC=59.80, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0183] | chi2=69.96 (CC=14.8 NC=49.6 nu=5.5 tau=0.00 lhc=0.02) dchi2=19.84 (4.45s)
       eps_L=+0.0263 C9^U=-0.109 RK_nu=3.42 RK*_nu=3.42 | B(Ktt)=0.4e-5 B(K*tt)=0.3e-5 B(Phitt)=0.4e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0666] | chi2=24.61 (CC=14.5 NC= 6.5 nu=3.1 tau=0.31 lhc=0.20) dchi2=65.18 (8.07s)
       eps_L=+0.0959 C9^U=-0.792 RK_nu=1.57 RK*_nu=1.57 | B(Ktt)=7.1e-5 B(K*tt)=6.3e-5 B(Phitt)=7.0e-5 B(Bstt)=3.3e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0982,-0.0570] | chi2=17.24 (CC=11.2 NC= 2.7 nu=2.6 tau=0.54 lhc=0.15) dchi2=72.56 (8.24s)
       eps_L=+0.0820 C9^U=-0.922 RK_nu=2.39 RK*_nu=2.39 | B(Ktt)=9.4e-5 B(K*tt)=8.4e-5 B(Phitt)=9.4e-5 B(Bstt)=4.4e-4
    U_1 + O_ld (2p)           : C=[-0.0652,+0.0119] | chi2=21.41 (CC=13.9 NC= 6.9 nu=0.0 tau=0.34 lhc=0.19) dchi2=68.39 (7.98s)
       eps_L=+0.0939 C9^U=-0.776 RK_nu=3.29 RK*_nu=1.17 | B(Ktt)=5.7e-5 B(K*tt)=6.9e-5 B(Phitt)=7.7e-5 B(Bstt)=3.8e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0692,+0.1305] | chi2=23.45 (CC=13.3 NC= 5.4 nu=3.1 tau=0.35 lhc=1.23) dchi2=66.35 (7.86s)
       eps_L=+0.0917 C9^U=-0.823 RK_nu=1.60 RK*_nu=1.60 | B(Ktt)=7.6e-5 B(K*tt)=6.8e-5 B(Phitt)=7.5e-5 B(Bstt)=3.6e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0960,-0.0571,-0.0080] | chi2=15.35 (CC=11.3 NC= 3.2 nu=0.3 tau=0.47 lhc=0.15) dchi2=74.45 (8.12s)
       eps_L=+0.0822 C9^U=-0.911 RK_nu=3.35 RK*_nu=1.56 | B(Ktt)=10.1e-5 B(K*tt)=7.6e-5 B(Phitt)=8.4e-5 B(Bstt)=3.9e-4

  [Lam=2 TeV | CC=Augmented | NC=LCSR_MD] SM chi2=78.85 (CC=14.00, NC=59.80, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0166] | chi2=63.91 (CC= 9.2 NC=50.5 nu=4.1 tau=0.00 lhc=0.01) dchi2=14.94 (3.86s)
       eps_L=+0.0238 C9^U=-0.098 RK_nu=3.10 RK*_nu=3.10 | B(Ktt)=0.4e-5 B(K*tt)=0.3e-5 B(Phitt)=0.3e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0484] | chi2=37.46 (CC=17.6 NC=16.1 nu=3.6 tau=0.09 lhc=0.11) dchi2=41.38 (6.43s)
       eps_L=+0.0696 C9^U=-0.575 RK_nu=1.39 RK*_nu=1.39 | B(Ktt)=4.0e-5 B(K*tt)=3.5e-5 B(Phitt)=3.9e-5 B(Bstt)=1.8e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0828,-0.0419] | chi2=25.36 (CC=13.9 NC= 8.3 nu=2.8 tau=0.24 lhc=0.08) dchi2=53.48 (7.01s)
       eps_L=+0.0603 C9^U=-0.742 RK_nu=2.58 RK*_nu=2.58 | B(Ktt)=6.3e-5 B(K*tt)=5.6e-5 B(Phitt)=6.2e-5 B(Bstt)=2.9e-4
    U_1 + O_ld (2p)           : C=[-0.0472,+0.0137] | chi2=33.73 (CC=16.9 NC=16.6 nu=0.0 tau=0.12 lhc=0.10) dchi2=45.12 (6.40s)
       eps_L=+0.0679 C9^U=-0.561 RK_nu=3.28 RK*_nu=1.11 | B(Ktt)=2.9e-5 B(K*tt)=4.1e-5 B(Phitt)=4.6e-5 B(Bstt)=2.2e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0547,+0.2047] | chi2=34.67 (CC=16.1 NC=12.3 nu=3.4 tau=0.15 lhc=2.67) dchi2=44.18 (6.32s)
       eps_L=+0.0663 C9^U=-0.650 RK_nu=1.45 RK*_nu=1.45 | B(Ktt)=4.9e-5 B(K*tt)=4.4e-5 B(Phitt)=4.9e-5 B(Bstt)=2.3e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0813,-0.0420,-0.0067] | chi2=23.71 (CC=13.9 NC= 8.8 nu=0.7 tau=0.21 lhc=0.08) dchi2=55.13 (6.87s)
       eps_L=+0.0604 C9^U=-0.733 RK_nu=3.47 RK*_nu=1.83 | B(Ktt)=6.8e-5 B(K*tt)=5.1e-5 B(Phitt)=5.6e-5 B(Bstt)=2.6e-4

  [Lam=2 TeV | CC=Nominal   | NC=DD     ] SM chi2=29.99 (CC=24.95, NC=0.00, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0152] | chi2=19.55 (CC=16.1 NC= 0.0 nu=3.4 tau=0.00 lhc=0.01) dchi2=10.44 (3.23s)
       eps_L=+0.0219 C9^U=-0.090 RK_nu=2.85 RK*_nu=2.85 | B(Ktt)=0.3e-5 B(K*tt)=0.3e-5 B(Phitt)=0.3e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0443] | chi2=13.44 (CC= 9.5 NC= 0.0 nu=3.7 tau=0.07 lhc=0.09) dchi2=16.55 (4.07s)
       eps_L=+0.0637 C9^U=-0.526 RK_nu=1.35 RK*_nu=1.35 | B(Ktt)=3.4e-5 B(K*tt)=3.0e-5 B(Phitt)=3.3e-5 B(Bstt)=1.5e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0352,-0.0427] | chi2=12.15 (CC= 9.5 NC= 0.0 nu=2.5 tau=0.04 lhc=0.08) dchi2=17.84 (3.82s)
       eps_L=+0.0615 C9^U=-0.463 RK_nu=2.16 RK*_nu=2.16 | B(Ktt)=2.7e-5 B(K*tt)=2.4e-5 B(Phitt)=2.6e-5 B(Bstt)=1.2e-4
    U_1 + O_ld (2p)           : C=[-0.0426,+0.0141] | chi2= 9.72 (CC= 9.5 NC= 0.0 nu=0.0 tau=0.08 lhc=0.08) dchi2=20.27 (4.11s)
       eps_L=+0.0613 C9^U=-0.507 RK_nu=3.27 RK*_nu=1.10 | B(Ktt)=2.3e-5 B(K*tt)=3.5e-5 B(Phitt)=3.9e-5 B(Bstt)=1.9e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0446,+0.0079] | chi2=13.43 (CC= 9.5 NC= 0.0 nu=3.7 tau=0.07 lhc=0.09) dchi2=16.56 (3.66s)
       eps_L=+0.0637 C9^U=-0.530 RK_nu=1.35 RK*_nu=1.35 | B(Ktt)=3.4e-5 B(K*tt)=3.0e-5 B(Phitt)=3.4e-5 B(Bstt)=1.6e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0416,-0.0426,+0.0132] | chi2= 9.71 (CC= 9.5 NC= 0.0 nu=0.0 tau=0.08 lhc=0.08) dchi2=20.28 (3.79s)
       eps_L=+0.0613 C9^U=-0.500 RK_nu=3.27 RK*_nu=1.12 | B(Ktt)=2.3e-5 B(K*tt)=3.3e-5 B(Phitt)=3.8e-5 B(Bstt)=1.8e-4

  [Lam=2 TeV | CC=Augmented | NC=DD     ] SM chi2=19.04 (CC=14.00, NC=0.00, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0129] | chi2=12.43 (CC= 9.7 NC= 0.0 nu=2.7 tau=0.00 lhc=0.01) dchi2= 6.61 (2.57s)
       eps_L=+0.0186 C9^U=-0.077 RK_nu=2.47 RK*_nu=2.47 | B(Ktt)=0.3e-5 B(K*tt)=0.3e-5 B(Phitt)=0.3e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0225] | chi2=13.37 (CC= 9.0 NC= 0.0 nu=4.4 tau=0.01 lhc=0.02) dchi2= 5.68 (2.38s)
       eps_L=+0.0324 C9^U=-0.268 RK_nu=1.16 RK*_nu=1.16 | B(Ktt)=1.1e-5 B(K*tt)=1.0e-5 B(Phitt)=1.1e-5 B(Bstt)=0.5e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0115,-0.0213] | chi2=11.46 (CC= 8.9 NC= 0.0 nu=2.5 tau=0.00 lhc=0.02) dchi2= 7.59 (2.28s)
       eps_L=+0.0306 C9^U=-0.194 RK_nu=2.16 RK*_nu=2.16 | B(Ktt)=0.7e-5 B(K*tt)=0.6e-5 B(Phitt)=0.7e-5 B(Bstt)=0.3e-4
    U_1 + O_ld (2p)           : C=[-0.0213,+0.0161] | chi2= 9.00 (CC= 8.9 NC= 0.0 nu=0.0 tau=0.01 lhc=0.02) dchi2=10.04 (2.72s)
       eps_L=+0.0306 C9^U=-0.253 RK_nu=3.25 RK*_nu=1.14 | B(Ktt)=0.6e-5 B(K*tt)=1.3e-5 B(Phitt)=1.5e-5 B(Bstt)=0.7e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0230,+0.0099] | chi2=13.36 (CC= 9.0 NC= 0.0 nu=4.4 tau=0.01 lhc=0.03) dchi2= 5.68 (1.89s)
       eps_L=+0.0324 C9^U=-0.273 RK_nu=1.17 RK*_nu=1.17 | B(Ktt)=1.1e-5 B(K*tt)=1.0e-5 B(Phitt)=1.1e-5 B(Bstt)=0.5e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0189,-0.0212,+0.0140] | chi2= 8.99 (CC= 8.9 NC= 0.0 nu=0.0 tau=0.01 lhc=0.02) dchi2=10.05 (2.36s)
       eps_L=+0.0305 C9^U=-0.238 RK_nu=3.27 RK*_nu=1.10 | B(Ktt)=0.6e-5 B(K*tt)=1.2e-5 B(Phitt)=1.3e-5 B(Bstt)=0.6e-4

  [Lam=5 TeV | CC=Nominal   | NC=LCSR_MD] SM chi2=89.80 (CC=24.95, NC=59.80, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0184] | chi2=68.73 (CC=14.8 NC=48.1 nu=5.8 tau=0.00 lhc=0.02) dchi2=21.06 (4.59s)
       eps_L=+0.0264 C9^U=-0.126 RK_nu=3.49 RK*_nu=3.49 | B(Ktt)=0.4e-5 B(K*tt)=0.3e-5 B(Phitt)=0.4e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0637] | chi2=20.57 (CC=13.3 NC= 4.0 nu=2.8 tau=0.26 lhc=0.18) dchi2=69.23 (8.32s)
       eps_L=+0.0916 C9^U=-0.872 RK_nu=1.74 RK*_nu=1.74 | B(Ktt)=6.5e-5 B(K*tt)=5.8e-5 B(Phitt)=6.5e-5 B(Bstt)=3.0e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0946,-0.0522] | chi2=14.50 (CC=10.3 NC= 1.1 nu=2.5 tau=0.44 lhc=0.12) dchi2=75.29 (8.40s)
       eps_L=+0.0752 C9^U=-1.005 RK_nu=2.31 RK*_nu=2.31 | B(Ktt)=8.5e-5 B(K*tt)=7.6e-5 B(Phitt)=8.4e-5 B(Bstt)=4.0e-4
    U_1 + O_ld (2p)           : C=[-0.0621,+0.0106] | chi2=17.71 (CC=12.8 NC= 4.4 nu=0.1 tau=0.28 lhc=0.17) dchi2=72.09 (8.21s)
       eps_L=+0.0894 C9^U=-0.851 RK_nu=3.31 RK*_nu=1.26 | B(Ktt)=5.3e-5 B(K*tt)=6.2e-5 B(Phitt)=7.0e-5 B(Bstt)=3.4e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0657,+0.1126] | chi2=19.62 (CC=12.4 NC= 3.2 nu=2.8 tau=0.29 lhc=0.95) dchi2=70.18 (8.09s)
       eps_L=+0.0877 C9^U=-0.900 RK_nu=1.78 RK*_nu=1.78 | B(Ktt)=6.9e-5 B(K*tt)=6.2e-5 B(Phitt)=6.8e-5 B(Bstt)=3.2e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0930,-0.0530,-0.0085] | chi2=12.55 (CC=10.4 NC= 1.4 nu=0.2 tau=0.39 lhc=0.13) dchi2=77.25 (8.28s)
       eps_L=+0.0763 C9^U=-1.000 RK_nu=3.31 RK*_nu=1.48 | B(Ktt)=9.4e-5 B(K*tt)=6.9e-5 B(Phitt)=7.6e-5 B(Bstt)=3.5e-4

  [Lam=5 TeV | CC=Augmented | NC=LCSR_MD] SM chi2=78.85 (CC=14.00, NC=59.80, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0166] | chi2=62.73 (CC= 9.2 NC=49.2 nu=4.4 tau=0.00 lhc=0.01) dchi2=16.12 (4.01s)
       eps_L=+0.0239 C9^U=-0.114 RK_nu=3.15 RK*_nu=3.15 | B(Ktt)=0.4e-5 B(K*tt)=0.3e-5 B(Phitt)=0.3e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0478] | chi2=32.74 (CC=17.2 NC=12.1 nu=3.3 tau=0.09 lhc=0.10) dchi2=46.11 (6.79s)
       eps_L=+0.0688 C9^U=-0.655 RK_nu=1.52 RK*_nu=1.52 | B(Ktt)=3.9e-5 B(K*tt)=3.4e-5 B(Phitt)=3.8e-5 B(Bstt)=1.8e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0825,-0.0401] | chi2=21.05 (CC=13.1 NC= 4.9 nu=2.8 tau=0.23 lhc=0.07) dchi2=57.80 (7.30s)
       eps_L=+0.0578 C9^U=-0.840 RK_nu=2.54 RK*_nu=2.54 | B(Ktt)=6.1e-5 B(K*tt)=5.4e-5 B(Phitt)=6.0e-5 B(Bstt)=2.8e-4
    U_1 + O_ld (2p)           : C=[-0.0474,+0.0124] | chi2=29.36 (CC=17.0 NC=12.1 nu=0.0 tau=0.12 lhc=0.10) dchi2=49.49 (6.72s)
       eps_L=+0.0683 C9^U=-0.650 RK_nu=3.29 RK*_nu=1.15 | B(Ktt)=3.0e-5 B(K*tt)=4.0e-5 B(Phitt)=4.5e-5 B(Bstt)=2.2e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0536,+0.1977] | chi2=30.04 (CC=15.7 NC= 8.6 nu=3.1 tau=0.14 lhc=2.49) dchi2=48.81 (6.67s)
       eps_L=+0.0651 C9^U=-0.734 RK_nu=1.60 RK*_nu=1.60 | B(Ktt)=4.8e-5 B(K*tt)=4.2e-5 B(Phitt)=4.7e-5 B(Bstt)=2.2e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0808,-0.0402,-0.0069] | chi2=19.39 (CC=13.1 NC= 5.4 nu=0.6 tau=0.19 lhc=0.07) dchi2=59.45 (7.17s)
       eps_L=+0.0579 C9^U=-0.829 RK_nu=3.44 RK*_nu=1.79 | B(Ktt)=6.6e-5 B(K*tt)=4.9e-5 B(Phitt)=5.4e-5 B(Bstt)=2.5e-4

  [Lam=5 TeV | CC=Nominal   | NC=DD     ] SM chi2=29.99 (CC=24.95, NC=0.00, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0150] | chi2=19.65 (CC=16.2 NC= 0.0 nu=3.4 tau=0.00 lhc=0.01) dchi2=10.35 (3.22s)
       eps_L=+0.0216 C9^U=-0.103 RK_nu=2.85 RK*_nu=2.85 | B(Ktt)=0.3e-5 B(K*tt)=0.3e-5 B(Phitt)=0.3e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0446] | chi2=13.09 (CC= 9.6 NC= 0.0 nu=3.4 tau=0.07 lhc=0.09) dchi2=16.90 (4.11s)
       eps_L=+0.0641 C9^U=-0.610 RK_nu=1.48 RK*_nu=1.48 | B(Ktt)=3.4e-5 B(K*tt)=3.0e-5 B(Phitt)=3.4e-5 B(Bstt)=1.6e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0363,-0.0427] | chi2=12.15 (CC= 9.5 NC= 0.0 nu=2.5 tau=0.05 lhc=0.08) dchi2=17.84 (3.82s)
       eps_L=+0.0615 C9^U=-0.541 RK_nu=2.16 RK*_nu=2.16 | B(Ktt)=2.8e-5 B(K*tt)=2.4e-5 B(Phitt)=2.7e-5 B(Bstt)=1.2e-4
    U_1 + O_ld (2p)           : C=[-0.0426,+0.0129] | chi2= 9.72 (CC= 9.5 NC= 0.0 nu=0.0 tau=0.08 lhc=0.08) dchi2=20.27 (4.11s)
       eps_L=+0.0613 C9^U=-0.583 RK_nu=3.27 RK*_nu=1.12 | B(Ktt)=2.4e-5 B(K*tt)=3.4e-5 B(Phitt)=3.8e-5 B(Bstt)=1.9e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0449,+0.0096] | chi2=13.08 (CC= 9.6 NC= 0.0 nu=3.4 tau=0.07 lhc=0.10) dchi2=16.91 (3.70s)
       eps_L=+0.0641 C9^U=-0.616 RK_nu=1.48 RK*_nu=1.48 | B(Ktt)=3.5e-5 B(K*tt)=3.1e-5 B(Phitt)=3.4e-5 B(Bstt)=1.6e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0428,-0.0426,+0.0131] | chi2= 9.72 (CC= 9.5 NC= 0.0 nu=0.0 tau=0.08 lhc=0.08) dchi2=20.27 (3.79s)
       eps_L=+0.0613 C9^U=-0.585 RK_nu=3.27 RK*_nu=1.12 | B(Ktt)=2.4e-5 B(K*tt)=3.4e-5 B(Phitt)=3.9e-5 B(Bstt)=1.9e-4

  [Lam=5 TeV | CC=Augmented | NC=DD     ] SM chi2=19.04 (CC=14.00, NC=0.00, nu=5.04)
    Pure O_lq^(3) (1p)        : C=[-0.0128] | chi2=12.46 (CC= 9.8 NC= 0.0 nu=2.7 tau=0.00 lhc=0.01) dchi2= 6.58 (2.57s)
       eps_L=+0.0184 C9^U=-0.087 RK_nu=2.47 RK*_nu=2.47 | B(Ktt)=0.3e-5 B(K*tt)=0.3e-5 B(Phitt)=0.3e-5 B(Bstt)=0.1e-4
    U_1: C23^(1)=C23^(3) (1p) : C=[-0.0229] | chi2=13.17 (CC= 9.0 NC= 0.0 nu=4.2 tau=0.01 lhc=0.02) dchi2= 5.87 (2.42s)
       eps_L=+0.0330 C9^U=-0.314 RK_nu=1.22 RK*_nu=1.22 | B(Ktt)=1.1e-5 B(K*tt)=1.0e-5 B(Phitt)=1.1e-5 B(Bstt)=0.5e-4
    Gen LH: (C23^(1),C23^(3)) : C=[-0.0120,-0.0212] | chi2=11.46 (CC= 8.9 NC= 0.0 nu=2.5 tau=0.00 lhc=0.02) dchi2= 7.59 (2.28s)
       eps_L=+0.0306 C9^U=-0.227 RK_nu=2.16 RK*_nu=2.16 | B(Ktt)=0.7e-5 B(K*tt)=0.6e-5 B(Phitt)=0.7e-5 B(Bstt)=0.3e-4
    U_1 + O_ld (2p)           : C=[-0.0212,+0.0156] | chi2= 8.99 (CC= 8.9 NC= 0.0 nu=0.0 tau=0.01 lhc=0.02) dchi2=10.05 (2.72s)
       eps_L=+0.0306 C9^U=-0.291 RK_nu=3.26 RK*_nu=1.12 | B(Ktt)=0.6e-5 B(K*tt)=1.3e-5 B(Phitt)=1.5e-5 B(Bstt)=0.7e-4
    U_1 + U(2) C33^(3) (2p)   : C=[-0.0234,+0.0128] | chi2=13.16 (CC= 9.0 NC= 0.0 nu=4.1 tau=0.01 lhc=0.03) dchi2= 5.88 (1.94s)
       eps_L=+0.0330 C9^U=-0.321 RK_nu=1.22 RK*_nu=1.22 | B(Ktt)=1.2e-5 B(K*tt)=1.0e-5 B(Phitt)=1.1e-5 B(Bstt)=0.5e-4
    Full 3p (C1,C3,Cld)       : C=[-0.0195,-0.0212,+0.0140] | chi2= 8.99 (CC= 8.9 NC= 0.0 nu=0.0 tau=0.01 lhc=0.02) dchi2=10.05 (2.36s)
       eps_L=+0.0305 C9^U=-0.279 RK_nu=3.27 RK*_nu=1.10 | B(Ktt)=0.6e-5 B(K*tt)=1.2e-5 B(Phitt)=1.4e-5 B(Bstt)=0.6e-4

  Scenario-by-Scenario MD / DD Separation in B(B^0 -> K*0 tau+ tau-) (5 Viable Scenarios, Global-Minimum Solution 1):
    [Lam=2 TeV | Nominal  ] Range=1.99x-3.52x  (U_1=2.11x, Gen LH=3.52x, U_1 + O_ld (2p)=1.99x, U_1 + U(2) C33^(3) (2p)=2.24x, Full 3p (C1,C3,Cld)=2.28x)
    [Lam=2 TeV | Augmented] Range=3.02x-9.01x  (U_1=3.60x, Gen LH=9.01x, U_1 + O_ld (2p)=3.02x, U_1 + U(2) C33^(3) (2p)=4.37x, Full 3p (C1,C3,Cld)=4.26x)
    [Lam=5 TeV | Nominal  ] Range=1.83x-3.09x  (U_1=1.92x, Gen LH=3.09x, U_1 + O_ld (2p)=1.83x, U_1 + U(2) C33^(3) (2p)=2.00x, Full 3p (C1,C3,Cld)=2.02x)
    [Lam=5 TeV | Augmented] Range=3.03x-8.56x  (U_1=3.43x, Gen LH=8.56x, U_1 + O_ld (2p)=3.03x, U_1 + U(2) C33^(3) (2p)=4.08x, Full 3p (C1,C3,Cld)=4.04x)

  Near-Degenerate Overcompensation Branch (2609.40072 Sol. 2: C_L^{nu_tau} sign flip) in DD:
    [Lam=2 TeV | Nominal  ] Gen LH Sol2: C=[-0.0800,-0.0422] chi2=12.34 B(K*tt)=5.4e-5 (MD/DD=1.56x) | Full3p Sol2: C=[-0.0713,-0.0424,-0.0156] chi2= 9.77 B(K*tt)=3.9e-5 (MD/DD=1.95x)
    [Lam=2 TeV | Augmented] Gen LH Sol2: C=[-0.0568,-0.0211] chi2=11.50 B(K*tt)=2.4e-5 (MD/DD=2.34x) | Full3p Sol2: C=[-0.0488,-0.0212,-0.0146] chi2= 9.00 B(K*tt)=1.5e-5 (MD/DD=3.31x)
    [Lam=5 TeV | Nominal  ] Gen LH Sol2: C=[-0.0818,-0.0421] chi2=12.35 B(K*tt)=5.5e-5 (MD/DD=1.37x) | Full3p Sol2: C=[-0.0729,-0.0424,-0.0156] chi2= 9.78 B(K*tt)=4.0e-5 (MD/DD=1.72x)
    [Lam=5 TeV | Augmented] Gen LH Sol2: C=[-0.0580,-0.0211] chi2=11.50 B(K*tt)=2.5e-5 (MD/DD=2.21x) | Full3p Sol2: C=[-0.0499,-0.0212,-0.0147] chi2= 9.00 B(K*tt)=1.6e-5 (MD/DD=3.11x)

==========================================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY. Total runtime: 106.74s
==========================================================================================
```

## Sources

Every source listed below was opened and verified directly during this investigation:

### Official Data Repositories & Earlier Submissions
- **HFLAV Collaboration (ICHEP 2026 Preliminary $R(D)$–$R(D^*)$–$P_\tau(D^*)$ Inputs & CoCo Logfiles):** 13 JSON inputs (`babar_input.json`, `babar_b_input.json`, `belle_a/b/b_tau/c_input.json`, `lhcb_a/b/c_input.json`, `belleII_had/sl/had_tau/had_tau_RDstOnly_input.json`) and 4 official CoCo logfiles (`logfile_ichep2026_{2D,3D}_RDRDst{_wBaBar_b}.txt`), https://hflav-eos.web.cern.ch/hflav-eos/semi/ichep26/html/RDsDsstar/RDRDs.html
- **CMS Collaboration (HEPData Record for `arXiv:2411.11820`):** Table 2 ($P$-basis angular observables) and Tables 10–12 ($8\times 8$ statistical correlation matrices in $q^2\in[1.1,2.0], [2.0,4.3], [4.3,6.0]\text{ GeV}^2$), DOI: `10.17182/hepdata.154898`, https://www.hepdata.net/record/ins2849689
- **Physics Commons Earlier Submissions (PC-1033):** GitHub Issue `#8088` (accepted 2026-12-26), https://github.com/OpenRSI-Foundation/physics-commons/issues/8088; GitHub Issue `#12693` (review feedback), https://github.com/OpenRSI-Foundation/physics-commons/issues/12693

### Problem-Statement Sources & 2026 Reviews / Statistical Audits
- **BaBar Collaboration (J. P. Lees et al.):** *Evidence for an excess of $\bar B \to D^{(*)} \tau^- \bar\nu_\tau$ decays*, Phys. Rev. Lett. 109, 101802 (2012), DOI: `10.1103/PhysRevLett.109.101802`, https://arxiv.org/abs/1205.5442
- **M. Narain, L. Reina, A. Tricoli et al.:** *The Future of US Particle Physics — The Snowmass 2021 Energy Frontier Report* (2022), https://arxiv.org/abs/2211.11084
- **LHCb Collaboration (R. Aaij et al.):** *Test of lepton universality in $b \to s \ell^+ \ell^-$ decays*, Phys. Rev. Lett. 131, 051803 (2023), DOI: `10.1103/PhysRevLett.131.051803`, https://arxiv.org/abs/2212.09152
- **LHCb Collaboration (R. Aaij et al.):** *Measurement of lepton universality parameters in $B^+ \to K^+ \ell^+ \ell^-$ and $B^0 \to K^{*0} \ell^+ \ell^-$ decays*, Phys. Rev. D 108, 032002 (2023), https://arxiv.org/abs/2212.09153
- **Belle II Collaboration (M. Abumusabh et al.):** *Test of lepton flavor universality with $\bar B \to D^{(*)} \tau^- \bar\nu_\tau$ and $\bar B \to D^{(*)} \ell^- \bar\nu_\ell$ decays at Belle II* (2026), https://arxiv.org/abs/2609.21947
- **M. Prim, D. J. Robinson:** *Discovering new physics with semitauonic $b$-hadron decays* (Annual Review preprint, 2026), https://arxiv.org/abs/2611.15869
- **R. Serao, A. Capolupo, G. Pisacane:** *Separating Standard Model tension from measurement consistency in $R(D)$ and $R(D^*)$* (2026), https://arxiv.org/abs/2612.02076

### Neutral-Current Experimental Measurements ($b \to s \ell^+ \ell^-$, $b \to s \nu\bar\nu$, $b \to s \tau^+ \tau^-$)
- **LHCb Collaboration:** *Differential branching fractions and isospin asymmetries of $B \to K^{(*)} \mu^+ \mu^-$ decays* (2014), https://arxiv.org/abs/1403.8044
- **Belle Collaboration (S. Wehle et al.):** *Lepton-flavor-dependent angular analysis of $B \to K^* \ell^+ \ell^-$* (2016), https://arxiv.org/abs/1612.05014
- **Belle Collaboration (J. Grygier et al.):** *Search for $B \to h \nu \bar\nu$ decays with semileptonic tagging at Belle*, Phys. Rev. D 96, 091101 (2017), DOI: `10.1103/PhysRevD.96.091101`, https://arxiv.org/abs/1702.03224
- **LHCb Collaboration (R. Aaij et al.):** *Search for the decays $B_s^0 \to \tau^+ \tau^-$ and $B^0 \to \tau^+ \tau^-$*, Phys. Rev. Lett. 118, 251802 (2017), DOI: `10.1103/PhysRevLett.118.251802`, https://arxiv.org/abs/1703.02508
- **Belle Collaboration (S. Wehle et al.):** *Test of lepton-flavor universality in $B \to K^* \ell^+ \ell^-$ decays at Belle* (2019), https://arxiv.org/abs/1904.02440
- **Belle Collaboration (S. Choudhury et al.):** *Test of lepton flavor universality and search for lepton flavor violation in $B \to K \ell\ell$ decays* (2019), https://arxiv.org/abs/1908.01848
- **LHCb Collaboration:** *Test of lepton universality with $\Lambda_b^0 \to p K^- \ell^+ \ell^-$ decays* (2019), https://arxiv.org/abs/1912.08139
- **LHCb Collaboration:** *Measurement of $CP$-averaged observables in the $B^0 \to K^{*0} \mu^+ \mu^-$ decay* (2020), https://arxiv.org/abs/2003.04831
- **LHCb Collaboration:** *Strong constraints on the $b \to s \gamma$ photon polarisation from $B^0 \to K^{*0} e^+ e^-$ decays* (2020), https://arxiv.org/abs/2010.06011
- **LHCb Collaboration:** *Branching fraction measurements of the rare $B_s^0 \to \phi \mu^+ \mu^-$ and $B_s^0 \to f_2'(1525) \mu^+ \mu^-$ decays* (2021), https://arxiv.org/abs/2105.14007
- **LHCb Collaboration:** *Measurement of the $B_s^0 \to \mu^+ \mu^-$ decay properties and search for the $B^0 \to \mu^+ \mu^-$ and $B_s^0 \to \mu^+ \mu^- \gamma$ decays* (2021), https://arxiv.org/abs/2108.09283
- **LHCb Collaboration:** *Tests of lepton universality using $B^0 \to K_S^0 \ell^+ \ell^-$ and $B^+ \to K^{*+} \ell^+ \ell^-$ decays* (2021), https://arxiv.org/abs/2110.09501
- **CMS Collaboration (A. Tumasyan et al.):** *Measurement of the $B_s^0 \to \mu^+ \mu^-$ decay properties and search for the $B^0 \to \mu^+ \mu^-$ decay in proton-proton collisions at $\sqrt{s} = 13\text{ TeV}$* (2022), https://arxiv.org/abs/2212.10311
- **Belle II Collaboration (I. Adachi et al.):** *Evidence for $B^+ \to K^+ \nu \bar\nu$ decays* (2023), https://arxiv.org/abs/2311.14647
- **CMS Collaboration (A. Hayrapetyan et al.):** *Test of lepton flavor universality in $B^\pm \to K^\pm \mu^+ \mu^-$ and $B^\pm \to K^\pm e^+ e^-$ decays in proton-proton collisions at $\sqrt{s} = 13\text{ TeV}$* (2024), https://arxiv.org/abs/2401.07090
- **LHCb Collaboration (R. Aaij et al.):** *Test of lepton flavour universality with $B_s^0 \to \phi \ell^+ \ell^-$ decays*, Phys. Rev. Lett. 134, 121803 (2025), DOI: `10.1103/PhysRevLett.134.121803`, https://arxiv.org/abs/2410.13748
- **CMS Collaboration (A. Hayrapetyan et al.):** *Angular analysis of the $B^0 \to K^*(892)^0 \mu^+ \mu^-$ decay in proton-proton collisions at $\sqrt{s} = 13\text{ TeV}$*, Phys. Lett. B 864, 139406 (2025), https://arxiv.org/abs/2411.11820
- **LHCb Collaboration:** *Test of lepton flavour universality with $B^+ \to K^+ \pi^+ \pi^- \ell^+ \ell^-$ decays* (2024), https://arxiv.org/abs/2412.11645
- **LHCb Collaboration:** *Angular analysis of $B^0 \to K^{*0} e^+ e^-$ decays* (2025), https://arxiv.org/abs/2502.10291
- **LHCb Collaboration (R. Aaij et al.):** *Measurement of the branching fraction ratio $R_K$ at large dilepton invariant mass*, JHEP 07 (2025) 198, DOI: `10.1007/JHEP07(2025)198`, https://arxiv.org/abs/2505.03483
- **LHCb Collaboration (R. Aaij et al.):** *Searches for $B^0 \to K^+ \pi^- \tau^+ \tau^-$ and $B_s^0 \to K^+ K^- \tau^+ \tau^-$ decays*, DOI: `10.1103/y968-44v8` (2025), https://arxiv.org/abs/2510.13716
- **LHCb Collaboration (R. Aaij et al.):** *Comprehensive analysis of the $B^0 \to K^{*0} \mu^+ \mu^-$ decay*, DOI: `10.1103/24g9-yn9d` (2025), https://arxiv.org/abs/2512.18053
- **Belle and Belle II Collaborations:** *Search for the decay $B^+ \to K^+ \tau^+ \tau^-$ using data from the Belle and Belle II experiments*, DOI: `10.1103/12f4-z51q` (2026), https://arxiv.org/abs/2603.24437
- **LHCb Collaboration (R. Aaij et al.):** *Test of lepton flavour universality with $B^0 \to K^{*0} \ell^+ \ell^-$ decays at large dilepton invariant mass*, DOI: `10.1103/vzv9-hcks` (2026), https://arxiv.org/abs/2604.08631

### Charged-Current Additional Experimental Measurements
- **LHCb Collaboration (R. Aaij et al.):** *Measurement of the ratio of branching fractions $\mathcal{B}(B_c^+ \to J/\psi \tau^+ \nu_\tau) / \mathcal{B}(B_c^+ \to J/\psi \mu^+ \nu_\mu)$*, Phys. Rev. Lett. 120, 121801 (2018), DOI: `10.1103/PhysRevLett.120.121801`, https://arxiv.org/abs/1711.05623
- **Belle Collaboration (A. Abdesselam et al.):** *Measurement of the $D^{*-}$ polarization in the decay $B^0 \to D^{*-} \tau^+ \nu_\tau$* (2019), https://arxiv.org/abs/1903.03102
- **LHCb Collaboration:** *Observation of the decay $\Lambda_b^0 \to \Lambda_c^+ \tau^- \bar\nu_\tau$* (2022), https://arxiv.org/abs/2201.03497
- **LHCb Collaboration:** *Measurement of the $D^*$ longitudinal polarization in $B^0 \to D^{*-} \tau^+ \nu_\tau$ decays* (2023/2024, PRD 110), https://arxiv.org/abs/2311.05224
- **Belle II Collaboration (I. Adachi et al.):** *First measurement of $R(X_{\tau/\ell})$ as an inclusive test of the $b \to c \tau \nu$ anomaly* (2023), https://arxiv.org/abs/2311.07248
- **LHCb Collaboration:** *Evidence for $B^- \to D^{**0} \tau^- \bar\nu_\tau$ decays* (2025), https://arxiv.org/abs/2501.14943
- **CMS Collaboration (V. Chekhovsky et al.):** *Measurement of the ratio of the $B_c^+ \to J/\psi \tau^+ \nu_\tau$ and $B_c^+ \to J/\psi \mu^+ \nu_\mu$ branching fractions using three-prong $\tau$ lepton decays* (2025), https://arxiv.org/abs/2510.21559
- **LHCb Collaboration:** *Measurement of the ratio of branching fractions $\mathcal{B}(B_c^+ \to J/\psi \tau^+ \nu_\tau) / \mathcal{B}(B_c^+ \to J/\psi \mu^+ \nu_\mu)$* (2026), https://arxiv.org/abs/2606.10018

### Theory: Form Factors, QED Radiative Corrections, WET, and SMEFT Global Fits
- **M. Bordone, G. Isidori, A. Pattori:** *On the Standard Model predictions for $R_K$ and $R_{K^*}$*, Eur. Phys. J. C 76, 440 (2016), DOI: `10.1140/epjc/s10052-016-4274-7`, https://arxiv.org/abs/1605.07633
- **S. de Boer, T. Kitahara, I. Nišandžić:** *Soft-photon corrections to $\bar B \to D \tau^- \bar\nu_\tau$ relative to $\bar B \to D \mu^- \bar\nu_\mu$*, Phys. Rev. Lett. 120, 261804 (2018), DOI: `10.1103/PhysRevLett.120.261804`, https://arxiv.org/abs/1803.05881
- **A. Greljo, J. Martin Camalich, J. D. Ruiz-Álvarez:** *The Mono-Tau Menace: From $B$ Decays to High-$p_T$ Tails*, Phys. Rev. Lett. 122, 131803 (2019), DOI: `10.1103/PhysRevLett.122.131803`, https://arxiv.org/abs/1811.07920
- **M. Blanke, A. Crivellin, S. de Boer, T. Kitahara, M. Moscati, U. Nierste, I. Nišandžić:** *Impact of polarization observables and $B_c \to \tau \nu$ on new physics explanations of the $b \to c \tau \nu$ anomaly* (2018), https://arxiv.org/abs/1811.09603; **M. Blanke, A. Crivellin, T. Kitahara, M. Moscati, U. Nierste, I. Nišandžić:** *Addendum* (2019), https://arxiv.org/abs/1905.08253
- **F. U. Bernlochner, Z. Ligeti, M. Papucci et al.:** *Constrained second-order power corrections in HQET: $R(D^{(*)})$, $|V_{cb}|$, and new physics*, Phys. Rev. D 106, 096015 (2022), DOI: `10.1103/PhysRevD.106.096015`, https://arxiv.org/abs/2206.11281
- **J. Harrison, C. T. H. Davies (HPQCD Collaboration):** *$B \to D^*$ vector, axial-vector and tensor form factors for the full $q^2$ range from lattice QCD* (2023), https://arxiv.org/abs/2304.03137
- **S. Iguro, T. Kitahara, R. Watanabe:** *Global fit to $b \to c \tau \nu$ anomalies as of Spring 2024* (2024), https://arxiv.org/abs/2405.06062
- **Y. Aoki et al. (FLAG Collaboration):** *FLAG Review 2024*, DOI: `10.1103/nfzp-p5dn` (2024), https://arxiv.org/abs/2411.04268
- **J. Harrison (HPQCD Collaboration):** *Improved Lattice QCD $B_c \to J/\psi$ Vector, Axial-Vector, and Tensor Form Factors* (2025), https://arxiv.org/abs/2503.15090
- **M. Bordone, N. Gubernari, M. Jung et al.:** *Challenging $\bar B_{(s)} \to D_{(s)}^{(*)}$ form factors with the Heavy Quark Expansion* (2025), https://arxiv.org/abs/2507.03569
- **T. Hurth, F. Mahmoudi, Y. Monceaux, S. Neshatpour:** *Data-driven analyses and model-independent fits for present $b \to s \ell \ell$ results* (2025), https://arxiv.org/abs/2508.09986
- **F. Cima, M. Papucci:** *Radiative semileptonic decays of beautiful hadrons* (2025), https://arxiv.org/abs/2512.05186
- **M. Ciuchini, M. Fedele, A. Paul, J. Scholze, L. Silvestrini, S. Simula, M. Valli, L. Vittorio:** *A dispersive look at rare $B$-meson semileptonic decays* (2026), https://arxiv.org/abs/2607.03531
- **G. Baltà, A. Crivellin, J. Matias, M. Novoa-Brunet:** *New Physics in $b \to s \tau^+ \tau^-$ processes and correlations with $R(D^{(*)})$ and $B \to K^{(*)} \nu\bar\nu$* (2026), https://arxiv.org/abs/2609.40072

## Comparison with known results

The table below details how our analysis extends the closest 2025–2026 published works and earlier accepted Physics Commons submission **Issue `#8088`**:

| Reference | Prior Result / Scope | Quantitative Advance Achieved Here |
|---|---|---|
| **LHCb Collaboration** (`arXiv:2502.10291`, Sec. 8) | Fitted their $[1.1,6.0]\text{ GeV}^2$ $K^{*0}e^+e^-$ angular observables jointly with 5 low-$q^2$ bins of `2003.04831` $K^{*0}\mu^+\mu^-$ (local FFs + $z$-expanded nonlocal nuisances), floating $(C_9^e, C_9^\mu)$ with $C_{10}^{e,\mu}$ and right-handed WCs fixed to SM; found $\Delta C_9^e \sim -1$ at $>2\sigma$ and $\Delta C_9$ from $Q_i$ consistent with zero within $1\sigma$. | Floats $(C_9^\mu, C_{10}^\mu, C_9^e, C_{10}^e)$ (4WC) and right-handed $C_{9,10}^{\prime\mu,e}$ (8WC) simultaneously; combines `2502.10291` with 20 LFU ratios across 7 modes, `2010.06011` ($4\times 4$ corr, $A_T^{\mathrm{Im}}=0$), CMS `2411.11820` (HEPData corr), $B\to K\mu\mu$, $B_s\to\phi\mu\mu$, and $B_s\to\mu\mu$; extracts 2D $(C_9^e, C_{10}^e)$ purely from 15 electron observables ($4.22\sigma$ pull with fixed correlated $15\times 15$ BGL MC covariance); and quantifies via A$\to$B$\to$C ablation how `2502.10291` excludes the mirror branch ($>4.2\sigma$ `MD`, $>3.4\sigma$ `DD` LCSR), collapses 95% widths by 52%–58% (`MD` SM branch) and 81%–92% (`DD` LCSR ring), and resolves the surviving multi-island structure (`SM`, `Apex-`, `Apex+`, `Mirror`) in `LQCD-only DD`. |
| **Physics Commons Issue `#8088`** (accepted Dec 2026) | (1) Replaced HFLAV per-source CC correlations with uniform scalar $f_{\mathrm{corr}}=0.05$ ($R(D)=0.3550(241)$, $R(D^*)=0.2819(107)$, $Z_{3\mathrm{D}}=3.24\sigma$), showing a Peelle's-Pertinent-Puzzle drop ($3.65\sigma\to 1.39\sigma$). (2) Omitted `2502.10291`, `2010.06011`, `2411.11820`, `2412.11645`, and `1612.05014`, leaving the $(C_9^e, C_{10}^e)$ degeneracy open (`#8088` Open Item iv). (3) Used a 6-parameter constant-$q^2$ `DD` proxy. (4) Performed only a tree-level analytic $\mathcal{O}_{\ell q}^{(3)}$ check. | (1) Reproduces all 4 CERN HFLAV ICHEP 2026 averages to $>7$ digits ($R(D)=0.3590(240)$, $R(D^*)=0.2798(107)$, $Z_{3\mathrm{D}}=3.406\sigma$ Nom / $1.633\sigma$ Aug), identifies the `dsscomp`/`DssComp` case-split, and shows zeroing actual HFLAV cross-expt correlations shifts $Z_{2\mathrm{D}}$ by only $+0.07\sigma/+0.10\sigma$. (2) Incorporates all 5 missing datasets with published correlations, quantifies A$\to$B$\to$C width shrinkage and mirror-branch exclusion in both `MD` and consistent 16-param $h_\lambda(q^2), h_K(q^2)$ `DD` ($q^2\le 8.12\text{ GeV}^2$), plus 34-obs pure-LFU and 96-obs 8WC LFU tests. (3) Performs full simultaneous 1-loop RG SMEFT global likelihood fits across 6 scenarios $\times$ 2 CC $\times$ 2 NC $\times$ 2 scales. |
| **Ciuchini et al.** (`arXiv:2607.03531`, Jul 2026) | Benchmark Dispersive Matrix BGL + 18-param $h_\lambda(q^2), h_K(q^2)$ `MD`/`DD` global fit (including CMS `2411.11820`, Belle `1612.05014`, LHCb `2512.18053`, and an 8WC fit in App. D), but omitted `2502.10291`, `2010.06011`, `2412.11645`, `2604.08631`, `2505.03483`, `2410.13748`, `2401.07090`, and `1912.08139`. | Reproduces `2607.03531` Table 1 ($\mathcal{B}(B^+\to K^+\nu\bar\nu)=3.938\times 10^{-6}$ vs. $3.95(14)\times 10^{-6}$) and consistent 16-param `DD` ($h_-^{(0)}=0$) $C_{10}^\mu$ posteriors ($+0.463$ LCSR), adds all 8 omitted experimental datasets to quantify `MD` and consistent `DD` degeneracy breaking (including the multi-island structure in `LQCD-only DD`), and links the fitted $C_9^U$ and $C_9^{\prime U}$ constraints to CC and $b\to s\tau^+\tau^-$ in 1-loop RG SMEFT. |
| **Hurth, Mahmoudi, Monceaux, Neshatpour** (`arXiv:2508.09986`, Nov 2025) | Included `2502.10291` and CMS `2411.11820` in $b\to s\ell^+\ell^-$ global fits, restricted to LFU-universal NP ($\delta C_i^\mu = \delta C_i^e$); no 4WC/8WC LFUV fit or degeneracy-breaking ablation. | Performs 4WC (`MD` and consistent 16-param `DD`) and 8WC LFUV fits with controlled A$\to$B$\to$C ablation, adds 2026 high-$q^2$ $R_{K^{*0}}$ (`2604.08631`), and extracts 2D $(C_9^e, C_{10}^e)$ purely from electrons ($4.22\sigma$). |
| **Serao, Capolupo, & Pisacane** (`arXiv:2612.02076`, Dec 2026) | Audited HFLAV ICHEP 2026 Nominal ($3.730\sigma$) vs. Augmented ($1.997\sigma$) in the 2D $(R(D), R(D^*))$ plane, isolating 2D $Q_{\mathrm{BaBar}}=18.00/2$, systematic-only PSD BaBar tag bounds locally in 2D, and 2D $I_\tau$ projected onto a 1D scale factor $\kappa$. | Reproduces all 2D averages and all four 2D $I_\tau$ intervals to 4 decimals; uncovers the HFLAV `dsscomp`/`DssComp` case-split; extends orthogonal splitting ($Q_{\mathrm{BaBar}}=17.7599/2$, $3.81\sigma$), systematic-only PSD BaBar bounds ($Q_{\mathrm{tot}}\in[25.449, 58.990]$, $Z_{2\mathrm{D}}\in[0.670\sigma, 2.662\sigma]$), and $I_\tau$ to full 3D $(R(D), R(D^*), P_\tau(D^*))$ projected onto multi-operator WET ($C_{V_L}, C_{S_R}, C_T, S_1$). |
| **Prim & Robinson** (`arXiv:2611.15869`, Nov 2026) | Annual Review quoting HFLAV Release 2026.2 Nominal ($3.4\sigma$) and Belle II `2609.21947`, without 3D Augmented dispersion audit, 7$\times$5 FF$\times$dataset matrix, or dual-sector SMEFT likelihood. | Bridges Nominal ($3.41\sigma$) and Augmented ($1.63\sigma$) across 7 FF sets $\times$ 5 datasets ($1.03\sigma$–$4.60\sigma$), updates $R(J/\psi)=0.5475(1124)$ ($+2.56\sigma$), $F_L(D^*)=0.4784(537)$, $R(D^{**0}_{1,2})=0.1300(374)$, and the 7-FF $R(\Lambda_c)$ sum-rule matrix, and integrates into the global SMEFT fit. |
| **Baltà, Crivellin, Matias, Novoa-Brunet** (`arXiv:2609.40072`, Sep 2026) | Derived the 1-loop RG SMEFT matching linking $R(D^{(*)})$, $C_9^U$, $b\to s\nu\bar\nu$, and $b\to s\tau^+\tau^-$, evaluating fixed benchmark points (e.g. Scenario 1 at $\Lambda=5\text{ TeV}$). | Reproduces Scenario 1 identically ($\epsilon_L=+0.0641, C_9^U=-0.610, R_K^\nu=1.476, \mathcal{B}(K\tau\tau)=3.41\times 10^{-5}$) and performs the simultaneous 6-scenario $\times$ 2-CC $\times$ 2-NC $\times$ 2-scale profiled likelihood fit, revealing the pure-$U_1$ Augmented-CC conflict ($\chi^2_{\mathrm{CC}}=17.2 > 14.0$), quantifying the matched-$\Lambda$ `MD`/`DD` separation in $\mathcal{B}(B^0\to K^{*0}\tau^+\tau^-)$ ($1.83\text{–}3.09\times$ Nom at $5\text{ TeV}$, $1.99\text{–}3.52\times$ Nom at $2\text{ TeV}$, $3.02\text{–}9.01\times$ Aug), and documenting the near-degenerate `DD` Solution 2 ($C_L^{\nu_\tau}$ sign-flip) caveat in `Gen LH`/`Full 3p`. |
