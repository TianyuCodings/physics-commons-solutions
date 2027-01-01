# Summary of Revisions for PC-005760 (GitHub Issue #12941)

This document lists each numbered reviewer request from [GitHub issue #12941](https://github.com/OpenRSI-Foundation/physics-commons/issues/12941#issuecomment-8195667248) and records the exact mathematical, textual, and computational changes made in the revised [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py).

---

## Reviewer Request 1: Restrict $X_{\mathrm{ct}}$ dominance to the scanned catalogue & incorporate Taylor–Wang (`arXiv:1511.03209`, Sec. 3.2)

> *Reviewer request:* "1. Please restrict the statement that $X_{\mathrm{ct}}$ dominates the whole landscape for $0.250214 < \alpha \le 0.500013$ to the 31 fourfolds you scanned, or prove a bound covering all others: the fourfold with $(h^{1,1}, h^{3,1}) = (253, 299707)$ and $\chi = 1{,}799{,}808$ (Taylor and Wang, arXiv:1511.03209, Sec. 3.2) has $Q/h^{3,1} = 0.2502177$, so it still passes your TC-Hard cut for $\alpha$ between $0.250214$ and $0.2502177$, with roughly $10^{241{,}000}$ flux vacua by your formula compared with about $10^{194{,}000}$ for $X_{\mathrm{ct}}$."

### Changes made
1. **Explicitly added the Taylor–Wang (`1511.03209`, Sec. 3.2 & Table 1) left-spike $B_b$-bundle twist tower $W_1, \dots, W_{19}$ to the scanned catalogue (expanding from 31 to 50 fourfolds):**
   - For $j = 0, 1, \dots, 19$, we verify smooth toric $B_b$-bundle twists $t_j = (84 - j,\; 492 - 6j)$ reproducing 19 consecutive entries of Table 1 of Taylor–Wang (`1511.03209`), with exact smooth base $h^{1,1}(B_3^{(j)}) = 99 + j$, $\mathrm{rk}(G_{\mathrm{nH}}) = 152$, $(h^{1,1}, h^{2,1}, h^{3,1}) = (252 + j,\; 0,\; 303{,}148 - 3{,}441 j)$, $\chi = 1{,}820{,}448 - 20{,}640 j$, and $Q = 75{,}852 - 860 j$.
   - For $j = 0, 1, \dots, 11$, we further verify exact 5D reflexive 6-weight polytopes $w_j = (1, 1, 84-j, 516-6j, 1204-14j, 1806-21j)$ ($d_j = 3612 - 42j$) with exact Batyrev Hodge numbers and exact Braun–Watari splits $H_{\mathrm{mon}} = 1{,}213{,}142 - 13{,}770 j$, $V_{\mathrm{tor}} = 512$ ($j \ge 1$).
   - Specifically, the reviewer-cited fourfold **$W_1$ ($j = 1$)** has $(h^{1,1}, h^{2,1}, h^{3,1}) = (253, 0, 299{,}707)$, $\chi = 1{,}799{,}808$, $Q = 74{,}992$, $Q/h^{3,1} = 0.2502177126$, smooth base $h^{1,1}(B_3) = 100$, and exact Braun–Watari split $(h^{2,2}_H, h^{2,2}_V, h^{2,2}_{RM}) = (1{,}199{,}372,\; 512,\; 0)$.
     - Under the revised primary **ADD** dimension ($K_H = 2 + 2h^{3,1} + h^{2,2}_H = 1{,}798{,}788$): $N_{\mathrm{flux}}^{(H)}(W_1) = 10^{269{,}318.7}$ (and $K_{\mathrm{LP}} = 1{,}798{,}948 \to 10^{269{,}324.7}$), beating $X_{\mathrm{ct}}$ in M4+Poly ($10^{223{,}924.1}$), M4+Flops ($10^{246{,}722.5}$), M4+K2 ($10^{250{,}212.1}$), and M3+Poly ($10^{247{,}787.7}$), while trailing $X_{\mathrm{ct}}$ in M3+Flops ($10^{270{,}586.1}$).
     - Under the previous **fixed-slice** dimension ($d_H^+ = 2 + h^{2,2}_H = 1{,}199{,}374$): $N_{\mathrm{flux}}^{(H)}(W_1) = 10^{241{,}475.7}$ vs. $X_{\mathrm{ct}}$ ($10^{194{,}154.2}$ flux / $10^{194{,}239.2}$ +Poly), matching the reviewer's quoted $\sim 10^{241{,}000}$ vs. $\sim 10^{194{,}000}$.
2. **Exact TC-Hard left-spike cascade sliver $(0.2502144,\; \alpha_{\mathrm{spike}}^*]$:**
   - **Old claim:** $X_{\mathrm{ct}}$ dominates the entire Schöller–Skarke landscape for $0.250214 < \alpha_{\mathrm{TC}} \le 0.500013$.
   - **New result (restricted explicitly to the 50-fourfold scanned catalogue):** Under TC-Hard, the left-spike tower $W_1, \dots, W_{j_{\max}}$ ($h^{1,1}(B_3) = 100\dots 99+j_{\max}$) cascades through a narrow sliver above $\alpha_{\max}(\mathcal{M}_{\max}) = 0.2502144$ before $X_{\mathrm{ct}}$ takes over on $(\alpha_{\mathrm{spike}}^*,\; 0.500013]$:
     - **ADD primary:** M4+Poly: $W_1\dots W_{15}$ up to $\alpha_{\mathrm{spike}}^* = 0.2502733$; M4+Flops: $W_1\dots W_8$ up to $0.2502431$; M4+K2 & M3+Poly: $W_1\dots W_7$ up to $0.2502392$; M3+Flops: $0$ twists ($\alpha_{\mathrm{spike}}^* = 0.2502144$).
     - **Fixed-slice comparison:** M4+Poly: $W_1\dots W_{18}$ up to $0.2502881$; M4+Flops: $W_1\dots W_9$ up to $0.2502471$; M4+K2: $W_1\dots W_8$ up to $0.2502431$; M3+Poly: $W_1\dots W_5$ up to $0.2502317$.
   - Under **TC-Residual**, none of $W_1 \dots W_{19}$ ever dominate (since $\mathcal{M}_{\max}$ strictly dominates every $W_j$ for $\alpha_{\mathrm{TC}} < 860/3441 = 0.249927$, well past the $\mathcal{M}_{\max} \to X_{\mathrm{ct}}$ crossover $\alpha_* \le 0.0878$).
3. **Scope restriction & unconditional algebraic exclusion bounds:**
   - Every claim of $X_{\mathrm{ct}}$ dominance on $(\alpha_{\mathrm{spike}}^*,\; 0.500013]$ is now **explicitly restricted to the 50-fourfold scanned catalogue** (never overclaimed across all $532{,}600{,}483$ unscanned Schöller–Skarke Hodge triples or non-hypersurface CY4s).
   - We also prove and verify unconditional algebraic exclusion bounds covering **all** unscanned CY4s with small $h^{1,1}(X_4) \le H_{\mathrm{left}}$ (using $K_H \le b_4 = 46 + 4h^{1,1} + 6h^{3,1}$ and $N_{\mathrm{geom}} \le 2^{h^{1,1}}$): no CY4 with $h^{1,1} \le 275$ (resp. $1{,}000$; $5{,}000$) can beat $X_{\mathrm{ct}}$ in M4-ADD for $\alpha_{\mathrm{TC}} > 0.250284$ (resp. $0.251015$; $0.255117$) under Polytopes or $0.250258$ (resp. $0.250921$; $0.254663$) under Flops, and any unscanned competitor with $h^{3,1} > 151{,}700$ passing TC-Hard must have $h^{1,1} \ge 50{,}559$ at $\alpha_{\mathrm{TC}} = 1/3$ and $h^{1,1} \ge 113{,}768$ at $\alpha_{\mathrm{TC}} = 7/16$.

---

## Reviewer Request 2: Correct the high-$\alpha_{\mathrm{TC}}$ ridge claim, label the continuous $H_0$ envelope hypothetical, and disclose the 14 mirror placeholders

> *Reviewer request:* "2. Please correct the claim that the 91,000 to 92,000 ridge, realized by the $X_k$ family, persists up to $\alpha = 273.45$ (polytopes) or $5.60$ (flops), because your own `winner()` function gives $h^{1,1}(B_3) = 93{,}024$, $103{,}902$, $121{,}260$ and $136{,}410$ at $\alpha = 5.5$, $50$, $100$ and $150$ for polytopes and $181{,}819$ already at $5.5$ for flops; either exhibit geometries that fill the assumed envelope or label it hypothetical, and disclose that 14 mirror fourfolds in the scan use the placeholder $h^{1,1}(B_3) = 0.6\, h^{1,1}$."

### Changes made
1. **Corrected the discrete $X_k$ `winner(alpha)` trajectory and eliminated the prose/code contradiction:**
   - **Old claim:** The $91{,}000\text{--}92{,}000$ ridge, realized by the $X_k$ family, persists up to $\alpha_{\mathrm{TC}} = 273.45$ (Polytopes) or $5.60$ (Flops) under TC-Hard.
   - **Root cause identified and explained:** The explicit $X_k$ family ($k \mid 1806$) does **not** stay on the vertical line $h^{1,1}(X_4) = H_0 = 151{,}700$ ($h^{1,1}(B_3) \approx 91{,}000$); it curves **outward** in $h^{1,1}(B_3)$ from $90{,}959$ ($k=1$) to $181{,}819$ ($k=1806$). The previous prose conflated the upper bound along the hypothetical vertical line $h^{1,1}(X_4) = H_0$ with the actual discrete $X_k$ scan.
   - **New discrete result on the 50-fourfold catalogue (explicitly verified in `verify.py`):**
     - **TC-Hard, M4+Polytopes (both ADD and Fixed-slice):** The winner remains in $h^{1,1}(B_3) \in [90{,}959,\; 91{,}967]$ ($X_{\mathrm{ct}}, X_2, X_3, X_6, X_7, X_{14}, X_{21}$) **only up to $\alpha_{\mathrm{TC}} = 5.4510$**, after which it walks outward along the discrete $X_k$ boundary: $X_{42}$ ($93{,}024$) on $(5.4510, 10.6349]$, $X_{86}$ ($95{,}245$) on $(10.6349, 21.0]$, $X_{129}$ ($97{,}409$) on $(21.0, 31.0379]$, $X_{258}$ ($103{,}902$) on $(31.0379, 60.0994]$, $X_{301}$ ($106{,}135$) on $(60.0994, 69.0841]$, $X_{602}$ ($121{,}260$) on $(69.0841, 129.2143]$, $X_{903}$ ($136{,}410$) on $(129.2143, 181.3758]$, and $X_{1806}$ ($181{,}819$) on $(181.3758, 301]$. At $\alpha_{\mathrm{TC}} = 5.5, 50, 100, 150, 200$, `winner()` returns **$93{,}024,\; 103{,}902,\; 121{,}260,\; 136{,}410,\; 181{,}819$**.
     - **TC-Hard, M4+Flops (both ADD and Fixed-slice) and M4-ADD+K2:** The winner remains in $[90{,}959,\; 91{,}967]$ ($X_{\mathrm{ct}}\dots X_{21}$) **only up to $\alpha_{\mathrm{TC}} = 5.4510$**, jumping directly to **$X_{1806}$ ($h^{1,1}(B_3) = 181{,}819$)** for all $\alpha_{\mathrm{TC}} > 5.4510$ (already $181{,}819$ at $\alpha_{\mathrm{TC}} = 5.5$). In Fixed-slice M4+K2, the jump to $181{,}819$ occurs even earlier, at $\alpha_{\mathrm{TC}} = 3.7243$.
     - **TC-Residual, M4-ADD (discrete catalogue):** Polytopes transitions $X_{\mathrm{ct}} \to X_2$ at $0.3377$, exits $[90{,}959, 91{,}967]$ ($X_{21} \to X_{42}$, $93{,}024$) at $4.3878$, and reaches $X_{1806}$ ($181{,}819$) at $165.8629$; Flops jumps directly from $X_{21}$ ($91{,}967$) to $X_{1806}$ ($181{,}819$) at $3.1995$; K2 jumps from $X_{14}$ ($91{,}615$) to $X_{1806}$ ($181{,}819$) at $2.4882$. (Fixed-slice discrete TC-Residual crossings: $0.3487$, $4.5972$, $174.8177$ for Poly; $2.3140$ for Flops; $1.6910$ for K2.)
2. **Explicitly labeled the continuous $h^{1,1}(X_4) = H_0 = 151{,}700$ envelope as HYPOTHETICAL:**
   - Wherever the vertical-line TC-Hard saturation formula or the Sion minimax bound on $[0, H_0]^2$ is discussed, it is now explicitly labeled **hypothetical continuous upper-bound envelope** (noting that explicit CY4s filling the vertical line $h^{1,1}(X_4) = 151{,}700$ at small $h^{3,1}$ are not constructed here).
   - Updated hypothetical envelope crossings against $X_4^{\max h^{1,1}}$:
     - **ADD primary ($c=6$):** TC-Hard: $7.8927$ (Flops), $6.6439$ (K2), $6.3745$ (Ens III), $203.02$ (Polytopes); TC-Residual: $3.1362$ (Flops), $2.5464$ (K2), $2.4212$ (Ens III), $129.66$ (Polytopes, with non-monotonic re-entry above $296.23$ as $\Delta Q(X_4^{\max h^{1,1}}) \to 0$).
     - **Fixed-slice comparison ($c=4$):** TC-Hard: $5.5985$ (Flops), $4.7088$ (K2), $4.5180$ (Ens III), $273.45$ (Polytopes); TC-Residual: $2.2820$ (Flops), $1.8589$ (K2), $1.7696$ (Ens III), $194.69$ (Polytopes, re-entry $287.76$).
3. **Prominent disclosure and sensitivity proof for the 14 mirror placeholders:**
   - Explicitly disclosed in `SOLUTION.md` (Result, Which open part, Derivation, Verification) and `verify.py` stdout that 36 of the 50 scanned fourfolds ($16$ $X_k$, $\mathcal{M}_{\max}$, $19$ $W_j$) have explicitly constructed smooth bases, while the **14 intermediate mirror fourfolds $X_k^\vee$ ($k \in \{2, 3, 6, 7, 14, 21, 42, 43, 86, 129, 258, 301, 602, 903\}$)** use Wang's empirical placeholder $h^{1,1}(B_3) = \mathrm{round}(0.6\, h^{1,1})$ (`2001.07258`, Eq. (1.6)) and $N_{\mathrm{flp}} \approx 10^{0.253\, h^{1,1}(B_3)}$.
   - Added a rigorous worst-case sensitivity check in `verify.py`: even if all 14 $X_k^\vee$ are granted arbitrary $h^{1,1}(B_3) \in [1, h^{1,1}-1]$, all of $h^{2,2} - (H_{\mathrm{mon}} + V_{\mathrm{tor}})$ allocated to $H^{2,2}_H$, zero Lorentz/primitivity subtraction ($d_V = h^{2,2}_V$), and the full Ensemble III geometry upper bound $2^{h^{1,1}}$, every $X_k^\vee$ remains at least **$19{,}335.9$ orders of magnitude below the winner in ADD primary** and **$10{,}796.8$ orders below the winner in Fixed-slice** across all $\alpha_{\mathrm{TC}}$, flux models, and geometry measures.

---

## Reviewer Request 3: Revise the flux dimension to the Ashok–Denef–Douglas dimension $K_H = 2 + 2h^{3,1} + h^{2,2}_H$

> *Reviewer request:* "3. Please justify or revise the flux dimension $d_H = 2 + h^{2,2}_H$: the Ashok-Denef-Douglas count (for example arXiv:hep-th/0404116) uses the total number of flux components, with vacua spread over moduli space, which here suggests $2 + 2 h^{3,1} + h^{2,2}_H$; with that choice your code gives at $\alpha = 0$ in the all-flux plus flops case $10^{270{,}586}$ for $X_{\mathrm{ct}}$ against $10^{253{,}514}$ for $h^{1,1}(B_3) = 181{,}819$, so the regime where $181{,}819$ beats $X_{\mathrm{ct}}$ disappears, and the quoted magnitudes and thresholds change."

### Changes made
1. **Revised the primary flux-space dimension to the standard ADD / Denef / Braun–Watari / Watari convention:**
   - **Old primary convention:** $d_H^+ = 2 + h^{2,2}_H$ and $d_{\mathrm{LP}}^+ = d_H^+ + d_{V,\mathrm{Lor,prim}} + h^{2,2}_{RM}$ (positive-definite self-dual slice at a fixed point of complex-structure moduli space).
   - **New primary convention (ADD):** Following Denef–Douglas (`hep-th/0404116`, Sec. 3, Eqs. (3.1)–(3.5), where the scaling $\delta^{2m}(DW) \sim \alpha^{+m}$ and $|\det D^2 W| \sim \alpha^{-m}$ cancel identically upon integrating over moduli space), Denef (`0803.1194`, Sec. 5.2–5.3), Braun–Watari (`1408.6167`, Sec. 2), and Watari (`1506.08433`, Sec. 2, Eq. (2.4)):
     $$K_H \equiv K_0 = \dim_{\mathbb{R}} H^4_H(X_4; \mathbb{R}) = 2 + 2h^{3,1}(X_4) + h^{2,2}_H(X_4),$$
     $$K_{\mathrm{LP}} = K_H + d_{V,\mathrm{Lor,prim}} + h^{2,2}_{RM} = b_4(X_4) - 2h^{1,1}(B_3) - \mathrm{rk}(G).$$
   - Retained the previous fixed-Hodge-structure positive-definite slice ($d_H^+, d_{\mathrm{LP}}^+$) transparently side-by-side in tables and `verify.py` (noting the indefinite-signature caveat of applying Mazo–Odlyzko to $K_H$, cf. Denef `0803.1194` §5.3 and Taylor–Wang `1511.03209` §3.1).
2. **Updated all magnitudes, qualitative $\alpha_{\mathrm{TC}} = 0$ conclusions, and thresholds (Old Fixed-slice vs. New ADD primary):**

| Quantity | Old (Fixed-slice $d_H^+, d_{\mathrm{LP}}^+$) | New Primary (ADD $K_H, K_{\mathrm{LP}}$) |
|---|---:|---:|
| $\mathcal{M}_{\max}$ ($h^{1,1}(B_3)=99$): M4 / M3 ($\alpha=0$) | $10^{244{,}245.8}$ / $10^{244{,}254.6}$ | **$10^{272{,}408.1}$** / **$10^{272{,}413.9}$** |
| $W_1$ ($h^{1,1}(B_3)=100$): M4 / M3 ($\alpha=0$) | *(omitted; $10^{241{,}475.7}$ / $10^{241{,}484.9}$)* | **$10^{269{,}318.7}$** / **$10^{269{,}324.7}$** |
| $X_{\mathrm{ct}}$ ($h^{1,1}(B_3)=90{,}959$): M4 flux / +Flops / +K2 | $10^{194{,}154.2}$ / $10^{217{,}037.7}$ / $10^{220{,}527.3}$ | **$10^{223{,}839.1}$** / **$10^{246{,}722.5}$** / **$10^{250{,}212.1}$** |
| $X_{\mathrm{ct}}$ ($h^{1,1}(B_3)=90{,}959$): M3 flux / +Flops / +K2 | $10^{228{,}469.1}$ / $10^{251{,}352.5}$ / $10^{254{,}842.1}$ | **$10^{247{,}702.7}$** / **$10^{270{,}586.1}$** / **$10^{274{,}075.7}$** |
| $X_4^{\max h^{1,1}}$ ($181{,}819$): M4 flux / +Flops / +K2 | $10^{933.6}$ / $10^{46{,}700.5}$ / $10^{53{,}664.3}$ | **$10^{1{,}716.9}$** / **$10^{47{,}483.8}$** / **$10^{54{,}447.6}$** |
| $X_4^{\max h^{1,1}}$ ($181{,}819$): M3 flux / +Flops / +K2 | $10^{207{,}696.9}$ / $10^{253{,}463.8}$ / $10^{260{,}427.6}$ | **$10^{207{,}747.6}$** / **$10^{253{,}514.5}$** / **$10^{260{,}478.3}$** |
| Horizontal collapse at $X_4^{\max h^{1,1}}$ vs. $b_4/2$ (vs. $b_4$) | $193{,}251.5$ orders | **$192{,}468.2$ orders** (**$242{,}587.2$** vs. $b_4$) |
| $\alpha_{\mathrm{TC}} = 0$ M3 + Flops winner | $181{,}819$ ($10^{253{,}464}$) $> X_{\mathrm{ct}}$ $> \mathcal{M}_{\max}$ | **$\mathcal{M}_{\max}$ ($99$, $10^{272{,}414}$) $> X_{\mathrm{ct}}$ ($10^{270{,}586}$) $> 181{,}819$ ($10^{253{,}514}$)** |
| $\alpha_{\mathrm{TC}} = 0$ M3 + K2 / Ens III winner | $181{,}819$ for $\eta_V > 0.8898$ / $0.8737$ | **$X_{\mathrm{ct}}$ ($90{,}959$) for $\eta_V > 0.9180$ (K2) / $0.8738$ (Ens III); $181{,}819$ NEVER wins** |
| Sion minimax corner $\alpha_{\mathrm{corner}}$ (hypothetical $H_0$ env.) | $0.315118$ ($c = 4$) | **$0.308542$** ($c = 6$) |
| TC-Residual M4 ($\mathcal{M}_{\max} \to X_{\mathrm{ct}}$): Poly / Flops / K2 | $0.098709$ / $0.056345$ / $0.049477$ | **$0.087781$** / **$0.048316$** / **$0.041993$** |
| TC-Residual M3 + Poly: $\mathcal{M}_{\max}\to X_{\mathrm{ct}}$ / $X_{\mathrm{ct}}\to X_{1806}$ | $0.039283$ / $0.064137$ | **$0.051081$** / **$0.107426$** |
| TC-Residual M3 + Flops / K2: $\mathcal{M}_{\max}\to X_{\mathrm{ct}}\to X_{1806}$ | $X_{1806}$ for all $\alpha \ge 0$ | **Flops: $0.003971$ / $0.047156$; K2: $X_{\mathrm{ct}} \to X_{1806}$ at $0.037714$** |
| Discrete M4 TC-Res $X_k \to X_{1806}$: Flops / K2 / Poly | $2.3140$ / $1.6910$ / $174.82$ | **$3.1995$** / **$2.4882$** / **$165.86$** |
| Hypothetical $H_0$ env. $\to X_{1806}$ (TC-Hard): Flop/K2/E3/Poly | $5.5985$ / $4.7088$ / $4.5180$ / $273.45$ | **$7.8927$** / **$6.6439$** / **$6.3745$** / **$203.02$** |
| Hypothetical $H_0$ env. $\to X_{1806}$ (TC-Res): Flop/K2/E3/Poly | $2.2820$ / $1.8589$ / $1.7696$ / $194.69$ | **$3.1362$** / **$2.5464$** / **$2.4212$** / **$129.66$** |

- Crucially, **under the primary ADD convention, the $\alpha_{\mathrm{TC}} = 0$ regime where $h^{1,1}(B_3) = 181{,}819$ beats $X_{\mathrm{ct}}$ disappears completely across every geometry measure** (Polytopes, Wang Flops, K2 Trees, Ensemble III, and even without the primitivity subtraction $-\mathrm{rk}(G)$).

---

## Additional Verification & Citation Hygiene Corrections
- Verified all 20 cited arXiv papers directly from their downloaded source files and arXiv metadata: corrected author initials in `2511.20458` (S. Vander Ploeg Fallon, Y. Zhu), `2509.13252` (Y. Yu), and `2606.14575` (S. Vander Ploeg Fallon); corrected JHEP issue/article numbers for `2001.07258` (`JHEP 05 (2020) 043`) and `2112.00013` (`JHEP 01 (2022) 138`); removed unverified journal citations from `2211.05128`, `2304.06751`, and `2311.09295` (citing verified arXiv IDs and years only); and refined the characterization of `2211.05128` (Lüst–Wiesner) to match its text accurately.
- Updated `Comparison with known results` item 4 to note GitHub issue `#12941` and this revision.
