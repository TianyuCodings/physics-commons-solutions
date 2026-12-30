# Revision Log for PC-001778 (Issue #11670 — Revision Round 2)

This Round-2 revision addresses both reviewer requests posted on GitHub Issue #11670 on 2026-12-29 (`<!-- pc-intake:revision-2 -->`), preserving all Round-1 fixes (multi-metric $s$-wave LP bounds under $\Phi_{\rm DM}\le\Phi_{\rm source}$ on $[1,1000]\text{ GeV}$, removal of hand-set suppression ratios, deterministic two-zone continuous baseline, 6-component Fang et al. 2021 ISRF sensitivity, and exact H.E.S.S. 2024 Eq. 1 broken power law).

---

## Response to Round-2 Reviewer Request #1 (Public Text & `README.md` Sync + Anti-Truncation)
> *"1. Please bring the public text in line with your revision: the issue's 'Which open part' section still says that neither s-wave nor decaying dark matter can supply a majority of the excess (with at least 80.8% or 58.9% astrophysical), its 'Earlier submissions' section still says the old maximum is below 0.50 everywhere, and PC-001778/README.md still carries the old claims and hand-set factors."*

### What was changed
1. **Regenerated `/workspace/submission/PC-001778/README.md` directly from the revised `SOLUTION.md`:** `README.md` now carries the exact revised sections (`## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification` with verbatim `verify.py` output, `## Sources`, `## Comparison with known results`) plus a `## Reproduce` footer (`python3 -W error submission/verify.py`). Every stale Round-0 phrase (`80.8%`, `58.9%`, `80.77%`, `58.94%`, `0.1923`, `0.4106`, `below 0.50 everywhere`, `0.35–0.60`, `7.6%–31.3%`, `"neither s-wave nor decaying dark matter can supply a majority of the excess"`) has been removed from `README.md`, `SOLUTION.md`, and `verify.py`.
2. **Eliminated mid-sentence truncation in all four issue-facing sections of `SOLUTION.md`:** In the prior submission, `## Result`, `## Which open part`, `## Comparison with known results`, and `## Sources` exceeded the GitHub issue formatter's character caps, leaving stale Round-0 text in `Which open part` / `Earlier submissions` and cutting off `Result` and `Sources` mid-word. All four sections are now concise, self-contained, end on complete sentences, and strictly obey the formatter limits (verified programmatically; see `## Updated Public Issue Metadata` below).
3. **Sources hygiene:** Trimmed `## Sources` to 24 directly opened, verified references (total `2402/2700` chars) so every arXiv ID cited in `SOLUTION.md` and `README.md` appears in `## Sources` and was directly opened during this revision.

---

## Response to Round-2 Reviewer Request #2 (Channel- & Mass-Dependent Decaying Dark Matter Limits)
> *"2. Please correct the decaying dark matter claim that a lifetime floor of 1e28 s caps every spectrum: Figure 12 of Blanco and Hooper (arXiv:1811.05988), which you cite, shows gamma-ray background limits below 1e28 s for decays to muon pairs up to masses of roughly 500 GeV (a few times 1e27 s near 100 GeV) and to electron pairs below roughly 150 GeV, so either state the cap with channel- and mass-dependent limits or drop the statement that decaying dark matter is subdominant in general."*

### What was changed
1. **Withdrew the false flat $\tau \ge 10^{28}\text{ s}$ floor and general subdominance claim:** Removed the Round-1 statement that a uniform $\tau_{\rm DM} \ge 10^{28}\text{ s}$ Fermi-LAT IGRB lifetime floor caps every decaying dark matter spectrum or makes decaying dark matter subdominant in general under all five metrics. Constant-$\tau$ rows (`2e27`, `1e28`, `5e28 s`) in `verify.py` Section `[B4a]` are now explicitly labeled as fixed-lifetime reference benchmarks (not universal gamma-ray floors).
2. **Directly digitized vector curves from Blanco & Hooper (`arXiv:1811.05988`, Figs. 11 & 12) and Cohen et al. (`arXiv:1612.05638`, `Lim_lep.pdf`):**
   - Confirmed the reviewer's exact reading of Blanco & Hooper Fig. 12 (primary uncorrelated-systematics 95% CL IGRB limits):
     - $X \to \mu^+\mu^-$: $\tau_{\min} = 1.00\times 10^{27}\text{ s}$ ($10\text{ GeV}$), **$4.17\times 10^{27}\text{ s}$ ($100\text{ GeV}$)**, $6.17\times 10^{27}\text{ s}$ ($215\text{ GeV}$), crossing $1.00\times 10^{28}\text{ s}$ at **$m_X = 464.0\text{ GeV}$**, reaching $1.32\times 10^{28}\text{ s}$ ($1\text{ TeV}$) and $2.09\times 10^{28}\text{ s}$ ($2.15\text{ TeV}$).
     - $X \to e^+e^-$: $\tau_{\min} = 1.78\times 10^{27}\text{ s}$ ($10\text{ GeV}$), **$8.13\times 10^{27}\text{ s}$ ($100\text{ GeV}$)**, crossing $1.00\times 10^{28}\text{ s}$ at **$m_X = 136.8\text{ GeV}$**, reaching $3.63\times 10^{28}\text{ s}$ ($1\text{ TeV}$) and $4.79\times 10^{28}\text{ s}$ ($2.15\text{ TeV}$).
     - $X \to \tau^+\tau^-$ crosses $10^{28}\text{ s}$ at $78.7\text{ GeV}$; $X \to b\bar{b}$ at $68.0\text{ GeV}$; $W^+W^-, ZZ, hh, hZ, t\bar{t}$ are all $\ge 1.10\times 10^{28}\text{ s}$ over $[215\text{ GeV}, 100\text{ TeV}]$.
   - Also extracted Blanco & Hooper Fig. 11 dashed curves (fully correlated systematics, $3$–$5\times$ weaker: $\mu^+\mu^-$ is $1.41\times 10^{27}\text{ s}$ at $100\text{ GeV}$ and $2.51\times 10^{27}\text{ s}$ at $1\text{ TeV}$; $e^+e^-$ is $2.82\times 10^{27}\text{ s}$ at $100\text{ GeV}$ and $6.76\times 10^{27}\text{ s}$ at $1\text{ TeV}$) and Cohen et al. (`1612.05638`, `Lim_lep.pdf`, Inner Galaxy, free IGRB, CMB-only ICS: $e^+e^-$ $4.04\times 10^{26}\text{ s}$ at $100\text{ GeV}$ rising to $2.91\times 10^{28}\text{ s}$ at $1\text{ TeV}$; $\mu^+\mu^-$ $1.91\times 10^{26}\text{ s}$ at $100\text{ GeV}$ rising to $1.13\times 10^{28}\text{ s}$ at $2\text{ TeV}$).
3. **Added Section `[B4b]` to `verify.py` (`solve_decay_channel_mass_dep`) computing BOTH exact single-species maxima over $m_X \in [40\text{ GeV}, 100\text{ TeV}]$ and multi-mass convex-combination primal–dual LPs (duality gap $\le 4.9\times 10^{-9}$) using exact boosted unpolarized Michel spectra for $\mu^+\mu^-$ ($\int dN/dz = 1$, $\langle z\rangle = 0.35$, 65% neutrino energy loss) and monochromatic injection for $e^+e^-$:**
   - Documented explicitly the multi-mass LP caveat (single-mass $\tau \ge \tau_{\min}^{(c)}(m_X)$ is exact; multi-mass simplex LP $\sum_k y_k \le 1$ is a convex-hull diagnostic because Fermi-LAT IGRB $\chi^2$ spans 26 energy bins).
   - Reported honestly where decaying DM **exceeds** the old flat-$10^{28}\text{ s}$ cap and where it **exceeds $50\%$** of integrated number/energy flux, while proving why kinematics ($E_{e^+} \le m_X/2$) still exclude *pure* SM decaying DM over $[20, 1000]$ and $[200, 1000]\text{ GeV}$ across every channel and systematic treatment.

### Exact Old vs. New Decaying Dark Matter Bounds (Request #2)

| Quantity / Channel (4-comp ISRF, $\Phi_{\rm DM}\le\Phi_{\rm source}$ on $[1,1000]$ GeV) | Round-1 Submission (flat $\tau=10^{28}\text{ s}$ claim) | Round-2 Revised (`verify.py` `[B4b]`, exact $\tau_{\min}^{(c)}(m_X)$) |
| :--- | :--- | :--- |
| **Universal lifetime floor claim** | Claimed $\tau\ge 10^{28}\text{ s}$ caps decaying DM strictly subdominantly under all 5 metrics ($f_N\le 14.8\%/22.0\%$) | **Withdrawn.** Fig. 12 of `1811.05988` is $<10^{28}\text{ s}$ for $\mu^+\mu^-$ ($m_X<464.0\text{ GeV}$) and $e^+e^-$ ($m_X<136.8\text{ GeV}$); generic subdominance dropped. |
| **BH19 $e^+e^-$ (primary uncorr), fid / fav** | $f_N^{\max}\le 14.83\% / 22.04\%$ (underestimated!) | 1-mass & LP $f_N^{\max} = \mathbf{21.12\%}$ ($67\text{ GeV}$) / $\mathbf{30.98\%}$ ($69\text{ GeV}$); $f_E^{\max}=12.50\%/18.86\%$; LP $\alpha_{\rm unif}[200,1000]=2.17\%/3.72\%$ (6-comp ISRF $f_N$: $22.95\%/34.24\%$) |
| **BH19 $\mu^+\mu^-$ (primary uncorr, Michel), fid / fav** | *Not computed with Michel spectrum* | 1-mass & LP $f_N^{\max} = \mathbf{7.36\%}$ ($140\text{ GeV}$) / $\mathbf{10.99\%}$ ($140\text{ GeV}$); $f_E^{\max}=4.72\%/7.21\%$; LP $\alpha_{\rm unif}[200,1000]=1.15\%/2.02\%$ (6-comp ISRF $f_N$: $7.99\%/12.16\%$) |
| **BH19 $\tau^+\tau^-$ / $b\bar{b}$ ($\epsilon_{e^+}=1$ kin), fid / fav** | *Not computed* | $\tau^+\tau^-$: $f_N^{\max}=15.29\%/22.47\%$, LP $u_{200}=3.89\%/6.53\%$; $b\bar{b}$: $f_N^{\max}=14.47\%/21.31\%$, LP $u_{200}=3.48\%/5.97\%$ |
| **BH19 SM lower envelope (primary uncorr), fid / fav** | *Not computed* | 1-mass $f_N^{\max}=44.38\%/\mathbf{53.35\%}$; LP $f_N^{\max}=44.38\%/\mathbf{62.80\%}$ ($>50\%$!); LP $u_{200}=5.43\%/9.40\%$ |
| **BH19 $e^+e^-$ (corr sys, Fig. 11 dashed), fid / fav** | *Not computed* | 1-mass $f_N^{\max}=\mathbf{51.65\%}/\mathbf{53.35\%}$; LP $f_N^{\max}=\mathbf{59.31\%}/\mathbf{78.33\%}$ ($f_E^{\max}=36.17\%/\mathbf{56.55\%}$); LP $u_{200}=10.08\%/17.42\%$ |
| **BH19 $\mu^+\mu^-$ (corr sys, Michel), fid / fav** | *Not computed* | 1-mass & LP $f_N^{\max}=28.83\%/44.08\%$ ($207$–$214\text{ GeV}$); LP $u_{200}=5.90\%/10.31\%$ |
| **Cohen+17 (`1612.05638`, IG) $e^+e^-$ / $\mu^+\mu^-$, fid / fav** | *Not computed* | $e^+e^-$: 1-mass $f_N^{\max}=\mathbf{51.65\%/53.35\%}$, LP $u_{200}=3.38\%/5.88\%$; $\mu^+\mu^-$: 1-mass $f_N^{\max}=\mathbf{82.90\%/85.36\%}$ ($247$–$266\text{ GeV}$, $f_E=\mathbf{64.8\%/70.0\%}$), LP $u_{200}=2.23\%/3.87\%$ |

---

## Updated Public Issue Metadata

- **Suggested Revised Issue Title:** `[PC-1778] Partial result: Multi-messenger constraints on the AMS-02 positron excess: multi-metric dark matter ceilings, discrete Klein-Nishina pulsar smoothing, and two-zone halos` *(replaces the stale Round-0 title `"minimum astrophysical share"`)*
- **Claim Status:** `partial result`
- **Verified Anti-Truncation Section Character Counts in `SOLUTION.md` and `README.md` (heading included / body only; all end on complete sentences):**
  - `## Result`: **`3378 / 3400`** (`3367` body)
  - `## Which open part`: **`1369 / 1400`** (`1349` body)
  - `## Comparison with known results`: **`2330 / 2400`** (`2296` body)
  - `## Sources`: **`2402 / 2700`** (`2390` body)
- **Full Sync Verification:** `README.md`, `SOLUTION.md`, `CHANGES.md`, and `verify.py` are 100% synchronized with zero stale Round-0/Round-1 claims or hand-set factors; `python3 -W error verify.py` exits `0` with zero warnings in `97.7 s` (pure stdlib + `numpy` + `scipy`, no network access).
