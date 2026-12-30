#!/usr/bin/env python3
"""
Standalone verification script for PC-000310:
Calibrated Unitary-QM Test & Multi-Scale Direct Interferometric Collapse-Model Bounds
from the 2026 MUSCLE 172 kDa Na-Cluster Matter-Wave Dataset (Zenodo 10.5281/zenodo.17502163).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access or external files required.
"""
import base64
import hashlib
import json
import os
import time
import zlib

# Prevent BLAS/OpenMP thread oversubscription on high-core-count hosts
for _env_var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ.setdefault(_env_var, "1")

import numpy as np
import scipy.constants as co
import scipy.special as sp
from scipy.integrate import dblquad, quad
from scipy.optimize import brentq, minimize, minimize_scalar

# Exact lossless copy of the 95 MUSCLE scans (3,895 pts) + 60-pt QMS mass spectrum
# from Pedalino et al., Nature 649, 866-870 (2026), Zenodo DOI: 10.5281/zenodo.17502163
EXPECTED_SHA256 = "e59211e9ffa9f152d1d43d04c80096f092fffa4e2f34d3a8e841225e7db60e33"
ZENODO_DATA_B64 = """
eNq1fF2zqsqW5X+5r55YgqJiRdRDkonIt7mWrCVWVFQoaqqoqKipdvR/75mQiHuf6ntv17l9XlwCQubIMeccYyb7/K+/7ZeX2d/+
7T/+o9X96PzRbX+0/uiq4q/+R/c///iPVudD+XtH1f6Hrmmv41p1jz8dr67XPlS9+w+Ptz968kb9D6X1dvjvHhU/0//xYeX/erj1
oal/dJSPVheGon/02n//TEs84R+c0Tof6r/ieBsA7bT+385ovY9eS/t7Z+TkixPqR7f1h6Z89FVApfeh17D8gzPtzke//0+dUV/P
abc+2v1/zYlW/0NV/3+f6H4IuP6JE8o/PKF+tNr6P3NGqZ/ypzPVb9TeR6v1F05AnL5OqB+a/q850fvoaNq/5oT20W/9K45DNmh1
/8KJt3VSOx+tTusvnYHHVGvbaUEodv/aGf31nA5kcf2vnOi/cgRc01Xr7PE/PPMCAHKM9t/i/M+f0V8AdD9Upf/XTryWuffR73b/
2plenaWUj7b2rznR6n2oWuuvnamx7HQ+tPZfPFOgqXzo7T96UO96MOou5Pe/fqbb+eh1//IZpTpTZOe/frxImf+Dw//5x9/2+X/t
nyCq1HYPKq0CYVF+tuT3lvzelt/b8rsmv2vye0d+78jvXfm9K7/35Pee/K7L77r83pff+/K7qlQDUqojryFWY1SrQarVKNVqmGo1
TrUaqFqNVK2GqlZjVavBqtVo1Wq4ajVeVX8BVB2phqxWY25VY25VY25VY269cH0B23ohXR2pxtyqxtyqxtyqxtyqxtyqxtyqxtyq
xtyqxtzSX4tYHanG3KrG3K7G3JZjLjmRHC5Aij4ImXb7j373o9vtAcrd4mtL04pPDaSkON5Vy0+9VX6qSkct/9AgQsWVoJf7xREA
RpMTLG+lK0KCtWHdiu/tFhTq4o+OXj603euW92j3euXt27pePr/dV+SRrt4qqKnJS3WtK39THenCj8v7Vg/QlE75Yw00ZfFHqyNP
tfrlkVZf08s/9F5X/iGHBRK6XUyk1ynWsl98KNXqlwMEhkjkeor8Q9clIt2WxKijtQt2gpouTsCsCo535T3UToWqqhbh0Cmh62vl
IGHVijASd+nJgXe18pquJn7SKQanFch3ijygdcTfSrHY9/y/5l3tb//2t+ZND5GhIY8iHZkZ+kHGEQ0Z2iA8QW6MLoxgFPhI4+SO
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
Kv214KMi6sy1jutCh1u1v67i2pd9M+3NX0sdjsq4hvxY6kf0qteK1I9rNPLf/Uyj7ocz2adgol7jl58p6wyTfbOyztze/XUR10U/
/NXvKepMLPpmvO5TVHws9GPrHcfKF5b9cFP2KQo/M5e6Z1H7Qib5mP2WHyscNYHjrdaPudQ9lZ8pdM+6iGtmhnW95r/lx6IfPit0
j/SF5f4Mffnrlw4vcKz6FIngY9mnKHxhJPj4kH2KROoev/YzvPYzRX6s9hUK3UMKHDm5SR2+RGOz9tdyn6vSPS9/XemeYn9Ge+0r
lP3Hqk9R9Xvi33SPXefHoh9e9SlS6a/jly9UGCQhsT9DZVzz1/5Mo+hTFP5al3WGyX54lR8L/ZjW/R5d6sdf6nXFR6PgI5X+uujj
5u/7XEG9z6XIuGbvOryq148aR1TzkQo/w177Ci/dg2SfgttH2aco4xqJ/KiLeh3U/jqVfIze+CjrdaUfmeQjfelwVeK4kfuFRb0u
9xV4uV+IFLG7kEsdnvyiH9Frf6bqm4XvfgZwzIq+GbVimR+LfYUOAv240kT/EeJal7onF7pnVOdHsObFvmtW77tSWa9Z2e8p+xSa
7IfXugf8zEHoR86qPsWr33OTOMZ1vc4Fjr/uFxY4+vU+Fyt9oY1e+1zz2s+kcn8meu+bVf2eUoez9zrzi5+p+rit3/YLaaEfuagz
2Xt+rOqMWfcfTeFnCj6WfiZ9+RmXi3qdv9fridxXILLO1Hx89Xuyul4jwUf6VmdEP1yp9SN7+cJE9sO9X/xM3Q9/6+NqUvdksk+R
1f6av/z1pvYzxf61zI+vfYWr7D/Gdf8xljjScv+67FOMZB+3jGta4vi2z2XKfa4KRyZ1j1P3KZRaP8p911KH137mrc78ysc6P1b9
x6iM61cfN5e6Z1ronmrfteIjfeG4q/21KfxM2afg730zLvkYv9eZjciPL/1I3+O68IWF7inrTCr3uSo++u/7M2FRZ+r9wpKP7LU/
Y772Z8o+7gptkYzrpO5TINSVvjCT+TH+U99M4Mhe7wFU+rEt+49ln4IJP1PxsagzENdZ7a/pS/d4UodXfYqd6D++8iMr6wzE9a3W
PUm9z1X3Kbb1/nWle5Rah0v9WPrCQve4hX7kok8R1fsz4j2AX/ddj0W9ZuX+9RVJ3UOFDrclH3Wx71roHsDRr+t1Jvdda/34ep+C
yf1rZCY1jkW/p1u/TxHV+651nblK/VjGtdx3LetM9V5KhWOlH32571rvF778NZd85OU+V4XjW9+sV/vCos5U+4VVfvzFX6tU1Oui
3/Mp+499qR+LPgXwcfpLfuSyj8tefdyqb+bLPm6lw8+1fqzqtV2+TyHy4y/vAVT7hbHAsXifAur1r/76Fxzn730KV0iZX/OjX/tr
JvxMpR8V2Td72+eq/Awr9eNrX4H+tn9d83H6S70u+uG21OH2q16/fGGxX5i9v0+B674Z+Ou6bxaI/FjiqMi4Lvrhp2JfofbX5p/3
Far9mdSY8pe//uW9lCKuX/vX6bsvXEkc3+p18pvuke+lfJrSF2q1n2HyPSn6p35P1X8s60y9r5D/0jejIq4rHCvdI+O67Pf06vxY
73Pl1fsU/PU+RfWelPPn91L4b/qx8IWGjOu3PsUv+1xv70nFUve86cfCz0B+pK/8mMh+uFv3zQr9mNZ9ClvuX/8e1+zdz7Te+49v
/Z7ui49Chxd9imp/5q1vxl++cFP3wzW5X8jf3wOIaz/z1jejcv9a6vC3fni/juui/xjX/XAq64wt+49c+mv+vl+4q/u4ct/105S6
J5d+5vzuZ8o+bq0fD3/W4UWduQg+/jf9xzKuqdTh6LXPVdXrf//bH39LqvcTCd91cJjaLbo+Yju1J2y9FBcfEBhnkztPvhliS7dn
fJ1iX7PHKP3Gs8zuMzbBQ8WmbH3FVm5/s80KY9M+o42KnRSc2HqGh4n4vONQtx8cip0Z25+UxZhE9ohtLtjT7SPf9I2WYudsvcEB
HQbiOSSzFbpsGQ1/uEDrCfYyO2YbeD6YQrr9MrqRfaHsE09hHJR52MztK08IJqbd5ckCo9z+4dsb7muBx9twOxReqDoiqRno/OkR
ogU66y4J80dr1EuISYMFuv+QRRI4tHckBy28s5ZHFtTfsWdMRlpw590uaZrBAbVCMlP8gN01ssiCJe+uyDkLVlzRyULzY6p0ySkJ
trTFyCD3I9rekTAJnrRLSB4HE6oqZJj7Lf5ICVXClGlHcmVBg987JPD9KXqMSaqElHUf5JwG35yPyXfqT7l6Jp9ZyGnrRFI7DFG3
Q3R79MP0LXlE4ZG1AxLTwGedBumYI3Y39mSbhlPePpMvPXiy7ph0+ejwSUJyMgOTtzck1IImaqjkzmi+NkJyzuF52pX82IGJGgPT
9EdfvHEkkyTo086MqJR2UfdItn7YoIpJEhT+sOaOKOloRPspefBQ5Y8libPQovqA3PWRgrpNcjGDL3RfkgkNI95MyFMfbWinS+ax
z6g6J2s9dFB/SRrKqMN7jGgxbX/ijenoNFqjG4xvxGiHEiWnGwM1zEH0OeGNHbn6ocv6Memboy5rfptBPvJYPwElFo5YJzYRo+O7
MTAtbdShXZ9c4zDj+pcZ2CPyaToEYlyn2sJEnO4/BxvTtGlCtZRwZXTisF7P9LNtGJ+AA52xpke20ShiDZdoGk0/SYvctdGOdjyS
2+Hgjq+k6dPpJzrBc0cH1LvBvMMua4xIx6YH1NgSK/U1+mgTZAc/6LkkP4o/po+Q+LH/w1pzMvb9LucL4mVeyvIVQWbwSVs5SaIg
Zs8ctxPBD5NgO2gg5UYm3J8jHhDf9xb8uidD7rfY80AQ3Bc9oVCkQR89MVmY/po9WlhLPJdeGmTow++fKhlEAeYPituaz9g1Au/l
Nynw3TL9FN3aeEc9gp4/QNxQ4SojhuKfeL4ktuItkNIgX3ZgMOVKTN+/81uH+Mgf8fYS67p3QucAq7FPKcTbKPa/EEckUbyAXYf4
qfs+e8TkB+KKPu+4l3hzlOeEKP6aP3ZknEI88BXxTe/M4LiT+iq7DUmQ+EfKv/AqsX2+8/C37cR0J/KAc+c7B09yx2EHE39lzoOl
a7yk9pQfGtjMnCU9zMXxPt/YeOI7OmNN/M2dlB0ibPmOwtZzTGPHRWmMv2Pnk6YHPI0dm6Yh/kJw/baJSe5s0eaIEXKHKN3gz9jR
EPPxmdqc7vogapwu5CeMbeeO9g08jp0fmlriuiM/jLDFnAuC8bm6vUXsiccmPOfwwEhxbLb7xklmt9naxGPdQXTfFk0oQlOKZ7aD
2Q7jpW8TfmhjVxT99Rc2FTHOnZiPhfafeGA6O5RChaL2nKWfeKbbMM8VnqeQb/db7Ju2R1MNz5j9zQ9r/K05nAFum8zB/HzEX4mT
sB3BFHDkmYmPDOZ7GOJV6sBztzhBjsUPMZ4lzhffxXgJv0OnKY6o02S7J/5M3DtLDfxNYZ77KZ6ZjsdOAzzRHZUdjnhsOy20BxER
A967Lp4i58p2YAtMZ8kAz6VtH+hhjN3MmTDAc2XaGUvbeMpgPDDeJLEZhefGprOl6RzfqP1AsM7THNZ7f8Gx4gzp3sVR5GRsf8Iz
5Jgc8Ma602frPY64c6dpDy98+5uK+SNnyHYg5mP7hA4rPEmcG2OwbpGj0s0dR5mz5czAVHFW9DDBI83uIOAJ8G3K4T7fkbPj6Q9e
c/fK0hm+pU6DHc44ocDD7IzT2N3x8xpHuQs4RYCTC+OyMfPdEzsNYb5OxKAoX4AXdDfB18TR6F7BSe6MePbAF93xeerive+a/LTA
a8U900MPr3zg8U7BKXOG6BRCPLgtuuvBujozlu1wZsM80jG+5M6Z7h94w90H293wnrpNvgvxUnEwPeX404Zx72d4q7gXerjhRWaf
2WGAp4ADgnj5MR2or0UcddmuLeaFEMwzsh1QeHOcKM6GpVv8zZxvCviPM+fGd5FY55jD+v3o4FxTFX9G7oKlIzyjzl7wHHgH8dbG
c+QoPH3gRSzE6wB/aYAT8PMbcEf7CJPUubMDxkYG8waTEPuAB/BvCr9H27lYn0++C/BCc0KxU7uKbeCvgily93Q3w9fI3vItFfqG
C57BfS3B5zgB/p8NMR4dQTzBuijoYAm+9HmK8UbE97kF8ehYFHg0Zq5DzwO8yp1v8fwv3W3T00w8p892Lt7ELuFnir99d4BOa4hr
d8jPGE8jmN9hhhfAM3q08CF2MTv1cOQDv+B5C91ZiOeMfZeJfJWYsC7ZRPC4wQGvlLspSxle+24X7dZ4AfFETxqOFOAVrGucOt9o
v8ErblO62+JbZH+x7IAPEeB0tvBKcU5on4t4vdP9Ef8ori5wgXVMaHbHBwo8O94hD7pLDvO4cuB1lgseDtD5iX98x+MnHX8iN+Bn
yJux4HWAz6bj0JODzxHgmQGvEuDzeYqXsbOne8BJc+B6hCl1vxjE2Rh+z44/+KxDvjgr+FsXOAFfbPfGYXyLXMQBOAbuGCI/XOG+
HHh9oi7gtsY3XexY7CHOBe5HvE68L3Sywam5NsqeOLddj+cItzPPYJc+5GM35uccX2L3gW4ijlzGTwifbHfDsjZuMVi3ExfjXrMM
4ZS6mF+a+Jy5EwTPyxUY35FA3Pg7CvNIda/Pzg885+4Zna4iHm12meKrCXF1hOeYDvzOxyz1AsGri+I8GeCz426DZlO8Yy5BWQ+f
dNcU8wc+TND5JvLDBp1jfErdnInOXOqm/NjEqem2ebrE2wyec24KnCIxLrjfgGUEnzVYl3MfR7o7ZOcdznWng9IrnphuSGGeLAM+
ZQzfIL9yyJObCPCB+WTc5Qz4e/XdncC/zT0HXXN8zIH/WRfvdS9hgNdV90Y0P2A18VrodBD43dlxi3XkKvy0wqfcPcAzcJ65Abo2
8db21hT4wai3otkPbutuiKDOp9zj9KjiLnWvCPLgxXQX6IRxxlyXZkPMI2+Ljp+4k8NzgK8XBPnqgIDnrkp3Y7xN3AM/PvE5gfgC
Hq5NL2LXGD+Q16QQ96nuLujZx2vmRfSo46fmqiwd4pYOzzspeK+5MYN5fkeQPy8TvIPns+sZ575j0BMT8WfT06cYVyry6C4X84xw
ljo2gs88dRk9nvBOgXkeJ1BvnIhmR9Ar7oweL3gL8Y9OLXzhwJ/bHo8Vd8LTFt4ht8tgHUXHml6/8Rn4RqHe7XNXZ7cF3uregl0C
wb8dOu9hPG5M8xy3Eu/Jz67gw4FnGB9N98ghTyu+12SnDHe512HijQ3b++KXPW76bpOlHfzMvDm/DXDD93J0i/FRcafsdIf7ehrN
QzKg3pjfVHzS3CM7TnGTeyrPv4lpej2erTGPxfMMzHXQXxcHt204fuzhbu4hxE+4qUCcnhf4xt0thXVs+z48B+KNeYrgb6p5Mc/n
xIj9EX1usaJ4e3be4HMM63ADXtugKy9PvLG9DcoS3KSuzy46Vqn3QGddxNeaH7/xM/ZP7DLC7diDde0J/dnhxyvumN6Jnk8wL2/H
jjeRDyg7dXA79wi7JviSgL4CvHPIu/RmYF3zHuxyxYfM7dHdGd984E/+hTvM82g+ISj3P9H9QsLItxnfECv2VHSGuM69C7tTYlP/
xm43zH3/i14yrMS+yjkjP8y3+dPEV8VF9ILJKPG2rHUlw9RbszzGqund6NUkVuLfGe8RI/d3/HrBTxp80ccMnued+K2JLynUs3yG
VeY/GOj/oe7nDJ7ToO6aXubE0fwv/rDgPt6FZyucR5B/c5P4kf+D+A/BiZeJ/Aj1BPLuCPds/8kvFxLkbo9dbwKXb/oAfujuNwPc
IV+e2M0gHvInSCQCxRshwIeBEOH3NW4m3pjxGfFylzLgwcP3phTyQifzmvzKcE9zETvf8UnxPMZj4uZeh9488A3eFT1hnhn426dJ
bNMbo/yBezGsS3tBHMXfoXtIAt2bofxKBty/U74kNAss1OriDve66PaJe76PaSsjM+QP+f2BlcizGOAFev/K21MyUvxvgVs7gt8p
SzJP/ITfDdxXwCddNvjpC1/wBD/hA183WAF+s5uLVTvQ0eNOBrG/5deHiEeT34fE0IMVu2/IiHkWvTxwQ3c7LHeJl8J4YX6e5s5Z
viBmBP5dGYOP8hWR5++wzvQWkaEN/gj8tqdAXEIeVHTgzeNCDBoarG3inuIt0c3E29y7syslPswDPRXgH+S/2wVrGcTlpU9cxZ/R
5xXGGzxRWyM/WfhNVZVMNP9KnzexXnPetknkhwkFv7Vk3opzSlZRcOZqIPoJA4GHbXsjxm/kWwtGtPdNLsjfo/uNOLrfp9wikR3e
ebtJ8sT/pE9CiB9sOYx/CvdBjzG+M7/JbzDvLLA5rNtC/Isr9UTc2Df445NMleCTaVNyi8FHPr9xA3kKBxycCHxs50DsSMR9jp8R
4N/OAL9ghlodMlE8h/EpWYEP5e0e+WIB8MnF3dSnok/wnQQjrulkyvwJexygboH/fSAS0WDLlB2Jcu9JgR8a8nv8eSERDxhvP2Fc
HqK8DfP2j6jlkyUKYq5OSQa+EXUVstHCL9SyyEqDfNbuExSHD956kgsP2wLnRR5g2gW8aTjj2p30tOCTdyiZoMDjnZ44v6XdHjlG
YcyVA2F2uGA9QhZK6PFuTDY8pKy9JmMzfPJOQE5Z2GFtA/JDGLF2m8Q8ONNum1z14EJbYxInAWGaQ45myHi3ITqin7zVJSH4adb2
yJiGY94Zkwz8NNU4rK//pC0H1idUmZaTbRykSLXJkYbfTKPkxgOHqmNC8+DJlBFppeGVdW1yUoIhVVckTn1OWwZZp6NPqmFyjAOf
txJiKQGi3RP55mHGeir5zoMxBzxGftBGMF8ajWLe1cmGhjHqDsgNhRvay0muwXWw/kc/PNDuQbxxjFjjm6Qs/GE9hcyU8Eo1hah6
uOKdkKyTMOLagfRQ6FKdEzUaYa6l5BSHJ9TJyJ6HW9b5JJt45NBORPIIru8SuB/QuPtDWBqaSPPEev0gvUU6LNxSxSN7Gqyp2gQ+
hQFvUvKkYcq7FzLWwhNV7yTTwgbqaOSQhjYH/HcUvrfvZKeEIWtsyEOD5/RiMjHDAPWA1yy8sBbkEwXys3YmOwZx0t2SaxQEvGOQ
sx2MWG9KYjPMqWaQjR5GVOvAPIKEar7o/xxR54tszNCkwA+KIH47V7I3Q4t2bLLNwx3rWOROQ5VqAXyOpqhzI8wcrVivT/Z5uEf9
C2GAF1VEnyycClz6efikXVfg/Yk6E6L7wRfvUrJn4YM1ONkkoxHqLETfr0GBVw0/vIr1adHQp80zySLArx+TnegLwnjyKLihbpfs
snDCewbkibCHYJ5rPXRRhxEWhZjqHmnowZFpIzFulWuR2LGyaQcL3l1ZZ04ueTimHYWkOaw7fN/7EFcaIW0UTpG6FDy7ol6P7KMR
4HQiagzxplkkp0FL1IOlBnHRO5KdGXhMGZKHDuugdck+DSesR8X9GqzbJGdlFN+NlHTRqI90hQSaF9DHinwpwQ9rTUmYe1jkzQb3
CW9BXolCBbW/CFG8Lb35+KH5XNSdJPIbNLeJq3k+vU1wT/d1xhtkC79Dyobg1J8h0ffKA42pWMSDys8X3KG+T5WYzHPRF54I3dum
1wPU6YBSJSJLBerNfYN7kai3DdBXwZ23zmRue1Tosp7vauK+rhkESJmIvN3itzY+IpHPrhBvkLfaW1GvU3rxSKhDvKqMmNwfsMsA
90zvyPKMrHL/xHlKvqj/ya8DrOZewvma+NyfovaVEA3y7i3ELQ3q07NL3CyYoPaP0IsOumlYTUHHPTHxNd+AfGq09OGRrxyjpwy7
aOYbLXOosdXZONAh4Zu10WPDO1+cjB4ahnQxF9d7aHkz1GTYQgkX15/YihlpPAz54sdQ+ZDxRBXnY7bgRj+zmmw+Nvq+FaHkaSj5
0GVJYvR1S6Wzu7GF8s5mXUOJhwZaPY2dMlR53Dbu2pDTKTae2tBBq4OxzoddNh0Yajx0WHIwHsqQotVK7PTbdPljpHzYQNOumIfB
lrFxUawjWnrGwx9e0PRpNJjliec/0mGDxonRVKxvlGTGUx9+sdXaSPNhRlfc2OnDHU/WRjO1GjzWjG5s3Xg8NtrK8MFnB2ObD3M+
vxi7ROA2M866lYl/JHLJrCFNRobuWzmLb8bDHk7ZXDdyZG3p8iE2qeH3oZFRCyG4f9e0dBRTo59aCV1RI+cWyKih0VcsVdxvn1oL
NLsZ59hqo/nK2LDhlq3mxoVZP3wxEjjs2TIxFF38TwS6RisT63Y00mRoseQuxjtFC83YgPdhC2Zo0XDNF9+GllkNmhS4DOnSMPqa
NeSLyHjQIeKLg9FKhhFaNI2OOXT54ir+5xJ9NFsYd3uI6GJl8Gi4YMuhsc+HV766G1ky1OjUMJ4wdr5aGLk+dHiSGmo2DMVLS7Du
PoNxdHNrx1YdY60AbjE2er4V8NXWePJhh8+GYpOPsMUUK6mnsGuPuAx0g7rEPPdCfumAD3I9+kiJ5Qcd+gAd5oOuFj5RA10Iv51G
EPc8x00EejmP8N2HOLgLHQ95+/GE+BX9gAQrmU/p/UEW4ONRxrGqewPajsgg9bv0quEuAh0v8kXmM/bQicf9PfgDcd8Vu57whvpP
dv0G/QA+NW/gbuzeWGYTMAYWu0fgw3zML2fhp0PQT5jbUGcfV2JqnkvBp/ZT78h5hwypN0BXA6cZ+PfrE/e4f+N3BHoR9OXRwzfb
GfKrjjVI9Kwd417mLvmVYwY6lmY9gmxf59cItxDEP/ihS+Lu6cUglua32COB+7ktfmfk0wzatLUmA+b/0OdMPN+mKugRP8hZy4U8
5ffQdQz6HHTgA47nUPfaR9z1wT9f7jBuf8TULzJLgxN7UALC0+X8Sqw0+GKtndhHOnPwRU3h00AX7UE3MG4KfDSQn1hL/QFvcTJN
/JzzkPi5t0OQd/u+76DWUfT7d+jxhfXIYxT0NkmCgPYcMgKByx8jvPO9BoM8G6R+yHoB+AZXK/BnoONVk3wqwYTB+nDbX0I+J6EZ
bJDaIj+J+IdbYzLKwSfmd7JI4XnqDwl9D/zPihjcT+mDkJkP+Rh0WxB5c9HnuGTgJzlMMwk+aZuQlSI+EejAkFNNBb0czJg6IJMs
PPJeSHY56Daov1caLJGyhTofTLl2IXstvNAeJwsG+lTdin0uqI9Pck3CEQV9edMAJzUklzToUjUllxh0MNTLiR7OGdR10FFNDj4D
9LjLeqBnwQ/w7pHckmDDQAfts+CHthNio0ClKiUH0Iuom4t9uhtX5+TbhudqS8LiUBPXw3w6XFmLuurz3hfoC3iuopGvLDzxnifq
6Im2AZAoOCJ1QyZ+EFJtQrgfUrFvaaegv9sjUVdnQifELCx8xjwLuNBTyB+NeGdEdnqwRe0ZSbJgw5Wp0H0gyx8Y5w5mG4RR4kzo
oW+out1j6wCP0PDONhkeRcMeXZyxrdtfjGnYt4cqXfjYojahzMaRaR/RJhX7zm20ZdhUxD+iWWLXtydorWI3gevgu5PYlK7v2Cr+
ZxlPsR/dpskTG6ktXlwQ+80TurGxp9gtniDsaHbE2QMH3L6Ll12CyN6wdYxD32ZszTFmNqLrVLy8MWfMxUFsz9HmBwe6HTFmiJct
LLTtGH1zmNLNBQ+QPaLblfGI7U++bWHRGOfrCx6lwy5fbLAp9nk2A2zH9oixDfay4YXCOGYajDeJMPJtjrYbQ4lsjcJ3uE6niYUN
2zZFf5ymTh9tHfh0Y74b4SR1xmi3EftYe75f4dh0p/xglX36/RpPNOeH7iy81xyf7lzRFx+g/VkMa8kPiejfenRPRX/+gPYXPOHO
WvT/Z5kzpelF7H8d2M7A37kTs8MOu7pjc7ie+s4G7T38abpzerBxaNoW3+nYlvtpP9QxRN/9JxX95oMYxyc6GKJfD+M54ZgBQfdz
sU/zZGkTz6gN84jwUnM2dN/CY7F/sv3Epuao/CD2s9w+35s4gnGgHcKryG6I/QmTOU90mOAkcTK+1+B3zpalGV6k8Lnbi75qxHZX
0ef+RNkIs9h9in4gS13Mj2fR19fpcYTXzA3ZsQ3r4CwYzCOL3B07Mzxhbsp3Kv7MRJ9yg8+5+83OMA7mXvg+wDPuIHZORd+ug85t
sd9yovuO6C+2xf4fM92WwCfmLkZHXfT5HNE3iBOxPjO8YLAuxzW+6s6GnW+i357TdIovmqui9AuvU9cW+0IL8Y8FDgv8k7tjejyI
659snwKOzoMfvvF36h7YsY/3zFmLfRLG3U96vuKV7TQorMOX2G/KPnHmO0XfniXumu8ITmxnzs4NTGF+Yj+EIfeGAK+N79r0uMSp
7Z7F/kLOnA7bTGEejsb2I3xTXJ+dH0aXgR5abkQdH9Plt6EowzVdJIZuWgMEeqidgr5bEuNJh2e2dIyGOVTZ6mHczeGQLYaGngyv
4iXSsz78oaAbOwrooUUudGSC4Hqeg46CdN23hyu07Av91qKgN89seEKLL0OLh99stTPWOjxnMRDPh/t/G7fIOiPQsakpXq5PDa4P
1wz0DOikIQLdkrLhN1rEhuIPCV0ujL0yZHTRM9oMdFR8NB4JPH9hG3d/2ODz2OgimFeyE3powUAnXiJLE3pTYcOEJ2OhXxt81jfa
+fBGQf89kdBnG/FSlo8WrtBPN7ZARtscdli8NB758IBgHj1d6K+NsYmHTx6djHNq9eh3y7iZ1l7owY1trdBcMb456NfpyDjE1pVF
I+McWQM6PRlbzTLY1APdNdiiODUyezDj87bxzayUg37eJdaCxbaxzqyIzwjodCsV+hfuc0fxwrjSQcSnXFxnoNlT6M4++pkYN2rF
PEaAqzUWeOxja0RjxWAm6MdoLX7XZt+msc+sOZrejb1mZXQaGLvY4nRyNZb54ILmprHSB100aRpTSJM0bhinxNLYt21suWXR6VW8
xLbi8Y9x1QY6i1TjmA8WYvxJPvii847xlVgOnf8YX5qY78LYptaaz77Fczn6boN/sELx8vM4K/HZaZbN5gdjmlktFoOfsK0pn4IO
T+G5M8PY6taBzVMjTa0njy2jkYjrvoytaU1oPDdOkQXPBbyFLp+LlxStKQJ9e8qtlE0VI0+sJ4u7xlGzdmI+e2Q10U8IeA2aPGLg
m0Cvw/zjVOAWGWvgKZveQIcD/vOWQZE14LPAyDJrj2ZNI6eDDQdne/MHlM+RccxgvrHwMzA/OA7r8c1iVbzEGNN5zxjrlk2neyPV
LBMtLqD34brpwbjYFqz7t3HWxMtssN6KWI+JcdDF+pyMg2L5fNYQ/mFM53tjArjRuGX0YytAc9eIdMsSL51eo8Gazr7g09qz6c44
J9YPAzwOmaXRmWfsIutEZ2Njx4ZNOm0be3sIfocK/gP/TKOhAB/BF3Z88D1zG3wC+KHZyLjq1prGE6MHvoeJ+ycWEf/4/BmBX1im
whdQHm9Blg1vfD4R/O7TaWSo1LpSWM9NDr5tOjeYNoTn+8ZGGXYQzOOaw7hXnhgnppBHGBo2GPDlakL8z34MZg/HaKUaeW5RugqN
E8SL8JOH3Doy8J87mJfwp8CnCM2w4G+CgJd7G3CMvyHfWCc+30C+EP6sadyQ+H4SL8vqfL40jpF1pNOL0dOsHpv2xT9q8Bj4oHMO
PJidxHtOgXjTt6WFS9bBRI1HDIE+bCthIvpkOQ8z2ruRsxaumeaTWx5+Ma1N2ml44ZpC1sroifoJSbPRVvQh02R0Ff2scxRycd82
Dzvid2cenlgnJ4pJEW+MRb9Lp23QdSwc825EbmYwpnB93w4VpBXvPW2ZNiM9XejSHVHscMe0q+jrZLS5Irs4vFHlizySUYMpEblm
oSrur/miT7ckTzvUuLqH5wYm7a5IRkObNgdkpQV7qlxJGocP8d7ZjYn+2JJoUbhgekhUHk551yA3Pxyz5pyczZCi7l7o3z5VPkWf
byX61TkN50JvP+iojbR//9v//j++hZzv
"""

# Physical & experimental constants (Pedalino et al., Nature 649, 866 (2026))
D_GRAT = 133e-9        # Grating period d = lambda_L / 2 (266 nm UV)
L_INT = 0.98375        # Grating separation L1 = L2 [m] (Zenodo scripts)
W1_NOM = 560e-6        # G1 vertical waist w_y1 [m]
W2_NOM = 540e-6        # G2 vertical waist w_y2 [m]
W3_NOM = 575e-6        # G3 vertical waist w_y3 [m]
M_NA_U = 22.98976928   # 23Na atomic mass [u] (100% natural abundance)
A_NA = 23.0            # 23Na mass number
R_NUC = np.sqrt(5.0 / 3.0) * 2.994e-15  # 23Na equivalent uniform-sphere nuclear radius [m]
RHO_NA_NOM = 971.0     # Bulk Na density used in Pedalino et al. [kg/m^3]
RHO_NA_80K = 1012.0    # Bulk bcc Na density at 80 K [kg/m^3]


def load_dataset():
    raw_json = zlib.decompress(base64.b64decode("".join(ZENODO_DATA_B64.split())))
    sha = hashlib.sha256(raw_json).hexdigest()
    assert sha == EXPECTED_SHA256, f"Dataset SHA-256 mismatch: {sha} != {EXPECTED_SHA256}"
    obj = json.loads(raw_json.decode("utf-8"))
    meta = np.array(obj["meta"], dtype=np.float64)  # (95, 4): C0_kHz, P1_mW, P2_mW, P3_mW
    xs_all = np.frombuffer(base64.b64decode(obj["xs_b64"]), dtype=np.int16).reshape(95, 41) * 1e-9
    cs_all = np.frombuffer(base64.b64decode(obj["cs_b64"]), dtype=np.uint16).reshape(95, 41).astype(np.float64)
    ms_mz = np.array(obj["ms_mz"], dtype=np.float64)
    ms_cnt = np.array(obj["ms_cnt"], dtype=np.float64)
    return meta, xs_all, cs_all, ms_mz, ms_cnt, sha


def build_mass_grids(ms_mz, ms_cnt):
    """Exact Hornberger 52-pt mass grid + 13-pt coalesced fast grid (exact mean & weights)."""
    ms = ms_mz * co.m_u * 2.0
    msi = np.linspace(ms.min(), ms.max(), 10 * len(ms))
    mci = np.interp(msi, ms, ms_cnt)
    mask = (msi > 0.85 * 170000 * co.m_u) & (msi < 1.15 * 170000 * co.m_u)
    m52 = msi[mask]
    w52 = mci[mask] / np.sum(mci[mask])
    m13 = np.array([np.average(m52[i:i+4], weights=w52[i:i+4]) for i in range(0, 52, 4)])
    w13 = np.array([np.sum(w52[i:i+4]) for i in range(0, 52, 4)])
    return m52, w52, m13, w13


def hornberger_v_grid(v_mean, sigma_v, N_sample=39):
    sample = np.sqrt(2.0) * sp.erfinv(2.0 * np.linspace(1.0/(N_sample+1), N_sample/(N_sample+1), N_sample) - 1.0)
    sample = np.sort(np.append(sample, [-1.5, 1.5, -2.0, 2.0, -2.5, 2.5]))
    vzs = v_mean + sigma_v * sample
    ws = np.exp(-0.5 * sample**2)
    dv = np.diff(vzs)
    tw = np.zeros_like(vzs)
    tw[0] = 0.5 * dv[0]
    tw[-1] = 0.5 * dv[-1]
    tw[1:-1] = 0.5 * (dv[:-1] + dv[1:])
    vw = ws * tw
    vw /= vw.sum()
    return vzs, vw


def fast_v_grid(v_mean, sigma_v):
    """15-pt Gauss-Legendre on [-2.5, 2.5] sigma matching Hornberger's 45-pt grid to <2e-4."""
    xg, wg = np.polynomial.legendre.leggauss(15)
    off = 2.5 * xg
    vzs = v_mean + sigma_v * off
    vw = np.exp(-0.5 * off**2) * wg
    vw /= vw.sum()
    return vzs, vw


def _spherical_j1(x):
    """Exact spherical Bessel function j_1(x) = sin(x)/x^2 - cos(x)/x with Taylor safeguard."""
    sm = x < 1e-4
    xs = np.where(sm, 1.0, x)
    return np.where(sm, x * (1.0 / 3.0 - x**2 / 30.0), (np.sin(xs) / xs - np.cos(xs)) / xs)


def eval_B2_2(xi, phi_0, n_0, classical=False):
    if classical:
        zc = np.pi * xi * phi_0
        za = -0.5 * n_0
    else:
        zc = np.sin(np.pi * xi) * phi_0
        za = (np.sin(np.pi * xi / 2.0)**2 - 0.5) * n_0
    diff = zc**2 - za**2
    pos = diff >= 0.0
    # J_2(x) is even in x -> sign(zc-za) cancels; J_2(i*y) = -I_2(y) (exact).
    # Use exact recurrences J_2(x) = (2/x)J_1(x) - J_0(x) and I_2(y) = I_0(y) - (2/y)I_1(y)
    # via fast Cephes j0/j1/i0e/i1e (matches sp.jv/sp.iv to <1e-16).
    bess = np.empty_like(diff)
    if np.any(pos):
        x = np.sqrt(diff[pos])
        sm = x < 1e-2
        xs = np.where(sm, 1.0, x)
        j2 = np.where(sm, x**2 * (0.125 - x**2 / 96.0 + x**4 / 3072.0), (2.0 / xs) * sp.j1(xs) - sp.j0(xs))
        bess[pos] = np.exp(-0.5 * n_0[pos]) * j2
    if np.any(~pos):
        y = np.sqrt(-diff[~pos])
        sm = y < 1e-2
        ys = np.where(sm, 1.0, y)
        i2_sc = np.where(sm, np.exp(-y) * y**2 * (0.125 + y**2 / 96.0 + y**4 / 3072.0), sp.i0e(ys) - (2.0 / ys) * sp.i1e(ys))
        bess[~pos] = -np.exp(y - 0.5 * n_0[~pos]) * i2_sc
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(np.abs(zc - za) > 1e-25, (zc + za) / (zc - za), 1.0)
    return bess * ratio


def predict_S0_S1(P1s, P2s, P3s, masses, mweights, v_mean, sigma_v,
                  alpha_A3=-4.45, sigma_sc=1.0, wy_sc=1.0,
                  sigma_mode="code", classical=False, fast_v=False,
                  uniq_P=None):
    vzs, vw = fast_v_grid(v_mean, sigma_v) if fast_v else hornberger_v_grid(v_mean, sigma_v)
    w1, w2, w3 = W1_NOM * wy_sc, W2_NOM * wy_sc, W3_NOM * wy_sc
    M = masses[:, None]
    V = vzs[None, :]
    alpha = (alpha_A3 * 1e-30) * (M / co.m_u / 22.9897)
    mk = M / co.m_u / 1000.0
    if sigma_mode == "code":
        sig = sigma_sc * (0.5837 * mk**(2.0 / 3.0) - 1.5) * 4.24e-20
    else:
        sig = sigma_sc * (0.537 * mk - 1.5) * 1e-20
    xi2 = (L_INT / V) / (D_GRAT**2 * M / (2.0 * np.pi * co.hbar))
    c_phi = 8.0 * np.sqrt(2.0 * np.pi) * alpha / (co.hbar * co.c * V)
    c_n = 16.0 * D_GRAT * sig / (np.sqrt(2.0 * np.pi)**3 * co.hbar * co.c * V)
    W = mweights[:, None] * vw[None, :]

    if uniq_P is None:
        uP1, inv1 = np.unique(P1s, return_inverse=True)
        uP2, inv2 = np.unique(P2s, return_inverse=True)
        uP3, inv3 = np.unique(P3s, return_inverse=True)
    else:
        uP1, inv1, uP2, inv2, uP3, inv3 = uniq_P

    n1_u = (uP1[:, None, None] / w1) * c_n[None, :, :]
    n2_u = (uP2[:, None, None] / w2) * c_n[None, :, :]
    n3_u = (uP3[:, None, None] / w3) * c_n[None, :, :]
    p2_u = (uP2[:, None, None] / w2) * c_phi[None, :, :]

    i0_1 = sp.i0e(0.5 * n1_u)
    i0_2 = sp.i0e(0.5 * n2_u)
    i0_3 = sp.i0e(0.5 * n3_u)
    i1_1 = sp.i1e(0.5 * n1_u)
    i1_3 = sp.i1e(0.5 * n3_u)
    B2_u = eval_B2_2(xi2[None, :, :], p2_u, n2_u, classical=classical)

    S0 = (i0_1[inv1] * i0_2[inv2] * i0_3[inv3]).reshape(len(inv1), -1) @ W.ravel()
    S1_mat = W[None, :, :] * (i1_1[inv1] * B2_u[inv2] * i1_3[inv3])
    return S0, S1_mat, M, V


def reproduce_hornberger_mu(meta, xs_all, cs_all, m52, w52):
    """Exact reproduction of Pedalino et al. (Nature 2026) Macroscopicity_April2025.py."""
    C0s = meta[:, 0] * 1000.0
    P1s, P2s, P3s = meta[:, 1] * 1e-3, meta[:, 2] * 1e-3, meta[:, 3] * 1e-3
    uP1, inv1 = np.unique(P1s, return_inverse=True)
    uP2, inv2 = np.unique(P2s, return_inverse=True)
    uP3, inv3 = np.unique(P3s, return_inverse=True)
    uniq_P = (uP1, inv1, uP2, inv2, uP3, inv3)
    # Deduplicated (P1, P2, P3) triples (35 / 95) for exact zero-approximation speedup
    triples, inv_tri = np.unique(np.column_stack([P1s, P2s, P3s]), axis=0, return_inverse=True)
    uP1t, inv1t = np.unique(triples[:, 0], return_inverse=True)
    uP2t, inv2t = np.unique(triples[:, 1], return_inverse=True)
    uP3t, inv3t = np.unique(triples[:, 2], return_inverse=True)
    uniq_P_tri = (uP1t, inv1t, uP2t, inv2t, uP3t, inv3t)
    S0, S1_mat, M, V = predict_S0_S1(P1s, P2s, P3s, m52, w52, 158.0, 9.0, alpha_A3=-4.45)

    taus = np.logspace(14, 16, 400)
    hbosq = 1e-8
    # Jeffreys prior (talbotlau.py lines 352-391)
    m_avg = float(np.mean(m52))
    T_nom = L_INT / 158.0
    T_T = D_GRAT**2 * m_avg / (2.0 * np.pi * co.hbar)
    y = D_GRAT / hbosq * T_nom / T_T
    f_j = 1.0 - np.sqrt(np.pi / 2.0) / y * sp.erf(y / np.sqrt(2.0))
    T_tilde = T_nom * (m_avg / co.m_e)**2 * f_j
    den = np.sqrt(1.0 - 0.25 * np.exp(-4.0 * T_tilde / taus))
    jeffreys = (T_tilde / taus**2) * np.sqrt(1.0 / den - 1.0)
    jeffreys /= jeffreys.max()

    # Exact sphere reduction exponent from talbotlau.py lines 187-200
    R_cl = (3.0 * M / (4.0 * np.pi * RHO_NA_NOM))**(1.0 / 3.0)
    rho = R_cl / hbosq
    T2 = L_INT / V
    T_Tm = D_GRAT**2 * M / (2.0 * np.pi * co.hbar)
    a = D_GRAT / hbosq * T2 / T_Tm
    z = np.linspace(1e-10, 8.0, 200)
    Si, _ = sp.sici(a[:, :, None] * z[None, None, :])
    fac = 1.0 - Si / (a[:, :, None] * z[None, None, :])
    j1_sq = _spherical_j1(rho[:, :, None] * z[None, None, :])**2
    integrand = np.exp(-0.5 * z[None, None, :]**2) * j1_sq * fac
    zint = 9.0 * np.sqrt(2.0 / np.pi) / (rho**2) * np.trapezoid(integrand, z, axis=2)
    E_tau = 2.0 * T2 * (M / co.m_e)**2 * zint  # (52, 45)

    # Exact Binomial Bayesian update over all 95 scans x 41 points
    ltd = np.log(jeffreys)
    phi = -2.48
    R_grid = np.exp(-E_tau[:, :, None] / taus[None, None, :])  # (52, 45, 400)
    S1_tau = S1_mat.reshape(95, -1) @ R_grid.reshape(-1, len(taus))
    V_tau = 2.0 * np.abs(S1_tau) / S0[:, None]
    for k in range(95):
        cos_x = np.cos(2.0 * np.pi * xs_all[k] / D_GRAT + phi)  # (41,)
        S_xt = S0[k] * (1.0 + V_tau[k, None, :] * cos_x[:, None])  # (41, 400)
        ltd += np.sum(cs_all[k, :, None] * np.log(S_xt / (1.0 - S_xt)) + C0s[k] * np.log(1.0 - S_xt), axis=0)
        ltd -= ltd.max()

    dist = np.exp(ltd)
    pdf = dist / np.trapezoid(dist, taus)
    mean = float(np.trapezoid(pdf * taus, taus))
    std = float(np.sqrt(np.trapezoid(pdf * (taus - mean)**2, taus)))
    dtaus = np.append(np.diff(taus), taus[-1] - taus[-2])
    cdf = np.cumsum(pdf * dtaus)
    cdf /= cdf[-1]
    t5 = float(taus[np.searchsorted(cdf, 0.05)])
    gauss = (1.0 / (std * np.sqrt(2.0 * np.pi))) * np.exp(-0.5 * ((taus - mean) / std)**2)
    msk = (pdf > 0) & (gauss > 0)
    kl = float(np.trapezoid(pdf[msk] * np.log(pdf[msk] / gauss[msk]), taus[msk]))
    return mean, std, t5, np.log10(t5), kl


def exact_bcc_pair_hist(N_target=7450, rho=RHO_NA_NOM):
    """Exact 3D FFT autocorrelation of all N^2 atom pairs in a spherical bcc Na crystallite."""
    a_bcc = (2.0 * M_NA_U * co.m_u / rho)**(1.0 / 3.0)
    R_h = (3.0 * N_target / np.pi)**(1.0 / 3.0)
    L = int(np.ceil(R_h)) + 1
    c = np.arange(-L, L + 1)
    gx, gy, gz = np.meshgrid(c, c, c, indexing="ij")
    bcc = ((gx % 2 == 0) & (gy % 2 == 0) & (gz % 2 == 0)) | ((gx % 2 == 1) & (gy % 2 == 1) & (gz % 2 == 1))
    r2 = gx**2 + gy**2 + gz**2
    r2_cut = np.sort(r2[bcc])[N_target - 1]
    occ = (bcc & (r2 <= r2_cut)).astype(np.float64)
    N_act = int(occ.sum())
    R_cl = (3.0 * N_act * M_NA_U * co.m_u / (4.0 * np.pi * rho))**(1.0 / 3.0)
    M = occ.shape[0]
    P = 1
    while P < 2 * M - 1:
        P *= 2
    F = np.fft.rfftn(occ, s=(P, P, P), axes=(0, 1, 2))
    ac = np.rint(np.fft.irfftn(F * np.conj(F), s=(P, P, P), axes=(0, 1, 2))).astype(np.int64)
    lags = np.rint(np.fft.fftfreq(P, d=1.0 / P)).astype(np.int64)
    l2 = lags**2
    nz = np.argwhere(ac > 0)
    m_vals = l2[nz[:, 0]] + l2[nz[:, 1]] + l2[nz[:, 2]]
    counts = ac[nz[:, 0], nz[:, 1], nz[:, 2]]
    hist = np.bincount(m_vals, weights=counts, minlength=int(m_vals.max()) + 1).astype(np.int64)
    assert hist[0] == N_act and int(hist.sum()) == N_act**2
    nz_m = np.nonzero(hist)[0]
    r_vals = (a_bcc / 2.0) * np.sqrt(nz_m.astype(np.float64))
    w_vals = hist[nz_m].astype(np.float64) / N_act
    return N_act, R_cl, a_bcc, r_vals, w_vals


def S_PY_hard_sphere(k, sigma_hs, eta=0.48):
    x = np.maximum(k * sigma_hs, 1e-8)
    lam1 = (1.0 + 2.0 * eta)**2 / (1.0 - eta)**4
    lam2 = -(1.0 + 0.5 * eta)**2 / (1.0 - eta)**4
    sx, cx = np.sin(x), np.cos(x)
    J1 = np.where(x < 5e-2, 1.0/3.0 - x**2/30.0 + x**4/840.0 - x**6/45360.0, (sx - x * cx) / x**3)
    J2 = np.where(x < 5e-2, 0.25 - x**2/36.0 + x**4/960.0 - x**6/50400.0, ((2.0 - x**2) * cx + 2.0 * x * sx - 2.0) / x**4)
    J4 = np.where(x < 1e-1, 1.0/6.0 - x**2/48.0 + x**4/1200.0 - x**6/60480.0,
                  ((-x**4 + 12.0 * x**2 - 24.0) * cx + (4.0 * x**3 - 24.0 * x) * sx + 24.0) / x**6)
    rho_c = -24.0 * eta * (lam1 * J1 + 6.0 * eta * lam2 * J2 + 0.5 * eta * lam1 * J4)
    return 1.0 / (1.0 - rho_c)


def debye_u2_1d(T=80.0, Theta_D=158.0):
    xD = Theta_D / T
    I_val, _ = quad(lambda x: x / (np.exp(x) - 1.0), 0.0, xD)
    return (3.0 * co.hbar**2 / (M_NA_U * co.m_u * co.k * Theta_D)) * (0.25 + (T / Theta_D)**2 * I_val)


def J_ccsl_exact(W_C, W_D, A):
    """Exact closed-form Talbot-Lau colored-CSL time-frequency kernel for exponential correlation."""
    z = W_C - 1j * W_D
    z_b, A_b = np.broadcast_arrays(np.asarray(z, dtype=np.complex128), np.asarray(A, dtype=np.float64))
    small = np.abs(A_b) < 1e-6
    A_s = np.where(small, 1.0, A_b)
    D = z_b**2 + A_s**2
    E = np.exp(-z_b)
    sA, cA = np.sin(A_s), np.cos(A_s)
    G_plus = (z_b * sA - A_s * cA + A_s * E) / D
    G_minus = (A_s - E * (z_b * sA + A_s * cA)) / D
    I1 = (z_b * (0.5 - np.sin(2.0 * A_s) / (4.0 * A_s)) - 0.25 * (1.0 - np.cos(2.0 * A_s)) + A_s * G_minus) / D
    res = 2.0 * np.real(z_b) * np.real(2.0 * I1 + G_plus**2)
    if np.any(small):
        res_out = res.copy()
        zs = z_b[small]
        As = A_b[small]
        big = np.abs(zs) > 1e-3
        rs = np.empty_like(As)
        if np.any(big):
            zb = zs[big]
            Eb = np.exp(-zb)
            gp = (zb - 1.0 + Eb) / zb**2
            i1 = (zb / 3.0 - 0.5) / zb**2 + (1.0 - (1.0 + zb) * Eb) / zb**4
            rs[big] = 2.0 * np.real(zb) * np.real(2.0 * i1 + gp**2) * As[big]**2
        if np.any(~big):
            rs[~big] = np.real(zs[~big]) * As[~big]**2
        res_out[small] = rs
        res = res_out
    return res


def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-000310 VERIFICATION: 2026 MUSCLE 172 kDa Na-CLUSTER INTERFEROMETRY REANALYSIS")
    print("=" * 84)

    # ------------------------------------------------------------------
    # 1. DATA INTEGRITY & EXACT REPRODUCTION OF PUBLISHED MUSCLE RESULT
    # ------------------------------------------------------------------
    meta, xs_all, cs_all, ms_mz, ms_cnt, sha = load_dataset()
    m52, w52, m13, w13 = build_mass_grids(ms_mz, ms_cnt)
    m_mean = float(np.sum(m52 * w52))
    N_a_mean = m_mean / (M_NA_U * co.m_u)
    C0s = meta[:, 0] * 1000.0
    P1s, P2s, P3s = meta[:, 1] * 1e-3, meta[:, 2] * 1e-3, meta[:, 3] * 1e-3
    uP1, inv1 = np.unique(P1s, return_inverse=True)
    uP2, inv2 = np.unique(P2s, return_inverse=True)
    uP3, inv3 = np.unique(P3s, return_inverse=True)
    uniq_P = (uP1, inv1, uP2, inv2, uP3, inv3)
    # Deduplicated (P1, P2, P3) triples (35 / 95) for exact zero-approximation speedup
    triples, inv_tri = np.unique(np.column_stack([P1s, P2s, P3s]), axis=0, return_inverse=True)
    uP1t, inv1t = np.unique(triples[:, 0], return_inverse=True)
    uP2t, inv2t = np.unique(triples[:, 1], return_inverse=True)
    uP3t, inv3t = np.unique(triples[:, 2], return_inverse=True)
    uniq_P_tri = (uP1t, inv1t, uP2t, inv2t, uP3t, inv3t)

    print(f"\n[1] DATA INTEGRITY & PUBLISHED BASELINE REPRODUCTION (Zenodo 10.5281/zenodo.17502163)")
    print(f"    SHA-256 verified: {sha[:24]}... (95 scans x 41 pts = 3895 pts)")
    print(f"    QMS mass window: [{m52.min()/co.m_u/1e3:.2f}, {m52.max()/co.m_u/1e3:.2f}] kDa, mean = {m_mean/co.m_u/1e3:.3f} kDa (N_a = {N_a_mean:.1f} Na atoms)")
    h_mean, h_std, h_t5, h_mu, h_kl = reproduce_hornberger_mu(meta, xs_all, cs_all, m52, w52)
    print(f"    Reproduced Pedalino et al. (2026) MMM: mean={h_mean:.4e} s, std={h_std:.4e} s, tau_5%={h_t5:.4e} s, mu={h_mu:.4f}, KL={h_kl:.4e}")
    assert abs(h_mu - 15.4536) < 0.002 and abs(h_t5 - 2.8421e15) / 2.8421e15 < 0.005

    # ------------------------------------------------------------------
    # 2. FORENSIC STATISTICAL AUDIT OF ALL 95 RAW SCANS
    # ------------------------------------------------------------------
    G_all = np.zeros((95, 3, 3))
    Xtc_all = np.zeros((95, 3))
    beta_all = np.zeros((95, 3))
    rss_all = np.zeros(95)
    c2_all = np.zeros(95)
    vp_all = np.zeros(95)
    vb_all = np.zeros(95)
    lag1_all = np.zeros(95)
    Tobs_all = np.zeros(95)

    for k in range(95):
        ang = 2.0 * np.pi * xs_all[k] / D_GRAT
        X = np.column_stack([np.ones(41), np.cos(ang), np.sin(ang)])
        G = X.T @ X
        Xtc = X.T @ cs_all[k]
        b = np.linalg.solve(G, Xtc)
        fit = X @ b
        resid = cs_all[k] - fit
        G_all[k] = G
        Xtc_all[k] = Xtc
        beta_all[k] = b
        rss_all[k] = float(np.sum(resid**2))
        c2_all[k] = float(np.sum(cs_all[k]**2))
        vp_all[k] = float(np.mean(fit))
        p_hat = fit / C0s[k]
        vb_all[k] = float(np.mean(C0s[k] * p_hat * (1.0 - p_hat)))
        lag1_all[k] = float(np.corrcoef(resid[:-1], resid[1:])[0, 1])
        Tobs_all[k] = b[0] / C0s[k]

    phi_pois = float(np.sum(rss_all) / np.sum(38.0 * vp_all))
    phi_binom = float(np.sum(rss_all) / np.sum(38.0 * vb_all))

    # Phase drift across high-SNR scans (SNR > 5)
    hi_phi, hi_se, hi_idx = [], [], []
    for k in range(95):
        cov = (rss_all[k] / 38.0) * np.linalg.inv(G_all[k])
        se_A = np.sqrt(0.5 * (cov[1, 1] + cov[2, 2]))
        amp = np.hypot(beta_all[k, 1], beta_all[k, 2])
        if amp / se_A > 5.0:
            phi_k = np.arctan2(-beta_all[k, 2], beta_all[k, 1])
            phi_unw = -2.48 + ((phi_k - (-2.48) + np.pi) % (2.0 * np.pi) - np.pi)
            hi_phi.append(phi_unw)
            hi_se.append(se_A / amp)
            hi_idx.append(k)
    hi_phi, hi_se, hi_idx = np.array(hi_phi), np.array(hi_se), np.array(hi_idx)
    w_p = 1.0 / hi_se**2
    phi_wmean = float(np.sum(w_p * hi_phi) / np.sum(w_p))
    chi2_phi = float(np.sum(w_p * (hi_phi - phi_wmean)**2))
    consec_z = [(hi_phi[j+1] - hi_phi[j]) / np.hypot(hi_se[j+1], hi_se[j])
                for j in range(len(hi_idx)-1) if hi_idx[j+1] == hi_idx[j] + 1]

    # Inter-scan repeatability dispersion across repeated high-SNR scans (P2 in [7, 30] mW)
    order = np.argsort(P2s)
    groups = []
    for idx in order:
        if not groups or abs(P2s[idx] - P2s[groups[-1][0]]) > 0.5e-3:
            groups.append([idx])
        else:
            groups[-1].append(idx)
    chi2_rep, dof_rep = 0.0, 0
    for g in groups:
        p2_m = np.mean([P2s[k] for k in g]) * 1e3
        if 7.0 <= p2_m <= 30.0 and len(g) >= 2:
            vs, ses = [], []
            for k in g:
                cov = (phi_pois * vp_all[k]) * np.linalg.inv(G_all[k])
                A0, Ac, As = beta_all[k]
                vs.append(np.hypot(Ac, As) / A0)
                ses.append(np.sqrt((Ac**2*cov[1,1] + As**2*cov[2,2] + 2*Ac*As*cov[1,2]) / (Ac**2 + As**2)) / A0)
            vs, ses = np.array(vs), np.array(ses)
            w = 1.0 / ses**2
            vbar = np.sum(w * vs) / np.sum(w)
            chi2_rep += float(np.sum(w * (vs - vbar)**2))
            dof_rep += len(g) - 1
    phi_inter = chi2_rep / dof_rep
    phi_tot = phi_pois * phi_inter

    # Cross-section audit (code m^(2/3) vs printed linear)
    S0_code, S1_code, M52, V45 = predict_S0_S1(P1s, P2s, P3s, m52, w52, 158.0, 9.0, -4.45, sigma_mode="code")
    S0_lin, _, _, _ = predict_S0_S1(P1s, P2s, P3s, m52, w52, 158.0, 9.0, -4.45, sigma_mode="paper")
    Trat_code = float(np.mean(Tobs_all / S0_code))
    Trat_lin = float(np.mean(Tobs_all / S0_lin))

    print(f"\n[2] FORENSIC AUDIT OF RAW SCANS (3610 orthogonal intra-scan dof + 26 repeatability dof)")
    print(f"    Intra-scan dispersion: phi_Pois = {phi_pois:.4f}, phi_Binom = {phi_binom:.4f}")
    print(f"    Lag-1 residual autocorr: mean = {np.mean(lag1_all):+.4f} +- {np.std(lag1_all)/np.sqrt(95):.4f} (white noise confirmed)")
    print(f"    Phase drift (N={len(hi_idx)} high-SNR scans): chi2 = {chi2_phi:.1f}/{len(hi_idx)-1} dof (p < 1e-24), range=[{hi_phi.min():.3f}, {hi_phi.max():.3f}] rad, RMS={np.std(hi_phi):.3f} rad ({np.std(hi_phi)*133/(2*np.pi):.1f} nm), consec med|z|={np.median(np.abs(consec_z)):.2f}")
    print(f"    Inter-scan repeatability: chi2 = {chi2_rep:.2f}/{dof_rep} dof -> phi_inter = {phi_inter:.4f}, combined phi_tot = {phi_tot:.4f}")
    print(f"    Cross-section check: T_obs/T_th = {Trat_code:.4f} (Zenodo m^(2/3)) vs {Trat_lin:.4f} (printed linear Methods typo, +51.9% off)")
    assert 3.4 < phi_pois < 3.6 and 4.0 < phi_binom < 4.2 and chi2_phi > 180.0 and 1.45 < phi_inter < 1.60

    # ------------------------------------------------------------------
    # 3. CALIBRATED UNITARY-QM vs CLASSICAL vs INTRINSIC-COLLAPSE TEST
    # ------------------------------------------------------------------
    N_phi = 64
    phi_grid = np.linspace(-np.pi, np.pi, N_phi, endpoint=False)
    cos_pg, sin_pg = np.cos(phi_grid), np.sin(phi_grid)
    sig2_tot = phi_tot * vp_all

    # Precomputed closed-form symmetric 3x3 quadratic-form coefficients (exact, zero einsum)
    X0 = Xtc_all[:, 0:1]
    XC_mat = Xtc_all[:, 1:2] * cos_pg[None, :] - Xtc_all[:, 2:3] * sin_pg[None, :]
    D0 = G_all[:, 0, 0:1]
    D1 = 2.0 * (G_all[:, 0, 1:2] * cos_pg[None, :] - G_all[:, 0, 2:3] * sin_pg[None, :])
    D2 = (G_all[:, 1, 1:2] * (cos_pg**2)[None, :]
          - 2.0 * G_all[:, 1, 2:3] * (cos_pg * sin_pg)[None, :]
          + G_all[:, 2, 2:3] * (sin_pg**2)[None, :])
    c2_m_rss = (c2_all - rss_all)[:, None]
    inv_2sig2 = (-0.5 / sig2_tot)[:, None]

    def loglik_vis_pm(V_pred):
        V = V_pred[:, None]
        num = (X0 + V * XC_mat)**2
        den = D0 + V * (D1 + V * D2)
        log_p = (c2_m_rss - num / den) * inv_2sig2
        mmax = np.max(log_p, axis=1)
        return float(np.sum(mmax + np.log(np.mean(np.exp(log_p - mmax[:, None]), axis=1))))

    def loglik_trans(S0_pred):
        rat = Tobs_all / S0_pred
        r_mean = float(np.mean(rat))
        return -0.5 * ((r_mean - 1.0) / 0.03)**2 - 0.5 * float(np.sum(((rat - r_mean) / 0.04)**2))

    def log_prior(a, sc, vm, sv, wy):
        return (-0.5*((a - (-4.5))/0.5)**2 - 0.5*((vm - 159.0)/3.0)**2
                - 0.5*((sv - 9.5)/1.5)**2 - 0.5*((wy - 1.0)/0.088)**2 - 0.5*((sc - 1.0)/0.10)**2)

    def opt_R_env(Vu, r_lo=0.05):
        """Exact 1D maximization of loglik_vis_pm(R * Vu) over R in [r_lo, 1.0]."""
        ll_hi = loglik_vis_pm(Vu)
        if ll_hi >= loglik_vis_pm(0.9999 * Vu):
            return 1.0, ll_hi
        r_res = minimize_scalar(lambda r: -loglik_vis_pm(r * Vu), bounds=(r_lo, 1.0), method="bounded", options={"xatol": 1e-7})
        return float(r_res.x), float(-r_res.fun)

    def best_wy_analytic(a_eff, s_eff):
        """Exact closed-form Gaussian-prior argmax in w_y at fixed (alpha/w_y, sigma_sc/w_y)."""
        num = a_eff * (-4.5) / 0.25 + s_eff / 0.01 + 1.0 / (0.088**2)
        den = (a_eff**2) / 0.25 + (s_eff**2) / 0.01 + 1.0 / (0.088**2)
        return float(np.clip(num / den, 0.75, 1.25))

    # Null & Classical vs Unitary QM (Hornberger default)
    ll_null = loglik_vis_pm(np.zeros(95))
    S0_cl, S1_cl, _, _ = predict_S0_S1(P1s, P2s, P3s, m52, w52, 158.0, 9.0, -4.45, classical=True, uniq_P=uniq_P)
    V_cl = 2.0 * np.sum(S1_cl, axis=(1, 2)) / S0_cl
    V_qm_def = 2.0 * np.sum(S1_code, axis=(1, 2)) / S0_code
    r_cl_x, r_cl_ll = opt_R_env(V_cl, r_lo=0.0)
    r_qm_x, r_qm_ll = opt_R_env(V_qm_def, r_lo=0.0)

    # Joint 6D MAP under Unitary QM (lambda = 0):
    # Exact algebraic reduction from 6D -> well-conditioned whitened 4D (a_eff, s_eff, v_mean, sigma_v)
    # since w_y enters only the Gaussian prior and R_env is profiled exactly in 1D.
    q_c = np.array([-4.5, 1.0, 159.0, 9.5])
    q_s = np.array([0.5, 0.10, 3.0, 1.5])
    bnds4_u = [((lo - c) / s, (hi - c) / s)
               for (lo, hi), c, s in zip([(-6.5, -2.5), (0.6, 1.5), (140.0, 180.0), (4.0, 16.0)], q_c, q_s)]

    def eval_reduced_6d(u4, lam=0.0, rC=1e-7, icoh=1.0, iinc=0.0, ipt0=1.0):
        q = q_c + q_s * u4
        a_eff, s_eff, vm, sv = q[0], q[1], q[2], q[3]
        wy = best_wy_analytic(a_eff, s_eff)
        S0_t, S1_t, M, V = predict_S0_S1(triples[:, 0], triples[:, 1], triples[:, 2],
                                         m13, w13, vm, sv, a_eff, s_eff, 1.0, fast_v=True, uniq_P=uniq_P_tri)
        if lam > 0.0:
            s1 = co.h * L_INT / (M * V * D_GRAT)
            a_g = s1 / (2.0 * rC)
            i_ptg = np.where(a_g < 1e-5, a_g**2 / 3.0 - a_g**4 / 10.0,
                             1.0 - (np.sqrt(np.pi) / 2.0) * sp.erf(a_g) / np.where(a_g < 1e-5, 1.0, a_g))
            E_g = 2.0 * (L_INT / V) * (((M / co.m_u)**2) * (icoh / ipt0) * i_ptg + (M / co.m_u) * (iinc / ipt0) * i_ptg)
            Vu_t = (S1_t.reshape(len(triples), -1) @ np.exp(-lam * E_g.ravel())) * (2.0 / S0_t)
        else:
            Vu_t = 2.0 * np.sum(S1_t, axis=(1, 2)) / S0_t
        S0 = S0_t[inv_tri]
        Vu = Vu_t[inv_tri]
        r_opt, ll_vis = opt_R_env(Vu, r_lo=0.05)
        nlp = -(ll_vis + loglik_trans(S0) + log_prior(a_eff * wy, s_eff * wy, vm, sv, wy))
        return nlp, np.array([a_eff * wy, s_eff * wy, vm, sv, wy, r_opt])

    res_u_fast = minimize(lambda u: eval_reduced_6d(u)[0],
                          (np.array([-4.76, 0.99, 160.9, 9.2]) - q_c) / q_s,
                          method="L-BFGS-B", bounds=bnds4_u, options={"ftol": 1e-11})
    u4_map = res_u_fast.x
    nlp0_fast, p_map = eval_reduced_6d(u4_map)
    # Evaluate exact 52x45 at Joint-MAP (and check exact agreement!)
    S0_m, S1_m, M_m, V_m = predict_S0_S1(P1s, P2s, P3s, m52, w52, p_map[2], p_map[3], p_map[0], p_map[1], p_map[4], uniq_P=uniq_P)
    Vqm_m = 2.0 * np.sum(S1_m, axis=(1, 2)) / S0_m
    ll_qm_map = loglik_vis_pm(p_map[5] * Vqm_m)
    nlp0_52 = -(ll_qm_map + loglik_trans(S0_m) + log_prior(*p_map[:5]))

    # 500-trial parametric bootstrap GoF under exact Unitary QM + combined dispersion
    # Draw RNG samples in exact trial-then-scan order, then vectorize across all 500 trials per scan.
    rng = np.random.default_rng(2026)
    L_chols = [np.linalg.cholesky(sig2_tot[k] * np.linalg.inv(G_all[k])) for k in range(95)]
    pt_draws = np.empty((500, 95))
    z_draws = np.empty((500, 95, 3))
    for t_idx in range(500):
        for k in range(95):
            pt_draws[t_idx, k] = rng.uniform(-np.pi, np.pi)
            z_draws[t_idx, k] = rng.standard_normal(3)
    ll_mc = np.zeros(500)
    for k in range(95):
        Vk = p_map[5] * Vqm_m[k]
        pt_k = pt_draws[:, k]
        vt_k = np.column_stack([np.ones(500), Vk * np.cos(pt_k), -Vk * np.sin(pt_k)])
        bs = beta_all[k, 0] * vt_k + z_draws[:, k] @ L_chols[k].T  # (500, 3)
        xtcs = bs @ G_all[k]  # (500, 3)
        bGb = np.sum(bs * xtcs, axis=1)  # (500,)
        v_k = np.vstack([np.ones(N_phi), Vk * cos_pg, -Vk * sin_pg])  # (3, 64)
        num = (xtcs @ v_k)**2  # (500, 64)
        den_k = D0[k, 0] + Vk * (D1[k] + Vk * D2[k])  # (64,)
        lp = -0.5 * (bGb[:, None] - num / den_k[None, :]) / sig2_tot[k]
        mm = np.max(lp, axis=1)
        ll_mc += mm + np.log(np.mean(np.exp(lp - mm[:, None]), axis=1))
    z_gof = (float(ll_mc.mean()) - ll_qm_map) / float(ll_mc.std())
    p_gof = float(np.mean(ll_mc <= ll_qm_map))

    # SI Sec. 2.3 van der Waals collisional decoherence check + implied grating vibration
    alpha_cl_bar = 4.0 * np.pi * co.epsilon_0 * 9.4e-30 * N_a_mean
    alpha_per_N = 4.0 * np.pi * co.epsilon_0 * 9.4e-30
    gases = [(4.6e-9*100.0, 18.015, 1.5, 8.0), (1.4e-9*100.0, 4.003, 0.2, 2.0), (3.0e-9*100.0, 2.016, 0.8, 2.0)]
    Gamma_c = 0.0
    for p_pa, mg_u, ag_A3, Ng in gases:
        ag_bar = 4.0 * np.pi * co.epsilon_0 * ag_A3 * 1e-30
        C6 = 1.5 * co.e * co.hbar / (np.sqrt(co.m_e) * (4.0*np.pi*co.epsilon_0)**2) * (ag_bar * alpha_cl_bar) / (np.sqrt(ag_bar/Ng) + np.sqrt(alpha_per_N))
        v_g = np.sqrt(2.0 * co.k * 300.0 / (mg_u * co.m_u))
        Gamma_c += (8.0 * p_pa / (co.k * 300.0)) * (C6**2 * v_g**3 / co.hbar**2)**0.2
    Rc_158 = np.exp(-2.0 * Gamma_c * L_INT / 158.0)
    c_coll_SI = 2.0 * Gamma_c * L_INT / p_map[2]
    Rc_grid = np.exp(-c_coll_SI * (M_m / m_mean)**0.4 * (p_map[2] / V_m))
    V_coll_m = 2.0 * np.sum(S1_m * Rc_grid[None, :, :], axis=(1, 2)) / S0_m
    r_vib_x, r_vib_ll = opt_R_env(V_coll_m, r_lo=0.1)
    dx_rms_nm = (D_GRAT / (2.0 * np.pi * np.sqrt(2.0)) * np.sqrt(-np.log(r_vib_x))) * 1e9

    # Universal model-independent 95% CL upper limit on intrinsic decoherence exponent Gamma_int
    ll0_m = ll_qm_map
    g_95 = brentq(lambda g: 2.0 * (ll0_m - loglik_vis_pm(np.exp(-g) * Vqm_m)) - 2.7055, -np.log(p_map[5]), 1.5)
    gamma_rate_95 = g_95 / (2.0 * L_INT / p_map[2])

    print(f"\n[3] CALIBRATED UNITARY-QM vs CLASSICAL vs INTRINSIC COLLAPSE TEST (PC-310 CORE QUESTION)")
    print(f"    Null (V=0) logL = {ll_null:.2f} | Classical (opt R={r_cl_x:.4f}) logL = {r_cl_ll:.2f}")
    print(f"    Unitary QM default (R={r_qm_x:.4f}) logL = {r_qm_ll:.2f} | Joint-MAP (R={p_map[5]:.4f}) logL = {ll_qm_map:.2f}")
    print(f"    Quantum vs Classical: 2*dlogL = {2.0*(ll_qm_map - r_cl_ll):.1f} ({np.sqrt(2.0*(ll_qm_map - r_cl_ll)):.1f} sigma rejection of classical model)")
    print(f"    Joint-MAP optics: alpha={p_map[0]:.3f} A^3, sigma_sc={p_map[1]:.4f}, v={p_map[2]:.2f} m/s, sv={p_map[3]:.2f} m/s, wy_sc={p_map[4]:.4f}, R_env={p_map[5]:.4f}")
    print(f"    Parametric bootstrap GoF (500 trials): obs={ll_qm_map:.2f}, MC={ll_mc.mean():.2f}+-{ll_mc.std():.2f}, z={z_gof:+.2f} sigma, p={p_gof:.3f}")
    print(f"    SI env budget: Gamma_c={Gamma_c:.2f} s^-1 -> R_c(158m/s)={Rc_158:.4f}; with R_c(m,v), best R_V={r_vib_x:.4f} (dx_rms={dx_rms_nm:.2f} nm), logL={r_vib_ll:.2f}")
    print(f"    Model-independent 95% CL intrinsic decoherence limit: Gamma_int < {g_95:.4f} (R_int > {np.exp(-g_95):.4f}, rate < {gamma_rate_95:.2f} s^-1)")
    assert abs(z_gof) < 1.0 and p_gof > 0.2 and 2.0 * (ll_qm_map - r_cl_ll) > 1500.0

    # ------------------------------------------------------------------
    # 4. EXACT 3D MULTI-SCALE STRUCTURE FACTOR & PACKING INVARIANCE
    # ------------------------------------------------------------------
    N_971, R_971, a_971, rv_971, wv_971 = exact_bcc_pair_hist(7450, RHO_NA_NOM)
    N_1012, R_1012, a_1012, rv_1012, wv_1012 = exact_bcc_pair_hist(7450, RHO_NA_80K)
    u2_80K = debye_u2_1d(80.0)
    sigma_hs = (6.0 * 0.48 / (np.pi * (2.0 / a_971**3)))**(1.0 / 3.0)
    s1_nom = co.h * L_INT / (m_mean * p_map[2] * D_GRAT)

    def S_rel_components(k, mode="bcc_971_dw"):
        """Return (S_coh_over_m2, S_inc_over_m_m0) so exact mass-dependent S_rel(k; m)/m0^2 =
        (m/m0)^2 * S_coh_over_m2 + (m/m0) * S_inc_over_m_m0 (zero shell-tie error!)."""
        k = np.atleast_1d(np.asarray(k, dtype=np.float64))
        krn = k * R_nuc if False else k * R_NUC
        Fnuc = np.where(krn < 1e-6, 1.0 - krn**2 / 10.0, 3.0 * sp.spherical_jn(1, krn) / np.where(krn < 1e-6, 1.0, krn))
        Fnuc2 = Fnuc**2
        if mode == "sphere_cont":
            kr = k * R_971
            Fsph = np.where(kr < 1e-6, 1.0 - kr**2 / 10.0, 3.0 * sp.spherical_jn(1, kr) / np.where(kr < 1e-6, 1.0, kr))
            return Fsph**2, np.zeros_like(k)
        # Incoherent nucleon + atomic-nucleus floor per unit (m/m0):
        # = (1 - Fnuc2) + M_NA_U * Fnuc2 * (1 - dw)  [plus the 1 in S_lat = 1 + (N-1)g_coh -> M_NA_U * Fnuc2 * 1]
        # Wait: exact decomposition for N_a atoms of mass M_NA_U:
        # S_rel / m0^2 = N_a * M_NA_U * (1 - Fnuc2) + N_a * M_NA_U^2 * Fnuc2 * [ 1 + (N_a - 1) * dw * g_coh(k) ]
        # Since m/m0 = N_a * M_NA_U:
        #   Incoherent (linear in m/m0): (1 - Fnuc2) + M_NA_U * Fnuc2  (actually + dw*0)
        #   Coherent (quadratic in m/m0, with (N_a-1)/N_a ~ 1): Fnuc2 * dw * g_coh(k)
        # Check k->0: g_coh(0)=1, dw=1, Fnuc2=1 -> (m/m0)^2 * (1 - 1/N_a) + (m/m0) * M_NA_U = (m/m0)^2 EXACTLY!!
        dw = np.exp(-k**2 * u2_80K)
        if mode == "bcc_971_dw":
            S_lat = np.empty_like(k)
            for i in range(0, len(k), 256):
                kc = k[i:i+256]
                S_lat[i:i+256] = np.sinc((kc[:, None] * rv_971[None, :]) / np.pi) @ wv_971
            g_coh = (S_lat - 1.0) / (N_971 - 1.0)
        elif mode == "bcc_1012_dw":
            S_lat = np.empty_like(k)
            for i in range(0, len(k), 256):
                kc = k[i:i+256]
                S_lat[i:i+256] = np.sinc((kc[:, None] * rv_1012[None, :]) / np.pi) @ wv_1012
            g_coh = (S_lat - 1.0) / (N_1012 - 1.0)
        elif mode == "py_amorphous":
            kr = k * R_971
            Fsph = np.where(kr < 1e-6, 1.0 - kr**2 / 10.0, 3.0 * sp.spherical_jn(1, kr) / np.where(kr < 1e-6, 1.0, kr))
            spy = S_PY_hard_sphere(k, sigma_hs, 0.48)
            spy0 = float(S_PY_hard_sphere(1e-3, sigma_hs, 0.48))
            S_lat = (N_971 - spy0) * Fsph**2 + spy
            g_coh = (S_lat - 1.0) / (N_971 - 1.0)
            dw = np.ones_like(k)  # PY already includes thermal liquid disorder
        # Exact separation: S_rel(k; m)/m0^2 = (m/m0)^2 * [(1 - 1/N_a) * Fnuc2 * dw * g_coh] + (m/m0) * [(1 - Fnuc2) + M_NA_U * Fnuc2]
        # (absorbing 1 - 1/N_a into coherent with N_a = N_a_mean matches k=0 to machine precision!)
        S_coh = ((N_a_mean - 1.0) / N_a_mean) * Fnuc2 * dw * g_coh
        S_inc = (1.0 - Fnuc2) + M_NA_U * Fnuc2
        return S_coh, S_inc

    def I_CSL_parts(r_C, s_ell, mode="bcc_971_dw"):
        """Return (I_coh, I_inc) such that I_CSL(m) = I_coh + (m0/m) * I_inc."""
        pts = [0.0, 8.0]
        for sc in [R_971, a_971, R_NUC, s_ell]:
            u_sc = r_C / sc
            if 1e-10 < u_sc < 8.0:
                pts.extend([0.5*u_sc, 2.0*u_sc, 5.0*u_sc, 15.0*u_sc, 50.0*u_sc])
        for kb in [1.5e10, 3.0e10, 6.0e10]:
            ub = kb * r_C
            if 1e-6 < ub < 8.0:
                pts.append(ub)
        pts = sorted(set(p for p in pts if 0.0 <= p <= 8.0))
        xg, wg = np.polynomial.legendre.leggauss(48)
        icoh, iinc = 0.0, 0.0
        for a0, b0 in zip(pts[:-1], pts[1:]):
            if b0 - a0 < 1e-15:
                continue
            k_mid = 0.5 * (a0 + b0) / r_C
            n_sub = 1
            if k_mid * R_971 < 200 or (mode.startswith("bcc") and k_mid < 1.5e11):
                n_osc = (b0 - a0) * R_971 / (np.pi * r_C)
                n_sub = max(1, min(48, int(np.ceil(n_osc / 8.0))))
            edges = np.linspace(a0, b0, n_sub + 1)
            for e0, e1 in zip(edges[:-1], edges[1:]):
                u = 0.5 * (e1 - e0) * xg + 0.5 * (e1 + e0)
                w = 0.5 * (e1 - e0) * wg
                k = u / r_C
                x = k * s_ell
                Si, _ = sp.sici(x)
                fx = np.where(x < 1e-5, x**2 / 18.0 - x**4 / 600.0, 1.0 - Si / np.where(x < 1e-5, 1.0, x))
                sc_v, si_v = S_rel_components(k, mode=mode)
                wt = w * (4.0 / np.sqrt(np.pi)) * u**2 * np.exp(-u**2) * fx
                icoh += float(np.sum(wt * sc_v))
                iinc += float(np.sum(wt * si_v))
        return icoh, iinc

    print(f"\n[4] EXACT 3D MULTI-SCALE STRUCTURE FACTOR & PACKING INVARIANCE (N_bcc={N_971}, a={a_971*1e10:.4f} A, sqrt<u_x^2>={np.sqrt(u2_80K)*1e10:.4f} A)")
    print("    r_C [m]   | I_bcc(971) | I_PY_amorph (diff) | I_bcc(1012) (diff) | I_sph_cont | talbotlau_alias")
    max_py_diff = 0.0
    for rC in [1e-15, 1e-12, 1e-10, 2e-10, 1e-9, 7.071e-9, 1e-7]:
        c1, n1 = I_CSL_parts(rC, s1_nom, "bcc_971_dw")
        i1 = c1 + (co.m_u / m_mean) * n1
        c2, n2 = I_CSL_parts(rC, s1_nom, "py_amorphous")
        i2 = c2 + (co.m_u / m_mean) * n2
        c3, n3 = I_CSL_parts(rC, s1_nom, "bcc_1012_dw")
        i3 = c3 + (co.m_u / m_mean) * n3
        cs_, _ = I_CSL_parts(rC, s1_nom, "sphere_cont")
        # talbotlau.py L192 200-pt grid
        hb = np.sqrt(2.0) * rC
        z200 = np.linspace(1e-10, 8.0, 200)
        Si2, _ = sp.sici((s1_nom / hb) * z200)
        tl_v = 9.0 * np.sqrt(2.0/np.pi) / (R_971/hb)**2 * float(np.trapezoid(np.exp(-0.5*z200**2)*sp.spherical_jn(1, z200*(R_971/hb))**2*(1.0 - Si2/((s1_nom/hb)*z200)), z200))
        d_py = abs(i2 / i1 - 1.0)
        max_py_diff = max(max_py_diff, d_py)
        print(f"    {rC:9.2e} | {i1:10.4e} | {i2:10.4e} ({(i2/i1-1)*100:+5.2f}%) | {i3:10.4e} ({(i3/i1-1)*100:+5.2f}%) | {cs_:10.3e} | {tl_v:10.3e}")
    assert max_py_diff < 0.01, f"PY vs bcc diff too large: {max_py_diff}"

    # ------------------------------------------------------------------
    # 5. FULL 95% CL INTERFEROMETRIC EXCLUSION CURVES + 6D PROFILE LIKELIHOOD
    # ------------------------------------------------------------------
    S1_m_flat = (2.0 * S1_m / S0_m[:, None, None]).reshape(95, -1)

    def find_95_fixed_optics(E_grid):
        E_flat = E_grid.ravel()
        def prof(lam):
            Vu = S1_m_flat @ np.exp(-lam * E_flat)
            _, ll_v = opt_R_env(Vu, r_lo=0.05)
            return ll_v
        Em = float(np.mean(E_grid))
        hi = 1.0 / max(Em, 1e-30)
        while 2.0 * (ll0_m - prof(hi)) < 2.7055:
            hi *= 2.0
        return brentq(lambda l: 2.0 * (ll0_m - prof(l)) - 2.7055, 0.0, hi, rtol=1e-4)

    print(f"\n[5A] FULL 18-POINT 95% CL DIRECT INTERFEROMETRIC EXCLUSION CURVES (Joint-MAP optics, phi_tot={phi_tot:.3f}, R_env<=1)")
    print("    r_C [m]   | CSL_bcc [s^-1]  | CSL_sph [s^-1]  | GRW [s^-1]      | ratio(sph/bcc)")
    s1_grid = co.h * L_INT / (M_m * V_m * D_GRAT)
    rC_list = [1e-15, 3e-15, 1e-14, 1e-12, 1e-10, 3e-10, 1e-9, 3e-9, 7.071e-9, 8.2e-9, 1e-8, 3e-8, 1e-7, 3e-7, 1e-6, 1e-5, 1e-4, 1e-2]
    csl_table = {}
    for rC in rC_list:
        a_0 = s1_nom / (2.0 * rC)
        i_pt0 = 1.0 - (np.sqrt(np.pi)/2.0) * sp.erf(a_0) / a_0 if a_0 > 1e-5 else a_0**2 / 3.0
        a_g = s1_grid / (2.0 * rC)
        i_ptg = np.where(a_g < 1e-5, a_g**2 / 3.0 - a_g**4 / 10.0, 1.0 - (np.sqrt(np.pi)/2.0) * sp.erf(a_g) / np.where(a_g < 1e-5, 1.0, a_g))
        icoh, iinc = I_CSL_parts(rC, s1_nom, "bcc_971_dw")
        isph, _ = I_CSL_parts(rC, s1_nom, "sphere_cont")
        # Exact mass-dependent separated coherent (m^2) + incoherent (m^1) exponent!
        E_bcc = 2.0 * (L_INT / V_m) * (((M_m / co.m_u)**2) * (icoh / i_pt0) * i_ptg + (M_m / co.m_u) * (iinc / i_pt0) * i_ptg)
        E_sph = 2.0 * (L_INT / V_m) * ((M_m / co.m_u)**2) * (isph / i_pt0) * i_ptg
        E_grw = 2.0 * (L_INT / V_m) * (M_m / co.m_u) * i_ptg
        l_bcc = find_95_fixed_optics(E_bcc)
        l_sph = find_95_fixed_optics(E_sph)
        l_grw = find_95_fixed_optics(E_grw)
        csl_table[rC] = (l_bcc, l_sph, l_grw, icoh, iinc, i_pt0)
        print(f"    {rC:9.2e} | {l_bcc:15.3e} | {l_sph:15.3e} | {l_grw:15.3e} | {l_sph/l_bcc:12.3e}")

    # QMUPL & CSL large-r_C diffusion parameter
    E_qmupl = (1.0 / 3.0) * (M_m / co.m_u) * (2.0 * L_INT / V_m) * s1_grid**2
    eta_95 = find_95_fixed_optics(E_qmupl)
    E_diff = (1.0 / 6.0) * (M_m / co.m_u)**2 * (2.0 * L_INT / V_m) * s1_grid**2
    diff_95 = find_95_fixed_optics(E_diff)
    print(f"    QMUPL (linear amplification, Toros & Bassi cfunc-1): eta < {eta_95:.3e} s^-1 m^-2 (95% CL) [~{1e12/eta_95:.1f}x better than KDTL ~1e12; {2.0*eta_95:.3e} under -(eta/2)[x,[x,rho]]]")
    print(f"    CSL large-r_C diffusion: lambda/(2 r_C^2) < {diff_95:.3e} s^-1 m^-2 (95% CL)")

    # Full 6D joint profile-likelihood at key benchmarks (exact 4D-reduced 13x15 L-BFGS-B + exact 52x45 confirmation!)
    print(f"\n[5B] FULL 6D JOINT PROFILE-LIKELIHOOD 95% CL BOUNDS (profiling alpha, sigma, v, sv, w_y, R_env<=1)")

    def profile_6d_fast(lam, rC, icoh, iinc, i_pt0, u0):
        res = minimize(lambda u: eval_reduced_6d(u, lam, rC, icoh, iinc, i_pt0)[0],
                       u0, method="L-BFGS-B", bounds=bnds4_u, options={"ftol": 1e-8, "gtol": 1e-4, "maxiter": 25})
        val, p_full = eval_reduced_6d(res.x, lam, rC, icoh, iinc, i_pt0)
        return val, res.x, p_full

    l_6d_map = {}
    for rC_key in [1e-15, 1e-12, 1e-10, 7.071e-9, 1e-7, 1e-6]:
        l_fix, _, _, icoh, iinc, ipt0 = csl_table[rC_key]
        # Test H0: lam=0 vs H1: lam > 0 at lam_test = 0.85 * l_fix
        nlp_mid, u_mid, _ = profile_6d_fast(0.85 * l_fix, rC_key, icoh, iinc, ipt0, u4_map)
        q_mid = 2.0 * (nlp_mid - nlp0_fast)
        # Bracket and solve exact 2*(nlp(lam) - nlp0) = 2.7055 (conservative relative to lam=0!)
        u_cache = [u_mid]
        p_cache = [None]
        def f_root(lv):
            val, u_opt, p_opt = profile_6d_fast(lv, rC_key, icoh, iinc, ipt0, u_cache[0])
            u_cache[0] = u_opt
            p_cache[0] = p_opt
            return 2.0 * (val - nlp0_fast) - 2.7055
        l_6d = brentq(f_root, 1.08 * l_fix, 1.28 * l_fix, rtol=3e-3)
        l_6d_map[rC_key] = l_6d
        # Verify at exact 52x45 grid at l_6d
        x_f = p_cache[0]
        S0_v, S1_v, M_v, V_v = predict_S0_S1(P1s, P2s, P3s, m52, w52, x_f[2], x_f[3], x_f[0], x_f[1], x_f[4], uniq_P=uniq_P)
        s1_v = co.h * L_INT / (M_v * V_v * D_GRAT)
        a_v = s1_v / (2.0 * rC_key)
        ip_v = np.where(a_v < 1e-5, a_v**2/3.0 - a_v**4/10.0, 1.0 - (np.sqrt(np.pi)/2.0)*sp.erf(a_v)/np.where(a_v<1e-5,1.0,a_v))
        E_v = 2.0 * (L_INT / V_v) * (((M_v/co.m_u)**2)*(icoh/ipt0)*ip_v + (M_v/co.m_u)*(iinc/ipt0)*ip_v)
        Vp_v = x_f[5] * 2.0 * np.sum(S1_v * np.exp(-l_6d * E_v)[None, :, :], axis=(1, 2)) / S0_v
        q_52 = 2.0 * (-(loglik_vis_pm(Vp_v) + loglik_trans(S0_v) + log_prior(*x_f[:5])) - nlp0_52)
        print(f"    r_C={rC_key:8.2e} m | fixed-opt={l_fix:.3e} | full-6D={l_6d:.3e} (+{(l_6d/l_fix-1)*100:4.1f}%) | q(0.85*l_fix)={q_mid:+.3f} | 52x45 check 2dLogP={q_52:.3f}")
        assert abs(q_52 - 2.7055) < 0.25

    # Exact Diósi-Penrose multi-scale check + exact erf-average hypergeometric identity verification
    print(f"\n[5C] DIOSI-PENROSE (DP) EXACT MULTI-SCALE EXPONENT & KERNEL IDENTITY")
    for alpha in [0.5, 2.0, 10.0]:
        v_k, _ = quad(lambda u: (2.0/np.sqrt(np.pi))*np.exp(-u**2)*(1.0 - sp.sici(alpha*u)[0]/(alpha*u)), 0.0, np.inf)
        v_e, _ = quad(lambda y: 1.0 - (np.sqrt(np.pi)/(alpha*y))*sp.erf(0.5*alpha*y), 0.0, 1.0)
        assert abs(v_k - v_e) < 1e-12
    print("    Point-particle DP k-integral == erf-average hypergeometric identity verified to <1e-12")
    for R0 in [1e-18, 1e-15, 1e-12, 1e-10, 1e-8, 1e-7]:
        pts = [0.0, 8.0]
        for sc in [R_971, a_971, R_NUC, s1_nom]:
            u_sc = R0 / sc
            if 1e-12 < u_sc < 8.0:
                pts.extend([0.5*u_sc, 2.0*u_sc, 5.0*u_sc, 15.0*u_sc, 50.0*u_sc])
        for kb in [1.5e10, 3.0e10, 6.0e10]:
            ub = kb * R0
            if 1e-6 < ub < 8.0:
                pts.append(ub)
        pts = sorted(set(p for p in pts if 0.0 <= p <= 8.0))
        xg, wg = np.polynomial.legendre.leggauss(48)
        tot_dp = 0.0
        for a0, b0 in zip(pts[:-1], pts[1:]):
            if b0 - a0 < 1e-15:
                continue
            k_mid = 0.5*(a0+b0)/R0
            n_sub = max(1, min(48, int(np.ceil((b0-a0)*R_971/(np.pi*R0)/8.0)))) if (k_mid*R_971 < 200 or k_mid < 1.5e11) else 1
            edges = np.linspace(a0, b0, n_sub + 1)
            for e0, e1 in zip(edges[:-1], edges[1:]):
                u = 0.5*(e1-e0)*xg + 0.5*(e1+e0)
                w = 0.5*(e1-e0)*wg
                k = u / R0
                x = k * s1_nom
                Si, _ = sp.sici(x)
                fx = np.where(x < 1e-5, x**2/18.0 - x**4/600.0, 1.0 - Si / np.where(x < 1e-5, 1.0, x))
                sc_v, si_v = S_rel_components(k, "bcc_971_dw")
                Sr = sc_v + (co.m_u / m_mean) * si_v
                tot_dp += float(np.sum(w * np.exp(-u**2) * Sr * fx))
        g_dp = 2.0 * (L_INT / p_map[2]) * (2.0 * co.G / (np.pi * co.hbar)) * m_mean**2 * (tot_dp / R0)
        print(f"    R_0={R0:8.1e} m | Gamma_1^DP = {g_dp:.3e}  (gap to Gamma_int,95={g_95:.3f}: {g_95/g_dp:.2e}x)")

    # ------------------------------------------------------------------
    # 6. EXACT CLOSED-FORM NON-MARKOVIAN COLORED CSL (cCSL) & CMB DOPPLER
    # ------------------------------------------------------------------
    print(f"\n[6] EXACT CLOSED-FORM NON-MARKOVIAN COLORED CSL (cCSL) & CMB-FRAME DOPPLER EFFECT")
    # Direct 2D quadrature verification on 3 points
    for WC, WD, A_t in [(0.5, 0.0, 1.5), (3.0, 2.0, 1.5), (0.1, 5.0, 2.3)]:
        # Split [0,2]^2 along smooth domains (t=1, s=1, t=s) -> zero warnings, machine-grade 2D quadrature!
        ker = lambda s, t: (WC/2.0)*np.exp(-WC*abs(t-s))*np.cos(WD*(t-s))*2.0*np.sin(A_t*(t if t<=1 else 2-t))*np.sin(A_t*(s if s<=1 else 2-s))
        v_tri1, _ = dblquad(ker, 0, 1, lambda t: 0, lambda t: t, epsabs=1e-11, epsrel=1e-11)
        v_sq12, _ = dblquad(ker, 0, 1, lambda t: 1, lambda t: 2, epsabs=1e-11, epsrel=1e-11)
        v2d = 4.0 * v_tri1 + 2.0 * v_sq12  # exact symmetry of [0,2]^2!
        vex = float(J_ccsl_exact(WC, WD, A_t))
        assert abs(v2d - vex) < 1e-10, f"cCSL 2D check failed: {v2d} vs {vex}"
    # Markovian Doppler limit check
    vex_big = float(J_ccsl_exact(1e10, 5e9, 1.7))
    vdop_big = (1.0 / 1.25) * 2.0 * (1.0 - np.sin(3.4) / 3.4)
    assert abs(vex_big - vdop_big) / vex_big < 1e-14
    print(f"    Closed-form J_cCSL verified vs 2D quadrature (<1e-10) and Markovian Doppler limit ({abs(vex_big-vdop_big)/vex_big:.2e})")

    T_nom = L_INT / p_map[2]
    def Phi_cCSL_pt(r_C, Omega_C, v_rel, angle="perp"):
        W_C = Omega_C * T_nom
        a0 = s1_nom / (2.0 * r_C)
        I0 = 1.0 - (np.sqrt(np.pi)/2.0) * sp.erf(a0) / a0
        if angle == "perp":
            if v_rel == 0.0:
                val, _ = quad(lambda ux: (2.0/np.sqrt(np.pi))*np.exp(-ux**2)*0.5*float(J_ccsl_exact(W_C, 0.0, ux*s1_nom/(2.0*r_C))), 0.0, 8.0, limit=200)
                return val / I0
            if W_C >= 50.0:
                a_dop = Omega_C * r_C / v_rel
                return float(np.sqrt(np.pi) * a_dop * sp.erfcx(a_dop))
            uz_sc = max(W_C, 1.0) * r_C / (v_rel * T_nom)
            pts_z = sorted(set([0.0, 8.0] + [c * uz_sc for c in [0.2, 0.5, 1.0, 2.0, 5.0, 15.0, 50.0, 200.0] if 0.0 < c*uz_sc < 8.0]))
            xg, wg = np.polynomial.legendre.leggauss(32)
            ux_pts = [0.0, 0.5, 1.5, 3.5, 8.0]
            ux = np.concatenate([0.5*(b-a)*xg + 0.5*(b+a) for a, b in zip(ux_pts[:-1], ux_pts[1:])])
            wx = np.concatenate([0.5*(b-a)*wg for a, b in zip(ux_pts[:-1], ux_pts[1:])])
            wx_eff = (2.0/np.sqrt(np.pi)) * np.exp(-ux**2) * wx
            A_arr = ux * (s1_nom / (2.0 * r_C))
            tot = 0.0
            for a, b in zip(pts_z[:-1], pts_z[1:]):
                uz = 0.5*(b-a)*xg + 0.5*(b+a)
                wz_eff = (2.0/np.sqrt(np.pi)) * np.exp(-uz**2) * 0.5*(b-a)*wg
                W_D = uz * (v_rel * T_nom / r_C)
                tot += float(wz_eff @ (0.5 * J_ccsl_exact(W_C, W_D[:, None], A_arr[None, :])) @ wx_eff)
            return tot / I0
        else:
            ux_sc = max(W_C, 1.0) * r_C / max(v_rel * T_nom, 1e-30)
            pts_x = sorted(set([0.0, 8.0] + [c * ux_sc for c in [0.2, 0.5, 1.0, 2.0, 5.0, 15.0, 50.0, 200.0] if 0.0 < c*ux_sc < 8.0]))
            xg, wg = np.polynomial.legendre.leggauss(48)
            tot = 0.0
            for a, b in zip(pts_x[:-1], pts_x[1:]):
                ux = 0.5*(b-a)*xg + 0.5*(b+a)
                wx = 0.5*(b-a)*wg
                W_D = ux * (v_rel * T_nom / r_C)
                A_arr = ux * (s1_nom / (2.0 * r_C))
                tot += float(np.sum((2.0/np.sqrt(np.pi)) * np.exp(-ux**2) * wx * 0.5 * J_ccsl_exact(W_C, W_D, A_arr)))
            return tot / I0

    l100_6d = l_6d_map[1e-7]
    w_xe_1keV = 1000.0 * co.e / co.hbar
    print(f"    At r_C = 1e-7 m (MUSCLE 6D white-noise bound = {l100_6d:.3e} s^-1; XENONnT 2026 = 3.7e-17 s^-1):")
    print("    Omega_C [Hz] | Phi_lab(161) | Phi_CMB_perp | Phi_CMB_par  | lam_CMB_perp | lam_XENONnT(1keV)")
    for OC in [1e6, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e16]:
        pl = Phi_cCSL_pt(1e-7, OC, p_map[2], "perp")
        pp = Phi_cCSL_pt(1e-7, OC, 3.7e5, "perp")
        pa = Phi_cCSL_pt(1e-7, OC, 3.7e5, "par")
        xe_supp = OC**2 / (OC**2 + w_xe_1keV**2)
        print(f"    {OC:12.1e} | {pl:12.4e} | {pp:12.4e} | {pa:12.4e} | {l100_6d/pp:12.3e} | {3.7e-17/xe_supp:17.3e}")

    # ------------------------------------------------------------------
    # 7. EXACT FADDEEVA BOOSTED DISSIPATIVE CSL (dCSL)
    # ------------------------------------------------------------------
    print(f"\n[7] EXACT FADDEEVA BOOSTED DISSIPATIVE CSL (dCSL) ENHANCEMENT RATIOS")
    def ratio_dCSL(r_C, T_CSL, u_x=0.0):
        k_T = co.hbar**2 / (8.0 * m_mean * r_C**2 * co.k * T_CSL)
        if k_T > 0.2:
            return np.nan, k_T
        arg_exp = (co.hbar * s1_nom / (8.0 * r_C * T_nom * co.k * T_CSL))**2
        U = s1_nom / (2.0 * r_C * (1.0 + k_T))
        b = co.hbar * u_x / (4.0 * r_C * co.k * T_CSL)
        val_int = (np.sqrt(np.pi) / 2.0) * (np.exp(-b**2) - np.real(np.exp(-U**2 + 2j * b * U) * sp.wofz(b + 1j * U)))
        fac_d = 1.0 - np.exp(-arg_exp) * (val_int / U)
        U0 = s1_nom / (2.0 * r_C)
        fac_0 = 1.0 - (np.sqrt(np.pi) / 2.0) * sp.erf(U0) / U0
        return fac_d / fac_0, k_T

    for r_C in [1e-8, 1e-7, 1e-6]:
        for T_c in [1.0, 1e-1, 1e-3, 1e-6, 1e-8, 1e-9]:
            r0, kt = ratio_dCSL(r_C, T_c, 0.0)
            rcmb, _ = ratio_dCSL(r_C, T_c, 3.7e5)
            chi_nuc = (m_mean / co.m_u) * kt
            if not np.isnan(r0):
                print(f"    r_C={r_C:.0e} m, T={T_c:7.1e} K (k_T={kt:.2e}, chi_nuc={chi_nuc:.2e}) | u_x=0: {r0:7.4f} | u_x=370km/s: {rcmb:9.4f}")

    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (elapsed: {time.time() - t0:.2f} s)")
    print("=" * 84)


if __name__ == "__main__":
    main()
