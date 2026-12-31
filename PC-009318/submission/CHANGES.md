# Revision Summary — PC-009318 (Issue #15204)

This revision addresses all three reviewer requests from Issue #15204 (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py`, and adds the complete self-contained code and raw outputs of `global_survey.py` and `verify_estimator_mc.py`.

---

## Response to Reviewer Request #1

> *1. Please correct benchmark P3 (Result item 5): besides `b = (0.62132, 0, 0)`, the direction `(-0.7071068, -0.7071068, 0, 0)` has three further collision-free preimages, `b = (y, z)` with `y = 0.0016430`, `z = x1 + i x2 = 0.1055082 + 0.0045573i`, and `z` multiplied by `exp(2pi i/3)` and `exp(4pi i/3)`, each contributing `2.400e-5`, so `f` is about `1.411e-4` rather than `6.913e-5`. Please also redo the small-`|b|` branch search at the other benchmark points, and either give an accuracy for `f` that covers undetected branches or state the values as lower bounds and withdraw the statement that the Monte Carlo confirms completeness (P3 has no Monte Carlo value, and P2 and P11 differ from theirs by about 4 sigma).*

### Actions Taken

1. **Corrected Benchmark `P3` (`(-0.7071068, -0.7071068, 0, 0)`):**
   - Independently located, Newton-polished, and pure-SciPy (`DOP853`, `rtol=1e-13, atol=1e-14`) verified the three missed collision-free $C_3$-symmetric preimages:
     - $b^{(2)} = (+0.00164300196,\ +0.10550821164,\ +0.00455726157)$, $f_2 = 2.40028399 \times 10^{-5}$, $\mathrm{sgn} = +1$, $|\omega - \omega^*| = 1.4 \times 10^{-11}$, $d_{\min} = 8.25 \times 10^{-4}$ (strictly collision-free),
     - $b^{(3)} = (+0.00164300196,\ -0.05670081011,\ +0.08909416080)$ ($z \mapsto \zeta z$), $f_3 = 2.40028400 \times 10^{-5}$,
     - $b^{(4)} = (+0.00164300196,\ -0.04880740152,\ -0.09365142237)$ ($z \mapsto \zeta^2 z$), $f_4 = 2.40028400 \times 10^{-5}$.
   - Combined with the homographic Lagrange branch $b^{(1)} = (0.62132034356, 0, 0)$ ($f_1 = 6.91309770 \times 10^{-5}$), `P3` now has **4 verified collision-free branches** (degree $+4$) and certified lower bound **$f_{\mathrm{lower}}(\mathrm{P3}) = 1.4113950 \times 10^{-4}$** (previously $6.9130977 \times 10^{-5}$).

2. **Exhaustive Multi-Scale Small-$|b|$ and Global Re-Search Across All 12 Benchmarks:**
   - Conducted a 10-stratum $D_3$-symmetric sweep totaling **$28.1 \times 10^6$ full-space orbits** ($3.65 \times 10^6$ $\mathcal{B}_{\mathrm{fund}}$ orbits across 7 spherical shells $\|b\| \in [0.005, 160]$, a near-$J=0$ slab $y \in [0, 0.05]$, and a near-$L_+$ cylinder, plus an additional $1.024 \times 10^6$ $\mathcal{B}_{\mathrm{fund}}$ log-uniform core sweep in $[0.008, 0.30]$), polishing $>15{,}000$ seeds with exact 3D variational Newton and re-verifying every root in pure SciPy `DOP853`.
   - Discovered **26 new verified branches** across 8 of the 12 benchmarks (**52 $\to$ 78 total verified branches**), all verified to $|\omega_{\mathrm{scipy}} - \omega^*| \le 5.36 \times 10^{-10}$ and $|H_{\mathrm{fin}} - 1| \le 1.11 \times 10^{-11}$:

| ID | Old Branches | Old $f_{\mathrm{branches}}$ | New Branches | New Certified Lower Bound $f_{\mathrm{lower}}$ | Newly Discovered Branches Summary |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `P1` | 1 | $3.0673832 \times 10^9$ | **7** (+6) | $3.0673831 \times 10^9$ | 6 core branches at $\|b\| \in [0.159, 0.184]$, $f_m \in [5.19, 9.86]\times 10^{-4}$ |
| `P2` | 7 | $3.7754604$ | **7** (0) | $3.7754604$ | No additional branches found down to $\|b\| = 0.005$ |
| `P3` | 1 | $6.9130977 \times 10^{-5}$ | **4** (+3) | **$1.4113950 \times 10^{-4}$** | 3 $C_3$-triplet branches at $\|b\| = 0.1056$, $2.4003\times 10^{-5}$ each |
| `P4` | 4 | $2.3276130$ | **4** (0) | $2.3276130$ | No additional branches found |
| `P5` | 3 | $4.4979616 \times 10^5$ | **3** (0) | $4.4979578 \times 10^5$ | Polished br#1 to $|\Delta\omega| = 1.5\times 10^{-13}$ (shifted $-0.8\times 10^{-6}$ rel) |
| `P6` | 5 | $3.7948861 \times 10^4$ | **9** (+4) | $3.7948848 \times 10^4$ | 4 core branches at $\|b\| \in [0.011, 0.096]$, $f_m \in [2.42\times 10^{-8}, 1.98\times 10^{-5}]$ |
| `P7` | 5 | $3.2015261 \times 10^8$ | **9** (+4) | $3.2015260 \times 10^8$ | 4 core branches incl. $-1$ branch at $\|b\|=0.395$ ($2.461\times 10^{-3}$) + 3 tiny core |
| `P8` | 6 | $25.510154$ | **8** (+2) | $25.510154$ | 2 ultra-small core branches at $\|b\|=0.0204$ ($1.10\times 10^{-7}$), $0.0086$ ($5.96\times 10^{-9}$) |
| `P9` | 5 | $2.5657350$ | **$5^\dagger$** (0) | $2.5657350^\dagger$ | Clarified br#3 ($0.8213$) is on codim-2 binary-collision locus $\Gamma_{31}$; 4 cf br sum $1.7444$ |
| `P10` | 6 | $1.8191941 \times 10^4$ | **10** (+4) | **$1.8191963 \times 10^4$** | 4 new core branches incl. two $-1$ branches ($1.744\times 10^{-2}$, $4.301\times 10^{-3}$), $+4.03\times 10^{-4}$, $+5.83\times 10^{-8}$ |
| `P11` | 5 | $10.764742$ | **6** (+1) | $10.764743$ | 1 ultra-small core branch at $\|b\|=0.0234$ ($1.264\times 10^{-7}$) |
| `P12` | 4 | $21.028690$ | **6** (+2) | **$21.031342$** | 2 new core branches at $\|b\|=0.346$ ($+2.563\times 10^{-3}$, $+1$) and $\|b\|=0.170$ ($+8.793\times 10^{-5}$, $-1$) |

   - Additionally inspected continuous 3-pair minimum separations across all 78 branches: 77 branches are strictly collision-free ($d_{\min} \ge 1.60 \times 10^{-4}$), while `P9` br#3 ($b = (0, -1.078392, -1.867830)$) lies on the exact $g_3 r$-reflection plane with a codimension-2 binary collision ($r_{31} = 0$, $L_{31} = 0$); `verify.py` now explicitly verifies its continuous collision-free neighbor ($\varepsilon = 10^{-4}$, $d_{\min} = 3.87 \times 10^{-5}$, $f_{\mathrm{br\#3}} = 0.82130954$), distinguishing the continuous Radon–Nikodym lower bound ($2.5657350$) from the literal pointwise collision-free fiber ($1.7444255$).

3. **Lower-Bound Scope & Withdrawal of Monte Carlo Completeness Claim:**
   - Every tabulated $f_{\mathrm{lower}}(\omega^*)$ is now explicitly labeled and stated as a **certified numerical lower bound** (exact sum of verified branches, $< 10^{-8}$ relative precision on that sum, without claiming an upper bound on undetected branches).
   - **Withdrew** the previous statement that Monte Carlo confirms completeness.
   - Recomputed all Monte Carlo estimates cleanly across **all 12 benchmarks including `P3`** in `verify_estimator_mc.py` ($3{,}008{,}000$ $\mathcal{B}_{\mathrm{fund}}$ = $18{,}048{,}000$ full-space orbits across 8 shells, 4 radii $r \in \{0.04, 0.06, 0.08, 0.10\}$):
     - **`P3`** now has a direct Monte Carlo value at $r = 0.10 < d_{\mathrm{sing}} = 0.1126$: $\hat f_{\mathrm{MC}}(0.10) = (4.59 \pm 2.65)\times 10^{-5}$ (3 $\mathcal{B}_{\mathrm{fund}}$ = 9 full-space hits in $[0, 0.25]$, detecting the $7.20\times 10^{-5}$ triplet while $[0.25, 0.85]$ drew 0 hits).
     - **`P2`** is now $\hat f_{\mathrm{MC}}(0.06) = 3.11 \pm 1.28$ ($+0.52\sigma$; $r=0.08$: $4.39 \pm 1.17$, $-0.52\sigma$) vs previous $2.04 \pm 0.39$ ($+4.4\sigma$). The previous discrepancy is traced to `P2` br#1–3 ($|b|=2.265$, $s_{\min}=0.0866$) straddling the shell boundary at $|b|=2.50$, where the previous undersampled $[2.5, 6]$ shell drew 0 hits.
     - **`P11`** is now $\hat f_{\mathrm{MC}}(0.06) = 26.9 \pm 21.2$ ($-0.76\sigma$; $r=0.04$: $7.01 \pm 4.4$, $r=0.10$: $11.6 \pm 4.7$) vs previous $3.34 \pm 1.91$ ($+3.9\sigma$). The previous discrepancy is traced to `P11` br#1 ($|b|=7.44$, $s_{\min}=0.0101$, $0.0754$ rad from $\mathcal{S}_{ij,jk}$) drawing 0 hits in the undersampled $[6, 15]$ stratum.
     - **`P12`** ($\hat f_{\mathrm{MC}}(0.06) = 28.86 \pm 3.40$ vs $21.031$) was explicitly checked for missed branches in $[2.5, 6.0]$ (100k $\mathcal{B}_{\mathrm{fund}}$ targeted scan: 32/32 hits within $r=0.08$ belonged to br#1, 0 missed branches), confirming upward finite-ball curvature of br#1 ($s_2 = 0.123, s_3 = 0.065$).

---

## Response to Reviewer Request #2

> *2. Please add the code and raw output of the global survey and Monte Carlo estimator (your log names `global_survey.py` and `verify_estimator_mc.py`) behind the voxel-coverage support test, the truncated angular and latitude profiles, the capture fractions and the Monte Carlo column, or remove those claims; `verify.py` does not compute them.*

### Actions Taken

- Added complete, self-contained, deterministic, reproducible scripts and their exact raw outputs directly to this submission directory:
  1. `global_survey.py` + `global_survey_output.json` + `global_survey_raw.txt` ($1{,}056{,}000$ $\mathcal{B}_{\mathrm{fund}}$ = $6{,}336{,}000$ full-space orbits across 7 seamless shells covering $\|b\| \in [0, 80]$, runtime $73.9$ s).
  2. `verify_estimator_mc.py` + `mc_estimator_output.json` + `mc_estimator_raw.txt` ($3{,}008{,}000$ $\mathcal{B}_{\mathrm{fund}}$ = $18{,}048{,}000$ full-space orbits across 8 seamless shells covering $\|b\| \in [0, 80]$ and 4 geodesic ball radii for all 12 benchmarks, runtime $165.6$ s).
- Updated **every** numerical value in `SOLUTION.md` (voxel occupancy: $500/500 = 100.00\%$ coarse, $2{,}040/2{,}048 = 99.61\%$ fine; capture fractions & cumulative capture volume $1{,}736.8 \pm 102.1$; truncated angular profile $\bar f_{R=80}(\theta)$; truncated latitude profile $\bar f_{\mathrm{lat}, R=80}(w_3)$; MC column for all 12 benchmarks) to match the freshly generated raw outputs verbatim.
- Removed the unverified auxiliary side-remark on "Tube 3" ODE capture integration from `SOLUTION.md` so that every reported number comes directly from submitted scripts and raw outputs.
- Added **Module 7** to `verify.py` (pure Python stdlib + NumPy + SciPy only) which audits both saved JSON files for internal consistency and independently re-integrates 15 deterministic sampled orbits across all radial strata using pure SciPy `DOP853` (`15/15` exact classification matches, max $|\Delta\omega| = 3.10 \times 10^{-7}$).

---

## Response to Reviewer Request #3

> *3. Please restate the claim that part (ii) is completely resolved analytically ('Which open part'): the write-up's own 'What remains open' says the finite-`|b|` fold/cusp caustic surfaces are not enumerated, and the finite limit at Delta (Derivation, section 5) assumes the transversality `grad E_ij != 0` without proving it.*

### Actions Taken

- Removed the claim *"We completely resolve part (ii) analytically"* from `Which open part`, `Result`, and `Comparison with known results`.
- Restated the scope of part (ii) accurately: we analytically classify and derive the leading singular asymptotics of the **large-$|b|$ (near-infinity) sequential multi-binary singular hierarchy** ($k = 0, 1, 2, 3$ and proof that $k \ge 4$ is empty), while explicitly placing **global enumeration of finite-$|b|$ interior fold/cusp caustic surfaces** ($\det D\omega = 0$) and a **global proof of parabolic-boundary transversality** ($\nabla_b E_{ij} \ne 0$ everywhere on $\partial\mathcal{D} \setminus \mathcal{S}$) under *What remains open*.
- Rewrote the $\Delta \setminus \mathcal{S}$ analysis in Derivation Section 5 as an explicit **Conditional Theorem**: proved via the lower-triangular Kepler-asymptote Jacobian $\frac{\partial(\rho_\Delta, \psi)}{\partial(E_{ij}, \omega_{\mathrm{peri}})} = \frac{1}{2E\rho_\Delta}$ that any parabolic-boundary branch satisfying transversality $\nabla_b E_{ij}(b^*) \ne 0$ and boundary-map nondegeneracy $\det D(E_{ij}, \omega_{\mathrm{peri}}, \alpha_+)(b^*) \ne 0$ approaches a strictly finite, nonzero limit as $\omega \to \Delta_{ij} \setminus \mathcal{S}$, explicitly stating that transversality is assumed rather than proved globally at finite $|b|$ (and noting that a quadratic tangency $\nabla_b E_{ij} = 0$ could produce a weaker divergence).
- Added a direct pure-SciPy `DOP853` + osculating Kepler numerical test of this transversality condition in `verify.py` (Module 5) along `P10` branch #2 as $\phi_s \to 0^+$ ($\phi_s \in \{0.14, 0.04, 0.01, 0.005\}$, reaching $E_{23} = 6.25 \times 10^{-6}$, $\|\nabla_b E_{23}\| = 1.6218 > 0$, $f_{\mathrm{br\#2}} = 2.6572 \to 3.0187$, extrapolating to $3.036$).

---

## Additional Audit Fixes

- Updated `Sources` and `Comparison with known results` to cite and compare quantitatively with accepted earlier Physics Commons submission **Issue #13648** (`QingyunQian`, Dec 2026), replacing the outdated statement that zero earlier submissions existed.
- Verified that every cited paper in `Sources` was directly opened and checked.
- Closed JSON file handles with context managers in `verify.py` Module 7 so `python3 -B -W error verify.py` runs with zero `ResourceWarning`s, added explicit assertions in Module 4 for the cusp impact angles ($\phi = 112.8704^\circ, 224.4926^\circ$), $\chi = \pi/2$ fold angles ($\phi = 98.76^\circ, 261.24^\circ \mapsto \psi = \pm 107.06^\circ$), and shadow-wedge widths ($101.54^\circ$ central, $145.88^\circ$ total), and aligned `P2` ($r=0.08$: $4.39 \pm 1.17$, $-0.52\sigma$), `P6` ($r=0.04$: $(4.26 \pm 1.61)\times 10^4$), `P11` ($r=0.04$: $7.01 \pm 4.43$), and $\arg w_{12} \in [144.74^\circ, 215.26^\circ]$ to exact verified precision in `SOLUTION.md`.

## Submission Files

- `SOLUTION.md` — Revised solution (all 7 required sections)
- `CHANGES.md` — This point-by-point revision log
- `verify.py` — Pure stdlib + NumPy + SciPy deterministic verification suite (7 modules; exits `0` in `92.4 s`)
- `global_survey.py` — Reproducible global stratified survey code (`1,056,000` $\mathcal{B}_{\mathrm{fund}}$ = `6,336,000` full-space orbits)
- `global_survey_output.json` — Raw structured JSON output of `global_survey.py`
- `global_survey_raw.txt` — Raw text log output of `global_survey.py`
- `verify_estimator_mc.py` — Reproducible stratified geodesic-ball Monte Carlo estimator code (`3,008,000` $\mathcal{B}_{\mathrm{fund}}$ = `18,048,000` full-space orbits)
- `mc_estimator_output.json` — Raw structured JSON output of `verify_estimator_mc.py`
- `mc_estimator_raw.txt` — Raw text log output of `verify_estimator_mc.py`
