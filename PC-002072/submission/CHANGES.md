# Summary of Changes for PC-002072 (Revision Round 2 — Addressing Issue #11693 Follow-Up Review)

This document details how both follow-up reviewer requests on GitHub Issue #11693 (`<!-- pc-intake:revision-2 -->`) have been addressed across `SOLUTION.md`, `README.md`, `verify.py`, and the ready-to-paste GitHub Issue #11693 metadata fields below, while preserving all Revision Round 1 corrections.

---

## Round 2 Reviewer Request 1 — Synchronizing `PC-002072/README.md` and GitHub Issue #11693 Public Fields

> **Reviewer point 1:** The withdrawal of the single-lifetime 'refuted' claim and the other earlier corrections have not reached all of the public text, so please update the issue field 'Earlier submissions this builds on' (which still says the criterion is refuted by Kondo 2015 and Ideta 2025) and replace or remove PC-002072/README.md in the linked folder, which still shows the old write-up including the unrestricted Corollary (ii) and the claim to resolve all four parts.

**Changes made:**
1. **Replaced stale `PC-002072/README.md` (`/workspace/submission/PC-002072/README.md`):**
   - Built a fresh `README.md` synchronized 100% verbatim with the Revision Round 2 `SOLUTION.md` (eliminating every stale Round 0 passage that had remained in the linked folder's `README.md`: the withdrawn 1L `'refuted'` claims, the unrestricted Corollary (ii) of Theorem 3, the claim to `"directly resolve all four parts"`, the narrowed `49–56%` / `>= 1.8` Regime II summary, the unverified `-0.38%` `g_bare` number, the `"True near-nodal gap closure"` table label, and the `"strictly intrinsic particle-hole symmetry breaking"` claim).
2. **Provided ready-to-paste updated GitHub Issue #11693 fields (Section below):**
   - Audited the live Issue #11693 body and identified every stale/truncated field (`### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, `### Sources used`).
   - Authored complete, self-contained drop-in replacement text for each field, sized strictly under the observed GitHub Issue field character limits (`1,489 < 1,500` chars for `Which open part`, `2,455 < 2,500` chars for `Earlier submissions this builds on`, `3,475 < 3,500` chars for `Result`, and `2,074 < 3,500` chars for `Sources used`) so nothing is truncated mid-sentence upon posting, and verified by automated grep to contain **zero** stale strings.
3. **Updated Ideta et al. (2025) Supplementary Figure numbering:**
   - Verified directly against the published *Nature Communications* **16**, 9470 (2025) Supplementary Information PDF (`41467_2025_64492_MOESM1_ESM.pdf`) that the UD75 temperature-dependent EDCs and QP widths are **Fig. S5a–c** in the published SI (numbered **Fig. S4a–c** in preprint `arXiv:2502.16013`); all references now cite both (`Nat. Commun. Fig. S5b–c / arXiv:2502.16013 Fig. S4b–c`).

---

## Round 2 Reviewer Request 2 — Withdrawing "Strictly Intrinsic PHSB" for 200 K Bi-2223 & Quantifying Off-$k_F$ and Background Confounders

> **Reviewer point 2:** Please withdraw or narrow the statement that the 200 K unoccupied-peak suppression in Bi-2223 is strictly intrinsic particle-hole symmetry breaking, because Theorem 3 only rules out Fermi-function division plus energy resolution acting on an even spectrum at k_F, and even a particle-hole symmetric BCS gap sampled slightly inside k_F gives a clearly suppressed unoccupied peak; either exclude other causes (such as a momentum offset from k_F or an energy-dependent background) or present this as the original experiment's interpretation.

**Changes made:**
1. **Withdrew "strictly intrinsic particle-hole symmetry breaking" across ALL sections (`SOLUTION.md`, `README.md`, and Issue #11693 fields):**
   - Removed every claim that Theorem 3 establishes or proves intrinsic particle-hole symmetry breaking (PHSB) for the $200$ K Bi-2223 UD75 IP spectrum at $\phi = 9.6^\circ$ (Nat. Commun. Fig. S5b / arXiv Fig. S4b).
   - Stated explicitly in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` that **Theorem 3 rules out only Fermi-function division plus Gaussian energy resolution acting on an *even* spectrum strictly at $k = k_F$ (with constant/zero background)**.
   - Presented intrinsic PHSB at $200$ K in Bi-2223 UD75 IP strictly as **the original experiment's (Ideta et al. 2025) interpretation**, noting that Ideta et al. do not independently exclude sub-resolution $k_F$ mis-centering or energy-dependent backgrounds (no above-$T^*$ normal-state $k_F$ reference since the IP QP peak disappears by $300$ K in Fig. S7; no $k_F$ error budget or background subtraction; and the adjacent OP band lies only $\sim 0.03\text{--}0.05\,\pi/a$ away in Fig. S5a), and noting that independently distinguishing intrinsic PHSB requires momentum-resolved dispersion tracking of the back-bending momentum $k_G$ versus normal-state $k_F$ ($k_G \neq k_F$) plus explicit far-from-$k_F$ background subtraction (citing Hashimoto et al., Nat. Phys. **6**, 414 (2010), `arXiv:0911.0197`, directly read and added to `## Sources`, and Sobota et al., RMP **93**, 025006 (2021), Sec. IV.D.1).
2. **Proved Theorem 3 Corollary (v) (Exact Parity-Preservation Lemma) and quantified all confounders in `verify.py` Sec. 3h:**
   - **Exact parity preservation (`verify.py` Sec. 3h-i, max rel err `3.57e-16`):** The linear operator $\mathcal{R}_T[h](\omega) = [(f_T h)*R_{\sigma_R}](\omega)/(f_T * R_{\sigma_R})(\omega)$ maps odd functions to functions odd about $\omega_s$, so for any decomposition $A_{\mathrm{eff}} = A_e + A_o$, $\frac{1}{2}[g_{\mathrm{conv}}(\omega_s + \delta) - g_{\mathrm{conv}}(\omega_s - \delta)] \equiv \mathcal{R}_T[A_o](\omega_s + \delta)$.
   - **Confounder (a) — Small momentum offset slightly inside $k_F$ ($\varepsilon_k < 0$) in a strictly particle-hole symmetric BCS/MRDP gap (`verify.py` Sec. 3h-ii, $T = 200$ K, $\Delta = 24.7$ meV, $\Delta E = 6.0$ meV, $\hbar v_F = 1.5\text{--}2.0\text{ eV\cdot\AA}$):**
     - Bare coherence ratio: $u_k^2/v_k^2 = (E_k - |\varepsilon_k|)/(E_k + |\varepsilon_k|) = 1 - 2|\varepsilon_k|/\Delta + O(\varepsilon_k^2/\Delta^2)$.
     - Sub-resolution offset $\varepsilon_k = -5$ meV ($|\delta k| = 0.0025\text{--}0.0033\,\text{\AA}^{-1}$, below typical synchrotron ARPES resolution $0.0055\text{--}0.0096\,\text{\AA}^{-1}$): $h_+/h_- = 0.714\text{--}0.814$ ($-18.6\%$ to $-28.6\%$) in 1L BCS ($\Gamma = 15\text{--}30$ meV) and $0.851\text{--}0.869$ ($-13.1\%$ to $-14.9\%$) in MRDP ($\Gamma_{\mathrm{tot}} = 39.76$ meV, $\Gamma = 15\text{--}30$ meV).
     - Resolution-scale offset $\varepsilon_k = -10$ meV ($|\delta k| = 0.0050\text{--}0.0067\,\text{\AA}^{-1}$): 1L BCS gives $h_+/h_- = 0.513\text{--}0.602$ ($-39.8\%$ to $-48.7\%$ at $\Gamma = 15\text{--}25$ meV; unoccupied dip prominence drops to $1.8\%$ at $\Gamma = 25$ meV) and **completely eliminates the unoccupied local peak** at $\Gamma = 30$ meV ($g_{\mathrm{conv}}(+|\omega_-|)/g_{\mathrm{conv}}(\omega_-) = 0.638$, $-36.2\%$); MRDP gives $h_+/h_- = 0.726\text{--}0.757$ ($-24.3\%$ to $-27.4\%$, dip prominence $1.2\%$ at $\Gamma = 30$ meV) and **completely eliminates the unoccupied peak** for $|\varepsilon_k| \ge 13.64$ meV ($|\delta k| = 0.0068\text{--}0.0091\,\text{\AA}^{-1}$). Exact vanishing offsets: $|\varepsilon_k^{\mathrm{vanish}}| = 5.76$ meV (1L $\Gamma = 30$), $15.90$ meV (1L $\Gamma = 25$), and $13.64$ meV (MRDP $\Gamma = 30, \Gamma_s = 9.76$ meV). Bare FD division's $+0.67\%$ tail factor is completely swamped ($g_{\mathrm{bare}}(+25)/g_{\mathrm{bare}}(-25) = 0.5185$ vs. $g_{\mathrm{conv}} = 0.5151$ at $\varepsilon_k = -10$ meV in 1L $\Gamma = 15$ meV; $0.7461$ vs. $0.7411$ in MRDP $\Gamma = 25$ meV).
   - **Confounder (b) — Energy-dependent backgrounds at exact $k = k_F$ ($\varepsilon_k = 0$) (`verify.py` Sec. 3h-iii):**
     - Constant background inside $f_T$ preserves exact mirror symmetry ($h_+/h_- \equiv 1.000000$).
     - Linear occupied-side background $B(\omega) = B_0\max(0, 1 - \alpha\omega)$ ($B_0/h_0 = 0.3\text{--}0.5, \alpha = 0.005\text{--}0.015\text{ meV}^{-1}$) suppresses $h_+/h_-$ to $0.784\text{--}0.946$ ($-5.4\%$ to $-21.6\%$) in 1L ($\Gamma = 15$ meV) and $0.743\text{--}0.939$ ($-6.1\%$ to $-25.7\%$) in MRDP ($\Gamma = 15\text{--}25$ meV; unoccupied dip prominence drops to $4.6\%$ at $\Gamma = 25$ meV).
     - Shirley inelastic background added to $I_{\mathrm{raw}}$ before FD division ($B_{\mathrm{Sh}}(-80\text{ meV})/I_{\mathrm{peak}} = 0.15\text{--}0.50$) suppresses $h_+/h_-$ by $-3.1\%$ to $-11.2\%$ across 1L and MRDP.
   - **Confounder (c) — Finite momentum resolution $\sigma_k = 0.008\,\text{\AA}^{-1}$ at nominal $k_F$ & combined confounders (`verify.py` Sec. 3h-iv):**
     - Linear dispersion + constant matrix element preserves $h_+/h_- \equiv 1.0000$; hole-like band curvature ($c_2 = -5000\text{ to }-10000\text{ meV\cdot\AA}^2$) yields $-0.2\%$ to $-0.5\%$, whereas a $k$-dependent matrix-element slope ($10\text{--}25\%$ per $0.01\,\text{\AA}^{-1}$) yields $-4.7\%$ to $-11.4\%$.
     - Combining $\varepsilon_k = -5$ meV with a modest linear background ($B_0/h_0 = 0.3, \alpha = 0.010\text{ meV}^{-1}$) suppresses $h_+/h_-$ by $-20.8\%$ to $-31.3\%$ and collapses the unoccupied dip prominence to $0.4\%$ in MRDP ($\Gamma = 30, \Gamma_s = 9.76$ meV).
   - **Convergence cross-check (`verify.py` Sec. 7c):** 100-point Gauss-Hermite convolution matches `scipy.integrate.quad` on off-$k_F$ MRDP to `5.99e-16` max relative error; full `verify.py` runs via `cd /tmp && python3 -W error /workspace/submission/PC-002072/verify.py` in `28.31 s` with exit code `0` and zero warnings.

---

## Before / After Summary (Rounds 1 & 2 Combined)

| Item | Stale Public Text (Issue #11693 / Old `README.md` / Round 1) | Revised Text (Round 2 `SOLUTION.md`, `README.md`, Issue Fields) |
|---|---|---|
| Single-lifetime (1L) model in Bi-2212 / Bi-2223 | Issue field & old `README.md` still said 1L is "refuted" by Kondo 2015 & Ideta 2025 | Presented everywhere as model-dependent cross-consistency illustrations + synthetic free-1L fits ($1.82\text{--}5.88\%$ rel. $L^2$ error via $1.8\times\text{--}2.8\times$ gap inflation); zero "refuted" claims |
| Theorem 3 Corollary (ii) | Old `README.md` still claimed *every* bimodal bare $A$ gives two equal peaks in $g_{\mathrm{conv}}$ | Restricted strictly everywhere to cases where convolved $g_{\mathrm{conv}}$ is itself two-peaked ($\Delta > \Delta_c^{\mathrm{FD\text{-}conv}}$), with explicit counterexample ($\Delta=5, \Gamma=5, \Delta E=20, 80$ K) |
| Scope of four open sub-problems | Old `README.md` claimed "We directly resolve all four parts" | Parts 1–3 proved under stated spectral models; Part 4 explicitly marked partially addressed with open items enumerated |
| Regime II Kondo (2013) bounds | Old `README.md` quoted narrowed `49–56%` / `>= 1.8` and "true gap closure" | Full 5-case ranges everywhere: `48.8–64.9%` ($\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge 1.55\text{--}2.07$) at $\epsilon = 3\%$, `64.0–85.1%` ($\ge 1.18\text{--}1.57$) at $\epsilon = 5\%$; visual $3\%$ origin documented; explicitly does **not** decide $\Delta = 0$ vs. reduced finite gap |
| 200 K Bi-2223 unoccupied-peak suppression | Round 1 claimed suppression is "strictly intrinsic particle-hole symmetry breaking" | Withdrawn everywhere; Theorem 3 scoped strictly to FD division + Gaussian resolution on an even $k = k_F$ spectrum; Theorem 3 Cor. (v) + `verify.py` Sec. 3h quantify off-$k_F$ ($\varepsilon_k = -5\text{ to }-15$ meV: $-13\%$ to $-63\%$, complete peak loss for $\lvert\varepsilon_k\rvert \ge 5.76\text{--}15.90$ meV) & sloping/Shirley backgrounds ($-3\%$ to $-26\%$); intrinsic PHSB presented strictly as Ideta et al. (2025)'s interpretation |
| `g_bare` 200 K tail asymmetry & SI figure refs | Old `README.md` quoted unverified `-0.38%`; Round 1 cited arXiv `Fig. S4b/c` only | Verified exact `+0.67%` opposite-sign amplification at $\Omega_p = 24.7$ meV (`+1.10%` asymptotic); cites both `Nat. Commun. Fig. S5b–c / arXiv:2502.16013 Fig. S4b–c` |

---

## Updated GitHub Issue #11693 Metadata & Fields (Ready-to-Paste Drop-In Replacements)

Each block below is synchronized 100% with the Revision Round 2 `SOLUTION.md` and `README.md`, contains zero stale strings, and is sized strictly under the observed GitHub Issue #11693 field character limits so no field truncates.

### Drop-in replacement for `### Which open part does this address?`

```markdown
PC-002072 (Fradkin et al., RMP 87, 457 (2015) Sec. VI.1; Proust & Taillefer, ARCMP 10, 409 (2019) Future Issues #3; Sobota et al., RMP 93, 025006 (2021) Sec. IV.D.1; Ideta et al., Nat. Commun. 16, 9470 (2025) Fig. 4) asks whether normal-state ($T_c < T < T^*$) near-nodal Fermi arcs in Bi-cuprates arise from true gap closure or a scattering-filled finite gap, and how line shape and resolution separate them.

1. **Peak-merging & dip-visibility beyond unconvolved 1L ($\Delta_c^{\mathrm{1L}}=\Gamma/\sqrt{3}$):** Proved for NF, consistent MRDP, finite $(\sigma_R,\Gamma_k)$, and forward-scattering dip protection (Theorems 1–2).
2. **Non-perturbative FD-division bias & confounder transmission:** Proved in Theorem 3 (Cor. (ii) restricted strictly to two-peaked convolved $g_{\mathrm{conv}}$; Cor. (v) quantifying off-$k_F$ and sloping/Shirley background confounders).
3. **Global dip immunity of TDoS/$D_{\mathrm{MDC}}$ & $L^2$/Cramér–Rao arc identifiability:** Proved in Theorems 4–5.
4. **Empirical Bi-2212/Bi-2201/Bi-2223 discrimination (partially addressed):** Model-dependent Regime I cross-consistency illustrations + synthetic free-1L fits (raw EDCs unpublished); full 5-case Regime II $D_{\mathrm{MDC}}$ bounds ($48.8\text{--}64.9\%\,\Delta_d$ at $3\%$, $64.0\text{--}85.1\%$ at $5\%$) that do **not** decide $\Delta=0$ vs. a reduced finite gap; and confounder bounds keeping intrinsic PHSB at $200$ K in Bi-2223 IP as Ideta et al.'s interpretation pending $k_G \neq k_F$ checks.
```

### Drop-in replacement for `### Earlier submissions this builds on`

```markdown
None outside Issue #11693 itself (no other independent Physics Commons submissions exist for PC-2072 / PC-002072). Revision Round 2 updates Issue #11693 and synchronizes `PC-002072/README.md` with `SOLUTION.md` and `verify.py`.

**Relation to prior literature:**
- **Norman et al. (PRB 2007) & Chubukov et al. (PRB 2007):** Derived only unconvolved 1L $\Delta_c^{\mathrm{1L}} = \Gamma/\sqrt{3}$. Theorems 1–2 generalize this to two-lifetime NF, consistent MRDP, finite $\sigma_R > 0$, dip-visibility thresholds $\Delta_{\mathrm{vis}}(\epsilon_{\mathrm{dip}}, b)$, and exact momentum-resolution equivalence $\Gamma_s^{\mathrm{eff}} = \Gamma_s + \Gamma_k$. In model-dependent illustrations using fixed MRDP/TDoS widths (Bi-2212 OP92, Bi-2223 UD75/UD80 IP), $\Delta_c^{\mathrm{1L}}$ overpredicts arc formation when $\Gamma_s \gg \Gamma$, while raw-EDC model selection against an unconstrained 1L fit awaits published raw spectra (synthetic free-1L fits with background match MRDP targets to $1.82\text{--}5.88\%$ rel. $L^2$ error by inflating $\Delta_{\mathrm{1L}}$ by $1.8\times\text{--}2.8\times$).
- **Herman & Hlubina (PRB 2016, 2017) & Herman et al. (PRB 2026, `arXiv:2602.02097`):** Introduced MRDP and fit Kondo (2015) Bi-2212 OP92 ($\sigma_R = 0$); we derive $\Delta_c^{\mathrm{MRDP}}(\Gamma,\Gamma_s,\sigma_R)$, its closed-form large-$\Gamma_s$ law, and exact Lorentzian momentum-convolution equivalence.
- **Reber et al. (2012, 2013, `1508.06252`) & Kondo et al. (PRL 2013, Nat. Commun. 2015):** Theorems 4–5 prove exact $T$/$\Gamma_s$-invariance and global dip immunity of $D_{\mathrm{MDC}}/\text{TDoS}$ plus Laguerre/Hermite $L^2$ limits; inverting Kondo (2013) across all 5 cases gives $\Delta \le 48.8\text{--}64.9\%\,\Delta_d$ ($\epsilon=3\%$) and $64.0\text{--}85.1\%$ ($\epsilon=5\%$), leaving $\Delta=0$ vs. a reduced finite gap undecided.
- **Hashimoto et al. (Nat. Phys. 2010) & Ideta et al. (Nat. Commun. 2025):** Theorem 3 rules out only FD division + Gaussian resolution on an even $k = k_F$ spectrum ($0.00\%$ in $g_{\mathrm{conv}}$, $+0.67\%$ opposite-sign amplification in $g_{\mathrm{bare}}$ at $200$ K); Cor. (v) shows sub-resolution $\varepsilon_k < 0$ offsets or sloping/Shirley backgrounds can suppress or erase the unoccupied peak even for a symmetric BCS/MRDP gap, so intrinsic PHSB at $200$ K in Bi-2223 IP is presented strictly as Ideta et al.'s interpretation pending $k_G \neq k_F$ dispersion checks (cf. Hashimoto 2010).
```

### Drop-in replacement for `### Result`

```markdown
We prove five theorems on ARPES gap-versus-scattering identifiability across 1L, Norman (NF), and Dynes/MRDP models under Gaussian energy resolution $\sigma_R$ and momentum resolution $\Gamma_k = v_F \delta k$, organizing Bi-2212, Bi-2201, and Bi-2223 ($T_c < T < T^*$) into three regimes (`verify.py`: exit 0, 28.31 s):

1. **Theorem 1 (Unconvolved criteria & momentum equivalence):** At $k=k_F$, $\Delta_c^{\mathrm{NF}}=\Gamma_0^{3/2}/\sqrt{2\Gamma_0+\Gamma_1}$. For MRDP, $A_{\mathrm{MRDP}}''(k_F,0)\propto 3\Delta^2(\omega_*+\Gamma_s)(2\omega_*+\Gamma_s)-2\Gamma^2\omega_*^2$ gives a unique $\Delta_c^{\mathrm{MRDP}}(\Gamma,\Gamma_s)$ strictly decreasing in $\Gamma_s$ ($0.5774\,\Gamma\to 0.3409\,\Gamma\to\sqrt{2/3}\,\Gamma^2/\Gamma_s$). Convolving $A_{\mathrm{1L}}$ with Lorentzian $L_{\Gamma_k}$ equals $A_{\mathrm{MRDP}}(\Gamma_s=\Gamma_k)$ ($\Gamma_s^{\mathrm{eff}}=\Gamma_s+\Gamma_k$).
2. **Theorem 2 (Finite $\sigma_R>0$ & visibility):** Exact Faddeeva criteria govern 1L Voigt ($\Delta_c^{\mathrm{1L}}(0,\sigma_R)=\sigma_R$) and NF; for MRDP, $\Delta_c^{\mathrm{MRDP}}\sim\sqrt{2/I_2(\Gamma,\sigma_R)}/\Gamma_s$ via $\operatorname{erfcx}$, distinct from dip visibility $\Delta_{\mathrm{vis}}(\epsilon_{\mathrm{dip}},b)$.
3. **Theorem 3 (FD-division shift-symmetry & confounders):** For even $A_{\mathrm{eff}}(u)=A_{\mathrm{eff}}(-u)$ at $k=k_F$, $g_{\mathrm{conv}}(\omega_s+\delta)\equiv g_{\mathrm{conv}}(\omega_s-\delta)$ ($\omega_s=\sigma_R^2/(2k_BT)$): (i) unimodal metals peak at $+\omega_s$; (ii) restricted strictly to two-peaked convolved $g_{\mathrm{conv}}$ ($\Delta>\Delta_c^{\mathrm{FD\text{-}conv}}$, counterexample $\Delta=\Gamma=5,\Delta E=20$ meV, $80$ K), $h_+\equiv h_-$ and $\frac{1}{2}(\omega_++\omega_-)\equiv\omega_s$; (iii) $\Delta_c^{\mathrm{FD\text{-}conv}}<\Delta_c^{\mathrm{sym}}$; (iv) bare FD amplifies (never suppresses) the unoccupied peak of an even $k_F$ spectrum ($+0.67\%$ at $200$ K, $\Omega_p=24.7$ meV); (v) odd parts obey $\mathcal{R}_T[A_o](\omega_s-\delta)\equiv-\mathcal{R}_T[A_o](\omega_s+\delta)$, so off-$k_F$ sampling ($\varepsilon_k=-5\text{ to }-15$ meV, $|\delta k|=0.0025\text{--}0.0100\,\text{\AA}^{-1}$) in a symmetric BCS/MRDP gap suppresses $h_+/h_-$ by $-13\%$ to $-63\%$ (erasing the peak for $|\varepsilon_k|\ge 5.76\text{--}15.90$ meV at $\Gamma=25\text{--}30$ meV), and sloping/Shirley backgrounds suppress $h_+/h_-$ by $-3\%$ to $-26\%$ at exact $k_F$.
4. **Theorem 4 (TDoS/$D_{\mathrm{MDC}}$ dip immunity):** $D_{\mathrm{MDC}}^{\sigma_R,T}(E_F)\equiv(\rho_{\mathrm{Dynes}}*R_{\sigma_R})(0)$ is $T$- and $\Gamma_s$-independent with $[\rho_{\mathrm{Dynes}}*R_{\sigma_R}]''(0)>0$ globally ($\forall\Delta>0,\Gamma\ge 0,\sigma_R>0$).
5. **Theorem 5 ($L^2$/Cramér–Rao identifiability):** Minimal gapless residuals scale as $\frac{1}{4}(\Delta/\Gamma)^2$ (Laguerre) and $\frac{1}{4\sqrt{6}}(\Delta/\sigma_R)^4$ (free-$\sigma$ Hermite).

**Regimes:** **I** ($T_c<T<T_{\mathrm{pair}}$): filled $d$-wave gap, model-dependent MRDP illustrations on Bi-2212/Bi-2223 (free-1L fits: $1.82\text{--}5.88\%$ $L^2$ error). **II** ($T_{\mathrm{pair}}<T<T^*$): Kondo (2013) 5-case $D_{\mathrm{MDC}}$ bounds give $\Delta\le 48.8\text{--}64.9\%\,\Delta_d$ ($\epsilon=3\%$) and $64.0\text{--}85.1\%$ ($5\%$), **not** deciding $\Delta=0$ vs. a finite gap; in Bi-2223 UD75 IP ($200$ K), intrinsic PHSB is Ideta et al. (2025)'s interpretation pending $k_G\neq k_F$ checks. **III:** resolution/noise-limited unidentifiable window.
```

### Drop-in replacement for `### Sources used`

```markdown
All 25 sources were downloaded and directly inspected (arXiv titles verified against live metadata):

1. E. Fradkin, S. A. Kivelson & J. M. Tranquada, RMP 87, 457 (2015), Sec. VI.1 — `arXiv:1407.4480`
2. S.-I. Ideta et al., Nat. Commun. 16, 9470 (2025) & SI PDF — `10.1038/s41467-025-64492-x`, `arXiv:2502.16013`
3. C. Proust & L. Taillefer, ARCMP 10, 409 (2019), Future Issues #3 — `arXiv:1807.05074`
4. J. A. Sobota, Y. He & Z.-X. Shen, RMP 93, 025006 (2021), Sec. II & IV.D — `arXiv:2008.02378`
5. M. R. Norman et al., Nature 392, 157 (1998) — `cond-mat/9710163`
6. M. R. Norman et al., PRB 57, R11093 (1998) — `cond-mat/9711232`
7. A. A. Kordyuk et al., PRB 67, 064504 (2003) — `cond-mat/0208418`
8. K.-Y. Yang, T. M. Rice & F.-C. Zhang, PRB 73, 174501 (2006) — `cond-mat/0602164`
9. A. Kanigel et al., Nat. Phys. 2, 447 (2006) — `cond-mat/0605499`
10. M. R. Norman et al., PRB 76, 174501 (2007) — `arXiv:0708.1713`
11. A. Kanigel et al., PRL 99, 157001 (2007) — `arXiv:0708.4099`
12. A. V. Chubukov et al., PRB 76, 180501(R) (2007) — `arXiv:0709.1650`
13. W. S. Lee et al., Nature 450, 81 (2007) — `arXiv:0801.2819`
14. M. Hashimoto et al., Nat. Phys. 6, 414 (2010) — `10.1038/nphys1632`, `arXiv:0911.0197`
15. T. Kondo et al., Nat. Phys. 7, 21 (2011) — `arXiv:1005.5309`
16. T. J. Reber et al., Nat. Phys. 8, 606 (2012) — `arXiv:1408.0441`
17. T. J. Reber et al., PRB 87, 060506(R) (2013) — `arXiv:1408.6084`
18. T. Kondo et al., PRL 111, 157003 (2013) — `arXiv:1208.3448`
19. T. Kondo et al., Nat. Commun. 6, 7699 (2015) — `10.1038/ncomms8699`, `PMC4510699`
20. T. J. Reber et al., *Pairing, pair-breaking, and their roles in setting the $T_c$ of cuprate high temperature superconductors* — `arXiv:1508.06252`
21. F. Herman & R. Hlubina, PRB 94, 144508 (2016) — `arXiv:1606.02983`
22. F. Herman & R. Hlubina, PRB 95, 094514 (2017) — `arXiv:1701.04430`
23. Y. He et al., PRX 11, 031068 (2021) — `arXiv:2009.10932`
24. N. K. Shah, J. Zhao & U. Chatterjee (2025) — `arXiv:2509.12568`
25. F. Herman et al., PRB 114, 134512 (2026) — `10.1103/zzhc-2n9f`, `arXiv:2602.02097`
```
(Full titles and direct URLs are given in `SOLUTION.md` and `README.md` under `## Sources`.)
