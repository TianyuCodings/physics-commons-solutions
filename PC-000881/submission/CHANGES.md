# Changes Addressing Revision Round 2 Reviewer Requests on Issue `#11620` (PC-000881)

We thank the reviewer for both catching the stale GitHub issue / `README.md` text left over from Round 0 and identifying the overstated scope of Theorems 1 and 2 for a single bare three-level $V$-emitter. Below we detail our exact resolutions for **both** Revision Round 2 requests, followed by exact drop-in replacement blocks for GitHub Issue `#11620`.

---

## Resolution of Reviewer Request #1

> *"1. Please bring the issue title, 'Which open part', 'Earlier submissions this builds on' and PC-000881/README.md into line with your revised SOLUTION.md: they still describe one two-level emitter in a passive gate, including 92.87% cavity designs that exceed your own Theorem 0 limit of 90.91% for that case, so state for each number whether it needs a three-level V emitter, active switches or two emitters."*

**Exact changes implemented:**
1. **Rewrote `README.md` from scratch**: Replaced the stale Round-0 `README.md` (which still described a single passive two-level emitter and listed `92.87%` cavity designs) with a concise, 100%-consistent architecture-by-architecture overview matching `SOLUTION.md` and `verify.py`.
2. **Provided exact Ready-to-Apply GitHub Issue replacement blocks below**: Rewrote the **Issue Title**, **`### Which open part does this address?`**, **`### Earlier submissions this builds on`**, and **`### Result`** sections (fixing both the stale Round-0 single-two-level-emitter descriptions and the mid-sentence truncations in the live GitHub body).
3. **Standardized architecture attribution and rounding across every file (`SOLUTION.md`, `README.md`, `verify.py`, and `CHANGES.md`)**:
   - Explicitly attached the exact physical architecture to **every** quoted fidelity and efficiency number:
     - **1 passive physical two-level emitter in any passive time-independent linear optical network** (Theorem 0, identical-spectrum orthogonal-port qubits): $\bar{F}_{\mathrm{CZ}} \le \frac{179+16\sqrt{6}}{240} < 90.914\%$ ($\approx 90.913\%$) unpostselected; $F_{\mathrm{surv}}(\bar{\eta}_{\mathrm{code}} \ge 90\%) \le 98.793\% < 99\%$; $\bar{F}_{\mathrm{deliv,avg}}(\bar{\eta}_{\mathrm{code}} \ge 90\%) < 98.914\% < 99\%$ ($\approx 98.913\%$); numerical 1-ideal-NS-unit frontier $73.14\%$ unpostselected ($\bar{\eta}_{\mathrm{code}} = 88.96\%$) and $81.23\%$ at $\bar{\eta}_{\mathrm{code}} = 90\%$.
     - **Specific bare-emitter `diag(1, a, a, b)` circuit ($N=0$)** — explicitly realized by **1 passive symmetric three-level $V$-emitter (Gate A, 0 cavities, 0 rail-mixing BSs)**, **1 bare two-level emitter + 2 active switches (Gate B)**, or **2 passive bare two-level emitters (unmultiplexed dual-arm KLM)**: $\le 77.50\%$ dispersion-matched (Theorem 1), $\le 92.9\%$ real / $\le 98.0\% < 99\%$ complex (Theorem 2); global optima $83.11\%$ (all-pass), $80.55\%$ (arbitrary+delay), $80.17\%$ (Gaussian+delay); constrained $\bar{\eta}_{\mathrm{code}} \ge 90\% \implies F_{\mathrm{surv}} = 83.43\%$.
     - **Detuned $N$-cavity `diag(1, a, a, b)` gates** ($86.37\%$ [$N=1$ res.], $86.90\%$ [$N=1$ det.], $90.22\%$ [$N=2$ det.], $91.41\%$ [$N=2$ Fano], $92.03\%$ [$N=3$ det.], $92.77\%$ [$N=4$ det.], and **$92.88\%$** [`0.928763` freq / `0.928753` RK4; replacing the stale Round-0 `92.87%` rounding at $N=5$ det.]): explicitly labeled everywhere as requiring **Gate A (1 passive symmetric 3-level $V$-emitter + $N$ polarization-degenerate cavities)**, **Gate B (1 TLE + $N$ cavities + 2 active switches)**, or **unmultiplexed KLM (2 passive TLEs + $2N$ cavities)**, and **strictly impossible** for 1 passive two-level emitter above Theorem 0's $90.914\%$ ceiling.
     - **Duda & Kok (`arXiv:2609.26429`)** ($2N$ TLEs + $2N$ cavities in unmultiplexed passive KLM; $2N=2, 4, 10, 16$ at $N=1, 2, 5, 8$): refuted $60\%$ linear-phase ceiling; compensated $N=1$ Gaussian gate ($82.49\%$) explicitly attributed to Gate A (1 passive $V$-emitter + 1 cavity), Gate B (1 TLE + 1 cavity + 2 active switches), or 2-TLE KLM (2 TLEs + 2 cavities).
     - **Tian & Chen (`arXiv:2312.10719`)**: single NS node (1 TLE + $N=1\text{--}4$ resonant cavities), requiring Gate A, Gate B, or 2-TLE KLM for a full CZ gate; collapses from $89.5\%\text{--}99.1\%$ to $73.58\%\text{--}78.75\%$ ($78.72\%$ at $N=4$) under any common delay.
     - **Non-identical-photon escape hatches**: passive frequency-multiplexed **1 bare TLE** ($70.06\%$ unpostselected, $\bar{\eta} = 87.75\%, 79.84\%$ ratio) and passive **1 strongly asymmetric bare 3-level $V$-emitter** ($\gamma_2/\gamma_1 = 2000 \implies 99.03\%$ dispersion-matched at $\sim 88.2\times$ bandwidth mismatch).

---

## Resolution of Reviewer Request #2

> *"2. Please limit Theorems 1 and 2 to the specific circuit they are derived for, with logical matrix diag(1,a,a,b), or prove them for every passive linear network around one bare V emitter; at present the Result, 'Scope boundaries' and 'Comparison with known results' sections read as no-go bounds for a single bare V emitter in general, which the derivation does not show."*

**Exact changes implemented:**
1. **Explicitly restricted Theorems 1 and 2 everywhere** — in `SOLUTION.md` (`# Title`, `## Result`, `## Which open part` including `Scope boundaries`, `## Derivation` Section 4, `## Verification`, and `## Comparison with known results`), `README.md`, `verify.py` (docstrings, section headers, and print assertions), and all GitHub issue replacement blocks below — to the **specific bare-emitter scattering circuit whose projected two-qubit logical operator (up to local single-qubit unitaries and $\mathrm{SWAP}$) has the symmetric diagonal form $M = \operatorname{diag}(1, a, a, b)$**, realized by:
   - **Gate A (bare, $N=0$):** 1 passive symmetric three-level $V$-emitter directly coupled to the two $|1\rangle_L$ rails (zero cavities, zero rail-mixing beam splitters, zero ancilla ports),
   - **Gate B (bare, $N=0$):** 1 bare two-level emitter time-bin multiplexed across a 50:50 HOM interferometer via 2 active switches ($\Delta T \to \infty$),
   - **Unmultiplexed dual-arm KLM (bare, $N=0$):** 2 passive bare chiral two-level emitters (1 per arm).
2. **Explicitly stated why Theorems 1 & 2 are NOT a general no-go theorem for every passive linear optical network around 1 bare three-level $V$-emitter**:
   - Unlike a single two-level emitter (where Lemma 0.1 reduces *every* passive linear network to a single nonlinear mode $e$, making Theorem 0 genuinely network-universal), a three-level $V$-emitter acts nonlinearly on **two** orthogonal modes $(e_1, e_2)$.
   - Consequently, embedding 1 bare $V$-emitter inside an arbitrary passive linear optical network can exit the bare-emitter `diag(1, a, a, b)` circuit class in three ways: (i) passive optical cavities/feedback loops around 1 bare $V$-emitter alter $\mathcal{G}_2(E)$ and **already violate Theorem 1** (our own Section 4/6 achieves $\bar{F}_{\mathrm{disp}} = 82.97\%$ at $N=1$ and $90.60\%$ at $N=4$, and all-pass $\bar{F}_{\mathrm{CZ}} = 92.88\%$ at $N=5$); (ii) multi-port beam splitters/interferometers/ancilla ports mixing $(0_A, 1_A, 0_B, 1_B)$ into $(e_1, e_2)$ yield non-diagonal logical matrices $M \notin \{\operatorname{diag}(1, a, a, b)\}$; and (iii) distinct passive filters on rails $1_A, 1_B$ produce asymmetric diagonal operators $\operatorname{diag}(1, a_1, a_2, b)$. All such general passive networks around 1 bare $V$-emitter are explicitly marked outside the scope of Theorems 1 and 2.
3. **Clarified unconditioned vs. code-space-projected metrics in `SOLUTION.md` and `verify.py`**: Explicitly noted that Theorem 2 certifies the unconditioned full-wavepacket overlap $\bar{F}_{\mathrm{CZ}}$ (while adding `[1.9]` in `verify.py` showing that direct complex $(f, h)$ optimization of the bare emitter in `diag(1, a, a, b)` constrained to $\bar{\eta}_{\mathrm{code}} \ge 90\%$ gives $F_{\mathrm{surv}} = 83.43\%$), and reported both $\bar{F}_{\mathrm{CZ}}$ and $(\bar{\eta}_{\mathrm{code}}, F_{\mathrm{surv}})$ in Section 4.

---

## Verification Status

`python3 -W error verify.py` (run from the submission directory, stdlib + `numpy` + `scipy` only, zero network calls) exits `0` in **~8 s** with zero warnings and reproduces every number across `SOLUTION.md`, `README.md`, and `CHANGES.md`.

---

## Ready-to-Apply GitHub Issue & README Updates

> Note: `README.md` is already updated to replace the stale pinned `PC-000881/README.md`. Below are concise, complete, non-truncating drop-in replacements for GitHub Issue `#11620` (sized cleanly within the 1500 / 2500 / 3500-character issue-form field limits).

### Replacement Block 1 — Issue Title

```text
[PC-881] Solution: Passive 1-two-level-emitter no-go (<=90.914%), diag(1,a,a,b) bare-emitter bounds (<=98.0%), and 1-V-emitter / switched-TLE / 2-TLE cavity gates (up to 92.88%)
```

### Replacement Block 2 — `### Which open part does this address?`

```markdown
PC-000881 asks for an unpostselected single-emitter optical two-photon gate reaching Issue `#4751` full two-qubit Haar fidelity $F_{\mathrm{surv}} \ge 99\%$ and efficiency $\eta \ge 90\%$, or a proof preventing it, highlighting passive scattering (Duda & Kok `2609.26429`; Schrinski et al. `2112.11328`).

This revision resolves emitter/switch accounting and limits on identical-spectrum orthogonal-port qubits:
- **Theorem 0 (1 passive TLE, ANY passive network)**: $\bar{F}_{\mathrm{CZ}} < 90.914\%$; at $\bar{\eta}_{\mathrm{code}} \ge 90\%$, $F_{\mathrm{surv}} \le 98.793\%$, $\bar{F}_{\mathrm{deliv,avg}} < 98.914\%$ ($<99\%$).
- **Theorems 1 & 2 (strictly bare-emitter `diag(1,a,a,b)` circuit)**: realized by **1 passive symmetric $V$-emitter** (Gate A, 0 cav, 0 rail-mixing BSs), **1 bare TLE + 2 active sw** (Gate B), or **2 passive bare TLEs** (KLM): $\bar{F}_{\mathrm{CZ}} \le 77.50\%$ (disp.-matched), $\le 92.9\%$ (real), $\le 98.0\%$ (complex); opt. $83.11\%$. Does **not** bound arbitrary passive linear networks around 1 bare $V$-emitter.
- **Refutations & cavity gates**: refutes Duda & Kok's $60\%$ ceiling ($2N$ TLEs; comp. $N=1$ Gaussian: $82.49\%$) and Tian & Chen's $99.1\%$ claim ($78.72\%$ common delay); lossless detuned $N=1\text{--}5$ `diag(1,a,a,b)` gates reach $86.90\%\text{--}92.88\%$ using **1 passive $V$-emitter + $N$ cav**, **1 TLE + $N$ cav + 2 active sw**, or **2 TLEs + $2N$ cav**. Active/multi-emitter gates and experiments remain open.
```

### Replacement Block 3 — `### Earlier submissions this builds on`

```markdown
None (zero earlier solution submissions for PC-000881 exist on GitHub). This revision builds on upheld Challenge Issue `#4751` and five prior papers with corrected emitter/switch counts:
- **Issue `#4751` (upheld Dec 2026)**: Showed independent vs. full two-qubit Haar averaging straddle $99\%$ ($98.933\%$ vs. $99.04\%$ for a $p=0.012$ $ZZ$ channel) and standardized PC-000881 on the full two-qubit Haar measure on $\mathbb{C}^4$ with separate $(\eta, F_{\mathrm{surv}})$. All our proofs strictly follow `#4751` (Theorem 0 rules out both delivered-pair definitions at $\bar{\eta}_{\mathrm{code}} \ge 90\%$).
- **Nysteen et al. (`1612.04803`)**: Studied **2 passive bare two-level emitters** in unmultiplexed dual-arm KLM (`diag(1,a,a,b)`), finding $\approx 84\%$ worst-case overlap for Gaussians. We upgrade this bare-emitter `diag(1,a,a,b)` circuit to rigorous bounds ($\le 77.50\%$ disp.-matched, $\le 92.9\%$ real, $\le 98.0\%$ complex) and full Haar optima ($80.17\%$ Gauss.+delay, $80.55\%$ arb.+delay, $83.11\%$ all-pass) — applying to **Gate A (1 passive bare symmetric 3-level $V$-emitter)**, **Gate B (1 bare TLE + 2 active switches)**, or **2-TLE KLM** — while Theorem 0 caps any passive 1-TLE network at $< 90.914\%$.
- **Duda & Kok (`2609.26429`, cited in PC-000881)**: Studied **$2N$ TLEs in $2N$ resonant cavities** in unmultiplexed dual-arm KLM ($2N=2,4,10,16$ at $N=1,2,5,8$), claiming a $\sim 60\%$ Gaussian ceiling. We prove this is a non-entangling linear-phase artifact ($\le 60\%$) and raise $N=1$ fidelity to $82.49\%$ (Gauss.+delay), $86.37\%$ (res.+all-pass), and $86.90\%$ (det.+all-pass) in **Gate A (1 passive $V$-emitter + 1 cav)**, **Gate B (1 TLE + 1 cav + 2 active sw)**, or **2-TLE KLM (2 TLEs + 2 cav)**.
- **Tian & Chen (`2312.10719`)**: Studied a single NS node (**1 TLE + $N=1\text{--}4$ cavities**, requiring Gate A, Gate B, or 2-TLE KLM for a full CZ gate), claiming $89.5\%\text{--}99.1\%$. We prove these rely on incompatible shifts $T_1 - T_2 = 0.95\text{--}1.15/g$ and collapse to $73.58\%\text{--}78.75\%$ ($78.72\%$ at $N=4$) under any common delay.
- **Schrinski et al. (`2112.11328`)**: Used **$N_{\mathrm{emit}}=8$ passive symmetric 3-level $V$-emitters** ($\sim 99\%$). Our Gate A uses $N_{\mathrm{emit}}=1$ in `diag(1,a,a,b)` (bare bounds in Theorems 1–2; $N=1\text{--}5$ passive cavities reach $86.90\%\text{--}92.88\%$).
```

### Replacement Block 4 — `### Result`

```markdown
Five results for optical two-photon CZ gates under Issue `#4751` full 2-qubit Haar measure on $\mathbb{C}^4$, distinguishing **(i) 1 passive TLE**, **(ii) Gate A: 1 passive sym. $V$-emitter (+ $N$ pol.-deg. cav, 0 sw)**, **(iii) Gate B: 1 TLE (+ $N$ cav) + 2 active sw**, and **(iv) unmultiplexed passive KLM (2 TLEs, 2 TLEs+$2N$ cav, or $2N$ TLEs+$2N$ cav)**:

1. **Universal Passive 1-TLE No-Go (Theorem 0)**: Every passive, time-independent lossless $M$-port ($M\ge 4$) linear network (cavities, BSs, delays, feedback, circulators, vacuum ports) with **1 physical TLE** factors as $S_{\mathrm{tot}}=U_{\mathrm{out}}(S_e\otimes I_\perp)U_{\mathrm{in}}$ (err $<10^{-12}$; `5.86e-09` RK4). Via our Trace Lemma & Two-Angle Identity (`2.24e-17`), every passive 1-TLE gate on identical-spectrum orthogonal-port qubits obeys (even for ideal $S_e$): $\bar{F}_{\mathrm{CZ}}<\mathbf{90.914\%}$, $F_{\mathrm{surv}}(\bar{\eta}_{\mathrm{code}}\ge 0.90)\le\mathbf{98.793\%}<99\%$, $\bar{F}_{\mathrm{deliv,avg}}<\mathbf{98.914\%}<99\%$ (1-NS frontier: $73.14\%$ unpost., $81.23\%$ at $\bar{\eta}_{\mathrm{code}}=90\%$). No passive gate $>90.914\%$ uses 1 TLE.

2. **1-Emitter `diag(1,a,a,b)` Gates (Prop. 1) & Hatches**: **Gate A** (1 passive $V$-emitter+$N$ cav, 0 sw) is unitarily isomorphic to the single-NS operator (`2.22e-16` RK4, $N=0\text{--}3$). **Gate B** (1 TLE+$N$ cav+2 active sw) has zero HOM cross-talk (`|1_u,1_d|=0`, bare $83.105\%$ at $\Delta T=24/\gamma$; $N=5$ at $\eta_{\mathrm{sw}}=\eta_{\mathrm{del}}=0.99$: $\bar{\eta}_{\mathrm{phys}}=96.07\%, \bar{F}_{\mathrm{unpost}}=89.28\%$). Hatches: freq.-multiplexed 1 bare TLE gives $70.06\%$ ($\bar{\eta}=87.75\%$); asym. 1 bare $V$-emitter ($\gamma_2/\gamma_1=2000$) gives $99.03\%$ ($\sim 88.2\times$ bw mismatch).

3. **Bare-Emitter Bounds Strictly for `diag(1,a,a,b)` (Thms 1–2)**: Scoped **strictly** to bare-emitter circuits with $M=\operatorname{diag}(1,a,a,b)$ — **Gate A (1 passive bare $V$-emitter, 0 cav, 0 BSs)**, **Gate B (1 bare TLE+2 active sw)**, or **2-TLE KLM** (NOT arbitrary passive networks around 1 bare $V$-emitter): $\bar{F}_{\mathrm{CZ}}\le\mathbf{77.50\%}$ (disp.-matched, unique $\operatorname{sech}$ soliton), $\le\mathbf{92.9\%}$ (real), $\le\mathbf{98.0\%}<99\%$ (complex, 5D B&B). Optima: $83.11\%$ all-pass ($\bar{\eta}_{\mathrm{code}}=83.78\%$), $80.55\%$ arb.+delay, $80.17\%$ Gauss.+delay; at $\bar{\eta}_{\mathrm{code}}\ge 90\%$, $F_{\mathrm{surv}}=83.43\%$.

4. **Refutations**: Duda & Kok's $60\%$ ceiling ($2N$ TLEs, $2N$ cav) is a linear artifact ($57.48\%\text{--}59.70\%<F_{\mathrm{lin}}\le 60\%$); comp. $N=1$ Gaussian gives **$82.49\%$** (Gate A, B, or 2-TLE KLM). Tian & Chen's $89.5\%\text{--}99.1\%$ claims use $T_1\ne T_2$, dropping to **$73.58\%\text{--}78.75\%$** ($78.72\%$ at $N=4$).

5. **Detuned $N$-Cavity `diag(1,a,a,b)` Gates up to 92.88%**: Using **Gate A (1 passive $V$-emitter+$N$ cav)**, **Gate B (1 TLE+$N$ cav+2 active sw)**, or **2-TLE KLM (2 TLEs+$2N$ cav)** (impossible for 1 passive TLE $>90.914\%$): lossless $\bar{F}_{\mathrm{CZ}}$ (Freq/RK4 diff $<10^{-5}$) hits **$86.37\%$** ($N=1$ res.), **$86.90\%$** ($N=1$ det.), **$90.22\%$** ($N=2$ det.), **$91.41\%$** ($N=2$ Fano), **$92.03\%$** ($N=3$), **$92.77\%$** ($N=4$; $|a|=1$: $90.60\%$), **$92.88\%$** ($N=5$; $N=\infty$ CROW loses $6\%$). Mode-$h$ proj.: $\bar{\eta}_{\mathrm{code}}=90.97\%\text{--}93.31\%$, $F_{\mathrm{surv}}=99.17\%\text{--}99.43\%$ ($N=2\text{--}4$).
```
