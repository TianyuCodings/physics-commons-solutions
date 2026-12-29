# Summary of Revisions for PC-006809 (Issue #11974)

## Reviewer Request 1
> *Please fix the momentum-heralded multi-pass result (3.0-5.6x over Koppell): verify.py discards electrons by the inelastic kick q alone while keeping the elastic sidebands at ±k, but an electron aperture acts on the total transverse momentum p, and applying |p| ≤ 0.70k after each pass in the same 2D model gives M of about 0.1 or less instead of 32.95, 47.02 and 61.66. Either specify a physical operation and recompute (in our test, small windows at 0 and ±k for one known wavevector gave about 30, 42 and 56 at 3, 2 and 1.5 Å, while a disk plus ring covering all directions of k stayed below your passive protocol) and state its restrictions, or remove the heralded numbers and claims throughout, keeping the passive values and the upper bound.*

### Diagnosis & Resolution
The reviewer is completely right: the previous `verify.py` (Part 4) evaluated momentum heralding by filtering on the single-pass inelastic momentum kick $|\mathbf{q}_\perp| \le 0.70 k$ while leaving the elastic diffraction sidebands at $\pm\mathbf{k}$ untouched, which is physically impossible for a momentum-space aperture acting on the **total** transverse momentum $\mathbf{p}$.

We **removed all unphysical momentum-heralded numbers and claims** (`32.95`, `38.60`, `47.02`, `61.66`; `3.00–5.62x over Koppell`; `4.6–8.7x over Wildfeuer`) throughout `SOLUTION.md` and `verify.py`, kept the strictly physical, wavevector-agnostic **passive $m$-pass recorded-inelastic protocol** and the **Theorem 3 harmonic-mean upper bound** as our headline results, and replaced the broken heralding calculation with an **exact 2D quantum-channel analysis of physical intracavity apertures** acting on total transverse momentum $\mathbf{p}$ (plus a commensurate-grid check of an intracavity cumulative energy-loss slit):

1. **Exact physical aperture recurrence (Section A.5 of `SOLUTION.md` and Parts 2 & 4 of `verify.py`):**
   - Derived the exact first-order density-matrix recurrence $(\lambda_r, c_r)$ for an arbitrary back-focal-plane momentum projector $\hat{\Pi}_{\mathcal{A}} = \sum_{\mathbf{p}\in\mathcal{A}} |\mathbf{p}\rangle\langle\mathbf{p}|$ applied after every pass $r = 1,\dots,m$ to total transverse momentum $\mathbf{p}$, with exact expected pass count $\bar{N}_{\mathrm{pass}}(m) = \sum_{r=0}^{m-1} \sum_{\mathbf{p}} \lambda_r(\mathbf{p})$.
   - Verified this recurrence in `verify.py` Part 2 to `< 1e-7` against brute-force finite-dimensional density-matrix evolution (`exact_sld_qfim`) on a $6\times 6$ 2D lattice across disk, three-window $0,\pm\mathbf{k}$, and passive apertures.

2. **Old vs. New Constructive & Intracavity-Aperture Multipliers ($20\text{ nm}$ ice + $6.17\text{ nm}$ protein, $300\text{ keV}$, $M_{\mathrm{Kopp}} = 10.97$, $M_{\mathrm{Wildf}} = 7.11$):**

| Protocol / Operation | $d = 3.0\text{ \AA}$ | $d = 2.5\text{ \AA}$ | $d = 2.0\text{ \AA}$ | $d = 1.5\text{ \AA}$ | Applicability to unknown macromolecule |
| :--- | :---: | :---: | :---: | :---: | :--- |
| *Removed (unphysical single-pass $\|\mathbf{q}_\perp\| \le 0.70 k$)* | ~~32.95 (3.00×)~~ | ~~38.60 (3.52×)~~ | ~~47.02 (4.29×)~~ | ~~61.66 (5.62×)~~ | Unphysical (cannot filter $\mathbf{q}_\perp$ independently of $\pm\mathbf{k}$) |
| **Passive $m$-pass recorded inelastic — SLD QFI (kept, headline)** | **21.40** ($m=58$, **1.95×**) | **25.77** ($m=70$, **2.35×**) | **32.33** ($m=88$, **2.95×**) | **43.39** ($m=116$, **3.96×**) | Yes (no intracavity aperture; wavevector-agnostic) |
| **Passive $m$-pass — isotropic ZPC + post-cavity aperture (added)** | **11.55** ($m=31$, **1.05×**) | **13.58** ($m=36$, **1.24×**) | **16.68** ($m=44$, **1.52×**) | **22.18** ($m=57$, **2.02×**) | Yes (isotropic post-cavity classical readout) |
| Physical circular disk $\|\mathbf{p}\| \le 0.70 k$ after each pass (added) | **0.0573** ($\le 0.1$) | **0.0488** ($\le 0.1$) | **0.0581** ($\le 0.1$) | **0.0781** ($\le 0.1$) | Blocks $\pm\mathbf{k}$ sidebands every pass (confirms reviewer check) |
| Physical wide circular disk $\|\mathbf{p}\| \le 2.2 k$ (added) | 21.04 ($m=54$) | 24.81 ($m=63$) | 30.67 ($m=78$) | 41.16 ($m=103$) | Strictly below passive at all $d$ |
| Physical isotropic disk + ring covering all directions of $\|\mathbf{k}\|$ (added) | 18.79 ($m=47$) | 21.12 ($m=53$) | 25.06 ($m=61$) | 32.20 ($m=76$) | Strictly below passive at all $d$ (confirms reviewer check) |
| Static 3-window $0,\pm\mathbf{k}$ ($r_w = 0.45 k$, exact 2D multi-pass) (added) | 21.92 ($m=54$) | 25.17 ($m=62$) | 30.04 ($m=73$) | 38.38 ($m=91$) | **No** — restricted to one known wavevector $\mathbf{k}$ (and $\le$ passive at $2.5\text{--}1.5\text{ \AA}$) |
| Active QND $\mathbf{p}\bmod\mathbf{k}$ heralding + re-centering (added) | 25.05 ($m=66$, 2.28×) | 29.91 ($m=80$, 2.73×) | 37.81 ($m=102$, 3.45×) | 53.03 ($m=146$, 4.83×) | **No** — commutes with $U_\phi$ only for one known grating $\mathbf{k}$ |
| Intracavity cumulative energy-loss slit $\Delta E_{\mathrm{tot}} \le E_{\mathrm{cut}}$ (added) | 7.11 ($5\text{ eV}$) $\to$ 21.41 ($200\text{ eV}$) | — | 7.11 ($5\text{ eV}$) $\to$ 31.04 ($300\text{ eV}$) | — | Yes (wavevector-agnostic), but does not surpass passive |
| **Recorded-inelastic quantum-comb upper bound (unchanged)** | **78.02** (**7.11×**) | **97.79** (**8.91×**) | **133.92** (**12.21×**) | **215.67** (**19.66×**) | Universal upper bound (Theorems 3 & 3b) |

3. **Additional precision refinements:**
   - Upgraded the passive $m$-pass search in `verify.py` from a coarse step-3/step-6 grid to an exact integer-$m$ search (updating $d = 1.5\text{ \AA}$ passive optimum from `43.38 (m=118, 3.95x)` to `43.39 (m=116, 3.96x)` while `3.0, 2.5, 2.0 Å` remain identical at `21.40, 25.77, 32.33`).
   - Replaced the loose parenthetical Zernike phase-plate remark in Section A.5 with the exact distinction between the SLD QFI (`21.40–43.39`) and the verified classical Fisher information of an isotropic Zernike phase plate + post-cavity objective aperture (`11.55–22.18`, $1.05\text{--}2.02\times$ Koppell).
   - Clarified in Theorem 3 (Section A.3) that the energy-loss shift operator $\hat{S}_{-\omega}$ yields $\hat{S}_{-\omega}^\dagger\hat{S}_{-\omega} = \hat{I}_E$ on all multi-pass energy shells $|\Omega\rangle$.
   - All Theorems 1, 2, 3, and 3b, all 3D single-copy exclusion bounds (`SNR_3D`, `FSC_1/2`, single-atom oracle SNR, 3D localization QCRB, mutual information `I_atom`), critical optical-depth boundaries `tau_max`, and the $100\text{ keV}$ vs. $300\text{ keV}$ energy-optimum reversal are completely unchanged and remain fully verified by `verify.py`.
