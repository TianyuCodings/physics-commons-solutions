# Revision Round 2 Changes for PC-000810 (Issue #11605)

This revision addresses **both** reviewer requests from Issue #11605 (`revision-2`). All calculations are independently reproduced by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only; zero network or file I/O; run with `python3 -W error verify.py` from an isolated working directory, zero warnings, exit code `0`, runtime `106.01 s`).

---

## Request 1 — Compare runs with and without recalescence using one inner-core growth law, and report growth-law effects separately

**Reviewer critique:**
> *Please compare the runs with and without recalescence using one inner-core growth law. In run_coupled the no_recalescence branch uses Cr_pre and Tc_pre_rev (no outer-core compositional depression of the liquidus) while the recalescence branch uses Cr_tab and Tc_eq_rev, so the ages differ by about 60 to 250 Myr even at zero supercooling (Table 5A, δρ=0.8: 665–805 against 790–980 Ma), where there is nothing to recalesce. When we ran the no-recalescence cases with Cr_tab and Tc_eq_rev, they agreed with the recalescence cases at 0 K and stayed above 300 Ma at 40 to 60 K for all three compositions (δρ=0.8 at 60 K: about 430–490 Ma instead of 170–185 Ma), so please correct the age comparisons and the claim that the published '>40 K gives <300 Ma' result comes from omitting recalescence, reporting any effect of the growth law separately.*

**How addressed:**
1. **Refactored `run_coupled` (`verify.py`) to decouple `growth_law` from `rec_mode`:**
   - **Old (Round 1):** `no_recalescence` silently used `Cr_pre` / `Tc_pre_rev` ($dT_m/dc = 0$, **Growth Law B**) while `recalescence` used `Cr_tab` / `Tc_eq_rev` ($dT_m/dc \ne 0$, **Growth Law A**), producing a `60–250 Myr` offset even at $\delta T = 0\text{ K}$ (`590–690` vs. `650–770 Ma` for $\delta\rho=0.6$; `665–805` vs. `790–980 Ma` for $\delta\rho=0.8$; `735–870` vs. `935–1120 Ma` for $\delta\rho=1.0$).
   - **New (Round 2):** `run_coupled` takes explicit `growth_law` (`'eq'` = Growth Law A vs. `'pre'` = Growth Law B) independently of `rec_mode` (`'recalescence'`, `'no_recalescence_eq'`, `'no_recalescence_stall_clean'`, `'no_recalescence_stall_swap'`, `'no_recalescence_pre'`). Every recalescence vs. no-recalescence comparison now uses **one unified growth law**.
2. **Corrected unified Growth Law A age comparisons (`verify.py` Table 5A & Table 5C):**
   - **Exact $0\text{ K}$ agreement across all modes:** On Reconciled Leeds ($k=70$, $L=750\text{ kJ kg}^{-1}$, $P_{\rm liq}$), `rec(eta=1)`, `no-rec(comp-eq)`, `no-rec(stall-cl)`, `no-rec(FateB e=0)`, and the reviewer's direct-swap variant all agree at $0\text{ K}$: `650–770 Ma` ($\delta\rho=0.6$), `790–980 Ma` ($\delta\rho=0.8$; 1 Myr step exact check: `980 Ma` vs. `980 Ma`, diff `0 Myr`), and `935–1120 Ma` (`935–1115 Ma` on 5 Myr step, $\delta\rho=1.0$). On Davies (2015) Table 5C, all modes agree at `935 Ma` (`statP`) and `805 Ma` (`dynP`).
   - **Omitting thermal recalescence alone (`no-rec(comp-eq)`) stays strictly $> 300\text{ Ma}$ at $40\text{–}60\text{ K}$ for ALL three compositions** (reproducing the reviewer's check):
     - $\delta\rho = 0.6$: `440–500` ($40\text{ K}$), `375–415` ($50\text{ K}$), `305–335 Ma` ($60\text{ K}$) vs. `rec(eta=1)` `510–585`, `475–540`, `440–495 Ma` (Old mixed `no-rec`: `365–405`, `290–315`, `200–210 Ma`).
     - $\delta\rho = 0.8$: `570–670` ($40\text{ K}$), `500–575` ($50\text{ K}$), **`425–480 Ma`** ($60\text{ K}$; reviewer direct-swap `Cr_tab/Tc_eq + r_sc`: **`435–490 Ma`** at $60\text{ K}$, matching the reviewer's `~430–490 Ma`) vs. `rec(eta=1)` `650–775`, `615–725`, `575–675 Ma` (Old mixed `no-rec`: `395–450`, `300–325`, `170–185 Ma`).
     - $\delta\rho = 1.0$: `675–785` ($40\text{ K}$), `600–690` ($50\text{ K}$), `520–590 Ma` ($60\text{ K}$) vs. `rec(eta=1)` `785–900`, `745–850`, `705–795 Ma` (Old mixed `no-rec`: `415–460`, `285–310`, `125–130 Ma`).
   - Also omitting fast-phase solute export (`no-rec(FateB e=0)` on Growth Law A) stays $> 300\text{ Ma}$ at $40\text{–}50\text{ K}$ (`320–355`, `365–410`, `375–405 Ma` at $50\text{ K}$) and crosses $< 300\text{ Ma}$ only at $60\text{ K}$ (`230–245`, `220–230`, `160–165 Ma`).
   - On Davies (2015) unified Growth Law A (Table 5C): `statP` `no-rec(comp-eq)` gives `805, 630, 535, 435 Ma` at $20, 40, 50, 60\text{ K}$ (vs. `rec(eta=1)` `845, 755, 710, 670 Ma`); `dynP` `no-rec(comp-eq)` gives `640, 400 Ma` at $20, 40\text{ K}$ (infeasible $\ge 50\text{ K}$).
3. **Separate report of the Growth Law B effect (`verify.py` Table 5A-GL & Table 5C note) + withdrawal of the single-cause attribution:**
   - **Growth Law B (`Cr_pre` / `Tc_pre_rev`, $dT_m/dc = 0$, matching Davies 2015 Eq. 3, Greenwood et al. 2021 Eq. 9, and Leeds default `use_new_Cr = False`)** shifts $\tau_{\rm IC}$ downward **already at $0\text{ K}$** by **`-60 to -80 Myr`** ($\delta\rho=0.6$: `590–690 Ma`), **`-120 to -175 Myr`** ($\delta\rho=0.8$: `670–805 Ma`), and **`-200 to -250 Myr`** ($\delta\rho=1.0$: `735–870 Ma`) on Reconciled Leeds, and by **`-160 Myr`** (`935 -> 775 Ma`, `statP`) / **`-125 Myr`** (`805 -> 680 Ma`, `dynP`) on Davies (2015).
   - Within Growth Law B, `rec_pre(eta=1)` agrees with `no-rec_pre` at $0\text{ K}$ and remains $> 300\text{ Ma}$ at $60\text{ K}$ (`380–420`, `450–510`, `500–565 Ma`), whereas `no-rec_pre` crosses $< 300\text{ Ma}$ at $50\text{ K}$ (`285–310`, `300–325 [1 Myr: 297]`, `285–315 Ma`) and $60\text{ K}$ (`200–210`, `170–185`, `125 Ma`).
   - **Withdrawn claim & exact three-factor decomposition ($\delta\rho=0.8, 60\text{ K}$):** We **withdraw** the claim that Wilson et al. (2025a)'s `>40 K -> <300 Ma` result comes solely from omitting recalescence. Moving from `rec(eta=1)` (`575–675 Ma`) to `no-rec_pre` (`170–185 Ma`) decomposes into three separated effects:
     1. Omitting thermal recalescence alone at fixed Growth Law A: `575–675 -> 425–480 Ma` (**`-150 to -195 Myr`**, stays $> 300\text{ Ma}$);
     2. Also omitting fast-phase solute export (`Fate B, eta=0`) at fixed Growth Law A: `425–480 -> 220–230 Ma` (**`-205 to -250 Myr`**, crossing $< 300\text{ Ma}$ at $60\text{ K}$);
     3. Switching Growth Law A $\to$ B (`dT_m/dc = 0` in $C_r$): `220–230 -> 170–185 Ma` (**`-45 to -50 Myr`**, or `-125 to -165 Myr` with recalescence).
4. **Additional primary-source verification refinements:**
   - Replaced the unverified Round-1 `4.97%` (`+4.25 K`) pressure-work sensitivity line with the direct hydrostatic integral $\int \alpha_T T_a (P_{\rm now} - P_{\rm liq})\,dV / C_{\rm cen} = +1.17\text{ K}$ ($\alpha_T = 1.35\times 10^{-5}\text{ K}^{-1}$, Davies 2015 Table 1) plus exact verified Davies (2015) Table 4 pressure heating ($Q_P + Q_{PL} = 1.06\text{ TW} \implies +26\text{ Myr}$, $451 \to 477\text{ Myr}$).
   - Verified and updated bibliographic entries directly from opened PDFs/HTML: Lasbleis, Kervazo & Choblet (2020) exact title (*The fate of liquids trapped during the Earth's inner core growth*); Wilson et al. (2025b) Author Correction (`10.1038/s41467-025-66094-z`, renumbering CNT equations to Eqs. 7–16); Insixiengmay & Stixrude (2024, `arXiv:2409.07681`).

---

## Request 2 — Update issue text (and `PC-000810/README.md`) to match revised write-up and remove stale `artifact`/`refuted`/`772 km` claims

**Reviewer critique:**
> *Please update the issue text to match the revised write-up. The 'Which open part' and 'Earlier submissions' fields still call the published age limit an artifact of omitting recalescence, or refuted, and still claim a joint match at 60 K with a 772 km radius, which your own Table 5D places outside the 300 to 750 km range.*

**How addressed:**
1. **Complete audit of `issue_11605.json` and pinned `PC-000810/README.md`:**
   - Confirmed that Round 1 had updated only `### Result` and `### Materials` on GitHub Issue #11605 (leaving **Title**, `### Which open part does this address?`, and `### Earlier submissions this builds on` stale from Round 0, and truncating `### Result` at 3,500 chars and `### Sources used` at 3,000 chars), and that `PC-000810/README.md` in the pinned materials commit (`0b95bb44...`) was still the unupdated Round-0 write-up containing `"artifact of omitting recalescence"`, `"refutation of the \delta T > 40 K => \tau_IC < 300 Ma bound"`, and `"r_rec = 772.0 km ... reconciling \delta T \approx 50-60 K with both the Ediacaran-Cambrian dynamo renewal and the seismic IMIC"`.
2. **Zero stale claims anywhere in `SOLUTION.md` and `verify.py`:**
   - Removed every occurrence of `"artifact of omitting recalescence"`, `"refuted"`/`"refutes"` (for the age limit), and any claim of a joint match at `60 K` with `772 km` across all 7 sections of `SOLUTION.md`.
   - Explicitly confirmed in `## Result`, `## Derivation`, `Table 5D`, and `## Comparison with known results` that on Davies `dynP` ($\eta = 1$), $60\text{ K}$ gives $r_{\rm rec} = 767.3\text{ km}$ (`768.6 km` coupled 1 Myr)—like the earlier Round-0 `772.0 km`—strictly **outside** `300–750 km`, with the exact IMIC window `[8.3, 56.7] K` and the exact joint Ediacaran+IMIC overlap `[54.3, 56.7] K` (`450–750 Ma`: `[12.2, 56.7] K`).
3. **Sized all four synced sections strictly below GitHub's uploader truncation limits** so zero mid-word truncation can occur:
   - `## Result`: **`3482` / 3,500 chars**
   - `## Which open part`: **`1470` / 1,500 chars**
   - `## Comparison with known results`: **`2326` / 2,494 chars** (fits `< 2,500` even with `"None. "` prefix)
   - `## Sources`: **`2881` / 3,000 chars**

---

## GitHub Issue #11605 & Materials `PC-000810/README.md` Sync Instructions (for publisher)

When publishing Revision Round 2 to Issue #11605 (`OpenRSI-Foundation/physics-commons#11605`) and `TianyuCodings/physics-commons-solutions`, **apply ALL six updates below** (do not update only `### Result` and `### Materials`):

### 1. Update Issue #11605 Title
Replace the stale Round-0 title (`...recalescence energy and liquidus corrections to Wilson et al. (2025)`) with:
```text
[PC-810] Solution: Inner-core nucleation supercooling, mushy recalescence, growth-law separation, Fubini-CNT audit, and age-conditional early-dynamo bounds
```

### 2. Overwrite `### Which open part does this address?` (1470 chars, `< 1,500` — untruncated)
```markdown
PC-000810 asks (i) *when Earth's solid inner core first nucleated* given supercooling kinetics and seismic/paleomagnetic constraints, and (ii) *what power sources sustained the pre-ICN geodynamo* back to $\ge 3.4$–$3.5$ Ga.

We advance three open gaps in the 2023–2026 literature:
1. **Recalescence, mushy export, & growth-law separation (Wilson et al., 2025a; Lasbleis et al., 2020; Zhai et al., 2026):** We reconcile Davies (2015) and Leeds `thermal_history`, compare recalescence vs. no-recalescence under one unified equilibrium growth law ($dT_m/dc\ne 0$) while isolating omitting $dT_m/dc$ in $C_r$, model incomplete export ($\eta\in[0,1]$) with Fate A/B compaction, and map exact joint IMIC+age intervals.
2. **Self-consistent 2D CNT audit (Wilson et al., 2025b; Zhai et al., 2026):** We replace the boxcar volume with the Fubini-reduced 2D spherical+temporal CNT integral and test each alloy against its own adiabatic recalescence ceiling ($\eta=1, 0$).
3. **Age-conditional pre-ICN bounds (Driscoll & Davies, 2023; Wilson et al., 2022, 2023b):** We derive closed-form pre-ICN $T_{\rm CMB}(3.5\text{ Ga})$ floors conditional on $\tau_{\rm IC}\in[0.5,1.5]$ Ga, prove the Critical Conductivity Theorem, and audit coupled DB14 feasibility for finite $E_{J,\min}>0$.

**Still open:** Identifying an Fe–Ni–light-element or heterogeneous pathway below $\sim 70$–$210$ K; constraining $\eta$ via 3D slurry/mush dynamics; narrowing core $k$ and mantle heat-flux history.
```

### 3. Overwrite `### Earlier submissions this builds on` (2326 chars, `< 2,494` — untruncated)
```markdown
None. - **Prior Physics Commons submissions:** Only our prior submission **Issue #11605** (`PC-810`), updated in Revision Round 2 to unify the growth law across recalescence comparisons and synchronize every field with the revised write-up.
- **Wilson et al. (2025a, *Nat. Rev. Earth Environ.*) & Lasbleis et al. (2020):**
  - *Published:* Models omitting rapid-growth latent/gravitational energy (p. 149) yield $\delta T_{\max}=77$ K ($\delta\rho=0.6$), $<60$–$72$ K ($\delta\rho=0.8,1.0$), $\tau_{\rm IC}<300$ Ma for $\delta T>40$ K (Fig. 6), and IMIC (300–750 km) at 5–40 K. Lasbleis et al. (2020) show viscous compaction takes $O(10^7$–$10^8\text{ yr})$.
  - *New here:* Reconciling Leeds and Davies baselines (79.0 K at $\delta\rho=0.6$), we compare recalescence and no-recalescence under **one unified Equilibrium Growth Law A** (`Cr_tab`/`Tc_eq_rev`, $dT_m/dc\ne 0$): all modes agree at 0 K, and omitting thermal recalescence alone stays $>300$ Ma at 40–60 K for all three compositions ($\delta\rho=0.8$, 60 K: 425–480 Ma, direct swap 435–490 Ma vs. 575–675 Ma with $\eta=1$ recalescence). We withdraw the attribution of `>40 K -> <300 Ma` solely to omitted recalescence and separately quantify omitted fast-phase solute export (`Fate B, eta=0`: 220–230 Ma at 60 K) and Growth Law B (`Cr_pre`/`Tc_pre_rev`, $dT_m/dc=0$, shifting ages -60 to -250 Myr at 0 K and reaching 170–185 Ma at 60 K). Across $\eta\in[0,1]$, IMIC windows widen continuously (5.6–32.1 to 7.8–65.3 K on Leeds `P_liq`; 6.8–22.1 to 8.3–56.7 K on Davies `dynP`, where 60 K gives 767.3–768.6 km $>750$ km outside IMIC and Ediacaran+IMIC overlap is [54.3, 56.7] K).
- **Wilson et al. (2025b) & Zhai et al. (2026):** Fubini 2D CNT lifts $\text{Fe}_{0.90}\text{C}_{0.10}$ $1\sigma$ thresholds to 428.3–430.2 K ($>420$ K), leaving $\ge 116.2$ K deficit above its adiabatic ceiling (303.1–312.2 K at $\eta=1$, 182.4 K at $\eta=0$); Zhai et al.'s $\sim 250$ K exceeds all Alfè `dynP` adiabatic ceilings (163.0–233.5 K).
- **Driscoll & Davies (2023) & Wilson et al. (2022, 2023b):** Age-conditional Grönwall/Bernoulli bounds map $T_{\rm CMB}(3.5\text{ Ga})$ across $\tau_{\rm IC}\in[0.5,1.5]$ Ga ($\tau_{\rm IC}^*=1.00$ Ga for $k=70+1.3$ TW $^{40}$K, $E_J\ge 0$), prove $k_{\rm crit}=58.58$–$75.94$ W/m/K, and show the low-$T_m$ scenario fails for $E_J\ge 100$ MW/K.
```

### 4. Overwrite `### Result` (3482 chars, `< 3,500` — untruncated)
```markdown
Within the 1D core–mantle and CNT framework of Davies (2015), Greenwood et al. (2021), Driscoll & Davies (2023), and Wilson et al. (2025a,b), we establish four results—comparing recalescence and no-recalescence under one growth law while isolating growth-law effects separately:

1. **Unified growth-law comparison, baseline bridge, & incomplete recalescence ($\eta\in[0,1]$):**
   - *Baseline bridge:* Code differences ($T_{m,\rm Fe}$, $P_{\rm liq}$, adiabat, Si) bridge Davies (2015) (60.9 K) to Leeds/Wilson et al. (2025a) (77 K, 4360 K) at $\delta\rho=0.6$ $\to$ **79.0 K** (4371 K).
   - *Unified Growth Law A (`Cr_tab`/`Tc_eq_rev`, $dT_m/dc\ne 0$, Table 5A):* All modes agree at 0 K (650–770, 790–980, 935–1120 Ma; 1 Myr diff 0 Myr). Omitting thermal recalescence (`no-rec(comp-eq)`) stays **$>300$ Ma** at 40–60 K for all compositions (305–335, 425–480 [swap 435–490], 520–590 Ma at 60 K vs. `rec(eta=1)` 440–495, 575–675, 705–795 Ma). Thus `>40 K -> <300 Ma` does **not** come solely from omitting recalescence. At $\delta\rho=0.8$, 60 K, 575–675 $\to$ 170–185 Ma separates into: (i) omitting thermal recalescence (-150 to -195 Myr, $>300$ Ma); (ii) omitting fast-phase solute export (`Fate B, eta=0`: -205 to -250 Myr to 220–230 Ma); (iii) switching to **Growth Law B** (`Cr_pre`/`Tc_pre_rev`, $dT_m/dc=0$, Table 5A-GL), shifting ages **-60 to -250 Myr at 0 K** and -45 to -50 Myr (170–185 Ma; 297 Ma at 50 K).
   - *Incomplete export ($\eta\in[0,1]$):* Local freezing ($\eta=0$, $L/c_p=1049$–$1401$ K) gives $\bar f_s=1.0$–$2.6\%$ ($\tau_{\rm cond}=37.8$–$626.2$ Myr; compaction 35.2 Myr), so $\eta=1$ is a convective/slurry end-member. On Leeds ($\delta\rho=0.8, P_{\rm liq}$), $\eta=0\to 1$ shifts $\delta T_{\max}$ from 71.8 to 211.4 K (Davies `dynP`: 43.7 to 200.6 K [201.9 K eq.]), $r_{\rm rapid}(60\text{ K})$ from 1085.4 to 724.0 km, and IMIC (300–750 km) from 5.6–32.1 to 7.8–65.3 K (Davies `dynP`: 6.8–22.1 to 8.3–56.7 K). Compaction (Fate A) keeps 575–695 Ma; uncompacted melt (Fate B) falls to 220–230 Ma.

2. **Fubini 2D CNT audit:** 1D Fubini reduction (err. $4.61\times 10^{-15}$) shrinks $\mathcal{I}_{\rm eff}$ by $3.6\times 10^3$–$9.6\times 10^3\times$, lifting $\text{Fe}_{0.90}\text{C}_{0.10}$ $\delta T_{\rm req}$ to **500.3/502.5 K** ($1\sigma$ lower edge **428.3/430.2 K** $>420$ K), $\ge 116.2$ K above its adiabatic ceiling (303.1–312.2 K at $\eta=1$; 182.4 K at $\eta=0$). Zhai et al.'s $\sim 250$ K exceeds all Alfè `dynP` ceilings (163.0–233.5 K).

3. **Age-conditional pre-ICN bounds & $k_{\rm crit}$:** Grönwall/Bernoulli $T_{\rm CMB}(3.5\text{ Ga})$ floors fall with $\tau_{\rm IC}$: $k=70+1.3$ TW $^{40}$K ($E_J\ge 0$) drops from 4601.4 (0.5 Ga) and 4580.3 (0.6 Ga) to 4499.4 (1.0 Ga) and 4406.5 K (1.5 Ga; $\tau_{\rm IC}^*=1.00$ Ga, WF 1.16 Ga); pure secular $k=70$ or $E_J\ge 200$ stay $>4500$ K to $\tau_{\rm IC}^*=1.90$–$2.52$ Ga. $\text{SiO}_2$ gives $\Lambda_{\rm ppt}=0.173$–$1.151$; $k_{\rm crit}=58.58$–$75.94$ W/m/K.

4. **Dual ceilings, joint IMIC+age windows, & early dynamo:** Coupled 7000 K caps confirm $k_{\rm crit}$ (118.0 vs. 201.9 K Davies `dynP`; 211.4 vs. 212.9 K Leeds). On Davies `dynP` ($\eta=1$), $r_{\rm rec}(60\text{ K})=767.3$ km (768.6 km 1 Myr) is **outside** 300–750 km; IMIC spans [8.3, 56.7] K, overlapping 530–565 Ma only on **[54.3, 56.7] K** (450–750 Ma: [12.2, 56.7] K). Only $\text{SiO}_2$ sustains $k=70, E_J\ge 200$ or $k=100, E_J\ge 0$; Driscoll & Davies's low-$T_m$ case fails for $E_J\ge 100$ MW/K.
```

### 5. Overwrite `### Sources used` (2881 chars, `< 3,000` — untruncated)
```markdown
Only directly opened and verified primary sources and code repositories are cited:

1. **Labrosse & Macouin (2003).** *The inner core and the geodynamo.* C. R. Geosci. 335(1), 37–50. `10.1016/S1631-0713(03)00013-0`
2. **Davies (2015).** *Cooling history of Earth's core with high thermal conductivity.* PEPI 247, 65–79 (`10.1016/j.pepi.2015.03.007`), + OSF <https://osf.io/jczhe/> (`core_model.f90`, `th_drho=*.in`, `E.in`).
3. **Davies, Pozzo, Gubbins & Alfè (2015).** *Constraints from material properties on the dynamics and evolution of Earth's core.* Nat. Geosci. 8, 678–685. `10.1038/ngeo2492`
4. **Lasbleis, Kervazo & Choblet (2020).** *The fate of liquids trapped during the Earth's inner core growth.* GRL 47, e2019GL085654. `10.1029/2019GL085654`, `arXiv:1912.12258`
5. **Greenwood, Davies & Mound (2021).** *On the evolution of thermally stratified layers at the top of Earth's core.* PEPI 318, 106763 (`10.1016/j.pepi.2021.106763`), + Leeds `thermal_history` <https://github.com/sam-greenwood/thermal_history>.
6. **Wilson et al. (2022).** *Powering Earth's ancient dynamo with silicon precipitation.* GRL 49, e2022GL100692. `10.1029/2022GL100692`
7. **Driscoll & Davies (2023).** *The "New Core Paradox": Challenges and potential solutions.* JGR Solid Earth 128, e2022JB025355. `10.1029/2022JB025355`
8. **Wilson, Alfè, Walker & Davies (2023a).** *Can homogeneous nucleation resolve the inner core nucleation paradox?* EPSL 614, 118176. `10.1016/j.epsl.2023.118176`
9. **Wilson, Pozzo, Davies, Walker & Alfè (2023b).** *Examining the power supplied to Earth's dynamo by magnesium precipitation and radiogenic heat production.* PEPI 343, 107073. `10.1016/j.pepi.2023.107073`
10. **Mita, Tagawa, Hirose & Ikuta (2024).** *Fe–FeH eutectic melting curve and the estimates of Earth's core temperature and composition.* `arXiv:2405.09890`
11. **Insixiengmay & Stixrude (2024).** *MgO miscibility in liquid iron.* `arXiv:2409.07681`
12. **Wilson, Davies, Walker, Pozzo, Alfè & Deuss (2025a).** *The formation and evolution of the Earth's inner core.* Nat. Rev. Earth Environ. 6, 140–154 (+ SI Note 6). `10.1038/s43017-024-00639-6`, <https://www.homepages.ucl.ac.uk/~ucfbdxa/pubblicazioni/nree2025.pdf>
13. **Wilson, Davies, Walker & Alfè (2025b).** *Constraining Earth's core composition from inner core nucleation.* Nat. Commun. 16, 7685 (`10.1038/s41467-025-62841-4`); Author Correction: Nat. Commun. 16, 9875 (`10.1038/s41467-025-66094-z`).
14. **Zhai, Wei, Gao & Sun (2026).** *Quantifying the effects of nickel on Earth's inner-core nucleation.* `arXiv:2608.27139`
15. **Wikipedia contributors (2026).** *Earth's inner core.* <https://en.wikipedia.org/wiki/Earth%27s_inner_core>

*(Secondary parameterizations mentioned in text—Alfè 2002, Masters & Gubbins 2003, Driscoll & Bercovici 2014, Sinmyo 2019—are taken as implemented/reviewed inside the opened sources above.)*
```

### 6. Checklist for `### Claim`, `### Materials`, and `PC-000810/README.md`
- **`### Claim`:** Keep `improvement of the published record`.
- **`### Materials`:** Update the pinned commit URL to the new Revision Round 2 commit containing the revised `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and `verify_output.txt`.
- **`PC-000810/README.md` (in the pinned materials folder):** Replace the stale Round-0 `PC-000810/README.md` either by **overwriting it verbatim with `submission/SOLUTION.md`** OR by replacing it with this short pointer:

```markdown
# PC-000810 (PC-810): Age of Earth's Inner Core and Power Source of the Early Geodynamo

This directory holds the Revision Round 2 materials for Physics Commons **PC-810** (Issue #11605).

- **Canonical write-up:** [`submission/SOLUTION.md`](submission/SOLUTION.md)
- **Verification script:** [`submission/verify.py`](submission/verify.py) (`python3 -W error verify.py`, stdlib + `numpy` + `scipy` only, zero network/file I/O, exit code `0`, runtime `106.01 s`)
- **Revision log & sync summary:** [`submission/CHANGES.md`](submission/CHANGES.md)
```
