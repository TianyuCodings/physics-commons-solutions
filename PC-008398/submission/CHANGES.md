# Revision Notes for Issue #13079 (PC-8398)

This revision thoroughly addresses all three reviewer requests from `revision-1` on GitHub issue #13079, together with citation and equation-number corrections identified by auditing every primary arXiv source.

---

## Response to Reviewer Point 1 — Citation of Issue #12999 (PC-7019) and Scope Restatement

> *1. Please cite issue #12999 (PC-7019), which already states $D_p(\mathrm{VP}) = 0.0437990157 + 1.5800093422 = 1.6238083580$, and restate this submission (title, Result, comparison table) so that these values are not claimed as new and the contribution is only what goes beyond that issue.*

**Changes made:**
- **Title, Result, Claim, Which open part, Sources, and Comparison table** in `SOLUTION.md` have all been completely restated so that **no** three-loop vacuum-polarization value is claimed as new.
- **GitHub issue #12999 (PC-7019)** is explicitly cited and credited throughout for all of its already-established three-loop hard pieces:
  - $D_p(\mathrm{VP}_{1\times 1}) = +0.0437990157338(1)$,
  - $D_p(\mathrm{VP}_{2,\mathrm{irr}}) = +1.580009342221(1)$,
  - $D_p(\mathrm{VP}_2) = +1.623808357955(1)$,
  - $D_p(\mathrm{LbL}\times\mathrm{VP}_1) = +1.5012(10)$ (completing $D_p^{(N_f^2)} = +1.5450(10)$).
- The claimed contribution is restricted strictly to what goes **beyond issue #12999 and published literature**:
  1. The closed-form $1^1S_0$ HV-$\overline{\mathrm{MS}}$ third-order non-Coulomb pNRQED bound-state constant $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e) = (-\frac{71}{20}-\frac{13}{3}\ln 2+\frac{1}{2}\ln^2 2)\pi^2-\frac{253}{864}\pi^4 = -90.834598599$ (plus general-$nS$ shift and NDR comparison).
  2. The scheme-matched HV-$\overline{\mathrm{MS}}$ assembly of $D_p^{(\mathrm{deriv})}(m_e) = +1.273877746$, $D_p^{(\mathrm{cross},\,f_2)}(m_e) = -103.107465644$, and $D_p^{(\mathrm{cross},\,c_2)}(m_e) = +51.252863377$ (subtotal $-141.415323120$).
  3. The exact three-loop multiplicative IR renormalization constant $\tilde{Z}_{p,2\gamma}(\epsilon)$, complete $\mu$-running of $2\operatorname{Re} c_p^{(3),\mathrm{ren}}(\mu)$, exact bare-vs-renormalized shift $+2(\frac{\pi^2}{4})c_p^{(1,\epsilon)} = +31.304358945$, and complete scheme-matched reduction of $D_p$:
     - Pure EFT + $4\gamma$ (independent of #12999): $D_p = +40.7936(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren}}(m_e)$;
     - Separating #12999's $D_p(\mathrm{VP}_2)$: $D_p = +42.4174(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,non\text{-}VP}_2}(m_e)$;
     - Separating all of #12999 ($D_p(\mathrm{VP}_2) + D_p(\mathrm{LbL}\times\mathrm{VP}_1)$): $D_p = +43.9186(1654) + 2\operatorname{Re} c_p^{(3),\mathrm{ren,\,rem}}(m_e)$.
- In `verify.py` (Part 5.1), the numerical evaluation of $D_p(\mathrm{VP}_{1\times 1})$ and $D_p(\mathrm{VP}_{2,\mathrm{irr}})$ is retained strictly as an **independent 14-digit reproduction cross-check of issue #12999**, explicitly labeled as not claimed as new.

---

## Response to Reviewer Point 2 — Derivation of Part II Constants, Non-Circular Computation in `verify.py`, and Justification of $\frac{3}{3-2\epsilon}$

> *2. Please give the derivation of the finite constants in Part II: state the $1^3S_1$ base expression with its source equation numbers and compute $D_p^{(nC)}$ from it (`verify.py` types these fractions in and asserts the result against typed values), and justify the factor $3/(3-2\epsilon)$ in $v_{m,p}^{(1,2\gamma)}(\epsilon)$.*

**Changes made:**
- **Complete $1^3S_1$ base expression with verified equation numbers (`SOLUTION.md` Section 3.1):**
  - Explicitly stated the full general-$n$ $1^3S_1$ QED expressions for $f_2^{nC}/(16\pi^2)$ (`2409.05960` Eq. (C.20)), $f_3^{nC,\mathrm{log}}/(64\pi^2)$ (`0705.4518` Eq. (32); `2409.05960` Eq. (C.21)), and $c_{\psi,3}^{nC}/(64\pi^2)$ (`0705.4518` Eqs. (33)–(34) with `1312.4791` Eqs. (4.103)–(4.105), reproducing `2409.05960` Eq. (C.22) for all $n \ge 1$ and giving $-\frac{1639}{180}\pi^2 - \frac{109}{864}\pi^4$ at $n=1$, as well as reproducing Baker et al. `1402.0876` Eq. (14)'s $-\frac{1019}{180}\pi^2$).
  - Proved why in pure QED ($C_A = 0, n_l = 0, \beta_0 = 0$) all Coulomb corrections $f_{1,2,3}^C$, all mixed double insertions (`2409.05960` Eq. (2.112)), and all spin-dependent soft $1/m^2$ potentials (`1312.4791` Eqs. (4.84)–(4.87)) vanish identically, isolating the entire $1^1S_0 - 1^3S_1$ shift to single insertions of $\Delta v_0(\epsilon)$ and $\Delta v_m^{(1)}(\epsilon)$.
- **Direct derivation of the $G_0(E)^2$ single-insertion master formula (`SOLUTION.md` Section 3.2 & `verify.py` Part 3.1):**
  - Derived the residue expansion of $G_0(E)$ directly from `2409.05960` Eq. (2.53) to obtain $R_0(n) = \frac{1}{2} + \frac{2}{n} - S_1(n)$ and the exact $G_0(E)^2$ shift laws in `2409.05960` Eqs. (2.51), (2.107), (2.110).
  - Validated the derived shift formula non-circularly on all four published Uehling $C_F^2 T_F$ terms (`0705.4518` Eq. (31); `2409.05960` Eqs. (C.21)–(C.22)) for $n = 1, 2, 3$.
- **Eliminated ALL circular typed-fraction assertions in `verify.py`:**
  - Built an exact `Fraction`-based truncated Laurent-series algebra (`LSeries` over $\mathbb{Q}[1, \ln 2, \ln^2 2, \pi^2]$) in `verify.py` Parts 1–4.
  - `T_s(eps)` is computed symbolically from $d_s$-dimensional Pauli/HV-$\gamma_5$ index-pair counting (`verify.py` Part 2.1).
  - `v_0(eps)`, `v_q^{(1)}(eps)`, and `v_m^{(1, non-ann)}(eps)` are computed symbolically by expanding the raw rational/Gamma expressions of `1312.4791` Eqs. (4.57), (4.78)–(4.83), (4.98) (`verify.py` Parts 2.2–2.4), cross-checked by Cauchy contour integration.
  - `v_{m,p}^{(1,2g,HV)}(eps)` is computed symbolically from $2\frac{3}{3-2\epsilon}K_{2\gamma}(\epsilon)$ (`verify.py` Part 1.3), cross-checked by Cauchy contour integration.
  - The $1^3S_1$ base is constructed directly from `0705.4518` Eqs. (32)–(34) plus the computed $\mathcal{O}(\epsilon)$ potentials (`verify.py` Part 3.2), and $f_{2,p}^{nC,\mathrm{HV}}$, $D_p^{(nC,\,1^1S_0,\,\mathrm{HV})}(m_e)$, and $D_p^{(\mathrm{deriv})}(m_e)$ are all **computed** from those inputs (`verify.py` Parts 3.3–3.4, 4.1).
- **Direct $d$-dimensional justification of $\frac{3}{3-2\epsilon}$ in $v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon)$ (`SOLUTION.md` Section 2 & `verify.py` Part 1):**
  - Evaluated the $e^-(p)e^+(p) \to 2\gamma^*(q, 2p-q)$ tree tensor explicitly in $4\times 4$ Dirac spinors, proving $M_{\mathrm{NR}}^{\mu\nu}(q) = 2\sqrt{2}\,i\,\epsilon^{\mu\nu 0 k}\bar{q}_k$, exact $R_\xi$ transversality $q_\mu M^{\mu\nu} = (2p-q)_\nu M^{\mu\nu} = 0$, triplet vanishing for all $m_s$, and forward contraction $+16|\bar{\mathbf{q}}|^2$.
  - Showed that $SO(d-1)$ rotational invariance of $D_1, D_2, D_3$ yields $\int d^d q\,\frac{|\bar{\mathbf{q}}|^2}{D_1 D_2 D_3^2} = \frac{3}{d-1}\int d^d q\,\frac{\mathbf{q}^2}{D_1 D_2 D_3^2} = \frac{3}{3-2\epsilon} I_{2\gamma}$.
  - Proved via (a) exact algebraic reduction of CMY's antisymmetric tensor $T_{[\mu\nu]}^{\alpha\beta}$ (`hep-ph/9910488` Eq. (22)) to Abreu–Larin's projector $\mathcal{P}_{\mathrm{Larin}}$ (`2211.08838` Eq. (2.10)), (b) explicit generalized Kronecker-delta contractions for $d_s = 3, 4, 5, 6, 7$, and (c) direct $d=6$ ($8\times 8$ Clifford algebra, $d_s = 5$) matrix trace verification that fixed-4D HV, CMY transverse averaging, and the Abreu–Larin $d$-dimensional $\epsilon$-projector all give the **exact same** factor $\frac{3}{3-2\epsilon}$ (and verified agreement with the all-$d$ optical theorem, plus a negative control showing dropping $\frac{3}{3-2\epsilon}$ breaks unitarity at $\mathcal{O}(\epsilon)$).
  - Explicitly demonstrated why $\operatorname{Im} v_{m,p}^{(1,2\gamma,\mathrm{HV})}(\epsilon)$ cancels identically out of $D_p^{(nC)}$ in both the amplitude and optical-theorem formulations.

---

## Response to Reviewer Point 3 — Exact Definition of $c_p^{(3),\mathrm{ren}}(m_e)$ and End-to-End Scheme-Matching Proof

> *3. Please define $c_{p,0}^{(3,\mathrm{non\text{-}VP})}$ precisely ($d$-dimensional conventions and IR-pole subtraction) and show that the finite constants above are computed in that same scheme, since otherwise $D_p = 42.42(17) + 2 c_{p,0}$ has no testable content.*

**Changes made:**
- **Precise operational definition (`SOLUTION.md` Section 1):** Fixed all four pillars of the **HV-$\overline{\mathrm{MS}}$ scheme**:
  1. $d = 4 - 2\epsilon$, $\overline{\mathrm{MS}}$ measure $\tilde{\mu}^{2\epsilon}\frac{d^d k}{(2\pi)^d}$ with $\tilde{\mu}^2 = \frac{\mu^2 e^{\gamma_E}}{4\pi}$ ($S_\epsilon = (4\pi)^\epsilon e^{-\epsilon\gamma_E}$).
  2. On-shell $m_e, Z_2^{\mathrm{OS}}, Z_3^{\mathrm{OS}}, \alpha$ (identical to decoupled $\alpha^{(n_l=0)}_{\overline{\mathrm{MS}}}$ to all orders in pure QED).
  3. HV $\gamma_5$ prescription (proved identical to CMY and Abreu–Larin for $1^1S_0\to 2\gamma$).
  4. Multiplicative $\overline{\mathrm{MS}}$ IR renormalization $c_p^{\mathrm{ren}}(\mu) = \lim_{\epsilon\to 0}[\tilde{Z}_{p,2\gamma}(\epsilon)\,c_p^{\mathrm{bare}}(\epsilon)]$ (following `1401.3004` Eqs. (4)–(5), `2203.11231` Eq. (3), and `2211.08838` Eq. (4.1)), with the exact complex pure-pole factor $\tilde{Z}_{p,2\gamma}(\epsilon)$ (including the imaginary $2\gamma$-cut pole $+i\frac{\pi^3}{8\epsilon}$) explicitly given and cross-checked in the non-annihilation sector against Egner et al. `2203.11231` Eq. (8) to exact rational zero.
- **Explicit bare-vs-renormalized matching shift & $\mu$-independence (`SOLUTION.md` Sections 1, 4 & `verify.py` Part 4):**
  - Proved algebraically (and verified numerically on 10 random complex symbolic parameter tuples in `verify.py` Part 4.3) that $c_p^{\mathrm{bare}}\psi_{1,\mathrm{bare}} = c_p^{\mathrm{ren}}\psi_{1,\mathrm{ren}}$ and $|c_p^{\mathrm{bare}}|^2 |\psi_1(0)|_{\mathrm{bare}}^2 = |c_p^{\mathrm{ren}}|^2 |\psi_1(0)|_{\mathrm{ren}}^2$, with $2 c_p^{(1)}(\epsilon)\tilde{Z}_p^{(2)}(\epsilon)$ and the imaginary $2\gamma$-cut pole $+i\frac{\pi^3}{8\epsilon}$ cancelling identically, and explicitly verified $\frac{d D_p(\mu)}{d\ln\mu} \equiv 0$ symbolically and across $\mu/m_e \in \{0.25, 0.5, 1, 2, 4\}$ (`verify.py` Part 4.2).
  - Derived the exact finite shift between $c_p^{(3),\mathrm{ren}}(m_e)$ and the naively pole-subtracted bare hard amplitude $\operatorname{fin}[c_p^{(3),\mathrm{bare}}(m_e)]$:
    $$c_p^{(3),\mathrm{ren}}(m_e) - \operatorname{fin}\!\big[c_p^{(3),\mathrm{bare}}(m_e)\big] = +\frac{\pi^2}{4}\,c_p^{(1,\epsilon)}(m_e) = \frac{\pi^2}{4}\left(-1 + \frac{\pi^2}{4} + 4\ln 2 + \frac{7}{4}\zeta_3\right) = +15.652179472740\ldots$$
    ($+31.304358945481\ldots$ in $D_p$), using $c_p^{(1,\epsilon)}(m_e)$ from CMY (`hep-ph/9910488` Table I) and Abreu et al. (`2211.08838` Appendices A–B). Both the renormalized and bare-amplitude forms of $D_p$ are now explicitly stated so that any future three-loop hard calculation can test $D_p$ directly without scheme ambiguity.
- **End-to-end scheme proof across every component (`SOLUTION.md` Sections 1–4 & `verify.py` Part 4):** Verified convention-by-convention across `0705.4518`, `0706.2733`, `1312.4791`, `2409.05960`, `1104.1418`, `1104.3138`, `1401.3004`, `1402.0876`, `2203.11231`, `2206.03848`, and `2211.08838`, backed by the 5-way exact rational acid test, a negative control showing that switching to NDR breaks $B_{2\gamma}$ by $-\pi^2$, an exact rational general-$n^1S_0$ ($n = 1,2,3,4$) short-distance factorization proof confirming that all $n$-dependent $L_m$ terms ($\ln n, 1/n, 1/n^2, S_1(n)$) cancel identically to $0/1$ across $f_3^{nC} + f_3^{us} + D_p^{(\mathrm{deriv})}$ (yielding exact excited-state $C_p(n)$ and $D_p^{(nC,\,n^1S_0,\,\mathrm{HV})}(m_e)$), and a phenomenological width check reproducing Abreu et al. `2206.03848` Eqs. (5.21)–(5.22) to $<3\times 10^{-7}\ \mu\mathrm{s}^{-1}$ and quantifying our known $D_p$ shift ($+0.004421 \pm 0.000017\ \mu\mathrm{s}^{-1}$, $2.08\ \mathrm{ppb}$) against Al-Ramadhan & Gidley (1994).

---

## Additional Citation & Equation-Number Corrections (Primary-Source Audit)

While verifying every arXiv paper directly from its primary LaTeX source and metadata, we corrected all citation, title, journal, and equation-number errors present in earlier drafts:
- `arXiv:hep-ph/0008099`: corrected title to *$\mathcal{O}(\alpha^3 \ln \alpha)$ corrections to positronium decay rates* (previously misstated as hyperfine splitting).
- `arXiv:0705.4518`: corrected title to plural *wave functions*.
- `arXiv:1401.3004` vs `arXiv:1401.3005`: properly separated Marquard, Piclum, Seidel & Steinhauser (`1401.3004`, *Three-loop matching of the vector current*, Eqs. (4)–(5)) from Beneke, Kiyo, Marquard, Penin, Piclum, Seidel & Steinhauser (`1401.3005`, *Leptonic decay of the $\Upsilon(1S)$ meson at third order in QCD*, Eq. (1)).
- `arXiv:1402.0876`: corrected title wording (*Hyperfine*, *one-photon*) and equation reference for $r^{(2)}$ to Eq. (11) (with $r^{(3)}$ in Eq. (14)).
- `arXiv:2409.05960`: corrected author list to M. Beneke and Y. Kiyo (only two authors), journal reference to JHEP **07** (2025) 274, and verified exact LaTeX-compiled equation numbers `(2.51)`, `(2.53)–(2.54)`, `(2.107)`, `(2.110)`, `(2.112)`, `(2.115)`, `(C.2)`, `(C.20)–(C.23)`.
- `arXiv:2206.03848` and `arXiv:2211.08838`: corrected JHEP section-numbered equations (`2206.03848` Eqs. (5.3), (5.10)–(5.12), (5.15); `2211.08838` Eqs. (2.10), (3.1), (3.15), (3.19), (4.1), (4.23)–(4.24)) and corrected the title of `2211.08838` to *Two-loop form factors for pseudo-scalar quarkonium production and decay*.
- `arXiv:1506.03835`: corrected authors/title/journal to G. S. Adkins, C. Parsons, M. D. Salinger, and R. Wang, *Positronium energy levels at order $m\alpha^7$: vacuum polarization corrections in the two-photon-annihilation channel*, Phys. Lett. B **747** (2015) 551–555, Eqs. (8), (16).
- `arXiv:1712.05173` & Adkins–Pfahl (1999): corrected authors to R. N. Lee and K. T. Mingulov, cited as preprint `arXiv:1712.05173` (2017) Eq. (22) for analytic $B_{4\gamma}$, and directly credited Adkins & Pfahl, Phys. Rev. A **59** (1999) R915 for $-14.5(6)$.
- Replaced all `.tex` line numbers previously cited as equation numbers in `verify.py` (`1312.4791` Eqs. 3360–3391/3673 $\to$ Eqs. (4.78)–(4.82), (4.105); `0705.4518` Eq. 602 $\to$ Eq. (31); `1402.0876` Eq. 282 $\to$ Eq. (14); `2206.03848` Eqs. 152–158/177 $\to$ Eqs. (5.10)–(5.12), (5.15)).
