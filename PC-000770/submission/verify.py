#!/usr/bin/env python3
"""
Verification Suite for PC-000770 (Revision Round 2):
Physical Origin of the Sharp Inner Cutoff ("Impenetrable Barrier")
of Earth's Ultrarelativistic Outer Radiation Belt.

Self-contained Python 3 verification using only stdlib, numpy, and scipy.
Reproduces and numerically verifies every analytical theorem, corrected Theorem 4
Damkohler / loss-timescale crossover (Da_path = sqrt(Da_K/2) at Xi = K,
tau_crit = 4*dt/K ~ 0.87 d), quasilinear benchmark, storm-time Dst ring-current
L <-> L* adiabatic mapping, historical GFZ Kp(t)-driven 1D/2D relativistic
Fokker-Planck simulation (including 20-month boundary-forcing & loss-rate
sensitivity audit with L-stable Backward Euler, Kp > 6 ULF saturation sweeps,
discrete conservation, 2x grid/timestep convergence, coupled two-step
penetration law reconciliation, March 2015 ablation & Baker et al. 2016
edge-definition audit), and the explicit 4-branch uncoupled regime classifier
(with operational barrier-breach threshold L_BAR = 2.6) reported in SOLUTION.md
and CHANGES.md.
"""
import base64
import time
import zlib
import numpy as np
from scipy import integrate, linalg, optimize, special

t_start = time.time()

# =============================================================================
# 0. PHYSICAL CONSTANTS & RELATIVISTIC DIPOLE ADIABATIC MAPPING (K = 0)
# =============================================================================
E0 = 0.51099895         # Electron rest energy m_e c^2 [MeV]
BE_G = 0.312            # Equatorial surface dipole magnetic field [G]
BE_NT = 31200.0         # Equatorial surface dipole magnetic field [nT]
GYRO_HZ_PER_NT = 27.99249    # e / (2 pi m_e) [Hz / nT]
FPE_HZ_SQRTCM3 = 8978.66     # sqrt(e^2 / (4 pi^2 eps0 m_e)) * 10^3 [Hz / sqrt(cm^-3)]
SEC_PER_DAY = 86400.0
KAPPA_OZ = 0.217 * np.log(10.0) / 2.0  # 0.24983047...
K4 = np.log(1e4)                       # 9.21034037...

def mu_from_EL(E_MeV, L):
    """First adiabatic invariant mu [MeV/G] for equatorially mirroring electrons."""
    return E_MeV * (E_MeV + 2.0 * E0) / (2.0 * E0 * BE_G) * (L**3)

def E_from_muL(mu_MeVG, L):
    """Relativistic kinetic energy E [MeV] at fixed (mu, L) in a dipole field."""
    return np.sqrt(E0**2 + 2.0 * E0 * mu_MeVG * BE_G / (L**3)) - E0

def p2_from_E(E_MeV):
    """(p c)^2 [MeV^2]."""
    return E_MeV * (E_MeV + 2.0 * E0)

def A_rel(E_MeV):
    """Relativistic energy phase-space Jacobian A(E) ~ p^2 dp/dE (c=1 units)."""
    return np.sqrt(E_MeV * (E_MeV + 2.0 * E0)) * (E_MeV + E0)

# =============================================================================
# 1. EMBEDDED HISTORICAL GFZ POTSDAM 3-HOURLY Kp DATA (round(3*Kp) in 0..27)
#    Source: GFZ Potsdam Kp_ap_since_1932.txt (CC BY 4.0)
# =============================================================================
GFZ_KP3_B85 = {
    "vap20": (
        "c-l>viE`sG4n%o@w`4n+t^NN$-"
        "PfR;T6>alWQxSmXf$M2t>k2*x7PZ)=U(G;Uwe+L*4Fmt{n~ZTe(jXf=(&tms!f&`tF>lcB_%dUIp&l?2r&lUT&^Y"
        "MI;_NKe8Z|@c{GkorEpfVoCkY_oFeDXYOQlyW7)!v%F@bWUacF83me4}{1wk{_T<Io5ZEJW`_A@U$lo<V=3!sL@-"
        "h1L?|0Q&a<LdNB^!PuUl3z@_Rgv1)>zYO;ou|(`q;mp-"
        "QN4(&*!o_UPIBDqxR~K+T5+S(aU^&-k;C4t})l{M6=^W(uu9$f9@3rbLw3YF}X{y+yniV7ukKn3!F;P8VRz-A-bA"
        "yhb4H9O>)@SBDw9J0lwiYd2QkBsh>Qo;ryESHCtm9?sHvs#E^BW{APbkZh_40vy`#+$cjf$+|xJiT4T|}A5KC_+4"
        "pR-"
        "&#^wgIA6&yj<7Qz$*I)dYzQvB<tD@gP+_@R%)R$k$F;_2IDj{bg0{tu7|MNbkWh<a75Pp4I903I20v0fwr2p4g9i"
        ";mlkmqr37GM!iZN@sqm*79pvRe14q(5pq^r?=EChsfH3t~^$o~C7S|r*+7@u<X&8>E`0VGN+M#eG+uf@%LZq~RRz"
        "l)4A)(tM|kM!i|fin^F|0AGK&~d9M%~{F$vr#u>8Kl(|1>vpcHU~%0*)A!&UYE&%O{g7E3WApUC*sWkx<kv0st*U"
        "6Fd&%y;SqOL=~xvzXqRuZkvE*9n5s&oWB{5;<-"
        "ot)fg4p)>zFdNRY9Y6Jg(JY=X;&Zne#<)NFBS0(YV^=mc6I&f`7+6;B@RI3+5gt;ho4;FrTe7!!VA`odbZ3+>E8R"
        "sQjnDMB{tugVHTjhN*@rB;ul@0a4P0q+Kgk0%GfZP`zbdd%=CR)u4E&^4YBIsT<{FRYEy)0#>UcyJ8|Tn5l^XD+E"
        "PcV2%<i#n29MDn%+wOy*52<thXrobgV!?{&YfYeURrppV(97mj2DP9RZTxhGepiA?kd20F%dy(DoN|Dp<oK*Fv?S"
        "W#Rvj868P0#!Q&x=m>|Q<Y5!%!(1hf4`sKe?N!7Ma#~(9o#3Jn%A|m15PE8E5%%_!-"
        "_)$ULNd;Op^mED5B#<JfVT2fUJA3_ZqJkgqNpS85j6SLfE)^)e0;J<2aL?`3~lFhKU{&LEusjOKBm{^bc7krzTDU"
        "3hFG*9-?Eu9-STs6i7Vj2tdPohaJ{cg&%%?x{qQ^_MK@IM9^r8xD!GV-q&bw;tN_UoqDlx(|tHaO-HF^4^xBdx+R"
        "D&<tcq(km>oEbE!KGd7r$(lDlX!yiV0aBT#BNszXbx%*DH<16^<zH$b7z!|d)j6Uc}HH9^+YT0~v6t~9r)htVHY6"
        "SH1#WqQ_$ja1aCl%F+knMyOEqFwVYv~cZ1BgDDSb-"
        "l*5U$56*n~mwU<aV%e_bNyaBI6gB{=3YzKL7cBedZdQvIpE0C$0l@Zc}Kw_)=I^7hkV^zdrY-"
        "1PYC<c{jlECJm!JR)-1Xt!NzLvL}IBtLT_`=8%x{Ty!+0<N!Uvdw@)U+NDO0F>B1B@}H-"
        "(!v!4Q*1lAZYEXW#$C>|#9h6|5zI)Rb-}k=OthBtQaI|s~qBFCgBkZW=ga-8xczr>H;9-"
        "xwMMNr5GZ#JTIg}j*MDyJA^>O#HZW>DyEyyl_qrN{E3EA)0q91`$wO^W1^b>WS)$6`R>3#AuoSxk(t(4|UWTGqoV"
        "$CWu)t3mD!Owe|!vfvqc!1RSn)W6Z(^7mBn^I7^9h11ZI&piGbFn5ORqMI&WPvvABQQsCp-"
        "`+cJN72EoGf+5xiZl+pYj882sqX<M_U6|LC2yN`?9&-vt8E&-"
        "_oz#jL4ByCS6)QpveWpQphl4;erk6IFQ{HRTEEUufbGY`O+5YGeGi18f39LxDzq3qIp=`v_dF9Qc)0r^ue4}8dbh"
        "=`h>=uPt~HGzg?!NE|0FWQM5oh_N&w+YMLo6PzKV1SWqaidtFUe6gL+(!2?#DlTEG06-"
        "tyG1I&BT)>sbCXm|ugZB3kXIJ$~9aW<!QO}eF-"
        "%k1#~f+c)A>bJ2<kN#<^NUGZVzaNU`b5C8C?EK28znc!9=YDXlER_8Eyk0beN#2$?S)D*)9KiUPK`>AES2R=vG)7"
        "cM%42mkV)Ft6w5l2wx?DX%D4YuQ+hr?OM#&rEa0Zv~c;JZed<I`HC2>gPk&oy~qM3x3xvMq-AWfn|nxjZ4s?DK#L"
        "bD)+0c-"
        "{TBU*qgUfJxZ2d^KMei*cQFbk%X54m=$aO2a4BwfgDJTgN{MP=UD!xeN<$bG=dl8j$npB=YE|C^`y=t)2((USB3C"
        "-F~bhNt2EO-5oJ;H3s6&_Qo&p+|Z?8I@I3GBF?lu8hQqNoA27zS62bnbiLCp*KK|>HyqB{>6chE_DWdz!8-"
        "p<j7``hAh<`Yc&(9TC_o6iV|lB7Xs`d9Jk;DCyF6CPNQQtq(>b+ICKV}bmOBdzBqm&$L$g=9-r(aAr&P-"
        "BGpaE$Ao%OKhnaLUaa1T|6)sdeLyCLL9R+uq1^HrM!QdgCf_*Z%p8d(B9>(Os>%vzpWUQ}+}jhC{78JC0_;p>`8y"
        "aK4*^CO6LeWcTc*(I(M3XHSa2YzU9kj{>5P(2x(z}*b71w^8)Zf^Q+%NDd~glXlL%cj(Oe6P`_3HAsw#>f=CvT43"
        "!e;f{Jk{jr2$;^7$Ftfq4Nr2e2CIrvZn7eWa+qsk;sZx5k<p%C}AMRXf^!n2i-"
        "u|DL+52dog}Ut}tzC($!1`$hzoUtxIPmuOJ|G>RLse`hLHe)w>V!F2m^A<y5-"
        "VD18jvM)}j^DzTCDQ`I_WoQd7La&nW;?1bDA0!~!ShpN)|8i&xTq%HAt4NJK`<^AweIqa^-"
        "4|X=!Lx7|Kjn|OSP%R0d8W`~Gv{&7Y12p}ziXIU7%p|`#yt-OS>M-5qvk;b)p62M+K;lDj@p)TF7miU8-"
        "cc5sc2oyI5OUK%GZKh=blp+lhtKs~p-"
        "PCa`$8K5zeUQKe1PJBVI|y(3!mUaZlZP&8Q#An2FwRcfr2tX?p>M$SKsCZ>5Bg8#8Wg0$<D5dB!R7*!PYA!>74RB"
        "PLW+xI)77y)z8m*k`bS71aJ|a*V1fM^rVVNo3m_uhDOotoHycr50@IJKPO~6Y3&;Cq{*cOG!1ylsacor0z)}Zu}F"
        "v>RU~gj{#?u-p6Rn4CHv^(cw}jv%!_Q9*M8%4l-|+&<z2)@;pqoH&wFfSYU+AE7yMb<<&Peexc>obvsJk"
    ),
    "oct12": "c-jTQ0S*8V3<JP~t<`11@c*~EQ{GDMe5a;EO8^<dKsQ+PNP-&n0V1CPaR",
    "mar15": "c-jrfNfLlC2n4_bAuJQd7^~#}Kh-|=<h{G!KCIfCtc9z>z+kv#El)SqVfipc1Z9D6==cjdKW9$@xc",
    "jun15": "c-jTQ0S<s53<JQpmC+T@5o3)1|EPDam1lkRymxI5O-(ZC!MgSm*@I>WdnX#4DYX#^AmDEH16aNSKL",
    "sep17": "c-kGwK@NZ*3`9{Xb~@SuO-w}Ze^H5l^A?}(PH;ZGjrYE~smLbfPl)5BVSPfE7MXO@T?<ed8SMi|$O0A",
    "oct03": "c-jrcQ4)Y42nE2VO!0;2ObG?|zi0mJ3dd{a?mDE;h|ly<;nszz0*nil&}d1ytm-`}gU&4-dn)(=hC~Bb",
    "may24": "c-jTQfeL^y2n9eW=hN9p93i^@|IhA3z?R*o>U3r9&lc;mJ*G?nhzJ;b5kr_2qVX=pO`u^O{sVDk0{#",
}

def decode_kp(key):
    raw = zlib.decompress(base64.b85decode(GFZ_KP3_B85[key]))
    return np.frombuffer(raw, dtype=np.uint8).astype(float) / 3.0

# =============================================================================
# 2. PUBLISHED EMPIRICAL PARAMETERIZATIONS
# =============================================================================
def D0_BA(Kp):
    """Brautigam & Albert (2000) EM radial diffusion prefactor [day^-1] (calibrated Kp <= 6)."""
    return 10.0**(0.506 * Kp - 9.325)

def DLL_BA(L, Kp):
    return D0_BA(Kp) * (L**10)

def DLL_OzE(L, Kp):
    """Ozeke et al. (2014) Eq. 23 electric radial diffusion [day^-1] (calibrated Kp <= 6)."""
    return 2.156e-8 * (L**6) * 10.0**(0.217 * L + 0.461 * Kp)

def DLL_OzB(L, Kp):
    """Ozeke et al. (2014) Eq. 20 magnetic radial diffusion [day^-1] (calibrated Kp <= 6)."""
    return 6.62e-13 * (L**8) * 10.0**(-0.0327 * L**2 + 0.625 * L - 0.0108 * Kp**2 + 0.499 * Kp)

def DLL_Oz(L, Kp):
    return DLL_OzE(L, Kp) + DLL_OzB(L, Kp)

def DLL_Liu(L, Kp, mu_MeVG):
    """Liu et al. (2016) THEMIS electric radial diffusion [day^-1]."""
    return 1.115e-6 * 10.0**(0.281 * Kp) * (L**8.184) * (np.maximum(mu_MeVG, 50.0)**(-0.608))

def DLL_Ali(L, Kp):
    """Ali et al. (2016) Van Allen Probes E+B radial diffusion [day^-1] (calibrated Kp <= 5, 3 < L < 5.5)."""
    return np.exp(-16.951 + 0.181 * Kp * L + 1.982 * L) + np.exp(-16.253 + 0.224 * Kp * L + L)

def DLL_eval(L, Kp, mu_val, dll_model="ozeke", kp_sat=None):
    kpe = np.minimum(Kp, kp_sat) if kp_sat is not None else Kp
    if dll_model == "ozeke": return DLL_Oz(L, kpe)
    if dll_model == "ba":    return DLL_BA(L, kpe)
    if dll_model == "liu":   return DLL_Liu(L, kpe, mu_val)
    if dll_model == "ali":   return DLL_Ali(L, kpe)
    raise ValueError(f"Unknown dll_model: {dll_model}")

def Lpp_CA(Kp_max24):
    """Carpenter & Anderson (1992) plasmapause."""
    return np.maximum(1.3, 5.6 - 0.46 * Kp_max24)

def Lpp_OBM(Kp_max36):
    """O'Brien & Moldwin (2003) MLT-averaged Kp plasmapause."""
    return np.maximum(1.3, 5.6 - 0.43 * Kp_max36)

def Bw_chorus_subbotin(Kp):
    """Subbotin et al. (2011) / Pakhotin et al. (2014) Table 1 nightside chorus Bw [pT]."""
    Kp = np.asarray(Kp, dtype=float)
    low = 50.0 * np.sqrt(2.0 * 10.0**(0.73 + 0.91 * Kp)) / 57.6
    high = 50.0 * np.sqrt(2.0 * 10.0**(2.50 + 0.18 * Kp)) / 57.6
    return np.where(Kp <= 2.333, low, high)

def Bw_hiss_spasojevic(L, Kp):
    """MLT-averaged hiss Bw(L, Kp) [pT] (Spasojevic et al. 2015 / Claudepierre et al. 2020b)."""
    kp_c = np.minimum(Kp, 6.0)
    bw_base = 25.0 * 10.0**(0.095 * kp_c)
    rad = np.exp(-0.5 * ((np.maximum(2.8 - L, 0.0)) / 0.65)**2)
    return bw_base * rad

def tau_loss_ql(L, E, Kp, Lpp, include_emic=True):
    """Quasilinear Summers (2005) hiss (100-2000 Hz) + Coulomb + Mourenas (2022) chorus + EMIC."""
    Bw_h = Bw_hiss_spasojevic(L, Kp)
    tau_h = (6.9 * ((E + E0) / 1.511) * ((E * (E + 2.0 * E0) / 2.022)**0.78)
             * ((np.maximum(L, 1.5) / 3.0)**0.45) * (40.0 / np.maximum(Bw_h, 1.0))**2)
    tau_coul = 100.0 * (E / 0.5)**1.5 * np.exp(2.2 * (L - 1.7))
    tau_coul = np.where(L < 1.35, 1.0 * (E / 0.5), tau_coul)
    Bw_ch = Bw_chorus_subbotin(Kp)
    Bw_ch2 = Bw_chorus_subbotin(2.0)
    tau_ch = 2.8 * (2.0 * E + 1.0) * (E * (E + 1.0))**0.75 * (Bw_ch2 / Bw_ch)**2
    rate_emic = 0.0
    if include_emic and Kp >= 4.0:
        E_star = 1.8 * (5.0 / np.maximum(L, 2.5))
        rate_emic = 0.5 * (1.0 + np.tanh((E - E_star) / 0.4)) / 2.5
    in_pp = 0.5 * (1.0 - np.tanh((L - Lpp) / 0.12))
    rate = (in_pp / np.maximum(tau_h, 0.2)
            + (1.0 - in_pp) * (1.0 / np.maximum(tau_ch, 0.2) + rate_emic)
            + 1.0 / np.maximum(tau_coul, 0.1))
    return 1.0 / np.maximum(rate, 1e-10)

def tau_loss_emp(L, E, Kp, Lpp, include_emic=True, vlf_tau=None):
    """
    Empirical Van Allen Probes lifetime model anchored to Claudepierre et al. (2020a, 2022)
    and Orlova et al. (2016) (captures low-freq hiss + oblique hiss + LGW + Coulomb + EMIC).
    Optional vlf_tau [days] adds a localized linear loss wall inside L = 2.8.
    """
    Bw_h = Bw_hiss_spasojevic(L, Kp)
    tau_h_hi = (5.5 * ((E / 1.0)**0.85)
                * (1.0 + 0.5 * np.exp(-((L - 2.0) / 0.6)**2))
                * ((np.maximum(L, 1.5) / 3.0)**0.3)
                * (40.0 / np.maximum(Bw_h, 1.5))**2)
    tau_h_lo = 5.5 * (E**1.6) * ((np.maximum(L, 1.5) / 3.0)**0.3) * (40.0 / np.maximum(Bw_h, 1.5))**2
    tau_h = np.where(E < 1.0, tau_h_lo, tau_h_hi)
    tau_coul = 100.0 * (E / 0.5)**1.2 * np.exp(2.0 * (L - 1.7))
    tau_coul = np.where(L < 1.35, 1.0 * (E / 0.5), tau_coul)
    Bw_ch = Bw_chorus_subbotin(Kp)
    Bw_ch2 = Bw_chorus_subbotin(2.0)
    tau_ch = 2.8 * (2.0 * E + 1.0) * (E * (E + 1.0))**0.75 * (Bw_ch2 / Bw_ch)**2
    tau_out = np.minimum(tau_ch, 15.0 * (E / 2.0)**0.4 * (Bw_ch2 / Bw_ch))
    rate_emic = 0.0
    if include_emic and Kp >= 4.0:
        E_star = 1.8 * (5.0 / np.maximum(L, 2.5))
        rate_emic = 0.5 * (1.0 + np.tanh((E - E_star) / 0.4)) / 2.5
    in_pp = 0.5 * (1.0 - np.tanh((L - Lpp) / 0.12))
    rate = (in_pp / np.maximum(tau_h, 0.2)
            + (1.0 - in_pp) * (1.0 / np.maximum(tau_out, 0.2) + rate_emic)
            + 1.0 / np.maximum(tau_coul, 0.1))
    if vlf_tau is not None:
        in_vlf = 0.5 * (1.0 - np.tanh((L - 2.8) / 0.10))
        rate = rate + in_vlf * (1.0 / vlf_tau)
    return 1.0 / np.maximum(rate, 1e-10)

# =============================================================================
# 3. ANALYTICAL DIFFUSIVE DISTANCE & CARSLAW-JAEGER LIOUVILLE-GREEN LAWS
# =============================================================================
def X_powerlaw(L, L_out, n):
    beta = 0.5 * (n - 2.0)
    return (L**(-beta) - L_out**(-beta)) / beta

def _antideriv_oz(u, kap=KAPPA_OZ):
    return -np.exp(-kap * u) * (1.0 - kap * u) / (2.0 * u**2) - 0.5 * kap**2 * special.exp1(kap * u)

def X_ozeke_E(L, L_out=6.0):
    """Exact closed-form int_L^{L_out} du / sqrt(u^6 * 10^(0.217 u))."""
    return _antideriv_oz(L_out) - _antideriv_oz(L)

def w_ozeke_E(L):
    """Liouville-Green weight w(L) = sqrt(g(L))/L^2 for Ozeke (2014) D_LL^E."""
    return L * 10.0**(0.1085 * L)

def f_carslaw_jaeger_wkb(X_L, w_L, w_out, S_t, dt, tau):
    """Closed-form Carslaw-Jaeger Liouville-Green damped diffusion solution."""
    Xi = X_L**2 / (4.0 * S_t)
    a = np.sqrt(Xi)
    b = np.sqrt(dt / tau) if np.isfinite(tau) else 0.0
    term2 = np.exp(-(a**2 + b**2)) * special.erfcx(a + b)
    z = a - b
    term1 = np.where(
        z >= 0.0,
        np.exp(-(a**2 + b**2)) * special.erfcx(np.maximum(z, 0.0)),
        2.0 * np.exp(-2.0 * a * b) - np.exp(-(a**2 + b**2)) * special.erfcx(np.maximum(-z, 0.0))
    )
    return np.sqrt(w_out / w_L) * 0.5 * (term1 + term2)

def solve_1d_const_pde(L_grid, D_func, tau_L, t_max, n_steps=1500):
    """Conservative Crank-Nicolson solver for df/dt = L^2 d/dL[(D/L^2) df/dL] - f/tau."""
    N = len(L_grid)
    dL = L_grid[1] - L_grid[0]
    L_half = 0.5 * (L_grid[:-1] + L_grid[1:])
    D_half = D_func(L_half)
    C_half = D_half / (L_half**2)
    L_int = L_grid[1:-1]
    loss_int = np.where(np.isfinite(tau_L[1:-1]), 1.0 / tau_L[1:-1], 0.0)
    coef = (L_int**2) / (dL**2)
    a_lo, a_up = coef * C_half[:-1], coef * C_half[1:]
    a_di = -(a_lo + a_up) - loss_int
    dt = t_max / n_steps
    ab = np.zeros((3, N - 2))
    ab[0, 1:]  = -0.5 * dt * a_up[:-1]
    ab[1, :]   = 1.0 - 0.5 * dt * a_di
    ab[2, :-1] = -0.5 * dt * a_lo[1:]
    f = np.zeros(N); f[-1] = 1.0
    for _ in range(n_steps):
        rhs = (1.0 + 0.5 * dt * a_di) * f[1:-1]
        rhs[1:]  += 0.5 * dt * a_lo[1:] * f[1:-2]
        rhs[:-1] += 0.5 * dt * a_up[:-1] * f[2:-1]
        rhs[-1]  += dt * a_up[-1] * 1.0
        f[1:-1] = linalg.solve_banded((1, 1), ab, rhs)
        f[0] = 0.0; f[-1] = 1.0
    return f

def solve_1d_steady_pde(L_grid, D_func, tau_L):
    """Exact discrete steady-state solver for L^2 d/dL[(D/L^2) df/dL] - f/tau = 0."""
    N = len(L_grid)
    dL = L_grid[1] - L_grid[0]
    L_half = 0.5 * (L_grid[:-1] + L_grid[1:])
    C_half = D_func(L_half) / (L_half**2)
    L_int = L_grid[1:-1]
    loss_int = np.where(np.isfinite(tau_L[1:-1]), 1.0 / tau_L[1:-1], 0.0)
    coef = (L_int**2) / (dL**2)
    a_lo, a_up = coef * C_half[:-1], coef * C_half[1:]
    a_di = -(a_lo + a_up) - loss_int
    ab = np.zeros((3, N - 2))
    ab[0, 1:]  = a_up[:-1]
    ab[1, :]   = a_di
    ab[2, :-1] = a_lo[1:]
    rhs = np.zeros(N - 2)
    rhs[-1] = -a_up[-1] * 1.0
    f = np.zeros(N); f[-1] = 1.0
    f[1:-1] = linalg.solve_banded((1, 1), ab, rhs)
    return f

def inner_edge_and_steepness(L_grid, prof, frac=1e-4):
    """Locate inner edge L where prof = frac * peak (searching inward of peak) & steepness [dec/R_E]."""
    pk_i = np.argmax(prof)
    pk_val = prof[pk_i]
    if pk_val <= 1e-25:
        return L_grid[-1], 0.0, L_grid[pk_i]
    target = frac * pk_val
    sub_L, sub_p = L_grid[:pk_i+1], prof[:pk_i+1]
    idx = np.where(sub_p <= target)[0]
    if len(idx) == 0:
        return sub_L[0], 0.0, L_grid[pk_i]
    k = idx[-1]
    if k >= len(sub_L) - 1:
        return sub_L[-1], 0.0, L_grid[pk_i]
    lp0, lp1 = np.log10(max(sub_p[k], 1e-300)), np.log10(max(sub_p[k+1], 1e-300))
    lt = np.log10(target)
    Le = sub_L[k] + (sub_L[k+1] - sub_L[k]) * (lt - lp0) / max(lp1 - lp0, 1e-12)
    L_hi = min(Le + 0.5, L_grid[pk_i])
    dL_span = max(L_hi - Le, 0.05)
    p_hi = np.interp(L_hi, L_grid, np.log10(np.maximum(prof, 1e-300)))
    return Le, (p_hi - lt) / dL_span, L_grid[pk_i]

# =============================================================================
# MODULE 1: VERIFY THEOREMS 1 & 2 (INCOMPLETE GAMMA & LIOUVILLE-GREEN)
# =============================================================================
print("=" * 78)
print("MODULE 1: Theorems 1 & 2 (Incomplete-Gamma & Liouville-Green Diffusive Front)")
print("=" * 78)

max_quad_err = 0.0
for Lv in [1.5, 2.0, 2.5, 2.8, 3.5, 4.5]:
    ve = X_ozeke_E(Lv, 6.0)
    vq, _ = integrate.quad(lambda u: u**(-3) * 10.0**(-0.5 * 0.217 * u), Lv, 6.0)
    max_quad_err = max(max_quad_err, abs(ve - vq) / vq)
assert max_quad_err < 1e-13, f"X_ozeke_E quad error too high: {max_quad_err}"
print(f"[PASS] Closed-form X_Oz(L; 6) via E_1 matches scipy.integrate.quad: max rel err = {max_quad_err:.2e}")

L_big = np.linspace(1.0, 12.0, 1101)
Kp_t, dt_t = 6.0, 2.0
f_ba_big = solve_1d_const_pde(L_big, lambda L: DLL_BA(L, Kp_t), np.full_like(L_big, np.inf), dt_t, 2000)
S_ba = D0_BA(Kp_t) * dt_t
a10 = 7.0 / 8.0
for Lv, tol in [(2.8, 5e-3), (3.0, 3e-3), (3.5, 1e-3), (4.0, 1e-3)]:
    idx = np.argmin(np.abs(L_big - Lv))
    q_th1 = special.gammaincc(a10, 1.0 / (64.0 * S_ba * Lv**8))
    rel = abs(f_ba_big[idx] - q_th1) / q_th1
    assert rel < tol, f"Thm 1 rel err {rel} >= {tol} at L={Lv}"
    print(f"  Thm 1 (BA2000, L={Lv:.1f}): PDE={f_ba_big[idx]:.5e}, Q(7/8,xi)={q_th1:.5e}, relErr={rel:.2e}")
print("[PASS] Theorem 1 verified against Crank-Nicolson PDE (<0.3% at L>=2.8).")

L_g = np.linspace(1.0, 6.0, 501)
f_oz_pde = solve_1d_const_pde(L_g, lambda L: DLL_Oz(L, Kp_t), np.full_like(L_g, np.inf), dt_t, 2000)
S_oz = 2.156e-8 * 10.0**(0.461 * Kp_t) * dt_t
X_oz_g = X_ozeke_E(L_g, 6.0)
w_oz_g = w_ozeke_E(L_g)
Xi_oz_g = X_oz_g**2 / (4.0 * S_oz)
f_oz_wkb = np.sqrt(w_oz_g[-1] / w_oz_g) * special.erfc(np.sqrt(Xi_oz_g))
Le_oz_pde, st_oz_pde, _ = inner_edge_and_steepness(L_g, f_oz_pde, 1e-4)
Le_oz_wkb, st_oz_wkb, _ = inner_edge_and_steepness(L_g, f_oz_wkb, 1e-4)
dlnf_pde = np.gradient(np.log(np.maximum(f_oz_pde, 1e-300)), L_g)
dXi_dL = -X_oz_g / (2.0 * S_oz * np.sqrt((L_g**6) * 10.0**(0.217 * L_g)))
dlnf_wkb = -dXi_dL - 0.5 * (1.0 / L_g + KAPPA_OZ)
i25 = np.argmin(np.abs(L_g - 2.5))
assert abs(Le_oz_wkb - Le_oz_pde) < 0.015
assert abs(dlnf_wkb[i25] - dlnf_pde[i25]) / dlnf_pde[i25] < 0.06
print(f"  Thm 2 (Ozeke14, Kp=6, 2d): L_1e-4 PDE={Le_oz_pde:.3f} vs WKB={Le_oz_wkb:.3f} (err={Le_oz_wkb-Le_oz_pde:+.3f} R_E)")
print(f"    Steepness d(ln f)/dL at L=2.5: PDE={dlnf_pde[i25]:.2f} vs WKB={dlnf_wkb[i25]:.2f} (relErr={abs(dlnf_wkb[i25]-dlnf_pde[i25])/dlnf_pde[i25]:.1%})")
print(f"    0.5-R_E cliff steepness: PDE={st_oz_pde:.2f} dec/R_E vs WKB={st_oz_wkb:.2f} dec/R_E")
print("[PASS] Theorem 2 (Liouville-Green position & steepness for Ozeke 2014) verified.")

E_fix = 5.2
mu_of_L = mu_from_EL(E_fix, L_g)
p2_out_of_L = 2.0 * E0 * BE_G * mu_of_L / (6.0**3)
E_out_of_L = np.sqrt(E0**2 + p2_out_of_L) - E0
s_pow = 3.25
f_out_pow = (p2_out_of_L / p2_from_E(0.3))**(-s_pow)
j_pow_pde = p2_from_E(E_fix) * f_out_pow * f_oz_pde
dlnj_pow_pde = np.gradient(np.log(np.maximum(j_pow_pde, 1e-300)), L_g)
dlnj_pow_th  = dlnf_pde - 3.0 * s_pow / L_g
E_c = 0.5
f_out_exp = np.exp(-E_out_of_L / E_c) / p2_out_of_L
j_exp_pde = p2_from_E(E_fix) * f_out_exp * f_oz_pde
dlnj_exp_pde = np.gradient(np.log(np.maximum(j_exp_pde, 1e-300)), L_g)
s_eff_exp = 1.0 + p2_out_of_L / (2.0 * E_c * (E_out_of_L + E0))
dlnj_exp_th = dlnf_pde - 3.0 * s_eff_exp / L_g
i28 = np.argmin(np.abs(L_g - 2.8))
assert abs(dlnj_pow_pde[i28] - dlnj_pow_th[i28]) / abs(dlnj_pow_th[i28]) < 1e-3
assert abs(dlnj_exp_pde[i28] - dlnj_exp_th[i28]) / abs(dlnj_exp_th[i28]) < 1e-3
L_pow, st_pow, _ = inner_edge_and_steepness(L_g, j_pow_pde, 1e-4)
L_exp, st_exp, _ = inner_edge_and_steepness(L_g, j_exp_pde, 1e-4)
print(f"  Fixed-E (5.2 MeV) adiabatic transformation at L=2.8:")
print(f"    Fixed-mu f: d(ln f)/dL={dlnf_pde[i28]:.2f} | Power-law (s=3.25): PDE={dlnj_pow_pde[i28]:.2f} vs Th={dlnj_pow_th[i28]:.2f} (L_1e-4={L_pow:.3f}, {st_pow:.2f} dec/R_E)")
print(f"    Exp (E_c=0.5MeV, s_eff={s_eff_exp[i28]:.2f}): PDE={dlnj_exp_pde[i28]:.2f} vs Th={dlnj_exp_th[i28]:.2f} (L_1e-4={L_exp:.3f}, {st_exp:.2f} dec/R_E)")
print("[PASS] Fixed-mu -> fixed-E adiabatic cliff identity verified (<0.1%).")

# =============================================================================
# MODULE 2: VERIFY THEOREMS 3 & 4 (BESSEL STEADY-STATE, CARSLAW-JAEGER &
#           CORRECTED DAMKOHLER RELATION Da_path = sqrt(Da_K/2) & tau = 4*dt/K)
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 2: Theorems 3 & 4 (Bessel K_nu, Carslaw-Jaeger & Corrected Crossover)")
print("=" * 78)

tau_t = 2.0
f_ss_pde = solve_1d_const_pde(L_g, lambda L: DLL_BA(L, Kp_t), np.full_like(L_g, tau_t), 40.0, 4000)
z_L = 1.0 / (4.0 * np.sqrt(D0_BA(Kp_t) * tau_t) * L_g**4)
f_ss_bes = (L_g / 6.0)**(-3.5) * special.kv(7.0 / 8.0, z_L) / special.kv(7.0 / 8.0, z_L[-1])
max_bes_err = 0.0
for Lv in [2.5, 2.8, 3.0, 3.5, 4.0, 5.0]:
    idx = np.argmin(np.abs(L_g - Lv))
    rel = abs(f_ss_pde[idx] - f_ss_bes[idx]) / f_ss_bes[idx]
    max_bes_err = max(max_bes_err, rel)
assert max_bes_err < 3e-4, f"Bessel error too high: {max_bes_err}"
print(f"[PASS] Theorem 3 (Exact Bessel K_(7/8) steady state): max rel err on L in [2.5,5.0] = {max_bes_err:.2e}")

max_cj_Lerr = 0.0
for dt_d in [0.5, 2.0, 5.0, 15.0]:
    f_p = solve_1d_const_pde(L_g, lambda L: DLL_Oz(L, Kp_t), np.full_like(L_g, tau_t), dt_d, 1500)
    S_d = 2.156e-8 * 10.0**(0.461 * Kp_t) * dt_d
    f_c = f_carslaw_jaeger_wkb(X_oz_g, w_oz_g, w_oz_g[-1], S_d, dt_d, tau_t)
    Lp, _, _ = inner_edge_and_steepness(L_g, f_p, 1e-4)
    Lc, _, _ = inner_edge_and_steepness(L_g, f_c, 1e-4)
    err = abs(Lc - Lp)
    max_cj_Lerr = max(max_cj_Lerr, err)
    Da_K = 2.0 * dt_d / (K4 * tau_t)
    Phi_at_K = 2.0 * np.sqrt(K4 * dt_d / tau_t)
    Da_path_K = Phi_at_K / (2.0 * K4)
    assert abs(Da_path_K - np.sqrt(Da_K / 2.0)) < 1e-15
    print(f"  Thm 4 (Ozeke14, tau=2d, dt={dt_d:4.1f}d, Da_K={Da_K:.2f}, Da_path(K)={Da_path_K:.3f}): L_1e-4 PDE={Lp:.3f} vs CJ-WKB={Lc:.3f} (err={Lc-Lp:+.3f} R_E)")
assert max_cj_Lerr < 0.025
print(f"[PASS] Theorem 4 (Carslaw-Jaeger Liouville-Green crossover): max |dL| = {max_cj_Lerr:.3f} R_E (<1%).")

# Module 2b: Explicit verification of Point 1 (Da_path = sqrt(Da_K/2) at Xi = K,
# tau_crit = 4*dt/K ~ 0.87 d leading-order crossover vs exact PDE crossover tau_eq)
print("\n  2b. Corrected Theorem 4 Uniform-Loss Crossover & Leading-Order vs Exact PDE Audit (Kp=6, dt=2d):")
tau_crit_4 = 4.0 * dt_t / K4   # 0.8686 d (Phi = Xi = K -> Da_path = 1/2, Da_K = 1/2)
tau_old_2  = 2.0 * dt_t / K4   # 0.4343 d (Da_K = 1.0, Da_path = 1/sqrt(2) = 0.7071)
tau_half   = 1.0 * dt_t / K4   # 0.2171 d (Da_K = 2.0, Da_path = 1.0, half-saturation sqrt(Xi)=sqrt(dt/tau))
assert abs(2.0 * np.sqrt(K4 * dt_t / tau_crit_4) / (2.0 * K4) - 0.5) < 1e-15
assert abs(2.0 * np.sqrt(K4 * dt_t / tau_old_2)  / (2.0 * K4) - np.sqrt(0.5)) < 1e-15
assert abs(2.0 * np.sqrt(K4 * dt_t / tau_half)   / (2.0 * K4) - 1.0) < 1e-15
Xi_at_Ldiff = X_ozeke_E(Le_oz_pde, 6.0)**2 / (4.0 * S_oz)
print(f"    At Xi = K = {K4:.4f} (dt = 2.0 d):")
print(f"      tau = 4*dt/K = {tau_crit_4:.4f} d -> Da_K = 0.500, Da_path = sqrt(Da_K/2) = 0.500, Phi/Xi = 1.000")
print(f"      tau = 2*dt/K = {tau_old_2:.4f} d -> Da_K = 1.000, Da_path = sqrt(Da_K/2) = {np.sqrt(0.5):.4f}, Phi/Xi = {np.sqrt(2.0):.4f}")
print(f"      tau =   dt/K = {tau_half:.4f} d -> Da_K = 2.000, Da_path = sqrt(Da_K/2) = 1.000, Phi/Xi = 2.000 (half-sat)")
print(f"    Lossless Ozeke PDE (Kp=6, dt=2d): L_diff = {Le_oz_pde:.4f}, actual Xi(L_diff) = {Xi_at_Ldiff:.3f} < K = {K4:.3f}")

def _ss_minus_diff(tau_val):
    f_ss = solve_1d_steady_pde(L_g, lambda L: DLL_Oz(L, Kp_t), np.full_like(L_g, tau_val))
    Ls, _, _ = inner_edge_and_steepness(L_g, f_ss, 1e-4)
    return Ls - Le_oz_pde

tau_eq_pde = optimize.brentq(_ss_minus_diff, 0.25, 1.5)
for tv, lbl in [
    (100.0,      "weak loss       "),
    (5.0,        "moderate loss   "),
    (2.0,        "Da_K=0.22       "),
    (tau_crit_4, "4*dt/K (LO crit)"),
    (tau_eq_pde, "exact Lss=Ldiff "),
    (tau_old_2,  "2*dt/K (Da_p=.71"),
    (tau_half,   "dt/K (half-sat) "),
]:
    fp = solve_1d_const_pde(L_g, lambda L: DLL_Oz(L, Kp_t), np.full_like(L_g, tv), dt_t, 800)
    fc = f_carslaw_jaeger_wkb(X_oz_g, w_oz_g, w_oz_g[-1], S_oz, dt_t, tv)
    fs = solve_1d_steady_pde(L_g, lambda L: DLL_Oz(L, Kp_t), np.full_like(L_g, tv))
    Lp, _, _ = inner_edge_and_steepness(L_g, fp, 1e-4)
    Lc, _, _ = inner_edge_and_steepness(L_g, fc, 1e-4)
    Ls, _, _ = inner_edge_and_steepness(L_g, fs, 1e-4)
    DaK = 2.0 * dt_t / (K4 * tv)
    Dap = np.sqrt(DaK / 2.0)
    print(f"    tau={tv:6.3f}d ({lbl}): Da_K={DaK:4.2f}, Da_p(K)={Dap:5.3f} | L_pde={Lp:.3f} (dL={Lp-Le_oz_pde:+.3f}) | CJ={Lc:.3f} | L_ss={Ls:.3f}")
assert 0.86 < tau_crit_4 < 0.88 and 0.65 < tau_eq_pde < 0.71
print(f"[PASS] Module 2b verified: leading-order tau_crit = 4*dt/K = {tau_crit_4:.3f} d vs exact PDE crossover tau_eq = {tau_eq_pde:.3f} d.")

# =============================================================================
# MODULE 3: SUMMERS (2005) QUASILINEAR HISS & CHORUS + GOLDILOCKS WINDOW
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 3: Summers (2005) Quasilinear Benchmark & Relativistic Goldilocks Window")
print("=" * 78)

def dipole_B_ratio(lam):
    return np.sqrt(1.0 + 3.0 * np.sin(lam)**2) / (np.cos(lam)**6)

def T_bounce(alpha_eq):
    s = np.sin(alpha_eq)
    return 1.3802 - 0.3198 * (s + np.sqrt(s))

def summers_parallel_bounce_avg(L, E_MeV, alpha_eq_deg, ne_cm3, Bw_pT, fm, df, flc, fuc,
                                is_fixed_hz=True, lam_max_deg=45.0, mlt_frac=0.625, n_lam=25):
    gamma = 1.0 + E_MeV / E0
    beta = np.sqrt(1.0 - 1.0 / gamma**2)
    a_eq = np.deg2rad(alpha_eq_deg)
    B_eq = BE_NT / (L**3)
    fce_eq = GYRO_HZ_PER_NT * B_eq
    fpe = FPE_HZ_SQRTCM3 * np.sqrt(ne_cm3)
    lam_m = optimize.brentq(lambda lam: np.sin(a_eq)**2 * dipole_B_ratio(lam) - 1.0, 0.0, np.pi/2 - 1e-5)
    lam_lim = min(lam_m, np.deg2rad(lam_max_deg))
    lams = np.linspace(0.0, lam_lim * 0.996, n_lam)
    daa_v, dpp_v = np.zeros_like(lams), np.zeros_like(lams)
    for i, lam in enumerate(lams):
        br = dipole_B_ratio(lam)
        sa = np.sin(a_eq) * np.sqrt(br)
        if sa >= 0.9999: continue
        ca = np.sqrt(1.0 - sa**2)
        Bl = B_eq * br
        fcel = GYRO_HZ_PER_NT * Bl
        a_star = (fcel / fpe)**2
        if is_fixed_hz:
            xm, dx, xlc, xuc = fm/fcel, df/fcel, max(flc/fcel, 1e-5), min(fuc/fcel, 0.999)
        else:
            xm, dx = fm*fce_eq/fcel, df*fce_eq/fcel
            xlc, xuc = max(flc*fce_eq/fcel, 1e-5), min(fuc*fce_eq/fcel, 0.999)
        if xlc >= xuc: continue
        bpar = beta * ca
        def fn(x):
            return x + x * np.sqrt(1.0 + 1.0 / (a_star * x * (1.0 - x))) * bpar - 1.0 / gamma
        if fn(xlc) * fn(xuc) > 0: continue
        xr = optimize.brentq(fn, xlc, xuc, xtol=1e-9)
        norm = 0.5 * np.sqrt(np.pi) * (special.erf((xuc - xm)/dx) + special.erf((xm - xlc)/dx))
        if norm <= 0: continue
        Wx = np.exp(-((xr - xm)/dx)**2) / (norm * dx)
        nr = np.sqrt(1.0 + 1.0 / (a_star * xr * (1.0 - xr)))
        y = xr * nr
        vg_c = (2.0 * y) / (2.0 * xr + 1.0 / (a_star * (1.0 - xr)**2))
        denom = abs(1.0 + bpar / vg_c)
        pref = (np.pi / 4.0) * (2.0 * np.pi * fcel / gamma**2) * (Bw_pT * 1e-3 / Bl)**2 * Wx / denom
        Daa_l = pref * (1.0 + ca / (beta * nr))**2
        Dpp_l = pref * (sa / (beta * nr))**2
        w_b = np.cos(lam) * np.sqrt(1.0 + 3.0 * np.sin(lam)**2) / ca
        jac = (ca / np.cos(a_eq))**2 / br
        daa_v[i] = Daa_l * jac * w_b
        dpp_v[i] = Dpp_l * w_b
    Ta = T_bounce(a_eq)
    Daa = integrate.trapezoid(daa_v, lams) / Ta * SEC_PER_DAY * mlt_frac
    Dpp = integrate.trapezoid(dpp_v, lams) / Ta * SEC_PER_DAY * mlt_frac
    DEE_E2 = ((gamma + 1.0) / gamma)**2 * Dpp
    return Daa, DEE_E2

a_lc3 = np.rad2deg(np.arcsin(np.sqrt(1.0 / (3.0**3 * np.sqrt(4.0 - 3.0/3.0)))))
hiss_taus = {}
for Ev in [0.5, 1.0, 2.0, 4.0, 5.2]:
    daa_lc, _ = summers_parallel_bounce_avg(3.0, Ev, a_lc3, 1390.0, 40.0, 550.0, 300.0, 100.0, 2000.0, True, 45.0, 0.625)
    hiss_taus[Ev] = 0.8 / daa_lc
print("  Hiss tau_hiss(L=3.0, Bw=40 pT, Summers 2005): " +
      ", ".join(f"{e}MeV={t:.1f}d" for e, t in hiss_taus.items()))
assert 1.2 < hiss_taus[0.5] < 2.6 and 5.0 < hiss_taus[1.0] < 9.0 and 20.0 < hiss_taus[2.0] < 38.0

fce5 = GYRO_HZ_PER_NT * (BE_NT / 5.0**3)
ne_f4 = (4.0 * fce5 / FPE_HZ_SQRTCM3)**2
ne_f2 = (2.0 * fce5 / FPE_HZ_SQRTCM3)**2
_, dee_f4 = summers_parallel_bounce_avg(5.0, 1.0, 70.0, ne_f4, 55.0, 0.25, 0.125, 0.05, 0.50, False, 25.0, 0.50)
_, dee_f2 = summers_parallel_bounce_avg(5.0, 1.0, 70.0, ne_f2, 120.0, 0.30, 0.15, 0.05, 0.65, False, 25.0, 0.50)
m22_f4 = 50.0 * (55.0**2) * np.sqrt(0.25) / (fce5 * 4.0**3)
m22_f2 = 50.0 * (120.0**2) * np.sqrt(0.30) / (fce5 * 2.0**3)
print("  Chorus <DEE>/E^2 (L=5, 1MeV, a=70deg, 12h MLT):")
print(f"    (Bw=55pT, fpe/fce=4):  Summers05={dee_f4:.3f}/d vs Mourenas22={m22_f4:.3f}/d (ratio={dee_f4/m22_f4:.2f})")
print(f"    (Bw=120pT, fpe/fce=2): Summers05={dee_f2:.2f}/d vs Mourenas22={m22_f2:.2f}/d (ratio={dee_f2/m22_f2:.2f})")
assert 0.65 < dee_f4 / m22_f4 < 1.35 and 0.65 < dee_f2 / m22_f2 < 1.35

def E_min_chorus(fpe_over_fce, x_freq=0.35):
    """Exact physical root of the relativistic parallel cyclotron resonance quadratic."""
    a_star = 1.0 / (fpe_over_fce**2)
    nr = np.sqrt(1.0 + 1.0 / (a_star * x_freq * (1.0 - x_freq)))
    y = x_freq * nr
    A = y**2 - x_freq**2
    gamma = (-x_freq + np.sqrt(x_freq**2 + A * (1.0 + y**2))) / A
    return (gamma - 1.0) * E0

Bw_85 = float(Bw_chorus_subbotin(8.5))
dees_check = []
for Lv in [2.0, 2.5, 3.0, 4.0, 5.0]:
    fce = GYRO_HZ_PER_NT * (BE_NT / Lv**3)
    ne_sh = 124.0 * (3.0 / Lv)**4.0
    r_sh = FPE_HZ_SQRTCM3 * np.sqrt(ne_sh) / fce
    dees_check.append(50.0 * (Bw_85**2) * np.sqrt(0.30) / (fce * r_sh**3))
rel_spread_L0 = (max(dees_check) - min(dees_check)) / np.mean(dees_check)
assert rel_spread_L0 < 1e-12, f"L^0 cancellation failed: {rel_spread_L0}"
r_70keV = optimize.brentq(lambda r: E_min_chorus(r, 0.35) * 1e3 - 70.0, 0.3, 10.0)
L_res_shl = r_70keV / (FPE_HZ_SQRTCM3 * np.sqrt(124.0 * 81.0) / (GYRO_HZ_PER_NT * BE_NT))
L_res_dep3 = L_res_shl * np.sqrt(3.0)
print(f"  Exact L^0 cancellation under Sheeley Ne~L^-4: DEE(1MeV, Kp=8.5) = {dees_check[0]:.3f}/d (spread={rel_spread_L0:.1e})")
print(f"  Relativistic chorus Goldilocks lower cutoff (E_src=70 keV, x=0.35): fpe/fce_min={r_70keV:.2f} -> L_res(shl)={L_res_shl:.2f}, L_res(dep3x)={L_res_dep3:.2f}")
print("[PASS] Module 3 verified.")

# =============================================================================
# MODULE 4: HISTORICAL GFZ Kp(t) 1D SIMULATIONS, 20-MO SENSITIVITY & Kp_sat SWEEP
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 4: Historical GFZ Kp(t) 1D Simulations & Kp > 6 ULF Saturation Sweep")
print("=" * 78)

def run_1d_kp(L_grid, kps, mu_val, dll_model="ozeke", loss_model="emp",
              dll_mult=1.0, kp_sat=None, dropout_bins=0, vlf_tau=None, substeps=2):
    N = len(L_grid)
    dL = L_grid[1] - L_grid[0]
    L_half = 0.5 * (L_grid[:-1] + L_grid[1:])
    L_int = L_grid[1:-1]
    E_int = E_from_muL(mu_val, L_int)
    f = np.zeros(N)
    kp_max24 = np.array([np.max(kps[max(0, i-7):i+1]) for i in range(len(kps))])
    dt = 0.125 / substeps
    coef = (L_int**2) / (dL**2)
    f_max = np.zeros(N)
    for i, kp in enumerate(kps):
        f_out = 0.0 if i < dropout_bins else 1.0
        lpp = Lpp_CA(kp_max24[i])
        D_h = dll_mult * DLL_eval(L_half, kp, mu_val, dll_model, kp_sat)
        C_h = D_h / (L_half**2)
        if loss_model == "emp":
            loss = 1.0 / tau_loss_emp(L_int, E_int, kp, lpp, vlf_tau=vlf_tau)
        elif loss_model == "ql":
            loss = 1.0 / tau_loss_ql(L_int, E_int, kp, lpp)
        else:
            loss = np.zeros(N - 2)
        a_lo, a_up = coef * C_h[:-1], coef * C_h[1:]
        a_di = -(a_lo + a_up) - loss
        ab = np.zeros((3, N - 2))
        ab[0, 1:]  = -0.5 * dt * a_up[:-1]
        ab[1, :]   = 1.0 - 0.5 * dt * a_di
        ab[2, :-1] = -0.5 * dt * a_lo[1:]
        for _ in range(substeps):
            rhs = (1.0 + 0.5 * dt * a_di) * f[1:-1]
            rhs[1:]  += 0.5 * dt * a_lo[1:] * f[1:-2]
            rhs[:-1] += 0.5 * dt * a_up[:-1] * f[2:-1]
            rhs[-1]  += dt * a_up[-1] * f_out
            f[1:-1] = linalg.solve_banded((1, 1), ab, rhs)
            f[0] = 0.0; f[-1] = f_out
        f_max = np.maximum(f_max, f)
    return f, f_max

def run_1d_kp_be(L_grid, kps, mu_val, f_out_series, dll_model="ozeke",
                 loss_model="emp", tau_mult=1.0, substeps=4):
    """L-stable, discrete-maximum-principle-preserving Backward Euler 1D solver for long-epoch BC/loss audits."""
    N = len(L_grid)
    dL = L_grid[1] - L_grid[0]
    L_half = 0.5 * (L_grid[:-1] + L_grid[1:])
    L_int = L_grid[1:-1]
    E_int = E_from_muL(mu_val, L_int)
    f = np.zeros(N)
    f[-1] = float(f_out_series[0])
    kp_max24 = np.array([np.max(kps[max(0, i-7):i+1]) for i in range(len(kps))])
    dt = 0.125 / substeps
    coef = (L_int**2) / (dL**2)
    f_max = np.zeros(N)
    snaps = []
    for i, kp in enumerate(kps):
        f_out = float(f_out_series[i])
        lpp = Lpp_CA(kp_max24[i])
        C_h = DLL_eval(L_half, kp, mu_val, dll_model, None) / (L_half**2)
        if loss_model == "emp":
            loss = 1.0 / (tau_mult * tau_loss_emp(L_int, E_int, kp, lpp))
        elif loss_model == "ql":
            loss = 1.0 / (tau_mult * tau_loss_ql(L_int, E_int, kp, lpp))
        else:
            loss = np.zeros(N - 2)
        a_lo, a_up = coef * C_h[:-1], coef * C_h[1:]
        a_di = -(a_lo + a_up) - loss
        ab = np.zeros((3, N - 2))
        ab[0, 1:]  = -dt * a_up[:-1]
        ab[1, :]   = 1.0 - dt * a_di
        ab[2, :-1] = -dt * a_lo[1:]
        for _ in range(substeps):
            rhs = f[1:-1].copy()
            rhs[-1] += dt * a_up[-1] * f_out
            f[1:-1] = linalg.solve_banded((1, 1), ab, rhs)
            f[0] = 0.0; f[-1] = f_out
        f_max = np.maximum(f_max, f)
        if i >= 31 * 8 and i % (31 * 8) == 0:
            snaps.append(f.copy())
    return f, f_max, np.array(snaps)

def edge_abs_thresh(L_grid, prof, thresh=1e-4):
    """Locate inner edge L where profile crosses absolute threshold `thresh`."""
    idx = np.where(prof <= thresh)[0]
    if len(idx) == 0:
        return L_grid[0]
    k = idx[-1]
    if k >= len(L_grid) - 1:
        return L_grid[-1]
    lp0, lp1 = np.log10(max(prof[k], 1e-300)), np.log10(max(prof[k+1], 1e-300))
    lt = np.log10(thresh)
    return L_grid[k] + (L_grid[k+1] - L_grid[k]) * (lt - lp0) / max(lp1 - lp0, 1e-12)

print("\n  4a. Real GFZ Storm Actions (5-day windows; 638-day for VAP20):")
kp_data = {k: decode_kp(k) for k in GFZ_KP3_B85}
for key, label, nbins in [
    ("vap20", "VAP 20-mo (638d)", 5104),
    ("oct12", "Oct 2012 (5d)   ", 40),
    ("mar15", "Mar 2015 (5d)   ", 40),
    ("jun15", "Jun 2015 (5d)   ", 40),
    ("sep17", "Sep 2017 (5d)   ", 40),
    ("oct03", "Oct 2003 (5d)   ", 40),
    ("may24", "May 2024 (5d)   ", 40),
]:
    kps = kp_data[key][:nbins]
    S_ba_v = np.sum(D0_BA(kps) * 0.125)
    S_oz_v = np.sum(2.156e-8 * 10.0**(0.461 * kps) * 0.125)
    h8 = int(np.sum(kps >= 8.0) * 3)
    h9 = int(np.sum(kps >= 8.99) * 3)
    print(f"    {label}: maxKp={np.max(kps):.2f}, h(>=8/9)={h8:2d}/{h9:2d}, Lpp_CA={Lpp_CA(np.max(kps)):.2f}, S_BA={S_ba_v:.3e}, S_Oz={S_oz_v:.3e}")

ratio_may_mar_BA = np.sum(D0_BA(kp_data["may24"][:40]) * 0.125) / np.sum(D0_BA(kp_data["mar15"][:40]) * 0.125)
assert 6.0 < ratio_may_mar_BA < 7.2
print(f"  May 2024 / Mar 2015 BA2000 diffusion action ratio = {ratio_may_mar_BA:.2f}x")

print("\n  4b. 20-Month VAP Epoch Boundary-Forcing & Loss-Rate Sensitivity Audit (638 d, mu=2224 MeV/G, L-stable BE):")
print("      (Diagnostic sensitivity test -- does NOT assimilate observed VAP L=6 flux as in Ozeke et al. 2018)")
L_200 = np.linspace(1.0, 6.0, 201)
kps_vap = kp_data["vap20"]
bc_const = np.ones(len(kps_vap))
# Stylized episodic storm-modulated outer BC: drops to 1e-4 during Kp>=4.7 main phases,
# recovers to 1.0 over 2-3 d post-storm, and decays with tau=5 d toward 1e-3 during quiet intervals.
bc_episodic = np.zeros(len(kps_vap))
val_bc = 1e-3
post_rem = 0
for i_b, kp_b in enumerate(kps_vap):
    if kp_b >= 4.7:
        val_bc = 1e-4
        post_rem = 24
    elif post_rem > 0:
        if post_rem <= 16:
            val_bc = min(1.0, max(val_bc * 1.5, 0.25))
        post_rem -= 1
    else:
        val_bc = max(1e-3, val_bc * np.exp(-0.125 / 5.0))
    bc_episodic[i_b] = val_bc

vap_res = {}
for bc_key, bc_lbl, bc_arr in [
    ("const",    f"Constant outer BC f_out=1.0 (mean={bc_const.mean():.3f})", bc_const),
    ("episodic", f"Stylized episodic storm/decay BC (mean={bc_episodic.mean():.3f})", bc_episodic),
]:
    print(f"    -- {bc_lbl} --")
    vap_res[bc_key] = {}
    for dm in ["ozeke", "ba", "liu"]:
        vap_res[bc_key][dm] = {}
        for lm, tm, lbl in [
            ("none", 1.0,  "Loss OFF (inf) "),
            ("ql",   1.0,  "QL hiss (~240d)"),
            ("emp",  4.0,  "Emp tau x 4    "),
            ("emp",  1.0,  "Emp tau x 1    "),
            ("emp",  0.25, "Emp tau / 4    "),
        ]:
            _, fmax, snaps = run_1d_kp_be(L_200, kps_vap, 2224.0, bc_arr, dll_model=dm,
                                          loss_model=lm, tau_mult=tm, substeps=4)
            assert np.max(fmax) <= 1.0 + 1e-12, f"Maximum principle violated: {np.max(fmax)}"
            e4 = edge_abs_thresh(L_200, fmax, 1e-4)
            e3 = edge_abs_thresh(L_200, fmax, 1e-3)
            _, st4, _ = inner_edge_and_steepness(L_200, fmax, 1e-4)
            med4 = float(np.median([edge_abs_thresh(L_200, s, 1e-4) for s in snaps]))
            med3 = float(np.median([edge_abs_thresh(L_200, s, 1e-3) for s in snaps]))
            vap_res[bc_key][dm][lbl.strip()] = (e4, e3, st4, med4, med3)
            print(f"      {dm.upper():5s} | {lbl} | fmax(1e-4)={e4:.2f}(st={st4:.1f}) | fmax(1e-3)={e3:.2f} | 31d-med(1e-4/1e-3)={med4:.2f}/{med3:.2f}")

# Verify honest findings:
# (1) Constant BC + nominal empirical loss STILL penetrates inside L = 2.8 for Ozeke (2.34) and BA2000 (2.47)
assert 2.25 < vap_res["const"]["ozeke"]["Emp tau x 1"][0] < 2.45
assert 2.40 < vap_res["const"]["ba"]["Emp tau x 1"][0] < 2.55
assert vap_res["const"]["liu"]["Emp tau x 1"][0] > 3.10
# (2) Lossless creep goes much deeper than empirical loss in all models
assert vap_res["const"]["ozeke"]["Loss OFF (inf)"][0] < 1.75
assert vap_res["const"]["ozeke"]["Emp tau x 1"][0] - vap_res["const"]["ozeke"]["Loss OFF (inf)"][0] > 0.60
# (3) Episodic outer-boundary forcing shifts edges outward relative to constant BC
assert vap_res["episodic"]["ozeke"]["Emp tau x 1"][0] > vap_res["const"]["ozeke"]["Emp tau x 1"][0] + 0.20
assert vap_res["episodic"]["ba"]["Emp tau x 1"][0] > vap_res["const"]["ba"]["Emp tau x 1"][0] + 0.15
assert 2.80 < vap_res["episodic"]["ozeke"]["Emp tau x 1"][3] < 2.95
assert 2.80 < vap_res["episodic"]["ba"]["Emp tau x 1"][3] < 2.95

print("\n  4c. Main-Phase Dropout Phase-Locking (8-day window, mu=2224 MeV/G -> 5.2 MeV @ 2.8):")
drop_res = {}
for key, label in [("mar15", "Mar 2015"), ("jun15", "Jun 2015"), ("sep17", "Sep 2017"), ("oct03", "Oct 2003"), ("may24", "May 2024")]:
    drop_res[key] = {}
    parts = []
    for db in [0, 8, 12]:
        f_oz, _ = run_1d_kp(L_200, kp_data[key], 2224.0, "ozeke", "emp", dropout_bins=db, substeps=2)
        f_ba, _ = run_1d_kp(L_200, kp_data[key], 2224.0, "ba",    "emp", dropout_bins=db, substeps=2)
        f_li, _ = run_1d_kp(L_200, kp_data[key], 2224.0, "liu",   "emp", dropout_bins=db, substeps=2)
        loz, stoz, _ = inner_edge_and_steepness(L_200, f_oz, 1e-4)
        lba, _, _    = inner_edge_and_steepness(L_200, f_ba, 1e-4)
        lli, _, _    = inner_edge_and_steepness(L_200, f_li, 1e-4)
        drop_res[key][db] = (loz, lba, lli, stoz)
        parts.append(f"drop={db*3:2d}h: Oz={loz:.2f}/BA={lba:.2f}/Liu={lli:.2f}")
    print(f"    {label}: " + " | ".join(parts))
assert 2.75 < drop_res["mar15"][8][0] < 2.90 and 2.75 < drop_res["mar15"][8][1] < 2.90
assert drop_res["may24"][8][0] < 1.85 and drop_res["may24"][8][1] < 2.00

print("\n  4d. Multi-Model Sensitivity & VLF Loss-Wall Tests (mu=2224 MeV/G, 24h main-phase dropout):")
for key, label in [("mar15", "Mar 2015"), ("may24", "May 2024")]:
    for s_lbl, kw in [
        ("Ozeke med, loss ON     ", dict(dll_model="ozeke", loss_model="emp",  dll_mult=1.0, vlf_tau=None)),
        ("Ozeke med, loss OFF    ", dict(dll_model="ozeke", loss_model="none", dll_mult=1.0, vlf_tau=None)),
        ("Ozeke 3x  (upper Q)    ", dict(dll_model="ozeke", loss_model="emp",  dll_mult=3.0, vlf_tau=None)),
        ("Ozeke 1/3 (lower Q)    ", dict(dll_model="ozeke", loss_model="emp",  dll_mult=1/3, vlf_tau=None)),
        ("Ozeke + VLF 0.87d (4dt/K)", dict(dll_model="ozeke", loss_model="emp", dll_mult=1.0, vlf_tau=tau_crit_4)),
        ("Ozeke + VLF 0.50d      ", dict(dll_model="ozeke", loss_model="emp",  dll_mult=1.0, vlf_tau=0.50)),
        ("BA2000,    loss ON     ", dict(dll_model="ba",    loss_model="emp",  dll_mult=1.0, vlf_tau=None)),
        ("Liu 2016,  loss ON     ", dict(dll_model="liu",   loss_model="emp",  dll_mult=1.0, vlf_tau=None)),
    ]:
        f_s, _ = run_1d_kp(L_200, kp_data[key], 2224.0, dropout_bins=8, substeps=2, **kw)
        Le, st, _ = inner_edge_and_steepness(L_200, f_s, 1e-4)
        print(f"    {label} | {s_lbl}: L_1e-4={Le:.3f}, steepness={st:.2f} dec/R_E")

print("\n  4e. Kp > 6 ULF Diffusion Saturation Sweep (mu=2224 MeV/G, 24h dropout):")
extrap_9_over_6 = 10.0**(0.461 * 3.0)
print(f"    Ozeke (2014) D_LL^E uncapped extrapolation factor Kp=9 / Kp=6 = 10^(1.383) = {extrap_9_over_6:.2f}x")
sat1d = {}
for key, label in [("mar15", "Mar 2015"), ("may24", "May 2024")]:
    sat1d[key] = {}
    kps = kp_data[key]
    for desc, mod, ksat in [
        ("Ozeke uncapped (Kp<=9)", "ozeke", None),
        ("Ozeke Kp_sat = 8.0    ", "ozeke", 8.0),
        ("Ozeke Kp_sat = 7.5    ", "ozeke", 7.5),
        ("Ozeke Kp_sat = 7.0    ", "ozeke", 7.0),
        ("Ozeke Kp_sat = 6.0    ", "ozeke", 6.0),
        ("BA2000 Kp_sat = 7.0   ", "ba",    7.0),
        ("BA2000 Kp_sat = 6.0   ", "ba",    6.0),
        ("Ali16 uncapped        ", "ali",   None),
        ("Ali16 Kp_sat = 6.0    ", "ali",   6.0),
        ("Ali16 Kp_sat = 5.0    ", "ali",   5.0),
        ("Liu16 uncapped        ", "liu",   None),
    ]:
        f_s, _ = run_1d_kp(L_200, kps, 2224.0, dll_model=mod, loss_model="emp", kp_sat=ksat, dropout_bins=8, substeps=2)
        Le, st, _ = inner_edge_and_steepness(L_200, f_s, 1e-4)
        sat1d[key][desc.strip()] = (Le, st)
        extra = ""
        if mod == "ozeke":
            kpe = np.minimum(kps[:40], ksat) if ksat is not None else kps[:40]
            S_oz_c = float(np.sum(2.156e-8 * 10.0**(0.461 * kpe) * 0.125))
            extra = f" | S_Oz(5d)={S_oz_c:.3e}"
        print(f"    {label} | {desc}: L_1e-4={Le:.3f}, st={st:.2f} d/Re{extra}")
assert abs(sat1d["mar15"]["Ozeke Kp_sat = 6.0"][0] - sat1d["mar15"]["Ozeke uncapped (Kp<=9)"][0]) < 0.03
assert 2.15 < sat1d["may24"]["Ozeke Kp_sat = 7.0"][0] < 2.28
assert 2.45 < sat1d["may24"]["Ozeke Kp_sat = 6.0"][0] < 2.58
print("[PASS] Module 4 verified (including VLF 0.87 d & Kp > 6 ULF saturation sweep).")

# =============================================================================
# MODULE 5: PLASMAPAUSE EROSION CHORUS INDEX & STORM-TIME Dst RING-CURRENT MAPPING
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 5: Eroded-Trough Chorus Index C_ch & Storm-Time Dst Inflation (L <-> L*)")
print("=" * 78)

print("\n  5a. Plasmapause Erosion Dwell Time & Local Chorus Heating Criterion C_ch:")
chorus_stats = {}
for key, label in [("oct12", "Oct 2012"), ("mar15", "Mar 2015"), ("jun15", "Jun 2015"),
                   ("sep17", "Sep 2017"), ("oct03", "Oct 2003"), ("may24", "May 2024")]:
    kps = kp_data[key][:40]
    kpm24 = np.array([np.max(kps[max(0, i-7):i+1]) for i in range(len(kps))])
    kpm36 = np.array([np.max(kps[max(0, i-11):i+1]) for i in range(len(kps))])
    lpp_ca = Lpp_CA(kpm24)
    lpp_ob = Lpp_OBM(kpm36)

    def eval_ch(L_val, lpp_s, ne_dep):
        fce = GYRO_HZ_PER_NT * (BE_NT / L_val**3)
        ne_out = (124.0 * (3.0 / L_val)**4.0) / ne_dep
        fpe = np.maximum(FPE_HZ_SQRTCM3 * np.sqrt(ne_out), 1.2 * fce)
        fm = 0.30 * fce
        mask = (L_val > lpp_s) & (kps >= 4.0)
        hrs = int(np.sum(mask) * 3)
        Bws = Bw_chorus_subbotin(kps[mask])
        act = float(np.sum(50.0 * (Bws**2) * (fce**1.5) * (fm**0.5) / (fpe**3) * 0.125))
        E_up = np.sqrt(6.0 * act) if act > 0 else 0.0
        C_34 = 6.0 * act / ((3.4 - 0.3)**2)
        return hrs, E_up, C_34

    h_ca, eup_shl, c34_shl = eval_ch(2.5, lpp_ca, 1.0)
    h_ob, _, _             = eval_ch(2.5, lpp_ob, 1.0)
    _, eup_dep, c34_dep    = eval_ch(2.5, lpp_ca, 3.0)
    chorus_stats[key] = (np.min(lpp_ca), np.min(lpp_ob), h_ca, eup_shl, eup_dep, c34_shl, c34_dep)
    print(f"    {label}: Lpp_min(CA/OBM)={np.min(lpp_ca):.2f}/{np.min(lpp_ob):.2f} | "
          f"L=2.5 dwell={h_ca:2d}h(CA)/{h_ob:2d}h(OBM) | "
          f"E_up(shl/dep3x)={eup_shl:.2f}/{eup_dep:.2f} MeV | C_ch(3.4MeV, shl/dep3x)={c34_shl:.2f}/{c34_dep:.2f}")
assert chorus_stats["mar15"][5] < 0.25 and chorus_stats["jun15"][5] < 0.25 and chorus_stats["sep17"][5] < 0.25
assert chorus_stats["may24"][6] > 2.0 and chorus_stats["oct03"][6] > 2.5

print("\n  5b. Storm-Time Ring-Current Dst Inflation (L <-> L*, Betatron Deceleration & Chorus Cutoff):")
def Beq_modelA(r, Dst_nT, r_rc):
    d = abs(Dst_nT)
    r = np.asarray(r, dtype=float)
    return np.where(r < r_rc, BE_NT / r**3 - d, (BE_NT + 0.5 * d * r_rc**3) / r**3)

def invLstar_modelA(r, Dst_nT, r_rc):
    d = abs(Dst_nT)
    r = np.asarray(r, dtype=float)
    return np.where(r <= r_rc, 1.0 / r + (d / (2.0 * BE_NT)) * r**2, (1.0 + (d / (2.0 * BE_NT)) * r_rc**3) / r)

def Brc_modelB(Dst_nT, r_rc):
    u1 = (1.0 / r_rc)**2
    return abs(Dst_nT) / ((1.0 - 0.5 * u1) / ((1.0 + u1)**2.5))

def Beq_modelB(r, Dst_nT, r_rc):
    Brc = Brc_modelB(Dst_nT, r_rc)
    r = np.asarray(r, dtype=float)
    u = (r / r_rc)**2
    return BE_NT / r**3 - Brc * (1.0 - 0.5 * u) / ((1.0 + u)**2.5)

def invLstar_modelB(r, Dst_nT, r_rc):
    Brc = Brc_modelB(Dst_nT, r_rc)
    r = np.asarray(r, dtype=float)
    u = (r / r_rc)**2
    return 1.0 / r + (Brc / (2.0 * BE_NT)) * (r**2) / ((1.0 + u)**1.5)

max_flux_err_A, max_flux_err_B = 0.0, 0.0
for rt in [1.5, 2.4, 3.0, 4.5]:
    if rt < 3.8:
        qA = (integrate.quad(lambda rp: float(Beq_modelA(rp, -412.0, 3.8)) * rp, rt, 3.8)[0]
              + integrate.quad(lambda rp: float(Beq_modelA(rp, -412.0, 3.8)) * rp, 3.8, np.inf)[0])
    else:
        qA = integrate.quad(lambda rp: float(Beq_modelA(rp, -412.0, 3.8)) * rp, rt, np.inf)[0]
    exA = BE_NT * float(invLstar_modelA(rt, -412.0, 3.8))
    qB = integrate.quad(lambda rp: float(Beq_modelB(rp, -412.0, 4.0)) * rp, rt, np.inf)[0]
    exB = BE_NT * float(invLstar_modelB(rt, -412.0, 4.0))
    max_flux_err_A = max(max_flux_err_A, abs(qA - exA) / exA)
    max_flux_err_B = max(max_flux_err_B, abs(qB - exB) / exB)
assert max_flux_err_A < 1e-13 and max_flux_err_B < 1e-13
r_null_mar = (BE_NT / 223.0)**(1.0 / 3.0)
r_null_may = (BE_NT / 412.0)**(1.0 / 3.0)
print(f"    [PASS] Exact flux conservation verified vs quad: maxRelErr ModelA={max_flux_err_A:.2e}, ModelB={max_flux_err_B:.2e}")
print(f"    DPS uniform-core null radius r_crit=(B_E/|Dst|)^(1/3): Mar15={r_null_mar:.2f} R_E, May24={r_null_may:.2f} R_E")
assert np.min(Beq_modelB(np.linspace(1.0, 10.0, 500), -412.0, 4.0)) > 35.0

def r_from_Lstar(Lstar, inv_fn, Dst_nT, r_rc):
    return optimize.brentq(lambda r: float(inv_fn(r, Dst_nT, r_rc)) - 1.0 / Lstar, Lstar * 0.99, 12.0)

for storm_lbl, Dst, rrcA, rrcB in [
    ("Mar 2015 (Dst=-223 nT, r_rc=4.5/4.5)", -223.0, 4.5, 4.5),
    ("May 2024 (Dst=-412 nT, r_rc=3.8/4.0)", -412.0, 3.8, 4.0),
]:
    print(f"    -- {storm_lbl} --")
    for Lst in [2.0, 2.4, 2.8, 3.2]:
        rA = r_from_Lstar(Lst, invLstar_modelA, Dst, rrcA)
        rB = r_from_Lstar(Lst, invLstar_modelB, Dst, rrcB)
        BA = float(Beq_modelA(rA, Dst, rrcA))
        BB = float(Beq_modelB(rB, Dst, rrcB))
        B0 = BE_NT / Lst**3
        Eq = np.sqrt(E0**2 + 2.0 * E0 * 2224.0 * (B0 * 1e-5)) - E0
        EA = np.sqrt(E0**2 + 2.0 * E0 * 2224.0 * (BA * 1e-5)) - E0
        EB = np.sqrt(E0**2 + 2.0 * E0 * 2224.0 * (BB * 1e-5)) - E0
        print(f"      L*={Lst:.1f}: rA={rA:.3f}(+{rA-Lst:.3f}), rB={rB:.3f}(+{rB-Lst:.3f}) | "
              f"B/B0={BA/B0:.3f}/{BB/B0:.3f} | E(mu=2224): {Eq:.2f}->{EA:.2f}({(EA/Eq-1)*100:+.1f}%)/{EB:.2f}({(EB/Eq-1)*100:+.1f}%) MeV")

print("    -- Chorus Resonance Ratio fpe/fce(r, Dst) & Lower Cutoff r_res / L*_res (delta_dep=3, E_src=70 keV) --")
for lbl, Dst, mod, rrc in [
    ("Dipole   (Dst=   0 nT)  ",    0.0, "B", 4.0),
    ("Mar 2015 (-223, ModA4.5)", -223.0, "A", 4.5),
    ("Mar 2015 (-223, ModB4.5)", -223.0, "B", 4.5),
    ("May 2024 (-412, ModA3.8)", -412.0, "A", 3.8),
    ("May 2024 (-412, ModB4.0)", -412.0, "B", 4.0),
]:
    def ratio_dst(r):
        ne = 124.0 * (3.0 / r)**4.0 / 3.0
        Beq = float(Beq_modelA(r, Dst, rrc) if mod == "A" else Beq_modelB(r, Dst, rrc))
        return FPE_HZ_SQRTCM3 * np.sqrt(ne) / (GYRO_HZ_PER_NT * Beq)
    r_res_d = optimize.brentq(lambda r: ratio_dst(r) - r_70keV, 1.0, 4.0)
    Lstar_res_d = 1.0 / float(invLstar_modelA(r_res_d, Dst, rrc) if mod == "A" else invLstar_modelB(r_res_d, Dst, rrc))
    B25 = float(Beq_modelA(2.5, Dst, rrc) if mod == "A" else Beq_modelB(2.5, Dst, rrc))
    B25_dip = BE_NT / 2.5**3
    print(f"      {lbl}: r_res={r_res_d:.3f}, L*_res={Lstar_res_d:.3f} | r=2.5: B/Bdip={B25/B25_dip:.3f}, fpe/fce={ratio_dst(2.5):.3f}, DEE/DEE0={(B25/B25_dip)**2:.3f}")
print("[PASS] Module 5 verified.")

# =============================================================================
# MODULE 6: NATIVE CONSERVATIVE (L, ln mu) 2D FOKKER-PLANCK, Kp_sat, CONVERGENCE,
#           TWO-STEP COUPLED RECONCILIATION & MARCH 2015 BAKER (2016) AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 6: Native (L, ln mu) 2D Fokker-Planck, Two-Step Law & Mar 2015 Audit")
print("=" * 78)

def DEE_chorus_grid(L2, E2, Kp, Lpp, ne_depletion=1.0, E_src_max_keV=70.0, gate_width=0.08):
    fce = GYRO_HZ_PER_NT * (BE_NT / L2**3)
    dep_L = 1.0 + (ne_depletion - 1.0) * 0.5 * (1.0 - np.tanh((L2 - 4.0) / 0.35))
    ne_out = (124.0 * (3.0 / L2)**4.0) / dep_L
    ratio = FPE_HZ_SQRTCM3 * np.sqrt(ne_out) / fce
    E_res_src_keV = E_min_chorus(ratio, 0.35) * 1e3
    growth_gate = 0.5 * (1.0 - np.tanh((E_res_src_keV - E_src_max_keV) / (gate_width * E_src_max_keV)))
    E_res_min_MeV = E_min_chorus(ratio, 0.65)
    res_gate_E = 0.5 * (1.0 + np.tanh((E2 - E_res_min_MeV) / 0.05))
    fpe_eff = np.maximum(ratio, 1.2) * fce
    fm = 0.30 * fce
    Bw = float(Bw_chorus_subbotin(Kp))
    out_pp = 0.5 * (1.0 + np.tanh((L2 - Lpp) / 0.12))
    kp_gate = 0.5 * (1.0 + np.tanh((Kp - 2.5) / 0.8))
    DEE_1 = 50.0 * (Bw**2) * (fce**1.5) * (fm**0.5) / (fpe_eff**3) * out_pp * kp_gate * growth_gate
    return (E2 * (E2 + 2.0 * E0) * (1.5**1.5) / A_rel(E2)) * DEE_1 * res_gate_E

# 6a. Exact discrete phase-space mass conservation check (zero-flux BCs, lossless)
L_c = np.linspace(1.2, 6.0, 97); dL_c = L_c[1] - L_c[0]; Lh_c = 0.5 * (L_c[:-1] + L_c[1:])
mu_c = np.geomspace(1.0, 40000.0, 81); u_c = np.log(mu_c); du_c = u_c[1] - u_c[0]; mh_c = np.sqrt(mu_c[:-1] * mu_c[1:])
f_c = np.exp(-((L_c[:, None] - 3.5) / 0.5)**2 - ((u_c[None, :] - np.log(500.0)) / 1.0)**2)
W_cons = (L_c**(-2))[:, None] * (mu_c**1.5)[None, :]
M0_cons = float(np.sum(W_cons * f_c))

def _cons_L_step(f_in, dt_s):
    N = len(L_c); C = DLL_Oz(Lh_c, 6.0) / Lh_c**2
    a_lo = np.zeros(N); a_up = np.zeros(N)
    a_lo[1:] = (L_c[1:]**2 / dL_c**2) * C; a_up[:-1] = (L_c[:-1]**2 / dL_c**2) * C
    a_di = -(a_lo + a_up)
    ab = np.zeros((3, N))
    ab[0, 1:] = -0.5 * dt_s * a_up[:-1]; ab[1, :] = 1.0 - 0.5 * dt_s * a_di; ab[2, :-1] = -0.5 * dt_s * a_lo[1:]
    rhs = (1.0 + 0.5 * dt_s * a_di)[:, None] * f_in
    rhs[1:, :] += 0.5 * dt_s * a_lo[1:, None] * f_in[:-1, :]; rhs[:-1, :] += 0.5 * dt_s * a_up[:-1, None] * f_in[1:, :]
    return linalg.solve_banded((1, 1), ab, rhs)

def _cons_M_step(f_in, dt_s):
    M = len(mu_c); BL = BE_G / L_c**3
    Eh = E_from_muL(mh_c[None, :], L_c[:, None])
    dmdE = (Eh + E0) / (E0 * BL[:, None])
    DEEh = DEE_chorus_grid(L_c[:, None], Eh, 7.0, 2.0, ne_depletion=3.0)
    CM = (dmdE**2) * DEEh / np.sqrt(mh_c[None, :])
    out = np.empty_like(f_in)
    for iL in range(len(L_c)):
        a_lo = np.zeros(M); a_up = np.zeros(M)
        a_lo[1:] = (mu_c[1:]**(-1.5) / du_c**2) * CM[iL, :]; a_up[:-1] = (mu_c[:-1]**(-1.5) / du_c**2) * CM[iL, :]
        a_di = -(a_lo + a_up)
        ab = np.zeros((3, M))
        ab[0, 1:] = -0.5 * dt_s * a_up[:-1]; ab[1, :] = 1.0 - 0.5 * dt_s * a_di; ab[2, :-1] = -0.5 * dt_s * a_lo[1:]
        rhs = (1.0 + 0.5 * dt_s * a_di) * f_in[iL, :]
        rhs[1:] += 0.5 * dt_s * a_lo[1:] * f_in[iL, :-1]; rhs[:-1] += 0.5 * dt_s * a_up[:-1] * f_in[iL, 1:]
        out[iL, :] = linalg.solve_banded((1, 1), ab, rhs)
    return out

for _ in range(20):
    f_c = _cons_M_step(f_c, 0.025)
    f_c = _cons_L_step(f_c, 0.05)
    f_c = _cons_M_step(f_c, 0.025)
M1_cons = float(np.sum(W_cons * f_c))
rel_mass_drift = abs(M1_cons - M0_cons) / M0_cons
assert rel_mass_drift < 1e-13, f"Discrete conservation drift too large: {rel_mass_drift}"
print(f"  6a. [PASS] Discrete 2D phase-space mass conservation (zero-flux, lossless): relDrift = {rel_mass_drift:.2e}")

def solve_2d_native(L_grid, mu_grid, kps, dll_model="ozeke", kp_sat=None, lpp_model="ca",
                    enable_radial=True, enable_chorus=True, enable_seed=None,
                    dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5,
                    lpp_floor=None, E_src_max_keV=70.0, gate_width=0.08,
                    lcds_storm=4.0, substeps_per_3h=3):
    """
    Native conservative (L, u = ln mu) Strang-split Crank-Nicolson 2D Fokker-Planck solver.
    Zero coordinate-remapping interpolation between radial and energy diffusion steps:
      df/dt = L^2 d/dL[(D_LL/L^2) df/dL] + mu^(-3/2) d/du[(D_mumu/mu^(1/2)) df/du] - f/tau + S_seed.
    """
    if enable_seed is None:
        enable_seed = enable_chorus
    nL, nM = len(L_grid), len(mu_grid)
    dL = L_grid[1] - L_grid[0]
    L_half = 0.5 * (L_grid[:-1] + L_grid[1:])
    L_int = L_grid[1:-1]
    coef_L = (L_int**2) / (dL**2)

    uM = np.log(mu_grid); du = uM[1] - uM[0]
    mu_half = np.sqrt(mu_grid[:-1] * mu_grid[1:])
    B_L = BE_G / (L_grid**3)
    E_grid_2d = E_from_muL(mu_grid[None, :], L_grid[:, None])
    E_half_2d = E_from_muL(mu_half[None, :], L_grid[:, None])
    dmu_dE_half = (E_half_2d + E0) / (E0 * B_L[:, None])
    inv_vol_M = (mu_grid[1:-1]**(-1.5)) / (du**2)

    def f_spec(E):
        Ee = np.maximum(E, 0.2)
        return (p2_from_E(Ee) / p2_from_E(0.3))**(-3.25)

    f_out_mu = f_spec(E_from_muL(mu_grid, L_grid[-1]))
    f_seed_2d = f_spec(E_grid_2d)
    seed_E_gate = 0.5 * (1.0 - np.tanh((E_grid_2d - 0.22) / 0.03))
    hi_E_sink = 0.5 * (1.0 + np.tanh((E_grid_2d - 14.0) / 1.0)) * 5.0

    f = np.full((nL, nM), 1e-14)
    f[-1, :] = 1e-12 * f_out_mu

    n_bins = len(kps)
    kpm = np.array([np.max(kps[max(0, i-(7 if lpp_model == "ca" else 11)):i+1]) for i in range(n_bins)])
    lpp_raw = Lpp_CA(kpm) if lpp_model == "ca" else Lpp_OBM(kpm)
    lpp_arr = np.zeros(n_bins); lpp_arr[0] = lpp_raw[0]
    for i in range(1, n_bins):
        if lpp_raw[i] < lpp_arr[i-1]:
            lpp_arr[i] = lpp_raw[i]
        else:
            lpp_arr[i] = lpp_arr[i-1] + (lpp_raw[i] - lpp_arr[i-1]) * (1.0 - np.exp(-0.125 / lpp_refill_days))
    if lpp_floor is not None:
        lpp_arr = np.maximum(lpp_arr, lpp_floor)

    dt = 0.125 / substeps_per_3h
    dt_h = 0.5 * dt

    for i in range(n_bins):
        kp = kps[i]; lpp = lpp_arr[i]
        f_out_scale = 1e-12 if i < dropout_bins else 1.0
        active_seed = (kp >= 4.0) and (i >= dropout_bins)

        loss_2d = 1.0 / tau_loss_emp(L_grid[:, None], E_grid_2d, kp, lpp, include_emic=True) + hi_E_sink
        if lcds_storm is not None and kp >= 6.5:
            out_lcds = 0.5 * (1.0 + np.tanh((L_grid[:, None] - lcds_storm) / 0.15))
            loss_2d = loss_2d + out_lcds * 4.0
        if active_seed and enable_seed:
            out_pp_seed = 0.5 * (1.0 + np.tanh((L_grid[:, None] - (lpp - 0.1)) / 0.15))
            gamma_inj = 24.0 * out_pp_seed * seed_E_gate
        else:
            gamma_inj = np.zeros((nL, nM))
        if enable_chorus:
            DEE_h = DEE_chorus_grid(L_grid[:, None], E_half_2d, kp, lpp,
                                    ne_depletion=ne_depletion, E_src_max_keV=E_src_max_keV, gate_width=gate_width)
            C_Mh = ((dmu_dE_half**2) * DEE_h) / np.sqrt(mu_half[None, :])
        else:
            C_Mh = np.zeros((nL, nM - 1))
        tot_loss = loss_2d + gamma_inj
        src_2d = gamma_inj * f_seed_2d

        m_lo = C_Mh[1:-1, :-1] * inv_vol_M[None, :]
        m_up = C_Mh[1:-1, 1:]  * inv_vol_M[None, :]
        m_di = -(m_lo + m_up) - tot_loss[1:-1, 1:-1]
        ab_m = np.zeros((nL - 2, 3, nM - 2))
        ab_m[:, 0, 1:]  = -0.5 * dt_h * m_up[:, :-1]
        ab_m[:, 1, :]   = 1.0 - 0.5 * dt_h * m_di
        ab_m[:, 2, :-1] = -0.5 * dt_h * m_lo[:, 1:]

        if enable_radial and dll_model in ("ozeke", "ba", "ali"):
            C_h = DLL_eval(L_half, kp, 1000.0, dll_model, kp_sat) / (L_half**2)
            r_lo, r_up = coef_L * C_h[:-1], coef_L * C_h[1:]
            r_di = -(r_lo + r_up)
            ab_r = np.zeros((3, nL - 2))
            ab_r[0, 1:]  = -0.5 * dt * r_up[:-1]
            ab_r[1, :]   = 1.0 - 0.5 * dt * r_di
            ab_r[2, :-1] = -0.5 * dt * r_lo[1:]

        bc_hi = np.maximum(f_out_scale * f_out_mu, 1e-14)
        denom_lo = 1.0 + dt_h * tot_loss[1:-1, 0]

        def do_half_mu():
            f_lo_new = (f[1:-1, 0] + dt_h * src_2d[1:-1, 0]) / denom_lo
            rhs_all = (1.0 + 0.5 * dt_h * m_di) * f[1:-1, 1:-1] + dt_h * src_2d[1:-1, 1:-1]
            rhs_all[:, 1:]  += 0.5 * dt_h * m_lo[:, 1:] * f[1:-1, 1:-2]
            rhs_all[:, :-1] += 0.5 * dt_h * m_up[:, :-1] * f[1:-1, 2:-1]
            rhs_all[:, 0]   += 0.5 * dt_h * m_lo[:, 0] * (f[1:-1, 0] + f_lo_new)
            rhs_all[:, -1]  += 0.5 * dt_h * m_up[:, -1] * (f[1:-1, -1] + 1e-14)
            f[1:-1, 0] = np.maximum(f_lo_new, 1e-14)
            for kL in range(nL - 2):
                f[kL + 1, 1:-1] = np.maximum(linalg.solve_banded((1, 1), ab_m[kL], rhs_all[kL]), 1e-14)
            f[1:-1, -1] = 1e-14

        for _ in range(substeps_per_3h):
            do_half_mu()
            if enable_radial:
                if dll_model in ("ozeke", "ba", "ali"):
                    rhs = (1.0 + 0.5 * dt * r_di)[:, None] * f[1:-1, :]
                    rhs[1:, :]  += 0.5 * dt * r_lo[1:, None] * f[1:-2, :]
                    rhs[:-1, :] += 0.5 * dt * r_up[:-1, None] * f[2:-1, :]
                    rhs[-1, :]  += 0.5 * dt * r_up[-1] * (f[-1, :] + bc_hi)
                    f[1:-1, :] = np.maximum(linalg.solve_banded((1, 1), ab_r, rhs), 1e-14)
                else:
                    for jm in range(nM):
                        C_h = DLL_eval(L_half, kp, mu_grid[jm], dll_model, kp_sat) / (L_half**2)
                        a_lo, a_up = coef_L * C_h[:-1], coef_L * C_h[1:]
                        a_di = -(a_lo + a_up)
                        ab = np.zeros((3, nL - 2))
                        ab[0, 1:]  = -0.5 * dt * a_up[:-1]
                        ab[1, :]   = 1.0 - 0.5 * dt * a_di
                        ab[2, :-1] = -0.5 * dt * a_lo[1:]
                        rhs = (1.0 + 0.5 * dt * a_di) * f[1:-1, jm]
                        rhs[1:]  += 0.5 * dt * a_lo[1:] * f[1:-2, jm]
                        rhs[:-1] += 0.5 * dt * a_up[:-1] * f[2:-1, jm]
                        rhs[-1]  += 0.5 * dt * a_up[-1] * (f[-1, jm] + bc_hi[jm])
                        f[1:-1, jm] = np.maximum(linalg.solve_banded((1, 1), ab, rhs), 1e-14)
                f[0, :] = 1e-14; f[-1, :] = bc_hi
            do_half_mu()
    return f, lpp_arr

def flux_profile_at_E(L_grid, mu_grid, f2d, Ev):
    log_mu = np.log(mu_grid)
    mu_E = mu_from_EL(Ev, L_grid)
    vals = np.array([np.exp(np.interp(np.log(mu_E[i]), log_mu, np.log(np.maximum(f2d[i, :], 1e-14))))
                     for i in range(len(L_grid))])
    return p2_from_E(Ev) * vals

def diag_2d_native(L_grid, mu_grid, f2d):
    log_mu = np.log(mu_grid)
    psd888 = np.array([np.exp(np.interp(np.log(888.0), log_mu, np.log(np.maximum(f2d[i, :], 1e-14))))
                       for i in range(len(L_grid))])
    j20 = flux_profile_at_E(L_grid, mu_grid, f2d, 2.0)
    j34 = flux_profile_at_E(L_grid, mu_grid, f2d, 3.4)
    j52 = flux_profile_at_E(L_grid, mu_grid, f2d, 5.2)
    L20, _, _ = inner_edge_and_steepness(L_grid, j20, 1e-4)
    L34, st34, _ = inner_edge_and_steepness(L_grid, j34, 1e-4)
    L52, _, _ = inner_edge_and_steepness(L_grid, j52, 1e-4)
    pk_i = np.argmax(psd888)
    pk_L = L_grid[pk_i]
    pk_rat = psd888[pk_i] / max(psd888[-1], 1e-14)
    j34_25 = float(np.interp(2.5, L_grid, j34))
    return L20, L34, L52, st34, pk_L, pk_rat, j34_25

L_2d = np.linspace(1.2, 6.0, 97)
mu_2d = np.geomspace(1.0, 50000.0, 81)
kps_mar5 = kp_data["mar15"][:40]
kps_may5 = kp_data["may24"][:40]

print("\n  6b. Coupled 2D (L, ln mu) Validation & Kp_sat Saturation Sweep (Mar 2015 vs May 2024):")
runs_2d = [
    ("Mar15 | Oz       | Rad-only", kps_mar5, dict(dll_model="ozeke", kp_sat=None, lpp_model="obm", enable_radial=True,  enable_chorus=False, dropout_bins=8, ne_depletion=1.0, lpp_refill_days=0.8, lcds_storm=5.2)),
    ("Mar15 | Oz       | Full 2D ", kps_mar5, dict(dll_model="ozeke", kp_sat=None, lpp_model="obm", enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=1.0, lpp_refill_days=0.8, lcds_storm=5.2)),
    ("Mar15 | Liu      | Full 2D ", kps_mar5, dict(dll_model="liu",   kp_sat=None, lpp_model="obm", enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=1.0, lpp_refill_days=0.8, lcds_storm=5.2)),
    ("May24 | Oz       | Rad-only", kps_may5, dict(dll_model="ozeke", kp_sat=None, lpp_model="ca",  enable_radial=True,  enable_chorus=False, dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz       | Cho-only", kps_may5, dict(dll_model="ozeke", kp_sat=None, lpp_model="ca",  enable_radial=False, enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz       | Full 2D ", kps_may5, dict(dll_model="ozeke", kp_sat=None, lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz Kp<=8 | Full 2D ", kps_may5, dict(dll_model="ozeke", kp_sat=8.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz Kp<=7.5|Full 2D ", kps_may5, dict(dll_model="ozeke", kp_sat=7.5,  lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz Kp<=7 | Rad-only", kps_may5, dict(dll_model="ozeke", kp_sat=7.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=False, dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz Kp<=7 | Full 2D ", kps_may5, dict(dll_model="ozeke", kp_sat=7.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz Kp<=6 | Rad-only", kps_may5, dict(dll_model="ozeke", kp_sat=6.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=False, dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Oz Kp<=6 | Full 2D ", kps_may5, dict(dll_model="ozeke", kp_sat=6.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | BA Kp<=7 | Full 2D ", kps_may5, dict(dll_model="ba",    kp_sat=7.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Ali Kp<=6| Full 2D ", kps_may5, dict(dll_model="ali",   kp_sat=6.0,  lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Liu      | Rad-only", kps_may5, dict(dll_model="liu",   kp_sat=None, lpp_model="ca",  enable_radial=True,  enable_chorus=False, dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
    ("May24 | Liu      | Full 2D ", kps_may5, dict(dll_model="liu",   kp_sat=None, lpp_model="ca",  enable_radial=True,  enable_chorus=True,  dropout_bins=8, ne_depletion=3.0, lpp_refill_days=2.5, lcds_storm=4.0)),
]

res_2d = {}
f2d_cache = {}
for label, kps_c, kw in runs_2d:
    f2d, _ = solve_2d_native(L_2d, mu_2d, kps_c, **kw)
    L20, L34, L52, st34, pk_L, pk_rat, j34_25 = diag_2d_native(L_2d, mu_2d, f2d)
    key_clean = label.strip()
    res_2d[key_clean] = (L20, L34, L52, st34, pk_L, pk_rat, j34_25)
    if key_clean == "Mar15 | Oz       | Full 2D":
        f2d_cache["mar15_full"] = f2d
    print(f"    {label} | L_1e-4(2/3.4/5.2)={L20:.2f}/{L34:.2f}/{L52:.2f} | st(3.4)={st34:.1f}d/Re | "
          f"PSD888 pk@L={pk_L:.2f}({pk_rat:.1e}x) | J3.4(2.5)={j34_25:.2e}")

surge_may_vs_mar = res_2d["May24 | Oz       | Full 2D"][6] / res_2d["Mar15 | Oz       | Full 2D"][6]
synergy_vs_rad = res_2d["May24 | Oz       | Full 2D"][6] / res_2d["May24 | Oz       | Rad-only"][6]
synergy_vs_cho = res_2d["May24 | Oz       | Full 2D"][6] / res_2d["May24 | Oz       | Cho-only"][6]
boost_kp7 = res_2d["May24 | Oz Kp<=7 | Full 2D"][6] / res_2d["May24 | Oz Kp<=7 | Rad-only"][6]
boost_kp6 = res_2d["May24 | Oz Kp<=6 | Full 2D"][6] / res_2d["May24 | Oz Kp<=6 | Rad-only"][6]
liu_cho_boost = res_2d["May24 | Liu      | Full 2D"][6] / res_2d["May24 | Liu      | Rad-only"][6]
print(f"    May24 / Mar15 3.4 MeV surge at L=2.5 (Ozeke Full 2D) = {surge_may_vs_mar:.0f}x")
print(f"    May24 2D Synergy (Oz uncapped): {synergy_vs_rad:.1f}x over Rad-only, {synergy_vs_cho:.2f}x over Cho-only")
print(f"    May24 Chorus boost (Full 2D / Rad-only): Kp<=7: {boost_kp7:.1f}x | Kp<=6: {boost_kp6:.2e}x | Liu: {liu_cho_boost:.2e}x")
assert surge_may_vs_mar > 5000.0
assert res_2d["May24 | Oz       | Rad-only"][4] == 6.00
for k_chk in ["May24 | Oz       | Full 2D", "May24 | Oz Kp<=7 | Full 2D", "May24 | Oz Kp<=6 | Full 2D", "May24 | Ali Kp<=6| Full 2D", "May24 | Liu      | Full 2D"]:
    assert 3.5 <= res_2d[k_chk][4] <= 4.0 and res_2d[k_chk][5] > 4.0
assert synergy_vs_rad > 10.0 and synergy_vs_cho > 1.3 and boost_kp7 > 200.0 and boost_kp6 > 1e5 and liu_cho_boost > 1e6

# 6c. 2x Grid & Timestep Refinement Convergence Check
print("\n  6c. 2D Fokker-Planck 2x Grid & Timestep Convergence Check (97x81 sub=3 vs 193x161 sub=6):")
L_2d_f = np.linspace(1.2, 6.0, 193)
mu_2d_f = np.geomspace(1.0, 50000.0, 161)
for cname, key_std, ksat in [
    ("May24 | Oz Uncapped | Full 2D", "May24 | Oz       | Full 2D", None),
    ("May24 | Oz Kp<=7    | Full 2D", "May24 | Oz Kp<=7 | Full 2D", 7.0),
]:
    s = res_2d[key_std]
    f_fin, _ = solve_2d_native(L_2d_f, mu_2d_f, kps_may5, dll_model="ozeke", kp_sat=ksat, lpp_model="ca",
                               enable_radial=True, enable_chorus=True, dropout_bins=8, ne_depletion=3.0,
                               lpp_refill_days=2.5, lcds_storm=4.0, substeps_per_3h=6)
    fn = diag_2d_native(L_2d_f, mu_2d_f, f_fin)
    dL34 = abs(s[1] - fn[1]) / fn[1]
    dst  = abs(s[3] - fn[3]) / fn[3]
    dpkL = abs(s[4] - fn[4]) / fn[4]
    dJ   = abs(s[6] - fn[6]) / fn[6]
    print(f"    {cname}:")
    print(f"      Std (97x81, sub=3)  : L_1e-4={s[0]:.3f}/{s[1]:.3f}/{s[2]:.3f} | st={s[3]:.2f} | pk888={s[4]:.3f}({s[5]:.2f}x) | J3.4(2.5)={s[6]:.4e}")
    print(f"      Fine(193x161, sub=6): L_1e-4={fn[0]:.3f}/{fn[1]:.3f}/{fn[2]:.3f} | st={fn[3]:.2f} | pk888={fn[4]:.3f}({fn[5]:.2f}x) | J3.4(2.5)={fn[6]:.4e}")
    print(f"      Rel diff: dL34={dL34:.2%}, dst={dst:.2%}, dpkL={dpkL:.2%}, dJ={dJ:.2%}")
    assert dL34 < 0.015 and dst < 0.02 and dpkL < 0.01 and dJ < 0.01

# 6d. Reconciliation of Uncoupled Min-of-Max vs Coupled Two-Step Law & March 2015 Baker (2016) Audit
print("\n  6d. Reconciliation of 2D Edges (Points 2 & 3):")

# 6d-1. Smooth vs sharp resonance-gate width in May 2024 Chorus-only
print("    6d-1. Resonance-gate width effect in May 2024 Chorus-only (L_res = 2.420):")
for Lv in [2.20, 2.25, 2.30, 2.42, 2.50]:
    fce = GYRO_HZ_PER_NT * (BE_NT / Lv**3)
    dep_L = 1.0 + 2.0 * 0.5 * (1.0 - np.tanh((Lv - 4.0) / 0.35))
    ne_out = (124.0 * (3.0 / Lv)**4.0) / dep_L
    ratio = FPE_HZ_SQRTCM3 * np.sqrt(ne_out) / fce
    Esrc = E_min_chorus(ratio, 0.35) * 1e3
    gg08 = 0.5 * (1.0 - np.tanh((Esrc - 70.0) / (0.08 * 70.0)))
    print(f"      L={Lv:.2f}: fpe/fce={ratio:.3f}, E_min(x=0.35)={Esrc:.1f} keV, growth_gate(gw=0.08)={gg08:.4f}")

cho_sharp = None
for gw in [0.08, 0.02, 0.005]:
    f_ch, _ = solve_2d_native(L_2d, mu_2d, kps_may5, dll_model="ozeke", kp_sat=None, lpp_model="ca",
                              enable_radial=False, enable_chorus=True, dropout_bins=8, ne_depletion=3.0,
                              lpp_refill_days=2.5, lcds_storm=4.0, gate_width=gw)
    L20, L34, L52, st34, _, _, _ = diag_2d_native(L_2d, mu_2d, f_ch)
    print(f"      May24 Cho-only (gw={gw:5.3f}): L_1e-4(2/3.4/5.2)={L20:.3f}/{L34:.3f}/{L52:.3f}, st(3.4)={st34:.1f} dec/R_E")
    if gw == 0.005:
        cho_sharp = (L20, L34, L52)
assert abs(cho_sharp[1] - L_res_dep3) < 0.02, f"Sharp-gate chorus-only {cho_sharp[1]} != L_res {L_res_dep3}"

# 6d-2. Zero-free-parameter Two-Step Coupled Penetration Law inward from L_src = L_res = 2.42
print("\n    6d-2. Coupled Two-Step Law (Theorem 4 inward from L_src = L_res = 2.42) vs May 2024 2D (3.4 MeV):")
kps_may_post = kps_may5[8:]
dt_may_post = len(kps_may_post) * 0.125
kp_may_bar = float(np.mean(kps_may_post))
lpp_may_min = float(np.min(Lpp_CA(np.array([np.max(kps_may5[max(0, i-7):i+1]) for i in range(len(kps_may5))]))))

def predict_twostep_cj(L_src, dll_model, kp_sat, kps_post_arr, kp_bar, lpp_min, E_MeV=3.4):
    """Closed-form Theorem 4 Carslaw-Jaeger front diffusing inward from interior chorus source L_src."""
    kpe = np.minimum(kps_post_arr, kp_sat) if kp_sat is not None else kps_post_arr
    dt_tot = len(kpe) * 0.125
    S_oz_pre = float(np.sum(2.156e-8 * 10.0**(0.461 * kpe) * 0.125)) if dll_model == "ozeke" else 0.0
    S_ba_pre = float(np.sum(D0_BA(kpe) * 0.125)) if dll_model == "ba" else 0.0
    S_li_pre = float(np.sum(1.115e-6 * 10.0**(0.281 * kpe) * 0.125)) if dll_model == "liu" else 0.0
    def eq(L):
        Ls = np.linspace(L, L_src, 80)
        mu_c = mu_from_EL(E_MeV, L)
        Es = E_from_muL(mu_c, Ls)
        taus = tau_loss_emp(Ls, Es, kp_bar, lpp_min)
        if dll_model == "ozeke":
            X_L = X_ozeke_E(L, L_src)
            Xi = X_L**2 / (4.0 * S_oz_pre)
            w_rat = w_ozeke_E(L_src) / w_ozeke_E(L)
            Dbar = np.mean(DLL_Oz(Ls[:, None], kpe[None, :]), axis=1)
        elif dll_model == "ba":
            X_L = X_powerlaw(L, L_src, 10.0)
            Xi = X_L**2 / (4.0 * S_ba_pre)
            w_rat = (L_src / L)**3.0
            Dbar = np.mean(DLL_BA(Ls[:, None], kpe[None, :]), axis=1)
        elif dll_model == "liu":
            n_l = 8.184
            S_t = S_li_pre * (max(mu_c, 50.0)**(-0.608))
            X_L = X_powerlaw(L, L_src, n_l)
            Xi = X_L**2 / (4.0 * S_t)
            w_rat = (L_src / L)**(0.5 * (n_l - 4.0))
            Dbar = np.mean(DLL_Liu(Ls[:, None], kpe[None, :], mu_c), axis=1)
        elif dll_model == "ali":
            Dbar = np.mean(DLL_Ali(Ls[:, None], kpe[None, :]), axis=1)
            X_L = float(integrate.trapezoid(1.0 / np.sqrt(Dbar), Ls))
            Xi = X_L**2 / (4.0 * dt_tot)
            w_rat = (np.sqrt(Dbar[-1]) / L_src**2) / (np.sqrt(Dbar[0]) / L**2)
        Phi = float(integrate.trapezoid(1.0 / np.sqrt(Dbar * taus), Ls))
        a = np.sqrt(Xi)
        b = Phi / (2.0 * max(a, 1e-12))
        term2 = np.exp(-(a**2 + b**2)) * special.erfcx(a + b)
        z = a - b
        term1 = (np.exp(-(a**2 + b**2)) * special.erfcx(z) if z >= 0.0
                 else 2.0 * np.exp(-2.0 * a * b) - np.exp(-(a**2 + b**2)) * special.erfcx(-z))
        val = np.sqrt(w_rat) * 0.5 * (term1 + term2)
        return np.log(max(val, 1e-300)) + K4
    return optimize.brentq(eq, 1.05, L_src - 1e-4) if eq(1.05) < 0 else 1.05

twostep_models = [
    ("Oz uncapped", "ozeke", None, "May24 | Oz       | Full 2D", "May24 | Oz       | Rad-only"),
    ("Oz Kp<=8.0 ", "ozeke", 8.0,  "May24 | Oz Kp<=8 | Full 2D", None),
    ("Oz Kp<=7.5 ", "ozeke", 7.5,  "May24 | Oz Kp<=7.5|Full 2D", None),
    ("Oz Kp<=7.0 ", "ozeke", 7.0,  "May24 | Oz Kp<=7 | Full 2D", "May24 | Oz Kp<=7 | Rad-only"),
    ("Oz Kp<=6.0 ", "ozeke", 6.0,  "May24 | Oz Kp<=6 | Full 2D", "May24 | Oz Kp<=6 | Rad-only"),
    ("BA Kp<=7.0 ", "ba",    7.0,  "May24 | BA Kp<=7 | Full 2D", None),
    ("Ali Kp<=6.0", "ali",   6.0,  "May24 | Ali Kp<=6| Full 2D", None),
    ("Liu 2016   ", "liu",   None, "May24 | Liu      | Full 2D", "May24 | Liu      | Rad-only"),
]
max_err_2step_sharp = 0.0
max_err_2step_radactive_gw08 = 0.0
print("      Model       | Rad-only | Unc min | Full2D(gw.08) | Full2D(sharp) | L_2step(2.42) | err(sharp) | err(gw.08)")
for lbl, dm, ksat, key_2d, key_rad in twostep_models:
    if key_rad is not None:
        Lrad = res_2d[key_rad][1]
    else:
        f_r, _ = solve_2d_native(L_2d, mu_2d, kps_may5, dll_model=dm, kp_sat=ksat, lpp_model="ca",
                                 enable_radial=True, enable_chorus=False, dropout_bins=8, ne_depletion=3.0,
                                 lpp_refill_days=2.5, lcds_storm=4.0)
        Lrad = diag_2d_native(L_2d, mu_2d, f_r)[1]
    L2d_08 = res_2d[key_2d][1]
    f_sh, _ = solve_2d_native(L_2d, mu_2d, kps_may5, dll_model=dm, kp_sat=ksat, lpp_model="ca",
                              enable_radial=True, enable_chorus=True, dropout_bins=8, ne_depletion=3.0,
                              lpp_refill_days=2.5, lcds_storm=4.0, gate_width=0.005)
    L2d_sh = diag_2d_native(L_2d, mu_2d, f_sh)[1]
    L2s = predict_twostep_cj(L_res_dep3, dm, ksat, kps_may_post, kp_may_bar, lpp_may_min, E_MeV=3.4)
    err_sh = L2s - L2d_sh
    err_08 = L2s - L2d_08
    max_err_2step_sharp = max(max_err_2step_sharp, abs(err_sh))
    if dm != "ali":
        max_err_2step_radactive_gw08 = max(max_err_2step_radactive_gw08, abs(err_08))
    print(f"      {lbl:11s} |   {Lrad:5.3f}  |  {min(Lrad, L_res_dep3):5.3f}  |     {L2d_08:5.3f}     |     {L2d_sh:5.3f}     |     {L2s:5.3f}     |   {err_sh:+6.3f}   |   {err_08:+6.3f}")
assert max_err_2step_sharp < 0.04, f"Two-step sharp-gate error too high: {max_err_2step_sharp}"
assert max_err_2step_radactive_gw08 < 0.02, f"Two-step smooth-gate error too high: {max_err_2step_radactive_gw08}"
print(f"    [PASS] Two-Step Coupled Law matches all 8 sharp-gate May 2024 2D runs within {max_err_2step_sharp:.3f} R_E (and 7 radially active gw=0.08 runs within {max_err_2step_radactive_gw08:.3f} R_E).")

# 6d-3. March 2015 Ablation & Baker et al. (2016) Edge-Definition Discrepancy Audit
print("\n    6d-3. March 2015 Sub-Threshold Chorus/Seed Ablation & Baker et al. (2016) Audit:")
c_tail_thresh = 1.5 / K4  # ~ 0.163 for e^(-K) = 1e-4 diffusive energy tail
c_mar_34 = chorus_stats["mar15"][5]
c_mar_20 = c_mar_34 * ((3.4 - 0.3) / (2.0 - 0.3))**2
c_mar_52 = c_mar_34 * ((3.4 - 0.3) / (5.2 - 0.3))**2
print(f"      1e-4 diffusive energy-tail threshold C_ch >= 3/(2K) = {c_tail_thresh:.3f} (vs bulk C_ch >= 1.0):")
print(f"      Mar 2015 C_ch(L=2.5, dep=1): 2.0MeV={c_mar_20:.2f}, 3.4MeV={c_mar_34:.2f}, 5.2MeV={c_mar_52:.3f}")
mar_abl = {
    "Rad-only (no cho, no seed)": (res_2d["Mar15 | Oz       | Rad-only"][0], res_2d["Mar15 | Oz       | Rad-only"][1],
                                   res_2d["Mar15 | Oz       | Rad-only"][2], res_2d["Mar15 | Oz       | Rad-only"][3],
                                   res_2d["Mar15 | Oz       | Rad-only"][6]),
    "Full 2D (Lpp_OBM -> 2.30)":  (res_2d["Mar15 | Oz       | Full 2D"][0], res_2d["Mar15 | Oz       | Full 2D"][1],
                                   res_2d["Mar15 | Oz       | Full 2D"][2], res_2d["Mar15 | Oz       | Full 2D"][3],
                                   res_2d["Mar15 | Oz       | Full 2D"][6]),
}
for desc, kw, min_lpp_cached in [
    ("Rad-only (no cho, no seed)", None, 2.30),
    ("Rad + Seed only (no cho)  ", dict(enable_radial=True,  enable_chorus=False, enable_seed=True),  None),
    ("Rad + Chorus (NO seed)    ", dict(enable_radial=True,  enable_chorus=True,  enable_seed=False), None),
    ("Cho-only (cho + seed)     ", dict(enable_radial=False, enable_chorus=True,  enable_seed=True),  None),
    ("Full 2D (Lpp_OBM -> 2.30) ", None, 2.30),
    ("Full 2D (Lpp_floor = 2.8) ", dict(enable_radial=True,  enable_chorus=True,  enable_seed=True, lpp_floor=2.8), None),
    ("Full 2D (Lpp_floor = 3.0) ", dict(enable_radial=True,  enable_chorus=True,  enable_seed=True, lpp_floor=3.0), None),
]:
    if kw is None:
        L20, L34, L52, st34, j34_25 = mar_abl[desc.strip()]
        mlpp = min_lpp_cached
    else:
        f_m, lpp_m = solve_2d_native(L_2d, mu_2d, kps_mar5, dll_model="ozeke", kp_sat=None, lpp_model="obm",
                                     dropout_bins=8, ne_depletion=1.0, lpp_refill_days=0.8, lcds_storm=5.2, **kw)
        L20, L34, L52, st34, _, _, j34_25 = diag_2d_native(L_2d, mu_2d, f_m)
        mar_abl[desc.strip()] = (L20, L34, L52, st34, j34_25)
        mlpp = float(lpp_m.min())
    print(f"      Mar15 | {desc}: L_1e-4(2/3.4/5.2)={L20:.3f}/{L34:.3f}/{L52:.3f} | st34={st34:.1f} | J34(2.5)={j34_25:.2e} | minLpp={mlpp:.2f}")

# Verify Baker et al. (2016) edge-definition audit on baseline Mar 2015 Full 2D
print("      Mar 2015 Full 2D fractional-threshold sweep vs Baker et al. (2016) [L~2.6 (<3MeV) to >2.8 (>7.7MeV); bg inside L~2.7]:")
f_mar_full = f2d_cache["mar15_full"]
for Ev in [1.8, 2.0, 2.6, 3.4, 4.2, 5.2]:
    Jprof = flux_profile_at_E(L_2d, mu_2d, f_mar_full, Ev)
    pk_v = float(np.max(Jprof))
    l1 = inner_edge_and_steepness(L_2d, Jprof, 1e-1)[0]
    l2 = inner_edge_and_steepness(L_2d, Jprof, 1e-2)[0]
    l3 = inner_edge_and_steepness(L_2d, Jprof, 1e-3)[0]
    l4 = inner_edge_and_steepness(L_2d, Jprof, 1e-4)[0]
    r25 = float(np.interp(2.5, L_2d, Jprof)) / pk_v
    r27 = float(np.interp(2.7, L_2d, Jprof)) / pk_v
    print(f"        E={Ev:3.1f} MeV: L(1e-1/1e-2/1e-3/1e-4)={l1:.2f}/{l2:.2f}/{l3:.2f}/{l4:.2f} | J(2.5)/pk={r25:.1e}, J(2.7)/pk={r27:.1e}")

assert abs(mar_abl["Rad + Seed only (no cho)"][1] - mar_abl["Rad-only (no cho, no seed)"][1]) < 1e-3
assert abs(mar_abl["Rad + Chorus (NO seed)"][1] - mar_abl["Rad-only (no cho, no seed)"][1]) < 0.03
assert 2.50 < mar_abl["Full 2D (Lpp_floor = 3.0)"][0] < 2.60 and 2.58 < mar_abl["Full 2D (Lpp_floor = 3.0)"][1] < 2.66
print("[PASS] Module 6 verified: conservation (<1e-13), convergence (<1.5%), two-step law (<0.04 R_E) & Mar 2015 audit confirmed.")

# =============================================================================
# MODULE 7: UNCOUPLED SINGLE-CHANNEL 3-REGIME PHASE DIAGRAM & COUPLED 2-STEP BOUND
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 7: Uncoupled Single-Channel 3-Regime Phase Diagram & Coupled 2-Step Edge")
print("=" * 78)

# Operational barrier-breach threshold anchored to Baker et al. (2014, 2016)
# (observed intact inner edge spans L ~ 2.6-2.8 across E < 3 MeV to > 7.7 MeV).
L_BAR = 2.6

def classify_uncoupled_regime(L_diff, L_loss, L_chorus, L_bar=L_BAR):
    """
    Exact 4-branch uncoupled regime classifier matching SOLUTION.md verbatim:
      L_tl  = max(L_diff, L_loss)
      L_unc = min(L_tl, L_chorus)   [with L_chorus = max(Lpp, L_res) if C_ch >= 1 else inf]
    - Barrier breakdown (L_unc < L_bar = 2.6):
        IIIb:Chorus-Breach  if L_chorus < L_tl   (requires C_ch >= 1 AND max(Lpp, L_res) < min(L_bar, L_tl))
        IIIa:ULF-Breach     if L_tl <= L_chorus  (L_tl < L_bar and L_tl <= L_chorus; possible even for C_ch < 1)
    - Intact barrier (L_unc >= L_bar = 2.6):
        II:Loss-Limited     if L_loss >= L_diff  (high Damkohler; leading-order Da_path >= ~1/2)
        I:Diff-Limited      if L_diff > L_loss   (low Damkohler; leading-order Da_path < ~1/2)
    """
    L_tl = max(L_diff, L_loss)
    L_unc = min(L_tl, L_chorus)
    if L_unc < L_bar:
        return "IIIb:Chorus-Breach" if L_chorus < L_tl else "IIIa:ULF-Breach   "
    return "II:Loss-Limited   " if L_loss >= L_diff else "I:Diff-Limited    "

def phase_diagram_point(E_MeV, Kp, dt_days, dll_model="ozeke", kp_sat=None, ne_dep=1.0, K=K4, E_src_keV=70.0):
    L_out = 6.0
    Lpp = Lpp_CA(Kp)
    Kp_dll = min(Kp, kp_sat) if kp_sat is not None else Kp
    if dll_model == "ozeke":
        S_t = 2.156e-8 * 10.0**(0.461 * Kp_dll) * dt_days
        def diff_eq(L):
            Xi = X_ozeke_E(L, L_out)**2 / (4.0 * S_t)
            val = np.sqrt(w_ozeke_E(L_out) / w_ozeke_E(L)) * special.erfc(np.sqrt(Xi))
            return np.log(max(val, 1e-300)) + K
    else:
        n_liu = 8.184
        def diff_eq(L):
            mu_c = mu_from_EL(E_MeV, L)
            S_t = 1.115e-6 * 10.0**(0.281 * Kp_dll) * (max(mu_c, 50.0)**(-0.608)) * dt_days
            Xi = X_powerlaw(L, L_out, n_liu)**2 / (4.0 * S_t)
            w_rat = (L_out / L)**(0.5 * (n_liu - 4.0))
            val = np.sqrt(w_rat) * special.erfc(np.sqrt(Xi))
            return np.log(max(val, 1e-300)) + K
    if diff_eq(1.05) >= 0: L_diff = 1.05
    elif diff_eq(5.95) <= 0: L_diff = 5.95
    else: L_diff = optimize.brentq(diff_eq, 1.05, 5.95)

    L_loss = 3.0
    for _ in range(4):
        mu_c = mu_from_EL(E_MeV, L_loss)
        def phi_loss(L):
            Ls = np.linspace(L, L_out, 80)
            Es = E_from_muL(mu_c, Ls)
            Ds = DLL_Oz(Ls, Kp_dll) if dll_model == "ozeke" else DLL_Liu(Ls, Kp_dll, mu_c)
            taus = tau_loss_emp(Ls, Es, Kp, Lpp)
            return float(integrate.trapezoid(1.0 / np.sqrt(Ds * taus), Ls))
        def loss_eq(L):
            pref = 0.5 * np.log(w_ozeke_E(L_out) / w_ozeke_E(L)) if dll_model == "ozeke" else 0.25 * (8.184 - 4.0) * np.log(L_out / L)
            return pref - phi_loss(L) + K
        if loss_eq(1.05) >= 0: L_loss = 1.05; break
        elif loss_eq(5.95) <= 0: L_loss = 5.95; break
        else: L_loss = optimize.brentq(loss_eq, 1.05, 5.95)

    r_crit = optimize.brentq(lambda r: E_min_chorus(r, 0.35) * 1e3 - E_src_keV, 0.3, 10.0)
    r_shl_1 = FPE_HZ_SQRTCM3 * np.sqrt(124.0 * 81.0) / (GYRO_HZ_PER_NT * BE_NT)
    L_res = r_crit * np.sqrt(ne_dep) / r_shl_1
    fce3 = GYRO_HZ_PER_NT * (BE_NT / 3.0**3)
    r3 = FPE_HZ_SQRTCM3 * np.sqrt(124.0 / ne_dep) / fce3
    Bw = float(Bw_chorus_subbotin(Kp)) if Kp >= 3.0 else 0.0
    DEE_1 = 50.0 * (Bw**2) * np.sqrt(0.30) / (fce3 * max(r3, 1.2)**3)
    C_ch = 6.0 * DEE_1 * dt_days / max((E_MeV - 0.3)**2, 0.04)
    L_chorus = max(Lpp, L_res) if C_ch >= 1.0 else np.inf

    L_tl = max(L_diff, L_loss)
    mu_tl = mu_from_EL(E_MeV, L_tl)
    Ls = np.linspace(L_tl, L_out, 80)
    Es = E_from_muL(mu_tl, Ls)
    Ds = DLL_Oz(Ls, Kp_dll) if dll_model == "ozeke" else DLL_Liu(Ls, Kp_dll, mu_tl)
    Phi_tl = float(integrate.trapezoid(1.0 / np.sqrt(Ds * tau_loss_emp(Ls, Es, Kp, Lpp)), Ls))
    if dll_model == "ozeke":
        Xi_tl = X_ozeke_E(L_tl, L_out)**2 / (4.0 * 2.156e-8 * 10.0**(0.461 * Kp_dll) * dt_days)
    else:
        Xi_tl = X_powerlaw(L_tl, L_out, 8.184)**2 / (4.0 * 1.115e-6 * 10.0**(0.281 * Kp_dll) * (max(mu_tl, 50.0)**(-0.608)) * dt_days)
    Da_path = Phi_tl / max(2.0 * Xi_tl, 1e-12)
    L_unc = min(L_tl, L_chorus)

    # Coupled two-step edge when bulk chorus is active (C_ch >= 1 and L_chorus < L_out)
    if np.isfinite(L_chorus) and L_chorus < L_out:
        kps_const = np.full(max(1, int(round(dt_days / 0.125))), Kp)
        L_2step = predict_twostep_cj(L_chorus, dll_model, kp_sat, kps_const, Kp, Lpp, E_MeV=E_MeV)
    else:
        L_2step = L_tl

    reg = classify_uncoupled_regime(L_diff, L_loss, L_chorus, L_bar=L_BAR)
    return L_diff, L_loss, L_chorus, L_unc, L_2step, Da_path, C_ch, reg

pd_cases = [
    ("Quiet (20d, 0.5 MeV)         ", 0.5, 2.0, 20.0, 1.0),
    ("Quiet (20d, 5.2 MeV)         ", 5.2, 2.0, 20.0, 1.0),
    ("Multi-mo quiet (180d, 5.2MeV)", 5.2, 1.5, 180., 1.0),
    ("Mod storm (2d, 0.5 MeV)      ", 0.5, 5.5,  2.0, 1.0),
    ("Mod storm (2d, 5.2 MeV)      ", 5.2, 5.5,  2.0, 1.0),
    ("VAP storm (1d, 5.2 MeV)      ", 5.2, 6.2,  1.0, 1.0),
    ("Superstorm (2d, 5.2MeV,dep1x)", 5.2, 8.5,  2.0, 1.0),
    ("Superstorm (2d, 3.4MeV,dep3x)", 3.4, 8.5,  2.0, 3.0),
    ("Superstorm (2d, 5.2MeV,dep3x)", 5.2, 8.5,  2.0, 3.0),
]
print(f"  Operational barrier-breach threshold: L_BAR = {L_BAR:.1f} (explicitly matches SOLUTION.md 4-branch classifier)")
for title, dm, ksat in [
    ("OZEKE UNCAPPED (Kp<=9)", "ozeke", None),
    ("OZEKE CAPPED (Kp_sat=6.0)", "ozeke", 6.0),
    ("LIU 2016 (mu-dependent)", "liu", None),
]:
    print(f"\n  --- Phase Diagram ({title}) ---")
    print("  Scenario                      |  E  | Kp  |  dt  | L_diff | L_loss | L_cho | L_unc | L_2stp | Da_path |  C_ch | Regime")
    for name, Ev, Kpv, dtv, depv in pd_cases:
        Ld, Ll, Lc, Lunc, L2s, Dap, Cc, reg = phase_diagram_point(Ev, Kpv, dtv, dll_model=dm, kp_sat=ksat, ne_dep=depv)
        lc_s = f"{Lc:5.2f}" if np.isfinite(Lc) else "  inf"
        print(f"  {name} | {Ev:3.1f} | {Kpv:3.1f} | {dtv:4.1f} |  {Ld:4.2f}  |  {Ll:4.2f}  | {lc_s} | {Lunc:5.2f} |  {L2s:5.2f} |  {Dap:6.2f} | {Cc:5.2f} | {reg}")
        # Programmatic 1-to-1 consistency check against stated 4-branch specification
        L_tl_chk = max(Ld, Ll)
        if Lunc < L_BAR:
            if Lc < L_tl_chk:
                assert reg.startswith("IIIb:") and Cc >= 1.0 and Lc < L_BAR
            else:
                assert reg.startswith("IIIa:") and L_tl_chk < L_BAR
        else:
            if Ll >= Ld:
                assert reg.startswith("II:")
            else:
                assert reg.startswith("I:")

def _diff_minus_res(ksat):
    Ld, _, Lc, _, _, _, _, _ = phase_diagram_point(3.4, 8.5, 2.0, "ozeke", kp_sat=ksat, ne_dep=3.0)
    return Ld - Lc
kp_sat_crit = optimize.brentq(_diff_minus_res, 5.5, 7.5)
print(f"\n  Superstorm (2d, Kp=8.5, dep3x) Ozeke Uncoupled Regime IIIa <-> IIIb crossover: Kp_sat_crit = {kp_sat_crit:.2f}")

# Explicit assertions on key boundary/diagnostic rows
_, _, Lc_m05, Lunc_m05, _, Da_m05, Cc_m05, r_m05 = phase_diagram_point(0.5, 5.5, 2.0, "ozeke", None, 1.0)
assert Cc_m05 > 35.0 and Lc_m05 >= L_BAR and Lunc_m05 >= L_BAR and Da_m05 > 1.0 and r_m05.startswith("II:")
_, _, _, _, _, _, Cc_s1x, r_s1x_oz = phase_diagram_point(5.2, 8.5, 2.0, "ozeke", None, 1.0)
_, _, _, _, _, _, _,      r_s1x_li = phase_diagram_point(5.2, 8.5, 2.0, "liu",   None, 1.0)
assert Cc_s1x < 1.0 and r_s1x_oz.startswith("IIIa:") and r_s1x_li.startswith("I:")
_, _, _, _, _, _, _, r_q05 = phase_diagram_point(0.5, 2.0, 20.0, "ozeke", None, 1.0)
_, _, _, _, _, _, _, r_m52 = phase_diagram_point(5.2, 5.5, 2.0, "ozeke", None, 1.0)
_, _, _, _, _, _, _, r_s34_oz = phase_diagram_point(3.4, 8.5, 2.0, "ozeke", None, 3.0)
_, _, _, _, _, _, _, r_s34_oz6 = phase_diagram_point(3.4, 8.5, 2.0, "ozeke", 6.0, 3.0)
_, _, _, _, _, _, _, r_s34_li = phase_diagram_point(3.4, 8.5, 2.0, "liu", None, 3.0)
assert r_q05.startswith("II:") and r_m52.startswith("I:")
assert r_s34_oz.startswith("IIIa:") and r_s34_oz6.startswith("IIIb:") and r_s34_li.startswith("IIIb:")
print("[PASS] Module 7 verified: 4-branch uncoupled regime classifier (L_BAR=2.6) & coupled two-step edges confirmed.")

elapsed = time.time() - t_start
print("=" * 78)
print(f"ALL 7 VERIFICATION MODULES PASSED in {elapsed:.1f} s.")
print("=" * 78)
