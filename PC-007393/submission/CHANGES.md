# Revision Summary for PC-007393 (Addressing Reviewer Requests on Issue #13066)

This revision updates `SOLUTION.md` and `verify.py` to address all three reviewer requests on Issue #13066, plus minor citation and resolution-threshold corrections identified against primary arXiv sources.

---

## Reviewer Request 1
> *Please reconcile Result points 1 and 2 with your section 4B table: model M2d reaches $10^{8.47}$ (Galacticus, evolved-anchored) and M6 reaches $10^{8.52}$ (infall-anchored), yet you state that stronger low-mass depletion cannot relax the bound toward $10^{8.6}$ and the headline ranges include neither. Either justify why these models lie outside the theoretically allowed range or narrow the conclusions accordingly.*

### How Addressed
We performed both a literature-grounded bound-SHMF audit (now verified live in `verify.py` Suite 4) and narrowed Result points 1–2 and Section 4B so there is zero contradiction between headline statements and table entries:

1. **Infall-anchored `M6` (`pyHalo` Keeley+24, $f_t=1$, $10^{8.52}\,M_\odot$) is a prior–model inconsistency, not a theoretically allowed model**:
   - Gannon et al. (2025, arXiv:2501.17362, Sec. IV.B) and Gilman et al. (2025, arXiv:2511.07513, Sec. IV.C; 2026, arXiv:2606.05277) explicitly define the Galacticus and Symphony priors on the **evolved (bound)** subhalo abundance ($f_s\Sigma_{\rm sub} = 0.0075\,\mathrm{kpc}^{-2}$ Galacticus, $0.005\,\mathrm{kpc}^{-2}$ Symphony after $15\%$ central-galaxy suppression), obtaining $\Sigma_{\rm sub} = 0.15, 0.10\,\mathrm{kpc}^{-2}$ specifically by dividing by Du et al. (2025)'s $20\times$ stripping factor ($\bar{f}_{\rm bound} = 0.05$).
   - Du et al. (2025, arXiv:2503.07728, Sec. VI) explicitly note that Keeley et al. (2024) omitted pre-infall stripping of indirect infallers and therefore suppressed the bound SHMF by only $7\times$ ($2.86\times$ higher). Our live Suite 4 audit confirms $N(10^8\text{--}10^9)/\text{base} = 2.726$, $N(10^9\text{--}10^{10})/\text{base} = 3.024$, $r_8 = 2.756$, meaning infall-anchored `M6` predicts $f_s\Sigma_{\rm sub} \approx 0.021\,\mathrm{kpc}^{-2}$ ($2.8\times$ above Galacticus and $3.5\text{--}4.2\times$ above Symphony/Ponos).
   - Once consistently evolved-anchored to the simulation-predicted bound abundance (Convention A), `M6` collapses to **$10^{7.44}\,M_\odot$** (Galacticus, $\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Evo} = -0.02$) and **$10^{7.18}\,M_\odot$** (Symphony), fully within the headline range (`M6b`: $10^{7.25} / 10^{7.10}\,M_\odot$).
2. **`M2d` (100% destruction $<10^9\,M_\odot$, reaching $10^{8.47}\,M_\odot$ evolved / $10^{8.12}\,M_\odot$ infall) lies outside the simulation-allowed range, AND Result point 2 is narrowed accordingly**:
   - Suite 4 directly computes the resolved CDM bound-SHMF disruption ratios: `M2b` ($<10^8\,M_\odot$) preserves $N(10^8\text{--}10^9)/\text{base} = 0.999$, whereas `M2c` ($<10^{8.5}\,M_\odot$) destroys **$15.4\%$** ($0.846$) and `M2d` ($<10^9\,M_\odot$) destroys **$53.1\%$** ($0.469$, $r_8 = 0.518$).
   - This contradicts resolved group-scale simulations and SAMs: Symphony Group fiducial ($300\,m_p = 9.9\times 10^8\,M_\odot$) and five high-resolution Group resimulations ($300\,m_p = 1.2\times 10^8\,M_\odot$, Nadler et al. 2023, arXiv:2209.02675), MW/LMC self-similarity down to $M_{\rm sub}/M_{\rm host} \sim 10^{-5}$, Galacticus resolved to $5\text{--}8\times 10^7\,M_\odot$ with unchanged slope $\alpha_b = -1.94$ under central-galaxy baryons (Gannon et al. 2025; Du et al. 2025), and idealized tidal-survival runs (Du et al. 2024; Aguirre-Santaella et al. 2025). `M2d` is also disfavored by the 28-lens data under both anchors ($\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Inf/Evo} = -1.78 / -0.92$).
   - **Narrowed wording in Result points 1–2**: Explicitly specifies that mass-independent stronger stripping ($\Delta_0 < 0$) and stronger low-mass depletion confined below the $10^8\,M_\odot$ simulation-resolved scale (up to 100% destruction `M2b`: $10^{7.68} / 10^{7.64}\,M_\odot$ Galacticus) cannot relax the bound toward $10^{8.6}\,M_\odot$, while explicitly acknowledging that unphysical sharp destruction pushed into the resolved $10^{8.5}\text{--}10^9\,M_\odot$ range (`M2c`–`M2d`) *does* relax single-model conditional bounds to $10^{7.91}\text{--}10^{8.12}\,M_\odot$ (infall) and $10^{7.98}\text{--}10^{8.47}\,M_\odot$ (evolved).
3. **Section 4B table updates**: Partitioned explicitly into *Baseline & Theoretically Allowed Models* vs. *Out-of-Range Diagnostic Stress Tests* (`M2c`, `M2d`), flagged inconsistent infall-anchored `M6`/`M6b` values with footnotes, and added evolved-anchored $\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Evo}$ alongside $\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Inf}$ for all 14 models.

| Quantity / Model | Previous Submission | Revised Submission |
|---|---|---|
| Result point 1–2 scope | Blanket claim that stronger low-mass depletion cannot relax toward $10^{8.6}$; `M2d`/`M6` omitted from Result 1–2 | Explicitly scoped to theoretically allowed simulation-consistent models; `M2d` ($10^{8.47}$) & infall `M6` ($10^{8.52}$) explicitly reconciled in Result 1–2 & Section 4B |
| Section 4B evidence column | Only $\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Inf}$ reported | Both $\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Inf}$ and $\Delta\ln\mathcal{Z}_{\rm Gal}^{\rm Evo}$ reported (e.g. `M2d`: $-1.78 / -0.92$; `M6`: $+0.17 / -0.02$; `M1`: $-1.89 / +0.46$) |
| Resolved bound-SHMF audit | Not computed in `verify.py` | Live in Suite 4: $N(10^8\text{--}10^9)/\text{base} = 0.999$ (`M2b`), $0.846$ (`M2c`), $0.469$ (`M2d`), $2.726$ (`M6`) |

---

## Reviewer Request 2
> *Please support the projection in Derivation sections 2–3 for changes of tidal model, for example by including the 2D ray-tracing benchmark you cite (it is not in verify.py) and a direct forward-model comparison for at least one non-baseline tidal model. If that is not possible, please present all non-baseline bounds as unvalidated surrogate estimates, since the sharp-cutoff comparison does not test tidal changes.*

### How Addressed
We implemented **both** requested validations live from scratch in `verify.py` (pure stdlib + `numpy` + `scipy`):

1. **Live 2D finite-source single-halo and two-plane ray-tracing benchmark (`verify.py` Suite 2d; Derivation Section 2.2)**:
   - Replaced the previously unverified "1–2%" assertion with a live 17-case exact 2D Gaussian surface-brightness ray-tracing benchmark spanning $M \in [10^6, 10^9]\,M_\odot$, $f_{\rm bound} \in [0.02, 1.0]$, both `du24` ($f_t < 1$) and `nfw_trunc_only` ($f_t = 1$) tracks, and both minimum ($\lambda_t = +1/8$) and saddle ($\lambda_t = -1/8$) parities.
   - Measured variance ratio `var_sur / var_2D` = **`0.957–0.998`** across $M \in [10^7, 10^9]\,M_\odot$ (**$0.2\text{--}4.3\%$** max deviation; `0.962–1.002` at $10^6\,M_\odot$), plus a live two-plane exact ray-tracing parity-averaged check across $z_l \in \{0.2, 0.4, 0.8, 1.4\}$ (ratio $0.95$ at $z_l = 0.4$, $0.85$ at $z_l = 0.8$).
2. **Live direct 7-plane 2D finite-source quad forward-model comparison across FOUR non-baseline tidal models (`verify.py` Suite 3B; Derivation Section 2.4)**:
   - Built an exact recursive 7-plane 2D finite-source quad-lens forward-modeling engine with local Gauss-law convergence-sheet neutralization, curvature-triggered 2D pixel ray-tracing (verified live to `9.82e-4` median relative error against 100%-pixel `25×25` ray-tracing), exact Poisson thinning across $\Sigma_{\rm sub}$, and an exact Rao-Blackwellized correlated 4-image quad likelihood via 1D FFT convolution over all $650^4 \approx 1.79\times 10^{11}$ quad combinations per grid point (verified live to `1.28e-4` max error against direct $N^4$ summation).
   - Tested **four distinct non-baseline tidal models** (`M4` $\eta_c = 0$, `M1` $\Delta_0 = -0.50$, `M2b` hard cut $< 10^8\,M_\odot$, `M6` `Keeley24` + $f_t = 1$) at both $\Sigma_{\rm true} = 0.25\,\mathrm{kpc}^{-2}$ (JWST-data-like) and $\Sigma_{\rm true} = 0.15\,\mathrm{kpc}^{-2}$ (Galacticus), across 4 prior/anchor pairs each (32 total non-baseline checks):
     - $\Sigma_{\rm true} = 0.25$: surface $R^2 = 0.726\text{--}0.971$, **median $|\Delta| = 0.112\,\mathrm{dex}$**, max $|\Delta| = 0.292\,\mathrm{dex}$; directly confirms `M1`'s $+1.23\,\mathrm{dex}$ anchoring flip (`6.49 -> 7.72` direct vs. `6.71 -> 7.74` projected) and `M6`'s $-1.20\,\mathrm{dex}$ anchoring collapse (`8.46 -> 7.26` direct vs. `8.58 -> 7.24` projected, error $-0.01\,\mathrm{dex}$ on EvoGal and $-0.02\,\mathrm{dex}$ on EvoSym).
     - $\Sigma_{\rm true} = 0.15$: surface $R^2 = 0.831\text{--}0.972$, **median $|\Delta| = 0.079\,\mathrm{dex}$**, max $|\Delta| = 0.255\,\mathrm{dex}$.
3. **Updated systematic error budget & scope transparency**: Updated Result point 1 and `## Which open part` to cite the directly measured surrogate error ($\sim 0.10\,\mathrm{dex}$ median, up to $0.25\text{--}0.29\,\mathrm{dex}$ on extreme $3\times$ stripping-normalization shifts) and explicitly state that Suite 3B holds quad macromodel eigenvalues fixed without pixel-level extended-arc refitting.

| Validation Item | Previous Submission | Revised Submission |
|---|---|---|
| Single-halo 2D ray-tracing | Cited "1–2%" in text; **missing from `verify.py`** | **Live in Suite 2d** (17 cases, `du24` & $f_t=1$, min & sad): `0.2–4.3%` variance agreement (`0.957–0.998`), plus live two-plane test |
| Non-baseline tidal forward-model test | None (only Nierenberg+26 sharp HMF cutoff) | **Live in Suite 3B** (7-plane 2D finite-source quads, 4 non-baseline models × 2 truths = 32 checks): median $\lvert\Delta\rvert = 0.079\text{--}0.112\,\mathrm{dex}$, max $0.255\text{--}0.292\,\mathrm{dex}$ |

---

## Reviewer Request 3
> *In section 4D and Suite 6 the minimum divergence for $10^{7.4}$, $10^{7.8}$ and $10^{8.2}$ is attained at the largest cut in your discrete CDM bank ($10^9$), so it is not shown to be the minimum over arbitrary stronger depletion. Please extend the family until the minimum is interior (or reaches pure line-of-sight), or restate the lens numbers as applying only to the models tested.*

### How Addressed
We replaced the discrete CDM bank (previously capped at $M_{\rm cut} = 10^9\,M_\odot$) in `verify.py` Suite 6 and `SOLUTION.md` Result point 4 / Section 4D with an exact per-mass decomposition of the compound-Poisson log characteristic function ($\Psi_{\rm sub}(\omega) = \sum_{j=1}^{20} \Delta\Psi_{{\rm sub}, j}(\omega)$, verified to relative error `1.15e-15`) and optimized over:
1. Continuous hard-cut $M_{\rm cut} \in [10^6, 10^{10.7}]\,M_\odot$ (all the way to pure LOS) with $\Sigma_{\rm sub}^{\rm CDM} \le 0.15$;
2. Non-parametric arbitrary per-mass survival fraction $w(m) \in [0, 1]$ across all 20 mass bins (20D L-BFGS-B);
3. Non-parametric 4-level partial-stripping convex mixture across $\Delta_0 \in \{0, -0.35, -0.75, -1.25\}$ plus destruction in all 20 bins (80D BFGS);
4. Plus simulation-consistent $m_{\rm infall} < 10^8\,M_\odot$ depletion and unbounded $w(m) \ge 0$ benchmarks.

All three arbitrary-depletion classes converge to the **same strictly interior global minimum** at $M_{\rm cut}^* \approx 90\,M_{\rm hm}$ for $M_{\rm hm} \in [10^{7.4}, 10^{8.6}]\,M_\odot$ (reaching the pure-LOS boundary at $10^{9.0}\,M_\odot$).

| True WDM $M_{\rm hm}$ | Old Discrete Bank (capped $\le 10^9$) $D_{84}$ / $\mathbb{E}[\sigma_{28}]$ / $N_{3\sigma}$ | New Global Min (Cont. / Arb. $w\in[0,1]$ / Mix) $D_{84}$ / $\mathbb{E}[\sigma_{28}]$ / $N_{3\sigma}$ | Optimal Interior $M_{\rm cut}^*$ | Sim-Consistent ($<10^8\,M_\odot$) $D_{84}$ / $N_{3\sigma}$ |
|---|---:|---:|---:|---:|
| $10^{7.4}\,M_\odot$ | $0.138$ / $0.53\sigma$ / $913$ | **$0.1023$ / $0.45\sigma$ / $1232$** | $10^{9.37}\,M_\odot$ (interior) | $0.3213$ / $392$ |
| $10^{7.8}\,M_\odot$ | $0.450$ / $0.95\sigma$ / $280$ | **$0.3225$ / $0.80\sigma$ / $391$** | $10^{9.74}\,M_\odot$ (interior) | $0.6468$ / $195$ |
| $10^{8.2}\,M_\odot$ | $1.011$ / $1.42\sigma$ / $125$ | **$0.8415$ / $1.30\sigma$ / $150$** | $10^{10.13}\,M_\odot$ (interior) | $1.1156$ / $113$ |
| $10^{8.6}\,M_\odot$ | $1.829$ / $1.91\sigma$ / $69$ | **$1.7522$ / $1.87\sigma$ / $72$** | $10^{10.43}\,M_\odot$ (interior) | $1.8295$ / $69$ |
| $10^{9.0}\,M_\odot$ | $3.104$ / $2.49\sigma$ / $41$ | **$3.1015$ / $2.49\sigma$ / $41$** | $10^{10.65}\,M_\odot$ (LOS wall) | $3.1043$ / $41$ |

---

## Additional Citation & Accuracy Corrections
- Fixed author initials and verbatim arXiv titles in `## Sources` verified directly against arXiv metadata (`Gannon, C.` instead of `Gannon, A.`; `Ono, M.` instead of `Ono, Y.`; exact titles for Du et al. 2025 `2503.07728`, Keeley et al. 2025 `2511.07765`, Ono et al. 2025 `2505.15226`, Aguirre-Santaella et al. 2025 `2506.01152`, Benson et al. 2026 `2606.12137`, Du et al. 2024 `2403.09597`, Tekverk et al. 2026 `2610.31881`, Mansfield et al. 2024 `2308.10926`, Green et al. 2021 `2103.01227`).
- Added primary citation Nadler et al. (2023, arXiv:2209.02675) and corrected the Symphony Group resolution statement in Section 3 to distinguish fiducial Group runs ($300\,m_p = 9.9\times 10^8\,M_\odot$) from the 5 high-resolution Group resimulations ($300\,m_p = 1.2\times 10^8\,M_\odot$).
- Updated `## Comparison with known results` to reference Issue #13066 rather than stating 0 prior submissions.
