# Summary of Revisions Addressing Issue #11700 Revision Round 2 Requests (PC-002295)

Both reviewer requests from [Issue #11700](https://github.com/OpenRSI-Foundation/physics-commons/issues/11700) (revision round 2) have been addressed completely across `SOLUTION.md`, `README.md`, `verify.py`, and the ready-to-sync Issue #11700 replacement blocks below. `verify.py` was audited and verified offline (`OPENBLAS_NUM_THREADS=1 python3 -I` from `/tmp`, exit code `0`, runtime `88.77 s`, zero network calls).

---

## Request 1: Update "Which open part" Text with Corrected Modulation Values and Two Remaining Observational Tensions (<= 1400 chars)

> *Reviewer request:* "1. Please update the issue's "Which open part" text, which still says the model reproduces and matches both the RXTE and RHESSI amplitudes, so that it agrees with your revised SOLUTION.md: give the corrected modulation values and state the two remaining tensions with the observations (the field appears to be cut off at 1500 characters, so a short summary is best)."

### What changed
- **Root cause identified:** After revision round 1, Issue #11700's `### Which open part does this address?` section (and the repository `README.md`) still contained the unrevised round-0 text claiming simultaneous RXTE + RHESSI agreement, and was truncated mid-sentence at 1500 characters (`"...matching RHESSI's 20+-3% at 626.5 Hz), strictly on"`). Meanwhile, round-1 `SOLUTION.md`'s `## Which open part` was 3,220 characters long (also exceeding the 1500-character limit) and omitted the corrected modulation numbers.
- **Old vs. New (`## Which open part`):**
  - **Old (Issue #11700):** Claimed the polar-wave model *"simultaneously reproduces ~6–13% rms in 2–45 keV (matching RXTE's 8.5% 9-cycle average at 625 Hz and approaching 18% at 1840 Hz) and ~14–22% rms in 100–200 keV (matching RHESSI's 20±3% at 626.5 Hz)"* (truncated at 1500 chars; no mention of $m=0$ collapse or observational tensions).
  - **New (`SOLUTION.md`, `README.md`, and sync block below — 1366 characters, strictly <= 1400 chars so it will never be truncated at 1500 chars):**
    - Reports the axisymmetric $m=0$ polar-wave collapse ($1.44\%$ at $625\text{ Hz}$ / $2.25\%$ at $1840\text{ Hz}$ in $2\text{--}45\text{ keV}$), the corrected self-consistent $m=\pm 1$ ($\ell=2$) stronger-edge amplitudes ($4.6\text{--}8.8\%$ in $2\text{--}45\text{ keV}$ and $9.2\text{--}13.9\%$ in $100\text{--}200\text{ keV}$ at $625\text{ Hz}$; $8.1\text{--}15.5\%$ and $14.6\text{--}21.5\%$ at $1840\text{ Hz}$), and the baseline uniform-wave Lead/Trail $100\text{--}200\text{ keV}$ asymmetry ($9.0/14.4\%$ at $625\text{ Hz}$, $14.2/22.5\%$ at $1840\text{ Hz}$).
    - Explicitly states **both remaining observational tensions** (alongside internal core decoupling and late re-excitation): (i) stronger-edge rms rises with energy ($[100\text{--}200] \gtrsim [25\text{--}100] \gtrsim [2\text{--}45]$), conflicting with the late-epoch RXTE $625\text{ Hz}$ signal peaking $<45\text{ keV}$ with no RHESSI $100\text{--}200\text{ keV}$ detection; and (ii) a uniform $\delta B/B_0 = 0.06$ packet giving $20\%$ in $2\text{--}45\text{ keV}$ predicts $42.4\%$ ($25\text{--}100\text{ keV}$) and $84.9\%$ ($100\text{--}200\text{ keV}$), while scaling a WKB wave breaks the crust ($\epsilon_{\rm vM} > 0.10$).

---

## Request 2: Replace Stale 0.03–0.23 s Open-Field Damping Time in "Which open part" and the Comparison Table under "Earlier submissions this builds on"

> *Reviewer request:* "2. Please also replace the 0.03-0.23 s open-field damping time in that text and in the comparison table under "Earlier submissions this builds on", because your revision shows that it is the drain time of an isolated polar-cap column and that the global-mode values are different and mostly much longer."

### What changed
- **Root cause identified:** Issue #11700's `### Which open part does this address?`, `### Earlier submissions this builds on` (comparison table, truncated at 2500 chars), and `README.md` still carried round-0 text listing $\tau_{\rm open,ext} = 0.03\text{--}0.23\text{ s}$ as the open-field damping time. Additionally, round-1 `SOLUTION.md`'s `## Comparison with known results` was 4,067 characters long (exceeding GitHub's ~2500-character cutoff for that field).
- **Old vs. New (`## Which open part`, `## Comparison with known results`, `## Result`, `README.md`, and sync blocks below):**
  - **Old:** Quoted $\tau_{\rm open,ext} \sim 0.03\text{--}0.23\text{ s}$ as the open-field damping time.
  - **New:** Replaced throughout with the **actual global crustal mode open-field damping times** $\tau_{\rm open,glob} = \mathcal{G}_{\ell m}(R_{\rm open})\,\tau_{\rm col}$ across $R_{\rm open} = 10\text{--}35\,R_*$ ($1/f_{\rm cap} = 19.5\text{--}69.5$, $B_{\rm pole} = 0.8\text{--}2.0\times 10^{15}\text{ G}$):
    - Non-axisymmetric $m=\pm 1$: **$0.49\text{--}8.83\text{ s}$** ($n=1$) and **$0.19\text{--}1.86\text{ s}$** ($n=3$).
    - Axisymmetric $m=0$: **$1.26\text{--}127.6\text{ s}$** ($n=1$) and **$0.51\text{--}27.8\text{ s}$** ($n=3$).
    - Uniform displacement: **$1.36\text{--}16.20\text{ s}$** ($n=1$) and **$0.63\text{--}4.83\text{ s}$** ($n=3$).
    - Combined closed + global open exterior lifetimes ($f_{\rm core} = 0$): **$0.16\text{--}2.62\text{ s}$** ($625\text{ Hz}$) and **$0.05\text{--}0.24\text{ s}$** ($1840\text{ Hz}$) for $m=\pm 1$ ($0.65\text{--}14.76\text{ s}$ and $0.09\text{--}0.71\text{ s}$ for $m=0$).
    - Explicitly clarified that $0.031\text{--}0.230\text{ s}$ is **only the drain time of an isolated polar-cap column** ($\tau_{\rm col}$), not global-mode open-field damping.
- **Additional audit & verification cleanups:**
  - Compacted `## Result` (3380 chars <= 3400) and `## Comparison with known results` (2315 chars; 2340 chars with `Earlier issues: #10051.` <= 2450) in `SOLUTION.md` so all synced Issue #11700 fields render completely without mid-sentence/mid-table truncation while preserving every full derivation and table in `## Derivation`.
  - Updated `README.md` completely to match the revised `SOLUTION.md` (eliminating all stale round-0 text).
  - Updated `verify.py` with `os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")` and explicit assertions on the global open-field dilution factors and global-mode open-field lifetimes (Module 2C), and corrected three bibliographic entries verified directly against arXiv (`van Putten et al. 2016`, `Yamasaki et al. 2020`, `Burnaz et al. 2025`, plus `Israel et al. 2005`).

---

## Ready-to-Sync Replacement Blocks for GitHub Issue #11700

### Issue Title
```text
[PC-2295] Solution: High-frequency magnetar giant-flare QPOs: crustal bounds, exterior continuum & global open-field damping, and non-axisymmetric drag-locked RCS modulation
```

### `### Which open part does this address?` (1366 chars <= 1400)
```markdown
Addresses both open parts of PC-002295 and states two remaining observational tensions:

1. **Modes & global open-field damping:** On SLy4 GR crusts ($B=0.8$–$2.0\times10^{15}$ G), we derive breaking-strain, energy, Type-II SC core (15–61 ms), equatorial-decoupling, closed-shell continuum, and **global open-field damping** bounds ($R_{\rm open}=10$–$35R_*$): 0.49–8.83 s ($n=1$) / 0.19–1.86 s ($n=3$) for $m=\pm1$, 1.26–127.6 s / 0.51–27.8 s for $m=0$, and 1.36–16.20 s / 0.63–4.83 s uniform (replacing 0.03–0.23 s, which is only an isolated polar-cap column drain time). Combined exterior losses ($f_{\rm core}=0$) give 0.16–2.62 s (625 Hz) and 0.05–0.24 s (1840 Hz) for $m=\pm1$.

2. **Modulation & two tensions:** Current RCS fails <45 keV ($\le3.6\%$), and $m=0$ polar waves drop to 1.44%/2.25%. Self-consistent $m=\pm1$ ($\ell=2$) drag-locked waves give stronger-edge rms of 4.6–8.8% (2–45 keV) / 9.2–13.9% (100–200 keV) at 625 Hz and 8.1–15.5% / 14.6–21.5% at 1840 Hz (uniform Lead/Trail 100–200 keV: 9.0/14.4%, 14.2/22.5%). **Two tensions remain** (plus core decoupling/re-excitation): (i) rms rises with energy on the stronger edge, conflicting with RXTE 625 Hz peaking <45 keV without RHESSI 100–200 keV detection; (ii) a $\delta B/B_0=0.06$ packet giving 20% (2–45 keV) predicts 42.4% (25–100) and 84.9% (100–200 keV), while WKB scaling breaks the crust.
```

### `### Earlier submissions this builds on` (2340 chars <= 2450)
```markdown
Earlier issues: #10051.

| Aspect | Literature | Earlier (#10051; #11700 v1) | This Revision (Corrected & New) |
| :--- | :--- | :--- | :--- |
| **Interior modes & core** | van Hoven & Levin (2012): ~30 ms; Gabler et al. (2018): $M/R<0.19$; Qu & Bransgrove (2025): Type-II SC ~10 ms. | #10051: normal core, no strain/energy caps ($0.006R_*\Rightarrow1.4\times10^{45}$ erg). #11700 v1: SLy4 $m=0$ caps & SC FEM, but $m=0$ budget for polar wave. | Self-consistent $m=\pm1$ ($\ell=1,2$) with dipole $\langle B_r^2\rangle$, 3D $\epsilon_{\rm vM}\le0.064$, $E_{\rm glob}=(1.3$–$7.7)\times10^{43}$ erg, SC core 13–33 ms; plus $m=0$ & 2D SC FEM (35–61 ms, $a_{\rm foot}\le10^{-8}$). |
| **Exterior closed & open damping** | Gabler et al. (2014, 2017): quasi-static ($f\lesssim150$ Hz). No 625/1840 Hz continuum or global open-cap calculation. | #10051: $Q_{\rm ext}=10$, no exterior damping. #11700 v1: $m=0$ residue theorem, **but mistook isolated polar-cap column drain time (0.031–0.230 s) for global open-field damping**. | Extended residue theorem to $m=1$ (toroidal+poloidal, 0.02–0.78% vs BVP). **Corrected global open-field damping** ($R_{\rm open}=10$–$35R_*$, $1/f_{\rm cap}=19.5$–$69.5$): 0.49–8.83 s ($n=1$) / 0.19–1.86 s ($n=3$) for $m=\pm1$, 1.26–127.6 s / 0.51–27.8 s for $m=0$, 1.36–16.20 s / 0.63–4.83 s uniform. Combined $\tau_{\rm ext,tot}=0.16$–$2.62$ s (625 Hz $m=\pm1$) sustains ~0.5 s bursts but rules out ~100 s ringing. |
| **Current RCS** | Timokhin et al. (2008): weak near thermal peak. | #10051: $\le2.7\%$ (2–45 keV) at $0.006R_*$. #11700 v1: $a_1\le4/\pi$ bound. | Exact Fourier-rectification bound ($a_1\le4/\pi$, $\le1.9$–$3.6\%$ in 2–45 keV at $3\times10^{-4}R_*$; strong $2f$ at high $Q$). |
| **Drag-locked RCS & tensions** | D'Angelo & Watts (2012): steep-edge beaming. Yamasaki et al. (2020): $\beta_e=\hat{\mathbf{B}}\cdot\hat{\mathbf{k}}_i$. | #11700 v1: uniform polar wave, `argmax` phase only, omitted >25 keV burst overshoot, overclaimed RXTE+RHESSI match. | Full 24-phase profiles & both edges (uniform 100–200 keV: 9.0/14.4% at 625 Hz, 14.2/22.5% at 1840 Hz); $m=0$ drops to 1.44%/2.25%; vector $m=\pm1$ gives 4.6–8.8% / 8.1–15.5% (2–45 keV) and 9.2–13.9% / 14.6–21.5% (100–200 keV). Exposed both tensions: rising rms vs RXTE <45 keV, and 42.4%/84.9% (>25 keV) burst overshoot at $\delta B/B_0=0.06$. |
```

### `### Result` (3380 chars <= 3400)
```markdown
We establish four quantitative results for the 625 and 1840 Hz QPOs in the 2004 SGR 1806−20 giant flare (reproduced by `verify.py` on tabulated Douchin & Haensel 2001 SLy4 crusts, $\epsilon_{\rm yield}=0.10$):

1. **Strain, Energy, Type-II SC Core & Equatorial Decoupling ($m=0,\pm1$):** On GR SLy4 S1 ($1.4M_\odot$, 11.7 km, $\Delta r=0.890$ km, $c_s=1.3522\times10^8$ cm/s), $\epsilon_{\rm vM}\le0.10$ caps fixed-$B_r$ ($0.8$–$2.0\times10^{15}$ G) $\ell=2,m=0$ modes at $\xi_{\rm surf}\le27.4$–$33.1$ m ($n=1$) and 13.7–16.2 m ($n=3$), tightened by $E\le10^{44}$ erg to 10.9–18.6 m and 5.9–13.5 m (#10051's $0.006R_*$ gives $E=(1.42$–$14.0)\times10^{45}$ erg, $\epsilon_{\rm vM}=0.212$–$0.513$). Dipole-weighted $m=\pm1$ modes ($\ell=1,2$, peaking at $\theta=0$) are strain- and energy-safe at $\xi/R_*=1.5\times10^{-3}$ (625 Hz) / $8.0\times10^{-4}$ (1840 Hz): $\epsilon_{\rm vM}=0.048$–$0.064$, $E_{\rm glob}=(1.29$–$7.67)\times10^{43}$ erg. WKB core damping is 11.5–33.2 ms (normal) / 14.7–25.9 ms (SC, $H_{c1}=10^{15}$ G). 2D GR FEM ($\Delta f/f=0.07\%$, $\Delta\tau/\tau=0.83\%$) shows SC cuts equatorial $n=1$ lifetimes 2.0–2.9x to 34.9–51.0 ms (S1) / 47.2–60.8 ms (S2) ($a_{\rm foot}\le10^{-8}$).

2. **Exterior Continuum & Global Open-Field Damping ($f_{\rm core}=0$):** Toroidal & poloidal Cauchy-residue theorems match BVPs to 0.07–1.71% ($Q=300$) and 0.02–0.78% ($Q=200$). On open caps ($R_{\rm open}=10$–$35R_*$, $1/f_{\rm cap}=19.5$–$69.5$), $\tau_{\rm col}=8\pi c\Sigma_{\rm eff}/B_{\rm pole}^2=0.031$–$0.230$ s is only the **isolated polar-cap column** drain time ($\tau_{\rm hor}=1.47$–$2.78$ ms $\ll\tau_{\rm col}$). Global modes decay as $\tau_{\rm open,glob}=\mathcal{G}_{\ell m}\tau_{\rm col}$: 1.36–16.20 s ($n=1$) / 0.63–4.83 s ($n=3$) uniform; 0.49–8.83 s / 0.19–1.86 s ($m=\pm1$); 1.26–127.6 s / 0.51–27.8 s ($m=0$). Combined losses give $\tau_{\rm ext,tot}=0.71$–$2.62$ s ($\ell=1,m=1$) and 0.16–0.66 s ($\ell=2,m=1$) at 625 Hz (0.05–0.24 s at 1840 Hz; 0.65–14.76 s / 0.09–0.71 s for $m=0$), sustaining ~0.5 s bursts while barring ~100 s ringing. $Q_{\rm foot}=200$–$9241$, $\tau_{\rm relax}=(2.4$–$38)\times10^{-13}$ s, $Q_{\rm drag}=5.6\times10^4$–$6.8\times10^6$.

3. **Current-Driven RCS No-Go:** Fourier rectification of $|1+\eta\cos\varphi|$ gives $a_1\le4/\pi$ and $a_2/a_1\to\eta/3$; over $\theta_v\in[15^\circ,85^\circ]$ and $Q_{\rm ext}\in[3,100]$ at $\xi/R_*=3\times10^{-4}$, 2–45 keV rms stays $\le1.86$–$3.63\%$.

4. **Drag-Locked Magnetic-Tilt RCS ($Q_{\rm ext}=1$), $m=0$ Suppression, $m=\pm1$ Waves & Two Tensions:** Full 24-phase profiles (auditing the legacy `argmax` rule, $F/F_{\max}\ge0.30$) show Lead ($330^\circ$) vs Trail ($60^\circ$) asymmetry in the baseline uniform wave (100–200 keV: 8.99% vs 14.41% at 625 Hz; 14.16% vs 22.51% at 1840 Hz). True $m=0$ profiles drop 2–45 keV rms to 1.44% / 2.25%. Self-consistent $m=\pm1$ ($\ell=2$) waves ($T=5$ keV, 0% saturation) give stronger-edge rms of 4.62–8.81% (2–45 keV) / 9.22–13.90% (100–200 keV) at 625 Hz and 8.05–15.53% / 14.55–21.53% at 1840 Hz (surfing 1.37–11.79x). **Two tensions remain:** (i) stronger-edge rms rises with energy, conflicting with RXTE 625 Hz peaking <45 keV without RHESSI 100–200 keV detection; (ii) a $\delta B/B_0=0.06$ packet giving 20.19% (2–45 keV) predicts 42.36% (25–100) and 84.90% (100–200 keV; $2f=16.11\%$), while WKB scaling breaks the crust.
```
