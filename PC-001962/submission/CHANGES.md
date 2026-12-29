# Changes in Response to Issue #11686 Reviewer Requests (PC-001962)

This document itemizes each reviewer request on Physics Commons issue `#11686` and details the exact electromagnetic, analytical, tracking, and presentation revisions implemented in [`SOLUTION.md`](SOLUTION.md) and [`verify.py`](verify.py).

---

## Request 1: Replace the 2D Gapless Slab Model with a True 3D Maxwell Solve of the Actual Structures

> *"The Maxwell solve in verify.py does not contain the device described, because the permittivity does not vary across the channel (so there are no dual pillars or vacuum gap) and the resulting grating field is then imposed as wall data for a separate vacuum problem; please solve Maxwell's equations for the actual three-dimensional structure (pillar pairs, gap, substrate or mirror, and any pillar bow) and recompute the curvature, C-bow and transport results from it, or withdraw those results and the statement that they are validated on real Si/SiO2 chips."*

### Actions Taken
1. **Retired the 2D gapless TM FDFD + pasted-wall 2D Helmholtz box completely:** Removed `run_2d_tm_fdfd`, `project_fdfd_to_axis`, and `solve_helmholtz_tall_bow` from `verify.py` and withdrew all 2D-slab-derived electromagnetic and transport claims from `SOLUTION.md`.
2. **Implemented a self-contained 3D Vector Maxwell Yee FDTD solver in `verify.py` (`run_fdtd_3d`, `make_eps_3d`, pure stdlib + `numpy` + `scipy`, no `numba`):**
   - Solves the full 3D vector curl equations for $(E_x, E_y, E_z, H_x, H_y, H_z)$ on a staggered 3D Yee grid with periodic Bloch boundaries in $z$ ($\Lambda = \beta\lambda$), dielectric-matched 10-cell CPMLs in $x$ and $y$, exact PMC symmetry planes where applicable, and $3^3$ subpixel-averaged 3D permittivity $\varepsilon(x,y,z)$ containing the **actual dual silicon pillar pairs, vacuum electron channel gap $w_x$, etched $\mathrm{SiO}_2$ posts / SOI BOX / monolithic bulk Si mesa / vertical $\mathrm{Si}/\mathrm{SiO}_2$ DBR / etched 3D in-plane lateral $\mathrm{Si}/\text{air}$ DBR, and actual 3D C-bow or 3-layer offset geometry**.
   - Validated live in Section 4A of `verify.py`:
     - Exact Fresnel slab ($220\text{ nm}$ Si, $n=3.67, \lambda=2.0\,\mu\text{m}$): $|r|=0.69460$ vs exact $0.69488$ (complex reflection error `2.73e-03`, $R+T=1.000039$).
     - Full-$x$ vs half-$x$ PMC mirror symmetry: `0.00e+00` max relative difference.
     - Direct discrete 3D curl residuals inside the 3D dual-pillar unit cell: Faraday `2.24e-05`, Ampere$_z$ `2.05e-05`.
     - Reproduction of Niedermayer et al. *PRL* 125 (2020) Fig. 3 CST 3D benchmark: $\mathrm{Im}(k_x) = 11.12\,\mu\text{m}^{-1}$, $\mathrm{Re}(k_y) = 5.66\,\mu\text{m}^{-1}$ (published: $\sim 11.1, \sim 5.6\,\mu\text{m}^{-1}$).
   - Verified $O(\Delta^2)$ spatial convergence ($\Delta = 24.8, 20.0, 15.1, 10.0\text{ nm}$) and 4–5 digit steady-state cycle convergence (18–38 optical cycles) in supplementary studies documented in `SOLUTION.md` Sec. 5.
3. **Added exact full-multipole 3D-FDTD channel tracking (`fit_helmholtz_multipoles`):** Every live 3D-FDTD channel harmonic $e_1(x,y)$ is projected onto an exact modified-Helmholtz multipole basis (`helm_sum_err < 1e-13`, channel `mp_rms = 1.3e-3 - 3.1e-3`) so all 6D acceptance and accelerating transport results are verified BOTH with the extracted separable parameters (`[Sep]`) AND with the **full 3D-FDTD multipole field (`[Full3D]`)** retaining all higher-order and asymmetric 3D multipoles.
4. **Old vs. New Numbers on Top-Pumped $600\text{ nm}$ Dual Si Pillars ($w_x = 200\text{ nm}$ vacuum gap, $26.5\to 53.0\text{ keV}$):**
   True 3D Maxwell reveals an open-top pillar-end diffraction slope ($\Delta\alpha_{y,I} \approx -0.022$) absent from the old 2D gapless slab, materially changing several results:

| Top-Pumped $600\text{ nm}$ Structure | Old 2D Gapless Slab ($\eta_y, \chi_x, \alpha_{y,I}$, Acc. Trans.) | New True 3D Vector FDTD ($\eta_y, \chi_x, \alpha_{y,I}$, `[Sep]` / `[Full3D]` Acc. Trans.) |
|---|---|---|
| Bare Si ($R=30.3\%$) | $\eta_y=-0.1517, \chi_x=+0.0349, \alpha_{y,I}=+0.1740$, `0.0%` | $\eta_y=-0.1590, \chi_x=+0.02177, \alpha_{y,I}=+0.0909$, `0.0%` / `0.0%` |
| 1-pair SOI Bragg ($R=81.7\%$) | $\eta_y=-0.1673, \chi_x=-0.0106, \alpha_{y,I}=+0.0415$, `0.0%` | $\eta_y=-0.1568, \chi_x=+0.00626, \alpha_{y,I}=-0.0048$, **`3.1%` / `1.8%`** *(old `0%` disproved!)* |
| Straight 3-pair DBR ($R=99.4\%$) | $\eta_y=-0.1678, \chi_x=-0.0070, \alpha_{y,I}=+0.0044$, `6.4%` | $\eta_y=-0.1573, \chi_x=+0.00258, \alpha_{y,I}=-0.0224$, **`0.0%` / `0.0%`** *(uncompensated pillar-end diffraction!)* |
| 3-pair DBR + vertex-aligned C-bow ($\delta z=+15\text{ nm}, y_v=357\text{ nm}$) | Hand-set `chi=-0.040` on straight DBR (`30.4%`) | **Live 3D FDTD:** $\eta_y=-0.1565, \chi_x=-0.03844, \alpha_{y,I}=+0.0004$, **`41.5%` / `31.3%`** |
| Dual-vertical $180^\circ$ ($h=600\text{ nm}$) | $\eta_y=-0.1181, \chi_x=-0.0070, \alpha_{y,I}=+0.0004$, `26.2%` | $\eta_y=-0.4888, \chi_x=+0.00267, \alpha_{y,I}=-0.0018$, **`9.8%` / `13.2%`** |

   We also explicitly report a new 3D finding absent in 2D: on thin $h=220\text{ nm}$ pillars, geometric C-bowing is washed out by 3D evanescent smoothing ($\Delta\chi_x \approx -0.0018$); $h \gtrsim 440\text{–}600\text{ nm}$ is needed for geometric phase curvature.

---

## Request 2: Model Each Benchmark's Actual Stated Illumination and Properly Scope Theorem 2

> *"The model is pumped from above (or from above and below), whereas the cited Niedermayer 3D design and Broaddus experiment illuminate the pillars laterally from both sides, so please model the stated illumination of each benchmark, or present the minimum-reflectivity bound as applying only to a hypothetical top-pumped model and drop the conclusions about these devices, including that bare silicon and one-pair SOI give 0% transport."*

### Actions Taken
1. **Audited primary sources for every benchmark's exact illumination and geometry** (recorded in `/workspace/work/PC-001962/literature.md`, from downloaded `arXiv:2503.14678`, `arXiv:2004.05458`, `arXiv:2310.02434`, `arXiv:2107.02222`, `arXiv:2302.06982`, and `arXiv:1806.07287`):
   - **Niedermayer et al. *PRL* 125 (2020):** Dual-sided **LATERAL** illumination ($\pm x$), $w_x = 200\text{ nm}, h = 220\text{ nm}$ Si pillars on etched $\mathrm{SiO}_2$ posts, $16.75\to 70\text{ keV}$, $73\text{ MeV/m}$, $740\,\mu\text{m}$.
   - **Broaddus et al. *PRL* 132 (2024):** Dual-sided **LATERAL** illumination ($\pm x$) on monolithic bulk Si mesa, **$w_x = 420\text{ nm}$ (DLA70) / $400\text{ nm}$ (DLA100)** (correcting the previous submission's erroneous $w_x = 225\text{ nm}$!), $h = 2.7\,\mu\text{m}$, $96\to 120.8\text{ keV}$.
   - **Chlouba et al. *Nature* 622 (2023) / Shiloh et al. *Nature* 597 (2021):** Single-sided **LATERAL** illumination ($+x$) + etched **in-plane lateral Si/air DBR** on bulk Si, $w_x = 225\text{ nm}, h = 2.0\,\mu\text{m}$, $28.4\to 40.7\text{ keV}$.
   - **Niedermayer et al. *PRApplied* 16 (2021) / FemtoTrack (`arXiv:2302.06982`):** Single-beam **TOP** illumination on $220\text{ nm}$ SOI with lateral Si coupling bars, $200\times 220\text{ nm}$, $26.5\to 53.0\text{ keV}$.
2. **Modeled all four stated illumination geometries directly in live 3D vector Maxwell FDTD (`verify.py` Section 4B & Section 6):**
   - **Niedermayer 2020 (Dual-Sided Lateral):** Modeled free-floating $220\text{ nm}$ (`6.1%` Full3D), full SOI $220\text{ nm}$ on $800\text{ nm}$ $\mathrm{SiO}_2$ posts (`0.1%` uncompensated at $y_0=0$ due to $\alpha_{y,I}=-0.0060$), planar 3-layer offset $440\text{ nm}$ SOI (`20.1%` Full3D / `24.3%` Sep), and straight single-etch $700\text{ nm}$ (`43.6%` Full3D / `43.7%` Sep).
   - **Broaddus 2024 DLA70 (Dual-Sided Lateral on Monolithic Bulk Si Mesa, $w_x = 420\text{ nm}$):** Modeled diverging (`+zR`, $\chi_x=+0.0313$), flat waist (`0`, $\chi_x=+0.0257$), converging (`-zR`, $\chi_x=-0.0063$), and converging + $10^\circ$ downward tilt ($\alpha_{y,I}$ reduced $5.7\times$ from $-0.1097$ to $-0.0192$, restoring `6.1%` Full3D transport in $420\times 420\text{ nm}$), plus RIE sidewall taper ($420\to 385\text{ nm}$, $\Delta\alpha_{y,I}\approx +0.063$).
   - **Chlouba 2023 (Single-Sided Lateral + 3D In-Plane Lateral DBR on Bulk Si):** Modeled $N_{\mathrm{DBR}} = 0$ ($\alpha_{x,I} = -1.7923$, `0.0%`) vs. $N_{\mathrm{DBR}} = 3$ ($\alpha_{x,I} = -0.0005$, a **$3{,}585\times$ suppression** confirming the lateral analogue of Theorem 2, lifting lateral-confined transport from `0.0%` to `45.2%` while revealing bulk-Si upward vertical diffraction $\alpha_{y,I} = -0.1360$).
   - **Top-Illuminated 3D Dual Pillars (Niedermayer 2021 $220\text{ nm}$ SOI/DBR + $600\text{ nm}$ stacks):** Explicitly scoped as top-pumped only; showed that on bare $220\text{ nm}$ top-pumped pillars, replacing SOI BOX ($\alpha_{y,I}=+0.0392$) with a 3-pair DBR cuts $|\alpha_{y,I}|$ by $35.6\times$ to $-0.0011$ (`8.1%` Full3D), while noting that Niedermayer 2021 achieves $>60\%$ bunched transmission on SOI via lateral Si coupling bars and $x_0=5\text{ nm}, x_0'=0.5\text{ mrad}$ vertical offset compensation (`arXiv:2302.06982` Figs. 7–9).
3. **Scoped Theorem 2 strictly and dropped all false bare-Si / 1-pair-SOI claims:**
   - Theorem 2's $R_{\min}$ bound is explicitly restricted to the vertical axis of **top-pumped** 1D standing-wave models and (by axis exchange) the lateral axis of **single-sided laterally pumped DBR** models.
   - **Dropped** every conclusion claiming that bare Si or 1-pair SOI give `0%` transport on laterally pumped benchmarks (Niedermayer 2020, Broaddus 2024, Chlouba 2023), and **dropped** the false 2D-slab claim that 1-pair SOI gives `0%` on top-pumped $600\text{ nm}$ pillars (corrected to `1.8%` Full3D / `3.1%` Sep).

---

## Request 3: Replace Hand-Set Realizable-Device Curvatures with Actual 3D Maxwell Solutions or Relabel Postulated Fields

> *"The best-case transport figures, the hybrid DBR plus C-bow results and the 457.9 times acceptance use curvature values set by hand, with no structure or field solution producing the combined field, so please either exhibit a Maxwell solution of a buildable structure that gives these values or label them clearly as properties of a postulated field and remove them from claims about realizable devices."*

### Actions Taken (Both Parts Implemented!)
1. **Exhibited THREE genuinely buildable 3D-Maxwell-solved structures producing $\chi_x \in [-0.045, -0.038]$ and $|\alpha_{y,I}| \le 0.0047$ with ZERO hand-set curvatures:**
   - **Buildable Architecture 1 — Straight Single-Etch Suspended/Membrane Dual Si Pillars ($h=700\text{ nm}, w_x=200\text{ nm}$, dual-sided lateral):** Live 3D FDTD yields $\eta_y=-0.0554, \chi_x=-0.04481, \alpha_{y,I}=0.0000$; 6D acceptance `(318.82 +/- 17.69)e-5` Full3D (`371.80e-5` Sep) = **`219.2x` Hyp(-1.0) / `14.74x` Ell(0.5)**; Niedermayer 2020 accelerating 6D transport = **`43.6%` Full3D** (`43.7%` Sep).
   - **Buildable Architecture 2 — Planar-Lithography 3-Layer Offset Dual Si Pillars on Full SOI ($h=440\text{ nm}, \delta z=+25\text{ nm}$ on $800\text{ nm}$ $\mathrm{SiO}_2$ posts, dual-sided lateral):** Live 3D FDTD yields $\eta_y=-0.1292, \chi_x=-0.03977, \alpha_{y,I}=-0.0047$ (`-0.0013` at $\Delta=20\text{ nm}$); 6D acceptance `(58.29 +/- 4.94)e-5` Full3D (`81.77e-5` Sep) = **`40.1x` Hyp(-1.0) / `2.70x` Ell(0.5)**; Niedermayer 2020 accelerating 6D transport = **`20.1%` Full3D** (`24.3%` Sep).
   - **Buildable Architecture 3 — Top-Illuminated 3-Pair Si/$\mathrm{SiO}_2$ DBR + Vertex-Aligned C-Bow ($h=600\text{ nm}, w_x=200\text{ nm}, \delta z=+15\text{ nm}, y_v=357\text{ nm}$):** Live 3D FDTD yields $\eta_y=-0.1565, \chi_x=-0.03844, \alpha_{y,I}=+0.0004$; 6D acceptance `(43.19 +/- 4.26)e-5` Full3D (`86.38e-5` Sep) = **`29.7x` Hyp(-1.0) / `2.00x` Ell(0.5)**; Niedermayer 2021 top-pumped accelerating 6D transport = **`31.3%` Full3D** (`41.5%` Sep).
2. **Removed all hand-set curvatures from realizable-device claims and explicitly relabeled postulated reference fields:**
   - Removed the old hand-set transport rows (`Complex 1D chi=-0.04`: `34.2%`, `58.1%`, `63.8%`; hand-set `Hybrid 3p-DBR+C-bow chi=-0.04`: `15.8%`, `30.4%`, `53.2%`) from Section 6 and from all realizable-device claims in `SOLUTION.md`.
   - Split Section 5 of `verify.py` and `SOLUTION.md` explicitly into **`[5A POSTULATED ANALYTICAL REFERENCE FIELDS — NOT REALIZABLE DEVICE CLAIMS]`** (labeling the `665.99e-5` / `457.9x` complex-1D figure clearly as an idealized analytical upper bound of Theorem 3) and **`[5B LIVE 3D-MAXWELL BUILDABLE STRUCTURES]`** (reporting both `[Sep]` and `[Full3D]` live 3D-FDTD numbers).

---

## Additional Audit Fixes
- **Eq. (16) sign consistency:** Fixed the sign typographical error in Eq. (16) of `SOLUTION.md` so that under $e^{+i\omega t}$, a downward wave from $+y$ has $\tilde{\alpha}_{y,I} = +\sqrt{|\eta_y|}(1-|r|)/(1+|r|) > 0$ and downward radiation-pressure kick $F_y \propto -\tilde{\alpha}_{y,I}\cos\varphi_s < 0$, matching both the 3D FDTD phasor extraction and the 6D symplectic tracker.
- **Broaddus 2024 channel width:** Corrected DLA70 channel width from `225 nm` to **`420 nm`** (and DLA100 to **`400 nm`**) per `arXiv:2310.02434`.
- **Earlier Physics Commons submissions & Sources audit:** Updated `## Comparison with known results` to cite earlier PC-1962 issues `#9642` and `#11686`, added `arXiv:2302.06982` (Lautenschläger & Niedermayer 2023) and Yousefi et al. (2019), corrected Broaddus et al. (2024)'s author list from `APF2D.tex`, and removed citations not opened in this work (`Naranjo 2012`, `Black 2019`).
