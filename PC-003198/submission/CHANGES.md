# Revision Summary (`CHANGES.md`) — PC-003198 (Issue #11735)

This revision addresses all three reviewer requests from Issue `#11735` Comment 2, updates `SOLUTION.md` and `verify.py` accordingly, and publishes the end-to-end raw-snapshot extraction code `extract_fire2_full.py` (executed directly on all 46 public $z=0$ FIRE-2 DR2 snapshots to regenerate the exact 49-galaxy tables embedded in `verify.py`).

---

## Reviewer Request 1 — Reconcile Simulation Comparison with Table 3, Quote Same-Fit Mock-HI Values, and Report CR Tilted-Ring $\sigma_{\rm gal} = 0.000$

> *1. Please restate the simulation comparison to match your own Table 3, both in the Result section and in the headline claim that the hydrodynamical potentials match SPARC: the gravity-only values are sigma_rad = 0.012-0.029 dex, sigma_gal = 0.069-0.114 dex and a0 = 0.85-1.93, against SPARC's 0.033, 0.103 and 1.07; and the mock-HI values should quote a0, sigma_rad and sigma_gal from the same fit (for example, FIRE-2 Core tilted-ring has a two-component a0 = 1.69, while the quoted 1.15 is the one-component value), and the Result text should also report that the CR tilted-ring fit gives sigma_gal = 0.000.*

### What Changed
1. **Withdrew the overstated headline claim ("hydrodynamical potentials match SPARC's $(\sigma_{\rm rad}, \sigma_{\rm gal})$"):**
   - **Old (`#11735` `Result` #2):** *"Cosmological hydrodynamical potentials match SPARC's $(\sigma_{\rm rad}, \sigma_{\rm gal})$... Under SPARC-matched 2-component mock inference, true gravitational potentials reproduce SPARC's scatter budget."*
   - **New (`SOLUTION.md` `Result` #2 & Table 3):** Restated accurately to match Table 3 directly—across the four main gravity-only suites (`EAGLE Recal25 sph`, `FIRE-2 Core mid`, `FIRE-2 MHD+ mid`, `FIRE-2 CR mid`), 2-component fits give **$\sigma_{\rm rad} = 0.0125\text{–}0.0285$ dex** (systematically smaller than SPARC's $0.0330$ dex under independent errors), **$\sigma_{\rm gal} = 0.0616\text{–}0.1140$ dex** (spanning below to slightly above SPARC's $0.1031$ dex), and **$a_0 = 0.849\text{–}1.942 \times 10^{-10}\,\mathrm{m\,s^{-2}}$** (widely bracketing SPARC's $1.068$ across feedback suites, with MHD+ low at $0.849$, Core/EAGLE at $1.364\text{–}1.387$, and CR nearly $2\times$ higher at $1.942$). Note that the tiny shift in the lower edge of gravity-only $\sigma_{\rm gal}$ ($0.0687 \to 0.0616$ dex, driven by `FIRE-2 CR mid` shifting $0.0720 \to 0.0616$ and $a_0$: $1.933 \to 1.942$) reflects re-extracting all 49 raw FIRE-2 snapshots with our published `extract_fire2_full.py` (see Request 3 below).
2. **Eliminated all mixing of 1-component and 2-component parameters in mock-HI text:**
   - Every mock-HI stage in `Result` #2 now quotes $(a_0, \sigma_{\rm rad}, \sigma_{\rm gal})$ strictly from the **same** 2-component fit, with the corresponding 1-component $(a_0, \sigma_{\rm rad})$ reported separately in brackets where relevant:
     - **FIRE-2 Core `HI_raw`:** old mixed 1c $(0.194, 0.1410)$ with 2c $\sigma_{\rm gal}=0.3251$ $\to$ new 2c $(0.182, 0.1336, 0.3253)$ [1c: $(0.194, 0.1409)$].
     - **FIRE-2 Core `HI_Sig1_Jeans_Q2`:** old mixed 1c $(1.063, 0.0673)$ with 2c $\sigma_{\rm gal}=0.1523$ $\to$ new 2c $(1.144, 0.0660, 0.1533)$ [1c: $(1.066, 0.0673)$].
     - **FIRE-2 Core `TR_Sig1_AD_Q2`:** old mixed 1c $(1.151, 0.0634)$ with 2c $\sigma_{\rm gal}=0.1954$ (omitting 2c $a_0=1.691$) $\to$ new 2c **$(a_0=1.699, \sigma_{\rm rad}=0.0647, \sigma_{\rm gal}=0.2267)$** [1c: $(1.117, 0.0670)$].
     - **FIRE-2 CR `HI_Sig1_Jeans_Q2`:** old mixed 1c $(1.060, 0.0696)$ with 2c $\sigma_{\rm gal}=0.0835$ $\to$ new 2c $(1.164, 0.0683, 0.0836)$ [1c: $(1.062, 0.0697)$].
     - **FIRE-2 MHD+ `HI_Sig1_Jeans_Q2` / `TR_Sig1_AD_Q2`:** now explicitly quotes full 2-component triples $(0.895, 0.1027, 0.1622)$ and $(0.688, 0.1009, 0.1447)$ alongside 1-component $(0.498, 0.1067)$ and $(0.289, 0.1073)$.
3. **Explicitly reported FIRE-2 CR tilted-ring 2-component $\sigma_{\rm gal} = 0.0000$ and diagnosed its $N=7$ instability:**
   - `Result` #2 and `verify.py` now explicitly report `FIRE-2 CR TR_Sig1_AD_Q2` ($N=7$) 2-component $(a_0=1.278, \sigma_{\rm rad}=0.0695, \sigma_{\rm gal}=0.0000)$ [1c: $(1.203, 0.0718)$] AND print all 5 individual MC draws in `verify.py`, showing that 3/5 realizations hit the $\sigma_{\rm gal} = 0.0000$ boundary while 2/5 exhibit small-$N$ $a_0\text{–}\sigma_{\rm gal}$ degeneracy ($a_0 = 5.02\text{–}12.00$, $\sigma_{\rm gal} = 0.313\text{–}0.502$ dex).
   - Added a reference SPARC row to the top of Table 3 and a gravity-only range summary printout in `verify.py`.

---

## Reviewer Request 2 — State Distance-Method & Quoted-Error Dependence of SPARC $\sigma_{\rm gal}$ and Revise "Population-Wide" / Detection Wording

> *2. Please state in the Result section how strongly sigma_gal depends on the distance method and on the quoted errors, and revise the 'population-wide' and detection wording accordingly: refitting with your functions gives sigma_gal = 0.136 dex (Delta lnL = 55) for TRGB, 0.088 (6.6) for Hubble flow, 0.034 (0.2) for Ursa Major, 0.069 (5.2) without TRGB and Cepheid galaxies, and 0.074 (8.1) on the full sample with distance and inclination errors doubled.*

### What Changed
1. **Added all distance-method and error-scaling refits directly to `verify.py` (with standard errors, GP variants, and assertions), `SOLUTION.md` `Result` #1, and new Table 1a:**

| SPARC Subsample / Error Scaling | Independent Errors: $\sigma_{\rm gal}$ (dex), $\Delta\ln\mathcal{L}$ | + da Silva (2026b) GP: $\sigma_{\rm gal}$ (dex), $\Delta\ln\mathcal{L}$ |
|---|---:|---:|
| Full SPARC ($N=149$, nominal errors) | $0.1031 \pm 0.0109$, $+59.41$ | $0.0880 \pm 0.0109$, $+32.24$ |
| TRGB only (`f_D = 2`, $N=36$) | **$0.1362 \pm 0.0214$, $+54.91$** ($Q=1$: $0.0935$, $+17.89$; $Q=2$: $0.1576$, $+20.80$) | $0.1046 \pm 0.0196$, $+23.29$ |
| Hubble flow only (`f_D = 1`, $N=82$) | **$0.0905 \pm 0.0198$, $+6.61$** (`0.0881`, $+6.60$ at looser `tight=False` tol) | $0.1003 \pm 0.0196$, $+10.74$ |
| Ursa Major only (`f_D = 4`, $N=26$) | **$0.0345 \pm 0.0297$, $+0.22$** | **$0.0000$, $+0.00$** |
| Excluding TRGB & Cepheids ($N=110$) | **$0.0686 \pm 0.0154$, $+5.18$** | $0.0726 \pm 0.0149$, $+7.18$ |
| Full SPARC, $1.5\times (e_D, e_i)$ ($N=149$) | $0.0874 \pm 0.0124$, $+22.05$ | — |
| Full SPARC, $2\times e_D$ only / $2\times e_i$ only | $0.0897$ ($+18.67$) / $0.0953$ ($+32.80$) | — |
| Full SPARC, $2\times (e_D, e_i)$ ($N=149$) | **$0.0740 \pm 0.0146$, $+8.07$** | **$0.0660 \pm 0.0151$, $+5.22$** |
| TRGB only, $2\times (e_D, e_i)$ ($N=36$) | $0.1105 \pm 0.0233$, $+13.28$ | — |
| Excluding TRGB & Cepheids, $2\times (e_D, e_i)$ ($N=110$) | **$0.0000$, $+0.00$** | — |

   *(Note: switching Section 1 fits in `verify.py` uniformly to tight L-BFGS-B tolerances `tight=True` moves Hubble flow from `0.0881` to its exact MLE `0.0905` at $\Delta\ln\mathcal{L} = +6.61$ and high-mass $M_{\rm bar} \ge 10^{10}\,M_\odot$ from `0.0889` to `0.0916` at $+20.93$; every reviewer-quoted number matches to within $0.001\text{–}0.002$ dex.)*

2. **Added synthetic distance-method power calibration & top-contributor accounting (`verify.py` Sec. 1–2):**
   - For uniform true $\sigma_{\rm gal} = 0.10$ dex (10 MC seeds), synthetic power shows TRGB naturally yields the largest $\Delta\ln\mathcal{L}$ ($+32.68$) vs. Hubble flow ($+4.68$) because of its $4\times$ tighter $\sigma_u$; however, Ursa Major's observed $+0.22$ ($\hat{\sigma}_{\rm gal} = 0.035$ dex, $0.000$ with GP, mean $z_u^2 = 0.662$) falls well below the synthetic expectation of $+5.65$ [IQR $+4.43, +7.40$].
   - In baseline SPARC, the top 5 / top 10 galaxies account for $64.7\%$ / $92.4\%$ of total $\Delta\ln\mathcal{L}$, with 10/15 top contributors being TRGB/Cepheids (and 4 of the top 6 being $Q=2$ TRGB dwarfs).

3. **Revised all "population-wide" and "$>10\sigma$ detection" wording throughout `SOLUTION.md`:**
   - Removed `"Detection of coherent between-galaxy RAR scatter ... >10\sigma"` and `"establish that \sigma_{\rm gal} is a population-wide property"`.
   - Replaced with exact conditional wording stating that SPARC shows substantial excess coherent galaxy-level variance **relative to its published $(D, i, \Upsilon)$ error budget**, concentrated in the TRGB/Cepheid sample (with weak/null evidence in Ursa Major and modest $\Delta\ln\mathcal{L} = +5.2\text{ to }+6.6$ outside TRGB/Cepheids) and sensitive to a factor-of-two inflation of quoted distance and inclination uncertainties (which reduces the full-sample signal to $\Delta\ln\mathcal{L} = +8.07$ and eliminates $\sigma_{\rm gal}$ outside TRGB/Cepheids).

---

## Reviewer Request 3 — Publish Raw FIRE-2 Extraction Code (`extract_fire2_full.py`) & Establish End-to-End Traceability

> *3. Please publish the code that turns the raw FIRE-2 snapshots into the profile tables embedded in verify.py (your trajectory lists extract_fire2_full.py, which is not in the materials), because the simulation, mock-HI and pressure-budget results cannot currently be traced to the simulation data.*

### What Changed
1. **Published `/workspace/submission/PC-003198/extract_fire2_full.py`:**
   - The original `extract_fire2_full.py` from the `#11735` run was not retained in `/workspace/files/PC-003198/previous/`. Rather than leave the embedded FIRE-2 tables untraced, we wrote a clean, self-contained, fully documented `extract_fire2_full.py` (Python 3 stdlib + `numpy` + `h5py` only; zero `numba`/`pandas` dependencies; CLI flags `--workers`, `--galaxies`, `--outdir`, resumable caching) that downloads and extracts all 46 raw $z=0$ FIRE-2 DR2 HDF5 snapshots (49 galaxies, including all 3 ELVIS Local Group pairs and both ultra-faint dwarfs) directly from the official Flatiron public archive (`https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/`).
2. **Executed `extract_fire2_full.py` end-to-end on ALL 49 public FIRE-2 DR2 galaxies (42.3 min on 6 workers) and verified against `#11735`'s embedded tables:**
   - Across all 49 galaxies, our fresh extraction reproduces `#11735`'s embedded tables with:
     - maximum host-center difference: **`0.0659 kpc`** across all 49 galaxies;
     - maximum $|{\Delta M_{\star,30}}| / M_{\star,30}$: **`0.0359%`** across all 49 galaxies;
     - maximum per-galaxy median $|{\Delta g_{\rm tot,mid}}| / g_{\rm tot,mid}$ ($0.5\text{–}25\,\mathrm{kpc}$): **`0.93%`** (typical $0.13\text{–}0.43\%$, from random-seed sampling of the DM force-summation particles);
     - maximum per-galaxy median $|{\Delta P_{\rm CR,disk}}| / P_{\rm CR,disk}$ across all 12 CR runs: **`0.72%`** (typical $0.000\%$);
     - **`0 / 49`** changes in SPARC $Q \le 2$ kinematic selection pass/fail status.
3. **Embedded the exact freshly extracted tables into `verify.py` with SHA-256 provenance:**
   - `verify.py` now embeds the exact `fire2_meta.csv` (`sha256=2583370f0da5aa56d577e4ec1cccef14bab3dc761eafc5c55325a40afac1c5ab`) and `fire2_profiles.csv` (`sha256=ee8b7b6af7ee75f8f20c25604c6366c889549d00d50258b4725b64449c8cd558`) generated by the published `extract_fire2_full.py` and prints both checksums at startup.
   - All minor numerical changes between `#11735` and this revision in Tables 3–4 (e.g., `FIRE-2 Core TR_Sig1_AD_Q2` 2-comp $a_0: 1.691 \to 1.699$, $\sigma_{\rm rad}: 0.0620 \to 0.0647$, $\sigma_{\rm gal}: 0.1954 \to 0.2267$; `FIRE-2 CR mid` $\sigma_{\rm gal}: 0.0720 \to 0.0616$; CR dwarf $f_{P_{\rm CR}}: 2.55\% \to 2.53\%$; `m10q/m10v` offsets $+0.487/+0.237 \to +0.491/+0.243$ dex) come directly from replacing the prior embedded tables with the freshly re-extracted outputs of `extract_fire2_full.py`.
4. **Corrected two methodological descriptions in `SOLUTION.md` `Derivation` Sec. 2 to match the verified code:**
   - Corrected the cold-HI temperature cut from `$T < 10^4\,\mathrm{K}$` to the actual `$T < 2\times 10^4\,\mathrm{K}$` used in extraction (matching `#10423` and `#11735`).
   - Documented the full 2nd-order harmonic tilted-ring model ($c_0 + c_1\sin i\cos\theta + s_1\sin i\sin\theta + c_2\sin i\cos 2\theta + s_2\sin i\sin 2\theta$) actually fitted in `extract_fire2_full.py` (previously only the $m=1$ terms were written).
   - Documented clearly that the 16 EAGLE `RecalL0025N0752` spherical profiles are inherited unchanged from `#10423` (`Schuture/physics-commons-solutions@4787dfc/swarm/PC-003198/data/`).
   - Audited and trimmed `## Sources` to include exclusively references directly opened and verified during this revision.
