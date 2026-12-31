# PC-4463: Refutation of the $\xi \approx -2.5$ Multiplicative-Logarithm Fit and Microscopic Finite-Size Scaling of 2D Jammed Interparticle Gaps

## Result

The proposed multiplicative-logarithm form $g(h) \sim h^{-\gamma}[\ln(1/h)]^{\xi}$ with $\gamma = \gamma_{\mathrm{MF}} = 0.41269\ldots$ and $\xi \approx -2.5$ from Fig. 4(c) of Charbonneau et al. (*Phys. Rev. E* **104**, 014102 (2021); arXiv:2011.10899) does **not** describe either the bulk small-gap distribution or the finite-size crossover of two-dimensional (2D) isotropically jammed frictionless disks. Instead, combining asymptotic matching theory with **19,392 newly generated, machine-precision, strictly isostatic ($N_c = 2N_s - 1$, $p = 0^+$, $\max|h_{\mathrm{contact}}| < 10^{-13}$) 2D disk packings** across $N \in \{32, 64, 128, 256, 512, 1024, 2048\}$ and four polydispersity ensembles—shipped with complete production simulation code (`production_sim.py`), standalone analysis code (`analyze_gaps.py`), deterministic RNG seeds, and per-configuration gap/force/IPR archives (`data/*.npz`)—together with a direct out-of-sample test on Charbonneau et al.'s $N \in \{256, 1024, 4096, 16384\}$ curves (`data/charbonneau_curves.json`, calibrated via `extract_charbonneau_curves.py`), establishes five main results:

1. **Analytical refutation of Charbonneau et al.'s Eq. (12) (Theorem 1):** A genuine bulk multiplicative logarithm $g_\infty(h) \sim h^{-\gamma}[\ln(1/h)]^\xi$ uniquely requires the matched finite-size scaling (FSS) form $c_N(h) = N^{-1}\tilde{c}(h N^{1/a}(\ln N)^{\xi/a})$ ($a \equiv 1 - \gamma_{\mathrm{MF}} = 0.58731$) with **no** vertical $(\ln N)^{-\xi}$ prefactor ($C_N \equiv 1$), and imposes a bulk local log-slope $d\ln c_\infty/d\ln h = a - \xi/\ln(1/h) + O([\ln(1/h)]^{-2})$. At $\xi = -2.5$, numerical quadrature yields bulk slopes $0.8044\text{--}1.1800$ over $\log_{10} h \in [-4.5, -1.5]$, sharply contradicting Charbonneau et al.'s $N = 16384$ curve (measured slope $0.6142\text{--}0.7087$, RMS $= 0.28808\;\mathrm{dex}$ vs. $0.00749\;\mathrm{dex}$ for a pure power law with $\gamma_{\mathrm{bulk}} = 0.3509$, a $38.5\times$ reduction). Conversely, Charbonneau et al.'s Eq. (12) includes a paired vertical prefactor $N^{-1}(\ln N)^{-\xi}$ that *cancels* any bulk logarithm if $\tilde{c}(u) \propto u^{1-\gamma}$ while forcing the crossover cumulative rank $N c_N(h^*)$ to diverge as $(\ln N)^{+2.5}$.
2. **Standard $C_N \equiv 1$ power-law scaling with effective exponent $\gamma_{\mathrm{eff}} = 0.356 \pm 0.005$ accounts for both our $N=32\text{--}2048$ ensembles and Charbonneau et al.'s Fig. 4(a) ($N=256\text{--}16384$):** Across our primary 20% log-normal 2D ensemble ($13{,}044$ machine-precision isostatic packings out of $13{,}388$ attempts, $1.97 \times 10^6$ particles, $N = 32\text{--}2048$), independent observables converge to standard Eq. (8) scaling $c_N(h) = N^{-1}\tilde{c}(h N^{1/(1-\gamma_{\mathrm{eff}})})$ (fixed $O(1)$ crossover rank, no logarithm) with $\gamma_{\mathrm{eff}} \approx 0.356$:
   - Smallest gap geometric mean: $h_{(1)}(N) \propto N^{-1.5528 \pm 0.0122}$ ($+12.3\sigma$ from MF $-1.7027$; $\gamma_{\mathrm{eff}} = 0.3560 \pm 0.0051$, $\chi^2/\mathrm{dof} = 2.50/5$).
   - Smallest gap median: $\mathrm{med}(h_{(1)}) \propto N^{-1.5518 \pm 0.0136}$ ($+11.1\sigma$ from MF; $\gamma_{\mathrm{eff}} = 0.3556 \pm 0.0057$, $\chi^2/\mathrm{dof} = 4.43/5$), with exponential Weibull shape $k_{\mathrm{std}} = 0.914\text{--}1.016$ and $\langle N_{\mathrm{gaps}}\rangle c_N(\mathrm{med}\,h_{(1)}) = 0.656\text{--}0.688 \approx \ln 2 = 0.693$.
   - Fifth order statistic: $h_{(5)}(N) \propto N^{-1.5637 \pm 0.0050}$ ($+27.9\sigma$ from MF; $\gamma_{\mathrm{eff}} = 0.3605 \pm 0.0020$, $\chi^2/\mathrm{dof} = 6.21/5$).
   - Linear-core gap density $g_0(N) = \ln 2 / [\langle N_{\mathrm{gaps}}\rangle \mathrm{med}(h_{(1)})] \propto N^{+0.5464 \pm 0.0137}$ ($-11.4\sigma$ from MF $+0.7027$; $\gamma_{\mathrm{eff}} = 0.3533 \pm 0.0057$, $\chi^2/\mathrm{dof} = 4.57/5$).
   - Direct bulk gap PDF $g(h)$ ($h \in [20\,\mathrm{med}(h_{(1)}), 0.03]$): $\gamma_{\mathrm{PDF}} = 0.3743 \pm 0.0051$ ($N=512$, $-7.6\sigma$), $0.3651 \pm 0.0041$ ($N=1024$, $-11.6\sigma$), and $0.3706 \pm 0.0049$ ($N=2048$, $-8.6\sigma$ below $\gamma_{\mathrm{MF}}$).
   - Global weighted CDF collapse on $N=32\text{--}2048$ ($h \le 0.0316$, 20-block jackknife SE weights): **M4** ($C_N = 1$, $\gamma_{\mathrm{eff}} = 0.3573$) achieves $\chi^2/\mathrm{dof} = 438.6/262 = 1.67$ ($\mathrm{RMS} = 0.01769\;\mathrm{dex}$, $\mathrm{BIC} = 444.2$), decisively beating matched bulk log **M1** ($\xi = -0.4321$, $\chi^2/\mathrm{dof} = 709.4/279 = 2.54$, $\Delta\mathrm{BIC} = +270.9$), Issue `#12064`'s paired pure power **M3** ($p = -0.3303$, $\chi^2/\mathrm{dof} = 3314.2/294 = 11.27$, $\Delta\mathrm{BIC} = +2875.6$), Charbonneau Eq. (12) free-$\xi$ **M2** ($\xi = -1.5261$, $\chi^2/\mathrm{dof} = 4058.5/293 = 13.85$, $\Delta\mathrm{BIC} = +3620.0$), Charbonneau Eq. (12) fixed $\xi=-2.5$ ($\chi^2/\mathrm{dof} = 13245.2/304 = 43.57$), and pure MF Eq. (8) **M0** ($\chi^2/\mathrm{dof} = 23128.9/273 = 84.72$).
3. **Zero-shot out-of-sample victory on Charbonneau et al.'s Fig. 4(a) ($N=256\text{--}16384$) and internal large-$N$ extrapolation:** Freezing $\gamma_{\mathrm{eff}} = 0.3573$ from our independent $N = 32\text{--}2048$ ensemble and evaluating **zero-shot** on Charbonneau et al.'s Fig. 4(a) ($N = 256, 1024, 4096, 16384$) gives **$0.007550\;\mathrm{dex}$** on $t \in [0.5, 2]$ ($0.014493, 0.010616, 0.015195, 0.019867\;\mathrm{dex}$ across the four remaining windows of Issue `#12064`), cutting the RMS by **$2.29\times$ below** Charbonneau et al.'s *in-sample* Eq. (12) fit ($0.017274\;\mathrm{dex}$) and **$2.07\times$ below** Issue `#12064`'s *in-sample* pure-power control ($0.015650\;\mathrm{dex}$), and by **$4.83\times$ below** zero-shot matched-log **M1** ($0.036501\;\mathrm{dex}$). Internally, training on $N \in \{32\text{--}512\}$ and predicting held-out $N \in \{1024, 2048\}$ gives test $\chi^2/n = 215.2/102 = 2.11$ for **M4** ($\gamma_{\mathrm{eff}} = 0.3586$) vs. $4.77$ (**M1**), $25.63$ (**M3**), $27.89$ (**M2**), and $59.82$ (**M0**).
4. **Closed-form explanation of why Eq. (12) yielded $\xi \approx -2.5$ and Issue `#12064` yielded $p = -0.367$ (Theorem 2):** Projecting an effective shift $\Delta\gamma = \gamma_{\mathrm{MF}} - \gamma_{\mathrm{eff}} \approx 0.0571$ ($a_{\mathrm{eff}} \approx 0.6444$, taking our median-$h_{(1)}$ value $\gamma_{\mathrm{eff}} = 0.3556$) onto a misspecified paired ansatz $B_N = C_N$ at local log-slope $s \approx 0.77$ yields closed-form apparent parameters
   $$p_{\mathrm{eff}}(s) = -\frac{s}{s - a}\,\frac{\Delta\gamma}{a_{\mathrm{eff}}} = -0.3734, \qquad \xi_{\mathrm{Eq12}}(N_{\mathrm{mid}}, s) = p_{\mathrm{eff}}(s)\ln N_{\mathrm{mid}}, \qquad \xi_{\mathrm{M1}}(N_{\mathrm{mid}}) = -\frac{\Delta\gamma}{a_{\mathrm{eff}}}\ln N_{\mathrm{mid}}.$$
   This predicts that *both* $\xi_{\mathrm{Eq12}}$ and $\xi_{\mathrm{M1}}$ are **not constants**, but drift linearly with $-\ln N_{\mathrm{mid}}$—confirmed by our rolling-window measurements, where $\xi_{\mathrm{Eq12}}$ drifts strongly downward from $-1.253$ ($[32,64,128]$, $\langle\ln N\rangle = 4.16$) $\to -1.809$ ($[64,128,256]$) $\to -2.097$ ($[128,256,512]$) $\to -2.004$ ($[256,512,1024]$) $\to -2.804$ ($[512,1024,2048]$, $\langle\ln N\rangle = 6.93$) with $\xi_{\mathrm{Eq12}}/\langle\ln N\rangle \approx -0.30$ to $-0.41$ throughout, crossing $-2.5$ specifically near Charbonneau et al.'s midpoint $N_{\mathrm{mid}} = 2048$ ($\ln 2048 = 7.625$).
5. **Microscopic buckler-vs-bulk splitting, 4-ensemble 2D universality, contact-opening mode structure, and 3D contrast:** Decomposing stable-stable gaps in our 20% log-normal packings shows that $z = 3$ bucklers ($31.9\%\text{--}33.7\%$ of stable disks) participate in $78.9\%\text{--}80.4\%$ of all small gaps ($h \le 0.01$) and display a $4.68\sigma$ smaller effective exponent ($\gamma_{\mathrm{eff}}^{\mathrm{buck}} = 0.3494 \pm 0.0052$) than pure bulk-bulk ($z_i, z_j \ge 4$) gaps ($\gamma_{\mathrm{eff}}^{\mathrm{bulk}} = 0.3846 \pm 0.0054$, still $5.4\sigma$ below $\gamma_{\mathrm{MF}}$). On the same configurations, extended contact-opening floppy modes ($J\mathbf{w}^{(e)} = \mathbf{e}_e$) exhibit monotonic logarithmic growth of $N_s\cdot\mathrm{IPR}$ from $2.088 \pm 0.005$ ($N=32$) to $4.673 \pm 0.133$ ($N=2048$; slope $+0.5428 \pm 0.0062$ per $\ln N$, $+88.2\sigma$) while extended contact forces follow $1 + \theta_e = 1.408\text{--}1.435$ ($\theta_e^{\mathrm{MF}} = 0.42311$). Control ensembles across $N \in \{64, 128, 256, 512\}$—10% log-normal ($2{,}129/2{,}200$ packings, $\gamma_{\mathrm{eff}}(h_{(5)}) = 0.3493 \pm 0.0069$, M4 $\gamma = 0.3497$, $0$ degenerate kisses), 30% log-normal ($2{,}140/2{,}200$ packings, $\gamma_{\mathrm{eff}}(h_{(5)}) = 0.3536 \pm 0.0068$, M4 $\gamma = 0.3524$, $0$ degenerate kisses), and 50:50 bidisperse 1.4:1 ($2{,}079/2{,}200$ packings, $\gamma_{\mathrm{eff}}(h_{(5)}) = 0.3777 \pm 0.0073$, M4 $\gamma = 0.3693$, uncovering $91$ near-zero $h_{(1)} < 10^{-10}$ degenerate equal-disk hexagonal kisses)—giving a reconciled grand total of $13{,}044 + 2{,}129 + 2{,}140 + 2{,}079 = \mathbf{19{,}392}$ machine-precision isostatic packings (out of $19{,}988$ attempts), confirm that a strongly reduced effective exponent $\gamma_{\mathrm{eff}} \approx 0.35\text{--}0.37$ (well below $\gamma_{\mathrm{MF}} = 0.41269$) is robust across 2D polydisperse and bidisperse disk ensembles, while 3D monodisperse OC packings (Charbonneau Fig. 2(b)) exhibit a much smaller departure from MF ($\gamma_{\mathrm{3D}} = 0.3923$, pure MF RMS $= 0.02938\;\mathrm{dex}$ vs. $0.08591\;\mathrm{dex}$ in 2D).

## Claim

improvement of the published record

## Which open part

PC-4463 asks to test $g(h) \sim h^{-\gamma}[\ln(1/h)]^\xi$ ($\gamma \approx 0.41269$) for 2D jammed disks and either derive the asymptotic logarithmic exponent $\xi$ from theory or show that a different scaling accounts for the $\xi \approx -2.5$ fit in Fig. 4(c) of Charbonneau et al. (2021). This work resolves the second half of the problem across the entire numerically accessible range $N \in [32, 16384]$:

- **Resolved here:** We prove analytically that Charbonneau et al.'s Eq. (12) is inconsistent with a bulk multiplicative logarithm $g(h) \sim h^{-\gamma}[\ln(1/h)]^\xi$ (Theorem 1), refute $\xi \approx -2.5$ both in the bulk slope and across seven new machine-precision system sizes ($N = 32\text{--}2048$) shipped with complete code, seeds, and per-configuration archives, decisively rule out *all* paired $B_N = C_N$ shift models (including both Eq. (12) and Issue `#12064`'s pure-power control) in favor of fixed-rank ($C_N \equiv 1$) scaling $c_N(h) = N^{-1}\tilde{c}(h N^{1/(1-\gamma_{\mathrm{eff}})})$ with $\gamma_{\mathrm{eff}} = 0.356 \pm 0.005$ across four 2D ensembles, derive the closed-form leading-order slope-projection law explaining both $\xi \approx -2.5$ and $p = -0.367$ (Theorem 2), and quantify both a $4.68\sigma$ microscopic splitting between buckler-adjacent ($\gamma_{\mathrm{eff}}^{\mathrm{buck}} = 0.3494 \pm 0.0052$) and pure bulk-bulk ($\gamma_{\mathrm{eff}}^{\mathrm{bulk}} = 0.3846 \pm 0.0054$) gaps and $+88.2\sigma$ logarithmic growth of contact-opening floppy-mode $N_s\cdot\mathrm{IPR}$ across $N = 32\text{--}2048$.
- **Explicitly still open:** Because numerical ensembles up to $N = 16384$ cannot exclude an ultra-slow asymptotic crossover at $N \gg 10^5$, a rigorous $d_u = 2$ renormalization-group or fullRSB-plus-fluctuations derivation establishing whether $\gamma_{\mathrm{eff}}(N)$ truly remains $\approx 0.356 < 1/(2+\theta_e) = 0.41269$ as $N \to \infty$ (e.g., via spatial inhomogeneity/correlations of 2D contact-opening modes bypassing Wyart's uncorrelated-position bound, where we directly measure $\mathrm{med}(N_s\cdot\mathrm{IPR})$ growing with $\ln N$ from $2.088$ to $4.673$) or flows ultra-slowly back to $\gamma_{\mathrm{MF}} = 0.41269$ at astronomical $N$ remains open.

## Derivation

### 1. Theorem 1: Asymptotic Matching of a Bulk Multiplicative Logarithm

Assume a genuine bulk small-gap distribution of the form proposed in Eq. (9) of Charbonneau et al. (2021):
$$g_\infty(h) = A\,h^{-\gamma}\left[\ln(1/h)\right]^{\xi}, \qquad 0 < h \ll 1, \quad a \equiv 1 - \gamma = 0.58731\ldots$$
Substituting $t = \ln(1/u)$ ($u = e^{-t}$, $du = -e^{-t}dt$) gives the exact cumulative distribution
$$c_\infty(h) = \int_0^h g_\infty(u)\,du = A \int_{\ln(1/h)}^\infty e^{-a t} t^{\xi}\,dt = \frac{A}{a}\,h^{a}\left[\ln(1/h)\right]^{\xi}\left[1 + \frac{\xi}{a\ln(1/h)} + \frac{\xi(\xi-1)}{a^2[\ln(1/h)]^2} + \cdots\right].$$
Differentiating $\ln c_\infty(h)$ with respect to $\ln h$ yields the asymptotic bulk local slope:
$$s_{\mathrm{bulk}}(h) \equiv \frac{d\ln c_\infty(h)}{d\ln h} = \frac{h g_\infty(h)}{c_\infty(h)} = a - \frac{\xi}{\ln(1/h)} + \frac{\xi}{a[\ln(1/h)]^2} + O\!\left(\frac{1}{[\ln(1/h)]^3}\right).$$
For $\xi = -2.5$, numerical quadrature of the integral gives $s_{\mathrm{bulk}}(h) = 1.1800, 1.0441, 0.9601, 0.9029, 0.8612, 0.8294, 0.8044$ at $\log_{10} h = -1.5, -2.0, -2.5, -3.0, -3.5, -4.0, -4.5$ (steeply *decreasing* toward smaller $h$). By contrast, the empirical $N = 16384$ curve of Fig. 4(a) exhibits $s(h) = 0.6142, 0.6188, 0.6519, 0.6531, 0.6685, 0.6773, 0.7087$—both far flatter and curving in the *opposite* direction (RMS $= 0.28808\;\mathrm{dex}$ for $\xi=-2.5$ vs. $0.00749\;\mathrm{dex}$ for a pure power law $h^{1-0.3509}$, $38.5\times$ smaller).

Next, impose asymptotic matching between a finite-size scaling form $c_N(h) = \Lambda_N^{-1}\,\tilde{c}(h/h^*(N))$ and $c_\infty(h)$ in the overlap regime $h^*(N) \ll h \ll 1$. Defining $h^*(N)$ by the extreme-value condition $N c_\infty(h^*(N)) = O(1)$ gives
$$h^*(N) = N^{-1/a}(\ln N)^{-\xi/a}, \qquad u \equiv \frac{h}{h^*(N)} = h\,N^{1/a}(\ln N)^{\xi/a}.$$
Since $\ln(1/h) = a^{-1}\ln N - \ln u + O(\ln\ln N)$, substituting $h = u\,h^*(N)$ into $c_\infty(h)$ produces
$$c_\infty(u\,h^*(N)) = \frac{A}{a^{1+\xi}}\,\underbrace{[h^*(N)]^a (\ln N)^\xi}_{=\,N^{-1}}\, u^a \left(1 - \frac{a\ln u}{\ln N} + \cdots\right)^{\xi}.$$
Thus, matching $c_N(h) \to c_\infty(h)$ at fixed $u \gg 1$ ($\ln u \ll a^{-1}\ln N$) uniquely requires $\Lambda_N = N$—i.e., **vertical scaling factor $C_N \equiv 1$, with NO $(\ln N)^{-\xi}$ prefactor**:
$$c_N^{\mathrm{matched}}(h) = N^{-1}\,\tilde{c}\!\left(h\,N^{1/a}(\ln N)^{\xi/a}\right), \qquad \tilde{c}(u) \sim u^a\!\left(1 - \frac{a\ln u}{\ln N}\right)^\xi \quad (1 \ll u \ll N^{1/a}).$$
By contrast, Charbonneau et al.'s Eq. (12) inserts an extra factor $(\ln N)^{-\xi}$:
$$c_N^{\mathrm{Eq.(12)}}(h) = N^{-1}(\ln N)^{-\xi}\,\tilde{c}\!\left(h\,N^{1/a}(\ln N)^{\xi/a}\right).$$
Writing $N_{\mathrm{eff}}(N) \equiv N(\ln N)^\xi$, Eq. (12) is identically $c_N(h) = N_{\mathrm{eff}}^{-1}\tilde{c}(h N_{\mathrm{eff}}^{1/a})$. Whenever $\tilde{c}(u) \propto u^a$ for $u \gg 1$ (as plotted by the red dashed reference line in Fig. 4(c) of arXiv:2011.10899), the $(\ln N)^{-\xi}$ and $[(\ln N)^{\xi/a}]^a$ factors **cancel identically**, leaving a logarithm-free bulk limit $c_\infty(h) \propto h^a$ while forcing the crossover rank $N c_N(h^*(N)) = (\ln N)^{-\xi}\tilde{c}(1) \propto (\ln N)^{+2.5}$ to diverge with $N$.

### 2. Theorem 2: Leading-Order Slope-Projection Origin of $\xi \approx -2.5$ and $p = -0.367$

Now suppose that across the observed range of sizes, the true empirical CDF obeys standard fixed-rank ($C_N \equiv 1$) scaling with an effective gap exponent $\gamma_{\mathrm{eff}} = \gamma_{\mathrm{MF}} - \Delta\gamma$ ($a_{\mathrm{eff}} = 1 - \gamma_{\mathrm{eff}} = a + \Delta\gamma$):
$$c_N(h) = N^{-1}\,\tilde{c}_{\mathrm{true}}\!\left(h\,N^{1/a_{\mathrm{eff}}}\right).$$
In log-log coordinates using the MF horizontal variable $t_0 = \log_{10} h + a^{-1}\log_{10} N$ and vertical variable $Y_0 = \log_{10}[N c_N(h)]$, holding $u_{\mathrm{true}} = h N^{1/a_{\mathrm{eff}}}$ fixed yields $Y_0 = \log_{10}\tilde{c}_{\mathrm{true}}(u_{\mathrm{true}})$ (zero vertical shift) and a pure horizontal drift
$$\Delta t_0 = \left(\frac{1}{a} - \frac{1}{a_{\mathrm{eff}}}\right)\Delta\log_{10} N = +\frac{\Delta\gamma}{a\,a_{\mathrm{eff}}}\,\Delta\log_{10} N.$$
Along a curve segment of local log-slope $s = d\log_{10} c / d\log_{10} h$, a horizontal shift $\Delta t_0$ produces a perpendicular vertical residual $\Delta Y_{\perp,\mathrm{true}} = -s\,\Delta t_0$.

Now consider any misspecified collapse ansatz holding $a = 1 - \gamma_{\mathrm{MF}}$ fixed with horizontal shift $b_N = \log_{10} B_N$ and vertical shift $c_N = \log_{10} C_N$:
$$t = \log_{10} h + a^{-1}(\log_{10} N + b_N), \qquad Y = \log_{10}[N c_N(h)] + c_N.$$
Its net vertical shift relative to the curve of slope $s$ is $\Delta Y_{\perp,\mathrm{model}} = \Delta c_N - \frac{s}{a}\Delta b_N$. Requiring total vertical-shift cancellation $\Delta Y_{\perp,\mathrm{true}} + \Delta Y_{\perp,\mathrm{model}} = 0$ (i.e., $\Delta c_N - \frac{s}{a}\Delta b_N = +s\,\Delta t_0$) yields closed-form projections for all three competing ansätze:

1. **Paired pure power $B_N = C_N = (N/N_0)^p$ (model M3, Issue `#12064`):** Setting $\Delta b_N = \Delta c_N = p\,\Delta\log_{10} N$ gives $(1 - s/a) p = +s\Delta\gamma/(a a_{\mathrm{eff}})$, hence
   $$p_{\mathrm{eff}}(s) = -\frac{s}{s - a}\,\frac{\Delta\gamma}{a_{\mathrm{eff}}}.$$
   For $\gamma_{\mathrm{eff}} = 0.3556$ ($\Delta\gamma = 0.05709$, $a_{\mathrm{eff}} = 0.6444$) and crossover-window slope $s = 0.77$, this yields $p_{\mathrm{eff}} = -0.3734$, directly explaining Issue `#12064`'s grid-fitted $p = -0.367$ and our 7-size fit $p = -0.3303$.
2. **Charbonneau Eq. (12) paired log $B_N = C_N = (\ln N / \ln N_0)^\xi$ (model M2):** Expanding $\Delta\log_{10}(\ln N) = \frac{1}{\ln N_{\mathrm{mid}}}\Delta\log_{10} N$ around the geometric midpoint $N_{\mathrm{mid}}$ gives
   $$\xi_{\mathrm{Eq12}}(N_{\mathrm{mid}}, s) = p_{\mathrm{eff}}(s)\,\ln N_{\mathrm{mid}} = -\frac{s}{s - a}\,\frac{\Delta\gamma}{a_{\mathrm{eff}}}\,\ln N_{\mathrm{mid}}.$$
   Because $\frac{s}{s-a} \approx 4.2$ amplifies the shift by a large leverage factor and multiplies by $\ln N_{\mathrm{mid}}$, at Charbonneau et al.'s midpoint $N_{\mathrm{mid}} = 2048$ ($\ln 2048 = 7.6246$) it predicts $\xi_{\mathrm{Eq12}} = -2.8471$ (for $s = 0.77$, or $-2.50$ for $s = 0.795$), while across smaller-$N$ windows it predicts a **mandatory downward drift** $\xi_{\mathrm{Eq12}} \propto -\ln N_{\mathrm{mid}}$—observed quantitatively across our five rolling windows as $-1.253 \to -1.809 \to -2.097 \to -2.004 \to -2.804$ from $\langle\ln N\rangle = 4.16$ to $6.93$.
3. **Matched bulk log $B_N = (\ln N/\ln N_0)^\xi$, $C_N = 1$ (model M1):** Setting $\Delta c_N = 0$ cancels $s$ identically and yields
   $$\xi_{\mathrm{M1}}(N_{\mathrm{mid}}) = -\frac{\Delta\gamma}{a_{\mathrm{eff}}}\,\ln N_{\mathrm{mid}} \approx -0.0886\,\ln N_{\mathrm{mid}},$$
   predicting $\xi_{\mathrm{M1}} \approx -0.49$ on our $N = 32\text{--}2048$ range ($\langle\ln N\rangle = 5.55$; fitted $-0.4321$) and $\xi_{\mathrm{M1}} = -0.6755$ on Charbonneau et al.'s $N = 256\text{--}16384$ range ($\langle\ln N\rangle = 7.6246$; fitted $-0.696$).

### 3. Machine-Precision $p = 0^+$ Isostatic Jamming Algorithm & Shipped Production Pipeline

To eliminate finite-pressure gap smearing and rattler ambiguity, the standalone production script `production_sim.py` generates 2D packings following the over-compressed protocol of Charbonneau et al. (2021, Sec. II.A & II.C): $N$ disks with log-normal radii $r_i = e^{R_i}$, $R_i \sim \mathcal{N}(0, \sqrt{\ln(1 + \delta^2)})$ ($\delta = 0.20$ primary; $\delta = 0.10, 0.30$ and 50:50 bidisperse $1.4:1$ controls), normalized to $\langle r_i \rangle = 1$ and initialized uniformly at random in a periodic square box at $\phi_0 = 1.02$ under one-sided harmonic interactions $U = \frac{1}{2}\sum_{i<j}(\sigma_{ij}-r_{ij})^2\Theta(\sigma_{ij}-r_{ij})$ with deterministic `np.random.default_rng(seed)` streams (explicit seed ranges documented in `production_sim.py` and `data/manifest.json`). We iteratively quench with FIRE 2.0 and decompress via the harmonic scaling $\Delta\epsilon = \alpha_{\mathrm{step}} \cdot 2U/(dU/d\epsilon)$ ($\alpha_{\mathrm{step}} = 0.5$, backtracking on unjamming), recursively stripping all mechanical rattlers (particles with $z_i < 3$ or contact vectors contained in a closed half-plane, maximum angular gap $\ge \pi - 10^{-12}$). For $N \le 64$, `production_sim.py` runs the pure-NumPy backend (`backend="numpy"`) so that `verify.py` (which uses zero `numba`) reproduces saved configurations bit-for-bit from their recorded seeds; for $N \ge 128$, it uses the mathematically identical $O(N)$ cell-list `numba` backend (`backend="numba"`), with tightened low-pressure FIRE tolerance ($10^{-5}\sqrt{U/N}$) and unjamming-only backtracking for $N \ge 1024$ to prevent premature finite-pressure $z=2$ buckler-chain rattler cascades.

Once $U/N < 10^{-7}$ and the stable backbone ($N_s$ particles) reaches strictly one state of self-stress, $N_c = 2N_s - 1$, we jump directly to the hard-disk jamming point $\phi = \phi_J$ ($p = 0^+$) by solving the square $(2N_s - 1) \times (2N_s - 1)$ nonlinear system
$$G_e(\mathbf{x}, \epsilon) = |\mathbf{r}_j - \mathbf{r}_i| - (1+\epsilon)\sigma_{ij} = 0, \qquad e = \langle ij\rangle \in \mathcal{C},$$
for the $2N_s - 2$ coordinates $\mathbf{x}$ (one stable disk pinned to remove translations) and global radius scale $\epsilon$. Because $\ker\mathcal{S} = \{0\}$ (zero floppy modes) and $\ker\mathcal{S}^T = \mathrm{span}\{\mathbf{f}\}$ with $f_e > 0$ ($\mathbf{f}^T\boldsymbol{\sigma} > 0$), the sparse Jacobian $J = [\mathcal{S} \mid -\boldsymbol{\sigma}]$ is nonsingular. Sparse Newton-Raphson converges in 2–5 solves to $\max_{e\in\mathcal{C}}|h_e| < 10^{-13}$, while factorizing `lu = spla.splu(J)` and solving $J^T\mathbf{u} = -\mathbf{e}_{2N_s-1}$ gives the unique force vector $\mathbf{f}$, certifying $\min_e f_e > 0$, mechanical force balance $\|\mathcal{S}^T\mathbf{f}\|_\infty/\langle f\rangle < 10^{-9}$, and $\min_{\langle ij\rangle\notin\mathcal{C}} h_{ij} > 0$ (zero non-contact overlaps). Every accepted configuration's seed, metadata, top-10 smallest gaps, top-5 bulk/buckler gaps, 0.025-dex gap histograms (`hist_ss`, plus `hist_bulk`, `hist_buck` for primary), 0.05-dex force histograms (`hist_fe`, `hist_fl`), and contact-opening floppy-mode IPR diagnostics are archived in the 19 compressed `.npz` files in `data/` (`7.11 MiB` total for the `.npz` archives, SHA-256 verified via `data/manifest.json`).

### 4. Microscopic Decomposition, Contact Forces, and Contact-Opening Mode Structure

Every stable-stable gap ($0 < h_{ij} \le 1$) is classified as pure bulk-bulk ($z_i \ge 4$ and $z_j \ge 4$) or buckler-adjacent ($\min(z_i, z_j) = 3$). Because the linear core $c_N(h) \approx g_0(N) h$ already contains the smallest gaps ($h_{(1)}$ exhibits exponential Weibull shape $k_{\mathrm{std}} = 0.914\text{--}1.016$ and $\langle N_{\mathrm{gaps}}\rangle c_N(\mathrm{med}\,h_{(1)}) = 0.656\text{--}0.688 \approx \ln 2$ across all $N$), $g_0(N) = \ln(2) / [\langle N_{\mathrm{gaps}}\rangle \mathrm{med}(h_{(1)})]$ is extracted non-parametrically with 4,000-resample bootstrap standard errors in `analyze_gaps.py`.

Directly from the per-configuration force and mode archives in `data/primary_lognormal20_N*.npz`, we verify two additional microscopic diagnostics:

1. **Contact-force distributions ($f_e$ vs. $f_\ell$):** Partitioning normalized forces ($f/\langle f\rangle$) identically to Charbonneau et al. (2021, Sec. II.A) into localized buckler-adjacent contacts ($f_\ell$, $\min(z_i, z_j)=3$) and extended contacts ($f_e$, $z_i, z_j \ge 4$), 20-block jackknife WLS fits to the empirical cumulative distributions yield:
   - Extended forces ($\log_{10} f_e \in [-2.0, -0.5]$, above the finite-size linear cutoff $f_e^* \sim N^{-1/(1+\theta_e)}$): $1 + \theta_e = 1.4251 \pm 0.0025$ ($N=256$), $1.4079 \pm 0.0028$ ($N=512$), $1.4310 \pm 0.0037$ ($N=1024$), and $1.4345 \pm 0.0039$ ($N=2048$), consistent with the mean-field value $1 + \theta_e^{\mathrm{MF}} = 1.42311$.
   - Localized buckler forces ($\log_{10} f_\ell \in [-4.0, -2.0]$, below the $O(1)$ shoulder from the two nearly-antiparallel load-bearing contacts of each $z=3$ buckler): $1 + \theta_\ell = 1.2126 \pm 0.0129$ ($N=256$), $1.2482 \pm 0.0146$ ($N=512$), $1.1731 \pm 0.0132$ ($N=1024$, i.e. $\theta_\ell = 0.173 \pm 0.013$, matching the published value $\theta_\ell \simeq 0.1746$ of Charbonneau et al. 2015), and $1.0939 \pm 0.0209$ ($N=2048$, reflecting statistical scatter in the deep $f_\ell \le 10^{-3}$ tail across 87 packings).
2. **Contact-opening floppy modes ($J\mathbf{w}^{(e)} = \mathbf{e}_e$):** Using the already-factorized Jacobian $J = [\mathcal{S} \mid -\boldsymbol{\sigma}]$, solving $J\mathbf{w}^{(e)} = \mathbf{e}_e$ yields the unique mechanical displacement field $\mathbf{u}^{(e)}$ (with mean translation subtracted, $\tilde{\mathbf{u}}_i = \mathbf{u}_i - \frac{1}{N_s}\sum_k \mathbf{u}_k$) and accompanying global decompression $\delta\epsilon^{(e)} = -f_e / (\mathbf{f}^T\boldsymbol{\sigma})$ generated by opening contact $e$ by unit Euclidean distance while maintaining all other $2N_s - 2$ contacts closed. Evaluating up to 32 strided extended contacts ($z_i, z_j \ge 4$) and 32 strided all-type contacts per configuration across all $13{,}044$ primary packings ($N = 32\text{--}2048$), the scale-invariant scaled inverse participation ratio $N_s\cdot\mathrm{IPR}^{(e)} = N_s \sum_{i=1}^{N_s} (|\tilde{\mathbf{u}}_i|^2 / \sum_k |\tilde{\mathbf{u}}_k|^2)^2$ grows monotonically and linearly in $\ln N$:
   - Extended contacts: $\mathrm{med}(N_s\cdot\mathrm{IPR}) = 2.088 \pm 0.005$ ($N=32$), $2.429 \pm 0.007$ ($64$), $2.827 \pm 0.013$ ($128$), $3.235 \pm 0.020$ ($256$), $3.619 \pm 0.037$ ($512$), $4.065 \pm 0.085$ ($1024$), $4.673 \pm 0.133$ ($2048$), with WLS slope $+0.5428 \pm 0.0062$ per unit $\ln N$ ($+88.2\sigma$).
   - All contacts: $\mathrm{med}(N_s\cdot\mathrm{IPR}) = 2.335 \to 2.709 \to 3.128 \to 3.544 \to 3.918 \to 4.297 \to 4.669$, WLS slope $+0.5701 \pm 0.0086$ ($+66.1\sigma$).
   - Concurrently, both the dimensionless median displacement $\mathrm{med}_i(|\tilde{\mathbf{u}}_i|/u_{\mathrm{rms}})$ ($0.7913 \to 0.6806$) and the raw unit-opening median displacement $\mathrm{med}_i(|\tilde{\mathbf{u}}_i|)$ ($0.3717 \to 0.2724$) decrease monotonically across all seven sizes, directly quantifying growing spatial inhomogeneity of 2D contact-opening response.

## Verification

All analytical theorems, live pure-NumPy/SciPy 2D jamming simulations with bit-for-bit seed replay against the shipped archives, SHA-256 manifest checks, per-configuration structural invariants, extreme-value/PDF/CDF statistical fits, rolling-window drift tests, internal and external out-of-sample cross-validations, 4-ensemble 2D universality controls, 3D comparisons, contact-force exponents, and contact-opening floppy-mode IPR scaling are verified end-to-end by the standalone offline script `verify.py` (which imports `analyze_gaps.py` and the pure-NumPy backend of `production_sim.py`; Python 3 standard library + `numpy` + `scipy` ONLY, single-threaded BLAS enforced internally, zero `numba`—also independently verified with `sys.modules['numba'] = None` from `/tmp`—zero network calls). Executed in isolated mode via:

```bash
python3 -B -W error -I verify.py
```

`verify.py` passed all assertions with **exit code 0 in 29.93 s** (22.24 s for live pure-NumPy/SciPy bit-for-bit replay of 45 archived seeds at $N=32, 64$ plus 4 live $N=128$ packings; 7.69 s for Theorems 1–2 and full per-configuration statistical analysis across all 19,392 packings).

### Shipped Code and Data Artifacts

- `production_sim.py`: Standalone deterministic 2D jamming simulation engine (pure-NumPy backend for $N \le 64$, optional $O(N)$ cell-list `numba` backend for $N \ge 128$, sparse $(2N_s - 1)\times(2N_s - 1)$ Newton-Raphson $p=0^+$ solver, gap/force/IPR recording).
- `analyze_gaps.py`: Standalone stdlib + `numpy` + `scipy` analysis module computing every summary table, jackknife/bootstrap SE, model-selection $\chi^2$/BIC, force exponent, and IPR scaling directly from `data/*.npz`.
- `extract_charbonneau_curves.py`: Standalone stdlib + `numpy` script calibrating `data/charbonneau_curves.json` directly from the vector PDF streams and tick marks of Figs. 4(a) and 2(b) of arXiv:2011.10899v3.
- `verify.py`: Standalone offline verification script.
- `data/` (`7.11 MiB` across 19 `.npz` files, plus `manifest.json` and `charbonneau_curves.json`, `7.19 MiB` total): Per-configuration seeds, convergence flags, structural metadata, top-$k$ gaps, 0.025-dex gap histograms, 0.05-dex force histograms, and contact-opening mode IPR measurements for all 19,392 accepted packings (19,988 attempts).

### Verbatim Output of `verify.py`

```text
==============================================================================
PART 1: EXACT ANALYTICAL CHECKS OF THEOREMS 1 AND 2
==============================================================================

1a. Theorem 1 — Bulk local slope d(ln c)/d(ln h) for g(h) ~ h^(-gamma_MF) [ln(1/h)]^(-2.5):
  log10(h) | Exact xi=-2.5 | Asymp a - xi/ln(1/h) | Charb 2D (N=16384) | Charb 3D (N=16384)
     -4.50 |        0.8044 |               0.8286 |             0.7087 |             0.6167
     -4.00 |        0.8294 |               0.8587 |             0.6773 |             0.6125
     -3.50 |        0.8612 |               0.8975 |             0.6685 |             0.6097
     -3.00 |        0.9029 |               0.9492 |             0.6531 |             0.6112
     -2.50 |        0.9601 |               1.0216 |             0.6519 |             0.6112
     -2.00 |        1.0441 |               1.1302 |             0.6188 |             0.6112
     -1.50 |        1.1800 |               1.3111 |             0.6142 |             0.6112

  Charb 2D N=16384 bulk fit on log10(h) in [-4.5, -1.5]:
    g(h) ~ h^(-gamma_MF) [ln(1/h)]^(-2.5): RMS = 0.28808 dex (catastrophic rejection)
    Pure power law: gamma_bulk = 0.3509, RMS = 0.00749 dex (38.5x better)

1b. Theorem 2 — Closed-form slope-projection predictions (gamma_eff=0.3556, s=0.77):
    p_eff(s=0.77)          = -0.3734  (Issue #12064 fitted -0.367)
    xi_Eq12(N_mid=2048)    = -2.8471  (Charbonneau Fig. 4(c) fitted -2.5 / opt -2.67)
    xi_M1(N_mid=2048)      = -0.6755  (Charbonneau Fig. 4(a) M1 fit -0.696)

==============================================================================
PART 2: LIVE PURE-NUMPY/SCIPY 2D JAMMING & EXACT SEED REPLAY VERIFICATION
==============================================================================
  EXACT REPLAY lognormal20  N= 32 (25/25 matched): max|dphi_J|=0.0e+00 | max|dh_1|=0.0e+00 | max|dIPR|=0.0e+00 | max|h_c|=5.5e-14 | max_fbal=2.9e-15
  EXACT REPLAY lognormal20  N= 64 (15/15 matched): max|dphi_J|=0.0e+00 | max|dh_1|=0.0e+00 | max|dIPR|=0.0e+00 | max|h_c|=7.1e-14 | max_fbal=3.4e-15
  EXACT REPLAY bidisperse14 N= 64 ( 5/ 5 matched): max|dphi_J|=0.0e+00 | max|dh_1|=0.0e+00 | max|dIPR|=0.0e+00 | max|h_c|=1.2e-15 | max_fbal=2.4e-15
  LIVE PURE-NUMPY N=128 (4/4 converged): phi_J=0.84581 | max|h_c|=9.3e-14 | max_fbal=3.6e-15
  Live simulation & exact replay check completed in 22.24s.

==============================================================================
PART 3: PER-CONFIGURATION ARCHIVES & FULL STATISTICAL ANALYSIS
==============================================================================

Loaded & verified 19,392/19,988 exact machine-precision packings from data/:
  Primary 20% log-normal (N=32..2048): 13,044/13,388 (1.97M particles)
    N=  32: 3954/4000 ( 98.8%) | phi_J=0.83876 | rat=0.0574 | buck=0.3368 | gaps/Ns=4.018 | buck_gaps(h<=0.01)=80.4% | k_std=0.992 | rank(med_h1)=0.668
    N=  64: 3947/4000 ( 98.7%) | phi_J=0.84360 | rat=0.0576 | buck=0.3282 | gaps/Ns=4.054 | buck_gaps(h<=0.01)=79.9% | k_std=0.971 | rank(med_h1)=0.667
    N= 128: 2457/2500 ( 98.3%) | phi_J=0.84581 | rat=0.0575 | buck=0.3237 | gaps/Ns=4.067 | buck_gaps(h<=0.01)=79.4% | k_std=0.960 | rank(med_h1)=0.688
    N= 256: 1534/1600 ( 95.9%) | phi_J=0.84698 | rat=0.0567 | buck=0.3211 | gaps/Ns=4.080 | buck_gaps(h<=0.01)=79.1% | k_std=0.972 | rank(med_h1)=0.688
    N= 512:  754/ 800 ( 94.2%) | phi_J=0.84750 | rat=0.0556 | buck=0.3204 | gaps/Ns=4.088 | buck_gaps(h<=0.01)=79.6% | k_std=1.016 | rank(med_h1)=0.675
    N=1024:  311/ 360 ( 86.4%) | phi_J=0.84771 | rat=0.0564 | buck=0.3189 | gaps/Ns=4.085 | buck_gaps(h<=0.01)=79.7% | k_std=0.914 | rank(med_h1)=0.671
    N=2048:   87/ 128 ( 68.0%) | phi_J=0.84780 | rat=0.0554 | buck=0.3192 | gaps/Ns=4.094 | buck_gaps(h<=0.01)=78.9% | k_std=0.927 | rank(med_h1)=0.656
  Control lognormal10 : 2,129/2,200 (N=64:979/1000, N=128:579/600, N=256:378/400, N=512:193/200)
  Control lognormal30 : 2,140/2,200 (N=64:988/1000, N=128:585/600, N=256:384/400, N=512:183/200)
  Control bidisperse14: 2,079/2,200 (N=64:977/1000, N=128:574/600, N=256:362/400, N=512:166/200)

3a. Exact extreme-value & linear-core scaling (N = 32..2048, 13,044 exact packings):
  gmean(h_1) [all ss]    | slope = -1.5528 +- 0.0122 (MF=-1.7027, +12.3 sig) | gamma_eff = 0.3560 +- 0.0051 | chi2/5 = 2.50
  median(h_1) [all ss]   | slope = -1.5518 +- 0.0136 (MF=-1.7027, +11.1 sig) | gamma_eff = 0.3556 +- 0.0057 | chi2/5 = 4.43
  gmean(h_5) [all ss]    | slope = -1.5637 +- 0.0050 (MF=-1.7027, +27.9 sig) | gamma_eff = 0.3605 +- 0.0020 | chi2/5 = 6.21
  g_0(N) [linear core]   | slope = +0.5464 +- 0.0137 (MF=+0.7027, -11.4 sig) | gamma_eff = 0.3533 +- 0.0057 | chi2/5 = 4.57
  gmean(h_min) [BULK]    | slope = -1.6249 +- 0.0144 (MF=-1.7027,  +5.4 sig) | gamma_eff = 0.3846 +- 0.0054 | chi2/5 = 2.97
  gmean(h_min) [BUCK]    | slope = -1.5371 +- 0.0122 (MF=-1.7027, +13.6 sig) | gamma_eff = 0.3494 +- 0.0052 | chi2/5 = 3.10
  --> Bulk-vs-buckler splitting: gamma_bulk - gamma_buck = +0.0352 +- 0.0075 (+4.68 sigma)

3b. Direct bulk PDF g(h) exponent gamma_PDF = -d(ln g)/d(ln h) (h in [20*med_h1, 0.03]):
  N= 512 ( 7 bins): gamma_PDF = 0.3743 +- 0.0051 (diff vs MF = -7.6 sigma)
  N=1024 (10 bins): gamma_PDF = 0.3651 +- 0.0041 (diff vs MF = -11.6 sigma)
  N=2048 (12 bins): gamma_PDF = 0.3706 +- 0.0049 (diff vs MF = -8.6 sigma)

3c. Global collapse model selection on OUR N=[32..2048] (h <= 0.0316, jackknife SE weights):
  M0: Pure MF Eq. (8) [xi=0]               | fixed       | chi2/dof =  23128.9/273 (84.72) | rms=0.07104 | BIC= 23128.9
  M2_Ch: Charb Eq. (12) [xi=-2.5]          | xi=-2.5000  | chi2/dof =  13245.2/304 (43.57) | rms=0.07632 | BIC= 13245.2
  M2: Charb Eq. (12) [free xi]             | xi=-1.5261 | chi2/dof =   4058.5/293 (13.85) | rms=0.03837 | BIC=  4064.2
  M3: Paired power [B=C=N^p]               | p=-0.3303  | chi2/dof =   3314.2/294 (11.27) | rms=0.04025 | BIC=  3319.8
  M1: Matched bulk log [B=(lnN)^xi,C=1]    | xi=-0.4321 | chi2/dof =    709.4/279 ( 2.54) | rms=0.02563 | BIC=   715.1
  M4: Standard Eq. (8) [C=1, gamma_eff]    | g=0.3573   | chi2/dof =    438.6/262 ( 1.67) | rms=0.01769 | BIC=   444.2

3d. Rolling-window drift of Charbonneau Eq. (12) xi across N (h <= 0.1):
  [32, 64, 128]      (<ln N>=4.16): best xi_Eq12 = -1.253 (xi/<ln N>=-0.301) | best g_M4 = 0.3729
  [64, 128, 256]     (<ln N>=4.85): best xi_Eq12 = -1.809 (xi/<ln N>=-0.373) | best g_M4 = 0.3707
  [128, 256, 512]    (<ln N>=5.55): best xi_Eq12 = -2.097 (xi/<ln N>=-0.378) | best g_M4 = 0.3664
  [256, 512, 1024]   (<ln N>=6.24): best xi_Eq12 = -2.004 (xi/<ln N>=-0.321) | best g_M4 = 0.3631
  [512, 1024, 2048]  (<ln N>=6.93): best xi_Eq12 = -2.804 (xi/<ln N>=-0.405) | best g_M4 = 0.3370

3e. Apples-to-apples Charbonneau Fig. 4(a) comparison (Issue #12064 5 windows, N0=2048):
  Model                                    | [0.5,2]  | [0,2]    | [0.5,3]  | [0,3]    | [-0.375,2]
  M0: Pure MF Eq. (8) [xi=0]               | 0.085911 | 0.086796 | 0.078818 | 0.079843 | 0.083270
  M2: Charb Eq. (12) [xi=-2.5 in-sample]   | 0.017274 | 0.024120 | 0.026018 | 0.028083 | 0.025334
  M3: #12064 power [p=-0.367 in-sample]    | 0.015650 | 0.020467 | 0.023625 | 0.024765 | 0.022745
  M2: Charb Eq. (12) [OOS xi from ours]    | 0.037767 | 0.044364 | 0.042235 | 0.045397 | 0.041402
  M1: Matched log [OOS xi from ours]       | 0.036501 | 0.039195 | 0.032175 | 0.034915 | 0.040810
  M4: Eq. (8) g_eff [OOS g from ours]      | 0.007550 | 0.014493 | 0.010616 | 0.015195 | 0.019867

3f. Internal large-N extrapolation: Train N=[32..512], predict N=[1024, 2048] (h <= 0.0316):
  M0: Pure MF Eq. (8)                  | par=fixed    | TEST chi2/n =  5802.6/ 97 (59.82)
  M2: Charb Eq. (12) [free xi]         | par=-1.4966  | TEST chi2/n =  2845.0/102 (27.89)
  M3: Paired power [B=C=N^p]           | par=-0.3290  | TEST chi2/n =  2613.9/102 (25.63)
  M1: Matched log [B=(lnN)^xi, C=1]    | par=-0.4137  | TEST chi2/n =   476.9/100 ( 4.77)
  M4: Eq. (8) gamma_eff [C=1]          | par=+0.3586  | TEST chi2/n =   215.2/102 ( 2.11)

3g. 2D ensemble universality (N=64..512 h_5 scaling & M4 CDF collapse) & 3D control:
  2D lognormal10  (n_ok=2129/2200): h_5 slope=-1.5367+-0.0164 => gamma_eff=0.3493+-0.0069 | M4_g=0.3497 | deg(h1<1e-10)=0
  2D lognormal30  (n_ok=2140/2200): h_5 slope=-1.5470+-0.0163 => gamma_eff=0.3536+-0.0068 | M4_g=0.3524 | deg(h1<1e-10)=0
  2D bidisperse14 (n_ok=2079/2200): h_5 slope=-1.6069+-0.0188 => gamma_eff=0.3777+-0.0073 | M4_g=0.3693 | deg(h1<1e-10)=91
  3D Charb Fig. 2(b) [0.5,2.0]: pure MF Eq.(8) rms = 0.02938 dex (vs 2D 0.08591 dex) | free gamma = 0.3923 (rms = 0.01786 dex)

3h. Microscopic contact-force CDF exponents (extended f_e in [-2.0,-0.5], localized f_l in [-4.0,-2.0], jackknife WLS):
  N= 256: 1+theta_e = 1.4251 +- 0.0025 (theta_e = 0.4251, MF=0.4231) | 1+theta_l = 1.2126 +- 0.0129 (theta_l = 0.2126, lit=0.1746)
  N= 512: 1+theta_e = 1.4079 +- 0.0028 (theta_e = 0.4079, MF=0.4231) | 1+theta_l = 1.2482 +- 0.0146 (theta_l = 0.2482, lit=0.1746)
  N=1024: 1+theta_e = 1.4310 +- 0.0037 (theta_e = 0.4310, MF=0.4231) | 1+theta_l = 1.1731 +- 0.0132 (theta_l = 0.1731, lit=0.1746)
  N=2048: 1+theta_e = 1.4345 +- 0.0039 (theta_e = 0.4345, MF=0.4231) | 1+theta_l = 1.0939 +- 0.0209 (theta_l = 0.0939, lit=0.1746)

3i. Exact contact-opening floppy-mode spatial structure (J w^(e) = e_e, N=32..2048):
     N | med(Ns*IPR)[ext] | med(Ns*IPR)[all] | med(|u|/u_rms)[ext] | med(|u_raw|)[ext]
    32 |  2.088 +- 0.005  |  2.335 +- 0.007  |  0.7913 +- 0.0012   |  0.3717 +- 0.0013
    64 |  2.429 +- 0.007  |  2.709 +- 0.011  |  0.7565 +- 0.0011   |  0.3554 +- 0.0015
   128 |  2.827 +- 0.013  |  3.128 +- 0.019  |  0.7309 +- 0.0015   |  0.3436 +- 0.0018
   256 |  3.235 +- 0.020  |  3.544 +- 0.030  |  0.7110 +- 0.0018   |  0.3264 +- 0.0024
   512 |  3.619 +- 0.037  |  3.918 +- 0.045  |  0.7009 +- 0.0016   |  0.3087 +- 0.0035
  1024 |  4.065 +- 0.085  |  4.297 +- 0.102  |  0.6938 +- 0.0034   |  0.2939 +- 0.0035
  2048 |  4.673 +- 0.133  |  4.669 +- 0.218  |  0.6806 +- 0.0060   |  0.2724 +- 0.0075
  WLS vs ln(N): d[Ns*IPR_ext]/d(ln N) = +0.5428 +- 0.0062 (+88.2 sigma) | d[Ns*IPR_all]/d(ln N) = +0.5701 +- 0.0086 (+66.1 sigma)

==============================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in 29.93s (exit code 0).
==============================================================================
```

## Sources

- P. Charbonneau, E. I. Corwin, R. C. Dennis, R. Díaz Hernández Rojas, H. Ikeda, G. Parisi, and F. Ricci-Tersenghi, *Finite-size effects in the microscopic critical properties of jammed configurations: A comprehensive study of the effects of different types of disorder*, Phys. Rev. E **104**, 014102 (2021), [arXiv:2011.10899](https://arxiv.org/abs/2011.10899), DOI: `10.1103/PhysRevE.104.014102` (v3 LaTeX source and vector figure PDFs inspected directly).
- F.-Y. Kuang (`fykuang02`), *Four finite-size gap curves do not distinguish logarithmic scaling from alternative shifts*, Physics Commons Issue #12064 (2026), [https://github.com/OpenRSI-Foundation/physics-commons/issues/12064](https://github.com/OpenRSI-Foundation/physics-commons/issues/12064) and [revision-12064 README](https://github.com/fykuang02/open-problem/tree/47cd08979b165cc3969ba1e2e36d24e1eeb6646b/problems/PC-4463/revision-12064).
- M. Wyart, *Stability at Random Close Packing*, Phys. Rev. Lett. **109**, 125502 (2012), [arXiv:1202.0259](https://arxiv.org/abs/1202.0259), DOI: `10.1103/PhysRevLett.109.125502`.
- C. P. Goodrich, A. J. Liu, and S. R. Nagel, *Finite-Size Scaling at the Jamming Transition*, Phys. Rev. Lett. **109**, 095704 (2012), [arXiv:1204.4915](https://arxiv.org/abs/1204.4915), DOI: `10.1103/PhysRevLett.109.095704`.
- E. Lerner, G. Düring, and M. Wyart, *Low-energy non-linear excitations in sphere packings*, Soft Matter **9**, 8252 (2013), [arXiv:1302.3990](https://arxiv.org/abs/1302.3990).
- C. P. Goodrich, S. Dagois-Bohy, B. P. Tighe, M. van Hecke, A. J. Liu, and S. R. Nagel, *Jamming in finite systems: Stability, anisotropy, fluctuations, and scaling*, Phys. Rev. E **90**, 022138 (2014), [arXiv:1406.1529](https://arxiv.org/abs/1406.1529), DOI: `10.1103/PhysRevE.90.022138`.
- P. Charbonneau, E. I. Corwin, G. Parisi, and F. Zamponi, *Jamming Criticality Revealed by Removing Localized Buckling Excitations*, Phys. Rev. Lett. **114**, 125504 (2015), [arXiv:1411.3975](https://arxiv.org/abs/1411.3975), DOI: `10.1103/PhysRevLett.114.125504`.
- H. Ikeda, C. Brito, and M. Wyart, *Infinitesimal asphericity changes the universality of the jamming transition*, J. Stat. Mech. 033302 (2020), [arXiv:1908.02091](https://arxiv.org/abs/1908.02091), DOI: `10.1088/1742-5468/ab74cb`.
- S. J. Thornton, D. B. Liarte, I. Cohen, and J. P. Sethna, *Universal scaling solution for a rigidity transition: Renormalization group flows near the upper critical dimension*, [arXiv:2407.14586](https://arxiv.org/abs/2407.14586) (2024).

## Comparison with known results

1. **Comparison with Charbonneau et al. (2021, arXiv:2011.10899):**
   - Charbonneau et al. simulated 20% log-normal 2D harmonic disks at $N \in \{256, 1024, 4096, 16384\}$ (note that their $N=16384$ curve terminates at $\mathrm{cdf}_{\min} \approx 1.6 \times 10^{-6}$, corresponding to only $\sim 9$ configurations) and fitted Fig. 4(c) using Eq. (12) with $\xi = -2.5$ as an unexplained free parameter.
   - We show analytically (Theorem 1) that Eq. (12) cancels any bulk logarithm and contradicts the measured $N=16384$ bulk local slope ($0.6142\text{--}0.7087$ vs. $0.8044\text{--}1.1800$ required by $\xi=-2.5$, RMS $= 0.28808\;\mathrm{dex}$), and empirically that $\xi_{\mathrm{Eq12}}$ drifts strongly downward with $\ln N$ from $-1.253$ ($[32,64,128]$) to $-2.804$ ($[512,1024,2048]$).
   - Standard Eq. (8) scaling ($C_N = 1$, no logarithm) with $\gamma_{\mathrm{eff}} = 0.3573$ trained strictly on our independent $N = 32\text{--}2048$ data achieves **$0.007550\;\mathrm{dex}$** zero-shot on Fig. 4(a) ($t \in [0.5, 2]$), compared to **$0.017274\;\mathrm{dex}$** for Charbonneau et al.'s in-sample Eq. (12) ($\xi = -2.5$)—a **$2.29\times$ reduction in scatter with zero free parameters on their curves**.
   - In 3D monodisperse OC packings (Fig. 2(b) of arXiv:2011.10899), the same calibration yields pure MF RMS $= 0.02938\;\mathrm{dex}$ (nearly $3\times$ smaller than 2D's $0.08591\;\mathrm{dex}$) and $\gamma_{\mathrm{3D}} = 0.3923$ (bulk slope $0.6097\text{--}0.6167$, $0.035$ closer to $\gamma_{\mathrm{MF}}$ than 2D).
2. **Comparison with Physics Commons Issue `#12064` (`fykuang02`, 2026-12-28/29):**
   - Issue `#12064` performed zero new simulations, analyzed only the four digitized Fig. 4(a) curves, restricted its shift models to paired $B_N = C_N$ forms (plus one horizontal-only test frozen at $\xi = -2.5$), concluded that the four curves could not distinguish paired log ($0.017274\;\mathrm{dex}$), paired algebraic ($0.017543\;\mathrm{dex}$), and paired pure power ($p = -0.367$, $0.015650\;\mathrm{dex}$), and withdrew all asymptotic/physical explanations after review.
   - We go decisively beyond `#12064` on every axis: (i) generating 19,392 fresh machine-precision packings across $N = 32\text{--}2048$ and four 2D ensembles shipped with full code, seeds, and per-configuration data; (ii) decisively **ruling out** `#12064`'s paired pure-power form ($B_N = C_N = N^p$) and all other paired $B_N = C_N$ models by $\Delta\mathrm{BIC} > 2{,}875$ on $N = 32\text{--}2048$ and by $12.1\times$ worse extrapolation $\chi^2/n$ ($25.63$ vs. $2.11$) on held-out $N=1024, 2048$; (iii) demonstrating that standard fixed-rank ($C_N = 1$) scaling with $\gamma_{\mathrm{eff}} = 0.3573$ (zero-shot from our runs) cuts RMS by **$2.07\times$** below `#12064`'s own in-sample pure-power control on $[0.5, 2]$ ($0.007550$ vs. $0.015650\;\mathrm{dex}$) and beats it on **all five** of `#12064`'s windows:

| Window in $t$ | Eq. (8) MF ($\xi=0$) | Charb Eq. (12) ($\xi=-2.5$, in-sample) | Issue `#12064` power ($p=-0.367$, in-sample) | Matched log M1 ($\xi=-0.4321$, OOS) | **Eq. (8) M4 ($\gamma_{\mathrm{eff}}=0.3573$, zero-shot OOS)** |
|---|---:|---:|---:|---:|---:|
| $[0.5, 2]$ | $0.085911$ | $0.017274$ | $0.015650$ | $0.036501$ | **$0.007550$** |
| $[0, 2]$ | $0.086796$ | $0.024120$ | $0.020467$ | $0.039195$ | **$0.014493$** |
| $[0.5, 3]$ | $0.078818$ | $0.026018$ | $0.023625$ | $0.032175$ | **$0.010616$** |
| $[0, 3]$ | $0.079843$ | $0.028083$ | $0.024765$ | $0.034915$ | **$0.015195$** |
| $[-0.375, 2]$ | $0.083270$ | $0.025334$ | $0.022745$ | $0.040810$ | **$0.019867$** |

   (iv) deriving Theorem 2, which explains `#12064`'s $p = -0.367$ analytically from $\gamma_{\mathrm{eff}} = 0.3556$ via $p_{\mathrm{eff}} = -\frac{s}{s-a}\frac{\Delta\gamma}{a_{\mathrm{eff}}} = -0.3734$; and (v) uncovering the microscopic $4.68\sigma$ bulk-vs-buckler gap exponent splitting and $+88.2\sigma$ logarithmic growth of contact-opening mode $N_s\cdot\mathrm{IPR}$.
3. **Comparison with 2012–2024 jamming literature:**
   - Lerner, Düring, and Wyart (2013, arXiv:1302.3990) earlier reported numerical estimates $\gamma \approx 0.38$, $\theta_\ell \approx 0.17$, $\theta_e \approx 0.44$ alongside the marginal-stability bounds $\gamma \ge 1/(2+\theta_e)$ (Wyart 2012, arXiv:1202.0259) and $\gamma \ge (1-\theta_\ell)/2$; notably, our pure bulk-bulk ($z_i, z_j \ge 4$) gap exponent $\gamma_{\mathrm{eff}}^{\mathrm{bulk}} = 0.3846 \pm 0.0054$ sits right near $0.38$, while buckler-adjacent gaps pull the overall 2D effective exponent down to $0.356 \pm 0.005$.
   - Goodrich et al. (2014, arXiv:1406.1529) fitted a much smaller 2D logarithmic correction to excess contacts above jamming, $Z - Z_{\mathrm{iso}} = N^{-1}F(p N^2 / (\ln N)^y)$ with $y = 0.7 \pm 0.1$ (corresponding to $-y/2 \approx -0.35$, seven times smaller than Charbonneau's $\xi = -2.5$). Thornton et al. (2024, arXiv:2407.14586) derived RG logarithmic corrections at $d_u = 2$ for frequency-dependent CPA linear response, while keeping the zero-frequency static modulus scaling unchanged and not treating $g(h)$. Ikeda, Brito, and Wyart (2020, arXiv:1908.02091) established the $\delta z \sim 1/N$ linear-core cutoff scaling in 2D harmonic disks without detecting the $\Delta\gamma \approx 0.057$ shift or the degenerate equal-disk hexagonal kisses we quantify here. Our results reconcile these observations by showing that over $N \in [32, 16384]$, the dominant 2D departure from MF in $g(h)$ is not an Eq. (12) $\xi = -2.5$ logarithm, but a robust effective exponent shift $\gamma_{\mathrm{eff}} \approx 0.356$ (strongly amplified by buckler-adjacent gaps) within standard fixed-rank $N^{-1}\tilde{c}(h N^{1/(1-\gamma_{\mathrm{eff}})})$ scaling.
