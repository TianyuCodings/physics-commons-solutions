# Revision Changes for PC-003191 (GitHub Issue #11425)

All three reviewer revision requests on Issue #11425 have been addressed in full, together with a complete line-by-line audit of all five embedded radio catalogs (`Soderberg+06`, `Corsi+16`, `Corsi+23`, `Schroeder+25`, `O'Dwyer+25`) directly against their downloaded arXiv LaTeX tables.

---

## Response to Reviewer Requests

### Request 1 — Corsi et al. (2023, `arXiv:2210.09536`, Table 3): SN 2021epp fluxes and footnote `b` host-dominated flags
- **SN 2021epp flux densities:** Corrected all three epochs from `(2.62, 2.82, 2.75) uJy` to `(2620.0, 2820.0, 2750.0) uJy`, matching Table 3 of Corsi et al. (2023): $(2.62\pm0.13)\times10^3$, $(2.82\pm0.18)\times10^3$, and $(2.75\pm0.20)\times10^3\,\mu\mathrm{Jy}$.
- **Host-dominated footnote `b` flags (`is_det: 0 -> 1` so the conservative $1.3\times$ bound $F_{\rm jet} \le 1.3 F_{\rm det}$ applies):**
  - `SN 2018etk`: flagged epochs at `33.22 d` (`90.1 uJy`), `44.66 d` (`89.7 uJy`), and `990.30 d` (`78.5 uJy`) as `1` (the `43.76 d`, `14 GHz`, `41.0 uJy` detection was already `1`).
  - `SN 2019xcc`: flagged all three epochs (`7.62, 41.49, 514.49 d`; `62.7, 60.1, 50.4 uJy`) as `1`.
  - `SN 2021htb`: flagged both epochs (`21.99, 48.98 d`; `50.0, 59.4 uJy`) as `1`.
  - `SN 2021xv`: flagged the third epoch (`125.22 d`, `34.3 uJy`, footnote `b`) as `1` (epochs 1–2 are `<= 23` and `<= 29 uJy` upper limits and remain `0`).
  - `SN 2021epp`: flagged all three epochs (`19.49, 25.20, 73.22 d`) as `1`.
  - Confirmed no other rows in Corsi et al. (2023) Table 3 carry footnote `b` (the two non-variable point-like host-dominated SNe `SN 2020rph` and `SN 2021hyz` epoch 1 were already flagged `1`).

### Request 2 — Epoch times for SN 2018hom, SN 2020tkx, SN 2021ywf and removal of duplicate SN 2020jqm rows
- **Fixed six unsubtracted-MJD rest-frame epochs** using $\Delta t_{\rm rest} = [T_{\rm VLA} - (T_{r,\rm max} + \Delta T_{\rm exp})]/(1+z)$ directly from Corsi et al. (2023) Tables 1, 3, and 4 (matching the exact formula already used for the other Corsi+23 SNe):
  - `SN 2018hom` ($z=0.030$, $T_{\rm exp} = 58426.31 - 9.3 = 58417.01$): `56725.87 d` $\to$ **`10.71 d`** (~11 d rest frame).
  - `SN 2020tkx` ($z=0.027$, $T_{\rm exp} = 59116.50 - 13.0 = 59103.50$): `57563.47, 57581.21, 57650.16 d` $\to$ **`14.01, 31.75, 100.70 d`** (~14, 32, 101 d rest frame).
  - `SN 2021ywf` ($z=0.028$, $T_{\rm exp} = 59478.64 - 10.7 = 59467.94$): `57867.08, 58021.31 d` $\to$ **`19.10, 173.33 d`** (~19, 173 d rest frame).
- **Removed the 8 duplicate `SN 2020jqm` rows** entered at `56891.88–57126.54 d` (from Corsi et al. 2023 Table 3), retaining all 18 multi-frequency re-reduced epochs at `17–260 d` from O'Dwyer et al. (2025, `arXiv:2512.08822`, Table 4).
- **Confirmed exact Ic-BL epoch count:** **171** Ic-BL epochs across 49 unique SNe (down from 179), and **63** epochs across 61 unique normal Ib/c SNe.

### Additional Consistency Fixes from Full 5-Survey Table Audit
Auditing every remaining row of all five radio surveys against their published LaTeX tables revealed four minor consistency issues of the same type, all fixed cleanly while preserving the exact **171** Ic-BL / **63** Ib/c epoch counts:
1. **O'Dwyer et al. (2025, `arXiv:2512.08822`, Table 4, footnote `a`):** Flagged the 6 host-dominated detections (`F ± sigma` with footnote `a`: *"Emission likely dominated by the host galaxy"*) with `is_det = 1` so the same conservative $1.3\times$ factor applies consistently across all surveys: `SN 2022xzc` (`33 d`, `46.6 uJy`), `SN 2023zeu` (`26 d`, `49.0 uJy`; `553 d`, `36.0 uJy`), `SN 2024abup` (`195 d`, `231.0 uJy`), and `SN 2024adml` (`34 d`, `22.0 uJy`; `181 d`, `68.0 uJy`).
2. **Corsi et al. (2023) `SN 2021hyz` explosion epoch:** Updated rest-frame times from `18.09, 43.82 d` (which had used first ZTF detection MJD `59307.155`) to `19.01, 44.73 d` using Table 4's explosion epoch $T_{\rm exp} = 59319.10 - 12.9 = 59306.20$, matching all other 15 Corsi+23 SNe.
3. **Soderberg et al. (2006) `SN 2003jd` duplicate & Schroeder et al. (2025) `PTF12as` omitted row:** Removed the duplicate `569.0 d` row in `SN 2003jd` (arising from Soderberg+06 Table 1 / Table 2 overlap; `-1` epoch, zero effect on bounds) and restored the omitted final VLASS row of `PTF12as` from Schroeder+25 Table 1 (`2023-02-07`, $\Delta t_{\rm obs} = 4054\,$d $\to \Delta t_{\rm rest} = 3923.73\,$d, `3.0 GHz`, `<= 339 uJy`; `+1` epoch, zero effect on bounds), leaving the total Ic-BL count at **171** epochs. Also refined `PTF11gcj` RACS-High frequency from `1.365` to `1.3655` GHz per Schroeder+25 Table 1.
4. **Soderberg et al. (2006) `SN 1991D` observing frequency:** Corrected from `8.46 GHz` to `4.86 GHz` per Soderberg+06 Table 2 footnote `d` (normal Type Ib/c sample).

Regression assertions were added to `verify.py` checking `len(icbl_t) == 171`, `len(ibc_t) == 63`, `0.5 < dt < 10000` for every epoch, zero duplicate `(dt, nu)` rows per SN, SN 2021epp fluxes `> 2000 uJy`, and all host-dominated flags.

---

### Request 3 — Re-run Results: Old vs. New Numbers

Applying Requests 1–2 alone reproduces the reviewer's check exactly: ISM ($\epsilon_B = 10^{-2}$) $N_{\rm eff} = 26.25/49$, blind spot $46.4\%$, and $k=0$ 95% bound `$< 10.74\%$` (`< 10.7%`, down from `10.89%` / `10.9%`). Applying the full 5-survey consistency fixes (adding O'Dwyer+25 footnote `a` flags and the three minor table cleanups above) shifts the baseline bound by only `+0.014` percentage points to **`< 10.75%`** (`< 10.8%` at 1 decimal place). All conclusions remain unchanged.

| Quantity (49 Ic-BL, emp.-marg.) | Previous (`179` ep.) | Requests 1–2 only (`171` ep.) | Final Revised (`171` ep., full audit) |
|---|---:|---:|---:|
| Ic-BL radio epochs (rest-frame span) | 179 (`2–5076 d`) | 171 (`4.9–5076 d`) | 171 (`4.9–5076 d`) |
| ISM $\epsilon_B = 10^{-1}$: $N_{\rm eff}$ / blind spot | 31.7 / 35.2% | 31.5 / 35.7% | 31.5 / 35.7% |
| ISM $\epsilon_B = 10^{-1}$: $k=0$ 95% U (J) / $3\sigma$ / $k=1$ 95% | `<8.9%` (`<5.2%`) / `<18.9%` / `<13.9%` | `<8.9%` (`<5.3%`) / `<19.0%` / `<14.0%` | `<8.9%` (`<5.3%`) / `<19.0%` / `<14.0%` |
| **ISM $\epsilon_B = 10^{-2}$ (baseline): $N_{\rm eff}$ / blind spot** | **25.9 / 47.2%** | **26.3 (`26.25`) / 46.4%** | **26.2 (`26.22`) / 46.5%** |
| **ISM $\epsilon_B = 10^{-2}$: $k=0$ 95% U (J) / $3\sigma$** | **`<10.9%` (`10.89%`) (`<6.5%`) / `<23.1%`** | **`<10.7%` (`10.74%`) (`<6.4%`) / `<22.8%`** | **`<10.8%` (`10.75%`) (`<6.4%`) / `<22.8%`** |
| **ISM $\epsilon_B = 10^{-2}$: $k=1$ (PTF10tqv) med / 95%** | **6.2% / `<16.9%`** | **6.1% / `<16.6%`** | **6.1% / `<16.7%`** |
| ISM $\epsilon_B = 10^{-2}$, $\pm 0.3\,$dex envelope ($k=0$ / $k=1$) | `9.9–12.2%` / `15.4–18.9%` | `9.8–12.0%` / `15.3–18.5%` | `9.8–12.0%` / `15.3–18.5%` |
| ISM $\epsilon_B = 10^{-3}$: $N_{\rm eff}$ / blind spot | 18.9 / 61.4% | 19.5 / 60.3% | 19.4 / 60.4% |
| ISM $\epsilon_B = 10^{-3}$: $k=0$ 95% U (J) / $3\sigma$ / $k=1$ med / 95% | `<14.8%` (`<9.1%`) / `<31.3%` / 8.4% / `<22.8%` | `<14.4%` (`<8.8%`) / `<30.5%` / 8.1% / `<22.2%` | `<14.5%` (`<8.8%`) / `<30.6%` / 8.2% / `<22.2%` |
| ISM $\epsilon_B = 10^{-4}$: $N_{\rm eff}$ / blind spot | 12.2 / 75.0% | 12.6 / 74.2% | 12.6 / 74.3% |
| ISM $\epsilon_B = 10^{-4}$: $k=0$ 95% U (J) / $3\sigma$ / $k=1$ med / 95% | `<22.7%` (`<14.4%`) / `<47.3%` / 12.8% / `<34.5%` | `<22.0%` (`<14.0%`) / `<46.2%` / 12.4% / `<33.6%` | `<22.1%` (`<14.0%`) / `<46.3%` / 12.5% / `<33.7%` |
| Wind ($k=2$) $\epsilon_B = 10^{-1}$: $N_{\rm eff}$ / blind / $k=0$ 95% / $3\sigma$ / $k=1$ | 25.9 / 47.1% / `<10.9%` / `<23.2%` / `<17.0%` | 25.9 / 47.2% / `<10.9%` / `<23.2%` / `<17.0%` | 25.9 / 47.2% / `<10.9%` / `<23.3%` / `<17.0%` |
| Wind ($k=2$) $\epsilon_B = 10^{-2}$: $N_{\rm eff}$ / blind / $k=0$ 95% / $3\sigma$ / $k=1$ | 20.6 / 58.0% / `<13.7%` / `<29.1%` / `<21.2%` | 20.8 / 57.5% / `<13.6%` / `<28.8%` / `<21.0%` | 20.8 / 57.6% / `<13.6%` / `<28.8%` / `<21.1%` |
| Wind ($k=2$) $\epsilon_B = 10^{-3}$: $N_{\rm eff}$ / blind / $k=0$ 95% / $3\sigma$ / $k=1$ | 15.5 / 68.4% / `<18.1%` / `<38.3%` / `<27.9%` | 15.7 / 68.0% / `<17.9%` / `<37.9%` / `<27.6%` | 15.6 / 68.1% / `<18.0%` / `<38.0%` / `<27.7%` |
| Normal Ib/c (61 SNe, $\epsilon_B = 10^{-2}$): $N_{\rm eff}$ / blind / $k=0$ 95% / $3\sigma$ | 44.0 / 27.8% / `<6.5%` / `<13.9%` | 44.0 / 27.8% / `<6.5%` / `<13.9%` | 44.1 / 27.8% / `<6.5%` / `<13.9%` |

- **Half A2, Half B1, and Half B2** are unaffected by the radio catalog edits; all values reproduce identically.
- **Note for Issue #11425 title/text update:** Recommended updated issue title:
  `[PC-3191] Solution: Pooled radio bound on hidden off-axis jets in 49 Ic-BL SNe (<10.75% at 95%, ε_B = 0.01) and four-channel classification of 25 nearby SN-less LGRBs`
