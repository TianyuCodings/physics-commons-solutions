# PC-92 (PC-000092): Physical origin of the Kuiper cliff

- **Physics Commons Problem**: [PC-92 — Physical origin of the Kuiper cliff](https://openrsi.foundation/openrsi-physics/#commons/p/PC-92)
- **GitHub Issue**: [OpenRSI-Foundation/physics-commons#11849](https://github.com/OpenRSI-Foundation/physics-commons/issues/11849)
- **Claim**: `partial result`

## Summary of Results

This submission establishes four quantitative analytical, observational, and numerical constraints on the physical origin of the cold classical Kuiper cliff ($47\text{--}50\text{ AU}$), while explicitly withdrawing earlier overclaims (specifically both the broad falsification of transient external-planet truncation under flat $dN/da$ and the claim that the outward rise of $\sigma_e(a)$ requires no external planet):

1. **Algebraic Refutation of the Hard $q_p = 50\text{ AU}$ Ejection Ceiling (`Siraj+2026`, `arXiv:2612.08196`)**:
   - Any eccentricity distribution strictly bounded by $Q = a(1 + e) \le 50\text{ AU}$ ($e \le 0.07527$ at $a = 46.5\text{ AU}$) satisfies $\sigma_e \le 0.05322$ (Dirac delta; $\le 0.03763$ truncated Rayleigh; $0.03073$ uniform), contradicting observed $\sigma_e(46.5) = 0.083 \pm 0.004$ (MPC) and $0.0837 \pm 0.0071$ (deduplicated OSSOS++, $N = 318, i_{\rm free} < 4^\circ$).
   - In OSSOS++, $39.0\%$ ($16/41$) of `[45, 46)` AU and $70.6\%$ ($12/17$) of `[46, 47)` AU cross $Q > 50\text{ AU}$ ($4/4$ Col-OSSOS observed are spectroscopically ultra-red, $(g-r)_{\rm SDSS} = 0.884\text{--}1.078$). Enforcing $Q \le 50\text{ AU}$ collapses $\sigma_e(46.5)$ to $0.039$. Full 60-Myr symplectic runs confirm a transient $q_p = 50\text{ AU}$ planet exceeds $\sigma_e(46.5) = 0.0532$ only via $40\text{--}100\%$ transiently $Q > 50\text{ AU}$ survivors.

2. **Empirical 5-Bin $\sigma_e(a)$ Fit & Full Unbinned $(a, e_{\rm free})$ Audit (Zero-Planet Claim Withdrawn)**:
   - Model B ($q_{\min}$, fixed `Kavelaars+2021` Malmquist weighting, and a disjointly calibrated $i_{\rm free} \ge 6^\circ$ hot background) fits the five binned $\sigma_e(a)$ moments ($\chi^2_e = 1.46, q_{\min} = 40.17\text{ AU}, f_{\rm hot} = 7.7\%$ on MPC; $\chi^2_e = 0.20, q_{\min} = 40.23\text{ AU}, f_{\rm hot} = 7.9\%$ on OSSOS++; transfer $\chi^2_e = 1.92$).
   - Auditing Model B against all **318 individual OSSOS++ $(a, e_{\rm free})$ objects** shows why it does **not** establish a zero-planet origin: it presupposes an unmodeled flat-$(k, h)$ eccentricity reservoir ($\sigma_0 \to \infty$) with no excitation process, and its sharp cold cutoff fails the observed tail (**$48/318$** exceed $1 - 40.23/a$ vs **$14.88$** expected, Poisson $p = 7.58\times 10^{-12}$, exact Poisson–binomial $p = 5.83\times 10^{-13}$; **$26$ vs $13.19$** with a $+0.01$ margin, Poisson $p = 1.17\times 10^{-3}$, exact Poisson–binomial $p = 8.02\times 10^{-4}$; $54/318$ have osculating $q < 40.23\text{ AU}$; $19/187$ ultra-cold $i_{\rm free} < 2^\circ$ exceed the cutoff, including ultra-red `o3e21`). Model B (exact unbinned $\text{NLL} = -655.20$) fails PIT KS overall ($p = 0.031$, conservative with fitted parameters), in 4/5 bins, and outside the $44\text{ AU}$ kernel ($N = 213, p = 4.88\times 10^{-5}$ vs rising Rayleigh asymptotic $p = 0.622$, Lilliefors bootstrap $p_{\rm boot} = 0.392$). Generalized unbinned MLE tests with exact per-object normalization (pure hot dilution $\chi^2_e = 41.27$; finite-$\sigma_0$ sharp Rayleigh $\chi^2_e = 21.59$; soft-logistic $P_{\rm surv}(q)$ profile driving $\sigma_0 \to \infty$ monotonically while still failing 3/5 bins) confirm that static perihelion truncation without a stated excitation process cannot settle the origin of $\sigma_e(a)$. Model B is strictly limited to an empirical two-parameter description of the five $\sigma_e$ moments.

3. **Short-Arc-Bias-Free Outer-Belt Bounds ($50\text{--}100\text{ AU}$)**:
   - Combining multi-year-arc OSSOS (`Bannister+2018`, $N_{\rm ref} = 189$ cold classicals) with **uncut** Subaru HSC (`Fraser+2024`, Tables 1 & A1, retaining all four $\le 29\text{ d}$ short-arc $[78, 100)\text{ AU}$ detections per `Fraser+2024` Appendix C):
     - Multi-year-arc OSSOS alone caps $[55, 70)\text{ AU}$ at $f_{95\%} = 0.061$ (flat $dN/da$) / $0.045$ (flat $\Sigma$) and $[70, 100)\text{ AU}$ at $0.474$ / $0.276$.
     - At $[78, 100)\text{ AU}$, a **flat-$dN/da$** rebound gives $f_{95\%} = 0.886$ (`HSCunc+OSSc`) and $1.101$ (`ConsCold`; $1.196\text{--}1.541$ at $+1\sigma$ SFD) and is **not excluded**, whereas a **flat-$\Sigma(R)$** belt **is** excluded ($f_{95\%} = 0.459\text{--}0.571$ nominal; $0.620\text{--}0.799$ at $+1\sigma$ SFD).

4. **Complete 5D Stellar-Flyby Sweep & Full 60-Myr Symplectic Audit of `Siraj+2026`**:
   - **Stellar flybys**: Unsoftened `DOP853` audit of `Pfalzner+2026` (`2609.03575`) heats $44.5\text{ AU}$ to $\sigma_e = 0.136, \sigma_i = 2.22^\circ$ ($1.4\%$ cold at $46.5\text{ AU}$). Across a complete 5D sweep of **2,394** flybys spanning all 6 unique $\omega_\star$ values (with exact `DOP853` $\Omega_\star$ and $\omega_\star + 180^\circ$ symmetry checks) and explicit cliff-zone rings ($47.5, 49.0, 50.5\text{ AU}$), **0/2,394** flybys are viable (cold-preserving survival $\ge 75.9\%$ in $52\text{--}60\text{ AU}$, $100.0\%$ in $47.5\text{--}50.5\text{ AU}$ [$i < 10^\circ, q > 35\text{ AU}$], $\ge 59.3\%$ strictly cold [$i < 5^\circ, e < 0.15$]).
   - **Transient Pocket 1 ($q_p = 50\text{ AU}, 3\,M_\oplus, i_p = 2^\circ$, 60 Myr)**: Recovery shifts outward as $r_{\rm rec} \approx 1.3\,Q_p$, giving $[78, 100)\text{ AU}$ cold survival $100.0, 81.4, 58.1, 9.3\%$ at $a_p = 55, 57.5, 60, 65\text{ AU}$ (with $78\text{--}94\%$ erosion of a pre-existing $44\text{ AU}$ kernel). Combined with the short-arc-free survey limits, flat-$\Sigma$ rebounds at $a_p = 55\text{--}57.5\text{ AU}$ are excluded, while **flat-$dN/da$ orbits at $a_p = 55\text{--}60\text{ AU}$ are not excluded**.
   - **Transient Pocket 2 Ranks #4–#6 ($q_p = 42\text{ AU}, a_p = 65\text{ AU}, i_p = 20^\circ$)**: All three top-10 orbits fail the outward $\sigma_e(a)$ rise under the observational $i < 4^\circ$ cut ($\sigma_e(46.5) = 0.030\text{--}0.043$) and destroy $82\text{--}98\%$ of the $44\text{ AU}$ kernel.

## Candidate Mechanism Status

| Mechanism | Status | Key Quantitative Constraint |
|---|---|---|
| **Single stellar flyby** (`Pfalzner+2026`, `2609.03575` & 5D sweep) | **Excluded** across sampled 5D massless-disk space | **0/2,394** viable across all unique $\omega_\star$ and $47.5\text{--}60\text{ AU}$; cold-preserving survival $\ge 75.9\%$ ($52\text{--}60\text{ AU}$), $100\%$ ($47.5\text{--}50.5\text{ AU}$), $\ge 59.3\%$ cold. |
| **Static outer Planet X** (`Melita+2004`) | **Excluded** | $0.087\text{--}3.33\,M_\oplus$ at $56\text{--}70\text{ AU}$ over $1\text{--}4.5\text{ Gyr}$ either fails to carve $50\text{ AU}$ or strips inner resonances and leaves an outer disk beyond $\sim 80\text{ AU}$. |
| **Transient belt-crossing planet** (`Siraj+2026`, Pocket 2 Ranks #4–#6) | **Excluded** | Declining $i < 4^\circ$ $\sigma_e(42\text{--}47)$ ($\sigma_e(46.5) = 0.030\text{--}0.043$); destroys $82\text{--}98\%$ of the $44\text{ AU}$ kernel. |
| **Transient external planet** (`Siraj+2026`, Pocket 1: $q_p = 50\text{ AU}, a_p = 55\text{--}60\text{ AU}$) | Hard ejection ceiling **refuted**; **excluded under flat $\Sigma$ ($a_p = 55\text{--}57.5\text{ AU}$), NOT excluded under flat $dN/da$** | $Q \le 50\text{ AU}$ caps $\sigma_e \le 0.0532 \ll 0.083$; $r_{\rm rec} \approx 1.3\,Q_p$ ($[78, 100)$ surv $100\% \to 58.1\%$); flat-$\Sigma$ excluded ($f_{95\%} = 0.459\text{--}0.571$), flat-$dN/da$ open ($0.886\text{--}1.101$); erodes $78\text{--}94\%$ of a pre-existing $44\text{ AU}$ kernel. |
| **Primordial gas-disk clearing + SI truncation** (`Li & Chiang 2026`, `2606.14704`) | **Viable** cliff origin | Terminates $\Sigma_{\rm pl}$ at $41.9\text{--}54.7\text{ AU}$ with zero cold rebound at $70\text{--}100\text{ AU}$. Open gap: post-formation excitation of full $(a, e_{\rm free})$ and $\sigma_i \simeq 1.5^\circ$. |

## Remaining Open Questions

1. **Multi-year arc surveys beyond $78\text{ AU}$** (e.g., Rubin/LSST) to measure unbiased orbital inclinations and test whether a flat-$dN/da$ cold rebound from a transient $a_p = 55\text{--}60\text{ AU}$ planet exists.
2. **A stated physical excitation mechanism** that reproduces the full cold classical $(a, e_{\rm free}, i_{\rm free})$ distribution—both the outward rise of $\sigma_e(a)$ with Rayleigh-like tails outside the $44\text{ AU}$ kernel and the baseline $\sigma_i \simeq 1.5^\circ$—without disrupting ultra-wide binaries or the $44\text{ AU}$ kernel.

## Reproducibility & Files

- `SOLUTION.md` — Complete 7-section submission (Result, Claim, Which open part, Derivation, Verification, Sources, Comparison with known results).
- `verify.py` — Self-contained Python 3 verification suite (`stdlib` + `numpy` + `scipy` only; zero network access; zero external file I/O). Reproduces and asserts every reported number across all four pillars in `~132 s` with zero warnings:
  ```bash
  python3 -I -W error verify.py
  ```
- `CHANGES.md` — Detailed Revision Round 2 changelog addressing both reviewer requests on issue `#11849`, with exact old-vs-new numbers and ready-to-paste updated GitHub issue fields.
- `README.md` — This synchronized summary.
