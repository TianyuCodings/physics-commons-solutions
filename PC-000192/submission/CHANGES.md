# Revision Log for PC-000192 (Issue #11523)

This revision completely addresses all three reviewer requests from issue `#11523` (`<!-- pc-intake:revision-1 -->`). All updated calculations, fits, tables, and assertions are reproduced by `/workspace/submission/PC-000192/verify.py` (SHA-256 `c5b9a4b7da3856003bda133be4b3d99d4aa045f6b4de6b63852f851247e29c30`, exiting `0` in `84.15 s` with `python3 -W error`).

---

## Response to Reviewer Point 1
> *"1. Please correct the reported 41% post-EMD drop of the Pb saturation scale: it is obtained from eta*Omega = 1/2, which drops the 1/eta of the amplitude (1/eta){1-[1-eta*T*sigma/2]^A} that you actually fit, and using the fitted amplitude with your stated threshold N = 1-exp(-1/2) reverses the sign (about +14% at b=0 and +17% b-averaged at x = 1e-4), so the claimed upward bias in earlier extractions should be revised, as should the rcBK proton 'thickness-averaged' values, which are actually b=0 values."*

### Changes Made
1. **Corrected `get_Qs2_ipsat` in `verify.py` to evaluate the actual fitted amplitude $N_A^{(\eta)}$**:
   - **Previous (buggy)**: `N_F = 1.0 - np.clip(1.0 - 0.5 * eta * T * sdip, 0.0, 1.0)**A` dropped the $1/\eta$ factor, solving $\eta\Omega_A = 1/2$ and reporting a spurious post-EMD drop of `-41.0%` at $b=0$ ($1.8847 \to 1.1116\,\mathrm{GeV}^2$) and `-41.2%` $b$-averaged ($1.0134 \to 0.5961\,\mathrm{GeV}^2$) at $x = 10^{-4}$.
   - **Revised (corrected)**: `N_F = np.minimum(1.0, (1.0 - np.clip(1.0 - 0.5 * eta * T * sdip, 0.0, 1.0)**A) / eta)` uses the exact fitted amplitude with threshold $N_F(\sqrt{2}/Q_{s,F}) = 1 - e^{-1/2}$. Because $\partial N_A^{(\eta)}/\partial \eta < 0$, lowering $\eta$ from $\eta_{\mathrm{pre}} = 1.063$ to $\eta_{\mathrm{post}} = 0.750$ increases $N_A^{(\eta)}(r)$ and reverses the sign of the shift:
     - **$b=0$ ($x = 10^{-2}, 10^{-3}, 10^{-4}, 10^{-5}$)**: Pre `[0.5948, 0.9621, 1.6723, 3.3000]` $\to$ Post `[0.6546, 1.0761, 1.9096, 3.8350]` $\mathrm{GeV}^2$ — **`+14.2%` at $x = 10^{-4}$** (vs. GM $\eta=1$: `1.7205`).
     - **$b$-averaged ($x = 10^{-2}, 10^{-3}, 10^{-4}, 10^{-5}$)**: Pre `[0.3769, 0.5679, 0.8927, 1.5764]` $\to$ Post `[0.4236, 0.6493, 1.0467, 1.9086]` $\mathrm{GeV}^2$ — **`+17.3%` at $x = 10^{-4}$** (vs. GM $\eta=1$: `0.9237`).
   - Added an independent **unitarity-preserving opacity-rescaling cross-check** $N_A^{(c)} = 1 - [1 - \frac{c}{2} T_A \sigma_{\mathrm{dip}}^p]^A$ ($c_{\mathrm{pre}} = 1.011 \pm 0.028 \to c_{\mathrm{post}} = 1.068 \pm 0.031$, $\chi^2_{\mathrm{post}} = 0.51/5$), which confirms the same **positive** shift at $x = 10^{-4}$: **`+8.5%` at $b=0$** ($1.7502 \to 1.8997\,\mathrm{GeV}^2$) and **`+8.7%` $b$-averaged** ($0.9399 \to 1.0216\,\mathrm{GeV}^2$).
   - **Revised bias claim**: Removed all claims of a `-41%` drop and of an "upward bias in earlier extractions" throughout `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`). Replaced with the true finding that pre-EMD data slightly *underestimated* $Q_{s,\mathrm{Pb}}^2$ relative to post-EMD data under $N = 1 - e^{-1/2}$ (by $\sim 8\text{--}15\%$), while remaining within $\sim 11\text{--}13\%$ of zero-parameter Glauber–Mueller ($\eta=c=1$).
2. **Corrected `rcBK` proton `$b=0$` vs. thickness-averaged labeling everywhere**:
   - **Previous (buggy)**: `get_Qs2_bk` ignored `b_mode` for `target == "p"`, copying the $b=0$/uniform-disk proton values (`0.3797`, `0.5331` $\mathrm{GeV}^2$) into the `1e-3(avg)` and `1e-4(avg)` columns of Table 5B, into the proton thickness-averaged ranges (`0.192--0.380`, `0.257--0.533`), into `Pb/p(avg) = 1.64`, and into `x_sat(p, f/avg) = [<1.0e-6 .. 4.63e-06]`.
   - **Revised (corrected)**: `get_Qs2_bk(x, "p", b_mode="avg")` now returns `NaN` with an explicit assertion (`N/A(b0)` in Table 5B). Proton thickness-averaged values (`0.1920`, `0.2573` $\mathrm{GeV}^2$; $x_{\mathrm{sat}} < 1.0\times 10^{-6}$ fund., $3.19\times 10^{-5}$ adj.) are reported exclusively for Framework A (`IP-Sat`, where a Gaussian $T_p(b)$ is defined). Framework B (`rcBK`) proton values (`0.3178, 0.3797, 0.5331, 0.8424` $\mathrm{GeV}^2$) are explicitly labeled **$b=0$ / uniform-disk only**, and `rcBK` Pb/p ratios are reported at matched $b=0$ (`2.38, 2.40, 2.36, 2.28` at $x=10^{-2}\text{--}10^{-5}$).

---

## Response to Reviewer Point 2
> *"2. Please state the CMS Upsilon(1S) comparison for S(|y|<1) as well as for R_g: against your post-EMD value 0.275 +/- 0.071, the predictions 0.551 (rcBK) and 0.897 (IP-Sat) differ by about 3.9 and 8.8 sigma (experimental errors only), so the text should not suggest that rcBK nearly reconciles the data, and it should say that the rcBK fit ends at the upper limit C^2 = 20 with chi^2/N = 1.73."*

### Changes Made
1. **Prominent side-by-side comparison on BOTH $S_\Upsilon(|y|<1)$ and $R_g^{\mathrm{Pb}}(|y|<0.2)$**:
   - Explicitly stated in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`: against the post-EMD CMS value **$S_\Upsilon(|y|<1) = 0.275 \pm 0.071$** (experimental uncertainties only, excluding IA baseline uncertainty):
     - **`rcBK` MV$^\gamma$ ($C^2=20$)**: predicts $S_\Upsilon(W=217.9) = 0.5509$ (flux-averaged $|y|<1$: $0.5482$) — **`+3.9 sigma`** tension (`+3.91 sigma` exact, `+3.87 sigma` flux-averaged).
     - **`IP-Sat`**: predicts $S_\Upsilon(W=217.9) = 0.8971$ (flux-averaged $|y|<1$: $0.8970$) — **`+8.8 sigma`** tension (`+8.81 sigma` exact, `+8.80 sigma` flux-averaged).
   - Also reported forward-bin $1.0 < |y| < 2.4$ ($S_\Upsilon^{\mathrm{post}} = 0.348 \pm 0.118$ vs. $0.5798$ [`+1.96 sigma`] in `rcBK` and $0.9019$ [`+4.68 sigma`] in `IP-Sat`) alongside $R_g^{\mathrm{Pb}}(|y|<0.2) = 0.577 \pm 0.128$ (`+1.29 sigma` for `rcBK` $0.7422$, `+2.89 sigma` for `IP-Sat` $0.9472$), explaining why the narrower $|y|<0.2$ $R_g$ bin shows a smaller pull than $S_\Upsilon(|y|<1)$.
   - **Removed all language suggesting `rcBK` "closely approaches" or "nearly reconciles" CMS $\Upsilon(1S)$**: clearly stated that **neither LO dipole framework reconciles the CMS $\Upsilon(1S)$ suppression**.
2. **Explicit disclosure of the active `rcBK` fit upper bound $C^2 = 20$ and $\chi^2/N = 1.73$**:
   - Explicitly stated in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results` (and asserted in `verify.py`) that the 473-point `rcBK` MV$^\gamma$ fit **terminates at the imposed upper limit $C^2 = 20.00$ with $\chi^2/N = 818.1/473 = 1.730$**.
   - Added a sensitivity check in `verify.py` relaxing the bound to $C^2 \le 100$: the fit still runs to the upper boundary $C^2 = 100.00$ ($\chi^2/N = 630.0/473 = 1.332$) and still gives $S_\Upsilon = 0.5275$ (`+3.58 sigma` tension with $0.275 \pm 0.071$).

---

## Response to Reviewer Point 3
> *"3. Please narrow the headline claim of a multi-observable determination of Q_s(x,A) and of nonlinear evolution: the Q_s tables are proton fits extended to nuclei with Glauber modelling, the nuclear test fits one parameter to six J/psi points, the baselines excluded at about 12 sigma contain no nuclear shadowing, and in your IP-Sat framework a one-parameter constant linear shadowing describes the post-EMD points as well as the zero-parameter saturation model (chi^2 4.95 vs 5.27)."*

### Changes Made
1. **Narrowed the headline claim throughout `SOLUTION.md` and `verify.py`**:
   - Replaced all claims of a "unified, multi-observable quantitative determination of $Q_s^2(x, A)$ and of nonlinear QCD evolution" with an accurate narrowed scope: a calibrated EMD hadron-veto analysis of 2026 LHC UPCs, pre- vs. post-EMD nuclear dipole consistency tests, and **proton-fit Glauber-extrapolated** $Q_s^2(x, A)$ reference tables.
2. **Explicitly stated all four methodological boundaries prominently in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`**:
   - **Glauber extrapolation**: Tables 5A and 5B across $A = 16\text{--}208$ are HERA+$\gamma p$ proton dipole fits extended to nuclei via Woods–Saxon optical Glauber modeling (zero nuclear data fitted into those tables).
   - **Six-point nuclear fit**: The nuclear parameter test fits **one nuclear parameter** ($\eta$, $c$, or constant shadowing $S_0$) to **six** matched ALICE 2023 + ATLAS 2025 Pb–Pb coherent $J/\psi$ points (with ALICE 2026, CMS 2026 $\Upsilon(1S)$, and STAR di-$\pi^0$ evaluated as zero-parameter cross-checks).
   - **Unshadowed baselines**: Explicitly labeled the baselines excluded at $\sim 12.0\sigma$ ($H_0$ `IP-NonSat`, $\Delta\chi^2 = +143.57$) and $8.9\sigma$ ($H_0'$ `IP-Sat` IA, $\Delta\chi^2 = +79.01$; `rcBK` $H_0$, $\Delta\chi^2 = +214.59$) as **unshadowed baselines containing no nuclear shadowing**, establishing nuclear suppression only — not uniquely nonlinear saturation.
   - **Equivalence of constant linear shadowing and zero-parameter saturation**: Highlighted prominently that on the 6 post-EMD $J/\psi$ points in our `IP-Sat` framework, 1-parameter constant linear nuclear shadowing **$H_1$ ($S_0 = 0.802$, $\chi^2 = 4.95/5$, $p=0.422$, $\mathrm{BIC}=6.74$)** (and $H_1'$ on `IP-Sat` IA: $S_0' = 0.841$, $\chi^2 = 4.50/5$, $p=0.479$) describes the data **as well as zero-parameter `IP-Sat` Glauber–Mueller saturation $H_{2a}$ ($\chi^2 = 5.27/6$, $p=0.509$, $\mathrm{BIC}=5.27$)**. Also added the blind test of $H_1$ and $H_1'$ on the 6 unseen ALICE 2026 forward $J/\psi$ bins, finding **$\chi^2 = 6.18/6$ ($H_1$) and $6.20/6$ ($H_1'$)** — matching or outperforming blind `IP-Sat` ($\eta_{\mathrm{post}} = 0.750$: $7.59/6$; $\eta = 1$: $16.82/6$).
