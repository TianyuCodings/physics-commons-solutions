# Revision Summary for PC-001680 (Issue #12721)

Every reviewer request on issue #12721 has been addressed in `SOLUTION.md` and `verify.py`.

---

## Request 1: Narrow title and summary claims strictly to what is proved; label scalar, Maxwell, and gravitational exclusions explicitly; remove unsupported claims that Reall's linear test fails or is resolved

**Reviewer request**:
> 1. Please narrow the title and summary claims to what is proved: Reall's Section 2 proposal concerns a stationary symmetry-breaking zero mode of the black hole itself, but your gravitational exclusion covers only N >= 8 (N >= 7 numerically) on singly spinning Myers-Perry, with nothing gravitational for any black ring and nothing excluded for rings with d > 1, so statements that there are no stationary zero modes on Myers-Perry and balanced black rings, or that Reall's linear test fails or is resolved, are not supported (scalar and Maxwell exclusions should be labelled as such).

**Exact changes made**:
1. **Narrowed title** (H1 of `SOLUTION.md`, replacing the `#12721` issue title):
   - **Old title**: `[PC-1680] Solution: No zero-energy null orbits or stationary zero modes on 5D Myers-Perry and balanced black rings; Reall's linear test fails`
   - **New title**: `Absence of zero-energy null orbits on 5D Myers–Perry black holes and 0 <= d <= 1 balanced Pomeransky–Sen'kov rings, 2D (d, t) null-orbit phase diagram, and field-specific stationary zero-mode exclusions`
2. **Removed all unsupported global claims and Reall-test claims**:
   - Removed every statement claiming "no stationary zero modes on Myers–Perry and balanced black rings", or that "Reall's linear test fails", "directly resolves Reall's linear test", or "directly tests Reall's §2.1 proposal" as settled.
   - Added an explicit **Scope Summary** table and **"What is NOT proved or claimed"** paragraph at the top of `## Result` (and echoed in `## Which open part` and `## Comparison with known results`), explicitly acknowledging that Reall's §2.1 proposal concerns a stationary symmetry-breaking **gravitational** zero mode of the black hole itself (including low harmonics), that low-$N$ gravitational modes remain open, and that no zero-mode exclusion is proved for balanced PS rings with $d > 1$ and $t \ge t_*(d)$ (noting accepted submissions `#8655` and `#11390` at $d = 2, t \approx 0.9457$).
3. **Explicitly labelled every exclusion by field type, background, harmonic range, and analytic vs. numerical status**:
   - **Massless scalar ($s = 0$, $\Box_g \Phi = 0$)**: Excluded analytically for all $N \ge 1$ on all 5D Myers–Perry black holes (rational $\Omega_2/\Omega_1$) and all balanced PS rings (rational $d$) with $P > 0$ globally (proved analytically for all $0 \le d \le 1$, including Emparan–Reall $d = 0$, and holding for $d > 1$ whenever $0 < t < t_*(d)$).
   - **Maxwell 1-form ($s = 1$, $-\Box_g v = 0$)**: Purely analytic spin-independent exclusion for $N \ge 3$ ($N_*(1) \le 2.893$) on singly spinning 5D MP; analytic finiteness $N_*(1;\lambda) < \infty$ plus numerical exclusion $N \ge 3$ ($N_*(1) \le 2.285$) across Emparan–Reall rings $\lambda \in [0.001, 0.99]$; analytic finiteness plus representative grid thresholds on doubly spinning MP ($N_*(1) \in [2.04, 2.47]$) and balanced PS rings ($d=1, t=0.5$: $N_*(1) \approx 2.52$; $d=2, t=0.5 < t_*(2)$: $N_*(1) \approx 2.77$).
   - **TT linearized vacuum gravitational ($s = 2$, $W_2 h = -\Box_g h - 2\mathrm{Riem}(h) = 0$)**:
     * Singly spinning 5D MP ($0 \le \eta < 1$): Purely analytic spin-independent exclusion for $N \ge 8$ ($N_*(2) \le 7.595$), sharpened numerically to $N \ge 7$ ($N_*(2) \le 6.909$) over $a/r_+ \in [0, 1000]$; low harmonics $1 \le N \le 7$ analytically ($1 \le N \le 6$ numerically) explicitly marked **open**.
     * **Added Emparan–Reall black rings ($d = 0$) gravitational analysis (Suite 4 of `verify.py`, §4 of `SOLUTION.md`)**: Proved purely analytically that $g_{\psi\psi} > 0 \implies g^{tt} < 0$ globally (via exact cancellation of $H(y)$ across the ergosurface) and $R_2(\lambda), R_3(\lambda) < \infty$ for every $\lambda \in (0, 1)$, so every Emparan–Reall ring admits a finite high-$N$ gravitational threshold $N_*(2;\lambda) < \infty$. Computed the exact boosted-4D-Schwarzschild thin-ring limit ($R_2 \to 1/8$, $R_3 \to 2\sqrt{3} \approx 3.464102$) and verified via exact Cartan-coframe ADM curvature ($\max|\mathrm{Ric}| \le 3.7\times 10^{-6}$) across $\lambda \in [0.001, 0.99]$ that $R_2 \le 0.21709$ and $R_3 \le 3.46393$, yielding the numerical high-$N$ gravitational exclusion **$N \ge 6$** ($N_*(2) \le 5.5771 < 6$). Low harmonics $1 \le N \le 5$ remain explicitly **open**.
     * **Added sub-critical balanced PS rings gravitational analysis (Suite 4F of `verify.py`, §4 of `SOLUTION.md`)**: Using Chruściel–Szybka (`1010.0213`, $g^{tt} < 0$), proved analytic finiteness $N_*(2) < \infty$ on any non-extremal rational-$d$ balanced PS ring with $P > 0$ globally (including $d > 1$ rings with $0 < t < t_*(d)$), and added representative numerical ADM grid checks at $d = 1, t = 0.5$ ($N_*(2) \approx 6.15$) and $d = 2, t = 0.5 < t_*(2)$ ($N_*(2) \approx 6.91$).
4. **Updated `## Comparison with known results`** to include accepted Physics Commons full solution **#11390** alongside **#8655**, plus additional perturbation and causality literature directly read (`hep-th/0606076`, `0803.1371`, `0907.2248`, `0911.0802`, `1006.1904`, `1010.0213`, `1809.07795`).

---

## Request 2: Correct the characterization of $d = 1$ vs. $d > 1$ null-orbit formation, explicitly verify $(u, t) = (1/4, 1/2)$ and $(1/2, 1/2)$, and limit the title's no-null-orbit claim for rings to $0 \le d \le 1$

**Reviewer request**:
> 2. Please correct the statement that d = 1 separates global positivity from null-orbit formation for d > 1, because not every d > 1 balanced ring has a zero-energy null orbit: (u,t) = (1/4,1/2) with d about 2.00 and (u,t) = (1/2,1/2) with d about 1.18 both have V_x + V_y > 0 everywhere outside the horizon, consistent with your own contact curve t_*(d) > 0.93, so for d > 1 the existence of an orbit depends on t; please also limit the no-null-orbit claim in the title to rings with 0 <= d <= 1.

**Exact changes made**:
1. **Limited the title's no-null-orbit claim for rings strictly to $0 \le d \le 1$** (as shown above).
2. **Corrected every misstatement about $d = 1$ across `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`**:
   - **Old wording**: *"establish the exact sharp threshold $d = 1$ separating global positivity ($0 \le d \le 1$) from null-orbit formation ($d > 1$)"* (and *"separating global timelikeness ... ($0 \le d \le 1$ PS black rings) from stationary zero-energy null-orbit formation ($d > 1$ PS rings)"*).
   - **New wording**: Explicitly states that for **$d > 1$**, not every balanced ring has a zero-energy null orbit—existence **depends on $t$**. Specifically:
     * $d = 1$ is the exact threshold in $d$ separating the constant-$d$ families ($0 \le d \le 1$) where $V_x + V_y > 0$ globally for **all** $t \in [0, 1)$ (and $V_y(y) > V_y(-1/u)$ everywhere) from the constant-$d$ families ($d > 1$) that develop a zero-energy null orbit above a near-extremal threshold $t \ge t_*(d) \in (t_*(\infty), 1)$;
     * The actual 2D phase boundary in $(d, t)$ space separating global positivity ($V_x + V_y > 0$ everywhere outside the horizon, no zero-energy null orbit) from null-orbit formation ($V_x + V_y \le 0$ somewhere outside the horizon) is the contact curve **$t = t_*(d)$ for $d > 1$** (with $t_*(d)$ decreasing monotonically from $1$ as $d \to 1^+$ to $t_*(\infty) = 0.937564897081389\dots$ as $d \to \infty$).
3. **Added exact Sturm positivity proofs for the reviewer's two points** (Theorem 2(b), §5 of `SOLUTION.md`, and Suite 5A of `verify.py`):
   - **$(u, t) = (1/4, 1/2)$** ($d = \frac{17\sqrt{2}}{12} \approx 2.00346921 > 1$): Exact $\mathbb{Q}[x], \mathbb{Q}[s]$ Sturm root counting proves $V_x(x) > 113/100$ on $(-1, 1)$ (numerical min $1.13605952$ at $x \approx -0.224183$) and $V_y(y) > -21/50$ on $(-4, -1)$ (numerical min $-0.41087589$ at $y \approx -3.009601$), hence **$V_x + V_y > 71/100 = 0.71 > 0$ everywhere outside the horizon** (actual minimum $+0.72518363$).
   - **$(u, t) = (1/2, 1/2)$** ($d = \frac{5\sqrt{2}}{6} \approx 1.17851130 > 1$): Exact $\mathbb{Q}[x], \mathbb{Q}[s]$ Sturm root counting proves $V_x(x) > 61/50$ on $(-1, 1)$ (numerical min $1.22586513$ at $x \approx -0.441848$) and $V_y(y) > -59/100$ on $(-2, -1)$ (numerical min $-0.58745516$ at $y \approx -1.746012$), hence **$V_x + V_y > 63/100 = 0.63 > 0$ everywhere outside the horizon** (actual minimum $+0.63840997$).
4. **Added purely analytic proof that every constant-$d > 1$ family crosses $V_x + V_y = 0$ at some $t_*(d) \in (0, 1)$** (Theorem 2(b), §5 of `SOLUTION.md`, Suite 5B–5C of `verify.py`):
   - Small-$t$ positivity: As $t \to 0^+$ along fixed $d > 1$, $V_x + V_y = \frac{1}{1-x^2} + O(\sqrt{t}) > 0$ globally.
   - Extremal ($t = 1$) negativity: Proved identically in $\mathbb{Q}(u)$ for all $u \in (0, 1)$ ($d = \frac{1+u^2}{2u} \in (1, \infty)$) that
     $$V_x(-u)\Big|_{t=1} = \frac{5 + 2u^2 + 5u^4 - 4u^6}{4}, \qquad \lim_{y\to -1/u^+} V_y(y)\Big|_{t=1} = \frac{-6 + u^2 - 8u^4 + 5u^6}{4}, \qquad \text{Sum} = -\frac{(1 - u^2)^3}{4} < 0,$$
     guaranteeing exterior negativity for all $t < 1$ sufficiently close to $1$ along every constant-$d > 1$ curve.
   - Suite 5C additionally checks numerically across $d \in \{1.05, 1.25, 2, 5, 50\}$ that $\min(V_x + V_y) > 0$ for $0 < t < t_*(d)$ and $< 0$ for $t_*(d) < t < 1$.
