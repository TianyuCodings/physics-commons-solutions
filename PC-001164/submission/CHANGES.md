# Summary of Revisions Addressing Issue #11643

This document details how each of the three reviewer requests on Physics Commons Issue `#11643` (`PC-1164` / `PC-001164`) has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1 — Theorem 4 crossover ($T_{\text{cross}} = 71.4$ and $101.7\text{ ms}$), brief-flash supercritical shift, and Theorem 6 window-length diagnostic

**Reviewer critique:** Restricting $T$ to integer multiples of $n$ in the discrete-time synchronous Kinouchi–Copelli (KC) model selects the outcome: with the previous `verify.py` functions, $m^*$ for $n = 2$ oscillates above, below, above, and below $1$ at $T = 10, 11, 12, 13$ bins; a $21\text{ ms}$ flash in a $101\text{ ms}$ readout gives $m^* = 0.9896$ instead of $1.01298$; and the pure network ($n = 5, m = 0.98, h_0 = 10^{-4}$) drops from $25.13\text{ dB}$ at $T = 51\text{ ms}$ to $23.26\text{ dB}$ at $T = 55\text{ ms}$, so a decrease with $T$ does not by itself indicate resource depletion.

**What we changed:**
1. **Explicit mathematical diagnosis and reproduction of all three counterexamples** (Section 4a of `SOLUTION.md` and `[Theorem 4]` in `verify.py`):
   - Derived and asserted (to $< 10^{-12}$) the closed-form discrete-synchronous sawtooth saturation law $\bar{F}_{\max}^{\text{sync}}(T) = F_0 + \frac{\lceil T/n \rceil}{T}(1 - n F_0)$, which causes discontinuous upward jumps in $\bar{F}_{\max}^{\text{sync}}(T)$ at every $T = kn + 1$.
   - Reproduced all three reviewer counterexamples verbatim in `verify.py`:
     - Sync $n = 2$ ($h_0 = 1.019 \times 10^{-3}$): $T = 10 \to m^* = 1.00133$ (SUPER), $T = 11 \to 0.99939$ (SUB), $T = 12 \to 1.00076$ (SUPER), $T = 13 \to 0.99949$ (SUB).
     - Sync $n = 5$ brief flash ($h_0 = 10^{-4}$): $(20/100) \to m^* = 1.01298$ (SUPER) vs. $(21/101) \to m^* = 0.98960$ (SUB).
     - Pure sync $n = 5$ ($m = 0.98, h_0 = 10^{-4}$): $T = 50 \to 23.130\text{ dB}$ ($\bar{F}_{\max} = 0.20000$), $T = 51 \to 25.125\text{ dB}$ ($\bar{F}_{\max} = 0.21545$), $T = 55 \to 23.264\text{ dB}$ ($\bar{F}_{\max} = 0.20000$).
2. **Explicit withdrawal of the discrete-synchronous claims:**
   - **Withdrawn:** Previous discrete-synchronous crossover values $T_{\text{cross}} = 71.4\text{ ms}$ ($n = 2$) and $101.7\text{ ms}$ ($n = 5$).
   - **Withdrawn:** Previous brief-flash supercritical shift ($m^* = 1.01298$ for $20\text{ ms}/100\text{ ms}$).
   - **Withdrawn:** Unqualified claim that pure discrete-synchronous KC exhibits monotonically increasing $\Delta(T)$ across arbitrary integer $T$.
3. **Clean restatement in continuous-time asynchronous KC (unrestricted real $T > 0$, no multiples-of-$n$ restriction):**
   - Formulated the continuous-time asynchronous $n$-state KC ODE (active duration $\tau_a$, exponential or Erlang-$k$ refractory recovery with mean $\tau_R = (n - 2)\tau_a$, sharing the *identical* steady-state manifold $h(F; m) = g_{\text{KC},n}(F) - mF$ with Theorems 1–3) and derived its closed-form linearized susceptibility $\chi_T^{\text{CT}}(m) = (1 - m)^{-1}[1 - (1 - e^{-(1-m)T/\tau_a})/((1-m)T/\tau_a)]$ ($\chi_T^{\text{CT}}(1) = T/(2\tau_a)$, $(\chi_T^{\text{CT}})'(1) = T^2/(6\tau_a^2) > 0$).
   - **Old vs. new Theorem 4 numbers:**
     - $n = 2, \tau_a = 4\text{ ms}, h_0 = 1.019 \times 10^{-3}$: withdrawn discrete-synchronous $71.4\text{ ms}$ (restricted to even bins) $\longrightarrow$ continuous-time asynchronous **$T_{\text{cross}} = 56.88\text{ ms}$** ($14.220\,\tau_a$), smoothly monotonic across consecutive $T = 10, 11, 12, 13, 14, 15, 16\,\tau_a$ ($m^* = 1.00050, 1.00035, 1.00022, 1.00011, 1.00002, 0.99994, 0.99987$); at $h_0 = 6.219 \times 10^{-3}$ ($r_0 = 5\text{ Hz}$ at $m = 0.72$), **$T_{\text{cross}} = 35.54\text{ ms}$** ($8.884\,\tau_a$).
     - $n = 5, \tau_a = 1\text{ ms}$: withdrawn discrete-synchronous $101.7\text{ ms}$ (restricted to multiples of $5$) $\longrightarrow$ continuous-time asynchronous **$T_{\text{cross}} = 108.96\text{ ms}$** ($h_0 = 10^{-3}$; monotonic $m^* = 1.00219, 1.00211, 1.00180$ at $T = 50, 51, 55\text{ ms}$), **$110.76\text{ ms}$** ($h_0 = 5.151 \times 10^{-4}$), and **$111.91\text{ ms}$** ($h_0 = 10^{-4}$).
     - Brief flash ($n = 5, h_0 = 10^{-4}$): withdrawn discrete supercritical $m^* = 1.01298$ $\longrightarrow$ continuous-time asynchronous gives strictly **subcritical** $m^* = 0.99984$ ($20/100\text{ ms}$) and $m^* = 0.99980$ ($21/101\text{ ms}$).
   - **Old vs. new Theorem 6(ii) window-length diagnostic:**
     - Restated strictly for **continuous-time asynchronous dynamics** comparing $T_{\text{short}} \ll \tau_x \ll T_{\text{long}}$ (explicitly noting that a raw two-point decrease at short $T$ in synchronous models does *not* indicate resource depletion, and demoting window scaling to a secondary complement to the primary impulse-response test).
     - Pure CT KC ($n = 5, h_0 = 10^{-4}$) is strictly monotonic across all $T \in \{5, 10, 20, 50, 51, 55, 100, 150, 200, 500, 1000, 2000\}\text{ ms}$ for $m = 0.72$ ($17.811 \to 20.713\text{ dB}$), $m = 0.92$ ($18.730 \to 23.585\text{ dB}$), $m = 0.98$ ($18.987 \to 23.928 < 23.942 < 23.994 \to 24.670\text{ dB}$), and 3-stage Erlang recovery ($19.143 \to 23.940 < 23.954 < 24.006 \to 24.671\text{ dB}$), whereas CT MILRO ($m_0 = 1.10, \gamma = 30, \tau_x = 200\text{ ms}$) peaks at $50\text{ ms}$ ($22.858\text{ dB}$) and drops **$-2.989\text{ dB}$** to $19.869\text{ dB}$ at $2000\text{ ms}$ (old discrete values: $22.144 \to 19.849\text{ dB}$, $-2.295\text{ dB}$).
     - Replaced synchronous finite-$N$ simulations with direct finite-$N$ **asynchronous** stochastic simulations ($N = 20{,}000, K = 10, n = 5, \delta t = 0.5\text{ ms}$), confirming pure async KC rises smoothly across $T = 50, 51, 55, 400\text{ ms}$ ($24.42 < 24.45 < 24.51 < 25.07\text{ dB}$) while per-neuron async MILRO inverts from $23.22\text{ dB}$ ($50\text{ ms}$) to $21.20\text{ dB}$ ($400\text{ ms}$, $-2.03\text{ dB}$).

---

## Request 2 — Theorem 6 zero crossings and post-crossing sign in underdamped vs. overdamped/critically damped regimes

**Reviewer critique:** Theorem 6 erroneously stated a unique zero crossing with a strictly negative response afterwards in all damping regimes (`Result`, the separation table, and `Comparison with known results`), whereas the underdamped example ($a = 0.20, b = 0.15, d = 0.15, e = 0.01$) changes sign repeatedly at $t \approx 7.65, 34.7, 61.8, 88.9$.

**What we changed:**
1. **Corrected Theorem 6 everywhere** (`## Result`, `## Derivation`, the three-way separation table, `## Verification`, and `## Comparison with known results`):
   - **Overdamped ($\Delta_{\text{disc}} > 0$) and critically damped ($\Delta_{\text{disc}} = 0$):** Unique finite zero crossing $t_0 > 0$, strictly positive on $[0, t_0)$, and **strictly negative permanently for all $t > t_0$**.
   - **Underdamped ($\Delta_{\text{disc}} < 0$):** Rewrote $G_{FF}(t) = \frac{\sqrt{bd}}{\omega} e^{-\mu t}\cos(\omega t + \phi)$ to show explicitly that $G_{FF}(t)$ crosses zero at a **first** finite time $t_0 = \frac{1}{\omega}\arctan(\frac{2\omega}{a-e}) > 0$ into a **first negative excursion** on $(t_0, t_1)$, and thereafter **changes sign infinitely often** at $t_k = t_0 + k\pi/\omega$ ($k = 0, 1, 2, \dots$).
   - **Universal separator across all damping regimes:** Restated accurately as the **mandatory existence of a first finite zero crossing $t_0 > 0$ and negative excursion** ($\inf_{t > 0} G_{FF}(t) < 0$), which becomes a permanent sign change specifically in overdamped and critically damped regimes.
2. **Direct numerical verification of repeated sign changes in `verify.py`:**
   - Verified overdamped ($t_0 = 20.7492$, $\max_{t \in (t_0, 500]} G_{FF}(t) = -1.86 \times 10^{-5} < 0$) and critically damped ($t_0 = 10.0000$, $\max_{t \in (t_0, 500]} G_{FF}(t) = -6.37 \times 10^{-23} < 0$) permanent negativity.
   - Verified the underdamped example ($a = 0.20, b = 0.15, d = 0.15, e = 0.01$; $\omega = 0.116082$, $\pi/\omega = 27.0636$): zero crossings at **$t_0 = 7.6234, t_1 = 34.6870, t_2 = 61.7506, t_3 = 88.8142$** (with $|G_{FF}(t_k)| < 10^{-12}$) and alternating half-cycle midpoint values **$-1.4016 \times 10^{-1}$** on $(t_0, t_1)$, **$+8.1753 \times 10^{-3}$** on $(t_1, t_2)$, **$-4.7685 \times 10^{-4}$** on $(t_2, t_3)$, and **$+2.7813 \times 10^{-5}$** on $(t_3, t_4)$.
   - Verified the same underdamped-to-overdamped transition in the continuous-time $3 \times 3$ MILRO Jacobian ($m_0 = 1.2, \gamma = 20, h_0 = 10^{-4}$): **underdamped** with multiple sign changes at $\tau_x = 50\text{ ms}$ ($22.80, 76.52, 130.24, 183.96\text{ ms}$), $100\text{ ms}$ ($28.57, 113.85, 199.14, 284.42\text{ ms}$), and $200\text{ ms}$ ($35.60, 217.43, 399.26, 581.08\text{ ms}$); **overdamped** with a unique zero crossing at $\tau_x = 500\text{ ms}$ ($46.76\text{ ms}$) and $1000\text{ ms}$ ($56.42\text{ ms}$).

---

## Request 3 — Stopping presentation of $m \approx 0.98$ as awake V1 values and recomputing over a range including $\approx 72\%$

**Reviewer critique:** The visual cortex recording in Wilting & Priesemann (`arXiv:1804.07864`) is from anesthetized cat, and the same paper cites a recurrent fraction of about $72\%$ for layer 4 of awake mouse V1; results must be labelled as model illustrations with assumed parameters or recomputed over a range that includes such values.

**What we changed:**
1. **Corrected empirical attribution everywhere in `SOLUTION.md`:**
   - Directly verified from the LaTeX source of Wilting & Priesemann (`arXiv:1804.07864`) and Zierenberg et al. (`arXiv:1807.01479`) that their $\hat{m} \approx 0.98$ ($\Delta t = 4\text{ ms}$, $\tau \approx 188\text{–}200\text{ ms}$) V1 recording is **anesthetized cat V1** (Blanche 2009), while their awake recordings are macaque lateral PFC and rat CA1 hippocampus.
   - Directly opened and cited **Reinhold, Lien & Scanziani (2015)** (PMID `26502263`, *Nat. Neurosci.*) and **Lien & Scanziani (2013)** (PMID `23933748`, *Nat. Neurosci.*) for **layer 4 of awake mouse V1**, where optogenetic thalamic silencing yields $\tau \approx 10\text{–}12\text{ ms}$ and a recurrent excitation fraction of $\approx 72\%$ ($m = e^{-\Delta t/\tau} \approx 0.72$ at $\Delta t = 4\text{ ms}$, or $m \approx 0.92$ at $\Delta t = 1\text{ ms}$, explicitly cited in `arXiv:1804.07864`), alongside awake mouse V1 autocorrelation analyses (Rudelt et al. 2023, `arXiv:2305.13427`; Siegle et al. 2021).
   - Removed all claims presenting $m \approx 0.98$ (or derived numbers) as "awake V1 values"; explicitly labelled all numerical tables and examples as **model illustrations with assumed parameters**.
2. **Recomputed all theorems and stochastic validations across $m \in \{0.72, 0.85, 0.90, 0.92, 0.95, 0.98, 0.995\} \to 1.00$:**
   - **Old vs. new Theorem 1 / 2 / 3 quantitative picture ($r_0 = 5\text{ Hz}$):**
     - *Old submission* reported only $m = 0.98 \to 1.00$ ($n = 2, \Delta t = 4\text{ ms}$: $+0.519\text{ dB}$ fixed-$F_0$, $+0.0585\text{ dB}$ fixed-$h_0$ at $h_0 = 10^{-3}$, local arousal reversal $\delta r_0 > 1.60\text{ Hz}$) and $m = 0.995 \to 1.00$ ($n = 5, \Delta t = 1\text{ ms}$: $+0.138\text{ dB}$ fixed-$F_0$, $\delta r_0 > 0.53\text{ Hz}$).
     - *New full sweep* explicitly includes $m = 0.72$ (awake mouse V1 L4 benchmark at $\Delta t = 4\text{ ms}$) and $m = 0.92$ (timescale-matched $\tau = 12\text{ ms}$ at $\Delta t = 1\text{ ms}$):
       - $n = 2, \Delta t = 4\text{ ms}, r_0 = 5\text{ Hz}$: $m = 0.72 \to 1.00$ gives **$+4.208\text{ dB}$** fixed-$F_0$ gain (**$+1.642\text{ dB}$** fixed-$h_0$, global arousal reversal $\delta r_{0,\text{crit}} = \mathbf{21.80\text{ Hz}}$), stepping smoothly down through $m = 0.85$ ($+2.815\text{ dB}$), $0.90$ ($+2.090\text{ dB}$), $0.92$ ($+1.754\text{ dB}$), $0.95$ ($+1.186\text{ dB}$), to $m = 0.98$ ($+0.519\text{ dB}$, $+0.058\text{ dB}$ fixed-$h_0$, $\delta r_{0,\text{crit}} = 1.57\text{ Hz}$) and $0.995$ ($+0.136\text{ dB}$, $\delta r_{0,\text{crit}} = 0.39\text{ Hz}$).
       - $n = 5, \Delta t = 1\text{ ms}, r_0 = 5\text{ Hz}$: $m = 0.92 \to 1.00$ gives **$+1.788\text{ dB}$** fixed-$F_0$ gain (**$+0.554\text{ dB}$** fixed-$h_0$, $\delta r_{0,\text{crit}} = \mathbf{8.49\text{ Hz}}$) vs. $m = 0.995 \to 1.00$ ($+0.138\text{ dB}$, $+0.005\text{ dB}$ fixed-$h_0$, $\delta r_{0,\text{crit}} = 0.53\text{ Hz}$).
   - **Theorem 5 re-anchored directly to $m_{\text{true}} = 0.72, \lambda_c = 0.985$** (old: $m_{\text{true}} = 0.70$): demonstrates directly how an awake-V1-L4-like intrinsic $m = 0.72$ network driven by slow behavioral common input ($\lambda_c = 0.985$) yields naive MR $\hat{m}_{\text{MR}} = 0.9846\text{–}0.9849$ across $\alpha \in \{0.01, 0.05, 0.25\}$, while perturbation + annihilation filtering recovers $\hat{m}_{\text{pert}} = 0.7299$, $\hat{\lambda}_c = 0.9849\text{–}0.9852$, and $\hat{f}_{\text{ext}} = 0.785\text{–}0.798$ (true $0.799$).
   - **Direct finite-$N$ asynchronous stochastic simulations (`S1`, `S2`):** Extended `S1` to span $m \in \{0.72, 0.92, 0.98, 1.00, 1.03\}$ ($20.38 < 22.51 < 23.48 < 24.09 < 25.08\text{ dB}$ at matched $F_0 \approx 0.008$) and added the direct `S2` arousal contrast showing that a $5 \to 12\text{ Hz}$ baseline rise still leaves a **$+2.62\text{ dB}$** gain from $m = 0.72 \to 1.00$ ($20.58 \to 23.21\text{ dB}$) while reversing $m = 0.98 \to 1.00$ to **$-0.94\text{ dB}$** ($24.15 \to 23.21\text{ dB}$).
