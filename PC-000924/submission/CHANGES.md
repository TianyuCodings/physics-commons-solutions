# Changes Made in Response to Reviewers' Requests on Issue #11624 (Revision Round 2 — PC-000924 / PC-924)

Every reviewer point from Revision Round 2 (Comment 4 on GitHub issue `#11624`) has been addressed directly across `SOLUTION.md`, `verify.py`, `README.md`, and the verbatim GitHub issue replacement blocks below. All computations are reproduced from scratch by `python3 -I -W error verify.py` (exit code 0, zero warnings, runtime < 5 min).

---

## Summary Ledger (Old vs. New)

| Reviewer Point | Previous Round 1 / Live Issue `#11624` | Revised Round 2 (`SOLUTION.md`, `verify.py`, `README.md`, Issue Blocks) |
|---|---|---|
| **Point 1 (Anion-height dome peak & undoped BaFe$_2$As$_2$)** | `SOLUTION.md` (`## Result` #5, Sec. 5) and `verify.py` claimed Suite 5 produces a "non-monotonic $T_c(h_{\rm Pn})$ dome peaking at BKFA ($h = 1.360\,\text{\AA}$)" and omitted the undoped BaFe$_2$As$_2$ result from `## Result` and Sec. 5 prose. | **Completely withdrew** the claim that the model produces an intrinsic anion-height dome peaking at $h = 1.360\,\text{\AA}$. Explicitly stated undoped **BaFe$_2$As$_2$ ($n=6.00, h=1.360\,\text{\AA}$): $T_c = 33.4\,\text{K}$ ($\Omega_0$) / $33.5\,\text{K}$ ($ZW$)** ($2\Delta_{\max}/k_B T_c = 5.04$, $\Delta C/\gamma_{\rm FL} T_c = 2.19$, pocket gaps `[3.49, 3.88, 4.82, 5.04]`) in `## Result`, Sec. 5, `README.md`, and `verify.py`, proving the $38.0\,\text{K}$ value for `BKFA(5.8)` ($n=5.80$) at identical height and parameters comes from the **filling change**. Explicitly reported that without `BKFA(5.8)`, the maximum is LaFeAsO ($35.8\,\text{K}$, $\Omega_0$) or FeSe ($37.7\,\text{K}$, $ZW$) with LaFeAsO–FeTe all in $30.2\text{--}37.7\,\text{K}$, and added a strictly uniform $n=6.00$ control showing FeSe ($34.8 / 37.7\,\text{K}$) is the maximum under both energy scales. |
| **Point 2 (Experimental $T_c$ of undoped BaFe$_2$As$_2$)** | Suite 5 table (`SOLUTION.md` & `verify.py`) listed undoped BaFe$_2$As$_2$ ($n=6.00$) with $T_c^{\rm exp} = 38.0\,\text{K}$. | Corrected undoped BaFe$_2$As$_2$ ($n=6.00$) to **$T_c^{\rm exp} = 0.0\,\text{K}$** (ambient-pressure SDW/orthorhombic parent, $T_{\rm SDW} \approx 140\,\text{K}$, non-superconducting at ambient pressure), retaining $38.0\,\text{K}$ solely for hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ (`BKFA(5.8)`, $n=5.80$). Added Rotter, Tegel & Johrendt (*PRL* **101**, 107006, 2008, `arXiv:0805.4630`) and Rotter et al. (*PRB* **78**, 020503(R), 2008, `arXiv:0805.4021`) to `## Sources`, annotated every compound's ambient-pressure experimental status in Suite 5, and noted that the model's $33.4\text{--}33.5\,\text{K}$ for BaFe$_2$As$_2$ is a paramagnetic pairing propensity in the absence of competing SDW order. |
| **Point 3 (Stale issue text above `### Result`, `README.md`, & "zero per-compound fitting")** | Live issue `#11624` sections above `### Result` (`Title`, `### Which open part does this address?`, `### Earlier submissions this builds on`) and pinned `README.md` still contained stale Round-0 text ("parameter-free", "caps 1-band $\gamma=1.2$ at $\le 5.805 < 6.0$", "zero-free-parameter", and a local scratch-file path); `SOLUTION.md` and `verify.py` still said "zero per-compound fitting". | Removed **all** occurrences of `"parameter-free"`, `"zero per-compound fitting"` / `"zero-per-compound-fit"`, and the withdrawn `"5.805 < 6.0"` single-band ceiling across `SOLUTION.md`, `verify.py`, `README.md`, and the verbatim GitHub issue blocks below. Replaced `"zero per-compound fitting"` everywhere with the exact statement that **$U$ and $J$ (preserving each compound's cRPA $J/U$ ratios) are rescaled per compound by $\alpha(0.98) = 0.98/S_0 \in [0.885, 1.565]$ to a Stoner factor of $S = 0.98$ and that electron fillings $n$ are chosen per compound**, adding explicit `n` and `a(98)` columns directly to the Suite 5 table in `verify.py` and `SOLUTION.md`. Replaced `README.md` completely so it matches Revision Round 2. |
| **Additional Technical Audit Fixes (RPA Vertex, Equations & Citations)** | `verify.py` had a mixed Graser/Kemper orbital-index convention in `compute_chi0_grid`, dropped $\operatorname{Im}M(\mathbf{q})$ before FS projection (breaking complex-basis unitary invariance and producing a spurious bare-RPA FeSe $d_{x^2-y^2}$ state), and omitted the $(p,q)$ swap for $\Gamma(\mathbf{k},-\mathbf{k}')$; `SOLUTION.md` Sec. 2 had two minor equation typos and citation #23 had transposed author order. | Fixed `compute_chi0_grid`, full complex-vertex singlet FS projection with exact time-reversal gauge $a_\mu(-\mathbf{k}) = a_\mu^*(\mathbf{k})$ and Kemper Eq. (A.5)–(A.9) contraction (verified to $< 10^{-11}$ for Hermiticity, realness, unitary basis invariance, and exact 2nd-order Feynman diagrams), plus exact $\nu\to 0^+$ feedback tail in `solve_feedback_selfconsistent`. Fixed Sec. 2 equations ($\mathcal{T}_i(\omega_n)$ and $\omega_n/|\omega_m|$), citation #23 author order, and synchronized all Suite 4–5 values across all four files. |

---

## Point-by-Point Details

### Point 1: Withdraw the $h = 1.360\,\text{\AA}$ anion-height dome peak claim & state the undoped BaFe$_2$As$_2$ result in `## Result` and Sec. 5

**Reviewer request:**
> 1. In Suite 5 the peak at h = 1.360 A comes from changing the filling at fixed height (BKFA n = 5.80 gives 38.0 K, while BaFe2As2 n = 6.00, with the same height and parameters, gives 31.8 K), and without the doped point the maximum is LaFeAsO or FeSe, depending on the energy scale, with LaFeAsO through FeTe all between about 27 and 35 K; please withdraw the claim that the model produces an anion-height dome peaking at 1.360 A (or show that the peak does not come from the filling change), and state the BaFe2As2 result in the Result and Section 5 text, where it is currently left out.

**Exact changes made:**
- **Withdrew the anion-height dome peak claim everywhere** (`SOLUTION.md` `## Result` #5, `## Which open part`, `## Derivation` Sec. 5, `## Verification`, `## Comparison with known results`; `verify.py` docstring, Suite 5 printouts and assertions; `README.md`; and the verbatim GitHub issue blocks below). Note that Theorem 2's analytical $T_c(\omega_L/\Omega_0)$ dome inside the 2-band Hund's-metal Eliashberg model remains intact and is explicitly distinguished from Suite 5's anion-height materials sequence.
- **Explicitly reported undoped BaFe$_2$As$_2$ ($n = 6.00$, $h = 1.360\,\text{\AA}$, $\alpha(0.98) = 1.034$) in `## Result` #5, Sec. 5, and `README.md`:** $T_c(\Omega_0) = 33.4\,\text{K}$ and $T_c(ZW) = 33.5\,\text{K}$, $2\Delta_{\max}/k_B T_c = 5.04$, $\Delta C/\gamma_{\rm FL} T_c = 2.19$, pocket gaps `[3.49, 3.88, 4.82, 5.04]` on `['G1','G2','M','E']`.
- **Directly contrasted BaFe$_2$As$_2$ ($n=6.00$) against BKFA ($n=5.80$):** Both use the identical $h = 1.360\,\text{\AA}$ Miyake Hamiltonian, $U, J$ matrices, and YHK masses; hole doping shifts DOS weight from `M` ($0.309 \to 0.238$) to `E` ($0.416 \to 0.497$), raising $T_c$ from $33.4\text{--}33.5\,\text{K}$ to $38.0\,\text{K}$ and flipping the largest gap to inner `G1` (`[5.69, 5.61, 2.53, 4.57]`). Thus the $38.0\,\text{K}$ maximum at $1.360\,\text{\AA}$ is a filling effect, not an anion-height dome.
- **Explicitly stated the non-BKFA sequence and added a strictly uniform $n = 6.00$ control in `verify.py` (Suite 5 Check 5A) and `SOLUTION.md`:**
  - Without `BKFA(5.8)`: after the $2.0\text{--}2.7\times$ low-$h$ step-up from nodal LaFePO ($17.3 / 14.1\,\text{K}$), LaFeAsO through FeTe form a broad $\sim 30\text{--}38\,\text{K}$ plateau ($35.8, 33.4, 34.8, 32.6, 33.9, 30.2\,\text{K}$ under $\Omega_0$, peaking at LaFeAsO; $34.0, 33.5, 37.7, 37.6, 36.8, 32.8\,\text{K}$ under $ZW$, peaking at FeSe).
  - Strictly uniform $n = 6.00$ control (replacing doped LaFePO/LaFeAsO by `LaFePO(n=6.00, dz2=-0.20 eV)` [$18.3 / 15.1\,\text{K}$] and undoped `LaFeAsO(n=6.00)` [$32.1 / 30.5\,\text{K}$]): FeSe ($34.8 / 37.7\,\text{K}$) is the maximum under **both** energy scales, ahead of BaFe$_2$As$_2$ ($33.4 / 33.5\,\text{K}$). Assertions in `verify.py` verify both checks automatically.

---

### Point 2: Correct undoped BaFe$_2$As$_2$ experimental $T_c$ in Suite 5

**Reviewer request:**
> 2. The Suite 5 table gives undoped BaFe2As2 an experimental Tc of 38 K, but that is the value for Ba0.6K0.4Fe2As2 (arXiv:0805.4630), while the parent compound orders magnetically and is not superconducting at ambient pressure; please correct this entry.

**Exact changes made:**
- Corrected `COMPOUND_META["BaFe2As2"]["Tc_exp"]` and `specs_8` in `verify.py` (and the Suite 5 table in `SOLUTION.md`) from `38.0` to **`0.0`** (with assertion `bafa_row["Tc_exp"] == 0.0 and bkfa_row["Tc_exp"] == 38.0`).
- Verified directly from primary PDFs and added to `## Sources` (entries #22–23):
  - Rotter, Tegel & Johrendt, *Phys. Rev. Lett.* **101**, 107006 (2008), `arXiv:0805.4630` — bulk superconductivity at $T_c = 38\,\text{K}$ in hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$, while undoped parent BaFe$_2$As$_2$ undergoes an SDW/structural transition at $140\,\text{K}$ and is non-superconducting at ambient pressure.
  - Rotter, Tegel, Schellenberg, Hermes, Pöttgen & Johrendt, *Phys. Rev. B* **78**, 020503(R) (2008), `arXiv:0805.4021` — $T_{\rm SDW} = 139.9 \pm 0.5\,\text{K}$ ($I4/mmm \to Fmmm$, $^{57}\text{Fe}$ Mössbauer $B_{\rm hf} = 5.47(1)\,\text{T}$ at $4.2\,\text{K}$), non-superconducting at ambient pressure.
- Annotated every compound's ambient-pressure experimental status in Suite 5 (`verify.py` printout and `SOLUTION.md` Sec. 5), clearly distinguishing F-doped LaFePO ($n=6.20$, $6.6\,\text{K}$) and F-doped LaFeAsO$_{0.9}$F$_{0.1}$ ($n=6.10$, $26.0\,\text{K}$; undoped parent is SDW $T_N = 134\,\text{K}$) from undoped BaFe$_2$As$_2$ ($n=6.00$, $0.0\,\text{K}$, SDW $T_{\rm SDW} \approx 140\,\text{K}$), hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ ($n=5.80$, $38.0\,\text{K}$), ambient nematic FeSe ($8.5\,\text{K}$ vs. $37\,\text{K}$ under pressure), stoichiometric LiFeAs ($18.0\,\text{K}$), optimal FeTe$_{0.55}$Se$_{0.45}$ ($14.5\,\text{K}$), and AFM FeTe ($0.0\,\text{K}$).
- Also corrected the exact arXiv/published title of Miao et al. (`1804.07601`, source #14), verified both Ummarino references (`1101.3473` and `2301.04557`, source #19), and verified the author order of Rotter et al. (`0805.4021`, source #23) across all 23 references.

---

### Point 3: Update stale issue text above `### Result`, replace `README.md`, and replace `"zero per-compound fitting"`

**Reviewer request:**
> 3. The issue text above the Result section still says "parameter-free" and that Theorem 1 caps the single-band gap ratio at 5.805 < 6.0, both of which your revision withdraws, so please update it; please also replace "zero per-compound fitting" with a statement that U and J are rescaled for each compound to a Stoner factor of 0.98 and that the fillings are chosen per compound.

**Exact changes made:**
- **Eliminated all occurrences of `"zero per-compound fitting"` / `"zero-per-compound-fit"` / `"with zero per-compound parameters"`** across `SOLUTION.md`, `verify.py`, `README.md`, and the GitHub issue blocks below, replacing them with the explicit statement that **$U$ and $J$ (with fixed $J/U$ matrix ratios) are rescaled per compound by $\alpha(0.98) = 0.98/S_0 \in [0.885, 1.565]$ to a Stoner factor of $S = 0.98$, and that electron fillings $n$ are chosen per compound** (now printed explicitly as columns `n` and `a(98)` in Suite 5).
- **Eliminated all occurrences of `"parameter-free"` and the withdrawn single-band `"5.805 < 6.0"` ceiling** across `SOLUTION.md`, `README.md`, `verify.py`, and the verbatim replacement blocks for GitHub issue `#11624` below.
- **Completely rewrote `README.md`** (the pinned commit `8dde1701...` still held the stale pre-Revision-1 `WBATCH-062` README) so it matches Revision Round 2 verbatim.

---

## Verbatim Drop-In Replacement Blocks for Live GitHub Issue `#11624`

*(Sized to display cleanly on GitHub without mid-sentence truncation, synchronizing the title and every section above, including, and below `### Result`.)*

### Replacement Issue Title

```text
[PC-924] Solution: Coupled 5-orbital orbital-selective RPA and causal multiband s+- Hund's-metal Eliashberg model study of iron-based superconductors
```

### Replacement `### Which open part does this address?`

```markdown
### Which open part does this address?

This coupled microscopic-input model study (`partial result`) investigates mechanisms bearing on **both open quantitative regularities (i) and (ii) of PC-924** for bulk iron-based superconductors (FeSCs) with hole and electron pockets (Fernandes et al., *Nature* **601**, 35–44, 2022, Sec. V; restated as open in `2609.21731` and `2611.08037`), advancing three sub-problems:
1. **Finite-cutoff & multiband $s^\pm$ Hund's-metal Eliashberg problem** (Lee et al., *PRL* **121**, 187003, 2018): causal IR ($T_K^{\rm sp}$) and UV ($T_K^{\rm orb}$) cutoffs across six spectral shapes, multiband $s^\pm$ asymmetry and $m=n$ thermal pair-breaking, tricritical bounds, and sum-rule-conserving spin-resonance feedback.
2. **High-$h_{\rm Pn}$ breakdown of bare 5-orbital RPA** (Kuroki et al., *PRB* **79**, 224511, 2009): auditing Miyake et al.'s (2010) 5-orbital MLWF+cRPA Hamiltonians with Yin–Haule–Kotliar (2011) DFT+DMFT weights $Z_m$ under unscaled ($\alpha=1.0$), uniform ($\alpha=0.85$), and Stoner-normalized ($S=0.85\text{--}0.98$) prescriptions, plus stoichiometric LaFePO ($n=6.00$).
3. **Coupled 4-pocket OS-RPA $\to$ causal Eliashberg modeling** (extending Kreisel et al., *PRB* **95**, 174504, 2017): computing $T_c$, pocket gaps, and $\Delta C/(\gamma_{\rm FL} T_c)$ across $h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$ ($U, J$ rescaled per compound to $S=0.98$, fillings $n$ chosen per compound), while documenting where static 2D OS-RPA succeeds and breaks down.
```

### Replacement `### Earlier submissions this builds on`

```markdown
### Earlier submissions this builds on

None (this revises issue `#11624`, the sole submission for PC-924, in Revision Round 2).

**Comparison with listed 2019–2026 sources:**
- **Fernandes et al. (*Nature* 2022, `2201.02095`):** Poses (i) $T_c$ and gap structure vs. anion height/tetrahedral angle and (ii) $2\Delta_{\max}/(k_B T_c) \in [6.0, 8.5]$ as open. Our model study quantifies causal multiband $s^\pm$ and OS-RPA ingredients while documenting where static 2D OS-RPA + single-site DMFT weights fall short of an ab-initio resolution.
- **Song et al. (*Nat. Commun.* 2019, `s41467-019-08560-z`):** Interfacial phonon enhancement in monolayer FeSe/SrTiO$_3$ ($2\Delta/k_B T_c \approx 4.0\pm 0.5$); our $s^\pm$ vs. $s^{++}$ contrast clarifies why single-pocket/$s^{++}$ lacks interband amplification, $m=n$ thermal pair-breaking, and spin-resonance feedback.
- **Yang et al. (`2609.21731`, 2026) & Mei et al. (`2611.08037`, 2026):** DMI in parent magnets / cuprate 1-band DMRG (`2609.21731`) and electron-only monolayer FeSe $B_1$ $d$-wave JSTM (`2611.08037`), neither computing bulk two-pocket FeSC $T_c(h_{\rm Pn})$ or $2\Delta_{\max}/(k_B T_c)$.

**Comparison with primary published theoretical benchmarks:**

| Prior Benchmark | Published Limitation | Model-Study Advance & Remaining Gap Here |
|---|---|---|
| **Lee et al. (`1805.10280`) & Wu et al. (`1811.02087`)** | 1-band scale-free $\gamma$-model ($\lambda(0)=\infty$) leaves finite $T_K^{\rm sp}, T_K^{\rm orb}$ and multiband $s^\pm$ open. | **Theorem 1** proves $0<\gamma_{\rm eff}(\Omega)<2$ for any causal boson; across six IR/UV shapes single-band $2\Delta_{\rm edge}/(k_B T_c)$ is shape-dependent (no universal ceiling below $6.0$: `pw/16-alg` reaches $6.007, 6.272$), but reaching $\ge 6.0$ always depresses $\Delta C/(\gamma_{\rm FL} T_c) \le 1.36 < 1.426$. **Theorem 2** proves $s^\pm$ IR collapse ($T_c \to \kappa\,\omega_L \to 0$) and maps feedback gap ratios and tricritical bounds $r_c(\beta,\omega_L)$. |
| **Kuroki (`0904.2612`), Kemper (`1003.2777`), Kreisel (`1611.02643`)** | Bare 5-orbital RPA diverges for $h_{\rm Pn} > 1.38\,\text{\AA}$; Kreisel et al. fit $Z_\ell$ per material without cross-family $T_c$. | **Suites 4–5** audit Miyake+YHK OS-RPA across $h=1.14\text{--}1.77\,\text{\AA}$ (unscaled $\alpha=1.0$, uniform $\alpha=0.85$, fixed-$S$), diagnose LaFePO $n=6.00$ ($d_{xy}$), and compute coupled 4-pocket $T_c(h_{\rm Pn})$ ($U, J$ rescaled per compound to $S=0.98$, per-compound fillings $n$), finding a $30\text{--}38\,\text{K}$ plateau from LaFeAsO to FeTe rather than a fixed-filling $1.360\,\text{\AA}$ dome. |
```

### Replacement `### Result`

```markdown
### Result

We present a coupled **5-orbital orbital-selective RPA (OS-RPA) + causal multiband $s^\pm$ Hund's-metal Eliashberg model study** bearing on bulk iron-based superconductors (FeSCs) with hole and electron pockets — **(i)** $T_c$ and gap structure across $h_{\rm Pn} \in [1.14, 1.77]\,\text{\AA}$, and **(ii)** $2\Delta_{\max}/(k_B T_c) \in [6.0, 8.5]$ with $\Delta C/(\gamma_n T_c) \approx 2.1\text{--}2.5$ (reproduced by `verify.py`):

1. **Theorem 1 (Causal Bounds & Single-Band Calorimetry Constraint):** Any causal $\alpha^2 F(\nu) \ge 0$ ($\not\equiv 0$) obeys $0 < \gamma_{\rm eff}(\Omega) < 2$ ($\forall\,\Omega>0$), forbidding scale-free $\gamma\to 3$, with $c_0^{\rm alg}(1.2)=0.839927$ and $c_0^{\rm pw}(1.2)=1.110013$ ($+32.2\%$). Across six IR/UV shapes, single-band $2\Delta_{\rm edge}/(k_B T_c)$ is **shape-dependent** with no universal ceiling below $6.0$ (at $\omega_L/\Omega_0=0.25, 0.20$: `alg/16-alg` gives $5.541, 5.805$ vs. `pw/16-alg` $6.007, 6.272$; at matched $\lambda_0=5.5, 8.0$: $[5.60, 5.97]$ and $[5.86, 6.35]$). Shape-robustly, reaching $\ge 6.0$ in 1-band causal $\gamma=1.2$ pairing requires $\lambda_0 \gtrsim 5.7\text{--}9.5$ and depresses $\Delta C/(\gamma_{\rm FL} T_c) \le 1.363 < 1.426$ (BCS).
2. **Theorem 2 ($s^\pm$ IR Collapse, $\omega_L$ Dome, Feedback & Tricriticality):** For symmetric 2-band $s^\pm$ ($r_{\rm intra} \in (0,1)$), $\omega_L \to 0$ forces $T_c \to \kappa(r,\gamma)\,\omega_L \to 0$ ($T_c/\omega_L \to 1.158$ at $r=0.10, \gamma=1.2$ vs. finite $0.25869\,\Omega_0$ for $s^{++}$), generating a 2-band $T_c(\omega_L/\Omega_0)$ dome peaking near $0.35\text{--}0.45$. Exact sum-rule spin-resonance feedback on $\omega_L \in [0.15, 0.45]$ ($r=0.10$) yields $[5.688, 9.905]$ ($\beta=2$) and $[6.032, 9.306]$ ($\beta=4$) at $f_{\rm gap}=1.0$ (inside $[6.0, 8.5]$ on $[0.20, 0.35]$ for $\beta=2$, $[0.20, 0.45]$ for $\beta=4$) and $[5.59, 8.66]$ / $[5.95, 8.41]$ at $f_{\rm gap}=0.5$. For $\beta=2,4$, thermal pair-breaking drives a tricritical boundary $r_c(\beta,\omega_L)$ (1st-order at $r\ge 0.25$ [$\beta=2$], $r\ge 0.20$ [$\beta=4$] at $\omega_L=0.25$).
3. **4-Step Decomposition & Parametric 3-Band Illustration:** At $\omega_L=0.35, \beta=4, r=0.10$, $2\Delta_{\max,\rm edge}/(k_B T_c)$ rises $3.53 \to 5.142 \to 5.874 \to 6.245 \to 6.542$ (+ feedback; $s^\pm$ vs. $s^{++}$: $\Delta C/\gamma_{\rm FL} T_c = 2.10$ vs. $1.70$). Full $(r,\beta,\omega_L,f_{\rm gap})$ grids and disclosed hand-chosen 3-band scenarios are mapped.
4. **5-Orbital Miyake+YHK OS-RPA ($h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$):** Reports unscaled cRPA ($\alpha=1.0$: FeSe $S_0=1.107>1$ unstable, FeTe $\lambda_s=0.0344$), uniform screening ($\alpha=0.85$: FeSe $s^\pm$ $\lambda_s=0.3106$, FeTe $0.0182$), and fixed-$S$ ($0.85\text{--}0.98$). Stoichiometric LaFePO ($n=6.00$) has a 2D $d_{3z^2-r^2}$ pocket ($64\%$ FS DOS) giving leading $d_{xy}$ ($\lambda_{d_{xy}}=0.2055$); shifting $\epsilon_{3z^2-r^2}$ by $-0.20\,\text{eV}$ restores nodal $s^\pm$ ($\lambda_s=0.1646$).
5. **Coupled 4-Pocket $T_c(h_{\rm Pn})$ Model (Suite 5):** $U$ and $J$ are rescaled per compound ($\alpha(0.98)=0.98/S_0 \in [0.885, 1.565]$) to $S=0.98$, fillings $n$ are chosen per compound, $c_{\rm th}=0.20$, and one global scale ($\Omega_0=36.4\,\text{meV}$ or $\eta_K=0.0555$) is anchored to BKFA ($38.0\,\text{K}$). **The model does NOT produce an intrinsic anion-height dome peaking at $h=1.360\,\text{\AA}$:** at identical $h=1.360\,\text{\AA}$ and parameters, **undoped BaFe$_2$As$_2$ ($n=6.00$)** gives $T_c=33.4\,\text{K}$ ($\Omega_0$) / $33.5\,\text{K}$ ($ZW$) ($2\Delta_{\max}/k_B T_c=5.04$, $\Delta C/\gamma_{\rm FL} T_c=2.19$; paramagnetic propensity since ambient BaFe$_2$As$_2$ is SDW $T_N\approx 140\,\text{K}$ and non-SC, $T_c^{\rm exp}=0\,\text{K}$, `0805.4021`/`0805.4630`), whereas hole-doped **BKFA ($n=5.80$, $T_c^{\rm exp}=38\,\text{K}$, `0805.4630`)** reaches $38.0\,\text{K}$ (G1 $5.69$ vs. M $2.53$) solely from the filling change. Without BKFA, LaFeAsO ($35.8/34.0\,\text{K}$) through FeTe ($30.2/32.8\,\text{K}$) form a broad $30\text{--}38\,\text{K}$ plateau (max at LaFeAsO [$\Omega_0$] or FeSe [$34.8/37.7\,\text{K}$, $ZW$]; max at FeSe under both scales at uniform $n=6.00$) above nodal LaFePO ($17.3/14.1\,\text{K}$).
```

### Replacement `### Sources used`

```markdown
### Sources used

Every source listed below was directly downloaded and read during this investigation (all 23 references verified in `SOLUTION.md`):

1. **Fernandes et al. (2022)** — *Ironing out the details of unconventional superconductivity*, *Nature* **601**, 35–44 (2022), Sec. V. arXiv:[2201.02095](https://arxiv.org/abs/2201.02095), DOI: `10.1038/s41586-021-04073-2`. **[listed: posed]**
2. **Song et al. (2019)** — *Evidence of cooperative effect on the enhanced superconducting transition temperature at the FeSe/SrTiO$_3$ interface*, *Nat. Commun.* **10**, 758 (2019), DOI: `10.1038/s41467-019-08560-z`. **[listed: progress]**
3. **Yang et al. (2026)** — *Universal Dzyaloshinskii–Moriya interaction dictates pairing in unconventional superconductor families*, arXiv:[2609.21731](https://arxiv.org/abs/2609.21731). **[listed: restated as open]**
4. **Mei et al. (2026)** — *Microscopic Origin and Josephson Signatures of $d$-Wave Superconductivity in Monolayer FeSe*, arXiv:[2611.08037](https://arxiv.org/abs/2611.08037). **[listed: restated as open]**
5. **Miyake et al. (2010)** — *J. Phys. Soc. Jpn.* **79**, 044705 (2010), arXiv:[0911.3705](https://arxiv.org/abs/0911.3705).
6. **Yin, Haule, Kotliar (2011)** — *Nat. Mater.* **10**, 932–935 (2011), arXiv:[1104.3454](https://arxiv.org/abs/1104.3454).
7. **Kuroki et al. (2009)** — *Phys. Rev. B* **79**, 224511 (2009), arXiv:[0904.2612](https://arxiv.org/abs/0904.2612).
8. **Kemper et al. (2010)** — *New J. Phys.* **12**, 073030 (2010), arXiv:[1003.2777](https://arxiv.org/abs/1003.2777).
9. **Kreisel et al. (2017)** — *Phys. Rev. B* **95**, 174504 (2017), arXiv:[1611.02643](https://arxiv.org/abs/1611.02643).
10. **Graser et al. (2009)** — *New J. Phys.* **11**, 025016 (2009), arXiv:[0812.0343](https://arxiv.org/abs/0812.0343).
11. **Lee, Chubukov, Miao, Kotliar (2018)** — *Phys. Rev. Lett.* **121**, 187003 (2018), arXiv:[1805.10280](https://arxiv.org/abs/1805.10280).
12. **Wu, Abanov, Chubukov (2019)** — *Phys. Rev. B* **99**, 014502 (2019), arXiv:[1811.02087](https://arxiv.org/abs/1811.02087).
13. **Stadler et al. (2015)** — *Phys. Rev. Lett.* **115**, 136401 (2015), arXiv:[1503.06467](https://arxiv.org/abs/1503.06467).
14. **Miao et al. (2018)** — *Decoupled Pairing Amplitude and Electronic Coherence in Iron-Based Superconductors*, *Phys. Rev. B* **98**, 020502(R) (2018), arXiv:[1804.07601](https://arxiv.org/abs/1804.07601).
15. **Inosov et al. (2011)** — *Phys. Rev. B* **83**, 214520 (2011), arXiv:[1012.4041](https://arxiv.org/abs/1012.4041).
16. **Mizuguchi et al. (2010)** — *Supercond. Sci. Technol.* **23**, 054013 (2010), arXiv:[1001.1801](https://arxiv.org/abs/1001.1801).
17. **Okabe et al. (2010)** — *Phys. Rev. B* **81**, 205119 (2010), arXiv:[1002.1832](https://arxiv.org/abs/1002.1832).
18. **Dolgov et al. (2009)** — *Phys. Rev. B* **79**, 060502(R) (2009), arXiv:[0810.1476](https://arxiv.org/abs/0810.1476).
19. **Ummarino (2011, 2023)** — *Phys. Rev. B* **83**, 092508 (2011), arXiv:[1101.3473](https://arxiv.org/abs/1101.3473); *Magnetochemistry* **9**, 28 (2023), arXiv:[2301.04557](https://arxiv.org/abs/2301.04557).
20. **Hirschfeld, Korshunov, Mazin (2011)** — *Rep. Prog. Phys.* **74**, 124508 (2011), arXiv:[1106.3712](https://arxiv.org/abs/1106.3712).
21. **de' Medici, Giovannetti, Capone (2014)** — *Phys. Rev. Lett.* **112**, 177001 (2014), arXiv:[1212.3966](https://arxiv.org/abs/1212.3966).
22. **Rotter, Tegel, Johrendt (2008)** — *Superconductivity at 38 K in the iron arsenide $(\text{Ba}_{1-x}\text{K}_x)\text{Fe}_2\text{As}_2$*, *Phys. Rev. Lett.* **101**, 107006 (2008), arXiv:[0805.4630](https://arxiv.org/abs/0805.4630).
23. **Rotter et al. (2008)** — *Spin-density-wave anomaly at 140 K in the ternary iron arsenide $\text{BaFe}_2\text{As}_2$*, *Phys. Rev. B* **78**, 020503(R) (2008), arXiv:[0805.4021](https://arxiv.org/abs/0805.4021).
```
