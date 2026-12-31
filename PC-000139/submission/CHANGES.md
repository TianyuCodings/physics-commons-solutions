# Revision Notes (`CHANGES.md`) — Issue #11511 (PC-000139 / PC-139, Revision Round 2)

## Reviewer Requests Addressed (`#11511`, `2026-12-29T13:39:47Z`, `pc-intake:revision-2`)

### Reviewer Request 1
> 1. The earlier request is met in SOLUTION.md but not elsewhere, so please limit the issue title, the sections 'Which open part does this address?' and 'Earlier submissions this builds on', and PC-000139/README.md (still the previous write-up) to what SOLUTION.md now claims, removing the bounds and exclusions stated for all causal histories of the physical spectrum, the description of stiff-first as the true minimizer of I_C[w], and the statement that there are no earlier submissions.

### Reviewer Request 2
> 2. Please correct the comparison with Dorsch et al. (arXiv:2606.28502): Sec. V states that constant w gives the minimum amplitude within their family of matter- or radiation-then-stiff histories, so a stiff-first ordering lies outside that statement and does not refute it, although you may say that it qualifies their broader closing remark about the excluded region holding regardless of the reheating details.

---

## Detailed Summary of Changes (Old vs. New)

### 1. Addressing Request 1: Full Synchronization of Issue Metadata, `README.md`, `SOLUTION.md`, and `verify.py`

In Revision Round 1 (`8dde17012caa795e9907b72f9722a1b3fca47a7e`), only `submission/SOLUTION.md`, `submission/verify.py`, and the `### Result` block of issue `#11511` were updated, leaving the GitHub issue title, `### Which open part does this address?`, `### Earlier submissions this builds on`, and `PC-000139/README.md` at the obsolete Round-0 text (and causing mid-sentence truncation in the issue body). We fixed every location and tightened `SOLUTION.md` and `verify.py` further:

| Location | Old (Revision 1 / Pinned Round-0 Residue) | New (Revision 2) |
| :--- | :--- | :--- |
| **Issue Title** | `[PC-139] Solution: Variational lower bound on primordial gravitational-wave Delta N_eff for any causal post-inflationary equation of state` | `[PC-139] Solution: Variational bounds for the local constant-w PGW transfer functional I_C[w], linear tensor mode-equation analysis, and reheating constraints` |
| **`SOLUTION.md` H1 / `PC-000139/README.md`** | `PC-000139/README.md` still had Round-0 title *"Universal Variational Reheating Bounds..."*, physical-spectrum universal claims, and stiff-first as true minimizer of $\mathcal{I}_C[w]$. | `SOLUTION.md` H1 updated to `# Variational Bounds for the Local Constant-$w$ PGW Transfer Functional, Linear Tensor Mode-Equation Analysis, and Reheating Constraints (PC-000139)`; `PC-000139/README.md` must be replaced verbatim by `submission/SOLUTION.md` (see Synchronization section below). |
| **`Which open part`** | Round-0 text in `#11511` claimed *"We close this loophole rigorously across all measurable causal histories..."* and *"falsified across all causal reheating histories"* (and truncated mid-sentence). | Synchronized verbatim with `SOLUTION.md`'s revised `## Which open part` (**1,265 chars $\le$ 1,350**): explicitly cites accepted earlier submission `#11138`, scopes all variational theorems strictly to $\mathcal{I}_C[w]$ / $I[w]$, notes the $N_2^{-1/2}\to 0$ linear mode-equation bulk breakdown, and removes all universal physical-spectrum claims. |
| **`Earlier submissions this builds on` / `Comparison with known results`** | Round-0 text in `#11511` contradicted itself (*"Earlier issues: #11138. ... returned **0 earlier submissions** for PC-000139"*), claimed stiff-first is *"the true minimizer"*, stated universal physical-spectrum exclusions, and truncated mid-sentence. | Synchronized verbatim with `SOLUTION.md`'s `## Comparison with known results` (**2,238 chars; 2,263 chars with `Earlier issues: #11138.` lead-in, $\le$ 2,300**): removes all *"0 earlier submissions"* text, documents accepted PC-139 submission **`#11138`** (`xiaohuang-6`, `partial result`) and `#11511`, removes *"true minimizer of $\mathcal{I}_C[w]$"*, and corrects the Dorsch et al. comparison. |
| **`Result` length & scope** | `SOLUTION.md`'s `## Result` was ~8,500 chars and truncated mid-sentence (`g(w_{\ma`) in `#11511`. | Compressed to **3,197 chars $\le$ 3,200** (zero truncation!) while preserving Theorems 1–3, the exact $I[w]$ vs. $\mathcal{I}_C[w]$ minimizer distinction, the corrected Dorsch et al. comparison, mode-equation bulk breakdown, and all key 2025–2026 CMB/SO numbers strictly conditional on $\mathcal{I}_C[w]$ (with $\eta$ sensitivity and explicit `(ACT; SO-D)` pairs for all four cold plateau families). |
| **Stiff-first non-minimality for $\mathcal{I}_C[w]$ (`SOLUTION.md`, `verify.py`)** | `previous/SOLUTION.md` noted corner-smoothing only for $w_{\min} < 0$; `verify.py` still carried `[MIN]` / `MIN stiff->m` / `MAX` labels in $\mathcal{I}_C[w]$ and mode-equation tables; `SOLUTION.md` §Verification line 220 said *"PGW-minimizing ordering"*. | Removed all `[MIN]` / `MIN` / `true minimizer` labels for $\mathcal{I}_C[w]$ and mode-equation tables in both `SOLUTION.md` and `verify.py`. Extended Block 1D in `verify.py` to prove corner-smoothing lowers $\mathcal{I}_C[w]$ at **$w_{\min} = 0.0$ as well as $w_{\min} = -0.30$**: at $(N_{\rm re}=2.0, w_{\min}=-0.30, X_0=1.075)$ ($3.424358 \to 3.419485$, diff $-4.873\times 10^{-3}$, $> 2.457343$ floor), at $(N_{\rm re}=2.0, w_{\min}=0.0, X_0=1.600)$ ($5.889170 \to 5.888814$, diff $-3.557\times 10^{-4}$, $> 5.033157$ floor), and at $(N_{\rm re}=10.0, w_{\min}=0.0, X_0=8.000)$ ($3795.726369 \to 3795.726354$, diff $-1.450\times 10^{-5}$, $> 3794.200351$ floor). Consistently distinguish: bang-bang stiff-first $\to$ soft-second is the **unique global minimizer of $I[w]$**, and an $\mathcal{O}(e^{-X_0})$ **near-minimizer** (not exact global minimizer) of $\mathcal{I}_C[w]$. |

---

### 2. Addressing Request 2: Corrected Comparison with Dorsch et al. (`arXiv:2606.28502`)

We directly downloaded and read `arXiv:2606.28502v1` (Secs. I, IV.3, V, and VI) verbatim:

- **What Dorsch et al. Sec. V actually states:** In Sec. IV.3 and Sec. V, Dorsch et al. construct two one-parameter families of broken-power-law histories at fixed $(\bar w_{\rm reh}, T_{\rm reh})$—early matter domination ($w_{\rm m}=0$) or early radiation domination ($w_{\rm r}=1/3$) **followed by** stiff domination ($w_{\rm sd} \in [\bar w_{\rm reh}, 1]$)—and state in Sec. V:
  > *"The minimum amplitude occurs when $w_{\text{sd}} = \overline{w}_{\text{reh}}$ (and $f_{\text{sd}} = f_{\text{end}}$), which corresponds to the purely stiff scenario. Being the lowest-amplitude configuration, it sets the minimum threshold for exclusion: if this specific spectrum is ruled out, all other configurations within the family are strictly excluded for that same point in parameter space."*
  Within that soft-then-stiff family, constant $w \equiv \bar w_{\rm reh}$ genuinely gives the minimum amplitude (agreeing with our own upper envelope $X_{\max}(N)$ and explicitly verified by assertion `const < rad->stiff < matter->stiff` in `verify.py` Block 2D/2E/4).
- **What Dorsch et al.'s broader closing remarks state:** In Sec. V (*"Can reheating reconcile Starobinsky with CMB+BAO results after all?"*) they write: *"Our findings show that, regardless of the details of the reheating history, there will always be a region of certain exclusion by $\Delta N_{\text{eff}}$ bounds (the dark grey regions in figs. 6, 7, and 8), which is larger than the $1\sigma$ region allowed by ACT"* (see also Sec. I and Sec. VI).
- **Changes applied everywhere in `SOLUTION.md` (`## Result`, `## Claim`, `## Which open part`, `## Derivation` §4, `## Verification`, `## Comparison with known results`) and `verify.py`:**
  - **Removed** all wording claiming we *"refute"* Dorsch et al. Sec. V (`"Refutation of Constant-w Minimality in arXiv:2606.28502"` $\to$ `"Fixed-(\bar w_re, T_re) Envelope & Dorsch et al."`; `"Crucially, this refutes..."` $\to$ explicit within-family vs. outside-family distinction).
  - **Replaced** with the accurate statement: a **stiff-first $\to$ soft-second** history lies **outside** Dorsch et al.'s Sec. V family of early matter- or radiation-then-stiff histories and therefore **does not refute** Sec. V's within-family constant-$w$ minimality statement; however, it **qualifies** their broader closing remark (Secs. I, V, VI) that the constant-$w$ excluded region holds *"regardless of the details of the reheating history"*, because stiff-first $\to$ matter-second lowers the PGW amplitude below constant-$w$ ($1.592\times$ in $\mathcal{I}_C[w]$, $1.598\times$ full-range / $2.13\times$ $k \le 0.5k_{\rm end}$ classical mode equation, $1.716\times$ sharp dS BD, $1.44$–$1.85\times$ Starobinsky BD QFT at $\bar w_{\rm re}=0.60, N_{\rm re}=10$), opening a viable lower-$T_{\rm re}$ strip at moderate $\bar w_{\rm re} \in (0.59, 0.9)$ (Starobinsky $T_{\rm re}^{\min}(0.60)$: $45.0 \to 23.0\text{ MeV}$ under `P-ACT-LB+D+He`), while Theorems 1 & 3 confirm within $\mathcal{I}_C[w]$ that Starobinsky's $1\sigma$ ACT concordance region still remains excluded.

---

### 3. Verification Check (`verify.py`)

Running `python3 -B -W error verify.py` in `submission/PC-000139/` completed in **93.3 s** with **zero warnings**, **zero network calls** (Python 3 stdlib + `numpy` + `scipy` only), and **exit code 0**, verifying all analytic proofs, 4,000-history Monte Carlo tests, $w_{\min} \in \{-0.30, 0.0\}$ corner-smoothing non-minimality in $\mathcal{I}_C[w]$, Dorsch et al. Sec. V within-family (`const < rad->stiff < matter->stiff`) and outside-family (`stiff->matter < const`) orderings, alternating-$w$ bulk-period breakdown ($N_2^{-1/2}\to 0$), full-integral mode-equation / KKT / 2D-dip / multi-family BD QFT tests, and all 2025–2026 CMB/BAO/BBN/SO tables.

---

## GitHub Issue & README.md Synchronization

> **Action required on upload to `TianyuCodings/physics-commons-solutions` and Issue `#11511`:**
> 1. **Replace `PC-000139/README.md` verbatim with `submission/SOLUTION.md`** (removing the obsolete Round-0 write-up completely so `PC-000139/README.md` and `PC-000139/submission/SOLUTION.md` are identical).
> 2. **Update Issue `#11511` title and body sections** using the exact ready-to-paste text below (every section is verified below the GitHub issue field limits so nothing truncates).

### Revised Issue Title
```text
[PC-139] Solution: Variational bounds for the local constant-w PGW transfer functional I_C[w], linear tensor mode-equation analysis, and reheating constraints
```

### Revised `### Claim`
```markdown
improvement of the published record
```

### Revised `### Which open part does this address?` (1,265 chars $\le$ 1,350)
```markdown
PC-000139 seeks the reheating mechanism and $T_{\rm re}$ consistent with CMB, PGW, BBN, and dark-matter/baryogenesis bounds. Building on accepted submission `#11138` (cold-plateau inference at fixed $\bar w_{\rm re} = 0$), we address two open sub-problems and clarify where transfer-function bounds depart from linear tensor mode-equation dynamics:

1. **Variational theory for $\mathcal{I}_C[w]$/$I[w]$ & mode-equation audit:** The CMB depends only on $\ln R_{\rm rad} = \frac{1}{4}\int_0^{N_{\rm re}}(3w-1)\,dN$, whereas PGWs depend on the full history $w(N)$ (open in arXiv:2611.31285; soft-then-stiff only in arXiv:2606.28502 Sec. V). We solve the variational problem for $\mathcal{I}_C[w]$ and $I[w]$, show how stiff-first $\to$ soft-second qualifies arXiv:2606.28502's broader closing remark without refuting Sec. V, prove $N_2^{-1/2}\to 0$ bulk-period breakdown in the linear tensor mode equation, and stress-test full-integral behavior.
2. **Expanded-SO cold-vs-warm forecasts in $\mathcal{I}_C[w]$:** Extending arXiv:2606.12519 and `#11138` beyond $\bar w_{\rm re} = 0$, we compute $\mathcal{I}_C[w]$ ($\eta$-rescaled / BD-QFT) tension floors for cold plateau models ($\alpha$-E, $\alpha$-T, MHI, RGI) vs QCD-driven warm inflation at SO Benchmarks `C`/`D`.
```

### Revised `### Earlier submissions this builds on` (2,263 chars $\le$ 2,300)
```markdown
Earlier issues: #11138.

- **Earlier Physics Commons submissions on PC-000139 (`PC-139`):**
  - **Issue [`#11138`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11138) (accepted `partial result`, `xiaohuang-6`):** FLINT/Arb Mathieu/Lamé preheating monodromy, Boltzmann ODEs with lattice-QCD $g_*(T)$, 2026 update of arXiv:1104.2750, and arXiv:2606.12519/ACT plateau inference at $\bar w_{\rm re}=0$. Our work is complementary, extending PGW-reheating bounds beyond $\bar w_{\rm re}=0$ in $\mathcal{I}_C[w]$ and auditing the tensor mode equation.
  - **Issue [`#11511`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11511) (this submission, Revision 2):** Synchronizes `SOLUTION.md`, `README.md`, and issue metadata to $\mathcal{I}_C[w]$/$I[w]$, separates $I[w]$'s exact stiff-first minimizer from $\mathcal{I}_C[w]$'s near-minimizer, proves $N_2^{-1/2}\to 0$ bulk breakdown, and corrects the arXiv:2606.28502 comparison.
- **Dorsch et al. (arXiv:2606.28502):** Analyzed Starobinsky ($\alpha=1$) for constant-$w$ and matter/radiation-then-stiff histories ($\Delta N_{\rm eff}\le 0.40$, $n_t=0$ at $H_*^2$, $\mathcal{C}=1$, fixed $g_*=106.75$; $N_*\le 62.09$, $n_s\le 0.9688$). Sec. V states constant $w\equiv\bar w_{\rm re}$ minimizes amplitude **within** their soft-then-stiff family ($\bar w_{\rm re}\le w_{\rm sd}\le 1$). Stiff-first $\to$ soft-second lies **outside** that family and **does not refute** Sec. V, but **qualifies** their closing remark (Secs. I, V, VI) that the constant-$w$ excluded region holds regardless of reheating details: it lowers PGWs below constant-$w$ ($1.592\times$ in $\mathcal{I}_C$, $1.598$–$2.13\times$ mode eq., $1.44$–$1.85\times$ Starobinsky BD QFT at $\bar w_{\rm re}=0.60$), opening a lower-$T_{\rm re}$ strip while Theorems 1 & 3 confirm in $\mathcal{I}_C[w]$ that Starobinsky's $1\sigma$ ACT region stays excluded.
- **Other literature:** Extends constant-$w$/fixed-$g_*$ studies (arXiv:2505.04615, 2510.18656, 2611.31285) to time-dependent $w(N)$ in $\mathcal{I}_C[w]$ with SM $g_*$ (1803.01038), adopts 1905.11960's $\mathcal{C}(w)$ while proving bulk breakdown, extends 2606.12519 beyond $\bar w_{\rm re}=0$, and uses 2501.01369, 2501.17226, 2503.14454, 2506.20707, 2512.05108, 1104.2750.
```

### Revised `### Result` (3,197 chars $\le$ 3,200)
```markdown
We prove three variational theorems for the **local constant-$w$ PGW transfer functional $\mathcal{I}_C[w]$** (and WKB functional $I[w]$) over measurable causal $w(N)\in(-1/3,w_{\max}]$ ($1/3<w_{\max}\le 1$), analyze where the **linear tensor mode equation** departs from $\mathcal{I}_C[w]$, and apply the $\mathcal{I}_C[w]$ ($\eta$-rescaled) bounds to 2025–2026 CMB/BAO/BBN and expanded Simons Observatory (SO) data:

1. **Theorem 1 ($\mathcal{I}_C[w]$ Floor):** Under NEC ($\dot H\le 0$) and $w(N)\in(-1/3,w_{\max}]$, $\Delta N_{\rm eff,GW}^{\rm loc}[w]$ with $\mathcal{C}(w)=\frac{1}{\pi}(2/p)^{2p}\Gamma^2(p+\frac{1}{2})$ ($p=\frac{2}{1+3w}$, arXiv:1905.11960) obeys
   $$\Delta N_{\rm eff, GW}^{\rm loc}[w] \ge C_g(T_{\rm re})\frac{H_{\rm end}^2}{12\pi^2 M_{\rm Pl}^2}g(w_{\max})\big(R_{\rm rad}^4 - 1\big), \quad g(w)\equiv\frac{\mathcal{C}(w)(1+3w)}{2(3w-1)},$$
   with equality iff $w=w_{\max}$ a.e. ($\mathcal{P}_t\equiv\mathcal{P}_t(k_{\rm end})$), $g(1)=4/\pi\approx 1.273240$, via $\frac{d}{dp}\ln g(p)\ge 1.618157>0$ on $[1/2,1)$ (stronger for $n_t\le 0$, Cor. 1.1).
2. **Theorem 2 (Fixed-$(\bar w_{\rm re},T_{\rm re})$ & Dorsch et al.):** **Stiff-first $\to$ soft-second** and **soft-first $\to$ stiff-second** uniquely minimize and maximize $I[w]$. For $\mathcal{I}_C[w]$, stiff-first $\to$ soft-second is an $\mathcal{O}(e^{-X_0})$ **near-minimizer** (not exact: corner smoothing lowers $\mathcal{I}_C$ at $w_{\min}\le 0$, above floor) below constant-$w$ by $g(\bar w_{\rm re})/g(w_{\max})$ ($1.592\times$ in $\mathcal{I}_C$, $1.598$–$2.13\times$ mode eq., $1.44$–$1.85\times$ Starobinsky BD QFT at $\bar w_{\rm re}=0.60$). Lying **outside** Dorsch et al.'s (arXiv:2606.28502, Sec. V) soft-then-stiff family, it **does not refute** Sec. V, but **qualifies** their closing remark that the constant-$w$ excluded region holds regardless of reheating details (Starobinsky $T_{\rm re}^{\min}(0.60)$: $45.0\to 23.0\text{ MeV}$; SM $g_*$ boosts $C_g$ $2.150\times$ at $5.96\text{ MeV}$).
3. **Theorem 3 ($\mathcal{I}_C[w]$ Ceiling):** Pivot matching cancels $M_{\rm Pl},A_s,V_0,T_{\rm re},g_*$: $N_*^{\max}=\ln(T_0/k_*)+\ln(H_*/H_{\rm end})+\frac{1}{4}\ln[\frac{7\pi^4}{30}(\frac{4}{11})^{4/3}\frac{\Delta N_{\rm eff}^{\max}}{\eta\,g(w_{\max})}]$ ($f_{\rm end}^{\max}=5.073\times 10^{10}\text{ Hz}$ at $\eta=1$, $\Delta N_{\rm eff}<0.1374$; $\eta\equiv\mathcal{I}_{\rm mode}/\mathcal{I}_C^{\rm floor}$).
4. **Mode Equation & $\mathcal{I}_C[w]$ Bounds:** Periodic $w\in\{1,-1/3^+\}$ drives bulk-period yields to $0$ as $N_2^{-1/2}$ ($0.565\times\mathcal{I}_C$ for $(3,3)$; $-2.5\%$ to $-19.1\%$ below $g(1)\Delta(e^X)$ for $(3,0.7)$), ruling out local-in-$N$ bounds; sharp dS BD ($k\le k_{\rm end}$) gives $0.880\times$ at $w=1$, though full-integral classical, KKT ($X_0=8$), and plateau BD QFT ($3.72$–$6.28\times$) stay above floor. In $\mathcal{I}_C[w]$ ($\eta=1$ [$0.5$; BD $4\times$]): Starobinsky $n_s\le 0.96898$ ($2.07\sigma$ [$2.05$; $2.13$] `ACT`; $2.78\sigma$ `SO-D`), $\alpha$-T $\le 0.96868$ ($2.17$; $2.92\sigma$), $\alpha$-E $\le 0.97179$ ($1.14$; $2.41\sigma$), MHI $\le 0.97082$ ($1.46$; $2.20\sigma$), $5.09$–$6.86\sigma$ (`SO+Euclid D`); RGI, QCD-WI fit ($0.00\sigma$).
```

### Revised `### Sources used`
```markdown
All sources below were downloaded and opened directly (arXiv HTML / PDF and metadata):

1. W. Buchmüller, K. Schmitz, G. Vertongen, *Entropy, Baryon Asymmetry and Dark Matter from Heavy Neutrino Decays*, DOI: [10.1016/j.nuclphysb.2011.06.004](https://doi.org/10.1016/j.nuclphysb.2011.06.004), [arXiv:1104.2750](https://arxiv.org/abs/1104.2750) (2011; `[posed]` source).
2. L. Ming, M. Drewes, *Observing Cosmic Reheating with the expanded Simons Observatory*, DOI: [10.1103/g7l3-d9w8](https://doi.org/10.1103/g7l3-d9w8), [arXiv:2606.12519](https://arxiv.org/abs/2606.12519) (2026; `[progress]` / `[restated as open]` source).
3. K. Saikawa, S. Shirai, *Primordial gravitational waves, precisely: The role of thermodynamics in the Standard Model*, JCAP **05** (2018) 035, DOI: [10.1088/1475-7516/2018/05/035](https://doi.org/10.1088/1475-7516/2018/05/035), [arXiv:1803.01038](https://arxiv.org/abs/1803.01038).
4. D. G. Figueroa, E. H. Tanin, *Ability of LIGO and LISA to probe the equation of state of the early Universe*, JCAP **08** (2019) 011, DOI: [10.1088/1475-7516/2019/08/011](https://doi.org/10.1088/1475-7516/2019/08/011), [arXiv:1905.11960](https://arxiv.org/abs/1905.11960).
5. N. Barbieri, T. Brinckmann, S. Gariazzo, M. Lattanzi, S. Pastor, O. Pisanti, *Current constraints on cosmological scenarios with very low reheating temperatures*, DOI: [10.1103/j5rj-dz1k](https://doi.org/10.1103/j5rj-dz1k), [arXiv:2501.01369](https://arxiv.org/abs/2501.01369) (2025).
6. C. Eröncel, Y. Gouttenoire, R. Sato, G. Servant, P. Simakachorn, *A universal bound on the duration of a kination era*, Phys. Rev. Lett. **135**, 101002 (2025), DOI: [10.1103/k7ty-gwjg](https://doi.org/10.1103/k7ty-gwjg), [arXiv:2501.17226](https://arxiv.org/abs/2501.17226).
7. E. Calabrese et al. (ACT Collaboration), *The Atacama Cosmology Telescope: DR6 Constraints on Extended Cosmological Models*, [arXiv:2503.14454](https://arxiv.org/abs/2503.14454) (2025).
8. M. R. Haque, S. Pal, D. Paul, *Improved Predictions on Higgs-Starobinsky Inflation and Reheating with ACT DR6 and Primordial Gravitational Waves*, DOI: [10.1016/j.physletb.2025.139852](https://doi.org/10.1016/j.physletb.2025.139852), [arXiv:2505.04615](https://arxiv.org/abs/2505.04615) (2025).
9. E. Camphuis et al. (SPT-3G Collaboration), *SPT-3G D1: CMB temperature and polarization power spectra and cosmology from 2019 and 2020 observations of the SPT-3G Main field*, DOI: [10.1103/7wt3-9v2y](https://doi.org/10.1103/7wt3-9v2y), [arXiv:2506.20707](https://arxiv.org/abs/2506.20707) (2025/2026).
10. J. Ellis, M. A. G. Garcia, K. A. Olive, S. Verner, *Constraints on Attractor Models of Inflation and Reheating from Planck, BICEP/Keck, ACT DR6, and SPT-3G Data*, [arXiv:2510.18656](https://arxiv.org/abs/2510.18656) (2025).
11. E. McDonough, E. G. M. Ferreira, *The spectrum of $n_s$ constraints from DESI and CMB data*, [arXiv:2512.05108](https://arxiv.org/abs/2512.05108) (2025/2026).
12. G. C. Dorsch, L. P. C. Leão, L. M. B. Alves, L. C. A. Miranda, B. M. D. Sena, *Reheating matters: Starobinsky inflation in light of joint CMB+BAO results and gravitational-wave forecasts*, [arXiv:2606.28502](https://arxiv.org/abs/2606.28502) (2026).
13. K. Carrion, L. E. Padilla, G. Germán, J. C. Hidalgo, *Reheating Constraints on the $\alpha$-Starobinsky Model and Implications for Inflation Decays*, [arXiv:2611.31285](https://arxiv.org/abs/2611.31285) (2026).
```
