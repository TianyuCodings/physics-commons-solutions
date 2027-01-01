# Revision Summary for PC-006203 (Response to Review on Issue #12959)

Every point raised in the review of issue #12959 has been addressed directly in both `verify.py` and `SOLUTION.md`. All numbers in `SOLUTION.md` are now computed and asserted directly by standalone `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network, zero external files; exits with code `0` in `87.9 s` from `/tmp`).

---

## Response to Reviewer Request 1: Field Ranges & Low-$B$ Margins

**Reviewer request:**
> Please make the stated field ranges match what `verify.py` computes, or add the missing calculations: the table scan covers only `1e18` to `1e19 G` and the droplets only `1, 2, 4.414` and `1e19 G`, and in our spot checks the smallest table margin was about `0.53 MeV/A` at `1e17 G` and `0.60 MeV/A` at `5e17 G` (still excluded, but below the stated `0.63` to `1.0 MeV/A`).

**Changes made:**
1. **Extended both the microscopic-table scan and the droplet scan in `verify.py` (Parts 1, 3B, 4A, 4B, 4D)** to cover the **entire stated field range** $B \in [10^{17}, 1.5\times 10^{19}]\ \mathrm{G}$ on a common 13-point magnetized grid ($B/10^{18}\ \mathrm{G} = 0.1, 0.2, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.414, 6.0, 8.0, 10.0, 15.0$), plus the $B = 0$ unmagnetized baseline.
2. **Expanded the table scan from 36 to all 63 combinations** (all 9 BMEX tables $\times$ all 7 EOSs: `NL3*`, `DD-ME2`, `DD-PC1`, `NL3*+LM`, `DD-PC1+LM`, `SLy4`, `SGII`) across all 13 fields, and evaluated all 7 unrestricted compressible droplets ($Z \le 220, N \le 500$) on the exact same 13 fields, plus Wigner–Seitz finite nuclear size ($+u/2$, $Z \le 480, N \le 520$) for all three Hartree RMF functionals at $B = 4.414, 10.0, 15.0\times 10^{18}\ \mathrm{G}$.
3. **Reproduced and explicitly reported the reviewer's low-$B$ margins** in `SOLUTION.md` and `verify.py`:
   - $B = 0$ baseline (9 BMEX tables): $Z_{\max} = 50$, $\min\Delta g_{\mathrm{excl}} = 0.5157\ \mathrm{MeV/A}$ (`UNEDF2`, $(104, 260)$).
   - $B = 10^{17}\ \mathrm{G}$: $0.529\text{--}0.530\ \mathrm{MeV/A}$ across all 63 table combinations (matching the reviewer's $\approx 0.53\ \mathrm{MeV/A}$ spot check).
   - $B = 2\times 10^{17}\ \mathrm{G}$: global table minimum $0.525\text{--}0.530\ \mathrm{MeV/A}$.
   - $B = 5\times 10^{17}\ \mathrm{G}$: $0.596\text{--}0.630\ \mathrm{MeV/A}$ across all 63 table combinations (matching the reviewer's $\approx 0.60\ \mathrm{MeV/A}$ spot check).
   - $Z_{\max}$ over all 63 table combinations and all 13 fields updated from $\le 50$ to **$\le 52$** (`NL3*` reaches $Z = 52$ at $1.5\times 10^{18}\ \mathrm{G}$; the other 6 EOSs stay at $\le 50$).
   - Updated the unrestricted droplet minima across the full 13-point grid: zero-Fock Hartree RMF global minima are **$0.377\ \mathrm{MeV/A}$** (`NL3*` at $6\times 10^{18}\ \mathrm{G}$), **$0.391\ \mathrm{MeV/A}$** (`DD-ME2` at $4.414\times 10^{18}\ \mathrm{G}$), and **$0.517\ \mathrm{MeV/A}$** (`DD-PC1` at $6\times 10^{18}\ \mathrm{G}$); spin-repulsive droplet global minima are **$0.525\ \mathrm{MeV/A}$** (`SGII` at $10^{17}\ \mathrm{G}$), **$0.750$** (`DD-PC1+LM`), **$0.787$** (`SLy4`), and **$0.898\ \mathrm{MeV/A}$** (`NL3*+LM` at $2\times 10^{17}\ \mathrm{G}$).

---

## Response to Reviewer Request 2: Finite-Nucleus Coverage, Arithmetic, Convergence, and Total-Energy $S_{kn}$

**Reviewer request:**
> Please add code and output for, or remove or narrow, these finite-nucleus statements: `NL3*` drip brackets at `0.5e18` and `2e18 G`, a `Z=104` drip line, the `B=0` drip range, `83` to `95` unbound neutrons for all three candidates at `2e18 G`, `N_F=18` convergence, and `'30 to 160 neutrons beyond the drip line'` (your `Z=120` bracket gives only about `20` to `32` at `N=260` and `0.5e18 G`); please also report total-energy separation energies `S_kn`, which Theorem 1 requires, instead of relying only on single-particle gaps.

**Changes made (all computed and asserted in `verify.py` Part 5, 94 self-consistent CDFT solves; added Newton solver for `NL3*` nonlinear $\sigma$ self-coupling, spin-split matrix assembly, and oblate ground-state basin initialization for $^{372}114_{258}$ at $0.5\times 10^{18}\ \mathrm{G}$ so all 94/94 solves and all 21 drip-line brackets converge strictly to $|\Delta E| < 10^{-3}\ \mathrm{MeV}$):**
1. **Added total-energy separation energies $S_{2n}$ and multi-neutron $S_{kn}$ (required by Theorem 1)** for every candidate SHN and every drip-line bracket:
   - Local two-neutron $S_{2n}(Z, N; B) = E_{\mathrm{tot}}(Z, N-2; B) - E_{\mathrm{tot}}(Z, N; B) - 2|\kappa_n|\mu_N B$ for **all three candidate SHN** ($^{372}114_{258}$, $^{388}120_{268}$, $^{404}122_{282}$, `DD-ME2`) at $B = 0.5, 1.0, 2.0, 4.414\times 10^{18}\ \mathrm{G}$: strictly negative everywhere, from $-4.31\text{ to }-4.83\ \mathrm{MeV}$ at $0.5\times 10^{18}\ \mathrm{G}$ down to $-22.39\text{ to }-24.18\ \mathrm{MeV}$ at $4.414\times 10^{18}\ \mathrm{G}$.
   - Direct multi-neutron $S_{kn}$ from bound drip-line isotopes to candidate SHN: e.g. for $^{388}120_{268}$, $S_{34n} = -55.98$ (`DD-ME2`) / $-55.02\ \mathrm{MeV}$ (`NL3*`) at $0.5\times 10^{18}\ \mathrm{G}$ down to $S_{140n} = -1168.28$ (`DD-ME2`) / $-1008.62\ \mathrm{MeV}$ (`NL3*`) at $4.414\times 10^{18}\ \mathrm{G}$; and for $^{372}114_{258}$ / $^{404}122_{282}$ (`DD-ME2`), $S_{42n} = -48.05$, $S_{50n} = -78.18\ \mathrm{MeV}$ at $0.5\times 10^{18}\ \mathrm{G}$ and $S_{74n} = -154.92$, $S_{82n} = -190.50\ \mathrm{MeV}$ at $1.0\times 10^{18}\ \mathrm{G}$.
   - Every single drip-line bracket reports **both** $S_{n,\mathrm{gap}}$ sign change and total-energy $S_{kn} < 0$.
2. **Added all missing `NL3*` and `DD-ME2` drip-line brackets at $B = 0, 0.5, 1.0, 2.0, 4.414\times 10^{18}\ \mathrm{G}$ for both $Z = 120$ and $Z = 104$**:
   - `Z=120, NL3*` at $0.5\times 10^{18}\ \mathrm{G}$: $234 \le N_{\mathrm{drip}} < 236$ ($S_{2n} = -0.81\ \mathrm{MeV}$); at $2.0\times 10^{18}\ \mathrm{G}$: $168 \le N_{\mathrm{drip}} < 176$ ($S_{8n} = -0.09\ \mathrm{MeV}$). Also tightened `Z=120, DD-ME2` at $0.5\times 10^{18}\ \mathrm{G}$ to $234 \le N_{\mathrm{drip}} < 236$ ($S_{2n} = -1.12\ \mathrm{MeV}$) and verified prolate branch at $2.0\times 10^{18}\ \mathrm{G}$ ($168 \le N_{\mathrm{drip}} < 184$, $S_{16n} = -7.27\ \mathrm{MeV}$).
   - Complete **`Z=104` drip line** in both `DD-ME2` ($192..200$, $168..176$, $144..152$, $112..120$) and `NL3*` ($192..208$, $168..184$, $144..160$, $112..124$) at $B = 0.5, 1.0, 2.0, 4.414\times 10^{18}\ \mathrm{G}$.
   - Explicit **$B = 0$ drip range**: both in self-consistent CDFT ($258 \le N_{\mathrm{drip}} < 260$ spherical for $Z=120$, with prolate `NL3*` bound at $N=304$, $\beta_2=+0.27$; $258 \le N_{\mathrm{drip}} < 266$ for $Z=104$) and across the 9 BMEX tables ($N_{\max}(104) = 230\text{--}300$, $N_{\max}(120) = 274\text{--}306$, Part 1).
3. **Computed all three candidate SHN at $B = 0.5, 1.0, 2.0, 4.414\times 10^{18}\ \mathrm{G}$ directly inside `verify.py`**, explicitly asserting $n_{\mathrm{unb}} = (83, 87, 95)$ for $^{372}114, ^{388}120, ^{404}122$ at $B = 2.0\times 10^{18}\ \mathrm{G}$ (and $(24, 26, 25)$ at $0.5$, $(52, 53, 62)$ at $1.0$, $(119, 124, 137)$ at $4.414\times 10^{18}\ \mathrm{G}$).
4. **Fixed the excess-beyond-drip-line arithmetic**: replaced the inaccurate `'30 to 160 neutrons'` statement with the exact bracket-derived bounds: for $Z = 120$, $N \in [260, 290]$ lies **24–56 neutrons** beyond $N_{\mathrm{drip}}$ at $0.5\times 10^{18}\ \mathrm{G}$ up to **116–162** (`NL3*`) / **124–162** (`DD-ME2`) at $4.414\times 10^{18}\ \mathrm{G}$; for $Z = 104$, **52–98** (`NL3*`) / **60–98** (`DD-ME2`) at $0.5\times 10^{18}\ \mathrm{G}$ up to **136–178** (`NL3*`) / **140–178** (`DD-ME2`) at $4.414\times 10^{18}\ \mathrm{G}$ (overall **24 to 178 neutrons**).
5. **Moved $N_F = 14, 16, 18$ basis convergence directly into `verify.py` (Part 5D)** and reported both converged and extreme-$B$ elongation behavior honestly:
   - Oblate $^{56}\mathrm{Fe}$ at $4.414\times 10^{18}\ \mathrm{G}$: $BE/A = (31.263, 31.278, 31.300)\ \mathrm{MeV}$ ($0.022\ \mathrm{MeV/A}$ from $16\to 18$), $n_{\mathrm{unb}} = (0,0,0)$.
   - $(120, 200)$ at $1.0\times 10^{18}\ \mathrm{G}$: $BE/A = (8.167, 8.176, 8.177)\ \mathrm{MeV}$ ($0.001\ \mathrm{MeV/A}$ from $16\to 18$), $n_{\mathrm{unb}} = (0,0,0)$.
   - $(120, 128)$ at $4.414\times 10^{18}\ \mathrm{G}$: explicitly documents hyper-prolate proton-LLL rod elongation ($\beta_2 = +0.95 \to +1.42$ as $N_F = 14 \to 18$) with $n_{\mathrm{unb}} = (0,0,0)$, accompanied by a direct prolate-basis ($\beta_0 = 0.50$, $\beta_2 = +1.65$) check on $^{388}120$ at $4.414\times 10^{18}\ \mathrm{G}$ confirming it remains deeply unbound ($S_{n,\mathrm{gap}} = -8.90\ \mathrm{MeV}$, $n_{\mathrm{unb}} = 113$, $S_{2n} = -21.30\ \mathrm{MeV}$).

---

## Response to Reviewer Request 3: Explicit Root-Finding of $B_{\max}$ & Exact $G'_{0,\mathrm{crit}}$

**Reviewer request:**
> Please compute the disappearance field `B_max` explicitly for each spin-repulsive functional and state the values, or withdraw the claim of resolving it: `verify.py` only prints a label from a hand-set bulk-energy cutoff, and our quick estimate with your droplet model gave about `1.76e18` (SGII), `1.82e18` (SLy4), `1.89e18` (DD-PC1+LM) and `1.95e18 G` (NL3*+LM), the last slightly outside the stated `1.7` to `1.9e18 G`.

**Changes made:**
1. **Added explicit `brentq` root-finding of $\min_{Z,N} g(Z, N; P=0, B_{\max}) = \mu_n^{\mathrm{drip}}(B_{\max})$ in `verify.py` (Part 3C)** on $B \in [1.55, 2.10]\times 10^{18}\ \mathrm{G}$ for every spin-repulsive functional in **both** the compressible droplet model and the AME2020-anchored BMEX model (and verified $\min_{B \ge 2.5} \Delta g_{\mathrm{surf}} > +1.13\ \mathrm{MeV/A}$ up to $1.5\times 10^{19}\ \mathrm{G}$):
   - `SGII`: Droplet **$1.7683\times 10^{18}\ \mathrm{G}$** ($B_* = 40061$, surf $(32, 39)$); BMEX+AME20 **$1.7919\times 10^{18}\ \mathrm{G}$** ($^{88}\mathrm{Sr}$).
   - `SLy4`: Droplet **$1.8094\times 10^{18}\ \mathrm{G}$** ($B_* = 40993$, surf $(34, 40)$); BMEX+AME20 **$1.7503\times 10^{18}\ \mathrm{G}$** ($^{88}\mathrm{Sr}$).
   - `DD-PC1+LM` ($G_0=0.4, G_0'=1.2$): Droplet **$1.8894\times 10^{18}\ \mathrm{G}$** ($B_* = 42805$, surf $(32, 37)$); BMEX+AME20 **$1.8067\times 10^{18}\ \mathrm{G}$** ($^{90}\mathrm{Zr}$).
   - `NL3*+LM` ($G_0=0.4, G_0'=1.2$): Droplet **$1.9455\times 10^{18}\ \mathrm{G}$** ($B_* = 44075$, surf $(34, 38)$); BMEX+AME20 **$1.8126\times 10^{18}\ \mathrm{G}$** ($^{90}\mathrm{Zr}$).
   - Updated the stated droplet range from `1.7–1.9e18 G` to **`1.77–1.95e18 G`** (droplet) and **`1.75–1.81e18 G`** (BMEX+AME20), explaining the $\sim 0.1\times 10^{18}\ \mathrm{G}$ droplet/AME2020 offset from RMF saturation binding ($-16.1\text{ to }-16.3\ \mathrm{MeV/A}$ vs LDM $-15.7\ \mathrm{MeV/A}$).
   - **Important numerical fixes discovered during verification (`SLy4` and RMF+LM)**:
     - Upgrading `solve_skyrme_eos` from 0.5-damped fixed-point iteration to exact nested 1D `brentq` on $(s_p, s_n)$ (verified against direct 2D variational energy minimization to $< 10^{-8}\ \mathrm{MeV}$) eliminated a Van Hove Landau-threshold fixed-point non-convergence artifact in the previous submission's `SLy4` solver (which artificially lowered $E_{\mathrm{NM}}$ by $\sim 0.10\ \mathrm{MeV/A}$ at $y = 0.45\text{--}0.46, \rho \approx 0.155\ \mathrm{fm}^{-3}$ and shifted `SLy4` droplet $B_{\max}$ upward from the true variational value $1.8094\times 10^{18}\ \mathrm{G}$ to $\approx 1.82\times 10^{18}\ \mathrm{G}$).
     - Upgrading `solve_rmf_eos` (`+LM`) from the approximate tensor-slot insertion (`dp_eff = dp_b - Usp`, `e_sp = -0.5*(...)`) to exact Euler–Lagrange spin-split Fermi energies $E_{F,q,s}^{\mathrm{Dirac}} = E_{F,q} - s U_{sq}$ via nested 1D `brentq` on $(s_p, s_n)$ (and unifying the physical CODATA nuclear magneton $\mu_N = e\hbar/(2 m_p c)$ across all nuclear-matter EOSs in Parts 1–4) eliminates a relativistic non-variational error up to $-1.69\ \mathrm{MeV/A}$ at $B = 10^{19}\ \mathrm{G}$ and is directly asserted in Part 3A (`|E_EL - E_var| = 2.14e-10 MeV/A`).
2. **Replaced the hand-set $M_{\mathrm{bulk}} < 6\ \mathrm{MeV/A}$ cutoff ($G_0' \gtrsim 0.85$) with an exact compressible-droplet computation of $G'_{0,\mathrm{crit}}$ (Part 3D)**:
   - Because the high-$B$ ($10\text{--}12\times 10^{18}\ \mathrm{G}$) surface droplet shifts to $y \approx 0.54$ with condensed bcc lattice binding, the exact droplet bifurcation threshold is **$G'_{0,\mathrm{crit}} = 1.063$** (`NL3*, G_0=0`), **$1.059$** (`NL3*, G_0=0.4`), and **$1.023$** (`DD-PC1, G_0=0.4`)—higher than the old heuristic `0.85`, while empirical Gamow–Teller / BHF / RHF values ($G_0' \approx 1.1\text{--}1.6$, canonical $1.2$) remain strictly in the permanent-disappearance regime.

---

## Summary Table: Old vs. New Numbers

| Quantity | Previous Submission (#12959) | Revised Submission |
|---|---|---|
| Table scan coverage | 36 combos (`4 EOSs`), $B \in [1, 10]\times 10^{18}\ \mathrm{G}$ | **63 combos (`7 EOSs`)**, $B \in [0.1, 15.0]\times 10^{18}\ \mathrm{G}$ + $B = 0$ |
| Table $\max Z$ / global $\min\Delta g_{\mathrm{excl}}$ | $Z \le 50$, stated $0.63\text{--}1.0$ (table $\ge 0.84$) | **$Z \le 52$** (`NL3*` at $1.5$), **$0.525\ \mathrm{MeV/A}$** ($0.2$), **$0.529\text{--}0.530$** ($0.1$), **$0.596\text{--}0.630$** ($0.5$) |
| Droplet scan coverage | 4 fields ($1, 2, 4.414, 10\times 10^{18}\ \mathrm{G}$) | **All 13 fields** $B \in [0.1, 15.0]\times 10^{18}\ \mathrm{G}$ |
| Droplet global $\min\Delta g_{\mathrm{excl}}$ | Hartree $\ge 0.42$, spin-rep $\ge 0.63$ | Hartree **$0.377\text{--}0.517$**, spin-rep **$0.525\text{--}0.898\ \mathrm{MeV/A}$** |
| Spin-repulsive $B_{\max}$ | Hand-set bulk label, stated `1.7–1.9e18 G` | Exact `brentq`: Droplet **`1.768, 1.809, 1.889, 1.946`**, BMEX+AME20 **`1.792, 1.750, 1.807, 1.813`** ($\times 10^{18}\ \mathrm{G}$) |
| Bifurcation threshold $G'_{0,\mathrm{crit}}$ | Heuristic $M_{\mathrm{bulk}} < 6 \Rightarrow G_0' \gtrsim 0.85$ | Exact droplet: **$1.063$** (`NL3*, 0`), **$1.059$** (`NL3*, 0.4`), **$1.023$** (`DD-PC1, 0.4`) |
| Finite-nucleus CDFT solves in `verify.py` | 30 solves, $S_{n,\mathrm{gap}}$ only, missing `NL3*` 0.5/2.0, `Z=104`, `B=0`, `2.0` SHN, `N_F=18` | **94 solves** (all 94/94 converged to $< 10^{-3}\ \mathrm{MeV}$), exact total-energy **$S_{2n}$ & $S_{kn}$** (Theorem 1), full `Z=120` & `Z=104` in `DD-ME2` & `NL3*` ($B=0..4.414$), all 3 SHN at $0.5..4.414$, explicit $N_F=14,16,18$ & prolate check |
| Neutrons beyond drip line ($N \in [260,290]$) | Erroneous `'30 to 160'` | Exact bracket bounds: **24–56** ($Z=120$) / **52–98** ($Z=104$) at $0.5$, up to **116–162** / **136–178** at $4.414\times 10^{18}\ \mathrm{G}$ |
| Citation & source compliance | Misstated initials/titles (`M. Servais`, `A. Mavroudis`, `X. Jiang`), wrong `PRC 108, 025803` for `2302.07923`, & conflated `Jiang2024`/`Jiang2025` | Corrected all authors/titles/journals/DOIs against primary sources (removed wrong `PRC 108, 025803`, corrected `Basilico, Colò & Roca-Maza` author order & DOI, separated Jiang & Chen 2024 `SLy6` from Jiang, Chen & Guo 2025 `UNEDF1(B)`, completed `Godbey et al. 2025` vol/page/DOI & Zenodo archives) |
