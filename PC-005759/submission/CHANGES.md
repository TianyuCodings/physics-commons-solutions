# Revision Summary for PC-005759 (Issue #12940)

This document summarizes how every reviewer request on GitHub issue `#12940` has been addressed in the revised deliverables (`SOLUTION.md`, `verify.py`, `higgs_qcd_amp.py`, and verbatim `amp.m`).

---

## Response to Reviewer Requests

### Request 1: Derive the two-loop Higgs-loop QCD function directly from `amp.m` of `arXiv:1505.00561`
> *"Please include the code that derives the two-loop Higgs-loop QCD function from amp.m of arXiv:1505.00561, since its fitted coefficients are typed into verify.py and the script only tests its limiting behaviour (adding 0.3(1-x^2) to the fitted function still passes every assertion while changing the Higgs-loop total)."*

**Changes implemented:**
1. **Included verbatim `amp.m` and pure-Python derivation module `higgs_qcd_amp.py`:**
   - Added verbatim `amp.m` extracted directly from `arXiv:1505.00561` (`SHA-256 = 42816318ca2287f4720ff7372444987e543a4addab7aaba6e636b0e1b9af0786`), checked by SHA-256 at runtime.
   - Added `higgs_qcd_amp.py` (Python 3 stdlib + `numpy` only, zero network calls), invoked directly by `verify.py`. It parses all 15 blocks and 1,072 unique generalized harmonic polylogarithms (GHPLs up to weight 4) from `amp.m` live in `< 1 s` and removes all hardcoded `_CHEB_H` fit coefficients from `verify.py`.
2. **Verified `amp.m` evaluation against published physical benchmarks (`1505.00561` Table 1):**
   - OS scheme: $\Gamma^{(2)}_{Wt} = +0.02213198$ (ref $+0.02213199$), $\Gamma^{(2)}_{tt} = -0.00117624$ (ref $-0.00117624$).
   - $\overline{\mathrm{MS}}$ scheme: $\Gamma^{(2)}_{Wt} = +0.02467588$ (ref $+0.02467587$), $\Gamma^{(2)}_{tt} = -0.00131738$ (ref $-0.00131738$).
3. **Live Euclidean soft-photon extraction + unseen interior, perturbation, and zero-interpolation checks:**
   - Evaluates the $h \to z \in (0,1)$ soft-photon limit live via degree-3 logarithmic jet arithmetic (`LogJet`) and composite Gauss-Legendre GHPL integration (`max |Im/Re| = 2.35e-7`), building the degree-18 Chebyshev representation and small-$z$ constants ($A_1 = 1.25061$, $A_0 = -0.35693$, fitted on nodes $z < 0.08$) live at runtime.
   - Validates 6 unseen interior points $z \in \{0.002, 0.015, 0.08, 0.30, 0.65, 0.88\}$ directly against live `amp.m`: max relative error is **$4.98\times 10^{-7}$** (`assert < 1e-6`).
   - Explicitly runs the reviewer's perturbation test $+0.3(1-x^2)$ against the unseen interior points and asserts that it is caught (causes **$8.68\%$** interior relative error).
   - Evaluates the top-quark $H\gamma$ Barr-Zee $\mathcal{O}(\alpha_s)$ integral on $z \in [0.001, 0.95]$ ($\sim 98.5\%$ of the integral) directly via 12-point Gauss-Legendre calling `amp.m` at every node with **zero interpolation**: `direct = +0.13936653` vs `dyn-Cheb = +0.13936653` (`diff = 1.27e-9`).

---

### Request 2: Derive or widen all hand-set uncertainties (Higgs-loop, charm, strange, top $\Delta\rho$ / non-$\Delta\rho$)
> *"Please derive or widen the hand-set uncertainties, for example the Higgs-loop 0.010 (your own top-quark scheme and scale table spans -1.316 to -1.352) and the charm error, which uses 0.090 for missing higher orders although your own estimate above 3 GeV is 0.123 and your pole-mass evaluation (+0.50) differs from the adopted +0.80 by far more than the quoted 0.106."*

**Changes implemented (ZERO hand-set uncertainties remain anywhere in `verify.py` or `SOLUTION.md`):**
1. **Higgs Barr-Zee (`-1.341(10)` $\to$ `-1.344(28)`):**
   - Computed the full 13-prescription top-quark scheme & scale table (`OS` at $\mu = M_H/2, M_H, M_t, 2M_t$ and running $\alpha_s(Q)$; $\overline{\mathrm{MS}}$(1L) at $M_t$; $\overline{\mathrm{MS}}$(3L) at $\mu = M_H/2, M_H, \bar m_t(\bar m_t), 2M_t$; RG-$\overline{\mathrm{MS}}$ at $\xi = 0.5, 1.0, 2.0$), spanning `[-1.35154, -1.30174]`.
   - Replaced hand-set `0.010` with the derived full-table envelope $\sigma_H(t) = \max_i |v_i - (-1.32966)| = \mathbf{0.02792}$, covering every single scheme and scale in the table.
   - Derived bottom (`0.00117`, vs hand-set `0.0003`) and charm (`0.00154`, vs hand-set `0.0003`) uncertainties from scale scans $\mu \in \{m_b, 2m_b, \mu^*, M_H/2, M_H\}$ ($b$) and $\{2m_c, \mu^*, M_H/2, M_H\}$ ($c$) and the difference between NLO($\mu^*$) and Brod-Polonsky-Stamou LL resummation. Combined with WP25's parametric error (`0.002`), total Higgs uncertainty is **$\pm 0.02805$** (`-1.344(28)`).
2. **Charm VVA (`+0.802(106)` $\to$ `+0.802(201)`):**
   - **Resolved the `+0.50` vs `+0.80` pole-mass discrepancy mathematically and numerically:** Showed explicitly that `2503.04883`'s `+0.501` mixes the 1-loop pole mass $M_c^{(1\mathrm{L})}=1.482\,\mathrm{GeV}$ (defined with large $\alpha_s(\bar m_c)=0.387$) at LO with smaller running $\alpha_s(Q)$ at NLO, leaving an uncancelled $\mathcal{O}(\alpha_s)$ mass-conversion bias $2(\alpha_s(Q)-\alpha_s(\bar m_c))z\,d\Delta^{(0)}/dz \approx -0.30$. Using a **consistent** fixed coupling in 1L-OS gives `+0.782` ($\mu=1.48$), `+0.859` ($\mu=1.273$), and `+0.668` ($\mu=2.0$), fully consistent with renormalon-free PS (`+0.698` to `+0.849`) and $\overline{\mathrm{MS}}$ (`+0.772` to `+0.883`), while the 2-loop pole mass (`1.681 GeV`, `+0.455`) exhibits the $\mathcal{O}(\Lambda_{\mathrm{QCD}})$ IR renormalon.
   - **Scale + scheme error (`0.025` $\to$ `0.1359`):** Derived as the maximum deviation from `+0.8041` across all 19 consistent evaluations ($\overline{\mathrm{MS}}$ fixed $\mu\in[1.1,4.0]$ + RG $\xi\in[0.7,2.0]$, PS $\mu_f\in\{0.7,1.0\}$, and consistent fixed-$\alpha_s$ 1L-OS $\mu\in[1.273,2.0]$), spanning `[+0.6682, +0.8834]`.
   - **Missing higher orders (`0.090` $\to$ `0.1232`):** Adopted the **full unshrunk** NLL RG-resummed OPE minus FO-NLO difference above $3\,\mathrm{GeV}$ (`+0.0811_L + 0.0422_T = +0.1232`).
   - **Low-$Q^2$ duality error (`0.050` $\to$ `0.0814`):** Derived as the maximum of the HPQCD $Q < 2\,\mathrm{GeV}$ $L+T$-scaled hadronic–pQCD difference and the PDG $Q < 2\,\mathrm{GeV}$ difference (`0.0814`).
   - **Parametric error (`0.005` $\to$ `0.0156`):** Derived live by varying PDG $\delta\bar m_c = 0.0046\,\mathrm{GeV}$ (`0.0088`), $\delta\alpha_s(M_Z)=0.0009$ (`0.0129`), and $\delta\langle G^2\rangle$ (`0.0006`).
   - Total charm error: $\sqrt{0.1359^2 + 0.1232^2 + 0.0814^2 + 0.0156^2} = \mathbf{0.2013}$ (`+0.802(201)` vs `2503.04883`'s `+0.48(24)`).
3. **Strange VVA (`-0.249(96)` $\to$ `-0.249(90)`):**
   - Replaced hand-set continuum systematics (`0.050_L`, `0.035_T`) with the full spans of explicit alternative model suites: 7-model $w_L^s$ suite (`[-0.2548, -0.2179]`, full span **`0.0369`**) and 9-model $w_T^s$ suite (`[-0.0203, +0.0141]`, full span **`0.0344`**), combined with 400-sample MC input propagation (`0.0592_L`, `0.0454_T`, widened $r_A\in[-0.80,-0.45]$ and physical radial continuum $M_{\mathrm{eff}}\in[1.75,2.50]\,\mathrm{GeV}$ guarded against the $A_3$ algebraic degeneracy $M_{\mathrm{crit}}\le 1.62\,\mathrm{GeV}$).
   - Combined second-generation `[c, s, mu]` VVA: **`-4.065(221)`** (vs `2503.04883`'s `-4.14(28)`, a **21.2%** error reduction with zero hand-set terms).
4. **Top $\Delta\rho$ and non-$\Delta\rho$ (`-4.341(129)` $\to$ `-4.341(163)`):**
   - Derived $\sigma_{\Delta\rho} = \sqrt{0.0074^2[\mathcal{O}(\alpha_s^3)] + 0.0041^2[\text{scale}] + 0.0025^2[\text{scheme}] + 0.0115^2[\delta M_t=0.5\,\mathrm{GeV}]} = \mathbf{0.0145}$ (replacing hand-set `0.015`).
   - Derived $\sigma_{\mathrm{non}\rho}^{\mathrm{QCD}} = \sqrt{0.0694^2[\text{mass scheme}] + 0.1069^2[C_F\frac{\alpha_s}{\pi}|t_{\mathrm{non}\rho}|]} = \mathbf{0.1275}$ (replacing hand-set `0.080`), giving `f-rest no H` = **`-4.341(163)`**.

---

### Request 3: Complete three-loop pure-EW NLLs, or present as a partial result and keep `0.00(20)` in the total
> *"Please either complete the three-loop pure-electroweak next-to-leading logarithms, or present them as a partial result and keep the published 0.00(20) in the total, because the missing terms you list, the scheme dependence of the dipole piece (+0.075 versus +0.040) and the underived 0.12 do not yet support 155.02(23) or the 36% error reduction."*

**Changes implemented:**
- Adopted the reviewer's clean, conservative option: Pillar 4 is now presented explicitly as a **partial diagnostic result** (`MSbar = +0.1396`, `HV = +0.1043`, explicitly documenting the `+0.03529` scheme dependence from the 2-loop QED dipole ADM `+0.07541` vs `+0.04012` and all uncalculated pieces: $\gamma_{4F\to H}^{(3,\mathrm{QED})}$, matched 2-loop UV/IR matching constants, and bosonic UV/IR split).
- Removed the underived `0.120` uncertainty completely.
- **Retained the published `0.000(200)` in the combined Standard Model total**, removing the unsupported `155.02(23)` and `36%` error-reduction claims.

---

## Additional Primary-Source Bug Fixes Caught During Revision

1. **Three-loop pole-to-$\overline{\mathrm{MS}}$ top mass (`hep-ph/9912391` Eq. (14)):** Previous `verify.py` used incorrect coefficients `10.91` and `107.1`, yielding $\bar m_t(\bar m_t) = 162.50\,\mathrm{GeV}$. Replaced with $N_L = 5$ coefficients $c_2 = 8.2363$, $c_3 = 73.431$ in $\alpha_s^{(5)}(\bar m_t)$, giving $\bar m_t(\bar m_t) = \mathbf{162.9718\,\mathrm{GeV}}$ (shifting central top Higgs Barr-Zee from `-1.3261` to `-1.3297`).
2. **Four-loop $\overline{\mathrm{MS}}$ $\Delta\rho$ coefficient (`hep-ph/0605201` Eq. (5)):** Previous `verify.py` used `-0.28`. Replaced with $\delta\rho_3^{\overline{\mathrm{MS}}} = -3.2866 + 1.6067 = \mathbf{-1.6799}$, bringing OS (`+0.23862`) and $\overline{\mathrm{MS}}$ (`+0.23755` at 3L, `+0.24109` at 4L) into `0.001–0.0025` agreement (eliminating the previous artificial `0.014` discrepancy).
3. **Live 4D Euclidean Fock-Schwinger gluon-condensate integration:** Replaced the hardcoded 9-node table in `verify.py` with live 4D quadrature at 6 interior $u$ nodes (`u in [0.04, 9.0]`, PDE residual `1.17e-11`, max Ward residual `7.01e-5`), refining $\Delta a_\mu^{VVA,\langle G^2\rangle}[c]$ from `-0.00168(56)` to **`-0.00166(55)`**.
4. **Corrected bibliographic titles verified against opened arXiv TeX sources:** Fixed previously paraphrased titles for `hep-ph/0604205`, `2305.06231`, `2410.11946`, and `2411.08098`, and added primary citations for the 3/4-loop $\Delta\rho$ and pole-to-$\overline{\mathrm{MS}}$ formulas (`hep-ph/9406363`, `hep-ph/9502291`, `hep-ph/9912391`, `hep-ph/0504055`, `hep-ph/0605201`, `hep-ph/0606232`).

---

## Old-vs-New Numerical Comparison (units of $10^{-11}$)

| Quantity | Published (`2503.04883` / WP25) | Previous Submission (`#12940`) | Revised Submission | Key Reason for Change |
|---|---:|---:|---:|---|
| 1-loop EW $a_\mu^{\mathrm{EW}(1)}$ | $+194.790(10)$ | $+194.790(10)$ | $+194.790(10)$ | Unchanged |
| 2-loop bosonic $a_{\mu;\mathrm{bos}}^{\mathrm{EW}(2)}$ | $-19.962(3)$ | $-19.962(3)$ | $-19.962(3)$ | Unchanged |
| Higgs Barr-Zee ($t+b+c+\tau$) | $-1.500(2)$ | $-1.341(10)$ | **$-1.344(28)$** | Live `amp.m` + exact 3L $\bar m_t(\bar m_t)=162.97\,\mathrm{GeV}$; $\pm 0.028$ covers full 13-entry scheme/scale table |
| 2-loop VVA $[u, d, e]$ | $-2.080(30)$ | $-2.080(30)$ | $-2.080(30)$ | Unchanged |
| Charm VVA shift (vs $M_c=1.48$ LO) | $+0.480(240)$ | $+0.802(106)$ | **$+0.802(201)$** | Derived multi-scheme (`0.136`) $\oplus$ unshrunk NNLO (`0.123`) $\oplus$ low-$Q^2$ (`0.081`) $\oplus$ param (`0.016`) |
| Strange VVA shift (vs `2503`) | $0.000(140)$ | $-0.249(96)$ | **$-0.249(90)$** | Derived 7- & 9-model suite spans (`0.037_L`, `0.034_T`) $\oplus$ widened MC (`0.059_L`, `0.045_T`) |
| **Combined 2-loop VVA $[c, s, \mu]$** | **$-4.140(280)$** | **$-4.065(143)$** | **$-4.065(221)$** | **$-21.2\%$ vs `2503.04883` with zero hand-set error terms** |
| 2-loop VVA $[t, b, \tau]$ | $-8.120(10)$ | $-8.120(10)$ | $-8.120(10)$ | Unchanged |
| Top $\Delta\rho + t_3$ QCD shift | $0.000$ | $+0.239(15)$ | **$+0.239(14)$** | Fixed 4L $\overline{\mathrm{MS}}$ `-1.6799` & $\bar m_t$: OS `+0.2386` vs $\overline{\mathrm{MS}}$ `+0.2376/+0.2411` |
| Non-$\Delta\rho$ top $\mathcal{O}(\alpha_s m_t^0)$ err | $0.000$ | $\pm 0.080$ | **$\pm 0.128$** | Derived from mass-scheme (`0.069`) $\oplus$ $C_F\frac{\alpha_s}{\pi}\lvert t_{\mathrm{non}\rho}\rvert$ (`0.107`) |
| **Fermionic rest no $H$ (+QCD)** | **$-4.580(100)$** | **$-4.341(129)$** | **$-4.341(163)$** | Derived $\Delta\rho$ + non-$\Delta\rho$ top QCD errors |
| **3-loop pure-EW** | **$0.000(200)$** | **$+0.140(120)$** | **$0.000(200)$** | **Published value retained; Pillar 4 kept separate as partial diagnostic (`+0.140` $\overline{\mathrm{MS}}$ / `+0.104` HV)** |
| **Total $a_\mu^{\mathrm{EW}}$** | **$+154.408(360)$** | **$+155.020(230)$** | **$+154.877(342)$** | **$154.4(4) \to 154.9(3)\times 10^{-11}$ (`+0.469` shift, `-5.0%` total error)** |
