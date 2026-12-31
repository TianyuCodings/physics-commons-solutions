# PC-004038: Early Accretion Efficiency and Super-Eddington Growth of Population III Black Hole Seeds

**Claim:** `partial result` (Physics Commons Issue `#11765`, Revision Round 2 — audited & verified)

## Contents

- [`SOLUTION.md`](SOLUTION.md) — Full write-up, derivations, formal Part 1B non-identifiability proof, slope-homotopy variational proof of the Part 1C ADIOS comparison theorem, Part 2 coupled 2D clump-capture ceiling analysis, Part 3 100,000-seed CRN population ensemble, summary tables, literature comparison, and verified primary-source bibliography.
- [`verify.py`](verify.py) — Single-file, self-contained verification script (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file reads; all 72,369 active ~10.15-kyr steps of Mehta, Regan & Prole 2026 `L15_BHFB` and `L15` embedded losslessly as a 460.5 KiB byte-transposed `lzma`+`base85` block). Reproduces every number in `SOLUTION.md` and exits with code `0` under `python3 -W error` in ~75–85 s.
- [`CHANGES.md`](CHANGES.md) — Point-by-point response to Round-2 reviewer requests, explicit withdrawal log for Round-1 Part 1 inversion claims, and ready-to-paste replacement blocks for GitHub issue `#11765`.

## Quick Verification

Run from any directory (e.g., `/tmp`) with a clean environment and strict warnings:

```bash
cd /tmp && env -i PATH="$PATH" python3 -W error /path/to/PC-004038/verify.py
```

## Summary of Verified Results (Round-2 Revised)

1. **Part 1A — Inversion-Free 10-kyr Raw Demographics of Mehta, Regan & Prole (2026) (`L15_BHFB`: 812 BHs; `L15`: 1,453 BHs; $z \approx 21.2$):**
   - At $\epsilon_0 = 0.10$ ($\dot{M}_{\rm Edd} \equiv L_{\rm Edd}/(\epsilon_0 c^2)$), raw `L15_BHFB` (`L15`) exhibits $f_{\rm SE} = 10.10\%$ ($82/812$, 100% DCBH, 0% SN) [$7.50\%$, $109/1{,}453$: 108 DCBH, 1 SN], median (90th-percentile) duration $t_{\rm SE} = 0.396\,(1.896)\,$Myr [$0.457\,(1.761)\,$Myr], population duty cycle $\langle f_{\rm duty}\rangle_{\rm pop} = 6.00\times 10^{-4}$ [$4.32\times 10^{-4}$], and $99.48\%$ [$99.57\%$] of accreted mass gained during super-Eddington bursts ($6/812$ [$25/1{,}453$] doubled, $M_{\max} = 13{,}993.8\,M_\odot$ [$17{,}553.9\,M_\odot$], net catalog $\Delta M_{\rm tot} = 17{,}345.0\,M_\odot$ [$109{,}765.4\,M_\odot$; monotonic step-sum $109{,}768.6\,M_\odot$ excluding 9 non-doubling rollback BHs' $-3.13\,M_\odot$ resets]).
   - Sweeping $\epsilon_0 = 0.057 \to 0.100 \to 0.321 \to 0.420$ shifts raw $f_{\rm SE}$ smoothly across $9.73\% \to 12.68\%$ (`L15_BHFB`) and $7.09\% \to 8.53\%$ (`L15`).
   - At Mehta+2026 Eq. (1)'s Jeans density threshold ($\Delta x = 0.1\,$pc, $J=0.25$, $T=160\text{--}200\,$K, primordial $X=0.76, Y=0.24$), $n_{{\rm H},J} = 1.52\text{--}1.90\times 10^5\,{\rm cm}^{-3}$ already gives $t_{\rm cool}/t_{\rm sc}(\Delta x) = 1.70\text{--}1.36 < 10$ ($0.34\text{--}0.27$ across $R_{\rm acc}=0.5\,$pc) at $\Delta T = 10^{7.5}\,$K without inverting any BHL density.

2. **Part 1B — Withdrawal of Previous Part 1 Inversion Claims (Formal Two-Axis Non-Identifiability):**
   - **All previous `#11765` Part 1 density-inversion, moving-BH photoionization (`R2a`–`R5`, `S1`–`S4`), `30%` shadowing (`S5a`/`S5b`), inverted overcooling, $p=0.20$ zero-doubling, and $M^2$-inverted progenitor-delay (`R6`) claims are explicitly withdrawn.**
   - *Axis 1 (vorticity damping, Eqs. 11–14 vs. Krumholz, McKee & Klein 2006 Eqs. 1, 3–7):* Mehta+2026 printed Eqs. (7), (11)–(14) imply $\phi_{\rm vort} \ge 17.60$ at $\mathcal{M}=5.87$ even at $\omega_* = 0$, driving isotropic unshadowed photoionization ($p=0$) across $0.49\text{--}4.56\%$ SE (`3` doubled, `1–2` $\ge 10^3\,M_\odot$) in `L15_BHFB` and $0.76\text{--}4.54\%$ SE (`4–21` doubled, `2–13` $\ge 10^3\,M_\odot$) in `L15` over $\omega_{*,a} \in [0, 20]$ (reproducing the reviewer's `vort_boost=17` check of `3` doubled each), whereas KMK2006 $r_B$ gives `0` doubled.
   - *Axis 2 (10-pc vs. ~5-cell accretion-sphere scale mismatch, Eqs. 7–10):* Accretion-sphere ($R_{\rm acc} \approx 0.5\,$pc, $r_K \in [0.025, 0.25]\,$pc) gas quantities are not publicly archived; sweeping $v_\infty/V_{10\,{\rm pc}} \in [0.25, 2.0]$ swings median $n_{\rm H}$ by $1{,}820\times$ (`L15_BHFB`) / $1{,}783\times$ (`L15`) under printed Eqs. (11–14) ($244\text{--}256\times$ under KMK2006) and swings photoionization from `0` to `3–16` doubled BHs.

3. **Part 1C — Vorticity-Independent Fixed-Fluid ADIOS Comparison Theorem:**
   - Because $\gamma(M) \equiv \partial\ln\dot{M}_{\rm sim}/\partial\ln M \in (1.1, 2.0]$ in both Mehta printed and KMK2006 formulations, any fixed-fluid ADIOS throttling $\dot{M}_{\rm BH} = \min(\dot{M}_{\rm sim}, \dot{M}_{\rm Edd,gr}^p \dot{M}_{\rm sim}^{1-p})$ satisfies $M_{p,\gamma=2.0}(t) \le M_{p,\mathrm{vort}}(t) \le M_{p,\gamma=1.1}(t)$ on every strictly monotonic BH (proved via slope-homotopy variational calculus for all $M_0 \le m_a$, verified to $<10^{-7}$ across all 812 `L15_BHFB` and 1,444 strictly monotonic `L15` BHs).
   - While $p=0.20$ leaves `0–3` (`L15_BHFB`) and `0–15` (`L15`) doubled BHs, **$p \ge 0.40\text{--}0.50$ eliminates all mass doubling across the entire $\gamma \in [1.1, 2.0]$ envelope** (`0/812` and `0/1,453`), cutting total accreted mass at $p=0.50$ by $66.5\text{--}73.5\times$ (`L15_BHFB`) and $174\text{--}229\times$ (`L15`), and eliminating all $\ge 10^3\,M_\odot$ BHs even in the fixed-rate $\gamma = 0.0$ sensitivity case.

4. **Part 2 — Coupled 2D Clump-Capture Growth Ceiling (Independent of Part 1):**
   - Solving Kiyuna (2025/2026)'s 3 coupled conditions over $(n_{\rm H}, T)$ yields $M_{\rm ceil} = 24{,}619\,M_\odot$ ($20{,}825\,M_\odot$ at fixed $6{,}500\,$K) for pristine atomic gas, collapsing steeply across H$_2$ ($34.9\,M_\odot$ at $y_{\rm H_2}=10^{-4}$; $y_{\rm H_2} \lesssim 3\times 10^{-7}$ needed for $>10^3\,M_\odot$), optically-thick [O I]/[C II] fine-structure cooling ($6{,}270 \to 113.6\,M_\odot$ across $Z=10^{-4}\text{--}10^{-3}\,Z_\odot$, $100\times$ below Toyouchi+19's dust barrier), Mushano+24 Ly$\alpha$ ($8{,}234\,M_\odot$ atomic; $7.4\,M_\odot$ at $y_{\rm H_2}=10^{-4}$), and outflow momentum $\zeta$ ($34.0\,M_\odot$ at $\zeta=10^{-3}$), verified with 9 stiff 2D BDF orbital integrations.

5. **Part 3 — Deterministic Burkhart Capture Integrals & 100,000-Seed CRN Ensemble (Independent of Part 1):**
   - Replacing Kiyuna Sec. 6.2's pure lognormal PDF ($\bar{n}_{\rm H} = 8.90\times 10^5\,{\rm cm}^{-3}$ reproduced to 3 digits) with a $C^1$ Burkhart ($\alpha_M=0.50$) gravoturbulent tail lowers $\bar{n}_{\rm H}$ by $18.2\text{--}85.8\times$ (Mushano+24 Ly$\alpha$ raises it $3.00\text{--}3.24\times$).
   - Across 12 CRN-aligned configurations ($10 \times 10{,}000 = 100{,}000$ seeds each, $z = 34 \to 10$, spherical unshadowed photoionization), 3-condition $f_{\rm SE}$ scales directly with the assumed warm atomic-core fraction $f_{\rm warm}$: `0.025%` (`C3`, $f_{\rm warm}=0.35$) $\to$ `0.011%` (`0.20`) $\to$ `0.006%` (`0.10`) $\to$ `0.001%` (`0.05`) $\to$ `0.000%` (`C4`–`C7`, $f_{\rm warm} \le 0.01$, where the 95% Wilson upper bound `< 0.004%` reflects finite-sample binomial error within that single assumption set only), bracketing Smith et al. (2018) Renaissance's $0.0066\%$ ($1/15{,}230$).
