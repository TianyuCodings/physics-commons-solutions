# Revision Summary for PC-005240 (Issue `#11799` — Revision Round 2)

This document details every change made to `SOLUTION.md` and `verify.py` in direct response to the two round-2 reviewer revision requests on Physics Commons issue `#11799`, while preserving all accepted round-1 revisions intact.

---

## Round-2 Reviewer Requests (Verbatim)

### Round-2 Request 1
> *"Please correct the statement (Result 1, Derivation section 1 and the comparison section) that arXiv:2410.12919 uses the vacuum speed of light and omits sqrt(eps_inf): the text below its Eq. (2) defines c as the speed of light in the material. The 18.67 nm and 373 nm lengths are your own evaluation with vacuum c0 and should not be attributed to that paper."*

### Round-2 Request 2
> *"Please state that arXiv:2410.12919 uses beta of about 1e-5 in its estimate, Methods and single-bilayer simulations (which with chi_d = -beta/3 gives about 3.3e-6), although it also quotes |chi_d| of about 1e-5 and Appendix 2 gives beta = 3e-5, and give the discrepancy for both values instead of only 10-26x (with your 202 nm, d1 = 4 A value, beta = 1e-5 gives about 3.4x)."*

---

## Point-by-Point Changes (Round 2)

### Addressing Round-2 Request 1 (In-Material Speed of Light $c$ in `arXiv:2410.12919`)
1. **Verified directly from `arXiv:2410.12919` (`PRX_v4_unmarked.tex`)**: Immediately below Eq. (2) ($\beta = (e^*)^2 n_s d_1 / (2\epsilon_0 m c^2)$), the text explicitly defines `$c$ the speed of light in the material` (and likewise refers to the speed of light in the YBCO crystal / material in Fig. 4, Sec. 5, and Appendix 6). Thus the dielectric factor $\sqrt{\epsilon_\infty}$ is already included in `arXiv:2410.12919`'s definition of $c = c_0 / \sqrt{\epsilon_\infty}$.
2. **Removed all erroneous claims and vacuum-$c_0$ lengths from `SOLUTION.md` and `verify.py`**:
   - Removed every statement claiming `arXiv:2410.12919` uses the vacuum speed of light or omits $\sqrt{\epsilon_\infty}$, and removed the vacuum-$c_0$ evaluations `18.67 nm`, `18.40 nm`, and `20 * lambda_s = 373 nm` everywhere (`Result` item 1, `Derivation` Sec. 1, `Verification`, `Comparison with known results`, and `verify.py` Module A).
3. **Replaced with accurate in-material evaluations**:
   - **Old wording (`Derivation` Sec. 1 / `Result` 1 / `Comparison`)**: Claimed `arXiv:2410.12919` combines $\beta = 3\times 10^{-5}$ with vacuum $c_0$ (omitting $\sqrt{\epsilon_\infty}$), giving $\lambda_s = 18.67\text{ nm}$ at $\omega_J/2\pi = 14.0\text{ THz}$ ($20\lambda_s \approx 373\text{ nm}$; $18.40\text{ nm}$ at $14.2\text{ THz}$).
   - **New wording (`Result` 1, `Derivation` Sec. 1, `Verification` Module A, `Comparison`, `verify.py`)**: States explicitly that the text below Eq. (2) of `arXiv:2410.12919` defines $c$ as the speed of light in the material ($c = c_0 / \sqrt{\epsilon_\infty}$), so $\sqrt{\epsilon_\infty}$ is already incorporated in $\lambda = \sqrt{\beta/(1+\beta)}\,c/\omega_J$. Evaluated with $c = c_0/\sqrt{\epsilon_\infty}$ ($\epsilon_\infty = 4.5$) and $\omega_J/2\pi = 14.0\text{ THz}$, this yields $\lambda = 5.08\text{ nm}$ ($\beta = 10^{-5}$) and $8.80\text{ nm}$ ($\beta = 3\times 10^{-5}$) ($5.01\text{ nm}$ and $8.68\text{ nm}$ at $14.2\text{ THz}$; or $3.59\text{ nm}$ and $6.22\text{ nm}$ if `arXiv:2410.12919` Sec. 5's THz refractive index $n = 3$ is used), compared against our homogeneous bilayer London screening length $\ell_J = 2.72\text{ nm}$ ($4/12\,\text{\AA}, \alpha_s = 0$), $2.44\text{ nm}$ ($3.3/11.7\,\text{\AA}, \alpha_s = 0$), or $6.07\text{ nm}$ ($4/12\,\text{\AA}, \alpha_s = 2$) for $\mathrm{YBCO}_{6.52}$.

### Addressing Round-2 Request 2 (Both $\beta = 10^{-5}$ and Appendix 2 $\beta = 3\times 10^{-5}$ Values in `arXiv:2410.12919`)
1. **Verified both parameter values directly from `arXiv:2410.12919` (`PRX_v4_unmarked.tex`)**:
   - **$\beta \sim 10^{-5}$** (which with $\chi_d = -\beta/3$ corresponds to **$|\chi_d| \approx 3.33 \times 10^{-6}$**): used in the Sec. 3 main-text estimate, Methods, Appendix 1, Sec. 6.1, and all single-bilayer SG simulations (Figs. 2–4, Methods Fig. 10, Appendix 4 Fig. A.1).
   - **$|\chi_d| \sim 10^{-5}$ and Appendix 2 $\beta = 3 \times 10^{-5}$**: quoted as $|\chi_d| \sim 10^{-5}$ in Sec. 1, Fig. 1(b), and the multi-bilayer simulations (Fig. 5, Appendix 5 Figs. A.2–A.3), and explicitly converted via $\chi_d = -\beta/3$ to $\beta = 3 \times 10^{-5}$ in Appendix 2.
2. **Reported exact $T = 0$ bilayer London discrepancies and required $\lambda_{ab}(0)$ for BOTH values across `Result`, `Which open part`, `Derivation` Sec. 1, `Verification`, `Comparison`, and `verify.py` (Module A)**:
   - **Old wording**: Reported only the Appendix 2 assignment $|\chi_d| = 10^{-5}$ ($\beta = 3\times 10^{-5}$) and a single `10–26x` (`10.2–26.2x`) discrepancy range (and in Result 2 bare-stiffness check, only `~8–9x below 10^-5`).
   - **New wording & verified numbers**:

| Dataset / Geometry | $T=0$ London $\beta(0)$ | $T=0$ London $\lvert\chi_d^{\rm cf}(0)\rvert$ | Discrepancy vs. $\beta = 10^{-5}$ ($\lvert\chi_d\rvert = 3.33\times 10^{-6}$) | Discrepancy vs. $\beta = 3\times 10^{-5}$ ($\lvert\chi_d\rvert = 10^{-5}$) |
|---|---:|---:|---:|---:|
| $\mathrm{YBCO}_{6.52}$ ($\lambda_a=202\text{ nm}$, $4.0/12.0\,\text{\AA}$) | $2.94\times 10^{-6}$ | $9.80\times 10^{-7}$ | **$3.40\times$** | **$10.20\times$** |
| $\mathrm{YBCO}_{6.52}$ ($\lambda_a=202\text{ nm}$, $3.3/11.7\,\text{\AA}$) | $2.37\times 10^{-6}$ | $6.67\times 10^{-7}$ | **$4.23\times$** ($\beta$) / **$5.00\times$** ($\lvert\chi_d\rvert$) | **$12.68\times$** ($\beta$) / **$14.99\times$** ($\lvert\chi_d\rvert$) |
| Homann $\mathrm{YBCO}_{6.45\text{–}6.50}$ ($\lambda_{ab}=323.8\text{ nm}$, $4/12\,\text{\AA}$) | $1.14\times 10^{-6}$ | $3.81\times 10^{-7}$ | **$8.74\times$** | **$26.22\times$** |
| Chain $\lambda_b=140\text{ nm}$ (hypothetical, $4/12\,\text{\AA}$) | $6.12\times 10^{-6}$ | $2.04\times 10^{-6}$ | $1.63\times$ | $4.90\times$ |
| Optimal $\mathrm{YBCO}_{6.995}$ ($\lambda_a=103\text{ nm}$, $4/12\,\text{\AA}$) | $1.13\times 10^{-5}$ | $3.77\times 10^{-6}$ | $0.88\times$ *(reached at $T=0$)* | $2.65\times$ |

   - **Overall underdoped $T = 0$ discrepancy ranges**: **$3.4\text{–}8.7\times$** for $\beta = 10^{-5}$ ($|\chi_d| = 3.33\times 10^{-6}$) and **$10.2\text{–}26.2\times$** for Appendix 2 $\beta = 3\times 10^{-5}$ ($|\chi_d| = 10^{-5}$).
   - **Required $\lambda_{ab}(0)$ ($4/12\,\text{\AA}$)**: $\le 109.54\text{ nm}$ ($J_0 \ge 312.1\text{ K}$) for $\beta = 10^{-5}$, and $\le 63.25\text{ nm}$ ($J_0 \ge 936.4\text{ K}$) for $\beta = 3\times 10^{-5}$ ($3.3/11.7\,\text{\AA}$: $\le 98.25\text{ nm}$ for $\beta = 10^{-5}$ / $90.37\text{ nm}$ for $|\chi_d| = 3.33\times 10^{-6}$, and $\le 56.72\text{ nm}$ for $\beta = 3\times 10^{-5}$ / $52.18\text{ nm}$ for $|\chi_d| = 10^{-5}$).
   - **Result 2 ($2\times J_0$ bare-stiffness sensitivity at $180\text{ K}$)**: Updated from `still ~8–9x below 10^-5` to `still ~2.7–3.1x below |chi_d| = 3.33 x 10^-6 (beta = 10^-5) and ~8.1–9.3x below |chi_d| = 10^-5 (beta = 3 x 10^-5)`.

### Verification Script Update (`verify.py`)
- Updated Module A to compute, print, and assertion-check both $\beta = 10^{-5}$ ($|\chi_d| = 3.33\times 10^{-6}$) and Appendix 2 $\beta = 3\times 10^{-5}$ ($|\chi_d| = 10^{-5}$) discrepancy ratios and required $\lambda_{ab}(0)$ values, as well as the in-material screening lengths $\lambda = 5.08\text{ nm}$ and $8.80\text{ nm}$ ($\epsilon_\infty = 4.5, 14.0\text{ THz}$).
- Verified via `python3 -W error verify.py` from an external working directory: exit code **0**, zero warnings, total runtime **~65 s**.

---

## Preserved Round-1 Revisions (Summary)
All accepted round-1 changes remain intact without modification:
- **Scope-narrowed framing & suggested title**: `[PC-5240] Solution: Model-conditional equilibrium bilayer XY/London estimates and Floquet consistency audit for underdoped YBCO above 180 K`.
- **Dubroka *et al.* (`arXiv:1009.2925`) confrontation**: Removed false doping-dome claim and unsourced $T^* < 200\text{ K}$ printout; encoded exact Fig. 2(d) phase diagram ($T^{\rm ons} = 180 \to 160 \to 120 \to 100 \to 90\text{ K}$, $T^* = 280\text{ K}$ at $\mathrm{YBCO}_{6.77}$) demonstrating the opposite doping trend and the $137.7\text{ K}$ static-TPM deficit ($91.7\text{–}174.3\,\text{cm}^{-1}$ vs. $\sim 450\,\text{cm}^{-1}$).
- **Model-conditional status, Ginibre scope, bare-stiffness scan, and heuristic non-bound**: Explicitly scoped classical bilayer XY outputs as model-conditional estimates; added $r = 1.0, 1.5, 2.0, 3.0\times$ bare-stiffness sensitivity checks; restricted Ginibre's inequality to $\langle\cos\theta_-\rangle_{\rm eq}$ inside the fixed-lattice classical XY model (not $\mathcal{K}_-^*$ or real YBCO); demoted the quantum-vortex product to a heuristic sensitivity estimate with proved high-$T^*$ upturn/divergence.
- **Exact $4\times 4$ Floquet audit (`arXiv:2505.03358` Sec. III)** and **pruned 13 opened sources**: Preserved verbatim.
