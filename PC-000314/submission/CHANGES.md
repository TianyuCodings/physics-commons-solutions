# Revision Round 2 Summary for PC-000314 (GitHub Issue #11541)

All three Round-2 reviewer requests on Issue `#11541`—plus independent audit corrections to `## Claim` canonical formatting, Section 1 analytical lineshape/echo formulas, `## Result` #4 Craddock HS ratio, and Qin et al. (2012) author metadata—have been addressed in full in `SOLUTION.md`, `verify.py`, and the GitHub Issue Sync Guide below. Every updated number is reproduced deterministically offline by `env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error verify.py` (executed from `/tmp`, exit code `0`, runtime `76.2 s`, zero warnings).

---

## Round-2 Reviewer Request 1: Full Issue-Body Consistency & Shortened `Result` Section

**Reviewer request:**
> 1. Please bring the whole issue text in line with your revised SOLUTION.md: 'Earlier submissions this builds on' still says incoherent hopping at J = 20 cm^-1 gives 4.48 to 7.24 nm, bracketing 6.6 nm, without saying that this needs the added 606 cm^-1 mode (with the 1588 cm^-1 mode alone it gives 7.41 to 12.20 nm), and 'Which open part' still says you close the screening loophole raised in Echternach (2026). The issue's Result section is cut off before the corrected Kalra text, so please shorten it so that text appears.

**What changed:**
- **Shortened `## Result` strictly below the 3,500-character GitHub issue truncation limit** (`3091` chars / `3169` bytes, `< 3,350` chars; previously ~6,800 chars, which truncated mid-way through item 2 before the Kalra and 2D-UV results). Every headline bound AND the complete corrected 3-model Kalra text (`7.41–12.20 nm` with `1588 cm^-1` alone, `6.25–10.22 nm` adding Jaiswal's `750 cm^-1` mode, and `4.48–7.24 nm` bracketing `6.6 nm` *only* when adding the phenomenological `606 cm^-1` mode at `1000 cm^-1`) now appear in full without truncation.
- **Shortened ALL other synced sections below GitHub issue truncation limits** (with zero `###` subheadings) and made `## Claim` strictly canonical (`partial result`) so zero text is ever cut off on Issue `#11541`:
  - `## Which open part`: `1389` chars / `1394` bytes (`< 1,450`) — removed the stale claim of *"closing the nanoconfined-water dielectric-screening loophole raised in Echternach (2026)"* and replaced it with the accurate statement that this work evaluates the open dynamic dipolar-fluctuation question left unanswered in Echternach (2026, Sec. 3.1.5 & 4.2.3) within equilibrium Onsager–Pekar electrodynamics.
  - `## Comparison with known results` (maps to `### Earlier submissions this builds on`): `2348` chars / `2395` bytes (`< 2,400`, safely below the 2,500-char limit that previously truncated Kalra mid-sentence) — updated Kalra, Craddock, Firmenich, and Echternach entries to match `SOLUTION.md` 100%.
  - `## Sources` (maps to `### Sources used`): `2861` chars / `2887` bytes (`< 2,900`, safely below the 3,000-char limit), with Qin et al. (2012, `PMC3499651`) second author corrected to `C.-W. Chang` (matching the primary XML).
- **Independent mathematical & consistency audit fixes:** Fixed Derivation §1 analytical formulas so units and prefactors match `verify.py` ($\operatorname{Re}g(t)$ factor $\frac{1}{\pi\hbar}$, $\Delta^2 \ge 2k_B T \lambda_{\rm solv}/\hbar^2$, and slow-bath $4\operatorname{Re}g(t)-\operatorname{Re}g(2t)\approx \frac{2}{3}\Delta^2 t^3/\tau_E \implies \tau_{\rm echo}=2(3\tau_E/(4\Delta^2))^{1/3}=(6\tau_E/\Delta^2)^{1/3}$, verified against exact quantum $\tau_{\rm echo}$ at $\varepsilon_0=20$ to $0.4\%$); aligned `## Result` #4 ratio (`0.21–1.63x Craddock HS`) with Derivation §4.2 and `verify.py`; and clarified $|b\rangle\langle a|/|a\rangle\langle b|$ and $\theta_{ab}\approx 85^\circ\text{–}90^\circ$ in Derivation §4.2.
- **Updated Issue Title** (line 1 of `SOLUTION.md`) from the blurred `~4-9 fs` phrasing to distinguish Drude-only HEOM (`7.35–8.63 fs`) from separate cumulant FID (`3.94–4.37 fs`).
- **Provided a complete copy-paste GitHub Issue #11541 & Repo Sync Guide** at the bottom of this file so every section of Issue `#11541` and `PC-000314/README.md` is updated together.

---

## Round-2 Reviewer Request 2: Separate Drude-Only HEOM (`7.35–8.63 fs`) from Cumulant FID (`3.94–4.37 fs`)

**Reviewer request:**
> 2. Please correct the statement, in 'Comparison with known results' and in the issue text, that converged HEOM with the 1588 cm^-1 mode gives 3.9 to 8.6 fs (9.0 fs in the issue): the HEOM in verify.py has only a Drude bath and no vibrational mode. Its site-coherence times are 7.35 to 8.63 fs (18.22 fs for c12 = 0.8), while the 3.9 fs end comes from the separate cumulant free-induction calculation.

**What changed:**
- **Eliminated every conflation of Drude HEOM with the `1588 cm^-1` cumulant FID calculation** across `SOLUTION.md` (Title, `Result` #2, `Which open part`, `Derivation` Sec. 2–3, `Verification`, `Comparison with known results`) and `verify.py` (Sec. 2 & Sec. 3 headers and summary assertions):
  - **Converged Padé `[2/3]` HEOM** is explicitly labeled everywhere as **Drude-bath-only (no discrete intramolecular vibrational mode)**. Its verified site-superposition first-$1/e$ coherence lifetimes are **`7.35–8.63 fs`** across all uncorrelated ($c_{12} = 0$) physiological parameter sets ($J \in [10, 101.2]\,\mathrm{cm}^{-1}$, $\lambda_{\rm env} \in [850, 1000]\,\mathrm{cm}^{-1}$, $\tau_c \in [30, 160]$ fs, $\Delta E \in [0, 388]\,\mathrm{cm}^{-1}$), and **`18.22 fs`** at $c_{12} = 0.8$.
  - **Separate 2nd-order cumulant ($J = 0$) calculation** (multi-component protein-Trp hydration bath of Qin et al. 2012, $\lambda_{\rm env} \in [850, 1300]\,\mathrm{cm}^{-1}$) is explicitly identified as the source of the shorter lower end: $\tau_{\rm FID} \in [6.64, 8.67]$ fs (solvent-only) and **`[3.94, 4.37]` fs** when adding the $1588\,\mathrm{cm}^{-1}$ indole mode ($S = 0.50$), with first-$1/e$-crossing $\tau_{\rm echo} \in [19.6, 46.6]$ fs (solvent-only) and **`[8.07, 8.45]` fs** with the $1588\,\mathrm{cm}^{-1}$ mode.
  - In Section 4 (`Physiol. 6D+vib`), explicitly labeled `fact. +1588` in `verify.py` and `SOLUTION.md` to confirm that the $1588\,\mathrm{cm}^{-1}$ mode is applied as a factorized pure-dephasing envelope multiplying the Drude-HEOM propagator $C_{\rm pol}(T_w)$, not inside the HEOM Liouvillian.

| Statement | Before (Round 1 / Issue #11541) | After (Round 2) |
| :--- | :--- | :--- |
| Issue title | `... lasts only ~4-9 fs at 310 K ...` | `... (7.35–8.63 fs Drude HEOM; 3.94–4.37 fs Cumulant FID) ...` |
| `Comparison with known results` (Craddock) | *"and intramolecular 1,588 cm^-1 mode in converged Padé HEOM collapses site coherence to 3.9–8.6 fs"* (`3.9–9.0 fs` in issue) | Explicitly separated: **`7.35–8.63 fs`** (`18.22 fs` at $c_{12}=0.8$) in **Drude-bath-only Padé HEOM (no vibrational mode)** vs. **`3.94–4.37 fs`** in the **separate cumulant FID calculation** adding the `1588 cm^-1` mode |
| `verify.py` Sec. 3.5 | Printed individual `tau_sup` rows without explicit Drude-only summary vs. cumulant FID | Explicitly prints `Drude-only HEOM tau_sup = [7.35, 8.63] fs (c12=0), 18.22 fs (c12=0.8); separate cumulant FID w/1588 = [3.94, 4.37] fs` and asserts exact bounds |

---

## Round-2 Reviewer Request 3: Include $^1L_b$ in 2D-UV Analysis & Narrow $^1L_a$-Only Claims

**Reviewer request:**
> 3. The 2D-UV analysis includes only the 1La state, so the claim that only inter-site coherences survive the double-crossed polarization is not established: tryptophan's nearby 1Lb state has a roughly perpendicular transition moment, and your polarization formula gives a 1La/1Lb coherence pathway on a single residue a nonzero weight (1/12 at 90 degrees). Jaiswal et al. (2022), which you cite, report such vibronic coherence and population transfer on 50 to 220 fs timescales, so please include 1Lb and show how the two signals would be told apart, or narrow the discriminator claim and SNR thresholds to a 1La-only model.

**What changed (we both narrowed the $^1L_a$-only claims AND quantitatively included $^1L_b$ in `verify.py` and `SOLUTION.md`):**
- **Narrowed the $^1L_a$-only discriminator claim and SNR table (`SOLUTION.md` Result #4, Which open part, Derivation Sec. 4.1, Verification, Comparison; `verify.py` Sec. 4.1):**
  - Retracted the overbroad claim that *"only inter-site coherences survive"* double-crossed polarization in broadband $270$–$290$ nm 2D-UV. Explicitly restricted the polarization-nulling statement and single-spectrum $5\sigma$ SNR table to the **$^1L_a$-only excitonic model** (assuming $^1L_b$ is excluded spectrally or perfectly subtracted).
- **Added full quantitative single-residue $^1L_a/^1L_b$ contamination & discrimination audit (`verify.py` Sec. 4.2, `SOLUTION.md` Result #4 & Derivation Sec. 4.2), grounded in newly opened primary sources (`Yang, Zhang, Wang, & Zhong 2012` `PMC3468670`; `Jaiswal et al. 2022` `PMC9305959`; `Salmahaminati & Roca-Sanjuán 2024` `PMC11339992`; `Torrez et al. 2024` `PMC11238237`; `Albinsson & Nordén 1992`):**
  1. **Exact polarization tensor weights:** Verified in `verify.py` that while purely incoherent intra-residue $^1L_a \leftrightarrow {}^1L_b$ population transfer still vanishes ($< 10^{-19}$), single-residue $^1L_a/^1L_b$ coherence survives $\langle\pi/4, -\pi/4, \pi/2, 0\rangle$ with orientational weight $\pm\frac{1}{12}\sin^2\theta_{ab} = \mathbf{\pm 0.083333}$ ($\pm 1/12$ at $\theta_{ab} = 90^\circ$) and $\mathbf{\pm 0.082700}$ (at $85^\circ$).
  2. **Amplitude & integrated signal comparison:** Because all 8 Trp residues in tubulin contribute (no $2/8 = 1/4$ pair dilution) and a single Trp lacks a degenerate "$^1L_a + {}^1L_b$" bi-exciton near $\omega_a + \omega_b$ (no automatic SE–ESA cancellation; PA1 at $3.37$ eV and PA2 at $3.76$ eV lie below the $4.2$–$4.7$ eV UV band, Jaiswal et al. 2022), single-residue $^1L_a/^1L_b$ coherence has raw prefactor $R_{\rm intra}^{(ab)} = \frac{5}{12}(\mu_b/\mu_a)^2\sin^2\theta_{ab} = \mathbf{0.0863}$ (at Yang et al.'s $\mu_b/\mu_a = 0.455$, $\theta_{ab}=90^\circ$; range $0.0662$–$0.1211$ for $\mu_b/\mu_a \in [0.40, 0.539]$)—already $8.8\times$ larger than realistic physiological $6.0$ D inter-site coherence ($0.00984$) and $27\times$ larger than Strickler–Berg $J=10\,\mathrm{cm}^{-1}$ ($0.00317$). Even pure single-site Drude dephasing (nonpolar $^1L_b \implies \frac{1}{2}$ variance) gives $\tau_{\rm FID}(^1L_a/^1L_b) = 11.34$ fs vs. $7.95$ fs inter-site. Across experimental $^1L_a/^1L_b$ timescales ($T_2 = 30$–$70$ fs in protein GB1, Yang et al. 2012; sub-$50$ fs and $220$ fs coherent transfer, Jaiswal et al. 2022), the integrated broadband signal $\mathcal{S}_{\rm intra}^{(ab)} \in [0.043, 0.370]$ overwhelms realistic physiological inter-site signals by **$48.9$–$373\times$** ($6.0$ D) and **$659$–$30{,}427\times$** ($J = 10\,\mathrm{cm}^{-1}$), and rivals the Craddock Haken–Strobl comparator ($0.21$–$1.63\times$).
  3. **Quantitative evaluation of four discrimination strategies:**
     - *Red-edge tuning ($\ge 295$–$300$ nm):* Computed transform-limited Gaussian UV pulse bandwidths at $295$ nm: $\Delta\tilde{\nu} = 2102.7, 1471.9, 736.0\,\mathrm{cm}^{-1}$ ($\Delta\lambda = 18.30, 12.81, 6.40$ nm) for $\tau_{\rm FWHM} = 7, 10, 20$ fs. Thus $7$–$10$ fs pulses inevitably excite $^1L_b$, whereas $\sim 20$ fs red-edge pulses suppress direct $^1L_b$ excitation (while sub-$50$ fs CI mixing from $^1L_a$ remains a caveat).
     - *MT-vs-control differencing (intact MT vs. OD-matched depolymerized tubulin dimers or monomer Trp):* Raises statistical $5\sigma$ SNR by $\sqrt{2}$ ($15.6$–$35.5$ for HS benchmarks on $[2\tau_{\rm FWHM}, 300\text{ fs}]$), while even a $1\%$ subtraction mismatch still exceeds the physiological inter-site signal ($\le 1.2\times 10^{-3}$).
     - *$\omega_2$ beat-frequency filtering:* Inter-site `1JFF` splittings obey $\Omega_{12} \le 390.1$ ($J=20$) / $407.8\,\mathrm{cm}^{-1}$ ($6.0$ D), cleanly separated from sharp $720$–$750\,\mathrm{cm}^{-1}$ and $1588\,\mathrm{cm}^{-1}$ $^1L_a/^1L_b$ vibronic beats (noting the caveat that $|\Delta E_{ab}|$ crosses zero during solvation within $\sim 100$ fs).
     - *Late-delay gating ($T_w \in [250, 600]$ fs and $[500, 1000]$ fs):* Past $250$ fs, $T_2 = 30$–$70$ fs electronic $^1L_a/^1L_b$ coherence decays to $\mathcal{S}_{\rm intra} = 3.9\times 10^{-5}$–$6.6\times 10^{-3}$, while long-lived HS hypotheses remain cleanly testable with control-differenced $5\sigma$ SNR $= \mathbf{13.63}$ (static-only $20$ ps), $\mathbf{26.34}$ ($300$ fs illustrative), and $\mathbf{75.27}$ (Craddock $\gamma^*=50\,\mathrm{cm}^{-1}$). Past $500$ fs ($[500, 1000]$ fs), even a $220$ fs tail drops to $0.042$ ($14.3\times$ below the $20$ ps benchmark $\mathcal{S}_{\rm real} = 0.599$, differenced SNR $= \mathbf{11.80}$).

| 2D-UV Aspect | Before (Round 1) | After (Round 2) |
| :--- | :--- | :--- |
| Double-crossed polarization claim | *"Only inter-site electronic coherences survive"* | Narrowed strictly to the **$^1L_a$-only model**; proved single-residue $^1L_a/^1L_b$ survives with weight $+1/12$ ($90^\circ$) / $+0.0827$ ($85^\circ$), $R_{\rm intra}^{(ab)} = 0.0863$ |
| Broadband $^1L_a/^1L_b$ vs. inter-site ratio ($T_2 = 30$–$220$ fs) | Not computed | **$48.9$–$373\times$** physiological $6.0$ D; **$659$–$30{,}427\times$** physiological $J=10$; **$0.21$–$1.63\times$** Craddock HS |
| Discrimination & late-delay testability ($T_w \in [250, 600]$ fs, MT-minus-control) | Not computed | Red-edge ($\ge 295$ nm, $\sim 20$ fs, $\Delta\lambda=6.4$ nm) + control differencing + $\omega_2 < 500\,\mathrm{cm}^{-1}$ + late delays: $5\sigma$ differenced SNR $= \mathbf{13.63}$ ($20$ ps), $\mathbf{26.34}$ ($300$ fs), $\mathbf{75.27}$ (Craddock) |

---

## GitHub Issue #11541 & Repo Sync Guide

To bring **every section** of GitHub Issue `#11541` and the materials repository (`PC-000314/`) completely in line with this revision (and prevent any truncation), replace ALL of the following fields before commenting `/recheck`:

1. **Issue Title:**
```text
[PC-314] Solution: Open-Quantum-System Bounds on Microtubule Electronic Coherence (7.35–8.63 fs Drude HEOM; 3.94–4.37 fs Cumulant FID), Incoherent Transport, and 2D-UV Detectability
```

2. **`### Which open part does this address?`** (`1389` chars):
```markdown
PC-314 asks at physiological temperature and hydration: (i) how long electronic phase coherence persists in intact microtubules, (ii) whether it mediates excitation transport, and (iii) how to distinguish coherent from incoherent transfer via a phase-sensitive observable.

Improving the theoretical/numerical-bound record within equilibrium linear Gaussian spin-boson / Frenkel-exciton theory constrained by published tubulin/microtubule data, this work addresses parts (i)–(ii) by evaluating the open dynamic dipolar-fluctuation question left unanswered in Echternach (2026, `10.3389/fmolb.2026.1840116`, Sec. 3.1.5, 4.2.3) within equilibrium Onsager–Pekar electrodynamics, auditing the $\mu=6.0$ D coupling overestimate in Celardo et al. (2019) / Babcock et al. (2024) / Patwa et al. (2024), computing the converged Drude-bath-only HEOM coherent-oscillation boundary $\lambda_{\rm crit}(J,\tau_c)$, and quantifying the vibrational-model sensitivity of incoherent Förster interpretations of Kalra et al. (2023); for part (iii) it derives $^1L_a$-only double-crossed 2D-UV $5\sigma$ SNR thresholds alongside a single-residue $^1L_a/^1L_b$ contamination/discrimination audit. Direct wet-lab 2D-UV spectroscopy on intact microtubules (with monomer/depolymerization controls and red-edge or late-delay gating) and hypothetical non-equilibrium or strongly non-Gaussian mechanisms remain open.
```

3. **`### Earlier submissions this builds on`** (`2348` chars — strictly `< 2,500` so nothing is truncated):
```markdown
- **Earlier Physics Commons submissions:** Updates issue `#11541` (`CHANGES.md`); no other PC-314 submissions exist.
- **Craddock et al. (2014)** (`arXiv:1405.3170`): Assumed $\gamma^*=50$ cm$^{-1}$ ($300$–$600$ fs beating). **New:** Tubulin Stokes shifts ($\lambda_{\rm env}=977.5$–$1308.4$ cm$^{-1}$) give **$7.35$–$8.63$ fs** ($18.22$ fs at $c_{12}=0.8$) in converged Drude-bath-only Padé HEOM (no vibrational mode) and **$3.94$–$4.37$ fs** in the separate cumulant FID calculation adding the 1588 cm$^{-1}$ mode; coherent oscillations require $\lambda_{\rm env}<36.72$ cm$^{-1}$ ($26.6\times$ below tubulin at $J=62.82$, $\tau_c=160$ fs).
- **Celardo (2019), Babcock (2024), Patwa (2024), Gassab (2026):** Use $\mu=6.0$ D ($J_{\rm NN}=62.82$ cm$^{-1}$, $\lambda=0$). **New:** QED audit shows $6.0$ D exceeds Trp $^1L_a$ dipoles ($1.68$–$3.45$ D) by $3.0$–$12.7\times$ in $J_{ij}$; $N=104$ spirals localize to PR $=1.06$–$1.73$ ($\tau=8.0$–$8.3$ fs).
- **Kalra et al. (2023)** (`PMC10037452`): Measured $L_D=6.6\pm 0.1$ nm ($1.54$ nm FRET at $\mu_{\rm Trp}=2.07$ D). **New:** At $J=2.51$ cm$^{-1}$, all models give $0.56$–$1.53$ nm. At $J=20$ cm$^{-1}$, 1588 cm$^{-1}$ alone gives **$7.41$–$12.20$ nm** ($J_{\rm req}=10.82$–$17.82$), adding Jaiswal's 750 cm$^{-1}$ mode gives $6.25$–$10.22$ nm, and **$4.48$–$7.24$ nm** (bracketing $6.6$ nm) requires the added 606 cm$^{-1}$ mode at 1000 cm$^{-1}$ ($J_{\rm req}=18.22$–$29.47$ cm$^{-1}$); Drude HEOM confirms $k_{\rm HEOM}/k_F\le 0.985$.
- **Firmenich et al. (2026)** (`10.64898/2026.05.10.724047`): Generic $13$ fs baseline. **New:** Stokes-shift-anchored Drude-HEOM ($7.35$–$8.63$ fs), cumulant FID/echo ($3.94$–$8.67$ / $8.07$–$46.6$ fs), $\lambda_{\rm crit}$, and 2D-UV $^1L_a/^1L_b$ bounds.
- **Echternach (2026)** (`10.3389/fmolb.2026.1840116`, Sec. 3.1.5, 4.1.1, 4.2.3): Scales *static* noise by $(1030/74)^2\approx 194$ ($\sim 20$ ps), leaving dynamic fluctuations open. **New:** Onsager–Pekar KK shows high $\varepsilon_\parallel$ increases $\lambda_{\rm solv}$ ($+2.74$–$3.15\%$) and shortens $\tau_{\rm echo}$; 2D-UV audit gives $^1L_a$-only SNR bounds ($11.0$–$25.1$) and shows testing Prediction 6 requires separating single-residue $^1L_a/^1L_b$ coherence (weight $1/12$, $30$–$220$ fs) via controls, red-edge tuning, or late delays ($250$–$600$ fs: differenced SNR $13.6$–$75.3$).
```

4. **`### Result`** (`3091` chars — strictly `< 3,350` / `< 3,500` so the full corrected Kalra text and $^1L_b$ audit appear):
```markdown
At 310 K ($k_B T=215.46$ cm$^{-1}$) for 8-Trp $\alpha\beta$-tubulin (`1JFF`) and 104-Trp microtubule spirals:

1. **Dynamic dipolar solvation (Echternach 2026, Sec. 3.1.5, 4.2.3):** Echternach scales only *static* Coulomb noise by $(1030/74)^2\approx 194$ ($\approx 20$ ps), leaving dynamic fluctuations open. In linear Onsager–Debye–conductive theory for Trp $^1L_a$ ($\Delta\mu=5.5$ D, $a=3.5$ Å), raising $\varepsilon_0$ from 78.4 (74) to 1030 *increases* $\lambda_{\rm solv}$ by $+2.74\%$ ($+2.92\%$) Onsager ($+2.97$–$+3.15\%$ at $\sigma_\parallel=3$ S/m) and $+2.14$–$+2.28\%$ Born–Pekar; $\tau_{\rm FID}=6.56$–$7.46$ fs and $\tau_{\rm echo}\propto(\tau_D/\varepsilon_0)^{1/3}$ drops ($181.7\to 44.9\to 9.2$ fs at $\tau_D=145$ ps).

2. **Coupling & coherence (Drude HEOM vs. cumulant):** $\mu=6.0$ D ($f=0.6045$, $\tau_{\rm rad}=1.944$ ns) exceeds measured Trp dipoles ($1.68$–$3.45$ D; $J_{\rm NN}=62.82$ cm$^{-1}$ is $3.0$–$12.7\times$ above Strickler–Berg $5$–$20$ cm$^{-1}$). Tubulin Stokes shifts pin $\lambda_{\rm env}=977.5$–$1308.4$ cm$^{-1}$ ($\ge 838.5$ at 327 nm). **Drude-only Padé HEOM (no vibrational mode)** yields $\tau_{\rm sup}=7.35$–$8.63$ fs ($c_{12}=0$; $18.22$ fs at $c_{12}=0.8$). Separately, **2nd-order cumulant ($J=0$, $\lambda_{\rm env}=850$–$1300$)** gives $\tau_{\rm FID}=6.64$–$8.67$ fs (solvent) and $3.94$–$4.37$ fs with the 1588 cm$^{-1}$ mode ($S=0.50$), plus first-$1/e$ $\tau_{\rm echo}=19.6$–$46.6$ fs (solvent) and $8.07$–$8.45$ fs (with 1588).

3. **Phase boundary, Kalra (2023), & localization:** Drude-HEOM oscillations need $\lambda_{\rm env}<\lambda_{\rm crit}(160\text{ fs})=2.14$–$88.77$ cm$^{-1}$ ($J=10$–$101.2$; $8.7$–$1035\times$ below tubulin), zero overshoot, $k_{\rm HEOM}/k_F\le 0.985$. For Kalra ($6.6\pm 0.1$ nm), incoherent hopping at $J=20$ cm$^{-1}$ gives **7.41–12.20 nm** with 1588 cm$^{-1}$ alone ($J_{\rm req}=10.82$–$17.82$), 6.25–10.22 nm adding Jaiswal's 750 cm$^{-1}$ mode, and **4.48–7.24 nm** (bracketing 6.6 nm) *only* with the added 606 cm$^{-1}$ mode at 1000 cm$^{-1}$ ($2\lambda_{\rm tot}=4760$–$5200$, $J_{\rm req}=18.22$–$29.47$); $J=2.51$ gives 0.56–1.53 nm. $N=104$ spirals localize to PR $=1.06$–$1.73$ ($\tau=8.0$–$8.3$ fs).

4. **2D-UV ($^1L_a$-only & $^1L_b$ audit):** In a **$^1L_a$-only model**, $\langle\pi/4,-\pi/4,\pi/2,0\rangle$ nulls diagonal/FRET peaks; $5\sigma$ thresholds ($7$–$20$ fs) are $\mathrm{SNR}_{\rm diag}^{\min}=11.0$–$25.1$ for HS benchmarks (20 ps, 300 fs, Craddock) vs. $4.2\times 10^3$–$4.7\times 10^5$ (Drude-HEOM/$+1588$). **With $^1L_b$** ($\theta_{ab}=85^\circ$–$90^\circ$, $\mu_b/\mu_a=0.455$), single-residue $^1L_a/^1L_b$ coherence survives with weight $1/12$ ($90^\circ$; $R_{\rm intra}=0.0863$, no dilution/ESA cancellation), $49$–$30{,}400\times$ above physiological signals ($T_2=30$–$220$ fs; Yang 2012; Jaiswal 2022) and $0.21$–$1.63\times$ Craddock HS. Separation needs red-edge tuning ($\ge 295$ nm, $\sim 20$ fs), MT-vs-control differencing ($\sqrt{2}\times$ SNR), $\omega_2<500$ cm$^{-1}$ filtering, or late delays ($250$–$600$ fs: differenced SNR $13.6$–$75.3$).
```

5. **`### Sources used`** (`2861` chars — strictly `< 3,000` so nothing is truncated):
```markdown
- G. L. Celardo et al., *"On the existence of superradiant excitonic states in microtubules"*, *New J. Phys.* **21**, 023005 (2019), [arXiv:1809.03438](https://arxiv.org/abs/1809.03438).
- J. Echternach, *Front. Mol. Biosci.* **13**:1840116 (2026), [10.3389/fmolb.2026.1840116](https://doi.org/10.3389/fmolb.2026.1840116).
- T. J. A. Craddock et al., *"The feasibility of coherent energy transfer in microtubules"*, *J. R. Soc. Interface* **11**, 20140677 (2014), [arXiv:1405.3170](https://arxiv.org/abs/1405.3170).
- A. P. Kalra et al., *ACS Cent. Sci.* **9**(3), 352–361 (2023), [PMC10037452](https://pmc.ncbi.nlm.nih.gov/articles/PMC10037452/).
- N. S. Babcock et al., *"Ultraviolet Superradiance from Mega-Networks of Tryptophan in Biological Architectures"*, *J. Phys. Chem. B* **128**, 4035–4046 (2024), [arXiv:2302.01469](https://arxiv.org/abs/2302.01469).
- H. Patwa, N. S. Babcock, & P. Kurian, *Front. Phys.* **12**:1387271 (2024), [10.3389/fphy.2024.1387271](https://doi.org/10.3389/fphy.2024.1387271).
- V. K. Jaiswal et al., *J. Am. Chem. Soc.* **144**, 12884–12892 (2022), [PMC9305959](https://pmc.ncbi.nlm.nih.gov/articles/PMC9305959/).
- J. Yang, L. Zhang, L. Wang, & D. Zhong, *J. Am. Chem. Soc.* **134**, 16460–16463 (2012), [PMC3468670](https://pmc.ncbi.nlm.nih.gov/articles/PMC3468670/).
- Salmahaminati & D. Roca-Sanjuán, *ACS Omega* **9**, 35356–35363 (2024), [PMC11339992](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339992/).
- M. Torrez, A. Brajanovska, & K. Slowinska, *ACS Omega* **9**, 29848–29856 (2024), [PMC11238237](https://pmc.ncbi.nlm.nih.gov/articles/PMC11238237/).
- Y. Qin, C.-W. Chang, L. Wang, & D. Zhong, *J. Phys. Chem. B* **116**, 13320–13330 (2012), [PMC3499651](https://pmc.ncbi.nlm.nih.gov/articles/PMC3499651/).
- R. Wang et al., *"In-plane dielectric constant and conductivity of confined water"*, *Nature* **646**, 606–610 (2025), [arXiv:2407.21538](https://arxiv.org/abs/2407.21538).
- L. Gassab, O. Pusuluk, & T. J. A. Craddock, *Entropy* **28**(2), 204 (2026), [10.3390/e28020204](https://doi.org/10.3390/e28020204).
- F. Firmenich, P. Firmenich, & L. Firmenich, bioRxiv (2026), [10.64898/2026.05.10.724047](https://doi.org/10.64898/2026.05.10.724047).
- D. W. Pierce & S. G. Boxer, *Biophys. J.* **68**, 1583–1591 (1995), [PMC1282053](https://pmc.ncbi.nlm.nih.gov/articles/PMC1282053/).
- B. Albinsson & B. Nordén, *J. Phys. Chem.* **96**, 6204–6212 (1992), [10.1021/j100194a023](https://doi.org/10.1021/j100194a023).
- R. M. Hochstrasser, *Chem. Phys.* **266**, 273–284 (2001), [10.1016/S0301-0104(01)00232-4](https://doi.org/10.1016/S0301-0104(01)00232-4).
- J. Hu, R.-X. Xu, & Y. Yan, *J. Chem. Phys.* **133**, 101106 (2010), [10.1063/1.3484491](https://doi.org/10.1063/1.3484491).
- C. Consani et al., *Science* **339**, 1586–1589 (2013), [10.1126/science.1230758](https://doi.org/10.1126/science.1230758).
```

6. **Repo & `PC-000314/README.md` Sync Checklist:**
   - Replace `PC-000314/submission/SOLUTION.md`, `PC-000314/submission/verify.py`, `PC-000314/submission/CHANGES.md`, and regenerate `PC-000314/verify_output.txt` from `verify.py`.
   - **Overwrite `PC-000314/README.md` in full with the revised `submission/SOLUTION.md` (or a short pointer to it):** on `main`, `PC-000314/README.md` still contains stale Round-0 text (*"no-go bound ... refuting the $\Gamma \propto 1/\varepsilon^2$ extrapolation in Echternach 2026"*, old echo/Kalra/HEOM wording, and unqualified 2D-UV claims) and must be completely replaced.
   - Update `### Materials` on Issue `#11541` to the new pinned commit SHA after pushing the Round-2 files, then comment `/recheck`.
