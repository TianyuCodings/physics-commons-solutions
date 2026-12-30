# PC-000815 (PC-815): Shortwave Optical-Depth Feedback of Low Clouds in a Warming Climate

**Claim:** `partial result` (inter-model regression and leave-one-out cross-validation diagnostic; does **not** establish a new observational constraint or claim to settle the true low-cloud SW optical-depth feedback).

**Full write-up:** [`SOLUTION.md`](SOLUTION.md)  
**Revision log & GitHub issue update blocks:** [`CHANGES.md`](CHANGES.md)  
**Verification script:** [`verify.py`](verify.py)

---

## Summary of Revised Result

This submission audits Zhou et al. (2026, *Science Advances*, 12, eaea0731) on Zelinka et al. (2022)'s official CMIP5/CMIP6 ISCCP radiative-kernel archive (`amip4K` / `amip-p4K`, $N = 17$ models including all 8 CMIP6 models in Zhou et al., 2026 Table S3), supported by three verification checks of established radiative-kernel and two-stream theory (Zelinka et al., 2016, 2025; standard two-stream layer adding) and a separate common-basis side-by-side comparison of published low-cloud ($\text{CTP} > 680\text{ hPa}$, `LO680`) SW optical-depth ($\tau$) feedback estimates.

1. **Quantification of Zhou et al. (2026)'s vertical attribution (not claiming high-cloud dominance as novel):** Zhou et al. (2026) explicitly define their emergent constraint ($-0.43 \pm 0.12\text{ W m}^{-2}\text{ K}^{-1}$) for **clouds at all levels globally** (Introduction) and **already report that the global SW $\tau$ feedback is driven primarily by mid- to high-level clouds** (Results, citing fig. S5). Quantifying that statement on Zelinka et al. (2022)'s archive using Zhou et al.'s Table S3 global-mean $R_{\text{CI2W}}$ ($N = 8$) shows that global all-surface `HI680` ($\text{CTP} \le 680\text{ hPa}$) SW $\tau$ tracks global $R_{\text{CI2W}}$ tightly ($r = -0.9595$, $R^2 = 0.921$, $p = 1.61\times 10^{-4}$, slope $-1.864 \pm 0.223$, LOOCV $r = +0.939$; 68.1% tropical $0^\circ\text{--}30^\circ$, 31.9% extratropical $30^\circ\text{--}90^\circ$), whereas unobscured `LO680` SW $\tau$ has **no negative correlation and zero out-of-sample LOOCV skill** globally ($r = +0.306$, $p = 0.461$, LOOCV $r = -0.099$) or in extratropical bands ($40^\circ\text{--}70^\circ$: $r = +0.198$, LOOCV $-0.360$; $30^\circ\text{--}90^\circ$: $r = +0.232$, LOOCV $-0.253$; $50^\circ\text{--}90^\circ$: $r = +0.044$, LOOCV $-0.742$). **Domain caveat:** Zhou et al. (2026, Results, citing fig. S5)'s $r = -0.96$ ($P < 0.001$) is computed over **mid- to low-latitude oceans** and is therefore **not a like-for-like match** with our global all-surface correlation ($r = -0.9595$).
2. **Distinct added point — omitted free-tropospheric (`HI680`) longwave (LW) emissivity compensation:** Zhou et al. (2026) propagate their $-0.25\text{ W m}^{-2}\text{ K}^{-1}$ all-level SW $\tau$ shift directly into total net cloud feedback ($+0.54 \to +0.30\text{ W m}^{-2}\text{ K}^{-1}$) without accounting for LW optical-depth feedback. Across the same 8 CMIP6 models, `ALL` LW $\tau$ correlates strongly and positively with $R_{\text{CI2W}}$ ($r = +0.8288$, $p = 0.011$, slope $+0.910 \pm 0.251$, LOOCV $r = +0.715$), driven by `HI680` LW $\tau$ ($r = +0.8539$, slope $+1.162 \pm 0.289$, LOOCV $r = +0.783$). Positive LW emissivity thickening cancels **58.8%** of the `ALL` SW $\tau$ vs. $R_{\text{CI2W}}$ slope (and **50.3–56.5%** via direct `ALL` LW $\tau$ on `ALL` SW $\tau$ regression across Zhou-8 and CMIP6-10). Consequently, `ALL` Net (`SW + LW`) $\tau$ vs. $R_{\text{CI2W}}$ loses statistical significance ($r = -0.6967$, $p = 0.0548$), loses LOOCV skill ($r = +0.333$, $p = 0.420$), and collapses to $r = -0.295$ ($p = 0.521$) upon excluding the single leverage model `GFDL-CM4`. Propagating the SW $\tau$ shift with this 50.3–58.8% model-diagnosed LW compensation shifts Zhou et al.'s total net cloud feedback from $+0.30$ back to **$+0.417\text{--}+0.440\text{ W m}^{-2}\text{ K}^{-1}$** (consistent with IPCC AR6 $+0.42\text{ W m}^{-2}\text{ K}^{-1}$), presented strictly as a diagnostic sensitivity on $N = 8\text{--}10$ models.
3. **Supporting checks of established theory (Checks A–C) & separate common-basis comparison:**
   - **Check A (Zelinka et al., 2025; Scott et al., 2020):** Machine-precision ($\le 4.4\times 10^{-15}$) confirmation that dynamic obscuration is purely an amount component and alters global `LO680` SW $\tau$ by $\le 0.0118\text{ W m}^{-2}\text{ K}^{-1}$ across all 17 models.
   - **Check B (Zelinka et al., 2016):** Unsplit cross-layer aliasing adds a positive offset ($+0.0656 \pm 0.0896$ All-17; $+0.0772 \pm 0.0725$ Zhou-8) uncorrelated with $R_{\text{CI2W}}$ ($r = +0.128$, $p = 0.762$).
   - **Check C (standard two-stream layer adding):** Across 162 conservative extratropical overlap configurations, $\eta_{\text{ov}}$ has median $0.366$ ($\times 1.37$), 10th–90th percentile $[0.262, 0.501]$ ($\times 1.26\text{--}1.50$), full min–max $[0.204, 0.632]$ ($\times 1.20\text{--}1.63$), and strict $S=1, \bar{U}=0.45$ ceiling $0.818$ ($\times 1.82$); Delta-Eddington absorption lowers $\eta_{\text{ov}}$ at fixed parameters without turning the conservative median into an upper bound.
   - **Separate side-by-side comparison:** Published assessments (IPCC AR6 $40^\circ\text{--}70^\circ$ SW-converted $-0.034 \pm 0.056$; Sherwood et al., 2020 $0.000 \pm 0.112$) and unscreened CMIP5/CMIP6 ensembles (CMIP6-10 $40^\circ\text{--}70^\circ$ $-0.061 \pm 0.048$, global $-0.061 \pm 0.071$; not phase-screened, noting Tan et al., 2025's finding that CMIP6 mean $T_{50} = -21^\circ\text{C}$ averages 18 too-liquid and 17 too-icy GCMs against GOCCP $-19.7^\circ\text{C}$) are kept strictly separate, alongside Chao et al. (2024)'s positive short-term $30^\circ\text{--}40^\circ/70^\circ\text{--}90^\circ$ observation ($+0.06 \pm 0.02$), a Myers et al. (2021) parametric sensitivity test (explicitly not a bound), and Mülmenstädt et al. (2021)'s single-GCM warm-rain sensitivity.

---

## Reproduce

```bash
python3 -I -W error verify.py
```

Requires only Python 3 standard library, `numpy`, and `scipy` (zero network or external file I/O; completes in ~0.5 s with exit code `0` and `ALL CHECKS PASSED`).
