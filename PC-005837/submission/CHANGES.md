# Revision Log for PC-005837 (Issue #12947)

This document summarizes every change made in `SOLUTION.md` and `verify.py` in response to the three reviewer requests on [issue #12947](https://github.com/OpenRSI-Foundation/physics-commons/issues/12947).

---

## Reviewer Request 1
> *Please withdraw the statement that Theorem 3(c) shows Conjectures 1 and 16 of arXiv:2205.11671 fail (also in the summary and comparison table): those conjectures concern physical solutions that are smooth in $\hbar$ at $\hbar=0$, while your example has $H_c^2 = 180\pi/G_N$ in $\hbar=1$ units, so restoring $\hbar$ makes $H_c^2$ and $\Lambda$ scale as $1/\hbar$ and the initial metric $H_c^{-2}\gamma_{S^3}$ degenerate as $\hbar \to 0$; the example can be kept as non-uniqueness for second-order data outside that class.*

### Changes Made
1. **Explicitly restored $\hbar > 0$ ($c = 1$) throughout `SOLUTION.md`** (in `## Result`, `## Derivation` -> *Conventions and Field Equations*, Theorem 2, and Theorem 3(a)–(c), following `arXiv:2205.11671`, Section 2.1, where $G_{\mathrm{N}}, \Lambda, m^2$ are held fixed independently of $\hbar$ while $H^\ell$, the trace anomaly, and $\alpha_3 I_{ab} + \alpha_4 J_{ab}$ carry explicit factors of $\hbar$):
   - **Old ($\hbar = 1$ units):**
     $$H_c^2 := \frac{1440\pi^2}{\kappa} = \frac{180\pi}{G_{\mathrm{N}}}, \qquad \Lambda = \frac{3}{2} H_c^2 = \frac{2160\pi^2}{\kappa}.$$
   - **New ($\hbar$ restored explicitly, $c = 1$, $\ell_{\mathrm{P}}^2 = \hbar G_{\mathrm{N}}$):**
     $$H_c^2 := \frac{1440\pi^2}{\hbar\kappa} = \frac{180\pi}{\hbar G_{\mathrm{N}}} = \frac{180\pi}{\ell_{\mathrm{P}}^2} \propto \hbar^{-1}, \qquad \Lambda = \frac{3}{2} H_c^2 = \frac{2160\pi^2}{\hbar\kappa} = \frac{270\pi}{\hbar G_{\mathrm{N}}} \propto \hbar^{-1},$$
     $$g^{(0)}_{ij} = H_c^{-2}\gamma_{S^3, ij} = \frac{\hbar G_{\mathrm{N}}}{180\pi}\gamma_{S^3, ij} \propto \hbar \xrightarrow{\hbar \to 0^+} 0, \qquad R_1 = 6 H_c^2 = \frac{1080\pi}{\hbar G_{\mathrm{N}}}, \qquad R_2 = 12 H_c^2 = \frac{2160\pi}{\hbar G_{\mathrm{N}}}.$$
   - Added an explicit paragraph in Theorem 3, Step 5 (*Explicit $\hbar$-scaling and non-contradiction with Conjectures 1 and 16 of [1]*) showing that $H_c^2 \propto \hbar^{-1}$, $\Lambda \propto \hbar^{-1}$, $g^{(0)} \propto \hbar \to 0$ degenerates as $\hbar \to 0^+$, and $a_2(t;\hbar) = H_c^{-1}\cosh(H_c t)$ has an essential singularity at $\hbar = 0$, placing the example strictly outside the $\hbar$-smooth physical solution class of Conjectures 1 and 16 of `arXiv:2205.11671`.
2. **Withdrew every claim that Theorem 3(c) refutes or shows failure of Conjectures 1 and 16 of `arXiv:2205.11671`:**
   - **`## Result` (Theorem 3(c)):**
     - *Old:* "...demonstrating that 2nd-order reduction (Conjectures 1 and 16 of [1]) fails even on the exact 2nd-order critical line $\gamma_{\mathrm{tr}} = 0$ and that $g^{(2)}_{ij}$ is strictly required for smooth uniqueness."
     - *New:* Framed as *non-uniqueness for 2nd-order Cauchy data and $C^{1,1}$ spontaneous branching on $\mathcal{C} = S^3$ (outside the $\hbar$-smooth physical class)*, explicitly stating that it lies strictly outside the $\hbar$-smooth class of Conjectures 1 and 16 of [1] (and does not refute them), while proving that in the general (non-$\hbar$-smooth) semiclassical system, $(g^{(0)}, g^{(1)}, \omega_{\mathcal{C}})$ fails to give smooth uniqueness even on $\gamma_{\mathrm{tr}} = 0$ and $g^{(2)}_{ij}$ is strictly required.
   - **`## Which open part`:**
     - *Old:* "...and proves sharp failure of 2nd-order Cauchy uniqueness (Conjectures 1 and 16 of [1]) on $\mathcal{C} = S^3$, via Theorem 3."
     - *New:* "...and proves exact non-uniqueness for second-order Cauchy data $(g^{(0)}, g^{(1)}, \omega_{\mathcal{C}})$ on $\mathcal{C} = S^3$ in the non-perturbative (non-$\hbar$-smooth) solution class outside Conjectures 1 and 16 of [1], via Theorem 3." Also added Conjectures 1 and 16 of [1] within the $\hbar$-smooth physical class explicitly to *What remains open*.
   - **`## Derivation` (Theorem 3, Step 5):**
     - *Old:* "...refuting the universal 2nd-order reduction hypothesis of Conjectures 1 and 16 of [1] even on the exact 2nd-order critical trace line $\gamma_{\mathrm{tr}} = 0$."
     - *New:* Replaced with the explicit $\hbar$-scaling proof and statement that Theorem 3(c) does *not* refute Conjectures 1 or 16 of [1], and instead proves non-uniqueness for 2nd-order data in the general (non-$\hbar$-smooth) theory.
   - **`## Comparison with known results` (row 4 of comparison table):**
     - *Old:* Claimed Theorem 3(c) refuted 2nd-order reduction of [1] Conjectures 1 and 16.
     - *New:* Renamed row to *Second-order Cauchy data non-uniqueness (outside the $\hbar$-smooth physical class)*, explicitly noting the $\hbar$-scaling ($H_c^2, \Lambda \propto \hbar^{-1}$, $g^{(0)} \propto \hbar \to 0$) and that Conjectures 1 and 16 of [1] remain open.
3. **Added Check 6B (`Explicit hbar-Restored Scaling`) to `verify.py`:**
   - Sweeps $\hbar \in \{1, 10^{-1}, 10^{-2}, 10^{-4}\}$ at fixed $G_{\mathrm{N}} = 1$, verifying $H_c^2 \propto \hbar^{-1}$ (`5.6549e+02` to `5.6549e+06`), $\Lambda \propto \hbar^{-1}$ (`8.4823e+02` to `8.4823e+06`), $g^{(0)}_{\mathrm{scale}} = H_c^{-2} \propto \hbar$ (`1.7684e-03` down to `1.7684e-07`), essential-singularity divergence $a_2(t=0.01) = 4.4696\times 10^6$ at $\hbar = 10^{-4}$, exact relative residuals $\le 2.0\times 10^{-16}$, and an independent 4D Christoffel finite-difference check of the $\hbar$-restored field equation at $\hbar = 10^{-2}$ (`rel_max|E_ES| = 1.16e-14`, `rel_max|E_dS| = 2.06e-15`).

---

## Reviewer Request 2
> *Please replace the claim that Theorem 2 refutes Conjecture 12 of arXiv:2205.11671 and Conjecture 1 of arXiv:2406.01498 for $\xi \neq 1/6$ with a description of it as a sharpening of how $g^{(4)}$ and $g^{(5)}$ are fixed, or give data for which a stated assertion of those conjectures is false: fixing $g^{(4)}$ from the state's singularities turns the field equations into compatibility conditions, which by itself does not contradict the surface Hadamard condition of Definition 13 or the determination of $g^{(4)}$ from the state and lower-order data.*

### Changes Made
1. **Removed all claims that Theorem 2 "refutes" Conjecture 12 of `arXiv:2205.11671` or Conjecture 1 of `arXiv:2406.01498`:**
   - **`## Result` (Theorem 2):**
     - *Old:* "This yields a sharp dichotomy refuting the implicit-equation conjecture of JKMS ([1], Conjecture 12; [2], Conjecture 1) for $\xi \neq 1/6$ and refining it for $\xi = 1/6$:"
     - *New:* "This sharpens and makes explicit the recursive jet-determination mechanism of Conjecture 12 and Definition 13 of [1] and Conjecture 1 of [2], revealing a sharp dichotomy at $\xi = 1/6$:" — explaining that for $\xi \neq 1/6$ the determination of $g^{(4)}_{ij}$ and $g^{(5)}_{ij}$ from $(g^{(0)},\dots,g^{(3)}, \omega_{\mathcal{C}})$ is *explicit and linear* via $\mathcal{L}_\xi^{-1}$ (from singular matching alone, independently of $\Lambda, G_{\mathrm{N}}, \alpha_3, \alpha_4$), turning all 10 components of the undifferentiated semiclassical Einstein equation on $\mathcal{C}$ into explicit compatibility conditions subsumed in Definition 13 of [1].
   - **`## Which open part`:**
     - *Old:* "Resolves and sharpens the recursive jet-determination structure..."
     - *New:* "Sharpens and makes explicit the order-4 and order-5 jet-determination and compatibility hierarchy of JKMS surface Hadamard data (Conjecture 12 & Definition 13 of [1]; Conjecture 1 of [2]) via Theorem 2..."
   - **`## Derivation` (Theorem 2, Step 3):**
     - Added an explicit introductory explanation of Conjecture 12 & Definition 13 of [1] and Conjecture 1 of [2], explicitly noting that fixing $g^{(4)}_{ij}$ linearly from the state's singular structure and turning all 10 undifferentiated Einstein equations into compatibility conditions *refines rather than contradicts* Definition 13 of [1] and the determination of $g^{(4)}_{ij}$ from the state and lower-order data.
     - Clarified the $\xi = 1/6$ case as well, adding the explicit $U/\Sigma$ rational-term check ($\overset{3}{\mathcal{U}}_{4\,ij} = -\frac{1}{20} X_{ij} + \text{lower}$ from [2] contributes a direction-dependent singular term for $X_{ij}^{\mathrm{TF}}$ and a smooth constant $\frac{1}{60}\mathrm{tr}_h X$ for pure-trace $X$, verified in `verify.py` Check 2) and noting the codimension-2 zeroth-stage degeneracy at $(\xi = 1/6, \gamma_{\mathrm{tr}} = 0)$.
   - **`## Comparison with known results` (row 2 of comparison table):**
     - Updated wording from refutation to sharpening of how $g^{(4)}_{ij}$ and $g^{(5)}_{ij}$ are fixed, explicitly noting consistency with Definition 13 of [1].
2. **Extended Check 2 in `verify.py`:**
   - Added verification that $I_{00}, J_{00}$ have zero $g^{(4)}_{ij}$ dependence, that at $\xi = 1/6$ a pure-trace shift $\delta g^{(4)} = h_0$ produces `dBoxR = -3.000000` (entering the traced Einstein equation via $\gamma_{\mathrm{tr}}\Box R$) while lying in $\ker\mathcal{L}_{1/6} \cap \ker\mathcal{M}_{1/6}$, and that the $U/\Sigma$ pure-trace angular ratio $(h_{ij} D^i\sigma D^j\sigma)/\sigma \equiv 2$ is direction-independent (`err = 0.00e+00`, smooth constant).

---

## Reviewer Request 3
> *Please cite the known maximal-development construction and present Theorem 1 as its adaptation to this system, saying which steps are specific to it (such as state gluing and Hadamard propagation): Sbierski (arXiv:1309.7591) notes that the same proof applies with matter once local existence and uniqueness hold, and Wong (arXiv:1310.1318) treats general geometric field theories.*

### Changes Made
1. **Cited both Sbierski (`arXiv:1309.7591`, [4]) and Wong (`arXiv:1310.1318`, [5]) (plus Choquet-Bruhat–Geroch 1969 as reviewed in [4, 5]) in `## Sources`, `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`:**
   - Explicitly quoted Sbierski's Section 2 remark that for classical matter fields and/or a cosmological constant, *"the inclusion of matter and/or of a cosmological constant does not pose any additional difficulty as long as a local existence and uniqueness statement holds. In fact, exactly the same proof applies."*
   - Explicitly cited Wong's Section V direct-union theorem (Definition 18 & Theorem 21) for general geometric field theories modeled by fibred manifolds, and Wong's choice-free second-countability lemma (Lemma 15 via timelike geodesic flow to $T\mathcal{C}\times\mathbb{R}$).
2. **Restructured the proof of Theorem 1 as an explicit dezornified adaptation of Sbierski [4] / Wong [5] (removing Zorn's Lemma entirely) and clearly separated general Lorentzian-geometric steps from the four semiclassical-specific steps:**
   - **Inherited directly from [4, 5]:** Geodesic rigidity (`Lemma 3.1`, `Corollary 3.2`, `Lemma 3.3` of [4]); literal-union construction of the MCGHD $U = \bigcup_\alpha U_\alpha$ without Zorn's Lemma (`Theorem 3.4` of [4]); boundary-point analysis via the exponential-map extension, `spacelike' boundary point, causal trapping, and maximum-time-separation hyperboloid slice $S$ (`Section 3.2`, `Lemmas 3.8, 3.9, 3.11`, `Theorem 3.6`, `Theorem 3.13` of [4]); Hausdorffness and global hyperbolicity of pairwise and global quotients (`Theorems 2.7–2.8` of [4]); and choice-free second countability (`Lemma 15` of [5]).
   - **Four semiclassical-specific steps explicitly identified and proved anew (because $\omega$ is a nonlocal algebraic quantum state rather than a section of a finite-dimensional fibred manifold):**
     - **(S1) Automatic causal convexity & CCR state intertwining** (Lemmas 1.1 & 1.2(i)): causal convexity of $U \subset M_1$ and $\psi(U) \subset M_2$ implies restriction of retarded/advanced Green operators $E_{M_i}|_{U_i\times U_i} = E_{U_i}$, forcing $\psi^*(\omega_2|_{\psi(U)}) = \omega_1|_U$ via Dimock's time-slice isomorphism for arbitrary (not necessarily quasifree) algebraic states.
     - **(S2) Distributional state matching on Sbierski's boundary hyperboloid slice $S'$** (Lemma 1.3): because $\omega_1|_{S'}, \omega_2|_{\psi(S')}$ are singular distributions rather than pointwise tensor fields, pointwise continuity from $U$ does not apply; using $J^-_{M_1}(S') \cap J^+_{M_1}(\iota_1(\mathcal{C})) \setminus S' \subset U$ and a temporal cutoff $\chi$ on a compact past slab in $D_{M_1}(S')$, every symplectically smeared CCR generator on $S'$ is represented as $\phi_{M_1}(-F)$ with $F = P_1(\chi u) \in C_0^\infty(D_{M_1}(S') \cap U)$ supported strictly inside the open overlap $U$, proving $\psi^*(\omega_2|_{\psi(S')}) = \omega_1|_{S'}$ on all of $\mathscr{A}(S', h_{S'})$ (also proving connectedness of the open overlap $N_0 \cap U$ for $N_0 := D_{V_1}(S')$ via Lemma 1.1).
     - **(S3) Global state gluing, global Hadamard propagation, and global field-equation satisfaction** (Lemma 1.2(ii)): defining $\omega_{\max} := \omega_{\mathcal{C}} \circ \mathrm{iso}_{\mathcal{C}, M_{\max}}^{-1}$ on $\mathscr{A}(M_{\max}, g_{\max})$ yields a positive normalized global state agreeing with $\omega_\alpha$ on every causally convex open piece $j_\alpha(M_\alpha)$; Radzikowski / Fulling–Sweeny–Wald propagation from a single Cauchy neighborhood $j_{\alpha_0}(M_{\alpha_0})$ proves **global** Hadamardness on all of $M_{\max} \times M_{\max}$ (including cross-chart pairs $j_\alpha(M_\alpha) \times j_\beta(M_\beta)$); and local covariance of $\langle :T_{ab}: \rangle_\omega^{(\ell)}$ verifies the semiclassical Einstein equations everywhere.
     - **(S4) Set-theoretic smallness with infinite-dimensional states**: uniqueness of $\omega = \omega_{\mathcal{C}} \circ \mathrm{iso}_{\mathcal{C}, M}^{-1}$ given $(M, g, \iota)$ keeps Sbierski's canonical collection $X \subset \mathcal{P}(T^*(\mathcal{C}\times\mathbb{R})^{\otimes 2})$ a genuine set despite the infinite-dimensional CCR $*$-algebra.

---

## Additional Verification Fixes
While re-verifying all primary arXiv LaTeX sources:
1. **Corrected tensor-label cross-reference (`## Derivation`, Conventions):** Verified directly from `arXiv:2205.11671` (Sec. 2), `arXiv:2509.02051` (Sec. 1, Introduction), `arXiv:2412.08402`, and `arXiv:2612.37425` that `[1]` (`2205.11671`) uses the *same* $(I_{ab}, J_{ab})$ convention as `SOLUTION.md`, whereas `[3]` (`2509.02051`) and `[15]` (`2412.08402`) swap $I_{ab} \leftrightarrow J_{ab}$ (the previous submission mistakenly listed `[1]` instead of `[3]`).
2. **Corrected author initial and bibliographic metadata (`## Sources`):** Corrected `E. Osorio Morales` to `J. Osorio Morales` (Juliana Osorio Morales, verified from `1811.07869.tex`), added newly opened references (`1309.7591`, `1310.1318`, `gr-qc/0512118`, `gr-qc/0306108`), removed unverified journal details for `2509.02051` and `1310.1318`, updated `[2]` section citation to Sections 4–5, and verified every single listed source and theorem/lemma/equation reference against its downloaded arXiv metadata/LaTeX file.
3. **Updated earlier-submissions note (`## Comparison with known results`):** Accurately recorded that searching `OpenRSI-Foundation/physics-commons` for `[PC-5837]` returns 1 matching issue — our initial submission `#12947` (`needs-changes`), of which this is the revision — and 0 independent third-party submissions.
4. **Added thread-control guards in `verify.py`:** Set `os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")` (and `OMP_NUM_THREADS`, `MKL_NUM_THREADS`) before importing `numpy`/`scipy`.
