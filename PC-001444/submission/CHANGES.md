# Revision Summary for PC-001444 (Issue #14848)

This revision addresses all three points requested by the reviewers on [Issue #14848](https://github.com/OpenRSI-Foundation/physics-commons/issues/14848), together with a full citation/numeric audit of all opened primary sources and an expanded deterministic verification script (`/workspace/submission/PC-001444/verify.py`).

## Recommended Revised Issue Title (Addressing Point 2)
- **Old title:** `[PC-1444] Solution: Octahedral-clique bound on carbon-vacancy connectivity in VC(1-y): interior H traps inaccessible for y <= 1/6, 3NN-to-1NN transition by V4C3`
- **New title:** `[PC-1444] Solution: Octahedral-clique bound, SRO percolation shift, and H-ingress kinetics in VC(1-y): strict inaccessibility in ordered z1=0 phases (y <= 1/6) vs percolating V4C3`
  *(Note: Also ensure the GitHub issue body includes the `## Sources` section, matching the intake reminder on Issue #14848.)*

---

## Point-by-Point Response to Reviewers' Requests

### Point 1
> **Reviewer request:** "1. Please correct Result 1 and Derivation section 2: z1 >= 2 does not force spanning 1NN channels, and the zigzag phase is not the unique z1=2, z2=0 arrangement. For example, carbon vacancies at x+y+z even (units a0/2) with x-y+z and x-y-z both 0 mod 4 give y=1/4, z1=2, z2=0 as straight <110> chains lying in (001) planes, with no path across the slab."

- **Old statements (in `Result` item 1, `Derivation` Sec. 2, `Claim`, and `Comparison with known results`):**
  - `Result` 1: *"suppressing 2NN pairs ($z_2 = 0$) mathematically forces $\bar{z}_{1\text{NN}} \ge 2$, ruling out finite trees/isolated dimers and mandating spanning 1NN channels (attained with equality $\bar{z}_{1\text{NN}} = 2, z_2 = 0$ by the 1D $\langle 1\bar{2}\bar{1}\rangle$ zigzag chains...)"*
  - `Derivation` Sec. 2: *"Mandatory percolation at $\text{V}_4\text{C}_3$ ($y = 1/4$): ... the unique minimal-degree ($z_1 \equiv 2, z_2 = 0$) 1NN-avoiding-3-ring periodic ground state consists of 1D infinite $\langle 1\bar{2}\bar{1}\rangle$ zigzag chains..."*
  - `Comparison with known results`: *"why the 3NN$\to$1NN jump must occur above $y^* = 1/6$ with mandatory spanning at $y = 1/4$"*
- **New statements (corrected everywhere in `SOLUTION.md` and explicitly verified in `verify.py` Check 1):**
  - Clarified what $\bar{z}_{1\text{NN}} \ge 2$ (under $z_2 = 0$ at $y = 1/4$) actually proves: it forbids decompositions purely into finite trees (isolated vacancies, dimers, open finite chains), **but does NOT force spanning 1NN channels across a $(001)$ slab (nor even 3D percolation), and $(z_1 = 2, z_2 = 0)$ does NOT uniquely specify the $\langle 1\bar{2}\bar{1}\rangle$ zigzag phase.**
  - Explicitly constructed and verified in `verify.py` (Check 1) the reviewer's counterexample: vacancies on $\Lambda_C$ ($x+y+z$ even, units $a_0/2$) with $x-y+z \equiv 0 \pmod 4$ and $x-y-z \equiv 0 \pmod 4$ (equivalently $z$ even and $x-y \equiv z \pmod 4$) yield $y = 1/4$, $z_1 = 2.00$, $z_2 = 0.00$, $z_3 = 4.00$, $z_4 = 12.00$, $m_v \in \{1, 2\}$ (attaining exact equality in the octahedral-clique bound), forming straight $[110]$ 1NN chains strictly inside even $(001)$ planes with **zero path across a $(001)$ slab** (`span=False`, $f_{\text{acc,int}} = 0.0000$, $g_{\text{vac}} = 0.0000$; also verified under $z \mapsto z+1$ shift and odd slab thickness $N_z = 23$). Noted that among the 6 cubic $\langle 110\rangle$ variants, 2 lie in $(001)$ ($g_{\text{vac}} = 0$) and 4 inclined $\langle 101\rangle/\langle 011\rangle$ variants span $(001)$ ($g_{\text{vac}} = 0.2500$).
  - Added exhaustive $2\times 2\times 2$ enumeration ($32$ C sites, $8$ vacancies, origin pinned) in `verify.py` Check 1 proving there are **198** distinct exact bound-saturating ($z_1 = 2, z_2 = 0, m_v \in \{1, 2\}$) configurations across **5** crystallographic $(z_3, z_4, \text{direction})$ families—including bilayer $\langle 010\rangle$ helical chains sharing the exact same pair counts $(z_1, z_2, z_3, z_4, z_6) = (2, 0, 8, 4, 0)$ as the zigzag phase—of which **82 of 198** fail to span a $(001)$ slab ($2/6$ straight $\langle 110\rangle$, $16/24$ bilayer $\langle 100\rangle$, $64/96$ meandering $\langle 100\rangle$).
  - Added a second counterexample (`Disjoint K4 tetrahedra CE` at $y = 1/4$) achieving $\bar{z}_1 = 3.00 > 2, z_2 = 0.00$ with strictly finite 4-site components ($P_\infty = 4/N_{\text{vac}} \to 0$, `span=False`, $g_{\text{vac}} = 0.0000$ in all 3D directions).
  - Clarified that spanning across $(001)$ holds specifically for (a) the DFT cluster-expansion ordered ground state of B1-$\text{V}_4\text{C}_3$ (1D $\langle 1\bar{2}\bar{1}\rangle$ zigzag chains selected by higher-order/multi-body DFT energetics, Bie et al. 2024/2025, where all 12 cubic $\langle 112\rangle$ variants have nonzero $[001]$ projection, giving $g_{\text{vac}} = 1/4$ steep and $g_{\text{vac}} \to 1/16$ shallow) and (b) thermally disordered $873\text{ K}$ SRO $\text{V}_4\text{C}_3$ established numerically via 3D Kawasaki MC percolation (Result 2 / Check 2).

---

### Point 2
> **Reviewer request:** "2. Please restrict the statement that interior traps are strictly inaccessible for y <= 1/6 (title and Result 1) to the specific ordered phases with z1=0, or prove it in general. The bound only allows z1=0, and your own verify.py Check 2 gives nonzero f_acc at y=1/6 for both the 873 K and random ensembles."

- **Old statements:**
  - Title: *"interior H traps inaccessible for y <= 1/6"*
  - `Result` 1: *"$y \le 1/6$ ($\text{V}_8\text{C}_7$ [$P4_332$, $y = 1/8$], $\text{V}_7\text{C}_6$, $\text{V}_6\text{C}_5$ [$C2/m$, $P3_112$, $y = 1/6$]): $\bar{z}_{1\text{NN}} = 0$ is achievable, forcing 3NN-only vacancy separation ($5.09\text{ Å}$, bulk migration barrier $2.12\text{--}2.43\text{ eV}$). Interior traps are strictly inaccessible ($f_{\text{acc,int}} = 0$, $\tau_{50\%}(300\text{ K}) > 10^{25}\text{ s}$)."*
- **New statements (corrected in recommended title, `Result` 1, `Claim`, `Derivation` Sec. 2–3, `Verification`, and `verify.py` Check 2):**
  - Restricted the strict inaccessibility claim ($f_{\text{acc,int}} = 0, g_{\text{vac}} = 0, \tau_{50\%}(300\text{ K}) > 10^{25}\text{ s}$) **explicitly to the specific ordered $z_1 = 0$ phases** ($\text{V}_8\text{C}_7$ [$P4_332$, $y=1/8$], $\text{V}_7\text{C}_6$ [$y=1/7$, Bie et al. 2025], and $\text{V}_6\text{C}_5$ [$C2/m$, $P3_112$, $y=1/6$]).
  - Explicitly noted that for $y \le 1/6$ the octahedral-clique bound only *allows* $z_1 = 0$ rather than enforcing it in general, and documented the Check 2 results at exact $y = 1/6$ ($6 - 1/y = 0.000$): at $h = 4.16\text{ nm}$, both the $873\text{ K}$ SRO ensemble ($\bar{z}_1 = 0.60, f_{\text{acc,int}} = 0.0280, g_{\text{vac}} = 0.0000$) and the random ensemble ($f_{\text{acc,int}} = 0.3423, g_{\text{vac}} = 0.0000$) have strictly nonzero $f_{\text{acc,int}}$ due to finite surface-attached 1NN clusters while remaining non-spanning in bulk ($g_{\text{vac}} = 0$).
  - Added explicit thickness scaling for $y = 1/6$ SRO in `verify.py` Check 2 showing monotonic $O(1/h)$ skin decay ($f_{\text{acc,int}} = 0.1400$ at $h = 1.25\text{ nm}$, $0.0739$ at $2.08\text{ nm}$, $0.0381$ at $4.16\text{ nm}$, with $g_{\text{vac}} = 0.0000$ throughout—representing only $\sim 0.6\text{--}0.7$ effective subsurface layers across both faces, while the deep interior remains 3NN-blocked).

---

### Point 3
> **Reviewer request:** "3. Please revise 'Which open part': Bie et al. (arXiv:2505.14710v2, p. 33) identifies the competition between interface and interior trapping as not understood, but does not list vacancy-network connectivity, single-H exclusion effects or quantitative timescale criteria as open."

- **Old statement (`## Which open part`):**
  - Attributed *"the coupled interface-to-interior kinetic competition, the topological connectivity of finite-temperature vs ordered vacancy networks, single-H exclusion effects during filling, and quantitative accessibility criteria across real exposure timescales"* directly to Bie et al. (2025, p. 33) as explicitly flagged unresolved items.
- **New statement (`## Which open part` and `## Comparison with known results`):**
  - Audited `arXiv:2505.14710v2` p. 33–34 verbatim (recorded in `/workspace/work/PC-001444/literature.md`).
  - Revised `## Which open part` to state accurately that Bie et al. (arXiv:2505.14710v2, p. 33) note their bulk-only limitation and identify **the competition between hydrogen trapping at the carbide/steel interface and the carbide interior** (along with the governing role of interface thermodynamics, diffusion barriers, orientation, coherency, and defects) as far from well understood—without attributing vacancy-network connectivity, single-H exclusion effects, or quantitative timescale criteria to Bie et al.
  - Clearly distinguished those three mesoscopic/kinetic ingredients (global 1NN vacancy-network percolation, many-body single-H exclusion kinetics, and closed-form 4-resistance exposure-timescale criteria) as the modeling framework developed in this work to answer the full problem statement.

---

## Secondary Citation & Verification Audit Fixes
1. **Barrera et al. (2018) page range:** Corrected from `p. 6260–6261` to exact **`pp. 6259–6260`** after reading the full-text Springer PDF.
2. **DFT table precision (`Derivation` Sec. 1):**
   - Removed the unverified `0.042 (ZPE)` value from row **S0** (retaining the directly verified $0.088\text{--}0.09\text{ eV}$ quoted in opened Liu et al. 2024 p. 4 and Li et al. 2024 p. 613).
   - Tightened row **S1b** ($V_1 \approx -0.40\text{ eV}$ from $0.700\text{ eV}$ escape minus $0.30\text{ eV}$ entry in Li et al. 2026 `d5cp04264j`, plus $0.24\text{ eV}$ entry from Ma et al. 2023 via Li et al. 2024 p. 612, and $\sim -0.62\text{ eV}$ deeper trap in Echeverri Restrepo et al. 2020) and row **S3a** ($-0.42\text{ to }-0.58\text{ eV}$ directly from Li et al. 2024 Figs. 2b & 5b) and **4NN distance** ($5.89\text{ Å}$ matching Li et al. 2024 Fig. 1b4).
   - Updated `## Sources` to reflect PubMed PMIDs (`41542999`, `42065553`, `37882790`) opened alongside Crossref metadata.
3. **`verify.py` improvements:**
   - Added Check 1 verification of all four $y = 1/4$ counterexamples and exhaustive $2\times 2\times 2$ enumeration (`198` bound-saturating states, `5` families, `82` non-spanning across $(001)$).
   - Used exact `1.0 / 6.0` in Check 2 (`6 - 1/y == 0.000`) with explicit assertions verifying nonzero $f_{\text{acc,int}}$ and monotonic $O(1/h)$ skin decay at $y = 1/6$ alongside $g_{\text{vac}} = 0$.
   - Accelerated `anneal_kawasaki_mc` via `math.exp`, `.tolist()` inner-loop indexing, and reuse of identical Check 2 realizations in Check 4 (verified bit-for-bit identical output, zero warnings under `python3 -W error`).
