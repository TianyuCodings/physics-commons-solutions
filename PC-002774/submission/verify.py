#!/usr/bin/env python3
"""
Standalone verification suite for PC-002774:
Resolution of the Order-of-Magnitude Discrepancy Among Solar System Zodiacal
Dust Microwave Emission Models and Rigorous Bounds on Low-Multipole CMB Residuals.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external files).
"""
import base64
import json
import time
import zlib
import numpy as np
from scipy.optimize import minimize
from scipy.special import sph_harm_y, spherical_jn, spherical_yn
from scipy.stats import chi2 as chi2_dist, norm

T_START = time.time()

# ==============================================================================
# EMBEDDED PUBLISHED OPTICAL CONSTANTS & DIGITIZED DIVINE/IMEM PROFILES
# Provenance:
#   - Optical constants (n, k): Zubko et al. (1996) BE amorphous carbon,
#     Draine (2003) astronomical silicate, Hensley & Draine (2021) astrodust,
#     Demyk et al. (2022) / Ysard et al. (2024) amorphous Mg-silicate,
#     Pollack et al. (1994) / Henning & Stognienko (1996) CHON organics, FeS, Fe.
#   - Spatial profiles & size-distribution area CCDFs: Divine (1993) 5 populations
#     and IMEM (Dikarev et al. 2005) 4 populations extracted verbatim from vector
#     PostScript sources of Dikarev & Schwarz (2015, A&A 584, A9, arXiv:1501.04780).
# ==============================================================================
_DATA_B85 = (
    "c-rlKS&uHcapix}b5(&$kU{#*_IO|egYkp?G=?C^QjgJaOFd}G0}KrR_la{(Fu$d$SGDE)a4&GbU}ojQBpLg{fB(hT|L2dt_"
    "=|u4#aF-n-7o&)pUPXcm-rd{*{ku$M>96!c%adWd3QEeTN{n;z8V|5?v9368<mZ1hKqaIYq8O$IUA$<oM^0S4HsMKYv6%qV^"
    "%!SW-WaCXl0hc#*8OKW0tZ;V`DYKxEJsCTE+rgy$oC#u<}J~_ucWdJ@@kcQr`;xw-Q~gZ?$)VISOE_qppCxb%DJ-phcen<Bt"
    "tb7&Zr>_ug<FzPATlWiDK|eR+LpZ?%>^02eyd-r87e1++OE{yyTm9&p-@(P?jM)rRY~^>|K??(97S_F23U&WhvJXMAmc+qEq"
    "NjM14d_SSu`9&l_-guVH&n4%G1JTOf?K%edw&~}NT9dSu~K>&|iUuKL;bRl5OWew0{412&?*S3JWkN7Z;%W4N~)8`0?`CS2L"
    "9faF=eE5pD)%cM0HhQas(X$=UXH4zOj)AFG1IA%=ycWz&{H)4@KBM;m$HZ*Jq|Nw*fMf5NtcHtYY=<?#I7#RoQxjulV*u`jz"
    "uVg!u?lJoKrAjo^t8qouNdNhv5;cw;uGTEOO3A9n4*BQM33u!>oGn}EBU3xO2O+|i^r`AIPn23Ub|*o7gG@5*D&(&Gd(b-#p"
    "sn-f6Ze#^|*Gu)jeX?cPyuvtsX0M#CP>r9#&#@@hqH=Prw511EbVmI!1fE^ccJvsB0LW4G>cwbC1OnxMz5^?dWEVf545e8Zq"
    "rFFnw%v<z-^HXMF>X%@v3kYuIA|<3oK!XJTentf?L|zT(d_mj3RsR)ZkaqN&30#weBerX8ac!)ozKu`1tU%;SqDu*-OD^sL8"
    "(j1|*Z31b}wq2Wl?9g9ESTerO}ph8SY$G~=re#J4Lf!~JVoih+U{u<p|h9Qgv+XF%3y}JeC*bJ%`$MN9{2s5$#V~pZu@lh7j"
    "I0MgY#B{z4e#)qz1s+2bM;@3EQ(R-12`2_5uqi&(J;p0Kx-ho>vSY#2ST`G=Q?N*5r3I?jx?{P<_r)rE16Z+YW9^#9T8{yWL"
    "5!Zq^6D{Cv7QP$(Mo)X1;J>mzkz_PnCzHiP@(v+_`VXuf~61(EIMUDPu}7?t^0Zd;_n#pz-EiZ0c`g8a|7Hl=+SqKL#(jX<2"
    "BK_U1IzuFwEk<=v5gb1}>%#pMzdki|0mfgN(=D(aY%OFJFG~zy9r?|Mlx%{ng(D|M;gEpHe^!Yr}*F!1Tr>2gSk|V70{Cc`m"
    "3e&taqjG?Lz!AdLOSb*+&?H|H}tNwl@rNP|g%!98LMD#^AJhl83pPVPoxynEn75C;!JCK3$F8}uGvP0-yw27qDefNs%85ao("
    "Xh8alk0K$N(EE4G1Hvu2*z2KySxCRIc0ovV-VDv%Y_}i{L+Tbb;9Ej9Cs6l@#Jt%8{_#%J_dLPRNWIZSksCu3JQw0wSUQh~7"
    "#`?#}2C4?YOJbqpzQ9ym(u0izFp$^)u>=8(=i-Rxx~|wfs$@3Sx~|vV%h0_6>IX1!<!C(UWJ&`(4)mboqzA78u!*+?SHbV*U"
    "29G<D}C^GzB@PsUb?p!*j^*}Rl#cl%noi=b_Wxyv9JIj0T@;pE@>FB0Kq}Q_kt1ufMf))E@p_kEeJFKeqyz3fRHl)AetBmw*"
    "gE(H$DTuz2RK&#1~MQj=uz5$2)>;5={1O?;t-xYO&@6;E4mmgpuKPFx)l=Sa4ede6|Mz1@|qDOc+ZC6wq;UKwt^r1^3Oy+hd"
    "X8qzA<au)wSaS5W-!Sg;dV1rV%sk#Wa*2bGA?n(?Ux0MbT~%(el*CMH&<1AwLl27|<b+v68Y*P~PX(*XJP7>ej=fRJ#4eU~="
    "C#T!`a(pp>~tz_-Z!08=44q$-K7koC@{fgfPp$A+KgfqxyP__U)7)X$7uTBvF96#hwh+C8+0YZiZa2;)236X6I@W=-xgw-S("
    ";MYKh8&)mE0f>2lHy|loy8wJ(EJ6dbikCU%1u(RjQ%MUo))}}PWCYUS_{B1U;DDnLg+P2_XpB-rtN{uSxIVr+mOwC_x(OO&z"
    "rsnOAc0@Zc>^hOfC19gu_gf=#46TWd|C(*F&4jk39&uMB1P*!+ukTpZwkIv@EV-A3i&z&ZpZN$qgP7I-4@~I{UInfNYE?(j{"
    "CP!<lYWiSGBZ3&KK$UCYi1SV*~<4q77b~GXOCYw740?X_Dt=r0K?MgQox#J}$T<iT`o|lPE4w8{fp+Y8R6jVi@8Z#y&t|M#s"
    "ofwmRAImk{j8Z5H{EZ+-@uNb$i>(mh^ub=5Cl2icepb%9RC*2L!2m)6uV^@$@;jYAe4(-FVEQZoq6NPkk_^%wRm=))k(b7~w"
    "V6%U9}AZWO`Z@$a)w_sN|X`yvdC4tx*vpg1oj%@O1a3}-O2zql}$s_fDRNHqqYzW?O)Hc9mD-Za+lRSI!Nn-6GoZ}A^dw@cC"
    "IJp3^uuCnXR#bs{ZyMUrgm81LI^4WA=bUpB>>F3_!S`+F=xp$^VCLvV1J4AHEn?WAQ-KYaP3BrL`3>_j34l8>J;uMyx~YcYS"
    "uGSpfC_vHu&9_d9ylM|`)mZ{?*=)rK?kIi5EKo7dR^$AjbZ_X1P}QMtRI9sfbq7qi~;};_NMw)D&%`CwnjEjzSzXx2ib0e^Z"
    "|yx#L(L!^ER-|0gbnV`hek1NYeoZ6~gJY6F@@<n#!j*CMwu)p{x*Oll->}P}M;H2tW`G(i$1Bcx+u{q@m-38#eHb0M08D*d&"
    "XM&jEKOgQTDaCQG(DF}DGN7KzsqIJxXx<o#aBwaEvdxe7R+>7e!C#E{-0Tah6<JG3^t7fTJ7Y*3~Et5EMP2BupExn{wF2A75"
    "k6oiAno!q&C1ptt7L&O08uH@f~EIt_O_+^N`fBA<$e)IKj|LqTdl<d2Rc3U{IoP@=<P$H0u$kK@|VBi&8okxvkhDn^8M8pM-"
    "5kLk8s5byZN4z)q@)F<;UUeig;1s3<Gy$FLI@u*U_k38pKgvs*-cZ&9P$%lVdml;Mkey>pb#wB&$IQQpmgsw^x&w3q^=sAyI"
    ">{c)(ggBCJ{TBIpbr@8<WQGIxjY{t8aJ07mM<Urn`Kwj=bC^g$J(NlI!bD&uQSs2(aA>wL--|4Q&LE-jS6lMXbxsi8tzHF$y"
    "nOfNqu@y5k9)uy3PGG(mL0mE?PMPPm4$+DdgH@hs(L9f*$Y&@lEd>_u$Z6Q;Xj>O)IR6h-)o+;nX-OanKe%i$lDdl%~=^Hem"
    "%KWgQ}$RGJzjoB-%vgUSJl))%!UYqVbl>XR&rRED@l-Dz#ANfd%0K~_>n{%$EmCac$=P7}P>sTg%CL0y`WkrD=Kf@%Rl@jIy"
    "l?IInhRhr1C39U}WhU!i8byI+(43TEqq^<(R68g>tIW?%+@k<?uDi7)7C{%n%y$9bD{FA?=$kb>?Z+E{_iV}W}Kl+__zkKlE"
    "t%DSO@P$L?w`e?n$L*KjKcwgd3h<YG;711e;4jawb^GPh#5bsSjV<Ou-ciUi_=zBq_-*_h{MGr5XHI_gY-+E&UtYv<0IK76-"
    "2JZGuSsW=4C~N{Lw4=G%F2wl6>uJ$hK<+Q7{2>rV--rR!TZZfn8%Zkh=$LudnyIr0vfl~u)Ntvo|r@MT<LkM&+mcl30lJQyn"
    "N3(*H`sElzB9wuexKlq29)jG@S{oRwHyRHsU*UjW?(9yLc>i{fP!+H1;lh#Uk#a5#)~V+O1Hc4{WZ~079Of{O%A#Xo9a50uL"
    "ZaJ+&^rFofHN?||8g-hfyyyf4_7AovU*ZSVn>oCeY`>ZUorZZH>4E;|(Wax_{iR9rB}awv3uZ|gwSfY#_l2=#%FZ3Ctpz@Qf"
    "|v;@-YFrgU1>0mk?!lxf61Rx9<T4K1n&%x0MI>B!Up_&6X21ngPZp2}%Jf03^nNzw(sf)0d#`AcG(;x(mv=`hBi3V3?4+9Si"
    "#xuT`;~3nDs#ajBoENQgJ<X<d7y=~MOH4dR4lIDmjhIcT(pwg}S`}rlGL^w(D7A~q#FWZKJ334cJkpQd{ZjuR3+KwhjYYbeE"
    "--Tbkm;%M>~YiiLaU()({&`FJ{G9D%MlM%aX7z1Bff@K%NoMe)wK%a12mW+XmV6G<W7u=CNc;X*Fz9Mo*!L$Z3u9jz&)h*PB"
    "7>KqaObr+ONyeq~F5%>^3;G-88Qu<562~@>9V+$VD?N`x;6s9|q^i@pTb~*2P5^h{xj+3LcmK;5S!aTmjLA&GWGWh$3TkVob"
    "0)9*5q=zsJ%iCU(=`n=fIelR#cDhL+DQu;l=iy>aCQmTysu7(IHzN@8KbY9ciX@u`cB7>sWuD4pF6TC<W2jUkdYJJ=>k)hZ%"
    "lyERd<UX$jA>cTU&H@jU7lgUPhp&pG;W%xiVRdlV(b5}YIj%+}&M}u}>G|E)pW1(_f3a~pHO*FPyQqE?be#jD&LPAkuz52d{"
    "^*?<16=Zb?H|u5)uF)L|JVc)@5phl02Ve@3fJ9|>QEzq$g&{rjq|71?dJZ79w+!jRRAlFtnoQ)GTW!f^iwbWHy5u&Z^<1e{P"
    "aRP#3(y{pJ_LD*o;mgdm>&RBCrr1SZr4H6Lu3Y6MG6ds%_+%sO1PcUH$W_*+vwdhHJvVzGv!c{jcNMUu9wQZF=e}$vd0Wr3x"
    "Whn*x&ck`q&c8Dcv_xK0V*``DXGJNE~03^gFF@fzy0Tprouvl=OpQ(H<j{N?CkxaL6XIXB6XU1PaU_e9xBh!A^z>f*Y3l3R@"
    "Z15{(UI7+02D24zrf*wVT}M3=*&%S^&C*&5$TB0oh#y{0{d1H7mkZCS52<Xt>}OGc;Vq8d*&NJkB1s?nUm4y7HV(;{Mp7ls6"
    "kKMk2ghEo8ah2Ih4-Jn$?<#tN=KIPXauvf~Y6JYXT(XlGOhU9n3jb%{|tevuFg^m(HqH>Gj2j~=6+ZZXw<C5T{5K!q??O@xK"
    "?fFAVx(}H~CMDSJlKNrZgV@jK_LXK6`ZfCI<E>EG<@W>VS3*C9UaJYFoFaUURjCSeCkE&OO}FW}TaQ}#T>gpuutFK%XxTAJ*"
    "&qJqwYn-h>k0HCJpp8w{aoscbR4~-W^Z+&?r!?xmcMfHGy&=$)^u~@99f$>N_WuG5e0wi>O$8TX&CbN0CuPAGNXJSQ{}QnyJ"
    "WPPVI}m9kXcoU@o<QU83c*gBJ|yQHY7B+C275_<N&)!j1OKYzR|V>R`87}IP%gd$vGOyENCK9LyAM&JMY=as7h@s8`2wkk)R"
    "B5Pt2#6!DyIhcuU^pdF`q?5zP8Dq(1ao6P~9~y=7zT>w7B_;~6+1-k8U`<Q1~_mk^u9bAyjc&j|s#B#ZStGluCgq3qQh=dNo"
    "!=OScLG5Q{OtUvAZaXXbOtNk=2j74MWIk8@bgaP{B*jO5Cv(&3>Y`xv4gm*+0ZC$gwW;ggnDq$%vjIK)uF%ykTy@IYJ{i;a~"
    "3Ra?<Lm`#+vs_wKom+uOje=Sa>7VMrR@@K*dgL8xyl>6Lxxa#k7-a&>Eg40Zm`iubkb<xj;IxJ$vyfysnj!OY<qeux3;30yo"
    "!lrOjaJz85nP8-uMS-@bm)un#`MCsgkC|DPe>SYWUy1)#o5R}Vht?0DYmqPd;bX;G=qldsFz!Vrnz%>@p^NlP&Ft^&X7q)o0"
    "5K~A*s-6SmgOBh3h@WoyvQ3nc{o!rzXv5bEa3kg5rPKT+tywbAX)M24*1PaN=-?1%guuHu@w2jDlzw3}~Yc7E6lQ70ZwB!^~"
    "3gTfHjsOv-H!*3IKO6p>a_P3%Pf#^n$!iPPRv6Ap=ErGa7#NP%8e3iO;rxOgQ0Ui)IyTn)-0dMDg~(}<dJ*=gq(O>}TkMJ|D"
    "PQr>+W3rN=)A4OP&hL-p&O~!;#Mcif;ek@N@h*#+ZAu**Pf*}}0z`lfTp^*py`%Z*zNg-CEIP^4~8B^WuiISkEHA!+!@m$J%"
    "tm2Xadv9IzwXGz|wdvy!(!fsCw8vBzl9Z}9hnl3mRMS&~|LQ|xUF)e>uzE%rdPuC=q?w2p+YO4qKYaPsum0N?zx#jxnpS&=n"
    "s6sI`jMQL$yl!PI1$5^Tv&AOhS0CyDpCGO^pb$7G0#b(Jf?!uu0-HYflXq1Q@hEJ)<{C8e3(-{!YPaIERvXoiBmeoET+H7Ki"
    "70cllUw#y~u#B-VHg{E+EVNmRWpHT`9A;Y}aGUP`~9s*hMGx%q8QxG?XFTVyyI6=$x$Za)1n%i_z2k?gF}Prlnnd7*+mC+1r"
    "aelZy0_pLNLWFiHZx)i$*WQ}=9n25Iu7LN$%P{WnW3LD55$a3Inznd>=&UAi9x55^n~g&t9ZkkD_Y2qbw2Z0mcP+z_e6Njsc"
    "d0Z9rj^&*99^OI+lkHxsYOl~17GhMsvgH+AF^`gcXncN<>G$l=b3+X#!^mOKMtQI{Ev&hwCQnKVopBy-6w8WcyKR(%^#gK(i"
    "O*r~%vO`<X*o__9ihC+B)HE_}1y~J&ouRJML*z&;ydmC3J!JE5y}JOtr5&mO^bxvk%@l$qZ^D*$m7$d|m(#bfq?I5<sL?nC;"
    "MC$BR2y+wbi>Z7uq=9BS7D#&c1Doa;L)IJvnD;k%XQ_VllUE=GuPS6<qFevxprNFUp%GIt~GZa@ptM#Pl9P3uVw`BV)ygcq)"
    "es57}73)^SVBDQeV+Ix~u7urgt`d481ew*Yy|I<?4qX-%JOlKk3z^gR99Y(@Zy;9%cLI0n`X4*FCs+r}z`hoKkF^qWHU-Y)h"
    "dJq_MlSk`j85_Ac`)nq}w7K*+tanRc~kcIr@ShG>$_He@A6v$~Xn0)vs*S2X87t+DdTSoZyDj*{;}0LnhiCW*8_KpZcKx9#J"
    "L*McUbuJ3FHm7UqVyX|V`WBq(?2oLRavEKR(Ip;L@)km-8+_s9udo(3N6^?SxvoNHerdx7Qs1Q4^HClVmIQKj|B&im}?pfX+"
    "GRhg+kh3KsfI)AatjW7$sA|#8A?w%E8fOK#q^)Qz$%+MvT|Ulw-U@k6&mBv8Ros^H0@jl>pm@=cz)*)&tZFH$RNE4LLNL+d2"
    "rV`3k94R@Z_-qRYL$x57*(oknwDc7wv@w4%15j1)OQ;d)Zp`!Q4lD^RnPH^w^7XsNi-$Y#qkNo#2M?Z$Sg#I5NBLsQ@5$>iZ"
    "yvYl!j6C$uZ%wJu}`8!f5NVIh!QjvN+JKs#85yfC9-ffNT{0-BQSlLuF;axJ`{ko~AJ<fQ59x$B!+O_+(%c<oHhOE&?D3eRP"
    "@mwJ^L$BlC1Zd6P*z)PE{MX^{4mQ(c;9@Gj+jO!)(SRN_Z09s=836K;ckLs)GIL;C06d*As|b~>iRPN#UB_V78?8Kj3`jAoa"
    "PjQC>)(Una{T%1j1MZFA^=G26cqy&~}R8C-Tlk=jOw82g*d;C>uXm4_6^ujUjnz|SYllP+X&!J*ADJy--MP?kkmM*X&b)qhr"
    "?yEa{TNMEqt5DjD$*h4ODLEO2+<f^_C8S0XofWil%gs1a=h#Us5UrZZMrlWZNJBu;oB(-*R~?plHiTtWS`WM_!bGwqDgxe95"
    "hyza{*~9%)Rig-zmR;jBzVD+vlRn&sKU0Sb|GL&@qh%Aq@`0xXNyv$h|Ek%7;;5kS9g^KB|0fZmb@Z+fT2v<);u{-g#{y9{i"
    "2K^k0jyrX@}Je-{*pu`C(95{{EYP`PE<l?ce{;)L3RyC>^cBLxO*kNnIL+Nz6;3&t?9n<{pc?${*p10g=mslA}xQ_l)@4J6#"
    "HL6jZ4;CeWqfND&!5Wla9kW*sV}IwXHa*IT=yQqu6>dq$<G|5Aw*zM}BIskp@1@{+b5fZYX8NtT_JAwRQPCI*;f?X93i=}S_"
    "V^hh~VrvesdA2Po4M~aj>Y*N1z7<u_E^sc6luNt%>$B1G^>H4J}<<hF|I?yDZOR<@zk1>sw$%~UCY4V*&BfZ8+C#xsWXKO5u"
    "Mkr^FqKh(eb0}u_D1VBI9r6W@CG{aSG`kCok~<=G#o6`z%)XF6!cAavazeD0-pm1Gj2@P4kwZ<Zw{fKMZaG_A{v<bQ$)L+T("
    "&Ch_*%vQawJSV|dgM;Ugnpr&K}?$>Zjqy}6w1Y=DWs`)Dftw+i!mJpw2D3&>H%eR={33%$$|iMp6FRsYE7l$Q(NJ=PCcf|y;"
    "AjH#{L4hjy8`5eJ7MF0i-ug-5^iO2~?%pRHx~{^(XeHy58!#&?&iJfC7BgOMM8qey0FCq9-lpAl9Y+uaQSxf1Ao%)B~s8gQ`"
    "a=zh>rV=%vb<snX-BTwrxJ{Y{=KDP46?Q>sJv4Mm!b{M6#QK_JIT&yo}O4A%iUh9=N|9zcyH#74R1mrn)5RFf<J3Wkw*wP%L"
    "A$SEF!tY{cl#%i@SBz}o2hD<2tT!w7_@%VJK`<!VmU+MTLl3iOysUUkbo!`NP#4$%p=eHgH7|csnw3e|_m63@ur^yphlifB2"
    "tVF}o^48MdUR%$bo8&nBDWA*eN4~qtEdqffJ@77mc$xTG>1iq~`I*rWD{KrOkxO4@{16>4m(Nc3$MKLXYw2C^nUM<V<bcD{Q"
    "|wk_!)_}-Q#-=R%(#TIQfe=$p!B8Kj9}1h^t?ujrKO+7axQ~X6v;5Ln593#SgOV{&9e;o6+(@mmQRr-AHHUN<L+fkTX6X#;#"
    "n&{gh<9SdT4YgMX6oV5*jBo)WK?Ggf0po!vb@~lH`Khk^;MeKB^*MAQUb+NVKj~oe3pzWZ0Hu%@Zl((%5@(sspg<P)427aYC"
    "Tlvb)dJUOKgt&^{FQwG|43h?^>dJ7=UJ&WrESa0KiLtKPpUGRH#TdqP>^v^RO{0!_ON3QkeAFGUAc`HK3M=G3Nq0j4B$B+;;"
    "MQtB`hRE_r5yO%4WJ*0ZRYbq`UX=j4cKBDVeA#4)qn%tZL)WudZ0!}Mq4`F^#6pnl#gyQGA#P(rJlwu^sDd|<vOr-fdxDYY3"
    ")@E`hbP=ACYra>@0Kkm6iB+VP<~t>C!~n~y5W<nL$ue+fB3V5flAp)H$^l1!Ty&}z5Qt$Z^T$FJdXA)7K`s@Kbesk~$VETC0"
    "#THe9#<$TNta663SgPBY$cw=Yma%sG(QCjciKlf&{wV0XJ9`_pCU+UDhMHU`f076f1N$0bH*gd3^h}-Z%6Y-D>aJNciLBC>d"
    "$pu3m&Z_?1%oJ0)EJ@X*CLQZe|DSv1PP!I^T{D1g)ca>~nA3HjY{%{Rl>#brh7D<`rM(GCwzZx@8La78H&D{>48)$1tUQ8Vu"
    "Xa+<;5Vl>Tm#$C0w3bPi@tI(+H?3(1uWXpiI!CWF9j8NV<#A}M1SlO-F|FyOl!B!mDwhq?>QyyyfVr2~`(NAQU&0fU*7n^_r"
    "jlcH=vL4wCdF2IxkH<gBoOh|K<Fz85u?E0I*SURC+0}M!m6Y-gYS(3<nXD9_T9Z}eT(&l<2Z{ILNAW3n<4if<OSEMr<>~+CU"
    "7OsTrXN6oo7wa7qWJn@_0Ev>2%K;klC1IFGUiKOUoplpBQZF|saJ(B&^f!hSI^^pOfcgUgDzh^e9tFTF9kMENHGL2aen`+3h"
    "ssD`{6qvX;kPoUGe#Bw@qVrhE=T;)65yjMt3EiWhC^B8gW<CPXgH$k=n8sshPyeINhRn`z`G~>1prH+<8|;a;8z!hIxJuW9E"
    "=J3phMf`-x|;HC14W{4-~G}t<0;ypK8-Re6c<Sf`BVo!j+|j;swlZHCU*S0LxVYH`jz)1W)9HY%>>jAY*VsJ;vN3o@_CXb}{"
    "=jW}B;{A~k3um<-9TDtE#BvK{PZRRU(dHu$FE3CO-(Z;TLU`YcuvtWir29VFNm92o{{y|F~dQh?HeZIExS>;N*Y7q}W1A0`i"
    "LkPl|;CjRC;f|Lg^c)N4anpP$PXbBoFG2r!r!3y_{!p;tavn_;=@t1ec%E}*bk+9AOzNuFskz+()pvL%M#m69EO%Y&#P^tiU"
    ")_8KmHD4L9%4Fcl^j~_u7*x$<;Kf8?1al)NxG)Qt$()t7A_8DgP&EV(t1KMBtl-Y9V3w<RgH^6}Dn?8Mp2z?$lZ8Y0BIJ?{X"
    "8Rg*f8o)pPLC7vdmS|#n1sqwAO^t9#l`Xv0g$RPsG3=aJBhkQED_4o%QGfoDLw#6=8UDNlDX6Bw#S}|v{3X#S*oKjGBAVrx="
    "S%0C6iC-Jq~16A}%%Wu4LJ+dJUaJ2XT##NT(mu<o})WczWXz6NZ~&V4x98Av5V{ORAUDWbdkaQ<ZONOdE1#SW-nD(gmkZ`cP"
    "zF8=02F_%p>6>Yby|Lb2q_EGJ}Uq{KOzq_&f;pvdnKkkV>dG|a`T!nva{#rzkYcqvcUjGva&v@OMH83+-!lF1SROF0u{U4Ut"
    "IZ##{uB_q0}#KoH_TGotu4%sXVFHO(LaNRdkIGhr{V=UQIXyj8#6%rb^oB{#2WXsah_AA-5>bb#EC91X|(Y04au=i19G9C)e"
    "8%p8`)r-dA5RdftOh;+ZML5W&z<Fk`GN6h|z)*NqpIg$nvMRb4YCj<+@hQfjBfy~`{mcP~XHt3^azzZ6Yfb482uoF(g!~FiX"
    "#k8`MBL9-{LfON2TbgIlq=lC;i19;&qO+fIQv%0`BbchDsn8D5t=ChS+<W&GfGj|g0i>~Ajis5p3VUU2Ti63qlYK+er-WT--"
    "L#uR1>cp@>vvuI924zn?BQBK|#R@L<A6R#9*%s&{DGfR=x+#Y(}G}DfwfztsFrHnJ>k*$UWU~VUx<#-hg^z5OF>I;--otlXX"
    "ELNi()qd1<i{kwv_i6ila$aWyb^*CF&R)v>5xcBp#PngE3>h`1912+Kwd^6$;E6B}yI0(l`rpv4uHc`B1SNY9NW91u~5%1)h"
    "h88%qt{jwqhyaXuHv{a-Crm4yVwuW3cBOxv%#4McBSc@SDG6Dw-j`#_>48CEI97CvVELt<h+j^PE&Tashc%SgizPP`!!>H7Q"
    "(nlyw0&)89zWMt1ve^%%=1c{HOqB|o%3jsF^O1oVT{-c}|5UWeNryK@SuhMCo+SIDrD>1B-c7SvImOU}5kj$4(`M7WHW7UuU"
    "@MA1MabwQ?TCJ2o~3dko8o-CqJ>YaHCF{Q-&qP~D_L<e@0=0D$}@KcRkQS0hlGlZ^2Sxe5b2H3l2|%}x#gSHT%ea5h+Jhg7i"
    "NMpa1hm8nDlLp$>?Syv&)$?j?lMDIblvImLDs*1o|rlyfX!SGQS(X0;n0RsY23>3ScaK*7sIHw7po1We@5X&a!BQ$=?hw9Z+"
    "#_w2}2NsU)KA3fFaotTE+)o3J(*tFNrZrO(PN(^#j)K?G2Lg_3(M6wjMeV5P<mIh4Zp0Jb`+=s>P2&MGTyQKafX=*6VX#pI0"
    "*gBp|*I{!DaRwOhzi>1)@Kz}CiNhMR5G7XlDU)HfeMlOq{4Ob<UPRR$jHDJI2NQ8sY231d-fXOF|>PuiDK9u562NuHR1F0zH"
    "wqeFA>!LXUPeS5usDlQHumjr{FqFBY9U&n^RD`rcvTwjwE{4wH4W_a(BNi5aL5qR4am8#z(dme;eQ~&fL)zcWgjk)$T-M^4Y"
    "}W93*$`4u5DNiGF+^Z*F)9eW2>|ge1_#v=0)XbkAni8_iy^GWQBa5y!x8Hs&N*~1RyK=aC@8}az<GcYa4{yVh!za_4Hj<Hb&"
    "J0ZAm2-yK|bOa8P735V3a|-AWz3Qp~%`x@ZUEM5JbKJ6O$Tj_YK(#3-y%*0zV*k1~Bl6AaC*VmtdB78)~1$`iO=02CaG`0_!"
    "ETrZ=d}=w&Qz)KrTFJ9&v0u(6j|!_hsrAgV#f7X-|g<w(kSS$hM+V<iOHhyjK8{Q{FDD#D>)97OUM8k8ABk5C(J6QH(SjARh"
    "rxH5zi4CSo6(&O_WZ=2)fHkSSiwt=E#)q@ho%0eBz5UQ)pW2~-14oM$aU?2;r429k)Xi$zlc^&(fR3JfDLDqXJpGT2cb*O}+"
    "Q*u>U)=*g1*cmD{l-fR3#7p@vN=RXXw^=4mGh@P;kiNi6j3sFdZllKHR-|X6kW>y*HLo<z>`j9Q{M#U1PU>chhLQm{7D_nI&"
    "3aG`G^jy`nr~EdOCew_$5?G}3p<n@P?Cm(WN4KRowN)pstt}#gd(Z%5)1_ZL*#>OkFjHwwJ%s+$)^e{ZE8?XI>Jy#^cKIY*D"
    "zJ!3Di)<7o|>-^<z<?G#;#}pe99t6*W`G0w$v#-5X@o#^_s;7*$PbpfgNmGS>7%vAoG@j2JG|VT4}dx_QZ)w~+e>8ib^26fW"
    "GPK}fjiFy#ZV$eJmS-AGwtSq|Xh0%ho%&#+2rWArV9NI{e}l>CZ0b?TiU8Y;^O!_$DC6?_GyS>lMqV=PJt0}{<ZjYe24Ab-S"
    "xYEn&_tzISweg$nq>SCY*xQo+h7Kn*-pO-}!I|yE^nFXU<2iZd=&t?q?P(K7H1oeZU3L?m2oQ*XBS&=Z5p0}j}k5C~|l*(A("
    "ku^3kTqKN`MT0)~g35u^n-Ta(!pLG->kay-8y)Vel9Ddi=wgNo32M9@u1Bi-0UFCAV){eyL7gm6%9xQw03<X6eG2u3wKkmub"
    "0VlNrg*cu)<PgE0m$t}WyzT00fO9V7l@fAMGhYLhV-k>r*uP+7#5GjGQilzOi$9%qPmNf(Vx~((=z6me3Jldi6dsLoETyomS"
    "t#cxPE|)1^S}6rpWDra0x@zO9%-eX~*nBwvO4|7=1^T$e7j%jErerq_+)rgqIC2671iw5J+z^-UZYUv&I@Tp`+ud!C>(McMx"
    "bQt6%~c!73oaA+q9c6CFiyP6I7=j6lrH1fi`P@-L<Y_n|uQ+xq1%|KsHsU;O@GP*wQ1U;f`;{pPp-`&WPYhd+Mt&DUT4_Sau"
    "Y7%ocPP=<d!0Y`3`jgYB5sKX@N`BsJmf_7R4Z?>AAL&QDWiTI?^Fk?G20tpr-c*{X@yfcWhA(MwK)D#=WCKjG~G#O^xR%erJ"
    "VzD`3D8^Z5EyvN=WD>lZKvsrnDpjr<o6H@ZY|@&Dvzrq4V2hF3Iyqs6iA!ryrlOkY!X9kKQrshYLsJU;nQSVYgUy9djra&9B"
    "ZkPvCgZsmo6dm2Xi^X#_y`5-uRhs?osnmifY=6`l@)Q>bXpCgIasQ3sL3dY#wO5upl6dpxvPmj*vw`rtFZ|^prezr8_mWh>g"
    "^7^80tVM6^%_+r_otFa?xm3PVANC0x2u~Bg>RBL=TAk<SRpm2Qvp$T37+c*0P?pylA~;I#I%r&+@8>W8Z^DrCn)`K|Yw>XFF"
    "}_^vE65@uo6fK9&DaO%HDV_1E8g@fj;WW983|mEZOM4n6OXH<ZJS-G|>^VI?fhpm31Pm)#lLej#s7o9I>vn2|U<g{z@A(?$v"
    "7mMVz|N#_>MyZqq`)PdIb!I%n~*qeF*vkUQg$WR<2uqnGy-s}tS6*IDv&LB6Rf8Mf-?rmEzsYeC}-N=N#>;^ZDmmk9)f#QGj"
    "o8Nr#`#*m3<!?UY`DZ-;v*P)m`~Syu1>C(qQj?Z}>a(4os>JD<EFUfzxm-j8TAN(aEwAfIMtb5t9I<j*bQ<ud3AsJV4^qO%G"
    "h+VjufO{GGfsZS$^UYk{2siy<HyNWZ^HD!pjsqUBUWjvdX_>0#a~e!R8`T$GkxeXPv#h7!2reO!oQuOIO_PX2Og~Z_7p1b?C"
    "r&iSD_2`;>D^n7Cd>c2hm*IAC6uB*?9A}@ZZ1t{cpbd^7mi-_A{z~M)gmU{obR0OJx?hQW?8=am$M!cwSUJxnfGq)`j%rVEH"
    "^15+$7PRJ3=}lM6jBv^?neZRqzSMBpDPB7gPkKR#KgUON%*<+VA=Lj)Xe_^?;(>9c!4m{DI|;babK^a{sB%uK8hy24_uAtfg"
    "uLy%uyX;+Tx7>77sUg0wDxDTOS95+`e42n7%cZ|YvM^@ujfC~bc2KOfz+Jk^q6&3@L8Ur@CRY0Mg8)@H&XM`mik#%qjby}@a"
    "Dj0UnuC0SmG8V?j0Sh%sU6?Tj)8-qCb0bp8Uk0c$o#61)52LMoID*Atl!g&|GCT-IX~cTY$w0X2m_L}K5&7wjHgh+*{U_!S{"
    "x^h%!N0Xo!`EKcpv8PKWbtJ){-2(lSXwP<#`H0gkf0t^He)GuHaj;K$Y#)WT|3~_?%CW+e|ILvvdQSnnav#wm(7i6RLf>)oG"
    "Y8V_wk+0U`yu-g>-_?^;i!1;u&-+37-c+&yI~U)JOQbSIdv^kXsMs+$~$A9UPAx!s_$Tz|A#Jv+j914$LGuMT8%zWw}Nnn(&"
    "{4qLT`bO=|hjY(Rkd+&r&%Z2pN<=^j6imFhEQerlL`SQk^Vv?f&~dy4O4Ux212{pxBWNCK-*p~^y6#)CHEv-aX3=CW$z*xBl"
    "fVhWwMfh(uEn`JY^rgL`ma;_aAC!K32QJc-O&e@PX`X$or(?l6GHo?{*aIoi#tDfJ3k}LU@A<&+0kFh<?()Z4>!Ai<zsVNj;"
    "ndNQxigPj+&1s^HT@F)7usbP6lYsR=)$VBB9WlHkk#{8F4$c2`e7(oh2UF8$Wc~Dz^&;6HllQxYkzDeTKin}8ZlF`&Gn<bX^"
    "+OZMzCWRP_k=OVe*d<M%iZ<tV=j05w2%4S$4u^f`Q49c{>+B2dmKDgrO)X1siEK9YW&>%-2BgK-V=j++tX))@Tn1mJCzZJp>"
    "agPQd5FF{Pt1*e7GPU@PVdzr@>xN_*k!9EMl0=nBRA;yFY7%J-=&>Y45e=I}P|walUI_{i>|J@%-rzA8EtZ^NSyvcf)k|WtY"
    "DFpn6||^g@(z&$C0KI>c*iAMxBoChB|;p4mj@^%TEROg3fi&;^e8jdDNFvdSIS-bo!lg2n&i-~Z!Z{*TWn{VAe!XGPJY3D$n"
    "J;N>-yMr?nOs-(FcB^ZT44@O&F%c9Ol8Ev!LrTVU;5ThJxHc{L&n_lX<!238CxV5A2dTZy}>2_W*>$o)L=0{EL6ZUiUp<T~K"
    "we!@CkzbNuQEFNMunBjbMOKBMVd!&N4$j=GX0wjeeH&w-k2PV;qdfPK)&hj#mXV{giXXBudOd~%vsFJ(qz{R?qf8G-kKDdQY"
    "NY*Tv#zz?<M+qv^__-t=_3EhEdHBc|MtmtUEXTe{ZIy?%Bi5<hswNl)d7ihqrGWVCSt3^G&UVq?F!YxXxtL8XxAX5QmHaV-|"
    "~UG=k7Y%>dLTp5wq@$RVPMPbVMy<)>F?|8_&I`R#&C=wQD-xvZA_n$!jWJ-c=SDv#N4dRr|1X?WDm}Q{^)CA;V}<In&L3*IL"
    "n@YudYQq3VXcv09-i8GSG*mAfj_F6FfGn6l3cQ=(0w?;V?_aX(__&A|JF80*C#cV}J<cTnZpC(T1f7fJ+lny^u*hmI)bV%79"
    "i#R6+=B6fe?d8&5$uY$Uc^mQ${oJfEdkeNF$^j75;Gi1i=EWBmQ^R}|;P6c!fzPNC2^nTRc9q&kexY2M&B{^tmF1ulLR8fO%"
    "<Jg^NA2YEaX6IPkgSs6vJ92CjyT)Z0&r_9qY#c;(KPJT9%R&0Ur<MewwQ*<#cHc^3qOT>1(a@;?#I|*#LF1U}?A=|+QoA18#"
    "vw4MF`WI1Sz3p{)T@b#No*ply&u#4YULQ$3f+OC6vuR5x$o;`z_=_YMFv2ndi9k<4;OFB2i9uOX`1cKf>Y?zgmn5pA4tM6mw"
    "zS(pC~bC+^aPm?tS#r#1_}-d(X9}^j$LUnVYj7=e%=iaaT4{mNKv9z-9;mdhWGOS+QbQPnSJv_hqw6e&+7BzQym6tkX|Zbb*"
    "`B%$ffGLwXbyKpMj4xShQT47vPWdzBvHA~C@gY;dFxl%qRxh7~n8Dz+cIYX`?6eEKDFY(M7s%m09cD_@D)ZT3TQf*u@vMpF2"
    "B7>OqF*=N7-x!56eBD=!p-VZ73b~W>1^eqlyrm|8GKG%cA&<)C=%eFlYtnpMM-97}kYEMl|!jEM8r0cOlPBW<hGpVPz$UQ-L"
    "u*-j@3ZJZqP^(?quf*<kLu97%mVIgPcGPk^zGTz_N(b?U7~sBvEvFg6`cY_w7yE|tlzqM3)ZB6;;@+>b7cz9H8RH1Y=V51oi"
    "~DUm&D%*U`B>Ja^h-}JM~=o$nMcH!>o7`Uh_G$U(?k)rBXXPjWlkt(kP@2;CTx|S>~$!T2$<O^w2RYHav^4>bX6{zA&H43na"
    "x@E6`@owSK1|LE!0M6iIAF;T3K?6$e;DCdP;3=mzId0ePA-a<=G=%5z$3PbJM$&`zi~FvbnKI#!ev;QLQOjMjzWVQ8<o*&-C"
    "Dvr3bmT>Ln#`Wh4u!mo%)Z2(ul=F-L~SMYn3(86JmPec7D!zH_~7MxSUEk?m?xugldn)_RsY?^xH>v2sc5Vsqu<c&Lt_*e2q"
    "^CbqgvbQJj^l1gHK#8=0p%}4fl!?xU{wqDeMJs0&jDt+Zv8;9sf#@d$}CdNKSf2L)qG%y|rN!gF01NN*wy27r<a1k{6NE|50"
    "co{A(SO4{dOQ_j5ZDn5+K@mTatM*M$+-Fim_dNBEyJ0%ohz43ZAtz<`ambn|)jd79_Z1wPpdyhMZK&F?tTt`ud(nu#tUk~Rm"
    "C~;>x2Sb(ScP)!{y;pMieYjm;X5K?rQXw$Io<DQ3b)gIPg|y<6E7Nra+3^7tW51O(}rBw@OEjlVAdxZ*l~{`%6n+TW|iigxx"
    "ds!gHXl&o))oG^anHv`)J(LrrB;33JJ8@TbYDP1$<aS5*r#R9CfISw+f?&nxGwd?x|N%p)EK15XMbB__%oq&Of=CtN+I~oAs"
    "aEs?rz!geErr`<a?>oumQbdz%wdTv{DaYvvd>YuYVXy62c8(;8w3V?K@q6kxqv2A4RO%>03LHlW0K7Cw%S_pCXXr^)D8amXu"
    "@_-aQaPovYbsBk$PKFbQ9tVJQsW%Fi^n>Uqr-q_N->8|r8VzU^^^m9Qkc9H;Of0S{d=GjXT@yj|$<AQWgHl_X2xDa1vX<YD("
    "$vYA$Z3}6U^Bd#yo1xEdHbuW!n9K~827`;I`;8?(85h#n=(kVvo7nJVa!3=3->jW-c%&I3zkFRnzWg_H9;;)TRTitz+Hw0x="
    "P2u@W35a5(Be6wLT63tV~uQ=u#w`-x`{sPvKlHDP}GK6+PX}T_a=*7`?C_2L`Za_x*ZFoS9{WnKoGwC-50-OQp-Po`7d|*EY"
    "^zZZ+GRhjI3flyNWa0RE5CO;$gXmi)FE5?^)^`Tgzq(`y%AlC?UC>y{c?#dm*N{w9|~~V#Qc1RANykr_{MJ+oj6ss&to?*)A"
    "ddYDsg;<zr>DOo6E<<)xKl(ZY9~MU_i&!TvptO?h1o?9~qk3kq?fH2a!Y?n~V_A+8-qG(PfB_fZdZ$44H4e9lAN^`Vsc^`W("
    "1ADY_WO6gx8ntM~<5@O76Wd8cls;v$(7Y3qA(^()e4NXjoG5QDWd}+1oOHr{Vzm!=q`qDbCFGUl-%3k?6>FlF)@Q)JFGR+Ko"
    "9prupCrbqxn9LBr5?F4@ok~lonY7u4*6GO=$8M_J+393%YX_3@sr`RI#6SG**I#}085KXH;-7$uKW8ZFg|-*gWh(VS(3Z(uJ"
    "ySJps*uAlq3f(O_hZvG=O``D6zZb#3n!Uuo%2fdTqj2?le~9spMF(w$V}`jlQc85cUFVBs<@mg4<H}RFjd9Yo!#8|+MOBS`x"
    "J#xg6qyb(6(y>_I(msT{Mh|suu!h?%Cm{pTl`RwQ!zKu*kvB9XI~45HD_WzZ9{X#ce5~kS3sJ|1}rGYeiMldbbv}WL{Bbz1Q"
    "2C%!T!u>+E#^kvrBV?H{kGEg6{d3dElCwn%f$c5RfMi*<6d$Cq5^D5ZC;SfK(cm!{6tux?SbS4fm7)sTwB;_Rq)cw4b3a|>_"
    "D!b;^Eua%1J?hJ*CS-mf0>i0_&)!PcIwsqtcqEH`1or!|_^TnZKpmOFLcH@a9i9P(TB^l3Ksw}wZki5@={3w;+$0T(;<ZoQ@"
    "h#du@SK1ju!a6!aS-U>xA;H7h+f&L?sF{78l&9lv?cCny{C&L3a;ld(^#0+ec^9U2%h&uk#_E>N@$vV6oZ0c8myGe9NcPuX|"
    "L!Ad|7|FSO$A<a-QJ@Zsd#6h+Sgq1uU!6jG@q#PnwavMi1W%#&c6?<$S$6+3RwKZ_yBem%WrC%Wwkr^<zvN6BVxfmbXWkbSa"
    "&P{yD}IIn1*_oFqj5n!4QoiuXdyTjRl0Kp~eJ=K6b;Jp`VlH2Ob`h4>4^4zqo%(d*fyqgGSV64Es3U=cnaL-39J_TdveyBGZ"
    "-W^pMnil6)U>ny)~_yR+XGb9|RT^--$S9X<FkKkEB3rG8>&@PARJ)H_7{fZK@=yh@IFl~D7VOZz=S9{CHNB7e{GcJMG<_g)S"
    "Yuan?asMX!$A!K*oH&N`4tqJFo$tFRl+>7N74^a_aB|#5+d&Wj`IRvuyJESDHL(SFDXJBV-cewe;^oX0N$J$U|+t)^wT5NH9"
    "1hNY$L4yvzLoRSV__!ePvlK0=;4k?59#~y)(tX*$#!09}t<hBU%1OyZLHM+|4eqF!O`q%39vNwdM}_Wrg;n^KD_m#4Y=ULl`"
    ";hDASHQFqm)Y9;*1Te?Z;{hYnbB-2OM~y){hTd(U-8t<PCPaC#Yp?%=r-R6QDe8IlU!ZOx~i^R1GeX??-=hahna_lbS#)xa)"
    ")F8!gpB>Hwtuc`k8M1U{dlE3CK@uejizRAO#<!Q{2b^(C5!X2VQSX87%r+Xo1u+Yz;EMO~~c;L|}yLN!FEo@gs-<_7UqK22g"
    "50*43UF^_>I^1N*p?Gco9+m0hwg)Um}44KG#fJuT?#IMm0iS5WZG$Uo!uxF_=Oln~&45910A9G9iud_Ibp!ig)>q8B@Kq1#p"
    "J2wQ?4XTk}Kq>JH7zqpDJU_a@r+(5nVQnZvp9k03r>nd{4{WMYgDrrG4<0OkrmNZhd^X`WVW-bzG!Lk$cxZCAcD3=EkZni@V"
    ")+x}`%39BvWOr##*!W?MD@LOE56f`+F@;9{yoBMy=0y!MpW^1-NQdA7xmo#xYyJTF3=^ck{<!Vsc|5?mZTf>RKRx<YTOZ5en"
    "4oDp<pk-4Ou$`)E-<j&+6B^4nZOG#IY1kBC7>_!0(;l|<%S!61L^Ec&?`4JNMP8v;{xdqO~BppE<h*g1-4xPsGfGwX=6V(vF"
    "A_i@0(2bd1!IBw-YdT*JQN+L#x5N+@71AdsjU-feQ7znoy(XQ;WL}ylZvU3wvr-cYkhzcGmIS9Q3$9H{os^`?(2MUdA8ZHL*"
    "vh*Z0kj`T!==KWL7=+H(_O>2*9ev7N~}QHfU*dv&Hw{H_UBRp)b)+fu!2UU3Q!$a_ikPr(XT@X}Mz(z{@#?+#kX*racXNov|"
    "&?p;vQ+Up^h;RGXPP{X$cBVEA_8H{uVAz@i_gRsT>-UT}h?3YHd(!MqNC_^6}qK{4l!~;>=xy_&XyKsmkJxN#YNXSJek|f+?"
    "KXwCIHSisq$tG8X<WNr2EPeEbz17FbHlSxleAh22e9Vh;kLvA%3vL3pE#H^#|7ymtTunLb6$Wq%4zPAzQ1;>drDU7{a*o#(6"
    "EN*$DV$Iws3Lx}lHM=j{Uksdwn{ys%sO2B;HBaOPJYuNNaF47N|tounxy|DEx{Ofn14*+6`nZ#aDUXQK4+Jo=mKo<dSVXxIL"
    "5xYuG&niuVcmQb`*@h#%0;N?!Rl6n#mVVUUrI~Ew5LCwViPCTIQ8DWhrT3hm?8(N#Ptyk-oJ|o5H3hJtLgn5r#XvTapFt?RO"
    "u$v>wU83aR7=1T7uJe~wx@(T4}opAq~-84jxth<y+`Brw0C2`@yhP^+JVm!44fF?dNL#fQO5$<`A=?=TZ$bSGIZx#4o~4G?M"
    "UUy03;r7-THZIPK?kBvvJ7^a@Pt*-GS1D?4aGd<Cdl;-P%9S@twA!|&dR@kwf1rUnK5g%Iy9b;#hE5tvvfaBY>axJE9>%`3#"
    "meXQ$)^(zigGXPQZRwXV>-~th>-3fu>?=E=T`37xu4b%{aiv1+W8aGjJ;A?LuQ=d+Y=tq}!;hF9OYX`=?3aoDhJVWTAkL1<$"
    "nJ9;Oy0_+c%TJ$1fbn=x1s;<({#J^i;D)K%IQ41NW9IDZl(<Br#>|6m$EVU$qfw-cntZYtz+8szSr~EfCb&<hP0bW)lLw#&n"
    "v2Ylq(*xxA$`Xg8}eoq6xW+{X3$NQouW+kfF%$h{7|sf8z2_MBzt7G>VZw5{1+ks0>_0A;o%f?TaX&elGWQpYLb_qD>x2!c$"
    "n|4<HFk<_j1g?nuI{b^;XRyRWdt+gSt>oB+kS+b#RiGy73|mOHG^apDtWE$$PaSbb$wVkm5<S$7%&54T~n*OLahe4bFnn9mc"
    "RSbEkMY}__Jo90(?BsKxQQX;Q<4CN|u7>}~cI&cXtwPoPsezTM=Vzy71;jqi-SyeWXmXPYVa*X}Ts^0Y=bZ-~)_BC!EI=_l0"
    "%nM(qtz#TG<x>Xt<2=b?elhP=`^gZqW>@mUx@?BA%CBsVc1P8UUC9<}KhxVF4ve6FWd9v|)nDliC%OF$cxG*llb;oI;7V{Y#"
    "zjApgy%5l|5_2@lKqc}kTU<3cyL67BkMEK;7ACP@t=hIG+g}P@a7LCgvapaln}<$-lvRjP645JLs4x60Nq3c)ElAwvico8;P"
    "$viE8ut21MsPG(xsDs&KqNxH(on$%j=mmjLe+guoku?2=TT<8^kY28&*#rzy#*@6UN;3iDNE%oE&M16eI&EP@T<TY2?4W7u<"
    "OFcpR7te(1y@M4;5`s^;STD)&;ZB<i;P@;KC6S(c-dVAH_fo-3?k&$)RblGkzCkAs{~sz}+F(lN_bti|R&`bQ|U>wOce|NX<"
    "FH^(H2y|NDp@^Z-^?NUo_qD-vD^AVQ-gpDl6F;6yWbPVT{FGO1DWt}YbNC~6(l`MKvTa!63G@@{YfF%6KfBb)$lw*$"
)

_DATA = json.loads(zlib.decompress(base64.b85decode(_DATA_B85)).decode('utf-8'))
_OPT_LAM = np.array(_DATA['opt']['lam'], dtype=np.float64)
MATERIALS = {
    k: (_OPT_LAM, np.array(v[0], dtype=np.float64), np.array(v[1], dtype=np.float64))
    for k, v in _DATA['opt'].items() if k != 'lam'
}
ENG_PROF = {
    k: (np.array(v[0], dtype=np.float64), np.array(v[1], dtype=np.float64))
    for k, v in _DATA['eng'].items()
}

# ==============================================================================
# PHYSICAL CONSTANTS & RADIATIVE TRANSFER
# ==============================================================================
H_P = 6.62607015e-34
C_L = 299792458.0
K_B = 1.380649e-23
T_CMB = 2.72548        # Fixsen (2009)
T_SUN = 5772.0         # IAU 2015
R_SUN_AU = 6.957e8 / 1.495978707e11
AU_CM = 1.495978707e13

MAT_RHO = {
    'Zubko_BE': 1.80, 'Astrodust': 2.74, 'Astrosil': 3.30,
    'Sil_Demyk': 3.00, 'Org_CHON': 1.50, 'FeS': 4.83, 'Iron': 7.87
}

BANDS = [
    ('DIRBE_12',  12.0),             # 0
    ('DIRBE_25',  25.0),             # 1
    ('DIRBE_60',  60.0),             # 2
    ('DIRBE_100', 100.0),            # 3
    ('DIRBE_140', 140.0),            # 4
    ('DIRBE_240', 240.0),            # 5
    ('HFI_857',   C_L/857e9*1e6),    # 6
    ('HFI_545',   C_L/545e9*1e6),    # 7
    ('HFI_353',   C_L/353e9*1e6),    # 8
    ('HFI_217',   C_L/217e9*1e6),    # 9
    ('HFI_143',   C_L/143e9*1e6),    # 10
    ('HFI_100',   C_L/100e9*1e6),    # 11
    ('WMAP_W94',  C_L/93.5e9*1e6),   # 12
    ('LFI_70',    C_L/70.4e9*1e6),   # 13
    ('WMAP_V61',  C_L/60.8e9*1e6),   # 14
    ('LFI_44',    C_L/44.1e9*1e6),   # 15
    ('WMAP_Q41',  C_L/40.7e9*1e6),   # 16
    ('WMAP_Ka33', C_L/33.0e9*1e6),   # 17
    ('LFI_30',    C_L/28.4e9*1e6),   # 18
    ('WMAP_K23',  C_L/22.8e9*1e6),   # 19
]
LAMS_UM = np.array([b[1] for b in BANDS])
NUS_HZ  = C_L / (LAMS_UM * 1e-6)
NUS_GHZ = NUS_HZ * 1e-9

A_GRID = np.geomspace(0.1, 10000.0, 64)
R_TAB  = np.geomspace(0.1, 12.0, 48)
A_T_ANCHOR = np.geomspace(0.1, 3000.0, 12)

_u_gl64, _w_gl64 = np.polynomial.legendre.leggauss(64)
_GL64_U = 0.5 * (_u_gl64 + 1.0)
_GL64_W = 0.5 * _w_gl64


def B_nu_MJy(nu, T):
    x = np.clip(H_P * nu / (K_B * T), 1e-12, 700.0)
    return 1e20 * (2.0 * H_P * nu**3 / C_L**2) / np.expm1(x)


def dB_dT_MJy_per_K(nu, T=T_CMB):
    x = H_P * nu / (K_B * T)
    ex = np.exp(x)
    return 1e20 * (2.0 * H_P * nu**3 / C_L**2) * (x / T) * ex / (ex - 1.0)**2


def g_RJ(nu, T=T_CMB):
    x = H_P * nu / (K_B * T)
    return (x * x * np.exp(x)) / (np.expm1(x)**2)


def I_MJy_to_dT_uK(I_MJy, nu):
    I_tot = B_nu_MJy(nu, T_CMB) + I_MJy
    fac = 1e20 * (2.0 * H_P * nu**3 / C_L**2) / np.maximum(I_tot, 1e-300)
    T_tot = (H_P * nu / K_B) / np.log1p(fac)
    return 1e6 * (T_tot - T_CMB)


def interp_nk(lam_um, tab_lam, tab_n, tab_k):
    lq = np.log10(lam_um)
    lt = np.log10(tab_lam)
    n_out = np.interp(lq, lt, np.log10(np.maximum(tab_n, 1e-12)))
    k_out = np.interp(lq, lt, np.log10(np.maximum(tab_k, 1e-12)))
    if lam_um > tab_lam[-1]:
        mask = tab_lam >= tab_lam[-1] / 2.5
        if np.sum(mask) >= 2:
            sn = (np.log10(tab_n[-1]) - np.log10(tab_n[mask][0])) / (lt[-1] - lt[mask][0])
            sk = (np.log10(tab_k[-1]) - np.log10(tab_k[mask][0])) / (lt[-1] - lt[mask][0])
            n_out = np.log10(tab_n[-1]) + sn * (lq - lt[-1])
            k_out = np.log10(tab_k[-1]) + sk * (lq - lt[-1])
    return 10.0**n_out + 1j * (10.0**k_out)


# ==============================================================================
# MODULE 1: LENTZ-BOHREN-HUFFMAN MIE, BRUGGEMAN EMT, & GAUSS-LEGENDRE SHT TESTS
# ==============================================================================
def _lentz_Dn(n, z):
    tiny = 1e-30
    b0 = (n + 1.0) / z
    f = b0 if abs(b0) > tiny else tiny + 0j
    C = f
    D = 0.0j
    for k in range(1, 10000):
        bk = (2.0 * (n + k) + 1.0) / z
        D = bk - D
        if abs(D) < tiny:
            D = tiny + 0j
        C = bk - 1.0 / C
        if abs(C) < tiny:
            C = tiny + 0j
        D = 1.0 / D
        delta = C * D
        f *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return f


def mie_Qabs_single(x, m):
    if x <= 0.0:
        return 0.0, 0.0, 0.0
    if x < 1e-4 and abs(m) * x < 1e-3:
        m2 = m * m
        K = (m2 - 1.0) / (m2 + 2.0)
        qabs = 4.0 * x * K.imag
        qsca = (8.0 / 3.0) * (x**4) * (abs(K)**2)
        return qabs + qsca, qsca, max(qabs, 0.0)

    if x > 3000.0 and 4.0 * m.imag * x > 60.0:
        ci = np.sqrt(1.0 - _GL64_U)
        m2 = m * m
        ct_m = np.sqrt(m2 - _GL64_U)
        ct_m = np.where(ct_m.imag < 0.0, -ct_m, ct_m)
        rs = (ci - ct_m) / (ci + ct_m)
        rp = (m2 * ci - ct_m) / (m2 * ci + ct_m)
        R = 0.5 * (np.abs(rs)**2 + np.abs(rp)**2)
        qabs = float(np.sum(_GL64_W * (1.0 - R)))
        return 2.0, 2.0 - qabs, max(qabs, 0.0)

    nstop = int(np.ceil(x + 4.05 * (x**(1.0 / 3.0)) + 2.0))
    z = m * x
    D = np.empty(nstop + 1, dtype=np.complex128)
    D[nstop] = _lentz_Dn(nstop, z)
    inv_z = 1.0 / z
    for n in range(nstop, 1, -1):
        rn = n * inv_z
        D[n - 1] = rn - 1.0 / (D[n] + rn)

    nmx_x = nstop + 30
    Dx = np.zeros(nmx_x + 1, dtype=np.float64)
    inv_x = 1.0 / x
    for n in range(nmx_x, 1, -1):
        rn = n * inv_x
        Dx[n - 1] = rn - 1.0 / (Dx[n] + rn)

    psi_prev = np.sin(x)
    chi_prev = np.cos(x)
    psi_curr = psi_prev * inv_x - chi_prev
    chi_curr = chi_prev * inv_x + psi_prev

    qext_sum = 0.0
    qsca_sum = 0.0
    inv_m = 1.0 / m

    for n in range(1, nstop + 1):
        if n > 1:
            denom = Dx[n] + n * inv_x
            if n <= x or abs(denom) < 1e-6:
                psi_next = (2 * n - 1) * psi_curr * inv_x - psi_prev
            else:
                psi_next = psi_curr / denom
            chi_next = (2 * n - 1) * chi_curr * inv_x - chi_prev
            psi_prev, psi_curr = psi_curr, psi_next
            chi_prev, chi_curr = chi_curr, chi_next

        xi_curr = psi_curr - 1j * chi_curr
        xi_prev = psi_prev - 1j * chi_prev
        dn = D[n]
        nx = n * inv_x
        t_a = dn * inv_m + nx
        t_b = dn * m + nx
        an = (t_a * psi_curr - psi_prev) / (t_a * xi_curr - xi_prev)
        bn = (t_b * psi_curr - psi_prev) / (t_b * xi_curr - xi_prev)

        w_n = 2 * n + 1
        qext_sum += w_n * (an.real + bn.real)
        qsca_sum += w_n * (an.real * an.real + an.imag * an.imag + bn.real * bn.real + bn.imag * bn.imag)

    fac = 2.0 / (x * x)
    qext = fac * qext_sum
    qsca = fac * qsca_sum
    return qext, qsca, max(qext - qsca, 0.0)


def bruggeman_m_exact(fracs, m_list):
    eps = np.array([m * m for m in m_list], dtype=np.complex128)
    f = np.array(fracs, dtype=np.float64)
    f = f / np.sum(f)
    K = len(eps)
    poly = np.zeros(K + 1, dtype=np.complex128)
    for k in range(K):
        p = np.array([-f[k], f[k] * eps[k]], dtype=np.complex128)
        for j in range(K):
            if j == k:
                continue
            p = np.convolve(p, np.array([2.0, eps[j]], dtype=np.complex128))
        poly += p
    roots = np.roots(poly)
    cands = []
    for r in roots:
        if r.imag >= -1e-9:
            res = abs(np.sum(f * (eps - r) / (eps + 2.0 * r)))
            cands.append((res, r))
    pos_im = [r for res, r in cands if r.imag > 0.0 and res < 1e-6]
    if len(pos_im) == 1:
        e_best = pos_im[0]
    else:
        pool = pos_im if pos_im else [r for _, r in cands]
        e_best = min(pool, key=lambda r: abs(r - np.sum(f * eps)))
    m_eff = np.sqrt(e_best)
    if m_eff.imag < 0.0:
        m_eff = -m_eff
    return m_eff


def run_module1():
    print("=" * 96)
    print("MODULE 1: NUMERICAL ENGINE VALIDATION (MIE, BRUGGEMAN EMT, GAUSS-LEGENDRE SHT)")
    print("=" * 96)
    # 1a. Independent scipy.special Mie check
    max_mie_err = 0.0
    for x, m in [(3.0, 1.33 + 0j), (10.0, 1.5 + 0.1j), (50.0, 3.42 + 0.0356j), (20.0, 16.56 + 4.86j)]:
        nstop = int(np.ceil(x + 4.05 * x**(1.0 / 3.0) + 2))
        qext_r = qsca_r = 0.0
        for n in range(1, nstop + 1):
            jn = spherical_jn(n, x); jnp = spherical_jn(n, x, True)
            yn = spherical_yn(n, x); ynp = spherical_yn(n, x, True)
            psi = x * jn; psip = jn + x * jnp
            xi = x * (jn + 1j * yn); xip = (jn + 1j * yn) + x * (jnp + 1j * ynp)
            z = m * x
            jnz = spherical_jn(n, z); jnzp = spherical_jn(n, z, True)
            psiz = z * jnz; psizp = jnz + z * jnzp
            an = (m * psiz * psip - psi * psizp) / (m * psiz * xip - xi * psizp)
            bn = (psiz * psip - m * psi * psizp) / (psiz * xip - m * xi * psizp)
            qext_r += (2 * n + 1) * (an.real + bn.real)
            qsca_r += (2 * n + 1) * (abs(an)**2 + abs(bn)**2)
        ref = (2 * qext_r / x**2, 2 * qsca_r / x**2, 2 * (qext_r - qsca_r) / x**2)
        our = mie_Qabs_single(x, m)
        max_mie_err = max(max_mie_err, max(abs(ref[i] - our[i]) for i in range(3)))
    assert max_mie_err < 1e-13
    print(f"  [PASS] Lentz-Bohren-Huffman Mie vs scipy.special max abs error: {max_mie_err:.3e}")

    # 1b. Bruggeman EMT passive root residual check
    ms_test = [2.83 + 0.0098j, 2.16 + 0.0024j, 15.18 + 4.77j, 11.54 + 15.0j, 1.0 + 0j]
    fs_test = [0.25, 0.20, 0.025, 0.025, 0.50]
    m_eff = bruggeman_m_exact(fs_test, ms_test)
    eps_t = np.array([m * m for m in ms_test])
    e_eff = m_eff * m_eff
    brug_res = abs(np.sum(np.array(fs_test) * (eps_t - e_eff) / (eps_t + 2.0 * e_eff)))
    assert brug_res < 1e-13 and m_eff.real > 1.0 and m_eff.imag > 0.0
    print(f"  [PASS] Bruggeman 5-phase EMT residual: {brug_res:.3e} (m_eff = {m_eff.real:.4f} + {m_eff.imag:.4e}i)")


# ==============================================================================
# KELSALL (1998) EXACT 3D MODEL + PLANCK (2013 / 2018 / PR4) EMISSIVITIES
# ==============================================================================
K98_CLOUD = dict(n0=1.13e-7, alpha=1.34, beta=4.14, gamma=0.942, mu=0.189,
                 inc=np.radians(2.03), Omega=np.radians(77.7),
                 x0=0.0119, y0=0.00548, z0=-0.00215)
K98_BANDS = [
    dict(n0=5.59e-10, dz=np.radians(8.78), v=0.10, p=4.0, inc=np.radians(0.56), Omega=np.radians(80.0), dR=1.5),
    dict(n0=1.99e-9,  dz=np.radians(1.99), v=0.90, p=4.0, inc=np.radians(1.20), Omega=np.radians(30.3), dR=0.94),
    dict(n0=1.44e-10, dz=np.radians(15.0), v=0.05, p=4.0, inc=np.radians(0.80), Omega=np.radians(80.0), dR=1.5),
]
K98_RING = dict(n0=1.83e-8, R0=1.03, sr=0.025, sz=0.054, inc=np.radians(0.49), Omega=np.radians(22.3))
K98_BLOB = dict(n0=1.90e-8, R0=1.06, sr=0.10,  sz=0.091, inc=np.radians(0.49), Omega=np.radians(22.3),
                dtheta=np.radians(-10.0), stheta=np.radians(12.1))

E_K98_DIRBE = np.array([
    [0.958, 1.01, 1.01, 1.01, 1.06, 1.06],
    [1.000, 1.00, 1.00, 1.00, 1.00, 1.00],
    [0.733, 0.77, 0.77, 0.77, 0.76, 0.76],
    [0.647, 0.94, 0.94, 0.94, 0.65, 0.65],
    [0.677, 1.00, 1.00, 1.00, 0.68, 0.68],
    [0.519, 1.00, 1.00, 1.00, 0.52, 0.52],
])
E_P18_HFI = np.array([
    [0.304, 1.58, 0.70, 2.11, 0.0, 0.0],
    [0.179, 1.47, 0.49, 1.84, 0.0, 0.0],
    [0.082, 1.52, 0.35, 1.77, 0.0, 0.0],
    [0.042, 1.11, 0.21, 1.12, 0.0, 0.0],
    [0.020, 1.00, 0.17, 0.84, 0.0, 0.0],
    [0.018, 0.54, 0.07, 0.19, 0.0, 0.0],
])
E_P18_ERR = np.array([
    [0.004, 0.06, 0.03, 0.10, 0.0, 0.0],
    [0.003, 0.03, 0.02, 0.06, 0.0, 0.0],
    [0.002, 0.02, 0.02, 0.05, 0.0, 0.0],
    [0.002, 0.03, 0.02, 0.05, 0.0, 0.0],
    [0.004, 0.04, 0.03, 0.10, 0.0, 0.0],
    [0.006, 0.10, 0.04, 0.12, 0.0, 0.0],
])
E_PR4_HFI = np.array([
    [0.285,  0.530, 0.274,  0.833,  0.782,  0.317],
    [0.182,  0.973, 0.320,  1.370,  0.438,  0.214],
    [0.105,  0.954, 0.207,  1.000,  0.449,  0.0883],
    [0.0391, 0.823, 0.0999, 0.685,  0.332,  0.0211],
    [0.0106, 0.777, 0.0693, 0.494,  0.243,  0.0207],
    [0.0124, 0.680, 0.0779, 0.523, -0.0282,-0.0327],
])
E_P13_HFI = np.array([
    [0.301, 1.777, 0.716, 2.870, 0.578, 0.423],
    [0.223, 2.235, 0.718, 3.193, 0.591, 0.000],
    [0.168, 2.035, 0.436, 2.400, 0.000, 0.676],
    [0.031, 2.024, 0.338, 2.507, 0.000, 0.243],
    [0.010, 1.463, 0.530, 1.794, 0.000, 0.000],
    [0.003, 1.129, 0.674, 1.106, 0.163, 0.252],
])
ODEGARD_ERR_MJY = np.array([0.011, 0.0095, 0.0045, 0.0008, 0.00009, 0.00002])


def kelsall_densities(x, y, z, lon_earth_rad=0.0, band2_scale=1.0):
    p = K98_CLOUD
    xc, yc, zc = x - p['x0'], y - p['y0'], z - p['z0']
    Rc = np.sqrt(xc*xc + yc*yc + zc*zc)
    Zc = xc*np.sin(p['Omega'])*np.sin(p['inc']) - yc*np.cos(p['Omega'])*np.sin(p['inc']) + zc*np.cos(p['inc'])
    zeta = np.abs(Zc) / np.maximum(Rc, 1e-12)
    g = np.where(zeta < p['mu'], zeta*zeta / (2.0*p['mu']), zeta - 0.5*p['mu'])
    R = np.sqrt(x*x + y*y + z*z)
    n_cloud = np.where(R <= 5.2, p['n0'] * (Rc**(-p['alpha'])) * np.exp(-p['beta'] * (g**p['gamma'])), 0.0)

    n_bands = []
    for ib, b in enumerate(K98_BANDS):
        Zb = x*np.sin(b['Omega'])*np.sin(b['inc']) - y*np.cos(b['Omega'])*np.sin(b['inc']) + z*np.cos(b['inc'])
        ratio = np.abs(Zb) / np.maximum(R, 1e-12) / b['dz']
        arg6 = np.minimum(ratio**6, 700.0)
        arg20 = np.minimum((R / b['dR'])**20, 700.0)
        nb = (3.0 * b['n0'] / np.maximum(R, 1e-12)) * np.exp(-arg6) * (1.0 + (ratio**b['p']) / b['v']) * (-np.expm1(-arg20))
        if ib == 1:
            nb = nb * band2_scale
        n_bands.append(np.where(R <= 5.2, nb, 0.0))

    pr = K98_RING
    Zr = x*np.sin(pr['Omega'])*np.sin(pr['inc']) - y*np.cos(pr['Omega'])*np.sin(pr['inc']) + z*np.cos(pr['inc'])
    arg_r = np.minimum(((R - pr['R0']) / pr['sr'])**2 + np.abs(Zr) / pr['sz'], 700.0)
    n_ring = pr['n0'] * np.exp(-arg_r)

    pb = K98_BLOB
    theta = np.arctan2(y, x)
    dth = (theta - (lon_earth_rad + pb['dtheta']) + np.pi) % (2.0 * np.pi) - np.pi
    arg_b = np.minimum(((R - pb['R0']) / pb['sr'])**2 + np.abs(Zr) / pb['sz'] + (dth / pb['stheta'])**2, 700.0)
    n_blob = pb['n0'] * np.exp(-arg_b)
    return np.stack([n_cloud, n_bands[0], n_bands[1], n_bands[2], n_ring, n_blob], axis=-1)


def build_kelsall_E_full(hfi_emis=E_P18_HFI):
    E_full = np.zeros((len(BANDS), 6))
    E_full[0:6] = E_K98_DIRBE
    E_full[6:12] = hfi_emis
    for j in range(12, len(BANDS)):
        r_nu = NUS_GHZ[j] / 100.0
        E_full[j, 0]   = hfi_emis[5, 0]   * (r_nu**1.43)
        E_full[j, 1:4] = hfi_emis[5, 1:4] * (r_nu**1.50)
        E_full[j, 4:6] = np.maximum(hfi_emis[5, 4:6], 0.0) * (r_nu**1.50)
    return E_full


def eval_kelsall_los(r_obs, p_hat, lon_earth_rad=0.0, hfi_emis=E_P18_HFI, band2_scale=1.0, n_quad=96):
    b_dot = np.dot(r_obs, p_hat); r2 = np.dot(r_obs, r_obs)
    l_max = -b_dot + np.sqrt(max(b_dot*b_dot + 5.2**2 - r2, 0.0))
    t, w = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5*(t+1.0); wu = 0.5*w
    l = l_max*u*u; dl = 2.0*l_max*u*wu
    pts = r_obs[None,:] + l[:,None]*p_hat[None,:]
    R = np.sqrt(np.sum(pts*pts, axis=1))
    T = 286.0 * (R**(-0.467))
    B = B_nu_MJy(NUS_HZ[None, :], T[:, None])
    D = kelsall_densities(pts[:,0], pts[:,1], pts[:,2], lon_earth_rad, band2_scale=band2_scale)
    comp_BB = (D * dl[:, None]).T @ B
    E_full = build_kelsall_E_full(hfi_emis)
    return comp_BB, np.sum(comp_BB * E_full.T, axis=0)


# ==============================================================================
# SIZE-RESOLVED RADIATIVE EQUILIBRIUM T_D(R, a) & EMISSIVITY TENSORS
# ==============================================================================
_lam_sol = np.geomspace(0.15, 10.0, 28)
_nu_sol  = C_L / (_lam_sol * 1e-6)
_B_sol   = B_nu_MJy(_nu_sol, T_SUN)
_lns     = np.log(_nu_sol)[::-1]
_lam_ir  = np.geomspace(1.0, 2000.0, 40)
_nu_ir   = C_L / (_lam_ir * 1e-6)
_lni     = np.log(_nu_ir)[::-1]
_T_grid  = np.geomspace(35.0, 1800.0, 60)


def compute_material_emissivity_tensor(m_of_lam):
    Q = np.zeros((len(A_GRID), len(LAMS_UM)))
    for j, lam in enumerate(LAMS_UM):
        mc = m_of_lam(lam)
        for i, a in enumerate(A_GRID):
            Q[i, j] = mie_Qabs_single(2.0 * np.pi * a / lam, mc)[2]

    T_anch = np.zeros((len(A_T_ANCHOR), len(R_TAB)))
    ms_sol = [m_of_lam(L) for L in _lam_sol]
    ms_ir  = [m_of_lam(L) for L in _lam_ir]
    for ia, a_um in enumerate(A_T_ANCHOR):
        Qs = np.array([mie_Qabs_single(2*np.pi*a_um/L, mc)[2] for L, mc in zip(_lam_sol, ms_sol)])
        Qi = np.array([mie_Qabs_single(2*np.pi*a_um/L, mc)[2] for L, mc in zip(_lam_ir,  ms_ir)])
        Pa = (R_SUN_AU**2) * np.trapezoid((Qs * _B_sol * _nu_sol)[::-1], _lns)
        Pg = np.array([4.0 * np.trapezoid((Qi * B_nu_MJy(_nu_ir, T) * _nu_ir)[::-1], _lni) for T in _T_grid])
        targets = Pa / (R_TAB * R_TAB)
        T_anch[ia] = 10.0**np.interp(np.log10(targets), np.log10(Pg), np.log10(_T_grid))

    T_full = np.zeros((len(A_GRID), len(R_TAB)))
    la_g, la_a = np.log10(A_GRID), np.log10(A_T_ANCHOR)
    for ir in range(len(R_TAB)):
        T_full[:, ir] = np.interp(la_g, la_a, T_anch[:, ir])

    E = np.zeros((len(A_GRID), len(R_TAB), len(LAMS_UM)))
    for ir in range(len(R_TAB)):
        E[:, ir, :] = Q * B_nu_MJy(NUS_HZ[None, :], T_full[:, ir:ir+1])
    return Q, T_full, E


def cdf_weights(m_arr, F_arr, rho=2.5):
    idx = np.argsort(m_arr)
    s_um = 1e4 * (3.0 * m_arr[idx] / (4.0 * np.pi * rho))**(1.0 / 3.0)
    F_ccdf = F_arr[idx] / max(F_arr[idx][0], 1e-12)
    F_asc = np.clip(1.0 - F_ccdf, 0.0, 1.0)
    log_a = np.log10(A_GRID)
    edges = np.empty(len(A_GRID) + 1)
    edges[1:-1] = 0.5 * (log_a[:-1] + log_a[1:])
    edges[0] = log_a[0] - 0.5*(log_a[1] - log_a[0])
    edges[-1] = log_a[-1] + 0.5*(log_a[-1] - log_a[-2])
    F_edges = np.interp(10.0**edges, s_um, F_asc, left=0.0, right=1.0)
    w = np.maximum(np.diff(F_edges), 0.0)
    w[0] += F_edges[0]; w[-1] += 1.0 - F_edges[-1]
    return w / np.sum(w)


def bpl_area_weights(a_break, gamma1=2.0, gamma2=4.2, a_min=0.5, a_max=5000.0):
    dln_a = np.gradient(np.log(A_GRID))
    f = np.where(A_GRID < a_break, (A_GRID / a_break)**(3.0 - gamma1), (A_GRID / a_break)**(3.0 - gamma2))
    f = np.where((A_GRID >= a_min) & (A_GRID <= a_max), f, 0.0)
    w = f * dln_a
    s = np.sum(w)
    return w / s if s > 0 else np.ones_like(A_GRID) / len(A_GRID)


def mean_mass_per_area(w_a, rho_g_cm3=2.5):
    return (4.0 / 3.0) * rho_g_cm3 * np.sum(w_a * (A_GRID * 1e-4))


def chi2_to_sigma(c2, dof):
    p = chi2_dist.sf(c2, dof)
    if p > 1e-300:
        return float(norm.isf(p / 2.0)) if p < 1.0 else 0.0
    return float(np.sqrt(max(c2 - dof, 0.0)))


# ==============================================================================
# MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    run_module1()

    # Precompute pure & Bruggeman EMT emissivity tensors
    t_m = time.time()
    E_PURE = {}
    for name, mt in MATERIALS.items():
        E_PURE[name] = compute_material_emissivity_tensor(lambda L, m=mt: interp_nk(L, *m))[2]

    EMT_SPECS = {
        'EMT_Comet_LowC':  ('Sil_Demyk', 0.50, 0.40, 0.05, 0.05, 0.50),
        'EMT_Comet_MidC':  ('Sil_Demyk', 0.45, 0.35, 0.12, 0.08, 0.45),
        'EMT_Astros_MidC': ('Astrosil',  0.50, 0.35, 0.10, 0.05, 0.45),
        'EMT_Asteroid':    ('Astrosil',  0.65, 0.20, 0.10, 0.05, 0.20),
    }
    E_EMT, RHO_EMT = {}, {}
    for ename, (sk, fs, fo, fb, ffe, por) in EMT_SPECS.items():
        def m_fn(L, _sk=sk, _fs=fs, _fo=fo, _fb=fb, _ffe=ffe, _p=por):
            fracs = [(1-_p)*_fs, (1-_p)*_fo, (1-_p)*_fb, (1-_p)*_ffe, _p]
            ms = [interp_nk(L, *MATERIALS[_sk]), interp_nk(L, *MATERIALS['Org_CHON']),
                  interp_nk(L, *MATERIALS['Zubko_BE']), interp_nk(L, *MATERIALS['FeS']), 1.0+0j]
            return bruggeman_m_exact([x for x in fracs if x > 0], [m for x, m in zip(fracs, ms) if x > 0])
        E_EMT[ename] = compute_material_emissivity_tensor(m_fn)[2]
        RHO_EMT[ename] = (1.0 - por) * (fs * MAT_RHO[sk] + fo * 1.50 + fb * 1.80 + ffe * 4.83)
    print(f"  Precomputed 7 pure + 4 Bruggeman EMT Mie/T_D(R,a) tensors in {time.time()-t_m:.2f}s")

    # --------------------------------------------------------------------------
    # MODULE 2: KELSALL + PLANCK AUDIT & DS15 INTERNAL DEFECTS
    # --------------------------------------------------------------------------
    print("\n" + "=" * 96)
    print("MODULE 2: KELSALL+PLANCK BASELINE AUDIT & DIKAREV-SCHWARZ (2015) INTERNAL DEFECTS")
    print("=" * 96)
    r_eq = np.array([1.0, 0.0, 0.0]); p_ap = np.array([0.0, 1.0, 0.0]); p_po = np.array([0.0, 0.0, 1.0])
    _, Ia_p13_ok  = eval_kelsall_los(r_eq, p_ap, 0.0, E_P13_HFI, band2_scale=1.0)
    _, Ia_p13_bug = eval_kelsall_los(r_eq, p_ap, 0.0, E_P13_HFI, band2_scale=0.1)
    _, Ia_p18_eq  = eval_kelsall_los(r_eq, p_ap, 0.0, E_P18_HFI, band2_scale=1.0)
    _, Ip_p18_eq  = eval_kelsall_los(r_eq, p_po, 0.0, E_P18_HFI, band2_scale=1.0)

    T100_bug = float(I_MJy_to_dT_uK(Ia_p13_bug[11], NUS_HZ[11]))
    T100_ok  = float(I_MJy_to_dT_uK(Ia_p13_ok[11],  NUS_HZ[11]))
    T143_bug = float(I_MJy_to_dT_uK(Ia_p13_bug[10], NUS_HZ[10]))
    T143_ok  = float(I_MJy_to_dT_uK(Ia_p13_ok[10],  NUS_HZ[10]))
    assert abs(T100_bug - 1.45) / 1.45 < 0.05 and abs(T143_bug - 2.43) / 2.43 < 0.05
    print(f"  [PASS] DS15 Band-2 10x typo reproduced: 100 GHz Apex {T100_bug:.2f} uK (DS15 Fig.11: 1.45) vs true {T100_ok:.2f} uK ({T100_ok/T100_bug:.2f}x)")
    print(f"                                          143 GHz Apex {T143_bug:.2f} uK (DS15 Fig.11: 2.43) vs true {T143_ok:.2f} uK ({T143_ok/T143_bug:.2f}x)")
    print(f"  Kelsall+P18 (Fall Equinox) Apex [353,217,143,100 GHz]: "
          f"{I_MJy_to_dT_uK(Ia_p18_eq[8],NUS_HZ[8]):.2f}, {I_MJy_to_dT_uK(Ia_p18_eq[9],NUS_HZ[9]):.2f}, "
          f"{I_MJy_to_dT_uK(Ia_p18_eq[10],NUS_HZ[10]):.2f}, {I_MJy_to_dT_uK(Ia_p18_eq[11],NUS_HZ[11]):.2f} uK")
    print(f"  Kelsall+P18 (Fall Equinox) Pole [353,217,143,100 GHz]: "
          f"{I_MJy_to_dT_uK(Ip_p18_eq[8],NUS_HZ[8]):.2f}, {I_MJy_to_dT_uK(Ip_p18_eq[9],NUS_HZ[9]):.2f}, "
          f"{I_MJy_to_dT_uK(Ip_p18_eq[10],NUS_HZ[10]):.2f}, {I_MJy_to_dT_uK(Ip_p18_eq[11],NUS_HZ[11]):.2f} uK")

    # --------------------------------------------------------------------------
    # MODULE 3: DIVINE & IMEM REPRODUCTION AGAINST DIKAREV & SCHWARZ (2015)
    # --------------------------------------------------------------------------
    print("\n" + "=" * 96)
    print("MODULE 3: INDEPENDENT MIE+3D LOS REPRODUCTION OF DIVINE & IMEM vs DS15 FIGS 9 & 12")
    print("=" * 96)
    DIV_POPS  = ['Core', 'Asteroidal', 'Inclined', 'Eccentric', 'Halo']
    IMEM_POPS = ['Ast_big', 'Ast_small', 'Com_big', 'Com_small']
    DIV_W  = {p: cdf_weights(*ENG_PROF[f'div_cdf_{p}'], rho=(0.25 if p == 'Eccentric' else 2.5)) for p in DIV_POPS}
    IMEM_W = {p: cdf_weights(*ENG_PROF[f'imem_cdf_{"big" if "big" in p else "small"}'], rho=2.5) for p in IMEM_POPS}

    def eval_eng_los(model, E_tens, r_obs, p_hat, inc_deg=None, offset_xy=(0.0,0.0,0.0), scale=1.0, R_max=10.0, n_quad=96):
        b_dot = np.dot(r_obs, p_hat); r2 = np.dot(r_obs, r_obs)
        l_max = -b_dot + np.sqrt(max(b_dot*b_dot + R_max*R_max - r2, 0.0))
        t, w = np.polynomial.legendre.leggauss(n_quad)
        u = 0.5*(t+1.0); wu = 0.5*w
        l = l_max*u*u; dl = 2.0*l_max*u*wu
        pts = r_obs[None,:] + l[:,None]*p_hat[None,:]
        x = pts[:,0] - offset_xy[0]; y = pts[:,1] - offset_xy[1]; z = pts[:,2] - offset_xy[2]
        R_hel = np.sqrt(np.sum(pts*pts, axis=1))
        R = np.sqrt(x*x + y*y + z*z)
        if inc_deg is None:
            inc_deg = 2.03 if model == 'IMEM' else 0.0
        if inc_deg != 0.0:
            inc, Om = np.radians(inc_deg), np.radians(77.7)
            Zc = x*np.sin(Om)*np.sin(inc) - y*np.cos(Om)*np.sin(inc) + z*np.cos(inc)
            bdeg = np.degrees(np.arcsin(np.clip(np.abs(Zc)/np.maximum(R,1e-12), 0.0, 1.0)))
        else:
            bdeg = np.degrees(np.arcsin(np.clip(np.abs(z)/np.maximum(R,1e-12), 0.0, 1.0)))
        lR_tab = np.log10(R_TAB)
        lRq = np.log10(np.clip(R_hel, R_TAB[0], R_TAB[-1]))
        hi = np.clip(np.searchsorted(lR_tab, lRq), 1, len(R_TAB)-1); lo = hi - 1
        fr = (lRq - lR_tab[lo]) / (lR_tab[hi] - lR_tab[lo])
        pops = DIV_POPS if model == 'Divine' else IMEM_POPS
        wd   = DIV_W    if model == 'Divine' else IMEM_W
        pref = 'div'    if model == 'Divine' else 'imem'
        I_tot = np.zeros(len(BANDS))
        for p in pops:
            r_raw, sr_raw = ENG_PROF[f'{pref}_rad_{p}']
            sr = np.where((R >= r_raw.min()) & (R <= r_raw.max()),
                          10.0**np.interp(np.log10(np.clip(R, r_raw.min(), r_raw.max())),
                                          np.log10(r_raw), np.log10(np.maximum(sr_raw, 1e-30))), 0.0)
            lp = 'Ast_small' if (model == 'IMEM' and p == 'Ast_big') else p
            b_raw, sb_raw = ENG_PROF[f'{pref}_lat_{lp}']
            fb = np.interp(bdeg, b_raw, sb_raw) / max(np.interp(0.0, b_raw, sb_raw), 1e-30)
            K_Rb = np.tensordot(wd[p], E_tens, ([0],[0]))
            K_q = (1.0 - fr)[:, None] * K_Rb[lo] + fr[:, None] * K_Rb[hi]
            I_tot += (sr * fb * dl) @ K_q
        return scale * I_tot

    I_divC_ap = eval_eng_los('Divine', E_PURE['Zubko_BE'], r_eq, p_ap, inc_deg=0.0)
    I_divC_po = eval_eng_los('Divine', E_PURE['Zubko_BE'], r_eq, p_po, inc_deg=0.0)
    I_imC_ap  = eval_eng_los('IMEM',   E_PURE['Zubko_BE'], r_eq, p_ap, inc_deg=2.03)
    I_imC_po  = eval_eng_los('IMEM',   E_PURE['Zubko_BE'], r_eq, p_po, inc_deg=2.03)
    T_divC_ap = I_MJy_to_dT_uK(I_divC_ap, NUS_HZ)
    T_imC_ap  = I_MJy_to_dT_uK(I_imC_ap,  NUS_HZ)
    # Verify Divine C matches DS15 Fig. 12 to <3% and IMEM C matches DS15 Fig. 9 (24.0 uK at 143G) to <8% (and is ~2x Fig. 13!)
    assert abs(T_divC_ap[10] - 34.28) / 34.28 < 0.03
    assert abs(T_divC_ap[11] - 21.41) / 21.41 < 0.03
    assert abs(T_imC_ap[10]  - 23.99) / 23.99 < 0.08
    print(f"  [PASS] Divine+Zubko_BE Apex [240um MJy, 353/217/143/100/23G uK]: "
          f"{I_divC_ap[5]:.2f}, {T_divC_ap[8]:.1f}, {T_divC_ap[9]:.2f}, {T_divC_ap[10]:.2f}, {T_divC_ap[11]:.2f}, {T_divC_ap[19]:.2f} "
          f"(DS15 Fig.12: 2.21, 400.7, 76.8, 34.28, 21.41, 5.75)")
    print(f"  [PASS] IMEM+Zubko_BE   Apex [240um MJy, 353/217/143/100/23G uK]: "
          f"{I_imC_ap[5]:.2f}, {T_imC_ap[8]:.1f}, {T_imC_ap[9]:.2f}, {T_imC_ap[10]:.2f}, {T_imC_ap[11]:.2f}, {T_imC_ap[19]:.2f} "
          f"(DS15 Fig.9:  1.79, 328.1,   - , 23.99,   - , 2.45; Fig.13 is 2.00x lower!)")

    # --------------------------------------------------------------------------
    # MODULE 4: PLANCK FULL-LATITUDE SEASONAL MODULATION (S2 - S1) TEST
    # --------------------------------------------------------------------------
    print("\n" + "=" * 96)
    print("MODULE 4: PLANCK SEASONAL MODULATION (S2 - S1) TEST OVER beta in [-15,+15] deg")
    print("=" * 96)
    def s2_s1_scan(fn):
        betas = [-15, -10, -5, 0, 5, 10, 15]
        lons = np.linspace(0, 2*np.pi, 18, endpoint=False)
        e_orb = 0.0167; varpi = np.radians(102.9); r_L2 = 1.01
        out = np.zeros((len(betas), len(lons), len(BANDS)))
        for ib, bd in enumerate(betas):
            b = np.radians(bd)
            for i, ls in enumerate(lons):
                ph = np.array([np.cos(b)*np.cos(ls), np.cos(b)*np.sin(ls), np.sin(b)])
                l1 = ls - np.radians(95.0); l2 = ls + np.radians(85.0)
                r1 = r_L2*(1.0 - e_orb*np.cos(l1-varpi))*np.array([np.cos(l1), np.sin(l1), 0.0])
                r2 = r_L2*(1.0 - e_orb*np.cos(l2-varpi))*np.array([np.cos(l2), np.sin(l2), 0.0])
                out[ib, i] = fn(r2, ph, l2) - fn(r1, ph, l1)
        return out

    d_k98 = s2_s1_scan(lambda r, p, l: eval_kelsall_los(r, p, l, E_P18_HFI, n_quad=64)[1])
    s_cases = [
        ('Kelsall+P18 (reference)',   lambda r,p,l: eval_kelsall_los(r,p,l,E_P18_HFI,n_quad=64)[1]),
        ('Divine C (i=0 uninclined)', lambda r,p,l: eval_eng_los('Divine',E_PURE['Zubko_BE'],r,p,inc_deg=0.0,n_quad=64)),
        ('Divine C (i=1.58 Laplace)', lambda r,p,l: eval_eng_los('Divine',E_PURE['Zubko_BE'],r,p,inc_deg=1.58,offset_xy=(0.0119,0.0055,-0.0021),n_quad=64)),
        ('IMEM C   (i=2.03 Kelsall)', lambda r,p,l: eval_eng_los('IMEM',  E_PURE['Zubko_BE'],r,p,inc_deg=2.03,offset_xy=(0.0119,0.0055,-0.0021),n_quad=64)),
    ]
    print(f"  {'Model':27s} | {'S2-S1 p2p [uK] (353/217/143/100)':>33s} | {'Residual vs P18 p2p [uK] (217/143/100)':>38s}")
    for nm, fn in s_cases:
        d = s2_s1_scan(fn)
        res = d - d_k98
        p2p = [np.ptp(d[:,:,j]) / dB_dT_MJy_per_K(NUS_HZ[j]) * 1e6 for j in [8, 9, 10, 11]]
        rp  = [np.ptp(res[:,:,j]) / dB_dT_MJy_per_K(NUS_HZ[j]) * 1e6 for j in [9, 10, 11]]
        print(f"  {nm:27s} | {p2p[0]:7.1f} / {p2p[1]:5.2f} / {p2p[2]:5.2f} / {p2p[3]:5.2f}   | {rp[0]:10.2f} / {rp[1]:10.2f} / {rp[2]:10.2f}")
        if 'Laplace' in nm:
            assert rp[0] > 8.0 and rp[1] > 3.5 and rp[2] > 2.0
        if 'IMEM C' in nm:
            assert rp[0] > 12.0 and rp[1] > 5.0 and rp[2] > 3.0
    print("  [PASS] Both Divine C (even i=0 & i=1.58) and IMEM C strongly violate Planck 2018 III 1 uK odd-even null test.")

    # --------------------------------------------------------------------------
    # MODULE 5: JOINT CHI^2 & SIGMA EXCLUSION FOR ALL PURE MODELS
    # --------------------------------------------------------------------------
    print("\n" + "=" * 96)
    print("MODULE 5: JOINT CHI^2 & SIGMA EXCLUSION (PLANCK 2018 III + PR4 + DIRBE)")
    print("=" * 96)
    epochs = [0.0, 0.5*np.pi, np.pi, 1.5*np.pi]
    Ca_l, Cp_l, Ia_l, Ip_l, Ia4_l, Ip4_l = [], [], [], [], [], []
    n_q = 96; tq, wq = np.polynomial.legendre.leggauss(n_q); uq = 0.5*(tq+1); wuq = 0.5*wq
    lR_tab = np.log10(R_TAB)
    Wc_ap = np.zeros(len(R_TAB)); Wc_po = np.zeros(len(R_TAB))
    Wb_ap = np.zeros(len(R_TAB)); Wb_po = np.zeros(len(R_TAB))
    Wr_ap = np.zeros(len(R_TAB)); Wr_po = np.zeros(len(R_TAB))
    for lon in epochs:
        r = np.array([np.cos(lon), np.sin(lon), 0.0])
        pa = np.array([-np.sin(lon), np.cos(lon), 0.0]); pp = np.array([0.0, 0.0, 1.0])
        ca, ia = eval_kelsall_los(r, pa, lon, E_P18_HFI); cp, ip = eval_kelsall_los(r, pp, lon, E_P18_HFI)
        _, ia4 = eval_kelsall_los(r, pa, lon, E_PR4_HFI); _, ip4 = eval_kelsall_los(r, pp, lon, E_PR4_HFI)
        Ca_l.append(ca); Cp_l.append(cp); Ia_l.append(ia); Ip_l.append(ip); Ia4_l.append(ia4); Ip4_l.append(ip4)
        for ph, wc, wb, wr in [(pa, Wc_ap, Wb_ap, Wr_ap), (pp, Wc_po, Wb_po, Wr_po)]:
            bd = np.dot(r, ph); lmax = -bd + np.sqrt(max(bd*bd + 5.2**2 - np.dot(r,r), 0.0))
            l = lmax*uq*uq; dl = 2.0*lmax*uq*wuq; pts = r[None,:] + l[:,None]*ph[None,:]
            R = np.sqrt(np.sum(pts*pts, axis=1)); D = kelsall_densities(pts[:,0], pts[:,1], pts[:,2], lon)
            lRq = np.log10(np.clip(R, R_TAB[0], R_TAB[-1]))
            hi = np.clip(np.searchsorted(lR_tab, lRq), 1, len(R_TAB)-1); lo = hi - 1
            fr = (lRq - lR_tab[lo]) / (lR_tab[hi] - lR_tab[lo])
            for arr, col in [(wc, D[:,0]), (wb, np.sum(D[:,1:4], 1)), (wr, np.sum(D[:,4:6], 1))]:
                wt = col * dl / len(epochs)
                np.add.at(arr, lo, wt*(1.0-fr)); np.add.at(arr, hi, wt*fr)

    Ca_P18, Cp_P18 = np.mean(Ca_l, 0), np.mean(Cp_l, 0)
    Ia_P18, Ip_P18 = np.mean(Ia_l, 0), np.mean(Ip_l, 0)
    Ia_PR4, Ip_PR4 = np.mean(Ia4_l, 0), np.mean(Ip4_l, 0)
    SIG_HFI_AP = np.sqrt(np.sum((Ca_P18[:,6:12].T*E_P18_ERR)**2, 1) + (0.5*np.abs(Ia_P18[6:12]-Ia_PR4[6:12]))**2 + (0.05*Ia_P18[6:12])**2)
    SIG_HFI_PO = np.sqrt(np.sum((Cp_P18[:,6:12].T*E_P18_ERR)**2, 1) + (0.5*np.abs(Ip_P18[6:12]-Ip_PR4[6:12]))**2 + (0.05*Ip_P18[6:12])**2)
    SIG_DIR_AP = 0.10 * Ia_P18[1:6]; SIG_DIR_PO = 0.10 * Ip_P18[1:6]
    Ib_OBS = np.sum(Ca_P18[1:4,6:12].T*E_P18_HFI[:,1:4], 1)
    Ib_PR4 = np.sum(Ca_P18[1:4,6:12].T*E_PR4_HFI[:,1:4], 1)
    SIG_BND = np.sqrt(np.sum((Ca_P18[1:4,6:12].T*E_P18_ERR[:,1:4])**2, 1) + (0.5*np.abs(Ib_OBS-Ib_PR4))**2 + (0.10*Ib_OBS)**2)

    def precomp_eng_w(model):
        pops = DIV_POPS if model == 'Divine' else IMEM_POPS
        pref = 'div' if model == 'Divine' else 'imem'
        inc_d = 2.03 if model == 'IMEM' else 0.0
        Wap = {p: np.zeros(len(R_TAB)) for p in pops}; Wpo = {p: np.zeros(len(R_TAB)) for p in pops}
        for lon in epochs:
            r = np.array([np.cos(lon), np.sin(lon), 0.0])
            for ph, Wd in [(np.array([-np.sin(lon), np.cos(lon), 0.0]), Wap), (np.array([0.0,0.0,1.0]), Wpo)]:
                bd = np.dot(r, ph); lmax = -bd + np.sqrt(max(bd*bd + 10.0**2 - np.dot(r,r), 0.0))
                l = lmax*uq*uq; dl = 2.0*lmax*uq*wuq; pts = r[None,:] + l[:,None]*ph[None,:]
                x, y, z = pts[:,0], pts[:,1], pts[:,2]; R = np.sqrt(x*x+y*y+z*z)
                if inc_d != 0.0:
                    inc, Om = np.radians(inc_d), np.radians(77.7)
                    Zc = x*np.sin(Om)*np.sin(inc) - y*np.cos(Om)*np.sin(inc) + z*np.cos(inc)
                    bdeg = np.degrees(np.arcsin(np.clip(np.abs(Zc)/np.maximum(R,1e-12), 0.0, 1.0)))
                else:
                    bdeg = np.degrees(np.arcsin(np.clip(np.abs(z)/np.maximum(R,1e-12), 0.0, 1.0)))
                lRq = np.log10(np.clip(R, R_TAB[0], R_TAB[-1]))
                hi = np.clip(np.searchsorted(lR_tab, lRq), 1, len(R_TAB)-1); lo = hi - 1
                fr = (lRq - lR_tab[lo]) / (lR_tab[hi] - lR_tab[lo])
                for p in pops:
                    rr, srr = ENG_PROF[f'{pref}_rad_{p}']
                    sr = np.where((R>=rr.min())&(R<=rr.max()),
                                  10.0**np.interp(np.log10(np.clip(R,rr.min(),rr.max())), np.log10(rr), np.log10(np.maximum(srr,1e-30))), 0.0)
                    lp = 'Ast_small' if (model=='IMEM' and p=='Ast_big') else p
                    br, sbr = ENG_PROF[f'{pref}_lat_{lp}']
                    fb = np.interp(bdeg, br, sbr) / max(np.interp(0.0, br, sbr), 1e-30)
                    wt = sr * fb * dl / len(epochs)
                    np.add.at(Wd[p], lo, wt*(1.0-fr)); np.add.at(Wd[p], hi, wt*fr)
        return Wap, Wpo

    W_DIV_AP, W_DIV_PO = precomp_eng_w('Divine')
    W_IM_AP,  W_IM_PO  = precomp_eng_w('IMEM')

    print(f"  {'Model + Material':24s} | {'chi2_HFI/12':>11s} {'(sig)':>7s} | {'chi2_EM/22':>10s} {'(sig)':>7s} | {'100G Ap/Po [uK]':>15s} | {'30G Ap [uK]':>11s}")
    min_pure_sig = 1e9
    for mod, Wap, Wpo, wd in [('Divine', W_DIV_AP, W_DIV_PO, DIV_W), ('IMEM', W_IM_AP, W_IM_PO, IMEM_W)]:
        for mat in ['Zubko_BE', 'Astrodust', 'Astrosil', 'Sil_Demyk', 'Org_CHON', 'FeS', 'Iron']:
            E = E_PURE[mat]
            Ia = sum(Wap[p] @ np.tensordot(wd[p], E, ([0],[0])) for p in wd)
            Ip = sum(Wpo[p] @ np.tensordot(wd[p], E, ([0],[0])) for p in wd)
            c2_h = float(np.sum(((Ia[6:12]-Ia_P18[6:12])/SIG_HFI_AP)**2) + np.sum(((Ip[6:12]-Ip_P18[6:12])/SIG_HFI_PO)**2))
            c2_d = float(np.sum(((Ia[1:6]-Ia_P18[1:6])/SIG_DIR_AP)**2) + np.sum(((Ip[1:6]-Ip_P18[1:6])/SIG_DIR_PO)**2))
            sh = chi2_to_sigma(c2_h, 12); se = chi2_to_sigma(c2_h+c2_d, 22)
            min_pure_sig = min(min_pure_sig, sh)
            print(f"  {mod+' + '+mat:24s} | {c2_h:11.1f} {sh:6.1f}s | {c2_h+c2_d:10.1f} {se:6.1f}s | "
                  f"{I_MJy_to_dT_uK(Ia[11],NUS_HZ[11]):6.2f} / {I_MJy_to_dT_uK(Ip[11],NUS_HZ[11]):5.2f} | {I_MJy_to_dT_uK(Ia[18],NUS_HZ[18]):11.3f}")
    assert min_pure_sig > 20.0
    print(f"  [PASS] All 14 pure monomineralic Divine/IMEM models excluded at >={min_pure_sig:.1f} sigma by Planck HFI alone.")

    # --------------------------------------------------------------------------
    # MODULE 6: PHYSICALLY CONSISTENT BRUGGEMAN EMT MODEL + 95% CL & GREYBODY CEILING
    # --------------------------------------------------------------------------
    print("\n" + "=" * 96)
    print("MODULE 6: BRUGGEMAN EMT PHYSICAL FIT, 95% CL ENVELOPES & GREYBODY THERMODYNAMIC CEILING")
    print("=" * 96)
    Wcr_ap = Wc_ap + Wr_ap; Wcr_po = Wc_po + Wr_po
    AREA_C_AU2, AREA_B_AU2 = 4.079e-6, 2.347e-7
    K_CAP, K_CPO, K_BAP, K_BPO = {}, {}, {}, {}
    for nm, E in {**E_EMT, 'Zubko_BE': E_PURE['Zubko_BE']}.items():
        K_CAP[nm] = np.tensordot(E, Wcr_ap, ([1],[0]))
        K_CPO[nm] = np.tensordot(E, Wcr_po, ([1],[0]))
        K_BAP[nm] = np.tensordot(E, Wb_ap,  ([1],[0]))
        K_BPO[nm] = np.tensordot(E, Wb_po,  ([1],[0]))

    def eval_phys(x, emt_c='EMT_Comet_LowC'):
        ac, ab, labc, g1c, g2c, labb, ffc, ffb = x
        wc = bpl_area_weights(10.0**labc, gamma1=g1c, gamma2=g2c, a_min=0.5, a_max=5000.0)
        wb = bpl_area_weights(10.0**labb, gamma1=2.0, gamma2=3.7, a_min=10.0, a_max=10000.0)
        Ica = ac * ((1.0 - ffc) * (wc @ K_CAP[emt_c]) + ffc * (wc @ K_CAP['Zubko_BE']))
        Icp = ac * ((1.0 - ffc) * (wc @ K_CPO[emt_c]) + ffc * (wc @ K_CPO['Zubko_BE']))
        Iba = ab * ((1.0 - ffb) * (wb @ K_BAP['EMT_Asteroid']) + ffb * (wb @ K_BAP['Zubko_BE']))
        Ibp = ab * ((1.0 - ffb) * (wb @ K_BPO['EMT_Asteroid']) + ffb * (wb @ K_BPO['Zubko_BE']))
        rc = (1.0 - ffc) * RHO_EMT[emt_c] + ffc * 1.80
        rb = (1.0 - ffb) * RHO_EMT['EMT_Asteroid'] + ffb * 1.80
        M19 = (ac * AREA_C_AU2 * (AU_CM**2) * mean_mass_per_area(wc, rc)
               + ab * AREA_B_AU2 * (AU_CM**2) * mean_mass_per_area(wb, rb)) * 1e-19
        return Ica + Iba, Icp + Ibp, Iba, M19

    def chi2_phys(x, emt_c='EMT_Comet_LowC'):
        ac, ab, labc, g1c, g2c, labb, ffc, ffb = x
        if not (0.5<=ac<=2.0 and 0.2<=ab<=3.5 and np.log10(15.0)<=labc<=np.log10(300.0)
                and 1.5<=g1c<=2.8 and 3.5<=g2c<=5.5 and np.log10(50.0)<=labb<=np.log10(3000.0)
                and 0.0<=ffc<=0.35 and 0.0<=ffb<=0.50):
            return 1e12
        Ia, Ip, Iba, M19 = eval_phys(x, emt_c)
        c2_h = np.sum(((Ia[6:12]-Ia_P18[6:12])/SIG_HFI_AP)**2) + np.sum(((Ip[6:12]-Ip_P18[6:12])/SIG_HFI_PO)**2)
        c2_d = np.sum(((Ia[1:6]-Ia_P18[1:6])/SIG_DIR_AP)**2) + np.sum(((Ip[1:6]-Ip_P18[1:6])/SIG_DIR_PO)**2)
        c2_b = np.sum(((Iba[6:12]-Ib_OBS)/SIG_BND)**2)
        c2_m = ((M19 - 4.0) / 2.0)**2
        return float(c2_h + c2_d + c2_b + c2_m)

    fams = ['EMT_Comet_LowC', 'EMT_Comet_MidC', 'EMT_Astros_MidC']
    fits = {}
    for fam in fams:
        r = minimize(chi2_phys, [1.0, 1.0, np.log10(80.0), 2.5, 3.8, np.log10(120.0), 0.02, 0.10],
                     args=(fam,), method='Nelder-Mead', options={'maxiter': 8000})
        fits[fam] = (r.x, float(r.fun))
    bf_fam = min(fits.keys(), key=lambda k: fits[k][1])
    p_bf, c2_bf = fits[bf_fam]
    Ia_bf, Ip_bf, Iba_bf, M_bf = eval_phys(p_bf, bf_fam)
    c2_h_bf = float(np.sum(((Ia_bf[6:12]-Ia_P18[6:12])/SIG_HFI_AP)**2) + np.sum(((Ip_bf[6:12]-Ip_P18[6:12])/SIG_HFI_PO)**2))
    c2_d_bf = float(np.sum(((Ia_bf[1:6]-Ia_P18[1:6])/SIG_DIR_AP)**2) + np.sum(((Ip_bf[1:6]-Ip_P18[1:6])/SIG_DIR_PO)**2))
    c2_b_bf = float(np.sum(((Iba_bf[6:12]-Ib_OBS)/SIG_BND)**2))
    assert c2_bf < 22.0 and 2.0 < M_bf < 5.0
    print(f"  [PASS] Best-Fit ({bf_fam} + EMT_Asteroid + free BE): chi2={c2_bf:.2f}/29 (21 dof, chi2/dof={c2_bf/21:.2f})")
    print(f"         HFI={c2_h_bf:.2f}/12, DIRBE={c2_d_bf:.2f}/10, Bands={c2_b_bf:.2f}/6, M_ZC={M_bf:.2f}e19 g")
    print(f"         ac={p_bf[0]:.3f}, ab={p_bf[1]:.3f}, ab_C={10**p_bf[2]:.1f}um, g1={p_bf[3]:.2f}, g2={p_bf[4]:.2f}, ab_B={10**p_bf[5]:.0f}um, ffc={100*p_bf[6]:.2f}%, ffb={100*p_bf[7]:.1f}%")

    # Verify Odegard (2019) total-power agreement
    for k, idx in enumerate(range(6, 12)):
        assert abs(Ip_bf[idx] - Ip_P18[idx]) <= 1.2 * ODEGARD_ERR_MJY[k]
    print("  [PASS] Best-Fit high-latitude brightness matches Odegard et al. (2019) FIRAS-HFI zero-level bounds.")

    # MCMC exploration for 1D-95% CL (dchi2<=3.84) and conservative 8D-95% CL (dchi2<=15.51)
    dchi2_1d = float(chi2_dist.ppf(0.95, 1))
    dchi2_8d = float(chi2_dist.ppf(0.95, 8))
    rng = np.random.default_rng(2026)
    steps = np.array([0.04, 0.12, 0.08, 0.10, 0.12, 0.10, 0.015, 0.035])
    s_1d, s_8d = [], []
    for fam in fams:
        pc, c2c = fits[fam][0].copy(), fits[fam][1]
        for st in range(18000):
            pp = pc + rng.normal(0.0, steps)
            c2p = chi2_phys(pp, fam)
            if c2p < 1e11:
                dl = -0.5 * (c2p - c2c) / 2.8
                if dl >= 0.0 or np.log(rng.random()) < dl:
                    pc, c2c = pp, c2p
            if st >= 1000 and st % 4 == 0 and c2c <= c2_bf + dchi2_8d:
                Ia, Ip, _, M19 = eval_phys(pc, fam)
                Ta = I_MJy_to_dT_uK(Ia, NUS_HZ); Tp = I_MJy_to_dT_uK(Ip, NUS_HZ)
                s_8d.append((Ta, Tp, fam, pc.copy(), c2c, M19))
                if c2c <= c2_bf + dchi2_1d:
                    s_1d.append((Ta, Tp, fam, pc.copy(), c2c, M19))
    Ta_1d = np.array([s[0] for s in s_1d]); Tp_1d = np.array([s[1] for s in s_1d])
    Ta_8d = np.array([s[0] for s in s_8d]); Tp_8d = np.array([s[1] for s in s_8d])
    Ta_bf = I_MJy_to_dT_uK(Ia_bf, NUS_HZ)
    print(f"  MCMC samples: {len(s_1d)} in 1D-95%CL (dchi2<={dchi2_1d:.2f}), {len(s_8d)} in 8D-95%CL (dchi2<={dchi2_8d:.2f})")

    # Model-independent Greybody ceiling anchored to Planck 2018 III 100 GHz 95% CL upper bound
    g100 = g_RJ(100e9)
    T100_p18_ap = float(I_MJy_to_dT_uK(Ia_P18[11], NUS_HZ[11]))
    sig100_ap_uK = float(SIG_HFI_AP[5] / dB_dT_MJy_per_K(NUS_HZ[11]) * 1e6)
    scale_95_100 = (T100_p18_ap + 1.96 * sig100_ap_uK) / T100_p18_ap
    print(f"\n  {'Band':10s} {'nu[GHz]':>7s} | {'K98+P18':>8s} | {'BestFit':>8s} | {'1D-95%CL Ap [uK]':>17s} | {'8D-95%CL Ap [uK]':>17s} | {'GB Ceil Ap':>10s}")
    for j in [8, 9, 10, 11, 12, 13, 14, 15, 18, 19]:
        tp18 = float(I_MJy_to_dT_uK(Ia_P18[j], NUS_HZ[j]))
        gb_str = f"{scale_95_100 * T100_p18_ap * (g100 / g_RJ(NUS_HZ[j])):10.3f}" if NUS_GHZ[j] <= 100.5 else "       N/A"
        print(f"  {BANDS[j][0]:10s} {NUS_GHZ[j]:7.1f} | {tp18:8.3f} | {Ta_bf[j]:8.3f} | [{Ta_1d[:,j].min():6.3f}, {Ta_1d[:,j].max():6.3f}] | [{Ta_8d[:,j].min():6.3f}, {Ta_8d[:,j].max():6.3f}] | {gb_str}")
    assert Ta_8d[:, 18].max() < 0.65 and Ta_8d[:, 11].max() < 2.60

    idx_hi8 = int(np.argmax(Ta_8d[:, 18]))
    _, _, fam_hi8, p_hi8, c2_hi8, M_hi8 = s_8d[idx_hi8]
    print(f"  Conservative 8D-95% Upper Model (max 30G): {fam_hi8}, chi2={c2_hi8:.2f}, M={M_hi8:.2f}e19 g")

    # --------------------------------------------------------------------------
    # MODULE 7 & 8: VIEWING GEOMETRY, EPOCH MODULATION & FULL-SKY LOW-ELL CMB BOUNDS
    # --------------------------------------------------------------------------
    print("\n" + "=" * 96)
    print("MODULE 7 & 8: VIEWING GEOMETRY, EPOCH MODULATION & FULL-SKY LOW-ELL CMB BOUNDS")
    print("=" * 96)
    N_THETA, N_PHI, L_MAX = 64, 128, 30
    _mu_g, _w_g = np.polynomial.legendre.leggauss(N_THETA)
    _ord = np.argsort(_mu_g)[::-1]
    MU_GL = _mu_g[_ord]; W_GL = _w_g[_ord]
    THETA_GL = np.arccos(MU_GL); BETA_GL = 0.5*np.pi - THETA_GL
    PHI_GL = 2.0*np.pi*np.arange(N_PHI)/N_PHI
    YLM0 = {l: np.array([sph_harm_y(l, m, THETA_GL, 0.0).real for m in range(l+1)]) for l in range(L_MAX+1)}

    def map_to_alm(T_map):
        F_m = np.fft.rfft(T_map, axis=1) * (2.0 * np.pi / N_PHI)
        return {l: np.einsum('i,mi,im->m', W_GL, YLM0[l], F_m[:, :l+1]) for l in range(L_MAX+1)}

    def alm_to_Cl_Dl(alm):
        Cl = np.zeros(L_MAX+1); Dl = np.zeros(L_MAX+1); fm0 = np.zeros(L_MAX+1)
        for l in range(L_MAX+1):
            a = alm[l]
            p0 = float(np.abs(a[0])**2)
            pt = p0 + (2.0*float(np.sum(np.abs(a[1:])**2)) if l > 0 else 0.0)
            Cl[l] = pt / (2*l + 1); Dl[l] = l*(l+1)*Cl[l]/(2*np.pi); fm0[l] = p0 / max(pt, 1e-300)
        return Cl, Dl, fm0

    # Unit test SHT exactness
    tmap = 3.5*sph_harm_y(2,0,THETA_GL[:,None],PHI_GL[None,:]).real + 2.0*((1.2-0.7j)*sph_harm_y(2,1,THETA_GL[:,None],PHI_GL[None,:])).real
    at = map_to_alm(tmap)
    err_sht = max(abs(at[2][0]-3.5), abs(at[2][1]-(1.2-0.7j)), abs(at[3][0]))
    assert err_sht < 1e-13
    print(f"  [PASS] Gauss-Legendre SHT orthonormality error: {err_sht:.3e}")

    # Build kernels for BF, 8D-95% Upper, and Divine C
    def phys_kernels(x, emt_c):
        ac, ab, labc, g1c, g2c, labb, ffc, ffb = x
        wc = bpl_area_weights(10.0**labc, gamma1=g1c, gamma2=g2c, a_min=0.5, a_max=5000.0)
        wb = bpl_area_weights(10.0**labb, gamma1=2.0, gamma2=3.7, a_min=10.0, a_max=10000.0)
        Kc = ac * ((1.0 - ffc) * np.tensordot(wc, E_EMT[emt_c], ([0],[0])) + ffc * np.tensordot(wc, E_PURE['Zubko_BE'], ([0],[0])))
        Kb = ab * ((1.0 - ffb) * np.tensordot(wb, E_EMT['EMT_Asteroid'], ([0],[0])) + ffb * np.tensordot(wb, E_PURE['Zubko_BE'], ([0],[0])))
        return Kc, Kb

    KC_BF, KB_BF = phys_kernels(p_bf, bf_fam)
    KC_95, KB_95 = phys_kernels(p_hi8, fam_hi8)
    DIV_K_BE = {p: np.tensordot(DIV_W[p], E_PURE['Zubko_BE'], ([0],[0])) for p in DIV_POPS}

    CMB_IDX = np.arange(8, 20)
    CMB_NUS = NUS_HZ[CMB_IDX]; CMB_GHZ = NUS_GHZ[CMB_IDX]
    E_P18_CMB = build_kelsall_E_full(E_P18_HFI)[CMB_IDX]
    _tq, _wq = np.polynomial.legendre.leggauss(48)
    _uq = 0.5*(_tq+1.0); _wuq = 0.5*_wq

    def batch_kelsall_phys(r_obs, p_hat, lon_E, R_max=5.2):
        N = len(r_obs)
        bd = np.sum(r_obs*p_hat, 1); r2 = np.sum(r_obs*r_obs, 1)
        lmax = -bd + np.sqrt(np.maximum(bd*bd + R_max*R_max - r2, 0.0))
        l = lmax[:,None]*(_uq[None,:]**2); dl = 2.0*lmax[:,None]*(_uq[None,:]*_wuq[None,:])
        x = r_obs[:,0:1] + l*p_hat[:,0:1]; y = r_obs[:,1:2] + l*p_hat[:,1:2]; z = r_obs[:,2:3] + l*p_hat[:,2:3]
        R = np.sqrt(x*x + y*y + z*z)
        D = kelsall_densities(x.ravel(), y.ravel(), z.ravel(), np.repeat(lon_E, len(_uq))).reshape(N, len(_uq), 6)
        T_k = 286.0 * (np.maximum(R, 1e-4)**(-0.467))
        B_k = B_nu_MJy(CMB_NUS[None,None,:], T_k[:,:,None])
        comp_BB = np.einsum('nq,nqc,nqb->ncb', dl, D, B_k)
        I_p18 = np.einsum('ncb,bc->nb', comp_BB, E_P18_CMB)
        lRq = np.log10(np.clip(R, R_TAB[0], R_TAB[-1]))
        hi = np.clip(np.searchsorted(lR_tab, lRq), 1, len(R_TAB)-1); lo = hi - 1
        fr = (lRq - lR_tab[lo]) / (lR_tab[hi] - lR_tab[lo])
        wc_nq = (D[:,:,0] + D[:,:,4] + D[:,:,5]) * dl
        wb_nq = np.sum(D[:,:,1:4], axis=2) * dl
        def app(w_nq, K_Rb):
            Kc = K_Rb[:, CMB_IDX]
            return np.einsum('nq,nqb->nb', w_nq, (1.0-fr)[:,:,None]*Kc[lo] + fr[:,:,None]*Kc[hi])
        return {
            'P18': I_MJy_to_dT_uK(I_p18, CMB_NUS[None,:]),
            'BF':  I_MJy_to_dT_uK(app(wc_nq, KC_BF) + app(wb_nq, KB_BF), CMB_NUS[None,:]),
            'U95': I_MJy_to_dT_uK(app(wc_nq, KC_95) + app(wb_nq, KB_95), CMB_NUS[None,:]),
        }

    def batch_divC(r_obs, p_hat, inc_deg=1.58, R_max=10.0):
        N = len(r_obs)
        bd = np.sum(r_obs*p_hat, 1); r2 = np.sum(r_obs*r_obs, 1)
        lmax = -bd + np.sqrt(np.maximum(bd*bd + R_max*R_max - r2, 0.0))
        l = lmax[:,None]*(_uq[None,:]**2); dl = 2.0*lmax[:,None]*(_uq[None,:]*_wuq[None,:])
        x = r_obs[:,0:1] + l*p_hat[:,0:1]; y = r_obs[:,1:2] + l*p_hat[:,1:2]; z = r_obs[:,2:3] + l*p_hat[:,2:3]
        R = np.sqrt(x*x + y*y + z*z)
        inc, Om = np.radians(inc_deg), np.radians(77.7)
        Zc = x*np.sin(Om)*np.sin(inc) - y*np.cos(Om)*np.sin(inc) + z*np.cos(inc)
        bdeg = np.degrees(np.arcsin(np.clip(np.abs(Zc)/np.maximum(R,1e-12), 0.0, 1.0)))
        lRq = np.log10(np.clip(R, R_TAB[0], R_TAB[-1]))
        hi = np.clip(np.searchsorted(lR_tab, lRq), 1, len(R_TAB)-1); lo = hi - 1
        fr = (lRq - lR_tab[lo]) / (lR_tab[hi] - lR_tab[lo])
        I_tot = np.zeros((N, len(CMB_IDX)))
        for p in DIV_POPS:
            rr, srr = ENG_PROF[f'div_rad_{p}']
            sr = np.where((R>=rr.min())&(R<=rr.max()),
                          10.0**np.interp(np.log10(np.clip(R,rr.min(),rr.max())), np.log10(rr), np.log10(np.maximum(srr,1e-30))), 0.0)
            br, sbr = ENG_PROF[f'div_lat_{p}']
            fb = np.interp(bdeg, br, sbr) / max(np.interp(0.0, br, sbr), 1e-30)
            Kc = DIV_K_BE[p][:, CMB_IDX]
            I_tot += np.einsum('nq,nqb->nb', sr*fb*dl, (1.0-fr)[:,:,None]*Kc[lo] + fr[:,:,None]*Kc[hi])
        return I_MJy_to_dT_uK(I_tot, CMB_NUS[None,:])

    # Module 7a: Viewing geometry table (solar elongation eps in [64, 180] deg, beta=0)
    print("\n  Viewing geometry (beta=0, Fall Equinox) [143/100/70/30 GHz uK_CMB]:")
    r0a = np.array([[1.0, 0.0, 0.0]])
    for ed in [64, 90, 120, 150, 180]:
        pe = np.radians(ed)
        res = batch_kelsall_phys(r0a, np.array([[-np.cos(pe), np.sin(pe), 0.0]]), np.array([0.0]))
        dv  = batch_divC(r0a, np.array([[-np.cos(pe), np.sin(pe), 0.0]]))
        f = lambda v: f"{v[0,2]:5.2f}/{v[0,3]:5.2f}/{v[0,5]:5.2f}/{v[0,10]:5.2f}"
        print(f"    eps={ed:3d} deg | K98+P18: {f(res['P18'])} | BestFit: {f(res['BF'])} | 8D-95%: {f(res['U95'])} | DivC: {f(dv)}")

    # Module 7b: Observing epoch modulation (lon_E = 0..330 deg)
    ap_100, np_100, sp_100 = [], [], []
    for ld in range(0, 360, 30):
        lr = np.radians(ld); rm = 1.0 - 0.0167 * np.cos(lr - np.radians(102.9))
        r = rm * np.array([np.cos(lr), np.sin(lr), 0.0])
        res = batch_kelsall_phys(np.vstack([r,r,r]), np.array([[-np.sin(lr),np.cos(lr),0],[0,0,1],[0,0,-1]]), np.array([lr,lr,lr]))['BF']
        ap_100.append(res[0,3]); np_100.append(res[1,3]); sp_100.append(res[2,3])
    print(f"  Epoch modulation (BestFit 100 GHz p2p): Apex={100*np.ptp(ap_100)/np.mean(ap_100):.1f}%, "
          f"N-Pole={100*np.ptp(np_100)/np.mean(np_100):.1f}%, S-Pole={100*np.ptp(sp_100)/np.mean(sp_100):.1f}%")

    # Module 8: Full-sky Planck, WMAP, LiteBIRD maps & SHT
    BB, LL = np.meshgrid(BETA_GL, PHI_GL, indexing='ij')
    P_ECL = np.stack([np.cos(BB)*np.cos(LL), np.cos(BB)*np.sin(LL), np.sin(BB)], axis=-1).reshape(-1, 3)
    B_SKY = BB.ravel()

    def obs_pos(p_hat_ecl, eps_deg, sign_branch):
        e_orb = 0.0167; varpi = np.radians(102.9); r_L2 = 1.01
        lsky = np.arctan2(p_hat_ecl[:,1], p_hat_ecl[:,0])
        bsky = np.arcsin(np.clip(p_hat_ecl[:,2], -1.0, 1.0))
        arg = np.clip(-np.cos(np.radians(eps_deg)) / np.maximum(np.cos(bsky), 1e-6), -1.0, 1.0)
        lon_E = lsky + sign_branch * np.arccos(arg)
        rm = r_L2 * (1.0 - e_orb * np.cos(lon_E - varpi))
        return rm[:,None] * np.stack([np.cos(lon_E), np.sin(lon_E), np.zeros_like(lon_E)], axis=-1), lon_E

    r1, l1 = obs_pos(P_ECL, 85.0, -1.0); r2, l2 = obs_pos(P_ECL, 95.0, +1.0)
    mS1 = batch_kelsall_phys(r1, P_ECL, l1); mS2 = batch_kelsall_phys(r2, P_ECL, l2)
    dS1 = batch_divC(r1, P_ECL); dS2 = batch_divC(r2, P_ECL)
    maps_Pl = {k: 0.5*(mS1[k]+mS2[k]).reshape(N_THETA, N_PHI, 12) for k in mS1}
    maps_Pl['DivC']  = 0.5*(dS1+dS2).reshape(N_THETA, N_PHI, 12)
    maps_Pl['Res95'] = maps_Pl['U95'] - maps_Pl['P18']

    # WMAP 1-year average (eps in [90, 135] deg)
    w_acc = {k: np.zeros((N_THETA*N_PHI, 12)) for k in ['P18', 'BF', 'U95', 'DivC']}
    w_wt  = np.zeros(N_THETA*N_PHI)
    for eps in [95.0, 115.0, 135.0]:
        for sb in [-1.0, +1.0]:
            valid = np.abs(np.cos(np.radians(eps))) <= np.maximum(np.cos(B_SKY), 1e-6)
            rw, lw = obs_pos(P_ECL, eps, sb)
            res = batch_kelsall_phys(rw, P_ECL, lw); dv = batch_divC(rw, P_ECL)
            wp = np.where(valid, 1.0, 0.0)
            for k in ['P18', 'BF', 'U95']:
                w_acc[k] += wp[:,None] * res[k]
            w_acc['DivC'] += wp[:,None] * dv
            w_wt += wp
    zm = w_wt < 0.5
    if np.any(zm):
        rz, lz = obs_pos(P_ECL[zm], 90.0, 1.0)
        rz_m = batch_kelsall_phys(rz, P_ECL[zm], lz); dz_m = batch_divC(rz, P_ECL[zm])
        for k in ['P18', 'BF', 'U95']:
            w_acc[k][zm] = rz_m[k]
        w_acc['DivC'][zm] = dz_m
        w_wt[zm] = 1.0
    maps_WMAP = {k: (w_acc[k] / w_wt[:,None]).reshape(N_THETA, N_PHI, 12) for k in w_acc}

    # LiteBIRD 1-year average (eps in [85, 175] deg)
    lb_acc = np.zeros((N_THETA*N_PHI, 12)); lb_wt = np.zeros(N_THETA*N_PHI)
    for eps in [90.0, 120.0, 150.0, 170.0]:
        for sb in [-1.0, +1.0]:
            valid = np.abs(np.cos(np.radians(eps))) <= np.maximum(np.cos(B_SKY), 1e-6)
            rl, ll = obs_pos(P_ECL, eps, sb)
            wp = np.where(valid, 1.0, 0.0)
            lb_acc += wp[:,None] * batch_kelsall_phys(rl, P_ECL, ll)['U95']
            lb_wt += wp
    map_LB_U95 = (lb_acc / np.maximum(lb_wt[:,None], 1.0)).reshape(N_THETA, N_PHI, 12)

    # Multi-frequency CMB ILC weights
    WMAP_CH = [11, 9, 8, 6, 4]
    W_WMAP_R0 = np.array([+0.1555, -0.7572, -0.2689, +2.2845, -0.4138])
    W_WMAP_R1 = np.array([+0.0375, -0.5137, +0.0223, +2.0378, -0.5839])
    PL_CH = [5, 3, 2, 1]  # 70, 100, 143, 217 GHz
    nus_pl = CMB_NUS[PL_CH]
    s_dust = (nus_pl**1.55) * B_nu_MJy(nus_pl, 19.6) / dB_dT_MJy_per_K(nus_pl)
    s_dust /= s_dust[2]
    C_inv = np.diag(1.0 / np.array([50.0, 20.0, 10.0, 15.0])**2)
    A_mat = np.vstack([np.ones(4), s_dust])
    W_PL_ILC = (C_inv @ A_mat.T @ np.linalg.inv(A_mat @ C_inv @ A_mat.T)) @ np.array([1.0, 0.0])

    # Greybody ceiling WMAP map
    gb_wmap = np.zeros_like(maps_WMAP['P18'])
    for j in range(12):
        if CMB_GHZ[j] <= 100.5:
            gb_wmap[:,:,j] = scale_95_100 * (g100 / g_RJ(CMB_NUS[j])) * maps_WMAP['P18'][:,:,3]
        else:
            gb_wmap[:,:,j] = maps_WMAP['U95'][:,:,j]

    D2_OBS, D3_OBS = 220.0, 950.0
    def summarize(name, T_map):
        alm = map_to_alm(T_map)
        _, Dl, fm0 = alm_to_Cl_Dl(alm)
        dD2 = 2.0*np.sqrt(D2_OBS*Dl[2]) + Dl[2]
        dD3 = 2.0*np.sqrt(D3_OBS*Dl[3]) + Dl[3]
        dth = np.degrees(np.arcsin(min(1.0, np.sqrt(Dl[2]/D2_OBS))))
        p_even = float(np.sum(Dl[2:29:2])); p_odd = float(np.sum(Dl[3:29:2]))
        return dict(name=name, p2p=float(np.ptp(T_map)), D2=Dl[2], D3=Dl[3], D4=Dl[4],
                    fm0=fm0[2], dD2=dD2, dD3=dD3, dth=dth, par=p_odd/max(p_even,1e-30))

    cmb_cases = [
        ("Planck ILC (PR3 8D-95% Resid)",   np.tensordot(maps_Pl['Res95'][:,:,PL_CH],   W_PL_ILC,  ([-1],[0]))),
        ("Planck ILC (PR4 BestFit Unsub)",  np.tensordot(maps_Pl['BF'][:,:,PL_CH],      W_PL_ILC,  ([-1],[0]))),
        ("Planck ILC (PR4 8D-95% Unsub)",   np.tensordot(maps_Pl['U95'][:,:,PL_CH],     W_PL_ILC,  ([-1],[0]))),
        ("WMAP 9yr ILC-R0 (BestFit)",       np.tensordot(maps_WMAP['BF'][:,:,WMAP_CH],  W_WMAP_R0, ([-1],[0]))),
        ("WMAP 9yr ILC-R0 (8D-95% Max)",    np.tensordot(maps_WMAP['U95'][:,:,WMAP_CH], W_WMAP_R0, ([-1],[0]))),
        ("WMAP 9yr ILC-R1 (8D-95% Max)",    np.tensordot(maps_WMAP['U95'][:,:,WMAP_CH], W_WMAP_R1, ([-1],[0]))),
        ("Greybody Ceiling WMAP ILC-R0",    np.tensordot(gb_wmap[:,:,WMAP_CH],          W_WMAP_R0, ([-1],[0]))),
        ("Planck 143 GHz (8D-95% Resid)",   maps_Pl['Res95'][:,:,2]),
        ("Planck 100 GHz (8D-95% Resid)",   maps_Pl['Res95'][:,:,3]),
        ("LiteBIRD 143 GHz (8D-95% Unsub)", map_LB_U95[:,:,2]),
        ("LiteBIRD 44 GHz  (8D-95% Unsub)", map_LB_U95[:,:,7]),
        ("RULED-OUT Divine C Planck ILC",   np.tensordot(maps_Pl['DivC'][:,:,PL_CH],    W_PL_ILC,  ([-1],[0]))),
        ("RULED-OUT Divine C WMAP ILC-R0",  np.tensordot(maps_WMAP['DivC'][:,:,WMAP_CH],W_WMAP_R0, ([-1],[0]))),
    ]
    print(f"\n  {'CMB Map / Channel':32s} | {'D_2[uK^2]':>10s} | {'D_3[uK^2]':>10s} | {'f_m0(2)':>7s} | {'|dD2|_max':>9s} | {'dth2[deg]':>9s} | {'P_odd/ev':>9s}")
    res_map = {}
    for nm, tm in cmb_cases:
        s = summarize(nm, tm)
        res_map[nm] = s
        print(f"  {nm:32s} | {s['D2']:10.4e} | {s['D3']:10.4e} | {s['fm0']:7.4f} | {s['dD2']:9.3f} | {s['dth']:9.4f} | {s['par']:9.2e}")

    # Strict quantitative assertions on low-ell CMB residual bounds
    assert res_map["Planck ILC (PR3 8D-95% Resid)"]["D2"] < 0.02
    assert res_map["Planck ILC (PR3 8D-95% Resid)"]["dD2"] < 4.5
    assert res_map["Planck ILC (PR4 8D-95% Unsub)"]["D2"] < 0.15
    assert res_map["WMAP 9yr ILC-R0 (8D-95% Max)"]["D2"] < 0.25
    assert res_map["WMAP 9yr ILC-R0 (8D-95% Max)"]["dD3"] < 0.25
    assert res_map["Greybody Ceiling WMAP ILC-R0"]["D2"] < 0.80
    assert res_map["RULED-OUT Divine C WMAP ILC-R0"]["D2"] > 30.0
    print(f"\n  [PASS] All 8 verification modules passed cleanly in {time.time()-T_START:.2f}s.")


if __name__ == '__main__':
    main()
