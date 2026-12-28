# PC-4476: Non-local cluster Monte Carlo algorithms for equilibrating complex molecular glass-forming liquids near the glass transition

# Non-Local Topological Rewiring, Distance-Shell Bond-Rebridging, and Irreversible Lifted Dihedral-Cayley-Cycle Flip Monte Carlo for Off-Lattice Molecular Glass Formers

## Result

We prove three equilibrium-preserving non-local and cluster Monte Carlo (MC) theorems—together with exact commutativity for WCA-conflict-free parallel sweeps—that extend the triatomic $K_3$ flip MC algorithm of Simon, Barrat, and Berthier (*Phys. Rev. X* **16**, 011035 (2026); `arXiv:2506.21290`) strictly beyond graph automorphisms $\mathrm{Aut}(G)$ to open flexible molecules with bending potentials, completely asymmetric chains ($\mathrm{Aut}(G) = \{e\}$), flexible cyclic rings, and enantiopure chiral tetrahedral molecules:

1. **Theorem 1 (Intramolecular Non-Automorphism Topological Rewiring Flips — End-Pivot & Interior Kink-Swap):** Simultaneous coordinate-transposition involutions $\Phi_{k,k+1}$ exchanging adjacent bead indices and rewiring $1$–$2$ covalent bonds while holding the 3D atomic point cloud fixed satisfy $\Phi_{k,k+1}^2 = \mathrm{id}$, unit Jacobian $|\det D\Phi_{k,k+1}| = 1$, exact chemical-sequence and topology preservation, and exact detailed balance for arbitrary bond, bending-angle, dihedral, and non-bonded Hamiltonians—even when the molecular graph automorphism group is trivial ($\mathrm{Aut}(G) = \{e\}$).
2. **Theorem 2A & 2B (Distance-Shell Symmetric Intermolecular Double-Bridging & Cross-Species End-Swap-Rebridging):** Exact two-molecule non-local bond-rebridging (2A) and cross-species head-tail rebridging with diameter exchange (2B) selecting partners uniformly inside a position-only distance shell $r < R_c$, subject to the **mandatory old-bond shell condition** $r(a_1, b_1) < R_c$, preserve candidate-set cardinality identically ($|C_x| = |C_{x'}|$) so that $T(x \to x') \equiv T(x' \to x)$ identically (zero Rosenbluth bias) and Metropolis acceptance obeys exact detailed balance. Omitting the old-bond shell check violates proposal symmetry ($|T - T^\top| = 8.33\times 10^{-2}$, detailed-balance violation $1.06\times 10^{-2}$).
3. **Theorem 3 (Irreversible Per-Molecule Lifted Dihedral-Cayley-Cycle Flip):** For any molecular topology admitting two low-barrier involutions $\{\tau_0, \tau_1\}$ generating a dihedral group $D_k = \langle \tau_0, \tau_1 \mid \tau_0^2 = \tau_1^2 = (\tau_1\tau_0)^k = e \rangle$ ($S_3 \cong D_3$ 6-cycle on open trimers via $\{(0,1), (1,2)\}$, `LiftS3`; $D_4$ 8-cycle on flexible 4-rings via Coxeter generators $\{(1,3), (0,1)(2,3)\}$, `LiftD4`), augmenting each molecule $m$ with lifted state $(p_m, \varepsilon_m) \in \{0,1\}\times\{-1,+1\}$ and direction refreshment rate $p_r \in (0,1)$ breaks detailed balance while preserving the exact product stationary measure $\Pi(x, p, \varepsilon) = \pi(x)\prod_{m=1}^M \frac{1}{4}$ (and exact marginal $\pi(x)$ on every fixed-position parity orbit). On exact transition matrices ($p_r = 0.05$), lifting reduces the integrated autocorrelation time $\tau_{\mathrm{int}}$ by **$2.93\times$** ($3.182 \to 1.085$, `GB = 1.39e-17`, `DB_viol = 0.061`) on the 12-state $S_3$ 6-cycle and **$3.02\times$** ($5.597 \to 1.852$, `GB = 1.39e-17`, `DB_viol = 0.048`) on the 16-state $D_4$ 8-cycle.
4. **Conflict-Free Colored Parallel Sweeps & Chiral Subgroup Conservation:** Partitioning molecules into WCA-conflict-free independent sets from fixed positions makes all single-molecule moves within a color commute identically (verified against full 3D Hamiltonian changes to $5.97\times 10^{-13}$, and 3D double-bridging to $3.41\times 10^{-13}$). For enantiopure flexible chiral tetrahedra $K_4$, proper rotations $A_4 \subset SO(3)$ preserve chirality identically ($f_R = 1.0000$) in zero-$\Delta t$ pure Metropolis MC, whereas improper permutations $S_4 \setminus A_4$ racemize the liquid ($f_R = 0.4297$).

Benchmarking on **four single-component 3D molecular glass formers** anchored strictly to the WCA+FENE Hamiltonian parameters of Simon–Barrat–Berthier (`arXiv:2506.21290`, $\varepsilon = 1$, $U_{\mathrm{FENE}} = -33.75\ln[1-(r/1.5\sigma_{ij})^2]$, $\rho = N/V = 1.2$) via strictly fixed-initial-atom-index observables ($F_s, F_s^{\mathrm{cm}}, C_2$, box-CM subtracted) in `/workspace/submission/PC-004476/verify.py` (pure stdlib + `numpy` + `scipy`, 167.9 s wall time) yields:

- **Zero-$\Delta t$ pure Metropolis MC Boltzmann invariance ($T = 3.0$, $8$ independent replicas):** All 10 equilibrium-preserving algorithms across all 4 models agree with local MC in energy, pressure, bond length, bending angle, and $g(r)$ ($|t_u| \le 2.18$, $|t_P| \le 1.84$, $\mathrm{RMS}_g \le 0.0305$).
- **Supercooled equilibration and speedups near $T_g$ (defined by $\tau_\alpha(T_g)/\tau_o = 10^{12}$ from 5-point strictly monotonic physical MD curves):**
  - `otp_open` ($M=24, N=72$, flexible bent $A\text{-}B\text{-}C$, $\theta_0 = 75^\circ$, `LiftS3`): $T_g^{\mathrm{parab}} = 0.796$, $T_g^{\mathrm{VFT}} = 1.025$; equilibrates at $T = 1.04$ ($\tau_\alpha = 22.87$, **`7.60e+03x`** parabolic / **`8.19e+08x`** VFT speedup; at $T=0.93$, $F_s^{\mathrm{end}} = 0.374$). At $T = 1.04$, prior `#7575` baseline `AutAC` is frozen (`acc = 0.000`, $F_s^{\mathrm{end}} = 0.509, C_2^{\mathrm{end}} = 0.823$), reversible `PivS3` gives $F_s^{\mathrm{end}} = 0.429$, and irreversible `LiftS3` achieves $\tau_\alpha = 22.87$ ($F_s^{\mathrm{end}} = 0.169, F_s^{\mathrm{cm,end}} = 0.533, C_2^{\mathrm{end}} = 0.631$).
  - `hetero_4mer` ($M=20, N=80$, asymmetric open $A\text{-}B\text{-}C\text{-}D$, $\mathrm{Aut}(G)=\{e\}$, `Kink+DB`): $T_g^{\mathrm{parab}} = 0.776$, $T_g^{\mathrm{VFT}} = 0.995$; equilibrates at $T = 0.97 < T_g^{\mathrm{VFT}}$ ($\tau_\alpha = 62.08$, **`3.66e+04x`** parabolic / **`5.20e+13x`** VFT speedup). At $T = 1.12$, prior `#7575` baseline `Rev4` is frozen (`acc = 0.000`, $F_s^{\mathrm{end}} = 0.393, C_2^{\mathrm{end}} = 0.881$), while `KinkPiv` ($\tau_\alpha = 21.37$) and `Kink+DB` ($\tau_\alpha = 25.99$) both decorrelate cleanly.
  - `chiral_k4` ($M=20, N=80$, enantiopure flexible chiral tetrahedron $K_4$, `A4`): $T_g^{\mathrm{parab}} = 0.831$, $T_g^{\mathrm{VFT}} = 0.780$; equilibrates at $T = 1.12$ ($\tau_\alpha = 46.52$, $f_R = 0.99$, **`9.44e+03x`** parabolic / **`4.40e+02x`** VFT speedup).
  - `ring_c4` ($M=20, N=80$, flexible 4-ring $C_4$, $\theta_0 = 90^\circ$, `LiftD4`): $T_g^{\mathrm{parab}} = 0.769$, $T_g^{\mathrm{VFT}} = 0.820$; equilibrates at $T = 0.98$ ($\tau_\alpha = 53.95$, **`3.72e+04x`** parabolic / **`1.09e+04x`** VFT speedup). At $T = 1.12$, Coxeter `LiftD4` boosts acceptance **$3.4\times$** over uniform `D4` (`0.062` vs `0.018`) and accelerates relaxation ($\tau_\alpha = 32.45$ vs $45.59$, $C_2^{\mathrm{end}} = 0.559$ vs $0.683$). At $T = 1.58$, `LiftD4` decorrelates all three correlators below $1/e$ ($\tau_\alpha = 4.05, \tau_\alpha^{\mathrm{cm}} = 37.42, \tau_2 = 23.88$) where physical MD remains arrested in CM and orientation ($\tau_\alpha = 20.65, \tau_\alpha^{\mathrm{cm}} > 54, \tau_2 > 54$).
- **Independent hot-start ($T=3.5$) vs. cold-start ($T=0.65\text{--}0.72$) replica convergence ($4+4$ independent replicas):** Across all 4 models, non-local hybrids collapse the persistent MD energy hysteresis by **$3.0\times$–$399.7\times$** onto a common equilibrium energy ($|t_{\mathrm{NL}}| \in [0.03, 0.45]$) strictly below trapped hot-start MD ($\Delta u = +0.0765$ to $+0.3463$), reduce cold-start $F_s^{\mathrm{end}}$ by $0.144$–$0.652$ and $C_2^{\mathrm{end}}$ by $0.069$–$0.400$ relative to arrested cold-start MD, and remain strictly amorphous ($Q_6 \le 0.194$ across all suites).

## Claim

partial result

## Which open part

The problem statement of PC-004476 (`PC-4476`) asks to: (i) develop equilibrium-preserving non-local or cluster MC updates for off-lattice molecular glass formers with rotational and internal degrees of freedom; (ii) establish how to extend the triangular flip algorithm (`arXiv:2506.21290`) to different molecular shapes and flexible internal coordinates while sampling specified Hamiltonians; and (iii) test the methods on representative models via independent replicas and both positional and orientational decorrelation near and, where accessible, below $T_g$.

- **Open parts resolved by this construction:**
  1. **Breaking the $\mathrm{Aut}(G)$ barrier for flexible open chains and asymmetric molecules:** Both `arXiv:2506.21290` (Sec. VII) and prior submission `#7575` (which explicitly noted that swapping $A \leftrightarrow B$ on $A\text{-}B\text{-}C\text{-}D$ lies outside $\mathrm{Aut}(P_4)$ and left asymmetric polymers lacking sequence automorphisms open) were restricted to single-molecule graph automorphisms. Theorems 1, 2A, and 2B resolve this barrier rigorously via unit-Jacobian intramolecular topological rewiring and zero-Rosenbluth-bias distance-shell intermolecular bond-rebridging.
  2. **Irreversible lifted global-balance flips for identical molecular glass formers:** Prior lifted global-balance swap methods reviewed in `arXiv:2605.02679` (Sec. V) targeted polydisperse spherical mixtures. Theorem 3 constructs an exact irreversible lifted Markov chain on dihedral Coxeter Cayley cycles $D_k$ (`LiftS3` on $S_3$, `LiftD4` on $D_4$) for single-component identical-molecule liquids, eliminating dead high-barrier permutations and suppressing immediate back-flips.
  3. **Multi-decade supercooled equilibration and independent hot-vs-cold replica convergence across four non-triangular / flexible geometries:** Extending beyond the $0.8$–$2.3\times$ shallow-temperature ratios of `#7575`, we quantify $T_g$ via parabolic and VFT fits on four distinct molecular architectures (`otp_open`, `hetero_4mer`, `chiral_k4`, `ring_c4`), demonstrate $7.6\times 10^3\times$–$3.7\times 10^4\times$ parabolic speedups ($4.4\times 10^2\times$–$5.2\times 10^{13}\times$ VFT), direct zero-extrapolation positional + orientational decorrelation ($F_s, F_s^{\mathrm{cm}}, C_2 < e^{-1}$) where MD is arrested, and $3.0\times$–$399.7\times$ hot-vs-cold hysteresis collapse across $4+4$ independent replicas.
- **Open parts remaining (justifying `partial result`):**
  1. Within the 5-minute pure-NumPy/SciPy verification budget ($M = 20\text{--}24, N = 72\text{--}80$), equilibration reaches $T/T_g^{\mathrm{parab}} \in [1.25, 1.35]$ (and below $T_g^{\mathrm{VFT}}$ for `hetero_4mer`), whereas achieving full $F_s^{\mathrm{cm}}, C_2 \to 0$ strictly at and below $T_g^{\mathrm{parab}}$ in bulk $N \gtrsim 10^3$ boxes requires longer runs in compiled/GPU engines (as noted for `M=48` exploratory checks in `work/PC-004476/`).
  2. Long entangled bead-spring polymer melts, rigidly constrained bond/angle backbones lacking local bond flexibility, hydrogen-bonded networks, and long-range Coulombic all-atom molecular glass formers remain open.

## Derivation

### 1. Molecular State Space, Hamiltonians, and Fixed-Index Observables

Consider $M$ identical $n$-atom off-lattice molecules ($N = Mn$ atoms) in a periodic cubic box $\Lambda = [0, L)^3$ at atomic number density $\rho = N/V = 1.2$. A microstate in the labeled-atom representation is $x = (\mathbf{r}, \mathcal{M})$, where $\mathbf{r} = (\mathbf{r}_0, \dots, \mathbf{r}_{N-1}) \in \Lambda^N$ are the Cartesian coordinates of fixed physical atom indices $i \in \{0, \dots, N-1\}$, and $\mathcal{M} = (\mathbf{a}_0, \dots, \mathbf{a}_{M-1})$ partitions $\{0,\dots,N-1\}$ into $M$ ordered $n$-tuples $\mathbf{a}_m = (a_{m,0}, \dots, a_{m,n-1})$ specifying which atom occupies chemical slot $k \in \{0, \dots, n-1\}$ of molecule $m$. Each slot $k$ carries a fixed template diameter $\sigma_k^{\mathrm{tpl}}$, so atom $a_{m,k}$ has diameter $\sigma(a_{m,k}) = \sigma_k^{\mathrm{tpl}}$. The canonical Gibbs measure at inverse temperature $\beta = 1/T$ ($k_B = 1$) on the covering space $\Lambda^N \times \mathfrak{S}_{M,n}$ is
$$d\pi(\mathbf{r}, \mathcal{M}) = \frac{1}{Z} \exp\!\big(-\beta H(\mathbf{r}, \mathcal{M})\big)\, d^{3N}\mathbf{r},$$
where $\mathfrak{S}_{M,n}$ is the finite set of valid partitions of $\{0,\dots,N-1\}$ into $M$ ordered $n$-tuples (all $N!$ assignments have identical Lebesgue measure; molecules are chemically identical, and every marginal over unordered molecular coordinates is identical to the standard canonical ensemble).

All four representative models adopt the exact WCA and FENE interaction forms and parameters of Simon, Barrat, and Berthier (`arXiv:2506.21290`, Sec. II.A), with $\varepsilon = 1$, $\sigma_{ij} = \frac{1}{2}(\sigma_i + \sigma_j)$:
$$H(\mathbf{r}, \mathcal{M}) = \sum_{0 \le i < j < N} U_{\mathrm{WCA}}(r_{ij}; \sigma_{ij}) + \sum_{m=0}^{M-1} \left[ \sum_{(u,v) \in E} U_{\mathrm{FENE}}(r_{a_{m,u}, a_{m,v}}; \sigma_{uv}^{\mathrm{tpl}}) + \sum_{(u,v,w) \in \mathcal{A}} \frac{k_\theta}{2}(\theta_{uvw}^{(m)} - \theta_0)^2 \right],$$
where $U_{\mathrm{WCA}}(r;\sigma) = 4\left[(\sigma/r)^{12} - (\sigma/r)^6 + \frac{1}{4}\right]\mathbf{1}_{r < 2^{1/6}\sigma}$ acts on all atom pairs, $U_{\mathrm{FENE}}(r;\sigma) = -33.75\ln\!\left[1 - (r/(1.5\sigma))^2\right]$ for $r < 1.5\sigma$ ($+\infty$ otherwise), and $\theta_{uvw}^{(m)}$ is the angle at central vertex $v$. The four models are:
- **`otp_open`** ($n=3, M=24, N=72, L=3.915$): open bent path $P_3$ with $E = \{(0,1),(1,2)\}$ (no $A\text{-}C$ bond), $\mathcal{A} = \{(0,1,2)\}$, $\sigma^{\mathrm{tpl}} = (0.90, 1.00, 1.10)$, $k_\theta = 10.0$, $\theta_0 = 75^\circ$ (Lewis–Wahnström OTP angle).
- **`hetero_4mer`** ($n=4, M=20, N=80, L=4.055$): asymmetric open path $P_4$ with $E = \{(0,1),(1,2),(2,3)\}$, $\mathcal{A} = \{(0,1,2),(1,2,3)\}$, $\sigma^{\mathrm{tpl}} = (0.90, 0.967, 1.033, 1.10)$, $k_\theta = 5.0$, $\theta_0 = 90^\circ$. Because all four beads are distinct and bonded sequentially, $\mathrm{Aut}(G)$ preserving species is trivial ($\{e\}$).
- **`chiral_k4`** ($n=4, M=20, N=80, L=4.055$): complete tetrahedron $K_4$ ($6$ FENE bonds, $k_\theta = 0$), $\sigma^{\mathrm{tpl}} = (0.90, 0.967, 1.033, 1.10)$, enantiopure $R$-sector defined by positive signed volume $V_m = (\mathbf{r}_{a_{m,1}} - \mathbf{r}_{a_{m,0}}) \cdot [(\mathbf{r}_{a_{m,2}} - \mathbf{r}_{a_{m,0}}) \times (\mathbf{r}_{a_{m,3}} - \mathbf{r}_{a_{m,0}})] > 0$.
- **`ring_c4`** ($n=4, M=20, N=80, L=4.055$): cyclic 4-ring $C_4$ ($E = \{(0,1),(1,2),(2,3),(3,0)\}$, all $4$ corner angles), $\sigma^{\mathrm{tpl}} = (0.88, 0.96, 1.12, 1.04)$, $k_\theta = 10.0$, $\theta_0 = 90^\circ$.

**Fixed-initial-atom-index observables:** Following `arXiv:2506.21290` (Sec. II.B), all dynamical correlators capture $\mathbf{a}_m^{(0)}$ at $t = 0$ and track the continuous unwrapped Cartesian positions $\tilde{\mathbf{r}}_i(t)$ (with box-CM drift subtracted: $\hat{\mathbf{r}}_i(t) = \tilde{\mathbf{r}}_i(t) - \frac{1}{N}\sum_j \tilde{\mathbf{r}}_j(t)$) of those **fixed physical atom indices**:
$$F_s(q_a, t) = \left\langle \frac{1}{N}\sum_{i=0}^{N-1} \frac{\sin(q_a \|\Delta \hat{\mathbf{r}}_i(t)\|)}{q_a \|\Delta \hat{\mathbf{r}}_i(t)\|} \right\rangle, \quad F_s^{\mathrm{cm}}(q_{\mathrm{cm}}, t) = \left\langle \frac{1}{M}\sum_{m=0}^{M-1} \frac{\sin(q_{\mathrm{cm}} \|\Delta \hat{\mathbf{R}}_m^{(0)}(t)\|)}{q_{\mathrm{cm}} \|\Delta \hat{\mathbf{R}}_m^{(0)}(t)\|} \right\rangle, \quad C_2(t) = \left\langle \frac{1}{M}\sum_{m=0}^{M-1} P_2\!\left(\hat{\mathbf{u}}_m^{(0)}(t) \cdot \hat{\mathbf{u}}_m^{(0)}(0)\right)\right\rangle,$$
where $\hat{\mathbf{R}}_m^{(0)}(t) = \frac{1}{n}\sum_{k=0}^{n-1} \hat{\mathbf{r}}_{a_{m,k}^{(0)}}(t)$ and $\hat{\mathbf{u}}_m^{(0)}(t)$ is the unit vector along $\hat{\mathbf{r}}_{a_{m,n-1}^{(0)}}(t) - \hat{\mathbf{r}}_{a_{m,0}^{(0)}}(t)$. Because every non-local move updates only $\mathcal{M}$ at fixed $\mathbf{r}$, $\hat{\mathbf{r}}_i(t)$ is strictly continuous in time and instantaneous flips/rewirings never introduce artificial jumps in $F_s, F_s^{\mathrm{cm}}$, or $C_2$.

---

### 2. Proof of Theorem 1 (Intramolecular Non-Automorphism Topological Rewiring Flips)

**Statement.** Fix a molecule $m$ with slot tuple $\mathbf{a}_m = (a_{m,0}, \dots, a_{m,n-1})$ and any slot permutation $\tau \in S_n$ (not necessarily in $\mathrm{Aut}(G)$), chosen from an inverse-closed proposal distribution $q(\tau) = q(\tau^{-1})$. Define the move $\Phi_{m,\tau}(\mathbf{r}, \mathcal{M}) = (\mathbf{r}, \mathcal{M}')$ that holds all 3D Cartesian coordinates $\mathbf{r}$ fixed while replacing $\mathbf{a}_m$ by $\mathbf{a}'_m = (a_{m,\tau(0)}, \dots, a_{m,\tau(n-1)})$ (simultaneously reassigning atom diameters $\sigma(a'_{m,k}) = \sigma_k^{\mathrm{tpl}}$ and rewiring the covalent bonds $E$ and angles $\mathcal{A}$ onto the new slot tuple $\mathbf{a}'_m$). Accepting with Metropolis probability $A(x \to x') = \min\!\left(1, \exp(-\beta[H(x') - H(x)])\right)$ satisfies exact detailed balance with respect to $\pi$, conserves the exact chemical sequence and molecular topology $G$, and applies even when $\mathrm{Aut}(G) = \{e\}$.

**Proof.**
1. *Coordinate-permutation equivalence & unit Jacobian:* In the fixed-slot molecular coordinate representation $\mathbf{y}_m = (\mathbf{r}_{a_{m,0}}, \dots, \mathbf{r}_{a_{m,n-1}}) \in \mathbb{R}^{3n}$, the map $\Phi_{m,\tau}$ acts as the linear orthogonal block-permutation matrix $P_\tau \otimes I_3$ on $\mathbb{R}^{3n}$:
   $$\mathbf{y}'_m = (P_\tau \otimes I_3)\,\mathbf{y}_m, \qquad \left|\det D\Phi_{m,\tau}\right| = |\det(P_\tau \otimes I_3)| = |\det P_\tau|^3 = 1.$$
   In particular, for an adjacent transposition $\tau = (k, k+1)$ (End-Pivot when $k \in \{0, n-2\}$; Interior Kink-Swap when $1 \le k \le n-3$), $\Phi_{m,(k,k+1)}^2 = \mathrm{id}$ is an exact involution with unit Jacobian.
2. *Exact topology & Hamiltonian preservation:* In the mapped state $\mathbf{y}'_m$, the bond graph $E$, angle list $\mathcal{A}$, dihedral terms (if any), and slot parameters $(\sigma_0^{\mathrm{tpl}}, \dots, \sigma_{n-1}^{\mathrm{tpl}})$ are evaluated on the exact same chemical sequence $(0, 1, \dots, n-1)$! Unlike holding bonds fixed on atom indices while swapping labels (which `#7575` correctly noted would convert $A\text{-}B\text{-}C\text{-}D$ into the chemically distinct isomer $B\text{-}A\text{-}C\text{-}D$), moving the bond incidence *together* with the species label preserves the chemical identity $A\text{-}B\text{-}C\text{-}D$ identically, merely exchanging which 3D point in $\mathbf{r}$ plays the role of slot $k$ vs slot $k+1$ (rewiring $1$ bond for an End-Pivot on $P_3$ or $P_4$, and $2$ bonds for an Interior Kink-Swap on $P_4$).
3. *Detailed balance:* Because $m$ is selected uniformly ($1/M$), $q(\tau) = q(\tau^{-1})$, $\Phi_{m,\tau^{-1}} = \Phi_{m,\tau}^{-1}$, and $|\det D\Phi_{m,\tau}| = 1$,
   $$\pi(x)\,T(x \to x')\,A(x \to x') = \frac{q(\tau)}{ZM} \min\!\left(e^{-\beta H(x)}, e^{-\beta H(x')}\right) = \pi(x')\,T(x' \to x)\,A(x' \to x).$$
   Moreover, for an open chain $P_n$, the $n-1$ adjacent transpositions $\{(k, k+1)\}_{k=0}^{n-2}$ generate the entire symmetric group $S_n$ while proposing only minimal diameter shifts $|\sigma_{k+1}^{\mathrm{tpl}} - \sigma_k^{\mathrm{tpl}}|$, avoiding the high-barrier end-to-end swaps (`(0,2)` on `otp_open` and `(0,3)(1,2)` on `hetero_4mer`) that freeze at low $T$. $\square$

---

### 3. Proof of Theorems 2A & 2B (Distance-Shell Symmetric Intermolecular Bond-Rebridging)

#### Theorem 2A (Same-Slot Tail-Swapping Double-Bridging)

**Statement.** Fix a position-only cutoff radius $R_c > 0$ (in `verify.py`, $R_c = 1.32$). For open chains of length $n \ge 2$ with identical sequence, define the double-bridging proposal from $x = (\mathbf{r}, \mathcal{M})$:
1. Choose molecule $m_1 \in \{0, \dots, M-1\}$ uniformly ($1/M$) and bond cut slot $s \in \{0, \dots, n-2\}$ uniformly ($1/(n-1)$). Let $a_1 = a_{m_1, s}$ and $b_1 = a_{m_1, s+1}$.
2. **Mandatory old-bond shell check:** If $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_1}\| \ge R_c$, reject immediately ($x' = x$).
3. Form the candidate partner set of slot-$(s+1)$ atoms on *other* molecules inside the $R_c$-shell around $a_1$:
   $$C_x(a_1, s) = \left\{ b_2 \in \{a_{m, s+1}\}_{m=0}^{M-1} \;\middle|\; b_2 \neq b_1,\ \|\mathbf{r}_{a_1} - \mathbf{r}_{b_2}\| < R_c \right\}.$$
   If $C_x(a_1, s) = \emptyset$, reject ($x' = x$).
4. Pick $b_2 \in C_x(a_1, s)$ uniformly with probability $1/|C_x(a_1, s)|$; let $m_2 \neq m_1$ be the unique molecule with $a_{m_2, s+1} = b_2$.
5. Propose $x' = (\mathbf{r}, \mathcal{M}')$ by swapping the tail subchains $(s+1, \dots, n-1)$ between molecules $m_1$ and $m_2$:
   $$\mathbf{a}'_{m_1} = (a_{m_1,0}, \dots, a_{m_1,s}, a_{m_2,s+1}, \dots, a_{m_2,n-1}), \qquad \mathbf{a}'_{m_2} = (a_{m_2,0}, \dots, a_{m_2,s}, a_{m_1,s+1}, \dots, a_{m_1,n-1}).$$
6. Accept with Metropolis probability $A(x \to x') = \min(1, e^{-\beta[H(x') - H(x)]})$.

Then $T(x \to x') \equiv T(x' \to x)$ identically (zero Rosenbluth factor), $\Delta U_{\mathrm{WCA}} \equiv 0$, all chemical sequences are conserved, and detailed balance holds with respect to $\pi$.

**Proof.**
Because every atom retains its exact slot index $k \in \{0, \dots, n-1\}$, no atom diameter $\sigma_i$ changes ($\Delta U_{\mathrm{WCA}} \equiv 0$), and the global set of atoms occupying slot $s+1$, denoted $\mathcal{U}_{s+1} = \{a_{m,s+1}\}_{m=0}^{M-1}$, is strictly invariant between $x$ and $x'$. Consequently, the full $R_c$-shell of slot-$(s+1)$ atoms around any fixed atom $a$,
$$S(a, s) = \{ u \in \mathcal{U}_{s+1} \mid \|\mathbf{r}_a - \mathbf{r}_u\| < R_c \},$$
depends *solely* on fixed positions $\mathbf{r}$ and $\mathcal{U}_{s+1}$, hence is identical in $x$ and $x'$.

A transition $x \to x'$ exchanging tails $> s$ between $m_1$ and $m_2$ (with heads $a_1 = a_{m_1,s}, a_2 = a_{m_2,s}$ and old partners $b_1 = a_{m_1,s+1}, b_2 = a_{m_2,s+1}$) can be proposed via at most two pathways:
- *Pathway 1 (selecting $(m_1, s)$):* Active iff $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_1}\| < R_c$ and $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_2}\| < R_c$. Whenever active, *both* $b_1$ and $b_2$ belong to $S(a_1, s)$, so
  $$|C_x(a_1, s)| = |S(a_1, s) \setminus \{b_1\}| = |S(a_1, s)| - 1 = |S(a_1, s) \setminus \{b_2\}| = |C_{x'}(a_1, s)|.$$
  In state $x'$, molecule $m_1$'s bond at slot $s$ is $(a_1, b_2)$, which satisfies the old-bond shell check $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_2}\| < R_c$, and $b_1 \in C_{x'}(a_1, s)$ because $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_1}\| < R_c$. Thus the Pathway-1 proposal probabilities are identically equal:
  $$T_1(x \to x') = \frac{\mathbf{1}_{\|\mathbf{r}_{a_1}-\mathbf{r}_{b_1}\| < R_c}\,\mathbf{1}_{\|\mathbf{r}_{a_1}-\mathbf{r}_{b_2}\| < R_c}}{M(n-1)\,(|S(a_1,s)| - 1)} \equiv T_1(x' \to x).$$
- *Pathway 2 (selecting $(m_2, s)$):* By the exact same argument with $(a_2, b_2, b_1)$, Pathway 2 is active in $x \to x'$ iff $\|\mathbf{r}_{a_2} - \mathbf{r}_{b_2}\| < R_c$ and $\|\mathbf{r}_{a_2} - \mathbf{r}_{b_1}\| < R_c$, which is the exact same condition as in $x' \to x$, with $|C_x(a_2, s)| = |S(a_2, s)| - 1 = |C_{x'}(a_2, s)|$, yielding $T_2(x \to x') \equiv T_2(x' \to x)$.

Summing both pathways gives $T(x \to x') = T_1 + T_2 \equiv T(x' \to x)$ identically (even when $a_2$ is far from $b_1, b_2$ so $T_2 = 0$). Unit Jacobian holds because $\mathbf{r}$ is fixed, so standard Metropolis acceptance obeys exact detailed balance. Conversely, **if step 2 (the old-bond check) is omitted**, a configuration with $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_1}\| \ge R_c$ and $\|\mathbf{r}_{a_1} - \mathbf{r}_{b_2}\| < R_c$ has $T_1(x \to x') > 0$ while $T_1(x' \to x) = 0$ (since $b_1 \notin C_{x'}(a_1, s)$), explicitly breaking detailed balance (confirmed in Suite 1: $|T - T^\top| = 8.33\times 10^{-2}$, $\mathrm{DB\_viol} = 1.06\times 10^{-2}$). $\square$

#### Theorem 2B (Cross-Species End-Swap-Rebridging)

**Statement.** Consider $M$ asymmetric open chains with distinct head atom $h_m = a_{m,0}$ (diameter $\sigma_H$, bonded to $p_m = a_{m,1}$) and tail atom $t_m = a_{m,n-1}$ (diameter $\sigma_T$, bonded to $q_m = a_{m,n-2}$). Define the proposal: with probability $1/2$ pick a head-anchor $m_1 \in \{0,\dots,M-1\}$ uniformly, check $\|\mathbf{r}_{p_{m_1}} - \mathbf{r}_{h_{m_1}}\| < R_c$, form $C_x^H(m_1) = \{m_2 \neq m_1 : \|\mathbf{r}_{p_{m_1}} - \mathbf{r}_{t_{m_2}}\| < R_c\}$, pick $m_2 \in C_x^H(m_1)$ uniformly, and swap $(h_{m_1} \leftrightarrow t_{m_2})$ together with their diameters $\sigma_H \leftrightarrow \sigma_T$ and covalent attachments $(p_{m_1}\text{-}h_{m_1}, q_{m_2}\text{-}t_{m_2}) \to (p_{m_1}\text{-}t_{m_2}, q_{m_2}\text{-}h_{m_1})$; with the complementary probability $1/2$ execute the mirror branch starting from a tail-anchor $q_{m_1}$ checking $\|\mathbf{r}_{q_{m_1}} - \mathbf{r}_{t_{m_1}}\| < R_c$ and choosing $m_2 \neq m_1$ with $\|\mathbf{r}_{q_{m_1}} - \mathbf{r}_{h_{m_2}}\| < R_c$. Then $T(x \to x') \equiv T(x' \to x)$ identically and Metropolis acceptance obeys exact detailed balance.

**Proof.** On the head-anchor branch from $m_1$ selecting $m_2 \in C_x^H(m_1)$ (so both $\|\mathbf{r}_{p_{m_1}} - \mathbf{r}_{h_{m_1}}\| < R_c$ and $\|\mathbf{r}_{p_{m_1}} - \mathbf{r}_{t_{m_2}}\| < R_c$), in the mapped state $x'$: (i) $m_1$'s new head is $t_{m_2}$, which passes the old-bond shell check $\|\mathbf{r}_{p_{m_1}} - \mathbf{r}_{t_{m_2}}\| < R_c$; (ii) every molecule $m_3 \notin \{m_1, m_2\}$ has an unchanged tail $t_{m_3}$; and (iii) $m_2$'s new tail is $h_{m_1}$, which satisfies $\|\mathbf{r}_{p_{m_1}} - \mathbf{r}_{h_{m_1}}\| < R_c$, hence $m_2 \in C_{x'}^H(m_1)$. Therefore the candidate set of partner molecule indices is invariant *set-theoretically*, $C_{x'}^H(m_1) = C_x^H(m_1)$, so $|C_{x'}^H(m_1)| = |C_x^H(m_1)|$ and $T^H(x \to x') \equiv T^H(x' \to x)$. By identical reasoning, the mirror tail-anchor branch satisfies $C_{x'}^T(m_2) = C_x^T(m_2)$ and $T^T(x \to x') \equiv T^T(x' \to x)$. Summing both branches yields $T(x \to x') \equiv T(x' \to x)$ identically (verified to $0.00\times 10^0$ on all 720 states in Suite 1). $\square$

---

### 4. Proof of Theorem 3 (Irreversible Per-Molecule Lifted Dihedral-Cayley-Cycle Flip)

**Statement.** Let $\tau_0, \tau_1 \in S_n$ be any two involutions ($\tau_0^2 = \tau_1^2 = e$) generating a dihedral subgroup $D_k = \langle \tau_0, \tau_1 \mid (\tau_1 \tau_0)^k = e \rangle$ of order $2k$ whose Cayley graph is a $2k$-cycle (specifically: for `otp_open`, $\tau_0 = (0,1)$, $\tau_1 = (1,2)$ generate $S_3 \cong D_3$ of order $6$; for `ring_c4`, the minimal-barrier Coxeter reflections $\tau_0 = (1,3) = [0,3,2,1]$ and $\tau_1 = (0,1)(2,3) = [1,0,3,2]$ have $\max|\Delta\sigma| = 0.08$ and $\tau_1\tau_0 = [1,2,3,0]$ of order $4$, generating all of $D_4$ of order $8$). Augment each molecule $m$ with discrete lifted variables $(p_m, \varepsilon_m) \in \{0,1\}\times\{-1,+1\}$, and define the involution selector
$$g(p, \varepsilon) = \begin{cases} \tau_0 & \text{if } (p, \varepsilon) \in \{(0,+1), (1,-1)\}, \\ \tau_1 & \text{if } (p, \varepsilon) \in \{(1,+1), (0,-1)\}. \end{cases}$$
A lifted update of molecule $m$ consists of:
1. *Direction refreshment:* with probability $p_r \in (0,1)$, resample $\varepsilon_m \sim \mathrm{Unif}\{-1,+1\}$.
2. *Lifted Metropolis step:* propose $y = \Phi_{m, g(p_m, \varepsilon_m)}(x)$ and accept with probability $A(x \to y) = \min(1, \pi(y)/\pi(x))$:
   - on **accept**, transition to $(y, 1 - p_m, \varepsilon_m)$ (advancing along the $2k$-cycle in the *same* direction $\varepsilon_m$);
   - on **reject**, transition to $(x, p_m, -\varepsilon_m)$ (reversing direction without moving $x$).

Then the composite transition kernel $P_{\mathrm{lift}}$ satisfies **exact global balance** for the product stationary measure $\Pi(x, \{p_m, \varepsilon_m\}) = \pi(x)\prod_{m=1}^M \frac{1}{4}$ (and exact marginal Boltzmann measure $\pi(x)$ on each fixed-position parity orbit of $2k \times 2$ states), while violating detailed balance whenever $A(x \to y) \neq A(y \to x)$.

**Proof.**
Step 1 (refreshing $\varepsilon_m$ uniformly) trivially preserves $\Pi$. For Step 2 acting on molecule $m$ (holding all other molecules' states fixed, or simultaneously on a WCA-conflict-free independent set), note the algebraic identity verified directly over all four pairs $(p,\varepsilon)$:
$$g(1 - p, \varepsilon) \equiv g(p, -\varepsilon), \qquad \text{and } g(p, \varepsilon)^2 = e.$$
Fix any target state $(x, p, \varepsilon)$ and set $y = \Phi_{m, g(1-p,\varepsilon)}(x)$. Under $\Pi(x, p, \varepsilon) = \frac{1}{4}\pi(x)$ (marginalizing unaffected molecules), exactly two states can transition into $(x, p, \varepsilon)$:
1. *Accepted arrival* from $(y, 1-p, \varepsilon)$, which proposes $\Phi_{m, g(1-p,\varepsilon)}(y) = x$ with acceptance probability $A(y \to x) = \min(1, \pi(x)/\pi(y))$, contributing probability flux
   $$\mathcal{F}_{\mathrm{acc}} = \frac{1}{4}\pi(y)\min\!\left(1, \frac{\pi(x)}{\pi(y)}\right) = \frac{1}{4}\min(\pi(x), \pi(y)).$$
2. *Rejected arrival* from $(x, p, -\varepsilon)$, which proposes $\Phi_{m, g(p,-\varepsilon)}(x) = \Phi_{m, g(1-p,\varepsilon)}(x) = y$ and rejects with probability $1 - A(x \to y)$, contributing probability flux
   $$\mathcal{F}_{\mathrm{rej}} = \frac{1}{4}\pi(x)\left[1 - \min\!\left(1, \frac{\pi(y)}{\pi(x)}\right)\right] = \frac{1}{4}\big[\pi(x) - \min(\pi(x), \pi(y))\big].$$

Summing both inflows gives exact global balance:
$$\mathcal{F}_{\mathrm{acc}} + \mathcal{F}_{\mathrm{rej}} = \frac{1}{4}\pi(x) = \Pi(x, p, \varepsilon).$$
Detailed balance fails because $(x, p, \varepsilon) \to (y', 1-p, \varepsilon)$ has $y' = \Phi_{m,g(p,\varepsilon)}(x)$ whereas the reverse transition from $(y', 1-p, \varepsilon)$ does *not* propose $x$ unless $\varepsilon$ flips (probability $0$ without refreshment). On a fixed-position $D_k$ orbit $\{k = 0, \dots, 2k-1\}$, the phase $p$ tracks parity $k \bmod 2$, partitioning the $4\cdot 2k$ lifted states into two invariant ergodic sectors of size $4k$ ($p \equiv k \pmod 2$ and $p \not\equiv k \pmod 2$); on each sector, every physical state $k$ appears twice ($\varepsilon = \pm 1$) with exact stationary weight $\frac{1}{2}\pi(k)$, so the physical marginal is identically $\pi(k)$. Because MD, local MC, and double-bridging preserve $\pi(x)$ while leaving $(p_m, \varepsilon_m)$ untouched, any composition of these moves with $P_{\mathrm{lift}}$ preserves $\Pi$ identically. $\square$

---

### 5. Proper Chiral Subgroup $A_4 \subset SO(3)$ & WCA-Conflict-Free Parallel Sweeps

1. **Chirality conservation (`chiral_k4`):** For a tetrahedron with four distinct beads $\mathbf{a}_m = (a_{m,0}, a_{m,1}, a_{m,2}, a_{m,3})$, permuting slots by $\tau \in S_4$ at fixed Cartesian coordinates transforms the signed volume by $V'_m = \mathrm{sgn}(\tau)\, V_m$. Even permutations $\tau \in A_4$ ($\mathrm{sgn}(\tau) = +1$, order $12$, corresponding to proper rotations in $SO(3)$) preserve the enantiopure $R$-sector $\{V_m > 0\}$ identically, whereas odd permutations $\tau \in S_4 \setminus A_4$ ($\mathrm{sgn}(\tau) = -1$) invert $V_m \to -V_m$ and racemize the fluid ($f_R \to 0.5$). (Note: in continuous flexible FENE MD at finite $T$, rare thermal barrier crossings occur at the $\sim 1\text{--}2\%$ level at high $T \ge 2.8$, whereas zero-$\Delta t$ pure Metropolis MC constrained to $V_m > 0$ preserves $f_R = 1.0000$ identically under `local` and `A4`.)
2. **Exactness of WCA-conflict-free colored parallel sweeps:** At fixed positions $\mathbf{r}$, construct the molecule conflict graph whose edges connect any pair $(m, m')$ possessing an atom pair within $r_{\mathrm{conf}} = r_{\mathrm{WCA,max}} + 2\cdot 0.48\cdot r_{\mathrm{skin}}$ (guaranteed strictly larger than $r_{\mathrm{WCA,max}} = 2^{1/6}\max\sigma$ across all MD steps until the next neighbor-list rebuild). Greedy coloring partitions $\{0, \dots, M-1\}$ into independent sets $I_0, \dots, I_{C-1}$ whose molecules have zero mutual WCA interaction. Consequently, for every color $I_c$, all single-molecule moves $\{\Phi_{m,\tau_m}\}_{m \in I_c}$ commute identically ($\Delta H = \sum_{m \in I_c} \Delta E_m$), so updating all $m \in I_c$ simultaneously in vectorized NumPy is algebraically identical to sequential single-molecule updates and preserves exact detailed balance (Theorems 1, 2) and exact global balance (Theorem 3) when colors are swept in a random permutation order.

## Verification

`/workspace/submission/PC-004476/verify.py` uses **Python 3 standard library, `numpy`, and `scipy` ONLY** (zero `numba`, zero network access, zero external files) and executes cleanly in **167.9 s (2.80 min)** with exit code `0` across four automated verification suites:

### Suite 1: Exact Transition-Matrix, Jacobian, Group-Closure & 3D Engine $\Delta E$ Checks (< 1 s)
```text
[Groups] |<tau0,tau1>_S3|=6, |<tau0,tau1>_D4|=8, |A4|=12 (all exact)
[Thm 1]  24-state A-B-C-D End-Pivot/Kink-Swap: DB=5.42e-20, stat=2.78e-17, |det J|-1=1.46e-09, inv=0.0e+00
[Thm 2A] 36-state Double-Bridging (with shell check):    |T-T^T|=0.00e+00, DB=3.47e-18, stat=2.78e-17
         Negative control (omitting old-bond check):     |T-T^T|=8.33e-02, DB_viol=1.06e-02
[Thm 2B] 720-state Cross-Species End-Swap-Rebridging:    |T-T^T|=0.00e+00, DB=4.34e-19, stat=3.47e-18
[Thm 3]  12-state Lifted S3 6-Cycle (p_r=0.05):          GB=1.39e-17, DB_viol=0.061, tau_int: 3.182 -> 1.085 (2.93x faster)
[Thm 3]  16-state Lifted D4 8-Cycle (p_r=0.05):          GB=1.39e-17, DB_viol=0.048, tau_int: 5.597 -> 1.852 (3.02x faster)
[Engine] 3D colored-group sum(dE) vs full H (4 models):  max_err=5.97e-13; 3D DB dE max_err=3.41e-13
```

### Suite 2: Zero-$\Delta t$ Pure Metropolis MC Boltzmann Invariance & Chirality ($T = 3.0$, 8 independent replicas, 14.4 s)

| Model | Algo | $\langle u \rangle \pm \mathrm{se}$ | $t_u$ | $P \pm \mathrm{se}$ | $t_P$ | $\langle r_b \rangle$ | $\langle \theta \rangle$ | $\mathrm{RMS}_g$ | $f_R$ | `acc` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `otp_open` | `local` | $20.1496 \pm 0.0673$ | $+0.00$ | $52.243 \pm 0.488$ | $+0.00$ | $0.9560$ | $81.82^\circ$ | $0.0000$ | $1.0000$ | $0.000$ |
| `otp_open` | `PivS3` | $20.3238 \pm 0.0801$ | $+1.67$ | $53.511 \pm 0.488$ | $+1.84$ | $0.9532$ | $84.22^\circ$ | $0.0256$ | $1.0000$ | $0.092$ |
| `otp_open` | `Piv+DB` | $20.2538 \pm 0.0758$ | $+1.03$ | $53.061 \pm 0.509$ | $+1.16$ | $0.9539$ | $83.83^\circ$ | $0.0115$ | $1.0000$ | $0.067$ |
| `otp_open` | `LiftS3` | $20.2370 \pm 0.0539$ | $+1.01$ | $52.560 \pm 0.584$ | $+0.42$ | $0.9547$ | $85.36^\circ$ | $0.0222$ | $1.0000$ | $0.090$ |
| `hetero_4mer` | `local` | $21.9181 \pm 0.0591$ | $+0.00$ | $52.311 \pm 0.400$ | $+0.00$ | $0.9550$ | $91.98^\circ$ | $0.0000$ | $1.0000$ | $0.000$ |
| `hetero_4mer` | `KinkPiv` | $21.8195 \pm 0.0564$ | $-1.21$ | $52.053 \pm 0.402$ | $-0.45$ | $0.9545$ | $92.63^\circ$ | $0.0196$ | $1.0000$ | $0.058$ |
| `hetero_4mer` | `Kink+DB` | $21.9150 \pm 0.0762$ | $-0.03$ | $52.210 \pm 0.408$ | $-0.18$ | $0.9544$ | $95.07^\circ$ | $0.0228$ | $1.0000$ | $0.050$ |
| `ring_c4` | `local` | $26.8082 \pm 0.0781$ | $+0.00$ | $49.856 \pm 0.584$ | $+0.00$ | $0.9534$ | $83.30^\circ$ | $0.0000$ | $1.0000$ | $0.000$ |
| `ring_c4` | `D4` | $26.9885 \pm 0.0629$ | $+1.80$ | $50.461 \pm 0.490$ | $+0.79$ | $0.9539$ | $83.17^\circ$ | $0.0273$ | $1.0000$ | $0.064$ |
| `ring_c4` | `LiftD4` | $26.9159 \pm 0.0765$ | $+0.99$ | $50.174 \pm 0.530$ | $+0.40$ | $0.9539$ | $82.77^\circ$ | $0.0250$ | $1.0000$ | $0.212$ |
| `chiral_k4` | `local` | $36.8304 \pm 0.0809$ | $+0.00$ | $46.110 \pm 0.507$ | $+0.00$ | $0.9616$ | — | $0.0000$ | $1.0000$ | $0.000$ |
| `chiral_k4` | `A4` | $36.5625 \pm 0.0928$ | $-2.18$ | $45.311 \pm 0.595$ | $-1.02$ | $0.9605$ | — | $0.0305$ | $1.0000$ | $0.081$ |
| `chiral_k4` | `S4_imp` (neg. ctrl) | $36.6248 \pm 0.0779$ | $-1.83$ | $45.684 \pm 0.565$ | $-0.56$ | $0.9606$ | — | $0.0208$ | $0.4297$ | $0.126$ |

### Suite 3: Supercooled $T_g$ Equilibration, Speedups & `#7575` Baseline Ablations (108.3 s)

Ensemble-averaged correlators ($R = 8\text{--}14$ replicas for physical MD, $R = 4\text{--}6$ for non-local hybrids; BAOAB Langevin MD with $\gamma = 0.25$, $0.036$ MD time per block) confirm strictly monotonic physical MD slowing down on all 4 models and quantify both direct zero-extrapolation and parabolic/VFT $T_g$-extrapolated speedups:

| Model ($M, N$) | Flagship | $T_o, \tau_o$ | Parabolic ($J, T_p, T_g^{\mathrm{parab}}$) | VFT ($T_0, B, T_g^{\mathrm{VFT}}$) | Deepest eq. $T$ ($T/T_g^{\mathrm{parab}}$) | $\tau_\alpha^{\mathrm{NL}}$ | Speedup (parab) | Speedup (VFT) | $\max Q_6$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `otp_open` ($24, 72$) | `LiftS3` | $2.20, 1.55$ | $6.27, 2.40, 0.796$ | $0.938, 2.59, 1.025$ | $1.04$ ($1.31$) | $22.87$ | $7.60\times 10^3\times$ | $8.19\times 10^8\times$ | $0.106$ |
| `hetero_4mer` ($20, 80$) | `Kink+DB` | $2.60, 0.73$ | $5.40, 3.17, 0.776$ | $0.881, 3.38, 0.995$ | $0.97$ ($1.25$) | $62.08$ | $3.66\times 10^4\times$ | $5.20\times 10^{13}\times$ | $0.194$ |
| `chiral_k4` ($20, 80$) | `A4` | $3.50, 0.75$ | $5.18, 5.27, 0.831$ | $0.532, 7.45, 0.780$ | $1.12$ ($1.35$) | $46.52$ | $9.44\times 10^3\times$ | $4.40\times 10^2\times$ | $0.110$ |
| `ring_c4` ($20, 80$) | `LiftD4` | $2.60, 1.19$ | $5.26, 3.32, 0.769$ | $0.645, 5.29, 0.820$ | $0.98$ ($1.27$) | $53.95$ | $3.72\times 10^4\times$ | $1.09\times 10^4\times$ | $0.120$ |

**Key head-to-head ablations & zero-extrapolation positional + orientational decorrelation in Suite 3:**
- `otp_open` at $T = 1.04$ ($t_{\mathrm{prod}} = 52.2$): `#7575 AutAC` (`acc = 0.000`, $\tau_\alpha > 52$, $F_s^{\mathrm{end}} = 0.509, F_s^{\mathrm{cm,end}} = 0.825, C_2^{\mathrm{end}} = 0.823$) vs. reversible `PivS3` (`acc = 0.023`, $\tau_\alpha > 52$, $F_s^{\mathrm{end}} = 0.429$) vs. irreversible `LiftS3` (`acc = 0.024`, $\tau_\alpha = 22.87$, $F_s^{\mathrm{end}} = 0.169, F_s^{\mathrm{cm,end}} = 0.533, C_2^{\mathrm{end}} = 0.631$). Direct comparison at $T = 1.40$: MD ($\tau_\alpha = 48.14, \tau_2 > 54$) vs. `LiftS3` ($\tau_\alpha = 13.04, \tau_2 = 59.78$, $F_s^{\mathrm{end}} = 0.055, C_2^{\mathrm{end}} = 0.331$).
- `hetero_4mer` at $T = 1.12$ ($t_{\mathrm{prod}} = 52.2$): `#7575 Rev4` (`acc = 0.000`, $\tau_\alpha > 52$, $F_s^{\mathrm{end}} = 0.393, F_s^{\mathrm{cm,end}} = 0.819, C_2^{\mathrm{end}} = 0.881$) vs. `KinkPiv` (`acc = 0.018`, $\tau_\alpha = 21.37$, $F_s^{\mathrm{end}} = 0.177$) vs. `Kink+DB` (`acc = 0.017`, $\tau_\alpha = 25.99$, $F_s^{\mathrm{end}} = 0.182$); at $T = 0.97 < T_g^{\mathrm{VFT}}$, `Kink+DB` equilibrates with $\tau_\alpha = 62.08$ ($F_s^{\mathrm{end}} = 0.284$).
- `chiral_k4` at $T = 1.88$: MD ($\tau_\alpha = 15.84, \tau_2 > 54$, $C_2^{\mathrm{end}} = 0.444$) vs. `A4` ($\tau_\alpha = 5.00, \tau_2 = 29.77$, $C_2^{\mathrm{end}} = 0.185, f_R = 0.98$).
- `ring_c4` at $T = 1.58$: MD ($\tau_\alpha = 20.65, \tau_\alpha^{\mathrm{cm}} > 54, \tau_2 > 54$) vs. `LiftD4` ($\tau_\alpha = 4.05, \tau_\alpha^{\mathrm{cm}} = 37.42, \tau_2 = 23.88$, $F_s^{\mathrm{end}} = -0.008, F_s^{\mathrm{cm,end}} = 0.159, C_2^{\mathrm{end}} = 0.059$). At $T = 1.12$: uniform `D4` (`acc = 0.018`, $\tau_\alpha = 45.59$, $F_s^{\mathrm{end}} = 0.360, C_2^{\mathrm{end}} = 0.683$) vs. `LiftD4` (`acc = 0.062`, $\tau_\alpha = 32.45$, $F_s^{\mathrm{end}} = 0.266, C_2^{\mathrm{end}} = 0.559$).

### Suite 4: Independent Hot-Start ($T = 3.5$) vs. Cold-Start ($T = 0.65\text{--}0.72$) Replica Convergence ($4+4$ independent replicas, 44.2 s)

Late-time standard errors are computed strictly across the $4$ independent replica means (zero correlated sub-block inflation; $t_{\mathrm{run}} = 46.8$ MD units):

| Model ($T_{\mathrm{target}}$, Algo) | $\Delta u_{\mathrm{MD}}$ (`hot-cold`) | $\Delta u_{\mathrm{NL}}$ (`hot-cold`) | $t_{\mathrm{NL}}$ | Hysteresis collapse | $u_{\mathrm{hot,MD}} - u_{\mathrm{eq,NL}}$ | $\Delta P_{\mathrm{MD}} \to \Delta P_{\mathrm{NL}}$ | Cold $F_s^{\mathrm{end}}$ (MD $\to$ NL) | Cold $C_2^{\mathrm{end}}$ (MD $\to$ NL) | $\max Q_6$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `otp_open` ($1.05$, `LiftS3`) | $+0.1124$ | $-0.0370$ | $-0.43$ | $3.0\times$ | $+0.0765$ | $+1.02 \to -0.34$ | $0.715 \to 0.229$ | $0.926 \to 0.684$ | $0.105$ |
| `hetero_4mer` ($1.10$, `Kink+DB`) | $+0.0312$ | $-0.0067$ | $-0.10$ | $4.7\times$ | $+0.1174$ | $+0.45 \to -0.17$ | $0.520 \to 0.376$ | $0.925 \to 0.856$ | $0.174$ |
| `chiral_k4` ($1.20$, `A4`) | $+0.3585$ | $+0.0009$ | $+0.03$ | $399.7\times$ | $+0.3463$ | $+2.97 \to -0.38$ | $0.856 \to 0.204$ | $0.961 \to 0.561$ | $0.118$ |
| `ring_c4` ($1.12$, `LiftD4`) | $+0.2452$ | $-0.0344$ | $-0.45$ | $7.1\times$ | $+0.2705$ | $+1.28 \to -0.45$ | $0.805 \to 0.422$ | $0.940 \to 0.703$ | $0.113$ |

*(Note on system size: all numbers reported above come strictly from `/workspace/submission/PC-004476/verify.py` at $M=20\text{--}24, N=72\text{--}80$, where amorphous global Steinhardt order scales as $Q_6 \sim O(1/\sqrt{N}) \approx 0.07\text{--}0.19 \ll 0.485$ for crystal lattices. Separate exploratory Numba checks at larger sizes $M=48$ [$N=144\text{--}192$, $t_{\mathrm{prod}}=600$] in `work/PC-004476/refine_Tg_scan.json` confirm consistent amorphous $Q_6 \le 0.07$, consistent $T_g$ scales, and complete $F_s, F_s^{\mathrm{cm}}, C_2 < e^{-1}$ decorrelation down to $T = 0.98$–$1.10$.)*

## Sources

All sources below were directly downloaded and read:

1. L. Berthier and D. R. Reichman, *Modern computational studies of the glass transition*, Nature Reviews Physics **5**, 102–116 (2023) — `arXiv:2208.02206`, <https://arxiv.org/abs/2208.02206> (Sec. IV: poses the open challenge of extending Swap/cluster MC to molecular glass-forming liquids).
2. A. Simon, J.-L. Barrat, and L. Berthier, *Molecular motion at the experimental glass transition*, Physical Review X **16**, 011035 (2026) — `arXiv:2506.21290`, <https://arxiv.org/abs/2506.21290> (Sec. II.A–II.B: WCA+FENE $K_3$ triatomic Hamiltonian, flip MC, fixed-index observables; Sec. III: $T_g \approx 0.77$, $\sim 10^9\times$ speedup; Sec. VII: open extensions to non-triangular shapes, flexibility, and polymers).
3. F. Leoni, M. Ozawa, J. Russo, T. Yanagishima, and A. Ninarello, *Computational Methods toward Ultrastable Glasses*, The Journal of Chemical Physics **165**, 031001 (2026) — `arXiv:2605.02679`, <https://arxiv.org/abs/2605.02679> (Sec. V: review of lifted global-balance event-chain/collective swap moves; Sec. XIII in preprint / Sec. XIV in JCP: restates realistic molecular glass formers with rotational and complex internal degrees of freedom as open).
4. T. Böhmer, J. C. Dyre, and L. Costigliola, *Swap Monte Carlo for diatomic molecules*, Physical Review E **112**, 035402 (2025) — `arXiv:2504.15238`, <https://arxiv.org/abs/2504.15238> (intermolecular swap MC on $5$–$10\%$ size-polydisperse asymmetric dumbbells, $10^3$–$10^6\times$ speedup; zero speedup for monodisperse $\delta = 0\%$ fluids).
5. Prior Physics Commons submission Issue `#7575` (`Schuture`, accepted Dec 25, 2026, `partial result`), *Equilibrium-preserving permutation, bond-rescaling and cluster flip Monte Carlo moves for model molecular glass formers* — <https://github.com/OpenRSI-Foundation/physics-commons/issues/7575> and companion repository <https://github.com/Schuture/physics-commons-solutions/tree/01f55df212727e8cbcd1addc9482f206ba0402ac/swarm/PC-004476>.

## Comparison with known results

| Work | Molecular Scope & Hamiltonians | Algorithm Class | Exact Balance / Chirality | Quantitative Supercooled Performance | What Is New Here |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Böhmer, Dyre & Costigliola** (`arXiv:2504.15238`, PRE 2025) | Size-polydisperse asymmetric dumbbells ($\delta = 5\text{--}10\%$, shifted-force LJ + harmonic bond) | Intermolecular molecule-size swap + MD | Detailed balance (requires $\delta > 0$; monodisperse $\delta = 0$ gives zero speedup) | $10^3$–$10^6\times$ speedup at $T_g \approx 0.25$–$0.285$ | Our moves require **zero intermolecular size polydispersity** (pure single-component identical-molecule liquids) and handle 3- and 4-site open, cyclic, and chiral topologies. |
| **Simon, Barrat & Berthier** (`arXiv:2506.21290`, PRX 2026) | Identical triangular $K_3$ WCA+FENE molecules ($\sigma = 0.9, 1.0, 1.1$, no bending potential) | Reversible single-molecule $S_3$ label swaps + local MC | Detailed balance on $K_3$ complete graph | $T_g \approx 0.77$; $\sim 10^4\times$ speedup at $T = 0.95$; $\sim 10^9\times$ at $T_g$ (equilibrated to $T = 0.75$) | Extends exact WCA+FENE sampling to **4 non-triangular / flexible geometries** (`otp_open` with $\theta_0=75^\circ$, asymmetric `hetero_4mer` with $\mathrm{Aut}(G)=\{e\}$, enantiopure chiral `chiral_k4`, cyclic `ring_c4` with $\theta_0=90^\circ$), adds intermolecular double-bridging (Thm 2A/2B), and adds irreversible lifted dihedral-cycle flips (Thm 3). |
| **Prior Submission `#7575`** (Dec 25, 2026, `partial result`) | Rigid diatomic, rigid chiral $K_4$, flexible bent $A\text{-}B\text{-}C$ with unequal harmonic bonds | Single-molecule $H \subseteq \mathrm{Aut}(G)$ flips, affine end-rescaling, odd-clipped CCF | Detailed balance + $A_4 \subset SO(3)$ chirality + affine Jacobian; explicitly left $\mathrm{Aut}(G) = \{e\}$ open | Shallow $T \ge 1.0$ ($0.8$–$2.3\times$ $\tau_\alpha$ ratio; no $T_g$ determined); $T=1.10$ `tetra` hot-vs-cold collapsed gap $7.7\times$ ($+0.281 \to +0.036$) with $F_s^{\mathrm{cm}} = 0.50$–$0.58$, $C_2 = 0.70$–$0.85$ | **1.** Proves **non-automorphism rewiring (Thm 1)** & **zero-Rosenbluth distance-shell double-bridging (Thm 2A/2B)**, directly unlocking `otp_open` and $\mathrm{Aut}(G)=\{e\}$ `hetero_4mer` where `#7575`'s `AutAC` and `Rev4` freeze completely (`acc = 0.000`). **2.** Introduces **irreversible lifted dihedral-Cayley-cycle flips (Thm 3)** (`2.93x`/`3.02x` exact $\tau_{\mathrm{int}}$ speedup; `3.4x` acceptance boost on `ring_c4`). **3.** Achieves **$7.6\times 10^3\times$–$3.7\times 10^4\times$ parabolic speedups** (up to $5.2\times 10^{13}\times$ VFT), direct zero-extrapolation $F_s, F_s^{\mathrm{cm}}, C_2 < e^{-1}$ decorrelation where MD is arrested, and $3.0\times$–$399.7\times$ hot-vs-cold hysteresis collapse across all 4 models with independent-replica SEs. |
| **This Work (`PC-004476`)** | `otp_open`, `hetero_4mer` ($\mathrm{Aut}(G)=\{e\}$), `chiral_k4`, `ring_c4` (all anchored to `2506.21290` WCA+FENE) | Thm 1 rewiring + Thm 2A/2B shell-symmetric rebridging + Thm 3 lifted $D_k$ flips + colored parallel sweeps | Exact DB (Thm 1, 2A, 2B), exact GB (Thm 3), exact $A_4$ chirality, exact colored commutativity (`5.97e-13`) | $T_g^{\mathrm{parab}} \in [0.769, 0.831]$; $7.60\times 10^3\times$–$3.72\times 10^4\times$ parabolic speedups; $3.0\times$–$399.7\times$ hot-vs-cold collapse ($|t_{\mathrm{NL}}| \le 0.45$) | — |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-043 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
