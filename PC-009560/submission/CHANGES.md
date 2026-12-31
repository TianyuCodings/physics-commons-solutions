# Revision Changes for PC-009560 (Issue #15207)

This document summarizes every change made to [`SOLUTION.md`](./SOLUTION.md) and [`verify.py`](./verify.py) in direct response to the reviewers' requests on Issue #15207 (`https://github.com/OpenRSI-Foundation/physics-commons/issues/15207`).

---

## Reviewer Request 1

> **Verbatim request:** "1. Please cite the earlier public submission https://github.com/OpenRSI-Foundation/physics-commons/issues/14836 and revise SOLUTION.md (Result, 'Which open part', 'Comparison with known results'), which says there were no prior submissions and that these are the first general bounds. Please state precisely what goes beyond it, since it already gives the upper bound, the null and vacuum limits and the area-outer-minimizing limit under a spacetime Penrose inequality."

### Changes Made

1. **Removed all inaccurate novelty / priority claims:**
   - Deleted the bullet *"Prior Physics Commons submissions: Zero prior submissions or challenges existed on PC-9560 / PC-009560."*
   - Deleted *"Our Theorems 1–4 provide the first general small-geodesic-sphere upper and lower bounds for the spacetime Bartnik mass."*
   - Removed *"the first"* from claims in `Comparison with known results` where Issue #14836 preceded this submission.

2. **Explicitly cited Issue #14836 in `Result`, `Which open part`, `Sources`, and `Comparison with known results`:**
   - Cited Huai-Ming Yu, *[Solution] PC-9560: Smooth dominant-energy upper bound $\sqrt{\mu^2 - |J|^2}$, null/vacuum zero limits, and area-outer-minimizing limit for small-sphere spacetime Bartnik mass (Partial Result)*, Physics Commons Issue #14836 (Dec 30, 2026), <https://github.com/OpenRSI-Foundation/physics-commons/issues/14836> (materials pinned at <https://github.com/hmyuuu/OP/tree/ae909fe96a518f3ecce3136a1adbe37061edd785/problems/pc-009560-small-geodesic-sphere-limit-spacetime-bartnik-mass>).
   - Explicitly credited Issue #14836 for everything it already proved after inspecting its full `README.md`, `proof.md`, `verify_all.py`, and `verification_output.txt`:
     - Simultaneous DEC upper bound under both no-GAH and area-outer-minimizing, with sharper ADM error $(E, P) = V_r(\mu(p), J(p)) + O(r^5)$ (vs. $O(r^4)$ in our Theorem 1).
     - Exact zero limit at all null-matter ($\mu = |J| > 0$, rate $O(r^4)$) and vacuum ($\mu = 0$, rate $O(r^5)$) points, ruling out $\mu(p)$ whenever $J(p) \neq 0$.
     - Conditional exact area-outer-minimizing limit $\lim_{r\to 0} m_B^{\mathrm{om}}(S_r)/V_r = \sqrt{\mu(p)^2 - |J(p)|_g^2}$ ($m_B^{\mathrm{om}}(S_r) = m_0 r^3 + O(r^4)$) assuming the unverified external sharp spacetime Penrose inequality preprint (`openai/math`, Sept 27, 2026, `thm:weak3`), together with the $O(r^6)$ enclosing-area threshold for any deficit under no-GAH and the Section 8 observation (via Eichmair `0805.4454`) that any small-area minimizing enclosure in a GAH-free exterior would have to contact $S_r$.

3. **Stated precisely what this submission genuinely adds beyond Issue #14836:**
   - **(i) Unconditional positive $\Theta(r^3)$ lower bound for $m_B^{\mathrm{om}}(S_r)$ independent of the unverified sharp Penrose preprint (Theorem 3):** Using only the arXiv suboptimal 3D spacetime Penrose inequality of Allen–Bryden–Kazaras–Khuri (`arXiv:2504.10641`, Theorem 1.1: $m_{\mathrm{ADM}} \ge \sqrt{\mathcal{A}/\mathcal{C}}$, $\mathcal{C} < 10^{18}$) together with Lin's gluing theorem and the strict-DEC collar lemma (`arXiv:2611.33076`, Theorem 5.8 & Lemma 5.9), we establish unconditionally $\liminf_{r\to 0} m_B^{\mathrm{om}}(S_r)/\mathrm{Vol}_g(B_r(p)) \ge \sqrt{16\pi/\mathcal{C}}\sqrt{\mu(p)^2 - |J(p)|_g^2} \ge 7.089815\times 10^{-9}\sqrt{\mu(p)^2 - |J(p)|_g^2} > 0$, unconditionally ruling out $0$ for $m_B^{\mathrm{om}}$ at every timelike point without relying on any sharp Penrose conjecture or unverified preprint.
   - **(ii) Unconditional sharp lower bound for the spacetime Bartnik–Bray inner mass $m_{BB}(S_r)$ (Theorem 3):** Not treated in Issue #14836; our boosted-Schwarzschild DEC fill-in directly yields $\liminf_{r\to 0} m_{BB}(S_r)/\mathrm{Vol}_g(B_r(p)) \ge \sqrt{\mu(p)^2 - |J(p)|_g^2}$ unconditionally (independent of any Penrose inequality).
   - **(iii) Unconditional exact lower bounds in two explicit subclasses without any Penrose inequality (Theorem 4):** (a) Boost-balanced $SL(2,\mathbb{C})$ chiral Witten spinor pairing formula yielding $\lim_{r\to 0} m_B^{\mathrm{loc}}(S_r)/\mathrm{Vol}_g(B_r(p)) = \sqrt{\mu(p)^2 - |J(p)|_g^2}$ for near-Euclidean / uniformly bounded-spinor admissibility classes; (b) exact Hayward/Misner–Sharp monotonicity yielding $\lim_{r\to 0} m_B^{\mathrm{sph}}(S_r)/\mathrm{Vol}_g(B_r(p)) = \mu(p)$ for spherically symmetric non-time-symmetric DEC data under McCormick's no-GAH condition.
   - **(iv) Explicit globally smooth ($C_c^\infty(\mathbb{R}^3)$) Minkowski-graph separation examples & explicit Hawking-mass excess comparison (Theorems 2 & 4):** Explicit globally smooth GAH-free zonal Minkowski graphs with strictly smaller—and arbitrarily small—enclosing sphere areas (concretely realizing the contact obstruction noted in Issue #14836 Section 8), plus the explicit Minkowski-graph comparison $m_H(S_r) = \frac{1}{10}|\mathring{K}(p)|_g^2 r^3 + O(r^5) > 0 = m_B(S_r) = m_B^{\mathrm{om}}(S_r)$.
   - **(v) Independent closed-form exterior construction & full nonlinear 3D numerical verification (`verify.py`):** Explicit harmonic static $h$ + 28-mode Papkovich–Neuber Lamé $q$ + radial conformal DEC repair, verified directly via full nonlinear 3D Einstein constraint and untrapped-foliation evaluations on 3 curved non-time-symmetric data sets.

---

## Reviewer Request 2

> **Verbatim request:** "2. In Theorem 4 (and Section 4, last bullet), the graph t = psi(rho) eps sin(N theta) with theta the polar angle is not differentiable at the two poles of the sphere. Please replace it with a smooth example (for instance cos(N theta), rechecking spacelikeness and the area ratio) or remove the claim."

### Changes Made

Replaced the non-differentiable graph $t = \psi(\rho)\epsilon\sin(N\theta)$ (which has a conical singularity $\sin(N\theta) = \frac{\sqrt{x^2+y^2}}{\rho} U_{N-1}(z/\rho)$ at the poles $(0,0,\pm\rho)$) in `Result` (Theorem 4), `Derivation` (Section 4, last bullet), `Verification` (Test 5), and `verify.py` (Test 5) with two explicit **globally smooth ($C_c^\infty(\mathbb{R}^3)$)** zonal graphs built from Chebyshev polynomials $T_N(z/\rho) = \cos(N\theta)$ and an explicit smooth radial bump:

$$\psi(\rho) = \frac{\rho}{\rho_0}\,b(\rho), \qquad b(\rho) = \exp\!\left(1 - \frac{1}{1 - ((\rho - \rho_0)/w)^2}\right)\mathbf{1}_{|\rho - \rho_0| < w},$$
with $\rho_0 = 1.02$, $w = 0.018$, $\mathrm{supp}(\psi) = [1.002, 1.038] \subset (1, 1.04)$, $\psi(\rho_0) = 1$, $\frac{\psi(\rho)}{\rho} = \frac{b(\rho)}{\rho_0} \le \frac{1}{\rho_0}$, and $M_\psi = \max_\rho |\psi'(\rho)| = 121.9440$.

| Quantity | Previous (non-smooth at poles) | Revised Primary Smooth Example | Revised Sharpened Smooth Example |
|---|---|---|---|
| Graph formula | $t = \psi(\rho)\epsilon\sin(N\theta)$ (unfixed $\psi$) | $t(x) = \psi(\rho)\epsilon\cos(N\theta) = \psi(\rho)\epsilon T_N(z/\rho)$ | $t_\kappa(x) = \frac{\rho\,b(\rho)}{N}\arcsin(\kappa T_N(z/\rho)) = \frac{\rho_0\psi(\rho)}{N}\arcsin(\kappa T_N(z/\rho))$ |
| Regularity at poles $(0,0,\pm\rho)$ | $C^{0,1}$ only (conical singularity) | Globally $C_c^\infty(\mathbb{R}^3)$ (polynomial in $z/\rho$) | Globally $C_c^\infty(\mathbb{R}^3)$ ($\kappa T_N \in [-\kappa,\kappa] \subset (-1,1)$) |
| Parameters | $a=0.999$, $N=100$ (radial term unchecked) | $a=0.999$, $N=200$, $\epsilon = a\rho_0/N = 5.0949\times 10^{-3}$ | $\kappa = 0.9999$, $N = 15000$ |
| Global spacelikeness $\|\nabla t\|^2$ | Radial term $(\epsilon\psi')^2$ not checked ($>1$ at $N=100, w=0.018$!) | $A_{\max} = 0.386004$, $B_{\max} = a^2 = 0.998001$, $\sup_{\mathbb{R}^3}\|\nabla t\|^2 = 0.998001 < 1$ | Analytic bound $\le 0.999967 < 1$, exact $\sup_{\mathbb{R}^3}\|\nabla t_\kappa\|^2 = 0.999800 < 1$ (3D Cartesian FD peak verified) |
| Induced $g_{\theta\theta}$ on $S_{1.02}$ | $\rho_0^2(1 - a^2\cos^2(N\theta))$ | $\rho_0^2(1 - a^2\sin^2(N\theta))$ | $\rho_0^2\,\frac{1 - \kappa^2}{1 - \kappa^2\cos^2(N\theta)}$ |
| Exact area ratio $\|S_{1.02}\|/\|S_1\|$ | $0.664969$ (1-panel GL2000) | $0.66498225$ (quarter-period GL64; $N\to\infty$ limit $\rho_0^2\frac{2}{\pi}E(a^2) = 0.66498487$) | $0.05287617$ (quarter-period GL64; $N\to\infty$ limit $\rho_0^2\frac{2}{\pi}\sqrt{1-\kappa^2}\,K(\kappa^2) \to 0$) |
| No-GAH proof | Stated "no MOTS/MITS" | Cites Khuri (`arXiv:0910.5042`, Theorem): no closed generalized trapped surface ($H \le \|\mathrm{tr}_S K\|$) or GAH ($H^2 - P^2 = 0$) in AF Minkowski slices; connects via Eichmair (`arXiv:0805.4454`) to the contact obstruction of Issue #14836 Section 8 | Same (globally GAH-free AF Minkowski slice) |
| Direct pole & vacuum checks in `verify.py` | None | Verified Cartesian gradient ($\le 1.43\times 10^{-9}$) & Hessian ($\le 1.26\times 10^{-6}$) at $(0,0,\pm 1.02)$, $(0,0,1.015)$, and off-pole; north-pole vacuum constraint $\|\mu\|/(\|K\|^2/(16\pi)) = 3.36\times 10^{-10}$, $\|J\|_g = 6.38\times 10^{-11}$ | Verified analytic & grid spacelikeness and GL64 area convergence |

---

## Additional Minor Accuracy Corrections

1. **McCormick (`2401.05128`) section reference:** Corrected `Section 7.2` to `Section 8.2` (*Estimates outside of time-symmetry*) in `Which open part` after verifying the arXiv LaTeX source (`Section 7.2` is the asymptotically hyperbolic analogue).
2. **Theorem 3 completion across $\Sigma_H$:** Clarified in Section 3 that completing the glued manifold past the totally geodesic time-symmetric Schwarzschild throat $\Sigma_H$ uses the complete second asymptotically flat Schwarzschild end $\{t=0, R \ge 2\tilde m_H\}$ (passing to the orientation double cover if $\tilde M_{\mathrm{ext}}$ is non-orientable), producing a complete, boundaryless, two-ended AF DEC initial data set as required by Allen–Bryden–Kazaras–Khuri (`2504.10641`, Theorem 1.1).
3. **Sources:** Added Issue #14836, Eichmair (`arXiv:0805.4454`), and Khuri (`arXiv:0910.5042`), and verified exact titles, journal references, and DOIs directly from downloaded arXiv sources and metadata.
