# PC-989 (PC-000989): Recovery of four-dimensional Einstein gravity from loop quantum gravity

**Claim:** `partial result` (Issue `#11625`, Revision Round 2)

> **Authoritative write-up:** The complete derivations, proofs, numerical tables, verified literature citations, and comparisons with published work are in **[`submission/SOLUTION.md`](submission/SOLUTION.md)**. All numerical tables and analytical checks are reproduced standalone by **[`submission/verify.py`](submission/verify.py)**. The itemized response to reviewers (Revision Rounds 1 and 2) is in **[`submission/CHANGES.md`](submission/CHANGES.md)**.

---

## Repository Contents

| Path | Description |
|---|---|
| [`submission/SOLUTION.md`](submission/SOLUTION.md) | Complete Round-2 write-up (exact 7-section Physics Commons format). |
| [`submission/verify.py`](submission/verify.py) | Standalone Python 3 verification script (stdlib, `numpy`, `scipy` only; no network; exits 0 with zero warnings in ~1 min). |
| [`submission/CHANGES.md`](submission/CHANGES.md) | Item-by-item revision log for Issue `#11625` (including complete non-truncated drop-in blocks for the GitHub issue fields). |
| `verify_output.txt` | Captured stdout from `python3 -I -W error submission/verify.py`. |

---

## Summary of Results (Synchronized with `submission/SOLUTION.md`)

1. **4D Infinite-Lattice Lorentzian EPRL Bloch Engine, Exact Bloch Positivity, and $k\to 0$ Spectral Audit (`2611.25033`, `2611.25031`):**
   - Implemented Han's pure-integral Lorentzian $\mathrm{SL}(2,\mathbb{C})\times\mathbb{CP}^1$ EPRL quadratic effective action (`arXiv:2611.25033`, Sec. II & Sec. IX.1) on infinite periodic 4D triangulations across **three distinct topologies**: 24-simplex sheared Kuhn lattices (`E1`, `E2`, and shape/refinement family; $1200\to 876$ physical variables per cell), the 48-simplex Dittrich–Kogios centrally subdivided hypercube (`DK48` on `E1`; $2400\to 1752$ physical variables), and a 48-simplex exact $S_3$ ($=C_{3v}$)-symmetric $D_4$ starred 16-cell honeycomb (`D4_S3`; $2400\to 1752$ physical variables).
   - **Analytic Bloch positivity & $k\to 0$ behavior (Proposition 1):** Real-space $V_{I,h}=\partial\log E_h/\partial X_I$ is purely imaginary ($\max|\operatorname{Re}V|=6.86\times 10^{-14}$), proving $\operatorname{Re}_H\hat{\mathfrak{h}}_{\rm phys}(k)\preceq 0$, $A(k):=\operatorname{Re}_H(\hat{\Pi}(k)-\hat{w}(k))\succeq 0$, and $\operatorname{Re}_H\hat{K}(k)\succeq 0$ for all $k\in[-\pi,\pi]^4$ where $\hat{K}(k)$ exists, together with the exact identity $(\operatorname{Re}_H\hat{K}(k))^{-1}=A(k)+B(k)A(k)^{-1}B(k)$ ($B(k):=-\operatorname{Im}_H\hat{w}(k)$) whenever $A(k)\succ 0$. By real-analyticity and invertibility at $\Gamma=(0,0,0,0)$ ($\lambda_{\min}(\operatorname{Re}_H\hat{K}(0))=3.48493\times 10^{-2}$ on `E2` at $\gamma=0.2375$), invertibility holds on an open neighborhood of $k=0$ and $\lim_{k\to 0}\lambda_{\min}(\operatorname{Re}_H\hat{K}(k))=3.48493\times 10^{-2}>0$.
   - **Sampled / locally-minimized Brillouin-zone audit on `E2` ($\gamma=0.2375$):** Moving-frame rotation of $\ker\hat{\Pi}(k)=\operatorname{Ran}(\hat{e}(k))$ lifts the 4 softest modes of $A(k)$ quadratically while $\|B(k)v_0(k)\|$ grows linearly, creating a sharp small-$|k|$ spectral trough around $|k|\sim 0.02\text{--}0.06$ (reproducing $99.7\%$ of the dip at $k=(0.05,0,0,0)$ from those 4 modes alone). Across 39 verified BZ sample/optimization points on `E2` at $\gamma=0.2375$ (including $\Gamma$, $0.02(1,1,1,1)\mapsto\lambda_{\min}(\operatorname{Re}_H\hat{K})=1.86273\times 10^{-4}$, $(0.05,0,0,0)\mapsto 1.39211\times 10^{-4}$, $(0.276,-1.431,-2.752,-2.165)\mapsto\sigma_{\min}(\gamma\hat{\mathfrak{h}}_{\rm phys})=1.05318\times 10^{-3}$, 16 $\{0,\pi\}^4$ corners, 8 small-$|k|$ shell points, 8 interior points, and multi-start Nelder–Mead minima), the smallest observed values are:
     - $\sigma_{\min}(\gamma\hat{\mathfrak{h}}_{\rm phys}) = 1.05302\times 10^{-3}$ at $k\approx(0.18612,-1.31950,-2.81901,-2.01890)$,
     - $\sigma_{\min}(\hat{G}) = 1.27545\times 10^{-5}$ at $k\approx(6.49\times 10^{-4},2.107\times 10^{-3},3.3\times 10^{-5},-3.523\times 10^{-3})$,
     - $\lambda_{\min}(\operatorname{Re}_H\hat{K}) = 6.86010\times 10^{-5}$ at $k\approx\pm(0.05731,0.01214,0.00560,0.01090)$,
     - $\lambda_{\min}(A) = 1.8408\times 10^{-7}$ (at $\Gamma$), with $\max\|K-(\Pi-w)^{-1}\|/\|K\|\le 2.43\times 10^{-12}$.
     - These are explicitly reported as **finite-sample and locally-minimized values**, not a continuum proof of zone-wide invertibility across all of $[-\pi,\pi]^4$.
   - Exact finite-$k$ linearized diffeomorphism invariance ($\max|\varepsilon^\dagger K\varepsilon|\le 2.44\times 10^{-22}$) and exact $O(p^2)$ 4D Fierz–Pauli Einstein–Hilbert recovery ($<10^{-10}$) are verified across all three topologies.

2. **Exact $O(p^4)$ Locality & Finite All-$\gamma$ Lattice Extension of Han's Transverse-Plane Invariance (Theorem 1):**
   - **Credit to Han (`arXiv:2611.25033`, Secs. V, IX.1–IX.2, and Appendix D):** Han already established exact basis independence $\hat{e}\mapsto\hat{e}O$ ($O\in\mathrm{GL}(N_h-N_\ell)$) within a fixed transverse plane, manifest plane independence of the full path integral $\mathscr{A}_\psi$, and proved in **Appendix D** that an infinitesimal transverse-plane tilt acts as a (generally complex) length field redefinition $\tilde{\mathcal{I}}_{\rm eff}(\tilde{\ell})\simeq\mathcal{I}_{\rm eff}(\tilde{\ell}+\Delta\tilde{\ell})$, already pointing to on-shell independence.
   - **What Theorem 1 adds:** Extends Han's Appendix D to **arbitrary finite ($O(1)$) plane tilts** $\hat{e}\mapsto\hat{e}'=\hat{e}O+TM$ at **every $\gamma>0$** on multi-vertex periodic triangulations via the exact all-$\gamma$ flat-subspace identity $w(0)T P_{\rm flat}=0$, and isolates the explicit lattice mechanism: integrating out all $N_{\rm opt}$ massive optical edge modes implements the field redefinition via a unimodular shift $u'=u+M_o t$, eliminating the $3.0\%\text{--}90.6\%$ unrelaxed finite-tilt variation of $\mathbf{W}_{\rm noopt}(\gamma)$ and leaving the $10\times 10$ complex vacuum Weyl operator $\mathbf{W}(\gamma)=\frac{\gamma^2}{8V_{\rm cell}}\mathbf{L}_{\rm Weyl}^\top K_{\rm opt}(0;\gamma)\mathbf{L}_{\rm Weyl}$ invariant (verified at $\gamma=0.2375$ to $4.29\times 10^{-10}$ on `D4_S3`, $6.85\times 10^{-8}$ on `E1`, $4.51\times 10^{-8}$ on `E2`, and $5.94\times 10^{-6}$ on `DK48`).

3. **Separation of Intrinsic Model-Level Boost Obstruction from Lattice-Dependent Anisotropy & Birefringence:**
   - **Intrinsic EPRL model properties:** By Han's positivity $\operatorname{Re}(\varepsilon^\top K\varepsilon)\ge 0$ (`2611.25033`, Sec. IX.1) and $\mathrm{SO}^+(1,3)$ representation theory (**Proposition 2**: the 2D space of $\mathrm{SO}^+(1,3)$-invariant symmetric Weyl forms is spanned by $I_{C^2}=8(E^2-B^2)$ and $I_{\rm CP}=16\,E\cdot B$, both of exact signature $(5,5)$), **no nonzero positive semi-definite real form $\operatorname{Re}\mathbf{W}(\gamma)\succeq 0$ can be $\mathrm{SO}^+(1,3)$-invariant on any triangulation**. On all tested geometries and all three topologies, exact null plane gravitational waves ($I_{C^2}=I_{\rm CP}=0$) suffer strictly positive exponential damping—even along the exact birefringence-free $(1,1,1)$ axis of `D4_S3` ($\operatorname{Re} w_+=\operatorname{Re} w_\times=4.6110>0$)—and $\mathbf{W}(\gamma)$ exhibits the same three $\gamma$-regimes across $\gamma\in[10^{-6},20]$ (linear small-$\gamma$, intermediate damping peak, and finite $O(\gamma^0)$ large-$\gamma$ saturation).
   - **Lattice-shape / topology-dependent artifacts:** Spatial $\mathrm{SO}(3)$ anisotropy, the sign and magnitude of the $O(a^2k^2)$ dispersion shift, and directional birefringence are controlled by lattice shape and symmetry. We prove a **Kuhn $O(3)$ Spatial-Symmetry Classification (Proposition 3)** showing the spatial point group in $O(3)$ of any spacelike-tetrahedron periodic 4D Kuhn lattice has order at most $2$ ($\{I\}$ or a single hyperdiagonal-reversing $C_2\in\mathrm{SO}(3)$, ruling out all reflections and every symmetry of order $\ge 3$, while even a sharp $C_2$-symmetric Kuhn lattice cannot protect zero birefringence); interpolating `E1 -> E2` drives the $\hat{z}$-axis $h_\times$ shift smoothly from $+222.08$ through zero to $-27.22$, and central subdivision `Kuhn E1 -> DK48` flips the sign of $\hat{x}$-axis and diagonal birefringence. On exact $S_3$-symmetric `D4_S3` (whose single-orientation EPRL tensor preserves exact proper $C_3\subset\mathrm{SO}(3)$ symmetry to $9.08\times 10^{-13}$), all three axes $\hat{x},\hat{y},\hat{z}$ become equivalent and both damping splitting ($5.02\times 10^{-13}$) and birefringence ($5.15\times 10^{-12}$) vanish identically along $(1,1,1)$. Active-boost covariance $\mathbf{W}_{E\Lambda^\top}=D(\Lambda)^\top\mathbf{W}_E D(\Lambda)$ holds to $1.274\times 10^{-10}$, and indefinite $\operatorname{Im}\mathbf{W}(\gamma)$ is not excluded from having an $\mathrm{SO}^+(1,3)$-invariant oscillatory $i c_W C^2$ piece by positivity alone.

4. **Global 4-Volume Vacuum-Curvature Suppression Bound & Unified $\delta$-Regulated Schur-Complement Bridge (`2611.36633`, `1705.09030`):**
   - Summing over all unit cells yields $-\operatorname{Re}(J\Delta\mathcal{I}_{\rm eff}^{\rm vac})\ge\frac{\lambda_{\min}(\operatorname{Re}\mathbf{W}(\gamma))}{\bar{a}}\,\gamma j\,I_{\rm BR}$. Under homogeneous scaling $E\mapsto aE$, $\mathbf{W}(\gamma)/\bar{a}$ is strictly scale-invariant ($a^0$, verified to $5.32\times 10^{-11}\text{--}5.90\times 10^{-11}$), remains strictly positive across all tested shapes and under 1-to-2 central subdivision (`Kuhn E1 -> DK48`: `0.0716 -> 0.0885` at $\gamma=0.2375$), and spans $\lambda_{\min}(\operatorname{Re}\mathbf{W}(0.2375))/\bar{a}\in[0.0195,\,0.1397]$ across the three topologies. This sharpens Perini's single-face bound (`2611.36633` Sec. 5, Eq. (16)) on the tested fixed-combinatorics periodic families (while non-periodic or dynamically summed 2-complex ensembles remain explicitly open).
   - Adding Han's transverse Gaussian regulator (`1705.09030`, Sec. III; $\delta_{\rm Han}=8\delta$) yields the unified Schur-complement kernel $K_{\rm SF,\delta}=-\hat{e}(\hat{e}^\top w\hat{e}-J\delta\,\mathbb{I})^{-1}\hat{e}^\top$ bridging `1705.09030` and `2611.25033`, with $a^0$-invariant Einstein–Regge constants $c_{\rm ER,min}=9.4703$ (`E1`), $4.0277$ (`E2`), $7.2494$ (`DK48`), and $1.7518$ (`D4_S3`).

5. **Canonical LQG Coarse-Graining Audit (`arXiv:2608.31152`):**
   - **Theorem 2 (Kernel-Nesting Refutation, Sec. 5.1):** Explicit $\ge 3$-valent counterexample on $\Gamma_{(2,2,1)}$ ($V=3,E=5,L=3$) proving $\mathrm{Ker}[\mathcal{I}_{2,p}]\not\subset\mathrm{Ker}[\mathcal{I}_{1,p}]$ ($p\ge 4$) in $\mathcal{H}_A$ and in $\mathcal{H}_T$ under `CG_Geo_Tags_1` ($\|\mathcal{I}_{1,\infty}|\chi\rangle\|/\||\chi\rangle\|=1/(6\sqrt{21})\approx 0.03637>0$, and still strictly nonzero under `CG_Geo_Tags_2` with collinear planar input tags).
   - **Theorem 3 (Unboundedness Theorem, Secs. 3.5 & 5.1):** Rigorous super-exponential lower bound $\|\mathcal{I}_{1,p}|_{\text{loop }m+1}\|_{\mathcal{H}_A}\ge\sqrt{m!/(18 m(m+1)108^m)}\to+\infty$ (same for $\mathcal{C}_{1,\infty}$), refuting boundedness and everywhere-defined bounded adjoints on $\mathcal{H}_A$ (and in $\mathcal{H}_T$ under `CG_Geo_Tags_1`, while noting the $B_{2(m+1)}$ tag-averaging caveat under `CG_Geo_Tags_2`).

---

## Reproduce

```bash
python3 -I -W error submission/verify.py
```

Dependencies: Python 3 standard library, `numpy`, and `scipy` only (no network access). Runtime is ~1 minute (well under 5 minutes), exiting with code `0` and zero warnings. Captured output is saved in `verify_output.txt`.

---

## Verified Sources

All 8 sources cited in [`submission/SOLUTION.md`](submission/SOLUTION.md) were directly downloaded and verified from their arXiv LaTeX sources:

1. C. Rovelli, *Loop Quantum Gravity*, Living Reviews in Relativity 1, 1 (1998), `arXiv:gr-qc/9710008`, DOI: `10.12942/lrr-1998-1`
2. K. Giesel and T. Thiemann, *Algebraic Quantum Gravity (AQG) II. Semiclassical Analysis*, Class. Quant. Grav. 24, 2499–2564 (2007), `arXiv:gr-qc/0607100`, DOI: `10.1088/0264-9381/24/10/004`
3. M. Han, *Einstein Equation from Covariant Loop Quantum Gravity in Semiclassical Continuum Limit*, Phys. Rev. D 96, 024047 (2017), `arXiv:1705.09030`, DOI: `10.1103/PhysRevD.96.024047`
4. B. Dittrich and A. Kogios, *From spin foams to area metric dynamics to gravitons*, Class. Quant. Grav. 40, 095011 (2023), `arXiv:2203.02409`, DOI: `10.1088/1361-6382/acc5d9`
5. M. Assanioussi and M. Zeiß, *Coarse-grained models for loop quantum gravity and their renormalization*, (Aug 2026), `arXiv:2608.31152`
6. D. Qu, S. Tobin, H. Liu, and M. Han, *Numerical Implementation and Tests of the Quadratic Effective Action for Lorentzian Spinfoam Amplitudes*, (Nov 2026), `arXiv:2611.25031`
7. M. Han, *Pure integral formula of spinfoam amplitude and curvature corrections in effective theory*, (Nov 2026), `arXiv:2611.25033`
8. C. Perini, *What the flatness constraint of EPRL really constrains*, (Nov 2026), `arXiv:2611.36633`

---

## Revision History & Provenance

- **Initial submission (`WBATCH-026`)**: Produced by an `agy` swarm worker under RSI-Harness.
- **Revision Round 1 (`RBATCH-015`)**: Addressed all three technical review points on Issue `#11625` in `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md` (adding analytic Bloch positivity & $k\to 0$ trough analysis with 39-point BZ audit, the multi-shape/boost/refinement/three-topology study including `DK48` and `D4_S3`, and full credit to Han `arXiv:2611.25033` Secs. V, IX, and Appendix D).
- **Revision Round 2 (current)**: Replaced the stale Round-0 root `PC-000989/README.md` with this synchronized Round-2 README, standardized Han (`2611.25033`) Roman section numbering across `submission/SOLUTION.md`, and provided complete non-truncated drop-in replacement blocks in [`submission/CHANGES.md`](submission/CHANGES.md) to synchronize all stale/truncated fields of Issue `#11625`.
