# Revision Log (`CHANGES.md`) for PC-006133 (Issue #14997)

This revision addresses every point raised by the reviewer on [Issue #14997](https://github.com/OpenRSI-Foundation/physics-commons/issues/14997), recomputes all affected sections in `verify.py` (stdlib + `numpy` + `scipy`, zero network calls, exit 0 in 27.0 s), and removes unsupported claims of "exact" physical approximations or overgeneralized bounds.

---

## Reviewer Request 1: Theorem 3 limits ($0.070\text{–}0.244$ nats/ev, $N_L \ge 34\text{–}128$) & catalog-vs-waveform scope

**Reviewer request:**
> 1. Please withdraw or restate the Theorem 3 limits of 0.070 to 0.244 nats/event and at least 34 to 128 large events, because they hold only for a binary alarm at your chosen alarm fractions (with 3/53 the same formula gives 0.178 at tau = 0.001 and 0.565 at tau = 0.000001, with a smaller required sample), and a fraction of catalog rate anomalies (Moutote et al.) does not limit what waveform features can detect; the area-skill inequality can stay under its stated mixture assumption.

**Changes made:**
- **Withdrawn as general bounds:** Removed all claims in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` that Theorem 3 imposes universal limits $\Delta\mathrm{IG} \le 0.070\text{–}0.244\text{ nats/event}$ or $N_L \ge 34.1\text{–}128.1$ large ruptures.
- **Retained cleanly under stated mixture assumption:** Kept the Molchan Area Skill ceiling $A_{\rm skill} \le (1 + \pi_{\rm pre})/2$ explicitly conditioned on $P_L(\cdot\mid\mathcal{H}_t) = (1 - \pi_{\rm pre}) P_0(\cdot\mid\mathcal{H}_t) + \pi_{\rm pre} P_{\rm anom}(\cdot\mid\mathcal{H}_t)$ where $\pi_{\rm pre}$ is the unknown precursor prevalence *in the evaluated feature space*.
- **Explicit $\tau$-sensitivity in Theorem 3 & `verify.py` Section 3:** Proved and verified that binary-alarm $\Delta\mathrm{IG}_{\rm bin}(\pi_{\rm pre}, \tau) \sim \pi_{\rm pre}\ln(\pi_{\rm pre}/\tau) \to +\infty$ as $\tau \to 0^+$, so $\pi_{\rm pre}$ alone gives no finite upper bound on $\Delta\mathrm{IG}$. Reproduced the reviewer's exact check and full sweep across $\tau \in \{10^{-1}, 0.032, 10^{-2}, 10^{-3}, 10^{-4}, 10^{-6}\}$:
  - **Before:** Presented single-point values at $\tau = 0.01$ ($\pi_{\rm pre} = 3/53$: $\Delta\mathrm{IG} = 0.070$, $N_{95} = 128.1$) and $\tau = 0.032$ ($\pi_{\rm pre} = 10/53$: $\Delta\mathrm{IG} = 0.244$, $N_{95} = 34.1$) as universal bounds.
  - **After (at $\pi_{\rm pre} = 3/53$):**
    - $\tau = 10^{-2}$: $\Delta\mathrm{IG}_{\rm bin} = 0.070\text{ nats/ev}$, $N_{\rm Wald}(95\%) = 128.1$
    - $\tau = 10^{-3}$: $\Delta\mathrm{IG}_{\rm bin} = 0.178\text{ nats/ev}$, $N_{\rm Wald}(95\%) = 78.0$
    - $\tau = 10^{-4}$: $\Delta\mathrm{IG}_{\rm bin} = 0.305\text{ nats/ev}$, $N_{\rm Wald}(95\%) = 63.9$
    - $\tau = 10^{-6}$: $\Delta\mathrm{IG}_{\rm bin} = 0.565\text{ nats/ev}$, $N_{\rm Wald}(95\%) = 54.9$
    - Asymptotic Wald floor ($\tau \to 0^+$): $N_{\rm Wald}(95\%) \to z_{0.95}^2(1-\pi_{\rm pre})/\pi_{\rm pre} = 45.1$; exact 1-hit detection requires $N_L \ge 27.6$ at 80% power ($51.4$ at 95% power).
  - **After (at $\pi_{\rm pre} = 10/53$):** $\Delta\mathrm{IG}_{\rm bin}$ rises from $0.244$ ($\tau=0.032$) to $0.824$ ($\tau=10^{-3}$) and $2.122\text{ nats/ev}$ ($\tau=10^{-6}$), while $N_{\rm Wald}(95\%)$ drops from $34.1 \to 18.2 \to 14.0$ (floor $11.6$; exact 1-hit 80% power at $7.7$).
- **Catalog vs. waveform distinction:** Explicitly stated in `## Result`, `## Derivation`, `## Verification`, and `## Comparison with known results` that Moutote et al. (2021)'s $3/53$–$10/53$ are 20-day **catalog rate anomaly** fractions ($M \ge M_c$) and do **not** bound what continuous waveform features can detect.

---

## Reviewer Request 2: `LB12-011` / `LB12-012` synthesized Brune proxies & matched-$M_c$ recomputation

**Reviewer request:**
> 2. Please state that the LB12-011 and LB12-012 'band power' is synthesized from the acoustic-emission catalog (times and magnitudes, Brune formula) rather than measured from waveforms, and stop presenting these runs as tests of continuous-signal transfer or as verification of a sub-catalog shadow transition (the features keep all events while ETAS is cut at Mc), or redo them with recorded waveforms or with the same catalog cut applied to both.

**Changes made:**
- **Explicit provenance & reframing:** Confirmed from Yamashita et al. (2021, p. 10 Data Availability) that the raw 10 MHz PZT waveforms total 4 TB and are not publicly hosted (Norisugi et al. 2025 likewise used only the published catalog). Explicitly stated across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py` Section 4 that the `LB12-011` and `LB12-012` band-power features are **synthesized from the published discrete AE catalogs (origin times and $M_w$, Brune $\omega^2$ formula)** rather than measured from recorded waveforms.
- **Withdrawn misleading claims:** Stopped presenting `LB12-011` and `LB12-012` as tests of recorded continuous-waveform transfer or as empirical verification of a sub-catalog shadow phase transition; clearly separated Section 4 (catalog-synthesized lab proxies) from Section 5 (actual measured continuous-waveform hourly PSDs from IRIS MUSTANG on California faults `PB.B087`, `PB.B921`, `BK.PKD`).
- **Redone with matched completeness cut $M_c$ applied identically to BOTH features and ETAS (and strictly causal training-set medians & rate normalization):**
  - **Before (asymmetric cut — features kept all $M_w \ge -6.88$ while ETAS was cut at $M_c$):**
    - $M_c = -6.8$: `ETAS+S->L` vs ETAS $= -0.176\text{ nats/ev}$
    - $M_c = -5.0$: `ETAS+S->L` vs ETAS $= -0.317\text{ nats/ev}$
    - $M_c = -4.5$: `ETAS+S->L` vs ETAS $= -0.122\text{ nats/ev}$
    - $M_c = -4.2$: `ETAS+S->L` vs ETAS $= +0.389\text{ nats/ev}$ (Case B train $\ge -4.2$: $+0.214$) — previously presented as verifying a "Sub-Catalog Shadow Phase Transition".
  - **After (matched cut $M_c$ applied identically to BOTH synthesized Brune features and ETAS):**
    - Foreshock-only catalog (`ETAS` and Brune features both use foreshocks $M_w \ge M_c$):
      - $M_c = -6.8$: `S->L` vs B0 $= +1.367$, vs B1 $= +0.566$ | `ETAS+S->L` vs ETAS $= -0.192$ | vs `Ren*ETAS` $= -0.272$
      - $M_c = -5.5$: `S->L` vs B0 $= +1.268$, vs B1 $= +0.482$ | `ETAS+S->L` vs ETAS $= -0.227$ | vs `Ren*ETAS` $= -0.246$
      - $M_c = -5.0$: `S->L` vs B0 $= +0.928$, vs B1 $= +0.214$ | `ETAS+S->L` vs ETAS $= -0.334$ | vs `Ren*ETAS` $= -0.318$
      - $M_c = -4.5$: `S->L` vs B0 $= +0.071$, vs B1 $= -0.588$ | `ETAS+S->L` vs ETAS $= -0.711$ | vs `Ren*ETAS` $= -0.531$
      - $M_c = -4.2$: `S->L` vs B0 $= -1.030$, vs B1 $= -1.334$ | `ETAS+S->L` vs ETAS $= -0.845$ | vs `Ren*ETAS` $= -0.460$
    - Full-catalog ETAS (incl. $M_w = -2.0$ mainshocks) vs matched-$M_c$ foreshock Brune features: `ETAS+S->L` vs ETAS $= -0.151$ ($-6.8$), $-0.198$ ($-5.5$), $-0.302$ ($-5.0$), $-0.676$ ($-4.5$), $-0.770$ ($-4.2$) nats/ev.
    - Also audited post-mainshock quiescence: including $M_w = -2.0$ mainshocks in ETAS forces $\alpha \to 0.050$, and a mainshock-only decay indicator (zero foreshocks) gains $+0.308$ over full-catalog ETAS by suppressing post-mainshock false alarms.
  - Relabeled the `LB12-011` noise sweep explicitly as a *synthetic Gamma noise-injection ablation on the catalog-synthesized Brune proxy* and the `LB12-011` vs `LB12-012` lead-time sweep as an *AE-catalog causal lead-time transition* (adding matched $M_c = -5.5$ results for `LB12-012`).

---

## Reviewer Request 3: "Complete shadowing" vs $P(0\text{ cat})$ and Theorem 4 "deterministic" TTF collapse vs `LB12-011` $\log R^2 = +0.18$

**Reviewer request:**
> 3. Please correct two conclusions that your own output does not support: 'complete shadowing' (any detectable burst already yields cataloged events) conflicts with P(0 cataloged events) = 0.40 for BK.PKD at Mc = 1.5 and 0.30 for PB.B087 at Mc = 1.0, and the 'deterministic' TTF collapse of Theorem 4 follows only from its assumed bias, while your LB12-011 small-trained regressor scores logR2 = +0.18 with a bias of -0.59 decades.

**Changes made:**
- **Part 3A — Withdrawn "complete shadowing" claim; replaced with probabilistic partial shadowing:**
  - **Before:** Claimed `PB.B087` ($M_c=1.0$) and `BK.PKD` ($M_c=1.5$) enter/lie in "complete shadowing: any GR microseismic burst energetic enough to rise above station noise already produces cataloged $M \ge M_c$ earthquakes visible to ETAS."
  - **After:** Withdrew "complete shadowing" and reported the full grid of $N_{\rm cat}$, $P(N_{\rm cat} = 0)$, and $P(N_{\rm cat} \ge 1)$ across $M_c \in \{1.0, 1.5, 2.0\}$ and $D_{\rm KL} \in \{1.0, 5.0\}\text{ nats}$:
    - At $D_{\rm KL} \ge 1.0\text{ nat}$: `PB.B087` ($M_c = 1.5$) has $P(0) = 0.959$ and `PB.B921` ($M_c = 1.5$) has $P(0) = 0.988$ (largely unshadowed despite $+2.89\text{ to }+3.24$ mag elevation above NLNM). `PB.B087` ($M_c = 1.0$) has $N_{\rm cat} = 1.19$, **$P(0) = 0.304$** ($P(\ge 1) = 0.696$), and `BK.PKD` ($M_c = 1.5$) has $N_{\rm cat} = 0.923$, **$P(0) = 0.397$** ($P(\ge 1) = 0.603$) — **partial shadowing**, NOT complete shadowing.
    - Near-complete shadowing ($P(0) < 0.01$, requiring $M_{w,\rm eq}^{\min} > M_c + 0.643$ for $b=1$) occurs at `BK.PKD` ($M_c = 1.0$: $N_{\rm cat} = 26.2$, $P(0) < 10^{-11}$), at higher single-hour separability ($D_{\rm KL} \ge 5.0\text{ nats}$: $P(0) = 0.025$ for `PB.B087` $M_c=1.0$, $0.038$ for `BK.PKD` $M_c=1.5$), or near Peterson NHNM ($P(0) < 10^{-300}$).
    - Also documented explicitly that the Gamma $D_{\rm KL}$ with $N_{{\rm eff},k}$ is a *variance-matched Gamma approximation* and noted the finite-$M_{\min}=-2.0$ truncation correction ($0.968\text{–}0.990$).
- **Part 3B — Withdrawn "deterministic" TTF collapse claim; restated Theorem 4 as an exact bias–variance identity reconciled with `LB12-011`:**
  - **Before:** Claimed raw TTF regression trained on small earthquakes "collapses deterministically under Gutenberg–Richter recurrence scaling (${}^{\log}R^2_{\rm TTF} \ll 0$ for $M_L - M_S \ge 1$)", conflicting with the script's own `LB12-011` small-trained score `${}^{\log}R^2 = +0.179$` (`bias = -0.592 dec`).
  - **After:** Restated Theorem 4 as the algebraic MSE bias–variance identity ${}^{\log}R^2(S \to L) = {}^{\log}R^2_{\rm centered}(S \to L) - \Delta^2 / V_L \le 1 - \Delta^2 / V_L$, showing negative ${}^{\log}R^2$ is forced unconditionally **only when** the assumed/observed bias satisfies $|\Delta| > \sqrt{V_L}$, and reconciled directly on `LB12-011` (strictly causal train-median features, identity verified to $< 10^{-12}$):
    - **Discrete foreshock instants (`LB12-011`):** Wide target variance $V_L = 0.989\text{ dec}^2$ ($\sigma_L = 0.995\text{ dec}$); small-trained regressor achieves centered skill $+0.399$ (matching mainshock-trained $+0.394$) with test prediction bias $\Delta = -0.464\text{ dec}$ (training-mean shift $-0.592\text{ dec}$), so $\Delta^2 / V_L = 0.218 < 0.399$ (ceiling $+0.782$), yielding **positive** ${}^{\log}R^2 = +0.181$ (vs mainshock-trained $+0.375$).
    - **Uniform continuous 50-ms grid (`LB12-011`):** Narrower target variance $V_L = 0.193\text{ dec}^2$ ($\sigma_L = 0.440\text{ dec}$); small-trained regressor retains centered skill $+0.428$ (vs mainshock-trained $+0.490$), but prediction bias $\Delta = -0.423\text{ dec}$ (training-mean shift $-0.396\text{ dec}$) produces $\Delta^2 / V_L = 0.925 > 0.428$ (ceiling $+0.075$), flipping actual ${}^{\log}R^2$ strictly negative to **$-0.497$** (vs mainshock-trained $+0.490$).

---

## Additional Rigor & Provenance Improvements

- **Removed unverified citations & "exact" overclaims:** Replaced "exact" with "closed-form", "algebraic identity", or "variance-matched approximation" wherever appropriate; restricted `## Sources` strictly to directly opened and verified sources (fixing author spelling `Alvez, Furtlehner & Landes (2026)` and removing unverified paywalled numbers).
- **Strictly causal normalization checks:** Updated `LB12-011` feature scaling to use training-period positive medians only, and added strictly causal training-set rate normalization (`tr-norm`) alongside test-mean-matched paired $t$-tests (`te-norm`) in Section 5 (`PB.B087` conclusions unchanged: $p = 0.148\text{–}0.548$).
