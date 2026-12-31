# PC-4255 (PC-004255) — Symmetry Obstructions, Kramers-Kronig & Elastic-Calibrated Saturation Bounds, and Experimental Constraints on Slow-Antiferromagnetic Mechanisms for the Cuprate Negative Thermal Hall Effect

> **Revision Notice (Round 2, Issue #11925):** This `README.md` explicitly supersedes all earlier `README.md` versions (including commits `11956da37a9a6b0f9cfa0b70982e48b7430ee38e` and `0802bfb37de648c8c19d779ba3dfbdf9a73aa7bd`, which retained stale Round-0 `negative result` text). The authoritative full write-up is [`SOLUTION.md`](SOLUTION.md), verified by [`verify.py`](verify.py), with all round-2 revisions documented in [`CHANGES.md`](CHANGES.md).

## Claim

partial result

## Executive Summary

We evaluate whether slow antiferromagnetic (AF) correlations detected by high-field NMR and ultrasound below $p^*$ in La-based cuprates (`arXiv:1909.10258`, `arXiv:2011.00562`, `arXiv:2207.04405`, `arXiv:2412.03720`, `arXiv:2411.01907`) can generate the negative phonon thermal Hall conductivity of the hole-doped pseudogap metal (`arXiv:1901.03104`, `arXiv:2003.00111`, `arXiv:2310.07696`, `arXiv:2310.15892`), testing **both Model A and Model B** of Guo, Joshi, and Sachdev (`arXiv:2201.11681`) alongside intrinsic phonon Hall viscosity (`arXiv:2103.04223`), collective-fluctuation skew scattering (`arXiv:2206.06183`), and Born-Oppenheimer scalar spin chirality (`arXiv:2408.01671`, `arXiv:2606.01876`).

1. **Electronic Hall Subtraction:** Using the inelastic Hall Lorenz ratio $\mathcal{L}_H(T)/L_0 \in [0.818, 1.000]$ calibrated on overdoped Nd-LSCO ($p=0.24$, where $\kappa_{zy} = 0$), the phonon thermal Hall signal in metallic pseudogap Nd-LSCO ($p=0.20$) is strictly negative ($|\Theta_{xy}^{\rm ph}| \in [1.17, 3.12]\times 10^{-3}$ at $10\text{--}20\text{ K}, 15\text{ T}$), matching pure-phonon $|\Theta_{zy}| = 4.83\times 10^{-3}$ in Nd-LSCO $p=0.21$ and the clustered $|\Theta_H| \in [1.88, 5.88]\times 10^{-3}$ ($3.14\times$ spread vs. $26.6\times$ for $|\varrho_H| = |\kappa_H|/\kappa_L^2$) across 7 cuprate datasets.
2. **Exact Symmetry Obstructions (Theorem 1):**
   - *Lattice-mirror $\mathcal{U}_{M_y}^{\rm lat}$ no-go theorem (Theorem 1a):* Pure Heisenberg + Zeeman Model B without SOC or orbital flux yields $\overline{\langle\kappa_{xy}\rangle} = \overline{\langle\kappa_{zy}\rangle} \equiv 0$ to all orders in any statistically $M_y$-symmetric ensemble, refuting the SOC-free spin-glass mechanism of `arXiv:2201.11681` Sec. 2.B / SI Sec. 9A, 9C.
   - *Model A structure:* Built-in SOC evades Theorem 1a ($M_y$-invariant Rashba coupling) and its Hall invariant $K_A = \hat{\mathbf{e}}_3\cdot(\mathbf{K}_x^{\rm lab}\times \mathbf{K}_y^{\rm lab})$ is strictly **$\mathcal{I}$-even** (opposite-polarity local defects add constructively in centrosymmetric $I4/mmm$ cuprates), though pure $z$-Rashba gives $K_A^{(zy)} \equiv 0$ and 3D-random-exchange Rashba gives $f_{\rm chiral}^{(A),\rm Rashba} = \frac{1}{2}\Delta_B/\Delta_0 + \mathcal{O}(r^3) = 0.10035$ ($\Delta_0 = 100\text{ K}, 15\text{ T}$).
   - *Planar $C_{2x}$ obstruction (Theorem 1b):* In tetragonal $D_{4h}$ with $\mathbf{B}\parallel\mathbf{J}\parallel\hat{\mathbf{x}}$ (`arXiv:2310.07696`), $\overline{\langle\kappa_{xy}\rangle} \equiv 0$ identically for **both** Model B (even with pseudodipolar SOC) and Model A (for arbitrary $C_{2x}$-symmetric ensembles), requiring net $M_z/C_{2x}$-breaking domain imbalance.
3. **Exact $6\times 6$ Kubo Audit, Perturbative Lifetime Independence, and Kramers-Kronig Bounds (Theorem 2):**
   - Direct $6\times 6$ Kubo quadrature reproduces `arXiv:2201.11681` Model B Eqs. (S135)–(S137) ($3.51\times 10^{-12}$ rel. err.) and Model A Eq. (15) / SI Remark 4 ($6.54\times 10^{-12}$ / $4.30\times 10^{-12}$), uncovers a $205.1\times$ prefactor/Debye discrepancy in Eq. (S170), and confirms that in the perturbative weak-defect regime ($\Gamma_{\rm def} \ll \Gamma_{\rm bg}$) both $\kappa_{xy}^{\rm sj}$ and $\kappa_{xx}$ scale as $1/\Gamma_{\rm ph}$, so **$\Theta_H^{\rm sj}$ is strictly independent of $\tau_{\rm ph}$ and $\kappa_L$**.
   - Exact spectral-weight identity $W_a(\hat{\mathbf{k}}) = \pi \Delta^2 |(\Delta v/v)_{a,\rm def}(\hat{\mathbf{k}})|$ and integer generalized singular values ($\lambda_L = 30, \lambda_T = 50$ for Model B; $\lambda_A = 3$ for Model A) give parameter-free bounds $|\Theta_H^{\rm sj,(B)}| \le (26.91\text{--}27.53)\,f_{\rm chiral}^{(B)}\langle|\Delta v/v|\rangle$ and $|\Theta_H^{\rm sj,(A)}| \le (9.39\text{--}15.49)\,f_{\rm chiral}^{(A)}\langle|\Delta v/v|\rangle$ ($f_{\rm chiral} \in [0, 1/2]$).
4. **Elastic-Data-Calibrated Quantum Saturation Ceiling & Parametric Feasibility (Theorem 3):**
   - Self-consistent resonant damping ($\Gamma_{\rm tot} = \Gamma_{\rm bg} + \Gamma_{\rm def} \ge \Gamma_{\rm def}$) gives an exact $\kappa_L$-independent ceiling $|\kappa_{xy}^{\rm sj}|_{\max} \propto k_B^3 T^2/(\hbar^2 c)$ at $f_{\rm chiral} = 1/2$. While the perturbative Hall angle is $\kappa_L$-independent, the **saturation upper bound** $|\Theta_H^{\rm sj}|_{\max} = |\kappa_{xy}^{\rm sj}|_{\max}/\kappa_L \propto 1/\kappa_L$ imposes an unconditional **high-$\kappa_L$ saturation obstruction** whenever the *measured* $|\kappa_H|$ exceeds $|\kappa_{xy}^{\rm sj}|_{\max}$.
   - **Clean high-$\kappa_L$ cuprates ($\text{Nd}_2\text{CuO}_4$, NCCO):** Even using the directly measured soft $[100]$ sound speeds of $\text{Nd}_2\text{CuO}_4$ ($v_L = 6.05\text{ km/s}$, $v_T = 2.46\text{ km/s}$; Fil et al. 1995 / Li et al. `cond-mat/0501220`), both Model B and Model A fall unconditionally short in $\text{Nd}_2\text{CuO}_4$ ($212.5$ vs. $70.5$ [B] and $23.9\text{--}40.9\text{ mW/K m}$ [A], **$3.0\text{--}8.9\times$ short**) and NCCO $x=0.04$ ($1400$ vs. $58.3$ [B] and $19.8\text{--}33.8\text{ mW/K m}$ [A], **$24.0\text{--}70.8\times$ short**).
   - **La214 elastic calibration (LSCO $p=0.06$ & Nd-LSCO $p=0.21$):** 3D Christoffel averaging of measured La214 elastic tensors (Sarrao et al. 1994 via Paglione et al. `cond-mat/0202059` Table II; Fujita, Nohara, Suzuki et al. 1992 across $C_{66} \in [12, 59]\text{ GPa}$) yields $c_L^{\rm harm} = 5.69\text{--}5.93\text{ km/s}$ and $c_T^{\rm harm} = 2.83\text{--}3.23\text{ km/s}$ ($c_{T_1}^{\rm harm} = 2.45\text{--}3.08\text{ km/s}$). Consequently:
     - **LSCO $p=0.06$ ($15\text{ K}$, $30.0\text{ mW/K m}$)** sits at the saturation boundary for Model B ($26.7\text{--}29.7\text{ mW/K m}$, up to $33.2\text{ mW/K m}$ on the slow shear branch; crossing $30.0$ once $c_T < 2.97\text{ km/s}$ at $c_L=1.6 c_T$) and is **not unconditionally excluded** for Model B (while Model A sits $1.75\text{--}3.2\times$ below $30.0\text{ mW/K m}$).
     - **Dirty Nd-LSCO $p=0.21$ ($20\text{ K}$, $14.0\text{ mW/K m}$, $|\Theta_{zy}| = 4.83\times 10^{-3}$)** remains **parametrically open** for Model B ($47.4\text{--}52.8\text{ mW/K m}$ ceiling; broad bands $\gamma/\Delta \ge 0.60$ reach $|\Theta_{zy}| = 7.80\times 10^{-3}$ with pure-Zeeman $\Delta\kappa/\kappa = +0.45\%$ at $f=0.5, |\Delta v/v| = 10^{-3}$, requiring $f_{\rm chiral}^{(B)} \gtrsim 0.14\text{--}0.31$) and for split-$T$ Model A ($27.3\text{--}30.5\text{ mW/K m}$, requiring $f_{\rm chiral}^{(A)} \ge 0.23\text{--}0.26$, $2.3\text{--}2.6\times$ above 3D-random-exchange Rashba $0.10035$).
5. **Ultrasound-Calibrated Bounds & Material-Separated Empirical Constraints:**
   - Intrinsic slow-AF PHV ($\le 2.46\times 10^{-9}$) and BO-SSC ($\le 4.88\times 10^{-8}$ at bulk $\theta_c$; $\le 1.45\times 10^{-5}$ at $\theta_c \to 1$) are unconditionally excluded.
   - Collective slow-AF skew scattering in Eu-LSCO $p=0.21$ ($\mathbf{B}\parallel a$) is not unconditionally excluded at 100% chiral asymmetry ($(2.67\text{--}29.7)\times 10^{-3}$; $21.6\times 10^{-3}$ at Sarrao $c_{\rm harm}$) without an unmeasured high-field $c_{44}$ ultrasound bound, though bulk $D_{\rm bulk}/J = 0.02$ suppresses it $8\text{--}90\times$ below experiment and $|\varrho_H|$ scaling disfavors it.
   - Separating LSCO ($p > 0.135$, field-induced above $B_{\rm slow} = 7\text{--}40\text{ T}$, absent for $\mathbf{B}\parallel ab$) from Eu-LSCO $p=0.21$ (zero-field spin stripes freezing for both orientations with a $10\times$ anisotropy in $1/T_1$) identifies high-field $c_{44}$ ultrasound at $p=0.21$ as an unmeasured decisive experimental test.

## Files in This Directory

- [`SOLUTION.md`](SOLUTION.md) — Complete technical write-up, derivations, tables, verbatim verification output, and 24 audited sources.
- [`verify.py`](verify.py) — Self-contained numerical verification script (Python 3 stdlib + `numpy` + `scipy`, no network I/O).
- [`CHANGES.md`](CHANGES.md) — Point-by-point response to Issue #11925 Revision Round 2 requests, exact old-vs-new numbers, and updated GitHub issue fields.
- [`README.md`](README.md) — This updated summary.

## Verification

Run from any directory (tested from `/tmp` with warnings promoted to errors):

```bash
(cd /tmp && python3 -W error /workspace/submission/PC-004255/verify.py)
```

Exits with code `0` in `~1.3 s` with zero warnings and zero network access.
