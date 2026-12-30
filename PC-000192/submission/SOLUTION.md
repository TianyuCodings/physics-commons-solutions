# [PC-192] Solution: EMD hadron-veto audit of LHC UPC quarkonia, six-point Pb–Pb J/psi dipole tests, and proton-fit Glauber Q_s^2(x, A) benchmarks

## Result

We present an EMD hadron-veto audit of LHC Pb–Pb UPC quarkonia, pre- vs. post-EMD dipole tests on **6 Pb–Pb coherent $J/\psi$ points** (`2305.19060`, `2509.04135`), out-of-sample checks on ALICE 2026 (`2605.13569`), CMS 2026 (`2604.05814`), and STAR 2022 (`2111.10396`), and proton-fit Glauber $Q_s^2(x,A)$ tables in **Framework A** (`IP-Sat`/`IP-NonSat`, LO DGLAP) and **Framework B** (pole-free `rcBK`, uniform-disk $p$, vs. `rcBFKL`), fitted on 473 proton points.

1. **Audited EMD Survival (`2604.19879`-calibrated Poisson model)**:
   - **CMS 2026 $\Upsilon(1S)$ (`2604.05814`, `AnAn`, HF $3.0<|\eta|<5.2$, 2-track $|\eta|<2.4$)**: $R=0.910^{+0.043}_{-0.039}$ ($|y|<0.2,|y|<1$), $0.920^{+0.038}_{-0.034}$ ($1<|y|<2.4$). This $9.0\%$ loss shifts $S_\Upsilon(|y|<1)$ $0.250\pm0.063\to0.275\pm0.071$ and $R_g^{\mathrm{Pb}}$ $0.550\pm0.122\to0.577\pm0.128$ (exp. errors only), ruling out EMD as the deficit cause; ZDC predictions: $17.0\%$ ($0nXn$), $35.5\%$ ($XnXn$).
   - **ALICE 2026 (`2605.13569`, $-4<y<-2.5$, `AnAn`, A-side FV0 only $2.2<\eta<5.1$; FT0 luminosity-only)**: One-sided $\exp(-P_{Xn,A}^{1,\mathrm{vb}})$ yields $R(J/\psi)=0.9725^{+0.0134}_{-0.0127}$, $R(\psi(2S))=0.9746^{+0.0123}_{-0.0117}$, and $+0.220\%$ ratio immunity.
   - **ATLAS 2025 (`2509.04135`, $|y|<0.5$, `AnAn`, ID $|\eta|<2.5$ + HLT FCal $E_T<5$ GeV/side, $3.1<|\eta|<4.9$)**: Angantyr-calibrated FCal $E_T$ gives $R=0.9570\pm0.0201$ (FCal increment $-0.14\%$, $R_{\mathrm{FCal}|\mathrm{ID}}=0.9985>0.99$, matching Sec. 7), shifting $S_{\mathrm{Pb}}^2$ $0.570\pm0.040\to0.596\pm0.044$ ($\sigma=35.44\pm2.60\,\mu$b).

2. **Proton Fits & 6-Point Pb–Pb $J/\psi$ Tests**:
   - Proton fits: `IP-Sat` $\chi^2/N=1.364$ vs. `IP-NonSat` $1.309$; `rcBK` ends at bound $C^2=20$ ($\chi^2/N=1.730$; $C^2\le100$ hits $100$, $1.332$).
   - On 6 post-EMD $J/\psi$ points, unshadowed baselines fail ($H_0$: $147.79/6$, $11.9\sigma$; $H_0'$: $83.58/6$, $8.8\sigma$; `rcBK` $225.29/6$), confirming suppression only. Constant shadowing ($H_1$: $S_0=0.802$, $4.91/5$; $H_1'$: $4.46/5$) matches 0p `IP-Sat` GM ($H_{2a}$: $5.31/6$); free $\eta_{\mathrm{post}}=0.748\pm0.114$ ($0.98/5$) gains $+3.93$ ($2.0\sigma$; `rcBK`: $+4.31$). Blind ALICE 2026 $J/\psi$ (FV0-only): $H_1=5.98/6$, $H_1'=5.79/6$ vs. `IP-Sat` $\eta_{\mathrm{post}}=8.39/6$, $\eta=1$ $12.69/6$.

3. **CMS $\Upsilon(1S)$ Tension & $Q_{s,F}^2(x,A)$**:
   - Against post-EMD $S_\Upsilon(|y|<1)=0.275\pm0.071$, `IP-Sat` ($0.897$, $+8.8\sigma$) and `rcBK` ($0.551$, $+3.9\sigma$; $C^2=100$: $0.528$, $+3.6\sigma$) both overpredict data ($R_g^{\mathrm{Pb}}=0.577\pm0.128$ vs. $0.947$/$0.742$).
   - Fitted $N_A^{(\eta)}$ ($N=1-e^{-1/2}$) shifts $Q_{s,F}^2(\mathrm{Pb},10^{-4})$ *upward* post-EMD by $+14.3\%$ ($b=0$: $1.672\to1.911$) and $+17.4\%$ ($b$-avg: $0.893\to1.048$ GeV$^2$; unitary $N_A^{(c)}$: $+8.6\%$/$+8.8\%$). Glauber tables ($A=16\text{--}208$, `rcBK` $p$ $b=0$-only) give Pb $b=0$ $Q_{s,F}^2(10^{-4})=1.259\text{--}1.721$ GeV$^2$, $Q_{s,A}^2/Q_{s,F}^2=2.78\text{--}3.40$, opposite $\partial\alpha_A/\partial\ln(1/x)$ signs, and STAR $A$-scaling $2.075$/$1.806$ vs. $1.774\pm0.190$.

## Claim

partial result

## Which open part

PC-000192 (`1212.1701`; NSAC 2023 LRP §3.4.1.3) asks where gluon saturation sets in and how $Q_s(x,A)$ depends on $x$ and $A$.

**Established here**:
1. **Audited EMD vetos for LHC UPC quarkonia**: extends `2604.19879` to CMS 2026 $\Upsilon(1S)$ (`2604.05814`, $R=0.910^{+0.043}_{-0.039}$, ruling out EMD as the deficit cause; ZDC $17.0\%$/$35.5\%$), ALICE 2026 (`2605.13569`, A-side FV0 only $2.2<\eta<5.1$: $R(J/\psi)=0.9725$, $+0.220\%$ ratio shift), and ATLAS 2025 (`2509.04135`, ID $|\eta|<2.5$ + HLT FCal $E_T<5$ GeV/side: $R=0.9570\pm0.0201$, $-0.14\%$ FCal increment).
2. **Six-point Pb–Pb $J/\psi$ fit & CMS $\Upsilon(1S)$ tension**: on 6 post-EMD Pb–Pb $J/\psi$ points, 1p constant shadowing ($4.91/5$) matches 0p `IP-Sat` GM ($5.31/6$) and beats it blindly on ALICE 2026 ($5.98/6$ vs. $12.69/6$), while both LO models overpredict post-EMD CMS $S_\Upsilon(|y|<1)$ ($+3.9\sigma$ `rcBK` at bound $C^2=20$, $+8.8\sigma$ `IP-Sat`).
3. **Proton-fit Glauber $Q_{s,F}^2(x,A)$ & upward post-EMD Pb shift**: standardizes $Q_{s,F}^2(x,A)$ ($A=16\text{--}208$, `rcBK` proton $b=0$-only) and shows fitted-amplitude $Q_{s,F}^2(\mathrm{Pb},10^{-4})$ shifts upward $+14.3\%$/$+17.4\%$ post-EMD (unitary $N_A^{(c)}$: $+8.6\%$/$+8.8\%$).

**Still open**: Direct nuclear $Q_s(x,A)$ extraction and conclusive saturation-vs-shadowing separation require NLO/resummed $\Upsilon(1S)$ theory, Run-3/4 $\Upsilon(1S)$ & O–O UPCs, and EIC $e+A$ DIS.

## Derivation

### 1. Audited Experimental Exclusivity Veto Definitions and Multi-Photon Poisson EMD Modeling

A critical systematic identified in April 2026 (`2604.19879`) is that high-energy photons exchanged in accompanying electromagnetic dissociation (EMD) produce forward hadrons that fire detector exclusivity vetos, depleting neutron-tagged ($0nXn$, $XnXn$) photon fluxes much more strongly than inclusive ($0n0n$-dominated) fluxes. We audited the exact trigger and offline exclusivity definitions directly from each primary manuscript:

- **ALICE 2023 Pb–Pb $J/\psi$ (`2305.19060`, $\sqrt{s_{\mathrm{NN}}}=5.02\,\mathrm{TeV}$)**: ZDC neutron-tagged ($0n0n$, $Xn0n$, $XnXn$; ZNA/ZNC $|\eta|>8.8$). In Secs. 3.3–4.2, midrapidity (`CBtrig`) vetos on V0A ($2.8<\eta<5.1$), V0C ($-3.7<\eta<-1.7$), ADA ($4.7<\eta<6.3$), and ADC ($-6.9<\eta<-4.9$), whereas the 2018 forward muon-spectrometer sample (`MStrig`) applies an online/offline V0A veto and requires $\le 2$ fired V0C tiles. ALICE applied inclusive-average efficiency factors $\epsilon_{\mathrm{EMD}}^{Xn0n}=0.88\pm0.01$ and $\epsilon_{\mathrm{EMD}}^{XnXn}=0.84\pm0.05$ (Sec. 5.2), neglecting impact-parameter compression. To reproduce Dyndal & Harland-Lang (`2604.19879`) consistently on the forward ALICE 2023 points, we adopt their published effective benchmark acceptance $|\eta|<6.3$.
- **ATLAS 2025 Pb–Pb $J/\psi$ (`2509.04135`, $\sqrt{s_{\mathrm{NN}}}=5.36\,\mathrm{TeV}$, $|y|<0.5$)**: Inclusive `AnAn` (no ZDC neutron-class split in signal selection; ZDC is used only in a supporting trigger for L1 TRT efficiency, Sec. 7). Section 3 explicitly specifies:
  - **L1 trigger**: L1 TRT FastOR signal **and** total calorimeter transverse energy **$E_T < 20\,\mathrm{GeV}$ (EM scale)**.
  - **HLT trigger**: total transverse energy **$E_T^{\mathrm{FCal}} < 5\,\mathrm{GeV}$ on each side** in the Forward Calorimeter (**$3.1 < |\eta| < 4.9$**, Secs. 2 & 8.4), plus ID track cuts ($\le 15$ tracks $p_T>100\,\mathrm{MeV}$, $1\text{--}5$ tracks $p_T>1\,\mathrm{GeV}$).
  - **Offline selection (Sec. 4)**: exactly 2 opposite-charge ID tracks with $|\eta|<2.5$ and $p_T>100\,\mathrm{MeV}$ (both $>1\,\mathrm{GeV}$), with no additional *offline* calorimeter veto beyond the HLT requirement.
- **CMS 2026 Pb–Pb $\Upsilon(1S)$ (`2604.05814`, $\sqrt{s_{\mathrm{NN}}}=5.02\,\mathrm{TeV}$)**: Inclusive `AnAn` (no ZDC split) with online/offline forward HF calorimeter vetos ($3.0<|\eta|<5.2$ below empty-bunch noise thresholds on both sides) plus exactly two tracks within $|\eta|<2.4$.
- **ALICE 2026 Pb–Pb $J/\psi$ & $\psi(2S)$ (`2605.13569`, $\sqrt{s_{\mathrm{NN}}}=5.36\,\mathrm{TeV}$, $-4<y<-2.5$)**: Inclusive `AnAn` (no ZDC split). Sections 2 and 3 explicitly specify that the FIT **FV0** scintillator array (**A-side only, $2.2<\eta<5.1$**) is used for the exclusivity veto on hadronic activity, whereas **FT0** ($3.5<\eta<4.9$ and $-3.3<\eta<-2.1$) is used **solely for luminosity** (50% centrality reference trigger) and **not** as a C-side exclusivity veto. The C-side muon spectrometer ($-4<\eta<-2.5$) sits behind a $10\,\lambda_I$ absorber plus a $7.2\,\lambda_I$ iron wall, absorbing C-side EMD hadrons. ALICE's $\varepsilon_{\mathrm{veto}}=99.8\%$ is measured from unbiased bunch crossings (independent-collision pileup) and does not correct for same-collision EMD hadrons.

Following Baltz–Klein–Nystrand (`0907.1214`) and Dyndal & Harland-Lang (`2604.19879` Eqs. 1–4), the mean numbers of total and veto-breaking single-nucleus EMD interactions at impact parameter $b$ are:
$$P_{Xn}^1(b) = \int_{E_{\min}}^{\infty}\frac{dE_\gamma}{E_\gamma}\,n_\gamma(E_\gamma,b)\,\sigma_{\gamma\mathrm{Pb}}(E_\gamma), \qquad P_{Xn}^{1,\mathrm{vb}}(b) = \int_{E_{\min}}^{\infty}\frac{dE_\gamma}{E_\gamma}\,n_\gamma(E_\gamma,b)\,\sigma_{\gamma\mathrm{Pb}}(E_\gamma)\,p_{\mathrm{vb}}(E_\gamma),$$
where $E_\gamma$ is the photon energy in the target-nucleus rest frame, $\xi = E_\gamma b/(2\gamma_L^2\hbar c)$ with $\gamma_L = \sqrt{s_{\mathrm{NN}}}/(2 m_N)$, and $\sigma_{\gamma\mathrm{Pb}}(E_\gamma)$ combines GDR ($7.37\text{--}25\,\mathrm{MeV}$), quasi-deuteron ($25\text{--}140\,\mathrm{MeV}$), nucleon resonances ($0.14\text{--}2\,\mathrm{GeV}$), and Donnachie–Landshoff shadowed high-energy photoproduction ($E_\gamma > 16\,\mathrm{GeV}$, varied over $S_g^{\mathrm{high}}\in[0.2, 0.6]$, central $0.4$), calibrated with $g_{\mathrm{GDR}}=1.18$ (giving single+mutual EMD $=201.9\,\mathrm{b}$ at $5.02\,\mathrm{TeV}$ vs. ALICE $206\text{--}215\,\mathrm{b}$) and Glauber survival $P_{\mathrm{NH}}(b)=\exp[-\sigma_{NN}T_{AA}(b)]$ ($\sigma_{NN}=67.6\,\mathrm{mb}$ at $5.02\,\mathrm{TeV}$, $68.0\,\mathrm{mb}$ at $5.36\,\mathrm{TeV}$).

The digitized Pythia 8.316 + Angantyr curves $p_{\mathrm{vb}}(E_\gamma)$ (`2604.19879` Fig. 1(b)) for $|\eta|<2.5$, $3.86$, and $5.0$ have $50\%$ thresholds $E_{50}=(560.6, 175.3, 53.4)\,\mathrm{GeV}$ satisfying Lorentz-boost scaling $E_{50}(\eta)\propto e^{-\alpha_\eta \eta}$ with $\alpha_\eta = 0.948$, fixing detector acceptance shifts without free parameters. By Poisson statistics on sides $A$ and $C$, $P_{0n}(b)=e^{-P_{Xn}^1}$ and $P_{Xn,s}^{\mathrm{v}}(b)=\big(1-e^{-(P_{Xn}^1-P_{Xn,s}^{1,\mathrm{vb}})}\big)e^{-P_{Xn,s}^{1,\mathrm{vb}}}$ ($s\in\{A,C\}$). Summing all four mutually exclusive neutron classes yields the general algebraic Poisson identity for inclusive `AnAn` survival:
$$P_{\mathrm{AnAn}}^{\mathrm{veto}}(b) = P_{0n}^2 + P_{0n}\big(P_{Xn,A}^{\mathrm{v}} + P_{Xn,C}^{\mathrm{v}}\big) + P_{Xn,A}^{\mathrm{v}}P_{Xn,C}^{\mathrm{v}} = \exp\!\left[-\big(P_{Xn,A}^{1,\mathrm{vb}}(b)+P_{Xn,C}^{1,\mathrm{vb}}(b)\big)\right],$$
which reduces to $\exp[-2 P_{Xn}^{1,\mathrm{vb}}(b)]$ for symmetric two-sided vetos (ATLAS, CMS) and to $\exp[-P_{Xn,A}^{1,\mathrm{vb}}(b)]$ for a one-sided A-side veto (ALICE 2026 FV0), verified numerically to $1.11\times 10^{-16}$.

**Quantitative Evaluation for All Four Experiments**:
1. **ALICE 2023 forward refit**: Weighted least-squares inversion of Table 3 reproduces Table 5 pre-EMD values to $<2\%$ across all 6 bins; replacing ALICE's flat $\epsilon_{\mathrm{EMD}}=(1,0.88,0.84)$ with $b$-dependent survival factors raises the high-$W$ points to $62.63\pm21.99\,\mu\mathrm{b}$ ($W=493.1\,\mathrm{GeV}$, $S_g=0.597$), $75.32\pm31.57\,\mu\mathrm{b}$ ($W=633.2\,\mathrm{GeV}$, $S_g=0.592$), and $106.67\pm61.63\,\mu\mathrm{b}$ ($W=813.0\,\mathrm{GeV}$, $S_g=0.638$), reproducing `2604.19879`.
2. **ATLAS 2025 ($|y|<0.5$) with ID + HLT FCal ($E_T^{\mathrm{FCal}}<5\,\mathrm{GeV}$/side)**: To model the HLT FCal requirement ($3.1<|\eta|<4.9$, $E_T<5\,\mathrm{GeV}$ on each side) quantitatively without free tuning, we integrate the Pythia 8.316 + Angantyr $\gamma\mathrm{Pb}$ charged-particle pseudorapidity distributions directly from `2604.19879` Fig. 1(a) over $3.1<\eta<4.9$, obtaining $\langle N_{\mathrm{ch}}^{\mathrm{FCal}}\rangle = (1.076, 2.832, 4.040)$ at $E_\gamma^{\mathrm{rest}}=(80, 200, 500)\,\mathrm{GeV}$ (growing gently as $(E/500)^{0.12}$ above $500\,\mathrm{GeV}$; varying the exponent over $[0.08, 0.25]$ shifts $\mathcal{R}$ by $<0.03\%$). Including neutral hadrons ($\sim 1.55\times N_{\mathrm{ch}}$) and soft transverse energy $\langle e_T\rangle \approx 0.48\,\mathrm{GeV}$ gives mean FCal transverse energy $\mu_{E_T}(E_\gamma) = (\langle E_T\rangle/\langle N_{\mathrm{ch}}\rangle)\langle N_{\mathrm{ch}}^{\mathrm{FCal}}\rangle$ with central $\langle E_T\rangle/\langle N_{\mathrm{ch}}\rangle = 0.75\,\mathrm{GeV}$ and Gamma multiplicity/energy fluctuations ($k=1.5$):
   $$p_{\mathrm{FCal}}(E_\gamma) = \min\!\left(p_{\mathrm{vb}}^{|\eta|<4.9}(E_\gamma),\; Q\!\left(k,\frac{5k}{\mu_{E_T}(E_\gamma)}\right)\right), \qquad p_{\mathrm{vb}}^{\mathrm{ATLAS}}(E_\gamma) = 1 - \big(1 - p_{\mathrm{ID}}(E_\gamma)\big)\big(1 - p_{\mathrm{FCal}}(E_\gamma)\big).$$
   Throughout the photon energy range where the ID track veto is sub-dominant ($E_\gamma^{\mathrm{rest}} \lesssim 500\,\mathrm{GeV}$, $p_{\mathrm{ID}} \le 0.44$), the mean FCal energy remains below threshold ($\mu_{E_T} \le 3.03\,\mathrm{GeV} < 5\,\mathrm{GeV}$, $p_{\mathrm{FCal}} \le 0.18$); at higher energies ($E_\gamma^{\mathrm{rest}} \gtrsim 1\,\mathrm{TeV}$, where $\mu_{E_T} \approx 3.3\text{--}4.0\,\mathrm{GeV}$), the offline ID track veto ($|\eta|<2.5$) already fires with probability $0.80\text{--}0.97$. Consequently:
   - $\mathcal{R}_{\mathrm{ATLAS}}^{\mathrm{AnAn}}$ shifts from $0.9584$ (ID only) to **$0.9570 \pm 0.0200\,(S_g^{\mathrm{high}}) \pm 0.0017\,(\text{FCal }E_T) = 0.9570 \pm 0.0201$**, where the FCal model systematic spans comonotonic EM-scale ($\langle E_T\rangle/\langle N_{\mathrm{ch}}\rangle=0.60\,\mathrm{GeV}, k=1.5$, $\Delta\mathcal{R}=-0.00\%$) to extreme independent ($1.20\,\mathrm{GeV}, k=1.0$, $\Delta\mathcal{R}=-0.33\%$).
   - The incremental FCal veto loss is **$-0.14\%$**, giving conditional survival $\mathcal{R}_{\mathrm{FCal}|\mathrm{ID}} = 0.9985 > 0.99$, **directly consistent with ATLAS `2509.04135` Sec. 7** (measured HLT efficiency $>99\%$ on offline 2-track signal events).
   - **Independent cross-checks**: (i) L1 total calorimeter $E_T < 20\,\mathrm{GeV}$ ($|\eta|<4.9$, $\langle N_{\mathrm{ch}}\rangle = 1.080, 2.972, 5.080$ from Fig. 1(a)) adds $-0.0024\%$; (ii) multi-photon double-hadron-EMD pileup on the same nucleus adds $< \frac{1}{2}\langle P_{Xn}^{1,|\eta|<4.9}\rangle^2 = 0.04\%$; (iii) surviving EMD events depositing $0.2 < E_T^{\mathrm{FCal}} < 5\,\mathrm{GeV}$ account for $1.39\%$ of SR events, fully consistent with ATLAS Sec. 8.4's $\approx 4\%$ rate of FCal topoclusters ($E_T > 0.2\,\mathrm{GeV}$, which also includes incoherent and extra-pair backgrounds); (iv) even the unphysical $E_T \to 0$ single-particle $|\eta|<4.9$ hard lower bound gives $\mathcal{R}_{|\eta|<4.9} = 0.9435 \pm 0.0258$ ($\sigma = 35.95\pm2.71\,\mu\mathrm{b}$).
   - Propagating $\mathcal{R}_{\mathrm{ATLAS}} = 0.9570\pm0.0201$ shifts ATLAS 2025 from $S_{\mathrm{Pb}}^2 = 0.570\pm0.040 \to \mathbf{0.596\pm0.044}$ ($\sigma = 33.91 \to \mathbf{35.44\pm2.60\,\mu\mathrm{b}}$ at $W=128.8\,\mathrm{GeV}$), closely matching `2604.19879` Fig. 5 ($35.05\,\mu\mathrm{b}$).
3. **CMS 2026 $\Upsilon(1S)$**: $\mathcal{R}_{\mathrm{EMD}}^{\mathrm{AnAn}}(|y|<0.2)=0.9099^{+0.0425}_{-0.0385}$ (`sf=0.60`, HF neutral+charged) and $0.9129^{+0.0414}_{-0.0376}$ (`sf=0.827`, pure Lorentz), shifting $\sigma(|y|<0.2)=64.68\pm27.66 \to 71.08\pm30.57\,\mathrm{nb}$, $S_\Upsilon(|y|<1)=0.250\pm0.063 \to 0.275\pm0.071$, $S_\Upsilon(1<|y|<2.4)=0.320\pm0.108 \to 0.348\pm0.118$, and $R_g^{\mathrm{Pb}}(|y|<0.2)=0.550\pm0.122 \to 0.577\pm0.128$ (experimental uncertainties only, excluding IA baseline uncertainty), with neutron-tagged predictions $\mathcal{R}_{0nXn}=0.830$ and $\mathcal{R}_{XnXn}=0.645$.
4. **ALICE 2026 forward $J/\psi$ & $\psi(2S)$ (one-sided A-side FV0 only, $2.2<\eta<5.1$)**: Because `2604.19879` Fig. 1(a) shows zero charged-particle production for $\eta < 1$ from an A-side dissociated nucleus up to $E_\gamma^{\mathrm{rest}} = 500\,\mathrm{GeV}$, A-side EMD enters FV0 across $\eta=5.1$ (`sf_fv0 = 0.9095`) while C-side EMD travels into $\eta < 0$ (unvetoed by FV0 and absorbed by the $17.2\,\lambda_I$ muon-spectrometer shielding). Evaluating $P_{\mathrm{AnAn}}^{\mathrm{FV0}}(b)=\exp[-P_{Xn,A}^{1,\mathrm{vb}}(b)]$ over $-4<y<-2.5$ with post-EMD slope $\delta_{\mathrm{Pb}}=0.525$ yields:
   $$\mathcal{R}_{\mathrm{EMD}}^{\mathrm{AnAn}}(J/\psi) = 0.9725^{+0.0134}_{-0.0127}, \qquad \mathcal{R}_{\mathrm{EMD}}^{\mathrm{AnAn}}(\psi(2S)) = 0.9746^{+0.0123}_{-0.0117}, \qquad \frac{\mathcal{R}(\psi(2S))}{\mathcal{R}(J/\psi)} = 1.00220\;\;(+0.220\%).$$
   As a cross-check, opposite-hemisphere C-side EMD spillover reaching $\eta > +2.2$ requires $E_{50} \approx 560.6\,e^{+0.948(2.5+2.2)} \approx 48.4\,\mathrm{TeV}$ ($\omega_{\mathrm{lab}} \gtrsim 8.5\,\mathrm{GeV}$), shifting $\mathcal{R}(J/\psi)$ by only $-0.0038$ (to $0.9687$), well inside the $\pm0.013$ $S_g^{\mathrm{high}}$ band.

### 2. Framework A: `IP-Sat` vs. `IP-NonSat`, Constant Shadowing, and Updated Six-Point Nuclear Fits

In the color-dipole picture (`hep-ph/0606272`, `1212.2974`, `1804.05311`),
$$N_p^{\text{IP-Sat}}(r,x,b) = 1 - \exp\!\left[-\frac{\pi^2}{2N_c}r^2\alpha_s(\mu^2)xg(x,\mu^2)T_p(b)\right], \qquad N_p^{\text{IP-NonSat}}(r,x,b) = \frac{\pi^2}{2N_c}r^2\alpha_s(\mu^2)xg(x,\mu^2)T_p(b),$$
with $\mu^2=\mu_0^2+C/r^2$ ($\mu_0^2=1.1\,\mathrm{GeV}^2$), Gaussian $T_p(b)=\frac{1}{2\pi B_p}e^{-b^2/(2B_p)}$, Mellin-space LO gluon-only DGLAP (48-point Gauss–Legendre contour inversion, $\gamma_{gg}(N=2,N_f=0)=0$ to machine precision, inversion error $1.84\times10^{-7}$), Boosted-Gaussian light-cone wavefunctions (`hep-ph/0606272`; Armesto–Rezaeian `1402.4831` for $\psi(2S)$), and skewedness/real-part factor $(1+\beta^2)R_g^2(\lambda)$. On the 473 proton points (418 HERA NC `1506.06042`, 34 HERA charm `1804.01019`, 16 proton $J/\psi$ `1304.5162`/`1809.03235`, 4 proton $\Upsilon(1S)$ `1809.11080`, and H1 $b_{\mathrm{el}}$ `1304.5162`), `IP-Sat` ($\chi^2/N=645.2/473=1.364$, NC $451.3/418=1.080$) and `IP-NonSat` ($619.3/473=1.309$, NC $472.9/418=1.131$) remain degenerate.

Extending to nuclei via Woods–Saxon $T_A(b)$ (De Vries et al. 1987, $\int d^2b\,T_A(b)=1$), we test five nested nuclear models on the **6 matched Pb–Pb coherent $J/\psi$ points** (5 ALICE 2023 forward points with $x\le 0.017$ plus the updated ATLAS 2025 $|y|<0.5$ point):
1. **Unshadowed linear baselines (no nuclear shadowing)**: $H_0$ (`IP-NonSat`: $N_A = A T_A A_{\mathrm{dip}}$) and $H_0'$ (`IP-Sat` IA: $N_A = \frac{A}{2}T_A\sigma_{\mathrm{dip}}^p$).
2. **One-parameter constant linear nuclear shadowing**: $H_1$ ($N_A = S_0 A T_A A_{\mathrm{dip}}$) and $H_1'$ ($N_A = S_0' \frac{A}{2}T_A\sigma_{\mathrm{dip}}^p$).
3. **Zero-parameter Glauber–Mueller saturation**: $H_{2a}$ ($N_A = 1 - [1-\frac{1}{2}T_A\sigma_{\mathrm{dip}}^p]^A$).
4. **One-parameter linear-preserving $\eta$-deformation**: $H_{2b}$, $N_A^{(\eta)} = \min\!\big(1,\frac{1}{\eta}\{1-[1-\frac{\eta T_A}{2}\sigma_{\mathrm{dip}}^p]^A\}\big)$.
5. **One-parameter unitarity-preserving opacity rescaling**: $H_{2c}$, $N_A^{(c)} = 1 - [1-\frac{c T_A}{2}\sigma_{\mathrm{dip}}^p]^A$.

With the updated ATLAS 2025 point ($\sigma = 35.44\pm2.60\,\mu\mathrm{b}$), post-EMD unshadowed baselines $H_0$ ($147.79/6$, $11.9\sigma$) and $H_0'$ ($83.58/6$, $8.8\sigma$) remain strongly excluded against $H_{2a}$ ($5.31/6$, $p=0.505$, $\mathrm{BIC}=5.31$), confirming nuclear suppression only. One-parameter constant linear shadowing $H_1$ ($S_0=0.802$, $\chi^2=4.91/5$, $p=0.427$, $\mathrm{BIC}=6.70$) and $H_1'$ ($S_0'=0.842$, $\chi^2=4.46/5$, $p=0.485$) fit as well as zero-parameter $H_{2a}$, while free $\eta_{\mathrm{post}}=0.748\pm0.114$ ($H_{2b}$: $0.98/5$, $p=0.964$) and $c_{\mathrm{post}}=1.069\pm0.031$ ($H_{2c}$: $0.50/5$) gain only $\Delta\chi^2=+3.93\text{--}4.41$ ($\sim2.0\text{--}2.1\sigma$; collapsed from $+29.82$, $5.5\sigma$ pre-EMD). Even at the extreme $E_T\to0$ ATLAS single-particle $|\eta|<4.9$ bound, $H_1=4.56/5$, $H_{2a}=5.65/6$, and $H_{2b}=0.88/5$ ($\eta=0.731$). Evaluated blindly on the 6 unseen ALICE 2026 forward $J/\psi$ bins with the corrected FV0-only post-EMD flux, **$H_1$ ($\chi^2=5.98/6$) and $H_1'$ ($5.79/6$) outperform blind `IP-Sat` ($\eta_{\mathrm{post}}=0.748$: $8.39/6$; $\eta=1$: $12.69/6$)** while unshadowed `IP-NonSat` fails at $484.8/6$.

### 3. Framework B: Pole-Free Balitsky `rcBK`, Active $C^2 = 20$ Boundary, and CMS $\Upsilon(1S)$ Discrepancy

We solve the Balitsky running-coupling BK equation (`1012.4408`, `1309.6963`) on the pole-free domain $r_1\le r_2$ (RK4, $dY=0.1$, $76\times 14$ grid, reproducing LM13 Table 1 MV$^e$ $0.2380$ vs. $0.238$ and MV$^\gamma$ $0.2454$ vs. $0.245$, $<0.68\%$ grid convergence vs. $110\times 24$) with $\Lambda_{\mathrm{QCD}}=0.241\,\mathrm{GeV}$, $N_f=3$, $\alpha_{\mathrm{fr}}=0.7$, and an **impact-parameter-independent uniform-disk proton** of area $\sigma_0/2$ (no Gaussian $T_p(b)$ profile). Fitting the 473 proton points with $C^2\le 20.0$ gives $Q_{s0}^2=0.1986\,\mathrm{GeV}^2$, $\gamma=1.3620$, $\sigma_0/2=14.86\,\mathrm{mb}$, $B_p=4.27\,\mathrm{GeV}^{-2}$, **terminating at the upper bound $C^2=20.00$ with $\chi^2/N=818.1/473=1.730$** (NC $752.7/418$, charm $51.8/34$, $p\,J/\psi$ $5.9/16$, $p\,\Upsilon$ $5.6/4$; relaxing to $C^2\le 100$ still hits $C^2=100.00$ with $\chi^2/N=630.0/473=1.332$, reflecting LO `rcBK` without collinear resummation `2007.01645`). Linearized `rcBFKL` violates unitarity by $Y=4$ ($\max N^{\mathrm{lin}}=1.6\times10^3$).

On the 6 updated post-EMD $J/\psi$ points, unshadowed linear superposition ($H_0$: $225.29/6$) is strongly excluded, while zero-parameter `rcBK` ($H_{2a}$: $12.72/6$) beats constant linear shadowing $H_1$ ($S_0=0.772$, $17.03/5$) by only $\Delta\chi^2=+4.31$ (collapsed from $+41.59$ pre-EMD). On **CMS 2026 coherent $\Upsilon(1S)$ (`2604.05814`)**, dynamical leading-twist shadowing in `rcBK` lowers $S_\Upsilon$ well below higher-twist `IP-Sat`, **yet neither LO model reconciles $S_\Upsilon(|y|<1)=0.275\pm0.071$** (experimental errors only, excluding IA uncertainty): `IP-Sat` predicts $0.8971$ (flux-avg $0.8970$, **$+8.81\sigma$/$+8.80\sigma$**; $1<|y|<2.4$: $0.9019$ vs. $0.348\pm0.118$, $+4.68\sigma$) and `rcBK` ($C^2=20$) predicts $0.5509$ (flux-avg $0.5482$, **$+3.91\sigma$/$+3.87\sigma$**; $C^2=100$: $0.5275$, $+3.58\sigma$; $1<|y|<2.4$: $0.5798$, $+1.96\sigma$). On the noisier $|y|<0.2$ square-root observable $R_g^{\mathrm{Pb}}=0.577\pm0.128$, `IP-Sat` gives $0.9472$ ($+2.89\sigma$) and `rcBK` gives $0.7422$ ($+1.29\sigma$; LM13 MV$^e$ $b=0$: $0.875$).

### 4. Post-EMD $^{208}\mathrm{Pb}$ $Q_{s,F}^2$ Shift and Proton-Fit Glauber-Extrapolated Scaling

For $A\in\{1,16,27,40,63,197,208\}$, we extract $Q_{s,R}^2(x,A)=2/r_s^2$ as the root of $N_R(r_s,x)=\tau$ via log-log exponent interpolation for fundamental ($R=F$) and adjoint ($R=A$, $N_A=1-(1-N_F)^{9/4}$) dipoles, $\tau\in\{1-e^{-1/2},1/2\}$, and central ($b=0$) vs. thickness-averaged ($\int d^2b\,T_A(b)N(r,b)$) geometries — keeping the $b$-independent `rcBK` proton strictly under $b=0$/uniform-disk only (`N/A` for $b$-avg).

For the fitted nuclear amplitude $N_A^{(\eta)}\approx(1-e^{-\eta\Omega})/\eta$ ($\Omega\equiv\frac{A}{2}T_A\sigma_{\mathrm{dip}}^p$), $\partial N_A^{(\eta)}/\partial\eta < 0$ everywhere: lowering $\eta$ from $\eta_{\mathrm{pre}}=1.063$ to $\eta_{\mathrm{post}}=0.748$ increases $N_A^{(\eta)}(r)$ and lowers the opacity root $\Omega_s(\eta)=-\frac{1}{\eta}\ln(1-\eta\tau)$ from $0.510$ to $0.466$, moving $r_s$ smaller and shifting $Q_{s,F}^2(\mathrm{Pb},10^{-4})$ **upward** by **$+14.3\%$ at $b=0$** ($1.6723\to1.9113\,\mathrm{GeV}^2$) and **$+17.4\%$ $b$-averaged** ($0.8927\to1.0478\,\mathrm{GeV}^2$). Independently, unitarity-preserving $N_A^{(c)}$ ($c=1.011\to1.069$) confirms the same positive direction: **$+8.6\%$ at $b=0$** ($1.7502\to1.9008\,\mathrm{GeV}^2$) and **$+8.8\%$ $b$-averaged** ($0.9399\to1.0222\,\mathrm{GeV}^2$). Across the proton-fit Woods–Saxon Glauber extrapolations ($A=16\text{--}208$), $Q_{s,A}^2/Q_{s,F}^2=3.10\text{--}3.40$ (`IP-Sat`) and $2.78\text{--}2.88$ (`rcBK`), threshold conversion $\tau:1-e^{-1/2}\to1/2$ multiplies $Q_s^2$ by $0.609\text{--}0.652$, and $\alpha_A(x)=\partial\ln Q_s^2/\partial\ln A$ exhibits opposite evolution signs: $\partial\alpha_A/\partial\ln(1/x)>0$ in DGLAP-driven `IP-Sat` ($b=0$: $0.418\to0.670$, $b$-avg: $0.545\to0.804$) vs. $<0$ in running-coupling `rcBK` ($b=0$: $0.353\to0.298$, $b$-avg: $0.495\to0.384$).

## Verification

All numerical calculations, benchmarks, fits, hypothesis tests, ATLAS HLT FCal checks, ALICE 2026 FV0-only recomputations, $Q_s^2$ extractions, and assertions are reproduced by the standalone script `verify.py` (Python 3 standard library + `numpy` + `scipy`, zero network access, zero external file reads, CWD-independent, SHA-256 `ee1807e07a1f24034b057affd8e3aa8f99336e87d5db2a55ccb00bebe57c1402`). Running `OMP_NUM_THREADS=1 python3 -W error verify.py` exited with code `0` (zero warnings) in `95.30 s` and produced the following verbatim output:

```text
==============================================================================================
PC-000192 VERIFICATION: EMD HADRON-VETO ANALYSIS, NUCLEAR DIPOLE TESTS & GLAUBER Q_s^2(x, A)
==============================================================================================

--- SECTION 1: MATHEMATICAL IDENTITIES & SOLVER BENCHMARKS ---
  [PASS] LO DGLAP: gamma_gg(N=2,nf=0) = 0.00e+00; Mellin inversion max rel err = 1.84e-07
  [PASS] Boosted-Gaussian J/psi (m_c=1.3528): R=1.5073, N_T=0.5889, N_L=0.5859 (1804.05311 T2: 1.5070, 0.5890, 0.5860)
  [PASS] Boosted-Gaussian Upsilon(1S) (m_b=4.75): R=0.7289, N_T=0.4612, N_L=0.4598
  [PASS] Pole-free rcBK: LM13 Table 1 MV^e Q_s^2(x0=0.01) = 0.2380 (pub: 0.238), MV^g = 0.2454 (pub: 0.245); grid conv (76x14 vs 110x24) max diff = 0.68%
  [PASS] Exact Poisson AnAn identities (two-sided exp(-2*P1_vb) & one-sided exp(-P1_vb_A)): max err = 1.11e-16

--- SECTION 2: CALIBRATED EMD HADRON-VETO AUDIT (2604.19879-CALIBRATED) ---
  2604.19879 E_50: eta2p5=560.6, eta3p86=175.3, eta5p0=53.4 GeV => slope alpha_eta=0.948
  Lorentz shift factors vs eta5p0: ALICE23 (|eta|<6.3)=0.291, CMS (|eta|<5.2)=0.827 (HF neutral+ch=0.60)
  Pb-Pb 5.02 TeV EMD: single+mutual = 201.9 b (ALICE: 206-215 b), mutual = 7.41 b (ALICE: 5.7-6.0 b)
  ALICE 2023 Forward Neutron-Class Refit (Pre-EMD reproduction vs Table 5, and Post-EMD):
    2.5<y<3    W= 31.5 x=9.65e-03: Pre=16.89± 1.46 (refit=16.86, Sg=0.943) -> Post= 16.35± 1.51 ub (Sg=0.928)
    -3<y<-2.5  W=493.1 x=3.94e-05: Pre=44.68± 9.14 (refit=44.53, Sg=0.504) -> Post= 62.63±21.99 ub (Sg=0.597)
    3<y<3.5    W= 24.6 x=1.59e-02: Pre=13.89± 1.11 (refit=13.88, Sg=0.996) -> Post= 13.65± 1.11 ub (Sg=0.988)
    -3.5<y<-3  W=633.2 x=2.39e-05: Pre=46.58±10.19 (refit=47.53, Sg=0.465) -> Post= 75.32±31.57 ub (Sg=0.592)
    3.5<y<4    W= 19.1 x=2.62e-02: Pre= 8.84± 0.74 (refit= 8.85, Sg=0.940) -> Post=  8.74± 0.74 ub (Sg=0.935)
    -4<y<-3.5  W=813.0 x=1.45e-05: Pre=57.32±23.93 (refit=55.17, Sg=0.468) -> Post=106.67±61.63 ub (Sg=0.638)
  ATLAS 2025 J/psi (5.36 TeV, |y|<0.5, ID |eta|<2.5 + HLT FCal 3.1<|eta|<4.9 E_T<5 GeV/side):
    ID-only R_AnAn=0.9584 -> ID+FCal(5GeV) R_AnAn=0.9570±0.0200(Sg)±0.0017(FCal)=0.9570±0.0201
    Incremental FCal loss=-0.14% (range -0.00% to -0.33%); R_FCal|ID=0.9985 (>0.99, matches ATLAS Sec. 7)
    Checks: L1 E_T<20GeV=-0.0024%, double-had-EMD<0.04%, EMD FCal(0.2<E_T<5GeV)=1.39% (<4% Sec. 8.4), E_T->0 bound=0.9435±0.0258
    => S_Pb^2: 0.570±0.040 -> 0.596±0.044 (sigma: 33.91 -> 35.44±2.60 ub; E_T->0 bound: 35.95±2.71 ub)
  CMS 2026 Coherent Upsilon(1S) (2604.05814, inclusive AnAn + HF |eta|<5.2):
    [HF_cal(sf=0.60)  ] R_AnAn(|y|<0.2)=0.9099 (+0.0425/-0.0385), |y|<1=0.9095, 1<|y|<2.4=0.9199 | ZDC pred: 0nXn=0.830, XnXn=0.645
    [Lorentz(sf=0.827)] R_AnAn(|y|<0.2)=0.9129 (+0.0414/-0.0376), |y|<1=0.9125, 1<|y|<2.4=0.9225 | ZDC pred: 0nXn=0.836, XnXn=0.655
    CMS26 Upsilon(1S) Pre -> Post EMD (experimental errors only; excludes IA baseline unc.):
      sigma(|y|<0.2, W=217.9): 64.68±27.66 -> 71.08±30.57 nb
      S_Y(|y|<1.0):            0.250±0.063 -> 0.275±0.071
      S_Y(1.0<|y|<2.4):        0.320±0.108 -> 0.348±0.118
      R_g^Pb(mu^2=22.4 GeV^2): 0.550±0.122 -> 0.577±0.128
  ALICE 2026 (5.36 TeV, -4<y<-2.5, A-side FV0 ONLY 2.2<eta<5.1, delta_Pb=0.525):
    R_AnAn(J/psi)=0.9725 (+0.0134/-0.0127), R_AnAn(psi2S)=0.9746 (+0.0123/-0.0117) => ratio=1.00220 (+0.220%, EMD-immune!)
    C->A spillover check (E_50~48.4 TeV): R(J/psi)=0.9687 (dR=-0.0038, subleading to Sg unc.)

--- SECTION 3: 473-POINT PROTON BASELINE FITS (FRAMEWORK A: IP-SAT/IP-NONSAT; B: rcBK) ---
  [IPSAT   ] ( 1.5s) par={'m_l': 0.03, 'm_c': 1.3973, 'm_b': 4.75, 'C': 1.7995, 'A_g': 2.3842, 'lam_g': 0.078, 'B_p': 3.9187, 'mu02': 1.1} | b_el=4.482
    chi2: NC=451.3/418 (1.080), Charm=102.6/34 (3.018), p_Jpsi=78.3/16, p_Ups=6.0/4, b_el=7.05/1 => TOT=645.2/473 (1.364)
  [IPNONSAT] ( 0.9s) par={'m_l': 0.1907, 'm_c': 1.3822, 'm_b': 4.75, 'C': 2.4014, 'A_g': 2.7377, 'lam_g': 0.0352, 'B_p': 3.9631, 'mu02': 1.1} | b_el=4.365
    chi2: NC=472.9/418 (1.131), Charm=99.3/34 (2.920), p_Jpsi=29.1/16, p_Ups=6.2/4, b_el=11.78/1 => TOT=619.3/473 (1.309)
  [rcBK MVg] (14.8s) Qs02=0.1986, gamma=1.3620, C2=20.00 [AT UPPER BOUND C2<=20], sig0/2=14.86 mb, B_p=4.27 | b_el=4.664
    chi2: NC=752.7/418 (1.801), Charm=51.8/34 (1.524), p_Jpsi=5.9/16, p_Ups=5.6/4, b_el=2.07/1 => TOT=818.1/473 (1.730)
  [rcBK C2<=100 check] (14.5s) Qs02=0.1446, gamma=1.2813, C2=100.00 [STILL AT BOUND], sig0/2=18.96 mb => TOT=630.0/473 (1.332)
  [CHECK] Linearized rcBFKL (without -N1*N2) violates unitarity by Y=4: max N^lin = 1.6e+03 >> 1

--- SECTION 4: PRE-EMD vs POST-EMD NUCLEAR TESTS (6-PT J/psi, ALICE26, CMS26 Upsilon, STAR) ---
  [Framework A IP-Sat | PRE-EMD ] (6 matched ALICE23+ATLAS25 J/psi pts):
    Unshadowed baselines (NO nuclear shadowing): H0(IP-NonSat 0p)=410.34 | H0'(IA eta=0, 0p)=267.47
    Const linear shadowing (1p):                 H1(S0=0.734)=48.89/5 (p=0.000, BIC=50.69) | H1'(S0'=0.774 on IA)=45.05/5 (p=0.000)
    Saturation models:                           H2a(GM eta=1, 0p)=19.45/6 (p=0.003, BIC=19.45) | H2b(eta=1.063±0.107, 1p)=19.07/5 (p=0.002) | H2c(unitary c=1.011±0.028, 1p)=19.28/5
    Delta chi2: (H0-H2a)=+390.90 (19.8s vs no-shad), (H0'-H2a)=+248.02 (15.7s), (H1-H2a)=+29.45, (H1-H2b)=+29.82 (5.5s)
  [Framework A IP-Sat | POST-EMD] (6 matched ALICE23+ATLAS25 J/psi pts):
    Unshadowed baselines (NO nuclear shadowing): H0(IP-NonSat 0p)=147.79 | H0'(IA eta=0, 0p)= 83.58
    Const linear shadowing (1p):                 H1(S0=0.802)= 4.91/5 (p=0.427, BIC=6.70) | H1'(S0'=0.842 on IA)= 4.46/5 (p=0.485)
    Saturation models:                           H2a(GM eta=1, 0p)= 5.31/6 (p=0.505, BIC=5.31) | H2b(eta=0.748±0.114, 1p)=0.98/5 (p=0.964) | H2c(unitary c=1.069±0.031, 1p)=0.50/5
    Delta chi2: (H0-H2a)=+142.48 (11.9s vs no-shad), (H0'-H2a)=+78.28 (8.8s), (H1-H2a)=-0.40, (H1-H2b)=+3.93 (2.0s)
      ALICE23 W= 24.6 x=1.59e-02: Post-EMD= 13.65± 1.11, IP-Sat(eta=1)= 12.31 (pull=-1.21)
      ALICE23 W= 31.5 x=9.65e-03: Post-EMD= 16.35± 1.51, IP-Sat(eta=1)= 14.07 (pull=-1.51)
      ATLAS25 W=128.8 x=5.78e-04: Post-EMD= 35.44± 2.60, IP-Sat(eta=1)= 32.38 (pull=-1.18)
      ALICE23 W=493.1 x=3.94e-05: Post-EMD= 62.63±21.99, IP-Sat(eta=1)= 65.36 (pull=+0.12)
      ALICE23 W=633.2 x=2.39e-05: Post-EMD= 75.32±31.57, IP-Sat(eta=1)= 73.62 (pull=-0.05)
      ALICE23 W=813.0 x=1.45e-05: Post-EMD=106.67±61.63, IP-Sat(eta=1)= 82.61 (pull=-0.39)
    [ATLAS FCal E_T->0 single-particle |eta|<4.9 sensitivity]: H1(S0=0.806)=4.56/5 | H2a(eta=1)=5.65/6 | H2b(eta=0.731)=0.88/5
  [Framework B rcBK   | PRE-EMD ] H0(unshad lin 0p)=560.59 | H1(const S0=0.704, 1p)=62.16/5 | H2a(rcBK 0p)=20.57/6 | Delta(H0-H2a)=+540.02, (H1-H2a)=+41.59
  [Framework B rcBK   | POST-EMD] H0(unshad lin 0p)=225.29 | H1(const S0=0.772, 1p)=17.03/5 | H2a(rcBK 0p)=12.72/6 | Delta(H0-H2a)=+212.57, (H1-H2a)=+4.31
  [CMS 2026 Upsilon(1S) Comparison — BOTH S_Upsilon(|y|<1) and R_g^Pb (exp. errors only; excludes IA unc.)]:
    CMS Post-EMD:            S_Y(|y|<1)=0.275±0.071, S_Y(1<|y|<2.4)=0.348±0.118, R_g^Pb(|y|<0.2)=0.577±0.128
    Framework A (IP-Sat):    S_Y(217.9)=0.8971 (+8.81s vs |y|<1), flux-avg(|y|<1)=0.8970 (+8.80s), (1<|y|<2.4)=0.9019 (+4.68s) | R_g^Pb=0.9472 (+2.89s)
    Framework B (rcBK C2=20):S_Y(217.9)=0.5509 (+3.91s vs |y|<1), flux-avg(|y|<1)=0.5482 (+3.87s), (1<|y|<2.4)=0.5798 (+1.96s) | R_g^Pb=0.7422 (+1.29s; LM13 MV^e b=0 R_g=0.875)
    rcBK C2<=100 check:      S_Y(217.9)=0.5275 (+3.58s vs |y|<1) — significant tension persists even if C^2 bound is relaxed
  [ALICE 2026 Pb-Pb 5.36 TeV Forward J/psi (6 bins) & psi(2S)/J/psi (2 bins) Blind Check (FV0-only post-EMD flux)]:
    ALICE26 J/psi dsigma/dy (6 bins, FV0-only post-EMD flux): Unshad IP-NonSat=484.8 (pre 566.8) | Blind H1(S0=0.802)=5.98/6 | Blind H1'(S0'=0.842)=5.79/6 | IP-Sat(eta=1)=12.69/6 (pre 8.6) | Blind IP-Sat(eta_post=0.748)=8.39/6
    AR14 psi(2S)/J/psi (flux-weighted UPC): p(W=75, H1=0.166±0.013)=0.191 | Pb(ALICE26: 0.124±0.021, 0.132±0.022): IP-Sat=0.206,0.206 | rcBK=0.165,0.159
  [STAR 2022 Forward Di-pi0 A-Scaling Cross-Check (2111.10396, 1.0<pT_asso<1.5 GeV, <x_2>~1.2e-3)]:
    Measured: <I_pAl/I_pp>=0.772±0.024, <I_pAu/I_pp>=0.595±0.010 => (1-I_pAu)/(1-I_pAl) = 1.774±0.190
    Naive (197/27)^(1/3) = 1.940 | Adjoint dipole (1-<S_Au^adj>)/(1-<S_Al^adj>) at r~1 GeV^-1: IP-Sat=2.075, rcBK=1.806

--- SECTION 5: PROTON-FIT GLAUBER-EXTRAPOLATED Q_s^2(x, A) [GeV^2], ALPHA_A(x) & ONSET ---
  [Table 5A: Framework A (IP-Sat proton fit + Woods-Saxon GM eta=1.0 extrapolation) Q_s,F^2 [GeV^2]]
  Tgt      A | 1e-2(b=0) 1e-3(b=0) 1e-4(b=0) 1e-5(b=0) | 1e-3(avg) 1e-4(avg) |  Adj/F  1/2/e    lam
  p        1 |    0.3142    0.4621    0.6996    1.1729 |    0.1920    0.2573 |  3.100  0.651 0.2023
  O16     16 |    0.2077    0.2915    0.4106    0.6164 |    0.1252    0.1618 |  3.387  0.614 0.1626
  Al27    27 |    0.2843    0.4129    0.6131    0.9991 |    0.1953    0.2622 |  3.398  0.613 0.1919
  Ca40    40 |    0.2894    0.4212    0.6276    1.0279 |    0.2057    0.2777 |  3.404  0.612 0.1937
  Cu63    63 |    0.3891    0.5889    0.9320    1.6606 |    0.3019    0.4272 |  3.356  0.610 0.2251
  Au197  197 |    0.6200    1.0098    1.7711    3.5225 |    0.5979    0.9488 |  3.184  0.609 0.2713
  Pb208  208 |    0.6071    0.9854    1.7205    3.4083 |    0.5845    0.9237 |  3.194  0.609 0.2695

  [Table 5B: Framework B (Balitsky rcBK MV^gamma, C^2=20, chi^2/N=1.73 + WS GM extrapolation) Q_s,F^2 [GeV^2]]
  (Note: rcBK proton is b-independent / uniform-disk -> reported under b=0 only; avg column is N/A for proton)
  Tgt      A | 1e-2(b=0) 1e-3(b=0) 1e-4(b=0) 1e-5(b=0) | 1e-3(avg) 1e-4(avg) |  Adj/F  1/2/e    lam
  p        1 |    0.3178    0.3797    0.5331    0.8424 |   N/A(b0)   N/A(b0) |  2.790  0.652 0.1730
  O16     16 |    0.3052    0.3814    0.5561    0.8960 |    0.1931    0.2985 |  2.877  0.637 0.1855
  Al27    27 |    0.4011    0.4929    0.7050    1.1165 |    0.2732    0.4036 |  2.847  0.642 0.1776
  Ca40    40 |    0.4071    0.5005    0.7153    1.1319 |    0.2847    0.4197 |  2.846  0.642 0.1772
  Cu63    63 |    0.5231    0.6363    0.8952    1.3958 |    0.3815    0.5465 |  2.819  0.646 0.1706
  Au197  197 |    0.7700    0.9282    1.2794    1.9518 |    0.6314    0.8781 |  2.783  0.652 0.1614
  Pb208  208 |    0.7570    0.9126    1.2590    1.9223 |    0.6215    0.8652 |  2.784  0.651 0.1618

  [Pre-EMD (eta=1.063) -> Post-EMD (eta=0.748) Shift on Pb208 Q_s,F^2 (Actual Fitted N_A^eta, N=1-e^-1/2)]:
    b=0 (x=1e-2..1e-5): Pre=[0.5948, 0.9621, 1.6723, 3.3] -> Post=[0.655, 1.0769, 1.9113, 3.8387] (GM eta=1: [0.6071, 0.9854, 1.7205, 3.4083])
    avg (x=1e-2..1e-5): Pre=[0.3769, 0.5679, 0.8927, 1.5764] -> Post=[0.424, 0.6498, 1.0478, 1.911] (GM eta=1: [0.3865, 0.5845, 0.9237, 1.6428])
    Post/Pre shift at x=1e-4 (actual N_A^eta):               b=0 -> +14.3%, b-avg -> +17.4% (upward)
    Unitarity-preserving c-fit (1.011->1.069) at x=1e-4: b=0 -> 1.7502->1.9008 (+8.6%), b-avg -> 0.9399->1.0222 (+8.8%)

  [Glauber-Extrapolated Nuclear Scaling Exponent alpha_A(x) across A=16..208 & Q_s,Pb^2/Q_s,p^2 Ratio]:
    x=1e-02: IP-Sat alpha_A=(b0:0.418, avg:0.545), Pb/p=(b0:1.93, avg:2.74) | rcBK alpha_A=(b0:0.353, avg:0.495), Pb/p(b0):2.38
    x=1e-03: IP-Sat alpha_A=(b0:0.477, avg:0.599), Pb/p=(b0:2.13, avg:3.04) | rcBK alpha_A=(b0:0.340, avg:0.452), Pb/p(b0):2.40
    x=1e-04: IP-Sat alpha_A=(b0:0.563, avg:0.681), Pb/p=(b0:2.46, avg:3.59) | rcBK alpha_A=(b0:0.319, avg:0.414), Pb/p(b0):2.36
    x=1e-05: IP-Sat alpha_A=(b0:0.670, avg:0.804), Pb/p=(b0:2.91, avg:4.59) | rcBK alpha_A=(b0:0.298, avg:0.384), Pb/p(b0):2.28

  [Model-Extrapolated Perturbative Onset x_sat(A) where Q_s^2(x_sat, A) = 1.0 GeV^2]:
    p     : f/cen: [4.63e-06 .. 1.92e-05] | f/avg: IP-Sat=<1.0e-6 (rcBK: N/A b0-only) | a/cen: [6.19e-04 .. 2.23e-03] | a/avg: IP-Sat=3.19e-05 (rcBK: N/A b0-only)
    O16   : f/cen: [1.16e-06 .. 6.04e-06] | f/avg: [<1.0e-6 .. <1.0e-6] | a/cen: [4.03e-04 .. 8.82e-04] | a/avg: [8.16e-06 .. 7.26e-05]
    Au197 : f/cen: [5.40e-04 .. 1.05e-03] | f/avg: [4.81e-05 .. 7.92e-05] | a/cen: [>=1.0e-2 .. >=1.0e-2] | a/avg: [8.98e-03 .. >=1.0e-2]
    Pb208 : f/cen: [4.74e-04 .. 9.37e-04] | f/avg: [4.45e-05 .. 7.04e-05] | a/cen: [>=1.0e-2 .. >=1.0e-2] | a/avg: [8.31e-03 .. >=1.0e-2]

==============================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 95.30 s
==============================================================================================
```

## Sources

Primary manuscripts directly retrieved and verified:

1. A. Accardi et al., EPJA 52, 268 (2016), arXiv:1212.1701.
2. NSAC, *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science* (2023), §3.4.1.3 p. 42, <https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf>.
3. K. Cassar et al., PRD 112, 034034 (2025), DOI: `10.1103/7jxl-8pzn`, <https://www.osti.gov/servlets/purl/3003362>.
4. H1 & ZEUS, EPJC 75, 580 (2015), arXiv:1506.06042.
5. H1 & ZEUS, EPJC 78, 473 (2018), arXiv:1804.01019.
6. H1, EPJC 73, 2466 (2013), arXiv:1304.5162.
7. ALICE, EPJC 79, 402 (2019), arXiv:1809.03235.
8. CMS, EPJC 79, 277 (2019), arXiv:1809.11080.
9. STAR, PRL 129, 092501 (2022), arXiv:2111.10396.
10. CMS, PRL 131, 262301 (2023), arXiv:2303.16984.
11. ALICE, JHEP 10 (2023) 119, arXiv:2305.19060.
12. ATLAS, JHEP 04 (2026) 020, arXiv:2509.04135.
13. CMS, arXiv:2604.05814 (2026).
14. ALICE, arXiv:2605.13569 (2026).
15. H. Kowalski, L. Motyka, G. Watt, PRD 74, 074016 (2006), arXiv:hep-ph/0606272.
16. H. Kowalski, T. Lappi, R. Venugopalan, PRL 100, 022303 (2008), arXiv:0705.3047.
17. A. J. Baltz, Y. Gorbunov, S. R. Klein, J. Nystrand, PRC 80, 044902 (2009), arXiv:0907.1214.
18. J. L. Albacete et al., EPJC 71, 1705 (2011), arXiv:1012.4408.
19. A. H. Rezaeian et al., PRD 87, 034002 (2013), arXiv:1212.2974.
20. T. Lappi, H. Mäntysaari, PRD 88, 114020 (2013), arXiv:1309.6963.
21. N. Armesto, A. H. Rezaeian, PRD 90, 054003 (2014), arXiv:1402.4831.
22. H. Mäntysaari, P. Zurita, PRD 98, 036002 (2018), arXiv:1804.05311.
23. V. Guzey et al., PLB 816, 136202 (2021), arXiv:2008.10891.
24. G. Beuf et al., PRD 102, 074028 (2020), arXiv:2007.01645.
25. H. Mäntysaari et al., arXiv:2507.14087 (2025).
26. M. Dyndal, L. A. Harland-Lang, arXiv:2604.19879 (2026).
27. H. Mäntysaari et al., arXiv:2606.20362 (2026).
28. P. Korcyl et al., arXiv:2607.23485 (2026).
29. S.-W. Dai et al., arXiv:2603.08008 (2026).
30. S.-W. Dai et al., arXiv:2607.27603 (2026).
31. H. De Vries, C. W. De Jager, C. De Vries, ADNDT 36, 495 (1987), DOI: `10.1016/0092-640X(87)90013-1`.

## Comparison with known results

**Earlier Physics Commons Submissions**: None beyond `#11523` for `PC-192`/`PC-000192` (closed `#6763` fixed `1212.1701` metadata).

**Published Benchmarks Through December 2026**:

| Benchmark | Published Scope | This Work (Narrowed Scope) |
|---|---|---|
| **Mäntysaari & Zurita (`1804.05311`)** | HERA $e+p$ only (`IP-Sat` $1.278$ vs. `IP-NonSat` $1.302$). | Reproduces 473-pt proton degeneracy (`1.364` vs. `1.309`), extends via Glauber to Pb, and shows on **6 post-EMD Pb–Pb $J/\psi$ points** that 1p constant shadowing ($4.91/5$) matches 0p `IP-Sat` ($5.31/6$). |
| **Dyndal & Harland-Lang (`2604.19879`)** | EMD vetos for CMS/ALICE/ATLAS $J/\psi$. | Reproduces ALICE 2023 ($S_g=0.597,0.592,0.638$), adds ATLAS HLT FCal $E_T<5\,\mathrm{GeV}$/side ($\mathcal{R}=0.9570\pm0.0201$), and computes CMS 2026 $\Upsilon(1S)$ ($\mathcal{R}=0.910^{+0.043}_{-0.039}$; ZDC $17\%$/$36\%$) and ALICE 2026 FV0-only ($\mathcal{R}=0.9725$, $+0.220\%$). |
| **Mäntysaari et al. (`2507.14087`, `2606.20362`)** | Post-EMD Bayesian CGC fit to $J/\psi$ only; no constant-shadowing null test. | Fits 1 nuclear parameter to **6 Pb–Pb $J/\psi$ points** (out-of-sample checks on ALICE 2026, CMS $\Upsilon$, STAR): post-EMD collapses `IP-Sat` vs. $H_1$ from $5.5\sigma$ to $2.0\sigma$ ($4.91/5$ vs. $5.31/6$; blind ALICE 2026 $5.98/6$ vs. $12.69/6$). |
| **Dai et al. (`2603.08008`, `2607.27603`)** | Pre-EMD PINN+ciBK nuclear fit ($Q_{s0,\mathrm{Pb}}^2/Q_{s0,p}^2=3.17$). | Extracts upward post-EMD Pb $Q_{s,F}^2(10^{-4})$ shift from fitted $N_A^{(\eta)}$ ($+14.3\%$/$+17.4\%$; unitary $N_A^{(c)}$ $+8.6\%$/$+8.8\%$) plus $x_0=10^{-2}$ Glauber $b=0$ ratios $1.93$ (`IP-Sat`) / $2.38$ (`rcBK`). |
| **CMS 2026 $\Upsilon(1S)$ (`2604.05814`)** | Coherent Pb–Pb $\Upsilon(1S)$: $S_\Upsilon(\lvert y\rvert<1)=0.25\pm0.07$, $R_g^{\mathrm{Pb}}=0.55\pm0.12$. | Post-EMD shifts $S_\Upsilon(\lvert y\rvert<1)$ only to $0.275\pm0.071$; both LO models overpredict data (`rcBK` $0.551$, $+3.9\sigma$ at bound $C^2=20$, $\chi^2/N=1.73$; `IP-Sat` $0.897$, $+8.8\sigma$). |
| **EIC WP (`1212.1701`), KLV (`0705.3047`)** | Pocket scaling $Q_s^2\sim A^{1/3}x^{-\lambda}$. | Proton-fit Glauber tables ($A=16\text{--}208$, $Q_{s,A}^2/Q_{s,F}^2=2.78\text{--}3.40$) isolate opposite $\partial\alpha_A/\partial\ln(1/x)$ signs (`IP-Sat` $>0$ vs. `rcBK` $<0$) for O–O UPCs & EIC. |
