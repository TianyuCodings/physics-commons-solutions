# Revision Summary for PC-000069 (GitHub Issue #11476)

This document summarizes every change made to `SOLUTION.md` and `verify.py` in response to the three numbered reviewer requests and the automatic arXiv citation audit on issue #11476.

---

## Reviewer Request 1: Redo Calculation with Published LHAASO Fits (Consistent Hadronic Models)

### What was wrong previously
- Proton spectrum parameters ($\gamma_1=-2.71$, $\gamma_2=-2.53$ labelled QGSJET-II-04, $E_k=3.1\text{ PeV}$, $\gamma_3=-3.55$, $s=4$) matched no row of Table 1 of `arXiv:2505.14447`, and normalizing to an AMS-02/DAMPE extrapolation at $0.15\text{ PeV}$ produced a proton flux $27.7\%$ below the published EPOS-LHC Table 1 fit ($9.23\times 10^{-11}$ vs. $1.28\times 10^{-10}\text{ GeV}^{-1}\text{ m}^{-2}\text{ s}^{-1}\text{ sr}^{-1}$).
- Helium spectrum parameters mixed QGSJET-II-04's $\gamma_2=-2.70$ with EPOS-LHC's knee ($E_k=7.6\text{ PeV}$, $\gamma_3=-4.2$), used $s=4$ instead of LHAASO's fixed $w_1=0.005, w_2=0.10$, and bypassed $\Phi_0$ by pinning $E_{c1}=0.70\text{ PeV}$ by hand.

### Changes made
- Replaced all proton and helium parameterizations in `verify.py` and `SOLUTION.md` with the **verbatim published Table 1** rows of `arXiv:2505.14447` (Eq. 2, $E_{\rm ref}=0.20\text{ PeV}$) and **verbatim Table S2** rows of `arXiv:2511.05013` (Eq. S5, $E_{\rm ref}=0.10\text{ PeV}$, $w_1=0.005$, $w_2=0.10$).
- Evaluated **EPOS-LHC** as the primary consistent baseline, and ran full consistent **QGSJET-II-04** and **SIBYLL 2.3d** pairs independently as hadronic-model systematic brackets (never mixing rows across models).
- Added a direct cross-check against the 19-bin published flux tables in `arXiv:2511.05013` Supplement (Table S4 iteratively updated protons and Table S3 helium) for all three hadronic models, and reported both statistical-only and quadrature stat+sys $2\sigma$ bounds using Table I of `arXiv:2305.05372` ($\pm 0.04_{\rm stat}\pm 0.07_{\rm sys}$ inner, $\pm 0.07_{\rm stat}\pm 0.12_{\rm sys}$ outer).

### Key before / after numbers (EPOS-LHC benchmark, $R_{c1}=1.0\text{ PV}$, $\delta_h=1/3$)

| Quantity | Previous submission | Revised (EPOS-LHC Table 1 + S2) | HIM & Binned S4/S3 Bracket |
| :--- | :--- | :--- | :--- |
| $J_p(0.15\text{ PeV})$ [$\mathrm{GeV^{-1}\,m^{-2}\,s^{-1}\,sr^{-1}}$] | $9.23\times 10^{-11}$ ($-27.7\%$) | $1.28\times 10^{-10}$ | Published Table 1 exact |
| Published DBPL crossings $(E_{c1}, E_{c2})$ [PeV] | $0.70$ (pinned), $4.78$ | $0.616,\;5.23$ (no rescaling) | Binned S4/S3: $0.689,\;4.93$ |
| Component-2 $\eta_{{\rm He}/p,R}^{(2)}$ ($R_{c1}=1\text{ PV}$) | $0.214$ ($r_E^{(2)}=0.479$) | $0.214$ ($r_E^{(2)}=0.455$) | $0.214\text{--}0.281$ (all 3 HIMs + binned) |
| Component-2 $L_{p+{\rm He}}^{(2)}$ ($0.1\text{--}30\text{ PeV}$, $\xi=1$) | $6.53\times 10^{38}\text{ erg s}^{-1}$ | **$8.87\times 10^{38}\text{ erg s}^{-1}$** | $(7.95\text{--}9.74)\times 10^{38}\text{ erg s}^{-1}$ |
| Component-2 $L_{p+{\rm He}}^{(2)}$ ($0.3\text{--}3.3\text{ PeV}$, $\xi=1$) | *(not computed)* | **$5.07\times 10^{38}\text{ erg s}^{-1}$** | $(4.59\text{--}5.47)\times 10^{38}\text{ erg s}^{-1}$ |
| Local $u_{\rm loc}^{(2)}$ ($0.1\text{--}30\text{ PeV}$) | $2.32\times 10^{-16}\text{ erg cm}^{-3}$ | **$3.02\times 10^{-16}\text{ erg cm}^{-3}$** | — |
| Diffuse $\gamma$-ray $\xi_{\rm in}$ ($2\sigma$, stat-only) | $\le 0.413$ | **$\le 0.384$** (stat+sys: $\le 0.535$) | $0.349\text{--}0.460$ stat ($0.487\text{--}0.645$ tot) |
| Diffuse $\gamma$-ray $\xi_{\rm out}$ ($2\sigma$, stat-only) | $\le 0.521$ | **$\le 0.480$** (stat+sys: $\le 0.880$) | $0.437\text{--}0.578$ stat ($0.785\text{--}1.000$ tot) |
| Component-2 He emissivity boost at $100\text{ TeV}$ | $+26.7\text{--}28.1\%$ | **$+27.3\text{--}29.5\%$** | — |
| Unmixed WR p+He ceiling (solar-He subtracted) | $\le 11.5\text{--}18.7\%$ | **$\le 11.7\%$** (EPOS) / **$19.8\text{--}20.5\%$** (SIBYLL / box) | $0\%$ proton knee |

---

## Reviewer Request 2: Withdraw or Re-derive GWTS and Type IIb/IIn Exclusions

### 2A. Galactic Wind Termination Shock (`arXiv:2301.08902`, Mukhopadhyay et al. 2023)
- **Previous error**: Tested our own fitted Component-2 power law extending down to $0.1\text{ PeV}$ with a $20\text{ PV}$ exponential cutoff and claimed a $5.9\sigma$ outer-Galaxy exclusion ($f_{\rm GWTS}\le 0.332$).
- **Change made (WITHDRAWN & RE-DERIVED)**: Withdrew the erroneous GWTS exclusion. Digitized Mukhopadhyay et al.'s **actual** wind-modulated backstreaming p+He bump spectrum directly from Fig. 5 (`proton_fiducial.pdf` and `He_fiducial.pdf`) of `arXiv:2301.08902`, where Eq. (A13) wind modulation suppresses backstreaming CRs below $\sim 4\text{ PeV}$ (p) / $\sim 15\text{ PeV}$ (He) and peaks at $\sim 20\text{ PeV}$ (p) / $\sim 40\text{ PeV}$ (He).
- **New result**: Mukhopadhyay et al.'s actual GWTS bump contributes only $0.08\%$ ($30\text{ TeV}$), $0.55\%$ ($100\text{ TeV}$), $1.53\%$ ($200\text{ TeV}$), and $7.39\%$ ($631\text{ TeV}$) of the background hadronic emissivity at $\xi_{\rm bg}=0.384$, shifting the outer-Galaxy $30\text{--}200\text{ TeV}$ slope by $\Delta\alpha=+0.0076$ and the $631/39.8\text{ TeV}$ flux ratio from $0.85\times$ to $0.91\times$ LHAASO-KM2A's observation. It is **fully consistent** with LHAASO diffuse $\gamma$-rays; it models post-knee ($10\text{--}40\text{ PV}$) reacceleration rather than the $0.34\text{--}3.3\text{ PeV}$ knee.

### 2B. Rare Type IIb/IIn (Type II$^*$) Supernovae Calorimetry
- **Previous error**: Compared supply in $0.3\text{--}3.3\text{ PeV}$ against demand in $0.1\text{--}30\text{ PeV}$ at $\xi_{\rm gal}=1$ (which our own diffuse $\gamma$-ray limits exclude), claiming a $3.6\text{--}19.8\times$ calorimetric deficit.
- **Change made (WITHDRAWN & RE-DERIVED)**: Withdrew the calorimetric exclusion. Computed supply and demand on **strictly matched energy bands** ($0.3\text{--}3.3\text{ PeV}$, plus $0.1\text{--}3.3\text{ PeV}$ and rigidity-matched $0.3\text{--}3.3\text{ PV}$) using the published EPOS-LHC fits and evaluated demand at our own diffuse-$\gamma$-consistent ratios $\xi_{\rm in}=0.384$ and $\xi_{\rm out}=0.480$.
- **New result**:
  - Matched $0.3\text{--}3.3\text{ PeV}$ demand at $\xi\in[0.384,0.480]$: $(1.95\text{--}2.44)\times 10^{38}\text{ erg s}^{-1}$ (vs. $5.07\times 10^{38}$ at $\xi=1$).
  - Previous upper Type IIb/IIn supply ($0.4\%$ of $3/\text{cen}$, $E_{\rm SN}=3\times 10^{51}\text{ erg}$, $L_{\rm sup}=1.82\times 10^{38}\text{ erg s}^{-1}$): falls short by only **$1.07\times$** ($\xi_{\rm in}=0.384$) to **$1.34\times$** ($\xi_{\rm out}=0.480$) in $0.3\text{--}3.3\text{ PeV}$, and **$0.96\text{--}1.20\times$** in matched $0.1\text{--}3.3\text{ PeV}$.
  - Cristofari et al.'s (`arXiv:2007.04294`) energetic Type II$^*$ regime ($\nu_{\rm II^*}=10^{-4}\text{ yr}^{-1}$, $E_{\rm SN}=10^{52}\text{ erg}$): supplies $5.06\times 10^{38}$ ($\eta_{\rm CR}=0.10$) to $1.11\times 10^{39}\text{ erg s}^{-1}$ ($\xi_{\rm SN}=0.22$), **meeting or exceeding** demand.
  - Rare energetic H-rich Type IIn / Type II$^*$ SNRs are upgraded to **conditionally viable**.

---

## Reviewer Request 3: Self-Consistent Two-Zone Locally Suppressed Diffusion & Conditional Wording

### What was wrong previously
- `verify.py` computed `P(BOTH|D/30)` by simply dividing the unsuppressed isotropic dipole `d_iso` by 30 while leaving local CR density $n_\odot$ and Galactic diffuse $\gamma$-ray ratios $\xi_{\rm in}, \xi_{\rm out}$ completely unchanged—using that ad-hoc rescaling to call sparse microquasars the "primary/only viable class".
- Results were overstated as "strict" bounds and "theorems" (`Theorem 1–4`).

### Changes made
- **Removed** the ad-hoc `d_iso / 30` column completely.
- **Derived and verified self-consistent 3D two-zone diffusion models** updating local density $n_\odot$, local current $\mathbf{J}_\odot$, and Galactic diffuse $\gamma$-ray sightlines simultaneously (boundary continuity verified to $1.78\times 10^{-15}$):
  1. **Exact $4\times$ Finite-Cocoon Boundary-Cliff Bound**: Proved that inside a finite steady source-centered slow-diffusion cocoon ($D=D_{\rm loc}$ for $r<R_c$, $D=D_{\rm ISM}$ for $r>R_c$), the density drop at $r=R_c$ imposes $\delta_{\min}(R_c)=f_2\frac{12(1-\eta_D^{-1})D_{\rm loc}}{c R_c}$ at $r=\frac{R_c}{2(1-\eta_D^{-1})}$ ($4\times$ tighter than the infinite-medium $3 D_{\rm loc}/(c R_c)$ estimate). For $R_c=1.5\text{ kpc}$ ($f_2=0.35$, $\delta_h=1/3$), $\delta\le 1.6\times 10^{-3}$ requires $D_{\rm loc}\le 5.35\times 10^{28}\text{ cm}^2\text{ s}^{-1}$ ($\eta_D\ge 81.5$; vs. previous naive $2.11\times 10^{29}\text{ cm}^2\text{ s}^{-1}$), closely matching LHAASO's Cygnus Bubble $D_{\rm Cyg}(1.6\text{ PeV})=5.25\times 10^{28}\text{ cm}^2\text{ s}^{-1}$ (`arXiv:2310.10100`).
  2. **Model IIa (Sun-centered local slow-diffusion cavity, $\eta_D=30$)**: A small cavity ($R_b=0.5\text{ kpc}$, dielectric flux avoidance $\frac{3}{1+2\eta_D}$) favors sparse $N_{\rm act}=3\text{--}10$ ($P(\mathrm{BOTH})=0.95\%\to 0.15\%$, $0\%$ for $N_{\rm act}\ge 50$), whereas a large local bubble ($R_b=1.5\text{ kpc}$) **reverses the multiplicity trend** ($P(\mathrm{BOTH})$ rises from $0.65\%$ at $N_{\rm act}=3$ to $5.68\%$ at $N_{\rm act}=100$ as sources fall inside $R_b$ and boost $n_\odot$).
  3. **Model IIb (Universal source-centered cocoons)**: $\eta_D=30$ at $R_c=0.5\text{ kpc}$ yields $0/4{,}000$ for all $N_{\rm act}$ due to the $4\times$ bound; at $D_{\rm loc}=D_{\rm Cyg}$ ($\eta_D=83.1$) and $R_c=1.0\text{ kpc}$, unmasked cocoons add excess disk diffuse $\gamma$-rays $\eta_D R_c/(2H)\approx 8.3$, giving $P(\mathrm{BOTH})=0.40\text{--}2.93\%$ (unmasked) or $0.70\text{--}5.88\%$ (masked) for dilute populations ($N_{\rm act}=3\text{--}20$, filling factor $f_{\rm area}\le 8.9\%$), while $N_{\rm act}\ge 50$ ($f_{\rm area}\ge 22\%$) breaks the dilute-cocoon / B/C regime.
- **Withdrew calling sparse microquasars the "primary/only viable class"**: Reclassified H-rich microquasars, ISM-dominated compact YMSCs, and rare energetic H-rich Type IIn/II$^*$ SNRs as all **conditionally viable**.
- **Conditional wording throughout**: Replaced all "Theorem", "strict", and "no-go" labels with `Constraint 1–4` explicitly conditioned on the assumed transport, spectral, and cross-section models and parameter uncertainties.

---

## Automatic Citation Audit Fix (`arXiv:1811.00313` & Full Verification)

- **Removed erroneous `arXiv:1811.00313`**: That ID belongs to an unrelated computer-vision paper (*Convolutional Recurrent Predictor: Implicit Representation for Multi-target Filtering and Tracking*). Apel et al. (2019, ApJ 870, 91, DOI `10.3847/1538-4357/aaf1ca`) has no arXiv preprint and was not used in the derivation, so it was removed along with other uncited entries (`2305.17030`, `1107.5885`, `1701.07144`, Aguilar et al. 2015 He, Hillas 1984).
- **Verified every remaining arXiv ID** (35 arXiv entries + 2 journal-only DOIs: Aguilar et al. 2015 PRL 114, 171103 and Gould & Schréder 1967 Phys. Rev. 155, 1404) directly against `export.arxiv.org/api/query` and downloaded primary `.tex` sources, adding `astro-ph/0106359` for Ferrière (2001) and aligning arXiv titles verbatim (`1111.6675`, `1603.01227`, `1904.08917`, `2301.08902`, `1008.4330`).
