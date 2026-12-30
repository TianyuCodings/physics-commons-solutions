# Revision Summary for PC-002064 (Issue #11692 — Revision Round 2)

This document summarizes all changes made in `SOLUTION.md` and `verify.py` in direct response to the Revision Round 2 reviewer request on issue `#11692` (with a concise summary of Round 1 revisions retained below for completeness).

---

## Response to Revision Round 2 Reviewer Request

**Verbatim reviewer request (Comment 4 on Issue `#11692`):**
> 1. Please either compute the combined (0001) spectrum, adding the Gamma, A and K sheets with your tunnelling weights, or withdraw the statement that E2u is compatible with the observed zero-bias peak and limit the headline to 'the single-band exclusion does not automatically apply to the K pockets' (noting that the existence of these pockets is debated, as arXiv:1706.09614 says). In our sum using your routine (pure triplet, Gamma set (1,4,1,2,10), gap 0.06, lambda_R = 1.0), the peak is split to about 0.03 for both alpha = 0.2 and 1.2 K pockets, while your published alpha = 0 Gamma set leaves only a weak near-zero peak, so please report the dependence on these choices.

**How addressed (we implemented BOTH: a full combined $(\Gamma + A + K)$ multi-sheet computation in new Suite 3B AND an explicit withdrawal/narrowing of the headline):**

1. **Explicit withdrawal & narrowing of the headline across `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 3, and `## Comparison with known results`):**
   - **Old claim (Round 1):** Claimed that $K$-valley protection with Tersoff–Hamann weight $T_K/T_\Gamma = 0.110$ is "naturally compatible with the shallow $\sim 15\%$ gap contrast" and "qualitatively compatible with Fig. 2(c) of `2512.15845`" without actually summing the $\Gamma$, $A$, and $K$ surface spectra.
   - **New narrowed headline (Round 2):** Explicitly withdraws the claim that $E_{2u}$ is compatible with the observed $(0001)$ zero-bias peak of `2512.15845`. Limits the positive $(0001)$ finding strictly to: *"the symmorphic single-band $(0001)$ exclusion of odd-parity $E_{2u}$ does not automatically apply to the $K$-point pockets (whose experimental existence is itself debated in dHvA studies, as explicitly stated in Yanase & Shiozaki `1706.09614` and McMullan et al. `0803.1155`)."* Clearly states the negative combined-spectrum result that summing $\Gamma + A + K$ with realistic tunneling weights does *not* preserve an unsplit zero-bias peak for pure-triplet $E_{2u}$ at strong Rashba coupling ($\lambda_R = 0.5\text{–}1.0t$).

2. **Full combined $(\Gamma + A + K)$ $(0001)$ multi-sheet spectrum computation and full parameter-dependence audit (`verify.py` new Suite 3B, lines 126–370 of output; `SOLUTION.md` Sec. 3B):**
   - **Exact reproduction of the reviewer's calculation (pure triplet `f0`, `G_mod = (1,4,1,2,10)`, `A_pub = (1,-4,1,2,12)`, $D = 0.06$, $\lambda_R = 1.0$, $T_K/T_\Gamma = 0.110$ at $z = 5\,\text{\AA}, \Phi = 4.5\,\text{eV}$):** Tested across **five** weighting conventions—`DOS*T` $(0.55, 0.35, 0.10\,T_K)$ ($f_K = 0.012$), `Norm*(1,1,0.11)` ($f_K = 0.052$), `Suite5-w` $(0.55, 0.35, 0.10)$ ($f_K = 0.100$), `RawTB*(1,1,0.11)` ($f_K = 0.037\text{–}0.202$), and exact $\mathbf{k}_\parallel$-resolved Tersoff–Hamann BZ integration `Exact k-TH` ($f_K = 0.077\text{–}0.426$):
     - **For $\alpha = 0.2$ $K$-pockets (`K_02`):** Combined spectrum dips at $\omega = 0$ (`loc0 = False`) and splits to **$\omega = 0.0300$** across all five schemes: $\rho(0)/\rho_N = 0.8155\text{–}0.8923$, peak **$1.6380\text{–}1.9040$ @ $0.0300$** ($N_k = 36$: $\rho(0) = 0.8582\text{–}0.9214$, peak $1.6185\text{–}1.7932$ @ $0.0300$).
     - **For $\alpha = 1.2$ $K$-pockets (`K_12`):** Combined spectrum also dips at $\omega = 0$ (`loc0 = False`) and splits to **$\omega = 0.0275\text{–}0.0300$** across all five schemes: $\rho(0)/\rho_N = 0.8537\text{–}1.4068$, peak **$1.6463\text{–}1.8128$ @ $0.0275\text{–}0.0300$** ($N_k = 36$: $\rho(0) = 0.8778\text{–}1.0059$, peak $1.6288\text{–}1.7946$ @ $0.0275\text{–}0.0300$).
     - **At $\lambda_R = 0.5$:** Still splits to **$\omega = 0.0150$** across all weighting schemes ($\rho(0) = 1.4464\text{–}2.1525$, peak $1.9420\text{–}2.4517$). Equal-amplitude hybrids $\hat{\Delta}_f + \hat{\Delta}_{ss}$ split further to **$\omega = 0.0200$** ($\lambda_R = 0.5$) and **$\omega = 0.0400$** ($\lambda_R = 1.0$).
   - **Exact reproduction & physical diagnosis of Yanase's published $\alpha = 0$ $\Gamma$ set `G_pub = (1,4,1,0,16)` ($D = 0.06, \lambda_R = 1.0$):**
     - Across all five weighting schemes, `G_pub + A_pub + K` still dips at $\omega = 0$ (`loc0 = False`) and leaves only a **weak near-zero split feature at $\omega = 0.0050\text{–}0.0075$**: for `K_02`, $\rho(0) = 1.0391\text{–}1.0707$, peak $1.4310\text{–}1.5718$ @ $0.0075$ ($N_k=36$: $1.0567\text{–}1.0772$, peak $1.5328\text{–}1.5745$); for `K_12`, $\rho(0) = 1.0580\text{–}1.2152$, peak $1.5901\text{–}1.6796$ @ $0.0075$ under `DOS*T`/`Norm`/`Suite5-w` ($1.7352\text{–}1.7507 \to 1.9601\text{–}1.9703$ only for `RawTB`/`Exact k-TH` with inflated $f_K = 0.385\text{–}0.595$).
     - **Physical origin proved via gap-matched calculation:** Because `G_pub` is a small $\Gamma$-pocket ($\langle |k_\parallel|a\rangle = 1.172$ vs. $2.891$ for `G_mod`), $|f_{d1}+if_{d2}| \propto k_\parallel^2$ yields a **$3.6\times$ smaller physical bulk gap** $\Delta_{\max}(f_0) = 0.0160$ ($\Delta_{\max}(A_{\mathrm{pub}}) = 0.0206$ vs. $0.0569$ on `G_mod`), so $\omega = 0.0075$ is already $0.47\,\Delta_{\max}(\Gamma_{\mathrm{pub}})$. Matching the physical bulk gap $\Delta_{\max} = 0.06$ on every sheet (`G_pub`: $D = 0.2253$; `A_pub`: $D = 0.1748$; `K_02`: $D = 0.1048$; `K_12`: $D = 0.0404$) causes **`G_pub + A_pub + K` to split to $\omega = 0.0200\text{–}0.0300$** ($\rho(0) = 0.7574\text{–}0.8591$, peak $1.9304\text{–}2.2118$ for `DOS*T`/`Norm` and `K_02` raw; $\omega = 0.0125$ for `K_12` raw).
   - **Experimental resolution broadening, critical $K$-weight $f_K^{\mathrm{crit}}$, gap scaling, and $E_{1g}$ contrast:**
     - Convolving with Gaussian STM broadening matching Bisset et al.'s $\text{HWHM} \approx 0.10\,\Delta$ ($\text{HWHM} = 0.006$, and $\text{HWHM} = 0.010$): `G_mod + A + K` stays clearly split at $\omega = 0.0225\text{–}0.0275$ for all schemes and both `K_02`/`K_12`; unscaled `G_pub + A + K` still splits at $\text{HWHM} = 0.006$ (except raw-TB `K_12`) and merges only into a weak bump $\rho(0) = 1.2669\text{–}1.3640$ at $\text{HWHM} = 0.010$ (exceeding $60\%$ of `G_pub`'s bulk gap).
     - Preserving $\omega = 0$ as a local/global maximum for pure triplet $\hat{\Delta}_f$ ($D = 0.06$) requires $f_K \ge 0.332\text{–}0.483$ at $\lambda_R = 0.5t$ and **$f_K \ge 0.543\text{–}0.947$ at $\lambda_R = 1.0t$** (or $f_K \ge 0.394\text{–}0.891$ merely for $\rho(0) > \rho(\omega_{\mathrm{split}})$); only at weak Rashba $\lambda_R \le 0.25t$ on unscaled `G_pub + A` does an unsplit peak survive at low $f_K$.
     - Gap-scale sweep ($D = 0.03, 0.06, 0.10$ with $\eta/D = 0.0667$) confirms exact scale invariance ($\omega_{\mathrm{peak}}/D = 0.458\text{–}0.500$ on `G_mod`, $0.125$ on unscaled `G_pub`).
     - Side-by-side even-parity **$E_{1g}$** retains a strong unsplit combined ZBCP at $\omega = 0.0000$ ($\rho(0)/\rho_N = 6.3474\text{–}12.9522$) across every model, weighting scheme, and $\lambda_R = 0.5\text{–}1.0$.

3. **Accurate literature & Fermi-surface audit (`1706.09614`, `0803.1155`, `1607.02708`, and Suites 4–5):**
   - **Added primary dHvA source McMullan et al. (`0803.1155`)** alongside Yanase & Shiozaki (`1706.09614`) and documented explicitly why the existence of the $K$-pockets is experimentally debated (the very weak $\kappa$ branch could alternatively be the angular extension of $\epsilon$ on band 4; enlarging band 3's $\Gamma$ sheet risks merging with the $K$ pockets; Zwicknagl's partially localized model places ellipsoids at $H$ rather than $K$).
   - **Fixed band-index misidentification:** Corrected `previous/SOLUTION.md`'s erroneous description of the $K$-pockets as "bands 4 and 5" to the actual **subsidiary $K$-centered electron pockets of band 3** ("oyster & urchins", orbit `K-3` of `0803.1155`, Fig. 1(c) of `1607.02708`; bands 4 and 5 are smaller $\Gamma$-centered pockets).
   - **Added published $\alpha = 0$ $\Gamma$-FS `(1,4,1,0,16)` to Suites 4 & 5:** Confirmed $C_1(E_{1g}) = +1.008$, $C_1(E_{2u,f}) = -0.031$, $C_1(E_{2u,fd}) = -0.031$, $C_1(E_{1u}) = +0.983$, and $\langle\sin^2\theta\rangle = 1.0000 \implies (H_P^\parallel/H_P^\perp)_{E_{1g}} = 1.414$ (multi-sheet $1.362\text{–}1.379 > 1$).

---

## Summary of Prior Revision Round 1 Changes (Retained)

- **Suite 2:** Withdrew heavy-sheet staggered spin-singlet $\hat{\Delta}_{ss}$ protection (Mechanism 1) as a refutation of `2512.15845`, reporting all positive slab levels ($[0.02794, 0.13041]$ and $[0.07561, 0.37571]$), 2D-BZ LDOS collapse on $\Gamma$-FS ($3.666 \to 0.889$) and $A$-FS ($1.184 \to 1.167$), and breakdown of $\Gamma_-$ under generic $f+\text{ss}$ mixing ($E/\Delta_{\mathrm{bulk}} = 0.234\text{–}0.755$).
- **Suite 6:** Removed the invalid cross-sheet Zeeman parity-discriminant claim and replaced it with an apples-to-apples same-sheet audit showing $E_{1g}$ exhibits the same qualitative splitting anisotropy as $E_{2u}$ on the same strong-SOC $K$-FS ($\omega = 0.015$ for $\mathbf{H}\parallel c$, $\omega \le 0.003$ for $\mathbf{H}\perp c$, with $\sim 47\%$ height drop vs. $<0.1\%$).
- **Suites 3A & 4:** Replaced the empty $\alpha = 0$ $K$-FS control with pocket-depth-matched controls ($\mu = -4.6804, -2.0823$), fixed $\kappa = (\lambda_p/\xi_{\mathrm{expt}})(1+C_1)$ in the nonlinear 6-ODE domain-wall BVP, fixed the factor-of-2 in the $\mathbf{H}\parallel c$ tetracritical-point Landau-level coupling (cross-checked real vs. chiral to $10^{-15}$), and verified all bibliographic citations against primary arXiv sources.

---

## Runtime Hardening, Cross-BLAS Verification & Public-Copy Sync

1. **Runtime hardening (`217.8 s` judge $\to$ `71.05 s`, >3× speedup, 100% bit-identical):**
   - Pinned `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` via `os.environ.setdefault(...)` before `import numpy` to eliminate OpenBLAS thread contention on batched $8\times 8$ Sancho–Rubio matrix inversions.
   - Eliminated 10 duplicate 2D-BZ Sancho–Rubio passes in Suite 3B by computing standard and exact $\mathbf{k}_\parallel$-resolved Tersoff–Hamann weights in a single pass (`also_th=True`), and cached the mode-independent normal-state surface LDOS (`_NORM_CACHE`).
   - Verified `0` bytes difference across all 451 output lines vs. the unoptimized run, and verified `cd /tmp && python3 -I -W error /workspace/submission/PC-002064/verify.py` exits `0` with zero warnings under both default BLAS (`71.05 s`) and `OPENBLAS_CORETYPE=Nehalem` (`98.79 s`, identical physical numbers to the last printed digit).
2. **Synchronized `README.md`:** Added `/workspace/submission/PC-002064/README.md` synchronized 100% verbatim with the Revision Round 2 `SOLUTION.md`.

---

## Updated GitHub Issue #11692 Metadata & Fields (Ready-to-Paste Drop-In Replacements)

Each block below is synchronized 100% with the Revision Round 2 `SOLUTION.md` and `README.md`, contains zero stale Round 0/1 claims, and is sized strictly under GitHub's observed Issue field character caps so nothing truncates.

### Drop-in replacement for Issue Title

```text
[PC-2064] Partial result: Nonsymmorphic P6_3/mmc bulk E2u vs. E1g constraints and combined (0001) multi-sheet Andreev audit in UPt3
```

### Drop-in replacement for `### Which open part does this address?`

```markdown
This contribution addresses three core open components of the post-2025 PC-2064 dispute in nonsymmorphic $P6_3/mmc$ $\mathrm{UPt}_3$:

1. **Auditing all nonsymmorphic $(0001)$ Andreev mechanisms for odd-parity $E_{2u}$ against Dec 2025 STM (`2512.15845`):** Showing that (a) heavy-sheet staggered-singlet $\hat{\Delta}_{ss}$ fails under realistic $t'$, $\lambda_R$, and $f+\text{ss}$ mixing; (b) the single-band symmorphic exclusion does not automatically apply to an isolated $K$-point pocket (band 3 subsidiary pockets, whose experimental existence is debated per `1706.09614` & `0803.1155`); and (c) in the **combined $(\Gamma+A+K)$ $(0001)$ spectrum** with Tersoff–Hamann weights, pure-triplet $E_{2u}$ splits to $\omega\approx 0.0275\text{–}0.0300$ on $\Gamma_{\mathrm{mod}}$ (and gap-matched $\Gamma_{\mathrm{pub}}$) at $\lambda_R=1.0t$—or leaves only a weak split feature at $0.0050\text{–}0.0075$ on unscaled $\Gamma_{\mathrm{pub}}$—so the compatibility claim is **withdrawn**.
2. **Testing bulk $E_{2u}$ vs. $E_{1g}$ vs. $E_{1u}$ across A/B/C phases:** Multi-sheet GL $C_1$ dichotomy, nonlinear 6-ODE chiral domain-wall BVP (`2512.03908`), exact bulk $\mathbf{H}\parallel c$ tetracritical-point repulsion (`1812.09984`), and multi-sheet Pauli-limit node anti-correlation (`2301.11458`).
3. **Same-sheet $(0001)$ STM Zeeman audit:** Showing in-plane Zeeman splitting tracks Fermi-sheet Ising locking rather than bulk parity alone.
```

### Drop-in replacement for `### Earlier submissions this builds on`

```markdown
None outside Issue #11692 itself (sole submission for PC-2064 / PC-002064). Revision Round 2 updates Issue #11692 and synchronizes `PC-002064/README.md` with `SOLUTION.md` and `verify.py`.

**Relation to prior literature & earlier rounds:**
- **Bisset et al. (Dec 2025, `2512.15845`) & Kobayashi et al. (`1510.01411`):** Bisset et al. excluded $E_{2u}$ via a single-band symmorphic model. Round 1 withdrew heavy-sheet staggered-singlet $\hat{\Delta}_{ss}$ protection and the cross-sheet Zeeman parity discriminant; Round 2 computes the full combined $(\Gamma+A+K)$ $(0001)$ spectrum across five weighting schemes, withdraws compatibility of $E_{2u}$ with the observed ZBCP, limits the positive $(0001)$ finding strictly to *"the single-band exclusion does not automatically apply to the debated $K$-point pockets"*, and fixes band-index labeling (band-3 subsidiary $K$ pockets, not bands 4–5).
- **McMullan et al. (`0803.1155`), Yanase (`1606.08563`), Yanase & Shiozaki (`1706.09614`), Nomoto & Ikeda (`1607.02708`):** Mapped UPt$_3$'s 5-band FS (noting dHvA ambiguity of band-3 $K$-pockets vs. band-4 $\epsilon$ / Zwicknagl $H$-ellipsoids) and bulk/side-face topology, without computing combined multi-sheet $(0001)$ Andreev spectra or multi-sheet GL $C_1$ sign cancellation.
- **Sauls (`1812.09984`), Stewart (`1705.05593`), García-Campos et al. (`2512.03908`):** We add multi-sheet $P6_3/mmc$ $C_1$ (band-projected + full $4\times 4$ Matsubara Gor'kov), self-consistent nonlinear 6-ODE GL+Maxwell domain-wall profiles ($13.2\text{–}13.4\%$ core reduction, $\Delta B_{\mathrm{SQUID}}=6.95\text{–}7.95\,\mu\text{T}$ for $E_{1g}$ under Approx. (i)), and surface-screening-independent exact bulk $\mathbf{H}\parallel c$ tetracritical-point level repulsion ($\Delta T_{\mathrm{rep}}=28.13\text{–}28.89\,\text{mK}$ for $E_{1g}$ vs. $\le 1.39\text{–}2.07\,\text{mK}$ for $|C_1^{\mathrm{tot}}|\le 0.10$).
- **Suh et al. (`2301.11458`) & Bernat et al. (`2407.12698`):** We prove node-protection anti-correlation on the $A$-FS ($\Delta_{E_{1g}}\propto\sin k_z$ vanishes on $k_z=\pi/c$, raising $\langle\sin^2\theta\rangle_{E_{1g}}$ from $0.8060$ to $0.9512$ and forcing $(H_P^\parallel/H_P^\perp)_{E_{1g}}=1.286\text{–}1.379>1$ vs. observed $0.75$), while all $k_z$-odd $E_{2u}$ channels project strictly to $\tilde{\mathbf{d}}\parallel\hat{c}$.
```

### Drop-in replacement for `### Result`

```markdown
In the nonsymmorphic $P6_3/mmc$ (Wyckoff $2c$) two-sublattice BdG, Gor'kov, and 2D GL framework (`verify.py`: exit 0, `71.05 s`, `Nehalem` verified), we establish five results sharpening the bulk-$E_{2u}$ vs. $(0001)$-STM-$E_{1g}$ tension:

1. **Combined $(\Gamma+A+K)$ $(0001)$ Andreev audit & withdrawal of $E_{2u}$ ZBCP compatibility (Suites 2, 3A, 3B):**
   - *Single-sheet exception:* Symmorphic $(0001)$ exclusion of $E_{2u}$ (`2512.15845`) does not automatically apply to an isolated $K$-pocket (band-3 subsidiary pockets, debated per `1706.09614`/`0803.1155`), where $C_{3v}$ gives $|\mathbf{g}_R(\mathbf{K})|=|S(\mathbf{K})|=0$ and $|g_z(\mathbf{K})|=3\sqrt{3}/2$, protecting an isolated ZBCP ($\rho(0)/\rho_N=2.18\text{–}4.81$ at $\lambda_R=0.5t$; $1.81\text{–}2.73$ at $1.0t$ for $\alpha=0.6\text{–}1.2$; matched $\alpha=0$ controls drop to $0.22\text{–}1.08$).
   - *Negative combined $(\Gamma+A+K)$ result:* Summing $\Gamma+A+K$ with Tersoff–Hamann weights ($T_K/T_\Gamma=0.110$) across 5 schemes, pure-triplet $E_{2u}$ (`f0`, $D=0.06,\lambda_R=1.0$) on $\Gamma_{\mathrm{mod}}=(1,4,1,2,10)$ dips at $0$ and splits to **$\omega=0.0275\text{–}0.0300$** for both $\alpha=0.2,1.2$ ($N_k=24,36$; split at $0.0225\text{–}0.0275$ after HWHM $=0.006\text{–}0.010$; $0.0150$ at $\lambda_R=0.5$). Published $\alpha=0$ $\Gamma_{\mathrm{pub}}=(1,4,1,0,16)$ dips at $0$ with a weak split peak at $0.0050\text{–}0.0075$ only because $\Delta_{\max}=0.0160$; matching bulk $\Delta_{\max}=0.06$ splits $\Gamma_{\mathrm{pub}}+A+K$ to **$0.0200\text{–}0.0300$** ($0.0125$ raw `K_12`). Keeping a $\omega=0$ max requires $f_K\ge 0.332\text{–}0.483$ ($\lambda_R=0.5$) and **$f_K\ge 0.543\text{–}0.947$** ($\lambda_R=1.0$), vs. $E_{1g}$'s unsplit ZBCP ($6.35\text{–}12.95$) everywhere. Heavy-sheet $\hat{\Delta}_{ss}$ fails under $t',\lambda_R$ and $f+\text{ss}$ mixing (Suite 2).
2. **Multi-sheet GL $C_1$ dichotomy (Suite 4):** Across 7 FSs (+ $4\times 4$ Gor'kov), $E_{1g}$ ($+0.761\text{–}1.008$), $E_{1u}$ ($+0.667\text{–}0.997$), and $\hat{\Delta}_{ss}$ ($+0.768\text{–}0.998$) are positive; heavy-sheet $E_{2u}$ $\hat{\Delta}_f/\hat{\Delta}_{fd}$ are negative ($-0.031\text{ to }-0.200$), giving $|C_1^{\mathrm{tot}}|\to 0$ at $w_{\mathrm{pos}}\in[0.040,0.265]$ (zero at $0.140$).
3. **Chiral wall & $\mathbf{H}\parallel c$ tetracritical repulsion (Suite 4):** 6-ODE GL+Maxwell BVP gives $13.2\text{–}13.4\%$ reduction, $\Delta B_{\mathrm{SQUID}}=6.95\text{–}7.95\,\mu\text{T}$ for $E_{1g}$ under Approx. (i) of `2512.03908` (vs. $\pm 1.5\,\mu\text{T}$), and $\gamma_{\mathrm{wall}}=5.02\text{–}5.53\times 10^{-6}\,\text{J m}^{-2}$ at $|C_1|\le 0.15$. Surface-independent bulk $\mathbf{H}\parallel c$ Landau levels give $\Delta T_{\mathrm{rep}}=28.13\text{–}28.89\,\text{mK}$ ($25.72\text{–}39.65\,\text{mK}$ for $\epsilon_g\in[0.15,0.40]$) for $E_{1g}$ vs. $\le 1.39\text{–}2.07\,\text{mK}$ for $|C_1|\le 0.10$.
4. **Pauli-limit anti-correlation (Suite 5):** $\Delta_{E_{1g}}\propto\sin k_z$ zeroes $A$-FS $k_z=\pi/c$ pseudospin protection, giving $(H_P^\parallel/H_P^\perp)_{E_{1g}}=1.286\text{–}1.379>1$ (vs. $0.75$), while $k_z$-odd $E_{2u}$ gives pure $\tilde{\mathbf{d}}\parallel\hat{c}$.
5. **Same-sheet Zeeman audit (Suite 6):** On strong-SOC $K$-FS ($\alpha=1.2$), $E_{1g}$ also splits for $\mathbf{H}\parallel c$ ($0.015$) and stays near $0$ for $\mathbf{H}\perp c$ ($\le 0.003$, $\sim 47\%$ drop); $\mathbf{K}-\mathbf{K}'$ QPI and $(100)/(010)$ Möbius/Weyl arcs discriminate parity.
```

### Drop-in replacement for `### Sources used`

```markdown
All 25 sources were directly downloaded, opened, and verified from primary arXiv LaTeX/PDF sources:

1. G. J. McMullan et al., NJP 10, 053029 (2008) — `arXiv:0803.1155`
2. C. Pfleiderer, RMP 81, 1551 (2009), Sec. V.1.1 — `arXiv:0905.2625`
3. J. A. Sauls, Adv. Phys. 43, 113 (1994) — `arXiv:1812.09984`
4. G. R. Stewart, Adv. Phys. 66, 75 (2017), Sec. 4.2.3 — `arXiv:1705.05593`
5. Y. Machida et al., PRL 108, 157002 (2012) — `arXiv:1107.3082`
6. Y. Tsutsumi et al., JPSJ 81, 074717 (2012) — `arXiv:1202.1894`
7. S. Kittaka et al., JPSJ 82, 024707 (2013) — `arXiv:1212.3038`
8. P. Goswami & A. H. Nevidomskyy, PRB 92, 214504 (2015) — `arXiv:1403.0924`
9. S. Kobayashi, Y. Tanaka & M. Sato, PRB 92, 214514 (2015) — `arXiv:1510.01411`
10. Y. Yanase, PRB 94, 174502 (2016) — `arXiv:1606.08563`
11. S. Kobayashi, Y. Yanase & M. Sato, PRB 94, 134512 (2016) — `arXiv:1607.01862`
12. T. Nomoto & H. Ikeda, PRL 117, 217002 (2016) — `arXiv:1607.02708`
13. F. Lambert et al., PRL 118, 087004 (2017) — `arXiv:1608.07946`
14. S. Tamura et al., PRB 95, 104511 (2017) — `arXiv:1610.09634`
15. W. J. Gannon et al., PRB 96, 041111(R) (2017) — `arXiv:1705.08098`
16. Y. Yanase & K. Shiozaki, PRB 95, 224514 (2017) — `arXiv:1706.09614`
17. Z. Wang et al., PRB 96, 174511 (2017) — `arXiv:1708.09781`
18. C. Triola & A. M. Black-Schaffer, PRB 97, 064505 (2018) — `arXiv:1712.03021`
19. S. Sumita & Y. Yanase, PRB 97, 134512 (2018) — `arXiv:1801.03293`
20. K. E. Avers et al., Nat. Phys. 16, 531 (2020) — `arXiv:1812.05690`
21. K. E. Avers et al., Front. Electron. Mater. 2, 878308 (2022) — `arXiv:2202.08878`
22. H. G. Suh et al., PRR 5, 033204 (2023) — `arXiv:2301.11458`
23. T. Bernat, J. S. Meyer & M. Houzet, PRB 110, 214518 (2024) — `arXiv:2407.12698`
24. P. García-Campos et al., arXiv (Dec 2025 / Jul 2026) — `arXiv:2512.03908`
25. R. Bisset et al., arXiv (Dec 2025) — `arXiv:2512.15845`
```
(Full titles and direct URLs are given in `SOLUTION.md` and `README.md` under `## Sources`.)
