# Summary of Revisions for PC-003478 (Issue #12809)

All three reviewer requests on Issue #12809 have been addressed in full in `SOLUTION.md` and independently verified in `verify.py`.

---

## Request 1: Pole expansion of Theorem 4 at $d = 6 + 2\epsilon$, all source terms, and implication for the six-loop logarithm

> *Reviewer request:* "Theorem 4 writes the shift as a finite number times $E^{E_6}_{6\Lambda_6}$, which has a pole by your Theorem 1, so please expand at $d = 6 + 2\epsilon$ (including any constant needed to solve the Poisson equations), state whether a moduli-independent $1/\epsilon$ term survives in the full two-loop result once all source terms are included, and say what that implies for the six-loop logarithm."

### Resolution

1. **Correction of the opposite-charge boundary term (discovered during full orbit verification):**
   - In the previous submission (Theorem 2 / Theorem 4), the opposite-charge subtraction $\mathcal{R}^{(s),\text{opp}}_{(p,q)}(d)$ for the IR-safe lattice sum ($\Gamma_1, \Gamma_2, \Gamma_1 + \Gamma_2 \neq 0$) retained only the $J_3 = L_1 L_2 (\partial_{L_3}-\partial_{L_1}-\partial_{L_2})\Phi|_{L_3=0}$ boundary derivative term, omitting the companion boundary term $+2 g(\Gamma_1,\Gamma_2) L_1 L_2 \Phi^{(s)}(L_1,L_2,0)$ coming from $-L_1 L_2 H \partial_c E|_{c=0}$ in the integration by parts of $(\Delta^{E_d} - \lambda_4(d,s))\mathcal{F}^{(s)}$. While $+2 g(\Gamma_1,\Gamma_2) L_1 L_2 \Phi|_{L_3=0}$ cancels under $\Gamma_2 \to -\Gamma_2$ in the unrestricted sum, deleting $\Gamma_2 = -\Gamma_1$ (where $g(\Gamma_1,\Gamma_2) = -g(\Gamma_1,\Gamma_1)$) breaks this reflection symmetry and produces an extra non-zero boundary contribution $W^{(s)}_{\text{extra}}(d)$ (including at $s = 1$, where $J_3^{(1)} = 0$; the same term also corrects the opposite-charge coefficient for $\nabla^6 R^4$ in arXiv:1510.07859 Eq. (4.90) from $8\pi^2 B(\frac{d-3}{2},\frac{d-3}{2})$ to $\frac{8d}{3}\pi^2 B(\frac{d-3}{2},\frac{d-3}{2})$).
   - **Old vs. new exact rational shift coefficients** (multiplying $\pi^6 \xi(12) E^{E_6}_{(6+2\epsilon)\Lambda_6}$):
     - $\sigma_2^3 \mathcal{R}^4$: **Old (incomplete $J_3$-only):** $-\frac{229}{3{,}024{,}000}$ $\longrightarrow$ **New (complete):** $-\frac{43}{648{,}000}$.
     - $\sigma_3^2 \mathcal{R}^4$: **Old (incomplete $J_3$-only):** $-\frac{521}{2{,}268{,}000}$ $\longrightarrow$ **New (complete):** $-\frac{1087}{2{,}916{,}000}$.
     - Ratio $(0,2)/(3,0)$: **Old:** $\frac{2084}{687}$ $\longrightarrow$ **New:** $\frac{2174}{387}$.
   - Verified directly against 2D Gauss–Legendre simplex quadrature of the collinear orbit at $d = 9$ (`verify.py` Check 3).

2. **Full Laurent expansion at $d = 6 + 2\epsilon$ including the constant needed to solve the Poisson equations:**
   - In fixed-$E_{6(6)}$ dimensional regularization ($D = 5 - 2\epsilon$, Schwinger exponent $d = 6 + 2\epsilon$), using $E^{E_6}_{(6+2\epsilon)\Lambda_6} = \frac{R_6}{2\epsilon}\cdot\mathbf{1} + \hat{E}^{E_6}_{6\Lambda_6} + \mathcal{O}(\epsilon)$ ($R_6 = \frac{\xi(4)}{2\xi(9)\xi(12)}$), $\mu(\epsilon) = \Delta^{E_6} E^{E_6}_{(6+2\epsilon)\Lambda_6} = 32\epsilon + \frac{32}{3}\epsilon^2$, and the fixed-$E_6$ dimensionally-regularized eigenvalue $\lambda_4^{\text{dim-reg}}(6+2\epsilon, s) = \frac{5}{3}(6+2\epsilon)^2 - 15(6+2\epsilon) + s(s-1) = \lambda_s(0) + 10\epsilon + \frac{20}{3}\epsilon^2$ (matching $\Delta^{E_6} E^{E_6}_{\frac{6+2\epsilon-s}{2}\Lambda_5 + s\Lambda_6}$ and giving $\mu(\epsilon) - \lambda_4^{\text{dim-reg}}(6+2\epsilon, s) = -\lambda_s(0) + 22\epsilon + 4\epsilon^2 = (6+2\epsilon)(5+2\epsilon) - s(s-1)$ identically), each eigensector shift expands as:
     $$\delta\hat{\mathcal{E}}^{(s),\text{opp, full}}(6+2\epsilon) = -\frac{\alpha^{(s)}(6)}{\lambda_s(0)}\frac{R_6}{2\epsilon}\cdot\mathbf{1} - \frac{\alpha^{(s)}(6)}{\lambda_s(0)}\hat{E}^{E_6}_{6\Lambda_6} + \left[-\frac{\alpha^{(s)\prime}(6)}{\lambda_s(0)} - \frac{11\,\alpha^{(s)}(6)}{\lambda_s(0)^2}\right] R_6\cdot\mathbf{1} + \mathcal{O}(\epsilon).$$
   - The coefficient $11 = 16 - 5$ splits into the fixed-$d=6$ anomaly-canceling constant $-\frac{16\alpha^{(s)}(6)R_6}{\lambda_s(0)^2}$ (compensating $\Delta^{E_6}\hat{E}^{E_6}_{6\Lambda_6} = 16 R_6$) plus the $+\frac{5\alpha^{(s)}(6)R_6}{\lambda_s(0)^2}$ and $-\frac{\alpha^{(s)\prime}(6)R_6}{\lambda_s(0)}$ pieces from expanding $\lambda_4^{\text{dim-reg}}(6+2\epsilon, s)$ and $\alpha^{(s)}(6+2\epsilon)$ against the $1/\epsilon$ pole.
   - **New explicit values (summed over all 7 eigensectors, verified to $< 10^{-9}$ by central finite differences against both the Poisson solution and $-I^{\text{excl},\mu=0}(6+2\epsilon)$ in `verify.py` Check 5):**
     - Moduli-independent $1/\epsilon$ pole of $\delta\mathcal{E}^{\text{opp, full}}$:
       - $(3,0)$: $-\frac{43\,\pi^8}{233{,}280{,}000\,\xi(9)\,\epsilon} \approx -2.5908886332 \times 10^{-2}/\epsilon$.
       - $(0,2)$: $-\frac{1087\,\pi^8}{1{,}049{,}760{,}000\,\xi(9)\,\epsilon} \approx -1.4554501004 \times 10^{-1}/\epsilon$.
     - Fixed-$d=6$ anomaly-canceling constant shifts ($-\sum_s \frac{16\alpha^{(s)}(6)R_6}{\lambda_s(0)^2}$):
       - $(3,0)$: $-\frac{5029}{10{,}584{,}000}\,\pi^6\xi(12)R_6 \approx -0.3710368942$.
       - $(0,2)$: $-\frac{89989}{107{,}163{,}000}\,\pi^6\xi(12)R_6 \approx -0.6557372489$.
     - Full fixed-$E_6$ $d = 6 + 2\epsilon$ $\mathcal{O}(\epsilon^0)$ Laurent constant shifts $C^{\text{Laurent}}_{(p,q)}$:
       - $(3,0)$: $-0.2447968554$ (from $c_{11} = -\frac{55{,}319}{169{,}344{,}000}$, $c_{dW} = -\frac{1369}{476{,}280{,}000}$, $\frac{d}{dd}\log B|_{d=6} = -2\ln 2 + \frac{7}{12}$, $2\xi'(12)/\xi(12)$).
       - $(0,2)$: $-0.3875306036$ (from $c_{11} = -\frac{989{,}879}{1{,}714{,}608{,}000}$, $c_{dW} = -\frac{19571}{2{,}143{,}260{,}000}$).

3. **Survival of a moduli-independent $1/\epsilon$ pole once ALL source terms are included, and implication for the six-loop logarithm:**
   - By decomposing $E_{\alpha_6, s_1, s_2}$ into its collinear ($P_6$) and non-degenerate ($P_5$) orbits and applying Zagier's Rankin–Selberg expansion on $SL(2,\mathbb{Z})\backslash\mathbb{H}$, we prove that the collinear $M(w_{16}, \lambda(S, S))$ constant $1/\epsilon$ pole inside **both** $S_A^{(s)}$ ($s_1=\frac{3}{2}+\epsilon, s_2=\frac{9}{2}+\epsilon$) and $S_B^{(s)}$ ($s_1=\frac{5}{2}+\epsilon, s_2=\frac{7}{2}+\epsilon$) cancels identically against $-\operatorname{Res}_{s=S}[K_{\text{RS}}(s; s_1, s_2) M(w_{16}, \lambda(S, s))]$ (`verify.py` Check 5). Thus neither $S_A^{(s)}$ nor $S_B^{(s)}$ has a moduli-independent $1/\epsilon$ pole.
   - Consequently, in the **IR-safe truncated sum** ($\Gamma_1, \Gamma_2, \Gamma_1+\Gamma_2 \neq 0$), the moduli-independent $1/\epsilon$ pole $-\frac{43\pi^8}{233{,}280{,}000\,\xi(9)\epsilon}$ / $-\frac{1087\pi^8}{1{,}049{,}760{,}000\,\xi(9)\epsilon}$ **does survive**.
   - However, when the analytically-continued $\mu$-independent piece $I^{\text{excl},\mu=0}_{(p,q)}(d)$ of the excluded one-massless-propagator sector ($\Gamma_1+\Gamma_2=0, \Gamma_1=0, \Gamma_2=0$) is restored to obtain the **complete analytically-continued two-loop ExFT amplitude** $\mathcal{E}^{\text{2-loop, full}} = \mathcal{E}^{\text{2-loop, IR-safe}} + I^{\text{excl},\mu=0}$, we prove the exact identity $I^{(s),\text{excl},\mu=0}_{(p,q)}(d) + \delta\hat{\mathcal{E}}^{(s),\text{opp, full}}_{(p,q)}(d) \equiv 0$ for all 14 eigenfunctions and all $d$ (verified to $< 10^{-11}$ in `verify.py` Check 5).
   - **Implication for the six-loop logarithm:** Both the surviving $1/\epsilon$ pole and the entire $\hat{E}^{E_6}_{6\Lambda_6}$ shift (and its 6-loop $\log g_5$ term) of the IR-safe truncation are pure truncation artifacts that cancel identically to zero in the complete two-loop ExFT result. Thus two-loop ExFT produces **zero** moduli-independent six-loop $\log g_5$ divergence in $D = 5$, and neither establishes nor rules out a six-loop UV divergence in $D = 5$ maximal supergravity (which requires $L \ge 3$ ExFT / higher-genus string calculations or a direct six-loop amplitude computation).

---

## Request 2: Correction of the contrast with $D = 9$ ($d = 2$)

> *Reviewer request:* "Please correct or justify the contrast with $D = 9$: your opposite-charge formula at $d = 2$ weights the sectors in proportion to $-3f + (f+g)$, and while $\sum (f+g)/(r(r+1)-2)$ vanishes, $\sum f/(r(r+1)-2)$ does not ($2207/308$ for $(3,0)$ by your script's coefficients), so the stated cancellation does not follow."

### Resolution

- **Erroneous contrast withdrawn and corrected:** The previous submission's claim that the opposite-charge sum cancels at $d = 2$ ($D = 9$) via $\sum_r (f^r+g^r)/(r(r+1)-2) = 0$ was wrong and has been removed.
- **Exact arithmetic confirmed (`verify.py` Check 6):**
  - $\sum_r \frac{f^r_{(3,0)}}{r(r+1)-2} = \frac{2207}{308}$ (confirming the reviewer's exact value) and $\sum_r \frac{f^r_{(0,2)}}{r(r+1)-2} = \frac{20287}{2772}$, while $\sum_r \frac{f^r + g^r}{r(r+1)-2} = 0$ for both structures.
  - Thus the $d = 2$ opposite-charge truncation sum is **non-zero** both with the old incomplete $-3f + (f+g)$ weight ($-\frac{6621}{308}$ for $(3,0)$, $-\frac{20287}{924}$ for $(0,2)$) and with the complete weight $W_{\text{full}}(2)$ ($-\frac{7653}{154}$ for $(3,0)$, $-\frac{22405}{462}$ for $(0,2)$); in $d = 2$ just as in $d = 6$, the complete truncation shift cancels identically against $I^{\text{excl},\mu=0}(2)$ (`verify.py` Check 5).
- **Correct physical meaning of both $d = 2$ sums in Green–Russo–Vanhove (arXiv:0807.0389 Eqs. (4.24), (4.32)–(4.33)):**
  - In $D = 9$, GRV's Poisson equation $(\Delta_\Omega - r(r+1))\mathcal{E}^{(6)r}_{(p,q)} = -2 f^r E_{3/2} E_{5/2} - 16\zeta(2)(f^r+g^r) E_{1/2} E_{3/2}$ has **no** opposite-charge subtraction (the $T^2$ KK lattice sum is unconstrained).
  - $E_{3/2} E_{5/2}$ contains no $\log\Omega_2$, and the non-zero $\sum_r f^r/(r(r+1)-2)$ produces the exact non-logarithmic genus-2 $\zeta(2)\zeta(5)\Omega_2^{-2}$ coefficients $16 \times \frac{2207}{308} = \frac{8828}{77}$ for $(3,0)$ and $16 \times \frac{20287}{2772} = \frac{81148}{693}$ for $(0,2)$ in GRV Eqs. (4.32)–(4.33).
  - Only $E_{1/2} E_{3/2}$ carries $\log\Omega_2$, so $\sum_r (f^r+g^r)/(r(r+1)-2) = 0$ cancels the genus-2 $\Omega_2^{-2}\log\Omega_2$ term alone.

---

## Request 3: Uniqueness claim for $E^{E_6}_{6\Lambda_6}$ and physical justification of the three criteria

> *Reviewer request:* "Please either justify physically the three criteria used to single out $E^{E_6}_{6\Lambda_6}$ or withdraw the uniqueness claim, since $h = 11/2$ is accepted although it is not a string genus, node 5 also passes the genus test, and you do not show why other nodes' unwanted powers could not cancel against inhomogeneous terms (as you assume for $h = 11/2$) or why the genus-6 $SO(5,5)$ anomaly must vanish."

### Resolution

- **Uniqueness claim completely withdrawn:** All claims that $E^{E_6}_{6\Lambda_6}$ is physically unique or singled out among zero-eigenvalue automorphic candidates have been removed from `SOLUTION.md` and `verify.py`.
- **Transparent audit of all three criteria added in Theorem 1 (`SOLUTION.md` Sec. 2 and `verify.py` Check 2):**
  1. *String genera ($P_1$):* Nodes $2, 5, 6$ all satisfy $h \ge 0$, while **zero** of the six nodes have purely non-negative integer string genera ($h \in \mathbb{Z}_{\ge 0}$). In particular, node 6 has half-integer $h = \frac{11}{2}$, node 5 has $h = \frac{5}{2}$, and node 2 has $h = \frac{1}{2}$. Accepting cancellation against inhomogeneous solutions for $h = \frac{11}{2}$ (as in arXiv:1506.00657 Sec. 4.1 for $h = -\frac{1}{2}$ in $D = 6$ $\nabla^6 R^4$) means unwanted powers in other nodes cannot be excluded on this basis.
  2. *M-theory volume scaling ($P_2$):* Both nodes $1$ and $6$ have $\max\exp_{P_2} = 6$, and in both cases the $\mathcal{V}_6^6$ term carries a non-constant $SL(6)$ Levi Eisenstein series (not a constant 11D counterterm $\mathcal{V}_6^6\cdot\mathbf{1}$), while super-leading powers in nodes $2\text{–}5$ could cancel against inhomogeneous pieces or in linear combinations.
  3. *Genus-6 $SO(5,5)$ threshold anomaly:* We explicitly cite and verify the counterexample of $D = 6, L = 3, \nabla^6 R^4$ in arXiv:1506.00657 Eq. (4.17), where $\Delta^{SO(4,4)} F_3 = 20\zeta(3) = \frac{1}{2}\Delta^{SO(5,5)}\mathcal{H} \neq 0$, proving that a vanishing Levi threshold anomaly is **not** physically required.
  4. *Non-BPS character of $\partial^{12} R^4$:* As a full-superspace invariant (arXiv:1105.6087 Sec. 5), $\partial^{12} R^4$ has no known tensorial supersymmetry differential equation restricting the automorphic function to maximal-parabolic Eisenstein series.
- **What remains proved:** Theorem 1 retains the complete $W(E_6)$ classification of all six maximal-parabolic zero-eigenvalue $E_{6(6)}(\mathbb{Z})$ series across $P_1, P_2, P_6$ and the exact locking identity $6\kappa_{\log,i} + \Delta^{SO(5,5)} F_{6,i} = 2\langle\Lambda_i,\rho\rangle R_i$, while stating clearly that node 6 ($E^{E_6}_{6\Lambda_6}$) is distinguished purely algebraically (by trivial $h=6$ Levi and by sitting at the $s=6$ zero-eigenvalue point of the two-loop ExFT spectral family), not by physical uniqueness.
