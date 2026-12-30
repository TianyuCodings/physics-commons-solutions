# Changes Addressing Reviewer Requests on Issue #11673 (Revision Round 2)

This revision directly addresses all three reviewer requests from `pc-intake:revision-2` on [OpenRSI-Foundation/physics-commons#11673](https://github.com/OpenRSI-Foundation/physics-commons/issues/11673). Every number below is reproduced by the updated self-contained `verify.py` (`python3 -W error -u verify.py`, exit code `0`, zero warnings, `1528.1 s` total CPU / `~153 s` on an idle 10-vCPU box, `229.1 s` under shared load, stdlib + `numpy` + `scipy` only).

---

## Response to Reviewer Request 1

> **Request 1:** *"Please correct the sequential-handoff claims and sample T_h finely: your own _w_seq_single (Lambda = 80, N_y = 61) gives 0.0497 eV for B2_Saviano at xi_0 = -0.008 and T_h = 1.8 MeV (0.0498 eV at Lambda = 150, N_y = 121), below the 0.0528 eV inverted-ordering bound you say all benchmarks exceed, and 0.0552 eV for B6_LSND_2sig at xi_0 = -0.008 and T_h = 2.0 MeV, below the 0.056 eV bound you say it exceeds."*

### What we found and changed
1. **Exact reproduction and `L300/N181` convergence of both Reviewer diagnostics (`verify.py` Section 3b-i):**
   - `B2_Saviano` ($\xi_0 = -0.0080, T_h = 1.80\,\mathrm{MeV}$): `L80/N61 = 0.04966 eV`, `L150/N121 = 0.04983 eV`, `L300/N181 = 0.04983 eV` (`max tr_err = 3.7e-16`) — strictly **below** the `0.0528 eV` massive-active IO maximum (Case A.2.3 IO) and `0.0560 eV` Case B.2.2 NO bound.
   - `B6_LSND_2sig` ($\xi_0 = -0.0080, T_h = 2.00\,\mathrm{MeV}$): `L80/N61 = 0.05515 eV`, `L150/N121 = 0.05567 eV`, `L300/N181 = 0.05579 eV` (`max tr_err = 2.5e-16`) — strictly **below** the `0.0560 eV` Case B.2.2 NO bound.
2. **Physical explanation of the universal flavor-basis handoff dip:** Sampling $T_h$ finely reveals a non-monotonic dip at $T_h \simeq (1.3\text{--}2.3)\,T_{\rm res}$ ($10\text{--}18\%$ below the pure collisionless MSW plateau) across **all** benchmarks and **both** signs of $\xi_0$: low-$y$ modes enter resonance and partially deplete $|v_e|, |v_\mu|$ during the Boltzmann stage while leaving $\varrho(T_h)$ diagonal in the flavor basis (zero coherence). Switching to instantaneous matter-eigenbasis initialization at the exact same $T_h$ projects resonant modes onto $|\nu_4\rangle$ and jumps sharply upward (`B2(-0.0080, 1.80)`: `0.04966` flavor vs `0.05896 eV` matter; `B2(+0.0158, 1.30)`: `0.05720` flavor vs `0.08686 eV` matter; `B6(-0.0070, 2.00)`: `0.05350` flavor vs `0.06633 eV` matter).
3. **Correction of sequential claims and true 2D minima:**
   - **`B2_Saviano` (old vs new):** Previously claimed `0.0550–0.1047 eV` on $\xi_0 = -0.0080$ and claimed all 8 benchmarks exceed `0.0528 eV` IO-max. Now: LBT+$\Delta N_{\rm eff}$-allowed sequential points survive **below `0.0528 eV` IO-max** across $\xi_0 \in [-0.0100, -0.0062], T_h \in [1.50, 2.10]\,\mathrm{MeV}$, reaching a true 2D minimum of **`0.04816 eV`** at $(\xi_0 = -0.0062, T_h = 2.00\,\mathrm{MeV})$ (`L150/N121 = 0.04757 eV`, `L300/N181 = 0.04787 eV`; only $+0.0014\text{--}0.0020\,\mathrm{eV}$ above Case B.2.2 IO `0.0462 eV` vs `0.0726 eV` $T_h$-spread). We explicitly withdraw the claim that all 8 benchmarks exceed the `0.0528 eV` IO bound.
   - **`B6_LSND_2sig` (old vs new):** Previously claimed `0.0646–0.1179 eV` on $\xi_0 = -0.0100$ and claimed exclusion against `0.0560 eV` NO under every sequential handoff. Now: LBT+$\Delta N_{\rm eff}$-allowed points survive **below `0.0560 eV` NO** across $\xi_0 \in [-0.0085, -0.0070], T_h \in [1.90, 2.10]\,\mathrm{MeV}$, reaching a true 2D minimum of **`0.05350 eV`** at $(\xi_0 = -0.0070, T_h = 2.00\,\mathrm{MeV})$ (`L150/N121 = 0.05379 eV`; only $+0.0007\text{--}0.0010\,\mathrm{eV}$ above `0.0528 eV` IO-max vs `0.0892 eV` spread). We explicitly withdraw the claim that `B6_LSND_2sig` is excluded against `0.0560 eV` NO under sequential handoff.

---

## Response to Reviewer Request 2

> **Request 2:** *"Please narrow every exclusion that depends on the handoff temperature, including the statements for all xi_0 >= 0 where no sequential test was run, to what a fine scan in both xi_0 and T_h supports."*

### What we found and changed
1. **Fine 2D $(\xi_0, T_h)$ sequential scan on BOTH signs of $\xi_0$ across all 8 benchmarks (`verify.py` Section 3b):** Performed a 2,462-point exploratory 2D scan across both $\xi_0 < 0$ and $\xi_0 \ge 0$, embedded `113` fine 2D `L80/N61` sequential runs plus `24` `L150/N121`, `L300/N181`, and `matter`-basis checks in `verify.py`, and explicitly checked $\xi_0 = 0$ full thermalization on all 8 benchmarks.
2. **Exact old vs new comparison on EVERY benchmark (both $\xi_0 < 0$ and $\xi_0 \ge 0$):**

| Benchmark | Round 1 claim / sequential min | Round 2 fine 2D $(\xi_0, T_h)$ neg min (`L80` / `L150`, spread) | Round 2 fine 2D $(\xi_0, T_h)$ pos min (`L80` / `L150`, spread) | Narrowed Round 2 classification |
| :--- | :--- | :--- | :--- | :--- |
| `B3_MB_best` | Excluded (`0.2198`, sp `0.0129`) | `0.2169` (`-0.0020, 1.70`) / `0.2190`, sp `0.0272` | `0.2198` (`+0.0050, 1.50`), sp `0.0129` | **Tier 1:** Error-controlled exclusion on BOTH signs vs $<0.0756$ |
| `B4_Wood26` | Excluded (`0.1057`, sp `0.0223`) | `0.1057` (`-0.0040, 1.50`), sp `0.0223` | `0.1057` (`+0.0040, 1.50`) / `0.1044` (`L300 0.1040`), sp `0.0223` | **Tier 1:** Error-controlled exclusion on BOTH signs vs $<0.0756$ |
| `B5_LSND_7eV2` | Excluded (`0.2903`); pos "NONE" | `0.2190` (`-0.0245, 2.00`) / `0.2191`, sp `0.2654` | `0.2952` (`+0.0550, 1.30`) / `0.2961`, sp `0.0890` | **Tier 2:** All 2D pts $>0.212$ SPA-only (new pos LBT window `[+0.055, +0.064]`!); spread $>$ margin |
| `B1_LSND_muDom` | Excluded (`0.1187`, sp `0.1181`) | `0.1132` (`-0.0075, 2.20`) / `0.1112`, sp `0.1416` | `0.1265` (`+0.0150, 1.70`), sp `0.0587` | **Tier 2:** All 2D pts $>0.0756$; pos spread $< +0.0705$ margin to `0.0560`, neg spread $>$ margin |
| `B3_MB_sym` | Error-controlled vs `0.0560` on `[1,2]` (`0.0848`) | `0.0798` (`-0.0055, 1.60`) / `0.0770`, sp `0.0383` | `0.0798` (`+0.0065, 1.50`) / `0.0787`, sp `0.0329` | **Tier 2 (narrowed!):** All 2D pts $>0.0756$, but full spread $>$ `+0.0238` margin to `0.0560` on BOTH signs |
| `B1_LSND_sym` | Excluded for $\xi_0 \ge 0$; neg `0.0744` | `0.0648` (`-0.0082, 1.95`); `-0.0085` `L150 0.0658`, sp `0.0903` | `0.0777` (`+0.0195, 1.30`) / `0.0775`, sp `0.0346` | **Tier 3 (narrowed!):** $>0.0560$ on grid, but spread $>$ margin on BOTH signs (`<0.0756` neg) |
| `B6_LSND_2sig` | Excluded for $\xi_0 \ge 0$ & vs `0.0560` (`0.0646`) | **`0.0535`** (`-0.0070, 2.00`) / `0.0538`, sp `0.0892` | `0.0669` (`+0.0190, 1.25`) / `0.0669`, sp `0.0308` | **Tier 3 (open!):** Survives `0.0560` NO on $\xi_0 < 0$; pos `<0.0756` with spread $>$ margin to `0.0560` |
| `B2_Saviano` | Excluded for $\xi_0 \ge 0$ & IO (`0.0550`) | **`0.0482`** (`-0.0062, 2.00`) / `0.0476` (`L300 0.0479`), sp `0.0726` | `0.0572` (`+0.0158, 1.30`) / `0.0572`, sp `0.0269` | **Tier 3 (open!):** Survives `0.0528` IO & `0.0560` NO on $\xi_0 < 0$; pos only `+0.0012` above `0.0560` vs `0.0269` spread |

3. **Explicitly withdrawn blanket claims:**
   - Withdrew the claim that **all 8 benchmarks are excluded for all $\xi_0 \ge 0$**: sequential evolution on $\xi_0 \ge 0$ lowers `B2_Saviano` from `0.0681` to `0.0572 eV` (`+0.0012 eV` margin vs `0.0269 eV` spread and `0.0869 eV` matter-basis value), `B6_LSND_2sig` from `0.0817` to `0.0669 eV` (`< 0.0756 eV`, spread `0.0308 > +0.0109 eV` margin), and `B1_LSND_sym` from `0.0936` to `0.0777 eV` (spread `0.0346 > +0.0217 eV` margin). Thus none of the Tier 3 benchmarks has a handoff-independent exclusion on $\xi_0 \ge 0$.
   - Withdrew the error-controlled exclusion claim for `B3_MB_sym` (narrowed to Tier 2, leaving ONLY `B3_MB_best` and `B4_Wood26` in Tier 1 on both signs).
   - Fixed the missing $\xi_0 \ge 0$ LBT window of `B5_LSND_7eV2` (`[+0.055, +0.064]`, where `max()` gives `0.3828 eV` and sequential gives `0.2952 eV`, still $> 0.212\,\mathrm{eV}$ SPA-only).
   - Fixed a subtle `Radau` ODE step-over on sharp resonances in `solve_coupled_3p1` by adding `max_step = 0.08` (matching `rtol=1e-6, atol=1e-7` to 4 digits; e.g. `B4_Wood26 NH phi=139` converges cleanly to `0.2105 eV`, $\Delta N_{\rm eff} = +0.5840$; all 58 Regime II and 37 Regime III sampled points remain $> 0.0756\,\mathrm{eV}$ and explicitly labeled as discrete sampled scans).
   - Fixed a SciPy `BDF` uninitialized-memory `RuntimeWarning` under `python3 -W error` by switching `solve_boltzmann_3p1` to L-stable `Radau`, and sped up `verify.py` via exact (`8.88e-16`) 1D-real vectorized $3\times 3$ commutators and O(1) Horner spline thermodynamics.

---

## Response to Reviewer Request 3

> **Request 3:** *"Please cite and compare with earlier work on lepton-asymmetry suppression of LSND-motivated sterile neutrinos, such as Abazajian et al. (astro-ph/0410175), and revise the description of this mechanism as previously untested."*

### What we found and changed
1. **Removed all "previously untested" descriptions:** Completely removed every description of primordial lepton-asymmetry suppression as "previously untested" across `SOLUTION.md`, `README.md`, and metadata, reframing `## Which open part` accurately as a modern re-evaluation of a well-studied mechanism against 2025–2026 cosmological limits and 2024–2025 multi-flavor directions.
2. **Downloaded, read, cited, and quantitatively compared with the foundational literature** (in `SOLUTION.md` `## Which open part`, `## Derivation` Sec. 1 & 3, `## Sources`, and `## Comparison with known results`, and cross-checked in `verify.py` Section 1c):
   - **Foot & Volkas (1995, `hep-ph/9508275`, PRL 75, 4350):** Original proposal ($|L_\nu| \gtrsim 10^{-5}$ suppresses high-$T$ thermalization).
   - **Abazajian, Bell, Fuller & Wong (2005, `astro-ph/0410175`, PRD 72, 063004):** Directly tested lepton-asymmetry suppression for LSND-scale sterile neutrinos ($0.2\text{--}100\,\mathrm{eV}^2$); established post-weak-decoupling adiabatic MSW conversion, $\nu_e \to \nu_s$ and $\bar\nu_e \to \bar\nu_s$ BBN $Y_p$ distortions (including negative $\mathcal{L}_e < 0$ and the $1.804\,\mathrm{MeV}$ capture threshold), equal-$L$ superposition (Sec. II.E), and closure scaling Eq. (27) $\Omega_s h^2 \approx 1.062\times 10^{-2}(\beta/2)\mathcal{L}_{\rm pot}(\delta m^2_{\rm as}/\mathrm{eV}^2)^{1/2}$. In `verify.py` Section 1c we explicitly verify that our static bright-state floor $R_n^{(4),\rm floor} = 2|D_0|$ is algebraically identical to Abazajian et al. Eq. (27) at $\beta = 4/3$ (`rel diff = 2.33e-4` at $\xi = 0.01, \Delta m^2 = 1.2\,\mathrm{eV}^2$).
   - **Kishimoto, Fuller & Smith (2006, `astro-ph/0607403`, PRL 97, 141301)** & **Smith, Fuller, Kishimoto & Abazajian (2006, `astro-ph/0608377`, PRD 74, 085008):** Continuous Landau–Zener resonance sweep past $\epsilon_{\rm max}$ ($\sim 90\%$ lepton depletion, spectral cusps/tails, enhanced $^4$He/$^2$H signatures).
   - **Chu & Cirelli (2006, `astro-ph/0608206`, PRD 74, 085015):** Constant-$L_\nu$ $4\times 4$ QKEs for LSND ($1.2\,\mathrm{eV}^2, 3\times 10^{-3}$) under 2006 bounds ($Y_p \le 0.258, \Omega_\nu h^2 \le 0.008$), reopening LSND at $|L_\nu| \sim 10^{-4}$ when dynamical depletion was omitted.
   - **Hannestad et al. (`1204.5861`), Mirizzi et al. (`1206.1046`), and Saviano et al. (`1302.1200`):** Dynamical multi-momentum QKEs down to $T = 1\,\mathrm{MeV}$ pushing suppression to $|L_\nu| \gtrsim 10^{-2}$ (reproduced in `verify.py` Section 1d).

---

## Updated Public Issue Metadata

To bring GitHub Issue #11673 and the repository materials into 100% alignment with Revision Round 2 (replacing the stale `negative result` claim, the overly broad "excluded" title, and the mid-sentence-truncated issue sections):

- **Suggested Revised Issue Title:** `[PC-1794] Partial result: 2025–2026 BBN/CMB/BAO evaluation of primordial lepton-asymmetry suppression for eV-scale 3+1 LSND/MiniBooNE sterile neutrinos (0.1–7 eV^2)`
- **Updated Claim Field:** `partial result` *(replaces stale `negative result` in the public issue body)*
- **Synced Materials:** `README.md`, `SOLUTION.md`, `CHANGES.md`, and `verify.py` in `submission/PC-001794/` are fully synchronized.
- **Truncation Prevention Verified:** All four public GitHub issue sections in `SOLUTION.md` fit strictly below their platform truncation thresholds: `## Result` (`3329` body / `3340` full chars $\le 3400$), `## Which open part` (`1300` / `1320` $\le 1400$), `## Sources` (`2670` / `2682` $\le 2700$), and `## Comparison with known results` (`2255` / `2289` $\le 2400$).
