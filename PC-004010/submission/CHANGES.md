# Revision Summary for PC-004010 (Issue #11757, rev-2)

The revision-round-2 reviewer request on Physics Commons Issue #11757 has been addressed in full across `SOLUTION.md` and `verify.py`. All rev-1 revisions (Part II Iritani et al. attribution, $L/a=24$ $q^4$ MC & Table II analysis, and bibliography fixes) are preserved intact.

---

## Reviewer Request (Revision Round 2)

> *1. In SOLUTION.md Sec. I.5 (point 2) the flowed conserved-vector-current factor differs between HV-Fierz (+4) and NDR (-4/3), although V_cons = zeta_V^{-1} Z_chi V_bare should not depend on the scheme. Please reconcile this (check the current matching taken from arXiv:2601.18883 against the NDR value, or give the finite current renormalization that relates the HV current to the conserved one), and then correct or withdraw the 'HV-Fierz = NDR' identity and state how the Part I matrices and V^2-normalized eigenvalues are to be converted to a scheme with a conserved current.*

---

## Changes Made

### 1. Exact Reconciliation of `+4` (`arXiv:2601.18883`) vs. `-4/3` (Conserved Vector Current / NDR)
- **Root cause identified and verified both by direct one-loop $D=4-2\varepsilon$ Feynman-gauge calculation (`[PASS I.5a]`) and verbatim in the primary literature:**
  - The conserved Noether vector current $V_\mu^{\mathrm{cons}} = Z_V^{\mathrm{GF}}(t)\,V_\mu^{\mathrm{bare}}(t) = \zeta_{V,\mathrm{cons}}^{-1}\mathring{Z}_\chi V_\mu^{\mathrm{bare}}(t)$ is strictly scheme-independent, with (Hieda & Suzuki `arXiv:1606.04193` Eqs. (2.4), (2.6), (2.14), (2.20); Borgulat et al. `arXiv:2311.16799` Eqs. (3.9), (3.11)–(3.12), (A.18)):
    $$\zeta_{V,\mathrm{cons}}^{-1}(t) = \zeta_{A,\mathrm{cons}}^{-1}(t) = 1 + \frac{\alpha_s}{4\pi} C_F\left(-\frac{1}{2} + \ln 432\right) + O(\alpha_s^2), \qquad \bigl[\zeta_{V,\mathrm{cons}}^{-1}(t)\bigr]^2 = 1 + \frac{\alpha_s}{4\pi}\left(-\frac{4}{3} + \frac{8}{3}\ln 432\right) + O(\alpha_s^2).$$
  - In bare HV at $D = 4 - 2\varepsilon$, the one-loop vertex Dirac contraction $\frac{1}{4}\gamma^\alpha\gamma^\rho \Gamma \gamma_\rho\gamma_\alpha$ yields $(1 - 2\varepsilon)\bar\gamma_\mu$ for $V_\mu$ ($Z_V^{\mathrm{bare,HV}} = 1$) and $(1 + 2\varepsilon)\bar\gamma_\mu\gamma_5$ for $A_\mu$ ($Z_5 = 1 - 4 C_F\frac{\alpha_s}{4\pi}$), so $\langle J_L^{\mathrm{bare,HV}} \rangle - \langle J_L^{\mathrm{cons}} \rangle = C_F\frac{\alpha_s}{4\pi}(+2\langle J_L \rangle - 2\langle J_R \rangle)$.
  - In Naterop–Stoffer's minimal chirally symmetric HV scheme (`arXiv:2310.13051`, adopted in Crosas & Stoffer `arXiv:2601.18883` `eq:DeltaLVLLnuu`/`eq:DeltaLVLRnuu`), the finite chiral counterterm $\delta_{\mathrm{fin}}^\chi(L_{L,R}) = +2 C_F\frac{\alpha_s}{4\pi} L_{R,L}$ (`arXiv:2507.08926` Eq. (4.4)) is purely off-diagonal: it removes only the chirality-flipping $-2\langle J_R\rangle$ term while retaining $+2\langle J_L\rangle$. Consequently, **neither $V_\mu^{\mathrm{HV,NS}}$ nor $A_\mu^{\mathrm{HV,NS}}$ is the conserved current** — as Naterop & Stoffer themselves explicitly point out in `arXiv:2507.08926` Sec. 4.1 (Eqs. (4.3)–(4.5)), where $O_{\nu d}^{V,LL/LR}$ gets a non-vanishing two-loop anomalous dimension $\gamma_J^{(1)} = +4\beta_0 C_F$ (`arXiv:hep-ph/9211304` Eq. (2.22)).
  - The exact finite current renormalization relating `arXiv:2601.18883`'s HV vector/axial currents to the conserved Noether currents is
    $$V_\mu^{\mathrm{cons}} = Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}\,V_\mu^{\mathrm{HV,NS}}, \qquad A_\mu^{\mathrm{cons}} = Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}\,A_\mu^{\mathrm{HV,NS}}, \qquad Z_V^{\mathrm{HV,NS}\to\mathrm{cons}} = 1 - 2 C_F\frac{\alpha_s}{4\pi} + O(\alpha_s^2) = 1 - \frac{8}{3}\frac{\alpha_s}{4\pi} + O(\alpha_s^2).$$
  - Multiplying `arXiv:2601.18883`'s current factor $\zeta_{V,\mathrm{HV,NS}}^{-1} = 1 + \frac{\alpha_s}{4\pi} C_F(+\frac{3}{2} + \ln 432)$ by $Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}$ reproduces $\zeta_{V,\mathrm{cons}}^{-1} = 1 + \frac{\alpha_s}{4\pi} C_F(-\frac{1}{2} + \ln 432)$ identically; squared, $+4 - 4 C_F = +4 - \frac{16}{3} = -\frac{4}{3}$.

### 2. Explicit Withdrawal of the Rev-1 `'HV-Fierz = NDR'` Identity
- **Before (rev-1 `SOLUTION.md` `## Result`, Sec. I.1, Sec. I.5 point 2, `## Verification`, `## Comparison with known results`, and `verify.py`):** Claimed a one-loop `'HV-Fierz = NDR'` identity $\zeta_{++,V\text{-norm}}^{-1} = 1 + a_s(-\frac{11}{12} - \frac{1}{2}\ell_t)$ under $V^2$-normalization by dividing $\zeta_{++}^{-1,\mathrm{HV\text{-}Fierz}}$ by $[\zeta_{V,\mathrm{HV,NS}}^{-1}]^2$ (`+4`) and $\zeta_{++}^{-1,\mathrm{NDR}}$ by $[\zeta_{V,\mathrm{cons}}^{-1}]^2$ (`-4/3`).
- **After (rev-2):** **Withdrawn everywhere** across `SOLUTION.md` and `verify.py`. Using the single scheme-independent conserved-current denominator $[\zeta_{V,\mathrm{cons}}^{-1}]^2 = 1 + \frac{\alpha_s}{4\pi}(-\frac{4}{3} + \frac{8}{3}\ln 432)$, we obtain:
  - **HV-Fierz:** $\zeta_{++,V\text{-norm}}^{-1,\mathrm{HV\text{-}Fierz}}(\mu, t) = 1 + \frac{\alpha_s}{4\pi}\bigl(+\frac{5}{3} - 2\ell_t\bigr) = 1 + a_s\bigl(+\frac{5}{12} - \frac{1}{2}\ell_t\bigr)$ ($1.01082$ at $\mu=2\,\mathrm{GeV}$, $\sqrt{8t}=0.20\,\mathrm{fm}$).
  - **Buras–Weisz NDR:** $\zeta_{++,V\text{-norm}}^{-1,\mathrm{NDR}}(\mu, t) = 1 + \frac{\alpha_s}{4\pi}\bigl(-\frac{11}{3} - 2\ell_t\bigr) = 1 + a_s\bigl(-\frac{11}{12} - \frac{1}{2}\ell_t\bigr)$ ($0.88496$ at $\mu=2\,\mathrm{GeV}$, $\sqrt{8t}=0.20\,\mathrm{fm}$).
  - They differ by the genuine scheme offset $+4 C_F\frac{\alpha_s}{4\pi} = +\frac{16}{3}\frac{\alpha_s}{4\pi} = +\frac{4}{3}a_s$. The spurious rev-1 cancellation arose solely because dividing by $[\zeta_{V,\mathrm{HV,NS}}^{-1}]^2$ instead of $[\zeta_{V,\mathrm{cons}}^{-1}]^2$ silently multiplied $\mathcal{O}^{\Delta I=2,\mathrm{HV\text{-}Fierz}}$ by $[Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}]^2 = 1 - 4 C_F\frac{\alpha_s}{4\pi}$, converting it into NDR.
  - Because `zetaInvMixingNormA` in `arXiv:2603.28517` Eq. (58) already uses the true conserved current $\zeta_{A,\mathrm{cons}} = \zeta_{V,\mathrm{cons}}$, all NNLO $|\Delta I|=2$ NDR values (`0.88496 -> 0.88505`, $\widetilde{C}_{V\text{-norm}}^{\Delta I=2}/C^{(0)} = 0.74778$, $1.04\%$ scale spread, and the entire flow-time scan table) remain completely valid and unchanged.

### 3. Exact One-Loop Conversion of Part I Matrices & $V_{\mathrm{cons}}^2$-Normalized Eigenvalues to a Conserved-Current Scheme
- Derived by direct one-loop calculation in $D = 4 - 2\varepsilon$ Feynman gauge (`[PASS I.5b]`) the complete one-loop conversion $\mathcal{O}^{\mathrm{NDR(BW)}} = \bigl[\mathbb{1} + \frac{\alpha_s}{4\pi}\,\Delta Z^{\mathrm{NDR(BW)}\leftarrow\mathrm{HV\text{-}Fierz}}\bigr]\mathcal{O}^{\mathrm{HV\text{-}Fierz}}$ from HV-Fierz to the standard conserved-current **Buras–Weisz NDR-$\overline{\mathrm{MS}}$** scheme (`arXiv:hep-ph/9211304`, `arXiv:1908.05295` $b_{\mathrm{ev}}=c_{\mathrm{ev}}=1$, `arXiv:2603.28517` Scheme 2, where $Z_V = Z_A = 1$ and $\gamma_J^{(1)} = 0$):
  - **$LL/RR$ current-current (including $\mathcal{O}^{\Delta I=2}$):** $\Delta Z_{LL/RR} = -4 C_F\mathbb{1}_2$ for arbitrary $N_c$ (matching `arXiv:2603.28517` `zetaInv1` Scheme 2 identically for $N_c = 3,4,5$).
  - **$LR$ current-current:** $\Delta Z_{LR}^{(\mathrm{dir,cross})} = \begin{pmatrix} -2N_c + 6/N_c & -4 \\ -3 & -3N_c + 6/N_c \end{pmatrix} \stackrel{N_c=3}{=} \begin{pmatrix} -4 & -4 \\ -3 & -7 \end{pmatrix}$, or $\Delta Z_{LR}^{(V1,V8)} = \begin{pmatrix} -4 C_F & 8 \\ 4 C_F/N_c & -3N_c + 10/N_c \end{pmatrix}$ for anti-Hermitian $T^A$ (matching `arXiv:2603.28517` `zetaInv2` and `gamma2` Scheme 2 identically via 4D Fierz for $N_c = 3,4,5$).
  - **Gluon penguins:** $\Delta Z_{\mathrm{peng}}^{\mathrm{Type\text{-}1}} = 0$ and $\Delta Z_{\mathrm{peng}}^{\mathrm{Type\text{-}2}} = +\frac{1}{2}\gamma_{\mathrm{op,Type\text{-}2}}^{(0)}$ ($+\frac{1}{3}P$ per unit of $Q_2$, matching `arXiv:hep-ph/9211304` Eqs. (3.12a), (3.13) and cross-checked across all 36/36 entries of the $6\times 6$ two-loop RGE in `arXiv:hep-ph/9211304` App. C for $N_f = 3,4,5$).
- Added to `SOLUTION.md` Sec. I.5 (point 2) and `verify.py` (`[PASS I.5b]`) the explicit closed-form $7\times 7$ ($N_f=3$) conversion matrix $\Delta Z^{\mathrm{NDR(BW)}\leftarrow\mathrm{HV\text{-}Fierz}}$ and resulting $M_c^{\mathrm{NDR(BW)}} = M_c^{\mathrm{HV\text{-}Fierz}} - (\Delta Z)^T$ (plus full $11\times 11$ $N_f=4$ verification in `verify.py`), confirming exact closure and `parity-even == parity-odd` (explained conceptually via the non-anomalous left-handed isospin rotation $(U_L, U_R) = (i\tau^1, \mathbb{1}) \in SU(2)_L$), while explicitly documenting the NDR one-loop penguin Fierz shift on $\theta_4^{(\ell)\prime} - (\theta_1^{(\ell)\prime} - \theta_2^{(\ell)\prime} + \theta_3^{(\ell)\prime})$ (`arXiv:hep-ph/9211304` Eq. (3.16)).
- **Old vs. New $|\Delta I|=1$ $\zeta^{-1}$ eigenvalues at $\mu=2\,\mathrm{GeV}$, $\sqrt{8t}=0.20\,\mathrm{fm}$ (`[PASS I.5c]`):**
  - **Rev-1 (buggy `Mc3_f + 3*CF*I`):** reported $7\times 7$ $V^2$-normalized eigenvalues `[0.8648, 1.3343]` as "HV-Fierz".
  - **Rev-2 (corrected, using true $[\zeta_{V,\mathrm{cons}}^{-1}]^2 = 1 + \frac{\alpha_s}{4\pi}(-C_F + 2C_F\ln 432)$, i.e. $M_c \to M_c - C_F\mathbb{1}$):**
    - $N_f=3$ ($7\times 7$) **HV-Fierz**: Ringed `[1.3411, 1.8106]` $\to$ true $V_{\mathrm{cons}}^2$-normalized **`[0.9907, 1.4602]`**.
    - $N_f=3$ ($7\times 7$) **NDR(BW)** (conserved current): Ringed **`[1.2269, 1.6381]`** $\to$ true $V_{\mathrm{cons}}^2$-normalized **`[0.8765, 1.2876]`**.
    - $N_f=4$ ($11\times 11$) **HV-Fierz**: Ringed `[1.3357, 1.8106]` $\to$ true $V_{\mathrm{cons}}^2$-normalized **`[0.9853, 1.4602]`**.
    - $N_f=4$ ($11\times 11$) **NDR(BW)**: Ringed **`[1.2221, 1.6381]`** $\to$ true $V_{\mathrm{cons}}^2$-normalized **`[0.8717, 1.2876]`**.
    - Explicitly clarified that rev-1's `[0.8648, 1.3343]` actually corresponded to uniformly rescaling all four-quark operators in HV-Fierz by $[Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}]^2 = 1 - 4 C_F\frac{\alpha_s}{4\pi}$ (ringed `[1.2153, 1.6847]`, $V_{\mathrm{cons}}^2$-norm `[0.8648, 1.3343]`), which coincides with NDR(BW) on the $LL/RR$ sector ($\mathcal{O}^{\Delta I=2}$) but differs on $LR$ and Type-2 penguins.

### 4. Newly Verified Primary Sources Added to `## Sources`
Added six primary references directly inspected from their arXiv LaTeX/ancillary sources:
- Ref. 33: K. Hieda and H. Suzuki, Mod. Phys. Lett. A **31**, 1650214 (2016), `arXiv:1606.04193`.
- Ref. 34: J. Borgulat, R. V. Harlander, J. T. Kohnen, and F. Lange, JHEP **05** (2024) 179, `arXiv:2311.16799`.
- Ref. 35: L. Naterop and P. Stoffer, JHEP **07** (2025) 237, `arXiv:2505.03871`.
- Ref. 36: L. Naterop and P. Stoffer, JHEP **02** (2026) 016, `arXiv:2507.08926`.
- Ref. 37: A. J. Buras, M. Jamin, M. E. Lautenbacher, and P. H. Weisz, Nucl. Phys. B **400**, 37 (1993), `arXiv:hep-ph/9211304`.
- Ref. 38: W. Dekens and P. Stoffer, JHEP **10** (2019) 197 [Erratum: JHEP **11** (2022) 148], `arXiv:1908.05295`.

### 5. Synchronized `README.md` & Ready-to-Paste Issue `#11757` Replacement Blocks
- Staged `/workspace/submission/PC-004010/README.md` synchronized verbatim with revised `SOLUTION.md` (replacing any stale v0 `PC-004010/README.md`).
- Audited `SOLUTION.md` claim hygiene (removed informal `"first-principles"` phrasing and verified embedded `verify.py` output matches actual `python3 -W error` stdout byte-for-byte).

#### Ready-to-Paste Replacement for `### Which open part does this address?` (<1,500 chars)
```markdown
PC-4010 (`2306.03211` Secs. VI–VII, `1511.02260` Secs. 3–4, `2605.07826` Sec. 2.3) poses two linked open tracks; this submission resolves the analytical renormalization and finite-volume mapping bottlenecks of both:

1. **Track 1 ($h_\pi^1$, $|\Delta I|=1$):** Derives closed-form $7\times 7$ ($N_f=3$) and $11\times 11$ ($N_f=4$) one-loop continuum SFTE matching matrices in both $SU(2)_I$-restored HV-Fierz and conserved-current Buras–Weisz NDR(BW), proves the $O(\alpha_s^0)$ power-divergence vector $v_{\mathrm{div}}=4(1,3,-1,0,0,0,0)$ and its 6D divergence-free subspace, and accounts for $99.61\%$ of `2306.03211` Table II's weighted light `B+D` sum.
2. **Track 2 ($|\Delta I|=2$ $pp({}^1S_0)\leftrightarrow pp({}^3P_0)$):** Delivers NNLO $V_{\mathrm{cons}}^2$-normalized NDR matching ($1.04\%$ scale spread), reconciles `2601.18883` (`+4`) vs. conserved current (`-4/3`) via $Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}=1-2C_F\frac{\alpha_s}{4\pi}$ (withdrawing rev-1 `'HV-Fierz = NDR'`), and evaluates the relativistic spin-$\frac{1}{2}$ $2+\mathcal{J}\to 2$ Lellouch–Lüscher mapping across CalLat (`1508.00886`), BaSc (`2505.05547`), and Granada PWA (`1410.8097`).

**Still open:** New dynamical LQCD ensembles ($a\to 0$, $m_\pi\to m_\pi^{\mathrm{phys}}$) for flowed 3pt/5pt correlators, two-loop $|\Delta I|=1$ SFTE / $O(\alpha_s/t)$ corrections, and QED / $m_u\neq m_d$ isospin breaking.
```

#### Ready-to-Paste Replacement for `### Earlier submissions this builds on` (<2,500 chars)
```markdown
Earlier accepted submission: **Issue #8873** (`xiaohuang-6`, commit `5cc19a71568280c7fda74e0070d4556dfe7aad9e`), which audited GLS/MMSE correlator estimators, tree-level $L^{\mathrm{sing},SP}$ identities, and primary-source errata while explicitly leaving gradient-flow/SFTE renormalization, continuum power-divergence subtraction, RG running, and finite-volume $2+\mathcal{J}\to 2$ mapping open. This submission (revision round 2 of `#11757`) addresses those open parts directly:

- **$h_\pi^1$ SFTE & power divergence (vs. `2306.03211`, `2601.18883`, `2311.05086`):** Identifies and resolves the $SU(2)_I$-breaking Fierz-evanescent shift $\Delta_{\mathrm{ev}}=\begin{pmatrix}0&-1\\0&N_c\end{pmatrix}$ in `2601.18883`; derives closed-form $7\times 7$ ($N_f=3$) and $11\times 11$ ($N_f=4$) one-loop SFTE matching matrices in HV-Fierz and conserved-current Buras–Weisz NDR(BW) (cross-checked against `2603.28517` Scheme 2 and all 36/36 entries of `hep-ph/9211304` App. C); proves $v_{\mathrm{div}}=4(1,3,-1,0,0,0,0)$ and its 6D divergence-free subspace ($99.61\%$ of `2306.03211` Table II light `B+D`).
- **$\mathcal{O}^{\Delta I=2}$ RG, conserved-current reconciliation & NNLO GF (vs. `1207.4996`, `2603.28517`, `1606.04193`, `2311.16799`, `2507.08926`):** Verifies 2-loop RGE equivalence (`2603.28517` Eq. (50) $\leftrightarrow$ `1207.4996` NDR); reconciles `2601.18883` (`+4`) vs. conserved current (`-4/3`) via $Z_V^{\mathrm{HV,NS}\to\mathrm{cons}}=1-2C_F\frac{\alpha_s}{4\pi}$ (withdrawing rev-1 `'HV-Fierz = NDR'`); $V_{\mathrm{cons}}^2$-normalization collapses NNLO $\mu$-spread to $1.04\%$ ($\widetilde{C}^{\Delta I=2}_{V\text{-norm}}/C^{(0)}=0.74778$).
- **$|\Delta I|=2$ $NN$ FV mapping (vs. `1511.02260`, `1703.07210`, `2505.05547`, `1410.8097`):** Credits Iritani et al. (`1703.07210`) for proving CalLat ERE fits fail infinite-volume pole residue positivity; derives spin-$\frac{1}{2}$ $2+\mathcal{J}\to 2$ mapping ($w_{N'N}\equiv 0$, $\mathcal{W}_{{}^3F_4,{}^1S_0}\equiv 0$), finite-volume residues & $L/a=24,32$ $q^4$ MC, $32\%$ $a_1^{-1}\to 1.22\%$ $K_{P_0}$ sensitivity, ${}^3P_0\text{--}{}^3F_4$ shifts ($\le 0.71\%$ at $L\ge 5\,\mathrm{fm}$), and optimal $1\to 0$ kinematics ($\Delta E=3\text{--}7\,\mathrm{MeV}$).
```
