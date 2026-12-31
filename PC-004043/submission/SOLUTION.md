# PC-4043 (PC-004043): Multi-State Accretion SEDs, Broad-Line Region Conditions, Broad H$\alpha$ Strengths, and Conditional Diagnostic Biases in $10^3$–$10^5\,M_\odot$ Black Holes

## Result

We establish a literature-anchored, multi-state radiative-transfer and photoionization framework coupling relativistic accretion-flow spectral energy distributions (Novikov–Thorne + warm/hot Comptonization `qsosed`, corona-weak and bare thermal disks `bare_nt`, super-Eddington slim disks `agnslim`, deeply truncated ADAF/RIAF states, and hybrid mildly truncated disks) to broad-line region (BLR) formation criteria, hydrogen photoionization + nebular continuum emission, and observational diagnostics across $M_{\rm BH} \in [10^3, 10^5]\,M_\odot$ and $\dot m \equiv \dot M/\dot M_{\rm Edd} \in [10^{-4}, 10]$, anchored to $M_{\rm BH} = 10^8\,M_\odot$ and directly audited against benchmark intermediate-mass black holes (POX 52, RGG 118, NGC 4395) and the Wasleske & Baldassare (2024) 733-dwarf AGN database. Five quantitative results emerge (with prior overclaims on a universal broad-line visibility boundary, an unconditional $R$–$L$ offset, and an inconsistent $586\times$ FRADO ratio explicitly withdrawn and replaced by benchmark-consistent analyses):

1. **Multi-state emergent SED and ionizing hardness across $10^3$–$10^5\,M_\odot$:** On the thin-disk Rayleigh–Jeans optical plateau, the bolometric-to-optical correction scales asymptotically as $K_{5100} \equiv L_{\rm bol}/(\lambda L_{5100}) \propto M_{\rm BH}^{-1/3}\dot m^{1/3}\eta^{2/3}$ (numerical bare-disk slope $-0.3178$ across $10^3$–$10^8\,M_\odot$), driving $K_{5100}$ from $8.2$–$17.8$ at $10^8\,M_\odot$ up to $80.7$–$181.3$ ($10^5\,M_\odot$), $195.5$–$423.7$ ($10^4\,M_\odot$), and $491.9$–$1026.0$ ($10^3\,M_\odot$) in `qsosed`, before turning over at $\dot m \gtrsim 3$ in `agnslim` due to inner advection ($1254.4 \to 863.5$ at $10^3\,M_\odot$ from $\dot m = 3 \to 10$). Concurrently, the hotter inner disk shifts the ionizing continuum into the EUV/soft X-ray: $Q(\mathrm{He}^+)/Q(\mathrm{H}^0)$ rises by $6.16\times$ at $10^4\,M_\odot$ ($\dot m=0.2$: $0.5038$ vs. $0.0818$ at $10^8\,M_\odot$) and $8.95\times$ at $10^3\,M_\odot$ ($\dot m=1.0$: $0.6863$ vs. $0.0767$), while in `qsosed` $Q(\mathrm{Ne}^{3+})/Q(\mathrm{H}^0)$ reaches $0.07$–$0.52$ and $Q(\mathrm{Fe}^{8+})/Q(\mathrm{H}^0)$ reaches $0.020$–$0.262$ (and still reaches $0.21$–$0.30$ and $0.022$–$0.060$ at $10^4\,M_\odot$ even in corona-free `bare_nt` thermal disks). Applying `qsosed` to **POX 52** (Thornton et al. 2008) simultaneously matches $5100\,\text{\AA}$, $2222\,\text{\AA}$, $1495\,\text{\AA}$, and $2\,\mathrm{keV}$ within $\le 0.20\,\mathrm{dex}$ at $M_{\rm BH}=4.2\times 10^5\,M_\odot, \dot m=1.0$, revealing an EUV-integrated $\log(L_{\rm bol}/\mathrm{erg\,s^{-1}}) = 43.74$, i.e., $+0.63\,\mathrm{dex}$ ($4.2\times$) above the Elvis et al. (1994) SMBH-template estimate ($43.11$).

2. **Thermal soft-X-ray floor for eROSITA non-detections (Arcodia et al. 2024):** Removing hot and warm coronae (`bare_nt`) reduces $L_{0.5-2\,\mathrm{keV}}$ by $2.41$–$4.52\,\mathrm{dex}$ at $M_{\rm BH} = 10^5\,M_\odot, \dot m = 0.05$–$0.20$ (to $10^{36.16}$–$10^{38.71}\,\mathrm{erg\,s^{-1}}$), cleanly falling below Arcodia et al.'s (2024) eRASS:4 stacked level of $\sim 10^{39}\,\mathrm{erg\,s^{-1}}$. Below $M_{\rm BH} \approx 10^4\,M_\odot$, however, even a corona-free thermal disk exceeds $L_{0.5-2\,\mathrm{keV}} = 10^{39}\,\mathrm{erg\,s^{-1}}$ via its Wien tail whenever $\dot m \ge 0.094$ ($10^3\,M_\odot$), $0.111$ ($10^4\,M_\odot$), and $0.241$ ($10^5\,M_\odot$). X-ray silence in eROSITA at $M_{\rm BH} \lesssim 10^4\,M_\odot$ and $\dot m \gtrsim 0.11$ therefore cannot be attributed solely to a missing hot corona; it requires lower $\dot m$, obscuration, or photon-trapped outflows.

3. **Benchmark audit of BLR existence below $\dot m = 0.02$ and withdrawal of a universal broad-line pinch-off boundary:** We **withdraw** our previous claim that a fixed-parameter kinematic–thermal pinch-off ($\log M_{\rm pinch} = 3.92$–$4.00$ at $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ and $\dot m \ge 0.02$) and host-dilution wedge apex ($\log M_{\rm apex} = 4.07$–$4.36$) establish a universal broad-line mass floor. Three benchmark checks contradict a rigid $\dot m \ge 0.02$ / fixed-$\Phi_{20}$ boundary:
   - **RGG 118** ($M_{\rm BH} = 5.0\times 10^4\,M_\odot$, $L_{\rm bol} = 4.0\times 10^{40}\,\mathrm{erg\,s^{-1}}$, $\lambda_{\rm Edd} = 0.0064 < 0.02$, observed broad $L_{\rm H\alpha} = 3.5\times 10^{38}\,\mathrm{erg\,s^{-1}}$; Baldassare et al. 2015) cannot be powered by our deeply truncated ADAF prescription ($r_{\rm tr} = 184.6\,R_g$ at matched $L_{\rm bol}$, which yields only $L_{\rm H\alpha}(f_c=0.30) = 4.85\times 10^{37}\,\mathrm{erg\,s^{-1}}$, or $5.45\times 10^{37}\,\mathrm{erg\,s^{-1}}$ at $\dot m = \sqrt{0.02\lambda_{\rm Edd}} = 0.0113$, requiring an unphysical $f_c = 2.16 > 1$). Because $T_{\rm eff}(R) \propto M_{\rm BH}^{-1/4}$ keeps moderately truncated IMBH disks hot ($T_{\rm eff}(30\,R_g) = 1.43\times 10^5\,\mathrm{K}$, $2.82kT = 34.7\,\mathrm{eV}$ at $5\times 10^4\,M_\odot$ vs. $2.13\times 10^4\,\mathrm{K}$, $5.2\,\mathrm{eV}$ at $10^8\,M_\odot$), an untruncated (`bare_nt`, $f_c = 0.364$) or mildly truncated disk + $\Gamma = 1.7$ corona ($r_{\rm tr} = 36.6\,R_g$, simultaneously matching Chandra $L_{2-10} = 4.0\times 10^{39}\,\mathrm{erg\,s^{-1}}$ with $f_c = 0.694 \le 1$; upper limit $r_{\rm tr,\max} = 58.4\,R_g$) supplies the observed broad H$\alpha$ below $\dot m = 0.02$.
   - **NGC 4395 at the Peterson et al. (2005) mass** ($3.6\times 10^5\,M_\odot$, $L_{\rm bol} = 5.4\times 10^{40}\,\mathrm{erg\,s^{-1}}$, $\lambda_{\rm Edd} = 0.0012 \ll 0.02$) likewise exhibits broad H$\alpha$ ($1.43$–$2.60\times 10^{38}\,\mathrm{erg\,s^{-1}}$; Reines et al. 2013, Kraemer et al. 1999) well below $\dot m = 0.02$, failing in deeply truncated ADAF ($r_{\rm tr} = 422\,R_g$, $L_{\rm H\alpha}(0.30) = 3.18\times 10^{37}\,\mathrm{erg\,s^{-1}}$, $f_c = 1.35$–$2.45 > 1$) but remaining physically consistent in an untruncated (`bare_nt`, $f_c = 0.106$–$0.192$) or mildly truncated ($r_{\rm tr} = 30\,R_g$, $f_c = 0.306$–$0.556$) disk.
   - **NGC 4395 at the Woo et al. (2019) mass** ($9.1\times 10^3\,M_\odot$, $\log M = 3.96$) falls below both our fixed-$\Phi_{20}$ width cut (predicted $\mathrm{FWHM} = 445.8\,\mathrm{km\,s^{-1}} < 500\,\mathrm{km\,s^{-1}}$ vs. observed $1003 \pm 3\,\mathrm{km\,s^{-1}}$) and the former $f_{\rm fib}=0.30$ host-dilution apex ($\log M = 4.07$–$4.36$). The width discrepancy reflects an overpredicted BLR radius at $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$, while the host-dilution contrast is aperture- and distance-dependent ($\mathrm{EW}_{\rm obs} = 7.8\,\text{\AA}$ at $f_{\rm fib}=0.30$ for $z \sim 0.03$ vs. $218.7\,\text{\AA}$ at $f_{\rm fib}=0.01$ for NGC 4395 at $D = 4.4\,\mathrm{Mpc}$).

4. **Self-consistent test of pure dust-driven (FRADO) BLR formation:** Removing the unverified $10^{39}\,\mathrm{erg\,s^{-1}}$ NGC 4395 H$\alpha$ input and the unphysical $586\times$ deficit (which required $f_c = 1.67 > 1$), and restricting the audit strictly to models with verified primary $L_{\rm H\alpha}$ measurements, matched $L_{\rm bol}$, and physically valid covering factors $0 < f_{c,\rm req} \le 1$, pure Baskin & Laor (2018) dust-driven disk inflation ($\mathrm{CF}_{\rm BL18}^{\rm dyn} \propto M_{\rm BH}^{+0.33}\lambda_{\rm Edd}^{+0.18}\epsilon^{-0.67}(Z/Z_\odot)^{+0.51}$) matches SMBH quasars within $1.2\times$ ($Z=5\,Z_\odot$; $2.6\times$ at $Z=Z_\odot$) but still underpredicts required covering factors by **$73.4$–$258.6\times$** in **RGG 118** ($41.5$–$66.8\times$ even if $K_X = 30$–$48$) and by **$21.4$–$183.9\times$** in **NGC 4395** across all three published mass determinations ($9.1\times 10^3$, $1.7\times 10^4$, and $3.6\times 10^5\,M_\odot$) and both verified H$\alpha$ measurements ($1.43\times 10^{38}$ and $2.60\times 10^{38}\,\mathrm{erg\,s^{-1}}$), while failing the dust-clearance criterion $\lambda_{\rm Edd}(Z/Z_\odot) > 0.025$ in every sub-Eddington case. Non-dusty BLR launching (e.g., hydromagnetic disk winds satisfying Elitzur & Ho 2009's bound by $99$–$1150\times$) is therefore required in sub-Eddington IMBHs.

5. **Conditional $\Phi_H$ dependence of broad-line widths, the $R$–$L$ relation, and SMBH diagnostic biases (calibrated to Woo et al. 2019):** Both the kinematic width-cut mass $M_{\rm pinch}(\Phi_H)$ and the photoionization-to-Bentz radius ratio $R_{\rm ion}/R_{\rm Bentz}$ depend strongly on the assumed BLR ionizing flux $\Phi_H$: varying $\log(\Phi_H/\mathrm{cm^{-2}\,s^{-1}})$ from $19$ to $21$ shifts $\log(M_{\rm pinch}/M_\odot)$ from **$5.05$ to $2.72$** (`bare_nt`, $\dot m = 0.0206$; or $4.74 \to 2.70$ in `qsosed` $\dot m = 0.025$) and cuts $R_{\rm ion}/R_{\rm Bentz}$ by $10\times$. Tested directly against **Woo et al. (2019)**'s measured NGC 4395 H$\alpha$ reverberation lag ($\tau = 83 \pm 14\,\mathrm{min}$), fixing $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ overpredicts the lag by **$3.48$–$3.79\times$** at $9.1\times 10^3\,M_\odot$ ($288.9$–$314.3\,\mathrm{min}$), **$2.27\times$** at Cho et al. (2021)'s updated $1.7\times 10^4\,M_\odot$ ($188.7\,\mathrm{min}$ at $L_{\rm bol}=5.4\times 10^{40}$; $4.85\times$ at $9.9\times 10^{40}$), and $R_{\rm sub} = 398.6\,\mathrm{min}$ ($4.80\times$). Reproducing $\tau = 83 \pm 14\,\mathrm{min}$ with our `qsosed` SED requires a more compact, higher-flux BLR with $\Phi_H = 1.21^{+0.54}_{-0.32}\times 10^{21}\,\mathrm{cm^{-2}\,s^{-1}}$ ($\log\Phi_H = 21.08$) at $9.1\times 10^3\,M_\odot$ or $5.17^{+2.31}_{-1.38}\times 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ ($\log\Phi_H = 20.71$) at $1.7\times 10^4\,M_\odot$ (simultaneously raising predicted $\mathrm{FWHM}$ at $9.1\times 10^3\,M_\odot$ from $446$ to $867\,\mathrm{km\,s^{-1}}$ for $f_{\rm vir}=1.075$, or $1002\,\mathrm{km\,s^{-1}}$ for Woo et al.'s $f_{\rm FWHM}=0.806$). We therefore **withdraw** the unqualified claim that Bentz et al. (2013) underestimates IMBH radii by $3.6$–$9.2\times$: evaluated at NGC 4395's observed $\lambda L_{5100} = 5.75\times 10^{39}\,\mathrm{erg\,s^{-1}}$ (Cho et al. 2020), Bentz et al. (2013) *overpredicts* the lag ($249.5$–$266.2\,\mathrm{min}$, $-0.48$ to $-0.51\,\mathrm{dex}$); evaluated at our model disk $\lambda L_{5100}$, Bentz et al. (2013) gives $53.7$–$79.3\,\mathrm{min}$ (close to $83 \pm 14\,\mathrm{min}$); and adopting the NGC 4395-calibrated $\log\Phi_H = 21.08$ lowers $R_{\rm ion}/R_{\rm Bentz}$ across $10^3$–$10^5\,M_\odot$ to **$1.03$–$2.63\times$**, while shifting Reines et al. (2013) single-epoch virial masses upward by **$+0.64$ to $+0.73\,\mathrm{dex}$** (mirroring NGC 4395's empirical $+0.76$ to $+1.03\,\mathrm{dex}$ offset between Reines et al.'s $\log M = 4.99$ and Cho et al. / Woo et al.'s RM masses). Across $10^3$–$10^5\,M_\odot$, the BLR nebular continuum overtakes the disk at $6563\,\text{\AA}$ below $\log(M_{\rm neb}/M_\odot) = 4.35$ (capping bare-AGN $\mathrm{EW}(\mathrm{H}\alpha)$ at $2{,}590$–$5{,}813\,\text{\AA}$), optical $K_{5100} \approx 9$ underestimates $L_{\rm bol}$ by $9$–$114\times$, and the thermal EUV hardness surge accounts for He II $\lambda 4686$ outperforming BPT in Wasleske & Baldassare (2024) ($146$ He II-only vs. $53$ BPT-only; McNemar $\chi^2 = 43.46, p = 4.32\times 10^{-11}$).

## Claim

partial result

We deliver a quantitatively verified, literature-anchored multi-state SED atlas, a benchmark-audited assessment of BLR formation and low-$\dot m$ disk truncation, a physically self-consistent FRADO deficit test ($0 < f_c \le 1$), broad H$\alpha$ equivalent-width calculations (including BLR nebular continuum and aperture-dependent host dilution), and a conditional bias audit of SMBH-calibrated AGN diagnostics parameterized explicitly by BLR ionizing flux $\Phi_H$ and tested against Woo et al. (2019)'s NGC 4395 lag measurement. It is a partial result rather than a full solution because (i) 3D radiation-MHD accretion-disk/corona and hydromagnetic-wind simulations (determining $r_{\rm tr}$, $L_{\rm diss,hot}$, and wind mass-loading from first principles across spin $a^*$ and magnetic flux), (ii) full NLTE multi-zone Cloudy radiative transfer for collisionally enhanced Balmer decrements and metal lines, and (iii) direct reverberation-mapping lags for a larger IMBH sample beyond NGC 4395 (needed to determine $\Phi_H(M_{\rm BH}, \dot m)$ empirically) remain open.

## Which open part

This addresses all four open parts of PC-4043 as posed in Greene, Strader & Ho (2020) and left unresolved after Wasleske & Baldassare (2024), Cann et al. (2024), Arcodia et al. (2024), and Plat et al. (2026):
1. **Emergent SED & ionizing continuum across accretion states**, extending beyond Plat et al. (2026) (`2609.12062`, canonical-corona $\log\dot m \in [-1.5, 2]$) to include bare thermal disks (`bare_nt`), corona-weak disks, heavily truncated ADAF/RIAF states, and mildly truncated hybrid disks ($r_{\rm tr} \sim 30$–$40\,R_g$) tested directly against RGG 118 and NGC 4395.
2. **Gas and accretion conditions for BLR formation and persistence** across $10^3$–$10^5\,M_\odot$, confronting ADAF truncation, Nicastro (2000), Elitzur & Ho (2009), and Baskin & Laor (2018)/FRADO against verified IMBH benchmarks using strictly physically valid ($0 < f_c \le 1$) models.
3. **Presence and strength of broad H$\alpha$ relative to the local continuum**, quantifying bare-disk, BLR-nebular-continuum-capped, FRADO-suppressed, and aperture/distance-dependent host-diluted equivalent widths together with the $\Phi_H$-conditional kinematic selection scaling.
4. **Conditional evaluation of SMBH-calibrated AGN diagnostics** ($K_{5100}$, Bentz et al. 2013 $R$–$L_{5100}$, Greene & Ho 2005 and Reines et al. 2013 virial $M_{\rm BH}$, Lusso & Risaliti 2017/2016 $\alpha_{\rm ox}$, eROSITA X-ray selection, and optical He II vs. BPT diagnostics) directly calibrated against NGC 4395's measured H$\alpha$ lag (Woo et al. 2019; Cho et al. 2020, 2021), RGG 118 (Baldassare et al. 2015), POX 52 (Thornton et al. 2008), and Wasleske & Baldassare (2024).

## Derivation

### 1. Multi-State Accretion Disk–Corona SED Model ($10^3$–$10^5\,M_\odot$, $\dot m \in [10^{-4}, 10]$)

All accretion parameters follow published formulations for a Schwarzschild black hole ($a^* = 0$, $r_{\rm ISCO} = 6$, $R_g = GM_{\rm BH}/c^2$, $L_{\rm Edd} = 4\pi G M_{\rm BH} m_p c / \sigma_T = 1.2571\times 10^{38}\,(M_{\rm BH}/M_\odot)\,\mathrm{erg\,s^{-1}}$, asymptotic efficiency $\eta_\infty = 1 - \sqrt{8/9} = 0.057191$). From the Page & Thorne (1974) Schwarzschild geodesic functions, the relativistic flux factor is the closed-form identity:
$$f_{\rm NT}(r) = \frac{1}{\sqrt{r}\,(1 - 3/r)}\left[\sqrt{r} - \sqrt{6} - \frac{\sqrt{3}}{2}\ln\!\left(\frac{(\sqrt{r}-\sqrt{3})(\sqrt{6}+\sqrt{3})}{(\sqrt{r}+\sqrt{3})(\sqrt{6}-\sqrt{3})}\right)\right],$$
yielding local disk flux $F_{\rm NT}(R) = \frac{3GM_{\rm BH}\dot M}{8\pi R^3} f_{\rm NT}(r)$ with $\dot M = \dot m L_{\rm Edd}/(\eta_{\rm loc} c^2)$ and $\eta_{\rm loc} = \frac{3}{2}\int_6^\infty r^{-2} f_{\rm NT}(r)\,dr = 0.058287$ (matching Kubota & Done 2018 Eq. 2 normalization so $2\int_{R_{\rm ISCO}}^\infty 2\pi R F_{\rm NT}\,dR = \dot m L_{\rm Edd}$). The outer disk terminates at the Laor & Netzer (1989) self-gravity radius $r_{\rm sg} = 2150\,(M_{\rm BH}/10^9\,M_\odot)^{-2/9}\dot m^{4/9}\alpha^{2/9}$ ($\alpha = 0.1$, bounded below at $500\,R_g$; energy conservation is checked at $r_{\rm out} = 10^5\,R_g$). Five accretion configurations span $\dot m \in [10^{-4}, 10]$:

- **Canonical sub-Eddington `qsosed` ($\dot m \in (0.02, 1]$, Kubota & Done 2018, `1804.00171`):** Hot corona over $r_{\rm ISCO} \le r \le r_{\rm hot}$ solving $2\int_{R_{\rm ISCO}}^{R_{\rm hot}} 2\pi R F_{\rm NT}\,dR = L_{\rm diss,hot} = 0.02\,L_{\rm Edd}$ ($r_{\rm hot} = 23.56\,R_g$ at $\dot m = 0.05$ and $8.93\,R_g$ at $\dot m = 0.50$, matching Kubota & Done 2018's quoted $23$ and $9$). Lamppost reprocessing ($H = \min(r_{\rm hot}, 100)R_g$, albedo $a = 0.3$) and seed-photon interception $L_{\rm seed}$ are iterated to $< 10^{-7}$ for $L_{\rm hot} = L_{\rm diss,hot} + L_{\rm seed}$ and $\Gamma_{\rm hot} = \frac{7}{3}(L_{\rm diss,hot}/L_{\rm seed})^{-0.1}$; the warm zone ($r_{\rm hot} \le r \le 2r_{\rm hot}$) uses $\Gamma_{\rm warm}=2.5, kT_{e,\rm warm}=0.2\,\mathrm{keV}$; the hot corona uses $kT_{e,\rm hot}=100\,\mathrm{keV}$; outer rings ($r \ge r_{\rm warm}$) emit blackbodies $B_\nu(T_{\rm eff}(R))$.
- **Corona-weak (`f_hot = 10^-3 L_bol`) and Corona-free bare NT disk (`bare_nt`):** Directly tests the missing-corona interpretation of Arcodia et al. (2024) and untruncated sub-0.02 thin disks.
- **Super-Eddington slim disk (`agnslim`, $\dot m \in (1, 10]$, Kubota & Done 2019, `1905.02920`; Plat et al. 2026):** Flux is advection-capped at $F_{\rm Edd}(R) = L_{\rm Edd}/(4\pi R^2)$, first touching $F_{\rm NT}$ at $\dot m_{\rm crit} = 2.384$ at $r = 17.54\,R_g$ (published: $2.39$ at $17.5\,R_g$), with $r_{\rm in}$ migrating inward toward $2\,R_g$ for $\dot m > 6$ and $r_{\rm hot}=10, r_{\rm warm}=20, \Gamma_{\rm warm}=2.7, \Gamma_{\rm hot}=2.4$.
- **Heavily truncated ADAF/RIAF (`adaf`, $\dot m \le 0.02$, Trump et al. 2011; Kubota & Done 2018):** Outer disk truncated at $r_{\rm tr} = \min[100(0.02/\dot m), r_{\rm out}]$, inner flow radiating with efficiency $\eta_{\rm ADAF} = \eta(\dot m/0.02)$ as a $\Gamma = 1.70$, $kT_e = 100\,\mathrm{keV}$ Comptonized power law seeded at the Mahadevan (1997) synchrotron peak.
- **Hybrid mildly truncated disk + corona (`trunc`, free $r_{\rm tr}$ at matched $L_{\rm bol}$):** Outer NT disk from $r_{\rm tr}$ to $r_{\rm out}$ plus inner $\Gamma = 1.70$ hard X-ray power law carrying $L_{\rm hard} = L_{\rm bol} - L_{\rm disk}$, introduced specifically to test what inner truncation radii are permitted by observed broad H$\alpha$ and $2$–$10\,\mathrm{keV}$ X-rays in sub-0.02 IMBHs (RGG 118 and NGC 4395 at $3.6\times 10^5\,M_\odot$).

**Asymptotic Rayleigh–Jeans scaling:** Integrating $\pi B_\nu(T(R))$ over $R$ with $T(R)\propto (M_{\rm BH}\dot M)^{1/4}R^{-3/4}$ yields $\lambda L_\lambda(\lambda_{\rm opt}) \propto M_{\rm BH}^{4/3}\dot m^{2/3}\eta^{-2/3}$, hence
$$K_{5100} \equiv \frac{L_{\rm bol}}{\lambda L_{5100}} \propto M_{\rm BH}^{-1/3}\,\dot m^{+1/3}\,\eta^{+2/3}$$
(confirmed numerically at slope $-0.3178$ across $10^3$–$10^8\,M_\odot$ for an untruncated bare NT disk). Simultaneously $T_{\max} \propto M_{\rm BH}^{-1/4}\dot m^{1/4}$ sweeps the ionizing peak across $54.4\,\mathrm{eV}$ ($\mathrm{He}^+$), $97.1\,\mathrm{eV}$ ($\mathrm{Ne}^{3+}$), and $235\,\mathrm{eV}$ ($\mathrm{Fe}^{8+}$), raising $\langle E_{\rm ion}\rangle = L_{\rm ion}/Q(\mathrm{H}^0)$ from $34.0\,\mathrm{eV}$ ($10^8\,M_\odot, \dot m=0.2$) to $95.0\,\mathrm{eV}$ ($10^4\,M_\odot$) and $193.5\,\mathrm{eV}$ ($10^3\,M_\odot, \dot m=1$).

| State | $\log(M_{\rm BH}/M_\odot)$ | $\dot m$ | $\log L_{\rm bol}$ | $K_{5100}$ | $\log Q(\mathrm{H}^0)$ | $Q(\mathrm{He}^+)/Q(\mathrm{H}^0)$ | $Q(\mathrm{Fe}^{8+})/Q(\mathrm{H}^0)$ | $\langle E_{\rm ion}\rangle$ (eV) | $\alpha_{\rm ox}$ | $\log L_{0.5-2}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `adaf` | 3.0 | 0.001 | 36.80 | 319.2 | 45.90 | 0.3823 | 0.13406 | 484.5 | $-0.65$ | 35.78 |
| `adaf` | 4.0 | 0.010 | 39.84 | 61.2 | 49.33 | 0.1280 | 0.04447 | 174.4 | $-0.96$ | 38.74 |
| `qsosed` | 3.0 | 0.050 | 39.86 | 491.9 | 49.54 | 0.4957 | 0.06091 | 127.7 | $-0.69$ | 38.79 |
| `qsosed` | 3.0 | 1.000 | 41.12 | 1026.0 | 50.62 | 0.6863 | 0.26184 | 193.5 | $-0.57$ | 40.61 |
| `qsosed` | 4.0 | 0.050 | 40.86 | 195.5 | 50.68 | 0.3458 | 0.03042 | 90.0 | $-0.83$ | 39.73 |
| `qsosed` | 4.0 | 0.200 | 41.43 | 278.7 | 51.24 | 0.5038 | 0.05812 | 95.0 | $-0.87$ | 40.26 |
| `qsosed` | 4.0 | 1.000 | 42.12 | 423.7 | 51.82 | 0.5955 | 0.13203 | 122.0 | $-0.87$ | 41.16 |
| `qsosed` | 5.0 | 0.050 | 41.86 | 80.7 | 51.77 | 0.2004 | 0.01980 | 68.3 | $-0.97$ | 40.68 |
| `qsosed` | 5.0 | 0.200 | 42.43 | 117.0 | 52.38 | 0.3582 | 0.02144 | 65.4 | $-1.02$ | 41.12 |
| `qsosed` | 8.0 | 0.200 | 45.42 | 11.4 | 55.44 | 0.0818 | 0.00756 | 34.0 | $-1.42$ | 43.86 |
| `bare_nt` | 4.0 | 0.050 | 40.80 | 179.9 | 50.74 | 0.4325 | 0.02161 | 66.9 | $-5.20$ | 38.03 |
| `bare_nt` | 4.0 | 0.200 | 41.40 | 259.7 | 51.25 | 0.5141 | 0.05965 | 85.9 | $-3.40$ | 39.62 |
| `bare_nt` | 5.0 | 0.050 | 41.79 | 74.5 | 51.88 | 0.2759 | 0.00122 | 45.7 | $-10.09$ | 36.16 |
| `agnslim` | 4.0 | 3.000 | 42.55 | 525.3 | 52.19 | 0.6286 | 0.17061 | 142.9 | $-0.74$ | 41.74 |
| `agnslim` | 4.0 | 10.00 | 42.77 | 367.2 | 52.47 | 0.5672 | 0.11349 | 121.2 | $-0.73$ | 41.88 |

### 2. Benchmark Contradiction Audit: Why a Rigid $\dot m \ge 0.02$ Floor Fails and How Truncated IMBH Disks Still Ionize Hydrogen

Confronting our accretion-state model directly with the two best-studied low-luminosity broad-line IMBHs exposes why a universal broad-line boundary at $\dot m \ge 0.02$ and $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ cannot hold:

1. **RGG 118 (Baldassare et al. 2015, `1506.07531`):** With $M_{\rm BH} = 5.0\times 10^4\,M_\odot$ (Model C: $5.4\times 10^4$, range $2.7$–$6.2\times 10^4\,M_\odot$), Chandra $L_{2-10} = 4.0\times 10^{39}\,\mathrm{erg\,s^{-1}}$, nominal $L_{\rm bol} = 10\,L_{2-10} = 4.0\times 10^{40}\,\mathrm{erg\,s^{-1}}$ ($\lambda_{\rm Edd} = 0.0064 < 0.02$), observed broad $L_{\rm H\alpha} = 3.5\times 10^{38}\,\mathrm{erg\,s^{-1}}$ ($3$–$4\times 10^{38}$), and $\mathrm{FWHM} = 790\,\mathrm{km\,s^{-1}}$ ($543$–$855\,\mathrm{km\,s^{-1}}$):
   - Our heavily truncated `adaf` model matched to $L_{\rm bol} = 4.0\times 10^{40}\,\mathrm{erg\,s^{-1}}$ ($\dot m = 0.0108$, $r_{\rm tr} = 184.6\,R_g$) predicts only $L_{\rm H\alpha}(f_c = 0.30) = 4.85\times 10^{37}\,\mathrm{erg\,s^{-1}}$ ($7.2\times$ below observed; or $5.45\times 10^{37}\,\mathrm{erg\,s^{-1}}$ at $\dot m = \sqrt{0.02\lambda_{\rm Edd}} = 0.0113$, $L_{\rm bol}=4.32\times 10^{40}$), requiring an impossible covering factor $f_{c,\rm req} = 2.16 > 1$.
   - Conversely, an untruncated thin thermal disk (`bare_nt`, $\dot m = 0.0065$) yields $L_{\rm H\alpha}(0.30) = 2.88\times 10^{38}\,\mathrm{erg\,s^{-1}}$ ($f_{c,\rm req} = 0.364 \le 1$, $\mathrm{FWHM}(\Phi_{20}) = 962\,\mathrm{km\,s^{-1}}$). More realistically, a **mildly truncated hybrid disk + $\Gamma = 1.7$ inner corona** matched to *both* $L_{\rm bol} = 4.0\times 10^{40}$ and Chandra $L_{2-10} = 4.0\times 10^{39}\,\mathrm{erg\,s^{-1}}$ uniquely fixes $r_{\rm tr} = 36.6\,R_g$ ($L_{\rm disk}/L_{\rm bol} = 0.424$), giving $L_{\rm H\alpha}(0.30) = 1.51\times 10^{38}\,\mathrm{erg\,s^{-1}}$ and matching observed broad H$\alpha$ at a physically valid $f_{c,\rm req} = 0.694 \le 1$ (truncation beyond $r_{\rm tr,\max} = 58.4\,R_g$ violates $f_c \le 1$).
   - **Physical mechanism:** Even when a sub-0.02 disk truncates to $r_{\rm tr} = 30\,R_g$ at $\dot m = 0.0064$, the $T_{\rm eff} \propto M_{\rm BH}^{-1/4}$ scaling keeps an IMBH inner rim far above the $13.6\,\mathrm{eV}$ Lyman edge ($T_{\rm eff}(30\,R_g) = 142{,}656\,\mathrm{K}$, Wien peak $2.82kT = 34.7\,\mathrm{eV}$ at $5\times 10^4\,M_\odot$, and $87{,}088\,\mathrm{K}$, $21.2\,\mathrm{eV}$ at $3.6\times 10^5\,M_\odot$), whereas an identically truncated $10^8\,M_\odot$ SMBH drops to $21{,}332\,\mathrm{K}$ ($5.2\,\mathrm{eV}$), quenching Lyman-continuum ionization. Thus the SMBH $\dot m \approx 0.01$–$0.02$ ADAF broad-line cutoff does *not* rigidly extinguish broad H$\alpha$ in $10^4$–$10^5\,M_\odot$ black holes unless $r_{\rm tr}$ exceeds $\sim 60\,R_g$.

2. **NGC 4395 across all three published masses:** Using verified primary broad H$\alpha$ luminosities at $D = 4.4\,\mathrm{Mpc}$—$L_{\rm H\alpha} = 1.43\times 10^{38}\,\mathrm{erg\,s^{-1}}$ from Reines et al. (2013) Table 2/6 ($\log L_{\rm H\alpha} = 38.15$, SDSS) and $2.60\times 10^{38}\,\mathrm{erg\,s^{-1}}$ from Kraemer et al. (1999) Table 2 (Lick/HST FOS, $2.91\times 10^{38}$ dereddened)—and SED-integrated $L_{\rm bol} = 5.4\times 10^{40}\,\mathrm{erg\,s^{-1}}$ (Peterson et al. 2005; Moran et al. 1999 scaled to $4.4\,\mathrm{Mpc}$; up to $9.9\times 10^{40}$ in Brum et al. 2019 / Cho et al. 2020):
   - At Peterson et al. (2005)'s $M_{\rm BH} = 3.6\times 10^5\,M_\odot$ ($\lambda_{\rm Edd} = 0.0012 \ll 0.02$), deeply truncated `adaf` ($r_{\rm tr} = 422\,R_g$) again fails ($L_{\rm H\alpha}(0.30) = 3.18\times 10^{37}\,\mathrm{erg\,s^{-1}}$, $f_{c,\rm req} = 1.35$–$2.45 > 1$), while an untruncated (`bare_nt`, $f_c = 0.106$–$0.192$) or mildly truncated disk ($r_{\rm tr} = 30\,R_g$, $L_{2-10} = 4.94\times 10^{39}\,\mathrm{erg\,s^{-1}}$, $f_c = 0.306$–$0.556$) readily powers the broad H$\alpha$.
   - At Woo et al. (2019)'s $M_{\rm BH} = 9.1\times 10^3\,M_\odot$ ($\dot m = 0.047$, `qsosed`), our previous fixed-$\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ assumption predicted $R_{\rm ion} = 314.3\,\mathrm{lt\text{-}min}$ and $\mathrm{FWHM} = 445.8\,\mathrm{km\,s^{-1}}$ (below the $500\,\mathrm{km\,s^{-1}}$ cut, whereas Woo et al. 2019 observe $1003 \pm 3\,\mathrm{km\,s^{-1}}$ and Reines et al. 2013 observe $1288\,\mathrm{km\,s^{-1}}$). Moreover, NGC 4395 ($\log M = 3.96$) lies below the former $f_{\rm fib} = 0.30$ host-dilution apex ($\log M = 4.07$–$4.36$) only because $f_{\rm fib} = 0.30$ applies to a $3''$ SDSS fiber at $z \sim 0.03$ ($\sim 1.9\,\mathrm{kpc}$, giving $\mathrm{EW}_{\rm obs} = 7.8\,\text{\AA}$ at $f_c = 0.245$), whereas at NGC 4395's distance ($D = 4.4\,\mathrm{Mpc}$, $3'' \approx 64\,\mathrm{pc}$, $f_{\rm fib} \sim 0.01$) the same model yields $\mathrm{EW}_{\rm obs} = 218.7\,\text{\AA}$.

### 3. Conditional $\Phi_H$ Sensitivity and Direct Test Against Woo et al. (2019)'s NGC 4395 Lag

For a virialized BLR at photoionization radius $R_{\rm ion}(\Phi_H) = [Q(\mathrm{H}^0)/(4\pi\Phi_H)]^{1/2}$, the Keplerian line width is $\mathrm{FWHM} = \sqrt{GM_{\rm BH}/(f_{\rm vir} R_{\rm ion})}$ ($f_{\rm vir} = 1.075$, corresponding to $\epsilon = 1$ in Reines et al. 2013). Because $Q(\mathrm{H}^0) \propto M_{\rm BH}\dot m / \langle E_{\rm ion}\rangle$, $\mathrm{FWHM} \propto M_{\rm BH}^{1/4}\dot m^{-1/4}\Phi_H^{+1/4}\langle E_{\rm ion}\rangle^{1/4}$, so the conditional intersection mass where $\mathrm{FWHM}(\dot m_{\min}) = v_{\min}$ scales sensitively as $M_{\rm pinch} \propto \Phi_H^{-1}\,\dot m_{\min}\,v_{\min}^{4}\,f_{\rm vir}^{2}$ (slightly steeper than $\Phi_H^{-1}$ numerically because $\langle E_{\rm ion}\rangle$ rises as $M_{\rm BH}$ falls). Likewise, $R_{\rm ion}/R_{\rm Bentz} \propto \Phi_H^{-1/2}$ and single-epoch virial mass offsets shift by $+0.515\,\mathrm{dex}$ per $+1\,\mathrm{dex}$ increase in $\Phi_H$ (since $\Delta\log M_{\rm R13} \propto 2.06\log\mathrm{FWHM} \propto +0.515\log\Phi_H$).

**Direct calibration against Woo et al. (2019, `1905.00145`) and Cho et al. (2020, `2002.08028`; 2021, `2108.07756`):**
NGC 4395 provides the only direct Balmer reverberation lag in the IMBH regime, $\tau_{\rm obs} = 83 \pm 14\,\mathrm{min}$ ($c\tau = 1.49\times 10^{14}\,\mathrm{cm}$), together with HST/ground nuclear $\lambda L_{5100,\rm AGN} = (5.75 \pm 0.40)\times 10^{39}\,\mathrm{erg\,s^{-1}}$ (Cho et al. 2020):

| NGC 4395 Model Configuration | $R_{\rm ion}(\Phi_{20})$ (min) | $R(\Phi_{20}) / 83\,\mathrm{min}$ | Lag-Calibrated $\Phi_H$ ($\mathrm{cm^{-2}\,s^{-1}}$) | $\log\Phi_H$ | $\mathrm{FWHM}(83\,\mathrm{min})$ ($f=1.075$ / $0.806$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Woo+19 ($9.1\times 10^3\,M_\odot$, `qsosed`, $L_{\rm bol}=5.4\times 10^{40}$) | 288.9 | $3.48\times$ | $1.21^{+0.54}_{-0.32}\times 10^{21}$ | 21.08 | $867$ / $1002\,\mathrm{km\,s^{-1}}$ |
| Cho+21 ($1.7\times 10^4\,M_\odot$, `qsosed`, $L_{\rm bol}=5.4\times 10^{40}$) | 188.7 | $2.27\times$ | $5.17^{+2.31}_{-1.38}\times 10^{20}$ | 20.71 | $1186$ / $1369\,\mathrm{km\,s^{-1}}$ |
| Cho+21 ($1.7\times 10^4\,M_\odot$, `qsosed`, $L_{\rm bol}=9.9\times 10^{40}$) | 402.6 | $4.85\times$ | $2.35^{+1.05}_{-0.63}\times 10^{21}$ | 21.37 | $1186$ / $1369\,\mathrm{km\,s^{-1}}$ |
| Peterson+05 ($3.6\times 10^5\,M_\odot$, `bare_nt`, $L_{\rm bol}=5.4\times 10^{40}$) | 440.4 | $5.31\times$ | $2.82^{+1.25}_{-0.76}\times 10^{21}$ | 21.45 | $5456$ / $6301\,\mathrm{km\,s^{-1}}$ |

Every model at $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ (as well as the compact hot-graphite dust-sublimation radius $R_{\rm sub} = 0.1\,L_{46}^{1/2}\,\mathrm{pc} = 398.6\,\mathrm{min} = 4.80\times$ observed at $L_{\rm bol} = 5.4\times 10^{40}\,\mathrm{erg\,s^{-1}}$) substantially overpredicts NGC 4395's $83 \pm 14\,\mathrm{min}$ lag. Meanwhile, Bentz et al. (2013) evaluated at Cho et al. (2020)'s *observed* $\lambda L_{5100} = 5.75\times 10^{39}\,\mathrm{erg\,s^{-1}}$ gives $266.2\,\mathrm{min}$ (*All*, $-0.51\,\mathrm{dex}$) or $249.5\,\mathrm{min}$ (*Clean+ExtCorr*, $-0.48\,\mathrm{dex}$, matching Cho et al. 2020), i.e., a $3.0$–$3.2\times$ *overprediction*; evaluated at our *model disk* (disk+nebular) $\lambda L_{5100}$, Bentz et al. (2013) yields $53.7$ ($61.0$)$\,\mathrm{min}$ at $9.1\times 10^3\,M_\odot$ and $73.7$ ($79.3$)$\,\mathrm{min}$ at $1.7\times 10^4\,M_\odot$—within $0.3$–$2.1\sigma$ of the measured $83 \pm 14\,\mathrm{min}$! Consequently, an unconditional $3.6$–$9.2\times$ underestimate by Bentz et al. (2013) is **not established**. The full conditional sensitivity across $\log\Phi_H \in [18, 22]$ is:

| $\log(\Phi_H/\mathrm{cm^{-2}\,s^{-1}})$ | $\log M_{\rm pinch}$ (`bare_nt`, $0.0206$) | $\log M_{\rm pinch}$ (`qsosed`, $0.025$) | $\log M_{\rm pinch}$ (`qsosed`, $0.05$) | $R_{\rm ion}/R_{\rm Bentz}$ ($10^3\,M_\odot$) | $R_{\rm ion}/R_{\rm Bentz}$ ($10^4\,M_\odot$) | $R_{\rm ion}/R_{\rm Bentz}$ ($10^5\,M_\odot$) | $R_{\rm ion}/R_{\rm Bentz}$ ($10^8\,M_\odot$) | $\Delta\log M_{\rm R13}$ ($10^4\,M_\odot$) | $\Delta\log M_{\rm GH05}$ ($10^4\,M_\odot$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 18.00 | 6.10 | 5.62 | 6.29 | 89.66 | 63.04 | 43.52 | 10.74 | $-0.90$ | $-1.41$ |
| 19.00 | 5.05 | 4.74 | 5.30 | 28.35 | 19.93 | 13.76 | 3.40 | $-0.39$ | $-0.90$ |
| 20.00 (SMBH anchor) | 3.92 | 3.77 | 4.22 | 8.97 | 6.30 | 4.35 | 1.07 | $+0.13$ | $-0.38$ |
| 20.71 (NGC 4395 Cho+21) | 3.07 | 3.01 | 3.40 | 3.94 | 2.77 | 1.91 | 0.47 | $+0.50$ | $-0.02$ |
| 21.00 | 2.72 | 2.70 | 3.06 | 2.84 | 1.99 | 1.38 | 0.34 | $+0.64$ | $+0.13$ |
| 21.08 (NGC 4395 Woo+19) | 2.62 | 2.60 | 2.96 | 2.58 | 1.81 | 1.25 | 0.31 | $+0.69$ | $+0.17$ |
| 22.00 | 1.49 | 1.55 | 1.85 | 0.90 | 0.63 | 0.44 | 0.11 | $+1.16$ | $+0.65$ |

*(Radii and mass biases in columns 5–10 evaluated for `qsosed` at $\dot m = 0.20, f_c = 0.30$.)*

Note the independent empirical cross-check in row $\log\Phi_H = 20.71$–$21.08$: if IMBH BLRs are indeed $\sim 2.3$–$3.5\times$ more compact than $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ predicts, Reines et al. (2013)'s single-epoch formula overestimates $M_{\rm BH}$ by $+0.50$ to $+0.69\,\mathrm{dex}$—in the same direction and nearly the same magnitude as NGC 4395's observed $+0.76$ to $+1.03\,\mathrm{dex}$ discrepancy between Reines et al. (2013) Table 6 ($\log M_{\rm R13} = 4.99$ from $\log L_{\rm H\alpha}=38.15, \mathrm{FWHM}=1288\,\mathrm{km\,s^{-1}}$) and Cho et al. (2021) ($\log M = 4.23$) / Woo et al. (2019) ($\log M = 3.96$). (An alternative way to shorten $R_{\rm ion}$ in NGC 4395 without raising $\Phi_H$ is intrinsic EUV attenuation between disk and BLR by $5$–$12\times$, as suggested in Kraemer et al. 1999, though strong EUV attenuation would simultaneously raise required $f_c$.)

### 4. BLR Formation Criteria and Self-Consistent FRADO Audit

We evaluate physical BLR formation mechanisms across $(M_{\rm BH}, \dot m, Z)$:
1. **Radiation-to-gas pressure wind transition (Nicastro 2000 Eq. 1):** $r_{\rm tran} > r_{\rm ISCO}=6$ requires $\dot m > \eta(6/15.2)^{21/16}(\alpha M_{\rm BH}/M_\odot)^{-1/8}$, rising from $0.0023$ ($10^8\,M_\odot$) to $0.0054$ ($10^5\,M_\odot$), $0.0073$ ($10^4\,M_\odot$), and $0.0097$ ($10^3\,M_\odot$).
2. **Hydromagnetic disk-wind bound (Elitzur & Ho 2009):** $L_{\rm bol} > 5\times 10^{39}(M_{\rm BH}/10^7\,M_\odot)^{2/3}\,\mathrm{erg\,s^{-1}}$, or $\lambda_{\rm Edd} > 3.98\times 10^{-5}(M_{\rm BH}/10^4\,M_\odot)^{-1/3}$ ($1.85\times 10^{-5}$ to $8.57\times 10^{-5}$ across $10^5 \to 10^3\,M_\odot$), satisfied by $274\times$ in RGG 118, $99\times$ in NGC 4395 ($3.6\times 10^5\,M_\odot$), and $1150\times$ in NGC 4395 ($9.1\times 10^3\,M_\odot$).
3. **Dust-inflated accretion disk / FRADO (Czerny & Hryniewicz 2011; Baskin & Laor 2018):** Baskin & Laor (2018) Eq. (33) gives $(H_{\rm max}/R_{\rm max})_{\rm stat} = 0.013\,L_{46}^{0.18} M_8^{0.15} \epsilon^{-0.67} (Z/Z_\odot)^{0.51}$, dynamic inflation factor $0.23/0.14 = 1.643$, covering factor $\mathrm{CF}_{\rm BL18}^{\rm dyn} = (H/R)/\sqrt{1+(H/R)^2}$, and dust-free emission criterion $\lambda_{\rm Edd}(Z/Z_\odot) > 0.025$ (Sec. 4.3; dust absorption sets in below $0.0065$).

Using $L_{\rm H\alpha} = f_c\,C_{\rm LOC}\cdot 0.451\,h\nu_{\rm H\alpha}\,Q(\mathrm{H}^0)$ with $C_{\rm LOC} = 1.2583$ calibrated at the SMBH anchor ($10^8\,M_\odot, \dot m=0.20, f_c=0.30$ vs. Greene & Ho 2005 Eq. 1), **we enforce self-consistent $L_{\rm bol}$ matching and physical consistency $0 < f_{c,\rm req} \le 1$**. Every previously unphysical case (including the removed $586\times$ / $f_c = 1.67$ case from an unverified $L_{\rm H\alpha} = 10^{39}\,\mathrm{erg\,s^{-1}}$ and all heavy-truncation ADAF shortfalls with $f_{c,\rm req} > 1$) is excluded from the FRADO ratio:

| Physically Consistent Benchmark ($0 < f_{c,\rm req} \le 1$) | $M_{\rm BH}\,(M_\odot)$ | $L_{\rm bol}\,(\mathrm{erg\,s^{-1}})$ | $L_{\rm H\alpha}\,(\mathrm{erg\,s^{-1}})$ | $\lambda_{\rm Edd}$ | $Z/Z_\odot$ | $\lambda_{\rm Edd}Z$ | $\mathrm{CF}_{\rm BL18}^{\rm dyn}$ | $f_{c,\rm req}$ | FRADO Deficit |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| SMBH QSO anchor (`qsosed`, BL18 fid.) | $1.0\times 10^8$ | $2.66\times 10^{45}$ | $1.40\times 10^{43}$ | 0.2116 | 5.0 | 1.0578 (pass) | 0.2517 | 0.300 | $1.2\times$ |
| SMBH Seyfert 1 (`qsosed`, $Z_\odot$) | $1.0\times 10^8$ | $2.66\times 10^{45}$ | $1.40\times 10^{43}$ | 0.2116 | 1.0 | 0.2116 (pass) | 0.1137 | 0.300 | $2.6\times$ |
| **RGG 118** (`bare_nt`, $Z=0.3$) | $5.0\times 10^4$ | $4.0\times 10^{40}$ | $3.5\times 10^{38}$ | 0.0064 | 0.3 | 0.0019 (fail) | 0.0027 | 0.364 | **$135.7\times$** |
| **RGG 118** (`bare_nt`, $Z=1.0$ upper) | $5.0\times 10^4$ | $4.0\times 10^{40}$ | $3.5\times 10^{38}$ | 0.0064 | 1.0 | 0.0064 (fail) | 0.0050 | 0.364 | **$73.4\times$** |
| **RGG 118** ($r_{\rm tr}=36.6\,R_g$, $Z=0.3$) | $5.0\times 10^4$ | $4.0\times 10^{40}$ | $3.5\times 10^{38}$ | 0.0064 | 0.3 | 0.0019 (fail) | 0.0027 | 0.694 | **$258.6\times$** |
| **RGG 118** ($r_{\rm tr}=36.6\,R_g$, $Z=1.0$) | $5.0\times 10^4$ | $4.0\times 10^{40}$ | $3.5\times 10^{38}$ | 0.0064 | 1.0 | 0.0064 (fail) | 0.0050 | 0.694 | **$139.9\times$** |
| **RGG 118** ($K_X=30$, `bare_nt`, $Z=0.3$) | $5.0\times 10^4$ | $1.2\times 10^{41}$ | $3.5\times 10^{38}$ | 0.0191 | 0.3 | 0.0057 (fail) | 0.0033 | 0.136 | **$41.5\times$** |
| **RGG 118** ($K_X=48$, `qsosed`, $Z=0.3$) | $5.0\times 10^4$ | $1.9\times 10^{41}$ | $3.5\times 10^{38}$ | 0.0302 | 0.3 | 0.0091 (fail) | 0.0036 | 0.237 | **$66.8\times$** |
| **NGC 4395** (Woo+19, `qsosed`, R13 H$\alpha$) | $9.1\times 10^3$ | $5.4\times 10^{40}$ | $1.43\times 10^{38}$ | 0.0472 | 0.5 | 0.0236 (marg.) | 0.0028 | 0.245 | **$86.2\times$** |
| **NGC 4395** (Woo+19, `qsosed`, K99 H$\alpha$) | $9.1\times 10^3$ | $5.4\times 10^{40}$ | $2.60\times 10^{38}$ | 0.0472 | 0.5 | 0.0236 (marg.) | 0.0028 | 0.446 | **$156.7\times$** |
| **NGC 4395** (Cho+21, `qsosed`, R13 H$\alpha$) | $1.7\times 10^4$ | $5.4\times 10^{40}$ | $1.43\times 10^{38}$ | 0.0253 | 0.5 | 0.0126 (fail) | 0.0031 | 0.575 | **$183.9\times$** |
| **NGC 4395** (Cho+21, `qsosed`, $9.9\times 10^{40}$, K99) | $1.7\times 10^4$ | $9.9\times 10^{40}$ | $2.60\times 10^{38}$ | 0.0463 | 0.5 | 0.0232 (marg.) | 0.0035 | 0.230 | **$65.9\times$** |
| **NGC 4395** (P05, `bare_nt`, R13 H$\alpha$) | $3.6\times 10^5$ | $5.4\times 10^{40}$ | $1.43\times 10^{38}$ | 0.0012 | 0.5 | 0.0006 (fail) | 0.0049 | 0.106 | **$21.4\times$** |
| **NGC 4395** (P05, `bare_nt`, K99 H$\alpha$) | $3.6\times 10^5$ | $5.4\times 10^{40}$ | $2.60\times 10^{38}$ | 0.0012 | 0.5 | 0.0006 (fail) | 0.0049 | 0.192 | **$38.8\times$** |
| **NGC 4395** (P05, $r_{\rm tr}=30\,R_g$, R13 / K99) | $3.6\times 10^5$ | $5.4\times 10^{40}$ | $1.43$ / $2.60\times 10^{38}$ | 0.0012 | 0.5 | 0.0006 (fail) | 0.0049 | 0.306 / 0.556 | **$61.9\times$ / $112.5\times$** |

*Excluded ionizing-shortfall / state-mismatch cases ($f_{c,\rm req} > 1$, NOT included in the FRADO conclusion):* RGG 118 heavy-truncation `adaf` ($f_{c,\rm req} = 2.16$), NGC 4395 P05 heavy-truncation `adaf` ($1.35$–$2.45$), and non-simultaneous Cho+21 low-$L_{\rm bol}$ ($5.4\times 10^{40}$) paired with Kraemer+99 high-state H$\alpha$ ($1.05$). Across every physically valid case, pure Baskin & Laor (2018) dust inflation falls short by **$21.4$–$258.6\times$** ($1.3$–$2.4\,\mathrm{dex}$), establishing that sub-Eddington IMBH BLRs require non-dusty launching (such as hydromagnetic disk winds). Note also that Cho et al. (2020)'s nuclear $\lambda L_{5100} = 5.75\times 10^{39}\,\mathrm{erg\,s^{-1}}$ exceeds the self-consistent disk + BLR-nebular $5100\,\text{\AA}$ continuum by $15.9\times$ at $9.1\times 10^3\,M_\odot$ ($3.62\times 10^{38}$) and $9.7\times$ at $1.7\times 10^4\,M_\odot$ ($5.93\times 10^{38}$), vs. $1.6\times$ at $3.6\times 10^5\,M_\odot$ ($3.58\times 10^{39}$), pointing either to residual nuclear-star-cluster light (as cautioned by Cho et al. 2020) or a higher BH mass / non-standard optical-emitting outer disk.

### 5. BLR Nebular Continuum, Broad H$\alpha$ Equivalent Widths, and Conditional Diagnostic Bias Table

At BLR densities ($n_e \gg 10^4\,\mathrm{cm^{-3}}$, quenching two-photon emission), hydrogen free–bound (Paschen $n \ge 3$) and free–free emission derived from fundamental constants at $T_e = 10^4\,\mathrm{K}$ yields $\gamma_\nu(5695\,\text{\AA}) = 5.478\times 10^{-40}\,\mathrm{erg\,cm^3\,s^{-1}\,Hz^{-1}}$ (matching Osterbrock & Ferland 2006 Table 4.9 value $5.46\times 10^{-40}$ to $0.3\%$), $\gamma_\nu(5100\,\text{\AA}) = 4.08\times 10^{-40}$, and $\gamma_\nu(6563\,\text{\AA}) = 7.65\times 10^{-40}$. This gives $\lambda L_{6563}^{\rm neb}/L_{\rm H\alpha}^{\rm CaseB} = 0.99$ and an intrinsic nebular-continuum EW ceiling of $6{,}639\,\text{\AA}$ ($8{,}354\,\text{\AA}$ with $C_{\rm LOC} = 1.2583$). Because the disk optical continuum fades as $M_{\rm BH}^{4/3}$ relative to $Q(\mathrm{H}^0)$, the BLR nebular continuum overtakes the disk at $6563\,\text{\AA}$ below $\log(M_{\rm neb}/M_\odot) = 4.35$ ($\dot m = 0.2, f_c = 0.30$), capping bare-AGN $\mathrm{EW}_{\rm disk+neb}(\mathrm{H}\alpha)$ at $2{,}590$–$5{,}813\,\text{\AA}$ (vs. unphysical disk-only $3{,}753$–$19{,}107\,\text{\AA}$), whereas FRADO $f_c(M_{\rm BH}, \dot m, Z)$ suppresses intrinsic EW to $52.2$–$199.7\,\text{\AA}$. Adding typical cosmological SDSS host-galaxy dilution ($3''$ fiber fraction $f_{\rm fib} = 0.30$, Greene, Strader & Ho 2020 Table 1 $M_{\rm BH}$–$M_*$, $M_*/L_r = 1$) illustrates why single-fiber dwarf surveys lose contrast at low $M_{\rm BH}$ and low $\dot m$ while nearby nuclei like NGC 4395 ($f_{\rm fib} \ll 0.30$) remain bright.

Below we summarize the conditional diagnostic biases for `qsosed` ($f_c = 0.30$ vs. FRADO), comparing BOTH the SMBH-anchored $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ (`20`) and NGC 4395 Woo et al. (2019) lag-calibrated $\Phi_H = 1.21\times 10^{21}\,\mathrm{cm^{-2}\,s^{-1}}$ (`cal`), plus $\Delta\alpha_{\rm ox}^{\rm LR17}$ against Lusso & Risaliti (2017, quoted in Kubota & Done 2018 Eq. 6):

| $\log M_{\rm BH}$ | $\dot m$ | $K_{5100}$ | $L_{65}^{\rm neb}/L_{65}^{\rm disk}$ | $\mathrm{EW}_{\rm disk+neb}$ ($\text{\AA}$) | $\mathrm{EW}_{\rm FRADO}$ ($\text{\AA}$) | $\mathrm{EW}_{\rm obs}^{0.30}$ ($\text{\AA}$) | $R_{\rm ion}/R_{\rm Bentz}$ (`20` / `cal`) | $\Delta\log M_{\rm R13}$ (`20` / `cal`) | $\Delta\log M_{\rm R13}^{\rm FRD}$ (`20`) | $\Delta\log M_{\rm GH05}$ (`20`) | $\Delta\alpha_{\rm ox}^{\rm LR17}$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 3.0 | 0.05 | 491.9 | 1.72 | 5283 | 52.2 | 3.8 | 8.33 / 2.39 | $+0.18$ / $+0.73$ | $-0.97$ | $-0.47$ | $-0.26$ |
| 3.0 | 0.20 | 688.3 | 2.07 | 5637 | 79.7 | 12.7 | 8.97 / 2.58 | $+0.15$ / $+0.71$ | $-0.94$ | $-0.45$ | $-0.20$ |
| 3.0 | 1.00 | 1026.0 | 2.29 | 5813 | 116.2 | 46.3 | 9.17 / 2.63 | $+0.13$ / $+0.68$ | $-0.91$ | $-0.44$ | $-0.02$ |
| 4.0 | 0.05 | 195.5 | 0.91 | 3983 | 59.1 | 12.6 | 5.55 / 1.59 | $+0.15$ / $+0.71$ | $-0.84$ | $-0.40$ | $-0.22$ |
| 4.0 | 0.20 | 278.7 | 1.22 | 4591 | 99.9 | 45.3 | 6.30 / 1.81 | $+0.13$ / $+0.69$ | $-0.81$ | $-0.38$ | $-0.20$ |
| 4.0 | 1.00 | 423.7 | 1.42 | 4906 | 153.8 | 169.1 | 6.64 / 1.91 | $+0.10$ / $+0.66$ | $-0.78$ | $-0.36$ | $-0.13$ |
| 4.6 | 0.05 | 114.4 | 0.60 | 3143 | 61.6 | 24.5 | 4.29 / 1.23 | $+0.14$ / $+0.70$ | $-0.75$ | $-0.36$ | $-0.19$ |
| 4.6 | 0.20 | 164.8 | 0.87 | 3883 | 112.0 | 92.9 | 5.06 / 1.45 | $+0.12$ / $+0.67$ | $-0.73$ | $-0.34$ | $-0.18$ |
| 5.0 | 0.05 | 80.7 | 0.45 | 2590 | 62.2 | 37.0 | 3.58 / 1.03 | $+0.14$ / $+0.69$ | $-0.70$ | $-0.33$ | $-0.16$ |
| 5.0 | 0.20 | 117.0 | 0.69 | 3401 | 119.8 | 146.2 | 4.35 / 1.25 | $+0.11$ / $+0.67$ | $-0.68$ | $-0.31$ | $-0.16$ |
| 5.0 | 1.00 | 181.3 | 0.87 | 3886 | 199.7 | 537.6 | 4.78 / 1.37 | $+0.08$ / $+0.64$ | $-0.65$ | $-0.29$ | $-0.15$ |
| 8.0 | 0.20 | 11.4 | 0.07 | 520 | 205.0 | 426.2 | 1.07 / 0.31 | $+0.06$ / $+0.62$ | $-0.14$ | $-0.12$ | $-0.01$ |

## Verification

All physical identities, multi-state SEDs, benchmark contradiction audits (RGG 118, NGC 4395, POX 52), conditional $\Phi_H$ sensitivity sweeps, Woo et al. (2019) NGC 4395 lag calibrations, self-consistent FRADO audits (enforcing $0 < f_{c,\rm req} \le 1$ by assertion), conditional diagnostic bias tables, and Wasleske & Baldassare (2024) 733-galaxy catalog statistics are verified by the standalone script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, single-threaded BLAS, no network or external file I/O). Executed from `/tmp` (`python3 verify.py`), it completes in **3.24 s** with exit code **0**. Verbatim output:

```text
==========================================================================================
PC-004043 STANDALONE VERIFICATION SUITE (REVISED)
==========================================================================================

[1] FUNDAMENTAL IDENTITIES & PUBLISHED SMBH / POX 52 BENCHMARKS
  NT local norm = 0.058287, eta_inf = 0.057191
  KD18 r_hot benchmark: mdot=0.05 -> 23.56 R_g (pub: 23), mdot=0.50 -> 8.93 R_g (pub: 9)
  KD19 slim-disk onset: mdot_crit = 2.384 at r = 17.54 R_g (pub: 2.39 at 17.5)
  Nebular gamma_nu (10^4 K): 5695A=5.478e-40 (O&F06 Table 4.9: 5.46e-40), 5100A=4.08e-40, 6563A=7.65e-40
  Case-B nebular continuum: lamL6563_neb/L_Ha_CaseB = 0.99 -> EW_max(CaseB) = 6639 A
  SMBH anchor (10^8 Msun, mdot=0.20): K5100=11.4, logL2keV=25.93 vs LR17=25.97 (-0.04 dex), LR16=25.99 (-0.05 dex)
  Dense-BLR LOC calibration factor C_LOC = 1.2583 (anchored to Greene & Ho 2005 Eq. 1 at f_c=0.30) -> EW_max(LOC) = 8354 A
  Bare NT energy conservation (10^4 Msun, mdot=0.2, r_out=1e5): rel_err = 1.7817e-04
  POX 52 4-band SED match (4.2e5, md=1.00): 5100A=41.71 (obs 41.51-41.75), 2222A=42.20 (obs 42.40), 1495A=42.42 (obs 42.56), 2keV=41.66 (obs 41.59)
    => True EUV-integrated log(L_bol) = 43.74 vs Elvis+94 template 43.11 (bias = +0.63 dex, 4.2x)

[2] MULTI-STATE IMBH SED & IONIZING CONTINUUM ATLAS (10^3 - 10^5 Msun vs 10^8 Msun)
  State       logM   mdot logLbol   K5100 logQ_H0 HeII/HI  NeV/HI  FeX/HI <Eion>   a_ox logL05_2
  adaf         3.0  0.001   36.80   319.2   45.90  0.3823  0.2511 0.13406  484.5  -0.65    35.78
  adaf         4.0  0.010   39.84    61.2   49.33  0.1280  0.0833 0.04447  174.4  -0.96    38.74
  qsosed       3.0  0.050   39.86   491.9   49.54  0.4957  0.2743 0.06091  127.7  -0.69    38.79
  qsosed       3.0  0.200   40.43   688.3   50.06  0.6179  0.4259 0.15871  145.8  -0.69    39.60
  qsosed       3.0  1.000   41.12  1026.0   50.62  0.6863  0.5197 0.26184  193.5  -0.57    40.61
  qsosed       4.0  0.050   40.86   195.5   50.68  0.3458  0.1402 0.03042   90.0  -0.83    39.73
  qsosed       4.0  0.200   41.43   278.7   51.24  0.5038  0.2847 0.05812   95.0  -0.87    40.26
  qsosed       4.0  1.000   42.12   423.7   51.82  0.5955  0.3967 0.13203  122.0  -0.87    41.16
  qsosed       5.0  0.050   41.86    80.7   51.77  0.2004  0.0722 0.01980   68.3  -0.97    40.68
  qsosed       5.0  0.200   42.43   117.0   52.38  0.3582  0.1445 0.02144   65.4  -1.02    41.12
  qsosed       5.0  1.000   43.12   181.3   52.99  0.4751  0.2527 0.04211   79.9  -1.08    41.73
  qsosed       8.0  0.050   44.84     8.2   54.50  0.1500  0.0703 0.02495   78.4  -1.27    43.59
  qsosed       8.0  0.200   45.42    11.4   55.44  0.0818  0.0319 0.00756   34.0  -1.42    43.86
  qsosed       8.0  1.000   46.11    17.8   56.24  0.0767  0.0226 0.00408   31.2  -1.56    44.22
  bare_nt      4.0  0.050   40.80   179.9   50.74  0.4325  0.2063 0.02161   66.9  -5.20    38.03
  bare_nt      4.0  0.200   41.40   259.7   51.25  0.5141  0.2950 0.05965   85.9  -3.40    39.62
  bare_nt      5.0  0.050   41.79    74.5   51.88  0.2759  0.0779 0.00122   45.7 -10.09    36.16
  agnslim      3.0  3.000   41.55  1254.4   50.99  0.7118  0.5556 0.30486  228.6  -0.46    41.12
  agnslim      3.0 10.000   41.77   863.5   51.28  0.6684  0.4910 0.22786  191.1  -0.51    41.21
  agnslim      4.0  3.000   42.55   525.3   52.19  0.6286  0.4396 0.17061  142.9  -0.74    41.74
  agnslim      4.0 10.000   42.77   367.2   52.47  0.5672  0.3588 0.11349  121.2  -0.73    41.88
  Asymptotic bare-disk K5100 vs M_BH slope (10^3 -> 10^8 Msun): -0.3178 (analytic: -1/3 = -0.3333)
  He II ionizing hardness surge Q(He+)/Q(H0): 6.16x at 10^4 (md=0.2), 8.95x at 10^3 (md=1.0)

[3] THERMAL eROSITA FLOOR (L_0.5-2keV = 10^39 erg/s) vs ARCODIA+ (2024)
  logM=3.0: bare-NT >= 10^39 erg/s for mdot >= 0.094 | md=0.05: qso=38.79 bare=38.48 (d=0.32) | md=0.20: qso=39.60 bare=39.56 (d=0.04)
  logM=3.5: bare-NT >= 10^39 erg/s for mdot >= 0.093 | md=0.05: qso=39.26 bare=38.38 (d=0.88) | md=0.20: qso=39.90 bare=39.68 (d=0.22)
  logM=4.0: bare-NT >= 10^39 erg/s for mdot >= 0.111 | md=0.05: qso=39.73 bare=38.03 (d=1.70) | md=0.20: qso=40.26 bare=39.62 (d=0.64)
  logM=4.5: bare-NT >= 10^39 erg/s for mdot >= 0.155 | md=0.05: qso=40.20 bare=37.33 (d=2.87) | md=0.20: qso=40.69 bare=39.33 (d=1.36)
  logM=5.0: bare-NT >= 10^39 erg/s for mdot >= 0.241 | md=0.05: qso=40.68 bare=36.16 (d=4.52) | md=0.20: qso=41.12 bare=38.71 (d=2.41)

[4] BENCHMARK CONTRADICTION AUDIT & SUB-0.02 DISK PERSISTENCE (REQUEST 1)
  RGG 118 (M=5.0e4, L_bol=4.0e40, lam_Edd=0.0064 < 0.02; obs L_Ha=3.5e38, L_2-10=4.0e39, FWHM=790):
    Heavy-trunc ADAF (matched L_bol, md=0.0108, r_tr=184.6 R_g): L_Ha(fc=0.3)=4.85e+37 (7.2x low), fc_req=2.16 (>1, FAILS)
    Heavy-trunc ADAF (md=sqrt(0.02*lam)=0.0113, L_bol=4.32e+40): L_Ha(fc=0.3)=5.45e+37
    Untrunc bare_NT  (matched L_bol, md=0.0065): L_Ha(fc=0.3)=2.88e+38, fc_req=0.364 (<=1), FWHM(Phi20)=962 km/s
    Mild-trunc disk+corona matching L_2-10=4.0e39: r_tr=36.6 R_g (r_tr,max=58.4 R_g for fc<=1), L_disk/L_bol=0.424, L_Ha(0.3)=1.51e+38, fc_req=0.694 (<=1)
  Why truncated IMBH disks stay H-ionizing (at r_tr=30 R_g, mdot=0.0064):
    T_eff(30 R_g): 5e4 Msun -> 142656 K (2.82kT=34.7 eV) | 3.6e5 Msun -> 87088 K (21.2 eV) | 1e8 Msun -> 21332 K (5.2 eV)
  NGC 4395 (P05, 3.6e5 Msun, lam_Edd=0.0012 << 0.02; obs L_Ha=1.43-2.60e38):
    Heavy-trunc ADAF (r_tr=422 R_g): L_Ha(0.3)=3.18e+37, fc_req(R13)=1.35 (>1, FAILS)
    Mild-trunc r_tr=30 R_g (L_2-10=4.94e+39): fc_req(R13)=0.306, fc_req(K99)=0.556 (both <=1)
  NGC 4395 (Woo+19, 9.1e3 Msun, obs tau=83+-14 min, obs FWHM=1003+-3 km/s):
    Prev model at Phi=1e20 (md=0.047, Lbol=6.21e+40): R_ion=314.3 min (3.79x obs), FWHM=445.8 km/s (<500 cut!)
    Fiber-dilution aperture bias (9.1e3 Msun, fc=0.245): EW_obs(f_fib=0.30, z~0.03)=7.8 A vs EW_obs(f_fib=0.01, D=4.4 Mpc)=218.7 A
  Physical non-dusty BLR thresholds (Nicastro 2000 r_tr>6 & Elitzur & Ho 2009):
    logM=3.0: Nicastro mdot_crit=0.0097 | EH09 lam_crit=8.57e-05 | BL18(Z=0.3) dust-free>0.0833
    logM=4.0: Nicastro mdot_crit=0.0073 | EH09 lam_crit=3.98e-05 | BL18(Z=0.3) dust-free>0.0833
    logM=5.0: Nicastro mdot_crit=0.0054 | EH09 lam_crit=1.85e-05 | BL18(Z=0.3) dust-free>0.0833
    logM=8.0: Nicastro mdot_crit=0.0023 | EH09 lam_crit=1.85e-06 | BL18(Z=0.3) dust-free>0.0833
    Benchmark margins vs EH09: RGG 118=274x above | NGC 4395(3.6e5)=99x | NGC 4395(9.1e3)=1150x

[5] CONDITIONAL Phi_H SENSITIVITY & WOO+19 NGC 4395 LAG CALIBRATION (REQUEST 2)
  Woo+19 (9.1e3, qsosed, Lbol=5.4e40) : R(Phi20)=288.9 min (3.48x obs) | Phi(83+-14m)=1.21e+21 [8.87e+20-1.75e+21] (log=21.08) | FWHM(f=1.075)=867, (f_Woo=0.806)=1002 km/s
  Cho+21 (1.7e4, qsosed, Lbol=5.4e40) : R(Phi20)=188.7 min (2.27x obs) | Phi(83+-14m)=5.17e+20 [3.79e+20-7.48e+20] (log=20.71) | FWHM(f=1.075)=1186, (f_Woo=0.806)=1369 km/s
  Cho+21 (1.7e4, qsosed, Lbol=9.9e40) : R(Phi20)=402.6 min (4.85x obs) | Phi(83+-14m)=2.35e+21 [1.72e+21-3.40e+21] (log=21.37) | FWHM(f=1.075)=1186, (f_Woo=0.806)=1369 km/s
  P05    (3.6e5, bare_nt, 5.4e40)     : R(Phi20)=440.4 min (5.31x obs) | Phi(83+-14m)=2.82e+21 [2.06e+21-4.07e+21] (log=21.45) | FWHM(f=1.075)=5456, (f_Woo=0.806)=6301 km/s
  NGC 4395 vs Bentz+13 & R_sub (obs tau_Ha = 83 +/- 14 min):
    Bentz+13 at obs lamL5100=5.75e39 (Cho+20): All=266.2 min (3.21x obs, -0.51 dex), Clean+ExtCorr=249.5 min (3.01x obs, -0.48 dex)
    Bentz+13 at model disk (disk+neb): Woo+19=53.7 (61.0) min | Cho+21=73.7 (79.3) min
    Dust-sublimation radius R_sub(L_bol=5.4e40) = 398.6 min (4.80x obs)

  Conditional sensitivity to assumed BLR ionizing flux Phi_H (FWHM >= 500 km/s):
  logPhi M_p(bnt.02) M_p(q.025) M_p(q.05) | R/Rb(M3) R/Rb(M4) R/Rb(M5) R/Rb(M8) | dM_R13(M4) dM_GH5(M4)
   18.00        6.10       5.62      6.29 |    89.66    63.04    43.52    10.74 |      -0.90      -1.41
   19.00        5.05       4.74      5.30 |    28.35    19.93    13.76     3.40 |      -0.39      -0.90
   20.00        3.92       3.77      4.22 |     8.97     6.30     4.35     1.07 |      +0.13      -0.38
   20.71        3.07       3.01      3.40 |     3.94     2.77     1.91     0.47 |      +0.50      -0.02
   21.00        2.72       2.70      3.06 |     2.84     1.99     1.38     0.34 |      +0.64      +0.13
   21.08        2.62       2.60      2.96 |     2.58     1.81     1.25     0.31 |      +0.69      +0.17
   22.00        1.49       1.55      1.85 |     0.90     0.63     0.44     0.11 |      +1.16      +0.65
  Empirical check (NGC 4395 Reines+13 Table 6): logM_R13=4.99 vs Woo+19 (3.96, +1.03 dex) & Cho+21 (4.23, +0.76 dex)

[6] SELF-CONSISTENT DUST-INFLATED FRADO (BASKIN & LAOR 2018) AUDIT (REQUEST 3)
  (A) Physically self-consistent cases ONLY (0 < f_c,req <= 1; matched L_bol; verified primary L_Ha):
  Benchmark / Model                         lamEdd   lam*Z CF_BL18  fc_req  Deficit
  SMBH QSO anchor (1e8, qsosed, Z=5)        0.2116  1.0578  0.2517   0.300     1.2x
  SMBH Seyfert 1 (1e8, qsosed, Z=1)         0.2116  0.2116  0.1137   0.300     2.6x
  RGG 118 (5e4, bare_nt, Z=0.3)             0.0064  0.0019  0.0027   0.364   135.7x
  RGG 118 (5e4, bare_nt, Z=1.0 upper)       0.0064  0.0064  0.0050   0.364    73.4x
  RGG 118 (5e4, r_tr=36.6Rg, Z=0.3)         0.0064  0.0019  0.0027   0.694   258.6x
  RGG 118 (5e4, r_tr=36.6Rg, Z=1.0)         0.0064  0.0064  0.0050   0.694   139.9x
  RGG 118 (K_X=30, 1.2e41, bare_nt, Z=.3)   0.0191  0.0057  0.0033   0.136    41.5x
  RGG 118 (K_X=48, 1.9e41, qsosed, Z=.3)    0.0302  0.0091  0.0036   0.237    66.8x
  NGC 4395 Woo19 (9.1e3, qsosed, R13 Ha)    0.0472  0.0236  0.0028   0.245    86.2x
  NGC 4395 Woo19 (9.1e3, qsosed, K99 Ha)    0.0472  0.0236  0.0028   0.446   156.7x
  NGC 4395 Cho21 (1.7e4, qsosed, R13 Ha)    0.0253  0.0126  0.0031   0.575   183.9x
  NGC 4395 Cho21 (1.7e4, 9.9e40, K99 Ha)    0.0463  0.0232  0.0035   0.230    65.9x
  NGC 4395 P05 (3.6e5, bare_nt, R13 Ha)     0.0012  0.0006  0.0049   0.106    21.4x
  NGC 4395 P05 (3.6e5, bare_nt, K99 Ha)     0.0012  0.0006  0.0049   0.192    38.8x
  NGC 4395 P05 (3.6e5, r_tr=30Rg, R13)      0.0012  0.0006  0.0049   0.306    61.9x
  NGC 4395 P05 (3.6e5, r_tr=30Rg, K99)      0.0012  0.0006  0.0049   0.556   112.5x

  (B) Explicitly excluded inconsistent cases (ionizing-continuum shortfall f_c,req > 1; NOT quoted as FRADO deficits):
    EXCLUDED: RGG 118 heavy-trunc ADAF (r_tr=184 Rg)             -> fc_req = 2.16 (> 1, ionizing shortfall / state mismatch)
    EXCLUDED: NGC 4395 P05 heavy-trunc ADAF (R13 Ha)             -> fc_req = 1.35 (> 1, ionizing shortfall / state mismatch)
    EXCLUDED: NGC 4395 P05 heavy-trunc ADAF (K99 Ha)             -> fc_req = 2.45 (> 1, ionizing shortfall / state mismatch)
    EXCLUDED: NGC 4395 Cho21 (5.4e40 qsosed + K99 high-state)    -> fc_req = 1.05 (> 1, ionizing shortfall / state mismatch)

  (C) NGC 4395 5100 A optical continuum budget vs Cho+20 obs lamL5100 = 5.75e39 erg/s:
    Woo+19 (9.1e3, qsosed)  : disk=2.85e+38, neb(fc=0.25)=7.71e+37, tot=3.62e+38 (15.9x below obs)
    Cho+21 (1.7e4, qsosed)  : disk=5.16e+38, neb(fc=0.57)=7.71e+37, tot=5.93e+38 (9.7x below obs)
    P05 (3.6e5, bare_nt)    : disk=3.50e+39, neb(fc=0.11)=7.71e+37, tot=3.58e+39 (1.6x below obs)

[7] BROAD H-ALPHA EWs, NEBULAR CROSSOVER & CONDITIONAL SMBH DIAGNOSTIC AUDIT (qsosed)
  logM  mdot  K5100 L65n/d EW_dsk EW_d+n EW_FRD EW_obs | Ri/Rb(20) Ri/Rb(cal) dR13(20) dR13(cal) dR13_FRD dGH5(20) daox17
   3.0  0.05  491.9   1.72  14369   5283   52.2    3.8 |      8.33       2.39    +0.18     +0.73    -0.97    -0.47  -0.26
   3.0  0.20  688.3   2.07  17334   5637   79.7   12.7 |      8.97       2.58    +0.15     +0.71    -0.94    -0.45  -0.20
   3.0  1.00 1026.0   2.29  19107   5813  116.2   46.3 |      9.17       2.63    +0.13     +0.68    -0.91    -0.44  -0.02
   4.0  0.05  195.5   0.91   7613   3983   59.1   12.6 |      5.55       1.59    +0.15     +0.71    -0.84    -0.40  -0.22
   4.0  0.20  278.7   1.22  10193   4591   99.9   45.3 |      6.30       1.81    +0.13     +0.69    -0.81    -0.38  -0.20
   4.0  1.00  423.7   1.42  11889   4906  153.8  169.1 |      6.64       1.91    +0.10     +0.66    -0.78    -0.36  -0.13
   4.6  0.05  114.4   0.60   5038   3143   61.6   24.5 |      4.29       1.23    +0.14     +0.70    -0.75    -0.36  -0.19
   4.6  0.20  164.8   0.87   7255   3883  112.0   92.9 |      5.06       1.45    +0.12     +0.67    -0.73    -0.34  -0.18
   4.6  1.00  253.5   1.06   8896   4308  180.9  348.4 |      5.47       1.57    +0.09     +0.65    -0.70    -0.32  -0.16
   5.0  0.05   80.7   0.45   3753   2590   62.2   37.0 |      3.58       1.03    +0.14     +0.69    -0.70    -0.33  -0.16
   5.0  0.20  117.0   0.69   5735   3401  119.8  146.2 |      4.35       1.25    +0.11     +0.67    -0.68    -0.31  -0.16
   5.0  1.00  181.3   0.87   7264   3886  199.7  537.6 |      4.78       1.37    +0.08     +0.64    -0.65    -0.29  -0.15
   6.0  0.05   34.9   0.19   1628   1362  105.9   87.8 |      2.18       0.63    +0.12     +0.68    -0.44    -0.27  -0.10
   6.0  0.20   51.2   0.36   3042   2230  246.9  383.0 |      2.93       0.84    +0.09     +0.65    -0.42    -0.25  -0.12
   6.0  1.00   80.5   0.51   4272   2827  449.4 1191.9 |      3.38       0.97    +0.06     +0.62    -0.39    -0.22  -0.14
   8.0  0.05    8.2   0.02    178    174   52.8  107.1 |      0.63       0.18    +0.10     +0.66    -0.14    -0.15  +0.06
   8.0  0.20   11.4   0.07    554    520  205.0  426.2 |      1.07       0.31    +0.06     +0.62    -0.14    -0.12  -0.01
   8.0  1.00   17.8   0.14   1134    998  532.9  936.9 |      1.48       0.43    +0.02     +0.58    -0.12    -0.09  -0.09

  BLR nebular-continuum overtaking mass (L65_neb=L65_disk at md=0.2, fc=0.3): log(M_neb/Msun) = 4.35
  L_bol/L_Ha log10 span across 10^5-10^8 Msun & mdot=0.05-10 (fixed fc=0.4): 0.47 dex (Plat+26: ~0.4 dex)

[8] STATISTICAL AUDIT OF WASLESKE & BALDASSARE (2024, arXiv:2405.20312; N=733)
  Broad-line fraction: 25/733 (3.41% all; 3.71% of 674 spectra), empirical logM >= 4.6.
  BPT (AGN+Comp)    : total=268 (36.6%) | BL=20/25 (80.0%) vs non-BL=248/708 (35.0%) | OR= 7.42, p=8.13e-06
  [O I] (Sey+LIN)   : total=306 (41.7%) | BL=21/25 (84.0%) vs non-BL=285/708 (40.3%) | OR= 7.79, p=1.42e-05
  [S II] (Sey+LIN)  : total=351 (47.9%) | BL=18/25 (72.0%) vs non-BL=333/708 (47.0%) | OR= 2.90, p=1.50e-02
  He II (AGN+Comp)  : total=361 (49.2%) | BL=18/25 (72.0%) vs non-BL=343/708 (48.4%) | OR= 2.74, p=2.45e-02
  WISE IR           : total=201 (27.4%) | BL=15/25 (60.0%) vs non-BL=186/708 (26.3%) | OR= 4.21, p=7.94e-04
  X-ray             : total= 51 ( 7.0%) | BL=10/25 (40.0%) vs non-BL= 41/708 ( 5.8%) | OR=10.85, p=1.62e-06
  Variability       : total=155 (21.1%) | BL= 3/25 (12.0%) vs non-BL=152/708 (21.5%) | OR= 0.50, p=3.25e-01
  He II vs BPT McNemar test: HeII-only=146 vs BPT-only=53 -> chi2=43.46, p=4.32e-11

==========================================================================================
ALL VERIFICATION ASSERTIONS PASSED in 3.24 s.
==========================================================================================
```

## Sources

Every source listed below was downloaded, unpacked, and directly verified from primary arXiv LaTeX source or PDF:
- Greene, J. E., Strader, J., & Ho, L. C. (2020), *ARAA* 58, 257 — https://arxiv.org/abs/1911.09678
- Wasleske, E. J., & Baldassare, V. F. (2024), *ApJ* 973, 149 (Active Dwarf Galaxy Database I + `galaxy_classes_table.csv`) — https://arxiv.org/abs/2405.20312
- Plat, A., Hirschmann, M., Curtis-Lake, E., et al. (2026) — https://arxiv.org/abs/2609.12062
- Cann, J. M., Weaver, K. A., Pfeifle, R. W., et al. (2024), *ApJ* 961, 146 — https://arxiv.org/abs/2310.02999
- Arcodia, R., Merloni, A., Comparat, J., et al. (2024), *A&A* 684, A64 — https://arxiv.org/abs/2311.16220
- Reines, A. E. (2022), *Nature Astronomy* 6, 26 — https://arxiv.org/abs/2201.10569
- Woo, J.-H., Cho, H., Gallo, E., et al. (2019), *Nature Astronomy* 3, 755 (NGC 4395 H$\alpha$ lag $83 \pm 14$ min) — https://arxiv.org/abs/1905.00145
- Cho, H., Woo, J.-H., Hodges-Kluck, E., et al. (2020), *ApJ* 892, 93 (NGC 4395 $R$–$L$ & $\lambda L_{5100}$) — https://arxiv.org/abs/2002.08028
- Cho, H., Woo, J.-H., Treu, T., et al. (2021), *ApJ* 921, 98 (NGC 4395 updated $M_{\rm BH} = 1.7\times 10^4\,M_\odot$) — https://arxiv.org/abs/2108.07756
- Peterson, B. M., Bentz, M. C., Desroches, L.-B., et al. (2005), *ApJ* 632, 799 & (2006) Erratum (NGC 4395 C IV RM) — https://arxiv.org/abs/astro-ph/0506665
- den Brok, M., Seth, A. C., Barth, A. J., et al. (2015), *ApJ* 809, 101 (NGC 4395 gas dynamical mass) — https://arxiv.org/abs/1507.04358
- Kraemer, S. B., Ho, L. C., Crenshaw, D. M., Shields, J. C., & Filippenko, A. V. (1999), *ApJ* 520, 564 (NGC 4395 broad H$\alpha$/H$\beta$ & photoionization) — https://arxiv.org/abs/astro-ph/9902163
- Moran, E. C., Filippenko, A. V., Ho, L. C., et al. (1999), *PASP* 111, 801 (NGC 4395 nuclear SED) — https://arxiv.org/abs/astro-ph/9904383
- Filippenko, A. V., & Ho, L. C. (2003), *ApJL* 588, L13 (NGC 4395) — https://arxiv.org/abs/astro-ph/0303429
- Baldassare, V. F., Reines, A. E., Gallo, E., & Greene, J. E. (2015), *ApJL* 809, L14 (RGG 118) — https://arxiv.org/abs/1506.07531
- Reines, A. E., Greene, J. E., & Geha, M. (2013), *ApJ* 775, 116 (dwarf AGN catalog & NGC 4395 SDSS broad H$\alpha$) — https://arxiv.org/abs/1308.0328
- Barth, A. J., Ho, L. C., Rutledge, R. E., & Sargent, W. L. W. (2004), *ApJ* 607, 90 (POX 52) — https://arxiv.org/abs/astro-ph/0402110
- Thornton, C. E., Barth, A. J., Ho, L. C., Rutledge, R. E., & Greene, J. E. (2008), *ApJ* 686, 892 (POX 52 SED) — https://arxiv.org/abs/0807.1535
- Bentz, M. C., Denney, K. D., Grier, C. J., et al. (2013), *ApJ* 767, 149 ($R$–$L$ relation) — https://arxiv.org/abs/1303.1742
- Greene, J. E., & Ho, L. C. (2005), *ApJ* 630, 122 (H$\alpha$ virial scaling) — https://arxiv.org/abs/astro-ph/0508335
- Kubota, A., & Done, C. (2018), *MNRAS* 480, 1247 (`agnsed`/`qsosed`) — https://arxiv.org/abs/1804.00171
- Kubota, A., & Done, C. (2019), *MNRAS* 489, 524 (`agnslim`) — https://arxiv.org/abs/1905.02920
- Lusso, E., & Risaliti, G. (2016), *ApJ* 819, 154 — https://arxiv.org/abs/1602.01090
- Lusso, E., & Risaliti, G. (2017), *A&A* 602, A79 (UV–X relation quoted in Kubota & Done 2018 Eq. 6) — https://arxiv.org/abs/1703.05299
- Baskin, A., & Laor, A. (2018), *MNRAS* 474, 1970 (dust-inflated BLR) — https://arxiv.org/abs/1711.00025
- Czerny, B., & Hryniewicz, K. (2011), *A&A* 525, L8 (FRADO) — https://arxiv.org/abs/1010.6201
- Naddaf, M.-H., & Czerny, B. (2024), *Universe* 10, 29 — https://arxiv.org/abs/2312.11724
- Nicastro, F. (2000), *ApJL* 530, L65 — https://arxiv.org/abs/astro-ph/9912524
- Elitzur, M., & Ho, L. C. (2009), *ApJL* 701, L91 — https://arxiv.org/abs/0907.3752
- Elitzur, M., Ho, L. C., & Trump, J. R. (2014), *MNRAS* 438, 3340 — https://arxiv.org/abs/1312.4922
- Trump, J. R., Impey, C. D., Kelly, B. C., et al. (2011), *ApJ* 733, 60 — https://arxiv.org/abs/1103.0276
- Chakravorty, S., Elvis, M., & Ferland, G. (2014), *MNRAS* 437, 740 — https://arxiv.org/abs/1211.3208
- Cann, J. M., Satyapal, S., Abel, N. P., et al. (2019), *ApJL* 870, L2 — https://arxiv.org/abs/1812.06170
- Guo, H., Wu, J., Zuo, W., et al. (2026, IMBH-RM Project) — https://arxiv.org/abs/2609.02179

## Comparison with known results

- **Prior GitHub submissions (`OpenRSI-Foundation/physics-commons`):** This revision updates issue `#14947` (`[PC-4043]`), the sole existing submission matching `"PC-4043"`, addressing all three reviewer requests (detailed in `CHANGES.md`).
- **Versus Plat et al. (2026, `2609.12062`):** Plat et al. modeled `relqso` + `agnslim` + fixed-$f_c$ LOC Cloudy grids over $\log\dot m \in [-1.5, 2]$ (adopting $\log\Phi = 20$ as their Bentz-anchored radius and spanning $\log\Phi \in [18, 24]$), finding $\sim 0.4\,\mathrm{dex}$ fixed-$Z$ scatter in $L_{\rm acc}/L_{\rm H\alpha}$ (reproduced here: $0.47\,\mathrm{dex}$). Our work extends beyond Plat et al. by adding bare thermal, heavily truncated ADAF, and mildly truncated hybrid disk states below $\dot m = 0.02$, testing Baskin & Laor (2018) FRADO strictly within $0 < f_c \le 1$, identifying the BLR nebular-continuum crossover at $\log(M_{\rm neb}/M_\odot) = 4.35$, and calibrating the $\log\Phi$ assumption directly against Woo et al. (2019)'s NGC 4395 H$\alpha$ reverberation lag.
- **Versus Woo et al. (2019, `1905.00145`) and Cho et al. (2020, `2002.08028`; 2021, `2108.07756`):** Cho et al. (2020) found NGC 4395's measured H$\alpha$ lag ($83 \pm 14\,\mathrm{min}$) lies $0.48\,\mathrm{dex}$ below Bentz et al. (2013) *Clean+ExtCorr* at $\lambda L_{5100} = 5.75\times 10^{39}\,\mathrm{erg\,s^{-1}}$ (reproduced here: $249.5\,\mathrm{min}$, $-0.48\,\mathrm{dex}$). Coupling their lag directly to our `qsosed` SED demonstrates that fixed $\Phi_H = 10^{20}\,\mathrm{cm^{-2}\,s^{-1}}$ overpredicts the lag by $2.3$–$3.8\times$, requiring either $\Phi_H \approx (0.5$–$1.2)\times 10^{21}\,\mathrm{cm^{-2}\,s^{-1}}$ (which naturally explains why Reines et al. 2013's single-epoch H$\alpha$ mass for NGC 4395 is $+0.76$ to $+1.03\,\mathrm{dex}$ above Cho et al. 2021 / Woo et al. 2019) or intrinsic EUV attenuation.
- **Versus Chakravorty, Elvis & Ferland (2014, `1211.3208`):** Unlike Chakravorty et al.'s fixed-cutoff argument for broad-line disappearance below $10^5\,M_\odot$, our benchmark audit shows that the kinematic width-cut mass depends steeply on $\Phi_H$ ($\log M_{\rm pinch}$ shifts from $5.05 \to 2.72$ for $\Phi_H = 10^{19} \to 10^{21}\,\mathrm{cm^{-2}\,s^{-1}}$) and that sub-0.02 IMBHs (RGG 118, NGC 4395) remain strongly H-ionizing even with moderate inner disk truncation ($r_{\rm tr} \sim 30$–$40\,R_g$).
- **Versus Baskin & Laor (2018, `1711.00025`) and Naddaf & Czerny (2024, `2312.11724`):** Auditing Baskin & Laor's Eq. (33) strictly on physically consistent ($0 < f_c \le 1$) IMBH models using verified primary broad H$\alpha$ fluxes removes the previous unphysical $586\times$ case while confirming a robust $21.4$–$258.6\times$ shortfall in RGG 118 and NGC 4395 (vs. $1.2$–$2.6\times$ on SMBH anchors).
- **Versus Arcodia et al. (2024, `2311.16220`), Cann et al. (2019, `1812.06170`; 2024, `2310.02999`), Wasleske & Baldassare (2024, `2405.20312`), and Guo et al. (2026, `2609.02179`):** Our bare-NT soft-X-ray floor sharpens Arcodia et al.'s missing-corona hypothesis ($\dot m \ge 0.094$–$0.111$ at $10^3$–$10^4\,M_\odot$), the thermal EUV $Q(\mathrm{He}^+)/Q(\mathrm{H}^0)$ surge accounts for He II outperforming BPT in Wasleske & Baldassare (2024) ($\chi^2 = 43.46, p = 4.32\times 10^{-11}$), and the broad-line dwarf rarity ($25/674 = 3.71\%$, empirical $\log M_{\rm BH} \ge 4.6$ in WB24; $4/1360$ below $10^5\,M_\odot$ in Guo et al. 2026) and multi-wavelength enrichment (X-ray OR $= 10.85, p = 1.62\times 10^{-6}$; BPT OR $= 7.42, p = 8.13\times 10^{-6}$) are attributed honestly to flux limits, aperture-dependent host dilution, and $\Phi_H$-conditional spectroscopic cuts rather than a universal $10^4\,M_\odot$ astrophysical floor.
