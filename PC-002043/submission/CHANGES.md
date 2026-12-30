# Revision Changelog for PC-2043 (Issue #11690, Revision 1)

## Verbatim Reviewer Requests (Issue #11690, Comment #8168455378)

> 1. Please replace 'falsification' and 'excluded' for chiral E_g with what the thermal-transport numbers support at the disorder of Hassinger's 1.2 K crystal: your values R_ca = 0.270 and kappa_c0/kappa_cN = 0.0243 are about 1.2 and 1.6 sigma from 0.75 ± 0.40 and 0.15 ± 0.08, while your preferred B1g state (R_ca = 1.10–1.32) is 0.9–1.4 sigma away, and the very small clean-limit ratios apply to far weaker disorder than in the experiment (alternatively, show a stronger test, applied equally to all candidates).
> 2. Please compare Landaeta et al.'s spherical-sample data with a sphere calculation for your preferred state: running your own nonlocal_dlambda with geom='sphere3d' for the (320, 320, 160) micro-eV state gives n_eff of about 1.59, essentially the same as for horizontal nodes, not the flat-face 1.886 listed as a pass, so unless you compute an effect that restores agreement, please withdraw that pass, the flat-face argument against other candidates and the 'uniquely consistent' classification (the gap ratio of one half is also a chosen input).

---

## Summary of Fixes by Reviewer Request

### Response to Request 1 (Thermal Transport at Hassinger's $T_c = 1.20\text{ K}$ Disorder & Chiral $E_g$)

1. **Replaced `'falsification'` and `'excluded'` for chiral $E_g$ everywhere in `SOLUTION.md`:**
   - Strictly separated two distinct claims:
     - **What IS strictly refuted:** Suh et al. (2020)'s **BFS-rescue conjecture** (our closed-form Kubo kernel and 12-band BdG calculations prove BFSs alter $\kappa_{c0}/T$ by $<1\%$ at $\gamma=10\,\mu\text{eV}$ and $<0.2\%$ at Hassinger's $T_c=1.20\text{ K}$ disorder, and vanish as $\mathcal{O}((h/\Delta_{\max})^2)\sim 10^{-6}\text{–}10^{-4}$ in the clean limit).
     - **What Hassinger's $T_c=1.20\text{ K}$ crystal actually supports for impurity-broadened chiral $E_g$:** Upgraded Pillar 4B of `verify.py` from the earlier $\sqrt{1-x}$ approximation (which had only evaluated horizontal-node states) to **exact self-consistent zero-$T$ unitary BCS gap suppression** ($\Delta(\Gamma_N)/\Delta(0) = 0.95895$ at Suzuki #1 [$x=0.0574$], $0.80259$ at Hassinger $1.20\text{ K}$ [$x=0.2790$]) applied on an **identical equal footing across all 16 candidate states** on Bergemann + Tamai's experimental 3D FS (converged `128x128` mesh, asserting exact $|\sin(ck_z/2)| \equiv |\cos(ck_z)|$ $\kappa_{a0}$ agreement to $<0.1\%$).
   - Reported exact $z$-scores honestly for every candidate at Hassinger $T_c=1.20\text{ K}$ ($H=0$: $R_{ca}=0.75\pm 0.40$, $\kappa_{c0}/T=10\pm 5\,\mu\text{W K}^{-2}\text{cm}^{-1}$, $\kappa_{c0}/\kappa_{cN}=0.15\pm 0.08$):
     - Mirror $E_g$ $|\sin(ck_z/2)|$ ($277$ / $350\,\mu\text{eV}$): $R_{ca}=0.280$ ($-1.17\sigma$) / $0.234$ ($-1.29\sigma$), $\kappa_{c0}/\kappa_{cN}=0.0267$ ($-1.54\sigma$) / $0.0175$ ($-1.66\sigma$), $\kappa_{c0}/T=1.99$ ($-1.60\sigma$) / $1.31$ ($-1.74\sigma$).
     - Full 3D Suh OAST gap profiles mapped onto Bergemann's FS ($350\,\mu\text{eV}$, including exact BFS $h$): $R_{ca}=0.289/0.326$ ($-1.15/-1.06\sigma$, DFT) and $0.259/0.294$ ($-1.23/-1.14\sigma$, $E_g$-stab), $\kappa_{c0}/\kappa_{cN}=0.0483$ ($-1.27\sigma$) and $0.0375$ ($-1.41\sigma$), $\kappa_{c0}/T=3.60$ ($-1.28\sigma$) and $2.80$ ($-1.44\sigma$), while Suh's small $\alpha$-sheet gap causes non-universal in-plane $\kappa_{a0}/T=30.0\text{–}34.7$ at $1.2\text{ K}$ ($34.0\text{–}37.0$ at $1.44\text{ K}$).
     - Chosen-ratio $B_{1g}(320,320,160)$: $R_{ca}=1.253$ (eq $\tau$, $+1.26\sigma$) / $1.065$ (Bergemann-03 $w_a$, $+0.79\sigma$), $\kappa_{c0}/\kappa_{cN}=0.1411$ ($-0.11\sigma$), $\kappa_{c0}/T=10.52$ ($+0.10\sigma$).
     - Explicitly noted that on $R_{ca}$ alone at $T_c=1.20\text{ K}$, mirror $E_g$ ($-1.1\text{ to }-1.3\sigma$) and $B_{1g}(320,320,160)$ ($+0.8\text{ to }+1.3\sigma$) are comparably far from $0.75\pm 0.40$, and that the tiny clean-limit ratios ($10^{-6}\text{–}10^{-4}$) apply to far weaker disorder than Hassinger's crystal (instead defining a clean-crystal $T_c\ge 1.44\text{ K}$ prediction where mirror-$E_g$ drops to $0.23\text{–}0.37\,\mu\text{W K}^{-2}\text{cm}^{-1}$, $>22\times$ below $B_{1g}$ [$24\text{–}36\times$ at matched gap scales]).
2. **Added equal-footing finite-field $H\parallel c$ Volovik-Doppler SCTA test (new Section 4C of `verify.py`):**
   - Evaluated spatially averaged Kübert–Hirschfeld Volovik-Doppler SCTA at Hassinger's Fig. 5 field points ($H_{c2}=55\text{ mT}$, $H/H_{c2}=0.18$ target $0.34\pm 0.07$; $H/H_{c2}=0.36$ target $0.44\pm 0.07$) equally across all 8 main candidates, explicitly showing sensitivity to Doppler prefactor $c_{\mathrm{dop}}\in\{0.7, 1.0, 1.3\}$ and vortex-core normal fraction: at $H/H_{c2}=0.18$ (+core, $c_{\mathrm{dop}}=1.0$), mirror $E_g$ gives $0.145\text{–}0.194$ ($-2.09\text{ to }-2.79\sigma$) and Suh OAST gives $0.183\text{–}0.248$ ($-1.31\text{ to }-2.24\sigma$), vs $0.387\text{–}0.389$ ($+0.68\text{ to }+0.69\sigma$) for $B_{1g}$ and $0.311$ ($-0.42\sigma$) for off-mirror $A_{1g}$.
   - Combined verdict for chiral $E_g$: **BFS-rescue mechanism refuted; chiral $E_g$ state disfavored at $1.2\text{–}2.8\sigma$ tension, NOT falsified or excluded**.
3. **Corrected factual error regarding Palle et al. (2023) VHS constraint on chiral $E_g$ OAST (new Section 1B of `verify.py`):**
   - Previous `SOLUTION.md` erroneously listed `"FAIL (OAST γ VHS suppressed >= 50x)"` for chiral $E_g$. Direct projection of Suh's OAST pairing matrix at $(0,\pi,\pi)$ yields $|\Delta_{\mathrm{OAST}}(0,\pi,\pi)| = 292.7\,\mu\text{eV}$ ($83.6\%$, DFT) and $355.1\,\mu\text{eV}$ ($101.5\%$, $E_g$-stab), **passing** Palle et al. (2023) Eq. (17) (which excludes only simple-tetragonal $E_g$, not BCT $E_g$). Corrected in both text and summary table.

### Response to Request 2 (Landaeta et al. 2024 Spherical Sample, `sphere3d`, Bulk-Vortex $H_{c1}(T)$, and Chosen Gap Ratio)

1. **Direct `geom='sphere3d'` verification on `(320, 320, 160)` $\mu$eV (upgraded Section 3A of `verify.py`):**
   - Verified the reviewer's exact result: `nonlocal_dlambda(..., geom='sphere3d')` for `(320, 320, 160)` gives **$n_{\mathrm{eff}} = 1.590$ ($C=2.247$)** for vertical $B_{1g}$ nodes vs **$n_{\mathrm{eff}} = 1.588$ ($C=2.255$)** for horizontal nodes (not the flat-face $1.886$).
   - Tested whether incorporating the exact $T=0$ anisotropic nonlocal Pippard kernel $K_0(\tilde{q},\phi_q)$ restores $n_{\mathrm{eff}}\approx 2$ on `sphere3d`: it shifts `sphere3d` only to **$1.616$ (V) vs $1.610$ (H)**—still failing $T^2$ and still indistinguishable from horizontal nodes.
2. **Proved and verified the 2D Fixed-Cutoff Nonlocal London Bulk-Vortex $H_{c1}(T)$ Duality & $T^2$ Theorem (new Section 3B of `verify.py`):**
   - Modeled the actual physical observable measured by Landaeta et al. (2024) on their $470\,\mu\text{m}$ sphere—the bulk lower critical field $H_{c1}(T) = 4\pi\varepsilon_1(T)/\Phi_0$ inverted via Brandt (2003)'s exact $C(\kappa)$ ($C(1.92)=1.5262$, $\Lambda_0=4.4905$).
   - Proved analytically and verified to $0.11\text{–}0.14\%$ at $t=0.002$ that within the fixed-cutoff nonlocal London vortex model, the 2D vortex measure $\tilde{q}\,d\tilde{q}$ removes the 1D $\ln(T^*/T)$ divergence and restores clean $T^2$ scaling ($n_{\mathrm{eff}}=1.98\text{–}2.02$), **but** circular azimuthal averaging over $\phi_q$ invokes exact Duality so that **vertical, horizontal, and mixed $\alpha+\beta$ horizontal line nodes produce virtually identical $T^2$ curves** (`(320,320,160)` at $\Lambda_0=4.49$: $1.983$ V / $1.978$ H / $1.979$ mixed at $K_0=1$; $2.007$ V / $1.990$ H / $1.993$ mixed with exact $K_0$, amplitudes differing by $1\%$). Explicitly documented the low-$\kappa_0=1.92$ caveats (fixed UV core cutoff $\Lambda_0$ neglecting Kramer–Pesch core shrinkage, core condensation energy $T$-dependence, and nonlinear fourfold core anisotropy).
3. **Complete withdrawal of flat-face pass, flat-face exclusions, and `'uniquely consistent'` classification:**
   - **Withdrew** the flat-face `1.886` pass for `(320,320,160)` against Landaeta et al. (2024).
   - **Withdrew** the flat-face argument excluding horizontal-node / mixed-node candidates (Iida $f_h=0.71$, chiral $E_g$ OAST) from Landaeta et al. (2024), explicitly reframing Sections 3C–3D strictly as future experimental predictions for ultra-clean cleaved planar prisms (`[100]` vs `[110]`).
   - **Withdrew** the `"Uniquely consistent even-parity nodal topology"` verdict and replaced it with `"Best-fitting even-parity benchmark (chosen Δ_γ/Δ_{α,β} = 1/2; not uniquely established)"`.
4. **Transparent disclosure & sensitivity scan for chosen input $\Delta_\gamma/\Delta_{\alpha,\beta} = 1/2$ (upgraded Section 4D of `verify.py`):**
   - Explicitly labeled $\Delta_\gamma/\Delta_{\alpha,\beta}=1/2$ as a **chosen phenomenological input** throughout `SOLUTION.md` and `verify.py`.
   - Replaced the single-ratio table with a full scan over $\Delta_\gamma/\Delta_{\alpha,\beta}\in\{0.30, 0.40, 0.50, 0.60, 0.80, 1.00\}$ (plus $c_6^\gamma=0.14$) reporting finite-disorder SCTA $\kappa_{a0}, \kappa_{c0}, R_{ca}$ (eq/B03), DOS-weighted $\Delta C/\gamma_N T_c$ (upgraded from unweighted $0.654$ to exact Tamai-DOS-weighted $0.703$), `n_sph3d`, `n_vort`, and clearly separated `n_pred[100]`.

### Additional Quality, Cross-BLAS & Public-Copy Hardening
- **Strict opened-sources audit in `## Sources`:** Removed 8 secondary citations from the prior submission that were not directly opened, downloaded and opened 6 additional primary references (`Tamai 2019`, `Røising 2019`, `Rømer 2022`, `Jerzembeck 2024`, `Graf 1996 PDF`, `Kübert & Hirschfeld 1998`), ensuring all 25 entries in `## Sources` were directly opened and carry verified arXiv IDs or URLs.
- **GitHub issue comparison & synchronized `README.md`:** Added an explicit opening bullet in `## Comparison with known results` comparing this revision directly against Challenge #4951 and initial submission #11690, created `/workspace/submission/PC-002043/README.md` synchronized 100% verbatim with `SOLUTION.md`, and provided ready-to-paste **Drop-In Updated GitHub Issue #11690 Metadata & Fields** below.
- **Performance & Cross-BLAS (`Nehalem`) fix:** Pinned `OPENBLAS_NUM_THREADS=1` / `OMP_NUM_THREADS=1` before `import numpy` (cutting runtime from `87.5 s` judge $\to$ `69.0 s`), and fixed a real cross-BLAS crash in Section 0 where an absolute `1e-12` meV tolerance on 2052 meV Røising eigenvalues failed under `OPENBLAS_CORETYPE=Nehalem` (`2.3e-12` meV, `1.1e-15` relative) by replacing it with bandwidth-scaled `1e-12 * e_scale` (verified `exit 0`, zero warnings, identical physical numbers on both default `69.0 s` and `Nehalem` `77.2 s` under `cd /tmp && python3 -I -W error`).

---

## Before vs. After Table

| Item / Observable | Previous Submission (#11690, v0) | Revised Submission (#11690, rev 1) |
| :--- | :--- | :--- |
| **Chiral $E_g$ thermal-transport verdict** | `"Quantitative Falsification"`, `"Excluded (Pillar 1 + Palle)"` | **BFS-rescue conjecture refuted; chiral $E_g$ state disfavored ($1.2\text{–}2.8\sigma$ tension at $T_c=1.20\text{ K}$), NOT excluded** |
| **3D SCTA gap suppression at $T_c=1.20\text{ K}$** | Approximate $\sqrt{1-x} = 0.8491$; horizontal-only in Sec. 4B | **Exact self-consistent unitary BCS** $\Delta(\Gamma_N)/\Delta(0) = 0.80259$; **equal-footing 16-candidate table** (all V, H, OAST, $B_{2g}$, deep-min) |
| **Mirror $E_g$ H12 SCTA ($H=0$)** | $R_{ca}=0.270$, $\kappa_{c0}/\kappa_{cN}=0.0243$ (no $z$-scores vs $B_{1g}$) | $\lvert\sin\frac{ck_z}{2}\rvert$ ($277/350$): $R_{ca}=0.280/0.234$ ($-1.17/-1.29\sigma$), $\kappa_{c0}/\kappa_{cN}=0.0267/0.0175$ ($-1.54/-1.66\sigma$), $\kappa_{c0}/T=1.99/1.31$ ($-1.60/-1.74\sigma$); Suh OAST: $R_{ca}=0.26\text{–}0.33$ ($-1.1\text{ to }-1.2\sigma$), $\kappa_{c0}/T=2.80\text{–}3.60$ ($-1.3\text{ to }-1.4\sigma$) |
| **$B_{1g}(320,320,160)$ H12 SCTA ($H=0$)** | Clean universal only ($R_{ca}=1.10\text{–}1.32$, no SCTA) | **Exact SCTA**: $\kappa_{a0}/T=23.4$, $\kappa_{c0}/T=10.52$ ($+0.10\sigma$), $\kappa_{c0}/\kappa_{cN}=0.1411$ ($-0.11\sigma$), $R_{ca}=1.253/1.065$ ($+1.26/+0.79\sigma$) |
| **Finite-field $H\parallel c$ ($0.18\,H_{c2}$, +core)** | Not computed | **Equal-footing Volovik-Doppler SCTA** ($c_{\mathrm{dop}}\in[0.7,1.3]$): Mirror $E_g$ $0.145\text{–}0.194$ ($-2.09\text{ to }-2.79\sigma$), Suh OAST $0.183\text{–}0.248$ ($-1.31\text{ to }-2.24\sigma$), $B_{1g}$ $0.387\text{–}0.389$ ($+0.68\text{ to }+0.69\sigma$), $A_{1g}$ $0.311$ ($-0.42\sigma$) |
| **Chiral $E_g$ OAST vs Palle (2023) VHS** | Erroneous `"FAIL (OAST γ VHS suppressed >= 50x)"` | **Corrected to PASS** ($\lvert\Delta_{\mathrm{OAST}}(0,\pi,\pi)\rvert=292.7\text{–}355.1\,\mu\text{eV}$, $83.6\text{–}101.5\%$ of $350\,\mu\text{eV}$, matching Palle Eq. 17) |
| **Landaeta sphere check on `(320,320,160)`** | Listed flat-face `n_eff[100] = 1.886` as PASS | **Explicit `sphere3d` check**: $n_{\mathrm{eff}}=1.590$ (V) vs $1.588$ (H) [$1.616$ vs $1.610$ with exact $K_0$] — **flat-face pass withdrawn** |
| **Bulk-vortex $H_{c1}(T)$ theory (Landaeta)** | Not computed | **New Exact 2D Bulk-Vortex $H_{c1}(T)$ Duality & $T^2$ Theorem**: $n_{\mathrm{eff}}=1.983\text{–}2.007$ (V) vs $1.978\text{–}1.990$ (H) vs $1.979\text{–}1.993$ (mixed) — explains $T^2$ for ALL line-node orientations; **flat-face exclusions withdrawn** |
| **Role of $\Delta_\gamma/\Delta_{\alpha,\beta} = 1/2$** | Presented without explicit disclosure or ratio scan | **Explicitly disclosed as chosen phenomenological input** with full sensitivity scan over $[0.30, 1.00]$ (`Sec. 4D`) |
| **DOS-weighted $\Delta C/(\gamma_N T_c)$ for `(320,320,160)`** | `0.654` (unweighted in $\phi$) | **`0.703`** (properly Tamai-$v_F^{-1}(\phi)$ DOS-weighted; target $\sim 0.70$) |
| **Overall classification of $B_{1g}$ / $B_{1g}+iA_{2g}$** | `"Uniquely consistent even-parity nodal topology"` | **`"Best-fitting even-parity benchmark (chosen Δ_γ/Δ_{α,β}=1/2; not uniquely established)"`** |
| **`verify.py` runtime & exit status** | `114.0 s`, exit `0` | **`69.0 s`** (`77.2 s` `Nehalem`), exit `0` under `cd /tmp && python3 -I -W error` (zero warnings) |

---

## Updated GitHub Issue #11690 Metadata & Fields (Ready-to-Paste Drop-In Replacements)

Each block below is synchronized 100% with the revised `SOLUTION.md` and `README.md`, contains zero stale v0 wording (no chiral-$E_g$ falsification/exclusion, no flat-face Landaeta pass, no `"uniquely consistent"` claim), and is sized strictly under GitHub's observed Issue field character caps.

### Drop-in replacement for Issue Title

```text
[PC-2043] Partial result: Sr2RuO4 gap nodes — I4/mmm BFS obstruction, equal-footing 3D SCTA, bulk-vortex Hc1 duality, and BdG/INS audit
```

### Drop-in replacement for `### Which open part does this address?`

```markdown
Addresses the central unresolved questions of **PC-2043** (*Orientation and Fermi-surface location of superconducting gap nodes in $\mathrm{Sr}_2\mathrm{RuO}_4$*), including Challenge #4951 additions:

1. **Maeno, Yonezawa & Ramires (2024, Sec. 5.5):** Quantitatively comparing vertical-node vs. horizontal-node candidates across thermal transport, nonlocal $H_{c1}(T)$, INS, VHS elastocaloric, BQPI, and $^{17}\mathrm{O}$ NMR Knight-shift probes on an equal footing.
2. **Suh et al. (2020, p. 4):** Testing whether Bogoliubov Fermi surfaces (BFSs) inflating chiral $E_g$ OAST mirror-plane nodes rescue universal $\kappa_{c0}/T$ (strictly refuted; finite-disorder $T_c=1.20\text{ K}$ standing calibrated separately without claiming exclusion).
3. **Hassinger et al. (2017) & Dodaro et al. (2018):** Computing realistic 3D Bergemann+Tamai $v_z^2(\phi)$/$v_F(\phi)$ anisotropy, equal-footing $H=0$ and $H\parallel c$ unitary SCTA at $T_c=1.20\text{ K}$ & $1.44\text{ K}$, and the unitary deep-minima bound $R\lesssim 0.05$.
4. **Landaeta et al. (2024):** Distinguishing planar Meissner, spherical surface (`sphere3d`), and 2D fixed-cutoff nonlocal London bulk-vortex $H_{c1}(T)$ electrodynamics (showing spherical $H_{c1}(T)$ yields $T^2$ identically for V, H, and mixed line nodes).
5. **Iida (2020) vs. Jenni (2021):** 3D FS-nesting INS coherence factors at $\mathbf{Q}_{\mathrm{IC}}=(0.3,0.3,L)$.
```

### Drop-in replacement for `### Earlier submissions this builds on`

```markdown
None outside Issue #11690 and upheld Challenge #4951 (which added Hassinger 2017, Iida 2020, and Jenni 2021). This revision updates Issue #11690 and synchronizes `PC-002043/README.md` with `SOLUTION.md` and `verify.py`.

**Key updates relative to Issue #11690 v0 & prior literature:**
- **vs. Suh et al. (2020, `1912.09525`):** Closed-form zero-$T$ BFS+impurity Kubo kernel and 12-band BdG calculations strictly refute Suh's BFS-rescue conjecture ($R_{ca}^{\mathrm{BFS}}=\mathcal{O}((h/\Delta_{\max})^2)\sim 10^{-6}\text{–}10^{-4}$; $<0.2\%$ at Hassinger's disorder). Replacing v0's overclaim, equal-footing exact self-consistent unitary SCTA at Hassinger's $T_c=1.20\text{ K}$ ($H=0$ and $H\parallel c$ Volovik-Doppler) places impurity-broadened chiral $E_g$ in **modest $1.2\text{–}2.8\sigma$ tension (disfavored, NOT excluded)**, and direct projection corrects v0 by confirming Suh's BCT OAST gaps the $(0,\pi,\pi)$ VHS ($292.7\text{–}355.1\,\mu\text{eV}$, passing Palle 2023 Eq. 17) as well as Chronister's Knight-shift bound ($1.34\text{–}3.20\%$).
- **vs. Hassinger et al. (2017, `1606.04936`) & Dodaro et al. (2018, `1810.00932`):** Off-mirror $A_{1g}\cos(ck_z)$ horizontal nodes pass both $H=0$ and $H\parallel c$ thermal transport ($R_{ca}=1.07\text{–}1.10$); Bergemann's exact $8.41\times$ $\beta$-sheet $v_z^2([110])/v_z^2([100])$ enhancement excludes $\gamma$-gapped $B_{1g}$ at $>3\sigma$ even at finite disorder ($R_{ca}=1.97\text{–}2.13$, Suz#1 $\kappa_{a0}=9.8$); unitary SCTA sets $R\lesssim 0.05$ at Suzuki #1.
- **vs. Landaeta et al. (2024, `2312.05129`):** Withdrew v0's flat-face `1.886` pass, flat-face exclusions, and uniqueness classification. Direct `sphere3d` on `(320,320,160)` gives $n_{\mathrm{eff}}=1.590$ (V) vs. $1.588$ (H) [$1.616/1.610$ with exact $K_0$]; our new **2D Fixed-Cutoff Nonlocal London Bulk-Vortex $H_{c1}(T)$ Duality & $T^2$ Theorem** yields $n_{\mathrm{eff}}=1.98\text{–}2.01$ identically for V, H, and mixed line nodes (noting Kramer–Pesch / core-energy caveats at $\kappa_0=1.92$), reframing planar $[100]$ vs. $[110]$ strictly as a future prism test.
- **vs. Iida (2020) & Jenni (2021):** 3D FS-nesting coherence factors show $A_{1g}\cos(ck_z)$ predicts a sharp $L=0.5$ resonance ($\langle s\rangle=-1.000$) refuted by Jenni (2021), while $B_{1g}$ / $B_{1g}+iA_{2g}$ give an $L$-independent broad onset.
```

### Drop-in replacement for `### Result`

```markdown
Combining $I4/mmm$ symmetry theorems, Kubo/nonlocal identities, 12-band 3D BdG (Suh 2020, Røising 2019, Rømer 2022), and Bergemann dHvA + Tamai ARPES Fermi surfaces (`verify.py`: exit 0, `69.0 s`, `Nehalem` verified), we establish five equal-footing results for $\mathrm{Sr}_2\mathrm{RuO}_4$:

1. **$I4/mmm$ Mirror-Plane Obstruction, BFS-Rescue Refutation & Chiral-$E_g$ SCTA:** Only $k_z\in\{0,2\pi/c\}$ are $\sigma_h$-invariant in BCT $I4/mmm$, forcing $v_z\equiv 0$ and $\Delta_{E_g}\equiv 0$. Our closed-form BFS+impurity Kubo kernel $\tau_{\mathrm{eff}}(D,h,\gamma)=\frac{1}{4\mathrm{Re}\,w}(1+\frac{|z|^2-D^2}{|w|^2})$ ($1.86\times 10^{-13}$) strictly refutes Suh (2020)'s BFS-rescue conjecture: 12-band BdG gives $h_{\mathrm{mean}}=0.19\text{–}2.04\,\mu\text{eV}$, clean $R_{ca}^{\mathrm{BFS}}=4.34\times 10^{-6}\text{–}2.34\times 10^{-4}$, and $<0.2\%$ at Hassinger's disorder. At Hassinger $1.20\text{ K}$ (exact unitary BCS $\Delta/\Delta_0=0.80259$, 16-candidate SCTA): mirror $E_g$ ($277/350\,\mu\text{eV}$) gives $R_{ca}=0.280/0.234$ ($-1.17/-1.29\sigma$), $\kappa_{c0}/\kappa_{cN}=0.0267/0.0175$ ($-1.54/-1.66\sigma$), $\kappa_{c0}/T=1.99/1.31$ ($-1.60/-1.74\sigma$); Suh OAST gives $R_{ca}=0.26\text{–}0.33$, $\kappa_{c0}/T=2.80\text{–}3.60$ ($-1.3\text{ to }-1.4\sigma$); $H\parallel c$ Volovik ($0.18\,H_{c2}$, +core) gives $0.145\text{–}0.248$ ($-1.31\text{ to }-2.79\sigma$ vs. $0.34\pm 0.07$). Chiral $E_g$ is **disfavored ($1.2\text{–}2.8\sigma$), NOT excluded** (and Suh's BCT OAST gaps $(0,\pi,\pi)$ VHS at $292.7\text{–}355.1\,\mu\text{eV}$, passing Palle Eq. 17). At $T_c\ge 1.44\text{ K}$, mirror $E_g$ ($0.23\text{–}0.37$) drops $>22\times$ below $B_{1g}$ ($8.27\text{–}10.52$; $24\text{–}36\times$ matched).
2. **$v_z^2(\phi)$ Selection & $\gamma$-Gapped Exclusion:** All 3 DFT TB models fail Bergemann warping ($\sigma_a/\sigma_c=2724$, $W_{vc}^\beta([110])/W_{vc}^\beta([100])=8.4100$). On Bergemann+Tamai FS, $\gamma$-gapped $B_{1g}$ fails $>3\sigma$ at $1.20\text{ K}$ ($R_{ca}=1.971/2.125$, $+3.05/+3.44\sigma$; Suz#1 $\kappa_{a0}=9.8$, $-3.6\sigma$).
3. **Nonlocal $\lambda(T)$ & Bulk-Vortex $H_{c1}(T)$ Duality:** Exact Sphere-Equator Duality gives `sphere3d` $n_{\mathrm{eff}}=1.590$ (V) vs. $1.588$ (H) [$1.616/1.610$ exact $K_0$] on `(320,320,160)`. In the **fixed-cutoff nonlocal London bulk-vortex $H_{c1}(T)$ model** (Brandt $C(1.92)=1.5262,\Lambda_0=4.49$; Kramer–Pesch/core caveats at $\kappa_0=1.92$), the 2D measure $\tilde{q}\,d\tilde{q}$ removes the 1D $\ln(T^*/T)$ divergence and yields $T^2$ identically for V, H, and mixed nodes ($n_{\mathrm{eff}}=1.983/1.978/1.979$ at $K_0=1$; $2.007/1.990/1.993$ exact $K_0$). Flat-face pass/exclusions and v0's uniqueness claim are **withdrawn**.
4. **Deep-Minima Bound & Benchmark:** Unitary SCTA at Suz#1 sets $R\lesssim 0.05$. Scanning chosen $\Delta_\gamma/\Delta_{\alpha,\beta}\in[0.30,1.00]$, ratio $1/2$ (`320,320,160`) matches $\xi_0=(70.0,67.4,69.1)\text{ nm}$, $\alpha_C=53.4$, $\Delta C/\gamma_N T_c=0.703$, $\kappa_{c0}/T=10.52$ ($+0.10\sigma$), $R_{ca}=1.253/1.065$, and $H\parallel c$ $0.389$ ($+0.69\sigma$) as best-fitting benchmark (not unique).
5. **12-Band BdG Knight Shift & INS:** $\chi_{xx}^{\mathrm{FS}}/\chi_N=0.00\%$ ($B_{1g}$), $1.34\text{–}3.20\%$ ($E_g$ OAST), vs. $90.0\%/33.0\%$ ($E_u/A_{1u}$, excluded). At $\mathbf{Q}_{\mathrm{IC}}=(0.3,0.3,0.5)$, $A_{1g}\cos(ck_z)$ gives $\langle s\rangle=-1.000$ (refuted by Jenni 2021) vs. $L$-independent $B_{1g}/B_{1g}+iA_{2g}$.
```

### Drop-in replacement for `### Sources used`

```markdown
All 25 sources were directly downloaded, opened, and inspected (LaTeX source, PDF, or GitHub API):

1. Physics Commons PC-2043, Challenge #4951 & Submission #11690 (GitHub)
2. Y. Maeno, S. Yonezawa & A. Ramires, JPSJ 93, 062001 (2024) — `arXiv:2402.12117`
3. A. Pustogow et al., Nature 574, 72 (2019) — `arXiv:1904.00047`
4. A. Chronister et al., PNAS 118, e2025313118 (2021) — `arXiv:2007.13730`
5. C. Bergemann et al., PRL 84, 2662 (2000) — `cond-mat/9909027`
6. A. Tamai et al., PRX 9, 021048 (2019) — `arXiv:1812.06531`
7. H. G. Suh et al., PRR 2, 032023(R) (2020) — `arXiv:1912.09525`
8. H. S. Røising et al., PRR 1, 033108 (2019) — `arXiv:1907.09485`
9. A. T. Rømer et al., PRR 4, 033011 (2022) — `arXiv:2204.02880`
10. E. Hassinger et al., PRX 7, 011032 (2017) — `arXiv:1606.04936`
11. M. Suzuki et al., PRL 88, 227004 (2002) — `cond-mat/0201010`
12. M. J. Graf et al., PRB 53, 15147 (1996) — `cond-mat/9509046`
13. C. Kübert & P. J. Hirschfeld, PRL 80, 4963 (1998) — `cond-mat/9801105`
14. J. F. Dodaro, Z. Wang & C. Kallin, PRB 98, 214520 (2018) — `arXiv:1810.00932`
15. C. J. Lapp, G. Börner & C. Timm, PRB 101, 024505 (2020) — `arXiv:1909.10370`
16. I. Kosztin & A. J. Leggett, PRL 79, 135 (1997) — `cond-mat/9702199`
17. J. F. Landaeta et al., PRB 110, L100503 (2024) — `arXiv:2312.05129`
18. R. Khasanov et al., PRL 131, 236001 (2023) — `arXiv:2305.11156`
19. E. Mueller et al. — `arXiv:2312.05130`
20. K. Iida et al., JPSJ 89, 053702 (2020) — `arXiv:2004.03591`
21. K. Jenni et al., PRB 103, 104511 (2021) — `arXiv:2102.06636`
22. R. Sharma et al., PNAS 117, 5222 (2020) — `arXiv:1912.02798`
23. S. Kittaka et al., JPSJ 87, 093703 (2018) — `arXiv:1807.08909`
24. G. Palle et al., PRB 108, 094516 (2023) — `arXiv:2304.07182`
25. S. Ghosh et al., Nat. Phys. 17, 199 (2021) (`2002.06130`); S. Benhabib et al., Nat. Phys. 17, 194 (2021) (`2002.05916`); F. Jerzembeck et al., PRB 110, 064514 (2024) (`2406.04717`)
```
(Full titles and direct URLs are given in `SOLUTION.md` and `README.md` under `## Sources`.)
