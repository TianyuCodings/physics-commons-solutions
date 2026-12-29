# Changes Made in Response to Reviewers' Comments on Issue #11666

Every numbered reviewer request on Physics Commons Issue `#11666` (`pc-intake:revision-1`) has been addressed in full in `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1

> *1. You note the fluctuations in Derivation section 3, but please also state next to the 5.24e8 s headline, in the Result section and comparison table, that the expected gain over Super-K alone is only about 6% in rate (5.34e8 to 5.50e8 s), and that without Fréjus, Kamiokande and IMB the observed bound is about 4.73e8 s (versus 4.60e8 s for Super-K treated the same way), so most of the quoted 30% gain comes from Fréjus and Kamiokande seeing zero events where 2.5 and 0.9 background events were expected.*

### How Addressed
- **`SOLUTION.md` — `## Result` (Item 1, directly next to the $5.24 \times 10^8\,\mathrm{s}$ headline):**
  - Added an explicit **Critical expected vs. observed caveat** immediately following the $\tau_{n\bar n} > 5.24 \times 10^8\,\mathrm{s}$ display equation stating verbatim that:
    1. On the true-background Asimov dataset ($b_{\mathrm{Fr\acute{e}jus}} = 2.5$, $b_{\mathrm{Kamiokande}} = 0.9$), the expected gain over Super-K alone is only **$+6.4\%$ in transition rate** (**$5.34 \times 10^8\,\mathrm{s} \to 5.50 \times 10^8\,\mathrm{s}$**, exact $5.336 \to 5.504 \times 10^8\,\mathrm{s}$ under $\Sigma_R^{\mathrm{full}}$; $+6.2\%$, $5.433 \to 5.600 \times 10^8\,\mathrm{s}$ at fixed $R$).
    2. Without Fréjus, Kamiokande, and IMB (Super-K + SNO + Soudan 2 + ILL + MicroBooNE), the observed bound under the same $20\%$ $\Sigma_R^{\mathrm{full}}$ treatment is **$4.73 \times 10^8\,\mathrm{s}$** ($4.729 \times 10^8\,\mathrm{s}$, $+5.8\%$ in rate) versus **$4.60 \times 10^8\,\mathrm{s}$** ($4.598 \times 10^8\,\mathrm{s}$) for Super-K treated identically (and $4.816$ vs. $4.691 \times 10^8\,\mathrm{s}$ [$+5.4\%$] at fixed $R$; $4.723$ vs. $4.609 \times 10^8\,\mathrm{s}$ [$+5.0\%$] under Bayesian log-normal flat-$\Gamma_{\mathrm{free}}$; Toy-MC verified at $p_{\mathrm{FC}}=0.092$, $\mathrm{CL}_b=0.591$, $\mathrm{CL}_s=0.085$).
    3. Consequently, most of the quoted $\sim 30\%$ observed rate gain ($+29.9\%$ at $20\%$ $R$) comes from downward background fluctuations in Fréjus ($0$ observed vs. $2.5$ expected background, $P(0\mid 2.5) = 8.2\%$) and Kamiokande ($0$ observed vs. $0.9$ expected background, $P(0\mid 0.9) = 40.7\%$; joint $3.3\%$), which alone pull Super-K from $4.60 \to 5.13 \times 10^8\,\mathrm{s}$ ($+24.5\%$ in rate) despite contributing only $+1.3\%$ in expected Asimov rate ($5.468 \to 5.504 \times 10^8\,\mathrm{s}$).
  - Also added the corresponding without-Fréjus/Kamiokande/IMB jointly profiled UV scale bounds in `## Result` Item 4 ($\Lambda_2 > 994\,\mathrm{TeV}$ without Fréjus/Kamiokande/IMB vs. $989\,\mathrm{TeV}$ for SK alone and $1015\,\mathrm{TeV}$ globally), making clear that crossing $1\,\mathrm{PeV}$ in observed data is likewise driven by those zero-event observations.
- **`SOLUTION.md` — `## Comparison with known results`:**
  - Updated the headline row for $\tau_{n\bar n}$ (Rolke B/UB, $\Sigma_R^{\mathrm{full}}$) to state the $+6.4\%$ expected Asimov gain ($5.34 \to 5.50 \times 10^8\,\mathrm{s}$), the without-Fréjus/Kamiokande/IMB observed bound ($4.73$ vs. $4.60 \times 10^8\,\mathrm{s}$, $+5.8\%$), and the dominant role of Fréjus ($0/2.5$) and Kamiokande ($0/0.9$) directly alongside the $5.24 \times 10^8\,\mathrm{s}$ figure.
  - Added a dedicated row for **Expected (Asimov) sensitivity**, and included without-Fréjus/Kamiokande/IMB (`No-F/K/I`) figures in the fixed-$R$, Toy-MC, Bayesian, and UV-scale rows.
  - Updated the "Earlier Physics Commons Submissions" note to document Issue `#11666`.
- **`verify.py` (Section 3 & Section 4):**
  - Added explicit computation, stdout reporting, and assertions for:
    - `Without Frejus, Kamiokande, IMB`: `4.729e8 s` (`+5.8%`) at 20% $R$, `4.816e8 s` (`+5.4%`) at fixed $R$, `4.723e8 s` (`+5.0%`) Bayes-LN, plus `keep IMB = 4.729e8 s` check;
    - `SK + SNO + Soudan2`: `4.653e8 s` (`+2.4%`);
    - `SK + Frejus + Kamiokande only`: `5.131e8 s` (`+24.5%`);
    - Zero-event Poisson probabilities: Fréjus $P(0\mid 2.5)=8.2\%$, Kamiokande $P(0\mid 0.9)=40.7\%$, joint $3.3\%$;
    - True-background Asimov sensitivity with and without Fréjus/Kamiokande: SK `5.336e8 s` $\to$ No-F/K `5.468e8 s` (`+5.0%`) $\to$ Global `5.504e8 s` (`+6.4%`, F/K marginal `+1.3%`);
    - 1000-toy frequentist profile-construction Toy-MC check for No-F/K/I at `4.73e8 s` (`p_FC=0.092, CL_b=0.591, CL_s=0.085`);
    - Jointly profiled UV scales for No-F/K/I (`690.3, 994.0, 784.0, 34.7, 362.0 TeV` for $Q_1, Q_2, Q_3, Q_5^{\mathcal{P}}, M_{\mathrm{AFW1}}$).

### Old vs. New Summary (Point 1)
| Metric | Previous Submission (#11666) | Revised Submission |
|---|---|---|
| Headline in `## Result` & Comparison Table | Quoted $5.24 \times 10^8\,\mathrm{s}$ ($+29.9\%$ rate gain) without expected gain or No-F/K/I subset nearby | Quotes $5.24 \times 10^8\,\mathrm{s}$ **immediately alongside** $+6.4\%$ expected Asimov gain ($5.34 \to 5.50 \times 10^8\,\mathrm{s}$), No-F/K/I observed $4.73$ vs. $4.60 \times 10^8\,\mathrm{s}$ ($+5.8\%$), and Fréjus ($0/2.5$) + Kamiokande ($0/0.9$) attribution |
| Jointly profiled $\Lambda_2$ ($Q_2$) | Quoted $1015\,\mathrm{TeV}$ vs. SK $989\,\mathrm{TeV}$ only | Quotes $1015\,\mathrm{TeV}$ globally, **$994\,\mathrm{TeV}$ without Fréjus/Kamiokande/IMB**, and $989\,\mathrm{TeV}$ for SK alone |

---

## Reviewer Request 2

> *2. Please withdraw or redo the oxygen blind-spot fallback (2.89e8 s, 3.4 times above ILL): it suppresses only oxygen-16 while iron-56 and argon-40 keep full sensitivity, but the in-medium operator cancellation you cite (arXiv:2511.01829) is not shown to be specific to oxygen, so either apply the suppression to all affected bound-neutron targets or justify why the others are unaffected.*

### How Addressed
- **Full withdrawal of the $^{16}\mathrm{O}$-only blind-spot fallback:**
  - Directly re-read `arXiv:2511.01829` (Barrow et al. 2025) in full and confirmed that neither its in-medium operator reweighting/interference mechanism (Secs. I–II, Eqs. 4–10, modeling generic nuclear matter) nor its non-local two-step $n\to n'\to\bar n$ detuning (Eqs. 11–16) is specific to $^{16}\mathrm{O}$ or exempts $^{56}\mathrm{Fe}$ or $^{40}\mathrm{Ar}$.
  - Completely **withdrew** the previous submission's $^{16}\mathrm{O}$-only blind-spot claim ($F_{\mathrm{O}} = 0 \implies \tau_{n\bar n} > 2.89\times 10^8\,\mathrm{s}$, $3.4\times$ above ILL; $F_{\mathrm{O}} = 0.5 \implies 4.02\times 10^8\,\mathrm{s}$) from `## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`, and `verify.py`.
- **Quantitative proof from our Sternheimer wavefunctions why $^{56}\mathrm{Fe}$ and $^{40}\mathrm{Ar}$ cannot remain at full sensitivity:**
  - Added direct evaluation in `verify.py` (Section 1 & Section 3g Case III) of the nuclear core densities sampled by our Sternheimer solutions:
    - Annihilation-weighted $\langle\rho_{\mathrm{core}}\rangle_{\mathrm{annih}}(^{16}\mathrm{O}_{\mathrm{TI}}, {}^{40}\mathrm{Ar}_{\mathrm{SM}}, {}^{56}\mathrm{Fe}_{\mathrm{SM}}) = (0.0815, 0.0845, 0.0913)\,\mathrm{fm}^{-3}$ (ratios $1.000 : 1.037 : 1.120$, due to surface-peaked $\bar n$ absorption),
    - Wavefunction-averaged $\langle\rho_{\mathrm{core}}\rangle_u = (0.0842, 0.0997, 0.1096)\,\mathrm{fm}^{-3}$ (ratios $1.000 : 1.184 : 1.302$).
  - Proved algebraically that under any smooth linear-response nuclear-medium dressing $F_i^{\mathrm{nuc}}(A) = 1 + \delta_i\,\eta_A$ ($\eta_A \propto \langle\rho\rangle_A$), tuning an exact cancellation at $^{16}\mathrm{O}$ ($\delta m_{\mathrm{eff}}(^{16}\mathrm{O}) = 0$) forces $F_{\mathrm{med}}(A) = (1 - \eta_A/\eta_{\mathrm{O}})^2$, which suppresses $^{56}\mathrm{Fe}$ to $F_{\mathrm{Fe}} = 0.0145$ (annihilation-weighted; $0.0911$ wavefunction-averaged) and $^{40}\mathrm{Ar}$ to $F_{\mathrm{Ar}} = 0.0013$ ($0.0337$ wavefunction-averaged)—eliminating $>90\%\text{--}98.5\%$ of their annihilation rate and collapsing the bound to $1.20\text{--}1.69\times 10^8\,\mathrm{s}$ rather than $2.89\times 10^8\,\mathrm{s}$.
- **Target-consistent replacement in `SOLUTION.md` and `verify.py` (Section 3g Cases I & II):**
  - **Case I — Universal bound-neutron suppression $F_{\mathrm{med}} = |\delta m_{\mathrm{eff}}/\delta m|^2 \in [0, 1]$ applied uniformly to ALL bound targets ($^{16}\mathrm{O}, {}^{56}\mathrm{Fe}, {}^{40}\mathrm{Ar}, {}^2\mathrm{H}$; free $n$ at ILL unaffected):**
    - Verified the $n=0, b=0$ Wilks boundary breakdown (where asymptotic Rolke gives $1.121\times 10^8\,\mathrm{s}$ for ILL alone vs. exact Poisson $0.860\times 10^8\,\mathrm{s}$) and used Bayesian log-normal flat-$\Gamma_{\mathrm{free}}$ across the full curve:
      $\tau_{90}(F_{\mathrm{med}} = 1.00, 0.50, 0.25, 0.10, 0.05, 0.02, 0.01, 0.00) = (5.129, 3.660, 2.641, 1.768, 1.357, 1.043, 0.921, \mathbf{0.860})\times 10^8\,\mathrm{s}$ (Rolke for $F_{\mathrm{med}} \ge 0.10$: $5.240, 3.756, 2.727, 1.861\times 10^8\,\mathrm{s}$).
    - Identified the bound-vs-ILL parity threshold $F_{\mathrm{med}}^* = (0.860/5.129)^2 = 0.028$ ($R/R_{\mathrm{std}} = 35.6$) and stated clearly that as $F_{\mathrm{med}} \to 0$ (or under non-local two-step $n\to n'\to\bar n$ detuning), **only the free-neutron ILL bound $\tau_{n\bar n} > 0.86\times 10^8\,\mathrm{s}$ survives**.
  - **Case II — Uniform heavy-nucleus ($A \ge 16$ optical-potential) suppression $F_{\mathrm{heavy}} \in [0, 1]$ applied uniformly to ALL $A \ge 16$ targets ($^{16}\mathrm{O}, {}^{56}\mathrm{Fe}, {}^{40}\mathrm{Ar}$), retaining only dilute two-body $^2\mathrm{H}$ (SNO) + free $n$ (ILL):**
    - $\tau_{90}(F_{\mathrm{heavy}} = 1.00 \to 0.50 \to 0.25 \to 0.10 \to 0.00) = 5.240 \to 3.796 \to 2.816 \to 2.036 \to \mathbf{1.572}\times 10^8\,\mathrm{s}$ (Rolke, HM20 $R_d$; Bayes-LN: $5.129 \to \mathbf{1.366}\times 10^8\,\mathrm{s}$; Toy-MC at $F_{\mathrm{heavy}}=0$: $p_{\mathrm{FC}}=0.083, \mathrm{CL}_b=0.229, \mathrm{CL}_s=0.214$; Oosterhof $R_d$: $5.318 \to \mathbf{2.058}\times 10^8\,\mathrm{s}$ Rolke, $5.196 \to \mathbf{1.845}\times 10^8\,\mathrm{s}$ Bayes-LN), with the explicit caveat that $^2\mathrm{H}$ is still a bound system and therefore NOT immune to universal bound-neutron suppression or non-local detuning ($\Delta_{n'} \ge B_d = 2.22\,\mathrm{MeV}$).

### Old vs. New Summary (Point 2)
| Scenario | Previous Submission (#11666) | Revised Submission |
|---|---|---|
| $^{16}\mathrm{O}$-only blind spot ($F_{\mathrm{O}}=0$, $^{56}\mathrm{Fe}/^{40}\mathrm{Ar}$ unsuppressed) | Claimed $\tau_{n\bar n} > 2.89\times 10^8\,\mathrm{s}$ ($3.4\times$ above ILL); $4.02\times 10^8\,\mathrm{s}$ at $F_{\mathrm{O}}=0.5$ | **Withdrawn** (shown inconsistent with `2511.01829` and with Sternheimer density scaling, where $^{56}\mathrm{Fe}$/$^{40}\mathrm{Ar}$ lose $>90\%\text{--}98.5\%$) |
| Universal bound-neutron suppression ($F_{\mathrm{med}}$ on $^{16}\mathrm{O}, {}^{56}\mathrm{Fe}, {}^{40}\mathrm{Ar}, {}^2\mathrm{H}$) | Not computed | $5.13 \to 3.66\,(F=0.5) \to 1.77\,(F=0.1) \to \mathbf{0.86\times 10^8\,\mathrm{s}}$ (ILL floor at $F_{\mathrm{med}}=0$, parity at $F_{\mathrm{med}}^*=0.028$) |
| Uniform heavy-nucleus ($A\ge 16$) suppression ($F_{\mathrm{heavy}}$ on $^{16}\mathrm{O}, {}^{56}\mathrm{Fe}, {}^{40}\mathrm{Ar}$) | Only endpoint $F_{\mathrm{heavy}}=0$ mentioned briefly | Full curve $5.24\,(5.13) \to 3.80\,(3.71) \to 2.04\,(1.94) \to \mathbf{1.57\,(1.37)\times 10^8\,\mathrm{s}}$ (HM20; $2.06\,[1.85]\times 10^8\,\mathrm{s}$ Oosterhof), explicitly caveated as heavy-nucleus-free only |
