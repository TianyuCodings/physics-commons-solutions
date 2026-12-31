# Revision Summary for PC-000516 (Issue #12604)

**Proposed Revised Issue Title:**
- **Old title:** `[PC-516] Solution: No-go ceiling for homogeneous carrier-mediated room-temperature ferromagnetism in dilute oxides; x_eff max 0.0294 at x=1/13`
- **New title:** `[PC-516] Solution: Conditional carrier/BMP bounds, exact s <= 5 fcc/hcp AF cluster statistics, and non-circular diagnostic protocol for dilute magnetic oxides`

Every numbered reviewer request on Issue #12604 has been addressed thoroughly across [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py), supported by 7 newly opened electronic-structure, transport, and cluster-enumeration sources documented in `work/PC-000516/literature.md` (total 24 opened sources; removed the unread `Ney 2010 Materials` entry and corrected the `Ney et al. 2011 NJP` author list directly from the PDF).

---

## Request 1: Conditional Framing of Room-Temperature No-Go, Per-Oxide Parameter Caps, and Sensitivity Analysis

> *Reviewer request:* "Please state the room-temperature no-go as conditional on your parameter caps everywhere, including the title and Claim section, and either justify those caps for each oxide or drop 'rigorous' and 'rules out': in your own formula with $n = 5\times 10^{20}\text{ cm}^{-3}$ and $N_0 = 2.5\times 10^{28}\text{ m}^{-3}$, the 24.9 K bound becomes about 99 K for $|N_0\alpha| = 1\text{ eV}$ and about 313 K if $m^*/m_0 = 10$ as well."

### Changes Made
1. **Conditional phrasing everywhere (and removal of unconditional "rigorously rules out"):**
   - Removed the unconditional "No-go ceiling" claim from the title and removed "rigorously rules out" / unconditional "rules out" across `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
   - Explicitly stated in `## Result`, `## Claim`, and `## Derivation §1` that the 3D Zener/RKKY and 1s-BMP ceilings are **conditional** on the single-parabolic-band / hydrogenic-1s Hamiltonians and per-oxide conduction-band parameter caps, and that the parabolic Zener formula itself exceeds $300\text{ K}$ if $|N_0\alpha| \gtrsim 1\text{ eV}$ and coherent $m^*/m_0 \gtrsim 10$ coexist.
2. **Exact parameter-sensitivity verification (reproducing the reviewer's check):**
   - Added a dedicated sensitivity table in `## Derivation §1` and `verify.py` (Pillar 1D) at $n_c = 5\times 10^{20}\text{ cm}^{-3}$, $N_0 = 2.5\times 10^{28}\text{ m}^{-3}$, conservative **full $x = 0.05$** (no low-$T$ AF-singlet suppression at $300\text{ K}$), $S = 5/2$, $A_F = 1.2$, $g_v = 1$:
     - Baseline ($|N_0\alpha| = 0.5\text{ eV}, m^*/m_0 = 1.5$): $T_F^{\rm FD} = \mathbf{24.86\text{ K}}$ (previously reported as $24.9\text{ K}$).
     - $|N_0\alpha| = 1.0\text{ eV}, m^*/m_0 = 1.5$: $T_F^{\rm FD} = \mathbf{99.20\text{ K}}$ (matches reviewer's $\approx 99\text{ K}$).
     - $|N_0\alpha| = 0.5\text{ eV}, m^*/m_0 = 10.0$: $T_F^{\rm FD} = \mathbf{130.32\text{ K}}$.
     - $|N_0\alpha| = 1.0\text{ eV}, m^*/m_0 = 5.0$: $T_F^{\rm FD} = \mathbf{260.65\text{ K}}$.
     - $|N_0\alpha| = 1.0\text{ eV}, m^*/m_0 = 10.0$: $T_F^{\rm FD} = \mathbf{312.57\text{ K}}$ (matches reviewer's $\approx 313\text{ K}$; drops to $270.72\text{ K}$ at rutile TiO$_2$'s actual cation density $N_0 = 3.2035\times 10^{28}\text{ m}^{-3}$; without Fermi-liquid enhancement at $A_F = 1.0$, baseline/extreme shift to $20.72 / 281.33\text{ K}$).
3. **Material-by-material justification of conduction-band caps (replacing the blanket $m^* \le 1.5\,m_0$ sweep):**
   - **ZnO** (Kaspar et al. 2008; Dietl & Ohno 2014; Papierska et al. 2016 `arXiv:1603.01123`): $N_0 = 4.200\times 10^{28}\text{ m}^{-3}, m_e^* = 0.24\text{--}0.30\,m_0, |N_0\alpha| = 0.25\text{--}0.57\text{ eV}, n_c = 5.4\times 10^{20}\text{ cm}^{-3} \implies T_F^{\rm FD} = \mathbf{0.61\text{--}3.95\text{ K}}$.
   - **SnO$_2$** (Li, Graziosi & Neophytou 2022 `arXiv:2211.05211`): $N_0 = 2.791\times 10^{28}\text{ m}^{-3}, m_{\rm DOS,e} = 0.2305\,m_0 \implies \mathbf{3.42\text{ K}}$ ($0.50\text{ eV}$) / $\mathbf{17.82\text{ K}}$ ($1.00\text{ eV}, m^* = 0.30\,m_0$).
   - **Anatase TiO$_2$** (Kang & Hybertsen 2010 `arXiv:1006.4085`; Moser et al. 2013 `arXiv:1303.5640`): $N_0 = 2.936\times 10^{28}\text{ m}^{-3}$, bare $m_{\rm DOS,b} = 0.855\,m_0$, ARPES Fröhlich large-polaron $m_{\rm DOS}^* = 1.424\,m_0 \implies \mathbf{20.10\text{ K}}$ ($0.50\text{ eV}$) / $\mathbf{80.29\text{ K}}$ ($1.00\text{ eV}$).
   - **Rutile TiO$_2$** (Kang & Hybertsen 2010; Moser et al. 2013; Setvin et al. 2014 `arXiv:1401.7817`; Toyosaki et al. 2004 `arXiv:cond-mat/0307760`): $N_0 = 3.203\times 10^{28}\text{ m}^{-3}$, bare $m_{\rm DOS,b} = 0.832\,m_0 \implies \mathbf{10.76\text{ K}}$ ($0.50\text{ eV}$) / $\mathbf{77.49\text{ K}}$ ($m^* = 1.50\,m_0, 1.00\text{ eV}$). Explicitly explained from STM/DFT+$U$, ARPES (no Fermi edge), and hopping transport ($\mu = 0.11\text{ cm}^2/(\text{V s}), d\rho/dT < 0$) that nominal polaronic $m^* \sim 10\,m_0$ in rutile corresponds to localized **small polarons** ($k_F \ell \ll 1$), not a coherent Fermi gas.
   - **Cubic & monoclinic ZrO$_2$** (Garcia et al. 2006/2012 `arXiv:1204.2886`; Kuryliszyn-Kudelska & Dobrowolski 2026): **explicitly corrected** the previous blanket $m^* \le 1.5\,m_0$ cap using full-relativistic masses $m_e^* = 0.27\text{--}2.09\,m_0$ (cubic) and $1.16\text{--}4.08\,m_0$ (monoclinic); even at hypothetical $n_c = 10^{20}\text{ cm}^{-3}$ in this $5.83\text{--}6.1\text{ eV}$ insulator, $T_F^{\rm FD} = \mathbf{17.16\text{--}33.65\text{ K}}$ ($0.50\text{ eV}$), reaching $\mathbf{210.27\text{ K}}$ only at unphysical $n_c = 5\times 10^{20}\text{ cm}^{-3}, 1.0\text{ eV}, 4.08\,m_0$.
4. **High-temperature decoupling of AF pairs:**
   - All room-temperature Zener and BMP bounds now use conservative **full $x$** (per Dietl & Ohno 2014, $x_{\rm eff}(T) \to x$ at $k_B T \gg |J_{\rm NN}|$) instead of low-$T$ $(1-x)^{12}$. In Pillar 2 (BMP), this updates conservative ZnO:Co shallow-donor $T_C^{\rm BMP}$ from $0.48\text{ K}$ ($0.349\text{ K}$ Saha) $\to \mathbf{0.65\text{ K}}$ ($\mathbf{0.475\text{ K}}$ Saha; exact $s \le 4$ value $0.50\text{ K} / 0.362\text{ K}$), deep-donor ZnO:Co from $3.57 \to \mathbf{4.85\text{ K}}$, $p$-ZnO:Mn from $28.22 \to \mathbf{38.39\text{ K}}$, and ZnO:Co critical $a_B^{\max}$ from $0.26 \to \mathbf{0.32\text{ \AA}}$ ($n_c/n_i$: $876.8 \to \mathbf{256.01}$).

---

## Request 2: Withdrawal/Correction of Theorem 1B (Exact $s \le 5$ fcc/hcp AF Cluster Expansion)

> *Reviewer request:* "Please correct or withdraw Theorem 1B as a ceiling on active spins (including the title claim), because $x(1-x)^{12}$ counts only isolated spins and omits odd clusters such as open antiferromagnetic triplets, which keep a net moment and on the fcc lattice add about 6% at $x = 0.05$ and 10% at $x = 1/13$."

### Changes Made
1. **Explicit withdrawal of the singles-only ceiling:**
   - Removed `x_eff max 0.0294 at x=1/13` from the title and withdrew the claim that $x_1(x) = x(1-x)^{12}$ is a ceiling on active spins everywhere in `SOLUTION.md` and `verify.py`. Clarified that $x_1(x)$ is strictly a **lower bound** (isolated singles only).
2. **Exact $s \le 4$ random-dilution cluster enumeration + quantum AF Heisenberg ground states:**
   - Implemented exact lattice-animal enumeration up to $s = 4$ on both **fcc** and **hcp** lattices in `verify.py` (Pillar 1B), matching Lorenz, May & Ziff (2000) total perimeter polynomials $G_S^{\rm fcc}$ and $G_S^{\rm hcp}$ verbatim and reproducing Sztenkiel et al. (2020, `arXiv:2006.12945`) Table 1 at $x = 0.03$ ($p_1 = 0.694, p_2 = 0.208, p_{3o} = 0.055, p_{3c} = 0.011, p_{\ge 4} = 0.032$).
   - Proved exact AF Heisenberg ground-state spins analytically for all 10 topologies up to $s = 4$—including a closed-form Casimir proof for the paw quartet ($S_{\rm tot} = S - \tfrac{1}{2}$ for half-integer $S$, degenerate $\{S-1, S\}$ for integer $S$, with Zeeman saturation selecting $S_z = +S$ uniquely)—and verified all 10 topologies by exact $S_z$-sector diagonalization across $S \in \{1/2, 1, 3/2, 2, 5/2\}$.
   - Verified cluster counts independently via vectorized C-speed Monte Carlo (`scipy.ndimage.label`) on $864{,}000$ interior fcc sites ($4 \times 64^3$) at $x = 0.05$ and $x = 1/13$.
3. **Exact old vs. new low-$T$ active-spin numbers ($S = 3/2$, fcc; hcp agrees to 4 significant digits):**
   - **$x = 0.05$:** old singles-only $x_1 = 0.02702 \to$ with open triplets $x_1 + n_{3o} = \mathbf{0.02857}$ (**$+5.76\%$**, confirming reviewer's $\approx 6\%$) $\to$ full $s \le 4$ saturation $\mathbf{0.02893}$ (**$+7.07\%$**; Curie $\mathbf{0.02894}$, $+7.10\%$; $+7.12\%$ for $S = 5/2$), with $p_{\ge 5} = 5.40\%$ giving the exact two-sided saturation bracket **$[0.02893,\; 0.03163]$**.
   - **$x = 1/13$:** old singles-only $x_1 = 0.02944 \to$ with open triplets $\mathbf{0.03230}$ (**$+9.74\%$**, confirming reviewer's $\approx 10\%$) $\to$ full $s \le 4$ saturation $\mathbf{0.03313}$ (**$+12.53\%$**; Curie $\mathbf{0.03316}$, $+12.66\%$), with $p_{\ge 5} = 17.55\%$ giving bracket **$[0.03313,\; 0.04662]$**.
   - **Peak of truncated lower-bound curve:** shifts from old $(x_* = 7.692\%, 2.9438\%)$ to $(8.57\%, \mathbf{3.3360\%})$ ($s \le 4$) and **$(8.92\%, \mathbf{3.4346\%})$** ($s \le 5$, still a strict lower bound because $s \ge 6$ is omitted).
   - **Exact $s = 5$ extension (first fcc–hcp bifurcation & $2\times$ tighter brackets):** Extended exact lattice-animal enumeration and $S_z$-sector ED across all 4,881 fcc (15 isomorphism classes) and 4,882/site hcp (17 classes) $s = 5$ clusters—matching Lorenz, May & Ziff (2000) $G_{S,5}^{\rm fcc}, G_{S,5}^{\rm hcp}$ verbatim and proving analytically via $H = J[\mathbf{S}_{\rm tot}^2 - \mathbf{S}_{ab}^2 - 3S(S+1)]$ the exact ground state of the unique HCP-exclusive trigonal bipyramid $K_5 \setminus e$ ($1\,q^{27}$: $S_{\rm tot} = 0$ with degeneracy $S+1$ for integer $S$; $S_{\rm tot} = 1/2$ with degeneracy $2S+2$ for half-integer $S$). Including $s = 5$ halves the omitted ion fraction at $x = 0.05$ ($p_{\ge 5} = 5.40\% \to p_{\ge 6} = 2.72\%$), raising $S = 3/2$ active saturation to **$0.02916$ ($+7.94\%$ above singles; Curie $0.02917$)** with tightened bracket **$[0.02916,\; 0.03052]$**, and at $x = 1/13$ to **$0.03389$ ($+15.13\%$; Curie $0.03392$, $p_{\ge 6} = 11.86\%$)** with bracket **$[0.03389,\; 0.04301]$** (verified against 864k-site fcc MC on $n_5, p_{\ge 6}$).
   - **Updated low-$T$ benchmarks:** Dietl $n$-Zn$_{0.97}$Mn$_{0.03}$O:Al $T_F^{\rm FD}$ shifts from $0.161\text{ K}$ (singles) to **$0.166\text{ K}$** (exact $s \le 4$ Curie, vs $0.16\text{ K}$ observed); Kaspar metallic ZnO:Co shifts from $0.141\text{ K}$ to **$0.151\text{ K}$** ($s \le 4$ Curie) / $0.260\text{ K}$ (full $x$); hypothetical $p$-Zn$_{0.95}$Mn$_{0.05}$O shifts from $57.5\text{--}163.0\text{ K}$ to **$61.5\text{--}174.2\text{ K}$** (low-$T$ $s \le 4$) / **$106.3\text{--}289.6\text{ K}$** (high-$T$ full $x$); Ney et al. (2011) $20.34\%$ 5 K PM inversion shifts from $12.43\%$ (singles-only) to **$\ge 13.70\%$** ($s \le 4, p_{\ge 5} = 55.16\%$) and **$\ge 14.06\%$** ($s \le 5, p_{\ge 6} = 51.54\%$), directly quantifying Ney (2011, p. 13)'s discussion of larger Co–O–$\dots$ clusters.

---

## Request 3: Withdrawal of Circular 20/20 Validation & Non-Circular Source-Traced Diagnostic Protocol

> *Reviewer request:* "Please withdraw the 20/20 validation of the diagnostic matrix or redo it with observable values traced to each source and fixed independently of the expected regime, since `verify.py` types them in by hand and all 20 coincide with their expected regime row on every non-zero entry (also, the undoped TiO$_2$ films that Coey et al. 2010 report as non-magnetic are entered as having a reproducible moment and as homogeneous substitutional samples)."

### Changes Made
1. **Explicit withdrawal of the 20/20 validation claim:**
   - Withdrew the 20/20 validation table and its hand-typed binary vectors everywhere in `SOLUTION.md` and `verify.py`.
2. **Purely programmatic, label-independent derivation from raw published quantities (zero placeholders):**
   - Replaced hand-typed sign arrays in `verify.py` (Pillar 5C) with 23 raw experimental records storing ONLY verbatim published measurements, exact computed ratios from published quantities, or explicitly published inequality bounds (`*_min` / `*_max`), with **every unmeasured probe left as `None`**.
   - A pure threshold function `derive_observables(rec)` converts raw measurements to $O_1, \dots, O_6 \in \{-1, +1, \text{None}\}$ using fixed physical/instrument criteria with zero access to expected regime labels; perturbing every numeric threshold independently by $\pm 20\%$ yields `0/23` classification flips.
3. **Correction of factual misclassifications and expansion to Regime 0 + 5 active regimes:**
   - Added **Regime 0 (Non-magnetic / Diamagnetic Control)** gated first when $O_1 = -1$ and $O_2 = -1$. This directly fixes BOTH non-magnetic host errors:
     - **Coey et al. (2010) undoped/Zn-doped TiO$_2$ (11 films, $\chi = -4.8\times 10^{-9}\text{ m}^3\text{ kg}^{-1}$, $m < 10^{-9}\text{ A m}^2$):** old `I` (`[+1,-1,-1,-1,0,-1]`) $\to$ new **`0 (Non-mag. Control)`** (`[-1,-1,-1, ., .,-1]`, 4/6 measured).
     - **Straumal et al. (2016) pure ZnO single crystal ($J_s = 2\times 10^{-4}\text{ emu/cm}^3, f_{\rm mag} = 0\%$):** old `I` $\to$ new **`0 (Non-mag. Control)`** (`[-1,-1,-1, .,-1,-1]`, 5/6 measured).
   - **Ney et al. (2011) `SPM-RMS O2-annealed` ($57\%$ Co$^{2+}$ + $43\%$ AF Co$_3$O$_4$, $0\%$ Co(0), $3\times 10^{-7}\text{ emu}$ at RT, strong $2.5\times 10^{-5}\text{ emu}$ PM at 5 K):** old forced `IV` $\to$ new **`I (Homog. Subst.)`** (`[+1,-1,-1,-1, .,-1]`, margin $0.80$), with explicit physical note that O$_2$ oxidation converts metallic Co into AF Co$_3$O$_4$, restoring RT paramagnetism.
   - **Expanded active matrix to full rank $5/5$** ($\kappa = 2.618$, min Hamming distance $2/6$; core 4-regime submatrix retains rank $4/4, \kappa = 1.581$) by explicitly including **Regime IIb (GOP-Compatible Powder)** and empirically testing **Coey et al. (2016) 4 nm CeO$_2$:1%La** (`[+1,+1,-1,+1, .,-1]`, margin $0.40 \to$ **IIb**).
4. **Honest handling of incomplete / disputed datasets (replacing forced 100% accuracy):**
   - **Coey et al. (2010) oxidized 1% $^{57}$Fe:TiO$_2$:** old unqualified `II` $\to$ new **`Provisional IIa`** (`[+1,+1,-1,+1, .,+1]`, margin $0.40$) carrying two explicit automated flags: `O5-unmeasured` and `3C-paradox(131%O)`.
   - **Tietze et al. (2008) PLD Zn$_{0.95}$Co$_{0.05}$O:** old unqualified `II` $\to$ new **`AMBIGUOUS (IV / IIa)`** (`[ .,+1,-1,+1, .,+1]`, **exact tie `margin = 0.00`**) because Tietze et al. (p. 15) report only $10\text{--}50\%$ reproducibility ($O_1 = \text{None}$) and measure neither LE-$\mu$SR nor $s_{\rm GB}$ ($O_5 = \text{None}$).
   - **New summary across 23 records:** old `20/20` $\to$ new **`21 cleanly resolved, 1 provisional, 1 genuinely underdetermined (exact tie)`**.

---

## Minor Consistency Updates (Pillar 3 Lattice Precision & Citations)

- Updated rutile TiO$_2$ lattice constants from rounded $(4.594, 2.959)\text{ \AA}$ to Kang & Hybertsen (2010)'s exact $(4.5936, 2.9587)\text{ \AA}$ ($N_0 = 3.2035\times 10^{28}\text{ m}^{-3}$, $N_{\rm O} = 6.4070\times 10^{28}\text{ m}^{-3}$), causing negligible 4th-digit shifts in Pillar 3: $n_{\rm imp}(2\text{ nm}) = 0.1952\% \to 0.1951\%$, defect-branch ratio $5124\times \to 5126\times$, $T_C^{\rm SW} = 86.6 \to 86.5\text{ K}$, and $\mu_{\rm loc} = 1.3148 \approx 1.31\,\mu_B$/O ($131.5\%$ of O sites, unchanged).
- Corrected the author list of Ney et al. (2011, *New J. Phys.* **13**, 103001) to match the opened PDF verbatim (*A. Ney, A. Kovács, V. Ney, S. Ye, K. Ollefs, T. Kammermeier, F. Wilhelm, A. Rogalev, and R. E. Dunin-Borkowski*) and removed the unread `Ney 2010 Materials` reference so 100% of cited sources are directly opened and verified.
