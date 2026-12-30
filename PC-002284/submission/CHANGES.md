# Revision Round 2 Summary for PC-002284 (Issue #11698)

This revision addresses both Round 2 reviewer requests on issue `#11698` completely across `SOLUTION.md`, `verify.py`, `README.md`, and the GitHub issue sync blocks below (while preserving all Round 1 revisions on MHD flame stiffening and running-supremum delayed-detonation windows).

---

## Request 1: Correct the "invariant within 5%" / "progenitor-invariant" / "nearly independent of central density" claims and report actual spreads by length scale

**Reviewer point**: The crossover radius is invariant within $5\%$ only for $L = 16\,\mathrm{km}$ ($500.5\text{--}525.5\,\mathrm{km}$), whereas the $L = 32\,\mathrm{km}$ radii ($324.6, 370.5, 385.5\,\mathrm{km}$) differ by about $19\%$; the summary, the `"progenitor-invariant"` wording in the comparison table, and the title's `"nearly independent of central density"` must specify which length scale they apply to and give the actual spread.

**Changes made**:
1. **Removed all unqualified invariance claims** across the H1 Title of `SOLUTION.md`, `## Result` item 1, `## Derivation` Sec. 2, `## Verification`, `## Comparison with known results`, `README.md`, and the GitHub Issue #11698 Title and comparison sync blocks below.
2. **Reported exact scale-specific radii, spreads, and physical explanation** across the $6\times$ span in central density ($\rho_c = 1.0, 2.2, 6.0\times 10^9\,\mathrm{g\,cm^{-3}}$):

| Scaling & Length Scale | LOW ($\rho_c = 10^9$) | STD ($2.2\times 10^9$) | HIGH ($6\times 10^9$) | Spread ($\max/\min$, relative) | Location relative to $r_{g,\max} = (720, 556, 401)\,\mathrm{km}$ |
|---|---:|---:|---:|---|---|
| **RT closure, $L = 16\,\mathrm{km}$** | $504.6\,\mathrm{km}$ | $525.5\,\mathrm{km}$ | $500.5\,\mathrm{km}$ | **$1.050$ ($+5.0\%$; $5.7\%$ interp.)** | Near $r_{g,\max}$ ($r/r_{g,\max} = 0.70, 0.95, 1.25$) |
| **RT closure, $L = 32\,\mathrm{km}$** | $324.6\,\mathrm{km}$ | $370.5\,\mathrm{km}$ | $385.5\,\mathrm{km}$ | **$1.188$ ($+18.8\%$, $\sim 19\%$; $18.3\%$ interp.)** | Inside $r_{g,\max}$ ($r/r_{g,\max} = 0.45, 0.67, 0.96$), monotonic in $\rho_c$ |
| **Kolmogorov $L_{\mathrm{op}} = 32\,\mathrm{km}$** ($L_{\mathrm{ref}} = 16\,\mathrm{km}$) | $384.6\,\mathrm{km}$ | $425.5\,\mathrm{km}$ | $425.5\,\mathrm{km}$ | **$1.106$ ($+10.6\%$; $11.0\%$ interp.)** | Intermediate between $L=16$ and $L=32\,\mathrm{km}$ RT |

3. **Physical explanation added in `SOLUTION.md` Sec. 2**: At $L = 16\,\mathrm{km}$, HIGH has already crossed outside its gravity peak $r_{g,\max} = 401\,\mathrm{km}$ ($\rho/\rho_c = 0.233$), where steeper density falloff lowers $U_{\mathrm{CJ}}(\rho)$ and bends $r_{\mathrm{cross}}$ back inward to $500.5\,\mathrm{km}$, creating an approximate $5.0\%$ cancellation. At $L = 32\,\mathrm{km}$, stronger RT turbulence moves the crossover inside $r_{g,\max}$ for all three progenitors, into the quasi-uniform hydrostatic core where $g(r) \approx \frac{4}{3}\pi G\rho_c r$ and $r_{\mathrm{cross}} \propto U_{\mathrm{CJ}}^2/(A_{\mathrm{NSE}}\rho_c L)$ increases monotonically with $\rho_c$ because higher degeneracy depresses $A_{\mathrm{NSE}}$, widening the spread to $18.8\%$ ($\sim 19\%$).
4. **Updated `verify.py` Sec. 2**: Explicitly computes and asserts both spreads (`1.045 < spread_16 < 1.055`, `1.180 < spread_32 < 1.195`, strict monotonicity `LOW < STD < HIGH` at $L = 32\,\mathrm{km}$, and `1.100 < spread_32_kolm < 1.115`), alongside linear-interpolated root cross-checks showing $<4.5\,\mathrm{km}$ grid-step discretization sensitivity.

---

## Request 2: Reconcile the $\mathrm{OP}_2$ grid-spacing scaling ($u' \propto L_{\mathrm{op}}^{1/3}$) with the Rayleigh–Taylor closure sensitivity ($u'_{\mathrm{RT}} \propto L^{1/2}$)

**Reviewer point**: The identity $L_{\mathrm{op}}/L_{\mathrm{CJ}} \propto h\Delta$ assumes a Kolmogorov cascade ($u' \propto L^{1/3}$), whereas `verify.py` previously computed the quoted radii ($675.5\text{--}132.1\,\mathrm{km}$) using $u' = 0.5\sqrt{A g L} \propto L^{1/2}$. Either recompute them with $L^{1/3}$ scaling from a stated reference scale (benchmark $\approx 625, 526, 426, 326, 236\,\mathrm{km}$ anchored at $16\,\mathrm{km}$) or present the $L^{1/2}$ numbers separately as sensitivity to the chosen length in the RT closure, not as the grid dependence of the $\mathrm{OP}_2$ trigger.

**Changes made**:
We implemented **both** cleanly and transparently in `verify.py` Sec. 2 and `SOLUTION.md` (`## Result` item 1, `## Derivation` Sec. 2 with side-by-side table, `## Verification`, `## Comparison with known results`), completely eliminating any conflation:

1. **Consistent Kolmogorov grid-spacing dependence of the $\mathrm{OP}_2$ trigger ($u'_{\mathrm{Kolm}} \propto L_{\mathrm{op}}^{1/3}$, fixed physical $\varepsilon(r)$)**:
   - Anchored the physical dissipation rate $\varepsilon(r) = [u'_{\mathrm{ref}}(r)]^3/L_{\mathrm{ref}}$ at $L_{\mathrm{ref}} = 16\,\mathrm{km}$ ($u'_{\mathrm{ref}}(r) = 0.5\sqrt{A_{\mathrm{NSE}}(r) g(r) \cdot 16\,\mathrm{km}}$) and evaluated $u'_{\mathrm{Kolm}}(r, L_{\mathrm{op}}) = u'_{\mathrm{ref}}(r)\,(L_{\mathrm{op}}/L_{\mathrm{ref}})^{1/3} = [\varepsilon(r)\,L_{\mathrm{op}}]^{1/3}$ across $L_{\mathrm{op}} = 8, 16, 32, 64, 128\,\mathrm{km}$ ($\Delta = 2, 4, 8, 16, 32\,\mathrm{km}$ at $h = 1$).
   - Verified directly across every radius of the STD WD profile that $[u'_{\mathrm{Kolm}}(r, L_{\mathrm{op}})/U_{\mathrm{CJ}}(r)]^3 / (L_{\mathrm{op}}/L_{\mathrm{ref}})$ is invariant to $<10^{-12}$, rigorously realizing $L_{\mathrm{op}}/L_{\mathrm{CJ}} \propto h\Delta$.
   - Also computed anchor sensitivity at $L_{\mathrm{ref}} = 32\,\mathrm{km}$ ($575.5\text{--}195.5\,\mathrm{km}$, the same $\sim 90\text{--}100\,\mathrm{km}$ outward shift per halving of $\Delta$).
2. **Separated Rayleigh–Taylor integral-scale closure sensitivity ($u'_{\mathrm{RT}} \propto L^{1/2}$, NOT $\mathrm{OP}_2$ grid scaling)**:
   - Presented the previous $675.5\text{--}132.1\,\mathrm{km}$ sweep explicitly in a separate subsection and separate table columns labeled strictly as **sensitivity to the assumed physical RT driving/integral length scale $L$**, where $\varepsilon_{\mathrm{RT}}(L) \propto L^{1/2}$ yields $(u'_{\mathrm{RT}}/U_{\mathrm{CJ}})^3 \propto L^{3/2}$ (verified to $<10^{-12}$ across all radii in `verify.py`).
   - Added the exact algebraic cross-check $(128/16)^{1/3} = (64/16)^{1/2} = 2 \implies r_{\mathrm{cross}}^{\mathrm{Kolm}}(128\,\mathrm{km}) = r_{\mathrm{cross}}^{\mathrm{RT}}(64\,\mathrm{km}) = 235.5\,\mathrm{km}$.

| Scale $L_{\mathrm{op}}$ or $L$ ($\mathrm{km}$) | Previous `SOLUTION.md` (conflated $L^{1/2}$ as $\mathrm{OP}_2$) | **New: $\mathrm{OP}_2$ Kolmogorov grid scaling** ($u' \propto L_{\mathrm{op}}^{1/3}$, $L_{\mathrm{ref}}=16\,\mathrm{km}$) | **New: $\mathrm{OP}_2$ Kolmogorov** ($L_{\mathrm{ref}}=32\,\mathrm{km}$) | **Separated: RT closure sensitivity** ($u'_{\mathrm{RT}} \propto L^{1/2}$, $(u'/U_{\mathrm{CJ}})^3 \propto L^{3/2}$) |
|---:|---:|---:|---:|---:|
| 8 | 675.5 km | **625.5 km** ($\rho = 6.57\times 10^8$) | 575.5 km | **675.5 km** ($\rho = 5.54\times 10^8$) |
| 16 | 525.5 km | **525.5 km** ($\rho = 9.05\times 10^8$) | 475.5 km | **525.5 km** ($\rho = 9.05\times 10^8$) |
| 32 | 370.5 km | **425.5 km** ($\rho = 1.20\times 10^9$) | 370.5 km | **370.5 km** ($\rho = 1.38\times 10^9$) |
| 64 | 235.5 km | **325.5 km** ($\rho = 1.53\times 10^9$) | 275.5 km | **235.5 km** ($\rho = 1.81\times 10^9$) |
| 128 | 132.1 km | **235.5 km** ($\rho = 1.81\times 10^9$) | 195.5 km | **132.1 km** ($\rho = 2.07\times 10^9$) |

3. **Verification**: `verify.py` (Python 3 stdlib + `numpy` + `scipy`, no network) passed all benchmarks and assertions with exit code `0` in `155.00 s` (measured under heavy host CPU load; byte-for-byte identical across all 233 lines to the uncached baseline). Also updated `/workspace/work/PC-002284/README.md` to align completely with the revised `SOLUTION.md` (clearing stale Round 0 text as well).

---

## Ready-to-Sync Replacement Blocks for GitHub Issue #11698

### 1. GitHub Issue #11698 Title
```text
[PC-2284] Solution: Spontaneous delayed detonation in near-Chandrasekhar SNe Ia: RT-turbulence crossover (5% spread at L = 16 km; 19% at L = 32 km), MHD flux-freezing windows, and DDT route audits
```

### 2. GitHub Issue #11698 `### Which open part does this address?` (1393 chars, <= 1400)
```markdown
PC-002284 asks under which ignition, flow, and magnetic-field conditions a near-$M_{\mathrm{Ch}}$ C/O WD deflagration spontaneously triggers detonation without an empirically tuned transition density, after enough pre-expansion for normal SN Ia ejecta (Maoz & Mannucci 2012 Sec. 1; Liu et al. 2023 Sec. 3.2.2; Blondin 2025 Sec. 2.5.1, 3.1). Three open sub-problems remained:

1. **Why 3D hydrodynamic tDDT (Patel et al. 2026) detonates promptly, how its $\mathrm{OP}_2$ trigger depends on grid spacing vs. RT closure scale, and whether lower $X_C$ or higher $X_{22}$ delays it** (Patel et al. 2026 Sec. 4).
2. **Which magnetic field strengths, topologies, and mode-scale scalings block prompt high-density tDDT yet unlock detonation after pre-expansion**—flagged by Patel et al. (2026 Sec. 4) as *"the largest open question"*.
3. **Whether oxygen-flame DDT (Zhang et al. 2025) and mesoscale acoustic fuel preheat (Brooker et al. 2025; Learn et al. 2026) meet realizability and sonic-resonance conditions in a WD.**

We establish the analytical and thermodynamic regime boundaries for all three within stated closures. Remaining open are 3D reactive MHD tests of sub-Alfvénic flame folding, 3D full-star MHD simulations of non-homologous expansion and interchange modes, 3D DNS of Stage-2 shock amplification at $\rho \sim 10^9\,\mathrm{g\,cm^{-3}}$, and reactive DNS of acoustic-preheat tails.
```

### 3. GitHub Issue #11698 `### Earlier submissions this builds on` and `### Comparison with the best published literature` (compact, <= 2100 chars for the comparison table)
```markdown
### Earlier submissions this builds on

None (GitHub API queries on `OpenRSI-Foundation/physics-commons` return only earlier revisions of issue #11698 and zero other PC-002284 submissions).

### Comparison with the best published literature

| Published Work | Open Gap | What This Work Adds |
|---|---|---|
| **Poludnenko+19 (`1911.00050`)** | Hydro tDDT omitted core WD gravity, high-$\rho$ Stage-2 erosion, and MHD. | Couples tDDT to Chandrasekhar WDs + Saha-NSE EOS: prompt onset $500.5$–$525.5$ km (5.0% spread, $L=16$ km) and $324.6$–$385.5$ km (18.8%, $L=32$ km); Stage-2 $M_{\mathrm{CV}}\to 1.065$, $N_{\mathrm{fold}}: 8102\to 150$; MHD $f_{\mathrm{crit}}$. |
| **Patel+26 (`2605.21575`)** | 3D hydro tDDT detonated promptly ($r_{\mathrm{trig}}\approx 330$–$520$ km, 99aa-like); left $X_C$, $\mathrm{OP}_2$ scaling, and MHD open. | Exact $\rho_c$-spreads (5.0% at 16 km; 18.8% at 32 km; 10.6% Kolm. 32 km) & $M_{\mathrm{IME}}=0.043\,M_\odot$; linear $\mathrm{OP}_2$ Kolmogorov grid scaling $L_{\mathrm{op}}/L_{\mathrm{CJ}}\propto h\Delta$ ($625.5\to 235.5$ km for $L_{\mathrm{op}}=8$–$128$ km anchored at 16 km), separated from $L^{1/2}$ RT closure sensitivity ($675.5\to 132.1$ km); $X_C: 0.5\to 0.3$ shifts Stage 1 inward (355.5 km). |
| **Hristov+18 (`1711.11103`), +21 (`2106.14589`)** | Fixed-$\rho$ MHD-RT ($f=4$–$40\%$); no tDDT expansion windows. | $f_{\mathrm{crit}}=3.54\%\to 0.149\%$ (dynamos tighten on expansion; buoyancy stiffening unlocks only to $\eta_{\mathrm{pk}}\approx 2.16$–$2.25$ in STD); guide-field windows: fixed +1.59% total (empty on STD [2.2, 3.3]), comoving $\times 1.12$–$1.19$ ($[3.56, 4.12]\times 10^{12}$ G STD), buoyancy $\times 1.32$–$1.49$ ($[5.79, 8.16]\times 10^{12}$ G STD). |
| **Zhang+25 (`2510.26152`)** | O-flame DDT assumed 7.68 km separation & $\delta_C\ge 20$ m. | Barriers: $\lambda_{12}\le 1.04$ m $\ll 20$ m; $\mathrm{Da}_{16}=13.3$–$20$ narrows $\lambda_{16}\le 2.05$ km; $u'/U_{\mathrm{CJ}}=61$–$128$ (C-tDDT preempts). |
| **Brooker+25 (`2505.18482`), Learn+26 (`2610.02677`)** | Acoustic fuel preheat without fuel burning. | $v_{\mathrm{ph}}/c_s$ excludes mean profiles ($<0.01$) and isolates MED ($1.4\times 10^7$) as unique tail sonic resonance ($0.338$–$1.125$). |
```
