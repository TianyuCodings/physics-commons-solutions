# Summary of Changes Addressing Reviewer Requests on Issue #11547 (PC-000348)

All three reviewer requests from issue `#11547` have been thoroughly addressed across `SOLUTION.md` and `verify.py`. Every revised and newly added numerical result is reproduced end-to-end by `python3 /workspace/submission/PC-000348/verify.py` (exit code `0`, wall time `58.97 s`).

---

## Request 1: Strictly like-for-like 3D Coulomb vs. 3D Yukawa comparison (withdrawing the apples-to-oranges "+20.3% to +26.0% enhancement" claim)

**Reviewer's point:** The previous `verify.py` compared 3D parabolic Coulomb (with a transverse Jacobian factor) against a 1D axial Yukawa barrier. Putting both on the 1D axial barrier changes the difference to roughly `+29%`, `+16%`, and `-20%` at `1.0`, `1.65`, and `1.95 x 10^14 W/cm^2`, while in the 2D TDSE the sign also depends on the probe; both potentials need the same 3D definition of the barrier time.

**Changes made:**
1. **Withdrew the apples-to-oranges `+20.3% to +26.0%` claim everywhere** (`Result`, `Which open part`, `Derivation`, `Verification`, and the `Comparison with known results` table).
2. **Implemented a strictly like-for-like 3D static parabolic coupled-channel comparison** in `verify.py` (Section 2C) and `SOLUTION.md` (Derivation Sec. 2):
   - Expanding the exact 3D $m=0$ Schrödinger equation in the discrete orthonormal field-confined parabolic transverse basis $\{\chi_{1,m}(\xi)\}$ (eigenvalues $\beta_{1,m}(E,F) > 0$) puts both **3D Coulomb H** ($V_C = -1/r$, exact 1-channel) and **3D Yukawa H** ($V_Y = -1.90831 e^{-r}/r$, 6-channel coupled parabolic with factored coupling $-\frac{Z_Y e^{-\eta/2}}{\eta} C_{mn}$, where **`99.9882%`** of outgoing 3D tunneling flux exits in channel $m=0$) on the **exact same 3D barrier definition** including the 3D transverse zero-point kinetic barrier $+\beta_{1,m}/\eta$ and 3D transverse Jacobian $(1 + \langle\xi\rangle/\eta)$.
   - Under this matched 3D parabolic barrier definition across Sainadh *et al.* intensities ($I = 1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$, $F_{\max} = 0.0525\text{--}0.0807\text{ a.u.}$):
     - **$\tau_{\rm L}^{y,(3D)}$:** $55.08 \to 42.34\text{ as}$ (3D Coulomb; $53.21\text{ as}$ at $1.95\times 10^{14}$) vs. $44.94 \to 33.60\text{ as}$ (3D Yukawa; $42.46\text{ as}$ at $1.95\times 10^{14}$), i.e., **$+22.6\%$ to $+29.7\%$** larger for 3D Coulomb ($+15.5\%$ at $1.00\times 10^{14}$: $61.59$ vs. $53.30\text{ as}$). Physically, both potentials share the 3D transverse Jacobian and repulsive $+\beta_{1,0}/\eta \approx +0.53/\eta$ confinement, so Coulomb's net $-Z_2/\eta \approx -0.46/\eta$ flattens the exit slope ($F_{\rm exit}^{\rm Coul}/F = 0.870 \to 0.777$) whereas Yukawa's unscreened transverse repulsion steepens it ($F_{\rm exit}^{\rm Yuk}/F = 1.087 \to 1.120$).
     - **$\tau_{\rm L}^{z,(3D)}$:** $373.69 \to 196.24\text{ as}$ (3D Coulomb) vs. **$384.47 \to 242.91\text{ as}$** (3D Yukawa) across $1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$ — reversing the previous apples-to-oranges 1D-axial Yukawa ordering because the true 3D Yukawa barrier is thicker ($\eta_2 = 19.42$ vs. $15.62\text{ a.u.}$ at $1.95\times 10^{14}$).
3. **Added an independent full non-adiabatic 6-channel 3D real-space Robin Gamow–Siegert variational verification** (`verify.py` Section 2D, `N_eta = 110`, zero adiabatic approximation, zero complex scaling of the probe) at $I = 1.95\times 10^{14}\text{ W/cm}^2$:
   - On each potential's own 3D outer parabolic barrier (`[6, 15.62]` vs. `[6, 19.42]`): $\tau_{\rm L}^y = 52.23\text{ as}$ (Coulomb) vs. $42.66\text{ as}$ (Yukawa, $+22.4\%$, agreeing with Eq. (10) to $1.8\%$ / $0.47\%$), and $\tau_{\rm L}^z(\Gamma) = 268.10$ vs. $297.32\text{ as}$.
   - On identical fixed 3D radial Gaussians $M_G(r) = \exp(-((r-r_c)/1.5)^2)$ at $r_c = 5.5, 7.5, 9.5\text{ a.u.}$: reports both $\tau_{\rm L}^y$ and $\tau_{\rm L}^z$, and cross-checks $r_c = 5.5$ $\tau_{\rm L}^z$ against converged `Nr=70, Lmax=22` 3D spherical-harmonic complex scaling (`133.58` vs. `133.57 as` Coulomb; `90.60` vs. `90.66 as` Yukawa — fixing the previous `Lmax=12` unconverged `86.22 as` Yukawa value as well).
4. **Added the matched 1D axial diagnostic reproducing the reviewer's check** (`verify.py` Section 2C-bis): putting both on $V(0,0,z) - Fz$ with Stark-shifted $E_r$ gives **`+29.4%` (`1.00e14`), `+15.5%` (`1.65e14`), and `-19.8%` (`1.95e14`)**, with 1D axial Coulomb collapsing over the barrier at $I = 2.65\times 10^{14}$ ($2\sqrt{F} = 0.5159 > |E_c| = 0.5117$) because 1D axial $-1/z - Fz$ omits 3D transverse zero-point kinetic confinement.
5. **Transparently stated pulsed-field and fixed-probe sign dependence:** In both the 2D rotating TDSE (`M_loc` Coul/Yuk $= 0.917$ vs. `M_fixed` $= 2.091$) and the new 3D linearly polarized TDSE (gated $M_{\rm in}$: $56.75$ vs. $55.44\text{ as}$; gated $M_{\rm mid}$: $65.88$ vs. $73.81\text{ as}$; ungated $M_{\rm mid}$: $64.90$ vs. $84.48\text{ as}$; gated $M_{\rm own}$: $158.01$ vs. $164.48\text{ as}$), we explicitly note that the sign of Coulomb minus Yukawa depends on probe geometry and exit-layer alignment, while the universal probe-independent result is that both potentials carry large, nonzero local barrier Larmor weak values even when Yukawa's far-field attoclock offset vanishes.

---

## Request 2: Correct the "67% (1D)" collapse figure and remove the claim that the 3D collapse is sharper

**Reviewer's point:** The 1D output shows the excess falling from `3.000` to `0.330` times $\tau_{\rm L}^y$ within one Airy length, which is an `89%` drop — the same as the roughly `89%` found in 3D.

**Changes made:**
1. Corrected `67% (1D)` to the exact universal 1D Airy value **`89.00%`** (`(3.0000 - 0.3300)/3.0000 = 89.00%`, proved in closed form in Eq. (25) of `SOLUTION.md`) everywhere (`Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison with known results`).
2. Removed the incorrect statement that the 3D collapse is sharper than 1D, replacing it with the accurate comparison showing that 1D (`89.00%`) and 3D parabolic Coulomb (`89.28%–89.72%` across $I = 1.65\text{--}3.90\times 10^{14}\text{ W/cm}^2$) agree within `< 1%` because both are governed locally by the universal Airy exit-layer connection formula.
3. Added explicit assertions in `verify.py` (Sections 1 and 2E) checking both the universal 1D Airy drop (`89.00%`) and `abs(drop_3d - drop_1d) < 1.0%`.

---

## Request 3: Narrow the overarching claim to what was computed (and/or add a 3D pulsed local weak-value calculation)

**Reviewer's point:** The statement that this work "resolves the open theoretical and quantitative-modeling parts" overstates what was computed, because local Larmor times were evaluated in a static field in 3D and in pulsed fields only in 1D and 2D, with no 3D pulsed local weak value obtained.

**Changes made:**
1. **Added a genuine exact unitary 3D pulsed local weak-value and 3D two-component Pauli-TDSE calculation** in `verify.py` (new **Section 7**) and `SOLUTION.md`:
   - Solves the exact 3D axisymmetric ($m=0$) spherical-harmonic TDSE on a stretched finite-volume symmetric tridiagonal radial grid ($N_r = 360, R_{\max} = 120\text{ a.u.}$) with orthogonal Gauss–Legendre DVR ($L_{\max} = 26$) for **exact unsoftened 3D Coulomb H** ($-1/r$) and **exact unsoftened 3D Yukawa H** ($Z_Y = 1.90831, a = 1$) in a linearly polarized 1.5-cycle 770 nm $\cos^4$ pulse at Sainadh's benchmark peak field $F_0 = 0.057084\text{ a.u.}$.
   - Verifies strict unitarity (`Norm = 1.000000000000`), radial/angular convergence (`edge/yld <= 7.3e-4`, `topL/yld <= 4.6e-7`), the exact 3D unit sum rule (`SR_err <= 6.52e-13`), and direct **3D two-component Pauli-TDSE** agreement to $1.9\times 10^{-7}\text{--}1.7\times 10^{-5}\text{ as}$ across both ungated fixed 3D probes and peak-gated 3D parabolic barrier probes.
2. **Narrowed `## Which open part`, `## Result`, and `## Claim` strictly to what was computed:**
   - Removed the sweeping statement *"resolves the open theoretical and quantitative-modeling parts"*.
   - Enumerated precisely the dimensionality and field polarization of every calculation (static 1D & 3D local Larmor weak values; pulsed 1D linearly polarized, 2D rotating elliptical, and 3D linearly polarized axisymmetric TSV == Pauli-TDSE local weak values; 3D pulsed rotating non-SPA SFA and ARM attoclock delays).
   - Explicitly listed **3D pulsed rotating-field (elliptical/circular) local TSV/Pauli-TDSE weak values**, beyond-SAE multielectron/non-dipole effects, and laboratory experimental realization under **"What remains open"**.
