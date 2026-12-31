# Revision Summary — PC-000210 (Issue #12582)

This revision addresses all three reviewer requests on issue `#12582`, tightens solver self-consistency, and corrects bibliographic metadata verified directly against primary PDFs. All updated numbers are reproduced offline by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, `python3 -I -B -W error`, exit code `0` in `122.9 s`).

---

## Request 1: Correcting "FOPT-free" / continuous-$c_s^2$ claims in Theorem 3 (outer jump at $1.1\,n_s$)

**Reviewer request:**
> Please correct the "FOPT-free" (continuous sound speed) claims of Theorem 3, because the equations of state behind them in `verify.py` (`make_smooth_bb` and `make_bb`) start with a density jump at $1.1\,n_s$, which we find (soft chiral EFT table) to be about $73\,\mathrm{MeV/fm}^3$ for the $0.507$ sound-speed floor and about $93$ and $150\,\mathrm{MeV/fm}^3$ for the $\Delta \ge 0$ ceilings at $\Lambda_{1.4} = 580$ and $360$; either exhibit equations of state without the jump (replacing the jump by a $c_s^2 = 0.01$ plateau gave almost the same $\Delta \ge 0$ ceilings in our test) or state the jump and revise the conclusions about FOPT-free compatibility and sharpness.

**How addressed (we do BOTH — explicitly report the jump sizes AND exhibit genuinely jump-free, globally $C^1$-continuous-$c_s^2$ realizations):**
1. **Explicit disclosure of outer jumps in the $c_{\mathrm{plat}}^2 \to 0^+$ limiting family (`Suite 3A` & `Suite 3B`, `SOLUTION.md` Result 3)**:
   - We now explicitly label the previous `make_smooth_bb` and `make_bb` constructions as the **$c_{\mathrm{plat}}^2 \to 0^+$ limiting family** with an outer density jump $\Delta\varepsilon_L$ at $n_L = 1.1\,n_s$ (where $\Delta(\varepsilon_L) \approx 0.320 > R_c = 0.20$, outside the disk $d_c < 0.20$), and print $\Delta\varepsilon_L$ explicitly in both `verify.py` and `SOLUTION.md`:
     - **Result 3A ($\Lambda_{1.4} = 580$, soft $\chi$EFT)**: $c_{s,\max}^2 \ge 0.5069$ ($M \ge 2.01\,M_\odot$) has $\Delta\varepsilon_L = 73.3\,\mathrm{MeV/fm}^3$ (stiff: $0.5082$, $\Delta\varepsilon_L = 78.7$); $c_{s,\max}^2 \ge 0.5195$ ($M \ge 2.08\,M_\odot$) has $\Delta\varepsilon_L = 74.3\,\mathrm{MeV/fm}^3$ (stiff: $0.5206$, $\Delta\varepsilon_L = 79.7$) — reproducing the reviewers' $\approx 73\,\mathrm{MeV/fm}^3$.
     - **Result 3B ($\Delta \ge 0$, $c_s^2 \le 1$, soft $\chi$EFT, self-consistently converged in $(\Delta\varepsilon_L, \theta_{\mathrm{cut}})$)**: at $\Lambda_{1.4} = 720, 580, 450, 360, 300$, $M_{\mathrm{TOV}} = 2.2917, 2.1865, 2.0738, 1.9829, 1.9143\,M_\odot$ with $\Delta\varepsilon_L = 70.3, \mathbf{93.4}, 122.5, \mathbf{149.4}, 172.2\,\mathrm{MeV/fm}^3$ (stiff: $2.2825, 2.1791, 2.0675, 1.9780, 1.9104\,M_\odot$ with $\Delta\varepsilon_L = 74.4, 97.7, 126.9, 153.9, 176.7\,\mathrm{MeV/fm}^3$) — reproducing the reviewers' $\approx 93$ and $\approx 150\,\mathrm{MeV/fm}^3$.
   - We also clarify in Result 1 and Derivation §1–2 that Theorem 1's Intermediate Value Theorem obstruction forbids downward sound-speed jumps $\ge 2\sqrt{R_c^2 - \Delta^2}$ **inside the strip $|\Delta| < R_c$**; the outer region $\Delta > R_c$ permits smooth low-$c_s^2$ plateaus whose $c_{\mathrm{plat}}^2 \to 0^+$ limit is the jump-at-$1.1\,n_s$ family.
2. **Genuinely jump-free piecewise plateaus ($c_{\mathrm{plat}}^2 = 0.01$ and zero-softening $c_{\mathrm{plat}}^2 = c_{s,L}^2$)**:
   - **Result 3A ($\Lambda_{1.4} = 580$)**:
     - $c_{\mathrm{plat}}^2 = 0.01$: $c_{s,\max}^2 \ge 0.5071 / 0.5195$ (soft; jump-limit: $0.5069 / 0.5195$) and $0.5084 / 0.5208$ (stiff; jump-limit: $0.5082 / 0.5206$).
     - Zero-softening $c_{\mathrm{plat}}^2 = c_{s,L}^2$ (exact left-hand log-log derivative at $1.1\,n_s$: $0.03337$ soft / $0.05500$ stiff, never softer than $\chi$EFT at $1.1\,n_s$): $0.5074 / 0.5200$ (soft) and $0.5099 / 0.5223$ (stiff).
   - **Result 3B ($\Delta \ge 0$, $c_s^2 \le 1$, $\Lambda_{1.4} = 720 / 580 / 450 / 360 / 300$)**:
     - $c_{\mathrm{plat}}^2 = 0.01$: $2.2906 / \mathbf{2.1856} / 2.0725 / \mathbf{1.9816} / 1.9134\,M_\odot$ (soft, within $\le 0.0013\,M_\odot$ of the jump limit, matching the reviewers' test) and $2.2811 / \mathbf{2.1774} / 2.0659 / \mathbf{1.9761} / 1.9090\,M_\odot$ (stiff).
     - Zero-softening $c_{\mathrm{plat}}^2 = c_{s,L}^2$: $2.2877 / 2.1825 / 2.0682 / 1.9777 / 1.9097\,M_\odot$ (soft) and $2.2713 / 2.1661 / 2.0523 / 1.9613 / 1.8938\,M_\odot$ (stiff).
3. **Explicit globally $C^1$-continuous-$c_s^2$ witnesses (`build_c1_bb` in `verify.py`)**:
   - Constructed with closed-form analytic cosine ramps ($w_\varepsilon = 5.0\,\mathrm{MeV/fm}^3$), a cubic Hermite $\theta$-blend ($w_\theta = 0.03\text{--}0.05$), and a closed-form analytic cosine arc ($R_{c,w} = 0.20005$) joining $c_{s,L}^2 \to c_{\mathrm{plat}}^2 \to c_{s,\lim}^2 \to c_{s,\cos}^2(\theta)$ with **zero density jumps and zero sound-speed jumps anywhere including at $n_L = 1.1\,n_s$** ($\max|\Delta c_s^2|_{\mathrm{bnd}} \le 2.8 \times 10^{-16}$, $|dp/d\varepsilon - c_s^2| \le 5.0 \times 10^{-9}$), strict pointwise $\min d_c = 0.20005 > 0.20$ on both analytic and finite-difference derivatives, and $2\times$ finer TOV/tidal grid verification ($|\Delta M_{\mathrm{TOV}}| < 10^{-5}\,M_\odot$, $\Lambda_{1.4} \le \Lambda_{\lim}$):
     - **Result 3A (soft, $\Lambda_{1.4} \le 580$)**: $c_{s,\max}^2 = 0.508$ attains $M_{\mathrm{TOV}} = 2.0126\,M_\odot$ ($c_{\mathrm{plat}}^2 = 0.01$, $\Lambda_{1.4}=578.98$, $2\times$: $579.58$) / $2.0106\,M_\odot$ (no-dip $c_{s,L}^2$, $\Lambda_{1.4}=578.99$, $2\times$: $579.32$); $c_{s,\max}^2 = 0.521$ attains $2.0856\,M_\odot$ / $2.0836\,M_\odot$.
     - **Result 3B ($\Delta_{\mathrm{TOV}} = +0.00050 > 0$, $d_c \ge 0.20005$, $c_s^2 \le 1$)**: at $\Lambda_{1.4} \le 580$, attains $M_{\mathrm{TOV}} = 2.1800 / 2.1767\,M_\odot$ (soft, $c_{\mathrm{plat}}^2 = 0.01 / c_{s,L}^2$) and $2.1711 / 2.1600\,M_\odot$ (stiff); at $\Lambda_{1.4} \le 360$, attains $1.9757 / 1.9719\,M_\odot$ (soft) and $1.9691 / 1.9560\,M_\odot$ (stiff).

---

## Request 2: Withdrawing unproved $\Lambda_{1.4}$-constrained global extremality and reframing Results 2 & 3

**Reviewer request:**
> Please prove that your families are extremal under the $\Lambda_{1.4}$ limit, or describe the Theorem 2 and 3 bounds (including the exclusion of all subconformal equations of state) as numerical results for the families tested: the stated pressure majorization does not follow once the jump is tuned to $\Lambda_{1.4}$, since for example a $c_s^2 \le 1/3$ equation of state with its jump placed $3\,\mathrm{MeV/fm}^3$ above $p_L$ also reaches $\Lambda_{1.4} = 580$ and has higher pressure than $p_{\mathrm{relax}}$ just above $\varepsilon_L$ (its maximum mass is lower, so this breaks the proof step rather than the number).

**How addressed:**
1. **Explicit withdrawal of the invalid $\Lambda_{1.4}$-constrained pointwise pressure-majorization proof**:
   - In `SOLUTION.md` (Result 2, Derivation §2, Verification Suite 2), we explicitly distinguish between the **$\Lambda_{1.4}$-unconstrained** case (where pointwise pressure majorization $p(\varepsilon) \le p_{\max}(\varepsilon; 0)$ holds rigorously for all causal EoSs, e.g., unconstrained Branch I $2.0688 / 2.0778\,M_\odot$) and the **$\Lambda_{1.4}$-constrained** case, where pointwise majorization **fails**.
   - All claims of a *proved* global exclusion across arbitrary EoSs under $\Lambda_{1.4}$ (including the former claim "100% of causal subconformal EoSs ... are strictly ruled out" and the former "Theorem 2" / "Theorem 3" global extremality labels) are replaced by **numerical extrema over the explicitly defined EoS families tested** (Results 2 and 3), keeping only the analytic phase-plane identities (Result 1) as proved theorems and Result 4 as a constructive existence result.
2. **Direct reproduction of the reviewers' shifted-jump counterexample (`Suite 2C` in `verify.py`)**:
   - For soft $\chi$EFT, $c_s^2 \le 1/3$, $\Delta \ge \Delta_{\mathrm{floor}} = \sqrt{2}/10$, $\Lambda_{1.4} = 580.0$:
     - $\delta p = 0.0\,\mathrm{MeV/fm}^3$: $\Delta\varepsilon = 52.50$, $p(\varepsilon_L + 10) = 2.163\,\mathrm{MeV/fm}^3$, $R_{1.4} = 12.507\,\mathrm{km}$, $M_{\mathrm{TOV}} = 1.9627\,M_\odot$.
     - $\delta p = 1.0\,\mathrm{MeV/fm}^3$: $\Delta\varepsilon = 53.39$, $p(\varepsilon_L + 10) = 3.163\,\mathrm{MeV/fm}^3$, $R_{1.4} = 12.558\,\mathrm{km}$, $M_{\mathrm{TOV}} = 1.9598\,M_\odot$.
     - $\delta p = 3.0\,\mathrm{MeV/fm}^3$: $\Delta\varepsilon = 56.02$, $p(\varepsilon_L + 10) = 5.163\,\mathrm{MeV/fm}^3 > 2.163\,\mathrm{MeV/fm}^3$ (explicitly breaking pointwise pressure majorization), $R_{1.4} = 12.643\,\mathrm{km}$, $M_{\mathrm{TOV}} = 1.9515\,M_\odot < 1.9627\,M_\odot$.
     - $\delta p = 5.0\,\mathrm{MeV/fm}^3$: $\Delta\varepsilon = 59.74$, $p(\varepsilon_L + 10) = 5.496\,\mathrm{MeV/fm}^3$, $R_{1.4} = 12.709\,\mathrm{km}$, $M_{\mathrm{TOV}} = 1.9400\,M_\odot$.
3. **Expanded $\Lambda_{1.4}=580$-saturated adversarial stress tests (`Suite 2C` & `Suite 3B` in `verify.py`)**:
   - Multi-segment $\Lambda_{1.4} = 580$-saturated searches (soft $\chi$EFT): 18 trials for Branch I give $\max M_{\mathrm{TOV}} = 1.6575\,M_\odot < 1.6581\,M_\odot$; 15 trials for subconformal $c_s^2 \le 1/3$ give $\max M_{\mathrm{TOV}} = 1.9526\,M_\odot < 1.9627\,M_\odot$.
   - Non-Bang-Bang controls & shifted jumps for Result 3B ($\Delta \ge 0$, $d_c \ge 0.20$, $c_s^2 \le 1$, $\Lambda_{1.4} = 580$): constant $u = 0.0170 \implies 2.1037\,M_\odot$; reversed Bang-Bang ($\theta_{\mathrm{sw}} = 1.3822$) $\implies 1.9718\,M_\odot$; shifted-jump Bang-Bang ($\delta p = 3.0, 6.0\,\mathrm{MeV/fm}^3$) $\implies 2.1769, 2.1561\,M_\odot < 2.1865\,M_\odot$.

---

## Request 3: Fixing the Seidov latent-heat statements and $\Delta_{\mathrm{PT}}$ vs. $\Delta_{\min}$

**Reviewer request:**
> Please fix the latent-heat statements: the Seidov threshold ratio $\Delta\varepsilon/\varepsilon_{\mathrm{PT}} = 1 - \frac{3}{2}\Delta_{\mathrm{PT}}$ equals $1.00$ only at $\Delta_{\mathrm{PT}} = 0$ and is smaller for $\Delta_{\mathrm{PT}} > 0$, so a destabilizing transition at $\Delta \ge 0$ does not require a jump of $1.00\,\varepsilon_{\mathrm{PT}}$ (nor support the "$3\text{--}4$ times larger" comparison in general), and the $0.7785$ floor needs a proof that $\Delta$ at the transition is at most $0.1477$, which a bound on the minimum of $\Delta$ does not give.

**How addressed:**
1. **Withdrawn invalid general claims**:
   - Removed the previous invalid claims that (a) a destabilizing FOPT at $\Delta \ge 0$ requires $\Delta\varepsilon_{\mathrm{Seidov}} = 1.00\,\varepsilon_{\mathrm{PT}}$, (b) this is "$3\text{--}4\times$ larger" than Annala et al. (2020)'s heuristic $0.2\,\varepsilon$ in general, and (c) $\Delta_{\min} \le 0.1477$ unconditionally implies a $0.7785\,\varepsilon_{\mathrm{PT}}$ latent-heat floor.
2. **Exact Seidov dependence on $\Delta_{\mathrm{PT}}$ and $c_{\mathrm{post}}^2$ (`Suite 1` & `Suite 3C`)**:
   - Explicitly state in Result 1 and Derivation §1 that $\Delta\varepsilon_{\mathrm{Seidov}}/\varepsilon_{\mathrm{PT}} = \frac{1}{2} + \frac{3}{2}(p_{\mathrm{PT}}/\varepsilon_{\mathrm{PT}}) = 1 - \frac{3}{2}\Delta_{\mathrm{PT}}$ is strictly **decreasing** in $\Delta_{\mathrm{PT}}$: it equals $1.000$ **only at $\Delta_{\mathrm{PT}} = 0$**, is strictly smaller for $\Delta_{\mathrm{PT}} > 0$, and decreases toward $0.50$ as $p_{\mathrm{PT}}/\varepsilon_{\mathrm{PT}} \to 0$.
   - Added a full $(\Delta_{\mathrm{PT}}, c_{\mathrm{post}}^2)$ verification table in `verify.py` and `SOLUTION.md` (soft $\chi$EFT, $\Delta\varepsilon_L = 95\,\mathrm{MeV/fm}^3$, global `no-twin` searched up to $p_c = 15{,}000\,\mathrm{MeV/fm}^3$):
     - $\Delta_{\mathrm{PT}} = 0.0000 \implies \text{Seidov} = 1.0000$ ($391.0\,\mathrm{MeV/fm}^3$); nonlinear `loc` / `no-twin`: $0.952 / 0.823$ ($c_{\mathrm{post}}^2 = 1.0$) and $0.952 / 0.817$ ($c_{\mathrm{post}}^2 = 1/3$).
     - $\Delta_{\mathrm{PT}} = 0.0500 \implies \text{Seidov} = 0.9250$ ($336.4$); nonlinear: $0.894 / 0.860$ ($c_{\mathrm{post}}^2 = 1.0$) and $0.893 / 0.803$ ($c_{\mathrm{post}}^2 = 1/3$).
     - $\Delta_{\mathrm{PT}} = 0.1000 \implies \text{Seidov} = 0.8500$ ($289.0$); nonlinear: $0.831 / 1.277$ ($c_{\mathrm{post}}^2 = 1.0$) and $0.831 / 0.777$ ($c_{\mathrm{post}}^2 = 1/3$).
     - $\Delta_{\mathrm{PT}} = 0.1477 \implies \text{Seidov} = 0.7784$ ($249.1$); nonlinear: $0.770 / 2.079$ ($c_{\mathrm{post}}^2 = 1.0$) and $0.769 / 0.846$ ($c_{\mathrm{post}}^2 = 1/3$).
   - Relabeled the previous compactness scan ($\Delta\varepsilon_L = 95, 120, 150, 200\,\mathrm{MeV/fm}^3$, Seidov $= 391.0\text{--}548.5\,\mathrm{MeV/fm}^3$, nonlinear $0.952$ local / $0.822\text{--}0.823$ no-twin) explicitly as the **special case $\Delta_{\mathrm{PT}} = 0$**.
3. **Explicit monotonicity condition and counterexample to $\Delta_{\mathrm{PT}} \le \Delta_{\min}$ (`Suite 3C`)**:
   - Proved from $\Delta'(\varepsilon) = \frac{p}{\varepsilon}(1 - \gamma)$ that $\Delta_{\mathrm{PT}} = \Delta_{\min}$ requires the additional hypothesis that $\Delta(\varepsilon)$ does not increase via pre-PT softening ($\gamma < 1$) before $\varepsilon_{\mathrm{PT}}$.
   - Exhibited and verified an explicit causal counterexample in `verify.py` (soft $\chi$EFT, $\Delta\varepsilon_L = 95\,\mathrm{MeV/fm}^3$, $c_s^2 = 1$ up to $p_a = 80\,\mathrm{MeV/fm}^3$, then $c_s^2 = 0.05$): $\Lambda_{1.4} = 571.8 \le 580$, $M_{\mathrm{TOV}} = 2.1049\,M_\odot > 2.08\,M_\odot$, $\Delta_{\min} = 0.0985 < 0.1477$, yet $\Delta_{\mathrm{PT}}(p_{\mathrm{TOV}}) = 0.1856 > 0.1477$, reducing the Seidov ratio to $1 - \frac{3}{2}(0.1856) = 0.7217 < 0.7785$.

---

## Summary of Old vs. New Key Numbers & Additional Fixes

| Quantity | Previous Issue #12582 | Revised Submission | Notes |
| :--- | :--- | :--- | :--- |
| Branch I ($\Delta \ge 0.20$, $\Lambda_{1.4}=580$, soft/stiff) | $1.6580 / 1.6532\,M_\odot$ | $1.6581 / 1.6534\,M_\odot$ ($\Delta\varepsilon_L = 92.7 / 97.0$) | Tightened `xtol`; reframed as 1-jump family extremum + 18-trial adversarial ($1.6575$) |
| $\Delta_{\min}$ ($\Lambda_{1.4}=580$, $M\ge 2.08$, soft/stiff) | $\le 0.1477 / 0.1463$ | $\le 0.1476 / 0.1462$ | Tightened `de` tolerance; reframed as 1-jump family extremum |
| Subconformal chattering ($c_s^2\le 1/3$, $\Lambda_{1.4}=580$, soft/stiff) | $1.9627 / 1.9534\,M_\odot$ | $1.9627 / 1.9534\,M_\odot$ ($\Delta\varepsilon_L = 52.5 / 58.8$) | Reframed as family extremum; shifted-jump counterexample ($\delta p=3$: $p=5.163>2.163$, $M=1.9515$) + 15-trial adversarial ($1.9526$) |
| 3A sound-speed floor ($2.01 / 2.08\,M_\odot$, soft, $\Lambda_{1.4}=580$) | $0.5070 / 0.5195$ ("FOPT-free") | Jump limit: $0.5069 / 0.5195$ ($\Delta\varepsilon_L=73.3 / 74.3$); $c_{\mathrm{plat}}^2=0.01$: $0.5071 / 0.5195$; no-dip $c_{s,L}^2$: $0.5074 / 0.5200$; $C^1$ witnesses at $0.508 / 0.521$ ($2.0126 / 2.0106$ and $2.0856 / 2.0836\,M_\odot$) | Explicit $\Delta\varepsilon_L$ disclosed + jump-free & globally $C^1$-continuous witnesses verified (zero jump even at $n_L$) |
| 3B $\Delta \ge 0$ ceiling ($\Lambda_{1.4}=580$, soft/stiff) | $2.1874 / 2.1800\,M_\odot$ ("FOPT-free") | Jump limit: $2.1865 / 2.1791$ ($\Delta\varepsilon_L=93.4 / 97.7$); $c_{\mathrm{plat}}^2=0.01$: $2.1856 / 2.1774$; $C^1(0.01)$: $2.1800 / 2.1711$; $C^1(c_{s,L}^2)$: $2.1767 / 2.1600\,M_\odot$ | Self-consistently converged $(\Delta\varepsilon_L,\theta_{\mathrm{cut}})$ + explicit $\Delta\varepsilon_L$ + globally $C^1$-continuous witnesses ($\Delta_{\mathrm{TOV}} > 0$, $2\times$ grid checked) |
| 3B $\Delta \ge 0$ ceiling ($\Lambda_{1.4}=360$, soft/stiff) | $1.9828 / 1.9782\,M_\odot$ ("FOPT-free") | Jump limit: $1.9829 / 1.9780$ ($\Delta\varepsilon_L=149.4 / 153.9$); $c_{\mathrm{plat}}^2=0.01$: $1.9816 / 1.9761$; $C^1(0.01)$: $1.9757 / 1.9691$; $C^1(c_{s,L}^2)$: $1.9719 / 1.9560\,M_\odot$ | Explicit $\Delta\varepsilon_L$ + globally $C^1$-continuous witnesses strictly $\Lambda_{1.4} \le 360$ |
| 3C Seidov latent heat | Claimed $1.00\,\varepsilon_{\mathrm{PT}}$ at $\Delta \ge 0$, "$3\text{--}4\times$ larger", and $0.7785$ floor | Exact $1 - \frac{3}{2}\Delta_{\mathrm{PT}}$ across $\Delta_{\mathrm{PT}} \in \{0, 0.05, 0.10, 0.1477\}$ (full high-$p$ twin scan up to $15{,}000\,\mathrm{MeV/fm}^3$) + counterexample $\Delta_{\mathrm{PT}}=0.1856 \implies \text{Seidov}=0.7217$ | Withdrew invalid general $1.00$ / "$3\text{--}4\times$" / $0.7785$ claims; labeled $1.00$ strictly as $\Delta_{\mathrm{PT}} = 0$ |
| Result 4 smooth bypass | $M_{\mathrm{TOV}}=2.317$, $d_{c,\min}=0.2065$, $I_{\mathrm{pQCD}}=0.292,0.714,0.789$ (secant $c_{s,L}^2$) | Exact log-log $c_{s,L}^2$: $M_{\mathrm{TOV}}=2.319$, $d_{c,\min}=0.2065$, $I_{\mathrm{pQCD}}=0.292,0.715,0.790$; $10\,n_s$ excludes 10/10 at $X=1,2$ and 9/10 at $X=0.5$ | Exact boundary $c_{s,L}^2$ matching ($\le 2.8\times 10^{-4}$ offset) and honest $X$-resolved $10\,n_s$ summary |

**Additional literature & hygiene fixes verified against primary PDFs:**
- Corrected `Komoltsev et al. (2024, arXiv:2312.14127)` journal reference from *Phys. Rev. C 109, 065803* to **Phys. Rev. D 109, 094030 (2024)**.
- Corrected `Komoltsev (2024, arXiv:2404.05637)` journal reference from *Phys. Rev. D 110, 063012* to **Phys. Rev. D 110, L071502 (2024)**.
- Corrected `Gorda et al. (2023, arXiv:2303.02175)` equation references from *Eqs. 15–20* to **Sec. III Eqs. 12–17** (analytic $\mathrm{N^2LO} + \text{soft }\mathrm{N^3LO^*}$ pressure) and **Sec. V Eqs. 37–38** (general-$c_{s,\lim}^2$ integral bounds).
- Removed all citations not directly opened in this revision (including `arXiv:2610.01701`, which had a mismatched title in the automatic arXiv check on `#12582`), retaining strictly directly opened and verified sources in `## Sources` (adding Alford, Han, Prakash 2013 `arXiv:1302.4732` and Gorda et al. 2023 `arXiv:2212.10576`, both downloaded and read).
