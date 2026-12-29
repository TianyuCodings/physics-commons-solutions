# Revision Summary for PC-000056 (Issue #11847)

This document summarizes all revisions made to `SOLUTION.md` and `verify.py` in response to the three reviewer requests on issue `#11847` (`pc-intake:revision-1`).

### Recommended Revised Issue Title
- **Previous title:** `[PC-56] Solution: Constraints against small linear/diatomic carriers for DIBs at 6196, 6440, 6623 and cyclic C4+ at 5039; size bound of about 61 C atoms for 6`
- **Revised title:** `[PC-56] Solution: Constraints on strongly polar small linear carriers and EDIBLES X candidates (6196, 6440, 6623 A), cyclic C4+ (5039 A), and conditional contour size estimates (16–129 C) for 6196 A`

---

## Response to Reviewer Request 1

> *1. Please narrow the headline exclusion of small linear or diatomic carriers: your own Sec. 2.2 finds diffuse-cloud dipole windows between about 0.04 and 0.20 D (depending on assumed density and collision rates) that reproduce the observed rotational temperatures, so weakly polar carriers are not excluded and the result is not model-independent (the Sec. 3 width comparison tests CH+-like Doppler broadening, not carrier size as such). The HFHe+ mismatch concerns one candidate, and its 18 sigma uses only the line-position error with a rigid rotor and a computed B''; please include the model uncertainty (published He-HF+ rovibronic calculations, doi:10.1063/1.1629672, report large-amplitude bending and rotational constants) or state the figure as conditional.*

### Exact Changes Made
1. **Narrowed headline and `## Claim` scope (no model-independent exclusion of all small linear/diatomic carriers):**
   - **Before:** Claimed a *"Quantitative refutation of the small linear/diatomic carrier paradigm"* and *"rigorous, model-independent negative exclusions of both prominent 2025 small-molecule DIB carrier proposals"*.
   - **After:** Explicitly narrowed throughout `## Result`, `## Claim`, `## Derivation` (Sec. 2.2), and `## Comparison with known results`. We now state explicitly that steady-state diffuse-cloud collisional–radiative equilibrium leaves **allowed weakly polar dipole windows** ($\mu \in [0.036, 0.051]\,\text{D}$ standard diffuse neutral, $[0.068, 0.096]\,\text{D}$ diffuse ion, $[0.141, 0.198]\,\text{D}$ Langevin ion ceiling at $n_{\rm H}=100\,\text{cm}^{-3}$, $[0.051, 0.072]\,\text{D}$ hot $\text{CH}^+$ gas, shifting to $[0.445, 0.627]\,\text{D}$ at $n_{\rm H}=1000\,\text{cm}^{-3}$; $\mu \le 0.179\,\text{D}$ for $\lambda 6623$). Weakly polar small linear carriers are explicitly stated as **not excluded**, and the excitation constraint is labeled **model-dependent** (constraining *strongly polar* linear carriers with $\mu \gg 0.2\,\text{D}$ at diffuse-cloud densities and strictly nonpolar $\mu = 0$ small rotors).
2. **Clarified what Sec. 3 tests:**
   - **Before:** Framed Sec. 3's 12-sightline comparison as a general refutation of small carriers.
   - **After:** Explicitly states in `## Result`, `## Claim`, and Sec. 3.1 that comparing $\sigma_{6196}$ against $b(\text{CH}^+)$ and $\sigma_{6614}$ tests and refutes **EDIBLES X's $\text{CH}^+$-like turbulent Doppler-broadening hypothesis**, rather than carrier size directly.
3. **Scoped the $\text{HFHe}^+$ mismatch to one candidate, stated $18.3\text{--}18.4\sigma$ as strictly conditional, and incorporated published $\text{He–HF}^+$ rovibronic calculations (`doi:10.1063/1.1629672` and `doi:10.1063/1.1629671`):**
   - **Before:** Reported an unconditional *"18.3–18.4σ discrepancy"* for $\text{HFHe}^+$ using only the observational error $\sigma(|\Delta_Q|) = 0.10\,\text{cm}^{-1}$ and a rigid-rotor Hill–Van Vleck Hamiltonian at $B'' = 1.94\,\text{cm}^{-1}$.
   - **After:** Directly opened and verified **Lotrich, Wormer, & van der Avoird (2004, *J. Chem. Phys.* 120, 93, `doi:10.1063/1.1629671`, Paper I)** and **Dhont, Zeimen, Groenenboom, & van der Avoird (2004, *J. Chem. Phys.* 120, 103, `doi:10.1063/1.1629672`, Paper II)**, adding both to `## Sources`, Sec. 1.2, and `verify.py` Module 1:
     - Emphasized that the audit tests **one specific candidate** in EDIBLES X Table 5.
     - Benchmarked against Dhont et al.'s full coupled-diabatic rovibronic calculations of global-minimum linear $\text{He–HF}^+$ ($\text{He–H–F}^+, \theta = 0^\circ$): $B_0 = 0.9057\,\text{cm}^{-1}$ ($D = 2.61\times 10^{-5}\,\text{cm}^{-1}$), Table III $E(5/2) - E(3/2) = 4.5273\,\text{cm}^{-1}$, spin-orbit splitting $^2\Pi_{1/2}(0,0) - {}^2\Pi_{3/2}(0,0) = 265.55\,\text{cm}^{-1}$ ($382.1\,\text{K}$; $273.1\,\text{cm}^{-1}$ at $r = 1.0273\,\text{\AA}$), and zero parity splitting ($0.0000\,\text{cm}^{-1}$ at $J=3/2,5/2$). Quantified the rovibronic/large-amplitude-bending reduction of $B$: $-4.94\%$ vs. linear rigid-rotor $B_e = 0.9527\,\text{cm}^{-1}$ ($-10.09\%$ vs. end-over-end $B_{\rm end} = 1.0073\,\text{cm}^{-1}$), and up to $-17.8\%$ in vibrationally excited states ($B = 0.7832\,\text{cm}^{-1}$ in $v_s = 2$). Also noted Lotrich et al. (2004, Table VIII & Figs. 7–8) showing no separate local minimum at $\theta = 180^\circ$ ($\text{H–F–He}^+$) on the ground $X\,^2\Pi$ PES.
     - Stated **$18.31\text{--}18.37\sigma$ strictly conditionally** (rigid rotor, zero theoretical error on $B'' = 1.94\,\text{cm}^{-1}$, observational error $0.10\,\text{cm}^{-1}$ only) and propagated realistic $5\%$ and $10\%$ rovibronic/bending model uncertainties on $B''$, reducing the spectroscopic significance to **$3.75\text{--}3.76\sigma$ ($5\%$)** and **$1.90\text{--}1.91\sigma$ ($10\%$)**.

---

## Response to Reviewer Request 2

> *2. Please correct the statement that every candidate in EDIBLES X Tables 5 and 8 violates abundance or stability limits by factors of 100 to 100 million: NO2+ is not evaluated in Sec. 4 or Module 4, CrH+ is only shown to need 7.8 to 14.6 percent of gas-phase Cr at f = 0.01 (not a violation), and only SrD- is worked out among the deuterides. Either add the missing calculations or limit the statement to the species actually excluded.*

### Exact Changes Made
1. **Removed the blanket exclusion claim and added a complete 32-species audit in both Sec. 4 and `verify.py` Module 4:**
   - **Before:** Claimed every candidate in Tables 5 and 8 violated abundance or stability limits by $10^2\text{--}10^8\times$, omitted `NO^{2+}`, only computed `CrH+` gas-phase Cr fraction ($7.8\text{--}14.6\%$ at $f=0.01$), and only worked out `SrD-` among the 25 Table 8 deuterides.
   - **After:** Added complete species-by-species tables and calculations covering **all 7 Table 5 and all 25 Table 8 candidates** (32 total), cleanly separating four categories:
     - **Already ruled out spectroscopically (`f`) in EDIBLES X itself (7/32):** `SrH` (Table 5) and `SrD`, `CaD`, `MgD`, `GaD`, `CrD`, `ZnD` (Table 8).
     - **Hard bare elemental-budget violations (ignoring $\text{D/H}$ and chemistry):** $0/32$ at $f = 1$, and **$13/32$ at $f = 0.01$** (all Table 8 heavy/refractory deuterides: `SrD-`, `SrD`, `YD-`, `ZrD-`, `YD`, `MoD`, `TiD+`, `RhD+`, `RuD`, `RuD-`, `RuD+`, `PdD-`, `PdD+`, by factors $2.02\text{--}45.4\times$ even at $100\%$ deuteration). Explicitly stated that **none** of the 7 Table 5 species violate hard elemental budgets alone at $f \gtrsim 0.01$.
     - **Unfractionated cosmic $\text{D/H}$ ceiling ($\text{D/H} = 2.0\times 10^{-5}$, Prodanović et al. 2010; verified invariant across $1.5\text{--}2.31\times 10^{-5}$ with Linsky et al. 2006):** **$20/25$ Table 8 deuterides** exceed $X_{\rm gas}\cdot(\text{D/H})$ at $f = 1$ ($1.57\text{--}2.27\times 10^4\times$), and **$25/25$** exceed it at $f = 0.01$ ($5.18\text{--}2.27\times 10^6\times$). Also noted that $7/9$ Table 8 $\lambda 6196$ deuterides have pure $\Sigma$ ground terms incompatible with $\Pi\to\Delta$.
     - **Explicit model-dependent diffuse-cloud chemical/stability calculations added for every missing species:**
       - **`NO^{2+}` (newly added):** Explicitly shown NOT to be an elemental violation ($4.6\times 10^{-7}$ of gas-phase N at $f=1$). Using Dawber et al. (1994, `doi:10.1088/0953-4075/27/11/014`, $\text{IE}(\text{NO}\to\text{NO}^{2+}) = 38.476\,\text{eV}$; $\text{IE}_2 = 29.212\,\text{eV} \gg 13.6\,\text{eV}$ H I Lyman limit), NIST $\text{IE}(\text{NO}) = 9.2642\,\text{eV}$, UMIST `RATE22` CR ionization (#822, #831, #832) and $\text{NO}^+$ DR (#1726), plus exothermic charge transfer with $\text{H}/\text{H}_2$ ($k_{\rm CT} = 2\times 10^{-9}\,\text{cm}^3\,\text{s}^{-1}$), steady state caps $[\text{NO}^{2+}]/[\text{NO or NO}^+] \le 4.36\times 10^{-10}$, yielding a model-dependent deficit of **$1.05\times 10^3\times$ ($f=1$) / $1.05\times 10^5\times$ ($f=0.01$)** even if $100\%$ of gas-phase N were in NO, or **$5.5\times 10^7\times$ ($f=1$) / $5.5\times 10^9\times$ ($f=0.01$)** for realistic $\text{NO}/\text{H} \le 10^{-9}$ (alongside Baková et al. 2008 predissociation and $\Sigma\to\Pi$ mismatch).
       - **`CrH+` (clarified & extended):** Explicitly stated that $7.8\text{--}14.6\%$ of gas-phase Cr at $f=0.01$ ($6.2\text{--}11.6\%$ using Jenkins's own reference $\log\epsilon_{\rm Cr} = 5.72$) is **not** an elemental violation. Added a separate thermochemical/kinetic steady-state calculation using Elkind & Armentrout (1987, `doi:10.1063/1.452138`, $D_0(\text{CrH}^+) = 1.37 \pm 0.09\,\text{eV} \implies \text{Cr}^+ + \text{H}_2$ endothermic by $3.11\,\text{eV} = 36{,}100\,\text{K}$) and Romero et al. (2022, DR dissociation of $\text{CrH}^+$): radiative association ($k_{\rm RA} \le 10^{-15}\,\text{cm}^3\,\text{s}^{-1}$) vs. DR ($\alpha_{\rm DR}(70\,\text{K}) = 3.1\times 10^{-7}\,\text{cm}^3\,\text{s}^{-1}$) caps $[\text{CrH}^+]/[\text{Cr}^+] \le 1.61\times 10^{-5}$, giving a model-dependent deficit of **$48\text{--}91\times$ ($f=1$)** and **$4.8\times 10^3\text{--}9.1\times 10^3\times$ ($f=0.01$)** before $^7\Sigma^+$ metastability.
       - **All hydride/deuteride anions (`KH-`, `SrH-`, `CaH-`, plus `CaD-`, `NaD-`) and `FeD+`:** Explicitly tabulated bare elemental ratios and model-dependent REA/photodetachment (with 5 verified NIST SRD 69 metal-hydride EAs all $< 1.0\,\text{eV}$) or RA/DR deficits ($53.6\text{--}1.58\times 10^5\times$ at $f=1$ for Table 5 anions; $3.36\times 10^4\text{--}2.83\times 10^7\times$ at $f=1$ for the 3 non-`f` deuterides surviving unfractionated $\text{D/H}$ at $f=1$).

---

## Response to Reviewer Request 3

> *3. Please present the lambda 6196 size as a conditional estimate rather than a size bound (including in the title), since your own output ranges from about 16 to 129 carbon atoms with the assumed geometry and temperature, and compare it with earlier work, notably Kazmierczak et al. (arXiv:1009.5192 and arXiv:1009.5194), who linked the lambda 6196 width to C2 excitation temperature and rotational broadening.*

### Exact Changes Made
1. **Reframed $\lambda 6196$ size strictly as a conditional estimate (never a "size bound"):**
   - **Before:** Title read *"size bound of about 61 C atoms for 6[196]"*; `## Result` and Sec. 3 called it a *"rotational-contour size bound"* and *"size constraint"*, highlighting $\sim 61$ C atoms while relegating $16$ and $129$ C atoms to bullet points.
   - **After:** Removed "size bound" from the recommended title, `## Result`, `## Claim`, Sec. 3.3, `## Verification`, and `## Comparison with known results`. Prominently presented the full conditional span **$N_C \approx 16\text{--}129$ carbon atoms** across assumed molecular geometry (linear chain, planar oblate PAH, spherical cage) and assumed rotational temperature $T_{\rm rot} \in [20, 85]\,\text{K}$ in an explicit 4-temperature × 3-geometry table (including $T_{\rm rot} = 20\,\text{K}$, Kaźmierczak et al.'s median $T_{\rm kin} = 38\,\text{K}$ and median $T_{04} = 57\,\text{K}$, and Bhatt et al.'s $85\,\text{K}$: planar PAH $N_C = 29, 41, 50, 61$; spherical cage $62, 86, 105, 129$; linear chain $16, 20, 23, 26$), and framed even the $T_{\rm CMB}$ floor ($B_{6196} \le 0.054\,\text{cm}^{-1}$ median) as strictly conditional on the unresolved thermalized rotational-contour model.
2. **Added direct quantitative comparison with Kaźmierczak et al. (`arXiv:1009.5192` and `arXiv:1009.5194`):**
   - **Before:** Neither paper was cited or compared.
   - **After:** Directly downloaded, read, cited, and embedded both published tables (`arXiv:1009.5192` Table 2, $N=11$; `arXiv:1009.5194` Table 6, $N=18$) into `verify.py` Module 3, Sec. 3.2, `## Sources`, and `## Comparison with known results`:
     - Reproduced their exact correlations: $\text{FWHM}(6196)$ vs. $T_{02}(\text{C}_2)$ ($r = +0.805, p = 0.0028$, $\rho = +0.755$), $T_{04}(\text{C}_2)$ ($r = +0.547, p = 0.0187$, published $0.55$), and $T_{\rm kin}$ ($r = +0.589, p = 0.0340$, published $0.59$); null/negative $\text{FWHM}(\text{CH}\,4300)$ correlation ($r = -0.185$ raw, $-0.726$ resolution-corrected); and the direct $\text{FWHM}(6196)$ vs. $\text{FWHM}(5797)$ correlation in their Table 6 ($r = +0.635, p = 0.0047$).
     - Credited Kaźmierczak et al. (2009, 2010) explicitly for establishing the link between $\lambda 6196$ width, $\text{C}_2$ excitation temperature, and rotational broadening of a nonpolar/centrosymmetric carrier, and stated plainly what our analysis adds (testing EDIBLES X's $\text{CH}^+$-Doppler hypothesis and side-DIB $T_{\rm rot}$ on EDIBLES's 12 single-cloud sightlines without assuming $\text{C}_2$ co-spatiality, plus stick-spectrum second-moment calibrations of conditional $B_{6196}$ and $N_C$ values).

---

## Verification Check
Executed from `/tmp` under strict warning enforcement (`cd /tmp && time python3 -W error /workspace/submission/PC-000056/verify.py`):
- **Exit code:** `0` (zero warnings, zero network/file I/O).
- **Compute time:** `0.21 s` (`1.09 s` total wall time).
- All numbers in `SOLUTION.md` and `CHANGES.md` match `verify.py` output verbatim.
