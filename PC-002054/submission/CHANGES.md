# Changes in Revision of PC-002054 (Issue #11899)

All three reviewer requests on issue **#11899** have been addressed completely, along with additional self-audit refinements.

---

## Reviewer Request 1: Narrow Test D1 instanton claim & clarify analytical vs numerical verification of the factor of 64

**Reviewer request:**
> Please withdraw or narrow the statement that the single-cone data support the corrected instanton term: in your own Test D1 the one-loop formula with no instanton term gives $\chi^2/N = 0.56$ against $0.53$ and $0.58$ for the corrected formulas (five-loop alone $0.75$), so these data only disfavour the much larger published coefficient; please also say that the factor 64 rests on your hand derivation, because in `verify.py` the replica conductivity coefficient is entered as the constant `-4e^2/pi` and the Bi-Fu-Shen value is assembled from hand-chosen factors, so the printed SUSY/replica agreement and BFS ratio are not independent checks of it.

**Exact changes made:**
- **Withdrawn / narrowed claims in `SOLUTION.md` (`Result`, `Which open part`, `Derivation`, `Verification`, `Comparison with known results`):**
  - Withdrew all claims that the single-cone data support, confirm, or detect the corrected 1-instanton term. Explicitly stated that across the 14 BC-converged bulk pairs with $g_{\mathrm{mid}} \ge 0.85$ (`Test D1`), 1-loop WAL with no instanton term ($\chi^2/N = 0.56$), 5-loop perturbative RG alone ($\chi^2/N = 0.75$), 5L + corrected $S^2$ Kubo ($\chi^2/N = 0.53$), and 5L + corrected $\overline{\mathrm{MS}}$ ($\chi^2/N = 0.58$) are statistically indistinguishable; these data **only disfavor** Bi–Fu–Shen's much larger published coefficient $C_{\mathrm{BFS}}$ ($\chi^2/N = 765.8$).
  - Added an explicit methodological statement in `Result`, `Derivation` (Sec. 2), `Verification`, and `verify.py` stdout stating that the factor of $64$ relative to Bi–Fu–Shen (`arXiv:2612.24068`, published $-256e^2/\pi$) and the analytic continuation $p, q \to 0$ in the fermionic-replica calculation rest on our **analytical derivation and line-by-line equation audit** of `2612.24068`, not on an independent numerical check of `2612.24068` inside `verify.py`.
  - Removed the misleading `SUSY/Replica = 1.000000000000001` and `BFS/TRUE = 64.000000000000000` printouts and hardcoded `delta_sigma_rep = -4*e^2/pi` / hand-assembled `delta_sigma_BFS` expressions from `verify.py` and `SOLUTION.md`.
- **Upgraded first-principles checks in `verify.py` (Part I) and exact new numbers:**
  - `[1.2]` Added direct numerical assembly of the **conductivity prefactor** $\mathscr{C}_{p,q}$ (in addition to $\mathcal{Z}_I/\mathcal{Z}_0$) from numerical Gauss–Legendre metric quadrature of $G_{\mathrm{inst}}, G_{\mathrm{vac}}$, the numerical constrained current $\sum_\mu \mathrm{tr}(\mathcal{J}_\mu^2)$ from `[1.3]`, and both exact and `[1.1]` PV-summed determinants across five manifolds:
    - $(2,2)$: $Z_{\mathrm{num}} = 7.36516$, $\mathscr{C}_{\mathrm{num}} = 145.3820$ (exact Pruisken–Burmistrov $256\pi^3 e^{-4} = 145.3823$, PV-det `145.4139`)
    - $(3,2)$: $Z_{\mathrm{num}} = 20.65143$, $\mathscr{C}_{\mathrm{num}} = 271.7612$ (exact `271.7619`, PV-det `271.8958`)
    - $(3,3)$: $Z_{\mathrm{num}} = 57.90528$, $\mathscr{C}_{\mathrm{num}} = 508.0007$ (exact `508.0020`, PV-det `508.3922`)
    - $(4,3)$: $Z_{\mathrm{num}} = 81.18136$, $\mathscr{C}_{\mathrm{num}} = 534.1506$ (exact `534.1520`, PV-det `534.7095`)
    - $(4,4)$: $Z_{\mathrm{num}} = 113.81369$, $\mathscr{C}_{\mathrm{num}} = 561.6465$ (exact `561.6480`, PV-det `562.3891`)
  - `[1.2]` Added a direct $4\times 4$ matrix check proving that the 4 reflections $\{I, k_R, k_A, k_R k_A\} \in [O(2)/SO(2)]^2$ map the $(d, +1)$ instanton bijectively onto all four saddles $\{(d,+1), (c,-1), (c,+1), (d,-1)\}$ (confirming why `eq:appc-coset-volume` already sums over all four saddles).
  - `[1.3]` Upgraded the $4\times 4$ instanton current quadrature to exact analytical $dR/dx$ (verified against finite differences to $<10^{-8}$, eliminating `IntegrationWarning`), directly checking $\sum_\mu \mathrm{tr}(\mathcal{J}_\mu^2)/(-(4\pi\lambda)^2) = 7.999979$ (exact $8$).
  - `[1.4]` Added direct Grassmann checks of $\delta S/(\sigma E\,ds^2) = 1.0$ across `bb`, `ff`, and exact monomial-by-monomial equality in `bf/fb` (Error 1); direct Berezin Gaussian integral $|\int d\Xi\,e^{-ds_1^2}| = 1558.545457 = \langle e_0^2\rangle^4$, $16\times$ larger than $|\mathrm{Pf}(G_{\mathrm{odd}})|$ (Error 2); and full $8\times 8$ SUSY supermatrix evaluation of `u^{-1} u_0^{-1} J_x^{int} u_0 u` on all four saddles (`d(+1), d(-1), c(+1), c(-1)` each giving `-511.9987 pi^3`), yielding the SUSY bare coefficient `-9.408013665` (exact det) / `-9.399723779` (PV-summed det) vs exact $-4e^2/\pi = -9.408038423$.
  - `[Test D1]` Printed the explicit honest interpretation directly in `verify.py` stdout.

---

## Reviewer Request 2: Withdraw the sub-$1/\pi$ APBC fixed-point conclusion

**Reviewer request:**
> Please withdraw the conclusion that the APBC runs show there is no fixed point below $1/\pi$: at the same $K_0$ and $L$ the periodic runs give a very different conductivity (for example $K_0=1, L=32$: $0.149$ APBC against $1.001$ PBC; $K_0=2, L=8$: $0.212$ against $1.001$), so these points are still dominated by boundary conditions, and no one-parameter-scaling test is made below $1/\pi$ (your distribution collapse tests are at larger $g$); growth with $L$ at these sizes does not establish the asymptotic flow $g(L)$.

**Exact changes made:**
- **Withdrawn claims:** Completely withdrew Result #3 of the previous submission ("Unbroken positive flow from deep below $1/\pi$ ... No signature of any finite attractive fixed point $g^* \in (0.02, 3.45)$") and every statement in `Claim`, `Which open part`, `Verification`, and `Comparison with known results` claiming to rule out an attractive fixed point below $1/\pi$ or to track bulk flow from $g \approx 0.02$.
- **Reframed Suite C in `verify.py` and `SOLUTION.md` as a boundary-condition diagnostic (`[Diag C]`):**
  - `verify.py` now labels every square ($W/L = 1$) point explicitly as `[BC-DOMINATED, <1/pi]`, `[BC-SENSITIVE]`, or `[BC-CONVERGED mean]`, asserts that all 7 square APBC points with $\langle g\rangle < 1/\pi$ have $\Delta_{\mathrm{BC}} > 0.78$ ($\langle g\rangle_{\mathrm{PBC}} \approx 1.001$), and prints `[Diag C]` explicitly stating that these points do **not** establish asymptotic bulk flow below $1/\pi$.
  - Removed the previous `beta_mean > 0` / `beta_typ > 0` sub-$1/\pi$ bulk-flow framing from Suite C.
- **Added explicit BC-convergence check `[Check D0]` in Suite D and narrowed bulk-flow scope:**
  - `verify.py` Suite D now prints `[Check D0]` comparing PBC vs APBC across all 11 wide-strip Suite D points (continuum $W/L = 2$ and tangent-fermion $W/L = 3$), confirming statistical agreement ($z_{\mathrm{BC}} \in [0.06, 2.22]$) across the entire BC-converged range $g \in [0.58, 1.81]$.
  - Restricted all bulk RG flow conclusions in `SOLUTION.md` strictly to the BC-converged range $g \in [0.58, 1.81]$ (plus deep metallic square $g \approx 3.4$) and explicitly noted that our 1PS distribution tests apply to $g \ge 0.95$, leaving BC-independent bulk flow below $1/\pi$ transparently open.

---

## Reviewer Request 3: Cite Adam, Brouwer, & Das Sarma (`arXiv:0811.0609`) and state what is new beyond it

**Reviewer request:**
> Please cite Adam, Brouwer and Das Sarma (`arXiv:0811.0609`) and state what is new beyond it: it studies the same Gaussian-disorder Dirac model, subtracts the $(1/\pi)\ln(L/\xi)$ weak-antilocalization term and compares with self-consistent Boltzmann theory at large $K_0$, and its Eq. (2) with $n^* = K_0/(2\pi^2\xi^2)$ already gives $g = \sqrt{K_0}/(2\pi)$, about $0.16\sqrt{K_0}$, per cone.

**Exact changes made:**
- **Downloaded, audited, and cited `arXiv:0811.0609` (Phys. Rev. B 79, 201404(R), 2009):** Opened the LaTeX source (`resub.tex`), PDF, and Grace EPS data (`fig3.eps`, `fig4.eps`), added `arXiv:0811.0609` as Source #3 in `SOLUTION.md` (`Sources`), and credited it prominently in `Result`, `Which open part`, `Derivation` (Sec. 4.1), `Verification`, and `Comparison with known results`.
- **Withdrawn overclaimed novelty:** Completely withdrew the previous claim that Suite B extended Bardarson et al. (2007) by $16\times$ in $K_0$ or discovered the large-$K_0$ metallic $\sqrt{K_0}$ scaling of average conductivity as a new result (explicitly noting that `0811.0609` already simulated up to $K_0 = 400$ at $L = 50\xi, W = 200\xi$ and derived $g_B \sim \sqrt{K_0}/(2\pi) \approx 0.1592\sqrt{K_0}$ per cone from Eq. (2) with $n^* = K_0/(2\pi^2\xi^2)$).
- **Added direct quantitative benchmark (`[Bench B0]` in `verify.py`) and exact differential-vs-chord WAL reconciliation (`Derivation` Sec. 4.1):**
  - Derived the exact identity linking `0811.0609`'s differential conductivity $\sigma_{\mathrm{ABDS}}(L) = [W\,dR/dL]^{-1}$ to chord conductivity $g(L)$ under WAL: $\sigma_{\mathrm{ABDS}}(L) = g(L)^2/(g(L)-1/\pi) = g(L) + \frac{1}{\pi} + \frac{1}{\pi^2 g(L)} + \mathcal{O}(g^{-2})$.
  - Evaluated `0811.0609` Eq. (2) $g_B(K_0)$ directly in `verify.py` (`0.7369, 0.8886, 1.1837, 1.6308, 1.9808, 2.2779` at $K_0 = 12.25, 25, 50, 100, 150, 200$) and compared our finite-difference $[W\Delta R/\Delta L]^{-1} - \frac{1}{\pi}\ln\sqrt{L_1 L_2}$ against `0811.0609` Fig. 4: at $K_0 = 50$ ($L = 8 \to 16$), our `1.597` matches `0811.0609` Fig. 4 (`1.608`) to $0.7\%$ (asserted $< 3\%$).
- **Explicitly isolated what is genuinely new beyond `0811.0609` (and `0705.0886`):**
  - `0811.0609` computed only ensemble-averaged conductivity. Our new contribution in the strong smooth-disorder regime is **full-distribution one-parameter scaling control on $P(g)$** (`Fit B2` + `Suite E`, for $g \ge 0.95$): establishing the classical-puddle 1PS breakdown scale $L/\xi \lesssim \sqrt{K_0}$ ($\delta\mathrm{Var}_{\mathrm{cl}} \propto K_0\xi^2/(WL)$, Fit B2 variance decay to exact symplectic UCF `0.0595` with $V_0 = 0.0453 \pm 0.0175$, $p = 0.969 \pm 0.189$, $q = 0.978 \pm 0.246$, sample-to-sample correlations $r(g, U_{\mathrm{rms}}) = 0.593$–$0.621$, KS/Levene rejections) and restoration of full-$P(g)$ 1PS for $L/\xi \gtrsim \max(8, \sqrt{K_0})$ (including the $\theta = \pi$ vs $\theta = 0$ Markoš–Schweitzer MIT contrast at $\langle g\rangle \approx 1.45$).

---

## Additional Self-Audit Improvements

1. **Corrected wording on the $(p,q) = (2,2)$ $O(3)$ benchmark (`Derivation` Sec. 2.2):** Replaced the imprecise phrase "$\mathscr{C}_{2,2}^{\mathrm{true}} = 256\pi^3 e^{-4} = 4 \times (64\pi^3 e^{-4})$, matching 4 independent $O(3)$ instantons" with the exact statement: the 4-saddle partition function is $4 \times 32\pi e^{-4} = 128\pi e^{-4}$, and because the $G$-invariant Kubo formula `eq:appc-invariant` averages over all $pq = 4$ generators across the two decoupled $O(3)$ spheres, $\mathscr{C}_{2,2}^{\mathrm{true}} = 256\pi^3 e^{-4}$ equals **$1\times$** Pruisken & Burmistrov's (2005, Eq. `ss1`) exact single-$O(3)$-sphere ($s = \pm 1$ summed) stiffness renormalization $D_{11}(2\pi)^4 e^{2\gamma} = 256\pi^3 e^{-4}$ (whereas Bi–Fu–Shen obtained $64\pi^3 e^{-4}$, $4\times$ too small).
2. **Zero warnings under `python3 -W error`:** Replaced finite-difference radial derivatives inside `scipy.integrate.quad` with exact analytical derivatives for the constrained instanton profile; `cd /tmp && python3 -W error /workspace/submission/PC-002054/verify.py` completes cleanly with exit code `0` and zero warnings in `94.0 s`.
3. **Suggested revised issue title (removing sub-$1/\pi$ / instanton-detection overclaims):**
   `[PC-2054] Exact class-AII 1-instanton RG (correcting arXiv:2612.24068), BC-converged single-cone flow, and full-distribution 1PS control`
