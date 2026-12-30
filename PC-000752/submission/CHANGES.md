# Revision Round 2 Summary for PC-000752 (GitHub Issue #11586)

This document lists each revision-round-2 reviewer request on GitHub issue `#11586` verbatim, details all changes across `SOLUTION.md`, `README.md`, `verify.py`, and the public GitHub issue fields, and provides complete, non-truncated drop-in replacements for every public issue field.

---

## Reviewer Request 1

> **1. Please revise the issue title: Stephan (2016) reaches the quality factor needed for a 5 s lifetime only for a collisionless shell, says that neutral collisions would invalidate that solution, and argues that ionisation and a static field prevent them, so setting 5 s against 3.4e-10 s in air does not test that argument; please state instead the conditions under which your own results rule out storage for seconds, including where they rest on modelled estimates such as the evacuated-shell ionisation power.**

### How Addressed
1. **Revised Issue Title and matching H1 heading in `SOLUTION.md` and `README.md`:**
   - Removed the misleading `"lifetime falls from 5 s to 3.4e-10 s in air"` juxtaposition.
   - Replaced with an accurate statement of the exact conditions under which our results rule out multi-second microwave storage, explicitly distinguishing assumption-minimal bounds from modelled estimates:
     - **Issue Title (248 chars):**
       `[PC-752] Solution: Ball lightning: microwave storage for seconds ruled out for 1 atm quasi-neutral (<14-68 keV, Drude) and non-relativistic 1 GHz ion-free (18-46 MV, Gauss) shells, and under modelled evacuated-shell ionization power and heat fluxes`
     - **`SOLUTION.md` / `README.md` H1 heading:**
       `# PC-752: Ball lightning: microwave storage for seconds ruled out for 1 atm quasi-neutral (<14-68 keV, Drude) and non-relativistic 1 GHz ion-free (18-46 MV, Gauss) shells, and under modelled evacuated-shell ionization power and heat fluxes`
2. **Accurate Stephan (2016) framing across `SOLUTION.md`, `README.md`, and `verify.py`:**
   - Re-read Stephan (2016, `arXiv:1608.00450`, pp. 10–12) directly and explicitly stated in `## Result`, `## Derivation` (§1.1, §1.4), and `## Comparison with known results` that Stephan derives $Q \sim 10^{10}$ ($\tau = 5\text{ s}$) **only** for a collisionless shell ($\nu_{en}=0$), explicitly notes on p. 12 that large atmospheric $\nu_{en}$ *"would invalidate the boundary-value solution above,"* and invokes outer-boundary ionization plus a radially outward static field ($\sim 10^7\text{ V/m}$) to exclude neutrals and positive ions.
   - Explicitly stated that plugging $1\text{ atm}$ air $\nu_{en} = 10^{12}\text{ s}^{-1}$ into Stephan's slab model ($3.40\times 10^{-10}\text{ s}$) only quantifies the unshielded neutral-air breakdown Stephan already acknowledged, and does **not** test his exclusion argument.
   - Separated cleanly what *does* test Stephan's exclusion argument:
     1. **Assumption-minimal bounds (zero heat-flux model):**
        - *Omitted $e$–$i$ Coulomb dissipation in quasi-neutral shells ($\nu_{en}=0$):* Even at Stephan's evacuated density ($3.5\times 10^{11}\text{ cm}^{-3}, n_i=n_e, \nu_{en}=0$), omitted $e$–$i$ collisions limit $\tau_{\text{EM}} = 2.19\ \mu\text{s}$ ($1\text{ eV}$, $\ln\Lambda=10$; $2.25\ \mu\text{s}$ self-consistent) to $0.831\text{ s}$ ($10\text{ keV}$). For any pressure-balanced $1\text{ atm}$ quasi-neutral shell ($\alpha=1$ maximizes $Q$), local Drude–Spitzer decay limits $\tau_{\text{EM}} \le 0.494\ \mu\text{s}$ ($1\text{ GHz}, T_e\le 10\text{ eV}$; $\le 9.21\ \mu\text{s}$ at $a=1.0\text{ m}$), requiring $T_e \ge 40.4\text{–}124.8\text{ keV}$ at $1\text{ GHz}$ ($13.9\text{–}67.5\text{ keV}$ for $Z=1$ across $a=0.05\text{–}1.0\text{ m}$; $43.0\text{–}211.0\text{ keV}$ for $Z=7.2$)—incompatible with optical spectra ($T_{\text{OI}}\le 0.98\text{ eV}$) and absence of hard X-rays.
        - *Exact spherical Gauss-law space-charge identity (testing ion exclusion):* Excluding ions to $f=(n_e-n_i)/n_e$ obeys $\Delta\Phi_{\text{sc,sph}} = f\frac{m_e c^2}{2e}(\omega_p d/c)^2(1+\frac{2d}{3r_i})$, forcing $17.90\text{–}46.09\text{ MV}$ ($1.09\text{–}4.13\text{ GV/m}$, $52\text{–}747\text{ atm}$) for $f=1$ at $1\text{ GHz}$ ($7.80\text{–}96.32\text{ MV}$ across $a=0.05\text{–}1.0\text{ m}$); keeping $\Delta\Phi_{\text{sc,sph}} < 0.511\text{ MV}$ forces $f < 0.029$ ($n_i > 0.971n_e$) at $1\text{ GHz}$ ($f < 0.066$ at $1.0\text{ m}$), restoring $e$–$i$ collisional losses.
        - *Relativistic quiver in $1\text{ atm}$ air (Wu 2016):* Bethe–Bloch MIP stopping drains $800\text{ J}$ in $\le 0.85\ \mu\text{s}$.
     2. **Proven diffusive bound under stated assumptions ($\lambda_{ei}\le a$):** Unmagnetized radial Fourier–Spitzer conduction into initially cooler air yields $\tau^*_{\text{Kirch}} = 6.81\text{–}66.1\ \mu\text{s}$ (verified by 1D spherical finite-volume PDE).
     3. **Explicitly labelled modelled estimates:** Kinetic heat-flux closures across $\lambda_{ei} > a$ ($9.75\text{–}43.7\ \mu\text{s}$ flux-limited Spitzer/FS; $0.114\text{–}1.03\text{ ms}$ ion-acoustic ambipolar) and free-molecular evacuated-shell ionization power ($0.243\text{–}1.97\text{ GW}$ across $r_o = 15\text{ cm}$, draining $800\text{ J}\text{–}80\text{ kJ}$ in $0.41\ \mu\text{s}\text{–}0.33\text{ ms}$).
   - Updated `verify.py` print labels and added explicit assertions for the evacuated quasi-neutral $e$–$i$ check ($1\text{ eV}\text{–}10\text{ keV}$) and the $a=0.05\text{–}1.0\text{ m}$ spherical space-charge identity ($7.80\text{–}96.32\text{ MV}$).

### Old vs. New Comparison (Request 1)
| Item | Old Live Issue #11586 / Round 1 | Revised Round 2 (`SOLUTION.md`, `README.md`, Issue Fields) |
|---|---|---|
| Issue Title | `[PC-752] Solution: Ball lightning: self-confined microwave plasma bubbles cannot last seconds; lifetime falls from 5 s to 3.4e-10 s in air` | `[PC-752] Solution: Ball lightning: microwave storage for seconds ruled out for 1 atm quasi-neutral (<14-68 keV, Drude) and non-relativistic 1 GHz ion-free (18-46 MV, Gauss) shells, and under modelled evacuated-shell ionization power and heat fluxes` |
| Framing of Stephan (2016) & $3.40\times 10^{-10}\text{ s}$ | Set $5\text{ s}$ against $3.4\times 10^{-10}\text{ s}$ in air without stating Stephan p. 12's neutral-collision caveat and ionization/static-field argument | Explicitly notes Stephan p. 12 already acknowledged neutral collisions invalidate $\nu_{en}=0$ and instead invoked ionization + static radial field; states exact Drude/Gauss/MIP bounds and explicitly labelled modelled heat-flux and evacuated-shell ionization-power estimates |

---

## Reviewer Request 2

> **2. Please bring the rest of the issue text into line with your revised SOLUTION.md, because the open-part, comparison (shown under "Earlier submissions this builds on") and claim fields still carry the earlier version: the unconditional exclusions (all cavity regimes, single-zone LTE, 1f/2f symmetry), the lifetime of at most 1 ms from modelled heat fluxes, the withdrawn two-zone fit of plus or minus 40 K, the grouping of Yuan et al. (2025), who propose a field-driven discharge, with passive line induction, and "negative result" where the write-up says "partial result".**

### How Addressed
1. **Synchronized EVERY public text surface (`SOLUTION.md`, `README.md`, `verify.py`, and all GitHub issue fields below):**
   - Audited `github_issue_11586.md` and the linked repository's `PC-000752/README.md` (which had remained on Round-0 text) and eliminated every single stale claim:
     - Removed all unconditional exclusions (*"all cavity regimes"*, *"single-zone LTE"*, *"1f/2f symmetry"*, *"every physical escape hatch"*); replaced with regime-conditioned bounds, explicitly baseline-conditioned single-zone LTE exclusion ($B_{\max} \le 100$), and alignment-dependent vector $1f/2f$ gating ($A_{1f}/A_{2f} = (4 E_{\text{DC}}/E_{\text{AC}})|\cos\theta|$, vanishing for strictly orthogonal fields).
     - Removed the unqualified *"$\le 1\text{ ms}$"* lifetime claim; clearly labelled $9.75\text{–}43.7\ \mu\text{s}$ (Spitzer/FS) and $0.114\text{–}1.03\text{ ms}$ (ion-acoustic ambipolar) as **modelled kinetic heat-flux estimates**, separate from assumption-minimal Drude/Gauss/MIP bounds and the proven collisional Kirchhoff bound ($\lambda_{ei} \le a$).
     - Removed all claims of the withdrawn $\pm 40\text{ K}$ two-zone mantle calibration and $0.3\text{–}1.5\text{ g}$ mantle mass; explicitly stated that mantle $\Delta T$ and mass are underdetermined without trough-frame spectra.
     - Corrected the attribution of **Yuan et al. (2025)**: explicitly credited An et al. (2022) and Yuan et al. (2025) for proposing the pulsing core + steady bright periphery, and explicitly credited Yuan et al. (2025) for proposing a **thunderstorm-field-driven small-gap intermittent discharge** (restricting the passive $50\text{ Hz}$ line-coupling critique strictly to **Cen et al. 2014** and **Wu 2016**), while also crediting **Finkelstein & Rubinstein (1964)** for the virial/boundary-Ohmic unpowered-plasmoid impossibility result and DC thunderstorm-field glow discharge.
     - Changed `Claim` from `negative result` to **`partial result`** consistently across `SOLUTION.md`, `README.md`, and the GitHub issue drop-in text.
     - Replaced stale `README.md` with a 100% synchronized copy of revised `SOLUTION.md`.
     - Updated `verify.py` banners/docstrings from `THEOREM 1–3` to `RESULT 1–3` (and verified `python3 -W error verify.py` completes in `1.37 s` with exit code `0` and zero warnings).
2. **Prevented field truncation on GitHub issue sync:**
   - Noticed that the prior live GitHub issue `#11586` had been truncated mid-sentence at 1500 chars (`Which open part`), 2500 chars (`Earlier submissions this builds on`), 3500 chars (`Result`), and 3000 chars (`Sources used`).
   - Crafted all four corresponding sections in `SOLUTION.md`, `README.md`, and the `Updated Public Text` section below to be **100% complete, non-truncated, and strictly within those character and UTF-8 byte limits** (`Which open part`: 1480 chars; `Comparison / Earlier submissions`: 2258 chars; `Result`: 3431 chars; `Sources`: 2771 chars) so zero text is ever cut off.

### Old vs. New Comparison (Request 2)
| Public Field / File | Stale Text on Live Issue #11586 / Repo `README.md` | Revised Round 2 Replacement |
|---|---|---|
| `Which open part` | Unconditional elimination across *"all ... plasma-shell regimes"*, *"single-zone LTE"*, *"by 1f/2f harmonic symmetry"*; truncated mid-sentence at 1500 chars | Regime-conditioned microwave constraints (separating exact bounds & modelled estimates), baseline-conditioned single-zone LTE ($B_{\max}\le 100$), alignment-dependent $1f/2f$, and surviving window (1480 chars, complete) |
| `Earlier submissions this builds on` | Claimed *"closes every physical escape hatch"*, *"$\le 1\text{ ms}$"*, withdrawn *"$\pm 40\text{ K}$"* fit, grouped **Yuan et al. (2025)** with passive $50\text{ Hz}$ induction, omitted Finkelstein & Rubinstein (1964), truncated at 2500 chars | Credits Finkelstein & Rubinstein (1964), accurately frames Stephan (2016), explicitly credits **Yuan et al. (2025)** for core–periphery + **thunderstorm-field-driven intermittent discharge** (separating Cen et al. 2014 & Wu 2016 passive line coupling), removes $\pm 40\text{ K}$ and unconditional $\le 1\text{ ms}$ (2258 chars, complete) |
| `Result` | Truncated mid-sentence at 3500 chars (cutting off Results 2 & 3 completely) | Complete, non-truncated summary of Results 1–3 separating exact bounds from modelled estimates (3431 chars, complete) |
| `Claim` | `negative result` | `partial result` |
| `Sources used` | Stale Round-0 list (omitted Finkelstein 1964, Abrahamson 2000, Lowke 1996/2012, NIST); truncated mid-title at Perry | Complete, verified 15-item list matching `SOLUTION.md` (2771 chars, complete) |
| `README.md` | Stale Round-0 write-up (*"Theorem 1 ... No-Go"*, *"$\pm 40\text{ K}$"*) | 100% synchronized copy of revised Round-2 `SOLUTION.md` |

---

## Updated Public Text (GitHub Issue Fields & README.md)

The following blocks are complete, non-truncated drop-in replacements for GitHub issue `#11586` (and match `SOLUTION.md` and `README.md` verbatim).

### Issue Title

```text
[PC-752] Solution: Ball lightning: microwave storage for seconds ruled out for 1 atm quasi-neutral (<14-68 keV, Drude) and non-relativistic 1 GHz ion-free (18-46 MV, Gauss) shells, and under modelled evacuated-shell ionization power and heat fluxes
```

### Which open part does this address?

PC-000752 asks which atmospheric-electrical mechanism(s) form, confine, and power natural ball lightning against multi-second lifetimes, stability, and Qinghai 2012 spectroscopy (Cen et al. 2014; Yuan et al. 2025).

**Established here:**
- **Regime-conditioned microwave-cavity constraints** (Wu 2016; Stephan 2016): exact 1 atm Drude floors ($T_e^{\min}=13.9$–211 keV), spherical space-charge potentials (17.9–46.1 MV, 1 GHz), MIP stopping ($\le 0.85\ \mu$s), proven Kirchhoff conduction ($\lambda_{ei}\le a$), and modelled kinetic heat-flux and evacuated-shell ionization-power estimates (0.243–1.97 GW).
- **Qinghai 2012 spectroscopy:** effective radii ($R_{\rm eff}=0.11$–4.89 cm, $R_{\rm core}=1.69$–4.34 cm), NIST-JANAF flame limit ($T_{\rm ad}\le 3140$ K, $4.16\times 10^5\times$ O I deficit), baseline-conditioned single-zone LTE exclusion ($B_{\max}\le 100$), and mantle-fit underdetermination without trough spectra.
- **50 Hz line coupling:** passive EM power transfer (Cen et al. 2014; Wu 2016) excluded by 3–15+ orders; vector $1f/2f$ alignment sensitivity and $N=9$ phase-coherence test.
- **Surviving window:** pure oxidation for $T\le 3140$ K events; thunderstorm-field discharges (Finkelstein & Rubinstein 1964; Lowke 1996/2012; Yuan et al. 2025) + soil aerosol for O I/N I events.

**Still open:** Missing trough spectra, local $E/B$ data, and 3D geometry leave mantle energetics, independent vs. phase-locked pulsing, and indoor/aircraft cases open (Keul 2021).

### Earlier submissions this builds on

None (revises our own issue `#11586`, the only PC-752 submission). **Comparison with known results:**

- **Versus Finkelstein & Rubinstein (1964, *Phys. Rev.* 135, A390):** Established via the virial theorem ($W < 3p_{\text{amb}} V$) and boundary Ohmic dissipation that unpowered plasmoids cannot last seconds, and proposed a DC thunderstorm-field glow discharge. Result 1 extends that critique to relativistic-microwave cavities (Wu 2016; Stephan 2016).
- **Versus Stephan (2016), Wu (2016), and Perry (2026):** Stephan (2016, pp. 10–12) derived $Q\sim 10^{10}$ ($\tau=5$ s) only for a collisionless shell ($\nu_{en}=0$), noted that neutral collisions invalidate it, and invoked outer-boundary ionization plus a radial static field ($\sim 10^7$ V/m) to exclude neutrals and ions. Result 1 tests that argument via omitted $e$–$i$ Drude dissipation ($T_e^{\min}=13.9$–211 keV at 1 atm), exact spherical space-charge potentials (17.9–46.1 MV at 1 GHz), relativistic MIP stopping ($\le 0.85\ \mu$s in air, Wu 2016), proven Kirchhoff conduction ($\lambda_{ei}\le a$), and explicitly labelled modelled kinetic heat-flux (10–44 $\mu$s FS; 0.11–1.0 ms ambipolar) and evacuated-shell ionization-power (0.243–1.97 GW) estimates—complementing Perry (2026)'s spheromak bounds ($\tau_B\sim 10^{-8}$–$10^{-6}$ s, $B_{\text{rms}}\lesssim 3.5$ mT).
- **Versus Abrahamson & Dinniss (2000), Cen et al. (2014), Wang et al. (2018), An et al. (2022), and Yuan et al. (2025):** An et al. (2022) and **Yuan et al. (2025)** already proposed a pulsing higher-energy core inside a steady bright periphery, and **Yuan et al. (2025)** proposed a **thunderstorm-field-driven small-gap intermittent discharge** (not passive 50 Hz line induction, which was invoked by **Cen et al. 2014** and **Wu 2016**). New here: (i) photometric area reconciliation ($R_{\text{eff}}=0.11$–4.89 cm, $R_{\text{core}}=1.69$–4.34 cm); (ii) NIST-JANAF silicon flame limit (2829–3140 K) and $4.16\times 10^5\times$ O I deficit; (iii) baseline-conditioned single-zone LTE bound ($\max B_{\max}\ge 110.6$–122.5) with explicit mantle-fit underdetermination; and (iv) Maxwell 50 Hz power-coupling bounds (3–15+ orders below 2.34 kW), vector $1f/2f$ alignment sensitivity, and $N=9$ phase-coherence test.

### Result

Three results—verified against NIST ASD, NIST-JANAF, and Qinghai 2012 spectra (`10.5281/zenodo.14829623`)—separate assumption-minimal bounds from modelled estimates:

1. **Result 1 (Conditions Ruling Out Multi-Second Microwave Storage):** Stephan (2016, pp. 10–12) derives $Q\sim 10^{10}$ ($\tau=5$ s) only for a collisionless shell ($\nu_{en}=0$), notes neutral collisions invalidate it ($3.40\times 10^{-10}$ s in 1 atm air), and invokes ionization plus a radial static field ($\sim 10^7$ V/m) to exclude neutrals and ions. Testing that argument rules out $\ge 1.64$ s storage under explicit conditions:
   - *Assumption-minimal bounds (no heat-flux model):* (i) In any 1 atm quasi-neutral shell (even at $\alpha=1$, via omitted $e$–$i$ collisions), Drude–Spitzer decay gives $\tau_{\rm EM}\le 0.494\ \mu$s (1 GHz, $T_e\le 10$ eV; $\le 9.21\ \mu$s at $a=1$ m), forcing $T_e\ge 40.4$–124.8 keV at 1 GHz (13.9–67.5 keV, $Z=1$, $a=0.05$–1 m)—contradicting optical spectra ($T_{\rm OI}\le 0.98$ eV) and no hard X-rays; at Stephan's density ($n_i=n_e, \nu_{en}=0$), $e$–$i$ collisions give $2.19\ \mu$s (1 eV) to 0.831 s (10 keV). (ii) Ion depletion $f=(n_e-n_i)/n_e$ obeys $\Delta\Phi_{\rm sc,sph}=f\frac{m_e c^2}{2e}(\omega_p d/c)^2(1+\frac{2d}{3r_i})$, forcing 17.9–46.1 MV (52–747 atm) at $f=1$, 1 GHz (7.8–96.3 MV, $a=0.05$–1 m); $<0.511$ MV forces $f<0.029$ ($n_i>0.971n_e$), restoring $e$–$i$ losses. (iii) Bethe–Bloch MIP stopping in air drains Wu's 800 J in $\le 0.85\ \mu$s.
   - *Diffusive bound vs. modelled estimates:* For $\lambda_{ei}\le a$, unmagnetized Fourier–Spitzer conduction proves $\tau^*_{\rm Kirch}=6.81$–66.1 $\mu$s. For $\lambda_{ei}>a$, modelled kinetic heat fluxes give 9.75–43.7 $\mu$s (FS) and 0.114–1.03 ms (ion-acoustic). For an evacuated shell, static fields attract N$_2$ ($6.04\times 10^{-6}$ eV at $10^8$ V/m); a free-molecular effusion model gives $P_{\rm ion}=0.243$–1.97 GW ($r_o=15$ cm; 800 J–80 kJ in $0.41\ \mu$s–0.33 ms).

2. **Result 2 (Qinghai 2012 Area, Flame Limit & Conditional LTE):** `Fig. 2.opj` confirms Yuan et al. (2025)'s exitances equal $\sigma_{\rm SB}T_{\rm exc}^4$ ($<0.2\%$ vs. An et al. 2022). With Wang et al. (2018)'s $P_{\rm vis}=4.2$ kW, $P_{\rm bol}=11.7$–90.5 kW, $R_{\rm eff}=0.11$–4.89 cm, and O I core $R_{\rm core}=1.69$–4.34 cm ($P_{\rm OI}\approx 445$ W). NIST-JANAF Si combustion caps $T_{\rm ad}\le 2829$–3140 K ($4.16\times 10^5\times$ O I deficit). Single-zone optically thin LTE (`Fig. 1(b)`) is excluded **conditionally** on constant composition and monotone background $B_{\max}\le 100$ (needs $\max B_{\max}\ge 110.6$–122.5 vs. troughs 45.6–62.7, shoulders $\le 100$); mantle $\Delta T$ and mass are underdetermined without trough spectra (no two-zone fit claimed).

3. **Result 3 (50 Hz Coupling, Vector $1f/2f$ & Phase Coherence):** Passive 50 Hz EM power from the 35 kV line (20 m, 79 V/m) obeys $P_{\rm cap,max}\le 65.5$ mW and Landau–Lifshitz $P_{\rm ind,max}\le 0.872$ W over all $\sigma$ ($2.7\times 10^3$–$10^{15+}\times$ below $\Delta P_{\rm vis}=2.34$ kW); O$_2$ attachment (21.4 ns) and shielding ($\le 1.34\ \mu$m) refute Wu's 38 cm drift. Vector gating gives $A_{1f}/A_{2f}=(4E_{\rm DC}/E_{\rm AC})|\cos\theta|$ (494 vertical; 0 orthogonal, $A_{2f}/E_{\rm DC}^2=3.12\times 10^{-5}$); no galvanic current claimed. The $N=9$ O I centroids ($99.47\pm 0.38$ Hz, $p=0.177$) fit Yuan et al. (2025)'s field-driven discharge or weak phase-locking.

### Claim

partial result

### Sources used

Only sources directly opened and verified (full text vs. abstract/metadata noted):

1. **Finkelstein & Rubinstein (1964)**, "Ball Lightning," *Phys. Rev.* **135**, A390–A396, `10.1103/PhysRev.135.A390` (OpenAlex abstract & Crossref).
2. **Abrahamson & Dinniss (2000)**, "Ball lightning caused by oxidation of nanoparticle networks from normal lightning strikes on soil," *Nature* **403**, 519–521, `10.1038/35000525` (PubMed abstract).
3. **Stephan & Massey (2008)**, "Burning molten metallic spheres: One class of ball lightning?," *J. Atmos. Sol.-Terr. Phys.* **70**, 1589–1596, `10.1016/j.jastp.2008.05.014` (Crossref; $3140\text{ K}$ quoted in Cen et al. 2014).
4. **Cen, Yuan & Xue (2014)**, "Observation of the Optical and Spectral Characteristics of Ball Lightning," *Phys. Rev. Lett.* **112**, 035001, `10.1103/PhysRevLett.112.035001` (full PDF read).
5. **Wang et al. (2018)**, "Study on the luminous characteristics of a natural ball lightning," *Appl. Phys. Lett.* **112**, 064103, `10.1063/1.5019318` (OpenAlex abstract).
6. **An et al. (2022)**, "Temperature of apparent natural ball lightning obtained by examination of the spectra," *Phys. Plasmas* **29**, 113503, `10.1063/5.0098329` (OpenAlex abstract).
7. **Yuan et al. (2025)**, "The Radiation Power Density of a Natural Ball Lightning Estimated by Its Spectra," *J. Geophys. Res. Atmos.* **130**, e2025JD043587, `10.1029/2025JD043587` (OpenAlex & Crossref abstracts).
8. **Yuan & An (2025)**, Qinghai 2012 spectral dataset, Zenodo `10.5281/zenodo.14829623` (DataCite metadata & embedded `.opj` arrays verified).
9. **Wu (2016)**, "Relativistic-microwave theory of ball lightning," *Sci. Rep.* **6**, 28263, `10.1038/srep28263`, `arXiv:1411.4784` (full HTML & arXiv PDF read).
10. **Stephan (2016)**, "Extension of Relativistic-Microwave Theory of Ball Lightning Including Long-term Losses And Stability," `arXiv:1608.00450` (full 15-page PDF read).
11. **Keul (2021)**, "A brief history of ball lightning observations by scientists and trained professionals," *Hist. Geo Space Sci.* **12**, 43–56, `10.5194/hgss-12-43-2021` (full PDF read).
12. **Lowke (1996)**, *J. Phys. D* **29**, 1237 (`10.1088/0022-3727/29/5/018`) & **Lowke et al. (2012)**, *J. Geophys. Res.* **117**, D19107 (`10.1029/2012JD017921`) (OpenAlex abstracts).
13. **Perry (2026)**, "Quantitative Constraints on a Dusty Plasma Spheromak Model of Ball Lightning: Resistive Decay, Helicity Supply, and the Limits of Chemical Sustainment," Zenodo `10.5281/zenodo.23384845` (OpenAlex abstract & DataCite).
14. **Wikipedia**, "Ball lightning," <https://en.wikipedia.org/wiki/Ball_lightning> (HTML read).
15. **NIST ASD** (<https://physics.nist.gov/PhysRefData/ASD/>) & **NIST-JANAF** (<https://janaf.nist.gov/tables/>) (directly queried).

### `README.md` Sync
`README.md` is byte-for-byte identical to the revised `SOLUTION.md` (with the matching `# PC-752: ...` heading).
