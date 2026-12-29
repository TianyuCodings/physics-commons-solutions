# Changes Addressing Reviewer Requests on Issue #11855 (PC-000147)

This revision directly addresses all three reviewer requests on issue `#11855`, updates all claims and numerical checks in [SOLUTION.md](file:///workspace/submission/PC-000147/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-000147/verify.py), and adds comparison with the orthogonal PC-147 submission `#13716`.

---

## Request 1 — Withdraw or correct the "cancellation-independent" valence-formula floor and its corollary $\operatorname{Im}\tau \ge 3.11$ for $k \le 11$

- **Reviewer's critique:** $E_4(\tau)$ (weight 4) vanishes at $\tau = \omega$ where $k\operatorname{Im}\tau = 2\sqrt{3} \approx 3.46$, so $|\det Y(\tau)|$ can be arbitrarily small there; any replacement bound must state and justify its assumptions about the region of $\tau$, zeros away from the cusp, and the size of the leading coefficient.
- **What was changed:**
  1. **Completely withdrew** the "cancellation-independent" claim and any unconditional fundamental-domain bound $k_{\det Y_f}\operatorname{Im}\tau \ge 34.25$ / $\operatorname{Im}\tau \ge 3.11$.
  2. **Added explicit counterexamples** in `SOLUTION.md` (Theorem I.4, Derivation Sec. 1.4, Table 2) and `verify.py` (`[I.4b]`):
     - Elliptic zero ($k=4$): $|E_4(\omega)| = 1.47\times 10^{-15}$ at $\operatorname{Im}\tau = \sqrt{3}/2 \approx 0.8660$ ($4\operatorname{Im}\tau = 3.4641$).
     - Elliptic zero ($k=6$): $|E_6(i)| = 6.66\times 10^{-16}$ at $\operatorname{Im}\tau = 1.0000$ ($6\operatorname{Im}\tau = 6.0000$).
     - Interior bulk zero ($k=12$): $|E_4(\tau)^3 - 1.000915\, E_6(\tau)^2| = 0$ at $\tau_0 = 2.3i$ ($12\operatorname{Im}\tau_0 = 27.6$).
     - Overall normalization: $\det Y_f(\tau) = C_f q^{v_q}(1+\dots)$ can be made arbitrarily small by lowering $|C_f|$.
  3. **Replaced with a rigorously proved Conditional Near-Cusp Determinant Bound** under three explicit, justified hypotheses:
     - **(H1)** $1 \le k_{\det Y_f} \le 11$ (the no-bulk-zero regime of `2506.23343`, where $\dim\mathcal{M}_k(\mathbf{1}_p) \le 1$ forces $\det Y_f(\tau) = C_f \eta^{2c} E_4^a E_6^b$ with $4a+6b+c=k$ to be a single monomial with zero bulk zeros);
     - **(H2)** $\operatorname{Im}\tau \ge y_0 = 1.2$ (strictly bounded away from the elliptic zeros $\tau=\omega, i$; using Weierstrass product and geometric Fourier tail bounds $< 10^{-54}$, verified both analytically and on a grid across $\operatorname{Re}\tau \in [-1/2, 1/2]$ and all $k \le 11$ monomials, we prove $|E_4(\tau)| \ge 0.8718 > 0.08135 \ge |\eta(\tau)|^8$ and $|E_6(\tau)| \ge 0.7274 > 0.02320 \ge |\eta(\tau)|^{12}$, hence $|\eta^{2c} E_4^a E_6^b| \ge |\eta(\tau)|^{2k} \ge m_\eta(1.2)^k e^{-\frac{\pi}{6}k\operatorname{Im}\tau}$ with $m_\eta(1.2) = 0.998937$);
     - **(H3)** an explicit leading cusp coefficient floor $|C_f| \ge C_{\min}$.
  4. **Old vs. new numbers (for $k_{\det Y_u} = 11$ on $\operatorname{Im}\tau \ge 1.2$):**
     - *Old:* Unconditional "cancellation-independent" claim $\operatorname{Im}\tau \ge 3.11$ (holomorphic $C = y_t^3$) / $3.49$ ($C = 1$).
     - *New (conditional on H1–H3, holomorphic convention):* $\operatorname{Im}\tau \ge 3.11$ ($C_{\min} = y_t^3$), relaxing to $2.31$ ($C_{\min} = 10^{-2} y_t^3$); $\operatorname{Im}\tau \ge 3.49$ ($C_{\min} = 1$), $2.69$ ($C_{\min} = 10^{-2}$), $1.89$ ($C_{\min} = 10^{-4}$).
     - *New (conditional on H1–H3, canonically normalized minimal-Kähler physical convention $y_1 y_2 y_3 = (2\operatorname{Im}\tau)^{k/2}|\det Y_f(\tau)|$):* $\operatorname{Im}\tau \ge 5.83$ ($C_{\min} = 1$), $5.38$ ($C_{\min} = y_t^3$), $4.86$ ($C_{\min} = 10^{-2}$), $3.83$ ($C_{\min} = 10^{-4}$).

---

## Request 2 — Credit Fonseca & Grimus (`arXiv:1405.3678`) for already excluding the 17 sporadic cases at $3\sigma$ in 2014 and adjust novelty claims

- **Reviewer's critique:** Fonseca and Grimus (`arXiv:1405.3678`) already showed in 2014 that all 17 sporadic cases are excluded at $3\sigma$ and only the infinite series is compatible at $3\sigma$; the 17-sporadic exclusion is an update with newer data, not a new result, and claims of "completing that classification" must be adjusted.
- **What was changed:**
  1. Directly verified the Abstract and Section 6 Conclusions of `arXiv:1405.3678` (`mixing6.tex`, lines 71–79 and 2379–2395).
  2. Explicitly stated in **every relevant section** (`## Result`, `## Claim`, `## Which open part`, `## Derivation` Sec. 3.1, `## Verification` Table 4, `## Comparison with known results`, and `verify.py` `[III.1]`) that Fonseca and Grimus (2014) already ruled out all 17 sporadic cases at $3\sigma$, leaving only the infinite series $\mathcal{C}_2$ compatible at $3\sigma$.
  3. Reclassified our evaluation of the 17 sporadic matrices ($\ge 36.2\sigma$ NO ATM-tables, $\ge 34.0\sigma$ NO ATM-IC23) explicitly as a **quantitative data update** using December 2026 NuFIT 7.0 + JUNO 207.2-day data, removed all wording claiming to "complete" the Fonseca–Grimus classification or "close the program," and focused novelty statements strictly on what is genuinely new in Theorem III: (i) excluding the previously $3\sigma$-viable infinite series $\mathcal{C}_2$ at $8.52\sigma$ ($7.52\sigma$ conservative) in NO ATM-tables and $7.06\sigma$ ($6.64\sigma$ conservative) in NO ATM-IC23 even for continuous phase $\phi$, (ii) auditing all 10 semi-direct single-column patterns (pushing TM1 to $2.64\sigma$ and excluding 9/10 at $>3.7\sigma$), (iii) computing backward-RGE rescue bounds in both SM (Majorana & Dirac) and MSSM ($\tan\beta = 5$–$50$), and (iv) updating all 5 charged-lepton sum rules.
  4. *Old vs. new numbers:* All Theorem III numerical exclusions, RGE rescue bounds, and sum-rule bands remain unchanged and verified by `verify.py` (with Dirac $m_{ee}$ output cleaned up to `N/A (Dirac)` in `verify.py`).

---

## Request 3 — Remove or restate the unique $N_g = 3$ anomaly cancellation claim in Theorem II and its link to the origin of three families

- **Reviewer's critique:** With $w_\mu = k_{H_u} + k_{H_d} - h$, the identity reads $b'_3 = -3h + N_g(k_{H_u} + k_{H_d}) - (k_{\det Y_u} + k_{\det Y_d})$, and no condition in Theorem II selects $N_g = 3$.
- **What was changed:**
  1. **Completely removed** the claim of unique anomaly cancellation at $N_g = 3$ and every claimed link between Theorem II and explaining the origin of three generations (removed from title, `## Result`, `## Claim`, `## Which open part`, `## Derivation` Sec. 2.1, and `## Comparison with known results`).
  2. **Restated Theorem II.1 for general $N_g \ge 1$** displaying both equivalent forms side-by-side:
     $$b'_3 = -3h + N_g(k_{H_u} + k_{H_d}) - (k_{\det Y_u} + k_{\det Y_d}) = (N_g - 3)h + N_g w_\mu - (k_{\det Y_u} + k_{\det Y_d}),$$
     and explicitly stating that **no condition in Theorem II selects $N_g = 3$** (verified in `verify.py` `[II.1]` by checking both forms for $N_g = 1..5$ and constructing explicit non-negative determinant-weight solutions with $b'_3 = 0$ for every $N_g = 1..5$).
  3. Clarified what Theorem II genuinely establishes: the general-$N_g$ shift-invariant basis $(b'_3, B')$ (with $B'$ identically $N_g$-independent, and $b'_3 = 0$ at observed $N_g = 3$ generalizing the rigid-SUSY strong-CP relation of `2406.01689` to $k_{\det Y_u}+k_{\det Y_d} = 3w_\mu$ in 4D $\mathcal{N}=1$ SUGRA), the exact mod-2 exclusion of all $\Gamma_N$ and $4\nmid N$ double covers $\Gamma'_N$ under $B'=0$ for odd $h$, the $\det Y_e/\det Y_d$ asymmetry, and the $B'\neq 0$ string-threshold tension.

---

## Additional Rigor & Consistency Improvements

- **Minimal-Kähler physical normalization in Theorem II.3 (`det Y_e / det Y_d`):** Added the modular-invariant Kähler factor $(2\operatorname{Im}\tau)^{(k_{\det Y_e} - k_{\det Y_d})/2} = (2\operatorname{Im}\tau)^{3h/2}$ alongside the holomorphic estimate.
  - *Old (holomorphic only):* pure-cusp $\le 0.0316$ ($h=1$) / $\le 3.14\times 10^{-5}$ ($h=3$) at $\operatorname{Im}\tau \ge 2.2$; Eisenstein-dressed $12\Delta v_q = -1$ ($2.31\text{--}3.16$ on $\operatorname{Im}\tau \in [1.6, 2.2]$).
  - *New (minimal-Kähler physical + holomorphic):* pure-cusp physical ratio has global maximum over all $\operatorname{Im}\tau > 0$ equal to $0.5889$ ($h=1$) and $0.2043$ ($h=3$) at $\operatorname{Im}\tau = 3/\pi \approx 0.955$ (and $0.18\text{--}0.35$ / $0.0059\text{--}0.041$ on $\operatorname{Im}\tau \in [2.0, 2.7]$), still incompatible with $\det Y_e/\det Y_d = 2.37 \pm 0.06$ (Eqs. ratio product updated from $2.34 \pm 0.05$ to exact quadrature $2.34 \pm 0.06$); Eisenstein-dressed physical solutions are $12\Delta v_q = +1$ ($h=1$: $2.81\text{--}3.05$ on $[2.0, 2.7]$) and $12\Delta v_q = +5$ ($h=3$: $1.68\text{--}2.72$, crossing $2.37$ at $\operatorname{Im}\tau = 2.27$), which along with holomorphic $12\Delta v_q = -1$ all satisfy $\gcd(12\Delta v_q, 12) = 1$ and therefore still require $12 \mid N$ ($\Gamma'_{12}$).
- **Tightened Weinberg No-Go proof (Sec. 1.5, Step 4):** Explicitly proved that because $\Delta_2^{(e)} > 0$, entries attaining $\nu_1^{(e)}$ in distinct columns $a \neq b$ must lie in a common row $i^*$, making $r_{L_a} \equiv r_{L_b} \pmod N$ airtight.
- **Comparison with `#13716` & citation hygiene:** Updated `## Comparison with known results` to reference the orthogonal PC-147 submission `#13716` (submitted 2026-12-29), added the required Wikipedia problem source to `## Sources`, and removed two uncited references (`2512.13587`, `2412.19484`).
