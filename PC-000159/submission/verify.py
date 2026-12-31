#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-000159 (PC-159):
"Origins of the short-baseline neutrino anomalies"

Dependencies: Python 3 standard library + numpy + scipy ONLY.
No network access and no external file reads.

Reproduces and asserts every theorem, numerical bound, experimental benchmark,
3+2/3+3 CP-violating counterexample, separate nu/nubar L/E-averaged optimization,
multi-experiment PG tension, Dirac-Coulomb radial solution, Fenchel-Rockafellar
primal-dual lower bound, conditional residual Gallium Anomaly significance, and
energy-dependent solar-neutrino capture rate reported in SOLUTION.md and CHANGES.md.
"""

import base64
import math
import time
import zlib
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize, brentq, differential_evolution
from scipy.special import spherical_jn
from scipy.stats import chi2 as chi2_dist, norm

t_start = time.time()
rng = np.random.default_rng(20261129)

# ==============================================================================
# EMBEDDED OFFICIAL PUBLISHED EXPERIMENTAL DATA
# ==============================================================================
# 1. Compact 5 x 101 x 101 grid of official collaboration Delta-chi^2 maps on
#    log10(dm2 / eV^2) in [log10(0.105), log10(95.0)] (101 points) x
#    log10(sin^2 2theta_ee) in [log10(1e-3), log10(0.99)] (101 points),
#    quantized to uint16 in units of 0.01 (max quantization error 0.005) and
#    compressed with zlib + base85.
#    Layers:
#      0: MicroBooNE Nature 2025 (arXiv:2512.07159, HEPData 166435) 3D grid
#         profiled over sin^2(theta_24), mapped via sin^2(2t_ee)=4 s14(1-s14).
#      1: PROSPECT-I Final PRL 2025 (arXiv:2406.10408 anc/data/DeltaChiSqMap.txt),
#         set conservatively to 0 above its grid edge dm2 > 29.1 eV^2.
#      2: STEREO Final Nature 2023 (arXiv:2210.07664, HEPData 132368 dchi2_2d.csv),
#         set conservatively to 0 above its grid edge dm2 > 9.75 eV^2.
#      3: Gallium Anomaly (p,n) excited states (Cadeddu et al. PRD 2026,
#         arXiv:2507.13103 anc/chi2-pn.txt).
#      4: Gallium Anomaly (3He,t) excited states (Cadeddu et al. PRD 2026,
#         arXiv:2507.13103 anc/chi2-HeT.txt).
EMBEDDED_GRIDS_B85 = (
    "c-riJWmsIv)^*9TR$6eEpdm;gAwV1wA|!;k5_flZcXxMpclTuC?(Rw^nJC{rr@NtXB6HvG$8<e&FFJEpZ(D2EuEGY{{PwcVaM`6="
    "_QvHPEk|iN!E%P>0?QS-!E#3)C>QcXUdS8yAU~8F`J(_7go05B%7?;G0Th8EQ9)D)6+uN&aTJY8qEe^~Du>Gde~ZF58AV<cit<Ys"
    "3ZlY*pcslWLlB25qAI95s`>vp3egq@6rvSUY!C}Jh)0!CH9(Mn>Z8V}`TsEr*Gy3a8a>K@qA1v*1Yjr&R;XaKLM>DmH9$>JOVk#1"
    "Lf!uuhTlOU;xM4_0~C3ZQG`hzCEB7SDh+lpcv1~i8!$9PO^q0Opnhlw8udRw;gF2Ngd+uo$r@RqC;=$SfiH=6sEz6wF|<RSjTlCw"
    "NoW>Y_}dtM6@|G^`AS(zL}7^UFch8+g%}SF%rNvtgTW3H(G0+_3T;Mv|EDNiGC<*DM3IuE!XeKVh71)AaS;nqQ5pOx0X2e{Zi70a"
    "Zm16$ghrt8Xd0S_mZ1%37dnbApgX^eAtxw)CD%qu@g0p~AiCpFCGe;^;7`pVB08g<s6QHt#-Pb)Hd>6<psnZtI*qQQC+H($@b6>z"
    "T@>lFR7uFQ<pD)Ch>HfO8KCHbdV?iKq6y$l3(yL*5$#6D&_#3)y+J>a1$M`w_~$TWW{Ip(<Rre+Mn+Z0vh^V@T0?f~1t>;ATpKL0"
    "4IM;(87;wL8|;UR;HtPa&MAVQN0C{4=PWYnLbYp&IzVg>09%MCmZJ4&Cpv=8LrlCxUy%Yk;UHWB*TG%!M7$p71VL6P(pQXM^{E)6"
    "Pl=Jy03xFu>IxZZ7{vB0K(PV*={UNC?xVLT32DHe^5L?$A?}T5;2rojrsQWaWP~ES$jH3%W#m)!pl%y{YA{6iG_(k<0~9CF74!&w"
    "fXKGO-nbyHh+E*ncmY0$pI{48khCKI4vNftDyuwY%C;>~d*B}ZA=6GmbJ0qOi=$u*5k*Q=w86viQhW@*!qy~;bS7)a3zAa|*`dhJ"
    "r*a<Qogq&RMq?pMEe4<3ht8n8=pCZi+K8eZ9*LLZ6Zj3bAtgvxvX;Ci`RPEK6AV9t;%BT8WmYv3plXQL=w@b(?T~4&qUY#4(t$@6"
    "!c}lvK(PX!#BZ@3DM`AM_2eB1qeJOE8qH*fAuANA^Hf@Eq~u$3CX$k=N=TW?z(mB@Xa%v+6Y{MgHr50G5Ur7jWY`6V;dtB%JZc%("
    "LPQY*C^i6!0(2OCKua+@nSyLq7&1ojGuFtO-IfDxD^|byQ2p9K_3Hx_T+CF<fJYsI*mwfDRtr8=0yn_@@H~j_XIM{)k&a{)#6>Xe"
    "N3YSs%z7r6J<PV`a)Kc}ik#v|opHl5sNx1L(hj_;9~usf(BxIupk`ofheL1$@Tu{5GroaY5<;4gIpijBqiyLC>cdQ9tl1@O8II#`"
    "@Y$ot${K0CD(96Wg;SYw)kxq|^Pz_CLZ{Fzs2Uu2RRpeqdxABN;Y934Dw9#<1hJsC=?1E2`Z3>_5o~VmA-9!ZA?%a=EQ;U9QPQje"
    "nsA79d<rnCHBdQDLk&+va_j+_sxBS?5q<@8B!YB+ER{%#(8=@zt;<|v8nTGn#0})z3H@bz<++uaV=zaNJ&v4aT`@k&OYvc<<c4fz"
    "u!o4_E>sQ$&V`FXbPU03p?>Q~Su%{ABv!N;Jxl|bMT{@IpKZg1^0tDDEKa^wQAXuukuipx<H#(|GiFw%d}XR0Vx0Fi#>XmPRVUGH"
    "^d7R62QG^1<DtN&?n2e5Os0@KBoOk{OInAy#k6L1+-YtxKU>%(lPN|jW7Tyu2Xxt^$PPzlo|Pw)NEahStmcg&?{<_p$vDVY%Ry}%"
    "1BUw=;=>hcM*<!M_P7Hzyb763UXtQ;AyqTO7#+KgZO8@jj)K3enf!`kkgB`I0c{V<1vWp6BQqqqGK~>aB~0PERV0gux}%#E=~F?$"
    "ZUEJE5j_QVXovITYPc7$k*iok;>a|>QJSu$?#x0aKYNFr$MxoW3JYZa$cHIws|RXidTc%3ZiiFWC{l1_ha~HMmC3hEHN+6>9iS45"
    "7MTs&X$NGiyXbFFP5!tXZjWc;Q<woxH4^-)C|yN8nbk~5_9J_MTgC4X5@mH2a#fPLyjEdZ(#FnVi;Jgc);N9-NlM;Ii$r9KVomP@"
    "F)|5q)_SnWCEz6#GH(&!>Z9;Z{2m9BZV=~wbOyD7D34<QVUKgW`OAWne1@Wis;R{l?Jmmz+Zab5H!E+)fUI$3jU;pbGLQI_IEgmK"
    "yJ(Zf5?Aai`PO2n>Bpdkd;p6C059ndo^=B_Nj>0IYTA>2qobH0_Bp#3D#r~WK)zEkTD8d{N>{<^AKN-ki{1b6*%tIFJS!Bbk^Bsn"
    ")LGczUxpl97UHBTAQ5fS8S45dG#%K<4$!j?fhpR9@@R<1;sf{_E=I;fgjAvDXhTK-J~E4&#BUR{@<ob%fTN<Wi&a6p(@s@Alzv`$"
    "y$V{E$_hnxShDglb1b3BRuTOxPKx-3plwAYqtQ&@C%e%F^a8S$C+NV=cnQ9Rok>e_5Ik!h^=Hm9qaa_^<huzcWeJLKRci~iF4PL!"
    "&2cK?;qEso@6mz-O7E%efE<1TN!FH0-;Wcqn7VOdtcXmd9Ax2|kh@wyoQOzfq1B*5u0S2Jz`?*yhT+}#3ocHklFy_ieG8ry&DwGb"
    "-cx8LdoMqte5)R!oo`v+_Pyg!_oluNf@>D^DIHd$ORMaW<Qz>#J0Ska(IQrP(JEyjQmO-wZ!RGjgXVy`Jp@tm8S-yo(6qCGo!FD+"
    "<S5BUH_;g8BXf{l#~t9Ytg}3yGERM7b5-BR=B-0RH)o%oK~Ewc#eAw3*=q5iUqg~rE=#dY3KlV1L=P(hQ7`&eHB{G#WGtG8HiAlj"
    "hzR&rEYy)r_yaCPCXsKXGbPLtrU`J}cz&SpOg36ET=m-GtS;7ig#B(8UoYQ)paN&3*Hs?cY+HZ(dB2Lo982bE%iv>Tv>2>X2%^3e"
    "AgL-L=?u(q0;sBO=qzw}70!$60Du1rG)N<ek$iLqt;)#RTkI9?3twJ#Q@%m@QoTU?#PXi)KBog71#{00?NfAO+~x)sd#s**Wsf8J"
    "os}6DgIx@&(PR~|u9%Qi1Mg~yx<Xx?0z73esF6>Qx1yjTF2^r$7#Tx8l8%&P)-j#gT3joBrQj~Vu6U@bt7)dUwwdDK>V|#h1`Ua9"
    "UAjaq*AD(;r)(O0@6X`K*ed2o3^oyCzBJ_F8j!o%K!qOx@xBgf$pgfIHmm}i@eo#!1hSjtp<8GbM$O)5Z*WvdkbRP0Q(9Y`*9KU{"
    "*u^=I$W_VTGyn492P@8LI&VOc#q@kqk`v0w%IMjhvdGEqW}Q<JiRfMVr8p@8wXqT?-X_3R`T<i}2nz8$=qf#qglM0O@8LXT2zf=C"
    "(9d)+(}FF>RpX}!3i%<$U#dt=KK*^``VOyMFMAIR8Wy>_G+X<7$I27W?X3Scr%0T#!H`ilHs#{nl5d5AZxu}CTirmlPXjK05SaXT"
    "<blhBR^N`3a0O6QPIN9U#3V9@*iGDDysK=re4ui@x{S7uWoO&UPIWw<`Lzq3RkV7A=Z#3eeG7|&MUs-7(eEyo46A(#4zZ$yNcE&>"
    "DvR`m3_KrgL1&;QDsd?2swwyab|Rg~RT4`t(_TyjtLIdFh%iYOs&G@awD8sqx7ua*%(;eVn>_2nZbbj6GP%{15&bt@e*8N~T+EiM"
    "84CAQ9eEQD(X&i3QXQ&dE3n8AU|cJpCSFJXAO{?cJK<Fj?crpilz&-f4bu*ME0*sr+=u)-M0L+%qb}HbxcyU?SzfBZGvRAvuGdIx"
    "A30&v?z10%4T(#ZDAM9E<lh34J}C+Hy|QGH_P~NiLrvU(jzcA(*c(>_Wwjf8D~_xtcA(Y0fTN6O+j4FAS%M(ntk|g1YhLNPSl_X)"
    "?CRrvBJg~KW9cWgK6g4bW$dA(q+daj8IFv3S3olBGStKhQjD~KN;1%_k|=?t)WPHM39JVGyO;RW<unXb?o75b*N&eqAo+5|eAQQr"
    ")4Dk8jrQ)Y@4Y4lE{wpXzt?Kr`TbOS)PN+X5uF(x*Gw5?ZZrO9h><eDQ)-|F;9FuPnT(cza=!?9OM~-4luX8Fu_b9r4nYQ9L~}F8"
    "nZ9fVt{9&nY?H++@~e7SgzBbQU9_`xS?8$^I91?q$<j3fJ6KPeav&#2vc{G+(%myaV(={!<EjYUu^}jv?vS^p0Gr>9E(3Ga;R3iZ"
    "o(A!54b^=YaiL?Vidn#vV|Cm|juFbr&d6se52|Zw$6HRdo$7SM<FDK_fBC3am6x<4qbF@2EXB#sR>1VR*EItsoD%IOmQqY&!D5s&"
    "2L0X>wBmGN^ZTH>e?-=xN}7S*y$C#|Hd#Ytv>km++cP@$Bs-s*%bynt%ik*gRyEeN)Q8wSbU5r5?t3zCks`a|UNjCI^k#MV6A?*v"
    "+$y_@o>}%a)I*bRnKQ>`s3T<H(V*Vfp(E%H`i2~FaoiTF;zfv)cruH;Bk^=EEyi4C2C`+j2)>4}Mi!;;R<!}0c+|?<e!k0SuQq`n"
    "BmBxtPiWj@#k>NSQjq-2^Jnc<KFPg#Q>+(;dKd$Bq$0$KL6!71s*?TaDoR9J9D=Lkfp|TB0BpV{SwIp=dAf~;G6$JvtT!j;9fW$a"
    "`|{Pwi|YQ`OP23!_0D5*o%0_UHoio~>O0$anDq2u#@>}(4bQ9#k+QpB>Yf_95M_)iu>qjyDD@zwK&)>CCVv-wK{hxH)Ky<#j#sdZ"
    "6d`@d5n>JAb(L0R?lAq?f}A~QtopL6^2y5O>PT%H%bK<kPPIL9<@U-KR(wdM{Vj@)c(&=Uw;~d!96x)?(`VdmOqpORn%vu}Dq(0Y"
    "b$<s!Ri6oQz748~*nd!AUtAiug#5b|-^W@KO?s0(grn6#VL34~7$1m}VO$fwov>2oqPVQQt8SznU>RqNoNl?7^xG2hy2zKfsK)2}"
    "Gs|3V8FE+VPoLsDhIc=8*VlX+E?k-;Gj!+5n$2h!cA^J@KN<FS_MvmYeE)&W>xW|?&PU?4_%cQ$04m8;a)H>=MxaX^m=T~%=CCoG"
    "jDN-dfQa9$XajlptJcEmlx;mHg@>=7cgUi`6UznESN9B^?RrYAjOI_D_T4vmPs;mm>SLKt!Ws4pOPS4QG?4ao3_FJ69@Rp$7BcQh"
    "bQ8S>ZD@moKpnQgqaZe}VnXsj#u@`&g=rKWP45DCT*TP33)v#vTW$xxRM;<*D~2g!)YUZCbWg3O+v%Lgdo=a?l=noT4Q02~3Fv%r"
    "V)*Ww?^8d2TK`Flz~Dm$8;BhSL$9~AG(TprLPH}4!(78;G#9wl7T~+*(S3++4m*G{EDN?6hF3r({EB@@H8LFZ$VU=FyU^X#f@#j2"
    "W(u)8*jVlzx03HGbe2t*KUcI<g;|u<{-wWS-OK)_b5O3mevk566(VIu);!lXXylHyVYk!Uz!U>nVJIZcQ>NIVnzWBDPBn;oo_(S2"
    "jRi|Afc&%#9Yz-b#e2|Fwm1Nn#PvX{&%%50W2_-XNk_7r+y@q)Ko`)LG?JObd}121H`w~zH^9+WC?_i?@1eM)Y^2VsiPfF4ylB(f"
    "VT;SXT!FdY=N(yaY^i<K)GfOYJiM^!sk9ipQrRJonJ;CBq6KOvP09>5+G07{1W|Ds-9XRLSBP#moF6nub37O?!bhc@^k~wRtOHdQ"
    "Ks!Ke@JtO*yE?Wv`=0H{QGOX;PY9IR$lVmxmAh3{E&R1*_2;ZE*fw;W;kv+cTkc#Tkp(-)^s8dk)UNl=>5X=$wMF(gQldiK(Wwgj"
    "qpmc4WtdwU2#R(hREs50_jZA<y$oFU19+7k&I3BVHtq`iYBNMf680lC$Y^qu@HCcArO#*)W+wBEX$tnJ$vxzH^ZvqX;fQRz{ItSC"
    ")l2Q9`KHZfx!QWQU4EyAZk4?X`!@@5EV!%W!%9Als&>mYfo||fmzi>Ik<5@x03?e6$xc9W36LZr7Cg%zDtRs38Bf3)@Fn~Wdy&dy"
    "7}-w{EkP&Hr!<OL!f4qcEW?fBT=)Zg4<TCS1r{l+9H#oNUaT3R+h!SU6K#LQ>9N~kuhIU!LvBUll5Hx^s~_9x+{hWrGP8+a@@|eH"
    ")0)rhnkGeKlfA31G^LR;hh>=k*?{&y{kw{upifAK9f7--!u6$@nO*oU7Dy;*OlFeHka_FVjS%adn1@U~_7U5O)9^b%VU?AI$U_y?"
    "l#5i(7AG|8bayP9*)+1h?ex-ZlUE&o>kz-l$I+WB@O3-3^B*#Fo<|08k}(=X-pz?+dVys|N<L<o0TR(XMW2xZy8wSLhns?`5@Y2x"
    "wj-rUAF_>nCQ+cS-qOmz<;#M9_27K?XZ%iKp=^=-utKdGp!U{qIv>l0)}!oRJKl92==s&JTX1Cfh~kIK)vmR^rA@!h(^7J8c6b7k"
    "@uZHKXyZJSY3{P2G_h#HGYOR8GAZ`|g1Y`1A#4eiy*NZn53tQ1`~);f3DS$~B!pI=OR19S!~9@IvjN;AZY@7X7$}=6Kc@&)9Z`?b"
    "Ox1m~+-vjI{-AS+M;o8T0lNGj3$HFcy{dhadfjJ?b2F<YSs_XvJ0V$Qfm+g}S&QVHJWiUYSr6WJ3aaBPgrPbH08?p#hk|;)geeIl"
    "9mqyd@D=F>>LM|f)9hd_p3f@;$tudHE0n5@>ZzK)bWN?=+5T|I<Lctc<ksgM6>%V18-J&6-VPDN%$dp0V+u-B?G1dzV55r0X)VLf"
    "Xb<C_`+TS|JHg*>fPE;`$^5u7WPus@2>yuuNprFuY?D9_L!Cdtv}B#R$J|l=xbQ|+P_aYVPTg5^MK|B-x$SAk)@~oY=I2?LuXT}p"
    "Wjoc-wanko6`8M`;7Oa^GDA}~)l_EMxs=0@pP!;1pt6FX%Cy5%@By3%nYjg6h6C<(j#dCJ+>Z_BzH$%wmx8^#lY**lsO8#O`lZ&<"
    "_EVfsc{ur<4EB#)TyjxmrzVAZnscs<tYbowD_#7g&C?m%#V}#h)X2hyNON0D&_;9sD*q#3^;(=8GFme{25*CyaRhxbkGv(N>3ZtT"
    "tYiwa_t=?Sd%m&IOSW4csC=Y)Wf8CQwi;?X(Xp#rGw(G4v%?k^53bOlexELBdkg6;<AJiPo~iS6O4P(klXRxpt#)R!TdU9x$-~}2"
    "rE!*~Q+h!*I|uPnnDi&7h#T!sU(rU)Gp0A|$vp)RJ1jhx6;hm0u2A39bk$F=E@ywvIX;(V?p7hk3e79yS!;jW%sM}*d3|a;S#g@w"
    "{J6An|Gj4NbfajOags{e0^0W~dI{0uhzo#f?2VUz{*{v$GKyRS1~Zy|q%E1(pn!w8kK8r>wx9$Lb5_|{w9$rJPPJL-u+;UWSJQw8"
    "VY{O|D$Qz=Rqw|&LqE$HiMd@O%_btsNs(VWdA6eu8U`Fd+=1U_oQYttlZ3=z6^;}qgTN{dv=hAyb$>Tgiha&5;5ze7g}$<r^2*9w"
    ">N1+^x>r_9?LwT7d2IEo9^z6sIMy;D`#x4qkfi7P#WI*EH%xJf{xwg^V4_}mhj{FY3qpPAhnIm(WWXzjkkf#q1HC{CGg}~5Zn9&!"
    "I(#Xi8t{87<weyKi#ob^tB1CQohG{H^=%uxInt+e@tT=;tJCVnw5;DZopv<M+7vR=EvCuYrpc4DDKUTE81n}8I2v!k525N;CDX}0"
    "5==(`%df$lXKJ%w*>zkWzNOGZwo4wS{Gg(mPP%$lPi;e-I=TPtqYCzjtWe6TM$RnqEB44dcZoBn`#}ZYM<0<A=fXvB0`3nMxd0Jg"
    "5bFJYqN4Rcb$NhV(XsQ{k{seM@yCQaGH=C7s47D>ME}WZh~0H3PmiU(2ZC=#ek`@M#_yvD&Ok+$F|&qP8BJ5=lfkbH6Tnx{GxQDV"
    "AP1Mkjqnh>8ehRY;OI&A5hbldw@O-`Wk<8#+%;|?KTH@c+ab4C?o`dUxTPIvxzeVSgW7ea=Qw}Yd`F9nE$3M`bFXqw)s0B4B(us_"
    "DSE!PboQl<amIhNvBK|=W@n$F@8DOyI2zb-f4ms~1w22HGzA6uo)n`~=m%PxIm^Vcx7a>hex4UT2vi=fSgfp|j?#?Q6|?GYTiNlO"
    ">oTu7dGhDKRdiu_i+UL$$vQexXWoqKNCl~mr0q;hmF5F?qT}cq=*S;PZ=5?F0QvU}{*Hr4GqM7Z6a`-V4r1gaQ<}X5`q7vF$lrx}"
    ";-KiK^iV4`rFAbYEo{#@RB^rNIo|(TsJ=*S?8Dlb$NSGjNobl*kvUf}MTucfe!4U#zXw$DZOB_3WZ*DhUY+oCU@LF1J4qmO$rBPv"
    "htbEhJhPuE#-3-paiP3IND^%1brtuN3)P!7o_e|UK)a1jN8FL`>L8bh>Lu4y`MDhI`BPn^*yL$>(|mTnRP)*9le8W1RJ<R*1tr;#"
    "EF+1e1f54&&|Ytuo~$Exo}0&y5@yP-$jd2_8foh2a$60zo$ff)ZHl)nFtUJCv{32az+vj&nRmb1CNs#HpuaXrIrt%HNj3Ju#c)0F"
    "u;oxq7*Ysw*FmDA&FFC&!YpI_*xhUs&XfPae-yOxI*NzNmFfeU2)(cMD!XS+Dvvt8ZowNPG%*vaW>?#@=O`IPO8OpNFS8!rF5q0("
    "!5#=(ODd%)9){QAYoLb<lI~;=QP8@OgFTt4j5WJ}EyjJ~4)JS*t+FTbSmkTg6$`y?tK~JDX%0@VGdwH$PYXR!_-)w^wKKNFuk^rD"
    "_wlM2y{fs<8bhQGSPG68#)voMu0{AX{sQ`>Az4UXkVra_Cek`k6)Uq3KyMY{wE~h^$V)0VDihT4ni;xStNymt96!2F_Ue%*F<*zG"
    "iRHd0{3_2%-E%QSdP*fpjl-0=#2maGYRP5v7*xFqd*Dc14RqENyc0hH6&wRR_#jb3Roo8MWGJZM0j!?e%5?;$5-uw%AEZcB&Qnj;"
    "+|f<2I$}H1F`wI6uN8T$^7kwHu-u`9U+0X0sk#&yV`(I@Et5^eyp`T2^?-3L#3%75>_h63Iph&!t`YPpjb{!r#X$qN<Xrg|`~~5<"
    "j8imG67>TMYu#$g{WfhKZn_lqyqNn<$h$(9%jj!m9wixjSWdM`cHQn%Qn#C8d&pdIxD6hUw}V}*NgNqVE)y@>o8F=^(rJvp*iKv!"
    "&kFwt7V^r93(9fonHpCAz$)IZi&Jm+r9RO?3&RhU5UON0C-AF`K7EBuIkVI)&6y?fluVMOf6D=u3E*STursK}*-%jm&<XT!TA#Vb"
    ")B^^&0(4_#p}K6S{H0=)s<XvbZ6nL+Hr*X^yT106=Q*Cwx>$v{Kc!5}dz7i;zHTxO!?}z(XgR2?!{`!3%NL}P7)t{@7_Y>aL7j+M"
    "_yDn>4e5UB!%Syv*hOp%m&Bdr_XuZXYQ+#`L3I($TwQys3%1W4@4J2R9u#<{z}0AZ<?NAU&F6E%z0!KuI?20kf%Z-Dt_gStevEBM"
    "1u~9YA)d4+y$(8SD-*^ZW7}|kd=md&kjdjf|Bg}5(#Z7BtrF};IL&gu=rcGdDZFIKBUOF|$?sJZ!#Of@w(=JAq5}?v3f~S-1mAjs"
    "ZAm<t0NU4^_5viunaxZndys9$x$}SXkA=^&f{Lxc>brtwTxVrvm&eJ|J<?}a;O7F*qF+|}S$m|fD4A#CnnurRC-v`!N%egRXp_C@"
    "FLX!3AzGw7ZiUC-P53rekz%9|_?DQ5cTyK-G{do@*j(H>ZW7-?Xe}EpzpZGl3blyS9@B5Nj<E0OJl^Aq@9<zQvUtpls?PsPtebXL"
    "47|Q|GOwR%#_J7d;tXtfAn2@fI0@$^t;ss_g~Zauln2)Jf@#Y#+*+<JUs@<GOOUTn1gid4%d|c94Xkh4$(<cND*Jv8Y7{ZH<fSS<"
    "A0_5HzUK8Y^B$zQYic@cIY-*9JA^KR^8E*@V=i16*D{`9`Wq@r1G0#`B87n0e}v3+g{i^5VkdKz`P_n=EJ8j|!K#j^FKMFm9@bOr"
    "_Bb5_^*bTxUAV4f`6~aWO{)KbP1=~*q$Bg3X~R-(4c7*$d@)%a`Eto7a&2#YW9z$iI%jW>hQ8Y1ArS{kI#>Ojj!I6Ev@t^>YONh+"
    "T1!;F4e=nn0#rOE`AB=RiTofH=yIxHx&f!}%qoDdbmyxG6=ZGYdljWsmKH(UmHJuMx$GM|kM_9lyE?dZ<o1}F)qd8ya<&_69`lBM"
    ")b7S=GF$2jA4C^`(|<$?;9iAr4cr~i!AEc+_9XSleDa(`(DC%WkwZRV$8zO)FTqikU*1o_sE(?yYhv{w)@$tUIem7I@J$Tr5^=0#"
    "T-EF={LkmFw2{)ptXnVkBvwiOWw45s#OuWggAI_q)W9OeZkIi6OaG$zn5B#tyP2)Q>G((dCE=;ePq9Q<SKU-|TDQbXYZu~Fz`ec?"
    "4r&@cwZyl|IbkbVbFZxIk{V0TWDi>_osu)?UuRqZSH<1HD#w6D<{>R1QofNmx{7L<{>*n~IP1sV<<{^sgypiw@;XYb+EUX=7h|=`"
    "_Ne0#x0l{S178*JEHS=vPPvL_HeAKjMNQw8FxM#KQk}4Vk9Y}(sN<)B_I-t2fOX9z4}lGjq%Ubz<|I>&y~hscO7U)jjV!OckAkXB"
    "sPAd2>q}anv{N{TdW`XH5Uh!u8`Hkp??rq@TqQbHJu%${A?^x~GWLnK8~a4x%yQRqd>$e`l(ZuoA>!lcvQ!b@gRdr3l690HR#a5E"
    "S`^jp)9<h@Yd^*Lj7OxOYu@{jgG;rn{`*`dJ(8F#k*rFCBwFediCGwt5Ym=x0N*N4mrxngg?Y_%U<Gay*M+Ynl$W)Z?}6N9ZIM^I"
    "PQTbX*uIPN5)anzM)0smRjHHJ{$!8-=XjUMAk*?LJ5mvN*LC7Y`_p^0EVGX(#$I51aACY!ATkGeeZ>RiLiGlXtDabQv0LD@!Tp)f"
    "<RDo@sgj$kWWD3?@38t6Xe&Ab8aU<Dcq2R%ug2G~4479xa)jt<GkS#PVdgSU>?*bbC+BbSr-gg6T#5yt<eO>E>(*Mi+Ldyu>OR6J"
    "ENE@`#}Zwt<g81d-F#6_vaori7;57SNoNJ(GPpS&4IJ_=){xR<I5|U{Xa{<hhA}G`A9fpCo3rMh^EZUIvJk~OWh>yqcXhk0a@)l_"
    ")dD1eL9@ayl_>ZdyeoZWOv{F=CRauS?=n=z<<dF+3sSdBDOJXrxCi9mqxb{%g37qSSQ+2ZTFhA{o_)ZM;9_`ZK_~N-w^O`Tu2t{S"
    "c<HHi2fHawGu-$4R1I1cexStL%Kt`%FP*9<(ZYChiuta*SW85mWru^MnYEF4J-&hEq%i40b`yctq#LLeRFlt4Z&t_c;(GB_g>tfH"
    "@(qf7s!wWO+fg5Hz0dBB(=GQeKHY;hKxOPvS-{yZS++}_W+{@F(zsO8Qp2)<rGce|rNeq`iLGGSU|Yatj~%fScEN67D^KhVF_Z^X"
    "ekjzOLby0C1*j_mx2ca?;?B4qc;qaIuDzg|-(Us#6G*bdk%Gb;hls*}!&<^&4|&W9Dy1uS2d?i8`raR6C@;>BBXAMO3L=WCH~}|>"
    "OxFt!!&C4QycM6u4}n9wkSOxIIDX9<x@2ou8?E60)(}y+0SYhd0~|R3JTD&(2mK;iBMw)?b#Y@*{N3?j$k_`ZLmb0*@K?y(g-J6q"
    "o%~50iX2!Y#itB73_j(Mflr0tFkBE91=e2{tWgs(bsJzcCZE~|KJ^wWNf4<DoO2KGf?r4Sr>)^GS;JSdhQX%_<0#<Cagt9p0~CFs"
    ">WDtI4Sebma2t10l5`?V$YT;jhtPiuN9NW@!I7CYLM3Yy18c-e)@T3`-W3nQlOR{G!-w#7(8+odM(UICpa3+q2|Y!lm|sEiyP3+`"
    "EK@lfaioonD2R>nxC*X=o8Y!kZ-(O;cqK&mDX<0tYs7#xmV-4!*8G(YWZc=GNAhoZm6)kQz^fu5Q$<7FkH^(<J*fVoSB(a1Y=j8E"
    "g5LoT$V(E)XmXrb(0cSFSmQpklpW9gERvkzP-la~JmaQ~af4S?0<UU_TZ2~(!sGFLyal-ObNmfEk!aw{OF+W})3Njm9mNE*TF##z"
    "ApBVz*+)nE`j^(LOflXRcfh^z2=J;Ecn`44FW4TeQHP8JYghuqyhy7t@0g?PZq7=$DEq4T86<zkuQIkrN*y;uM^oHh!Z979V-IB9"
    "zp*1!zj|a6xd1A^8@*54F!t<YR?gQEO3801tu=oh$<J8C6z3_Gyez~=4aiola2HUL6QBZa!6zZgc~D_>Nnf&qU|Nyxr4h_+W(7Nk"
    "qrwuIM%mC}j{bjx#83xQXROqbZitW=T+W!UM2n2XGoc0^#5eJ0>_#d<1zbfENh!LL27|(%#V+NZ^Ot3w%B>c!ERQ<;FT5+gO;WR~"
    "6yGWh`cceSEhLLf#EYN`p2IJ(iiDGnWDTfEf8hHZ=$6K8b8aVJL-t64Er{i62iEIP<>2hFh*n9Pe@*c&@<fA84E#z&BIc~gcq!fm"
    "nfC*>1qC*OoFv~#El^<983*<oTabS&{3CCqUak9J$9uiV|8G>rv}n>+MRU8Du!Klf5$i}LTpPTrBQUJ-V3QpX?H{lMiGx_bLA10x"
    "WZsEPd$u$8ntvnftURx2Z{5rFbl&FWeuqKk#6B6}G379mWyEO7BiW@8WZ|;7GDM1Km0=Jk>w#mv0B%wmvhQ`sz5}V6*#xnEit8bq"
    "m7i1v>dV`&^{!AnyhTp*$**gbw3bRiC1Nr}j=hx0L_B^FG5NsDq9N|91NZF+{CzsG_jC9Y_9q?4PVzTtOyAR4%uMzKH%V|(G*Az>"
    "eC*gLk7vcukw1&%ca}L?g@jEl;nGQVvI85rg17lWl?;dIFNbRZbL<W5cLR8sK+2Md<P<3UW3(gFm0in?5(+8ysK;ArTt?)*USGR9"
    "XV1WAvba=>O<qj$qS7M9mC;N5I)$I);J>2)Y&!5gN62e=08b3qrVV)6a;WhRz<s9^o=&F4nOJrt*G(v;NK_ZG9_v~rf5o=DPv#s!"
    ")=zEz#NrFVN<vBK2l@`{8~O_C3;K-yL7!lKM1P|XC=u3sSns4Ie)Ivp{tx^#g8!ZcSjh`2W-P@2Fo^slT!suKNn|Fi$qZzlb2hS4"
    "$}XClwij|WDtu&+)jv7G@iWi<Lwfda(zBbMTzu|C>51Q<*XSjBfu5nK=rMYT9-w>ZF1n3wp_}N2v~I#@ci}tF;itbLIb>{c`l~B="
    "7$voVIfl_s^ga{MSqO*Zd)1%xt(+_7@haDTNm5dFI8rd=<oQ!Sz4)%bLvNFx{t0>{J^O8V-s|WJx`fW7v*<5$3Y|d5&{1?mTF1~y"
    "`05quK4<ZCM*(1ylkfu^5A`GvaQtA3a^b>EdAxeJ{(}8wpJ@f1o8-Ql9TF1`6Na23NO}LC8{hr==nlN|;`3ib=iup2!V@1x2hd)$"
    "3vEYR&?dAIt%tP%ZHCYHqT|w82n>0;3`G4Q$X$C$efpTbWy*1%`Kj`Ks%5$pc6J^y`8JfVG*CRjoIMV66b1|i|IZ4;t7HtK4eo#q"
    "uECRCfcN?|y#GhgK?%V&c>eWh4O)qop`~astR?W#YWV6N=~l?k$N}n0A7EZ?WCdwX3o?(Ha4wNo%PXiNwMA`Sy7=e5T=afI!mR9("
    "80=xdkx>+<p!gs~!dnSNiYJLNa06YH{OF8iheK#T+70jeX27r-t$=4=h~}X=XqL3*!e=W0$$t0^@us2zkcT%x2JT7RD9=##G@HOT"
    "mfch=vdC?zb4bj!J=nU;ftDrKWsSsSk<>U+Y+=HYHX<_irxaW4L|eg=)`BILqD6pWHkyg1OKT<|S!}#-^bvTLFI1GNP~ppxzsLwW"
    "l3Bp^=L!g|<TfgI?MJI9rzPI<d_Br9YF~c)pG1<A$T$iX*(X_K3&g`($*YzCnuTZq{IeJ>N9&~1wU^=FAwY$!4*KLW4khzQ5dA@|"
    "*=R0==Vi4OdDJa+ooy5@Cw=FIU5eLtLHlyzU4|%09U<Q{h>*l|5n_(T;9aL6jzznOXm-FeZwA|JkfMAeVA}y-KOx;y{RQcvjwAr9"
    "zldGQaHt`(Xm@4_`<Q#cpOF<+23kziAG4k8IxF|l@X3{zb+2?dXAz%K%x6_O4E7N{&49`fGp5>c$5=gX!vBhu<33=10l)DTalphp"
    "p{|Sjr!%D6AY;h_!qHLGoq5Q7VC(X?1wmd~>1@$Y*W0G9lciUoyoZVnPq;9+^2Mx>WL6i=t4i9eY@XG=8&Re#@hd-|dK3749+;N}"
    "Fh~b8R?-?2$$WeObd@8iOlFejq#Qj!OEDjrZR|RZ6HdzJD-^2z7H)c1o0pE8JSOMK6WJiPZOg#PJs)R{Bq#dBoX4l-x(2-~>MCcc"
    "Z|wu>Fj!*lC2)DrQw?!DNrNoLyYW?EyN<^D!Ns}yDU@M)F&6Ajwl~*>A12(DZBp2(M`{}Do>>*Jk8x??wI-ldL_nFVb#C?@zshiP"
    "Oja07oHcW$k)qDi_u+z4sq@O9pTtgk52-7<5O2oE@g30T)+9fv1AJ;bc?T7|Cp}GrnE8wgyMt}S<>lQ3e_0>-JH>95k0w^%)%uEU"
    "d8f_p-+fjDPmgR+x=pS5?aNOoe>giN=Db^*L8r(3$wl3l2i|e9qZ^5fO4?8CTGa-X(MsC2843AxG1P{`@czHTEO8-)NCFuM+WaQb"
    "(>P$b4`~Fmkg;TEvZ35<ZY@7vSRlJ4FQ`mZU9iZdi?GUXm)FV1b)9E<{|_M*3Tw+KYW8dsJ+#gm*E?AwkxMvC>cJ{qr^?XbG4&1&"
    "o%Q0<4naJ4P8}nHKEPrp;<<P==<!qdHhzy~#EldrwMZ|r5Y)yu5=>jtb@Vf>z^n&#K9kMG9p(D*Wrb*2MfntkOtn<KTytGF!pgyJ"
    "gHx3I0?#M8YlXatY!Oqp@}9<vdcK?NuqW_MR!BsPh&Z&8vNL$QsO(bPz~Day3^8UHT7uf^1$u8BsMn?7M~Cnw{1|`18sZ~$-}(cm"
    "Jx#t6f7*yHq)%u8W-OD)G-B_toj5&zhF>U*maUNAR#Z@ZRG-vn^&_pu+fH=c;&#Sstlxm(J>kJod*ZIwnbz*}(Ax`}o{me(ITG7c"
    "ogH%==C-IHc~e7B;2j_u2H`QFTo>bwct5Du2lyja5)bgGnxs3KO%9RQ#FbW|6X+%C!gOISGDRUWigI_kQG9iwu&kiGy<(rTqS{g8"
    "pqpeFV>8h{(RpkxH^0b$tNHE}jx0^9^>1R|^T?z|8xP-2$_9z(UFu|IYMW|@z|aFV>;j72+(Ho5C8Wrx0{o%@Zf?Xf7V3h*CYSM3"
    "{2g18JfsY1PDYW9<QB1@(R2VkN_9+2<|GrzZfB#o=iD5=lh9PwLB2!btU96IthuTiXw}L#$ziYSEw2y$or2GYABidu*FRxv+Z979"
    "EgW$;@}I1c2*#|Xmh58c9;EEuq_&TtKV87sXE%6RU1{H=J01vlX5p21Cq9kuL9W#jf2erv$W(Hee1a(HNOw>z(}uap)MOukrY*)h"
    "2zr^fyr<%|axEbFtUGV@#`d`5Yqv>0g#&{^TNG+n%DYOzCWE^tOx(Y*|MjG#?2rgqR*=-0Ip_7GFT~CwKy?WxVjEJJw1&99L;PqD"
    "dXvU7$C<{gn!CxJ<Sz-i<P#NDRP`;^YUf&Bv$^k3(XFx1=)fnTiG_u-iW=Hh3;Lg#v+&@HH`yaGur3pK6f1XXEpE<B3~bAwX-&-J"
    "K5!Gmx(}Z{g73V9pZx?iUJiJ@!6z$1RUeDD;zyu98j{V#8hlO7EMuCoF<dl1TzD;8rP!vDYh?PG)+6i-x^D1}3smO2S0pL6WbMfI"
    "R>S8l|8YJkDSIR$3JeIo!L$D(F~oP-Xb%I^HE{MdpfVN%W1oelqKRlM8i|IX!DtW~2>%R`{)W_a;Pl(z_g*43Sgk$Y0{OWqc|_U+"
    "%leyn#Jcc3guL=d<!JR3?FY*ub}lYAz0L+)35_o5U%pks{Z7Ni99n<%cFvFx!0{b$e3IV#H%5+YQsO2I2DW|>RNfBYw(EeYiwI_*"
    "NoWi_{Q%Sxbw+Jb3)C3ZL$y&2R1H=Q>CWf2s5hDbYU>pIH}U|ML)Zg+Ef})$er7w1_?AMLyq5B`n&>84dDu5{UF_o(JS*&O)TN5m"
    "8_n(2VA|q6d*0*(31_s)ckrlxBu)4}SxG%Ja`w9!>W^I#Ul$eOa!?-&Kt0VeYN;7UEoC?vbQA2X121a~yzvo^AoIb$*3ueG0PD}i"
    "@&|-^^5)75>IqtJD_6T9XGhP7fT>~Y3;V>5slBsp%!oP58m98C?BawmixZP3N!vX!#mZ}Aw7dYU;(7s}y@Id5gP;2X9GQpAU=Mkq"
    "0FH&~*%!Fi38<E#q!T$x+@Z2qGs~GKY<@0`Zzyb$HC05ZCR@bm8e286JLy!{<AdMhP)(6tB@0!#(xh(BrBk16b$ggIBtiz6D|MGQ"
    "qr4^79I^lI3z<0ts%BAK8X~(kRG6-KC{&lV_!xc&tSdLEN=A?agoo<5irO-xfvN0eJ99Poib8+cU9d(Cbytm*-rahl-Djr@?$3NY"
    "gC9knE6K(6P6%lKa>#~76OJ7HkTWC(1Q|2-6h4_z&plY$i5B-lD&QKBd)wfi(!S>!d=TFN_AAbrG$+%@d7_p6{)d(s%5dylwgNB}"
    "UeEyFI-+Q-YHP7V+styhO_0N3movE>bI%T0U-)_H_=-*qJUbU0S$=t&lj}d{42h`+ZT_yC?|8aovf~*8wZp{VyF;Cy08y|WqWKzr"
    "hgHOnlm~B`Pc9NAtw5*KH#DBv%@k+PvAwvWyseN+79(Gxh){h~2WThi2UtJ1+vPOH{kiv;fL>wNQ76j}tM;<#^qvhSgs=Cwn3R+g"
    "Br>VjtVw2FPG<XphMF!uxnTyNG(5YwdtM(mgW4xn^)W`4au`_3bBu@$$xGs(u1_Yr$xGrwYtR|=9?j2;XTCBW*^lgGt_Uv^-Uu&b"
    "u8KCwB-L??!`ev8r`CS<FP+@o+j~dl=@IHtcuAS?Y7^^eJ0uMWn7e!Lz=uDJMC4qe4NMmBHRD?a&G?pqJ9Y$58Ul5EHeP|ZftI?C"
    "UxOZZAYq_qJChmYASgmlT9?kJPiY}$8bjHh><@M}SBlpPpM*r2x1y7hs!v%Q(S}<-uy(b-<)n14=xvv$Sm@<Kh03h2npn43`?rHH"
    "%zm>w_x+qA$(TW=Wm~D0l>v{aOZq}&Oor^V0b=74eugoz2Q<}452zSt38jT-Z+e{CGd-BcOda+WI~@3yUid25$jd5rDI2LHHG_26"
    "N@hF4p_@zFTz7ou1+5NmQX(k+Lyej(KK7nHNxQN2rJNzjs+(%weK7PNOiTP6NjoCqZio!t3k`UuJ+Lr8$Ye!81J{8HI213y2cUxJ"
    "NVGIjYe~D(2ec`J+12b2t|LEHcn&$ZjH<T9OYKX`^0rGH+qkv&9v_%H;$`&LSl8Os+H@UgHLugYA1`u-L}V)n|9}eeS*nZglB;}X"
    "{lx=Po!=tW#ARp^)WDf&3RLki5?2`lY-KPS3QT33bf4k|bPOsh28=a8$K1n($V%b^Dt;i-obAD_<BQ9Z<Uy*V7Ta}Wt<Ttpx{mV>"
    "54MjSQ+!T^IrW=#u08JMntWGtj^t-}*D0y@Zr<}<4%K`Cnge*I0sEQ^YYKccTl%}B;<?OQ@DAC4XSRj>{5OsxJ4rrznGR!`vF$;n"
    "<dR*KzgKp&h}9u$d;9V(jlDJn<`1t|^ijFUgz)xOBkM1Fc;;uk%hcf}$^F#SJ*{ua3^`?qpMR5l4a4sW;A2{dGZ)Aep^zcsA(DFF"
    "Nf1HeO^}8&KyuoYUZV-j2WCCnkL$xP75<jZR<u#AwWz2oZ{=oJ!)dAedEbDL)df#PdB=y<ztj<pZnu2w8R0h~K4tzVZ7)LX1c?){"
    "^`zNRLoS|)mjP=(1{v%v=7=k3-`b$zmyydvMvDT6KTaJX=I=qwKVbWFq5K#Ah44=1rx>qvRx30fy0w;bZJybyU8Z{E_uUcHF(M?o"
    "ZP_=~`R0>*)}2&rUCgDNR>sswQuibb**HZj7L~Gb1!G^RCGI43RVG1IT!;69j(-FUO9$GwENH6<QdM!K36P6l(~`_$#*UrL`fz8s"
    "p?p)JrmUCzn4*9RS-jPh)e~!_-CakGTT!o|JU;n7i<~VHRne|~NC)Ncy$kLhQoqR=Tal;fc%`3na7Z_$m3AhmKGYbo+cm~GPkIUJ"
    "i$J_V&9^7>fUl@%Je^5D((24<rV{&vox?TaD+x_x)8y95t*T8HL^s{?u1$A`M3)bqd-6=q*CMh~$%IO+8_execl7F&;pZ-V&k3s+"
    "d9awhzDxP*ld&KFHru#2-|JZ=Wie54O^0}&1et6+tcmdPO!&I^m%z@#zefQ3*1=POmF0u#X-_xO222cFk{iZzvYqn3m2EAi=pI^+"
    "ajfOO(<>?9dx2TettwY)(xOk-S@HYAKjf6vGpQ7CX5IPp++I{Mq8ffG{r?Mz-zUP)e@6^hS=^s40CsDH2SEKigOhM182~m4rz>a}"
    "bCa10m1PWnMW`v)Dr3~!G=J&8+jMc_J@R>L1BVpo6IHRIu3`V~36lqJDeySwtUlwZl(hW_b8c*4X`V)A941ZH!~z4T3%=G3D&utU"
    "v_tqV{s9WU4CyA_IGSI&r=T`-gXzqAbFa83{3oHL{G_74YK?_fr?S%6m2e*7(a!roz@V`C#RB5mBy8-kZDhjoNf&Y+C#ieG*-yfo"
    "&zDw^`bA<k>nU}%7vPOXUMwd*q%>&@-gKN0$YjIm4Y0-%#)VzSR^e3qJN_APmyU|h%17!X&2+t$%@hYa*A5=*ecggLggcjbAOEt!"
    "*{*}fjo2vM%y~Uw((MAJ-r35`(+s|rvfjW~-^0&*hTmu59kPa8krzinX6S&&L%zO;ZAlf#1Yby9dY`suyx1@7OD>ntTb5TbP&G=k"
    "NdM8Qvi)S2)t=AugoQ1OvaHm+@v^?ob50-s`Q5pUcN#O_%X*yLF*59C-G=|Y1D`#RcCy~W?_#jKqjWoLf^<LJ1yC{ZWG-Q7XG)os"
    "ObfOl*9{_Oi`-AO%3_?>#j1r}Q)ge#lm1-T)~K@;+cg{BzwctzrR=>c<2;;pw%;|4dNK7_4IRnql82>qBv;^__>|O<)DVBDF@}!h"
    "XOb7V<bKe?y_n}r2bSSBbN%=RV3GCmJW6l%22G^i!D@=_Hpi}R2ffb)I29NWm000k!;RgCPCL7A;``s5CCX@-zZWUW)6^?>0Nl9%"
    "aUf)ZBB0W$;0Dqh*Gy1m=kZ7E44P~xIZAA3J9-N;z)NNk+m>t19~1`2ODLzPR3MsKSpTs1bp7GgHn2_j%$RT0BHFGVU1Q_V?K3jj"
    "P7bB#W1l4tG%WFBk(qsmpC$0`6L%Y}A!qmiCyN5r+yb)le9)S&u?I;YOGy%G01?xU@nr3}TKocGs;r4(g33nITVKhhgX2;6GJfAe"
    "YZv=iQQ2btkeub<pP4{SzguU}`sP#GrU}%}xIg&YT;Mc^@l9aFmcS|NkdeS=zLLUp9I%;cke6GsPMm@-EVP$ZmVZ&aQ-x?k^%JZa"
    "hwiS=yuJr^jwoDubnS+ne$BJEbc;>1QfAdmUlD(bPsL94fZ74jdI8RS;A>?di#5l+@I<ILXQaQuT9r&B_ecS{m=<6@GrQS1t|7l#"
    "@RtWEJF9zXBdnI&{o@kly)d|N5$g&+H~+`~;xf-73dx=ZZfXNL!x?h159EpbU@tLl8iA#T;dzi1ZefN5k>=oKA4z@sl6I3$HB91`"
    "@Yb@;@>|Lw7OQlgHgS%NJPPHp5C56Yo&2XxFJ*i_!{lk9Qg$<(2N0`gGl=^>c$74?y<a+=p(eqk1{n+r>=P*pyxEDF&LlFk*hX9_"
    "zKd{7Hb}8R<))dZUt$yIv?|x$JUN+E%WPH+|I&PsVNy+;k}~fn?+5L?GkMZ$gK+|6Cw%>+bms&I{GlrDinn70D1%RAD(%ROWN&gO"
    "1+}8OdY3N3_D@B8>T_f!)}Oi`lXA*LWHW|SKZZ`3xSuETnF)9f*km_E$wN>ymLxB!2)t|oxk#))S8kziX$|HgQ<v3q*SQ<KM%F{#"
    "Qn^sQMZ3~!fPKzvlHCMhR#r)wA2f6`QYP0-`!1$Ei?wJ4aQ!);_9vi`XfW!7x}grJ6>5SSpafJK)j@SpQ`8X+Li5oP`0tg$D{*o1"
    "4^cCt*-rfba$Y#S&E;ukhegX;8S{WU#8e)zU_oFC6`_81#iQ|TybHL2f<#07+#n_CA=(v`Ok3^)e@XVM87sR<;ml`lGt)OFbz{&r"
    "PbJp&NLr8K<LB_b4-!vP13wDE<-i{oKn)5dGf5~V49othDfFz)X=Zl{!Ya+Aeag9kP^p%dfaf;sxOT_G!7dx|S^Ngu0b?6XE(2TJ"
    "NNWOb{=f3BtTMhLgIRS$-SL7977E$BG~}^nkhQ1dJ@`5HAw9@l@~2M-{MxyW)aSX(_cq*&H7L+nfkgFL8JJEh$aQ1zBB(w0fl-$s"
    "<H*1FK4(?)GiN$XhO=-fi%R^*G=r}P#O{EyDA?%#^2xKx4(aES|4vnD4Lxc@Rxo6QKjGW5-#%}X)yYBA*)Gx3(w`v`J010K8{GF_"
    "jov?To=BZRo-=hsU5)2&0)a^v!sx%(f3N>u|GoZu{rCFs_228i*MG17UjM!Rd;Ryy<VErCue7^9oN?EOPj`0BplHpfUDHnK8g5@n"
    "xuM9gpD*4}G~9Tz-AQ~8f00hA)g*(+M)I8a(hl?pW$>R_sduh2Mxl~=4%$>Fzfz+JOm{z#c#5Sb9x9!;+lY_ioA?8^Ac3SJ=}DH6"
    "+r*yMmu8OpGk+2Xmmv;AmqDG}QPijDD!3<4BBk7VRSs9ewQwWc8h68k@Hjjduf+%O72_mQY0{3&B4>!4mZ!7mC)$9y&9rA({HIpN"
    "C{j;WnQmJ#O^dlpCvHshRFTGcs?>Kr&crM6ZhQ_u#hAE|BBU`HM-GrLB$5uHw`ml!lZjzpvm3cTg&}=pWRAk%Q*LJS>xRgPmUe{="
    "dv%7$m@3`RCq~9+Y(+vz4KjeNCyz-k+KTR_F3fnwirv7r;>z%q1rGn2m0e`$lcx|J(%eZDB2DcX=Geu^Xe>=r3{Ex2t{}c7mUJL<"
    "jni#&=@;6FxyN*3-MDw$Q{Gb6U;c04NQn%MF)}Puor-i%HKP|P%^s%QGAQoRr})$p@F{0fm^36~$ZqmC$w&Lri!_{B#pGwNveUWV"
    "{3PLlte>KnipPIqnNN2p(o9mB&wXX&Q|8&Wz40E=MR+qlhHv4&u?F%~Jn2rBkQ>CB)}kvY&vankGeg({oWOHJKG_O+d*w=XSM8tc"
    "p~^F~Mpk($Qo4cDbUUATi`oEbVsaJUgU>^R6R<`R(g>`vN3uq5dV%I+Rxm;Ad3G$<i61DOl{HXQR~@x@sC#Jrr#itIN4UwS9FuQ@"
    "GwlE7OJ$7&$r`4ru?Zi+H}HF`BDqO9>5Rt(h>Z$#4&>YV%nhbBYt232F7jW6I&w>8p!$ZUu;n`2Y0fhI`z!UXr$wrppi-=1*wHbM"
    "4O6~tA>H{n5>Lm=@pgO~-^X8}hUbG!)t{^-4~ZLXLbp<DW&p#m)7kQzEAK8;mi;B4uDqsRrj50t_RU-i`^xd}FGV^gl7hoAU8YK@"
    "ewCs68SZ=>fXCw5cr|#HST_)HB85nOGJ<R;Z%F{{Opj9^W(MQLZfDza<@rj&B$=h+qq2lWm@d)kx%~jQOMYz&DDa<H8F`g$nz~^)"
    "`=7!^Oecp7ReTO!gZJT!_&KIf|B6EWGek!S?M2VhU}gd1%N}C;akcpt!g5)Dg|(`SMGIXq>--L1-OA(+4EK&x;y<ynuYdj-oPcU1"
    ";TS045btijfS*ZGUYIl>qsUI_7K1MI1odNPGS2KywgVRj6>zf5TJeuE8tn1H>XLmKx4M4i!fup((e}^cNPR0n+MDdcq?2fdY*kCD"
    "9bJsIL!2l43qQo)uq_D#jysU7lj1|1@UUe10kNCHmf;+EN1?3jkbH#ln0mC<!)lA&T^A1@tI$m)wl*v^Plf-)N@0iTd6gl~#W}Tz"
    "G_$v2^%yFh9oh)_>bkL(my!74X~NM`bP|0*D={aS>g*5pD7S&XB;=9bQao1;)g0GrY^OT;dkzkKT)14-^ZjN%`ZGAv*AGXtvt7B<"
    "WUTm98EYC|3f$_H#H}nz2&qc?kX7U!aik6DCgAI$MP@?A^5gRetz|Fe=ajA%&br%HckNrdP4%lCcDqd9=9d;FCH;AunDY|1RI`H-"
    "Y3|$YDBX-|KyuQEB$QMq{UG-~A|A9QutZm85@XNqVtaB8`EJ5FSzASal}gi4Ki8&?Q&O%sffI|gs9vEzcPT09PepucrkK{hGU8aK"
    "sy<fATl?|l<Z}=m$UJh1=z*K8p&Dioqh!}Xv^V7Y2~TCS6lYW;HGY;CZKGVidtVIQ6BE=_m@7^`|JizyS+sac=l%oDvasPU&gN!!"
    "gzuN`omY}Ppa=Uv#J_;d)ejU%9CMNB!sh34@lnEBSxdzl)eucp%Q(9-u1|d%6bLK7xubkr_IKd?EbCIF@ip@sA5GRtnX8GF?&B0A"
    "-*Bt*dQi7_@ptS@N|27AZ6A|hI*h)fZ5WQ-%`V`!@^-S*a)s)?#cusMTbZk)-{5eM_&Gf~9~F`ODIL$G(v9Zxo2JQU)2)w&+ZjBi"
    ">E}?0o#GHVl_8gjlPIG=lWd3j_&0U{joVlHE5^;~b<iSm_7;1a^A!%s9w}z4tLkEG>NzL)Tn)P)M|*momW~LZKeJ5d8Goc(-!nMx"
    "NC7o3op`hW%h>`pPl%)fkPj+Cz3dJuYaPA>KNv>3kz>S{E~EvRznMF%1wTR<Dz{Y4)Wloma=hUAJ@kBR^KQc>B%jfrSShzWn(kM7"
    "C!KY8l{|T7I4xkfA0XxCE5pr+;{8|m;Cs*DH~v8s?B@ZtstSk}<D1xxbRiE&3u?=}V=TC?d|lZ^MKOzO`jPhbx%@)Dmmyt+zeFVO"
    "(C;tvX}PD#6R3u>n^#laLUur!KsDSBXFB;b8_ht|&=li&$C+rp^p{@5bDK%X8*<z%sF(>5Gc#!~W;yG{`^!!#I$G4S?CY@1b4I=m"
    "<@fiBzak=ehJJrNHM@=BhS@EH$EAA`_n_@)6Iv(T&S$z|Vkqj5dZ13IHEM$Dp_-^NibG{lDOloP9H|Un>wrc8)@w))5p)0-2kx?y"
    "9%BNzzxg`yZmJ{NK{m%+TIOzAs924nBdbd1X78cjUw6!Isx;k@A>Pa<-e$K7EroY^rt$gvp>C)hYKH2fYN$LafeN8e<d1S8XJm`?"
    "NCQiU?BMhK@ZI)+`!>o0Y{rfpCbQ`_#*TZ%7m&xQ3TYQu?{PZoeJJ0xGP_!+78uS1T|>XWQs0s&-ifglFo>sr7ob_-Gh@*(ut9ft"
    "w&tilst)geNx%?-awB(S4+xY<Kn$XYMRH^bI3mGHgVAopLiN0c+mSrfnJL4b=2i%{3P-iQ&eP_-(@`%~$eyT5wTJe5vCDwuGWz|M"
    "u`N>L=mGxH5;Z`zP(@S*MZwdCfHl038*)Mp$Pu|9PZW%b0nV;q!^_AHx5Kw^W6-^K=|jek+s<#6xhM-*@cM5y{?2v1ZUyBoQmo>N"
    ")}JPQGoCrSihh5IC$h!+PfsLcG1+9HagKRZa%8jt-)e{w;9ai@@leV5chH)`cZQ<5@VifuBd!A#UkeJwo!+Fom~*TvzgO5O_fpwu"
    "F6wLAdOOE@P75d>@uGBm!k!+X3+fv0k9mN8f2G8_h$;PjiCZ97t&?sQT@F#R1lCgcXf>eS4&HbUe*Yhc>`*{34pfRQ)c3oj5v9xl"
    "W*NJalL=F0y%qaZqcr#Qyls+WNsotqb3&IEEmtAD(Z@c+78Ej`|NV&m#QGquMB}+RLuMBLc`Mx;oCx3h2vtYCH&{Feqyzrq35>Eh"
    "u$2~|85e*$d53e6x?~CYOlr|Hv>Nk?+00Ji=JD5rI61GhQxDe+&|{l&4h>zmc$En_8CEMwS+P<hS+6!TS|9xSMMR>-zrWHmEKlQ2"
    "QTZhH8)M{)Ev38LCqcd22Jih7Q0yM06lqW9lPkoU)&}OQWV$mSn1QS>_l!Hj9~1tT#VMXB_p9G)dh178TiGW#*YW7?yE<rOxL0)b"
    "_%`)Vcdj<}-MZ<wL?nUu_m@F?82)C7*fBAjUJyH2gYkGg8?VGW@Cm5aZ!ilgy#Q#bE@TEdMBYLq)ROM`2x3MuZ<zY*1GWq2z+dIp"
    "3rl4Oz!rT}z7~$!n))wR*lwode%GCz{c`usyE$Ta^r{N2>sD%iW9ajReU4R@ZX+v$e}9R)9fp(fZQ)(-4?1u%c+48S8}!pnP#uKW"
    "k|59>O~_zixPOsP#FJL1<LOyy#WZBLGj{ACHi;d=IrAs@F+ww019@M?0cEKAmc?OhqP~}PGrLQU$6fn+zV{mt>=Qnq`1o>#Yi()S"
    "uAg#7uAKuOnNG`A#lOEq6yjYg-2lZXJS7zhOsq)&i6ITi0J4xA1v@y=a&#c5LBhl`bC@qoUG^MXfxFA~=kp6h_FVQxZmVpidZk{b"
    "S*&|wIof81y{mI^ce(dI|JotdBbP^OD~zub)28WwjWh4=cyD%BNeuq|WjNz+x;e48@#e%;l26?LG?dtZJ}*yNkuhWwxkco(5baDi"
    "({Hpavk<gL7dDX{$a(PB_+`Rm*?jp$MLyMW^-RqcotM=|o8k^OE^|B{_(TTI%Rj$Jfie}UeP}YWN3#ic*Rfa3Px`y#-(RMFuSu(y"
    "F#g>rQQvlj+%z7~0~K`;Uxf^%B!0%7kaK{j44p_H(~`_aCNI06ZNho-MED_i%6lq!)n#>}rnNrKdZ*nUrxEUcJ~U7rmRNL6Y<#U("
    "t^5bJpVM#u>{sSU{sb2`<l8sK^;%kQr2P8<xc(PVCKR-Y7BrS8=-+6_V{PyVyaJ!YKX5+MiR^{U)tCN5hcUtIKkPm3BVSOqOFmFJ"
    "SM92`w47&i!QrXv8?UMX&SA3RHgV(XPU`4C`thntms8&(aR&YVGQZDxo5Xul82fbT&XsY%S;oK`hbBVJp9{Qr8~o0Fs4uy2JRXiu"
    "VOKJcd?h1k1S4Z97r;*xipYyASE@&7S*rlMV$KzEozHzVG^t3Bax)V8bgVjN=h`+mQX@Huet(Jee82JDm<`fRD=GKJj7GzO4faQU"
    "QE$`>R&V%t2w<84X!Zgt_=0kQji%s-xERDxA^MQ6WM)ETw-PqXmMe(*tfqivtZiwhVje5~hJ`FItc&%oW6?nvy>ZR=>#31EM8Cft"
    "7?t2HiQQk5n3%{b#dR4zz6Rg92O8!T_!_|)Q1SVUe=~j$PQ-ahZ*rLwrMqc7gV_u0aqbOYR`x`GUTJS}NvpPcZ#&5;)Z>w_ciwN2"
    "#Y=s!y104Wej{cd-yixeH4=jV%rg9C2Htqflone;#dm^S;0t*m0%9W`6jNJ>{^@ulK94_OXUJtk$PuEY&FE<w#hhW<uznoJ3qoGm"
    "1bL9sN?k$oL8rIgW#{T#-eZjK`yd>#J(^U!UjJz4C!=St>UTcv4NHHfb7wgBX6T(b8UJENkaYev1~AkCp3(y<%{*W!7w~&*O^T9s"
    "P$Qp`ymT0SPU|rDm_BR}yb&LGjjX!-x?;9!wS}E7(K6n)nBxc6-d-MgK8KDde75wqYK5BJ@3m*L&*r5!{w*Zt=Xl*9E9aK}_D4~v"
    "10<dg=>t4>33$^D{1u|REa^kGk}sqrol9A!7u1xcY&|ZF4-sm}R>>oj3bnsxrEZp$&d%8>(QScu$AE76ixk~o_GOLDEf(}WJgvnx"
    "i#utNxZ&Sl?#cDUaKl}UaW7XqH9i0k%$NSs+Fkqw7<&Y%56WW?FqUvSh+c(UwSw_uceBm8+`LNA$%@P8KwVT@glf0wmsva5yEs2^"
    "@8;tf_$hzKq7%x7)F{<FytiiZqYW-s(jtk(zrPG8k;_Xrku{Qb+xkm4#4QJJIswY>1JpwwQj#=-8o!-9BhJ7Z=SesDESGLa&cj{g"
    "rtocr=CTp;%ZiFBg@sI8P0w0;*`0QjyD7aM=f0U2MP81s_W#)X>L{tM?CW>^-uJ57y=eiO#v8ZB-Q9x)f)m``-66OK_u%fq-QC^Y"
    "?K}0VT4@M2zxDk=y)`pT!pvgloPGA*=iYu*s&@7JO=|SqJR!;2*B4?VNrHa-iTd^>`?*^M^A3>xJ38(6HTIdOpx!tWt^&HT1YgI&"
    "<PWlh2-=XI1LyUWP2+V$Az4Co0hTnk7Itpz`oR6HR}sI$fimIPBso$UnR@4%RkTFqHVp=Mo<8cvvK^;lBe|#j_!IHQo15l-&i>pq"
    "-+pr!)c!G~taqUD7W1tn=}-ZvTst%tZ9?}^0$d9(#Edis-glrO>^?ioABoHkg%5Cb2M4*@e|qq+(4i^)GN#D&SFu7>#x@?@(|5{W"
    "n|Z8vs{NcCZ~rEf{pR<W*mhi-9X}(!3bb;C`K*NhwgLXm9>~X+0Ud)xmIIvGaI_nGuL@p|!^kS~8w~)3_Y_s+c{R^CV6Ey>(;a)4"
    "_U{wCG&FBmx=gwA)GoQVM)#J*2X&u!<<S2^PwYQsC?ell=xWZfcrXnTqcG^Z+~6rIf%9*VhN9VMEA*NKcU%`wg+9wbhJh>YKn=En"
    "b%GviA^%Y!#!1U5r}VBL+;e#+@?RU2HPMRX<I`QsR;tkP^0Vt6=-~d>-lZE)$3zl<e*CeWj7FUIq;q^LRuS_I?ho_*mVF?3%|dG+"
    "@!o*E5{&cWhIlOAi#aJwMw9!b4BbwPLSFof|1OHls%o6BEGw*You9Z)_1Ng$!hd(rix8E(PFj|ARDM;aP0h<KFAP{Y>-6sQ&!Z#p"
    "LO=dQf75fs2}!t_-)--Dt_j}09iSP5=0N^B1{v6jQ$Ygm1&Z<nD$;|TA-U)(nw_0t!+0%GPBvAm^-PwRR_4;!Evx4+pSJN5#GeqF"
    "Go{EdG{^qJYb*X%-?ww7(brczKNlT|3;OXV`n%vG&PF1>vn;>kEm4i2HhqET^U)Si$Csci+0Ae1J%Zgyb+U~3&;it$&0$q|QsE1Z"
    "rLF$lSZ>|y9OCxIqqt9jcn^X{hNencAj5$iV~fnHl(b>lt}n-JSvw=zn>v5i%|Q`)_7m~O8@qFfZ~pvrTBuQ8$orLHI=6w@Jjwj#"
    "vPa-sa^seG0e*;ckg-6vPQaEWtR=4~YRYj+8fz@eot#{cxF_%y{#%1eCrXeaEPc`(9z|YN(i&~;est3IEnbmth`XWv_;cN{skeV8"
    "(<$>^7csw;X}k8X`D}+@?}iz76n@_|NM|24cW?&<!3~Ut876UAn8`k597#v-(j9C+m$H+}VU)L?cfRO0%<G|F#o+Cs`@&je9-gmc"
    "+4pt4JFgw@vza(N@muZZJa0aElj2+Rn?j<#C&YkSc|iXq048Ms4J~E9QDG?b+dlC232-Gm8eawvGnM#(_LpWpoC-hrhq|M$vD|QK"
    "<2uHppwFRrVF}JAIhFcE__G4JD+D#j*?s(!EIUiS`FZ;;`;8Qv<0@vJwpTYdM(xav(HJxXQv7D~n*?40+Y^Bkt_BWrI!v#ZI2ox4"
    "F7i6bKnKxBv?jaEnsYC4M9h^_)LI=`+FDaOhq|_RPwG|O*DGLT{DYzCQ*KG`lp}RvOT|a^a(CV_=GB@}*MHVF^?9^SYV<ddMd*L*"
    "w^`fX2k{<M-+(z0-~8$J@-VFjp?}aB<b;dh;rJ#lPIizAl&}NrUw%X6S2y%)mK@HZZeu;K`RYMk6IDo=BUAglL1hos?cZ(fG|PdH"
    "A1`P>{=|N-xGmA!-=G?C4m8SqQ+hY8z1Bi&pw-eUYo)b9T5c_imPSjag=j&Vzvc%|ApANt{PoK4J7>cGZwRD;N2m+r7$=&DwdILq"
    "Dt))*g|qN5e7gpXOzfGqL(Z(Fo7cb6xBb$e;p(IAbVPiob*{+otgzjhZ5;WY-f3ttWRwHo@Si%qKcq75fG0zCe2NpnG@b-GJ{=uG"
    "pVJ25!Fuzw;+424Z>o4kcS|xScb6J&7SG~73F4g$ZWr1n<*N+Ka_J?q*GSRYe?*zpKa=sVBj43!KM9UF3y#?2+yB${*IvNyd1LPG"
    "Da>x$JG_En4rB%=T?Ms(M6ej0KnxV88$O6rk!d73q~o!GY`&0coxa^t-nqG34X-TzjpJucS~p$iT(?SlH_*_}dE!2$xBYe7-;MYt"
    "#wdSg(;b({w4V$VCo9a0a*%J@0ApsM?dTSA$N2%vPV7&*kyoTYP0s|^L}s}_bupG%JGtC<FXMA2z%@~|uz$nL6#bcZxJ8V+&#~{}"
    "`8eL8U_X<vC(LZ7Ln{N7r~|d=3e}hjnrZu{VhY);G~if;U*Wvab&U3)9&9@s&BuscGOup26n4^G2YEd9SrBLmy_||=M?dWo+Z{*$"
    ">6GYBKsua2)Emp=nGV#p!^jK_D+=tYjaq@XnTS@R<LDJi2rg|nJ`KKqG;xKr{5#9XD~aW@rryVr*?FT|5$~!29TUCRe(v)w&Uf5J"
    "@#dN14INJ$GducYKmCf@zq$d&BrrjWfD7#m)!KtJ(4rCe1#U&0=?Qv>xr;?|zdpiR(zTk`&-j_3=sy`0^CwYa-ix+6D&ZRAt;Ip+"
    "M#KKC1DPG~?y2DLoc+u<_V0u|LvT{4%pklE`;u0mq>ZT;yUy<M^zxEomP<}c+<yIh*RRj7&#%v~&#%v~&#%v~&#%v~&#%v~&#%v~"
    "&#%v~&#%v~&#%v~&#%v~&#%v~&#%w_?;k&l{qc?C@rm|$J036d@iZR~c--M}gU8k40*|xB$zruwEQUq5D2udk3$qXlwrG|Q#yjJU"
    "@yd8^JT)E}_l?`e4daS&!8l_aHx3(njUC2jW392wSYXUBCK@A+{zf;Wwb9V1W|T7W8tIKhhKGTTNBTK^r~Z#VPVc7I)r;yWb!Yv7"
    "+OOuR-s*pgg2svBP9%yGfMQ=X6f=!U#$U!jqr1@tP*gWc8~Kb3fWp%t#$)}wzDr-KPtbel_4HzTD&19oqz<YDs;{c0!qxu<h4><h"
    "tHwp+ETA}I>^F8ATa0zaa${i(6pf4;Mj0c&k;zDGcp1!iqF>N=>&x|tdM~|!UP4c;yXjBVVYNv0SG84k<)QA#A4B2#RVZFWqPXcm"
    "angZeE1*~bC}tUxjZwxRqleMf_|y2^C~Fh|6iEzkgBwrvOZr}Yg+5vDtvAw3>FIP2{kb}-{!xQeU6oULse5v(93#IDh1WNu_-MS3"
    "1H~od9H2M~D0Tsg^?+hgB#NF!JEO5t(<o;YG%_1W4PQeV&-KgtetnfbRqv}e*30M_bT9p-I-!=SA*zAOt$fr&xm}Kvjb(26qbO`R"
    "VxmAMink_;XU1dWfpOQkWn42+oB|XF94J--irK~#V~jDx=w-Awni#c=3PvF#+(>Tt8OnI6U)2xlYxHS)f4!+*PS33S>aW!)wL%S7"
    "jZ{A6ub#-Aa)N9s^Ga`dPkb#3k55oUR3k1FuZ@=`iigHMKylr;9EoDLvCY^3C>9%YjH$+0K+)UiU^F%U02D=xtVRkWo?#fT_3Qc}"
    "eVsl-AE>v`E9&8TJpG+It5&POR1;ND1*+$AkDM%9$O6(=-WS`%1mPP83hy{jxPJi!2NWb0iYL)foCg%gjDrpotBik)xyCd=F%(dA"
    "G@2WAj7mmPBb$-Z2sA9l8~vt!RNtV_(ue4+^vZg6JxKqkE~xctjB25ZsQBuY+%Koe*0PZFmk$8Nc+pCf7GFZ)83&5!%!nJsa|eps"
    "4iu+N6nl(+jg7`?V~H`(_}ds~3^V!~osAYoUE?>SxRKLHZ3G!k#(Vv?eq7(I&((+PZS|^pE<J%x^vi0KnxI;%5-L=^lZWI?*-jRb"
    "0rHXf7f`emB}8iBExu+-#f3tdC_dG_Coy#IH0a(T(7o-(CS#4U)R=EfH^v*ojebTKqoq;LsA7~bav5oi1cs~eQNO33(zogh^uP2D"
    "`tN#PJyhrV4Yf^8QSDV3l}u^sn4BX!%HlFeJ`vjiMGH|(Bo{8?J%7gkm%10XdJizVf_gVF)jJQUcZlI`AmgEaM&F??*2m~w^gr~1"
    "dQx52Z>ybZhU%g!sxU>>DY-y)m8E4u`AqBtUNjd)L}H<fXZ!}g&L8uySBx)Dso07Um+p-+b<d_4cHPTpghtc7Ws&L~W_pl)YL4ou"
    "s;YEKsS9$6>?O;~Q2A2q786A?QAi{dMBL%0`B8qBKj8u5zpC-Mo{C~d)U3Vfn6)RP&Ds@?Sv%So42of!wKa|Mpcq+9#SowvSM+_L"
    "7*q5<`k$umdFs#95mUWusVvG_U6ZS1fBBnCCf|yEVltp8AcCNuF7bVQ3*W|%@mD;p=qG-}5k^g^yPus>bD~YDW=3t8Qnp!}GIG`)"
    "cFfx5dIdd;?x(*o6=NvqUM^7YJ92{@Du0)$r6v!Fslbc;BA$53Px6g?F`v&@@WUL7;$o%9C%@lI#hg;H`5iH(?EH>7rGgD-m{NCQ"
    "OsSlDd>!c*Vb+dT%~T;30J^swJV-s6Npg8i%z#OoU-*e9{2*V-C-cAf7(NehIEzN&wiqrOs_#+0m@dS|?~BoV?H1to@@V|FyK|eb"
    "&1>@8=FT7LXZ7tSzdP%-^a6SkUFtX0zc8iRsZua&-^c@UifkrxNUJ<6=8ATrAfR~2ck$VLFz?LU^Im)^Kf;5>AQ3Dt%hSru_#VxO"
    "V8)#o%-A2xh1i*4_fq8@UdjiU@eI7wK5&GSz}Gf3eXY%%?^knG5A~Z$qZmx7xw1Xzo|n8T7K_fJsPGr}ff18=SKfeE<JEaHJ{tIu"
    "S}YP3Wm;8OpJV)H{a$87>33}9o9j@%K1L@~zbk`&XE(w?zpbWzAJNzAGxb5>LL!)P5**=RRYzr0uE6gVFr~`MVDKPoL~qdUK=FWY"
    "hF)sPEAYHL8~m#(9{@OVi2Y)a?50-g;TB(~+Ad!+Z9nI1?b9}9R*KzIHqA(9Bs4YS0cgg*`a*q_-qBRPL^{*2f_{$!7g89!)MIex"
    "BY@v2<!eyyA)>NKBpw5bk-Q-<#8dKk+?OZf`FSVcM?rB*td%>Jzp>S_*Qt<e36C!+c-(I4?q@w=+|D+c>1<!XwB4_-bfk<DdKyPh"
    "%~st&`BH*@ACZ3pGqOu5kAh;<5n<vr-ww>K%d>NTj`=h8lu@1x`fDdIBHoA#66?*4%+~tO9&V*QGx~l{=8K(NBYemNV}!$p)Q|Kb"
    "@eLQ_gML>(5jm%-=sEO2{R24LRp8GXs2s`-dTP1sAxla>c}*;UDV0r7ae$8l6q&g*zt4`d-E1Gb#0*}FujF}!CZEaV`ch-G^_KGn"
    "w`5)g{89&fohytxXGC}CF{@D?s*%N!mTU~)>tJ|&Q^B3|duo^ZTXj^WVNSi4yX9C}8#Lp!*a8YyQh17Ud^-P=XW=@(%r>#vYyz9Y"
    "R<dg>jE@JNzYs5F4jpo*HMdJ9_uXEu{%L~ChJJejKl2%G^anrH%Jfqujoe1sNLP3gT;V)@gsB=iz@gi#F-+Bi{OzJH%YS5NSy;Ns"
    "GoXBRMKYMR%XtT$hg<o1wv-KJZCNAMl=T551Xynor^OYSUO!`8x7K%Q?H=si&;L+xNaBTIaXXQyN%bX<9zALFiKgM%%)F!<uk>q<"
    ")YlKPYiT{L?xsIBxzSZs0B`$F?vvwX9hnN;)CSQ5T!<2T`A}XKn0<x)!+NqBEI-S{!dYq76}l@MKgDN@Wm4%YjNR7qE{)w2c~A0x"
    "6I?g3N2+X@zeYE{<ftZtZrC;n?aWO=IdhYc*s)2l`NF08IK8W08{Dl;{jRGmYP@O=sn1W{m1|`mSqd`WB~b8sA}RR6`Os5g{0Upb"
    "da?2>jJcYZ+dWt=Hh{fk!+2FuSFTaDjW$-~;_1HEE4TlYU~A$XVQ(_s&SQM@#Erez8Q|FKM5(xa;-1#GIkHA|NKEk|_nmWeRaRvM"
    "cROFUk-4Oh`@~RDO1O$cP>mAMQwP{cR)r;DALx0yi*BPw=qs9){ms&WQ+y@zsH^&IOI_y%Zn{@vzokJkbVkax8HeO<R^mt5VONfr"
    "?6A$Mllm5zRm1ewkYBSx3b*Os67aXbgG;B7n5M}_GQE5QUDZ|O6d(9H-j=85kJ)0@jAZ~62kBfog!ZHZ=p1^5=3v`c2i{0bm#Ot&"
    "OE;%lt`|MLd{YD#4Vj(1U3!#raM6apeap;^J2lx@Ue&}AbLP&`he8goq=$o!zf#B5V$}!IMrwuBK{*lFkrHy>a?x6(2lZP3^EN&|"
    "%SN-Z%$=R0(`j2;p5~@GX&Ks;?xVS3Zf)WhL^0)Ol(ABm!tS}e^>|0)?@y8>O@^$g3pOdAukM#OZ8ttq@|b-UwY#+|xtpOG_Z;;Y"
    "uD8*D)3fRRP>&PpAJtD)2UmsEA;3{rrhpW_6kK|0ahJ~oFXh4a0mHMiS9CS)L<`YCis%#aig?mebTQ2WEP2MW$#d$0QQE1v>phRs"
    "zS9Fe5*<yEC}YLkOG*r_9^Tx}^Vs<>g6FnfTg1jNE}q*rhGmR=X8yBnZy%X1cac6C97zp5x1K=P^mA$@B#zoDlalI$oDO}JR=yCc"
    "L>rM7oZ(FHQLcPD>%da68+0nIM&r}_WE+`7Cc(e<6F1t0`mzU%i>A<96)Z2DlDoNi9r7CyJSg$ARPn+K7C2naqi)>}Q3>$Fe{6W{"
    "b9ae3cgID`P8E&9ke!kn{ti!K_qjbG#}?6(LmIzf&Z}lBpYl{!K|R_7&xzbFdICRQ@qc)2?!$Mpjw}VcK!-y$2>q7~CACQ*l7kc_"
    "EyxCvnjWVs*+pJKCe*7~+@0&WwfAb`-#Y%@Bn#5i%2v4W+Dh(?mUR2t&iZs>MQ3_ChYm((NJVhEKKcuFSj`8&UO^>MFXg{-2&8d8"
    "$Q<KEdEq3s^LF5*PP2Y2BfAPXazRJUC3Q(k@&RAKhwy3q5f>tBNe!BZ)#Jy-1hv=b;&j0EqURaEN5R#S)J;<*+t|XrD);*Hd5`Ey"
    "_~tW8cnFj*dJc^4*`q6=ZU1R^iMEY;QL`d9p(5i{Q<VqY)n%Bxtz;I+<7-7*V8{*d9!2;oHj|YEeoUi9=rb~nlp%`j!Xt1)Tn?AV"
    "&GBOFMgAc@=}@RjPdP;QwuZa-c%1WD9e6j<^02m9`WL8Kp?(A3ZgDxR*tz^bWG=VwK<y5zgTrA(WGI^!UIZ;%qL0<PKoZQShd`b^"
    "4;nH={h=~If;u86$XYT~-T)=64(@6<WWOZ*D0EhQwv#rZPIM`$OfXr3>)}xR6dgia(SGzA6~hN`CsK`eWY_ruc|%`lP2k$tbCX|%"
    "_-&JRPIoZp#S&pP^R)dul51aZ?t`OwMH>>^`G9TPbKX308l!iD{E^30!?S9+8mMZ()Y8;GIZ9TMf$}``Rv971T5#wdd_Akh7@JA+"
    "(<`Jq2_{<rha29GdZAJ%6$(XJP*b!I6~#~SL2`$d<H53yp2vE|rHbbVKbhcgvUM5q<$YbYb^VxI#Q)xf&W*7v`NQP9eY<WuBe0!x"
    "EY~OK-N2s|&_i{qUsP*A*XyW^W=+OJj!G!6h{>XYFvNODP#%0Os|HFqk!GZaNCT+IM4TC)M%_?qbWdBQjn;-}Gqh7$2pWb$@NImL"
    "WMdDxzq(}9bH3!>-*;K?#-#Bxw9H$v{I__NPn~al&_sI<vF%IV>9_QwkZot^1N0_(DM(W;;NN$s$*QF)puAvmEs!l`Mwr0ML?aO_"
    "j___gDL=$oGB>serq)H$8aOf;r^owIBjk)WXl=DTT0$*AOR1I8`e_%mN=U<3urnRcCW!R<VCz}eTHfsf2PO_l_b_)%_xt86+;0R^"
    "?572_BKL4U4%fKLWJ+hfCiIt0O(Oa$wfZ3UK)S66p7Ep@E((ix;210Nk8B1w-Yc{-^`!GiPI45w>jN5tGNB9FP_3kvKr=L@d1`62"
    "KeQ!ULg3Csyouyy*~DQLW*y*~%DZde)5OWsf5`#gigdsc${2B$7X3sp$~oE;{=R-H(s5NX=kRlNNX=1QAXOz$kK{VYh6N$v?hxHX"
    "CUC#wAeTP?&zON7rOl{Lr;}{tIBtrq_#gBeazcl+>DoYTkTy}<pgq=dp(Vio0FsVQW1YoqrCYsSOL;j5>`3$>_4n)@B9d<Z$fR2w"
    "I?T3_b28qVrymg=X3He5`U6OaQ&k&P7`*%~xm0$PIVF;tL`Ts0n}DSt`1lDdH@i;z(PVTlX+k{62K*;Zh_9m+Xe=6zW~1ZC2e-nH"
    "@JLc0X4pACMPAU?TC2Fe^gQaHKjHcmTQbMoJ;c3TJnz^pevbFCbv|OBW!qO5)|2WAa>*t&Mm1Ksl&iWZ=K))?$aiABXa`vC@F~1B"
    "NBkdPzRp(C+SG&Yf+?1p7~~4xjsL}GuoJ0AE|9k1zf$tw#bvow_p@@B`R<u~t_8dfIg;{p=E()V_O#Zvd;gNsM|ntl;@tv?H^S5V"
    ">#rldaG3fi_semzrc5I5iUq*@#Nsm4r4;8d#hS5D@GRr$Z!`gYOb(FMWChtn-jWjFhg-8kyto)919fGo>r~S9nnwxWO@XZwtxI_~"
    "Q|o-E%SN5AeT|FU8G|b^&z<u}y2ytP7da}@McNc{HB95WDqI=rjGQf-LsdSCEuy=~CEoMZyai9rudzw267vFAKZQ1-1!+palY*9{"
    "!{~F`j}_y&L?d}dO)|Dy8@kMPpX}W+Uh@Q-lCDg<FuPCD##O#OFWR@hGh^kfn7;m$xrK=E^#S@@N6xbOdaMr1NwS_JpR^Qd#63Qn"
    "*Wlj#Ao#D`pe-9|FUTcHsTG{P4p<t|L$oGK$lXOYIY-qu23x~i8n{>Y4v&{QLHDHX({|1Nyh!ybaosNYI(>|AUorO(hGP%0+B^|y"
    "s2A76bgO<xZ3k6pr3wM(Z_5?3t1KXO$i0I^A%Q{boAD5S60&+W_K41;)oDC>i7X_2NK?{~bRzS~2hx!SfwO<e!yw21ZG5oacIoNy"
    "!l!j$?nE<EqRiX#bt?Dmy|p~fIh-$6f}d~hg=`hECEw#}k?O5}Qz_J2xeGL<vJ8+H#6(d^xR`!8Dd6Y{`Q$WIBQ?E1hLM6qkVAMj"
    "9)btr>G&+p1TL~Dbz@duM4Xm;^>Ax`7dMZ?KAQuRhc-&}F1%i0`4#7$XJVauMx2X8o!%BRa+o`8i+Q?Z+YH%mHQ2VMwu;<V|EdY9"
    "IV2Phbww@&Kb#p7{A%c|<l+(^&U5fPpeR{@>)mNWx&!LqLe}HPI5EDDwxBuiY)9`<5xgAdf)sh3dhrQjpwcV>&Q9)zPu0Mxp<PoK"
    "&MqzAuJTbku1<~_T*REgevbPYwvFRNy}MpVFQ_NhnSNQVQzKM8l?5{6F*#Y*mWky}F<n#@ZsK3ydLSgmM$Ez%fUmzndXON%Q5{pf"
    "6g5C$h@c1BQ_Ts5qmJk_`VC8RpZKyVe6);bRB`I*cEWph;2(*HrTtNsM9(NOQ)3Uku3kt_qI3O<S`SF-n@Em3klYY|i{Bt?ZRU-E"
    ">l@hbOk<O1W_lQ0q(;Vp_d0^wq7ZZ*{9{+Gh1MRN<Vx+CRtg<KJ#jNKj~3uHq>nMlDVe+OJ2|*vvM-%Sf3CY?pQ_tV-EtVI95)<n"
    "_cYe()6DKFuBX&3`YpB9Ok25?i#iVzxUoznABp**w(u2ufF<$yF4hoKaVBKOlcX^rWGqgN_n?Nz6>ZhJfqTrTrPH!$6||n(UM)S^"
    "iH70HgtD_dkE&&9>axVMYrGPPzI_INe%EE&5!r4z9Md=Iv-ClFGrg>yPIuEEs@-au=~jHz4M_5BWjN%<)uNdQ6{mO~o*MYxf%$>H"
    "m!h{w7ve_d;2iiQYK{ERF8I@z(89D(Erpg_YoN{34D=T&g-ejBv?~8wjy0M&H}bgX7oPBQr|S`?Z!zy<#eJ(R!b3(WyzPX+mgOtx"
    "nRGAxnL40msZOe-3Rd^!Dwx4}C6!x52hftM!1!$ZD(lOVu<f)4eMN?l5V8iB!go+Vlmea6Mrk#)98i^PS{bc_woZ$OW}q6l3Ykl5"
    "@~Lv5QQkR+$5_9E2|k^|aqojab;GuM0zD${3D|G>*{1OQXu4Qg57&Lot;Af_Rh3Z*)njnOJ)^nd+k7m~%kQzFEHyho8&FKgkyK<m"
    "u7+Qt(I_jrqs`QsL4Oqje_ux%tR2w8&`Q({Hy|r$Lq1*hGYUJ0dbIEx^HoSb=T+=T>^J=)Ho{sYlGwi9h9tVL-wsGJnn?2TyMQDO"
    "I|yn{=|qx_?7@FPMwyKAqZit8tp{NE9XhLrworSbRX|tJG(3$wqf7ZqdB@o3ywoF}fBl4Ce|IBp|JWvS2N|^!KA~^YXX}IY7J7L-"
    "qwc9cR{PWp)j<_k0qU+?DLc#D63fldU8$kFMu48&U;|l7wwKnY1dwDP2XF%{@d8u{lH*ZrE@a^G+5+v6CQ((GU9Es6P3diRQdH9a"
    "vTk!t>Kz;yocL!lK7qLvw%r)8F@CV#Tra0*&^`1=YA+yZuZo#SRsfPbCK6jdxz0!NJW!M2EIm6$TT*8_AN2hi?uC=!!>AX^16Uqu"
    "x3xE#KPrhPB8kW28l)y&%Ib@Ws)fbJWv9n3zpe>tr}*-@$*s?vo5Z|<X}?dC!EvYep?Si)Kp&~M)2ry&!L7V@xRpvOsd^><m4js&"
    "=^>Abq2RjS@kP8U7kn`*$6nI0G!s1mY2K5p#x)=}ZbN-gMU)-*QVw-Rn~)zKg|iS>nw*W{jpR0ct96uXTd!sD=7k&!`>~TOTheOk"
    "*sx@cv0+)Jk9TZXY$|_AtyROp(`Qy9Qsr-%TQ3i>gSX)c_+HkWdB7YlPoI;Kz?9>-Be<0_XdJ2wY{`a7pjK!R(r_~@$U$<HhVT=D"
    "=zA@dU9Ng8@^eqnJNeH+Qo%eSP3AZuy`=BamjaTm`X73JJ&}&}3u=`bYVPl-Is`eZhKw&SgM%zDbg|CddaY&E*+)8=hSTGu8KlM8"
    "xB$%IQK$$qK<905l02!s)>5Nx=n)!-E0c!wAe$=QC}h3k^4POcysaVMa@M=c*cRt)j+i;iwyn3_ANUKptE$;ub}!ruy34j3-XaIc"
    "64FH;5dB0>@q|y~#rX?1o@HfcXdB?kERu~J#f>n-Gf-jlQd^>R)GEUquAnv2h6C$UpvCA9T!D<Gxp+gF)wtp`*?qI`;`skNBqL)W"
    "S*Uudih$$=An6ZCoaKH%l0!V^Q+YA|jE!UAkQG}}3!P4~kb}4$*6?KD`y-fK%|Ye!YK66Gp!Zv}05k=a#ra8J8pbQi#Kr-qzV5Sp"
    "hsFQV?&=WPUEyYT*>2cegzj1v*<B%y?y_x%(<`D5$T6~-41#<zUX&J0tmJ=i3ttM1e+D@>8Qn&HBTw)E90Gi=k37)<n87Wyx=@j>"
    ";3h9=S<os}8|H9N>d#Zjt9l)$M{b9G8U=suClVr%-1zLxt?2hl?YC@FMrOtX<}EtgO#<7-K4Q1>r^=z6AjQv+4I%s97xTm)!UsHL"
    "dq|9XSu^I!7Sm$%Ch1Q6$tqkPRDLQdgIs_o8@1Ki4(*EO3JS9kl8Uf>dkTBYld1Q{-_GSdYWt;4@L%aSI+8tcB8j>$WJh8<d$1vy"
    "Y$7S5CvzYfts1H9$_hxP%LZ{EY0li(5?X@ZA-zd3*?_A;f6YVHQ6S_K+xuiMYZzq&g?WT}<Km<|UCf$^m1>5ip-TbJzWyT<ejSqk"
    "N{w;V#CF#vW=$GFO`?$86LUmO;U#v#6pqh#g0DB&T$&HEZ(HIFZa5#liu%K!{Snk-q}B&K*WcPMjRLl_s4s2;UN{ZU2HjQ8X@^^H"
    "pT|L8d-fZ3V>bGIoBomaer@*xQyD?#9j+VtVMr){>;3dUA^)b*o%B17{F_&~t4ngOY$nsmXW}2xKm>|IybDjl53-ibo&7_L(rcs>"
    "aVPTu$z`ZO7`m#>0uNkQtFN^M#_ZMn&|s7tYb1b<V%>zM=dd<&z2J2%;PX8B+N{;W%v$y&9}pwS+jc9(AZr<pldUEy7i6t-a;E$f"
    "vev`MtkoWraW`wstZW|C<UDA+h0K72au#(#Nzp}ZIwZ!r;2_(B`#P*8L}O7n_9U6<YPLv(>;0^UTq}8Z5B#qk<c-hlyJ9*o+j+eG"
    "4wSPaYi-bH>H{OQ)&ob@Dx&<<O}Rw2m)Yfeu}-uS$;Ej-h-c!LST7a|38f}|OGc3}vJ>1e!E;b~WI;zDUyawMXv;tyT~Hl#9(Bjn"
    "VRm8uLUh%4TA5o{?~#Gua+CRUo4cqJdAl37d&mekZ1a#2ZaBh2b~4@YCedD`5?8<tX9qVtfTb|qFm|}%hFIZ6=r>5fC&10ykSx)T"
    "X%<ui9Y<|&Nz#PgWJg44eV}!ftDm>aSJvdqH=!cVgY4V-nCC&ZZM}<rU+q*=R4Y|bd8=!3k!&q9%U5EBXd*(y3ErEh;wK>g`m@!v"
    "EWJ;9!4zJGi-TJk1dP9<%?BlEpf!Z<8msLCPdo@E#qY2e9mtxCJ1Wqc&vlyDuz+u`$+~DY85pA`X`|I7BB9uQ{gY@3<&IgCToTER"
    "P?IomnGbX1-=u6O{e!-T?n()%u?Bt*YF-$<2Q?WEj-{j4Uz?+y(Go+J48!lS3+>3ti%sgH<*rL&ue<R+-3!0{s=e@xPmsh+D0U<f"
    "3FR>)l<8(di5CM&J3w;9L~@PwXUW-aT9;~&f76n^;8!@F51!r%JelLjS_d=++PDw>iSv<K^fcQha_ViZQ(ckw(}3^UaDVG|#T~NN"
    "9$<W1lkv8*ARFU9h_%4@WWe}=!1xQSCrik-&}#Gr8A?LQMqCL$M`KWK^juq|4bWP_(^H!UOo@+%L3h2u&a@M&EOx5<7UWvU%QxWr"
    "d1BX-sJlcl&rLU&JZT#3RBMWAtqLh0bzLr&ZDbbtMyzt|iTd)i{50##0@-?6kv=B<Nqn*fm&K3KNR$IT)m8$M)}SVRw3*OdNg=aj"
    "#EK-Kf3f!BkxBqOne5ds;A@oezZq}4iJCJO<EQKW^~NzyfLl3EfbE-MJL3}p<82$SQ>>GTq!N8X29Si{Rw{w-ng~46&<<^~HUxBj"
    "mbP0X&~FDJ$(JH+=u38Abbu*raU15nB=E~W6%$(-zohZ@Eo79&Pjl?JQ<*#NZJ_bZ%sU?!<s8`*H2#TLEb5B@agcZBiTMH60({p$"
    "v`D1J=f_u2Z<HF{05$2RHP)KK1e>BA*FvEtS+EO9P3N(3B0#Tco#^V}9UA!cKb`w!jgQ)=+JEkCP2@f`%-pALQ{x@CS1tgOCNgad"
    "BuUIuc~7>CmZY~y517I$aB2Jqrc^%k0bKAj?JsR2=*cO~6E#Km&{*7sET%bmA$d=);Izf9wa<~D|2_%&vKQ_Y?PuR&-ovrqjIy1W"
    "3jM0up#D+~R92;{6LPAoE0dTxzN&B)TX|FN$2YS-7-3T({T?HY2qqJ727C;)Lm}uKILA&<ljgwqS&&aMK%Os;Gm$^&efCHU(Vto?"
    "yD6XA--P7L`6Qd^g(Hx}boJNNMsW2FRW@Z&r{v$VzDzFfirM0K;VE|TRy>GrXAPLnX4AajyV?*Z(+gii15g%V{05l7L$xuW^v5+1"
    ")C@gF)9_&OFRjL#%Mjylr%?B|KD~l}ZcY5ZswPup9ho#nO?)G3l9e8Xnh>Z-MyN@9l*l}H=mIQh1+#0Oc1;UM%TZOFgERuhzY`O6"
    "=G4S3flsfX@AJZ+{<Kdq^CvR`%%54ZpEFK{e9{2Ca0=54Z&qVfW0g}mtFsO-{J`Ob_nJv-4{OSt*+N>FUIoT`kVUu%zKw>W?C7Po"
    "32HJ#8wEHHYfg}eZ=eylJ(*9l@q+S!Ud?I0+W?=ZLEp#td7p9h(HU=Z_4X4K8<MT2tGAz^%#w{|YWYYk6m^83*vC7VnbD4<5WP&="
    "6IU`9y6Xz+gVLZ|&{e&mBJIGf%!dS=5iLL^adJ|U9%4I11%0;lv1?cFg@NCG%l6Aj%YNS@DruFBOj;AolSW(8nkSpf^pLcch=z_E"
    "MalUQ)`oer<+K#cuI|K_EXBpZK@I_)JkpkH1HnCZhSa!NyP;)93sDK2gcPFN*-DXJ?`hrQn%%qHcY5LZF*N>DFMK4L7q%<oPKPpj"
    "gEB^V;gzB(DC5aUWei~JOpPBv5|DMc0)7UWDj#|a-8EY4rS;RsY3sBnT7I+^Rl(^<IeL(76uI?Y)^)C7-r<4YcY`~sCZB5jTk|KF"
    ")<tT3YTen?_(|q1FHd#FyycZiz7)$vW06oC=RJ8CKhD}SKZmRDO#;YDTnaxxBY-E*Ajc1ZIouWI*FV}#sL29U42O`sbUm9VQs|AX"
    "e}ggx{D8*WcoJLVW9In2W{wYwrtx`Ajh}03{8LcI*g1X)Ek>`CF2oZUUkKlTDVzb_gFk;?@Le{Z%+oGw>ChZh7$+e4=oYq2WQFe9"
    ">YCfTTHw!{T`^DOS4Zaf6pkD}*1SvP94*H$h@4#sVRkiUPHa9cKrfMY=58e~z6@@~#`r}rf7@ssv_Zg=n_5=16jj9ONfmm5ofeJs"
    "Emk+Tx!za4h$QYU(dsymRE{=<qi%cjj=XDo1E%n&o4dK9mhg_;5;bB5o8#C>SjjA$8(&1d0Lg9m^Y;TBT_JC+&>m>{&_+}n7a+~("
    "EB0E91dT84_R>3l(6=M`8G6!4hM9U|-`ur}+^x)~`RPT+zAF#Zqz_69>GvP#s}7)!!(ocu*Ycoss3y)u8qi1Jg?s6jtXbSnddCa;"
    "dY&APgD0P!$lG~xD4G`z`=S>P1P2+DCpR2CDU5HTfso_xYfAx1JK+3a=(Fp<_(iA`PDYB;eQdKRqK~qkcCF^!^@sJOYvlbw`+Enh"
    "4n0{HsVAvHPws-AOj0e(n=7`P+|6YM`CKe@+)(WfdU7;QJsAvo@=#j_NZNv;3;<=ktffV>P<|XhveT7prbwbUv`%yN@(v07{vG7_"
    "uiimgW9=a4MeZOQiXd^AcjZa>Vb;pw>Ti*5#D^@wMI)7Q1#rD1@MIWN=eCv&EkR{*7%2sMvQ-q*M_W(2R`zZe_@i#6bF}UXi!+}@"
    "-S@D$6<71VM-y->kHM|f74gJ=-jRp${j9mUtG8`aJ3G4T7StphJ<--^Bf!!3(<XpMzSc^j-KZHZO*&G{ksPN#x0ZCf@0}*-N4Ke;"
    "GX7O8#;1(IcqelTH*z@0=#2l<+@|I?H{4ESHZcAY%&yd??}|Bvm!V2HBdJEOu=ApYzS|n$w#xh2|4Da6ZMgGAc2|V&vUOKX-*pEv"
    "qaRs@OW^xxILd*ZgGU(&HR%g(Wxe)XD~vY76wXEJ(wpo8=*c=OaU1Nt;v0}0`c5QaF?RKKjc;aZeAKSqeka|7Ev3cjO_*KYWU<*@"
    "15qZ&>}m@&8K^DLu0m#<hl+w*DL}Wf<qnO{>0LSS$9MHD<8bvccl9=&MD6NruKrKc)h~#2^@(D*`VPd6%)|NdRn!lqM|UB=_lL>V"
    "1$@_1?XH#+tpo>|nfy+#LQR_K+pS)1^S!SI{_pb1G{=q3xNmqxFy7x}d?LQjJe^x)CasRdoh-lwP2ZIfJper%44%G+_LsIwdjwv1"
    "1FD5{gEHP{w?$|Dm^HE6Chs?a{}(4g5mUI?CsVkAV+tpODcste!X;n|+w^3KBcFt$$J$Cj(n;$E8ox}tqh$xim&d6|S$ddl7bW#^"
    "*0ZkFy}SH`Em6x)wnR7L*b;3uw?wune8HT;X`m*H%qe_;cZxQJ?fWhdvnJP3f71&u1x>Uit)b9oHa%Ge4l*67L{GEB;&*+C^{s0^"
    "@0CBHyFRZceZFviFini^3N^dS1-h$9WOo&CAh9uips9>D-*r#Rg;t}gI1BLP8cg9P`ZlY(+br+1f#K?NPnJ)f%+a1qjwhq}WH6uf"
    "@T7w$Ej(#dYLyC}FqKlJP{~y?l|&_0p(;crRPj}i3Q+#a7ZRigRLNNxN-Cz1dM{tgXY!%EBd^H|@{~L*_sFesty~K8Zi*Zw2gok6"
    "g{&hh$-**RCYOFv$rs|9I3(7K{~HuZKZC*zP*^^L;)vWUx5;&KStN?CkTvT9iXt*ApzsG2F9F42u|docBgOx3D6Y$kF;L8tQ{`wm"
    "&_q#BR+dF&Hkm@kle&B*u8SiM6kWho|6ia;<UkP^3x$eA@mxNVcjXOvNuH5M<v#hZTyLV7W}@gOTLFsSOcW^rg#jpT0E&%bp7;w;"
    "G!SJ)cJVV&r2Z_5U_cSiMBy0?1y&#An>bM{2j@Rcj*)|8ciCFj2NcC*c0dszE%J@HDUOOw;Mzust_~DQguD10iYz}Fg<lL5JQBrY"
    "c`q7@?Q(;O;%_-t4wgLtMFUw?7MD4|aR!<wZi!=JGoTnPx`Au6p-3!T#e062|1VG^aiB=>MHDYg6gTB%c~%~i`{fR~QLdB=<#aht"
    "4gnNxAnjL^C1g(U13}VBz7w~_aj^wF&X^b|-tpV~6yMGNuTZ!stJ0NFM17QR0mYL@6vyR(SSWhRcHsM~$&xY`=uWV7mhZ(KaZ+pr"
    "1sWr|1B!BhB2>7DxBMnQ&bRY5d<p+L6dAu0g^%(Af8q+M#E3-k5>VU+6jvN5cFIk1m0Toe$nkQR>@C}azpNok%RDlzj4xf}2XPlr"
    "Yy(FyR`h_pY)9cNUi0hx2;a(=^LczWpUb}wMVdHJBnA{ACJOtkjfsLPO}%rVxFxU3^YVl|D0j)tfMPLZuZeQF>?1pX`u{G=$h_do"
    "5=uAuQQQ}&#lK>)7$<s)KTQ;ggp+v1ukwR@17FN%@X7GZ<SY5tOsVt^9AA&Z7f^UOP)G-gSMsTRAa9!}PRc`ax7;Gv$bZ1QOp+sH"
    "U)fPMl{IBqnO|m*A<|tUNR?;A4#;EUMK94<lovUm7Ea<Nzs&bRKh5P6`Cohl9|Jfx0J5(|kuC;`2prK-eCk1>bkBz3A)tuxAiKeX"
    "tdUFP964Ezl>KFAaL0eh^0I);BtxaAB#>UtiCto;m?(OSCZeJP#S4BBxV?f;=cD*Q-iP-CB(wNV{*s4_ujTirC_e9`;?_NzdY_I|"
    "@7PYNqAVmc%OuiUGWkSY5PQUOF<JB#O#wwtKw%Zn`FXwrm_3;f=G}RFNdH~<5a7r$?jnAN-~V$wNCdy_Q|il#VbeXkdJl4_cV*K_"
    "B?CVwAhlc;`@~8yRrD9lMP-o-CaqOG<7fFczL1ZFI<)1Dd41l9x8Z|;Cs%oLF+gyb7e6v<Lt;!RPvEzG*77)JZG>X1FlVh@_u7E&"
    "RRP`0Zh8<M{NPn_P^=Nt#URm2R1tYVyPW{V8NLNrF%lA46JC>7;uU!{_|*Vl`7>U~eDB~JdH%a*?WfF$m{NAduumx)zi+{;JqNS)"
    "VC1Zw>6o=P#i(v7hF$k;9>nGcXNe)Aji@H_iDWQop96}`z=R>tOLcg8UYO_Q`FKhAbw9qIQ&9)7_m-tqDSfc<-&5-AGDgIdvh({{"
    "EPlr|r6OjntEm_#z=O;aBSZ&LQxp^_LAzf7icK(O2k;h9gCabfr{*bnTAqvl#(P7RJU}Cz!KKYn|LO@WhppePd?BB4AvS)0h{o?r"
    "!0)5LZ@aIZ3+_CE-?e20SrGW07^W1K4`J4B2i+S3uC|USDpCs%(2H|Wiy81wz6q}YfA*9-h<kBQ9*>9d62SDWJO~sfll&-Ot2D+^"
    "%K)ccF5f$CBlJ5aGhTkdg$xE?+s5>@Hg|5zdlLA4N$eHNVAl2m4^m2G5We7}F2bMGhT>0NnrG$-xC_Vp4ST~V_v1NuE5H~E9<riL"
    "qw?sZjEvUw&eL5-d;CaN`m*xvf}UCp`aLU}e%FwtWNy<-S%DeXA+@d*f5Yr)E-HwuB2XZ46(;R$K+y>P*{9{cobX5NDm%x{v)c^w"
    "WWbPBJdy1dlB}dU>o<*A*4@s3xDE8I;`=o|<jZp^ddj%&n6|c_S{I|Inmc;RrhFct-}l8SaD+Byv=h}~N`(q3Zu7l-0nFAvd2!%`"
    "JAcitu!C$XTgNuAz3e)30d%vtAJnj|Y^rAHA(nU694;T-%6nD!%N+D+PyH9eKlLFIbLuM0sT1a$vbm{+rY9UKd&#!o&#Ri#HU*?_"
    "dr$3wKhFf<Y&~E`81VZEKgySaVmIfd0EH`m#!j)#Yyq3X#<KBjHsE>4QiHBDn9)sTbG2O0XG!BU$fc3{O|Jm|)WHQpzt!7DICK@O"
    "8aJXbJZg(z^C8VmA7Xb?wmEeNveE`I6Evd*=y$k?2RZ3HIHw7q+ZA~RsKrxujICmmSbx@mHD@hYH^8!!Dd?=ryr(EDtEgFeZcA3D"
    "IWCjj(|Zr}-x2Jbcx>3W?{q%LjR<eM+Vr*)Ks9=SYD82crK1`b#cuF~;~=-z7KK1F3~`t5;d5ZF)&e&B@t5p4Th2xUhT5zQE6fV9"
    "vg}Vb1}c=6FXE*{uuP`f>0TBurvWYl+{3)b_}>mLnfO&$aOSUbw=pMGR9=di`XaLHG{-i?=BJ`_;~uESCNUeduO(C?i|~h}bcU}6"
    "H`tsP<Dne!b8Iym#agk7EC)-<0+=6*&oZ$ZYyx}A8gU8#`?E4c-(;+}rf^B>zRxSYf8XHyp)<k`W!jbJd(&%NzR<Q|v%A}VvXjH3"
    "=QZ<^lR2plidA9?c-sb|IB>&RJOFn-m-pf|VAi_wJ8T<tR6AClrDr}2vB&f_y+_~EAXWi*;tj5=x%gAgQ<;s#*8a||-I!NpztKTA"
    "5_L{FG-LhT`AdA=M&wI7wv*9R+%|DXI3}*mi{zAHrlWcRzHkqC^s%6RwM2fHR7_k0U6=?yuoO?iKe7{SA?wYmK?OY6Q+k?iqpRq0"
    "x)FXQSV`!&?EDEoFQn?OSF}uWYT$az<AaYSFi}XS<i*n;&r!E%&fijh$CfS1jl|4McID{pNZ}=94hK7)f=k~CDn1IlNOkb&!Qvxu"
    "d<}TQKfy)C<B!=6=$~e+0QA!fdW0^aV`*>Nk#?p-;MaF)9=4WM<*7w3IYAXS8d{l47WWYE8~zL8PfsG!IAzrf<}L4A_vhAQxS7La"
    "<2Vn=Z!zF#FRDUf3WQm82GY_{UJp3#!EdqkYzV6fJtf&WsKZd&gqEXuXgJM9E6{FqJ59`%u=>2B=r67MQ=_C)7T5hADSSHx-VIrr"
    "f@aK+duWM2syjFTdVa8I{J8T;ZnE>k<_;s2Jhcoo`|6T8t;UE>qK3#V;zK>of=&-Jak%m8FmL;@N-PO`O?T6Yv^gz8lTZtNL!OY="
    "#Es^r1L+Gokd@+P#T1!WFJrmvq`TeqoafgxxLM-ssjT6d3#=)3zfQ&uDNQ6lHm_Dhn^!h1x2s1&=_22W8{kM*L;C9}>cZ4bA~^Vw"
    "jeImX!@S@LZ?iRkqaq6des83MXcd~05_*AbBJ;>pGJ~uqcSr{MHw|Z;yNQM}2=wr=Q!cl%UZwo&#NUx*Wt!I6ek;7T(%XhzyM0?{"
    "MfdA584^=JY!1-}a_mEK8a&Bdn7hqIIgwtti-+Jyrt^-#^Ms(||FRLRI?UUrbOY@}OHqG%i>x6-Nh4B<<RUrY-`kRPBmrGU+q16x"
    "i0Gwe8|9tmx$g8l=7;0=O)@jh{A~9MZ?8Q0&r3aGD`A2-eTjX`^EPtJb0vn?U0`lMZCSRZsUQVpMpMt<LwY&{lXtS{0e-yzOe`WU"
    "fPM@Gwa&~HKgDJO&$BShb^*7`P#=1p%p^@o4&p{0;A40f-iL2sf6|;hBGc$FwwKqGb@iu~5Ep+B<jaHVg#MN)M|kyu$tsG5^}2n2"
    "NAmSrXg?XS`@}yS8e((1uf!Gb>`Q?o9bsnW0AKPN+|_*E12RWqQ1gG;Q0S~cc7@KQ^=M*xgUllJNK!zt8u!PwZ~>eJ=fu_USo|9I"
    "B_(JTwt@GR2lZvv(ym86>-!f<up$}B&?EPZQb%hIZ5JI$XdFnQGHvwzVQf{8j-;H-2U#$FB$6d2lByz`@DnfjA#f(0p|^thLzt~S"
    "!H+nxgD|g(QAxLwP9y_)i09!3I0b%=cA}YR1R9AJqMN87K8@#)tu!+alEd`*)={qQy@ti}4yloHeddV;npND?DDIPvm`V~o*T(i)"
    "n@ramk)&G5y5_zolS~w?yC#Wlpoe)tN8a-j;GTLyA`b<hxRLc?MFGivI)LV*@5oY8m-v!>xC>5;Z=t_YEtDL6)UIf!v|E}FYKGpR"
    "ZTJi+&2oy3>WKxp26^>~*CnKC*ue1Ch38cHFX#K|z9eGnV|TtWXK<9Zr!;pyPsCZ1@q<NEQCg%D7I6cz`Cl-BGjq-lvvI)pV0H<n"
    "Z+U9aO{5tKBKvWBoCqI5-B3DoSDUA`)=FquwOm?VZJCxHJwueVrM3ATncPy&Wt?Y@c*8;-gzd~asp!|9KgmeH6<rtY(<{3BZ7Ul<"
    "zAYldWfDl~n!F>9LN1&N>9#I#K168Z3}3?g@JhgxXHb>i&|iw}q}^#2`hZL!CCNKH8<)m!(JWLJ5wu2Yr{&iCG^sgjnYDqM2fBnb"
    "GJuZe`PBwXnClU*rvX<(UD7_!`E9u>`Xsie+=wl;ZP#u;_h>EanP;<^!2!EN9=RnBn~Ksy{2}szGQQ_0`C{m>3Oo^X*ap@Mu;^?z"
    "_>&y;IhjkU5DQs{8)1LEAN4@lk%kUHWyWb!wVj$L8jUL8+T=Lh#B-@GmKiR$JO{_S9#TG4(QMz75#vfFQCPZvg5@?~SpzP(r&*Uo"
    "kk-$ETN%KsLpuBbxpp)-#{}#Koki==g!CdAPb$D1K8#1;$~ZCpfUcmE=rR(xB;JY}k&1LQ%O+~71eO`j?jAFJCk7WuD$*Cp9oG)!"
    "%QNiLy`1d~Bw~j$_7mp2nOKgPJ=R;)7ez!;AwcOjKrU&-bAq40%>H4WSV88>&d}+!5zRn9l6_<{X-&$KY$OfIM9PqU<N~Qio!Cc~"
    "Rh*F5^lsK&E>}H1`j!h0NwPJ~!0dO6{&?n%ep+kGynjLFwWX6<(Uj%2xGMIE<&fOFL66y7Jr$P$%NX92=jZ<X0o%exvO3`DZ7y;N"
    "?N95{!ZaOdOcHRCztgGoBkje)c`{K`K2o=gT2Ad;i+M`Fvq4(oO{uDf7cF?ZLd?xpvTxAHxRu3zVry6Xie_F+WS;2Q())TbL-ZGo"
    "MJbV1xQR!6Kjf^Qyb4bTdVi6vU<26ifW?{JrF-aNIv!MJ7@a~l(^s?@q_EmNizqG^sm8`6YekpU?w7qk#><=VMzVD2JLZg6yjQg^"
    "C*RL+g<izk!N;tL?L5R*6T3!6CB{j>m3pEu<aZ@*@@;$)Z_7&p^WU;VYzE}T;w&M1LytjKM$s<di<?14nFxs`1m<-nu8VlGBV@*U"
    ")*zQ|?(@9&#B)oyCYf9M2049-kE!<KTe=f*&ae9BS%PgAdr2(sn+blF7znyj#;nLgzK74?op@Q8#&3Z26WO0EE6lJ{bS`A9QZy-O"
    "{sVH6oF{jQ6*_Guq?EI4H~%PxsQ!j<O61Bs5BshS`Ve{{)r#=z1y5A`dX`u|VM#<rvEPze;@Du@vhSaf`sfe(Xv<pL#R4&0v=$Xb"
    "CgCZbKxfSa95zS%6gV=3Rfg$xoBl)F((IJd{bVeuPqGs~g2_w#9{YkTo=3vyO?sIn7boRg@Lqwgbv@Vmm5bjgX|Hs<a&9Z}EmJu5"
    "xo5=WvY(6C9PyZFJCy=vMsb#Jp|kb_+s8wOuL)TzNW3#WOD|Bzr2G~5$RVr(^Jf=<*EMJWJwwKjaxjID;xV`;PKRCa8}t$xI4d5G"
    "J;)()jE3>&B9ETddf#QTXE*=j2_7a-ndxJ`|K>>SJ$7u4*mreH9UQT3Rhr1(Woem9rjqd->DN|~VWOp(QC!76zMW6t&3GQ}!q2nW"
    "tO-lYo<Rm_N|VvcP>tdQk(Hp03GoFq6*WXTPy*zGlAwxc5y}V^a;N=RTk%?@vzBu0>E#rVEm6}{F4?}9?GanY*!i~~<liP{{<ZB@"
    "{7vt5PHYqN%(PWTq!CWy7T*H%w;|68GwT?e#QtE3*mX#TRjE7OMLLk=<Se-QO!y`mk4hmYbWEG2_0zg(BemUH3bY-~#AiuoHcPb8"
    "J)D-f_4m0R6r6N&`u{q~{c=i)dGjY?e`-JHu_gHcspK<pLF_PD(n^#!YjT(W%g6J^kmIe8wx+VWkm7IB8MGSppgT!Bl9(LB-N4tM"
    "LVe6zw)3@CT2U>7mPxCuP1l0aIdltGqIvjEX|ZH;8SYsk-ky+JslJ^jF>g7<wR?<8DZ$cWrj$M6A2CX_6O~04;Uyl!+?vW;fhKzJ"
    "OKc8wR~q(+E`qcbKo651pz0U#0Gt6|MuWk3J<%3wEwut#axF19;%?d_Z4w%dACUDdKxQyfIp_44=eHrjnH1l@4UX+q7DRfLmT@wE"
    "oah9}F}v_L^VTfL^2I>iZ?Pq;EzIAybTw@Ov)A^f(Oi%k$3tR#f~G)sF|<YN1J%f(WzouL!?X|D95fM-EN6!FG~PSCaxdtYF+tK4"
    "slQT9qVm?KYGOMLU1^>&M0b#}^VURgD)!m+mLG!*+>Mvv@xiC8VqI7sM%Wh6k#zJHnLvt?*Wm2SVht}sHIOGdtc}$gX{EGcS{>*v"
    "7qkW~#P7)#<|+M+4^B_rv-kxiz$sFH;f~y=$&q~_ImY(&5&rSL!`IuBV_ry(@Az@P5Yl{EP?JZHfxEN(jI)1fSDK05CsRpjqLD?o"
    "3RZYEY6NrZk~UZCs?~$6)l=J{g`+#@I?hR5cndke=;=Jt<F%hm7?kp7D11asVrJlijtz@#=XFr51ozlAT1^(1HAw(zehuqpBH0dU"
    "E1W(eGf71v$!c65`{I45C(4N^I;t(zW@<~c^IBT84)wxQNFehU%axP0g6qFtlLOL+K1uzpNWP}KTE(hKM4ImoJ~(e=*6L+$Se~=Z"
    "tS|U27j}pariCb?t4L!KpB#rdoD;u7D^Ukj2qi?$$Q7l6EPny@#x2MST9;3f9gR@uL+(p`J>!>1wmZYOoj82DQH{9M8*{^L+us#)"
    "?C*$tAWoUCYXJD*;vxmO$7|r|N1AC~fTBzWKc9@<qw{G48UmajO-c|>HsW?TBk22fG!AtF3?0#Q^bj?`0mO$kW~oF6)z}i|^2p<^"
    "U;PB@l9$L7f#iF3s-NB^jY=mrMakpX4L=tb&0YOS(MD7P-{k?0-ZqC@^FrL4UuTP9dSzo8+YJ6UoIWE9NgWaZRT+wlVJCb7%>i9$"
    "joP6x=oHF}ujAbWv1xp>>;imm;?8|l@XjRD(|wDl|J=QrD8CZ1<+iJQuFtCcZN8O{<$v<*++u2DJ*dfDaKW`fQI0`A%u4R#DYy(4"
    "coWnkH*x`eJf~gNBr1yzqP}<_xljM)DO4d#9+#4yi~JWPoR{*)&w--vS8Qj!JstN4ipVT7vGj=CuSDc{+kWM=W51FFc(RH0VMUmQ"
    "?V-KF2R|jVfbonh!@pxIUWfif@zDjCy=_2I%4!X?8JZRS1A20mOk`KY34MlB7xx*ywc>jw|9&J<dv5zV=_1FewH--iS=fQ(qnYB@"
    "nA?@wkbDz}5B!va@uB<)ThDs3LXdiQn6vAl`CTp=S%`nb94|+;kuN%~jR!p`0Xknr8>PJijqi*1l5T9PSgN;oD&}6#*EjyAWZ#?O"
    "V|&Q8<_$Xg4I6ttv7H5_kiL@1N8+^DB4$I*Y9dOAlqTcX^AWrb&&UZsz(%twEP$P-<7io`=myf11d#){BTfp=YXD5)x7rqM1bDAT"
    "T4!yU<_R?!hIf%BY@%qP`#EiQTkMlCxI@zaz6}@`<Kx~B&vV>}h{(RSeMAsAub1MI*d-Q=zeHPLd}c^mj~vdc0QcmV*?iW5Wn?eu"
    "3dp-QUq6ZzB5&|~Tn)0x4%8jx1wVXKJER@d?rO==Sd<fok=8T?Z!9YrKF;Udulcr(|0LPhBKfaP_xfl%`<O@!^IR(eN##f+(_nTL"
    "<X-$LTfkbfOzbr{ua-0=y++1CLea=lTo?P{BWNfp2Ri>AP&@>uQUUElop5WihYsUc<uzlY^E8hGeuER_O!0j+iSFx<Iqn25i&2y4"
    "Q}~5Bg%^quFoi3MjKW<!;5+#w-kj&<uKXOE1sOgSxZ#E1hJ)yFm|a=OZ9Eni0%e?!YM~%>U0VfQ84k=psbzxcH4mR7?brlSQ-5yl"
    "?N-8PY|y$S-@du~(&@uA$LYhDx+{}elihp@ZwbEMonLhL`X}J)8_@VBlFZ~L9)<Jb$LMdUf(tsLP0>06Pg-k}wZ~d}lp9wi=jb`!"
    "UY)iicb)C^S3v&I|9wpihcen~(pppy8HAg-&v)>NkbiS?XQ;^x){v!S_vt*)lX&zHB$RaI3Lb`Y;CpBiDuXQOpf(AR{He8rDg0LJ"
    "gUUgFeV|e-Rq?HTUH!ci1-=UXvD-seB5x0EindLSc}nMECX@qWg}IZcA##cU@tPmub9onDiU;v~Y$fZ=a+|)sGtCHYcp527C|Qnc"
    "V^6#bbw$|_1`oMRo2{(?b<Bo#qp^4`$-@eZhw3-$D%YIe;eqc%zkT0@zUYP{_QJ6f%0Wj$spW9P$H5JEkLK$OFae6vgJz{qKpQI&"
    "ovg(Tf$;}WFVJ|7P5_G8fX4P-qD`njo=Fn15V1-5TkE-=@md>D^&4yQ-}yIUPZX7ZZChbm{#_zQi}vC-5iY#N6TXlC&D)s1%Qm}O"
    "ung=4T~3?OP<oaOAvqy6PQ*ok@pDl%<c&^)r|+&cgYKFNJZX)>aY?e9ZsFzBY|AZ|QeGhes}udm4l?3y+JQJ~5|vPF-DOKC_U`&!"
    "<Pw2qcg-`qD>$;dFgVDLG(EjTCXtfl173)$Vgs*7%~5i6Pg|q?rS;JIX^XV?T4$6U7b6?#e4a+Nv`lq*=s7)}HPMf5Q_p=@)_U_v"
    "*2-sQt!^|6WUU#b0uf{tu7|zx9#F>Y2tfi~to^Mm)J~i4tM7&<5I^Q4mM9BktzBNT0`mL>#>d=3#ypqLAQMPu`9@rewv))=*h$Rh"
    "9eHsckKblXS$me9eW2@U8yW`6IEEA^uOP{n#}u4b1ISs|ATJKmIzWfb(Ozoppu38Z&2$ORs(M-0xVU*8iB}@g|10iVoTDhxcz@l~"
    "(=~wscTF;jxD!CgLsTB2P7qL3FbE#%d1VQxfINf)Oag*}f`CE{;c0|Rcm}dTSX3ZH1qIZyR1i?h_i;%`Kw|_oLV^#Vj{BxFo88$g"
    "3NgVy;j6EI&+gf62u^;#PqikQWWV|7hLg0gZ%?+1oVwfWQ|gDRPo1U?R9mSPd@G;IZ{Vk;#&=Z8*z>F(tD*VyZc6Aj7z1tKDA|gW"
    "JV~Cxt(+szzyLZN_2hGPoc3mO=1PrC@s>5oBu|A+V(sLBeBJegc)*_IBeei0v3jC!?VjkY@`l{WH!Oz@U}vbG4yI9bH%x}kaEiQ("
    "n9oJ_`hs+V-LQ~uW4(BaIH`@)_qy&kMwx$0Xk3jCzAy;a_<dmxGF;=kqQ-BL8vg~$M7L5&m(zZ<8hkJqE=Lab;mMkWUU(xSJ_G(i"
    ")7UBHw7Od3`f%5Gv0r;P#-Hz-l1T6Wo7wk_f9zHQEo4{OLjEGkagy2=a){_5S$My6kp0m?9+3{R)(fX8iJ0S`V}0>-`RG3>r#msh"
    "Uxz!{OZ;RVDI%4mKa|1_TFK_{JoH^Z>Qmjxo=4(lC;ncJztFbcd7~BH)?3Z6)z)ve+xld2nK-7tqvqP__e;K(kLHQIQt>Inlvw2h"
    "HiKQuis^jXoqh|sFbJaHL-boSaVN7;8(X3mn?^UV-uyn{iOScL+?7UrT+hTm@4G@9i9EaGPK(e;1bx@#w(m-p_YTFpfR9HnT!mhE"
    "tkOn0$Q#%(noDn|r{QH74ejAL*@GOsQvT}IK&XKC={dHZ9~5h&`m`u>@A7!t3{48|q+^rqq&j3L_lU0bc9LiBq(JUuzuZX)&7wVM"
    "C9Hrup&5LP+CB@N@LY8F(XbI_(=9B8j~4M!Mfy!{@brxvk=U@L75=r4Gie1~eV2MkE6@_{4MF@So{EUCR<<b<l=jMh*g|$AtD<Y@"
    "Ao@SB{=X>!ejsn*POM+EEhjg_S5QPN5GVO!T+|so(|xCBS={zU%_sFUWB4S2zN-o+S))$Eq~%si`3rm^=93dLpR}=)RxNkczy=r!"
    "v2ciNlD~YFL0%;-U=>WHOPQB<6o<6C^xdwZMw)rgMYC|Ew|CYTSfMv4GaWZ5);q6q=^&SdILQ6dL8eIV+H5<>?R5^akKD-}^enst"
    "Bf*4nM93mMUklKGT?Q**EPa-><gsG6mWcTz+K4gB;xC=X7lvtkfz<dbq{i1O<4$D?=J=y*IqNUo%Dq&jJKzyW!qc@2@xBnX@jY@S"
    "ya1EwbIjna#U8DLKGVgF)85z4J4w3+OcHeUft_@--`*XyUlC3hLq$*F5jE;THD7&Py<PRFU-Oswqr5x+Re4oOSCW*&s3*6wYPz1@"
    "CEd!y&<=Bak^GgVMdWp4;anI+=P;FP!mqW&d~z)Iuy;j#<LCISu=kKoWpv)p-6rqn{5*{(^BRfxs}S)ESTFWHU4blY<&y{D3MfIW"
    "&qv>tffF@@<v7V))||(PU0RZ!h3U7gc_O~?xNCcazAJ$EV8d;7D^A3hNW^!R-O5<mtz^hXVma-Lh%Z3I8}MIL_)PRFS-6vE$cL$P"
    "6}yJ_7C&hd^uw;XMuE93q467uz^fHY8M`>T`k*ofTB4vbUWdx~qB2G?l~36`c0H?*-Ac7RNiptZ0V@0w`Tr+dVIDfje*6K^Dr$}H"
    "b$?>8IIY1NAG(tR5qA=p#OhWo77p&Dc9J!A-&Mjl;7&T#?c_7LlOPM<4<0;SFCpHoN!}u@;YCzNKYHQ2g%&kmSKNh0vH5wzrNqhe"
    "5pWV?<D{F7llBrPy%8rX5huTaABIC~IE<-x0eK2fm&L-XVFF#mJiMJasP)$KUEPgaO;5tba#wvX9MF?j&T}KLhup}A>q&pRO|^RA"
    "KqFCX>&a@=lQXC%4}llT<Rmjt9gBzt*)WXGV8FT9h}<>KRTW$5^<N+hUyQ5Iis<S;sB`tfNv70O#)(P?yIXN8;}J~1OUN9u7<DBY"
    "@*tHi!5rUS9MF2{d9Gxmr`f#8lGaE^(kc&2S|>1R1z$;6zAM>rx^84Y%AK5*Ubrn(pmY2;Ze=AoND|?7SWI`aJNO7h{0cqV{kHL)"
    "`Ax!~Mf{-)K)mI<0^C)<;V!WoZi~Afwh<rXE*}h$zAKc4eef7v%R2E}#LwCk{g^A;c+K402srtpmn#9BIGeluj^@sp8JDtK*h#uh"
    "YJ4G##e7mpc90yLBNww{Ti61#sE>6<Jvpuo)AzYX8k5aI7jU{-HITa^r{5rVS?Ra-Cdkjzk-JVQh4OSAlBeqj<gNk8U7IC$l_Cpg"
    ";Z8Eq3+s>rW9U5ALORH+rN*0PReZy5f-XLvWIJ5Fl~4L&J}H%N)w(zu2`e+^&=mSJrYg&=luA9Bg}!SK@t}j8PV?||-7IRfRK47l"
    "ff}Ek&=mQ^*{w9QztwVfE5S*uZY5QAD_fQEN;~B%mW96Sxb$7tPDUULmm_yA#l)CR-XSKkz-+pS_22`=IqgaPge%9`X>Mu~oXiY+"
    ";q^<%3$M^_C74gr9r<LjolpKQxoZ@}!BJ9(lRS+~yobcVdPt|)>`ERlKGts1eW;9m%-Bn?6KCHwxUTQYlRJqHNx#-kt_s<Sbvx&W"
    "VYbFwr)weVNenv3M`<qWz`Kbf+F<=X*C=C}Ipi-pUHc-Qu7Ba_`VuGUiIe0yCfR}*nS(odle9wYOsDG*Cw;_8ZM<IMnq{mqGZX#~"
    "TW*&R"
)

# 2. MicroBooNE Nature 2025 (HEPData 166435) 1D profiled Delta-chi^2 slice vs
#    sin^2(theta_24) on 61 log-spaced points in [1e-4, 0.5] at IceCube 10.7-yr
#    best-fit mass splitting dm2_41 = 3.5 eV^2 (arXiv:2405.08070).
UB_MM_PROF_AT_3P5 = np.array([0.2904, 0.2979, 0.3063, 0.3159, 0.3271, 0.3399, 0.3548, 0.3719, 0.3916, 0.4144, 0.4405, 0.4709, 0.5056, 0.5463, 0.5928, 0.647, 0.7091, 0.7812, 0.8646, 0.9611, 1.0733, 1.2027, 1.3542, 1.5285, 1.7337, 1.9699, 2.2494, 2.5726, 2.9549, 3.4015, 3.9291, 4.5524, 5.2898, 6.1726, 7.2183, 8.4895, 10.0001, 11.8708, 14.1188, 16.9309, 20.3808, 24.7383, 30.2241, 37.236, 46.337, 58.139, 74.0236, 94.9849, 124.449, 164.3115, 223.0051, 306.1438, 433.0547, 624.9425, 930.6271, 1394.6248, 1755.5912, 2007.6815, 2278.0757, 2571.2945, 2884.8646])

# 3. All 28 reactor antineutrino absolute rate measurements (Giunti, Li & Zhang,
#    arXiv:2605.10353 Table II / tab-rex.tex):
#    (name, f235, f238, f239, f241, sigma_exp [1e-43 cm^2/fiss], err_exp, L [m])
REACTOR_EXPS = [
    ("Bugey-4",          0.538, 0.078, 0.328, 0.056, 5.750, 0.084, 15.0),
    ("Rovno91",          0.614, 0.074, 0.274, 0.038, 5.850, 0.170, 18.0),
    ("Rovno88-1I",       0.607, 0.074, 0.277, 0.042, 5.700, 0.387, 18.0),
    ("Rovno88-2I",       0.603, 0.076, 0.276, 0.045, 5.890, 0.387, 17.96),
    ("Rovno88-1S",       0.606, 0.074, 0.277, 0.043, 6.040, 0.444, 18.15),
    ("Rovno88-2S",       0.557, 0.076, 0.313, 0.054, 5.960, 0.440, 25.17),
    ("Rovno88-3S",       0.606, 0.074, 0.274, 0.046, 5.830, 0.410, 18.18),
    ("Bugey-3-15",       0.538, 0.078, 0.328, 0.056, 5.772, 0.251, 15.0),
    ("Bugey-3-40",       0.538, 0.078, 0.328, 0.056, 5.809, 0.257, 40.0),
    ("Bugey-3-95",       0.538, 0.078, 0.328, 0.056, 5.345, 0.909, 95.0),
    ("Gosgen-38",        0.619, 0.067, 0.272, 0.042, 5.989, 0.326, 37.9),
    ("Gosgen-46",        0.584, 0.068, 0.298, 0.050, 6.090, 0.324, 45.9),
    ("Gosgen-65",        0.543, 0.070, 0.329, 0.058, 5.615, 0.399, 64.7),
    ("ILL",              1.000, 0.000, 0.000, 0.000, 5.301, 0.569, 8.76),
    ("Krasnoyarsk87-33", 1.000, 0.000, 0.000, 0.000, 6.200, 0.323, 32.8),
    ("Krasnoyarsk87-92", 1.000, 0.000, 0.000, 0.000, 6.300, 1.280, 92.3),
    ("Krasnoyarsk94-57", 1.000, 0.000, 0.000, 0.000, 6.260, 0.260, 57.3),
    ("Krasnoyarsk99-34", 1.000, 0.000, 0.000, 0.000, 6.390, 0.186, 34.0),
    ("SRP-18",           1.000, 0.000, 0.000, 0.000, 6.293, 0.231, 18.2),
    ("SRP-24",           1.000, 0.000, 0.000, 0.000, 6.729, 0.237, 23.8),
    ("STEREO",           1.000, 0.000, 0.000, 0.000, 6.340, 0.159, 10.0),
    ("Chooz",            0.496, 0.087, 0.351, 0.066, 6.117, 0.191, 1000.0),
    ("Palo Verde",       0.600, 0.070, 0.270, 0.060, 6.253, 0.327, 800.0),
    ("Nucifer",          0.926, 0.008, 0.061, 0.005, 6.666, 0.667, 7.2),
    ("RENO",             0.571, 0.073, 0.300, 0.056, 5.852, 0.097, 411.0),
    ("Double Chooz",     0.520, 0.087, 0.333, 0.060, 5.710, 0.063, 415.0),
    ("DANSS",            0.541, 0.073, 0.332, 0.055, 6.026, 0.243, 11.9),
    ("Daya Bay",         0.564, 0.076, 0.304, 0.056, 5.840, 0.072, 578.0),
]

REACTOR_COR_GROUPS = [
    ([0, 1],           0.014),
    ([2, 3],           0.031),
    ([4, 5, 6],        0.031),
    ([2, 3, 4, 5, 6],  0.022),
    ([7, 8, 9],        0.040),
    ([10, 11, 12],     0.020),
    ([10, 11, 12, 13], 0.038),
    ([14, 15],         0.041),
    ([18, 19],         0.027),
]

# Reactor flux models (arXiv:2605.10353 Table I & inputs/csf-cor-*.tex)
FLUX_MODELS = {
    "HM": (
        np.array([6.740, 10.190, 4.400, 6.100]),
        np.array([0.170,  0.830, 0.130, 0.160]),
        np.array([[1.0, 0.0, 0.943, 0.971],
                  [0.0, 1.0, 0.0,   0.0  ],
                  [0.943, 0.0, 1.0, 0.928],
                  [0.971, 0.0, 0.928, 1.0]]),
    ),
    "EF": (
        np.array([6.290, 10.160, 4.420, 6.230]),
        np.array([0.315,  1.016, 0.221, 0.312]),
        np.eye(4),
    ),
    "KI": (
        np.array([6.410,  9.530, 4.400, 6.100]),
        np.array([0.140,  0.480, 0.130, 0.160]),
        np.array([[1.0, 0.999, 0.943, 0.971],
                  [0.999, 1.0, 0.942, 0.970],
                  [0.943, 0.942, 1.0, 0.928],
                  [0.971, 0.970, 0.928, 1.0]]),
    ),
    "CEA": (
        np.array([6.250, 10.010, 4.480, 6.580]),
        np.array([0.206,  0.320, 0.148, 0.211]),
        np.array([[1.0,      0.000853, 0.000906, 0.000852],
                  [0.000853, 1.0,      0.000565, 0.000531],
                  [0.000906, 0.000565, 1.0,      0.001191],
                  [0.000852, 0.000531, 0.001191, 1.0     ]]),
    ),
}

# 4. Six Gallium source measurements (Cadeddu et al. PRD 2026, arXiv:2507.13103 Table IV)
#    Order: GALLEX Cr1, GALLEX Cr2, SAGE Cr, SAGE Ar, BEST Cr-R1, BEST Cr-R2
GA_DATA = {
    "pn":  ([0.994, 0.847, 0.991, 0.824, 0.825, 0.799],
            [0.115, 0.115, 0.125, 0.099, 0.031, 0.029],
            [0.022, 0.025], (0.013, 0.050)),
    "HeT": ([0.966, 0.823, 0.963, 0.798, 0.802, 0.777],
            [0.112, 0.112, 0.122, 0.096, 0.030, 0.029],
            [0.021, 0.025], (0.031, 0.031)),
    "gs":  ([1.049, 0.894, 1.045, 0.875, 0.870, 0.843],
            [0.121, 0.121, 0.132, 0.105, 0.032, 0.031],
            [0.023, 0.027], (0.0114, 0.0114)),
}
# Excited-state fractions from Cadeddu PRD 2026 Table III:
# 51Cr: 5.28 (gs), 5.57 (p,n), 5.73 (3He,t); 37Ar: 6.32 (gs), 6.71 (p,n), 6.93 (3He,t)
EXC_FRAC = {
    "gs":  (0.0, 0.0),
    "pn":  (5.57 / 5.28 - 1.0, 6.71 / 6.32 - 1.0),
    "HeT": (5.73 / 5.28 - 1.0, 6.93 / 6.32 - 1.0),
}


# 4b. MicroBooNE Nature 2025 (HEPData 166435) normalized 25-bin (0-2.5 GeV,
#     100 MeV/bin) reconstructed energy weights for true CC signal (FC+PC):
W25_BNB_NUE   = np.array([0.00013, 0.00377, 0.01393, 0.02645, 0.04359, 0.05788, 0.06898, 0.06950, 0.07228, 0.07055, 0.06740, 0.06390, 0.05992, 0.05547, 0.04848, 0.04607, 0.03924, 0.03716, 0.03111, 0.02801, 0.02634, 0.02257, 0.01747, 0.01634, 0.01347])
W25_BNB_NUMU  = np.array([0.00009, 0.00172, 0.02861, 0.07551, 0.11542, 0.13295, 0.13337, 0.12184, 0.10072, 0.08061, 0.06134, 0.04468, 0.03152, 0.02183, 0.01477, 0.01075, 0.00725, 0.00498, 0.00365, 0.00270, 0.00187, 0.00139, 0.00102, 0.00081, 0.00061])
W25_NUMI_NUE  = np.array([0.00010, 0.00405, 0.01926, 0.03694, 0.05998, 0.07918, 0.08590, 0.08798, 0.08744, 0.08169, 0.07006, 0.06624, 0.05283, 0.04224, 0.03892, 0.03563, 0.02704, 0.02703, 0.02018, 0.01660, 0.01440, 0.01201, 0.01323, 0.01284, 0.00823])
W25_NUMI_NUMU = np.array([0.00015, 0.00185, 0.03650, 0.08085, 0.10902, 0.11957, 0.11414, 0.10479, 0.09042, 0.07517, 0.06151, 0.04858, 0.03803, 0.02933, 0.02324, 0.01701, 0.01273, 0.00962, 0.00707, 0.00609, 0.00450, 0.00320, 0.00262, 0.00219, 0.00181])


# ==============================================================================
# PART I: ARBITRARY 3+N MASTER INEQUALITIES & POST-MICROBOONE-2025 GLOBAL FIT
# ==============================================================================
print("=" * 78)
print("PART I: ARBITRARY 3+N STERILE NEUTRINO THEOREMS & 2025-2026 GLOBAL DATA")
print("=" * 78)

def random_haar_unitary(d, rng_obj):
    z = (rng_obj.standard_normal((d, d)) + 1j * rng_obj.standard_normal((d, d))) / math.sqrt(2.0)
    q, r = np.linalg.qr(z)
    ph = np.diag(r) / np.abs(np.diag(r))
    return q * ph[np.newaxis, :]

max_v_pt = 0.0
max_v_davg = 0.0
max_v_pavg = 0.0
max_v_sol = 0.0
total_checked = 0

for N_s in [1, 2, 3, 5, 10]:
    d = 3 + N_s
    for _ in range(10000):
        U = random_haar_unitary(d, rng)
        ue = U[0, 3:]
        um = U[1, 3:]
        xe = float(np.sum(np.abs(ue)**2))
        xm = float(np.sum(np.abs(um)**2))
        if xe > 0.99 or xm > 0.99:
            continue
        total_checked += 1
        w = rng.dirichlet(np.ones(5))
        Del = rng.uniform(0.0, 10.0 * math.pi, size=(5, N_s))
        exp_m1 = np.exp(-2j * Del) - 1.0
        P_me  = float(np.sum(w * np.abs(exp_m1 @ (um * np.conj(ue)))**2))
        P_bme = float(np.sum(w * np.abs(exp_m1 @ (np.conj(um) * ue))**2))
        D_e   = float(np.sum(w * (1.0 - np.abs(1.0 + exp_m1 @ (np.abs(ue)**2))**2)))
        D_m   = float(np.sum(w * (1.0 - np.abs(1.0 + exp_m1 @ (np.abs(um)**2))**2)))
        ub = min(
            (xm / (1.0 - xe)) * D_e,
            (xe / (1.0 - xm)) * D_m,
            4.0 * xe * xm,
            math.sqrt((xe * xm / ((1.0 - xe) * (1.0 - xm))) * max(0.0, D_e) * max(0.0, D_m)),
        )
        max_v_pt = max(max_v_pt, P_me - ub, P_bme - ub)
        D_e_avg = 2.0 * xe - xe**2 - float(np.sum(np.abs(ue)**4))
        D_m_avg = 2.0 * xm - xm**2 - float(np.sum(np.abs(um)**4))
        max_v_davg = max(max_v_davg, 2.0 * xe * (1.0 - xe) - D_e_avg, 2.0 * xm * (1.0 - xm) - D_m_avg)
        P_me_avg = float(np.sum(np.abs(ue)**2 * np.abs(um)**2) + np.abs(np.sum(ue * np.conj(um)))**2)
        max_v_pavg = max(max_v_pavg, P_me_avg - 2.0 * xe * xm)
        P_sol_N = (1.0 - xe)**2 * 0.55 + float(np.sum(np.abs(ue)**4))
        P_sol_1 = (1.0 - xe)**2 * 0.55 + xe**2
        max_v_sol = max(max_v_sol, P_sol_N - P_sol_1)

print(f"[1.1] Haar-unitary 3+N theorem verification ({total_checked} matrices across N in {{1,2,3,5,10}}):")
print(f"      Max violation (pointwise/spectrum-avg P_me <= min(...)): {max_v_pt:.3e}")
print(f"      Max violation (averaged D_a >= 2 x_a (1-x_a)):          {max_v_davg:.3e}")
print(f"      Max violation (averaged P_me <= 2 x_e x_m):             {max_v_pavg:.3e}")
print(f"      Max violation (solar P_ee^sol <= 3+1 limit):            {max_v_sol:.3e}")
assert max_v_pt   < 1e-12
assert max_v_davg < 1e-12
assert max_v_pavg < 1e-12
assert max_v_sol  < 1e-12

# Verify exact domain of disappearance ceiling D_e <= 4 x_e (1-x_e) for x_e <= 1/2,
# and explicit 3+2 saturation D_e = 1.0 > 4 x_e (1-x_e) = 0.96 for x_e = 0.6 > 1/2:
xe_gt = 0.6
th_gt = math.acos(-(1.0 - xe_gt) / xe_gt)  # cos(th) = -2/3 -> 1 - 0.6 + 0.3*(e^{i th} + e^{-i th}) = 0
D_gt = 1.0 - abs(1.0 - xe_gt + 0.3 * np.exp(-1j * th_gt) + 0.3 * np.exp(1j * th_gt))**2
print(f"      Disappearance ceiling check: D_e <= 4x(1-x) holds for x<=1/2; at x_e=0.6 (3+2), D_e={D_gt:.6f} > 4x(1-x)={4*xe_gt*(1-xe_gt):.4f}")
assert abs(D_gt - 1.0) < 1e-14

# [1.2] LSND Michel + IBD spectrum unconditional 3+N algebraic ceiling (all N, all CP phases)
E_lsnd = np.linspace(20.0, 52.82, 500)
x_m = E_lsnd / (105.658 / 2.0)
w_lsnd = (x_m**2 * (3.0 - 2.0 * x_m)) * (E_lsnd - 1.293) * np.sqrt(np.maximum(0.0, (E_lsnd - 1.293)**2 - 0.511**2))
w_lsnd /= np.trapezoid(w_lsnd, E_lsnd)
L_lsnd = np.linspace(25.85, 34.15, 25)
dm2_scan = np.geomspace(0.05, 100.0, 600)
s2_lsnd = np.array([
    sum((1.0 / L**2) * np.trapezoid(w_lsnd * np.sin(1.26693 * d * L / E_lsnd)**2, E_lsnd) for L in L_lsnd)
    / sum(1.0 / L**2 for L in L_lsnd)
    for d in dm2_scan
])
s2_max = float(np.max(s2_lsnd))
dm2_lsnd_max = float(dm2_scan[int(np.argmax(s2_lsnd))])
print(f"\n[1.2] Exact LSND Michel+IBD <sin^2(Delta)>_max = {s2_max:.4f} (at dm2 = {dm2_lsnd_max:.3f} eV^2)")
print(f"      Unconditional all-3+N, all-CP-phase product floor: x_e x_mu >= {2.64e-3/(4*s2_max):.3e} (central), {1.83e-3/(4*s2_max):.3e} (-1sigma)")
assert abs(s2_max - 0.8911) < 0.002

P_lsnd_obs, P_lsnd_err = 2.64e-3, 0.81e-3
for lbl, xe_b, xm_b in [
    ("Solar-SSM+KL (x_e=0.025) + MINOS+ (x_mu=0.011)", 0.025, 0.011),
    ("Solar-SSM+KL (x_e=0.025) + NOvA26 (x_mu=0.020)", 0.025, 0.020),
    ("Solar-indep  (x_e=0.044) + MINOS+ (x_mu=0.011)", 0.044, 0.011),
    ("Solar-indep  (x_e=0.044) + NOvA26 (x_mu=0.020)", 0.044, 0.020),
]:
    c_any = 4.0 * xe_b * xm_b * s2_max
    c_avg = 2.0 * xe_b * xm_b
    print(f"      {lbl}: any-dm2 <= {c_any*1e3:.3f}e-3 ({(P_lsnd_obs-c_any)/P_lsnd_err:+.2f}s), "
          f"avg <= {c_avg*1e3:.3f}e-3 ({(P_lsnd_obs-c_avg)/P_lsnd_err:+.2f}s)")

# [1.3a] Restricted MicroBooNE Nature 2025 Two-Beam Bound (Same-Polarity / CP-Conserving /
#        Non-Degenerate Averaged) & Quantification of Splitting x_e Across N>1 States
r_bnb, r_numi = 0.0057, 0.046
delta_bnb_t1 = (557.0 - 628.8) / 628.8
delta_numi_t1 = (2314.0 - 2333.5) / 2333.5
D_e_min_lsnd = 2.64e-3 / r_bnb - 0.05
xe_min_any_cpc = 0.5 * (1.0 - math.sqrt(1.0 - D_e_min_lsnd))
xe_min_avg_inf = 1.0 - math.sqrt(1.0 - D_e_min_lsnd)
D_e_min_1sig = 1.83e-3 / r_bnb - 0.05
xe_min_any_1s = 0.5 * (1.0 - math.sqrt(1.0 - D_e_min_1sig))
print(f"\n[1.3a] Restricted Two-Beam Degeneracy-Breaking Bound (Same-Polarity / CP-Conserving / Averaged):")
print(f"       MicroBooNE Table 1: delta_BNB = {delta_bnb_t1:+.4f}, delta_NuMI = {delta_numi_t1:+.4f}")
print(f"       Assuming <P_mue>_BNB = 2.64e-3 (same polarity / CP-conserving equal-L/E), delta_BNB <= +0.05:")
print(f"         D_e,min = {D_e_min_lsnd:.4f} -> x_e >= {xe_min_any_cpc:.4f} (all spectra, x_e<=1/2); -1sig (1.83e-3): D_e,min={D_e_min_1sig:.4f} -> x_e >= {xe_min_any_1s:.4f}")
print(f"       Non-degenerate averaged regime (Delta_k1, |Delta_kj| >> 1; CP asymmetry = 0):")
print(f"         Splitting x_e across N>1 states INCREASES <D_e>_avg and RELAXES the BNB cancellation floor:")
avg_N_floors = {}
for N_s in [1, 2, 3, 5, 10, 10**9]:
    a_N = 1.0 + 1.0 / N_s
    xe_c = (2.0 - math.sqrt(4.0 - 4.0 * a_N * D_e_min_lsnd)) / (2.0 * a_N)
    xe_1 = (2.0 - math.sqrt(4.0 - 4.0 * a_N * D_e_min_1sig)) / (2.0 * a_N)
    De_044 = 2.0 * 0.044 - a_N * 0.044**2
    De_max = 1.0 - 0.25 * a_N
    nt = "inf" if N_s > 1000 else str(N_s)
    avg_N_floors[nt] = (xe_c, xe_1, De_044, De_max)
    print(f"           N={nt:>3s}: x_e >= {xe_c:.4f} (central) / {xe_1:.4f} (-1s) | <D_e>_avg(0.044)={De_044:.5f}, max(x=0.5)={De_max:.4f}")
assert abs(xe_min_any_cpc - 0.1170) < 0.0005
assert abs(avg_N_floors["1"][0] - 0.2916) < 0.0005
assert abs(avg_N_floors["2"][0] - 0.2556) < 0.0005
assert abs(avg_N_floors["inf"][0] - 0.2339) < 0.0005

# Helper: Construct exact (3+N)x(3+N) unitary matrix with specified sterile sub-rows u_e, u_mu
def build_unitary_3pN(ue_s, um_s):
    N_s = len(ue_s); d = 3 + N_s
    xe = float(np.sum(np.abs(ue_s)**2)); xm = float(np.sum(np.abs(um_s)**2))
    ip_s = np.vdot(ue_s, um_s)
    a0 = np.array([math.sqrt(1.0 - xe), 0.0, 0.0], dtype=complex)
    a1_0 = -ip_s / math.sqrt(1.0 - xe)
    rem = 1.0 - xm - abs(a1_0)**2
    assert rem > 1e-12, f"Not unitary-embeddable: rem={rem}"
    a1 = np.array([a1_0, math.sqrt(rem), 0.0], dtype=complex)
    r0 = np.concatenate([a0, ue_s]); r1 = np.concatenate([a1, um_s])
    M = np.zeros((d, d), dtype=complex)
    M[:, 0] = r0.conj(); M[:, 1] = r1.conj()
    rng_l = np.random.default_rng(12345)
    M[:, 2:] = rng_l.standard_normal((d, d - 2)) + 1j * rng_l.standard_normal((d, d - 2))
    Q, _ = np.linalg.qr(M)
    U = Q.conj().T
    U[0] *= r0[0] / U[0, 0]
    U[1] *= r1[1] / U[1, 1]
    assert np.max(np.abs(U @ U.conj().T - np.eye(d))) < 1e-13
    assert np.max(np.abs(U[0, 3:] - ue_s)) < 1e-13
    assert np.max(np.abs(U[1, 3:] - um_s)) < 1e-13
    return U

def eval_from_U(U, dms, LE, W):
    D = np.zeros((U.shape[0], len(LE)))
    D[3:, :] = 1.26693 * np.outer(dms, LE)
    expD = np.exp(-2j * D)
    P_nu   = float(np.sum(W * np.abs((U[0] * U[1].conj()) @ expD)**2))
    P_nbar = float(np.sum(W * np.abs((U[0].conj() * U[1]) @ expD)**2))
    De     = float(np.sum(W * (1.0 - np.abs((np.abs(U[0])**2) @ expD)**2)))
    Dm     = float(np.sum(W * (1.0 - np.abs((np.abs(U[1])**2) @ expD)**2)))
    return P_nu, P_nbar, De, Dm

# [1.3b] Exact Verification of Reviewer's Single-L/E Unitary 3+2 CP-Violating Counterexample
#        (Compare Maltoni & Schwetz, PRD 76, 093005 (2007), arXiv:0705.0107, Eqs. (5)-(6) & App. A Eq. (A2))
ue_ce = np.array([math.sqrt(0.02), math.sqrt(0.02)], dtype=complex)
um_ce = np.array([math.sqrt(0.02), 1j * math.sqrt(0.02)], dtype=complex)  # delta = -pi/2, phi = +pi/2
U5_ce = build_unitary_3pN(ue_ce, um_ce)
delta_ce = float(np.angle(np.conj(U5_ce[0, 3]) * U5_ce[1, 3] * U5_ce[0, 4] * np.conj(U5_ce[1, 4])))
ph_ce = np.array([0.0, 0.0, 0.0, math.pi / 4.0, 3.0 * math.pi / 4.0])
P_nu_ce   = abs(np.sum(U5_ce[0] * U5_ce[1].conj() * np.exp(-2j * ph_ce)))**2
P_nbar_ce = abs(np.sum(U5_ce[0].conj() * U5_ce[1] * np.exp(-2j * ph_ce)))**2
D_e_ce    = 1.0 - abs(np.sum(np.abs(U5_ce[0])**2 * np.exp(-2j * ph_ce)))**2
D_m_ce    = 1.0 - abs(np.sum(np.abs(U5_ce[1])**2 * np.exp(-2j * ph_ce)))**2
S_e_ce    = 4.0 * (0.02 * math.sin(math.pi/4)**2 + 0.02 * math.sin(3*math.pi/4)**2)
z_e_ce    = 0.5 * (np.exp(-2j * math.pi/4) + np.exp(-2j * 3*math.pi/4))  # = 0
dP_ms_ce  = -16.0 * (0.02 * 0.02) * math.sin(math.pi/4) * math.sin(3*math.pi/4) * math.sin(math.pi/2) * math.sin(delta_ce)
print(f"\n[1.3b] Exact Verification of Unitary 3+2 CP-Violating Counterexample (cf. arXiv:0705.0107):")
print(f"       x_e = x_mu = 0.04, Delta_4 = pi/4, Delta_5 = 3pi/4, delta = {delta_ce/math.pi:+.3f}pi (phi = {-delta_ce/math.pi:+.3f}pi)")
print(f"       ||U5 U5^dag - I||_max = {np.max(np.abs(U5_ce @ U5_ce.conj().T - np.eye(5))):.2e}")
print(f"       P(nu_mu->nu_e) = {P_nu_ce:.3e}, P(nubar_mu->nubar_e) = {P_nbar_ce:.6f}, D_e = D_mu = {D_e_ce:.6f}")
print(f"       Maltoni-Schwetz Eq.(A2) dP_CP = {dP_ms_ce:.6f}; D_e = (1-x_e)S_e ({(1-0.04)*S_e_ce:.4f}) + x_e^2(1-|z_e|^2) ({0.04**2*(1-abs(z_e_ce)**2):.4f})")
assert P_nu_ce < 1e-28
assert abs(P_nbar_ce - 0.0032) < 1e-14
assert abs(D_e_ce - 0.0784) < 1e-14
assert abs(dP_ms_ce - (P_nbar_ce - P_nu_ce)) < 1e-14

# [1.3c] Realistic Separate-nu/nubar L/E-Averaged Analysis (LSND + MicroBooNE HEPData 166435 BNB & NuMI)
E25_ub = np.arange(0.05, 2.50, 0.10)
sub_ub = np.array([-0.0375, -0.0125, 0.0125, 0.0375])
E_ub = (E25_ub[:, None] + sub_ub[None, :]).ravel()
def exp4(w25): return np.repeat(w25 / (4.0 * w25.sum()), 4)
L_bnb_g  = np.linspace(418.5, 468.5, 5)
L_numi_g = np.linspace(600.0, 679.0, 5)
def build_LE(wE, Ls):
    return (Ls[:, None] * 1e-3 / E_ub[None, :]).ravel(), (np.ones((len(Ls), 1)) / len(Ls) * wE[None, :]).ravel()

LE_bm, W_bm = build_LE(exp4(W25_BNB_NUMU),  L_bnb_g)
LE_be, W_be = build_LE(exp4(W25_BNB_NUE),   L_bnb_g)
LE_nm, W_nm = build_LE(exp4(W25_NUMI_NUMU), L_numi_g)
LE_ne, W_ne = build_LE(exp4(W25_NUMI_NUE),  L_numi_g)
E_l_q = np.linspace(20.0, 52.82, 160)
xm_q = E_l_q / (105.658 / 2.0)
wE_lq = (xm_q**2 * (3.0 - 2.0 * xm_q)) * (E_l_q - 1.293) * np.sqrt(np.maximum(0.0, (E_l_q - 1.293)**2 - 0.511**2))
wE_lq /= wE_lq.sum()
L_l_q = np.linspace(25.85, 34.15, 9)
wL_lq = 1.0 / L_l_q**2; wL_lq /= wL_lq.sum()
LE_ls = (L_l_q[:, None] / E_l_q[None, :]).ravel()
W_ls  = (wL_lq[:, None] * wE_lq[None, :]).ravel()

print(f"\n[1.3c] Separate nu/nubar L/E-Averaged Analysis (LSND + MicroBooNE HEPData 166435 BNB & NuMI):")
print(f"       Mean L/E [m/MeV]: LSND={np.sum(W_ls*LE_ls):.3f}, BNB_numu={np.sum(W_bm*LE_bm):.3f}, BNB_nue={np.sum(W_be*LE_be):.3f}, NuMI_numu={np.sum(W_nm*LE_nm):.3f}, NuMI_nue={np.sum(W_ne*LE_ne):.3f}")

# (i) Explicit 5x5 unitary 3+2 CPV benchmarks at reviewer's (x_e=0.044, x_mu=0.020):
bench_044 = [
    ("r_BNB=0.0057, pure nu",          0.0057, 0.046,  0.00, 0.4728, 0.4935, 1.2543, 2.1424, 1.5829*math.pi),
    ("r_BNB=0.0057, 97% nu+3% nubar",  0.0057, 0.046,  0.03, 0.4724, 0.4957, 1.2480, 2.1498, 1.5726*math.pi),
    ("r_eff=0.0074, 97% nu+3% nubar",  0.0074, 0.0648, 0.03, 0.4698, 0.4877, 1.3147, 2.1171, 1.6361*math.pi),
]
print("       Explicit 5x5 unitary 3+2 CPV benchmarks at (x_e=0.044, x_mu=0.020):")
for tag, rb, rn, fnb, fe, fm, dm4, dm5, delta in bench_044:
    ue_s = np.array([math.sqrt(0.044*fe), math.sqrt(0.044*(1-fe))], dtype=complex)
    um_s = np.array([math.sqrt(0.020*fm), math.sqrt(0.020*(1-fm))*np.exp(-1j*delta)], dtype=complex)
    U5 = build_unitary_3pN(ue_s, um_s)
    _, PL, _, _ = eval_from_U(U5, [dm4, dm5], LE_ls, W_ls)
    PnuB, PnbB, _, _ = eval_from_U(U5, [dm4, dm5], LE_bm, W_bm)
    _, _, DeB, _ = eval_from_U(U5, [dm4, dm5], LE_be, W_be)
    PnuN, PnbN, _, _ = eval_from_U(U5, [dm4, dm5], LE_nm, W_nm)
    _, _, DeN, _ = eval_from_U(U5, [dm4, dm5], LE_ne, W_ne)
    dBNB = ((1.0 - fnb)*PnuB + fnb*PnbB) / rb - DeB
    dNuMI = (0.73*PnuN + 0.27*PnbN) / rn - DeN
    print(f"         [{tag:30s}] dm=({dm4:.3f},{dm5:.3f}), del={delta/math.pi:.3f}pi | <Pbar_LSND>={PL*1e3:.3f}e-3, <Pnu_BNB>={PnuB*1e3:.3f}e-3, <De_BNB>={DeB:.4f}, dBNB={dBNB:+.4f}, dNuMI={dNuMI:+.4f}")
    assert dBNB <= 0.0505 and PL > 2.40e-3

bench_044_3p3 = [
    ("3+3 r_BNB=0.0057, pure nu",         0.0057, 0.046, 0.00, [0.43267, 0.43627, 0.13106], [0.45188, 0.42023, 0.12788], [1.2297, 2.1881, 1.8208], [0.0, 1.55612, 1.72645]),
    ("3+3 r_BNB=0.0057, 97% nu+3% nubar", 0.0057, 0.046, 0.03, [0.49366, 0.41634, 0.09000], [0.47747, 0.43322, 0.08930], [2.1709, 1.2184, 1.6369], [0.0, 0.44748, 0.25074]),
]
print("       Explicit 6x6 unitary 3+3 CPV benchmarks at (x_e=0.044, x_mu=0.020):")
for tag, rb, rn, fnb, fe_l, fm_l, dm_l, ph_l in bench_044_3p3:
    fe_a = np.array(fe_l); fe_a /= fe_a.sum()
    fm_a = np.array(fm_l); fm_a /= fm_a.sum()
    dms_a = np.array(dm_l); ph_a = np.array(ph_l) * math.pi
    U6 = build_unitary_3pN(np.sqrt(0.044 * fe_a).astype(complex), (np.sqrt(0.020 * fm_a) * np.exp(-1j * ph_a)).astype(complex))
    _, PL, _, _ = eval_from_U(U6, dms_a, LE_ls, W_ls)
    PnuB, PnbB, _, _ = eval_from_U(U6, dms_a, LE_bm, W_bm)
    _, _, DeB, _ = eval_from_U(U6, dms_a, LE_be, W_be)
    PnuN, PnbN, _, _ = eval_from_U(U6, dms_a, LE_nm, W_nm)
    _, _, DeN, _ = eval_from_U(U6, dms_a, LE_ne, W_ne)
    dBNB = ((1.0 - fnb)*PnuB + fnb*PnbB) / rb - DeB
    dNuMI = (0.73*PnuN + 0.27*PnbN) / rn - DeN
    print(f"         [{tag:34s}] <Pbar_LSND>={PL*1e3:.3f}e-3 ({PL*1e3:.4f}e-3), <Pnu_BNB>={PnuB*1e3:.3f}e-3, <De_BNB>={DeB:.4f}, dBNB={dBNB:+.4f}, dNuMI={dNuMI:+.4f}")
    assert dBNB <= 0.05005
    if fnb == 0.0:
        assert abs(PL * 1e3 - 2.469) < 0.001
    else:
        assert abs(PL * 1e3 - 2.442) < 0.001

# (ii) Exact analytical-reduction 3+1 / 3+2 CPC (delta=0,pi) / 3+2 CPV global minimum x_e solver
#      over wider dm2 in [0.05, 100] eV^2, f_e, f_mu in [0, 1] (vectorized 2-seed DE + exact polish + U5 check):
def _compress_LE_q(LE, W, nbins=240):
    order = np.argsort(LE)
    LEs, Ws = LE[order], W[order]
    cdf = np.cumsum(Ws)
    idx = np.clip(np.searchsorted(np.linspace(0.0, 1.0, nbins + 1), cdf, side="right") - 1, 0, nbins - 1)
    Wc = np.bincount(idx, weights=Ws, minlength=nbins)
    LEc = np.bincount(idx, weights=Ws * LEs, minlength=nbins)
    m = Wc > 0
    return LEc[m] / Wc[m], Wc[m]

LE_ls_f, W_ls_f = _compress_LE_q(LE_ls, W_ls, 240)
LE_nm_pt, W_nm_pt = build_LE(exp4(W25_NUMI_NUMU), np.array([679.0]))
LE_ne_pt, W_ne_pt = build_LE(exp4(W25_NUMI_NUE),  np.array([679.0]))

def exact_min_xe_3p2_shape(fe, fm, dm4, dm5, delta, P_target, xm_max, r_b=0.0057, d_cap=0.05, f_nb=0.03):
    r4, r5 = math.sqrt(fe * fm), math.sqrt((1.0 - fe) * (1.0 - fm))
    d4L, d5L = 1.26693*dm4*LE_ls, 1.26693*dm5*LE_ls
    s4L, s5L = np.sin(d4L), np.sin(d5L)
    A_L = float(np.sum(W_ls * (4*r4**2*s4L**2 + 4*r5**2*s5L**2 + 8*r4*r5*s4L*s5L*np.cos(d5L - d4L + delta))))
    if A_L <= 1e-9: return 1.0, 0.0, 0.0, 0.0, 0.0
    d4B, d5B = 1.26693*dm4*LE_bm, 1.26693*dm5*LE_bm
    s4B, s5B = np.sin(d4B), np.sin(d5B)
    baseB = 4*r4**2*s4B**2 + 4*r5**2*s5B**2
    A_B_nu = float(np.sum(W_bm * (baseB + 8*r4*r5*s4B*s5B*np.cos(d5B - d4B - delta))))
    A_B_nb = float(np.sum(W_bm * (baseB + 8*r4*r5*s4B*s5B*np.cos(d5B - d4B + delta))))
    A_B = (1.0 - f_nb)*A_B_nu + f_nb*A_B_nb
    xe1 = P_target / (xm_max * A_L)
    D_req = P_target * (A_B / A_L) / r_b - d_cap
    d4E, d5E = 1.26693*dm4*LE_be, 1.26693*dm5*LE_be
    s4E2 = float(np.sum(W_be * np.sin(d4E)**2))
    s5E2 = float(np.sum(W_be * np.sin(d5E)**2))
    s54E2 = float(np.sum(W_be * np.sin(d5E - d4E)**2))
    a1 = 4.0 * (fe*s4E2 + (1.0 - fe)*s5E2)
    a2 = a1 - 4.0 * fe * (1.0 - fe) * s54E2
    if D_req <= 0.0:
        xe2 = 0.0
    else:
        disc = a1*a1 - 4.0*a2*D_req
        if disc < 0.0: return 1.0, 0.0, 0.0, 0.0, 0.0
        xe2 = (a1 - math.sqrt(disc)) / (2.0 * a2) if abs(a2) > 1e-12 else D_req / a1
    xe = max(xe1, xe2)
    if xe >= 0.5: return 1.0, 0.0, 0.0, 0.0, 0.0
    xm = P_target / (xe * A_L)
    if xm > xm_max + 1e-12: return 1.0, 0.0, 0.0, 0.0, 0.0
    ip2 = xe * xm * (r4**2 + r5**2 + 2.0 * r4 * r5 * math.cos(delta))
    if ip2 > (1.0 - xe) * (1.0 - xm) - 1e-10: return 1.0, 0.0, 0.0, 0.0, 0.0
    De_B = a1*xe - a2*xe**2
    return xe, xm, P_target*(A_B_nu/A_L), De_B, P_target*(A_B/A_L)/r_b - De_B

def solve_exact_3p2(P_target, xm_max, is_cpc=False, r_b=0.0057, d_cap=0.05, f_nb=0.03):
    deltas = [0.0, math.pi] if is_cpc else [None]
    best_x = None; best_f = 999.0; best_del = 0.0
    for dfix in deltas:
        def obj_vec(X):
            fe, fm, ld4, ld5 = X[0], X[1], X[2], X[3]
            delta = np.full_like(fe, dfix) if dfix is not None else X[4]
            dm4, dm5 = 10.0**ld4, 10.0**ld5
            r4 = np.sqrt(fe * fm); r5 = np.sqrt((1.0 - fe) * (1.0 - fm))
            d4L = 1.26693 * dm4[:, None] * LE_ls_f[None, :]; d5L = 1.26693 * dm5[:, None] * LE_ls_f[None, :]
            s4L = np.sin(d4L); s5L = np.sin(d5L)
            A_L = (4*(r4**2)[:,None]*s4L**2 + 4*(r5**2)[:,None]*s5L**2 + 8*(r4*r5)[:,None]*s4L*s5L*np.cos(d5L - d4L + delta[:,None])) @ W_ls_f
            d4B = 1.26693 * dm4[:, None] * LE_bm[None, :]; d5B = 1.26693 * dm5[:, None] * LE_bm[None, :]
            s4B = np.sin(d4B); s5B = np.sin(d5B)
            bB = 4*(r4**2)[:,None]*s4B**2 + 4*(r5**2)[:,None]*s5B**2
            A_B = ((1.0-f_nb)*(bB + 8*(r4*r5)[:,None]*s4B*s5B*np.cos(d5B-d4B-delta[:,None]))
                   + f_nb*(bB + 8*(r4*r5)[:,None]*s4B*s5B*np.cos(d5B-d4B+delta[:,None]))) @ W_bm
            d4E = 1.26693 * dm4[:, None] * LE_be[None, :]; d5E = 1.26693 * dm5[:, None] * LE_be[None, :]
            a1 = 4.0 * (fe[:,None]*np.sin(d4E)**2 + (1.0-fe)[:,None]*np.sin(d5E)**2) @ W_be
            a2 = a1 - 4.0 * (fe*(1.0-fe)) * (np.sin(d5E - d4E)**2 @ W_be)
            valid = A_L > 1e-9
            xe1 = np.where(valid, P_target / (xm_max * np.maximum(A_L, 1e-30)), 1.0)
            D_req = np.where(valid, P_target * (A_B / np.maximum(A_L, 1e-30)) / r_b - d_cap, 1.0)
            disc = a1*a1 - 4.0*a2*D_req
            ok_d = valid & ((D_req <= 0.0) | (disc >= 0.0))
            xe2 = np.where(D_req <= 0.0, 0.0,
                  np.where(ok_d, np.where(np.abs(a2) > 1e-12, (a1 - np.sqrt(np.maximum(0.0, disc))) / (2.0 * np.where(np.abs(a2)>1e-12, a2, 1.0)), D_req / np.maximum(a1, 1e-30)), 1.0))
            xe = np.maximum(xe1, xe2)
            xm = np.where(valid & (xe > 0) & (xe < 0.5), P_target / (np.maximum(xe, 1e-30) * np.maximum(A_L, 1e-30)), 1.0)
            ip2 = xe * xm * (r4**2 + r5**2 + 2.0 * r4 * r5 * np.cos(delta))
            ok = ok_d & (xe < 0.5) & (xm <= xm_max + 1e-12) & (ip2 <= (1.0 - xe)*(1.0 - xm) - 1e-10)
            return np.where(ok, xe, 1.0)
        def obj_ex(x):
            fe, fm, ld4, ld5 = x[:4]
            delta = dfix if dfix is not None else x[4]
            return exact_min_xe_3p2_shape(fe, fm, 10.0**ld4, 10.0**ld5, delta, P_target, xm_max, r_b, d_cap, f_nb)[0]
        bnds = [(0.0001, 0.9999), (0.0001, 0.9999), (-1.301, 2.0), (-1.301, 2.0)] + ([] if dfix is not None else [(0.0, 2*math.pi)])
        cand_x = None; cand_f = 999.0
        for sd in (42, 101):
            r = differential_evolution(obj_vec, bnds, seed=sd, maxiter=130, popsize=14, tol=1e-7, polish=False, vectorized=True, updating="deferred")
            if r.fun < cand_f:
                cand_f = float(r.fun); cand_x = r.x
        res2 = minimize(obj_ex, cand_x, method="Nelder-Mead", bounds=bnds, options={"xatol": 1e-8, "fatol": 1e-9, "maxiter": 2000})
        x = res2.x if res2.fun <= obj_ex(cand_x) else cand_x
        val = obj_ex(x)
        if val < best_f:
            best_f = val; best_x = x; best_del = dfix if dfix is not None else float(x[4] % (2*math.pi))
    fe, fm, ld4, ld5 = float(best_x[0]), float(best_x[1]), float(best_x[2]), float(best_x[3])
    delta = best_del
    dm4, dm5 = 10.0**ld4, 10.0**ld5
    xe, xm, PnuB, DeB, dBNB = exact_min_xe_3p2_shape(fe, fm, dm4, dm5, delta, P_target, xm_max, r_b, d_cap, f_nb)
    # Cross-check with explicit 5x5 unitary matrix U5!
    ue_s = np.array([math.sqrt(xe*fe), math.sqrt(xe*(1-fe))], dtype=complex)
    um_s = np.array([math.sqrt(xm*fm), math.sqrt(xm*(1-fm))*np.exp(-1j*delta)], dtype=complex)
    U5 = build_unitary_3pN(ue_s, um_s)
    _, PL_u, _, _ = eval_from_U(U5, [dm4, dm5], LE_ls, W_ls)
    PnuB_u, PnbB_u, _, _ = eval_from_U(U5, [dm4, dm5], LE_bm, W_bm)
    _, _, DeB_u, _ = eval_from_U(U5, [dm4, dm5], LE_be, W_be)
    PnuN_u, PnbN_u, _, _ = eval_from_U(U5, [dm4, dm5], LE_nm, W_nm)
    _, _, DeN_u, _ = eval_from_U(U5, [dm4, dm5], LE_ne, W_ne)
    PnuN_pt, PnbN_pt, _, _ = eval_from_U(U5, [dm4, dm5], LE_nm_pt, W_nm_pt)
    _, _, DeN_pt, _ = eval_from_U(U5, [dm4, dm5], LE_ne_pt, W_ne_pt)
    assert abs(PL_u - P_target) / P_target < 1e-6
    assert abs(DeB_u - DeB) < 1e-6
    r_n = 0.046 if abs(r_b - 0.0057) < 1e-4 else 0.0648
    dNuMI = (0.73*PnuN_u + 0.27*PnbN_u) / r_n - DeN_u
    dNuMI_pt = (0.73*PnuN_pt + 0.27*PnbN_pt) / r_n - DeN_pt
    assert abs(dNuMI - dNuMI_pt) < 0.012, f"NuMI baseline sensitivity {dNuMI} vs {dNuMI_pt}"
    return xe, xm, dm4, dm5, delta, PnuB_u, DeB_u, dBNB, dNuMI, abs(dNuMI - dNuMI_pt)

def solve_exact_3p1(P_target, r_b=0.0057, d_cap=0.05):
    dm_sc = np.geomspace(0.1, 100.0, 1000)
    r_n = 0.046 if abs(r_b - 0.0057) < 1e-4 else 0.0648
    best = (1.0,)
    for d in dm_sc:
        sL  = float(np.sum(W_ls * np.sin(1.26693*d*LE_ls)**2))
        sBm = float(np.sum(W_bm * np.sin(1.26693*d*LE_bm)**2))
        sBe = float(np.sum(W_be * np.sin(1.26693*d*LE_be)**2))
        sNm = float(np.sum(W_nm * np.sin(1.26693*d*LE_nm)**2))
        sNe = float(np.sum(W_ne * np.sin(1.26693*d*LE_ne)**2))
        if sL < 1e-6 or sBe < 1e-6: continue
        PB = P_target * (sBm / sL); Dreq = PB / r_b - d_cap
        if Dreq <= 0: xe = 0.0
        elif Dreq / sBe >= 1.0: continue
        else: xe = 0.5 * (1.0 - math.sqrt(1.0 - Dreq / sBe))
        xm = P_target / (4.0 * max(xe, 1e-9) * sL)
        if xm > 0.5: continue
        dN = (P_target * sNm / sL) / r_n - 4.0*xe*(1.0 - xe)*sNe
        if xe < best[0]: best = (xe, xm, d, PB, 4.0*xe*(1.0 - xe)*sBe, dN)
    return best

print("       Separate-L/E minimum x_e floors (97% nu + 3% nubar BNB, verified with exact 5x5 unitary U):")
cpv_store = {}
dnumi_store = {}
max_pt_shift_cpv, max_pt_shift_cpc = 0.0, 0.0
for P_target, plbl in [(2.64e-3, "LSND central (2.64e-3)"), (1.83e-3, "LSND -1sigma (1.83e-3)")]:
    for r_b, d_cap, rtag in [
        (0.0057, 0.05,  "r_BNB=0.0057, dBNB<=+0.05"),
        (0.0057, 0.008, "r_BNB=0.0057, dBNB<=+0.008"),
        (0.0074, 0.05,  "r_eff=0.0074, dBNB<=+0.05"),
    ]:
        print(f"       --- {plbl} | {rtag} ---")
        b1 = solve_exact_3p1(P_target, r_b, d_cap)
        print(f"         3+1 (exact 1D scan)        : min x_e={b1[0]:.4f} (xm={b1[1]:.4f}, dm2={b1[2]:.2f}) | PB={b1[3]*1e3:.3f}e-3, DeB={b1[4]:.4f}, dNuMI={b1[5]:+.4f}")
        cpv_store[(plbl[:12], rtag, "3+1")] = b1[0]
        cases = [("3+2 CPC (xm<=0.50)", 0.50, True),
                 ("3+2 CPV (MINOS+ xm<=0.011)", 0.011, False),
                 ("3+2 CPV (NOvA26 xm<=0.020)", 0.020, False),
                 ("3+2 CPV (xm<=0.500)", 0.500, False)]
        for mlbl, xm_m, cpc in cases:
            xe, xm, dm4, dm5, delta, PnuB, DeB, dBNB, dNuMI, pt_sh = solve_exact_3p2(P_target, xm_m, cpc, r_b, d_cap, 0.03)
            if cpc:
                max_pt_shift_cpc = max(max_pt_shift_cpc, pt_sh)
            else:
                max_pt_shift_cpv = max(max_pt_shift_cpv, pt_sh)
            alg = P_target / (4.0 * s2_max * xm_m)
            cpv_store[(plbl[:12], rtag, mlbl)] = xe
            dnumi_store[(plbl[:12], rtag, mlbl)] = dNuMI
            print(f"         {mlbl:27s}: min x_e={xe:.4f} (alg={alg:.4f}, xm={xm:.4f}) | PnuB={PnuB*1e3:.3f}e-3, DeB={DeB:.4f}, dBNB={dBNB:+.4f}, dNuMI={dNuMI:+.4f}")
print(f"       NuMI point-target (L=679 m) vs decay-pipe ([600,679] m) max |ddelta_NuMI|: CPV={max_pt_shift_cpv:.4f}, CPC={max_pt_shift_cpc:.4f}")
assert max_pt_shift_cpv <= 0.0020 and max_pt_shift_cpc <= 0.0065

# Assert key separate-L/E findings:
assert cpv_store[("LSND central", "r_BNB=0.0057, dBNB<=+0.05", "3+1")] > 0.145
assert abs(cpv_store[("LSND central", "r_BNB=0.0057, dBNB<=+0.05", "3+2 CPC (xm<=0.50)")] - 0.1090) < 0.001
assert abs(cpv_store[("LSND central", "r_eff=0.0074, dBNB<=+0.05", "3+2 CPC (xm<=0.50)")] - 0.0765) < 0.001
assert cpv_store[("LSND central", "r_BNB=0.0057, dBNB<=+0.05", "3+2 CPV (xm<=0.500)")] < 0.010
assert cpv_store[("LSND central", "r_BNB=0.0057, dBNB<=+0.05", "3+2 CPV (NOvA26 xm<=0.020)")] < 0.050
assert cpv_store[("LSND -1sigma", "r_BNB=0.0057, dBNB<=+0.05", "3+2 CPV (NOvA26 xm<=0.020)")] < 0.035

# (iii) Simultaneous MicroBooNE NuMI constraint quantification (Table 1 constrained vs unconstrained errors):
#       BNB: pred=628.8 (FC 399.9, PC 228.9), data=557, stat=3.99%, const_syst=4.5%/5.5% -> 4.86% (tot 6.29%); unconst_syst=16.3%/15.8% -> 16.12% (tot 16.60%)
#       NuMI: pred=2333.5 (FC 1525.7, PC 807.8), data=2314, stat=2.07%, const_syst=5.8%/5.9% -> 5.83% (tot 6.19%); unconst_syst=26.4%/25.2% -> 25.98% (tot 26.07%)
sig_bnb_c  = math.hypot(math.sqrt(628.8)/628.8,   (399.9*0.045 + 228.9*0.055)/628.8)
sig_numi_c = math.hypot(math.sqrt(2333.5)/2333.5, (1525.7*0.058 + 807.8*0.059)/2333.5)
sig_numi_u = math.hypot(math.sqrt(2333.5)/2333.5, (1525.7*0.264 + 807.8*0.252)/2333.5)
numi_2s_lo = delta_numi_t1 - 2.0 * sig_numi_c
print(f"       MicroBooNE Table 1 total constrained fractional errors: BNB={sig_bnb_c*100:.2f}%, NuMI={sig_numi_c*100:.2f}% (unconstrained NuMI={sig_numi_u*100:.2f}%)")
print(f"       NuMI constrained -2sigma lower bound: delta_NuMI >= {numi_2s_lo:+.4f} (obs {delta_numi_t1:+.4f})")
dN_minos_min = dnumi_store[("LSND central", "r_BNB=0.0057, dBNB<=+0.05", "3+2 CPV (MINOS+ xm<=0.011)")]
z_minos_min = (dN_minos_min - delta_numi_t1) / sig_numi_c
dN_32_008 = dnumi_store[("LSND central", "r_BNB=0.0057, dBNB<=+0.008", "3+2 CPV (xm<=0.500)")]
z_32_008 = (dN_32_008 - delta_numi_t1) / sig_numi_c
print(f"       NuMI tension at min-x_e MINOS+ central (x_e=0.0784): dNuMI={dN_minos_min:+.4f} ({z_minos_min:+.4f}s -> {z_minos_min:+.2f}s constrained)")
print(f"       NuMI tension at unconstrained 3+2 CPV (dBNB<=+0.008): dNuMI={dN_32_008:+.4f} ({z_32_008:+.2f}s constrained)")

def max_dNuMI_3p2_check(Pt, xm_max, r_b=0.0057, d_cap=0.05, f_nb=0.03):
    r_n = 0.046
    def obj(X):
        fe, fm, ld4, ld5, delta = X[0], X[1], X[2], X[3], X[4]
        dm4, dm5 = 10.0**ld4, 10.0**ld5
        r4 = np.sqrt(fe * fm); r5 = np.sqrt((1.0 - fe)*(1.0 - fm))
        d4L = 1.26693 * dm4[:, None] * LE_ls_f[None, :]; d5L = 1.26693 * dm5[:, None] * LE_ls_f[None, :]
        s4L = np.sin(d4L); s5L = np.sin(d5L)
        A_L = (4*(r4**2)[:,None]*s4L**2 + 4*(r5**2)[:,None]*s5L**2 + 8*(r4*r5)[:,None]*s4L*s5L*np.cos(d5L - d4L + delta[:,None])) @ W_ls_f
        d4B = 1.26693 * dm4[:, None] * LE_bm[None, :]; d5B = 1.26693 * dm5[:, None] * LE_bm[None, :]
        s4B = np.sin(d4B); s5B = np.sin(d5B)
        bB = 4*(r4**2)[:,None]*s4B**2 + 4*(r5**2)[:,None]*s5B**2
        A_B = ((1.0-f_nb)*(bB + 8*(r4*r5)[:,None]*s4B*s5B*np.cos(d5B-d4B-delta[:,None])) + f_nb*(bB + 8*(r4*r5)[:,None]*s4B*s5B*np.cos(d5B-d4B+delta[:,None]))) @ W_bm
        d4E = 1.26693 * dm4[:, None] * LE_be[None, :]; d5E = 1.26693 * dm5[:, None] * LE_be[None, :]
        a1 = 4.0 * (fe[:,None]*np.sin(d4E)**2 + (1.0-fe)[:,None]*np.sin(d5E)**2) @ W_be
        a2 = a1 - 4.0 * (fe*(1.0-fe)) * (np.sin(d5E - d4E)**2 @ W_be)
        valid = A_L > 1e-9
        xe1 = np.where(valid, Pt / (xm_max * np.maximum(A_L, 1e-30)), 1.0)
        D_req = np.where(valid, Pt * (A_B / np.maximum(A_L, 1e-30)) / r_b - d_cap, 1.0)
        disc = a1*a1 - 4.0*a2*D_req
        ok_d = valid & ((D_req <= 0.0) | (disc >= 0.0))
        xe2 = np.where(D_req <= 0.0, 0.0, np.where(ok_d, np.where(np.abs(a2)>1e-12, (a1 - np.sqrt(np.maximum(0.0, disc)))/(2.0*np.where(np.abs(a2)>1e-12,a2,1.0)), D_req/np.maximum(a1,1e-30)), 1.0))
        xe = np.maximum(xe1, xe2)
        xm = np.where(valid & (xe > 0) & (xe <= 0.25), Pt / (np.maximum(xe,1e-30)*np.maximum(A_L,1e-30)), 1.0)
        ip2 = xe * xm * (r4**2 + r5**2 + 2.0 * r4 * r5 * np.cos(delta))
        ok = ok_d & (xe <= 0.25) & (xm <= xm_max + 1e-12) & (ip2 <= (1.0 - xe)*(1.0 - xm) - 1e-10)
        d4N = 1.26693 * dm4[:, None] * LE_nm[None, :]; d5N = 1.26693 * dm5[:, None] * LE_nm[None, :]
        s4N = np.sin(d4N); s5N = np.sin(d5N)
        bN = 4*(r4**2)[:,None]*s4N**2 + 4*(r5**2)[:,None]*s5N**2
        A_N = (0.73*(bN + 8*(r4*r5)[:,None]*s4N*s5N*np.cos(d5N-d4N-delta[:,None])) + 0.27*(bN + 8*(r4*r5)[:,None]*s4N*s5N*np.cos(d5N-d4N+delta[:,None]))) @ W_nm
        d4NE = 1.26693 * dm4[:, None] * LE_ne[None, :]; d5NE = 1.26693 * dm5[:, None] * LE_ne[None, :]
        an1 = 4.0 * (fe[:,None]*np.sin(d4NE)**2 + (1.0-fe)[:,None]*np.sin(d5NE)**2) @ W_ne
        an2 = an1 - 4.0 * (fe*(1.0-fe)) * (np.sin(d5NE - d4NE)**2 @ W_ne)
        DeN = an1*xe - an2*xe**2
        dNuMI = Pt * (A_N / np.maximum(A_L, 1e-30)) / r_n - DeN
        return np.where(ok, -dNuMI, 10.0)
    def obj_ex(x):
        fe, fm, ld4, ld5, delta = x
        if not (0.0001<=fe<=0.9999 and 0.0001<=fm<=0.9999 and -1.301<=ld4<=2.0 and -1.301<=ld5<=2.0):
            return 10.0
        dm4, dm5 = 10.0**ld4, 10.0**ld5
        xe, xm, _, _, _ = exact_min_xe_3p2_shape(fe, fm, dm4, dm5, delta, Pt, xm_max, r_b, d_cap, f_nb)
        if xe > 0.25 or xe <= 0.0 or xm <= 0.0:
            return 10.0
        r4, r5 = math.sqrt(fe * fm), math.sqrt((1.0 - fe)*(1.0 - fm))
        d4L, d5L = 1.26693*dm4*LE_ls, 1.26693*dm5*LE_ls
        s4L, s5L = np.sin(d4L), np.sin(d5L)
        A_L = float(np.sum(W_ls*(4*r4**2*s4L**2 + 4*r5**2*s5L**2 + 8*r4*r5*s4L*s5L*np.cos(d5L-d4L+delta))))
        d4N, d5N = 1.26693*dm4*LE_nm, 1.26693*dm5*LE_nm
        s4N, s5N = np.sin(d4N), np.sin(d5N)
        bN = 4*r4**2*s4N**2 + 4*r5**2*s5N**2
        A_N = float(np.sum(W_nm*(0.73*(bN + 8*r4*r5*s4N*s5N*np.cos(d5N-d4N-delta)) + 0.27*(bN + 8*r4*r5*s4N*s5N*np.cos(d5N-d4N+delta)))))
        d4NE, d5NE = 1.26693*dm4*LE_ne, 1.26693*dm5*LE_ne
        an1 = 4.0*float(np.sum(W_ne*(fe*np.sin(d4NE)**2 + (1.0-fe)*np.sin(d5NE)**2)))
        an2 = an1 - 4.0*fe*(1.0-fe)*float(np.sum(W_ne*np.sin(d5NE-d4NE)**2))
        DeN = an1*xe - an2*xe**2
        return -(Pt * (A_N / A_L) / r_n - DeN)
    bnds = [(0.0001, 0.9999), (0.0001, 0.9999), (-1.301, 2.0), (-1.301, 2.0), (0.0, 2*math.pi)]
    bnds_hi = [(0.0001, 0.9999), (0.0001, 0.9999), (0.30, 1.18), (0.30, 1.18), (0.0, 2*math.pi)]
    cands = []
    for sd, b in [(42, bnds), (101, bnds), (202, bnds), (303, bnds_hi)]:
        r = differential_evolution(obj, b, seed=sd, maxiter=160, popsize=15, tol=1e-7, polish=False, vectorized=True, updating="deferred")
        cands.append(r.x)
    best_x, best_f = None, 10.0
    for x0 in cands:
        res2 = minimize(obj_ex, x0, method="Nelder-Mead", bounds=bnds, options={"xatol": 1e-8, "fatol": 1e-9, "maxiter": 2500})
        if res2.fun < best_f:
            best_f = float(res2.fun); best_x = res2.x
    fe, fm, dm4, dm5, delta = float(best_x[0]), float(best_x[1]), 10.0**float(best_x[2]), 10.0**float(best_x[3]), float(best_x[4])
    xe, xm, _, _, dBNB = exact_min_xe_3p2_shape(fe, fm, dm4, dm5, delta, Pt, xm_max, r_b, d_cap, f_nb)
    U5 = build_unitary_3pN(np.array([math.sqrt(xe*fe), math.sqrt(xe*(1-fe))], dtype=complex),
                           np.array([math.sqrt(xm*fm), math.sqrt(xm*(1-fm))*np.exp(-1j*delta)], dtype=complex))
    PnuN, PnbN, _, _ = eval_from_U(U5, [dm4, dm5], LE_nm, W_nm)
    _, _, DeN, _ = eval_from_U(U5, [dm4, dm5], LE_ne, W_ne)
    dNuMI = (0.73*PnuN + 0.27*PnbN) / r_n - DeN
    assert xe <= 0.25 + 1e-9, f"Exceeded x_e<=0.25: {xe}"
    assert dBNB <= d_cap + 1e-6, f"Exceeded dBNB cap: {dBNB}"
    return dNuMI, xe, (dNuMI - delta_numi_t1) / sig_numi_c

max_numi_store = {}
for plbl, Pt in [("LSND central", 2.64e-3), ("LSND -1sigma", 1.83e-3)]:
    for mlbl, xmm in [("MINOS+ xm<=0.011", 0.011), ("NOvA26 xm<=0.020", 0.020)]:
        dNm, xem, zm = max_dNuMI_3p2_check(Pt, xmm)
        max_numi_store[(plbl, mlbl)] = (dNm, xem, zm)
        print(f"       Least-negative NuMI in 3+2 CPV ({plbl}, {mlbl}, x_e<=0.25): max dNuMI={dNm:+.4f} ({dNm:+.5f}, {zm:+.2f}s constrained) at x_e={xem:.4f}")
assert max_numi_store[("LSND central", "MINOS+ xm<=0.011")][0] < numi_2s_lo
assert max_numi_store[("LSND -1sigma", "NOvA26 xm<=0.020")][0] > -0.0565

# (iv) Explicit 6x6 unitary 3+3 CPV optima & comparison with 3+2 CPV:
#      Unconstrained x_mu<=0.50: 3+3 sharply beats 3+2 (0.0026 vs 0.0063 at +0.05; 0.0069 vs 0.0268 at +0.008)!
#      External x_mu-constrained (MINOS+/NOvA26): 3+3 barely improves on 3+2 (NOvA26: 0.0479 vs 0.0480; MINOS+: 0.0784/0.0528 vs 0.0784/0.0528).
bench_3p3 = [
    ("3+3 CPV unconst (dBNB<=+0.05, xm=0.50)",   2.64e-3, 0.50,  [0.40392, 0.35724, 0.23884], [0.40808, 0.36449, 0.22743], [0.9174, 1.8336, 2.5872], [0.0, 1.54173, 1.16148]),
    ("3+3 CPV unconst (dBNB<=+0.008, xm=0.50)",  2.64e-3, 0.50,  [0.15864, 0.48178, 0.35958], [0.52948, 0.12980, 0.34072], [0.8043, 2.1656, 1.5785], [0.0, 0.78671, 1.44682]),
    ("3+3 CPV low-app (xm=0.25, Pnu/PL=0.015)",  2.64e-3, 0.25,  [0.21878, 0.36563, 0.41559], [0.21878, 0.36563, 0.41559], [1.6020, 1.0880, 0.4290], [0.0, 0.67900, 1.25100]),
    ("3+3 CPV MINOS+  (central, xm=0.011)",      2.64e-3, 0.011, [0.53800, 0.45813, 0.00387], [0.52167, 0.47433, 0.00400], [2.0978, 1.3611, 1.3662], [0.0, 0.32643, 0.32320]),
    ("3+3 CPV MINOS+  (-1sigma, xm=0.011)",      1.83e-3, 0.011, [0.53393, 0.00068, 0.46539], [0.52025, 0.00072, 0.47903], [2.0678, 1.4082, 1.3963], [0.0, 0.28075, 0.29179]),
    ("3+3 CPV NOvA26  (central, xm=0.020)",      2.64e-3, 0.020, [0.27727, 0.43845, 0.28428], [0.26905, 0.46052, 0.27042], [1.9713, 1.2303, 2.2855], [0.0, 0.35241, 1.85933]),
]
print("       Explicit 6x6 unitary 3+3 CPV benchmarks (exact LSND target):")
b33_store = {}
for tag, Pt_33, xm_33, fe_l, fm_l, dm_l, ph_l in bench_3p3:
    fe_a = np.array(fe_l); fe_a /= fe_a.sum()
    fm_a = np.array(fm_l); fm_a /= fm_a.sum()
    dms_a = np.array(dm_l); ph_a = np.array(ph_l) * math.pi
    U6_t = build_unitary_3pN(np.sqrt(0.01 * fe_a).astype(complex), (np.sqrt(xm_33 * fm_a) * np.exp(-1j * ph_a)).astype(complex))
    _, PL_t, _, _ = eval_from_U(U6_t, dms_a, LE_ls, W_ls)
    xe_33 = 0.01 * (Pt_33 / PL_t)
    U6 = build_unitary_3pN(np.sqrt(xe_33 * fe_a).astype(complex), (np.sqrt(xm_33 * fm_a) * np.exp(-1j * ph_a)).astype(complex))
    _, PL_33, _, _ = eval_from_U(U6, dms_a, LE_ls, W_ls)
    PnuB_33, PnbB_33, _, _ = eval_from_U(U6, dms_a, LE_bm, W_bm)
    _, _, DeB_33, _ = eval_from_U(U6, dms_a, LE_be, W_be)
    PnuN_33, PnbN_33, _, _ = eval_from_U(U6, dms_a, LE_nm, W_nm)
    _, _, DeN_33, _ = eval_from_U(U6, dms_a, LE_ne, W_ne)
    dBNB_33  = (0.97*PnuB_33 + 0.03*PnbB_33) / 0.0057 - DeB_33
    dNuMI_33 = (0.73*PnuN_33 + 0.27*PnbN_33) / 0.046  - DeN_33
    b33_store[tag] = xe_33
    print(f"         [{tag:40s}] x_e={xe_33:.4f}, x_mu={xm_33:.3f} | <Pbar_LSND>={PL_33*1e3:.4f}e-3, <Pnu_BNB>={PnuB_33*1e3:.4f}e-3 (rat={PnuB_33/PL_33:.4f}), DeB={DeB_33:.4f}, dBNB={dBNB_33:+.4f}, dNuMI={dNuMI_33:+.4f}")
    assert abs(PL_33 - Pt_33) < 1e-6 and dBNB_33 <= 0.0505
assert abs(b33_store["3+3 CPV MINOS+  (central, xm=0.011)"] - 0.0784) < 0.0005
assert abs(b33_store["3+3 CPV MINOS+  (-1sigma, xm=0.011)"] - 0.0528) < 0.0005
assert abs(b33_store["3+3 CPV NOvA26  (central, xm=0.020)"] - 0.0479) < 0.0005

# [1.4] Reactor Antineutrino Anomaly reproduction (Giunti, Li & Zhang arXiv:2605.10353 Table I)
print("\n[1.4] Reactor Antineutrino Anomaly (28 measurements, Giunti et al. arXiv:2605.10353 Table I):")
F_mat = np.array([[e[1], e[2], e[3], e[4]] for e in REACTOR_EXPS])
sig_exp = np.array([e[5] for e in REACTOR_EXPS])
err_exp = np.array([e[6] for e in REACTOR_EXPS])
V_exp_sig = np.diag(err_exp**2)
for grp, frac in REACTOR_COR_GROUPS:
    for i in grp:
        for j in grp:
            if i != j:
                V_exp_sig[i, j] += (frac**2) * sig_exp[i] * sig_exp[j]

raa_out = {}
for mname, (s_iso, e_iso, cor_iso) in FLUX_MODELS.items():
    s_th = F_mat @ s_iso
    V_th = F_mat @ (np.outer(e_iso, e_iso) * cor_iso) @ F_mat.T
    def make_chi2_fn(sth_loc, Vth_loc):
        def fn(Rb):
            V = V_exp_sig + (Rb**2) * Vth_loc
            d = sig_exp - Rb * sth_loc
            return float(d @ np.linalg.solve(V, d))
        return fn
    cfn = make_chi2_fn(s_th, V_th)
    res = minimize(lambda x: cfn(x[0]), [0.95], method="Nelder-Mead", options={"xatol": 1e-7})
    Rbf, cmin = float(res.x[0]), float(res.fun)
    sig_r = math.sqrt(max(0.0, cfn(1.0) - cmin))
    r_lo = brentq(lambda x: cfn(x) - (cmin + 1.0), 0.75, Rbf)
    r_hi = brentq(lambda x: cfn(x) - (cmin + 1.0), Rbf, 1.15)
    raa_out[mname] = (Rbf, r_hi - Rbf, Rbf - r_lo, sig_r, cmin, cfn)
    print(f"      {mname:4s}: R_bf = {Rbf:.4f} (+{r_hi-Rbf:.4f}/-{Rbf-r_lo:.4f}), RAA = {sig_r:.2f} sigma (chi2={cmin:.2f}/27)")

assert abs(raa_out["HM"][0]  - 0.9341) < 0.001 and abs(raa_out["HM"][3]  - 2.61) < 0.03
assert abs(raa_out["EF"][0]  - 0.9605) < 0.001 and abs(raa_out["EF"][3]  - 1.19) < 0.03
assert abs(raa_out["KI"][0]  - 0.9834) < 0.001 and abs(raa_out["KI"][3]  - 0.64) < 0.03
assert abs(raa_out["CEA"][0] - 0.9548) < 0.001 and abs(raa_out["CEA"][3] - 2.23) < 0.03

# [1.5] Unpack embedded 101x101 official collaboration grids & compute updated PG tensions
raw_bytes = zlib.decompress(base64.b85decode(EMBEDDED_GRIDS_B85))
grids = np.frombuffer(raw_bytes, dtype=np.uint16).reshape(5, 101, 101).astype(np.float64) / 100.0
G_ub, G_pr, G_st, G_gp, G_gh = grids[0], grids[1], grids[2], grids[3], grids[4]

ld_g = np.linspace(math.log10(0.105), math.log10(95.0), 101)
ls_g = np.linspace(math.log10(1e-3), math.log10(0.99), 101)
LD, LS = np.meshgrid(ld_g, ls_g, indexing="ij")
S22 = 10.0**LS

chi2_cea_fn = raa_out["CEA"][5]
c_cea_min = raa_out["CEA"][4]
G_cea = np.broadcast_to(
    np.array([chi2_cea_fn(1.0 - 0.5 * s) - c_cea_min for s in 10.0**ls_g])[np.newaxis, :],
    LD.shape,
).copy()

def pg_2group(A, B, mask, dof=2):
    Am, Bm = A[mask], B[mask]
    tot = Am + Bm
    im = int(np.argmin(tot))
    cpg = float(tot[im] - np.min(Am) - np.min(Bm))
    pv = float(chi2_dist.sf(cpg, dof))
    sg = float(norm.isf(pv / 2.0))
    return cpg, pv, sg, float((10.0**LS[mask])[im]), float((10.0**LD[mask])[im])

def pg_3group(A, B, C, mask):
    Am, Bm, Cm = A[mask], B[mask], C[mask]
    tot = Am + Bm + Cm
    im = int(np.argmin(tot))
    cpg = float(tot[im] - np.min(Am) - np.min(Bm) - np.min(Cm))
    # Exact Maltoni-Schwetz dof: n_A (2) + n_B (1, CEA rate-only) + n_C (2) - n_tot (2) = 3
    pv = float(chi2_dist.sf(cpg, 3))
    sg = float(norm.isf(pv / 2.0))
    return cpg, pv, sg, float((10.0**LS[mask])[im]), float((10.0**LD[mask])[im])

m_ovl = LD <= math.log10(9.75) + 1e-12
m_all = np.ones_like(LD, dtype=bool)
G_null = G_ub + G_pr + G_st

print("\n[1.5] Updated Multi-Experiment PG Tensions (Official 2023-2026 Grids incl. MicroBooNE Nature 2025):")
pg_store = {}
for dlbl, msk in [("Overlap [0.105,9.75]", m_ovl), ("Full    [0.105,95.0]", m_all)]:
    for nm, A, B, dof in [
        ("GA(p,n) vs uB-2025",            G_gp, G_ub,   2),
        ("GA(HeT) vs uB-2025",            G_gh, G_ub,   2),
        ("GA(p,n) vs uB+PROSPECT+STEREO", G_gp, G_null, 2),
        ("GA(HeT) vs uB+PROSPECT+STEREO", G_gh, G_null, 2),
        ("GA(p,n) vs CEA-RAA",            G_gp, G_cea,  1),
    ]:
        cpg, pv, sg, sb, db = pg_2group(A, B, msk, dof=dof)
        pg_store[(dlbl[:7].strip(), nm)] = (cpg, pv, sg, sb, db)
        print(f"      [{dlbl}] {nm:30s} ({dof} dof): chi2_PG={cpg:6.2f} ({sg:.2f}s, p={pv:.2e}), bf=(s22={sb:.3f}, dm2={db:.2f})")
    for nm, Ga in [("GA(p,n) vs CEA vs uB+PROSP+ST", G_gp), ("GA(HeT) vs CEA vs uB+PROSP+ST", G_gh)]:
        cpg, pv, sg, sb, db = pg_3group(Ga, G_cea, G_null, msk)
        pg_store[(dlbl[:7].strip(), nm)] = (cpg, pv, sg, sb, db)
        print(f"      [{dlbl}] {nm:30s} (3 dof): chi2_PG={cpg:6.2f} ({sg:.2f}s, p={pv:.2e}), bf=(s22={sb:.3f}, dm2={db:.2f})")

assert abs(pg_store[("Overlap", "GA(p,n) vs uB-2025")][0] - 10.95) < 0.15
assert abs(pg_store[("Overlap", "GA(HeT) vs uB-2025")][0] - 11.74) < 0.15
assert abs(pg_store[("Overlap", "GA(p,n) vs uB+PROSPECT+STEREO")][0] - 15.14) < 0.15
assert abs(pg_store[("Full",    "GA(p,n) vs uB+PROSPECT+STEREO")][0] - 14.86) < 0.15
assert abs(pg_store[("Full",    "GA(HeT) vs uB+PROSPECT+STEREO")][0] - 15.56) < 0.15
assert abs(pg_store[("Full",    "GA(p,n) vs CEA-RAA")][2] - 3.06) < 0.05
assert pg_store[("Full", "GA(p,n) vs CEA vs uB+PROSP+ST")][0] > 17.5

# Combined 95% CL upper bounds on sin^2(2t_ee) from uB-2025 + PROSPECT-I + STEREO-2023
G_null_z = G_null - np.min(G_null)
G_ub_z = G_ub - np.min(G_ub)
print("\n[1.6] Combined uB-2025 + PROSPECT-I + STEREO-2023 95% CL Upper Bounds on sin^2(2t_ee) (dchi2=5.99, 2 dof):")
for dm2_t in [0.40, 1.00, 1.30, 2.00, 3.50, 7.00, 20.0, 50.0]:
    idx_d = int(np.argmin(np.abs(10.0**ld_g - dm2_t)))
    s95_ub = float(10.0**ls_g[np.where(G_ub_z[idx_d] > 5.991)[0][0]])
    s95_cb = float(10.0**ls_g[np.where(G_null_z[idx_d] > 5.991)[0][0]])
    print(f"      dm2 = {10.0**ld_g[idx_d]:5.2f} eV^2: uB-2025 < {s95_ub:.4f} | uB+PROSPECT+STEREO < {s95_cb:.4f}")

# Unplotted MicroBooNE 2025 sin^2(theta_24) slice at IceCube 10.7-yr BF (dm2=3.5 eV^2, sin^2(2t24)=0.16)
s24_slice = np.geomspace(1e-4, 0.5, 61)
s24_ic = 0.5 * (1.0 - math.sqrt(1.0 - 0.16))
dc_ic = float(np.interp(math.log10(s24_ic), np.log10(s24_slice), UB_MM_PROF_AT_3P5))
sig_ic = float(norm.isf(chi2_dist.sf(dc_ic, 2) / 2.0))
s24_95 = float(10.0**np.interp(5.991, UB_MM_PROF_AT_3P5[:50], np.log10(s24_slice[:50])))
s22_24_95 = 4.0 * s24_95 * (1.0 - s24_95)
print(f"\n[1.7] Unplotted MicroBooNE 2025 profiled nu_mu slice at IceCube BF (dm2=3.5 eV^2, sin^2(2t24)=0.16):")
print(f"      Delta-chi^2 = {dc_ic:.2f} ({sig_ic:.2f} sigma, 2 dof); 95% CL sin^2(2t24) < {s22_24_95:.4f}")
print("      [Caveat: strongly driven by +24-26% NuMI CC numu and +10% BNB numu FC excesses in HEPData 166435.]")
assert abs(dc_ic - 33.78) < 0.05


# ==============================================================================
# PART II: GALLIUM ANOMALY QUANTUM BOUNDS & SOLAR-NEUTRINO SCALING LAW
# ==============================================================================
print("\n" + "=" * 78)
print("PART II: GALLIUM ANOMALY QUANTUM BOUNDS & ENERGY-DEPENDENT SOLAR LAW")
print("=" * 78)

# [2.1] Exact Wigner-Eckart Schur's Lemma proof of sharp constant c_J = 4/sqrt(3)
def valid_triad(a, b, c):
    s = a + b + c
    return abs(s - round(s)) < 1e-9 and abs(a - b) <= c + 1e-9 and c <= a + b + 1e-9

def tri(a, b, c):
    return (math.factorial(int(round(a + b - c))) * math.factorial(int(round(a - b + c)))
            * math.factorial(int(round(-a + b + c))) / math.factorial(int(round(a + b + c + 1))))

def w3j(j1, j2, j3, m1, m2, m3):
    if not valid_triad(j1, j2, j3) or abs(m1 + m2 + m3) > 1e-9:
        return 0.0
    if abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(m3) > j3 + 1e-9:
        return 0.0
    for j, m in [(j1, m1), (j2, m2), (j3, m3)]:
        if abs((j - m) - round(j - m)) > 1e-9:
            return 0.0
    tmin = max(0, int(round(j2 - j3 - m1)), int(round(j1 - j3 + m2)))
    tmax = min(int(round(j1 + j2 - j3)), int(round(j1 - m1)), int(round(j2 + m2)))
    s = sum(
        ((-1)**t) / (
            math.factorial(t)
            * math.factorial(int(round(j3 - j2 + t + m1)))
            * math.factorial(int(round(j3 - j1 + t - m2)))
            * math.factorial(int(round(j1 + j2 - j3 - t)))
            * math.factorial(int(round(j1 - t - m1)))
            * math.factorial(int(round(j2 - t + m2)))
        )
        for t in range(tmin, tmax + 1)
    )
    pref = ((-1)**int(round(j1 - j2 - m3))) * math.sqrt(
        tri(j1, j2, j3)
        * math.factorial(int(round(j1 + m1))) * math.factorial(int(round(j1 - m1)))
        * math.factorial(int(round(j2 + m2))) * math.factorial(int(round(j2 - m2)))
        * math.factorial(int(round(j3 + m3))) * math.factorial(int(round(j3 - m3)))
    )
    return pref * s

def w6j(j1, j2, j3, j4, j5, j6):
    for a, b, c in [(j1, j2, j3), (j1, j5, j6), (j4, j2, j6), (j4, j5, j3)]:
        if not valid_triad(a, b, c):
            return 0.0
    tmin = max(int(round(j1+j2+j3)), int(round(j1+j5+j6)), int(round(j4+j2+j6)), int(round(j4+j5+j3)))
    tmax = min(int(round(j1+j2+j4+j5)), int(round(j2+j3+j5+j6)), int(round(j3+j1+j6+j4)))
    s = sum(
        ((-1)**t) * math.factorial(t + 1) / (
            math.factorial(t - int(round(j1+j2+j3)))
            * math.factorial(t - int(round(j1+j5+j6)))
            * math.factorial(t - int(round(j4+j2+j6)))
            * math.factorial(t - int(round(j4+j5+j3)))
            * math.factorial(int(round(j1+j2+j4+j5)) - t)
            * math.factorial(int(round(j2+j3+j5+j6)) - t)
            * math.factorial(int(round(j3+j1+j6+j4)) - t)
        )
        for t in range(tmin, tmax + 1)
    )
    return math.sqrt(tri(j1, j2, j3) * tri(j1, j5, j6) * tri(j4, j2, j6) * tri(j4, j5, j3)) * s

sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
sig_sph = {-1: (sx - 1j*sy)/math.sqrt(2), 0: sz, +1: -(sx + 1j*sy)/math.sqrt(2)}

Ji, Jf = 1.5, 0.5
Mfs, Mis = [0.5, -0.5], [1.5, 0.5, -0.5, -1.5]
W_mat = np.zeros((4, 8), dtype=complex)
for imf, Mf in enumerate(Mfs):
    for is_ in range(2):
        for imi, Mi in enumerate(Mis):
            for isp in range(2):
                W_mat[2*imf + is_, 2*imi + isp] = sum(
                    ((-1)**int(round(Jf - Mf))) * w3j(Jf, 1, Ji, -Mf, q, Mi) * sig_sph[q][is_, isp]
                    for q in [-1, 0, 1]
                )

sv_W = np.linalg.svd(W_mat, compute_uv=False)
tr_WW = float(np.real(np.trace(W_mat.conj().T @ W_mat)))
c_J = float(sv_W[0] * math.sqrt((2*Jf + 1) * (2*Ji + 1)))
# Single-particle saturation check: 1p3/2 -> 1p1/2 (l=1, ji=3/2, jf=1/2)
rme_1p = abs((-1)**int(round(1 + 0.5 + 1.5 + 1)) * math.sqrt(2 * 4) * w6j(0.5, 0.5, 1, 1.5, 0.5, 1) * math.sqrt(6))
print(f"[2.1] Exact SU(2) Wigner-Eckart Schur's Lemma Intertwiner (3/2^- -> 1/2^-):")
print(f"      Tr(W^dag W) = {tr_WW:.12f}, singular values = {np.round(sv_W, 10)}")
print(f"      Sharp constant c_J = ||W||_op sqrt((2Jf+1)(2Ji+1)) = {c_J:.12f} == 4/sqrt(3) = {4/math.sqrt(3):.12f}")
print(f"      Exact saturation by 1p3/2 -> 1p1/2 single-nucleon transition: |RME| = {rme_1p:.12f}")
assert abs(tr_WW - 2.0) < 1e-13
assert abs(sv_W[0] - math.sqrt(2.0 / 3.0)) < 1e-13 and abs(sv_W[3]) < 1e-13
assert abs(c_J - 4.0 / math.sqrt(3.0)) < 1e-13
assert abs(rme_1p - c_J) < 1e-13

# [2.2] Finite-nucleus 2pF + Moliere-screened Dirac-Coulomb radial solver for 71Ge
HBAR_C = 197.3269804
ME = 0.51099895000
ALPHA = 1.0 / 137.035999084
GF_MEV = 1.1663788e-11
VUD = 0.9743
GA = 1.2764
Z_GE, N_GA = 32, 40
Q_EC, B_1S = 0.23247, 0.010367
E_NU_1S = Q_EC - B_1S
EPS_REARR = -0.00009
T12_EXP_D = 11.465
T12_EXP_S = T12_EXP_D * 86400.0
PL_PK, PM_PK = 0.1174, 0.0188
EPS_O_1S, EPS_Q_EC = -0.013, 4.9e-4
LAM_C = HBAR_C / ME
HBAR_MEV_S = 6.582119569e-22
A_BOHR = 52917.7210903
A_TF = 0.88534138 * A_BOHR / (Z_GE**(1.0 / 3.0))
T_NAT_S = HBAR_MEV_S / ME
T12_NAT = T12_EXP_S / T_NAT_S
AREA_NAT_45 = (LAM_C * 1e-13)**2 * 1e45
GF_NAT = GF_MEV * ME**2
W_RAD = 1.0217
pref_lambda_nat = (GF_NAT**2 * VUD**2 * GA**2) / (2.0 * math.pi**3 * 2.0) * W_RAD
pref_sigma_45   = (GF_NAT**2 * VUD**2 * GA**2) / (math.pi * 4.0) * AREA_NAT_45 * W_RAD * 1.001
EC_factor = (math.pi / 2.0) * (E_NU_1S / ME)**2 * (1.0 + PL_PK + PM_PK) * (1.0 + EPS_O_1S) * (1.0 + EPS_Q_EC)
H_EC_target = math.sqrt((math.log(2.0) / T12_NAT) / (pref_lambda_nat * EC_factor))

C_2PF = 4.559
A_2PF = 2.3 / (4.0 * math.log(3.0))
R_CH = 4.032
R_BOX = math.sqrt(5.0 / 3.0) * R_CH

r_nuc = np.linspace(0.0, 30.0, 1501)  # dr = 0.02 fm
dr_nuc = r_nuc[1] - r_nuc[0]
wt = np.full_like(r_nuc, dr_nuc)
wt[0] = 0.5 * dr_nuc
wt[-1] = 0.5 * dr_nuc

def make_2pf_density(r, c, a):
    x = np.clip((r - c) / a, -500.0, 500.0)
    f = 1.0 / (1.0 + np.exp(x))
    return f / np.trapezoid(4.0 * math.pi * r**2 * f, r)

def make_potential_fn(c_nuc=C_2PF, a_nuc=A_2PF, screened=True):
    rg = np.linspace(0.0, 40.0, 2001)
    rho = make_2pf_density(rg, c_nuc, a_nuc)
    dr = rg[1] - rg[0]
    w1, w2 = 4.0 * math.pi * rg**2 * rho, 4.0 * math.pi * rg * rho
    Q = np.zeros_like(rg); Q[1:] = np.cumsum(0.5 * (w1[:-1] + w1[1:]) * dr); Q /= Q[-1]
    tl = np.zeros_like(rg); tl[:-1] = np.cumsum((0.5 * (w2[:-1] + w2[1:]) * dr)[::-1])[::-1]
    Vn = np.zeros_like(rg); Vn[0] = -Z_GE * ALPHA * HBAR_C * tl[0]
    Vn[1:] = -Z_GE * ALPHA * HBAR_C * (Q[1:] / rg[1:] + tl[1:])

    def v_tot(r):
        if np.ndim(r) == 0:
            vn = float(np.interp(r, rg, Vn)) if r <= rg[-1] else -Z_GE * ALPHA * HBAR_C / r
            if not screened:
                return vn
            x = r / A_TF
            f_r = ((1.365 - 0.5 * 4.4235 * x) / A_TF if x < 1e-6 else
                   (1.0 - (0.35 * math.exp(-0.3*x) + 0.55 * math.exp(-1.2*x) + 0.10 * math.exp(-6.0*x))) / r)
            return vn + (Z_GE - 1.0) * ALPHA * HBAR_C * f_r
        vn = np.where(r <= rg[-1], np.interp(r, rg, Vn), -Z_GE * ALPHA * HBAR_C / np.maximum(r, 1e-30))
        if not screened:
            return vn
        x = r / A_TF
        phi = 0.35 * np.exp(-0.3*x) + 0.55 * np.exp(-1.2*x) + 0.10 * np.exp(-6.0*x)
        f_r = np.where(x < 1e-6, (1.365 - 0.5 * 4.4235 * x) / A_TF, (1.0 - phi) / np.maximum(r, 1e-30))
        return vn + (Z_GE - 1.0) * ALPHA * HBAR_C * f_r
    return v_tot

def solve_bound_1s(v_tot):
    def shoot(Eb):
        E = ME - Eb * 1e-3; r0 = 1e-4; V0 = v_tot(0.0)
        def rhs(r, y):
            V = v_tot(r)
            return [y[0]/r + (E - V + ME)/HBAR_C * y[1], -(E - V - ME)/HBAR_C * y[0] - y[1]/r]
        so = solve_ivp(rhs, (r0, 1500.0), [r0, -(E - V0 - ME)/(3.0*HBAR_C) * r0**2], method="DOP853", rtol=1e-10, atol=1e-14)
        si = solve_ivp(rhs, (25000.0, 1500.0), [1e-10, -math.sqrt((ME - E)/(ME + E))*1e-10], method="DOP853", rtol=1e-10, atol=1e-16)
        return so.y[1, -1]/so.y[0, -1] - si.y[1, -1]/si.y[0, -1]
    Eb = brentq(shoot, 8.0, 16.0, xtol=1e-7)
    E = ME - Eb * 1e-3; r0 = 1e-4; V0 = v_tot(0.0)
    def rhs(r, y):
        V = v_tot(r)
        return [y[0]/r + (E - V + ME)/HBAR_C * y[1], -(E - V - ME)/HBAR_C * y[0] - y[1]/r]
    ro = np.concatenate([r_nuc[1:], np.geomspace(30.5, 1500.0, 400)])
    so = solve_ivp(rhs, (r0, 1500.0), [r0, -(E - V0 - ME)/(3.0*HBAR_C) * r0**2], t_eval=ro, method="DOP853", rtol=1e-10, atol=1e-14)
    ri = np.geomspace(25000.0, 1500.0, 500)
    si = solve_ivp(rhs, (25000.0, 1500.0), [1e-10, -math.sqrt((ME - E)/(ME + E))*1e-10], t_eval=ri, method="DOP853", rtol=1e-10, atol=1e-16)
    sc = so.y[0, -1] / si.y[0, -1]
    ra = np.concatenate([[0.0], ro, ri[:-1][::-1]])
    Pa = np.concatenate([[0.0], so.y[0], sc * si.y[0, :-1][::-1]])
    Qa = np.concatenate([[0.0], so.y[1], sc * si.y[1, :-1][::-1]])
    nrm = math.sqrt(np.trapezoid(Pa**2 + Qa**2, ra))
    g1s = np.zeros_like(r_nuc); f1s = np.zeros_like(r_nuc)
    g1s[1:] = (so.y[0, :len(r_nuc)-1] / nrm) / r_nuc[1:] * (LAM_C**1.5)
    f1s[1:] = (so.y[1, :len(r_nuc)-1] / nrm) / r_nuc[1:] * (LAM_C**1.5)
    g1s[0] = g1s[1] - (g1s[2] - g1s[1]) / 3.0
    return Eb, g1s, f1s

def solve_continuum(Ee, kappa, v_tot):
    pM = math.sqrt(Ee**2 - ME**2); k_fm = pM / HBAR_C; lam_w = 2.0 * math.pi / k_fm
    r_a = max(1.0e5, 8.0 * lam_w); r0 = 1e-4; V0 = v_tot(0.0)
    y0 = [r0, -(Ee - V0 - ME)/(3.0*HBAR_C) * r0**2] if kappa == -1 else [(Ee - V0 + ME)/(3.0*HBAR_C) * r0**2, r0]
    def rhs(r, y):
        V = v_tot(r)
        return [-kappa/r * y[0] + (Ee - V + ME)/HBAR_C * y[1], -(Ee - V - ME)/HBAR_C * y[0] + kappa/r * y[1]]
    sn = solve_ivp(rhs, (r0, r_nuc[-1]), y0, t_eval=r_nuc[1:], method="DOP853", rtol=1e-10, atol=1e-14)
    rt = np.linspace(r_a, r_a + 2.0 * lam_w, 120)
    st = solve_ivp(rhs, (r_nuc[-1], rt[-1]), [sn.y[0, -1], sn.y[1, -1]], t_eval=rt, method="DOP853", rtol=1e-9, atol=1e-12)
    Vt = v_tot(rt); Kt = np.sqrt((Ee - Vt)**2 - ME**2)
    inv = Kt * (st.y[0]**2 / (Ee - Vt + ME) + st.y[1]**2 / (Ee - Vt - ME))
    sc_c = math.sqrt((pM / Ee) / float(np.mean(inv)))
    gn = np.zeros_like(r_nuc); fn = np.zeros_like(r_nuc)
    gn[1:] = sc_c * sn.y[0] * (LAM_C / r_nuc[1:])
    fn[1:] = sc_c * sn.y[1] * (LAM_C / r_nuc[1:])
    if kappa == -1:
        gn[0] = gn[1] - (gn[2] - gn[1]) / 3.0
    else:
        fn[0] = fn[1] - (fn[2] - fn[1]) / 3.0
    return gn, fn

def build_line_kernels(lines, v_tot):
    out = []
    for Enu, br in lines:
        Ee = Enu - Q_EC + ME + EPS_REARR
        pe = math.sqrt(Ee**2 - ME**2); pn = pe / ME; q = Enu / HBAR_C
        gm1, fm1 = solve_continuum(Ee, -1, v_tot)
        gp1, fp1 = solve_continuum(Ee, +1, v_tot)
        j0, j1 = spherical_jn(0, q * r_nuc), spherical_jn(1, q * r_nuc)
        K1 = (gm1 * j0 + (1.0 / 3.0) * fm1 * j1) / (math.sqrt(2.0) * pn)
        K2 = (fp1 * j0 - (1.0 / 3.0) * gp1 * j1) / (math.sqrt(2.0) * pn)
        out.append({"E_nu": Enu, "br": br, "E_e": Ee, "p_nat": pn, "E_nat": Ee / ME,
                    "w": pref_sigma_45 * br * pn * (Ee / ME), "K1": K1, "K2": K2, "gm1": gm1, "fp1": fp1})
    return out

v_std = make_potential_fn(C_2PF, A_2PF, screened=True)
v_bare_0 = make_potential_fn(C_2PF, A_2PF, screened=False)
V_nuc_0_MeV = float(v_bare_0(0.0))
V_el_0_keV = float((v_std(0.0) - v_bare_0(0.0)) * 1e3)
assert abs(V_nuc_0_MeV + 14.00) < 0.02 and abs(V_el_0_keV - 4.13) < 0.01
rho_2pf_u = make_2pf_density(r_nuc, C_2PF, A_2PF)
Eb_std, g1s_std, f1s_std = solve_bound_1s(v_std)
q_ec_fm = E_NU_1S / HBAR_C
K_EC_std = g1s_std * spherical_jn(0, q_ec_fm * r_nuc) + (1.0 / 3.0) * f1s_std * spherical_jn(1, q_ec_fm * r_nuc)

CR51_LINES = [(0.7473, 0.8163), (0.7522, 0.0849), (0.4272, 0.0895), (0.4321, 0.0093)]
AR37_LINES = [(0.8110, 0.9020), (0.8135, 0.0980)]
cr_ker = build_line_kernels(CR51_LINES, v_std)
ar_ker = build_line_kernels(AR37_LINES, v_std)

# Benchmark Fermi function & 95% Coulomb-curvature cancellation
F_cr747 = (cr_ker[0]["gm1"]**2 + cr_ker[0]["fp1"]**2) / (2.0 * cr_ker[0]["p_nat"]**2)
F_cr427 = (cr_ker[2]["gm1"]**2 + cr_ker[2]["fp1"]**2) / (2.0 * cr_ker[2]["p_nat"]**2)
F_ar811 = (ar_ker[0]["gm1"]**2 + ar_ker[0]["fp1"]**2) / (2.0 * ar_ker[0]["p_nat"]**2)
gm1_drop_Rbox = (1.0 - float(np.interp(R_BOX, r_nuc, cr_ker[0]["gm1"]**2)) / cr_ker[0]["gm1"][0]**2) * 100.0
rat_K1_EC = (cr_ker[0]["K1"] / K_EC_std) / (cr_ker[0]["K1"][0] / K_EC_std[0])
rat_drop_Rbox = (1.0 - float(np.interp(R_BOX, r_nuc, rat_K1_EC))) * 100.0
print(f"\n[2.2] Screened 2pF Dirac-Coulomb Benchmarks (vs Cadeddu PRD 2026 Table II):")
print(f"      Central potential: V_nuc(0) = {V_nuc_0_MeV:.2f} MeV, V_el(0) = {V_el_0_keV:+.2f} keV (Z_Ge - 1 = 31 spectator electrons)")
print(f"      F(0): Cr-747={F_cr747[0]:.4f} (pub 2.786), Cr-427={F_cr427[0]:.4f} (pub 3.338), Ar-811={F_ar811[0]:.4f} (pub 2.743)")
print(f"      Coulomb-curvature cancellation across [0, R_box={R_BOX:.3f} fm]:")
print(f"        g_{{-1}}^2 drop = {gm1_drop_Rbox:.2f}%, while K_{{IBD,1}}/K_EC variation = {rat_drop_Rbox:.4f}% (~95% cancellation!)")
assert abs(F_cr747[0] - 2.786) / 2.786 < 0.002
assert abs(F_ar811[0] - 2.743) / 2.743 < 0.002
assert rat_drop_Rbox < 0.25

# [2.3] Benchmark Cadeddu PRL 2026 (2512.20560) Table I & Quantum Bound Violations
fac4 = 4.0 * math.pi * r_nuc**2
C_2pf = 0.588 * fac4 * make_2pf_density(r_nuc, 4.56, 0.52)
C_sg  = fac4 * (0.00094 * np.exp(-0.5 * ((r_nuc + 0.005) / 3.42)**2))
C_dg  = fac4 * (-0.0231 * np.exp(-0.5 * ((r_nuc - 2.16) / 3.5119)**2) + 0.0802 * np.exp(-0.5 * ((r_nuc - 2.16) / 1.855)**2))
C_mdg = fac4 * (-0.1498 * r_nuc * np.exp(-0.5 * ((r_nuc - 2.6192) / 1.192)**2) + 0.3462 * r_nuc**2 * np.exp(-0.5 * ((r_nuc - 0.466405) / 1.3793)**2))
C_mtg = fac4 * (3.514009 * r_nuc * np.exp(-0.5 * ((r_nuc - 0.0029) / 1.9457)**2)
                + 4.53567 * r_nuc**2 * np.exp(-0.5 * ((r_nuc - 0.8595) / 1.3809)**2)
                - 1.5007 * r_nuc**3 * np.exp(-0.5 * ((r_nuc - 1.513) / 1.14085)**2))
cadeddu_models = {"2pF": C_2pf, "SG": C_sg, "DG": C_dg, "mDG": C_mdg, "mTG": C_mtg}

def eval_bf_ratio(C_r, kernels):
    H_c = float(np.sum(wt * C_r * K_EC_std))
    s_bf = sum(lk["w"] * (float(np.sum(wt * C_r * lk["K1"]))**2 + float(np.sum(wt * C_r * lk["K2"]))**2) for lk in kernels)
    return s_bf * (H_EC_target / H_c)**2

sig_cr_ref = eval_bf_ratio(C_2pf, cr_ker)
sig_ar_ref = eval_bf_ratio(C_2pf, ar_ker)

C_QM_tot = c_J * fac4 * math.sqrt(Z_GE * N_GA) * rho_2pf_u
L1_all71 = c_J * math.sqrt(Z_GE * N_GA)
L1_ca40  = c_J * math.sqrt(12.0 * 20.0)
L1_ni56  = c_J * math.sqrt(4.0 * 12.0)

print(f"\n[2.3] Cadeddu PRL 2026 (arXiv:2512.20560) Benchmark & All-71 Quantum Bound Violations:")
print(f"      L1_max: All-71={L1_all71:.3f}, 40Ca-core={L1_ca40:.3f}, 56Ni-core={L1_ni56:.3f}")
pub_rat = {"2pF": 1.000, "SG": 5.27/5.28, "DG": 4.42/5.28, "mDG": 4.50/5.28, "mTG": 4.39/5.28}
mask10 = (r_nuc >= 0.05) & (r_nuc <= 10.0)
for nm, C_r in cadeddu_models.items():
    r_cr = eval_bf_ratio(C_r, cr_ker) / sig_cr_ref
    L1_v = float(np.sum(wt * np.abs(C_r)))
    M_v  = float(np.sum(wt * C_r))
    viol = np.abs(C_r[mask10]) / np.maximum(C_QM_tot[mask10], 1e-30)
    iv = int(np.argmax(viol))
    print(f"      {nm:4s}: Cr_BF/DB={r_cr:.4f} (pub {pub_rat[nm]:.4f}), L1={L1_v:7.2f} ({L1_v/L1_all71:5.2f}x All-71), "
          f"|int C|/L1={abs(M_v)/L1_v*100:6.3f}%, max|C|/C_QM(<=10fm)={viol[iv]:6.2f}x at r={r_nuc[mask10][iv]:.2f}fm")
    assert abs(r_cr - pub_rat[nm]) < 0.006
# Assert all three PRL 2026 solutions violate the exact SU(2) bound (both pointwise under assumed 2pF densities
# and via shape-free zeroth/second-moment bounds; note point-proton R_p = 3.957 fm < R_ch = 4.032 fm, so using R_ch is conservative!):
R_ch_2pf = math.sqrt(float(np.trapezoid(fac4 * r_nuc**2 * rho_2pf_u, r_nuc)))
R_p_pt = math.sqrt(R_CH**2 - 0.8409**2 - (39.0 / 32.0) * (-0.1161) - 0.75 * (HBAR_C / 938.272)**2)
M2_dg = float(np.sum(wt * r_nuc**2 * np.abs(C_dg)))
L1_dg = float(np.sum(wt * np.abs(C_dg)))
rms_dg = math.sqrt(M2_dg / L1_dg)
M2_pt_0  = c_J * math.sqrt(Z_GE * N_GA) * R_p_pt * R_p_pt
M2_pt_03 = c_J * math.sqrt(Z_GE * N_GA) * R_p_pt * (R_p_pt + 0.3)
M2_ch_0  = c_J * math.sqrt(Z_GE * N_GA) * R_ch_2pf * R_ch_2pf
M2_ch_03 = c_J * math.sqrt(Z_GE * N_GA) * R_ch_2pf * (R_ch_2pf + 0.3)
print(f"      Shape-free 2nd-moment check for DG: <r^2>^(1/2)_|C| = {rms_dg:.3f} fm, int r^2|C|dr = {M2_dg:.1f} fm^2")
print(f"        Point-proton R_p={R_p_pt:.3f} fm: RHS={M2_pt_0:.1f} fm^2 (dRnp=0, {M2_dg/M2_pt_0:.2f}x), {M2_pt_03:.1f} fm^2 (dRnp=+0.3 fm, {M2_dg/M2_pt_03:.2f}x)")
print(f"        Conservative R_ch={R_ch_2pf:.3f} fm: RHS={M2_ch_0:.1f} fm^2 (dRnp=0, {M2_dg/M2_ch_0:.2f}x), {M2_ch_03:.1f} fm^2 (dRnp=+0.3 fm, {M2_dg/M2_ch_03:.2f}x)")
assert float(np.sum(wt * np.abs(C_mdg))) > L1_all71
assert float(np.sum(wt * np.abs(C_mtg))) > 13.0 * L1_all71
assert M2_dg > M2_ch_03 > M2_pt_03
assert float(np.max(np.abs(C_dg[mask10]) / np.maximum(C_QM_tot[mask10], 1e-30))) > 100.0

# [2.4] Exact Fenchel-Rockafellar Dual Lower Bounds + Strictly Feasible Primal Zero-Gap Check
def solve_fenchel_primal_dual(K_EC_loc, kernels, M_env, rho_u_loc, L1_max=None):
    w = np.array([lk["w"] for lk in kernels])
    Phi = np.array([lk["K1"] for lk in kernels])
    Psi = np.array([lk["K2"] for lk in kernels])
    nL = len(kernels)
    C_r0 = fac4 * rho_u_loc
    C_r0 *= H_EC_target / float(np.sum(wt * C_r0 * K_EC_loc))
    s_ref = float(np.sum(w * ((Phi @ (C_r0 * wt))**2 + (Psi @ (C_r0 * wt))**2)))
    mu0 = 2.0 * w * (Phi @ (C_r0 * wt))
    nu0 = 2.0 * w * (Psi @ (C_r0 * wt))
    lam0 = 2.0 * s_ref / H_EC_target
    use_L1 = L1_max is not None

    def obj_grad(x, delta, eps_g):
        lam = x[0]; mu = x[1:1+nL]; nu = x[1+nL:1+2*nL]
        eta = x[-1] if use_L1 else 0.0
        g = lam * K_EC_loc - (mu @ Phi + nu @ Psi)
        ag = np.sqrt(g*g + eps_g*eps_g)
        u = ag - eta
        z = np.clip(u / delta, -60.0, 60.0)
        ex = np.where(u / delta > 60.0, u, delta * np.log1p(np.exp(z)))
        sig_u = 1.0 / (1.0 + np.exp(-z))
        D = -np.sum((mu**2 + nu**2)/(4.0*w)) + lam*H_EC_target - (eta*L1_max if use_L1 else 0.0) - np.sum(wt*M_env*ex)
        wt_M_s = wt * M_env * sig_u
        wt_M_s_g = wt_M_s * (g / ag)
        d_lam = -H_EC_target + np.sum(wt_M_s_g * K_EC_loc)
        d_mu  = mu/(2.0*w) - (Phi @ wt_M_s_g)
        d_nu  = nu/(2.0*w) - (Psi @ wt_M_s_g)
        grad = np.concatenate([[d_lam], d_mu, d_nu, [L1_max - np.sum(wt_M_s)]]) if use_L1 else np.concatenate([[d_lam], d_mu, d_nu])
        return -float(D), grad

    def exact_dual(x):
        lam = x[0]; mu = x[1:1+nL]; nu = x[1+nL:1+2*nL]
        eta = max(0.0, x[-1]) if use_L1 else 0.0
        g = lam * K_EC_loc - (mu @ Phi + nu @ Psi)
        return float(-np.sum((mu**2 + nu**2)/(4.0*w)) + lam*H_EC_target
                     - (eta*L1_max if use_L1 else 0.0) - np.sum(wt*M_env*np.maximum(0.0, np.abs(g) - eta)))

    x = np.concatenate([[lam0], mu0, nu0, [0.0]]) if use_L1 else np.concatenate([[lam0], mu0, nu0])
    bnds = [(None, None)] * (1 + 2*nL) + ([(0.0, None)] if use_L1 else [])
    for delta, eps_g in [(1e-1, 1e-2), (1e-2, 1e-3), (1e-3, 1e-4), (1e-4, 1e-5), (1e-5, 1e-6), (1e-6, 1e-7)]:
        res = minimize(obj_grad, x, args=(delta, eps_g), jac=True, method="L-BFGS-B", bounds=bnds,
                       options={"ftol": 1e-15, "gtol": 1e-12, "maxiter": 500})
        x = res.x
    dual_lb = exact_dual(x)

    # Strictly feasible primal bang-bang construction (verifies zero duality gap!)
    lam = x[0]; mu = x[1:1+nL]; nu = x[1+nL:1+2*nL]
    eta = max(0.0, x[-1]) if use_L1 else 0.0
    g_opt = lam * K_EC_loc - (mu @ Phi + nu @ Psi)
    gs = max(float(np.max(np.abs(g_opt))), 1e-12)
    eps = 1e-6 * gs
    if not use_L1 or eta <= 1e-9 * gs:
        def ec_e(sh): return float(np.sum(wt * M_env * np.tanh((g_opt + sh)/eps) * K_EC_loc) - H_EC_target)
        s_hi = 1e-8 * gs
        while ec_e(s_hi) < 0: s_hi *= 2.0
        s_lo = -1e-8 * gs
        while ec_e(s_lo) > 0: s_lo *= 2.0
        C_p = M_env * np.tanh((g_opt + brentq(ec_e, s_lo, s_hi, xtol=1e-14)) / eps)
    else:
        eps_l1 = 1e-5 * gs
        L1_strict = L1_max * (1.0 - 1e-7)  # guarantees ||C_p||_1 <= L1_max strictly!
        def build_C(ep, en):
            return M_env * (0.5*(1.0 + np.tanh((g_opt - ep)/eps_l1)) - 0.5*(1.0 + np.tanh((-g_opt - en)/eps_l1)))
        def get_en(ep):
            rem = L1_strict - float(np.sum(wt * M_env * 0.5*(1.0 + np.tanh((g_opt - ep)/eps_l1))))
            if rem <= 1e-12: return 1e6 * gs
            f = lambda en: float(np.sum(wt * M_env * 0.5*(1.0 + np.tanh((-g_opt - en)/eps_l1))) - rem)
            return 0.0 if f(0.0) <= 0 else brentq(f, 0.0, float(np.max(-g_opt)) + 20*eps_l1, xtol=1e-14, rtol=1e-14)
        ep_opt = brentq(lambda ep: float(np.sum(wt * build_C(ep, get_en(ep)) * K_EC_loc) - H_EC_target),
                        0.0, float(np.max(g_opt)) + 20*eps_l1, xtol=1e-14, rtol=1e-14)
        C_p = build_C(ep_opt, get_en(ep_opt))
    C_p = np.clip(C_p, -M_env, M_env)
    prim_ub = float(np.sum(w * ((Phi @ (C_p * wt))**2 + (Psi @ (C_p * wt))**2)))
    assert abs(float(np.sum(wt * C_p * K_EC_loc)) - H_EC_target) / H_EC_target < 1e-6
    assert float(np.max(np.abs(C_p) - M_env)) <= 1e-12
    if use_L1:
        assert float(np.sum(wt * np.abs(C_p))) <= L1_max + 1e-10
    gap = prim_ub - dual_lb
    assert gap >= -1e-5 and gap < 1e-4, f"Unexpected duality gap: {gap}"
    return dual_lb / s_ref, prim_ub / s_ref, gap, C_p

def make_skin_env(dR_np):
    c_n = brentq(lambda c: math.sqrt(np.trapezoid(fac4 * r_nuc**2 * make_2pf_density(r_nuc, c, A_2PF), r_nuc)) - (4.0318 + dR_np),
                 C_2PF, C_2PF + 1.0)
    return c_J * fac4 * np.sqrt((Z_GE * rho_2pf_u) * (N_GA * make_2pf_density(r_nuc, c_n, A_2PF)))

b_ho = 2.099
def ho_rad2(r, n, l):
    x = (r / b_ho)**2
    val = (r**4)*(2.5 - x)**2*np.exp(-x) if (n, l) == (1, 1) else ((r**8)*np.exp(-x) if (n, l) == (0, 3) else (r**10)*np.exp(-x))
    return val / np.trapezoid(val, r)

C_QM_ni56_ho = c_J * np.sqrt((3.0*ho_rad2(r_nuc, 1, 1) + 1.0*ho_rad2(r_nuc, 0, 3))
                             * (4.0*ho_rad2(r_nuc, 1, 1) + 6.0*ho_rad2(r_nuc, 0, 3) + 2.0*ho_rad2(r_nuc, 0, 4)))

fenchel_cases = [
    ("All-71 (2pF, dRnp=0.0 fm)",     C_QM_tot,                           None),
    ("All-71 (2pF, dRnp=+0.2 fm)",    make_skin_env(0.20),                None),
    ("All-71 (2pF, dRnp=+0.3 fm)",    make_skin_env(0.30),                None),
    ("All-71 (+20% 2BC scale)",       1.20 * C_QM_tot,                    None),
    ("40Ca-core (shape-free box+L1)", C_QM_tot,                           L1_ca40),
    ("40Ca-core (proportional 2pF)",  C_QM_tot * (L1_ca40 / L1_all71),    None),
    ("56Ni-core (shape-free box+L1)", C_QM_tot,                           L1_ni56),
    ("56Ni-core (HO fpg valence)",    C_QM_ni56_ho,                       None),
    ("56Ni-core (proportional 2pF)",  C_QM_tot * (L1_ni56 / L1_all71),    None),
]

print(f"\n[2.4] Exact Fenchel-Rockafellar Primal-Dual Global Lower Bounds (sigma_gs^BF / sigma_gs^db):")
fenchel_res = {}
for lbl, env, l1m in fenchel_cases:
    d_cr, p_cr, g_cr, Cp_cr = solve_fenchel_primal_dual(K_EC_std, cr_ker, env, rho_2pf_u, l1m)
    d_ar, p_ar, g_ar, _     = solve_fenchel_primal_dual(K_EC_std, ar_ker, env, rho_2pf_u, l1m)
    fenchel_res[lbl] = (d_cr, d_ar, Cp_cr)
    print(f"      {lbl:32s} | 51Cr >= {d_cr:.5f} (gap {g_cr:.1e}) | 37Ar >= {d_ar:.5f} (gap {g_ar:.1e})")

# Robustness checks: bare Coulomb & diffuseness a=0.57 fm
v_bare = make_potential_fn(C_2PF, A_2PF, screened=False)
_, g1s_b, f1s_b = solve_bound_1s(v_bare)
K_EC_b = g1s_b * spherical_jn(0, q_ec_fm * r_nuc) + (1.0 / 3.0) * f1s_b * spherical_jn(1, q_ec_fm * r_nuc)
d_bare, _, g_bare, _ = solve_fenchel_primal_dual(K_EC_b, build_line_kernels(CR51_LINES, v_bare), C_QM_tot, rho_2pf_u, None)

a_hi = 0.57
c_hi = brentq(lambda c: math.sqrt(np.trapezoid(fac4 * r_nuc**2 * make_2pf_density(r_nuc, c, a_hi), r_nuc)) - R_CH, 4.0, 5.0)
v_ahi = make_potential_fn(c_hi, a_hi, screened=True)
_, g1s_a, f1s_a = solve_bound_1s(v_ahi)
K_EC_a = g1s_a * spherical_jn(0, q_ec_fm * r_nuc) + (1.0 / 3.0) * f1s_a * spherical_jn(1, q_ec_fm * r_nuc)
rho_ahi = make_2pf_density(r_nuc, c_hi, a_hi)
d_ahi, _, g_ahi, _ = solve_fenchel_primal_dual(K_EC_a, build_line_kernels(CR51_LINES, v_ahi),
                                               c_J * fac4 * math.sqrt(Z_GE * N_GA) * rho_ahi, rho_ahi, None)
print(f"      {'All-71 (bare Coulomb unscreened)':32s} | 51Cr >= {d_bare:.5f} (gap {g_bare:.1e})")
print(f"      {'All-71 (diffuseness a=0.57 fm)':32s} | 51Cr >= {d_ahi:.5f} (gap {g_ahi:.1e})")

# Non-2pF and point-proton density shape robustness checks:
c_pt = brentq(lambda c: math.sqrt(np.trapezoid(fac4 * r_nuc**2 * make_2pf_density(r_nuc, c, 0.50), r_nuc)) - R_p_pt, 4.0, 5.0)
rho_pt = make_2pf_density(r_nuc, c_pt, 0.50)
env_pt = c_J * fac4 * math.sqrt(Z_GE * N_GA) * rho_pt
d_pt, _, g_pt, _ = solve_fenchel_primal_dual(K_EC_std, cr_ker, env_pt, rho_2pf_u, None)

def make_3pf_density(r, c, a, w):
    f = np.maximum(0.0, (1.0 + w * (r / c)**2) / (1.0 + np.exp(np.clip((r - c) / a, -500.0, 500.0))))
    return f / np.trapezoid(4.0 * math.pi * r**2 * f, r)
c_3pf = brentq(lambda c: math.sqrt(np.trapezoid(fac4 * r_nuc**2 * make_3pf_density(r_nuc, c, A_2PF, 0.20), r_nuc)) - R_CH, 3.8, 5.0)
env_3pf = c_J * fac4 * math.sqrt(Z_GE * N_GA) * make_3pf_density(r_nuc, c_3pf, A_2PF, 0.20)
d_3pf, _, g_3pf, _ = solve_fenchel_primal_dual(K_EC_std, cr_ker, env_3pf, rho_2pf_u, None)
print(f"      {'All-71 (point-proton 2pF, Rp=3.957)':32s} | 51Cr >= {d_pt:.5f} (gap {g_pt:.1e})")
print(f"      {'All-71 (3pF central dep., w=+0.20)':32s} | 51Cr >= {d_3pf:.5f} (gap {g_3pf:.1e})")

# Robustness of pointwise violations of DG, mDG, mTG under skin, diffuseness, point-proton, and 3pF central-depression shapes:
env_skin03 = make_skin_env(0.30)
env_ahi    = c_J * fac4 * math.sqrt(Z_GE * N_GA) * rho_ahi
for ename, env_c in [("dRnp=+0.3 fm", env_skin03), ("a=0.57 fm", env_ahi),
                     ("pt-p Rp=3.957", env_pt), ("3pF w=+0.20", env_3pf)]:
    v_dg  = float(np.max(np.abs(C_dg[mask10])  / np.maximum(env_c[mask10], 1e-30)))
    v_mdg = float(np.max(np.abs(C_mdg[mask10]) / np.maximum(env_c[mask10], 1e-30)))
    v_mtg = float(np.max(np.abs(C_mtg[mask10]) / np.maximum(env_c[mask10], 1e-30)))
    print(f"      Pointwise max|C|/C_QM (<=10 fm) under {ename:13s}: DG={v_dg:.2f}x, mDG={v_mdg:.2f}x, mTG={v_mtg:.2f}x")
    assert v_dg > 100.0 and v_mdg > 2.5 and v_mtg > 40.0

assert abs(fenchel_res["All-71 (2pF, dRnp=0.0 fm)"][0]     - 0.8804) < 0.001
assert abs(fenchel_res["40Ca-core (shape-free box+L1)"][0] - 0.9119) < 0.001
assert abs(fenchel_res["56Ni-core (shape-free box+L1)"][0] - 0.9484) < 0.001
assert abs(fenchel_res["56Ni-core (HO fpg valence)"][0]    - 0.9712) < 0.001
assert abs(fenchel_res["56Ni-core (proportional 2pF)"][0]  - 0.9763) < 0.001

# [2.5] Residual Gallium Anomaly Significance under Fenchel Lower Bounds
def ga_significance(scheme, f_cr_gs=1.0, f_ar_gs=1.0, rescale_exc=False):
    R_vals, sig_unc, best_cor, (de_m, de_p) = GA_DATA[scheme]
    e_cr, e_ar = EXC_FRAC[scheme]
    s_cr = f_cr_gs if rescale_exc else (f_cr_gs + e_cr) / (1.0 + e_cr)
    s_ar = f_ar_gs if rescale_exc else (f_ar_gs + e_ar) / (1.0 + e_ar)
    scales = np.array([s_cr, s_cr, s_cr, s_ar, s_cr, s_cr])
    R = np.array(R_vals) / scales
    u = np.array(sig_unc) / scales
    c1, c2 = best_cor[0] / s_cr, best_cor[1] / s_cr
    V = np.diag(u**2)
    V[4, 4] += c1**2; V[5, 5] += c2**2; V[4, 5] += c1 * c2; V[5, 4] += c1 * c2
    Vinv = np.linalg.inv(V)

    def chi2_R(Rb):
        def fe(eta):
            d = R - eta * Rb
            de = de_p if eta >= 1.0 else de_m
            return float(d @ Vinv @ d + ((1.0 - eta) / de)**2)
        r1 = minimize(lambda x: fe(x[0]), [0.98], bounds=[(0.5, 1.0)], method="L-BFGS-B")
        r2 = minimize(lambda x: fe(x[0]), [1.02], bounds=[(1.0, 1.5)], method="L-BFGS-B")
        return min(float(r1.fun), float(r2.fun))

    rmin = minimize(lambda x: chi2_R(x[0]), [0.85], method="Nelder-Mead", options={"xatol": 1e-6})
    return float(rmin.x[0]), math.sqrt(max(0.0, chi2_R(1.0) - float(rmin.fun)))

print(f"\n[2.5] Exact Residual Gallium Anomaly Significance (Cadeddu PRD 2026 Table IV Covariance):")
print("      [Note: All-71 bound allows 12.0%-13.8% reduction -> leaves 1.71s/2.00s/0.07s (does NOT close general 1-body BF);")
print("       stronger exclusions below are STRICTLY CONDITIONAL on an inert 40Ca or 56Ni core.]")
for lbl, fcr, far in [
    ("Baseline DB (1.0000)",           1.0, 1.0),
    ("All-71 (2pF, dRnp=0.0 fm)",      fenchel_res["All-71 (2pF, dRnp=0.0 fm)"][0],     fenchel_res["All-71 (2pF, dRnp=0.0 fm)"][1]),
    ("40Ca-core (shape-free box+L1)",  fenchel_res["40Ca-core (shape-free box+L1)"][0], fenchel_res["40Ca-core (shape-free box+L1)"][1]),
    ("56Ni-core (shape-free box+L1)",  fenchel_res["56Ni-core (shape-free box+L1)"][0], fenchel_res["56Ni-core (shape-free box+L1)"][1]),
    ("56Ni-core (HO fpg valence)",     fenchel_res["56Ni-core (HO fpg valence)"][0],    fenchel_res["56Ni-core (HO fpg valence)"][1]),
]:
    _, s_pn  = ga_significance("pn",  fcr, far, rescale_exc=False)
    _, s_het = ga_significance("HeT", fcr, far, rescale_exc=False)
    _, s_gs  = ga_significance("gs",  fcr, far, rescale_exc=False)
    print(f"      {lbl:32s}: (p,n)={s_pn:.2f}s | (3He,t)={s_het:.2f}s | gs-only={s_gs:.2f}s")
    if lbl.startswith("Baseline"):
        assert abs(s_pn - 5.44) < 0.05 and abs(s_het - 4.59) < 0.05 and abs(s_gs - 3.80) < 0.05
    elif lbl.startswith("All-71"):
        assert abs(s_pn - 1.71) < 0.05 and abs(s_het - 2.00) < 0.05 and abs(s_gs - 0.07) < 0.05
    elif lbl.startswith("40Ca-core"):
        assert abs(s_pn - 2.70) < 0.05 and abs(s_het - 2.71) < 0.05 and abs(s_gs - 0.96) < 0.05
    elif lbl.startswith("56Ni-core (shape-free"):
        assert abs(s_pn - 3.85) < 0.05 and abs(s_het - 3.51) < 0.05 and abs(s_gs - 2.15) < 0.05

# [2.6] Universal Energy-Dependent Solar-Neutrino Law (Refining Elliott & Robertson arXiv:2610.22219)
E_sol_grid = np.array([
    0.240, 0.255, 0.275, 0.300, 0.325, 0.350, 0.375, 0.395, 0.415, 0.422,
    0.500, 0.600, 0.700, 0.7473, 0.8110, 0.8633,
    1.000, 1.150, 1.300, 1.3520, 1.4465, 1.600, 1.720,
])
sol_k = {}
for Enu in E_sol_grid:
    Ee = Enu - Q_EC + ME + EPS_REARR
    pe = math.sqrt(Ee**2 - ME**2); pn = pe / ME; q = Enu / HBAR_C
    gm1, fm1 = solve_continuum(Ee, -1, v_std)
    gp1, fp1 = solve_continuum(Ee, +1, v_std)
    j0, j1 = spherical_jn(0, q * r_nuc), spherical_jn(1, q * r_nuc)
    sol_k[Enu] = (pn * (Ee / ME), (gm1*j0 + fm1*j1/3.0)/(math.sqrt(2.0)*pn), (fp1*j0 - gp1*j1/3.0)/(math.sqrt(2.0)*pn))

H_2pf = float(np.sum(wt * C_2pf * K_EC_std))
sig_2pf_E = np.array([
    sol_k[e][0] * (float(np.sum(wt * C_2pf * sol_k[e][1]))**2 + float(np.sum(wt * C_2pf * sol_k[e][2]))**2) / H_2pf**2
    for e in E_sol_grid
])

def pp_spec(E):
    E0 = 0.4234
    if E >= E0 or E <= 0: return 0.0
    Ee = E0 - E + ME
    return E**2 * Ee * math.sqrt(max(0.0, Ee**2 - ME**2))

def fermi_bp(E, E0, Zd):
    if E >= E0 or E <= 0: return 0.0
    Ee = E0 - E + ME; pe = math.sqrt(max(0.0, Ee**2 - ME**2))
    eta = -Zd * ALPHA * Ee / max(pe, 1e-6)
    Fp = (2.0 * math.pi * eta) / (1.0 - math.exp(-2.0 * math.pi * eta)) if abs(eta) > 1e-6 else 1.0
    return E**2 * Ee * pe * Fp

print(f"\n[2.6] Exact Integrated Solar-Neutrino Capture Rates (Refining Elliott & Robertson arXiv:2610.22219):")
print(f"      {'Model':12s} | {'pp':>6s} {'7Be':>6s} {'CNO':>6s} {'65Zn':>6s} {'pep':>6s} | {'SNU(fix)':>8s} {'z':>6s} | {'SNU(all)':>8s} {'z':>6s}")
sig_snu_comb = math.sqrt(3.1**2 + 1.3**2)
sol_summary = {}
for mname, C_r in [
    ("2pF (DB)",   C_2pf),
    ("DG",         C_dg),
    ("mDG",        C_mdg),
    ("mTG",        C_mtg),
    ("All-71 opt", fenchel_res["All-71 (2pF, dRnp=0.0 fm)"][2]),
    ("56Ni opt",   fenchel_res["56Ni-core (shape-free box+L1)"][2]),
]:
    Hc = float(np.sum(wt * C_r * K_EC_std))
    R_E = np.array([
        (sol_k[e][0] * (float(np.sum(wt * C_r * sol_k[e][1]))**2 + float(np.sum(wt * C_r * sol_k[e][2]))**2) / Hc**2) / sig_2pf_E[i]
        for i, e in enumerate(E_sol_grid)
    ])
    e_pp = np.linspace(0.2335, 0.4230, 400)
    Pee_pp = 0.588 - (0.588 - 0.577) * (e_pp - 0.2325) / (0.4234 - 0.2325)
    w_pp = np.array([pp_spec(e) for e in e_pp]) * Pee_pp * np.interp(e_pp, E_sol_grid, sig_2pf_E)
    f_pp = float(np.trapezoid(w_pp * np.interp(e_pp, E_sol_grid, R_E), e_pp) / np.trapezoid(w_pp, e_pp))

    w862 = 0.8956 * 0.555 * float(np.interp(0.8633, E_sol_grid, sig_2pf_E))
    w384 = 0.1044 * 0.575 * float(np.interp(0.3852, E_sol_grid, sig_2pf_E))
    r862 = float(np.interp(0.8633, E_sol_grid, R_E))
    r384 = float(np.interp(0.3852, E_sol_grid, R_E))
    f_be7_gs = (w862 * r862 + w384 * r384) / (w862 + w384)
    f_be7_fx = (0.944 * w862 * r862 + 0.056 * w862 + w384 * r384) / (w862 + w384)

    f_zn65 = float(np.interp(1.3520, E_sol_grid, R_E))
    f_pep  = float(np.interp(1.4465, E_sol_grid, R_E))

    e13 = np.linspace(0.2335, 1.198, 300); w13 = np.array([fermi_bp(e, 1.1985, 6) for e in e13]); w13 /= np.trapezoid(w13, e13)
    s13 = w13 * np.interp(e13, E_sol_grid, sig_2pf_E) * 0.555
    e15 = np.linspace(0.2335, 1.731, 300); w15 = np.array([fermi_bp(e, 1.7317, 7) for e in e15]); w15 /= np.trapezoid(w15, e15)
    s15 = w15 * np.interp(e15, E_sol_grid, sig_2pf_E) * 0.545
    f_cno = float((3.102*np.trapezoid(s13*np.interp(e13, E_sol_grid, R_E), e13)
                   + 2.304*np.trapezoid(s15*np.interp(e15, E_sol_grid, R_E), e15))
                  / (3.102*np.trapezoid(s13, e13) + 2.304*np.trapezoid(s15, e15)))

    snu_fx  = 40.00*f_pp + 18.75*f_be7_fx + 1.55*(0.83*f_pep + 0.17) + 3.00*(0.88*f_cno + 0.12) + 4.17
    snu_all = 40.00*f_pp + 18.75*f_be7_gs + 1.55*f_pep + 3.00*f_cno + 4.17
    z_fx  = (snu_fx  - 66.1) / sig_snu_comb
    z_all = (snu_all - 66.1) / sig_snu_comb
    sol_summary[mname] = (f_pp, f_be7_gs, f_cno, f_zn65, f_pep, snu_fx, z_fx, snu_all, z_all)
    print(f"      {mname:12s} | {f_pp:6.4f} {f_be7_gs:6.4f} {f_cno:6.4f} {f_zn65:6.4f} {f_pep:6.4f} | "
          f"{snu_fx:8.2f} {z_fx:+6.2f} | {snu_all:8.2f} {z_all:+6.2f}")

# Energy-independent flat -20% ground-state reduction comparison:
snu_f20_fx  = 40.00*0.80 + 18.75*(0.944*0.80 + 0.056) + 1.55*(0.83*0.80 + 0.17) + 3.00*(0.88*0.80 + 0.12) + 4.17
snu_f20_all = 40.00*0.80 + 18.75*0.80 + 1.55*0.80 + 3.00*0.80 + 4.17
z_f20_fx    = (snu_f20_fx  - 66.1) / sig_snu_comb
z_f20_all   = (snu_f20_all - 66.1) / sig_snu_comb
print(f"      {'Flat -20% gs':12s} | {0.8000:6.4f} {0.8000:6.4f} {0.8000:6.4f} {0.8000:6.4f} {0.8000:6.4f} | "
      f"{snu_f20_fx:8.2f} {z_f20_fx:+6.2f} | {snu_f20_all:8.2f} {z_f20_all:+6.2f}")

# Assert key solar refinement claims:
for m in ["DG", "mDG", "mTG"]:
    assert sol_summary[m][0] > 0.955, f"{m} pp suppression too large!"
    assert abs(sol_summary[m][6]) < 1.60, f"{m} solar tension exceeds 1.6 sigma!"
    assert sol_summary[m][3] < 0.70, f"{m} 65Zn (1.352 MeV) suppression should exceed 30%!"

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY! Total runtime: {time.time() - t_start:.2f} s")
print("=" * 78)
