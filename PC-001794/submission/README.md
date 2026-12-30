# PC-001794 (PC-1794) — Revision Round 2: Primordial Neutrino Lepton Asymmetries for eV-Scale 3+1 Sterile Neutrinos

**Problem:** [PC-1794](https://openrsi.foundation/openrsi-physics/#commons/p/PC-1794) — *Reconciling MiniBooNE and LSND short-baseline neutrino anomalies with cosmological bounds on sterile neutrinos*  
**Claim:** `partial result`  
**Tracking Issue:** [OpenRSI-Foundation/physics-commons#11673](https://github.com/OpenRSI-Foundation/physics-commons/issues/11673)

## Overview

This submission presents a modern quantitative cosmological re-evaluation of the **primordial neutrino lepton-asymmetry extension** of eV-scale $3+1$ sterile neutrinos—a well-studied suppression mechanism introduced by Foot & Volkas (`hep-ph/9508275`) and analyzed for LSND-scale steriles by Abazajian et al. (`astro-ph/0410175`), Kishimoto et al. (`astro-ph/0607403`), Smith et al. (`astro-ph/0608377`), Chu & Cirelli (`astro-ph/0608206`), Hannestad et al. (`1204.5861`), Mirizzi et al. (`1206.1046`), and Saviano et al. (`1302.1200`)—against 2025–2026 BBN, CMB, and BAO bounds:

- **LBT $Y_p$ IV (`2601.22238`):** $Y_p = 0.2458 \pm 0.0013$ (95% CL $[0.24325, 0.24835]$)
- **Goldstein & Hill (`2603.13226`):** $\Delta N_{\rm eff} < 0.107$ (95% CL, $\Delta N_{\rm eff} \ge 0$)
- **Cheng et al. (`2612.35388`):** SPA+DESI DR2 95% CL $m_{\rm sterile}^{\rm eff} < 0.0560\,\mathrm{eV}$ (NO) / $< 0.0462\,\mathrm{eV}$ (IO) in Case B.2.2; $\le 0.0528\,\mathrm{eV}$ across all 6 massive-active IO models; $< 0.0756\,\mathrm{eV}$ across all 16 SPA+DESI models; $< 0.212\,\mathrm{eV}$ SPA-only
- **DESI DR2 (`2503.14738`):** $\sum m_\nu < 0.0642\,\mathrm{eV}$ ($\Lambda$CDM), $< 0.163\,\mathrm{eV}$ ($w_0 w_a$CDM)

*(Terrestrially, two-beam MicroBooNE `2512.07159`, Nature 2025, excludes the single eV-scale $3+1$ sterile-neutrino interpretation of LSND and MiniBooNE at 95% CL$_s$ independently of cosmology.)*

## Summary of Narrowed Results

1. **Analytic closures ($\Delta m_{41}^2 < 0$ and $\xi_0 = 0$):**
   - Inverted sterile ordering ($\Delta m_{41}^2 \le -0.10\,\mathrm{eV}^2$) enforces $\sum_{i=1}^3 m_i \ge 0.9487\,\mathrm{eV}$ ($14.8\times$ DESI $\Lambda$CDM, $5.8\times$ $w_0w_a$CDM) for all primordial asymmetries.
   - At $\xi_0 = 0$, all 8 benchmarks fully thermalize ($\Delta N_{\rm eff} = 1.000, Y_p = 0.2595$).

2. **Regime I — Uniform primordial asymmetries ($\xi_e = \xi_\mu = \xi_\tau = \xi_0$, $\Delta m_{41}^2 > 0$):**  
   A fine 2D $(\xi_0, T_h)$ sequential scan (`Boltzmann(40 -> T_h) -> 2+1 MSW(T_h -> T_end)`) on **both signs of $\xi_0$** (`L80/N61`, verified at `L150/N121` and `L300/N181`) uncovers a universal flavor-basis handoff dip at $T_h \simeq (1.3\text{--}2.3)\,T_{\rm res}$ (with sharp upward jumps under matter-eigenbasis handoff), classifying the 8 benchmarks into three strict tiers:

   | Tier | Benchmark | $\xi_0 < 0$ 2D min (`L80` / `L150`, spread) | $\xi_0 \ge 0$ 2D min (`L80` / `L150`, spread) | Status under fine 2D $(\xi_0, T_h)$ scan |
   | :--- | :--- | :--- | :--- | :--- |
   | **Tier 1** | `B3_MB_best` | `0.2169` / `0.2190` eV (sp `0.0272`) | `0.2198` eV (sp `0.0129`) | **Excluded (handoff-error-controlled, both signs, $<0.0756$)** |
   | **Tier 1** | `B4_Wood26` | `0.1057` eV (sp `0.0223`) | `0.1057` / `0.1044` (`L300 0.1040`, sp `0.0223`) | **Excluded (handoff-error-controlled, both signs, $<0.0756$)** |
   | **Tier 2** | `B5_LSND_7eV2` | `0.2190` / `0.2191` eV (sp `0.2654`) | `0.2952` / `0.2961` eV (sp `0.0890`) | All 2D pts $>0.212$ SPA-only (pos LBT window `[+0.055,+0.064]`); spread $>$ margin |
   | **Tier 2** | `B1_LSND_muDom` | `0.1132` / `0.1112` eV (sp `0.1416`) | `0.1265` eV (sp `0.0587`) | All 2D pts $>0.0756$; pos spread $< +0.0705$ margin to `0.0560` |
   | **Tier 2** | `B3_MB_sym` | `0.0798` / `0.0770` eV (sp `0.0383`) | `0.0798` / `0.0787` eV (sp `0.0329`) | All 2D pts $>0.0756$; spread $>$ margin to `0.0560` on both signs |
   | **Tier 3** | `B1_LSND_sym` | `0.0648` (`-0.0085` `L150 0.0658`, sp `0.0903`) | `0.0777` / `0.0775` eV (sp `0.0346`) | $>0.0560$ on grid, $<0.0756$ neg; spread $>$ margin on both signs |
   | **Tier 3** | `B6_LSND_2sig` | **`0.0535`** / `0.0538` eV (sp `0.0892`) | `0.0669` / `0.0669` eV (sp `0.0308`) | **Survives `0.0560` NO** on $\xi_0 < 0$ (`-0.0080, 2.0` gives `0.0552/0.0558`); pos spread $>$ margin |
   | **Tier 3** | `B2_Saviano` | **`0.0482`** / `0.0476` (`L300 0.0479`, sp `0.0726`) | `0.0572` / `0.0572` eV (sp `0.0269`) | **Survives `0.0528` IO & `0.0560` NO** on $\xi_0 < 0$ (`-0.0080, 1.8` gives `0.0497/0.0498`); pos spread $\gg$ margin |

3. **Regimes II & III — Sampled multi-flavor scans:**
   - All **58 sampled $L_{\rm tot} = 0$ points** (`B1` NH $\ge 0.0996\,\mathrm{eV}$, IH $\ge 0.3563\,\mathrm{eV}$, $\Delta N_{\rm eff} \ge +0.3220$; asymmetric splits $\ge 0.1397\,\mathrm{eV}$; low-$\Delta m^2$ $\ge 0.0805\,\mathrm{eV}$) exceed $0.0756\,\mathrm{eV}$.
   - All **37 sampled non-zero-$L$ / oblique points** ($32$ oblique $L \in \{\pm 0.04, \pm 0.08\}$ points: $m_{\rm eff,B} \ge 0.1591\,\mathrm{eV}$, `32/32` outside LBT 95% CL; $5$ idealized BBN-evading/zero-$v_B$ $2+1$ MSW points: $0.1161\text{--}0.1842\,\mathrm{eV}$) exceed $0.0756\,\mathrm{eV}$.
   - Both regimes are discrete scans of sampled points rather than exhaustive proofs over $\mathbb{R}^3$.

## Files

- `SOLUTION.md` — Full 7-section write-up (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`).
- `verify.py` — Self-contained verification suite (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls).
- `CHANGES.md` — Point-by-point response to all three `pc-intake:revision-2` reviewer requests and updated public issue metadata.
- `README.md` — This summary file, synced with `SOLUTION.md`.

## Reproducing the Verification

```bash
python3 -W error -u verify.py
```

Expected result: exit code `0`, zero warnings, `1528.1 s` total CPU (`~153 s` wall-clock on an idle 10-vCPU machine; `< 230 s` even under heavy shared load), all solver validations, Abazajian (`astro-ph/0410175`) / Saviano (`1302.1200`) / Domcke (`2510.02438`) cross-checks, $(N_y, \Lambda)$ convergence checks, fine two-sign & 2D $(\xi_0, T_h)$ sequential assertions, and sampled Regime II/III checks passing.
