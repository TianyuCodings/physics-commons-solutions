# Revision 1 Changes (Response to Issue #11423)

This revision directly addresses all three reviewer requests on Issue `#11423` and corrects two additional provenance/transcription issues uncovered during our verification audit. All updated calculations are reproduced by `/workspace/submission/PC-002359/verify.py` (tested from `/tmp` with `python3 -W error`, `8.52 s`, exit code `0`).

---

## Response to Reviewer Request 1 (Full $R$-scan, breakdown scale, anchor, and correlation)

- **What changed:**
  1. **Complete 10-point $R$-scan reported:** Replaced the 4-point $R=8a\text{--}12a$ summary with the full 10-point table ($R = 4a, 5a, \dots, 13a$, restoring omitted points $R=5a, 7a, 13a$) extracted from `2301.04331` Fig. 2 (`EDM_all.pdf` p. 1), explicitly reporting the large short-distance discrepancies at $R = 4a\text{--}7a$.
  2. **Corrected $Q^2=0.2\,\mathrm{GeV}^2$ kinematics:** `2301.04331` Fig. 2 plots $F_{3,n}(Q^2 = 0.2\,\mathrm{GeV}^2)$ rather than $Q^2=0$. We derived the exact finite-$Q^2$ coordinate-space kernel $T_{\rm 4D}(m_\pi R; Q/m_\pi)$ (verified against the exact Hockings–van Kolck / Mereghetti `1010.4078` LO HBChPT EDFF to $<10^{-5}$) and tabulated both $Q^2=0$ and exact $Q^2=0.2\,\mathrm{GeV}^2$ predictions ($SU(2)$ and $U(3)$).
  3. **Independent physical validity boundary:** Explained the breakdown at $R = 4a\text{--}7a$ ($0.44\text{--}0.77\,\mathrm{fm}$) on independent hadronic grounds—inside the nucleon charge/core radius $r_N \approx 0.84\,\mathrm{fm} \approx 7.6a$, the non-Goldstone/$\eta$ scale $2/m_\eta \approx 0.72\,\mathrm{fm} \approx 6.5a$, and the Compton scale $m_\pi^{-1} = 0.567\,\mathrm{fm} \approx 5.1a$, the point-source LO pion-cloud approximation cannot apply.
  4. **Narrowed claim & replaced invalid naive $\chi^2=2.50$:** Explicitly noted that the prediction is **anchored at $R=9a$** (absorbing the short-distance core) and that nested cutoffs $R_1 < R_2 < \dots$ are strongly correlated so naive $\chi^2=2.50$ is **not** a goodness-of-fit. Added shell-by-shell increment analysis $\Delta_R = d(R+a)-d(R)$ under the independent volume-noise shell approximation ($\sigma_\Delta^2 = \sigma(R+a)^2 - \sigma(R)^2$), showing consistency for $R \ge 8a$ while acknowledging limited statistical power to reject a flat plateau beyond $R \ge 9a$.

- **Old vs. New numbers (Request 1):**

| Quantity | Previous Submission | Revised Submission |
|---|---|---|
| Reported $R$-scan range & $Q^2$ | $R=8a\text{--}12a$ only; mislabeled $Q^2=0$ | Full $R=4a\text{--}13a$ (all 10 points); $Q^2=0.2\,\mathrm{GeV}^2$ exact kernel + $Q^2=0$ shown |
| Short-distance discrepancies ($R=4a, 6a$) | Omitted from `SOLUTION.md` | Explicitly reported: $+46.7\sigma, +14.6\sigma$ ($Q^2=0$); $+62.4\sigma, +17.0\sigma$ ($SU(2), Q^2=0.2$) |
| Claimed $R$-scan statistic | "Parameter-free match, $\chi^2=2.50$ (4 pts, 0 free params)" | **Withdrawn.** Anchored at $R=9a$; nested-shell $\chi^2_{\rm shell}(R\ge 8a,\,5\text{ shells}) = 5.02\text{--}5.82$ (vs. $7.45$ flat); $\chi^2_{\rm shell}(R\ge 9a,\,4\text{ shells}) = 4.37\text{--}4.50$ (vs. $4.84$ flat) |

---

## Response to Reviewer Request 2 (Origin of `0.0210(30)`, withdrawal of `$3.57\sigma$` claim, and figure provenance)

- **What changed:**
  1. **Complete withdrawal of the `$3.57\sigma$` deficit and its resolution:** Confirmed from `2301.04331`'s LaTeX source and Supplemental Material that $(c_1, c_2, c_3)$ of Eq. (8) are **never printed**. Removed the hard-coded `0.0210(30)` from `verify.py` and withdrew all claims of a "$3.57\sigma$ chiral-log deficit" and its "resolution to $0.48\sigma$."
  2. **Live Eq. (8) reconstruction & unitary fits:** Added live uncorrelated fits in `verify.py` to all 10 extracted PQ points and the 3 unitary points (with $c_3=0$), explicitly reproducing both where `0.0210(30)` came from (stat-only 10-point PQ fit with Table I $m_{\pi,s}$) and the reviewer's unitary check ($\approx 0.025 \pm 0.005$), and demonstrating that once Liang et al.'s $16.4\%\text{--}21\%$ systematic uncertainty and FLAG's $\bar g_0$ uncertainty are included, no statistically significant anomaly exists ($1.23\text{--}1.97\sigma$).
  3. **Explicit figure-vs-table provenance table:** Added Section `Derivation §1` in `SOLUTION.md` and explicit provenance headers in `verify.py` classifying every single input across all 7 datasets as verbatim table/text vs. extracted from vector-PDF figures.

- **Old vs. New numbers (Request 2):**

| Quantity | Previous Submission | Revised Submission |
|---|---|---|
| Liang et al. `0.0210(30)` slope | Hard-coded in `verify.py`; presented as published | Computed live from Fig. 3 (10 PQ pts, Tab. I $m_{\pi,s}$): $+0.02101(302)_{\rm stat}$; band $m_{\pi,s}$: $+0.01974(287)_{\rm stat}$ |
| 3-point unitary Eq. (8) ($c_3=0$) | Not computed | $+0.02449(542)_{\rm stat}$ (Tab. I $m_{\pi,s}$, fig. $m_{\pi,v}$; $1.23\sigma$ vs. FLAG); $+0.01946(549)_{\rm stat}$ ($m_{\pi,s}=m_{\pi,v}$; $1.97\sigma$ vs. FLAG); $+0.03814(1047)_{\rm stat}$ (varying $m_N$) |
| Tension with ChPT $\bar g_0$ | "$3.57\sigma$ deficit resolved to $0.48\sigma$" (stat-only vs. prelim stat-only $\chi$QCD) | **Withdrawn.** $1.77\sigma$ (+21% tot sys) / $1.95\sigma$ (+16.4% non-CDER sys) vs. FLAG on 10-pt PQ; $1.23\text{--}1.97\sigma$ on 3 unitary pts |
| 10-pt PQ CDER slope suppression $\alpha_{\rm eff}$ | $0.7027$ (crude 1D unitary-only polyfit) | $0.7840$ ($SU(2)$) / $0.8238$ ($U(3)$) on actual 10-pt PQ design matrix; illustrative restored $c_1=+0.02806(302)_{\rm stat}$ ($0.94\sigma$ vs. FLAG) |

---

## Response to Reviewer Request 3 (Consistent $N\pi$ shifts on BOTH FF and BG-$\mathcal{E}$ & conditional verdict)

- **What changed:**
  1. **Published excited-state fit-removal audit:** Explicitly quantified what each published analysis removes vs. leaves behind: single-$t_{\rm sep}$ constant plateau fits (Dragos, ETMC) remove $0\%$ ($r_{\rm const}=1$); Liang's 2-state fit on $t_{\rm sep}=\{6,7,8\}a$ removes $f=65.6\%$ at free $\Delta E_{\rm eff}=1.187\,\mathrm{GeV}$ (exact 1D variable projection) or overshoots for fixed $\Delta E < 0.9\,\mathrm{GeV}$ (so $r_{\rm 2st}\in[0,1]$ is unpinned without unpublished $\Delta E$); Blum/He's 3-quark $8\times 8$ GEVP + constant fit over $t_f=(8,9,10)a$ cannot remove $P$-wave $N\pi$ scattering states, and shifting $t_f=(8,9,10)a\to(9,10,11)a$ changes the LO $P$-wave bias ($+0.00281$ in $U(3)$ / $+0.00381$ in $SU(2)$ on `24I-005`) by only $-0.00040$ ($U(3)$) / $-0.00054$ ($SU(2)$), indistinguishable from `2607.10606`'s $0.0004$ fit-range systematic.
  2. **Consistent $N\pi$ shifts applied to BOTH FF and BG-$\mathcal{E}$ across all scenarios (`S0`–`S4`, `S1-SU2`) for BOTH $d_n$ and $d_p$:** Previously, `Npi` shifts were omitted from the headline numbers and applied only asymmetrically to FF in a `24I` check. Now every headline number and tension is evaluated consistently across `S0` ($r=0$), `S1` ($r=1$ everywhere), `S2` (method-matched $r_c=1, r_{2\rm s}=0.5, r_B=1$), `S3` ($r=0.5$ everywhere), `S1-SU2` ($100\%$ $SU(2)$-scaled), and `S4` (asymmetric FF-only bound $r_{\rm FF}=1, r_{\rm BG}=0$).
  3. **Explicitly conditional compatibility verdict:** Applying consistent $P$-wave $N\pi$ shifts makes **both** FF and BG-$\mathcal{E}$ more negative and **increases** rather than decreases both the same-ensemble `24I` tension ($\chi^2/3: 69.5 \to 77.8\text{--}100.3$) and the physical-point BG-$\mathcal{E}$ vs. FF tension ($1.73/1.99\sigma \to 1.94/2.21\sigma$ in `S1`, $2.03/2.32\sigma$ in `S2`). Physical-point compatibility is therefore framed explicitly as **borderline ($1.7\text{--}2.3\sigma$ across `S0`–`S3`) and conditional** on enforcing the QCD $\bar g_0$ prior on `2607.10606`, the residual $P$-wave $N\pi$ fraction $r$, and the assumption that the $6.8\text{--}7.9\sigma$ `24I` excess does not leave an unmodeled physical-point offset.

- **Additional audit fixes:**
  - Corrected Dragos (`1902.03254`) $t_s^{\rm min}/a$ from `{6,7,4,4,4,4}` to exact Tables IV–V values `{6,7,4,3,4,10}` (`A1=3a`, `A3=10a`) and extracted fixed-sink $t_{\rm sep}/a=\{14,14,14,10,10,19\}$ from Fig. 20 (`*_tcurr.pdf`).
  - Removed 4 unopened citations (`2004.10449`, `1512.00566`, `0803.0797`, `2405.08856`) from `## Sources` and corrected exact titles/authors of `2607.01443` and `2604.28035` from their opened arXiv sources.

- **Old vs. New headline numbers (Request 3 + Dragos $t_s^{\rm min}$ fix):**

| Quantity | Previous Submission | Revised `S0` ($r=0$) | Revised `S1` (100% $N\pi$, $U(3)$) | Revised `S2` (method-matched) |
|---|---:|---:|---:|---:|
| Dragos corr. $d_n$ [$e\cdot\mathrm{fm}$] | $-0.00247(57)$ | $-0.00207(51)$ | $-0.00210(52)$ | $-0.00210(52)$ |
| Liang corr. $d_n$ [$e\cdot\mathrm{fm}$] | $-0.00209(50)$ | $-0.00209(50)$ | $-0.00253(60)$ | $-0.00231(55)$ |
| ETMC corr. $d_n$ [$e\cdot\mathrm{fm}$] | $-0.00090(264)$ | $-0.00067(261)$ | $-0.00171(240)$ | $-0.00171(240)$ |
| Blum/He corr. $d_n$ [$e\cdot\mathrm{fm}$] | $-0.00365(85)$ | $-0.00365(85)$ | $-0.00425(94)$ | $-0.00425(94)$ |
| FF avg $d_n$ [$e\cdot\mathrm{fm}$] | $-0.00223(37)$ | $-0.00206(35)$ | $-0.00227(39)$ | $-0.00219(37)$ |
| All-5 GLS($\rho=0.5$) $d_n$ [$e\cdot\mathrm{fm}$] | $-0.00229(37)$ | $-0.00211(35)$ | $-0.00235(39)$ | $-0.00225(37)$ |
| Phys. BG vs. FF tension ($\rho=0 / 0.5$) | $1.53\sigma / 1.79\sigma$ | $1.73\sigma / 1.99\sigma$ | $1.94\sigma / 2.21\sigma$ | $2.03\sigma / 2.32\sigma$ |
| `24I` same-ens $\chi^2/3$ | $69.5$ ($39.5$ asym) | $69.5$ | **$77.8$** | **$100.3$** |
| FF avg $d_p$ [$e\cdot\mathrm{fm}$] | $+0.00263(48)$ | $+0.00229(45)$ | $+0.00238(47)$ | $+0.00236(47)$ |
| Isospin ratio $d_p/|d_n|$ | $1.15 \pm 0.28$ | $1.09 \pm 0.28$ | $1.01 \pm 0.26$ | $1.05 \pm 0.27$ |
| $|\bar\theta|$ bound (central / $2\sigma$) | $<7.87\times 10^{-11} / 1.17\times 10^{-10}$ | $<8.53\times 10^{-11} / 1.28\times 10^{-10}$ | $<7.64\times 10^{-11} / 1.14\times 10^{-10}$ | $<8.00\times 10^{-11} / 1.19\times 10^{-10}$ |
