#!/usr/bin/env python3
"""
Standalone verification script for PC-000156 (Revision of issue #11514):
CP-violating phase in three-flavor neutrino oscillations (December 2026 post-JUNO-207.2d analysis).

Dependencies: Python 3 standard library + numpy + scipy ONLY. Zero network calls.
All published Dec 2026 NuFIT 7.0 (arXiv:2612.27390; nu-fit.org v7.0) and Bari 2026
(arXiv:2612.34662; global-nu.org release 2026.a) 1D/2D likelihood grids (including
Bari SolRea+JUNO+AC, SolRea+JUNO+ACdis, ALL, and exact 2D/1D projections of the 6D
ALL-JUNO grid) are embedded losslessly (0.001 chi^2 quantization, exact up to 65.535)
in DATA_B85 below.
"""

import base64
import io
import time
import zlib
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline, interp1d
from scipy.linalg import expm
from scipy.optimize import brentq, minimize
from scipy.stats import chi2, norm

# Embedded lossless official NuFIT 7.0 + Bari 2026 tables (zlib+base85 npz)
DATA_B85 = """
c-rinbBwNCp03NbcDZ)hwq3ibcG<RV+qP}nwr$(CdHSTk?m6>KPtPQMl9Qawle}5~-uLzVvYt2V%98mF3_=Y6008lqA3gvl7NFzz
9}hAB3V@Z7wt|4Qk&(8PwDw;X8Y>%DKmY`Q5P-ivzy4U$FMgb1A&id549Qex#i?az6j&AJSj8LVR^{hpC21?jC8Yew)=r3nLUR5+
K`sRv_QRM6tpMm1Gl(ON1F8`U1%L*O3;;mp-(@);uoC}U7L-3_aiC{#`CFKiKSDJ87h&@Lt1u!)e@$}$Of#9{#o1i|=`@Ied}(wb
S+_3FuzIDth{D-4RO+;LIe!7<R=l1lm8HvSek9TEd2hVRt;Mk(r9X+yxhZLX>E|?2Pr1#yZ8a4O>I5!L-Qez~8;i62IOz1|oV*gq
rDdl4YL~j%@jQMB=dGy={-@^HQ>MEAq`B+gn*Xh_+dpkCZ&vW%Z(e1Uo&5w$0;lE{CK7ilFz)hIlU&cGPo=M;b7DxR!!b%QfH=me
X_Nh8)N00T^hp(NRxG3ar~C|OPA>m>e#XDQIZ?pB=Eea07vEeF*x&Q(EDf?~EdN-?)~FpQ$}=mC^qpo%Kdu|MJnGc8LUywWgq=P}
WC@m6T2)A`Y@$C<(ZAn2!c2cHUtSAXtg7F=*S5A-(Dj#`EQVzn`o*%=k=8b9r2A%+4lz#6^0A?A8MV1;Cf{zA9x2xEl+NnQX@N$0
-4OcLHZOAXLX(cn=(N6Id|69hziNJ;<eWVj_x^5?$9mO_XvU*sPjQeVnZJgQ6^<8dv6anbQE%~tn7*=+&qDAtY#{}W-E8XSurXve
4w(*LNouJSkX;wL%w-AuC%n+HIKck|@88Gc;E%DW_*ci{|G*2PZR<=wjDEge6b{Q`QeR3dpGMZqFRt+saH9+8)J49*pAmaOsdA}$
kcyEqfIg0nf{u>Pgl<G1z#u|DX^>>#Ir0?RAO6mKZRk7Q*Sn`(Xf;+#mRw?fT7vnOe%UzXEMc2{4*jRbYuGD0|Jk-=&%pS%!YF^t
(e}T(6AT^weJ4<_I(Mo!+G=<&vK^)|8Rl+xyn?@Msp4(={oCEh`Q;p%^L1(2X_4UiqKfuQ$JpXywd#9Dxt-OQ_ks)et4>|+W;x2&
x7RC^Gv8B!H=cXh(dZq=uHwnm)Z&TYeB~0}`>=+#;jk{*`ml-DJ!rT~Enr%UF=+eiO%L#WY1!{-XsGWAzFg?y9X@nz-7a*!8#19L
n^}Gi_fL%MO{OFNGe!pbHh*K3^9Q5NKNw|BSB3-0q73cUqwyE16scInmNWbu>G4DV0H`HH>-VdH;m}iYNKvIC2w5dbAx)q3$1|*3
waBtq+x~!d-`U-G4s_qe1<U`sITuu_Tasr@d1<S1&^I#weY!gL{g^rUJeS>Oy6xx%l+2UDnf05-bE%@Pkmc+<9=Z0KKv6*^Kmd^B
jxI(R>^fc4??;x)PmusdDG1vETuvACd~hr%k+-SDc8Fd6!sGA|i&aUxa9n&nBD%GQn%RDIT&I=&5CqZ;MEoIO>5iD4NQq$YUOrqB
C>gRmKeJ=_e@}?N&-U$agpmG3NR8odfMihr3T6@I4?s@G>hX~G%%uSjF&pI0ZiJaJ2uKhJ5S`64?$+YJ5D-w5`DFP~glnkU^7Q!m
H8rt#F4mx(Y%5h{P{!LrJU?&0pszKSJyPyZHSCWjCemtBW<o$h6cZIQi8zZ1$~E*3#5RshiN&*snhQGWxboR53%EFszjwVb>?!Sx
Zo@tz<}y~*&P-(PVAN9Ml&9anVIB^_a=_$W%Ldq3>w9RbX-KKv?UUFk$;xTY9g==OU0H}rX-*wx;IX%8*wHXNTTZoO3suoL(=}67
li(>qOk7fSsWo|LnOlDKr4*$eHZbdRk8M9)RI#@_2#ut^E5kU`a9?<IJwEz9pPa^}u1UX0^W*vRdbq{k-+jJ}brV+Maeg0{x&~7N
k9taCMP_zaKv=A)?!;s!q9r|WPa*9aVnlkNAtK|4hD5Jm@P}^To}w?}8JdsQRn%V8!KgN=s!>5xPbO8O89aQQIMQqD;SHq6J(NB(
5ViJX=ocQGIX_}Zu2Q-$$+2i};x<?h?nd_GO)Y4_wF6?PJ6s?6-^1(UI&EBcVL6+7IDEeD#n$C_<ZgTwYz1l_uWh7nV$mpUQo5q8
<Bh_?!a6)~o_|KWb|3$WcEruZwdRWB#&cy!0j$QQO>=I1j(KLj2H#5Vbat<PzPh=3%DSPsi+wM8jRl_IubF8@yw5j;tSmjRzdRmD
*f;BDE>mx=_L^gCa-6UF^jG@jCROu`LK;5vlK0rjYAco4TP>*j!}hahlKZ4<G%_*Me_XX2W?_mPkK%*)T<T7|Tk%NeS)WG#%?oGg
HoQnee~HM9#;mWQx{(tH*^#l$s2GFP*)yq2k0tYg?K5FM1zAJ8f)wLrs$IjWElpz3$a!1PH(%F0pA;#W@dAn_=_=D(e|EJnvOMH`
+gjui^@4+ijy;5f&9&xkXJn?`lhvtub!*AJA-!E~lVe^*wVyhD>N~EBN>@MOw`l&o>u~*<-68R+rdY0KX9|f(i2uOzK=+EP*vg#P
DM@PaM*w!Q45b59*`BXQwMQ-&zZO^cE2YC2bD6{=@uaC{#yv$d!98WSw_uVA3z64^ic*YPP+6&_LmhD?bzOb_`$|#lmb`lMchDEL
(|FyaCAXuwbJMp<TgR>1WMo~G-&sUdKyWNDKUsG3m8W<llk!1-_e8Ccwt-%Xb5FDm8nRAgy~xTiyLziD7q&O~H_1089!<&t{N3@r
q=z|Aob|!;Z8?a0K<*xiSWAa=qw0Qc_Hh{_>l=8Gs-9c?;A*5j*!c6p3KgbR+nigmWyAhSTHMqv^WCEA<$W?MleSud3}x90`?2EE
IFW&a)QB;j`Mgv=^`uXZ-#yfa7$<CtOu~U>lV{WS8cW<hxt9+ubI6fEvk|u8iw{;W^p55YQ42Z@!0wLikkb$(7{~=Uc&bNJjC+c=
WP`w))T>au-iW>TAvd}M15z5FRPX@~Rht~5456hDRacXNv%S%HrBMyJuB~T(5T?W7ZJuCjp{cy>UC0tZAcj$d(?WTZI7ct+0@<CB
9xV@yvR|RDXYFvUVGET9Zf@F&<lACX)`g%eA3ZR04^$5J44^fcIT>6+^#QyArXh482AlL{u3)P4is=Vht(I2K631a{RQfwGOK|e=
nEaCgH6@#-hDL97mrQ+uR7XzvRW@e!*;$ycp1!YS5<@B?Bj(xubDzT~-L4Gz_D`rI4p}tBaa-OQ5iE|fp0)9|&9q>*aDkk}6ch`1
D~Rs+8Bv88mYAzpt+*huLL#tJXFY`3u$LG*eh5N2F^Y9c0|>{MFL?V1ECPlRujcFJO%{>VT)^@EE+Ka!$-;hnEU4H)%fh-l|3e*D
)6+%*)7?32VGi2bi8_jcUS+*HdJ}9l1F^pD759_Z0C@DWNlyd1KA>)pc7Xd}??7+9l1g)#V+%eB2o~I9|Lmb+#3kf6h({36T?QUl
USIR!!5uE!NjA`|-zvfyhQEQx9`q-oH*jYaRr5LKO&iap>&bs|R*=122lSV&R0OtG--knGqqU(n9e$_B$G8#~vVI9D2#Ho-+s;=9
#lz{n#@t}HhiwUF^<9X33Q6=Y30Cu=@jVIT<-*n2y!`Yt?1Xq+8UjW3S=`^+vAbEn{dH4*YxTm}qOf6UL9P_>`J=zbNf+AI{pLQj
*ispI`xH-={6nXm5Gs6VHRdR5#}eWLw<x>|`I~%|+EbH+xSi$Q1C6_${?b#<QNwE?Hin`5n=4PVtg#t&Q4jA*L<HK<PsUh2sKL)X
hfK6oF<}v~+)Whu0cpaoC9)xhW~GMCr~)InuexWuw|g+V|Hppr3)lv<1>_PMX9Rl`zK-{>R*xZ4nHW(R=Ov@ba3^uVNZkc}+cFI&
7ni3r=qIfP&Sb<g@nLbsZ%0vc@y@i1EEgsg9tzfnu5WVt%5!PWxKGki#V<i4Vn^;#NaMgbf}&j07zs*B%CJR}a<~x)1z<ek0u||8
%$ay}e5vSR1QvuXB#V$~$ls6vx{zOBQ?RTNk%Jt1jJ46V%eGS>n5RGNFdmurAvr~LXlu#9nP-E3S@CE^e(~T-B3{kbu_Xtz4a^Ez
>FIworyP+b*Ie}AZK=!`=%x>q{0wE^XoayJ6A_>uT5ZGHf`0UwsE2A$Gc*h!;(OPT8{jse6p!`_8y&>yi$;V)?iXDbGZytEVmw8U
6^|gk7@WW5t{+3)k=jez{U$((Z;G2Q*^H2R0^;evD$m%J*>zZ8+oj*1$6Udni15&BMPfuQk1mhI37?A03*d!|d*i+*YPHL_Ir}vS
=?nahewkqj)dly7y9(9~b?N)_r-~@*09G5o6WUgkgy3pEuWpbnWWaVPazT32{Rr!b{K5VK*`2U@lO<be{7W2y)C)XsXfbjWf=DP&
6K=xz!aWRYlhe{O7rTJuvM&wDygn_wx9Uw8o$G-E3eg%5$Fv;<0|oXEAlQ;SIEF`#?Payn9VFy$7<=YN4pUCJAg^#PXx2WM8F~nm
HLh_ZY^}hBya5x2C&nulT|m<@CE-{gWdOj%R5QU%fE`~UamLq>OXE1aQx;oRTRd65zO|uvRX)f`h$%zp7o%H_)Ggd|m#vzfNYkf>
OgI~8c1#vl0_HjnJNJR;nnrw6U(hbbtnXHurEc3BrG(II`}f{VpOAv#%z9rn;1J-NUo)387$<Nmt}fU}zHV0cp#DATh}&^*qfk14
jy#cK*}tswi)XiI_Ds1Kczuddum|J04AL#Jtkw;&#H#XsmSVqM?`W}PTN8pAE>iHV=LWZ;xfHnZ-lRiHz^1}=BC_BH!Tg4M#bi5s
o-5yUm?)I{rCgopiTq^$hTcqmIq+*m+xXRmVCIHP1?mFK0^$p~cD`+?2)7>3+5aZxA;JUUrr0va+Tg{Xvxm2L@h7y#2%8YEq&wdy
n2aybnDHIND{*UF9CU;n_=(98GfT!cty%07MK}8k$E5S>UY7A!zj6BaeNSs|6#iLE&5ot-*Oy&3k#v@NXm1{BiIrFx2>AucTlayO
04~e=5tE#+OrLbmRnOV(Z$!os`I7z<cNKd4&;`*gfQ5Os2s0ac`C+wbjsY_Rd{vBzL>*3jYENKGtVin}co*T<U?k9(68wg12Q+(l
cT#vl%mfFrr!r{{T-FPRMRx<YP!H}8XHWyMAn+s5j2p@uF_!1n<`$1-d~BX^ywK<yE5=NdXbal_<dkSKWIGrsA8jAR9qC=B1Eq7g
bj_4xHr_ps^>Y*m%d{`bm-tZq@6jYX4|XCc(syR){x`TTL#`a{g3f%*(qP}l9?PHUYJBg(JYW>7+N~D5dYqNm*1T014r7k&hfW)W
la!;y+pK-lThsH-oz5lfa}GT&GS}6WGLGWl0sYumHdr&_Zc*()Pkf359=q?l<vI{-K!}k-d3+8;PSChS)Fj&=7N_Vp-V&(m;rE&G
gO)pQw%^0OwgVP0=b$cevtrjpn#JO!&%W?{42r_)qRznjDzt3g_xO8u<nrtVa5f#~!RXa(psr+-u3Fh0Q|_BA=3L*l%}$yYC$=z(
*74IJov)7--zLkWv=EIe)GS>~iZ|Li1}P9uXirF4ehax!vw|u#x-kVs4f58r*Z%1$KYvYs_DJp|-eSA1w<2dWUv#USr`Z0Cr5Eg<
^DAxk(FG9M<j2VkWOSHNa-y3iqiS-extD)r=W`_Mw@S{gD&82D6vLH+C!JSoX4*#rR{gQ3Q+$z37NBm_&Ipr1jCcb-V?{>AfY=0<
#&ljKzQXSU!hpUQ`sHUyL}mdm|I$D)#9+kq4hTN_9!|R7e&2ml=c2jcBn5&s$pKeHC**)R8QX>-3MB6P+=EjV_vHtuPrVOv?<oXL
{Odqk!DTW*Kh(>=e)Qy`ZIOAnaf9uMD<|9G!oelqgY;AJVBCGeA_q0r9TKRb?+D<Ij0^0I(*REh?67aCZ$Fl}#M}hhDveI(92#c+
B_~vP@4>G6j^(Zr#HE*<C;fUb-gbBeS_S0@P2?v|!K&Q6kLj3Z7*Yy|OoQSB=njSwN;2_I=w*Q%==4{b{}g@CX+qcX&7{rBO|jO#
kmH17jq+vECW`gZaor=##l?~7Flc`A1cxVm1+X4?s85IAN{>^2dn~IAeTuj3=Kuji;u|H-_(C1x2Fn(tSNKjm03{by4;0Y{-Udxn
%;q?ekLLqfS_mcpjC>i{Ik}k+KXm~)#?=H|Q_yqvPFah#TIEZwouiI97Ph~mW*dTL-M-``Xrq#FGG2{4wM$Pc>{j7cJt{Jdj);sL
5!M!HWMB=xAp&dznvuwhs&#$n;2cD=m^*oE!*v9d(vRX8*8U%m+R*w!tpt1tv=s;~_tSQo?CC1jy;MWSYt{>r^}PDPg$Z`ybD-Ec
Zga#rc;+$4{n=<%b<jzcvKI1(WzXyh=3g@?W@k7R3oK=YcV>{%4Jpluj;U~f*rI|ha1XlYDg(51#1HfbG(^~EVC&G<g17?gI$gUo
2+y(3vf~&Dt77PT)TlB-S$Zv+zM82xt2DA1_(;(1uQFNy#(?J(C&Miw>*Czd=svV4s5Wpb(!#UTbWil8E2$mjKzO(OqtL6a!lh@d
@92-1joBQVU!8a99a3vVO%qPPdM$FfiNTR&+2GpxIM8eHn$Xo?)Pd)F1relUo@Ie1WHm@@lQj4(4Gii_HfX-I`y};3i3GxuCu0xC
zv4N>P~*A>zw)$t*{+d)O;s6p=~m=d=WXUC$sfz&$+6CV6$JaRq4^?@n4@MO>Jm$=7I<XYHHuqnn@l&bmPAojjUS1(2~~O^AETd0
wM)<t80|UbWXk%ExZecRDIXvi1UQ0^foBGG`c#u1$}*S|@7Ou9OA~Vu2Z?2mhN0kydn-1VDGDpKQnZHg8i1IlXa<&O)kHam_Um06
(}207D-023j;>6vz;qcc)q1w%eo*ZK*+v(L9aXFpbLBxbTh|z`QYw(5(i)}{R}0(pB1<99hkhm6Wj?@a`!VPI$lItakA*xrKT$`g
#SV@UNlRHYh2KX%r+F^d5$F2(s9Yg4sl3lLwe~|TF~3s3-Kn@}Xg9dCoI+FfXL$TT*nOb+i_O+gV`TTR#s0OCI=yUN-XoWrtea@)
=5Tjn%{qs{2nIu?%JZ}0Gq6VvcVopy0zRh|E0LE(=b%mKs-nt#F5*VSH5*>~`4bPOM3*==;WX(i_>KZcpT!HBE!ka0&J66rwknz>
+&RZ{;wgL@1pN|O^N+>CZP%*ZEM%eJSudq*c~~-*(I)Yt0cL`HI@OyD?*QIGZJH7kE9BeDDp92gJNmM$6;jTM<plF=vu$%_GjOI;
IPlA6vc@|SvFeh{?MV!yFTw0zk@*!3jiiH!-bhdLX(!GY)DxN(%3H?0q_tWs+O9I6TAY^;$@Wp_aL;J)d8(I>%|A{)XDR2)d#D~X
^wch!R?tsj7PFl<N=lWV%jm|o4>s#CPSH-`$TgjmpPDtQu;pIMi*cSz3)>iqnco!pRr^zNhiW9V&m9(Rh2l%P3W&xX;}~W!x-#A~
9+4*uT4vf!0vklV5_U3d@?Sy?0=a%Gp4$w@>W(nLwMM()K1AKCW69t$AxFS&VsY@KpUiywHG_Xb)I53b*DsEb-e<WNo45Q9$=!s^
Z7&NnNoOWc(~2xdyDnLD<nWw1=9F$HYN2sdKgKo0WcZv`Fgdf0w#TB6;%Gh#Y->z|d{;T7RxKqG<RW@N3%JL-zq$`7gLsF0)R*kJ
D11F5aJ0VnIJ!LB#&95N;OrZ&<0#^}GUlSORo@#NC=6vqf*S-MXdGBj0V326JPh)HxVUkCB6eL*Pj(ZPw0lNljZ7c4Oja*xuP>d^
Pd;X~uX@gzM%}jeQvAyQTK<IoSbjZx>AE3t?Yv((#yxWzWS5?vku(#9n|#tOQyh~qjEvh?+dDE4zxTLgK6@wPLz+YVBBUU6BGP4e
6<F(-h`q>cg?se^-3Q%<c0%PE#~ZUBiJV?CkSa(lj38+n!i&1C^N4Uk9fG-pqk&#SB7<yzdw}OcUO`$w<U+Y)Q^3takHy14eB=tV
&Q*gGk`&eo8-d)$;y~zNp<Dbeo<^*0%sQ8dx3a9FjF8zc2(PZ?M#p?(nV`1YV8DeYnv(W4U^1RQD4aH>p&`pxC{l2pz^iIiNmo$T
BrW@0QMgQ1ro~NLr&q>Q+2TB<(B*x_m!u3v4l7YAjzltsq_)q!m%sl!{7yQ8WGF^6x=M~(8fsei@b&QPly$y*KDzkwx1=<C`~%yr
>_%w{$#1cPyc@yXHw3*J<(cswJl}D@rGm2gP6qJ$-}g#rQK+B^+*MTR-<?%@yH$hdX<W%H%|;b1?RQ%0X70M2WtxjDU40!J-mA$+
Z^W#a-OMZ0qUEoZVY2LUO_c|_vO^lr?Dx=!f!9z%ft!J~_6PPD!UucRgFk*JB@&E37>?Dc7tYBEkH+Vnw2nhPAHW}8jo^+pOp*OY
E-;g8i@T41COIzt!29<Hqley~&HwP|SnMBKKZ*Zq)~`wfj1jb$w-4@5XW7P3zu*6%;Sl@x>hEucqxxS~e?|Wf)Zd><Q%E+2{*%&w
*E)57ly&`=t>52ES50SiHl>R2V+!A?4}gLk+fdeL>sskD8SCh*49ScSjB@x3W;H9E<P7M(E}mI|xl?I#{@F^gAtO)y=kfnd`tkiC
AQ1jl=|_V0_xS#lNh=Bp)Q$8vsz&!3POX!F!D}f1Usbc4+A()zGe(h4QNPF%gl%r2wV|QU=>4dcUbE)N;_-EE8AV}HQ~KJ_JM=Ol
lCCVzx=JOnZGo)YIvAAgUOrjNscvbuY*|llx?*)tViP>6cbLf{tL?l7fxB&JuQz0s{#L=wV#MNZxpj9{uWIL=E%`9?$s#ZbZXp$j
-C(M~X`p|*A2azLA8eU4$)ksy?!F*0@Rc%Y>buV(86CB*V#Tg|pZi!a8FnMja+_9c`6sHyD<>rXgzDdiV&{)xDEe22;@_y!fNnEe
Ny0%_vPn9hTQ9xksg<A5rjxshG-!~8djm!@Eo(j<R~%6trz|mO>Dw3s02&9$!_1>AGt|~q=wwcKCCo=1<Kg+ogrBH}vNK?zwkRr_
J)Kz6CpB~FHV+;~{rK-%KC%C?eE+586Z;>__g6wQhQ{Ro(DI4>Bg==1{MWT`*_jFTYa77EeT%zwsI$ecwZ&*?uyMFinPqgVu1-uu
)JfzC0#y@{p$=IUpO`YSOGH)-e{tS^>VEn9<LUnE<I(l|k>i+q%Jn#11uK1Zc3ya9Fr>vjpe-<jY+p#B&roQ<mLQ8CUl+g1mxdqz
3imsG+3^wn@g*Mq(FykH<(_neB4i)MKxoj`w&k0FE#pTQkJBZt3IC#M;?U7ikumA&kd?5EKm*XT2l*EIH04$DW{(wtRlOBDyjwL&
_V8D<KXPBIJ_W6P5%@t>LfTUFoWk20DS9$WQ$e)XcX!^ieSdlh;C<6}v$%EGp;E!+;680B*!`PRyZ$sXPO_!plx{^GmEGj)MBoJH
L^IV|#fyc)#q3n&57DhaU&>vLTNcyR)_ubXNeY}dLW=wBtsM9-_1{aTui%}FC8k;KbIc`J=@^NjWyx*8uALdv?Q8m#_LFCk7qDuM
(2b{!QcQZxaZEaCWop4|DBQ4T&iZ)aTItnNKj9U8WC9HKRwe9W<#66Vvj9U?Z_a0=zavGiK<bgd#?DXOstpwFygb(`S0WJXvuTg}
FN~;JBG(?78vV$^C=|t$QCSX;4;&5?4%ZHG$KT1BC=yG^%8kvPF=5iSc$^1Ux58a+$&A=8?EqUyVx6kDT}X634Ze978*sX}f;!By
SI$jMohG(_7Y-GGD!Xqv+%+Guj4r#E$W{>KpAeIhddf3sezdPdmE@O{nM9sQ(s#5J5s7nXTPfH|HA+*ax-IEV^7Lggmk^~<PUipY
CMk6^%rQ@L72LV^&P(N%-LO<oN;x>Cv@WeW>q<ilZ%w&i-+k$|>%XaL@>R>ytE#{~rI<~cq1_+@LHY=?ACk3EZ1Dgj!57&DC!iys
J#Dtgjw^hF=9aI=<<xpE$@xlYEf-|<JD*>B{dEKV%bN51lBexW-t>BYtv@xzw`pl*tyh4Lz<H&~x$HhRu_!jPDe0_N)&BH;&o2O?
!@mdn8=W>Q7*2m!atCgorMKa3;qG*&E>J)yWUq71FHAN8x6_j`0eDrO5+sq%PV$Om-Lg0sXdhmi!dlVm`<ctRd!e&Z%>?K2O2%q|
*3$_V-4I8|+gFFvT(2U%cqs>gqEpNODHRoEn81axMSu1>MjwJ}k2(XZHUdGw^Vcsuvlk#x0Ar+3!nyXa;<I01=}FTW<DP}IibTBQ
_T^DIIFH%s<eFGtWNvTO%*)-u*3R8}SsgRWYe<^RnaVM9sAUH@M<_a_Ql7=S1=!T*__kDeWC8s}Hz4+%zoz;Pb+KjCA&~R{bbTp$
czPmbls39u1VP)TxsbDyFNwA1i_+*;6I;9?hlU8NTocDw104#Z3#s2MjXuZIJUKiYzI6$8ak<ylbvI8`#gm1zSCCOIzh>dggXY&|
q2*o37D<oDH=@iBQ1{S;n0v!>-gj_kAZu{hfF1x1eNl5yZx9y9n|Zp^V{*x|7k&pKJYIt#DnZk{dsP#L%V9wsm=|6Pf*l*_Eqm~w
;C<Uiud-HOCXY|bpMLUJk~BI7iYW){FMa&bB(%^%w?C;Vc^V6kE6J;Hfv@14c7I?YfH(rh08a!q2H^3b1K^H9R)ER!Ng_nh0P9c#
;+;<T9Ws7gQgsTICXWNT^;@?{%-BwVQgrg3TMAj8R(`t}8|Djna`*IJ+V2_-t($xIeAXPU3gie;E{(wZEi9Y2Ns4uCPEXmD_?W~s
JceMvNBB-5?;HUH9SjLj4qOCq2EdAs<tN|^<N$!BKVv>U*ZYcuuG6i|Dv4e9Q;S%1X8iDla8f{<d1WDzB<Nqhj9k#ISVitmq~9xq
E(SNcww_i}o(+x2?wrL`RPUy9jUj+|h(E;6f&0-b0qyED3JsuhMM44^k6we0gtUSO`H%QsdjNgdd(i0sOhCRsJpG9J)MXUW<u3@i
LP{w0D<x+4ShN~uZNs6VqBSL|$<@kuErH=@r_Cy-ESqt^2qzP@L#l7pMJQVt(*)ly6JeDKXH|2?V{V+cWTz~Znqj#c(MGcm)`*3L
#9qiR;Ik;Iv<g5su+>1D0EGdf0jvSv_;_MyS70~*yu&E^AoM$LPxaX6cEv#^AqDsCO{>HJ4@{C9XhAud>l@mmJxB?YwXBT1cs_5R
x#6YacoA7be>ansztvwAFKE+jO<ahx!6`m`9UfRGnxhvDmI%Zq|BMX1+Pk;e??`U>Ei(rpra~eFe*uvO$O07Y8_lQP`zZqm^1}^)
Fl@1(GMv9K7_}7hav@s@<~aCMfe=(4=?<lwC9V2_Z`e8ezN7TB<=**urg&Rm`<2IQBSxDGgLnN{s=U(En~*)94HpOV9Q8Dy>5ds@
21!9IVVX#GKrfIPMDBHg4%dX^fP4ZI%2(6}ntv+CE(V_sf&k)PNM;5aorj9{tI{M0B{;9xEtEgsu!J$QT700LC@Ev%&VSuWvoc@G
UdnuO{S#c(+ZY})BM4`~s=2as@;n;WDckb2N{Moy0DK5haF6SnokR^+KCr<ncK^^i7HH5d;2yN={!!0qMmd)J#?S<=01gIN+Bb^-
b%!DZYyuBIf~GIxX8Aky1rbTYS7LVIxXHw>;MoY`UYco~g3@#CrW1!*fz9%r!sEV==Yj0qnhCIbHOlUZ*RqTj*!WT;M>F0Tijw-y
e;!>w+7BN$89R?^MnPMWmqBJLfQTfC7@NFi{2BcoSu?c4$J=*_@9Ohb!mo*sUq^ZbHvvO7oMVUQ@EmOcA4R-rl(m%Pd~Y)EGMtNx
_GpmY;N*wt(rA+%w_VE1$H(OP5YC|gU3Y3-X#59o=H_Fh&ky?eZZNNgY$k@J?+IJc*pMceJ;(DpcT1;V+6w&=7zD@Er&Mo9-68e+
^Swm*gRw|A<1%6)*e@KSI0itNV4FbsxezYIc0uQW)wO)<sjPd`2G%i(4c8dbYYiGRunJLCQn2Hs%AQ^7Uo~DR4;P1a2S?g?hVao+
FW=JyujwE8k2Q9*r=5!w-yO@yyFAfLL2upS0ad)>nB5K}IR_o>lEsjc%RzF*=#=(9r-WMY7ea{d#qEM~Z6NSfh(O>;e2{!zcxi!6
;LX63`BuLaETH#8I(=!8?-O{G9_Djoe^)GMTD@_I6p-lFS#J`tBsB-aFmV^s@TmT>JiW~JIOL)Ej&)o6?EheULU;{rkzAc|H|64H
;aV$P=2ENl%BRg|+I3Cow)UM@r1Xi6V977rR+TQ5r|(N;_to#xn^1f}+QY0ssDq{eLId8i7qJVno3b$iJn~iC5j=4gf?ejh4(-Vk
%{U0+l8P*7Ha9xA8I7ko_&N16|77SL^P{tP(>{N#9`*M$%a(QFMWRP9USF3g_SaWl-M6{=yXD&5$;N5Cd$iMf8kXj`>%CTySBPyZ
*<oPwGAr*Q>*9=3R?_EBS;-Z&Hh;~-(8DnPE+14rGrnRUktw$*MJH<~&L_?b8f@2$w;qEU+6(A7===EWAX21H1A;{AhNQ?CmS0tC
fD^JE<Z-Q-heeY9myVz7`zfw_bt~yr-C$1Bm#5dq7qYwy7KL4g>XBYu+@=f_cQ^ddl}#NjWR$$7r*dX|Rq6|^s{7y^cV=Kv!*XLn
H>q@h4BF_;bmC}QV79=*Kw35fweGc>27|SAb(podb$7MT_7%Y5J>5FkC*-*5zF@I{qhs}J2?U>*&}H$R&u%9&0<uOju|}3^;eCR|
y5C~&poxc1%hcBkUvt|O-{Z#iuKJ$D`mqf6ceX0ps_CZk8p8TtZ;B=!QYHn`(c=|?ILv&=0xYq}Ngd)XWDjB8$o*knP}{y4;9|fM
>}4woD$_M94Ba|sI&TvRqZ*R}I{o$$001$BF3dj|yU}sQGLmFTIZemYHtHgsu%KX~jHD~46{%S*GunB#)*0RO$Gmc#PnRf8nO*&#
+H@klRqYXZ+CL3+a;oBU4U3l=3hp`R**U{74~}b(c67t$?eh^(<O}mdv;*O7Vmo{_rV%G+6k{m)`~)*AQ-nh?rVU2fCS|5?B6?F~
gG+;3LlwjN5y_w|1-<$`hGvDx3dW(f&ZrcC%UP%JJTv-#Aq7?wqp~kGY(-wqoPB?`I788OH=eYke4UNY-G&zhZl)&QCJUBtZmW%B
zEgBSu`%Ehr39b9DYnU3Y(_>jUYDSZ>x+fu*$d#k+S4hLQDuPU0eFnWPCBIrW~L6Q^wJ4ei+}sW31stK_tOo!Bx8(=>}i0W_I<W0
ybj-d?A_T}D?T_-PrhB$b7z6f4~rM19^xe6W8%(G;a$NLL{3UKO@>X6(>hE~bCstANg;?tydmLAY*3eTQ>l*Pij{_nwTRx!If1DG
mjI<XCj=Yz6Rin#fS$i-wC=}9)CkU~_CUN-FOeIm7BL5Ty*YAda&U0`)P%@{^knwuoo7r!bkfuzV8SGxa2LL*GVx^+P!)vMwJ^CK
a-95LENm=jrOMZPOk3g{cnZVK!r!O&Ep9G;D~2rsCXpQa@yq2+zn#VO2c{;)GZg=_P&`@elJDnLGBy%*+N1NLd18|R*x)X~IS^6T
wg%LQ@CjuM`VOQ!={Z<E#XLiQJ}+)2FD?rQD~IYE02oL-Ds*Tkzzk5UAIPl<WC>zd91O}Lb5aRyMS`Z3M_Ydtk%@5uT8iQV6Wy!@
2i}7u{2>=u^lym{ba0+mdO4n+h4@vPr4G4a`6p#uVs64+!<LZm6VSBHuGH?Y2oA~6-)K~}st0*HSY5^&E(=H&@D?x|yDn2A(`TbF
IvhHDj01Dyv%lwl%^;)0V6dhDR4`tA@X?&e6NUbg2M}oCKa&@g*`_OL*08C&)q=bY<rLSSpzK;zZ1z@e<Id--*4A&abhxu!+24&#
>|Nujtr}dqTaRT{Cw6C7o?F?2?g#ncX%o1Jn-G9WVctCuY2_Dlp9T1^raI2{LgP2<wer98Ny<pQD6VK$wW4cgpl4vFL!+mmFQQ9i
&{v(V>)t&8#p^|yd3GHKO%$3h%tP75G&oB+tU(@Hr!}BLOLt1pS1!{ww<W#t@>KTB-rsq-853O_ImeIk?ax|@@=%kI7jLu)wU5$S
Gt+QPN#A~j&UA`863zdyX4A+H+LImTi9(K$rwi%|-wIKp)&kCi{sBM+gMMtHho>W0<5;s)Q&m?~r)gZg{{a;Oc-&V~f+j)B!v7Kz
5~nGnG#kev-n3+Udlw2@8G<DiKIy5Drg83eyy4kRGv7rEeASOZs7ClGc>amS&5h&PP)MRNc^#Ldv0Q!x8H7jy$bUr&2c3j#ga!uB
RIk`H9VJRgqy#~?OW{lP^@D3`1IYx`fartpfrJQB1CRp%4QT&+1EcPztPR%zmjxPqAl#8@f6_kc;9Q{|>IxZ!n}ZR0`x*4<*A`+?
=s`r*M=Ha&Td9!>r}1+i;d1V5taHBeFEPSYe`Zf&O`PZGtCuC=gj^^G2ElmDd=kIIj_x+>Rf9}(21O>Bg)^l~S)x%}G1u_=(7DW7
l(k;i8`^s$*R)pdmWmntl3-C_BDB&lY>_z`-WloE=^HyeXb`-wR_Jc=TQZ9hiqj0{th%o2i4)286NLV>ImgVd7so``d9=zl#>!}p
1~!T(A^Qx^4xI>H1?QRi=2l?-d}b@<M$~@$zB#SI-y&SFC(kbjOve-E?|mQ1x{+4hL9u0Ra*ZAN5<gE9UCLI31qM^KUnm9a{Llf(
HJH$RG>>_Aqx(2^C_pj-#sY94JO^~+>NP6m*aIuhji_`zH^utrSxiXg$V?gL8|Z3))_0t&%lcd4SwCDN?ixJI95}4iY|1?L&h`6b
bgL!6*E>UkV#JH`^3Deq-fhKpVF9VK?sy`9AYl(rAEwh{7M}btw>S4t8jLeX-JDVzAs(v`dyNqyl0~Z9Qw|~9YeMIqO(vtfqUsew
iqA?OB&&%*CQDrFU3fM!XF;S{)bi_fkfjiVOhpF035!?1eJ<mO#s!VC<DpJ@Whs9A=*wH%3l3~(%`^=R&5a$8-s99|5+}?tD=nc~
$G`LtI48EdS-&~RA<DM4QlC0{YO!BJ!;{Ry5`dv_@N58Px-QWtvn;!%m_494)GX8?RwV{4lp}UOBx8_E<U5^RnY&sD#`34)ut3i!
-ZcCa?kCWHm8)5X6gE>Fk}R$a+8h(S+K)Dh$d;yttm3E+?qKoww6C-S?N+GO;ml{b;s`i}w1jTkS3b9yC;JvB(X^AMQXUiG(pL~W
$>bx~4k_*jt%2^ForbfrHvz42V9{odWSnJDVyI)a$QzUC#=yo}k?9R`$p;_8DI!3VTcWktm9o~r>7W7C>5I_wQ66A0zXKk3I18m7
nd<v;*Z*SF3Lm7TvhLV!w!*t0;PHBqX)W*WY{RI@ZM3thwI%t6^qRTSl{43zH)#|))!WiJ`u@|=<3GF`=4xpF|Ke`gKNLiNWcmMA
5WOEK)Blsw|3MJB{9hDAty_Cf<`L#h;izlGG|*)?6MD+}t3xS6Jv}u^xiMlfjUoFK(Sb5WLQx%wZ?2x4;~>U=N`IXS{Pdrv|2ID*
^vBUP>c8xVlKy|a6bASwwD9l@h5rQY-v?vwkAW!rmnG4^p{3Od*05SjRn211Ds>i{*L+OxgT_D|Rm@Wqh=0YqO|S*ESE%DQP958r
Xz;rw7Gwg(0|xeI?gtFw87h?EO=(x1UukFSww*pUN89+BM`Zi!Evh4KOd}Fv6C%I$$gD{_1Dy--zafhL==(pS=%0w9KN$UwDEi-o
x~T=v|AQ#{gV28zMLU1H4yI(RjBHXv5{NM8evMCr0OT736o3Lm#3xXl>kl#44k4;2I|B;J?<9*@t9!jt<E%WmwbaxS(w?M<;wVh>
48B3@d^FE#Jmq>k!N@p0kAbNVDGjiqu(kkkY>;S}1l7qd;20P@6G)h$uArusrj??mz(IQMz3+SaYN%R&TbJ>$SFzeGTI8@x#+{+T
2F?C0?eFOHR()c=y1k%ztfF6<r$j@goP3y=Cq68$m3U*+&8vQ<(bN^8*44F9yr(!Qb2#;?uSmamx3<?-4SOJ*tX{PC<Pg(N?wJlg
WnI4czK*zt(X&{(&f;D3)%F_2Bb@TueUY8ruMOArmyg)PNzY_0^bzv%6EChA&dNPydzzeAMNCq8D)cy&czU*<M3b1fxPycNQ5z8&
v6kooQKcvl=`zW;sFieVkyHVX#Cyh7_NzS{eY=U4$Jb(>py8AvJ~aPikzqs>G569VjyjS17rK@=$M=}OIy`P;mqaFA_jGE+``f4c
ZS*2<-?#ev<IF+W^Bv^E?+3#9lD)Y^#EV|-rgJce&U?<Wq_6oKX8Ei>=@z6*>|6*>1OYfNi#O8>X0=Gup~0c!A%uC|cq$X^7$O(-
8sm||7=rpyBosBYC&rIy(e{+xmgyyGa&N<oX(hChu_-E-wV2L@jas+K<}W|X?WeFPFOEzn*R!Fo_H*1xSB|fZ7ludTTj9<5{b;A{
%FbDj(-ZRM-Ih(<^yz0uho+`0%L%ob`~m`Jh7JOQUpv)ac9!`Zi|=h`F?Qm$BDGSsa)1g-<lPkGio6PvT8vuI9o}xVx4mVw<=~#d
Ol+HupN@hiIu<jq_x?9yDg5T*Ydaftewl~-jc>xU<LB*B&yVmNmnrq$52AfycdfubMwR8NkF*RmRK0FTSF;Io2(#XoU{%4Kp0v(a
mhAGTitN1jEzzh3@vqvdhJ!0$VrC1u<6!j)?E~g9WZO?_PRd8l9)?P{FvxKc+S@Peb;XoKi-;AgV497sk_%0uCF{UmaSoNPA-8q8
8E0q;NIH1XQa)(rX|3}dj2(Z;Yf_pjnpsPD-yhvxjz6#9(&3bGXn3VKml%H^Z_ZuXrcYH-o`hO|*AaDD=?-3gM6l--gq_%o@A4H&
oWD(yFVaWT?o8>o*O{d_kYt$}M$t7^uvS<#`Ps)K4|k3|9#kIlzb1Nc1_Q%M`dLOX%`z8X@9`{CU-8^&&}N8O1Av$IXAN|S-KE=;
(biq)H#UtnT&TYfnC)3#o`2)mtQxFbG`;rf9Q2HEOjOruS}SF!-?d#mkAVgvtNxB>)Tf|w@~v7cE*lmw?n?1Ylq$*_`5gia@^csM
3x~(|CPL=d1ED9rV>~w*Aqr??HdNu^oYhR;srURlhI*>D3Ty`27JRU}K&Z;j5>2_1<ZBo63#dQA&FxlcrM)&<2gSBVzsXzY;e*}F
SWZ>M)mc^suFLbB6yGnY^~k}>M;yiKFw5gkX{-=ym~8`~vuqd8(T6zTil1tn<lx_sghJbVUwjt=7knR)C4ylx&N81T7BGnJ*jRyB
gRgt6dzKJNePsBtY{DM=0&-BLU~hUP(fT{zHYlOLHh1n2ug}|b2$>x?FjEJ{Js4=KToel}FHeKs!+DxMIxX@Z-OTS9493Td6g-dp
=IXTXTUDXs!1a_=;XrSgl2K?k-7<0SS!2v^8BHkeKqo9{eVSGdS3mWhXRCf-8czGI_Gb6JBgl@>j;Jkcm)Ja@Jt#Y19s!b|{T`gX
jSa{a;xL4)40!cryh1oSxONj-+G$iiM|N4?KvuN)Oeq>mLPbgPs_0Pm)ZIOLTM9Y=bNSS<yzw(Wd=y^1_nKCT6Ai1Pw|)qI&x)~j
2n^xtFcRUaLOKMq_Wc5~ZBq2N_QmxJ*`cusszlo}Aobb1&|bavA?_pH5eu1z0Aj#yg<}t#5Xzm!n{8TA(!klpE=_Vvstu_h$Db@6
Puyd_ES#l=2T^s)zarZBy_w=j^h3>|p`lBF5l`OH{p&;A;&pVd%)`@3{7wHnu!Mz?SEsbPy>E7s?5!t}kwi?h#9LS2iMeT*|F<tG
AT+=_py&?&j?#?LjnX=D%wPTp=0rYq)o|AEy{Nt5*)S1c&xXJFm<SH#`OU7=3AZQ#Wk}>(>O9$8V)Jsoi{g#ry>u+?ONQp!&bpkh
Eex@9+Bv*NLs5oniff^;qRm2!96K6Qi?-`oMrawUBBzu!%0~VspIZFDK61a~Wn<IBd1$*di-Elfmn@QOnIyrI_Mwh}yaO6up$URn
sq}AJN!Nkb5qWWYL1qKl^)KPW<}ZoGi#?W^KiRIae6iglhl;a}=kCWt!iniI99FPQ6Zr1aX}+PRzpmIU-AtXgPoD5UcszbR+{{+a
piTuAPp?HA4hXVj;hyDv=E29ZhjjYrIhxBtZb{)vN#8WP!OY?OIXE;Fq&KgR3`qx^>=WhNy@GjBmNWU}O6UBd*y7Yg>x{6C;HNr~
7IPgtE<@tLaKzFC?wzP2t}5`WF84z(cZ0akQzchE`qY~-j*31u)b<CmyPUOAi(zFt<tPu&a>65*KAoego^}OWAN7F`uZX@Zn&>sV
;{AMT^N6x7i9-6PTnIWB_zBoa!)WHE6bK(+1h^%*|IbmU<6HoATeSS-5TgU8xv(>S*nHglu6*<ph6kcHtocAsKT48>7!tDMQ?@5y
T$vRLni!{XJooqWC-4q9uOCi7-Ke~D<$j&LI#?LFld#$gwlOS{m@-7+I4&}nUMzCHJh*rzG(bYPWIAZeK`z0PH`4~F^t}6m0~qnq
>EPwSzEGa<u))}kN^x_JGTPwJp#}=!iBQsQrl_Y#*S}x;E$U#^>aRFt!1H9<M7H>TgszRRj4Is|_sP+#a$G{*Jk1=vl7iI=K8sj|
HP%ZJ0m>1ZQqDt|ev)5_G2XJ!zuBmSu>0h77OL$4I<`{3j7a5>hpf}7BM7|njL_Hsl%SzQOn?IMIq3vmnuTyaWOO2WLFe)v=Ks(a
uMyaw!G^;NnjUW6X}>+cF}}4C!0!z$A(|v*EX91YJ;I#Y{=nb0qL*@;vX52vEgJdBa>*b_Nb}1(YTe>eVlD22o}KWudcY7;tkyM_
l&Z4`&ntT&8U?(-b!re!Sw(e0?Js<BdK>Wqe_CeyNc;pXK}7+ps_g`V3>469-_0FaE^(NEyWrlC{168UZb@+QeaT=G`w+k;1rlSB
gAJ7clM7e?R3qI-E%$Gq?3H|wpGc~@BXY&Lue`6P7YRfO1kCpuSQt95tQ&9*U9Kn!@Ybsq`NS}SnFY&Qj&${Y{MdUd4w>AZt|;6X
h|XaTxt@7Ph_3|wAT_~MfTyX&32G6zUbpr;{z-mfo+7j%`$43e<`SA9-X$I+>w*FqDDo=SR4htPo-mxif2M@#V;jXjG_{KXN+~S&
BSPVLHTSK6W-%MG<%h$XK=cd3;g5GFE9H+w7qyQt6;mcsf*uAvOlGQ?3^~u+9np^f@K(c!R|C!t;5VWU=rwTql_j6U9k-hFN?L>9
%u!s>Y=Ms`HUH7RUI^v^=mOG%&IGzM@-o;+(f*mD64p}XQt6U!S!5G{H%5-g)@<gU)B{UYY&2O-npT`7O$Djf5(oY-r1^UUnU$iD
VA-UU)09;7?UYH`AqYzoMLMDxdEU$TD)d;n0Z<?!<Fq0YKpQj^_^+8Lm{$-uV0YhV-yiF^ekr*SE9x&Gcl2*ePRKloFQj5(p+#-;
S95-+lqdcVjSpsSKQ+ajbKPgsPw9r(hq#SEuqG34;2}AL`t?%RTZVN9d9DT13cbd92>At#+|X(DbcsmL)C=?v_H2S>v_x|e^+V>#
Iz$Y7t5}6+J<uq9-27^Q_oEj2t|s$P0lT2x;MG8_nmmC{eUo~i5XWUUQx;pC1Yk~y*?rX5#?KfZUL*1&up+`E9wQWj;(CpAFhqtR
MVRFK&5YY^$UnFM<qc@z>^iTqD2m-aE31}089=aNdvlG7XBujF`{05igTknO_*J93el<5D;f3ynHfUm>yhPnc;R<*~_vc#oAU>U2
eD(_e1ed`b!MLz?N2^0ygIkYs@$b_EbwRWZTKL63_uxRjkI_G-F}^XlF;-#F#$b%zjKOJazEAg_YOi8xf$$7;ohTR-vw!iEJa#KV
HKDr0pDFy&^UF?OB}NjWSHnsvO;BJ7tTfW?TT8R-t?Dj(n0Yj&#5a57EpUveYY;tltLD+^ONXii9UT}O@X0^RHyxjNhGc~v1UxgU
a@ZO9d}L~Yx}p0d8sk!eh%zH_Domff&Wg@kmxMvJ9(R~)Ov1RZE||?IYb>`ncIQFkV|KBZ@VA#5^C4qpYxVLgCGa%*a~e-Nn55v)
G@xdXVw?4udzr<wrImWdJE(s~rvub0#}zIGmKOM+pcl|KU>U$~z!cRfHJ~K{su{HvvOc`cXiwkZSbzk51@AXIk?{&OY~9J4oQvrS
<O&P4<j0uSIMrT_!H)3>gV(xvHr5vIk4qr;*%*6&gD!_ai)y`@askO@k@MCdsqYJ)DF88_eDADn=Sz6U(q#?yt<E{aRvXr9(0IX3
ewEPHFq6h^xK~&U-~#~Ml@%a3AQGQI9pC~KH>9JG4PT=j3ggBBRB`agsS!P+T9*s{C-isfcYJqP^(n7jGh^3U(fTSq*cyhF+6<nm
py?kefuxypnrv3v8`>^U6sTMMXZ2|on_ix!+TnP8*5afKSIXIUPznL=2%77eRqQhC_ovgM<+hx%Fl-2Fmg=x);2q7ay8R#?U@Cmo
z0&x4?};{KW`rUE*92XJ{igd5m`BV@WbUZJJ&}7uww<ln?BnbLQy5M#>7yid7#CD5Dfi&V(5&gSNHPJsQpbZ{Rn-N+48I1&7h9fT
9czj-e$T`@TCRae=40+tE8r$?I<8Z)KtJCERB$Wc5x}QM2lSjc{pi8-h0)>F0pJ6d;~($!jR83^O(DIbY6A);pds!q(nHryNnf#{
@paBNKCC`+z72oX_=3yIa!$n>$;?=MGiFE5fT4*D-V5gJK!AaC=I}(o(s&l{G~m9IJxo{*fnQB7#F$|+5%Fwa81Cp-2(;@6?k<nM
Pss5dH_|F%Lg1kPd7$dvvdN|bc?NvSANZ3(#o8Uu4&m(w6%M<v)$kyK@rYwXH--gEn0wUmE&@3Mo0YA{)ys@+v3|lnHGjuWm;cc2
l!a&D2gMh&SDk-*&q<4<iIZNKCef```NpszOkjN2vFDtz2=@`?vd3NGYu971tF`jhqlJApHHI?>DcQkXs<#{s!bR=p$X~WO6hKp8
W&VX2IMK9CfCZ>=A(;HUn)nyZ0<^L)Ti?P%ngeABu7Gr*9~o~MngfP=T(!wBS@pB71EY(j!UmL>NK>e4ft7uus~I%K<5QT)wxjIL
@mH*d*$3K*w4F}xH=e?2%9uq@c}MNnQje0?1dAfBRl}&u(Noem?XIpB3TpJHfK~9^eksuEaF0#zFz#@_{epi6#Y~=5sxa*`l_sVQ
hZy9$uHzK+Q4~|uMjKS0m#iC=_H{0GPH~TY#xqH|jYS?NoxA;xBS>{>J-=HMCSWI1J!spwjAEJsK6q{SP+>n<+{wS~EapG`TKvr8
t$<%lK3`GmyiRHMH=ASJ@+>TvFI9<|wlvhr8;X&5(UL$rgUEx{3b5?Evqk!l>ic=hPMmr*0%Xg3v(2gHY-ZQnYS?x>rg7*W7CzQU
QLF5$+?Bj^o+Vznmh(|2L!mU*dxs{SS=?N_cpqR~wNWsl5LM#QdHwG2CStaIBK|=F^Zkkke*+2gzu0@nD9yqyOE7HPZ`iht3@gL7
ZCe>ehRqDy%CK$Q5pUS)TGLfE)n9+p(`%~x&#b<G?%#9vzUQpx?!ESUV0|%e#(GB_#q<7LDa|~3Q)2ssc7*e#@em!%t$CcOrpV0e
_HzRXmlIPZ(Pu+&YBPjZ`?^k$%0hjzp(%Vy{2F-Rx>msQBznxRyteQ^rG**`rs_sf>~ZcF-rO$oP7Qf0pMr<QToyd?uIsL;cHm;m
Qp@ibp5Oe~=n?X9vgBt%ib+K8B^n#U9L~4^FtCUUtnyH!2;y73&D9zSU4x%(gF{}mCdl7R3ivkgWSQGP;4y5`=$*Pqb&uKUOFMGY
h<+2Q6FhcQe(7yoW8*sZzmT6=M&?oQEplC|;4pv4uGZK6t?QZ9zzUbJVnl4mn?%wFq!5|HjwA5mrr^lsnL&k=@Vc_gVb7s?(Oc8M
{frTGx3aarw4BVaRQ+i?n5LAYh2=^`ynG!wyll~fw(q6st!0cdkX;x$9S0BbEWm1NmCI#;`px2_sHWYWM?*Z<L|sh5&K6A2P4BMZ
8}U0UC80{bJqhfGUtR;-5JL&&tN6U;z7Aa<Ue+x7x54IHTYuYR+cvl9$J5JsD6fswetmI<X~fS~_V|a^Gbda`++Q*04^2(jG=QXz
>hD3n$Zb4S6mJ$yD}KAtB`aUL?!AiZJJK1jHC5!_d*w#!y$p_FXY!7fCFH(li>0g4utG_@Rt~J3W-Kl-?ToKf@I6?93>DOZx?P=~
_P33s3d+VtULyYfe%nu*5%(|mEysgLZ6_~Bu7||OS6M5mIyoB2J8E^MbuFXXA03)MNg3PK5vcuDa10WXrP4KcJiN?}@o2roz_^}l
O)XYs?nm-T4%!0|z9qqz>gZZL)jPGSDWnf*{LTbirp*GT)G#?yA5t}DG&BI^gteV(%&k^__k|KoL$J|P(MHiaSbA1pbD_4Gw&_(7
EAZ#W*tu1Rl@iNe8UwY}wK+9g^>r1DUHU7+c3m5q3lCMWs~_d%1y(L5W&;}?dCfi*T55urr}K0D$NcKktJx!Gfr}E-TFce9VNQG|
_r};*n(z_PcrxxOUK+vJ#MYk|*c`Ep?s{0={DnD<)+Q@CKy(|@0KG3ACxB(Od$s9RWzS$w&5pvicjxnHrk;RLCvp|hm9d+f>o~84
dJykYP9-0%UPPy}x=SaM`^;I!X=2r_ZisGUp@oSD@LY)ZTd%!f%Ra35_u`$yy`$J`|KfSreQlaX$}(mzO_v@qQ$EJWKWL;UN}ksL
R7L*Zo(u~Ei@5?V;YIqNHU9qpoD8!MsR{odH2uHT_*2XEZ}FDA!^^$v-p_;7ZVy|HXI){@W@ct4FtjvDGTWLqn&Q(q%^0+JjW~CM
`ljd5`=1Gh{d@KQCm8nsEg1Ibu7LVKK=r>1hW+_p7YwV>5p1_7LTXoUm7_d;w$W3GRbx+hOx2~rqd6Sd86OySi~B^X6r6x9{T-8r
ql=4!qlp8ClgoT*-Zf;}=bZLP{%$bMO620NQ=p*CGIqlHjZyeBz-oKJgpH;trPTn4whIaJKk4}WpJ>?syW{tNqGA7vQ1w76&p&ni
{%JHU4DG+Zt5?jFFl;-a9eKHe^o+Hf&-4>CJ0?ngW2FL96i~^rP?VK<B}9cqRQ^UJ{02Hwh<8AUqkwbIWU#rIPiH@SU1VQu`1!p}
aja}UfBRdyg4-C&%b>}iQS9#HT@sK7?x88ciNHrX!?wLbZz1)+^1MK|w|!X{K%byrzF7#Zf@AN#ooFd(E2PLGF_4dA4m>(w<t(~W
*Bd^_&xlUEMIYVWex$`aX5iD%Mup$9vydddI5yYy&)zB7YASom7duRvcNr!*XDVSWBwtJT%`_T7dSrH;q;I|JI{7|+s~lLIql<N)
rcP!)8ut(!Am}Ff(bIPEL=Gt~Ud&ESP)tdqKhNIglEF`}O3#_i$*)f=&+w<S?W^jVvl^&N)rbvUhc7C;D6NYgsINVLXF&$Acqa4`
d`tHF*Ru1Tpk4o-MRg(?1<D_-pZ>M0G?lhSHOjQBGIs^w$3x;p;eT^Ru?BeEm&nI}_dovTqHLpuOG<GJ;848uTD(}_o|JB1n*1I}
**!VY@xX$EI;lv5TW>H<4lVkENqO{*%xc1I{)<0=;O3gB-G1I&AxWDtE;wE}zVkD4Nhx!j*A^;AvJeZ|meYwq-@NZ7y(J||>Y@aI
XWZE;6~K_;*WUHv!5&uTjbG6C2F|1neV?CE2wP}mxPv@h-_kq9P#4#MhW9z%i(zhBZE9b{Q(Q%%oa8}KRMJ-bS@SwNLG4x^<jP*#
nd!6Y-PZQL6_X%WIBm})xmf8YBBd;Q1}*d5@Z;#GX^2J3uAWY`>TgNPJtUn!xvd<)4$R47S>&R<0#inh;M63LNOL$f7|XkeTdNz)
+pPm=SXx-NXg3+sS}P;l#VR+mSgUGDClB9*J-aB;HE#-0M8Yi^6Ss*-v7rFz`=c0dSs%eD$L=dLH+?~~eWg{zytFnkS>6M-90j#1
(Nx#cwp>RNp<L|0Q`4_-JTqT`e!1PCG{aVdh@xgN2+=6y_@*W)kWEr`HL0E4E;~<=MLs6+zT=&Ek3JHm_WtTGZ!<Rh0q$3K{#8V&
=RYeqn2dd9v6hYjCt%IetQqqHN;#?V!iv8b;ZyGQoroGn8jc!9S+f4l81>)iai<Q2UO{)_ulS{uq11|Bb3h(x+eOyLx;4m({f)*k
`Iy+ur4`m;*z4<hP+wmYD#LB#=azeOwM(k-C{V5l=AvR7;whfJzpc)~vVhvgTT0iMuQ%R-<n~17kwev{Pp)GawhZV0gS7}4?+-Lt
42or8BU|Oc_8bVECT}_dR<xXVb6wO09G{```g%Nz_>8?n^|TI{BuxxMfAoIi&dik$q)rDf=j%zCG8E2Ue$DW$fi~6P;5WfG+lRr0
5!8~$IwDyoHNuljkV0RWqz7>agNuM9Fk6B_gwcz+rTeDWlC^N#y;w^O&uyfu%9C=g$gG&r?$VoMU8hj#*ex$hYG&YXI=(!`bJX|l
_`$ya<ZNHA{OCAb>!#8u=bJO!Y2_|1;Z&D}uSlV4q--GzJjoD?t25qHkJ%xP+0`|K6~-WjCI*QMWa<NfBDW11g3<bWA7R)i-lH3u
nIKXW7J49%mk;CFaB*O8<Pv)#5RD#1M+dFm`;~aIyf$(rT?ibN(=Y^=D(@3Z^65wQtW|<u$BzrQ!kfcUI3u64_7?(rJz-)Yui8PO
h@&jR5zpe!<If_`GJzP2=p|4}`W!P360PtC#HJr`@M3lWlW58WhVPjN_iH9XfX1EPOEptQHpZ9kJ7+s9*#>_A2G!-$iCqAP+VUy7
;;D`wj>vZR=?wwa(-sN&`lY*J+t{dwR0nb9GbYM`xNMh!wShE&a^5%sY<{$UtbwrP$e?V3L5hu6j!5^f(Yey^G>_Iycn+&wE(?fH
u^Q7&w5K&r)&L5nsZU*Sf(wHW0mZ-ZfcFtPebwAgBL*+EWUnaP+I>5FsrKj9=B%yd?{dn@zY)0@iN_~<{(XXDXmArIvq9WJoS-%j
t*7#5KBqn)zla$|DMI-8a~UGhr!<)Q$*&61YcP$99sEv7u}1+LzXDP=zIEG%I(Dq#ZqFRQcR#MZ_7zGzHnCqvKD~J}m425fvfcI?
3qilOU9B}_fj;Og;$XDRZjerYw6^d4&|6l;p*p}hgh+vifw-JgoR<aT4s6daL(v-c^n}RbJh8x#B**!LxK~<$@-aHQAUI;e&&i~H
fViEklP)-MrME?`Z@j;{Vd4ngIT*>op9dUDZM)lauQSz7XZ(nbp@C`gfZTY?D!tfSd^$?BWStxNnA*%8RbM9dge;<9he7}W4cY@?
6XqdCY6B$|4aSw--LvJ-_WEPBH=_a%XNH%4(ahEADA4nks4(^!-#_82PudwB(TYXDRTCE((7v!UEzzqP5I&8IpyC#{;*rwAZ>-S%
s{<3n<<%^f3wMFyPx!=)464NbD}MVx0$Y{ZjoYxVC14dI6!Hty6C@op1*|v7ocJlmWA~TsHMgb`X+KQ4+bhna8~7gne%!$}!QP>?
=-SXwi(4b%=yPFXP^HhiS3sf&7-M|z+BI4#erYHa_lAUlCU%)c^d?)>=EJ>Phee5<ZZ%u63TZ^jJVyKB!m%W&s+Pc>T@1;raUDz~
ayp_TBnFsmkOVQ)DB1ulef;kvu~cjdSNdDcxS#U+JEPeb>J=8skzT=fpR>UZOET4OpSsCOvMd{mRI~y2`kUX0F2!{`vL77k3-9e(
4ZOX9v^JkL>fEul<tATKp7cL9RMy1Z4Mde*(9A|kCblQ$L5kj80{lbf17QPziqM~&enf@{>0sNT_RJEEF%3*E8n8IgGrA@}jTXAu
%bWBZZQ#(NHwJ43j;h7Eg1$UilDd?7BwrzK{aymPpR=(~c1oYD)lE)P!{0hsVnZ!}?Fk5bd;%oZ`rS{zu-3!V@V<VXvC{6xLtNkG
x@6Z=Fpn@Z2+Q^@2xI?cczbrmb+vPidw2#>$+wK8JAlgu@B8~0t|-l}(ILU2D!cV(t72kpu9x~3m)XUf{~6#>-=P#{Z$V)~u|+lB
%OBz!IrgvF+;ic;NtS%{XR<kXAED@@fh;u9N=ecXT5wN${KiX$`guu(6OHC4?qK8VeLG|V&NA*Q0yv&1s0x(aT<pBeJaB<|zGZHD
4ifZS7<D#Yj=ZY!hoXM)Y{?<=>&bb4_!rj$VOE#Uz$hBPVhuA_y|V@5F?eK~DaOygW5nP1GvvJ20-|k~C&1&w47&MORxQEpHLf+V
!k&Sge^tJN@a#(H_-=51?vH_w3@(#w$|>r+*sEhOYSJWIj0=hz3iK}47SEK1wSYCNHHI70BdI*`7Fi(Y3#b_CCML@WB<3!rP-p6&
I}wkWhoG%CAALu80yXdHg=Dw_4P!mf>t4lJhBpVf%j8@P|C!IRm-iK>#5_9-oe>Tn*9(1s1*IFza84(a(G0sY8>{<uN|=JD&n`2T
N_aP3L^{`ezp-VImpzVi!V#S+NfRhJ2*`rg9D#DR(zr5_av)75^+vg=6~fsQs4oh{0x>*O1h0&4Xymfe!wM_2b^W<Z%Wc}Ph95xB
HWj%lzvcBgctX3ZWZl~>xpfPn(oZbEb7yToW9O7c>=u!pY#};!)@8As4&_SKySGH&bHm9CV)J;8cQtg@Zg(}>R~P9nM|9fI#w-S~
uS^n{517A_(8Vl;+GQ`ojAH)6l8Rp`AA*oHm;zI59Y%%>KMDPz6Nl{>xoJfx6-%})>m25;iO&Tv)>G<Ic=9w<$`?ns&4f?00{v0G
20OJHvjT*@+P)>ecAZD82Am)}n0a%#P&V7YtZP|G47e|d>luybXC@#m8bdLcplC+)edueb(g#gKtBj(|@FFn4%g$^qAO1AZ6ps##
&PzA{i2WfYy^{p13ZvXSC%2Fm$dhrXsm1-h8xno1`(92^n`KOE9pM5%{1x{olRSFHAhG0Usduf6=bp|<^~-PEptteS$Hxu7TcSO;
e*SK68pD3Hf-3)aC(s;s27Ufv;iVge(1BWElXWOT?jD*_twWYQCm{AhKr~D%lm-40ZnOxq468JT44WLCIF@{mDv`9DiiVhiM5qX+
Od&rR)QojELq1`mODU1fHH<XuDQV8lMl8+rJ9<>(Ii(>Q9#)N4ew6VZG@j*ktyX*sbI{^L`)>XCyweQYcuj83a;tMrVYsxLc7t>#
VvJ^qrBOtIsHL@nArPwhJOs{TRy@&25Fw4V5PN%?7$h8o-fE`2hMInCM!Gjimx_cWD8V!#G;unKLzVasiEH&=*;73JoKI|IIZw%P
xR8~f{oy(le7JA>12kw3n~J0GK2I%u?OR1FwvlEH0da>W*JwL%&J;E@(bQaNJh#4%-BQ(`@&j2G?yq55I@06H6rhauQSPS4IdApn
;Bc6h#ni#Q>6NfX!<Un7i2C583#jF3G%OhSrhLUv#fQc8#qrXgW7?y)DSV6QuE2cOaA9+_Vw&2hoA4BVN&Wk)$G$91ZYMxaT~la9
OhZ}Ck&&AYLyiL(Y?aC5g3tZ$!RUAcL0(jW<C3y0Ne}3UZKT$hrEcnx6P3;QALOyV=XvM67CtLgGx;jug)m88l*?qh{r5Ol{dk~7
X89l+pn<NN?4GoUGU&fJofYpu?l|uB;qWTFtd)8346zOwR8i;>Lt-2h27mCX%>B6F;aqbjOxrymaOdlz4f(Wk(OQZgIF8uz1(zV3
rFqyq4i;37((Ik($zr47NcvW&^J#j$jh<i?wzr{VOr*LS&D&;JnqJz3#;=jDC1rfpN|HTf0|1_}-5Hk^R;fey53v)#6U011mQ#-r
n*na*kEoB_i1=Gj0(h=aeJqf5%%pmrU=Ye^P7TtuXdRrCDEKk5830aEawowBn$}kS`kFssCw5<dZzG3OfSb#~q{^wQjl$ViIS2$i
e$QQeT@)2a>PATs;~jFmG3&@Fcbe_Zejyu^n}L$5im>z-wB_VUGk}r%I5Gm|!QjvUvrv{@5-3BySw2I4W_%cstB_FQ4JD*ftrreX
+&EAo=RQ@IF1cRg*wRtAKK#elbACa{j1gT5XbWTv-|`sGv*qn=F`hphxvc2z!neu+%1%y!FD|*(=9ZJ6-LA+LgzrgLUfxDe1HTp%
+mcZ{0Ej2dStfL1s-PjJQ^H4f?Pg7}FNk}RU)0;QjLJyP?mR6DsqDwJ++aOme1U6!CDQe@lx)>67qeUVS6-z;6~8~iq^Zj-lkhUL
TsFem&)+Ykinl4I*!}T-9={tG^Hg`*8@jsMW$q6w8{fzrlm#pP!F(UufJa*BFG2wS1Kc%_$JQ`A-OPUvC0{-T5(iT;DNL7dl@1Vu
EG_A&3n_Qd<&ob@G-$-g6#rlj3qUxUtQ<cW6qpV>89xAXu5~8!ilVL)Zk#Q!%p>37;F-i$QzK-#OdoRSG}Z{tQ*09rR`)hmkcRCU
K6Nw2UI2N<amKnyd|Ft|95&xnU&Wd#eahVUg|2LN{B|1RQOB6E62Y-LA4esV!4OrhtS3^Tf9Wq^Ux~E0OmVDPq~zyr2l=RQM2nE&
JJ8H~248L~4Ty@^2f4MX*JHtUGK(UXMrtaZl+pq*m&{NEFOhBYH{vw53+z1OA>zg<Pijk<dpVT1lCD;}*XByh=j`jbaq%+m_87T0
+`W0Re5L+ybj~x6aQd{CHWaiYkdM50vhDf9K+87y>HmGXJ+&I0urhZ`BH%wq^r^7+1gOf@mP>yz1V=D;Q*BycUs+OJ3RbIBBmenB
O;c_DC%szok|{fVGm>jMVre}yo63Z3r!|%8j0I@M9$=qNrL}<&Zj@Gt-L#499ZYJru|{?`_N#l=q`C1oAbm$2J3ac=KvXDL;Xdx%
qqhc<fp+>Qa_e(=vrSj1fDpB*pKdBJ3n%j|mmlMs9}Um>?D~@7h-h!}irUJ+4Bhaz@BLum@<+y6MR|02ae0AN?-_a{>isA_WU311
@zY6McFlXP!q*eYhO(`P#ymAq>Pf45!Xk8&s1IudQt6&7B7P2ZMOkQXMt+WeT+ZNSM6D_#t%3_8%Ol7JF{1tNI?~MSq`MW!eV$;g
W~)bOeveaQU(!J_hTs)2?~f<H>@HM&M@9U2y=VVtLJtRIyBTgKe*jM}7btq4zL7`K;=XJ$aIaS&f4rLBOMmF;ydtM$#=6)c)nCF}
=Y{)V#K7$JyCSUe;94zWm!Z$>Q>!;|UvQd>DmH)pAEQ`8;}PWlQOGhja<(!sGBLGs`QPixFycG4R{Y)i_(xZUICRS3-|9j6Z|nJY
d0*~dbw`N*^kq-s|E|qK5$|@?*iN|l)!Tg+)Cy~_0WWa@onK-l?wKr~?!r!;TtR$+#uk^$?LrX00-85SMyzXb2ONZKN{a=Qy8W6X
b3e0$;osB!seJPFeROIZ-`#*wPj}U8Pr@#jxHx#19;40c*z4|~kB=KdRheLmd<%k>BmDVaLr)RCH6WSw)7z__Y_r*fPqJ`NU{k!N
ObtNp*)F!H>RKkSsV@6(`2(cc&4?!}tC>La-j?2;7x3AS+9x990MIK#$A1j9i9+&M{~L;^|1FC44*v$@@xRHo|LIGe{vE~|!C}T>
$zjo9Zb=JCHA$>tDFi8;ROTkuVir%fbe2D?KbT>d9ogzw>R9VQNZ7#9!O2kALcFSko$T|wAe3@&mHhCOcF^*_q!8$Z8?%GVvB0K)
#+N1#|7ZlIvP=Iz^k?<o^;i18u0KX7D03)jD4+b#PMkJeHXJ5qUKT>bJM*4#f|<L(p$Ip=N>&}F4LVNQC%mWFORhDc#&5{|EMa%V
PKtNB{A|_@cXhxrH2p2TMn-oAGBXd09!TcER2#fyslcqQITRGsKQyXS8bSHrkAto4KO0W@|8>JTgeZZFzH-j<kKYx(iy_iKE$2Tt
C!YU0l`{X?=`@%8ci12CSFWlC?AOn9+s&x3T}P&G`t|tCdf(kiEr?d@y#yMP`EOU_Hm=II@&;xuUvl(US%^HXp4Xn5x01IUE_-x(
8hzS7ySMBX;@z(~0~$IVUWS1CZ?*0bZoM0NI-di;wqvHwoQZ&q9OX}&R)<@mPJA$gC+r!v)tz&brryg5(}3`ZwXbt4^LH0L`lk^A
tt({5y0tw1Y4d<Tv0MJFbP=D*SPJjm5j<C|98PPs9)~SEV}DJ0orK~)D|q$a8CrawY`$;Sn6{=Iglc8}`iGU|fA#}{pV(UA*O(a5
Tk=e3jfEbgBmJ(;mEX@KjGxdEhOYR8A~zJZnT&RFsH~9xfeXU;nCE}Wg{h;}zkApJ%0cyimJ6)Z|F9`v=voGjYtzH3a}3iM66_|3
-zU|z5+>qg#pi$_>0w(O(gB^_tXA&PM>bcwke!$Aa+%g;3=OmP+lw6TqWgT8Nfrc96+8|n9Pe04TWowGUVtF$?{zomy46lN=e6(7
QHNfWq(6SjbxqwVk%gbX>8zjpRNXGO24XI8hZrtB^je#lGWKk1vCpi&b?0~d_o`9e|EwuLO|rl~3Hw}40L?e>C+V63Fg5IvT|@kY
MT$PN1F_z*p{|}NgY}*e0X~<QjE@^9wwVx378L@rw+QcnyZ>@5i8)!@h@@}2erdq5JYn?-tERhhDXpnLq0w;wptg+pN3E&9BOCKw
+VxyF^t$-fb`Qsa3wsc>2q`&D=2G1if8tHBJqeM|Y;=BfSPJbeW4`ls)@-ay_Lv0}zSVU9m;`@^$QpUFG0k23e!1`WAKqGdQhe$G
@3=4Wli$LAM|aw}V!I4jb4dKQ`A51@s>>bzDc#!t_eRgA`>!-_(*Ema_c+qY{C?*mp<!Tvp#}^7MIB6-LQG*8y`|T99AkHW%xTjh
Uv>ffzn+h(_xFP@Y~Y2TE^^It(TbD)NhOp#>~I?faX!)P<jh3vRP|m&-K&w?m#+h7Z+?ThuDrX1xtYBF*LUZNY1+~;AJ8Vcq4JJ!
2P~tPi;sGBB5SMv>)SU0`nZf<TBqGM=OUGYPvU(BpygKa(w|tlWA8-tH@BtN*6-p&`NL~u<>@-w-}B?+1N^q=1^)~Fqj%HetClwJ
jwq&6%}v77e(2T#I;At!fwDTMce01r#`MC_*+KU?HE#N83%yDn_A$cxy`oj!TLWag-7Hy#resD&|2K+kY>A6ZxtY&6{Sni|$xl<Y
@e2Q+SCxYL_eH6yY1#ozB(*g887qZ08@%;(WM<<{Rsr6e$hJ90{2taq&dVpLz~HBnYxNQb&la~=`-Q$BlM4kv5A*%`bCx2|T(HXT
?rSX^+d_Z1r?BVFhv!B2_UEhRRCjr6jh>z-sBfn0!%$Bu;S5)%dY)bq|Mm4H{^w2^rmOSD(Ui{l$x2rZ4$aojLyf?Rg~RNb^^{lc
frMMiPs_Iw*D?f&;YkFU<6Jq}<>;ycTc0=w;Kinzm(5)*mM^0#Q?8~ceW!L$<DF~sN!!8WL{^;KZWAE4%YS_143rSQO#M+V$IBYY
MgMAlgsx*Hu~qzf@luuWYscvxw=b-3qOq1|Yx7^gx7#ATBfPyT$m+OArITW;5(weHy;NG?j@pRkOwvGRDwx?|=PS?SMchJN@UC|<
yIT6SpOh5r!V{7KeYN~k?e0O`9*jnC+kJT5P`*)JXGL2`tGOk*CEQcDzan%{Tyj3Ecxdb?<#6%V3jB%i?9XID)hdBIQEPq$jHY+N
hdZXn=5cuW6#mAgypFaE6{aF?x|2DGAeG<cV_^)YnhhIgc}wr+mDBE#(U8+x`I-gBNz4gyPM*8}EzjawQCSTU7eJXvv(?8F-^S$p
e6Zx<Rp%rf>PvoOg{90*;@~>d>!@2o!+C@Cq<AlRXZT%{DXSKLC|sw$)s=tC+OB4~qI%AL4$Lj1!=r<zKIkp_O+92jl8umsBcpQP
n;yRE-EK4#I2d@?OJgukj;qsH;UWu%h0Qhr`00mNR()B6$!V;eo=jS5I+M;7n4`*?+Dh%(exI3$2;K7YdbQohc4q_}JR%$kJdS|R
_axzs*iy)DCYTVuC4p;KqgMaTPtf;pY_b41lTq&dzI3B`_t!b;wXW8%l8m!xT9|3@`IUB(WN~J7ow$Y6Ra{K$pkzN8MIu9@2I-Nq
MPX*)*)PIh{3U7US=J@IY9=vb3+iVbCNt+nG01WzPC3hVx5331H1C)3Y$h%N7`_bczmXX;loNm2ST;4UQZ*~IvxIQo?_7QsA;JqW
Le^-vJ-vl5WeM3{ZEm+5ti>JiJ=vbv`P8pj9sFId|D9dZ18*N2ieUDvT{cf8U?-^F+I{C(ue$vZGnq1W+dH}P;CcnRG-v5_c+EUB
8`f7MvT*o4_GYTpz`tg@W}_A3+o%h8;IlMxG#!mds4loNO1hES!zLw?=!twoy{aWpeYFM-T`q3TOQiz`?OF&Gi_7d~^U??tYNobx
4D<^tQ(_M|qI4#xW^ywZ4)|R@ZPS!DgT11WnJ#qOJ=`X>Upure=r7=w_4NgOj%v(GhhFakVo=QWPF3Y>E>5kd92OVFQ_tXN8x%^g
D9DGW7F~=Z$H#vdrPIFD+15Yw1hkVc*D8N(dknU2w=O*AGl^}|eo+G-Rb{uO-#&`K^XFyfqk@ca^`_zXq25DHLxIQ(;$6QsiTq^7
=Bt*L&oAUQ81`USQwBo^Q{>OW32gV0=LOVk&KctZW;qx8F19zp(_gLCw|^|8&jb%jXkcG!?KeD3CUr(PN8i8)kJux8<KUeMv3B=H
^Rx7N8S9CenK|hI`ybw=)hioOYo{~{$!H2xk7(xYVO3-9$1p%cuOYXCV?T_0ej5z${H21?hS-5{=|&3$nPXM{#WitKGDBccqIr12
g!&c@W;?GI#Q(aT4@;8VuOMMr7(lmUd0NjF!y7#--cU-uEt`{6J`Rq#!x*6NQfu@P>Tp$(BilLh%nuCUTov$nWp)ETw|C45x#XO1
BGFlBAkV*Xun8*OW?XJ|G@+`~F==3~H)JieP;!qTj$l=mN%|pfQTC!H?3LYRP^Q2Hdk*M!OI5uyk3`?+eug5RkUJwe6$5oPuZU_k
RX42_iLMbH=!A3v@7_)yrC-EdSKeC{V?5LH=D%(Jb_&nrXOIN#F)ACI#Y^J((3}4Zm?yvqU~T8mNp~sP^*n2!Rn`kwh`{PEuFUDT
AC8glhJN#6`<{-${oq9BZ|o4N@Yr+(E;b>l_((R^e@UrHoGpJ`WCW;)9{9)wG)MntBaMT)0OLvenRl(9=OxKFnKMP?Dr<PmhSYA}
4%G(Laoi4cdo-ys`jL*D9=%ClwNu4#Ng3Dw+5K)C?`<Dz!8<d_gi`g;ALZR$(qr$>@+Dgm<ZK8-x{38Dmr<2(^<ms8N30Wow&71|
<K(YA77J%@rzNJ!)?00=VtW!sgWVCf(5sL(<H`QH)zoBvP4h|^6ZM4kTpI4=_B$y_&x<kREroGIuSnZRfrX)q>Qq6vsO?8nj=`ke
KEKCCf1Bb=!C1L;%D|yaLq@g&5#={2my*9~sfw7D;hTbY5MA_bQhihg@OaRBuwzK@uhv1&$N@fAuE(#u3rq@`do3EQH=)GsqyteO
GRCl0@z#pxi?-5s^|WFND@d)ukEH#uqqGXeMKjJvg&z)`?6)_jx+g;lrYjxO)r8q&1{<F`JMn28!Zz@9*3o2l_NLUT-geKi_3Ns?
3UBK22LlCqF#DalvVibfQn+}$d6}|bB3&oJ?ir#=D1)Jz{UCcx1q)%qx)PHVuZcSeC(0`2xlQp+Uar5v`J!HPymqcAqWj9-0(O<p
aHqI@9wWa_8v7k2|4QNt97;Iacv?LqyhSNkX`8#r@@Awaa-_DFoocVOROCCgKwZA9!@^cKZXjGSTs^p(Z!D%Z9oG-XbUZGpj`v~|
-0Pb@lo{?%$fY%@A4T8P=hJ}l`GSWA@RtL@?T>0E%8g7}>VNMBmF*|h$1_*5OfXxp&|eZ%VFQU7(Pv0}No?I{D7=&Xlj4#`lus9#
7O|U59)8zc;CiH!sxxJs`i~ssQfVvEguZX0_TFoZ4NrVQ8NddhPR(Ns*|VV9(IvIH`=v54l}D;BYw+k6{mEKVT4WFCs%h`QT}B`@
So%|ur(#o~t<KpDlR`B*Se6^5$dNZ!{<D>gH{_sL{kBeNRIDwcEvN9h^zRRR*bOJsORWbp4Cv;C_8G6$*X%}^W+KdJ|5&2G#YQD<
d2Mztl)=+sqWqHd6f|RB7zmGqkA$&@))uxFZ;gU=c^w1%s;`ROsXk2Dy|;N-H>xdMrW%8UkhGLCLQ@EFOfvQjY339s1<`P_3v@kd
kV{{LBeg<W--SH|J*7bRtG9C|OlVmxi9cOmlSSn|=%vH34>n7E%8H_?5biIrQT{hrZOH9g1+B`wkux{Zb)9phi&W$UTA_c51qV=J
1dQ=TgM5Q7UE;*|W&yLEEC=;)+3;U1J$b|~BIp6AOv%fM8Y&9Ps1H9^8e`O3N!_F0jqGv0yI1@issQRLv?WlW{n<rr6_$3@d)nDj
!8+rL??Y7;T~}db6qn9A6or`vjkU+x^5*iQkGbPLcUcsba86!zRXkR$XaH?@{BdL9Ulc~|cf<h(fX>})DK4AQM=~?WTVg>JcnR6;
Rub<$9V4Q;tXa0%=UL`e%5<zR#2&E3s1%;g!tFxNf-DyEDtsV84OT714?UDYslkilcvH~kB=?Z*@w(2V#*xjvT$`7z{@;Sven(%}
VAzl|aDcenvh8y4tl;X&K`NSw`OgNIJ1{s6%sd7{jcqNFKd!a9>MXinoe#z=MK><??&@)$21#S77OZD56#}Tg`{2r3H5m!6VRv=S
KcuEeUQy@knUu;B9S40^f1ZN=fPgsVMjLgFWOHR;#~u#c3A+}hm*C`~Q}%p-e?XE0#R~I@<O>5({A@Etsg#Z$MW)_s(s^i(!L-L-
6C{Eb@PRBMO;zmLnF=KFlD9N3mbQvMn`h!$S#OiZR^`BbUEAye2G^5%No$^c&6|{rt4NO-Dl7NJZT8Wd^0JsY@G~%q0;>AN^N<J=
IArj;PHu$S6kRGynaHAbXSvzl817(o;X2{lfrGBv@b-|3(0L#}d{>U+L5}%~`ISc9H|pYWN!K3(ucX#2>%U&(cw)CAZHDk+oUt+M
Cxc$;N}|nO5ltxTQ=MNn%eo@;btG1N)xI3SS|JqSXQErmD_vtH>yKQ0)$a<LTyPH>nGW@*X6WT;JCs~&eyAPltS0BBbu!o}@Ur~Q
^V}$8=d`4vg(m|GaZ)Kxr)lyAnxwJ)`jZt||3W=UaDo#G*@CIEw+PV#LJN&65|$rJ%<0M3Hb?_<hwY5i0p5bNeXxpD&W7}e!2wSg
EMg>N>~X+*OA%_FCbBP*#AZgh^yAqiv{T+Nz!C6xiB^RPd?5LeDy<rvZWK@YOpQEbJ2#T$pq-4KRvNQ*lrgoY)(*I{KdFQlg;PIy
KI)#}Ns<_QNnTH7x0Yqii<PkPoQtX3X-G?|-L47dk1w;IINKQYO#56-riQ(PM?k)EZU~$ZP7A93%eqT^1IdgH0R@0U=D`#x%>QBr
w88Hq?o&HQ-Fv1WztMWrn8Pi{kR9|M1fY%%!pw``35|QNo34yaPSH2KW7#8rN3ZZXl<%a1WD#I=@D%DR|4|;&XAaj&9odoP&90Em
OUTIaqp>hy6ukDZx38hK5K-3~&S+v7GlI>)QaoV2qM~3(!VE?fe}9dH^NirRl|!8pUJuC&#C4}6)fX#IfZV;!HxuT)q1^=oL70T>
ftm(03lz)#lK@CioMozmzUhu^ABCNcqQ>yX?|@g0d>r!Y*XuVR=JyCn#5lad;G0_bJ&s`h=!CP0-Gx=Fd(C64BwQ<p;!NH}xn4|p
R*IjSe$<j8ZZ!VU6mlk(VbG{x%I5Nwmh+o1lOsjhRw%uJlVvc~;%Vi2K?x)LCObbn5O0S<|GM3sGx9dIpM<fGBR`D{e79zny-YFx
U6|I9h!~)RqzRu7wgS>9qQbld3*v?7bs+qK;ZINxw|1=?w_m_ih;2e?<i>6B;qn3APlb&^^Q$Yous}q2hZ&>_XPPCRGq)Feazl0#
_{~<wfkPn3M5`gOxP0c3>91)BE0x5rTJi)qtIt@iTC57J+MfJ~*?Q_(Oq1q1kfkpg#v_!|BWk93=(r4n0HV`r?)6y+6z@>o>pdA`
7v+*t4p0hD2ag2N26ci!1ws?UFyr3fGlR*2j{W7QVue5&>eF;&-ACT1xeLCB`U#sE<8`&G515WQLB(OzA7oZReMO+i3HKoW+CLt^
y`Q}?)VC0C_0#%F1`~ol3hRy`P=^|98mi&ij_NeGk>$_xrEFgE=l1g*&W$<4MP6uKHL_|=21kc%2{{J5Ww9WRub>u?s0D%hM@X3Z
m+>uK(Ol7uiN1urUK(zBP@^OvmIm<$GJtS_;OxR$f`SCn1vTfhJ9Z_b76wuFkMByr;Iq!JjTAUy&oZQQR{?-*_GCTDO4swE*^=6d
l1k8)1vNh?Ln-zqA8w96sWd6IFMZVZQCG2C`F>)*{!}j1D&DYYGvBsprg)%gF0NZZyZZZ(?`qhw2254YD3sAg5gH-oSQ=jEV3x3W
X(SF}SL3IIxTAD}ki(Jxkr}Nxc*va>su;rPMjCVt)(grCVhI95421x;8MG2;BW$wkrEpIIU$9}6wx@w2m7tTIR%o98m~N2nvfA9{
+!c7UP(Q>JdHv(ZuN?1)<x9N22P0hWdjW_pk6?f0#_Pz#%oN-d{0=73g4K$in(ndy<8>q0SSGojlsj^u#SC(MS<A`p0&Yg*BgH1L
x>-7#B;dNwI?Xh+^tQi0S_9G@@~{_OLhX#G%jE}!+SpDtMr}Qb*%!`8ETL~mh+&0Yv$_9@2-7COy&=6Je~gU5{tAcP^A5$tJs=21
E22ryLdy9u1bGm!&xNY3cNe8qOz$jk1j3Qvzg~a|Sp_w1A1}P^AQJ!QZ>uCLtpF2rXa!k|6#60ogEBG;VLW`p8rrHfT@rE`c`;|H
jEaq_Xi^zv>Bx2KB^%~x>#*%lb*X+as)<~gV!;70&S#v;9k&GMl@dG)2}RMu-EWbuoTs2vuxqde(Cs(|d*}~Pda%?$+g<T8;~(fv
_$|vUd+($8NZ;IX+mYo%-n%_}HM`I-ER5Xy7W;Jb=yw4a0qbBL2~NrFLCs<J^8>>so>SOI@8&;-r6Ue?M03NXBs?l9hfGH#adt8h
mj^wKjTPrDS-B|KkL((VU)_uigBz>)YsN=^5tiZBDoJ%A)F5<SWAAlm)INjM0~dM|<QWYJfs;~1;a8!;*{LDJf$^YjAVp$y?x2N1
-=Oh9?!ocA0)f5}#=Fkqj19}}P-=0EgM%jJZK`c7QgO-cUCwL5mlVx>cNT1J__4>l<B^VHb)Z0Bd#ag3H>IB^Hfg3Z6G!qSjROGj
_CNmCaoiYj7DN{1bu8$m<O=e^<elW#3U3K*oO_j5O+zaLmYyX`f9&S;_qc*(if4vk3w652fZnZ!-dL{)MrbYQZiFnToS1h6{P^r}
A26rji(tnfJ>aF_9K?+22jn5eqFIJ61RYP{QBICX5q*Z=M)CW2H}w!b6DDaS#;npZ$4ZVr!Q|x)4rNU2oh!{Zwl3O7yx6+7e?j@e
Q;f}fwzH7a_)0Enn^j6y_>|OgR!3*q{T_a%awYed|H$CZ_T(?%`1<3<4Xi~i6~Z|vfQu^(*GtlX{<yP4A@!2txlcD~sx0OP!=w|J
m$Ed>K(fmM)dqn8TLC==p9T#M;tIMK&e=Uvs3cj*4=^MUPa<=vk+2hS7`Ys*aVO^j-9z3h1+UG7AQK|bE43}MFWf46XTxG0s-n6a
0Aja$erYj<KU3~_OBb@M0CD?a;v?tjP%}BSlfNQwyI<3X%yn>tDE9RFqeD|e&2Gn9lx4$SGxzH4gP>{-rHsXDN7p~bdZN33=Hg6y
K*g9-ZVfpMY&tHJ>KYa#<m@ue!VyDy&IMs3*@D9nRQbSu0S}>?``7nuP-_#wq*@dQO$}Wf$2^hy8T!4`&cqSV_^hDYBUEJNOSH}q
You`W?Ju;(2ofVk*^-g5t-EJl6_N&}U+)b1ko&i#dXy$z9UWZg*G_G|&@@c8OtXl->A$>v{Xa0WHrG+g*zA@8^9t$#aitR65u32t
6tK7Lw5NyW4avBOi?V|<zO3fqY<Rb5<H1!>ilBDjP#^(d!omzU>~)YSFr0jt!sa4Oefg1w5nKS#Zqe_4VMppN^gU9e3No|sq@Kjo
#CvLypS)MdR|14nb<8X6u&Y!&eniOv8n<L&OWRDoWwK2wDIdBw!F6+^(r_K#3J5$cqe@o$!-(2(n$Wh$c2ss)I$^)<r8(haL+U3?
#?=%HVfNB@SLWsYy|yj;yy6L~z-s{1G~(PuF;PxEutH!GqN#yC!ev3X!l29qtMJ7k_JQs}9(-HDyM~;efPM0$z=onumU}|HF2dfR
*?m&7Lg`v**)jDID4}Aa{Mfm&4n{|IL4##c_xyLMc>G+zOKiWgL%!z^G>T7p9fEAa(s)yv)QUP5hK|p->S2ug>9&nj<qNS3k;?u|
YtSKyOviBZtw2gKFRCOINq8`s+9-=?IbSYhIN3{WX|JOOxK_+qM}2SusL!h=9DeKvj8(8EzU_^_v<aJiyr_e4S0P)$YzbD=mC8bM
qE%>VfionldR<X7k?%iT#%?i)-H@BJQe~0dj+n_O`CAd`;Vcq6!!D+hVO!u7y&DIkDU9ad8;%V{R=-J+BxKbDGBva_zXHNZ7F6$N
+8$FiQo&P|qG^E9(zXz%6V0lNW50Y*Cza|q$w26P=n3{XI$Arc3%`jK-Rt*g=QI*?ZUj#)%G7paiE%6$9C17`P7!(GGogVV+6e71
6n*!o7m0b<9H;H+@T;xdAfOk)q}vqJBx*^B7}Rd)&FNUe5uMvkTLawVAE(DNz>{767ALBEO1K{QZ*RJx4MMgaYFYR%tPZL|_P45e
iR1#isAgPyT)inGr<47!;hd=GUu;?5Y;cGHt|cs66;-FLdqE^v8AC$-D{3!u_kt(*3u)V8SZ#luR32zeVSQO2vKH)bcoKw8VQ&~`
As1oMLJ}2}VDK|RbRfRtl=z+t_4CQ<AKQ51V!2P91G$A+lLTmpM||(CT;IsvC|5Wo;n=3CW1F*L-L4-T?|nx*$!8<`{muuuDAb{i
^=^)4YhY$hwU1~YlheOl`5t<P2~<m8Yr!97U6Obv9)v=4<7Z=6Vra4omG*G^2!s5R?DMp1#TD@_`0r7s;(fCmhvy{ANL2UG3k*j&
ZZwoYN5RQKeh20TN&c-?NG6djh&Kd{6g)(?VDW}JrbxZ8EaG8&9E3{BMJVGhzARf_(0rJ9(5hKOAh`$Jr{RYYPGlSa2MHe*Z~eN|
Bj5boqvpO4=Pg)GZt7?IBWINT$06KoCLwZq{cHB>oEoL=rdipha!T#VRub?os`c^(D>R94F*)&E)!#<1OP>AuynqaxsTqnsqM1_Z
Cyrg_rf^-@=TNWkPhd>oYJu7!Wg_Ox<7a8;2<On1VR;fSydDMi`5|>=Z8|UCs5pZlN!c+4*(LNv3WZ^_fQ1O%16;XdvSZ0s%&O1J
6@vN^;<RzTe!yd)cff7mE5(aLO5xFKpM~fZDp%oOnFeiwfknbtH#P`d+|rWLt5V|ys{?7VQh%j1fQt^KdRJUJ>YE5-%K7Kzc1EzP
y?_r_h=h)81(~bib<ujF*$tu+xH$0Vzid(AcMJ?TL0F*6dFW(VZZIk;$LPki^GK+WQ8K~Q>z@g>eIc|^=RDT<bz#~3B3-V|W9HS#
lSxc_jw)SuLW`PrMC5=OH~ykP%IpihOP%Z1>F)@3$!+`(a(1qL-$mIWn<c6#3OlDu_fOP;KZ)l1>C<=uvG(Cp^@`0K9D)^1r|FUL
BxiRLpeKX161^`<HOQT@w;AhFwB)WvLit#vQhN>sjl=>9*nK>^mX3liINVdxFsQ<6b+<PQF!lF1=Kx+@9~>&u#Ws3kBFZhQ-h2Z0
$rS};_s?D4!ASEjGa_djv+^}Gg>;_^DZq0<S=hI3ohbF=>+$>43<EKPW6g&OGfx%WzR@Dxklhl+6lpbe%TEJq7|t4w8kWo$ctkPp
nN^5t;YLj_j&pHOlTkh`OW{~gxu&duA@FHN^R5!4<aL;fI{pWjL+CctV~8*jv>d^Z>p)Zm4h4u&x>0CqB71Rq$wDQ&(-Ry_d$!yo
713;2Uf~`^FKGeMi+qc=aOQ0`sB|NHgRPeOid9g8OuhxN@u?@>u>m;AF1bPnL7TyQaz3zJ$fV$Y(TV{^$=M>klsq*Lb`x!D+bY3%
5Y|+@#@GM^ZLx%}HlWQUjay6uM+J#4L4yJm;%wB0c;zd$K;$J7REB$^YcNRPWBx*RCF-+Lbbc1`bi$OvL^hBogJg$5YabRNjG0t}
S9P{K-9VG?i=QNzJEtlBBL=Kw@9g^YLa&U~Ii0-q${v@V^c~HImTEZXy6;FvAlb|1B@dEAH2j%u2iJe;i(#H+Z9Bh`L}<V@F}X<g
_nx)$By2T3r+h8z2TL(-^Kd5=GPt@>1s`Ff(v)(k)Y<?piL6;&AjECmDHvc<-q65gae;KqIxT~n2?66MOc$Xx>`|mwI8`iFI9H@0
UvpIhXMS%IJqJ*@&w^c__)-GVL8iJ*cJPNJ&W_q$jV*ujeKN;>h@RU=fG<nTL+E7tC~->uY4VWco(uMGza;7!^dXm`3ceB{x3nM*
KVApThbp<)ty;UD084n;#jl)NfWt1nPAt!GJXAnPrGGond(ykPw}G>QhM)Jafu7b-{6poC?9Z;gp#?L`1NPw#qx4H}IyUvMd*4Bb
7Zn^-cUW)q@v!Q^623P{66f4|n-o|VF#M1miCq+_ADS|pZk$)dpHUY9F)ow(tzha9?*cw}BP*Y|?{e|fKn)<xj9!=ChfA=5zRVo&
HT90|n9n!iJZ6KMh>d7!cy&}8_M@2754Ez}mE3ujhurYmaH9jZ1EZp8?j@!2?{akOzD(Tl3FYU3l?cltXmI||^=>A3?%YoTgVyH<
n-stx0T^t=@ToF#LK#ZHp8O4U8)Odwqezz&zlf+Z+ylxnz@7gKP>|}Gmm=3L{+M6Z;m)GY;?aiKU~7vCec3a%wR<~ll3scLaoL`(
F{Fs4*~J=~EFRIt(^ENA16njsuH~5E07Es&1BNlA3h_tqPlRzwM`Jw%__F7arnR<1rfqO~VN7ngTm5r$Cx^9Kz(Z2xZNX%Im`ZkW
-$`a#XzR8>?9tI|EB762TKNmnC88^MMZcGT%CAu3wNWhc>DOQPkc-H!FfD**<eg(MisqyprC*kcr_PcTE{j*h7yLemWs7=eA}6`7
H<tlOr4%;-w`p+WU2^@F$}t`_Gm+O)PGRKKj<NI%KhQ)G-?9Da?i?TFj}YCYVk+$oZ0ib!_dH$iW$w}MB^z6LR*E@u7rqy^qG;5w
Rdj!C;-nIN&@!)lcQ~Yk_ylbtUp7ugyVAQQq+F?l2t^S_SP26}wUh;^;jQt<V@i!qH3@3~-<gI~f~3Edb5+q#S9Gf<f7{1v;wS`y
(`CI!c1|?rVNdst*J3GkA$c9a7!@uQ9&LvRg7-`eX?$>hHG;K_W%NOdbqqL@^%tW2DjRP-_d#k6;od|tf@5DeP#DCex5H{SQ{42q
_fqYuSIsMXFP*EDDLf!0E+}$taSZ~jm5oG?_+0x(Kc=F}35jVb@Lu*)Yz}n~OBy?vJela5B-QQIjX0g$2xEggAx4R5N&H@D?QqVR
*yLYh$R-5N2xJTBc?o&)y?zFZG6g&SR-*A{Jio<y%f3B(n!>33>?ha$z6+dE3Ac40Et>^8%9FFa6&MFq$f@SX#&#DevTt)qj2vl-
RwGxHw=ia{w@kfFI&&-75IM*#e3vcRRHWc4$J})HL9Mxcv)_u%VTgoVB>8|}uoi{q%H+s>{n*@h&LyVQ?E?%33}K@(Gb-u|qI8eO
rtmF#zJagM9z(a%KcOr1jQ9f;6`6Xp63#GbKNz|W(=D@S*z&LpN?-E1hpw~!<tHUNz&lXc8kRn-I$<EhAR<DXD7r#pRBdOG&IHcw
);rOuI|`L+<gV`=BY>iZe$Oaab$=VeKbT>ArDf@E(|0_*R;c3hkAJBqeg?)9%^$u5VDB=QPBCgaKUJHM$&{&r)0R}SG6@E%7pJr|
9LZ9$U?LWGox7^yJWfqA&UZSSCjB&+2bf0-RgRECUEf6z%DMd0>tW+u>p~D3HEs&bNBrvv^aorzjT)q}>5LinVOa<e(nR!rfKxm`
IYxDk{lsM5Rrk|vz+Kg6Q$x1!N|Rr3j^oTo#qDnE5HMDmTt9Y4uDf6LlDv%QWWK=pDSPGe=q@2mE@*3$z;TmoT6qmOr{9M>BZEvb
5}`KqvF{y(l)o}3&d#I_c_p;2@@6U(5ipw4h*h_>x#B}D5PusC@!pM5=(Ww|w`*K)kP^BVun=G;oVCd2Xp=Abq{Jx_hop^TiZC3;
kHmx4A#kbmG7<UrPp7r9T<fyHQ%uh|3|DQmO>6iFlk7`|r6Q3muB^OVXC9WFVgvZqnpIBuQ%Z#Np}6n|Ty*rBW!+g9hXckvS*(#z
a4O{T>q=BaH^2w;?vuZW|BZ)$Gp59qZ_w7lou!tUZIil6h#rq><ufp1)&-GC*KvtX+I5|8`nf}sl;$3Q$W7mk)~2scii|7@?En`C
!-JiK|HkKPjl<(>@bUtqR;+_TidT+8EvqJ0AMqf1pr9(c=_6Z&nC3|4By)FwQQO4%-tw@7Yn9Q;W~OysrI9f{xfzrH;Adr^noIsj
31T<S9nHf06p-l`SA2>6#ru+SDG8#RboMUoI(`9ZFyu4Yy)SaFxvPIFIQ^O8lNmvWy+3xcbYBbqvmc$bb4FuFvX?9AJn&kjvP!Cl
>(uF{EWrgSlxFWEQWdpj6gqK9IpK8MvckBmQ01)FS*2G=Xwf(7b`El6jiIyJ==KCnCE1?xq_kr#zW9L6q|w|AFshYfGsTy2k~%XX
lqofle8hY5V39MuYQiM%mwK3--}07a6dt{f>edmA|6gc%r{G+mZe26Bovhe)R&3k0ZF|MGZQHhO+qUr~{a@_v-shZs*VXf8+|H`E
M$P$FJ@rIDqe5U#%z`IN(;h<e&58OBV(Ynsl>{OQW*gK9+=L+gAT@Sd`_z6|ea}ibf&55NO!kgv1pyaS7z!VV6YGij#dV_b>L!$;
mCKb+U;eoinsJ{A#>#h-v7RR~t{bykWMHml*=6gI4JM^1(~*#^*Oy;2%N@5GA2`)~+=6+<+@;ynw_)H^7NRjtwxbJ3t&ifz{EJ~T
qn(nJ;L5PWJriFo<<REGp0gTfF}30unLDm+_!)oqm=-{L5#Og~^r}r2i=jNi{7|oPYp{d~O_Q(Z#XV2ihogcK2z3PyDe5L}h(0no
Qu%Z_hZFzW>Q+k6y(;c6Mqu7<H_qnAsFuZ-(K!R`Xn*)uldI;W_4557cre;A<Et^4bIM8gi2}oi4wvdQr8K1_*}jrPk5i4T0>9Qz
!MCon(Mx}&WfC2o?}V(RV`O@8#FM{KGlQ0!_QZ2g@k+?Kt3bI;Tv!EO><_W)0gI3#QCXnf6v;87DWr+KDa42WW02rhU|z6DFdbr<
IDHI^`nKX}c^&uWF^g_+?{59N$F|ExH#Pmzp)J4=uQB0B{D>EImBNFfRtnDb-ruZ|EhGm<<}2wmb61VA;$8u{&7}NUUsGzNU^4k~
i*4WWnM<{&VxYxQl%!a432oJ-G+~+2>Ro${=~iQApmG()L(}iUU_ispUd`Cc&B`W`hi`S!`m@k}&C+Q4(o?GU&=-xkl4y}+ky8o3
gLV;jB%+k&c~X@cQ`Q|$v5jigs@;+`y>6sLyKQ54R2i?Gb>cbsiHfA6!_t3A>*n8ct&577`DkDCMMhzDmL^M+veUOS@6+HTe9C2I
>E#rg;L+(aZ=E`;o`n+onOwQWh3$=XQ>(u1TV^^pli^{Io1eGGpITRs!I=kkoU>Kfu@@DBnszm>j&qTp-Rzi*s+%$;outphp6b3C
4dsLb`D@M{|4k)2?Wm>7X76UQ&hd35-;RT9rr~Z*`bDq3)m$KXE6LE(SqX2eGV^j4*rv)xbWVMz*Aur>rYG^I3-BixjgTf7WKmGj
-4XT3E-53a3e$ZjpOL1~D%syZ_L=pKC-&AVU;QG7$FH#&IV@djG8z1A9bZaqTdY^j<CbHc3p?8td!6Jiw|PDmM(%&AO1!@-Ld%YJ
Rr+c@ls`+)`+Usoq*s3z)5=_nX=MW`=;Q30YMP{~3FsK;@K;0BvSujslH-#+c&Hdnb*;()c3#@#v|XH#+3dW(j=&X^g&akseJX0N
)i%1Gw%~=0MJNg@dM|yIm6u^FoNRm6VpeQNK(1w1t1I@F5}CNW3A-J|S5L|Jx1E;WrI62XFS9pSS9#owre^c|lLLrB(?sj@%LC3V
c?dRlh*#EE7uooGfC8E><B{Q}nzu~-zkW5KtDP#?Q|@W!kw3@$b0cRm(<o+zEXx;ZH_kUCuUl^3T%1SJqir&huMP;zbtHKj?JblQ
$AT3l-)f?6E3udAZ10YTo&8>Ap|bGsF+{Rwnaf9Safr6NyVsnC1|X%Te$ozCL#qL;?{0k&d`Yp-vv*sozlH*THQ1XyR(m!YhG50T
&fH?%Vp66_rtNe4%zu_XC{C+R-KYOx(_jO5P<U{8vlyFQ`@8H1qgQq)I&bBFc4MtyY-??Ol-Cri$`LB7>HXC^+l%|&ofHidswu0>
i=cFUdOe&cVi)U7H_+8-jw%UOWpK_k`&t7wnoYVb28&baYT7pant!uA+?0ln_ha+$c5;5X#$0=@Ci9#erRJAsl!tJCJH2p>KW8qi
&1kPH{;WiAoVrf)H}7u=Z5r()wn+CecsG2nNBYu;tAW?xYx-Kgq^+o{{ZW(GWb1A;8A&rOkY0(pfJK~Bj*dmp&v>yWFXFGH@YniH
7RU2UGPp_8s%2FkW3ZXFlBm$vDl0Eq^;}(94Y-tFvA0`adatYK{&)zUUPZJ8MJ-8kclB_!%|_YY;lAmAHfQPY3GcP`wFM-A{z8<_
eDgLL-Cr0?&KD5vR(CXMG_g;w&U&(&FF0&STyFn@{;zZ_GVQ(j|4heP{vUL#Fy((i(V3<y=<}Vm5i7I?icz=p7q<`>w{jP1ozle#
$zoDezzGQ87j_8<7YNAr4x{b-x4cKgyI<RPd)a-t53z4mOy-%HwUwbn)R7EQKt(Y%X)P2*jOaz>i0mYP(2H`i%G%0GsyedDVs85O
rnI@dH~4nEIW;=B_;NDdJ2uL}Lee+N1IvF#{%y>Z+0NtYfB$^_lF8A-zACAomi9pUcKNZ%`lHd3`C=y8r7_~~ph=-Q+!-GaTpPWC
SdQ86SSFaank1U&7>n3EFCp1IFO&~pnQ<A28GdYKZu!k5tlLgWuOre7lTCiWdvV=#1uQ;YZlBiT4<+;$ENiZRwheu6{nFLE@6}<N
^`-kg%9Z%2pEKI8S8P+U&MeB@M%lt1!Q{V4I>Nebx7xP&FxIeSF0!wpFTSpt%*QL$DKx1|s~M}5E#1!-FS)Itvw0Z8v7I&WHJ&+j
+$Y}~!`DPuN_yp*s=26zETXND?T~S*@X)j&@Z$XHGlc=jdTanEugcz+D{n=wsq$Uu$l%!6DiO~MDFbW_oV>Z5DO;zS{W5OPoGz_w
gjN-k_)-LD(I-8}rzS}zSEeN=V8;M-i<IhQ%jIG=bC+4T-3&Rc5N?-tvv;7NTM~Wp?&)@Vj*4cBW=o}uS=`c`ylp6c@~*G72$tI9
w*~dGQVIx0Zf6`2nl6}a7G{+8BDBC%9|Ro$9&t^7sQ{?IEz3*XWNT#I$-OB(*#=qa2)#&)h+v^hAzLA*5zAq2;>lvE({1G1q(BUD
j-Rmi6Ph;YnOI%)zp-!tdnYz=2)61YK}4pim$!HfMqS&ty!-EWR5$x;*!R_Z#}ko7n<wgK7=OrShDb!FqCe<`&!?{2^&lN{w1ulC
>tsq2+N$Xz+1CiGXnRODSopi<hmi-kC!2@4hxR+dyD)fFaLY(EnYqa+nvE(5E7Qw`Y+AKt_AKuSC?#<Z>M;vyB!pC<RiyU(XCe9i
R6rNYS#jJi&)w_Y(otU49%iOkmbZJBYZWqC@&>e|+ro?BEuSg<ryKGqZK%{{RpnSDe&cDPz6c;#>OJql$Z5(km&e<L-2}1`wV|xZ
n`i38;85xKW2B9&oQj%agMz!TxU{zFYb$;0b2wq?iuoV^C2<1LpPQYq#?j9)x3Yi}%OBNWK%Dw7t$jaW725^VJ;NcfQNNk45uxbX
oL<XHrCNME*goN^RyX4#Q?ODkE3zOk>$zq<ARdH2Tm0V>jW_fau`{JI&k?mSoG=b(vSSQ#3TNaA-XBazHh0Rrpn1dwOG{2srWVN@
?IV;c$uh>fO~N3oz2vCp^}znhPjZX68Htnc!O<1PE&h~%MgNJq$2WEL1#`>L<4zD9e>Dh<^<KJYOeoCfDwjC-_4;y_?o}&=jRg6`
PfBXq@tLei%VGSPz$q6Yd2x0D7CBkT9pRUp$T*yw(CEKGwaEwAEC^X_VI1-i0)gih%YlIrnPv2)R86*hQ<-)07V}r{A|9`T&|)=K
)?RyS5qbQr?#y$SztHU7dtCTIZPl2tV;H@MZR^X`sU{}oq<}~%#Oiw^=fdV#=GH|^6?ip^G$(Xfbc6kZlW?;YBbbu0{G9^gQX3+B
63|5SM2vW$aj^-%#44pq#kj>(7F?FL#v_Nk`>F6mDGKUd)v|eW=3kS&L;CYM98Of4jL?L*|7_3mtrU(_UW~3WkB8gJGh(MFAa0>!
iD5J4`eF$<V)i*SEHc?A>N%}WT{ub)p*?d`GjrzZrCgb6M?yMc2bS^4$NM!VB;_GAHMcXBIJP=OBu^uaGAuqQK7lb(A@rQn5l@m6
o9cv!4HZC+O7jJpRt=;xEj;@3QF+>3keQOaB!1Vv9|JWooK$_2IEHhmR>?O!e4(`8IyN!Oe+-w^$F~+wk}ErJG>Uber9I^oqe(@3
#u`D)#V|irHL5r^IdHCEt*ogVD^09*&S}pGNk)Tb3{r!vO3O)q0gTLK2r3Bw!=y)<3%LuVhvWw|z|)u(9`YQVo#>T~Fv>HEaC(7E
8sDDOq>!>y!y411?Oydv1GNzzCDBIXQ2l7rc$11fnh~Y#yqnj3-us&uvA64*!wIO=oybY}lX<>q`KfrKOBp}#HOhdybhj!y`?DLZ
)Tak%A`WA%IH&Q`tVR0kMK0Iru7Yr!LE0>W2uAzP+ph0Gk4yw5E<!U1Jcio_%n-Ame9t@K?qq(c;{}i5kKn~efh>8!O2$27HUw35
Cl|oC1?;gPI$_swYP$Kta}x*9C!a_~Y%7sJ{}E3C;Iq{#$GWs$rt!(YzbUu6FJ~nipWc-2j$MX*zj(U*Z8BtJTK=dBB+8>jCUF^F
dV-573GL0vOgW4VPC17aq}GFs#SlW^hJwYr!X#&31ySSw3u2C`9&V6xpGlfg7%&>YkOe<LM*)?fkUFNIyb7BB#5L_{(qjc>F1<c+
O+{bn_967<YLe_^Xqt1oe;Rn}ufX|1fA3>e=N03nXO;YY6~|D)CRNhTc|I{$_yj83t%J8ls||n0#?M2L%7n~<igi+Hz->%hYFlhV
+C^d{-g;Pa&}>{~9AWI$KgUSUbbkPUZ!=AxfgVn>y#{6}vTOpPa^x~K&A@^3Q7po1TArfX!Vrzz`cXT>r%U8g2f364D^q!&nc1Zh
iee_B#^d%O?`l`|^GB~qJo`^~(mY;V9^w*@u*^=JY!Sg@WFT`9>L-cH_XKY-UT>EFBBYg%Do=_O(!{~gQMaL@fk&~J(r}UnirN0s
;m<(n$S2s`7*+t)poM{1z4baP1g<j(Y;00oS`;Z+K}mV($N2ap{X`R0FuiK=dTD{3g#p{i@X-j`F#)Kwt^b*>+<QfL&PUhJ@e0bt
>hi%X*_nS4^Hg3F?6~2#*(S=K$?)58>^?-7R0~K*o7)4P;b)!5PWO$0nL!Vx6$ngjV)5X1cg!42hW&YFIr&6##6`lWhj%!AHC{VK
C^9XI7bJENP`-VET)hsQ?zD!DjSd<J1F?D|ZzZ@FxSDD$TY&O|zy~E;{ZCNGOVpn?QGXK^D-`otmkQS#tEf%(vW6|sVXrB@w~amR
tKY!3d&Te6cNsr>*Bis1CoIc6l`NwkqYkB9LoKE4ym;z8qcq{HHgYnq;L0>7Bb2j151x-}DjACAJW6wkmT(TJYsb2JamG1D5CgM$
iE;FHOdkY<e>`DcgXjCy8ld4;JU&7yO6pQ<omQtP2oQc=4MH0-=<&C`73F}StNE%ahoj&dnY+WJIEa}T-kl+%CMTLJZvNPYI=o-l
l(ipH{Sf@O>-M_j+0W?gH$H2{nig+@MD0{3<Rd)VeUc*`3tOA(IzV|h0}WLy`S|S4)arzUw6{cnbf(;Sh<*%7U`*6R+yXS+zvq7&
{g{Nz4#4XODDWr!3M1FUvxB@8>BOgn0!1rEC|<7t?BZaAO>a7Se=G~FtIh*o6B(ze{BCL-4eiktlT_0t_WM=l5L@ULgtMYb_i%rq
@1~1R>^EUUg@5T9PSP#gh@SBQr^A=CiAOfC$Hx|<`F(n5auI4`Vs$O!DbS{X5j3#Cc8Lv2>?6x)%0kKg;4u$c4mypAd$DxJWT-*N
Sy0V?!~${oa`!yLm>7usW0wPhNH!=B3BRQnX2XVWrwb@Qgy@B=#n{%%7Cq-^*Qh9q*y1VpNxwybg@Sd$-`=kx!^D@PpSwd9+cRgs
A}8VAm03^9^Sx7{*Gd;A3;(RtrBUCDv>vvqdqk=zr~CJEZDQF{?cu~(b@RT)ZKB*Be@|$Q0mA~~Pg&U+#lRUM>~S6eWZ-R~fIuJc
x_`xj<%Cl6+VME+xK8k*LD~ij2ORs(C?AOp%G%8J_27<GP$klrH00Ld*q55<98O+IkTfG^#kYONbnLZ=wo7+3I8S+d+O~UmyrH_D
JAyx;ccVo+c!!tYSRXW=bOr}Dxc5DM!VL|bFlr`goCyXvlE?xFmS2Z$BeenlPHPu?o@o?Of1Kn%)zm|EFZCX24ke0N^w@+@qQK}O
t^$q&uLRrkk@pc42*5y51$KpL7;l-fkj*{Vg8L+v%C#<hHMBdv!LG=v(Ra&PupBf-`~G>^Li|LWN<U1{dG4ulZzMjr`jA?`zM7xC
t_@{52W{>A=0866Owj?rA0<r99Zd~qooIXKIstPOd6W9!q1dqY-z3X`8eT5kYPxDTFIJ&sn3Dhe{@!;uG&Rt%Au6iI*&}@8F+9ki
1Zj0R_^ZJaLFhpXg0%h_3n0%k%oD9cUdArOUPO9?mC0erNXd~2^o<Bjve7zF<r3-Fkmt|YC0sk)E&RFXy`+pF4Qo@W7Q3F3L_D}3
W_@{FJe~eIs`z=?%o+P-!`$G<-y6}l&aosowt@at$=D$<{0X)B(yG&aAlW;-5%n?k$kfl`E*h%*i0G|=XiDsT4j8B3bC$DF;|rC$
WPY?g1UiQ8#tEjyAk)EFeJgf^hk~(!j0N%(oXRJwhgQKOL01Md41gpuA-gHYEpRsToT4JkC+a0?E3>MgFxNBkztcO@$K6Qh$Yj&y
d46~@2iT<v9w#55SR6fK?nca<%+{;{CVmZjJ>j~?zIS{+PD$<WtctG3#$CqmRqkY@#c~`zd~(gX9KY4pKWUiXbiB2nD1BLDOhtt*
7>IR!Y_k0|G_W`GSow%zg(3ERMX`(@hTsjQ<Fy<R!=YHAvO!@2{Qi{=SSb*}*~|EVQS4GWg$;)+rXZw*WH-h3smiFtYO`stO;qn7
?DQ-%5EJtdkuUX)Uk4c|`=8yrXGL6t2e2jT#ulZWVXgtYr@i6F^$`r=6Cv8)wcEMPg~h(Qx2!>@v6e!G1$r;`ajY>X({)ElCi%(Y
jlNJX!;k%pN9*({@v1sXQlC~F9XQ-J%`-MDttIRso0FhEU?A&hTsp|FgBKI<KpKJ4fv^WC<+II`YG6zT8%BG^!Vgagr6$ZPpe&rQ
`0wxUn<Gyp#VBabPq5~+jW|sCnf|H$5aSAJy)SI65zG&&>2tKPoOKj+(*7X)K|7&-e4Wd=<DC@#=3U6U)V`q!WZ5U$lbf+R9vl`~
0WxlLYZ8H9{o2^RRte)MnvYMju0?jcHGA=*zGRNnRMH~8^*O_3p?!yoksqccB^!5_$76t*g29Ie6;A8#6ClpV+b2>ui0}ZT1rs%r
FqAW3IMgD#kvygHvJg!d<+yxz5+yJxO@Vgp&B)%|Z}0V_!W2XH&*Mub&?b7QXuO$We^xx)*f!0Q&FXO<tB+b+Lu{+No&PP~T>#v6
xb-1%BX7KI3F&X-DdS+i^UXs8q7{9Wn3I*WQPBSoJg%hez4W`ysYuvM+sX@y!ib9m+y5&HI6?Gfa;5sPKNK>--$f?IpF+-s5*A<|
C?lkr=eviZ1kLoX9EY11$3i#bbOWbHO-v<?9gKAgt@y>}CXiXy2$j;*{u;(I3A#f$m&WV-vlf4vDz3GwDZc($rS7ZY?qxt_wd3FR
h;(-Sa*}6#r=7fK*+$E5oVH+YCXUdD!@it)V%`_s`kdj)%8KB7PFFiOEA9738P(?s^_tka%JNfkO_NUKK%`OpJ(4|_B-k{YFPtmW
Cx!zbJFYDfYNXL)5eq~Y;w~UqpsHV$5VIUo1q4D6(;&@(!3J|1FObv74u-G>Z|TXLtQ(&gei30#-<l`}y2dfv*4HkOe|WRlsF%i{
LF3P(XyMt-e%8cNNZ?BQO{VX4Qux!7bl6qZ)!LejdeRvc#V%x>d+QoXDsyRs_<EmhOU2)JRZ;X2vk~$Vad*gsPamh)CMp)e%i799
YA{J0*t16%er%=$y-=;F?%Z`0%c!;3`u@ZK?!j21p8bci+XdKb2%{h;K|gujI<Qrkvr)7D8A2%XT*A5k^yzD3@%vcVBIz`m7OTfU
37Wv!$K79nHpcr@Bb>A)sw-7_sGX&KZPCVaYris^)t@1L$BvyYwVoYL7v7RCOb(eoXwB;N;CeS2>3J?VQWtD?Idv4}$22MvtnzTN
R){9AxlUFsyKJpX$jYvXeTf?AMyEMmf5)c9{pG;P-N{SEn2$t>H5!l{h%_Kc;dP+6fJ;G8|3wMV#8YyB8o@Y+*&D<hL7^ZaYsV|k
b1*(OdOyy?&`1DObe0sDNb9%#1+URjC6IJ8hEsJ_qF)lKEUQ6#{4JBsUZ3LDU#@cizBNau%BxSQ&N)wAOPxpapnE%Se}?(hPy10<
K(%*v^p`JTCd(cPb{EOdMN%Q=J!?2-H4m^cEyb&zCoiPSq0k>J_?rxV<lZtXv*FS_k`18Mks4w-!ySQNg35zr1ql9C3V<8H#3Q+Y
B?kO6c)y3D_0AUjCN6YsY+Gi5yRZRlGXx8f2}bs<xWeI2d*iC{ih%Hm!;q$$3q{#f`rs&RUi9L@Ey?@qJZt#2tUN`%G9JEvl0GJX
y1a9o&fCoSaC^r*k4?ZWtxNF>WBNG@!#7ToGEn%E=Q0lN5!`bA8m%O*oOh{ZF$>hnbju+1FU|0ckxGZ<9}>}!G?I8kbcN%^T!bco
mV|yo1PFHaTlX^w0IkEw0M!IO<$bb(T!B5{<^@Y6UFSw78D^mebxG7q1!@87>dN{rT*vsPeud^aiA?<ogv$zyLnpYr&;s|8hma&+
I#u<jw(Z{C*hu30b|H1`c1!js@BOt=cVMvqcYbh@vN*nD4?^f6cW^bhu%Y+OJi97jgzl4llMCa7r5`e#NjdXr%rY7S@!BrF7Lsvo
MowlcjusJr2inG5A5I5?qql(NKv#j{0VV}51SSDeCFC5(o`y0Vk{EUoXg(4}`5S+!0KUZ1Amtnb^&I6qUQ`)zu9```HPHp$lZkK?
{w8fdy+xB%h5kjn(DQ}Ic*`gK0O~F4NMrwIHTSvyO?V^VMsT$DfnlL*|KVfjEaU?9W-XxY6LcAtVH8oe8H#a+;`P!vNjKEHlRaRd
dn6;N4xt^bM;JAgOBa9~<Q5i~&Kflj!4GDRNQ3zEX;~Q$oD`rD@B?H71d<P$4uJ-YC`cyX5f;fABpcHf5S)mi^g6Fu-|m2aKNsaV
p<5Y$<(2i%MqcM$|1u0?c&7Acro_)*zve@;)4AeqEqw5KcW`)a%(dmFP<Og#oA;sTX{YukGv)w2w4@<pfoT^wG50xj^mAS6vhbVs
`#2p-K%%!UrYc0Y6kEt&5TLc7_nA@7^-Fo?y=n;|jDrkAkjOu-*liq4g@KQYHwt?JaRR~*<X2=~L{T7LPz5TH+lUA~5WqPI-XQD%
p72S^jrP_&F<pUs{{5%WrqOz`uZ1kStEMTt%Eu3k#K=<#%^6OroPYE0WJ{b69zJp2H*4B+k>!h_uxXd2xR<**h5eT8k{g}hhs_T_
1psBtuc@y2<YVjI;XB|e=0Hry#U`;0xfe3II{U2ACVwL{perRd9CH_HoB%#>e_Mg$Pq8Z4cxXxV$tcX!oo{NOhlCK1vmYBP09im&
;4dr>Bm+7$06gy)O<N6~?Gb2XL=MBZNncuOKJ4>F9L-EJch>9>EmU)ygVt>uWK_tK)Y!xvsZtrpU(x#d!iumR8!}_T(D_@f|J7vJ
;M$(jSkf)oBiB&axXky5F@aCyIi~u^c}e!=;cK${%)V_8Oe_(C-ourXPSZL4`9h__ZlX)N5_aq!#TiJ$<N~uCV!|PO4>kBm&3MV!
j#pL?%7KUxEIzO|79;i*rUpI+5df@<;sLiAd~dXE;B-`dn1|F6?>(Q*_+xN((1UK4e5+u!%EPSCAmYmN@Qn%-1wx@`T8%EElDw?x
gMD6kt&hi)TbO(Hb<nER7uuK5N7VD+ZtHk5hPWNVzT{;L40^9O*%|<m7^hMa)&XugcQiK?1=!)S#Y?K8k6~`nuacSIlsbnoeYoc{
HhV1|Dg;TmK+f5hKgc(P94av=L?S=}YmfU0Fa6K+`w5$Ze#4uI>P6R&RSYu`fNe-l0(MUpkvVZ$fsI{o?ZvY`n5{$?Nruz(>4LF`
C&lyl-9$3Dm)>(S_pA3;8THe%py+XHIevK<0B50SuwiX#v|?~$*kViO-C^PAy6TkZKU_etJhR-W#-M7dFrDU{w1{+uHhKy9+V4|f
uwiswd{VqkXH8;9sxeSATRW;EKqE~hoheNjEgw`A*78pgXa<r2cn7%ieAYs@T&-NJ{G)u>!rFrMpP~T;7RVPw-{|b{6mf7opuou>
-Xv=O6fH67T5VjFU@<72U$*I%+Rx_z>tV@K^A2k7NKKtxuZ8VR4(>kMR>pRAAgwsH$v?5~`5R8ZRqrwVmxqp5j?Ls1ewAuDTIozN
K@}^-G+qYN8*A~Wal2**-vrr~u&e^mEjg+-Etj7)l{Ay*7)l;Z9BYD^@$W3oVi;`{NNB(Se4p!+a1)}E@KQdR6ODP9R>irQ*u^xT
kpqqztZhha#9Lr9!Ai-uG|uE^pBb|`Ej@ujMSC7RV`N>j^Pq1N5rAc$5t;T!>+x{tgCcb`<+jJKA)zJWBO}Z6vqYW$*6$d=sGF!c
pGB8}hE;;&a9(1^Zhu%~NzFaIH-#lx9gYCsde7zt-=fXfw05>MuW*_CiWzgjzfWs!Ye-m>L8?!oCZM-}%hS=0fB_K!3=e$0(6XST
_@$tupqIZ~P+z21_*hg2EGED)?-y-cEurIo%q+=HMg`!4{i~iK(7+MtQ%2oNpLM~ljji54bw||O5KJ|*(LUmxlKRr1zuuYtxgGlN
$Xt1zb2emu<ZI+xGzxr#GwPz$amH}tr`j%Q^)d84uK14bNoP-syj<)7eBsNXbA25li|c%%oSWuWY9-R=?C7l9oX9A=IF*>4^p?aU
<SJkXPCZyrAYH%?2<(%Dn)6Z`%?eEl4Kf)o8D|-_nN|SJ0_iX=A#Nl<Is}ezp{TmJ$u#0<7!xS`Y8+U_*JV&f&9+;|!lx`~#|S^^
u&ETbi5lM;I+KQ*xi=ObD;h?gdUkzoWu}QPdX{1ieA+}dH_i;9)R+6}`a|d$`n90&m?@1k=Nn#<)Q&KgJ*z2erd2YsHczVtqz^50
oTb+(R-M-KxqaE$WKBd4?77`#{nmle2Gs`v4csPwrf@g^JpbF9M;u#3QZPpl7J?&?PbiuZq@J)H6AXrwG`ZC!m{vzVOF47ByE+f1
6k%Ls%4~FF2$GwFJCl%#v#D-h^+RGtCCQFkzHZ}<U?^`it8CQF;q>rS<22ShwG4l3M$7<oU0>hLg5AH?y0V%2c8*gXeDp{R36jy%
k~2k%CClcLwmgw~S&|&q{bABUp}u?(QQ0)n6(s`cdq8kxH8fACtiMYDxSwm2_>v@&3I+m(Jd$V<MT+W@p;<)$sT}k$962hazlS`Y
XrOetxXU=y0pig*YGgvG9M?h~XUGO5Tad3paNeSB_$0dT<HOW?g(U{Y7L0crP$Fz+ESChlG{bV;G{iEoWSDefoIbPzDB?Z5Y0gu&
hNX^<6l*G|u&F~IngImyX5mFtS4H!>`l$3xY)M){Q`{#y<~KquxGR<<y`W5>_B%#2@a{{j>oZOy(NNAy&KE06E4nB~D^M$HDAp;8
&btF85rQ?t8{<!5siR>_7K&iYiO&elW%SoEV35Nq9xMZ=*Kc(@LVN~;*@{6^kej2OG^J&zNwZ?KWV&}f%fgq&h{==6_-37EWn}ts
qq8WoOZ{ctbDy_eDqUjLYtq)!9#6qbS3+&WdR>c~S=w@3qF!8AI191L>rN|9a=@!Y2_uvS;tlqSicW5i?*GG%;f<O5nd~`|4=KR=
NztsT!nw?i#;T&bEV|6xO!7=?0M?Fq2^TjCab!z`E$L1PeNm-3$q5XiKeB2PqtfbHDdS~}L|^Bl7Svwoi>l4id+eN2p_0Vj*_!B@
^x_H69Cs+UFC!_tCPO1<EW;bk5@QCB^X%!W-<JFLbM-j63!TsGqReDiHW>JujAseYvAQcJ%C%Dk8-10mE!gw@l#^UzJhyd`_R-Tw
yqGi>xe#^<bO_-S!UwDxXt~fnzal?i-eCcEUT&dtfvBHcfye|MBTO?mf3S}PjkqhH*!;c!Gxka(U!q$tRtUX(&FpgqV`inljq9B;
lUR~YxjnzWx^c6hp;5I#yPm-(-WQE8;O_`m4%ZB84}S*_0v<e0@@>-vpJk6lbhRb*9PRPMtkg!VF|7N`@3rLju`w)aOxZNIl12O_
GSLaaF|J{W>9?4&yrXoY+<8D=v~%1FR9#q&fXRRW621cXeC%x;eq3+VEqFXAdB89sEh8ic!e7)|??8b=Gbiy(5iy@vZ#&Kc;RsYu
)t0u;!&8vgzji4Mh{Ev=-4j}xv>}2gyKKv{TDDm`zP{(eqD8%^tICQ?+)I8-fy%U~5Jg8p8@@d|UbcT_DO-%tX+@PcoGL=<>IO|g
8+#09$^O!pGCad9S0v9C8yeYxz-@P5W6LPH_^2qFOb=^F@O8rk1D42hAcKS``nL$V6cFa&&Ox)mHv@wQn2`Li@U~%KBZUL<WY1-^
WGV#D27R7wf-!}QWvKNZG<f$E#uHydio??MEj7G#{3k`+#1?c!t!sA8_g=Gd6Mn)9j+u@mBP@q9PO&?%lP{W}FB`Ur%6_)-1Ke8X
)LV>FzDFQA85T<qKZut=>Uw;2ByMJBZeK>&!t&I|W5c7Mc<+&TY!`XpbXXnHzKfehGQo!0sls)tvD<kd@S{O5;W<Iuf-w6F;~gcy
pE1;+=lV0n-j8|&K_ty423TL<K&zE>L_nyGrkDY916s@EE2~U$mU^<lOUSSfN0xw&I;matj}_2fBo{G%ReT4$4$n$EDwdNb3uk+?
60`Qw>an%3tX_g=a@S=x?PYcqU#bUhNRO*L2P{)8o<r+%2zQPaAe;*ef{N*hpkg6Wl@Hx^we`jfn2Y)HzIgQ{8x$>6heOGOV8h>0
+>ks2C}Wp?C4(47qiC&Yk9YZLlWT))Hy-I?_6I&qmX*J{w9c<AaJytg|4g#GYphxkQa!tKYO6}?OzWMSH49ZBeEs&mQsThjNo$IC
0(`rLCyn<gK+RRoWKRE_hMdNkrIjHkQ5D4oneMT6eQSB(B=TeQxX(bE_sRv1iiHM#!|>ALveop+jJotJ<0VU(qz@|wYk2NCbJX`5
Z5Pv(PEzQTH;|zSSsj=kp&Vu#CmC@Y>l(!x=^14j?ikD%HXT+U$sHP_{zdU8L(LZ|FgC<7$T~&A1d3!DN2Bbp>|T*??)*=yQ@mEk
N<}}*BF>XlQPFy6SUq<3|2oqf7XV0Hfo)9>>MRIt9F81LiN1nAa^75oJj@NT15S9KY&m7iTaMA$Lp(RGE9mM<h(|%XdrEXkuXSe3
;R{=gR7Q_yib+L%!SUO}a%-B-850*46t<MN6K7HOkS0mO?)mrW4xA3$_Dv3+5AKg<5B?q*qC692h0{wmj!#vDU#MXR*nDJ<_y8s7
O^|tts<tE4Fa`9a(S+RH<>!<i1W&hdd3xNT@`<r3w0*k&c{xLbmA#)anTw+5{chJz{oZK0{u=UQ@{cvd`CH2bc9C=**z)dA{fVSY
ozDKXN`_2E&Mk6+UIdv|)btW5S*sT^y7ScLWSH1P%mre@Gl>hR&X6&EPGf~u(L?hz!6XeB{wu;6yf)5J%*zZLL1;rbP0B^~BakWI
D}*hVB=S4HJk&aIF?B}ALyt_BR_arvX?#D@J%_#5^|zlvh&`9gmWHB2qqwq}?-bT9&5_`${$qGxdJ$yrab4;;^Ve&ubN_SU@=|_~
fb6MZsma(fXi0yHt2~SCs+gJ}YSJmU>}G^Qv=aQ`gSxAP%RrkBEAOJxQio?R=_nx+sRmVNpX~(2qjXYhkaVnH)?9c=wnUIh5?P{G
>QvfHB2@x{#GY`jpuNPVu(pslU*5=T4CVyuc=zND-7)1l#aa1v6?ehk^3=HM`eieZ(1(YfeT4RpO0qtYO4_!~LdQEi6AzOk+f_?(
lTznwQ%eJHLr}|~E|TV%Zp$9G)^Fzk<5MRYllb?muGf#!iOg%KmBFy;NVK9gIOO4gLO#jbU<An2b#jImELLolZ*)qNew09B07yzV
s16)1s*Nx0o6KqS+H;r-u8U@~Pjhl}Xftf{flKZ45uBt96K#+UJ+9yOmQRTgo)OHV5DXKwjg|~VubG5)cvG9dC6?)bYLp3v|A9n@
+s&hS<!p+5;}8RR#OX%bUX7=n?=Jez9tRee2>&C$2`Az1((cA~x|X44XO1Gy8SeG9s68Y*ovL}-1zLYoXkye+<RAqIhfi-O2DgmX
MEdSkP_yl_LmueyNXgl-_kVU_<(<IuwjGQUHZP(ns!_B_ugRogxc<3`$GpdI$57b|;tb4@<^liV7o!omC>167N}*DPdqs{Fj_udX
dY|^x6dNDIJsCG?M3qCcR+;-=vvH{@&Suz`+9|*-#FE8M{b~P&>Ad=x=d<u65MXp+a}VZ_+=1EG)3*8%<bc4e$l<a1)plcUEZU-t
?LOdps`Y4yYb@eKSjJG%ReMw{+vypC+`8*NQ&-u4c6Z`z8cO;xf+#8%@(w2bf&P)~`Q&l$vDt3j!O#xsvF<VPLHwQqb`pFf!bvJp
yf>vu=~<y?MSqcyxvYJ<KG&Y^^#oZz5>;wux`fuE%2Q`;O@0@7&VY@c3#|jA7j&18Z;@l58?LvuEwz{MtN63zXa1}GM*fm`5&cPd
nYLoKH&^R9HL+T7QHOU^A=}E<eNsQzMZ2vs^!_06Yw)HXlS@pG1nG4J#{x>C+~Y(C@9LUjQNsOUwt;UcQ{e!u=E&C|qL^;cB#|>-
BavKQj}_(-8{CpyB9oC_Ss36Hmzk&5jX&%$m%aL$WSse>u3te|J^u1MqZ6ALNj)pSLU)gU6p;Dw$~lpDo2BMmHMU1D&<5{s_M7)h
3-Av>4C#BSBQ%GE{Nxt1&L<nYC{76H+mhQbi{wh4{34#zse7IZMr0xwx&=k?vE|X@2E`+<R-f*WS%r6V#cqyby<XO<gyT(9?o<#^
uTS2Kmrj#T(oTCyJyS4HnO102YgGi4*A|)9ZrLN5JdT3wxZQyFZgJb&|86T(r$+=o24**YSWT49-7N3vgwm9~VzjM3yY<92Gj!VT
@qJ^?E&5mdlx~CT;N@-Ktk^1jt7Iwv!NfDT9<TyDLEk6b`FioWu9{6sb}K!rS?Kqt+|kIZs#}lAaqC}6L>Vfp8XF1Q0X%eNa`0<B
Wff=i;QeC=V<h1zWdG8s-GJaB^4bT<k#H*`MuA^}ec4dZzS-LQ{6-^nm5;v{B_~#wAm-#DXq$LbL(Y?noZ6}>wE+;*X4~xl`~>6)
dAlQ~-HiG4@vMTT`IP2}Pk+I2>1I}4LRDHxfjlZP*D3GzL_}V|s6(4Qs6W>{x;VkQ<9ip_&skL&=~`1+I2wl9o|?lj1FV>>25q=Z
GL2FVV{JQZT`fo~`W_C~HP`SiW8SEl75HgsKlyqYOqrAk{fnOW{x?M@5NV?K{|zA`{=Zh@|9@S*wTyf_vd()?-2c0)_v)XO=Kpk?
|EB8w_g`9Ah5yg0Uh@A(4=Z|g<p#O7UEh?}W!l#E+o}t9q}!z}`gTp6yWQ4>@i|}n{7%v}harCrqt4rcn(S$}w)Zs{`}Ql{bsM<m
rWLolUIXQ4Ugq}PvxCwU=SEM%w}F@ZZDhU&Sh@Ylvv+Io<iEDt`?bWxe&4zsE8urCCI7wdr3Ki#S7r_LE`==Y9x)X0e*Go?vi6*Q
RbJ7&7RIk%hn+KN@y8uE>kE(C;d@~0>M?{513;q6eZAOo-aMr`ZfuP@Z~Y>lHSGBYjP-UUt?f=l%;i3@=K&&SzF%3Kz^;c>!EZ)x
p*Qt&$W8i|_1F0_gopJm^1}gTQi@+OVn(mvbtBg=Y2jPHaS8Q%6x9ERuy?;5g5ZA&<iGiPr~fO6sQ;Qday#O}jzGEz$yp6vkxolv
HQQx4E1Q6vLa&TQDHJO0uNA49YqLT`BgrW&-NIosGSTP>Q?^M7CRu4TrqO1R$ONzRwZ3^zZh~3PKf1m-rvbDv(ku+?<vfRIaNP#D
E3m{2(Q@48IT&O2%}Zjx&j?e+G8yz+bS%jam!n<{V#k;tza;uY4$>r}+MD$7PLVE>Bud&GBrQ&&#X{&4WVRG)J4lwWUE|^oDbWrv
&>8?zZC>(5HB-Ofb77{#Ro*0S@5~eC<ISXyI0JesRPghI$ogG{=zl3=MQt!4mEor*cqX=}t?)osV{LQ6j|%KE6@Klm!W@Y<5}OqL
R4nshy6G|u`x8xYMSC+|>W&Uaf_j5dPtk}?*@0h;vaJmvsk3<3T7dJst)R=DFylKU^h+kSLJAv}e{Xe!Ud_}_G{PJ#!HQPB0@-5q
fBi$$_u#+36ivd6IATVaQoID7&k_KhV#=-{TS_RWyJ$|MOIX@o!V!<LB}4MB3_)q{m@*dx-yr{Mmaht4QvXwy|4qgV^j{L*^#8(*
bJAYalds->GE6$V{&O;bLkqaUpn*kIR1^g3yBOnY#%^!z;(U4B+}*oH<GlEu0GPdVO}U!Zw|RP3owq%2E#}2%Bg|1i&@<3Ai<g-{
s<KLu@|QRk@s%En_`aDCtgiO7cS|a|PrtK6JAXdchUdQ4T<^3|e;Jz6Rd})#YY*X10RDX8#kuG)ZCQVtb?ltuJb2u`j`_`}bGY3c
e<BgBeY0G-S8p@i_iqknjcX_{a=x9M#wB;4M;rPNYQDm*ck63hjtW;$e_d!fxTg4A=i0ZCv;S&7h4;4Vb@1N0_9>_8+0dnDXlL;9
FQpnv+=VL|)h+dwR2Y*O6Bx%_<Sjy)`OH|1cPCtoXXd^TN~i8nc<cXVDkFhR?P6(Txtsfr13!xNN~@-SQc15Qe=%@5Ta7MvXD5Hl
<Ca+V^FAJZKrKz38Jx>&IKGZVw?@v&wN1I<Y4;x3-TB)8qPTs!Te+s+aWtK}gr8Hd(^ze(x1Q~tEsU5GZ)v-NM9z|dr}2Ki>uqG!
(a8Q{eA1&Osg%Y>NeFq7OcMS?qAG@aLC}Q?Ntz`)2_p#h7Qq*5OmZhXQl?f?E9;hRD3y}}ByOUd6#L42;X9jWPwHg*lCwAUYi#SZ
b~?yiBt<f@(ebjs9w2P97ymLYrL&`sx%KA7Xghd9`;T0$RKL*tMcCwVoNA%_&{oLux0|osYPNc8%!*Q*5uG)W|6q1oxwp7_10MT>
xD2RkEUNBw@Rd^?Juc_jNN}O7UkQ87b>(+7Z3n82lS`~xblpw4?LE3ZlDwCDEc6-jW$+RFh5NPTXHXzm$J~d&gxDz<CY4yn<V@%J
>*|Tad!&lNd#8H(uuTv`G9^U~xsq!yVehrF$f?5Z^u*DR_8xuXygQ@c`~IG{i(ao9yb@AXSDRVybpDtl%^OAfv}ukm-^Fq8RPKF4
1L<my!Y1IYKw}kU=(#^#Sx&!5G5$o>amR(fu~=gxo%j)7F|=%^We<`SmQIukj#2ee*fRLKt!Bt?oW_xf2Z={$Ug@0s6xP%Sd(wN(
cl&XDbASo)BH2XZS>bEUu8cAAYF_cQht|iCwkC5Eao6QQSm(N3FI>bf3ng2V7mzuW$?hk(SU7&z5Ct6NPOroMJ3<g-_Hy0LVL7L9
7am{>$YS|?^!h3PR1ssq&9#jaO^O3c^X|%qwB4JQj`4n0!xPOa=&02z*e&*}kz3PQR<R1`MDHX8==#bJISbc1Rv}wRvB|RNvOv!a
P3O%R)B06yrrPe^l)JBZBYffnf)4fsU58V0u?nY0(JHz8(QqxJFLIRs9Ue%0-6Po?mCGK_p3LSmDK+}*FE^1r)igGZ!*w*@{5_$0
6c@X>mcVAR`_DB7_EJpcZ;IRT-JFXUvSHD0y>(lR`A<Qd#eh}JW4%vPwKSLNrZkt(XWB9~H!)2b1$8TRWXfI&s*1#m!i#T<9*c&v
1n7d9mAW-mC%>zwR~6A#`$Dp<WTULh__ocSPumKEbfx?U4tFj<ec)}ecrv8r4kuXlF?FqGV`xz<2fNE0#OJY-%DF5z>oVul^06wS
^8r&_A3K+=*<t>!v~XA0I?Uak20OQn=SX|<SRu(hieyg7w7sq)e|gehI{WZzFbpJXpZ*u^mu-(^olFAN4}%`{B#J1}HSynb^D>Dx
{Z%6PvGK{-F`B6Sh^c4+N^xhESJ|so-PJ2LUuLKl4K7)$_$=t|*+8O+&b2v4FQEok_t!1Hx)<Kf7UO;YzNv7-&|b7k94DXKOS}K*
$CxkvlUuUuaL((RFa&Gd-I=Av){)`J+q*5ANpf*E)F|S$xNJ?QD0R*@r6w8fT;D*>wC1#&$(^~aIj>>Jdf7TJ2imRZEm&^eZz{i_
0J0pq8#Ie3tVo;)ilhC5Ad`Nh2ugCIiHxWF$e$C%7irs;0TVrA6D<M`K5yp0IugjmR}<aIU!}l1x!Z@zvw6O*FL@hJ9+RbcNIdu<
5)!Z2c4nXB`q$T|njlD5g!pIKi;!EU-b1H{I~_eSvB^Thv8Vpm1&vZwD(hm2gnxahO~K#>xy60Ou4NIHQd)R7Fg1~}CfNqjrlpMr
*FD$Fv)po^ZxCz4e<rwRgzs72Vc+@R0pJ=3t_P~fa?GMyg!U@C3UiAs)^}LsTBBUEp3Fh_$7_}hjeIBmbe;+g^`WavOYc?s2K#du
xACGiF}A2%e9iPY%=YtJ0a018tZsK3n##Hl4IFg#LZb(04&}2?TW&M&(n|&9sW!;Zr?ZCGSaO?Ula!D2iD4pyk`e$321$|$Gbzjy
N>>=VuvnvOgJLEIX5Q+MYIa%@Zy;|9?f~U!&bf+17*7>Hje6~MeIAj|xNhN>xWtkjOAUjMDZ>XnSb8~p^gr>sYWY-vvOz7>ir;y{
Ywv=Kg@4&*UQwl{QcceJJ-^GnR6Sp7P1cb#I%MpRiOl9@d~h2*Th}M0tT$jG0)uGH&WjnSmTpq?7vu+w_`!K$)<blI07Q1MIkIh{
YVy_u<_X$K+ewki<kkf8{J3KM0v7C&Xz=JUIBsY3rAe>3&WWFiisJ%sBt@A=omLe$S<OOKEWql9T<o2Yg`U)&i@u!tK>4CHx_RZ)
6_?k-A5LHKmnXK7%+=?qo2;ew0`<Gjk(CZ~SZVSz?nXCJ?1O<`^H{Sc)iV{jly-2%S*B5HD@;rF11dYHR%mCC9a!DK+<$&?_@N8N
eZ~w2t4CwVQsF*}u8V}s>5F2X0!&Jf%5Mr?<@B3qT9~#RJN<-=Db<QLe3-Lu(DG3Pk-(3B)FpD3m2EpNFHf*TZ_4JT=}zkCyL7xt
$mO%;J&OJXY0YmnyNKRfUi{ZD^}EWjm2T?a)D!gM(_&+%;`adw^x>{Ge!*6~Xv91-o<mq7H`1Mv`Vqd7x#5|y-+>xI8ZjQBlp=nD
c7icNYX(XUIJj{B@OzT=$iKv)5?2zx34_NA$3>2(xRdyiQJ=}3d2XR{hP4JQ&Z$pWgV2K;iE)n`mk0ouCkF4VFx+jt3F)pJ%ZVvE
lvLTObPe#!hsss0-~1oHo`N5>n;IN*^kU);H2wADrQF=aM`FE=Jsaid37n>Gt>^TvxQ`I7q-HSrkspx~B0(q!9~4?tH3)6^q(O#(
UjbH<t|I0IIk-Px&|UCr@W0r5aSmDe6bQt(#D3&Bl6b|C#mtZPkDilc)Tz4@l!h-yIwv!S@+i8gZt9uMz(-J5(&jyP&gEn$k}{b!
Gya;#3`y!PYOmFL>Ped<^Tt{+9h*v=b=~S0v4f5s`YiPeX_C&q<Y$~ugt{Ub#2M3PO-#=y%(3|+x5Bof@%wG40TCnxAM<|mefb{|
66?O}RPTJle~+nEC^~_S`}sy&5B!cUAH?q+gqRIU51@eMs)=@q{w8Icpq9jXrTtB72!Dxqit!fzml~Y{x%}5R#Iq>p8XNT;D^}#o
eEGN^#%N@)arM#RZB@z#J)gSe(RO6ZuA?Nfu)vc{Q+@F#h6lRZ!F<CH`?V@<+zr}sdndXFjr;*RHF7tC1CE89xIl26fB$B`YoG9#
-UPXst^s)!$X;NXC`wU|70ww+IneiC%z@eg-+uGE*Eh^JO?O;<1`;WG{BDv(vY`sR?sT<j-AVJqS)`v-8Z~#ba?Dr_n7aJlz<l4t
`+C;&>h=q`Z<Ko)!gXu8j-p^SCFQT$YfZ6t0*$|%n>ZK8O0LOsK#us#kPGKzd2z;XdP{I?Qt|K*Blb8L2e%`Y3CKHhIkXCNCah3U
TL3qq>-^<#ZvD?ahDaYr84duK7a?fG&A{Gxr2W!^pgp!|MDusRodhXdR|KXbLZ}!Zt=^E@K;zjH>`jUcE(Xd5MHdpw&!Y~)Kd4&)
xn#TH=~*wN|L}#PvXR`_YnmmsBxNM({djirJ?TM!hrx-#akXn;%`(a=)*-$;3y5=!c+6o0*&=Yo=i_~VDn`nN*Mg-5!2rPo;mnuL
SKarFC!3dz5H~nGz(j^ja8~#@_g^St(oN^NPHZn_)#0*3xrLYw;SatOl_1ART20(hf!Uetp23;2MYlnvIdNBkbP<<Dv~_6PypusG
){$#6gK)w>BZ67O#G`CY-j`B}%tPawnVWGns|g2W9Li>1YF~U0F>B~oP9`BBWgDd}fF8T?pbm-3g{}yw2eJr^^cVdz{73aK?BA|{
sE#~oFf<$as6onoZa7RaCb&?YI5%S!qlFEV8~rOWM)cGE=sy0z<OAWL>Yy%hTzBAN*x&4gQLkyvNq=&w1YSkEWqMZnCOc>R$6L7A
i2FjoqPLmv+`t(FjfSoSjhE^;-F8kNyLyJ~3>HBSP6N2P_v;p7=3i@d>ek4-`@-tF<u(!aTRNC%tekaBC){O(Y)C?&TZ(T9N(did
T%cM|Tgbey?w~_Mt9DpJ@kYftMV1AWX`$&l4|klfoj6|t_g;K=F!K@p(K(W7@?44#%3np`X!dD7Tu6RVR`E%-pBhc$_o2lLteXm$
`XOoM+Y-DvC^K<qhLfCGb##}LsVBrU{Ha#6$wMhS$;t<PCqWw(5@nKPNRgv<!c)UZ%|M7R=!ro4P&=?Bfj3}@{^wvmXn#@xperD}
e!={Rec5<z1t=MaH$oo?@Jnthyv?wUC_}@mdYT6I28V2JzB2klp7*{7WoW!%Hd2riBv)8pNag8{p)T@asW2*zOvq2(Q_okkwy|Hv
<OCkd%+y{AXX{p;wCpwZxn%W(FS;*rGi5K^XHiljmvL)Xga+DWd)1sYawu5Nx$~~^wR=k}<VJ2<WGQfY;8&1pse5ut6lxSZG8qt7
ps#=A0dK=CX#Ga_pB?~}{OEJ_bL4a|8+138SNPN*=^^-$n^D1sn0NYbFChv?5@<P1(HsH&!S4~h$v+f23;|T76*-^!rAw_7^l^7K
3TO>we)3aO_hvP-_<7FUXK~p>8=jgW*y@Y)#m8aVAbxX_+%vc<Y*d)i_)jeB1QzNN3O*E_=#KP`XeMM5uqOW(o93`2iUJ_nvTfV8
ZQFIrwr$(CZQHhO+jhUjY$m$@AU7F#GU5PUBHKgW2Wt%SL+1Fi?Ssst-9v|SG;mv!d6OS<IJ$LPl^W(6SvH*2JOA_j7PB4L8B@I9
Ib1m+?<UJ8&?SbX)UGJHsLIIOC~^lK)S3X}RPWJIw<X$$<(%qP2YzNCK2b@I|K%d)j7rkUnwfwz)tPBWr4C0U;fFQ&k^eW-iY->k
CcZ%FJ5Xi9Xd$A6SPT7vs+&#`d>q6FuuE1<Mnck$6p5ruZVg@yiU;ZgmX$Az1V7lh?_Er}8-b9%l+JZcZB1s&c*_PCz`ig2pnT+}
B&i`ML6j&7;|O`e=7RWxf;^5n`UHiWnERMi8Gl>aFcRrD`|ABRl|(U-rL0$KBMok<J3efTJL{dkK;J`pqdhriZ+74A7Q$@2V=J+2
Jed~0-|aCiWodV4agDGn;x2Tk!+`IMW=~9rqMn#FpW6@Q4d4xu*nbhvpFf8ja}OA9GVW8(d+w30bnUmE(7wh&-iz6X;|KN!I7fzp
yo$^*oHMMpDDa2{mE@YRJAz_gdVeicJ4}dQ>RDUE*xU5%#N&ANZ9(W@EIhe#-n@SDjEQ;11ZFZVg+7wJ5Hr!0<OsaPV*{6Al7d%I
o0^00*)ER}M)3w=p+PhW#Sfta59a?mLg|ED47m`j1DOKA&j8B;;SCTdT^({00vxZVLe~j!GzxU&Bp#C&<QI#MU>NKhoDuvJEDr+j
z`7vyDdH&+s)%jw9vXpqR2^v*k*08Lu!3U~*f8<ff9nYU+yX9qz&qhr)>>v0^&*p(cPmdH+Y{|8VG$7xH}T`M&FUKK(Gy#RMgK#I
G55g8k_<ISJk57ZzD{y3axcEm*B=#J%5iocya&k*AnngBVAl_KUOh}-?>r22?6M5cLU8-S_K)$GkxxuRqFoRGDMZB2J9ds}m#9-h
ToQO3G@0yDuh}*lO%41Eg`O%{x_3&V66Pi^^luvURkYS<cPBtsGL48`NvlwLanTUis5qU;M*cG4*u0%5{28@N$_8i&utvT^{t$WF
tgf_<ux}`C_*w8aR8<%}P!Cuh$lo6n5*c}x#25fV07C+-HVh{e%HZgr4nbE1+!NIl+m*4FJXb^mWe!7h7<2f?p_5+3kY}qcp*F#B
{4epZfTxh^LL0+NQ=4P%a0NJiJBe3~s2Onx<;etlT=d!ZWe&0jj$hVRE(ejd?4+b84yaIB`Bbb}^0yydep=I76}!&j5=Czq`JIj}
rj{sfkebo)m_h?U3)mO98x8?zmMmM207wns6ByhdEl5vL3At?uBph;_oC1^#e+xJ*4jqwh1o?rIC?r`BOCnQDOO#8<Q|vJQD={xo
T!E=vvsu!a;Yn{57%pCq@SBW}W~-8?)T8JueaYHo)-rCuj|KwXFSfZjTK+`TX2Ge#P3bZbJh*@`;;(@Fn4*OPHgARb#PdORmuS^^
(-jHa5BCQr0T@{b`Y5&!Pz0b42?_ATKhNK)Uz~ud7|@fH5oj+?A%C=}PM_exI3U^%1NktRSRzd#!kCm(f{x&gOr8jzfL!TQIe%IC
f#o|gcZ#LS;2&3?*t=4<#A+!{bw;(G6_+XR(fXzBa}P8`5)#qOgs^ga#q@FuWmh6_!gR42VDeqzlt~>!*~P<UQ6nD_D11NA!geul
`@(q&1R@NOEbt#Z1OOXAvp<7AEdjVWu!(<}fUdB#!P)`mxH1K4DQXv{8<d|vL(Dm84zcEuq!0ZE+y^nH0HK0PviIb_$-d+S73>&!
cm}l5rmR5fGj+(i@GKL)l7GZ&SF)y6+YehUlhSY;!uR%n5=M_{$9fY+N!-NM^;FJ-e+x}}7R{;|QZAk=;umBF)NPrZ>7Ie<Va$bI
1ifUv{_p*NK$QIz{!snq{p$T#`~T+g7!b6w-T~Ai+#_kk|3VDLc5bE1$vq|RBx;V$jEPH9nb>Aqvl~Mk10Ms4@>`Yql+zZt&X+LX
(sQl}*81tuZV|<e`%wPM;V)Y;(=^34hibd<!uWZ^Wi27nL~TWHMJtJThxCNz_Z|0G->||4wT!IiO{qQ>;RBtrm80L1oe#mUfs;WT
xE^qZL4M&Wz-<9#fN=ob{rduR2mp&AKM5LuevuY}KZ9$BZ--nCCPZ*9C@t7DB{GCML<N;mRk&B=WlK+$v&yF`@+w+bAbzNR(1J!c
M`w?)J}L$`47;tv3Pp2jmoOAlwOb+Os>{~Z@%qE4k`jl&hrWhx?Flaa-S_&nyVY5x=9pEmHd}mBFp+Wrh7}pBDAyvA8J6Ye4xEwN
29Ea&#3Q?7+C$t!Gk~RoPJ+gT@c5q&+zxsX`xS;7{f5nq%#m1=+mgkQZXIq~98J~~<reFf>K5si@#XuLIGU?AJ2g9Y#t-P1*3ULk
w`27xu4{X%Y84Sw)LErrf2OCj_TkXEMYRpY!JdXbOGYLAN)(bT2u}fZ`RwpO=M32xJN5V`dPaJux6}90dqMr6bwm>kaw$+B^dOZ9
W9TDLz`i5igXx3jg3^K70QH56Aj=OuBHG0dEl6COZ##7-Vi1c?08R2ILtSE0MWE%U%vT;+pETb#i*2fGVrFLdhUkuso4%Uy>Z?0_
csI_I=F*K&tyW4k8xL_RH=!PvJIKDkJQD&J5YR3oUZQ&<d!u7q=bgHAhH+w5ODG4~7FY&ZCz&(fL0l2j=6s|0Aw0oo!n%>M3C252
A`yT|fU*HG=D!h8kU;I^ng`_xFBkZy%h90m``5?0=Q-zfGxrAh6r?VwE&dkt6!#SM<nNU2MEmU>M&CU9T~K2ZXEbTp9cmT6-+>}H
G&)yp7jza}%ty(5(W-s9pE125(2v)_f5Rk$DF=!JiGMTd)r1{ZHlk|*jEdcWop@aE9*EN=q)2m%U53yP%ZNW7gb!Pf!y_Q5z^efC
^qcg<!~_3>(gZdcRO|N{4=aa*L1ah%ONtk{6t&F{KD>pCd%CzNdFFd)3(XamFAzTmeKvS*a%MkbGvak(zB2mO^*zQ#&PMV{G9Hhk
W@eRlrXAHg)!MQgb6r!IbEDt#+p~kc2V(wV_Tj19`dLUYhR*DI{$T+}wIkIi2+$tdmTgJmJK`(g9sjD&QUE?ig#fSw3-xd5$L_Dl
U)Y~PFgFB;iCYh(5%}wOK9qO}_6mKD_|9<5-INO&yKtSqTi9FBTd-S@ANJ7|-IM5(7-Q7JfH?Iyec&)bdb8Vg9-vsrOFU~Ve@y49
<~Fg<G}Dq_kK^LrzT>suQ^a5Rn^8ZjdhvBh(m}t5s@i>4Tr2FQ8IuGG49M<*p>v^bz-34ML2CeMg_8>01`QA}^4|%_5pedV?t%al
u0p~e+C%_a_Hg#2!Qu~!7l=&Aq6{kEU_tO<`a#~ArZ8A$q{66xfeji5U;==_A`WWEH8Acq)-~-h!EVR)*a6X1%q$jml{8SSTULSz
k`<?wxBlZ0Yu9b>^HB5R_xOAD?6IBmSQ8&J#a<v{@|}-W=t<oe5q=L_Hy$O4%ngrnn=%R4TBkU-yJtl}V!`Kta)(HVAqwJ*S2}MP
Huv_O6CyR(H6TBf98M^nI`*UND_^rXI(Huh7=;^k8TA=88KoPg5%UvcBu-MCO&@NbqA&!~bknR`_r5jG)w-8{*O`t-rDQ9Q-}L<9
J3?okeqH3-_}G3~<(+a`YML2(sNccPQNMYrMqr+sFZmFTNO(cQ-ACN0ab_^#HvoP`ti(D9UJ>RGvI|(x_vxSMr`s1%KyAlt#IKA#
YjGq&^MP4H4<nu?FB~sPW?X(~mf{LvOnV42Fgaz6N=GaW{>XAjX~=1aZpd^94KRW;YSf_Dyjw@H^}~~}S7{gY7WkB^Rf1j3UM9tQ
F^xjC&^vuU_P)zJ<-60p6ze#s1&v*5#Y8KYEE%(WrT$)o6~d__)jdcW{|F|!R!RmP2yh8<4cH6l&R6ee7ob1KJ4bkj6G><XF%{bu
pA{Ob?{kob#9Bmp6o-l$E%5tqW+^g`GQ>05GTILNpwnYy=#vJ&C(a|8#WJwdZCB-2{j9m#!0#~qQtRW|6}bd^)j#-K1l3J2EV0ZT
wr1BG<npb0uNtj7pf3VB(KqQe($Y0Y%V!IIiSWq*p|#uZGHO^bF@^LEvlOjCP}QJG1t|6d2w=xSGvT2ETH<-mJ4G<RHM}p&8R+Yw
9|R9gl#oo=ULbBTeE5hnJW?r5QJX&NFEtd=(q1w<f;clZC#GZka;DFwb7{!5`xTwA-P=Bdg9#f1FH_T~#wyw@>dx=5|Cr)hg>HPq
CO!H;20HdA?H_TvtnFyYWfh0aZNjLC{7CUA-e)lfju&o|==S>zDvy#K*Fnr7lpy#3GXb;!2Ls~*-Gp-mh3l8@xk#XWu$l4GWZwm|
C4S=)MXgHUO^zA-n71_5H5J%GV)Xm;Z;W9LIy4bhX-^qXBiv6gG_5okT`|kjxpUtV_lTCG7?s+yOIga7T2Mckigv!Yl}xh?@6O&Y
;yL*_p>RH4;nhk&Ei$Y6syqs}sjo;wp-vs9r^%Odign)Q(|sw>3n5&=xR4vMtwDtQsqXXkp(NVe`ThX0V-yN=^VJQm9)u1(lsHeI
RAuIjjhRHNpQ=?}iC!^ZSzjSvg<M&+`+LW<hAYiTo4l)qR&msTyx_dh%{bpU;z-gF^Y|Dp%r?kJ=u!Vgt^QfPPc2V5j(je;?&uz3
T!eG6ZLx1H)+kQ{$58l0lqzPB4n@5^QFBn7f?ldEO7b9f;jrQ~AePDo3+Kcm@1N{n?F&KRQ$^WvsqeE&@O%=PqSdAg5aJS^jlO|^
5s$;vk6-s#Gn=890h@7~A(qjL&v^{!_Rkt5ZP073Y07J=yaK$^w?;_sL%yp9P7UT7R-h34mAhAYmUPr{TVt3OYJh2Q+o-;Zzlw}`
bPd=x>a;LS+aF=!N)W3cnZ$`ee{A5;JTbnYQ3fc)g68iLs@w}lR29$@4iU!0!y<5_WQ+%@4%QK3DgK)lzUK1wD~$CHTTFXRwlz&{
h}?jh^^gnaj_Jzjit6&$o;q>*J8gDI&K|ptxt4pCdF5kEWR7);>I!X3^%LJm!9{*c;W~yfDg5-y?CPWq#ahyCn#;60T0dKVTi?2g
vze<&qFIwYgPrN*woGSId=+Vq;EzW(p0ogSlpnOYR(VD_#&zeeCVfC@W^ab;gw4#P2=F*aLS$Hma;8-C_mf{2#u7=Gf1O{MW?N-?
6_TT;OI(}f9`Ty>n&h6vo^yK0wI6d--QLOu%?`*0o7I@rj7{naS&P%7#h~q`l1l4Nt&L}=c3MHBRr6b!H~qAQ(^#_B_>%Zi@{0M1
zOlPPn9^L*3su{}ZqcYna~Rh7j>?vuPH8SOW@$i9i>naC6=xaayd#s7&(3;hbl|E6<wJkK+d!8c*6sfhEGN#O(5sj_S3A{GL(du^
eY$<xe7Ae&63iqZ*@w7&9D6ePF6wr~3vP?!&gG8h&g{yYI>9|;hkOiiDP%PabdI2@6sWqbWVg_MAv+RH+FLZhwRPHB+mhcPU*})%
)mGQ^%@7zB<|;Eycg(d;bx+Ta)t;^_l`r!qh#gHc3@h9tU?-64kGZd70O@AWj`b&eDW^1tdL^jMK_GRYsH?!fD4Bk%mYOBIHQA;7
RSA&cP<9u6*K${H7hP8lN32EB05yB(eHZy<-KE>zZ6B566Kj{{kYmyGRuD>?Nx)8-Q=w+<afTXVHH!Jj2G##sYaN+&#=zCPCVkby
9@;d-vyoZRTZB-deEcUF%8-#ZT5DEa!Za=pd1dd$Kx&Rk1?~aa0OEjBAj~JeD{R2{(*XGn8|+(55F+L!r#D4o*mscpuzEiS0S6%-
UViBMfcK#JVEbU+pz1BELhDIwjW`%`1+oIvB|tuo@J*;e=NK`Nc!!i)E$6GFSQBXRYWZ~$GHO&BZqo6Rcw^p;tmD@0TJ3~@3-l#h
wUuaugwbjNc^O`)w5h#3m^ZyKH$1W;LmUEm<luY_-wf9S&x-B>bs`STAW)6m24qLxOJ-9N9dq}mwMzcF`0iRSbFUVT@)uo|M7Trc
L-<3~L;ItQmBg3&oZOAZ9^MyD7J)+)f1ZOt;21$BHNF_NnA6zgnBFM&BC}I^a{0%^lIfqSb|tz+{-ra9aprX9c1B0OR^is&gsKUi
(G-2>ESecInbatLs0YMY2mVD<6j)lgE|COb$pfw)@)O|^dtjul|8)p<^oF=xoOE2UY|NFmF~T*JG3W$MH~h6LF=2RNtf}IwY^%CV
dDs;JRJKkAKOQ%J-AJpH^Xy;zZ!q;61(?)xLQ_-ZSJPL{K@(Ep%skdY`33&aMYxeBT>gPaoZqbWDvNqe=i;<|tOJc}3OCJ$pXN=*
2)3_9^Aa)=cTt?EG(X`hnKfY{i7oaqwmG;x`5u)YpC8u`S5Ml0v@Mj=7{`UVCg8w0f#a@S{Jkhd>_IU?jZJ`0bD@x>{I!bW(x0o`
w5qP+v#OW+ixQt=5q0du;6rCaMKh&Zg-vBOzq<sd7^*TSQ|ZPKx1V7cg2_!wqqXC853Y`Stmf(8eR#Ll9kqOK*@BIOjVn*1PGdA1
Axuy6mMZ=+)&;==t}krbj2QFI^UbngGURbvF=??$@m%r5vF^jRQ;^#D`v}kY?eXhr8N|jRc%mdzsA2M>O1E5`l~xOYPH(O3TA}pP
&+6>_VapIJ{W9Z=ZHk<WfM$sb1*KF;qo$LNauw<YgJ&+`Ui+v>t4!13%@PiPdWBc1Sw!1N*o)iS+L!3>MQ_Zm+MImaN=1`jq?7ML
nZ;RU?iBE%PN6km*4Tkcy)F~nJpO#6IS5wXs@Tzj0Su}W4D`&#h|Q7Nm>GlGr$(z%LP=+t++ytN%t9O1@~G_SUo;Q$#`8MI$T*W6
yZ0LUW!u$wXM$F^YecEY(J}~Y-V5T8g>V$(mWsY@8%`V4VK9Pv(^stc3H5_Ii1WaapinqoCl(ACHL&R)A^m*Pd8Z-1{*N&g)Ae%V
3NecPhTMbmfz+?tt;{UJt5#~@$_UAba!|DFnMiw;hv|Uwf!KqFMGjA)amAe#+4;D`oNI<$dYWcqHF~vk)&^N)Ppe#uQgsnc+>Gm!
$P%&9y8C>*?R&|ewx90bV08;k6G)A_c45vLg>$U~A<s|unop>Jw7r43u9ED#^g6m^BmmLRAafFy@E>U5FHzmVPyd3xm+>qM-l_)+
d$QAUQOVUX$Aazv+3(jo4drRfvCoOkaUI$=Dp^F`7%!blx(dq-{Eg@jOwpG2WMRGPrWbc&4t`EcEo`k(?Mp2f`ZnwA#{i<MOxs@T
gf(&X9W5{o%M|dFs8fZJ8qbrAlWC{*ZGPE8*9bUVGWc8Y{z0*Xs-poEwTsDR*fM=ZmU2kN0*dJ40t2fgI>{HkhiB*RmY4Qk1{aLf
j{FOKiDZMC8gWh1HPTsR&tbqJ{ozjH&mx^>%wd^hmuGXUR-UCw*1&3?^$+eJSJciDk5jjgH^`sFpW>g%pQ~RH{;}Q5&ZAUM50BN3
osR7q68TWa%EDH{#rPB4+wQCDTf+C<j~#G$JiUd?yQN67QXUt7C#Q{KHOY@)Cy#K>16L1`k5aWB7Tad}A|_@+GS>Go_7P!++NN?f
!;?0!Kwf1}ac-GbT`+YUH5&yV)n>9qCDDsFtX7-Y-q1NiQ?>q=^cdnAM%-%KkUR`oh*F})L63oAv34;VQuH@H57jp(C98$hx$}LW
Kkxi)-zD@1od<Wf$L>}Eeu2c|L3`6^IK@V?QYII-Cv!}SZu~+5CuJ3-c0v>1neuE~b`ED|w(Z7*<{i`HqIjuG@hKVcU{)aGANU-U
dQ(xHP3lRHMRG${f$*PJ+rKusH)VF^y)lMK_km<%4^thJJA1W`r5-YVs&_YY`*-zX3KQ$gb#vX#uIB6Y^YwNOO&Gka)Kyeiaq(hX
X^;45X}OqbxIYO?*+a4(2p?%t5#>VeLJN!X^|19aXPHvw*;cwU*W0-6y$?6&QdGmp#we)Bb5Uj}d9>^Cy2-BWpm8!&-<X@ISJ?v*
y0Bk}<`Gri{X|asb+;{Dt*UCMs<qDk%a(|1z%d!}g`Tmc18S&u;Y$X_58265bKh&zPQoUdDu%4ICf=~*t2vi5A}98<bEi@hy{SMm
Or|HM&Be8`-O`YyS5c?J_w&-~98LO0q76T@xM|ASnenUCJ;nOkd(#EKkz=KQ8&i!NJNGA?C!i<KkD5EPDY$etbRO!(^e|`IjtLuS
Or@iaMUyDD!wD=r?^As{Z4+Mu%<D-97iS$Om{+*x+WUWK7+6ZdeImb-oCrGTSJUNFO2_}EXU6q3?Hlfm7v2rECj1jWNSCCbq<_`7
HM|QUREjC1QI}8RCbhG^7;g9QHwrm8J0Y}+sVwO~+srK->JqmX0~<qalP1~KvM+pV9%WVrFN-sOSotk|S8ysHmSHOJ6iRBg|2=eJ
*F`G>QFZ3_F}2ZlaW&EPFyEM1Iz`fRVrgQu245UVxa+n16`MVNC;ustmwhZcWaKs8o@LK%=`u7>Xg#(zo3#O-#8KC}<tbBEWBp^T
v-DQAT=|)do*db!Q*%x+n)29*Hn}JXl72;9iaJB}i28;9|Ha0lCRM2aQ*5;OUt(hq`Tr9e+e|c26xv&**Pa<5VOUv&-P$A~lbtDI
oZW~?bruPCb_i=Ih-&gNf{~yofPg+7UgMl{*3Y)Q@>+arUaop`+j7~Z*CfQ}lGDfYD1w(}ch3UY%UGDps`D7g12UEdhW^95)t$|u
t=Zqd_db)a`LW;Ay|IbarQg#TQaUO9RFnfUhA_szKOUAG*7DexgCumRDqKDHI6S?dFZ{gxs_>%zn(&s;v~aV!PS?wwDIO=kGKFEa
km`3H4|nswQLPP`&2sHJ*(@Dk?<w67?Fog0rtLtQs_Vq*+US<*?tg{dnTGyMU6~6u{;j!qX^IJ&Q8773;a~ZEqQglbZPRO_Y9%i(
raPrZnofIr7dL2s*Pr-IaDPP~qVJXM2Hbkw13PXTBIVw>e~hdYwFD|d><<MMK7Fb+kX3+Dwk2X6SXvnp10tz%TB43}-U87|)ymHq
<@FdT?WMyhBw5qV+r5UZmr+}qTzxNdvXRwoIH%h)K!!vqNsEnRPqWlanL%GsWqkAywp=$|xj%Ch@N+Qmi~O-PKN*bJTsB_{Gm6i2
K|BS#-dlGSTM<9qDcKS2zICtRpR_4kP(@6zi6n<dM0>&AATuCT@2nqpk8e-p5Io4vh;j%fsqyi;iCs#Uy`nWf4(uDo%UpYimlJp_
__8nWI-ec}3NfZ(6B2{h=a;K#CHT2%e?DS`Rp{cITc~z#dX#anu3jwesXen3^14xz(A)Rs&c&^qtPV?W%e~#AHQD6qM55$!bcTcy
b9Dk3XB8)W$5Ka9XI!V32fHT`#K%ug5Rg%^lHF;ND&8fl`6E?zMo?`pZm(}(VNhe}Bq=BJ$?|M)FSWA&W|jN)J}y6~Z~J5~94njN
Zh}4z@0<JgHLNUEWdVghO}29s)ba?>m%frrhrpz`+?M&NbEZlq_z*`R6z{bk7oDaY;TqEFefq=pf9~rZD6Mg?FS9+j?cCAdV}kL+
k*C6`6Zak$Vi^%w<Gl7??w8|;9%)?3WjpPgJ~h9V?-!%gsX6lk_6pGdc*XAV>+o&0-`i;G-bX#VZm?OV0-eT_=!x#Yw_WX;>gtCv
n|3X_c#Ev*(TO9FQ4y@kRqXZbpX+NHv6{k}yciOgbC@j|eoP9@DolMQ#pWOnBF>`Fg(9ZL|50U@V_*F;AvFSVfO&y|_(fqz6V1xf
v)e6RE9V}2H}w|WtKOS!zWB|&zuRrn_v1~SE*S1c_s=V78@Tu$j6I*fA1g@V8>T62F(^a%M5}dOCVI!KRFntiGam4+S-H}E!!dIz
v&<$ECgI7$m$Da-oAn<;Vc;|8HTfE^9j6{)BWj_=CFv;Ot<HB}SyB1$kFieA5eBpGG8olTl&%&k`=Wd|dc1r-eF^VA{be#e7Vd}j
x4v|3)m4y#c?oAuQ+Gd}DkBwI0g>{m;GWX*V}f3sR!mWHPUH`(2ERfaZ(m$HRA<SIv;%rVaxtg@J^}3n@(G?9<QiUFNIJC2G**LN
BW{m*qYuiHs2^`FLvU4!nWa9)GSGhksIbf(Eqni#jnNJP2P_pwLE#JRvG~>gpywog+|}vfd`aVDs%x0liR(J6t)iw)n^KYw5-oqf
{;R-K$&$U`U!GL&p~WYoBs%PupCTT7h;E64jL<IT9&OJ*QJ@<q9>xZN*zmU&Wi<TNZ^5XSp{t(6S>Y)G3N%Dx%AUl;@^BlO&c?HE
xA_bX4I}9tXQLsuxV~z@(#!1f+-iC``TF@2npujPA->%?f;|H5vse=hVr#kd3Mskpez;d~vI}mioSE}-?^)SGIMKwke6SES6yiQ(
+Ku?&vrVQ0QVtI!=3fFbSKg1kH*BY<K_EiE2(}&dWNKy(IYj3SgMb=DOEd?a(}s8M!w$0U%*pe*3>hE(GQHjz&aP>40%4u%YJ7e$
pF2hW_#<Nv`jh%i<)isU`ba%*Sq>J<Q)_ZCG5$S0YELiEmyH7pyGxZ73*(|~^QDB5N{Hy)FFU|A*)xGOfGO4+IWF8pz-i_;z|eqO
2GxQ%31J)zGEYfBG-u>e$3c%m?}D2P@2^hpyN;J?KwFI8Xj}rk$we{8Mb7H{8Sc1rtD4(Cex43I@fzE?AinyOEeWFI&->>G{ejUA
<Yn<k)6&&?V1miPPN&H^NufVlvwFMvT>{wi+FRMpBeN){5lkN}ojsHKk$iwr6$VD!VG*StI}ZZEXbk8L8yn^>IA*ZWtRtZ<!_-5g
OrRT66<Q}GqO~b3DOdDu+lx7ByPdM}XLPLCXss&@s_o>tH#q!mwc^I4JrOp(2mFU`N%i~X^?Czt+jjMHZTSB5W6&#i)j62Br`Zru
in!p*0{^$$#;&|VzZR|XLBUNFi_CSRdQ#jU#n_Xd*T1irXHlnrtKbk$=nj?)dkH+@k4YG-fb$QwA&97~YOJOS#S!P84mv|Rlv1Lc
eA|Ilvn9tK?Bg}Gjof!ijkd~);PwE!$OE<6@~6T%?$_)s?=O4tP3lGEg~3JIcIPE#_<5e7^hZ$E4pIK}yJ(<ZI?p>zNjsWyMMn=-
`-C%tj}c8!Nmm&TO^tX|xRbY;EHM)eekyny_{*OUxXK?{02Bdt9Y+XoXz7(m&kzSAG2LXN$bB00Y=nQ3v|RS$7z1BxC}+86FD#aK
bMlxHvKIT?n>X?8@NIDleyyukJk4yw?~i#h550=~%L^+{(C$S~TBi2ds-;zh5oNV_YlJ%(&b^D1zcC=I|3%4;oC0wwJE{``<FUCx
y#D#{b|Iq>9AV&|=A8c?;~ZB3^c~(Ghzz(!phI7>oXi`tA;7gX&e+hbY5x>a0$n=AM0sTi4C_Kul`Gn-GKAnrlj#<%Wcj(-4Yp(Y
nJ(Ba*(S-`&pGl_{&V5b<xKNv;Zgl1Zo2BAPH0s0Q!MKwFP7gyCMkv)2J<n}!Ln(!!_3D_{zrsSfJ@>T{SU4Ujhi?MG&VgJ=_YbN
fLaiHpf=xrA6)=2AJ8Av78r4#Oafg7g)rQ<<jQDy2;4#Pp)4wND!!7zTox-^i>Dd>c^!@_YDU_MTBC-`S_c~<<1*LH3;o5!MDOnG
GUVVd%JIJO#CiYgL+%*7?&M~Jf6mmaJF}ds>glfRax@g|@8O@bh(;Wy-IZA78I_|{RQT(Cn-g<m9;5V8uRgqj8=?XSI16kwC==)_
@HXIpf1E$nzH~h3FwSeHD+sB~*x33E*Bs^qJFOCFjH>DC^@1KtTU(Rk9b9vGg0!k{;oow7$UHyGgA1Jt?bXsJ`^-@WbH|@JDDAIK
hsNK>nShm--H|)vwdjtyX`3&xq^RER(U=7zwBT#*XRN9k+$d;g<)vKY@#1r#%Qq~0vR{VXfn5C>1vdyD9V9JimOmbVH~=1iUq2K9
^g3W-C`5nmd}vW?y`BAL^&7_=#5a+;(yEjgmX#ZS1}TsG`6^OA2CTQY%MpuP=A{?s7^+@P?X-=OkIPSkN2QnMi(e5*pIF{g-ukt?
52Ws#Uc4_JBhre=YQL6m;uqlwjTZg+^wIXfq}2SndYb%>R)SQfv~%(wXd4tadK7+ajvR(gI7671K-$1WzRW%z0eCz#2apPIn4lwq
tp?DI&oV(Pg!qWmK!!L58eB@IvUS&tC%Vn+;crqH^KYeM+5~ln@QFvvCGXALrzvVGCqKq53tpjbh+g+cU-`t--LA?0U1QOW-D+OP
o@TG$+&f&Ei`eQ`s>SJLX|O0h$f_p{XSk+84E|+g<rjsc<W*GeebU2leOFWTq4&Ar{2t=Wy_tgRxc0nPK7u`JJ;XjhEr6RXQ7yn!
sgJ+q*yus41{!BHr0t-y(rIMymZYa`sr4JX&fHHmaYT}tBh-{NR&7_b7^_}1&8gk9bpqacj!Z6LZSt@D<one^RFU2`KT)3$pO0Qr
Cb*0^oQpHe+Dq!|2@TnjXd0NO=P~zw4Z|p5r`t*t3T+9qNC_y6`))&@zJcMt(yvH15h9EKnuwrTPeTDp0bmU5349^wZqGH0xhjes
jn!H3&*b8W06`>JPx@CCL#=GV%PP^5`jYA-4JSY{b4HFPr6TXT7?U%7LA$^9$=6{gi^K5y=9&D8>y97e>G!uYnG^n((^X>Kr-!p)
@)wIsmFK+%S7S_rD&Z)Z2h{|-{1)-3-+IJ0yAHdsw_Jm&hcc6Hew28QaPTwz0j-DA6fDD?*`t;)W}j=`P9Kc{?H%bH?h$}qh{|BA
xujgxn(Y=>8W}uVfHs?Wqd>n(*ZwRQvcjfSI{Qwe-T6>U%^6ZzM{ev{;rIF1du6LrK1&bOSL82~lfRdz$M=W*n|`EaD{o<MAGs{3
<|YtcUfteFCMgMc`^L4Uf>e0pctTK-C*T^dmt9K=^X-bQawxf1GAi;1q5q!EUZo+C0d}cQUqulG0)_`*63hUEJ1|@TT!3#LdY&U4
vJ-fSP`8k-{)HW}?u>xQ8?`a%SqY#jYUjhAe)x3TW8=&&-Da?DI^3{QEA4eyFs9;o?a=BQU)D_;9$xN!7UnnoUxbcd7gXmq{~A{f
Z{S^;O-HZ1)@UzM2FI<N6?P3FT}R3fO9cO=IzUEP5pY^c?F0A@{H3Q<A(Nz`8%UA+1xLfXKA8m=@HGb&TmtkTC~d%T;F=&Ffsq1P
IC6AIyRgSWX}A>%@(##tdP(e2x|^DWkdlbO@oHi1R1dNhv>6+IMZI|3uW>L6uIf~q1zfiL{j6-Av$w`}C>{o`S+;8){5NGgOE*uu
J(u=x#k<jd)(CnA>>TOwl=czK4{gml*4*I+%}DXg_^&_wtr&Z<+UQ!R|CXc_ArrPCY~WV6L$>5QzKjhFeZ!+U5lQqaY-sSJK(j4J
m_VNZqdvO?{xWWE1VMhv1)IG(4J%HbJ9bDpiQh!m-s37SYp>nT+41QOnijHr?txCb0;pxlc^yukw?#e8x2_Mhd)?jGgZw7*^hjP*
FZ9w=Tv;hObeNjnLEgmb9nIqOWgO+RkCj8ME@fv<OZqzn6GQ%r&Lp6jiJ6R7*q>{kQXGu#x0FIa{gg*EyP4_W#3E}^Pr^d;odKf)
zXZ4j;55K0Abrpm!P-36JI5e^jjWqLu_5h&`v5k5Gr<B)+<%`6+nUD+)ZX%b5*9PMNTQ9Z-0!orqfOmp+T7Km!L#S&sjKe(&XWAK
jLyt$7V+$-uf?~AlZlsO2lJidHPz(cxMP=jNY_}}C`CX~{<KFVRU#I^&aECeBPE3KHFoj_wuBbb$-$#QB#>myrq%Y;{vRVQN>li^
5H<WCkdD7U0jECuJu(CDF$@uuc8H&_dp_?)tiu^i1Wrr0m{0~%>Z6Y31{b*)2er)@>s;#o!g`a+1vy_zT;{Y_s+fB2o>snx_)CP>
+BLyL`KQ^C#j4%Zp8wJ%@&vw<*TB|i7W^9Dto+<~EY{mSdmaA^b@5ELWO<DH>D=M(rtgZ<0EWHrhwOzGnb5YXdHViT%CPGMPt2E?
S%iTYBvIl45QAqqpfT(=fG_ZBK)sNxKL3GwxIi=b4%;nq6mJ+leNBAfa7lI|md4oh_#)H%L72Fgg7oyD(V=%NRPAU_Z5Qz*GwM^R
l~xvfEB>8}pB{(q59cfO(OONOmpEituw9qlZuei?<GIT<i?K*UR^LT&W8=Oqm^2WT&`94FZ9m^m;-tHD+LzcAbq2@-LjkK0n>sW$
_>>(Et`FAezNr-4kd6N4JOu>gG3-0WH3VYV=D_U1S$LRvQr6{#{=oskJsd<YYFz4-;>)TnOLUV&>))*|3I=*k&SECF+Nzq})&_4f
cMEq~>){{YtMtrT8u%9fYwVgFmRxph0)OZmubT;9lpP2S@hL}XX{dnC{b*3+EcwC3Y8=kc)i=nt#LWi{cZ`&aU!@y`Py7So8<G~u
vBOJaM56-J<C40;KZSvC(sur7uuRwhLAL(B0XPKTa>Q$9Z`^{=(?aRtj)v;`zWoIh7DWD3(Q-Je8!Y3@u}#|c4p0j53DT;Q@>Hf3
*cN2i-dz7)ON~f9`CpYD=9ahL`=_{&qEO;DeCsf~z7xAI?`Ze7c8sS+-$7IRa-*7G4-c2$qUQSdz<T1n;jmlR7c?oc#?Fz;S*a2x
s6$I3+F<=!M>e%oXq?<$2q*lLAa_u=Ak4jM6q0z%d#`$~V5~`CtB^E8iTNuH102|>Bfo3DAVbT>H<efxN*KeLTYd`9@VC84_XLi_
6@_bMryZ(!KaNqBt#*V*HhpG`tBbYXpM;^-yNW$oc*ZZQF8RJ<AM<}f^wr(|adyvFt>VigX`p8wrJ=*DVTC?pI$!t-S}fSFm-dx^
$|}hl$Xy7|q~i`9jkwHx!#eXHhQ^AW;aKfl(fF2-nm}j%RRaLyEXT~tV7}Oj0gt0_JMAwnt#Y=_0390bGQmtCWHG%NlwUqJYX*92
_8%an(|aMXs_$qiyGM${Pt_hrsxNO~c{#3ueWJHtxZB+OoBY3A^*K+JHb(BE-gwX3hZ!<^8q}(^UKIkh(?(J2lL)4H@N`{osxx&k
2wa$L-za0nKf`#?N=SSTL>rSCMfNw&K<Q2-u!n%zAg`!_{v`f(0WSkK`s5N6&*;_>skkk12S)F+B!jPUQ}KEt%?ezi5gJEjc$3Dn
r%g?Tb6fM>?p@Baff-W2WE;0`LwjY`r}I;Odx(C)b`95#zDC=`dtQGn9^|i4SEYMhv!oxKwHL<;^?24%b}q6HDz9tCqv`qjmUnKm
Wvy>B?l8BObyYno{nCCYq=?Z+F8efNQ4B`*o6htLoa0(rhVGawXp1nWAbp@dof~s-{b>m5=~OmQO2EjH^s~nSXJ?ORU8G7>s0Htu
KG$-24Jj=t$~owI<CfN*l|sK&j-_Csvz-H{keg{k&>>bHchr2Wb}qLpH>Y=C*XMSSeuwV#eW{)OPl-;A?&XbB`4-=l`4WuO1Qs+>
9OfHMYZg<dy%o*9WoRi_9f3tCedQJXXmiqV4856@IR;==5n{X6oeK=66qLc}-yp@{OaLnZ(fz6M7Uq23unB>;MNLN2`l<&o#1s(Z
5}6dsdr-@&Y+9{2PVM*haG%&Z8AN$o+Mc>!B{QXa?$s9^uRKdohPYi3f72}?d!crDewu$Q9|o5@2aU7eCr+6U(*dP$b)kExV4x$I
UXWM`bwGwZK)7Ais<Q5Po|c6w8OO>bw4zM!8y*Nasnu!Gd*>SsFXaFtP~K-^l3&>5-eA>z9cleg^U4gQ&VXV;=OQ%*zz(1^P&l>S
(L$w27#_;3!E$8*<)G`j<3A1n9F-&yyxb-2bzDs+dULbk{m<)F$0PkM{W0M)>GBDAK787Ki`y#e^SV)5JiaSjKc>qyb@el4a4L8S
e}u9Rie~Mp{DV2O0~?W-yM5eXSSVC5j+{t%gE8K19jNQdn!%VG7dH&x<Aj@{82HX;+W?v1QakT2I{py$nD1c2@SFjSi?PIeM&1}m
8JZiY9<8AHheeJ2DvvGsp9ZE>@Xz>Y?}}m~<lnRNG|gU<ThHZFp5^v|F0V`9%a2WM$k<ExWbEMVS^UX%$$d9^y}9r?E159(r&kVk
jCBQ+GvlQ4urb8YR=pR(C$1u?HDbJ-&TVTczmp;n+z_k?&K=I{R2eM}mClgnTE}qT^vf`gU|OKRfZN~#fXe_r{qX&83UJ<l1_5ux
y7@5|HW_daejSeQ+M+MUJjs--vd^2c*VZ=w8ol9!U=O($eNXjL+g9{i<X`{1Px*rKh_!fhIDNjne%?kGMsGjU+QO*sN4}iInd`>l
gQ{}6WxG}RBNLktDNPs~3DI}C>Egi=PoY9bxt7`<QOb&AhE+hA-A_1D9!O<6VYJq1P^b@Kz=Ar10`h?YF!qIqM1l$#%RVHVU=hG?
f&lA@Hl<LoadR6ITSArN<>ih`mOBe?Zdi6yjr^>n%NXj+2EsM2#wa@!OK@6RYo2?Uh+&gPo4TLYNsp;6X&-UFagS-eQ;a5zd#%*`
q%2ta=4yO8ezixMfa+u<l%$hg5c<&bnv!nVm-v2UX{}f}LkK9f6!ZIm@le2XS#uRbb>WhNjq`a!1_^En2=4vCM2<vf1Yk>grF(>X
B!ap&+}a4>59r3@(n&+NXd-cdyM2U|5|N-_+rV1nVTNe$xHR00L3+c9<VvS{=_bputR1hRu)O)v7>iz{j$!YR-k|2F=BNxry(jKv
N2{tbHXkwxCFbtX?luD(-@Rv^uf%B)cLBxl;9_ssTZUZMRGz9P3vq&unGYoSTyN#A`!a0oot>-A@j+O<p@o220e_1&ihspl{GkL~
WGSUz5-XEF150t%;m`sbh?(XEpYt+w8z%1Wq0l19$8V}^t&}iDGN?Bs+b_Pt#F9yPX6~su>hf*OE$*&?W7Xuidgs%Ve27~pT1dKz
8_l1|oNW(7wwFIBRs@XA6p&S0EF+}od@jq{Gwbd7@!NR5^in-W<8G&SUDaAsZjjti9*M0T`9|WHAQ`jue~Dl%`h@iY-vYG!eJ;^e
ypp++`zTr|(kZYhmnw9Xy?_D*$KqYuX(D6k{1+hhW>V(-2s>$p3V;^$d$H}PyzvjD&ZrT{@adCZiRW6UTV4xK+O=KHO=(;=O<!lT
N4rn6xb0|8f6gjR=}U*k?BKaya+`Hl(ADu!ey29&bHgbiJ&u!3xjqDz4cF||#l?KY9rU!cqqX8w*wc;xt$>ITe^@?gg+PA67U8r&
!WU_jU6kk)!<DV$`N_!(Bns?Hstc8h6~S5qnDzG%fH4Sefuk76Irn%GyPttcO<YE}Gv3^-XLEWzZb0vbWlG%7x+#4%OEyS0FSh)+
l(-Suj##XoCS7Mu=#Et%t|z0{kDtva`v0XVOIz0%e<YC;V-iQiD1HcX>e9}dwFa0rf^BZjSjMtzc2F-4_Knw!%}yBlYxk!XdYUWN
>)IpQCxglJN`538W@pEEhgK(9$4w{wiy}%y5`_f@3A`1EGQXL3dB&U8xgO{i77|Qsfoib4<%$stRP%yc!qW*DQJj?|(R710p}M*{
+Vu1S3EkzZ%8<#4@ImCyV$^;+oPlwqGK685Su9&`*bA@l)ho<P%T{|VCn+S!pE$}XDxXP~9N6)d4ZM`+Y&VXqhut%x1KE-%qYE{a
L1{#h1FHcy0rISHP$@z&IUX|RXjEL}T6`;JGe$a=Lpe(hTh<bw8Agf~#hedFUtX_m2L)vx{u}R6wpj5r%eQbaUb{=Zxx*RAR7mSh
;#Uf-+OZ0C33*|Ty^fxdfs>7!o}RguU6SRDwTm8x2XU2e6<dW@KSg0Y=HQi!se-tA)OHc(6wz+jD_TfeJXe=X!bMO=G9*j4_ch8f
16e@N|3Ua*K$1Ydhn(R+Wj~>QBx}@EqFX#8sUgXeyiJNs*dgaH)+j>)%MJ=Q*n-fyhOmueO{&V$)0<XP)5ffhSc_u_;&;EzJoRF~
=9#5srC;kTu9$3LZ1pK4H&ie{VTa2p&N0mEWX0s`WwGQCSrXr|Sff$E*1gpbNH)pI#%IQ9JPGnRH*B*~G*7Pm(%O-d)FcyuA#tB2
9%>k53Mnd}78IRd6<pZQz$R^@bfJ_RN0W?`aF&D%-$Ou72u?VU|4h(Hv{Q^+{03<hG_&X{!e?G?pm5qf+Cusu`q5;(aSh$oMn>ME
K0~vsici8ALRqt3CCZXA=M}DULzn#9SC}>b)>w3(cpt{NX!;rg|C!nOv9XTvtE!fgeWGLnLK-Wg3lixL(%IefGp94BC`ERP5=~Is
{P!IA2i`{WMSki6CU=d|2-gd?0EP%GSHVHSJV82MUwlZCF&sGDJRCXvGaM&@B>{P?FNJIgp#anfvnL+1#BVC*v=0F~2&r@e)p!}q
-TJ1hrOlz^aSB>cgq!$}xd8O>1mB8}?ZLJAZ5>_$)+zRpN7?h$zS#zYd3_ywJ7Wi^n!n1K>U9cL^2#STvKg}ajl>16Su_jxGRa)K
3J}#_iH!)r7oiOpI}vkcKN67euOEb<ML-)%xl$#Px>0J;J+W-~FFZ1WC;}^7BjPOrusCiUPeDZ)6Y#r#*`A~_zBU|k3ho3Jl__O9
b!?||c>wcE6PGjCGak%SjEyY0H0pSdcBfLyroZ{bwc?c!{15gATP&^|-V6rmCCwSUHI2<-wNXU{E!M=0?=+SkrthBp5yMrb>BFYc
Ax&dSCq-NLACulYTpsEg246U3=r8amA`!?cC>kK1GQLuyqH)qh(xIeE_*6K`e*sw{Lc<Fqq9hTFy^gb0>MUFZavA840bhxaaM>Vp
X#}YwAUQc%Epek0LQdLyn!S?vJwX15CA3U!Js8K76?&wk<-=Uy{rD{rI7KiTF|5zcE_`-37CUzkv~cx8Y3IieWi_K&p}kJXk9JS;
ZD1J-+Np~+s*q^aNd#$m#NQ`9;NwgWi{-_ph=%oj_n8IoUEog`J9sgpp93+(aRi5DL_~(gl4Xr$uEib$nlrwkO<-in!qLQnU<P;1
aK_Lb{ZPvh(o(BbT9(;ZWtuhGlANd?zffMeZ66zqV?`95L=A1kk&V72)RpSg`@RIW1>E>u^t{_dz}=>XJl#?CE`<1ql9)a;qczXP
^|0G~zO1RsymCEvu%xIoI7K4>3yg)h$?1R5iPQNoXrmE23%Ws~mEx3<ltB_55(XuU?V43O4^+r3NgoMfNjAuDIxF%NGR@~nozV+I
P7Gm2s+`6k5QZa8rd1@H-(V<cRBo8?YQKO61svv--J39>jwWF(y|L1?cep^k%)j=3wtrH6ba<6?$ZhtrP%eE{nNn!Z9L(;?e<EsO
5*~AW&aLNMk7zWXfmrmZ%o;%=;0jm<Daxqurby)X0$#;H`o#vY1hlZYsGuWN8;utQ5~U0+54j4(**zjib;*833dO`^31wKto?u8I
gb8-)AEO`KO>E%-p&ZmW%~t%hq`|OHk6oeQeY}^1h738CzMF1Qo6|m2$XUE?A1(=;_nPDQR{5HCdu>zX7TGe%#<XrH!AG_|DlS$c
92Oi2^}Lbrq&AYYe;7xvNX;Rt?8iAJ|3TUyrnhH4RLBfHFJcgpAlSlf0KYEDC<ag{kE>3INY+S<M%*D&BXc9xA(SN^$LA)xC{-(L
0Ne(I8OX=$HONMHz2n@v0#ZI$cEGAy*`Ns*gU02|3bX6&DeSE07`ImI$)ilkRnlFxXs2!^b>ev5zJa~DzRkO^yMQ#4vHX@}Rua(a
POZqo%Q#1%L32J=c%SRn8J0NEYu(8dsg~%(iZm*5q}c^c#mz)=#s%Pgp?W~}LGJ*^0HN8E$zz6KcA#b8UvMWPAVDWmBmyToE@Ck;
MJi6dEwc&eNFejzu*#v2F87y?7*V}z@u>Ie#fYEP803lO?K}^G?p4f>HPoYgR9BHBnOvz_y-d@d+<5Bz<9*ld*p1J<sSSq<Qi~gv
XZ=C_kL~~UJ+BVOo<Acv>9Mszf7Pk^{rAm%Dl$qwRdO{dMT;~3@ZC7Q*rt$XQ{`}K;>?3~LLmHY0UgUPD%2=-<MR?T5_FP$2}sGD
$c7S{6oQo^6|VqtgEsS%!`IBQLUm8uu4}vLgz8A?PyjAxJB>%5QiEQ1Y-N4phER?+m32)((N$6=RG!#4n!D}%mQ8kzmakT}HiGVQ
&nfJ3ELCbwDrD&3W`a!9NjpZ;!=yeJI{zHrjb;q7s^M36)rgg!<4@6$zu@!eLgEYtnX--S%QdugF)#*!p@0>3hkfE7u}5$tjUL&L
`6p&5`;!@{%q(#PAXK0w{p$#t>W?_USM_K6g6{^Yl<tyucTCr;I?wcJ@5XNhQR`7|vHR}dbz1!l#5h||D+AhIB*Ug<brW}wOPub+
++@m>wSAGTa4#*qCI9i6nHoEaT6<_@`h|zJDM#PrV|E=l<(R&>kP2&hLLwdr@%h*yzmlQhiaC6Or-K@E)Bs;28Y3Trp@7&gY!~5`
HWny#KMXdh7%U^QNc&?bfCa<+;tfP<7W5fT8hZ`GBEAz+krkCs)}5618DQB|-OAjxple`K#v^2(CVZ8J7cv#DmQ$A7G%>e}*T{G7
758<+FL7_IEcmYDDC4V(s)=bcB#63Oqu!w%V4d%u+$O&2&j{_M%iIYG%eV;e$yN#{E8FM2WiAEAWS_u@=hyXP6rv!)-7}UG2IED8
SpaYYi~>OVWA0=2gP#Lu0(l7q9dL*1K2z#o8sS$_mGKlvjq4RE$_eGDsZW-V2kzY#S!KkDLMX~8D0zvw^0lKVoaoif8*VPF)NFub
5?~F(a>03DPTfjgXIs5kMppx>BSgYET`yT8l@_7}vHQ&8IdY0<0?X)K%vmi}uv3>z#7a>_3V^=5KXI^bsAv#j(qC}btDbulBN$@k
f=&g`3WyNi^$YLE>AQ?$9;0|d`wDmkvkcbHV>9M9C^!y3xI<4zmP)x%$XS_g`&d3sZEhi+G9KIE`(l~>a!_ga+2?nchE`u_Zh50?
>uve3#lP6k-@nHn?tARr*|x;y&CGv>mRXUyd<bPUOyD-y4Z?jR=DuZ%-(_jtV@+M0m`7GMP;O3oqx;c$Puq=6O^*!P&V8m-fT>II
hoO#47f8jUhQn&vY%0HNzq5V=(&7M$WfuJw{u$C@YNR`BxUIi+)O?_dB$Aw*z^c+aZ^dxY^zt*f{9NPWz(mT)Y)kM@TG19%Zq}mP
?A(5DQuC~{Uo%_2(ClxVmk*Aw5Lonius7=TTC|0>1QwSQoKdN=4Ukf?zqi0wX%_@#!iHsZ8Wh!bgf>`K1O~&%3CSO)2#^(oe^H0A
XMt2<G(jIR1;O`l<>0Zw3I|$<m=$=<%cQHPThL_p#uNl3{7-FH0aaDIZD|A)kVZPB1p(>qkW@e<q`O59UD7QfT?!t$ySs!#h#-gV
E(JlQ9^9)}IUN2s{`bEN1IC7N=47q4=U)4RZ?bl%5l&ObT<=0p6U`)b2}{zOWKUNRd21htv&(Fzjb_%qTK;&iONHm7gaEFmg$}0=
?}RH6(xFsx7XfWItzEPNwyQx{hP&9<X&AH9gdBW+Vs`#Aigv7ptoEcrwXkk1zRyPKRLqDCwh25yTQH13RY9UW|IK2pY04mskgrnz
$*bXz29yW`5(AG`6;O3ZSu3nv*3JEDf@Dl8u4r0zuh)SfFQ3GultDTr%IEi3@45nGfTz-39s6lt`2xtSMLh`Lcp4-}1+X;<KBeC)
%&~aBNw<o7N8iQx!RO};hMns*XL}_H6T^ctqb2Qn8K=q2(W9|HI<o+G>zvmKYh*N8zvx+=YNX!4_f2UWiINEtsbhX*FKQ(oBr2#l
u1%@@LX%EwmN|{b28AnegHQ^^m3;zb8h5}es}*f_@3Xlj+h!!ODYGmo6<h+08n+_TBXb#Mu^LTn<$#G<PuR=uzi-pGFn_uK2>yJG
y1kh-o6ZYURyG}{Up7GgpED}a{^{^gn&n@^LksIBer%0t(~J>5OV-6F;TkIZ`c=H{D{l0rb*Vz7K`K93K~XPQyM3G<Ag}g#t2SJ*
V&V=PX#2Fy43PYNcq{Zwt}0|JS??1w=dks{d;*~AmNB?wE6K=YR$zj8z0<NT_9G8KAZ>ZfswmCk@Rdm_$zi@T0Jy%lHDA?Nwednr
x9a;OTwUD|+7|aS=5lrhO+);)`msW*R{c5;@Ld4klY1qumW?074_6=Y?WG$5f)3-r4l7Jm6F=;0rhF=K0a}!dTM%<U>F1VueifAv
dQpE*jhy~D81~&?4v2khp7}SbY9#W0S}5h7rA@pxNAc)s(fdLIDk>&DhEnD9v_pb8mH<x8`@L4cg3wO{lZ5I7z62i#;|X+FW$!EM
2I=*#jI}KdSTMYzc9YCkVR&fm9ToqBa7zryQ{F!RE=kQ)fg6N~q{~E}|1bHP{a5ovOifD3w6ab(9V{9}eVmd`PHr!DoM-#S3(W>Q
4yQ{|4Lg=fZjV5bZH)Ck`wiAb)*Gy+Mj!Q_HDmS0_LQXbhQ}!iOI1IV(+(C>P&9j)=v^7;9kwRQh>T3iC6l&D4sm{cYhV@s@}gn?
ebI>jyjXDl@kJB+pLCzi_;G4JzynVjKeMzynAT5X;fouSR@63MP$}-~9CNLaj~PczlI(oV$+(?g&eP=n8ssgLXO+5ASTeV#Wnqw8
+An!>#!J+sxnU(+WnG-Wu9pFt+mz?joaCICRGZXq+jk5JTMjGWe3VoL=032h>gk@;8{R1$1}b~Rfr54FEc<n)toE$hNQuCy4V-Rk
N0xFa2NUhxq{U{ZcFn;3FCs}i8|Yx-ZGOu=hNZx;^fqN8nl%H?#F=m~f)>B^<HluQdC4Q0q|?mDoDkJ5>*dA!OEt0oarMmqR8j6f
R@3kDPE0duJC55w1+mi)r{#Wq>`*dq2*!>=*BA1g-edgIKZ`nd!z8KqZO3tvvTsSCNT_#YOQ0Ty7^ea2@a<)8HNFF!e)h>FH<_2w
628=_(r9#YszD<+KccatS4dYjtWhr};6u)C9=IuP@V_K&_FqkUw%FPeZ$L~z%IX^kpOAAcUkP7T@SdY+u#}s>ZMZPs4r3ubv6UsV
dUCvT{31awAvFO3p&Y>|+akLfyS8q>(JkGgMYlcy@1m!>+0x~{5q&TGx)>@G86CcdYJj2&z$62;@DNF7J>viID{0(cNn6{PJ6PN3
*#CLw>HC@JYnXp{5&8d4Sj=h*;8&>)U>b1U<OFS1**l~e9xm<R)Ez7hZ^<nfgHv?VEbtrb8mDTlLN-$iG|g$N-2Al1jz<6u!=Jz;
TQjDIRqi1vGHrmm<X~+8L~hzv!-&6f!-JCBZwUi`CT00g&*mS=5qc0-^6jg{7zeT}49}~#ABT8*w}jeZ^>Qf)iJ;`LFxcEgBo>E*
h#ALAvHY)MHoFqD)&FD6@E&EBWUD;%B$z_2D=j5q-|^w$eb5a^dT%Lkv|vQ>sVoybE18*v9I_1r!_r<aqCYzE;LlhS|EY*1k^VFL
JZKNi(k&Bj;z1^J1-MkN1_bY|%1Oy;VaXp`R7S5iV_HUOS_Vp~(X=A)a~#Wd+${b4y{-#bY}y2>e~4^_UPo5qT(S~>D{V-IXkjVK
Y92fQhHMQK<ohz$pOrtGVfN3=tpDj*`6ENLGe-a`l4gvf3?0fh+uUO5`)v2)S-17q<`^*9BK3ws*|_Yh0{KRfA)>yo{Ko6AqBi?)
MqMa|g6bhrX|g{`7aSC~3o>}3yRE0I%iZP_^cC}vcn+t=S;GyFxN!puB5Ik(=9a&r#)gdg_Za<OH}lzlDy7cfYnXyw>+!9XIs?bj
&D5!b5R6T94Z%vjhTWVg)qZ@yA*v3zq56C0cJzX4oe-nYcnOMo33m1mW7_Yl0VDxiHhgd1d2am}BiN+XWE~&qHYiOi3j}-2ao`;p
X;~iRZH;Yl;n<DkvCNi#s%bT{>25KwF>bT4(QY=`DfXS2{_5}5fFJRyp~<J%T{<Yxy&YBg2<=J7X3=xmG03*<{Ne?|bw&DPv_1LH
B8~jhBGLR-<2^=-iS^~Lm1Iq};2hI2u%8tEculQhY2BG_g|@_qG9N|c5x`>fv{*C0&n)ds<m0q)QIvp5T;oZ_eWIg|_o>1qO6lrY
N=#&QY6hNm`XLP+5zI%<cGz1_BNVCzMpKb-G~sYG5pgDN;7p+7Od#X%!Qt>B;?&*1sYA!9L&kB1!*NB#Il6&!gpPA$0@;h|Y?p3a
SD8Ns#be(5cSQzKe*QmItf#cT#hosYPD0N2yy%4S9yySLF%TGT5T5v*kAt0^-9Bk_LXs<yvwcER{QRw);`Z&^ZJ6huSjENLF>hn}
oPYD?#aCMXfq^xy+oiqJb*?+x4M!(C?mRmIhpwqB?x`z9{VoA{tha^&z9|eI`~Z=;Aebwqe=k#k@qT$=<Lct7QK!+kW#)Ra(3n%P
2eNQFlP|A0;;6?{QxQ#<dvw#=6ZTAT&hr~dtG}GL_1RPSRnLPe#754k2QyX2se3}WWy)J`c#WBQ?qnNh8u!UnT93sN@0jPLQnAdM
Achq*rQEehJ=oOvh7=2Ua!+}SJ|)+h<5{#@jb_F1dPa-UdL=iBq+*@t0@u_5`R=9`t1Jipb7LNjdZe$Stsh8Bq@Sw@KD`}-p*o#Y
$YEb=ThY6GxQP&Z=akQizj$YNT}(DXoKl0Oc99g17_WW-h{_kz{nCD}eidH)o-18MZ{&JMF6ZOPwHI!mWjscXTx<)}tY#Uc+LMm?
Y~v7F;cE)Dkl3T7jLB@5Tkcl{aP_U=1-!vUc^o-dPV{;NyWjeZW%%t}N3F&1n>+O2#f>j<_A@4oW+Lkd4lw}586+S9#j^JFZN7w^
g#%m=9&HDLvuIg?{HX8bC{SnK?1Wyk-n>FonF*GK@Ns!czTP};i`?ej$nGaG%8ATJH`NXD*_<r}yO-=jz8jGQo2ja#6{Bplz46Qf
As1L1b11x~vto1`n0yP0BuMBBl}{EhfE}RJ!o)A7#9`V>KE3^F87_a~SYSHcwA@WpVMH(?lll3=0J|x5{W?)8NaZdgo-cCpjpE4H
tr73C?)MUq0Pd&6dH3^E<ww>V-hQpH;~RvZ@6^KXnWaLvrB-$m_2}K9!EP46%`oj@h0K|L-6r-xLRO|bb)c<i9|A+5{@Z~2{V!bo
DY3~t$U#vH9}!5p*Gz!iTGLUcO-!ovqXLN;*6s#xm(t3I1`BM)KdUw=^Po=Q)Egwf!r#SI3y}q;WNuNpo04z_TC^RZ7=D1=9G9Bt
m0S!4yKGluVhOc{2grpebbrEcKbc~uawEO}DY76$b+~k7-qZtuo04P!IH>ahfT?(c;R}I77_8l$`pDvkHw~wvB65@}Q}m33P-Ecq
)+#Nv%Jer&iar)_Fo;dt<|2aYr_$~0Ec!W|%+xWBS%!VuOZHK4VrV3o$gPLNl}#=An7t#Km4l4t=(tp@IU_#DS0QwMe>^B7v4fVO
*IT<D{-EB9*K(Az3UT%8!*GcO-yemR`KCexQhV5HC63+j2yn|Kuk`nC91uE2oJsFSrj{b<HJyM3k-RyOUb+cn=BX>&e>LtEv(j{z
GRR&N^xC&^g{$;9$;86SaHi@bcVLSS(H6BP_br}rUZfvS5R5BH<PpI!-iidN@TVYZv5i07Aom{d>3@e%v4-1A?8rRoz)45Mb+Ymm
B@WD%dz2pUGi_&3V-RC;j1I(T)WN4r1WMe!4?`Tr+6ogSG7Y4g`}7<!bj4!;4%N`@ZaEXlW6)YP2NrT~nU;;E(?(r(lAVjiXhph~
3Kk22R|ZkDqaJ0qMLYWOp|z6oCSrdgAuYg2nLbGc`-Jm|lJ>n@S1LWha=;s3mA8}|S~ULdT@nYK>s9qSlX(Z;>$D(4iPA9)=4Ii<
;hPkF2AOulKVCgHb@-v??>i_G90j|MoXA0xVBcfA>|obENyJSm_5pjzcEprpdQ_QjnJ2$)&sHmI)XHZEQHqzjeAyGhztn{tGhQK+
%ZfV8>$x83Ft(G|SnP<@+|Z*JLS9B%E9OswkEse3Z4vfpUPp`@P=OijpHE>$^pm`R!;A9Jsh~$egCoY<6`nWJdfWBNX4tkH7YC&-
gs8_b%B34y<<@2eA99*&FHV`AZvL)xGrhdD*n5$JKDx4E;;ah3!h&&CS4EIlf8HkJ-mVn*1Pq@^G<nyBC`e3!s%@1Tz+ezc4oU>(
54{EJ_T#|6+=z{_M`Unf)_eN^aqr`}Ra^X1y%~q_(MrB|l>z4I!OsY>9PzY^3)lERP@sELq$5RY#9*?gkhXONQGB8J8q|pHOPDiB
mY2tT2K3VKWgZQ3z>Ss-svK@+qqTGlC(IhMGkD7C;qsj+;&tOnMOo*X`Uk{*KSIeMCG~x5n(&Q*WXgNWnfo`Ieat%Rwbi_ak)NZ&
o@VK*fvq~87>N_Hy5$Uw@sc>A=biM`8#;Y3UCMeDhg_`xf>kEXE_^7X#1sJu+2jir#p|zf^2P>)$TjZHT};?3)MwS??RzNO;&vz^
9$9d?{Ws0+;|c~?x44VHgRt6OBGC)I{NXGzDsaLs6WsMK!azS>X7gsUGfAeiY;a>#hOXc;s3eWsWB09YmQp({E`~7dS}f&pYhm4e
ET&iPGbP*7U`pdGigzgQ;oluo-aWG56n_SqY<B=+00(9PyKU{NUrg@Ai|O|lbLx)jx4?6?V}CXfwd%?Irrh}i)L6bACl9aIXfVvP
nOxD!M7c2C`>Z2#tS`cDp2sAHaGv9oO)L<@s2?+9(XpJ-tCzaWWbX+omY<HZ#%Xf11~JQAaNE+!`*`Drw1r4a(SYY$uX-0zd4)8|
a-ZbZ%SMP(B_j{m*R4`~Vf`FAOHmm45r?9IZ$)6w+Z_>ri;m|v$GnMC5K}EnWfZrBz_Yf5JoVOYinzjNWS+l;S2?A%VTYSNV1K~e
+OKl4ez4z|Epwk8HH}T$8K_|F>BYEWc}nlt)O~k9q<v77zA#@?H13Ph<6!5JKvJ9W@;<(5>xQbCs*jjvfg@?vhnuk2N+YT@+Oe4H
HL?dvg|sFlm`nMr$Id9<Qnv9$It)$K_^H;SXc&c^i{J{}R1zM%Wyrj1ex_CT=y2q4Fc9q}Xs@MG_(Ro7ICwnlFwxpsg$cJ3cY0Z<
xXlv51aEt4SR#0ys+(%9$SGDxbvrMf1uhXBCp_{l+?=~$v_`7o$t?kS`#1fb`w!JNZ1;SdunV)F_%nk--5PH`ExpUl7>v{NjhNz1
JEI33S?q#}DCl+UDMJo&=)rpYTBdPpRIyn~nY`55P><&~iVyEi^<5M<ACE+61et4cKJifFR3BwVk)Bx6iQ&6bXFX$Ul~}SlHcC>j
5zV;x>~O3Bb!NLrj#(&p`pcN@&YcPm8?E66&!A7l4cvp97LSWsM~thVTUG-$T-@4rlU+U_JlGHmiq%QWJ-w@Q!`HRv?OrpmoUK4K
sr`)|$!G!BK9`K<{Ot~lEwZ(l{TF>_Yo5^_xiy1Xz`|xFa`677oYmAu^;zfS_a)6WBEvNLgA+%gvjdyUi$WjLc#CTng=SY4g-WPD
7losq>R13$WZUzl9i_MmrKB$~+Yo4I>?=emA<9O@E>0ztOc?pb9+*mqyV6G`Y1r4@*Vo6xZoJITM!CX6+4)gP29!W$($7e?TtiY;
vyv*H=vXynb$GgS<lZ>*Y0q77;PA+;aYel@I_i)Y78Rxg_88vTCItTNE^LfrE1dK<n3mgijZRIbGq+jKnicmxANe^W$1d-c9<Gq8
-@$I<irQTq6vjG@_;$uV_^F9X#6-`iz5a7DO=CQMf>}4_mKfPLfuk9@PaWaU4_IGgrui-Cj%6EKU@`VIzsxi}2s{9z-$50fIogUX
!M5Ys?%QW|SCC$AE^OQqn{Y8m%2*o$#`hFVwnrL@)^20OJ8mtN#d(Bq0zAL)iVZ2}3g-9kE0$2pNhn(18B-!tKrNy;wCbDwpfFrA
xOSVzf4-zF6KSd7tWY&+UeLq2MCAQIv=I-Wf;z@B(n_hY_ZAJ}DAtzu9<@TeaWsID+?kU7!6%OopS>GI+!Wc5Ei`tzUoyWdSvwhx
s`LqLxOMYxMdVHO5R`b@kF#5OFV%dGDdB3~EYisy^H1oc3julaY94s-b?*1xImVs7S)b9^=TgKwQ>#-y>}fG3*{`vc*r9qq-wM%A
0>K!SuWDQ}|7P!7jriJ|I~nHm<>uQ|x{5ukEY1>&SuPAVu{o%B>69IKJ^9SgY#MlBUYh8tPm9O2mSNo8eWU-T@jLYkYFZCg+*C2X
XO5ifysOVL->r2tS&Z7$-eV%!^Veck{*ZD{{&jl@Rh<moOz>+-mNKcOFNEC0tX?0#+u8=hC~-eftB-D_CC+%Fq9fuC$KK`s&Y?c1
qlx*<yf1%8{G;PBPmNM5%R{rE4T@;ErM&y5%xt*m-X&ARx_h?KSvbQ>78q+8V+npov)}!P@i@xmElfSl-M#{|Dg#1^NJYo%SS;dl
k--C#L!<&_joqH;n)4%d^=&CDz?U&~BDy3uaxu_Y(12F5GBH_-WGyoJxrIs1sl0hFj6ahJS$Kqmu&>juH?=;f3?ZODS=Ew6i7uC@
Q&<ns0?+bPS#}n*R*-5f^UlR$?1)t~jz}0v&d%qU)rh*AEjsrGz#mfG8y+xN_B;sPTh0NtR3g{oy+idVeWVga+SP2itvw;1twAAd
t_ylaU|Wht+~>F7+?+c8n(eH^c4@SA>e%OThpAtB<QVSxwPN{sWD-NjEb5bheR$93QzeqMw$Z(;_p7ZR8jSW|%FAIna$u7z>Dh7B
J=by~&qf2OZcne?_9i@}@|V%~0VE*K8%&lRTP&owVCxeL@qKq3!}v&sfac-(@RaRSXmzjEO@S^tqm}qWFRa1H=@urpU<{(qSa;UP
QOq3`5QAFe2h9<5{o0@4ng@oDJ?%Jjt*R=0+ixqiTWssg6;>SJ7PqIJmvSa5B<qH-V_C;Z9l=CDV4PWLofIUDWK@*9Td1Mn9qY9q
Y-o~VU)1ZX`RRE8Ml@zcxFl$XqW5KeTLD4s<R{5B3G_qoHx{&}tsi(NvS-N_egxf)FAEur$|>`71Mj8ZvLr`Pn+tu$zKg__^sufB
PudY!-ChG~YjDrbYtpgEh>zxV^5TENvw@|waF#P?H_qN0x`YcT+)Rp*`Iw%ORa}r0tJ6at%KfUY*E27cSn@%G#IAnpZENB<aud8_
<T2D-pY|5BX{KXLnUVxh@<2OT3a@~2iW|GQ&cuq-`;$aL#v}(f0d~RZvlIBOd*-()-ewDbKA7*19Q$Ew>;>N|#lgb(GF~`LI0XCF
Dl(j?VXtgG+mp4IkKY;-&=aysh0>y_aDYNx5!1NB<lIICZn;yGs76#KHSCDl9B7Nj_3q&xJfX=m$Zf4YHMGpiIxKzqgr=LU8}NZI
C)uwsx|lNtA?sGF^`pCh%sA3*L6Q8IoJ;1;o%wT7D4q7-?axfKEQYCMpNQBGA%_o7&0CTh2awmgxr6V_$@-cg<~KX^J>7W#r_1fk
7vb~te)EU0QRK!+0*NeJ8VnFAGJ{2-qdVm(Q@^MO?@=f}&({YY#a&7Vao>q<<Kro|hAS8zP!DD24&n(3NcxMn78kOaltkaqg*Wxm
FCG%;8uqTZZ9+MVVqo@xSdw0YqE@oWV6|tHHaxx)RtFGv13A6HOYu(8Q3^(MU<8g)cLJ-X%c%FU{(Yy+=_$Bn-st2&FAZV5S1@>W
J^~@dpT(PQnAQUn=UTo;J*wGcm;)GB^(S-i3j~vtp;vh*@8wiB9B7R5s1nMGFQ{4LD;IAtxLYyO2&~8P*Rpq`z`TM{7v_%N67;7w
Fo9d=+^r1D0vPiJ=a@t~)JHhG<e=P--^)Cf`J(%A<t;LmmHiW`X%iA;GUF@^RvOL?G44hxM!eW(N$x#jEGb2|lwd<)A5M`-^8zT-
P2ru0_*5g^bE`#>n&t~i)@#G2BZmF`+7`RorLwl!g+@Q#>UsCBMwBQ^uO|uJ?28f82n%ZLvbn9b-8!P-`N|8w<$-$M3Qnvd@fc>!
VukT1Tr{JG3Zp7=-l?`Vk3me+?lBuD>0v~(&Z5QMj&~BGk9f^p@18fHZT#A(6`5x=UVT2s-s<UiV=!34iE%9rbk*y^kK5ZTV?S2<
)JHufTn%1U%Pu_8bNAfRT_Vp&JF@*Ty?L(}w_;KqRj@u@K^I^NTco2t9PZ}|8%ry;rR(*O*p&3at?idDF}29<q!J|)5=P&z>2e8F
9w)~iC45kPgqrbOm>-ATa7T)OqZSrqs6BHeVx&r`jTFj(2|~xe4bFQZXpHfLjqbsXM{|jAGXDO}38@M3_jMlK(BBi*=ciqk?nhbT
`N;9XY7)LA$ZSrdXSAeiM#y}m$&%_>2Ezn3y_BX?=DTNR!7wZi8J({eo{3`6)WcP-TKgr;!WkAuAavbK_icG=5!K0N>1>b{hTqI3
M<O8*%<|SBCBs*F(Y6~OEe#0x$f2M^7gst>IQL}RT83_lA2*mX@$)GoXqrZmzqHRMnELHaL3s5f8^)aHR4G9DA)|Yw76Q?LAh3Sz
L-)Yq;?6<rYL=ml+%8%8`R$wt;7EbVoe(yA{SU8YUYAsd&0`vSSy#*#ScbxF?XF1@v0`Zz6wyc%D`cRviXMn!_$OyS(OpNW(yTQ>
J_YkhvxB1T6odPEFw(6`^BzgGp@5ZD@vONx?7S1PDYQP_j<2K%Pj9FCjOLWQ6C)HaeuHeBDX0o4xA*?}!+{ssXL}}tUn#%HWDe~V
RwSgWB@f~9`Klfv0dlb3lr(2EJy$Xv8?V(hw<XS@_Qj?F$4gXnnCw{gE0MzCosBE5ezjN)JYjD_Uvl_>*pp`ImnddRN>@RXb1xMu
WLh+$R9sEUoU_8ZKTK_idZK0XgIw_Hr-C%96Q*))<p}Pg*!K~0;^L<-c&!}|!yC7zgGf+9ed$~neEP69=j~6c_KkUMUZ}04m5^rP
R1!x9Zq`3#4j)eLl<x&=rai0J(fM?G<MN`E>z*&kb&FCcPp_5ze|vf@GZLohD~F3c4p_K*@V^7%BZ761IzPJjiP$i|-~Ro?T5Dq+
718s!bQBbSg$GHn(QYkUetxuivDto!AQXb&1uL5qGzQ{+Gd-8{qw*^Z{;*dVoS`wWtpl70&tEGI3&|h}2g$$=H3qau68QY{qs1#R
yo0~O05yhj;<4G8pN50Wg^WYE%<ywV1CqerbRcZ%{3!hjK^@{{0z(5^Xapjyc0WeWgIB_Zfx)^&FokrPK!Xh$e#!HsN)D<N4v7B1
%Uml36V!)CMNo?vKzy0tIw>&7R|YwsAC+EVa3i_G0QEF*V`KMYo>x%#iWK-rAsL`cA!}@v2KaN6=`uqk*%gMrDFt`(%M5>83U4Sb
6I>&OK_e4-Tx@7kXrsJL09^{#cLie3pLk~@`@iT4*GnNAg5WwS9IeE$Izg2}3fC0|sHb5k0sa8@yn^Caq@c+S$pBpn7#M8tF3cYD
S7NB-xx(-_r2yo;%<#9R@Sg87!8KB7x+k_V3$-h3@?R!^E`=2(Cv)gs0rSxx`2R~+cmqLjofNEn3jLu=A@=bVhQHYrR8$}tpiAK^
K;d>a)UJ@LdWGR{N+DkDGQ;1NLj9A=1lLHRpe>fi4-1+UrqwSKK$n8h`vB@+Qn-xIvVi$Dz|zpn{yHU)`+{^3&V!db|G>P2=d!$n
hk6D?5%~*J&X1PQKW<;{s#cfK|K9MuB7xWkGC-(sZR<;LGpKM)U;vH$&)hG^E@=bv+ctJh=0x_o=(6WoJ6*|q<WKZ9C!QoC^swL@
xp)PwXZHvCrw0HMjaiUmGsyr0lgtQ-R<i#CtpUAkx0!ZL#OR=*tyBL*L$4YPb(HI`s$pD0?{)sC=+~|+z098~!Tx(GdKv89^&5Om
&1S2S$U@G6eOJI(J-@-%l<eZ6^Z$C9JOd<n`aKNfBj_Q)7lU2@HL>*yxM~jua?C3v_`(-{;q$)md=p#(R}jHo>k@}#xiCUs_<S!s
zl4`qP)T5~w?#wJT=<Kj)BJ!=13jk;+b+(}`|#zQ)=6QnHSt2ST-Z~8-HR^=BTWu_y;&8K=ECp^okoBH_Ims0l||ws{vQ{v$P0%g
?j;&FN?7QIN=S+er{ab8@S-W<U7|pzg1yGK2+48b9JGSU(F%nFdMX!2z6)>O;FVMysbQhp`XDJTta2ANvg|8isNaRX#yAJbabaA8
&Vfz?dyS0^lH<ZgHVgF@+YZSAy=z=ptS)?0<W~sRXknolt{@36oJbe;qKjRn%LMTBu+V%-kOUXIRu@}QR|yE%VWI6|K@wd2g+UhT
daXbJ7TVt%lpZ1?UA#c({2lAO#q$eZ{ObQd5*1|^
"""

# Physical constants (CODATA 2022 / PDG 2026)
HBAR_C_EVM = 1.973269804e-7  # eV * m
K_OSC = 1e-6 / (2.0 * HBAR_C_EVM)  # 2.5338653588 rad / (eV^2 * km / GeV)
GF_EV2 = 1.1663788e-23  # eV^-2
NA = 6.02214076e23
K_MAT = np.sqrt(2.0) * GF_EV2 * NA * 1e6 * (HBAR_C_EVM**2) * 1e3  # rad / (Ye*rho[g/cm^3]*L[km])

# Dec 2026 NuFIT 7.0 TByes benchmarks
PARS_NO = dict(s12_2=0.3038, s13_2=0.02237, s23_2=0.480, dm21=7.449e-5, dm31=+2.506e-3)
PARS_IO = dict(s12_2=0.3034, s13_2=0.02244, s23_2=0.548, dm21=7.437e-5, dm31=-2.505e-3 + 7.437e-5)
SIG_POST_JUNO = dict(s12_2=0.0055, s13_2=0.00056, dm21=0.070e-5, dm31=0.014e-3)


def load_embedded_data():
    raw = zlib.decompress(base64.b85decode("".join(DATA_B85.split())))
    npz = np.load(io.BytesIO(raw))
    out = {}
    for k in npz.files:
        arr = npz[k]
        if arr.dtype == np.uint16:
            out[k] = arr.astype(np.float64) / 1000.0
        else:
            out[k] = arr.astype(np.float64)
    return out


# =============================================================================
# Core 3-flavor Hamiltonian routines (exact matrix exponential & eigendecomposition)
# =============================================================================
def pmns(s12_2, s13_2, s23_2, delta):
    s12, c12 = np.sqrt(s12_2), np.sqrt(1.0 - s12_2)
    s13, c13 = np.sqrt(s13_2), np.sqrt(1.0 - s13_2)
    s23, c23 = np.sqrt(s23_2), np.sqrt(1.0 - s23_2)
    ed = np.exp(-1j * delta)
    R23 = np.array([[1, 0, 0], [0, c23, s23], [0, -s23, c23]], dtype=complex)
    R13 = np.array([[c13, 0, s13 * ed], [0, 1, 0], [-s13 * np.conj(ed), 0, c13]], dtype=complex)
    R12 = np.array([[c12, s12, 0], [-s12, c12, 0], [0, 0, 1]], dtype=complex)
    return R23 @ R13 @ R12


def reduced_S_layers(L_layers, rho_layers, E, s12_2, s13_2, dm21, dm31, anti=False, Ye=0.5):
    s12, c12 = np.sqrt(s12_2), np.sqrt(1.0 - s12_2)
    s13, c13 = np.sqrt(s13_2), np.sqrt(1.0 - s13_2)
    O = np.array([[c13, 0, s13], [0, 1, 0], [-s13, 0, c13]]) @ np.array(
        [[c12, s12, 0], [-s12, c12, 0], [0, 0, 1]]
    )
    Hv = (K_OSC / E) * (O @ np.diag([0.0, dm21, dm31]) @ O.T)
    sgn = -1.0 if anti else 1.0
    S = np.eye(3, dtype=complex)
    for dL, rho in zip(L_layers, rho_layers):
        H = Hv.copy()
        H[0, 0] += sgn * K_MAT * Ye * rho
        S = expm(-1j * H * dL) @ S
    return S


def exact_harmonics_sym(u, lam, p, anti=False, Ye=0.5):
    S = reduced_S_layers([1.0], [lam], 1.0 / u, p["s12_2"], p["s13_2"], p["dm21"], p["dm31"], anti=anti, Ye=Ye)
    assert np.max(np.abs(S - S.T)) < 1e-13
    s23, c23 = np.sqrt(p["s23_2"]), np.sqrt(1.0 - p["s23_2"])
    Sea, Seb = S[0, 1], S[0, 2]
    A0 = c23**2 * abs(Sea) ** 2 + s23**2 * abs(Seb) ** 2
    cross = 2.0 * c23 * s23 * (Sea * np.conj(Seb))
    sgn = -1.0 if anti else 1.0
    return float(A0), float(np.real(cross)), float(-sgn * np.imag(cross))


def fast_app_probs(E_arr, L, rho, s12_2, s13_2, s23_2, delta, dm21, dm31, Ye=0.5):
    s12, c12 = np.sqrt(s12_2), np.sqrt(1.0 - s12_2)
    s13, c13 = np.sqrt(s13_2), np.sqrt(1.0 - s13_2)
    s23, c23 = np.sqrt(s23_2), np.sqrt(1.0 - s23_2)
    O = np.array([[c13, 0, s13], [0, 1, 0], [-s13, 0, c13]]) @ np.array(
        [[c12, s12, 0], [-s12, c12, 0], [0, 0, 1]]
    )
    M_rot = O @ np.diag([0.0, dm21, dm31]) @ O.T
    u = L / E_arr
    V_L = K_MAT * Ye * rho * L
    out = []
    for sgn in (+1.0, -1.0):
        H = (K_OSC * u)[:, None, None] * M_rot[None, :, :]
        H[:, 0, 0] += sgn * V_L
        evals, evecs = np.linalg.eigh(H)
        ph = np.exp(-1j * evals)
        v0 = evecs[:, 0, :] * ph
        Sea = np.sum(v0 * evecs[:, 1, :], axis=1)
        Seb = np.sum(v0 * evecs[:, 2, :], axis=1)
        amp = c23 * Sea + s23 * np.exp(-1j * sgn * delta) * Seb
        out.append(np.abs(amp) ** 2)
    return out[0], out[1]


# =============================================================================
# PILLAR 1: Dec 2026 Upper-Octant Delta-chi^2(pi) Decomposition,
# Post-JUNO Jarlskog & cos(delta) Pull, and Bayesian Prior Sensitivity
# =============================================================================
def compute_jmax_jcp(s12_x, c12, s13_x, c13, s23_u, d_deg_p, Z2):
    """Continuous-spline profile of J_CP^max and J_CP from 1D (s12, s13) + 2D (s23, delta) grids."""
    c12 = c12 - np.min(c12)
    c13 = c13 - np.min(c13)
    c23_raw = Z2.min(axis=1)
    c23_raw = c23_raw - np.min(c23_raw)

    f12 = np.linspace(s12_x[0], s12_x[-1], 241)
    f13 = np.linspace(s13_x[0], s13_x[-1], 241)
    f23 = np.linspace(s23_u[0], s23_u[-1], 161)
    y12 = np.maximum(0.0, CubicSpline(s12_x, c12)(f12))
    y13 = np.maximum(0.0, CubicSpline(s13_x, c13)(f13))
    y23 = np.maximum(0.0, CubicSpline(s23_u, c23_raw)(f23))

    m12 = y12 < 12.0
    m13 = y13 < 12.0
    m23 = y23 < 12.0
    s12_v, c12_v = f12[m12], y12[m12]
    s13_v, c13_v = f13[m13], y13[m13]
    s23_v, c23_v = f23[m23], y23[m23]

    S12, S13, S23 = np.meshgrid(s12_v, s13_v, s23_v, indexing="ij")
    C3 = c12_v[:, None, None] + c13_v[None, :, None] + c23_v[None, None, :]
    C3 -= np.min(C3)
    JM = np.sqrt(S12 * (1.0 - S12) * S23 * (1.0 - S23) * S13) * (1.0 - S13)
    bf_jm = float(JM[np.unravel_index(np.argmin(C3), C3.shape)])
    s1m = JM[C3 <= 1.0]
    s3m = JM[C3 <= 9.0]

    A12, A13 = np.meshgrid(s12_v, s13_v, indexing="ij")
    F1213 = np.sqrt(A12 * (1.0 - A12) * A13) * (1.0 - A13)
    C1213 = c12_v[:, None] + c13_v[None, :]
    f_edges = np.linspace(0.060, 0.073, 261)
    f_prof = np.full(len(f_edges) - 1, np.inf)
    bf_idx = np.searchsorted(f_edges, F1213.ravel()) - 1
    okf = (bf_idx >= 0) & (bf_idx < len(f_prof))
    np.minimum.at(f_prof, bf_idx[okf], C1213.ravel()[okf])
    fc = 0.5 * (f_edges[:-1] + f_edges[1:])
    vf = np.isfinite(f_prof) & (f_prof < 12.0)
    f_vals, cf_vals = fc[vf], f_prof[vf]

    d_ext = np.concatenate([d_deg_p - 360.0, d_deg_p, d_deg_p + 360.0])
    m23_raw = c23_raw < 12.0
    Z2_m = Z2[m23_raw, :]
    s23_m = s23_u[m23_raw]
    Z2_ext = np.hstack([Z2_m, Z2_m, Z2_m])
    d_dense = np.linspace(0.0, 360.0, 721)[:-1]
    Z2_dense = np.maximum(0.0, interp1d(d_ext, Z2_ext, axis=1, kind="cubic")(d_dense))
    s23_f = np.linspace(s23_m[0], s23_m[-1], 81)
    Z2_ff = np.maximum(0.0, CubicSpline(s23_m, Z2_dense, axis=0)(s23_f))
    G23_d = np.sqrt(s23_f * (1.0 - s23_f))[:, None] * np.sin(np.deg2rad(d_dense))[None, :]
    jcp_edges = np.linspace(-0.0365, 0.0365, 366)
    jcp_prof = np.full(len(jcp_edges) - 1, np.inf)
    for fv, cfv in zip(f_vals, cf_vals):
        jv = fv * G23_d
        cv = cfv + Z2_ff
        bj = np.searchsorted(jcp_edges, jv.ravel()) - 1
        okj = (bj >= 0) & (bj < len(jcp_prof))
        np.minimum.at(jcp_prof, bj[okj], cv.ravel()[okj])
    jcp_prof -= np.nanmin(jcp_prof)
    jcc = 0.5 * (jcp_edges[:-1] + jcp_edges[1:])
    bf_j = float(jcc[np.argmin(jcp_prof)])
    s1j = jcc[jcp_prof <= 1.0]
    s3j = jcc[jcp_prof <= 9.0]
    return (bf_jm, float(s1m.min()), float(s1m.max()), float(s3m.min()), float(s3m.max())), (
        bf_j,
        float(s1j[0]),
        float(s1j[-1]),
        float(s3j[0]),
        float(s3j[-1]),
    )


def decompose_upper_octant_pi(name, s23, ddeg, Z):
    """Exact additive decomposition Delta chi^2(s23, pi) = Delta chi^2_1D(s23) + Delta chi^2_CP(pi | s23)."""
    Z = Z - Z.min()
    ang = ddeg % 360.0
    ord_a = np.argsort(ang)
    ang = ang[ord_a]
    Z = Z[:, ord_a]
    a_ext = np.concatenate([ang - 360.0, ang, ang + 360.0])
    Z_ext = np.hstack([Z, Z, Z])
    f_d = interp1d(a_ext, Z_ext, axis=1, kind="cubic")
    dfine = np.linspace(0.0, 360.0, 721)[:-1]
    Zf = np.maximum(0.0, f_d(dfine))
    z180 = np.maximum(0.0, f_d(180.0))
    zmin = Zf.min(axis=1)
    bf_d = dfine[np.argmin(Zf, axis=1)]

    i_pi = int(np.argmin(z180))
    s_pi = float(s23[i_pi])
    tot_pi = float(z180[i_pi])
    p1d_pi = float(zmin[i_pi])
    pcp_pi = tot_pi - p1d_pi
    bfd_pi = float(bf_d[i_pi])

    def at_s23(sv):
        m = float(np.interp(sv, s23, zmin))
        c18 = float(np.interp(sv, s23, z180))
        bd = float(np.interp(sv, s23, bf_d))
        return m, c18 - m, c18, bd

    at_515 = at_s23(0.515)
    at_5265 = at_s23(0.5265)
    at_545 = at_s23(0.545)
    print(
        f"  {name:24s} | min@pi: s23={s_pi:.4f}, tot={tot_pi:.3f} "
        f"(1D={p1d_pi:.3f} + CP={pcp_pi:.3f}, bf_d={bfd_pi:.1f} deg) | "
        f"@0.515: 1D={at_515[0]:.3f} | "
        f"@0.545: tot={at_545[2]:.3f} (1D={at_545[0]:.3f} + CP={at_545[1]:.3f}, bf_d={at_545[3]:.1f} deg)"
    )
    return dict(
        s_pi=s_pi, tot_pi=tot_pi, p1d_pi=p1d_pi, pcp_pi=pcp_pi, bfd_pi=bfd_pi,
        at_515=at_515, at_5265=at_5265, at_545=at_545,
    )


def run_pillar1(D):
    print("=" * 78)
    print("PILLAR 1: DEC 2026 UPPER-OCTANT SPLIT DECOMPOSITION, POST-JUNO JARLSKOG")
    print("          & COS(DELTA) PULL, AND BAYESIAN PRIOR-SENSITIVITY AUDIT")
    print("=" * 78)

    datasets = []
    for tag in ["TBoff", "TByes"]:
        off_io = float(D[f"nf_{tag}_IO_off"][0])
        datasets.append((
            f"NuFIT 7.0 {tag}",
            off_io,
            D[f"nf_{tag}_NO_s23"], D[f"nf_{tag}_NO_dcp"], D[f"nf_{tag}_NO_Z2"],
            D[f"nf_{tag}_IO_s23"], D[f"nf_{tag}_IO_dcp"], D[f"nf_{tag}_IO_Z2"],
            D[f"nf_{tag}_NO_t12x"], D[f"nf_{tag}_NO_t12y"], D[f"nf_{tag}_NO_t13x"], D[f"nf_{tag}_NO_t13y"],
            D[f"nf_{tag}_IO_t12x"], D[f"nf_{tag}_IO_t12y"], D[f"nf_{tag}_IO_t13x"], D[f"nf_{tag}_IO_t13y"],
        ))
    datasets.append((
        "Bari 2026 ALL",
        float(D["bari_all_off"][0]),
        D["bari_all_s23"], D["bari_all_dpi"] * 180.0, D["bari_all_Zno"],
        D["bari_all_s23"], D["bari_all_dpi"] * 180.0, D["bari_all_Zio"],
        D["bari_all_sin2_th12_x"], D["bari_all_sin2_th12_no"], D["bari_all_sin2_th13_x"], D["bari_all_sin2_th13_no"],
        D["bari_all_sin2_th12_x"], D["bari_all_sin2_th12_io"], D["bari_all_sin2_th13_x"], D["bari_all_sin2_th13_io"],
    ))
    datasets.append((
        "Bari 2026 ALL-JUNO",
        float(D["bari_nojuno_off"][0]),
        D["bari_nojuno_s23"], D["bari_nojuno_dpi"] * 180.0, D["bari_nojuno_Zno"],
        D["bari_nojuno_s23"], D["bari_nojuno_dpi"] * 180.0, D["bari_nojuno_Zio"],
        D["bari_nojuno_s12_x"], D["bari_nojuno_s12_no"], D["bari_nojuno_s13_x"], D["bari_nojuno_s13_no"],
        D["bari_nojuno_s12_x"], D["bari_nojuno_s12_io"], D["bari_nojuno_s13_x"], D["bari_nojuno_s13_io"],
    ))

    store = {}
    for (name, off_io, s_no, d_no, z_no, s_io, d_io, z_io,
         x12n, c12n, x13n, c13n, x12i, c12i, x13i, c13i) in datasets:
        print(f"\n--- {name} (Delta chi^2_IO-NO = {off_io:.3f}) ---")
        res_ev = {}
        for mo, s23, ddeg, Z, x12, c12, x13, c13 in [
            ("NO", s_no, d_no, z_no, x12n, c12n, x13n, c13n),
            ("IO", s_io, d_io, z_io, x12i, c12i, x13i, c13i),
        ]:
            Z = Z - Z.min()
            ang = ddeg % 360.0
            ord_a = np.argsort(ang)
            ang = ang[ord_a]
            Z = Z[:, ord_a]
            a_ext = np.concatenate([ang - 360.0, ang, ang + 360.0])
            Z_ext = np.hstack([Z, Z, Z])
            f_d = interp1d(a_ext, Z_ext, axis=1, kind="cubic")
            zk = f_d([0.0, 90.0, 180.0, 270.0])
            dfine = np.linspace(0.0, 360.0, 721)[:-1]
            Zf = f_d(dfine)
            lo = s23 < 0.5 - 1e-9
            uo = s23 > 0.5 + 1e-9

            c0, c90, c180, c270 = [float(zk[:, k].min()) for k in range(4)]
            c180_lo = float(zk[lo, 2].min())
            c180_uo = float(zk[uo, 2].min())
            s23_180 = float(s23[np.argmin(zk[:, 2])])
            bf_all = float(dfine[np.argmin(Zf.min(axis=0))])
            bf_lo = float(dfine[np.argmin(Zf[lo].min(axis=0))])
            bf_uo = float(dfine[np.argmin(Zf[uo].min(axis=0))])
            sm = (s23 >= 0.45) & (s23 <= 0.57)
            slope_r, _ = np.polyfit(s23[sm], dfine[np.argmin(Zf[sm], axis=1)], 1)

            jm, jcp = compute_jmax_jcp(x12, c12, x13, c13, s23, ang, Z)

            ds23 = np.gradient(s23)
            dd = np.full(len(dfine), np.deg2rad(0.5))
            L2 = np.exp(-0.5 * np.maximum(Zf, 0.0))
            w_vol2 = ds23[:, None] * dd[None, :]
            w_sin = (np.pi / 2.0) * np.abs(np.cos(np.deg2rad(dfine)))
            ds13 = np.gradient(x13)
            L13 = np.exp(-0.5 * c13)
            z13_flat = float(np.sum(L13 * ds13))
            z13_haar = float(np.sum(L13 * ds13 * (1.0 - x13)))
            ds12 = np.gradient(x12)
            z12_flat = float(np.sum(np.exp(-0.5 * c12) * ds12))

            z2_flat = float(np.sum(L2 * w_vol2))
            z2_sind = float(np.sum(L2 * w_vol2 * w_sin[None, :]))
            sin_f = np.sin(np.deg2rad(dfine))
            p_neg_flat = float(np.sum(L2[:, sin_f < 0] * w_vol2[:, sin_f < 0]) / z2_flat)
            p_neg_sind = float(np.sum(L2[:, sin_f < 0] * w_vol2[:, sin_f < 0] * w_sin[None, sin_f < 0]) / z2_sind)
            p_neg_lo = float(np.sum(L2[lo][:, sin_f < 0] * w_vol2[lo][:, sin_f < 0]) / np.sum(L2[lo] * w_vol2[lo]))
            p_neg_uo = float(np.sum(L2[uo][:, sin_f < 0] * w_vol2[uo][:, sin_f < 0]) / np.sum(L2[uo] * w_vol2[uo]))

            res_ev[mo] = dict(
                ev_flat=z2_flat * z12_flat * z13_flat * (1.0 if mo == "NO" else np.exp(-0.5 * off_io)),
                ev_sind=z2_sind * z12_flat * z13_flat * (1.0 if mo == "NO" else np.exp(-0.5 * off_io)),
                ev_haar=z2_flat * z12_flat * z13_haar * (1.0 if mo == "NO" else np.exp(-0.5 * off_io)),
                p_neg_flat=p_neg_flat,
                p_neg_sind=p_neg_sind,
            )
            store[(name, mo)] = dict(
                c0=c0, c90=c90, c180=c180, c270=c270, c180_lo=c180_lo, c180_uo=c180_uo,
                s23_180=s23_180, bf_all=bf_all, bf_lo=bf_lo, bf_uo=bf_uo, slope=float(slope_r),
                jm=jm, jcp=jcp, p_neg_lo=p_neg_lo, p_neg_uo=p_neg_uo, p_neg_flat=p_neg_flat,
            )
            print(
                f"  {mo}: bf={bf_all:5.1f} deg | dchi2(0,90,180,270)=[{c0:.3f},{c90:.3f},{c180:.3f},{c270:.3f}] "
                f"(min at 180: s23={s23_180:.3f})"
            )
            print(
                f"      LO bf={bf_lo:5.1f} deg, dchi2_LO(180)={c180_lo:.3f} ({np.sqrt(c180_lo):.2f}s) | "
                f"UO bf={bf_uo:5.1f} deg, dchi2_UO(180)={c180_uo:.3f} ({np.sqrt(c180_uo):.2f}s) | slope={slope_r:+.1f} deg/s23"
            )
            print(
                f"      Jmax={jm[0]:.5f} 1s[{jm[1]:.5f},{jm[2]:.5f}](w={jm[2]-jm[1]:.5f}) 3s[{jm[3]:.5f},{jm[4]:.5f}]"
            )
            print(
                f"      J_CP={jcp[0]:+.5f} 1s[{jcp[1]:+.5f},{jcp[2]:+.5f}] 3s[{jcp[3]:+.5f},{jcp[4]:+.5f}] | "
                f"P(sin d<0): flat={p_neg_flat:.4f} (LO={p_neg_lo:.4f}, UO={p_neg_uo:.4f}), sin-flat={p_neg_sind:.4f}"
            )
        bf_f = res_ev["NO"]["ev_flat"] / res_ev["IO"]["ev_flat"]
        bf_s = res_ev["NO"]["ev_sind"] / res_ev["IO"]["ev_sind"]
        bf_h = res_ev["NO"]["ev_haar"] / res_ev["IO"]["ev_haar"]
        print(
            f"  Bayes BF(NO/IO): flat-d={bf_f:.2f}, flat-sin(d)={bf_s:.2f} (ratio {bf_s/bf_f:.2f}x), "
            f"U(3)-Haar={bf_h:.2f} (Haar/flat={bf_h/bf_f:.5f})"
        )
        store[(name, "BF")] = (bf_f, bf_s, bf_h)

    # 1B: Exact additive upper-octant decomposition (Point 3)
    print("\n--- Exact Upper-Octant Delta-chi^2(pi) Decomposition: Delta chi^2_1D(s23) + Delta chi^2_CP(pi|s23) ---")
    dec_nf_off = decompose_upper_octant_pi("NuFIT 7.0 TBoff NO", D["nf_TBoff_NO_s23"], D["nf_TBoff_NO_dcp"], D["nf_TBoff_NO_Z2"])
    dec_nf_yes = decompose_upper_octant_pi("NuFIT 7.0 TByes NO", D["nf_TByes_NO_s23"], D["nf_TByes_NO_dcp"], D["nf_TByes_NO_Z2"])
    dec_ba_ac  = decompose_upper_octant_pi("Bari SolRea+JUNO+AC NO", D["bari_ac_s23"], D["bari_ac_dpi"] * 180.0, D["bari_ac_Zno"])
    dec_ba_all = decompose_upper_octant_pi("Bari 2026 ALL NO", D["bari_all_s23"], D["bari_all_dpi"] * 180.0, D["bari_all_Zno"])

    # Verify both fits have their delta=pi minimum in the upper octant, LO agrees within 0.05,
    # and quantify the two mechanisms producing the 1.474-unit split (0.416 vs 1.890):
    assert dec_nf_yes["s_pi"] > 0.52 and dec_ba_all["s_pi"] > 0.52
    assert abs(store[("NuFIT 7.0 TByes", "NO")]["c180_lo"] - store[("Bari 2026 ALL", "NO")]["c180_lo"]) < 0.05
    assert abs(store[("NuFIT 7.0 TByes", "NO")]["p_neg_lo"] - store[("Bari 2026 ALL", "NO")]["p_neg_lo"]) < 0.005
    # NuFIT 7.0 double-well barrier at 0.515 vs deep UO well at 0.545; Bari monotonic rise at 0.545
    assert dec_nf_yes["at_515"][0] > 1.0 and dec_nf_yes["at_545"][0] < 0.25
    assert dec_nf_off["at_515"][0] > 0.9 and dec_nf_off["at_545"][0] < 0.35
    assert dec_ba_all["at_545"][0] > dec_ba_all["at_5265"][0] > dec_ba_all["at_515"][0]
    assert (dec_ba_all["at_545"][0] - dec_nf_yes["at_545"][0]) > 1.30
    assert (dec_ba_all["at_545"][1] - dec_nf_yes["at_545"][1]) > 0.70
    assert (dec_ba_ac["at_545"][1] - dec_nf_off["at_545"][1]) > 0.45
    print(
        f"  At s23^2=0.545 (Bari ALL - NuFIT TByes): "
        f"Delta(1D s23)={dec_ba_all['at_545'][0]-dec_nf_yes['at_545'][0]:+.3f}, "
        f"Delta(fixed-s23 CP)={dec_ba_all['at_545'][1]-dec_nf_yes['at_545'][1]:+.3f}, "
        f"Total={dec_ba_all['at_545'][2]-dec_nf_yes['at_545'][2]:+.3f}"
    )
    print(
        f"  Atmos shift at s23^2=0.545: NuFIT (TByes-TBoff) 1D={dec_nf_yes['at_545'][0]-dec_nf_off['at_545'][0]:+.3f}, "
        f"CP={dec_nf_yes['at_545'][1]-dec_nf_off['at_545'][1]:+.3f} | "
        f"Bari (ALL-AC) 1D={dec_ba_all['at_545'][0]-dec_ba_ac['at_545'][0]:+.3f}, "
        f"CP={dec_ba_all['at_545'][1]-dec_ba_ac['at_545'][1]:+.3f}"
    )

    # 1C: NuFIT 7.0 Jmax matches Eq. (2.6) and post-JUNO width shrinkage / theta13 bottleneck
    jm_nf = store[("NuFIT 7.0 TByes", "NO")]["jm"]
    assert abs(jm_nf[0] - 0.0336) < 0.0001
    w_post_no = store[("Bari 2026 ALL", "NO")]["jm"][2] - store[("Bari 2026 ALL", "NO")]["jm"][1]
    w_pre_no = store[("Bari 2026 ALL-JUNO", "NO")]["jm"][2] - store[("Bari 2026 ALL-JUNO", "NO")]["jm"][1]
    w3_post_no = store[("Bari 2026 ALL", "NO")]["jm"][4] - store[("Bari 2026 ALL", "NO")]["jm"][3]
    w3_pre_no = store[("Bari 2026 ALL-JUNO", "NO")]["jm"][4] - store[("Bari 2026 ALL-JUNO", "NO")]["jm"][3]
    w_post_io = store[("Bari 2026 ALL", "IO")]["jm"][2] - store[("Bari 2026 ALL", "IO")]["jm"][1]
    w_pre_io = store[("Bari 2026 ALL-JUNO", "IO")]["jm"][2] - store[("Bari 2026 ALL-JUNO", "IO")]["jm"][1]
    w3_post_io = store[("Bari 2026 ALL", "IO")]["jm"][4] - store[("Bari 2026 ALL", "IO")]["jm"][3]
    w3_pre_io = store[("Bari 2026 ALL-JUNO", "IO")]["jm"][4] - store[("Bari 2026 ALL-JUNO", "IO")]["jm"][3]
    sh1_no = (1.0 - w_post_no / w_pre_no) * 100.0
    sh3_no = (1.0 - w3_post_no / w3_pre_no) * 100.0
    sh1_io = (1.0 - w_post_io / w_pre_io) * 100.0
    sh3_io = (1.0 - w3_post_io / w3_pre_io) * 100.0

    def frac_err_jmax(s12, sig12, s13, sig13):
        e12 = abs((1.0 - 2.0 * s12) / (2.0 * s12 * (1.0 - s12))) * sig12
        e13 = abs((1.0 - 3.0 * s13) / (2.0 * s13 * (1.0 - s13))) * sig13
        etot = np.hypot(e12, e13)
        return e12, e13, etot, (e13 / etot) ** 2

    e12_pre, e13_pre, et_pre, f13_pre = frac_err_jmax(0.3119, 0.01064, 0.02217, 0.000535)
    e12_post, e13_post, et_post, f13_post = frac_err_jmax(0.3044, 0.00554, 0.02220, 0.000554)
    print(f"\n  Bari post-JUNO Jmax width shrinkage (NO): 1s {w_pre_no:.5f} -> {w_post_no:.5f} (-{sh1_no:.1f}%), 3s {w3_pre_no:.5f} -> {w3_post_no:.5f} (-{sh3_no:.1f}%)")
    print(f"  Bari post-JUNO Jmax width shrinkage (IO): 1s {w_pre_io:.5f} -> {w_post_io:.5f} (-{sh1_io:.1f}%), 3s {w3_pre_io:.5f} -> {w3_post_io:.5f} (-{sh3_io:.1f}%)")
    print(f"  Analytic Jmax error budget: pre-JUNO (e12={e12_pre*100:.2f}%, e13={e13_pre*100:.2f}%, tot={et_pre*100:.2f}%, th13 var share={f13_pre*100:.1f}%)")
    print(f"                              post-JUNO(e12={e12_post*100:.2f}%, e13={e13_post*100:.2f}%, tot={et_post*100:.2f}%, th13 var share={f13_post*100:.1f}%)")
    assert 10.0 < sh1_no < 18.0 and 12.0 < sh3_no < 18.0
    assert 12.0 < sh1_io < 19.0 and 13.0 < sh3_io < 19.0
    assert f13_post > 0.80

    # 1D: JUNO indirect cos(delta) pull
    ax = D["bari_acdis_x"]
    ano, aio = D["bari_acdis_no"], D["bari_acdis_io"]
    diff_acdis_no = float(np.interp(0.0, ax, ano) - np.interp(1.0, ax, ano))
    diff_acdis_io = float(np.interp(0.0, ax, aio) - np.interp(1.0, ax, aio))
    d_all_no = store[("Bari 2026 ALL", "NO")]["c0"] - store[("Bari 2026 ALL", "NO")]["c180"]
    d_pre_no = store[("Bari 2026 ALL-JUNO", "NO")]["c0"] - store[("Bari 2026 ALL-JUNO", "NO")]["c180"]
    d_all_io = store[("Bari 2026 ALL", "IO")]["c0"] - store[("Bari 2026 ALL", "IO")]["c180"]
    d_pre_io = store[("Bari 2026 ALL-JUNO", "IO")]["c0"] - store[("Bari 2026 ALL-JUNO", "IO")]["c180"]
    print(f"  Bari SolRea+JUNO+ACdis [dchi2(0)-dchi2(pi)]: NO={diff_acdis_no:+.3f}, IO={diff_acdis_io:+.3f}")
    print(f"  Bari ALL vs ALL-JUNO shift in [dchi2(0)-dchi2(pi)]: NO={d_all_no-d_pre_no:+.3f}, IO={d_all_io-d_pre_io:+.3f}")
    assert diff_acdis_no > 0.3 and diff_acdis_io < -1.8
    assert (d_all_no - d_pre_no) > 0.2 and (d_all_io - d_pre_io) < -2.5

    # 1E: Exact 3-flavor ridge slope + FHC degeneracy at T2K & NOvA
    print("\n  Exact 3-flavor appearance ridge slope & FHC (LO 0.480, 211 deg) vs (UO 0.545, 180 deg) check:")
    for ename, L, E, rho in [("T2K", 295.0, 0.60, 2.60), ("NOvA", 810.0, 1.90, 2.84)]:
        d211 = np.deg2rad(211.0)
        p_lo, pb_lo = fast_app_probs(np.array([E]), L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.480, d211, PARS_NO["dm21"], PARS_NO["dm31"])
        p_uo, pb_uo = fast_app_probs(np.array([E]), L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.545, np.pi, PARS_NO["dm21"], PARS_NO["dm31"])
        eps = 1e-5
        ps_p, pbs_p = fast_app_probs(np.array([E]), L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.480 + eps, d211, PARS_NO["dm21"], PARS_NO["dm31"])
        ps_m, pbs_m = fast_app_probs(np.array([E]), L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.480 - eps, d211, PARS_NO["dm21"], PARS_NO["dm31"])
        pd_p, pbd_p = fast_app_probs(np.array([E]), L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.480, d211 + eps, PARS_NO["dm21"], PARS_NO["dm31"])
        pd_m, pbd_m = fast_app_probs(np.array([E]), L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.480, d211 - eps, PARS_NO["dm21"], PARS_NO["dm31"])
        dP_ds, dP_dd = (ps_p[0] - ps_m[0]) / (2 * eps), (pd_p[0] - pd_m[0]) / (2 * eps)
        dPb_ds, dPb_dd = (pbs_p[0] - pbs_m[0]) / (2 * eps), (pbd_p[0] - pbd_m[0]) / (2 * eps)
        sl41 = np.rad2deg(-(4.0 * dP_ds * dP_dd + dPb_ds * dPb_dd) / (4.0 * dP_dd**2 + dPb_dd**2))
        rel_fhc = (p_uo[0] - p_lo[0]) / p_lo[0] * 100.0
        rel_rhc = (pb_uo[0] - pb_lo[0]) / pb_lo[0] * 100.0
        print(f"    {ename:4s}: 4:1 slope={sl41:+.1f} deg/s23 | FHC P: {p_lo[0]:.4f} vs {p_uo[0]:.4f} ({rel_fhc:+.1f}%) | RHC Pb: {pb_lo[0]:.4f} vs {pb_uo[0]:.4f} ({rel_rhc:+.1f}%)")
        assert abs(rel_fhc) < 2.0 and rel_rhc > 30.0
    print("PASS: All Pillar 1 assertions verified.")


# =============================================================================
# PILLAR 2: Non-Wilks Cyclic-S^1 / Composite-Null Theorem (with t0/(4*kappa^2))
#           and Illustrative Two-Branch Toy Feldman-Cousins Sensitivity Study
# =============================================================================
def pval_isotropic_exact(t, kappa):
    if t <= 0:
        return 1.0

    def integrand(x):
        y_th = np.sqrt((t / (2.0 * kappa)) ** 2 + (t / kappa) * abs(x))
        return 2.0 * norm.sf(y_th) * norm.pdf(x, loc=-kappa, scale=1.0)

    p1, _ = quad(integrand, -kappa - 10.0, -kappa, epsabs=1e-13, epsrel=1e-12)
    p2, _ = quad(integrand, -kappa, 0.0, epsabs=1e-13, epsrel=1e-12)
    p3, _ = quad(integrand, 0.0, max(10.0, 10.0 - kappa), epsabs=1e-13, epsrel=1e-12)
    return float(p1 + p2 + p3)


def crit_isotropic_exact(alpha, kappa):
    hi = max(2.0 * float(chi2.isf(alpha, df=1)), 30.0)
    while pval_isotropic_exact(hi, kappa) > alpha:
        hi *= 2.0
    return float(brentq(lambda t: pval_isotropic_exact(t, kappa) - alpha, 1e-6, hi, xtol=1e-10))


def fc_anisotropic_with_octant(kappa_c, kappa_s, dc=0.0, ds=0.0, pen=0.0, n_mc=150000, seed=2026):
    rng = np.random.default_rng(seed)
    X = -kappa_c + rng.standard_normal(n_mc)
    Y = rng.standard_normal(n_mc)
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    ct, st = np.cos(th), np.sin(th)

    def min_circle(Xv, Yv, p0):
        cn = np.minimum((Xv - kappa_c) ** 2 + Yv**2, (Xv + kappa_c) ** 2 + Yv**2) + p0
        cm = np.empty(len(Xv))
        for i0 in range(0, len(Xv), 25000):
            i1 = min(i0 + 25000, len(Xv))
            x, y = Xv[i0:i1, None], Yv[i0:i1, None]
            vals = (x - kappa_c * ct[None, :]) ** 2 + (y - kappa_s * st[None, :]) ** 2
            bi = np.argmin(vals, axis=1)
            d = th[bi]
            xv, yv = Xv[i0:i1], Yv[i0:i1]
            for _ in range(4):
                cd, sd = np.cos(d), np.sin(d)
                g = 2 * kappa_c * sd * (xv - kappa_c * cd) - 2 * kappa_s * cd * (yv - kappa_s * sd)
                h = (
                    2 * kappa_c * cd * (xv - kappa_c * cd)
                    + 2 * (kappa_c * sd) ** 2
                    + 2 * kappa_s * sd * (yv - kappa_s * sd)
                    + 2 * (kappa_s * cd) ** 2
                )
                d = d - np.clip(np.where(h > 1e-6, g / h, 0.0), -0.1, 0.1)
            cm[i0:i1] = (
                np.minimum(vals[np.arange(i1 - i0), bi], (xv - kappa_c * np.cos(d)) ** 2 + (yv - kappa_s * np.sin(d)) ** 2)
                + p0
            )
        return cn, cm

    cn1, cm1 = min_circle(X, Y, 0.0)
    if dc == 0.0 and ds == 0.0:
        return np.maximum(0.0, cn1 - cm1)
    cn2, cm2 = min_circle(X - dc, Y - ds, pen)
    return np.maximum(0.0, np.minimum(cn1, cn2) - np.minimum(cm1, cm2))


def run_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: NON-WILKS CYCLIC-S^1 THEOREM (t0 + t0/(4 kappa^2)) &")
    print("          ILLUSTRATIVE TOY-MODEL FELDMAN-COUSINS SENSITIVITY STUDY")
    print("=" * 78)
    rng = np.random.default_rng(20261227)
    n_mc = 250000
    for kap in [1.0, 1.5, 2.0, 3.0, 5.0, 10.0]:
        X = -kap + rng.standard_normal(n_mc)
        Y = rng.standard_normal(n_mc)
        T = 2.0 * kap * (np.hypot(X, Y) - np.abs(X))
        c1 = crit_isotropic_exact(2 * norm.sf(1.0), kap)
        c2 = crit_isotropic_exact(2 * norm.sf(2.0), kap)
        c3 = crit_isotropic_exact(2 * norm.sf(3.0), kap)
        for tv in [1.0, 4.0, 9.0]:
            pe = pval_isotropic_exact(tv, kap)
            pm = float(np.mean(T >= tv))
            se = np.sqrt(pe * (1.0 - pe) / n_mc)
            assert abs(pm - pe) < 4.5 * max(se, 2e-5)
        p9 = pval_isotropic_exact(9.0, kap)
        print(f"  kappa={kap:4.1f}: crits(1/2/3s)=[{c1:.3f}, {c2:.3f}, {c3:.3f}] | P(T>=9)={p9:.4e} (Z={norm.isf(0.5*p9):.3f}s)")

    # Verify BOTH the O(kappa^-2) probability excess AND the critical threshold shift t0/(4*kappa^2)
    t_test, k_asym = 9.0, 20.0
    diff_exact = pval_isotropic_exact(t_test, k_asym) - float(chi2.sf(t_test, df=1))
    diff_asym = np.sqrt(t_test) * np.exp(-0.5 * t_test) / (4.0 * np.sqrt(2.0 * np.pi) * k_asym**2)
    rel_err = abs(diff_exact - diff_asym) / diff_asym
    print(f"  Asymptotic tail check (t=9, kappa=20): exact={diff_exact:.4e}, formula={diff_asym:.4e} (rel diff={rel_err*100:.2f}%)")
    assert rel_err < 0.02 and diff_exact > 0.0

    print("  Critical-threshold asymptotic check Delta chi^2_crit - t0 = t0 / (4 kappa^2):")
    for t0, lbl_s in [(1.0, "1s"), (4.0, "2s"), (9.0, "3s")]:
        alpha = float(chi2.sf(t0, df=1))
        for kap in [10.0, 20.0, 40.0]:
            dt_ex = crit_isotropic_exact(alpha, kap) - t0
            dt_4 = t0 / (4.0 * kap**2)
            rerr = abs(dt_ex - dt_4) / dt_4
            print(f"    {lbl_s} (t0={t0:.0f}), kappa={kap:4.1f}: exact_shift={dt_ex:.6f}, t0/(4k^2)={dt_4:.6f} (rel diff={rerr*100:.2f}%)")
            if kap >= 20.0:
                assert rerr < 0.01
            if kap >= 40.0:
                assert rerr < 0.002

    # Illustrative toy Feldman-Cousins sensitivity study (NOT a full global-fit recalibration)
    print("\n  Illustrative two-branch Gaussian toy Feldman-Cousins sensitivity scan (T_NF=0.416, T_Bari=1.890):")
    for lbl, kc, ks, dc, ds, pen in [
        ("Fixed-octant NO (kc=1.4, ks=2.6)", 1.4, 2.6, 0.0, 0.0, 0.0),
        ("Fixed-octant IO (kc=1.4, ks=3.3)", 1.4, 3.3, 0.0, 0.0, 0.0),
        ("Toy 2-branch (ds=1.0, pen=0.0)", 1.4, 2.6, 0.2, 1.0, 0.0),
        ("Toy 2-branch (ds=1.0, pen=0.2)", 1.4, 2.6, 0.2, 1.0, 0.2),
        ("Toy 2-branch (ds=1.0, pen=0.5)", 1.4, 2.6, 0.2, 1.0, 0.5),
        ("Toy 2-branch (ds=1.0, pen=1.0)", 1.4, 2.6, 0.2, 1.0, 1.0),
        ("Toy 2-branch (ds=1.0, pen=2.0)", 1.4, 2.6, 0.2, 1.0, 2.0),
        ("Toy 2-branch (ds=0.5, pen=0.2)", 1.4, 2.6, 0.2, 0.5, 0.2),
        ("Toy 2-branch (ds=1.5, pen=0.2)", 1.4, 2.6, 0.2, 1.5, 0.2),
        ("Future HK+DUNE (kc=4.0, ks=12.0)", 4.0, 12.0, 0.0, 0.0, 0.0),
    ]:
        T = fc_anisotropic_with_octant(kc, ks, dc, ds, pen, n_mc=150000, seed=2026)
        qs = np.quantile(T, [0.682689, 0.90, 0.954500, 0.997300])
        z042 = norm.isf(0.5 * max(float(np.mean(T >= 0.416)), 1e-6))
        z189 = norm.isf(0.5 * max(float(np.mean(T >= 1.890)), 1e-6))
        print(f"    {lbl:34s}: crits=[{qs[0]:.3f},{qs[1]:.3f},{qs[2]:.3f},{qs[3]:.3f}] | Z(0.416)={z042:.2f}s, Z(1.890)={z189:.2f}s")
        if lbl == "Toy 2-branch (ds=1.0, pen=0.2)":
            assert abs(z042 - 0.80) < 0.03 and abs(z189 - 1.63) < 0.03
        if lbl == "Toy 2-branch (ds=1.0, pen=2.0)":
            assert abs(z042 - 0.65) < 0.03 and abs(z189 - 1.38) < 0.03
    print("PASS: All Pillar 2 assertions verified.")


# =============================================================================
# PILLAR 3: Exact (u, lambda) Parity, 3-Baseline Odd-Cubic Matter Eliminator,
# PREM vs CRUST1.0 & Asymmetric Crust Perturbations, Affine-Ellipse Clones
# =============================================================================
def weights_3base_cubic(l1, l2, l3):
    S = l1 + l2 + l3
    w = np.array([
        l2 * l3 * (l2 + l3) / ((l2 - l1) * (l3 - l1) * S),
        l1 * l3 * (l1 + l3) / ((l1 - l2) * (l3 - l2) * S),
        l1 * l2 * (l1 + l2) / ((l1 - l3) * (l2 - l3) * S),
    ])
    A = np.array([[1.0, 1.0, 1.0], [l1, l2, l3], [l1**3, l2**3, l3**3]])
    assert np.allclose(w, np.linalg.solve(A, [1.0, 0.0, 0.0]), rtol=1e-14)
    return w


def run_pillar3():
    print("\n" + "=" * 78)
    print("PILLAR 3: EXACT (u,lambda) PARITY, 3-BASE CUBIC ELIMINATOR, PREM/CRUST1.0,")
    print("          AFFINE-ELLIPSE CLONES, AND MATTER-DENSITY CEILING (drho/rho)_crit")
    print("=" * 78)
    u_t, lam_t = 520.0, 3705.0
    for anti in [False, True]:
        A0, Ac, As = exact_harmonics_sym(u_t, lam_t, PARS_NO, anti=anti)
        for d in np.linspace(0, 2 * np.pi, 9):
            U = pmns(PARS_NO["s12_2"], PARS_NO["s13_2"], PARS_NO["s23_2"], -d if anti else d)
            HL = K_OSC * u_t * (U @ np.diag([0.0, PARS_NO["dm21"], PARS_NO["dm31"]]) @ U.conj().T)
            HL[0, 0] += (-1.0 if anti else 1.0) * K_MAT * 0.5 * lam_t
            p_ex = abs(expm(-1j * HL)[0, 1]) ** 2
            assert abs(p_ex - (A0 + Ac * np.cos(d) + As * np.sin(d))) < 1e-14
    print("  Exact 1st-harmonic identity verified vs full 3x3 expm(-iHL) to < 1e-14.")

    lam_H, lam_N, lam_D = 2.60 * 295.0, 2.84 * 810.0, 2.85 * 1300.0
    w2 = np.array([lam_D / (lam_D - lam_H), -lam_H / (lam_D - lam_H)])
    w3 = weights_3base_cubic(lam_H, lam_N, lam_D)
    w3q = np.array([
        lam_N * lam_D / ((lam_N - lam_H) * (lam_D - lam_H)),
        lam_H * lam_D / ((lam_H - lam_N) * (lam_D - lam_N)),
        lam_H * lam_N / ((lam_H - lam_D) * (lam_N - lam_D)),
    ])
    print(f"  2-base (HK,DUNE) w={np.round(w2,5)}, ||w||_2={np.linalg.norm(w2):.4f}")
    print(f"  3-base cubic (HK,NOvA,DUNE) w={np.round(w3,5)}, ||w||_2={np.linalg.norm(w3):.4f}")
    print(f"  3-base quad  (HK,NOvA,DUNE) w={np.round(w3q,5)}, ||w||_2={np.linalg.norm(w3q):.4f}")

    for u in [300, 500, 600, 1000, 1200, 1500]:
        def cp_c(lam):
            a0, ac, as_ = exact_harmonics_sym(u, lam, PARS_NO, False)
            b0, bc, bs_ = exact_harmonics_sym(u, lam, PARS_NO, True)
            return 0.5 * (a0 - b0), 0.5 * (ac - bc), 0.5 * (as_ - bs_)

        e0v, ecv, d0 = cp_c(0.0)
        assert abs(e0v) < 1e-14 and abs(ecv) < 1e-14
        e0H, ecH, dsH = cp_c(lam_H)
        e0N, ecN, dsN = cp_c(lam_N)
        e0D, ecD, dsD = cp_c(lam_D)
        err2_0 = w2[0] * (e0H + ecH) + w2[1] * (e0D + ecD)
        err3_0 = w3[0] * (e0H + ecH) + w3[1] * (e0N + ecN) + w3[2] * (e0D + ecD)
        err2_pi = w2[0] * (e0H - ecH) + w2[1] * (e0D - ecD)
        err3_pi = w3[0] * (e0H - ecH) + w3[1] * (e0N - ecN) + w3[2] * (e0D - ecD)
        amp2 = (w2[0] * dsH + w2[1] * dsD - d0) / d0 * 100.0
        amp3q = (w3q[0] * dsH + w3q[1] * dsN + w3q[2] * dsD - d0) / d0 * 100.0
        supp = abs(err2_0) / abs(err3_0)
        print(f"    u={u:4d}: 2b(0)={err2_0:+.3e}, 3b(0)={err3_0:+.3e} ({supp:5.1f}x) | 2b(pi)={err2_pi:+.3e}, 3b(pi)={err3_pi:+.3e} | amp_err 2b={amp2:+.2f}%, 3bq={amp3q:+.3f}%")
        assert supp > 60.0

    R_E, L_D = 6371.0, 1300.0
    xs = np.linspace(0, L_D, 129)
    xm = 0.5 * (xs[:-1] + xs[1:])
    dL = np.diff(xs)
    z = R_E - np.sqrt(R_E**2 - xm * (L_D - xm))
    rho_prem = np.where(z < 15.0, 2.60, np.where(z < 24.4, 2.90, 3.38))
    rho_crust = np.where(z < 12.0, 2.70, np.where(z < 24.0, 2.84, 2.95))
    rho_asy = rho_crust * (1.0 + 0.05 * (2.0 * xm / L_D - 1.0))
    rb_prem, rb_crust = float(np.mean(rho_prem)), float(np.mean(rho_crust))

    def dP_lay(dL_a, r_a, E, delta):
        s23, c23 = np.sqrt(PARS_NO["s23_2"]), np.sqrt(1.0 - PARS_NO["s23_2"])
        Sp = reduced_S_layers(dL_a, r_a, E, PARS_NO["s12_2"], PARS_NO["s13_2"], PARS_NO["dm21"], PARS_NO["dm31"], False)
        Sm = reduced_S_layers(dL_a, r_a, E, PARS_NO["s12_2"], PARS_NO["s13_2"], PARS_NO["dm21"], PARS_NO["dm31"], True)
        return 0.5 * (abs(c23 * Sp[0, 1] + s23 * np.exp(-1j * delta) * Sp[0, 2]) ** 2 - abs(c23 * Sm[0, 1] + s23 * np.exp(1j * delta) * Sm[0, 2]) ** 2)

    print(f"  DUNE 1300 km (z_max={z.max():.2f} km): PREM rho_bar={rb_prem:.4f}, CRUST1.0 rho_bar={rb_crust:.4f}")
    d211 = np.deg2rad(211.0)
    for lbl, E in [("DUNE 1st max (2.60 GeV)", 2.60), ("DUNE 2nd max (0.85 GeV)", 0.85)]:
        sl = (dP_lay([L_D], [rb_crust], E, d211 + 1e-4) - dP_lay([L_D], [rb_crust], E, d211 - 1e-4)) / 2e-4
        c_lay, c_cst = dP_lay(dL, rho_crust, E, d211), dP_lay([L_D], [rb_crust], E, d211)
        p_lay, p_cst = dP_lay(dL, rho_prem, E, d211), dP_lay([L_D], [rb_prem], E, d211)
        a_0 = dP_lay(dL, rho_asy, E, 0.0) - dP_lay(dL, rho_crust, E, 0.0)
        a_pi = dP_lay(dL, rho_asy, E, np.pi) - dP_lay(dL, rho_crust, E, np.pi)
        bias_pc = np.rad2deg((p_lay - c_lay) / sl)
        print(f"    {lbl}: CRUST-const={np.rad2deg((c_lay-c_cst)/sl):+.2f} deg | PREM-const={np.rad2deg((p_lay-p_cst)/sl):+.2f} deg | PREM-CRUST={bias_pc:+.2f} deg | 5%asym(0,pi)=[{a_0:+.2e},{a_pi:+.2e}]")
        if E > 2.0:
            assert 8.5 < bias_pc < 11.0
        else:
            assert -2.5 < bias_pc < -1.0

    print("  Exact matter-density ceilings (drho/rho)_crit at |sin d|=1 and at Dec 2026 NO BF 211 deg:")
    for nm, L, E, rho in [
        ("T2K/HK (1st)", 295.0, 0.60, 2.60),
        ("ESSnuSB-360 (2nd)", 360.0, 0.24, 2.80),
        ("ESSnuSB-540 (2nd)", 540.0, 0.36, 2.80),
        ("NOvA (1st)", 810.0, 1.90, 2.84),
        ("DUNE (1st max)", 1300.0, 2.60, 2.85),
        ("DUNE (2nd max)", 1300.0, 0.85, 2.85),
    ]:
        u, lam = L / E, rho * L
        A0, Ac, As = exact_harmonics_sym(u, lam, PARS_NO, False)
        B0, Bc, Bs = exact_harmonics_sym(u, lam, PARS_NO, True)
        Cp = abs(As - Bs)
        eps = 1e-4

        def ext_pi(lv):
            a0, ac, _ = exact_harmonics_sym(u, lv, PARS_NO, False)
            b0, bc, _ = exact_harmonics_sym(u, lv, PARS_NO, True)
            return (a0 - b0) - (ac - bc)

        sens = abs((ext_pi(lam * (1 + eps)) - ext_pi(lam * (1 - eps))) / (2 * eps))
        c100 = Cp / sens * 100.0
        c211 = Cp * abs(np.sin(d211)) / sens * 100.0
        area_no = np.pi * abs(Ac * Bs - As * Bc)
        print(f"    {nm:18s} (u={u:6.1f}): (drho/rho)_100%={c100:6.1f}%, _211deg={c211:6.1f}%, Area_NO={area_no:.3e}")
        if nm == "DUNE (1st max)":
            assert 35.0 < c211 < 40.0
        if nm == "DUNE (2nd max)":
            assert 250.0 < c211 < 280.0

    p_n90, pb_n90 = fast_app_probs(np.array([1.90]), 810.0, 2.84, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.545, np.pi / 2, PARS_NO["dm21"], PARS_NO["dm31"])
    p_i270, pb_i270 = fast_app_probs(np.array([1.90]), 810.0, 2.84, PARS_IO["s12_2"], PARS_IO["s13_2"], 0.548, 1.5 * np.pi, PARS_IO["dm21"], PARS_IO["dm31"])
    a_n90 = (p_n90[0] - pb_n90[0]) / (p_n90[0] + pb_n90[0])
    a_i270 = (p_i270[0] - pb_i270[0]) / (p_i270[0] + pb_i270[0])
    print(f"  NOvA matter-CP clone: (NO,0.545,90)->(P={p_n90[0]:.4f},Pb={pb_n90[0]:.4f},A={a_n90:+.4f}) vs (IO,0.548,270)->(P={p_i270[0]:.4f},Pb={pb_i270[0]:.4f},A={a_i270:+.4f})")
    assert abs(p_n90[0] - p_i270[0]) < 0.001 and abs(pb_n90[0] - pb_i270[0]) < 0.001
    dg = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    for en, L, E, rho in [("T2K (295 km, 0.60 GeV)", 295.0, 0.60, 2.60), ("NOvA (810 km, 1.90 GeV)", 810.0, 1.90, 2.84), ("DUNE (1300 km, 2.60 GeV)", 1300.0, 2.60, 2.85)]:
        A0n, Acn, Asn = exact_harmonics_sym(L / E, rho * L, PARS_NO, False)
        B0n, Bcn, Bsn = exact_harmonics_sym(L / E, rho * L, PARS_NO, True)
        Pn, Pbn = A0n + Acn * np.cos(dg) + Asn * np.sin(dg), B0n + Bcn * np.cos(dg) + Bsn * np.sin(dg)
        p_io_same = dict(PARS_IO, s23_2=PARS_NO["s23_2"])
        A0i, Aci, Asi = exact_harmonics_sym(L / E, rho * L, p_io_same, False)
        B0i, Bci, Bsi = exact_harmonics_sym(L / E, rho * L, p_io_same, True)
        Pi, Pbi = A0i + Aci * np.cos(dg) + Asi * np.sin(dg), B0i + Bci * np.cos(dg) + Bsi * np.sin(dg)
        d_same = float(np.hypot(Pn[:, None] - Pi[None, :], Pbn[:, None] - Pbi[None, :]).min())
        d_prof = np.inf
        bcfg = None
        for s23_i in np.linspace(0.43, 0.59, 65):
            piv = dict(PARS_IO, s23_2=s23_i)
            a0, ac, as_ = exact_harmonics_sym(L / E, rho * L, piv, False)
            b0, bc, bs_ = exact_harmonics_sym(L / E, rho * L, piv, True)
            pi_v, pbi_v = a0 + ac * np.cos(dg) + as_ * np.sin(dg), b0 + bc * np.cos(dg) + bs_ * np.sin(dg)
            dist = np.hypot(Pn[:, None] - pi_v[None, :], Pbn[:, None] - pbi_v[None, :])
            m = float(dist.min())
            if m < d_prof:
                d_prof = m
                in_, ii_ = np.unravel_index(np.argmin(dist), dist.shape)
                bcfg = (s23_i, float(np.rad2deg(dg[in_])), float(np.rad2deg(dg[ii_])))
        print(f"    NO-IO ellipse min dist at {en:24s}: fixed-s23={d_same:.4f} | free-s23_IO[0.43,0.59]={d_prof:.4f} (s23_IO={bcfg[0]:.3f}, d_NO={bcfg[1]:.0f}, d_IO={bcfg[2]:.0f} deg)")
        if "DUNE" in en:
            assert d_same > 0.015 and d_prof > 0.014
        else:
            assert d_prof < 0.0005
    print("PASS: All Pillar 3 assertions verified.")


# =============================================================================
# PILLAR 4: Primary-Table-Calibrated Multi-Baseline CPV Discovery Map
# =============================================================================
# Primary collaboration reference parameter sets for event-rate calibration:
T2K_REF  = dict(s12_2=0.307, s13_2=0.0220, s23_2=0.561, dm21=7.53e-5, dm31=2.494e-3 + 7.53e-5)
NOVA_REF = dict(s12_2=0.307, s13_2=0.0218, s23_2=0.547, dm21=7.53e-5, dm31=2.441e-3 + 7.53e-5)
HK_REF   = dict(s12_2=0.307, s13_2=0.0218, s23_2=0.528, dm21=7.53e-5, dm31=2.509e-3 + 7.53e-5)
DUNE_REF_NO = dict(s12_2=float(np.sin(0.5903) ** 2), s13_2=float(np.sin(0.150) ** 2), s23_2=float(np.sin(0.866) ** 2),
                   dm21=7.39e-5, dm31=2.451e-3 + 7.39e-5)
DUNE_REF_IO = dict(s12_2=float(np.sin(0.5903) ** 2), s13_2=float(np.sin(0.151) ** 2), s23_2=float(np.sin(0.869) ** 2),
                   dm21=7.39e-5, dm31=-2.512e-3 + 7.39e-5)
ESS_REF  = dict(s12_2=0.304, s13_2=0.02246, s23_2=0.5505, dm21=7.42e-5, dm31=2.510e-3)


def make_exp_calibrated(name, L, rho, E_edges, peak_E, width_E,
                        ref_pars, ref_delta,
                        N_fhc_rs, N_fhc_ws, bg_fhc,
                        N_rhc_rs, N_rhc_ws, bg_rhc,
                        res_frac, sig_norm, sig_ratio, sig_s22t23, shape="gauss", gamma_a=1.6):
    """Calibrate all 4 oscillated components (FHC/RHC right-sign & wrong-sign) + backgrounds
    exactly to a collaboration's published event-rate table at its reference oscillation point."""
    E_rec = 0.5 * (E_edges[:-1] + E_edges[1:])
    E_true = np.linspace(E_edges[0], E_edges[-1], 2 * len(E_rec) + 1)
    dEt = E_true[1] - E_true[0]
    if shape == "gauss":
        w = np.exp(-0.5 * ((E_true - peak_E) / width_E) ** 2) * dEt
    else:
        w = (E_true / peak_E) ** gamma_a * np.exp(-gamma_a * (E_true / peak_E)) * dEt
    R = np.exp(-0.5 * ((E_rec[:, None] - E_true[None, :]) / (res_frac * E_true[None, :])) ** 2)
    R /= np.maximum(np.sum(R, axis=0, keepdims=True), 1e-12)
    p_ref, pb_ref = fast_app_probs(
        E_true, L, rho, ref_pars["s12_2"], ref_pars["s13_2"], ref_pars["s23_2"],
        ref_delta, ref_pars["dm21"], ref_pars["dm31"]
    )
    sf_nu = N_fhc_rs / np.sum(w * p_ref)
    sf_bar = N_fhc_ws / np.sum(w * pb_ref)
    sr_bar = N_rhc_rs / np.sum(w * pb_ref)
    sr_nu = N_rhc_ws / np.sum(w * p_ref)
    w_rec = R @ w
    w_rec /= np.sum(w_rec)
    return dict(
        name=name, L=L, rho=rho, E_true=E_true,
        M_fhc_nu=R * (w * sf_nu)[None, :],
        M_fhc_bar=R * (w * sf_bar)[None, :],
        M_rhc_bar=R * (w * sr_bar)[None, :],
        M_rhc_nu=R * (w * sr_nu)[None, :],
        B_fhc=bg_fhc * w_rec, B_rhc=bg_rhc * w_rec,
        sig_norm=sig_norm, sig_ratio=sig_ratio, sig_s22t23=sig_s22t23,
    )


def make_exp_legacy(name, L, rho, E_edges, peak_E, width_E, N_fhc_sig, N_rhc_sig,
                    ws_fhc, ws_rhc, bg_fhc, bg_rhc, res_frac, sig_norm, sig_ratio, sig_s22t23, shape="gauss"):
    """Legacy builder retained solely to reproduce the reviewer's isolated DUNE 2620/480 diagnostic."""
    E_rec = 0.5 * (E_edges[:-1] + E_edges[1:])
    E_true = np.linspace(E_edges[0], E_edges[-1], 2 * len(E_rec) + 1)
    dEt = E_true[1] - E_true[0]
    if shape == "gauss":
        w = np.exp(-0.5 * ((E_true - peak_E) / width_E) ** 2) * dEt
    else:
        w = (E_true / peak_E) ** 1.6 * np.exp(-1.6 * (E_true / peak_E)) * dEt
    R = np.exp(-0.5 * ((E_rec[:, None] - E_true[None, :]) / (res_frac * E_true[None, :])) ** 2)
    R /= np.maximum(np.sum(R, axis=0, keepdims=True), 1e-12)
    p_ref, pb_ref = fast_app_probs(E_true, L, rho, PARS_NO["s12_2"], PARS_NO["s13_2"], 0.50, -np.pi / 2, PARS_NO["dm21"], PARS_NO["dm31"])
    sf = N_fhc_sig / np.sum(w * ((1.0 - ws_fhc) * p_ref + ws_fhc * pb_ref))
    sr = N_rhc_sig / np.sum(w * ((1.0 - ws_rhc) * pb_ref + ws_rhc * p_ref))
    w_rec = R @ w
    w_rec /= np.sum(w_rec)
    return dict(
        name=name, L=L, rho=rho, E_true=E_true,
        M_fhc_nu=R * (w * sf * (1.0 - ws_fhc))[None, :],
        M_fhc_bar=R * (w * sf * ws_fhc)[None, :],
        M_rhc_bar=R * (w * sr * (1.0 - ws_rhc))[None, :],
        M_rhc_nu=R * (w * sr * ws_rhc)[None, :],
        B_fhc=bg_fhc * w_rec, B_rhc=bg_rhc * w_rec,
        sig_norm=sig_norm, sig_ratio=sig_ratio, sig_s22t23=sig_s22t23,
    )


def build_dune_exposure(kt_mw_yr):
    sc = kt_mw_yr / 336.0
    return make_exp_calibrated(
        f"DUNE({kt_mw_yr:.0f})", 1285.0, 2.848, np.linspace(0.50, 6.00, 16), 2.50, 1.0,
        DUNE_REF_NO, -np.pi / 2,
        1395.0 * sc, 14.0 * sc, 362.0 * sc,
        164.0 * sc, 95.0 * sc, 216.0 * sc,
        0.12, 0.025, 0.020, 0.005, shape="gamma", gamma_a=2.5,
    )


def build_primary_exps():
    # T2K (arXiv:2611.32106 Table 3: 123.2 FHC 1Re+1Re1de, 17.6 RHC at A22 -pi/2; HK MC RS/WS/bkg split)
    f_rs_t2k = 123.2 * (2262.8 / 2785.3)
    f_ws_t2k = 123.2 * (11.9 / 2785.3)
    f_bg_t2k = 123.2 * (510.6 / 2785.3)
    r_rs_t2k = 17.6 * (793.2 / 1542.7)
    r_ws_t2k = 17.6 * (229.2 / 1542.7)
    r_bg_t2k = 17.6 * (520.3 / 1542.7)
    return {
        "T2K": make_exp_calibrated(
            "T2K", 295.0, 2.60, np.linspace(0.30, 1.25, 9), 0.60, 0.16,
            T2K_REF, -np.pi / 2, f_rs_t2k, f_ws_t2k, f_bg_t2k, r_rs_t2k, r_ws_t2k, r_bg_t2k,
            0.15, 0.050, 0.045, 0.015, "gauss",
        ),
        # NOvA (arXiv:2509.04361 Table 2: FHC nu_e+LowE 128.7 RS + 1.9 WS + 60.6 bkg; RHC 18.9 RS + 2.1 WS + 10.1 bkg)
        "NOvA": make_exp_calibrated(
            "NOvA", 810.0, 2.84, np.linspace(1.00, 3.00, 9), 1.90, 0.42,
            NOVA_REF, 0.87 * np.pi, 128.7, 1.9, 60.6, 18.9, 2.1, 10.1,
            0.12, 0.045, 0.035, 0.012, "gauss",
        ),
        # Hyper-K 10 yr (arXiv:2505.15019 Table 2 & 3: FHC 2262.8 RS + 11.9 WS + 510.6 bkg; RHC 793.2 RS + 229.2 WS + 520.3 bkg)
        "HK": make_exp_calibrated(
            "HK", 295.0, 2.60, np.linspace(0.30, 1.25, 10), 0.60, 0.16,
            HK_REF, -1.601, 2262.8, 11.9, 510.6, 793.2, 229.2, 520.3,
            0.15, 0.022, 0.027, 0.005, "gauss",
        ),
        # DUNE 10 yr (624 kt-MW-yr) & 15 yr (1104 kt-MW-yr) from arXiv:2006.16043 Tables 5, 6 & 8
        "DUNE": build_dune_exposure(624.0),
        "DUNE15": build_dune_exposure(1104.0),
        # ESSnuSB-360 10 yr = 5+5 yr (arXiv:2206.01208 CDR Table 7.1 at delta=0, 5% uncorr norm syst)
        "ESSnuSB": make_exp_calibrated(
            "ESSnuSB", 360.0, 2.80, np.linspace(0.15, 1.10, 12), 0.40, 0.18,
            ESS_REF, 0.0, 2893.1, 9.7, 1300.65, 505.9, 32.35, 164.5,
            0.15, 0.05 / np.sqrt(2.0), 0.05 * np.sqrt(2.0), 0.010, "gauss",
        ),
    }


def predict_counts(exp, p, pb):
    return (
        exp["M_fhc_nu"] @ p + exp["M_fhc_bar"] @ pb + exp["B_fhc"],
        exp["M_rhc_bar"] @ pb + exp["M_rhc_nu"] @ p + exp["B_rhc"],
    )


def profiled_poisson_exp(exp, obs_fhc, obs_rhc, p, pb):
    m0_f, m0_r = predict_counts(exp, p, pb)
    Of, Or = float(np.sum(obs_fhc)), float(np.sum(obs_rhc))
    Mf, Mr = float(np.sum(m0_f)), float(np.sum(m0_r))
    sn2, sr2 = exp["sig_norm"] ** 2, exp["sig_ratio"] ** 2
    en, er = 0.0, 0.0
    for _ in range(5):
        e1, e2 = np.exp(en + 0.5 * er) * Mf, np.exp(en - 0.5 * er) * Mr
        g1 = 2.0 * (e1 - Of + e2 - Or) + 2.0 * en / sn2
        g2 = (e1 - Of) - (e2 - Or) + 2.0 * er / sr2
        h11, h22, h12 = 2.0 * (e1 + e2) + 2.0 / sn2, 0.5 * (e1 + e2) + 2.0 / sr2, e1 - e2
        det = h11 * h22 - h12 * h12
        den, der = (h22 * g1 - h12 * g2) / det, (-h12 * g1 + h11 * g2) / det
        en -= den
        er -= der
        if abs(den) + abs(der) < 1e-10:
            break
    mf, mr = np.exp(en + 0.5 * er) * m0_f, np.exp(en - 0.5 * er) * m0_r
    return float(
        2.0 * np.sum(mf - obs_fhc + np.where(obs_fhc > 0, obs_fhc * np.log(obs_fhc / mf), 0.0))
        + 2.0 * np.sum(mr - obs_rhc + np.where(obs_rhc > 0, obs_rhc * np.log(obs_rhc / mr), 0.0))
        + en * en / sn2 + er * er / sr2
    )


def compute_cpv_asimov(exps_list, delta_deg, true_pars=None, sig_pars=None, known_mo=False, sig_rho_rel=0.03, io_dm31=None):
    if true_pars is None:
        true_pars = PARS_NO
    if sig_pars is None:
        sig_pars = SIG_POST_JUNO
    if io_dm31 is None:
        io_dm31 = PARS_IO["dm31"] if true_pars["dm31"] == PARS_NO["dm31"] else (-abs(true_pars["dm31"]) + true_pars["dm21"])
    d_true = np.deg2rad(delta_deg)
    obs = []
    for exp in exps_list:
        p, pb = fast_app_probs(exp["E_true"], exp["L"], exp["rho"], true_pars["s12_2"], true_pars["s13_2"],
                               true_pars["s23_2"], d_true, true_pars["dm21"], true_pars["dm31"])
        obs.append(predict_counts(exp, p, pb))
    s22_true = 4.0 * true_pars["s23_2"] * (1.0 - true_pars["s23_2"])
    sig_s22 = 1.0 / np.sqrt(sum(1.0 / (e["sig_s22t23"] ** 2) for e in exps_list))
    mo_list = ["NO"] if known_mo else ["NO", "IO"]
    best = np.inf
    K = len(exps_list)
    for mo in mo_list:
        dm31_0 = true_pars["dm31"] if mo == "NO" else io_dm31
        for d_test in (0.0, np.pi):
            for s23_init in (true_pars["s23_2"], 1.0 - true_pars["s23_2"]):
                n_par = 4 + (K if sig_rho_rel > 1e-6 else 0)
                x0 = np.zeros(n_par)
                x0[0] = (s23_init - 0.50) / 0.05
                bnds = [(-3.0, 3.0), (-5.0, 5.0), (-5.0, 5.0), (-5.0, 5.0)] + [(-5.0, 5.0)] * (n_par - 4)

                def obj(x):
                    s23 = 0.50 + 0.05 * x[0]
                    s13 = true_pars["s13_2"] + sig_pars["s13_2"] * x[1]
                    s12 = true_pars["s12_2"] + sig_pars["s12_2"] * x[2]
                    dm31 = dm31_0 + sig_pars["dm31"] * x[3]
                    c2 = ((4.0 * s23 * (1.0 - s23) - s22_true) / sig_s22) ** 2 + x[1] ** 2 + x[2] ** 2 + x[3] ** 2
                    for k, exp in enumerate(exps_list):
                        if sig_rho_rel > 1e-6:
                            rs = 1.0 + sig_rho_rel * x[4 + k]
                            c2 += x[4 + k] ** 2
                        else:
                            rs = 1.0
                        p, pb = fast_app_probs(exp["E_true"], exp["L"], exp["rho"] * rs, s12, s13, s23, d_test, true_pars["dm21"], dm31)
                        c2 += profiled_poisson_exp(exp, obs[k][0], obs[k][1], p, pb)
                    return c2

                res = minimize(obj, x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-8, "maxiter": 55})
                if res.fun < best:
                    best = float(res.fun)
    return best


def scan_coverage(exps_list, true_pars=None, sig_pars=None, known_mo=False, sig_rho_rel=0.03, io_dm31=None):
    scan_degs = np.linspace(0, 337.5, 16)
    vals = np.array([compute_cpv_asimov(exps_list, d, true_pars, sig_pars, known_mo, sig_rho_rel, io_dm31=io_dm31) for d in scan_degs])
    d_ext = np.concatenate([scan_degs - 360.0, scan_degs, scan_degs + 360.0])
    vf = interp1d(d_ext, np.tile(vals, 3), kind="cubic")(np.linspace(0, 360, 720, endpoint=False))
    return float(np.mean(vf >= 9.0)) * 100.0, float(np.mean(vf >= 25.0)) * 100.0


def run_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: PRIMARY-TABLE CALIBRATION, TDR/CDR VALIDATION, AND")
    print("          POST-JUNO-207.2d MULTI-BASELINE CPV DISCOVERY MAP")
    print("=" * 78)
    exps_dict = build_primary_exps()

    # 4A: Primary-source table & TDR/CDR milestone validation
    print("\n--- 4A: Primary-Table & Collaboration Milestone Validation ---")
    dune336 = build_dune_exposure(336.0)
    errs_d = []
    for tag, pars, dval, pub in [
        ("NO d=0", DUNE_REF_NO, 0.0, (1155, 19, 236, 81)),
        ("IO d=0", DUNE_REF_IO, 0.0, (526, 33, 492, 39)),
        ("IO d=-pi/2", DUNE_REF_IO, -np.pi / 2, (707, 28, 396, 53)),
    ]:
        p, pb = fast_app_probs(dune336["E_true"], dune336["L"], dune336["rho"],
                               pars["s12_2"], pars["s13_2"], pars["s23_2"], dval, pars["dm21"], pars["dm31"])
        f_rs = float(np.sum(dune336["M_fhc_nu"] @ p))
        f_ws = float(np.sum(dune336["M_fhc_bar"] @ pb))
        r_rs = float(np.sum(dune336["M_rhc_bar"] @ pb))
        r_ws = float(np.sum(dune336["M_rhc_nu"] @ p))
        errs_d.extend([(f_rs - pub[0]) / pub[0], (r_rs - pub[2]) / pub[2],
                       ((f_rs + f_ws) - (pub[0] + pub[1])) / (pub[0] + pub[1]),
                       ((r_rs + r_ws) - (pub[2] + pub[3])) / (pub[2] + pub[3])])
        print(f"  DUNE 336 {tag:10s}: FHC={f_rs:.0f}+{f_ws:.0f} (pub {pub[0]}+{pub[1]}), RHC={r_rs:.0f}+{r_ws:.0f} (pub {pub[2]}+{pub[3]})")
    rms_d = float(np.sqrt(np.mean(np.array(errs_d) ** 2))) * 100.0
    print(f"  DUNE Table 6 cross-check RMS across NO/IO x {{0,-pi/2}}: {rms_d:.2f}%")
    assert rms_d < 2.5

    DUNE_SIG = dict(s12_2=0.013, s13_2=0.00066, dm21=0.21e-5, dm31=0.032e-3)
    for exp_kt, desc, tgt in [
        (100.0, "DUNE 100 kt-MW-yr (pub 3.0s @ -pi/2)", ("z270", 3.0, 0.25)),
        (197.0, "DUNE 197 kt-MW-yr (pub 50% @ 3s)", ("f3", 50.0, 4.0)),
        (334.0, "DUNE 334 kt-MW-yr (pub 5.0s @ -pi/2)", ("z270", 5.0, 0.25)),
        (646.0, "DUNE 646 kt-MW-yr (pub 50% @ 5s)", ("f5", 50.0, 3.0)),
        (936.0, "DUNE 936 kt-MW-yr (pub 75% @ 3s)", ("f3", 75.0, 3.0)),
    ]:
        de = build_dune_exposure(exp_kt)
        z270 = float(np.sqrt(compute_cpv_asimov([de], 270.0, DUNE_REF_NO, DUNE_SIG, False, 0.02, io_dm31=DUNE_REF_IO["dm31"])))
        f3, f5 = scan_coverage([de], DUNE_REF_NO, DUNE_SIG, False, 0.02, io_dm31=DUNE_REF_IO["dm31"])
        print(f"  {desc:40s}: Z(-pi/2)={z270:.2f}s | f3={f3:.1f}%, f5={f5:.1f}%")
        val = {"z270": z270, "f3": f3, "f5": f5}[tgt[0]]
        assert abs(val - tgt[1]) < tgt[2]

    HK_SIG = dict(s12_2=0.012, s13_2=0.00070, dm21=0.18e-5, dm31=0.030e-3)
    z270_hk = float(np.sqrt(compute_cpv_asimov([exps_dict["HK"]], 270.0, HK_REF, HK_SIG, True, 0.02)))
    f3_hk, f5_hk = scan_coverage([exps_dict["HK"]], HK_REF, HK_SIG, True, 0.02)
    print(f"  HK 10yr AsimovA2020 (pub ~80%/60% @3s/5s): Z(-pi/2)={z270_hk:.2f}s | f3={f3_hk:.1f}%, f5={f5_hk:.1f}%")
    assert 74.0 < f3_hk < 82.0 and 57.0 < f5_hk < 63.0

    ESS_SIG = dict(s12_2=0.012, s13_2=0.00062, dm21=0.21e-5, dm31=0.027e-3)
    z270_ess = float(np.sqrt(compute_cpv_asimov([exps_dict["ESSnuSB"]], 270.0, ESS_REF, ESS_SIG, True, 0.02)))
    f3_ess, f5_ess = scan_coverage([exps_dict["ESSnuSB"]], ESS_REF, ESS_SIG, True, 0.02)
    print(f"  ESSnuSB-360 10yr CDR (pub 71% @ 5s)     : Z(-pi/2)={z270_ess:.2f}s | f3={f3_ess:.1f}%, f5={f5_ess:.1f}%")
    assert abs(f5_ess - 71.0) < 2.0

    # T2K Table 3 check across 4 delta values
    t2k = exps_dict["T2K"]
    for lbl, dv, pf, pr in [("-pi/2", -np.pi / 2, 123.2, 17.6), ("0", 0.0, 104.3, 20.0), ("+pi/2", np.pi / 2, 85.5, 22.2), ("pi", np.pi, 104.4, 19.7)]:
        p, pb = fast_app_probs(t2k["E_true"], 295.0, 2.60, T2K_REF["s12_2"], T2K_REF["s13_2"], T2K_REF["s23_2"], dv, T2K_REF["dm21"], T2K_REF["dm31"])
        cf, cr = predict_counts(t2k, p, pb)
        assert abs(np.sum(cf) - pf) / pf < 0.03 and abs(np.sum(cr) - pr) / pr < 0.05

    # 4B: Reviewer's isolated DUNE 2620/480 diagnostic on the legacy builder (for CHANGES.md traceability)
    print("\n--- 4B: Isolated Reviewer Diagnostic (legacy builder, DUNE 2200/1100 -> 2620/480 only) ---")
    leg_hk = make_exp_legacy("HK", 295.0, 2.60, np.linspace(0.30, 1.25, 10), 0.60, 0.16, 2100.0, 1200.0, 0.04, 0.18, 500.0, 500.0, 0.15, 0.032, 0.025, 0.005, "gauss")
    leg_dune = make_exp_legacy("DUNE", 1300.0, 2.85, np.linspace(0.55, 5.05, 14), 2.40, 1.00, 2620.0, 480.0, 0.04, 0.18, 450.0, 350.0, 0.12, 0.025, 0.020, 0.005, "dune")
    f3_ld, f5_ld = scan_coverage([leg_dune], PARS_NO, SIG_POST_JUNO, False, 0.03)
    z213_ld = float(np.sqrt(compute_cpv_asimov([leg_dune], 213.5, PARS_NO, SIG_POST_JUNO, False, 0.03)))
    z194_lhd = float(np.sqrt(compute_cpv_asimov([leg_hk, leg_dune], 194.0, PARS_NO, SIG_POST_JUNO, False, 0.03)))
    print(f"  Legacy+DUNE(2620/480): DUNE f3={f3_ld:.1f}%, f5={f5_ld:.1f}%, Z(213.5)={z213_ld:.2f}s | HK+DUNE Z(194)={z194_lhd:.2f}s")
    assert abs(z213_ld - 4.20) < 0.02 and abs(f5_ld - 60.0) < 0.5 and abs(z194_lhd - 2.77) < 0.02

    # 4C: Primary-calibrated post-JUNO-207.2d multi-baseline discovery map at Dec 2026 NO benchmark
    print("\n--- 4C: Primary-Calibrated Post-JUNO-207.2d Discovery Map (Dec 2026 NO, s23^2=0.480) ---")
    key_degs = [90.0, 194.0, 207.0, 211.0, 213.5, 270.0]
    out = {}
    for lbl, elist, kmo, srho in [
        ("T2K+NOvA (unk MO, 3%)", ["T2K", "NOvA"], False, 0.03),
        ("HK alone (unk MO, 3%)", ["HK"], False, 0.03),
        ("HK+JUNO (known MO, 3%)", ["HK"], True, 0.03),
        ("DUNE 10yr (unk MO, 3%)", ["DUNE"], False, 0.03),
        ("DUNE 10yr (unk MO, 0%)", ["DUNE"], False, 0.00),
        ("DUNE 10yr (unk MO, 10%)", ["DUNE"], False, 0.10),
        ("DUNE 15yr (unk MO, 3%)", ["DUNE15"], False, 0.03),
        ("ESSnuSB-360 (known MO, 3%)", ["ESSnuSB"], True, 0.03),
        ("HK+DUNE 10yr (unk MO, 3%)", ["HK", "DUNE"], False, 0.03),
        ("HK+DUNE+ESSnuSB (known)", ["HK", "DUNE", "ESSnuSB"], True, 0.03),
    ]:
        exps_l = [exps_dict[nm] for nm in elist]
        f3, f5 = scan_coverage(exps_l, PARS_NO, SIG_POST_JUNO, kmo, srho)
        sp = {kd: float(np.sqrt(compute_cpv_asimov(exps_l, kd, PARS_NO, SIG_POST_JUNO, kmo, srho))) for kd in key_degs}
        out[lbl] = (f3, f5, sp)
        s_str = " ".join(f"{kd:5.1f}:{sp[kd]:.2f}s" for kd in key_degs)
        print(f"  {lbl:28s} | f3={f3:5.1f}%, f5={f5:5.1f}% | {s_str}")

    # Also evaluate Valencia 2026's actual upper-octant NO best fit (s23^2=0.546, delta=194 deg)
    PARS_VAL = dict(PARS_NO, s23_2=0.546)
    print("\n  Valencia 2026 upper-octant benchmark (s23^2=0.546, delta=194 deg):")
    for lbl, elist, kmo in [
        ("HK alone (unk MO)", ["HK"], False),
        ("DUNE 10yr (unk MO)", ["DUNE"], False),
        ("HK+DUNE 10yr (unk MO)", ["HK", "DUNE"], False),
        ("HK+DUNE+ESSnuSB (known)", ["HK", "DUNE", "ESSnuSB"], True),
    ]:
        z = float(np.sqrt(compute_cpv_asimov([exps_dict[nm] for nm in elist], 194.0, PARS_VAL, SIG_POST_JUNO, kmo, 0.03)))
        print(f"    {lbl:28s}: Z(194 deg, s23^2=0.546) = {z:.2f}s")
        if lbl == "HK+DUNE 10yr (unk MO)":
            assert z < 3.0

    # Verify revised Pillar 4 physical conclusions
    assert out["HK+JUNO (known MO, 3%)"][1] - out["HK alone (unk MO, 3%)"][1] > 20.0
    assert out["DUNE 10yr (unk MO, 3%)"][2][213.5] < 4.0 and out["DUNE 15yr (unk MO, 3%)"][2][213.5] < 4.5
    assert out["HK alone (unk MO, 3%)"][2][211.0] < 5.0 and out["HK alone (unk MO, 3%)"][2][213.5] < 5.0
    assert out["HK+DUNE 10yr (unk MO, 3%)"][2][211.0] > 5.0 and out["HK+DUNE 10yr (unk MO, 3%)"][2][213.5] > 5.0
    assert out["HK+DUNE 10yr (unk MO, 3%)"][2][207.0] < 5.0
    assert out["HK+DUNE 10yr (unk MO, 3%)"][2][194.0] < 3.0
    assert out["ESSnuSB-360 (known MO, 3%)"][2][194.0] > 3.0 and out["HK+DUNE+ESSnuSB (known)"][2][194.0] > 4.0
    print("PASS: All Pillar 4 assertions verified.")


if __name__ == "__main__":
    t_start = time.time()
    D = load_embedded_data()
    run_pillar1(D)
    run_pillar2()
    run_pillar3()
    run_pillar4()
    print(f"\nALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t_start:.1f} s.")
