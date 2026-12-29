# PC-7100: Host-galaxy locations of fast radio bursts inferred from dispersion and scattering

# PC-007100 (PC-7100): Host-Galaxy Locations of Fast Radio Bursts Inferred from Dispersion, Scattering, Rotation Measures, and Survey Selection

## Result

We construct a unified three-dimensional host-galaxy ray-tracing, cosmological propagation, and survey-selection forward model that jointly fits all four current observational pillars with zero event double-counting:

1. **Localized positions, inclinations, and burst properties** from ASKAP/CRAFT ($N = 41$ unique FRBs combining Gordon et al. 2025 $N = 34$ unbiased offsets and astrometry, Marnoch et al. 2026 $N = 34$ host axis ratios $q = b/a$ and rest-frame excess $\mathrm{DM}'_{\rm ex}$, and James et al. 2025/2026 $N = 29$ high-time-resolution host scattering times $\tau_{\rm host,1GHz}$ with per-event detection ceilings $\tau_{\max,i}$);
2. **Localized host dispersion and censored scattering** from DSA-110 (Verdi et al. 2026, $N = 43$: 15 scattering detections + 27 censored upper limits) plus non-overlapping low-$z$ non-repeaters (Athukoralalage et al. 2026);
3. **Near-source gas ceilings** from DSA-110 host rotation measures ($N = 37$, median $|\bar{B}_{\parallel,\rm host}| = 1.79\,\mu\mathrm{G}$, $86.5\% < 6\,\mu\mathrm{G}$, $\max = 12.79\,\mu\mathrm{G}$), repeater temporal stability ($|\dot{\mathrm{DM}}| \lesssim 1\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$, $|\dot{\tau}_{\rm 600MHz}| \lesssim 2\,\mathrm{ms\,yr^{-1}}$; Curtin et al. 2025, Pandhi et al. 2026), and 400 MHz free-free transparency;
4. **CHIME/FRB Catalog 2 joint $(\mathrm{DM}_{\rm ex}, \tau_{\rm 600MHz})$** ($N = 2{,}072$ clean unique sources binned into 40 censored 2D cells with $\tau_{\rm cut} = 0.50\,\mathrm{ms}$) pushed through the official 70-term degree-4 four-dimensional logistic injection selection function $S_{4\rm D}(F, \tau_{\rm 1GHz}, w, \mathrm{DM})$ trained on 587,367 injections (McGregor et al. 2026).

Our analysis answers both parts of the open question quantitatively:

1. **Can sources confined to disks and spiral arms ($f_{\rm off} = 0$) jointly reproduce all propagation and projected-position observables once scattering selection and near-source RM/stability ceilings are enforced?**
   - **Yes.** When Chawla et al. (2022)'s strong intervening circumgalactic scattering ($f_{\rm CGM} = 0.6$) is replaced with the Ocker et al. (2021, 2022) weak-halo ceiling ($\tilde{F}_{\rm CGM} \le 10^{-3}\,(\mathrm{pc}^2\,\mathrm{km})^{-1/3}$) plus rare intervening galaxy-disk ISM intersections calibrated to Verdi et al. (2026) ($2.3\%$ at $z = 0.30$), and near-source gas is modeled as RM-safe, temporally stable star-forming H II-region cloudlets ($\mathrm{DM}_{\rm HII} \approx 31\,\mathrm{pc\,cm^{-3}}$, $f_{\rm HII} \approx 0.77\text{--}0.83$, $\tilde{F}_{\rm HII} \approx 41\text{--}42\,(\mathrm{pc}^2\,\mathrm{km})^{-1/3}$ from sub-pc outer turbulence scales, $\tau_{\rm ff}(400\,\mathrm{MHz}) \approx 1.8\times 10^{-4} \ll 1$), a pure disk + spiral-arm population ($f_{\rm off} = 0$) reproduces all four propagation and projected-position pillars simultaneously:
     - **CHIME Cat 2**: 40-cell deviance $G^2 = 58.2/39$ at $f_{\rm off} = 0$ ($53.8/39$ at $f_{\rm off} = 0.03$, $47.7/39$ at $f_{\rm off} = 0.065$; fully polished baseline $42.5\text{--}50.0/39$, $p = 0.11\text{--}0.32$), matching $\mathrm{DM}_{\rm ex}$ quantiles `[185, 480, 1130]` vs observed `[188, 491, 1107]` and $\tau_{600} \ge 0.50\,\mathrm{ms}$ fraction `0.426` (median `2.44 ms`) vs observed `0.423` (`2.53 ms`).
     - **CRAFT & DSA-110**: matches CRAFT $\tau_{\rm host,1GHz}$ median (`1.63 ms` vs `1.63 ms`), Marnoch et al. (2026) $\mathrm{DM}'(q)$ inclination slope (`-266` to `-299` vs `-309 ± 69 pc cm^-3/q`) and lack of a 1.2 GHz edge-on deficit ($q < 0.35$: `0.266` vs `0.235`), Rice-convolved CRAFT offsets (`KS p = 0.784–0.904`), DSA-110 $\mathrm{DM}_{\rm host}$ (`183–204` vs `191 pc cm^-3`), $\tau_{\rm host}$ (`2.51 ms` vs `2.55 ms`), and $|\mathrm{RM}_{\rm host}|$ (`170–189` vs `174 rad m^-2`).
   - **Mode I (propagation + projected positions only, no host morphological labels)** shows **no statistical preference** for an offset population: $\ln B_{10} = -3.01$ in `verify.py` (negative across all 8 live systematic variants, $\ln B_{10} \in [-5.83, -2.00]$, and all 19 extended systematic variants, $\ln B_{10} \in [-6.00, -0.22]$), imposing a 95% credible upper bound of:
     $$f_{\rm off}^{\rm intr} \le 6.5\% \quad (\text{8-variant live envelope } 0.4\%\text{--}4.6\%), \qquad f_{\rm off}^{\rm det, CHIME} \le 26.8\%, \qquad f_{\rm off}^{\rm det, CRAFT} \le 8.9\%.$$
   - By contrast, **strict zero near-source gas** (Regime B, $\mathrm{DM}_{\rm HII} \equiv 0$, diffuse thin/thick disk + spiral arms only) is **strongly rejected** ($\Delta \ln \mathrm{Post} = -34.28$, $G^2 = 108.0/39$, requiring an unphysical $2.30\times$ Milky Way thin-disk density scaling).

2. **Is a separate population far from galaxy centres still needed, and what share would it supply?**
   - **Not by propagation or projected radial offsets alone** — we uncover a key empirical bias in CRAFT large-offset bursts: across the 34 unbiased CRAFT FRBs in Gordon et al. (2025), measured $r_\perp / r_e$ correlates strongly with localization uncertainty $\sigma_{\rm loc}/r_e$ (Spearman $\rho = +0.665, p = 1.80 \times 10^{-5}$). In the high-precision subset ($\sigma_{\rm loc}/r_e < 0.25, N = 10$), **0/10** lie beyond $2\,r_e$ (median $0.895\,r_e$; $0.790\,r_e$ excluding elliptical FRB 20241027B). All 6 unbiased CRAFT bursts with $r_\perp > 2\,r_e$ (`20220918A`, `20220105A`, `20200430A`, `20210117A`, `20240304A`, `20240117B`) simultaneously exhibit large astrometric footprints ($\sigma_{\rm loc}/r_e \in [0.74, 1.68]$), high host/excess dispersion ($\mathrm{DM} \in [197, 571]\,\mathrm{pc\,cm^{-3}}$), and (for all 4 with HTR) strong scattering ($\tau_{\rm host,1GHz} \in [1.18, 41.9]\,\mathrm{ms}$), falsifying the 2D-light-only globular-cluster classifications of edge-on disk FRB 20220105A ($q = 0.026$, $\mathrm{DM}' = 358$, $\tau = 6.65\,\mathrm{ms}$) and high-DM dwarf FRB 20210117A ($\mathrm{DM}_{\rm host} = 573$, $\tau = 1.18\,\mathrm{ms}$).
   - **However, direct host morphology and VLBI identifications do require a minor separate old/halo/early-type channel ($f_{\rm off} > 0$)**: specifically, unbiased CRAFT contains 1/34 (`2.9%`) in a massive, emission-line-free, quiescent $n = 4.0$ elliptical (`FRB 20241027B`, $r_\perp = 21.2\,\mathrm{kpc} = 1.66\,r_e$, $\sigma_{\rm loc}/r_e = 0.21$), alongside CHIME VLBI-localized repeaters in an M81 globular cluster (`FRB 20200120E`, $4.76\,r_e$, $\mathrm{DM}_{\rm host} = 7$) and a massive quiescent elliptical (`FRB 20240209A`, $5.06\,r_e$, $\mathrm{DM}_{\rm host} = 16$).
   - **Mode II (jointly coupling the unbiased CRAFT quiescent-elliptical floor with the 4-pillar propagation/selection upper bound)** pins the separate offset/halo/early-type share to a **small intrinsic fraction that is strongly amplified at 600 MHz by scattering selection**:
     - **Intrinsic share** (`verify.py` Mode II strict, $\epsilon_{\rm ell|D} = 0$): **$f_{\rm off}^{\rm intr} = 4.7\%$ (68% CI $[2.6\%, 6.4\%]$, 95% CI $[0.6\%, 7.2\%]$)**; fully polished 11-point baseline gives $3.1\%$ ($[1.8\%, 5.6\%]$); allowing $0.2\%$ trace residual star formation in ellipticals gives $4.4\%$ ($[0.3\%, 7.1\%]$); adding Gordon et al.'s 3 targeted CHIME repeaters gives $5.8\%$ ($[2.4\%, 7.5\%]$); 8-variant live systematic medians span **$0.4\%\text{--}3.7\%$** (all 97.5% upper bounds $\le 5.2\%$).
     - **CHIME (600 MHz) selection-biased detected share**: **$f_{\rm off}^{\rm det, CHIME} = 20.6\%$ (68% CI $[11.4\%, 26.2\%]$, 95% CI $[2.6\%, 28.9\%]$)** (fully polished baseline $12.5\%$ $[7.8\%, 20.9\%]$; 8-variant live medians $4\%\text{--}18\%$), driven by a **$B_{\rm CHIME} = 4.78\times$** visibility boost ($4.59\times\text{--}5.80\times$ for equal cosmic evolution; **$12.5\times\text{--}13.9\times$** if offset sources trace delayed stellar-mass evolution).
     - **CRAFT (1.2 GHz) & DSA-110 (1.4 GHz) detected shares**: **$f_{\rm off}^{\rm det, CRAFT} = 6.5\%$ ($[0.9\%, 9.7\%]$)** ($B_{\rm CRAFT} = 1.41\times$) and **$f_{\rm off}^{\rm det, DSA} = 6.7\%$ ($[0.9\%, 9.9\%]$)** ($B_{\rm DSA} = 1.44\times$) — nearly unbiased at L-band, quantitatively explaining why CHIME (600 MHz) disproportionately detects low-DM, unscattered offset/GC/elliptical FRBs while CRAFT and DSA-110 exhibit high median $\mathrm{DM}_{\rm host} \approx 191\text{--}242\,\mathrm{pc\,cm^{-3}}$ and no edge-on deficit at 1.2 GHz (whereas our model predicts a **$\sim 33\%$ edge-on deficit** $q < 0.35 = 0.195$ vs isotropic $0.293$ and a $+21\%$ outward offset shift for future CHIME/FRB Outriggers hosts at 600 MHz).

3. **Step-by-step resolution of Chawla et al. (2022)**: Under a Chawla-like strong-CGM + pulsar-like circumburst setup on CHIME alone, the likelihood strongly favors an offset population ($\Delta\ln\mathcal{L} = +117.4$, $f_{\rm off}^{\rm det,CHIME} = 38\%$). Replacing strong CGM halos with Ocker et al. (2021, 2022) weak CGM drops this preference to $\Delta\ln\mathcal{L} = +8.6$ ($f_{\rm off}^{\rm det,CHIME} = 10\%$); enforcing the RM/stability near-source gas ceiling eliminates it entirely ($\Delta\ln\mathcal{L} = 0.0$); and adding localized CRAFT/DSA-110 constraints caps $f_{\rm off}^{\rm intr}$ to the few-percent level above.

---

## Claim

partial result

---

## Which open part

This submission directly addresses the entire remaining computational-modeling question of **PC-7100**:

> *"Once that loss [surveys missing strongly scattered bursts from dense inner regions] is modelled, can sources confined to disks and spiral arms reproduce together the positions, host dispersion measures and scattering times of localized bursts and the CHIME/FRB distributions, if near-source gas is limited by the measured rotation measures and by the stable dispersion and scattering of most repeaters? Or is a separate population far from galaxy centres still needed, and what share of all bursts would it supply?"*

Specifically, it resolves the four-way synthesis that remained open across Chawla et al. (2022), Mo et al. (2025), Gordon et al. (2025), James et al. (2025/2026), McGregor et al. (2026), Athukoralalage et al. (2026), Verdi et al. (2026), and Marnoch et al. (2026) by:
1. Unifying all four observational pillars (CRAFT positions/inclinations/$\mathrm{DM}'(q)$/HTR scattering, DSA-110 $\mathrm{DM}_{\rm host}$/censored $\tau_{\rm host}$/$|\mathrm{RM}_{\rm host}|$, repeater DM/$\tau$ stability bounds, and CHIME/FRB Catalog 2 through its official 4D injection selection function) in a single 3D ray-traced hierarchical model;
2. Demonstrating that pure disks + spiral arms with RM-safe, temporally stable H II cloudlets reproduce all propagation and projected-position data simultaneously, while strict zero near-source gas fails;
3. Diagnosing the Rice astrometric-inflation and edge-on/high-DM misclassification of large-offset CRAFT FRBs, and quantifying both the intrinsic ($f_{\rm off}^{\rm intr}$) and frequency-dependent selection-biased detected ($f_{\rm off}^{\rm det, CHIME}$, $f_{\rm off}^{\rm det, CRAFT}$, $f_{\rm off}^{\rm det, DSA}$) shares of the minor quiescent-elliptical/halo/GC population.

We classify the contribution honestly as a **`partial result`** rather than a `full solution` because: (i) the lower bound on $f_{\rm off}^{\rm intr}$ in Mode II is driven by a small unbiased early-type sample ($1/34$ quiescent elliptical in CRAFT, plus targeted CHIME repeaters `20200120E` and `20240209A`), so larger unbiased early-type/outskirts catalogs are needed to tighten the lower edge and separate globular-cluster vs. kicked-progenitor sub-channels; and (ii) our key falsifiable prediction—a $\sim 33\%$ edge-on host deficit ($q < 0.35 \approx 0.195$) and a $4.6\text{--}5.8\times$ offset/halo boost at 600 MHz relative to 1.2–1.4 GHz—awaits direct observational testing with a large unbiased CHIME/FRB Outriggers optical host sample.

---

## Derivation

### 1. Non-Overlapping Four-Pillar Master Dataset
We parse primary LaTeX source tables and official catalog CSVs directly from opened publications into `data/master_datasets.json` with zero event double-counting:
- **CRAFT Unified Sample ($N = 41$ unique FRBs):** Union of Gordon et al. (2025, `arXiv:2506.06453`, $N = 34$ unbiased CRAFT FRBs with GALFIT semi-major-axis $r_e$, projected offsets `offsets.tex`, and published total astrometric error ellipses $(a_{\rm tot}, b_{\rm tot})$ from `astrometry.tex`), Marnoch et al. (2026, `arXiv:2610.13062`, $N = 34$ VLT/FORS2 axis ratios $q = b/a$ and rest-frame $\mathrm{DM}'_{\rm ex}$, 29 overlapping with Gordon+2025), and James et al. (2025/2026, `arXiv:2510.05654`, $N = 29$ CRAFT HTR $\tau_{\rm host,1GHz}$ and per-event detection ceilings $\tau_{\rm host,max}$, 22 overlapping with Gordon+2025). The 3 notable non-CRAFT CHIME repeaters included by Gordon et al. (`20180916B`, `20200120E`, `20240209A`) are held out of the unbiased CRAFT baseline and evaluated separately in Mode IIb.
- **DSA-110 Sample ($N = 43$):** Verdi et al. (2026, `arXiv:2609.30616`, Table A2): $N = 43$ rest-frame $\mathrm{DM}_{\rm host}$ with asymmetric uncertainties, 15 scattering detections + 27 censored upper limits at 1 GHz, and $N = 37$ host rotation measures $|\mathrm{RM}_{\rm host}|$ and $|\bar{B}_{\parallel,\rm host}|$. Zero overlap with CRAFT.
- **Low-$z$ Non-Overlapping Non-Repeaters:** Athukoralalage et al. (2026, `arXiv:2608.23868`, $N = 37$ total; non-overlapping non-repeaters enter the likelihood once without double-counting CRAFT or DSA-110).
- **CHIME/FRB Catalog 2 ($N = 2{,}072$ clean unique sources):** Filtered from `chimefrbcat2.csv` (`arXiv:2601.09399`) following McGregor et al. (2026, `arXiv:2606.26334` Table 1): `sub_num == 0`, first burst per `repeater_name`, `excluded_flag == 0`, `sidelobe_flag == 0`, `bonsai_snr >= 12`, `dm_fitb >= 100`, finite `dm_exc_ne2001` and `scat_time`. Scattering times at 400 MHz are scaled to 600 MHz via $\tau_{600} = \tau_{400}(400/600)^4$. Of 2,072 bursts, 1,078 have positive `fitburst` $\tau_{600}$ (5th percentile $\tau_{400} = 1.002\,\mathrm{ms}$, matching CHIME's 0.983 ms resolution) and 994 are upper limits. To eliminate sensitivity to the `fitburst` threshold near 0.2 ms, we censor all bursts with `is_ul == True` or $\tau_{600} < \tau_{\rm cut} = 0.50\,\mathrm{ms}$ (leaving 877 cleanly resolved bursts, $42.3\%$, median $2.53\,\mathrm{ms}$) and bin into $8 \times 5 = 40$ cells over $\mathrm{DM}_{\rm ex} \in [0, 150, 250, 375, 525, 725, 1000, 1400, 5000]\,\mathrm{pc\,cm^{-3}}$ and $\tau_{600} \in \{<0.50, [0.50, 1.5), [1.5, 4.0), [4.0, 10.0), \ge 10.0\}\,\mathrm{ms}$ (and bracket $\tau_{\rm cut} \in \{0.30, 1.00\}\,\mathrm{ms}$ in systematics).

### 2. Astrometric Rice Inflation & Cross-Matched Audit of Large-Offset CRAFT Bursts
For a true projected normalized offset $r_{\rm true} = r_\perp / a_e$ measured with 2D Gaussian astrometric error $\sigma_i = \sqrt{(a_{{\rm tot},i}^2 + b_{{\rm tot},i}^2)/2} / a_{e,i}$, the observed radial separation obeys the Rice density:
$$p_{\rm Rice}(r_{\rm obs} \mid r_{\rm true}, \sigma_i) = \frac{r_{\rm obs}}{\sigma_i^2}\exp\!\left(-\frac{r_{\rm obs}^2 + r_{\rm true}^2}{2\sigma_i^2}\right) I_0\!\left(\frac{r_{\rm obs} r_{\rm true}}{\sigma_i^2}\right),$$
evaluated in log space without overflow via $\ln I_0(x) = x + \ln\big(e^{-x}I_0(x)\big)$. Because GALFIT's $r_e$ is the semi-major axis effective radius $a_e$, a randomly inclined thin exponential disk ($\cos i \sim U[0,1]$) has true median $r_\perp / a_e = 0.745$ ($64\%$ within $1\,a_e$, $8.5\%$ beyond $2\,a_e$). Convolving with the actual Gordon et al. (2025) `astrometry.tex` uncertainties ($\mathrm{median}\,\sigma_i = 0.35\,r_e$, $\mathrm{mean} = 0.56\,r_e$) shifts the observed median directly to $\sim 1.05\,r_e$ ($18\%$ beyond $2\,a_e$)—producing the observed Spearman correlation $\rho(r_\perp/r_e, \sigma_{\rm loc}/r_e) = +0.665$ ($p = 1.80 \times 10^{-5}$) across all 34 unbiased CRAFT bursts. Every single CRAFT burst with $r_\perp > 2\,r_e$ has $\sigma_{\rm loc}/r_e \in [0.74, 1.68]$ alongside high disk-like $\mathrm{DM} \in [197, 571]\,\mathrm{pc\,cm^{-3}}$ and strong scattering $\tau_{\rm host,1GHz} \in [1.18, 41.9]\,\mathrm{ms}$.

### 3. Physical Near-Source Gas Ceilings from Host RM, Repeater Stability, and Free-Free Opacity
From Verdi et al. (2026, $N = 37$ DSA-110 RMs), $|\bar{B}_{\parallel,\rm host}| = 1.232 |\mathrm{RM}_{\rm host}|/\mathrm{DM}_{\rm host}$ has median $1.79\,\mu\mathrm{G}$, $86.5\% < 6\,\mu\mathrm{G}$, maximum $12.79\,\mu\mathrm{G}$, and 90th-percentile $|\mathrm{RM}_{\rm host}| = 1{,}128.1\,\mathrm{rad\,m^{-2}}$. Consequently:
- **Magnetized compact nebula / young PWN ceiling:** A $B_\parallel = 1\,\mathrm{mG}$ shell (cf. $3.4\,\mathrm{mG}$ in FRB 20220529A, Pandhi et al. 2026) yields $|\mathrm{RM}_{\rm loc}| = 812\,(\mathrm{DM}_{\rm loc}/\mathrm{pc\,cm^{-3}})\,\mathrm{rad\,m^{-2}}$, capping mG-magnetized local gas at $\mathrm{DM}_{\rm mG} \le 1128.1 / 812 = 1.39\,\mathrm{pc\,cm^{-3}}$ for $90\%$ of FRBs.
- **Expanding young SNR stability ceiling:** For a freely expanding ejecta shell ($\mathrm{DM}_{\rm SNR} \propto t^{-2}$), $|\dot{\mathrm{DM}}_{\rm SNR}| = 2\,\mathrm{DM}_{\rm SNR}/t_{\rm age}$. Curtin et al. (2025) find no secular DM or scattering evolution across monitored CHIME repeaters ($|\dot{\mathrm{DM}}| \lesssim 1\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$, $|\dot{\tau}_{600}| \lesssim 2\,\mathrm{ms\,yr^{-1}}$; even the rare secularly declining FRB 20220529A has $|\dot{\mathrm{DM}}_{\rm rest}| = 1.235\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$, Pandhi et al. 2026), bounding $\mathrm{DM}_{\rm SNR} \le \frac{1}{2} t_{\rm age} |\dot{\mathrm{DM}}| \le 15\text{--}50\,\mathrm{pc\,cm^{-3}}$ for $t_{\rm age} = 30\text{--}100\,\mathrm{yr}$, while $\tau_{\rm SNR} \propto t^{-4.5}$ further caps young-SNR scattering.
- **Permitted quasi-static H II-region / star-forming cloudlet regime:** An ionized H II complex of size $L \sim 5\text{--}20\,\mathrm{pc}$, $n_e \sim 2\text{--}6\,\mathrm{cm^{-3}}$, $B_\parallel \sim 3\text{--}12\,\mu\mathrm{G}$, and outer turbulence scale $l_0 \sim 0.1\text{--}1\,\mathrm{pc}$ supplies $\mathrm{DM}_{\rm HII} \sim 20\text{--}50\,\mathrm{pc\,cm^{-3}}$, $|\mathrm{RM}_{\rm HII}| \sim 100\text{--}300\,\mathrm{rad\,m^{-2}}$, $|\dot{\mathrm{DM}}| \sim 10^{-4}\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$, and fluctuation parameter $\tilde{F}_{\rm HII} = \zeta\epsilon^2 / [f (l_0^2 l_i)^{1/3}] \sim 10\text{--}60\,(\mathrm{pc}^2\,\mathrm{km})^{-1/3}$ (factor $(100\,\mathrm{pc}/l_0)^{2/3} \approx 22\text{--}100\times$ higher than diffuse ISM), while remaining optically thin to free-free absorption at 400 MHz ($\tau_{\rm ff} = 3.37\times 10^{-3} T_4^{-1.3}\nu_{\rm GHz}^{-2.1}(\mathrm{DM}/100)^2/L_{\rm pc} = 1.81\times 10^{-4} \ll 1$ for $\mathrm{DM}=28$, $L=10\,\mathrm{pc}$, $T_4=1$; Ocker et al. 2022 Eq. 4).

### 4. Three-Dimensional Ray-Traced Host ISM & Cosmological Forward Model
Using Common Random Numbers, we build two independent pools of $N_{\rm pool} = 16{,}000$ 3D host sightlines each:
- **Population D (Disk + Spiral Arms, intrinsic weight $1 - f_{\rm off}$):** Exponential stellar disk ($I(R) \propto e^{-1.6783 R/r_e}$, $\mathrm{sech}^2(z/h_s)$ with $h_s = 0.20\,\mathrm{kpc}\,(r_e/3.5\,\mathrm{kpc})$) with fraction $f_{\rm arm} = 0.35$ (Gordon et al. 2025: 20–46%) concentrated along two logarithmic spiral arms (pitch angle $15^\circ$, thin-disk arm-interarm density contrast $2.5$), isotropically inclined ($\cos i \sim U[0,1]$, $q = \sqrt{\cos^2 i + 0.20^2\sin^2 i}$).
- **Population O (Offset / Halo / Globular-Cluster / Early-Type, intrinsic weight $f_{\rm off}$):** 3D spherical distribution deprojected from a Sérsic $n = 2$ GC profile with $r_{e,\rm GC}/r_e = 2.5$ (Gordon et al. 2025 / Lim et al. 2024; bracketed across $1.5\text{--}4.0$), split into quiescent elliptical hosts ($f_{\rm ell|O} = 0.35$, bracketed $0.20\text{--}0.60$) and spiral-galaxy halos ($1 - f_{\rm ell|O}$).
- **3D Ray-Traced ISM Integration:** For every sightline, we integrate the Ocker, Cordes & Chatterjee (2022, `arXiv:2203.16716` Table 1 & Eq. 5) two-component spiral $\mathrm{sech}^2(r/r_{0,j})\mathrm{sech}^2(z/z_{0,j})$ thin+thick disk (with spiral-arm azimuthal modulation on the thin disk) and elliptical ISM along the observer line of sight $\mathbf{r}(s) = \mathbf{r}_0 + s\hat{\mathbf{n}}$ via 28-point rational-mapped Gauss-Legendre quadrature, plus a cored host halo ($\mathrm{DM}_{\rm host,halo} \sim 25\,\mathrm{pc\,cm^{-3}}$, $\tilde{F}_{\rm CGM} = 10^{-4}$), quasi-static H II cloudlets on disk sources, and Planck 2018 Macquart IGM dispersion ($F_{\rm IGM} = 0.32$) plus rare intervening galaxy-disk ISM intersections calibrated to Verdi et al. (2026) ($2.3\%$ at $z = 0.30$, scaling with cosmic optical depth $\int_0^z (1+z')^2 E(z')^{-1} dz'$). Rest-frame scattering follows Ocker et al. (2022) Eq. 1: $\tau_{\rm host,1GHz} = 4.803\times 10^{-5}\,\mathrm{ms}\sum_\ell \tilde{F}_\ell \mathrm{DM}_\ell^2$ ($G_{\rm scatt} = 1$), and host cosmic ISM evolution is parameterized via $n_e(z) \propto (1+z)^{\beta_z}$, $\tilde{F}(z) \propto (1+z)^{1.5\beta_z}$ (with static $\beta_z = 0$ tested explicitly).
- **Deterministic Energy-Integrated Survey Selection:** To eliminate Monte Carlo energy-sampling noise, we factor the 70-term degree-4 CHIME/FRB Catalog 2 logistic predictor algebraically in powers of $x_0 = \log_{10} F$:
  $$\eta(F, \tau_{\rm 1GHz}, w, \mathrm{DM}) = \sum_{p=0}^4 c_p(\tau_{\rm 1GHz}, w, \mathrm{DM})\,(\log_{10} F)^p,$$
  verified against direct 70-term evaluation to relative error $7.09\times 10^{-14}$, and integrate $S_{4\rm D}\cdot p_{\rm Schechter}(E(F,z))$ deterministically over 18 Gauss-Legendre nodes in $\log_{10} F \in [-1, 3]$ (with safe plateau clamping on the injection training domain $F \in [0.1, 500]\,\mathrm{Jy\,ms}$, $\tau_{\rm 1GHz} \in [0.005, 12]\,\mathrm{ms}$, $w \in [0.15, 40]\,\mathrm{ms}$). CRAFT (1.18 GHz) and DSA-110 (1.40 GHz) detection weights use the analytic Schechter survival integral above their radiometer width-broadened thresholds $F_{\rm th} \propto w_{\rm eff}^{1/2}$ (James et al. 2025/2026). The selection-biased detected offset share in survey $s \in \{\text{CHIME, CRAFT, DSA}\}$ follows directly from the visibility boost ratio $B_s \equiv \bar{W}_{\rm O}^s / \bar{W}_{\rm D}^s$:
  $$f_{\rm off}^{{\rm det}, s} = \frac{f_{\rm off}^{\rm intr}\, B_s}{(1 - f_{\rm off}^{\rm intr}) + f_{\rm off}^{\rm intr}\, B_s}.$$

### 5. Joint Hierarchical Likelihood & Model Comparison
Each CRAFT event $i \in \{1..41\}$ is evaluated via Rao-Blackwellized 4D joint marginalization over $(r_{\perp,k}/r_e, q_k, \mathrm{DM}_{{\rm host},k}, \tau_{{\rm host},k})$ (with Rice astrometry, Marnoch Macquart IGM variance, and James et al. per-event $\tau_{\max,i}$ truncation); each DSA-110 event $i \in \{1..43\}$ via 3D joint $(\mathrm{DM}_{\rm host}, \tau_{\rm host} \text{ det/censored UL}, |\mathrm{RM}_{\rm host}|)$; non-overlapping Athukoralalage et al. non-repeaters via $\mathrm{DM}_{\rm host}$; and all $2{,}072$ CHIME Catalog 2 bursts via the 40-cell multinomial log-likelihood. Nuisance parameters $(\text{ism\_scale}, \tilde{F}_{\rm thin}, \sigma_{\ln\tilde{F}}, f_{\rm HII}, \mathrm{DM}_{\rm HII}, \tilde{F}_{\rm HII}, \log E_*, \gamma_E, \beta_z)$ carry weakly informative literature priors and are profiled using Nelder-Mead multi-anchor optimization evaluated at full pool size ($N = 2\times 16{,}000$). Profile Bayes factors $\ln B_{10}$ integrate $\exp[\ell_{\rm prof}(f_{\rm off})]$ against a uniform prior $f_{\rm off} \in [0, 0.50]$.

---

## Verification

Running the standalone, network-free verification script from `/workspace` (`OPENBLAS_NUM_THREADS=1 python3 -u /workspace/submission/PC-007100/verify.py`, Python 3 stdlib + `numpy` + `scipy` only) completes in `125.7 s`, passes all assertions, and exits `0`. Concise verbatim output:

```text
=========================================================================
PC-007100 (PC-7100) VERIFICATION SUITE
=========================================================================

[CHECK 1] Empirical Cross-Match & Astrometric Rice Broadening Audit
  Master non-overlapping counts: CRAFT=41 (Gordon=34, Marnoch=34, James=29), DSA-110=43, CHIME Cat2=2072
  Marnoch+2026 DM'_excess vs q (N=34): Pearson r=-0.406 (p=0.0173), Spearman rho=-0.430 (p=0.0111), q<0.35=8/34 (0.235)
  Gordon+2025 CRAFT (N=34): med r_perp/r_e=0.990, <=1r_e=0.529, >2r_e=6/34
  Spearman(r_perp/r_e, sigma_loc/r_e) = +0.665 (p=1.80e-05)
  High-precision subset (sigma_loc/r_e < 0.25, N=10): med=0.895 r_e (no-ell N=9 med=0.790), >2r_e=0/10
  All 6 CRAFT bursts with r_perp > 2 r_e:
    20220918A: off/re=3.41, sig/re=1.68, q=0.62, DM_host/ex=209, tau_host_1GHz=41.90 ms
    20220105A: off/re=2.91, sig/re=1.55, q=0.03, DM_host/ex=358, tau_host_1GHz=6.65 ms
    20200430A: off/re=2.63, sig/re=0.78, q=0.32, DM_host/ex=197, tau_host_1GHz=5.65 ms
    20210117A: off/re=2.55, sig/re=1.40, q=0.50, DM_host/ex=571, tau_host_1GHz=1.18 ms
    20240304A: off/re=2.37, sig/re=0.74, q=0.64, DM_host/ex=398, tau_host_1GHz=nan ms
    20240117B: off/re=2.33, sig/re=1.29, q=0.51, DM_host/ex=362, tau_host_1GHz=nan ms

[CHECK 2] Physical Near-Source Gas Ceilings (Verdi+2026 RM + Curtin+2025 Stability)
  DSA-110 (N=43): med DM_host=191.2, <50=1/43 (0.023), <100=5/43
  DSA-110 RM (N=37): med |RM|=174.2, q90 |RM|=1128.1 rad m^-2
  DSA-110 |B_par| (N=37): med=1.79 uG, <6 uG=32/37 (0.865), max=12.79 uG
  1 mG compact nebula ceiling (|RM|<q90): DM_mG <= 1.39 pc cm^-3
  Expanding SNR ceiling (|dDM/dt|<=1 pc cm^-3 yr^-1): DM_SNR <= 15-50 pc cm^-3 (t_age=30-100 yr)
  Quasi-static H II cloudlet (DM=28 pc cm^-3, L=10 pc): tau_ff(400 MHz) = 1.81e-04 << 1

[CHECK 3] Exact 4D CHIME Selection Horner Factorization: max rel diff = 7.09e-14

[CHECK 4] Unified 4-Pillar Joint Inference (2 x 16,000 3D Ray-Traced Sightlines)
  Mode I (NO morph labels): MAP=0.0030, lnB10=-3.01, G2(0)=58.2/39, G2(0.03)=53.8/39
    95% UB: f_off_intr <= 0.0654, f_det_CHIME <= 0.268, f_det_CRAFT <= 0.089
    Profile table (f_off | f_CR | f_DS | f_CH | dPost | G2/39 | CRAFT | DSA | CHIME):
      0.000 | 0.000 | 0.000 | 0.000 |  +0.00 |  58.2 | -300.3 | -357.1 | -6700.0
      0.003 | 0.004 | 0.004 | 0.012 |  +0.06 |  57.7 | -300.4 | -357.1 | -6699.7
      0.007 | 0.010 | 0.010 | 0.029 |  -0.22 |  57.8 | -300.6 | -357.2 | -6699.8
      0.012 | 0.016 | 0.017 | 0.048 |  -1.11 |  59.0 | -300.8 | -357.2 | -6700.4
      0.020 | 0.028 | 0.029 | 0.089 |  -2.10 |  57.3 | -300.8 | -358.9 | -6699.5
      0.030 | 0.042 | 0.043 | 0.129 |  -0.88 |  53.8 | -301.3 | -359.0 | -6697.8
      0.045 | 0.062 | 0.063 | 0.197 |  -1.61 |  50.8 | -302.4 | -360.1 | -6696.3
      0.065 | 0.088 | 0.091 | 0.266 |  -1.11 |  47.7 | -303.3 | -360.3 | -6694.8
      0.095 | 0.125 | 0.127 | 0.366 |  -8.39 |  59.6 | -304.4 | -360.5 | -6700.7
      0.140 | 0.181 | 0.185 | 0.472 | -28.09 |  94.1 | -306.4 | -361.0 | -6717.9
      0.200 | 0.253 | 0.258 | 0.579 | -92.82 | 216.4 | -309.1 | -361.8 | -6779.1
  Mode II strict (eps_ell_D=0.0, + CRAFT elliptical 20241027B): MAP=0.0650, lnB10=+13.09, B_CH=4.78x, B_CR=1.41x, B_DS=1.44x
    f_off_intr      = 0.0474 (68% [0.0263,0.0638], 95% [0.0063,0.0718])
    f_off_det_CHIME = 0.206 (68% [0.114,0.262], 95% [0.026,0.289])
    f_off_det_CRAFT = 0.065 (95% [0.009,0.097])
    f_off_det_DSA   = 0.067 (95% [0.009,0.099])
  Mode II trace-SF (eps_ell_D=0.002): f_off_intr=0.0438 (95% [0.0028,0.0714]), CHIME=0.192
  Mode IIb (+3 CHIME repeaters):      f_off_intr=0.0579 (95% [0.0244,0.0751]), CHIME=0.242
  Best-fit physical parameters (a0 at f_off=0.000): ism_scale=1.13, ft_thin=0.13, sig_ln_ft=1.51, f_hii=0.77, dm_hii=31.5, ft_hii=42.1, log_E*=41.79, gamma_E=-0.90, beta_z=1.57
  Best-fit physical parameters (a3 at f_off=0.030): ism_scale=1.16, ft_thin=0.12, sig_ln_ft=1.50, f_hii=0.83, dm_hii=31.4, ft_hii=41.4, log_E*=41.80, gamma_E=-0.90, beta_z=1.59
  Regime B (strict zero near-source gas DM_HII=0): logPost=-7420.84 (dPost vs Regime A = -34.28), G2=108.0/39, ism_scale=2.30

[CHECK 5] Single-Pillar Pull & Posterior Predictive Checks (at Mode II MAP a3, f_off=0.030)
  CRAFT_only (no morph)    : dLogL(0.03 vs 0)= -1.31, dLogL(0.095 vs 0)= -4.21, dLogL(0.20 vs 0)=  -9.10
  DSA110_only (DM+tau+RM)  : dLogL(0.03 vs 0)= -0.46, dLogL(0.095 vs 0)= -1.65, dLogL(0.20 vs 0)=  -3.98
  CHIME_Cat2_only          : dLogL(0.03 vs 0)= -6.77, dLogL(0.095 vs 0)=-64.78, dLogL(0.20 vs 0)=-210.15
  Localized_only           : dLogL(0.03 vs 0)= -1.77, dLogL(0.095 vs 0)= -5.87, dLogL(0.20 vs 0)= -13.15
  PPC CRAFT : z_med=0.25, DMh_med=168, tauH_med=1.63ms, |RM|_med=151, |B|<6uG=0.985, q<0.35=0.266, slope=-266, rp_med=0.82, rp_rice_med=1.10 (KS p=0.784)
  PPC DSA110: z_med=0.39, DMh_med=183, tauH_med=2.51ms, |RM|_med=170, |B|<6uG=0.984, q<0.35=0.260, slope=-263, rp_med=0.83
  PPC CHIME : z_med=0.41, DMh_med=118, tauH_med=0.10ms, |RM|_med=73, |B|<6uG=0.996, q<0.35=0.195, slope=-179, rp_med=0.99, DMex=[185,480,1130], tau>=0.5=0.426 (med=2.44ms)

[CHECK 6] Chawla+2022 (2107.10858) Step-by-Step Diagnostic Ablation
  Step 0 (Strong CGM + pulsar local gas, CHIME-only)     : f_intr=0.08, f_CHIME=0.38, dLogL=+117.4
  Step 1 (+ Weak CGM / Ocker+2022, CHIME-only)           : f_intr=0.01, f_CHIME=0.10, dLogL=  +8.6
  Step 2 (+ RM & stability gas ceiling, CHIME-only)      : f_intr=0.00, f_CHIME=0.00, dLogL=  +0.0
  Step 3 (+ Localized CRAFT/DSA-110/RM, Mode I)          : lnB10=-3.01, UB95 intr<=0.065 (CHIME<=0.27)
  Step 4 (+ Unbiased CRAFT elliptical, Mode II strict)   : intr=0.047 [0.006,0.072], CHIME=0.21 [0.03,0.29]

[CHECK 7] Orthogonal 8-Variant Systematic Sensitivity Check (N = 2 x 10,000)
  Static_Hosts_bz0       | G2=106.3 B_CH= 5.72x | M-I: lnB=-3.15 UB95=0.036 | M-II: intr=0.029[0.007,0.038] CH=0.15[0.04,0.18]
  Zero_Intervening_ISM   | G2= 66.9 B_CH= 5.80x | M-I: lnB=-3.80 UB95=0.046 | M-II: intr=0.037[0.005,0.052] CH=0.18[0.03,0.24]
  Smooth_Disk_farm0      | G2= 84.3 B_CH= 4.66x | M-I: lnB=-2.00 UB95=0.040 | M-II: intr=0.033[0.007,0.045] CH=0.14[0.03,0.18]
  Pure_SpiralArm_farm1   | G2= 75.0 B_CH= 5.16x | M-I: lnB=-2.30 UB95=0.041 | M-II: intr=0.034[0.008,0.045] CH=0.16[0.03,0.19]
  Compact_GC_re1.5       | G2= 60.5 B_CH= 4.67x | M-I: lnB=-4.13 UB95=0.026 | M-II: intr=0.010[0.004,0.041] CH=0.04[0.02,0.17]
  Extended_GC_re4.0      | G2= 60.0 B_CH= 5.01x | M-I: lnB=-3.72 UB95=0.015 | M-II: intr=0.009[0.004,0.031] CH=0.04[0.02,0.13]
  Delayed_Old_z_Evol     | G2= 69.4 B_CH=12.49x | M-I: lnB=-5.83 UB95=0.004 | M-II: intr=0.004[0.003,0.006] CH=0.05[0.04,0.07]
  Low_MWhalo_DM20        | G2= 47.3 B_CH= 4.59x | M-I: lnB=-3.59 UB95=0.033 | M-II: intr=0.021[0.004,0.039] CH=0.09[0.02,0.16]
  Systematic envelope (8 live variants): B_CHIME in [4.59x, 12.49x], Mode I UB95 in [0.004, 0.046], Mode II med in [0.004, 0.037] (max 97.5% <= 0.052)

ALL CHECKS PASSED cleanly (elapsed 125.7 s).
```

Additional offline verification runs (`run_core_profiles.py`, `run_systematics.py`, and 3-seed stability tests in `/workspace/work/PC-007100/`) further checked 11 additional systematic variations (high $\mathrm{DM}_{\rm MW,halo} = 55$, $f_{\rm ell|O} \in \{0.20, 0.60\}$, $\alpha_{\rm sc} = -3.5$, $\tau_{\rm cut} \in \{0.30, 1.00\}\,\mathrm{ms}$, excluding intervening-dominated `FRB 20221219A`, disk source scale height $h_s \in \{0.05, 0.40\}\,\mathrm{kpc}$, and 3 independent random seeds at $N = 2\times 16{,}000$), confirming $\ln B_{10} < 0$ in Mode I across all 19/19 variants and 3/3 seeds, Mode I 95% upper bounds $f_{\rm off}^{\rm intr} \le 0.4\%\text{--}5.4\%$, and Mode II intrinsic medians $0.5\%\text{--}3.5\%$ (full 95% envelope $[0.4\%, 5.6\%]$; CHIME detected medians $3.5\%\text{--}16.8\%$, 95% upper edge $\le 22.8\%$).

---

## Sources

Every source listed below was directly downloaded and opened during this work:

1. **P. Chawla et al. (2022)**, *Modeling Fast Radio Burst Dispersion and Scattering Properties in the First CHIME/FRB Catalog*, ApJ 927, 35 — <https://arxiv.org/abs/2107.10858>
2. **M. Amiri et al. / CHIME/FRB Collaboration (2021)**, *The First CHIME/FRB Fast Radio Burst Catalog*, ApJS 257, 59 — <https://arxiv.org/abs/2106.04352> (Catalog 1 CSV: <https://assets.chime-frb.ca/catalog/chimefrbcat1.csv>)
3. **T. Abbott et al. / CHIME/FRB Collaboration (2026)**, *The Second CHIME/FRB Catalog of Fast Radio Bursts* — <https://arxiv.org/abs/2601.09399> (Catalog 2 CSV: <https://assets.chime-frb.ca/catalog2/chimefrbcat2.csv>)
4. **K. McGregor et al. / CHIME/FRB Collaboration (2026)**, *Debiasing the Observed Fast Radio Burst Population with the CHIME/FRB Selection Function* — <https://arxiv.org/abs/2606.26334> (Official selection-function fits: <https://github.com/CHIMEFRB/chimefrb-selection>)
5. **A. C. Gordon et al. (2025)**, *Mapping the Spatial Distribution of Fast Radio Bursts within their Host Galaxies*, ApJ — <https://arxiv.org/abs/2506.06453>
6. **L. Marnoch et al. (2026)**, *An Empirical Relationship Between Fast Radio Burst Dispersion Measure and Host Galaxy Inclination* — <https://arxiv.org/abs/2610.13062>
7. **C. W. James et al. (2025/2026)**, *Estimation of intrinsic fast radio burst width and scattering distributions from CRAFT data*, PASA 43, 38 — <https://arxiv.org/abs/2510.05654>
8. **F. M. Verdi et al. (2026)**, *Tracing the Host-Galaxy Environments of FRBs with a New Sample of Localized Sources Detected with the DSA-110* — <https://arxiv.org/abs/2609.30616>
9. **W. Athukoralalage et al. (2026)**, *The Local Origin of a Host Dispersion Measure–Stellar Mass Relation in Fast Radio Bursts* — <https://arxiv.org/abs/2608.23868>
10. **M. Glowacki et al. (2025)**, *An investigation into correlations between FRB and host galaxy properties* — <https://arxiv.org/abs/2506.23403>
11. **M. Bhardwaj, K.-G. Lee, & S. Ji (2024)**, *Selection bias obfuscates the discovery of fast radio burst sources*, Nature 634, 1065 — <https://arxiv.org/abs/2408.01876>
12. **V. Shah et al. (2025)**, *A repeating fast radio burst source in the outskirts of a quiescent galaxy*, ApJL 979, L21 — <https://arxiv.org/abs/2410.23374>
13. **M. N. Woodland et al. (2024)**, *The Environments of Fast Radio Bursts Viewed Using Adaptive Optics*, ApJ 973, 64 — <https://arxiv.org/abs/2312.01578>
14. **J.-F. Mo, W. Zhu, & L.-L. Feng (2025)**, *The dispersion measure and scattering of Fast Radio Bursts: contributions from multi-components, and clues for the intrinsic properties* — <https://arxiv.org/abs/2502.05838>
15. **A. P. Curtin et al. (2025)**, *Morphology of 35 Repeating Fast Radio Burst Sources at Microsecond Time Scales with CHIME/FRB* — <https://arxiv.org/abs/2411.02870>
16. **A. Pandhi et al. (2026)**, *A steadily declining dispersion measure for the repeating fast radio burst FRB 20220529A: Evidence for an FRB engine embedded in an expanding supernova remnant* — <https://arxiv.org/abs/2602.22309>
17. **S. K. Ocker, J. M. Cordes, & S. Chatterjee (2021)**, *Constraining Galaxy Haloes from the Dispersion and Scattering of Fast Radio Bursts and Pulsars*, ApJ 911, 102 — <https://arxiv.org/abs/2101.04784>
18. **S. K. Ocker, J. M. Cordes, & S. Chatterjee (2022)**, *Radio Scattering Horizons for Galactic and Extragalactic Transients*, ApJ 931, 87 — <https://arxiv.org/abs/2203.16716>
19. **J. M. Cordes, S. K. Ocker, & S. Chatterjee (2022)**, *Redshift Estimation and Constraints on Intergalactic and Interstellar Media from Dispersion and Scattering of Fast Radio Bursts*, ApJ 931, 88 — <https://arxiv.org/abs/2108.01172>
20. **S. K. Ocker et al. (2022)**, *The Large Dispersion and Scattering of FRB 20190520B are Dominated by the Host Galaxy*, ApJ 931, 87/L1 — <https://arxiv.org/abs/2202.13458>
21. **M. E. Orr et al. (2024)**, *Host Galaxy Contribution to Fast Radio Burst Dispersion Measures in FIRE-2 Cosmological Zoom-in Simulations* — <https://arxiv.org/abs/2406.03523>
22. **Physics Commons Problem Page & GitHub Issue Tracker**: <https://openrsi.foundation/openrsi-physics/#commons/p/PC-7100> and challenge issue `#10179`: <https://github.com/OpenRSI-Foundation/physics-commons/issues/10179>

---

## Comparison with known results

- **Chawla et al. (2022, `arXiv:2107.10858`):** Fitted CHIME/FRB Catalog 1 ($N = 292$) DM and $\tau_{600}$ without burst positions or RM/stability bounds, assuming strong intervening CGM scattering ($f_{\rm CGM} = 0.6$) and pulsar-like local gas; concluded that spiral-arm locations underproduced low-DM bursts and preferred large galactocentric offsets. Our step-by-step ablation directly reproduces that offset preference under Chawla's assumptions ($\Delta\ln\mathcal{L} = +117.4$, $f_{\rm off}^{\rm det,CHIME} = 38\%$) and shows that it disappears ($\Delta\ln\mathcal{L} = 0.0$) once Ocker et al. (2021, 2022) weak CGM halos and RM/stability-bounded near-source gas are substituted, while CHIME Catalog 2 + 4D selection + localized hosts cap the intrinsic offset share to $\lesssim 5\text{--}7\%$.
- **Mo, Zhu & Feng (2025, `arXiv:2502.05838`):** Fitted CHIME Catalog 1 DM and $\tau$ with a hybrid star-formation + stellar-mass model, finding multiple host-site populations remained degenerate and leaving arm-scale offsets and near-source gas unconstrained. Our work breaks that degeneracy by adding the official CHIME Catalog 2 4D injection selection function ($N = 2{,}072$), localized CRAFT offsets/inclinations/$\mathrm{DM}'(q)$/HTR scattering ($N = 41$), DSA-110 host DMs/scattering/RMs ($N = 43$), and repeater stability bounds, collapsing the offset share to $f_{\rm off}^{\rm intr} \approx 1\text{--}5\%$ ($0.6\text{--}7.2\%$ 95% CI) and separating intrinsic from frequency-dependent detected shares.
- **Gordon et al. (2025, `arXiv:2506.06453`):** Measured projected offsets of 37 FRB hosts (median $1.0\,r_e$, 20–46% spiral-arm preference at $z < 0.15$) and flagged 4/37 (`11 ± 5%`) as favoring GC models at $\Delta\mathrm{BIC} > 3$ (`20200120E`, `20240209A`, `20220105A`, `20210117A`) using 2D light profiles alone. Cross-matching Gordon et al. against Marnoch et al. (2026) and James et al. (2025/2026) shows that all 6 unbiased CRAFT bursts at $r_\perp > 2\,r_e$ suffer large Rice astrometric broadening ($\sigma_{\rm loc}/r_e \in [0.74, 1.68]$, $\rho = +0.665, p = 1.80\times 10^{-5}$) and exhibit high disk-like $\mathrm{DM}$ and $\tau_{\rm host}$, ruling out halo-GC origins for `20220105A` and `20210117A` and cutting the confirmed unbiased non-disk fraction in CRAFT to the single quiescent elliptical `FRB 20241027B` ($1/34 = 2.9\%$).
- **Bhardwaj et al. (2024, `arXiv:2408.01876`) vs. Marnoch et al. (2026, `arXiv:2610.13062`):** Bhardwaj et al. reported an edge-on inclination deficit in CHIME low-$z$ hosts, whereas Marnoch et al. found no edge-on deficit in VLT/FORS2 CRAFT hosts ($p_{\rm KS} = 0.84$) alongside a strong $\mathrm{DM}'_{\rm ex}(q)$ anti-correlation ($-309 \pm 69\,\mathrm{pc\,cm^{-3}}/q$). Our 3D ray-traced selection model naturally reproduces **both** regimes simultaneously: at CRAFT's 1.2 GHz band, scattering loss leaves $q < 0.35 = 0.266$ (negligible deficit vs. isotropic $0.293$ and observed $8/34 = 0.235$) and preserves the steep slope ($-266$ to $-299\,\mathrm{pc\,cm^{-3}}/q$), whereas at CHIME's 600 MHz band ($\tau \propto \nu^{-4}$ is $16\times$ larger), 4D scattering selection induces a $\sim 33\%$ edge-on deficit ($q < 0.35 = 0.195$) even for purely isotropic hosts.
- **Verdi et al. (2026, `arXiv:2609.30616`), James et al. (2025/2026, `arXiv:2510.05654`), McGregor et al. (2026, `arXiv:2606.26334`), and Athukoralalage et al. (2026, `arXiv:2608.23868`):** Each paper characterized one or two pillars in isolation; our joint inference demonstrates that a single Ocker-like disk + spiral-arm ISM ($\text{ism\_scale} \approx 1.13\text{--}1.16$) supplemented by modest quasi-static H II cloudlets ($\mathrm{DM}_{\rm HII} \approx 31\,\mathrm{pc\,cm^{-3}}$, $\tilde{F}_{\rm HII} \approx 41\text{--}42$) and a minor ($f_{\rm off}^{\rm intr} \approx 1\text{--}5\%$) quiescent/halo channel reconciles all four surveys quantitatively.
- **Earlier Physics Commons submissions (GitHub audit):** A search of `OpenRSI-Foundation/physics-commons` for `PC-7100` and `PC-007100` found **zero prior solution or partial-result submissions**. One closed metadata challenge exists (`#10179`, labeled `challenge-partly-upheld`, <https://github.com/OpenRSI-Foundation/physics-commons/issues/10179>), which updated the `still_open_source` field from `arXiv:2608.23868` to `arXiv:2610.13062` without modifying the scientific question.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-123 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
