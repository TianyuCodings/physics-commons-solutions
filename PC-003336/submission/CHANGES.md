# Revision Summary (`CHANGES.md`) for PC-003336 (Issue #11913)

This revision addresses every reviewer request on issue `#11913` and corrects all citation title discrepancies flagged by automated checks against arXiv. All revised calculations and assertions are verified by `/workspace/submission/PC-003336/verify.py` (executed cleanly under `python3 -W error` from both `/workspace` and `/workspace/submission/PC-003336`, exit code `0`).

---

## Request 1 — Paramagnetic $\mathrm{UCoGe}$ ($P > P_c$) with $B_{2u}$ and $B_{3u}$ Gap Functions Across All Three Crystal Directions

> *Reviewer request:* "Please redo the paramagnetic UCoGe (P > Pc) comparison with B2u and B3u gap functions instead of an isotropic full gap, since these can have point nodes along the b or a axis; in a test with your solver and a B3u form with nodes on the a axis (two bands, c = 0, RRR = 150), kappa_c/kappa_a was 0.23 against 0.25 for your A state, so the proposed discriminator, the 27.9x factor and the collapse to zero need to be revised for each direction."

### What was wrong previously
- Previously, `SOLUTION.md` (Result 4, Derivation Sec. 1 & 4, Comparison) assumed that crossing $P_c$ maps FM $B_u$ to an isotropic full gap (`BW_full`), claimed a binary $27.9\times$ basal-plane jump at $c=0$ ($\mathrm{RRR}=150$) and collapse to zero for $c > 0$, and considered only the single ratio $\kappa_c/\kappa_{ab}$.

### Revisions made (`SOLUTION.md` Result 4, Derivation Sec. 1, 4, 5, Verification Sec. 4E; `verify.py` Sec. 4E)
1. **Full $D_{2h}$ ($Pnma1'$) paramagnetic gap classification:** Replaced the `BW_full` proxy with all symmetry-allowed odd-parity $D_{2h}$ irreps (Daido, Yoshida, & Yanase `1803.07786` Table II & SM; Sumita et al. `1811.08627`):
   - From FM $A_u$: `Au_full` (`BW_full`), `Au_zf_all` (all 3 zone faces), `B1u_pt` ($c$-axis point nodes), `B1u_hyb` ($\equiv A_{\mathrm{hyb}}$, $c$-axis point nodes + $k_c = \pm\pi/c$ ZF line node, $\epsilon \in \{1.0, 0.2\}$).
   - From FM $B_u$: `B2u_pt` ($b$-axis point nodes, $|\varphi|^2 \propto \hat{k}_c^2 + \epsilon^2\hat{k}_a^2$, $\epsilon \in \{1.0, 0.5, 0.2\}$), `B3u_pt` ($a$-axis point nodes, $|\varphi|^2 \propto \hat{k}_c^2 + \epsilon^2\hat{k}_b^2$, $\epsilon \in \{1.0, 0.5, 0.2\}$), plus nonsymmorphic Norman ZF-line-node variants `B2u_hyb` ($k_b = \pm\pi/b$ line node) and `B3u_hyb` ($k_a = \pm\pi/a$ line node), and accidental-line-node `B_polar`.
   - Aligned the high-resolution composite polar quadrature grid with each irrep's nodal axis via exact crystal-axis permutations (`eval_pm_d2h`) to eliminate azimuthal discretization error at the $a$- and $b$-axis point nodes.
2. **Exact reproduction of the reviewer's benchmark and revision of the discriminator:**
   - Reproduced (2-band, $c=0$, $\mathrm{RRR}=150$): `B3u_pt(1)` gives $\kappa_c/\kappa_a = \mathbf{0.226}$ ($\approx 0.23$) vs `B1u_hyb(1)` $\mathbf{0.252}$ ($\approx 0.25$), and this $\kappa_c/\kappa_a$ collision persists up to $\mathrm{RRR}=2000$ ($0.052$ vs $0.049$); symmetrically, `B2u_pt(1)` collides with `B1u_hyb(1)` in $\kappa_c/\kappa_b$ ($0.226$ vs $0.252$).
   - **Revised discriminator:** Any single ratio fails; measuring the **full 3-axis triad $(\kappa_a, \kappa_b, \kappa_c)$** resolves the collision cleanly:
     - `B1u_hyb(1)`: $(\kappa_c/\kappa_a, \kappa_c/\kappa_b, \kappa_b/\kappa_a) = (0.252, 0.252, 1.000)$.
     - `B3u_pt(1)`: $(0.226, \mathbf{1.000}, \mathbf{0.226})$ ($\kappa_c/\kappa_b$ is $4.0\times$ larger at $\mathrm{RRR}=150$, $20.3\times$ at $\mathrm{RRR}=2000$).
     - `B2u_pt(1)`: $(\mathbf{1.000}, 0.226, \mathbf{4.419})$.
     - `B3u_hyb(1)` / `B2u_hyb(1)`: inverted $c$-axis ratios $(3.963, 1.000, 3.963)$ and $(1.000, 3.963, 0.252)$ (rising to $20.29$ at $\mathrm{RRR}=2000$).
     - Explicitly documented the orthorhombic-anisotropy overlap between `B1u_hyb(0.2)` $(0.601, 0.297, 2.026)$ and `B2u_pt(0.5)` $(0.429, 0.159, 2.706)$ at $\mathrm{RRR}=150$, showing that RRR scaling to $500\text{--}2000$ separates them ($\kappa_b/\kappa_a$ saturates at $2.11\text{--}2.12$ for `B1u_hyb(0.2)` vs diverging to $5.28\text{--}10.96$ for `B2u_pt(0.5)`, with $\kappa_a$ $38.1\times$ smaller in `B2u_pt(0.5)` at $\mathrm{RRR}=2000$).
3. **Direction-by-direction revision of the $27.9\times$ factor ($\mathrm{RRR}=150, c=0$):**
   - Old claim: unconditional "$27.9\times$ collapse of $\kappa_{ab}/\kappa_N$."
   - Revised numbers (`A_hyb / X` along $(a, b, c)$):
     - vs `Au_full` (`BW_full`): $(27.90\times, 27.90\times, 2.88\times)$ [1-band]; $(6.46\times, 6.46\times, 1.63\times)$ [2-band].
     - vs `B3u_pt(1)` ($a$ nodes): $(2.47\times, 26.15\times, 2.70\times)$ [1-band]; $(1.44\times, 6.36\times, 1.61\times)$ [2-band] (swapping $a \leftrightarrow b$ for `B2u_pt(1)`).
     - vs `B3u_pt(0.2)`: $(0.82\times, 1.24\times, 1.74\times)$ [2-band].
     - vs `B3u_hyb(1)` ($k_a$ ZF): $(9.70\times, 1.00\times, 0.10\times)$ [1-band]; $(3.96\times, 1.00\times, 0.25\times)$ [2-band].
4. **Generalization and directional revision of the collapse-to-zero theorem ($c > 0$):**
   - Proved the general exact threshold $\Gamma_{\mathrm{gapless}}(\delta_0) = [\Delta_0(\Gamma_{\mathrm{gapless}})/\langle|\varphi|^{-1}\rangle]\cos^2\delta_0$ for **all** nodeless and linear point-node states ($\langle|\varphi|^{-1}\rangle = \pi/\sqrt{6} = 1.282550$ for isotropic point nodes, giving $\Gamma_{\mathrm{gapless}}/\Gamma_{Nc} = 0.0815, 0.2490, 0.5174, 0.7087, 0.8066$ at $c = 0.25, 0.5, 1.0, 2.0, \infty$, lower than `BW_full`'s $0.1092, 0.3219, 0.6312, 0.8242, 0.9118$).
   - Revised the 2-band $\mathrm{RRR}=150$ collapse sequence ($\Gamma_1/\Gamma_{Nc} = 0.0444, \Gamma_2/\Gamma_{Nc} = 0.2222$): Band 1 collapses at $c=0.25$ while Band 2 stays finite; **both** bands of `B2u_pt(1)`, `B3u_pt(1)`, and `B2u_pt(0.5)` collapse strictly to $0$ in all three axes by $c=0.50$ (and `B3u_pt(0.2)` by $c=1.00$), whereas `B1u_hyb` retains finite universal $\kappa_a = \kappa_b = 0.0322$ ($c=0.50$) and $0.0315$ ($c=1.00$) while $\kappa_c \to 0$; conversely, ZF-nodal `B2u_hyb` (`B3u_hyb`) does NOT collapse along $(a, c)$ ($(b, c)$) for any $c$, retaining universal $\kappa_c = 0.0322\text{--}0.0315$ while $\kappa_b$ ($\kappa_a$) collapses.

---

## Request 2 — Vortex Scattering Term $\Gamma_v = E_{D0}/\pi$ Sensitivity & Five-Crystal Taupin Audit

> *Reviewer request:* "Please derive or justify the added vortex scattering term Gamma_v = E_D0/pi, or show how the results depend on it: setting it to zero in verify.py changes the ambient UCoGe A/B ratio at RRR = 2000 from 1.19 to 0.49 and the URhGe values at RRR = 1000 from 0.152 and 0.155 to 0.054 and 0.133, so the claims that these cannot be separated do not currently follow (please also state that the two-band model misses three of the five Taupin crystals, not only one)."

### What was wrong previously
- Previously, `verify.py` hardcoded an unparameterized isotropic vortex scattering rate $\Gamma_v = E_{D0}/\pi$ ($\alpha_v = 1$) without deriving it or testing sensitivity, leading to overstated unconditional non-separability claims for ambient FM $\mathrm{UCoGe}$ ("ambient-pressure non-identifiability theorem") and $\mathrm{URhGe}$ $c/a$.
- Previously, `SOLUTION.md` highlighted only $S^c_{110}$ as missed by the 2-band model while omitting the clear misses on $S^a_{65}$ and $S^b_{150}$.

### Revisions made (`SOLUTION.md` Result 2–4, Derivation Sec. 2 & 5, Verification Sec. 2, 3, 4B, 4D; `verify.py` Sec. 0, 2, 3, 4B, 4D)
1. **Literature grounding and full parameterization of $\Gamma_v$ + Exact Microscopic BPT:**
   - Documented the physical status of all three regimes: (i) $\alpha_v = 0$ (pure Kübert–Hirschfeld Doppler shift `cond-mat/9801105`, consistent with periodic-lattice Bloch bands in Franz–Vafek `cond-mat/0107521`); (ii) phenomenological disordered-vortex Matthiessen rate $\Gamma_v = \alpha_v E_{D0}/\pi$ ($\ell_v = (\pi/\alpha_v)R_v$, Franz 1999); and (iii) **exact microscopic BPT Andreev vortex-lattice transport** (Vekhter & Houghton `cond-mat/9904077` Eq. (kernel); Vorontsov & Vekhter `cond-mat/0702226` Eq. (eq:tauH)), whose scattering rate scales as $|\varphi(\hat{\mathbf{k}})|^2$ (vanishing at gap nodes) and reduces to Graf Eq. (43) as $b \to 0$.
2. **Full $\alpha_v \in \{0.0, 0.25, 0.50, 1.00, 2.00\}$ + Exact BPT sensitivity and withdrawal of overclaimed non-separability:**
   - **Ambient FM $\mathrm{UCoGe}$ ($\mathrm{RRR}=2000, c=0$):** Reproduced the exact change from $1.188$ ($\alpha_v=1$: $0.233$ vs $0.196$) to **$0.486$** ($\alpha_v=0$: $0.080$ vs $0.165$, a $2.06\times$ separation with reversed sign!), with $0.708$ ($\alpha_v=0.25$), $0.926$ ($\alpha_v=0.50$), $1.290$ ($\alpha_v=2.00$), and **$0.805$** ($0.038$ vs $0.047$) under Exact BPT ($0.987$ at $\mathrm{RRR}=500$). **Withdrew** the unconditional "ambient-pressure non-identifiability theorem," replacing it with the accurate statement that ambient $c/ab$ separation exists at $\alpha_v = 0$ ($2.06\times$ at $\mathrm{RRR}=2000$) but is model-dependent and reverses ordering across $\alpha_v \in [0, 1]$ (whereas $P > P_c$ sets $B_{\mathrm{int}} = 0 \Rightarrow \Gamma_v \equiv 0$).
   - **Ambient $\mathrm{URhGe}$ ($\mathrm{RRR}=1000, c=0$):** Reproduced the exact change from $0.152$ vs $0.155$ ($\alpha_v=1$, ratio $0.98$) to **$0.054$ vs $0.133$** ($\alpha_v=0$, ratio $0.40$, $2.46\times$ separation!), with $0.067$ vs $0.131$ ($\alpha_v=0.25$), $0.091$ vs $0.133$ ($\alpha_v=0.50$), $0.290$ vs $0.240$ ($\alpha_v=2.00$), and **$0.017$ vs $0.024$** (Exact BPT, ratio $0.69$). **Withdrew** the unconditional claim that $c/a$ pins $A_{\mathrm{hyb}}(1)$ and $B_u$ together, while verifying that in-plane $r_{ba}$ at $\mathrm{RRR}=120$ stays robustly separated ($1.89\text{--}2.39$ for $A_{\mathrm{hyb}}(0.1)$ and $4.77\text{--}12.40$ for $A_{\mathrm{aniso}}(0.1)$ vs $1.000$ for $B_u$) across all $\alpha_v$ and BPT.
   - **$\mathrm{UGe_2}$ FM1 ($1.30\ \mathrm{GPa}$, $\Gamma/\Gamma_c = 0.12$):** Verified that $r_a(A_{\mathrm{iso}})/r_a(B_u)$ remains robustly separated across every model ($22.3\times$ at $\alpha_v=0$, $11.8\times$ at $\alpha_v=1$, $6.6\times$ at $\alpha_v=2$, $25.9\times$ BPT at $c=0$; $7.1\times\text{--}37.7\times$ at $c=5$).
3. **Honest audit of all five Taupin et al. $\mathrm{UCoGe}$ crystals (`SOLUTION.md` Result 4, Derivation Sec. 5, Verification Sec. 4B; `verify.py` Sec. 4B):**
   - Explicitly tabulated all five crystals across $\alpha_v \in \{0.0, 0.5, 1.0\}$ and Exact BPT, and stated plainly that at $\alpha_v = 1.0$ the uniform two-band model ($w_2 = 0.40$) matches only **two of the five** crystals ($S^c_{16}$ and $S^c_{47}$) and **misses three of the five**: $S^a_{65}$ ($0.202/0.220$ vs $0.31\pm 0.03$), $S^c_{110}$ ($0.067/0.062$ vs $0.25\pm 0.03$), and $S^b_{150}$ ($0.056/0.078$ vs $0.12\pm 0.03$). At $\alpha_v = 0$ / BPT, $B_u$ moves within error bars of $S^a_{65}$ ($0.325/0.344$) and $S^b_{150}$ ($0.132/0.160$), whereas $A_{\mathrm{hyb}}$ still misses $S^a_{65}, S^c_{110}, S^b_{150}$ at $\alpha_v=0$, and all models underpredict $S^c_{110}$ by $3.7\times$–$4.2\times$.

---

## Request 3 — Angle-Resolved Specific Heat $C(\theta)$

> *Reviewer request:* "Please either add the calculation behind the statement that angle-resolved specific heat C(theta) cannot separate the A and B states, which we could not find in the write-up or in verify.py, or remove that claim."

### What was wrong previously
- Previously, `SOLUTION.md` (`## Which open part`, line 29) claimed that angle-resolved $C(\theta)$ fails to separate $A$ and $B$ without any derivation in `SOLUTION.md` or calculation in `verify.py`.

### Revisions made (`SOLUTION.md` Result 6, Derivation Sec. 6, Verification Sec. 6; `verify.py` Sec. 6)
- Added a full, self-consistent 3D Abrikosov-cell + SCTMA rotated-field calculation (`dos_rotated_field` in `verify.py` Sec. 6) for arbitrary field angle $(\theta_H, \phi_H)$, together with Nakamura et al.'s (`2207.07266`) thermodynamic Maxwell normal-state Ising term $\Delta\gamma_N(H_z)/\gamma_N = -2M_0 H_z / (T_C^2 \gamma_N)$ and Vorontsov–Vekhter (`cond-mat/0702225`, `0803.0583`) finite-$T$ inversion context:
  - **Maxwell Ising background:** $-15.7\%$ ($-8.94\,\mathrm{mJ\,mol^{-1}K^{-2}}$ at $H_c = 0.10\ \mathrm{T}$ in $\mathrm{UCoGe}$), $-6.2\%$ ($H_c = 0.20\ \mathrm{T}$ in $\mathrm{URhGe}$), $-3.9\%$ ($H_a = 0.30\ \mathrm{T}$ in $\mathrm{UGe_2}$ FM1).
  - **Clean constant-$b = 0.10$ polar scan:** `A_iso` ($+93.3\%$) and `A_an(0.2)` ($+78.0\%$) have opposite sign to `B_polar` ($-59.9\%$), whereas nonsymmorphic `A_hyb(1)` ($-28.0\%$) shares the **same negative sign** as `B_polar`.
  - **Disordered FM polar scans (constant-$b$ vs fixed $H_{\mathrm{ext}}$):** In $\mathrm{URhGe}$, `A_hyb(1)` ($-5.3\%$ const-$b$, $-18.2\%$ fixed-$H$) and `B_polar` ($-21.6\%$, $-33.7\%$) have the same sign, and fixed-$H$ $H_{c2}$ anisotropy flips even `A_iso` to $-2.7\%$. In 2-band FM $\mathrm{UCoGe}$ at fixed $H=0.20\ \mathrm{T}$ ($H_{c2}^b/H_{c2}^c = 20$), all three collapse to $-43.0\%$ to $-44.8\%$. In symmorphic $\mathrm{UGe_2}$ FM1 at fixed $H=0.30\ \mathrm{T}$ ($c=0$), all three are negative (`A_iso` $-8.6\%$, `A_an(0.2)` $-2.5\%$, `B_polar` $-22.5\%$); we **honestly note** that a background-subtracted constant-$b$ polar scan in $\mathrm{UGe_2}$ FM1 does preserve opposite signs (`A_iso` $+8.0\%$ at $c=0$, $+96.8\%$ at $c=2$ vs `B_polar` $-13.2\%$, $-51.6\%$), subject to Vorontsov–Vekhter finite-$T$ inversion above $T \sim 0.2\,T_{\mathrm{SC}}$.
  - **Azimuthal $ab$-plane scans:** Strictly $0.0000$ for all axisymmetric FM states (`A_iso`, `A_hyb(1)`, `B_polar`); in SIV-free PM $\mathrm{UCoGe}$ ($b_1=0.02, b_2=0.50$), `B3u_pt`/`B2u_pt` give only $\pm 4.2\%$ vs $0\%$ for `B1u_hyb(1)`.

---

## Additional Fixes (Citations & Terminology)
- Corrected all arXiv citation titles against the official arXiv records (`1311.5468`, `1910.10396`, `2207.07266`, `1405.0817`, `cond-mat/0306471`, `cond-mat/0412311`, `cond-mat/0508731`, `1007.1344`), corrected the author list of `2207.07266`, and added primary opened sources for vortex transport (`cond-mat/9801105`, `cond-mat/9708221`, `cond-mat/9904077`, `cond-mat/0107521`, `cond-mat/0702226`), angle-resolved specific heat (`cond-mat/9809302`, `cond-mat/0702225`, `0803.0583`), and $\mathrm{UCoGe}$ phase diagram (`1611.08440`).
- Removed overstated phrasing ("first-principles", "ambient-pressure non-identifiability theorem", "definitive", unconditional "proving").
