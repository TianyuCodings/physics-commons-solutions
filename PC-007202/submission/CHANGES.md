# Revision Changes for PC-007202 (Issue #13050)

This revision addresses all three reviewer requests on Issue #13050 (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py`, and verifies all results end-to-end (`python3 verify.py` from `/tmp`, exit code `0`, wall time `142.7 s` unloaded on 10 workers).

---

## Request 1: Fix Pairing Sign Conventions in Section 1, Eqs. (1)–(9), and Theorem 1A Proof

**Reviewer request:**
> Please fix the sign of the pairing terms: with your R and H in Section 1, Eq. (1) should give Δκ† − κΔ† in the ρ equation (or, in the convention Δ = −gν used by verify.py, Δ(2n − 1) rather than Δ(1 − 2n) in the κ equations). As printed, the two terms in the proof of Theorem 1A add to 2Δ(1 − n_a − n_b) instead of cancelling, so Eqs. (1)–(9) and the proof need to be made consistent with the code.

**Changes made:**
- **Unified sign convention throughout `SOLUTION.md` and `verify.py`:** Adopted the positive-gap convention $\Delta = -g\nu = -\delta E/\delta\kappa^*$ ($g < 0$, matching Ebata et al. 2010 [`arXiv:1007.0785`], Simenel 2025 [`arXiv:2506.04261`], Zhang et al. 2026 [`arXiv:2601.13667`], and `verify.py`), and explicitly noted the opposite-sign convention of Scamps et al. 2012 [`arXiv:1202.2681`].
- **Old vs. New equations in `SOLUTION.md`:**
  - **Single-block variational derivatives & generalized Hamiltonian $\mathcal{H}$:** Explicitly wrote $h_{\mu\nu} = \frac{1}{2}\delta E/\delta\rho_{\nu\mu}$ ($= \delta E/\delta\rho^{\text{full}}_{\nu\mu}$) and $\Delta_{\mu\nu} = -\delta E/\delta\kappa^*_{\mu\nu}$ consistent with $\delta E = 2\operatorname{Tr}(h\,\delta\rho) - 2\operatorname{Re}\operatorname{Tr}(\Delta^\dagger\delta\kappa)$, and changed $\mathcal{H}$ from $\begin{pmatrix}h & \Delta \\ \Delta^\dagger & -h^*\end{pmatrix}$ to $\mathcal{H} = \begin{pmatrix}h & -\Delta \\ -\Delta^\dagger & -h^*\end{pmatrix}$, so $i\hbar\dot{\mathcal{R}} = [\mathcal{H}, \mathcal{R}]$ directly produces both equations in Eq. (1) without sign conflict.
  - **Eq. (1) ($\dot\kappa$ equation):** Changed from $i\hbar\dot\kappa = h\kappa + \kappa h^* + \Delta(I - \rho^*) - \rho\Delta$ to $i\hbar\dot\kappa = h\kappa + \kappa h^* + \rho\Delta + \Delta\rho^* - \Delta = h\kappa + \kappa h^* + \rho\Delta - \Delta(I - \rho^*)$, matching `_rhokap_rhs` in `verify.py`.
  - **Eq. (3) (canonical diagonal $\dot\kappa_a$):** Changed $\Delta_{aa}(1 - 2n_a)$ to $\Delta_{aa}(2n_a - 1)$.
  - **Eq. (5) (canonical off-diagonal compatibility):** Changed from $0 = (h_{ab} - G_{ab})\kappa_b + \kappa_a(h_{ba}^* - G_{ba}^*) + \Delta_{ab}(1 - n_a - n_b)$ to $0 = (h_{ab} - G_{ab})\kappa_b + \kappa_a(h_{ba} - G_{ba}) + \Delta_{ab}(n_a + n_b - 1)$ (also fixing the conjugate typo $h_{ba}^* - G_{ba}^* \to h_{ba} - G_{ba} = h_{ab}^* - G_{ab}^*$ needed for complex $\kappa_a, \kappa_b$).
  - **Eq. (6) (Cb-TDHFB):** Changed $\Delta_a(1 - 2n_a)$ to $\Delta_a(2n_a - 1)$, consistent with $i\hbar\dot u_a = \eta_a u_a + \Delta_a v_a^*$ and $i\hbar\dot v_a^* = \Delta_a^* u_a - \eta_a v_a^*$ (`_exact_2x2_uv` in `verify.py`) and matching Ebata et al. 2010 Eqs. (23), (27), (29) and Zhang et al. 2026 Eq. (7).
  - **Theorem 1A proof:** Now evaluates $-\delta G_{ab}\kappa_b - \kappa_a\delta G_{ab}^* + \Delta_{ab}(n_a + n_b - 1) = \Delta_{ab}(1 - n_a - n_b) + \Delta_{ab}(n_a + n_b - 1) \equiv 0$ (exact cancellation instead of $2\Delta_{ab}(1 - n_a - n_b)$).
  - **Eq. (8) (Theorem 1B):** Changed $(1 - 2n_0)\Delta_{ab}$ to $(2n_0 - 1)\Delta_{ab}$ (and $(1 - n_t)\Delta_{p\bar t}$ to $(n_t - 1)\Delta_{p\bar t}$).
  - **Eq. (11) (Theorem 1C):** Noted both general complex form $h_{ab}^{\text{can}} = (\Delta_{ab}\kappa_b^* - \kappa_a\Delta_{ab}^*)/(n_b - n_a)$ (reducing to $\Delta_{ab}(\kappa_b - \kappa_a)/(n_b - n_a)$ for real ground states) and the exact similarity relation $\mathcal{H}_{\text{pos}} = S\mathcal{H}(\lambda)S^{-1}$ used by `solve_static_hfb`.
  - **Eq. (12) & Eq. (14) (Theorem 2A):** Changed $\dot\kappa^{\text{Cb}} - \dot\kappa^{\text{TDHFB}}$ to $-(\rho\Delta_{\text{off}} + \Delta_{\text{off}}\rho^* - \Delta_{\text{off}})/(i\hbar)$ and $\dot E_{\text{pair}} = -2\operatorname{Re}\operatorname{Tr}(\Delta^\dagger\dot\kappa)$.
- **Code verification added in `[M1]` & `[M2]` of `verify.py`:**
  - Directly verified full $[\mathcal{H}, \mathcal{R}]$ vs. Eq. (1) (`err = 5.66e-16`), $\delta G$ Hermiticity (`9.93e-16`), off-diagonal Eq. (4) (`8.95e-16`), off-diagonal Eq. (5) (`8.95e-16`), explicit Theorem 1A proof cancellation identity (`9.16e-16`), Bogoliubov $(u, v) \leftrightarrow (n, \kappa)$ consistency (`4.44e-16`), and static HFB commutator $\|[\mathcal{H}(\lambda), \mathcal{R}]\|_{\max} = 6.47\times 10^{-4}$ on 3D axial SeaLL1 $^{20}\text{O}$.

---

## Request 2: Specify Canonical Basis in Theorem 3 and Restrict Sign-Inversion Claims

**Reviewer request:**
> Please state which canonical basis Theorem 3 assumes, since its initial state has ρ = I/2 and the choice is not unique: rotating the two localized orbitals by 45° (still a valid canonical basis) gives a short-time ratio ΔN(Cb)/ΔN(TDHFB) ≈ +3 rather than −2. The claims of an exact and completely general sign inversion should be restricted accordingly.

**Changes made:**
- **Explicit canonical-basis parameterization & exact $\theta$-dependent theorem (Theorem 3, Eqs. 20–21):**
  - Explicitly stated that on degenerate $\rho(0) = \frac{1}{2}I_2$, $\kappa(0) = \kappa_0\operatorname{diag}(1, e^{i\Delta\varphi})$, the canonical basis is **not unique**: every valid canonical basis (up to trivial diagonal phases leaving Cb-TDHFB invariant) has the form $\Phi(\theta) = \operatorname{diag}(1, e^{i\Delta\varphi/2}) O(\theta)$ with $\theta \in [0, \pi/2)$.
  - Proved the exact closed-form short-time law for local Cb-TDHFB:
    $$\Delta N_L^{\text{Cb-loc}}(t;\theta) = +\frac{2 t_{\text{hop}} |g|\kappa_0^2}{\hbar^2}\sin(4\theta)\cos\!\left(\frac{\Delta\varphi}{2}\right) t^2 + \left(\frac{1}{2} - \frac{5}{2}\cos(4\theta)\right)\Delta N_L^{\text{TDHFB}}(t) + \mathcal{O}(t^4).$$
  - Restricted the $-2$ sign inversion strictly to the **localized fragment canonical basis** ($\theta = 0$, the standard initialization for separated nuclei) and retracted the prior claim that the sign inversion is "completely general" across arbitrary canonical bases.
  - Added the **non-degenerate theorem ($n_L \neq n_R \in (0, 1)$):** when $n_L \neq n_R$, the localized canonical basis ($\theta = 0$) is strictly unique up to trivial phases, and the $\Delta\varphi$-odd Josephson component $\Delta N_L^{\text{Jos}}$ retains the exact $-2$ sign-inversion ratio.
- **Old vs. New numbers verified in `verify.py` (`[M1]` and `[M3]` Suite A1):**
  - **2-site dimer (`[M1]`, $\Delta\varphi = \pi/2$, $t = 0.01$):**
    - Old: reported only $\theta = 0^\circ$ (`ratio = -2.000040`) without specifying the basis.
    - New (all reconstructing identical $(\rho(0), \kappa(0))$ to `1.1e-16`–`1.4e-16`; TDHFB invariant at `-3.3330e-07`):
      - $\theta = 0^\circ$ (localized basis): Cb `+6.6662e-07`, ratio **`-2.000040`** (exact `-2`).
      - $\theta = 45^\circ$ (delocalized basis): Cb `-9.9982e-07`, ratio **`+2.999720`** (exact `+3`, matching the reviewer's calculation).
      - $\theta = 22.5^\circ$ (generic basis): Cb `+7.0531e-05` (analytical `+7.0544e-05`), ratio **`-211.612097`** ($\mathcal{O}(t^2)$ dominated); at $\Delta\varphi = 0$, TDHFB `0.00e+00` vs. Cb `+9.99850e-05` (spurious symmetry breaking).
      - Non-degenerate $n_L = 0.7, n_R = 0.3$ (unique $\theta = 0$ basis, $t = 0.005$): Josephson ($\Delta\varphi$-odd) ratio **`-1.999927`** (exact `-2`).
  - **Direct 3D axial SeaLL1 $^{20}\text{O}+{}^{20}\text{O}$ confirmation (`[M3]` Suite A1, $E_{\text{cm}} = 9.0\,\text{MeV}$, $\Delta\varphi = \pi/2$):**
    - Added new trajectory `20O|SUB|Cb-loc(45d)|pi/2` rotating the degenerate $L/R$ canonical orbital pairs by $45^\circ$ while preserving $(\rho(0), \kappa(0))$ to `rot_err = 1.1e-16`:
      - `TDHFB(HFB)` (basis-invariant): $\Delta N_L = -0.1668$ (peak $-0.1671$), $\Delta E_{\max} = 1.73\times 10^{-3}\,\text{MeV}$.
      - `Cb-loc(BCS)` ($\theta = 0^\circ$ localized): $\Delta N_L = +0.7034$ (peak $+0.7109$), $\Delta E_{\max} = 0.623\,\text{MeV}$.
      - `Cb-loc(45d)` ($\theta = 45^\circ$ delocalized, NEW): $\Delta N_L = +0.0726$ (opposite-sign peak **$-0.0816$**), $\Delta E_{\max} = 0.214\,\text{MeV}$.

---

## Request 3: Withdraw Factor-50 Suppression and Claims of Resolving Four Uncomputed Named Reactions

**Reviewer request:**
> Please withdraw or substantiate the factor-50 suppression (title, Theorem 1B) and the resolution of the 48Ca+252Cf, 236U, 240Pu and 96Zr conflicts: the ratio compares κ_pt̄ with κ_pp̄, your own 40Ca+44Ca table shows no such suppression (Cb with empty states even has the larger gap and P2n), and none of those four systems is computed. Substantiation would need a like-for-like observable and calculations for the named reactions.

**Changes made (full withdrawal of both unsubstantiated claims + replacement with like-for-like analysis):**
1. **Title narrowed:**
   - Old: *"Error of TDHF+BCS Pairing Relative to Full TDHFB in Superheavy-Nucleus Reactions"* (Issue #13050 title also included *"pair-transfer induction suppressed by factor ~50 at epsilon=0.01"*).
   - New: *"Analytical Defect Theorems and Matched 3D Axial SeaLL1 Benchmarks for TDHF+BCS Relative to Full TDHFB"*.
2. **Factor-50 suppression withdrawn and replaced with like-for-like Theorem 1B:**
   - Removed the apples-to-oranges ratio $|\dot\kappa_{p\bar t}^{\text{TDHFB}}|/|\dot\kappa_{p\bar p}^{\text{Cb-loc}}| = 1/(2\varepsilon) = 50.0$ from the title, Result, Theorem 1B, Theorem 4, Verification, and `verify.py`.
   - Replaced Theorem 1B with the **like-for-like** comparison in normal-projectile ($P, \Delta_P = 0$) + superfluid-target ($T, \Delta_T \neq 0$) geometry:
     - Like-for-like on off-diagonal cross-nucleus pairing source $\dot\kappa_{p\bar t}^{\text{pair}} \equiv \dot\kappa_{p\bar t} - \frac{1}{i\hbar}(h\kappa + \kappa h^*)_{p\bar t}$: TDHFB gives $|i\hbar\dot\kappa_{p\bar t}^{\text{pair}}| = 5.349\times 10^{-5}$ vs. Cb `1.47e-16` (identically zero, while both share $h_{pt}\kappa_t$ in the fixed initial basis).
     - Like-for-like on local anomalous-density source $\dot\nu_{\text{pair}}(\mathbf{r})$ inside $P$ where $\Delta(\mathbf{r}) = 0$: full TDHFB gives **identically zero (`0.00e+00`)** by completeness (pairing enters $P$ strictly via local kinetic transport $h\kappa + \kappa h^*$), whereas `Cb-loc(+emp)` breaks completeness and generates a spurious non-local pairing-teleportation source `3.740e-06` (`Cb-loc(act)`: `1.259e-07`). Explicitly noted that there is **no** parametric $1/\varepsilon$ suppression of the local gap inside $P$ when empty states are retained — directly consistent with our $^{40}\text{Ca}+{}^{44}\text{Ca}$ Suite B table, where `Cb-loc(+emp)` yields a *larger* $\Delta_n(^{40}\text{Ca})$ (`0.0173` vs. `0.0116 MeV`, `+49.5%`) and *larger* $P_{2n}$ (`0.00062` vs. `0.00039`, `+57.5%`) than TDHFB while still underestimating $R_{2n}$ (`0.80` vs. `1.01`, `-20.2%`; `Cb-loc(act)`: `0.59`, `-41.0%`) due to $+40.5\text{--}40.8\%$ overestimation of $P_{1n}$.
   - Updated $^{40}\text{Ca}+{}^{44}\text{Ca}$ relative percentage errors to unrounded values from `verify.py` (`R2n`: `-42%` / `-21%` $\to$ `-41.0%` / `-20.2%`; `P1n`: `+40%` $\to$ `+40.8%` / `+40.5%`; `P2n`: `+16.9%` / `+57.5%`; `DelCa`: `-17.1%` / `+49.5%`).
3. **Claims of resolving $^{48}\text{Ca}+{}^{252}\text{Cf}$, $^{236}\text{U}$, $^{240}\text{Pu}$, and $^{40}\text{Ca}+{}^{96}\text{Zr}$ withdrawn:**
   - Removed all claims of resolving those four published conflicts from `## Result`, `## Claim`, `## Which open part`, `## Derivation` (Section 6 table restricted strictly to computed 3D axial SeaLL1 observables), `## Verification`, and `## Comparison with known results`.
   - Explicitly stated that **none of those four systems is computed here** and all four remain open for future matched-EDF 3D non-axial TDHFB vs. TDHF+BCS simulations.
   - Replaced Module `[M4]` in `verify.py` (which previously divided published $^{240}\text{Pu}$ times and extrapolated uncomputed $^{48}\text{Ca}+{}^{252}\text{Cf}$ drifts) with actual computed dimensionless diagnostics from our 3D axial SeaLL1 benchmarks, including newly computed live 3D neck pairing forces $F_{L,z}^{\text{pair}}(R_{\min})$ (`0.0160`/`0.2934 MeV/fm` at $\Delta\varphi = 0$ vs. `8.17e-06`/`4.91e-07 MeV/fm` at $\Delta\varphi = \pi$), $\chi_{\text{off}}(^{20}\text{O}) = 0.4345$, $\chi_{\text{off}}(^{44}\text{Ca}) = 0.3753$, $\chi_{\text{sol}} = 0.0417$, and $\chi_E = 0.00179\text{--}0.3261$.
   - Restricted `## Sources` strictly to the 16 arXiv sources directly downloaded and read in LaTeX source form during this revision (removing 5 unread references from the prior submission, verifying author lists, journal metadata, and primary-source numbers against the downloaded LaTeX sources: added missing 6th author J. Meng on `2601.13667`, corrected `2512.01808` journal to *Phys. Rev. C*, restored full subtitle on `2506.04261`, corrected Ebata et al. 2010 equation numbers to Eqs. (23), (27), (29), clarified `1911.03284` $t \approx 10{,}200\,\text{fm}/c$ as post-collision snapshot time, updated $^{240}\text{Pu}$ TDBCS/TDSLDA ranges from `1804.03337` and `1806.00694`, and cited `1211.7271` inline).

---

## Additional Referee-Audit Refinements
- Fixed theorem count in `## Result` (`four` $\to$ `three` analytical defect theorems, Theorems 1–3, following removal of the former Theorem 4 scaling table).
- Corrected Section 6 table TDHFB energy-drift bound (`< 1.9e-4` $\to$ `≤ 1.92e-4 (vol), 9.8e-4 (surf)`) and `Cb-mono` threshold entry (`Bracketed inverted: E_thresh(π) < 9.65, E_thresh(0) > 9.70 MeV`).
- Added explicit note on Suite A1 `Cb-loc(45d)` / `Cb-loc(HFB)` reseparation ($R = 14.20$ / $14.28\,\text{fm}$ at $t = 700\,\text{fm}/c$) and verified double-projection quadrature convergence ($M_\theta=32, M_\phi=12$ vs. $64, 24$ identical to 8 significant digits).
- Removed loose non-proved `exact` and `proved` wording across `SOLUTION.md` (reducing `exact` from 41 to 2 strictly proved analytical identities and `proved` from 3 to 0).
