# PC-924: Common pairing mechanism, materials trends of $T_c$ and gap structure, and the gap-to-$T_c$ ratio in iron-based superconductors

**Revision Round 2 — Coupled 5-Orbital Orbital-Selective RPA and Causal Multiband $s^\pm$ Hund's-Metal Eliashberg Model Study (`partial result`)**

This folder contains the revised submission for Physics Commons problem **PC-924** (GitHub Issue `#11624`):

- `SOLUTION.md` — Full analytical derivation, numerical verification output, verified sources (23 primary references), and comparison with known results.
- `verify.py` — Standalone Python 3 verification script (standard library, `numpy`, and `scipy` only; no network) reproducing all five analytical and numerical suites from scratch.
- `CHANGES.md` — Item-by-item response to all three Revision Round 2 reviewer requests on Issue `#11624`, including old-vs.-new ledgers and verbatim drop-in replacement blocks for the live GitHub issue.

---

## Summary of Main Results

1. **Theorem 1 — Kramers–Kronig Causality Bounds & Shape-Robust Single-Band Gap-vs.-Calorimetry Constraint:**
   - Every causal bosonic spectral density $\alpha^2 F(\nu) \ge 0$ ($\not\equiv 0$) obeys $0 < \gamma_{\rm eff}(\Omega) \equiv -d\ln\lambda(i\Omega)/d\ln\Omega < 2$ ($\forall\,\Omega>0$), strictly forbidding the scale-free $\gamma \to 3$ divergence, with exact IR normalization constants $c_0^{\rm alg}(1.2) = 0.839927$ and $c_0^{\rm pw}(1.2) = 1.110013$ ($+32.2\%$).
   - Across six IR/UV spectral shapes (`alg/16-alg`, `alg/16-exp`, `alg/64-alg`, `alg/inf`, `pw/16-alg`, `pw/inf`), the single-band gap ratio $2\Delta_{\rm edge}/(k_B T_c)$ is **shape-dependent** with no universal single-band ceiling below $6.0$ (at $\omega_L/\Omega_0 = 0.25, 0.20$: `alg/16-alg` gives $5.541, 5.805$ whereas `pw/16-alg` gives $6.007, 6.272$; at matched $\lambda_0 = 5.50$ and $8.00$, the six shapes span $[5.596, 5.974]$ and $[5.862, 6.346]$).
   - What **is** shape-robust across all six causal $\gamma=1.2$ spectra is a **joint gap-vs.-calorimetry constraint**: reaching $2\Delta_{\rm edge}/(k_B T_c) \ge 6.0$ inside a single-band causal model always requires $\lambda_0 \gtrsim 5.7\text{--}9.5$ and depresses $\Delta C/(\gamma_{\rm FL} T_c)$ strictly below the BCS limit $1.426$ ($\le 1.363$, falling to $0.416\text{--}1.155$ at $2\Delta_{\rm edge}/k_B T_c \in [6.27, 7.40]$).

2. **Theorem 2 — Multiband $s^\pm$ IR Collapse, Intrinsic $T_c(\omega_L/\Omega_0)$ Dome, Feedback Mapping & Tricritical Boundary:**
   - For symmetric 2-band $s^\pm$ with any intraband repulsion $r_{\rm intra} \in (0,1)$, sending $\omega_L = T_K^{\rm sp} \to 0$ forces $T_c(\omega_L) \to \kappa(r_{\rm intra},\gamma)\,\omega_L \to 0$ ($T_c/\omega_L \to 1.158$ at $r=0.10, \gamma=1.2$), whereas $s^{++}$ stays finite ($0.25869\,\Omega_0$), automatically producing a 2-band $T_c(\omega_L/\Omega_0)$ dome peaking near $\omega_L/\Omega_0 \approx 0.35\text{--}0.45$.
   - Evaluating exact sum-rule-conserving spin-resonance feedback across $\omega_L/\Omega_0 \in [0.15, 0.45]$ ($r=0.10$) yields $2\Delta_{\max,\rm edge}/(k_B T_c) \in [5.688, 9.905]$ ($\beta=2$) and $[6.032, 9.306]$ ($\beta=4$) at $f_{\rm gap}=1.0$ (staying inside $[6.0, 8.5]$ on $\omega_L \in [0.20, 0.35]$ for $\beta=2$ and $[0.20, 0.45]$ for $\beta=4$), and $[5.59, 8.66]$ / $[5.95, 8.41]$ at $f_{\rm gap}=0.5$.
   - For asymmetric bands ($\beta = 2, 4$), strong $m=n$ thermal pair-breaking drives a **tricritical boundary** $r_c(\beta,\omega_L)$ separating second-order from first-order transitions (at $\omega_L = 0.25$, first-order for $r \ge 0.25$ at $\beta=2$ and $r \ge 0.20$ at $\beta=4$).

3. **Four-Step Gap-Ratio Decomposition, $(r,\beta,\omega_L,f_{\rm gap})$ Surface & Parametric 3-Band Illustration:**
   - At $\omega_L=0.35, \beta=4, r=0.10$, $2\Delta_{\max,\rm edge}/(k_B T_c)$ builds up as $3.53 \to 5.142 \to 5.874 \to 6.245 \to 6.542$ (+ sum-rule feedback), with explicit $(r,\beta,\omega_L,f_{\rm gap})$ sensitivity tables and separately disclosed hand-chosen parametric 3-band illustrations (`LiFeAs-param`, `BKFA-param`, `FeTeSe-param`).

4. **5-Orbital Miyake + YHK OS-RPA Audit Across $h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$:**
   - Reports all three interaction prescriptions transparently: (i) **unscaled raw cRPA ($\alpha = 1.00$)**, where FeSe ($S_0 = 1.107 > 1$) lies past the static RPA instability and FeTe collapses to $\lambda_s = 0.0344$; (ii) **uniform global screening ($\alpha_{\rm glob} = 0.85$)**, restoring nodeless $s^\pm$ in FeSe ($\lambda_s = 0.3106 > \lambda_d = 0.1885$) with FeTe at $0.0182$; and (iii) **per-compound Stoner normalization ($S = 0.85, 0.90, 0.95, 0.98$)** with explicit $\alpha(S) = S/S_0$.
   - Explicitly analyzes stoichiometric **LaFePO ($n = 6.00$)**, confirming that Miyake's unmodified 2D model has a $d_{3z^2-r^2}$ hole pocket ($64.0\%$ of FS DOS) driving $S_0 = 1.759$ at $\mathbf{q}\approx (0,0)$ and a leading $d_{xy}$ state ($\lambda_{d_{xy}} = 0.2055$) even after rescaling to $S=0.90$, while shifting $\epsilon_{3z^2-r^2}$ by $-0.20\,\text{eV}$ restores nodal $s^\pm$ ($\lambda_s = 0.1646$, `e_node = True`).

5. **Coupled 4-Pocket Miyake+YHK OS-RPA $\to$ Causal Eliashberg $T_c(h_{\rm Pn})$ Model Calculation (Suite 5):**
   - Here **$U$ and $J$ (preserving each compound's cRPA $J/U$ ratios) are rescaled per compound by $\alpha(0.98) = 0.98/S_0 \in [0.885, 1.565]$ to maintain $S = 0.98$, electron fillings $n$ are chosen per compound**, universal $c_{\rm th}=0.20$ is applied to same-sign blocks, and one global energy scale ($\Omega_0 = 36.4\,\text{meV}$ or $\eta_K = 0.0555$) is anchored once to Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ ($T_c = 38.0\,\text{K}$).
   - **Undoped BaFe$_2$As$_2$ ($n=6.00, h=1.360\,\text{\AA}$)** yields $T_c = 33.4\,\text{K}$ ($\Omega_0$) / $33.5\,\text{K}$ ($ZW$) ($2\Delta_{\max}/k_B T_c = 5.04$, $\Delta C/\gamma_{\rm FL} T_c = 2.19$), a paramagnetic pairing propensity since ambient-pressure parent BaFe$_2$As$_2$ orders magnetically at $T_{\rm SDW} \approx 140\,\text{K}$ and is non-superconducting ($T_c^{\rm exp} = 0.0\,\text{K}$, Rotter et al., `arXiv:0805.4021`, `arXiv:0805.4630`), whereas hole-doped **Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ (`BKFA(5.8)`, $n=5.80$, $T_c^{\rm exp} = 38.0\,\text{K}$, `arXiv:0805.4630`)** at the identical height and parameters reaches $38.0\,\text{K}$ (inner `G1` gap $5.69$ vs. outer `M` $d_{xy}$ gap $2.53$).
   - **No intrinsic anion-height dome peaking at $h = 1.360\,\text{\AA}$:** the $38.0\,\text{K}$ maximum comes from the filling change ($n=6.00 \to 5.80$). Without `BKFA(5.8)`, the model captures the low-$h$ step-up from nodal LaFePO ($17.3 / 14.1\,\text{K}$) into a broad $\sim 30\text{--}38\,\text{K}$ plateau across LaFeAsO ($35.8 / 34.0\,\text{K}$), BaFe$_2$As$_2$ ($33.4 / 33.5\,\text{K}$), FeSe ($34.8 / 37.7\,\text{K}$), LiFeAs ($32.6 / 37.6\,\text{K}$), FeTe$_{0.55}$Se$_{0.45}$ ($33.9 / 36.8\,\text{K}$), and FeTe ($30.2 / 32.8\,\text{K}$), peaking at LaFeAsO ($\Omega_0$) or FeSe ($ZW$) — and peaking at FeSe ($34.8 / 37.7\,\text{K}$) under both scales in a strictly uniform $n=6.00$ control.

---

## Reproduce

```bash
python3 -I -W error verify.py
```

Requires Python 3 standard library, `numpy`, and `scipy` only (no network, no external data files; runtime < 5 min, exit code 0, zero warnings). See `SOLUTION.md` for full details and `CHANGES.md` for the Revision Round 2 change log.
