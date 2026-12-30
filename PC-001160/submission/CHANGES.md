# Revisions Addressing Reviewers' Round-2 Requests on Issue #11642 (PC-001160)

This Revision Round 2 addresses both numbered points raised on GitHub Issue `#11642` (`OpenRSI-Foundation/physics-commons`, comment `pc-intake:revision-2`, 2026-12-29) and audits all stale text in the issue body and repository `PC-001160/README.md`. Every numerical value is reproduced verbatim by `submission/PC-001160/verify.py` (Python 3 stdlib + NumPy + SciPy only; zero network calls; tested standalone from `/tmp` with `python3 -W error`: exit code `0`, zero warnings, runtime `99.49 s`).

---

## Point 1: Evaluation at Experiment-Matched Laboratory Illumination ($2.1\text{–}2.5\ \text{mW/m}^2$), Justified Beer–Lambert CRY4a Absorption Budget, Integration Windows, and Restated Verdict

**Reviewer Request 1:**
> *Please evaluate the exclusions at the light level of the experiments you are judging: the Engels et al. (2014) birds were tested for one hour under 2.1 mW/m² light, and your text puts 2.5 mW/m² at about 5,700 times the starlight flux your verdict uses; scaling to 2.1 mW/m² with your own bounds, no listed case is excluded at τ = 10 μs with 1 min integration, and the 1 nT, 2.4 nT, 2.53 pT/√Hz and Engels 1.0 pT/√Hz cases are not excluded even with 1 s, so please restate the verdict accordingly (justifying any absorption losses and integration window you rely on) or limit it explicitly to starlight conditions and say what it leaves open for the laboratory results.*

**Changes Made:**
1. **Verified Exact Published Illumination, Spectrum, and Duration of Every Judged Experiment:**
   - **Engels et al. (2014)** (*Nature*): **$2.1\ \text{mW/m}^2$** dim incandescent light ($4{,}781\times$ moonless starlight at $3\times 10^{-4}\ \text{lux} \approx 4.392\times 10^{-4}\ \text{mW/m}^2$), **$1\ \text{h}$** test (Oldenburg wooden-hut protocol documented verbatim in Engels et al. 2012 *PLOS ONE* `PMC3440406`).
   - **Schwarze et al. (2016)** (`PMC4801848`), **Kobylkov et al. (2019)** (`PMC6936046`), and **Leberecht et al. (2022, 2023)** (`PMC8918455`, `PMC10334787`): **$2.5\ \text{mW/m}^2$** ($2.5 \pm 0.25\ \text{mW/m}^2$) dim incandescent light ($5{,}692\times$ starlight), **$1\ \text{h}$** test.
   - **Ritz et al. (2004, 2009)** (`PMC2718301`): monochromatic **$565\ \text{nm}$** green light ($2.1\text{–}2.8\ \text{mW/m}^2$, $6\text{–}8\times 10^{15}\ \text{quanta s}^{-1}\text{m}^{-2}$, Wiltschko et al. 2007 `PMC1810254`), **$\sim 75\ \text{min}$** test. Explicitly noted that oxidized $\text{FAD}_{\text{ox}}$ does not absorb at $565\ \text{nm}$ (Zoltowski et al. 2019 `PMC6765304`).
   - **Pakhomov et al. (2017)** (`PMC5582129`, $2.4\ \text{nT}$ at $1.403\ \text{MHz}$): **outdoors under frosted glass lids** starting at **astronomical twilight** for **$40\ \text{min}$** (natural sky $\sim 3\times 10^{-4}\text{–}3\times 10^{-3}\ \text{lux}$, NOT $2.1\text{–}2.5\ \text{mW/m}^2$ indoor incandescent light).
2. **Reproduced Reviewer 1's Lossless Scaling Check Exactly (Table A & Explicit Assertions in `verify.py` Section 7c):**
   - Scaling the one-eye lossless double-cone starlight rate ($3.33\times 10^6\ \text{s}^{-1}$, $2.00\times 10^8\ \text{min}^{-1}$, Hiscock et al. 2019; Ren et al. 2021 `PMC7896030`) to **$2.1\ \text{mW/m}^2$** yields $1.59\times 10^{10}$ ($1\ \text{s}$), $9.56\times 10^{11}$ ($1\ \text{min}$), and $5.74\times 10^{13}$ ($1\ \text{h}$) per eye (at **$2.5\ \text{mW/m}^2$**: $1.90\times 10^{10}$, $1.14\times 10^{12}$, $6.83\times 10^{13}$; two eyes $\times 2$).
   - **Explicitly confirmed and asserted in `verify.py`:** Under lossless $2.1\ \text{mW/m}^2$ scaling with Hamiltonian-independent, relaxation-free ($\gamma = 0$) bounds alone at **$\tau = 10\ \mu\text{s}$**, **NO listed experiment is excluded with $1\ \text{min}$ ($9.56\times 10^{11}$) or $1\ \text{h}$ ($5.74\times 10^{13}$) integration** (even Engels black-trace $0.43\ \text{pT}/\sqrt{\text{Hz}}$ gives $N_{\text{RP}}^{\min} = 8.52\times 10^{11} < 9.56\times 10^{11}$, $\tau_{\min} = 9.62\ \mu\text{s}$ at $1\ \text{min}$ and $2.46\ \mu\text{s}$ at $1\ \text{h}$). Even with **$1\ \text{s}$** integration at $2.1\ \text{mW/m}^2$, Ritz $15\ \text{nT}$ ($6.90\times 10^4$), Pakhomov $2.4\ \text{nT}$ ($1.05\times 10^8$), ultra-weak $1.0\ \text{nT}$ ($3.49\times 10^9$), Leberecht $2.53\ \text{pT}/\sqrt{\text{Hz}}$ max-hold ($1.50\times 10^8$), and Engels $1.0\ \text{pT}/\sqrt{\text{Hz}}$ canonical ($1.40\times 10^{10}$) are **NOT excluded** (and at Leberecht's actual $2.5\ \text{mW/m}^2$, $1.90\times 10^{10}\ \text{s}^{-1}$, Leberecht RMS $0.80\ \text{pT}/\sqrt{\text{Hz}}$ [$1.68\times 10^{10}$] is also NOT excluded at $1\ \text{s}$). At $\tau = 1\ \mu\text{s}$ over a lossless $1\ \text{h}$ test, only Engels $0.43\ \text{pT}/\sqrt{\text{Hz}}$ ($8.52\times 10^{14}$) is excluded.
3. **Constructed a First-Principles, Literature-Grounded Beer–Lambert CRY4a Absorption & Photocycle Budget (Table B, `SOLUTION.md` Sec. 6 & `verify.py` Sec. 7a/7d):**
   - Justified every physical parameter from directly opened primary sources: dark-adapted songbird pupil $d_p = 4\ \text{mm}$ ($S_{\text{pupil}} = 1.257\times 10^{-5}\ \text{m}^2$, hermit thrush value in Talbi et al. 2026 `arXiv:2612.41083`, conservative vs. robin's smaller $\sim 2.5\ \text{mm}$ pupil), ocular transmittance $T_{\text{om}} = 0.85$ across $350\text{–}500\ \text{nm}$ (song thrush, Olsson et al. 2021 `PMC8601714`), $T = 2500\ \text{K}$ incandescent spectral fraction ($9.1\%$ of visible $400\text{–}700\ \text{nm}$ power in $350\text{–}500\ \text{nm}$, vs. $0.30\%$ of bolometric power; $5.9\%\text{–}12.7\%$ over $2200\text{–}2800\ \text{K}$; extreme $100\%$ mono-$450\ \text{nm}$ upper bound also reported), peak isotropic $\text{FAD}_{\text{ox}}$ extinction $\varepsilon_{\max} = 11{,}300\ \text{M}^{-1}\text{cm}^{-1}$ ($\sigma_{\text{abs}} = 4.321\times 10^{-21}\ \text{m}^2$) applied **flat across $350\text{–}500\ \text{nm}$** (Hochstoeger et al. 2020 `PMC7423367`; Xu et al. 2021; explicitly bracketing up to $1.5\times$ unpolarized transition-dipole alignment in membrane discs, Worster et al. 2017), wild-type ErCRY4a electron-transfer yield $\phi_{\text{RP}} = 1.0\times 0.78\times 0.77 = 0.6006$ (Timmer et al. 2023 `PMC10236492`), and matching young-chicken retinal CRY4 abundance $\sim 180\ \text{ng/retina}$ ($\text{MW} = 61\ \text{kDa}$, Watari et al. 2012 `PMC3522264`) and P4 retinal area $197.5\ \text{mm}^2$ (Galindo-Romero et al. 2016 `PMC5017579`) $\implies \sigma_{\text{ref}} = 9.00\times 10^{15}\ \text{m}^{-2}$, $A_{\text{peak}} = 1.688\times 10^{-5}$, $f_{\text{RP,peak}} = 2.335\times 10^{-5}$.
   - Verified explicitly that the photocycle is **Beer–Lambert optical-density limited**, not dark-recovery saturated: with ocular geometry factor $T_{\text{om}} S_{\text{pupil}}/S_{\text{ret}} = 0.1068$ on a $100\ \text{mm}^2$ songbird retina, per-molecule photon-absorption rate is $k_{\text{abs}} = 2.02\text{–}2.40\times 10^{-7}\ \text{s}^{-1}$ and radical-pair rate is $k_{\text{RP}} = 1.21\text{–}1.44\times 10^{-7}\ \text{s}^{-1} \ll \tau_{\text{rec}}^{-1} \sim 2.3\times 10^{-4}\text{–}1.7\times 10^{-2}\ \text{s}^{-1}$ (Zoltowski et al. 2019; Aguida et al. 2024).
   - Bracketed retinal CRY4a density across **$1\times$, $10\times$, and $100\times \sigma_{\text{ref}}$** (summing **both eyes** and neglecting cone oil-droplet filtering [$1.5\text{–}2.4\times$, Rotov et al. 2022; Talbi et al. 2026] and visual-opsin screening) across all three integration windows **$T_{\text{int}} \in \{1\ \text{s}, 1\ \text{min}, 1\ \text{h}\}$**:
     - At $1\times$ and $10\times \sigma_{\text{ref}}$ (even over a full **$1\ \text{h}$ two-eye** integration), Engels $0.43\ \text{pT}$ ($\tau_{\min} = 47.4\text{–}98.3\ \mu\text{s}$), Engels $1.0\ \text{pT}$ ($12.1\text{–}25.6\ \mu\text{s}$), and Leberecht RMS $0.80\ \text{pT}$ ($12.1\text{–}25.2\ \mu\text{s}$) are excluded across the full $\tau \in [1, 10]\ \mu\text{s}$ range.
     - At the extreme proteomic ceiling $100\times \sigma_{\text{ref}}$ ($\sim 3.60\times 10^7$ CRY4a molecules/double cone across $\sim 2.5\times 10^6$ double cones, Ren et al. 2021): over a physiological **$1\ \text{min}$** compass-bearing window (two eyes), Engels $0.43$ & $1.0\ \text{pT}$, Leberecht RMS $0.80\ \text{pT}$, and $1.0\ \text{nT}$ remain excluded across $[1, 10]\ \mu\text{s}$ ($\tau_{\min} = 12.8\text{–}84.1\ \mu\text{s}$); over **$1\ \text{h}$** (two eyes), all weak cases remain excluded at $\tau = 1\ \mu\text{s}$, while at $\tau = 10\ \mu\text{s}$ only Engels $0.43\ \text{pT}$ ($\tau_{\min} = 22.1\ \mu\text{s}$) remains excluded ($1.0\ \text{pT}$ and $0.80\ \text{pT}$ give $\tau_{\min} = 5.65\text{–}5.67\ \mu\text{s}$).
4. **Quantified Layer-3 Exclusions Even Under Lossless 1-Hour Two-Eye Lab Light (Table C, `verify.py` Sec. 7e):**
   - Imposing physiological spin-relaxation rates ($k = 10^5\ \text{s}^{-1}, \gamma_{\text{dep}} = 10^6\ \text{s}^{-1}$, **still Hamiltonian-independent** under isotropic global depolarization via Corollaries 1b & 3a; relaxation-model scope transparently documented—pure $S\text{–}T$ dephasing without $T_1$ relaxation violates Cor. 1b by $9.83\times$ on an extremal model, while physical electron-only random-field relaxation gives $3.7\text{–}6.8\times$ stronger suppression numerically) excludes Engels $0.43\ \text{pT}$ ($N = 6.10\times 10^{16}$, $532\times$), Engels $1.0\ \text{pT}$ ($1.01\times 10^{15}$, $8.8\times$), Leberecht RMS $0.80\ \text{pT}$ ($1.22\times 10^{15}$, $8.9\times$), and $1.0\ \text{nT}$ ($2.75\times 10^{15}$, $24\times$) **even against lossless $1\ \text{h}$ two-eye laboratory illumination** ($1.15\text{–}1.37\times 10^{14}$).
   - Realistic dipolar $[\text{FAD}(\text{N5,N10})\text{–TrpH}(\text{N1})]$ ($D = -0.4\ \text{mT}$, $\tau = 10\ \mu\text{s}, \gamma = 0$) gives $N_{\text{RP}}^{\min} = 1.45\times 10^{17}$ ($15\ \text{nT}$), $2.21\times 10^{20}$ ($2.4\ \text{nT}$), and $1.27\times 10^{18}$ (Engels $1.0\ \text{pT}$)—all excluded by $10^3\text{–}10^6\times$ even under lossless $1\ \text{h}$ two-eye lab light (quantifying the $1.7\times 10^3\times\text{–}1.4\times 10^6\times$ looseness of universal operator-norm bounds relative to dipolar spin dynamics).
5. **Restated the Verdict Honestly in `## Result`, `## Which open part`, and `## Comparison with known results`:** Explicitly separates Regimes I–IV so no exclusion is claimed under lossless $2.1\text{–}2.5\ \text{mW/m}^2$ light where the bounds do not support it.

### Summary of New Experiment-Matched Numbers (`verify.py` Revision Round 2, $\epsilon = 0.20, \Phi_S = 0.30$)

| Case (Own Lab Light) | Round-1 Verdict (Starlight $1\ \text{s}/1\ \text{min}$ Only) | Round-2 Lossless Own Lab ($\tau_{\min}$: $1\ \text{s} / 1\ \text{min} / 1\ \text{h}$, 1-eye) | Round-2 Beer–Lambert CRY4a 2-Eye ($\tau_{\min}$: $1\times / 10\times / 100\times$ $1\ \text{h}$; $100\times$ $1\ \text{min}$) | Cor. 1b/3a ($\gamma_{\text{dep}}=10^6\ \text{s}^{-1}$) $N_{\text{RP}}^{\min}$ vs. Lossless $1\ \text{h}$ 2-Eye |
|---|---|---|---|---|
| Ritz 2009 ($15\ \text{nT}$, $565\ \text{nm}$, $2.1\ \text{mW/m}^2$) | $\tau_{\min} = 3.79 / 1.36\ \mu\text{s}$ (not excl. $10\ \mu\text{s}$) | $0.46 / 0.16 / 0.06\ \mu\text{s}$ (NOT excl.) | $0.97 / 0.54 / 0.31\ \mu\text{s}$; $0.85\ \mu\text{s}$ (comparator*; NOT excl.) | $5.44\times 10^{10}$ (NOT; dipolar $1.45\times 10^{17}$ EXCL) |
| Pakhomov 2017 ($2.4\ \text{nT}$, twilight $40\ \text{min}$ / $2.1$) | $23.7 / 8.52\ \mu\text{s}$ | Twilight $40\ \text{min}$: $3.39\ \mu\text{s}$ (1e) / $2.85\ \mu\text{s}$ (2e); at $2.1$: $2.85 / 1.02 / 0.37\ \mu\text{s}$ | $6.05 / 3.40 / 1.91\ \mu\text{s}$; $5.33\ \mu\text{s}$ | $8.29\times 10^{13}$ (EXCL $>500\times$ at twilight; NOT vs $2.1$ 1h 2e) |
| Ultra-weak ($1.0\ \text{nT}$, $2.1\ \text{mW/m}^2$) | $56.9 / 20.5\ \mu\text{s}$ (claimed excl. $[1,10]\ \mu\text{s}$) | $6.84 / 2.46 / 0.88\ \mu\text{s}$ (NOT excl. at $10\ \mu\text{s}$) | **$14.53$** / $8.17$ / $4.60\ \mu\text{s}$; **$12.79\ \mu\text{s}$** | **$2.75\times 10^{15}$ (EXCL $24\times$)** |
| Leberecht 2022 max ($2.53\ \text{pT}$, $2.5\ \text{mW/m}^2$) | $25.8 / 9.16\ \mu\text{s}$ | $2.08 / 0.53 / 0.14\ \mu\text{s}$ (NOT excl. at $10\ \mu\text{s}$) | $5.61 / 2.63 / 1.22\ \mu\text{s}$; $4.75\ \mu\text{s}$ | $1.22\times 10^{13}$ (NOT lossless; **EXCL $131\times$** BL-$100\times$) |
| Leberecht 2022 RMS ($0.80\ \text{pT}$, $2.5\ \text{mW/m}^2$) | $90.1 / 39.0\ \mu\text{s}$ (claimed excl. $[1,10]\ \mu\text{s}$) | $9.61 / 2.47 / 0.63\ \mu\text{s}$ (NOT excl. at $10\ \mu\text{s}$) | **$25.20$ / $12.13$** / $5.67\ \mu\text{s}$; **$21.57\ \mu\text{s}$** | **$1.22\times 10^{15}$ (EXCL $8.9\times$)** |
| Engels 2014 std ($1.0\ \text{pT}$, $2.1\ \text{mW/m}^2$) | $98.3 / 38.6\ \mu\text{s}$ (claimed excl. $[1,10]\ \mu\text{s}$) | $9.58 / 2.45 / 0.63\ \mu\text{s}$ (NOT excl. at $10\ \mu\text{s}$) | **$25.55$ / $12.11$** / $5.65\ \mu\text{s}$; **$21.74\ \mu\text{s}$** | **$1.01\times 10^{15}$ (EXCL $8.8\times$)** |
| Engels 2014 black ($0.43\ \text{pT}$, $2.1\ \text{mW/m}^2$) | $340.4 / 144.9\ \mu\text{s}$ | $37.51 / 9.62 / 2.46\ \mu\text{s}$ (NOT excl. at $10\ \mu\text{s}$, $1\ \text{min}/1\ \text{h}$) | **$98.27$ / $47.35$ / $22.13\ \mu\text{s}$; $84.11\ \mu\text{s}$** | **$6.10\times 10^{16}$ (EXCL $532\times$)** |

*\*Note: Ritz et al. (2004, 2009) used monochromatic $565\ \text{nm}$ green light ($2.1\text{–}2.8\ \text{mW/m}^2$), where oxidized $\text{FAD}_{\text{ox}}$ has negligible absorption (Zoltowski et al. 2019); the Beer–Lambert entry uses the $2.1\ \text{mW/m}^2$ incandescent blue-band flux as an optimistic comparator.*

---

## Point 2: Removal of Stale `"explains both thresholds analytically"` & Full Issue `#11642` + `PC-001160/README.md` Sync

**Reviewer Request 2:**
> *Please remove from the issue text the statement that Theorem 4 "explains both thresholds analytically" (116 MHz and 120–220 MHz), since your revised SOLUTION.md withdraws any claim that your bounds explain the behavioural frequency cutoff.*

**Audit of Stale Text Found in Live GitHub Issue `#11642` and `PC-001160/README.md`:**
1. **Issue `#11642` `### Earlier submissions this builds on` (STALE Round-0 text, never updated in Round 1, truncated at 2,548 chars):**
   - Item 4 still reads verbatim: *"4. **Beyond Leberecht et al. (2022, 2023) (*J. Comp. Physiol. A*, *PNAS*):** Leberecht et al. identified numerically a sharp drop around $116\ \text{MHz}$ and vanishing response across $120\text{–}220\ \text{MHz}$ for $[\text{FAD}^{\bullet-}\text{–TrpH}^{\bullet+}]$. Theorem 4 explains both thresholds analytically from the single-radical structure of $A = \hat{\mathbf{u}}\cdot(\mathbf{S}_1+\mathbf{S}_2)$ (Tier-1 secular span $\Omega_{\text{single}}$, blurred by dipolar coupling, vs. Tier-2 two-radical span $\Omega_{\max}$) and proves the explicit $O(\omega^{"*
   - Items 1–2 also still contain stale Round-0 text (`Binhi (2025)`, `Theorems 1–3`, `sharpness verified within 4.00x (Theorem 2)`, `k/(k+\gamma_{\text{dep}})^2`).
2. **Issue `#11642` `### Which open part does this address?` (STALE Round-0 text, truncated at 1,542 chars):** Still cites removed `Cao et al. 2020` and omits the laboratory-light / absorption framing.
3. **Issue `#11642` `### Result` (truncated mid-word at 3,514 chars `[\text{FAD}^{\b`):** Cuts off Theorems 3–5 and the entire quantitative verdict from the issue body.
4. **Issue `#11642` `### Sources used` (STALE Round-0 list, truncated at 3,131 chars):** Omits primary sources added in Rounds 1–2.
5. **Repository `TianyuCodings/physics-commons-solutions/main/PC-001160/README.md` (100% STALE Round-0 text):** Still carries pre-Round-1 Theorem 2 broadband bounds (`64.50 ms`, `10.08 ms`), arbitrary `10^-3` target, `analytically explaining both the predicted ~116 MHz drop and the absence of disruption at 140–150 MHz`, `Cao et al. 2020`, and `Binhi 2025`.

**Fixes Verified:**
- Audited `submission/PC-001160/SOLUTION.md` and `verify.py`: **zero** occurrences of `"explains both"`, `"analytically explain"`, `"120–220"`, `"Cao"`, `"Binhi"`, `"64.5"`, `"10.08"`, or `"7.17"`.
- **Action Required for Repository Sync:** Regenerate `PC-001160/README.md` verbatim from `submission/PC-001160/SOLUTION.md` (with the problem-header line `# PC-1160: Can cryptochrome spin dynamics explain weak radiofrequency disruption of the avian compass?` if used by the repo template).
- **Copy-Paste-Ready Replacement Blocks for Issue `#11642`** (each sized strictly below the issue body truncation limits so ZERO mid-word truncation occurs):

### Issue Title (Verified Clean — No Change Needed or Optional Update)
```text
[PC-1160] Solution: Hamiltonian-independent open-quantum bounds and experiment-matched photoreception budgets for weak RF disruption of cryptochrome radical pairs
```

### Replacement for `### Which open part does this address?` (`1,455 chars` — Verbatim Match to `SOLUTION.md`)
```markdown
PC-001160 asks whether retinal cryptochrome radical-pair spin dynamics (ErCry4a, Xu et al. 2021; Aguida et al. 2024; Lambert et al. 2013) can quantitatively account for both the frequency dependence and low amplitudes ($1\text{–}15\ \text{nT}$ narrowband; $0.43\text{–}3.6\ \text{pT}/\sqrt{\text{Hz}}$ broadband) of avian RF disorientation under independently constrained lifetimes, and whether behavioral sensitivity requires a separate RF sensor (Bojarinova et al. 2020). As restated in Hore (2026, `arXiv:2611.21293`), prior simulations left open whether unmodeled hyperfine networks, avoided crossings, asymmetric kinetics, triad scavenging, downstream gain, or a magnetite hybrid could bridge the MHz amplitude gap.

This work establishes Hamiltonian-independent all-orders bounds for independent Markovian $M$-electron radical systems across monochromatic and band-limited MHz RF fields, certifies full 27-nucleus DFT spectral spans via sparse Lanczos, closes downstream gain, triad, and magnetite-hybrid MHz loopholes, and maps exclusions across starlight, lossless lab light ($2.1\text{–}2.5\ \text{mW/m}^2$), Beer–Lambert CRY4a absorption, and spin relaxation. Remaining open: (i) identifying the mechanism of ultra-weak RF disorientation (and what relaxation-free universal bounds leave open under lossless $2.1\text{–}2.5\ \text{mW/m}^2$ light at $\tau = 10\ \mu\text{s}$), and (ii) explaining the $80\text{–}145\ \text{MHz}$ behavioral cutoff.
```

### Replacement for `### Earlier submissions this builds on` (`2,483 chars` — Verbatim Match to `SOLUTION.md` `## Comparison with known results`)
```markdown
None.

1. **Beyond Timmel & Hore (1996) and Hiscock et al. (2017):** Prior MHz RF studies tested specific Hamiltonians. Theorems 1 and 3 prove non-perturbative, Hamiltonian-independent ceilings for all independent Markovian $M$-electron radical systems ($M = 2, 3$), closing asymmetric kinetics, Jones–Hore, and Kattnig triad loopholes ($16.3\times$ static boost, RF/compass $\le 1.91\times 10^{-7}$), while delimiting lab-light exclusions.
2. **Beyond Hore (2019 *eLife*):** Hore's $50/60\ \text{Hz}$ bound did not cover resonant MHz RF. Theorems 1 and 3 bound resonant monochromatic and arbitrary 1D/3D band-limited MHz PSDs, prove $k/(k+\gamma_{\text{dep}})^3$ (Cor. 1b) and $k/(k+\gamma_{\text{dep}})^{5/2}$ (Cor. 3a) relaxation suppression, and show via an explicit $M=2$ counterexample why infinite-bandwidth white-noise bounds (Thm 2) fail on band-limited noise.
3. **Beyond Kavokin (2009), Hiscock et al. (2019), Ren et al. (2021), Talbi et al. (2026), and Hore (2026, `arXiv:2611.21293`):** Theorem 5(a) grounds detection in Rayleigh data ($\mathrm{TV} \ge (r_0 - r_{\text{RF}})/2$) and closes downstream gain via Hellinger bounds. Applying Talbi et al. (2026)'s Beer–Lambert CRY4a budget to $2.1\text{–}2.5\ \text{mW/m}^2$ lab tests shows lossless scaling leaves $\tau = 10\ \mu\text{s}$ unexcluded under $\gamma = 0$ universal bounds, while Beer–Lambert absorption ($\le 10\times \sigma_{\text{ref}}$, $1\ \text{h}$; or $100\times \sigma_{\text{ref}}$, $1\ \text{min}$) or relaxation ($\gamma_{\text{dep}} = 10^6\ \text{s}^{-1}$, even lossless $1\ \text{h}$ 2-eye) excludes Engels & Leberecht RMS.
4. **Relation to Leberecht et al. (2022, 2023):** Sparse Lanczos on all 27 DFT nuclei certifies $\text{FAD}^{\bullet-} = 113.55\text{–}114.90\ \text{MHz}$, $\text{Trp}_C\text{H}^{\bullet+} = 104.61\text{–}105.78\ \text{MHz}$, and coupled $\Omega_{\max}/(2\pi) \in [218.21, 234.77]\ \text{MHz}$ ($[\text{FAD–Z}] \le 116.31\ \text{MHz}$). Eq. (14) holds strictly above $\Omega_{\max}$ (not $140\text{–}150\ \text{MHz}$ for coupled $[\text{FAD–Trp}_C]$); we withdraw any claim that our bounds explain the behavioral cutoff.
5. **Beyond Hore (2026 *PNAS*) & Issue `#538`:** Theorem 5(b) caps $5\ \text{mT}$ magnetite-hybrid MHz RF gain at $\le 1.267\times$ ($40\,^\circ\text{C}$, $f_B \le 10.48\ \text{kHz}$, $f_{\text{FMR}} \ge 1.05\ \text{GHz}$, Larmor $140.12\ \text{MHz}$). Respects Issue `#538` (excluding photosynthesis entries; Aguida et al. 2024 in *Front. Plant Sci.*).
```

### Replacement for `### Result` (Compact Untruncated Issue Summary, `< 3,450 chars`)
```markdown
We prove five Hamiltonian-independent theorems for independent Markovian $M$-electron radical systems ($M=2,3$) with arbitrary nuclei $Z$, couplings, kinetics ($K \succeq k_{\min}I$), and GKSL relaxation:

1. **All-Orders & Relaxation (Thm 1, Cor. 1b):** $|\mathbb{E}[\Delta\Phi_c]| \le \frac{M^2}{2}(\gamma_e B_{\mathrm{rms}}/k_{\min})^2$ (+ quartic Eq. 7); depolarization $\gamma_{\mathrm{dep}}$ gives $\frac{M^2}{2}\|\rho_{\mathrm{tr}}(0)\|_1 k(\gamma_e B_{\mathrm{rms}})^2/(k+\gamma_{\mathrm{dep}})^3$.
2. **White Noise & Counterexample (Thm 2):** White noise obeys $|\mathbb{E}[\Delta\Phi_c]| \le \frac{M^2}{8}\gamma_e^2 S_{\mathrm{tot}}/k_{\min}$, but sign-changing $R_c(\omega)$ lets band-limited noise beat Thm 2 ($1.280\times$ at $\Omega/k=10^6$); never applied to lab bounds.
3. **Band-Limited Bounds (Thm 3, Cor. 3a):** Parseval yields $|\Delta\Phi_c^{(2)}| \le \frac{M^2}{4\sqrt{2}}\gamma_e^2 \bar{\tau}_0\sqrt{k_{\min}^{-1}\int S_1(f)^2 df}$ ($k/(k+\gamma_{\mathrm{dep}})^{5/2}$); $Z$-free $L^1$ ceiling scales as $\operatorname{arsinh}(\Omega_{\max}/k)/k$ (+ Eq. 7 all-orders).
4. **27-Nucleus Spans & Tail (Thm 4):** Sparse Lanczos on Leberecht et al. (2023) *Cl*Cry4a DFT tensors certifies $\mathrm{FAD}^{\bullet-}=113.55$–114.90, $\mathrm{Trp}_C\mathrm{H}^{\bullet+}=104.61$–105.78, coupled $\Omega_{\max}/(2\pi)\in[218.21,234.77]$ MHz ($[\mathrm{FAD\text{–}Z}]\le 116.31$ MHz). Eq. (14) holds only for $\omega>\Omega_{\max}$; we withdraw any claim of explaining the behavioral cutoff.
5. **Photoreception & Hybrid (Thm 5):** $\mathrm{TV}\ge(r_0-r_{\mathrm{RF}})/2$ ($\epsilon=0.20$) gives decoder-independent $N_{\mathrm{RP}}\ge 4v_{\min}\epsilon^2/\max_j(\Delta\Phi_{c,j})^2$ ($v=0.21$). Hore's (2026 *PNAS*) 5 mT magnetite hybrid ($40^\circ$C) has MHz RF gain $\le 1.267\times$ ($f_B\le 10.48$ kHz, $f_{\mathrm{FMR}}\ge 1.05$ GHz, Larmor 140.12 MHz).

**Restated Verdict (Actual Lab Light 2.1–2.5 mW/m² vs. Starlight):**
- **Lossless lab light ($\gamma=0$ universal bounds alone):** At $\tau=10\,\mu$s (1 min or 1 h), **no listed case is excluded**; even at 1 s (2.1 mW/m²), 15, 2.4, 1.0 nT, 2.53 pT/√Hz, and Engels 1.0 pT/√Hz are **not** excluded (nor Leberecht 0.80 at 2.5 mW/m²). At $\tau=1\,\mu$s (1 h), only Engels 0.43 pT/√Hz is excluded.
- **Starlight ($3\times 10^{-4}$ lux, 1 s/1 min):** Excludes Engels (0.43, 1.0), Leberecht RMS (0.80), and 1.0 nT across 1–10 $\mu$s; Pakhomov (2.4 nT, outdoor twilight 40 min) is not excluded at 10 $\mu$s over 40 min ($\tau_{\min}=2.85$–3.39 $\mu$s).
- **Beer–Lambert CRY4a absorption (2.1–2.5 mW/m² incandescent, $\varepsilon_{\max}=11{,}300\ \mathrm{M}^{-1}\mathrm{cm}^{-1}$, $\phi_{\mathrm{RP}}=0.60$, $\sigma_{\mathrm{ref}}=9.0\times 10^{15}\ \mathrm{m}^{-2}$, 2 eyes):** At 1–10$\times\sigma_{\mathrm{ref}}$ (1 h) or 100$\times$ (1 min), Engels (0.43, 1.0) and Leberecht RMS (0.80) are excluded across 1–10 $\mu$s ($\tau_{\min}=12.1$–98.3 $\mu$s); at 100$\times$ (1 h), only Engels 0.43 (22.1 $\mu$s) remains excluded at 10 $\mu$s.
- **Relaxation (isotropic global depolarization $\gamma_{\mathrm{dep}}=10^6\ \mathrm{s}^{-1}$) or dipolar $[\mathrm{FAD\text{–}TrpH}]$:** Excludes Engels (0.43, 1.0), Leberecht RMS (0.80), and 1.0 nT by 8.8–532× (dipolar: 15, 2.4 nT, Engels by $10^3$–$10^6\times$) **even under lossless 1 h 2-eye lab light**.
```

### Replacement for `### Sources used` (compact complete 40-source block, `< 2,400` chars; replaces truncated Round-0 list)
Use the full 40-item verified `## Sources` list from `submission/PC-001160/SOLUTION.md` (which adds the primary photoreception references opened in Round 2—Talbi et al. 2026 `arXiv:2612.41083`, Timmer et al. 2023, Rotov et al. 2022, Ren et al. 2021, Olsson et al. 2021, Hochstoeger et al. 2020, Zoltowski et al. 2019, Worster et al. 2017, Galindo-Romero et al. 2016, Watari et al. 2012, Engels et al. 2012, Wiltschko et al. 2007—and contains zero photosynthesis or unopened references), or use the compact truncation-safe block below:

```markdown
All 40 sources below were opened directly (full bibliographic entries in `submission/SOLUTION.md`):
1. Talbi et al. (2026): `arXiv:2612.41083`
2. Hore (2026): `arXiv:2611.21293`
3. Hore (2026): `doi:10.1073/pnas.2524093123`
4. Aguida et al. (2024): `doi:10.3389/fpls.2024.1340304`
5. Denton et al. (2024): `doi:10.1038/s41467-024-55124-x`
6. Leberecht et al. (2023): `doi:10.1073/pnas.2301153120`
7. Timmer et al. (2023): `doi:10.1021/jacs.3c00442`
8. Leberecht et al. (2022): `doi:10.1007/s00359-021-01537-8`
9. Rotov et al. (2022): `doi:10.3390/cells11193056`
10. Xu et al. (2021): `doi:10.1038/s41586-021-03618-9`
11. Ren et al. (2021): `doi:10.1016/j.bpj.2020.12.023`
12. Olsson et al. (2021): `doi:10.1242/jeb.243129`
13. Babcock & Kattnig (2021): `doi:10.1021/jacsau.1c00332`
14. Hochstoeger et al. (2020): `doi:10.1126/sciadv.abb9110`
15. Bojarinova et al. (2020): `doi:10.1038/s41598-020-60383-x`
16. Kobylkov et al. (2019): `doi:10.1098/rsif.2019.0716`
17. Zoltowski et al. (2019): `doi:10.1073/pnas.1907875116`
18. Hore (2019): `doi:10.7554/eLife.44179`
19. Hiscock et al. (2019): `doi:10.1017/S0033583519000076`
20. Player & Hore (2019): `doi:10.1063/1.5129608`
21. Hiscock et al. (2017): `doi:10.1016/j.bpj.2017.07.031`
22. Worster, Mouritsen & Hore (2017): `doi:10.1098/rsif.2017.0405`
23. Pakhomov et al. (2017): `doi:10.1098/rsif.2017.0364`
24. Kattnig (2017): `doi:10.1021/acs.jpcb.7b07672`
25. Hiscock et al. (2016): `doi:10.1073/pnas.1600341113`
26. Kattnig et al. (2016): `doi:10.1039/C5CP06731F`
27. Galindo-Romero et al. (2016): `doi:10.1371/journal.pone.0161862`
28. Schwarze et al. (2016): `doi:10.3389/fnbeh.2016.00055`
29. Engels et al. (2014): `doi:10.1038/nature13290`
30. Lee et al. (2014): `doi:10.1098/rsif.2013.1063`
31. Lambert et al. (2013): `arXiv:1205.0883`; `doi:10.1038/nphys2474`
32. Watari et al. (2012): `doi:10.1074/jbc.M112.395731`
33. Engels et al. (2012): `doi:10.1371/journal.pone.0043271`
34. Jones et al. (2010): `doi:10.1016/j.cplett.2010.01.063`
35. Kavokin (2009): `doi:10.1002/bem.20485`
36. Ritz et al. (2009): `doi:10.1016/j.bpj.2008.11.072`
37. Wiltschko et al. (2007): `doi:10.1186/1742-9994-4-5`
38. Ritz et al. (2004): `doi:10.1038/nature02534`
39. Timmel & Hore (1996): `doi:10.1016/0009-2614(96)00466-6`
40. Haberkorn (1976): `doi:10.1080/00268977600102851`
```
