# Summary of Revisions for PC-006809 (Issue #11974 — Revision Round 2)

This document addresses each of the three numbered reviewer requests from Comment 4 (`<!-- pc-intake:revision-2 -->`) on GitHub Issue #11974.

---

## Reviewer Request 1
> *Please finish removing the momentum-heralded result: the issue's "Which open part" text still claims a constructive 3.0–4.3x gain via momentum-heralded multi-pass TEM, the comparison table under "Earlier submissions this builds on" still lists 32.95 (3.00x), and PC-006809/README.md in the pinned materials still gives 32.95, 47.02 and 61.66 and a heralded results column. Updating these to match the revised submission/SOLUTION.md (or clearly marking the README as superseded) would settle it.*

### Resolution
We audited Issue #11974 (title, full body, and pinned materials at commit `65e532afed29ffe969d04b4f3ffd57a139abaeaf/PC-006809/README.md`) and confirmed all three stale Round-0 locations identified by the reviewer:
1. **`submission/PC-006809/SOLUTION.md`:** Confirmed **zero** remaining claims or values from the removed momentum-heralded protocol (`32.95`, `38.60`, `47.02`, `61.66`, `3.0–4.3x`, `3.0–5.6x`, `4.6–8.7x`, `Herald-MP`) anywhere in the title, `## Result`, `## Which open part`, `## Derivation`, `## Verification`, or `## Comparison with known results`.
2. **New superseding `submission/PC-006809/README.md`:** Added a clean, updated `README.md` in the submission directory that explicitly declares it **supersedes** the earlier pinned `PC-006809/README.md` (commit `65e532a`), contains zero heralded claims/numbers/columns, and matches the revised `SOLUTION.md` and `verify.py` verbatim.
3. **GitHub Issue #11974 sync instructions upon re-submission (for the maintainer/submission harness):** When posting Revision Round 2, please sync **all** sections of Issue #11974 (not only `### Result` and `### Materials`):
   - **Replace Issue Title** with the revised title from `SOLUTION.md` (see Request 2 below):
     `[PC-6809] Solution: Quantum-comb bound excludes single-copy 3 Å cryo-EM of a 100 kDa protein in vitrified ice slabs; passive recorded-inelastic single-frequency QFI reaches 1.95× Koppell at 3 Å (not simultaneously attained; k-independent readout 1.12–1.91×)`
   - **Replace `### Which open part does this address?`** with the updated `## Which open part` section of `submission/PC-006809/SOLUTION.md` (removing `3.0–4.3x via momentum-heralded multi-pass TEM` and the truncated last bullet).
   - **Replace `### Earlier submissions this builds on`** (the comparison table and "What is new beyond published literature") with `## Comparison with known results` from `submission/PC-006809/SOLUTION.md` (removing the `Heralded m-pass recorded inelastic | 32.95 (3.00x Koppell)` row).
   - **Replace `### Result`** with `## Result` from `submission/PC-006809/SOLUTION.md`.
   - **Overwrite pinned `PC-006809/README.md`** with `submission/PC-006809/README.md` (or replace the pinned README at the top of the problem directory so no stale Round-0 `README.md` remains).

---

## Reviewer Request 2
> *Please either exhibit one measurement, independent of the wavevector k, that attains the passive values M = 21.40–43.39 for all Fourier components at once, or state in the title, Result and Section A.5 that these are single-frequency quantum Fisher information values and not a demonstrated gain for an unknown specimen. Section A.5 says the saturating measurement is the eigenbasis of the k-dependent SLD, and the only k-independent readout given there reaches 11.55 at 3 Å (1.05x Koppell), not 1.95x.*

### Resolution
We proved that **no single-electron $\mathbf{k}$-independent measurement (optical or non-optical) can simultaneously attain $M_{\mathrm{pass}}^{\mathrm{SLD}} = 21.40\text{--}43.39$ across all Fourier components**, explicitly updated the **title, Result, Which open part, Section A.5, Verification, Comparison, and README** to state clearly that $M = 21.40\text{--}43.39$ are **single-frequency SLD quantum Fisher information values and NOT a demonstrated simultaneous imaging gain for an unknown specimen**, and exhibited explicit **strictly $\mathbf{k}$-independent** broadband readouts (one fixed $m$, one fixed isotropic optical filter, verified strictly diagonal multi-parameter CFIM) quantifying what IS simultaneously attained:

1. **Proof of single-electron multi-parameter quantum incompatibility (Section A.5 & `verify.py` Part 2):**
   - Because inelastic scattering gives $P_m(\mathbf{p}) > 0$ for all $\mathbf{p}$, the passive $m$-pass output state $\rho_m(0) = \sum_{\mathbf{p}} P_m(\mathbf{p})|\mathbf{p}\rangle\langle\mathbf{p}|$ is **strictly full-rank**. By Braunstein & Caves (1994), simultaneous single-copy saturation of two parameters $a, b$ by one POVM $\{M_y\}$ requires $M_y^{1/2} L_a \rho_m^{1/2} = c_{y,a} M_y^{1/2}\rho_m^{1/2}$, and canceling the invertible $\rho_m^{1/2}$ forces the operator identity $[L_a, L_b] = 0$.
   - Computing the exact SLD operators $\langle\mathbf{p}+\mathbf{k}|L_{a_{\mathbf{k}}}|\mathbf{p}\rangle = i m f_{\mathbf{k}}(\mathbf{p})$ and $\langle\mathbf{p}+\mathbf{k}|L_{b_{\mathbf{k}}}|\mathbf{p}\rangle = m f_{\mathbf{k}}(\mathbf{p})$ ($f_{\mathbf{k}}(\mathbf{p}) = [P_m(\mathbf{p})-P_m(\mathbf{p}+\mathbf{k})]/[P_m(\mathbf{p})+P_m(\mathbf{p}+\mathbf{k})]$) proves $[L_{a_{\mathbf{k}}}, L_{b_{\mathbf{k}}}] \neq 0$ (even for $\cos$ and $\sin$ of a single wavevector $\mathbf{k}$!) and $[L_{a_{\mathbf{k}_1}}, L_{a_{\mathbf{k}_2}}] \neq 0$ (for distinct $\mathbf{k}_1 \neq \pm\mathbf{k}_2$).
   - Verified directly in `verify.py` Part 2 on a full-rank $M=8$ ring ($\min P_m = 0.0126$): $\|[L_{\cos 1}, L_{\sin 1}]\|_F = 93.14$, $\|[L_{\cos 1}, L_{\cos 2}]\|_F = 190.96$, and exact-gradient Stinespring rank-1 POVM optimization over all arbitrary single-copy POVMs yields $\overline{F_{\mathrm{cl}}/F_Q} = 1.0000$ (1 mode), $0.9545$ ($\cos+\sin$ at $k=1$), $0.9387$ ($\cos$ at $k=1,2$), and only **$0.7236$** across all 7 real Fourier modes. (We also note the exact Holevo nuance: the Uhlmann curvature $\mathrm{Im}\,\mathrm{Tr}(\rho_m [L_a, L_b]) = 0$ vanishes by $P_m(-\mathbf{p}) = P_m(\mathbf{p})$ symmetry, so at fixed $m$, $M_{\mathrm{pass}}^{\mathrm{SLD}}(m,\mathbf{k})$ could only be approached asymptotically via collective entangled measurements on $N \to \infty$ output electrons—not any single-electron readout—while $m_{\mathrm{opt}}(d) = 58, 70, 88, 116$ itself varies with $|\mathbf{k}|$.)
2. **Analytical $L^1$ ceiling on any single-channel lossless Fourier phase plate (even $\mathbf{k}$-tuned):**
   - Proved and verified (2D $6\times 6$ brute-force check, max off-diagonal $= 3.05\times 10^{-14}$, formula error $= 7.11\times 10^{-15}$) that any inversion-symmetric Fourier filter $T(\mathbf{p}) = A(\mathbf{p}) e^{i\chi(\mathbf{p})}$ followed by real-space intensity detection produces a **strictly diagonal multi-parameter CFIM** across all $\mathbf{k}$ and both $(\cos,\sin)$ quadratures with $M_{\mathrm{cl}} = \frac{m}{4} W(\mathbf{k})^2 / B$.
   - For any pure phase plate ($A=1$), $M_{\mathrm{cl}}(\chi; m, \mathbf{k}) \le \frac{m}{4}\|P_m - P_m(\cdot+\mathbf{k})\|_1^2$, which peaks at **$17.25, 21.10, 26.83, 36.43$** at $d = 3.0, 2.5, 2.0, 1.5\text{ \AA}$—strictly below $21.40, 25.77, 32.33, 43.39$ even for a phase plate tuned to a single known $\mathbf{k}$.
3. **Explicit strictly $\mathbf{k}$-independent broadband readouts (ONE fixed $m$, ONE fixed isotropic optical element, diagonal CFIM across all $\mathbf{k}$ simultaneously):**

| Passive Readout ($20\text{ nm}$ ice + $6.17\text{ nm}$ prot, $300\text{ keV}$, $M_{\mathrm{Kopp}} = 10.97$) | $d = 6.0\text{ \AA}$ | $d = 4.0\text{ \AA}$ | $d = 3.0\text{ \AA}$ | $d = 2.5\text{ \AA}$ | $d = 2.0\text{ \AA}$ | $d = 1.5\text{ \AA}$ | Strictly $\mathbf{k}$-independent? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Fixed step ZPC + aperture** ($m=32, p_{\mathrm{pp}}=1.5, p_{\mathrm{ap}}=5.0\text{ \AA}^{-1}$) | $0.22$ | $6.86$ | **$11.05$ ($1.01\times$)** | **$12.69$ ($1.16\times$)** | **$13.78$ ($1.26\times$)** | **$12.67$ ($1.15\times$)** | **Yes** (1 fixed $m$, 1 fixed optic, diagonal CFIM) |
| **Fixed lossless radial $\chi(\|\mathbf{p}\|)$** ($m=44, A=1$, no aperture) | $0.81$ | $5.39$ | **$12.25$ ($1.12\times$)** | **$16.56$ ($1.51\times$)** | **$20.69$ ($1.89\times$)** | **$20.92$ ($1.91\times$)** | **Yes** (1 fixed $m$, 1 fixed optic, diagonal CFIM) |
| Previous Revision-1 step ZPC + aperture ($r_{\mathrm{pp}}=0.65k, r_{\mathrm{ap}}=1.70k$, opt $m$) | — | — | $11.55$ ($1.05\times$) | $13.58$ ($1.24\times$) | $16.68$ ($1.52\times$) | $22.18$ ($2.02\times$) | Orientation-independent only (**$|\mathbf{k}|$-tuned**) |
| Analytical $L^1$ pure-phase-plate ceiling $\max_m \frac{m}{4}\|P_m - P_m(\cdot+\mathbf{k})\|_1^2$ | — | — | $17.25$ ($m=51$) | $21.10$ ($m=63$) | $26.83$ ($m=79$) | $36.43$ ($m=104$) | Upper bound (even for $\mathbf{k}$-tuned pure phase plate) |
| Fixed-$m=58$ single-frequency SLD QFI | $11.14$ | $16.98$ | $21.40$ ($1.95\times$) | $25.36$ ($2.31\times$) | $30.13$ ($2.75\times$) | $36.07$ ($3.29\times$) | **No** (single-frequency QFI; not 1-$e^-$ POVM) |
| Per-$d$ optimal-$m$ single-frequency SLD QFI ($m=58,70,88,116$) | — | — | **$21.40$ ($1.95\times$)** | **$25.77$ ($2.35\times$)** | **$32.33$ ($2.95\times$)** | **$43.39$ ($3.96\times$)** | **No** (single-frequency QFI; not 1-$e^-$ POVM) |

---

## Reviewer Request 3
> *Please correct the statement in Part B item 3 that the Lenz model agrees within about 15%: your Part 3 table gives f_H = 0.124 (Lenz) against 0.145–0.159 at 3 Å and 0.069 against 0.083–0.095 at 2 Å. Please also report the B = 0 exclusions with the Lenz kernel, since scaling by about 1.22 appears to lift the 3 Å values for the 20 nm ±60° slab (0.28) and the spherical droplet (0.32) above the 1/3 threshold, and qualify the "all slabs t ≥ 20 nm" claim if so.*

### Resolution
1. **Corrected the erroneous "~15%" agreement claim in Part B item 3, Result, and `verify.py` Part 3:**
   - Replaced "agrees within $\sim 15\%$" with the exact systematic fractional differences of the Lenz (1954) atomic model ($a = 0.47\text{ \AA}, E_{\mathrm{eff}} = 21.4\text{ eV}$) relative to the energy-resolved Extended-Drude ELF:
     - $d = 3.0\text{ \AA}$: $f_H = 0.1242$ (Lenz) vs. $0.1448$ (Ice) / $0.1590$ (Protein) $\implies$ **$-14.2\%$ to $-21.9\%$** (ELF is $1.166\text{--}1.280\times$ higher);
     - $d = 2.5\text{ \AA}$: $0.0968$ vs. $0.1150$ / $0.1281$ $\implies$ **$-15.8\%$ to $-24.4\%$** ($1.188\text{--}1.323\times$);
     - $d = 2.0\text{ \AA}$: $0.0691$ vs. $0.0833$ / $0.0949$ $\implies$ **$-17.0\%$ to $-27.2\%$** ($1.205\text{--}1.373\times$);
     - $d = 1.5\text{ \AA}$: $0.0427$ vs. $0.0508$ / $0.0602$ $\implies$ **$-16.0\%$ to $-29.2\%$** ($1.191\text{--}1.413\times$);
     - $d = 1.0\text{ \AA}$: $0.0201$ vs. $0.0216$ / $0.0280$ $\implies$ **$-6.8\%$ to $-28.1\%$** ($1.074\text{--}1.391\times$).
   - Explained the physical origin: the single-energy Lenz model omits Bethe-ridge dispersion and C/N/O K-shell core excitations, shifting scattering weight away from larger $q$ and thereby lowering $f_H(k)$.
2. **Computed and reported ALL $B = 0$ and $B = 10\text{ \AA}^2$ exclusions with the Lenz kernel (and exact threshold ice thicknesses $t_*$) in `verify.py` Parts 5–7, `SOLUTION.md`, and `README.md`:**
   - The reviewer's estimate was spot-on: at $B = 0, d = 3.0\text{ \AA}$, the Lenz kernel scales $\mathrm{SNR}_{\mathrm{3D}}^{\mathrm{UB}}$ by $1.21\text{--}1.22\times$ and **does** lift the two non-isotropic $20\text{ nm}$ geometries above the $1/3$ ($\mathrm{FSC}_{1/2} = 0.143$) threshold:
     - *$30\text{ nm}$ flat slab + $10\text{ nm}$ prot ($300\text{ keV}$, iso tilt):* $B=0, 3.0\text{ \AA}$: $0.1243$ (ELF) / **$0.1506$ (Lenz, $\mathrm{FSC} \le 0.070$)** — strictly excluded under both.
     - *$20\text{ nm}$ flat slab + $100\text{ kDa}$ prot ($300\text{ keV}$, iso tilt):* $B=0, 3.0\text{ \AA}$: $0.1833$ (ELF) / **$0.2212$ (Lenz, $\mathrm{FSC} \le 0.100$)** — strictly excluded under both! Threshold slab thickness: $t_*(\mathrm{ELF}) = \mathbf{8.57\text{ nm}}$, $t_*(\mathrm{Lenz}) = \mathbf{11.62\text{ nm}}$ (both well below $20\text{ nm}$).
     - *$20\text{ nm}$ flat slab ($\pm 60^\circ$ tilt, ignoring missing wedge):* $B=0, 3.0\text{ \AA}$: $0.2795$ (ELF, $\mathrm{FSC} \le 0.123$) vs. **$0.3398$ (Lenz, $\mathrm{FSC} \le 0.145 > 0.143$, threshold $t_*(\mathrm{Lenz}) = 20.51\text{ nm}$ vs. $15.62\text{ nm}$ ELF)**! At $B = 10\text{ \AA}^2$ ($0.1950$, $t_* = 9.31\text{ nm}$) or at $d \le 2.5\text{ \AA}$ even for $B = 0$ ($0.2567$), both kernels remain strictly $< 1/3$.
     - *$20\text{ nm}$ spherical droplet (zero $1/\cos\theta$ penalty):* $B=0, 3.0\text{ \AA}$: $0.3225$ (ELF, $\mathrm{FSC} \le 0.139$) vs. **$0.3941$ (Lenz, $\mathrm{FSC} \le 0.165 > 0.143$, threshold diameter $t_*(\mathrm{Lenz}) = 24.97\text{ nm}$ vs. $19.08\text{ nm}$ ELF)**! At $B = 10\text{ \AA}^2$ ($0.2261$, $t_* = 11.39\text{ nm}$) or $d \le 2.5\text{ \AA}$ even for $B = 0$ ($0.2977$), both kernels remain strictly $< 1/3$.
     - *Secondary cross-checks under Lenz:* $20\text{ nm}$ isotropic slab at $100\text{ keV}$ ($0.1713 < 1/3$ at $B=0, 3.0\text{ \AA}$), single-atom oracle SNR in $20\text{ nm}$ isotropic slab ($1.35$ at $B=0$ / $1.15$ at $B=10$, strictly $< 3$), bare-protein $\mathrm{FSC}_{1/2} = 0.50$ ceiling ($t_p \le 2.51\text{ nm}$ at $B=0$), and $100\text{ keV}$ vs. $300\text{ keV}$ energy-optimum reversal ($0.761$, $300\text{ keV}$ wins by $1.31\times$) are all confirmed and reported in `verify.py` and `SOLUTION.md`.
3. **Qualified the "all slabs $t \ge 20\text{ nm}$" claim everywhere (`Result`, `Which open part`, `Part B`, `Comparison`, and `README.md`):**
   - Explicitly scoped the kernel-independent exclusion to **all vitrified ice slabs $t \ge 20\text{ nm}$ under isotropic 3D tilt tomography** (even at $B = 0$, $t_* = 8.57\text{ nm}$ ELF / $11.62\text{ nm}$ Lenz), **all $t \ge 20\text{ nm}$ geometries at cryogenic disorder $B = 10\text{ \AA}^2$**, and **all $t \ge 20\text{ nm}$ geometries at $d \le 2.5\text{ \AA}$ even for $B = 0$**—while transparently reporting the model-sensitive $B = 0, d = 3.0\text{ \AA}$ boundary in idealized $\pm 60^\circ$ missing-wedge-free slabs ($t_*(\mathrm{Lenz}) = 20.51\text{ nm}$) and spherical droplets ($t_*(\mathrm{Lenz}) = 24.97\text{ nm}$).

---

## Verification

Running `python3 -W error verify.py` exits with code `0` and zero warnings in `21.74 s`, passing all published benchmark checks, exact finite-dimensional theorem assertions, multi-parameter SLD incompatibility and radial-filter CFIM tests (including zero absorbed-outcome Fisher derivative), strictly $\mathbf{k}$-independent broadband readout evaluations (including unseen intermediate-wavelength and $45^\circ$ isotropy checks), physical intracavity aperture audits, and dual-kernel (Extended-Drude ELF & Lenz 1954) 3D exclusion and threshold-thickness assertions.
