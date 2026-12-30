# Changes Addressing Round-2 Review Comments on Issue #11536 (`PC-000211`)

This Round-2 revision addresses both numbered reviewer requests on `OpenRSI-Foundation/physics-commons#11536` (`pc-intake:revision-2`), updates `SOLUTION.md` and `verify.py` consistently, and provides exact synchronization instructions so that `PC-000211/README.md` and every section of Issue #11536 match the revised submission with zero truncation.

---

## Point 1: Synchronizing `README.md`, the Issue #11536 Comparison Table, and All Issue Sections with the Revised `SOLUTION.md`

### Reviewer Request
> 1. Please bring README.md in PC-000211 and the comparison table in the issue text into line with the revised SOLUTION.md, because they still state the withdrawn results: the combined bound [0.559, 0.845] and the J/psi to Upsilon incompatibility and paradox resolution (README.md), the "26% narrower" nNNPDF3.0 claim (both), and the "unconditional" lower-bound wording (both).

### How Addressed
- **Complete audit across `SOLUTION.md` and `verify.py`**: Confirmed zero remaining occurrences of any withdrawn Round-0 claim:
  - Hybrid combined bound `[0.559, 0.845]`: absent everywhere (explicitly noted as withdrawn; conditional lower bounds and 90% CL statistical posteriors are kept strictly separate).
  - Withdrawn $J/\psi \to \Upsilon(1S)$ linear-DGLAP incompatibility / paradox resolution: absent everywhere (replaced by the NLO $J/\psi$ quark-dominance/scale-swing breakdown and scheme-consistent $\Upsilon(1S)$ benchmarks establishing **no linear vs. nonlinear discrimination**).
  - Withdrawn `"26% narrower"` `nNNPDF3.0` data claim: absent everywhere (replaced by the three-stage 90% CL width decomposition at $x = 10^{-3}, Q^2 = 22.4\;\mathrm{GeV}^2$: raw prior `0.1355` $\to$ positivity-filtered prior `0.1119` [`-17.4%` from filtering alone] $\to$ pos+CMS `0.1004` [`-10.3%` from the CMS datum]; unfiltered all+CMS `0.1253` [`-7.5%`]).
  - `"unconditional"` lower-bound wording: absent everywhere (all lower bounds in Section 1 / `Derivation §2` / `Comparison` / `verify.py` are labeled **conditional**, explicitly listing all dependencies and the evaluation node $x = 9.30 \times 10^{-4}$).
- **Eliminated GitHub issue truncation & subheading splits across all synced sections**: In Round 1, Issue #11536 truncated `Which open part` at 1,500 chars, `Earlier submissions` (`Comparison with known results`) at 2,500 chars, `Result` at 3,500 chars, and `Sources` at 3,000 chars, and `### ` subheadings inside synced sections can trigger sync-script section splits. In this revision, **all `### ` subheadings are removed from every GitHub-synced section** (converted to bold headers) and every section fits strictly below the GitHub caps:
  - `## Result`: **3,274 chars / 3,347 UTF-8 bytes** (< 3,350 chars / 3,400 bytes, zero `### ` subheadings), rendering all four subsections—including the complete Section 2 five-family table and pulls—untruncated in the issue body (full 6-nucleus tables and extended audits remain in `## Derivation` and `## Verification`).
  - `## Claim`: strictly the canonical claim label (`improvement of the published record`, **35 chars**), with scope caveats preserved in `## Which open part` and `## Derivation`.
  - `## Which open part`: **1,376 chars / 1,381 bytes** (< 1,450 chars, zero `### ` subheadings), updated and untruncated.
  - `## Comparison with known results`: **2,321 chars / 2,325 bytes** (< 2,400 chars, zero `### ` subheadings), updated with the revised comparison table and untruncated.
  - `## Sources`: **2,834 chars / 2,839 bytes** (< 2,900 chars, zero `### ` subheadings), compacting all 22 verified references (preserving every arXiv ID, DOI, HEPData record, and URL) so zero sources are truncated.
  - Top-level title line in `SOLUTION.md` matches the conditional framing: `# [PC-211] Solution: NLO constraints on the nuclear gluon ratio R_g^A for x in 1e-5 to 1e-2 from conditional unitarity, global nPDF sets and CMS Upsilon(1S) data`.

### GitHub Issue #11536 & Repository Sync Guide (Required Before Posting `/recheck`)
To ensure `TianyuCodings/physics-commons-solutions` and Issue #11536 are 100% synchronized with this revision:
1. **Replace `PC-000211/README.md` in the materials repo** (`TianyuCodings/physics-commons-solutions`): overwrite `PC-000211/README.md` with either an exact copy of the revised `submission/PC-000211/SOLUTION.md` or a short pointer README (`See submission/SOLUTION.md for the current revised write-up and submission/verify.py for standalone verification.`) so no stale Round-0 text remains in `PC-000211/README.md`.
2. **Copy `submission/PC-000211/{SOLUTION.md, verify.py, CHANGES.md}`** into `PC-000211/submission/` in the materials repo, regenerate `verify_output.txt` (`python3 -W error submission/verify.py > verify_output.txt`), commit, and record the new pinned commit SHA `<NEW_SHA>`.
3. **Update EVERY affected section of Issue #11536** (do not update only `Result` and `Materials`):
   - **Issue title**: update to `[PC-211] Solution: NLO constraints on the nuclear gluon ratio R_g^A for x in 1e-5 to 1e-2 from conditional unitarity, global nPDF sets and CMS Upsilon(1S) data`.
   - **`### Which open part does this address?`**: replace entirely with `## Which open part` from revised `SOLUTION.md` (1,376 chars; removes the stale Round-0 `$J/\psi \to \Upsilon(1S)$ evolution tension` bullet and fits without truncation).
   - **`### Earlier submissions this builds on`** (contains the comparison table): replace entirely with `## Comparison with known results` from revised `SOLUTION.md` (2,321 chars; removes `"26% narrower"`, `"unconditional"`, and `"excludes TUJU21 at 5.9–6.0σ"`, zero `### ` subheadings, fits without truncation).
   - **`### Result`**: replace entirely with `## Result` from revised `SOLUTION.md` (3,274 chars / 3,347 bytes; zero `### ` subheadings; renders all four subsections including the Section 2 table without truncation).
   - **`### Claim`**: keep strictly `improvement of the published record`.
   - **`### Sources used`**: replace entirely with `## Sources` from revised `SOLUTION.md` (2,834 chars; adds `hep-ph/9902410` and renders all 22 verified sources without truncation).
   - **`### Materials`**: update the pinned GitHub tree URL to `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_SHA>/PC-000211`.
4. **Post the revision comment** quoting this `CHANGES.md` and ending with `/recheck`.

---

## Point 2: IA-Uncertainty-Inclusive TUJU21 Tension & Explicit Shuvaev Skewness Treatment in Section 2

### Reviewer Request
> 2. Please quote the TUJU21 tension with the impulse-approximation baseline uncertainty included (about 4 sigma in your own calculation) instead of headlining an exclusion at 5.9 to 6.0 sigma, since CMS states that its errors on S do not include that uncertainty, and either apply the Shuvaev skewness factor to the Section 2 table and pulls or say there that it is not applied.

### How Addressed
- **Headline TUJU21 tension now includes the IA baseline uncertainty everywhere**:
  - Directly verified CMS `arXiv:2604.05814` (main text and Fig. 2 caption): CMS explicitly states *"The quoted uncertainties in $S_{\Upsilon(1S)}$ are experimental only and do not include any uncertainty in the IA baseline."*
  - Replaced every headline `"excludes TUJU21 NLO/NNLO at 5.9–6.0σ"` claim across `SOLUTION.md` (`Result §2`, `Derivation §3`, `Comparison`) and `verify.py` (`Section [4]`) with the **IA-uncertainty-inclusive** tension using a D'Agostini-free multiplicative log-normal $\pm 20\%$ IA baseline nuisance parameter:
    - **`TUJU21 (NNLO)`**: strongly disfavored at **`4.23σ`** forward-GPD (**`4.20σ`** Shuvaev-rescaled, **`4.21σ`** exact full NLO Shuvaev `nGPD`; `5.10σ` / `5.07σ` normalized to Kryshen's HERA IA baseline `26.55 μb`).
    - **`TUJU21 (NLO)`**: strongly disfavored at **`4.03σ`** forward-GPD (**`4.00σ`** Shuvaev-rescaled, **`4.01σ`** exact full NLO Shuvaev `nGPD`; `4.93σ` / `4.90σ` vs. Kryshen IA).
    - **`nCTEQ15HQ (NLO)`** [19-pair asymmetric]: **`3.45σ`** forward-GPD (**`3.43σ`** Shuvaev-rescaled, **`3.44σ`** exact full NLO Shuvaev `nGPD`; `4.32σ` / `4.29σ` vs. Kryshen IA; LHAPDF `symm38`: `2.59σ` forward-GPD / `2.58σ` Shuvaev-rescaled).
    - Added an explicit IA-uncertainty sensitivity scan in `verify.py` (`Section [4]`) and `Derivation §3` for $\sigma_{\mathrm{IA}} \in \{15\%, 20\%, 25\%, 30\%\}$: `TUJU21 (NNLO)` spans `4.79σ / 4.23σ / 3.75σ / 3.35σ` (forward-GPD) and `4.75σ / 4.20σ / 3.72σ / 3.32σ` (Shuvaev-rescaled); `TUJU21 (NLO)` spans `4.61σ / 4.03σ / 3.55σ / 3.16σ` (forward-GPD) and `4.57σ / 4.00σ / 3.53σ / 3.14σ` (Shuvaev-rescaled); `nCTEQ15HQ` spans `3.91σ / 3.45σ / 3.06σ / 2.74σ` (forward-GPD) and `3.88σ / 3.43σ / 3.04σ / 2.72σ` (Shuvaev-rescaled).
    - The IA-omitting experimental-only diagnostic (`5.91–6.03σ` for `TUJU21`, `4.97σ` for `nCTEQ15HQ`) is removed from the table columns and noted only parenthetically as what results if CMS's omitted IA uncertainty is ignored.
- **Explicit Shuvaev GPD skewness disclosure, reference-point fix ($\tilde{R}_g = 2^{-\lambda} R_g$), AND exact full NLO Shuvaev cross-check in Section 2**:
  - Stated explicitly at the start of Section 2 (`SOLUTION.md` and `verify.py` Section `[4]`) that CMS defines $S_{\Upsilon(1S)} = \mathrm{Data}/\mathrm{IA}$ as the **cross-section ratio** (quadratic in the amplitude, vs. $R_g^{\mathrm{Pb}} = \sqrt{\sigma^{\mathrm{data}}/\sigma^{\mathrm{IA}}}$), and that the baseline `Fwd-GPD` $S_\Upsilon$ entries and Fit I are evaluated in the **forward-GPD limit** ($H^g(x,\xi=0) = xg(x), H^{q,S}(x,\xi=0) = x\Sigma(x)$, matching Eskola et al. `arXiv:2303.03007` Fig. 7 "nPDF" curves) with the Shuvaev skewness factor **not** applied to those baseline columns.
  - **Fixed a subtle reference-point double-counting bug in the Round-1/early Round-2 Shuvaev check**: the classic LO Shuvaev factor (`hep-ph/9902410`) $R_g(\lambda) = 2^{2\lambda+3}\Gamma(\lambda+5/2)/[\sqrt{\pi}\,\Gamma(\lambda+4)] \equiv H^g(\xi,\xi)/[(2\xi)\,g(2\xi)]$ is referenced to $x_{\mathrm{LO}} = 2\xi$, whereas our forward-GPD NLO baseline already evaluates $x g(x)$ at $x = \xi$ at the leading pole ($\xi g(\xi) = 2^{+\lambda}(2\xi)g(2\xi)$). The exact leading-edge Shuvaev skewness factor **relative to the forward-GPD limit $\xi g(\xi)$** is therefore $\tilde{R}_g(\lambda) \equiv H^g(\xi,\xi)/[\xi g(\xi)] = 2^{-\lambda} R_g(\lambda) = 2^{\lambda+3}\Gamma(\lambda+5/2)/[\sqrt{\pi}\,\Gamma(\lambda+4)]$ (verified to $10^{-6}$ against the exact Shuvaev integral Eq. (15) of `arXiv:2303.03007` on $x^{-0.25}$: `1.041978` vs. `1.041978`).
  - Added `TUJU21 (NNLO)` to the Shuvaev audit, implemented the **exact full NLO Shuvaev integral transform** (`arXiv:2303.03007` Eqs. 8, 12, 15, for both gluon and quark-singlet GPDs across $|y|<1$) in `verify.py` Section `[4]`, and added the corrected Shuvaev-rescaled column directly in Section 2 for all five global nPDF sets (confirming that leading-edge $[\tilde{R}_g(\lambda_{\mathrm{Pb}})/\tilde{R}_g(\lambda_p)]^2$, node-by-node rescaling, and exact full NLO `nGPD/nPDF` all agree to $\le 0.5\%$ and shift pulls by only $0.01\text{--}0.07\sigma$):

| Global nPDF set | Forward-GPD $S_\Upsilon(\lvert y\rvert<1)$ | Forward-GPD IA pull ($\pm 20\%$ logN: CMS / Kryshen) | Shuvaev $[\tilde{R}_g(\lambda_{\mathrm{Pb}})/\tilde{R}_g(\lambda_p)]^2$ | Shuvaev-rescaled $S_\Upsilon(\lvert y\rvert<1)$ | Shuvaev IA pull (CMS / node / exact NLO `nGPD` / Kryshen) |
|---|---:|---:|---:|---:|---:|
| **TUJU21 (NNLO)** | $0.920^{+0.187}_{-0.147}$ | **$4.23\sigma$ / $5.10\sigma$** | $0.9911$ ($-0.89\%$) | $0.912^{+0.186}_{-0.145}$ | **$4.20\sigma$** / $4.20\sigma$ / **$4.21\sigma$** ($0.9929$) / $5.07\sigma$ |
| **TUJU21 (NLO)** | $0.848^{+0.140}_{-0.116}$ | **$4.03\sigma$ / $4.93\sigma$** | $0.9912$ ($-0.88\%$) | $0.841^{+0.138}_{-0.115}$ | **$4.00\sigma$** / $4.00\sigma$ / **$4.01\sigma$** ($0.9937$) / $4.90\sigma$ |
| **nCTEQ15HQ** [19-pair] | $0.730^{+0.171}_{-0.109}$ | **$3.45\sigma$ / $4.32\sigma$** | $0.9924$ ($-0.76\%$) | $0.724^{+0.169}_{-0.108}$ | **$3.43\sigma$** / $3.42\sigma$ / **$3.44\sigma$** ($0.9972$) / $4.29\sigma$ |
| *(nCTEQ15HQ `symm38`)* | *$0.730 \pm 0.256$* | *$2.59\sigma$ / —* | *$0.9924$* | *$0.724 \pm 0.254$* | *$2.58\sigma$ / — / — / —* |
| **nNNPDF3.0 (NLO)** | $0.479^{+0.114}_{-0.091}$ | **$2.01\sigma$ / $2.81\sigma$** | $0.9852$ ($-1.48\%$) | $0.472^{+0.112}_{-0.090}$ | **$1.96\sigma$** / $1.95\sigma$ / **$1.94\sigma$** ($0.9814$) / $2.76\sigma$ |
| **EPPS21 (NLO)** | $0.518^{+0.165}_{-0.301}$ | $1.31\sigma$ / $1.62\sigma$ | $0.9891$ ($-1.09\%$) | $0.513^{+0.163}_{-0.298}$ | $1.29\sigma$ / $1.28\sigma$ / $1.30\sigma$ ($0.9944$) / $1.60\sigma$ |

---

## Verification Summary
Re-ran `python3 -W error submission/PC-000211/verify.py` offline from `/tmp` (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file I/O): all assertions passed with zero warnings in **11.66 seconds** (exit code `0`), reproducing verbatim every updated number in `SOLUTION.md` and `CHANGES.md`.
