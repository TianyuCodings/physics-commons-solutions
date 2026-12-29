# Changes in Revision of Issue #11515 (PC-000160)

This revision addresses all three numbered reviewer requests on issue `#11515`. Every new and revised number is reproduced directly by `/workspace/submission/PC-000160/verify.py` (stdlib, `numpy`, `scipy` only; zero network calls; exits `0` under `python3 -B -W error`).

---

## Request 1 — Narrow the headline, report Tier 1a/1b residuals beside the claim, and tie "4 to 5 $\sigma$ remains" strictly to conditional tiers

- **What changed in `SOLUTION.md` and `verify.py`:**
  - Narrowed the document title from *"Model-Independent Quantum-Mechanical No-Go Bounds on Lepton-Nuclear Non-Factorization..."* to *"Quantum-Mechanical Fock-Space and Conditional Bounds on Lepton–Nuclear Non-Factorization..."*, and removed all claims that non-factorization is ruled out model-independently (`## Result`, `## Which open part`, `## Derivation` Sec. 4 & 7, `## Comparison with known results`).
  - Explicitly separated **unconditional all-nucleon bounds (Tiers 1a/1b)** from **conditional bounds (Tiers 2a/2b, 3, 4)** right in `## Result` and `## Which open part`.
  - Reported the residual gallium anomaly significances at both Tier 1a and Tier 1b directly beside the main claim:
    - **Tier 1a** (all-nucleon, neutron-distribution-free, 2pF $^{71}\mathrm{Ge}$ proton density; $^{51}\mathrm{Cr}$ drop $\le 14.62\%$, $^{37}\mathrm{Ar} \le 16.90\%$): ground-state-only $\bar{R}=1.034$ ($0.95\sigma$ excess, no deficit), $(p,n)$ $\bar{R}=0.970$ (**$0.86\sigma$**), $(^3\mathrm{He},t)$ $\bar{R}=0.939$ (**$1.38\sigma$**).
    - **Tier 1b** (all-nucleon, assumed 2pF densities $R_p=3.957\text{ fm}, R_n=4.157\text{ fm}$; $^{51}\mathrm{Cr}$ drop $\le 12.01\%$, $^{37}\mathrm{Ar} \le 13.89\%$): ground-state-only $\bar{R}=1.003$ (**$0.09\sigma$**, no deficit), $(p,n)$ $\bar{R}=0.943$ (**$1.69\sigma$**), $(^3\mathrm{He},t)$ $\bar{R}=0.914$ (**$1.99\sigma$**).
    - Stated explicitly that without $(p,n)$ or nuclear-structure restrictions, non-factorization is bounded and the three published arXiv:2512.20560 fits (`DG`, `mDG`, `mTG`) are falsified pointwise, **but non-factorization is NOT ruled out model-independently**.
  - Tied the persistent **$\sim 4\text{–}5\sigma$ ($(p,n)$) / $\sim 3.7\text{–}4.1\sigma$ ($(^3\mathrm{He},t)$)** residual anomaly statement **strictly** to the conditional tiers (Tiers 2a, 3, and 4), reporting ground-state, $(p,n)$, and $(^3\mathrm{He},t)$ residual significances for every tier in Section 7 and `verify.py` Section `[8]`.

| Quantity | Previous (#11515) | Revised |
|---|---|---|
| Headline claim | "Model-Independent Quantum-Mechanical No-Go Theorem" ruling out non-factorization | Unconditional Fock-space bounds falsify `DG`/`mDG`/`mTG` and cap drops at $12.01\%\text{–}14.62\%$, **not** ruling out non-factorization model-independently; $\sim 4\text{–}5\sigma$ $(p,n)$ / $3.7\text{–}4.1\sigma$ $(^3\mathrm{He},t)$ remains only under conditional tiers |
| Tier 1a residual GA (added to `verify.py` `[8]`) | Not reported | GS $\bar{R}=1.034$ ($0.95\sigma$, $R>1$) / $(p,n)$ $0.86\sigma$ / $(^3\mathrm{He},t)$ $1.38\sigma$ |
| Tier 1b residual GA | Printed only in `[8]` stdout, omitted from `## Result` | Reported prominently beside claim in `## Result`, `## Which open part`, Sec. 4 & 7: GS $0.09\sigma$ ($\bar{R}=1.003$) / $(p,n)$ $1.69\sigma$ / $(^3\mathrm{He},t)$ $1.99\sigma$ |

---

## Request 2 — Correct the scope of Tiers 3 and 2a (HO $b=2.0\text{–}2.1\text{ fm}$ and realistic radial models for Tier 3; Slater-determinant / $pn$-separable restriction for Tier 2a)

- **Tier 3 (Active $fpg$ valence space, $Z_{\mathrm{val}}=4, N_{\mathrm{val}}=12$):**
  - Dropped the incorrect claim that fixing $\bar{\rho}_p^{\mathrm{val}}=\frac{4}{32}\bar{\rho}_p^{\mathrm{2pF}}$ and $\bar{\rho}_n^{\mathrm{val}}=\frac{12}{40}\bar{\rho}_n^{\mathrm{2pF}}$ ($2.38\%$ drop) covers "arbitrary radial wave functions." Relabeled it explicitly as **Tier 3a (proportional 2pF valence ansatz)**.
  - Added and verified **harmonic-oscillator (HO) $fpg$ valence dual bounds** at $b = 2.00, 2.05, 2.10\text{ fm}$ with four protons in $1p$, directly confirming the reviewer's $2.8\%\text{–}3.1\%$ range and scanning all Pauli-allowed $(1p, 0f, 0g)$ occupancies:
    - Closed-$pf$ neutrons ($p=1p^4, n=1p^6 0f^6$, Tier 3b): $^{51}\mathrm{Cr}$ drop $\le 2.82\%$ ($b=2.00\text{ fm}$), $2.94\%$ ($2.05\text{ fm}$), $3.05\%$ ($2.10\text{ fm}$) [$^{37}\mathrm{Ar} \le 3.28\%\text{–}3.55\%$]; residual GA $4.50\text{–}4.57\sigma$ ($(p,n)$) / $3.96\text{–}4.01\sigma$ ($(^3\mathrm{He},t)$).
    - Global maximum over all Pauli-allowed HO $fpg$ occupancies ($p=1p^4, n=1p^6 0g^6$, Tier 3b'): $^{51}\mathrm{Cr}$ drop $\le 2.88\%$ ($b=2.00\text{ fm}$), $3.00\%$ ($2.05\text{ fm}$), $3.12\%$ ($2.10\text{ fm}$) [$^{37}\mathrm{Ar} \le 3.35\%\text{–}3.62\%$]; residual GA $4.48\sigma$ ($(p,n)$) / $3.95\sigma$ ($(^3\mathrm{He},t)$) at $b=2.10\text{ fm}$.
  - Added **Woods–Saxon $fpg$ orbitals** (Tier 3c, Bohr–Mottelson + spin–orbit + Coulomb: drop $\le 3.16\%$ $^{51}\mathrm{Cr}$, $3.67\%$ $^{37}\mathrm{Ar}$, residual GA $4.47\sigma / 3.94\sigma$), **worst-case bimodal subdensities inside total 2pF** (Tier 3d: drop $\le 3.68\%$, residual GA $4.31\sigma / 3.83\sigma$), **HO $p=1p^4$ with arbitrary valence neutron shape** (Tier 3e: drop $\le 3.81\%\text{–}4.12\%$, residual GA $4.17\sigma / 3.73\sigma$ at $b=2.10\text{ fm}$), and **completely arbitrary radial shapes** bounded only by $\int B_{\mathrm{val}} \le 16$ on $[0, R_{\mathrm{cut}}]$ (Tier 3f: $4.46\%$ at $5.2\text{ fm}$, $5.64\%$ at $6.0\text{ fm}$, $7.13\%$ at $7.0\text{ fm}$).
- **Tier 2a (Weighted Ikeda / Slater-determinant bound):**
  - Corrected the scope in `## Result`, `## Derivation` Sec. 3, and `verify.py` from *"any Slater determinant / mean-field / HFB state in an arbitrary single-particle basis"* to strictly the case where the $J=3/2$ $^{71}\mathrm{Ga}$ ground state is itself a **single Slater determinant with definite $T_z$**, a **convex mixture** of such Slater determinants, or a **$pn$-separable state** $\hat\rho_{\mathrm{Ga}}=\sum_a p_a \hat\rho_p^{(a)}\otimes\hat\rho_n^{(a)}$ (equivalently $S^+(f) \le 3\int f^2\bar\rho_p\,dr$).
  - Explicitly stated that Tier 2a does **not** hold in general for **deformed angular-momentum-projected states**, **configuration-mixed/$pn$-correlated states**, or **general HFB states** ($pn$-HFB or projected HFB; unprojected deformed like-particle HFB is not a $J=3/2$ eigenstate).
  - Added and verified in `verify.py` Section `[1]` an explicit exact Fock-space 2-nucleon ($1p+1n$) counterexample: the Slater determinant $|p_{1\uparrow},n_{2\uparrow}\rangle$ gives $S^-(1)=S^+(1)=3 \le 3N$, whereas the coherent superposition $|\Psi_{S=1,T=1}\rangle = \frac{1}{\sqrt{2}}(p_{1\uparrow}^\dagger n_{2\uparrow}^\dagger - p_{2\uparrow}^\dagger n_{1\uparrow}^\dagger)|0\rangle$ gives $S^-(1)=S^+(1)=4 > 3N=3$ while satisfying the exact Ikeda identity $S^-(1)-S^+(1)=0$.

| Tier / Radial Model | Previous (#11515) | Revised $^{51}\mathrm{Cr}$ drop ($^{37}\mathrm{Ar}$) | Residual GA: GS / $(p,n)$ / $(^3\mathrm{He},t)$ |
|---|---|---|---|
| Tier 3a: Proportional 2pF ($4/32, 12/40$) | Claimed "arbitrary radial wave functions": $\le 2.38\%$ | Scoped strictly to proportional 2pF ansatz: $\le 2.38\%$ ($2.76\%$) | $3.04\sigma$ / $4.71\sigma$ / $4.10\sigma$ |
| Tier 3b: HO $b=2.00\text{–}2.10\text{ fm}$ ($p=1p^4, n=1p^6 0f^6$) | Not computed | $\le 2.82\%\text{–}3.05\%$ ($3.28\%\text{–}3.55\%$) | $2.90\text{–}2.82\sigma$ / $4.57\text{–}4.50\sigma$ / $4.01\text{–}3.96\sigma$ |
| Tier 3b': HO $b=2.00\text{–}2.10\text{ fm}$ max $fpg$ ($p=1p^4, n=1p^6 0g^6$) | Not computed | $\le 2.88\%\text{–}3.12\%$ ($3.35\%\text{–}3.62\%$) | $2.80\sigma$ / $4.48\sigma$ / $3.95\sigma$ (at $b=2.10$) |
| Tier 3c: Woods–Saxon $fpg$ ($p=1p_{3/2}^4, n=pf^{12}$) | Not computed | $\le 3.16\%$ ($3.67\%$) | $2.79\sigma$ / $4.47\sigma$ / $3.94\sigma$ |
| Tier 3d: Worst bimodal subdensity inside 2pF | Not computed | $\le 3.68\%$ ($4.28\%$) | $2.62\sigma$ / $4.31\sigma$ / $3.83\sigma$ |
| Tier 3e: HO $p=1p^4$, arbitrary $n$-valence ($b=2.00\text{–}2.10$) | Not computed | $\le 3.81\%\text{–}4.12\%$ ($4.43\%\text{–}4.79\%$) | $2.48\sigma$ / $4.17\sigma$ / $3.73\sigma$ (at $b=2.10$) |
| Tier 2a scope | Claimed "any Slater det / mean-field / HFB" ($\le 4.22\%$) | Restricted strictly to Slater det / convex mixture / $pn$-separable $J=3/2$ $^{71}\mathrm{Ga}$ ($\le 4.22\%$); exact $1p+1n$ counterexample added | $2.45\sigma$ / $4.14\sigma$ / $3.71\sigma$ |

---

## Request 3 — Present Tier 4 as conditional rather than free of nuclear-model assumptions, and recompute with absorption-weighted $(p,n)$ constraints

- **What changed in `SOLUTION.md` and `verify.py`:**
  - Removed all claims that Tier 4 has *"zero nuclear-model assumptions"* or is *"free of nuclear-model assumptions"*. Presented Tier 4 explicitly as a **conditional charge-exchange reaction-model bound** depending on (i) the IAS-normalized impulse/eikonal mapping between forward $(p,n)$ differential cross sections and an effective radial integral $|\int w_{\mathrm{eff}}(r)\,C(r)\,dr| \le 0.66$ ($2\sigma$), (ii) negligible destructive tensor-operator cancellation, and (iii) the radial hadronic absorption profile $w_{\mathrm{eff}}(r)$.
  - Recomputed Tier 4 in `verify.py` Section `[4]` using the same Section 5 absorption weights $w_{\mathrm{eff}}(r) = \exp(-\alpha_{\mathrm{abs}}\rho_A(r)/\rho_A(0))/w_{\mathrm{IAS}}$ across $10\%\text{–}70\%$ (and extreme $90\%$) interior attenuation, plus alternative 2pF-normalized weights ($w_{\mathrm{raw}}/w_{\mathrm{2pF}}$), $1\sigma$ limits ($\le 0.62$), and neutron-distribution-free Tier 4c.
  - Certified every Tier 4b bound via a scaled HiGHS LP primal–dual check (EC constraint residual $< 10^{-12}$, strictly positive primal–dual gap $5.4\times 10^{-6}\text{ to }1.4\times 10^{-5}$), explaining why absorption relaxes the bound (breaking collinearity with $1-\tilde{K}_{\mathrm{EC}}(r)$ so the extremizer reaches bare $M_{\mathrm{GT}} = 0.694\text{–}0.727$ while holding $|\int w_{\mathrm{eff}} C\,dr| = 0.66$).

| Tier 4 $(p,n)$ Absorption Model ($|\int w_{\mathrm{eff}} C\,dr|\le 0.66$) | Previous (#11515) | Revised $^{51}\mathrm{Cr}$ drop ($^{37}\mathrm{Ar}$) [alt $w_{\mathrm{2pF}}$ norm] | Tier 4c n-FREE $^{51}\mathrm{Cr}$ ($^{37}\mathrm{Ar}$) | Residual GA (Tier 4b): GS / $(p,n)$ / $(^3\mathrm{He},t)$ |
|---|---|---|---|---|
| PWIA (0% atten, $\alpha_{\mathrm{abs}}=0.000$) | $3.06\%$ ($3.57\%$), called "zero nuclear-model assumptions" | $3.06\%$ ($3.57\%$) [$3.06\%$], explicitly conditional PWIA | $3.60\%$ ($4.20\%$) | $2.82\sigma$ / $4.50\sigma$ / $3.96\sigma$ |
| Mild DWIA (10% atten, $\alpha_{\mathrm{abs}}=0.105$) | Not computed | $\mathbf{3.29\%}$ ($3.82\%$) [$3.23\%$] | $4.37\%$ ($5.08\%$) | $2.75\sigma$ / $4.43\sigma$ / $3.91\sigma$ |
| Moderate DWIA (30% atten, $\alpha_{\mathrm{abs}}=0.357$) | Not computed | $\mathbf{3.56\%}$ ($4.13\%$) [$3.49\%$] | $4.77\%$ ($5.53\%$) | $2.66\sigma$ / $4.34\sigma$ / $3.85\sigma$ |
| Realistic DWIA (70% atten, $\alpha_{\mathrm{abs}}=1.204$) | Not computed | $\mathbf{4.25\%}$ ($4.93\%$) [$4.18\%$] | $5.52\%$ ($6.40\%$) | $2.44\sigma$ / $4.13\sigma$ / $3.71\sigma$ |
| Extreme DWIA (90% atten, $\alpha_{\mathrm{abs}}=2.303$) | Not computed | $5.26\%$ ($6.10\%$) [$5.19\%$] | $6.59\%$ ($7.64\%$) | $2.11\sigma$ / $3.82\sigma$ / $3.49\sigma$ |
