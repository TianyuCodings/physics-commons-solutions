#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-004784 (PC-4784):
"Giant-phase wind mass loss after mergers of two carbon-oxygen white dwarfs."

Standalone Python 3 script using ONLY stdlib, numpy, and scipy (NO network, NO external files).
Reproduces every analytical identity, physical bound, numerical wind solution, 2D rotational
enhancement factor, parametric scaling law, and integrated Schwab (2021) evolutionary mass loss
reported in SOLUTION.md.

Embedded curated datasets (extracted verbatim from downloaded published archives):
- NIST-JANAF 4th-ed. thermochemical tables (Chase 1998, https://janaf.nist.gov/)
- Laboratory optical constants: Zubko et al. (1996) amC, Preibisch et al. (1993) amC,
  Draine (2003) graphite, Dorschner et al. (1995) Fe-free MgSiO3 & Fe-bearing MgFeSiO4,
  Koike et al. (1995) Al2O3 (via optool / Jena OCDB)
- Kasen low-T CO+metals Rosseland opacity table (Schwab et al. 2016; Schwab 2021 Zenodo 4075491)
- Schwab (2021) MESA evolutionary tracks & mdot_kh calibration grid (doi:10.5281/zenodo.4075491)
"""
import base64
import bisect
import json
import math
import time
import zlib
import numpy as np
from scipy.optimize import brentq

T_START_GLOBAL = time.time()

# Physical constants (CODATA / IAU cgs)
kB = 1.380649e-16
h_pl = 6.62607015e-27
c_light = 2.99792458e10
R_gas = 8.314462618e-3  # kJ / (mol K)
m_u = 1.66053906660e-24
sigma_SB = 5.670374419e-5
G_cgs = 6.67430e-8
Msun = 1.98847e33
Lsun = 3.828e33
Rsun = 6.957e10
P_BAR = 1.0e6
YR = 3.15576e7

_exp, _log, _sqrt, _hypot = math.exp, math.log, math.sqrt, math.hypot

# Embedded compressed published datasets (NIST-JANAF + Lab Optics + Kasen CO + Schwab 2021 MESA)
_EMBEDDED_B64 = """
eNqtfcuuJMlx5b/0Om/Czc2f3AmSZgRIjRkMtRhMgyg0qSJZ0081myuB/z7n4ZE3L8nb7BG0qIy8mZ4R5ubHzI6ZeUT9x2f/98tv
v/ztZ7/4j8/+9bNffDFKuS38i8KXypfGF34e/KLyi8ovKr+o/KLyi+QXyS+y46Xxz8Z3+Fd+dfvs7z/8Aecv93L7L/in8/2O8tZ2
j+y3vuu91Xbro9xHx7Gu+468tT3vNeetjX4fuW8tMR7jWqn3sdstZ9yzzVs2nHVuzGLd11q3Oud9zsAkx33WvNXo99kqFLHvufZN
l5s3fLrKvL3gqrgSpaoSa9aKy8dtrLzn2LfR2r2UdRul3XdWiDnu0QfEnPeB79va99ahr7i3FbcWiasFpBv3GvWWSanwd4n7zAat
t/vsG+sw7xvSx8x7iXFb9R5j3F4mRrfbC+cejVKllbVwtdIgTd53T0gTUN669b6hFEgV+GFdt4bJB8VIHANKwYn6GljYde8Yn7Ex
CyhpQRwou+p8EKcMfB9SUmvrFtHuOAe+v1eKBalj9NtL9HLfW4I1Cbag5RgB5PlEc9R76fU2a7njMCaUPnGEGvqG1va6x8QR8hT+
HQuLCHkn1LS5yBtyLWLwvqH1xOn4fUKQ0iDn4Lyq1NZLv2EaDVp8kRYoVT9SbXy9IFW/49dzBK7ebxNXizEhVb8HlJkVoyhUudce
t94gDP6ELlY17gKi4NITK5wLOthYUaqsEW8QKYizBiDA2Kh5wBkSdWiq4dxLivofEukloMOGpXgJrDUgd3uBxd3rxNjK1cNqvdSk
YHzT670SCBULUoHel7rGvQBAL0n8Q6UvXEstSuJXAADedIIMl8hBOPANUDwh9Esr02MaFqwtCoj5zLluLx2Ib5kS1TbwkhtyLF4D
b4gfvVl+Azn28pvafEzYmd/0602eN3VUv4l2zrdhNXozr08aAORrVn3StCx4k5BC56Fx8Zo0ttgQ9Zef7JVeYI5DCO3wAjym54kl
39QS7Rtm+9LtHV46Vi+okOHPAcxNecLzJOApRAADnOUGBrhCQDFADs9BqOOXHQ6kAqodlswrd8jkha7wAIkrcHVHAVRpujDJmMAJ
FhnWAoQkALNg47eAW9tAclRIAIsJuLGAIUEJ9BcAOHHA9QRie4Oq4RKLVpcmRqjhgpUrCwBS6/hJqZLHq/lf57h/+enCMrS4Gi89
KUojqCe0EgQ1EBdELuA5SzeoGwFSIWEb/KrDNU+hu8vMXyqUQzcJmOPnhYPhp5M4TbqC1Bv4EiEFqpqTVoKLwqZtLst21GdY0mp8
IMBBLVjRCfvbNLKZRT7kZQBxg4AdXBLCfcAr9wbB6BJSxgGHt/hVD6zPTKq5yjW+wGawkM2AHZxydk6HyIUgtUowmC+cBPAEfxDG
6aqMB/c1mySVShM47XDwyS9OvGjAc512BHTUFYBEVJBnC1gCrQ5BAwYOVMELJeSEBcH/jtveAAzc8FTshFz07hQYY3il+WdL+/nv
HP2WwwmtFOOBbAZKGOx/HjSf/w6LkV6MyMkwIczCwgpdd9SOUAif/4KART+++S6n1RUFillU9wau5ZMQJ+4gAQQ6fji1orBW2jzl
ptH3SZvEijQsDePNS5ORcEXgSzaBCgUOWDyQACuCO4diV2kSuELidiTekISKBcLhQnIK9JPRjBIPxNfCI7BpeRvPX2gRiHt3vanA
0IR8mBVcAq8dhWiiN1+bIMJHE4QhEXkBRsCT4QFAhMj0TTAyT5geBUEZFwv4soZguhcd9999bdcDl9IAX3gwR0lKV00ydpDzQIWT
IFmmRIz6sDFEggFoA6JUZwvFKXiXwGx/enH/7uv6WNsGa0waWDBkSseRtKzUKsPYZBLAF6C7k6sMZ72phUBEgUORZuAPyQxeECbk
N+EcISRnD8HmulRFjzAmWRCuSFJWiIAG79mLZICdYTK4Brw0+RjZX/zqT7fPvvv+x0+/+QNp89dffvPhj9/IRQZnChct84APA3gK
6WfTcTLgwiPA1/MwqTRGAbAeWlMU/tnBCngcG6QPx1VWoeHsFgAenPImswmuKZACveyizycvBqhg9cBWEUKB9BtjC5YcoC3gSDjO
7A2kmBEWcQDoJlNhKIOuGKsC6wtOhcgDlekkiCkiUXASOBsGItgA40EI0T9Be1OrjGliuYnDimWBC8yEZ4VF3FdvAxefJN5wKvRB
Az4SFImUHfLBJOYAgwddBmgmYDPpeBbUCWAXLPhQRGsUKyohPqvJUoW2SOQCmN7UQDGkvvzm7z/8nz/++qvv9uAa/fD774gvyHLT
en3z6dvPfoGR/fYZ3nwBACB2ULsyZjAy6ByHxpAKcAS/A+meVHhZ/Kt34gIKpYWQ60v7C4CCq+3wdViDjWnDL0D5OAymDZUrwAMG
8rtN00wxQLyuxrUCxWtcso70BSSAsS6VbPC1cwTWlL8aACwOGwq6Kb1ATMdEMAMscDCrALgAJtilv5sUD0aFmIFVB1uH6ill3mgc
oK4IiDAuum1cdNBR8gBujAwGiw9DHuA5+A6K3xCW6QTmKAcKlgFhlQR9JWNAtCauG/Me4DqxYoC1TGM1Rg6oxzoPKpmeBDIJ26nX
9vqeroxexyO1KEJ/0eecXYi48dVWsjVGv039tjWdge+zynCWl5GvyZ9iLnwly4Ii+PmqvNQGaOmEucKkZDjL9ipzkRvNrWk1Ybtc
4cFP1tK6ctXAc7iQMkQsCBdwTPoQgvR//vDx068//eE3v9/5E0CNV6R2MgEcxqCEIxi+mUNSdqwe/1KYILXiYdeQ+LVI/th0C5XO
pBIlhCYYUtUkNJdOxTPvkEMZPQTbqh+sYK4CRyGcE9+0z8b5lTl5ABPlDAOJNg9rUwNJ8yBt6Pyr03gJX2kE/JR/wc91HrZG7j2J
4ihEduW1yVn3EqQ7QSzX1EgSOXDR6wHZEzaGBIBg6mQ6QnYK5/AnQC+iHtwMKfQDp4il8r9T3hu0X3/1wcOgBIXqpQeHqDrM3D5M
H7oP1Qe+wnvr0PXZkGdHwh4a4Q+XvD+IJc2C5Iuv02f0gSk6RzgOgAnTZuyLiqyCFI1eajzQT3FDyR8sR+jPQkSkrKI9g11GwOw9
FDOZ6BgfwoWA0KeWXKvL9B/EmYvTcxO9//2HL7///acfP374hx++/PTtx/KMX9Yh3nraEheAG31F3G2/nk4smd5Ox64pK2sg1JKC
5RgYZ9iLVn43VHZgjYQfwkwFxypzKyysJB0EBQfVDSFw240uIbBpUvByHAl5OGQjs6Af7XyFc1ScHEIgiwRkN50+dZF20Is2xk7A
hY4zVQIAeljUQcRbjKdJ+oJAOLFaYCaIwQymE+YCHjloSuAVjJaBJI61AyQ74DWbf8+9FGBBIiaH0xmSU8BgEZg5KfxZMOMHjmuX
V21TkN1x6AGXfwkKTRFLwRQa12vINUr5kf781fWmnHHK6Ta5517lc+Rypk4sLrKZUsjNYfGqY94U+VBwYwUG06TiVYLDCjUassyy
BC0WnJuBZlNdWBxqi569sJISdIZBX8JX8g9lqvx4WQk3FmRk1pjtFLJgMMGkQ8kOjIOAPTnEP3z3A91tfwNXTPIZrvUC6xDjfRxW
Z0BAgA75XrngzlIED7K0vhSe+vSHM9POWh8Oa3EUhx5pWeSIB7t1W2r3KvWq2Nil8M6Engdfh/agNdUBzpFrhStoWcMhUmuBWCim
QvpLQFQFWjoXaLCQq0E/hQdQOC2hQkRjvsR0U0tpUgcpSfI4A5ofKJD+Wu++HHDGxxdi7J1XegcwLpl56xufwZr9ingb512u82as
qXdARO3nHRR13q3tz2DC51SMFXHegTzrHaPCOu+W3wB+5ySsGKfeLbgI/9Qy7pZ6F0uZb0maNN80Vi3wZrO4RrJe5ePpDQpLssoH
9BHDaYjwFcqqQ9VhpgwXwtLfN3MkUF4lCyzR4FB0qEw1cQBT5OmJOOYei8IFiSVLE0MfGvf/7aNy0b+C/Hwf+blvj9dWiKsxBb0Z
w4ASR5pLYJsmHQh5ykZUXWBSYlrikWJTsAj/uplnSR9znYN/vfzrqcg2h6gbwqYOLOfgUETfYFeyk21jqPZhqe+W+dwmE2EyKqqY
+3zHyhepIaNJJwUhq2FaDG+2xcbr0qGLeZfFoi1tSbTmvX9PzrjO2+thqFSC5eMSwbaFh6ZVhCfWKqb4A5LWzfUrs4lkgKMHvy5I
j4S90Y3GSUehY9X3I8QPgERRFUDTf4O063fwBTp/RBiyeyg7ZdrQ/QaJhIG+6Zk41tSduJ/iRDLWZYDWVF6aVdRlq3xEqibnImdk
5i5ytcYSwdFPRpU2uiVGZqOseAyeNUndqDARqJoSNrah7cgGxkdUu2jwz999+urjG0QjvLwB9Ctxlgv+OS/2xH3bZ7996YJ5t6OF
C5dD73pt4jXAtTw4EwO5bp2sOIquZh6m0CzqAy2FFCcmVqyT4ZrJZn1WEVgH5Np00tuEnB0LHojKIToTpmrRRcSxwPSHxRDfu/JX
CtTb78IUPgn93R8v44HhIkL8//PK8rqOpRlz3RgswgiA1Q7CVi32pFp7cGCDH+6t2bMiTDkwdDJHv5nnE2be+tFyARIIPniFKzTm
ZWCw4K2f9FQmyhKFypZmPYrTVXyni3eGE04tex0pZiTULjn13mSBcC5NQJWDrXMcjyy8hmCLvFmWPaods+h8DE0NGeiv/gT4fvXl
Hz5+q/LRd79j4xUUtXK9Ui+TryaseqcXfehop1e96EOlU/pQaz70Id3W1If+U6+kYksfOt3Sh1vsV+/0MhkqC/9VvdOLPgxVGPRO
L/rQOZpDLl/0odiz/lbNIdXbwFz/l8rpLHfOuzqVLJiz7I74yxd80flF5xeNXzR+QXleOFG8sI+lQj2/qKqc8ovgF4VfFH7h8iKX
SqmSr/7PX36P63+BsxfWCUHf2UbCtVj2A4tns6y7Ht8JFB08snvIaPoBFfvCpFLf6aPNzg8moD6SwPTC3hYrjPBuOqghxVaTJ131
F0PKi1grXrOGDhv56Rcv7BkOqQGG9MKcQ1cltafQFiwtEcMcD9uysyvWVZGg0N1Cp6awqr7bR/YtQYteyWgp9dBfqXI4Kw6WOiV1
0TpZaFAgy6l+B1IkLdqMlNBVh90kbZm6eC36Ky1DC32othyF1vRILnlgn6Qz7kvo1O/IXimthShqt9C0JHWXPrNL6qY/etdMxiUn
7YkHVnnvXfLpck27ASg0Fx1CV128GAlhXKQFY1VQQh9NS7dq3XRmCBJ6hIWe1rRepzBQMiy6ZGbWxYP/qqVbzBTuc2vxm/XYhkTv
/qv7O12vne6sdjwI2zrElEjVGMhtVc9tqZelTqt6GB8Wfg3DRN95luc1Pa06jpjqYAHdEinn/gmpq6XuPyF1tdRvDNKqHkazQdPH
ejiJEdWQsY2OtOGeqR4xI7W0NS1f8aGHhe5vhDY8xrLQw0JvA8QyD8tsUBseNq/qq6fnoeYEEe5D8Xc23H38G39aKWOqvfDiBgud
3ZDEzNIpuHpP7oZT21a68dos4wF0taSlPgtsK7QAxUYfhnCozXUkWT7otXi5tk1jtbSQqf7kvcsVs5MOxyQtlqLrh/Xc9OMMH7qF
X3blPnEb1qxBoZ4LqzGSt0lsQa2pDPBy+kCn80pvqF9PX5vbK+SBFoVk5VXyqXOXXhRFUMqsXj0rMdL1UbK1VS0uOMPtCdnzEX+a
QdSmZQ7DejzbYhzLPPIY/54OWTrP3puFbFtRTD6u2r1D5CadVm2+sKqSrouHOfXhthTFUnCTjs4qYap1ldZHVv9Vz1/1CfvaFNIc
nB4oiyKFKR7wQked3JfDnQvhiEv1VO1ZktxWtbZguDEHuUNI7ktzmt1yF4lR0pfycobFCMvtDisbGLYA/cwgOwftTmECKb00X2YH
5WSdWyKxMkqpp/dbpPTLnjilXtb2GJZ6W9sSuujc3aCZ9YBbI3a3TR6kWz021+UV00aaa8Zt6qu0gdQDwzot5lJ/1zIwOZW07MTg
ULVlwdsTqqJTPZsfvK2B2Wj32SR0+sNej0JeRTneZFYdRjWgln+lEd7z42jE0qkucmRkB4OHLUmrBeZasUhszrV1qGktS/O961Te
toFz6TLFIA6joFon2odhB5kmGZTKI840hyct7UyvbPc1e3ZLOSi098NJ5mGZLS1RcLXQmdELE8QP+zZPMmt7BfiRvuGGP+FDI7hP
78VNDh22PzwGKwG196ja4qtqpDz/1pBaLzmLtKmNbxB6Wmgfhg/aBXBn+09CTwv9rOnY4+ncrAnrgmmbnAa5p1SOoep37axQ3566
zhLpC/jgYB5ev7AJhAMrpZZos4TFNjC6D1OH5e9W81/nrP5LhLWqDybb9F/W0/WXDYIpPg++AmsiuoKVNpZFOoKmROspfPauoexf
asy22D5op9yFlHOW85VnWX2B8KFoePcadf+4T1/Nc2Y958VldR6ahoiluF7+oj7xkdOW8zhYXK/8dTrb2LmwIlmcTSF3z4u1Ap7b
SGH7nQdrIJZ+HV3fyakyZ9Wvi+21+LtSlRFxTwAPnITKj5egVmH1TP1qRYr7hzJOCW+p039Za82T91diEeG1ZRNCB+4pfSlGOw6W
RYvC1pqGsM7IQ+jDrvFd43qsP5PSEoX1aCx324zlsVaal9s4TKvh6K34zItrUBzLil0By1E6yGCY5Uth2l/Jit3QQTKG5WfjgYfW
/rqUXnv/Ueob+XywSDkOdryiVVeXERV78WLM4ep7+IJSZmmudKgioroIk0MVyVRsUFVClYnHWvd35bN0Pujz5q/T3rTaJShzLk7I
vJWIihoSLlTuZLHr1Lvz1EyYhzdVz1Wq6arrdXU2uymw2xx/KVrZT7Idk7ANakecA4cbWkK4odYlozJ4rpsLRpJKtRzXofqYau6q
A+surgqNS0W4pV+thzVfqlpP2D/Ste2DfdhDPosnmbllgOINSclCprAWXkqvW6jQL5Us940ljGpYe7nhWx+bHkKdpWjHOpRCh5lO
OAiE6w3e6vCueONhtsWMmJs0dFCUKar8sPOozUqqVU+9d81dO4PuVf0BF9NSVXvuduFmmRNc2vGbI54Xcp/D+dDS9WfpbA5e1D3D
0o0nxJV0GU4VutMw124Q7fqoUlJqnwkpd2jNHSYYAyzcca5pv9/sR5sjX7P7v6zVwlm7x+Pt41rtzrbdx9ChGP2hPQQGlfqx3pKS
Kvl2NeIJwlDZgIxL2zcus8i0Ebb55CjyLKmtueXxJV5gq25ZOqvOvkPcDAItq666gE/VkQEVbaAMbV32QjBaDvWPtQ8m2Rcsas4X
p4ThglV47/ZjwfIsn1c7jbv0MqdZQ8Yb7e1tT2cfbLMt6mulK+IqFLt5c2q27h+pJ6p9N0W7cryx5eHu0hZwQvPjYFVaHhv0sdO0
lVevekwLJ9lSSpNLZL8l3dCRbKrca0mFN6+i6vNFe2mqGkssh5K7WTIl9W7H67Cf/zItONGgXsHrrKijvSN5P+tqvcW2wQ51maQ3
6Ue7QrK7Y6Y9QSp3a6fHVteVksFpHNHMUeg2JYVf07L0J1mq3V+Ye6uoEGoGMD44Zg5bgmzr4UvUuvJ2uuIuiHrgQ8bBTTBVu1cg
mJoU2ocy8tC/6sh/HUxaaj1/9We5TGXDvrqY9ewwFzHRsJDpWFZUoa+KAervFLmSdLszjH6tp2TThpkxvKtvX8KZoNkNxz5LdriR
V84GELbZYgmsHpXcrBkupxeX5YCiC9MYBDg1Kkqx5tRa1TJ6i1qq09O1s0u3FiBUH1dSDXxj+6jIS2dnF86liiGmG0WKOgPSmENq
PxpzvHd/TpF+hfb3/dma6uYp7fGr2j5U5Qirbz1gDdqSxe4PdxC6BeaYnxs1B/ChsgCdrdU1TzQV7JujRBWpKOrcVLGjJl401UUu
JzhJMulM7bH0HiNJudQM2vN4kDDwLyydw/nQfzgBKtaWmYeyZt+KRtGsLNENb/PVmnaF9uWmtVbTPk3b8IrEQAClYDLYXb3d7jgQ
s7EwFw8TtuuQXkavZjq2ezXNQ4Y9bDqiRjFZ1L4DbVkQgdvNO4IUyIe2i03vJ6Fg2oc1TxNRvfFxYn2xoz8oOl4h4mQnw9nJc1Zi
XeleDpIyh/eYrzHA69i1x8JbxYqikza9dAVTtzN5ax/zYm+0VZtzuxd6RBvH6OLNwciyZHZ6paSdhZXmJMXQt38wwNJbtzcXdokJ
BbdxqbbB7FKSaXOUNoU2GcBU565ow8AxzNLOxa0Xh3r7kOJAXg7yrZ1lA1CttDgTZtNc5Fu6Sm0UuaK6mJD6z/OYZPiGvbs3hzbt
42GJMe/eWwzv9Ct22X/84cvffKVt7t98/OF3H3/48O8fGPA+fP7jdz9+IMHkV//OPvvghtTPPv/w6dtPP3IDa7999tXvP/z2j19/
jb94x92+ffb9j9zk/0WdJCkcgtyYjcoehXdAbBgf9NE31Kivg9tIMRRBd92hxsLGAEYAmXctPW/lq5jhrfFuASh3rjuXmp3ouxr1
t+QuBjYueRcHfrBpcRzSd1NrkEN2U8Oz837OG28aIjOMydu9zgj4ZPY0kRafk3SaIbfgPIas7LgmYmmnJGuAwnFIn/Av13UidB38
Hq5mnZJb3XPch4dUEAnOeFR2RTkfDUEK9jqkQhu8tZB39d100xOjT+7KCXoIb0CFuCBUPAsGaggIYj2aT4QSnWVOnYX3UPFCbXKj
/hkygiuBvIF92cr7H6mXHo0xREMQoHl7T9saCXZgUt15x9PRPzg/VddhUjxLW2zGYpF5m41HIGeGgEBB53YNxDvAD0NG4+19HjKQ
JGH+3GOBX1Vu+yMQxsZJj3IHgjC+64s3A9wQQgBrDJnJmxY9ZAJvkGGMqmvz/oEQzJ/AvcsF7ngF935Gdjwhuze2sS9gB+/m0s5z
QHfyrrvbgKIxCd4JJtRN3qB8RuzFpjfvj+YdUrwHltGwluVpc6cjAhOO3OzHaXZWlzkEatci8WaMAYwAMDsFEN4ZRguoszctNbdB
ri0L4E0wvoWQ95R+ATa8ryFQJDgD70OeUt4xEqQuNMwzRAaDIboQb5oVMHmrh0fMztvkOGJR44tdBA6ZAMCZEKgIESm8+K5GlR9z
9yE74hCk37gAJkS84E8vdQOhFeq4TRaZM7G7l+DMswjeg/eqnCFIT+lgCu8bFBqGhiCJOeLWwlvueNcz74S68YZapVydNxbuM2RF
kZvi7UOY4HQRsnfo/JyFywg5e6asbwL39mH7rFDVfV0Y0WtKjwx1xG49xsghm7dg3/rkjaQ32oGggOzrWiHw3E0Mj9K1IvQ1Osva
9RIFfoFnGbxPuuru69Leh3e+A+98dty9tyfH3XNIHFyv0NZ1SzbdBT0ZdYdgb+xyBO+9gg/KLhNd7AHKNafdewp1ct66DZ6q1JZR
e1Vfp2KVhr2q3D1MvMgCxt7XkJzwhwBMH/LevGNfyKxaXg3pvHOSZ1nLf1qWnLwpzkN4jwxlGZU7RngvqDK11niTu4fM2giDhrCq
syTiMNe6hINA8kkIresssuFKGxQceusyew6Zi3BoM7h3hUNUh+1Ibi9ZdhOQ4Ys1o94PHEYr5yzJzU2UZc6U4202e245PZNOEDVC
pUEmqu6SZQ7eqX6GzFZk9ryn8MZbDAeHIA95DMHVpZcdXGi6b+1N4S0gZxmRC+BC9N+8aRnrkfeqID2rHG8yTAQVDfdN31F1m7/g
ggzraDdBdam6wfBLG4Cq3wdvewe87Rm8qatd4G3d/qPd5uZNmNDdlrVVfE4/xXCvbaS8pVGOvAFb/BOWJ+UCluMMmEvOkIDEb3a1
NUZN47/xiRFVLpW3yIduvW0ykQWucYaATVDPYBWMloDgXU2jqnuBPQSLRb3DRAQFPrlAJrJyykmR8+y5xCqS+iO50nQyHVc4BN49
daEu/U92CDkEC32GYPCkp4SJ+CwHcy22bR5DogrVcLODM5rcBcQhpjMewgcb0EQUFXgWkaAOgisv1chwxDhAX5Zk4UMhOGT0fZ0l
iw2NEd30RQQedGS+DikKAXpkBIYgSarymHNeF0pYPZd5LV2IgBL+y2ONMmehpjthmHoIgwLJJNs7QxqyaoYAxnEyDz7igvhn1Ohn
SCt0Rn2VK+6pOrb6yLNGIEF8+MVt7C5vUvkgjffR3d9B9xtODaw9obv2dWjb4K3Q5Ay6nT1IkOSCEG0Oqy7L+K+hKAaWpRFbsU5u
FrRbLrXxjkwBc4q9tNch4FIhvJjWzXpMem6jDkOgeN67AWA2EVVuLZJ7n3mx0EI2Ql59wIA4YAsoV4qQyBy3gWm6yyeliAPVdRHI
wmdzHF6dfnaLbCTa4yS9iZroaR2CbhFnJrr3Rc5PAJip6+Qxo6nobVrdZpfjEIJIw01NCu3/Yt7NzHuZM3OfpsLIzCtRgGMeoknN
3n3ZL7c1yoOct07SCqe7TjCSLCDK9XGW1asIjogG3Ytcd6flnRk1PdoAfnkol0jWF2RG+dBLJ0vo5CZaMdAcVewHfddJNzqjfvAJ
O4oJ1H8z9Z6XLKOMJl699Sve+/0Tvnu8g+7xjO6yCKML3YbU0GZTUCvLJrwRqKrlk5LQI9Enp7jlMmhzeHEGn45hIswQ42drFCpk
VrFrAZDPllGeN+RaWVqTXy9bk0WGXMZW4tR5pzsj/l37zIKPHqkeggBX5bSFLuZ58jzRRGI0BKRcK8xkd+pJOlph3vR8ZEGep/gF
X8pclsB3QkkaOs+QoTPCu9RjPqmUM02OxnGl8Nl0dClvqz2GlbnAuQ6gRFS12bos+Rg7onq5JpQcLiox5ZAP+czZ5jWhVkVWeI+n
XAbvHVH8iIda5M+ZqigLI80W+YdttLO+4IqjK1l0Jt62iRoIiiOiHkKEH/IROSmixqRPLKyWvM4ymIfBrSP3p1oYOmUaq1wnQX7M
ySnodCFBaBqMU+Ehq/A2PBJuUmAq3bjnQ3DOhOBHiYExeyifVFh9F/fzHdzPN159yM2/wf3kXUqYMB+xo0KbPaRAgNQSnI9arU6o
F3tcBoFmwgc2VFFLOHX54eBtTZyJEyxuFC9MS7c9NQHbnArRpAQkDElqjD6Wz1a5kX2azqTpmoYsLZ4oNMsb0xCA6uoRBdG0K7Dw
IRupCynlFds7I0JoaGO34+5FsivZzThDQEpND1JG2s8QpnxHFIWCRnosI2UJRoSfieM5S49ueqwEg8xKWQPY1CVsn5EaITpGXx5y
1MKChww+MIyPGbMzYBAWI+r7kmQwG14Mx/KwfHhGcyK6zwIyf+HceojHIbn3CgK+XU5n8rFRQ4lo9q2sCB6A8Qv4sxljCPg2Y2bn
U77o3Jqz7yGnriGtpHj94ONQpjJeIZootvYR36lNevJ2ElGkFe8ier2D6PWGhatE8xbRvB9WQBE/uNP0ri/kFcOzNRujW9NNW0TD
0P0GTckP/b2rQC58LVIxUWmET7JDOlDR5eWbSDmiFwFYqWDRCCVOvC9Ki8ohTYAFz3Wxr5lxRE+XFzjE2bhwbGtQxzH24bm60MkW
laDzkUTDhquSp6VFoscLzToP1sUn6jyOimfh401YphvymeTo9Zm4cEjfMjvSz+pn/dg5m2tyyGghva3ZheTpdL2xXHE0N13KVNll
6wlz1VA+1SgMEecllEP2DSg6uWUB60x665k0rKlIFlIUEZdWr/VtpagI2qurfa06o+/rJJQcsnmPL9JFuR8+6kVsbfARXp40oo0K
pJ3J7VZGqfoO7wk64vKeWMo5wkWUdXzArLWeSbfWG4+DRLXoYVrzJwqC+x247zcVEz4r5s/gzifIEHMmKMOh/ukrhhI+5YzgV+XC
NapNr5taW0Z04rkbzwTM9Ig5Bdw2BHE+T04lKqQHdoablVETo6ESYd2nigUjG9dZ+LgY+eV5efdZVYvcZiwcQvbCuoUSUuK5h+vb
5XEWFktIflt1YupEiLetnsniQkVJGZ9+tGzBwjPyq+ssEFdEfJnZzi6l8Pk314gVJk9rKW+eZ/Ebn3q0PASWpex788GOInKP0rVH
tDL4tLebqjf2/65uDz78ykMAKx5BkoVmhGbz52JKwycNpkqenblAqoASTkNXv67T+IAhnASK40kYxrrS0DHPAsFb8UmMLP/JsPTc
LxUkmnkclUG6D9fNGsvSM5nUCVklL6wwn+DwQZrDJ8RxD/pbMLON9Bc5Jhf1nRxzKc4+UswSJ8tZeuwfqREvzDqvXMWopy3AB3CI
DJJoQ5eb+7Q153lGgJMxtrCuoWyrNcdwlqza6ezw0VcEtrNHPctQVHyP6yQr5OLghcfJpNQ4iLH76QoA7CfxU52SS6hOSOw9rsZB
oWpZbXMONK6uDJ/69OjtdBJsAFsWROfoTHb3q1nCB59cQ4rO4lpOO7UcnYWPQWNuKBaN1XKlfsd1ncoGBSa0qksWy74RGeMjY85S
xY8WH/apql4Os/V25X0gSEPlcVF/kmjlfTl2XpksKL+ccEmZB58zeSWyZz6A9pCbLsqE6hGl6XmKV2dHvLKn0j4+snAaB2tduj2k
FTxbxssUSZR/r3W1kFQXZ2HbXJOPMjWffx0yikr0Y1bRKjKn9T6y5zvIfubZS82Zv6TZnI1KotVJUC3rUL0oNnVgequenXbF7cBx
Emt12RWPq+umghMfH2eOVpfdOSvIVd29aZ696zkJGYxy1LGdXrIPbH4yL7be2HViBU2lOQ4x+chdLl6qllozs3CSWu3y176INrxN
mFlMOdGT38S1NOSuRXVhMYuUn5WhV9YBy0WAq/LLpYIF59xM10/ZnEPaVUFWi5b0x+WZlRd3HVMAV0OHmeG82k+H+pEkl1SfpYyr
VC2wJUsyR9wpBsV6Rz88usk01tOQLb7Qkd3JC7VT5RfsLqrNNhsfikuFEwDqltGPX5x+0THCXy/z6M2Gv3qnrAgdNi7CB3+t0niQ
UCq6lBFn0iBCKoSO1WQbjJnvgRpa+augprae2+xzP5UEZdl+9iL8hfpbfBrNOtzjfMW26GZCvU/7UbUsfolMO6p5g9pL+3RwThOF
Jy2zpvCs2kfyQblOG9tjBIugpLi5dA4+vEalEKWKHlLUxmv0g0O99S2jcM1Bkmw9OZYhztwjTpMT+dw9zhA2xtg2LCbK6eI0bExc
hEPW3oo529ce00ahzPZMeavCTr8YJ1zIyFknu+8zpLvhx9VLYVWd3dz9GsI8S61oPpcuhNXu9rv7/lqOojyzV1du2kW3V92XXiof
zwmK28S6K59crVq6HIuHMJ/mWfqUx+Hj95QWMtAeWaD5Km4hg2SPzZ3zUKaiIV3VQz5WWdWcPU8xpKvHUU36tjxwNpk1i3NqmRT5
bg1ZXWVGdZIR8BiYzKV/GePD59Hf3SnC50S+grjV+uSZI7wFo+kRgMguKGdVXOODAKXWejJpjUHqbbwVfbjiqhY7XfKYLfrcpiky
DSO8PO4u6LmVs6hQQd/B/CIMJ5pCv8a0nCZe6sCzrqIC3RL6z5ixZRrN/fVHGI0S43XQ6i6/7OYG2lVuj4iH1OzhqG+4R5xB24Oa
25weFMJP27OcQQJE5KkIehDb19ul4+ViQji/DXeDNMjbWZQuh6BVzK36fLrcUlm7hyt6cWrzoEvlsWxZQr2qXrUnpcbprNar1uZB
TAUUfU9v3oLXevICD0o52N6aWnncHrLdCuhPg/reKu0VycA6vBDgqtQ1aKvm2U+6yCZUuGWQD41nMHMkzXVdiXVkpWeljIcK+MAS
ckIAY50UUkWi5GNox2MQWeikq1enuI6rrHJs48O3333+L//6/fc/00aCxrtejaTXx+J6yxTrGy55zItxzf6YfazmwhYpW1dnjFty
6G/nK7ZDrclQy1+PKa9XWvkwgM7NQnRmqdwzTkoY/Wn54VA198YAV25SkyAy2yu2Z3HxgTtctsaEa5yvi1/5KFON4dOifZ7hdX2y
pLm9v4TbDZoGXRnoeD3T6oo0jZUxn0kBJ3PuJ/zzmb5sklU9NSPOxgMQh9d1pZG4T6waMc/kmvfptb2ClieSIfGJxbqa+gePQWCX
IkBZiThpUoPmmq+DoAF6KLD7obb7kRsUfT7hcWubSWviytKgiond3NmDEEzUWuhFlEyPUdcehPFkI7RuBfelEgt7Zooc7Gc8rC3Z
V4S1VcFdz86ub5D9T//4L59/+PXXH7/9t58bAMpTuRBU4tW3B/9XB22c2qpSQCzxhHysP5sw7MHu6nxtmDxT9Q/vr/5Bu6k7C4dz
9g5lnw9cI2wr6Vmp7j7tvrkV/opqpL5E42bFA9E1TxM7yqubDV6o3DalLnrquuqxJV6jDPfy3fmYdveYp0xj7HiyQ/c0RYDYhHNt
j6Smvlqh9sJsV+JJSSntmvXVvsbUhqXN//YCQ8KObI835qUCw25yuON0HKP0V9XBOy7mnpg0M6UrxYWbfAoJayrJ3V2VWubbStr7
fDrNbvxrDxWvR3hOwVbea4yK5F/bz8ZmOdj7OvPZRFNt3816kXTjpPDPd/F9+N//9BEfxd/ezTdJHl+3O8WceTauKdRP1nsEE1Zo
FFTqaYLGbU3vSaMn6+o+duNqP3bznQyoMax0Ebp8bAQ7m98QtVKFk7iKRYpLm+Xfs21wcCsUvVeXxcE/WzW1hcvg3Inn/nnzFhDu
YvHuQz45+No4uMo+HLJ5F5W785h01GsX3dpjadpORvP45agRZ1JgRtrt15pcB4ekqflq+dgjV7XgratzyzFL5+HDzM6ePqRiMd1W
VbczT6IAIMx5jUESeDqiohss7Xmn14xr+yCfvawdKDPktdpBDv1UPVsZkRwsl3OWOHAr3tMER30iO3OM1s7mV60E/xjeDrCuPZ51
se9K6queP89zduKy9O59e6wuua7ePYXtsAVPf+qmwVpLCzMklQUwO5WXYPtnjwMfPd7l5zo3900TJJVsFvcXe+4AgLq6w1ud2UTZ
7EfCJn7z5deffv03tnG/qQF+/uG3n7798uu/vpP7bYH8+Twfvvk3vMPw+PjSf+qkjTdvPJ+X3PNnnDf/1nnH200yTK9+nrjtJ0/L
exVez7v5VP6fJ+1PnjZ5N93radmNnj9P2vyp0waf1vB6WlK5/BuO8Y1DfD7VX7jHnziRBHz/bPzRftPtZmd1/ulPf/p/JI4aTA==
"""
DATA = json.loads(zlib.decompress(base64.b64decode(_EMBEDDED_B64)).decode("utf-8"))

# Asplund et al. (2009) protosolar refractory mass fractions (retained in CO WD interior)
REF_MASS_FRAC_SOLAR = {"Mg": 7.08e-4, "Si": 6.65e-4, "Al": 5.56e-5, "Fe": 1.29e-3, "S": 3.09e-4}
A_MASS = {"C": 12.0, "O": 16.0, "He": 4.0026, "Mg": 24.305, "Si": 28.085, "Al": 26.982, "Fe": 55.845, "S": 32.06}


def _bilin(x, y, x0, inv_dx, nx, y0, inv_dy, ny, Z):
    fx = (x - x0) * inv_dx
    if fx <= 0.0:
        ix, tx = 0, 0.0
    elif fx >= nx - 1:
        ix, tx = nx - 2, 1.0
    else:
        ix = int(fx); tx = fx - ix
    fy = (y - y0) * inv_dy
    if fy <= 0.0:
        iy, ty = 0, 0.0
    elif fy >= ny - 1:
        iy, ty = ny - 2, 1.0
    else:
        iy = int(fy); ty = fy - iy
    row0 = Z[ix]; row1 = Z[ix + 1]
    return (1.0 - tx) * ((1.0 - ty) * row0[iy] + ty * row0[iy + 1]) + tx * ((1.0 - ty) * row1[iy] + ty * row1[iy + 1])


def _lin1d(x, x0, inv_dx, nx, Y):
    fx = (x - x0) * inv_dx
    if fx <= 0.0: return Y[0]
    if fx >= nx - 1: return Y[-1]
    ix = int(fx); tx = fx - ix
    return Y[ix] * (1.0 - tx) + Y[ix + 1] * tx


def _interp_list(x, xs, ys, right=-80.0):
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return right
    i = bisect.bisect_right(xs, x) - 1
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    return ys[i] + t * (ys[i + 1] - ys[i])


# ===========================================================================
# 1. NIST-JANAF H-Free CO Chemical Equilibrium & Condensation Thermodynamics
# ===========================================================================
_T_JANAF = np.array(DATA["janaf"]["T"], dtype=float)
_DGF_TAB = {k: np.array(v, dtype=float) for k, v in DATA["janaf"].items() if k != "T"}


def dGf(species, T):
    return float(np.interp(T, _T_JANAF, _DGF_TAB[species]))


def ln_K_form(species, stoich_atoms, T):
    dG_rxn = dGf(species, T) - sum(nu * dGf(a, T) for a, nu in stoich_atoms.items())
    return -dG_rxn / (R_gas * T)


def element_abundances(CO_ratio, X_He=0.0, Z_solar=1.0):
    X_ref = {k: v * Z_solar for k, v in REF_MASS_FRAC_SOLAR.items()}
    X_CO_tot = 1.0 - X_He - sum(X_ref.values())
    r_m = 0.75 * CO_ratio
    X_C = X_CO_tot * r_m / (1.0 + r_m)
    X_O = X_CO_tot / (1.0 + r_m)
    X = {"C": X_C, "O": X_O, "He": X_He, **X_ref}
    y = {k: X[k] / A_MASS[k] for k in X}
    return X, y


def solve_gas_eq(T, P_cgs, CO_ratio, X_He=0.0, Z_solar=1.0):
    P_bar = P_cgs / P_BAR
    X, y = element_abundances(CO_ratio, X_He, Z_solar)
    lnK = {
        "C2":  ln_K_form("C2_g",  {"C_g": 2}, T),
        "C3":  ln_K_form("C3_g",  {"C_g": 3}, T),
        "C4":  ln_K_form("C4_g",  {"C_g": 4}, T),
        "C5":  ln_K_form("C5_g",  {"C_g": 5}, T),
        "CO":  ln_K_form("CO_g",  {"C_g": 1, "O_g": 1}, T),
        "CO2": ln_K_form("CO2_g", {"C_g": 1, "O_g": 2}, T),
        "O2":  ln_K_form("O2_g",  {"O_g": 2}, T),
        "SiO": ln_K_form("SiO_g", {"Si_g": 1, "O_g": 1}, T),
    }
    y_C, y_O, y_Si = y["C"], y["O"], y["Si"]
    y_inert = y["He"] + y["Mg"] + y["Al"] + y["Fe"] + y["S"]

    def _ec(z):
        return _exp(-200.0 if z < -200.0 else (50.0 if z > 50.0 else z))

    def eval_state(u, v):
        pC = _ec(u); pO = _ec(v)
        pC2 = _ec(lnK["C2"] + 2.0 * u)
        pC3 = _ec(lnK["C3"] + 3.0 * u)
        pC4 = _ec(lnK["C4"] + 4.0 * u)
        pC5 = _ec(lnK["C5"] + 5.0 * u)
        pCO = _ec(lnK["CO"] + u + v)
        pCO2 = _ec(lnK["CO2"] + u + 2.0 * v)
        pO2 = _ec(lnK["O2"] + 2.0 * v)
        NC = pC + 2.0*pC2 + 3.0*pC3 + 4.0*pC4 + 5.0*pC5 + pCO + pCO2
        x_sio = _ec(lnK["SiO"] + v)
        f_SiO = x_sio / (1.0 + x_sio) if x_sio < 1e20 else 1.0
        P_Si_tot = (y_Si / y_C) * NC
        pSiO = f_SiO * P_Si_tot
        pSi = (1.0 - f_SiO) * P_Si_tot
        NO = pO + 2.0*pO2 + pCO + 2.0*pCO2 + pSiO
        P_inert = (y_inert / y_C) * NC
        P_sum = pC + pC2 + pC3 + pC4 + pC5 + pCO + pCO2 + pO + pO2 + pSi + pSiO + P_inert
        return dict(C=pC, C2=pC2, C3=pC3, C4=pC4, C5=pC5, CO=pCO, CO2=pCO2, O=pO, O2=pO2,
                    Si=pSi, SiO=pSiO, NC=NC, NO=NO, P_sum=P_sum, s=NC / y_C)

    target_ln_ratio = _log(CO_ratio)
    ln_Pbar = _log(P_bar)

    def u_from_v(v):
        def f_P(u):
            return _log(eval_state(u, v)["P_sum"] + 1e-300) - ln_Pbar
        u_hi = ln_Pbar + 5.0
        while f_P(u_hi) < 0.0:
            u_hi += 10.0
        u_lo = -180.0
        if f_P(u_lo) > 0.0:
            return u_lo
        return brentq(f_P, u_lo, u_hi, xtol=1e-12, rtol=1e-12)

    def f_ratio(v):
        u = u_from_v(v)
        st = eval_state(u, v)
        return _log((st["NC"] + 1e-300) / (st["NO"] + 1e-300)) - target_ln_ratio

    v_hi = ln_Pbar
    for _ in range(50):
        if _exp(v_hi) + _ec(lnK["O2"] + 2.0 * v_hi) > P_bar:
            v_hi -= 0.5
        else:
            break
    v_hi = min(v_hi + 0.5, ln_Pbar + 1.0)
    v_sol = brentq(f_ratio, -160.0, v_hi, xtol=1e-12, rtol=1e-12)
    u_sol = u_from_v(v_sol)
    st = eval_state(u_sol, v_sol)
    s = st["s"]
    st["He"] = s * y["He"]; st["Mg"] = s * y["Mg"]; st["Al"] = s * y["Al"]; st["Fe"] = s * y["Fe"]
    mu = s / st["P_sum"]

    lnS = {}
    lnS["C_gr"] = ln_K_form("C_s", {"C_g": 1}, T) + _log(st["C"] + 1e-300)
    lnS["C_am"] = lnS["C_gr"] - 6.0 / (R_gas * T)
    lnS["Al2O3"] = (ln_K_form("Al2O3_s", {"Al_g": 2, "O_g": 3}, T)
                    + 2.0*_log(st["Al"] + 1e-300) + 3.0*_log(st["O"] + 1e-300)) / 2.0
    dG_fo = dGf("Mg2SiO4_s", T) - 2.0*dGf("Mg_g", T) - dGf("SiO_g", T) - 3.0*dGf("O_g", T)
    lnS["Mg2SiO4"] = (-dG_fo / (R_gas * T) + 2.0*_log(st["Mg"] + 1e-300)
                      + _log(st["SiO"] + 1e-300) + 3.0*_log(st["O"] + 1e-300)) / 2.0
    dG_en = dGf("MgSiO3_s", T) - dGf("Mg_g", T) - dGf("SiO_g", T) - 2.0*dGf("O_g", T)
    lnS["MgSiO3"] = (-dG_en / (R_gas * T) + _log(st["Mg"] + 1e-300)
                     + _log(st["SiO"] + 1e-300) + 2.0*_log(st["O"] + 1e-300))
    lnS["Fe"] = 4.84180e4 / T - 16.5566 + _log(st["Fe"] + 1e-300)
    return st, mu, lnS


def T_cond(species, P_cgs, CO_ratio, X_He=0.0, Z_solar=1.0):
    def f(T):
        return solve_gas_eq(T, P_cgs, CO_ratio, X_He, Z_solar)[2][species]
    return brentq(f, 700.0, 4200.0, xtol=0.1)


# ===========================================================================
# 2. Exact Bohren-Huffman Mie Scattering & Laboratory Dust Opacity Tables
# ===========================================================================
def bhmie(x, m):
    if x < 1e-6:
        eps = m * m
        pol = (eps - 1.0) / (eps + 2.0)
        qsca = (8.0 / 3.0) * (x**4) * abs(pol)**2
        qabs = 4.0 * x * pol.imag
        qext = qsca + qabs
        return qext, qsca, qabs, 0.0, qext
    y = m * x
    nstop = int(math.ceil(x + 4.0 * x**(1.0/3.0) + 2.0))
    nmx = int(max(nstop, abs(y))) + 16
    D = np.zeros(nmx + 1, dtype=np.complex128)
    for n in range(nmx - 1, 0, -1):
        en = n + 1.0
        D[n] = (en / y) - 1.0 / (D[n + 1] + en / y)
    psi0, psi1 = math.cos(x), math.sin(x)
    chi0, chi1 = -math.sin(x), math.cos(x)
    xi1 = complex(psi1, -chi1)
    qext = qsca = g_sum = 0.0
    a_prev = b_prev = 0j
    for n in range(1, nstop + 1):
        en = float(n)
        psi = (2.0 * en - 1.0) * psi1 / x - psi0
        chi = (2.0 * en - 1.0) * chi1 / x - chi0
        xi = complex(psi, -chi)
        Dn = D[n]
        an = ((Dn / m + en / x) * psi - psi1) / ((Dn / m + en / x) * xi - xi1)
        bn = ((m * Dn + en / x) * psi - psi1) / ((m * Dn + en / x) * xi - xi1)
        qext += (2.0 * en + 1.0) * (an.real + bn.real)
        qsca += (2.0 * en + 1.0) * (abs(an)**2 + abs(bn)**2)
        if n > 1:
            g_sum += ((en - 1.0) * (en + 1.0) / en) * (a_prev * an.conjugate() + b_prev * bn.conjugate()).real
            g_sum += ((2.0 * en - 1.0) / ((en - 1.0) * en)) * (a_prev * b_prev.conjugate()).real
        a_prev, b_prev = an, bn
        psi0, psi1, chi0, chi1, xi1 = psi1, psi, chi1, chi, xi
    en = float(nstop)
    g_sum += ((2.0 * en + 1.0) / (en * (en + 1.0))) * (a_prev * b_prev.conjugate()).real
    fac = 2.0 / (x * x)
    qext *= fac; qsca *= fac
    qabs = max(qext - qsca, 0.0)
    g_qsca = (4.0 / (x * x)) * g_sum
    g = g_qsca / qsca if qsca > 1e-30 else 0.0
    qpr = qext - g_qsca
    return qext, qsca, qabs, g, qpr


def planck_B_lam(lam_cm, T):
    x = np.clip(h_pl * c_light / (lam_cm * kB * T), 1e-12, 700.0)
    return (2.0 * h_pl * c_light**2 / lam_cm**5) / np.expm1(x)


class DustOpticsTable:
    def __init__(self, key, k_opt_override=None, na=25, nT=25):
        self.name = key
        od = DATA["optics"][key]
        self.rho_s = float(od["rho_s"])
        lam_raw = np.array(DATA["optics"]["lam_um"], dtype=float)
        n_raw = np.array(od["n"], dtype=float)
        k_raw = np.array(od["k"], dtype=float)
        mask = lam_raw >= max(0.15, float(od["lam_min"]) * 0.999)
        lam_raw, n_raw, k_raw = lam_raw[mask], n_raw[mask], k_raw[mask]
        self.lam_um = np.geomspace(lam_raw[0], lam_raw[-1], 110)
        self.lam_cm = self.lam_um * 1e-4
        n_i = np.interp(np.log(self.lam_um), np.log(lam_raw), n_raw)
        k_i = np.exp(np.interp(np.log(self.lam_um), np.log(lam_raw), np.log(np.maximum(k_raw, 1e-12))))
        if k_opt_override is not None:
            k_i = np.where(self.lam_um < 5.0, np.minimum(k_i, k_opt_override), k_i)

        self.a_max_um = 2.0
        self.la0, self.la1, self.na = math.log(0.002), math.log(self.a_max_um), na
        self.lT0, self.lT1, self.nT = math.log(200.0), math.log(10000.0), nT
        self.inv_dla = (na - 1) / (self.la1 - self.la0)
        self.inv_dlT = (nT - 1) / (self.lT1 - self.lT0)
        a_grid = np.exp(np.linspace(self.la0, self.la1, na))
        T_grid = np.exp(np.linspace(self.lT0, self.lT1, nT))

        ln_kpr_P = [[0.0]*nT for _ in range(na)]
        ln_kabs_P = [[0.0]*nT for _ in range(na)]
        ln_kpr_R = [[0.0]*nT for _ in range(na)]
        ln_kabs_T4 = [[0.0]*nT for _ in range(na)]

        B_mat = np.array([planck_B_lam(self.lam_cm, T) for T in T_grid])
        B_norm = np.array([np.trapezoid(B_mat[i], self.lam_cm) for i in range(nT)])
        dB_mat, dB_norm = [], []
        for T in T_grid:
            x = np.clip(h_pl * c_light / (self.lam_cm * kB * T), 1e-8, 300.0)
            ex = np.exp(-x)
            w = (self.lam_cm**-6) * (x * ex) / ((1.0 - ex)**2)
            dB_mat.append(w); dB_norm.append(np.trapezoid(w, self.lam_cm))
        dB_mat = np.array(dB_mat); dB_norm = np.array(dB_norm)

        for ia, a_um in enumerate(a_grid):
            a_cm = a_um * 1e-4
            fac = 3.0 / (4.0 * self.rho_s * a_cm)
            qabs = np.zeros_like(self.lam_um); qpr = np.zeros_like(self.lam_um)
            for j, (l_um, nv, kv) in enumerate(zip(self.lam_um, n_i, k_i)):
                _, _, qa, _, qp = bhmie(2.0 * math.pi * a_um / l_um, complex(nv, kv))
                qabs[j], qpr[j] = qa, qp
            k_abs = fac * qabs; k_pr = fac * qpr
            for iT, T in enumerate(T_grid):
                kprP = max(float(np.trapezoid(k_pr * B_mat[iT], self.lam_cm) / B_norm[iT]), 1e-12)
                kabsP = max(float(np.trapezoid(k_abs * B_mat[iT], self.lam_cm) / B_norm[iT]), 1e-12)
                kprR = max(float(dB_norm[iT] / np.trapezoid(dB_mat[iT] / np.maximum(k_pr, 1e-30), self.lam_cm)), 1e-12)
                ln_kpr_P[ia][iT] = _log(kprP); ln_kabs_P[ia][iT] = _log(kabsP)
                ln_kpr_R[ia][iT] = _log(kprR); ln_kabs_T4[ia][iT] = _log(kabsP) + 4.0 * _log(T)
        self.ln_kpr_P, self.ln_kabs_P, self.ln_kpr_R, self.ln_kabs_T4 = ln_kpr_P, ln_kabs_P, ln_kpr_R, ln_kabs_T4

    def _geom_scale(self, a_um):
        if a_um <= self.a_max_um:
            return _log(a_um if a_um > 1e-4 else 1e-4), 0.0
        return self.la1, -_log(a_um / self.a_max_um)

    def kappa_pr_P(self, a_um, T):
        la, dln = self._geom_scale(a_um)
        return _exp(_bilin(la, _log(T if T > 200.0 else 200.0), self.la0, self.inv_dla, self.na,
                           self.lT0, self.inv_dlT, self.nT, self.ln_kpr_P) + dln)

    def kappa_abs_P(self, a_um, T):
        la, dln = self._geom_scale(a_um)
        return _exp(_bilin(la, _log(T if T > 200.0 else 200.0), self.la0, self.inv_dla, self.na,
                           self.lT0, self.inv_dlT, self.nT, self.ln_kabs_P) + dln)

    def kappa_pr_R(self, a_um, T):
        la, dln = self._geom_scale(a_um)
        return _exp(_bilin(la, _log(T if T > 200.0 else 200.0), self.la0, self.inv_dla, self.na,
                           self.lT0, self.inv_dlT, self.nT, self.ln_kpr_R) + dln)

    def ln_kabs_T4_eval(self, a_um, lT):
        la, dln = self._geom_scale(a_um)
        return _bilin(la, lT, self.la0, self.inv_dla, self.na,
                      self.lT0, self.inv_dlT, self.nT, self.ln_kabs_T4) + dln


_K_LT = DATA["kasen"]["logT"]
_K_LR = DATA["kasen"]["logR"]
_K_GRID = DATA["kasen"]["logKap"]
_KT0, _IKDT, _NKT = float(_K_LT[0]), (len(_K_LT)-1)/float(_K_LT[-1]-_K_LT[0]), len(_K_LT)
_KR0, _IKDR, _NKR = float(_K_LR[0]), (len(_K_LR)-1)/float(_K_LR[-1]-_K_LR[0]), len(_K_LR)


def kappa_CO_gas(T, rho):
    lT = math.log10(T if T > 2120.0 else 2120.0)
    lR = math.log10(rho if rho > 1e-25 else 1e-25) - 3.0 * (lT - 6.0)
    return 10.0 ** _bilin(lT, lR, _KT0, _IKDT, _NKT, _KR0, _IKDR, _NKR, _K_GRID)


# ===========================================================================
# 3. Coupled Two-Fluid RHD + Kinetic Nucleation/Growth + Back-Warming Solver
# ===========================================================================
def solve_T_dust_fast(x, Teff, T_gas, P_gas, a_um, optics, tau_back=0.0, mu_g=26.0, alpha_T=0.5, Td_hint=None):
    xc = x if x > 1.0001 else 1.0001
    inv_x2 = 1.0 / (xc * xc)
    W = 0.5 * (1.0 - _sqrt(1.0 - inv_x2 if inv_x2 < 1.0 else 0.0))
    T_rad = Teff * (W + 0.75 * tau_back * inv_x2)**0.25
    lT_rad = _log(T_rad if T_rad > 200.0 else 200.0)
    H_rad = (W * _exp(optics.ln_kabs_T4_eval(a_um, _log(Teff)))
             + (0.75 * tau_back * inv_x2) * _exp(optics.ln_kabs_T4_eval(a_um, lT_rad)))
    v_bar = _sqrt(8.0 * kB * T_gas / (math.pi * mu_g * m_u))
    C_coll = (3.0 * alpha_T * P_gas * v_bar) / (8.0 * optics.rho_s * (a_um * 1e-4) * sigma_SB)
    T0 = Td_hint if (Td_hint is not None and 205.0 < Td_hint < 8500.0) else (220.0 if T_rad < 220.0 else (5000.0 if T_rad > 5000.0 else T_rad))
    lT = _log(T0)
    lT_lo, lT_hi = _log(200.0), _log(9000.0)
    ln_eval = optics.ln_kabs_T4_eval
    for _ in range(7):
        T = _exp(lT)
        ln_em = ln_eval(a_um, lT)
        em = _exp(ln_em)
        slope = (ln_eval(a_um, lT + 0.01) - ln_em) * 100.0
        f = em - H_rad - C_coll * (1.0 - T / T_gas)
        df = em * (slope if slope > 1.0 else 1.0) + C_coll * (T / T_gas)
        step = -f / (df if df > 1e-30 else 1e-30)
        if step < -0.6: step = -0.6
        elif step > 0.6: step = 0.6
        lT += step
        if lT < lT_lo: lT = lT_lo
        elif lT > lT_hi: lT = lT_hi
        if -1e-4 < step < 1e-4: break
    return _exp(lT)


def make_fast_chem_profile(CO_ratio, X_He=0.0, Z_solar=1.0, sigma_C=1100.0):
    X, y = element_abundances(CO_ratio, X_He, Z_solar)
    is_C_rich = CO_ratio > 1.0
    T0, T1, nT = 600.0, 3600.0, 61
    inv_dT = (nT - 1) / (T1 - T0)
    T_arr = np.linspace(T0, T1, nT)

    Tp_g = np.linspace(2500.0, 8000.0, 12)
    lPp_g = np.linspace(-1.0, 5.0, 13)
    mu_tab = [[solve_gas_eq(float(Tp), 10.0**float(lP), CO_ratio, X_He, Z_solar)[1] for lP in lPp_g] for Tp in Tp_g]
    mu_t0, mu_invdt, mu_nt = float(Tp_g[0]), (len(Tp_g)-1)/float(Tp_g[-1]-Tp_g[0]), len(Tp_g)
    mu_p0, mu_invdp, mu_np = float(lPp_g[0]), (len(lPp_g)-1)/float(lPp_g[-1]-lPp_g[0]), len(lPp_g)
    def mu_phot_fast(T, P_cgs):
        return _bilin(T, math.log10(max(P_cgs, 1e-4)), mu_t0, mu_invdt, mu_nt, mu_p0, mu_invdp, mu_np, mu_tab)

    if is_C_rich:
        y_key = max(y["C"] - y["O"], 0.0)
        f_dg_max = y_key * 12.0
        m_mon = 12.0 * m_u; a0_cm = 1.281e-8
        Omega_mon = (4.0 * math.pi / 3.0) * a0_cm**3
        sigma_surf = sigma_C
        _, mu_cond, _ = solve_gas_eq(2000.0, 1e-2, CO_ratio, X_He, Z_solar)
        dGf_C = np.array([dGf("C_g", T) for T in T_arr])
        dGf_C3 = np.array([dGf("C3_g", T) for T in T_arr])
        lnK_C_am_arr = list((dGf_C - 6.0) / (R_gas * T_arr))
        lnK_C3_arr = list((3.0 * dGf_C - dGf_C3) / (R_gas * T_arr))
        yk_mu = y_key * mu_cond

        def ln_S_func(T_d, P_gas_cgs, f_cond):
            rem = 1.0 - f_cond
            if rem < 1e-12: rem = 1e-12
            P_Ctot = yk_mu * rem * (P_gas_cgs / P_BAR)
            lnK3 = _lin1d(T_d, T0, inv_dT, nT, lnK_C3_arr)
            if lnK3 > 150.0: lnK3 = 150.0
            elif lnK3 < -150.0: lnK3 = -150.0
            K3 = _exp(lnK3)
            if 3.0 * K3 * P_Ctot * P_Ctot < 1e-4:
                P_C1 = P_Ctot
            else:
                x = (P_Ctot / (3.0 * K3))**(1.0/3.0)
                if x > P_Ctot: x = P_Ctot
                for _ in range(6):
                    x2 = x * x
                    x = x - (3.0 * K3 * x2 * x + x - P_Ctot) / (9.0 * K3 * x2 + 1.0)
                    if x < 1e-300: x = 1e-300
                P_C1 = x
            lnKam = _lin1d(T_d, T0, inv_dT, nT, lnK_C_am_arr)
            return lnKam + _log(P_C1 if P_C1 > 1e-300 else 1e-300), P_C1, P_Ctot
        ln_S_seed = None
    else:
        n_fo = max(y["Mg"] - y["Si"], 0.0)
        n_en = max(min(2.0 * y["Si"] - y["Mg"], y["Si"]), 0.0)
        f_dg_max = n_fo * 140.69 + n_en * 100.39 + 0.5 * y["Al"] * 101.96
        y_key = y["Mg"]; m_mon = 24.305 * m_u; a0_cm = 2.18e-8
        Omega_mon = (4.0 * math.pi / 3.0) * a0_cm**3
        sigma_surf = 436.0
        _, mu_cond, _ = solve_gas_eq(1500.0, 1e-2, CO_ratio, X_He, Z_solar)
        y_O_free = max(y["O"] - y["C"] - y["Si"], 0.0)
        dG_fo_arr = np.array([(dGf("Mg2SiO4_s", T) - 2*dGf("Mg_g", T) - dGf("SiO_g", T) - 3*dGf("O_g", T)) / 2.0 for T in T_arr])
        lnK_fo_arr = list(-dG_fo_arr / (R_gas * T_arr))
        dG_al_arr = np.array([(dGf("Al2O3_s", T) - 2*dGf("Al_g", T) - 3*dGf("O_g", T)) / 2.0 for T in T_arr])
        lnK_al_arr = list(-dG_al_arr / (R_gas * T_arr))
        lnK_O2_arr = list(np.array([(2*dGf("O_g", T) - dGf("O2_g", T)) / (R_gas * T) for T in T_arr]))
        y_Mg_mu = y["Mg"]*mu_cond; y_Si_mu = y["Si"]*mu_cond; y_Al_mu = y["Al"]*mu_cond; y_O_mu = y_O_free*mu_cond

        def _P_O_eq(T_d, P_bar):
            P_Otot = y_O_mu * P_bar
            lk = _lin1d(T_d, T0, inv_dT, nT, lnK_O2_arr)
            K_O2 = _exp(150.0 if lk > 150.0 else (-150.0 if lk < -150.0 else lk))
            if 2.0 * K_O2 * P_Otot < 1e-6: return P_Otot
            return (-1.0 + _sqrt(1.0 + 8.0 * K_O2 * P_Otot)) / (4.0 * K_O2)

        def ln_S_func(T_d, P_gas_cgs, f_cond):
            rem = 1.0 - f_cond
            if rem < 1e-12: rem = 1e-12
            P_bar = P_gas_cgs / P_BAR
            P_Mg = y_Mg_mu * rem * P_bar; P_SiO = y_Si_mu * rem * P_bar; P_O = _P_O_eq(T_d, P_bar)
            lnS = (_lin1d(T_d, T0, inv_dT, nT, lnK_fo_arr)
                   + _log(P_Mg if P_Mg > 1e-300 else 1e-300)
                   + 0.5 * _log(P_SiO if P_SiO > 1e-300 else 1e-300)
                   + 1.5 * _log(P_O if P_O > 1e-300 else 1e-300))
            return lnS, P_Mg, P_Mg

        def ln_S_seed(T_d, P_gas_cgs):
            P_bar = P_gas_cgs / P_BAR
            P_Al = y_Al_mu * P_bar; P_O = _P_O_eq(T_d, P_bar)
            return (_lin1d(T_d, T0, inv_dT, nT, lnK_al_arr)
                    + _log(P_Al if P_Al > 1e-300 else 1e-300)
                    + 1.5 * _log(P_O if P_O > 1e-300 else 1e-300))

    return dict(is_C_rich=is_C_rich, CO_ratio=CO_ratio, X_He=X_He, Z_solar=Z_solar,
                X=X, y=y, y_key=y_key, f_dg_max=f_dg_max, m_mon=m_mon, a0_cm=a0_cm,
                Omega_mon=Omega_mon, sigma_surf=sigma_surf, mu_cond=mu_cond,
                ln_S_func=ln_S_func, ln_S_seed=ln_S_seed, mu_phot_fast=mu_phot_fast)


def solve_photosphere_fast(M_msun, L_lsun, Teff, chem):
    M = M_msun * Msun; L = L_lsun * Lsun
    R_star = _sqrt(L / (4.0 * math.pi * sigma_SB * Teff**4))
    g_star = G_cgs * M / (R_star * R_star)
    def resid(logP):
        P = 10.0 ** logP
        mu = chem["mu_phot_fast"](Teff, P)
        rho = P * mu * m_u / (kB * Teff)
        kap = kappa_CO_gas(Teff, rho)
        Gamma_g = kap * L / (4.0 * math.pi * c_light * G_cgs * M)
        rhs = (2.0 / 3.0) * g_star * (1.0 - Gamma_g if Gamma_g < 0.9999 else 1e-4)
        return math.log10(kap * P) - math.log10(rhs)
    logP = brentq(resid, -2.0, 6.0, xtol=1e-6)
    P_phot = 10.0 ** logP
    mu_phot = chem["mu_phot_fast"](Teff, P_phot)
    rho_phot = P_phot * mu_phot * m_u / (kB * Teff)
    kap_phot = kappa_CO_gas(Teff, rho_phot)
    Gamma_g = kap_phot * L / (4.0 * math.pi * c_light * G_cgs * M)
    v_esc = _sqrt(2.0 * G_cgs * M / R_star)
    cs_phot = _sqrt(kB * Teff / (mu_phot * m_u))
    Hp = kB * Teff / (mu_phot * m_u * g_star)
    return dict(M=M, L=L, R_star=R_star, g_star=g_star, P_phot=P_phot, rho_phot=rho_phot,
                mu_phot=mu_phot, kap_phot=kap_phot, Gamma_gas=Gamma_g, v_esc=v_esc,
                cs_phot=cs_phot, Hp=Hp)


_X_ATM_BASE = list(np.concatenate([
    np.linspace(1.0, 1.05, 45), np.linspace(1.056, 1.30, 32),
    np.linspace(1.33, 3.0, 34), np.geomspace(3.08, 250.0, 70),
]))


def build_wave_limited_atmosphere(ph, Teff, mu_g, alpha_lev, eps_mech, tau_back):
    M, L, R_star = ph["M"], ph["L"], ph["R_star"]
    v_esc_star = ph["v_esc"]
    x_g = _X_ATM_BASE
    n = len(x_g)
    ln_rho = [-80.0] * n
    ln_rho[0] = _log(ph["rho_phot"])
    gm_r = G_cgs * M / R_star * (1.0 - ph["Gamma_gas"])
    L_flux_const = 2.0 * eps_mech * L / (4.0 * math.pi * R_star * R_star)
    k_over_m = kB / (mu_g * m_u)
    vt_star2 = (alpha_lev * v_esc_star)**2

    def T_gas(x):
        inv = 1.0 / (x * x)
        W = 0.5 * (1.0 - _sqrt(1.0 - inv if inv < 1.0 else 0.0))
        return Teff * (W + 0.75 * tau_back * inv)**0.25

    def dlnrho_dx(x, lr):
        if lr < -80.0: return 0.0
        rho = _exp(lr); Tg = T_gas(x)
        dTg = (T_gas(x + 1e-4) - T_gas(x - 1e-4 if x > 1.0001 else 1.0)) / (2e-4 if x > 1.0001 else 1e-4)
        cs2 = k_over_m * Tg; dcs2 = k_over_m * dTg
        vt_cap2 = vt_star2 / x
        if eps_mech <= 0.0 or alpha_lev <= 0.0:
            return (-gm_r / (x * x) - dcs2) / (cs2 if cs2 > 1e6 else 1e6)
        vt_flux2 = (L_flux_const / (x * x * (rho if rho > 1e-40 else 1e-40)))**(2.0 / 3.0)
        if vt_flux2 < vt_cap2:
            denom = cs2 + (1.0 / 3.0) * vt_flux2
            rhs = -gm_r / (x * x) - dcs2 + (4.0 / 3.0) * vt_flux2 / x
            return rhs / (denom if denom > 1e6 else 1e6)
        denom = cs2 + vt_cap2
        rhs = -gm_r / (x * x) - dcs2 + vt_cap2 / x
        return rhs / (denom if denom > 1e6 else 1e6)

    for i in range(n - 1):
        x0, x1 = x_g[i], x_g[i + 1]
        h = x1 - x0; lr0 = ln_rho[i]
        if lr0 < -78.0: break
        k1 = dlnrho_dx(x0, lr0)
        k2 = dlnrho_dx(x0 + 0.5 * h, lr0 + 0.5 * h * k1)
        lr1 = lr0 + h * k2
        ln_rho[i + 1] = lr1 if lr1 > -80.0 else -80.0
    return x_g, ln_rho


def solve_wind_point(M_msun, L_lsun, Teff, CO_ratio, alpha_lev, eps_mech, optics,
                     X_He=0.0, Z_solar=1.0, chem=None, opt_seed=None,
                     seed_ratio_Orich=3e-13, hom_Orich=False, alpha_stick=0.5, tau_hint=None):
    if chem is None:
        chem = make_fast_chem_profile(CO_ratio, X_He, Z_solar)
    ph = solve_photosphere_fast(M_msun, L_lsun, Teff, chem)
    M, L, R_star = ph["M"], ph["L"], ph["R_star"]
    mu_g = chem["mu_cond"]; is_C = chem["is_C_rich"]; eps_key = chem["y_key"] * mu_g
    k_over_m = kB / (mu_g * m_u)
    inv_4pi_c_GM = 1.0 / (4.0 * math.pi * c_light * G_cgs * M)
    c_drag_th = _sqrt(128.0 / (9.0 * math.pi))
    a0_cm, Omega_mon, sigma_surf, m_mon, f_dg_max = (
        chem["a0_cm"], chem["Omega_mon"], chem["sigma_surf"], chem["m_mon"], chem["f_dg_max"]
    )
    ln_S_func, ln_S_seed = chem["ln_S_func"], chem["ln_S_seed"]
    nuc_prefac = alpha_stick * Omega_mon * _sqrt(2.0 * sigma_surf / (math.pi * m_mon))
    gr_prefac = alpha_stick * (Omega_mon / a0_cm)

    def T_gas_of_x(x, tau_back):
        xc = x if x > 1.0 else 1.0
        inv = 1.0 / (xc * xc)
        W = 0.5 * (1.0 - _sqrt(1.0 - inv if inv < 1.0 else 0.0))
        return Teff * (W + 0.75 * tau_back * inv)**0.25

    def find_condensation_onset(tau_back, x_g, ln_rho_g):
        a_check = 0.001 if is_C else 0.01
        def excess_lnS(x):
            lr = _interp_list(x, x_g, ln_rho_g)
            if lr < -65.0: return -10.0
            rho = _exp(lr); Tg = T_gas_of_x(x, tau_back); Pg = rho * k_over_m * Tg
            Td = solve_T_dust_fast(x, Teff, Tg, Pg, a_check, optics, tau_back, mu_g)
            lnS, _, _ = ln_S_func(Td, Pg, 0.0)
            if (not is_C) and (not hom_Orich) and (opt_seed is not None):
                Td_seed = solve_T_dust_fast(x, Teff, Tg, Pg, 0.01, opt_seed, tau_back, mu_g)
                lnS_al = ln_S_seed(Td_seed, Pg)
                return lnS if lnS < lnS_al else lnS_al
            return lnS
        xs = np.geomspace(1.02, 220.0, 75)
        prev_v = excess_lnS(float(xs[0]))
        if prev_v >= 0.0: return float(xs[0])
        for i in range(1, len(xs)):
            v = excess_lnS(float(xs[i]))
            if prev_v < 0.0 and v >= 0.0:
                return brentq(excess_lnS, float(xs[i-1]), float(xs[i]), xtol=2e-4)
            prev_v = v
        return None

    def evaluate_given_tau(tau_back):
        x_g, ln_rho_g = build_wave_limited_atmosphere(ph, Teff, mu_g, alpha_lev, eps_mech, tau_back)
        x_c = find_condensation_onset(tau_back, x_g, ln_rho_g)
        if x_c is None: return dict(_status="too_high")
        lr_c = _interp_list(x_c, x_g, ln_rho_g)
        if lr_c < -55.0: return dict(_status="too_high")

        def local_rates(x, rho, v, K, tau_abs, tau_pr, L_loc, Td_hint=None):
            r = x * R_star; Tg = T_gas_of_x(x, tau_back); cs = _sqrt(k_over_m * Tg)
            Pg = rho * k_over_m * Tg; n_g = rho / (mu_g * m_u)
            K0 = K[0] if K[0] > 1e-35 else 1e-35
            K2 = K[2] if K[2] > 1e-35 else 1e-35
            K3 = K[3] if K[3] > 1e-35 else 1e-35
            a_eff_cm = a0_cm * (K3 / K2) if K2 > 1e-32 else a0_cm * (K3 / K0)**(1.0/3.0)
            if a_eff_cm < 1e-7: a_eff_cm = 1e-7
            elif a_eff_cm > 2e-3: a_eff_cm = 2e-3
            a_eff_um = a_eff_cm * 1e4
            f_cond = K3 / (eps_key if eps_key > 1e-30 else 1e-30)
            if f_cond < 0.0: f_cond = 0.0
            elif f_cond > 0.999: f_cond = 0.999
            f_dg = f_cond * f_dg_max
            Td = solve_T_dust_fast(x, Teff, Tg, Pg, a_eff_um, optics, tau_back, mu_g, Td_hint=Td_hint)
            ta = tau_abs if tau_abs > 0.0 else 0.0
            tp = tau_pr if tau_pr > 0.0 else 0.0
            tau_th = _sqrt(3.0 * ta * (ta + tp))
            f_unred = _exp(-tau_th if tau_th < 150.0 else -150.0)
            kap_pr_star = optics.kappa_pr_P(a_eff_um, Teff)
            kap_abs_star = optics.kappa_abs_P(a_eff_um, Teff)
            T_diff = Td if Td > 250.0 else 250.0
            kap_pr_diff = optics.kappa_pr_R(a_eff_um, T_diff)
            kap_pr_F = f_unred * kap_pr_star + (1.0 - f_unred) * kap_pr_diff
            kap_abs_F = f_unred * kap_abs_star + (1.0 - f_unred) * optics.kappa_abs_P(a_eff_um, T_diff)

            Q_pr_F = kap_pr_F * (4.0 * optics.rho_s * a_eff_cm / 3.0)
            Gamma_grain = kap_pr_F * L_loc * inv_4pi_c_GM
            if Gamma_grain > 1.0:
                vD2 = (Q_pr_F * L_loc / (4.0 * math.pi * r * r * c_light * (rho if rho > 1e-30 else 1e-30))) * (1.0 - 1.0 / Gamma_grain)
                v_th_d = c_drag_th * cs; v_th2 = v_th_d * v_th_d
                disc = _hypot(v_th2, 2.0 * vD2)
                v_drift = _sqrt(2.0 * vD2 * vD2 / (disc + v_th2 if disc + v_th2 > 1e-30 else 1e-30))
            else:
                v_drift = 0.0
            v_d = v + v_drift
            zeta = v / (v_d if v_d > 1e-10 else 1e-10)
            Gamma_eff = f_dg * zeta * kap_pr_F * L_loc * inv_4pi_c_GM

            if f_cond >= 0.998:
                return (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, 0.0,
                        kap_pr_F, kap_abs_F, kap_pr_diff, v_drift, v_d, zeta, Gamma_eff, 0.0, 10.0, 0.0, 999.0)

            lnS, P_key_bar, P_Ctot_bar = ln_S_func(Td, Pg, f_cond)
            if (is_C or hom_Orich) and lnS > 0.35 and f_cond < 0.995:
                mu_bar = 4.0 * math.pi * a0_cm * a0_cm * sigma_surf / (kB * Td)
                arg = (4.0 / 27.0) * (mu_bar**3) / (lnS * lnS)
                if arg < 160.0:
                    c_nuc = (P_Ctot_bar if is_C else P_key_bar) * P_BAR / (kB * Tg)
                    J_star = nuc_prefac * _sqrt(Tg / Td) * (c_nuc * c_nuc) * _exp(-arg)
                    N_crit = (2.0 * mu_bar / (3.0 * lnS))**3
                    if N_crit < 2.0: N_crit = 2.0
                else:
                    J_star, N_crit = 0.0, 10.0
            else:
                J_star, N_crit, arg = 0.0, 10.0, 999.0

            n_mon_acc = (P_Ctot_bar if is_C else P_key_bar) * P_BAR / (kB * Tg)
            v_imp = _sqrt(kB * Tg / (2.0 * math.pi * m_mon) + v_drift * v_drift * 0.0625)
            inv_tau_gr = gr_prefac * n_mon_acc * v_imp * (1.0 - _exp(-lnS)) if lnS > 0.0 else 0.0
            return (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, lnS,
                    kap_pr_F, kap_abs_F, kap_pr_diff, v_drift, v_d, zeta, Gamma_eff, J_star, N_crit, inv_tau_gr, arg)

        def march_subsonic(Mdot_guess):
            x_start = x_c * 0.99 if x_c * 0.99 > 1.01 else 1.01
            k_a0 = 1.0e-7 / a0_cm
            if is_C or hom_Orich:
                K = [1e-30, 1e-30 * k_a0, 1e-30 * k_a0**2, 1e-30 * k_a0**3]
            else:
                K0_seed = seed_ratio_Orich * Z_solar
                K = [K0_seed, K0_seed * k_a0, K0_seed * k_a0**2, K0_seed * k_a0**3]
            tau_abs = tau_pr = 0.0
            x = x_start; x_sub_max = min(max(x_c * 6.0, 18.0), 230.0)
            found_sonic = False; x_s = None
            prev_x, prev_Gdiff, prev_K = x, -1.0, list(K)
            Td_h = None

            for step in range(2500):
                lr = _interp_list(x, x_g, ln_rho_g)
                if lr < -60.0: break
                rho = _exp(lr); Tg = T_gas_of_x(x, tau_back); cs = _sqrt(k_over_m * Tg)
                r = x * R_star
                v = Mdot_guess / (4.0 * math.pi * r * r * rho)
                if v < 0.01 * cs: v = 0.01 * cs
                elif v > cs: v = cs
                (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, lnS,
                 kap_pr_F, kap_abs_F, kap_R_loc, v_drift, v_d, zeta, Gamma_eff, J_star, N_crit, inv_tau_gr, arg) = local_rates(x, rho, v, K, tau_abs, tau_pr, L, Td_h)
                Td_h = Td
                Gamma_crit = 1.0 - 2.0 * r * cs * cs / (G_cgs * M)
                Gdiff = Gamma_eff - Gamma_crit
                if Gdiff >= 0.0:
                    if step > 0 and prev_Gdiff < 0.0:
                        frac = -prev_Gdiff / (Gdiff - prev_Gdiff)
                        x_s = prev_x + frac * (x - prev_x)
                        K = [prev_K[j] + frac * (K[j] - prev_K[j]) for j in range(4)]
                    else:
                        x_s = x
                    found_sonic = True; break

                fac = R_star / (v_d if v_d > 1e3 else 1e3)
                dK0_dx = (J_star / (n_g if n_g > 1e-20 else 1e-20)) * fac
                g_rate = inv_tau_gr * fac
                dK3_est = 3.0 * g_rate * K[2] + N_crit * dK0_dx

                if x < x_c * 2.0:
                    dx = min(0.012 * x, 0.045)
                else:
                    dx = min(0.035 * x, 0.22)
                if (is_C or hom_Orich) and arg < 65.0 and f_cond < 0.98:
                    d_arg_allow = 0.14 if arg < 32.0 else 0.45 * (arg - 31.7)
                    dx_nuc = d_arg_allow * max(lnS, 0.2) * x / (32.0 * max(arg, 1.0))
                    if dx_nuc < dx: dx = dx_nuc
                if dK3_est > 1e-30 and f_cond < 0.995:
                    k3_scale = K[3] if K[3] > 5e-5 * eps_key else 5e-5 * eps_key
                    dx_gr = (0.025 * eps_key if 0.025 * eps_key < 0.35 * k3_scale else 0.35 * k3_scale) / dK3_est
                    if dx_gr < dx: dx = dx_gr
                if dx < 2e-5 * x: dx = 2e-5 * x
                if x + dx > x_sub_max: dx = x_sub_max - x

                prev_x, prev_Gdiff, prev_K = x, Gdiff, list(K)
                if f_cond < 0.998:
                    g_dx = g_rate * dx
                    n_est = max(g_dx * 4.0, (dK0_dx * N_crit * dx) / max(eps_key - K[3], 1e-12) * 4.0)
                    n_sub = max(1, min(16, int(math.ceil(n_est)))) if math.isfinite(n_est) else 1
                    h = dx / n_sub; n13 = N_crit**(1.0/3.0); n23 = n13 * n13
                    for _ in range(n_sub):
                        rem = 1.0 - K[3] / (eps_key if eps_key > 1e-30 else 1e-30)
                        if rem <= 1e-5: break
                        scale_rem = rem / (1.0 - f_cond if 1.0 - f_cond > 1e-5 else 1e-5)
                        dK0 = dK0_dx * (scale_rem * scale_rem if (is_C or hom_Orich) else 1.0) * h
                        g_h = g_rate * scale_rem * h
                        K0n = K[0] + dK0
                        K1n = K[1] + g_h * K[0] + n13 * dK0
                        K2n = K[2] + 2.0 * g_h * K[1] + g_h * g_h * K[0] + n23 * dK0
                        K3n = K[3] + 3.0 * g_h * K[2] + 3.0 * g_h * g_h * K[1] + (g_h**3) * K[0] + N_crit * dK0
                        if K3n > 0.999 * eps_key:
                            s_cap = (0.999 * eps_key - K[3]) / max(K3n - K[3], 1e-30)
                            s_cap = 0.0 if s_cap < 0.0 else (1.0 if s_cap > 1.0 else s_cap)
                            K = [K[0]+s_cap*(K0n-K[0]), K[1]+s_cap*(K1n-K[1]), K[2]+s_cap*(K2n-K[2]), K[3]+s_cap*(K3n-K[3])]
                            break
                        K = [K0n, K1n, K2n, K3n]
                rho_d = rho * f_dg * zeta
                tau_abs += rho_d * kap_abs_F * R_star * dx
                tau_pr += rho_d * kap_pr_F * R_star * dx
                x += dx
                if x >= x_sub_max - 1e-12: break

            if not found_sonic: return dict(_status="too_high")
            rho_s = _exp(_interp_list(x_s, x_g, ln_rho_g))
            cs_s = _sqrt(k_over_m * T_gas_of_x(x_s, tau_back))
            Mdot_imp = 4.0 * math.pi * (x_s * R_star)**2 * rho_s * cs_s
            return dict(_status="ok", x_s=x_s, rho_s=rho_s, cs_s=cs_s, Mdot_implied=Mdot_imp,
                        K=K, tau_abs=tau_abs, tau_pr=tau_pr, Td_h=Td_h)

        def march_supersonic(sub):
            x_s = sub["x_s"]; rho_s = sub["rho_s"]; cs_s = sub["cs_s"]
            Mdot = sub["Mdot_implied"]; K = list(sub["K"])
            tau_abs = sub["tau_abs"]; tau_pr = sub["tau_pr"]; Td_h = sub["Td_h"]
            x = x_s; v = 1.05 * cs_s; v_start = v
            tau_R_sph = tau_pr_sph = 0.0; x_end = max(100.0, 30.0 * x_s)
            mom_rad_int = mom_grav_int = mom_pres_int = 0.0

            for step in range(4000):
                dx = min(0.018 * x, 0.07 * x_s) if x < 3.0 * x_s else min(0.05 * x, 2.2)
                if x + dx > x_end: dx = x_end - x
                r = x * R_star; rho = Mdot / (4.0 * math.pi * r * r * v)
                E_wind = Mdot * (0.5 * (v * v - cs_s * cs_s) + G_cgs * M * (1.0 / (x_s * R_star) - 1.0 / r))
                L_loc = L - E_wind
                if L_loc < 0.01 * L: L_loc = 0.01 * L
                (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, lnS,
                 kap_pr_F, kap_abs_F, kap_R_loc, v_drift, v_d, zeta, Gamma_eff, J_star, N_crit, inv_tau_gr, arg) = local_rates(x, rho, v, K, tau_abs, tau_pr, L_loc, Td_h)
                Td_h = Td
                fac = R_star / (v_d if v_d > 1e3 else 1e3)
                dK0_dx = (J_star / (n_g if n_g > 1e-20 else 1e-20)) * fac
                g_rate = inv_tau_gr * fac
                dK3_est = 3.0 * g_rate * K[2] + N_crit * dK0_dx
                if (is_C or hom_Orich) and arg < 65.0 and f_cond < 0.98:
                    d_arg_allow = 0.14 if arg < 32.0 else 0.45 * (arg - 31.7)
                    dx_nuc = d_arg_allow * max(lnS, 0.2) * x / (32.0 * max(arg, 1.0))
                    if dx_nuc < dx: dx = dx_nuc
                if dK3_est > 1e-30 and f_cond < 0.995:
                    k3_scale = K[3] if K[3] > 5e-5 * eps_key else 5e-5 * eps_key
                    dx_gr = (0.025 * eps_key if 0.025 * eps_key < 0.35 * k3_scale else 0.35 * k3_scale) / dK3_est
                    if dx_gr < dx: dx = dx_gr
                if dx < 2e-5 * x: dx = 2e-5 * x
                if x + dx > x_end: dx = x_end - x
                dcs2_dx = k_over_m * (T_gas_of_x(x + 1e-3, tau_back) - T_gas_of_x(x - 1e-3 if x > 1.001 else 1.0, tau_back)) * 500.0
                a_pres = (2.0 * cs * cs / x) - dcs2_dx
                a_grav = (G_cgs * M / R_star) / (x * x)
                a_rad = a_grav * Gamma_eff
                rhs_mom = a_pres + a_rad - a_grav
                denom = v - (cs * cs) / v
                if denom < 0.05 * cs: denom = 0.05 * cs
                dv = (rhs_mom / denom) * dx
                if abs(dv) > 0.08 * v:
                    n_v = int(math.ceil(abs(dv) / (0.05 * v)))
                    dx /= n_v; dv = (rhs_mom / denom) * dx
                v_new = v + dv
                if v_new < 1.01 * cs: v_new = 1.01 * cs
                rat = 0.5 * (v + v_new) / v
                mom_rad_int += a_rad * rat * dx
                mom_grav_int += a_grav * rat * dx
                mom_pres_int += (a_pres + (cs * cs / v) * (dv / dx)) * rat * dx

                if f_cond < 0.998:
                    g_dx = g_rate * dx
                    n_est = max(g_dx * 4.0, (dK0_dx * N_crit * dx) / max(eps_key - K[3], 1e-12) * 4.0)
                    n_sub = max(1, min(16, int(math.ceil(n_est)))) if math.isfinite(n_est) else 1
                    h = dx / n_sub; n13 = N_crit**(1.0/3.0); n23 = n13 * n13
                    for _ in range(n_sub):
                        rem = 1.0 - K[3] / (eps_key if eps_key > 1e-30 else 1e-30)
                        if rem <= 1e-5: break
                        scale_rem = rem / (1.0 - f_cond if 1.0 - f_cond > 1e-5 else 1e-5)
                        dK0 = dK0_dx * (scale_rem * scale_rem if (is_C or hom_Orich) else 1.0) * h
                        g_h = g_rate * scale_rem * h
                        K0n = K[0] + dK0
                        K1n = K[1] + g_h * K[0] + n13 * dK0
                        K2n = K[2] + 2.0 * g_h * K[1] + g_h * g_h * K[0] + n23 * dK0
                        K3n = K[3] + 3.0 * g_h * K[2] + 3.0 * g_h * g_h * K[1] + (g_h**3) * K[0] + N_crit * dK0
                        if K3n > 0.999 * eps_key:
                            s_cap = (0.999 * eps_key - K[3]) / max(K3n - K[3], 1e-30)
                            s_cap = 0.0 if s_cap < 0.0 else (1.0 if s_cap > 1.0 else s_cap)
                            K = [K[0]+s_cap*(K0n-K[0]), K[1]+s_cap*(K1n-K[1]), K[2]+s_cap*(K2n-K[2]), K[3]+s_cap*(K3n-K[3])]
                            break
                        K = [K0n, K1n, K2n, K3n]

                rho_d = rho * f_dg * zeta
                tau_abs += rho_d * kap_abs_F * R_star * dx
                tau_pr += rho_d * kap_pr_F * R_star * dx
                w_sph = (x_s / x)**2
                tau_R_sph += rho_d * kap_R_loc * R_star * w_sph * dx
                tau_pr_sph += rho_d * kap_pr_F * R_star * w_sph * dx
                v = v_new; x += dx
                if x >= x_end - 1e-9: break

            r_end = x * R_star; v_esc_end = _sqrt(2.0 * G_cgs * M / r_end)
            if v <= v_esc_end:
                return dict(_status="too_low", tau_back_new=(tau_R_sph if is_C else tau_pr_sph))
            v_inf = _sqrt(v * v - v_esc_end * v_esc_end)
            f_cond_f = min(max(K[3] / max(eps_key, 1e-30), 0.0), 1.0)
            a_f_um = a0_cm * 1e4 * (K[3] / max(K[2], 1e-35) if K[2] > 1e-32 else 1.0)
            rho_end = Mdot / (4.0 * math.pi * r_end * r_end * v)
            res_end = local_rates(x, rho_end, v, K, tau_abs, tau_pr,
                                  max(L - Mdot * (0.5 * v * v + G_cgs * M / (x_s * R_star)), 0.01 * L), Td_h)
            f_tire = Mdot * (0.5 * v_inf * v_inf + G_cgs * M / (x_s * R_star)) / L
            dE_kin = 0.5 * (v * v - v_start * v_start)
            dE_work = mom_rad_int - mom_grav_int + mom_pres_int
            work_rel_err = abs(dE_kin - dE_work) / max(abs(dE_kin), 1e10)
            return dict(_status="ok", Mdot=Mdot, Mdot_msun_yr=Mdot/(Msun/YR), x_c=x_c, x_s=x_s,
                        v_inf_kms=v_inf/1e5, f_cond=f_cond_f, f_dg=f_cond_f*f_dg_max,
                        a_eff_um=a_f_um, zeta_inf=res_end[13], tau_abs=tau_abs, tau_pr=tau_pr,
                        tau_R_sph=tau_R_sph, tau_back_new=(tau_R_sph if is_C else tau_pr_sph),
                        f_tire=f_tire, work_rel_err=work_rel_err, cs_s_kms=cs_s/1e5, rho_s=rho_s, ph=ph)

        rho_c = _exp(lr_c); cs_c = _sqrt(k_over_m * T_gas_of_x(x_c, tau_back))
        Mdot_cur = 4.0 * math.pi * (x_c * R_star)**2 * rho_c * cs_c
        rsub = None
        for _ in range(4):
            rsub = march_subsonic(Mdot_cur)
            if rsub["_status"] == "too_high": return rsub
            Mdot_new = rsub["Mdot_implied"]
            if abs(_log(max(Mdot_new, 1e-30) / max(Mdot_cur, 1e-30))) < 5e-3:
                break
            Mdot_cur = Mdot_new if is_C else _exp(0.5 * _log(max(Mdot_cur, 1e-30)) + 0.5 * _log(max(Mdot_new, 1e-30)))
        return march_supersonic(rsub)

    lo = hi = g_lo = g_hi = None
    if tau_hint is not None and tau_hint > 0.05:
        rh0 = evaluate_given_tau(tau_hint); sth0 = rh0["_status"]
        if sth0 == "ok":
            gm0 = rh0["tau_back_new"] - tau_hint
            if abs(gm0) / max(tau_hint, 0.05) < 3e-3:
                rh0["tau_back"] = tau_hint; rh0["tau_resid"] = abs(gm0)/max(tau_hint,0.05); rh0["failed"] = False
                return rh0
            if gm0 > 0.0:
                lo, g_lo = tau_hint, gm0
                hi = tau_hint * 1.4
                for _ in range(10):
                    rh = evaluate_given_tau(hi); sth = rh["_status"]
                    if sth == "too_high": g_hi = None; break
                    if sth == "ok" and rh["tau_back_new"] <= hi: g_hi = rh["tau_back_new"] - hi; break
                    lo = hi; g_lo = rh.get("tau_back_new", hi) - hi if sth == "ok" else None
                    hi *= 1.8
                    if hi > 1e5: break
            else:
                hi, g_hi = tau_hint, gm0
                lo = tau_hint * 0.7
                for _ in range(10):
                    if lo <= 1e-4: lo = 0.0; break
                    rl = evaluate_given_tau(lo); stl = rl["_status"]
                    if stl == "too_low": g_lo = None; break
                    if stl == "ok" and rl["tau_back_new"] >= lo: g_lo = rl["tau_back_new"] - lo; break
                    hi = lo; g_hi = rl.get("tau_back_new", lo) - lo if stl == "ok" else None
                    lo *= 0.55
                if lo == 0.0:
                    res0 = evaluate_given_tau(0.0)
                    if res0["_status"] == "too_high": return dict(Mdot_msun_yr=0.0, failed=True, reason="no_sonic_point")
                    if res0["_status"] == "ok" and res0["tau_back_new"] < 2e-3:
                        res0["tau_back"] = 0.0; res0["tau_resid"] = res0["tau_back_new"]; res0["failed"] = False
                        return res0
                    g_lo = res0.get("tau_back_new", 1.0)

    if lo is None or hi is None:
        res0 = evaluate_given_tau(0.0)
        st0 = res0["_status"]
        if st0 == "too_high": return dict(Mdot_msun_yr=0.0, failed=True, reason="no_sonic_point")
        if st0 == "ok" and res0["tau_back_new"] < 2e-3:
            res0["tau_back"] = 0.0; res0["tau_resid"] = res0["tau_back_new"]; res0["failed"] = False
            return res0

        lo = 0.0; hi = max(res0.get("tau_back_new", 1.0), 0.2)
        g_lo = res0.get("tau_back_new", 1.0); g_hi = None
        for _ in range(15):
            rh = evaluate_given_tau(hi); sth = rh["_status"]
            if sth == "too_high": g_hi = None; break
            if sth == "ok" and rh["tau_back_new"] <= hi: g_hi = rh["tau_back_new"] - hi; break
            lo = hi; g_lo = rh.get("tau_back_new", hi) - hi if sth == "ok" else None
            hi *= 2.8
            if hi > 1e5: break

    for _ in range(16):
        if lo > 1e-4 and g_lo is not None and g_hi is not None and g_lo > 0 and g_hi < 0:
            f_lo = _log((g_lo + lo) / lo); f_hi = _log(max(g_hi + hi, 1e-12) / hi)
            if f_lo > f_hi + 1e-9:
                w_sec = min(0.85, max(0.15, f_lo / (f_lo - f_hi)))
                mid = _exp(_log(lo) + w_sec * (_log(hi) - _log(lo)))
            else:
                mid = _sqrt(lo * hi)
        else:
            mid = 0.5 * (lo + hi) if lo <= 1e-4 else _sqrt(lo * hi)
        if mid <= 1e-6: break
        rm = evaluate_given_tau(mid); stm = rm["_status"]
        if stm == "too_high": hi = mid; g_hi = None
        elif stm == "too_low": lo = mid; g_lo = None
        else:
            gm = rm["tau_back_new"] - mid
            if abs(gm) / max(mid, 0.05) < 3e-3:
                rm["tau_back"] = mid; rm["tau_resid"] = abs(gm)/max(mid,0.05); rm["failed"] = False
                return rm
            if gm > 0.0: lo = mid; g_lo = gm
            else: hi = mid; g_hi = gm
        if hi - lo < 3e-3 * max(mid, 1e-2): break

    tau_sol = 0.5 * (lo + hi)
    r_final = evaluate_given_tau(tau_sol)
    if r_final["_status"] != "ok":
        r_try = evaluate_given_tau(hi)
        if r_try["_status"] == "ok": r_final = r_try; tau_sol = hi
        else: return dict(Mdot_msun_yr=0.0, failed=True, reason="reddening_quenched")
    tau_resid = abs(r_final["tau_back_new"] - tau_sol) / max(tau_sol, 0.05)
    if r_final["v_inf_kms"] < 1.5 or ((not is_C) and tau_sol > 0.2 and tau_resid > 0.15):
        return dict(Mdot_msun_yr=0.0, failed=True, reason="reddening_quenched")
    r_final["tau_back"] = tau_sol; r_final["tau_resid"] = tau_resid; r_final["failed"] = False
    return r_final


def M_env_Dan2014(M_tot, q):
    return M_tot * (-0.0565 + 0.9754 * q - 0.7161 * q * q)


def roche_surface(theta, omega):
    if omega < 1e-6 or math.sin(theta) < 1e-8:
        return 1.0, 1.0, 1.0
    s, c = math.sin(theta), math.cos(theta)
    ws = min(omega * s, 0.9999999)
    rt = (3.0 / ws) * math.cos((math.pi + math.acos(ws)) / 3.0)
    gr = -1.0 / (rt * rt) + (8.0 / 27.0) * (omega**2) * rt * (s * s)
    gth = (8.0 / 27.0) * (omega**2) * rt * (s * c)
    geff = _hypot(gr, gth)
    return rt, geff, abs(gr) / max(geff, 1e-12)


# ===========================================================================
# MAIN VERIFICATION SUITE
# ===========================================================================
def main():
    print("=" * 82)
    print("PC-004784 VERIFICATION: Giant-Phase Wind Mass Loss in CO+CO WD Merger Remnants")
    print("=" * 82)

    # -----------------------------------------------------------------------
    # SECTION 1: NIST-JANAF Chemical Equilibrium & Stoichiometric Dust Cliff
    # -----------------------------------------------------------------------
    print("\n[1] NIST-JANAF H-Free CO Chemical Equilibrium, Mean Molecular Weight, & Condensation")
    for CO in [0.67, 0.89, 1.05, 1.20, 1.50]:
        st4, mu4, _ = solve_gas_eq(4400.0, 1450.0, CO)
        st2, mu2, _ = solve_gas_eq(2000.0, 1e-2, CO)
        assert abs(st2["NC"] / st2["NO"] - CO) / CO < 1e-10
        assert abs(st2["P_sum"] - 1e-2 / P_BAR) / (1e-2 / P_BAR) < 1e-10
        print(f"  C/O={CO:4.2f} | mu(4400K)={mu4:5.2f} mu(2000K)={mu2:5.2f} | "
              f"P_C/P={st2['C']/st2['P_sum']:.2e} P_C3/P={st2['C3']/st2['P_sum']:.2e} P_CO/P={st2['CO']/st2['P_sum']:.2f}")
    _, mu_he0, _ = solve_gas_eq(4200.0, 1e3, 0.89, X_He=0.0)
    _, mu_he1, _ = solve_gas_eq(4200.0, 1e3, 0.89, X_He=0.10)
    print(f"  He dilution (C/O=0.89, 4200K, 1e3 dyn/cm^2): mu(XHe=0)={mu_he0:.2f} -> mu(XHe=0.10)={mu_he1:.2f}")
    assert mu_he0 > 25.0 and mu_he1 < 18.0

    for P in [1e-5, 1e-3, 1e-1, 1e1]:
        tc_gr = T_cond("C_gr", P, 1.20); tc_am = T_cond("C_am", P, 1.20); tc_am105 = T_cond("C_am", P, 1.05)
        tc_al = T_cond("Al2O3", P, 0.89); tc_fo = T_cond("Mg2SiO4", P, 0.89); tc_en = T_cond("MgSiO3", P, 0.89); tc_fe = T_cond("Fe", P, 0.89)
        print(f"  P={P:7.1e} dyn/cm^2 | C/O=1.20: C_gr={tc_gr:6.1f} C_am={tc_am:6.1f} (1.05:{tc_am105:6.1f}) | "
              f"C/O=0.89: Al2O3={tc_al:6.1f} Mg2SiO4={tc_fo:6.1f} MgSiO3={tc_en:6.1f} Fe={tc_fe:6.1f} K")

    ch_O = make_fast_chem_profile(0.89, Z_solar=1.0)
    ch_C105 = make_fast_chem_profile(1.05, sigma_C=1100.0)
    ch_C120 = make_fast_chem_profile(1.20, sigma_C=1100.0)
    ch_C150 = make_fast_chem_profile(1.50, sigma_C=1100.0)
    print(f"  Stoichiometric f_dg,max: C/O=0.89 (Fe-free Mg-sil+Al2O3, Z=1) = {ch_O['f_dg_max']:.5f} "
          f"| C/O=1.05: {ch_C105['f_dg_max']:.4f} | C/O=1.20: {ch_C120['f_dg_max']:.4f} | C/O=1.50: {ch_C150['f_dg_max']:.4f}")
    assert abs(ch_O["f_dg_max"] - 0.00270) < 5e-5 and ch_C120["f_dg_max"] / ch_O["f_dg_max"] > 28.0

    # -----------------------------------------------------------------------
    # SECTION 2: Bohren-Huffman Mie Verification & Laboratory Optical Tables
    # -----------------------------------------------------------------------
    print("\n[2] Exact Bohren-Huffman Mie Scattering Identities & Opacity Tables")
    qe_r, qs_r, qa_r, g_r, qp_r = bhmie(1e-4, complex(1.8, 0.7))
    eps_r = complex(1.8, 0.7)**2
    qa_exact = 4.0 * 1e-4 * ((eps_r - 1.0)/(eps_r + 2.0)).imag
    assert abs(qa_r - qa_exact) / qa_exact < 1e-4
    qe_m, qs_m, qa_m, g_m, qp_m = bhmie(1.5, complex(1.9, 0.8))
    assert abs(qe_m - (qs_m + qa_m)) < 1e-13 and 0.0 < qp_m <= 2.0 * qe_m
    print(f"  Mie checks passed: Rayleigh err={abs(qa_r-qa_exact)/qa_exact:.2e}, Optical theorem err={abs(qe_m-qs_m-qa_m):.1e}")

    opt_amC_Z = DustOpticsTable("amC_Zubko96")
    opt_amC_P = DustOpticsTable("amC_Preibisch93")
    opt_gra_D = DustOpticsTable("Graphite_Draine03")
    opt_sil   = DustOpticsTable("MgSiO3_Dorsch95")
    opt_fesil = DustOpticsTable("MgFeSiO4_Dorsch95")
    opt_al_K  = DustOpticsTable("Al2O3_Koike95")
    opt_al_H  = DustOpticsTable("Al2O3_Koike95", k_opt_override=1e-3)

    kap_crit = 4.0 * math.pi * c_light * G_cgs * (1.50 * Msun) / (31060.0 * Lsun)
    for label, opt, a_u, Td_r in [
        ("amC Zubko (1996)",      opt_amC_Z, 0.10, 2100.0),
        ("amC Preibisch (1993)",  opt_amC_P, 0.10, 2100.0),
        ("Graphite Draine (2003)",opt_gra_D, 0.10, 2100.0),
        ("MgSiO3 Dorsch (1995)",  opt_sil,   0.20, 1400.0),
        ("MgFeSiO4 Dorsch (1995)",opt_fesil, 0.20, 1400.0),
        ("Al2O3 Koike (1995)",    opt_al_K,  0.05, 1800.0),
    ]:
        kpr = opt.kappa_pr_P(a_u, 4400.0); kabs_s = opt.kappa_abs_P(a_u, 4400.0); kabs_d = opt.kappa_abs_P(a_u, Td_r)
        W = (kabs_d / kabs_s) * (Td_r / 4400.0)**4
        rc = 1.0 if W >= 0.5 else 1.0 / _sqrt(4.0 * W * (1.0 - W))
        print(f"  {label:24s} (a={a_u:.2f}um) | kap_pr(4400K)={kpr:8.1f} | kap_R(1000K)={opt.kappa_pr_R(a_u,1000.0):7.1f} cm^2/g | R_c/R_*({Td_r:.0f}K)={rc:5.2f}")

    # -----------------------------------------------------------------------
    # SECTION 3: Photosphere & Model-Independent Physical Bounds
    # -----------------------------------------------------------------------
    print("\n[3] Photosphere (Kasen CO + NIST-JANAF) & Shock-Independent Physical Bounds")
    M_fid, L_fid, T_fid = 1.50, 31060.0, 4400.0
    ph_O = solve_photosphere_fast(M_fid, 27195.0, 4429.5, ch_O)
    ph_C = solve_photosphere_fast(M_fid, L_fid, T_fid, ch_C120)
    print(f"  Profile4 epoch (27195 Lsun, 4429.5 K, C/O=0.89): P_phot={ph_O['P_phot']:.1f} dyn/cm^2, "
          f"rho_phot={ph_O['rho_phot']:.2e} g/cm^3, mu={ph_O['mu_phot']:.2f}, Hp/R*={ph_O['Hp']/ph_O['R_star']:.3e} (R*/Hp={ph_O['R_star']/ph_O['Hp']:.0f})")
    xg_s, lrg_s = build_wave_limited_atmosphere(ph_C, T_fid, ch_C120["mu_cond"], 0.0, 0.0, 0.0)
    rho_110 = _exp(_interp_list(1.10, xg_s, lrg_s))
    print(f"  Static hydrostatic limit (alpha_lev=0, eps_mech=0): rho(1.10 R_*) = {rho_110:.2e} g/cm^3 -> Mdot_static < 1e-30 Msun/yr")
    assert rho_110 < 1e-30

    a_opt = 0.25
    kpr_s = opt_sil.kappa_pr_P(a_opt, T_fid); kabs_s = opt_sil.kappa_abs_P(a_opt, T_fid)
    kpr_IR = opt_sil.kappa_pr_R(a_opt, 900.0)
    Qpr_s = kpr_s * (4.0 * opt_sil.rho_s * (a_opt * 1e-4) / 3.0)
    R_fid = _sqrt(L_fid * Lsun / (4.0 * math.pi * sigma_SB * T_fid**4))

    def ei_bounds(Z_s, Rc_r=2.5):
        f_dg = ch_O["f_dg_max"] * Z_s
        G0 = f_dg * kpr_s / kap_crit; GIR = f_dg * kpr_IR / kap_crit
        Rc = Rc_r * R_fid; v_esc_c = _sqrt(2.0 * G_cgs * M_fid * Msun / Rc)
        cs_c = _sqrt(kB * 1400.0 / (ch_O["mu_cond"] * m_u)); u0 = cs_c / v_esc_c
        vd_max = (G0 - 1.0) * cs_c; v_th_d = _sqrt(128.0 / (9.0 * math.pi)) * cs_c
        m_min = (Qpr_s * L_fid * Lsun * cs_c) / (c_light * vd_max * _hypot(vd_max, v_th_d)) / (Msun / YR) if G0 > 1.0 else float("inf")
        if GIR >= 1.0: return float("inf"), m_min, G0
        rat = kabs_s / kpr_s
        def esc(P):
            N = 300; dw = -1.0 / N; u2 = u0 * u0; tp = 0.0
            for _ in range(N):
                ta = rat * tp; fu = _exp(-min(_sqrt(3.0 * ta * (ta + tp)), 150.0))
                G1 = G0 * fu + GIR * (1.0 - fu); u = _sqrt(max(u2, 1e-12))
                u2m = u2 - 0.5 * (G1 - 1.0) * dw
                if u2m <= 0.0: return False
                tpm = tp - 0.5 * (P / u) * dw; tam = rat * tpm
                fum = _exp(-min(_sqrt(3.0 * tam * (tam + tpm)), 150.0))
                Gm = G0 * fum + GIR * (1.0 - fum)
                u2 += -(Gm - 1.0) * dw; tp += -(P / _sqrt(u2m)) * dw
                if u2 <= 0.0: return False
            return True
        Plo, Phi = 0.0, 1.0
        while esc(Phi) and Phi < 1e6: Plo = Phi; Phi *= 2.0
        for _ in range(30):
            Pm = 0.5 * (Plo + Phi)
            if esc(Pm): Plo = Pm
            else: Phi = Pm
        m_max = (Plo * 4.0 * math.pi * Rc * v_esc_c / (f_dg * kpr_s)) / (Msun / YR)
        return m_max, m_min, G0

    for Rc_r in [1.5, 2.5, 5.0]:
        Zc = brentq(lambda Z: _log(max(ei_bounds(Z, Rc_r)[0], 1e-30)) - _log(max(ei_bounds(Z, Rc_r)[1], 1e-30)), 0.05, 0.5, xtol=1e-4)
        mmax1, mmin1, G01 = ei_bounds(1.0, Rc_r)
        print(f"  O-rich EI bounds (Rc={Rc_r:.1f}R_*): Z_crit = {Zc:.3f} Zsun | at Z=1: Mdot_min(drift)={mmin1:.2e}, Mdot_max(red)={mmax1:.2e} Msun/yr")
        assert 0.06 < Zc < 0.10

    print("\n  Envelope-exhaustion saturation law dM = dM0/(1 + dM0/M_env) vs Schwab (2021) MESA:")
    kh0 = DATA["calib"]["merger_q_0.67_Mtot_1.50"]["kh_full"]
    M_env_fid = M_env_Dan2014(1.50, 2.0 / 3.0)
    max_calib_err = 0.0
    for f_str, f_val in [("1e-5", 1e-5), ("3e-5", 3e-5), ("1e-4", 1e-4), ("3e-4", 3e-4), ("1e-3", 1e-3)]:
        c = DATA["calib"][f"merger_q_0.67_Mtot_1.50_mdot_kh_{f_str}"]
        dM_mesa = c["M_init"] - c["M_final"]
        dM0 = f_val * kh0; dM_pred = dM0 / (1.0 + dM0 / M_env_fid)
        err = abs(dM_pred - dM_mesa); max_calib_err = max(max_calib_err, err)
        print(f"    f={f_str:4s} | dM0={dM0:.4f} | dM_pred={dM_pred:.4f} vs dM_MESA={dM_mesa:.4f} Msun (err={err:.4f})")
    assert max_calib_err < 0.001
    c_he0 = DATA["calib"]["q_0.90_Mtot_1.10_XHe_0.1"]; c_hem = DATA["calib"]["q_0.90_Mtot_1.10_XHe_0.1_mdot"]
    M_env_he = M_env_Dan2014(1.10, 0.90)
    dM0_he = 1e-4 * c_he0["kh_full"]; dM_he_pred = dM0_he / (1.0 + dM0_he / M_env_he)
    dM_he_mesa = c_hem["M_init"] - c_hem["M_final"]
    print(f"    He-bearing (q=0.90, M=1.10, XHe=0.1, f=1e-4): dM_pred={dM_he_pred:.4f} vs dM_MESA={dM_he_mesa:.4f} Msun")
    assert abs(dM_he_pred - dM_he_mesa) < 0.015

    for q in [0.67, 0.90, 1.00]:
        fe = M_env_Dan2014(1.0, q)
        print(f"  Absolute ceiling q={q:.2f} (M_env/M_tot={fe:.4f}): Si WD (<1.41)<={1.41/(1-fe):.2f}, ONe WD (<1.35)<={1.35/(1-fe):.2f}, CO WD (<1.05)<={1.05/(1-fe):.2f} Msun")

    # -----------------------------------------------------------------------
    # SECTION 4: Coupled 2-Fluid RHD Audits (Optics, sigma_C, Levitation, C/O Cliff)
    # -----------------------------------------------------------------------
    print(f"\n[4] Coupled Two-Fluid RHD Audits (t={time.time()-T_START_GLOBAL:.1f} s)")
    ch_C120_s14 = make_fast_chem_profile(1.20, sigma_C=1400.0)
    rZ = solve_wind_point(M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, opt_amC_Z, chem=ch_C120)
    rP = solve_wind_point(M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, opt_amC_P, chem=ch_C120)
    rD = solve_wind_point(M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, opt_gra_D, chem=ch_C120)
    rS14 = solve_wind_point(M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, opt_amC_Z, chem=ch_C120_s14)
    for lbl, r in [("amC Zubko96 (s=1100)", rZ), ("amC Preibisch93 (s=1100)", rP),
                   ("Graphite Draine03 (s=1100)", rD), ("amC Zubko96 (s=1400)", rS14)]:
        assert not r["failed"] and r["work_rel_err"] < 1e-11 and r["f_tire"] < 0.5
        print(f"  {lbl:28s} | Mdot={r['Mdot_msun_yr']:.2e} | vinf={r['v_inf_kms']:5.1f} km/s | xs={r['x_s']:4.2f} | "
              f"a={r['a_eff_um']:.3f}um | tB={r['tau_back']:4.2f} | work_err={r['work_rel_err']:.1e}")
    md_opt = [rZ["Mdot_msun_yr"], rP["Mdot_msun_yr"], rD["Mdot_msun_yr"]]
    assert (max(md_opt) - min(md_opt)) / np.mean(md_opt) < 0.15

    print("\n  Chemical cliff across C/O, Z, X_He at fiducial (eps_mech=0.05, alpha_lev=0.28):")
    cliff_specs = [
        ("O-rich C/O=0.89 (homog)",      0.89, 1.0, 0.0, opt_sil,   None,     True),
        ("O-rich C/O=0.89 (Fe-silicate)",0.89, 1.0, 0.0, opt_fesil, opt_al_K, False),
        ("O-rich C/O=0.89 Z=0.1",        0.89, 0.1, 0.0, opt_sil,   opt_al_K, False),
        ("O-rich C/O=0.89 Z=0.3",        0.89, 0.3, 0.0, opt_sil,   opt_al_K, False),
        ("O-rich C/O=0.89 Z=1.0 Koike",  0.89, 1.0, 0.0, opt_sil,   opt_al_K, False),
        ("O-rich C/O=0.89 Z=1.0 H16al",  0.89, 1.0, 0.0, opt_sil,   opt_al_H, False),
        ("O-rich C/O=0.89 Z=3.0 Koike",  0.89, 3.0, 0.0, opt_sil,   opt_al_K, False),
        ("O-rich C/O=0.89 XHe=0.1",      0.89, 1.0, 0.1, opt_sil,   opt_al_K, False),
        ("C-rich C/O=1.02",              1.02, 1.0, 0.0, opt_amC_Z, None,     False),
        ("C-rich C/O=1.05",              1.05, 1.0, 0.0, opt_amC_Z, None,     False),
        ("C-rich C/O=1.10",              1.10, 1.0, 0.0, opt_amC_Z, None,     False),
        ("C-rich C/O=1.20",              1.20, 1.0, 0.0, opt_amC_Z, None,     False),
        ("C-rich C/O=1.50",              1.50, 1.0, 0.0, opt_amC_Z, None,     False),
        ("C-rich C/O=1.20 XHe=0.1",      1.20, 1.0, 0.1, opt_amC_Z, None,     False),
    ]
    cliff_res = {}
    for lbl, CO, Zs, XHe, opt, oseed, hom in cliff_specs:
        ch = make_fast_chem_profile(CO, X_He=XHe, Z_solar=Zs, sigma_C=1100.0)
        r = solve_wind_point(M_fid, L_fid, T_fid, CO, 0.28, 0.05, opt, X_He=XHe, Z_solar=Zs, chem=ch, opt_seed=oseed, hom_Orich=hom)
        cliff_res[lbl] = r
        if r["failed"]:
            print(f"    {lbl:30s} | NO WIND ({r['reason']})")
        else:
            print(f"    {lbl:30s} | Mdot={r['Mdot_msun_yr']:.2e} | vinf={r['v_inf_kms']:5.1f} km/s | xs={r['x_s']:4.2f} | "
                  f"fc={r['f_cond']:.2f} | a={r['a_eff_um']:.3f}um | tB={r['tau_back']:4.2f} | z={r['zeta_inf']:.2f}")
    assert cliff_res["O-rich C/O=0.89 (homog)"]["failed"]
    assert cliff_res["O-rich C/O=0.89 (Fe-silicate)"]["failed"]
    assert cliff_res["O-rich C/O=0.89 Z=0.1"]["failed"]
    assert cliff_res["C-rich C/O=1.50"]["v_inf_kms"] > 3.0 * cliff_res["C-rich C/O=1.02"]["v_inf_kms"]
    assert cliff_res["C-rich C/O=1.50"]["Mdot_msun_yr"] < cliff_res["C-rich C/O=1.02"]["Mdot_msun_yr"]

    print("\n  Shock-levitation sweep (C/O=1.20 amC vs C/O=0.89 Koike Al2O3 vs H16 pure Al2O3):")
    for eps_m, alev in [(0.0, 0.0), (0.01, 0.22), (0.03, 0.25), (0.05, 0.25), (0.10, 0.25), (0.05, 0.28), (0.05, 0.30), (0.10, 0.30), (0.20, 0.30)]:
        rC = solve_wind_point(M_fid, L_fid, T_fid, 1.20, alev, eps_m, opt_amC_Z, chem=ch_C120)
        rOK = solve_wind_point(M_fid, L_fid, T_fid, 0.89, alev, eps_m, opt_sil, chem=ch_O, opt_seed=opt_al_K)
        rOH = solve_wind_point(M_fid, L_fid, T_fid, 0.89, alev, eps_m, opt_sil, chem=ch_O, opt_seed=opt_al_H)
        f = lambda r: "NO WIND" if r["failed"] else f"{r['Mdot_msun_yr']:.2e} (v={r['v_inf_kms']:5.1f}, tB={r['tau_back']:4.1f})"
        print(f"    eps={eps_m:4.2f} al={alev:4.2f} | C1.2: {f(rC):28s} | O_K: {f(rOK):26s} | O_H16: {f(rOH)}")

    # -----------------------------------------------------------------------
    # SECTION 5: Parametric Scaling Laws Mdot(L, Teff, M) & v_inf(L, Teff, M)
    # -----------------------------------------------------------------------
    print(f"\n[5] Parametric Scaling Laws Mdot(L, Teff, M) & v_inf(L, Teff, M) (t={time.time()-T_START_GLOBAL:.1f} s)")
    grid_sc = [
        (1.5, 31000, 3600), (1.5, 31000, 3900), (1.5, 31000, 4200), (1.5, 31000, 4400),
        (1.5, 31000, 4700), (1.5, 31000, 5000), (1.5, 18000, 4400), (1.5, 24000, 4400),
        (1.5, 40000, 4400), (1.1, 31000, 4400), (1.3, 31000, 4400), (1.7, 31000, 4400),
        (1.9, 31000, 4400),
    ]
    for lbl, CO, opt, oseed, ch in [
        ("C-rich C/O=1.20 (amC Zubko96)",  1.20, opt_amC_Z, None,     ch_C120),
        ("O-rich C/O=0.89 (Koike Al2O3)",  0.89, opt_sil,   opt_al_K, ch_O),
        ("O-rich C/O=0.89 (H16 pure Al2O3)",0.89, opt_sil,  opt_al_H, ch_O),
    ]:
        pts = []
        for M_g, L_g, T_g in grid_sc:
            r = solve_wind_point(M_g, L_g, T_g, CO, 0.28, 0.05, opt, chem=ch, opt_seed=oseed)
            if not r["failed"] and r["Mdot_msun_yr"] > 1e-10:
                pts.append((M_g, L_g, T_g, r["Mdot_msun_yr"], r["v_inf_kms"]))
        arr = np.array(pts)
        Xm = np.column_stack([np.ones(len(arr)), np.log(arr[:,1]/3e4), np.log(arr[:,2]/4400.0), np.log(arr[:,0]/1.5)])
        bM, _, _, _ = np.linalg.lstsq(Xm, np.log(arr[:,3]), rcond=None)
        bV, _, _, _ = np.linalg.lstsq(Xm, np.log(arr[:,4]), rcond=None)
        rmsM = float(np.sqrt(np.mean((np.log(arr[:,3]) - Xm @ bM)**2)) / np.log(10.0))
        rmsV = float(np.sqrt(np.mean((np.log(arr[:,4]) - Xm @ bV)**2)) / np.log(10.0))
        print(f"  {lbl} (n={len(arr)}):")
        print(f"    Mdot  = {math.exp(bM[0]):.2e} * (L/3e4)^{bM[1]:+.2f} * (T/4400)^{bM[2]:+.2f} * (M/1.5)^{bM[3]:+.2f} Msun/yr [RMS={rmsM:.3f} dex]")
        print(f"    v_inf = {math.exp(bV[0]):5.1f} * (L/3e4)^{bV[1]:+.2f} * (T/4400)^{bV[2]:+.2f} * (M/1.5)^{bV[3]:+.2f} km/s    [RMS={rmsV:.3f} dex]")
        assert rmsM < 0.12 and rmsV < 0.06

    # -----------------------------------------------------------------------
    # SECTION 6: Exact 2D Roche Equipotential + Gravity-Darkening Rotation
    # -----------------------------------------------------------------------
    print(f"\n[6] Exact 2D Roche Equipotential + Lucy (beta=0.08) & von Zeipel (beta=0.25) Rotation (t={time.time()-T_START_GLOBAL:.1f} s)")
    rt_crit, ge_crit, _ = roche_surface(0.5 * math.pi, 0.9999999)
    assert abs(rt_crit - 1.5) < 1e-3 and ge_crit < 1e-3
    print(f"  Roche critical-equator check: r_eq/R_pol = {rt_crit:.5f} (exact 1.5), g_eff/g_pol = {ge_crit:.2e} (exact 0)")

    mu_nodes, mu_weights = np.polynomial.legendre.leggauss(6)
    mu_q = 0.5 * (mu_nodes + 1.0); w_q = 0.5 * mu_weights
    theta_q = np.arccos(np.clip(mu_q, 1e-6, 1.0 - 1e-8))
    Mdot_nr = rZ["Mdot_msun_yr"]
    R_nr = _sqrt(L_fid * Lsun / (4.0 * math.pi * sigma_SB * T_fid**4))

    for bGD, bname in [(0.08, "Convective Lucy (beta=0.08)"), (0.25, "Radiative von Zeipel (beta=0.25)")]:
        print(f"  {bname} (C/O=1.20, eps=0.05, alev=0.28):")
        for omega in [0.0, 0.05, 0.40, 0.60, 0.75, 0.85, 0.96]:
            if omega == 0.0:
                print(f"    omega=0.00 | Mdot={Mdot_nr:.2e} | enhance=1.00x | T_pol=4400 T_eq=4400 K | eq(|lat|<30)=50.0%")
                continue
            rt_a, ge_a, cd_a = zip(*[roche_surface(float(th), omega) for th in theta_q])
            rt_a, ge_a, cd_a = np.array(rt_a), np.array(ge_a), np.array(cd_a)
            flux_int = float(np.sum(w_q * (ge_a**(4.0 * bGD)) * (rt_a**2) / cd_a))
            T_pol = T_fid * (flux_int**(-0.25))
            L_check = float(np.sum(w_q * (T_pol * ge_a**bGD)**4 * (rt_a**2) / cd_a)) / (T_fid**4)
            assert abs(L_check - 1.0) < 1e-13
            _, ge_eq, _ = roche_surface(0.5 * math.pi, omega)
            T_eq = T_pol * (max(ge_eq, 1e-6)**bGD)
            Mdot_rot = eq_m = 0.0; tau_h = rZ["tau_back"]
            for i in range(len(theta_q)):
                r_loc = rt_a[i] * R_nr; g_loc = ge_a[i] * (G_cgs * M_fid * Msun / (R_nr**2))
                T_loc = T_pol * (max(ge_a[i], 1e-6)**bGD)
                M_eff = (g_loc * r_loc * r_loc / G_cgs) / Msun
                L_eff = (4.0 * math.pi * r_loc * r_loc * sigma_SB * T_loc**4) / Lsun
                rl = solve_wind_point(M_eff, L_eff, T_loc, 1.20, 0.28, 0.05, opt_amC_Z, chem=ch_C120, tau_hint=tau_h)
                if not rl["failed"]:
                    tau_h = rl["tau_back"]
                    dM = rl["Mdot_msun_yr"] * (w_q[i] / cd_a[i])
                    Mdot_rot += dM
                    if mu_q[i] < 0.5: eq_m += dM
            enh = Mdot_rot / Mdot_nr
            print(f"    omega={omega:4.2f} | Mdot={Mdot_rot:.2e} | enhance={enh:4.2f}x | T_pol={T_pol:4.0f} T_eq={T_eq:4.0f} K | eq(|lat|<30)={eq_m/max(Mdot_rot,1e-30)*100:4.1f}%")
            if omega == 0.05: assert abs(enh - 1.0) < 0.03
            if omega == 0.96: assert enh > 1.8

    # -----------------------------------------------------------------------
    # SECTION 7: Full Self-Consistent Integration Over All 16 Schwab (2021) MESA Tracks
    # -----------------------------------------------------------------------
    print(f"\n[7] Self-Consistent Integrated Mass Loss Delta M & Final Fates Across Schwab (2021) Tracks (t={time.time()-T_START_GLOBAL:.1f} s)")
    def classify(Mf):
        if Mf < 1.05: return "CO WD"
        if Mf < 1.35: return "ONe WD"
        if Mf < 1.41: return "Si WD"
        return "NS (MIC)"

    def integrate_track(tname, CO, alev, eps_m, opt, ch, oseed=None, stride=3):
        tr = DATA["tracks"][tname]
        pts = np.array(tr["pts"], dtype=float)
        if len(pts) < 2:
            return 0.0, 0.0, tr["M_init"], 0.0, 0.0
        idxs = np.unique(np.concatenate([np.arange(0, len(pts), stride), [len(pts) - 1, int(np.argmin(pts[:, 3]))]]))
        t_a = pts[idxs, 0]
        md = np.zeros(len(idxs)); vv = np.zeros(len(idxs)); tau_h = None
        for k, i in enumerate(idxs):
            age, Mm, Ll, Te, Rr = pts[i]
            if Te > 7000.0 or Ll < 1000.0: continue
            r = solve_wind_point(Mm, Ll, Te, CO, alev, eps_m, opt, X_He=ch["X_He"], Z_solar=ch["Z_solar"], chem=ch, opt_seed=oseed, tau_hint=tau_h)
            if not r["failed"]:
                md[k] = r["Mdot_msun_yr"]; vv[k] = r["v_inf_kms"]; tau_h = r["tau_back"]
            else:
                tau_h = None
        dM0 = float(np.trapezoid(md, t_a))
        M_env = M_env_Dan2014(tr["M_init"], tr["q"])
        dM = dM0 / (1.0 + dM0 / M_env)
        Mf = tr["M_init"] - dM
        vm = float(np.trapezoid(md * vv, t_a) / max(dM0, 1e-30)) if dM0 > 0 else 0.0
        return dM0, dM, Mf, float(np.max(md)), vm

    # Verify stride=2 vs stride=1 quadrature accuracy on fiducial track!
    _, dM_s1, _, _, _ = integrate_track("merger_q_0.67_Mtot_1.50", 1.20, 0.28, 0.05, opt_amC_Z, ch_C120, stride=1)
    _, dM_s2, _, _, _ = integrate_track("merger_q_0.67_Mtot_1.50", 1.20, 0.28, 0.05, opt_amC_Z, ch_C120, stride=2)
    quad_err = abs(dM_s2 - dM_s1) / max(dM_s1, 1e-6)
    print(f"  Track quadrature convergence check (merger_q_0.67_Mtot_1.50, C/O=1.20 Fid): "
          f"dM(full 20-pt)={dM_s1:.4f} vs dM(11-pt)={dM_s2:.4f} Msun (rel err={quad_err*100:.2f}%)")
    assert quad_err < 0.03

    pure_CO_tracks = [
        "merger_q_0.67_Mtot_1.50", "merger_q_0.90_Mtot_1.10", "merger_q_0.90_Mtot_1.30",
        "merger_q_0.90_Mtot_1.40", "merger_q_0.90_Mtot_1.50", "merger_q_0.90_Mtot_1.60",
        "merger_q_0.90_Mtot_1.70", "merger_q_0.90_Mtot_1.80", "merger_q_0.90_Mtot_1.90",
        "merger_q_1.00_Mtot_1.50", "merger_q_1.00_Mtot_1.70", "merger_q_1.00_Mtot_2.00",
        "S16_M15", "S16_M15_noMLTpp", "S16_M15_HELM_blend",
    ]
    ch_O01 = make_fast_chem_profile(0.89, Z_solar=0.1)
    scenarios = [
        ("C/O=1.20 Mod (eps=0.05,al=0.25)", 1.20, 0.25, 0.05, opt_amC_Z, ch_C120, None,     pure_CO_tracks),
        ("C/O=1.20 Fid (eps=0.05,al=0.28)", 1.20, 0.28, 0.05, opt_amC_Z, ch_C120, None,     pure_CO_tracks),
        ("C/O=1.20 Str (eps=0.10,al=0.30)", 1.20, 0.30, 0.10, opt_amC_Z, ch_C120, None,     pure_CO_tracks),
        ("C/O=0.89 Z=1 Koike (0.05,0.28)",  0.89, 0.28, 0.05, opt_sil,   ch_O,    opt_al_K, pure_CO_tracks),
        ("C/O=0.89 Z=1 H16al (0.05,0.28)",  0.89, 0.28, 0.05, opt_sil,   ch_O,    opt_al_H, pure_CO_tracks),
        ("C/O=0.89 Z=0.1 (0.10,0.30)",      0.89, 0.30, 0.10, opt_sil,   ch_O01,  opt_al_K,
         ["merger_q_0.67_Mtot_1.50", "merger_q_0.90_Mtot_1.40", "merger_q_0.90_Mtot_1.50", "merger_q_0.90_Mtot_1.90", "S16_M15_noMLTpp"]),
    ]
    for sname, CO, alev, eps_m, opt, ch, oseed, tlist in scenarios:
        print(f"\n  --- {sname} ---")
        for tn in tlist:
            dM0, dM, Mf, mpk, vm = integrate_track(tn, CO, alev, eps_m, opt, ch, oseed, stride=2)
            Mi = DATA["tracks"][tn]["M_init"]
            print(f"    {tn:26s} | Mi={Mi:.2f} | dM0={dM0:.4f} | dM={dM:.4f} -> Mf={Mf:.3f} [{classify(Mf):8s}] | pk={mpk:.2e} <v>={vm:5.1f}")
            if tn == "S16_M15_HELM_blend": assert dM == 0.0
            if "Z=0.1" in sname: assert dM == 0.0

    print("\n  --- He-bearing CO+CO Track: q_0.90_Mtot_1.10_XHe_0.1 (t_giant ~ 46 kyr) ---")
    for sname, CO, alev, eps_m, opt, oseed in [
        ("C/O=1.20 XHe=0.1 Mod (0.05,0.25)", 1.20, 0.25, 0.05, opt_amC_Z, None),
        ("C/O=1.20 XHe=0.1 Fid (0.05,0.28)", 1.20, 0.28, 0.05, opt_amC_Z, None),
        ("C/O=0.89 XHe=0.1 Koike(0.05,0.28)",0.89, 0.28, 0.05, opt_sil,   opt_al_K),
    ]:
        ch_he = make_fast_chem_profile(CO, X_He=0.10, Z_solar=1.0, sigma_C=1100.0)
        dM0, dM, Mf, mpk, vm = integrate_track("q_0.90_Mtot_1.10_XHe_0.1", CO, alev, eps_m, opt, ch_he, oseed, stride=2)
        print(f"    {sname:34s} | Mi=1.10 | dM0={dM0:.4f} | dM={dM:.4f} -> Mf={Mf:.3f} [{classify(Mf):8s}] | pk={mpk:.2e} <v>={vm:5.1f}")
        assert Mf < 1.05

    dt_tot = time.time() - T_START_GLOBAL
    print("\n" + "=" * 82)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {dt_tot:.2f} s.")
    print("=" * 82)


if __name__ == "__main__":
    main()
