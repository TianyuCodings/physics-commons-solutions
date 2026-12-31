# Revision Summary for PC-008308 (Addressing Issue #15166 Review Comments)

This revision directly addresses both numbered reviewer requests on GitHub issue `#15166` (`revision-1`, 2026-12-30).

---

## Request 1: Disclosure, calibration, non-independent status, and with/without tables for the 6.2 THz $V_N$ Breit–Wigner term

**Reviewer request:**
> 1. Please state in SOLUTION.md (Result and Verification) that the 6.2 THz V_N resonance is an added Breit-Wigner term rather than a T-matrix output, say how R_res = 2.2e13 s^-1 and gamma_r = 1.8 THz were fixed (or derive them), and do not count the resulting kappa(150 K) < kappa(300 K) as an independent check. Please also show the main tables with and without this term; at 800 K, 5 dpa, SC-11BN we find 0.235 with it and 0.386 without.

**Changes implemented:**
1. **Explicit disclosure in `## Result`, `## Derivation`, `## Verification`, and `verify.py`:**
   - Stated upfront in `## Result`, `## Derivation` (Sec. 2), and `## Verification` (items 3–4) that our unrelaxed nearest-neighbor $15\times 15$ $T$-matrix (`bare`) does **not** produce a $6.2\text{ THz}$ resonance (yielding monotonic $\kappa_{\text{bare}}(150\text{ K}) > \kappa_{\text{bare}}(300\text{ K})$), and that the $6.2\text{ THz}$ $V_N$ resonance is an **added phenomenological Breit–Wigner term** (`+BW`) superposed onto `V_N_bare`.
2. **Transparent fixing/calibration of $R_{\text{res}} = 2.20\times 10^{13}\text{ s}^{-1}$ and $\gamma_r = 1.8\text{ THz}$:**
   - Documented in `## Derivation` (Sec. 2) and computed explicitly inside `verify.py` (Section 3B):
     - $\nu_r = 6.2\text{ THz}$ is taken directly from Li, Zheng, Cui, and Guo (*PRB* **110**, L060101, 2024).
     - $\gamma_r = 1.8\text{ THz}$ fixes the spectral crossover against 300 K intrinsic 3ph+4ph scattering across $4\text{–}10\text{ THz}$ ($6.08$ vs $5.05\text{ GHz}$ at $4\text{ THz}$, $100.39$ vs $7.89\text{ GHz}$ at $6.2\text{ THz}$, $20.06$ vs $15.27\text{ GHz}$ at $10\text{ THz}$, dropping below intrinsic $15.91 < 18.54\text{ GHz}$ at $12\text{ THz}$ at $0.02\%$/atom).
     - 1-parameter least-squares fits of $R_{\text{res}}$ (at $\nu_r = 6.2$, $\gamma_r = 1.8\text{ THz}$) to Li et al.'s published $0.02\%$ $V_N$ benchmark $\kappa(150, 300, 450\text{ K}) = (702, 787, 705)\text{ W m}^{-1}\text{K}^{-1}$ in `pure11` c-BN yield $1.27\times 10^{13}\text{ s}^{-1}$ (per-atom convention, $c_{V_N} = 4\times 10^{-4}$/prim) and $3.69\times 10^{13}\text{ s}^{-1}$ (per-N-site convention, $c_{V_N} = 2\times 10^{-4}$/prim), whose geometric mean is $2.16\times 10^{13}\text{ s}^{-1} \approx 2.20\times 10^{13}\text{ s}^{-1}$.
     - Added explicit high-frequency asymptote disclosure ($0.51\times$ `V_N_bare` at $20\text{ THz}$, $0.89\times$ at $30\text{ THz}$) and an $R_{\text{res}}$ sensitivity table at DEMO 5 dpa, `SC-11BN` (`800 K`: `0.386` bare, `0.267` per-atom fit, `0.235` nominal, `0.203` per-N-site fit).
3. **Removed $\kappa(150\text{ K}) < \kappa(300\text{ K})$ as an independent check:**
   - Separated independent $15\times 15$ $T$-matrix mathematical invariants (ASR $8.88\times 10^{-16}$, all-160-frequency matrix optical theorem $1.17\text{–}1.32\times 10^{-12}$, max condition number $14.51$, non-negativity across all 12 defect rates, weak Tamura limit $0.9822$) in `## Verification` item 3 and `verify.py` Section 3A from the Breit–Wigner calibration sanity reproduction in item 4 and Section 3B, explicitly labeling $\kappa(150\text{ K}) < \kappa(300\text{ K})$ as a calibration reproduction rather than an independent validation.
4. **All main tables reported BOTH with (`+BW`) and without (`bare` $15\times 15$ $T$-matrix):**
   - Updated Tables 1–5 in `SOLUTION.md` and Sections 5A–6 in `verify.py` to show side-by-side `+BW` and `bare` results across all doses, temperatures, $T_{\text{irr}}/T_{\text{meas}}$ grids, microstructures (`SC`/`PC`), ITER 2-yr exposure, and nonlinear divertor armour thicknesses.
   - **Before / After highlight (`SC-11BN`, DEMO 5 dpa, $T_{\text{meas}} = T_{\text{irr}}$):**
     - `600 K`: `0.135` (`+BW`, only value reported previously) $\to$ **`0.135` (`+BW`) / `0.271` (`bare`)**
     - `800 K`: `0.235` (`+BW`) $\to$ **`0.235` (`+BW`) / `0.386` (`bare`)** *(matches reviewer's `0.235` and `0.386` verbatim)*
     - `1000 K`: `0.570` (`+BW`) $\to$ **`0.570` (`+BW`) / `0.677` (`bare`)**
     - `1073 K`: `0.756` (`+BW`) $\to$ **`0.756` (`+BW`) / `0.804` (`bare`)**
     - `1200 K`: `0.931` (`+BW`) $\to$ **`0.931` (`+BW`) / `0.940` (`bare`)**
     - Divertor ITER-water $T_{\text{rev}} = 1600\text{ K}$, DEMO 5 dpa `SC-11BN` $d^{\text{ELMs}}$ (corrected with Carslaw–Jaeger $2/\sqrt{\pi}$ factor matching *PRX Energy* Table IV): `2.44 mm` (previous $\sqrt{2/\pi}$ `+BW`) $\to$ **`0.96 mm` (`+BW`) / `2.53 mm` (`bare`)**.

---

## Request 2: Reconciling $E_m(V_N) = 3.2\text{ eV}$ (`2.6–3.8 eV`) with Atobe et al., *JJAP* **32**, 2102 (1993) (`1.79 eV`)

**Reviewer request:**
> 2. Please reconcile E_m(V_N) = 3.2 eV (range 2.6-3.8 eV) with Atobe et al., JJAP 32, 2102 (1993), whose abstract reports about 1.79 eV recovery for a signal tentatively assigned to an electron trapped in a nitrogen vacancy: either justify why it is not V_N migration or include it in the envelope. With only E_m(V_N) set to 1.79 eV in verify.py, SC-11BN at 800 K, 5 dpa changes from 0.235 to 0.771, outside the stated 0.205-0.572.

**Changes implemented (both physical reconciliation AND explicit inclusion in the expanded envelope):**
1. **Direct primary citation and physical reconciliation (`## Derivation` Sec. 3, `## Sources` #7):**
   - Directly cited Atobe et al., *Jpn. J. Appl. Phys.* **32**, 2102–2104 (1993) (and corrected the previous submission's erroneous attribution of Atobe 1993/2000 inside Tararan et al. `arXiv:1806.11446`, citing Atobe 1993, Atobe 2000, Azarko 2005, Orellana & Chacham 2001, and Limpijumnong & Van de Walle 2004 directly).
   - Presented three physical reasons why Atobe's $1.79\text{ eV}$ thermal decay of the $g = 2.006 \pm 0.001$ ESR signal after $25\text{ K}$ neutron irradiation need not represent isolated long-range $V_N$ migration: (i) interstitial-mediated Frenkel-pair recombination ($N_i + V_N \to \text{N}_N$) driven by $E_m(I) \approx 1.8\text{ eV}$ (close to Turiansky et al.'s $E_m(\text{Li}_i) = 1.86\text{ eV}$), (ii) thermal electronic detrapping / spin-state conversion ($V_N^0 \to V_N^+ + e^-$) of neutral $V_N$ donor states located $\sim 1.7\text{ eV}$ below the CBM (Nguyen et al., `arXiv:2402.08464`), and (iii) comparison with tetrahedral III-nitride DFT-NEB vacancy barriers ($E_m(V_N^+) = 4.3\text{ eV}$, $E_m(V_N^{3+}) = 2.6\text{ eV}$ in GaN, Limpijumnong & Van de Walle 2004) and c-BN RC1–RC4 optical vacancy annealing around $1000\,^\circ\text{C}$ (Zaitsev et al. 1986; Shishonok & Steeds 2002; reviewed in Tararan et al. 2018).
2. **Explicit inclusion of $E_m(V_N) = 1.79\text{ eV}$ in the expanded kinetic envelope and divertor tables (`## Result` Tables 2 & 5, `verify.py` Sections 5C & 6):**
   - Because direct c-BN DFT-NEB barriers for $V_N$ across charge states do not yet exist, expanded the kinetic envelope from $E_m(V_N) \in [2.60, 3.80]\text{ eV}$ to **$E_m(V_N) \in [1.79, 3.80]\text{ eV}$**, reporting side-by-side the DFT-analog sub-envelope (`Opt-DFT`), the isolated Atobe-1993 branch (`At-1.79`, both `+BW` and `bare`), a stoichiometric $V_B$-rate-limited loop-dissolution diagnostic (`At-1.79 V_B-lim`), and the full optimistic upper bound (`Opt-At1.79`).
   - Explained the microscopic mechanism behind the `0.235 -> 0.771` jump at $800\text{ K}$: mobile $V_N$ both annihilates $c_{V_N}$ ($4.0\times 10^{-3} \to 3.9\times 10^{-6}$, collapsing `+BW` `0.771` and `bare` `0.772` onto each other) and shrinks Frank loops ($\rho_{\text{loop}}: 4.5\times 10^{15} \to 6.6\times 10^{13}\text{ m}^{-2}$), diverting $B_i$ into $B_i$–$V_B$ recombination ($c_{V_B}: 3.6\times 10^{-3} \to 5.9\times 10^{-4}$); under $V_B$-rate-limited stoichiometric loop dissolution, retention at $800\text{ K}$ is an intermediate **`0.542`**.
   - **Before / After kinetic envelope (`SC-11BN`, DEMO 5 dpa, $T_{\text{meas}} = T_{\text{irr}}$):**
     - `600 K`: `[0.056, 0.311]` $\to$ **`[0.056, 0.553]`** (`At-1.79`: `0.368` `+BW` / `0.457` `bare` / `0.350` $V_B$-lim)
     - `800 K`: `[0.205, 0.572]` $\to$ **`[0.205, 0.793]`** (`At-1.79`: **`0.771`** `+BW` / **`0.772`** `bare` / `0.542` $V_B$-lim — *matches reviewer's `0.771` verbatim*)
     - `1000 K`: `[0.309, 0.852]` $\to$ **`[0.309, 0.908]`** (`At-1.79`: `0.888` / `0.888` / `0.653`)
     - `1073 K`: `[0.399, 0.901]` $\to$ **`[0.399, 0.936]`** (`At-1.79`: `0.918` / `0.918` / `0.761`)
     - `1200 K`: `[0.754, 0.955]` $\to$ **`[0.754, 0.962]`** (`At-1.79`: `0.952` / `0.952` / `0.939`)
     - `1400–1500 K`: unchanged (`[0.965, 0.982]` / `[0.980, 0.986]`), confirming that the high-$T$ transmutation asymptote is insensitive to $E_m(V_N)$.
   - **Before / After kinetic envelope (`SC-natBN`, DEMO 5 dpa, $T_{\text{meas}} = T_{\text{irr}}$):**
     - `600 K`: `[0.063, 0.276]` $\to$ **`[0.063, 0.351]`**
     - `800 K`: `[0.179, 0.379]` $\to$ **`[0.179, 0.434]`** (`At-1.79`: `0.429` `+BW` / `0.430` `bare` / `0.372` $V_B$-lim)
     - `1000 K`: `[0.271, 0.571]` $\to$ **`[0.271, 0.592]`**
     - `1073 K`: `[0.346, 0.657]` $\to$ **`[0.346, 0.674]`**
     - `1200 K`: `[0.623, 0.766]` $\to$ **`[0.623, 0.772]`**
   - **Divertor impact (`SC-11BN`, DEMO 5 dpa, $E_m(V_N) = 1.79\text{ eV}$, with Carslaw–Jaeger $2/\sqrt{\pi}$ factor):** ITER water-cooled $T_{\text{rev}} = 1600\text{ K}$ $d^{\text{ELMs}}$ rises from `0.96 mm` (`+BW`, nom) / `2.53 mm` (`bare`, nom) to **`4.13 mm` (`+BW`) / `4.98 mm` (`bare`)** (still below ITER's $6\text{ mm}$ tungsten minimum); at $T_m = 3240\text{ K}$, $d^{\text{ELMs}}$ rises from `7.97 / 9.91 mm` to **`12.00 / 12.85 mm`**. Under DEMO He cooling ($875\text{ K}$), $T_{\text{rev}} = 1600\text{ K}$ fails ($d^{\text{ELMs}} = 0.00\text{ mm}$, $\Delta T_{\text{ELM}} \ge 742.5\text{ K} > 725\text{ K}$) across all unirradiated and irradiated cases, whereas neglecting h-BN reversion ($T_m = 3240\text{ K}$) gives `14.79 mm` (`SC-11BN`) and `10.42 mm` (`SC-natBN`).

---

## Round-2 Adversarial Audit & Physics Fixes

1. **Corrected $\sqrt{2}$ ELM prefactor bug in Section 6 / Table 5 (`PRX Energy` printed Eq. 4 typo vs. Table IV):** Verified directly across *PRX Energy* **3**, 043002 (2024) Table IV that Fedrigucci, Marzari, and Ricci computed Table IV using the classical 1D semi-infinite Carslaw–Jaeger / Behrisch prefactor $2/\sqrt{\pi} = \sqrt{4/\pi}$ (reproducing `c-BN`: $49.44 / 39.73\text{ mm}$ and `W`: $18.32 / 10.53\text{ mm}$ to $0.00\text{ mm}$), whereas printed Eq. (4) on p. 4 contains a $\sqrt{2/\pi}$ typo previously copied into `verify.py` and `SOLUTION.md`. Correcting $\sqrt{2/\pi} \to \sqrt{4/\pi}$, upgrading Section 6 to a converged 94-point master temperature grid (eliminating the $0.24\text{ mm}$ `N=25` trapezoidal overshoot at $3240\text{ K}$), and enforcing *PRX Energy* Eq. (5) ($d^{\text{ELMs}} > d^*$) yields consistent, tighter divertor thickness bounds (including `DEMO He (875 K), T_rev = 1600 K` failing at $d^{\text{ELMs}} = 0.00\text{ mm}$ even unirradiated, and `ITER 1473 K` `SC-11BN` 10 dpa `+BW` failing Eq. 5 at $0.10 < d^* = 0.19\text{ mm}$).
2. **Expanded $15\times 15$ $T$-matrix mathematical verification & full parameter disclosure:** Upgraded `verify.py` Section 3A to verify the matrix optical theorem and matrix conditioning across **all 160 frequencies** ($0.5\text{–}40.0\text{ THz}$, relative error $\le 1.32\times 10^{-12}$, $\max\kappa(I - G_0 V) \le 14.51$, zero negative rates across all 12 defect species); explicitly disclosed all `(dM_rel, lam_nn)` perturbation parameters in `SOLUTION.md` Derivation Sec. 2, including the on-site split-dumbbell interstitial proxy (`<0.1%` impact at $T_{\text{irr}} \ge 600\text{ K}$), the vacancy 2nd-neighbor mass-limit sensitivity (`<1.7%` at $800\text{ K}$), and the `add_nac=False` transport sensitivity (`-0.34%` to `-0.53%`).
3. **Primary-literature & citation accuracy fixes:** Verified `tararan_src/c-BN.tex` line 356 verbatim (RC1–RC4 centers anneal around `1000 °C`, removing the unsupported `700 °C` lower bound); added missing URL on UKAEA FISPACT-II reports (`Source #15`), added article number `021107` on Khan et al. (`APL Materials` **14**, 021107, 2026), cited all 18 listed sources cleanly in prose, and transparently noted abstract/index-only verification for paywalled references.

---

## Additional Quality & Audit Improvements

- **Updated `## Comparison with known results`:** Corrected the GitHub API status note to accurately cite issue `#15166` as our prior submission under revision (rather than "0 earlier submissions").
- **Terminology hygiene:** Audited `SOLUTION.md`, `CHANGES.md`, and `verify.py` to confirm zero restricted/overstated wording.
- **Self-contained execution check:** Re-ran `cd /tmp && python3 -W error /workspace/submission/PC-008308/verify.py` with exit code `0`, zero warnings (`48.1 s`), and verified verbatim match of every table entry in `SOLUTION.md` and `CHANGES.md`.
