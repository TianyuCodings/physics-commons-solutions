# Changes Addressing Reviewers' Requests on Issue #11734 (PC-003186)

All three reviewer requests from Issue `#11734` were addressed with new offline analyses added to `verify.py` (Section 2, Subsections 2A–2F) and corresponding revisions throughout `SOLUTION.md`. Every number below is reproduced directly by `cd /tmp && python3 /workspace/submission/PC-003186/verify.py` (exit code `0`, runtime `~144 s`, zero network calls).

---

## Request 1: Coevality across redshift, SFH/DTD-independence claim, and quiescent acceleration (`q0 = -0.329`)

**Reviewer request:** *"Please either show that your young-host subsamples really are coeval across redshift (for example by estimating host or progenitor ages in redshift bins and matching them) or withdraw the statement that this test refutes deceleration independently of the delay-time distribution and star-formation history, since a single sSFR cut at all redshifts does not fix progenitor age and your quiescent sample also gives acceleration (q0 = -0.329)."*

**What changed:**
1. **Withdrew the DTD/SFH-independence overclaim:** Removed all claims that fixed-sSFR subsamples refute deceleration "independently of DTD and CSFH/SFH." Explicitly acknowledged that mapping broadband host observables (`sSFR`, `u-r`, `M_*`) to host or progenitor ages requires explicit SFH and DTD models.
2. **Quantified actual age drift under fixed sSFR cuts (new `verify.py` Section 2A):** Inverted delayed-$\tau$ SFH (and exponential-$\tau$ SFH sensitivity check) from $(z, \log\mathrm{sSFR})$ for all $N=1{,}619$ DES-Dovekie $P_{\rm Ia}>0.99$ hosts (validated against independent rest-frame $u-r$ color: $r = +0.827$, vs $-0.653$ for raw $\log\mathrm{sSFR}$) and convolved with both Childress+14/Son+25 (`C14`) and Wiseman+26 (`W26`) DTDs across 6 redshift bins (`[0.02,0.15)` to `[0.80,1.15)`):
   - *Previous framing:* Treated fixed $\log\mathrm{sSFR} > -10.5$, $> -10.0$, and $> -9.5$ as strictly coeval without checking redshift-binned age drift.
   - *Revised quantification:* Confirmed the reviewer's critique—fixed SF ($\log\mathrm{sSFR}>-10.5, N=1{,}227$) still drifts from low-$z$ to high-$z$ by $\Delta t_{\rm host} = -2.66\text{ Gyr}$ ($4.97 \to 2.31\text{ Gyr}$, slope $-2.74\text{ Gyr}/z$) and $\Delta t_{\rm prog, C14} = -1.21\text{ Gyr}$ ($2.97 \to 1.76\text{ Gyr}$); fixed starbursts ($>-9.5, N=514$) still drift by $\Delta t_{\rm host} = -1.29\text{ Gyr}$ ($2.03 \to 0.73\text{ Gyr}$).
3. **Added five explicit redshift-binned age-matched DES-Dovekie subsamples (new `verify.py` Sections 2A–2B, 2E):** Matched estimated host or progenitor age across all 6 redshift bins (blind to `MU`/`mB`/`HR`):
   - `Matched t_host ~ 2.9 Gyr` ($N=459$, 6-bin mean $t_{\rm host} = 2.91, 2.93, 2.94, 2.95, 2.95, 2.95\text{ Gyr}$, slope $+0.08\text{ Gyr}/z$; note progenitor age actually *increases* slightly with $z$ from $1.69 \to 2.18\text{ Gyr}$ C14 and $0.81 \to 1.44\text{ Gyr}$ W26): BBC $\Omega_m^{\rm SN}=0.3094\pm 0.0253$, Joint SN+BAO+CMB $w_0w_a$CDM $q_0=-0.400\pm 0.106$ ($\Delta\chi^2(q_0=0)=13.96$ [$3.7\sigma$], $\Delta\chi^2(q_0=+0.178)=28.50$ [$5.3\sigma$], IS $q_0=-0.396\pm 0.100, P(q_0>0)=0.0001$), NoMassBBC $\Omega_m=0.3002, q_0=-0.427\pm 0.106$, RAW SALT3 $\Omega_m=0.3698\pm 0.0280, q_0=-0.235$.
   - `Matched C14 t_prog ~ 1.8 Gyr` ($N=970$, slope $+0.03\text{ Gyr}/z$): $\Omega_m^{\rm SN}=0.3327\pm 0.0202$, Joint $q_0=-0.290\pm 0.084$ ($\Delta\chi^2(q_0=0)=11.45$ [$3.4\sigma$], $\Delta\chi^2(+0.178)=28.96$ [$5.4\sigma$], IS $P(q_0>0)=0.0003$).
   - `Matched W26 t_prog ~ 1.0 Gyr` ($N=997$): $\Omega_m^{\rm SN}=0.3259\pm 0.0187$, Joint $q_0=-0.331\pm 0.076$ ($\Delta\chi^2(q_0=0)=18.06$ [$4.2\sigma$], $\Delta\chi^2(+0.178)=41.28$ [$6.4\sigma$], IS $P(q_0>0)=0.0000$).
   - `Matched young t_host ~ 1.5 Gyr` ($N=322$, all three age slopes within $\pm 0.10\text{ Gyr}/z$): $\Omega_m^{\rm SN}=0.3113\pm 0.0321$, Joint $q_0=-0.255\pm 0.127$ ($\Delta\chi^2(q_0=0)=4.05$ [$2.0\sigma$], $\Delta\chi^2(+0.178)=11.48$ [$3.4\sigma$], IS $P(q_0>0)=0.0140$).
   - `Matched Exp-tau t_host ~ 2.5 Gyr` ($N=304$, SFH sensitivity check): $\Omega_m^{\rm SN}=0.3054\pm 0.0277$, Joint $q_0=-0.322\pm 0.104$ ($\Delta\chi^2(q_0=0)=9.46$ [$3.1\sigma$], $\Delta\chi^2(+0.178)=22.35$ [$4.7\sigma$], IS $P(q_0>0)=0.0018$).
4. **Explained the quiescent sample (`q0 = -0.329` in $w$CDM / `-0.223` in joint $w_0w_a$CDM) via a new cosmology-free differential GLS test (new `verify.py` Section 2C):** Quiescent hosts ($N=392$) experience the largest age drop with redshift ($\Delta t_{\rm host} = -5.16\text{ Gyr}$, slope $-6.17\text{ Gyr}/z$; $\Delta t_{\rm prog, C14} = -4.63\text{ Gyr}$, slope $-5.37\text{ Gyr}/z$). Under Son+25's $-0.030\text{ mag/Gyr}$, quiescent hosts must dim rapidly with $z$ relative to age-matched hosts ($b_1 \equiv d(\mathrm{HR}_Q - \mathrm{HR}_{\rm coeval})/dz = +0.1869\text{ mag}/z$ vs `t_host`-matched, $+0.1602\text{ mag}/z$ vs `C14`-matched). Using the full `DES_STAT+SYS` cross-covariance (canceling both cosmology and shared calibration systematics), we observe the opposite sign: BBC $b_1 = -0.0599\pm 0.0412\text{ mag}/z$ ($-6.0\sigma$ vs host-age prediction, $-5.8\sigma$ vs C14 prediction; implied $s = +0.0096\pm 0.0066\text{ mag/Gyr}$) and free-$(\alpha,\beta)$ raw SALT3 $b_1 = -0.0733\pm 0.0413\text{ mag}/z$ ($-6.3\sigma$) vs `t_host`-matched (and BBC $-0.0142\pm 0.0359\text{ mag}/z$ [$-4.8\sigma/-4.9\sigma$] / raw $-0.0514\pm 0.0360\text{ mag}/z$ [$-5.8\sigma$] vs `C14`-matched).

---

## Request 2: Correct framing regarding Son et al. (2025, `arXiv:2510.13121`, Section 5 & Figure 10)

**Reviewer request:** *"Please correct the framing of this test as proposed but not previously run: Son et al. (2025, arXiv:2510.13121, Section 5 and Figure 10) already report a first age-matched young-host test at 0.05 < z < 0.4 that they read as supporting their conclusion, so your write-up should cite that result and explain how your selection and outcome differ from it (even if your new element is the use of the full samples and covariances)."*

**What changed:**
1. **Corrected framing across `SOLUTION.md`:** Removed "had never been executed" in `## Which open part` and explicitly cited **Son et al. (2025, `arXiv:2510.13121`, §5 and Fig. 10)** as the first published age-matched young-host Hubble-diagram test (pairing young $<4.5\text{ Gyr}$, mean $3.1\text{ Gyr}$ R19+G11 hosts at $0.05 < z < 0.4$ with unmatched all-host Kim et al. 2019 SNe at $z = 0.7 \pm 0.1$ using a fixed $-0.146\text{ mag}$ vertical offset, no mass step, and no covariance matrix).
2. **Direct apples-to-apples reproduction & explanation of why selection and outcome differ (new `verify.py` Section 2D):** Tested Son et al.'s exact redshift window (`0.05 < z < 0.40` young + `0.60 <= z <= 0.80` all) on both `Pantheon+ × (G11+R19)` ($N=87$ with Age $<4.5\text{ Gyr}$, mean $3.12\text{ Gyr}$, + $N=99$ at $0.60 \le z \le 0.80$, total $N=186$) and `DES-Dovekie` ($N=265$ matched to $3.180\text{ Gyr}$ + $N=369$ all hosts with mean $3.197\text{ Gyr}$, total $N=634$):
   - **Dominant cause of difference — fixed $-0.146\text{ mag}$ zero-point shift vs $M_0$ marginalization:** Because SN absolute magnitude $M_0$ is uncalibrated, comparing $\Lambda$CDM vs DESI+CMB $w_0w_a$CDM requires marginalizing $M_0$ within the coeval sample. Son et al. instead subtracted a fixed $0.146\text{ mag}$ derived from their own $-0.030\text{ mag/Gyr}$ model relative to $z\sim 0$ all-host mean age, whereas the actual low-$z$ young-host offset vs full-sample $\Lambda$CDM is only $+0.0097\text{ mag}$ (Pantheon+ raw SALT2), $+0.0165\text{ mag}$ (Pantheon+ BBC), $+0.0093\text{ mag}$ (DES BBC), or $+0.0341\text{ mag}$ (DES raw SALT3).
   - **Old vs new numbers in the exact Son+25 window:**
     - `Pantheon+ × (G11+R19)` ($N=186$): $M_0$-marginalized $\Delta\chi^2[\text{DESI+CMB } w_0w_a - \Lambda\text{CDM}] = +1.89$ (raw SALT2, slightly favoring $\Lambda$CDM; joint $q_0=-0.150\pm 0.157$) and $-2.41$ (BBC, statistically indecisive with $\Omega_m^{\rm SN}=0.3805\pm 0.0449$, joint $q_0=-0.069\pm 0.158$); imposing Son+25's fixed $-0.146\text{ mag}$ shift flips $\Delta\chi^2$ artificially to $-72.25$ (raw) and $-92.16$ (BBC).
     - `DES-Dovekie` exact window ($N=634$): $M_0$-marginalized $\Delta\chi^2[w_0w_a - \Lambda\text{CDM}] = +24.23$ ($4.9\sigma$ favoring $\Lambda$CDM; $\Omega_m^{\rm SN}=0.3028\pm 0.0231$, joint $q_0=-0.350\pm 0.103$) on BBC and $+0.72$ on raw SALT3; imposing the fixed $-0.146\text{ mag}$ shift flips $\Delta\chi^2$ artificially to $-421.20$ (BBC) and $-438.83$ (raw).
   - **Additional selection/method differences:** Our full test spans $0.025 < z < 1.14$ (DES) and $0.01 < z < 2.26$ (Pantheon+) without the $z<0.05$, $0.4<z<0.6$, and $z>0.8$ gaps, matches ages uniformly across all 6 bins (instead of unmatched $z=0.7$ hosts), propagates full `STAT+SYS` sub-covariances, and runs likelihood fits under BBC, mass-step-removed BBC, and raw SALT3/SALT2.

---

## Request 3: Withdraw/restrict `5.6` to `10.3 sigma` SN-only acceleration claims to constant $w$, and report evolving-$w$ (`w0waCDM`) results

**Reviewer request:** *"Please withdraw or clearly restrict the 5.6 to 10.3 sigma SN-only acceleration claims, which depend on assuming a constant w: in our check of your star-forming DES subsample (SNe only), the chi-square penalty for q0 = 0 is about 106 at constant w but only about 2.8 when w0 and wa vary with wa restricted to -3 or above (and below 0.1 with wa left free), and evolving w is the model family in which the deceleration claim is made."*

**What changed:**
1. **Withdrew the unqualified `5.6–10.3 sigma` SN-only acceleration headline claim** from `SOLUTION.md` and explicitly restricted those significances to **constant-$w$ flat $w$CDM ($w_a = 0$)** (and flat $\Lambda$CDM).
2. **Reproduced the reviewer's exact check and extended it across all 12 DES-Dovekie and 5 Pantheon+ subsamples (new `verify.py` Sections 2B & 2F):**

| Subsample | $N$ | SN-only $\Lambda$CDM $\Delta\chi^2(q_0=0)$ | SN-only $w$CDM ($w_a=0$) $\Delta\chi^2(q_0=0)$ | SN-only $w_0w_a$ ($w_a\ge -3$) $\Delta\chi^2(q_0=0)$ [1-sided] | SN-only $w_0w_a$ (free $w_a$) $\Delta\chi^2(q_0=0)$ [1-sided] | Joint SN+BAO $w_0w_a$ $q_0$ [$\Delta\chi^2(0)$] | Joint SN+BAO+CMB $w_0w_a$ $q_0$ [$\Delta\chi^2(0)$ / $\Delta\chi^2(+0.178)$] |
|---|---:|---:|---:|---:|---:|---:|---:|
| DES Full | 1820 | 318.8 | 134.8 ($11.6\sigma$) | 6.94 [6.94] | 0.07 [0.00] | $-0.367$ [18.64] | $-0.347\pm 0.064$ [27.50 / 60.34] |
| **DES SF ($\log\mathrm{sSFR}>-10.5$)** | **1227** | **251.3** | **106.5 ($10.3\sigma$)** | **2.79 [2.79]** | **0.06 [0.00]** | **$-0.344$ [13.74]** | **$-0.331\pm 0.070$ [20.82 / 47.43]** |
| DES Strong SF ($>-10.0$) | 992 | 196.8 | 83.5 ($9.1\sigma$) | 0.21 [0.21] | 0.00 [0.00] | $-0.307$ [8.75] | $-0.305\pm 0.079$ [14.06 / 34.20] |
| DES Starburst ($>-9.5$) | 514 | 79.4 | 31.2 ($5.6\sigma$) | 0.46 [0.46] | 0.11 [0.11] | $-0.300$ [4.03] | $-0.268\pm 0.115$ [5.42 / 14.72] |
| DES Blue ($u-r<1.0$) | 813 | 135.0 | 51.0 ($7.1\sigma$) | 1.14 [1.14] | 0.60 [0.60] | $-0.270$ [6.33] | $-0.250\pm 0.084$ [8.76 / 24.97] |
| DES Dust-free blue SF | 522 | 90.8 | 35.3 ($5.9\sigma$) | 0.00 [0.00] | 0.17 [0.00] | $-0.202$ [2.77] | $-0.209\pm 0.098$ [4.57 / 15.38] |
| **DES Matched $t_{\rm host}\approx 2.9\text{ Gyr}$** | **459** | **120.5** | **54.0 ($7.3\sigma$)** | **7.72 [7.72]** | **1.22 [0.00]** | **$-0.497$ [12.20]** | **$-0.400\pm 0.106$ [13.96 / 28.50]** |
| DES Matched young $t_{\rm host}\approx 1.5$ | 322 | 75.0 | 30.4 ($5.5\sigma$) | 0.02 [0.02] | 0.02 [0.02] | $-0.268$ [2.63] | $-0.255\pm 0.127$ [4.05 / 11.48] |
| **DES Matched C14 $t_{\rm prog}\approx 1.8$** | **970** | **176.3** | **68.1 ($8.3\sigma$)** | **1.35 [1.35]** | **1.77 [0.00]** | **$-0.299$ [7.38]** | **$-0.290\pm 0.084$ [11.45 / 28.96]** |
| DES Matched W26 $t_{\rm prog}\approx 1.0$ | 997 | 216.9 | 91.9 ($9.6\sigma$) | 1.75 [1.75] | 0.02 [0.00] | $-0.348$ [12.13] | $-0.331\pm 0.076$ [18.06 / 41.28] |
| DES Matched Exp-$\tau$ $t_{\rm host}\approx 2.5$ | 304 | 108.2 | 50.3 ($7.1\sigma$) | 0.03 [0.03] | 0.03 [0.03] | $-0.341$ [6.52] | $-0.322\pm 0.104$ [9.46 / 22.35] |
| DES Quiescent ($\le -10.5$) | 392 | 76.2 | 29.3 ($5.4\sigma$) | 0.71 [0.71] | 0.16 [0.00] | $-0.237$ [3.82] | $-0.223\pm 0.098$ [5.19 / 16.52] |
| Pantheon+ Full ($z_{\rm HD}>0.01$) | 1590 | 232.2 | 109.4 ($10.5\sigma$) | 15.44 [15.44] | 5.88 [5.88] | $-0.427$ [29.48] | $-0.383\pm 0.063$ [35.66] |
| Pantheon+ Low-mass + high-$x_1$ | 415 | 77.9 | 33.3 ($5.8\sigma$) | 2.89 [2.89] | 2.67 [2.67] | $-0.311$ [6.59] | $-0.276\pm 0.098$ [7.88] |
| Pantheon+ Dust-free blue + low-mass | 407 | 82.8 | 36.0 ($6.0\sigma$) | 1.73 [1.73] | 1.73 [1.73] | $-0.262$ [5.10] | $-0.249\pm 0.096$ [6.81] |

- *Old headline claim:* Unqualified "$+5.6\sigma$ to $+10.3\sigma$ acceleration from SNe Ia alone."
- *New headline claim:* Explicitly distinguishes constant-$w$ ($w$CDM: $5.5\sigma\text{--}10.3\sigma$ SN-only) from evolving-$w$ ($w_0w_a$CDM: SNe Ia alone do **not** significantly exclude $q_0 \ge 0$, with $\Delta\chi^2=2.79$ [$w_a \ge -3$] and $0.06$ [free $w_a$] on DES SF), and anchors the evolving-$w$ acceleration comparison in the exact probe+model combination where Son et al. (2025) claim deceleration (Joint SN + DESI DR2 BAO + Planck 2018 CMB flat $w_0w_a$CDM: $2.0\sigma\text{--}4.2\sigma$ against $q_0=0$ and $3.4\sigma\text{--}6.4\sigma$ against Son et al.'s $q_0=+0.178$ across the five age-matched DES subsamples, corroborated by Joint SN+BAO without CMB).
