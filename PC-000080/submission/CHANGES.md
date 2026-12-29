# Revision Summary for PC-000080 (GitHub Issue #11480)

This revision addresses all three numbered reviewer requests on issue `#11480` and all three arXiv identifier errors flagged in the automatic citation check, plus full API verification of every arXiv reference in `## Sources`.

---

## Request 1: Withdraw and Redo the Finite-Extent Beaming Bound ($H/R_{\rm in} \le 100$)

### Reviewer critique
- The previous submission claimed that finite radial extent $H/R_{\rm in} \le 100$ limits unit-albedo cones to $a_{\rm pk} \le 18$.
- That value ($17.94$) was merely the largest $H/R_{\rm in} = 100$ entry in a Monte Carlo table that stopped at $\theta_f = 5^\circ$ and averaged over $200$ angular bins in $\cos i$; rerunning the MC at $\theta_f = 1^\circ$ with $2000$ bins gives $a_{\rm pk} \approx 28$, and the cylinder limit ($\theta_f = 0^\circ$) gives $\approx 43$.

### Changes made
1. **Withdrawn `a_pk <= 18`:** Removed the erroneous claim from `## Result`, `## Derivation`, and `## Comparison with known results`.
2. **Exact continuum Fredholm solver for truncated bicones ($0^\circ \le \theta_f \le 30^\circ$):** Implemented a deterministic, zero-binning-bias $m=0, 1$ Fredholm solver (`solve_truncated_bicone_fredholm` in `verify.py`) with antiderivative subtraction on same-cone kernels, fine waist paneling + Gauss–Legendre integration across opposite cones (energy conservation $|E_{\rm cons} - 1| < 4\times 10^{-4}$ down to $\theta_f = 0.25^\circ$, grid-converged between $N=200$ and $N=400$ to $0.3\%$).
3. **High-resolution MC bin-convergence verification:** Reran 3D Monte Carlo simulations (`200k` photons per run) at $\theta_f = 1^\circ, 2^\circ, 5^\circ, 10^\circ$ ($H/R_{\rm in}=100$) comparing `200`, `2000`, and `5000` equal-$\Delta\mu$ bins directly against the exact continuum Fredholm peak.
4. **Honest finite-extent + finite-albedo argument:**
   - At **unit albedo ($\omega = 1$)** and $H/R_{\rm in} = 100$, $a_{\rm pk}(\theta_f)$ increases monotonically as $\theta_f \to 0^+$ to the **exact cylinder upper bound $a_{\rm pk} = 43.67$** (linear cylinder scaling $a_{\rm pk}^{\rm cyl}(h) \sim 0.4145\,h$, directly refuting King 2009's geometric $a \sim 2h^2 = 20{,}000$ assumption in `arXiv:0811.1473`, Eq. 6).
   - Achieving $a_{\rm pk} > 18$ at $H/R_{\rm in} = 100$ requires ultra-narrow near-cylindrical openings $\theta_f < 5^\circ$ with extreme bounce counts ($\langle N\rangle = 766$ at $1^\circ$, $3963$ at $0^\circ$).
   - **Finite-albedo collapse:** Even $1\%\text{--}2\%$ per-bounce absorption ($\omega = 0.99, 0.98$) collapses narrow near-cylinders at $H/R_{\rm in} = 100$ ($\theta_f = 0^\circ$: $43.61 \to 2.07 / 1.53$; $\theta_f = 1^\circ$: $31.35 \to 4.72 / 2.86$), shifting the optimal angle outward to $\theta_f \approx 5^\circ\text{--}10^\circ$ with global peak $10.78$ ($\omega=0.99$) and $8.62$ ($\omega=0.98$).

### Before vs. After Numbers (Request 1)
| Quantity ($H/R_{\rm in} = 100$, $\omega = 1$ unless noted) | Previous submission | Revised submission |
|---|---|---|
| Claimed unit-albedo ceiling at $H/R_{\rm in} \le 100$ | $a_{\rm pk} \le 18$ (stopped at $\theta_f = 5^\circ$, 200 bins) | **Withdrawn**; exact continuum upper bound is **$43.67$** (cylinder limit $\theta_f = 0^\circ$, $\langle N\rangle = 3963$) |
| $\theta_f = 0.25^\circ$ / $0.5^\circ$ (Fredholm exact) | Not computed | **$39.15$** ($\langle N\rangle = 2185$) / **$35.76$** ($\langle N\rangle = 1421$) |
| $\theta_f = 1.0^\circ$ (Fredholm exact vs MC bin convergence) | Not computed | Fredholm **$31.37$** ($\langle N\rangle = 765.8$, $a(0) = 27.73$); MC: `200b` $= 14.67$ (bin-smeared), `2000b` $= 29.41 \pm 0.54$, `5000b` $= 30.32 \pm 0.87$ |
| $\theta_f = 2.0^\circ$ / $3.0^\circ$ (Fredholm exact) | Not computed | **$25.69$** (MC `2000b` $= 24.61 \pm 0.50$) / **$22.27$** |
| $\theta_f = 5.0^\circ$ / $10.0^\circ$ (Fredholm exact) | MC `200b`: $17.94$ / $12.48$ | Fredholm **$18.11$** / **$12.59$** (MC `200b`: $18.03$ / $12.76$) |
| Finite-albedo global peak over $\theta_f \in [0^\circ, 30^\circ]$ at $H/R_{\rm in}=100$ | Not computed | $\omega = 0.99$: **$10.78$** ($\theta_f \approx 5^\circ$); $\omega = 0.98$: **$8.62$** ($\theta_f \approx 10^\circ$); $\omega = 0.95$: **$6.03$** ($\theta_f \approx 15^\circ$) |

---

## Request 2: Separate Static-Wall Compton Asymptotics from Outflow MC & Reframe HLX/IMBH Threshold as Model-Dependent

### Reviewer critique
- Do not present $2.06\text{--}2.65$ as a proven Compton/Thomson ceiling confirmed even with outflow: $2.06\text{--}2.65$ comes from a static-wall asymptotic formula, and the $v_w = 0.2c$ outflow MC exceeds the matching $E_0 = 20\ \mathrm{keV}$ static-wall value of $2.06$ ($2.27$ in the previous output; $\sim 2.24\text{--}2.27$ at $25^\circ\text{--}30^\circ$ with more photons).
- Present the statement that sources above $\sim 3\text{--}5\times 10^{41}\ \mathrm{erg\,s^{-1}}$ require IMBHs or jets strictly as a **model-dependent estimate** explicitly stating all assumptions (static wall, fixed $\dot{m}_0 = 100$, hard-band factor applied to a bolometric luminosity).

### Changes made
1. **Explicit separation of static-wall asymptotics vs. moving outflows:**
   - Relabeled $a_{\rm refl,Th}^{(\le N_C)} \le C_{\rm Th} N_C^{1/3} = 2.06\text{--}2.65$ ($E > 10\ \mathrm{keV}, kT_e \le 0.3\ \mathrm{keV}$) throughout as a **static-wall** ($\beta_w = 0$) small-$s$ Laplace asymptotic formula, explicitly contrasting it with moving-outflow ($\beta_w > 0$) transport.
   - Added a converged `150k`-photon 3D Rayleigh/Thomson + cold Compton recoil Monte Carlo sweep across $\theta_f \in \{15^\circ, 20^\circ, 25^\circ, 30^\circ, 35^\circ, 40^\circ, 45^\circ\}$ for $\beta_w \in \{0, 0.2, 0.3\}$, comparing both horizontal wall-injection and isotropic central-source injection, plus $E_0 = 50\ \mathrm{keV}$ and softer $E > 5\ \mathrm{keV}$ cutoffs.
   - Explicitly stated and verified with assertions that:
     - For **static walls ($\beta_w = 0$)**, MC stays below the asymptotic formula at all angles: peak $1.88 \pm 0.02 < 2.06$ ($E_0 = 20\ \mathrm{keV}$; isotropic $1.66 \pm 0.03$) and $2.21 \pm 0.03 < 2.41$ ($E_0 = 50\ \mathrm{keV}$).
     - For **outflowing walls ($\beta_w > 0$)**, relativistic aberration and radial Doppler boosting **exceed** the matching static-wall value: at $E_0 = 20 \to >10\ \mathrm{keV}$, $\beta_w = 0.2$ reaches **$2.28 \pm 0.04$** ($25^\circ$) and **$2.24 \pm 0.03$** ($30^\circ$; isotropic $2.19 \pm 0.04$), $\beta_w = 0.3$ reaches **$2.85 \pm 0.06$** ($20^\circ$; isotropic $2.55 \pm 0.05$), and at $E_0 = 50\ \mathrm{keV}, \beta_w = 0.2$ reaches **$2.93 \pm 0.05$** ($25^\circ$, exceeding even the $E_0 = \infty, kT_e = 0.3\ \mathrm{keV}$ static value of $2.65$).
   - Also quantified the **energy-band dependence**: softer cutoffs ($E > 5, 3, 2\ \mathrm{keV}$) raise static $a_{\rm Th}$ to $2.97\text{--}4.43$, and $\beta_w = 0.2$ MC at $E > 5\ \mathrm{keV}$ reaches $3.56$.
2. **Model-dependent HLX/IMBH reframing:**
   - Replaced the categorical HLX/IMBH claim with a **model-dependent estimate** explicitly listing every assumption: (i) static vs. $0.2\text{--}0.3c$ outflowing funnel wall, (ii) Shakura–Sunyaev $L_{\rm int} = L_{\rm Edd}(M)(1 + \ln\dot{m}_0)$ with explicit sweep over $\dot{m}_0 \in \{30, 100, 300, 1000\}$ and $M \in \{1.4, 10, 20, 30, 50, 100, 400, 1000\}\,M_\odot$, and (iii) hard-band fraction $f_{\rm hard} \in \{1.0, 0.3\}$ (highlighting that applying the $>10\ \mathrm{keV}$ factor to a bolometric luminosity is an upper envelope for the $>10\ \mathrm{keV}$ band, whereas softer bands can beam more strongly).
   - Explicitly noted from Farrell et al. (2009, `arXiv:1001.0567`) that ESO 243-49 HLX-1 ($1.1\times 10^{42}\ \mathrm{erg\,s^{-1}}$) has a **soft** $0.2\text{--}10\ \mathrm{keV}$ spectrum ($kT_{\rm in} = 0.18\ \mathrm{keV}$, $\Gamma = 3.4$), so our $>10\ \mathrm{keV}$ Compton recoil bound does not directly cap its soft-band luminosity.

### Before vs. After Numbers (Request 2)
| Quantity | Previous submission | Revised submission |
|---|---|---|
| Interpretation of $2.06\text{--}2.65$ | Presented as a proven Compton/Thomson ceiling "confirmed even with a $0.2c$ outflow" | Strictly presented as **static-wall ($\beta_w=0$) asymptotic formula** ($E > 10\ \mathrm{keV}$, $kT_e \le 0.3\ \mathrm{keV}$) |
| $E_0=20\to >10\ \mathrm{keV}$ MC ($\beta_w = 0$, 150k photons) | $0.99\text{--}1.79$ (50k photons, sparse angles) | Peak **$1.88 \pm 0.02$** at $40^\circ$ (iso: $1.66 \pm 0.03$), strictly $< 2.06$ at all $\theta_f$ |
| $E_0=20\to >10\ \mathrm{keV}$ MC ($\beta_w = 0.2$, 150k photons) | $1.56\text{--}2.27$ (quoted as confirming $2.06\text{--}2.65$) | Peak **$2.28 \pm 0.04$** ($25^\circ$) and **$2.24 \pm 0.03$** ($30^\circ$; iso: $2.19 \pm 0.04$), explicitly **exceeding** static $2.06$ |
| $E_0=20\to >10\ \mathrm{keV}$ MC ($\beta_w = 0.3$) / $E_0=50, \beta_w=0.2$ | Not computed | **$2.85 \pm 0.06$** ($20^\circ$, iso $2.55 \pm 0.05$) / **$2.93 \pm 0.05$** ($25^\circ$, exceeding $2.65$) |
| $E_0=20\to >5\ \mathrm{keV}$ ($\beta_w=0$ Ana / $\beta_w=0.2$ MC) | Not computed | Static Ana **$2.97$** / $\beta_w=0.2$ MC **$3.56$** ($25^\circ$) |
| HLX/IMBH threshold | Stated as firm ceiling $3\text{--}5\times 10^{41}\ \mathrm{erg\,s^{-1}}$ (fixed $\dot{m}_0=100$, static wall, applied to ESO 243-49 HLX-1) | **Model-dependent estimate** across $\dot{m}_0=30\text{--}1000$, $M=10\text{--}1000\,M_\odot$, $\beta_w=0\text{--}0.3$, $f_{\rm hard}=0.3\text{--}1.0$ ($L_{>10\rm keV}$ for $10\text{--}30\,M_\odot$: $2.4\times 10^{40}\text{--}1.38\times 10^{41}\ \mathrm{erg\,s^{-1}}$ at $f_{\rm hard}=1$, $0.7\text{--}4.1\times 10^{40}$ at $f_{\rm hard}=0.3$; single-scatter $1.6\text{--}4.8\times 10^{41}$ at $\dot{m}_0=100$); explicit soft-spectrum caveat for HLX-1 |

---

## Request 3: Restate Exactly Which PULXs Are Excluded & Fix All Mis-Cited arXiv Identifiers

### Reviewer critique
- Clearly restate which pulsating ULXs the bounds actually exclude from strong beaming: with $a_{\rm src}^{\rm peak} = 4$, combined misalignment limits are $22.3$ against $a_{\rm KL} = 20$ for M82 X-2 and NGC 7793 P13 ($20\%$ case), $22.3\text{--}36.4$ against $15$ for M51 ULX-7, and $84.7$ against $15$ for NGC 1313 X-2.
- Fix the three wrong arXiv IDs flagged in the automatic correction note (`arXiv:1904.09301`, `arXiv:2008.02677`, `arXiv:2112.00339`) and verify every arXiv ID in `## Sources` against `http://export.arxiv.org/api/query`.

### Changes made
1. **Explicit 3-tier PULX exclusion taxonomy (all 6 confirmed extragalactic PULXs):**
   - Explicitly reported both the KL20/Mushtukov+21 reference $a_{\rm KL}$ (`100, 20, 20, 20, 15, 15`) and the exact tabulated values from King & Lasota (2020, `arXiv:2003.14019`, Table 1) and King, Lasota & Middleton (2023, `arXiv:2302.10605`, Table 2), alongside `refl`, `sin2`, `sin4`, `mc2` ($a_{\rm src}^{\rm peak}=2$), and `mc4` ($a_{\rm src}^{\rm peak}=4$) limits and explicit `Y/N` exclusion flags in `verify.py` Section 5B and `SOLUTION.md`.
   - **Tier 1 (Excluded across ALL model tiers, including `mc4` with $a_{\rm src}^{\rm peak} = 4$, vs. $a_{\rm KL}$):**
     - **NGC 5907 ULX-1** ($10\text{--}20\%$): `mc4` $= 22.28\text{--}43.32 \ll a_{\rm KL} = 100$ (also $< 111.1$ in KL20 and $< 100.0$ in KLM23).
     - **NGC 300 ULX-1** ($50\text{--}80\%$): `mc4` $= 5.83\text{--}9.28 < a_{\rm KL} = 20$ (for $72\text{--}80\%$, `mc4` $= 5.83\text{--}6.49$ even $< 7.7$ in KLM23).
     - **NGC 7793 P13 high-PF / hard-band states ($25\text{--}30\%$):** `mc4` $= 15.13\text{--}18.01 < a_{\rm KL} = 20$ (though NOT $< 8.3$ in KLM23).
     - **M82 X-2 peak hard-band state ($23\%$, $10\text{--}30\ \mathrm{keV}$):** `mc4` $= 19.50 < a_{\rm KL} = 20$ (and $< 33.3$ in KLM23, though $> 16.7$ in KL20).
   - **Tier 2 (Excluded by aligned `sin2`/`sin4` and misaligned `mc2`, NOT excluded by `mc4` vs. $a_{\rm KL} = 20$):**
     - **M82 X-2 ($20\%$ ref, $13\%$ broadband):** `sin4` $= 13.17$ ($19.31$), `mc2` $= 12.92$ ($19.13$) $< 20$, but **`mc4` $= 22.28$ ($33.66$) $> 20$** (NOT excluded under `mc4` vs. $a_{\rm KL}=20$; note `mc4` $= 22.28 < 33.3$ in KLM23 at $20\%$, $> 16.7$ in KL20).
     - **NGC 7793 P13 ($20\%$ broadband):** `sin4` $= 13.17$, `mc2` $= 12.92 < 20$, but **`mc4` $= 22.28 > 20$** (NOT excluded under `mc4`).
   - **Tier 3 (NOT excluded by `mc4`—and weakly/not excluded even by aligned models—against $a_{\rm KL} = 15$):**
     - **M51 ULX-7 ($12\text{--}20\%$):** **`mc4` $= 22.28\text{--}36.35 > 15$** (at $12\%$, `sin4` $= 20.75$ and `mc2` $= 20.58$ also exceed $15$; only `refl` $= 6.86$ and `sin2` $= 13.36$ are $< 15$).
     - **NGC 1313 X-2 ($5\%$):** **`mc4` $= 84.74 \gg 15$**, and `sin2` $= 28.14$, `sin4` $= 46.37$, `mc2` $= 46.32$ all exceed $15$ (only pure `refl` $= 12.16 < 15$).
   - **Validity range of Mushtukov et al. (2015) $B$-field scaling:** Restricted application of $B_{12} \gtrsim (L_{39}/0.35)^{4/3}$ strictly to systems whose lower bound satisfies Mushtukov et al.'s stated validity threshold $L_{\rm int} \ge 2\times 10^{39}\ \mathrm{erg\,s^{-1}}$ (i.e., NGC 5907 ULX-1: $L_{\rm int} \ge 2.31\text{--}4.49\times 10^{39}\ \mathrm{erg\,s^{-1}}$, $B \ge 1.24\text{--}3.00\times 10^{13}\ \mathrm{G}$ under `mc4`, rather than computing $B_{\min}$ for lower-$L_{\rm int}$ sources or only under `sin4`).

2. **All three mis-cited arXiv IDs fixed & 100% API verification of `## Sources`:**
| Paper | Previous (incorrect) arXiv ID & actual arXiv record | Revised (API-verified) arXiv ID & exact title |
|---|---|---|
| Chashkina et al. (2019) | `arXiv:1904.09301` (*Composite Higgs and Dark Matter Model in SU(6)/SO(6)*) | **`arXiv:1902.04609`** — *Super-Eddington accretion discs with advection and outflows around magnetized neutron stars* |
| Erkut et al. (2020) | `arXiv:2008.02677` (*Investigation of Quark Distributions in a Family of Pentaquarks...*), wrong title *Pulsating Ultraluminous X-Ray Sources: Magnetic Fields and Collimation* | **`arXiv:2007.08102`** — *On the Magnetic Fields, Beaming Fractions, and Fastness Parameters of Pulsating Ultra-Luminous X-Ray Sources* |
| King & Lasota (2021) | `arXiv:2112.00339` (*Orbital decay in M82 X-2*, which is Bachetti et al. 2022) | **`arXiv:2112.03779`** — *One for the Future: measuring the mass transfer rate in the ULX M82 X-2 by using orbital period changes will take millenia*; and **`arXiv:2112.00339`** is now properly assigned to **Bachetti et al. (2022)**, *Orbital decay in M82 X-2* |

- Additionally, all 35 arXiv papers cited in `## Sources` (including added direct arXiv IDs for King 2009 `0811.1473`, Farrell et al. 2009 `1001.0567`, Bachetti et al. 2014 `1410.3590`, Mushtukov et al. 2017 `1612.00964`, Carpano et al. 2018 `1802.10341`, King & Lasota 2019 `1903.03624`, Sathyaprakash et al. 2019 `1906.00640`, King & Lasota 2020 `2003.14019`, Kitaki et al. 2021 `2101.11028`, and Bachetti et al. 2022 `2112.00339`) were downloaded, opened, and verified against `http://export.arxiv.org/api/query?id_list=...` with **35/35 exact title and author matches (0 mismatches)**. Unopened secondary references from the previous submission were removed so every cited paper was directly opened and verified.

---

## Verification Script Changes (`verify.py`)
- Runtime increased from `16.55 s` to `127.42 s` (still well under the 5-minute limit, stdlib + `numpy` + `scipy` only, no network, fixed deterministic seeds, exit code `0`, all assertions pass).
- Added:
  - Exact continuum Fredholm solver for truncated bicones ($\theta_f = 0^\circ\text{--}30^\circ$, $H/R_{\rm in} = 10, 30, 100$, grid convergence test $N=200\to 400$, and finite-albedo collapse table $\omega = 1.00, 0.99, 0.98, 0.95, 0.90$).
  - High-resolution 200k-photon 3D truncated-bicone MC bin-convergence test (`200`, `2000`, `5000` bins) reproducing the bin-averaging artifact at $\theta_f = 1^\circ$ (`14.67 -> 29.41 -> 30.32 -> 31.37`).
  - Converged 150k-photon 3D Thomson/Rayleigh + Compton recoil MC across $\theta_f = 15^\circ\text{--}45^\circ$, $\beta_w = 0, 0.2, 0.3$, horizontal vs. isotropic injection, $E_0 = 20, 50\ \mathrm{keV}$, and $E > 5, 10\ \mathrm{keV}$, asserting both static-wall compliance ($1.88 < 2.06$) and outflow exceedance ($2.28 > 2.06$, $2.85 > 2.65$, $2.93 > 2.65$).
  - Complete 6-PULX exclusion table with `sin2`/`sin4`/`mc2`/`mc4` bounds, KL20/KLM23 comparison columns, explicit `Y/N` exclusion flags, and Mushtukov+2015 $L_{\rm int} \ge 2\times 10^{39}\ \mathrm{erg\,s^{-1}}$ validity enforcement.
  - Full model-dependent HLX sensitivity grid over $M \in [1.4, 1000]\,M_\odot$, $\dot{m}_0 \in \{30, 100, 300, 1000\}$, $\beta_w \in \{0, 0.2, 0.3\}$, and $f_{\rm hard} \in \{0.3, 1.0\}$.
