# Revision Summary for PC-005918 (Issue #11956)

This revision directly addresses all three reviewer requests from the review comment on Issue #11956 (2026-12-29), plus additional resolution, verification, and source-hygiene improvements.

---

## Request 1: Reframe closure exponent as constant-dependent (including title), distinguish $\varepsilon_K/\varepsilon_T$ vs. $\varepsilon_K/\varepsilon_M$, map $(c_\theta, c_\perp)$ sensitivity, and rerun ablation at matched $c_\theta$

### What changed
1. **Title and framing (`SOLUTION.md` Title, Result, Which open part, Derivation Sec. 2, Comparison):**
   - Removed the previous title claim *"DNS of low-Pm fluctuation dynamo: eps_K/eps_M scales as Pm^0.30 in one regime"*.
   - New title in `SOLUTION.md` (and recommended revised GitHub issue title): **Anisotropic Joule-Cone Analysis and Two-Regime Closure of the Low-Pm Fluctuation Dynamo**.
   - Explicitly separated **parameter-free exact results** (Theorems 1, 2(a), 3, revised Theorem 4(2)) from **closure-dependent numerical results** (Module 3), stating explicitly that the sub-resistive flux decay rate $\sigma_J$ and resulting dissipation exponents are **results of the closure evaluated at chosen constants $(c_\theta, c_\perp)$, not parameter-free predictions**.
   - Reframed Module 3(e) (comparison with Brandenburg 2014 Run Y6, $0.659$ vs. $0.684$) honestly as a calibration check of the baseline pair $(c_\theta = 0.35, c_\perp = 2.0)$.

2. **Full $(c_\theta, c_\perp)$ sensitivity map and $\varepsilon_K/\varepsilon_T$ vs. $\varepsilon_K/\varepsilon_M$ distinction (`verify.py` Module 3(b) & `SOLUTION.md` Result / Verification):**
   - Previous submission reported only `f_K ~ Pm^0.302` at $(c_\theta=0.35, c_\perp=2.0)$ and conflated it in the title and Comparison section with `eps_K/eps_M ~ Pm^0.30`.
   - Revised `verify.py` Module 3(b) explicitly sweeps all five parameter pairs at $\eta = 10^{-5}$ ($\mathrm{Rm} \approx 8.5\times 10^4$), reporting **both** $f_K = \varepsilon_K/\varepsilon_T$ and $\varepsilon_K/\varepsilon_M$ over both $\mathrm{Pm} \in [0.002, 0.2]$ and $\mathrm{Pm} \in [10^{-4}, 10^{-2}]$, reproducing all reviewer rerun values:

   | $(c_\theta, c_\perp)$ | Old reported | New $f_K = \varepsilon_K/\varepsilon_T$ exp. ($\mathrm{Pm}\in[0.002,0.2]$) | New $\varepsilon_K/\varepsilon_M$ exp. ($\mathrm{Pm}\in[0.002,0.2]$) | New $f_K$ exp. ($[10^{-4},10^{-2}]$) | New $\varepsilon_K/\varepsilon_M$ exp. ($[10^{-4},10^{-2}]$) |
   |---|---|---:|---:|---:|---:|
   | $(0.175, 2.0)$ | *(not reported)* | **`0.188`** (reviewer: `0.19`) | **`0.242`** | `0.086` | `0.101` |
   | $(0.350, 2.0)$ | `0.302` (conflated w/ $\varepsilon_K/\varepsilon_M$) | **`0.302`** (reviewer: `0.30`) | **`0.360`** (reviewer: `~0.36`) | `0.178` | `0.192` |
   | $(0.700, 2.0)$ | *(not reported)* | **`0.634`** (reviewer: `0.63`) | **`0.684`** | `0.473` | `0.479` |
   | $(0.350, 1.0)$ | *(not reported)* | **`0.732`** (reviewer: `0.73`) | **`0.777`** | `0.476` | `0.480` |
   | $(0.350, 4.0)$ | *(not reported)* | **`0.152`** (reviewer: `0.15`) | **`0.210`** | `0.109` | `0.133` |

   - Added explicit physical explanation in Derivation Sec. 2 of why both $c_\theta$ (angular scattering rate $\Lambda_0 = c_\theta\gamma_{\text{nl}}$) and $c_\perp$ (inertial focusing slope $s_{\mu^2,\text{MHD}} = -0.28, -0.69, -0.91$, setting the cone width entering $k_\eta$) control the closure exponent, and why $k$-cascade advection of narrower lower-$k$ packets flattens the exponent at deeper $\mathrm{Pm} \in [10^{-4}, 10^{-2}]$.
   - Also extended Module 1's Sturm–Liouville verification to all three values $c_\theta \in \{0.175, 0.350, 0.700\}$, directly demonstrating $\Lambda_0/\gamma_{\text{nl}} = c_\theta$.

3. **Matched-$c_\theta$ ablation (`verify.py` Module 3(a) & `SOLUTION.md` Result / Verification):**
   - Previous `verify.py` erroneously ran `ANISO-noGS` at $c_\theta = 1.0$ while running `GS-ANISO` at $c_\theta = 0.35$ (giving `0.00203` vs. `0.07607` at $\mathrm{Pm}=10^{-3}$, and `0.00035` vs. `0.05480` at $\mathrm{Pm}=10^{-4}$).
   - Reran the entire Module 3(a) ablation at **matched $c_\theta = 0.35$** across `ISO`, `ANISO-noGS` ($c_\perp = 0$), and `GS-ANISO` ($c_\perp = 2.0$):
     - At $\mathrm{Pm} = 10^{-3}$: `ISO` $= 0.00111$, `ANISO-noGS` ($c_\theta=0.35$) $= \mathbf{0.00474}$ (reproducing reviewer's `0.0047`; $4.3\times$ `ISO`), `GS-ANISO` ($c_\theta=0.35, c_\perp=2.0$) $= \mathbf{0.07607}$ ($16.0\times$ `ANISO-noGS`, $68.5\times$ `ISO`).
     - At $\mathrm{Pm} = 10^{-4}$: `ISO` $= 0.00011$, `ANISO-noGS` ($c_\theta=0.35$) $= \mathbf{0.00214}$ ($19.4\times$ `ISO`), `GS-ANISO` ($c_\theta=0.35, c_\perp=2.0$) $= \mathbf{0.05480}$ ($25.6\times$ `ANISO-noGS`, $498\times$ `ISO`).

---

## Request 2: Withdraw/correct Theorem 4(2) and the factor-of-4 intermittency suppression

### What changed
1. **Withdrawn erroneous claims (`SOLUTION.md` Result, Derivation Sec. 4, Verification; `verify.py` Module 1):**
   - **Withdrew** the previous claim in Theorem 4(2) that ordinary first-order sub-resistive magnetic increments $\delta\bm{b}_r = \bm{b}(\bm{x}+\bm{r}) - \bm{b}(\bm{x})$ obey $\zeta_p^b = p + \zeta_p^u$ (old `verify.py` lines 177–188).
   - **Withdrew** the previous claim of an *"exact factor-of-4 relative-intermittency suppression"* ($2 - \zeta_6^b/\zeta_3^b = \frac{1}{4}(2 - \zeta_6^u/\zeta_3^u)$, `1.9444` vs. `1.7778`).
2. **Mathematically corrected Theorem 4(2) and new numerical verification (`SOLUTION.md` Derivation Sec. 4 & `verify.py` Module 1):**
   - Proved from the exact Parseval kernel $K_1(x) = 1 - \frac{\sin x}{x} = \frac{1}{6}x^2 + O(x^4)$ that for any steep sub-resistive magnetic spectrum $E_M(k) \propto k^{-s}$ with $s > 3$ (both Golitsyn $s = 11/3$ and strong-Joule $s = 3 + \sigma_J$), ordinary first-order increments at $\ell_\nu \ll r \ll \ell_\eta$ are UV-insensitive and dominated by smooth resistive-scale gradients ($\delta\bm{b}_r \simeq (\bm{r}\cdot\nabla)\bm{b}_{\le k_\eta}$), yielding **$\zeta_p^{(1),b} = p$** and scale-independent flatnesses $F_{2n}^{(1),b}(r) = O(1)$ (zero anomalous scaling).
   - Proved that isolating local sub-resistive Golitsyn fluctuations when $3 < s < 5$ requires either **second-order increments** $\delta^{(2)}\bm{b}_r = \bm{b}(\bm{x}+\bm{r}) - 2\bm{b}(\bm{x}) + \bm{b}(\bm{x}-\bm{r})$ (kernel $K_2(x) = 6 - 8\frac{\sin x}{x} + 2\frac{\sin 2x}{2x} = \frac{1}{5}x^4 + O(x^6)$) or **magnetic-gradient/current increments** $\delta(\nabla\bm{b})_r$ (order-$0$ Calderón–Zygmund relation to $\bm{u}$), giving $\zeta_p^{(2),b} = p + \zeta_p^u$ and $\zeta_p^{(\nabla b)} = \zeta_p^u$.
   - Proved that the linear shift $+p$ cancels identically from every scale-dependent flatness and hyperflatness ratio ($F_{2n}^{(2),b}(r) \propto F_{2n}^{(\nabla b)}(r) \propto r^{\zeta_{2n}^u - n\zeta_2^u} \propto F_{2n}^u(r)$), confirming **no factor-of-4 suppression of intermittency**.
   - Verified both results in `verify.py` Module 1 via:
     - Direct Parseval quadrature for $s \in \{3.5, 11/3, 4.0\}$: 1st-order $S_2^{(1)} \propto r^{1.9854, 1.9937, 1.9988}$ (smooth $r^2$) vs. 2nd-order $S_2^{(2)} \propto r^{2.4998, 2.6662, 2.9980}$ (local $r^{s-1}$).
     - Synthetic 8-realization intermittent Golitsyn ensemble ($E_u \propto k^{-1.64}$, $E_b \propto k^{-3.64}$): $\zeta_p^u = (0.374, 0.725, 1.047, 1.335, 1.813)$; ordinary 1st-order $\zeta_p^{(1),b} = (0.986, 1.969, 2.948, 3.924, 5.855) \to p$ with nearly flat $(F_4, F_6)$ slopes $(-0.013, -0.051)$; 2nd-order $\zeta_p^{(2),b} = (1.336, 2.646, 3.926, 5.174, 7.586) \approx p + \zeta_p^u$ and gradient $\zeta_p^{(\nabla b)} = (0.372, 0.721, 1.041, 1.328, 1.800) \approx \zeta_p^u$, both matching the velocity $(F_4, F_6)$ slopes $(-0.114, -0.361)$ to $(-0.117, -0.352)$ and $(-0.113, -0.362)$.

---

## Request 3: Resolve the 3D dynamo runs or stop using them as verification or as a measured exponent

### What changed
1. **Removed all under-resolved 3D fluctuation-dynamo runs (`verify.py` old Module 4B & `SOLUTION.md`):**
   - Resolving a supercritical nonhelical fluctuation dynamo down to $\mathrm{Pm} = 0.25$ ($\mathrm{Rm} \approx 75\text{--}87$, $k_\nu \approx 45$) with $k_{\max} = N/3 \ge 1.5\,k_\nu$ requires $N \gtrsim 192\text{--}256$, which is far outside a compact `<5 min` NumPy/SciPy verification script (and as the reviewer confirmed, even $64^3$ remained under-resolved, echoing McKay, Berera & Ho 2019's result that under-resolution biases $E_M/E_K$ and steepens $\varepsilon_K/\varepsilon_M$ vs. $\mathrm{Pm}$).
   - Following the reviewer's second option cleanly, **Module 4B (`36^3` 3D fluctuation-dynamo runs) has been completely removed** from `verify.py`, and **all claims and numbers derived from those under-resolved runs** (including $\varepsilon_K/\varepsilon_M \propto \mathrm{Pm}^{0.630}$, the $36^3$ stretching-rate/alignment/outer-fraction changes `2.11x`, `29%`, `3.7x`, $36^3$ `K_B`/`F_J`/`F_W`/`f_V` trends, and $36^3$ `T_u(k)` sign change) have been completely withdrawn from `SOLUTION.md`.
   - Theorem 3's exact identity $\alpha_{\text{str}}^{\text{sat}} = \frac{f_M}{\chi\sqrt{f_K}}\mathrm{Re}_\varepsilon^{-1/2}$ is instead verified directly via its exact instantaneous prerequisite $\varepsilon_K = 2\nu S_{\text{rms}}^2$ (to `5.21e-16` on our resolved $48^3$ QSMHD flow) and evaluated quantitatively on published high-resolution $512^3$ DNS tables of Brandenburg (2014) (`Y5`: `0.0430`, `Y6`: `0.0364`, both strictly resolved with $k_\nu, k_\eta < k_{\max}=256$; `Y7`: `0.0372` with $k_\nu=356 > 256$ explicitly flagged).

2. **Upgraded retained QSMHD DNS (Module 4, formerly Module 4A) from marginal $28^3$ to well-resolved $48^3$:**
   - Old Module 4A ($28^3$, $k_{\max} = 9$) had $k_\nu \le 8.7$ ($k_{\max}/k_\nu = 1.03$, marginal resolution), giving $f_K = 0.2716$ (uniform $\bm{B}_0$) vs. $0.0490$ (curved-field $k_z=0$ forbidden) at $\gamma_J = 20$.
   - New Module 4 runs at **$48^3$** ($k_{\max} = 16$, $\nu = 0.055$), achieving strictly well-resolved $k_\nu \in [4.28, 8.76]$ (**$k_{\max}/k_\nu \in [1.83, 3.74]$**, confirmed grid-converged from $32^3 \to 48^3$): at $\gamma_J = 20$, $f_K = \mathbf{0.1857}$ ($E_{k_z=0}/E = 0.811$, $E_{\parallel,\text{hi}}/E_{\text{hi}} = 0.906$) vs. $\mathbf{0.0497}$ ($3.74\times$ suppression, $E_{\parallel,\text{hi}}/E_{\text{hi}} = 0.553$).

---

## Additional Audit & Hygiene Improvements
- **Notational clarity for $\Lambda_J$:** Distinguished $\Lambda_{J,0} \equiv \chi\sqrt{\mathrm{Pm}\mathrm{Rm}} = \Lambda_J(0)$ from $\Lambda_J(\sigma_J) \equiv \mathrm{Pm}^{(2-\sigma_J)/(4+\sigma_J)}\chi\mathrm{Rm}^{1/2}$ in `verify.py` Module 3(c)–(d) and `SOLUTION.md`.
- **Sources hygiene:** Restricted `## Sources` strictly to the 15 arXiv sources directly downloaded and read during this revision; corrected the McKay, Berera & Ho (2019) journal article number/DOI typo (`Phys. Rev. E 99, 013101`, `10.1103/PhysRevE.99.013101`, previously miswritten as `043101`).
- **End-to-end verification:** Verified `cd /tmp && python3 -W error -u /workspace/submission/PC-005918/verify.py` exits `0` in **65.77 s wall / 64.44 s CPU** (stdlib + NumPy + SciPy only, zero network/file I/O, deterministic), and embedded its verbatim output in `SOLUTION.md`.
