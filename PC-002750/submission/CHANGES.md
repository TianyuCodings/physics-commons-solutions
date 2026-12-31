# Changes Made in Revision of PC-002750 (Issue #14878)

## Reviewer Request Addressed

> **Request 1:** *Please make the exit term of the 256-state model (`verify.py`, `solve_256_kinetic`; `SOLUTION.md` Result 2 and Derivation section 2) match the entrance and open channels you derive in section 1. The code removes population only through `A[0,0]`, the product state with all four $m_I = -3/2$ (total $M_I = -6$), not the singlet pair at zero field or the high-field $\sigma_v$ combination, so please derive and use the correct exit projector(s) for all open spin channels and update $\langle t\rangle$, $t_{1/e}$, $P(1\text{ s})$ and $P_{\mathrm{rad}}$.*

---

## Summary of Physical Diagnosis & Derivation Fixes

1. **Root Cause in Previous Submission:**
   - In the previous `verify.py`, `solve_256_kinetic` built the Cartesian product graph $K_{256}$ in the uncoupled nuclear-spin product basis $|m_{\mathrm{Na}_1}, m_{\mathrm{K}_1}, m_{\mathrm{Na}_2}, m_{\mathrm{K}_2}\rangle$, initialized $\mathbf{p}(0) = \mathbf{e}_0$, and applied mechanical dissociation only via `A[0, 0] -= 1.0 / tau_mech`.
   - Index `0` is $|-\tfrac{3}{2}, -\tfrac{3}{2}, -\tfrac{3}{2}, -\tfrac{3}{2}\rangle$ ($M_I = -6$), which has **exact zero overlap** with the true $M_F = 0$ entrance state derived in Section 1—both the zero-field singlet pair $|I_1=0, I_2=0\rangle$ and the high-field $\sigma_v$-symmetric pair $|\chi_+, \chi_+\rangle$ ($\langle M_I=-6|\chi_{\mathrm{ent}}\rangle = 0$ verified to $<10^{-14}$).
   - Furthermore, removing population from a single uncoupled basis index missed two major physical effects:
     1. **Exact $5/4$ singlet entanglement enhancement of the NQC spin-flip rate:** For each $I=3/2$ nucleus, the five dimensionless rank-2 NQC operators $\tilde{Q}_q^{(\nu)}$ ($q=-2,\dots,+2$) satisfy $\sum_q \tilde{Q}_q^{(\nu)\dagger}\tilde{Q}_q^{(\nu)} = \frac{5}{2} I_4$, so within the independent-nucleus GKSL bath model $\mathcal{L}_{\mathrm{NQC}} = \sum_{\nu=1}^4 \mathcal{D}^{(\nu)}$ the FGR NQC exit rate out of any normalized pair state $|\Psi\rangle$ is
        $$k_{\mathrm{NQC,exit}}(|\Psi\rangle) = 5\left(k_1^{(\mathrm{Na})} + k_1^{(\mathrm{K})}\right) - \sum_{\nu=1}^4 k_1^{(\nu)} \sum_{q=-2}^2 \left|\langle\Psi|\tilde{Q}_q^{(\nu)}|\Psi\rangle\right|^2.$$
        On the entangled zero-field singlet pair $|I_1=0, I_2=0\rangle$, the Wigner–Eckart theorem forces $\langle I=0|\tilde{Q}_q^{(\nu)}|I=0\rangle = 0$ identically, turning the $q=0$ quadrupole component from pure dephasing into an active population transition $|I=0\rangle \to |I=2, m_I=0\rangle$ and increasing $k_{\mathrm{NQC,exit}}$ by exactly **$5/4 = 1.25\times$** to $5(k_1^{\mathrm{Na}}+k_1^{\mathrm{K}}) = 4.276\text{–}24.387\text{ s}^{-1}$. Across $\mathcal{E}_{\text{Stark-hf}} \approx 370\text{ V/cm}$, Stark–quadrupole alignment into $|m_{\mathrm{K}}|=3/2$ restores $|\langle\chi_+|\tilde{Q}_0^{(\nu)}|\chi_+\rangle|^2 = \frac{1}{2}$, smoothly reducing $k_{\mathrm{NQC,exit}}(\mathcal{E})$ back toward $4(k_1^{\mathrm{Na}}+k_1^{\mathrm{K}}) = 3.421\text{–}19.509\text{ s}^{-1}$ ($3.421\text{–}19.511\text{ s}^{-1}$ at $5\text{ kV/cm}$ due to the $0.008\%$ residual $|m_{\mathrm{K}}|=\tfrac{1}{2}$ admixture).
     2. **Multi-channel open-spin exit projectors $\hat{P}_{\mathrm{open}}(\mathcal{E}, E_{\mathrm{coll}})$:** Because the Section-1 open channels are entangled combinations of product states and $N_o(\mathcal{E}, E_{\mathrm{coll}}) > 1$ in both the high-field doublet regime ($N_o = 2$ at $10\text{–}30\text{ nK}$) and the $300\text{ nK}$ regime ($N_o^{F=0} = 4$ at strict $\mathcal{E}=0$; $N_o = 16 \to 8 \to 3$ across $100\text{ V/cm} \to 1\text{ kV/cm} \to 5\text{ kV/cm}$), a single-state exit term gave incorrect $\langle t\rangle$, $t_{1/2}$, $t_{1/e}$, $P(1\text{ s})$, and $P_{\mathrm{rad}}$, and missed the opposite electric-field trends at $10\text{–}30\text{ nK}$ vs. $300\text{ nK}$.

2. **Open-Channel Exit Projectors & Basis-Invariant 256-State GKSL (Lindblad) Formulation:**
   - From the Section-1 monomer diagonalization ($N_{\max}=4$), we verify reduced nuclear-spin purity $\mathrm{Tr}(\rho_{1,\alpha}^2) \ge 0.9999999998$ for all 16 lowest dressed eigenstates across $\mathcal{E} \in [0, 5]\text{ kV/cm}$ and extract the orthogonal nuclear-spin basis $U_{\mathrm{spin16}}(\mathcal{E}) \in O(16)$ via SVD and polar projection.
   - Projecting onto the $s$-wave ($L=0$) symmetry-allowed open spin subspace ($M_F = 0, P_{12} = +1, \sigma_v = +1$ for $\mathcal{E} > \mathcal{E}_{c,J}$; additionally enforcing exact $O(3)$ $F=0 \implies I_{\mathrm{tot}}=0$ at strict $\mathcal{E}=0$, which selects $N_o^{F=0}(300\text{ nK}) = 4$ states at $0, 34.84, 104.47, 208.81\text{ nK}$) yields the rank-$N_o$ orthogonal exit projector
     $$\hat{P}_{\mathrm{open}}(\mathcal{E}, E_{\mathrm{coll}}) = V_{\mathrm{open}} V_{\mathrm{open}}^\dagger = \sum_{a=0}^{N_o-1} |\chi_a(\mathcal{E})\rangle\langle\chi_a(\mathcal{E})|, \qquad \hat{P}_{\mathrm{open}}^2 = \hat{P}_{\mathrm{open}}, \quad \mathrm{Tr}(\hat{P}_{\mathrm{open}}) = N_o,$$
     with entrance density matrix $\rho(0) = |\chi_0(\mathcal{E})\rangle\langle\chi_0(\mathcal{E})|$ satisfying $\hat{P}_{\mathrm{open}}|\chi_0\rangle = |\chi_0\rangle$.
   - Because a non-diagonal quantum projector $\hat{P}_{\mathrm{open}}$ cannot be applied directly to a classical population vector in the product basis—and a population-only Pauli rate equation in the asymptotic eigenbasis suffers a $2\text{–}3\%$ ambiguity in the choice of orthogonal basis inside degenerate closed spin manifolds when $N_o > 1$—we formulate and solve the **strictly $O(256)$-basis-invariant 256×256 GKSL Lindblad master equation**:
     $$\frac{d\rho}{dt} = \mathcal{L}_{\mathrm{NQC}}[\rho] - \frac{1}{2\tau_{\mathrm{mech}}}\left\{\hat{P}_{\mathrm{open}}(\mathcal{E}, E_{\mathrm{coll}}),\, \rho\right\} - \Gamma_{\mathrm{rad}}\,\rho,$$
     where $\mathcal{L}_{\mathrm{NQC}} = \sum_{\nu=1}^4 \mathcal{D}^{(\nu)}$ has exact $\mathrm{SU}(2)$-invariant single-nucleus spectrum $\{0^{(1)}, -2k_1^{(\nu)\,(10)}, -4k_1^{(\nu)\,(5)}\}$ (at most $25$ distinct eigenvalues on all $65{,}536$ operator dimensions).
   - We prove and numerically verify the **exact multi-channel Kac mean-residence theorem**:
     $$\frac{1}{N_o}\sum_{a=0}^{N_o-1} \langle t\rangle_a = \frac{256}{N_o}\,\tau_{\mathrm{mech}} \qquad (\Gamma_{\mathrm{rad}} = 0),$$
     which gives exact $\langle t\rangle_0 = 256\tau_{\mathrm{mech}}$ for $N_o=1$ and, via the local $\mathrm{SU}(2)^{\otimes 4}$ rotation $U_\pi = e^{i\pi(I_{z,\mathrm{Na}_1}+I_{z,\mathrm{Na}_2})}$ mapping $|\chi_+,\chi_+\rangle \mapsto -|\chi_-,\chi_-\rangle$ while commuting with $\mathcal{L}_{\mathrm{NQC}}$ and $\hat{P}_{\mathrm{open}}$, gives $\langle t\rangle_0 = \langle t\rangle_1 = 128\tau_{\mathrm{mech}} = 13.1461\text{ s}$ identically in the ideal high-field limit (and satisfied to $<10^{-6}$ at $\mathcal{E}=5\text{ kV/cm}$).
   - We ALSO update `solve_256_kinetic` to construct the secular Pauli rate matrix $K^{\mathrm{eigen}}(\mathcal{E})$ in the full Section-1 symmetry-adapted pair eigenbasis $U_{\mathrm{pair}}(\mathcal{E})$ with exit diagonal $-\tau_{\mathrm{mech}}^{-1}\sum_{a=0}^{N_o-1}\mathbf{e}_a\mathbf{e}_a^T$, cross-checking `solve_256_lindblad` vs `solve_256_kinetic` across all fields and energies (agreement within $\le 2.96\%$ in $\langle t\rangle$ and $\le 0.56$ percentage points in $P_{\mathrm{rad}}$).

3. **Additional Physics, Formula, & Citation Fixes from Full Audit:**
   - Clarified the distinction between the lowest **monomer** hyperfine splitting $\Delta E_{01}^{\mathrm{mon}}$ ($17.4201\text{ nK} \to 0.0058\text{ nK}$) and the lowest symmetry-allowed **pair** splitting $\Delta E_{01}^{\mathrm{pair}} = 2\Delta E_{01}^{\mathrm{mon}}$ ($34.8401\text{ nK} \to 0.0115\text{ nK}$), noted the second-order $N=2$ NQC shift separating $6c_4 = 2175.0\text{ Hz}$ from the diagonalized $2175.5\text{ Hz}$ zero-field span, and explicitly noted the exact $\mathcal{E}=0$ $O(3)$ ($F=0, I_{\mathrm{tot}}=0$) open-channel count $N_o^{F=0}(300\text{ nK}) = 4$ vs. the $C_{\infty v}$ count $N_o(300\text{ nK}) = 16$ unlocked above $\mathcal{E}_{c,J} = 72.85\text{ V/cm}$.
   - Corrected the $\Omega_E(\mathcal{E})$ definition in Derivation Sec. 2 to $(\rho_0+\rho_1)\sqrt{\overline{|V_{01}|^2}} = \frac{4}{\sqrt{3}}\mathcal{E}\sqrt{S_{\mathbf{d}}(0)\rho_0/\hbar}$ (matching `verify.py` and Man *et al.* 2022) and corrected the Man *et al.* equation reference from Eq. (24) to Supplemental Material Sec. V.A Eq. (32).
   - Corrected the subdominant fluctuating spin matrix elements in `verify.py` and `SOLUTION.md`: included the singlet rank-2 tensor spin norm $\sum_q \langle I=0|T_q^{(2)}(\mathbf{I}_{\mathrm{Na}},\mathbf{I}_{\mathrm{K}})^\dagger T_q^{(2)}(\mathbf{I}_{\mathrm{Na}},\mathbf{I}_{\mathrm{K}})|I=0\rangle = 15/2$ in $k_{c_3}$ ($3.91\times 10^{-4}\text{ s}^{-1}$ for 2 pairs; $\le 1.17\times 10^{-3}\text{ s}^{-1}$ for 6 pairs) and used the true $M_F=0$ entrance spin factor $\frac{5}{4}j_{\mathrm{rms}}^2$ in $k_{\mathrm{NSR}}$ ($3.47\times 10^{-2}\text{ s}^{-1}$), updating the NQC-dominance ratio to $10^2\text{–}10^5\times$.
   - Stated the independent-nucleus EFG-fluctuation assumption explicitly, clarified the Section-4 same-width exponential comparison and Section-5B dark-spin transfer / crossover ranges, trimmed non-mathematical uses of "exact", and corrected four bibliography/section citations (Mukherjee & Hutson 2025 to Phys. Rev. Research **7**, 013099; Croft, Kendrick & Hutson 2026 to Phys. Rev. Research **8**, 043087; Xu & Bohn 2026 author `K. B. Xu` and Sec. IV–V; Jóźwiak & Karman 2026 author `H. J. Jóźwiak`).

---

## Code Changes in `verify.py`

- Added `os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")` (and `OMP`/`MKL`) at top of script to prevent BLAS thread contention (runtime $\approx 20\text{ s}$ with `python3 -W error`).
- Added `ITOT2_256` and `get_field_pair_architecture(E, enforce_F0=False)` in Section 2 to extract the SVD 16×16 nuclear-spin basis $U_{\mathrm{spin16}}(\mathcal{E})$ (asserting reduced-spin purity $> 0.999999999$), open-channel columns $V_{\mathrm{allow}}(\mathcal{E})$, and full 256-state symmetry-adapted pair eigenbasis $U_{\mathrm{pair}}(\mathcal{E})$.
- Replaced `spin32_nqc_matrix()` / `single_nuc_K()` / product-basis `A[0,0]` in Section 3 with:
  - `build_spin32_nqc_tensors()` verifying $\langle +\tfrac{1}{2}|Q|-\tfrac{1}{2}\rangle = 0$, $\sum_q \tilde{Q}_q^\dagger\tilde{Q}_q = \frac{5}{2}I_4$, and single-nucleus Lindblad spectrum `D16_NQC` $\to \{0^{(1)}, -2^{(10)}, -4^{(5)}\}$.
  - `apply_L_NQC()` and `solve_256_lindblad()` implementing symmetric Lanczos propagation of the $256\times 256$ GKSL Lindblad master equation with projector $\hat{P}_{\mathrm{open}} = V_{\mathrm{open}} V_{\mathrm{open}}^T$ and entrance $\rho(0) = |\chi_{\mathrm{ent}}\rangle\langle\chi_{\mathrm{ent}}|$.
  - Updated `solve_256_kinetic(U_pair, n_open, ...)` implementing the secular Pauli rate matrix $K^{\mathrm{eigen}}(\mathcal{E})$ in the Section-1 symmetry-adapted pair eigenbasis with all $N_o$ open channels.
- Added automated assertions in Section 3:
  - Zero overlap $\langle M_I=-6|\chi_{\mathrm{ent}}\rangle = 0$ ($<10^{-14}$), exact $5/4$ singlet NQC boost ($<10^{-12}$), and high-field $U_\pi = e^{i\pi(I_{z,\mathrm{Na}_1}+I_{z,\mathrm{Na}_2})}$ doublet symmetry ($<10^{-13}$).
  - Orthogonal projector checks ($\hat{P}_{\mathrm{open}}^2 = \hat{P}_{\mathrm{open}}$, $\mathrm{Tr}(\hat{P}_{\mathrm{open}})=N_o$, $\hat{P}_{\mathrm{open}}|\chi_{\mathrm{ent}}\rangle = |\chi_{\mathrm{ent}}\rangle$).
  - Strict random-$O(256)$ basis-invariance checks at $\mathcal{E}=0$ ($N_o=1$), $\mathcal{E}=100\text{ V/cm}$ ($N_o=1$), and $\mathcal{E}=5\text{ kV/cm}$ ($N_o=3$), passing to $10^{-17}\text{–}4.7\times 10^{-11}$.
  - Exact multi-channel Kac mean-residence theorem for $N_o = 1, 2, 3, 8, 16$ ($<10^{-8}$), unit exit-yield conservation ($\sum_a P_{\mathrm{exit}}(a) = 1$), and singlet $c_3$ rank-2 spin norm $= 15/2$.
  - Cross-check between `solve_256_lindblad` and `solve_256_kinetic` across $\mathcal{E} \in \{0, 100, 370, 1000, 5000\}\text{ V/cm}$ and $E_{\mathrm{coll}} \in \{10, 30, 300\}\text{ nK}$.
- Used an isolated RNG (`rng_basis = np.random.default_rng(2026002751)`) for Section 3's basis-invariance test so Sections 4, 5A, 5B, 5C, and 6 reproduce bit-for-bit identically.

---

## Complete Old-vs-New Numerical Comparison (256-State Model, Stage II $\tau_{\mathrm{mech}} = \tau_{M=0} = 102.70\text{ ms}$)

### A. Old Product-State `A[0,0]` ($M_I=-6$, $N_o=1$) vs. New Section-1 GKSL Regimes

| Regime & Scenario | $N_o$ | $k_{\mathrm{NQC,exit}}$ ($\text{s}^{-1}$) | $\mathcal{R}_{\mathrm{hf}}$ | $\langle t\rangle$ (s) | $t_{1/2}$ (ms) | $t_{1/e}$ (ms) | $P(1\text{ s})$ | $\langle t\rangle_{\mathrm{rad}}$ (ms) | $P_{\mathrm{rad}}$ (%) | $P_{\mathrm{el}}$ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **OLD (`A[0,0]`, $M_I=-6$):** DFT monomer, $S_{Y_2}(\mathrm{NaK})$ | 1 | 3.421 | 0.351 | 26.2922 | 85.1 | 143.1 | 0.2057 | 642.5 | 19.9% | 100.0% |
| **OLD (`A[0,0]`, $M_I=-6$):** Exp-scaled, $S_{Y_2}(\mathrm{NaK})$ | 1 | 4.815 | 0.495 | 26.2922 | 93.2 | 179.4 | 0.2596 | 804.4 | 24.9% | 100.0% |
| **OLD (`A[0,0]`, $M_I=-6$):** Complex EFG, $S_{Y_2}(\mathrm{NaK})$ | 1 | 10.867 | 1.116 | 26.2922 | 221.1 | 11648.3 | 0.4513 | 1432.5 | 44.3% | 100.0% |
| **OLD (`A[0,0]`, $M_I=-6$):** Complex EFG, $S_{Y_2}(\mathrm{K}_2)$ | 1 | 19.509 | 2.004 | 26.2922 | 7652.4 | 21203.6 | 0.5848 | 1824.1 | 56.4% | 100.0% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $10\text{–}30\text{ nK}$, singlet):** DFT monomer | 1 | 4.274 | 0.439 | 26.2922 | 90.3 | 167.1 | 0.2801 | 936.7 | 28.9% | 100.0% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $10\text{–}30\text{ nK}$, singlet):** Exp-scaled | 1 | 6.017 | 0.618 | 26.2922 | 103.7 | 338.0 | 0.3511 | 1147.2 | 35.4% | 100.0% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $10\text{–}30\text{ nK}$, singlet):** Complex EFG (NaK) | 1 | 13.578 | 1.395 | 26.2922 | 4847.9 | 19402.6 | 0.5423 | 1701.2 | 52.6% | 100.0% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $10\text{–}30\text{ nK}$, singlet):** Complex EFG ($\mathrm{K}_2$) | 1 | 24.377 | 2.504 | 26.2922 | 12286.4 | 23965.2 | 0.6726 | 2070.9 | 64.0% | 100.0% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $300\text{ nK}$, singlet):** DFT monomer | 16 | 4.274 | 0.439 | 1.9078 | 87.5 | 152.8 | 0.2294 | 637.2 | 19.7% | 73.7% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $300\text{ nK}$, singlet):** Exp-scaled | 16 | 6.017 | 0.618 | 1.8414 | 97.7 | 211.4 | 0.2793 | 723.0 | 22.3% | 66.7% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $300\text{ nK}$, singlet):** Complex EFG (NaK) | 16 | 13.578 | 1.395 | 1.6903 | 296.8 | 1200.2 | 0.3929 | 880.6 | 27.2% | 48.0% |
| **NEW ($\mathcal{E}=100\text{ V/cm}$, $300\text{ nK}$, singlet):** Complex EFG ($\mathrm{K}_2$) | 16 | 24.377 | 2.504 | 1.6774 | 770.3 | 1514.0 | 0.4548 | 963.8 | 29.8% | 35.2% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $10\text{–}30\text{ nK}$, $\sigma_v$ doublet):** DFT monomer | 2 | 3.421 | 0.351 | 13.1461 | 85.3 | 144.7 | 0.2316 | 744.8 | 23.0% | 88.3% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $10\text{–}30\text{ nK}$, $\sigma_v$ doublet):** Exp-scaled | 2 | 4.816 | 0.495 | 13.1461 | 93.9 | 187.7 | 0.2931 | 923.2 | 28.5% | 84.9% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $10\text{–}30\text{ nK}$, $\sigma_v$ doublet):** Complex EFG (NaK) | 2 | 10.868 | 1.116 | 13.1461 | 399.4 | 8022.8 | 0.4822 | 1470.5 | 45.4% | 74.9% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $10\text{–}30\text{ nK}$, $\sigma_v$ doublet):** Complex EFG ($\mathrm{K}_2$) | 2 | 19.511 | 2.004 | 13.1461 | 5119.3 | 11391.7 | 0.6119 | 1811.0 | 56.0% | 67.8% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $300\text{ nK}$, $\sigma_v$ closed):** DFT monomer | 3 | 3.421 | 0.351 | 9.1348 | 85.3 | 144.7 | 0.2287 | 711.7 | 22.0% | 84.7% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $300\text{ nK}$, $\sigma_v$ closed):** Exp-scaled | 3 | 4.816 | 0.495 | 9.0221 | 93.9 | 187.6 | 0.2877 | 878.1 | 27.1% | 80.2% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $300\text{ nK}$, $\sigma_v$ closed):** Complex EFG (NaK) | 3 | 10.868 | 1.116 | 8.8020 | 360.9 | 5324.9 | 0.4726 | 1394.6 | 43.1% | 66.6% |
| **NEW ($\mathcal{E}=5\text{ kV/cm}$, $300\text{ nK}$, $\sigma_v$ closed):** Complex EFG ($\mathrm{K}_2$) | 3 | 19.511 | 2.004 | 8.7915 | 3404.3 | 7602.5 | 0.5964 | 1695.8 | 52.4% | 57.1% |

### B. Zero-Field ($\mathcal{E}=0$, $\tau_{\mathrm{mech}} = \tau_0 = 5.951\,\mu\text{s}$) Updated Values

| Regime & Scenario | $N_o^{F=0}$ | $k_{\mathrm{NQC,exit}}$ ($\text{s}^{-1}$) | $\mathcal{R}_{\mathrm{hf}}(0)$ | $\langle t\rangle$ (ms) | $t_{1/2}$ ($\mu\text{s}$) | $t_{1/e}$ ($\mu\text{s}$) | $P(1\text{ s})$ | $\langle t\rangle_{\mathrm{rad}}$ (ms) | $P_{\mathrm{rad}}$ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **OLD (`A[0,0]`, $M_I=-6$):** 4 scenarios | 1 | 3.421–19.509 | $2.04\text{–}11.6\times 10^{-5}$ | 1.5235 | 4.13 | 5.95 | — | — | $<0.01\%$ |
| **NEW ($\mathcal{E}=0$, $10\text{–}30\text{ nK}$, singlet):** 4 scenarios | 1 | 4.276–24.387 | $2.54\text{–}14.5\times 10^{-5}$ | 1.5235 | 4.13 | 5.95 | $2.24\text{–}11.8\times 10^{-5}$ | 0.076–0.333 | 0.002–0.010% |
| **NEW ($\mathcal{E}=0$, $300\text{ nK}$, $F=0$ singlet):** 4 scenarios | 4 | 4.276–24.387 | $2.54\text{–}14.5\times 10^{-5}$ | 0.3839–0.4218 | 4.13 | 5.95 | $2.14\text{–}9.12\times 10^{-5}$ | 0.068–0.204 | 0.002–0.006% |
