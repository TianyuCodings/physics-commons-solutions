# Revision Summary for PC-4262 (Issue #11931, Revision Round 2)

## Reviewer Request (Quoted Verbatim from Issue #11931, Comment 4)

> 1. In Sec. 3 and Result item 3, your 8x8 true-vortex Fock runs (Emery_D2, p=0.12) sample only r/t=0.20 and 0.50; with verify.py's own functions, r/t=0.25 and 0.30 give bare antinodal gaps of about 36-37 meV (smallest peak energy on the whole antinodal cut, denser 10x10 grid for mu) with nodal gaps of 0-3 meV. Please scan r/t, and revise the 29 meV maximum, the 'sub-35 meV ceiling' and the companion-order conclusion accordingly, saying whether they now rest on the Z_ARPES rescaling.

---

## Point-by-Point Response & Exact Old vs. New Numbers

### 1. Dense $r/t$ scan on converged $10\times 10$ (and $12\times 12, 16\times 16$, continuum) $\mu$ grids and unclipped whole-cut unfolding

- **What was wrong in Round 1**:
  - `Emery_D2` $8\times 8$ ($P=4$) true-vortex Fock runs at $p=0.12$ sampled only $r/t = 0.20$ and $0.50$, computed $\mu$ on a coarse $4\times 4$ mini-BZ grid ($32\times 32$ effective primitive BZ), clipped the spectral window at $\omega \in [-0.25, +0.25]\text{ eV}$, and zoomed only around $\max A(\mathbf{k},0)$. At $r/t = 0.24\text{--}0.28$, a weak folded shadow band crosses $E_F$ at $s\approx +0.22$ ($A(0)/A_0 = 0.210$ at $r/t=0.25$) while the true dominant quasiparticle peak at $s=+0.22$ lies at $\omega_{\rm hole} = -355.0\text{ meV}$ (outside $[-0.25,+0.25]\text{ eV}$), causing the clipped window to misreport the antinodal gap at $s=+0.22$.
- **What Round 2 computes (`verify.py` Pillars 3B–3E)**:
  - Upgraded `compute_sc_mu` to a **denser $10\times 10$ mini-BZ grid** for all $8\times 8$ supercells ($80\times 80$ effective primitive BZ, using runtime-verified exact $D_4$ 8-fold IBZ symmetry to $<10^{-11}$ for speed without approximation), and explicitly verified convergence across $4\times 4$, $10\times 10$, $12\times 12$, $16\times 16$, and Fermi-smeared $10\times 10$ ($k_B T = 5\text{ meV}$) grids at $r/t = 0.24, 0.25, 0.27, 0.30, 0.50$.
  - Upgraded spectral unfolding to the **unclipped full window $\omega \in [-1.0, +1.0]\text{ eV}$** across the **entire antinodal cut** ($s\in[-0.30, +0.35]$) and **entire nodal cut** ($s\in[0.25, 0.60]$) with local fine refinement around both $s_{\rm mg}$ and $s_{k_G}$.
  - Executed a **19-point dense $r/t$ scan** ($r/t \in \{0.05, 0.10, 0.15, 0.20, 0.22, 0.23, 0.24, 0.25, 0.26, 0.27, 0.28, 0.30, 0.32, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60\}$) on `Emery_D2` $8\times 8$ ($P=4$) true-vortex Fock ($p=0.12$), plus cross-model scans of `Emery_D2 dp`, `Emery_D2 sym`, dense `Weber14_Cu4s` Fock ($r/t \in \{0.20, 0.25, 0.30, 0.35, 0.40, 0.42, 0.43, 0.45, 0.50\}$) & `dp`, `Weber09_LDA` Fock, period scans ($P=2,3,4,5$), fixed- and drifting-$r/t$ doping scans ($p=0.08, 0.10, 0.12, 0.15$), non-uniform $Z$ checks ($H(Zt, Z\Delta; r)$ and $H(Zt, \Delta; r)$), $\gamma = 5\text{ vs }20\text{ meV}$ checks, supercell-internal $M_c$ calibration, disordered $10\times 10$ ($\xi=2.5a$) Fock $r/t=0.25$ runs, and exact $f=0.16$ hybrid Biot-Savart NMR evaluation (fixing the `f=0.25` mismatch in Pillar 4C).

### 2. Withdrawal of the `29 meV` maximum and bare `'sub-35 meV ceiling'` (Old vs. New Numbers)

| Quantity (`Emery_D2` $P=4$ $8\times 8$, $p=0.12$, unless noted) | Round 1 (old, $4\times 4$ $\mu$, clipped window) | Round 2 (new, $10\times 10$ $\mu$, unclipped whole cut) |
|---|---|---|
| Bare max $\Delta_{\rm AN}$ with gapless coherent node ($\Delta_{\rm N}\le 5\text{ meV}$, $A_{\rm N}/A_0\ge 0.40$) | **23.0 meV** (`dp` $\Phi=0.40$; Fock $0.20$ gave `17.0 meV`) | **37.0 meV** at $r/t=0.24$ (`N=3.0 meV`), **36.0 meV** across $r/t=0.23, 0.25\text{--}0.27$ (`N=1.0–3.0 meV`; converges to **38–39 meV** on $16\times 16$ / continuum $k_B T=5\text{ meV}$) |
| `Fock r/t=0.23, 0.24` bare $\Delta_{\rm AN}$ / $\Delta_{\rm N}$ | *Not sampled* | `0.23`: **36.0 / 3.0 meV** ($A_{\rm N}/A_0=0.642$); `0.24`: **37.0 / 3.0 meV** ($10\times 10$), **38/4** ($12\times 12, 10\times 10+5\text{ meV}$), **39/5** ($16\times 16$) |
| `Fock r/t=0.25` bare $\Delta_{\rm AN}$ / $\Delta_{\rm N}$ | *Not sampled* | **36.0 / 2.0 meV** ($10\times 10$); **35/0** ($12\times 12$), **39/4** ($16\times 16$), **38/4** ($10\times 10+5\text{ meV}$); $\gamma=5\text{ meV}$ gives **36.0 meV** ($A_{\rm mg}/A_0=0.013$) |
| `Fock r/t=0.30` bare $\Delta_{\rm AN}$ / $\Delta_{\rm N}$ | *Not sampled* | **30.0 / 3.0 meV** ($10\times 10$ refined at $s=+0.108$; $37.0\text{ meV}$ at $s=+0.100$); **34/0 meV** ($12\times 12, 16\times 16, 10\times 10+5\text{ meV}$); **36/2 meV** ($4\times 4$) |
| `Fock r/t=0.50` bare $\Delta_{\rm AN}$ / $\Delta_{\rm N}$ | **29.0 / 6.0 meV** (claimed overall max) | **36.0 / 42.0 meV** ($10\times 10$), **39.0 / 44.0 meV** ($16\times 16$) — node gapped *more* than antinode ($A_{\rm N}/A_0=0.076$) |
| `Fock r/t=0.55, 0.60` bare $\Delta_{\rm AN}$ / $\Delta_{\rm N}$ | *Not sampled* | **41.0 / 42.0 meV** ($r/t=0.55$, $A_{\rm N}/A_0=0.034$), **47.0 / 2.0 meV** ($r/t=0.60$, crushed node $A_{\rm N}/A_0=0.137$) |
| `Emery_D2 dp` $\Phi=0.30, 0.40$ bare $\Delta_{\rm AN}$ / $\Delta_{\rm N}$ | `20.0/5.0`, `23.0/3.0 meV` | **23.0 / 1.0 meV** ($\Phi=0.30$), **16.0 / 5.0 meV** ($\Phi=0.40$); never exceeds $23\text{ meV}$ bare across $\Phi\in[0.20,1.20]$ |
| `Weber14_Cu4s` Fock $r/t=0.40\text{--}0.45$ / `dp` $\Phi=1.20\text{--}1.40$ | `dp` $\Phi=1.20$: `21.0 / 0.0 meV` | Fock peaks at $r/t=0.43$: **40.0 / 0.0 meV** ($Z_{\rm occ}=11.0, Z_{v_{\rm mid}}=24.2\text{ meV}$, crushed $A_{\rm N}/A_0=0.115$); `dp` $\Phi=1.20$: **25.0 / 0.0 meV**; $\Phi=1.30, 1.40$: **49/58, 50/115 meV** |
| `Weber09_LDA` Fock $r/t\in[0.20,0.50]$ | *Not sampled* | $\le$ **13.0 meV** bare ($Z_{v_{\rm mid}}\Delta_{\rm AN}\le 5.4\text{ meV}$) |
| Pure-Peierls `sym` ($\Phi_\triangle=0.735$, no bond-amplitude mod) | *Not tested* | **36.0 / 2.0 meV** — matches Fock $r/t=0.25$ identically |
| Period commensuration ($r/t=0.25$, $P=2,3,4,5$) | *Not tested* | **0.0 ($P=2$), 11.0 ($P=3$), 36.0 ($P=4$), 5.0 meV ($P=5$)** |
| Disordered $10\times 10$ ($\xi=2.5a$, 4 seeds, Fock $r/t=0.25$) | *Not tested* | Collapses from `36.0` to **3.0 $\pm$ 2.5 meV** ($A_{\rm mg}/A_0=0.540$ vs $A_{\rm N}/A_0=0.363$) |
| Doping trend ($P=4$, fixed $r/t=0.25$; drifting $r/t$) | *Not tested* | Fixed $r/t=0.25$: **4.0, 24.0, 36.0, 4.0 meV** ($p=0.08, 0.10, 0.12, 0.15$). Drifting $r/t$: **54.0** ($p=0.10, r/t=0.32$, $Z_{\rm occ}=14.5, Z_{v_{\rm mid}}=18.7$) and **64.0 meV** ($p=0.08, r/t=0.40$, $Z_{\rm occ}=17.2, Z_{v_{\rm mid}}=22.2$, crushed $A_{\rm N}/A_0=0.204$, $|\Phi_{\mathrm{Cu_4O_4}}|=3.04\text{ rad}$) |
| Non-uniform $Z=0.347$ at $r/t=0.25$ (keeping $r$ bare) | *Not tested* | $H(Zt, Z\Delta; r)$: **24.0 / 60.0 meV** ($A_{\rm N}/A_0=0.113$); $H(Zt, \Delta; r)$: **0.0 / 74.0 meV** ($A_{\rm N}/A_0=0.156$) |
| Hybrid $20\times 20$ ($f=0.16$) Biot-Savart NMR (core / bulk) | Computed at $f=0.25$ in code | Exact $f=0.16$: YBCO **155.8 (519$\times$) / 69.0 G (230$\times$)**, Hg1201 **97.1 (243$\times$) / 31.4 G (79$\times$)**, O2 **363.1 / 199.8 G** |

### 3. Explicit Statement on Matched $Z_{\rm ARPES}$ Rescaling and Revised Companion-Order Conclusion

- **Explicit answer to the reviewer**: **Yes—the sub-$35\text{ meV}$ ceiling now rests directly on matched $Z_{\rm ARPES}$ quasiparticle bandwidth/velocity rescaling** (stated plainly in the title, `## Result`, `## Which open part`, `## Derivation` Sec. 2, 3 & 5, `## Comparison with known results`, and `README.md`).
  - Bare ($Z=1$) $8\times 8$ Fock and `sym`-Peierls vortices in `Emery_D2` **do** reach $36\text{--}39\text{ meV}$ at $p=0.12$ ($r/t=0.23\text{--}0.27$) with gapless coherent nodes ($0\text{--}3\text{ meV}$), `Weber14_Cu4s` Fock reaches $40.0\text{ meV}$ bare at $r/t=0.43$ (crushed $A_{\rm N}/A_0=0.115$), and drifting-$r/t$ underdoped `Emery_D2` reaches $54\text{--}64\text{ meV}$ bare ($p=0.10, 0.08$, crushed $A_{\rm N}/A_0=0.204$).
  - **Matched ARPES/DMFT calibration of $Z_{\rm ARPES}$** (fixing the earlier occupied-vs-total bandwidth mismatch `1.35/3.99` and incorrect `cond-mat/0208504` nodal velocity attribution): in `Emery_D2`, matching the coherent occupied ARPES band bottom $0.50\text{ eV}$ (`cond-mat/0607319`, whose high-energy $1.35\text{ eV}$ scale matches bare LDA $W_{\rm occ}=1.42\text{ eV}$ with ratio $0.95$) against $W_{\rm occ}^{\rm bare}=1.86\text{ eV}$ gives **$Z_{\rm occ} = 0.268$** (`0.352, 0.268, 0.276` across the 3 models); matching Vishik et al.'s laser-ARPES (`1002.2630`) near-$E_F$ ($0\text{--}7\text{ meV}, p\approx 0.12$) nodal velocity $1.40\text{ eV}\cdot\text{\AA}$ and conservative $30\text{--}40\text{ meV}$ universal velocity $1.80\text{ eV}\cdot\text{\AA}$ against $v_{F,\rm N}^{\rm bare}=5.18\text{ eV}\cdot\text{\AA}$ gives **$Z_{v_F} = 0.270$** (matching $Z_{\rm occ}$ to $<1\%$) and conservative **$Z_{v_{\rm mid}} = 0.347$** (`0.413, 0.347, 0.606`), alongside three-band LDA+DMFT $Z_{\rm DMFT}\approx 0.20\text{--}0.24$ (`1005.3100`).
  - Under these matched $Z$ values, the $p=0.12$ bare $36\text{--}39\text{ meV}$ peak scales to **$7.9\text{--}8.6\text{ meV}$** ($Z_{\rm DMFT}=0.22$), **$9.7\text{--}10.5\text{ meV}$** ($Z_{\rm occ}/Z_{v_F}$), or **$12.5\text{--}13.5\text{ meV}$** (conservative $Z_{v_{\rm mid}}$; staying $\le 25.0\text{--}26.4\text{ meV}$ even at above-kink $Z_{\rm hi}=0.58\text{--}0.68$, `cond-mat/0102227`, `1002.2630`; reaching $35\text{ meV}$ at $p=0.12$ requires $Z_{\min} = 0.90\text{--}0.95$). Non-uniform kinetic-only scaling ($t\to Zt$, bare $r$) leaves $\Delta_{\rm AN} \le 24\text{ meV}$ ($0\text{ meV}$ if $\Delta$ stays bare) while opening a $60\text{--}74\text{ meV}$ nodal gap. Renormalized orbital-moment ceilings drop to $0.0080\text{--}0.0204\,\mu_B$ ($Z_{\rm occ}$, $5\text{--}23\times$ below YBCO $0.105\text{--}0.181\,\mu_B$) and $0.0176\text{--}0.0264\,\mu_B$ ($Z_{v_{\rm mid}}$, $4\text{--}10\times$ below).
- **Revised companion-order conclusion**: No longer relies on a bare $Z=1$ sub-$35\text{ meV}$ obstruction. Instead it rests explicitly on: (1) matched $Z_{\rm ARPES}$ renormalization (for both the antinodal gap and the $4\text{--}10\times$ / $5\text{--}23\times$ orbital-moment shortfall, supplemented by non-uniform kinetic-only checks), (2) the severe commensuration and disorder fragility of the $P=4$ resonance (collapsing at $P=2,3,5$, in short-range $\xi=2.5a$ disorder to $3.0\pm 2.5\text{ meV}$, and relying on unphysical $\pm 0.98\text{--}2.33\text{ rad}$ inter-cell $\mathrm{Cu_4O_4}$ plaquette fluxes at $p=0.12$ / $\pm 3.04\text{ rad}$ at $p=0.08$, plus a weak folded shadow crossing at $s\approx +0.22$), (3) the four-flaw refutation of `1903.04699`, (4) vortex Biot-Savart NMR amplification ($242\text{--}519\times$ bounds), and (5) static $(\mathbf{k},-\mathbf{k})$ $d$-wave pair-breaking sensitivity (plus the Hg1201-UD55 `< 1.7 mbarn` D7 upper bound, `2412.03524`).

### 4. Citation Audit, Full Inline Citation Coverage & Stale README / Live Issue Sync

- Verified all **27 references** against arXiv API metadata and downloaded/opened every paper locally, fixing 5 citation errors from Round 1 plus adding the primary velocity/kink sources:
  - #5 (`2302.01870`): fixed author list to `D. Bounoua, Y. Sidis, M. Boehm, P. Steffens, T. Loew, L. S. Guo, J. Qian, X. Yao, and P. Bourges`.
  - #22 (`1906.08280`): fixed first-author initial `A. Sarkar` $\to$ `S. Sarkar`.
  - #13 (`1304.6415`), #6 (`cond-mat/0507214`), #8 (`0803.3983`), #9 (`1305.7275`): aligned exact arXiv titles.
  - Added and directly cited opened sources #23 (`cond-mat/0208504`), #24 (`cond-mat/0607319`), #25 (`1005.3100`), #26 (`1002.2630`, Vishik et al. PRL 2010), and #27 (`cond-mat/0102227`, Lanzara et al. Nature 2001), and ensured all 27 sources (including #6, #7, #15 `cond-mat/0509210`, #16) are cited inline in `SOLUTION.md`.
- Wrote an updated `README.md` superseding the stale Round-0 `README.md` at pinned commit `11956da37a9a6b0f9cfa0b70982e48b7430ee38e`.
- Verified `(cd /tmp && python3 -W error /workspace/submission/PC-004262/verify.py)` exits `0` with zero warnings in **144.01 s** (stdlib + `numpy` + `scipy`, offline), embedded its verbatim stdout in `SOLUTION.md`, and sized every field below strictly under GitHub Issue truncation limits.

---

## Updated GitHub Issue Fields (For Synchronizing Issue #11931 Completely)

### Title
[PC-4262] Partial result: Modulated three-band loop-current supercells reach 36–39 meV bare antinodal gaps only in fine-tuned P=4 Fock/sym resonances and fall below 35 meV after Z_ARPES renormalization

### Which open part does this address?
Problem PC-4262 (`2103.13295` Sec. 4.2; `2602.17311` Sec. 5) asks: since uniform $\mathbf{q}=0$ $\Theta_{II}$ loop currents do not open the cuprate pseudogap, **(1)** does spatial modulation (Varma's $2P\times 2P$ supercell or Bounoua et al.'s $\mathbf{q}=1/2$ hybrid vortex texture) open the antinodal pseudogap while preserving nodal arcs, or **(2)** is the near-$\mathbf{q}=0$ PND signal a companion to another gap mechanism?

**Established (partial result):** (1) Four-flaw refutation of `1903.04699`; (2) Exact three-band calibration (all-bond $M_{c,\max}$, matched $Z_{\rm ARPES}$, $Z$-invariant $\delta\varepsilon_{\rm odd}/M_c$), discrete Stokes Curl–Flux Theorem, Squires audit of `2602.17311` Sec. 3.3, vortex neutron selection rule ($f=0.16 \Rightarrow I_0/I_{1/2}=11.7$), and vortex NMR amplification; (3) Converged ($10\times 10\text{--}16\times 16$) unfolding showing bare $P=4$ Fock/`sym` vortices reach $36\text{--}39\text{ meV}$ at $p=0.12$ ($r/t=0.23\text{--}0.27$) with gapless nodes, while the sub-$35\text{ meV}$ ceiling rests on matched $Z_{\rm ARPES}$ plus $P=4$ commensuration/disorder fragility; (4) Static $(\mathbf{k},-\mathbf{k})$ $d$-wave pair-breaking bound.

**Remaining open:** Strong-coupling vertex/Mott mechanisms beyond static band unfolding (and non-uniform bond-current states), PDW coexistence, high-sensitivity low-doping PND (`2412.03524`, YBCO$_{6.4}$), and 3D apical-O / mother-state identification.

### Earlier submissions this builds on
None outside this issue thread: GitHub search for `"[PC-4262]"` in `OpenRSI-Foundation/physics-commons` returns only Issue #11931 (earlier rounds of this submission; this Round-2 revision withdraws the `29 meV` bare maximum and bare sub-$35\text{ meV}$ ceiling after densely scanning $r/t$ on converged $10\times 10\text{--}16\times 16$ $\mu$ grids with unclipped whole-cut unfolding across all three models and dopings $p=0.08\text{--}0.15$, explicitly establishes that the sub-$35\text{ meV}$ ceiling now rests on matched $Z_{\rm ARPES}$ rescaling alongside $P=4$ commensuration/disorder fragility, fixes bibliographic/calibration inaccuracies, and supersedes the stale round-0 `README.md`).

### Result
Across a dense parameter, model, coupling, and $\mu$-grid-converged scan of modulated $\Theta_{II}$ orbital loop-current textures (`cond-mat/0201036`, `cond-mat/0507214`) in the three-band $\mathrm{CuO}_2$ Emery models (`0803.3983`, `1106.6060`, `1305.7275`) and Varma's supercell model (`1903.04699`), **we withdraw our earlier $29\text{ meV}$ bare maximum and bare sub-$35\text{ meV}$ ceiling**: on a converged $10\times 10$ mini-BZ $\mu$ grid ($80\times 80$ effective primitive BZ) with unclipped whole-cut unfolding ($\omega \in [-1,+1]\text{ eV}$), **bare ($Z=1$) $8\times 8$ ($P=4$) true-vortex Fock supercells in `Emery_D2` at $p=0.12$ DO reach the bottom of the observed $35\text{--}75\text{ meV}$ cuprate antinodal pseudogap**—opening bare antinodal gaps of **$\Delta_{\rm AN} = 36.0\text{--}37.0\text{ meV}$** across $r/t \in [0.23, 0.27]$ (`36.0` at $r/t=0.23, 0.25\text{--}0.27$, `37.0` at $r/t=0.24$, converging to `38–39 meV` on $16\times 16$ / continuum grids; `30 meV` on $10\times 10$ and `34 meV` on $12\times 12\text{--}16\times 16$ at $r/t=0.30$) with gapless coherent nodes (**$\Delta_{\rm N} = 0\text{--}3\text{ meV}$**, $A_{\rm N}/A_0 = 0.55\text{--}0.64$). Likewise, `Weber14_Cu4s` Fock $P=4$ peaks at `40.0 meV` bare at $r/t=0.43$ (crushed $A_{\rm N}/A_0=0.115$), and underdoped `Emery_D2` $P=4$ with larger $r/t$ reaches `54–64 meV` bare ($p=0.10, 0.08$, crushed $A_{\rm N}/A_0=0.204$). Consequently, **the sub-$35\text{ meV}$ ceiling now rests directly on matched ARPES renormalization $Z_{\rm ARPES}$**: in `Emery_D2`, the coherent occupied ARPES band bottom $Z_{\rm occ}=0.50/1.86=0.268$ (`cond-mat/0607319`), near-$E_F$ nodal velocity $Z_{v_F}=1.40/5.18=0.270$ (`1002.2630`), conservative universal velocity $Z_{v_{\rm mid}}=1.80/5.18=0.347$ (`1002.2630`), and LDA+DMFT $Z_{\rm DMFT}\approx 0.20\text{--}0.24$ (`1005.3100`) scale the $p=0.12$ peak to **$9.7\text{--}10.5\text{ meV}$** ($Z_{\rm occ}/Z_{v_F}$) or **$12.5\text{--}13.5\text{ meV}$** ($Z_{v_{\rm mid}}$; $\le 25.0\text{--}26.4\text{ meV}$ even at above-kink $Z_{\rm hi}=0.58\text{--}0.68$, `cond-mat/0102227`; reaching $35\text{ meV}$ at $p=0.12$ requires $Z_{\min}=0.90\text{--}0.95$; non-uniform kinetic-only $t\to Zt$ gives $\Delta_{\rm AN}\le 24\text{ meV}$ with a $60\text{--}74\text{ meV}$ nodal gap; underdoped renormalized gaps stay $14.5\text{--}22.2\text{ meV}$ vs. $50\text{--}75\text{ meV}$ observed, `1209.6514`). Together with severe $P=4$ commensuration/disorder fragility (collapsing to $0\text{--}5\text{ meV}$ at $P=2,5$, $3.0\pm 2.5\text{ meV}$ in $\xi=2.5a$ disorder, and relying on $\pm 0.98\text{--}2.33\text{ rad}$ inter-cell $\mathrm{Cu_4O_4}$ fluxes, up to $\pm 3.04\text{ rad}$ at $p=0.08$), four flaws in `1903.04699`, the $4\text{--}10\times$ ($Z_{v_{\rm mid}}$) / $5\text{--}23\times$ ($Z_{\rm occ}$) orbital-moment shortfall vs. Squires-calibrated YBCO PND, vortex NMR amplification ($242\text{--}519\times$), and $(\mathbf{k},-\mathbf{k})$ pair-breaking sensitivity, our results **continue to motivate a companion-order interpretation**—explicitly resting on **matched $Z_{\rm ARPES}$ renormalization, commensuration/disorder fragility, and moment/NMR constraints** rather than a bare $Z=1$ sub-$35\text{ meV}$ obstruction.

### Claim
partial result

### Sources used
1. P. Bourges, D. Bounoua, Y. Sidis, C. R. Phys. 22, 7 (2021) https://arxiv.org/abs/2103.13295
2. D. Bounoua, W. Liège, Y. Sidis, P. Bourges, IJMPB (2026) https://arxiv.org/abs/2602.17311
3. C. M. Varma, PRB 99, 224516 (2019) https://arxiv.org/abs/1903.04699
4. D. Bounoua et al., Commun. Phys. 5, 268 (2022) https://arxiv.org/abs/2111.00525
5. D. Bounoua, Y. Sidis, M. Boehm, P. Steffens, T. Loew, L. S. Guo, J. Qian, X. Yao, P. Bourges, PRB 108, 214408 (2023) https://arxiv.org/abs/2302.01870
6. C. M. Varma, PRB 73, 155113 (2006) https://arxiv.org/abs/cond-mat/0507214
7. M. E. Simon, C. M. Varma, PRL 89, 247003 (2002) https://arxiv.org/abs/cond-mat/0201036
8. C. Weber, A. Läuchli, F. Mila, T. Giamarchi, PRL 102, 017005 (2009) https://arxiv.org/abs/0803.3983
9. C. Weber, T. Giamarchi, C. M. Varma, PRL 112, 117001 (2014) https://arxiv.org/abs/1305.7275
10. M. H. Fischer, E.-A. Kim, PRB 84, 144502 (2011) https://arxiv.org/abs/1106.6060
11. E. Berg, C.-C. Chen, S. A. Kivelson, PRL 100, 027003 (2008) https://arxiv.org/abs/0710.0113
12. S. Lederer, S. A. Kivelson, PRB 85, 155130 (2012) https://arxiv.org/abs/1112.1755
13. A. M. Mounce et al., PRL 111, 187003 (2013) https://arxiv.org/abs/1304.6415
14. T. Wu et al., Nat. Commun. 6, 6438 (2015) https://arxiv.org/abs/1404.1617
15. B. Fauqué et al., PRL 96, 197001 (2006) https://arxiv.org/abs/cond-mat/0509210
16. L. Mangin-Thro, Y. Sidis, A. Wildes, P. Bourges, Nat. Commun. 6, 7705 (2015) https://arxiv.org/abs/1501.04919
17. Z. W. Anderson et al., npj Quantum Mater. 10, 93 (2025) https://arxiv.org/abs/2412.03524
18. M. R. Norman et al., Nature 392, 157 (1998) https://arxiv.org/abs/cond-mat/9710163
19. I. M. Vishik et al., PNAS 109, 18332 (2012) https://arxiv.org/abs/1209.6514
20. D. F. Agterberg, D. S. Melchert, M. K. Kashyap, PRB 91, 054502 (2015) https://arxiv.org/abs/1406.4959
21. M. S. Scheurer, S. Sachdev, PRB 98, 235126 (2018) https://arxiv.org/abs/1808.04826
22. S. Sarkar, D. Chakraborty, C. Pépin, PRB 100, 214519 (2019) https://arxiv.org/abs/1906.08280
23. A. Damascelli, Z.-X. Shen, Z. Hussain, RMP 75, 473 (2003) https://arxiv.org/abs/cond-mat/0208504
24. J. Graf et al., PRL 98, 067004 (2007) https://arxiv.org/abs/cond-mat/0607319
25. C. Weber, K. Haule, G. Kotliar, PRB 82, 125107 (2010) https://arxiv.org/abs/1005.3100
26. I. M. Vishik et al., PRL 104, 207002 (2010) https://arxiv.org/abs/1002.2630
27. A. Lanzara et al., Nature 412, 510 (2001) https://arxiv.org/abs/cond-mat/0102227
