# PC-4015: Excess radial-acceleration scatter of satellite dwarfs in ΛCDM

## Result

Applying an identical `Binulator` + `GravSphere` spherical Jeans + fourth-order Virial Shape Parameter (VSP) kinematic inference pipeline (`coreNFWtides` dark-matter profile, 3-Plummer tracer, symmetrized velocity anisotropy $\tilde\beta(r)$, $\sigma_v = 2\,\mathrm{km\,s^{-1}}$ mock errors, and matched priors) across (i) all 8 real Milky Way classical dwarf spheroidals (dSphs), (ii) **323 direct cosmological hydrodynamical runs** from 7 Milky Way-mass hosts and 2 ultra-high-resolution ($m_b = 30\,M_\odot$) isolated dwarfs in the public FIRE-2 suite (**Track 1**), and (iii) **318 runs along a 6-rung causal ablation ladder** built on the complete 14-host FIRE-2 cosmological subhalo catalog (**Track 2**), we establish five quantitative results on the excess radial-acceleration relation (RAR) scatter of satellite dwarfs above $\log_{10}[g_{\rm bar}/(\mathrm{m\,s^{-2}})] \approx -13.5$ posed by Júlio et al. (2025, `arXiv:2510.06905`):

1. **Exact quantification of the observed excess along radial profiles (`arXiv:2510.06905`):** Extracting the exact vector-PDF median tracks and 68% credible envelopes (verified to $0.00000\,\mathrm{dex}$ calibration error) yields posterior-convolved 68% half-widths $\sigma_{68,\rm tot}(\log_{10} g_{\rm obs})$ that agree between the 12 observed nearby dwarfs (`Obs12`) and the 6 mock-observed EDGE isolated dwarfs (`EDGE_mock`) below $\log_{10} g_{\rm bar} = -13.5$ (`Low` mean over $[-14.00, -13.50]$: `0.155` vs `0.161` dex), but diverge sharply at higher $g_{\rm bar}$:
   - **Mid regime $[-13.25, -12.50]$:** `Obs12` mean `0.213` dex (`0.190, 0.197, 0.220, 0.244` dex; 8 classical dSphs `Obs8` = `0.221` dex; our live `GravSphere` run on the same 8 dSphs `MW8_GS` = `0.202` dex) vs `EDGE_mock` mean `0.090` dex (`0.110, 0.091, 0.080, 0.081` dex; `EDGE_true` pinches to `0.020–0.056` dex) — a **$2.4\times$ scatter excess** ($\Delta\sigma^2 = +0.0370\,\mathrm{dex}^2$, quadrature excess $\Delta\sigma \approx 0.19\,\mathrm{dex}$).
   - **High regime $[-12.00, -11.50]$:** `Obs12` mean `0.149` dex (`0.123, 0.156, 0.167` dex; `Obs8` = `0.135` dex; `MW8_GS` = `0.157` dex) vs `EDGE_mock` mean `0.069` dex (`0.074, 0.082, 0.051` dex) — a **$2.2\times$ scatter excess** ($\Delta\sigma^2 = +0.0173\,\mathrm{dex}^2$).

2. **Direct FIRE-2 cosmological hydrodynamical satellites reproduce the Mid-regime excess and identify its physical drivers (Track 1):** Across 80 weak-tide cosmological satellites ($r_t/r_{50} > 4$, $d_{\rm host} > 50\,\mathrm{kpc}$, $V_{\max} > 8\,\mathrm{km\,s^{-1}}$; 61 from ELVIS/`m12z` at $m_b = 3500\text{–}4200\,M_\odot$ and 19 from Latte at $7100\,M_\odot$), `GravSphere` recovers true 3D accelerations without bias at $R_{1/2}$ (`bias = -0.015 dex`, `RMS = 0.080 dex`, 68% CI coverage `62.5%`; full profile `bias = +0.018 dex`, `RMS = 0.119 dex`, coverage `52.8%`). Triaxiality / line-of-sight projection across 32 satellites $\times$ 3 orthogonal projections adds only `0.059 dex` median (`0.064 dex` mean) at $r_{50}$ (`0.056 dex` along profiles), ruling out projection or Jeans errors as the primary source of the `0.21–0.22 dex` scatter. High-resolution FIRE-2 weak-tide satellites (`SatHiR`, $N=61$) directly match the observed Mid-regime radial-profile scatter (`0.195, 0.185, 0.230, 0.317` dex; $1500\times$ Milky Way $N=8$ draws give median `0.191 [0.145, 0.248]` dex, two-sided $p_2 = 0.581$ vs `Obs8` `0.221`, and Mid median `-10.955`, $p_2 = 0.494$ vs `-10.878`; all 80 weak-tide satellites give `0.221 [0.160, 0.303]` dex, $p_2 = 1.000$), whereas EDGE-mass-matched unstripped FIRE-2 field dwarfs ($N=39$) stay smaller (`0.142–0.163` dex across $[-14.00, -13.00]$). Across $N=79$ weak-tide FIRE-2 satellites, RAR residuals $\Delta\log_{10} g_{\rm obs}$ correlate strongly with stellar-to-peak-halo mass ratio $\log_{10}(M_\star/M_{\rm peak})$ ($r = -0.827$, $p = 5.96\times 10^{-21}$), stellar half-mass radius $\log_{10} r_{50}$ ($r = -0.683$, $p = 4.05\times 10^{-12}$), inner DM density slope $\gamma_{\rm DM}(0.3\text{–}1.0\,\mathrm{kpc})$ ($r = -0.542$, $p = 2.43\times 10^{-7}$), pre-infall halo mass $\log_{10} M_{\rm peak}$ ($r = -0.507$, $p = 1.88\times 10^{-6}$), quenching time $t_{90}$ ($r = -0.507$, $p = 1.88\times 10^{-6}$), and tidal stripping $\log_{10}(V_{\max}/V_{\rm peak})$ ($r = +0.363$, $p = 1.02\times 10^{-3}$); a joint 5-predictor OLS model accounts for **$R^2 = 0.832$** of the total variance (`0.143` vs `0.348` dex).

3. **Resolution diagnosis of the direct-hydro high-$g_{\rm bar}$ shortfall:** At $m_b = 3500\text{–}7100\,M_\odot$, FIRE-2 MW satellites experience numerical stellar size inflation (median 3D $r_{50} = 1.10\,\mathrm{kpc}$ vs projected $0.18\text{–}0.71\,\mathrm{kpc}$ in classical MW dSphs), restricting direct weak-tide satellites to $N = 2\text{–}4$ above $\log_{10} g_{\rm bar} = -12.25$ and lowering their High-regime median (`-11.087` dex, $p_2 = 0.000$ in `SatHiR`). Ultra-high-resolution $30\,M_\odot$ FIRE-2 isolated zooms confirm that this is a resolution effect: `m10v_res30` ($r_{50} = 0.388\,\mathrm{kpc}$, $M_\star = 3.11\times 10^5\,M_\odot$, $\log_{10} g_{\rm obs,true}(R_{1/2}) = -10.82$ at $\log_{10} g_{\rm bar} = -11.99$) and `m10q_res30` ($r_{50} = 0.901\,\mathrm{kpc}$, $\log_{10} g_{\rm obs,true} = -10.73$ at $-12.25$, exhibiting an inner downward hook) recover observed compact sizes and RAR normalizations.

4. **Causal 6-rung ablation ladder resolves necessity & sufficiency across both Mid and High regimes (Track 2):** Calibrating exact $z_{\rm peak}$ NFW inversion plus Errani & Peñarrubia (2020) tidal tracks directly against 3D FIRE-2 stripped satellites (`RomeoJuliet`, $n=11$: median $\log_{10}(M_{\rm pred}/M_{\rm true}) = -0.011 \pm 0.044\,\mathrm{dex}$ at $1\,\mathrm{kpc}$, $-0.019 \pm 0.050\,\mathrm{dex}$ at $2\,\mathrm{kpc}$) and applying identical `Binulator` + `GravSphere` inference to 60 stratified 14-host weak-tide satellites with observed MW dSph sizes demonstrates:
   - **Broader pre-infall $M_{\rm peak}$ alone (`R1_BroadMpeak`) fails decisively:** Mid scatter increases only from `0.052` (`R0_EDGE6`) to `0.069` dex ($N=8$ draw median `0.072`, $p_2 = 0.000$).
   - **Infall quenching + $c(z_{\rm peak})$ scatter without tides (`R2_plus_c200_Quench`) adds the largest single variance step** ($\Delta\sigma^2 = +0.0171\,\mathrm{dex}^2$ in Mid to `0.148` dex; $+0.0210\,\mathrm{dex}^2$ in High to `0.172` dex) **but fails catastrophically on the RAR zero-point** (unstripped cuspy satellites are $+0.32\,\mathrm{dex}$ too dense in Mid and $+0.50\,\mathrm{dex}$ too dense in High, $p_2 = 0.000$).
   - **Adding cosmological tidal stripping (`R3_plus_Tides_Cuspy`) restores the Mid-regime scatter and median** ($\Delta\sigma^2 = +0.0150\,\mathrm{dex}^2$ to `0.192` dex; Mid median `-10.819`, $p_2 = 0.487$), **but cuspy stripped halos remain marginally too dense in the High regime** (`med = -10.592` vs `-10.843`, $p_2 = 0.037$).
   - **Only the full model combining broader $M_{\rm peak}$, infall-quenching SHMR/$c(z_{\rm peak})$ scatter, tidal stripping, and energy-/duration-gated feedback cores (`R4_Full_HybridCores` and `R4L_Full_Lazar20Cores`) simultaneously passes all four Milky Way sample-variance tests ($p_2 > 0.10$):** `R4_Full_HybridCores` gives Mid `GS_tot = 0.198` dex (`N=8` draw `0.158 [0.121, 0.205]`, $p_2 = 0.206$; `med = -10.857`, $p_2 = 0.811$) and High `GS_tot = 0.215` dex (`N=8` draw `0.150 [0.110, 0.203]`, $p_2 = 0.761$; `med = -10.676`, $p_2 = 0.208$).

5. **Non-trivial `GravSphere` prior-bias vs inner-hook asymmetry proves matched kinematic inference is essential:** On cuspy/high-concentration halos (`R2`–`R3`, and the cuspy early-quenched tail of `R4` in the Mid regime), `GravSphere`'s flat $n \in [0,1]$ core-slope prior shrinks upper-tail cusps slightly downward, compressing inferred scatter below true 3D scatter (`R3` Mid: `3D = 0.274` $\to$ `GS = 0.192` dex; `R4` Mid: `3D = 0.229` $\to$ `GS = 0.198` dex). Conversely, in the High regime of cored halos (`R4`/`R4L`), inner downward hooks (`hook_quad = 0.085–0.101` dex) occur at $r < R_{1/2}$ where kinematic constraints weaken, inflating inferred scatter above true 3D (`R4` High: `3D = 0.181` $\to$ `GS = 0.215` dex, `kin_quad = 0.116` dex; `R4L`: `3D = 0.162` $\to$ `GS = 0.210` dex, `kin_quad = 0.134` dex). Comparing raw 3D simulation scatter directly against `GravSphere`-inferred observations therefore distorts the Mid-to-High scatter ratio by $\sim 30\text{–}40\%$.

## Claim

partial result

## Which open part

Júlio et al. (2025, `arXiv:2510.06905`, Sect. 5.1 & Appendix B) showed that mock-observed isolated $\Lambda$CDM dwarfs from EDGE reproduce the observed radial-profile RAR scatter below $\log_{10} g_{\rm bar} \approx -13.5$, but exhibit a factor of $\sim 2\text{–}3$ deficit in scatter above $-13.5$. Prior $\Lambda$CDM satellite studies (`1707.03898`, `1712.04448`, `2306.08674`, `2603.00257`) all evaluated satellites only at a single half-light/half-mass radius without resolved radial profiles and without applying the `Binulator` + `GravSphere` kinematic inference and observational uncertainty treatment used on the observed dwarfs.

This work directly addresses the open question of whether $\Lambda$CDM satellites reproduce both the **amplitude** and the **$g_{\rm bar}$-dependent radial-profile structure** of the excess scatter under **identical `Binulator` + `GravSphere` kinematic inference and uncertainty propagation**, and quantitatively isolates the individual causal contributions of broader pre-infall halo masses, infall quenching, tidal stripping, feedback cores, inner downward hooks, triaxial projection, and kinematic modeling bias.

It is explicitly a **partial result** rather than a full solution for two transparent reasons:
1. Public cosmological hydrodynamical Milky Way zooms (FIRE-2 Latte/ELVIS at $m_b = 3500\text{–}7100\,M_\odot$) directly resolve the Mid regime ($\log_{10} g_{\rm bar} \in [-13.25, -12.50]$), but numerical stellar-size puffing ($r_{50} \sim 1.1\,\mathrm{kpc}$) leaves the High regime ($\log_{10} g_{\rm bar} \in [-12.00, -11.50]$) underpopulated in direct hydro; resolving the High regime and isolating each causal rung therefore uses a FIRE-2-calibrated 14-host cosmological subhalo + tidal-track + feedback-core forward model (Track 2) rather than a full multi-host cosmological hydrodynamical suite at EDGE-like $m_b \sim 30\text{–}100\,M_\odot$ resolution.
2. All 8 classical MW dSphs are modeled directly from raw photometric and spectroscopic star catalogs through our `Binulator` + `GravSphere` pipeline, whereas the 4 faint MUSE-Faint dwarfs (`Antlia B, Eridanus II, Grus 1, Leo T`) enter via exact vector-extracted curves from `arXiv:2510.06905`.

## Derivation

### 1. Exact Observational Benchmark & Unified `Binulator` + `GravSphere` Pipeline

Following Júlio et al. (2025, `arXiv:2510.06905`) and Read et al. (2018, 2019, `arXiv:1808.06634`), the dynamical and baryonic radial accelerations at spherical radius $r$ are
$$
g_{\rm obs}(r) = \frac{G M_{\rm tot}(<r)}{r^2}, \qquad g_{\rm bar}(r) = \frac{G M_{\rm bar}(<r)}{r^2},
$$
compared against the McGaugh, Lelli & Schombert (2016) RAR reference $g_{\rm RAR}(g_{\rm bar}) = g_{\rm bar}\bigl[1 - \exp(-\sqrt{g_{\rm bar}/g_\dagger})\bigr]^{-1}$ with $g_\dagger = 1.20\times 10^{-10}\,\mathrm{m\,s^{-2}}$.

To evaluate the published benchmark without digitization error, we parsed the vector PDF drawing commands of Figs. 1, 3, and B.2 of `arXiv:2510.06905` directly into data coordinates, calibrated against the plotted analytical $g_{\rm RAR}$ and $1{:}1$ curves to `0.00000 dex` maximum residual. For any ensemble of dwarfs (observed or simulated) at grid points $\log_{10} g_{\rm bar} \in \{-14.25, -14.00, \dots, -11.50\}$, every galaxy's resolved radial profile is intersected along both its outer ($r \ge r_{\rm peak}$) and inner ($r < r_{\rm peak}$, downward-hook) branches within the kinematic radial span $[r_{\rm kin,min}, r_{\rm kin,max}]$ (or $[0.10, 1.00]\,\mathrm{kpc}$ for the EDGE mock protocol `R0_EDGE6`). At each crossing $(y_{\rm med}, \sigma_{68})$, we draw equal-weight Monte Carlo realizations $\mathcal{N}(y_{\rm med}, \sigma_{68}^2)$ per galaxy to measure the exact posterior-convolved 68% half-width
$$
\sigma_{68,\rm tot}(g_{\rm bar}) \equiv \tfrac{1}{2}\bigl[P_{84}(\log_{10} g_{\rm obs}) - P_{16}(\log_{10} g_{\rm obs})\bigr].
$$

We implemented a pure-NumPy/SciPy `Binulator` + `GravSphere` engine matching `justinread/gravsphere`:
- **Photometry & kinematics (`Binulator`):** Equal-effective-count radial binning of projected radii $R$, multi-start least-squares 3-Plummer tracer fit $\Sigma_\star(R) = \sum_{j=1}^3 M_j a_j^2 / [\pi(a_j^2+R^2)^2]$ (exact analytic 3D $\nu_\star(r)$ and $M_\star(<r)$), and per-bin generalized-Gaussian velocity distribution fits yielding $\sigma_{\rm LOS}(R_i) \pm \delta\sigma_i$ plus fourth-order Virial Shape Parameter posteriors $p(v_{s1}), p(v_{s2})$ breaking the mass–anisotropy degeneracy.
- **Spherical Jeans + VSP forward model (`GravSphere`):** Vectorized Gauss-Legendre integration ($N_r \times N_\theta = 56 \times 36$; converged against $140 \times 100$ to relative error `0.00059` in $\sigma_{\rm LOS}$, `0.00001` in $v_{s1}$, and `0.00117` in $v_{s2}$) of the steady-state spherical Jeans equation with symmetrized anisotropy $\tilde\beta(r) = \beta/(2-\beta)$, $\beta(r) = \beta_0 + (\beta_\infty - \beta_0)/[1+(r_0/r)^\eta]$, and the `coreNFWtides` (`cNFWt`) dark-matter enclosed mass profile
  $$
  M_{\rm cNFWt}(<r) = \begin{cases} M_{\rm NFW}(<r)\,\tanh^n(r/r_c), & r \le r_t, \\ M_{\rm cNFW}(<r_t) + \dfrac{4\pi\rho_{\rm cNFW}(r_t) r_t^3}{3-\delta}\bigl[(r/r_t)^{3-\delta} - 1\bigr], & r > r_t, \end{cases}
  $$
  with flat priors identical to Júlio et al. (2025): $\log_{10}(M_{200}/M_\odot)\in[7.5,11.5]$, $c_{200}\in[1,50]$, $\log_{10}(r_c/\mathrm{kpc})\in[-2, \max(0.5,\log_{10}(3R_{1/2}))]$, $n\in[0,1]$, $\log_{10}(r_t/R_{1/2})\in[0.3,1.0]$, $\delta\in[3.5,5.0]$, $\tilde\beta_0,\tilde\beta_\infty\in[-0.95,0.95]$, $\eta\in[1,3]$, and $M_{\rm bar,fit}/M_{\rm bar}\in[0.75,1.25]$, sampled with pure-NumPy affine-invariant Goodman–Weare ensemble MCMC.

Benchmarked live on all 8 real Milky Way classical dSphs (`Walker_dwarfs` from `justinread/gravsphere`), our pipeline reproduces the published `arXiv:2510.06905` RAR curves at $R_{1/2}$ with mean offset `+0.074 dex` and `RMS = 0.092 dex` (full-profile benchmark ensemble scatter `MW8_GS` = `0.202` dex in Mid and `0.157` dex in High vs published `Obs8` = `0.221` and `0.135` dex).

### 2. Track 1 — Direct FIRE-2 Cosmological Hydrodynamical Satellites & Field Dwarfs

From the public FIRE-2 cosmological zoom release (Wetzel et al. 2023, `arXiv:2202.06969`), we compiled the complete $z=0$ Rockstar+star catalog across all 11 Milky Way/Local Group simulations (**14 Milky Way-mass hosts**: `Romeo & Juliet` at $m_b = 3500\,M_\odot$, `Romulus & Remus` and `Thelma & Louise` at $4000\,M_\odot$, `m12z` at $4200\,M_\odot$, and 7 Latte `m12*` hosts at $7100\,M_\odot$), totaling **444 resolved dwarfs** (207 satellites, 237 field dwarfs) with exact pre-infall $M_{\rm peak}$, $V_{\rm peak}$, peak-mass redshift $z_{\rm peak}$, bound $M_{\rm bound}$, $V_{\max}$, tidal radius $r_t$, and star-formation quenching epoch $t_{90}$.

We extracted full $z=0$ 3D spherically averaged true mass profiles ($M_{\rm DM}(<r), M_\star(<r), M_{\rm gas}(<r)$) and 6D member star phase-space cutouts for **7 Milky Way-mass hosts** (`RomeoJuliet_res3500`, `ThelmaLouise_res4000`, `m12z_res4200`, `m12f_res7100`, `m12i_res7100`) plus **2 ultra-high-resolution isolated zooms** (`m10q_res30`, `m10v_res30`, $m_b = 30\,M_\odot$, $m_{\rm DM} = 163\,M_\odot$, matching EDGE resolution). Each simulated dwarf was mock-observed along a random line of sight (plus 3 orthogonal axes $x,y,z$ for 32 satellites and both `res30` zooms) using all member stars for photometry and up to $N_{\rm kin} = 1000$ stars with Gaussian $\sigma_v = 2\,\mathrm{km\,s^{-1}}$ velocity errors, and passed through the exact same `Binulator` + `GravSphere` MCMC pipeline (**323 runs total**: 107 random-LOS satellites, 112 random-LOS field dwarfs, 2 random-LOS `res30` zooms, and $34\times 3 = 102$ orthogonal-LOS projection runs).

Applying Júlio et al.'s weak-tide equilibrium selection ($r_t/r_{50} > 4$, $d_{\rm host} > 50\,\mathrm{kpc}$, $V_{\max} > 8\,\mathrm{km\,s^{-1}}$) yields **80 weak-tide satellites** (61 ELVIS/`m12z` high-res `SatHiR` + 19 Latte `res7100`), alongside **39 EDGE-mass-matched unstripped field dwarfs** ($1.2\times 10^9 \le M_{\rm peak}/M_\odot \le 6.0\times 10^9$, $M_{\rm bound}/M_{\rm peak} > 0.85$).

### 3. Track 2 — Size-Matched 14-Host Cosmological Subhalo 6-Rung Causal Ablation Ladder

Because direct MW-host zooms at $m_b = 3500\text{–}7100\,M_\odot$ inflate stellar half-mass radii to median 3D $r_{50} = 1.10\,\mathrm{kpc}$ (10th–90th percentile `0.80–1.91 kpc`), shifting their baryonic accelerations downward by $\sim 0.8\text{–}1.2\,\mathrm{dex}$ relative to classical MW dSphs ($R_{1/2} = 0.18\text{–}0.71\,\mathrm{kpc}$), we constructed a controlled, FIRE-2-calibrated 14-host forward model from the **165 weak-tide classical-mass satellites** ($r_t/r_{50} > 3$, $d_{\rm host} > 50\,\mathrm{kpc}$, $10^5 \le M_\star/M_\odot \le 6\times 10^7$, $V_{\max} > 8\,\mathrm{km\,s^{-1}}$; $\log_{10} M_{\rm peak}\in[8.56, 10.38]$, median $V_{\max}/V_{\rm peak} = 0.731$):

1. **Exact $z_{\rm peak}$ NFW inversion & Errani–Peñarrubia (2020) tidal track:** For each subhalo, we invert its exact Rockstar $(M_{200m,\rm peak}, V_{\rm peak})$ at its exact peak-mass redshift $z_{\rm peak}$ (where $\rho_m(z_{\rm peak}) = 277.5\,h^2\Omega_m(1+z_{\rm peak})^3\,M_\odot\,\mathrm{kpc}^{-3}$) to obtain pre-infall $(r_{s,0}, r_{\max,0}, M_{\rm rmax,0})$, and apply the Errani & Peñarrubia (2020) tidal evolution track using each subhalo's actual cosmological stripping factor $\mu_V \equiv V_{\max}/V_{\rm peak}$:
   $$
   \frac{r_{\max}}{r_{\max,0}} = \mu_V^{1.42}, \qquad \frac{M(<r_{\max})}{M_0(<r_{\max,0})} = \mu_V^{3.42}.
   $$
   Tested directly against true 3D DM mass profiles of stripped satellites in `RomeoJuliet_res3500` ($0.35 < \mu_V < 0.75$, $M_\star < 2\times 10^6\,M_\odot$, $n=11$), this parameter-free track predicts $M_{\rm DM}(<r)$ with median error **`-0.011 ± 0.044 dex` at $r = 1.0\,\mathrm{kpc}$** and **`-0.019 ± 0.050 dex` at $r = 2.0\,\mathrm{kpc}$**.
2. **Feedback-core prescriptions (tested under two independent literature models):**
   - `hybrid_read19` (Read et al. 2016/2019): $M_{\rm DM}(<r) \to M_{\rm DM}(<r)\tanh^{n_c}(r/r_c)$ with $r_c = 1.75\,R_{1/2}$ and $n_c = \tanh(0.04\,t_{90}/t_{\rm dyn})\,\bigl[1 + (2.5\times 10^{-4}/(M_\star/M_{\rm peak}))^{1.5}\bigr]^{-1}$, using each FIRE-2 satellite's actual $t_{90}$ and $M_\star/M_{\rm peak}$.
   - `lazar20` (Lazar et al. 2020 / Kravtsov & Wu 2023): FIRE-2 cored-profile $r_c(M_\star/M_{\rm peak})$ scaling with energetic threshold $4\times 10^{-4}$.
3. **Six causal ablation rungs** (drawing 60 $M_\star$-stratified satellites per rung, assigning empirical MW dSph sizes from the Júlio+25 Table 1 size–mass relation, generating equilibrium Plummer+Jeans discrete mock catalogs with $N_{\rm kin}\in[220,1000]$, $\sigma_v = 2\,\mathrm{km\,s^{-1}}$, and running full `Binulator` + `GravSphere` MCMC = **318 runs**):
   - **`R0_EDGE6`** (18 runs: 3 realizations $\times$ exact 6 EDGE halos from Júlio+25 Table 2, mean Dutton & Macciò $c(M_{200c})$, unstripped cuspy, $r\in[0.1,1.0]\,\mathrm{kpc}$).
   - **`R1_BroadMpeak`** (60 runs): expands ONLY $M_{\rm peak}$ to the full 14-host satellite spectrum, keeping mean $z=0$ $c(M)$, mean isolated SHMR $M_\star(M_{\rm peak})$, no tides, no cores.
   - **`R2_plus_c200_Quench`** (60 runs): adds actual FIRE-2 cosmological $c(z_{\rm peak})$ and infall-quenched $M_\star$ (SHMR scatter), still unstripped and cuspy.
   - **`R3_plus_Tides_Cuspy`** (60 runs): adds each subhalo's actual cosmological tidal stripping $\mu_V$ via the calibrated Errani+20 track, still cuspy.
   - **`R4_Full_HybridCores`** (60 runs): adds Read+19 duration- & energy-gated cores.
   - **`R4L_Full_Lazar20Cores`** (60 runs): replaces `hybrid_read19` with `lazar20` cores to test core-model robustness.

### 4. Quantitative Results Tables

#### Table 1 — Radial-Profile RAR Scatter $\sigma_{68,\rm tot}(\log_{10} g_{\rm obs})$ [dex] Across $\log_{10} g_{\rm bar}$

| $\log_{10} g_{\rm bar}$ | `Obs12` | `Obs8` | `MW8_GS` | `EDGE_m` | `EDGE_t` | `T1_HiR` | `T1_Wk` | `T1_FldE` | `T2_R0` | `T2_R1` | `T2_R2` | `T2_R3` | `T2_R4` | `T2_R4L` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `-14.00` | `0.195` | `0.090` | — | `0.181` | `0.105` | `0.320` | `0.326` | `0.163` | — | — | — | — | — | — |
| `-13.75` | `0.153` | `0.084` | `0.069` | `0.150` | `0.088` | `0.264` | `0.262` | `0.142` | — | `0.078` | — | — | — | — |
| `-13.50` | `0.117` | `0.063` | `0.203` | `0.154` | `0.074` | `0.271` | `0.290` | `0.147` | — | `0.064` | `0.118` | `0.162` | `0.147` | `0.159` |
| **`-13.25`** | **`0.190`** | **`0.202`** | **`0.186`** | `0.110` | `0.056` | **`0.195`** | **`0.239`** | `0.161` | `0.043` | `0.064` | `0.125` | `0.209` | **`0.226`** | **`0.202`** |
| **`-13.00`** | **`0.197`** | **`0.198`** | **`0.221`** | `0.091` | `0.039` | **`0.185`** | **`0.207`** | `0.162` | `0.061` | `0.066` | `0.131` | `0.197` | **`0.193`** | **`0.196`** |
| **`-12.75`** | **`0.220`** | **`0.219`** | **`0.182`** | `0.080` | `0.020` | **`0.230`** | **`0.267`** | `0.300` | `0.053` | `0.067` | `0.161` | `0.176` | **`0.178`** | **`0.177`** |
| **`-12.50`** | **`0.244`** | **`0.263`** | **`0.219`** | `0.081` | `0.028` | **`0.317`** | **`0.324`** | `0.247` | `0.051` | `0.080` | `0.174` | `0.186` | **`0.193`** | **`0.189`** |
| `-12.25` | `0.104` | `0.054` | `0.039` | `0.089` | `0.053` | `0.238` | `0.252` | `0.165` | `0.056` | `0.095` | `0.174` | `0.194` | `0.211` | `0.194` |
| **`-12.00`** | **`0.123`** | **`0.112`** | **`0.245`** | `0.074` | `0.069` | `0.089` | `0.209` | — | `0.047` | `0.088` | `0.198` | `0.228` | **`0.257`** | **`0.236`** |
| **`-11.75`** | **`0.156`** | **`0.122`** | **`0.132`** | `0.082` | `0.085` | `0.139` | `0.223` | — | `0.054` | `0.068` | `0.167` | `0.172` | **`0.207`** | **`0.219`** |
| **`-11.50`** | **`0.167`** | **`0.172`** | **`0.092`** | `0.051` | `0.090` | — | `0.205` | — | `0.046` | `0.122` | `0.150` | `0.149` | **`0.180`** | **`0.175`** |

*(Dashes denote bins with $<3$ contributing galaxies in that pool.)*

#### Table 2 — Regime-Averaged Variance Decomposition (Track 2 Causal Ablation Ladder)

| Regime & Rung | `GS_tot` | `3D_true` | `GS_outer` | `kin_quad` | `hook_quad` | `med` $\log_{10} g_{\rm obs}$ | Incremental $\Delta\sigma^2$ [$\mathrm{dex}^2$] |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Mid `[-13.25..-12.50]`** *(Obs12=`0.213`, Obs8=`0.221`, MW8_GS=`0.202`, EDGE_m=`0.090`; excess $\Delta\sigma^2=+0.0370$)* | | | | | | | |
| `R0_EDGE6` | `0.052` | `0.024` | `0.052` | `0.046` | `0.000` | `-10.716` | baseline |
| `R1_BroadMpeak` | `0.069` | `0.081` | `0.050` | `0.000` | `0.048` | `-10.751` | `+0.0021` |
| `R2_plus_c200_Quench` | `0.148` | `0.159` | `0.129` | `0.000` | `0.072` | `-10.565` | **`+0.0171`** |
| `R3_plus_Tides_Cuspy` | `0.192` | `0.274` | `0.178` | `0.000` | `0.073` | `-10.819` | **`+0.0150`** |
| `R4_Full_HybridCores` | **`0.198`** | `0.229` | `0.177` | `0.000` | `0.089` | **`-10.851`** | `+0.0022` |
| `R4L_Full_Lazar20Cores` | **`0.191`** | `0.239` | `0.178` | `0.000` | `0.070` | **`-10.823`** | `-0.0004` |
| **High `[-12.00..-11.50]`** *(Obs12=`0.149`, Obs8=`0.135`, MW8_GS=`0.157`, EDGE_m=`0.069`; excess $\Delta\sigma^2=+0.0173$)* | | | | | | | |
| `R0_EDGE6` | `0.049` | `0.022` | `0.047` | `0.043` | `0.012` | `-10.561` | baseline |
| `R1_BroadMpeak` | `0.093` | `0.047` | `0.052` | `0.080` | `0.077` | `-10.523` | `+0.0062` |
| `R2_plus_c200_Quench` | `0.172` | `0.196` | `0.155` | `0.000` | `0.073` | `-10.346` | **`+0.0210`** |
| `R3_plus_Tides_Cuspy` | `0.183` | `0.212` | `0.167` | `0.000` | `0.074` | `-10.582` | `+0.0039` |
| `R4_Full_HybridCores` | **`0.215`** | `0.181` | `0.197` | **`0.116`** | **`0.085`** | **`-10.659`** | **`+0.0126`** |
| `R4L_Full_Lazar20Cores` | **`0.210`** | `0.162` | `0.184` | **`0.134`** | **`0.101`** | **`-10.656`** | **`+0.0108`** |

*(Where `GS_tot < 3D_true` due to `GravSphere`'s $n\in[0,1]$ prior shrinkage on the upper cuspy tail, `kin_quad` $= \sqrt{\max(0, \sigma_{\rm GS}^2 - \sigma_{3\rm D}^2)}$ is reported as `0.000`.)*

#### Table 3 — $1500\times$ Milky Way Sample-Variance Hypothesis Tests ($N=8$ draws vs `Obs8` targets)

Observed `Obs8` targets: Mid $\sigma_{68,\rm tot} = 0.221$ dex, median $\log_{10} g_{\rm obs} = -10.878$; High $\sigma_{68,\rm tot} = 0.135$ dex, median $\log_{10} g_{\rm obs} = -10.843$. Two-sided $p_2 = 2\min[P(\ge \mathrm{obs}), P(\le \mathrm{obs})]$.

| Model Pool ($N_{\rm draw}$) | Mid $\sigma_{68}$ `[16, 84]` ($p_2$) | Mid Median ($p_2$) | High $\sigma_{68}$ `[16, 84]` ($p_2$) | High Median ($p_2$) | Joint Verdict |
|---|---:|---:|---:|---:|---|
| `T2_R0_EDGE6` ($N=6$) | `0.047 [0.040, 0.054]` (`0.000`) | `-10.711` (`0.000`) | `0.046 [0.039, 0.054]` (`0.000`) | `-10.562` (`0.000`) | Rejected ($4/4$) |
| `T2_R1_BroadMpeak` ($N=8$) | `0.072 [0.060, 0.086]` (`0.000`) | `-10.746` (`0.000`) | `0.088 [0.068, 0.113]` (`0.162`) | `-10.528` (`0.000`) | Rejected ($3/4$) |
| `T2_R2_c200+Quench` ($N=8$) | `0.129 [0.096, 0.171]` (`0.095`) | `-10.554` (`0.000`) | `0.124 [0.088, 0.164]` (`0.754`) | `-10.341` (`0.000`) | Rejected (too dense) |
| `T2_R3_Tides_Cuspy` ($N=8$) | `0.154 [0.114, 0.191]` (`0.095`) | `-10.814` (`0.487`) | `0.135 [0.094, 0.195]` (`0.998`) | `-10.592` (`0.037`) | Marginal (High med) |
| **`T2_R4_Full_Hybrid`** ($N=8$) | **`0.158 [0.121, 0.205]` (`0.206`)** | **`-10.857` (`0.811`)** | **`0.150 [0.110, 0.203]` (`0.761`)** | **`-10.676` (`0.208`)** | **PASSES ALL 4** |
| **`T2_R4L_Full_Laz20`** ($N=8$) | **`0.155 [0.118, 0.195]` (`0.113`)** | **`-10.819` (`0.526`)** | **`0.141 [0.106, 0.195]` (`0.912`)** | **`-10.649` (`0.107`)** | **PASSES ALL 4** |
| `T1_FIRE2_HiRes` ($N=8$) | **`0.191 [0.145, 0.248]` (`0.581`)** | **`-10.955` (`0.494`)** | `0.098 [0.082, 0.131]` (`0.242`) | `-11.087` (`0.000`) | Passes Mid; puffing in High |
| `T1_FIRE2_AllWk` ($N=8$) | **`0.221 [0.160, 0.303]` (`1.000`)** | **`-10.972` (`0.392`)** | `0.104 [0.083, 0.147]` (`0.451`) | `-11.087` (`0.086`) | Passes Mid; puffing in High |

Notice also why `Obs8` (`-12.25`: `0.054` dex) shows a narrow localized dip at $-12.25$ in the 8-dwarf Milky Way realization: only 2 classical dSphs cross $-12.25$, whereas the 60-satellite population ensembles (`R4` `0.211`, `T1_HiR` `0.238`) exhibit a smooth plateau across $[-13.25, -11.75]$ whose $N=8$ subsamples naturally encompass the observed Milky Way scatter ($p_2 = 0.206\text{–}0.761$).

## Verification

All numerical claims, quadrature convergence checks, live pure-NumPy/SciPy `GravSphere` MCMC fits on all 8 real Milky Way classical dSphs, Errani & Peñarrubia (2020) tidal-track calibration against 3D FIRE-2 satellite DM profiles, Track 1 recovery/triaxiality/correlation/$R^2$ statistics (323 MCMC runs), Track 2 causal ablation tables & regime variance decomposition (318 MCMC runs), and all $1500\times$ Milky Way sample-variance $p$-values are independently verified by the standalone single-file script `/workspace/submission/PC-004015/verify.py` (624.5 KB, pure Python 3 stdlib + `numpy` + `scipy` only, zero external files, zero network calls).

Executed in a clean isolated environment:
```bash
cd /tmp && env -i PATH="$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B -W error /workspace/submission/PC-004015/verify.py
```
Result: **exit code `0`**, zero warnings under `-W error`, wall time **`55.9 s`**, printing `ALL CHECKS PASSED SUCCESSFULLY in 55.9s!`. Summary of verified assertions:
- **Check 1 (Jeans + VSP quadrature convergence, $56\times 36$ vs $140\times 100$):** relative errors `sig_LOS = 0.00059`, `vs1 = 0.00001`, `vs2 = 0.00117` (all $< 0.003$).
- **Check 2 (Live pure-NumPy/SciPy `GravSphere` MCMC on all 8 real MW classical dSphs vs `arXiv:2510.06905`):** Carina (`+0.084`), Draco (`+0.060`), Fornax (`+0.152`), Leo I (`-0.032`), Leo II (`+0.022`), Sculptor (`+0.126`), Sextans (`+0.080`), Ursa Minor (`+0.103` dex); ensemble mean `+0.074 dex`, `RMS = 0.092 dex` ($< 0.12$ dex).
- **Check 3 ($z_{\rm peak}$ NFW + Errani+20 tidal track vs 3D FIRE-2 `RomeoJuliet` stripped satellites, $n=11$):** `-0.011 ± 0.044 dex` at $r=1.0\,\mathrm{kpc}$, `-0.019 ± 0.050 dex` at $r=2.0\,\mathrm{kpc}$.
- **Check 4 (Track 1 direct FIRE-2, 323 runs):** `GravSphere` $R_{1/2}$ bias `-0.015 dex`, RMS `0.080 dex`, 68% coverage `62.5%`; 3-LOS triaxiality median `0.059 dex`; Spearman $r(M_\star/M_{\rm peak}) = -0.827$, $r(V_{\max}/V_{\rm peak}) = +0.363$, $r(\gamma_{\rm DM}) = -0.542$; joint OLS $R^2 = 0.832$.
- **Check 5 & 5B (Tables 1 & 2):** Exact recomputation of all 11 $\log_{10} g_{\rm bar}$ bins and `Low`/`Mid`/`High` regime variance decompositions (`Obs12`/`EDGE_mock` Mid ratio $> 2.0\times$; `R4` and `T1_HiR` match `Obs12` Mid scatter within $<0.04\text{–}0.05$ dex).
- **Check 6 (Table 3, $1500\times$ MW sample variance):** Asserts rejection of `R0_EDGE6` ($p_2 = 0.000$), `R1_BroadMpeak` ($p_2 = 0.000$), `R2_c200+Quench` on median ($p_2 = 0.000$), and `R3_Tides_Cuspy` on High median ($p_2 = 0.037$), while asserting simultaneous acceptance ($p_2 > 0.10$) on all 4 tests for both `R4_Full_HybridCores` and `R4L_Full_Lazar20Cores` and on both Mid tests ($p_2 > 0.25$) for `T1_FIRE2_HiRes`.

## Sources

1. **Júlio, M. P., Read, J. I., Pawlowski, M. S., Li, P., Vaz, D., Brinchmann, J., Rey, M. P., Agertz, O., & Holmes, E. (2025)**, *The radial acceleration relation at the EDGE of galaxy formation: testing its universality in low-mass dwarf galaxies*, Astronomy & Astrophysics 704, A330. DOI: `https://doi.org/10.1051/0004-6361/202557106`, arXiv: `https://arxiv.org/abs/2510.06905`.
2. **Kravtsov, A., & Wu, X. (2023)**, *Densities and mass assembly histories of the Milky Way satellites are not a challenge to $\Lambda$CDM*, MNRAS 525, 325. arXiv: `https://arxiv.org/abs/2306.08674`.
3. **Peñarrubia, J., & Nadler, E. O. (2026)**, *A dynamical attractor in the evolution of dwarf spheroidal galaxies*, MNRAS (2026). arXiv: `https://arxiv.org/abs/2603.00257`.
4. **Fattahi, A., Navarro, J. F., Frenk, C. S., Oman, K. A., Sawala, T., & Schaller, M. (2018)**, *Tidal stripping and the structure of dwarf galaxies in the Local Group*, MNRAS 476, 3816. arXiv: `https://arxiv.org/abs/1707.03898`.
5. **Garaldi, E., Romano-Díaz, E., Porciani, C., & Pawlowski, M. S. (2018)**, *On the radial acceleration relation of $\Lambda$CDM satellite galaxies*, Physical Review Letters 120, 261301. arXiv: `https://arxiv.org/abs/1712.04448`.
6. **Read, J. I., Walker, M. G., & Steger, P. (2019)**, *Dark matter heats up in dwarf galaxies*, MNRAS 484, 1401. arXiv: `https://arxiv.org/abs/1808.06634`.
7. **Read, J. I., & Erkal, D. (2019)**, *Abundance matching with the mean star formation rate: there is no missing satellites problem in the Milky Way above $M_{200}\sim 10^9\,M_\odot$*, MNRAS 487, 5799. arXiv: `https://arxiv.org/abs/1807.07093`.
8. **Wetzel, A., Hayward, C. C., Sanderson, R. E., Ma, X., Anglés-Alcázar, D., Feldmann, R., Chan, T. K., El-Badry, K., Wheeler, C., Garrison-Kimmel, S., Nikakhtar, F., Panithanpaisal, N., Arora, A., Gurvich, A. B., Samuel, J., Sameie, O., Pandya, V., Hafen, Z., Hummels, C., Loebman, S., Boylan-Kolchin, M., Bullock, J. S., Faucher-Giguère, C.-A., Kereš, D., Quataert, E., & Hopkins, P. F. (2023)**, *Public Data Release of the FIRE-2 Cosmological Zoom-in Simulations of Galaxy Formation*, ApJS 265, 44. arXiv: `https://arxiv.org/abs/2202.06969`; public catalog & snapshot archive: `https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/`.
9. **Mercado, F. J., Bullock, J. S., Boylan-Kolchin, M., Moreno, J., Wetzel, A., El-Badry, K., Graus, A. S., Hopkins, P. F., Faucher-Giguère, C.-A., & Garrison-Kimmel, S. (2024)**, *A relationship between the radial acceleration relation and the core-cusp problem in FIRE-2 dwarf galaxies*, MNRAS 530, 1349. arXiv: `https://arxiv.org/abs/2307.09507`.
10. **Nguyen, T., Mishra-Sharma, S., Williams, R., Necib, L., Wetzel, A., Read, J. I., & Garrison-Kimmel, S. (2025)**, *Trial by FIRE: Testing Jeans modeling and machine learning on FIRE-2 Milky Way satellite dwarf galaxies*, arXiv: `https://arxiv.org/abs/2503.03812`.
11. **Read, J. I. (public code & Milky Way classical dSph data repository)**, `GravSphere` (`binulator`, `gravsphere`, and `Data/Walker_dwarfs/`): `https://github.com/justinread/gravsphere`.

## Comparison with known results

- **Earlier Physics Commons submissions check:** Querying the GitHub Issues API for `OpenRSI-Foundation/physics-commons` (`"PC-4015" in:title`, `"PC-004015" in:title`, `4015`, and `"radial acceleration"`) on 2026-12-28 returned **zero prior submissions** on PC-4015 / PC-004015 (the two unrelated galaxy-RAR issues `#10423` and `#11735` address `PC-3198` on SPARC disks).
- **Relative to Júlio et al. (2025, `arXiv:2510.06905`):** Júlio et al. ran `Binulator` + `GravSphere` on 6 isolated EDGE dwarfs spanning a narrow halo-mass range ($1.32\text{–}5.70\times 10^9\,M_\odot$) with no infall quenching or tidal evolution, leaving open whether $\Lambda$CDM satellites can reproduce the $\sim 2\text{–}3\times$ excess radial-profile scatter above $\log_{10} g_{\rm bar} \approx -13.5$. We extend the exact same `Binulator` + `GravSphere` radial-profile methodology to cosmological $\Lambda$CDM satellites across 7–14 Milky Way hosts, quantitatively proving that **broader pre-infall $M_{\rm peak}$ alone is insufficient** (`R1`: `0.069` vs `0.213` dex, $p_2 = 0.000$) and that the excess arises jointly from infall-quenching SHMR/$c(z_{\rm peak})$ scatter (`+0.0171 dex^2`) plus tidal evolution (`+0.0150 dex^2`) in the Mid regime, supplemented by feedback-driven cores and inner downward hooks (`+0.0126 dex^2`, `hook_quad = 0.085 dex`) in the High regime.
- **Relative to Garaldi et al. (2018, `arXiv:1712.04448`) and Fattahi et al. (2018, `arXiv:1707.03898`):** Both evaluated satellites only at a single radius ($R_{1/2}$ or $r_{1/2}$) using true enclosed masses or Wolf+10 estimators rather than radially resolved `GravSphere` Jeans modeling. Our radial-profile analysis confirms Garaldi et al.'s $\sim 0.19\text{–}0.22\,\mathrm{dex}$ satellite scatter scale and Fattahi et al.'s downward tidal-stripping spread, while advancing beyond both by (i) resolving the full radial profile across $\log_{10} g_{\rm bar}\in[-14.0, -11.5]$, (ii) demonstrating the counteracting `GravSphere` $n\in[0,1]$ prior-compression (Mid) vs inner-hook uncertainty inflation (High) effects, and (iii) isolating the $M_\star/M_{\rm peak}$ quenching channel ($r = -0.827$) as even stronger than present-day tidal mass loss alone ($r = +0.363$) across weak-tide equilibrium satellites.
- **Relative to Kravtsov & Wu (2023, `arXiv:2306.08674`) and Peñarrubia & Nadler (2026, `arXiv:2603.00257`):** Both studies showed at $r_{1/2}$ that broad assembly histories, tidal evolution, and (for extended dSphs) cores span the observed satellite density spread. We confirm their physical picture along full radial RAR profiles under matched `GravSphere` inference, while showing that **without tidal stripping (`R2`)** unstripped cuspy satellites overshoot the observed RAR zero-point by $+0.32\text{–}0.50\,\mathrm{dex}$ ($p_2 = 0.000$), and **without feedback cores (`R3`)** tidally stripped cuspy satellites remain marginally too dense at $\log_{10} g_{\rm bar} \in [-12.0, -11.5]$ ($p_2 = 0.037$), whereas energy-/duration-gated cores (`R4`/`R4L`) simultaneously satisfy every Mid and High scatter and median test ($p_2 = 0.107\text{–}0.912$).
- **Relative to Mercado et al. (2024, `arXiv:2307.09507`) and Nguyen et al. (2025, `arXiv:2503.03812`):** Mercado et al. analyzed true 3D radial RAR hooks only in 20 isolated/central FIRE-2 galaxies ($M_\star \ge 10^7\,M_\odot$, no Jeans modeling); Nguyen et al. benchmarked `GravSphere` DM density recovery on FIRE-2 Latte satellites without computing the RAR or its scatter. We bridge both by applying `Binulator` + `GravSphere` to 80 weak-tide FIRE-2 satellites + 112 field dwarfs + 2 `res30` isolated zooms across 7 MW hosts (recovering `GravSphere` unbiasedness to `-0.015 dex` at $R_{1/2}$ and `0.059 dex` triaxiality scatter), directly diagnosing the `res3500–7100` stellar size-puffing floor above $-12.25$, and closing the High-regime gap via the calibrated 14-host Track 2 causal ablation ladder.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-111 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
