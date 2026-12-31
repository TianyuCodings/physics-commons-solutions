# PC-1260: Harmonizing 15 Datasets for Liquid Iron-Alloy Thermal Conductivity in Earth's Outer Core (Matched CMB Spread 3.68× to 2.40× for N=15; 2.52× to 1.49× for N=14)

> **Authoritative write-up & verification code:** The complete derivation, 22-parameter transfer-operator table, dataset tables, end-to-end Sobol QMC variance attribution, full 22-entry verified bibliography, and literature comparison table are in [`SOLUTION.md`](SOLUTION.md) (`submission/SOLUTION.md` in the pinned repository layout). Every number is reproduced deterministically by [`verify.py`](verify.py), and the complete Round-1 and Round-2 revision history (including drop-in GitHub Issue `#11655` replacement blocks) is documented in [`CHANGES.md`](CHANGES.md).

## Summary of Revised Results

Harmonizing 15 independent 2013–2026 primary datasets across all three methodologies—direct high-$P,T$ thermal conductivity ($N = 3$: Hsieh et al. 2025 Fe–Ni–Si and pure Fe; Hasegawa et al. 2024 Run 3), electrical resistivity converted via a literature-calibrated composition-dependent Wiedemann–Franz operator ($N = 6$: Zhang et al. 2020, **Zhang et al. 2021** liquid Fe–5Ni–8Si model, Zhang et al. 2022 Fe–4.3Si and Fe–9Si, Inoue et al. 2020, Ohta et al. 2016 saturated Fe–Ni–Si), and microscopic ab initio transport ($N = 6$: Blesio et al. 2025 Fe and $\text{Fe}_{0.91}\text{O}_{0.09}$, Liu & Cohen 2025 pure liquid Fe, Pozzo et al. 2013 `CORE5700`/`CORE5500` + DMFT, Li et al. 2021 + DMFT, with the circular Wagle 2019 target row removed)—onto a common liquid outer-core alloy basis produces model- and assumption-dependent radial conductivity bounds from the CMB ($135.8\text{ GPa}$, $r = 3480.0\text{ km}$) to the ICB ($329.0\text{ GPa}$, $r = 1221.5\text{ km}$).

Because including Zhang et al. (2021)'s linearly extrapolated liquid Fe–5Ni–8Si model ($\sim 50\;\text{W m}^{-1}\text{K}^{-1}$ raw; $48.5 \pm 4.1\;\text{W m}^{-1}\text{K}^{-1}$ reduced on `C2_SiOH`) introduces severe fixed-effects tension ($p = 7.17 \times 10^{-9}$, $R_B = 2.18$), whereas Zhang et al. (2022, *PNAS*—seven of the same eight authors) subsequently measured Fe–4.3Si and Fe–9Si directly and demonstrated breakdown of Matthiessen's rule, we report **both** the **Primary Inclusive Ensemble ($N = 15$, Random-Effects GLS)** and the **Physically Pruned Ensemble ($N = 14$, excluding Zhang 2021's linear Fe–5Ni–8Si model)**. The transfer operator is **not** parameter-free: all 22 chosen/literature-calibrated operator coefficients, five outer-core compositions (`C1`–`C5`), and the actual $3 \times 3$ CMB–mid–ICB GLS fit covariance (including unresolved heterogeneity $\tau_{\text{RE}}$) are propagated end-to-end via scrambled Sobol QMC ($2048$ draws for quantiles; $14{,}336$ full evaluations per ensemble for centered Saltelli/Jansen Sobol indices):

| Outer-Core Quantity | Primary Inclusive ($N = 15$, RE-GLS): Median (Mean $\pm 1\sigma$) | Inclusive 68% / 95% Range | Physically Pruned ($N = 14$, GLS): Median (Mean $\pm 1\sigma$) | Pruned 68% / 95% Range |
|---|---:|---:|---:|---:|
| **$k_{\text{CMB}}$ ($135.8\text{ GPa}, r=3480\text{ km}$)** | **$83.5\;\text{W m}^{-1}\text{K}^{-1}$** ($83.5 \pm 8.2$) | **$[75.2,\, 91.6]$** / **$[68.1,\, 100.2]$** | **$87.9\;\text{W m}^{-1}\text{K}^{-1}$** ($87.8 \pm 7.9$) | **$[79.6,\, 95.8]$** / **$[72.4,\, 103.8]$** |
| **$k_{\text{mid}}$ ($230.0\text{ GPa}, r=2546\text{ km}$)** | **$104.5\;\text{W m}^{-1}\text{K}^{-1}$** ($104.5 \pm 10.6$) | **$[93.7,\, 115.4]$** / **$[85.0,\, 126.3]$** | **$109.8\;\text{W m}^{-1}\text{K}^{-1}$** ($109.7 \pm 10.2$) | **$[99.4,\, 120.2]$** / **$[90.4,\, 130.3]$** |
| **$k_{\text{ICB}}$ ($329.0\text{ GPa}, r=1221.5\text{ km}$)** | **$124.0\;\text{W m}^{-1}\text{K}^{-1}$** ($124.2 \pm 13.1$) | **$[111.1,\, 137.3]$** / **$[100.4,\, 150.6]$** | **$129.8\;\text{W m}^{-1}\text{K}^{-1}$** ($129.8 \pm 12.4$) | **$[117.4,\, 142.5]$** / **$[106.6,\, 154.6]$** |
| Electrical conductivity $\sigma_{\text{CMB}}$ | $0.95\;\text{MS m}^{-1}$ ($0.95 \pm 0.05$) | $[0.90,\, 1.01]$ / $[0.85,\, 1.06]$ | $1.00\;\text{MS m}^{-1}$ ($1.00 \pm 0.04$) | $[0.96,\, 1.05]$ / $[0.92,\, 1.09]$ |
| Electrical conductivity $\sigma_{\text{ICB}}$ | $1.09\;\text{MS m}^{-1}$ ($1.09 \pm 0.07$) | $[1.02,\, 1.15]$ / $[0.97,\, 1.22]$ | $1.14\;\text{MS m}^{-1}$ ($1.14 \pm 0.05$) | $[1.09,\, 1.19]$ / $[1.05,\, 1.23]$ |
| Effective Lorenz number $L_{\text{CMB}}$ | $2.06 \times 10^{-8}\;\text{W}\Omega\text{K}^{-2}$ ($2.07 \pm 0.14$) | $[1.93,\, 2.21]$ / $[1.79,\, 2.35]$ | $2.06 \times 10^{-8}\;\text{W}\Omega\text{K}^{-2}$ ($2.07 \pm 0.14$) | $[1.93,\, 2.21]$ / $[1.79,\, 2.35]$ |
| Effective Lorenz number $L_{\text{ICB}}$ | $2.00 \times 10^{-8}\;\text{W}\Omega\text{K}^{-2}$ ($2.01 \pm 0.14$) | $[1.87,\, 2.15]$ / $[1.74,\, 2.29]$ | $2.00 \times 10^{-8}\;\text{W}\Omega\text{K}^{-2}$ ($2.01 \pm 0.14$) | $[1.87,\, 2.15]$ / $[1.74,\, 2.29]$ |
| **CMB adiabatic heat flow $Q_{\text{ad}}(\text{CMB})$** | **$12.66\;\text{TW}$** ($12.67 \pm 1.70$) | **$[10.87,\, 14.38]$** / **$[9.46,\, 15.95]$** | **$13.30\;\text{TW}$** ($13.32 \pm 1.71$) | **$[11.46,\, 15.07]$** / **$[10.08,\, 16.56]$** |

## Matched-Set Spread Reductions (Strictly Identical Study Sets on `C2_SiOH`)

- **Primary Inclusive CMB ($N = 15$, incl. Zhang et al. 2021 Fe–5Ni–8Si; Wagle 2019 removed):** raw $[50.0,\, 184.0]\;\text{W m}^{-1}\text{K}^{-1}$ (**$3.68\times$**) $\to$ reduced $[48.5,\, 116.4]\;\text{W m}^{-1}\text{K}^{-1}$ (**$2.40\times$**; 14/15 excluding Zhang 2021 span $[78.3,\, 116.4]$). Fixed-effects GLS gives $69.7 \pm 3.9\;\text{W m}^{-1}\text{K}^{-1}$ ($p = 7.17 \times 10^{-9}$, $R_B = 2.18$); Random-Effects GLS yields **$81.2 \pm 5.1\;\text{W m}^{-1}\text{K}^{-1}$** ($\tau_{\text{RE}} = 10.3\;\text{W m}^{-1}\text{K}^{-1}$); log-space RE-GLS yields $84.2 \pm 5.5\;\text{W m}^{-1}\text{K}^{-1}$.
- **Physically Pruned CMB ($N = 14$, excl. Zhang et al. 2021's superseded linear Fe–5Ni–8Si model):** raw $[73.0,\, 184.0]\;\text{W m}^{-1}\text{K}^{-1}$ (**$2.52\times$**) $\to$ reduced $[78.3,\, 116.4]\;\text{W m}^{-1}\text{K}^{-1}$ (**$1.49\times$**), combining to **$86.2 \pm 4.4\;\text{W m}^{-1}\text{K}^{-1}$** ($\chi^2_{\text{FE}} = 7.64$, $\text{df} = 13$, $p = 0.866$, $R_B = 0.77$, $\tau_{\text{RE}} = 0.0$; 3-family compatibility $p = 0.945$).
- **Direct-Measurement-Only Sensitivity ($N = 16$, replacing modeled Fe–5Ni–8Si with Zhang et al. 2021's measured Fe–1.8Si and Fe–10Ni):** $83.8 \pm 4.4\;\text{W m}^{-1}\text{K}^{-1}$ ($\chi^2 = 17.55$, $\text{df} = 15$, $p = 0.287$, $R_B = 1.08$).
- **ICB-Native Subset ($N = 7$: 6 Ab Initio + Inoue 2020; Wagle 2019 removed):** raw $[148.0,\, 216.2]\;\text{W m}^{-1}\text{K}^{-1}$ (**$1.46\times$**) $\to$ reduced $[124.7,\, 154.5]\;\text{W m}^{-1}\text{K}^{-1}$ (**$1.24\times$**), combining to **$128.4 \pm 7.6\;\text{W m}^{-1}\text{K}^{-1}$** ($p = 0.984$, $R_B = 0.42$).
- **Excluded outlier studies:** Konôpková et al. (2016), Hsieh et al. (2020), Ohta et al. (2016, pure Fe), and Xu et al. (2018) are audited separately in Section 4 of `SOLUTION.md` and are not included in the matched-set spread ratios above.

## Key Verified Benchmarks & Citations

- **Liu & Cohen (2025, *Phys. Rev. B* 111(9), 094101; `arXiv:2408.04521`):** Pure liquid Fe DMFT gives $100\;\text{W m}^{-1}\text{K}^{-1}$ (CMB) and $154\;\text{W m}^{-1}\text{K}^{-1}$ (ICB); $\text{Fe}_{99.55}\text{H}_{0.45}$ ($0.45\text{ wt\% H}$, $20\text{ mol\% H}$; DFT) gives **$\sim 105\;\text{W m}^{-1}\text{K}^{-1}$** at CMB and **$\sim 190\;\text{W m}^{-1}\text{K}^{-1}$** at ICB.
- **Zhang, Y., Hou, M., Driscoll, P., Salke, N. P., Liu, J., Greenberg, E., Prakapenka, V. B., & Lin, J.-F. (2021).** Transport properties of Fe-Ni-Si alloys at Earth's core conditions: Insight into the viability of thermal and compositional convection. *Earth and Planetary Science Letters*, 553, 116614. DOI: `https://doi.org/10.1016/j.epsl.2020.116614`.
- **Zhang, Y., Luo, K., Hou, M., Driscoll, P., Salke, N. P., Minár, J., Prakapenka, V. B., Greenberg, E., Hemley, R. J., Cohen, R. E., & Lin, J.-F. (2022).** Thermal conductivity of Fe-Si alloys and thermal stratification in Earth's core. *Proceedings of the National Academy of Sciences*, 119(1), e2119001119. DOI: `https://doi.org/10.1073/pnas.2119001119`.
- Full 22-entry verified bibliography (including Driscoll & Davies 2023, Hsieh et al. 2025, Ohta & Hirose 2025, Hasegawa et al. 2024 [*Sci. Rep.* 14, 23582], Edmund et al. 2026, Lobanov & Geballe 2022, Blesio et al. 2025, and Mita et al. 2024/2025) is in [`SOLUTION.md#sources`](SOLUTION.md#sources).

## Files

| File | Description |
|---|---|
| `SOLUTION.md` | Full revised write-up (Result, Claim, Which open part, Derivation, Verification, Sources, Comparison with known results). |
| `verify.py` | Self-contained verification and QMC uncertainty-propagation script reproducing and asserting every number, matched-set spread reduction, and Sobol index. |
| `CHANGES.md` | Verbatim response to Revision Round-2 Points 1 & 2 (plus Round-1 summary), audit of every stale Round-0 phrase, and complete drop-in replacement blocks for GitHub Issue `#11655`. |

## Reproduce

```bash
python3 -I -W error verify.py
```

Uses only the Python 3 standard library, `numpy`, and `scipy` with zero network access (runtime ~60 s, exit code 0, zero warnings).
