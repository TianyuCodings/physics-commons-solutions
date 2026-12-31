# Revision Summary (`CHANGES.md`) for PC-004489 (Issue #14956)

This document lists each reviewer request on Physics Commons issue `#14956` and details the exact revisions made to `SOLUTION.md` and `verify.py`, including old vs. new claims and numbers.

---

## Reviewer Request 1

> "1. Please revise SOLUTION.md (Result and 'Comparison with known results'): the O(a_dd a^3 ln) coefficient equals the one in Physics Commons issue #14005 and follows from the three-body logarithm of Wang and Tan (arXiv:2103.13869, Eqs. (33)-(36)). Please cite both, update the line saying no earlier submission exists, and present as yours only what goes beyond them."

### Exact changes made
1. **Downloaded and verified both sources directly:**
   - Read Wang & Tan, *Phys. Rev. A* **103**, 063315 (2021) (`arXiv:2103.13869v2`, Eqs. (10)–(16), (33)–(36), (40)–(44)) and verified the equal-mass specialization at $(a_1, a_2, a_3) = (a, a, a_{\downarrow\downarrow})$ directly in Module 1 of `verify.py`.
   - Read Physics Commons issue `#14005` (F.-Y. Kuang, accepted 2026-12-30) and its repository files (`README.md`, `check.py`), confirming exact identity $-4\pi(32\pi - 16\sqrt{3}) = -64\pi(2\pi - \sqrt{3}) \approx -915.059885$.
2. **Updated citations and removed false statements across `SOLUTION.md`:**
   - Cited **Wang & Tan (`arXiv:2103.13869`, Eqs. (33)–(36))** and **Physics Commons issue `#14005`** explicitly in `Result`, `Which open part`, `Derivation` (Sec. 2.3), `Verification`, `Sources`, and `Comparison with known results`.
   - Removed the false line `"Prior Physics Commons submissions: None exist for PC-4489 as of 2026-12-29"` in `Comparison with known results` and the false line `"confirming zero earlier submissions for PC-4489"` in `Sources`.
3. **Separated prior work from genuinely new contributions:**
   - Credited Wang & Tan (2021) Eqs. (33)–(36) for all three vacuum three-body logarithmic coefficients ($a^4$, $a_{\downarrow\downarrow} a^3$, $a_{\downarrow\downarrow}^2 a^2$) and issue `#14005` for its conditional canonical application to $F_{\mathrm{odd}}$, sign-ambiguity remark, and two-density subtraction.
   - Presented as ours **only** what goes beyond both:
     - Exact fixed-$n_\uparrow$ canonical proof of the null theorems ($O(a^1) = 0$, $O(a_{\downarrow\downarrow}^0 a^3) = 0$) and the finite-density matching assumption left unproven in `#14005` (via our 2-loop master formula verified to $<2.3\times 10^{-16}$ on $\mathbb{Z}_5$ `max_ph = 4`);
     - Exact finite IR-to-UV matching constant $C_{3,\mathrm{fin}} = +10.527079 + 3.137889 = +13.664968$ (under sharp hyperspherical cutoff $K \le \Lambda$, before adding $D_{\uparrow\downarrow\downarrow}$);
     - Zero-range vs finite-range order-of-limits analysis (`1UU1` exact coefficient $-27.608809$);
     - Exact universal $a_{\downarrow\downarrow}$-independent $O(a^5)$ constant $C_5 = C_5^{(\mathrm{BF})} + C_5^{(H_3)} = -2.014558 - 1.804612 = -3.819170$ (triangle cross-check $-3.819213$, $|\Delta| = 4.29\times 10^{-5}$; $47.25\%$ from $\hat{H}_{\uparrow\uparrow}^{(3)}$ required by the compressibility Ward identity $\chi_3(0,0,0) = 0$);
     - Controlled perturbative crossover branch asymmetry theorem for $\gamma \ll 1, a_{\downarrow\downarrow}/\xi \ll 1$: $(|a_c^-| - a_c^+)/a_c^{\mathrm{Bog}} \simeq \frac{3\pi |C_5|}{8\sqrt{2}} a_c^{\mathrm{Bog}}/\xi = 3.1815\,a_c^{\mathrm{Bog}}/\xi$;
     - Single-polaron $O(a^3)$ cubic-bath contributions $B_{H_3}(1) = +4/3$ (now directly verified numerically in `verify.py` Module 4D as `+1.333188`, with precise Wu-1959 wording distinguishing the $a_{\uparrow\uparrow} a^3$ term $2 - \sqrt{3}/\pi$ from the full $a = a_{\uparrow\uparrow}$ sum $4 - 3\sqrt{3}/\pi$) and $D_{H_3}(1) = +0.366256$;
     - Complete microscopic resolution of Part 2 (exact cancellation and $O(\gamma)$ suppression of global condensate-depletion PSF with exact $\Delta N_{\mathrm{ex}} = \frac{\sqrt{2}}{3\pi}\frac{a^2}{a_{\uparrow\uparrow}\xi} = \frac{1}{2}(1-Z)^{(2)}$, identification of local bath-saturation PSF via $\chi_3^{\mathrm{GP}}$, and $a_{\downarrow\downarrow}$-variation / $n_\uparrow$-scaling diagnostics);
     - Exact $1\uparrow + 2\downarrow$ Efimov exponents ($s_0^{(2)} = 0.41369733$, $s_0^{(3)} = 1.00623783$) and universal cutoff calibration ($\kappa_*/\Lambda_3 = 0.00233048$).
4. **Added direct programmatic checks in `verify.py`:**
   - Module 1 now directly evaluates Wang & Tan Eqs. (33)–(36) for $(a, a, a_{\downarrow\downarrow})$ and $(a, a, a_{\uparrow\uparrow})$ and asserts exact agreement (`< 1e-11`) with all three 81-sequence RSPT coefficients and issue `#14005`'s coefficient $64\pi(2\pi - \sqrt{3})$.
   - Module 4D now directly verifies $B_{H_3}(1) = +4/3$ by UV shell integration (`+1.333188`), and Module 4E verifies the controlled perturbative crossover asymmetry theorem.

---

## Reviewer Request 2

> "2. Please either derive the interpolating factors in Part 3 (cut_b, cut2 and the z_i factors of compute_S5 in verify.py) with an error estimate, or present Part 3 as an uncontrolled model estimate and drop 'controlled' and the claim that this part is resolved. For example, replacing 1/(1+e+w) by 1/(1+(e+w)/4) in cut_b and cut2 keeps the printed weak-coupling coefficients but changes F(1/a=0)/g_dd at gamma=0.10, a_dd/xi=0.5 from +0.126 to +0.004."

### Honest assessment and exact changes made
We audited `cut_b`, `cut2`, and `z_i` in `compute_S5` (as well as replacing `Gd_b` and `Gp2` with the self-consistent $T$-matrix propagator $G_T$, and varying the effective-range parameters $c_{r_e}$ and $c_{r_e,\downarrow\downarrow}$). Because `cut_b`, `cut2`, and `z_i` are phenomenological interpolating switches that **cannot be derived with a controlled error estimate** at strong coupling/unitarity — and because at unitarity ($1/a = 0$, $1 - Z \approx 0.40$–$0.46$) no small parameter controls neglected multi-phonon, vertex-correction, or four-body diagrams — we adopted the reviewer's second option cleanly and completely:

1. **Narrowed `## Claim` and `## Which open part`:**
   - Changed `## Claim` from `full solution` to **`partial result`**.
   - Removed the claim that Part 3 is resolved and removed every occurrence of `"controlled"` referring to Part 3.
   - Presented Part 3 explicitly as **(a) exact few-body inputs** ($s_0^{(2)}$, $s_0^{(3)}$, $\kappa_*/\Lambda_3$) plus the **controlled perturbative crossover asymmetry theorem** ($a_{\downarrow\downarrow}/\xi \ll 1$), and **(b) an uncontrolled phenomenological strong-coupling interpolation model estimate** with full quantitative regulator-sensitivity bands.
2. **Withdrew the non-robust unitary repulsion claim:**
   - Explicitly reproduced the reviewer's check and expanded it in `verify.py` Module 6C and `SOLUTION.md` (Result item 3, Sec. 4.3, Verification):
     - Weak-coupling coefficients ($O(g_{\downarrow\downarrow} a^2)$, $O(a^4)$, $O(a^5)$) are verified invariant across all tested regulator variants (`c_b, c_2, c_z` $\in \{0.25, 1, 4\}$ and `G_T + z_i = Z`).
     - At $\gamma = 0.10, a_{\downarrow\downarrow}/\xi = 0.50, 1/a = 0$:
       - Baseline `(c_b=1, c_z=1)`: $F(1/a = 0)/g_{\downarrow\downarrow} = +0.1263$
       - Reviewer test `(c_b=4, c_2=4, c_z=1)`: $F(1/a = 0)/g_{\downarrow\downarrow} = +0.0043$ (exact reproduction of `+0.126` $\to$ `+0.004`)
       - Factor-of-4 scale band `(c_b, c_z) in [0.25, 4]^2`: **$[-0.1379, +0.4559]$** (sign reverses!)
       - Self-consistent $G_T$ (removing `cut_b` entirely), $z_i \in [Z, 1]$: **$[-0.1978, +0.6279]$** (still reverses sign!)
       - Bare-to-quasiparticle extreme envelope: **$[-0.4003, +1.2499]$**
       - Ch4 effective-range sensitivity ($c_{r_e,\downarrow\downarrow} \in [0.5, 4.0]$): $\Delta F_{\mathrm{3bd}}/g_{\downarrow\downarrow} \in [-0.7130, -0.3806]$.
   - Replaced the old assertion `assert F_uni_g010_050 > 0.0` (which treated the positive baseline sign as a verified result) with explicit assertions verifying `+0.1263`, `+0.0043`, and `min(band_4x) < 0.0 < max(band_4x)` (and `F_tm_zZ < 0.0 < F_tm_z1`), proving that the unitary sign at this parameter point is not established by the model.
3. **Added explicit sensitivity bands to model crossover loci and repulsive branch:**
   - Added factor-of-4 scale bands `[c_b, c_2, c_z in (0.25, 4)]` to all crossover loci in `verify.py` Module 6D and `SOLUTION.md`, plus repulsive-branch sensitivity at $a/\xi = +0.20, \gamma = 0.05, a_{\downarrow\downarrow}/\xi = 0.10$ (`base = -5.8090`, `rev(4,4,1) = -5.5986`, `Tmat = -5.6909`, extreme envelope `[-7.7000, -4.9141]`).

---

## Old vs. New Key Claims and Numbers

| Item | Previous submission (`#14956`) | Revised submission |
|---|---|---|
| `## Claim` | `full solution` | `partial result` (Parts 1 & 2 resolved; Part 3 open) |
| Prior Physics Commons submissions | Claimed `"None exist for PC-4489"` | Explicitly cites accepted issue `#14005` (F.-Y. Kuang) & Wang & Tan (`arXiv:2103.13869`, Eqs. (33)–(36)) |
| $O(a_{\downarrow\downarrow} a^3 \ln)$ coefficient | Claimed as newly discovered | Credited to Wang & Tan Eqs. (33)–(36) and issue `#14005`; new claims restricted to fixed-$n_\uparrow$ proof, $C_{3,\mathrm{fin}} = +13.6650$, and zero-range `1UU1` analysis |
| $C_5$ (printed `verify.py` match) | Quoted `-3.819178` in Result vs `-3.819170` in `verify.py` | Consistently reports hyperspherical `-3.819170` (`BF = -2.014558`, `H3 = -1.804612`) and triangle cross-check `-3.819213` (`|diff| = 4.29e-5`) |
| Single-polaron $B_{H_3}(1) = +4/3$ | Printed analytically only; loosely equated $2 - \sqrt{3}/\pi$ to Wu (1959) | Directly verified by UV shell integral (`+1.333188`); precisely distinguishes $a_{\uparrow\uparrow} a^3$ term $2 - \sqrt{3}/\pi$ from full $a = a_{\uparrow\uparrow}$ Wu sum $4 - 3\sqrt{3}/\pi$ |
| Controlled crossover asymmetry ($a_{\downarrow\downarrow}/\xi \ll 1$) | Not derived | New exact theorem: $(|a_c^-| - a_c^+)/a_c^{\mathrm{Bog}} \simeq 3.1815\,a_c^{\mathrm{Bog}}/\xi$ |
| Part 3 status | Claimed `"controlled"` and `"resolved"` | Presented honestly as an **uncontrolled phenomenological model estimate**; `"controlled"` and `"resolved"` dropped |
| $F(1/a = 0)/g_{\downarrow\downarrow}$ at $\gamma = 0.10, a_{\downarrow\downarrow}/\xi = 0.50$ | Claimed strictly repulsive (`+0.1263 > 0`) | Baseline `+0.1263`, reviewer test `+0.0043`, 4x band `[-0.1379, +0.4559]`, $G_T$ band `[-0.1978, +0.6279]`, extreme `[-0.4003, +1.2499]` — **repulsive survival claim withdrawn** |
| Crossover loci at $\gamma = 0.05$, $a_{\downarrow\downarrow}/\xi = 0.50$ | Point value only (`a_c^- = -1.2107`, ratio `6.48`) | Baseline `-1.2107` with 4x band `[-1.8629, -0.9801]` (ratio `6.48`, band `[5.24, 10.01]`) |
