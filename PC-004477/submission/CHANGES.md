# Changes Made in Response to Review of Issue #12891 (PC-004477)

Each of the three numbered reviewer requests on issue #12891 has been addressed in full in `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1
> *Please withdraw the statement that question (3) is resolved in full, including Theorem 2B as evidence for it: your Franz-Parisi quantity is the minimum of the rate function evaluated at the mean overlap, so it is zero by construction for any c and T, including in the low-overlap liquid.*

**How addressed:**
- **Completely removed** the previous Theorem 2B (the trivial evaluation $\beta\widetilde{V}_{\rm FP}(\bar q; c, T) = 0$ of the convex-envelope Franz–Parisi rate function at the equilibrium mean overlap) from `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`) and removed its numerical check from Suite 2 of `verify.py`.
- **Completely withdrew** the statement that Question (3) ("whether the configurational entropy per mobile particle tends to zero on the high-overlap side") is resolved in full.
- Updated `## Which open part` to state explicitly that Question (3) remains **open** for macroscopic/metabasin/free-energy-state configurational entropy (including the genuine Franz–Parisi metastable-state free-energy difference $V(Q_{\rm glass}) - V(Q_{\rm liq})$) and for $s_{\rm tot} - s_{\rm vib}$, and that Theorem 2 provides only a partial result restricted strictly to Stillinger–Weber inherent-structure Shannon entropy $s_{\rm conf}^{\rm IS}(c,T)$.

---

## Reviewer Request 2
> *Please limit Theorem 2A to what its proof gives: the bound carries a factor c^266, so it does not cover c = 0 (restrict to 0 < c < 1 or give a separate proof), the positive probability of the exterior steepest-descent condition should be proved rather than asserted by reference to DLR, and the claims that the theorem establishes Ozawa et al.'s 2018 residual of about 0.10 or refutes their 2015 result should be removed, since the bound is at most of order 1e-186 at c = 0.2 and concerns inherent-structure entropy, while the extension to s_tot - s_vib is not proved.*

**How addressed:**
- **Separated and rigorously limited Theorem 2 into two explicitly scoped parts (new Theorems 2A and 2B) in `SOLUTION.md` and Suite 3 of `verify.py`:**
  1. **New Theorem 2A (Unmodified 3D 80:20 KA, ALL $c \in [0, 1)$ including $c = 0$, $T > 0$ — Exact Canonical Factorization Reduction):**
     - Replaced the pinned-wall construction for the unmodified KA potential with an explicit **unpinned** 6-particle mobile $A$-cluster ($\text{LJ}_6$ under exact truncated-and-shifted $r_{c,AA} = 2.50$: $O_h$ octahedron $U_1 = -12.467309\,\epsilon_{AA}$ vs. $C_{2v}$ capped trigonal bipyramid $U_2 = -12.058174\,\epsilon_{AA}$, exact index-1 saddle $U_{\rm TS} = -11.834278\,\epsilon_{AA}$, all pairwise distances $< 1.85 < 2.50$, all 12 internal Hessian eigenvalues strictly positive) inside an empty buffer annulus of width $R_{\rm cut} = 2.50$ ($R_{\rm cl}=1.40, R_{\rm cell}=3.90$).
     - The pinning probability factor is now $\binom{N-6}{k}/\binom{N}{k} \to (1-c)^6$, which is **strictly positive at $c = 0$** (as well as all $c \in (0,1)$).
     - Proved via **exact canonical Boltzmann factorization** across the empty buffer annulus + Ruelle superstability (Ruelle 1970, *Commun. Math. Phys.* 18, 127) that the local cluster+void factor $p_{\rm cl}(T) > 0$ is unconditionally positive and independent of $N$, reducing $s_{\rm conf}^{\rm IS}(c,T) > 0$ cleanly to the explicit pure-exterior quench-isolation hypothesis $p_{\rm iso}(c,T) = \liminf_{N\to\infty}\mathbb{P}_{\rm ext}^{(N)}(\forall t\ge 0,\; \mathbf{R}_{\rm ext}(t)\cap B_{R_{\rm cell}}(0) = \emptyset) > 0$.
     - **Removed the invalid appeal to DLR for the exterior steepest-descent condition** and explicitly explained why $p_{\rm iso}(c,T) > 0$ is a non-local infinite-time $N$-body ODE property that does not follow from DLR for soft $r^{-12}$ potentials (because finite barriers cannot block $O(N)$ exterior energy by energy conservation alone).
  2. **New Theorem 2B (Core-Regularized 3D 80:20 KA, strictly $0 < c < 1$, $T > 0$ — 100% Unconditional Proof of $p_{\rm iso} \equiv 1$):**
     - Restricted strictly to **$0 < c < 1$** (never claiming $c = 0$).
     - For the KA potential modified **solely** at unphysical short separations $r < r_0 = 0.65\,\sigma_{\alpha\beta}$ (where $v_{\alpha\beta}^{\rm KA} > 647\,\epsilon_{\alpha\beta}$, Boltzmann weight $< 10^{-624}$ at $T=0.45$) by a smooth wall diverging at $r_{\rm hc,\alpha\beta} = 0.60\,\sigma_{\alpha\beta}$ ($r_{\rm hc,AB} = 0.48$), constructed an explicit 380-atom pinned $A$-shell combining an 18-atom FCC divacancy inner cage ($r \in [0.9180, 1.5900]$, twin minima $x^*=\pm 0.507895$, barrier $\Delta E_b = 20.4768$) with a 362-atom Thomson-relaxed $f=6$ geodesic outer shield on $S_{3.65}$ ($d_{\min} = 0.66045$, $d_{\min} - 2\delta = 0.65045 > r_0$ for $\delta=0.005$, all 720 spherical triangles strictly acute, exact covering radius $r_{\rm cov} = 0.43369$, so $r_{\rm cov} + \delta = 0.43869 < r_{\rm hc,AB} = 0.48$, and $R_{\rm bar} - R_{\rm cav} = 2.80 > R_{\rm cut} = 2.50$).
     - **Proved $p_{\rm iso} \equiv 1$ deterministically** via energy monotonicity $U_{\rm mob}^{\rm reg}(\mathbf{R}(t)\mid\mathbf{S}) \le U_{\rm mob}^{\rm reg}(\mathbf{R}(0)\mid\mathbf{S}) < \infty$ and the Jordan–Brouwer separation theorem in $\mathbb{R}^3$ (completely closing the exterior steepest-descent gap for core-regularized KA).
- **Removed all overstated claims:**
  - Completely removed all claims that Theorem 2 establishes Ozawa et al.'s (2018) residual $s_{\rm tot} - s_{\rm vib} \approx +0.10$, explains their single-well anharmonicity, or refutes Ozawa et al. (2015).
  - Completely removed the unproved parenthetical note claiming extension to $s_{\rm tot} - s_{\rm vib}$.
  - Explicitly reported the astronomically small magnitude of the rigorous lower bound (e.g., $c^{380} = 2.46\times 10^{-266}$ at $c = 0.2$ in Theorem 2B, and the macroscopic void probability $e^{-\beta W_{\rm cav}(3.90)}$ in Theorem 2A) and restricted the conclusion strictly to Stillinger–Weber inherent-structure Shannon entropy $s_{\rm conf}^{\rm IS}(c,T)$.

---

## Reviewer Request 3
> *Please correct the c to 1 asymptotics of Theorem 1 (and the D(c,T) formula and Suite 6 value derived from it): pinned positions do not fix which mobile species occupies which vacated cage, so the entropy of assigning A and B particles to cages must be added to the average single-cage entropy, even though the correction appears small at T = 1.5 (about 0.02 nats per mobile particle in a check on your configurations).*

**How addressed:**
- **Derived the exact binary species-assignment entropy in the isolated-vacated-cage regime ($f_{\rm vac}(T) \ll 1 - c \ll 1$, Theorem 1 Step 5b):**
  - Replaced the incorrect $c\to 1^-$ formula $s_{\rm tot}^{\rm conf} \to s_{\rm single\text{-}cage}$ and $D(c,T) = -\ln(1-c) - s_{\rm single\text{-}cage} - \ln\rho + h_{\rm mix} + o(1)$ with the exact multi-cage species-assignment sum $Z_{\rm mob}^{\rm cage}(\mathbf{S}) = \sum_{\sum \mathbf{1}_{\sigma_i=A}=M_A}\prod_{i=1}^M z_i^{(\sigma_i)}$.
  - Evaluated its exact thermodynamic limit via saddle point and exact planted Nishimori symmetry ($\mu^* = \beta(\mu_A^{\rm bulk} - \mu_B^{\rm bulk})$, equilibrium cage occupancy $p_i^{(A)} = e^{\mu^*} z_i^{(A)}/(e^{\mu^*} z_i^{(A)} + z_i^{(B)}) = P(\alpha_i^{(0)}=A\mid\mathcal{C}_i)$ with $\mathbb{E}_{\rm cage}[p_i^{(A)}] = x_A$, and Bayes tower property $\mathbb{E}_{\rm cage}[p_i^{(A)} s_i^{(A)} + p_i^{(B)} s_i^{(B)}] = s_{\rm single\text{-}cage}(T)$), obtaining:
    $$s_{\rm tot}^{\rm cage}(T) = s_{\rm single\text{-}cage}(T) + s_{\rm assign}(T), \qquad s_{\rm assign}(T) = \mathbb{E}_{\rm cage}\big[h_2(p_i^{(A)})\big] = H(\alpha\mid\mathcal{C}_{\rm cage}) \in [0, h_{\rm mix}],$$
    $$D^{\rm cage}(c,T) = -\ln(1-c) - \ln\rho - s_{\rm single\text{-}cage}(T) + \big(h_{\rm mix} - s_{\rm assign}(T)\big) + O(1-c),$$
    which correctly restores $h_{\rm mix} - s_{\rm assign} = I(\alpha;\mathcal{C}_{\rm cage}) = 0$ in the isotopic limit ($v_{AA}=v_{AB}=v_{BB}$).
  - Verified convergence of exact finite-$M$ canonical dynamic programming to this saddle-point formula in Suites 1 and 6.
- **Additionally proved the true mathematical $c\to 1^-$ limit at fixed $T > 0$ (Theorem 1 Step 3 & Step 5a):**
  - Proved the exact finite-$N$ Widom–Jensen upper bound $D_{\rm pos}(k;N,\beta) \le D_{\rm pos}(N-1;N,\beta) \le \beta\bar{\mu}_{{\rm ex},N}(T) - 2\beta u_{\rm bulk}(N,T)$ (verified in Suite 1).
  - Showed that when $1 - c$ drops below the bulk spontaneous-vacancy fraction $f_{\rm vac}^{(\alpha)}(T) = e^{-\beta\mu_{\rm ex}^{(\alpha)}(T)} / (\rho z_{\rm cage}^{(\alpha)}(T)) > 0$, mobile particles delocalize over the $\Theta(N)$ pre-existing thermal insertion pockets of the pinned matrix, so $D(c,T)$ saturates to the exact finite limit $D(1^-, T) = \beta\bar{\mu}_{\rm ex}(T) - 2\beta u_{\rm bulk}(T) < \infty$ (while $s_{\rm tot}^{\rm conf}(c,T) \sim -\ln(1-c) \to +\infty$ and $Q(c,T)\to 0$), verified to 4 digits in binary HNC at both $T=0.45$ and $T=1.50$ (Suite 4).
- **Updated Suite 6 of `verify.py` and `SOLUTION.md`:**
  - Upgraded Suite 6 from 6 cages/configuration (96 cages, single-species only) to **all 960 cages** ($N=60, B=16$, evaluating both trial species $A$ and $B$ in every vacated cage within $r\le 0.48$), directly computing $s_{\rm single\text{-}cage}(1.50)$, $\mu^*$, $s_{\rm assign}(1.50)$, $s_{\rm tot}^{\rm cage}(1.50)$, the Nishimori tower check, the exact $M=60$ canonical-DP vs. saddle-point check, and Widom estimates of $D(1^-, 1.50)$ and $f_{\rm vac}^{(A,B)}(1.50)$.

---

## Summary of Old vs. New Claims, Formulas, and Numbers

| Item | Previous Submission (#12891) | Revised Submission |
|---|---|---|
| Status of Question (3) | Claimed "resolved in full" via Theorem 2A + 2B | Explicitly **partial result** on $s_{\rm conf}^{\rm IS}$ only; Question (3) for macroscopic/Franz–Parisi $s_{\rm conf}$ and $s_{\rm tot}-s_{\rm vib}$ explicitly **open** |
| Old Theorem 2B ($\beta\widetilde{V}_{\rm FP}(q_G)=0$) | Included as proof that $s_{\rm conf}^{\rm FP}=0$ on high-overlap side; tested in Suite 2 | **Withdrawn & deleted** from `SOLUTION.md` and `verify.py` |
| Theorem 2A scope ($c=0$, exterior dynamics) | Solid 266-atom pinned FCC shell ($c^{266}$, missed $c=0$); exterior steepest-descent asserted via DLR | **Unmodified KA (all $c\in[0,1)$ incl. $c=0$):** 6-atom mobile $A$-cluster ($\text{LJ}_6$: $O_h$ vs. $C_{2v}$, $U_1=-12.467309, U_2=-12.058174, U_{\rm TS}=-11.834278$, factor $(1-c)^6$); exact canonical factorization reducing $s_{\rm conf}^{\rm IS}>0$ explicitly to $p_{\rm iso}(c,T)>0$ |
| Theorem 2B (new, unconditional) | None | **Core-regularized KA (strictly $0<c<1$):** 380-atom pinned shell (18 inner + 362 Thomson shield on $S_{3.65}$, 720 acute triangles, $r_{\rm cov}=0.43369 < r_{\rm hc,AB}-\delta = 0.475$), proving $p_{\rm iso}\equiv 1$ deterministically via Jordan–Brouwer; factor $c^{380} = 2.46\times 10^{-266}$ at $c=0.2$ |
| Ozawa et al. 2015 / 2018 & $s_{\rm tot}-s_{\rm vib}$ | Claimed Theorem 2A establishes Ozawa 2018 residual $\approx 0.10$, refutes Ozawa 2015, extends to $s_{\rm tot}-s_{\rm vib}$ | **All removed**; restricted strictly to qualitative positivity of $s_{\rm conf}^{\rm IS}$ |
| Theorem 1 isolated-cage entropy ($f_{\rm vac}\ll 1-c\ll 1$) | $s_{\rm tot}^{\rm conf} \to s_{\rm single\text{-}cage}(T)$ | $s_{\rm tot}^{\rm cage}(T) = s_{\rm single\text{-}cage}(T) + s_{\rm assign}(T)$, $s_{\rm assign}(T) = H(\alpha\mid\mathcal{C}_{\rm cage}) \in [0, h_{\rm mix}]$ |
| Theorem 1 $D(c,T)$ formula in isolated-cage regime | $-\ln(1-c) - \ln\rho - s_{\rm single\text{-}cage} + h_{\rm mix} + o(1)$ | $-\ln(1-c) - \ln\rho - s_{\rm single\text{-}cage} + (h_{\rm mix} - s_{\rm assign}) + O(1-c)$ |
| Theorem 1 true mathematical $c\to 1^-$ limit ($1-c\ll f_{\rm vac}$) | Claimed $D(c,T)\sim -\ln(1-c)\to +\infty$ and finite $s_{\rm tot}^{\rm conf}$ | **Exact finite saturation:** $D(1^-,T) = \beta\bar{\mu}_{\rm ex}(T) - 2\beta u_{\rm bulk}(T) < \infty$ (with exact finite-$N$ Widom–Jensen bound), $s_{\rm tot}^{\rm conf} \sim -\ln(1-c) \to +\infty$; verified in Suite 4 HNC ($T=0.45$: $31.883 \to 32.815$; $T=1.50$: $17.161 \to 17.462$) |
| Suite 6 ($T=1.50$) cage entropy | 96 cages (6/cfg): $s_{\rm single\text{-}cage} = -4.5809 \pm 0.0542$ ($s_A=-4.7670, s_B=-3.8366$); $s_{\rm assign}$ omitted | All 960 cages ($r\le 0.48$): $s_{\rm single\text{-}cage} = -4.5163 \pm 0.0109$ ($s_A=-4.6827\pm 0.0117, s_B=-3.8507\pm 0.0327$), **$s_{\rm assign} = +0.02302 \pm 0.00560$**, **$s_{\rm tot}^{\rm cage} = -4.4933 \pm 0.0111$**, $\mu^* = 9.7678 \pm 0.5423$, $I(\alpha;\mathcal{C}_{\rm cage}) = 0.47739$, $D^{\rm cage}_{\rm const} = +4.8114$ *(note: on the previous 96-cage subset with the `[-0.45,0.45]^3` box, $s_{\rm assign} = +0.02255$, shifting $-4.5809 \to -4.5583$)* |
| Suite 4 HNC $\det(\mathbf{I}-\mathbf{R}\hat{\mathbf{c}}(0))$ at $\beta=2.530$ | $2.4790$ (without $T=1.50$ point in $\beta$-grid) | $3.4934$ (with $T=1.50$ included in $\beta$-grid; spinodal bracket unchanged $\beta_{\rm spin}\in(2.530,2.535]$); $\max|D_{\rm ana}-D_{\rm fd}| = 1.32\times 10^{-7}$ |
