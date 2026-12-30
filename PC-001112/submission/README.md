# PC-001112: Structure-based criteria for the synthesizability of predicted crystal phases

**Claim:** `partial result` (Issue `#11638`, Revision Round 2).

This folder contains the full write-up ([SOLUTION.md](SOLUTION.md)), revision log and issue-text updates ([CHANGES.md](CHANGES.md)), standalone offline physics engine ([crystal_physics.py](crystal_physics.py)), standalone offline verification suite ([verify.py](verify.py)), and CC-BY-4.0 benchmark data bundle (`data/`).

---

## Overview & Explicit Scope

We derive and evaluate an oxidation-state-free, 3D-structure-based crystal synthesizability potential $\Psi_0(\mathcal{C})$ computed directly from raw atomic geometry—lattice matrix $L \in \mathbb{R}^{3\times 3}$, fractional coordinates $\{\mathbf{f}_i\}$, and atomic numbers $\{Z_i\}$—together with universal elemental covalent radii (Cordero et al. 2008) and Pauling electronegativities. Using Minkowski lattice reduction with integer unimodular tracking, integer Hermite Normal Form (HNF) primitive-cell reduction with circular-mean orbit merging, complete Euclidean-ball neighbor shells with $C^2$ smooth finite-support cutoffs, tie-free species-resolved point-distance distributions (PDD), and smooth-weighted reciprocal-sphere planar cleavage, every descriptor in $\Psi_0$ is independent of cell presentation to floating-point machine precision under $O(3)$ rotations/reflections, origin translations, $GL(3,\mathbb{Z})$ basis changes, integer supercells, and atom permutations (150-crystal Materials Project audit: `0/150` changing by $> 10^{-9}$, max descriptor change $\le 2.84 \times 10^{-14}$, max $\Psi_0$ change $\le 7.55 \times 10^{-15}$; discrete orbit-clustering thresholds remain step functions within machine epsilon of a threshold).

Combining three dimensionless statistical-mechanical mechanisms with zero fitted numerical weights yields:
$$\Psi_{0,\text{core}}(\mathcal{C}) \;=\; \underbrace{\ln \bar{m}}_{\text{I: Assembly}} \;+\; \underbrace{\big(d_{\text{cage}} - 2\,\Phi_{\text{dis}}^{\max}\big)}_{\text{II: Order–disorder resistance}} \;+\; \underbrace{\Big(\tfrac{1}{3}\ln \max(\lambda_{\min}, 10^{-3}) - \ln\!\big(1 + \tfrac{\hat{\gamma}_W}{\gamma_0}\big)\Big)}_{\text{III: 3D rigidity–cleavage CNT ratio}},$$
$$\Psi_{0,\text{full}}(\mathcal{C}) \;=\; \Psi_{0,\text{core}}(\mathcal{C}) + \Delta_{\text{shell}} - \sigma_{\text{strain}}, \qquad \Psi_{0,\text{loc}}(\mathcal{C}) \;=\; \Psi_{0,\text{full}}(\mathcal{C}) - \ln\bar{m},$$
$$\Psi_0^{\text{th}}(\mathcal{C}) \;=\; -\ln\!\left(1 + \frac{\max(E_{\text{hull}}, 0)}{E_0}\right) + \Psi_0(\mathcal{C}), \qquad \gamma_0 = 0.10\text{ \AA}^{-2},\quad E_0 = 25\text{ meV/atom}.$$

### Explicit Evaluation Scope & Limitations
1. **Retrospective benchmarks (not a blind test):** The functional form of $\Psi_0$ was developed on the labelled Materials Project (MP) dataset (`N = 130,418` valid crystals from Aydın Dec 2026, Zenodo `24925791`), and the external laboratory transfer set from Di Gianluca, Hamlin et al. (Nov 2026, Zenodo `24119590`, `N = 34` arc-melted ternaries) was inspected during development prior to the final write-up. Accordingly, **neither MP nor Hamlin is a blind test**; MP is evaluated via 5-fold chemical-system-grouped CV, 80-element LOEO CV, and retrospective chronological ICSD deposition-order holdouts, and Hamlin is evaluated as a retrospective external transfer benchmark with zero weights fitted on Hamlin.
2. **Where structure-only $\Psi_0$ ties or trails $-E_{\text{hull}}$:**
   - **Full MP overall ($N = 130{,}418$):** $\Psi_{0,\text{core}}$ (`0.7546`, $p = 0.25$) and $\Psi_{0,\text{full}}$ (`0.7530`, $p = 0.37$) statistically **tie** $-E_{\text{hull}}$ (`0.7484`).
   - **Within fixed space groups (`W-SG`):** $\Psi_{0,\text{core}}$ (`0.6351`), $\Psi_{0,\text{full}}$ (`0.6467`), and $\Psi_{0,\text{loc}}$ (`0.6444`) **trail** $-E_{\text{hull}}$ (`0.7048`).
   - **Same-composition polymorph pairs:** $\Psi_{0,\text{core}}$ (`63.29%` Label A / `65.02%` Clean C) **trails** $-E_{\text{hull}}$ (`71.42%` / `72.09%`).
   - **Retrospective Hamlin et al. (Nov 2026) 34-target arc-melting set:** $\Psi_{0,\text{core}}$ (`0.5962`), $\Psi_{0,\text{full}}$ (`0.6827`), and $\Psi_{0,\text{loc}}$ (`0.7163`) **trail** signed DFT hull depth `-hull_rest_meV` (`0.8221`), though they exceed clipped 0 K $-E_{\text{hull}}$ (`0.5769`), `Trivial-5` (`0.4904`), and `PRIS-2` (`0.4423`).
3. **Where structure-only $\Psi_0$ clearly outperforms $-E_{\text{hull}}$:**
   - **On-hull phases ($E_{\text{hull}} = 0$):** $\Psi_{0,\text{core}}$ (`0.6878`) / $\Psi_{0,\text{full}}$ (`0.6874`) vs $-E_{\text{hull}}$ (`0.5000`, $\Delta = +0.1878$, $p < 10^{-300}$).
   - **Metastable gray zone ($0 < E_{\text{hull}} \le 0.10\text{ eV/atom}$):** $\Psi_{0,\text{core}}$ (`0.7669`, $\Delta = +0.0835$, $p = 4.2 \times 10^{-38}$) / $\Psi_{0,\text{full}}$ (`0.7654`) vs $-E_{\text{hull}}$ (`0.6834`).
   - **High-energy metastable phases ($E_{\text{hull}} > 0.10\text{ eV/atom}$):** $\Psi_{0,\text{full}}$ (`0.7423`, $\Delta = +0.2799$, $p = 7.4 \times 10^{-99}$) vs $-E_{\text{hull}}$ (`0.4624`).
   - **Chronologically clean retrospective ICSD gray-zone holdouts (`ICSD < 450,000`, excluding the `600,001–700,000` Pauling-File intermetallic block):** $\Psi_{0,\text{full}}$ reaches `0.7663–0.7901` vs $-E_{\text{hull}}$ `0.6839–0.7190` ($q = 0.8$: `0.7812` vs `0.7024`, $\Delta = +0.0788$, $p = 4.3 \times 10^{-16}$).
4. **Combining structure with $E_{\text{hull}}$ ($\Psi_0^{\text{th}}$ and OOF-CS `Phys-6+Eh` / `Phys-10+Eh`):**
   - Full MP: $\Psi_{0,\text{core}}^{\text{th}}$ (`0.8101`, $+0.0617$) and $\Psi_{0,\text{full}}^{\text{th}}$ (`0.8111`, $+0.0627$), beating $-E_{\text{hull}}$ on **80/80 elements** in LOEO CV and gaining $+0.023$–$0.030$ within space groups (`W-SG`: `0.7276` / `0.7343` vs `0.7048`). `Phys-6+Eh` reaches `0.8199` overall, `0.8075` gray zone, and `0.8317` Clean Chron. ICSD $q = 0.8$ (AUPRC `0.1616` vs `0.0984`).
   - Same-composition polymorph pairs: $\Psi_{0,\text{core}}^{\text{th}}$ gains `+2.45 pp` (Label A: `73.87%` vs `71.42%`) and `+2.94 pp` (Clean C: `75.04%` vs `72.09%`); `Phys-10+Eh` reaches `75.33%` / `76.54%`.
   - Retrospective Hamlin transfer: adding $\Psi_{0,\text{full}}$ or $\Psi_{0,\text{loc}}$ to signed DFT hull depth (`0.8221` all-34 / `0.8750` vs disordered) yields point AUROCs `0.8413 / 0.9000` (P@8 `0.625`) and `0.8510 / 0.9250` (P@8 `0.500`), with paired bootstrap 95% CIs on the gain spanning zero (`[-0.0433, +0.0913]` and `[-0.0240, +0.0962]`); 3/3 DFT-discrepant laboratory polymorph battles ranked correctly by $\Psi_{0,\text{full}}$.
5. **Mechanistic validation & honest pure-phosphorus audit (Hittorf's violet phosphorus paradox remains open):**
   - Zero-DFT broken-bond Wulff estimator $\hat{\gamma}_W$: Spearman $\rho = 0.8894$ ($p = 2.51 \times 10^{-44}$) vs DFT Wulff slabs across $N = 127$ MP crystals; reproduces Zeng et al. (2024)'s $\text{LiTiOPO}_4$ metastable crossover ($\hat{\gamma}_{\min}(t)/\hat{\gamma}_{\min}(o) = 0.8366$ vs DFT `0.7647`); confirms the Navrotsky–Zeng CNT sign flip across $130{,}418$ MP crystals.
   - **Hittorf's violet phosphorus (`mp-568348`, 84 atoms, $P2/c$) is NOT resolved by this method:** `I_split_th` is not a term of any $\Psi_0$ score, and across all $N = 12$ pure-phosphorus polymorphs in MP (7 experimental, 5 theoretical), `I_split_th = 0` for **4 of 5 theoretical** structures as well as **6 of 7 experimental** ones (pure-P $\text{AUROC}(-I_{\text{split}}^{\text{th}}) = 0.5429$; full-MP `0.5186`). Evaluated directly on its actual terms, structure-only $\Psi_0$ ranks Hittorf's violet phosphorus **below** an unrealized theoretical 4-atom $Pmna$ (SG 53) polymorph (`Psi0_core`: `#3` `+2.592` vs `#2` `+2.667`; `Psi0_full`: `#3` `+3.013` vs `#2` `+3.116`; `Psi0_loc`: `#5` `+1.627` vs `#3` `+1.730`; pure-P AUROCs `0.6857` / `0.6286` / `0.6857` vs `-E_hull` `0.6000`). Hittorf P ranks `#1` on $\Psi_0^{\text{th}}$ only because MP PBE DFT (without vdW dispersion) puts `mp-568348` at $E_{\text{hull}} = 0.0000\text{ eV/atom}$. Oganov's Hittorf violet phosphorus paradox therefore remains **open**.

---

## Summary Comparison Table

| Method / Published Record | Scope / Evaluation Regime | Full MP AUROC (All / Gray / $>0.10$ / On-Hull) | Within-SG (`W-SG`) | Clean Chron. ICSD Gray-Zone ($q=0.8$) | Same-Comp. Polymorphs (FormAcc A / C) | Retrospective Lab Arc-Melting (Hamlin 2026: All34 / vsDisord; not blind) |
|---|---|---|---|---|---|---|
| **Issue #7399** (Huang, Dec 2026) | Synthetic 1D Becker–Döring chain only | N/A | N/A | N/A | N/A | N/A |
| **DFT $-E_{\text{hull}}$** (Aydın Dec 2026; reproduced) | Full DFT convex hull | `0.7484` / `0.6834` / `0.4624` / `0.5000` | **`0.7048`** | `0.7024` (AUPRC `0.0984`) | `71.42%` / `72.09%` | Clipped: `0.5769` / `0.5500`; **Hull depth: `0.8221` / `0.8750`** |
| **Trivial-5** (`sg,ns,ne,v,IG`, 5-fold CS CV) | MP metadata + $I_G$ (dev set) | `0.7210` / `0.7285` / `0.6845` / `0.6498` (`+Eh`: `0.7909`) | `0.5279` (`+Eh`: `0.6971`) | `0.6293` | — | `0.4904` / `0.4375` (P@8 `0.125`) |
| **PRIS / PSS** (Song, Law & Cheng, `2609.01209v2`) | Ionic PSS; charge-free `PRIS-2` (`v_atom, eta_site`, CV) | `PRIS-2`: `0.7283` / `0.7412` / `0.7343` / `0.6374` (`+Eh`: `0.7961`) | `0.5659` (`+Eh`: `0.6840`) | `PRIS-2+Eh`: `0.8199` | Ionic PSS: `68.1%` (vs `75.0%` $E_{\text{hull}}$); `PRIS-2`: `69.35%` / `72.07%` | `PRIS-2`: `0.4423` / `0.4000` (P@8 `0.125`) |
| **PU-CGCNN CLscore** (Jang et al. 2020) | 470k-param GNN (in-sample on $N=98{,}453$ overlap) | `0.9342` (in-sample) | — | Published temporal (`2510.19251v2` T1): `0.7253` | `65.44%` / `66.69%` | Not evaluated |
| **SyntheFormer / SynCoTrain** (`2510.19251v2` T1) | Neural nets on 2019–2025 MP split ($N=12{,}784$) | — | — | Published temporal: `0.7350` / `0.6971` | Not evaluated | Not evaluated |
| **$\Psi_{0,\text{core}}$ / $\Psi_{0,\text{full}}$ (0-fit, structure ONLY)** | Zero DFT, zero fitted weights (developed on MP) | `0.7546` / **`0.7669`** / **`0.7390`** / **`0.6878`** (`full`: `0.7530` / **`0.7654`** / **`0.7423`** / **`0.6874`**) | `0.6351` / `0.6467` ($\Psi_{0,\text{loc}}$: `0.6444`) | $\Psi_{0,\text{full}}$: **`0.7812`** | $\Psi_{0,\text{core}}$: `63.29%` / `65.02%` | `core`: `0.5962`/`0.6750`; `full`: `0.6827`/`0.7250`; `loc`: `0.7163`/`0.8250` |
| **$\Psi_0^{\text{th}}$ (0-fit + $E_{\text{hull}}$)** | Zero fitted weights + Boltzmann $E_{\text{hull}}$ | `core+Eh`: **`0.8101`** / **`0.8025`** / `0.6632` / **`0.6878`** (`full+Eh`: **`0.8111`** / **`0.8012`**) | **`0.7276`** / **`0.7343`** | $\Psi_{0,\text{full}}^{\text{th}}$: **`0.8230`** | $\Psi_{0,\text{core}}^{\text{th}}$: **`73.87%` / `75.04%`** | With hull depth: `0.8413`/`0.9000` (`loc`: `0.8510`/`0.9250`; CI spans 0); 3/3 lab battles |
| **`Phys-6` / `Phys-10` (5-fold CS CV)** | 6 (or 10) physical 3D invariants, OOF-CS on MP | `Phys-6`: `0.7680`; `Phys-6+Eh`: **`0.8199`** / **`0.8075`** / `0.7277` / `0.6813` | `Phys-6+Eh`: **`0.7379`** (`Local-6+Eh`: **`0.7415`**) | `Phys-6+Eh`: **`0.8317`** (AUPRC `0.1616`) | `Phys-10`: `71.29%`/`73.05%`; `Phys-10+Eh`: **`75.33%` / `76.54%`** | MP-trained `Local-6`: `0.7212` / `0.8625` (P@8 `0.500`) |

---

## Files in This Folder

- [SOLUTION.md](SOLUTION.md): Complete 7-section write-up (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`).
- [CHANGES.md](CHANGES.md): Revision Round-2 item-by-item response to reviewer comments plus verbatim drop-in replacement blocks for live GitHub Issue `#11638`.
- [crystal_physics.py](crystal_physics.py): Pure NumPy/SciPy 3D crystal structure physics engine (38 invariants).
- [verify.py](verify.py): Standalone offline verification script covering all 8 suites (invariance, raw-geometry audit, DFT Wulff / $\text{LiTiOPO}_4$ / pure-P audit, full MP + LOEO CV, retrospective chronological ICSD holdout, same-composition polymorph pairs, retrospective Hamlin transfer, and chemsys-clustered bootstrap CIs).
- `data/mp_benchmark_130418.npz` & `data/raw_structures_bundle.json.gz`: Offline CC-BY-4.0 benchmark feature table (`N = 130,418`) and 673 bundled raw structures (`500` MP audit, `127` DFT Wulff, `34` Hamlin targets, `6` classic cases, `6` battle polymorphs).

---

## Reproduce

```bash
python3 -I -W error verify.py
```

- **Dependencies:** Python 3 standard library, `numpy`, and `scipy` only (zero network access, CWD-independent).
- **Expected result:** Exits with code `0` in ~1–2.5 minutes with zero warnings, reproducing every number in [SOLUTION.md](SOLUTION.md), [README.md](README.md), and [CHANGES.md](CHANGES.md).
