# PC-001509: Ultraviolet Protection of the QCD Axion's Peccei–Quinn Symmetry (Revision Round 2)

Self-contained solution and independent numerical verification for Physics Commons problem **PC-1509 / PC-001509** (GitHub Issue `#11665`, Revision Round 2).

## Deliverables

- [SOLUTION.md](file:///workspace/submission/PC-001509/SOLUTION.md): Full write-up (with issue-ready `## Result`, `## Which open part`, `## Comparison with known results`, and `## Sources` strictly within public-issue character limits so no section truncates mid-sentence), complete derivations, literature benchmarks, and tables.
- [verify.py](file:///workspace/submission/PC-001509/verify.py): Self-contained Python 3 verification script (`stdlib`, `numpy`, `scipy` only; no network; runtime `75.2 s`, exit code `0` under `python3 -W error`).
- [CHANGES.md](file:///workspace/submission/PC-001509/CHANGES.md): Point-by-point revision log addressing both Round-2 reviewer requests on Issue `#11665`, plus `## Updated Public Issue Metadata`.

## Quick Verification

```bash
python3 -W error /workspace/submission/PC-001509/verify.py
```

## Summary of Verified Results (Fixed-Topology Linearized Stability & Quality Bounds)

1. **General-$(F(\phi), V(\phi))$ Perturbation Theory & Marolf–Missoni (`arXiv:2505.21118`) Benchmark:** Crediting `2505.21118` (Secs. 3–4) for already resolving the even-parity throat singularity and proving positivity for pure-axion (`2203.01956`) and massless exponential dilaton (`2405.02072`) wormholes, we derive the general-$(F, V)$ 6-variable and 2-field GI quadratic action ($n=1, n\ge 3$) with a direct real-axis regular-gauge throat check ($8.80\times 10^{-7}$ at $\epsilon = 10^{-5}$), reproduce all 12 entries of `2505.21118` Table 1 at $r_{\min} = 10^{-3}$ ($\le 1.2\times 10^{-4}$) while quantifying their $0.09\%$–$0.32\%$ offset from exact continuum $r_{\min} = 0$ values (confirmed via direct Eq. (B.5) ODE shooting), and compute selected-point $n=3, 4$ even/odd spectra for massive dilatons (`2312.08971`), PQ, and 5D radion wormholes.
2. **Analytic $V=0$ Concave-$\ln F(\phi)$ $n=1$ Stability Theorem & Scope Limit:** Proves $Q_{\rm phys} > 0, U > 0$ globally (zero fixed-topology $n=1$ negative modes) for all $f_a > 0$ and $0 \le \xi < M_P^2/f_a^2$ in canonical, Metric, and Palatini PQ models and $0 < b < \beta_c$ massless dilatons, supplemented by strictly positive selected-point checks ($\lambda \in \{0, 1\}$, $n=3, 4$). These fixed-topology linear results do not prove stability across untested parameters and do **not** refute `arXiv:2410.12741` Sec. I.2 (stability under small topology perturbations).
3. **Refined Non-Minimal PQ Quality Bounds (`arXiv:2108.13245`, `arXiv:2210.11330`):** Reproducing the exact-vacuum ($\Omega^2 = 1 + \frac{\xi}{M_P^2}(f^2 - f_a^2)$) $S=190$ bounds ($\xi \gtrsim 2\times 10^3$ Metric, $\xi \gtrsim 10^4$ Palatini), we refine them to $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}} < 10^{-10}$ across $f_a \in [10^9, 10^{16}]\,\text{GeV}$ and $M_{\rm UV} \in \{M_P, L_0^{-1}, \Lambda_{\rm eff}\}$.
4. **Two-Branch 5D Critical-Radion Wormholes ($\beta_c = 2\sqrt{2/3}$, `arXiv:2607.08814`, `arXiv:2611.12765`):** For $V = \frac{1}{2}m_r^2\varphi^2$, regular wormholes exist iff $m_r^2 N \ge 3.04512448$ ($\varphi_{0,\rm crit} = 2.075613\,M_P$). Parameterizing all single-throat solutions by $z = V_0 a_0^2 = 2 - \mathcal{H}'(0) \in (0, 2]$ establishes branch-resolved bounds:
   - **Lower (stable, lower-action) branch** ($m_r^2 N \ge 3.045124$, $0 < z \le 0.814936$): $a_0 m_r \ge 0.6151$ (exact fold minimum; $0.8756$ at $m_r^2 N = 3.6$).
   - **Upper (unstable, higher-action) branch** ($3.045124 < m_r^2 N \le 5.005415$, $0.814936 < z \le 2$): $a_0 m_r \ge 0.5372$ (global minimum $0.53724$ at $m_r^2 N = 3.5336, \varphi_0 = 2.6468\,M_P$; $0.5376$ at $m_r^2 N = 3.6$).
   - **Combined single-throat bounds & EFT validity:** Both branches satisfy $a_0 m_r \ge 0.5372$ ($a_0 \gg L > L_{\rm phys}(0)$ for $m_r L \ll 0.54$, with larger upper-branch $\varphi_0 \le 2.882\,M_P$ shrinking $L_{\rm phys}(0)/L$ to $0.095$) and $S_{\rm half} \ge 0.80379\,S_{\rm GS} \ge 131.45\,(M_P/m_r)^2$ ($\ge 203.40$ for $m_r \le 0.8039\,M_P$).
