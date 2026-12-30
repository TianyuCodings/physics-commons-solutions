# PC-1775: Comoving number density and radio-loud fraction of quasars beyond redshift 7

# Comoving Number Density, Radio-Loud Fraction, and 21-cm Forest Background Counts of Quasars Beyond Redshift 7 (`PC-001775`)

## Result

We establish observationally anchored bounds on the radio-loud fraction $f_{\rm RL}(z, M_{1450})$, comoving radio-loud luminosity function $\Phi_{\rm RL}(M_{1450}, z)$, and 21-cm forest background counts $N(>S_{\rm lim}, z > z_{\rm abs})$ at $\nu_{\rm obs} = 1420.4\,\mathrm{MHz}/(1+z_{\rm abs})$ across $7 < z < 12$, using the complete December 2026 census of **22 optically/NIR-selected Type-1 quasars at $z \ge 7.00$** (9 ground-based pre-Euclid + 12 Euclid Wide Survey quasars at $7.00 \le z \le 7.77$ + 1 Euclid quasar at $z_{\rm sys} = 8.129$), deep JWST faint-AGN/LRD radio stacks, and explicit physical radio spectral models. All numerical quantities are reproduced verbatim by `verify.py` (`8.60 s` runtime, zero warnings under `-W error`, Gauss–Legendre quadrature relative error $8.24\times 10^{-7}$).

1. **Censoring-Corrected Radio-Loud Fraction $f_{\rm RL}(R > 10)$ at $z \ge 7.00$ (with $R \equiv f_\nu(5\,\mathrm{GHz})/f_\nu(4400\,\text{\AA})$ in the rest frame):**
   - Among the **19 radio-covered** optically/NIR-selected Type-1 quasars ($7.00 \le z \le 7.77$; 3 additional Euclid quasars are radio-unmeasured and strictly excluded from the denominator), there are **0 radio detections**.
   - **Severe censoring trap:** Naive $0/19$ binomial counting ($<14.6\%$ at 95% CL) is invalid because at $\alpha_r = -0.75, \alpha_{\rm opt} = -0.50$, **16 of 19** upper limits sit at $R_{\rm lim} = 16.19\text{--}363.03 > 10$. Only **$N_{\rm def} = 3$** sources strictly prove $R < 10$ without assuming a radio-loudness distribution (ULAS J1120+0641, $R < 0.99$; ULAS J1342+0928, $R < 5.19$; HSC J1330+4234, $R < 9.63$; dropping to $N_{\rm def} = 2$ at $\alpha_r = -0.50, -0.29$ and rising to $N_{\rm def} = 4$ at $\alpha_r = 0.00$). In the intermediate Euclid/SHELLQs bin ($-25.5 < M_{1450} \le -23.5$, $N=12$), **$N_{\rm def} = 0$** for all $\alpha_r \le -0.29$.
   - **Distribution-free bounds ($R_{\rm lim} \le 10$ strictly classified, $\alpha_r = -0.75$):** For $7.0 \le z < 8.0$, $f_{\rm RL} < \mathbf{63.2\%}$ (95% Clopper–Pearson; $<53.6\%$ at 90% CL; $<44.4\%$ 95% Jeffreys credible); across $\alpha_r \in [-0.75, 0.00]$, the 95% Clopper–Pearson bound spans **$52.7\%\text{--}77.6\%$**.
   - **Right-censored survival-weighted bounds** ($\mathcal{L}(f_{\rm RL}) = \prod_{i=1}^{19}[1 - f_{\rm RL}\,S_{\rm RL}(R_{{\rm lim},i})]$, $\alpha_r = -0.75$, conservative because Euclid 2026 prioritized LoTSS-associated candidates):
     - Empirical high-$z$ RLQ distribution **R2** ($\log_{10} R \sim \mathcal{N}(1.75, 0.45^2)$ truncated to $R>10$, calibrated to $z\sim 5\text{--}6.8$ optically selected RLQs): $N_{\rm eff} = 13.38$, **$f_{\rm RL} < 20.5\%$** (95% frequentist; $<16.1\%$ at 90% CL; $<13.4\%$ 95% Jeffreys; spanning **$20.5\%\text{--}24.8\%$** across $\alpha_r \in [-0.75, 0.00]$ and **$18.2\%\text{--}22.9\%$** under $\pm 30\%$ survey-depth shifts).
     - Niu et al. (`2407.18136`) strong-RLQ Gaussian **R1** ($\log_{10} R \sim \mathcal{N}(2.67, 0.55^2)$): $N_{\rm eff} = 18.20$, **$f_{\rm RL} < 15.2\%$** (95% frequentist; $<11.9\%$ at 90% CL; $<9.9\%$ 95% Jeffreys; spanning **$15.2\%\text{--}15.8\%$** across $\alpha_r \in [-0.75, 0.00]$).
     - Conservative weak-RLQ Pareto **R3** ($S_{\rm RL}(R)=10/R$): $N_{\rm eff} = 7.68$, **$f_{\rm RL} < 34.5\%$** (95% frequentist; $<22.6\%$ 95% Jeffreys).
   - **Continuity with $z\sim 5\text{--}6.7$:** Zero detections in $N=19$ are fully compatible with non-evolving $f_{\rm RL} = 3.8\%\text{--}6.1\%$ ($P(0\text{ det}\mid\mathrm{R2}) = 0.597$ at $3.8\%$ [Keller+24], $0.433$ at $6.1\%$ [Gloudemans+26]) as well as Jiang+07 decline ($f=0.77\%, P=0.902$).
   - **JWST faint BL-AGN / LRDs ($-22 \le M_{1450} \le -17$):** Individual non-detections ($0/679$ COSMOS+GOODS-S in Gloudemans+25; $\sim 180$ at $6.5<z<8.5$) bound $f(S_{1.3\,\mathrm{GHz}}>17.5\,\mu\mathrm{Jy}) < 0.44\%$ (all $z$) and $<1.65\%$ ($z>6.5$, 95% CL; $R_{\rm lim}=343.9$ at $z=7.5, M_{1450}=-20, \alpha_r=-0.75$), while Mazzolari+24's unweighted mean 3 GHz stack ($3\sigma < 0.45\,\mu\mathrm{Jy}$) gives a Markov bound $f_{\rm RL} < 16.4\%$ (R2) and $<1.59\%$ (R1).

2. **Binned Comoving Radio-Loud Luminosity Function $\Phi_{\rm RL}(M_{1450}, z)$ across $7 < z < 12$:**
   - Anchored to Matsuoka+23's $z=7$ double power-law QLF ($k = -0.78$, bracketed by $k \in [-1.10, -0.70]$ consistent with Euclid 2026a/b empirical lower bounds $\Phi_{\rm opt} \ge 0.330, 0.174, 0.0377\,\mathrm{Gpc^{-3}\,mag^{-1}}$ in $z \in [7,7.5], [7.5,8], [8,8.5]$ and VHS $20{,}000\,\mathrm{deg}^2$ $z>8$ bright null limits $\rho_{\rm opt}(M<-26) < 0.0110\,\mathrm{Gpc^{-3}}$ at $8<z<10$):
     - **$7.0 \le z < 7.5$:** $\Phi_{\rm RL} = 9.83\times 10^{-3}$ (fiducial $6.1\%$; 95% R2 upper $<3.44\times 10^{-2}$, DF $<1.06\times 10^{-1}$) for bright $[-27.5,-25.5]$; $5.79\times 10^{-2}$ ($<2.03\times 10^{-1}$ R2, $<6.23\times 10^{-1}$ DF) for intermediate $[-25.5,-23.5]\,\mathrm{Gpc^{-3}\,mag^{-1}}$.
     - **$8.0 \le z < 9.0$:** $\Phi_{\rm RL} = 1.15\times 10^{-3}$ ($<4.97\times 10^{-3}$ R2, $<2.42\times 10^{-2}$ optical-ceiling) for $[-27.5,-25.5]$; $6.76\times 10^{-3}$ ($<2.92\times 10^{-2}$ R2) for $[-25.5,-23.5]\,\mathrm{Gpc^{-3}\,mag^{-1}}$.
     - **$10.0 \le z < 12.0$:** $\Phi_{\rm RL} = 1.84\times 10^{-5}$ ($<1.19\times 10^{-4}$ R2) for $[-27.5,-25.5]$; $1.09\times 10^{-4}$ ($<6.98\times 10^{-4}$ R2) for $[-25.5,-23.5]\,\mathrm{Gpc^{-3}\,mag^{-1}}$.

3. **Observationally Bounded 21-cm Forest Counts $N(>S_{\rm lim}, z > z_{\rm abs})$ & Direct Sharpening of `2407.18136`:**
   - **All-sky ($41{,}253\,\mathrm{deg}^2$) Type-1 counts at $S_{\rm lim} = 3\,\mathrm{mJy}$** (SKA-LOW 100 h, 5 kHz, $\tau=0.1$ threshold at $z=9$ is $3.120\,\mathrm{mJy}$):
     - **$z_{\rm abs} = 7$ ($\nu_{\rm obs}=177.6\,\mathrm{MHz}$):** Fiducial (50% steep + 50% GPS, $f_{\rm RL}=6.1\%$, R2) $= \mathbf{4.07}$ all-sky ($\mathbf{1.02}$ in SKA-LOW $10{,}313\,\mathrm{deg}^2$); full observational envelope **$[0.72, 24.99]$** all-sky (R2 95% upper; up to $107.8$ under R1 95% upper).
     - **$z_{\rm abs} = 8$ ($157.8\,\mathrm{MHz}$):** Fiducial $= \mathbf{0.493}$ all-sky ($\mathbf{0.123}$ SKA-LOW); envelope **$[0.059, 3.69]$** all-sky (R2 95% upper; up to $17.6$ under R1).
     - **$z_{\rm abs} = 9$ ($142.0\,\mathrm{MHz}$):** Fiducial $= \mathbf{0.061}$ all-sky ($\mathbf{0.015}$ SKA-LOW); envelope **$[0.004, 0.557]$** all-sky (R2 95% upper; up to $2.93$ all-sky / **$0.731$ SKA-LOW** even under R1 95% upper).
     - **$z_{\rm abs} = 10$ ($129.1\,\mathrm{MHz}$):** Fiducial $= \mathbf{0.008}$ all-sky; envelope **$[<0.001, 0.086]$** all-sky (up to $0.491$ under R1).
   - **Direct spectral-index-independent 144 MHz empirical ceiling:** Because LoTSS-DR3 ($144\,\mathrm{MHz}$) directly overlaps $\nu_{\rm obs}(21\,\mathrm{cm}) = 178\text{--}142\,\mathrm{MHz}$ for $z_{\rm abs}=7\text{--}9$, the $0/11$ LoTSS detections ($0/10$ Northern Euclid + HSC J1330+4234) above $0.50\,\mathrm{mJy}$ bound $f(S_{144}>0.50\,\mathrm{mJy}\mid M_{1450}\le -23.5, 7\le z\le 8) < 23.8\%$ (95% Clopper–Pearson; $<15.7\%$ Jeffreys), implying **$N_{\rm SKA}(S_{144}>0.50\,\mathrm{mJy}, M_{1450}\le -23.5, 7\le z\le 8) < 30.8$** ($<20.2$ Jeffreys) — **more than $10\text{--}20\times$ below Niu et al.'s $310\text{--}620$ prediction even at a $6\times$ fainter flux threshold**.
   - **4-factor quantitative audit of Niu et al. (`2407.18136`):** Reproducing `2407.18136`'s Sheth–Tormen halo-QLF model shows that **$86.5\%$** of its predicted $z>9$ ($>3\,\mathrm{mJy}$) sources originate from faint $M_{1450}>-23.5$ quasars where its HMF QLF overshoots Matsuoka+23 by **$10.6\times$** at $M_{1450}=-23.25$ ($z=6.8$) and **$34.7\times$** at $M_{1450}=-22$ ($z=7$), while its $(1+z)^{5/2}$ $M_{\rm BH}\text{--}M_{\rm halo}$ boost + $D_q \propto (1+z)^{3/2}$ artificially flattens the QLF decline to $k_{\rm eff}(7\to 9) = -0.20\text{ to }-0.41$ (overpredicting Euclid 2026b's $8.0<z<8.5$ yield by $13.0\times$ relative to Matsuoka+23: $54.6$ vs $4.19$, vs $1$ observed). Sequentially correcting (1) HMF QLF $\to$ Matsuoka+23 ($19.15\times$ at $7<z<8$; $148.03\times$ at $z>9$), (2) flux-limited Bariuan+22 R1 $\to$ empirical high-$z$ R2 ($5.65\times$; $7.04\times$), (3) $f_{\rm RL}=10\%\to 6.1\%$ ($1.64\times$), and (4) 50% GPS turnover ($1.67\times\text{--}1.71\times$) or IC-CMB quenching at $B=100\,\mu\mathrm{G}$ ($1.91\times\text{--}7.10\times$) reduces predicted SKA-LOW $S>3\,\mathrm{mJy}$ counts by **$297\text{--}340\times$** at $7<z<8$ and **$2{,}926\text{--}12{,}123\times$** at $z>9$. Even adding JWST faint AGN/LRDs ($-22\le M_{1450}\le -17$) subject to Gloudemans+25/Mazzolari+24 radio silence yields $N_{\rm SKA}(z>9, >3\,\mathrm{mJy}) < 0.00015$ (R2) and $<0.499$ (R1, $k=-0.78$), implying that individual $z\gtrsim 9$ 21-cm forest detections with SKA1-LOW will rely on statistical 1D power-spectrum stacking of sub-mJy sources or rare radio-loud obscured/blazar systems rather than tens of $>3\,\mathrm{mJy}$ unobscured quasars.

## Claim

partial result

## Which open part

This work establishes rigorous, censoring-corrected observational upper bounds and anchored comoving luminosity function brackets for $f_{\rm RL}(z, M_{1450})$, $\Phi_{\rm RL}(M_{1450}, z)$, and 21-cm forest sky counts across $7 < z < 12$ from the complete December 2026 quasar and JWST AGN census, and quantitatively resolves the large overestimation in prior halo-model forecasts (`2407.18136`). It is a **partial result** rather than a full solution because no optically/NIR-selected quasar at $z \ge 7.00$ has yet been radio-detected: pinning down the non-zero value (lower bound) of $f_{\rm RL}(R>10)$ and $\Phi_{\rm RL}$ at $z > 7$ requires targeted $\sim 5\text{--}10\,\mu\mathrm{Jy}$ continuum observations (VLA, MeerKAT, uGMRT, SKA1) of the newly discovered Euclid $z=7\text{--}8.13$ quasars and wider-field spectroscopic censuses at $8 < z < 12$.

Specifically, this submission directly addresses the open remainder of **PC-001775** restated in Keller et al. (`2402.08732`) and left unresolved by Niu et al. (`2407.18136`):

1. **Statistical determination and censoring-aware bounds on $f_{\rm RL}(z, M_{1450})$ at $z > 7$:** Keller et al. (`2402.08732`) sampled only 3 quasars at $z > 7$ (median $z = 6.15$), and Gloudemans et al. (`2609.26931`) terminates at $z = 6.7$. No prior study has combined the 9 pre-Euclid $z \ge 7$ quasars with the 2026 Euclid $7.00 \le z \le 8.13$ discoveries (`2607.03432`, `2611.31385`) and JWST faint-AGN radio limits (`2411.19518`, `2412.04224`, `2501.04912`) while separating strictly classified ($R_{\rm lim} \le 10$) from right-censored ($R_{\rm lim} > 10$) nondetections via the inhomogeneous survival likelihood.
2. **Binned comoving $\Phi_{\rm RL}(M_{1450}, z)$ at $7 < z \le 8$ and strict observational bounds across $8 < z < 12$:** Integrates Matsuoka et al. (`2305.11225`) $z=7$ QLF completeness volumes, Euclid 2026 empirical optical density lower bounds up to $z=8.129$, wide-field NIR null bounds at $8 < z < 12$, and JWST faint-AGN UVLFs with radio-silence constraints.
3. **Observationally bounded 21-cm forest counts $N(>S_{\rm lim}, z > z_{\rm abs})$ at $\nu_{\rm obs} = 1420.4\,\mathrm{MHz}/(1+z_{\rm abs})$:** Replaces unconstrained extrapolations (`2407.18136`) with explicit spectral-model propagation (power-law, GPS/CSS peaked turnover, and IC-CMB synchrotron quenching) plus a direct 144 MHz LoTSS-DR3 empirical ceiling and a 4-factor diagnostic of `2407.18136`.

## Derivation

### 1. Cosmology, Rest-Frame Radio Loudness Conversion, and Benchmark Cross-Checks

Throughout we adopt the flat Planck 2018 $\Lambda$CDM cosmology ($H_0 = 67.66\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_m = 0.3111$, $\Omega_\Lambda = 0.6889$, $\Omega_b = 0.04897$, $\sigma_8 = 0.8102$, $n_s = 0.9665$; matching `2407.18136`, `2607.03432`, and `2611.31385`). For an observed continuum flux density $S_{\nu,\rm obs}$ at frequency $\nu_{\rm obs}$ and spectral convention $f_\nu \propto \nu^{\alpha_r}$ (radio) and $f_\nu \propto \nu^{\alpha_{\rm opt}}$ (rest-frame UV–optical), the rest-frame 5 GHz and $4400\,\text{\AA}$ monochromatic luminosities are

$$L_{\nu,5\,\mathrm{GHz}} = \frac{4\pi D_L(z)^2\,S_{\nu,\rm obs}}{1+z}\left(\frac{5\,\mathrm{GHz}}{\nu_{\rm obs}(1+z)}\right)^{\alpha_r}, \qquad L_{\nu,4400\,\text{\AA}} = 4\pi(10\,\mathrm{pc})^2\,f_{\nu,0}\,10^{-0.4 M_{1450}}\left(\frac{4400\,\text{\AA}}{1450\,\text{\AA}}\right)^{-\alpha_{\rm opt}},$$

with $f_{\nu,0} = 3631\,\mathrm{Jy}$ and rest-frame radio loudness $R \equiv L_{\nu,5\,\mathrm{GHz}}/L_{\nu,4400\,\text{\AA}} = f_\nu(5\,\mathrm{GHz})/f_\nu(4400\,\text{\AA})$. Notice the opposing frequency-extrapolation leverage at $z \approx 7\text{--}8$:
- For **VLASS 3 GHz** ($\nu_{\rm rest} \approx 24\text{--}26\,\mathrm{GHz} > 5\,\mathrm{GHz}$), steeper $\alpha_r$ *raises* $R_{\rm lim}$ because $(5/25)^{\alpha_r} = 3.34$ at $\alpha_r = -0.75$ vs $1.00$ at $\alpha_r = 0$.
- For **LoTSS 144 MHz** ($\nu_{\rm rest} \approx 1.15\text{--}1.26\,\mathrm{GHz} < 5\,\mathrm{GHz}$), steeper $\alpha_r$ *lowers* $R_{\rm lim}$ because $(5/1.2)^{\alpha_r} = 0.34$ at $\alpha_r = -0.75$ vs $1.00$ at $\alpha_r = 0$.

Cross-checking directly against published values in `verify.py`:
- **Momjian et al. (`1310.7960`, ULAS J1120+0641, $z=7.085, M_{1450}=-26.6, S_{1.4\,\mathrm{GHz}} < 23.1\,\mu\mathrm{Jy}$):** yields $L_{\nu,4400} = 3.304\times 10^{31}\,\mathrm{erg\,s^{-1}\,Hz^{-1}}$ (published $3.3\times 10^{31}$), $R_{1.4}^*(\alpha_r=0) < 0.53$ (published $<0.53$), and $R_{1.4}^*(\alpha_r=-1) < 4.28$ (published $<4.30$).
- **Keller et al. (`2402.08732` Table 1, J1558$-$0724, $z=6.11, M_{1450}=-27.5, S_{1.6\,\mathrm{GHz}} = 122\,\mu\mathrm{Jy}, \alpha_r=-0.75, \alpha_{\rm opt}=-0.50$):** yields $\log_{10}(L_{\nu,5\,\mathrm{GHz}}/\mathrm{W\,Hz^{-1}}) = 25.14$ (published $25.12$), $\log_{10}(\nu L_{\nu,4400}/L_\odot) = 13.13$ (published $13.12$), and $R = 1.82$ ($1.87$ in Keller+24's $\Omega_m=0.30$ cosmology; published $1.8 \pm 0.8$).

### 2. Complete Verified December 2026 Census of $z \ge 7.00$ Quasars & Strict Radio Tier Accounting

To eliminate radio-selection bias and survey-footprint contamination, we partition all known $z \ge 7.00$ Type-1 optically/NIR-selected quasars ($N=22$) into strict radio tiers (and separate non-optically-selected or obscured objects):

- **Tier A (published per-source targeted radio rms, $N=2$):** ULAS J1120+0641 (Momjian+14 VLA 1.4 GHz $3\sigma < 23.1\,\mu\mathrm{Jy}$) and ULAS J1342+0928 (Novak+19 FIRST 1.4 GHz $3\sigma < 432\,\mu\mathrm{Jy}$; we also note Novak+19's VLA 41 GHz $3\sigma < 17.1\,\mu\mathrm{Jy}$, which gives $R < 0.39$ at $\alpha_r=0$ but probes $\nu_{\rm rest}=350\,\mathrm{GHz}$, so primary bounds restrict to $\nu_{\rm obs}\le 3\,\mathrm{GHz}$).
- **Tier B1 (Keller+24 deep VLA 1.6 GHz survey, $N=2$, adding 1 source and deepening J1342+0928):** ULAS J1342+0928 and HSC J2356+0017 (both present and undetected in `2402.08732` Fig. 1 `M_vs_z.pdf`; survey median $3\sigma = 108 \pm 15\,\mu\mathrm{Jy}$).
- **Tier B2 (Perger+26 live catalog 2026-10-13 cross-match non-detections, $N=6$ remaining pre-Euclid):** J0313$-$1806, J1007+2115, HSC J1243+0100, DELS J0038$-$1527, HSC J1330+4234, DES J0252$-$0503. Catalog completeness limits are empirically calibrated from detected flux distributions in `perger_20261013.csv`: VLASS 3 GHz median stack $500\,\mu\mathrm{Jy}$ (catalog min $480\,\mu\mathrm{Jy}$, 1st percentile $521\,\mu\mathrm{Jy}$), FIRST 1.4 GHz $1000\,\mu\mathrm{Jy}$ (min $870\,\mu\mathrm{Jy}$, p01 $1058\,\mu\mathrm{Jy}$), and LoTSS-DR2 144 MHz $500\,\mu\mathrm{Jy}$ (verified in-footprint for HSC J1330+4234 via 7 LoTSS detections within $5^\circ$; J1007+2115 has 0 LoTSS-DR2 detections within $5^\circ$ and is NOT assigned a LoTSS limit).
- **Tier B3 (Euclid Collaboration: Yang+26 `2607.03432` Northern LoTSS-DR3 cross-matched non-detections, $N=10$):** All 10 Northern $7.00 \le z \le 7.77$ Euclid quasars ($\delta = +45.5^\circ\text{ to }+71.7^\circ$) were cross-matched with LoTSS-DR3 ($144\,\mathrm{MHz}$, median rms $\sim 100\,\mu\mathrm{Jy\,beam^{-1}}$, $>5\sigma$ catalog threshold $500\,\mu\mathrm{Jy}$) with **0/10** detections. Crucially, `2607.03432` used LoTSS to *prioritize* radio-associated candidates during spectroscopic follow-up, making $0/10$ conservative as an upper bound.
- **Tier U (radio-unmeasured, strictly excluded from $f_{\rm RL}$ denominator, $N=3$):** Southern Euclid 2026a quasars EUCL J0522$-$5127 ($z=7.50, \delta=-51.45^\circ$) and EUCL J0412$-$5639 ($z=7.17, \delta=-56.66^\circ$; both south of LoTSS and VLASS $\delta\ge -40^\circ$, with no RACS match reported in `2607.03432`), plus Euclid 2026b's $z>8$ quasar EUCL J1504+6252 ($z_{\rm sys}=8.129\pm 0.005, M_{1450}=-24.08\pm 0.06$; no radio check reported in `2611.31385`).
- **Excluded boundary / non-Type-1 populations (analyzed separately):** Radio-selected blazar VLASS J0410$-$0139 ($z_{\rm [CII]}=6.9964, M_{1450}=-25.60, R_{4400}=74\text{--}148$, `2407.07236`/`2609.05628`), dusty starburst-hosted compact QSO GNz7q ($z=7.1899, M_{1450}=-23.2$, JVLA 1.5 GHz $22.4\pm 6.4\,\mu\mathrm{Jy}$, $q_{\rm IR}=2.1\pm 0.3$ radio-quiet, `2204.06393`/`2602.12325`), and obscured $z=6.85$ RL AGN COS-87259 (`2206.00018`).

| Quasar | $z$ | $M_{1450}$ | Tier | Best Survey ($\alpha_r=-0.75$) | $R_{\rm lim}(-0.75)$ | $R_{\rm lim}(-0.50)$ | $R_{\rm lim}(-0.29)$ | $R_{\rm lim}(0.00)$ |
|---|---:|---:|:---:|---|---:|---:|---:|---:|
| J0313$-$1806 | 7.642 | $-26.13$ | B2 | VLASS-med | 67.56 | 44.77 | 31.69 | 19.66 |
| ULAS J1342+0928 | 7.541 | $-26.71$ | A+B1 | Keller24-VLA | **5.19** | **4.04** | **3.27** | **2.44** |
| J1007+2115 | 7.515 | $-26.66$ | B2 | VLASS-med | 40.04 | 26.63 | 18.91 | 11.78 |
| ULAS J1120+0641 | 7.085 | $-26.58$ | A | Momjian14-VLA | **0.99** | **0.81** | **0.68** | **0.54** |
| HSC J1243+0100 | 7.075 | $-24.13$ | B2 | VLASS-med | 363.03 | 244.69 | 175.67 | 111.17 |
| DELS J0038$-$1527 | 7.021 | $-27.01$ | B2 | VLASS-med | 25.18 | 17.00 | 12.22 | **7.75** |
| HSC J1330+4234 | 7.020 | $-25.58$ | B2 | LoTSS-DR2 | **9.63** | 13.90 | 18.90 | 28.92 |
| HSC J2356+0017 | 7.010 | $-25.31$ | B1 | Keller24-VLA | 16.19 | 12.80 | 10.50 | **7.99** |
| DES J0252$-$0503 | 7.001 | $-26.63$ | B2 | VLASS-med | 35.51 | 23.99 | 17.26 | 10.95 |
| EUCL J1729+6410 | 7.770 | $-25.05$ | B3 | LoTSS-DR3 | 19.39 | 27.35 | 36.51 | 54.42 |
| EUCL J1253+7054 | 7.690 | $-24.06$ | B3 | LoTSS-DR3 | 47.23 | 66.77 | 89.32 | 133.47 |
| EUCL J1012+6630 | 7.610 | $-23.98$ | B3 | LoTSS-DR3 | 49.75 | 70.50 | 94.48 | 141.57 |
| EUCL J1355+7000 | 7.450 | $-25.01$ | B3 | LoTSS-DR3 | 18.43 | 26.24 | 35.31 | 53.20 |
| EUCL J1445+7143 | 7.360 | $-24.10$ | B3 | LoTSS-DR3 | 41.55 | 59.32 | 80.00 | 120.90 |
| EUCL J1418+6949 | 7.350 | $-24.00$ | B3 | LoTSS-DR3 | 45.43 | 64.88 | 87.52 | 132.31 |
| EUCL J1631+6259 | 7.330 | $-24.69$ | B3 | LoTSS-DR3 | 23.93 | 34.19 | 46.14 | 69.81 |
| EUCL J1340+6747 | 7.050 | $-23.67$ | B3 | LoTSS-DR3 | 56.45 | 81.35 | 110.58 | 168.96 |
| EUCL J1722+5741 | 7.010 | $-23.93$ | B3 | LoTSS-DR3 | 43.91 | 63.35 | 86.20 | 131.90 |
| EUCL J1614+4528 | 7.000 | $-23.80$ | B3 | LoTSS-DR3 | 49.34 | 71.22 | 96.94 | 148.38 |

Bold entries denote strictly classified radio-quiet limits ($R_{\rm lim} \le 10$). All other entries are right-censored at $R = 10$.

### 3. Inhomogeneous Censored-Data Likelihood & Statistical Bounds on $f_{\rm RL}(z, M_{1450})$

For $N$ independent optically/NIR-selected quasars with radio non-detections $R_i < R_{{\rm lim},i}$, the probability that source $i$ is not detected given radio-loud fraction $f_{\rm RL} = P(R > 10)$ and conditional survival function $S_{\rm RL}(r) = P(R > r \mid R > 10)$ is

$$P(\text{nondet}_i \mid f_{\rm RL}) = (1 - f_{\rm RL}) + f_{\rm RL}\,[1 - S_{\rm RL}(R_{{\rm lim},i})] = 1 - f_{\rm RL}\,w_i, \qquad w_i \equiv S_{\rm RL}(R_{{\rm lim},i}) \in [0, 1].$$

The joint likelihood of zero detections is $\mathcal{L}(f_{\rm RL}) = \prod_{i=1}^N (1 - f_{\rm RL} w_i)$, with effective sample size $N_{\rm eff} = \sum_{i=1}^N w_i \le N$.
- **One-sided frequentist $(1-\alpha)$ upper bound:** $f_{\rm up}$ solves $\prod_{i=1}^N (1 - f_{\rm up} w_i) = \alpha$ (reducing to Clopper–Pearson $f_{\rm up} = 1 - \alpha^{1/N_{\rm def}}$ when $w_i \in \{0,1\}$).
- **Bayesian credible upper bounds:** Under a flat prior $\pi(f)=1$ and under the inhomogeneous-Bernoulli Jeffreys prior $\pi_J(f) \propto \sqrt{I(f)}$ with Fisher information $I(f) = \frac{1}{f}\sum_{i=1}^N \frac{w_i}{1 - f w_i}$ (which reduces to $\mathrm{Beta}(\tfrac{1}{2}, N_{\rm def}+\tfrac{1}{2})$ for binary $w_i$). Changing variables to $u = \sqrt{f}$ ($df = 2u\,du$) removes the $f^{-1/2}$ integrable singularity analytically: $\pi_J(f)\,df \propto 2\sqrt{\sum_i w_i/(1 - u^2 w_i)}\,du$.

We evaluate four nested survival models spanning the full range of plausible radio-loudness tails:
- **Dist-free:** $w_i = \mathbf{1}_{R_{{\rm lim},i} \le 10}$ (worst case: all RLQs could sit at $R = 10^+$).
- **R3 (Weak-RLQ Pareto):** $S_{\rm RL}(r) = 10/r$ for $r \ge 10$ (median $R = 20$).
- **R2 (Empirical high-$z$ log-normal):** $\log_{10} R \sim \mathcal{N}(1.75, 0.45^2)$ truncated to $R > 10$ ($\mathbb{E}[R\mid \mathrm{R2}] = 100.7$, median $R \approx 62$, calibrated to optically selected $z > 5\text{--}6.8$ RLQs: Keller+24 Table 1 $R = 68.8, 76.9, 118.8$; PSO J172+18 $R_{4400} \approx 70$; Gloudemans+26 $z \le 6.7$).
- **R1 (`2407.18136` strong-RLQ Gaussian):** $\log_{10} R \sim \mathcal{N}(2.67, 0.55^2)$ truncated to $R > 10$ ($\mathbb{E}[R\mid \mathrm{R1}] = 1044.2$, median $R \approx 468$).

| Sample Bin ($\alpha_r=-0.75, \alpha_{\rm opt}=-0.50$) | $N$ | Model | $N_{\rm eff}$ | Freq 68% | Freq 90% | Freq 95% | Flat 95% | Jeff 95% |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| All radio-cov $7.0 \le z < 8.0$ | 19 | Dist-free | 3.00 | $<31.8\%$ | $<53.6\%$ | $<63.2\%$ | $<52.7\%$ | $<44.4\%$ |
| All radio-cov $7.0 \le z < 8.0$ | 19 | R3 Pareto | 7.68 | $<14.3\%$ | $<27.3\%$ | $<34.5\%$ | $<31.9\%$ | $<22.6\%$ |
| All radio-cov $7.0 \le z < 8.0$ | 19 | **R2 Emp high-$z$** | **13.38** | **$<8.3\%$** | **$<16.1\%$** | **$<20.5\%$** | **$<19.5\%$** | **$<13.4\%$** |
| All radio-cov $7.0 \le z < 8.0$ | 19 | **R1 Niu+24** | **18.20** | **$<6.1\%$** | **$<11.9\%$** | **$<15.2\%$** | **$<14.5\%$** | **$<9.9\%$** |
| Redshift $7.0 \le z < 7.5$ | 13 | Dist-free / R2 / R1 | 2.00 / 9.21 / 12.36 | 43.7 / 11.9 / 8.9% | 68.4 / 22.7 / 17.0% | 77.6 / 28.6 / 21.6% | 63.2 / 26.6 / 20.2% | 56.9 / 18.8 / 14.2% |
| Redshift $7.5 \le z < 8.0$ | 6 | Dist-free / R2 / R1 | 1.00 / 4.17 / 5.84 | 68.3 / 24.8 / 17.9% | 90.0 / 45.0 / 32.8% | 95.0 / 55.2 / 40.4% | 77.6 / 48.2 / 35.8% | 77.1 / 37.3 / 27.2% |
| Bright $M_{1450} \le -25.5$ | 7 | Dist-free / R2 / R1 | 3.00 / 5.64 / 6.88 | 31.8 / 18.7 / 15.4% | 53.6 / 34.4 / 28.5% | 63.2 / 42.6 / 35.4% | 52.7 / 37.9 / 31.8% | 44.4 / 28.5 / 23.6% |
| Interm $-25.5 < M_{1450} \le -23.5$ | 12 | Dist-free / R2 / R1 | 0.00 / 7.75 / 11.32 | 100 / 14.0 / 9.7% | 100 / 26.7 / 18.5% | 100 / 33.7 / 23.4% | 100 / 31.1 / 21.8% | 100 / 22.2 / 15.4% |

**Sensitivity checks on All $z \ge 7$ ($N=19$):**
- **Radio spectral index ($\alpha_{\rm opt}=-0.50$):** $\alpha_r = -0.50$ gives $N_{\rm def}=2$ ($<77.6\%$), R2 $<21.6\%$ (Jeff $<14.1\%$), R1 $<15.3\%$ (Jeff $<9.9\%$); $\alpha_r = -0.29$ gives $N_{\rm def}=2$ ($<77.6\%$), R2 $<22.8\%$ (Jeff $<14.9\%$), R1 $<15.4\%$ (Jeff $<10.0\%$); $\alpha_r = 0.00$ gives $N_{\rm def}=4$ ($<52.7\%$), R2 $<24.8\%$ (Jeff $<16.2\%$), R1 $<15.8\%$ (Jeff $<10.3\%$).
- **UV–optical slope & survey-depth perturbations ($\alpha_r=-0.75$):** $\alpha_{\rm opt} = -0.44$ (Vanden Berk+01) shifts R2 95% to $<21.1\%$, $\alpha_{\rm opt}=-0.61$ (Lusso+15) to $<19.6\%$, Shang+11 SED ($f_{4400}/f_{1450}=1.811$) to $<20.2\%$. Scaling all Tier B survey-median limits by $-30\%$ / $+30\%$ shifts R2 95% to $<18.2\%$ / $<22.9\%$ and R1 95% to $<15.0\%$ / $<15.5\%$. Restricting strictly to **Tier A** published per-source limits ($N=2$: J1120+0641 and J1342+0928 Novak+19 FIRST) gives $N_{\rm def}=1$ ($<95.0\%$), R2 $N_{\rm eff}=1.90$ ($<81.4\%$), R1 $N_{\rm eff}=2.00$ ($<77.8\%$).
- **Consistency with $z \sim 6$ anchors & boundary blazar VLASS J0410$-$0139:** Under R2 ($\alpha_r=-0.75$), the probability of observing 0 detections in $N=19$ is $0.597$ for $f_{\rm RL}=3.8\%$ (Keller+24), $0.433$ for $6.1\%$ (Gloudemans+26), $0.366$ for $7.3\%$ (Liu+21), $0.326$ for $8.1\%$ (Bañados+15), $0.248$ for $10.0\%$, and $0.902$ for Jiang+07 ($0.77\%$). Meanwhile, the radio-selected boundary blazar VLASS J0410$-$0139 ($z=6.9964$, $\Gamma > 9.7$, $\delta > 19.3$, `2609.05628`) in the $\sim 14{,}000\,\mathrm{deg}^2$ DELS+NVSS volume ($V(6.5<z<7.2)=82.6\,\mathrm{Gpc}^3$) implies $\rho_{\rm blazar} \sim 0.0121\,\mathrm{Gpc^{-3}}$ and a misaligned parent density $\rho_{\rm parent} = 2\Gamma^2\rho_{\rm blazar} > 2.28\,\mathrm{Gpc^{-3}}$, exceeding Matsuoka+23's unobscured $\rho_{\rm opt}(M_{1450}<-25.6, z=7) = 0.43\,\mathrm{Gpc^{-3}}$ by $>5\times$. This confirms Belladitta+26's conclusion that J0410$-$0139's parent population must be predominantly intrinsically radio-weak ($R_{\rm intr}<10$, de-boosted by $\delta>19.3$) and/or dust-obscured, fully consistent with our $0/19$ unobscured $z \ge 7$ result.
- **JWST faint BL-AGN / LRDs ($-22 \le M_{1450} \le -17$):** Gloudemans+25 (`2501.04912`) find 0 RL detections among 679 COSMOS+GOODS-S AGN/LRDs (VLA 3 GHz $5\sigma=11.5\,\mu\mathrm{Jy}$, MIGHTEE 1.3 GHz $5\sigma=17.5\,\mu\mathrm{Jy}$; median COSMOS stack $R<2$ for $\alpha_r=-0.7$). Scaling by Kokorev+24's $6.5<z<8.5$ fraction ($69/260 = 26.5\% \implies N\approx 180$ in COSMOS+GOODS-S) gives $f(S_{1.3}>17.5\,\mu\mathrm{Jy}) < 1.65\%$ at 95% CL ($<0.44\%$ all $z$; $<4.25\%$ for conservative $N=69$). Separately, Mazzolari+24 (`2412.04224`, 37 GOODS-N BL-AGN) report an *unweighted mean* 3 GHz stack $3\sigma < 0.45\,\mu\mathrm{Jy}$, which at $z=7.5, M_{1450}=-20$ corresponds to $\langle R \rangle < 16.6$ ($\alpha_r=-0.75$) and $<11.0$ ($\alpha_r=-0.50$), yielding via Markov's inequality $f_{\rm RL} \le \langle R \rangle / \mathbb{E}[R\mid\mathrm{RL}]$ strict bounds of $f_{\rm RL} < 16.4\%$ (R2) and $<1.59\%$ (R1).

### 4. Comoving Luminosity Function $\Phi_{\rm RL}(M_{1450}, z)$ Across $7 < z < 12$

For Type-1 quasars we anchor to Matsuoka+23's (`2305.11225` Table 2) $z=7$ double power-law QLF:

$$\Phi_{\rm opt}(M_{1450}, z) = \frac{10^{k(z-7)}\,\Phi^*}{10^{0.4(\alpha+1)(M_{1450}-M^*)} + 10^{0.4(\beta+1)(M_{1450}-M^*)}}, \quad \Phi^* = 1.35\,\mathrm{Gpc^{-3}\,mag^{-1}}, \; M^* = -25.60, \; \alpha = -1.20, \; \beta = -3.34,$$

with fiducial decline rate $k = -0.78$ (Wang+19 `1810.11926`: $k = -0.78\pm 0.18$) bracketed by $k \in [-1.10, -0.70]$. Independent 2026 empirical anchors verify this bracket:
- Euclid 2026a (`2607.03432`, $3{,}000\,\mathrm{deg}^2$, partial spectroscopic follow-up): $V(7.0\text{--}7.5) = 12.11\,\mathrm{Gpc}^3$ ($N=8 \implies \Phi_{\rm opt} \ge 0.330\,\mathrm{Gpc^{-3}\,mag^{-1}}$ vs model $0.948$); $V(7.5\text{--}8.0) = 11.49\,\mathrm{Gpc}^3$ ($N=4 \implies \Phi_{\rm opt} \ge 0.174$ vs model $0.386$).
- Euclid 2026b (`2611.31385`, $3{,}644\,\mathrm{deg}^2$): $V(8.0\text{--}8.5) = 13.27\,\mathrm{Gpc}^3$ ($N=1$, J1504+6252 at $z=8.129, M_{1450}=-24.08 \implies \Phi_{\rm opt} \ge 0.0377\,\mathrm{Gpc^{-3}\,mag^{-1}}$; ideal Matsuoka+23 yield over $[-25.5,-23.5]$ is $4.19$ for $k=-0.78$, $2.84$ for $k=-0.92$, $1.73$ for $k=-1.10$).
- Wide-field ground NIR null searches (VHS $20{,}000\,\mathrm{deg}^2$, $M_{1450} \lesssim -26$): $V(8\text{--}10) = 271.2\,\mathrm{Gpc}^3 \implies \rho_{\rm opt}(M<-26) < 0.0110\,\mathrm{Gpc^{-3}}$ (95% CL), and $V(10\text{--}12) = 225.9\,\mathrm{Gpc}^3 \implies \rho_{\rm opt}(M<-26) < 0.0133\,\mathrm{Gpc^{-3}}$.

Bin-averaged Type-1 $\Phi_{\rm RL}(M_{1450}, z) = f_{\rm RL}\,\Phi_{\rm opt}(M_{1450}, z)$ in $\mathrm{Gpc^{-3}\,mag^{-1}}$ (upper bounds evaluated at slow-decline $k=-0.70$; for $z>8$ where no radio-covered Type-1 sample exists, the distribution-free column reports the optical ceiling $f_{\rm RL}\le 100\%$):

| $z$ bin | $M_{1450}$ bin | $\Phi_{\rm opt}(k=-0.78)$ | $[k=-1.10,\,-0.70]$ | $\Phi_{\rm RL}(3.8\%)$ | $\Phi_{\rm RL}(6.1\%)$ | $\Phi_{\rm RL}<95\%$ (R2) | $\Phi_{\rm RL}<95\%$ (DF) |
|---|---|---:|---|---:|---:|---:|---:|
| $[7.0, 7.5]$ | Bright $[-27.5,-25.5]$ | $1.611\times 10^{-1}$ | $[1.38\times 10^{-1},\,1.68\times 10^{-1}]$ | $6.121\times 10^{-3}$ | $9.826\times 10^{-3}$ | $<3.440\times 10^{-2}$ | $<1.059\times 10^{-1}$ |
| $[7.0, 7.5]$ | Interm $[-25.5,-23.5]$ | $9.484\times 10^{-1}$ | $[8.15\times 10^{-1},\,9.87\times 10^{-1}]$ | $3.604\times 10^{-2}$ | $5.785\times 10^{-2}$ | $<2.025\times 10^{-1}$ | $<6.232\times 10^{-1}$ |
| $[7.0, 7.5]$ | Faint $[-23.5,-21.5]$ | $1.580\times 10^{0}$ | $[1.36\times 10^{0},\,1.64\times 10^{0}]$ | $6.005\times 10^{-2}$ | $9.640\times 10^{-2}$ | $<3.375\times 10^{-1}$ | $<1.038\times 10^{0}$ |
| $[7.5, 8.0]$ | Bright $[-27.5,-25.5]$ | $6.562\times 10^{-2}$ | $[3.90\times 10^{-2},\,7.49\times 10^{-2}]$ | $2.494\times 10^{-3}$ | $4.003\times 10^{-3}$ | $<1.537\times 10^{-2}$ | $<4.728\times 10^{-2}$ |
| $[7.5, 8.0]$ | Interm $[-25.5,-23.5]$ | $3.864\times 10^{-1}$ | $[2.30\times 10^{-1},\,4.41\times 10^{-1}]$ | $1.468\times 10^{-2}$ | $2.357\times 10^{-2}$ | $<9.046\times 10^{-2}$ | $<2.784\times 10^{-1}$ |
| $[7.5, 8.0]$ | Faint $[-23.5,-21.5]$ | $6.438\times 10^{-1}$ | $[3.83\times 10^{-1},\,7.34\times 10^{-1}]$ | $2.446\times 10^{-2}$ | $3.927\times 10^{-2}$ | $<1.507\times 10^{-1}$ | $<4.638\times 10^{-1}$ |
| $[8.0, 9.0]$ | Bright $[-27.5,-25.5]$ | $1.881\times 10^{-2}$ | $[7.05\times 10^{-3},\,2.42\times 10^{-2}]$ | $7.149\times 10^{-4}$ | $1.148\times 10^{-3}$ | $<4.965\times 10^{-3}$ | $<2.419\times 10^{-2}$ |
| $[8.0, 9.0]$ | Interm $[-25.5,-23.5]$ | $1.108\times 10^{-1}$ | $[4.15\times 10^{-2},\,1.42\times 10^{-1}]$ | $4.209\times 10^{-3}$ | $6.756\times 10^{-3}$ | $<2.923\times 10^{-2}$ | $<1.424\times 10^{-1}$ |
| $[8.0, 9.0]$ | Faint $[-23.5,-21.5]$ | $1.846\times 10^{-1}$ | $[6.91\times 10^{-2},\,2.37\times 10^{-1}]$ | $7.013\times 10^{-3}$ | $1.126\times 10^{-2}$ | $<4.870\times 10^{-2}$ | $<2.373\times 10^{-1}$ |
| $[9.0, 10.0]$ | Bright $[-27.5,-25.5]$ | $3.122\times 10^{-3}$ | $[5.60\times 10^{-4},\,4.83\times 10^{-3}]$ | $1.186\times 10^{-4}$ | $1.904\times 10^{-4}$ | $<9.906\times 10^{-4}$ | $<4.826\times 10^{-3}$ |
| $[9.0, 10.0]$ | Interm $[-25.5,-23.5]$ | $1.838\times 10^{-2}$ | $[3.30\times 10^{-3},\,2.84\times 10^{-2}]$ | $6.985\times 10^{-4}$ | $1.121\times 10^{-3}$ | $<5.832\times 10^{-3}$ | $<2.841\times 10^{-2}$ |
| $[9.0, 10.0]$ | Faint $[-23.5,-21.5]$ | $3.063\times 10^{-2}$ | $[5.49\times 10^{-3},\,4.73\times 10^{-2}]$ | $1.164\times 10^{-3}$ | $1.868\times 10^{-3}$ | $<9.718\times 10^{-3}$ | $<4.734\times 10^{-2}$ |
| $[10.0, 12.0]$ | Bright $[-27.5,-25.5]$ | $3.021\times 10^{-4}$ | $[2.40\times 10^{-5},\,5.78\times 10^{-4}]$ | $1.148\times 10^{-5}$ | $1.843\times 10^{-5}$ | $<1.185\times 10^{-4}$ | $<5.775\times 10^{-4}$ |
| $[10.0, 12.0]$ | Interm $[-25.5,-23.5]$ | $1.778\times 10^{-3}$ | $[1.41\times 10^{-4},\,3.40\times 10^{-3}]$ | $6.758\times 10^{-5}$ | $1.085\times 10^{-4}$ | $<6.979\times 10^{-4}$ | $<3.400\times 10^{-3}$ |
| $[10.0, 12.0]$ | Faint $[-23.5,-21.5]$ | $2.963\times 10^{-3}$ | $[2.35\times 10^{-4},\,5.67\times 10^{-3}]$ | $1.126\times 10^{-4}$ | $1.808\times 10^{-4}$ | $<1.163\times 10^{-3}$ | $<5.666\times 10^{-3}$ |

For the separate **JWST faint BL-AGN / LRD population** ($-22 \le M_{1450} \le -17$, Kokorev+24 `2401.09981` Schechter UVLF: $\phi^*=5\times 10^3\,\mathrm{Gpc^{-3}\,mag^{-1}}, M^*=-20.67, \alpha=-1.46$), $\Phi_{\rm JWST}(k=-0.78)$ declines from $4.626\times 10^3$ ($7.0\text{--}7.5$) to $5.402\times 10^2$ ($8\text{--}9$) and $8.674\,\mathrm{Gpc^{-3}\,mag^{-1}}$ ($10\text{--}12$), with a no-evolution ($k=0$) upper envelope of $7.010\times 10^3\,\mathrm{Gpc^{-3}\,mag^{-1}}$; combining with the Gloudemans+25 individual bound ($<1.65\%$) and Mazzolari+24 mean-stack Markov bound ($<1.59\%$ for R1) limits their radio-bright density to $\Phi_{\rm RL}^{\rm (JWST)} < 1.157\times 10^2$ (R2-indiv) / $<1.111\times 10^2\,\mathrm{Gpc^{-3}\,mag^{-1}}$ (R1-Markov) even under $k=0$ (and $\propto 10^{-0.78(z-7)}$ if evolving).

### 5. Spectral Propagation to 21-cm Forest Background Counts $N(>S_{\rm lim}, z > z_{\rm abs})$

A background quasar at redshift $z > z_{\rm abs}$ observed at the foreground redshifted 21-cm frequency $\nu_{\rm obs}(z_{\rm abs}) = 1420.40575\,\mathrm{MHz}/(1+z_{\rm abs})$ is probed at rest-frame emission frequency $\nu_{\rm emit}(z; z_{\rm abs}) = 1420.40575\,\mathrm{MHz}\cdot\frac{1+z}{1+z_{\rm abs}}$. The cumulative sky count over solid angle $\Omega$ is

$$N(>S_{\rm lim}, z > z_{\rm abs}) = \Omega \int_{z_{\rm abs}}^{z_{\max}} dz\,\frac{dV}{dz\,d\Omega}\int_{M_{\min}}^{M_{\max}} dM_{1450}\,\Phi_{\rm opt}(M_{1450}, z)\,f_{\rm RL}\,S_{\rm RL}\!\big(\max[10, R_{\min}(S_{\rm lim}, z, z_{\rm abs}, M_{1450})]\big),$$

where $R_{\min} = \frac{4\pi D_L(z)^2\,S_{\rm lim}}{(1+z)\,g_{\rm spec}(\nu_{\rm emit}, z)\,L_{\nu,4400}(M_{1450})}$ and $g_{\rm spec}(\nu_{\rm emit}, z) \equiv L_{\nu,\rm rest}(\nu_{\rm emit})/L_{\nu,\rm rest}(5\,\mathrm{GHz})$ spans four explicit physical spectral models:
- **S1 (Steep power-law, $\alpha_r = -0.75$):** $g_{\rm spec} = (\nu_{\rm emit}/5\,\mathrm{GHz})^{-0.75}$ (maximizes low-frequency flux).
- **S2a/S2b (Intermediate $\alpha_r = -0.50$ / Flat $\alpha_r = -0.29$):** $g_{\rm spec} = (\nu_{\rm emit}/5\,\mathrm{GHz})^{\alpha_r}$ (matching Gloudemans+21 / Niu+24).
- **S3a/S3b (Peaked GPS/CSS turnover, motivated by both $z\sim 7$ RLQs PSO J172+18 `2309.03936` [turnover $2\text{--}10\,\mathrm{GHz}$ rest] and VLASS J0410$-$0139 `2609.05628` [peak $\sim 32\,\mathrm{GHz}$ rest]):** smoothly broken self-absorbed synchrotron spectrum $f(\nu)=(\nu/\nu_p)^{\alpha_{\rm thick}}/[1+(\nu/\nu_p)^{\alpha_{\rm thick}-\alpha_{\rm thin}}]$ with $\nu_p = 5\,\mathrm{GHz}$ rest, $\alpha_{\rm thick}=+0.70$, $\alpha_{\rm thin}=-0.75$, evaluated as both a **50% steep + 50% GPS** mixture (S3a) and **100% GPS** (S3b).
- **S4a/S4b/S4c (IC-CMB synchrotron quenching, motivated by Fan+23 `2212.06907` & Sharma+26 `2606.00721`):** $g_{\rm spec}(\nu_{\rm emit}, z) = q_{\rm IC}(z; B)(\nu_{\rm emit}/5\,\mathrm{GHz})^{-0.75}$ with $q_{\rm IC}(z; B) = \frac{1+(B_{\rm CMB}(6)/B)^2}{1+(B_{\rm CMB}(z)/B)^2}$ and $B_{\rm CMB}(z) = 3.25(1+z)^2\,\mu\mathrm{G}$ ($208\text{--}549\,\mu\mathrm{G}$ at $z=7\text{--}12$), evaluated for $B = 300\,\mu\mathrm{G}$ (compact core), $100\,\mu\mathrm{G}$ (intermediate), and $30\,\mu\mathrm{G}$ (extended kpc lobe).

**All-sky ($41{,}253\,\mathrm{deg}^2$) fiducial Type-1 counts** ($k=-0.78, f_{\rm RL}=6.1\%$, Emp high-$z$ R2):

| Spectral Model | $z_{\rm abs}$ | $\nu_{\rm obs}$ (MHz) | $>0.01\,\mathrm{mJy}$ | $>0.1\,\mathrm{mJy}$ | $>1\,\mathrm{mJy}$ | $>3\,\mathrm{mJy}$ | $>5\,\mathrm{mJy}$ | $>10\,\mathrm{mJy}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **S1 Steep ($\alpha_r=-0.75$)** | 7.0 | 177.6 | 134.67 | 73.44 | 19.533 | 6.8061 | 3.6566 | 1.3600 |
| S1 Steep | 8.0 | 157.8 | 19.77 | 10.25 | 2.540 | 0.8349 | 0.4349 | 0.1549 |
| S1 Steep | 9.0 | 142.0 | 2.92 | 1.45 | 0.336 | 0.1047 | 0.0531 | 0.0182 |
| S1 Steep | 10.0 | 129.1 | 0.43 | 0.21 | 0.045 | 0.0134 | 0.0066 | 0.0022 |
| S1 Steep | 12.0 | 109.3 | 0.01 | 0.00 | 0.001 | 0.0002 | 0.0001 | 0.00003 |
| **S2b Flat ($\alpha_r=-0.29$)** | 7.0 | 177.6 | 124.15 | 57.70 | 12.023 | 3.4568 | 1.6810 | 0.5455 |
| S2b Flat | 8.0 | 157.8 | 17.98 | 7.95 | 1.517 | 0.4086 | 0.1924 | 0.0598 |
| S2b Flat | 9.0 | 142.0 | 2.62 | 1.11 | 0.195 | 0.0496 | 0.0227 | 0.0068 |
| **S3a 50% Steep + 50% GPS** | 7.0 | 177.6 | 120.74 | 57.26 | 12.758 | 4.0731 | 2.1173 | 0.7604 |
| S3a 50% Steep + 50% GPS | 8.0 | 157.8 | 17.49 | 7.90 | 1.631 | 0.4929 | 0.2490 | 0.0859 |
| S3a 50% Steep + 50% GPS | 9.0 | 142.0 | 2.55 | 1.10 | 0.213 | 0.0612 | 0.0301 | 0.0100 |
| **S3b 100% GPS ($\nu_p=5\,\mathrm{GHz}$)** | 7.0 | 177.6 | 106.82 | 41.08 | 5.983 | 1.3400 | 0.5780 | 0.1608 |
| S3b 100% GPS | 9.0 | 142.0 | 2.19 | 0.76 | 0.089 | 0.0176 | 0.0071 | 0.0019 |
| **S4b IC-CMB ($B=100\,\mu\mathrm{G}$)** | 7.0 | 177.6 | 122.02 | 56.15 | 11.611 | 3.3602 | 1.6441 | 0.5393 |
| S4b IC-CMB ($B=100\,\mu\mathrm{G}$) | 8.0 | 157.8 | 16.10 | 6.30 | 0.965 | 0.2264 | 0.1000 | 0.0287 |
| S4b IC-CMB ($B=100\,\mu\mathrm{G}$) | 9.0 | 142.0 | 2.08 | 0.69 | 0.077 | 0.0148 | 0.0060 | 0.0015 |

**Full observational envelope (All-sky | SKA-LOW $10{,}313\,\mathrm{deg}^2$):** Lower = $k=-0.92, f_{\rm RL}=3.8\%$, R2, $\min(\mathrm{GPS5}, \mathrm{IC\text{-}CMB}[100\,\mu\mathrm{G}])$; Fiducial = $k=-0.78, f_{\rm RL}=6.1\%$, R2, 50% steep+GPS; 95% Up-R2 = $k=-0.70, f_{\rm RL}=20.5\%$, R2, steep; 95% Up-R1 = $k=-0.70, f_{\rm RL}=15.2\%$, R1, steep:

| $S_{\rm lim}$ | $z_{\rm abs}$ | Lower (All \| SKA) | Fiducial (All \| SKA) | 95% Up-R2 (All \| SKA) | 95% Up-R1 (All \| SKA) |
|---:|---:|---:|---:|---:|---:|
| $0.1\,\mathrm{mJy}$ | 7.0 | 21.993 \| 5.498 | 57.258 \| 14.314 | 272.073 \| 68.017 | 345.975 \| 86.492 |
| $0.1\,\mathrm{mJy}$ | 8.0 | 2.149 \| 0.537 | 7.898 \| 1.975 | 45.699 \| 11.425 | 60.777 \| 15.194 |
| $0.1\,\mathrm{mJy}$ | 9.0 | 0.199 \| 0.050 | 1.103 \| 0.276 | 7.764 \| 1.941 | 10.741 \| 2.685 |
| $1.0\,\mathrm{mJy}$ | 7.0 | 3.220 \| 0.805 | 12.758 \| 3.189 | 71.990 \| 17.997 | 182.825 \| 45.705 |
| $1.0\,\mathrm{mJy}$ | 8.0 | 0.281 \| 0.070 | 1.631 \| 0.408 | 11.264 \| 2.816 | 30.679 \| 7.670 |
| $1.0\,\mathrm{mJy}$ | 9.0 | 0.022 \| 0.006 | 0.213 \| 0.053 | 1.792 \| 0.448 | 5.208 \| 1.302 |
| $3.0\,\mathrm{mJy}$ | 7.0 | 0.724 \| 0.181 | 4.073 \| 1.018 | 24.989 \| 6.247 | 107.777 \| 26.944 |
| $3.0\,\mathrm{mJy}$ | 8.0 | 0.059 \| 0.015 | 0.493 \| 0.123 | 3.690 \| 0.922 | 17.636 \| 4.409 |
| $3.0\,\mathrm{mJy}$ | 9.0 | 0.004 \| 0.001 | 0.061 \| 0.015 | 0.557 \| 0.139 | 2.926 \| 0.731 |
| $3.0\,\mathrm{mJy}$ | 10.0 | $<0.001$ \| $<0.001$ | 0.008 \| 0.002 | 0.086 \| 0.021 | 0.491 \| 0.123 |
| $10.0\,\mathrm{mJy}$ | 7.0 | 0.087 \| 0.022 | 0.760 \| 0.190 | 4.971 \| 1.243 | 48.848 \| 12.212 |
| $10.0\,\mathrm{mJy}$ | 9.0 | $<0.001$ \| $<0.001$ | 0.010 \| 0.003 | 0.096 \| 0.024 | 1.233 \| 0.308 |

## Verification

All calculations, unit conversions, censoring bounds, comoving volumes, luminosity-function integrals, spectral models, and `2407.18136` reproductions are implemented in the standalone Python 3 script `verify.py` (standard library + `numpy` + `scipy` only, single-threaded BLAS, zero network calls). Running `python3 -W error verify.py` completes in **`8.60 s`** with exit code `0`, zero warnings, and all automated assertions passing:
1. **Rest-frame $R$ & luminosity verification:** Reproduces Momjian+14 (`1310.7960`, J1120+0641: $L_{\nu,4400}=3.304\times 10^{31}\,\mathrm{erg\,s^{-1}\,Hz^{-1}}$, $R_{1.4}^*<0.53$ and $<4.28$) and Keller+24 (`2402.08732` Table 1, J1558$-$0724: $\log L_{\nu,5}=25.14\,\mathrm{W\,Hz^{-1}}$, $R=1.82$) within $<1\text{--}2\%$.
2. **Statistical estimator checks:** Verifies $0 \le N_{\rm eff} \le N$ in every bin, agreement between the inhomogeneous root-finding frequentist bound and Clopper–Pearson $1-\alpha^{1/N_{\rm def}}$ to $<10^{-10}$, and agreement of the $u=\sqrt{f}$ quadrature posteriors with analytic $\mathrm{Beta}(1, N_{\rm def}+1)$ and $\mathrm{Beta}(\tfrac{1}{2}, N_{\rm def}+\tfrac{1}{2})$ quantiles to $<10^{-5}$.
3. **Quadrature & monotonicity checks:** Doubling Gauss–Legendre nodes from $48\times 64$ to $96\times 128$ yields relative difference $8.24\times 10^{-7}$ ($<10^{-6}$); verifies strict flux-limit monotonicity and bracket ordering $\mathrm{Lower} \le \mathrm{Fiducial} \le \mathrm{95\%\,Up\text{-}R2} \le \mathrm{95\%\,Up\text{-}R1}$ at every $(z_{\rm abs}, S_{\rm lim})$.
4. **Niu et al. (`2407.18136`) reproduction check:** Reproduces the SKA-LOW 21-cm forest flux threshold ($S_{\min}(z=6)=1.314\,\mathrm{mJy}$ vs published $\sim 1.3\,\mathrm{mJy}$; $S_{\min}(z=9)=3.120\,\mathrm{mJy}$ vs published $\sim 3\,\mathrm{mJy}$), the $z=6.8$ halo-QLF curve in `QLFfit.pdf`, and the SKA-LOW $7<z<8$ and $z>9$ count scales.

## Sources

All sources listed below were opened and verified directly from arXiv LaTeX/PDF files or downloaded catalog tables:

1. Pritchard, J. R., & Loeb, A. (2012), *Rep. Prog. Phys.* 75, 086901 — https://arxiv.org/abs/1109.6012
2. Momjian, E., et al. (2014), *AJ* 147, 6 — https://arxiv.org/abs/1310.7960
3. Bañados, E., et al. (2015), *ApJ* 804, 118 — https://arxiv.org/abs/1503.04214
4. Bañados, E., et al. (2018), *Nature* 553, 473 — https://arxiv.org/abs/1712.01860
5. Wang, F., et al. (2018), *ApJL* 869, L9 — https://arxiv.org/abs/1810.11925
6. Wang, F., et al. (2019), *ApJ* 884, 30 — https://arxiv.org/abs/1810.11926
7. Matsuoka, Y., et al. (2019), *ApJL* 872, L2 — https://arxiv.org/abs/1901.10487
8. Novak, M., et al. (2019), *ApJ* 881, 63 — https://arxiv.org/abs/1906.08569
9. Euclid Collaboration: Barnett, R., et al. (2019), *A&A* 631, A85 — https://arxiv.org/abs/1908.04310
10. Wang, F., et al. (2020), *ApJ* 896, 23 — https://arxiv.org/abs/2004.10877
11. Yang, J., et al. (2020), *ApJL* 897, L14 — https://arxiv.org/abs/2006.13452
12. Liu, Y., et al. (2021), *ApJ* 908, 124 — https://arxiv.org/abs/2012.07301
13. Wang, F., et al. (2021), *ApJL* 907, L1 — https://arxiv.org/abs/2101.03179
14. Bañados, E., et al. (2021), *ApJ* 909, 80 — https://arxiv.org/abs/2103.03295
15. Gloudemans, A. J., et al. (2021), *A&A* 656, A137 (and `VHzQ_UV_mags_total_flux.csv`) — https://arxiv.org/abs/2110.06222
16. Fujimoto, S., et al. (2022), *Nature* 604, 261 — https://arxiv.org/abs/2204.06393
17. Endsley, R., et al. (2023), *MNRAS* 520, 4609 — https://arxiv.org/abs/2206.00018
18. Fan, X., Bañados, E., & Simcoe, R. A. (2023), *ARA&A* 61, 373 — https://arxiv.org/abs/2212.06907
19. Matsuoka, Y., et al. (2023), *ApJL* 949, L42 — https://arxiv.org/abs/2305.11225
20. Gloudemans, A. J., et al. (2023), *A&A* 678, A128 — https://arxiv.org/abs/2309.03936
21. Kokorev, V., et al. (2024), *ApJ* 968, 38 — https://arxiv.org/abs/2401.09981
22. Keller, P. M., et al. (2024), *MNRAS* 528, 5692 — https://arxiv.org/abs/2402.08732
23. Kocevski, D. D., et al. (2024/2025), *ApJ* — https://arxiv.org/abs/2404.03576
24. Bañados, E., et al. (2024/2025), *ApJL* 977, L46 — https://arxiv.org/abs/2407.07236
25. Niu, Q., et al. (2024/2025), *ApJ* — https://arxiv.org/abs/2407.18136
26. Perger, K., et al. (2024/2025), *A&A* (and live high-$z$ AGN catalog `2026-10-13`) — https://arxiv.org/abs/2411.19518 ; https://kperger.github.io/highz/
27. Mazzolari, G., et al. (2024/2025), *A&A* — https://arxiv.org/abs/2412.04224
28. Gloudemans, A. J., et al. (2025), *ApJ* — https://arxiv.org/abs/2501.04912
29. Ighina, L., et al. (2025), *A&A* 698, A158 — https://arxiv.org/abs/2504.10573
30. Matsuoka, Y., et al. (2025), *ApJS* 280, 68 — https://arxiv.org/abs/2508.21229
31. Fei, Q., Fujimoto, S., et al. (2026), *ApJ* (GNz7q JWST/MIRI update) — https://arxiv.org/abs/2602.12325
32. Sharma, A., et al. (2026), IC-CMB RMHD simulations — https://arxiv.org/abs/2606.00721
33. Cang, J., Ciardi, B., et al. (2026), SKA 21-cm forest chapter — https://arxiv.org/abs/2606.24665
34. Euclid Collaboration: Yang, J., et al. (2026), *A&A* 711, A104 — https://arxiv.org/abs/2607.03432
35. Belladitta, S., et al. (2026), uGMRT+VLA+LOFAR monitoring of VLASS J0410$-$0139 — https://arxiv.org/abs/2609.05628
36. Gloudemans, A. J., et al. (2026), DESI + LoTSS-DR3 $4.7 \le z \le 6.7$ RLQ census — https://arxiv.org/abs/2609.26931
37. Euclid Collaboration: Wolf, J., et al. (2026), *A&A* (EUCL J1504+6252 at $z=8.129$) — https://arxiv.org/abs/2611.31385

## Comparison with known results

### 1. Comparison with High-$z$ $f_{\rm RL}$ Surveys (`1503.04214`, `2012.07301`, `2402.08732`, `2609.26931`)
Prior measurements of $f_{\rm RL}$ stopped below $z = 7$: Bañados+15 ($z\sim 6$, KM $8.1^{+5.0}_{-3.2}\%$), Liu+21 ($z\sim 6$, KM $7.3\pm 2.2\%$), Keller+24 (`2402.08732`, median $z=6.15$, only 3 sources at $z>7$, KM $3.8^{+6.2}_{-2.4}\%$), and Gloudemans+26 (`2609.26931`, $4.7\le z\le 6.7$, $6.1\pm 1.2\%$ full / $6.5\pm 1.3\%$ pure). Extending to the full 2026 census of 19 radio-covered $z \ge 7.00$ Type-1 quasars shows that (i) distribution-free $R > 10$ bounds remain wide ($<52.7\%\text{--}77.6\%$ at 95% CL) because only $2\text{--}4$ sources reach $R_{\rm lim}\le 10$, whereas (ii) survival-weighted bounds ($<20.5\%$ under empirical high-$z$ R2; $<15.2\%$ under R1) already exclude an enhanced strong-RLQ fraction while remaining fully compatible with constant $f_{\rm RL} \approx 4\text{--}7\%$.

### 2. Direct Quantitative Decomposition vs Niu et al. (`2407.18136`) 21-cm Forest Forecast

Reproducing Niu et al.'s Sheth–Tormen halo-QLF model (`2407.18136` Eqs. 1–14) over SKA-LOW ($10{,}313\,\mathrm{deg}^2$) confirms their baseline counts ($215.0\text{--}425.8$ at $7<z<8$ and $13.2\text{--}31.9$ at $z>9$ using their published $S_{\min}(z)$) and reveals **four compounding overestimates** at fixed $S > 3\,\mathrm{mJy}, \alpha_r = -0.75$:

| Sequential Step (SKA-LOW $10{,}313\,\mathrm{deg}^2$, $S > 3\,\mathrm{mJy}$) | $N(7 < z < 8)$ | Step Reduction | $N(z > 9)$ | Step Reduction |
|---|---:|---:|---:|---:|
| **Step 0:** Niu+24 HMF QLF + R1 $\mathcal{N}(2.67,0.55^2)$ + $f_{\rm RL}=10\%$ + steep ($\alpha_r=-0.75$) | 268.78 | $1.00\times$ | 44.7290 | $1.00\times$ |
| **Step 1:** Replace HMF QLF $\to$ Matsuoka+23 standard DPL ($k=-0.78$) | 14.03 | $19.15\times$ | 0.3022 | $148.03\times$ |
| **Step 2:** Replace flux-limited Bariuan+22 R1 $\to$ empirical high-$z$ R2 $\mathcal{N}(1.75,0.45^2)$ | 2.48 | $5.65\times$ | 0.0429 | $7.04\times$ |
| **Step 3:** Replace $f_{\rm RL}=10\% \to$ Gloudemans+26 $6.1\%$ | 1.51 | $1.64\times$ | 0.0262 | $1.64\times$ |
| **Step 4a:** Add 50% GPS spectral turnover ($\nu_p = 5\,\mathrm{GHz}$ rest) | **0.90** | $1.67\times$ | **0.0153** | $1.71\times$ |
| **Step 4b:** Replace steep $\to$ IC-CMB quenched ($B = 100\,\mu\mathrm{G}$) | **0.79** | $1.91\times$ | **0.0037** | $7.10\times$ |

- **Primary driver (Step 1, $19.15\times$ at $7<z<8$ and $148.03\times$ at $z>9$):** In `2407.18136`, $86.5\%$ of predicted $z>9$ ($>3\,\mathrm{mJy}$) sources come from faint $M_{1450}>-23.5$ quasars where its HMF QLF overshoots Matsuoka+23 by $10.6\times$ at $M_{1450}=-23.25$ ($z=6.8$) and $34.7\times$ at $M_{1450}=-22.0$ ($z=7.0$). Simultaneously, the $(1+z)^{5/2}$ scaling in `2407.18136` Eq. (3) plus $D_q = t_q/t_H(z) \propto (1+z)^{3/2}$ flattens the model's effective QLF decline to $k_{\rm eff}(7\to 9) = -0.410$ ($M=-24$), $-0.289$ ($M=-22$), and $-0.198$ ($M=-20$) — far shallower than Wang+19's $k=-0.78$ and overpredicting Euclid 2026b's $8.0<z<8.5$ yield ($3{,}644\,\mathrm{deg}^2$, $-25.5\le M_{1450}\le -23.5$) at $54.6$ quasars vs $4.19$ for Matsuoka+23 and $1$ confirmed (EUCL J1504+6252).
- **Independent empirical cross-check (LoTSS-DR3 144 MHz & JWST faint AGN):** Without assuming any spectral slope or $R$ distribution, the $0/11$ LoTSS detections above $0.50\,\mathrm{mJy}$ at $144\,\mathrm{MHz}$ constrain $N_{\rm SKA}(S_{144}>0.50\,\mathrm{mJy}, M_{1450}\le -23.5, 7\le z\le 8) < 30.8$ (95% Clopper–Pearson; $<20.2$ Jeffreys), directly excluding hundreds of UV-bright $7<z<8$ sources even at $6\times$ fainter flux. Nor can the abundant JWST faint-AGN/LRD population ($-22\le M_{1450}\le -17$) restore `2407.18136`'s $z>9$ forecast: under Gloudemans+25's $0/180$ individual bound ($f<1.65\%$) and empirical R2, JWST faint AGN contribute $<0.024$ ($z>7$) and $<0.00015$ ($z>9$) SKA-LOW sources $>3\,\mathrm{mJy}$; even under Mazzolari+24's mean-stack Markov bound ($f<1.59\%$) with Niu's extreme R1 tail and $k=-0.78$, they contribute $<0.499$ sources at $z>9$ (only an extreme non-evolving $k=0$ LRD population with a hidden $R>10^4$ tail could produce tens of $z>9$ sources).
- **Implications for 21-cm forest observations:** Rather than $\sim 20$ individual $>3\,\mathrm{mJy}$ background quasars at $z\sim 9$ in SKA-LOW, observationally grounded Type-1 counts predict $\sim 0.015\text{--}0.14$ (up to $0.73$ under 95% R1) at $S>3\,\mathrm{mJy}$, shifting SKA1-LOW 21-cm forest strategy at $z\gtrsim 8\text{--}9$ toward statistical 1D power-spectrum measurements of fainter $0.1\text{--}1\,\mathrm{mJy}$ sources (where all-sky counts reach $1.1\text{--}10.7$ at $z_{\rm abs}=9, S>0.1\,\mathrm{mJy}$) or radio-selected obscured/beamed AGN populations (`2206.00018`, `2407.07236`, `2606.24665`).
- **Earlier Physics Commons submissions:** None exist for `PC-1775` (`PC-001775`) on `OpenRSI-Foundation/physics-commons` (verified via GitHub issue search).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-140 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
