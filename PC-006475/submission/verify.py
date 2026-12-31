#!/usr/bin/env python3
"""
verify.py — 100% self-contained verification script for Physics Commons PC-006475 (PC-6475):
"Origin of excess compactness of low-mass dark matter subhalos inferred from GD-1 stream kinematics"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (zero numba, zero astropy/jax, zero network,
zero external file reads; runnable directly from /tmp).

Reproduces and asserts every numerical claim in SOLUTION.md across 6 modules:
  Module 1: Exact closed-form TNFW(tau=0.6) vs Hernquist profile & c_-2(M_200) mapping,
            2D impulse peak kicks, analytic M^{+1.10} heating scaling, Model II prior floors
            (strict 1-sided [32%, 5%] and central 2-sided [16%, 8%, 2.5%]), and Nibauer+26 Fig. 12
            marginal boundary-clipping proof.
  Module 2: Observational data audit — exact vector-extracted Nibauer+26 Fig. 10 PDF histograms
            and embedded star-by-star DESI DR2 (Jarvis+26, Zenodo 23599156) 545-star [-60,0] catalog
            with 100% velocity-blind 3D astrometric thin/cocoon separation.
  Module 3: Perturbation-method validation & Cartesian linearization breakdown:
            (3A) 3-way single-orbit kick at -4 Gyr (Direct 6D NL vs TrackAdj vs CartLin),
            (3B) 3-way deterministic single 3e8 Msun impacts (off-segment & in-segment),
            (3C) paired 8 Gyr Direct 6D NL vs StreamSculptor CartLin,
            (3D) paired 6-model multi-encounter validation of Module 6's track-projected symplectic
                 adjoint linear superposition against Direct 6D NL on the EXACT SAME encounters.
  Module 4: Direct 6D nonlinear mass-decade heating decomposition ([1e5-1e6]..[1e8-1e9] Msun)
            at A_r = 1.0 (CDM) and A_r = 0.1 (10x compact).
  Module 5: Direct 6D nonlinear Evolved-CDM + Cosmological Growing MW (8, 10, 12 Gyr) +
            LMC/triaxiality + Rare Strong Encounters + exact Direct 6D NL 10-12 Gyr Bayes factors.
  Module 6: Pure-NumPy/SciPy-Sparse track-projected symplectic adjoint linear-superposition
            Bayesian engine — approximate static VLII baseline / diagnostic control (with Fig. 12
            parameter audit, both 1-sided and 2-sided quantile conventions, and #10566 diagnosis)
            + strictly like-for-like Model I, Model II (Evolved-CDM prior AND identical VLII prior),
            and Model II-Free refits across observational datasets D1-D4 with mass-by-mass residual
            discrepancy quantification.
"""
import base64
import os
# Prevent OpenBLAS/OMP multi-thread futex contention on high-core hosts
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import time
import zlib
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.sparse import csr_matrix

# ==============================================================================
# Global Physical Constants & GD-1 Frame (Planck 2018, Gala MilkyWayPotential2022, Koposov+10)
# ==============================================================================
G_KPC_MYR = 4.498502151575286e-12
G_KPC_KMS = 4.3009172706e-6
KMS_TO_KPC_MYR = 1.0 / 977.7922216807891
KPC_MYR_TO_KMS = 977.7922216807891
H0_KMS_KPC = 67.4 / 1000.0
RHO_200 = 200.0 * 3.0 * H0_KMS_KPC**2 / (8.0 * np.pi * G_KPC_KMS)

_ALPHA_GC = np.deg2rad(266.4051)
_DELTA_GC = np.deg2rad(-28.936175)
_D_GC = 8.122
_Z_SUN = 0.0208
_ETA_GC = np.deg2rad(58.5986320306)
_R1 = np.array([[np.cos(_DELTA_GC), 0.0, np.sin(_DELTA_GC)],
                [0.0, 1.0, 0.0],
                [-np.sin(_DELTA_GC), 0.0, np.cos(_DELTA_GC)]])
_R2 = np.array([[np.cos(_ALPHA_GC), np.sin(_ALPHA_GC), 0.0],
                [-np.sin(_ALPHA_GC), np.cos(_ALPHA_GC), 0.0],
                [0.0, 0.0, 1.0]])
_R3 = np.array([[1.0, 0.0, 0.0],
                [0.0, np.cos(_ETA_GC), np.sin(_ETA_GC)],
                [0.0, -np.sin(_ETA_GC), np.cos(_ETA_GC)]])
R_GAL = _R3 @ (_R1 @ _R2)
_TH_SUN = np.arcsin(_Z_SUN / _D_GC)
H_GAL = np.array([[np.cos(_TH_SUN), 0.0, np.sin(_TH_SUN)],
                  [0.0, 1.0, 0.0],
                  [-np.sin(_TH_SUN), 0.0, np.cos(_TH_SUN)]])
M_ICRS2GC = H_GAL @ R_GAL
R_GD1 = np.array([
    [-0.4776303088, -0.1738432154,  0.8611897727],
    [ 0.5108445890, -0.8524449229,  0.1112450420],
    [ 0.7147776536,  0.4930681392,  0.4959603976],
])

# Exact GD-1 progenitor from StreamSculptor (Zenodo 19355442: data/GD1_prog/GD1_progenitor.npy)
# phi1 = -21.00 deg, phi2 = -0.03 deg, d = 8.22 kpc, v_gsr = -93.13 km/s
GD1_PROG_M21 = np.array([
    -11.884314467132922, 1.6121265209422777, 7.149883147073372,
    -19.086396385998487 * 4.7404704635 * KMS_TO_KPC_MYR,
    -46.824424039081734 * 4.7404704635 * KMS_TO_KPC_MYR,
    -22.13835529046558  * 4.7404704635 * KMS_TO_KPC_MYR,
], dtype=np.float64)

# Chen+25 (ApJS 276, 32) particle-spray release distribution
CHEN25_MEAN = np.array([1.6, -30.0, 0.0, 1.0, 20.0, 0.0], dtype=np.float64)
CHEN25_COV = np.array([
    [0.1225, 0.0,   0.0,   0.0,  -4.9,  0.0],
    [0.0,    529.0, 0.0,   0.0,   0.0,  0.0],
    [0.0,    0.0,   144.0, 0.0,   0.0,  0.0],
    [0.0,    0.0,   0.0,   1e-12, 0.0,  0.0],
    [-4.9,   0.0,   0.0,   0.0,   400.0, 0.0],
    [0.0,    0.0,   0.0,   0.0,   0.0,  484.0],
], dtype=np.float64)

# Exact Nibauer+26 (arXiv:2510.02247) Fig. 10 (|dv_r| < 30 km/s) step-function posteriors
# extracted directly from vector PDF (sigma_intrinc_posterior_two_cuts_ip_use.pdf)
NIB26_FIG10_EDGES = [
    np.array([0.0, 0.4978, 0.9955, 1.4932, 1.9909, 2.4886, 2.9863, 3.484, 3.9817, 4.4795, 4.9772, 5.4749, 5.9726, 6.4703, 6.968, 7.4657]),
    np.array([1.6045, 1.9834, 2.3622, 2.7411, 3.12, 3.4989, 3.8777, 4.2566, 4.6355, 5.0144, 5.3933, 5.7721, 6.151, 6.5299, 6.9088, 7.2876]),
    np.array([0.0028, 0.5647, 1.1266, 1.6884, 2.2503, 2.8122, 3.3741, 3.936, 4.4978, 5.0597, 5.6216, 6.1835, 6.7454, 7.3072, 7.8691, 8.431]),
]
NIB26_FIG10_HEIGHTS = [
    np.array([0.29669, 0.30942, 0.29267, 0.29535, 0.27593, 0.23173, 0.15806, 0.07568, 0.04286, 0.02143, 0.0067, 0.00067, 0.00067, 0.00067, 0.00067]),
    np.array([0.02463, 0.04047, 0.0695, 0.09766, 0.11261, 0.19355, 0.25074, 0.37215, 0.46717, 0.45221, 0.28593, 0.1522, 0.08622, 0.02639, 0.00792]),
    np.array([0.10975, 0.05458, 0.08899, 0.10263, 0.15543, 0.22365, 0.28001, 0.29959, 0.24501, 0.12992, 0.06585, 0.0172, 0.00534, 0.00119, 0.00059]),
]

# Exact Nibauer+26 (arXiv:2510.02247) Fig. 12 (Model_II_corner_ip_use_use.pdf) 12-bin 1D posterior marginals
# on their exact prior ranges: a_1 in [-1, log10(2)], a_2 in [5, 9], alpha_1 in [0, 1], alpha_2 in [0, 1]
NIB26_FIG12_A1_W  = np.array([1.17661, 1.22982, 1.15296, 1.17661, 0.99331, 0.70358, 0.75679, 0.57349, 0.50254, 0.36654, 0.28376, 0.30741])
NIB26_FIG12_A2_W  = np.array([0.17885, 0.16154, 0.14616, 0.17116, 0.20192, 0.21731, 0.22308, 0.26923, 0.30961, 0.33269, 0.39614, 0.39230])
NIB26_FIG12_AL1_W = np.array([1.10769, 1.17692, 0.97692, 0.97692, 0.96153, 1.02307, 0.88461, 1.10769, 0.98461, 1.04615, 0.88461, 0.86923])
NIB26_FIG12_AL2_W = np.array([4.02316, 2.16157, 1.59232, 1.09231, 0.79230, 0.72306, 0.49998, 0.46152, 0.26151, 0.19997, 0.10766, 0.08458])
# Published Nibauer+26 Model II c_-2 lower limits at [1e5, 1e6, 1e7] Msun (text / Fig. 9 SMask)
NIB26_M2_PUB_68 = [422, 190, 90]
NIB26_M2_PUB_84 = [236, 112, 57]
NIB26_M2_PUB_95 = [115,  57, 27]

# Embedded star-by-star DESI DR2 GD-1 [-60, 0] deg, |DELTA_VGSR| < 30 km/s catalog (N=545 stars)
# Source: Jarvis et al. (2026, arXiv:2604.20958), Zenodo 23599156 Table7_all.fits (SHA256 prefix 80fdb61ab706b8be)
# 11 float32 columns: phi1, DELTA_PHI2, DELTA_VGSR, V_ERR, DELTA_PM_PHI1, DELTA_PM_PHI2,
#                     PM_PHI1_ERR, PM_PHI2_ERR, FEH, P_THIN, P_COCOON
DESI_545_B85 = (
    'c-l>z33wLe^~EC~VoVV+%D%fm5hF&Vn0zzy2}%HEFH(#Y5hF!b5fCCO#)uR#BFZKpn`~l=NHN8HvjqiZQ4t#{MNBD0{vd+NF7$tX'
    '@5iM2JUngbIN!|s-h1vj=iYY?<+l!3eZ0-hPao;z7A>`Ni^AB^UcZaA%Dp=F)l+|pjftiD1BT?=rBBYvKD^?(u)zPbo0s>o-Mgfw'
    '({o0h#79kUi`6c0Vh7%SGuEWAfj=bcS$oBsow73DZxy<4)wg1)H#_s^O>};~&^LR<o13#s8W+YoY}gvpzh8OnmTk?$5r@tvaw=Z)'
    'mye$8G{|^J_c{{e+Hte$T1DY?{@%0C*rRF}WX+n}Bup=!>XtMf=jY|kcG}jsg=bAvpYld*<4+f2d3ksGpNxM-_uZV8R;6k9+39QT'
    '%*?S~#iZp<N#n~c{r!ij<;!B#`qi|`mpS^qhwS^>Uuo?<>jnL4Ugu<H&T@K}EV2jJ+Ul)2u`4n4`ai^qJ3k!Tu|3UC(LZ`Vd)3EZ'
    '28(`}pzDSOd3iV4Uo@X?>-}OwXMUf}pR$uR%(Wdh<k<P?w+5e`F0*x=vt#>xcK5-@y}k!-bnhN?F#G2VyR!?ATw|_1+UqHMe~<aW'
    '!Oy!ovDE+it#XU(V^7<<?$PWCZWG>3Yj>TwcH>Wz`At3V@3ppn@KRD1+xk1VC>)n43QwAKE<4%MT+6!Et2SQGFxKP!bBn5IFR!)Q'
    ')>vEm?6A`8*&U~6rx#!0FZ$u;*v}W9w6pgAHMp_*lte7`0X>7Q`_JQ^iJmj&#QJyG5KAq;wsL(_Qo092XO4)a7vJpb_iX;V_GlAp'
    'z`eQe1ov6??XH^d_6V2Wv(Y@?nAra*&hB>g%rW+_&H9Df@2mV4dna<=>;eDo5k5OC+f7MX<)jyT&L`ttYtX@-mewnF_@=g2X6Chi'
    'QP_@{v??aO9;8)y-^r<XJy<?E=Cq%-#5?eI1B-ajddIXrW*zG6*%=#gXm-%|z(T*cbF+AH=gXYJBTKX<g$b>3tV-*tdbg_P+Qs#I'
    'XfN`E3GVw^gU91J6}z<8uBYEC)w9HAcf88t-MIG0T|2CE&)lvxtMD>2TPVgJ)w9%BJnSy*d*JOD>sH)3xyQXrp0Ph_dV8>K$w{v$'
    'yx<(|Rl`ZEa+Te`!yO4?j6dWB*V^r#u@`LqPq1VA0z19<>UjCGrq0-*?|C)WF0fd)9ox5)r{>xzZ#-h}*?A;rH}Ec9+u18$_PITM'
    '_@RW>J)8X0y2i+%>BDcf58w2jRr=(?fP0*3S?Vj7Z1OF&yan$SBi_rG)$;j$#b{Ph_z%6?Wm@y|{+L)-d(jUo6Z*;LM%Aur*0=D;'
    'W&Wy<AGasCZ^b75X=pg*jTW|kOK~&Bnes-N#k=wUkz-8?Tl<Q=>>6vIwkO+<hX+4z?w)FyYoBVlz$UiX16?2cW%U^4@%8?(r-_}a'
    'S*KPF35R60ck=R9#LG_p&gq&Ky8S!+Y!&#Q#@OrP&Vk1|C`MvS?|C?!KKu&h{I$CNMVt2##w3VG)<SFU6X*Q*z6WZD+#@rys$wFr'
    '_5O*a_uOf*7CZ}iOs?q}vdhNR3O^Zt(Jk(L!av&UIY;+RD2HNWht7<#KEgSFSm~4OrQ$3l3_e|wC_A~z*BUwG+Mb=K6FeXP4tX5q'
    '&}S3sgj!Ck>|}qf@1Je3OjuG1Ht5~VwGmFXc(7JDcjRk!EcKw`;Wp>M+k4${vtIIeRxq`s@keGI_-A&<lflK^CDxeO^YI<q|LF`X'
    '-Rw=hex9p!FgO`uiQdCr(V%9ie?P(6oNBq*nLDz!_2aJl-H)2Ci`~2NC$m1!4tv@Li?%gO3-4<`P0u@2&ru}2%v27hTj2kogP#iv'
    '+WTu8PO@3=MWe0`C%7N@6_dV+&z~1Ki|g<Az$n!XYe?1~wQtSLGqAp&oN66zTk?^cUcAL!KKgq{aZ;-IPJGe)LF=>Av#e7sv;A?i'
    'p0dG~27kFVtk&-p)vEz<;k9CNi~Y&?MIQN6yTI4G9jsi3_S5bN8)WQrkM{c7&rkomqg=35Q`|KtdRtmI?OPrH$6X_|?nSYi-^&aS'
    '-*iIHaD`pI>^nzw;zQ+GLVIXs?JrWjNb%>6e8R+3YI#Ojv(4?UaKTS4&vdqQn`66gP4ZYX{jAk0_p{1pXmWY0aOU?<yJaV<#bc>+'
    'z^zj9qDt#4Ob+E#{MJABOjl}%wg0o0VZWMfv<8KWo!6b?EAMqx2Q2oDeTk)B;p=y7#ZmTvA$@|6nvV8*mlQj#a!)(psPaB$w;O2j'
    '%sCb3Jn~d)ZV$btU8uZDq?UIK^3#hQ>WS9ErM`j*+?TwhP9N-fTPPkNOp0soHV~&Ds!p&DG2RdSjdFAO=o?kL^Qk?4ZqZ<8;^CXf'
    'p9Ha>|5W__*4MiezuAlHFAIL$HCcN;G_G}XScgqrwv&t2;`$i|*P}H%zVgLDSTB4k(;n}2GWIR^6#Eu6to79Et->SmOEvZ-{oQjx'
    '@M++smVX~8X6(IZi-nVGZSsd)=G~(Eu5Z*RRBdoo&u#WiHQFNYg=_E#?OR6W`c5C-Bj_~!pPo2^@*>;Ovs&Ur37&zxpcZmZayj^P'
    'TyS6eR@$@W!iVpi!L|D99=BMkNml!5aplMz=GxX%$J-MRmjruuUg0z;oGyNF%wcW1rd4spqpSf#vQ%5@RMz?8&iTQ<8>(AJdp#Xb'
    'EkEz9`na1b?&8+j)7|2ED<<9GPqxR|)bC?YPYKp9{2{h{^a!WyWZk&-&8k<epL?dyGE2E{iMM%!YdvLCgA4p20l8Fo<g9qfa$-G;'
    'd#`Ocz#^v$kDTx#-j`c6B+y!_c8~MK3&3iFrCPff+@w|R4_;K~XVo1aD7VEYi^(ZR_++P5X>IA=)~veK#6OywcOxd&HXN$`Dv6PA'
    '!gk_7HLI$rZ>s;Q-B<c;)=!47WcNK#9;`X>yz1-yah|vJ)W5r*j320X8D|j}`RSIqueg==^8@jy7oAfrmnwFyjXyi=sHa+{IC#J!'
    '$5cx%ae`Y_w;m3%_V@7e@)n81eCHJS!)(=T>Xrph%FOIzuDy5TSk<XcdWP5ZZpTz#zO)A&T<mF$O&!p?t8U&_$+<RlSrOd3@j*Sq'
    'QN_f+b>FTweBk2lr-&hI{=6>cTJ~d8mko;bncn<)9eg;%&23wPWeL_x{~r5X8E3T%o)PC9DL%3)o?hG}o?G;qJ%8ROUQWd%t5*LG'
    'R`d+~(<*ls`=%WH)Dz!gtxBog)FJpP^)1>ryWNMu)a&Dlo7ussmTB?oQ@&DOy=_m64<d%Fh|}`Vv%@|O6#T-j=i;YY{$emyJlDk8'
    'hOMV8G(+_%<7{H1#old!)-$2Ja*D#=8(e2^;V<0>*RoPlnpSfASn9SwIg`lDe8gvc=Z;)z6N~$M%rMu(OZa`^jrjSFfcuPz)%W%8'
    'rgld)Q~4AlexrBmK6qiEc=O=jITelL&DQm{iIWv?zF_`{FBz;R-q$_h2GmpC(;E}p<mkV<S^KZ{_UxRXxSB3py~XfU>RWD+D~{MC'
    'ajIoQ)#J|{`1-vY-*<D1p0}ux)VEswC)#@U?1P`L3K|U<;^tH=b&5Opat@tuW%dg$sXAcwE@@neI|Db32!!F%EE~ir&pTRMi~6DX'
    '5!W0hEI8wdqsRKy9ARJFJt-JB>vzJwWy0s9a3l+jw(8^QhBFs;uJ8(v%mjbzlEx!~bx*7k=XyRM=g#ywVBOrdhLx;C+q1RiW*zeK'
    '?iD}#I@r=}lvBR!#h^*ymrkwzXQjCcEpdF+?zgOndlnw)C9eD~IB8c*s%AJ>vvtqw@jtcEk8n@;LliqX6`$$1Zx;Vw8mAsptF<pK'
    'oJ6&*^1j^%_ms|>8Jy`;rntRPT>WoOr|D_-z)f9LM_Zcbj-_@s*Mbpe`n(sQ4>B_g#J{hPqbK=o)oO8>8Cu`&mGv!S-)F(>j*ly!'
    'ONCKCz$wH9-!>W&{R_7zKMIeGv4@qG3fHexJ$}P4Jo28YV~R<adV!`u^G5Y;ZNo(H%jy$}<)bgC9yd`QukzZgZ)Cx3g%d_6@w}&6'
    'KCS0<1LcXZq$I9;#HSCRgDxbGEb6^t%3PaP<#Bt!kgdweYR>Y}3l)=Vr1cVRQV$l!c;-mAz!U9u@3Ic1ITc-%%P-mD5|%JE!L{TO'
    'c^q-M18;8)z<ab1wY$aMv%2OtHZ^Nj-4{$9;#$^has3^7xA#ol)$cid4_r<T7(M`ot0wyJ0d&K(c&_r|E&XPrASGoqH8uf%g(tJV'
    'y-RMb+>0&U9x%_FlHw>93T^nb?o$evqo(n^5&ylptrv*nYA<gORKtv4(I8`?1xFmXX`0rqu~~=mWuwJS^L5Q%^>>T34#%C3nm%U}'
    'W8_5jDc2dk12(XClkK;H!Xr~uiwF8m3YR(5A?h1i0Iq>1Lkl&?m~6M6`uh;<)BXtCOC9C8w89pbbsjfsF8Ue|L)@Z;)~t6Z{j9pv'
    'S@GLT{5QkZ`dVNa_dV6}mdbV5IJRr3_jSj_LO(C>KMtHh9Mzp{x3kDQe2r+|zP!J4II4D;?z7expM-<E;!7^|YQ~&m3+>cw-4ixA'
    'KdN?L@xImK8t=sMAc9Y4dK-UQ=&3#%Z>34$kxHK0>Yw+AA2qFI6T7M9+Z^#lSG+z!Ug|%I6CZvh?rp7T&?}VQ5q2II&wSn?N9=ar'
    '2pjf`gFk1n$I<hCcDhHXShwIya5?=pwapcFTHq8p6xI3K1>M83L$48D{i1z))ltl%9}WNIdSddx+xg&ncG<}uAvlnkxlOful{n%J'
    'F1`Z#V#oHEEi_K_4AYNx()zAcEiKaeZiI6s+E2U8qXxB~HbwX7Xt0_Za&dRZuvY)S>DsE&-@6_1wDr{47M>CH5YDyqp7G)dbyP>Y'
    'hT^=!hXh`Xc**sya#A{SV~l5GecKJ3WH{5HgIz=A8}&h4xw$y_WVBvP94p4UEg#*;$0LA?O|YC$&nB!}<w-X?cx=Qa*TV7P%28en'
    'uH}TP3*xj#?ZP7uJJLHbaD+JB(yhH&he*dx3*y>~KdVOH<&ek1-UL`l-swM0JtfYG-x+nfhMlGlclA8dPjl@rn(sBf9Jwid8<Xy<'
    'eBQP%bqlE@^XJVJKJ0baEB+onD||3DHp+`V-LpdYYwwbQs!d<$-F#Q~a=BLfjh?L3WP+3seOcT&7T0|oVTdcPY@@N@?(7A+o4xqt'
    'RQr%P$;_M(EFXOmjqY|I{HjYH53V)WLT63AKDo!~w{{BQD(S^7;$Vc<*5#gH)R{hy7<_;;iT6pH*k&E_)1M1+i)zNnbMZiFjDHH-'
    '``YQnhrH4!$MSBm4O=_t-CohX9P!k&IQb)tNa$XcV#1;pMn2bq%^gDGn6=3*dctrcxV_%bl9n@h5pkpW_3jFlzp9l-J+z**r{M(f'
    '60VJ<wm1IH;`)EFx~APCzVoW~_H*&GTZB`;c)~nW=cZo2CkEGua(?K{IYHO7*T4tygK^@OJ3a9=ms&s!3tKMn-%Qo4O+k&d8+1)$'
    ')#S^aML!&p=Do{4bbfV=KauCiKP~ny6|S!pAGq_9zBu5aozUIH<c{qPFZrnt>A4;Zs!y3Lt+!Cz_Id|zwA1vp#uGx*=2WCs-gm~F'
    'LBV7@p%~jA7hji_y2<WcvIt){Moo@<xn!N)7N9@NPA*pMe8Ul^_kO<cx{EK3M%H?oYh$Ss?5=4igW3gyjNTP@v{}pb3;&CcMs2h3'
    'xuW|Xd-`AEMs>(xVf|m7y=NQq99HmYGsEd}D(>==TxXK@V`We=={ezMTEHGpaQ9niV=xY_L;P|rx?}3~D}u2@r}@R5X9`QEIdBqj'
    '&KS53N6am{-CT>_>sRyfVD8A-`rmzZ|JR*irMsm84~c^xFnJ75<ytTmFKFn@3(CJ4s<GFp1}t%@eXIjG5$OvsVsZUz1H3I^p73`o'
    'xy`yJ#3N%h+pL$?Yf_o>9X6yHZUj$d%@kv3Q;TOH&ZHwMeZ;mkk{V2WPw`VfzNt%^MJ-2X@MrnxebPV4ytsSN6~VOlx8gd#Rjt@*'
    'HyW_nQ(h;)9K6KHGY6-J&g>v9UB^S`^)6ZAOnKu=Z&>LDd~*x0m}lVHDy<(AKmDC~-kgdxKF=$Bg%gzG(c)c4-YdBJ%jyO}>5~QG'
    ')$N5lFFCV2zT?5m(AVH=lfo=>?PsUQifbJ4H+6Yg@$?_N?Bq~z2W^ZFGJ70LJ?%vt@%YMr;qwWrU-o*J{M~`;prg?XNiEXU|Dt)m'
    'E!@cdqIuPTT2gpqM7&k*wQ+HtQgRsYOj^Q%ub_p%kT&bz_B(9&&V$EEN8<045<B>t@YKj7W$$$Thx80`DmIDlY*Wp;6KxpVcf*Tl'
    'Z&SOY_5Ee_9v>~t+M@N~E%-YPG9J35FXEN`q1hd)2Es$d*dA%qYva;`?pIHp_230s8}0FhO0Mzat_$AUhVxxGOyQ9|%AsfIiF{aN'
    'Z9@xfMBbvg(Q?z`pW}PG)KdI2aEU+gS^ltZk)L|+#-BXAt61s>(*Ex|6A!Pj+6}zR<+;Jt+@jjPc#Yn(k@Brx0LF-82C3!K9lWF&'
    'bB<Zm3;w`&DkeQ?bZp^~V*$Ml<(jzDPSv3)Mq{xb#2H=%JsiB1S#|#t?C-HqaWO|2F`s@`Lf5#wn|Pq{n4*09W%V~f*8aapBc^G6'
    'tHsGNJPoczS2ro_R_T|lU-%F7F&f3yD?0FIY2XCjI-UYOlxQ7BJa&2b^MzFo`Z~RMrL$+}X$#JSo}Mvhr15u>9>_>(-s9rc?+T;)'
    'C?2LeOYb>F4RXO8_FlTqJi|v#N84%7KW4naoQi+w-d`(z3oP~-uUTtsYGLI6_AYrW1QT~`pB;!ZIQ*U7!}M{eU(^e`-6Fl`S#jq_'
    'L+LcQhNql$@S}-acoF^)&l_RMj5&GYXC2(Uyj!KaQ{wQXCWVh{zaG|pyleV;XldOm`^VmcL){}G&go`m_7OgGltv$`xIApMKu$&d'
    'N{)Ca|KU(^EDk;&ZWIU0e%$pNdvLA(7P^`mz`McaGT(m~zOH?*2Oc`)CVRuar58^%c^p0Oxr>8B-nnAZza4r>@Wp!7uD7LA^xj`v'
    'Xy7P^CjRO7;i2<adi)kW474umu;#?B82Yex$wg0CWpvWd7xKgjR)~9ECXN1~Gui&D@k-zt@KrqXwl#*^)X=OyJ{C?N{+QnF|Im?+'
    '^a0)jKAWX`8ULZ@j0teW*aT}ts2VMtJf}a^<7kR|H}(-09?<>U*wk{oc<OY;xsf5BJ|01S`YCjd;lKJV3*UiS2w$hqST=3|98uiu'
    '+sKbfD85SJZs;g{BWeI%#3!e6L+Wly%IAJg#lM8VSGme33%)aV<St=Q$I5-%kkdaTcgs$0R35)C&G4>Go)I^^8~06mg9oj?kMs+b'
    'V~L7M+m#n@Iq1=u-#7HoIMQ*Z#)5l#E^&|tLiQT3I5YE2M>QLa%G$Q%9!uC|QHLVkvUb74q3{OZUHfqX%t(lP!ud=;fH*_<>zx%l'
    'CMJm;m)H@mCB!fJ-xlvdubCQ8JZ<XoPzcthq`c&7T}+>u7^4=F_w*K{ILpjj>5DVC<;xnzh0F8~JbJEpfauPs=fgAitNDBUPMdu%'
    '?);vEw^91!mlp4)9MSKkT<Sv(v~R55R&jKTi}#@1GWr;NgvZct`8EC?dpZL@M4X^$ykgQFMjs0!6Z8V`Lg-1<tJcr(CGk#ATtzrp'
    '5S(iHvm*`fo_l7E1wNx8=g&LqB{}K{yT#rs(d(s0d$n}%gM=9gbOAg<*d|`lu2SRl?~raVKD8Y0XrH5a6yIB9{B?2z?G)+bib-ic'
    'xtsKa9eQ=y)OfTpYX(+ds+n198-C-T>GM8%TXkWxa_C2oUJbF6UfkJ&oAbQFHu2(JijDUiuskKDS{$DYj)AwrGeo_EjD17MPrtxV'
    '_2`2N$HY^Yqf1@51N<}Mlf2)J)v5D2x@W^U7>piLt#|2VZP+?qe}9{)S;WqaIiU}itC-Z+!+RAbxcqP80sfg<o>{4R#|{n9_6eSo'
    '-eO)}9y0>j2S0Ca@rQMY^xLtg-}jHN{8)9Wp5E&>ar#PlD&(bjyM>P!`JNv&Jtlrupcv0`@Pg2@pNzL$>I(Q*()dR6ZuP2-w})PH'
    'Z8*5r?}U-_Rl7Sn_?#t;3*89&$RV!%>Z#RM=KCpOYIy@kywrvBfFsmiasqvEs^xu^p81BY*M#_0>BV*QUe(D9a3O{VLLI;}A28%W'
    'n>FcOQYE~&+mU8@LF;>$vtaXakGN|$aFgEmr2ZtIw{4C4>|;-->lq%gi#wmC=Wl8Y8W;@bdi-kiIs4Z2<<u}geZ1<*EMeTA9B^5D'
    '&xI$`ONw+$tK3o2oK-`uy*Nx!P`>OX;}gJ*=pW!I;DHb~^n7R4y&{|zUo33=!BO3DSSN843$9J<>6ty&77ml~P-?hm=PdEF)$uX0'
    'b58qdQ!4R{_!$%HdP$STqyw%BnfqYY2OkDrj`z#&lUu}Oqyt*zo(a$&=%M`d>hLa?-u{>OFBSfsvZDD1>Og^iHrTLrwmpAdD?P_Y'
    ';8`j4iT*ME0{krMp$x87HJofeWPH!Elb<`>mtHz~L0u$%Bc9sfjw?gGql*WfpZ<*THB`4<@SQr2_Zs0t-$$B+_ikL~!0%e+ZgCEs'
    'pXcF0;4`iIc$;|YZ_Is{-qX)sbK<hF(SQxM_^V3~kmn@U@K*5dquwH#;l}D!RfoRTdew+0`)c<oc3-o=x|`d+WJR$9zi&PDR50;y'
    'O(&_-zP;qr7GzWFsRL0wu*Um)q=g%{ZdAQ#C5<!EK?Cvs;Um%;%q{wt>Q|nLhqg6phIllw)T;w(J$>ai>-V|fDK!U=X~mn>>`v2<'
    'S~c5T5fXdFoyYiiN93_EGJ$WO^mK2m^dGtpzARk7aHYXL>JWSgKF)8UbD|y!|Kz8)3_DFv*F8ta;l$0>^)~z+ZzjpXn_pV9CicOe'
    'H><uik_MP%digWvEMj)UX3mB>NAHSjsV&D>zAJ6|H?LK0k#H*R;87nszd8Y4i{o37zfR82pEo7g_|xS+oUc{xU(i#gXG^_86GfbW'
    'n8+<!8jLvfj?rT|6$2C(af9n<2DEh9$-0$sHsZ1N;t#da7|Q!8%*&xGT<Sddfv-W#u^%;V$q3PDM|%wo^3xkD_glF1T)8f5e-E?A'
    '8T)Rq*rVXnTSDd%lyi!+Us!XO{vY^H&G>bHXnwsmA)Wy5AU<f%9a-DOuSUyoJ+nShJ??bXwV^Z+7%6Vw4P8h-!onj3AILY|2cN^L'
    'aZBs)v(sPd9Tq6(8ac{GVbC0xdQq?1Y@?;=o8SrD*S=|3t=~@Zmv21geQvD&u<7HoZ}2YWKq9Vjs^uNZ<LjiqUserBaqxlguX#W1'
    'rQ*67I7z=q&vQq}42^1ohrh3UNSx_&Ac4QceOZSnCOchqXGqUsOl+7>-ixb%4+%5_J|b}z@#-&{-x0!{iaWP;q;JtJ*?3&=2We>S'
    'QOim^JJqtSnN7ma#V4STuitTrGk7KI8*$IQXEWgT*}`qTTTh4Bq9?Lob5qlk0IMV1X*6Js^!zySjRNJx85>=q_cpUL{5w&d*Y8;C'
    'p4cc%?PO+4VyUO?gP;G)B|nK_c**k7Z7Ox)#-Cb*x}Pw4Q6So8<E;<ev<FNx-cjL^FDi5Mi{>|kNnX<fK5sK;r|S}62e^ZtiTLl{'
    'vn@jU56XAxfK<2!_1*O9@Qqlr=-L58nu`BUR}K2XVGggw-oFX6SDBs!J?yBTB`#}E{8NTBPAhSO!uXEu*@}mG-nu8gGkgb}jQl?3'
    'gK+BUpm)hD9{w}DWK);>m{&7-iO-ah^1q(&y&Ic`%&wN5oXdQm=}XfW=UVs-xrrx-F6^+OF}fut%<;;X4PwqQMsF1FfxN&QjCl2#'
    'K21V+weG1{|H>X#`ZIp3$M53_;hzx$^iv!Cqft1lG+p?!$HA*0ANf7{bYLYja9S6w$#3l`Z<GYnho82^L+F9x_tEDt8XbMiUPLtj'
    'j?B8JmKWG?82Xy}9|?FW`3XOZ_F~@+PY1-C^suYFH#`h49li`_R}NJ64qD|t8&Dr(sda2>z?u`ajdll@$WLOOztj6zHP%iEc5HuH'
    'I=ZUyi{apK5^#rl(WG!&rN{5S^>IKA&MkW0^o8-b^m`u?lf)5qD0+qsTmK%^SUX&Npk6@VpFXeRCIN@SU*Q>82Wda)y03$-X@ebb'
    '=V-6GMh8&m!D?z~<msZdrVk$*OnIX~^&}y_Q{Q1uq(R0$3*8Pz&}WEh%gpcJ31-Z>)mHpSx9nCe{TkkvAfMUivXj5N6q8TsnLh}a'
    '3j@FN^6qt{BTSqNn=JG+dMH|lX6wES(yC-R%mP$Q>f{{0=^C(W6Wjs3#7~WI^5X7J;o+OE^qD^vOo}6{@cMUn!Gj;cQ<>k1@_5mx'
    'F7$^iG^gT#-%9Me;YAldK+U1I7~xsPxqH#Ei5=V5N?$a9!@%XttPNfeb+dB5x~{pe@_oMIw~o<HJ!g~~-;?<nbke|0e<EgM7kBpz'
    '7uUa9d-4hSqj)Y8zuN@f8lKv_#H#en3;Z4-J=UV|gMhpkR=R;%f*3kNYi>oe9pG`be)Irm8gCk{M|{$|BYweZG*0BF4!o-evvs<*'
    'yRV$Yhe=fHcdJJ{B=PrVpZ*&;c<!0ILw=WcV@_aL>60$AYjB6f^?xw<5P2)&@*zB4`a^uua_~UFbTD#Dw-1cp$1GrSPM~YJ?unr;'
    'nvNbe8UVZ@FUTQcGTMurims+t$2_`l!@;-0ALJdsynnFi-J;*Xu~RL(h0Jf|RBR9C&+Fn)Z{Tgj8FNHYjU`{_9=k6bbnsOd901SI'
    '+RS{>Z)ra*FdRJcAF5Ben|V*>-BjbwGII(>mBL}79&41Fhw{5z>H%gNz7FrsPd{e7ZQ>065P8tj58+2mkDK{P`V8m_Y7KSv$6fau'
    '&5K`7FLTX_ZXq*;Xbt>S=9Pshy61A{gl#xi)EmEhP&a1wEbt|@ypKb#uwTvJc-(W(&JRq#kUfSQ?VWfZ+9~^JuWz;HE^~1S?E|y!'
    'F=o(|CzbQ5BObFu<~oIw9-a-ofo)3)jW$K=kV8?OZ?U&)Skm}W?cq;8x)3jj^&;<Q)!l4r7Cd81w+Z(2qg}&IU0$}w#O@UCe5%_0'
    'qdoQdPdxf9!XpzqmHn(b4}@RdKS|tSdmx=|GpEF?K01IHDm(dIWzLVg*3$Z}WBxiwFYavecvS6<9(loR5*`R19$Kx|*Or+h1<UmJ'
    'j`Gpn-(!c-BIE#dGxDxxceG5;lKQIJ<A9I!_^JIrUwGa0ETcW%I5s<^r-^q*e~39X^bq`oI*VqgoDDsmh2LkmgYwcw3$ean10DwT'
    '4NS*#9P!v)@IKXx-ad0Vc(d?8)|g%~^`dfSWLr-7<F0Yap9kshIrzTt7-lBKN%g!f%=#|+p|d^c(L2Ldxl<kZWO3&uHvJ(zze~MO'
    '&TXGI>pQ{yqkZm~L?9j_O>>pj;St5}N8pap{q%v!&FBnBgN%Pko4??v7Z;hCJ*}O`+!uL_=N;u{@ae<iwMT+l{X2+fe<}@7;Lu~B'
    'Cqb`p{lZaZt~jc184u-!@G(4AYWFXzPZ%8!E;7^0wGmdQ-#QBZYlBhJoX)sebMb*VQz1?AyqULGyxZVaqklXcvQA@S-^IZw;ft`M'
    '2<~URcyWqLwXjpxxo3tOzLS~xla05+x-y^3>;t+_b+^(7FB>;p&+E8o8)2CZ2Pd~!GkkOQEyC&nLmm&49^UU9I0Q37s%`WdE&O8r'
    'p7Hpp$Kz&ols0{b=Z}#W1BPUYo2|yrjM0~fX4R6Mb|Bool-aYQ@D2OY9GMGF;?vRtiMZT=e-8@rt?_P?dcJ{qe|TRqH|temb(717'
    'hQd2$g@viFn&(oUxzsGQDK$OPS%+8Tg<n0jT5HhSBRA12+M5rP+M&SI`6zzNmvs;K-Ec}+_N5P>Yd7%E-Y4T1!P8>+Xuq!W`<9Oi'
    'IXj@eGJJ>kWRKww!~?yVC>}C1M;ecx8DwDsy~P-wE_##o#eazQqRKlRL%ZD~#qVRv&A%$n0%1X>4L`)&jrv3I$h*JIl^&{MC(kDo'
    'F>8^)cO*7>H||T#B3}n?`a_66OkG(%I$``Bd^z|pbpTwC@L}KbT%MO1MH^f%@c(SV9f-GkH@<K7BEst8&izAr8sgBrGx_Xl-Am!u'
    'U<rDNnH=_W+^l|ZdlwIo+AVA{b0y5WDF;nVM*WM~W&Ow@_h_&5c<++#hNr?O;RMXZ6FdL&in+GnL#=~!z@vD@a5#@^!3t_i)Wgny'
    '{g2E?2_OF&7vC4IFF-HA4J@!E^0|_J=D)>Lr#d^fHw~CSIPms6HZvn|Px?mOH`%{<)E@QPHKFR1^73{wQ^t7__$gc|>H$Vx(9mmY'
    'nR+1}=AixQ1>8O8au2_pwNP#FqL`dt?+R)EK4!K#wY;ObFLe}5hjXb;SH}9lO?A!unPNm7k@y*BxF>v;90E%YolkPa<;Sn0*C9;J'
    '4A9ck;wj$UgWfi?0MvnKcG1l3wYWmH5MSjQd@;@knDa8c3w(y2aO4g4E~&0Op6PH#4W62x?t0Ad5WlQ(<T=tqE`73kxcBUzsS|kp'
    '_`Ej!khO*H%%9h)lG}gO^p2qW-~~=@(I%gI*lyqe5AI8k7jHGH-D^%fVdqp71)Zk<;&Jv352e%e`^>yDxerDVXOR}^K6tJ)&H`b>'
    'WAXg-ZyfPAd+5yHaCSrgpKnJqIbdC@-1!0L*kY+uP2Fs>ejoE6oRu<jE79}fD{R<0D;SdHG5>2ZbN|WsixzkcSEY_q1EOmWou3v='
    'JUrWDu3K^Kh`)KPEwd8TA!0qcw!nWmXg&2m(#EwMG&3BB*=%}paKOSNZ7aRD0{^Li^G;e{#pO8%zQ`Fu_zUaH98<&}4xP^rwD+oS'
    'w(92@=ZofVQZGvB>rrD^2WGUS)3Vd5OfWOvMd3ofNnsgtcov#x;HEBSt^#j6;xOF@KNYa2!UbW`TAtaQ<DxG^48sxG2e@3jfiIxn'
    'O7+L#Tpc(~e`wzgA6v`|pzE0DV)mdxMnRx^;mgIw#9nhI9)3~zGsolH)Gw>YFo$L|1G5&tto~B~-!EUbI7lrobB?dP$(&InCdfJb'
    'D6mj*VK3M`%slUySaaoktvK(_v({|0-f&OeE%GXAwi(Urf$H0MpMLkn-M=$&HhuU?gX{EDnID3y>^(a?NNS|#d}eLHdV1RQoRVi='
    'Z>yYBXg6^9rFod8es0k&gAe2+`v&(zlSQ+DM|<@R@cT*{w~d!Cs}@H~b6$iQP`u1Bu>t;yH;35x;<XC~1=2EZapx&M+z*d{em=Du'
    '-bG$S`ndbxK>_nHWhd7u=l;(T*K>6(@nd`=&UK&}h=blGPQd@4T0TlxQsHo}fb*MN2lh~pBad{-8*@1?;xXfh?mqX-|4FBQA)fe)'
    ';^#`6vu?>blo7(DmpMD?QGfA^*DuVl={ZRg2+yk8%xIB&eGlAY&mB2E&~IvQ{$Yy~FqdiVJ!^TTPxi639_Su32fbnIc>V7=oUsvC'
    'zT5{_nHOO{>Ak~mxo@-%(}%wiOuc?j0*=Y~!u1QURt=b^_g*0G^QH|?<*W$)ag)N?%ArS9W9!+RgQdR=Cjk4vTsU~7-}c?`dQg4J'
    'S1vV+o=Yrsg2#F{Tlb^*+_$D)Z2T!^!(BK2G&5jcvbghV2fc~5<?Jo9G8cE(<;=Igxc(^krtt8!Ks>s%cgZ5Sv^npJX9TB3_p!$j'
    'FPSlCCUfShu{jPN1T*r&8<%)T!;u%!%+sEoGXpq`?kPQUkD2vh#s%+-_k`O=_bu>e87vtSJEu5%&CDh>$cWis5_`qjzNi<vXXmTr'
    'o0$_K9`MHKS1MoOBFr-yub4T7E!~QOWNqqb&Oq1de^%IpUs~0MyE7vTeuGh|<*%B(z>k7+?btqCG1A*cYqi+>H(}*gk6MVwyJP#S'
    '=8OVoUYY6Tw~1SNPRvK4yDR5QGK&IuRN;}Cs@)Gd%*KMf&DO0qbLPz1{LkBdC4hV77FF@sw~2@IJZTX7=C(On>t6V8m9rhy`pqyi'
    'MDyoO^LK1-h)>J>yo+8yA5$-)p6~>BYJk2?Eq_GXsTqB0@ZY7!${#pa#FhJZc*&gQqK6|4Cof!LhP7kP_SZF_*}4}3<{iKwG#O_;'
    'Ijg}t@_TSZ@E0ytW9?LFr@s-u)CO|iqGyV3r@x36;oXvb*Ovmc6W$zJ0Dj8M6SD{CUgp}O*qM6$)BueG*U70kXG@owUJ~34PmJf~'
    'tX^`)`-OnBicJb<i7(%*+I<FZCxO<aFUQ%3sAjdFR!D78&HBAh&%5m8OJ2_z?d?Vbs@YtNSFE~gxPF~IQ&lHgl(KJn2I{N%h5-E|'
    'yid*)M_jomd@-O-mM>f7Gt&z%f@^WcZ@`cbP2G&<Y^KGh2CDyN#*j1HU=$phnn`_v8%11he~+mFJ=IpZEB(B@e$I$PAL1pr{X4v1'
    'i}P?k(ZkbVR_N|QF9*!`z%}TpDJSs|%`6BWG<-eMS+hG%3$&-wEj{@D0=UIF`vhlL@vPx;QS7XEb83K|K?}iQ@P+U@;e5&S7mX{g'
    'U0i=U-yCrB@@_Y0_y=w}>wWc97mxXFyozXs6EA(~J?6g5mZN3xGT}O=#=#|c-Y6c%#9k0a)fZ3gs5oAyJ^mVw=zjIom5QTl?Bscd'
    '(rnI-{d}Pym~3Asecnv9WxJlCi+%2yRBE!V(qrQV!7-U@-T2cBf%0E^;SCRs-eE&aQ@iQ=pmR90!YpobCg;UKIjCH#NT6fU=F<Jf'
    'CtwDHJXT)nJ=2A8g@L#vX9L91ZnG!bzc)3K{u}){;y2>T+m^f-sLn}0mKZ<2K}I7F-xFP!<SVyT`WoE_7X}?R4CQ=?A4}chRB3%k'
    '7(Ck(M%!ssy3u<u&#RbHe7wo|LhZ%#acV%5!t)+8B>1^-<*461t8ORVcYdIEMqhZ$gsWCrs>#fl7@dW$9L?-q+&znWEPdND&MYhE'
    'V!$2kw|G;EnK9h9<VJh_!oR47y%LO@)!(MSgf8S>oE=-Rd9gVI!r#LK_v~!1HF{ZCeUHt|Kj%djY<|w>><2U1H&zcW;m)<$d>^3a'
    'j6d^@1l{8WJTY*9`O_Gfg5F|AfOFN{d+PPmgN%Lu*847Wj`kXguk6)qbGt{+bHt$rHeQ3`-ln&jR^_#T^Kr{Z-*3*7(U-y7W@ZK7'
    'h}k0IoHGJ@&-M=Z@8WUdD`%(yF1cA}&np(*3K}x10ULkn!}`L1wZ0!4T!%xU^YE<m(`%YDnLO{s-F*Z4zj=AT75CcZ46gMx=Ua^L'
    'iT{A#!T#bq&HTP6HK3GzD_^$Gao?Ix4?6~aqcNho$us1q-^(*dA2${T){Ub*$vI{`xqip?>|dQ>nj65|&@#eAv+tZUN6*unVXh*|'
    '&23BO1>`sW1AZ}iNL+C(&q7Q_cy@f{{2<A#UKcOAO`4&rhj$OR=S&avLcf2B-(>{!V2e8k;%6&3lPON{noAD{e+OO?o!wbJx&@vq'
    '{+Dw3pkne0uhD?z%+Z^=$xPXSw;#kySFO2$^PA?pWKP8zW|Yuxc-^MH!4c`9FzdVThBSkdITd$#eCGq-cj(M_UFv+szU9XMjc~nY'
    'n}2!K$ns@Qz`Xl??LTpu<ws+%K48h=o5rxdiqn}M9!g5e@OWlsoj7%c-{TA)o*1*Y^zxY_+;>BsN6&*=sF-3#fORc}PofW5->8Q@'
    '=%DY>>rh_C(~I{z@M2~<&<w;I{EWJ(_l%W3xy*c<LRyh?p~kOfMvd#yB5=fL-zFaZ*keAEZ$FSn%qcJv4(`D#nUjJ4u*S-5k3Rg-'
    'Uj6m^b>qYlwfNZ6p3zU7M@QrE&KdiD@%d&-W@dx<^3j*YRfoNOH&n+vvXXV|2X9E$A8owg`SWfJIA2?M<W0_7vSy{??5>`pa&8-J'
    'Acxx481B(qINIx5C%yQpIA<Top{)I%84XEXM_$m}kyV2IJ$@q%`KX!MqX)y8s-!13&h)ORvGB9C4Xc>%?<j6{?T-$cV9kjqyuD{#'
    '!xQt<Z#8;|_5Gsxd5_pBJaS#UN#WIT`T+RgoFl;Nh1*BD8GKsdaX#*7ues)21!o?T-~ZSXL$jgv{>Rrp_Ul#qyURB$%9o|Zh0!j3'
    'CuwyvPs_F2mON@W4CkZqM{<ki`^;9Ly;wKS;}Ab^@c;F`CYkRR=oxhF35PsmeU7hu(VREMQ;77NxF+Z1+~uRc60YwyGjM2V^a5Ck'
    '{~Pg1_-pX#WuCN+ILs@YZ^3Ki`x@pO3Cyi9yUuq7`W{&Ai#zJx=Qzh2=L{F#3cXG6Q#8R>KA3kq)8{WfoHsA8tJe1?N17Hr;^M(X'
    'y-;}3q8}a;zrU7my=W=R{LIW{)FBrS8n1*}2=-O$H`1o3*lBv2&shul@XJRpG+F_Fk-TLlf!cz0W8LtL^;<4$j`oM!(#xU-h_4D?'
    '{^3R1X~2*M%<?$&@tNlrpOgmJYSs&m#$0@IKJ^Ldj-Ec}V@n!u3z*|)W)}^?**DJn^9(b;Z)k%nJGSR?7Q^B^JepVgn!q0*H>o3F'
    'YP4@%)0V;yT=>h5?dhC<GafPhDQ27L-A30g`r$*Ly^_B0Ip;&1l2dS7d;;caqnI3$^#SMcw3kmiV4pOmnb}UO@{XAyqHglNEzSa`'
    'Rr%0|rwRkKC$-|>9p{OLmEK{~vnA)rA@aDz-YGsl24`OL(`P&M==kOpy@O<by+x&OUwuluQ0pjMpCQdK%z>jz2Qj;$ciU?G-^gRS'
    'xVup(4$I8C$6OG(o6N&zoZB;J3G@!Ou+%EL`_3?@ViWP?w90*!95S=b?8V)K-Zp*HNWbO3-j@4P)AbC$b)*3}duqX#@u4{f2*<(G'
    'YqqXYNFIv!d6#&#`A$VrTRdR>dJbfNkH#T$WGN|&ea;E<`^0Y2OMTePgGXLP{|?)NMg#usa_&ygX0)Du$A!a#pY*;sgH0^oJ!o@4'
    'Z#OURwV=53G-q0TkUL{eO%D!?Uk&F1FUf}=cWvQ&3NCZ;`gh@d=3GAg8S<X^jr7GwP0IqfQ(oRTK3*|3fH<KSK&&#481)Xmddd%&'
    'bxkjxz;{uY!^_6ALbFi2iS=lYC%Bse&Lrkk>@xS|TnoRAk4gNoX4FBvxv@hx1^59KlR5=C6`wln74y%`(()~gR=KthXHM$szXsp{'
    'xguPnmtP78p+65^gFBIzx#q<C0bU+_pSczM5<FF65{&xwEbE#RTLbo<emh<*Jre3A{Vd`KEfVEh>60Jhmk8^9pBV@=lCE(F9emYj'
    'X?`zSvxA?1kN==+UxoLX+(ZlG<-vi`WRW&)KkfS<dG28{->fiPh4*7lm7WiC+tIc2=N%11L!^PK#;F&~-ha`2ubB}*=P>KT+ywL3'
    'Q{MO~;C)IO|3TL_b7suh$+;01e#qWMXZ!Z|7-47ZJ8!fIe2cZ9UZCT-mc9P<cMpD^Tq^{(>0kFQc~QLYum$!qQ^ofL;6_nDE4Qdt'
    '2+oX&-4t;C0e;LGU1E>iLdW7=e=^<@r>qs8YWYu#^Nq}{G%0)serV34qxFb0YS_&0bETuM37I!j4lz4p&Vb;x5xZz2cy;8{R!sVD'
    'KyRk(<WQgQsPNnLXW+hg;lDnAQM(|8Gv?;pSmBW=c-vXbW8eXBw&K^{ClGH4#bc#Umf)>(#>RY)1PzJThX0`0H~rL8EiVN9YR)io'
    'Nx~C&F6Z|zefy@W=^da8!RzW%&II%49k%g4mXB`ZFn><J2+a*vM&JE{^9&erWr!adOZ8L(M)G|Ro3o~9SYjfY{USH+{<eBZ9|jKI'
    'q;Q*=dsVKPIWhPo9)IOonD_4t`Oadpuksw<v2pRuxE5alZXbCzYZtT&lius!IsYbIyTl%n^_fjxCFd$Guk2B!K5$2fFCaWM8iTo5'
    'ydl;L-yQ!p%C~BNzctkFyZk=q1em8~-=Y~f_<B^|?)xA!gg=l!)J~p9_f4QV>Ft4&5szv;btHWTm-7+mZqDX_)!+%d4u3M@M$_UW'
    '(Rztk>SK7=#?wgh){+=}2o4j)L-IRX?+N?rn{O$m7jI!+&eRp2Bl-p=SouZsE%?8D+r`0GCXbmjU~S<WXwzsfa*M_@r{OV+!XDEr'
    'qqhf^Fas9NRZxpY99k7@TXMOuES+!M5t|+w4ei4F@ov$)=ecK|3~H=>S+RIUoEcfW-7&s*W_*pL50dPg!o#!nyTRO%x7(bB=d1?b'
    '3nJE;s{q@{<3R^+Gv5>0v$Hhd=u>89nep1P_Gg&yYvEmiQQ$-5*|eXQ2*7-_1b$!gJCo<lEI9MZXq*Ul>g-vDPiy{;J~sRVtOf7L'
    '>0i%8u6VPjbnJ1DxhrN);i!5h;?8_8BFZ81{>%F(nePx$k68!e2|tuI!&hbgEW+OfoAUzZsmH`>#>d1aIo0}o<1u$m{J@o??>ylF'
    '&#K$k)Y#(AOFZV7*h}~;??{~ex|ctH-a`R1K)FRrJ-iC)5557|M?NRd$|vhvX6F6)8Xq3*^)+6Y>AxLc`Ede2f%#@U=m^gS44Dv!'
    '(-1ep<ezQ6H-cUPcfjl@9>|T-C))&y*F=8$E1YYF?<bPqwA^F*B526U^Rb881bhnskCa*L8f({@Zz!Qz;H1&HB<_22+Zw^4^Oq_A'
    '1`7KYJ40u-f%7r<WIP*sUs2z**}8Po$Ds$A^w%eX>t@yx-w5p=<>tlRgMx}l4f*CwoLTIeZGIH?|6*ppc!uaZWyx=n<_8)3Uiaw3'
    'moMw-;CbOCz)`vHuRXlwqbD-|TZ;DuuZ5?>72vkqo7(a}KQ$lECc$h8^L^ZleWZU4Uj)~qYiHFR8W2~i0RbAF9uB@PTn=oHzJUpE'
    '$k;d7>~Z0d_skqWyn~)=6zjZO6zlovLjq<t;i!s3Y10R6Nl5a;@Xu(EH+31V9KSojA7(b6{`}7ucAN8T^iRo8dMFW(+R`m%@`5uJ'
    ';40rtQhc!==DZQ-4kG+5Jo21!K8JH}&hpXs8(*23IXD+S6W`zA8Q|e~V(2Zt*@+H-C(zd+)`>NI&uGoki~nf+bz+NNDBp`?&8QdP'
    '8TulM$(}R1nVy=~!0TP|4gOGqe-FPp$>UpAK5z9YUAV7u>3xq`8@|!Np2ORd-vVt{dF}C);{*5!UK0H`Y6s8BJ@IG22Ru-Ej<f1M'
    '1)rqGoA253trxxz13s{a(RU2F_u7VcDu?>I^r+}Nt$Sjt#|$bxE&Aorxp88m(SYV)Ujm)ScW>$GQM=)i)I)e`^t{4>OW&1vU0Ul#'
    'N0`hxBXiD&XNbNL#=6}-s97M+>hWD;&a-m1g)@#(4+ZZv;w2w7trDacm)m@MkGv>5nM3`Lflus3G>gK0&-BR(_^uN3bMRDn3;Rh-'
    'CeQQURT*a$lkN)8#Po2$Gq^wX1s|Lm1AmBon67De1()ul=lGlX_t`gMlDs1?B1~<u_k_>vQfB5@GsmO{MDx1T7uF%l3p~o1-~a5h'
    'Pt@^>NqmE$FrjxVg=a7m4%dicvM8)d-$|JGqMuqm)&YCrQp7rWOf8Jwt>=u(%(sFSSIYSr)Oo|<&_w7mFtyG4hirbMcEL^b0HynL'
    '9nM;ATk^Ii-fQ}W@ZM-HlbM2wN#FU@c5xfiqgNaycn&x%f54I`&OST+U!T5zQFxCudUy81)Hd)BKF)W2B0V&!_AFojpKyJ%&zV=e'
    'Z#*1$2{8<=NByj>X^VXJo_xbg<Qom}PI`r03-^q;(fWlS;_oo`3J(Hz_(o0wFB5DhCh7BW=KHhLkN9g&Y!r^{k1rp6O?<?m2HxJY'
    '-<UZuVgk=5!u2YxGfcm~r1AaY%zv<Z&N%HcTLcdCCz@m8pZ^CsjOoD'
)

# ==============================================================================
# Core Exact TNFW, Potential, Coordinate, and Impulse Helpers (Pure NumPy/SciPy)
# ==============================================================================
TAU_TNFW = 0.60

_TAU2 = TAU_TNFW * TAU_TNFW
_INV_T2P1_SQ = 1.0 / (_TAU2 + 1.0)**2

def I_tnfw(x, tau=TAU_TNFW):
    x = np.asarray(x, dtype=np.float64)
    if tau == TAU_TNFW:
        t2 = _TAU2; inv_d = _INV_T2P1_SQ
    else:
        t2 = tau * tau; inv_d = 1.0 / (t2 + 1.0)**2
    inv_tau = 1.0 / tau
    if np.all(x >= 1e-4):
        xt = x * inv_tau
        return ((t2 - 1.0)*np.log1p(x) - (t2 + 1.0)*x/(1.0 + x)
                + 0.5*(1.0 - t2)*np.log1p(xt*xt) + 2.0*tau*np.arctan(xt)) * inv_d
    small = x < 1e-4
    xs = np.where(small, 1.0, x)
    xt = xs * inv_tau
    val_big = ((t2 - 1.0)*np.log1p(xs) - (t2 + 1.0)*xs/(1.0 + xs)
               + 0.5*(1.0 - t2)*np.log1p(xt*xt) + 2.0*tau*np.arctan(xt)) * inv_d
    val_sm = (0.5 * x * x / t2) * (1.0 - (4.0/3.0)*x)
    return np.where(small, val_sm, val_big)

def I_inf_tnfw(tau=TAU_TNFW):
    t2 = tau * tau
    return float(((t2 - 1.0)*np.log(tau) - (t2 + 1.0) + np.pi*tau) / (t2 + 1.0)**2)

I_INF_TNFW = I_inf_tnfw(TAU_TNFW)
X50_TNFW = float(brentq(lambda x: float(I_tnfw(x, TAU_TNFW))/I_INF_TNFW - 0.5, 1e-6, 1e3))

def f_2d_hern_vec(s):
    s = np.asarray(s, dtype=np.float64)
    out = np.empty_like(s)
    m0 = s < 1e-5
    m1 = (~m0) & (np.abs(s - 1.0) < 1e-4)
    m2 = (~m0) & (~m1) & (s < 1.0)
    m3 = (~m0) & (~m1) & (s > 1.0)
    if np.any(m0):
        sm = np.maximum(s[m0], 1e-15)
        out[m0] = sm*sm*(np.log(2.0/sm) - 1.0)
    if np.any(m1):
        d = s[m1] - 1.0
        out[m1] = 1.0/3.0 + (4.0/15.0)*d - (2.0/35.0)*d*d
    if np.any(m2):
        sm = s[m2]
        g = np.arccosh(1.0/sm) / np.sqrt(1.0 - sm*sm)
        out[m2] = sm*sm*(1.0 - g) / (sm*sm - 1.0)
    if np.any(m3):
        sm = s[m3]
        g = np.arccos(1.0/sm) / np.sqrt(sm*sm - 1.0)
        out[m3] = sm*sm*(1.0 - g) / (sm*sm - 1.0)
    return out

# Precompute exact 2D TNFW(tau=0.6) impulse lookup table via tanh-sinh quadrature
_U_TNFW = np.geomspace(1e-3, 1e3, 360)
_LOG_U_TNFW = np.log(_U_TNFW)
_zq = np.sinh(np.linspace(-7.0, 7.0, 1601))
_dzq = np.cosh(np.linspace(-7.0, 7.0, 1601)) * (14.0 / 1600.0)
_F2D_TNFW = np.empty_like(_U_TNFW)
for _i, _u in enumerate(_U_TNFW):
    _r = np.hypot(_u, _zq * _u)
    _F2D_TNFW[_i] = 0.5 * (_u**3) * np.sum((I_tnfw(_r, TAU_TNFW) / I_INF_TNFW / (_r**3)) * _dzq)

def f_2d_tnfw_vec(s):
    s = np.asarray(s, dtype=np.float64)
    ls = np.log(np.maximum(s, 1e-15))
    val = np.interp(ls, _LOG_U_TNFW, _F2D_TNFW, left=0.0, right=1.0)
    small = s < _U_TNFW[0]
    if np.any(small):
        val = np.where(small, _F2D_TNFW[0] * (s / _U_TNFW[0])**2, val)
    return val

def hernquist_c2_at_M200(M200, rs_func):
    R200 = (3.0 * M200 / (4.0 * np.pi * RHO_200))**(1.0/3.0)
    def f(logMH):
        MH = 10.0**logMH
        rs = rs_func(MH)
        return MH * (R200 / (R200 + rs))**2 - M200
    lm = brentq(f, np.log10(M200), np.log10(M200) + 1.5, rtol=1e-12)
    rs = rs_func(10.0**lm)
    return float(R200 / (0.5 * rs)), float(rs)

_AR_LUT = np.geomspace(0.05, 3.0, 400)
_C2_LUT_VLII = {M2: np.array([hernquist_c2_at_M200(M2, lambda M, a=a: a*1.05*np.sqrt(M/1e8))[0] for a in _AR_LUT]) for M2 in [1e5, 1e6, 1e7]}
_C2_LUT_CH26 = {M2: np.array([hernquist_c2_at_M200(M2, lambda M, a=a: a*0.4*(M/1e7)**0.4/(1+np.sqrt(2)))[0] for a in _AR_LUT]) for M2 in [1e5, 1e6, 1e7]}

def c2_vlii_fast(M200, Ar_arr):
    return np.interp(np.log(Ar_arr), np.log(_AR_LUT), _C2_LUT_VLII[M200])

def c2_ch26_fast(M200, Ar_arr):
    return np.interp(np.log(Ar_arr), np.log(_AR_LUT), _C2_LUT_CH26[M200])

def mw_acc_vec(pos, t_myr=0.0, growing=False, qy=1.0, qz=1.0, lmc_pos=None):
    """Vectorized Gala MilkyWayPotential2022 (+ optional growth, triaxiality, LMC+reflex).
    pos: shape (..., 3) in kpc -> acc: shape (..., 3) in kpc/Myr^2."""
    x = pos[..., 0]; y = pos[..., 1]; z = pos[..., 2]
    if growing:
        dt_abs = -t_myr if t_myr < 0.0 else 0.0
        fh = 1.0 / (1.0 + (dt_abs / 9500.0)**1.6)
        fd_m = 1.0 / (1.0 + (dt_abs / 7500.0)**1.8)
        rs_h = 15.62 * (fh**(1.0/3.0))
    else:
        fh = 1.0; fd_m = 1.0; rs_h = 15.62
    R2 = x*x + y*y
    z2 = z*z
    zb = np.sqrt(z2 + 0.28*0.28)
    az = 3.0 + zb
    D = R2 + az*az
    fd = -G_KPC_MYR * (6.8e10 * fd_m) / (D * np.sqrt(D))
    r2 = R2 + z2 + 1e-18; r = np.sqrt(r2)
    fbn = -G_KPC_MYR * fd_m * (5.0e9 / (r*(r + 1.0)**2) + 1.71e9 / (r*(r + 0.07)**2))
    out = np.empty_like(pos)
    if qy == 1.0 and qz == 1.0:
        u = r / rs_h
        fh_a = -G_KPC_MYR * (5.4e11 * fh) * (np.log(1.0 + u) - u / (1.0 + u)) / (r2 * r)
        f_xy = fd + fbn + fh_a
        out[..., 0] = f_xy * x
        out[..., 1] = f_xy * y
        out[..., 2] = (fd * (az / zb) + fbn + fh_a) * z
    else:
        f_xy0 = fd + fbn
        out[..., 0] = f_xy0 * x
        out[..., 1] = f_xy0 * y
        out[..., 2] = (fd * (az / zb) + fbn) * z
        m2 = x*x + (y/qy)**2 + (z/qz)**2 + 1e-18; m = np.sqrt(m2)
        u = m / rs_h
        fh_a = -G_KPC_MYR * (5.4e11 * fh) * (np.log(1.0 + u) - u / (1.0 + u)) / (m2 * m)
        out[..., 0] += fh_a * x
        out[..., 1] += fh_a * y / (qy * qy)
        out[..., 2] += fh_a * z / (qz * qz)
    if lmc_pos is not None:
        dlx = x - lmc_pos[0]; dly = y - lmc_pos[1]; dlz = z - lmc_pos[2]
        rl = np.sqrt(dlx*dlx + dly*dly + dlz*dlz + 1e-12)
        fl = -G_KPC_MYR * 1.5e11 / (rl * (rl + 17.1)**2)
        rl0 = np.sqrt(lmc_pos[0]**2 + lmc_pos[1]**2 + lmc_pos[2]**2 + 1e-12)
        fl0 = -G_KPC_MYR * 1.5e11 / (rl0 * (rl0 + 17.1)**2)
        out[..., 0] += fl*dlx + fl0*lmc_pos[0]
        out[..., 1] += fl*dly + fl0*lmc_pos[1]
        out[..., 2] += fl*dlz + fl0*lmc_pos[2]
    return out

def mw_hess_vec_fd(pos):
    """Finite-difference 3x3 tidal Hessian (reference cross-check for analytic mw_hess_vec)."""
    eps = 1e-3
    N = pos.shape[0]
    H = np.empty((N, 3, 3), dtype=np.float64)
    for j in range(3):
        p_p = pos.copy(); p_p[:, j] += eps
        p_m = pos.copy(); p_m[:, j] -= eps
        H[:, :, j] = (mw_acc_vec(p_p) - mw_acc_vec(p_m)) / (2.0 * eps)
    return H

def mw_hess_vec(pos):
    """Exact analytic vectorized 3x3 tidal Hessian H_ij = da_i/dx_j for static MW2022."""
    x = pos[:, 0]; y = pos[:, 1]; z = pos[:, 2]
    R2 = x*x + y*y; z2 = z*z
    zb = np.sqrt(z2 + 0.28*0.28)
    az = 3.0 + zb
    D = R2 + az*az; invD = 1.0 / D
    fd = -G_KPC_MYR * 6.8e10 * (invD * np.sqrt(invD))
    gd = -3.0 * fd * invD
    szz = (az / zb) * z

    r2 = R2 + z2 + 1e-18; r = np.sqrt(r2)
    inv_r = 1.0 / r; inv_r2 = 1.0 / r2

    rc1 = r + 1.0; inv_rc1 = 1.0 / rc1
    f1 = -G_KPC_MYR * 5.0e9 * inv_r * inv_rc1 * inv_rc1
    g1 = -f1 * (3.0*r + 1.0) * inv_r2 * inv_rc1

    rc2 = r + 0.07; inv_rc2 = 1.0 / rc2
    f2 = -G_KPC_MYR * 1.71e9 * inv_r * inv_rc2 * inv_rc2
    g2 = -f2 * (3.0*r + 0.07) * inv_r2 * inv_rc2

    u = r / 15.62; inv_1pu = 1.0 / (1.0 + u)
    fh = -G_KPC_MYR * 5.4e11 * (np.log(1.0 + u) - u * inv_1pu) * inv_r2 * inv_r
    gh = -3.0 * fh * inv_r2 - G_KPC_MYR * 5.4e11 * (u * u * inv_1pu * inv_1pu) * inv_r2 * inv_r2 * inv_r

    f_sph = f1 + f2 + fh; g_sph = g1 + g2 + gh
    f_xy = fd + f_sph; g_xy = gd + g_sph
    H = np.empty((pos.shape[0], 3, 3), dtype=np.float64)
    H[:, 0, 0] = f_xy + g_xy * x * x
    H[:, 1, 1] = f_xy + g_xy * y * y
    H[:, 2, 2] = fd * (1.0 + 3.0 * (0.28*0.28) / (zb*zb*zb)) + f_sph + gd * szz * szz + g_sph * z2
    h_xy = g_xy * x * y
    h_xz = gd * x * szz + g_sph * x * z
    h_yz = gd * y * szz + g_sph * y * z
    H[:, 0, 1] = h_xy; H[:, 1, 0] = h_xy
    H[:, 0, 2] = h_xz; H[:, 2, 0] = h_xz
    H[:, 1, 2] = h_yz; H[:, 2, 1] = h_yz
    return H

def integrate_orbit_single(w0, t0, t1, nsteps, growing=False, qy=1.0, qz=1.0, lmc_traj=None):
    dt = (t1 - t0) / nsteps
    traj = np.empty((nsteps + 1, 6), dtype=np.float64)
    x = w0[:3].copy(); v = w0[3:].copy()
    traj[0] = w0
    t = t0
    lp = lmc_traj[0] if lmc_traj is not None else None
    a = mw_acc_vec(x, t, growing, qy, qz, lp)
    for i in range(nsteps):
        v = v + 0.5 * dt * a
        x = x + dt * v
        t = t0 + (i + 1) * dt
        lp = lmc_traj[i + 1] if lmc_traj is not None else None
        a = mw_acc_vec(x, t, growing, qy, qz, lp)
        v = v + 0.5 * dt * a
        traj[i + 1, :3] = x; traj[i + 1, 3:] = v
    return traj

def make_lmc_traj(t_age, nsteps, growing=False, qy=1.0, qz=1.0):
    w_lmc0 = np.array([-0.6, -41.3, -27.1,
                       -69.9*KMS_TO_KPC_MYR, -221.7*KMS_TO_KPC_MYR, 214.2*KMS_TO_KPC_MYR])
    orb_b = integrate_orbit_single(w_lmc0, 0.0, -t_age, nsteps, growing, qy, qz, None)
    return np.ascontiguousarray(orb_b[::-1, :3])

def sim_to_gd1_obs(xv):
    """Vectorized mapping (..., 6) -> (phi1 [deg], phi2 [deg], dist [kpc], v_gsr [km/s])."""
    r_gc = xv[..., :3]
    v_gc = xv[..., 3:] * KPC_MYR_TO_KMS
    q_icrs = (r_gc @ H_GAL + np.array([_D_GC, 0.0, 0.0])) @ R_GAL
    dist = np.linalg.norm(q_icrs, axis=-1)
    u_icrs = q_icrs / np.maximum(dist[..., None], 1e-18)
    g = u_icrs @ R_GD1.T
    phi1 = np.rad2deg(np.arctan2(g[..., 1], g[..., 0]))
    phi2 = np.rad2deg(np.arcsin(np.clip(g[..., 2], -1.0, 1.0)))
    d_hat_gc = u_icrs @ M_ICRS2GC.T
    v_gsr = np.sum(v_gc * d_hat_gc, axis=-1)
    return phi1, phi2, dist, v_gsr

def build_stream_base(prog_today, age_gyr, Msat, N_arm=200, dt=1.0, growing=False,
                      qy=1.0, qz=1.0, lmc_on=False, seed=42):
    t_age = age_gyr * 1000.0
    nsteps = int(round(t_age / dt))
    lmc_fwd = make_lmc_traj(t_age, nsteps, growing, qy, qz) if lmc_on else None
    lmc_bwd = np.ascontiguousarray(lmc_fwd[::-1]) if lmc_on else None
    orb_b = integrate_orbit_single(prog_today, 0.0, -t_age, nsteps, growing, qy, qz, lmc_bwd)
    prog_fwd = integrate_orbit_single(orb_b[-1], -t_age, 0.0, nsteps, growing, qy, qz, lmc_fwd)

    rng = np.random.default_rng(seed)
    strip_arm = np.linspace(0, nsteps - 1, N_arm).astype(np.int64)
    strip_step = np.concatenate([strip_arm, strip_arm])
    N = 2 * N_arm
    draws = rng.multivariate_normal(CHEN25_MEAN, CHEN25_COV, size=N)
    init_xv = np.empty((N, 6), dtype=np.float64)
    deg2rad = np.pi / 180.0
    for idx in range(N):
        arm = -1.0 if idx < N_arm else 1.0
        s = strip_step[idx]; t_s = -t_age + s * dt
        xp = prog_fwd[s, :3]; vp = prog_fwd[s, 3:]
        r = np.linalg.norm(xp)
        xhat = xp / r; L = np.cross(xp, vp); zhat = L / np.linalg.norm(L)
        yhat = vp - np.dot(vp, xhat)*xhat; yhat /= np.linalg.norm(yhat)
        om = np.linalg.norm(L) / (r*r)
        eps = 1e-4
        lp = lmc_fwd[s] if lmc_on else None
        ap = mw_acc_vec(xp + eps*xhat, t_s, growing, qy, qz, lp)
        am = mw_acc_vec(xp - eps*xhat, t_s, growing, qy, qz, lp)
        d2 = -np.dot(ap - am, xhat) / (2.0 * eps)
        rt = (G_KPC_MYR * Msat / max(om*om - d2, 1e-12))**(1.0/3.0)
        Dr = max(draws[idx, 0], 0.2) * rt
        vesc = np.sqrt(2.0 * G_KPC_MYR * Msat / Dr)
        Dv = draws[idx, 3] * vesc
        phi = draws[idx, 1]*deg2rad; theta = draws[idx, 2]*deg2rad
        alpha = draws[idx, 4]*deg2rad; beta = draws[idx, 5]*deg2rad
        dx_xy = (Dr*np.cos(theta)*np.cos(phi))*xhat + (Dr*np.cos(theta)*np.sin(phi))*yhat
        dx_z = (Dr*np.sin(theta))*zhat
        dv_xy = (Dv*np.cos(beta)*np.cos(alpha))*xhat + (Dv*np.cos(beta)*np.sin(alpha))*yhat
        dv_z = (Dv*np.sin(beta))*zhat
        init_xv[idx, :3] = xp + arm * dx_xy + dx_z
        init_xv[idx, 3:] = vp + arm * dv_xy + dv_z

    # Vectorized unperturbed integration (all N particles simultaneously; post-release orbits in MW host
    # per Nibauer+25 App. B since Chen+25 release velocities already calibrate for progenitor self-gravity)
    x = init_xv[:, :3].copy(); v = init_xv[:, 3:].copy()
    act = (strip_step == 0)
    t = -t_age
    lp = lmc_fwd[0] if lmc_on else None
    a = mw_acc_vec(x, t, growing, qy, qz, lp)
    for s in range(nsteps):
        if np.any(act):
            v[act] += 0.5 * dt * a[act]
            x[act] += dt * v[act]
        s1 = s + 1
        t = -t_age + s1 * dt
        new_p = (strip_step == s1)
        if np.any(new_p):
            act[new_p] = True
        lp = lmc_fwd[s1] if lmc_on else None
        a[act] = mw_acc_vec(x[act], t, growing, qy, qz, lp)
        old_act = act & (~new_p)
        v[old_act] += 0.5 * dt * a[old_act]
    xv0 = np.hstack([x, v])
    p1, p2, dist, vgsr = sim_to_gd1_obs(xv0)
    mfit = (p1 > -65) & (p1 < 5) & (np.abs(p2) < 5)
    for _ in range(3):
        pv = np.poly1d(np.polyfit(p1[mfit], vgsr[mfit], 4))
        pp = np.poly1d(np.polyfit(p1[mfit], p2[mfit], 4))
        mfit = (p1 > -65) & (p1 < 5) & (np.abs(vgsr - pv(p1)) < 20) & (np.abs(p2 - pp(p1)) < 4)
    pv = np.poly1d(np.polyfit(p1[mfit], vgsr[mfit], 4))
    pp = np.poly1d(np.polyfit(p1[mfit], p2[mfit], 4))

    def seg_len(lo, hi, nb=20):
        edges = np.linspace(lo, hi, nb + 1)
        pts = [np.mean(xv0[(p1 >= edges[j]) & (p1 < edges[j + 1]), :3], axis=0)
               for j in range(nb) if np.sum((p1 >= edges[j]) & (p1 < edges[j + 1])) >= 2]
        return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))

    l_seg = seg_len(-75, 15, 20)
    l_all = seg_len(float(np.percentile(p1, 1)), float(np.percentile(p1, 99)), 20)
    return dict(prog_fwd=prog_fwd, lmc_fwd=lmc_fwd, t_age=t_age, nsteps=nsteps, dt=dt,
                strip_step=strip_step, init_xv=init_xv, xv0=xv0, p1=p1, p2=p2, vgsr=vgsr,
                pv=pv, pp=pp, Msat=Msat, l_seg=l_seg, l_all=l_all,
                growing=growing, qy=qy, qz=qz, lmc_on=lmc_on)

def compute_evo_rate(st, logM_lo=5.0, logM_hi=9.0, b_max_fac=5.0, gamma_gyr=0.0,
                     f_disk=1.0, evolve_sig=False, use_l_all=False):
    c0 = 2.02e-13; m0 = 2.52e7; alpha = 0.678; r_m2 = 199.0
    ts = np.linspace(-st['t_age'], 0.0, 240)
    idx = np.clip(np.round((ts + st['t_age'])/st['t_age']*(len(st['prog_fwd'])-1)).astype(int), 0, len(st['prog_fwd'])-1)
    r_orb = np.linalg.norm(st['prog_fwd'][idx, :3], axis=1)
    spatial = np.exp(-(2.0/alpha)*((r_orb/r_m2)**alpha - 1.0)) * np.exp(gamma_gyr*np.abs(ts)/1000.0) * f_disk
    l_eff = st['l_all'] if use_l_all else st['l_seg']
    l_t = l_eff * (ts + st['t_age']) / st['t_age']
    fh = 1.0/(1.0 + (np.abs(ts)/9500.0)**1.6) if evolve_sig else np.ones_like(ts)
    sig_t = 180.0 * np.sqrt(fh) * KMS_TO_KPC_MYR
    K_t = np.sqrt(2*np.pi) * sig_t * l_t * spatial
    int_Kt = float(np.trapezoid(K_t, ts))
    lm = np.linspace(logM_lo, logM_hi, 300)
    M = 10.0**lm
    rs_cyl = 1.05 * np.sqrt(M / 1e8)
    rd = int_Kt * (b_max_fac * rs_cyl) * c0 * (M/m0)**(-1.9) * M * np.log(10.0)
    N_tot = float(np.trapezoid(rd, lm))
    cdf_t = np.cumsum(K_t); cdf_t = (cdf_t - cdf_t[0]) / max(cdf_t[-1] - cdf_t[0], 1e-30)
    cdf_M = np.cumsum(rd); cdf_M = (cdf_M - cdf_M[0]) / max(cdf_M[-1] - cdf_M[0], 1e-30)
    return N_tot, ts, cdf_t, lm, cdf_M, int_Kt

def sample_batch_encounters(st, B, N_tot, ts, cdf_t, lm, cdf_M, rng, profile='vlii', A_r=1.0,
                            sig_ln_r=0.0, host_scatter=0.0, evolve_sig=False, b_max_fac=5.0,
                            shrink_b=False, phi1_bounds=(-75.0, 15.0)):
    """Sample encounters for B independent realizations simultaneously (fast vectorized orbit back-prop)."""
    if host_scatter > 0:
        n_eff = N_tot * np.exp(rng.normal(0.0, host_scatter, B) - 0.5*host_scatter**2)
    else:
        n_eff = np.full(B, N_tot)
    Ks = rng.poisson(n_eff)
    K_tot = int(np.sum(Ks))
    if K_tot == 0:
        return (np.zeros(0, dtype=np.int64), np.zeros((0,3)), np.zeros((0,3)),
                np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0, dtype=np.int64))
    sub_b = np.repeat(np.arange(B, dtype=np.int64), Ks)
    logM = np.interp(rng.random(K_tot), cdf_M, lm)
    M = 10.0**logM
    t_imp = np.interp(rng.random(K_tot), cdf_t, ts)
    rs_cyl = 1.05 * np.sqrt(M / 1e8)
    f_sc = np.exp(rng.normal(0.0, sig_ln_r, K_tot)) if sig_ln_r > 0 else np.ones(K_tot)
    if profile == 'vlii':
        rs = rs_cyl * A_r * f_sc
        is_tnfw = np.zeros(K_tot, dtype=np.int64)
        b_max = b_max_fac * (rs if shrink_b else rs_cyl)
    elif profile == 'ch26_tnfw':
        r50 = 0.4 * (M / 1e7)**0.4 * A_r * f_sc
        rs = r50 / X50_TNFW
        is_tnfw = np.ones(K_tot, dtype=np.int64)
        b_max = b_max_fac * rs_cyl
    elif profile == 'ch26_hern':
        r50 = 0.4 * (M / 1e7)**0.4 * A_r * f_sc
        rs = r50 / (1.0 + np.sqrt(2.0))
        is_tnfw = np.zeros(K_tot, dtype=np.int64)
        b_max = b_max_fac * rs_cyl
    else:
        raise ValueError(profile)
    b_imp = rng.uniform(0.0, b_max)
    p1_imp = rng.uniform(phi1_bounds[0], phi1_bounds[1], K_tot)
    ang = rng.uniform(0.0, 2*np.pi, K_tot)

    # Fast pre-integrated unperturbed stream patch table (19 phi1 bins x time grid!)
    # Avoids K_tot separate orbit integrations while matching exact back-integration to <0.02 kpc!
    if '_patch_pos' not in st:
        p1_nodes = np.linspace(-75.0, 15.0, 19)
        n_t = 201
        t_nodes = np.linspace(0.0, -st['t_age'], n_t)
        dt_p = -st['t_age'] / (n_t - 1)
        w_nodes = np.empty((len(p1_nodes), 6))
        for j, p1v in enumerate(p1_nodes):
            m = np.abs(st['p1'] - p1v) < 2.5
            if np.sum(m) < 3:
                idx = np.argsort(np.abs(st['p1'] - p1v))[:6]
                w_nodes[j] = np.mean(st['xv0'][idx], axis=0)
            else:
                w_nodes[j] = np.mean(st['xv0'][m], axis=0)
        # Integrate all 19 nodes backward simultaneously (substep=4 -> dt~10 Myr -> 10 substeps of 2-5 Myr)
        sub_n = max(1, int(round(abs(dt_p) / 2.0)))
        dt_s = dt_p / sub_n
        p_tr = np.empty((n_t, len(p1_nodes), 6))
        x_p = w_nodes[:, :3].copy(); v_p = w_nodes[:, 3:].copy()
        p_tr[0] = w_nodes
        lmc_bwd = st['lmc_fwd'][::-1] if st['lmc_on'] else None
        t_cur = 0.0
        lp = lmc_bwd[0] if st['lmc_on'] else None
        a_p = mw_acc_vec(x_p, t_cur, st['growing'], st['qy'], st['qz'], lp)
        for ti in range(n_t - 1):
            for _ in range(sub_n):
                v_p += 0.5 * dt_s * a_p
                x_p += dt_s * v_p
                t_cur += dt_s
                if st['lmc_on']:
                    s_l = min(st['nsteps'], int(round(abs(t_cur)/st['dt'])))
                    lp = lmc_bwd[s_l]
                a_p = mw_acc_vec(x_p, t_cur, st['growing'], st['qy'], st['qz'], lp)
                v_p += 0.5 * dt_s * a_p
            p_tr[ti + 1, :, :3] = x_p; p_tr[ti + 1, :, 3:] = v_p
        st['_patch_p1'] = p1_nodes
        st['_patch_t'] = t_nodes  # descending from 0 to -t_age
        st['_patch_tr'] = p_tr

    # Bilinear interpolation in (t_imp, p1_imp)
    p1_nodes = st['_patch_p1']; p_tr = st['_patch_tr']
    n_t = len(st['_patch_t']); n_p = len(p1_nodes)
    tf = np.clip(-t_imp / st['t_age'] * (n_t - 1), 0.0, n_t - 1.000001)
    ti0 = tf.astype(np.int64); wt_f = (tf - ti0)[:, None]
    pf = np.clip((p1_imp - p1_nodes[0]) / (p1_nodes[1] - p1_nodes[0]), 0.0, n_p - 1.000001)
    pi0 = pf.astype(np.int64); wp_f = (pf - pi0)[:, None]
    W0 = ((1-wt_f)*(1-wp_f)*p_tr[ti0, pi0] + (1-wt_f)*wp_f*p_tr[ti0, pi0+1]
          + wt_f*(1-wp_f)*p_tr[ti0+1, pi0] + wt_f*wp_f*p_tr[ti0+1, pi0+1])
    xs = W0[:, :3]; vs = W0[:, 3:]
    T = vs / np.linalg.norm(vs, axis=1, keepdims=True)
    B_vec = np.cross(xs, vs); B_vec /= np.linalg.norm(B_vec, axis=1, keepdims=True)
    N_vec = np.cross(B_vec, T)
    if evolve_sig:
        fh = 1.0 / (1.0 + (np.abs(t_imp) / 9500.0)**1.6)
        sig = 180.0 * np.sqrt(fh) * KMS_TO_KPC_MYR
    else:
        sig = np.full(K_tot, 180.0 * KMS_TO_KPC_MYR)
    v_par = rng.normal(0.0, 1.0, K_tot) * sig
    sgn = np.where(rng.random(K_tot) < 0.5, 1.0, -1.0)
    w_perp = np.sqrt(rng.chisquare(3.0, K_tot)) * sig * sgn
    ca = np.cos(ang)[:, None]; sa = np.sin(ang)[:, None]
    v0s = v_par[:, None]*T + w_perp[:, None]*(-N_vec*sa + B_vec*ca)
    x0s = xs + b_imp[:, None]*(N_vec*ca + B_vec*sa)
    return sub_b, x0s, v0s, t_imp, M, rs, is_tnfw

def integrate_batch_nl(st, B, sub_b, sub_x0, sub_v0, sub_t0, sub_m, sub_rs, sub_is_tnfw,
                       t_window=100.0, dt_int=2.0):
    """Pure-NumPy vectorized DIRECT 6D NONLINEAR leapfrog across B realizations x N particles!"""
    t_age = st['t_age']
    nsteps = int(round(t_age / dt_int))
    dt = t_age / nsteps
    half_dt = 0.5 * dt
    N = st['init_xv'].shape[0]
    strip_s = np.clip(np.round(st['strip_step'] * (st['dt'] / dt)).astype(np.int64), 0, nsteps - 1)
    # Sort particles by strip_s so the active particle set is always a zero-copy prefix view [:na]
    p_ord = np.argsort(strip_s, kind='mergesort')
    p_inv = np.empty(N, dtype=np.int64)
    p_inv[p_ord] = np.arange(N, dtype=np.int64)
    na_at = np.searchsorted(strip_s[p_ord], np.arange(nsteps + 1), side='right')

    # Resample lmc_fwd onto dt grid
    idx_g = np.clip(np.round(np.linspace(0, st['nsteps'], nsteps + 1)).astype(np.int64), 0, st['nsteps'])
    lmc_g = st['lmc_fwd'][idx_g] if st['lmc_on'] else None

    # Pre-bucket active subhalos per step (pre-sorted by realization index b & pre-sliced for zero-overhead reduceat)
    K = len(sub_m)
    active_by_step = [[] for _ in range(nsteps + 1)]
    if K > 0:
        s_lo = np.clip(np.floor((sub_t0 - t_window + t_age) / dt).astype(np.int64), 0, nsteps)
        s_hi = np.clip(np.ceil((sub_t0 + t_window + t_age) / dt).astype(np.int64), 0, nsteps)
        for k in range(K):
            if sub_m[k] > 0.0:
                for s in range(int(s_lo[k]), int(s_hi[k]) + 1):
                    active_by_step[s].append(k)
    active_arr = []
    for lst in active_by_step:
        if lst:
            ks = np.array(lst, dtype=np.int64)
            ord_k = np.argsort(sub_b[ks], kind='mergesort')
            ks = ks[ord_k]
            bs = sub_b[ks]
            uniq_b, idx_u = np.unique(bs, return_index=True)
            it_k = sub_is_tnfw[ks]
            mode_k = 0 if np.all(it_k == 0) else (1 if np.all(it_k == 1) else 2)
            active_arr.append((bs, uniq_b, idx_u, sub_t0[ks], sub_x0[ks], sub_v0[ks],
                               sub_m[ks][:, None], sub_rs[ks][:, None], it_k, mode_k))
        else:
            active_arr.append(None)

    init_ord = st['init_xv'][p_ord]
    x = np.broadcast_to(init_ord[None, :, :3], (B, N, 3)).copy()
    v = np.broadcast_to(init_ord[None, :, 3:], (B, N, 3)).copy()
    growing, qy, qz = st['growing'], st['qy'], st['qz']

    def eval_acc(xa, s_idx, t_cur):
        lp = lmc_g[s_idx] if lmc_g is not None else None
        acc = mw_acc_vec(xa, t_cur, growing, qy, qz, lp)
        entry = active_arr[s_idx]
        if entry is not None:
            bs, uniq_b, idx_u, t0_k, x0_k, v0_k, m_k, rs_k, it_k, mode_k = entry
            dtk = t_cur - t0_k
            sx = x0_k + v0_k * dtk[:, None]
            dx = xa[bs] - sx[:, None, :]  # (M_act, Na, 3)
            r2 = dx[..., 0]*dx[..., 0] + dx[..., 1]*dx[..., 1] + dx[..., 2]*dx[..., 2] + 1e-12
            r = np.sqrt(r2)
            if mode_k == 0:
                fac = -G_KPC_MYR * m_k / (r * (r + rs_k)**2)
            elif mode_k == 1:
                fac = -G_KPC_MYR * m_k * (I_tnfw(r / rs_k, TAU_TNFW) / I_INF_TNFW) / (r2 * r)
            else:
                fac = np.where(it_k[:, None] == 1,
                               -G_KPC_MYR * m_k * (I_tnfw(r / rs_k, TAU_TNFW) / I_INF_TNFW) / (r2 * r),
                               -G_KPC_MYR * m_k / (r * (r + rs_k)**2))
            acc[uniq_b] += np.add.reduceat(fac[:, :, None] * dx, idx_u, axis=0)
        return acc

    a_full = np.zeros((B, N, 3), dtype=np.float64)
    na = int(na_at[0])
    if na > 0:
        a_full[:, :na, :] = eval_acc(x[:, :na, :], 0, -t_age)
    for s in range(nsteps):
        if na > 0:
            v[:, :na, :] += half_dt * a_full[:, :na, :]
            x[:, :na, :] += dt * v[:, :na, :]
        s1 = s + 1
        t1 = -t_age + s1 * dt
        na_old = na
        na = int(na_at[s1])
        if na > 0:
            a_full[:, :na, :] = eval_acc(x[:, :na, :], s1, t1)
        if na_old > 0:
            v[:, :na_old, :] += half_dt * a_full[:, :na_old, :]
    out = np.empty((B, N, 6), dtype=np.float64)
    out[:, :, :3] = x[:, p_inv, :]
    out[:, :, 3:] = v[:, p_inv, :]
    return out  # (B, N, 6)

def integrate_batch_cart_linear(st, B, sub_b, sub_x0, sub_v0, sub_t0, sub_m, sub_rs,
                                t_window=100.0, dt_int=2.0):
    """Pure-NumPy vectorized EXACT StreamSculptor Cartesian linear perturbation theory
    (Nibauer+25 Eqs. 14-18: d(qx)/dt = px, d(px)/dt = -T(x0)@qx + sum_k a_pert_k(x0, t))."""
    t_age = st['t_age']
    nsteps = int(round(t_age / dt_int))
    dt = t_age / nsteps
    N = st['init_xv'].shape[0]
    strip_s = np.clip(np.round(st['strip_step'] * (st['dt'] / dt)).astype(np.int64), 0, nsteps - 1)
    idx_g = np.clip(np.round(np.linspace(0, st['nsteps'], nsteps + 1)).astype(np.int64), 0, st['nsteps'])
    prog_g = st['prog_fwd'][idx_g, :3]
    Msat = st['Msat']

    K = len(sub_m)
    active_by_step = [[] for _ in range(nsteps + 1)]
    if K > 0:
        s_lo = np.clip(np.floor((sub_t0 - t_window + t_age) / dt).astype(np.int64), 0, nsteps)
        s_hi = np.clip(np.ceil((sub_t0 + t_window + t_age) / dt).astype(np.int64), 0, nsteps)
        for k in range(K):
            if sub_m[k] > 0.0:
                for s in range(int(s_lo[k]), int(s_hi[k]) + 1):
                    active_by_step[s].append(k)
    active_arr = [np.array(lst, dtype=np.int64) if lst else None for lst in active_by_step]

    x0 = st['init_xv'][:, :3].copy(); v0 = st['init_xv'][:, 3:].copy()
    qx = np.zeros((B, N, 3), dtype=np.float64)
    px = np.zeros((B, N, 3), dtype=np.float64)
    act = (strip_s == 0)

    a0_full = np.zeros((N, 3)); pa_full = np.zeros((B, N, 3))
    if np.any(act):
        xa = x0[act]
        a0_full[act] = mw_acc_vec(xa)
        H = mw_hess_vec(xa)
        pa = np.einsum('nij,bnj->bni', H, qx[:, act, :])
        ks = active_arr[0]
        if ks is not None:
            dtk = -t_age - sub_t0[ks]
            sx = sub_x0[ks] + sub_v0[ks] * dtk[:, None]
            dx = xa[None, :, :] - sx[:, None, :]
            r = np.sqrt(np.sum(dx*dx, axis=2) + 1e-12)
            fac = -G_KPC_MYR * sub_m[ks][:, None] / (r * (r + sub_rs[ks][:, None])**2)
            np.add.at(pa, sub_b[ks], fac[:, :, None] * dx)
        pa_full[:, act, :] = pa

    for s in range(nsteps):
        if np.any(act):
            v0[act] += 0.5 * dt * a0_full[act]
            x0[act] += dt * v0[act]
            px[:, act, :] += 0.5 * dt * pa_full[:, act, :]
            qx[:, act, :] += dt * px[:, act, :]
        s1 = s + 1
        t1 = -t_age + s1 * dt
        new_p = (strip_s == s1)
        old_act = act.copy()
        if np.any(new_p):
            act[new_p] = True
        if np.any(act):
            xa = x0[act]
            a0_full[act] = mw_acc_vec(xa)
            H = mw_hess_vec(xa)
            pa = np.einsum('nij,bnj->bni', H, qx[:, act, :])
            ks = active_arr[s1]
            if ks is not None:
                dtk = t1 - sub_t0[ks]
                sx = sub_x0[ks] + sub_v0[ks] * dtk[:, None]
                dx = xa[None, :, :] - sx[:, None, :]
                r = np.sqrt(np.sum(dx*dx, axis=2) + 1e-12)
                fac = -G_KPC_MYR * sub_m[ks][:, None] / (r * (r + sub_rs[ks][:, None])**2)
                np.add.at(pa, sub_b[ks], fac[:, :, None] * dx)
            pa_full[:, act, :] = pa
        if np.any(old_act):
            v0[old_act] += 0.5 * dt * a0_full[old_act]
            px[:, old_act, :] += 0.5 * dt * pa_full[:, old_act, :]
    return np.concatenate([x0[None, :, :] + qx, v0[None, :, :] + px], axis=2)

def measure_batch(xv_batch, pv, pp):
    """Measure 3-bin sv_all, sv_thin (|dp2|<0.75), sw_all, and counts for shape (B, N, 6)."""
    B = xv_batch.shape[0]
    p1, p2, _, vgsr = sim_to_gd1_obs(xv_batch)
    dv = vgsr - pv(p1); dp2 = p2 - pp(p1)
    sv_all = np.full((B, 3), -1.0); sv_thin = np.full((B, 3), -1.0)
    sw_all = np.full((B, 3), 99.0); cnt_all = np.zeros((B, 3), dtype=np.int64)
    for b in range(B):
        for j, (lo, hi) in enumerate([(-60,-40), (-40,-20), (-20,0)]):
            ma = (p1[b] >= lo) & (p1[b] < hi) & (np.abs(dv[b]) < 30.0)
            mt = ma & (np.abs(dp2[b]) < 0.75)
            na = int(np.sum(ma)); cnt_all[b, j] = na
            if na >= 5:
                sv_all[b, j] = np.std(dv[b, ma], ddof=1)
                sw_all[b, j] = np.std(dp2[b, ma], ddof=1)
            if np.sum(mt) >= 5:
                sv_thin[b, j] = np.std(dv[b, mt], ddof=1)
    return sv_all, sv_thin, sw_all, cnt_all

# ==============================================================================
# Observational Posteriors & Scoring Helpers
# ==============================================================================
def eval_fig10_pdf(x, bin_idx):
    e = NIB26_FIG10_EDGES[bin_idx]
    h = NIB26_FIG10_HEIGHTS[bin_idx]
    h = h / np.sum(h * np.diff(e))
    idx = np.searchsorted(e, x, side='right') - 1
    out = np.zeros_like(x, dtype=np.float64)
    m = (idx >= 0) & (idx < len(h))
    out[m] = h[idx[m]]
    return out

def eval_splitnorm_pdf(x, bin_idx):
    params = [(1.7, 1.2, 1.2), (4.8, 1.2, 0.7), (3.7, 1.8, 1.2)]
    mu, slo, shi = params[bin_idx]
    g = np.linspace(0.0, 15.0, 3000)
    pg = np.exp(-0.5*((g - mu)/np.where(g < mu, slo, shi))**2)
    norm = np.trapezoid(pg, g)
    s = np.where(x < mu, slo, shi)
    return np.where(x >= 0.0, np.exp(-0.5*((x - mu)/s)**2) / norm, 0.0)

def decode_desi_545():
    raw = zlib.decompress(base64.b85decode(DESI_545_B85.encode('ascii')))
    mat = np.frombuffer(raw, dtype='<f4').reshape(545, 11).astype(np.float64)
    names = ['phi1', 'DELTA_PHI2', 'DELTA_VGSR', 'V_ERR', 'DELTA_PM_PHI1', 'DELTA_PM_PHI2',
             'PM_PHI1_ERR', 'PM_PHI2_ERR', 'FEH', 'P_THIN', 'P_COCOON']
    return {nm: mat[:, i] for i, nm in enumerate(names)}

def build_all_obs_posteriors():
    d = decode_desi_545()
    phi1, dphi2, dv, verr = d['phi1'], d['DELTA_PHI2'], d['DELTA_VGSR'], d['V_ERR']
    dpm1, dpm2, pm1e, pm2e = d['DELTA_PM_PHI1'], d['DELTA_PM_PHI2'], d['PM_PHI1_ERR'], d['PM_PHI2_ERR']
    feh, p_thin, p_coc = d['FEH'], d['P_THIN'], d['P_COCOON']

    # 100% velocity-blind 3D astrometric posterior using Jarvis+26 Table 5 astrometric GMM
    conv = 4.74047 * 7.75  # mas/yr -> km/s at d_mid = 7.75 kpc
    vpm1, epm1 = dpm1 * conv, pm1e * conv
    vpm2, epm2 = dpm2 * conv, pm2e * conv
    g1 = lambda x, mu, s: np.exp(-0.5*((x - mu)/s)**2) / (np.sqrt(2*np.pi)*s)
    Lt = g1(dphi2, -0.01, 0.23) * g1(vpm1, 0.28, np.hypot(2.63, epm1)) * g1(vpm2, 0.39, np.hypot(0.70, epm2))
    Lc = g1(dphi2,  0.55, 2.18) * g1(vpm1,-6.02, np.hypot(41.40, epm1)) * g1(vpm2,-0.29, np.hypot(3.55, epm2))
    Lb = 1.0 / (12.0 * (4.0*conv) * (4.0*conv))
    denom = 0.60*Lt + 0.30*Lc + 0.10*Lb
    wt = 0.60*Lt / denom; wc = 0.30*Lc / denom; wb = 1.0 - wt - wc

    # Cocoon fraction inside thin sky aperture (|dphi2|<0.75, P_GD1>=0.75) in Bin 1 [-40,-20]
    m_b1_sky = (p_thin + p_coc >= 0.75) & (np.abs(dphi2) < 0.75) & (phi1 >= -40) & (phi1 < -20)
    coc_frac_b1 = float(np.mean(wc[m_b1_sky]))
    coc_n_b1 = float(np.sum(wc[m_b1_sky]))
    tot_n_b1 = int(np.sum(m_b1_sky))

    sg = np.linspace(0.0, 15.0, 601)
    mus = np.linspace(-3.0, 3.0, 25)

    def post_1c(mask, sb):
        out = []; meds = []
        for lo, hi in [(-60,-40), (-40,-20), (-20,0)]:
            m = mask & (phi1 >= lo) & (phi1 < hi)
            dd, ee = dv[m], verr[m]
            var = sg[:, None]**2 + sb**2 + ee[None, :]**2
            inv_v = 1.0 / var; wsum = np.sum(inv_v, axis=1)
            mu_hat = np.sum(inv_v * dd[None, :], axis=1) / wsum
            ll = -0.5*np.sum(np.log(var) + (dd[None,:] - mu_hat[:,None])**2 * inv_v, axis=1) - 0.5*np.log(wsum)
            lp = ll - 0.5*(sg/10.0)**2; lp -= np.max(lp)
            p = np.exp(lp); p /= np.trapezoid(p, sg)
            cdf = np.cumsum(p)*(sg[1]-sg[0]); cdf /= cdf[-1]
            q16, q50, q84 = np.interp([0.16, 0.50, 0.84], cdf, sg)
            out.append(p); meds.append((q50, q50-q16, q84-q50, int(len(dd))))
        return out, meds

    def post_astro_mix(mask, sb):
        out = []; meds = []
        for lo, hi in [(-60,-40), (-40,-20), (-20,0)]:
            m = mask & (phi1 >= lo) & (phi1 < hi)
            dd, ee, w_t, w_c, w_b = dv[m], verr[m], wt[m], wc[m], wb[m]
            c_coc = w_c * np.exp(-0.5*((dd - 0.75)**2)/(6.05**2 + ee**2)) / np.sqrt(2*np.pi*(6.05**2 + ee**2))
            c_bg  = w_b / 60.0
            lp = np.empty(len(sg))
            for k, s in enumerate(sg):
                v = s*s + sb*sb + ee*ee
                lt = w_t[None,:] * np.exp(-0.5*((dd[None,:]-mus[:,None])**2)/v[None,:]) / np.sqrt(2*np.pi*v[None,:])
                ll_m = np.sum(np.log(np.maximum(lt + c_coc[None,:] + c_bg[None,:], 1e-300)), axis=1)
                mm = np.max(ll_m)
                lp[k] = mm + np.log(np.mean(np.exp(ll_m - mm))) - 0.5*(s/10.0)**2
            lp -= np.max(lp); p = np.exp(lp); p /= np.trapezoid(p, sg)
            cdf = np.cumsum(p)*(sg[1]-sg[0]); cdf /= cdf[-1]
            q16, q50, q84 = np.interp([0.16, 0.50, 0.84], cdf, sg)
            out.append(p); meds.append((q50, q50-q16, q84-q50, int(len(dd))))
        return out, meds

    obs = {}
    obs['D1_Nib26_Fig10'] = ('fig10', None)
    obs['D1s_SplitNorm'] = ('split', None)
    p2, m2 = post_1c((p_thin + p_coc >= 0.75) & (np.abs(dphi2) < 0.75), 0.5)
    obs['D2_DESI_ThinSky_sb05'] = ('grid', (sg, p2))
    p3, m3 = post_astro_mix((verr < 5.0) & (feh > -3.0) & (feh < -1.8), 0.5)
    obs['D3_DESI_AstroVB_sb05'] = ('grid', (sg, p3))
    p3b, m3b = post_astro_mix((verr < 5.0) & (feh > -3.0) & (feh < -1.8), 1.0)
    obs['D3b_DESI_AstroVB_sb10'] = ('grid', (sg, p3b))
    p4, m4 = post_1c((p_thin >= 0.75), 0.5)
    obs['D4_DESI_Pthin75_sb05'] = ('grid', (sg, p4))
    p4b, m4b = post_1c((p_thin >= 0.75), 2.6)
    obs['D4b_DESI_Pthin75_sb26'] = ('grid', (sg, p4b))
    meta = dict(coc_frac_b1=coc_frac_b1, coc_n_b1=coc_n_b1, tot_n_b1=tot_n_b1,
                m2=m2, m3=m3, m3b=m3b, m4=m4, m4b=m4b)
    return obs, meta

def eval_obs_pdf(obs_spec, x, bin_idx):
    kind, data = obs_spec
    if kind == 'fig10': return eval_fig10_pdf(x, bin_idx)
    if kind == 'split': return eval_splitnorm_pdf(x, bin_idx)
    sg, plist = data
    return np.interp(x, sg, plist[bin_idx], left=0.0, right=0.0)

PERMS = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]
def score_weights(sv, sw, cnt, obs_spec):
    c_max = np.max(cnt, axis=1); c_min = np.min(cnt, axis=1)
    valid = np.all(sv >= 0.0, axis=1) & (sw[:, 1] < 0.75) & (c_max > 0) & (c_min >= 0.30 * c_max)
    pe = np.zeros((len(sv), 3, 3))
    for ob in range(3):
        for sb in range(3):
            pe[:, sb, ob] = eval_obs_pdf(obs_spec, sv[:, sb], ob)
    w = np.zeros(len(sv))
    for prm in PERMS:
        w += pe[:, prm[0], 0] * pe[:, prm[1], 1] * pe[:, prm[2], 2]
    return np.where(valid, w / 6.0, 0.0)

def weighted_quantiles(vals, weights, qs):
    order = np.argsort(vals)
    v = vals[order]; w = weights[order]
    cw = np.cumsum(w); cw /= max(cw[-1], 1e-30)
    return np.interp(qs, cw, v)

# ==============================================================================
# Pure-NumPy Vectorized 6x3 Symplectic Backward Adjoint + SciPy-Sparse Engine
# ==============================================================================
AR_GRID = np.array([0.10, 0.14, 0.20, 0.28, 0.40, 0.56, 0.76, 1.00, 1.41, 2.00], dtype=np.float64)
LOG_AR_GRID = np.log10(AR_GRID)
MASS_EDGES = np.array([5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0], dtype=np.float64)
MASS_CENTERS = 0.5 * (MASS_EDGES[:-1] + MASS_EDGES[1:])

def compute_6x3_adjoint_vec(final_xv, strip_t, t_age, dt=1.0, M_slices=61):
    """Vectorized pure-NumPy symplectic backward adjoint for N particles simultaneously."""
    N = final_xv.shape[0]
    nsteps = int(round(t_age / dt))
    dt = t_age / nsteps
    t_slices = np.linspace(-t_age, 0.0, M_slices)
    slice_step = np.round((0.0 - t_slices) / dt).astype(np.int64)

    pos_s = np.empty((M_slices, N, 3), dtype=np.float64)
    vel_s = np.empty((M_slices, N, 3), dtype=np.float64)
    Mv_s  = np.empty((M_slices, N, 6, 3), dtype=np.float64)
    act_s = np.zeros((M_slices, N), dtype=bool)

    x = final_xv[:, :3].copy(); v = final_xv[:, 3:].copy()
    Jx = np.zeros((N, 6, 3), dtype=np.float64); Jx[:, 0, 0] = 1.0; Jx[:, 1, 1] = 1.0; Jx[:, 2, 2] = 1.0
    Jv = np.zeros((N, 6, 3), dtype=np.float64); Jv[:, 3, 0] = 1.0; Jv[:, 4, 1] = 1.0; Jv[:, 5, 2] = 1.0

    k_cur = M_slices - 1
    pos_s[k_cur] = x; vel_s[k_cur] = v; Mv_s[k_cur] = Jv; act_s[k_cur] = (0.0 >= strip_t)
    k_cur -= 1

    dt_b = -dt
    a = mw_acc_vec(x); H = mw_hess_vec(x)
    for bstep in range(1, nsteps + 1):
        Jx += 0.5 * dt * np.einsum('nri,nic->nrc', Jv, H)
        Jv += dt * Jx
        v += 0.5 * dt_b * a
        x += dt_b * v
        t = -bstep * dt
        a = mw_acc_vec(x)
        v += 0.5 * dt_b * a
        H = mw_hess_vec(x)
        Jx += 0.5 * dt * np.einsum('nri,nic->nrc', Jv, H)
        while k_cur >= 0 and bstep == slice_step[k_cur]:
            pos_s[k_cur] = x; vel_s[k_cur] = v; Mv_s[k_cur] = Jv; act_s[k_cur] = (t >= strip_t)
            k_cur -= 1
    return t_slices, pos_s, vel_s, Mv_s, act_s

def obs_jac_3x6_vec(xv):
    eps_x, eps_v = 1e-5, 1e-6
    N = xv.shape[0]
    J = np.empty((N, 3, 6), dtype=np.float64)
    for col in range(6):
        eps = eps_x if col < 3 else eps_v
        xp = xv.copy(); xp[:, col] += eps
        xm = xv.copy(); xm[:, col] -= eps
        p1p, p2p, _, vp = sim_to_gd1_obs(xp)
        p1m, p2m, _, vm = sim_to_gd1_obs(xm)
        dp1 = p1p - p1m
        dp1 = np.where(dp1 > 180.0, dp1 - 360.0, np.where(dp1 < -180.0, dp1 + 360.0, dp1))
        J[:, 0, col] = dp1 / (2.0 * eps)
        J[:, 1, col] = (p2p - p2m) / (2.0 * eps)
        J[:, 2, col] = (vp - vm) / (2.0 * eps)
    return J

def build_adjoint_cache(prog_today, age_gyr, Msat, N_arm=450, dt_adj=1.5, M_slices=51, seed=42):
    """Build base stream & symplectic backward adjoint ONCE so multiple subhalo physics models share it."""
    st = build_stream_base(prog_today, age_gyr, Msat, N_arm=N_arm, dt=1.0, seed=seed)
    m = (st['p1'] >= -82) & (st['p1'] <= 22) & (np.abs(st['p2'] - st['pp'](st['p1'])) < 4.0) & (np.abs(st['vgsr'] - st['pv'](st['p1'])) < 25.0)
    idx = np.where(m)[0]
    xv_k = np.ascontiguousarray(st['xv0'][idx])
    strip_t = -st['t_age'] + st['strip_step'][idx].astype(np.float64) * st['dt']
    t_slices, pos_s, vel_s, Mv_s, act_s = compute_6x3_adjoint_vec(xv_k, strip_t, st['t_age'], dt=dt_adj, M_slices=M_slices)
    p1_0 = st['p1'][idx]; dp2_0 = st['p2'][idx] - st['pp'](p1_0); dv_0 = st['vgsr'][idx] - st['pv'](p1_0)
    pv_der = np.polyder(st['pv'])(p1_0); pp_der = np.polyder(st['pp'])(p1_0)
    J_obs = obs_jac_3x6_vec(xv_k)
    J_obs[:, 1, :] -= pp_der[:, None] * J_obs[:, 0, :]
    J_obs[:, 2, :] -= pv_der[:, None] * J_obs[:, 0, :]
    Jv_track = np.einsum('pij,spjk->spik', J_obs, Mv_s)
    return dict(st=st, t_slices=t_slices, pos_s=pos_s, vel_s=vel_s, act_s=act_s,
                Jv_track=Jv_track, p1_0=p1_0, dp2_0=dp2_0, dv_0=dv_0)

def build_sparse_pool_from_cache(cache, profile='vlii', gamma_gyr=0.0, f_disk=1.0,
                                 sig_ln_r=0.0, evolve_sig=False, L_per_bin=140, seed=42):
    st = cache['st']; t_slices = cache['t_slices']; pos_s = cache['pos_s']; vel_s = cache['vel_s']
    act_s = cache['act_s']; Jv_track = cache['Jv_track']
    p1_0 = cache['p1_0']; dp2_0 = cache['dp2_0']; dv_0 = cache['dv_0']

    c0 = 2.02e-13; m0 = 2.52e7; alpha = 0.678
    ts_r = np.linspace(-st['t_age'], 0.0, 200)
    idx_t = np.clip(np.round((ts_r + st['t_age'])/st['t_age']*(len(st['prog_fwd'])-1)).astype(int), 0, len(st['prog_fwd'])-1)
    r_orb = np.linalg.norm(st['prog_fwd'][idx_t, :3], axis=1)
    spatial = np.exp(-(2.0/alpha)*((r_orb/199.0)**alpha - 1.0)) * np.exp(gamma_gyr*np.abs(ts_r)/1000.0) * f_disk
    fh_t = 1.0/(1.0 + (np.abs(ts_r)/9500.0)**1.6) if evolve_sig else np.ones_like(ts_r)
    K_t = np.sqrt(2*np.pi) * (180.0*np.sqrt(fh_t)*KMS_TO_KPC_MYR) * (st['l_seg']*(ts_r + st['t_age'])/st['t_age']) * spatial
    int_Kt = float(np.trapezoid(K_t, ts_r))
    cdf_t = np.cumsum(K_t); cdf_t = (cdf_t - cdf_t[0]) / (cdf_t[-1] - cdf_t[0])

    b_max_fac = 5.0
    lam_ref = np.zeros(8)
    for b in range(8):
        sub_lm = np.linspace(MASS_EDGES[b], MASS_EDGES[b+1], 50)
        M = 10.0**sub_lm
        rd = int_Kt * (b_max_fac * 1.05 * np.sqrt(M/1e8)) * c0 * (M/m0)**(-1.9) * M * np.log(10.0)
        lam_ref[b] = float(np.trapezoid(rd, sub_lm))

    rng = np.random.default_rng(seed + 500)
    Ms = len(t_slices); N = len(p1_0); NA = len(AR_GRID); L_tot = 8 * L_per_bin
    pool_flat = np.zeros((L_tot * NA, 3 * N), dtype=np.float32)

    for b in range(8):
        sub_lm = np.linspace(MASS_EDGES[b], MASS_EDGES[b+1], 64)
        M_s = 10.0**sub_lm
        rd = (1.05*np.sqrt(M_s/1e8)) * (M_s/m0)**(-1.9) * M_s
        scdf = np.cumsum(rd); scdf = (scdf - scdf[0]) / (scdf[-1] - scdf[0])
        M_draw = 10.0**np.interp(rng.random(L_per_bin), scdf, sub_lm)
        t_draw = np.interp(rng.random(L_per_bin), cdf_t, ts_r)
        s_draw = np.clip(np.round((t_draw + st['t_age'])/st['t_age']*(Ms-1)).astype(np.int64), 1, Ms-1)
        p1_draw = rng.uniform(-75.0, 15.0, L_per_bin)
        u_b = rng.random(L_per_bin)
        ang_d = rng.uniform(0.0, 2*np.pi, L_per_bin)
        f_sc = np.exp(rng.normal(0.0, sig_ln_r, L_per_bin)) if sig_ln_r > 0 else np.ones(L_per_bin)
        for j in range(L_per_bin):
            l_idx = b * L_per_bin + j
            si = int(s_draw[j])
            act = act_s[si]
            mm = act & (np.abs(p1_0 - p1_draw[j]) < 2.5)
            if np.sum(mm) < 3:
                ai = np.where(act)[0]
                if len(ai) == 0: si = Ms - 1; act = act_s[si]; ai = np.where(act)[0]
                near = ai[np.argsort(np.abs(p1_0[ai] - p1_draw[j]))[:min(8, len(ai))]]
                xs = np.mean(pos_s[si, near], axis=0); vs = np.mean(vel_s[si, near], axis=0)
            else:
                xs = np.mean(pos_s[si, mm], axis=0); vs = np.mean(vel_s[si, mm], axis=0)
            T = vs / np.linalg.norm(vs); Bv = np.cross(xs, vs); Bv /= np.linalg.norm(Bv); Nv = np.cross(Bv, T)
            t_cur = t_slices[si]
            sig = (180.0 * np.sqrt(1.0/(1.0 + (abs(t_cur)/9500.0)**1.6)) if evolve_sig else 180.0) * KMS_TO_KPC_MYR
            v_par = rng.normal(0.0, sig)
            w_perp = np.sqrt(rng.chisquare(3.0)) * sig * (1.0 if rng.random() < 0.5 else -1.0)
            v0 = v_par * T + w_perp * (-Nv*np.sin(ang_d[j]) + Bv*np.cos(ang_d[j]))
            bhat = Nv*np.cos(ang_d[j]) + Bv*np.sin(ang_d[j])
            rs_cyl = 1.05 * np.sqrt(M_draw[j] / 1e8)
            x0 = xs + (u_b[j] * b_max_fac * rs_cyl) * bhat

            dx = pos_s[si, act] - x0
            w = vel_s[si, act] - v0
            w2 = np.sum(w*w, axis=1) + 1e-18; wn = np.sqrt(w2)
            dot = np.sum(dx*w, axis=1) / w2
            bvec = dx - dot[:, None]*w
            b2 = np.sum(bvec*bvec, axis=1) + 1e-12; bmag = np.sqrt(b2)
            if profile == 'vlii':
                rs_a = (rs_cyl * f_sc[j]) * AR_GRID
                ff = f_2d_hern_vec(bmag[None, :] / rs_a[:, None])
            elif profile == 'ch26_tnfw':
                rs_a = ((0.4 * (M_draw[j]/1e7)**0.4 * f_sc[j]) / X50_TNFW) * AR_GRID
                ff = f_2d_tnfw_vec(bmag[None, :] / rs_a[:, None])
            else:
                raise ValueError(profile)
            fac = (-2.0 * G_KPC_MYR * M_draw[j] / (wn * b2))[None, :] * ff
            dv_k = fac[:, :, None] * bvec[None, :, :]
            obs_d = np.einsum('pij,apj->api', Jv_track[si, act], dv_k)
            out_a = np.zeros((NA, 3, N), dtype=np.float32)
            out_a[:, :, act] = np.transpose(obs_d, (0, 2, 1)).astype(np.float32)
            pool_flat[l_idx*NA:(l_idx+1)*NA, :] = out_a.reshape(NA, 3*N)

    return dict(pool_flat=pool_flat, lam_ref=lam_ref, p1_0=p1_0, dp2_0=dp2_0, dv_0=dv_0,
                L_per_bin=L_per_bin, N=N)

def sim_batch_sparse(pl, lam_mat, log_ar_mat, seed, chunk=2000):
    """Blazing-fast pure-NumPy + scipy.sparse.csr_matrix batch evaluator!"""
    N_sim = lam_mat.shape[0]; N = pl['N']; NA = len(AR_GRID); L_per = pl['L_per_bin']
    L_tot = 8 * L_per
    rng = np.random.default_rng(seed)
    out_sv = np.full((N_sim, 3), -1.0); out_sw = np.full((N_sim, 3), 99.0); out_cnt = np.zeros((N_sim, 3), dtype=np.int64)
    p1_0, dp2_0, dv_0 = pl['p1_0'], pl['dp2_0'], pl['dv_0']
    pool_flat = pl['pool_flat']

    for c0 in range(0, N_sim, chunk):
        c1 = min(N_sim, c0 + chunk); B = c1 - c0
        K_mat = rng.poisson(lam_mat[c0:c1])  # (B, 8)
        lar_sub = log_ar_mat[c0:c1]          # (B, 8)
        # Interpolation indices & weights
        a_idx = np.clip(np.searchsorted(LOG_AR_GRID, lar_sub, side='right') - 1, 0, NA - 2)
        wa = np.clip((lar_sub - LOG_AR_GRID[a_idx]) / (LOG_AR_GRID[a_idx + 1] - LOG_AR_GRID[a_idx]), 0.0, 1.0)
        w0 = 1.0 - wa

        # Build sparse matrix C of shape (B, L_tot * NA)
        row_list = []; col_list = []; dat_list = []
        for b in range(8):
            kb = K_mat[:, b]
            tot_k = int(np.sum(kb))
            if tot_k == 0: continue
            rows = np.repeat(np.arange(B, dtype=np.int32), kb)
            l_draws = b * L_per + rng.integers(0, L_per, size=tot_k, dtype=np.int32)
            a0_r = np.repeat(a_idx[:, b], kb)
            w0_r = np.repeat(w0[:, b], kb).astype(np.float32)
            wa_r = np.repeat(wa[:, b], kb).astype(np.float32)
            col0 = l_draws * NA + a0_r
            row_list.append(rows); col_list.append(col0); dat_list.append(w0_r)
            row_list.append(rows); col_list.append(col0 + 1); dat_list.append(wa_r)

        if row_list:
            C = csr_matrix((np.concatenate(dat_list), (np.concatenate(row_list), np.concatenate(col_list))),
                           shape=(B, L_tot * NA), dtype=np.float32)
            D = (C @ pool_flat).reshape(B, 3, N)
        else:
            D = np.zeros((B, 3, N), dtype=np.float32)

        p1 = p1_0[None, :] + D[:, 0, :]
        dw = dp2_0[None, :] + D[:, 1, :]
        dv = dv_0[None, :] + D[:, 2, :]
        ok_v = np.abs(dv) < 30.0
        for jb, (lo, hi) in enumerate([(-60.0, -40.0), (-40.0, -20.0), (-20.0, 0.0)]):
            mb = ok_v & (p1 >= lo) & (p1 < hi)
            cnt = np.sum(mb, axis=1)
            out_cnt[c0:c1, jb] = cnt
            good = cnt >= 5
            if np.any(good):
                mg = mb[good]
                dv_g = np.where(mg, dv[good], 0.0)
                dw_g = np.where(mg, dw[good], 0.0)
                ng = cnt[good].astype(np.float64)
                mv = np.sum(dv_g, axis=1) / ng; mw = np.sum(dw_g, axis=1) / ng
                vv = (np.sum(dv_g*dv_g, axis=1) - ng*mv*mv) / (ng - 1.0)
                vw = (np.sum(dw_g*dw_g, axis=1) - ng*mw*mw) / (ng - 1.0)
                out_sv[c0:c1, jb][good] = np.sqrt(np.maximum(vv, 0.0))
                out_sw[c0:c1, jb][good] = np.sqrt(np.maximum(vw, 0.0))
    return out_sv, out_sw, out_cnt

def run_paired_nl_vs_trackadj_6model(caches, obs_dict, B_per=30):
    """Directly validate Module 6's exact track-projected symplectic adjoint linear-superposition
    operator against Direct 6D Nonlinear orbit integration on the EXACT SAME multi-encounter
    realizations (dt_snap = 0) across all 6 Nibauer+26 base streams."""
    regimes = [
        ('VLII_Ar1.0', 'vlii',      1.0, 0.000, 1.00, 0.0, 0.0, False),
        ('VLII_Ar0.3', 'vlii',      0.3, 0.000, 1.00, 0.0, 0.0, False),
        ('VLII_Ar0.1', 'vlii',      0.1, 0.000, 1.00, 0.0, 0.0, False),
        ('Evo_Ar1.0',  'ch26_tnfw', 1.0, 0.259, 0.70, 0.4, 0.4, True),
        ('Evo_Ar0.3',  'ch26_tnfw', 0.3, 0.259, 0.70, 0.4, 0.4, True),
    ]
    raw = {}
    stats = {}
    for r_idx, (rname, prof, Ar, gam, fd, slr, hsc, esig) in enumerate(regimes):
        nl_sv_l, nl_sw_l, nl_c_l = [], [], []
        ad_sv_l, ad_sw_l, ad_c_l = [], [], []
        for ci, c in enumerate(caches):
            st = c['st']; t_slices = c['t_slices']; pos_s = c['pos_s']; vel_s = c['vel_s']
            act_s = c['act_s']; Jv_track = c['Jv_track']
            p1_0 = c['p1_0']; dp2_0 = c['dp2_0']; dv_0 = c['dv_0']
            Ms = len(t_slices); N_k = len(p1_0)

            N_tot, ts, cdf_t, lm, cdf_M, _ = compute_evo_rate(st, 5.0, 9.0, b_max_fac=5.0,
                                                              gamma_gyr=gam, f_disk=fd, evolve_sig=esig)
            rng = np.random.default_rng(9100 + 100*r_idx + ci)
            n_eff = N_tot * np.exp(rng.normal(0.0, hsc, B_per) - 0.5*hsc**2) if hsc > 0 else np.full(B_per, N_tot)
            Ks = rng.poisson(n_eff)
            K_tot = int(np.sum(Ks))
            sub_b = np.repeat(np.arange(B_per, dtype=np.int64), Ks)
            logM = np.interp(rng.random(K_tot), cdf_M, lm)
            M_arr = 10.0**logM
            t_raw = np.interp(rng.random(K_tot), cdf_t, ts)
            s_arr = np.clip(np.round((t_raw + st['t_age'])/st['t_age']*(Ms - 1)).astype(np.int64), 1, Ms - 1)
            t_imp = t_slices[s_arr].copy()
            p1_draw = rng.uniform(-75.0, 15.0, K_tot)
            u_b = rng.random(K_tot)
            ang = rng.uniform(0.0, 2.0*np.pi, K_tot)
            f_sc = np.exp(rng.normal(0.0, slr, K_tot)) if slr > 0 else np.ones(K_tot)
            rs_cyl = 1.05 * np.sqrt(M_arr / 1e8)
            if prof == 'vlii':
                rs_arr = rs_cyl * Ar * f_sc
                is_tnfw = np.zeros(K_tot, dtype=np.int64)
            else:
                rs_arr = (0.4 * (M_arr/1e7)**0.4 * Ar * f_sc) / X50_TNFW
                is_tnfw = np.ones(K_tot, dtype=np.int64)

            x0s = np.empty((K_tot, 3), dtype=np.float64)
            v0s = np.empty((K_tot, 3), dtype=np.float64)
            D_adj = np.zeros((B_per, 3, N_k), dtype=np.float64)
            for k in range(K_tot):
                si = int(s_arr[k]); b_id = int(sub_b[k])
                act = act_s[si]
                mm = act & (np.abs(p1_0 - p1_draw[k]) < 2.5)
                if np.sum(mm) < 3:
                    ai = np.where(act)[0]
                    if len(ai) == 0:
                        si = Ms - 1; act = act_s[si]; ai = np.where(act)[0]; t_imp[k] = t_slices[si]
                    near = ai[np.argsort(np.abs(p1_0[ai] - p1_draw[k]))[:min(8, len(ai))]]
                    xs = np.mean(pos_s[si, near], axis=0); vs = np.mean(vel_s[si, near], axis=0)
                else:
                    xs = np.mean(pos_s[si, mm], axis=0); vs = np.mean(vel_s[si, mm], axis=0)
                T = vs / np.linalg.norm(vs); Bv = np.cross(xs, vs); Bv /= np.linalg.norm(Bv); Nv = np.cross(Bv, T)
                sig = (180.0 * np.sqrt(1.0/(1.0 + (abs(t_imp[k])/9500.0)**1.6)) if esig else 180.0) * KMS_TO_KPC_MYR
                v_par = rng.normal(0.0, sig)
                w_perp = np.sqrt(rng.chisquare(3.0)) * sig * (1.0 if rng.random() < 0.5 else -1.0)
                v0 = v_par * T + w_perp * (-Nv*np.sin(ang[k]) + Bv*np.cos(ang[k]))
                bhat = Nv*np.cos(ang[k]) + Bv*np.sin(ang[k])
                x0 = xs + (u_b[k] * 5.0 * rs_cyl[k]) * bhat
                x0s[k] = x0; v0s[k] = v0

                # Exact Module 6 track-projected symplectic adjoint linear response
                dx = pos_s[si, act] - x0
                w = vel_s[si, act] - v0
                w2 = np.sum(w*w, axis=1) + 1e-18; wn = np.sqrt(w2)
                bvec = dx - (np.sum(dx*w, axis=1)/w2)[:, None]*w
                b2 = np.sum(bvec*bvec, axis=1) + 1e-12; bmag = np.sqrt(b2)
                ff = f_2d_hern_vec(bmag / rs_arr[k]) if prof == 'vlii' else f_2d_tnfw_vec(bmag / rs_arr[k])
                dv_k = ((-2.0 * G_KPC_MYR * M_arr[k] / (wn * b2)) * ff)[:, None] * bvec
                obs_d = np.einsum('pij,pj->pi', Jv_track[si, act], dv_k)  # (Na, 3)
                D_adj[b_id, :, act] += obs_d

            p1_a = p1_0[None, :] + D_adj[:, 0, :]
            dw_a = dp2_0[None, :] + D_adj[:, 1, :]
            dv_a = dv_0[None, :] + D_adj[:, 2, :]
            sv_a = np.full((B_per, 3), -1.0); sw_a = np.full((B_per, 3), 99.0); cnt_a = np.zeros((B_per, 3), dtype=np.int64)
            ok_v = np.abs(dv_a) < 30.0
            for jb, (lo, hi) in enumerate([(-60.0, -40.0), (-40.0, -20.0), (-20.0, 0.0)]):
                mb = ok_v & (p1_a >= lo) & (p1_a < hi)
                cnt = np.sum(mb, axis=1); cnt_a[:, jb] = cnt
                for bb in range(B_per):
                    if cnt[bb] >= 5:
                        sv_a[bb, jb] = np.std(dv_a[bb, mb[bb]], ddof=1)
                        sw_a[bb, jb] = np.std(dw_a[bb, mb[bb]], ddof=1)

            xv_nl = integrate_batch_nl(st, B_per, sub_b, x0s, v0s, t_imp, M_arr, rs_arr, is_tnfw,
                                       t_window=80.0, dt_int=2.5)
            sv_n, _, sw_n, cnt_n = measure_batch(xv_nl, st['pv'], st['pp'])
            nl_sv_l.append(sv_n); nl_sw_l.append(sw_n); nl_c_l.append(cnt_n)
            ad_sv_l.append(sv_a); ad_sw_l.append(sw_a); ad_c_l.append(cnt_a)

        sv_n = np.vstack(nl_sv_l); sw_n = np.vstack(nl_sw_l); c_n = np.vstack(nl_c_l)
        sv_a = np.vstack(ad_sv_l); sw_a = np.vstack(ad_sw_l); c_a = np.vstack(ad_c_l)
        m_ok = (sv_n > 0) & (sv_a > 0)
        rat = sv_a[m_ok] / sv_n[m_ok]
        diff = sv_a[m_ok] - sv_n[m_ok]
        corr = float(np.corrcoef(sv_n[m_ok], sv_a[m_ok])[0, 1])
        qn = np.percentile(sv_n[:, 1], [50, 68, 95]); qa = np.percentile(sv_a[:, 1], [50, 68, 95])
        wn = float(np.percentile(sw_n[:, 1], 95)); wa = float(np.percentile(sw_a[:, 1], 95))
        fp_n = float(np.mean((sw_n[:, 1] < 0.75) & (np.min(c_n, axis=1) >= 0.30 * np.max(c_n, axis=1))))
        fp_a = float(np.mean((sw_a[:, 1] < 0.75) & (np.min(c_a, axis=1) >= 0.30 * np.max(c_a, axis=1))))
        raw[rname] = (sv_n, sw_n, c_n, sv_a, sw_a, c_a)
        stats[rname] = dict(qn=qn, qa=qa, wn=wn, wa=wa, fp_n=fp_n, fp_a=fp_a,
                            med_rat=float(np.median(rat)), q16_rat=float(np.percentile(rat, 16)),
                            q84_rat=float(np.percentile(rat, 84)), med_d=float(np.median(diff)),
                            corr=corr, q95_rat=float(qa[2] / max(qn[2], 1e-12)), n_bins=int(np.sum(m_ok)))
    bfs = {}
    for dn in ('D1_Nib26_Fig10', 'D3_DESI_AstroVB_sb05', 'D3b_DESI_AstroVB_sb10', 'D4_DESI_Pthin75_sb05'):
        ospec = obs_dict[dn]
        wv1n = float(np.mean(score_weights(*raw['VLII_Ar1.0'][:3], ospec)))
        wv3n = float(np.mean(score_weights(*raw['VLII_Ar0.3'][:3], ospec)))
        wv1a = float(np.mean(score_weights(*raw['VLII_Ar1.0'][3:], ospec)))
        wv3a = float(np.mean(score_weights(*raw['VLII_Ar0.3'][3:], ospec)))
        we1n = float(np.mean(score_weights(*raw['Evo_Ar1.0'][:3], ospec)))
        we3n = float(np.mean(score_weights(*raw['Evo_Ar0.3'][:3], ospec)))
        we1a = float(np.mean(score_weights(*raw['Evo_Ar1.0'][3:], ospec)))
        we3a = float(np.mean(score_weights(*raw['Evo_Ar0.3'][3:], ospec)))
        bfs[dn] = dict(vlii_nl=wv3n/max(wv1n, 1e-30), vlii_adj=wv3a/max(wv1a, 1e-30),
                       evo_nl=we3n/max(we1n, 1e-30), evo_adj=we3a/max(we1a, 1e-30))
    return stats, bfs

def run_bayesian_suite(pools, obs_dict, c2_fn, host_scatter=0.0, N_per=10000, seed=101,
                       datasets=('D1_Nib26_Fig10', 'D2_DESI_ThinSky_sb05', 'D3_DESI_AstroVB_sb05',
                                 'D3b_DESI_AstroVB_sb10', 'D4_DESI_Pthin75_sb05', 'D4b_DESI_Pthin75_sb26'),
                       run_free=True):
    rng = np.random.default_rng(seed)
    M_cent = 10.0**MASS_CENTERS[None, :]
    l_min, l_max = np.log10(0.1), np.log10(2.0)

    m1_sv, m1_sw, m1_cnt, m1_ar, m1_norm, m1_mhm = [], [], [], [], [], []
    m2_sv, m2_sw, m2_cnt, m2_ar5, m2_ar6, m2_ar7 = [], [], [], [], [], []
    m2_norm, m2_a1, m2_a2, m2_al1, m2_al2 = [], [], [], [], []
    mf_sv, mf_sw, mf_cnt, mf_ar4 = [], [], [], []

    for k, pl in enumerate(pools):
        def hsc(n):
            return np.exp(rng.normal(0.0, host_scatter, n) - 0.5*host_scatter**2) if host_scatter > 0 else np.ones(n)
        # Model I
        norm1 = 10.0**rng.uniform(np.log10(0.05), np.log10(3.0), N_per)
        Mhm1  = 10.0**rng.uniform(3.0, 10.0, N_per)
        lar1  = rng.uniform(l_min, l_max, N_per)
        wdm1  = (1.0 + 2.7*(Mhm1[:, None]/M_cent))**(-0.99)
        lam1  = (norm1 * hsc(N_per))[:, None] * pl['lam_ref'][None, :] * wdm1
        sv, sw, cnt = sim_batch_sparse(pl, lam1, np.repeat(lar1[:, None], 8, axis=1), seed + 1000*k + 1)
        m1_sv.append(sv); m1_sw.append(sw); m1_cnt.append(cnt)
        m1_ar.append(10.0**lar1); m1_norm.append(norm1); m1_mhm.append(Mhm1)

        # Model II (Nibauer+26 Eq. 7: alpha1 ~ U[0,1], alpha2 ~ U[0, alpha1])
        norm2 = 10.0**rng.uniform(np.log10(0.05), np.log10(3.0), N_per)
        a1 = rng.uniform(l_min, l_max, N_per); a2 = rng.uniform(5.0, 9.0, N_per)
        alp1 = rng.uniform(0.0, 1.0, N_per); alp2 = rng.uniform(0.0, 1.0, N_per) * alp1
        lar8 = np.clip(np.where(MASS_CENTERS[None,:] < a2[:,None],
                                a1[:,None] + alp1[:,None]*(MASS_CENTERS[None,:] - a2[:,None]),
                                a1[:,None] + alp2[:,None]*(MASS_CENTERS[None,:] - a2[:,None])), l_min, l_max)
        lm_e = np.array([5.0, 6.0, 7.0])[None, :]
        lar3 = np.clip(np.where(lm_e < a2[:,None],
                                a1[:,None] + alp1[:,None]*(lm_e - a2[:,None]),
                                a1[:,None] + alp2[:,None]*(lm_e - a2[:,None])), l_min, l_max)
        lam2 = (norm2 * hsc(N_per))[:, None] * pl['lam_ref'][None, :]
        sv, sw, cnt = sim_batch_sparse(pl, lam2, lar8, seed + 1000*k + 2)
        m2_sv.append(sv); m2_sw.append(sw); m2_cnt.append(cnt)
        m2_ar5.append(10.0**lar3[:,0]); m2_ar6.append(10.0**lar3[:,1]); m2_ar7.append(10.0**lar3[:,2])
        m2_norm.append(norm2); m2_a1.append(a1); m2_a2.append(a2); m2_al1.append(alp1); m2_al2.append(alp2)

        # Model II-Free (independent log-uniform A_r per mass decade)
        if run_free:
            normf = 10.0**rng.uniform(np.log10(0.05), np.log10(3.0), N_per)
            lar4 = rng.uniform(l_min, l_max, (N_per, 4))
            lamf = (normf * hsc(N_per))[:, None] * pl['lam_ref'][None, :]
            sv, sw, cnt = sim_batch_sparse(pl, lamf, np.repeat(lar4, 2, axis=1), seed + 1000*k + 3)
            mf_sv.append(sv); mf_sw.append(sw); mf_cnt.append(cnt); mf_ar4.append(10.0**lar4)

    m1_sv = np.vstack(m1_sv); m1_sw = np.vstack(m1_sw); m1_cnt = np.vstack(m1_cnt)
    m1_ar = np.concatenate(m1_ar); m1_norm = np.concatenate(m1_norm); m1_mhm = np.concatenate(m1_mhm)
    m2_sv = np.vstack(m2_sv); m2_sw = np.vstack(m2_sw); m2_cnt = np.vstack(m2_cnt)
    m2_ar5 = np.concatenate(m2_ar5); m2_ar6 = np.concatenate(m2_ar6); m2_ar7 = np.concatenate(m2_ar7)
    m2_norm = np.concatenate(m2_norm); m2_a1 = np.concatenate(m2_a1); m2_a2 = np.concatenate(m2_a2)
    m2_al1 = np.concatenate(m2_al1); m2_al2 = np.concatenate(m2_al2)
    if run_free:
        mf_sv = np.vstack(mf_sv); mf_sw = np.vstack(mf_sw); mf_cnt = np.vstack(mf_cnt); mf_ar4 = np.vstack(mf_ar4)

    out = {}
    for dname in datasets:
        ospec = obs_dict[dname]
        w1 = score_weights(m1_sv, m1_sw, m1_cnt, ospec)
        w2 = score_weights(m2_sv, m2_sw, m2_cnt, ospec)
        ess2 = (np.sum(w2)**2)/max(np.sum(w2**2), 1e-30)
        mc = (m1_norm >= 0.7) & (m1_norm <= 1.4) & (m1_mhm < 1e6)
        q1_all = weighted_quantiles(m1_ar, w1, [0.16, 0.50, 0.84, 0.95])
        q1_cdm = weighted_quantiles(m1_ar[mc], w1[mc], [0.16, 0.50, 0.84, 0.95])
        bf1 = float(np.mean(w1[mc & (m1_ar <= 0.35)]) / max(np.mean(w1[mc & (m1_ar >= 0.8) & (m1_ar <= 1.2)]), 1e-30))
        # Model II: strict 1-sided [32%, 5%] AND central 2-sided [16%, 8%, 2.5%]
        c2_68, c2_95, c2_2s_68, c2_2s_84, c2_2s_95 = [], [], [], [], []
        for M2, a in [(1e5, m2_ar5), (1e6, m2_ar6), (1e7, m2_ar7)]:
            c2v = c2_fn(M2, a)
            qs = weighted_quantiles(c2v, w2, [0.025, 0.05, 0.08, 0.16, 0.32])
            c2_2s_95.append(float(qs[0])); c2_95.append(float(qs[1]))
            c2_2s_84.append(float(qs[2])); c2_2s_68.append(float(qs[3]))
            c2_68.append(float(qs[4]))
        m2_params = {
            'norm': weighted_quantiles(m2_norm, w2, [0.16, 0.50, 0.84]),
            'a1':   weighted_quantiles(m2_a1,   w2, [0.16, 0.50, 0.84]),
            'a2':   weighted_quantiles(m2_a2,   w2, [0.16, 0.50, 0.84]),
            'al1':  weighted_quantiles(m2_al1,  w2, [0.16, 0.50, 0.84]),
            'al2':  weighted_quantiles(m2_al2,  w2, [0.16, 0.50, 0.84]),
            'f_clip5': float(np.sum(w2[m2_ar5 <= 0.1 + 1e-9]) / max(np.sum(w2), 1e-30)),
        }
        if run_free:
            wf = score_weights(mf_sv, mf_sw, mf_cnt, ospec)
            bf_dec = [float(np.mean(wf[mf_ar4[:, d] <= 0.35]) / max(np.mean(wf[(mf_ar4[:, d] >= 0.8) & (mf_ar4[:, d] <= 1.2)]), 1e-30)) for d in range(4)]
        else:
            bf_dec = [0.0, 0.0, 0.0, 0.0]
        out[dname] = dict(m1_cdm=q1_cdm, m1_ub95=float(q1_all[3]), bf1=bf1,
                          c2_68=c2_68, c2_95=c2_95,
                          c2_2s_68=c2_2s_68, c2_2s_84=c2_2s_84, c2_2s_95=c2_2s_95,
                          m2_params=m2_params, ess2=ess2, bf_dec=bf_dec)
    return out


# ==============================================================================
# MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 100)
    print("PC-006475 SELF-CONTAINED VERIFICATION (Pure Python + NumPy + SciPy, Zero External Reads)")
    print("=" * 100)

    # --------------------------------------------------------------------------
    # MODULE 1: Exact TNFW vs Hernquist Mapping, 2D Impulse Kicks, Prior Floors
    # --------------------------------------------------------------------------
    print("\n[MODULE 1] Exact TNFW(tau=0.6) vs Hernquist Mapping, Impulse Kicks & Model II Prior Floor")
    for tau in [0.5, 0.6, 1.0, 1.5]:
        for x in [0.1, 1.0, 10.0]:
            num, _ = quad(lambda u: u / ((1.0 + u)**2 * (tau**2 + u**2)), 0.0, x)
            err = abs(float(I_tnfw(x, tau)) - num) / max(num, 1e-15)
            assert err < 1e-12, f"TNFW quadrature error {err}"
        num_inf, _ = quad(lambda u: u / ((1.0 + u)**2 * (tau**2 + u**2)), 0.0, np.inf)
        assert abs(I_inf_tnfw(tau) - num_inf) / num_inf < 1e-10
    mu_06 = TAU_TNFW**2 * I_INF_TNFW / (np.log(26.0) - 25.0/26.0)
    print(f"  Closed-form TNFW verified vs quad to <1e-12; tau={TAU_TNFW}: mu(c=25)={mu_06:.3f}, r_50/r_s={X50_TNFW:.3f}")

    c2_vlii, c2_ch26, c2_m17 = [], [], [50.0, 43.0, 37.0]
    for idx_m, M2 in enumerate([1e5, 1e6, 1e7]):
        cv, rsv = hernquist_c2_at_M200(M2, lambda M: 1.05 * np.sqrt(M / 1e8))
        cc, rsc = hernquist_c2_at_M200(M2, lambda M: 0.4 * (M / 1e7)**0.4 / (1.0 + np.sqrt(2.0)))
        c2_vlii.append(cv); c2_ch26.append(cc)
        print(f"  M_200=1e{int(np.log10(M2))}: VLII Hern c_-2={cv:5.1f} (rs={rsv*1e3:5.1f} pc) | "
              f"Ch26 EvoCDM Hern c_-2={cc:5.1f} +/-1sig=[{cc*np.exp(-0.4):4.1f},{cc*np.exp(0.4):5.1f}] "
              f"(ratio vs VLII={cc/cv:.2f}x, vs M17={cc/c2_m17[idx_m]:.2f}x)")
    assert abs(c2_ch26[2] / c2_vlii[2] - 2.10) < 0.03
    assert abs(c2_ch26[0] - 73.2) < 0.5 and abs(c2_ch26[1] - 62.5) < 0.5 and abs(c2_ch26[2] - 53.4) < 0.5

    # Exact 2D impulse kick comparison at M=1e7, r_50=0.4 kpc, w=250 km/s
    M0, r50_0, w0 = 1e7, 0.4, 250.0 * KMS_TO_KPC_MYR
    bs = np.geomspace(0.02, 2.0, 200)
    rs_h0 = r50_0 / (1.0 + np.sqrt(2.0)); rs_t0 = r50_0 / X50_TNFW; rs_v0 = 1.05 * np.sqrt(M0 / 1e8)
    dv_h = (2.0 * G_KPC_MYR * M0 / (w0 * bs)) * f_2d_hern_vec(bs / rs_h0) * KPC_MYR_TO_KMS
    dv_t = (2.0 * G_KPC_MYR * M0 / (w0 * bs)) * f_2d_tnfw_vec(bs / rs_t0) * KPC_MYR_TO_KMS
    dv_v = (2.0 * G_KPC_MYR * M0 / (w0 * bs)) * f_2d_hern_vec(bs / rs_v0) * KPC_MYR_TO_KMS
    ratio_th = float(np.max(dv_t) / np.max(dv_h))
    ratio_tv = float(np.max(dv_t) / np.max(dv_v))
    print(f"  2D Impulse Peak Kick (M=1e7, r_50=0.4 kpc, w=250 km/s): "
          f"Hern={np.max(dv_h):.3f}, TNFW={np.max(dv_t):.3f}, VLII={np.max(dv_v):.3f} km/s | "
          f"TNFW/Hern={ratio_th:.3f}x, TNFW/VLII={ratio_tv:.3f}x")
    assert 0.79 < ratio_th < 0.83 and 1.59 < ratio_tv < 1.65

    # Analytic 2D impulse heating variance scaling across decades [1e5..1e9]: d<dv^2>/dlnM ~ M^{3-1.9} * ln(B_max/rs)
    B_bin = 3.5  # ~20 deg segment physical length at d=8 kpc
    dec_an = []
    for lm0, lm1 in [(5, 6), (6, 7), (7, 8), (8, 9)]:
        lm = np.linspace(lm0, lm1, 100); M = 10.0**lm; rs = 1.05 * np.sqrt(M / 1e8)
        dec_an.append(float(np.trapezoid((M**1.1) * np.log(np.maximum(B_bin / rs, 1.5)), lm)))
    dec_an_pct = [round(100.0 * v / sum(dec_an), 2) for v in dec_an]
    print(f"  Analytic 2D impulse variance fraction by decade [5-6, 6-7, 7-8, 8-9]: {dec_an_pct} %")
    assert dec_an_pct[0] + dec_an_pct[1] < 12.0 and dec_an_pct[2] + dec_an_pct[3] > 88.0

    # Sequential Model II prior-only floor (BOTH strict 1-sided [32%, 5%] AND central 2-sided [16%, 8%, 2.5%])
    rng_p = np.random.default_rng(1)
    l_min, l_max = np.log10(0.1), np.log10(2.0)
    a1p = rng_p.uniform(l_min, l_max, 200000); a2p = rng_p.uniform(5.0, 9.0, 200000)
    al1p = rng_p.uniform(0.0, 1.0, 200000); al2p = rng_p.uniform(0.0, 1.0, 200000) * al1p
    lm_e = np.array([5.0, 6.0, 7.0])[None, :]
    lar3p = np.clip(np.where(lm_e < a2p[:,None], a1p[:,None]+al1p[:,None]*(lm_e-a2p[:,None]),
                             a1p[:,None]+al2p[:,None]*(lm_e-a2p[:,None])), l_min, l_max)
    pr_vlii_68 = [int(round(np.percentile(c2_vlii_fast(M2, 10**lar3p[:,j]), 32))) for j,M2 in enumerate([1e5,1e6,1e7])]
    pr_vlii_95 = [int(round(np.percentile(c2_vlii_fast(M2, 10**lar3p[:,j]),  5))) for j,M2 in enumerate([1e5,1e6,1e7])]
    pr_vlii_2s = [[int(round(np.percentile(c2_vlii_fast(M2, 10**lar3p[:,j]), q))) for j,M2 in enumerate([1e5,1e6,1e7])] for q in [16, 8, 2.5]]
    pr_ch26_68 = [int(round(np.percentile(c2_ch26_fast(M2, 10**lar3p[:,j]), 32))) for j,M2 in enumerate([1e5,1e6,1e7])]
    pr_ch26_95 = [int(round(np.percentile(c2_ch26_fast(M2, 10**lar3p[:,j]),  5))) for j,M2 in enumerate([1e5,1e6,1e7])]
    pr_ch26_2s = [[int(round(np.percentile(c2_ch26_fast(M2, 10**lar3p[:,j]), q))) for j,M2 in enumerate([1e5,1e6,1e7])] for q in [16, 8, 2.5]]
    print(f"  Prior-only M2 VLII Hernquist: 1-sided [32%,5%]={pr_vlii_68}/{pr_vlii_95} | 2-sided [16%,8%,2.5%]={pr_vlii_2s[0]}/{pr_vlii_2s[1]}/{pr_vlii_2s[2]}")
    print(f"  Prior-only M2 Ch26 EvoCDM   : 1-sided [32%,5%]={pr_ch26_68}/{pr_ch26_95} | 2-sided [16%,8%,2.5%]={pr_ch26_2s[0]}/{pr_ch26_2s[1]}/{pr_ch26_2s[2]}")
    assert abs(pr_vlii_68[0] - 364) <= 5 and abs(pr_vlii_68[1] - 110) <= 3 and abs(pr_vlii_68[2] - 36) <= 2

    # Nibauer+26 Fig. 12 1D marginal boundary-clipping audit (explains why strict 1-sided q32 saturates at 589.5)
    def sample_hist(w, vmin, vmax, n, rng):
        p = w / np.sum(w); e = np.linspace(vmin, vmax, len(w) + 1)
        idx = rng.choice(len(w), size=n, p=p)
        return rng.uniform(e[idx], e[idx + 1])
    rng_f12 = np.random.default_rng(7)
    f12_a1  = sample_hist(NIB26_FIG12_A1_W,  l_min, l_max, 200000, rng_f12)
    f12_a2  = sample_hist(NIB26_FIG12_A2_W,  5.0,   9.0,   200000, rng_f12)
    f12_al1 = sample_hist(NIB26_FIG12_AL1_W, 0.0,   1.0,   200000, rng_f12)
    f12_al2 = sample_hist(NIB26_FIG12_AL2_W, 0.0,   1.0,   200000, rng_f12)
    f12_lar5_ind = np.clip(f12_a1 - f12_al1 * (f12_a2 - 5.0), l_min, l_max)
    f12_clip_ind = float(np.mean(f12_lar5_ind <= l_min + 1e-12))
    f12_q32_ind = float(np.percentile(c2_vlii_fast(1e5, 10.0**f12_lar5_ind), 32))
    f12_q5_ind  = float(np.percentile(c2_vlii_fast(1e5, 10.0**f12_lar5_ind), 5))
    f12_q16_ind = float(np.percentile(c2_vlii_fast(1e5, 10.0**f12_lar5_ind), 16))
    print(f"  Nibauer+26 Fig. 12 1D marginals: a1={np.median(f12_a1):.3f} [{np.percentile(f12_a1,16):.3f},{np.percentile(f12_a1,84):.3f}], "
          f"a2={np.median(f12_a2):.3f} [{np.percentile(f12_a2,16):.3f},{np.percentile(f12_a2,84):.3f}], "
          f"al1={np.median(f12_al1):.3f}, al2={np.median(f12_al2):.3f}")
    print(f"  Fig. 12 Eq.(7) clipping at 1e5 Msun (indep marginals): f_clip(Ar=0.1)={100*f12_clip_ind:.1f}% (>68%!) -> "
          f"1-sided q32={f12_q32_ind:.1f} (boundary!), q5={f12_q5_ind:.1f}, 2-sided q16={f12_q16_ind:.1f}")
    assert f12_clip_ind > 0.68 and abs(f12_q32_ind - 589.5) < 1.0

    # --------------------------------------------------------------------------
    # MODULE 2: Observational Data Audit (Nibauer+26 Fig. 10 & DESI DR2 545-Star)
    # --------------------------------------------------------------------------
    print(f"\n[MODULE 2] Observational Data Audit (Nibauer+26 Fig. 10 & DESI DR2 545 Stars) [{time.time()-t_start:.1f}s]")
    for b in range(3):
        area = float(np.sum(NIB26_FIG10_HEIGHTS[b] * np.diff(NIB26_FIG10_EDGES[b])))
        assert abs(area - 1.0) < 1e-4, f"Fig. 10 bin {b} area = {area}"
    assert abs(NIB26_FIG10_EDGES[1][0] - 1.6045) < 1e-4
    obs_dict, meta = build_all_obs_posteriors()
    print(f"  Nibauer+26 Fig. 10 verified: areas=1.0000, Bin 1 strict zero floor = {NIB26_FIG10_EDGES[1][0]:.4f} km/s")
    print(f"  DESI DR2 Bin 1 (|dphi2|<0.75, P_GD1>=0.75): {meta['coc_n_b1']:.1f}/{meta['tot_n_b1']} "
          f"({100*meta['coc_frac_b1']:.1f}%) projected cocoon stars (100% velocity-blind Gaia 3D astrometry)")
    for lbl, mm in [('D2 ThinSky (sb=0.5)', meta['m2']), ('D3 AstroVB (sb=0.5)', meta['m3']),
                    ('D3b AstroVB (sb=1.0)', meta['m3b']), ('D4 P_THIN>=0.75 (sb=0.5)', meta['m4']),
                    ('D4b P_THIN>=0.75 (sb=2.6)', meta['m4b'])]:
        s_bins = ', '.join([f"{q50:.2f}(-{lo:.2f}/+{hi:.2f})[N={n}]" for q50, lo, hi, n in mm])
        print(f"  {lbl:26s}: {s_bins}")
    assert 0.17 < meta['coc_frac_b1'] < 0.21
    assert 4.75 < meta['m2'][1][0] < 4.95
    assert 3.75 < meta['m3'][1][0] < 4.00 and 1.50 < meta['m3'][2][0] < 1.75
    assert 1.60 < meta['m4b'][1][0] < 1.90

    # --------------------------------------------------------------------------
    # MODULE 3: Perturbation-Method Validation & Cartesian Linearization Breakdown
    #   (3A) 3-way single-orbit kick at -4 Gyr (Direct 6D NL vs TrackAdj vs CartLin)
    #   (3B) 3-way deterministic 3e8 Msun impacts at -3.84 Gyr (off-seg & in-seg)
    #   (3C) Paired 8 Gyr Direct 6D NL vs Exact StreamSculptor CartLin
    #   (3D) Paired 6-model multi-encounter validation: Direct 6D NL vs Module 6 TrackAdj
    # --------------------------------------------------------------------------
    print(f"\n[MODULE 3] Perturbation-Method Validation (Direct 6D NL vs TrackAdj vs CartLin) [{time.time()-t_start:.1f}s]")
    # Verify exact analytic Hessian against finite differences
    rng_h = np.random.default_rng(0)
    pos_chk = rng_h.normal(0.0, 12.0, (200, 3))
    H_an_chk = mw_hess_vec(pos_chk); H_fd_chk = mw_hess_vec_fd(pos_chk)
    hess_rel_err = float(np.max(np.abs(H_an_chk - H_fd_chk)) / np.max(np.abs(H_an_chk)))
    assert hess_rel_err < 1e-5, f"Analytic Hessian error {hess_rel_err}"

    # 3A: 3-way single-orbit check at t = -4000 Myr
    orb_b4 = integrate_orbit_single(GD1_PROG_M21, 0.0, -4000.0, 4000)
    w_past = orb_b4[-1].copy()
    orb_loc = np.vstack([integrate_orbit_single(GD1_PROG_M21, 0.0, -80.0, 200)[::-1],
                         integrate_orbit_single(GD1_PROG_M21, 0.0, +80.0, 200)[1:]])
    p1_tr, p2_tr, _, v_tr = sim_to_gd1_obs(orb_loc)
    m_tr = (p1_tr > -65) & (p1_tr < 10)
    pv_o = np.poly1d(np.polyfit(p1_tr[m_tr], v_tr[m_tr], 4))
    pp_o = np.poly1d(np.polyfit(p1_tr[m_tr], p2_tr[m_tr], 4))
    _, _, _, Mv_o, _ = compute_6x3_adjoint_vec(GD1_PROG_M21[None, :], np.array([-4000.0]), 4000.0, dt=1.0, M_slices=2)
    dv_fd = np.array([1e-7, 0.0, 0.0])
    w_fd = integrate_orbit_single(w_past + np.hstack([np.zeros(3), dv_fd]), -4000.0, 0.0, 4000)[-1]
    adj_rel_err = float(np.linalg.norm((w_fd - GD1_PROG_M21) - Mv_o[0, 0] @ dv_fd) / np.linalg.norm(w_fd - GD1_PROG_M21))
    print(f"  Analytic Hessian rel_err={hess_rel_err:.2e} | Adjoint 4 Gyr exactness (dt=1 Myr) rel_err={adj_rel_err:.2e}")
    assert adj_rel_err < 1e-4

    p1_o0, p2_o0, _, v_o0 = sim_to_gd1_obs(GD1_PROG_M21[None, :])
    J_o = obs_jac_3x6_vec(GD1_PROG_M21[None, :])
    J_o[:, 1, :] -= np.polyder(pp_o)(p1_o0)[:, None] * J_o[:, 0, :]
    J_o[:, 2, :] -= np.polyder(pv_o)(p1_o0)[:, None] * J_o[:, 0, :]
    Jv_o = np.einsum('pij,pjk->pik', J_o, Mv_o[0])[0]

    vhat_p = w_past[3:] / np.linalg.norm(w_past[3:])
    for dv_k in [0.2, 1.0, 2.0, 3.0]:
        dv = dv_k * KMS_TO_KPC_MYR * vhat_p
        dE_rel = abs(np.dot(w_past[3:], dv)) / (0.5*np.sum(w_past[3:]**2) + 0.5*(220*KMS_TO_KPC_MYR)**2)
        w_nl = integrate_orbit_single(w_past + np.hstack([np.zeros(3), dv]), -4000.0, 0.0, 4000)[-1]
        w_cl = GD1_PROG_M21 + Mv_o[0, 0] @ dv
        d_ta = Jv_o @ dv
        p1n, p2n, _, vn = sim_to_gd1_obs(w_nl[None, :])
        p1c, p2c, _, vc = sim_to_gd1_obs(w_cl[None, :])
        dv_n, dp2_n = float(vn[0] - pv_o(p1n[0])), float(p2n[0] - pp_o(p1n[0]))
        dv_c, dp2_c = float(vc[0] - pv_o(p1c[0])), float(p2c[0] - pp_o(p1c[0]))
        dv_t, dp2_t = float((v_o0[0] - pv_o(p1_o0[0])) + d_ta[2]), float((p2_o0[0] - pp_o(p1_o0[0])) + d_ta[1])
        print(f"  3A Kick {dv_k:.1f} km/s (-4Gyr, |dE/E|={dE_rel:.4f}): NL(dp1={p1n[0]-p1_o0[0]:+5.1f}, dv={dv_n:+5.2f}, dp2={dp2_n:+5.2f}) | "
              f"TrackAdj(dv={dv_t:+5.2f}, dp2={dp2_t:+5.2f}) | CartLin(dv={dv_c:+5.2f}, dp2={dp2_c:+5.2f}, slope={abs(dp2_c/dv_c):.2f})")
    assert dE_rel < 0.02 and 0.30 < abs(dp2_c / dv_c) < 0.65

    # 3B: 3-way deterministic single 3e8 Msun (Ar=0.3, rs=0.547 kpc) impact at t=-3840 Myr (exact slice dt_snap=0)
    cache_big = build_adjoint_cache(GD1_PROG_M21, 8.0, 2e4, N_arm=250, dt_adj=1.5, M_slices=51, seed=42)
    st8_big = cache_big['st']
    si_3b = int(np.argmin(np.abs(cache_big['t_slices'] - (-3883.0))))
    t_3b = float(cache_big['t_slices'][si_3b])
    res_3b = {}
    for tag, p1_tgt in [('Off-seg(-95)', -95.0), ('In-seg(-30)', -30.0)]:
        m_patch = np.abs(st8_big['p1'] - p1_tgt) < 5.0
        if np.sum(m_patch) < 3:
            m_patch = np.argsort(np.abs(st8_big['p1'] - p1_tgt))[:6]
        w_patch0 = np.mean(st8_big['xv0'][m_patch], axis=0)
        orb_imp = integrate_orbit_single(w_patch0, 0.0, t_3b, 2000)[-1]
        xs_i, vs_i = orb_imp[:3], orb_imp[3:]
        Ti = vs_i / np.linalg.norm(vs_i); Bi = np.cross(xs_i, vs_i); Bi /= np.linalg.norm(Bi); Ni = np.cross(Bi, Ti)
        x0_1 = np.array([xs_i + 0.25 * Ni]); v0_1 = np.array([160.0 * KMS_TO_KPC_MYR * Bi])
        xv_1nl = integrate_batch_nl(st8_big, 1, np.array([0]), x0_1, v0_1, np.array([t_3b]),
                                    np.array([3.01e8]), np.array([0.547]), np.array([0]), t_window=150.0, dt_int=2.0)
        xv_1cl = integrate_batch_cart_linear(st8_big, 1, np.array([0]), x0_1, v0_1, np.array([t_3b]),
                                             np.array([3.01e8]), np.array([0.547]), t_window=150.0, dt_int=2.0)
        sv_1n, _, sw_1n, _ = measure_batch(xv_1nl, st8_big['pv'], st8_big['pp'])
        sv_1c, _, sw_1c, _ = measure_batch(xv_1cl, st8_big['pv'], st8_big['pp'])
        # Exact Module 6 TrackAdj response
        act_b = cache_big['act_s'][si_3b]
        dx_b = cache_big['pos_s'][si_3b, act_b] - x0_1[0]
        w_b = cache_big['vel_s'][si_3b, act_b] - v0_1[0]
        w2_b = np.sum(w_b*w_b, axis=1) + 1e-18; wn_b = np.sqrt(w2_b)
        bv_b = dx_b - (np.sum(dx_b*w_b, axis=1)/w2_b)[:, None]*w_b
        b2_b = np.sum(bv_b*bv_b, axis=1) + 1e-12; bm_b = np.sqrt(b2_b)
        dv_kb = ((-2.0 * G_KPC_MYR * 3.01e8 / (wn_b * b2_b)) * f_2d_hern_vec(bm_b / 0.547))[:, None] * bv_b
        od_b = np.einsum('pij,pj->pi', cache_big['Jv_track'][si_3b, act_b], dv_kb)
        p1_tb = cache_big['p1_0'].copy(); dp2_tb = cache_big['dp2_0'].copy(); dv_tb = cache_big['dv_0'].copy()
        p1_tb[act_b] += od_b[:, 0]; dp2_tb[act_b] += od_b[:, 1]; dv_tb[act_b] += od_b[:, 2]
        sv_1t, sw_1t = [], []
        for lo, hi in [(-60,-40), (-40,-20), (-20,0)]:
            m_b = (p1_tb >= lo) & (p1_tb < hi) & (np.abs(dv_tb) < 30.0)
            sv_1t.append(float(np.std(dv_tb[m_b], ddof=1))); sw_1t.append(float(np.std(dp2_tb[m_b], ddof=1)))
        res_3b[tag] = (sv_1n[0], sw_1n[0], np.array(sv_1t), np.array(sw_1t), sv_1c[0], sw_1c[0])
        print(f"  3B 3e8 Msun ({tag:12s}, t={t_3b:.0f}Myr): NL sv={np.round(sv_1n[0],2)} sw={np.round(sw_1n[0],2)} | "
              f"TrackAdj sv={np.round(sv_1t,2)} sw={np.round(sw_1t,2)} | CartLin sv={np.round(sv_1c[0],2)} sw={np.round(sw_1c[0],2)}")
    assert res_3b['Off-seg(-95)'][4][1] > 2.5 * res_3b['Off-seg(-95)'][0][1]
    assert res_3b['Off-seg(-95)'][2][1] < 1.3 * res_3b['Off-seg(-95)'][0][1]

    # 3C: Paired Direct 6D NL vs Exact StreamSculptor CartLin ensemble (8 Gyr, 2e4 Msun, B=30 each)
    st8 = build_stream_base(GD1_PROG_M21, 8.0, 2e4, N_arm=120, dt=1.0, seed=42)
    B_pair = 30
    pair_res = {}
    for cname, Ar, sh, la in [('8Gyr_CDM_fixed', 1.0, False, False),
                              ('8Gyr_Ar03_SHR_LALL', 0.3, True, True)]:
        N_tot, ts, cdf_t, lm, cdf_M, _ = compute_evo_rate(st8, 5.0, 9.0, b_max_fac=5.0, use_l_all=la)
        rng = np.random.default_rng(1001)
        sb, x0s, v0s, timps, Ms, rss, itf = sample_batch_encounters(st8, B_pair, N_tot, ts, cdf_t, lm, cdf_M, rng,
                                                                    profile='vlii', A_r=Ar, shrink_b=sh)
        xv_nl = integrate_batch_nl(st8, B_pair, sb, x0s, v0s, timps, Ms, rss, itf, t_window=80.0, dt_int=2.5)
        xv_cl = integrate_batch_cart_linear(st8, B_pair, sb, x0s, v0s, timps, Ms, rss, t_window=80.0, dt_int=2.5)
        sv_n, _, sw_n, _ = measure_batch(xv_nl, st8['pv'], st8['pp'])
        sv_c, _, sw_c, _ = measure_batch(xv_cl, st8['pv'], st8['pp'])
        qn = np.percentile(sv_n[:, 1], [50, 68, 95]); qc = np.percentile(sv_c[:, 1], [50, 68, 95])
        wn = np.percentile(sw_n[:, 1], [50, 95]); wc = np.percentile(sw_c[:, 1], [50, 95])
        pair_res[cname] = (qn, qc, wn, wc)
        print(f"  3C Paired {cname:18s} (<N>={N_tot:5.1f}): NL sv={qn[0]:.2f}/{qn[1]:.2f}/{qn[2]:.2f} (sw95={wn[1]:.2f}) | "
              f"CartLin sv={qc[0]:.2f}/{qc[1]:.2f}/{qc[2]:.2f} (sw95={wc[1]:.2f}, infl={qc[2]/qn[2]:.2f}x, slope={wc[1]/qc[2]:.2f})")
    assert pair_res['8Gyr_Ar03_SHR_LALL'][1][2] > 1.25 * pair_res['8Gyr_Ar03_SHR_LALL'][0][2]
    assert pair_res['8Gyr_Ar03_SHR_LALL'][1][2] > 5.0

    # 3D: Direct Same-Encounter Validation of Module 6 Track-Projected Adjoint Linear Superposition vs Direct 6D NL
    models_6 = [(3.5, 2e4), (5.0, 2e4), (8.0, 2e4), (3.5, 1e5), (5.0, 1e5), (8.0, 1e5)]
    caches_val = [build_adjoint_cache(GD1_PROG_M21, ag, Ms, N_arm=120, dt_adj=1.5, M_slices=51, seed=42+i)
                  for i, (ag, Ms) in enumerate(models_6)]
    B_val = 30
    print(f"  3D Paired 6-Model Same-Encounter Validation: Direct 6D NL vs Module 6 TrackAdj (6 streams x B={B_val} = {6*B_val} runs/regime, dt_snap=0):")
    v3d_stats, v3d_bfs = run_paired_nl_vs_trackadj_6model(caches_val, obs_dict, B_per=B_val)
    for rname, s in v3d_stats.items():
        qn, qa = s['qn'], s['qa']
        print(f"    {rname:10s}: NL b1={qn[0]:.2f}/{qn[1]:.2f}/{qn[2]:.2f} (sw95={s['wn']:.2f}, fp={s['fp_n']:.2f}) | "
              f"Adj b1={qa[0]:.2f}/{qa[1]:.2f}/{qa[2]:.2f} (sw95={s['wa']:.2f}, fp={s['fp_a']:.2f}) | "
              f"med(Adj/NL)={s['med_rat']:.3f} [{s['q16_rat']:.2f}-{s['q84_rat']:.2f}], d={s['med_d']:+.3f}, r={s['corr']:.2f}, q95_rat={s['q95_rat']:.2f}x")
        assert 0.93 <= s['med_rat'] <= 1.05, f"TrackAdj median bias out of range for {rname}: {s['med_rat']}"
        assert abs(s['fp_a'] - s['fp_n']) <= 0.06, f"TrackAdj pass-rate mismatch for {rname}: {s['fp_a']} vs {s['fp_n']}"
    print("    Paired 6-model BF(0.3/1.0) [Direct 6D NL vs TrackAdj on identical encounters]:")
    for dn, bf in v3d_bfs.items():
        print(f"      {dn:22s}: Static VLII NL={bf['vlii_nl']:6.2f} vs Adj={bf['vlii_adj']:5.2f} | "
              f"EvoCDM NL={bf['evo_nl']:5.2f} vs Adj={bf['evo_adj']:5.2f}")

    # --------------------------------------------------------------------------
    # MODULE 4: Direct 6D Nonlinear Mass-Decade Heating Decomposition
    # --------------------------------------------------------------------------
    print(f"\n[MODULE 4] Direct 6D NL Mass-Decade Heating Decomposition (8 Gyr, 2e4 Msun, B=30/decade) [{time.time()-t_start:.1f}s]")
    # Exact matched dt_int=2.5 unperturbed baseline
    xv0_m = integrate_batch_nl(st8, 1, np.zeros(0, dtype=np.int64), np.zeros((0,3)), np.zeros((0,3)),
                               np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0, dtype=np.int64), t_window=80.0, dt_int=2.5)
    sv0_8, _, sw0_8, _ = measure_batch(xv0_m, st8['pv'], st8['pp'])
    sv0_mid = float(sv0_8[0, 1])
    for Ar in [1.0, 0.1]:
        dec_vars = []; q95s = []
        for lm0, lm1 in [(5.0, 6.0), (6.0, 7.0), (7.0, 8.0), (8.0, 9.0)]:
            N_tot, ts, cdf_t, lm, cdf_M, _ = compute_evo_rate(st8, lm0, lm1, b_max_fac=5.0)
            rng = np.random.default_rng(2026 + int(lm0*10) + int(Ar*100))
            sb, x0s, v0s, timps, Ms, rss, itf = sample_batch_encounters(st8, 30, N_tot, ts, cdf_t, lm, cdf_M, rng, profile='vlii', A_r=Ar)
            xv = integrate_batch_nl(st8, 30, sb, x0s, v0s, timps, Ms, rss, itf, t_window=80.0, dt_int=2.5)
            sva, _, _, _ = measure_batch(xv, st8['pv'], st8['pp'])
            dv2 = float(np.mean(np.maximum(sva[:, 1]**2 - sv0_mid**2, 0.0)))
            dec_vars.append(dv2); q95s.append(float(np.percentile(sva[:, 1], 95)))
        pcts = [round(100.0 * v / max(sum(dec_vars), 1e-12), 2) for v in dec_vars]
        print(f"  A_r={Ar:3.1f}: mid_sv q95 [5-6,6-7,7-8,8-9]={[round(x,3) for x in q95s]} (base={sv0_mid:.3f}) | "
              f"var_frac% = {pcts} (M>=1e7: {pcts[2]+pcts[3]:.1f}%)")
        assert pcts[2] + pcts[3] > 88.0, f"Expected >88% heating from M>=1e7, got {pcts}"
        assert (q95s[0] - sv0_mid) < 0.05

    # --------------------------------------------------------------------------
    # MODULE 5: Direct 6D NL Evolved-CDM, Growing MW (8-12 Gyr), Rare Encounters, & 10-12 Gyr BFs
    # --------------------------------------------------------------------------
    print(f"\n[MODULE 5] Direct 6D NL Evolved-CDM, Growing MW (8-12 Gyr), Rare Encounters & 10-12 Gyr BFs [{time.time()-t_start:.1f}s]")
    st8_lt = build_stream_base(GD1_PROG_M21, 8.0, 2e4, N_arm=120, dt=1.0, qy=0.95, qz=0.90, lmc_on=True, seed=42)
    st10 = build_stream_base(GD1_PROG_M21, 10.0, 5e4, N_arm=120, dt=1.0, growing=True, seed=42)
    st12 = build_stream_base(GD1_PROG_M21, 12.0, 8e4, N_arm=120, dt=1.0, growing=True, seed=42)

    nl_cases = [
        ("S_8Gyr_2e4_VLII_CDM",      st8,    'vlii',      1.0, 0.000, 1.00, 0.0, 0.0, False),
        ("S_8Gyr_2e4_VLII_Ar0.3",    st8,    'vlii',      0.3, 0.000, 1.00, 0.0, 0.0, False),
        ("S_8Gyr_2e4_VLII_Ar0.1",    st8,    'vlii',      0.1, 0.000, 1.00, 0.0, 0.0, False),
        ("E_8Gyr_2e4_TNFW_EvoCDM",   st8,    'ch26_tnfw', 1.0, 0.259, 0.70, 0.4, 0.4, True),
        ("E_8Gyr_2e4_LMC_Triax_Evo", st8_lt, 'ch26_tnfw', 1.0, 0.259, 0.70, 0.4, 0.4, True),
    ]
    nl_q95 = {}
    for lbl, sto, prof, Ar, gam, fd, slr, hsc, esig in nl_cases:
        N_tot, ts, cdf_t, lm, cdf_M, _ = compute_evo_rate(sto, 5.0, 9.0, b_max_fac=5.0, gamma_gyr=gam, f_disk=fd, evolve_sig=esig)
        rng = np.random.default_rng(7001)
        sb, x0s, v0s, timps, Ms, rss, itf = sample_batch_encounters(sto, 40, N_tot, ts, cdf_t, lm, cdf_M, rng,
                                                                    profile=prof, A_r=Ar, sig_ln_r=slr, host_scatter=hsc, evolve_sig=esig)
        xv = integrate_batch_nl(sto, 40, sb, x0s, v0s, timps, Ms, rss, itf, t_window=80.0, dt_int=2.5)
        sva, svt, swa, _ = measure_batch(xv, sto['pv'], sto['pp'])
        qa = np.percentile(sva[:, 1], [50, 68, 95]); qt = np.percentile(svt[:, 1], [50, 68, 95]); qw = np.percentile(swa[:, 1], [50, 95])
        nl_q95[lbl] = (qa[2], qt[2])
        print(f"  {lbl:26s} (<N>={N_tot:5.1f}): sv_all={qa[0]:.2f}/{qa[1]:.2f}/{qa[2]:.2f} | "
              f"sv_thin(|dp2|<.75)={qt[0]:.2f}/{qt[1]:.2f}/{qt[2]:.2f} | sw={qw[0]:.2f}/{qw[1]:.2f} | f(sw<.75)={np.mean(swa[:,1]<0.75):.2f}")
    assert nl_q95['E_8Gyr_2e4_TNFW_EvoCDM'][0] > nl_q95['S_8Gyr_2e4_VLII_CDM'][0]

    # Exact inhomogeneous Poisson close-encounter probabilities (b <= 1.5*r_50)
    for st_nm, sto, gam, fd in [('8Gyr EvoCDM', st8, 0.259, 0.70), ('12Gyr EvoCDM', st12, 0.259, 0.70)]:
        _, _, _, _, _, int_Kt = compute_evo_rate(sto, 5.0, 9.0, gamma_gyr=gam, f_disk=fd, evolve_sig=True)
        lm89 = np.linspace(8.0, 9.0, 100); M89 = 10.0**lm89
        lam89 = float(np.trapezoid(int_Kt * (1.5 * 0.4 * (M89/1e7)**0.4) * 2.02e-13 * (M89/2.52e7)**(-1.9) * M89 * np.log(10.0), lm89))
        print(f"  Close encounter rate (b<=1.5 r_50, M in [1e8,1e9]) {st_nm}: <N>={lam89:.3f}, P(>=1)={1-np.exp(-lam89):.3f}")

    # Direct 6D NL 10-12 Gyr Growing-MW EvoCDM sweep (A_r_evo in {0.15, 0.30, 1.00}, B=45/age = 90/Ar!)
    ar_nl = [0.15, 0.30, 1.00]
    nl_sv_d = {a: [] for a in ar_nl}; nl_svt_d = {a: [] for a in ar_nl}; nl_sw_d = {a: [] for a in ar_nl}; nl_cnt_d = {a: [] for a in ar_nl}
    for sto, ag in [(st10, 10), (st12, 12)]:
        N_tot, ts, cdf_t, lm, cdf_M, _ = compute_evo_rate(sto, 5.0, 9.0, b_max_fac=5.0, gamma_gyr=0.259, f_disk=0.70, evolve_sig=True)
        for a in ar_nl:
            rng_n = np.random.default_rng(5000 + ag*100 + int(a*100))
            sb, x0s, v0s, timps, Ms, rss, itf = sample_batch_encounters(sto, 45, N_tot, ts, cdf_t, lm, cdf_M, rng_n,
                                                                        profile='ch26_tnfw', A_r=a, sig_ln_r=0.4, host_scatter=0.4, evolve_sig=True)
            xv = integrate_batch_nl(sto, 45, sb, x0s, v0s, timps, Ms, rss, itf, t_window=80.0, dt_int=2.5)
            sva, svt, swa, ca = measure_batch(xv, sto['pv'], sto['pp'])
            nl_sv_d[a].append(sva); nl_svt_d[a].append(svt); nl_sw_d[a].append(swa); nl_cnt_d[a].append(ca)
            if a == 1.00:
                qa = np.percentile(sva[:, 1], [50, 68, 95]); qt = np.percentile(svt[:, 1], [50, 68, 95]); qw = np.percentile(swa[:, 1], [50, 95])
                nl_q95[f'E_{ag}Gyr'] = (qa[2], qt[2])
                print(f"  E_{ag}Gyr_Grow_EvoCDM     (<N>={N_tot:5.1f}): sv_all={qa[0]:.2f}/{qa[1]:.2f}/{qa[2]:.2f} | "
                      f"sv_thin(|dp2|<.75)={qt[0]:.2f}/{qt[1]:.2f}/{qt[2]:.2f} | sw={qw[0]:.2f}/{qw[1]:.2f} | f(sw<.75)={np.mean(swa[:,1]<0.75):.2f}")
    sva_1012 = np.vstack(nl_sv_d[1.00]); svt_1012 = np.vstack(nl_svt_d[1.00]); swa_1012 = np.vstack(nl_sw_d[1.00])
    qa12 = np.percentile(sva_1012[:, 1], [50, 68, 95]); qt12 = np.percentile(svt_1012[:, 1], [50, 68, 95]); qw12 = np.percentile(swa_1012[:, 1], [50, 95])
    print(f"  E_10-12Gyr_Combined (N=90): sv_all={qa12[0]:.2f}/{qa12[1]:.2f}/{qa12[2]:.2f} | "
          f"sv_thin(|dp2|<.75)={qt12[0]:.2f}/{qt12[1]:.2f}/{qt12[2]:.2f} | sw={qw12[0]:.2f}/{qw12[1]:.2f} | f(sw<.75)={np.mean(swa_1012[:,1]<0.75):.2f}")
    assert qa12[2] > 2.8 and qt12[2] < 3.0 and nl_q95['E_12Gyr'][0] > 2.5

    # Rare old strong encounter check (M=3e8 Msun, t in [-4.5,-1.5] Gyr, B=30): EvoCDM TNFW -1sig vs SIDM Ar=0.1
    M_rare = 3.0e8; r50_m = 0.4 * (M_rare / 1e7)**0.4
    for rname, r50_u, is_t in [('EvoCDM TNFW -1sig', r50_m*np.exp(-0.4), 1), ('SIDM Hern Ar=0.1', 0.1*1.05*np.sqrt(M_rare/1e8)*(1+np.sqrt(2)), 0)]:
        rng_r = np.random.default_rng(8888)
        B_r = 30
        sb_r = np.arange(B_r, dtype=np.int64)
        t_r = rng_r.uniform(-4500.0, -1500.0, B_r)
        p1_r = rng_r.uniform(-55.0, -5.0, B_r)
        b_r = rng_r.uniform(0.0, 1.5*r50_m, B_r)
        ang_r = rng_r.uniform(0.0, 2*np.pi, B_r)
        # Use prebuilt patch table on st8
        p1_nodes = st8['_patch_p1']; p_tr = st8['_patch_tr']; n_t = len(st8['_patch_t']); n_p = len(p1_nodes)
        tf = np.clip(-t_r / st8['t_age'] * (n_t - 1), 0.0, n_t - 1.000001); ti0 = tf.astype(np.int64); wt_f = (tf - ti0)[:, None]
        pf = np.clip((p1_r - p1_nodes[0]) / (p1_nodes[1] - p1_nodes[0]), 0.0, n_p - 1.000001); pi0 = pf.astype(np.int64); wp_f = (pf - pi0)[:, None]
        W0 = ((1-wt_f)*(1-wp_f)*p_tr[ti0, pi0] + (1-wt_f)*wp_f*p_tr[ti0, pi0+1] + wt_f*(1-wp_f)*p_tr[ti0+1, pi0] + wt_f*wp_f*p_tr[ti0+1, pi0+1])
        xs, vs = W0[:, :3], W0[:, 3:]
        T = vs/np.linalg.norm(vs, axis=1, keepdims=True); Bv = np.cross(xs, vs); Bv /= np.linalg.norm(Bv, axis=1, keepdims=True); Nv = np.cross(Bv, T)
        sig = 180.0 * KMS_TO_KPC_MYR
        vp = rng_r.normal(0.0, sig, B_r); wp = np.sqrt(rng_r.chisquare(3.0, B_r))*sig*np.where(rng_r.random(B_r)<0.5, 1.0, -1.0)
        ca, sa = np.cos(ang_r)[:, None], np.sin(ang_r)[:, None]
        v0_r = vp[:, None]*T + wp[:, None]*(-Nv*sa + Bv*ca); x0_r = xs + b_r[:, None]*(Nv*ca + Bv*sa)
        rs_r = np.full(B_r, r50_u / X50_TNFW if is_t else r50_u / (1.0 + np.sqrt(2.0)))
        xv_r = integrate_batch_nl(st8, B_r, sb_r, x0_r, v0_r, t_r, np.full(B_r, M_rare), rs_r, np.full(B_r, is_t, dtype=np.int64), t_window=80.0, dt_int=2.5)
        sva_r, svt_r, swa_r, _ = measure_batch(xv_r, st8['pv'], st8['pp'])
        mx_sv = np.max(sva_r, axis=1); mx_sw = swa_r[np.arange(B_r), np.argmax(sva_r, axis=1)]
        q_r = np.percentile(mx_sv, [50, 68, 95]); qw_r = np.percentile(mx_sw, [50, 95])
        print(f"  Rare old 3e8 Msun ({rname:18s}): max_bin_sv={q_r[0]:.2f}/{q_r[1]:.2f}/{q_r[2]:.2f} km/s, sw={qw_r[0]:.2f}/{qw_r[1]:.2f} deg")

    print("  Direct 6D NL 10-12 Gyr Growing-MW EvoCDM Bayes Factors (90 trials per A_r_evo, ZERO linearization):")
    bf_1012 = {}
    for dname in ['D1_Nib26_Fig10', 'D3_DESI_AstroVB_sb05', 'D3b_DESI_AstroVB_sb10', 'D4_DESI_Pthin75_sb05', 'D4b_DESI_Pthin75_sb26']:
        Ls = {a: float(np.mean(score_weights(np.vstack(nl_sv_d[a]), np.vstack(nl_sw_d[a]), np.vstack(nl_cnt_d[a]), obs_dict[dname]))) for a in ar_nl}
        bf03 = Ls[0.30] / max(Ls[1.00], 1e-30); bf15 = Ls[0.15] / max(Ls[1.00], 1e-30)
        bf_1012[dname] = (bf03, bf15)
        print(f"    {dname:22s}: L(0.15/0.30/1.00)={Ls[0.15]:.4f}/{Ls[0.30]:.4f}/{Ls[1.00]:.4f} | BF(0.3/1.0)={bf03:.2f}, BF(0.15/1.0)={bf15:.2f}")
    assert bf_1012['D1_Nib26_Fig10'][0] < 4.0 and bf_1012['D3b_DESI_AstroVB_sb10'][0] < 3.5 and bf_1012['D4_DESI_Pthin75_sb05'][0] < 3.5

    # --------------------------------------------------------------------------
    # MODULE 6: Track-Projected Symplectic Adjoint Linear-Superposition Bayesian Engine
    #   (A) Approximate Static VLII Baseline / Diagnostic Control & #10566 Diagnosis
    #   (B) Strictly Like-for-Like Static VLII vs Evolved CDM (3.5-8 Gyr) across D1-D4
    #       with BOTH 1-sided [32%,5%] and 2-sided [16%,8%,2.5%] Model II quantiles
    #       and explicit mass-by-mass residual discrepancy quantification
    # --------------------------------------------------------------------------
    print(f"\n[MODULE 6] Track-Projected Adjoint Linear-Superposition Bayesian Refits (3.5-8 Gyr) [{time.time()-t_start:.1f}s]")

    # Progenitor at +20 deg (to reproduce #10566's exact static baseline failure)
    orb_nm = integrate_orbit_single(GD1_PROG_M21, 0.0, -100.0, 1000)
    p1_n, _, _, _ = sim_to_gd1_obs(orb_nm)
    GD1_PROG_P20 = orb_nm[np.argmin(np.abs(p1_n - 20.0))].copy()

    caches_p20 = [build_adjoint_cache(GD1_PROG_P20, ag, Ms, N_arm=180, dt_adj=2.0, M_slices=51, seed=42+i)
                  for i, (ag, Ms) in enumerate(models_6)]
    pools_p20 = [build_sparse_pool_from_cache(c, profile='vlii', L_per_bin=110, seed=42+i)
                 for i, c in enumerate(caches_p20)]
    res_p20 = run_bayesian_suite(pools_p20, obs_dict, c2_vlii_fast, host_scatter=0.0, N_per=8000, seed=303,
                                 datasets=('D1s_SplitNorm', 'D1_Nib26_Fig10'), run_free=False)
    r_10566 = res_p20['D1s_SplitNorm']
    print(f"  [#10566 Diagnosis: P20 + SplitNorm] BF1={r_10566['bf1']:.2f}, M2 1-sided 68% LL={[int(round(x)) for x in r_10566['c2_68']]} (near prior {pr_vlii_68}!)")
    assert r_10566['bf1'] < 1.6

    # Build M21 6-model adjoint cache ONCE at high particle resolution (N_arm=450 -> 900 particles/stream)
    # and reuse across M0 (Approximate Static VLII Baseline), M1 (Evolved CDM), and M1-EvoHern-SamePrior
    caches_m21 = [build_adjoint_cache(GD1_PROG_M21, ag, Ms, N_arm=450, dt_adj=1.5, M_slices=51, seed=42+i)
                  for i, (ag, Ms) in enumerate(models_6)]
    pools_m0 = [build_sparse_pool_from_cache(c, profile='vlii', L_per_bin=150, seed=42+i)
                for i, c in enumerate(caches_m21)]
    res_m0 = run_bayesian_suite(pools_m0, obs_dict, c2_vlii_fast, host_scatter=0.0, N_per=12000, seed=101)

    pools_m1 = [build_sparse_pool_from_cache(c, profile='ch26_tnfw', gamma_gyr=0.259,
                                             f_disk=0.70, sig_ln_r=0.4, evolve_sig=True, L_per_bin=150, seed=142+i)
                for i, c in enumerate(caches_m21)]
    res_m1 = run_bayesian_suite(pools_m1, obs_dict, c2_ch26_fast, host_scatter=0.4, N_per=12000, seed=202)

    pools_m1p = [build_sparse_pool_from_cache(c, profile='vlii', gamma_gyr=0.259,
                                              f_disk=0.70, sig_ln_r=0.4, evolve_sig=True, L_per_bin=150, seed=242+i)
                 for i, c in enumerate(caches_m21)]
    res_m1p = run_bayesian_suite(pools_m1p, obs_dict, c2_vlii_fast, host_scatter=0.4, N_per=12000, seed=252,
                                 datasets=('D1_Nib26_Fig10', 'D3_DESI_AstroVB_sb05', 'D3b_DESI_AstroVB_sb10', 'D4_DESI_Pthin75_sb05'))

    # Audit M0 approximate static baseline vs Nibauer+26 Fig. 12 parameters & Fig. 9 quantile conventions
    mp0 = res_m0['D1_Nib26_Fig10']['m2_params']
    print(f"\n  [Static Baseline Audit: M0 on D1 vs Nibauer+26 Fig. 12 & Fig. 9 (NOT claimed as exact Model II reproduction)]")
    print(f"    M0 D1 Model II params (ESS={res_m0['D1_Nib26_Fig10']['ess2']:.0f}): "
          f"a1={mp0['a1'][1]:.3f} [{mp0['a1'][0]:.3f},{mp0['a1'][2]:.3f}] (Fig12: -0.578 [-0.865,-0.136]), "
          f"a2={mp0['a2'][1]:.3f} [{mp0['a2'][0]:.3f},{mp0['a2'][2]:.3f}] (Fig12: 7.581 [5.985,8.593])")
    print(f"    al1={mp0['al1'][1]:.3f} [{mp0['al1'][0]:.3f},{mp0['al1'][2]:.3f}] (Fig12: 0.482 [0.141,0.820]), "
          f"al2={mp0['al2'][1]:.3f} [{mp0['al2'][0]:.3f},{mp0['al2'][2]:.3f}] (Fig12: 0.160 [0.040,0.465]), "
          f"norm={mp0['norm'][1]:.3f}, f_clip(1e5,Ar=0.1)={100*mp0['f_clip5']:.1f}%")
    m0_d1 = res_m0['D1_Nib26_Fig10']
    print(f"    M0 D1 c_-2 1-sided [32%,5%]      : {[int(round(x)) for x in m0_d1['c2_68']]} / {[int(round(x)) for x in m0_d1['c2_95']]} (32% saturates at 589 boundary)")
    print(f"    M0 D1 c_-2 2-sided [16%,8%,2.5%] : {[int(round(x)) for x in m0_d1['c2_2s_68']]} / {[int(round(x)) for x in m0_d1['c2_2s_84']]} / {[int(round(x)) for x in m0_d1['c2_2s_95']]}")
    print(f"    Nibauer+26 Fig. 9 [68%,84%,95%]  : {NIB26_M2_PUB_68} / {NIB26_M2_PUB_84} / {NIB26_M2_PUB_95}")

    for title, res in [("M0: APPROXIMATE STATIC VLII BASELINE (3.5-8 Gyr, TrackAdj, Hernquist, VLII prior)", res_m0),
                       ("M1: EVOLVED CDM (3.5-8 Gyr, TrackAdj, TNFW + scatter + gamma=0.259 + disk 0.70 + 40% host, EvoCDM prior)", res_m1),
                       ("M1-EvoHern-SamePrior: EVOLVED RATES+SCATTER (3.5-8 Gyr, TrackAdj, Hernquist on IDENTICAL VLII prior)", res_m1p)]:
        print(f"\n  --- {title} ---")
        print(f"  {'Dataset':22s} | {'M1@CDM 50(16-84)<95':21s} | {'M1<95':5s} | {'BF1':6s} | {'M2 1s [32%/5%]':28s} | {'M2 2s [16%/2.5%]':28s} | {'M2-Free BF [5-6..8-9]':24s}")
        for dname, r in res.items():
            q = r['m1_cdm']
            c68 = [int(round(x)) for x in r['c2_68']]; c95 = [int(round(x)) for x in r['c2_95']]
            c16 = [int(round(x)) for x in r['c2_2s_68']]; c25 = [int(round(x)) for x in r['c2_2s_95']]
            bfd = [round(x, 2) for x in r['bf_dec']]
            s1s = f"{c68}/{c95}"; s2s = f"{c16}/{c25}"
            print(f"  {dname:22s} | {q[1]:.2f} ({q[0]:.2f}-{q[2]:.2f})<{q[3]:.2f} | <{r['m1_ub95']:.2f} | {r['bf1']:6.2f} | {s1s:28s} | {s2s:28s} | {str(bfd):24s}")

    # Explicit Mass-by-Mass Residual Discrepancy Table for M1 Evolved CDM (Reviewer Point 1)
    print(f"\n  [Mass-by-Mass Residual Discrepancy: M1 Evolved CDM Model II vs Evolved-CDM Benchmarks [73.2, 62.5, 53.4]]")
    print(f"  Prior-only EvoCDM M2: 1-sided q5%={pr_ch26_95}, 2-sided q2.5%={pr_ch26_2s[2]} | EvoCDM +/-1sig=[49.1-109.2, 41.9-93.3, 35.8-79.7]")
    clean_ds = ('D1_Nib26_Fig10', 'D3_DESI_AstroVB_sb05', 'D3b_DESI_AstroVB_sb10', 'D4_DESI_Pthin75_sb05')
    for dn in clean_ds:
        r = res_m1[dn]
        c95 = r['c2_95']; c25 = r['c2_2s_95']
        rat95 = [round(c95[j] / c2_ch26[j], 2) for j in range(3)]
        rat25 = [round(c25[j] / c2_ch26[j], 2) for j in range(3)]
        print(f"    {dn:22s}: 1s q5%={[int(round(x)) for x in c95]} (ratio/EvoCDM={rat95}) | "
              f"2s q2.5%={[int(round(x)) for x in c25]} (ratio/EvoCDM={rat25}) | M1<95={r['m1_ub95']:.2f}")

    # Key scientific assertions verifying all core conclusions & all 3 reviewer requirements
    # 1) Approximate static baseline recovers Model I preference & Fig. 12 boundary clipping (unlike #10566)
    assert res_m0['D1_Nib26_Fig10']['bf1'] > 3.5
    assert res_m0['D1_Nib26_Fig10']['m1_ub95'] < 1.00
    assert mp0['f_clip5'] > 0.68 and abs(m0_d1['c2_68'][0] - 589.5) < 1.5
    # 2) Model II-Free shows zero compactness preference at 1e5-1e6 Msun
    assert res_m0['D1_Nib26_Fig10']['bf_dec'][0] < 1.3 and res_m0['D1_Nib26_Fig10']['bf_dec'][3] > 2.2
    # 3) Reviewer Point 1 honest mass-by-mass verification in M1 Evolved CDM:
    #    - Model I (mass-independent) IS consistent with A_r,evo = 1 at 95% across all clean datasets D1, D3, D3b, D4
    for dn in clean_ds:
        assert res_m1[dn]['m1_ub95'] > 1.00, f"Expected Model I 95% UB > 1 on {dn}, got {res_m1[dn]['m1_ub95']}"
        # - Model II (monotonic broken power-law) 1-sided 95% LL EXCEEDS EvoCDM at 1e5 (73.2) and 1e6 (62.5),
        #   and exceeds prior-only 95% LL (85, 39); 2-sided 95% LL (q2.5%) also exceeds EvoCDM (73.2) and
        #   prior-only (64) at 1e5 Msun — confirming residual Model II discrepancy at 1e5-1e6 Msun!
        assert res_m1[dn]['c2_95'][0] > c2_ch26[0] and res_m1[dn]['c2_95'][0] > pr_ch26_95[0]
        assert res_m1[dn]['c2_2s_95'][0] > c2_ch26[0] and res_m1[dn]['c2_2s_95'][0] > pr_ch26_2s[2][0]
        assert res_m1[dn]['c2_95'][1] > c2_ch26[1] and res_m1[dn]['c2_95'][1] > pr_ch26_95[1]
        # - At 1e7 Msun, Model II 95% LL is consistent with EvoCDM (53.4, +1sig 79.7)
        assert res_m1[dn]['c2_95'][2] <= 60.0
    assert all(b < 2.3 for b in res_m1['D1_Nib26_Fig10']['bf_dec'])
    # 4) Over-subtracting sb=2.6 km/s on homogeneous DESI DR2 artificially inverts BF < 1
    assert res_m0['D4b_DESI_Pthin75_sb26']['bf1'] < 1.0 and res_m1['D4b_DESI_Pthin75_sb26']['bf1'] < 1.0
    # 5) On the IDENTICAL Hernquist profile + VLII prior, evolved rates+scatter relax Model II limits relative to M0
    assert res_m1p['D1_Nib26_Fig10']['c2_68'][2] < res_m0['D1_Nib26_Fig10']['c2_68'][2]
    assert res_m1p['D1_Nib26_Fig10']['c2_95'][2] < res_m0['D1_Nib26_Fig10']['c2_95'][2]

    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f}s (cpu={time.process_time():.1f}s)!")

if __name__ == '__main__':
    main()
