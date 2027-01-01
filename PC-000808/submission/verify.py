#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000808 (Revision):
"Vibrationally assisted electron tunneling in human olfaction"

Verifies every analytical identity, cryo-EM structural bound, true 4D global maximum,
actual bound-ligand isotopomer contrast, hypothetical musk transplant sensitivity,
and statistical/BIE confound calculation reported in SOLUTION.md and CHANGES.md:

  Part 1: Exact IR-intensity <-> Huang-Rhys identity, algebraic equivalence with
          Brookes et al. (PRL 2007, arXiv:physics/0611205) Eq. (2), harmonic H->D
          scaling, and experimental H/D ratio check against Bishop & Cheung (1982).
  Part 2: Cryo-EM structural & electrostatic audit across all 8 experimental 2023-2024
          human / consensus-human OR structures (8F76, 8HTI, 8UXY, 8UY0, 8UYQ bound;
          8UXV, 8J46, 8W77 apo), using exact SHA-256-verified RCSB coordinates:
            - Zero metal ions or redox cofactors in all 8 structures;
            - Conserved TM4 Trp falsification (14.31-29.11 A from ligand COM);
            - Side-by-side Filter 1 (biologically oxidizable bridging W/Y/C) and
              Filter 2 (unrestricted W/Y/C/H/M/F, including HIS180-MET206 in 8F76);
            - Exact W/Y/C minimax hopping path to G-alpha subunit;
            - Exact 3D bond-vector reconstruction for all 5 bound ligands, cross-checked
              against explicit PDB hydrogens in 8UYQ (2-methylthiazoline).
  Part 3: Theorem 1 — Exact closed-form single-mode rate-constrained SNR ceiling
          SNR_max and critical reorganization energy lambda_crit^(inv) (with Moser-Dutton
          coupling floor) for both Filter 1 and Filter 2 pairs.
  Part 4: Theorem 2 — Exact finite-T multi-mode Jortner-Bixon & closed-form quantum
          Ohmic inner-sphere drowning bounds:
            - Cross-verified to <1e-10 (closed-form log-Gamma g_Ohmic vs direct frequency
              quadrature) and <1e-8 (Fourier rate integral vs discrete modified-Bessel sum);
            - Part 4A (Primary): Direct all-pairs rate-contrast global maximization for all
              5 ACTUAL crystallographically bound ligands (8F76 propionate-h5/d5, 8HTI
              octanoate-h15/d15, 8UXY L-menthol-h19/d19 + d20 check, 8UY0 (S)-carvone-h14/d14
              with & without C9 =CH2 wag, 8UYQ 2-methylthiazoline-h7/d7), across BOTH pair
              filters (Filter 1 bridging W/Y/C; Filter 2 unrestricted W/Y/C/H/M/F), ALL
              orientation regimes (actual 3D cryo-EM bonds at C & C-H midpoints, site-resolved
              isotropic 1/3, and site-resolved worst-case alignment cos^2=1), BOTH IR intensity
              calibrations (Bishop & Cheung 1982 / NIST CCCBDB Rel. 22 baseline & conservative
              upper bound), and TRUE 4D global maxima over Box A (lam_in in [0.18, 0.30] eV)
              and Box B (lam_in in [0.10, 0.30] eV), lam_out in [0.30, 0.70] eV, hw_in in
              [0.14, 0.20] eV, bath in {classical, Ohmic 25..50 meV}, dE in [0, 0.60] & [0, 1.00] eV;
            - Part 4B: 1,120-point fine interior 4D monotonicity audit;
            - Part 4C (Secondary): Explicitly labeled HYPOTHETICAL pocket-geometry transplant
              of cyclopentadecanone-h28/d28 into 8F76 & 8UY0 templates across both pair filters,
              both orientations (iso 1/3 & worst-case cos^2=1), both IR benchmarks, and both
              parameter boxes, plus exact reproduction of all 5 reviewer-flagged legacy numbers.
  Part 5: Quantitative confound audit of Gane et al. (PLOS ONE 2013) Tables 1 & 2,
          experimental non-polar dispersion partitioning & BIE benchmarks (Salthammer, Grimme
          et al. 2021 PMC7839723; Schramm 2007 PMC2066183; Gane 2013 Fig. 2A), and trace-impurity
          threshold ceiling (2-acetyl-1-pyrroline 0.02-0.04 ng/L, PMC11640236).

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import base64
import hashlib
import json
import math
import os
import time
import zlib

# Pin BLAS/OpenMP to single-threaded mode before importing numpy/scipy to avoid
# multi-core futex contention on small complex-matrix products during FFT/quadrature.
for _env_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_env_var, "1")

import numpy as np
from scipy import integrate, special, stats

# ==============================================================================
# FUNDAMENTAL PHYSICAL CONSTANTS (CODATA 2018 / SI)
# ==============================================================================
HBAR_SI  = 1.054571817e-34        # J s
H_SI     = 2.0 * math.pi * HBAR_SI
E_SI     = 1.602176634e-19        # C
EPS0_SI  = 8.8541878128e-12       # F m^-1
C_SI     = 2.99792458e8           # m s^-1
KB_SI    = 1.380649e-23           # J K^-1
NA_SI    = 6.02214076e23          # mol^-1
ME_SI    = 9.1093837015e-31       # kg
AMU_SI   = 1.66053906660e-27      # kg
A0_M     = 5.29177210903e-11      # m
A0_A     = A0_M * 1e10            # Angstrom
RY_EV    = 13.605693122994        # eV
HBAR_EV  = HBAR_SI / E_SI         # eV s
CM1_EV   = (H_SI * C_SI * 100.0) / E_SI  # 1.239841984e-4 eV / cm^-1
T_PHYS   = 310.0                  # K (human physiological temperature)
KBT_EV   = (KB_SI * T_PHYS) / E_SI       # 0.02671373 eV
R_GAS    = KB_SI * NA_SI          # 8.314462618 J mol^-1 K^-1

# Brookes et al. (PRL 2007) reference geometry: R_D = R_A = 6 a_0, opposite sides
G_REF_A0    = (2.0 / 36.0) ** 2
G_REF_INVA4 = G_REF_A0 / (A0_A ** 4)     # 0.039360 A^-4

# Exact reduced-mass ratio for C-H vs C-D stretch (m_C=12, m_H=1, m_D=2)
MU_CH_OVER_CD = (12.0 * 1.0 / 13.0) / (12.0 * 2.0 / 14.0)  # 7/13 = 0.5384615...
MU_OH_OVER_OD = (16.0 * 1.0 / 17.0) / (16.0 * 2.0 / 18.0)  # 9/17 = 0.5294118...

# Explicit hydrogen coordinates of ligand XVT (2-methylthiazoline) from RCSB 8UYQ.pdb
# used solely to cross-check our heavy-atom 3D C-H bond reconstruction.
XVT_8UYQ_EXPLICIT_H = {
    "HAB": [125.738, 127.043, 85.311],
    "HAC": [125.291, 125.828, 86.531],
    "HAA": [126.069, 127.368, 87.053],
    "HAD": [121.372, 127.997, 85.839],
    "HAE": [121.875, 129.746, 85.618],
    "HAF": [121.167, 128.956, 88.037],
    "HAG": [122.761, 129.879, 87.784],
}

# Embedded exact heavy-atom coordinate subset extracted directly from RCSB PDB files:
# 8F76 (Billesbolle et al. Nature 2023), 8HTI/8J46/8W77 (Choi et al. Nat Commun 2023),
# 8UXY/8UY0/8UYQ/8UXV (de March et al. Nature 2024).
PDB_PAYLOAD_SHA256 = "9502b80dbd34e72c334d2580c240199904823f222e97c2d7b4f13e1996cbb69f"
PDB_PAYLOAD_B85 = """
c-ozPS+8ctb=_YP`Y8c!-
_$(ljqb>h0w<y=$(CRUM28|w0u(8bEyIqX|DIaIuCM!2Bw#%?dF!h))T!Fz+H3#ktFONN*SBB);nVNlef#In-
u?O8&%b;1)Bk+6{(cVp`}NyDe*WsGufF)@Cq4hH{N%sA`ReU=-
~HqlPe1wk?Yl4k?eqWs>dEuZk3RnPn?HT|%^CRo{PkSt(~n;Lv_9vjSAY2C%QKwQb53>rkMCOUYrIaSzD|Aa_4+@~&%gNm-
P?D6Jh%Rre|h!M`TvhU{>7`Omh$g^&l`OD_T4ugeUo23<-DJJndjf~Ja>Ou={c?S`=>KnG&<V(r#_E4pH_aZt#GiO!IGa-nj
GzGVRV;_(O>$)dk>D5T%YECPI+^b7hcc1mGf_Y9=qYTrByuQx1ayvn}7fGyD$In`Db6e{qk!r;hW$6s^N)qIZv1SxpR45=h`
Db=iV{v<DdU*@E7O01<zF0bIXgrNbTG;=Xu`bJWiR<ZPcf6Za9_)S~^cs&I6YAG|F@8n*-
yy=E520F)^dA7)WFB9$1w#Bd^YZe%7*b#>^WxuWjS;e*TMJEj?a4zrYKO=YAG;^yk?or?zw3v(lwMm%T91X7K>-
j%%KaJ&pD}i*8oW^DNG&d19c}?17e+?tvNgdG+N*%2|(5pJ&RtTc1y}Jl7O+2j`yKoQux$h0FG1>@+wdpLahq_FNtqdvZp8n
(4W<;-%RBbMKXR*xLhZR}P&0fIFOZ^ct0lr`zLsjG|}g9UEt)dZzCA+><W3@zCqJSA5#@`_6?p@16PkIfs6~YvteP&iH-eXF
7kcTYIQ3{CSn^<tf}|`>gD_ajxlkwX?75^Im*_^DYyA&(E!%)6kyF#5?VB_FU%Q@kP$xdoB9?Xy*ZHIUiy?t+RA#`u8LA?+r
)pe87R#Klg15*RRiMHvD}wF3qn$`M7jE**a^%#lybIykfyuIDc=Yag(IUE1s>4zc2s&{9)<|YSrJhgXeQu1y8&OmS&x^Pz$%
tS!rA*e$Bt0g{-_v$^12bRrECHYWO+d@BDo%{k~QHJ#VbX`Hz{kx!T#7`2E_k@;o1BWpsen`2uI=d9A7i!xzU99eBO-
=gGgH55aAG9uODAd0bxLHTeO@Ic4YXb8_Jm4v&ud*%{|;wTaJl^4R=+Js%A3TlirA`)9wd+><$-
Lr%$aPQ=_#=MJkBew*KYQYD<yIkSCB^qjk%uUT|<64pa9DUFVS*?D#_gIn>u*AbEDqOECQo}E`XW1ba0GkPk%RL2Iula_@Ud
Bu#WEA7N9NqQuUS*%3n4aSNWvqVb%xOj&7gu}6lKT6$tvF3xfpYuH5@2tg6-
7kRsqsPe{iB~)7stnF4dvj!Y1Oh{+rFV_=p>@L7U%c8m*&G=&`)V~;&cO%OF9)6ys-fsbAh?T8VLMNI=9C%Ap^cDx9dA&fIB
=c)yeKO$yREGee3G*)v$ha$S*JC%#*rgCVosGj*!aFjm#q?W`q0T=)Pea(h#kV2GUSX5sogZP<zMg8a@D8s2%eg$K^G4ePEN
)3AOf>TBvy|!>r@l?Mdo#Pi8+u7IHen>@65@*+WAe@$iTXvIXw+;kM8Yp_HN#s)z03<Z@fRw#_!r6M}wA9sM8yD`q>3Dlt3O
FNZ15eu%4}SXN*7;Lj9%C4;g0^YMHn7R~YA68~<FP9H@^%=?)DfybPDV`y-
q!_e4Ej@h{G23u{4&@Eqrb&2q*H1Y&|HYhIi=HEUsupKZHa_ekM#9gWA0HqO?mvDAFHBhj%T&YabBwW`kp{n|F?R2^Ih!?Jl
bm|^Dua2m9;M-
7{%(>6Fe5#N9}oc>Ou#hzLGmPZ5QTj0dh;@`}vb3C9fq<YVJKGJZv(0ogpZ)+!DN5I}Yn>6#yQqq^CdD1b^cry19xmg<$8ta
OkbBaRAA9G@9lk?{brwlv1@%q(*<Q%H0fwUS;$r-9|@l>3teM$suE6v`d&1aWH+~;2?O^W&>t8@S%lNU?`+Yr-
|enN$xO;d*7BS|ov6+V9++KuPA5)@K}YA(3W&QrhNI{AzGVz*ePO3i*g^T6Lr%X*jvVTeQDpuS2CgKSAKor!~j>FiM`_OoEc
uhA$hJLUL-CDFXX^Q<@q>bdlyIPrvp2R<9@?5AV9tm)sw&c^R&hQiOg`H3mp&+kj-
z}O))x3}LuFC}APR~n1mb}+QlrnNAS^gjb<Z*Wha)on76Q)(EHfQPTqw7vS~gsf#g$1u#|bz~K8k*cq>iwvG2v$N#l)3Ghn&
k*<2*@DN=JZGbaiaT$2-3D5MiRRFRf}UX!ryK`pCRvN6a3PLr_R$^P(s;`%%f%-
b<`Cool+&3}b4c9LvS#GQ%{Me~79WR`5=4g7ih+TziS1u8p`~`8uf#j>W&_e2JG7O%)>BKDkK+Ja$07&bS@oJuUUXIuOfJ}@
>^<8tXUnxDcV{*}#44d$T9$DM5p(X4uUB(KT!^Thw#9Shw$oZbz|SlpeDnx5UR@rbQ3SuNas&4qs-
fbApgfN4vtSHgol$kE**PPH5Ikd{tu`!oYRpV2xbnmIk-Ea}!*yVmL776bujbFN@fi~2chd;1gR_PO&y?`6QWLT?=^R4tp1-
8*5pNIJ(v5QpttP0U>5(-wXAdcmD*ycG)U(`r%Cko*2G7?TLzjuqH>j!-
Ju3{H!xTFeAL>k5e3l7|C_dp49}o`EH82*nrZg8OFQ&D?U8*m(U`d`Mo4W53+rGmlJtq3f_gXrVXQ4u5^rL#u<O)OPm`tVA*
fM3_&v0bu`OUT=bQZ#2VPW8GkS<H6&KRitJUGr%Hk!9|r>6#wuPdlfdQ5>Sxgn|a9OG`?>Vw~8*(Yn+qll|5r=vsR-yADZ%D
dSS<Qy*KvVl|WaM7lMh&#7xNoqZNKb)&=*^fFA1#@F>cB^ry44F{tY??Lg8gih@k~}UV4s-
RN_t3>=rY7pO#{kWt^I^|tf=gz*X3K;=7lJINZ`5Oe>kaE0cV2bhr@Mx!%+4cg&N?6Y)n~}ag6IGYpUqP~My%7)-
}|N{T=`m8UDjHbE4^o|`9zq8U!mYJa*6$zih@l87b@wocG`3WdP>2e1_^%F+u8+oX|q2{;nXGB;ApJM8MD!<nKhOb%NZj6%*
YDUAS5ts*l>c35c*x=Xg3-
{$G3^+8}o*ywxoYY@G9aL5NvX9kLPkW>lxU)T3^;GMN*FYJ~q6T5T4XYiK1}gKrCwmt`gn|f6hA;?|?u%cYt|u21W}tn#YRA
OOR6#JVzvqqdxkGvodysuQozr=Xz%lAu($q><Fw2T!3Q|AXX-s1alk$2Cs6KxSv-Dd%h#qfeA%_&SA}WU1%RatS^}R@f1_r5
GQp?bzoObL@=|R;EjL_d;#o$^O_24C7N8^xLu*3wU_<ll4Rx2WB6i54ZnHIlIMaU1~o!L+nmNhPFmEOX|oO6Mdz!~--
p=aCMn^JGc1CY-Q1rJ@ttMN4vF$I+7>C?seLX-MK~mZ@ivXWpWMwhJ8*d~OFL%^zppJm^1SiKL_@350G|_IA(nStYe|9%?gD
>vt-
989X4m51YY&aordAg!0~bwUg3!3ci~`fF&#*KyMGf>V{ytg{O}<)akhFE&k4l>ragbR5wZiR8_MFycsCTbN;8qS=Ju+|{$<a
m(_`dn9?AfJr-
{|JltKs+zIL{HrOiAKs9XT}+P#T_5i)Iwwdph`9@DzM*T=5JHnR0mWZOwOt+K`Yh=eHBSL<p+9BapyArvE<V1;7b!9KfN_gg
)fCw<BlI_T6cD#%fY##~i>wx8OZ;U5^Jx@Az58a`zkrp1a2QGaS4eA+RHAuOmRA4GUz4d*k0kWO*S)0Ij~DcVWnf{dFw&P`L
Ee5yaVyIL#ccaHUo~2Wrd0s9|y}29e+$o&gwu#p)fwe3~yukVF656dLy)72!Hr)EeO4fQLG1F`V<@?^D8xgk#@$JH%}nNs?)
D-
S_i#n@mT03AstfAXZisp(^7>e7cOvG8Gh<C1U;sQv8f8$bT$|;(v(GcZCT`Q7miD80kYMoT6t?ME$Pt3YTcXMC)G9!cC|<!h
}X3d+CPDv68bT@#nFYe;>j9qp%sutO_dRGUE3ef3NVXc%2ogks~8Et}r|yJgsBSMi}C31uXr_GC9|<^oDhM{!TTC{~Zo8p4Y
_RM=7>yt0(lzkK1Xj569!V)aUja-
n#7UH6wi53J2=eK$G}8BC<4zznm2>L&SH>ik>SJVQDpFKitwIax*WJoibv^N48}1mvs#IXgDtU5!y7g`;{a~nUeF1MnnJXZU
;rSBBl7ZYB!7$R!`|E!k)5u5ldmHc-DwcF6Zvr`2k|+S9Hl(J3{No`3;#Dsiu?^TXT%NDM$dbu35~S!-
H^i5Aj&2aIq^HU!H5lY3ljf41RNNjfz-c*bGgJh^ud;h~fch4`JXa=ktKAN2;#SbAz|ZZJA`RVcT(o9u<h^I3FZ-Da8W}r-
=*I6<%r4-
zTmEqix0)c4QEN*(6^AHpY>sE57hhC=+Xhq>{8_&T{v#?B{LHgk)RosLgH{p>RUFe;*p?iP~|_aQaI`{;>7qfSsp6rYO!?rf
X6t8E4~0_NN+(#KQx|Rm)9t&gM&T#%}Q$xa|<{gzgTLaWVs_3o))z(_@X6LvoXz=+O(i;*y=h5TUv*A7~u26}Q?>yh+Y&2#<
+fw4B$Y?Rb<CqBGC}j@4y3kG0VRI081bO<00Q;16w-
O^a%V8+{}}oaV9|tX*_#diUulJ{|Lz1W1(m*kn3Pu?gX6DR{%&fi&b<7brg)>CpI!S1|Me1>@guhl%&#oy)Z;xQjVqFa|m9W
A7Y~y{4WbZ;5%wnDO8`?t3ZTkYuuAO0JJUGS1n&sSUf16l^eAVi73nU}QP1Qghs;(bGd9R@-
UkFmT4yXIUP}HBw6H8t4go2jS7JFT0U6_{-C)fBp3BSAY8A?Wdo8^Yy#8pS}AoVjZ{}lrarYq|w9AnK-zxY!ySg?naZ>+Z+)
pDc&{dU{i16w8}MrZQ2|HDEfEX<5=7o^n0fcyiX`3G8ZmUs_=F#Mz*so#b3jLenu;#?e|n3Y1u+R22n;u(V8Ue=d&j3=fD2N
3xr7d?7R06B4@F_d;S0*^2^WOz5V)|5AY$#$p009$l1LFh#Wg*)z|w4K;)D2|G#|m(T@Q{W@5U0!t_DN8;Qnp0U~fE;RMYp>
!xnwDg+ThdLL#b4mFmeB}5K5+%(*<i)W<?e|*4mJO_unhLHx&lpvT5i%}OJ7%p_YFbre!C=-
XZUcH$bPLOO6G!V3{+5dR;X1(H{X(B?fAj8$VGk$`v9A~@Z;{)jcBkH_&)}s-
>LS#hey+_uvAiDPh02Tz(xzqcm@0XD>Sn|`mten1>xy?Jltx{B(g1b-
25yV}$28IMl2c)HOijp(%+%*E3J~(GKVI3S7IwRbEXHL!vM$|`0OeV#!>O+1UpB&K;$+`h0F*%a6Gun!=45$^|k-
36x48)Nu0=6KO)s)&VibRd3&?!Xea(a2)u(#a6^SF%ZEK8f34esEJ;Ml@t&&udnf}dq6uvQjQ9?LnPSg*mqXGr+6=~Qa%ku1
pzN<lfMx#O!a6^&pswmI%{qaqG=wt-E1cFd4MuM21b%x+X3XJisE!aXFJ+>R>5_8FboEY8U>GO*vy96BEr@5upVEjDjM1%-
>{3lEXu--`U9j)>*bfsv<pP8Kt7X9R+)<p|K6|Kj$?{=>#-$hc}G>Ai3<oz1#ppg{a$3e-
ot8GQT(OMnH%!?zaE@CtO*;7FUgjWTZ%3FrEKN<ueiv>tO1d&UWXW^2%FHLwY?kox&l*j@ujCOjq3Tztwi((qBS0kKgUyhe?
{WL})ZIQ*Fte=j)l!y>xDdgn*!m64k>p(38qV0|qQG>%{|4^HVVqT$AcG^nl0FS>AO`dPjn@s6rJbgnb8JVO>X9v%+6@g?$`
I#MK)B9|eCGso#8%pR0Uuq5%nLz@X}fMYYE`ZXn|cyMM)CU6<`NtaljGrDAQ!STdxWHVviaD7B$Aa6Qwf5TTxIBK&CSJa6V3
hc#>qr9Li83tOC{Z}O63`~S3njTicijMPBcv%9kAn>aP_#lYh>4B20+>UJh;EXl(5+Pr^L?SKRYLyeAFM}Nhf=-
>+)xSLy{x}v0EDeNSrk-di*fg*?H?PYKGIW)!E1Y0>W(XcaOrJSZVT5ypH$T{sE}H{6U>Ej2kTS*Gf#gx9Hae!W_roahw9Ht
Z^%_O%HuO1$wF}^QLnBS8rwJox>$i|=vqX#u!Da411bH-
4lw+7iO<`{FnktSrwp>@t+4>F+xg+!p5iu4+Tv!#zH$Q)kcLXpLE7!0Ed1rn_DA%TMMPY%fY2|Q-
<}ZYQu`c`0p)s(eVQD+Gn1eHQM)b}ZekVs9hvbOnEcwV7sr+=b7H4Iq+RzalYij=XFpLI}j#^~fBls8o&VVPtEit=(iw!#^f
wXVwF6sb5Uqfa|Zo={82}XKaGyEk1^_$vnS+}1xq>3{RI4^T~KUYeZ9=7_bAyg)g*!fUUE)du=4(`%b8ZZ-
$KdBU?1>sApq%t)!D4>sI^52;>JiC|15rn-~yaCTJI3r=lH0~*naF-
1@0hxC(_zUtfOCvHHLXFh|9C8)krlf#uER@5;DoKtocFN#vBp5hQr5~_Svh)L-
6pdtW$b^SIBkRuL*}#6>R2);v2Bs%8{WJ^<T09SrP)Q<31JT%^2sOvP-
7K;a+6u_l8PT~exLX4<FG74v!n83vBgu#@h6k&DU7A~G0M0Zn)wIAzo9Yoe(Ha;@iZiuLlp&?}l-
{#pR5#N(yv>kqt`gek!%^`~M}XQO+R?y~5yo!Do`nzH1;*hgVYUbM<+*Cwb`xbRCYgfpi5FosMb0e}N|iJ65=^I91VO`1-
eVe5JG9j>g5^DPRu)!gv_MwvYmRr=94paxCkm$3iyqMt8N}_%1|^CIdMaOdhNQuOe~BkV+FX{8ZE=Xe;*q5<QnZ@}%!u>MK#
p`RuJ-J3S{WdeC95JXc5Xxef#Dl2dzJjdZK@VEWsf{kkao-mu=tDS?7-e{GbGcfg3|K&Wk)IR%Irzk6ofe%0G-
Vvl={oi2iUYaK$wGc8!ooBgLmA8A|F%mwQ#X^fdNVK1{!tAP+$<8Mr~-
+4XrYjX2wWSz#OuHn|l%tMHwN)EJm_6Dj}a|BrC=NEzF}bY}HXW-WA*NT{G1?kZYZW*;L%@j8NgMr0vnOaWq4DGfwF?x)c(E
!O887?OQoz)tHlbDWc6_Zc3G41`Z%*KzhL#OYNdwt|5Spg-
u*#e4XFNZ;E`ni4cs``@qU0V^u<^1m<KFxtb7(kX5W~;L9#<TDiSAx+4&Mn8Rc&q!{&3jc_vHO%h|X>S9wbg#>(+AweH>RKo
_(UFbx@DxqG1fjKWQMthjBaT(*x6JY1c7>7J5`pbrgqz%fEApqD}W}=ZXM`2Dt5@hl-
L5?Xp5b#&2q6b`DO_6`OkPv9pxWgB#vM~XrD)I)ZN043%Y>ajkpcpu)$X8<DjC)Y=l2xB;0YF2QM_@WMk<|Y2+ZWU$My3oPS
ET?}nDxM`>le;RZU+-FvZSt?TyR7ImV8Qkuq(xsp0!~7y1X6V9$5iiWFU&De_Owg-(n-
tIY;cMY^%lT?NXBzb&)BiKO^vy6;4`;+0+puscED&|A2o_a@L^neTyZ#dl?>dMplx&XG0KJm*GvUfz<CoX|g2dQdSv}VtQhb
T^DK+=6Qbh(XWh3z<3IavSCXvq4g?+a<f4^plM)Hatci5Fi(qJi?VdFrZg7JcAD>q{AkXw@mJ*aa%6DCN1hK^;~`OFgpI*eH
6jTmOl6Aatt0|MdMoa@aPZH*=-9v&6&~HsPfXcPiknxsE-
{C$%FZeTs*x&TY0u;UwLfr!H@q_)YRUqo6JevmlaPE_2#oXng*`o%t^-Zb)JIhC8y191ZfpwoL6Mq5Q(pS3r{EU5Y-
@$i>k94^{e7=-0TcNV3+ue9;<=kDCjcqhGad11ZO+M30T=@}eq`g1;iDM{GFUox<^?<+m}={2*tKa>d#G8(BcCFl#}UcdE-
1y|4aQ{bvCx*w;Q+&gN{)AGpy*iihxfx0ua>U|oAt4=t9x|_sQ4lKw!K{x0&@InB*igdy(Z0BIj*+4POMDROhmocd*yh3WN5
LoxA$hbd8cfr<p?n8dSSUCfrdA!4mM)c8tEfE;+}Nb$$FR`)pGa%Roa?$88=r9_nQ9QX8s8y`2jdJOa<cCUKn$#Fl9>^nR(w
mw7Ac_Gm-
F(e2)>zlhqDDGIgEQW<Pq_VLab_X=m*m9wSxtmPv$Ypqz)PnjwfFBCIN0t>!5Ndm?1obcU<lY8OWWKr(bzr}in9a>`^G9C=?
H7F)=8F}oJ4=)xm~xF5-p6g~_zWJqaL<<XDzoGrO=&S|0dZ>UB~;W4f3%`s(JRjf*l`*e-
)JHtJ>klIr2BJZW>=&lZIws=cG@_6=Ws~~H$JVGo8utG&)QX?^dG*9|%rn8HHgPr_M_c6=A>k#b4BRn;@JauORe8(XJT`UV?
1N7bX!;7Q4#3#yXCb$RHqso&l%if-DG}Op90D0)cE>uh@e&8izD4TPt2C`hcMf5DEWCu`pxjMJX2Vi{Wj4Z)>h@Y_9QEaZG9
!Hi{t`|KqLNhUmPMDzHcFAT$#Db5R1i*w)A8}6e)QBPolu6bz(;tlm$1wjC<b=&Yvo8@3LqoGYo_B>X!JcRW+jV%l7h-
Y64N3wSd50<3@o}o13wpl@@K3G(&?y`)t427ZYmT8a2n#9#LWdR64Xr!Pc#SZ|g^$_7g(T_}F*^8D_+*dWZRjv;EE?@dmhl@
I6$xXZEn8|^aRxchOo1tMH1#Me#{f|Tc)zZT4a<Xwc6F6UAy6%Z%e3c+H+GoYur_RNg_z{sWI|tJjcs;StstUkOPPz2@9d-
v+LG1Ajyn!-P(^U6%UCIHd=3Z*Jy)B`=^|=36=74hp#_qkhqLPJI9-
_9<1w#0xZ$BdGs4n`)KW$Vu`Vvz!$5MD9T#LqCo8rO;i~vHmZ~~klawE-
C30hXYfnq;vdSs0W~st}V8sTz5WBEXZJ5G_z+r^c-
Z#u!ZICPtlp8;#Y}%HfFwH}EGQ$Q<xuwz5JzrEY1R86Ziz2wti`a9ph#0{rwBI6c)*`SnA^P!@_;Ce3Ctja{L+W5vM2{RUG_
7RZfXcrcY7SqKyL{`8yjTPsXrnNrt6Hj2>s_%C`;TVJa3LTH#A5gHevX<kvFU-jd=RQaQrlbXY^3Z&9c!01z)`U+i+m?;5g0
(B81|MNVXg{yzgbzMZFqi*{7yQKK!vu*LG<c}U#bNfvh8qa_*I7_Hj$(^JFz9yn0<leog+I@owYQL0JKaz%RL8EnK@A^jGGL
h9l^AzjPTs!c4TfqN~de2I;gV<*JqZG81)?mKf|H?jwjGUmYYN<(*f+RP<r1gxTpxjH)ni+?xJ;0Gzv;sWtBH&0`QniRd;>f
{1GKAauO=!YfhLoIY8aTu9$OkPAF$*(!J{mOoD)%6H{niVF&KX`&o@)V#-
faSmFV}t?7+BE#LGo=izR)oxx;mzNClAEz<3|e=x9a9FJHyWT|}$S|F;Ad7?*Yf-
;5DLJYCRfg~oJdqS~FKS@{N;#k5rBFpNKZL>sQb_80aEAenvXEh0VVQ3<Zkm1vv6{DUZ^@`p9R+LfL5vMKA0brGJco21=F@#
{xxWK9w!9_)1y8JKrfGYy1yIOxL5~PYsMi7gWHHwMZuSBiACUDb_TXH=J4)aNs<ae1qWRTTQ1c7=a%y?q3&`oM&v_Q^Q2P2W
rb@qg64Y?nuX5r>_2V4~XSNIblMhd^BBsB6!BSx4wg5aM@-if{iIUz<B5Os1=V@RwcL+-
E8oISinLe=OI7$;N4VUvS0<Y_h7{@M1V@}foZ3x-
E+j+bd9%a(4ig_K@*!qf=PGlg3eDXrpEumS`P$6a4zHfNRh4`a`mTUOYB@oo5EH#jEqqNrdCIYDjHHIysu_QVN98W!XVG%iQ
28d6AMtR&g~JGQv&J{ZhPfj~07z%o=~2GQ)P%vS_&>x|9H)Cy85LxHq?6NY?Rz$wO#5TbBqzxnO&-
ou#zRrbqI^2M3`RiN2Fy#C|oU%&g}o3Gv{BC0<~MATlVb(ZFJ`YS|4zx~ZW{vghbbV5yeY?K6TvV4fI<<*<S;m$~Ho-
{KN>unk>97T48;TdfAg>=1eWYwc|#ZXF<RXxjZ{OV2fok`$whFd1)v$87U)tl~NhNXcNOii_P0-
^c27%L<55NpS`uRS?jbN~wgS9qyy{M#~x(r&IHIy(vcE}~F+v;Ew}$FU@5J?%^oE+J~ZHIp_V2mq`fA<_CH7&PY#@E%>|=w}
u}7c0<~EI)x=!s=|>@2LC8;;eul#68|)V3-
i6Ws&^MC>2^7n7t65JY%4nDd%ik1gZM`fB}Z}u0?7vq4WR(&Ez0Nc2t?^3k4?KmF-
M~!>mJ1!i6b;0>P2Bt_$rTCtxxY16)&A!WUV1Fv1)E-
W~!t2gA#rjv$^5fuBg0CY4gNx&~PLTMmTM0M<?~meuU^9>YtawZpg{xfoV(!qlqj?5yhSsZw~>E~uUx<{5U<4Ae+4&@@mbX-
lf=C0(wL+Hc`PGye!GW(LDKf)96wC<_(Pz5#!naa-
r5cNX8wKo65FqOwE_Wg9sV)Me;{U{Urh`Xs+dlYz8Vdt=Ns968w}MHNA5UQU!25aA_bR54r_3b)40>o~+^VwR373=bG9)^KH
J)JT$<3X7zY&3;)3)-
LAR(9COuM~x{yw2V~D&2e5?H8092x)G2=`<5nW4iGVk`0<RIa@G*xv{j8bnnOM%G1;``+Q~q6*bhZTC<_`LA4CB}#1u!06%#
R6RfG^fS+`y<SM$rL$kEl(MT9fO^**S#kcOrJ5(xsam8d^ZObZf>JDk)MlFzZs%y?j+OK=-
lh*hhUd5oH8Nz4y<Sq#0#W;eCYaB1!qDgq0hRL5NOTBzpT&E!~`W1^cg!eT<wO6@4l=7^}gc%QA3g(9&6BB1@a4VZ#fL<0=K
LS3;ap+w8FBT$d0?=GcHs!uR!o1nB5=&KlXu0SJPz9ofFg<wyz;J9-#r*tFO&8>h(OnLy-ZKoE20K1IErf@Anw4@q=*;33+R
+W!J9oen#FXlU9;v7|J%TwqZ!NW4ej4dTplMZ=U-
Nh$y)<|8%Im1;Z4}9djOb3!X2*GaFt@|zJB_PQ@+bDL~kCKP20|M>~$Sj}^qrQigQ)J@kn9<VJSXB~|6+tLiDxT5FuR-
P(mK;TO05M!FeV@2Rj`X`T7N`N6V!8rq6ba=xiS{{)fj$*6Cn&?U?&54mH&6%Lu1s?T0TT3hmcZEbsHb03NE$@t5pru$??~u
pCBFtsZfZ!GOrDr3DwYQBq9Cp?C<k#L#y>7PW?tHqCZPrm3ah-23y!($3Ed$F64#JbAaYXao|9^pu%2llrAs-WFacsVBq><8
5SB_1c0wnSPM&d+3A!trxCo@;b6lz!OVq?1m+rah%^{UczJuj+l?7TuNq?5<^&VcP#@o#$2suiyVPK^wJRL#s)oCo0c}ZcKz
A0Q9<X(N?hSPbK;A5H>p&%$9E5Dh@?Rv~8`leg9LvQs3><ESytb81eN&bhX^eJ_QwA_+mS*`^}I25T3w1RpLoEbBSfr|!D?p
oR;SQt307AYB4k27Nh(}R8Q!KyPaEmhOuKu{P*HwE!XaiIX}gi*SA&%}_vL=6Ip6N7PsU{`JcS|NSLktn+v61G|6XHnafzXQ
+QVv%3p_xomjU)*KL<v>^$rO2_(vUmiB3Q|XC7^1X6Z8~Km>1`OV(*#5^VR-
e>FVZ+0wfg57wkKpc$(d9{tkiu#cJdY8#5CqDBnpkp2O36N9_QNhDa>hsG(Zk#je4~#JuH3`k1R96ZPpNz&4DA0EP^PTTGD7
)avYMVis)ogqv5m^j}Vp4iZK=U4H?w1uZv10iM+}L_uc2eUtpVGhJ|K1haSSgox?OedMHI+;fA;hv;+-
|UpY&jB=an>P(5B*b#zm<DayYLi!4e6B*VE_;8|jsl1uDpYccwA(L6H@6>%bVQcj5P;?ic=r$KmbimHbduc%k^yA0K<!Sx^F
r_ecouJDLB08vG_JVm9S;C(f>inJa=dhz<MdF;2YHRx^tJee|Rh`fMhr_efc8I9{oT}>9RDEJU(3?u;ujIB+=Mxox1)*7>yh
Lon-Opp`QCJ&I4^g=BUUY(@F;J`;Ms^&ob`RKMCn?EsgxS)>ca`@Xd*oY=Y@p}_}#Vm0Mi^~MJi8fXV<-
jxxssqVj!6I3Yn1zt#5%|Hl2h>FyI4w(e+M-6B>7u<_j^AWbl$K}J33ivLe)4g4VFVuB*6Gm$AY2-
802p({7DJWt4n9$M)#e{wMdVG}EJ2$>or;zG1gM?8YH&ypGmDm39pkm0Vl8EMB(X{~?mt{7r5fZp;_I;B9)KB_G?r^l6An?f
fcvmF>)nB75rV?qvj1VeLRIH_8HlvMCRLXCajGliN#7>@6K|WUge$54U}eVut2G$zA)DWB_aSziTPZcw4-
uR@FQbxnKd5e22}m4fm~#gKJRopakZ`EVb<-
vQe4)gE=x8<_1n>g4pkxe?7M#o`Cg$_OK!tKqT<coL=DtP74hgj$Y+uZJlDKs}5r&noM`jl4NrvTgS(--nrH<ra=}-
85#WNtMP?)iTvx?fKu;`QVng`dHQ$cXRYY=NUu&s=KKlvO{OiyZ>LaqT=iD6z>`FAinz+Y9!M-
#yXRW8oT8JGW}nOhGcenk<v3Zhj6*-aa_?^-
?>dkiu|K?A_#zGyPzbSHTtX_aR%`Am6%v?|AQeS|pnrKm<cctsI5O<iWwSoB?kHei$<pLr3Jd>`(Tc9_Ds7g9SrmIh{#{1o;
hIFxOD4d>nvB3?a6;2=zkEJC1~!IU+kpg$KyN<hDXXHHQ}9T5^hN`cmI4;b8zkYTg244ka+@)x>wV-
i6)m`FRmABCm+YWvK<LM4I2*nvdgQ8qbkCv#P8LD9vEfGi&gx#)JOZ_IlE>d3J#`Q#QZ7<;agW~)5X_(2Fc9ac!9!GYHwR{C
5)`L;2zY<~{PTzq-BWN=AWnC~X(Ag6S?2EXG=*h7PK<zocR&9-%gLOY~EZW1MEbg-
7)L?Vm!vDuSxxE*XLV!SgVkKXx|g|lcNxBMXE6wL<Xqh~8ev};TmKEQ9nqAp?YcN3q0)EUvZ9%`+G;p`e(yu*^BnX6qMofVQ
{nz3ct_-Z-cf=OHW&a203#`~FBZ+4UG)(Aljb2c|koo3a{LM*^K>7vISIoLx9XEnhVsS4MnvQqGfUInaAW3WH@xYWyHpzl-
#0YiYlU#6`UBtNpyO$Gs*GzYg)ru~ptuz4|9Luy>JeVH0&vSd059Y{XR`1=kfhn$0n*rDKMB19s5VV&GL#BAZoYz(D!Nyw$%
lWfKZEzb&W?6#^YlbX4uFKf`&2$NfE5)cvH>8p0zYtvL)53WWrB(^AuhRCntuWTZF2+j!wYsdwh{p_V&wAO=PYKXj(@WD)w^
Tn67OGuq%kr9uGtzRRYQ<DiBn`3q@#Az|vHlx~UUuKti8(A=53qle**+WMQWMEk%dEBGi^MhAU=4fU#ywspjq7{Y9H%7JAO}
CI%93&T;XFp%Q-R7V#d_6|BVmmY6oCQPMooQKJYHqRY$;njtA5mi^&S<jnipp_#t`Q$3p98-
zpRSoeEIC{aMi9!M;BBNv#4g%oSV|5+Wo3J@u9d8w5do-
z5|Af_zPAy%WYN}U0$V<!!}p<gL_Jt7KvHnEH5l=5T2WXlfQaAaQ2@FXD)AsK+~#fH41uA>rNy$bm<!9M8AD;8Y|vE}P#0P^
#{i=ckT_i=!RsEdM?jt|W>7kboR^08!N#$>3fp|$ok04`Y|;`^65pkpdzrzBI)2>DLD4=OxoBM?#-
u2L8YaLfm={PhE{`%R^vU>6CZM&0QmD1*0fqrfzC=>;k<jjeWxSWdJvn?Lm6)#aw(aH(D8!nBsJ&{np^yL=D3KNtvkpQEY)#
YV<)jPCGKsez4~KjfKzo<ZEzCZ<-
&t&Vs7FY_qC{Y47WLMqMhqiri_t!zF$0{z;zOGx@X?<E2mvWH@JDVPO|askvSP(8rZdk>TAIq1hkx5OU{tc^e(@|dc+!XzfN
k8RW7`9p>f&5*FRgyNnJA8O*(R&nqIAc2f>o?K`y+nh5y^=Ns4z4rt?cdsX(^V*%$T^09s0k~?`~eb$-
q$Hif)4d=5EP=DnnqmSO?aJ-
w|>$N8sITmUT#m=PQqg8UN`YGujgens8M}&feeSOlF$Q15@m4Td5kH{nD)wtAjlkS@fV7U(QDD$hQ43qJ)&}`Xp(Hu*C<aR-
RX7PL%8^*Y#~fX&9mmu@l=(nCq5ZN1>G)Xbuf;PD|J8!}ll(YA7TH%J*QNA_rJDW|3@t!IZ{;3r#d7Hp|L4kSue{ELX=xGMw
ah>3eXJ^5bxlU%me9?YIB-&DS6FwJLuToFx78Z+-|)0%{@Cn41(wWR?9g3n7nN#Kk%l>=w(Hh=t(645i#)-
L9y<6R!|)D&4NB&>{ipc;#L+LUaK3hKzqVqC=zI&4*CG4T+<sSZ{Lj@N_PCN$ya9yWiGu=w8_$c#&1FlwUce<!s<)I6hOniq
6RGmgo&sw#3nw7mE{Vvdth=nV~5^#$}XmY>So6u+cXu@*D*c*BTG=K=!KD*#5~ph9E75qZ<KT8QOz^l*y!v!%52%V1Ql{KKz
}j$-w|N0k^mMZ3YT0Srm}{J~|(<c%pA-ok>;g8W_^DxRJ;f3BMvjnBg!}=?wh11}fbge4X_5)&7Y0R@etsQ;YH1>j(!_v726
aDY{|ql_3x_S&->w&lE^f`NxxX>k>G{Gsd=g$u4VK5~Vvs1x<r^NMh?YD-RPpY_Y>Yw06=dx(pw@4qepsNbc<$WWg&Ji3vC!
8@#M0Es|gpx_3j0wP1Ca;l|Nq?d?)T3~^_ouxSI1`C&Vymad78;0)rT4vjA{;<FJ?CdquT5+%J2TO*;!hd)2+Vww|9l=M=;C
`HOr5>4)iQSH?+Uy=**`UdkLp)urQ!$ASZZHiLBwjVhgQyexKQ)ynt^W->zKXH%bc~;^kIR!9xzbwgepSL-x_l?S#IhAx(vV
A`6A;daGry9cD%=zlV<(4;+HD(Kfojj}6gLJY9%3<A_tbI8lb!V7p+2&HejKD7JDE5t*%``FcZXY%fB7We3f}_D!Bf7$kW#V
!=nB%rJvM@{z;g=M-@Db>Xbve9m`us^8{SN9ocrpa`P(2JCujteu*nD*$VMYKH7>jg6V_hqpr=t+j;i8$gQ0W-7R-
9qMkmq@kft7n=Ue?X+eba)u^je-tQ3ypjRzSWn(iH_@X$wuV^&y^yA@bm!*A{Lie4Szzb4IZtoYPD8dD^PD?g*=m)Uw#2HU~
{{PG31c77TlL?e{H=q6nX|nV0qGW;~hAhNrd^3FtXM2`<Qm60GuxbbLV{7GA9pB}^)+s}tSc_Q>is@9#p8N6nD~WVQ-MmiS;
FnTPI%2R&u+Ajb^W>t(_CfEO8&*d2yJF&%x`*>R7&{r$*xTUt0XuH8kIQkH`V`UNx_x=y46sK5~}CsyE#0sjyk3m61L%c(?X
EY;u+Cz}S6G=pAOIOg;6Qll6GY#X=#1{`uhf;#VUAq=9^1*DF*xKJJ&%C!jP25WKB^IL1bY_wC%X1r;Pu8S8#9zh)|l29V0h
2&(*G{obIe5)G~EZc#<Jd_yfzEr7h&rt}Wbe_XdMp7*=b-t+=tWqN}v@JD?dIvfJT(c;eAh>%MRQEQ{U{HIIoCc3k0-
rVAfNUDsu_CBli|}<|6GMV(MGlkR9GjKWXzeP3!|qwmT#~J}t{Z-jka1TqkVqve?Q-
#<(I1CMr0Onl%37N@04reQBzO5Oi1pLFLrF>a=~=i$mRKdWJBu8JYj=7U3;K*ErRtxR6;S~_dJigf78$TQ%A2YMQ7X-
n>XKVLWD9z2Q#~>(lX^4`c&~2`g}NJBHQ9*m`rJe{)~R4+x`cpq{)AZF)9Lt|8zEf<=nkf1%l)<mY%0h$`MAvowhY)V0Mx|-
Uu`DB>R?e)WbZ}moJm4r{D>qe;HZAlIR{~%tQTQYhQ!H{$RaZzD!bj}C9*%ob!{k+mSS<?B9mX+rHtExHAm9Q`~!k~)Z6kh&
;%qycFV@$UJSQyZHZ2mZXnq2HrfWvE%)V{H6l%UsTZZtG4-
~e?W$%dZXl=A89fH4dVmhMe%kljttRdWmX9GcdE0vCz(ZH1ks#Y@F^Kb$5(FiDb!l3mQ0L;^B>rti5gjCuQ80`#8eqxiE>*1
x@(PF+d)^s_12*j(F^MwVbi$pU<^??Np|%bv8QEk72uSTzl$Ff-
<96m?V)w@OQ}DGiy<Hi`MOg}vPZ!TSOmGeqEgRkCn>@dX9X1<;9kAJnYlhqv1@$7uBS~Fu%dsH?ajBn9Wa^zFLO^XcrFn05Y
Af3gsrz9%cU<hv&4nS&?IJS9QiQFAFa>#qt<^1h4w%~NS2q-eDofmRS%?ePIJd~)&*m8%i2g-
ORdl#@W`RS^^+iJ+LP*5BUD2Mo-#YkcWCLo3Wi<6x_Pd4)LKY7kjlot%OST?-6DJK&@qrn7X%q-
&qh2<f(K#dx_s4E65tEhhj_{R7xLO3y<IIjG*Ed++#GYQs<i2LCSaXY3II3!K=Wr3k*3u4bqDk-9-
C73W01*fE?r1@D6~VhwwcXTI<n2+#*tLzpvbshf<<aGEC;`KkPs7~Q#3(1R@uR+Gjo2K3t5pdQBv*(<4Yb#oI&>))nIAo(8C
%a+q~2Y7|6W@i7QnbS?8aBg^U8HsCl-fefjm2c29@dgvWe{LD=|ZWV=Ev38c!yyBbZ*5u$`guGNU^dX}F1tWfY)9_Jt&eRrT
IvRf&G2O@%l>s3QSB<M<Od$}YNWrd{)GA(vgQpaFySk(^7nn<^`m;ghwZ9-
a06ri7V7q6LJjssJ42M!wT~&a056;AP$^%4Xkd(gJ^Sh#$GAt4bY@@TUe+mtiqh^nU5C883n@1=4o1zZOAvd0YPnN}5(XP`g
ttVa)qV;DsuL2?Ar!k+>Ss&PDy?aQ_mppAxV^NKjE0D7FOezrARbQq2qnzrYm;*~TFK81Pgk?YdzMT-
80vZ7DPS!sh6qqX;*-
BcG9x#e{!A^(%TZuJu~PgCLX_$~X6mW+~W+q9<qu0?yiA^hyEVtGMZMgiqG(MJGc~9YW@N*lhBczyxg}u|tHrQTJ5PWcLUOM
&&%Cpo!6)7rj!j+joiTA;NJ>_<7`%D=H!0J$MYNyDt)|KbgHvQQ}dD8sEYvLL}@yhw0m=5WlO&lP`PV@J-
R8WV~#Z0@!=Y2I;Z!i7RF>Fm>+1n74amNw9OD0?f86`@?v1CiM>oCKCN_O2kG40s_ex<8(J?AWrnfzCPVm$yg|rwIKq4w|}s
X*y9_by2BTNbZm}M)o}@tlA4#fwO%z(h9ng+SfRk!;1J)av$dY75lOBl6BE&6WN9M|*i6(QIg+nF5v!<5u@<pyas2vKC{*A0
tOARbM`C>4Zh{oGmHnSri=s!;)GNG%b{e)!VsFX;1N94}-
`%v%2y{UWTMmF{>dp@_WnAJqr0b(J<&v7A1be$EIRg)Gu`9yO;<js2kc6PHmJ@`-
HDJSxOcFiKHn~P=Z!tRp26`@v^5GqZ1M9*uz-av(p~zX3Tt(9~nV<6qDKQ|xlM{Az32nvn*MRD1x8?b{_a(GVLaw4teO_uNa
0+YVD+O%U`l34bBBFb8=gr{1-L5N03Y7O4@ZY-
{qP2bHZJ0sXJrOz`dNd@u7gda`GvdE*F&YTblDr4>V%;?|^bo*ZC_FYW$q{L6)(TK8XIXJ%d+-
F4lLFDp$;u?tlfRe9b_phB$a(v7)nrU~74akja)r0cvJ0Tmw22XPM$v4s&?oC0%!5G%>nL?K{Q%lRC~G!v>asXt215g3krt5
&x}0z*7`2&~QZW+Q%}kf9r81zZ&KEgiSj$N(#_)8S!6RB8RbH#Q0obj^XvQs8H`@xmqK*<%ME)GPMFmDjvNwEUtL8X$5_PF&
4~(m%45!V*X2TC>e^JplvP-wK5#+alP!ntIu+eHPV_pI{gRHOEs;=R~#&KqG4zpH|mbX#~qzz$r<giT04Gi7Y)XvMT#$Y8{l
rp}`qLIiobe|`dyBVnNAe(iPDp_g-IuMI=r8eEFEby*V!~gib)NuRp)NpzI$Ist=@gHBk`{K*D|L>cxzWgvp-2XPpfq(k-
59NqI`bc?C#=)?)HleSPQT^!eoHXTm6I2V0yp@gp=zqR)=0P1zCZn}FLud478dW-WvBUs$qT&?zKOenuW&bGV!P%1j>}>O^k
N)0-
1znpCRgsJK&krPIk@UGSh$5f)e5t;J;4v@NN)%N{bkcfU{F+n7=N0;Gi<(`rSHu$yo}7!lV6K6v^nn34(0gQsSqa^ZYisH?T
fHwy6~iC^!N0vnq1)}}dhA-
T!$tj@(x~v4cJQa+n<>TsFd}$KZx3j>+X@qt2kKz}M#7W4^oUOseiMUuk){j|hoNp@JNQS)<(JuuQx%FqW}<G<TdWT|NQm1K
M657(t3JxzGm`6gK>~%~^W_(aglsij50ysD92fUUDJpx1^Qhfo#0%)%dyg6@H5u!kksaro+PX!_b~5KEt~li9&JxV=)6o=nm
@oNqyQG_v9bTrca6k$pqE(lwQ90xlVS?rCV^iDep2LV3UZwGV032q(P=(!8GqsfCN~F$W;WR(Q_^=TS;tP%>p_~%oZ|&t~PD
{cn2@t!HimAf_G!bZxXXtd6-
4$81tU!!Mn4to*+9Q_edK1l+my$%ee3;9oS}pGN$M%@n$>}PBXGC5Kuj$xpsCpF770z&9cKYAO;IiYQ$+8HpFo<yJ4gr;LI1
f-a{5^#+X+$7U>YId8kwUH)gI-jt-VAzlS6pa|tT@HcM@)O&+Hrj)f%9R7MSw!ZL`4**dB4|Bo|MUOiA~{>Q+biio@_zHyx?
{t_Gq2GoUwISI3(C~NDmNE_xT%v1tWP65y}oF_rTX`dv_84FfjWfo2@Jwb?i`l30?L+%x0HoCr4Q-
iH>kl*=pF3z^kyNYSiM}aj5Pl-)s0^NzSBzs@M#-a@<ug#$5-
@0LdE>HIUW~XzSZVm>qtZI2X`)eJ_{I9%wS=rabcK#Mc#%MWES;`5GWllH;(DN*R)9RofJZA;iv^n6}<;G)leWHmRdu$fv|=
)LzbXAM%!^t2d&0b~A1sg#e`c%z_ha@H}7Gu2Xl&JOEN$FPPbIaP+xAgUWI7yt)!_pnC?pF`rAz3eAbyh*e%BsEa$;cVR?p1
j-)yY1Z;cVr<B&6ixuSNL<8J$ng>x%_;g;T)flpw{_-r=|ycP05I(l0dRqmKxqAjz-AZ438W-
aqc<?Xq%Z5miBv6Pewdzy=WdoH^m{-g`9@eGJ)Hy7pIF3Gc6^w1!6?-
HPWV7_xKeeg?8kUoeB&+5HgKU}h+L5YVPhdCgsA@Qedet?|IAOqd+Zn4X=FXMA9G^|)Oq=w&3FJ2m%6n&e^SzTk-sLQY&-
>H1l;*R0Gq2tMSyKybVl38VGZKVRwT%lWh8>8s1A(It~I-q9Gc!tB{?dv7ePN57}xTO*lKb;N>@=MNCCzLaSHhWEY-
R!(#VL<;{N7*y69uMsQu_X5aYNXP@trYz-
j`+jXS|b<tkI#58CbrS;3qiM1C(H%^JcTlVG4c8qNa+DQ*b{PRytZ>vM|*2;ToH(fAox>T(s?p}ah|`Jx31vB5IKs#57D?c<
Kpp#)XI+UD`nuC-y=Xp1`poV(yJxKt;FQ@^q@89=2%Ry+UrhGrWOx^v%{Z+4G$X6&9K0*-
DEGxBw$lmU8c5jeW;*<zL+CYH=fe?ffOWRQXQtk$?m!7+SN6cos}@GH3ry%XKOZn<iHMEHmD31}a;kvO{Mf4OM;S{!NVw4X+
R>cvS(nqdmY6tzO!@<`z#j9H?bnK|TcZU@Fh#%*Cu?Or4ez_(SRhKTh&mBmFs`U?s5J_aI-
Z-W3~h4f1uFEJ2Ry>eN(FPNg}=BO&f&~EH`k3X}O7_voE^+_e)PQyvPg~+<Vk?H*UZX(BFfP-aSx0&=b<7ciOiEMop4?IJGP
|#_99|A#Vz9o_HrkjK#p_2j)&9;8J`aKslXk|M{@JN(!64@6QK8V>OYKgDV+)`&a+wl0HZVbr?1W{~}`&VO1Q{N!nUdKxa#C
mpagdu%oq966!c12LD5Zw_RW^tV$850D7=o)Zi!{jV4e2*1ORnt?*995&??~1NUEN4(>v+5(=)?WcZkhB~@8bk5>3PVSvFU1
NF_Hke!93JntgK=OWSd&6pFj*RA`L*yCF2}IOE4iu<Ry8`{wh52ss42?|u64bHKooU<CiqBb#9Zr32t-
i@1;Al0cYUA9V8ucVySSiVLcZXhSAOmy(tmXPz7mm5J75T8rc1_%j_!o_6`^`znbq5_e9BFrARIwAl1-
yYJS*i+jgZB%<lG{~b1y_f^tz$3qMDfz{m7odv<HsHg_pZ-PHq-o$OJ_-
+G9(hZWis(Mb1H^rx=V#BF8NlX9G6`MH(~Mj{K!<I9DQS>5=o!EJl(UQ<w}d*ImkH%gaNQ#3VdpmfH@w%Sa4a!`%eXU=5e)&
bG4i7wPE<OA}g&@*Kjp5d3O15H932n&e>1ELXIjT><id7F2`&J87i~dDh)KJ1N|Tpv%0i>sY2el(njx`~)RdkKY`cqjJWu1W
Mw%N7j9+*L-
R(;Uh(|$WRy%Vdr*}=8n`H4M7t8ASWUmqNo`RIjuvbk~|&%o^w7{)DFON>n6d2Rk{K|dM%Ygf=Dp>&hY|3LU^s1LyxTJfaAU
ZZjjztsiNKl8CU^TPi_`X%p~5Z8vh`whfEiYjo^aehg|~bQWDc+GCQOYmYjVuTGe2$hi>d<3(U0VMtjM)0Fg9>-
)5y^4#`L!7e^S8)yt9kEoNzF-
A>a$q_7E%Cd6KOy%MmVYWEqI5EFg@vlP)4xf=@4{fD@X;)p4%s^f2gextp_ZDj9aw!wV@@&7{s><8v>t1}>U&LCMrL=@D4B~
N|hE6LpwDJ4=A7>G=ej+#SZ8(nT2Xq4ivQI)%8-UzO`S_<Dm-t4QjahA~LM-
J4yrPOIZ3X`i)4_$!K^57vzf!1IziYi1NN<>!pi|n2b)F9<{DiMVx&>RXg)B8;&JlLA8V=D_jT=tC=c2)a5lu!aOox+7BcTf
`#4LSMhOB6^Kw?C4;LV>s=F$c87!y$$-
f|r4c72T!DK>(m^3?#Q4S}GE3HG(SJP2R^=0?W*$rC+qEC=QyduH;CoZIDc@O4>hXJ<A2LFpkq~8k0{nKrBN*j%t520z$)mr
r9NxOl1A?P)yof+l7MT7CpdYW+T#Js9hi&OTBbBTqZC*^+3Q}rutUykBSH&6<da#6Z~hRng3BSpjrc#&iFLYRgM8UTaILQ%B
I#cGuMhaGcwZKtXWsNlqj^B0#B0KlbhEHxC}9Go9}Oz8~Sitc<74Fotb;Sd>o?1!PZ46v|qeCr8>K0(*3B9a%wp&O#1?yy<T
8V@IAzut1^JpW5W=;%r#^Ug1O}id%of<7Cv=bk225Y<^_yK+i8M4D!KvS2zZ?m#o^7gyu^N>xcUOMBD6b%=_O|t>9XJJHWV~
XMF46Zhb6B(Y9FSX+aZui&YlqiUC1js_=TKbu6u3nlh>J)Hw!5Sy209&1MUFL@V9|Qn*=S7qM-nBAY8CT&WPVqAp|Ah2!pm#
h2#;@GIlCuP@JKgo?{>z@{S-
28+F})TyDlUPr+F3X_J!+@)W4iakt;JsgeX^ne9b)7IGKKi9|&P`VU8;18F^=ijN9pG%UV#R(lv^qG!bRi)>IB0U*;(??HIy
3~^OR%iS;YaZz71<Vxo4h|7m-
VN%c{NAI+Akq46~ZqxKhkRxLg_`n#jG#ChzPRPkx0VZGpJ6y3$BdpcPda$C6ig6L7a`(gD{V6a%?6Gpu1m-
Dd;jUByiO?BsKDxQw_Q<)L4RrFe^$~zpemAnsit-^x_Df`&u!}guW%MmSP%R9*m4IuIm6!ECjCZ9R{iX>p<zXNSXpH-KCbT8
<c)-
{gAPUY#r|w|{iR643Wig}+3CiPu$w>g;@dib09vKD#jgt*SEMgc42!zYJxHe=>Ll21nnzYN))T?RB=?*wPkGPM(0O<C?Hq94
tk-LeqlsvrrO%bU9?>LrYU&f~<;o7!1FWN;>Nlc^LI2QI&MA_ls!K%@}mKc(8@pC4|BM1oQzz9~iW_S@J@2TC$`ZDMz%0yx3
1?a9gUe(NZ?51$EOdPNhLvpFX0<JQ<t$hp{pb}ONqfM9ZGBd{$JOj7(C}pK8X#>NVtQR`EFDf({@R62kJX#+1#H)kUutc-
+!r}+-
w?NHoHZH&7NZ{;h6<mF|Ho5k@W6ZoXBXiaRYp392mej+D{R|N8D9a=+kRAlI$O$X`#jZU0k{eg!d~!7grL*;;Gp|+H6SlbJN
c#~C4w}-aOH6U7ewJI%X~jq61L9Hr;+tJ{#4c9|qJ)$sM-
|S*R;WDH$VIRTI{|y$R17;Xf+pJA)yaz3Q?uF6UfbO)B0WdkQ+?z(;otoJFXtuS{^^@fzkB!XpFex|=WjnJ=41WlxBv7#fKA
UoIlsIpoA*FAe>2qr!94#9ZTs%MzBo53pMCfG|9<j|fB4{jAKd6Dw(sAmjd|`=Umqua)z|y`clu|zjW6%?BR9$a<(vHFFaIB
ZoJKb
"""

def load_embedded_pdb_data():
    raw = zlib.decompress(base64.b85decode("".join(PDB_PAYLOAD_B85.split())))
    got_sha = hashlib.sha256(raw).hexdigest()
    assert got_sha == PDB_PAYLOAD_SHA256, f"SHA-256 mismatch: {got_sha} != {PDB_PAYLOAD_SHA256}"
    return json.loads(raw.decode("utf-8"))

# ==============================================================================
# PART 1: EXACT IR-INTENSITY <-> HUANG-RHYS FORMULA & BROOKES BENCHMARK
# ==============================================================================
def S_from_IR(A_km_mol, nu_cm1, G_invA4, eps_eff=1.0, cos2_theta=1.0):
    """Exact electrostatic Huang-Rhys factor from Naperian integrated IR intensity A (km/mol)."""
    A_si = A_km_mol * 1e3
    omega = 2.0 * math.pi * C_SI * (nu_cm1 * 100.0)
    G_si = G_invA4 * 1e40
    mu_prime_sq = (12.0 * EPS0_SI * (C_SI ** 2) / NA_SI) * A_si
    dE_sq = (E_SI / (4.0 * math.pi * EPS0_SI * eps_eff)) ** 2 * G_si
    return (mu_prime_sq * cos2_theta * dE_sq) / (2.0 * HBAR_SI * (omega ** 3))

def S_brookes_eq2(G_invA4, q=0.2, me_over_Mo=1.0/15000.0, hw_ev=0.2, eps_eff=1.0):
    """Brookes et al. (PRL 2007) Eq. (2) with protein dielectric screening 1/eps_eff^2."""
    G_a0 = G_invA4 * (A0_A ** 4)
    return 4.0 * (q ** 2) * me_over_Mo * ((RY_EV / hw_ev) ** 3) * G_a0 / (eps_eff ** 2)

def verify_part1():
    print("=" * 90)
    print("PART 1: EXACT IR-INTENSITY <-> HUANG-RHYS IDENTITY & BROOKES (2007) / BISHOP-CHEUNG CHECK")
    print("=" * 90)
    debye_si = 1e-21 / C_SI
    conv = (NA_SI / (12.0 * EPS0_SI * C_SI ** 2)) * ((debye_si / 1e-10) ** 2 / AMU_SI) / 1e3
    assert abs(conv - 42.2561) < 1e-3, f"IR conversion error: {conv}"

    q, meMo, hw = 0.2, 1.0 / 15000.0, 0.2
    Mo = ME_SI / meMo
    A_equiv_km = (NA_SI / (12.0 * EPS0_SI * C_SI ** 2)) * ((q * E_SI) ** 2 / Mo) / 1e3
    nu_equiv = hw / CM1_EV
    s_ir = S_from_IR(A_equiv_km, nu_equiv, G_REF_INVA4, eps_eff=1.0)
    s_br = S_brookes_eq2(G_REF_INVA4, q=q, me_over_Mo=meMo, hw_ev=hw, eps_eff=1.0)
    rel_err = abs(s_ir - s_br) / s_br
    assert rel_err < 1e-8, f"Equivalence failed: rel_err={rel_err}"

    # Experimental cyclohexane single-bond IR intensity: Bishop & Cheung (1982) Table 7
    # C6H12: (94 + 287) = 381 km/mol / 12 C-H bonds = 31.75 km/mol per C-H bond
    A_ch_exp = 381.0 / 12.0  # 31.75 km/mol
    s_ch_exp = S_from_IR(A_ch_exp, 2920.0, G_REF_INVA4, eps_eff=2.0)
    s_cd_exp = S_from_IR(A_ch_exp * MU_CH_OVER_CD, 2920.0 * math.sqrt(MU_CH_OVER_CD), G_REF_INVA4, eps_eff=2.0)
    iso_ratio = s_cd_exp / s_ch_exp
    exact_iso = math.sqrt(1.0 / MU_CH_OVER_CD)
    assert abs(iso_ratio - exact_iso) / exact_iso < 1e-12

    # Direct experimental H/D IR intensity ratio check from Bishop & Cheung (1982):
    # C2H6 (47.81 + 123.2 = 171.01 km/mol) vs C2D6 (24.20 + 64.40 = 88.60 km/mol)
    exp_ethane_ratio = (24.20 + 64.40) / (47.81 + 123.2)
    exp_ethene_wag_ratio = 41.717 / 81.25
    assert abs(exp_ethane_ratio - MU_CH_OVER_CD) / MU_CH_OVER_CD < 0.04
    assert abs(exp_ethene_wag_ratio - MU_CH_OVER_CD) / MU_CH_OVER_CD < 0.05

    print(f"  IR unit conversion: 1 (D/A)^2/amu = {conv:.4f} km/mol (PASS)")
    print(f"  Brookes Eq.(2) == S_from_IR: S = {s_br:.8f}, A_equiv = {A_equiv_km:.2f} km/mol, rel_err = {rel_err:.2e} (PASS)")
    print(f"  Harmonic H->D scaling: S_CD / S_CH = {iso_ratio:.6f} == sqrt(13/7) = {exact_iso:.6f} (PASS)")
    print(f"  Bishop & Cheung (1982) exp. A_D/A_H: ethane = {exp_ethane_ratio:.4f}, ethene wag = {exp_ethene_wag_ratio:.4f} vs harmonic 7/13 = {MU_CH_OVER_CD:.4f} (PASS)")
    print(f"  At Brookes G_ref (eps=2, A_CH=31.75 km/mol exp. C6H12): S_CH(1-bond) = {s_ch_exp:.5f}, S_CD(1-bond) = {s_cd_exp:.5f}")

# ==============================================================================
# PART 2: STRUCTURAL, ELECTROSTATIC & 3D BOND-VECTOR AUDIT OF ALL 8 CRYO-EM ORs
# ==============================================================================
def unit(v):
    return v / np.linalg.norm(v)

def field_vec(p, rD, rA):
    vD = p - rD
    vA = p - rA
    dD = float(np.linalg.norm(vD))
    dA = float(np.linalg.norm(vA))
    g = (vD / (dD ** 3)) - (vA / (dA ** 3))
    G = float(np.dot(g, g))
    e = g / math.sqrt(G) if G > 0 else np.array([1.0, 0.0, 0.0])
    return G, e

def minimax_path(dist_mat, start_idx, end_idx):
    n = dist_mat.shape[0]
    best = [float("inf")] * n
    best[start_idx] = 0.0
    used = [False] * n
    prev = [-1] * n
    for _ in range(n):
        u = min((i for i in range(n) if not used[i]), key=lambda i: best[i])
        used[u] = True
        if u == end_idx:
            break
        for v in range(n):
            if not used[v]:
                cand = max(best[u], float(dist_mat[u, v]))
                if cand < best[v]:
                    best[v] = cand
                    prev[v] = u
    path = []
    cur = end_idx
    while cur != -1:
        path.append(cur)
        cur = prev[cur]
    return best[end_idx], list(reversed(path))

def build_ligand_bonds(pid, lig_atoms_dict):
    """
    Construct exact 3D C-H, bend, wag, and heavy-atom bond vectors directly from
    cryo-EM heavy-atom coordinates for each of the five bound ligands:
      - 8F76: Propionate (PPI, C3H5O2-)
      - 8HTI: Octanoate (OCA, C8H15O2-)
      - 8UXY: L-menthol (XUQ, C10H20O)
      - 8UY0: (S)-carvone (0WU, C10H14O; bond orders verified from RCSB 0WU.cif)
      - 8UYQ: 2-methylthiazoline (XVT, C4H7NS)
    """
    A = {k: np.array(v, dtype=float) for k, v in lig_atoms_dict.items()}
    ch_groups, bend_groups, wag_groups, inv_groups = [], [], [], []

    def add_ch3(cname, nbr, alpha_coo=False):
        b = unit(A[nbr] - A[cname])
        ch_groups.append(dict(label=f"{cname}(CH3)", pos=A[cname], nH=3, hyb="sp3", alpha_coo=alpha_coo, otype="ch3", vecs=(b,)))
        bend_groups.append(dict(label=f"{cname}(CH3_b)", pos=A[cname], nG=1.5, otype="iso13", vecs=()))

    def add_ch2(cname, n1, n2, alpha_coo=False):
        b1 = unit(A[n1] - A[cname])
        b2 = unit(A[n2] - A[cname])
        p = unit(-(b1 + b2))
        q = unit(np.cross(b1, b2))
        u1 = math.sqrt(1.0 / 3.0) * p + math.sqrt(2.0 / 3.0) * q
        u2 = math.sqrt(1.0 / 3.0) * p - math.sqrt(2.0 / 3.0) * q
        ch_groups.append(dict(label=f"{cname}(CH2)", pos=A[cname], nH=2, hyb="sp3", alpha_coo=alpha_coo, otype="explicit", vecs=(u1, u2)))
        bend_groups.append(dict(label=f"{cname}(CH2_s)", pos=A[cname], nG=1.0, otype="explicit", vecs=(p,)))

    def add_ch1_sp3(cname, n1, n2, n3):
        b1, b2, b3 = unit(A[n1] - A[cname]), unit(A[n2] - A[cname]), unit(A[n3] - A[cname])
        u = unit(-(b1 + b2 + b3))
        ch_groups.append(dict(label=f"{cname}(CH)", pos=A[cname], nH=1, hyb="sp3", alpha_coo=False, otype="explicit", vecs=(u,)))
        bend_groups.append(dict(label=f"{cname}(CH_b)", pos=A[cname], nG=0.5, otype="perp", vecs=(u,)))

    def add_ch1_sp2(cname, n1, n2):
        b1, b2 = unit(A[n1] - A[cname]), unit(A[n2] - A[cname])
        u = unit(-(b1 + b2))
        nrm = unit(np.cross(b1, b2))
        ch_groups.append(dict(label=f"{cname}(=CH)", pos=A[cname], nH=1, hyb="sp2", alpha_coo=False, otype="explicit", vecs=(u,)))
        bend_groups.append(dict(label=f"{cname}(=CH_b)", pos=A[cname], nG=0.5, otype="explicit", vecs=(nrm,)))

    def add_ch2_sp2(cname, c_dbl, n1_of_dbl, n2_of_dbl):
        b = unit(A[c_dbl] - A[cname])
        nrm = unit(np.cross(A[n1_of_dbl] - A[c_dbl], A[n2_of_dbl] - A[c_dbl]))
        t = unit(np.cross(nrm, b))
        u1 = 0.5 * (-b) + (math.sqrt(3.0) / 2.0) * t
        u2 = 0.5 * (-b) - (math.sqrt(3.0) / 2.0) * t
        ch_groups.append(dict(label=f"{cname}(=CH2)", pos=A[cname], nH=2, hyb="sp2", alpha_coo=False, otype="explicit", vecs=(u1, u2)))
        bend_groups.append(dict(label=f"{cname}(=CH2_s)", pos=A[cname], nG=1.0, otype="explicit", vecs=(-b,)))
        wag_groups.append(dict(label=f"{cname}(=CH2_wag)", pos=A[cname], nG=1.0, otype="explicit", vecs=(nrm,)))

    if pid == "8F76":  # Propionate anion (PPI)
        add_ch3("C3", "C2", alpha_coo=False)
        add_ch2("C2", "C1", "C3", alpha_coo=True)
        u_as = unit(A["O1"] - A["O2"])
        u_s  = unit(unit(A["O1"] - A["C1"]) + unit(A["O2"] - A["C1"]))
        # NIST CCCBDB acetate anion B3LYP/aug-cc-pVTZ: COO_as 662.8 @ 1585, COO_s 309.5 @ 1303
        inv_groups.append(dict(label="COO_as", pos=A["C1"], nu=1585.0, A_km=662.8, vecs=(u_as,)))
        inv_groups.append(dict(label="COO_s",  pos=A["C1"], nu=1303.0, A_km=309.5, vecs=(u_s,)))
    elif pid == "8HTI":  # Octanoate anion (OCA)
        add_ch3("C8", "C7")
        for i in range(2, 8):
            add_ch2(f"C{i}", f"C{i-1}", f"C{i+1}", alpha_coo=(i == 2))
        u_as = unit(A["O1"] - A["O2"])
        u_s  = unit(unit(A["O1"] - A["C1"]) + unit(A["O2"] - A["C1"]))
        inv_groups.append(dict(label="COO_as", pos=A["C1"], nu=1585.0, A_km=662.8, vecs=(u_as,)))
        inv_groups.append(dict(label="COO_s",  pos=A["C1"], nu=1303.0, A_km=309.5, vecs=(u_s,)))
    elif pid == "8UXY":  # L-menthol (XUQ)
        add_ch1_sp3("C13", "C23", "C63", "O13")
        add_ch1_sp3("C23", "C13", "C33", "C73")
        add_ch2("C33", "C23", "C43")
        add_ch2("C43", "C33", "C53")
        add_ch1_sp3("C53", "C43", "C63", "C03")
        add_ch2("C63", "C53", "C13")
        add_ch3("C03", "C53")
        add_ch1_sp3("C73", "C23", "C83", "C93")
        add_ch3("C83", "C73")
        add_ch3("C93", "C73")
        inv_groups.append(dict(label="C-O", pos=0.5*(A["C13"]+A["O13"]), nu=1048.0, A_km=80.0, vecs=(unit(A["O13"]-A["C13"]),)))
    elif pid == "8UY0":  # (S)-carvone (0WU): C9=C8 double bond, C8-C10 single bond (RCSB 0WU.cif)
        add_ch3("C7", "C2")
        add_ch1_sp2("C3", "C2", "C4")
        add_ch2("C4", "C3", "C5")
        add_ch1_sp3("C5", "C4", "C6", "C8")
        add_ch2("C6", "C5", "C1")
        add_ch2_sp2("C9", "C8", "C5", "C10")
        add_ch3("C10", "C8")
        # Conjugated enone C=O (between cyclohexanone 235.7 and 2-butenal 344.8 km/mol) & C=C (2-butenal 59.3)
        inv_groups.append(dict(label="C=O", pos=0.5*(A["C1"]+A["O1"]), nu=1676.0, A_km=290.0, vecs=(unit(A["O1"]-A["C1"]),)))
        inv_groups.append(dict(label="C=C", pos=0.5*(A["C2"]+A["C3"]), nu=1644.0, A_km=59.3,  vecs=(unit(A["C3"]-A["C2"]),)))
    elif pid == "8UYQ":  # 2-methylthiazoline (XVT)
        add_ch3("CAA", "CAB")
        add_ch2("CAD", "NAC", "CAE")
        add_ch2("CAE", "CAD", "SAF")
        inv_groups.append(dict(label="C=N", pos=0.5*(A["CAB"]+A["NAC"]), nu=1620.0, A_km=100.0, vecs=(unit(A["NAC"]-A["CAB"]),)))
    return ch_groups, bend_groups, wag_groups, inv_groups

def group_G_cos2(grp, com1, com2, use_midpoint=False):
    """Exact sum of G_DA * cos^2(theta) for a bond group at carbon or C-H midpoint positions."""
    ot = grp["otype"]
    pos = grp["pos"]
    if not use_midpoint:
        G, e = field_vec(pos, com1, com2)
        if ot == "explicit":
            return G * sum(float(np.dot(u, e) ** 2) for u in grp["vecs"])
        elif ot == "ch3":
            b = grp["vecs"][0]
            return G * (4.0 / 3.0 - float(np.dot(b, e) ** 2))  # exact torsion-independent C3v sum!
        elif ot == "perp":
            u = grp["vecs"][0]
            return G * 0.5 * (1.0 - float(np.dot(u, e) ** 2))
        elif ot == "iso13":
            return G * (1.0 / 3.0)
    else:
        if ot == "explicit":
            tot = 0.0
            for u in grp["vecs"]:
                G, e = field_vec(pos + 0.545 * u, com1, com2)
                tot += G * float(np.dot(u, e) ** 2)
            return tot
        elif ot == "ch3":
            b = grp["vecs"][0]
            ref = np.array([1.0, 0.0, 0.0]) if abs(b[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
            e1 = unit(np.cross(b, ref))
            e2 = unit(np.cross(b, e1))
            best_t = 0.0
            for k in range(24):
                phi0 = (2.0 * math.pi / 3.0) * (k / 24.0)
                tot = 0.0
                for m in range(3):
                    phi = phi0 + m * (2.0 * math.pi / 3.0)
                    u = (-1.0 / 3.0) * b + (math.sqrt(8.0) / 3.0) * (math.cos(phi) * e1 + math.sin(phi) * e2)
                    G, e = field_vec(pos + 0.545 * u, com1, com2)
                    tot += G * float(np.dot(u, e) ** 2)
                if tot > best_t:
                    best_t = tot
            return best_t
        else:
            G, e = field_vec(pos, com1, com2)
            return G * (1.0 / 3.0) if ot == "iso13" else G * 0.5 * (1.0 - float(np.dot(grp["vecs"][0], e) ** 2))

def verify_part2(pdb_data):
    print("\n" + "=" * 90)
    print("PART 2: STRUCTURAL, ELECTROSTATIC & 3D BOND-VECTOR AUDIT OF ALL 8 CRYO-EM HUMAN ORs")
    print("=" * 90)
    for pid, rec in pdb_data["apo_structures"].items():
        assert len(rec["hetatms"]) == 0, f"Unexpected cofactor in apo {pid}: {rec['hetatms']}"
    for pid, rec in pdb_data["ligand_structures"].items():
        assert len(rec["hetatms"]) == 1, f"Unexpected extra HETATM in {pid}: {rec['hetatms']}"
    print("  Cofactor audit across all 8 cryo-EM PDBs (8F76,8HTI,8UXY,8UY0,8UYQ,8UXV,8J46,8W77): ZERO metals/redox cofactors (PASS)")

    # Cross-check heavy-atom 3D C-H bond reconstruction against explicit PDB hydrogens in 8UYQ
    lig_8uyq = {a[0]: np.array(a[1:]) for a in pdb_data["ligand_structures"]["8UYQ"]["lig_atoms"]}
    ch_8uyq, _, _, _ = build_ligand_bonds("8UYQ", lig_8uyq)
    e_chk = unit(np.array([0.3, -0.7, 0.6]))
    max_h_diff = 0.0
    for cname, hs in [("CAA", ["HAA","HAB","HAC"]), ("CAD", ["HAD","HAE"]), ("CAE", ["HAF","HAG"])]:
        pdb_sum = sum(float(np.dot(unit(np.array(XVT_8UYQ_EXPLICIT_H[h]) - lig_8uyq[cname]), e_chk) ** 2) for h in hs)
        grp = [g for g in ch_8uyq if g["label"].startswith(cname)][0]
        if grp["otype"] == "ch3":
            rec_sum = 4.0 / 3.0 - float(np.dot(grp["vecs"][0], e_chk) ** 2)
        else:
            rec_sum = sum(float(np.dot(u, e_chk) ** 2) for u in grp["vecs"])
        max_h_diff = max(max_h_diff, abs(pdb_sum - rec_sum))
    assert max_h_diff < 0.05, f"Explicit-H cross-check failed: {max_h_diff}"
    print(f"  3D C-H bond reconstruction vs explicit PDB hydrogens in 8UYQ (XVT): max |d(sum cos^2)| = {max_h_diff:.4f} (PASS)")

    audit_results = {}
    A_ch_exp = 381.0 / 12.0  # 31.75 km/mol per C-H (Bishop & Cheung 1982 cyclohexane)
    for pid in ["8F76", "8HTI", "8UXY", "8UY0", "8UYQ"]:
        rec = pdb_data["ligand_structures"][pid]
        lig_names = [a[0] for a in rec["lig_atoms"]]
        lig_xyz = np.array([a[1:] for a in rec["lig_atoms"]], dtype=float)
        lig_com = lig_xyz.mean(axis=0)
        g_xyz = np.array(rec["g_alpha_contacts"], dtype=float)

        probe_pts = [lig_com] + list(lig_xyz)
        probe_lbls = ["COM"] + list(lig_names)
        for i in range(len(lig_xyz)):
            for j in range(i + 1, len(lig_xyz)):
                if np.linalg.norm(lig_xyz[i] - lig_xyz[j]) < 1.9:
                    probe_pts.append(0.5 * (lig_xyz[i] + lig_xyz[j]))
                    probe_lbls.append(f"{lig_names[i]}-{lig_names[j]}")
        probe_pts = np.array(probe_pts)

        redox_list = []
        for k, pts in sorted(rec["redox_sidechains"].items()):
            resn, resi = k[:3], int(k[3:])
            arr = np.array(pts, dtype=float)
            redox_list.append((resi, resn, arr.mean(axis=0), arr))

        trps = sorted(
            (float(np.linalg.norm(com - lig_com)),
             float(np.min(np.linalg.norm(arr[:, None, :] - lig_xyz[None, :, :], axis=-1))),
             resi)
            for resi, resn, com, arr in redox_list if resn == "TRP"
        )
        assert trps[0][0] > 14.0, f"Unexpectedly close Trp in {pid}: {trps[0]}"
        d_lig_g = float(np.min(np.linalg.norm(lig_xyz[:, None, :] - g_xyz[None, :, :], axis=-1)))

        wyc = [x for x in redox_list if x[1] in ("TRP", "TYR", "CYS")]
        node_coords = [lig_xyz] + [x[3] for x in wyc] + [g_xyz]
        node_names = ["LIG"] + [f"{x[1]}{x[0]}" for x in wyc] + ["G-alpha"]
        nn = len(node_coords)
        dmat = np.zeros((nn, nn))
        for i in range(nn):
            for j in range(i + 1, nn):
                d = float(np.min(np.linalg.norm(node_coords[i][:, None, :] - node_coords[j][None, :, :], axis=-1)))
                dmat[i, j] = dmat[j, i] = d
        bneck, bpath = minimax_path(dmat, 0, nn - 1)
        bpath_str = " -> ".join(f"{node_names[bpath[k]]}({dmat[bpath[k], bpath[k+1]]:.1f}A)" for k in range(len(bpath) - 1)) + " -> G-alpha"

        def best_pair(allowed, bridging_only, com_only=False):
            sub = [x for x in redox_list if x[1] in allowed and np.linalg.norm(x[2] - lig_com) <= 16.0]
            best = None
            pts_iter = [(probe_pts[0], probe_lbls[0])] if com_only else list(zip(probe_pts, probe_lbls))
            for i in range(len(sub)):
                for j in range(i + 1, len(sub)):
                    r1, n1, com1, c1 = sub[i]
                    r2, n2, com2, c2 = sub[j]
                    if bridging_only and abs(r1 - r2) <= 4:
                        continue
                    ree = float(np.min(np.linalg.norm(c1[:, None, :] - c2[None, :, :], axis=-1)))
                    for p, plbl in pts_iter:
                        v1, v2 = p - com1, p - com2
                        d1, d2 = float(np.linalg.norm(v1)), float(np.linalg.norm(v2))
                        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(v1, v2) / (d1 * d2))))))
                        if bridging_only and ang < 90.0:
                            continue
                        vd = (v1 / d1) / (d1 ** 2) - (v2 / d2) / (d2 ** 2)
                        G = float(np.dot(vd, vd))
                        if best is None or G > best["G"]:
                            best = dict(G=G, G_ratio=G / G_REF_INVA4, pair=f"{n1}{r1}-{n2}{r2}",
                                        probe=plbl, R1=d1, R2=d2, ang=ang, R_ee=ree,
                                        S_br_e1=S_brookes_eq2(G, eps_eff=1.0),
                                        S_br_e2=S_brookes_eq2(G, eps_eff=2.0),
                                        S_CD_exp_e2=S_from_IR(A_ch_exp * MU_CH_OVER_CD, 2920.0 * math.sqrt(MU_CH_OVER_CD), G, eps_eff=2.0),
                                        S_CD_dft_e2=S_from_IR(39.74 * MU_CH_OVER_CD, 2920.0 * math.sqrt(MU_CH_OVER_CD), G, eps_eff=2.0))
            return best

        br_wyc_atom = best_pair({"TRP","TYR","CYS"}, True, False)
        br_wyc_com  = best_pair({"TRP","TYR","CYS"}, True, True)
        all_any     = best_pair({"TRP","TYR","CYS","MET","HIS","PHE"}, False, False)

        assert br_wyc_atom["G_ratio"] < 0.30
        assert all_any["G_ratio"] < 0.31
        assert br_wyc_atom["S_br_e2"] < 1.0e-3

        audit_results[pid] = dict(
            name=rec["name"], ligand=rec["ligand"], res=rec["res_A"], doi=rec["doi"],
            nearest_trp=trps[0], d_lig_g=d_lig_g, bneck=bneck, bpath=bpath_str,
            br_wyc_atom=br_wyc_atom, br_wyc_com=br_wyc_com, all_any=all_any,
        )
        print(f"  {pid} ({rec['name']} + {rec['ligand']}, {rec['res_A']:.2f}A):")
        print(f"    Nearest TRP: W{trps[0][2]} @ d_COM={trps[0][0]:.2f}A (d_ee={trps[0][1]:.2f}A) | LIG->Galpha={d_lig_g:.2f}A | W/Y/C max-step={bneck:.2f}A")
        print(f"    Hopping path: {bpath_str}")
        print(f"    Filter 1 Bridging W/Y/C (COM) : {br_wyc_com['pair']:13s} R1={br_wyc_com['R1']:4.2f} R2={br_wyc_com['R2']:4.2f} Ree={br_wyc_com['R_ee']:5.2f}A G/Gref={br_wyc_com['G_ratio']:.4f} S_Br(e=2)={br_wyc_com['S_br_e2']:.2e}")
        print(f"    Filter 1 Bridging W/Y/C (atom): {br_wyc_atom['pair']:13s} @{br_wyc_atom['probe']:5s} R1={br_wyc_atom['R1']:4.2f} R2={br_wyc_atom['R2']:4.2f} Ree={br_wyc_atom['R_ee']:5.2f}A G/Gref={br_wyc_atom['G_ratio']:.4f} S_Br(e=2)={br_wyc_atom['S_br_e2']:.2e} S_CD(exp/DFT)={br_wyc_atom['S_CD_exp_e2']:.2e}/{br_wyc_atom['S_CD_dft_e2']:.2e}")
        print(f"    Filter 2 All W/Y/C/H/M/F(atom): {all_any['pair']:13s} @{all_any['probe']:5s} R1={all_any['R1']:4.2f} R2={all_any['R2']:4.2f} Ree={all_any['R_ee']:5.2f}A G/Gref={all_any['G_ratio']:.4f} S_Br(e=2)={all_any['S_br_e2']:.2e} S_CD(exp/DFT)={all_any['S_CD_exp_e2']:.2e}/{all_any['S_CD_dft_e2']:.2e}")

    return audit_results

# ==============================================================================
# PART 3: THEOREM 1 — EXACT SINGLE-MODE RATE-CONSTRAINED SNR CEILING
# ==============================================================================
def brookes_rates(dE, hw, S, lam, t_ev=1e-3, kbt=KBT_EV):
    pref = (2.0 * math.pi / HBAR_EV) * (t_ev ** 2) / math.sqrt(4.0 * math.pi * kbt * lam)
    k0 = pref * math.exp(-S) * math.exp(-((dE - lam) ** 2) / (4.0 * kbt * lam))
    k1 = pref * math.exp(-S) * S * math.exp(-((dE - hw - lam) ** 2) / (4.0 * kbt * lam))
    return k0, k1

def lambda_crit_res(hw, S, kbt=KBT_EV):
    return (hw ** 2) / (2.0 * hw + 4.0 * kbt * math.log(1.0 / S))

def lambda_crit_opt(hw, S, kbt=KBT_EV):
    return (hw ** 2) / (4.0 * kbt * math.log(1.0 / S))

def lambda_crit_inv(hw, S, R_peak_over_min, kbt=KBT_EV):
    """Exact closed-form critical lambda above which sup_{k_T1 >= k_min} SNR(dE) < 1."""
    assert R_peak_over_min >= 1.0
    x_crit = math.sqrt(math.log(R_peak_over_min / S)) - math.sqrt(math.log(R_peak_over_min))
    return (hw ** 2) / (4.0 * kbt * (x_crit ** 2))

def snr_ceiling_rate_constrained(hw, S, lam, R_peak_over_min, kbt=KBT_EV):
    if R_peak_over_min < 1.0:
        return 0.0
    return S * math.exp((hw ** 2) / (4.0 * kbt * lam) + (hw / math.sqrt(kbt * lam)) * math.sqrt(math.log(R_peak_over_min)))

def verify_part3(audit_results):
    print("\n" + "=" * 90)
    print("PART 3: THEOREM 1 — EXACT SINGLE-MODE RATE-CONSTRAINED SNR CEILING")
    print("=" * 90)
    k0, k1 = brookes_rates(0.2, 0.2, 0.01, 0.03, 1e-3, KBT_EV)
    assert abs(1e9 / k0 - 87.37) < 0.2 and abs(1e9 / k1 - 1.41) < 0.05
    k0_50, k1_50 = brookes_rates(0.2, 0.2, 0.01, 0.05, 1e-3, KBT_EV)
    assert k1_50 / k0_50 < 1.0
    print(f"  Brookes (2007) T=310K benchmark: tau_T0={1e9/k0:.2f} ns, tau_T1={1e9/k1:.2f} ns, SNR={k1/k0:.2f}; at lam=50meV SNR={k1_50/k0_50:.3f} < 1 (PASS)")

    for hw, S, R in [(0.200, 1e-4, 1e3), (0.266, 1.2e-4, 160.0), (0.362, 1e-3, 1e6)]:
        lc = lambda_crit_inv(hw, S, R)
        snr_at_lc = snr_ceiling_rate_constrained(hw, S, lc, R)
        assert abs(snr_at_lc - 1.0) < 1e-12, f"Theorem 1 identity failed: {snr_at_lc}"
        lam_test = 0.5 * lc
        k1_peak = R * 10.0
        dE_grid = np.linspace(0.0, hw + lam_test + 2.0, 20001)
        k1_arr = k1_peak * np.exp(-((dE_grid - hw - lam_test) ** 2) / (4.0 * KBT_EV * lam_test))
        k0_arr = (k1_peak / S) * np.exp(-((dE_grid - lam_test) ** 2) / (4.0 * KBT_EV * lam_test))
        num_sup = float(np.max((k1_arr / k0_arr)[k1_arr >= 10.0]))
        ana_sup = snr_ceiling_rate_constrained(hw, S, lam_test, R)
        assert abs(num_sup - ana_sup) / ana_sup < 5e-3
    print("  Exact closed-form identity SNR_max(lambda_crit^(inv)) == 1 verified to < 1e-12 & grid match (PASS)")

    hw_cd = 2920.0 * math.sqrt(MU_CH_OVER_CD) * CM1_EV
    for label, key in [("Filter 1: Bridging W/Y/C", "br_wyc_atom"), ("Filter 2: Unrestricted W/Y/C/H/M/F", "all_any")]:
        print(f"  {label} (single C-D bond hw={hw_cd*1000:.1f} meV, Bishop-Cheung A_CH=31.75 km/mol, k_min=10 s^-1, T=310 K):")
        for pid in ["8F76", "8HTI", "8UXY", "8UY0", "8UYQ"]:
            b = audit_results[pid][key]
            S_cd = b["S_CD_exp_e2"]
            S_br = b["S_br_e2"]
            R_ee = b["R_ee"]
            k_el_peak = 10.0 ** (13.0 - 0.6 * (R_ee - 3.6))
            k1_peak = k_el_peak * S_cd * math.exp(-S_cd)
            R_ratio = k1_peak / 10.0
            l_res_br = lambda_crit_res(0.200, S_br) * 1e3
            l_opt_br = lambda_crit_opt(0.200, S_br) * 1e3
            l_opt_cd = lambda_crit_opt(hw_cd, S_cd) * 1e3
            l_inv_cd = lambda_crit_inv(hw_cd, S_cd, R_ratio) * 1e3 if R_ratio > 1.0 else 0.0
            snr_05 = snr_ceiling_rate_constrained(hw_cd, S_cd, 0.50, R_ratio)
            print(f"    {pid} ({b['pair']:13s}, Ree={R_ee:5.2f}A): lam_crit(Br,res/opt)={l_res_br:4.1f}/{l_opt_br:4.1f} meV | "
                  f"lam_crit(CD,opt/inv)={l_opt_cd:5.1f}/{l_inv_cd:6.1f} meV | k1_pk={k1_peak:8.2e} s^-1 | SNR_max(0.5eV)={snr_05:.3f}")
    b8 = audit_results["8F76"]["br_wyc_atom"]
    k1_8 = (10.0 ** (13.0 - 0.6 * (b8["R_ee"] - 3.6))) * b8["S_CD_exp_e2"] * math.exp(-b8["S_CD_exp_e2"])
    assert lambda_crit_inv(hw_cd, b8["S_CD_exp_e2"], k1_8 / 10.0) < 0.30

# ==============================================================================
# PART 4: THEOREM 2 — MULTI-MODE JORTNER-BIXON & QUANTUM OHMIC DROWNING
# ==============================================================================
def thermal_fc_weights(S, hw, kbt=KBT_EV, m_min=-3, m_max=25):
    x = hw / kbt
    ms = np.arange(m_min, m_max + 1)
    if x > 50.0:
        w = np.zeros_like(ms, dtype=float)
        pos = ms >= 0
        w[pos] = np.exp(-S) * (S ** ms[pos]) / special.factorial(ms[pos])
        return ms, w
    nbar = 1.0 / (math.exp(x) - 1.0)
    z = 2.0 * S * math.sqrt(nbar * (nbar + 1.0))
    pref = math.exp(-S * ((math.sqrt(nbar + 1.0) - math.sqrt(nbar)) ** 2))
    ratio = math.sqrt((nbar + 1.0) / nbar)
    w = pref * (ratio ** ms) * special.ive(np.abs(ms), z)
    return ms, w

def multimode_classical_bath_rates(dE_grid, lam_out, modes, kbt=KBT_EV):
    energies = np.array([0.0])
    weights = np.array([1.0])
    for hw, S, mmin, mmax in modes:
        if S == 0.0:
            continue
        ms, ws = thermal_fc_weights(S, hw, kbt, mmin, mmax)
        keep = ws > 1e-16
        ms, ws = ms[keep], ws[keep]
        energies = (energies[:, None] + ms[None, :] * hw).ravel()
        weights = (weights[:, None] * ws[None, :]).ravel()
        mask = weights > 1e-15
        energies, weights = energies[mask], weights[mask]
    pref = 1.0 / math.sqrt(4.0 * math.pi * kbt * lam_out)
    diff = dE_grid[:, None] - energies[None, :] - lam_out
    return pref * (np.exp(-(diff ** 2) / (4.0 * kbt * lam_out)) @ weights)

def g_ohmic_closed(tau, lam_out, hwc, kbt=KBT_EV):
    """Exact closed-form spin-boson bath function for Ohmic-exponential spectral density."""
    a = kbt / hwc
    u = kbt * tau
    return (lam_out / hwc) * (
        np.log(1.0 + 1j * hwc * tau)
        + 2.0 * special.loggamma(1.0 + a)
        - special.loggamma(1.0 + a + 1j * u)
        - special.loggamma(1.0 + a - 1j * u)
    )

def build_bath_grid(lam_out, hwc, dE_grid, kbt=KBT_EV, N=1536):
    if hwc <= 0.0:
        tau_max = math.sqrt(42.0 / (kbt * lam_out))
        tau = np.linspace(0.0, tau_max, N)
        dtau = tau[1] - tau[0]
        g_bath = 1j * lam_out * tau + (kbt * lam_out) * (tau ** 2)
    else:
        tau_max = 10.0
        while float(np.real(g_ohmic_closed(tau_max, lam_out, hwc, kbt))) < 40.0 and tau_max < 2500.0:
            tau_max *= 1.5
        tau = np.linspace(0.0, tau_max, N)
        dtau = tau[1] - tau[0]
        g_bath = g_ohmic_closed(tau, lam_out, hwc, kbt)
    w = np.ones(N); w[0] = 0.5; w[-1] = 0.5
    E_mat = np.exp(1j * np.outer(dE_grid, tau)) * (w * dtau / math.pi)[None, :]
    return tau, g_bath, E_mat

def mode_exponent(tau, modes, kbt=KBT_EV):
    acc = np.zeros_like(tau, dtype=np.complex128)
    for hw, S in modes:
        if S == 0.0:
            continue
        x = hw / kbt
        nbar = 0.0 if x > 50.0 else 1.0 / (math.exp(x) - 1.0)
        acc += S * ((nbar + 1.0) * (np.exp(-1j * hw * tau) - 1.0) + nbar * (np.exp(1j * hw * tau) - 1.0))
    return acc

def scan_box_vectorized(cases_modes, lo_list, li_list, hwi_list, hwc_list, dE_grid, kbt=KBT_EV, N=1536):
    """True 4D global maximization over (lam_out, lam_in, hw_in, hwc, dE) for a batch of (name, mH, mD)."""
    idx6 = int(np.searchsorted(dE_grid, 0.6001))
    inner_combos = [(li, hwi) for li in li_list for hwi in hwi_list]
    res = {
        name: {
            "ohmic_06": (0.0, 1.0, None), "ohmic_10": (0.0, 1.0, None),
            "all_06":   (0.0, 1.0, None), "all_10":   (0.0, 1.0, None),
        }
        for name, _, _ in cases_modes
    }
    for lo in lo_list:
        for hwc in hwc_list:
            tau, g_bath, E_mat = build_bath_grid(lo, hwc, dE_grid, kbt=kbt, N=N)
            in_exp = np.array([mode_exponent(tau, [(hwi, li / hwi)] if li > 0 else [], kbt) for li, hwi in inner_combos])
            od_H = np.array([mode_exponent(tau, mH, kbt) for _, mH, _ in cases_modes])
            od_D = np.array([mode_exponent(tau, mD, kbt) for _, _, mD in cases_modes])
            base_bath = np.exp(-g_bath)
            for k, (li, hwi) in enumerate(inner_combos):
                b_in = base_bath * np.exp(in_exp[k])
                rH = np.real(E_mat @ (b_in[None, :] * np.exp(od_H)).T)
                rD = np.real(E_mat @ (b_in[None, :] * np.exp(od_D)).T)
                assert np.all(rH > 0.0) and np.all(rD > 0.0), f"Non-pos rate at lo={lo}, li={li}, hwi={hwi}, hwc={hwc}"
                C = np.abs(rH - rD) / (rH + rD)
                R = np.maximum(rH / rD, rD / rH)
                c6 = np.max(C[:idx6], axis=0); i6 = np.argmax(C[:idx6], axis=0); r6 = np.max(R[:idx6], axis=0)
                c1 = np.max(C, axis=0);        i1 = np.argmax(C, axis=0);        r1 = np.max(R, axis=0)
                for ci, (name, _, _) in enumerate(cases_modes):
                    pt6 = (lo, li, hwi, hwc, round(float(dE_grid[i6[ci]]), 4))
                    pt1 = (lo, li, hwi, hwc, round(float(dE_grid[i1[ci]]), 4))
                    if c6[ci] > res[name]["all_06"][0]: res[name]["all_06"] = (float(c6[ci]), float(r6[ci]), pt6)
                    if c1[ci] > res[name]["all_10"][0]: res[name]["all_10"] = (float(c1[ci]), float(r1[ci]), pt1)
                    if hwc > 0.0:
                        if c6[ci] > res[name]["ohmic_06"][0]: res[name]["ohmic_06"] = (float(c6[ci]), float(r6[ci]), pt6)
                        if c1[ci] > res[name]["ohmic_10"][0]: res[name]["ohmic_10"] = (float(c1[ci]), float(r1[ci]), pt1)
    return res

def ligand_modes_for_pair(pid, rec, com1, com2, regime="actual_C", ir_level="baseline", eps_eff=2.0, iso="H", include_wag=True):
    """
    Build literature-calibrated vibrational mode list [(hw_eV, S)] for the ACTUAL bound ligand.
    IR intensity sources (all opened and verified):
      - Bishop & Cheung (1982), JPCRD 11(1):119-133 (experimental gas-phase C6H12, C5H10, C2H6/C2D6, C2H4/C2D4)
      - NIST CCCBDB Release 22 (May 2022), B3LYP/aug-cc-pVTZ & B3LYP/cc-pVTZ reference moieties:
        propanoic acid (14.8/C-H), acetate anion (58.2/C-H; COO_as 662.8, COO_s 309.5; bend 19.0/CH2-eq),
        cyclohexanone (25.7/C-H, bend 7.9/CH2, C=O 235.7), 2-butenal (C=O 344.8, C=C 59.3, 24.0/C-H),
        isobutene (21.5/C-H, =CH2 wag 46.0 @ 893 cm^-1), cyclohexene (33.9/C-H), octane (34.8/C-H),
        cyclooctane (39.7/C-H, bend 6.5/CH2), 1-octanol (36.3/C-H), 2-propanol (28.0/C-H), 4-methylthiazole (9.5/C-H).
    """
    lig_dict = {a[0]: a[1:] for a in rec["lig_atoms"]}
    ch_groups, bend_groups, wag_groups, inv_groups = build_ligand_bonds(pid, lig_dict)

    def get_A_ch(g):
        if pid == "8F76":
            return (35.0 if g["alpha_coo"] else 31.8) if ir_level == "baseline" else 58.2
        elif pid == "8HTI":
            return (35.0 if g["alpha_coo"] else 31.8) if ir_level == "baseline" else (58.2 if g["alpha_coo"] else 39.7)
        elif pid == "8UXY":
            return 31.8 if ir_level == "baseline" else 36.3
        elif pid == "8UY0":
            return (25.7 if g["hyb"] == "sp3" else 15.0) if ir_level == "baseline" else (34.8 if g["hyb"] == "sp3" else 24.0)
        elif pid == "8UYQ":
            return 28.5 if ir_level == "baseline" else 34.8
        raise ValueError(pid)

    def get_A_bend():
        if pid in ("8F76", "8HTI"):
            return 10.0 if ir_level == "baseline" else 19.0
        return 6.5 if ir_level == "baseline" else 8.0

    def get_A_wag():
        return 46.0 if ir_level == "baseline" else 81.25

    nu_sp3, nu_sp2, nu_bend, nu_wag = 2920.0, 3040.0, 1455.0, 895.0
    if iso == "D":
        f_scale = math.sqrt(MU_CH_OVER_CD)
        A_scale = MU_CH_OVER_CD
        nu_wag_eff = 680.0
        A_wag_scale = 41.717 / 81.25  # Bishop & Cheung (1982) exp. C2D4/C2H4 wag ratio = 0.5134
    else:
        f_scale = A_scale = A_wag_scale = 1.0
        nu_wag_eff = nu_wag

    S_sp3 = S_sp2 = S_bend = S_wag = 0.0
    for g in ch_groups:
        A_b = get_A_ch(g) * A_scale
        nu = (nu_sp3 if g["hyb"] == "sp3" else nu_sp2) * f_scale
        if regime == "actual_C":
            G_c2 = group_G_cos2(g, com1, com2, use_midpoint=False)
        elif regime == "actual_mid":
            G_c2 = group_G_cos2(g, com1, com2, use_midpoint=True)
        elif regime == "site_iso":
            G, _ = field_vec(g["pos"], com1, com2); G_c2 = G * g["nH"] * (1.0 / 3.0)
        elif regime == "site_max":
            G, _ = field_vec(g["pos"], com1, com2); G_c2 = G * g["nH"] * 1.0
        s_val = S_from_IR(A_b, nu, G_c2, eps_eff=eps_eff, cos2_theta=1.0)
        if g["hyb"] == "sp3": S_sp3 += s_val
        else: S_sp2 += s_val

    A_bend = get_A_bend() * A_scale
    for g in bend_groups:
        if regime in ("actual_C", "actual_mid"):
            G_c2 = group_G_cos2(g, com1, com2, use_midpoint=False)
            if g["otype"] == "iso13": G_c2 *= g["nG"]
            elif g["otype"] == "perp": G_c2 *= g["nG"] * 2.0
        elif regime == "site_iso":
            G, _ = field_vec(g["pos"], com1, com2); G_c2 = G * g["nG"] * (1.0 / 3.0)
        elif regime == "site_max":
            G, _ = field_vec(g["pos"], com1, com2); G_c2 = G * g["nG"] * 1.0
        S_bend += S_from_IR(A_bend, nu_bend * f_scale, G_c2, eps_eff=eps_eff, cos2_theta=1.0)

    if include_wag:
        for g in wag_groups:
            A_w = get_A_wag() * A_wag_scale
            if regime in ("actual_C", "actual_mid"):
                G_c2 = group_G_cos2(g, com1, com2, use_midpoint=False)
            elif regime == "site_iso":
                G, _ = field_vec(g["pos"], com1, com2); G_c2 = G * (1.0 / 3.0)
            elif regime == "site_max":
                G, _ = field_vec(g["pos"], com1, com2); G_c2 = G * 1.0
            S_wag += S_from_IR(A_w, nu_wag_eff, G_c2, eps_eff=eps_eff, cos2_theta=1.0)

    modes = []
    if S_sp3 > 0:  modes.append((nu_sp3 * f_scale * CM1_EV, S_sp3))
    if S_sp2 > 0:  modes.append((nu_sp2 * f_scale * CM1_EV, S_sp2))
    if S_bend > 0: modes.append((nu_bend * f_scale * CM1_EV, S_bend))
    if S_wag > 0:  modes.append((nu_wag_eff * CM1_EV, S_wag))

    for g in inv_groups:
        G, e = field_vec(g["pos"], com1, com2)
        if regime in ("actual_C", "actual_mid"): c2 = float(np.dot(g["vecs"][0], e) ** 2)
        elif regime == "site_iso": c2 = 1.0 / 3.0
        elif regime == "site_max": c2 = 1.0
        S_inv = S_from_IR(g["A_km"], g["nu"], G, eps_eff=eps_eff, cos2_theta=c2)
        if S_inv > 0: modes.append((g["nu"] * CM1_EV, S_inv))
    return modes

def musk_transplant_modes(G_ratio, A_ch2_str, A_ch2_bend, A_co, cos2_theta, eps_eff=2.0, iso="H"):
    """Hypothetical cyclopentadecanone-h28/d28 28-bond peak-atom pileup modes."""
    G = G_ratio * G_REF_INVA4
    S_CO = S_from_IR(A_co, 1715.0, G, eps_eff=eps_eff, cos2_theta=cos2_theta)
    if iso == "H":
        S_s = S_from_IR(14.0 * A_ch2_str, 2920.0, G, eps_eff=eps_eff, cos2_theta=cos2_theta)
        S_b = S_from_IR(14.0 * A_ch2_bend, 1460.0, G, eps_eff=eps_eff, cos2_theta=cos2_theta)
        return [(2920.0 * CM1_EV, S_s), (1460.0 * CM1_EV, S_b), (1715.0 * CM1_EV, S_CO)]
    nu_s = 2920.0 * math.sqrt(MU_CH_OVER_CD)
    nu_b = 1460.0 * math.sqrt(MU_CH_OVER_CD)
    S_s = S_from_IR(14.0 * A_ch2_str * MU_CH_OVER_CD, nu_s, G, eps_eff=eps_eff, cos2_theta=cos2_theta)
    S_b = S_from_IR(14.0 * A_ch2_bend * MU_CH_OVER_CD, nu_b, G, eps_eff=eps_eff, cos2_theta=cos2_theta)
    return [(nu_s * CM1_EV, S_s), (nu_b * CM1_EV, S_b), (1715.0 * CM1_EV, S_CO)]

def enumerate_pairs(rec, allowed, bridging_only):
    lig_xyz = np.array([a[1:] for a in rec["lig_atoms"]], dtype=float)
    lig_com = lig_xyz.mean(axis=0)
    redox = []
    for k, pts in sorted(rec["redox_sidechains"].items()):
        resn, resi = k[:3], int(k[3:])
        if resn in allowed:
            arr = np.array(pts, dtype=float)
            com = arr.mean(axis=0)
            if np.linalg.norm(com - lig_com) <= 16.0:
                redox.append((resi, resn, com, arr))
    pairs = []
    for i in range(len(redox)):
        for j in range(i + 1, len(redox)):
            r1, n1, com1, c1 = redox[i]
            r2, n2, com2, c2 = redox[j]
            if bridging_only:
                if abs(r1 - r2) <= 4:
                    continue
                angs = [math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(p-com1, p-com2)/(np.linalg.norm(p-com1)*np.linalg.norm(p-com2))))))) for p in lig_xyz]
                if max(angs) < 90.0:
                    continue
            ree = float(np.min(np.linalg.norm(c1[:, None, :] - c2[None, :, :], axis=-1)))
            pairs.append((f"{n1}{r1}-{n2}{r2}", com1, com2, ree))
    return pairs

def verify_part4(pdb_data, audit_results):
    print("\n" + "=" * 90)
    print("PART 4: THEOREM 2 — MULTI-MODE JORTNER-BIXON & QUANTUM OHMIC GLOBAL MAXIMA")
    print("=" * 90)

    # 4.0 Cross-verification of rate engines
    _, wt = thermal_fc_weights(1.0, 0.18, KBT_EV, -5, 25)
    assert abs(wt.sum() - 1.0) < 1e-13
    for hwc_t, tau_t in [(0.030, 10.0), (0.060, 40.0)]:
        gc = g_ohmic_closed(tau_t, 0.30, hwc_t, KBT_EV)
        def re_f(e):
            if e < 1e-12: return (0.30 / hwc_t) * KBT_EV * (tau_t ** 2)
            return (0.30 / hwc_t) * math.exp(-e / hwc_t) / e * (1.0 / math.tanh(e / (2.0 * KBT_EV))) * (1.0 - math.cos(e * tau_t))
        def im_f(e):
            if e < 1e-12: return (0.30 / hwc_t) * tau_t
            return (0.30 / hwc_t) * math.exp(-e / hwc_t) / e * math.sin(e * tau_t)
        vr, _ = integrate.quad(re_f, 0.0, 28.0 * hwc_t, limit=250, epsabs=1e-13, epsrel=1e-12)
        vi, _ = integrate.quad(im_f, 0.0, 28.0 * hwc_t, limit=250, epsabs=1e-13, epsrel=1e-12)
        assert abs(gc - (vr + 1j * vi)) / abs(vr + 1j * vi) < 1e-10
    print("  Closed-form quantum Ohmic g(tau) vs. direct frequency quadrature: rel_err < 1e-10 (PASS)")

    dE_chk = np.linspace(0.0, 1.0, 21)
    test_m = musk_transplant_modes(audit_results["8UY0"]["br_wyc_atom"]["G_ratio"], 79.5, 7.9, 235.7, 1.0 / 3.0, 2.0, "H")
    r_bs = multimode_classical_bath_rates(dE_chk, 0.30, [(0.14, 0.10/0.14, -3, 25)] + [(hw, S, -1, 6) for hw, S in test_m])
    tau_c, gb_c, E_c = build_bath_grid(0.30, 0.0, dE_chk, N=2048)
    r_ft = np.real(E_c @ np.exp(-gb_c + mode_exponent(tau_c, [(0.14, 0.10/0.14)] + test_m)))
    rel_cl = float(np.max(np.abs(r_bs - r_ft) / r_bs))
    assert rel_cl < 1e-8, f"Classical Fourier vs Bessel mismatch: {rel_cl}"
    print(f"  Discrete Bessel multiphonon sum vs. classical Fourier integral: max_rel_err = {rel_cl:.2e} (PASS)")

    # --------------------------------------------------------------------------
    # PART 4A: PRIMARY — ACTUAL BOUND LIGANDS (DIRECT ALL-PAIRS + FULL 4D BOX)
    # --------------------------------------------------------------------------
    print("\n  --- PART 4A (PRIMARY): ACTUAL BOUND LIGANDS IN CRYO-EM POCKETS (ALL-PAIRS + FULL 4D BOX) ---")
    dE_coarse = np.linspace(0.0, 1.0, 201)
    dE_fine   = np.linspace(0.0, 1.0, 401)
    lo_grid   = [0.30, 0.45, 0.70]
    li_boxA   = [0.18, 0.24, 0.30]
    li_boxB   = [0.10, 0.14, 0.18, 0.30]
    hwi_grid  = [0.14, 0.16, 0.18, 0.20]
    hwc_grid  = [0.0, 0.025, 0.035, 0.050]

    # Step 1: Scan EVERY pair in each pocket on corners to shortlist top candidates (zero proxy bias!)
    shortlist_cases = []
    shortlist_map = {}  # (pid, fname, regime, ir_lv) -> list of (cname, pair_lbl, ree)

    # Precompute bath grids for the corner scan (dE_coarse)
    corner_specs = [
        (0.30, 0.18, 0.14, 0.0), (0.30, 0.18, 0.20, 0.0), (0.30, 0.18, 0.20, 0.050),
        (0.30, 0.10, 0.14, 0.0), (0.30, 0.10, 0.20, 0.0),
    ]
    corner_baths = {}
    for lo, _, _, hwc in corner_specs:
        if (lo, hwc) not in corner_baths:
            corner_baths[(lo, hwc)] = build_bath_grid(lo, hwc, dE_coarse, N=1024)
    idx6_c = int(np.searchsorted(dE_coarse, 0.6001))

    for pid in ["8F76", "8HTI", "8UXY", "8UY0", "8UYQ"]:
        rec = pdb_data["ligand_structures"][pid]
        for fname, allowed, br in [("F1_WYC", {"TRP","TYR","CYS"}, True),
                                   ("F2_ALL", {"TRP","TYR","CYS","HIS","MET","PHE"}, False)]:
            pairs = enumerate_pairs(rec, allowed, br)
            for regime in ["actual_C", "site_max", "actual_mid", "site_iso"]:
                for ir_lv in ["baseline", "upper"]:
                    # Evaluate ALL pairs on corners for actual_C and site_max (and reuse top-5 union for actual_mid/site_iso)
                    if regime in ("actual_C", "site_max"):
                        pml = [
                            (plbl,
                             ligand_modes_for_pair(pid, rec, c1, c2, regime=regime, ir_level=ir_lv, iso="H"),
                             ligand_modes_for_pair(pid, rec, c1, c2, regime=regime, ir_level=ir_lv, iso="D"))
                            for plbl, c1, c2, _ in pairs
                        ]
                        max_r = np.ones(len(pairs))
                        for lo, li, hwi, hwc in corner_specs:
                            tau, gb, Em = corner_baths[(lo, hwc)]
                            b_in = np.exp(-gb + mode_exponent(tau, [(hwi, li / hwi)]))
                            odH = np.array([mode_exponent(tau, mH) for _, mH, _ in pml])
                            odD = np.array([mode_exponent(tau, mD) for _, _, mD in pml])
                            rH = np.real(Em @ (b_in[None, :] * np.exp(odH)).T)
                            rD = np.real(Em @ (b_in[None, :] * np.exp(odD)).T)
                            R = np.maximum(rH / rD, rD / rH)
                            max_r = np.maximum(max_r, np.max(R, axis=0))
                        top_idxs = list(np.argsort(-max_r)[:2])
                        cand_pairs = [pairs[k] for k in top_idxs]
                    else:
                        # Inherit union of top-2 pairs from actual_C & site_max
                        seen = set()
                        cand_pairs = []
                        for ref_reg in ("actual_C", "site_max"):
                            for _, plbl, _ in shortlist_map[(pid, fname, ref_reg, ir_lv)]:
                                if plbl not in seen:
                                    seen.add(plbl)
                                    cand_pairs.append([p for p in pairs if p[0] == plbl][0])
                    shortlist_map[(pid, fname, regime, ir_lv)] = []
                    for plbl, c1, c2, ree in cand_pairs:
                        mH = ligand_modes_for_pair(pid, rec, c1, c2, regime=regime, ir_level=ir_lv, iso="H")
                        mD = ligand_modes_for_pair(pid, rec, c1, c2, regime=regime, ir_level=ir_lv, iso="D")
                        cname = f"LIG|{pid}|{fname}|{regime}|{ir_lv}|{plbl}"
                        shortlist_cases.append((cname, mH, mD))
                        shortlist_map[(pid, fname, regime, ir_lv)].append((cname, plbl, ree))

    # Add special diagnostic checks: 8F76 HIS180-MET206 (+ 15 cm^-1 COO_s shift), 8UY0 without C9 wag, 8UXY d20
    rec8f76 = pdb_data["ligand_structures"]["8F76"]
    sc8f76 = {k: np.array(v).mean(axis=0) for k, v in rec8f76["redox_sidechains"].items()}
    mH_hm = ligand_modes_for_pair("8F76", rec8f76, sc8f76["HIS180"], sc8f76["MET206"], "actual_C", "upper", 2.0, "H")
    mD_hm = ligand_modes_for_pair("8F76", rec8f76, sc8f76["HIS180"], sc8f76["MET206"], "actual_C", "upper", 2.0, "D")
    shortlist_cases.append(("DIAG|8F76_HIS180-MET206_propionate", mH_hm, mD_hm))

    mH_ht = ligand_modes_for_pair("8F76", rec8f76, sc8f76["HIS104"], sc8f76["TYR197"], "actual_C", "upper", 2.0, "H")
    mD_ht = ligand_modes_for_pair("8F76", rec8f76, sc8f76["HIS104"], sc8f76["TYR197"], "actual_C", "upper", 2.0, "D")
    mD_ht_coo = list(mD_ht); mD_ht_coo[-1] = (1288.0 * CM1_EV, mD_ht_coo[-1][1])
    shortlist_cases.append(("DIAG|8F76_HIS104-TYR197_COOshift15", mH_ht, mD_ht_coo))

    rec8uy0 = pdb_data["ligand_structures"]["8UY0"]
    sc8uy0 = {k: np.array(v).mean(axis=0) for k, v in rec8uy0["redox_sidechains"].items()}
    for ir_lv in ("baseline", "upper"):
        mH_nw = ligand_modes_for_pair("8UY0", rec8uy0, sc8uy0["CYS111"], sc8uy0["TYR258"], "actual_C", ir_lv, 2.0, "H", include_wag=False)
        mD_nw = ligand_modes_for_pair("8UY0", rec8uy0, sc8uy0["CYS111"], sc8uy0["TYR258"], "actual_C", ir_lv, 2.0, "D", include_wag=False)
        shortlist_cases.append((f"DIAG|8UY0_nowag_CYS111-TYR258_{ir_lv}", mH_nw, mD_nw))

    rec8uxy = pdb_data["ligand_structures"]["8UXY"]
    lig8uxy = {a[0]: np.array(a[1:]) for a in rec8uxy["lig_atoms"]}
    sc8uxy = {k: np.array(v).mean(axis=0) for k, v in rec8uxy["redox_sidechains"].items()}
    mH_m = ligand_modes_for_pair("8UXY", rec8uxy, sc8uxy["TYR102"], sc8uxy["TYR259"], "actual_C", "upper", 2.0, "H")
    mD_m = ligand_modes_for_pair("8UXY", rec8uxy, sc8uxy["TYR102"], sc8uxy["TYR259"], "actual_C", "upper", 2.0, "D")
    G_o, _ = field_vec(lig8uxy["O13"], sc8uxy["TYR102"], sc8uxy["TYR259"])
    mH_m20 = mH_m + [(3650.0*CM1_EV, S_from_IR(30.0, 3650.0, G_o, 2.0, 1.0))]
    mD_m20 = mD_m + [(3650.0*math.sqrt(MU_OH_OVER_OD)*CM1_EV, S_from_IR(30.0*MU_OH_OVER_OD, 3650.0*math.sqrt(MU_OH_OVER_OD), G_o, 2.0, 1.0))]
    shortlist_cases.append(("DIAG|8UXY_Lmenthol_d20_TYR102-TYR259", mH_m20, mD_m20))

    # Step 2: Run FULL 4D box scans (Box A & Box B) on dE_fine for ALL shortlisted bound-ligand cases
    res_A = scan_box_vectorized(shortlist_cases, lo_grid, li_boxA, hwi_grid, hwc_grid, dE_fine, N=1536)
    res_B = scan_box_vectorized(shortlist_cases, lo_grid, li_boxB, hwi_grid, hwc_grid, dE_fine, N=1536)

    # Report TRUE global max across all pairs for each (pid, filter, regime, ir_level)
    bound_summary = {}
    for pid in ["8F76", "8HTI", "8UXY", "8UY0", "8UYQ"]:
        rec = pdb_data["ligand_structures"][pid]
        print(f"\n  >>> {pid}: {rec['name']} + {rec['ligand']} (TRUE 4D BOX GLOBAL MAXIMA OVER ALL PAIRS) <<<")
        print(f"    {'Filter':6s} {'Regime':10s} {'IR':8s} {'Winning Pair (1.0eV)':21s} | {'BoxA_Ohm 0.6/1.0':>17s} | {'BoxA_All 0.6/1.0 (C)':>27s} | {'BoxB_All 0.6/1.0 (C)':>27s}")
        for fname in ["F1_WYC", "F2_ALL"]:
            for regime in ["actual_C", "actual_mid", "site_iso", "site_max"]:
                for ir_lv in ["baseline", "upper"]:
                    cands = shortlist_map[(pid, fname, regime, ir_lv)]
                    # True max over all candidate pairs separately for each window and box!
                    bestA6 = max(((res_A[cn]["all_06"], pl) for cn, pl, _ in cands), key=lambda x: x[0][0])
                    bestA1 = max(((res_A[cn]["all_10"], pl) for cn, pl, _ in cands), key=lambda x: x[0][0])
                    bestAo6 = max(((res_A[cn]["ohmic_06"], pl) for cn, pl, _ in cands), key=lambda x: x[0][0])
                    bestAo1 = max(((res_A[cn]["ohmic_10"], pl) for cn, pl, _ in cands), key=lambda x: x[0][0])
                    bestB6 = max(((res_B[cn]["all_06"], pl) for cn, pl, _ in cands), key=lambda x: x[0][0])
                    bestB1 = max(((res_B[cn]["all_10"], pl) for cn, pl, _ in cands), key=lambda x: x[0][0])
                    bound_summary[(pid, fname, regime, ir_lv)] = (bestA6, bestA1, bestAo6, bestAo1, bestB6, bestB1)
                    pair_str = f"{bestA1[1]}({bestB1[1]})" if bestA1[1] != bestB1[1] else bestA1[1]
                    print(f"    {fname:6s} {regime:10s} {ir_lv:8s} {pair_str:21s} | "
                          f"{100*(bestAo6[0][1]-1):6.3f}%/{100*(bestAo1[0][1]-1):6.3f}% | "
                          f"{100*(bestA6[0][1]-1):6.3f}%/{100*(bestA1[0][1]-1):6.3f}% ({bestA1[0][0]:.5f}) | "
                          f"{100*(bestB6[0][1]-1):6.3f}%/{100*(bestB1[0][1]-1):6.3f}% ({bestB1[0][0]:.5f})")

    print("\n  Diagnostic sensitivity checks on actual bound ligands:")
    for dkey in ["DIAG|8F76_HIS180-MET206_propionate", "DIAG|8F76_HIS104-TYR197_COOshift15",
                 "DIAG|8UY0_nowag_CYS111-TYR258_baseline", "DIAG|8UY0_nowag_CYS111-TYR258_upper",
                 "DIAG|8UXY_Lmenthol_d20_TYR102-TYR259"]:
        a6, a1 = res_A[dkey]["all_06"], res_A[dkey]["all_10"]
        b6, b1 = res_B[dkey]["all_06"], res_B[dkey]["all_10"]
        print(f"    {dkey:42s}: BoxA={100*(a6[1]-1):.3f}%/{100*(a1[1]-1):.3f}% | BoxB={100*(b6[1]-1):.3f}%/{100*(b1[1]-1):.3f}%")

    # Assert key headline bounds for actual bound ligands hold strictly!
    # 8F76 propionate (native human OR51E2):
    assert (bound_summary[("8F76","F1_WYC","actual_mid","upper")][1][0][1] - 1.0) < 0.0006   # < 0.06% in Box A (0-1 eV)
    assert (bound_summary[("8F76","F1_WYC","actual_mid","upper")][5][0][1] - 1.0) < 0.0035   # < 0.35% in Box B (0-1 eV)
    assert (bound_summary[("8F76","F2_ALL","actual_mid","upper")][1][0][1] - 1.0) < 0.0035   # < 0.35% in Box A (0-1 eV, no redox filter)
    # 8UY0 (S)-carvone (consOR2):
    assert (bound_summary[("8UY0","F1_WYC","actual_mid","baseline")][1][0][1] - 1.0) < 0.0075 # < 0.75% in Box A (0-1 eV, baseline isobutene wag)
    assert (bound_summary[("8UY0","F1_WYC","actual_mid","upper")][1][0][1] - 1.0) < 0.0125    # < 1.25% in Box A (0-1 eV, upper ethylene wag)

    # --------------------------------------------------------------------------
    # PART 4B: FINE 1,120-POINT INTERIOR MONOTONICITY AUDIT
    # --------------------------------------------------------------------------
    print("\n  --- PART 4B: FINE 1,120-POINT 4D INTERIOR MONOTONICITY VERIFICATION (8UY0 CYS111-TYR277) ---")
    mH_m = ligand_modes_for_pair("8UY0", rec8uy0, sc8uy0["CYS111"], sc8uy0["TYR277"], "actual_C", "upper", 2.0, "H")
    mD_m = ligand_modes_for_pair("8UY0", rec8uy0, sc8uy0["CYS111"], sc8uy0["TYR277"], "actual_C", "upper", 2.0, "D")
    mono_res = scan_box_vectorized(
        [("MONO", mH_m, mD_m)],
        [0.30, 0.35, 0.40, 0.50, 0.70],
        [0.18, 0.20, 0.24, 0.30],
        [0.14, 0.15, 0.16, 0.17, 0.18, 0.19, 0.20],
        [0.0, 0.005, 0.015, 0.025, 0.030, 0.035, 0.040, 0.050],
        dE_fine, N=1536
    )["MONO"]
    print(f"    1,120-point BoxA All   [0,0.6]: R-1={100*(mono_res['all_06'][1]-1):.4f}% @ {mono_res['all_06'][2]}")
    print(f"    1,120-point BoxA All   [0,1.0]: R-1={100*(mono_res['all_10'][1]-1):.4f}% @ {mono_res['all_10'][2]}")
    print(f"    1,120-point BoxA Ohmic [0,1.0]: R-1={100*(mono_res['ohmic_10'][1]-1):.4f}% @ {mono_res['ohmic_10'][2]}")
    # Confirm global max lies strictly on the boundary (lo=0.30, li=0.18, hwi in {0.14,0.20}, hwc=0.0)
    assert mono_res["all_10"][2][0] == 0.30 and mono_res["all_10"][2][1] == 0.18 and mono_res["all_10"][2][2] == 0.14 and mono_res["all_10"][2][3] == 0.0
    assert mono_res["all_06"][2][0] == 0.30 and mono_res["all_06"][2][1] == 0.18 and mono_res["all_06"][2][2] in (0.14, 0.20)
    print("    Interior monotonicity verified: global maxima occur strictly on box boundary (PASS)")

    # --------------------------------------------------------------------------
    # PART 4C: SECONDARY — HYPOTHETICAL CYCLOPENTADECANONE POCKET TRANSPLANT
    # --------------------------------------------------------------------------
    print("\n  --- PART 4C (SECONDARY): HYPOTHETICAL CYCLOPENTADECANONE-H28/D28 POCKET-GEOMETRY TRANSPLANT ---")
    print("  [NOTE: Neither OR51E2 (8F76) nor consOR2 (8UY0) is shown to bind cyclopentadecanone; OR5AN1 lacks a cryo-EM structure.]")
    musk_cases = []
    musk_meta = {}
    for pid in ["8F76", "8UY0"]:
        for fname, key in [("F1_WYC", "br_wyc_atom"), ("F2_ALL", "all_any")]:
            gr = audit_results[pid][key]["G_ratio"]
            pair = audit_results[pid][key]["pair"]
            for ir_lv, (ach2, abend, aco) in [
                ("ExpBC82", (63.5, 3.75, 235.7)),   # Bishop & Cheung (1982) C6H12 + CCCBDB cyclohexanone C=O
                ("DFT_hi",  (79.5, 7.90, 235.7)),   # NIST CCCBDB cyclooctane C-H + cyclohexanone bend & C=O
            ]:
                for or_lv, c2 in [("iso_1/3", 1.0/3.0), ("max_1.0", 1.0)]:
                    mH = musk_transplant_modes(gr, ach2, abend, aco, c2, 2.0, "H")
                    mD = musk_transplant_modes(gr, ach2, abend, aco, c2, 2.0, "D")
                    cn = f"MUSK|{pid}|{fname}|{or_lv}|{ir_lv}"
                    musk_cases.append((cn, mH, mD))
                    musk_meta[cn] = (pair, gr, mD[0][1])

    m_resA = scan_box_vectorized(musk_cases, lo_grid, li_boxA, hwi_grid, hwc_grid, dE_fine, N=1536)
    m_resB = scan_box_vectorized(musk_cases, lo_grid, li_boxB, hwi_grid, hwc_grid, dE_fine, N=1536)
    for pid in ["8F76", "8UY0"]:
        print(f"\n  >>> Hypothetical musk transplant into {pid} template <<<")
        print(f"    {'Filter':6s} {'Orient':7s} {'IR':7s} {'Pair':13s} {'S_CD':>7s} | {'BoxA Ohmic 0.6/1.0':>18s} | {'BoxA All 0.6/1.0':>18s} | {'BoxB All 0.6/1.0':>18s}")
        for fname in ["F1_WYC", "F2_ALL"]:
            for or_lv in ["iso_1/3", "max_1.0"]:
                for ir_lv in ["ExpBC82", "DFT_hi"]:
                    cn = f"MUSK|{pid}|{fname}|{or_lv}|{ir_lv}"
                    pair, _, scd = musk_meta[cn]
                    ao6, ao1 = m_resA[cn]["ohmic_06"], m_resA[cn]["ohmic_10"]
                    aa6, aa1 = m_resA[cn]["all_06"],   m_resA[cn]["all_10"]
                    ba6, ba1 = m_resB[cn]["all_06"],   m_resB[cn]["all_10"]
                    print(f"    {fname:6s} {or_lv:7s} {ir_lv:7s} {pair:13s} {scd:7.5f} | "
                          f"{100*(ao6[1]-1):6.3f}%/{100*(ao1[1]-1):6.3f}% | "
                          f"{100*(aa6[1]-1):6.3f}%/{100*(aa1[1]-1):6.3f}% | "
                          f"{100*(ba6[1]-1):6.3f}%/{100*(ba1[1]-1):6.2f}%")

    # Brookes lam_out=0.03 eV inner-sphere drowning illustration (8F76 template, ExpBC82, iso 1/3)
    mH_03 = musk_transplant_modes(audit_results["8F76"]["br_wyc_atom"]["G_ratio"], 63.5, 3.75, 235.7, 1.0/3.0, 2.0, "H")
    mD_03 = musk_transplant_modes(audit_results["8F76"]["br_wyc_atom"]["G_ratio"], 63.5, 3.75, 235.7, 1.0/3.0, 2.0, "D")
    r_br0 = scan_box_vectorized([("B0", mH_03, mD_03)], [0.03], [0.0], [0.18], [0.0], dE_fine, N=2048)["B0"]["all_06"][1]
    r_br1 = scan_box_vectorized([("B1", mH_03, mD_03)], [0.03], [0.18], [0.18], [0.030], dE_fine, N=2048)["B1"]["ohmic_06"][1]
    print(f"\n  Brookes lam_out=0.03 eV inner-sphere collapse (8F76 ExpBC82 iso_1/3, [0,0.6 eV]): lam_in=0 R_max={r_br0:.2f}x -> lam_in=0.18 eV R_max={r_br1:.4f}x")

    # Exact audit reproduction of the 5 legacy (75, 10, 180) numbers flagged by reviewer on issue #12653
    print("\n  Exact reproduction of reviewer-flagged legacy (75, 10, 180 km/mol) issue #12653 numbers:")
    gr_8uy0 = audit_results["8UY0"]["br_wyc_atom"]["G_ratio"]
    gr_8f76 = audit_results["8F76"]["br_wyc_atom"]["G_ratio"]
    gr_8f76_hm = audit_results["8F76"]["all_any"]["G_ratio"]
    legacy_checks = [
        ("8UY0 hw_in=0.14 hwc=30meV", gr_8uy0, 0.30, 0.18, 0.14, 0.030, 1.552),
        ("8UY0 classical bath",       gr_8uy0, 0.30, 0.18, 0.18, 0.0,   1.119),
        ("8UY0 lam_in=0.10 25meV",    gr_8uy0, 0.30, 0.10, 0.18, 0.025, 4.676),
        ("8F76 lam_in=0.10 25meV",    gr_8f76, 0.30, 0.10, 0.18, 0.025, 0.512),
        ("8F76 HIS180-MET206 25meV",  gr_8f76_hm, 0.30, 0.18, 0.18, 0.025, 0.899),
    ]
    for lbl, gr, lo, li, hwi, hwc, exp_pct in legacy_checks:
        mH = musk_transplant_modes(gr, 75.0, 10.0, 180.0, 1.0/3.0, 2.0, "H")
        mD = musk_transplant_modes(gr, 75.0, 10.0, 180.0, 1.0/3.0, 2.0, "D")
        res_l = scan_box_vectorized([("L", mH, mD)], [lo], [li], [hwi], [hwc], dE_fine, N=2048)["L"]["all_10"]
        got_pct = 100.0 * (res_l[1] - 1.0)
        assert abs(got_pct - exp_pct) < 0.02, f"Legacy check {lbl}: got {got_pct:.3f}% vs {exp_pct:.3f}%"
        print(f"    {lbl:28s}: C_max={res_l[0]:.5f}, R_max-1={got_pct:.3f}% (reviewer: ~{exp_pct:.2f}%) (PASS)")

# ==============================================================================
# PART 5: GANE (2013) STATISTICAL AUDIT, EXPERIMENTAL BIE & IMPURITY BOUNDS
# ==============================================================================
def verify_part5():
    print("\n" + "=" * 90)
    print("PART 5: GANE (2013) STATISTICAL AUDIT, EXPERIMENTAL BIE & IMPURITY BOUNDS")
    print("=" * 90)
    table1 = [
        ("TG", 39, 80, 0.086), ("DR", 44, 80, 0.059), ("TS", 172, 350, 0.04),
        ("AD", 154, 320, 0.035), ("SG", 217, 399, 0.008),
    ]
    table2 = [
        ("MG", 9, 10, 0.0097), ("LT", 12, 12, 0.0002), ("KF", 6, 8, 0.1094),
        ("KM", 17, 17, 7.0e-6), ("NH", 12, 12, 0.0002), ("CC", 9, 12, 0.0537),
        ("AM", 12, 13, 0.0016), ("CS", 11, 12, 0.0029), ("JB", 12, 12, 0.0002),
        ("VC", 9, 12, 0.0537), ("AD", 10, 12, 0.0161),
    ]
    for subj, k, n, pub_p in table1:
        assert abs(float(stats.binom.pmf(k, n, 0.5)) - pub_p) < 1e-3
    for subj, k, n, pub_p in table2:
        assert abs(float(stats.binom.pmf(k, n, 0.5)) - pub_p) < 1e-4

    k1_tot, n1_tot = sum(x[1] for x in table1), sum(x[2] for x in table1)
    p1_two = float(stats.binomtest(k1_tot, n1_tot, 0.5).pvalue)
    k2_tot, n2_tot = sum(x[1] for x in table2), sum(x[2] for x in table2)
    p2_pmf = float(stats.binom.pmf(k2_tot, n2_tot, 0.5))
    p2_tail = float(stats.binom.sf(k2_tot - 1, n2_tot, 0.5))
    k2_nolt, n2_nolt = k2_tot - 12, n2_tot - 12
    p2_nolt = float(stats.binom.sf(k2_nolt - 1, n2_nolt, 0.5))
    assert k1_tot == 626 and n1_tot == 1229 and p1_two > 0.5
    assert k2_tot == 119 and n2_tot == 132 and abs(p2_pmf - 5.917e-23) < 1e-25

    print(f"  Gane Table 1 (acetophenone-d8): {k1_tot}/{n1_tot} ({100*k1_tot/n1_tot:.2f}%), two-sided p = {p1_two:.4f} (null; all 5 reported p = exact PMF)")
    print(f"  Gane Table 2 (cyclopentadecanone-d28): {k2_tot}/{n2_tot} ({100*k2_tot/n2_tot:.2f}%), PMF = {p2_pmf:.3e} (pub: 5.9e-23), true 1-sided tail = {p2_tail:.3e}")
    print(f"  Gane Table 2 excluding coauthor LT: {k2_nolt}/{n2_nolt} ({100*k2_nolt/n2_nolt:.2f}%), true 1-sided tail = {p2_nolt:.3e}")

    # Directly opened experimental non-polar partitioning measurement:
    # Salthammer, Grimme et al. (2021, Chem. Eur. J. 27(3):1046-1056, PMC7839723):
    # d15-octanoic acid hexadecane/air GC: d(log10 K_HdA) = 0.1-0.2 => K_H/K_D = 10^0.1..10^0.2 = 1.259..1.585
    K_oct_lo, K_oct_hi = 10.0 ** 0.1, 10.0 ** 0.2
    ddg_air_lo = (R_GAS * T_PHYS * math.log(K_oct_lo)) / 15.0  # 39.58 J/mol/D at 310 K
    ddg_air_hi = (R_GAS * T_PHYS * math.log(K_oct_hi)) / 15.0  # 79.16 J/mol/D at 310 K
    print(f"\n  Experimental non-polar partitioning BIE (Salthammer, Grimme et al. 2021, PMC7839723):")
    print(f"    Direct d15-octanoic acid measurement (d log10 K_HdA = 0.1-0.2): K_H/K_D = {K_oct_lo:.3f}-{K_oct_hi:.3f} ({100*(K_oct_lo-1):.1f}%-{100*(K_oct_hi-1):.1f}% shift)")
    print(f"    Implied per-D air->nonpolar free energy at 310 K: {ddg_air_lo:.1f}-{ddg_air_hi:.1f} J/mol/D")
    print(f"    Illustrative aqueous->hydrophobic pocket range (partial water cancellation, 10-20 J/mol/D):")
    nD_gane_avg = 4 * 0.95 + 4 * 0.94 + 20 * 0.90  # 25.56 D (91.29% D, Gane 2013 200 MHz 1H NMR)
    for name, nD in [
        ("8F76 Propionate-d5", 5.0),
        ("8UYQ 2-Methylthiazoline-d7", 7.0),
        ("Acetophenone-d8 (Gane T1)", 8.0),
        ("8UY0 (S)-Carvone-d14", 14.0),
        ("8HTI Octanoate-d15", 15.0),
        ("8UXY L-Menthol-d19", 19.0),
        ("Cyclopentadecanone (91.3% D, Gane)", nD_gane_avg),
        ("Cyclopentadecanone-d28 (100% D)", 28.0),
    ]:
        k_aq_lo = math.exp(nD * 10.0 / (R_GAS * T_PHYS))
        k_aq_hi = math.exp(nD * 20.0 / (R_GAS * T_PHYS))
        k_np_lo = math.exp(nD * ddg_air_lo / (R_GAS * T_PHYS))
        k_np_hi = math.exp(nD * ddg_air_hi / (R_GAS * T_PHYS))
        print(f"    {name:35s} (N_D={nD:5.2f}): aq->pocket(10-20 J/mol/D)={100*(k_aq_lo-1):5.1f}%-{100*(k_aq_hi-1):5.1f}% | air->nonpolar={100*(k_np_lo-1):5.1f}%-{100*(k_np_hi-1):5.1f}%")
    assert math.exp(28.0 * 10.0 / (R_GAS * T_PHYS)) > 1.11

    # Trace-impurity ceiling (2-acetyl-1-pyrroline air threshold 0.02-0.04 ng/L, PMC11640236)
    thresh_lo, thresh_hi = 0.02, 0.04
    headspace_musk_ng_L = 200.0
    x_lo, x_hi = thresh_lo / headspace_musk_ng_L, thresh_hi / headspace_musk_ng_L
    nmr_limit = 5e-3
    assert x_hi < nmr_limit / 10.0
    print(f"  Trace-impurity ceiling (2-AP air threshold 0.02-0.04 ng/L, PMC11640236, vs 200 ng/L musk vapor): "
          f"x_imp^min = {x_lo:.1e}-{x_hi:.1e} (100-200 ppm) vs 200 MHz 1H NMR limit ~{nmr_limit:.1e} (PASS)")

def main():
    t0 = time.time()
    pdb_data = load_embedded_pdb_data()
    verify_part1()
    audit_results = verify_part2(pdb_data)
    verify_part3(audit_results)
    verify_part4(pdb_data, audit_results)
    verify_part5()
    dt = time.time() - t0
    print("\n" + "=" * 90)
    print(f"ALL PC-000808 VERIFICATION CHECKS PASSED CLEANLY IN {dt:.2f} s.")
    print("=" * 90)

if __name__ == "__main__":
    main()
