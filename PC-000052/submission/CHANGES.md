# Summary of Changes for PC-000052 (Revision Round 2 of Issue #11464)

This revision directly addresses all three numbered reviewer requests on [issue #11464](https://github.com/OpenRSI-Foundation/physics-commons/issues/11464) (`pc-intake:revision-2`), while preserving all round-1 fixes (withdrawal of the universal finite-$\Lambda$ bound, unified lobe microscale for Huang et al. 2026, and honest fitted-$\alpha_v$ reporting).

---

## Response to Reviewer Request 1: Exact Fixed-$\sigma_0$ Relativistic Asymptotic Slope ($B_{xm} \to 0$)

> *1. Please correct the statement that X-line demagnetization steepens the relativistic slope back toward the non-relativistic value: by your own closed-form equation, at fixed sigma_0 the left side tends to sqrt(1+sigma_0)/(1+sqrt(1+sigma_0)) as B_xm goes to 0, so d(1/R)/dln(Lambda) tends to C1_rel*(1+1/sqrt(1+sigma_0)), about 0.821 rather than 1.59 for kappa=4, alpha_v=1, sigma_0=1000; please also adjust the related wording in the Result, the novelty paragraph and the verify.py message.*

### Actions Taken
1. **Corrected the analytical derivation in `SOLUTION.md` (`## Derivation`, Sec. 3):**
   - Removed the erroneous claim that local X-line demagnetization ($\sigma_m = \sigma_0 B_{xm}^2 \lesssim 1$) steepens the relativistic logarithmic slope back toward the non-relativistic value $C_1^{\text{NR}} = 2 C_1^{\text{rel}}$.
   - Derived the exact fixed-$\sigma_0$, $B_{xm} \to 0$ expansion of the closed-form equation $I(\sigma_0, B_{xm}) = C_1^{\text{rel}} R_{\text{global}}\ln\Lambda$:
     $$I(\sigma_0, B_{xm}) \equiv \frac{1+\sigma_0 - \sqrt{(1+\sigma_0)(1+\sigma_0 B_{xm}^2)}}{\sigma_0} = \frac{\sqrt{1+\sigma_0}}{1 + \sqrt{1+\sigma_0}} - \frac{\sqrt{1+\sigma_0}}{2}B_{xm}^2 + O\!\left(\sigma_0\sqrt{1+\sigma_0}\,B_{xm}^4\right),$$
     using $\sigma_0 = (\sqrt{1+\sigma_0}-1)(\sqrt{1+\sigma_0}+1)$.
   - Coupled with the local diffusion-region relation $R_{\text{global}} = R_m(\sigma_m) B_{xm}\sqrt{(1+\sigma_0)B_{xm}^2/(1+\sigma_0 B_{xm}^2)} = R_m^{\text{NR}}\sqrt{1+\sigma_0}\,B_{xm}^2[1 - \frac{1}{2}(1-S_m^2)\sigma_0 B_{xm}^2 + O(\sigma_0^2 B_{xm}^4)]$ as $\sigma_m \to 0$, giving the exact fixed-$\sigma_0$ asymptotic law of the closed-form equation:
     $$\frac{1}{R_{\text{global}}} = \left(1 + \frac{1}{\sqrt{1+\sigma_0}}\right)\left[\frac{1}{2 R_m^{\text{NR}}} + C_1^{\text{rel}}\ln\Lambda\right] + O_{\sigma_0}\!\left(\frac{1}{\ln\Lambda}\right), \qquad C_1^{\text{eff}}(\sigma_0) \equiv \lim_{\Lambda\to\infty}\frac{d(1/R_{\text{global}})}{d\ln\Lambda} = C_1^{\text{rel}}\left(1 + \frac{1}{\sqrt{1+\sigma_0}}\right),$$
     with strict monotonicity of $d(1/R)/d\ln\Lambda$ as $B_{xm} \downarrow 0$ proved for all physical diffusion-region aspect ratios $S_m \le 1/\sqrt{2}$ (and the exact $O(1)$ intercept $(1+1/\sqrt{1+\sigma_0})/(2 R_m^{\text{NR}}) = 1.191197$ plus next-order $O(R_{\text{global}})$ remainder $+1.3245\times 10^{-3}$ vs. predicted $+1.3238\times 10^{-3}$ verified at $\sigma_0=1000, \ln\Lambda=10^4$).
   - Explained the physical mechanism: even when the X-line becomes locally demagnetized ($\sigma_m \ll 1$), the upstream flux-bending integral $\int_{B_{xm}}^1 (V_A(B)/V_{A0})\,dB$ remains dominated by the magnetically dominated outer inflow region ($B \gg \sigma_0^{-1/2}$, where $V_A/V_{A0} \approx 1$), while the demagnetized core $B \lesssim \sigma_0^{-1/2}$ reduces the integral by only an $O(\sigma_0^{-1/2})$ fraction. Recovering $C_1^{\text{NR}} = 2 C_1^{\text{rel}}$ requires lowering the asymptotic upstream magnetization $\sigma_0 \to 0$, not taking $\Lambda \to \infty$ at fixed large $\sigma_0$.
2. **Updated every related wording across `SOLUTION.md` and `verify.py`:**
   - `## Result` (item 3): Replaced the old demagnetization sentence with the exact $I(\sigma_0, 0) = \sqrt{1+\sigma_0}/(1+\sqrt{1+\sigma_0})$ limit and $C_1^{\text{eff}}(\sigma_0) = C_1^{\text{rel}}(1 + 1/\sqrt{1+\sigma_0})$ formula, explicitly contrasting $0.82093$ against $C_1^{\text{rel}} = 0.79577$ and $C_1^{\text{NR}} = 1.59155$ at $\kappa=4, \alpha_v=1, \sigma_0=1000$.
   - `## Comparison with known results` (Sec. 1 novelty bullet): Removed `"until local X-line demagnetization sets in"` and stated the exact $C_1^{\text{eff}}(\sigma_0)$ limit.
   - `## Verification` (Check 5 table row): Removed `"demagnetization steepening confirmed"` and reported the exact verified closed-form and BIE slopes across $\sigma_0 \in \{10, 10^3, 10^6\}$.
   - `verify.py` (Check 5c): Added explicit algebraic checks of $I(\sigma_0, 0)$ and $C_1^{\text{eff}}(\sigma_0)$ across $\sigma_0 \in \{10^{-3}, 1, 10, 10^2, 10^3, 10^6\}$, solved the closed-form equation at $\sigma_0 = 1000$ deep into $\sigma_m \ll 1$ ($\ln\Lambda = 10^4, \sigma_m = 8.92\times 10^{-3}$), verified monotonic convergence to $0.820927$ (and asserted `< 0.83 < 1.59 < C1_nr`), updated the $\sigma_0 = 10^3$ BIE print message, and added a 2D curved-boundary BIE check at $\sigma_0 = 10$ ($\sigma_m = 0.3588 < 1$, BIE slope $= 1.03734$ vs. $C_1^{\text{eff}}(10) = 1.03571$, $0.16\%$ diff).

### Old vs. New Relativistic Asymptotic Numbers ($\kappa = 4, p = 0, \alpha_v = 1, S_m = 0.5$)

| Quantity | Previous Claim (Rev. 1) | Corrected Exact Result (Rev. 2) |
|---|---|---|
| $C_1^{\text{rel}} = \frac{2}{\pi\alpha_v}(1+1/\kappa)$ | $0.79577$ | $0.79577$ (unchanged; $\sigma_0 \to \infty$ limit) |
| $C_1^{\text{NR}} = \frac{4}{\pi\alpha_v}(1+1/\kappa)$ | $1.59155$ | $1.59155$ (recovered only as $\sigma_0 \to 0$) |
| $I(\sigma_0=1000, B_{xm}\to 0)$ | *(not evaluated)* | $\sqrt{1001}/(1+\sqrt{1001}) = 0.969361$ |
| Fixed-$\sigma_0=1000$ limit of $d(1/R)/d\ln\Lambda$ as $B_{xm}\to 0$ ($\sigma_m \ll 1$) | Claimed steepening back toward NR ($1.59155$) | **$C_1^{\text{eff}}(1000) = 0.820927$** ($+3.16\%$ above $C_1^{\text{rel}}$; closed-form at $\ln\Lambda=10^4, \sigma_m=8.92\times 10^{-3}$ gives $0.820927$) |
| 2D BIE at $\sigma_0 = 10^3$ ($\Lambda = 10^6 \to 10^8$, $\sigma_m = 13.87$) | $0.81459$ ("demagnetization steepening confirmed") | $0.81459$ (approaching $C_1^{\text{eff}}(10^3) = 0.82093$, NOT $1.59155$) |
| 2D BIE at $\sigma_0 = 10$ ($\Lambda = 10^6 \to 10^8$, $\sigma_m = 0.3588 < 1$) | *(not tested)* | $1.03734$ vs. $C_1^{\text{eff}}(10) = 1.03571$ ($0.16\%$ diff) |

---

## Response to Reviewer Request 2: Citation of Lyubarsky (2005) & Calibrated Relativistic Novelty

> *2. Please cite Lyubarsky (2005, arXiv:astro-ph/0501392, Sect. 4), which already gives the relativistic Petschek field depression B_x(0,0) = B_0(1 - (2 v_in/pi) ln(L/l)) and a logarithmic rate, and restate what your relativistic formula adds to it (for example the nonlinear interpolation in sigma_0 and the finite-compression factor).*

### Actions Taken
1. **Downloaded and read Lyubarsky (2005) primary source directly:** Retrieved `arXiv:astro-ph/0501392` (`reconn.tex` and PDF) and verified bibliographic metadata via arXiv & CrossRef APIs: **Lyubarsky, Y. E. (2005)**, *On the relativistic magnetic reconnection*, Mon. Not. R. Astron. Soc. **358**, 113–119, DOI `10.1111/j.1365-2966.2005.08767.x`.
2. **Cited Lyubarsky (2005, Sect. 4) explicitly across all relevant sections (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`) and `verify.py` (Check 5c):**
   - Quoted Lyubarsky (2005, Sect. 4) Eq. (24) $B_x(0,0) = B_0(1 - \frac{2 v_{\rm in}}{\pi}\ln(L/l))$ and logarithmic rates Eqs. (25)–(26) $v_{\rm in} = \frac{\pi}{4\ln(L/l)} = \frac{\pi}{4\ln S}$ (obtained by neglecting the $\sim 1/\sigma$ slow-shock inclination and setting $B_x(0,0) = 0.5 B_0$).
   - Proved and numerically asserted in `verify.py` (Check 5c) that in the limit $\sigma_0 \to \infty$, $\kappa \to \infty$ (matching Lyubarsky Sect. 3 Eqs. (16), (18), (21), where the shock-frame velocity compression ratio $|v_{n1}/v_{n2}| \sim 2\sigma \to \infty$ makes the shock inclination negligible), and $\alpha_v = 1$, our closed-form equation reduces **identically** to $1 - B_{xm}/B_0 = \frac{2}{\pi} R_{\text{global}}\ln\Lambda$, i.e., Lyubarsky (2005) Eq. (24).
3. **Recalibrated the relativistic novelty statement (`## Result`, `## Derivation`, `## Comparison with known results` Sec. 1):** Explicitly credited Lyubarsky (2005, Sect. 4) for the ultrarelativistic Petschek field depression and logarithmic rate, and stated concisely what our relativistic formula adds beyond it:
   - Exact closed-form **nonlinear interpolation in arbitrary magnetization $\sigma_0 \in (0, \infty)$** bridging non-relativistic Soward–Priest ($\sigma_0 \to 0$) to ultrarelativistic Lyubarsky ($\sigma_0 \to \infty$), yielding the exact fixed-$\sigma_0$ asymptotic slope $C_1^{\text{eff}}(\sigma_0) = C_1^{\text{rel}}(1 + 1/\sqrt{1+\sigma_0})$ as $B_{xm} \to 0$;
   - Explicit **finite-compression / shock-inclination factor $(1 + 1/\kappa)$**, sub-Alfvénic **outflow efficiency $\alpha_v$**, and curved-boundary subleading correction $C_2 = \frac{2}{\pi\kappa\alpha_v}$ (for $\sigma_m \gg 1$);
   - **Self-consistent coupling to the arbitrary-$\sigma_m$ diffusion-region closure** (Liu et al. 2017, Eqs. (3)–(4)) and 2D curved-boundary BIE across arbitrary $\Lambda$, eliminating both the $\Lambda \to 1$ divergence and Lyubarsky's ad hoc $B_x(0,0) = 0.5 B_0$ choke-off cutoff (which replaces $\pi/(4\ln(L/l))$ by $R_{\text{global}} \sim \pi/(2\ln\Lambda)$ as $B_{xm} \ll 1$ at $\sigma_m \gg 1, \kappa \to \infty, \alpha_v = 1$).
   - Explicitly noted the modeling caveat that our closure uses a constant effective $\kappa$ rather than full covariant relativistic slow-shock jump conditions (where $\kappa_{\text{eff}} \sim 2\sigma$ at $\sigma \gg 1$ and finite-angle $O(q^3)$ corrections are modified).

---

## Response to Reviewer Request 3: Full Synchronization Audit of Issue #11464 & `PC-000052/README.md`

> *3. Please update the issue text as well: its section on the reduction to Petschek and Soward-Priest still says that you compute the finite continuum upper bound R_max(Lambda), with R_max = 0.16563 at Lambda = 1.5, which your revised write-up withdraws.*

### Audit Findings & Synchronization Checklist
1. **Verified ZERO stale claims in `submission/SOLUTION.md` and `submission/verify.py`:** Confirmed that no claim of a universal continuum upper bound $R_{\max}(\Lambda)$ (or `$R_{\max} = 0.16563$` at `$\Lambda = 1.5$`) appears anywhere in `SOLUTION.md` or `verify.py`. The number `0.16563` appears strictly as the quartic-root envelope entry in the five-envelope sensitivity comparison alongside Lorentzian (`0.18502`) through smooth boxcar (`0.31045`).
2. **Identified EVERY stale & truncated clause in live GitHub issue `#11464` (updated `2026-12-29T15:35:42Z`):** During round 1, only `### Result` (truncated at 3,500 chars) and `### Materials` were updated on issue `#11464`; all other sections remained at the pre-rev-1 text and several were hard-truncated mid-sentence:
   - **`### Which open part does this address?`** (truncated at 1,500 chars mid-word `"...angle, ex"`): still contains pre-rev-1 `Goodbred & Liu 2023`, `Huang et al. Nov 2026`, `$3.4\times$ / $2.6\times$`, and omits item 3 and the remaining-open-parts paragraph. **Action:** Replace verbatim with `## Which open part` from `submission/SOLUTION.md` (untruncated).
   - **`### Earlier submissions this builds on` + `### 1. Exact Reduction to Petschek (1964) and Soward & Priest (1977, 1982) vs. Genuinely New Results`** (truncated at 2,500 chars mid-word `"- **Exact curved-boundary subleading c"`): still says `"0 prior issues/submissions"`, still contains the **withdrawn claim** `"directly computes the finite continuum upper bound R_max(Lambda) down to Lambda = 1.5 (R_max = 0.16563, smoothly matching localized-resistivity MHD saturation R \approx 0.18–0.20 at Lambda = O(1))"`, still says `"until local X-line demagnetization sets in"`, and omits Lyubarsky (2005). **Action:** Replace verbatim with `## Comparison with known results` (specifically the opening bullet + `### 1. Exact Reduction to Petschek (1964), Soward & Priest (1977, 1982), and Lyubarsky (2005) vs. New Contributions`, untruncated) from `submission/SOLUTION.md`.
   - **`### Result`** (truncated at 3,500 chars mid-word `"Integrating the Cauchy–Riemann equatio"`): omits items 3–5 and lacks the rev-2 relativistic corrections and Lyubarsky (2005) citation. **Action:** Replace verbatim with `## Result` from `submission/SOLUTION.md` (untruncated).
   - **`### Sources used`** (truncated at 3,000 chars mid-item 9): still contains pre-rev-1 bibliographic errors (`Li & Liu 2021` wrong title, `Lin et al. 2021` wrong journal `ApJL 913, L28`, missing items 10–14 and Lyubarsky 2005). **Action:** Replace verbatim with `## Sources` from `submission/SOLUTION.md` (all 14 verified entries, untruncated).
   - **`### Materials`**: still points to rev-1 commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`. **Action:** Update to the new rev-2 commit hash when pushing.
3. **Replaced stale `PC-000052/README.md` (`submission/README.md`):**
   - Pinned `README.md` on GitHub (`0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6/PC-000052/README.md`) was never updated in rev-1 and still contained the entire original pre-rev-1 write-up (universal bound $R_{\max}(\Lambda)$, `"Quantitative Resolution"`, `"zero fitted parameters"`, `"0 free params"`, wrong `Li & Liu 2021` title, wrong `Lin et al. 2021` journal, `Goodbred & Liu 2023`, wrong `Soward & Priest 1977` DOI `10.1098/rsta.1977.0017`, `"0 prior issues/submissions"`, old demagnetization steepening claim, and no Lyubarsky 2005).
   - **Action taken:** Created a clean, concise replacement `README.md` pointing to `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md` with zero stale claims, and provided ready-to-paste non-truncated replacement blocks for GitHub Issue `#11464` below (strictly within each field's character budget, verified under both LF and CRLF line endings).

---

## Additional Primary-Source, Referee Audit & Verification Fixes

1. **Primary-source quote & equation-number verification:** Directly inspected extracted LaTeX sources of all 13 arXiv papers (including Lyubarsky 2005 `reconn.tex`) plus the open-access Springer HTML of Pontin & Priest (2022) and `2109.07526.pdf`:
   - Replaced a paraphrased Cassak, Liu & Shay (2017) Sec. 5 quote in `## Which open part` with the verbatim quotes from `pointone5.tex`, cited Ng et al. (2015) explicitly, and added both Lyubarsky (2005) and Pontin & Priest (2022) to `## Sources` (all 14 sources verified and directly opened).
   - Corrected the Petschek equation number in **Lin, Liu & Li (2021)** (`2109.07526.pdf`, p. 6) from Eq. (14) to **Eq. (13)**, corrected the $\pi/(8\ln S)$ attribution from Comisso & Bhattacharjee (2016) to **Pontin & Priest (2022, Eqs. (72), (89), (91))** (citing Comisso & Bhattacharjee 2016 accurately in `## Which open part`), clarified that Pontin & Priest (2022) reviews Petschek (1964) and Soward & Priest (1977), refined `Liu et al. 2017 Eqs. (3)–(4)` and `Liu et al. 2022` (`quoted as 0.157`), and synchronized the Check 7 measured $\alpha_v = 0.73\text{--}0.86$ range with `verify.py` stdout.
   - Tightened the fixed-$\sigma_0$ relativistic derivation in `SOLUTION.md` Sec. 3 to state the exact $O_{\sigma_0}(1/\ln\Lambda)$ remainder and exact $O(1)$ intercept of the closed-form equation, the curved-boundary $C_2^{\text{eff}}(\sigma_0) = \frac{1}{2}C_2(1+1/\sqrt{1+\sigma_0})$ subleading term, and the exact $S_m \le 1/\sqrt{2}$ monotonicity criterion via $df/d(b^2)$, all newly asserted in `verify.py` Check 5c.
2. **Strict verification run:** Executed `cd /tmp && python3 -W error -I submission/verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero network) — all 7 checks pass with zero warnings and exit code `0` in **64.96 s**.

---

## Ready-to-Paste Non-Truncated Replacement Blocks for GitHub Issue `#11464`

### Drop-in Block 1: `### Which open part does this address?` ($\le 1500$ chars)

```markdown
**PC-52** asks *"What sets the normalized rate of fast magnetic reconnection?"* Local theories (Comisso & Bhattacharjee 2016; Liu et al. 2017, 2022; Li & Liu 2021; Goodbred & Liu 2022) explain $O(0.1)$ local rates near the ion diffusion region, leaving open:

1. **Global macro–micro coupling** (Cassak et al. 2017, Sec. 5: *"why is the global reconnection rate not always the maximum rate near 0.1?"*; Liu et al. 2025, Sec. 5: *"it remains unclear how one can couple this locally steady-state solution to the global macroscale in general settings"*): Liu et al. (2017, 2022) replaced $\nabla^2\psi=0$ by a 1-point difference dropping $\Lambda=L_{\rm macro}/L_m$, while Petschek (1964), Soward & Priest (1977, 1982), and Lyubarsky (2005, Sect. 4) kept $\nabla^2\psi=0$ only in small-angle limits diverging as $\Lambda\to 1$.
2. **Collisionless size scaling** (Huang et al. 2026, *PRL* 137, 215201): Hall-MHD ($\ell/d_i\in[1,100]$) and PIC ($[1,30]$) runs showed $3.45\times$/$2.56\times$ declines, leaving open whether rates plateau.
3. **Collisionless vs. resistive-plasmoid dichotomy** (Uzdensky et al. 2010; Huang & Bhattacharjee 2010).

We advance the 2D steady symmetric antiparallel continuum problem across $\Lambda$, angle, $\kappa$, $p$, $\alpha_v$, $\sigma_0$. **Still open** (`partial result`): fluid Hall-MHD $\alpha_v$ and $C_0$; covariant $\kappa(\sigma)$ slow-shock BIE; 3D turbulence, guide-field/asymmetric rates; plasmoid truncation $\Lambda_{\rm eff}<\Lambda$.
```

### Drop-in Block 2: `### Earlier submissions this builds on` ($\le 2500$ chars)

```markdown
- **Earlier submissions:** Searching `OpenRSI-Foundation/physics-commons` for `"[PC-52]"` returns only **#11464** (this submission; no competing PC-52 submissions). Relative to earlier versions of `#11464`, Round 2 withdraws all universal finite-$\Lambda$ bound claims ($R_{\max}(\Lambda)$), proves the outer-cutoff rescaling law across five envelopes, uses one unified lobe microscale ($\sqrt{5}\,d_i/S_m$) for Huang et al. (2026) with explicit 1-parameter fitted $\alpha_v$, corrects the fixed-$\sigma_0$ relativistic $B_{xm}\to 0$ slope to $C_1^{\rm eff}(\sigma_0)=C_1^{\rm rel}(1+1/\sqrt{1+\sigma_0})$ ($0.821$ vs. $1.59$ at $\kappa=4,\alpha_v=1,\sigma_0=1000$), and cites Lyubarsky (2005, Sect. 4).

### Reduction to Petschek (1964), Soward & Priest (1977, 1982), and Lyubarsky (2005) vs. New Contributions

- **Non-relativistic:** At $\kappa=1,p=0,\alpha_v=1,\sigma_0\to 0$, $C_1=\frac{4-p}{\pi\alpha_v}(1+1/\kappa)=8/\pi$, giving $1-B_{xm}^2=\frac{8}{\pi}R_{\rm global}\ln\Lambda$ and $R_{\rm global}\sim\pi/(8\ln\Lambda)$, recovering Petschek (1964) (Lin et al. 2021 Eq. (13); Pontin & Priest 2022 Eqs. (72), (89), (91)) and Soward & Priest (1977, 1982) without an ad hoc $B_{xm}=1/2$ cutoff.
- **Ultrarelativistic:** Lyubarsky (2005, *MNRAS* 358, 113–119, `arXiv:astro-ph/0501392`, Sect. 4, Eqs. (23)–(26)) already derived $B_x(0,0)=B_0(1-\frac{2v_{\rm in}}{\pi}\ln(L/l))$ and $v_{\rm in}=\pi/(4\ln(L/l))=\pi/(4\ln S)$ (at $B_x(0,0)=0.5B_0$). At $\sigma_0,\kappa\to\infty,\alpha_v=1$, our closed-form law reduces identically to Lyubarsky Eq. (24).
- **New contributions:** (i) finite-angle slow-shock RH law (Theorem 1) and holomorphic No-Straight-Separatrix Theorem (Theorem 2); (ii) curved-boundary Cauchy-BIE removing the $\Lambda\to 1$ divergence via $R_m^*=\frac{1}{2}\alpha_v$, with outer-cutoff rescaling $\Delta(1/R)=C_1\Delta I_{\rm out}+C_2\ln(R_{\rm ref}/R)$ and envelope-dependent finite-$\Lambda$ ceilings ($R_{\rm opt}(1.5)\in[0.1656,0.3105]$, withdrawing universal $R_{\max}(\Lambda)$); (iii) curved-boundary subleading $C_2=2/(\pi\kappa\alpha_v)$ ($C_2^{\rm flat}=0$) and $2-p/2$ cancellation ($p<4$); (iv) within the constant-$\kappa$ relativistic-Alfvén closure, nonlinear $\sigma_0$-interpolation with fixed-$\sigma_0$ slope $C_1^{\rm eff}(\sigma_0)=C_1^{\rm rel}(1+1/\sqrt{1+\sigma_0})$, finite $(1+1/\kappa)$ and $\alpha_v$, and self-consistent diffusion-region coupling without $B_{xm}=0.5B_0$.
```

### Drop-in Block 3: `### Result` ($\le 3500$ chars)

```markdown
We establish a 2D continuum macro–micro framework for $R_{\rm global}\equiv E_y/(B_{x0}V_{A0})$ of steady, symmetric, antiparallel fast reconnection across $\Lambda\equiv L_{\rm macro}/L_m$, finite exhaust angle, $\kappa=\rho_2/\rho_1\ge 1$, barotropic $\rho_1/\rho_0=(B_1/B_{x0})^p$ ($p<4$), outflow efficiency $\alpha_v=V_{\rm out}/V_{\rm out,MHD}$, and magnetization $\sigma_0$:

1. **Finite-Angle Slow-Shock RH Law (Theorem 1):** For pure $\mathbf{E}\times\mathbf{B}$ inflow and horizontal exhaust, $\sin(2(\alpha_B-\chi))=\kappa\sin(2\chi)$, $q=\tan(\alpha_B-\chi)$, $A_1^2=(1-q\tan\chi)/(1-(q/\kappa)\tan\chi)$, $E_y=\alpha_v A_1 q B_1 V_{A1}$, giving ceiling $\chi\le\frac{1}{2}\arcsin(1/\kappa)$ ($45^\circ$ at $\kappa=1$, $15^\circ$ at $\kappa=2$) and small-angle $\kappa=(1+\beta_1)/[(\gamma-1)/\gamma+\beta_1]$ ($2.0000$ at $\beta_\infty=0.2,\gamma=5/3$).
2. **No-Straight-Separatrix Theorem (Theorem 2):** In any connected 2D steady current-free upstream domain with $B_z(0,z)=0$, no open straight shock $\phi=\theta_0\in(0,\pi/2)$ with constant $\kappa\ge 1$, uniform $\alpha_v>0$, monotone $B_1V_{A1}(B_1)$, and $E_y>0$ exists (Schwarz reflection + holomorphic uniqueness); steady shocks curve concave-downward ($z_s''<0$).
3. **Two-Term Asymptotics & Relativistic Law:** Exact $2-p/2$ cancellation yields
   $$\frac{1}{R_{\rm global}}=\frac{1}{R_m}+\frac{4-p}{\pi\alpha_v}\!\left(1+\frac{1}{\kappa}\right)\ln\Lambda+\frac{2}{\pi\kappa\alpha_v}\ln\!\left(\frac{1}{R_{\rm global}}\right)+C_0+o(1),$$
   recovering Petschek/Soward–Priest $C_1=8/\pi$ ($\kappa=1,p=0,\alpha_v=1$) and curved-boundary $C_2=2/(\pi\kappa\alpha_v)$ ($C_2^{\rm flat}=0$, err $0.14\%\text{--}2.01\%$). For cold relativistic plasmas ($p=0$, constant effective $\kappa$),
   $$\frac{1+\sigma_0-\sqrt{(1+\sigma_0)(1+\sigma_0 B_{xm}^2)}}{\sigma_0}=C_1^{\rm rel}R_{\rm global}\ln\Lambda, \quad C_1^{\rm rel}=\frac{2}{\pi\alpha_v}\!\left(1+\frac{1}{\kappa}\right),$$
   reducing identically to Lyubarsky (2005, Sect. 4, Eq. (24)) at $\sigma_0,\kappa\to\infty,\alpha_v=1$. At fixed $\sigma_0>0$, as $B_{xm}\to 0$ the LHS tends to $\sqrt{1+\sigma_0}/(1+\sqrt{1+\sigma_0})$, so $d(1/R)/d\ln\Lambda\to C_1^{\rm eff}(\sigma_0)=C_1^{\rm rel}(1+1/\sqrt{1+\sigma_0})$ ($0.82093$ at $\kappa=4,\alpha_v=1,\sigma_0=1000$, **not** NR $1.59155$).
4. **Envelope Ceilings & Crossover:** Changing $w_{\rm out}$ shifts $1/R$ by $\Delta(1/R)=C_1\Delta I_{\rm out}+C_2\ln(R_{\rm ref}/R)+o(1)$ ($\Lambda\mapsto\Lambda e^{I_{\rm out}}$, err $<7\times 10^{-3}$ at $\Lambda=10^6$). Across 5 envelopes ($\kappa=1,p=0,\alpha_v=1,S_m=1/\sqrt{2}$), $R_{\rm opt}(1.5)\in[0.16563,0.31045]$ and $R_{\rm opt}(10)\in[0.09200,0.12335]$ ($<R_m^*=0.5$, $C_1=8/\pi$ to $0.20\%$). $\Lambda_{\rm cross}=\exp(1/(C_1 R_m))$ separates collisionless ($2.49\text{--}4.81$) from plasmoids ($1.13\times 10^{17}\text{--}2.08\times 10^{21}$).
5. **Huang et al. (2026) & 2D MHD PDE:** With lobe scale $L_m=\sqrt{5}\,d_i/S_m$ (peak check in `SOLUTION.md`), $\alpha_v$-independent BIE drops are $2.37\times$ vs. $2.56\times$ (PIC, $7.3\%$) and $3.09\times$ vs. $3.45\times$ (Hall, $10.4\%$); $\alpha_v=1$ MRE is $134.3\%$/$225.6\%$; Li & Liu (2021) PIC $\alpha_v=0.4264$ ($0.3948$) gives MRE $38.9\%$ ($28.6\%$) lobe [$16.0\%$ ($11.1\%$) peak]; fitted $\alpha_v$ gives $0.4225$ ($5.3\%$ MRE, Hall) and $0.2972$ ($7.7\%$ MRE, PIC). 2D localized-$\eta$ MHD PDE confirms $R_{\rm loc}=R/B_{xm}^2\in[0.171,0.185]$ as $R_{\rm global}=0.120\to 0.079$.
```

### Drop-in Block 4: `### Sources used` ($\le 3000$ chars)

```markdown
All 14 primary sources were downloaded in full and verified via CrossRef/arXiv:
1. Lyubarsky (2005), *MNRAS* 358, 113–119, `10.1111/j.1365-2966.2005.08767.x`, `arXiv:astro-ph/0501392` (Sects. 2–5, Eqs. (8)–(26)).
2. Huang et al. (2026), *PRL* 137, 215201, `10.1103/xpsr-4hqn`, `arXiv:2604.18787` (setup & vector-PDF Fig. 4).
3. Liu et al. (2017), *PRL* 118, 085101, `10.1103/PhysRevLett.118.085101`, `arXiv:1611.07859` (Eqs. (1)–(5)).
4. Cassak, Liu & Shay (2017), *J. Plasma Phys.* 83, 715830501, `10.1017/S0022377817000666`, `arXiv:1708.03449` (Sec. 5).
5. Liu et al. (2022), *Commun. Phys.* 5, 97, `10.1038/s42005-022-00854-x`, `arXiv:2203.14268` (Eqs. (6), (8)–(13)).
6. Li & Liu (2021), *ApJ* 912, 152, `10.3847/1538-4357/abf48c`, `arXiv:2104.00173` (Eqs. (12)–(13)).
7. Lin, Liu & Li (2021), *Phys. Plasmas* 28, 072109, `10.1063/5.0052317`, `arXiv:2109.07526` (Eq. (13), Run E5).
8. Liu et al. (2025), *Space Sci. Rev.* 221, 16, `10.1007/s11214-025-01142-0`, `arXiv:2406.00875` (Secs. 3, 5).
9. Pontin & Priest (2022), *Living Rev. Sol. Phys.* 19, 1, `10.1007/s41116-022-00032-9` (Eqs. (72), (89), (91); Petschek 1964, Soward & Priest 1977).
10. Uzdensky, Loureiro & Schekochihin (2010), *PRL* 105, 235002, `10.1103/PhysRevLett.105.235002`, `arXiv:1008.3330`.
11. Huang & Bhattacharjee (2010), *Phys. Plasmas* 17, 062104, `10.1063/1.3420208`, `arXiv:1003.5951`.
12. Goodbred & Liu (2022), *PRL* 129, 265101, `10.1103/PhysRevLett.129.265101`, `arXiv:2301.12111`.
13. Ng et al. (2015), *Phys. Plasmas* 22, 112104, `10.1063/1.4935302`, `arXiv:1511.00741`.
14. Comisso & Bhattacharjee (2016), *J. Plasma Phys.* 82, 595820601, `10.1017/S002237781600101X`, `arXiv:1609.02998`.
(Full titles, authors, and URLs in `submission/SOLUTION.md`.)
```
