# Revision Round 2 Summary (`CHANGES.md`) for PC-003336 (Issue #11913)

This Revision Round 2 submission addresses both reviewer requests on issue `#11913` (`pc-intake:revision-2`, 2026-12-29), extends `verify.py` with Sections `4F` and `6E` to reproduce and verify every new calculation, and provides synchronized replacement text for live GitHub issue `#11913` (whose body still contained stale Round-0 text and mid-sentence truncations). All calculations and assertions pass cleanly under `python3 -W error verify.py` (exit code `0`, zero warnings, single-threaded BLAS pinned, runtime `~15–20 s`).

---

## Round 2 Request 1 — Anisotropic $A_u$ Degeneracy vs $B_{1u}, B_{2u}, B_{3u}$ in Paramagnetic $\mathrm{UCoGe}$ ($P > P_c$)

> *Reviewer request:* "1. Please revise the claim (Result 4 and 'Comparison with known results') that the kappa_a, kappa_b, kappa_c triad separates A_u, B1u, B2u and B3u: A_u with d = (c_a k_a, c_b k_b, c_c k_c) and unequal coefficients is allowed, and with your solver (two bands, c = 0, RRR = 150) coefficients (1, 0.1, 1) give (0.0065, 0.0264, 0.0065), close to your B2u_pt (0.0066, 0.0290, 0.0066). At c_b = 0 its |d|^2 equals that of B2u_pt, so please either state the restriction under which separation holds or withdraw the claim."

### What was wrong previously
- In Round 1, `SOLUTION.md` (Result 4, Verification Sec. 4E, and `## Comparison with known results`) treated paramagnetic $A_u$ only in its isotropic limit (`Au_full` $\equiv$ `BW_full`, $|c_a| = |c_b| = |c_c|$) or full zone-face nodal limit (`Au_zf_all`), and claimed without qualification that the 3-axis $(\kappa_a, \kappa_b, \kappa_c)$ triad separates all four $D_{2h}$ odd-parity irreps ($A_u, B_{1u}, B_{2u}, B_{3u}$).
- In orthorhombic $Pnma1'$ ($D_{2h}$), $A_u$ permits three independent real coefficients $\mathbf{d}_{A_u} = (c_a\hat{k}_a, c_b\hat{k}_b, c_c\hat{k}_c)$ (Daido, Yoshida, & Yanase `1803.07786`, Table I), whose squared gap $|\mathbf{d}_{A_u}|^2 = c_a^2\hat{k}_a^2 + c_b^2\hat{k}_b^2 + c_c^2\hat{k}_c^2$ reduces **identically** to $|\mathbf{d}_{B_{2u,\mathrm{pt}}}|^2$ at $c_b = 0$, to $|\mathbf{d}_{B_{1u,\mathrm{pt}}}|^2$ at $c_c = 0$, to $|\mathbf{d}_{B_{3u,\mathrm{pt}}}|^2$ at $c_a = 0$, and to $|\mathbf{d}_{B_{\mathrm{polar}}}|^2$ when two coefficients vanish.

### Revisions made (`SOLUTION.md` Result 4, Which open part, Derivation Secs. 1, 4, 5, Verification Sec. 4F, Comparison; `verify.py` Sec. 4F)
1. **Explicit withdrawal of the unrestricted 4-irrep separation claim:** Removed every unqualified claim that $(\kappa_a, \kappa_b, \kappa_c)$ separates all four irreps $(A_u, B_{1u}, B_{2u}, B_{3u})$.
2. **Exact reproduction of the reviewer's benchmark and full $(\eta, \mathrm{RRR}, c)$ analysis (`verify.py` Sec. 4F):**
   - **2-band PM $\mathrm{UCoGe}$, $c = 0$, $\mathrm{RRR} = 150$:**
     - `Au(1, 0.1, 1)` gives $(\kappa_a, \kappa_b, \kappa_c)/\kappa_N = (\mathbf{0.0065}, \mathbf{0.0264}, \mathbf{0.0065})$ (exact `0.00651, 0.02639, 0.00651`; $\kappa_b/\kappa_a = 4.054$), within $0.8\%$ in $\kappa_a, \kappa_c$ and $9.0\%$ in $\kappa_b$ ($8.3\%$ in $\kappa_b/\kappa_a$) of `B2u_pt`'s $(\mathbf{0.0066}, \mathbf{0.0290}, \mathbf{0.0066})$ (`0.00656, 0.02901, 0.00656`; $\kappa_b/\kappa_a = 4.419$).
     - At $\eta = c_b/c_a = 0.05$: `(0.0066, 0.0282, 0.0066)` ($\kappa_b/\kappa_a = 4.312$, within $2.4\%$); at $\eta = 0.00$: exact identity with `B2u_pt` verified to $< 10^{-12}$.
     - Triaxial `Au(0.5, 0.1, 1.0)` gives `(0.0126, 0.0300, 0.0054)` ($\kappa_b/\kappa_a = 2.382$), mimicking `B2u_pt(0.5)` `(0.0128, 0.0347, 0.0055)` ($\kappa_b/\kappa_a = 2.706$); two-small-component `Au(0.05, 0.05, 1)` gives `(0.0591, 0.0591, 0.0064)` vs `B_polar` `(0.0671, 0.0671, 0.0065)` (`Au(0.01, 0.01, 1)` gives `(0.0667, 0.0667, 0.0065)` at $c=0$ and `(0.0535, 0.0535, 0.0023)` at $c=0.5$).
   - **Closed-form inverse-gap average and non-unitary $c > 0$ collapse:** Derived $\langle|\varphi|^{-1}\rangle_{A_u(1,\eta,1)} = \sqrt{\frac{2+\eta^2}{3}}\frac{\arcsin\sqrt{1-\eta^2}}{\sqrt{1-\eta^2}}$, interpolating continuously from $1.0000$ ($\eta=1$) through $1.2098$ ($\eta=0.1$) to $\pi/\sqrt{6} = 1.2825$ ($\eta=0$). Correspondingly, $\Gamma_{\mathrm{gapless}}/\Gamma_{Nc}$ for `Au(1, 0.1, 1)` is $\{0.0863, 0.2619, 0.5382, 0.7302, 0.8264\}$ at $c = \{0.25, 0.5, 1.0, 2.0, \infty\}$ (close to `B2u_pt`'s $\{0.0815, 0.2490, 0.5174, 0.7087, 0.8066\}$); at $\mathrm{RRR}=150$, `Au(1, 0.1, 1)` stays within $10\%$ of `B2u_pt` at $c = 0.25$ (`0.00416, 0.01980, 0.00416` vs `0.00423, 0.02201, 0.00423`), and **both** collapse strictly to `(0, 0, 0)` at $c = 0.50$.
3. **Exact scope and explicit restriction under which separation holds:**
   - **Scope among $B_{1u}, B_{2u}, B_{3u}$ and ZF-line-node states:** The 3-axis $(\kappa_a, \kappa_b, \kappa_c)$ triad + RRR scaling + $c > 0$ collapse cleanly separates the nonsymmorphic ZF-line-node irreps (`B1u_hyb`, `B2u_hyb`, `B3u_hyb`, `Au_zf_all`) from each other and from the Blount point-node irreps ($B_{1u,\mathrm{pt}}, B_{2u,\mathrm{pt}}, B_{3u,\mathrm{pt}}$), and distinguishes $B_{1u,\mathrm{pt}}, B_{2u,\mathrm{pt}}, B_{3u,\mathrm{pt}}$ by their unique axis of maximal $\kappa_i/\kappa_{i,N}$.
   - **Restricted $A_u$ separation:** Separating nodeless $A_u$ from $B_{1u,\mathrm{pt}}, B_{2u,\mathrm{pt}}, B_{3u,\mathrm{pt}}$ (and two-small-component `Au(eta, eta, 1)` from `B_polar` at fixed finite RRR) requires an explicit prior lower bound on $\eta \equiv \min(|c_a|,|c_b|,|c_c|)/\max(|c_a|,|c_b|,|c_c|)$: for $\ge 2\times$ separation in $\kappa_b/\kappa_a$ from `B2u_pt` (2-band, $c=0$), $\eta > \eta_{50}(\mathrm{RRR}) = \mathbf{0.427}$ ($\mathrm{RRR}=150$), $\mathbf{0.218}$ ($500$), $\mathbf{0.153}$ ($1000$), and $\mathbf{0.108}$ ($2000$), whereas for $\eta \le \eta_{90}(\mathrm{RRR}) = \mathbf{0.112, 0.058, 0.040, 0.028}$, $A_u$ lies within $10\%$ of `B2u_pt` in $\kappa_b/\kappa_a$. Without such a bound, separating general $A_u$ ($c_{\min} \to 0$) from $B_{iu,\mathrm{pt}}$ is impossible via bulk $(\kappa_a, \kappa_b, \kappa_c)$ and requires probes sensitive to spin-momentum locking or glide-protected topological surface states (Daido et al. `1803.07786`).

---

## Round 2 Request 2 — Correction of $\mathrm{URhGe}$ Polar $C(\theta_H)$ Separation Claim (`A_hyb(1)` vs `B_u`)

> *Reviewer request:* "2. Please correct the statement in Result 6 that C(theta) cannot separate A_hyb(1) from B_u in URhGe: your section 6C output gives polar contrasts of -5.3% against -21.6% (constant b) and -18.2% against -33.7% (fixed H), which share a sign but differ by factors of about 4 and 2. Either limit the claim or show which uncertainty or parameter range makes the two overlap."

### What was wrong previously
- In Round 1, `SOLUTION.md` Result 6 lumped $\mathrm{URhGe}$ together with FM $\mathrm{UCoGe}$ and claimed without qualification that *"neither polar nor azimuthal $C(\theta_H, \phi_H)$ separates nonsymmorphic $A_{\mathrm{hyb}}(1)$ from $B_u$,"* despite our own Section 6C output showing $-5.3\%$ vs $-21.6\%$ ($4.05\times$, constant $b$) and $-18.2\%$ vs $-33.7\%$ ($1.85\times$, fixed $H$) in $\mathrm{URhGe}$.

### Revisions made (`SOLUTION.md` Result 6, Which open part, Derivation Sec. 6, Verification Sec. 6E, Comparison; `verify.py` Sec. 6E)
1. **Separated FM $\mathrm{UCoGe}$ from $\mathrm{URhGe}$ and restricted the qualitative claim:**
   - In **FM $\mathrm{UCoGe}$** (2-band, fixed $H=0.20\ \mathrm{T}$, $H_{c2}^{ab}/H_{c2}^c = 20$), all symmetries genuinely collapse onto nearly identical negative polar contrasts (`A_iso` $-43.0\%$, `A_hyb(1)` $-43.3\%$, `B_polar` $-44.8\%$).
   - In **$\mathrm{URhGe}$**, we explicitly restrict the unconditional failure to **azimuthal $ab$-plane $C(\phi_H)$** ($0.0000$ for axisymmetric states) and **sign-only polar $C(\theta_H)$** (both `A_hyb(1)` and `B_polar` are negative across all $(c, \mathrm{RRR}, H, \Gamma_H)$).
   - We state plainly that at **fixed known baseline single-band parameters** ($\mathrm{RRR}=120, c=0, b_0=0.091$), `A_hyb(1)` and `B_polar` differ substantially in amplitude: **$-5.3\%$ vs $-21.6\%$ ($4.05\times$)** at constant $b$ and **$-18.2\%$ vs $-33.7\%$ ($1.85\times$)** at fixed $H$ ($\Gamma_H = 3.0$; or **$-18.9\%$ vs $-33.2\%$ [$1.76\times$]** with vector $\mathbf{B}_{\mathrm{tot}} = \mathbf{B}_{\mathrm{int}} + \mu_0\mathbf{H}_{\mathrm{ext}}$ at $H = 0.20\ \mathrm{T}$ plus the $+6.2\%$ normal-state Maxwell Ising shift), retaining $2.38\times\text{--}4.05\times$ (constant $b$) and $1.23\times\text{--}1.85\times$ (fixed $H$) at any fixed $c \in [0, 5]$, and $5.1\times\text{--}6.4\times$ (constant $b$) / $2.9\times\text{--}3.0\times$ (fixed $H$) when a constant non-SC background $f_{\mathrm{bg}}$ is fixed to match $\gamma_0/\gamma_N = 0.50$.
2. **Explicit quantitative parameter/uncertainty ranges that cause overlap (`verify.py` Sec. 6E):**
   - **Unknown scattering phase shift $c = \cot\delta_0 \in [0, 5]$ (single-band, $\mathrm{RRR}=120, b_0=0.091$):** `A_hyb(1)` spans $-5.3\%$ to $-24.3\%$ (constant $b$) and $-18.2\%$ to $-75.5\%$ (fixed $H$), overlapping `B_polar` ($-21.6\%$ to $-58.4\%$ constant $b$; $-33.7\%$ to $-99.0\%$ fixed $H$) — with **exact overlap** against unitary `B_polar` at **$c = 0.678$** (constant $b$, $-21.6\%$) and **$c = 0.220$** (fixed $H$, $-33.7\%$).
   - **Two-band gap hierarchy matching $\gamma_0/\gamma_N \gtrsim 0.50$ dynamically ($w_2 = 0.35\text{--}0.50, \Delta_2/\Delta_1 = 0.25\text{--}0.35, c=0$):** Collapses fixed-$H$ ($\Gamma_H=3$) contrasts together to **$-35.9\%$ vs $-38.3\%$ ($1.07\times$)** down to **$-43.4\%$ vs $-43.9\%$ ($1.01\times$)**, while constant-$b$ maintains a $4.62\times\text{--}4.86\times$ amplitude ratio ($-1.9\%$ vs $-8.8\%$ down to $-1.4\%$ vs $-7.0\%$).
   - **Jointly unconstrained $(c, f_{\mathrm{bg}})$ background ($f_{\mathrm{bg}} \in [0.15, 0.35]$):** Intermediate-scattering `A_hyb(1)` ($c=1.5$: $-11.6\%$ to $-5.7\%$ const-$b$, $-32.8\%$ to $-15.2\%$ fixed-$H$) directly overlaps unitary `B_polar` ($-14.7\%$ to $-8.8\%$ const-$b$, $-22.5\%$ to $-13.4\%$ fixed-$H$).
   - **Revised conclusion:** Quantitative constant-$b$ $C(\theta_H)$ in $\mathrm{URhGe}$ *can* distinguish `A_hyb(1)` from `B_polar` in amplitude **only if** $c$, the ungapped/two-band weight, and the normal-state FM Ising background are independently constrained and $T \lesssim 0.2\,T_{\mathrm{SC}} \approx 50\ \mathrm{mK}$ avoids Vorontsov–Vekhter finite-$T$ inversion.

---

## Audit of Live Issue `#11913` & Updated GitHub Issue Text

An audit of the live issue `#11913` body revealed stale Round-0 text in `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Sources used` (including an obsolete Round-0 arXiv title warning for `1311.5468`), as well as mid-sentence truncations in `### Earlier submissions this builds on`, `### Result`, and `### Sources used`. The complete synchronized issue sections below match `SOLUTION.md` verbatim.

### Which open part does this address?

Problem PC-3336 asks (i) which symmetry ($A_u$ vs $B_u$) and nodal geometry the superconducting gap exhibits in $\mathrm{UGe_2}$ (specifying pressure and magnetic phase), $\mathrm{URhGe}$, and $\mathrm{UCoGe}$ as $H \to 0$, and (ii) whether a gap-sensitive measurement accounting for spontaneous vortices and disorder distinguishes the $A$ and $B$ candidates. Existing experimental datasets do not uniquely assign $A_u$ versus $B_u$ in any of the three compounds without new directional measurements. This work resolves the theoretical modeling and data-decomposition portion of the open problem by:
- proving the $C_{2z}$ Volovik-Suppression Theorem and the General Odd-Parity Gaplessness Threshold Theorem for nodeless (including general anisotropic $A_u$) and linear point-node states;
- demonstrating quantitatively how SIVs, SCTMA disorder, two-band pairing, nonsymmorphic zone-boundary nodes, $H_{c2}(\theta_H)$ anisotropy, and the normal-state FM Maxwell Ising term constrain existing $C/T$, NQR $1/T_1$, 5-crystal $\mathrm{UCoGe}$ $\kappa/T$, FMR spin-pumping, and field-angle-resolved $C(\theta_H, \phi_H)$ measurements (including the exact conditions under which $\mathrm{URhGe}$ polar $C(\theta_H)$ amplitudes separate versus overlap);
- mapping the exact sensitivity of vortex-state thermal transport to $\Gamma_v = \alpha_v E_{D0}/\pi$ ($\alpha_v \in [0, 2]$) and microscopic BPT Andreev scattering across all three materials; and
- establishing falsifiable, vortex-model-robust directional thermal-conductivity protocols in pure FM1 $\mathrm{UGe_2}$ ($1.30\ \mathrm{GPa}$, $\mathrm{RRR}=600$, $r_a$), ambient $\mathrm{URhGe}$ ($\mathrm{RRR}=120$, in-plane $r_{ba}$), and SIV-free paramagnetic $\mathrm{UCoGe}$ ($P > P_c$, $\mathrm{RRR} \ge 150$, full 3-axis $(\kappa_a, \kappa_b, \kappa_c)$ triad — explicitly delimiting its separation among the $B_{1u}, B_{2u}, B_{3u}$ / ZF-line-node irreps and its exact anisotropy restriction $\eta > \eta_{50}(\mathrm{RRR})$ for separating nodeless $A_u$ from $B_{1u,\mathrm{pt}}, B_{2u,\mathrm{pt}}, B_{3u,\mathrm{pt}}$).

### Earlier submissions this builds on

A GitHub search across `OpenRSI-Foundation/physics-commons` confirmed **1 prior issue** (`#11913`), which is the earlier version of this submission revised here in Revision Round 2 (following Revision Round 1). Compared with the published literature:
- **Versus Aoki, Ishida, & Flouquet (`1901.00684`, Sec. 6.2 & Fig. 8) and Tateiwa et al. (2004):** Coupled SIV + SCTMA bounds homogeneous single-band $n_{\mathrm{res}} \le 0.486$ at $P_x$ in $\mathrm{UGe_2}$, excludes single-band $A_{\mathrm{iso}}$ ($\le 0.243$) vs $0.50$ in $\mathrm{URhGe}$, and shows Band-2 SIV amplification ($b_{2,0}=0.20$) is needed in $\mathrm{UCoGe}$ (while still missing three of five Taupin crystals at $\alpha_v=1$).
- **Versus Mineev (`1605.07319`) and Kusunose & Kimoto (`1305.6835`):** The $C_{2z}$ Volovik-Suppression Theorem shows clean easy-axis point-node SIV DOS is purely $O(b)$, without the $3.5\times$–$60\times$ spatially averaged BPT overestimate.
- **Versus Taupin et al. (`1410.8361`), Nomoto & Ikeda (`1610.04679`), and Daido, Yoshida, & Yanase (`1803.07786`):** High-RRR ambient FM $\mathrm{UCoGe}$ and $\mathrm{URhGe}$ $c/a$ ratios reverse sign across $\alpha_v \in [0, 1]$, whereas SIV-free paramagnetic $\mathrm{UCoGe}$ ($P > P_c$, $\Gamma_v \equiv 0$) 3-axis $(\kappa_a, \kappa_b, \kappa_c)$ + RRR scaling + $c > 0$ collapse cleanly separates the $B_{1u}, B_{2u}, B_{3u}$ and ZF-line-node irreps, while separating nodeless $A_u$ from $B_{iu,\mathrm{pt}}$ only under $\eta > \eta_{50}(\mathrm{RRR})$ ($0.427$ at $\mathrm{RRR}=150$ to $0.108$ at $\mathrm{RRR}=2000$).
- **Versus Funaki, Yamakage, & Matsuo (`2301.11027`) and Nakamura et al. (`2207.07266`):** Quantifies the FMR spin-pumping obstruction (nonsymmorphic line nodes + Ohmic floor $\alpha \in [0.82, 1.12]$) and 3D $C(\theta_H, \phi_H)$ across all three compounds, including FM $\mathrm{UCoGe}$ fixed-$H$ collapse ($-43.0\%$ to $-44.8\%$), $\mathrm{URhGe}$ sign-only failure vs conditional constant-$b$ amplitude separation ($4.05\times$ at baseline vs exact phase-shift overlap at $c=0.678$ const-$b$ / $c=0.220$ fixed-$H$ and 2-band fixed-$H$ collapse to $1.01\times\text{--}1.07\times$), and the normal-state FM Maxwell Ising term ($-15.7\%$ / $-6.2\%$ / $-3.9\%$).

### Result

*(Use the full `## Result` section of `SOLUTION.md` verbatim — Results 1 through 6, untruncated.)*

### Claim

partial result

### Sources used

*(Use the full 31-entry `## Sources` list of `SOLUTION.md` verbatim, with all arXiv titles verified and no stale discrepancy notice.)*
