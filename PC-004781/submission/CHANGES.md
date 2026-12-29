# Revision Summary for PC-004781 (Issue #11795)

This document details how each of the three reviewer requests on issue `#11795` was addressed, together with exact old-vs-new numerical comparisons, narrowed claims, and bibliography/verification audits.

---

## Request 1: Withdraw or reconcile the statement that $B_{\rm seed,surv}$ explains memory loss in Varma, Müller & Schneider (2023)

### What changed
- **Withdrawn claim:** Removed the previous statement (*"This analytically explains the 3D MHD result of Varma, Müller & Schneider (2023): their strong-field non-rotating model used a twisted-torus seed peaking at $10^{12}\text{ G}$ centrally (lower shell-averaged amplitude, below $B_{\rm seed,surv}$), so post-bounce turbulence and reconnection rapidly erased initial field memory..."*) from `## Result`, `## Derivation`, and `## Comparison with known results`.
- **Direct analytical & numerical computation of Varma et al.'s twisted-torus seed (added to `SOLUTION.md` Sec. 1.2 and `verify.py` Part 2):**
  - Computed $\mathbf{B} = \nabla \times \mathbf{A}$ for Varma et al. (2023, Eqs. 1–3; $B_0 = 10^{12}\text{ G}, R_0 = 5000\text{ km}$, $\mathcal{R}=r/R_0$), verified numerically to $3.80\times 10^{-10}$, proving $|\mathbf{B}(r)| = B_0 [1 + (r/R_0)^2]^{-2}$ (independent of $\theta$).
  - Across $r \le 1500\text{ km}$: $|\mathbf{B}(r)| = 0.842\text{--}1.000\times 10^{12}\text{ G}$, volume-RMS $= 9.024\times 10^{11}\text{ G}$ ($E_{\rm tor}/E_{\rm tot} = 12.3\%$). Inside the $2000\text{ km}$ Si/O interface of Varma et al. Fig. 1: $|\mathbf{B}(2000\text{ km})| = 7.432\times 10^{11}\text{ G}$, volume-RMS $= 8.388\times 10^{11}\text{ G}$.
- **Explicit presentation as a quantitative tension:**
  - **Old claim:** Seed was "below $B_{\rm seed,surv}$", explaining memory loss.
  - **New result:** At $R_{\rm Fe}=1500\text{ km}$, Varma et al.'s volume-RMS seed ($9.02\times 10^{11}\text{ G}$) **exceeds** three of the five contracted $B_{\rm seed,surv}$ benchmarks — Low-M ($2.99\times 10^{11}\text{ G}$, ratio $3.02$), Late ($3.84\times 10^{11}\text{ G}$, ratio $2.35$), Mid ($5.70\times 10^{11}\text{ G}$, ratio $1.58$) — and is comparable to Early ($9.18\times 10^{11}\text{ G}$, ratio $0.98$) and High-M ($1.09\times 10^{12}\text{ G}$, ratio $0.83$). At Varma et al.'s $R_{\rm Fe}=2000\text{ km}$ Si/O interface, $8.39\times 10^{11}\text{ G}$ exceeds **all five** contracted thresholds ($1.37\text{--}4.98\times$) and even bloated early-PNS thresholds ($1.05\text{--}1.39\times$).
- **Quantitative physical & numerical diagnosis of the tension (`verify.py` Parts 2b–2c):**
  1. *Non-homologous local density compression:* From Varma et al. Fig. 1 densities ($\rho_{\rm init} = 6\times 10^9 \to 3\times 10^7\text{ g cm}^{-3}$ across $r = 200\text{--}1500\text{ km}$), local compression $(\rho_{\rm conv}/\rho_{\rm init})^{2/3}$ to $\rho_{\rm conv} = 5\times 10^{13}\text{ g cm}^{-3}$ compresses the inner $1000\text{ km}$ to $4.10\times 10^{14}\text{--}3.67\times 10^{15}\text{ G} < B_{\rm eq,conv} = 5.16\times 10^{15}\text{ G}$, while outer layers ($1500\text{ km}$) compress to $1.18\times 10^{16}\text{ G} > B_{\rm eq,conv}$ (consistent with the transient $B_{\rm rms} \sim 2\times 10^{16}\text{ G}$ peak at $t=0.21\text{ s}$ in Varma et al. Fig. 12a).
  2. *Bloated early PNS radius:* At $t = 0.20\text{--}0.31\text{ s}$ in Varma et al. Fig. 11, $R_{\rm PNS} = 34 \to 24\text{ km}$, raising $B_{\rm seed,surv}(1500\text{ km})$ to $1.07\text{--}1.42\times 10^{12}\text{ G}$.
  3. *Two-sided convergence & early wind expansion:* Weak-field amplification up to $E_{\rm PNS} \sim 10^{47}\text{ erg}$ plus surface flux expansion once accretion ceases ($t \approx 0.2\text{ s}$) in the strong-field run.
  4. *Numerical reconnection:* Varma et al. (2023, Sec. 3.3) explicitly warn that $1.4^\circ$ angular resolution may overestimate interior reconnection; thus whether $\sim 10^{12}\text{ G}$ fossil fields lose interior memory at physical $\mathrm{Rm} > 10^{16}$ is explicitly listed as open.

---

## Request 2: Narrow exclusivity conclusions and add non-rotating post-bounce amplification to the regime map

### What changed
- **Narrowed exclusivity wording everywhere (`## Result`, `## Derivation`, `## Comparison with known results`):**
  - **Old:** `"only dynamo channel remaining open for RCW 103"` and `"primary magnetar channel"`.
  - **New:** Narrowed to `"the only nominal 1.4 M_sun spherical-shell rotation-powered dynamo window remaining open for RCW 103"` and `"a leading rotation-powered candidate"` (having the widest energetically open spin window among calibrated 3D rotation-powered spherical-shell models).
- **Added two previously omitted channels directly to the energetic-window analysis, regime-map table, and `verify.py` (Part 5):**
  1. **Non-rotating / very slowly rotating post-bounce amplification** (Müller & Varma 2020; Matsumoto et al. 2022; Varma, Müller & Schneider 2023; Sykes & Müller 2024):
     - Explicitly classified as **energetically open for all SNRs including RCW 103** ($P = 73\text{ ms} \Rightarrow E_{\rm rot} = 5.63\times 10^{48}\text{ erg}$ and $P = 1.86\text{ s} \Rightarrow 9.01\times 10^{45}\text{ erg}$ in Varma et al. 2023; $P = 45\text{ ms}\text{--}1.8\text{ s} \Rightarrow E_{\rm rot} \le 1.46\times 10^{49}\text{ erg}$ in Sykes & Müller 2024) — **not** excluded on energetic grounds.
     - Explicitly explained why it is **not** yet established as a persistent Galactic magnetar channel (while naturally producing ordinary radio pulsars): (a) Varma et al.'s strong-field surface dipole ($2\times 10^{14}\text{ G}$) is already declining at $0.31\text{ s}$ due to incipient neutrino-wind flux expansion; (b) longer ($0.93\text{--}1.59\text{ s}$) `CoCoNuT-FMT` non-rotating runs across $9.5\text{--}24\,M_\odot$ (Sykes & Müller 2024) yield only pulsar-scale surface dipoles ($10^{12}\text{--}10^{13}\text{ G}$, $<0.1\text{--}1\%$ of $B_{\rm rms}$, randomly fluctuating on ms timescales) after shock revival quenches surface shear accretion; (c) generic persistence of $2\text{--}5\times 10^{14}\text{ G}$ dipoles would overproduce magnetars relative to radio pulsars and lacks a demonstrated coherent $\gtrsim \text{few}\times 10^{15}\text{--}10^{16}\text{ G}$ internal toroidal energy reservoir.
  2. **Full-core deep convective dynamos** (Masada, Takiwaki & Kotake 2022, Table 1; late-time full-core convection in White et al. 2022):
     - Computed $B_{\ell=1\text{--}3} = \sqrt{8\pi \epsilon_{\rm Mm}^{\ell=1\text{--}3}}$ directly from Masada et al. Table 1: $3.23\times 10^{14}\text{ G}$ at $P = 16.67\text{ ms}$ ($E_{\rm rot} = 1.07\times 10^{50}\text{ erg}$) and $1.21\times 10^{14}\text{ G}$ at $P = 33.33\text{ ms}$ ($E_{\rm rot} = 2.66\times 10^{49}\text{ erg}$), showing that full-core convection lowers the Rossby threshold into the RCW 103 energetic window ($E_{\rm SNR} = 10^{50}\text{ erg}$), alongside low-mass/low-$\Phi_0$ shell convective scaling ($P_{\max} = 15.37\text{ ms} > 14.05\text{ ms}$ for $I=10^{45}\text{ g cm}^2$).

---

## Request 3: Stop listing $E_{\rm eq}\ln(1 + E_{\rm rot}/E_{\rm eq})$ as new and credit Dall'Osso, Shore & Stella (2009) Eqs. (28)–(29)

### What changed
- **Attribution corrected throughout (`## Result`, `## Which open part`, `## Derivation` Sec. 2, `## Comparison with known results`):**
  - Stopped claiming $E_{\rm eq}\ln(1 + E_{\rm rot}/E_{\rm eq})$ (or its application to SNR energy limits) as new anywhere.
  - Explicitly credited $\Delta E_{\rm em}/E_{\rm rot} = \ln(1+x)/x$ ($x = E_{\rm rot}/E_{\rm eq}$) and its SNR-energy inversion to **Dall'Osso, Shore & Stella (2009), Eqs. (28)–(31)**.
- **Direct reproduction & convention reconciliation (`verify.py` Part 4a & 4c):**
  - Reproduced Dall'Osso et al. (2009) Fig. 3 verbatim ($R=12\text{ km}, I=1.4\times 10^{45}\text{ g cm}^2$, vacuum $f_{\rm mag}=2/3$, $n=1$ polytrope virial $\kappa_\epsilon = 3.341\times 10^{-6}$, polar $B_d = 2\times 10^{14}\text{ G} \Leftrightarrow B_{\rm eq}=10^{14}\text{ G}$, $P_i=2.0\text{ ms} \Rightarrow B_{\rm tor,\min}=4.52\times 10^{16}\text{ G}$, $\log_{10}(E_B/\mathrm{erg}) = 50.77$).
  - Added sensitivity table across **four** explicit braking/ellipticity conventions (Canonical FF + Cutler $\kappa_\epsilon = 1.00\times 10^{-6}$; Canonical FF + DO09 virial $\kappa_\epsilon = 3.34\times 10^{-6}$; Dall'Osso Vac + DO09 virial; Compact Vac + $n=1$ virial $\kappa_\epsilon = 1.61\times 10^{-6}$):
    - **Old lower floor (favorable vac, $\kappa_\epsilon=1.6\times 10^{-6}$):** $B_{\rm tor,\min} \ge 6.13\times 10^{16}\text{ G}$, $f_{\rm GW}(10^{16}\text{ G}) \le 0.31\%$.
    - **New lower floor (including Dall'Osso's own larger virial $\kappa_\epsilon=3.34\times 10^{-6}$ + vacuum braking):** $B_{\rm tor,\min} \ge 5.38\times 10^{16}\text{ G}$ (for polar $3\times 10^{14}\text{ G} \Rightarrow B_{\rm eq}=1.5\times 10^{14}\text{ G}$), $7.60\times 10^{16}\text{ G}$ ($B_{\rm eq}=3\times 10^{14}\text{ G}$), and $9.92\times 10^{16}\text{--}1.81\times 10^{17}\text{ G}$ under force-free + DO09 virial; $f_{\rm GW}(10^{16}\text{ G}) < 0.89\%$ across all four conventions (and $<0.03\%$ under canonical FF + Cutler).
- **Clarified exact scope of what is added beyond Dall'Osso et al. (2009):**
  1. Verification of inclination-angle monotonicity under Spitkovsky (2006) force-free braking ($f_{\rm mag} = 1 + \sin^2\chi$) as well as vacuum braking.
  2. Explicit evaluation of Dall'Osso et al.'s ejecta transfer efficiency parameter $\beta = f_{\rm kin} = 94.97\text{--}99.81\%$ from the Kasen & Bildsten (2010) trapped-radiation ODE.
  3. Direct confrontation against post-2019 magnetar observations (Beniamini et al. 2019; Zhou et al. 2019 RCW 103) and 2020–2025 3D PNS dynamo toroidal ceilings ($10^{16}\text{ G}$ convective; $(2\text{--}3)\times 10^{16}\text{ G}$ Tayler–Spruit), while explicitly retaining Dall'Osso et al.'s caveats regarding $n < 3$ braking or geometry factors $\eta \gg 1$.

---

## Additional Quality, Citation, and Number Audits

- **Opened-source verification:** Every one of the 40 entries in `## Sources` was directly downloaded and read from arXiv. Removed four unopened non-arXiv entries from the previous bibliography (`Thompson & Duncan 1993`, `Christensen & Aubert 2006`, `Christensen et al. 2009`, `Weiss 1966`), corrected the misattributed `arXiv:1212.0136` citation from `Gastine, Duarte & Wicht (2012)` to its true paper (`Gastine et al. 2013, A&A 549, L5`), added the four newly opened non-rotating/full-core studies (`Müller & Varma 2020`, `Matsumoto et al. 2022`, `Masada et al. 2022`, `Sykes & Müller 2024`), and verified Heger, Woosley & Spruit (2005) Table 3 verbatim ($B_r = 10^6\text{ G}$ at $R=1200\text{ km}$, reported alongside the generous $B_r \le 10^8\text{ G}$ ceiling).
- **Wording & formatting audit:** Removed unproved uses of "exact", "first-principles", and "definitive"; verified exact 7-section `##` structure; re-ran `python3 -W error /workspace/submission/PC-004781/verify.py` (runtime $3.37\text{ s}$, exit code 0) and matched every number in `SOLUTION.md` to stdout.
