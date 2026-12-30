# Revision Changes for PC-000467 (Issue #11566 — Round 2)

This Round 2 revision (Revision 3) addresses both numbered reviewer requests in Comment 4 on `OpenRSI-Foundation/physics-commons#11566` (`needs-changes`). Every analytical identity, physical dipole coupling evaluation, unmodified TDGL ($V_{\text{sub}}=0$) baseline, and modified-TDGL ($V_{\text{sub}}>0$) collision run below and in `SOLUTION.md` is reproduced by `/workspace/submission/PC-000467/verify.py` (tested via `cd /workspace/submission/PC-000467 && python3 -B -W error verify.py`, exit code `0`, zero warnings, runtime `75.9 s` / `1.3 min < 5 min`).

---

## Response to Round 2 Reviewer Requests

### Point 1: Restating the Suite 7 wall-collision result ($V_{\text{sub}}=0$ baseline, physical dipole scale $g_D$, and modified-model framing)

> *Reviewer request:* "Please restate the wall-collision result: nucleation appears only after you add the hand-designed potential V_sub, which is not part of the 18-component GL/TDGL model (with its strength set to zero, your Suite 7 setup gives zero B-phase width), so either derive the sub-phase energy difference from physical terms of the model, or say that it occurs only in a modified model with an assumed potential and remains neither established nor ruled out, removing statements that it succeeds or is realized inside bosonic TDGL (note that the assumed difference of 0.2 to 1.0 times the A-B free-energy difference is thousands of times the dipole energy scale)."

**How addressed:**
1. **Removed every claim of in-model bosonic TDGL realization:** Removed all statements claiming that Yang–Tye–Shlaer domain-wall collision nucleation "succeeds", "is realized inside bosonic TDGL", or "works in bosonic TDGL" from `SOLUTION.md`, `verify.py`, and this file.
2. **Quantified the physical nuclear dipole energy scale $g_D$ vs. $\Delta f_{AB}$ (new Part 7A of `verify.py`, Sec. 5A of `SOLUTION.md`, citing Thuneberg `arXiv:cond-mat/0005074` Eq. 51 and RWS `arXiv:1908.04190` Eq. 2.10):**
   - Evaluated $g_D = \frac{\mu_0}{40}\left(\hbar\gamma N(0)\ln\frac{1.1339\cdot 0.45\,k_B T_F}{k_B T_c}\right)^2$ on RWS Table II across $P = 0, 18, 22, 34\text{ bar}$, yielding $\xi_D = \sqrt{K_1/g_D} = 49.30, 12.84, 11.16, 8.32\,\mu\text{m}$ (matching RWS's $\sim 15\,\mu\text{m}$ at $18\text{ bar}$ and YTS's $\sim 8\,\mu\text{m}$ at melting pressure).
   - Proved on $R_A$ that $f_{\text{dipole}}(A_A) = g_D\Delta_A^2[\frac{1}{3} - (\hat d\cdot\hat\ell)^2]$, so the maximum possible bulk dipole energy difference between any two A configurations is $\Delta f_D^{\max}(A) = g_D\Delta_A^2$, giving:
     - At $P=34\text{ bar}, T=0.30\,T_c$: $g_D/|\alpha| = 2.158\times 10^{-6}$, $\Delta f_D^{\max}(A)/\Delta f_{AB} = 3.270\times 10^{-5}$ (or $2.263\times 10^{-5}$ at nominal $\xi_D = 10\,\mu\text{m}$). Hence $\Delta V = (0.20\text{--}1.00)\,\Delta f_{AB}$ exceeds the physical bulk dipole scale by **$6.12\times 10^3$ to $3.06\times 10^4\times$**.
     - At $P=34\text{ bar}, T=0.10\,T_c$: $g_D/|\alpha| = 1.678\times 10^{-6}$, $\Delta f_D^{\max}(A)/\Delta f_{AB} = 1.879\times 10^{-5}$, so $\Delta V = 0.50\,\Delta f_{AB}$ is **$2.66\times 10^4\times$** the physical dipole scale.
3. **Proved structural absence of metastable elevated bulk A sub-phases in physical GL (new Part 7B of `verify.py`, Sec. 5A of `SOLUTION.md`):**
   - In $f_{\text{bulk}} + f_{\text{dipole}} + f_{\text{field}}$ ($H < H_{AB}$), all bulk A local minima are strictly degenerate ($\hat d = \pm\hat\ell$ at $H=0$; $\hat d = \pm\hat\ell\perp\mathbf{H}$ at $H>0$), verified by $160$ multi-start 18-component BFGS runs ($80$ at $H=0$, $80$ at $H=100\text{ mT}$; A-minimum energy spreads $1.70\times 10^{-9}$ and $3.88\times 10^{-8}$).
   - Exact $18\times 18$ Hessian at $(34\text{ bar}, 0.30\,T_c, g_D/|\alpha|=2.158\times 10^{-6})$ at Newton-polished stationary points ($\|\nabla f\|<10^{-15}$) shows equilibrium dipole-locked $A_{\text{lock}}$ has $0$ negative eigenvalues ($3$ zero modes, $2$ dipole-locking modes $+6g_D/|\alpha| = +1.295\times 10^{-5}$) whereas exact stationary dipole-unlocked $A_{\text{unlk}}$ ($\hat d\perp\hat\ell$) is a **1-mode unstable saddle** ($-6g_D/|\alpha| = -1.295\times 10^{-5}$, $4$ symmetry zero modes). Artificially inflating $g_D$ to $0.05$ ($2.32\times 10^4\,g_D^{\text{phys}}$) destabilizes dipole-locked A itself ($2$ negative eigenvalues, $s_2/s_1 = 0.211$).
4. **Explicitly verified unmodified 18-component bosonic TDGL ($V_{\text{sub}} = 0$) baselines (new Part 7C of `verify.py`, Sec. 5B of `SOLUTION.md`):**
   - Running the exact Suite 7 1+1D cyclic setup with **$V_{\text{sub}} = 0, g_D = 0$** at $T=0.10\,T_c$ and $T=0.30\,T_c$ gives **`0.0` B-phase width**.
   - Running with **$V_{\text{sub}} = 0$ and physical $f_{\text{dipole}}$** ($g_D/|\alpha| = 2.158\times 10^{-6}$ at $0.30\,T_c$ for both locked and unlocked $A_M$, and $1.678\times 10^{-6}$ at $0.10\,T_c$ for unlocked $A_M$) gives **`0.0` B-phase width** in every case.
5. **Restated verdict everywhere:** B-phase nucleation in Suite 7 occurs **only in a modified TDGL model** augmented by the hand-designed phenomenological potential $V_{\text{sub}}$ ($\Delta V = (0.20\text{--}1.00)\,\Delta f_{AB}$, $6.1\times 10^3$–$3.1\times 10^4\times$ the dipole scale). Wall-collision nucleation in physical bosonic TDGL remains **neither established nor ruled out**.

---

### Point 2: Synchronizing Issue #11566 Title, Claim, `Which open part`, `Comparison with known results`, `Result`, and `PC-000467/README.md`

> *Reviewer request:* "Please bring the issue title, Claim, open-part and builds-on fields, and README.md, into line with the revised SOLUTION.md, since they still announce a negative resolution of part (ii) for all four mechanisms and rigorous global lower bounds, which your revision withdraws."

**How addressed:**
1. **Audited live Issue `#11566` and pinned Round 1 `PC-000467/README.md`:** Confirmed that Round 1 had left the GitHub Issue Title (`Solution: No fast intrinsic bulk nucleation...`), `Claim` (`negative result`), `Which open part`, `Earlier submissions this builds on`, and `PC-000467/README.md` at the stale Round 0 text, while Round 1's `Result` (13,100 chars) truncated mid-sentence at GitHub's 3500-char limit.
2. **Enforced strict field caps in `SOLUTION.md` so ZERO truncation occurs on upload:**
   - Clean revised H1 `# Title` at line 1 of `SOLUTION.md`.
   - `## Claim`: `partial result`
   - `## Result`: **3328 / 3350 chars** (below GitHub's 3500-char limit)
   - `## Which open part`: **1385 / 1400 chars** (below GitHub's 1500-char limit)
   - `## Comparison with known results`: **2353 / 2400 chars** (below GitHub's 2500-char limit)
3. **Zero stale phrases anywhere in `SOLUTION.md`:** Automated regex audit confirms `0` occurrences of stale blanket-exclusion, unconditional-bound, or bosonic-TDGL wall-collision realization wording across the entire `SOLUTION.md`.
4. **Synchronization block provided below:** The `## Issue Text and README.md Synchronization` section provides the exact revised fields (byte-for-byte identical to `SOLUTION.md`) and explicitly flags that **GitHub Issue `#11566` and parent `PC-000467/README.md` must be synced/regenerated from `submission/SOLUTION.md` on upload**.

---

## Summary Table: Old (Round 1 / Live Issue #11566) vs. New (Round 2 / Revision 3)

| Field / Quantity | Old (Round 1 / Live Issue #11566) | New (Round 2 / Revision 3) |
|---|---|---|
| **Issue #11566 Title** | `[PC-467] Solution: No fast intrinsic bulk nucleation of 3He-B from supercooled 3He-A in an 18-component strong-coupling Ginzburg-Landau analysis` | `[PC-467] Partial result: Conditional homogeneous-bounce bounds, conservative virial no-go theorem, Q-ball two-branch energetics, and modified-TDGL wall-collision audit in 18-component 3He GL/TDGL theory` |
| **Issue #11566 `Claim`** | `negative result` (stale Round 0) | `partial result` (synced with `SOLUTION.md`) |
| **`Result` length & status** | `13,100` chars in Round 1 `SOLUTION.md` (truncated at `3500` chars on Issue #11566); claimed wall collisions "realized" / "succeed" inside bosonic TDGL | **`3328` chars** (`<= 3350`, zero truncation); wall collisions restated as **modified-model only**, physical bosonic TDGL **neither established nor ruled out** |
| **`Which open part` & `Comparison` / `README.md`** | Live Issue #11566 & `README.md` still held stale Round 0 text (blanket exclusion of all 4 mechanisms; unconditional bounds) | **`1385 / 1400`** & **`2353 / 2400`** chars; `0` stale phrases; synced with `SOLUTION.md` & flagged for Issue #11566 + `PC-000467/README.md` regeneration |
| **Suite 7: Unmodified TDGL ($V_{\text{sub}}=0$)** | Not run/reported for cyclic triple in Round 1 | Explicitly verified: `0.0` B-width at $0.10\,T_c$ and $0.30\,T_c$ ($g_D=0$), and `0.0` B-width with physical $f_{\text{dipole}}$ (locked & unlocked $A_M$ at $0.30\,T_c$, unlocked $A_M$ at $0.10\,T_c$) |
| **Suite 7: Physical dipole scale $g_D$ vs. $\Delta V$** | Not compared quantitatively to $V_{\text{sub}}$ | Thuneberg `cond-mat/0005074` Eq. 51: $\xi_D(34\text{ bar})=8.32\,\mu\text{m}$, $g_D/|\alpha|=2.158\times 10^{-6}$ ($0.30\,T_c$), $\Delta f_D^{\max}/\Delta f_{AB} = 3.270\times 10^{-5}$ ($0.30\,T_c$) and $1.879\times 10^{-5}$ ($0.10\,T_c$). Ad hoc $V_{\text{sub}}$ ($\Delta V=(0.20\text{--}1.00)\Delta f_{AB}$) is **$6.12\times 10^3$–$3.06\times 10^4\times$** dipole scale. Stationary unlocked A is a 1-mode saddle ($-6g_D/|\alpha|$); $160$ BFGS starts in $f_{\text{bulk}}+f_{\text{dip}}+f_H$ confirm $0$ elevated A minima; inflated $g_D=0.05$ destabilizes locked A itself |
| **Suite 7: Modified-model ($V_{\text{sub}}>0$) runs** | Presented as bosonic TDGL realization | Explicitly labeled **modified model with ad hoc $V_{\text{sub}}$**: same verified numbers (`177.4 xi` at $0.10\,T_c, \Delta V=0.50\Delta f_{AB}$, `168.0 xi` at $0.30\,T_c$, cutoff $v_{\text{coll}}/c_T=0.209$, controls `0.0`) |
| **Suite 3: $34\text{ bar}, t=0.20$ conditional 3D LB** | `2.4982e+05` (`t`-scan) vs `2.4974e+05` (`P`-scan) | **`2.4974e+05`** in BOTH `t`-scan and `P`-scan (spherical UB `5.3735e+05`, `ntw/TW=0.4084`, `res18=2.4e-13`) via unified virial-manifold warm-start Newton polish |
| **Sources & `verify.py`** | 15 opened sources; `174.0 s` | 16 opened sources (added Thuneberg `cond-mat/0005074`); `verify.py` exits `0` in **`75.9 s`** (`< 5 min`, zero warnings under `python3 -B -W error`) |

---

## Issue Text and README.md Synchronization

> **Upload note for submission pipeline (`@coordinator` / `rsi-submit`):** On upload, **GitHub Issue `#11566`** (`Title`, `Claim`, `Which open part does this address?`, `Earlier submissions this builds on`, `Result`, `Sources used`) **and the parent repository file `PC-000467/README.md`** must ALL be regenerated/synced directly from `/workspace/submission/PC-000467/SOLUTION.md` so that zero stale Round 0 / Round 1 text remains anywhere on GitHub.

### Revised Issue Title (GitHub Issue #11566)

`[PC-467] Partial result: Conditional homogeneous-bounce bounds, conservative virial no-go theorem, Q-ball two-branch energetics, and modified-TDGL wall-collision audit in 18-component 3He GL/TDGL theory`

### Revised Document H1 Title (`SOLUTION.md` / `PC-000467/README.md`)

`# Conditional homogeneous-bounce bounds, conservative virial no-go theorem, Q-ball two-branch energetics, and modified-TDGL wall-collision audit in 18-component 3He GL/TDGL theory`

### Revised `Claim`

`partial result`

### Revised `Which open part` (1385 / 1400 chars — byte-for-byte identical to `SOLUTION.md`)

PC-467 asks (i) what nucleates $^3$He-B in supercooling experiments, and (ii) whether a fast intrinsic bulk process operates when radiation, wall effects, and trapped seeds are suppressed (`arXiv:2401.07878`, `2401.06079`, `2503.24288`).

We make **partial progress on part (ii)** in 18-component bosonic GL/TDGL theory without excluding all intrinsic pathways:
- **Constrained under stated hypotheses:** (a) no bulk spinodal or third minimum of $f_{\rm bulk}$; (b) conditional bounds $E_c^{\rm 3D}/k_B T\ge 2.497\times 10^5$ and $S_E^{\rm 4D}/\hbar\ge 9.789\times 10^4$ (assuming radial $K=1$ global optimality and GL extrapolation); (c) no classical $E=0$ bulk resonant-tunneling bound state at $\gamma=\Gamma=0$ (nor for $L<L_{\min}$ at $\Gamma\ne 0,\gamma=0$); (d) $Q=0$ thermal activation via a Q-ball saddle exceeds $E_c(0)$.
- **Open on part (ii):** non-radial bounce optimality and Eilenberger/Keldysh kinetics; damped/noisy or $L\ge L_{\min}$ ($\Gamma\ne 0$) resonant tunneling; pre-existing Q-ball catalysis near $Q_{\max}(T)$; and Yang–Tye–Shlaer wall collisions, which give `0.0` B-width in unmodified TDGL ($V_{\rm sub}=0$, with/without $f_{\rm dip}$) and nucleate only with ad hoc $V_{\rm sub}$ ($6.1\times 10^3$–$3.1\times 10^4\times$ dipole scale), remaining neither established nor ruled out.
- **Part (i)** (radiation and surface/cavity seeding) is outside our scope.

### Revised `Result` (3328 / 3350 chars — byte-for-byte identical to `SOLUTION.md`)

In 18-component strong-coupling GL/TDGL theory of bulk $^3$He (RWS 2020; cross-checked with Tian $\eta(P)$, Thuneberg $g_D$, $T=0$ BCS), we establish five results:

1. **Bulk stability & no third minima:** Closed-form $18\times 18$ A-phase Hessian eigenvalues ($P\in[0,34]$ bar, $T>0, H\ge 0$) give softest mode $-2(\beta_4+\beta_5)/\beta_{245}>0$ (no spinodal); the Volovik path flattens as $T\to 0$ ($V_{\rm bar}\to 0$). Multi-start BFGS ($360$ bulk; $160$ with $f_{\rm dip}+f_H$) finds only A and B minima (all A degenerate; planar, $\alpha$, unlocked A are saddles).
2. **Non-thin-wall bounces & conditional bounds:** At $V_{\rm bar}=0$, an $r^{-(d-2)}$ tail gives $K=1$ floors $\tilde E_3^{\rm wc}=9.1618$, $\tilde S_4^{\rm wc}=312.63$ (residuals $\le 2.4\times 10^{-13}$), locally index-1 for all $l\ge 0$ ($8640\times 8640$). Non-thin-wall cuts are $6.8\times$ (3D) and $8.4\times$ (4D) at $T\to 0$; 2D bounces cut $8.8$–$21.7\%$ ($\rho/z\to 1/\sqrt{3}$). **Conditional on radial $K=1$ global optimality** and GL extrapolation: $E_c^{\rm 3D}/k_B T\ge 2.497\times 10^5$ ($34$ bar, $0.20\,T_c$; Tian: $1.873\times 10^5$ at $24$ bar, $2.199\times 10^5$ at $34$ bar) and $S_E^{\rm 4D}/\hbar\ge 9.789\times 10^4$ ($T\to 0$; $T^*/T_c\in[0.118,0.133]$). Fields raise $E_c$ ($+21\%$ at $200$ mT); $T=0$ BCS has $\Delta f_{AB}/|f_B|=0.1176<1/6$.
3. **Conservative 3+1D virial no-go ($\gamma=\Gamma=0$):** For undamped, particle-hole-symmetric bulk TDGL ($K_{1,2,3}, g_z, g_D$, higher-order, $f$-wave), $(t_2-t_1)E=\int[2\mathcal{T}+\frac{2}{d}\mathcal{G}]dt$ excludes non-trivial $E\le 0$ bound states. At $\Gamma\ne 0$ ($\gamma=0$), our Rayleigh bound excludes **only small regions** ($L<L_{\min}=2.48$–$42.3\,\mu$m with log; $15.1$–$320\,\mu$m without) and $|\omega|>|\Gamma|/\tau_0$ ($0.36$–$3.36$ MHz); $L\ge L_{\min}$ and $\gamma>0$ stay open. Dirichlet walls add indefinite Pohozaev flux; Tye–Wohns Eq. (A3) averages to $4/(\Theta^2+\Phi^2+\Theta^{-2}+\Phi^{-2})$.
4. **Q-ball two-branch energetics:** $\mathfrak{h}_A=\operatorname{span}\{S_{\hat d},L_{\hat\ell}+N\}$. Uncharged ($Q=0$) activation gives $E_{\rm sad}(Q)>E_c(0)$ (fold $1.1574\,E_c$ TW, $1.16865\,E_0$ NTW, $34$ bar, $0.30\,T_c$). Past $Q_{\max}=243.0$ ($7.29\times 10^4\hbar$), the stable Q-ball branch ($Q\in[160.3,243.0]$) has barrier $E_{\rm sad}-E_Q\to 0$ ($2.39\times 10^{-4}E_c$ TW, $2.71\times 10^{-4}E_0$ NTW at $0.995\,Q_{\max}$); $Q_{\max}(T)$ falls on cooling. Given minute-long $^3$He-B lifetimes (`1708.09224`), pre-existing Q-ball catalysis is **not ruled out**.
5. **Wall collisions (Yang–Tye–Shlaer):** Unmodified TDGL ($V_{\rm sub}=0$, with/without physical $f_{\rm dip}$; fixed-$\hat\ell$ $\hat d$-twist) gives **zero B-width** (`0.0`). Bulk physical terms have degenerate A minima (unlocked $\hat d\perp\hat\ell$ is a 1-mode saddle, $-6g_D/|\alpha|$) and max dipole splitting $g_D\Delta_A^2=3.27\times 10^{-5}\Delta f_{AB}$ ($34$ bar, $0.30\,T_c$; $1.88\times 10^{-5}$ at $0.10\,T_c$; $\xi_D=8.32\,\mu$m). Nucleation ($177.4\,\xi$ at $0.10\,T_c$, $168.0\,\xi$ at $0.30\,T_c$, $v/c_T\gtrsim 0.21$) occurs **only in a modified model** with ad hoc $V_{\rm sub}$ ($\Delta V=(0.2\text{--}1.0)\Delta f_{AB}$, $6.1\times 10^3$–$3.1\times 10^4\times$ dipole scale); physical wall-collision nucleation remains **neither established nor ruled out**.

### Revised `Comparison with known results` / `Earlier submissions this builds on` (2353 / 2400 chars — byte-for-byte identical to `SOLUTION.md`)

- **Prior Physics Commons submission (Issue `#11566`):** Supersedes Issue `#11566` (`open`; no other PC-467 submissions exist in `OpenRSI-Foundation/physics-commons`; `#1394` is PC-284) and aligns Title, Claim, `Which open part`, `Result`, `Comparison with known results`, and `PC-000467/README.md`: withdraws earlier blanket exclusions and unconditional bound wording; replaces non-spin-conserving Q-ball decay with two-branch energetics; and restates Suite 7 honestly—unmodified bosonic TDGL ($V_{\rm sub}=0$, with/without physical $f_{\rm dip}$) gives zero B-width, while nucleation occurs only in a modified model with ad hoc $V_{\rm sub}$ ($6.1\times 10^3$–$3.1\times 10^4\times$ the dipole scale), leaving physical wall-collision nucleation neither established nor ruled out.
- **Homogeneous nucleation (`arXiv:1106.3075`, `2401.07878`):** Extends thin-wall estimates ($E_c/k_B T\sim 10^6$–$10^7$, $S_E/\hbar\sim 10^5$–$10^8$) to 18-component non-thin-wall 3D/4D/2D bounces, quantifying the $6.8\times$/$8.4\times$ low-$T$ drop, harmonic-tail floor ($\tilde E_3^{\rm wc}=9.1618$, $\tilde S_4^{\rm wc}=312.63$, locally certified for all $l\ge 0$), $8.8\%$–$21.7\%$ anisotropic-halo reduction ($\rho/z\to 1/\sqrt{3}$), and conditional floors $E_c^{\rm 3D}/k_B T\ge 2.497\times 10^5$ and $S_E^{\rm 4D}/\hbar\ge 9.789\times 10^4$ ($T^*/T_c\in[0.118,0.133]$). Corrects the inverted $\mathrm{Gi}(P)$ trend in `arXiv:2401.07878` Sec. 3 and clarifies $\tau_0^{\rm wc}=3\hbar^2\beta_B^{\rm wc}$.
- **Resonant tunneling (`arXiv:0709.0261`, `0804.3801`, `1106.3075`, `2401.07878`):** Generalizes Copeland–Padilla–Saffin's 1+1D single-scalar virial theorem to 3+1D 18-component anisotropic $^3$He TDGL at $\gamma=\Gamma=0$, delimiting $L_{\min}$ for $\Gamma\ne 0$ and Dirichlet Pohozaev boundary flux.
- **Q-balls (Hong 1988; `arXiv:1708.09224`):** Separates $Q=0$ thermal saddle elevation from pre-existing Q-ball catalysis ($\Delta E_{\rm bar}\to 0$ on the non-thin-wall Q-ball branch; minute-long spin-conserving lifetimes in `arXiv:1708.09224`).
- **Domain-wall collisions (`arXiv:1110.2045`; Thuneberg `cond-mat/0005074`):** Evaluates YTS App. A in RWS parameters and proves bulk physical terms ($f_{\rm bulk}+f_{\rm dip}+f_H$) lack metastable elevated A minima and lie $10^3$–$10^4\times$ below the ad hoc $V_{\rm sub}$ needed in our modified-TDGL test.
