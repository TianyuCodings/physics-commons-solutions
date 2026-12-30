# PC-1501: Massive Extension of the General NNLO Nested Soft-Collinear Subtraction Framework

**Problem**: [PC-1501 — Automated infrared subtraction for NNLO 2→3 hadron-collider reactions](https://openrsi.foundation/openrsi-physics/#commons/p/PC-1501)  
**GitHub Issue**: [OpenRSI-Foundation/physics-commons#11664](https://github.com/OpenRSI-Foundation/physics-commons/issues/11664) (Revision Round 2)  
**Claim**: **partial result**

---

## Overview

This submission constructs the **analytic and operator-level massive extension** of the general NNLO Nested Soft-Collinear (NSC) infrared subtraction framework (`arXiv:2509.08594`) to arbitrary hadron-collider processes $a+b \to X + N_0\,h + N_m\,H$ containing both massless ($\mathcal{H}_0$) and massive ($\mathcal{H}_m$) colored partons (encompassing $pp\to t\bar{t}j, t\bar{t}H, t\bar{t}V, Vb\bar{b}, tZj, t\bar{t}b\bar{b}$).

All claims, proofs, numerical checks, and scope boundaries in this README are fully synchronized with [SOLUTION.md](file:///workspace/submission/PC-001501/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-001501/verify.py).

---

## Key Results & Scope Boundaries

1. **NLO/quartic finiteness & small-mass ($m_I \to 0$) behavior (Proposition 1, Sec. 3)**:
   - In the Becher–Neubert (BN) minimal-pole $\mathbf{Z}$ scheme, $\mathbf{I}_T^{\mathrm{massive,BN}} = \mathbf{I}_V^{(1),\mathrm{massive,BN}} + \mathbf{I}_S^{\mathrm{massive}} + \mathbf{I}_C^{\mathrm{massless}}$ and the NNLO quartic operator $\frac{1}{2}(\mathbf{I}_T^{\mathrm{massive,BN}})^2$ are **analytically proved** IR-finite for arbitrary $(N_0, N_m)$.
   - As $m_I \to 0$, $\mathbf{I}_T^{(0),\mathrm{massive,BN}}$ does **not** recover the massless finite remainder smoothly: dead-cone exclusion of massive collinear sectors induces a strictly color-diagonal quasi-collinear logarithmic shift $\mathbf{\Delta}_{\mathrm{mass}}^{(1)}$ (Eq. (3.4)). Only its off-diagonal entries and the 3-parton tripole $\mathbf{I}_{\mathrm{tri}}^{\mathrm{fin,massive}}$ converge smoothly to `arXiv:2310.17598`.
2. **General-angle 1-loop soft-current integration & energy-ordering mismatch through $\mathcal{O}(\epsilon^0)$ (Secs. 4–5)**:
   - Extending the equal-mass back-to-back $H\to b\bar{b}$ analytic integration of Behring & Bizoń (`arXiv:1911.11524`, Sec. D.3, Eq. (D.41)) to arbitrary unequal velocities and lab angles, we integrate the massive 1-loop soft-gluon current (`arXiv:1107.4384`, `arXiv:1804.02069`) for general $(m,m)$ and $(m,0)$ dipoles (including $R_{Ij}^{(2)}(0) = -\frac{39}{16}\zeta_4$ in Eq. (4.5)) and all four 3-parton tripole topologies ($000, 00m, 0mm, mmm$).
   - We derive the exact $d$-dimensional energy-ordering mismatch operator $\mathbf{I}_{\mathrm{EO}}^{\mathrm{massive}}(\epsilon)$ through $\mathcal{O}(\epsilon^0)$ with $\delta_g(\epsilon), \delta_q(\epsilon)$ through $\mathcal{O}(\epsilon^2)$.
3. **NNLO IR pole cancellation ($1/\epsilon^4 \dots 1/\epsilon$) — analytic proofs vs. numerical checks (Propositions 2–3, Secs. 6.1–6.2)**:
   - **Analytically proved**: (i) leading $(m,m)$ poles ($T_R n_l$ $1/\epsilon^2$, $C_A$ $1/\epsilon^3$); (ii) complete $(m,0)$ $T_R n_l$ cancellation ($1/\epsilon^3, 1/\epsilon^2, 1/\epsilon$) to $U_j^{T_R n_l}$ (Eq. (6.2)); (iii) $(m,0)$ $C_A$ ($1/\epsilon^4, 1/\epsilon^3$) and the Color-Conservation Dipole Collapse Lemma (Eq. (6.3)); (iv) all $1/\epsilon^3$ and $1/\epsilon^2$ 3-parton tripole cancellations on arbitrary $SU(N_c)$ color-singlet states.
   - **Numerically verified at tested kinematic points**: remaining quadrature-evaluated dipole ($1/\epsilon^2, 1/\epsilon$) and tripole ($1/\epsilon$, including both non-planar massive anomalous dimensions $F_1^{(2)}, f_2^{(2)}$ of `arXiv:0908.3676`) cancellations across $SU(3)$ color spaces up to $10\times 10$ ($\le 1.08\times 10^{-9}$).
4. **Becher–Neubert $\mathcal{O}(\epsilon^0)$ elastic master formula (Eq. (6.10), Secs. 6.3–6.5)**:
   - Exact Catani$\to$BN scheme conversion ($\mathbf{\Delta}_1, \mathbf{\Delta}_2$) and closed-form $D_j^{\mathrm{fin,BN}}$ (Eqs. (6.7)–(6.8)), verified independently to $1.03\text{--}4.15\times 10^{-15}$ on 5-parton $4\times 4$ and $10\times 10$ color spaces against `arXiv:2509.08594`; exact massless identity $D_I^{\mathrm{fin,massive}} \equiv 0$ on massive legs.
   - Explicit definitions and converged 2D quadrature evaluations of massive partition-dependent operators $W_{ac}^{\mathrm{fin},i,\mathrm{massive}}, W_{bd}^{\mathrm{fin},i,\mathrm{massive}}, W_r^{i,\mathrm{massive}}$ (Eqs. (6.9a)–(6.9c); outer index $i\in\mathcal{H}_0$, inner soft sum over all $k,l\in\mathcal{H}_0\cup\mathcal{H}_m$ including diagonal massive self-eikonals), demonstrating that massive legs are mandatory for collinear finiteness and fixing a printed typo in `arXiv:2310.17598` Eq. (D.14).
   - **Scope**: Eq. (6.10) is **not** a closed-form analytic formula for general massive kinematics; practical $\mathcal{O}(\epsilon^0)$ evaluation combines closed-form analytic pieces with 2D angular quadrature and external published double-soft finite remainder inputs (`arXiv:2004.01663`, `arXiv:2504.20977`, `arXiv:2510.04778`).
5. **Literature errata resolved (Sec. 7)**:
   - Three printed errata in `arXiv:2510.04778` Eqs. (4.62), (4.64), and (4.65), plus one printed typo in `arXiv:2310.17598` Eq. (D.14).
6. **Why this is a partial result**:
   - It does not deliver a production Monte Carlo event generator integrating fully-resolved $(N_p+2)$-parton sectors with external 5-point 1-loop/2-loop massive amplitudes;
   - Several massive angular remainders and $W_{ac}, W_{bd}, W_r$ are evaluated via deterministic 2D quadrature rather than closed-form polylogarithms;
   - **Assembled massive $\mathcal{O}(\epsilon^0)$ dipole remainders $P_{\{I,J\}}^{(0)}$ and $P_{\{I,j\}}^{(0)}$ are evaluated only, NOT independently verified** (their poles and $\partial P^{(0)}/\partial L_{\max}$ evolution are tested, whereas their $L_{\max}$-independent finite constants are imported from `arXiv:2004.01663`, `arXiv:2504.20977`, `arXiv:2510.04778` and await cross-check against an independent full-process massive NNLO calculation).

---

## Verification

Run the standalone verification script (Python 3 standard library + `numpy` + `scipy` only, zero network calls):

```bash
python3 -W error verify.py
```

- **Result**: All **10 modules** pass with **exit code 0** and **zero warnings** in **`70.95 s`**.
- **Independent $\mathcal{O}(\epsilon^0)$ verification vs. evaluation-only boundary**:
  - **Independently verified at $\mathcal{O}(\epsilon^0)$** (8/8 mutations of `+1e-3` to `+0.1` fail immediately in mutation testing): massless 5-parton BN elastic remainder vs `arXiv:2509.08594` (Module 9), back-to-back $(m,m)$ 1-loop soft remainder vs `arXiv:1911.11524` Eq. (D.41) (Module 1d), $\beta_I\to 0$ $(m,0)$ 1-loop soft remainder Eq. (4.5) vs 1D `quad` (Module 4b), $\delta_g,\delta_q$ through $\mathcal{O}(\epsilon^2)$ vs 2D `quad` (Module 1e), independent `arXiv:2004.01663` analytic GPL evaluator vs `arXiv:2510.04778` poles and threshold $\mathcal{O}(\epsilon^0)$ (Module 1f), and massive $W_{ac}, W_{bd}, W_r$ exact $N_c/N_k$ integrals, collinear finiteness, and quadrature convergence (Module 10).
  - **Evaluated only at $\mathcal{O}(\epsilon^0)$ (NOT independently verified)**: assembled massive dipole remainders $P_{\{I,J\}}^{(0)}$ (Module 3c) and $P_{\{I,j\}}^{(0)}$ (Module 4c), where only $1/\epsilon^k$ poles and $\partial P^{(0)}/\partial L_{\max}$ evolution are asserted.
  - **Poles & local limits verified**: NLO/quartic finiteness (Module 2), $(m,m)$ & $(m,0)$ dipole pole cancellations and errata (Modules 3a–3b, 4a, 5), 6-process tripole pole cancellations up to $10\times 10$ (Module 6), small-mass diagonal mass-log scaling vs smooth tripole limit (Module 7), and Ward-certified full-color massive tree amplitudes up to 36-diagram $q\bar{q}\to t\bar{t}gg$ with local RR subtraction checks (Module 8).

---

## Files in This Submission

| File | Description |
|---|---|
| [SOLUTION.md](file:///workspace/submission/PC-001501/SOLUTION.md) | Complete technical writeup: conventions, derivations, Propositions 1–3, exact Catani$\to$BN conversion, massive $W_{ac}, W_{bd}, W_r$, Eq. (6.10), errata, verification summary, and bibliography. |
| [verify.py](file:///workspace/submission/PC-001501/verify.py) | Standalone 10-module numerical verification suite (`70.95 s`, exit 0 under `python3 -W error`). |
| [CHANGES.md](file:///workspace/submission/PC-001501/CHANGES.md) | Point-by-point summary of Revision Round 2 (and Round 1) changes addressing all reviewer requests on Issue `#11664`, mutation-sensitivity audit results, and updated public issue metadata. |
| [README.md](file:///workspace/submission/PC-001501/README.md) | This file — submission overview and verification guide synchronized with `SOLUTION.md`. |
