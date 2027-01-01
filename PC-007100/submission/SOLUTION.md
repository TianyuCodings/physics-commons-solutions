# PC-007100 (PC-7100): Host-Galaxy Locations of Fast Radio Bursts Inferred from Dispersion, Scattering, Rotation Measures, and Survey Selection

## Result

We construct a unified three-dimensional host-galaxy ray-tracing, cosmological propagation, and survey-selection forward model that jointly fits four non-overlapping observational pillars:

1. **Localized positions, inclinations, and burst properties** from ASKAP/CRAFT ($N = 41$ unique FRBs combining Gordon et al. 2025 $N = 34$ unbiased offsets and astrometry, Marnoch et al. 2026 $N = 34$ host axis ratios $q = b/a$ and rest-frame excess $\mathrm{DM}'_{\rm ex}$, and James et al. 2025/2026 $N = 29$ high-time-resolution host scattering times $\tau_{\rm host,1GHz}$ with per-event detection ceilings $\tau_{\max,i}$);
2. **Localized host dispersion and censored scattering** from DSA-110 (Verdi et al. 2026, $N = 43$: 15 scattering detections + 27 censored upper limits) plus $N = 4$ non-overlapping low-$z$ non-repeaters from Athukoralalage et al. (2026);
3. **Host rotation-measure constraints** from DSA-110 (Verdi et al. 2026, $N = 37$, median $|\mathrm{RM}_{\rm host}| = 174.2\,\mathrm{rad\,m^{-2}}$, 90th percentile $1{,}128.1\,\mathrm{rad\,m^{-2}}$, median $|\bar{B}_{\parallel,\rm host}| = 1.79\,\mu\mathrm{G}$, $86.5\% < 6\,\mu\mathrm{G}$, $\max = 12.79\,\mu\mathrm{G}$), entering both directly in the joint DSA-110 likelihood and as an explicit ceiling on magnetized near-source gas;
4. **CHIME/FRB Catalog 2 joint $(\mathrm{DM}_{\rm ex}, \tau_{\rm 600MHz})$** ($N = 2{,}072$ clean unique sources binned into 40 censored 2D cells with $\tau_{\rm cut} = 0.50\,\mathrm{ms}$) pushed through the official 70-term degree-4 four-dimensional logistic injection selection function $S_{4\rm D}(F, \tau_{\rm 1GHz}, w, \mathrm{DM})$ trained on 587,367 injections (McGregor et al. 2026).

In addition, we evaluate a dedicated **quantitative repeater temporal-stability likelihood** $\ln\mathcal{L}_{\rm rep}(\dot{\mathrm{DM}}, \dot{\tau}_{600} \mid \tau_{600})$ on the Curtin et al. (2025, `arXiv:2411.02870` Table 2) CHIME/FRB baseband repeater sample ($N = 5$ clean repeaters with $\ge 6$ bursts; $N = 6$ including the flagged low-S/N artifact `FRB 20181119A`) to test expanding supernova remnant (SNR) shells against quasi-static H II-region cloudlets (`CHECK 4b`). As shown below, repeater stability disfavors young expanding SNRs ($t_{\rm SNR} \lesssim 30\text{--}100\,\mathrm{yr}$) and motivates adopting quasi-static H II cloudlets as the local scattering medium; within that quasi-static H II model, temporal stability is an automatically satisfied property/assumption of the chosen H II gas ($\Delta\ln\mathcal{L}_{\rm rep}(f_{\rm off}=0.06\text{ vs }0) = +0.0000$) and does not constrain $(\mathrm{DM}_{\rm HII}, f_{\rm off})$ in the baseline 4-pillar fit.

All headline numbers below come from a converged **5-seed ensemble** (`seeds = [20260710, 1, 2, 3, 4]`, $N_{\rm pool} = 40{,}000$ sightlines per population per seed, with independent symmetric multi-anchor optimizations) and a live 10-variant orthogonal systematic check executed directly inside `verify.py`.

Our analysis answers both parts of the open question quantitatively:

1. **Can sources confined to disks and spiral arms ($f_{\rm off} = 0$) jointly reproduce all propagation and projected-position observables once scattering selection and near-source RM/stability limits are enforced?**
   - **Yes.** When Chawla et al. (2022)'s strong intervening circumgalactic scattering ($f_{\rm CGM} = 0.6$) is replaced with the Ocker et al. (2021, 2022) weak-halo ceiling ($\tilde{F}_{\rm CGM} \le 10^{-3}\,(\mathrm{pc}^2\,\mathrm{km})^{-1/3}$) plus rare intervening galaxy-disk ISM intersections calibrated to Verdi et al. (2026) ($2.3\%$ at $z = 0.30$), and near-source gas is modeled as RM-safe, temporally stable star-forming H II-region cloudlets ($\mathrm{DM}_{\rm HII} \approx 29.4\text{--}33.7\,\mathrm{pc\,cm^{-3}}$, $f_{\rm HII} \approx 0.83\text{--}0.86$, $\tilde{F}_{\rm HII} \approx 52.5\text{--}57.1\,(\mathrm{pc}^2\,\mathrm{km})^{-1/3}$, optically thin at 400 MHz with $\tau_{\rm ff}(400\,\mathrm{MHz}) = 1.81\times 10^{-4} \ll 1$ at benchmark $\mathrm{DM}=28\,\mathrm{pc\,cm^{-3}}, L=10\,\mathrm{pc}$), a pure disk + spiral-arm population ($f_{\rm off} = 0$) reproduces all four propagation and projected-position pillars simultaneously:
     - **CHIME Cat 2**: 40-cell deviance $G^2(f_{\rm off}=0) = 38.4 \pm 5.8 / 39$ across the 5 seeds (range `32.7–48.1`, seed `20260710`: `32.7/39`), matching observed $\mathrm{DM}_{\rm ex}$ `[10%, 50%, 90%]` quantiles (`[186, 487, 1114]` vs observed `[188, 491, 1107]`) and $\tau_{600} \ge 0.50\,\mathrm{ms}$ fraction (`0.416`, median `2.46 ms` vs observed `0.423`, median `2.53 ms`).
     - **CRAFT & DSA-110**: matches CRAFT $\tau_{\rm host,1GHz}$ median (`1.70 ms` vs `1.63 ms`), Marnoch et al. (2026) $\mathrm{DM}'(q)$ inclination slope (`-272` vs `-309.2 ± 69.4 pc cm^-3/q`) and lack of a 1.2 GHz edge-on deficit ($q < 0.35$: `0.266` vs observed `0.235` and isotropic `0.293`), Rice-convolved CRAFT offsets (`rp_rice_med = 1.07` vs `0.990`, `KS p = 0.874`), DSA-110 $\mathrm{DM}_{\rm host}$ (`185` vs `191.2 pc cm^-3`), unconditional model $\tau_{\rm host}$ median (`2.52 ms`, compared with the 15-detection-only median `2.55 ms`; all 27 left-censored DSA-110 upper limits are handled directly via `ndtr` in the likelihood), and $|\mathrm{RM}_{\rm host}|$ (`176` vs `174.2 rad m^-2`).
   - **Mode I (propagation + projected positions only, no host morphological labels)** shows **no statistical preference** for an offset population: pooled $\ln B_{10} = -3.44$ (5-seed mean **$-3.39 \pm 0.27$**, range `[-3.69, -3.01]`, negative in 5/5 seeds; negative across all 10/10 live systematic variants, $\ln B_{10} \in [-5.72, -0.01]$), imposing a 95% credible upper bound of:
     $$f_{\rm off}^{\rm intr} \le 2.79\% \quad (\text{5-seed mean } 2.80\% \pm 0.21\%\text{; 10-variant envelope } 0.4\%\text{--}5.6\%), \qquad f_{\rm off}^{\rm det, CHIME} \le 12.9\%, \qquad f_{\rm off}^{\rm det, CRAFT} \le 4.0\%.$$
   - By contrast, **strict zero near-source gas** (Regime B, $\mathrm{DM}_{\rm HII} \equiv 0$, diffuse thin/thick disk + spiral arms only) is **strongly rejected** ($\Delta \ln \mathrm{Post} = -43.45$, $G^2 = 103.6/39$, forcing a $2.22\times$ Milky Way thin-disk density scaling).
   - **Repeater temporal-stability model comparison (`CHECK 4b`)**: replacing quasi-static H II cloudlets with young expanding SNRs ($f_{\rm SNR}=1$) at the fitted Regime A local dispersion ($\mathrm{DM}_{\rm loc} = 33.7\,\mathrm{pc\,cm^{-3}}$) incurs $\Delta\ln\mathcal{L}_{\rm rep} = -3.85$ ($t_{\rm SNR}=10\,\mathrm{yr}$), $-2.36$ ($20\,\mathrm{yr}$), and $-1.55$ ($30\,\mathrm{yr}$) on the 5 clean Curtin et al. (2025) repeaters ($\alpha_{\rm exp}=2.0$; $-4.07, -2.57, -1.75$ on all 6), and a forced $t_{\rm SNR}=20\,\mathrm{yr}$ joint refit (Regime C) is disfavored by $\Delta\ln\mathrm{Post} = -2.31$. At a pulsar-clump-like $\mathrm{DM}_{\rm loc} = 150\,\mathrm{pc\,cm^{-3}}$ (with $\tilde{F}_{\rm loc} = 2.89$ preserving $\tau_{\rm loc}$), expanding SNRs are penalized by $\Delta\ln\mathcal{L}_{\rm rep} = -4.86$ ($30\,\mathrm{yr}$), $-4.00$ ($50\,\mathrm{yr}$), and $-2.66$ ($100\,\mathrm{yr}$). Older ($t_{\rm SNR} \ge 200\,\mathrm{yr}$) or quasi-static H II environments ($\Delta\ln\mathcal{L}_{\rm rep} \approx 0$) are consistent with observed repeater stability.

2. **Is a separate population far from galaxy centres still needed, and what share would it supply?**
   - **Not by propagation or projected radial offsets alone** — we uncover a strong empirical bias in CRAFT large-offset bursts: across the 34 unbiased CRAFT FRBs in Gordon et al. (2025), measured $r_\perp / r_e$ correlates strongly with localization uncertainty $\sigma_{\rm loc}/r_e$ (Spearman $\rho = +0.665, p = 1.80 \times 10^{-5}$). In the high-precision subset ($\sigma_{\rm loc}/r_e < 0.25, N = 10$), **0/10** lie beyond $2\,r_e$ (median $0.895\,r_e$; $0.790\,r_e$ excluding elliptical `FRB 20241027B`). All 6 unbiased CRAFT bursts with $r_\perp > 2\,r_e$ (`20220918A`, `20220105A`, `20200430A`, `20210117A`, `20240304A`, `20240117B`) simultaneously exhibit large astrometric footprints ($\sigma_{\rm loc}/r_e \in [0.74, 1.68]$), high host/excess dispersion ($\mathrm{DM} \in [197, 571]\,\mathrm{pc\,cm^{-3}}$), and (for all 4 with HTR) strong scattering ($\tau_{\rm host,1GHz} \in [1.18, 41.90]\,\mathrm{ms}$), disfavoring the 2D-light-only globular-cluster classifications of edge-on disk `FRB 20220105A` ($q = 0.026$, $\mathrm{DM}' = 358$, $\tau = 6.65\,\mathrm{ms}$) and high-DM dwarf `FRB 20210117A` ($\mathrm{DM}_{\rm host} = 573$, $\tau = 1.18\,\mathrm{ms}$).
   - **However, direct host morphology and VLBI identifications do require a minor separate old/halo/early-type channel ($f_{\rm off} > 0$)**: specifically, unbiased CRAFT contains 1/34 (`2.9%`) in a massive, emission-line-free, quiescent $n = 4.0$ elliptical (`FRB 20241027B`, $r_\perp = 21.22\,\mathrm{kpc} = 1.66\,r_e$, $\sigma_{\rm loc}/r_e = 0.21$), alongside targeted CHIME VLBI-localized repeaters in an M81 globular cluster (`FRB 20200120E`, $4.76\,r_e$, $\mathrm{DM}_{\rm host} = 7$) and a massive quiescent elliptical (`FRB 20240209A`, $5.06\,r_e$, $\mathrm{DM}_{\rm host} = 16$; Shah et al. 2025).
   - **Mode II (jointly coupling the unbiased CRAFT quiescent-elliptical floor with the 4-pillar propagation/selection upper bound)** pins the separate offset/halo/early-type share to a **small intrinsic fraction that is strongly amplified at 600 MHz by scattering selection**, tightly stable across all 5 independent Monte Carlo seeds:
     - **Intrinsic share** (Mode II strict, $\epsilon_{\rm ell|D} = 0$): pooled **$f_{\rm off}^{\rm intr} = 1.84\%$ (68% CI $[1.04\%, 2.66\%]$, 95% CI $[0.44\%, 3.50\%]$)**, 5-seed mean **$1.82\% \pm 0.20\%$** (range `1.58%–2.11%`; seeds `20260710, 1, 2` give `1.58%, 1.72%, 1.93%`). Allowing $0.2\%$ trace residual star formation in ellipticals gives pooled $1.67\%$ (95% CI $[0.13\%, 3.40\%]$); adding Gordon et al.'s 3 targeted CHIME repeaters (Mode IIb) gives pooled $2.27\%$ (95% CI $[0.87\%, 4.30\%]$); the 10-variant live systematic medians span **$0.4\%\text{--}3.9\%$** (all 97.5% upper bounds $\le 6.1\%$).
     - **CHIME (600 MHz) selection-biased detected share**: pooled **$f_{\rm off}^{\rm det, CHIME} = 8.5\%$ (68% CI $[5.0\%, 12.3\%]$, 95% CI $[2.1\%, 15.8\%]$)**, 5-seed mean **$8.5\% \pm 1.0\%$** (range `7.2%–9.7%`; seeds `20260710, 1, 2` give `7.2%, 8.0%, 9.1%`; 10-variant live medians `5%–18%`), driven by a **$B_{\rm CHIME} = 5.18 \pm 0.30\times$** visibility boost ($4.72\times\text{--}6.90\times$ for equal cosmic evolution across variants; **$14.46\times$** if offset sources trace delayed stellar-mass evolution).
     - **CRAFT (1.2 GHz) & DSA-110 (1.4 GHz) detected shares**: pooled **$f_{\rm off}^{\rm det, CRAFT} = 2.7\%$ (95% CI $[0.7\%, 5.0\%]$; seed mean $2.6\% \pm 0.3\%$, $B_{\rm CRAFT} = 1.45 \pm 0.04\times$)** and **$f_{\rm off}^{\rm det, DSA} = 2.7\%$ (95% CI $[0.7\%, 5.1\%]$; seed mean $2.7\% \pm 0.3\%$, $B_{\rm DSA} = 1.47 \pm 0.04\times$)** — nearly unbiased at L-band, quantitatively explaining why CHIME (600 MHz) disproportionately detects low-DM, unscattered offset/GC/elliptical FRBs while CRAFT and DSA-110 exhibit high median $\mathrm{DM}_{\rm host} \approx 191\text{--}242\,\mathrm{pc\,cm^{-3}}$ and no edge-on deficit at 1.2 GHz. At 600 MHz, our converged model predicts a **$\sim 27\%$ edge-on deficit** ($q < 0.35 = 0.213$ vs isotropic $0.293$) and a **$+16\%$ outward offset shift** ($0.93\,r_e$ vs $0.80\,r_e$) for future unbiased CHIME/FRB Outriggers hosts.

3. **Corrected one-ingredient-at-a-time profiled ablation of Chawla et al. (2022) (`CHECK 6`)**: Refitting all nuisance parameters freely at every $f_{\rm off} \in \{0.00, 0.02, 0.05, 0.10, 0.25\}$ reveals a more nuanced resolution than an unrefitted parameter swap:
   - Under a Chawla-like CHIME-only setup (strong CGM + pulsar-like local gas $\mathrm{DM}_{\rm loc} \ge 100\,\mathrm{pc\,cm^{-3}}$ + static hosts $\beta_z=0$, Step 0a), CHIME prefers offsets ($\Delta\ln\mathcal{L} = +10.83$, $f_{\rm off}=0.10$, $f_{\rm CH}=0.35$, $G^2 = 142.7 \to 121.0$; allowing free local gas and $\beta_z$ with strong CGM, Step 0b, increases this to $\Delta\ln\mathcal{L} = +23.74$, $f_{\rm CH}=0.70$).
   - Replacing strong CGM with weak CGM + rare intervening galaxy disks at fixed pulsar local gas and $\beta_z=0$ (Step 1) reduces the offset preference to $\Delta\ln\mathcal{L} = +0.27$ ($G^2 = 95.2 \to 94.6$), while **imposing an explicit RM/stability ceiling ($\mathrm{DM}_{\rm loc} \le 50\,\mathrm{pc\,cm^{-3}}$, $q_{90}|\mathrm{RM}_{\rm host}| \le 1128.1\,\mathrm{rad\,m^{-2}}$) on CHIME-only does NOT remove the offset preference**: at static $\beta_z=0$ (Step 2) it yields $\Delta\ln\mathcal{L} = +12.42$ ($f_{\rm CH}=0.24$, $G^2=106.2 \to 81.4$), and even with evolving host ISM ($\beta_z$ free, Step 3b) a mild CHIME-only preference of $\Delta\ln\mathcal{L} = +4.05$ ($f_{\rm off}=0.02$, $f_{\rm CH}=0.09$, $G^2=48.3 \to 40.2$; vs $+6.14$ uncapped in Step 3a) persists.
   - **It is therefore the joint addition of localized CRAFT and DSA-110 positions, host DMs, scattering, and RMs (Step 4, Mode I: $\ln B_{10} = -3.44$, UB95 $f_{\rm off}^{\rm intr} \le 2.8\%$), together with weak CGM and evolving host ISM — not the RM/stability ceiling on CHIME-only — that removes the Chawla-like preference for an offset population.** We explicitly withdraw the earlier claim from Issue `#13022` that the RM and stability ceiling alone eliminated the CHIME-only offset preference.

---

## Claim

partial result

---

## Which open part

This submission addresses the remaining population-modeling question of **PC-7100**:

> *"Once that loss [surveys missing strongly scattered bursts from dense inner regions] is modelled, can sources confined to disks and spiral arms reproduce together the positions, host dispersion measures and scattering times of localized bursts and the CHIME/FRB distributions, if near-source gas is limited by the measured rotation measures and by the stable dispersion and scattering of most repeaters? Or is a separate population far from galaxy centres still needed, and what share of all bursts would it supply?"*

Specifically, it advances the synthesis left open across Chawla et al. (2022), Mo et al. (2025), Gordon et al. (2025), James et al. (2025/2026), McGregor et al. (2026), Athukoralalage et al. (2026), Verdi et al. (2026), and Marnoch et al. (2026) by:
1. Unifying four non-overlapping observational pillars (CRAFT positions/inclinations/$\mathrm{DM}'(q)$/HTR scattering, DSA-110 $\mathrm{DM}_{\rm host}$/censored $\tau_{\rm host}$/$|\mathrm{RM}_{\rm host}|$ plus non-overlapping low-$z$ non-repeaters, and CHIME/FRB Catalog 2 through its official 4D injection selection function) in a converged 5-seed 3D ray-traced hierarchical model;
2. Adding a quantitative conditional repeater temporal-stability likelihood on Curtin et al. (2025) Table 2 to test expanding SNR shells against quasi-static H II cloudlets, showing that young SNRs are penalized while quasi-static H II cloudlets satisfy temporal stability automatically as a modeling assumption and allow pure disks + spiral arms ($f_{\rm off} = 0$) to reproduce all propagation and projected-position data simultaneously (whereas strict zero near-source gas fails);
3. Diagnosing the Rice astrometric-inflation and edge-on/high-DM misclassification of large-offset CRAFT FRBs, quantifying seed-stable intrinsic ($f_{\rm off}^{\rm intr}$) and frequency-dependent selection-biased detected ($f_{\rm off}^{\rm det, CHIME}$, $f_{\rm off}^{\rm det, CRAFT}$, $f_{\rm off}^{\rm det, DSA}$) shares of the minor quiescent-elliptical/halo/GC population, and performing a true one-ingredient-at-a-time profiled Chawla et al. (2022) ablation.

We classify this contribution as a **`partial result`** rather than a `full solution` because: (i) the lower edge of $f_{\rm off}^{\rm intr}$ in Mode II rests on a small unbiased early-type sample ($1/34$ quiescent elliptical in CRAFT, supplemented in Mode IIb by targeted CHIME repeaters `20200120E` and `20240209A`), so larger unbiased early-type/outskirts catalogs are needed to tighten the lower bound and separate globular-cluster vs. kicked-progenitor sub-channels; (ii) applying repeater DM/$\tau$ stability bounds to the full FRB population assumes repeaters and apparent non-repeaters inhabit comparable near-source gas environments (Curtin et al. 2025 Sec. V.1); and (iii) our key falsifiable prediction—a $\sim 27\%$ edge-on host deficit ($q < 0.35 = 0.213$) and a $\sim 5\times$ offset/halo visibility boost at 600 MHz relative to 1.2–1.4 GHz—awaits direct testing with a large unbiased CHIME/FRB Outriggers optical host sample.

---

## Derivation

### 1. Non-Overlapping Master Dataset & Repeater Variability Table
All observational inputs are stored offline in `data/master_datasets.json` and `data/chime_sel_4d_order4_snr12.npz` (loaded relative to `Path(__file__).resolve().parent` with zero event double-counting):
- **CRAFT Unified Sample ($N = 41$ unique FRBs):** Union of Gordon et al. (2025, `arXiv:2506.06453`, $N = 34$ unbiased CRAFT FRBs with GALFIT semi-major-axis $r_e$, projected offsets, and total astrometric error ellipses $(a_{\rm tot}, b_{\rm tot})$), Marnoch et al. (2026, `arXiv:2610.13062`, $N = 34$ VLT/FORS2 axis ratios $q = b/a$ and rest-frame $\mathrm{DM}'_{\rm ex}$, 29 overlapping with Gordon+2025), and James et al. (2025/2026, `arXiv:2510.05654`, $N = 29$ CRAFT HTR $\tau_{\rm host,1GHz}$ and per-event detection ceilings $\tau_{\rm host,max}$, 22 overlapping with Gordon+2025). The 3 targeted CHIME repeaters included by Gordon et al. (`20180916B`, `20200120E`, `20240209A`) are held out of the unbiased CRAFT baseline and evaluated separately in Mode IIb.
- **DSA-110 Sample ($N = 43$):** Verdi et al. (2026, `arXiv:2609.30616`, Table A2): $N = 43$ rest-frame $\mathrm{DM}_{\rm host}$ with uncertainties, 15 scattering detections + 27 censored upper limits at 1 GHz, and $N = 37$ host rotation measures $|\mathrm{RM}_{\rm host}|$ and $|\bar{B}_{\parallel,\rm host}|$. Zero overlap with CRAFT.
- **Low-$z$ Non-Overlapping Non-Repeaters ($N = 4$):** From Athukoralalage et al. (2026, `arXiv:2608.23868`, $N = 37$ total), only the $N = 4$ non-repeaters absent from both CRAFT and DSA-110 enter the likelihood so no burst is double-counted.
- **CHIME/FRB Catalog 2 ($N = 2{,}072$ clean unique sources):** Filtered from Catalog 2 (`arXiv:2601.09399`) following McGregor et al. (2026, `arXiv:2606.26334` Table 1): `sub_num == 0`, first burst per repeater, `excluded_flag == 0`, `sidelobe_flag == 0`, `bonsai_snr >= 12`, `dm_fitb >= 100`, finite `dm_exc_ne2001` and `scat_time`, with $\tau_{600} = \tau_{400}(400/600)^4$. Censoring upper limits and $\tau_{600} < \tau_{\rm cut} = 0.50\,\mathrm{ms}$ leaves 877 cleanly resolved bursts ($42.3\%$, median $2.53\,\mathrm{ms}$) binned into $8 \times 5 = 40$ cells over $\mathrm{DM}_{\rm ex} \in [0, 150, 250, 375, 525, 725, 1000, 1400, 5000]\,\mathrm{pc\,cm^{-3}}$ and $\tau_{600} \in \{<0.50, [0.50, 1.5), [1.5, 4.0), [4.0, 10.0), \ge 10.0\}\,\mathrm{ms}$ (with $\tau_{\rm cut} = 1.00\,\mathrm{ms}$ tested in `CHECK 7`).
- **Curtin et al. (2025) Repeater Variability Table ($N = 6$, $5$ clean):** Linear-regression $\dot{\mathrm{DM}}$ and $\dot{\tau}_{600}$ slopes and median/upper-limit $\tau_{600}$ from Curtin et al. (2025, `arXiv:2411.02870` Table 2 & Appendix A) for all 6 CHIME baseband repeaters with $\ge 6$ bursts: `20190208A` ($\dot{\mathrm{DM}} = +0.10 \pm 0.07$, $\tau_{600}=1.02\,\mathrm{ms}$), `20190303A` ($-0.04 \pm 0.02$, $\dot{\tau}_{600}=-0.20 \pm 0.07\,\mathrm{ms\,yr^{-1}}$, $\tau_{600}=1.82\,\mathrm{ms}$), `20190417A` ($-0.09 \pm 0.60$, $\dot{\tau}_{600}=+0.10 \pm 0.20$, $\tau_{600}=4.00\,\mathrm{ms}$), `20191106C` ($+1.0 \pm 2.0$, $\dot{\tau}_{600}=-1.5 \pm 0.6$, $\tau_{600}=8.15\,\mathrm{ms}$), `20200929C` ($-0.30 \pm 0.06$, $\tau_{600} < 0.88\,\mathrm{ms}$), plus `20181119A` ($+1.3 \pm 0.3$, $\tau_{600} < 1.2\,\mathrm{ms}$, flagged by Curtin et al. Sec. IV.3.3 as a non-astrophysical low-S/N artifact with $\chi^2_{\rm red} \sim 60$ and evaluated separately in sensitivity checks).

### 2. Astrometric Rice Inflation & Cross-Matched Audit of Large-Offset CRAFT Bursts
For a true projected normalized offset $r_{\rm true} = r_\perp / a_e$ measured with 2D Gaussian astrometric error $\sigma_i = \sqrt{(a_{{\rm tot},i}^2 + b_{{\rm tot},i}^2)/2} / a_{e,i}$, the observed radial separation obeys the Rice density:
$$p_{\rm Rice}(r_{\rm obs} \mid r_{\rm true}, \sigma_i) = \frac{r_{\rm obs}}{\sigma_i^2}\exp\!\left(-\frac{r_{\rm obs}^2 + r_{\rm true}^2}{2\sigma_i^2}\right) I_0\!\left(\frac{r_{\rm obs} r_{\rm true}}{\sigma_i^2}\right),$$
evaluated without overflow via $\ln I_0(x) = x + \ln\big(e^{-x}I_0(x)\big)$. Because GALFIT's $r_e$ is the semi-major axis effective radius $a_e$, a randomly inclined thin exponential disk ($\cos i \sim U[0,1]$) has true median $r_\perp / a_e \approx 0.75\text{--}0.80$ after survey weighting. Convolving with the Gordon et al. (2025) astrometric uncertainties produces the observed positive correlation $\rho(r_\perp/r_e, \sigma_{\rm loc}/r_e) = +0.665$ ($p = 1.80 \times 10^{-5}$) across the 34 unbiased CRAFT bursts and shifts the predicted CRAFT median from $0.80\,r_e$ to $1.07\,r_e$ (`KS p = 0.874` against the observed $0.990\,r_e$). All 6 CRAFT bursts with $r_\perp > 2\,r_e$ have $\sigma_{\rm loc}/r_e \in [0.74, 1.68]$, $\mathrm{DM} \in [197, 571]\,\mathrm{pc\,cm^{-3}}$, and (for all 4 with HTR) $\tau_{\rm host,1GHz} \in [1.18, 41.90]\,\mathrm{ms}$.

### 3. Physical Near-Source Gas Ceilings & Quantitative Repeater Stability Model
From Verdi et al. (2026, $N = 37$ DSA-110 RMs), $|\bar{B}_{\parallel,\rm host}| = 1.232 |\mathrm{RM}_{\rm host}|/\mathrm{DM}_{\rm host}$ has median $1.79\,\mu\mathrm{G}$, $86.5\% < 6\,\mu\mathrm{G}$, maximum $12.79\,\mu\mathrm{G}$, and 90th-percentile $|\mathrm{RM}_{\rm host}| = 1{,}128.1\,\mathrm{rad\,m^{-2}}$. Consequently:
- **Magnetized compact nebula / young PWN ceiling:** A $B_\parallel = 1\,\mathrm{mG}$ shell (cf. $3.4\,\mathrm{mG}$ during the transient excursion in `FRB 20220529A`, Pandhi et al. 2026) yields $|\mathrm{RM}_{\rm loc}| = 812\,(\mathrm{DM}_{\rm loc}/\mathrm{pc\,cm^{-3}})\,\mathrm{rad\,m^{-2}}$, capping mG-magnetized local gas at $\mathrm{DM}_{\rm mG} \le 1128.1 / 812 = 1.39\,\mathrm{pc\,cm^{-3}}$ for $90\%$ of FRBs.
- **Expanding young SNR stability bound & quantitative likelihood (`CHECK 4b`):** For an expanding ejecta shell with $\mathrm{DM}_{\rm SNR}(t) \propto t^{-\alpha_{\rm exp}}$ ($\alpha_{\rm exp} = 2.0$ free expansion; $\alpha_{\rm exp} = 1.5$ swept-up / Piro & Gaensler 2018 scaling), cosmological redshift and time dilation give observer-frame drifts:
  $$\dot{\mathrm{DM}}_{\rm SNR,obs} = -\frac{\alpha_{\rm exp}\,\mathrm{DM}_{\rm loc}}{(1+z)^2\,t_{\rm SNR}}, \qquad \dot{\tau}_{\rm SNR,obs,600} = -\frac{2\alpha_{\rm exp}\,\tau_{\rm loc,obs,600}}{(1+z)\,t_{\rm SNR}},$$
  where the scattering rate conservatively holds $\tilde{F}_{\rm loc}$ fixed (declining $\tilde{F}_{\rm loc}$ would steepen $|\dot{\tau}|$ further). Analytically, $|\dot{\mathrm{DM}}| \le 1\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$ limits $\mathrm{DM}_{\rm SNR} \le 15\text{--}50\,\mathrm{pc\,cm^{-3}}$ for $t_{\rm SNR} = 30\text{--}100\,\mathrm{yr}$. For a **quasi-static turbulent H II cloudlet** of size $L = 10\,\mathrm{pc}$, outer turbulence scale $l_0 = 0.3\,\mathrm{pc}$, and transverse velocity $v_\perp = 100\,\mathrm{km\,s^{-1}}$, Kolmogorov density fluctuations produce only $\sigma_{\dot{\mathrm{DM}},\rm HII} \approx \sqrt{l_0/L}\,(v_\perp \cdot 1\,\mathrm{yr}/l_0)^{5/6}\,\mathrm{DM}_{\rm HII}/(1+z)^2 \approx 2.2\times 10^{-4}\,\mathrm{DM}_{\rm HII}/(1+z)^2$ and $\dot{\tau}_{\rm HII,600} = 2\tau_{\rm loc,obs,600}(1+z)\dot{\mathrm{DM}}_{\rm HII}/\mathrm{DM}_{\rm HII}$, while remaining optically thin at 400 MHz ($\tau_{\rm ff} = 3.37\times 10^{-3} T_4^{-1.3}\nu_{\rm GHz}^{-2.1}(\mathrm{DM}/100)^2/L_{\rm pc} = 1.81\times 10^{-4} \ll 1$ at $\mathrm{DM}=28\,\mathrm{pc\,cm^{-3}}, L=10\,\mathrm{pc}, T_4=1$; Ocker et al. 2022 Eq. 4).

  To test these two local-gas scenarios quantitatively on Curtin et al. (2025) Table 2 without double-counting CHIME Catalog 2's overall scattering distribution, we compute the **conditional Rao-Blackwellized repeater log-likelihood**:
  $$\ln\mathcal{L}_{\rm rep} = \sum_{j=1}^{N_{\rm rep}} \ln p\!\left(\dot{\mathrm{DM}}_j, \dot{\tau}_{600,j} \mid \tau_{600,j}\right) = \sum_{j=1}^{N_{\rm rep}} \left[\ln \!\int p(\tau_{600,j}\mid\theta)\,p(\dot{\mathrm{DM}}_j,\dot{\tau}_{600,j}\mid\theta)\,dW_{\rm CHIME}(\theta) - \ln \!\int p(\tau_{600,j}\mid\theta)\,dW_{\rm CHIME}(\theta)\right],$$
  incorporating systematic floors $\sigma_{\rm sys,\dot{DM}} = 0.25\,\mathrm{pc\,cm^{-3}\,yr^{-1}}$ and $\sigma_{\rm sys,\dot{\tau}} = 0.50\,\mathrm{ms\,yr^{-1}}$ in quadrature with Table 2 regression errors (accounting for sub-burst drift covariance). Conditioning on $\tau_{600,j}$ focuses the likelihood directly on sightlines whose scattering matches the strongly scattered repeaters (`20190303A`, `20190417A`, `20191106C`, $\tau_{600} = 1.82\text{--}8.15\,\mathrm{ms}$). As verified in `CHECK 4b`, $\ln\mathcal{L}_{\rm rep}$ penalizes young expanding SNRs ($t_{\rm SNR} \le 30\,\mathrm{yr}$ at $\mathrm{DM}_{\rm loc}=33.7$: $\Delta\ln\mathcal{L}_{\rm rep} = -3.85$ to $-1.55$; pulsar-clump $\mathrm{DM}_{\rm loc}=150$ at $t_{\rm SNR}=30\text{--}100\,\mathrm{yr}$: $-4.86$ to $-2.66$), whereas under quasi-static H II cloudlets $\ln\mathcal{L}_{\rm rep} = -4.82$ is completely flat in both $\mathrm{DM}_{\rm HII}$ and $f_{\rm off}$ ($\Delta\ln\mathcal{L}_{\rm rep}(f_{\rm off}=0.06\text{ vs }0) = +0.0000$). Thus repeater stability selects against young SNR shells and motivates the quasi-static H II model, inside which temporal stability is a physical property/assumption of the chosen H II gas rather than an active data constraint on $(\mathrm{DM}_{\rm HII}, f_{\rm off})$.

### 4. Three-Dimensional Ray-Traced Host ISM & Cosmological Forward Model
Using Common Random Numbers, we generate two independent 3D host sightline pools of $N_{\rm pool} = 40{,}000$ per seed across 5 independent seeds (`[20260710, 1, 2, 3, 4]`):
- **Population D (Disk + Spiral Arms, intrinsic weight $1 - f_{\rm off}$):** Exponential stellar disk ($I(R) \propto e^{-1.6783 R/r_e}$, $\mathrm{sech}^2(z/h_s)$ with $h_s = 0.20\,\mathrm{kpc}\,(r_e/3.5\,\mathrm{kpc})$) with fraction $f_{\rm arm} = 0.35$ (Gordon et al. 2025: 20–46%) concentrated along two logarithmic spiral arms (pitch angle $15^\circ$, thin-disk arm-interarm density contrast $2.5$), isotropically inclined ($\cos i \sim U[0,1]$, $q = \sqrt{\cos^2 i + 0.20^2\sin^2 i}$).
- **Population O (Offset / Halo / Globular-Cluster / Early-Type, intrinsic weight $f_{\rm off}$):** 3D spherical distribution deprojected from a Sérsic $n = 2$ globular-cluster profile with $r_{e,\rm GC}/r_e = 2.5$ (following Gordon et al. 2025 Sec. IV.2; bracketed across $1.5\text{--}4.0$ in `CHECK 7`), split into quiescent elliptical hosts ($f_{\rm ell|O} = 0.35$) and spiral-galaxy halos ($1 - f_{\rm ell|O}$).
- **3D Ray-Traced ISM Integration:** For every sightline, we integrate the Ocker et al. (2022, `arXiv:2203.16716` Table 1 & Eq. 5) two-component spiral $\mathrm{sech}^2(r/r_{0,j})\mathrm{sech}^2(z/z_{0,j})$ thin+thick disk (with spiral-arm azimuthal modulation on the thin disk) and elliptical ISM along $\mathbf{r}(s) = \mathbf{r}_0 + s\hat{\mathbf{n}}$ via 28-point rational-mapped Gauss-Legendre quadrature, plus a cored host halo ($\mathrm{DM}_{\rm host,halo} \sim 25\,\mathrm{pc\,cm^{-3}}$, $\tilde{F}_{\rm CGM} = 10^{-4}$), quasi-static H II cloudlets on disk sources, Planck 2018 Macquart IGM dispersion ($f_{\rm IGM} = 0.83$, fluctuation parameter $F = 0.32$), and rare intervening galaxy-disk ISM intersections calibrated to Verdi et al. (2026) ($2.3\%$ at $z = 0.30$, scaling with cosmic optical depth $\int_0^z (1+z')^2 E(z')^{-1} dz'$). Rest-frame scattering follows the $\tilde{F}$ formalism of Cordes, Ocker & Chatterjee (2022, `arXiv:2108.01172`) and Ocker et al. (2022, `arXiv:2203.16716` Eq. 1): $\tau_{\rm host,1GHz} = 4.803\times 10^{-5}\,\mathrm{ms}\sum_\ell \tilde{F}_\ell \mathrm{DM}_\ell^2$ ($G_{\rm scatt} = 1$), with host ISM evolution $n_e(z) \propto (1+z)^{\beta_z}$, $\tilde{F}(z) \propto (1+z)^{1.5\beta_z}$ (static $\beta_z = 0$ tested in `CHECK 6` and `CHECK 7`).
- **Deterministic Energy-Integrated Survey Selection:** To eliminate Monte Carlo energy-sampling noise, we factor the 70-term degree-4 CHIME/FRB Catalog 2 logistic predictor algebraically in powers of $x_0 = \log_{10} F$ and precompute width-polynomial groupings:
  $$\eta(F, \tau_{\rm 1GHz}, w, \mathrm{DM}) = \sum_{p=0}^4 c_p(\tau_{\rm 1GHz}, w, \mathrm{DM})\,(\log_{10} F)^p,$$
  verified against direct 70-term evaluation to relative difference $6.54\times 10^{-14}$ (`CHECK 3`), and integrate $S_{4\rm D}\cdot p_{\rm Schechter}(E(F,z))$ deterministically over 18 Gauss-Legendre nodes in $\log_{10} F \in [-1, 3]$ (clamped to the injection domain $F \in [0.1, 500]\,\mathrm{Jy\,ms}$, $\tau_{\rm 1GHz} \in [0.005, 12]\,\mathrm{ms}$, $w \in [0.15, 40]\,\mathrm{ms}$). CRAFT (1.18 GHz) and DSA-110 (1.40 GHz) detection weights use the Schechter survival integral above their radiometer width-broadened thresholds $F_{\rm th} \propto w_{\rm eff}^{1/2}$ (James et al. 2025/2026). The selection-biased detected offset share in survey $s \in \{\text{CHIME, CRAFT, DSA}\}$ follows from the visibility boost ratio $B_s \equiv \bar{W}_{\rm O}^s / \bar{W}_{\rm D}^s$:
  $$f_{\rm off}^{{\rm det}, s} = \frac{f_{\rm off}^{\rm intr}\, B_s}{(1 - f_{\rm off}^{\rm intr}) + f_{\rm off}^{\rm intr}\, B_s}.$$

### 5. Joint Hierarchical Likelihood, Converged 5-Seed Profiling & Profiled Ablation
Each CRAFT event $i \in \{1..41\}$ is evaluated via Rao-Blackwellized 4D joint marginalization over $(r_{\perp,k}/r_e, q_k, \mathrm{DM}_{{\rm host},k}, \tau_{{\rm host},k})$ (with Rice astrometry, Marnoch Macquart IGM variance, and James et al. per-event $\tau_{\max,i}$ truncation); each DSA-110 event $i \in \{1..43\}$ via 3D joint $(\mathrm{DM}_{\rm host}, \tau_{\rm host} \text{ det/censored UL}, |\mathrm{RM}_{\rm host}|)$; the $N = 4$ non-overlapping Athukoralalage et al. non-repeaters via $\mathrm{DM}_{\rm host}$; and all $2{,}072$ CHIME Catalog 2 bursts via the 40-cell multinomial log-likelihood. Nuisance parameters $(\text{ism\_scale}, \tilde{F}_{\rm thin}, \sigma_{\ln\tilde{F}}, f_{\rm HII}, \mathrm{DM}_{\rm HII}, \tilde{F}_{\rm HII}, \log E_*, \gamma_E, \beta_z)$ carry weakly informative priors and are profiled independently for each of the 5 seeds (`20260710, 1, 2, 3, 4`) at 4 anchors $f_{\rm off} \in \{0.000, 0.015, 0.035, 0.070\}$ using multi-wave symmetric Nelder-Mead cross-polishing, then evaluated in full double precision (`float64`, `scipy.special.ndtr`, `loc_stride = 1`, $N = 2\times 40{,}000$). Profile Bayes factors $\ln B_{10}$ integrate $\exp[\ell_{\rm prof}(f_{\rm off})]$ against a uniform prior $f_{\rm off} \in [0, 0.50]$; pooled headline intervals combine the 5-seed mean relative log-posterior profile alongside explicit per-seed scatter.

In `CHECK 6`, every ablation step (`Step 0a` through `Step 3b`) changes one physical ingredient at a time on CHIME-only ($N_{\rm pool} = 20{,}000$) and freely refits and cross-polishes all active nuisance parameters at every $f_{\rm off} \in \{0.00, 0.02, 0.05, 0.10, 0.25\}$ (with final likelihoods and $G^2$ evaluated in full `float64`). The explicit RM/stability ceiling enforces $\mathrm{DM}_{\rm loc} \le 50\,\mathrm{pc\,cm^{-3}}$ and a smooth quadratic penalty whenever the DSA-weighted 90th percentile of $|\mathrm{RM}_{\rm host}|$ exceeds the observed Verdi et al. (2026) $q_{90}|\mathrm{RM}_{\rm host}| = 1{,}128.1\,\mathrm{rad\,m^{-2}}$.

---

## Verification

Running the standalone, network-free verification script (`python3 -u verify.py`, verified CWD-independently from `/tmp`; Python 3 stdlib + `numpy` + `scipy` only; automatically caps BLAS threads and detects container CPU quota `workers=10`) completes in **`54.5 s`**, passes all assertions, and exits `0` (and under `PC7100_WORKERS=4` completes in **`121.1 s`** with bit-identical results and exit code `0`). Every numerical result quoted in `SOLUTION.md` and `CHANGES.md` is reproduced directly by this single script. Verbatim output:

```text
=========================================================================
PC-007100 (PC-7100) VERIFICATION SUITE  (workers=10)
=========================================================================

[CHECK 1] Empirical Cross-Match & Astrometric Rice Broadening Audit
  Master non-overlapping counts: CRAFT=41 (Gordon=34, Marnoch=34, James=29), DSA-110=43, CHIME Cat2=2072, Curtin+2025 Repeaters=6 (5 clean)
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

[CHECK 2] Physical Near-Source Gas Ceilings (Verdi+2026 RM + Curtin+2025 Repeaters + Free-Free)
  DSA-110 (N=43): med DM_host=191.2, <50=1/43 (0.023), <100=5/43
  DSA-110 RM (N=37): med |RM|=174.2, q90 |RM|=1128.1 rad m^-2
  DSA-110 |B_par| (N=37): med=1.79 uG, <6 uG=32/37 (0.865), max=12.79 uG
  1 mG compact nebula ceiling (|RM|<q90): DM_mG <= 1.39 pc cm^-3
  Expanding SNR analytic bound (|dDM/dt|<=1 pc cm^-3 yr^-1): DM_SNR <= 15-50 pc cm^-3 (t_age=30-100 yr)
  Quasi-static H II cloudlet (DM=28 pc cm^-3, L=10 pc): tau_ff(400 MHz) = 1.81e-04 << 1
  Curtin+2025 Table 2 clean repeaters (N=5): max |dDM/dt|=1.00 pc cm^-3 yr^-1, max |dtau600/dt|=1.50 ms yr^-1

[CHECK 3] Exact 4D CHIME Selection Horner Factorization: max rel diff = 6.54e-14

[CHECK 4] Converged 5-Seed Unified 4-Pillar Joint Inference (5 x 2 x 40,000 3D Sightlines)
  Per-seed converged results (N_pool=40,000, fully independent optimizations, 30.8s):
    seed     | G2(0) | G2(3.5%) | M-I lnB | M-I UB95 | M-II intr [95% CI]      | M-II CHIME [95% CI]   | B_CH
    20260710 |  32.7 |     36.2 |   -3.22 |   0.0262 | 0.0158 [0.0048,0.0340] | 0.072 [0.023,0.147] | 4.93x
           1 |  48.1 |     47.8 |   -3.01 |   0.0267 | 0.0172 [0.0048,0.0343] | 0.080 [0.024,0.162] | 5.49x
           2 |  37.0 |     35.8 |   -3.69 |   0.0284 | 0.0193 [0.0050,0.0333] | 0.091 [0.024,0.154] | 5.32x
           3 |  35.7 |     37.9 |   -3.46 |   0.0273 | 0.0178 [0.0041,0.0337] | 0.084 [0.019,0.157] | 5.38x
           4 |  38.6 |     39.2 |   -3.58 |   0.0314 | 0.0211 [0.0039,0.0443] | 0.097 [0.019,0.182] | 4.80x

  5-Seed Ensemble Summary (mean +/- std across seeds [20260710, 1, 2, 3, 4]):
    CHIME G2(f_off=0)  = 38.4 +/- 5.8 / 39 (range [32.7, 48.1])
    Mode I  lnB10      = -3.39 +/- 0.27 (range [-3.69, -3.01]; pooled -3.44)
    Mode I  95% UB     = intr <= 0.0280 +/- 0.0021 (pooled 0.0279), CHIME <= 0.128 (pooled 0.129), CRAFT <= 0.040 (pooled 0.040)
    Mode II strict     : B_CH=5.18+/-0.30x, B_CR=1.45+/-0.04x, B_DS=1.47+/-0.04x
      f_off_intr       = 0.0184 (seed mean 0.0182 +/- 0.0020, range [0.0158, 0.0211]; pooled 68% [0.0104,0.0266], 95% [0.0044,0.0350])
      f_off_det_CHIME  = 0.085 (seed mean 0.085 +/- 0.010, range [0.072, 0.097]; pooled 68% [0.050,0.123], 95% [0.021,0.158])
      f_off_det_CRAFT  = 0.027 (seed mean 0.026 +/- 0.003; pooled 95% [0.007,0.050])
      f_off_det_DSA    = 0.027 (seed mean 0.027 +/- 0.003; pooled 95% [0.007,0.051])
    Mode II trace-SF (eps_ell_D=0.002): pooled f_off_intr=0.0167 (95% [0.0013,0.0340]), CHIME=0.078
    Mode IIb (+3 CHIME repeaters):      pooled f_off_intr=0.0227 (95% [0.0087,0.0430]), CHIME=0.105

  Pooled Mode I Profile Table (5-seed average at N_pool=40,000):
    f_off | f_CR  | f_DS  | f_CH  | dPost +/- sd | G2/39
    0.000 | 0.000 | 0.000 | 0.000 |  +0.00 +/- 0.00 |  38.4
    0.003 | 0.004 | 0.005 | 0.015 |  -0.14 +/- 0.25 |  38.4
    0.007 | 0.010 | 0.011 | 0.034 |  -0.65 +/- 0.58 |  39.2
    0.012 | 0.018 | 0.018 | 0.057 |  -0.50 +/- 0.87 |  37.8
    0.020 | 0.029 | 0.029 | 0.093 |  -0.66 +/- 0.27 |  37.0
    0.030 | 0.043 | 0.044 | 0.138 |  -2.03 +/- 0.14 |  38.6
    0.045 | 0.064 | 0.065 | 0.196 |  -6.14 +/- 1.12 |  45.2
    0.065 | 0.088 | 0.090 | 0.270 |  -7.93 +/- 1.43 |  47.4
    0.095 | 0.127 | 0.129 | 0.358 | -20.02 +/- 3.17 |  68.3
    0.140 | 0.184 | 0.187 | 0.464 | -64.03 +/- 4.56 | 151.0
    0.200 | 0.258 | 0.261 | 0.571 | -147.74 +/- 6.58 | 310.7

  Best-fit physical parameters (seed 20260710, a0 at f_off=0.000): ism_scale=1.07, ft_thin=0.07, sig_ln_ft=1.52, f_hii=0.83, dm_hii=33.7, ft_hii=57.1, log_E*=41.74, gamma_E=-0.91, beta_z=1.60
  Best-fit physical parameters (seed 20260710, a35 at f_off=0.035): ism_scale=1.10, ft_thin=0.08, sig_ln_ft=1.47, f_hii=0.86, dm_hii=29.4, ft_hii=52.5, log_E*=41.72, gamma_E=-0.89, beta_z=1.57
  Regime B (strict zero near-source gas DM_HII=0): logPost=-7418.91 (dPost vs Regime A = -43.45), G2=103.6/39, ism_scale=2.22

  [CHECK 4b] Quantitative Repeater Temporal-Stability Likelihood ln L_rep (Curtin+2025 Table 2, N=5 clean / N=6 all)
    Quasi-static H II (f_snr=0, L=10 pc, v_perp=100 km/s): lnL_rep(clean5)=-4.82, dlnL_rep(f_off=0.06 vs 0)=+0.0000 (flat in f_off & DM_HII)
    Expanding SNR age sweep at fitted Regime A DM_loc=33.7 pc cm^-3 (f_snr=1.0):
      t_SNR= 10 yr: dlnL_rep(clean5, a=2.0)= -3.85 | (clean5, a=1.5)= -3.23 | (all6, a=2.0)= -4.07
      t_SNR= 20 yr: dlnL_rep(clean5, a=2.0)= -2.36 | (clean5, a=1.5)= -1.77 | (all6, a=2.0)= -2.57
      t_SNR= 30 yr: dlnL_rep(clean5, a=2.0)= -1.55 | (clean5, a=1.5)= -1.06 | (all6, a=2.0)= -1.75
      t_SNR= 50 yr: dlnL_rep(clean5, a=2.0)= -0.76 | (clean5, a=1.5)= -0.45 | (all6, a=2.0)= -0.94
      t_SNR=100 yr: dlnL_rep(clean5, a=2.0)= -0.17 | (clean5, a=1.5)= -0.05 | (all6, a=2.0)= -0.31
      t_SNR=200 yr: dlnL_rep(clean5, a=2.0)= +0.03 | (clean5, a=1.5)= +0.06 | (all6, a=2.0)= -0.06
      t_SNR=500 yr: dlnL_rep(clean5, a=2.0)= +0.06 | (clean5, a=1.5)= +0.05 | (all6, a=2.0)= +0.01
    Fixed-scattering pulsar-like SNR (DM_loc=150, ft_loc=2.89 keeping tau_loc constant, f_snr=1.0, a=2.0):
      DM_loc=150, t_SNR= 30 yr: dlnL_rep(clean5)= -4.86 | (all6)= -5.07
      DM_loc=150, t_SNR= 50 yr: dlnL_rep(clean5)= -4.00 | (all6)= -4.21
      DM_loc=150, t_SNR=100 yr: dlnL_rep(clean5)= -2.66 | (all6)= -2.87
      DM_loc=150, t_SNR=300 yr: dlnL_rep(clean5)= -0.85 | (all6)= -1.02
    Regime C refit (forced young SNR t_SNR=20 yr + lnL_rep): dPost vs quasi-static H II = -2.31, fitted DM_loc=33.7, G2=32.6/39

[CHECK 5] Single-Pillar Fixed-Nuisance Diagnostic (at converged a0) & 4-Pillar PPCs (at a15, f_off=0.020)
  CRAFT_only (no morph)    : dLogL(0.03 vs 0)= -1.41, dLogL(0.095 vs 0)= -4.52, dLogL(0.20 vs 0)=  -9.74
  DSA110_only (DM+tau+RM)  : dLogL(0.03 vs 0)= -0.37, dLogL(0.095 vs 0)= -1.42, dLogL(0.20 vs 0)=  -3.64
  CHIME_Cat2_only          : dLogL(0.03 vs 0)=-12.82, dLogL(0.095 vs 0)=-90.47, dLogL(0.20 vs 0)=-264.17
  Localized_only           : dLogL(0.03 vs 0)= -1.77, dLogL(0.095 vs 0)= -5.94, dLogL(0.20 vs 0)= -13.43
  PPC CRAFT : z_med=0.24, DMh_med=170, tauH_med=1.70ms, |RM|_med=158, |B|<6uG=0.984, q<0.35=0.266, slope=-272, rp_med=0.80, rp_rice_med=1.07 (KS p=0.874)
  PPC DSA110: z_med=0.38, DMh_med=185, tauH_med=2.52ms, |RM|_med=176, |B|<6uG=0.983, q<0.35=0.268, slope=-267, rp_med=0.80
  PPC CHIME : z_med=0.39, DMh_med=124, tauH_med=0.09ms, |RM|_med=81, |B|<6uG=0.997, q<0.35=0.213, slope=-198, rp_med=0.93, DMex=[186,487,1114], tau>=0.5=0.416 (med=2.46ms)

[CHECK 6] True One-Ingredient-at-a-Time Profiled Chawla+2022 (2107.10858) Ablation (N_pool=20,000)
  (All nuisance parameters freely refitted at EVERY f_off, cross-polished)
  Step 0a: Strong CGM + PulsarLoc(DM>=100) + bz=0        : best f_off=0.10 (f_CH=0.35), dLogL=+10.83, dPost=+10.95, G2(0)=142.7 -> 121.0
  Step 0b: Strong CGM + FreeLoc + bz free (CHIME-only)   : best f_off=0.25 (f_CH=0.70), dLogL=+23.74, dPost=+24.53, G2(0)=119.9 ->  72.4
  Step 1 : Weak CGM + PulsarLoc(DM>=100) + bz=0          : best f_off=0.02 (f_CH=0.16), dLogL= +0.27, dPost= +0.39, G2(0)= 95.2 ->  94.6
  Step 2 : Weak CGM + Ceiling(DM<=50,RM<=1128) + bz=0    : best f_off=0.05 (f_CH=0.24), dLogL=+12.42, dPost=+11.94, G2(0)=106.2 ->  81.4
  Step 3a: Weak CGM + FreeLoc + bz free (CHIME-only)     : best f_off=0.05 (f_CH=0.22), dLogL= +6.14, dPost= +6.46, G2(0)= 54.5 ->  42.2
  Step 3b: Weak CGM + Ceiling(DM<=50,RM<=1128) + bz free : best f_off=0.02 (f_CH=0.09), dLogL= +4.05, dPost= +3.99, G2(0)= 48.3 ->  40.2
  Step 4 : + Localized CRAFT/DSA-110/RM (Mode I, 5-seed) : lnB10=-3.44, UB95 intr<=0.028 (CHIME<=0.13)
  Step 5 : + Unbiased CRAFT elliptical (Mode II, 5-seed) : intr=0.018 [0.004,0.035], CHIME=0.09 [0.02,0.16]  (14.3s)

[CHECK 7] Orthogonal 10-Variant Live Systematic Sensitivity Check (N_pool = 16,000)
  Static_Hosts_bz0       | G2=103.8 B_CH= 6.90x | M-I: lnB=-4.94 UB95=0.019 | M-II: intr=0.017[0.004,0.042] CH=0.10[0.02,0.24]
  Zero_Intervening_ISM   | G2= 53.4 B_CH= 5.72x | M-I: lnB=-3.21 UB95=0.034 | M-II: intr=0.016[0.004,0.046] CH=0.08[0.02,0.21]
  Smooth_Disk_farm0      | G2= 52.7 B_CH= 5.00x | M-I: lnB=-2.20 UB95=0.045 | M-II: intr=0.034[0.017,0.051] CH=0.15[0.08,0.22]
  Pure_SpiralArm_farm1   | G2= 52.9 B_CH= 4.92x | M-I: lnB=-4.05 UB95=0.050 | M-II: intr=0.038[0.005,0.059] CH=0.16[0.02,0.24]
  Compact_GC_re1.5       | G2= 55.8 B_CH= 4.97x | M-I: lnB=-1.19 UB95=0.056 | M-II: intr=0.039[0.017,0.061] CH=0.17[0.08,0.25]
  Extended_GC_re4.0      | G2= 52.3 B_CH= 5.28x | M-I: lnB=-3.35 UB95=0.027 | M-II: intr=0.019[0.005,0.048] CH=0.09[0.02,0.21]
  Delayed_Old_z_Evol     | G2= 53.7 B_CH=14.46x | M-I: lnB=-5.72 UB95=0.004 | M-II: intr=0.004[0.003,0.006] CH=0.05[0.04,0.07]
  Low_MWhalo_DM20        | G2= 43.5 B_CH= 4.88x | M-I: lnB=-4.83 UB95=0.032 | M-II: intr=0.026[0.004,0.051] CH=0.12[0.02,0.22]
  High_MWhalo_DM55       | G2= 65.7 B_CH= 5.42x | M-I: lnB=-2.56 UB95=0.054 | M-II: intr=0.039[0.007,0.060] CH=0.18[0.04,0.25]
  TauCut_1.00ms          | G2= 58.3 B_CH= 4.72x | M-I: lnB=-0.01 UB95=0.041 | M-II: intr=0.032[0.019,0.046] CH=0.14[0.08,0.20]
  Systematic envelope (10 live variants, 9.4s): B_CHIME in [4.72x, 14.46x], Mode I lnB10 in [-5.72, -0.01], Mode I UB95 in [0.004, 0.056], Mode II intr med in [0.004, 0.039] (max 97.5% <= 0.061), CHIME med in [0.05, 0.18]

ALL CHECKS PASSED cleanly (elapsed 54.5 s).
```

---

## Sources

Every source listed below was directly downloaded and opened during this work:

1. **A. L. Piro & B. M. Gaensler (2018)**, *Dispersion and Rotation Measure of Supernova Remnants and Magnetized Stellar Winds: Application to Fast Radio Bursts*, ApJ — <https://arxiv.org/abs/1804.01104>, DOI: `10.3847/1538-4357/aac9bc`
2. **S. K. Ocker, J. M. Cordes, & S. Chatterjee (2021)**, *Constraining Galaxy Haloes from the Dispersion and Scattering of Fast Radio Bursts and Pulsars*, ApJ 911, 102 — <https://arxiv.org/abs/2101.04784>, DOI: `10.3847/1538-4357/abeb6e`
3. **P. Chawla et al. (2022)**, *Modeling Fast Radio Burst Dispersion and Scattering Properties in the First CHIME/FRB Catalog*, ApJ — <https://arxiv.org/abs/2107.10858>, DOI: `10.3847/1538-4357/ac49e1`
4. **J. M. Cordes, S. K. Ocker, & S. Chatterjee (2022)**, *Redshift Estimation and Constraints on Intergalactic and Interstellar Media from Dispersion and Scattering of Fast Radio Bursts*, ApJ — <https://arxiv.org/abs/2108.01172>, DOI: `10.3847/1538-4357/ac6873`
5. **S. K. Ocker et al. (2022)**, *The Large Dispersion and Scattering of FRB 20190520B are Dominated by the Host Galaxy*, ApJ 931, 87 — <https://arxiv.org/abs/2202.13458>, DOI: `10.3847/1538-4357/ac6504`
6. **S. K. Ocker, J. M. Cordes, S. Chatterjee, & M. R. Gorsuch (2022)**, *Radio Scattering Horizons for Galactic and Extragalactic Transients*, ApJ — <https://arxiv.org/abs/2203.16716>, DOI: `10.3847/1538-4357/ac75ba`
7. **M. N. Woodland et al. (2024)**, *The Environments of Fast Radio Bursts Viewed Using Adaptive Optics*, ApJ 973, 64 — <https://arxiv.org/abs/2312.01578>, DOI: `10.3847/1538-4357/ad643c`
8. **M. E. Orr et al. (2024)**, *Objects May Be Closer Than They Appear: Significant Host Galaxy Dispersion Measures of Fast Radio Bursts in Zoom-in Simulations* — <https://arxiv.org/abs/2406.03523>
9. **M. Bhardwaj, J. Lee, & K. Ji (2024)**, *Selection bias obfuscates the discovery of fast radio burst sources*, Nature — <https://arxiv.org/abs/2408.01876>
10. **V. Shah et al. (2025)**, *A repeating fast radio burst source in the outskirts of a quiescent galaxy* — <https://arxiv.org/abs/2410.23374>
11. **A. P. Curtin et al. (2025)**, *Morphology of 35 Repeating Fast Radio Burst Sources at Microsecond Time Scales with CHIME/FRB*, ApJ — <https://arxiv.org/abs/2411.02870>
12. **J.-F. Mo, W. Zhu, & L.-L. Feng (2025)**, *The dispersion measure and scattering of Fast Radio Bursts: contributions from multi-components, and clues for the intrinsic properties*, ApJS 277, 43 — <https://arxiv.org/abs/2502.05838>, DOI: `10.3847/1538-4365/adb616`
13. **A. C. Gordon et al. (2025)**, *Mapping the Spatial Distribution of Fast Radio Bursts within their Host Galaxies*, ApJ — <https://arxiv.org/abs/2506.06453>
14. **C. W. James et al. (2025/2026)**, *Estimation of intrinsic fast radio burst width and scattering distributions from CRAFT data*, PASA — <https://arxiv.org/abs/2510.05654>
15. **CHIME/FRB Collaboration / T. Abbott et al. (2026)**, *The Second CHIME/FRB Catalog of Fast Radio Bursts* — <https://arxiv.org/abs/2601.09399>
16. **A. Pandhi et al. (2026)**, *A steadily declining dispersion measure for the repeating fast radio burst FRB 20220529A: Evidence for an FRB engine embedded in an expanding supernova remnant*, ApJL — <https://arxiv.org/abs/2602.22309>
17. **K. McGregor et al. / CHIME/FRB Collaboration (2026)**, *Debiasing the Observed Fast Radio Burst Population with the CHIME/FRB Selection Function* — <https://arxiv.org/abs/2606.26334>
18. **W. Athukoralalage et al. (2026)**, *The Local Origin of a Host Dispersion Measure-Stellar Mass Relation in Fast Radio Bursts* — <https://arxiv.org/abs/2608.23868>
19. **F. M. Verdi et al. (2026)**, *Tracing the Host-Galaxy Environments of FRBs with a New Sample of Localized Sources Detected with the DSA-110* — <https://arxiv.org/abs/2609.30616>
20. **L. Marnoch et al. (2026)**, *An Empirical Relationship Between Fast Radio Burst Dispersion Measure and Host Galaxy Inclination* — <https://arxiv.org/abs/2610.13062>
21. **Physics Commons Problem Page & GitHub Issues**: <https://openrsi.foundation/openrsi-physics/#commons/p/PC-7100>, metadata challenge `#10179` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/10179>), and prior submission `#13022` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/13022>).

---

## Comparison with known results

- **Chawla et al. (2022, `arXiv:2107.10858`):** Fitted CHIME/FRB Catalog 1 DM and $\tau_{600}$ without burst positions or RM/stability bounds, assuming strong intervening CGM scattering ($f_{\rm CGM} = 0.6$) and pulsar-like local gas; concluded that spiral-arm locations underproduced low-DM bursts and preferred large galactocentric offsets. Our one-ingredient-at-a-time profiled ablation (`CHECK 6`) reproduces that offset preference under Chawla-like strong CGM on CHIME-only ($\Delta\ln\mathcal{L} = +10.83$ at $\beta_z=0$ with $\mathrm{DM}_{\rm loc} \ge 100$, and $+23.74$ with free local gas and $\beta_z$). Replacing strong CGM with Ocker et al. (2021, 2022) weak CGM and evolving host ISM substantially improves the CHIME fit ($G^2 = 142.7 \to 48.3$), but CHIME-only still retains a mild preference for offsets ($\Delta\ln\mathcal{L} = +4.05$, $f_{\rm CH}=0.09$) even when an explicit RM/stability ceiling is imposed; adding localized CRAFT and DSA-110 host constraints (Step 4, Mode I) overturns this residual CHIME-only preference ($\ln B_{10} = -3.44$, 95% UB $f_{\rm off}^{\rm intr} \le 2.8\%$).
- **Mo, Zhu & Feng (2025, `arXiv:2502.05838`):** Fitted CHIME Catalog 1 DM and $\tau$ with a multi-component model, leaving host-site locations, CGM, and local gas degenerate when spatial positions are omitted. Our joint 4-pillar inference breaks that degeneracy using the official CHIME Catalog 2 4D selection function ($N = 2{,}072$), localized CRAFT offsets/inclinations/$\mathrm{DM}'(q)$/HTR scattering ($N = 41$), DSA-110 host DMs/scattering/RMs ($N = 43$), and a quantitative repeater stability test on Curtin et al. (2025), pinning the offset share to $f_{\rm off}^{\rm intr} = 1.84\%$ (95% CI $[0.44\%, 3.50\%]$; 5-seed mean $1.82\% \pm 0.20\%$) while separating intrinsic from frequency-dependent detected shares.
- **Gordon et al. (2025, `arXiv:2506.06453`) & Woodland et al. (2024, `arXiv:2312.01578`):** Woodland et al. used adaptive-optics imaging to place 4/5 CRAFT FRBs near spiral arms (median arm offset $0.53 \pm 0.27\,\mathrm{kpc}$), while Gordon et al. measured projected offsets of 34 CRAFT hosts + 3 CHIME repeaters (median $1.0^{+1.5}_{-0.6}\,r_e$, 20–46% spiral-arm preference at $z < 0.15$) and flagged 4/37 (`11 ± 5%`) as favoring GC distributions (`20200120E`, `20240209A`, `20220105A`, `20210117A`) from 2D light profiles alone. Cross-matching against Marnoch et al. (2026) and James et al. (2025/2026) shows that all 6 unbiased CRAFT bursts at $r_\perp > 2\,r_e$ suffer large Rice astrometric broadening ($\sigma_{\rm loc}/r_e \in [0.74, 1.68]$, $\rho = +0.665, p = 1.80\times 10^{-5}$) and exhibit high disk-like $\mathrm{DM}$ and $\tau_{\rm host}$, disfavoring halo-GC origins for `20220105A` and `20210117A` and reducing the confirmed unbiased non-disk fraction in CRAFT to the single quiescent elliptical `FRB 20241027B` ($1/34 = 2.9\%$).
- **Bhardwaj, Lee & Ji (2024, `arXiv:2408.01876`) vs. Marnoch et al. (2026, `arXiv:2610.13062`):** Bhardwaj et al. reported an edge-on inclination deficit in CHIME low-$z$ hosts, whereas Marnoch et al. found no edge-on deficit in VLT/FORS2 CRAFT hosts ($p_{\rm KS} = 0.848$) alongside a strong $\mathrm{DM}'_{\rm ex}(q)$ anti-correlation ($-309.2 \pm 69.4\,\mathrm{pc\,cm^{-3}}/q$). Our 3D ray-traced selection model reproduces **both** regimes simultaneously: at CRAFT's 1.2 GHz band, scattering loss leaves $q < 0.35 = 0.266$ (close to isotropic $0.293$ and observed $8/34 = 0.235$) and preserves the steep slope ($-272\,\mathrm{pc\,cm^{-3}}/q$), whereas at CHIME's 600 MHz band ($\tau \propto \nu^{-4}$ is $16\times$ larger), 4D scattering selection induces a $\sim 27\%$ edge-on deficit ($q < 0.35 = 0.213$) even for isotropic hosts.
- **Curtin et al. (2025, `arXiv:2411.02870`) & Pandhi et al. (2026, `arXiv:2602.22309`):** Curtin et al. established the absence of consistent secular DM or scattering drifts across monitored CHIME repeaters, while Pandhi et al. (alongside host-dominated extreme repeater `FRB 20190520B`, Ocker et al. 2022, `arXiv:2202.13458`) showed that secularly declining expanding-SNR sources (`FRB 20220529A`, `20121102A`, `20180301A`, `20190520B`) form a small minority. Our conditional repeater likelihood (`CHECK 4b`) translates these observations directly into a quantitative penalty against ubiquitous young expanding SNRs ($t_{\rm SNR} \lesssim 30\text{--}100\,\mathrm{yr}$) while confirming that quasi-static H II-region cloudlets are fully consistent with repeater stability.
- **Verdi et al. (2026, `arXiv:2609.30616`), James et al. (2025/2026, `arXiv:2510.05654`), McGregor et al. (2026, `arXiv:2606.26334`), Athukoralalage et al. (2026, `arXiv:2608.23868`), and Orr et al. (2024, `arXiv:2406.03523`):** Each study characterized one or two observational pillars—or zoom-in simulated disk $\mathrm{DM}_{\rm host}$ distributions (Orr et al. 2024)—in isolation; our joint 5-seed inference shows that a single Ocker-like disk + spiral-arm ISM ($\text{ism\_scale} \approx 1.07\text{--}1.10$) supplemented by modest quasi-static H II cloudlets ($\mathrm{DM}_{\rm HII} \approx 29.4\text{--}33.7\,\mathrm{pc\,cm^{-3}}$, $\tilde{F}_{\rm HII} \approx 52.5\text{--}57.1$) and a minor ($f_{\rm off}^{\rm intr} = 1.84\%$ $[0.44\%, 3.50\%]$) quiescent/halo channel reconciles all four surveys simultaneously.
- **Earlier Physics Commons submissions (GitHub audit):** A search of `OpenRSI-Foundation/physics-commons` for `PC-7100` and `PC-007100` returns two issues: closed metadata challenge `#10179` (`challenge-partly-upheld`, updating `still_open_source` from `arXiv:2608.23868` to `arXiv:2610.13062`), and our earlier partial-result submission `#13022` (`needs-changes`). This revision directly resolves all three reviewer requests on `#13022` (see `CHANGES.md`).
