# Summary of Changes for PC-000052 (Revision of Issue #11464)

This revision directly addresses both numbered reviewer requests on [issue #11464](https://github.com/OpenRSI-Foundation/physics-commons/issues/11464) (`pc-intake:revision-1`) and fixes bibliographic errors uncovered during our primary-source audit.

---

## Response to Reviewer Request 1: Envelope-Dependence of $R_{\max}(\Lambda)$

> *1. Please withdraw or restate the "universal continuum upper bound" R_max(Lambda), or prove it independently of the hand-chosen shock envelope: in your open-domain solver, changing only the outer cutoff to 1/(1+(x/Lambda)^2) (S_m=1/sqrt(2), kappa=1) gives R = 0.185 at Lambda=1.5 and 0.100 at Lambda=10, above your stated 0.1656 and 0.0920.*

### Actions Taken
1. **Withdrawn the overstated claim:** Removed all claims of a "universal continuum upper bound" $R_{\max}(\Lambda)$ throughout `SOLUTION.md` (`## Result`, `## Verification`, `## Comparison with known results`) and `verify.py`. Replaced it with the precise distinction between:
   - **Envelope-independent (universal) results within the 2D steady potential-MHD + slow-shock framework:**
     - The strict microscale ceiling $R_{\text{global}} \le R_m(S_m) \le \frac{1}{2}\alpha_v$ (at $S_m^* = 1/\sqrt{2}$), which removes the $\Lambda \to 1$ divergence of Petschek's $\pi/(8\ln\Lambda)$;
     - The two-term asymptotic scaling coefficients $C_1 = \frac{4-p}{\pi\alpha_v}(1+1/\kappa)$ and $C_2 = \frac{2}{\pi\kappa\alpha_v}$, verified to agree with $8/\pi = 2.54648$ within $0.12\%\text{--}0.20\%$ across all five shock envelopes between $\Lambda = 10^4$ and $10^6$;
     - The **exact outer-cutoff rescaling law** (newly derived in `## Derivation`, Sec. 3, and verified in `verify.py` Check 5): changing only the outer cutoff $w_{\text{out}}(u)$ shifts $1/R_{\text{global}}$ asymptotically by
       $$\Delta\!\left(\frac{1}{R_{\text{global}}}\right) = C_1\,\Delta I_{\text{out}} + C_2\ln\!\left(\frac{R_{\text{ref}}}{R_{\text{global}}}\right) + O\!\left(\frac{1}{\ln\Lambda}\right), \qquad I_{\text{out}}[w_{\text{out}}] \equiv \int_1^\infty \frac{w_{\text{out}}(u)}{u}\,du - \int_0^1 \frac{1-w_{\text{out}}(u)}{u}\,du,$$
       equivalently rescaling the effective macroscopic length $\Lambda \mapsto \Lambda_{\text{eff}} = \Lambda\,e^{I_{\text{out}}}$. Verified at $\Lambda = 10^6$ for $\kappa = 1$ and $\kappa = 2$ to absolute errors of $3.3\times 10^{-4}\text{--}6.9\times 10^{-3}$.
   - **Envelope-dependent finite-$\Lambda$ ceilings $R_{\text{opt}}(\Lambda; w_{\text{env}})$:** Because the original quartic-root cutoff $(1+u^4)^{-1/2}$ has $I_{\text{out}} = +\frac{1}{2}\ln 2 = +0.34657$ ($\Lambda_{\text{eff}} = \sqrt{2}\,\Lambda$) whereas the Lorentzian cutoff $(1+u^2)^{-1}$ has $I_{\text{out}} = 0$ ($\Lambda_{\text{eff}} = \Lambda$)—and at $\Lambda = O(1)$ overlapping inner/outer cutoffs further attenuate $w_{\text{env}}$—finite-$\Lambda$ values of $R_{\text{opt}}(\Lambda; w_{\text{env}})$ depend directly on $w_{\text{env}}$.
2. **Explicit reproduction of the reviewer's counterexample & multi-envelope table in `verify.py` (Check 5) and `SOLUTION.md`:**

| $\Lambda$ | Previous (`quartic_root`, $I_{\text{out}}=+\frac{1}{2}\ln 2$) | **Lorentzian** (`1/(1+u^2)`, $I_{\text{out}}=0$) | Gaussian ($e^{-u^2}$, $-\frac{1}{2}\gamma_E$) | Exponential ($e^{-u}$, $-\gamma_E$) | Smooth Boxcar ($I_{\text{in}}=I_{\text{out}}=0$) |
|---|---|---|---|---|---|
| $1.5$ | $0.16563$ | **$0.18502$** | $0.21177$ | $0.21686$ | $0.31045$ |
| $10$ | $0.09200$ | **$0.10032$** | $0.10847$ | $0.11568$ | $0.12335$ |
| $10^2$ | $0.05903$ | $0.06242$ | $0.06547$ | $0.06888$ | $0.07036$ |
| $10^4$ | $0.03452$ | $0.03564$ | $0.03661$ | $0.03766$ | $0.03807$ |
| $10^6$ | $0.02445$ | $0.02500$ | $0.02547$ | $0.02597$ | $0.02617$ |

---

## Response to Reviewer Request 2: Unified Microscale Length, Honest Status of $\alpha_v$, and Wording Adjustments

> *2. Please redo the Huang et al. comparison with one justified microscale length for both codes, which share the same density setup: verify.py uses d_i/S_m for PIC but sqrt(5) d_i/S_m for Hall MHD, and swapping the conventions changes the mean errors from 16.0% to 38.9% (PIC) and from 7.3% to 12.1% (Hall MHD). Please also derive alpha_v=0.45 for Hall MHD or state clearly that it is a chosen or fitted parameter (alpha_v=1 gives errors of about 95% to 134%), and adjust the "zero free parameters" and "quantitative resolution" wording to match.*

### Actions Taken
1. **Verified Huang et al. (2026) directly from `GEM_scaling.tex` and `reconnection_rate_scaling.pdf`:** Confirmed that both WarpX PIC and HMHD Hall MHD share the exact same Harris-sheet setup $n(z) = n_0\operatorname{sech}^2(z/\delta) + n_\infty$ with $n_\infty/n_0 = 0.2$, $T_e/T_i = 0.2$, $\beta_\infty = 0.2$, $L_x = 25.6\,\ell$, and measurement window $0.5 \le \psi_{\text{rec}}/(B_0\ell) \le 3.0$.
2. **Adopted ONE unified, physically justified microscale length for BOTH codes:** The upstream lobe ion inertial length $d_{i,\infty} = \sqrt{n_0/n_\infty}\,d_i = \sqrt{5}\,d_i$ (matching the lobe normalization $V_{A,\infty} = \sqrt{5}\,V_A$ and $\beta_\infty = 0.2$ of the plasma entering the IDR during the measurement window), giving $L_m = \sqrt{5}\,d_i/S_m$ and $\Lambda_{\text{lobe}} = 12.8\,S_m(\ell/d_i)/\sqrt{5}$ consistently for both PIC and Hall MHD. We also report the complete side-by-side sensitivity table for the alternative unified peak-density scale $L_m = d_i/S_m$ ($\Lambda_0 = 12.8\,S_m\ell/d_i$) for both codes in `SOLUTION.md` and `verify.py` (Check 6).
3. **Separated $\alpha_v$-independent scaling predictions from $\alpha_v$-dependent absolute rates:** Proved and verified to $< 10^{-9}$ that $R_{\text{global}}(\Lambda; p=0, \alpha_v) \equiv \alpha_v R_{\text{global}}(\Lambda; p=0, 1)$, so relative drop factors, apparent log-log slopes, and opening angles are strictly $\alpha_v$-independent. Under the unified lobe scale, the $\alpha_v$-independent drop factor is $2.37\times$ vs. $2.56\times$ simulated (PIC, $7.3\%$ diff) and $3.09\times$ vs. $3.45\times$ simulated (Hall MHD, $10.4\%$ diff)—both more accurate than under the peak-density scale ($2.17\times$ and $2.64\times$).
4. **Honest status of $\alpha_v$ (no fake derivation for Hall MHD):** Stated explicitly that $\alpha_v$ for Hall MHD is **not derived from first principles** (Li & Liu 2021's kinetic ion Fermi-reflection $\sqrt{2/11}$ applies only to PIC, not isotropic fluid Hall MHD with viscosity, dispersive whistler wave trains, and finite-island backpressure) and is treated as a **single empirically fitted effective outflow-efficiency parameter**. Explicitly reported uncalibrated $\alpha_v = 1$, literature PIC $\alpha_v$ from Li & Liu (2021) (both low-$\beta$ Eq. (13) $0.4264$ and finite-$\beta_{i0} = 1/6$ Eq. (12) $0.3948$), the previously chosen $\alpha_v = 0.45$, and the 1-parameter MRE/RMS-optimal fitted $\alpha_v$ for both codes:

| Dataset & $\alpha_v$ Choice | Previous Mixed Convention (in `#11464`) | **Unified Lobe Scale** ($L_m = \sqrt{5}\,d_i/S_m$, Primary) | Unified Peak Scale ($L_m = d_i/S_m$, Sensitivity) |
|---|---|---|---|
| **PIC** ($\alpha_v = 1.0$, uncalibrated) | *(not reported)* | MRE $= 225.6\%$, slope $1.962$ | MRE $= 169.1\%$, slope $2.020$ |
| **PIC** ($\alpha_v = \sqrt{2/11} = 0.4264$, Li & Liu 2021 Eq. (13)) | MRE $= 16.0\%$ (used $d_i/S_m$) | **MRE $= 38.9\%$**, slope $4.602$ vs sim $4.614$ | MRE $= 16.0\%$, slope $4.738$ |
| **PIC** ($\alpha_v = 0.3948$, Li & Liu 2021 Eq. (12) at $\beta_{i0}=1/6$) | *(not reported)* | **MRE $= 28.6\%$**, slope $4.970$ | MRE $= 11.1\%$, slope $5.117$ |
| **PIC** (1-param fitted $\alpha_v$) | *(not reported)* | **$\alpha_v = 0.2972 \to$ MRE $= 7.7\%$** (RMS-opt $0.3047 \to 7.9\%$) | $\alpha_v = 0.3536 \to$ MRE $= 7.0\%$ |
| **Hall MHD** ($\alpha_v = 1.0$, uncalibrated) | *(not reported)* | **MRE $= 134.3\%$**, slope $2.031$ vs sim $5.035$ | **MRE $= 95.3\%$**, slope $2.055$ |
| **Hall MHD** ($\alpha_v = 0.45$, previous chosen value) | MRE $= 7.3\%$ (used $\sqrt{5}\,d_i/S_m$) | MRE $= 7.3\%$, slope $4.514$ | MRE $= 12.1\%$, slope $4.566$ |
| **Hall MHD** (1-param fitted $\alpha_v$) | *(not reported)* | **$\alpha_v = 0.4225 \to$ MRE $= 5.3\%$** (RMS-opt $0.4251 \to 5.5\%$) | $\alpha_v = 0.4868 \to$ MRE $= 8.9\%$ |

5. **Wording adjustments:** Removed all occurrences of `"zero free parameters"`, `"zero fitted parameters"`, `"0 free params"`, `"quantitative resolution"`, and `"universal continuum upper bound"` across `SOLUTION.md` and `verify.py`. Updated `## Which open part` to list first-principles derivation of fluid Hall-MHD $\alpha_v$ and the $O(1)$ geometry/envelope constant $C_0$ among explicitly remaining open problems. Updated astrophysical extrapolations at $\Lambda = 10^3$ and $10^8$ to show both envelope range and $\alpha_v \in [0.30, 1.0]$ range.

---

## Additional Verification & Source Audit Fixes

1. **Bibliographic corrections verified via CrossRef and arXiv APIs:**
   - **Li & Liu (2021):** Corrected title to *The Effect of Thermal Pressure on Collisionless Magnetic Reconnection Rate* (ApJ 912, 152, `10.3847/1538-4357/abf48c`).
   - **Lin, Liu & Li (2021):** Corrected journal from erroneous *ApJL 913, L28* to *Phys. Plasmas* 28, 072109 (`10.1063/5.0052317`).
   - **Goodbred & Liu (2022):** Corrected publication year from `2023` to `2022` (*Phys. Rev. Lett.* 129, 265101, `10.1103/PhysRevLett.129.265101`).
   - **Soward & Priest (1977):** Corrected erroneous DOI `10.1098/rsta.1977.0017` (which pointed to an unrelated laser paper) to `10.1098/rsta.1977.0013`.
   - **`## Sources` hygiene:** Restricted `## Sources` strictly to the 12 primary arXiv packages whose full LaTeX/PDF text was downloaded and read directly, each with verified DOI and arXiv URL.
2. **Earlier submissions check:** Updated `## Comparison with known results` to record issue `#11464` accurately as the sole PC-52 issue on `OpenRSI-Foundation/physics-commons`.
3. **Strict verification check:** Confirmed `cd /tmp && python3 -W error /workspace/submission/PC-000052/verify.py` exits with code `0` and zero warnings in `74.67 s`.
