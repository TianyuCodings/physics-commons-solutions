#!/usr/bin/env python3
"""
PC-003190 (PC-3190) Complete Self-Contained Verification Script (Revised)
=========================================================================
Faint transients and stellar disappearance from black-hole-forming collapse
at 30-100 solar masses (strictly on the birth-mass M_ini in [30, 100] M_sun basis).

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
All primary stellar-evolution tables (Schneider et al. 2023 arXiv:2305.02380;
Schneider et al. 2024 arXiv:2403.03984; Limongi & Chieffi 2018 arXiv:1805.09640;
Sukhbold et al. 2016 arXiv:1510.04643; Maltsev et al. 2025 arXiv:2503.23856),
Draine (2003) astronomical silicate and graphite optical constants (0.12-250 um),
JWST photometry of N6946-BH1 (Fores-Toribio & Kochanek 2026 arXiv:2604.05019 Table 4)
and M31-2014-DS1 (De et al. 2026 arXiv:2601.05774; Beasor et al. 2026 arXiv:2601.05317),
and Roman HLWAS 77 nearby galaxies (Sanderson et al. 2026 arXiv:2603.12981 Tables 4-6)
are embedded losslessly below with SHA-256 integrity verification.

Exits 0 if all physical, mathematical, numerical-convergence, and consistency checks pass.
"""

import base64
import hashlib
import json
import math
import time
import zlib
import numpy as np
from scipy.integrate import quad, trapezoid
from scipy.optimize import minimize
from scipy.special import spherical_jn, spherical_yn

# ==============================================================================
# EMBEDDED LOSSLESS PRIMARY DATA PAYLOAD (SHA-256 VERIFIED)
# ==============================================================================
EXPECTED_SHA256_PREFIX = "9d5102ca911b658f"
PAYLOAD_B64 = """
eNrtfWuPNblx3l8R9mvmHfBWvOSbduSsZcuygIVlIIYRCPbCEDCWE9lCAgT576l6niKbfRlJ3lGABNkP033OHHY1ySrWjVXF
//nVtyn/l//81X/8u79L8hpevvr217/5p/fvvnqJ+TW/xPBaX7r+O7zGoZdRXsLfv/xdapeW4yXG1/4yXqM2StZQtoZvv/rX
73781Yt9tj9RmNqqv8TXkC7Nvv7O2iX8iUJ0aPna7N2aZfzJq/Us2ZtHu7R7+8o6lnjx3m3dy+E0jqId08EUG3azpuUYMpuu
kXT81VexmelPzWwkXd/aMRrMoMEc12bv12boX7o0s4Ekm2ZcvHt4b2TLfBpJ1W+8pFcbRCk22WNr6iPpCsn+GnBSdfyvUV7i
qZmNZOgX++uYQzSL12bvX2GK7a9jFI/N3jDRzS/snrAhencmwqbAeMmY62pUoxMZV1MfyACCbR7z5c1yHkfFXwdtZUzL/uJj
IIK/ftBguTSzgRiJ8sLuCbpHas3nRWId46WgabOWnV1sp4E0/wuLrGUDeB3JAOZi3WihnUeyt9tWUz6tEvvCi3dPZ88WjjYs
p1WSDAguSmAGrtkkJtma+kgiGgUgBkvUMNO5RMtpnRwt9WKtkhyruZzWyqlpuqyCclovRte8eEdtyhNpp6TTmKK+FZfY8P7W
r02PMZV1qWtQXFlHSx9UXZd2XthbS46prQvorW3DT/uYbCZ5YUfBoQb7WU5DSjakRKIrc/SZLeXScvCiLQ1PNvbctpbH2Idf
IokTU9/ZzdMy0wZlu0xW2q5N39FUtouz014uTd+ApcqLd7QCoU6kp9WWirIMXgK62rINKm5N56Cee8oVV9plUH27zJ6Oa9P3
S9OxZMSl5Rsmv/mFHQWnZj/lvO7EGuESQXlsuTedQ0pk/H7BagLCTg0xImO/8yIX4SjndWcNjos2rSS9c9M3zH3xCztKpkhW
J/bwMSbj7Lxk9FQgCUjPcqbSrg/yUkD5sjFQOZGpgTouWE1r+GcqhYqzLsp6MFFybfqOpmld0HQb/YlITXPhhf2syYjU0dRO
ozc2z4uAQdR8NK0n5GejTVxSBT1hTtPW8hj8ZUjxEHE1XEY//FJuy7mGy+jPTXM+lLd6Qr7xJl7Y0ZYO6VBPyIdKgEtyoY3l
XNj0hHwVuoWXRDHWrWkZW9M5/kIJi0tZIp4orWfsH1pIIdfd9Lh6xr41OC669uKhT9Ud/dn4KC7oqTbSPhspWsMT9rMxcF7I
TbvNVK5o2k7YL4Z4XDL1JTbNW9Nj+MMvQkRByybfbWf023Qel6n81QtQDF9s2fvlqie2Hf3ZdCFe9p460BP6i9E8LkoDRv3d
Fl/xQZ3QD46JS+aoOrj52JrO8Yth3i/QLMfW0zP661Rh9JIvqmU7o//WdBxN+2n+D8W7UlMeB0Pr4fL+ti7946bvJy24UZNJ
a/V3Ob8+rgs0cDmG38/Db4Z5v8iCGa9N+fq6XVyYJmJqXIZftosvaaepES7vH36hfdnqsfrHefhmTcxLXhqnNf37F5qvMdwN
WOpzEdZImZratCTlwQaqGBxZW7k0ozWX8UcaoMZ9bQZrTvDHGdgEfzqZDrB6AtqWpei7OVwv44DGZUbLOBsjbLgMh4y/RsKr
B4kezTiMjr+KVVfGYXtt7TCOgT9Spzw1o3kdeGHvPnYTJNczzBwoS8dPdz/BgCfBLGxZKgHHcTGATuNFs3Jtt5lyVJghY2O+
tONAKi9jQ0h+8BNAr4y47HpwvPsJopNgntbcptfnqwXUeek0K8qhWp6dBfuEG7hok9T7g7/gUAXYzbzUoLO3IIGzCb0L0Cx3
KzY/q1Zh0xfLpeVFtQz0u+TNr5E/UC3dpEvbNOWzvR38wp5CuXKsnz0HqZELwTRvF3v7ojEEv1BdpcaUr04BakzFL3Ebkzz4
D+AP4MWb9idXw9tJuLCjlENj8wxsOjAMIPQX7L0cPPvkRNA5in6htk7Ntjz4EaAn8UJr4YOmVIPEL4mDGgdJtfOYhl/Y0Z25
n90J2TCTMiV2X1Z6f3AnHAKz3FhcucrWKYbdLzMOOrn4E/am9aLaXf0J1S/saY2HcDv7E7JxOWX3iS6VAF3FaOruTzCHGi9U
WOB3cexf/AlXF82usFwcCofCUG4K28cOBdiftqJCf/AT5EKtHh4FWYtvPDgKoPriQuFxQv95Se1Omrh0i3Rt+v7gz6mbXXl1
FAgv3tNSD6Z/dhTkSvujcxL0/Yap8uAoSIFGerOZ6oum6qUlBmXihhc3guKhMF0cBYOv7lO1k1tXD0/BdNOwp5vAO3sKcqcJ
Gqg66PDlA09BMuaAS6RdBSmari2/PrvI+sGm7k3fT34air2+PE9XR0H3C/sp6aDSs/VfbG3SAKRZx47K3frHquOFPAq0l68t
MSQzaHkhj4apWK8t3y8t0/KnX5vS/G9+KYcGPI3acLFqutk+xegPzo9t6Z+M+tTZqNjA4iK9a8uvKcvd9E7OJDdd/WzUb84X
91SUY+mdjPpsg8bFewqEpgdDXUzXzbY8Mz2ZbbP+dzTlSMM3Ww/6Mj/ypeXXdJNUv1Bl5Woq16bvJ4/KzniufoI3MLPgF3a0
x4NMzta32EQWU58yJQSbPljfJ6CH9VuuJjUlhPCSBlgUTdryYH1nU3VwSePVPY4ROtrNps1m+fKSQKd9A3qaqcOjkqlJdZup
crUpdaaK2TG8UD/Y/f0n66+YLoBLpk7erWUpD9Yf1jMvyy8eQQM06YqZc1BbCdyYKnWPSDfx4DaBPmrbiUpuJjia+ELCWPSl
ZwhpSXp4cuigyA0glFAUtr6/EIRSt35qZxjvH/SCncjeiTKOTuQbgL0Tx/5XunRiTC+bdqKfYHztUwFBbMoV0ae8yCCogVHs
sUxUiXHVcHvefswGhM/bmgqchmIwc6VbDmO4Pf++3p+s7Xx+f39az4/H5/392Z/v1/cXimXYftfn39brtZd43BoGTqCKwwKL
lq+v4+lxvN1kw+1xZRSqWeX74/lMiK4rYsfGzbUIANIUqD7WnYoEPOgBgviuIXacuVRPhGjqoCwaGK/xBgN0BL2h04U32R32
w4tp0D1P778uynGG8L7G0eYmv7iBauOocxz1wGN9gPAwDp1+jEPmOMrH43j/I8ah9njYxiEnCF87PqBFmFbs1MQ+KFYK2Xag
unpF51xM8Kzz8enDMGK0p8eSzuPx8UR2Z12t83GfRJuBkqmJYb/i9vz76r0xjzifFxKzr4VEQqjlg+dP3cfo5Y/s/vvqft+7
/0f2/m3rPHba6I7Qp4v5TbJRUSvy0VLyhQzxu/GhcazE0qdR8vy49z3fHy+YjkRGuz8u+xIKRqQKcTle2oa8D1ey3HgBGLmh
z3dvM+WBKkLmFMqyNvbEl6HcmEGnASb03VPGWvyLsVOzcByJuqhLeYBhM5EydV4sp+SWlC0ig6Gqpe8yqMjMNxDvx2S002T0
82Tkjyfj/TwZYY+hOc0GUaIWmSSyA7mxlEFDt9KDsUaC2TAVMThDgAqRbzB8NqJ7TsfyQDzMRrTZOIP4epJGMlwIBAU8uS4k
TOwlqETnZSlXpvSb372/Xy/P/7XLAwgxOSh7F5w4rQtqoyaqCfWxBzYLxYhbXNQtKVWxtOta2v3+/CQIOGYIoB5TELqt7vIy
CjlrewQA5sB4L9PP5GCsfF7VJ99N/Oj50/jzRo/xD43//XH8Pn1P4z9T4tsx/OLPo/tc2aF591P7iL28reGn/fmyPa8it//+
58Vos+/PO2MH+oWL/aPHMfy0sCe+Y0HhjiXgxjkex/DbmTlO/6WZMn1F5RiAYuSgPKKVi3bQ7uzVNYOx4mXYiWokoDxB2InS
jB3kG4zvt4zalb8qI4DvRqbvppMZ2Ezoq7MH3mXQ2w0C+Inpm0noLqnuq3ip5ictRkGJU6EEaqbfGcT7ms3luO8bMRtnVH5f
h+vMaTLXdufP7vpenvJMijKCau2l9hVFof2RG4y48dVkcJp7UgwERI3pvm57vORxJYv382zmtR9IEKOQLh2CTWe/0sX7R9NZ
OZ0mzKVNncemM5K225k9Y4QJWk5e2yBT5VM21fpF52t39t7Bm7KvDrK2nKlzTu4eb4tjcncY72RtYM3krUVOBgwo/uFxqLJp
e9wVl5qodeVwsKZ8ex5r28Isj+edtUPrVopO/bDfztT4tVMjXHnWSfp+nDXFRs4ew403tbtwsGAA89o6CFdb+wRR5czd2006
DGxDLgBjA2Ak7uvyIwDCmAhEG+x6e3Xx4EbwEw7f1yTK/rybYMXlwzjY2xmJb5zDT3Cmt2MOZUdDv6BBfAz9Ngdvz3NYL3M4
rYcPAIit0ewANkKiiE1TRj4/jims2CKej/sAKGIXW6xzClM4S4gkK+A6emzxZItG2bWp8RfWSpIHCPKgctaLylk2lTM8wGji
myUeyVsOttgTbJtYnStC7+s3GMBEoHN8zCiRqXIm+mR8OdCMjQ8g4NUI5H3uvDYxbeSRbmwxPPTCPRvBN9U8rqMARDSM1DyV
BqOweEXJu6MkJVgA4hERaUy1I2PPK7hNVKfidQVx4GTtPZe8BJXZhk5WMImeOrFhpDLsjntYhhFTZ1SNz2HMCKfSrvP5vlBS
TM9BPIz45uJCyXjx1aXavMqs/ABioqQw7BLbPnlDicwFEhH11W8g0vdRYFI4C6vkG1lUpuNmJs9lHmv4CCVLXhrS4MbdF2o2
slCFNHq8WHVeeX2+wVvdHIBsAq/SHJodiLeVvgQmGc3qgEzbEqujlJPAvD4u5gmV/fG88eo0A8PAq/PtecOCMGFjdZ/P96kC
pkPglvPz7wcKAmJSGKyZXWFIVOZjnCK/3VHwvqksTFkRjx6YCogBmMuqfwCAOkt9aRB69ZhD9sF25cPFc3kGERlweYJQLqPo
4SRzrwCAh4qYG1npNDYjmSuqhEPvSrfngQdj83w+HMyFeJCJxwcyeptoaJ6uQlehcEXnNYvjQ+bkUhsaJwEMioWwANgczpXQ
ngE0rPkdApj0qQvp90Bw3ZEA3L1aLgBa/ogSXGgXs6hsIrwHnAQoPraWNqF9m0TgIIOU5+Nlcz2b3tQvj+ezuIwMFxnAw7YU
xOSDyfIQD9dIeQCQxEN0E1PM4qa7GUdTm3e4aYlt/AcQvrXO+NU8t2zCkg+2Yxav8iHfxH4K3KWGq3A3ZaaAiJuAqDcYkZ6m
zgh+35evLmM6NxNci8SeyBMEuECxDZi5qcLAChPZxUU2O6GqXeJuULrtBJTM7bzIKA3uURq3M+5qNmqTGdtTynVC3xdSO1Ko
jkAEGjQu9Ws8O7yuENKU2cEDIBeHE3GHgU/nsbrzTXFoK4KUOnlx3x/4iw6pToToEngaB5FazjEl7dhOsNU1Y/HKUy8cp3XF
RTR27AGl8QGnziX//TL/tiuSO9Ep9hbPy1GUJnSiTCtbFbkSL8P4ei5TQdZe9MRCidM5zt2rPj5C6FI7sMt4BLNOmoiTJqYH
Ln0AQrjTZls7ddsrhSqpqnWenDJNtSPf1Y7maYdrKypOJ5a5K+Iy8uJDDyLXRgUAMrtKgqqdhr4r9iDJ/PC8ins5Pe97tR3b
K/1lCu0bq5t6R+UUzsd9e4yup8Lt8sfH3xcOE6JH2z78icPpCn/C4VqUTIs0K20bf4GwscDi2i4CMz/oLQwFdq1dDjqyPJQU
LkbqFUIDj6v7MPoxDPscx7goLrdNslw9jLatuJYFYWwy8yMIQGTbSLHGjbO0yepBivn2vGNS9ufJE3yfzF3hD3T0ttjr8P4n
cuLDzDWhmTbeWO8AJnflcp4B+8sba3J0bBuFDxCEUooAusfRGACjBBM5S4OVZwDUP8sOgQAmO4hzEpaxft0szMWHsNANJI4J
IG1mTLkDEEsYqVsHKjUnmVNQNh38hgXXPptnKIc1ABj5JlzK8fZ0i1//4hvmY0Z0xyP2w5yQ2qeejrCFcQ5r31kydsrj2sRa
eo8aMyuEhaGuDzCS0JidPty+Wdfd40ckb0Es8QGIeCSjKR3Ro6o2J25W1XZsmo88gOAGWTVZ6XrU0kPHONnGCdbVDURk5KUw
VHuGy7lb3Tek85Rx6akT30/Q3nz7xWahWORaYRyiZZdZbn+kaZtcn1VtRhv0M4yDTT/RRaLiM0o4pFR8AEDzMp7cWLTMOiVl
DctAtU3RBxC/B6XgcCrDlzJbdvo+607YyU/UisfF3WF28li7yO2KkffvuV+TbjsMiEjIhUrz8Egy032EhOVWomrEqiSNG4j0
uV5s6lPfK0cc7mUiNW2qw3iAkKaREl2Er91w6e7cnPE1FnvRHkBgB5RaOaV3bheNuk52IRfKXApUSRB7wxN+XAusg47NGa2G
QM0bAMOnhJUwNPNxQJfFBjg5XnucA8NlLXj95XGITVWf3Dd7+F1uGx2tgVv3XQWt5rKCv2BOYJ8Spz0oUO2ZY+sULO/yUh/b
k/4UdgCTDAwCdin6IXbHAwih23bvQtwIyUC4tVsNi0+9oAK1GEzaHO1pwpiKbL+xmKVBNfpjywSx07MZBHMyxgcggMzBGg19
995QaKjluKnz9QbAsdkIoJGeX8wpGaqb2/1YUeWaoLUjc+aQOTE3F551aZflspzeDmTGCaBNO3mKXx1VkDmCK5d9W7j0cjJe
qsK9/NV1gN6WmXxdkVOJynEOwrOoXBuugr3Mua1e5QmCe1LLArBvqov3YYqbDyAIHd/MTgu7MlmxnaqInIaZjeqGCSjDbS6r
GGYgLRZ2nEE66VAmxy2H7osHC9XHYKHuOzfOnI5goRxuCpXH0gKrUPs4F9202q5MboZfdZPz7QEGZW9310NZWeun+Kt2ib/K
t22oe/xV35wGazeSEUdPIOhY7L437slIg9xOPMpg3/+pNxjfS/rm8GmVKt92oT4DYvLtRk25r1zDMb2U2ea2Obey+Il8JY7J
u+F9iHT70F2cllbVVCJOFwjQ1x9gTI0os5RIPoyWpeTWbQOoPYBo8tnpiJ+fUffcR4bmZ4+CoVYFX4quaJeljDq/j+STeP36
tGB90R/hks14uK23umwoXfPpAcTi4hvjyH3uBmWb7zZWyK9caWMqVsUr8/SZgL0HfsrLGEuWNHDAfN8RK5XUWb3elbNh7EkF
YwZj6eyX1bp0qzpzabn57RFW2A2x/J64QXhIGrY9wUiBWqZEbpSoiXEoLo2wLzZuAGyquxxBXjOZ2ZzPmZsBMs4xXjncFKy6
IaMfQUndETryhtD4ACJ5+tle2yzPcBbi09XMSj/LAwxhatQMwx3HXLbB4KhWlnWv/XgaCrWssDJ8PR3SLWt0pHtgjWlq5QHI
gdMIb085hBojCcw4b5M208NQDpxGeCrShlOG9R8+0/jwvKN0nJ6vRGmiad/S2W7J4aplNab49oXRdiwvo822wotua3QqWjRG
EzsSl6slUseR4JNgTrmHPrhTYD7ft/Vpz+tj02uZbWO33SE0RE/WBWKQswVy7mzVRmpdIbzSL5TpmlZJTKGOM+PZt2wjR+GZ
CdaJRwBinbsAyDPAHaqazAAf9OGWww+VuTA3PKxhlEPpNuUkLyHmMZTn9H6qWte8p1K2NA3bbfE0jThTjs7p9F88dnB6Oo5q
fNMWjC/uw2X0XDrn2U/mP5gTvRKTZ5C6aWu26ebGlIW4UgG/wmB4SlyZuOPoBmK7jWWF5brqj/0QxsZgcyPllaa5FK2HQJt8
zxwwrcN0+bjqF3GDJhrzrnGFhObp/sq31IG5bZe4d8fsYzN0IZEtk/JIBOO2XZbPa2vyeW1NbtraYAZ/m3Wn3DNLNdy2YNuU
AoV+zSuM5OHOUw3vmxpeHMgU6xkb4A9A5PNjaZ+GAcwKqxUNXpjfOX2K5t0Mdblo25XQ3z+P2fdPY3bpa31VB/FF37Y4LNvD
Wxkdt5HsCpssIFtyCoViXmmXyhbF9Qy5KWxe+iHMSn15sxbN6pUVjp7Ca3iAoaiVzBA/d+ytfRhoCeYAXomT9WEsEWryypuj
YMvuA3HMprkj+RIvnGOqbD1vEDaVKwz6m+PcCnI3TL7ldYzxeiTrjKn/Vk94yy/jQwDvC6nlhFTf0+tCy7u4VWPxA+01PMBI
4in+DqRslFGo+UlcWaAWJfoAxAOa9kodNR0CwWT0zACTB+p63yPT9qCBw2mdbeG1uvalylUiTK2tQsoWeshmdV0PGgh16fII
sakPEOAK7cvWlElavpdhafU5Hoqf3EAceN1BFOKV+1Nj9eEqUFxxY+TDVo92YoQRzsX9a1yq6Q4hwQ5uHnbJQLmyzF34U8T3
lkq3HdNyhyFMLaYskFku+AGCmuKSLqJgqm7lcPYRBPRwx+gGIj+CAAPuLM17QOgzYQMQpt+7fABBSa8vkeYQ6KyMHoBaZsxh
MZ4VryCgiFfio3G3jkqwK+J6SV76TCEUZkrkhx3HzkSLuBUO5koFs/BNX1O6CtBR7n42VuvFhBwle/fI5D4jk1WVHOe6Oy4F
/t2CpNy9bKnSTCsMrTmim2fSR92SPtIDDPFaCMbzkqeeuM6V3UHWFojyGh5ANARAoZZIZUgBSx+YaIY+rVPgFQBmcmH5vI+t
fN7HVj7vYys3Hxs3+rZIKfFFEn2pesy6JRzeJmOJgbYKQjtO2tSDwcJbP1gn10m5O9mOsqEM78DWJWAIy7JYVAfi4x6eb/LZ
yYgzGcRC8+1Sjxg6QXqzpYOEqaOU+jCOz6L1/dNonSrbLNPTVwBcn755hN+Xw7mhaB0PMCjdxwISplB1PQdmZ1mcR8C8ys3H
JmluRrtgrislgvR1aAgmXx9gKGpr2EIC684ATY1rcUV+m+C8lwIzCzpyFHmKRY98gcGo3CdN99JLe30oJmaFPvIKNvXCc+Ww
9Uy2H4US8kMnuNuSqC6F6Qog20Gqu1WTCWsuqDiWm6ctuTzoe0XzpXpaqrOzrgbL8gFGcn/2CUicpi+0tppXxn/JV7yeNjQ9
1SUeoYlC/1Cf0fRxWvHl7mqrHsS7kOJ+deJVwR2uy9iuc/q+ENsWfW0GI6LrgiUIt8l6xsOcOmbbqhM4jumI07vSVlyWQE8o
N3dbpI+pTstiwUA1FKs+fSiP8nqrKxe4v9DXhMoMCQcjRhWNGYKS0x0pS3PzKmZhlXJz2Wj6p2HX9U9zJsiFOqbmNohXmZ6V
RkU6VQchRzfqRR4s1a0zeCSuwvMAMRNNsisb1ot6mVBX3QQW5w6Bk5GHe0U8zOxDEPICbwOdTX5iBecie9hoansvbvMJXVxW
NE1flfkMBMSBFW2XK4h017zAibd6/ZMTC9NW3CfNVNl0K+JPGImV1+JeyX+FkI6XyYfhROq3sn0TxmDe7lHjf1VDWFuTgFBu
NfK+eJmPyMSwraL+2gZL94IK8qCHCuuiyV7CflL5NZcqnYvVfV89VO566FQi83TcdSobpg23NstgBgSdxQcQ4rWoTe9xf6V7
d7x+U+6r3KuSqjyA+D4ai3xeD5XP66HyeT1U7nqoV6GrkzDqOMIAbcdixUrqfMsDiAS1Hn7bTir1+N5prr3IFAUzx19uSigc
TNniGjLTF+b+aCETzn0pgEIRLX8CRVQ+v9Urn9dD5fN6qNz10MrATtdImUax+7nSdH9l+ofkQQ1t3IMvE8bMZ2XEkHt2Ekrp
twcQqmg47+uzcmVbtQboCViRlR5MKHcdtGXy4Lpqn8bDUDIzeoTfCyTSGRBWVdJyCFdUQzFmXlaIvxc9kJseGqNnosqshd4Z
MJtAo7Y3suLQkzxMCPSVPDidQufuVN9yd7wcG4TGIG/1PR21Z1bej7A8FfUOIbVZAkIeFNFOEI2CaQW7UPPS7oeZv5X7ZbVN
PbR6ns6YeTo+G6EStXWt+X6di/cDs407Sr7X3q6YXV7lx6HEud867aV2TAYQazHrsxhEjg8DmXg9TK567AQRr+YxWaFx6bZW
3g+8hkXpcsGrOZFWcmUal6G4HsrE8Y0Rb1taUIbrYsT5NdwhJGGUIUGE3UVTXPMaB2nIZSCuhSIeGzkniRXJfLHVTD5c4hKv
uV70hKmF1vjqldOSx9gBRHMIU+96hgDTAitepu60PBItchx/oBMwLRpL0ca5negKea3UILNX+fgABA/wOXQvehCLHHORbJoO
0egwTqdsfPEyRHh+7MfsrOI1l2or+VZ898seqZ/383emiJaxdjtZf/V21s0Xr1XRfNkfB96s2gRjOhoieMO9YC5g8CQcZ0Hj
cFkxWTKt+gbQ8C6VdL+vDlnvOiTrwQo9iXJogLkwRdAJLMKj1B5gyOe70T4N43tpG/VetqKzNLBflkeV3jtkhb38/Fc/98Ss
etMgt9O6yuGvgjQRJCd/9LwLIyQJTJro081UkbBh6VorLiE/Q0ifm8j3z+Pz/U+Az/eVW563C8sFU5Ig0+qYzPrw/Ke7kMhv
ynbZE5ov9FBvBaw/uUCX3pgL7bs2k6qdpuDKUMu77jsF+QHGlEPOrtKhsGUqjs1LXqCETniAYPFiYLpyBPQuZgXlQlwiW73V
9nqv5m34HH1V9PazDHwysWOtM1rXlvUHMAS+WllA8qFrZd/zmBVvkW17LyqOACKhAz5PEP3IME+m4S9Xmyvz9aY0fgavK0YE
cnmwL1tWdGE679xkjeMBK9POS6TMOnec3M7LjViZRUupeeYHGIbZus55o89P1k6Uo3Zlttzn9H2htnmhflJH3TCbFbN5w+wT
CGI2Lxi7s2xitvxetBC1hXMRF4mNC27HBqRfy8MHRhQDLUss143ArAC76zqR2zx3EAn2d7Jf0zo7jjCQzmECfZ5TF++y3VXH
6qpKm/tI3o02qEYXT3EliHQHYRZBpapS5h6jGxW9O4x+VFJ9gAHExg3E5n7EhqvpBF02EPkOAnVIqI/3tSVGxHaWMcjTxMqP
IIBXZG6xcn7baQMJgckYU966UW4n9H2J84S+jCMdjmP6jErbuaAUatTL7UQAwvBC83k/v2/Gq4hMF2aEEns/Ku/Lyl7CcQmZ
IUTT8q2ucYVV2Iq+/nZXHnmGnlkWuawC/UboXjUw+x6MRUEy3q59Xntsd+3x0zD+BCDap2F8L+2xfVD0bF0OThqftL8WHkpz
5u1yxGGmP/D81B77jL/0IMxJWIk5yG2GcSY6x9ufQHtsn9ceW3hK3t0vu412mYl6A/BZZH5f7bF93vHYPq9AtrsCSV6BGF/6
k0c6vCl2pkZYVWAK93zbTYP8dD8UqaMvvww9Q9PSdAdVHSuHuDDrsd10yIhgR9TgmBZamZvPUDXqPLChfQREUFVAVk9k456J
MXIlrFyRUi4kttTIPmiryeyJixPUmzftoM69+BsH/t5qZLurkSWuo1pYP3bI1AGx4+C7BQlx6E/dwCYQUs9kHjDgCnHh3rPM
E1jr3G5tdy1y9Hn+a+q7qyu7gdBS3pBb7yezOnL9bJjkRzO1C3LlDwCRz87pRG1lEE/2qNS6odYSG/uB2nI9OtYwWxqLXkcW
/sb5i4BAD3mbBxm2GVDabkrkJwby9ulF+/Z5wfr2aVb89mmMvn1fRnzXHnnAr8fBt2OvFUVnRn+p83gQWQvtrj5yu7XSzNic
bUxcVENpZi4aWYidIPSzt9jtCCH9L3O6hM4olMTlIRmWgB5dKbBmhc2S+ZxanGcMhpliPZtVNsvCUBW3etdZ47NZ92adbtbk
x1PMw25nMxa8EaNouMsSwy7C1KrZThX5OQrbe4RYZ/S6VcaSeGro48jFx5Hnm/dxWMO6uohcosjDjMI8OfpoOMcyqJSl4hPo
FUKOhufRFAZ8Bu5JHJ3MYY0m3wZT6qndfTD9PhhrWNebiRZW87ugxRr2vWGfhx+HNU+r4RpMZzi678uEmblkLb/ESV/IDoRz
C1YSMrUaDzJtpc2mhU2Rl1/dt8TwJTJMkTGb1q2pmXyu6fZ5Ul+pfTbtbGqxW9AKwIEHBT7KWscym85BRXJV8UKfBj4dY1r0
llHjshZuHkSWBe4ovBDS0XZiyffN5lGBq+ruBvZYPqQlFvU4UYi3nIhKLg6bT38O+/TvZJe8vutca67Oe8uN7LCIVlxjYB3K
U8OyUcnoTDYLTKNL55b1QvLtIPlybjkHVOmuyskZjO+FbC3XgMQ1kuBA80HNX9IkvUKeJYmyF+kL1XptO92zZfGWybNqx6K8
6MejzJaVLX0bVdx7kFbYz2o4yY7DaZ3brHlqMkdDDgfbVRWOR1jZ2KETptSXJmy8U15mkhGJXpiSyxjSdjQu26SS9JxBtH2m
rpSXxizQH1jS7NTSERWbu8C6z/5Ew9FyIipwR645HbHK2Gq5MzxhMrFnFISZbLK1PI0oz93HMIOrt5ZzRIyuy82XkntAt4Z9
I6ciszws6ohcXj5RZVqjrfsWHKjkg/DzQXnYoZHoedOJdWEOyssH5ZGFC7/OBON0aumUlwZlpiAcvM8DJ/aW3VsKzfQGjtcZ
Ql5PLeeA3J3Jr9XDvcPWdKc8YeIijvGMwkK1zNzpR2PHkwe0cMO7MHARRCAlH433oVnwpFEytxAZ1BK3tj64mIktQaaxzZUz
6RiPtotTOAGaaIbjWbgrGULwLm9EGIQh2EwqqczfAjmmHo/WkxAzg4PdpRAYmblIYSfE5AKoT842jqWVD0os6C7Tf7haS7k2
XCurc2RIruqTDetfDhVHRcZqet7M2+8BCl4WS76PAcfPseQT8qXm0X0w39V8tbDgaofUlcYz1NkseRGAyCo7EM9WI72EgiKX
x8Hkls2YwXNlsDDSwB4ET44/Dvu2l1bQkaDOodrMiI9oE1pxzStnJF7VjpRv6Wi83lkcVkD8/X7jeekvKyRDrcHYTldhpesw
t/eHaTbHpVmYG3+u1I5TH6erh2uuA0qVOoGd48qaAoDR2SLXfrpCdgMEK5cai6unK6snsgkXq+nFxwVVHvyY0J/+DDr+q9Xs
FiyjVMbgQVWtR+g+OUA/jjnniF9yTYUf+hg8lSl0WAKxJLYtJaKCZCzSUdYrlhECfpICwUpQVXLEimy6zmZRfb2M0VGwRv8b
mtf70ktuKIaUYpPIQyNHiKgQkfwmRhb2QSGgWm7OI6OCQ+4lRy8moXwvEOdJ2KzlgW6lrnoZD2aPLaGORuCE5FRTY9Js4bO5
6lCQv9pjAXoVyCgsJ6lkDCVT/9UQddIrAYu+muW9RFcRuLINkrs1ow+YePpQRsER/Q/PM08tJlSYywOHwgJPdoSzoicMfGg4
q9dmHAfQY6KV9MVmVvl/s9IZryO0YiezqGpiWqlhfiR8sDlXRe3V5tBCiXWF6dzZvY1qPzRBrVXMh65anQ7s9+lslM4irFU6
a5bgEJ+YUWm54NpqrwiC0iFlwZFkFfZkDKikn3U2UA4+FGzgDbBCXb5SwOqk2AlPOlexwyQc0U63sWK4vdjaSyNHq1GiAEvs
VoK7keTUHtRZtUp/2mU7M8wmKg3UsR0piBWOqVa5zWrkNSVHNO1oqVOdiy3vGGtBLRDtCNf7SM0qiagZ3lIGF9T+ByuKpgNN
drBttypxjj8j9VRZ8SyzalkAPszX3hPLhDRpYISBOiURznOKFY1GT6a/JZsRy39RbMCiSE0q/kPKSIrxWMApR0SOsy6nxgxj
XT7giqAUy7UeAUk/tlpRMoD/VxQlaljIWwcdmQ1lQ7d8k2iMyHRfKZ5bAlGIAeks5zRYPbxLQSKDThHKmegkV3zINo+IbqsI
o1QKSgxP1R5SW5EoiEOOzHUkSSbzYdnmua5ppnyUHHBGjgoMhlCRVm0MtfEEF1frlbrhZ9TVErEdLC0MZKqBTE1QisXVWlMQ
aEShm6wUWYNFQr4aiTaU8ymmAIFEIWGMRE05BIm2VyfRbvLQ+LwtbpOORqc6AqXT+tLsqF3QaTOF3vQvEqmhrxot6tJQPqEf
unlpRgQ9mZmUmMfshJVxjLidREZygfYY7aR1IwaKTozJfm02L2LJMNYtw4UFrsU6o+CSeWRhFuvrqsXrKdbthHpbbvZtZCPO
14GD1sGjbB50fMpPLHDt1dZkQrq39sPStKOpdkjVhTZhv6E1H214x0ioHtl7Qcp/ATvTObQDvXsCV+vJaM/EsL2/2xgV1Thy
u40I/tbRQqUW/ln5m4AHtlLxLfOQ7IzuN74Vx6a3iPPoQRF2Q7moFhIY6EBH6sCrq9G2XsFTa2+dN7To1W/p9M1vETckp61b
5ZfzjQ0tTFFvmbfkN1wjWwAVteEw88qONAyj1s6b4NU14ZvURnGAW0l4LEOo1NhxC0CHzpkBk9bxrQWDIuiWEBsSLd1OCRe1
MgsmphRMbkmAnxsgZn5TYWVdUImKwpgqv+0WMcTIOVepYr8FPKb9ACkoj+z8b4reFhUZVGswqAHzoSIcZ9RXICGnhCPjm6mu
YGzoYYmUiBh04pQNzK1yGtBZAKWYlIaUxNhHTagxZco76pEp3ZZF3w3/qCB4wWcQ4pACGu2Yj56BLRXtJFKz3pUeM+jRFgeQ
DOShaqiJEWCSiB/ASCskcXS/8ycV5BUrEtSm0qFyLWKNQaKrAYVlaLLblq8xU/s1ok0c1vFkWjQ0cJUf+H/BsjWdXnmKcVlb
e3awseWN6VRABcDGSKhUB2xvwZiPXlH7TdFs1w4twf4QrJUsYkSv1sLep1eUPU849j2hMlZC6mICxIx0yoxns8VoqOTk1Z7N
cH9nnGCOEpsZVQ0zAGQAKOhqQQx5QQ5LgRvPQlpwrJ8uE1ZA7zwyZLCmfWD8DvRSaZklcwOciwXKoiQoaRIKy0BR9aNyniq1
3NF4ulDjWVOD5ztUk0l6LxV+TSWmCks3R7xbp3Xes1uTMBgT1V69Q5XVO5RY+155L/zeobHqfX5nLf/Uu4PDgBV84HMj+j35
/7Pfi/9fCMe7r3f/3rybvdKSDH6Pfi9uYPLGQeeIqQnU+O3mY2fjWP2O6Qwq4Dvv7IsKaT5mVIA7TA+dQn9nYVgkVeqQhUPJ
wl994rPPUDbVCHdHSOBRQyVy5krijCiXxPPFJIfdi7dHgfpQGrcOCjy6qoijIlyQ7P4L9kU4i2JrCnceFCGNQKpPhCITFlDo
tIhgx/TC44FIYypojOI4oUUSyZBE2Uo9iLmlhCztgSlXWYJwwx6wcd1xQOqIIJ6RYbmNCm5lnC6+guHzAmFK02x0vGEIiGhk
wBxEeWdfdHYRUBgy4/3xnHa60vWDftbBY/mA3mKWgrniMY+l8XwPxNiKqRKWM195PtMgkMHQuIBEJiJZhSPeOjgu0ym1zxAD
ASZSgIyntAgcJzhpDJAmGCOMoxgpnyCsIPwjJRY4bsxseDxEKcE5g7E8GicncW4ya+Fj9Zlhic5iUrQdT9OLnKnCXOHG3PpB
sxA0p4KMheLAnWoBryqYL7UzwMACuIiKQXAukpcU3lL1zQZWcGGZcE564i2w9jAWKxdX6lhLqYDcUqIJHnjOsSrS5jr45hc/
/sF18P+Y6+AHl8H/Jy4Dk36CD0NwtI8pwjglSKe20X2qCwLO2WKYiCCCxhbV1IDleNApYUMJOC3KWPfo/NAy/5NsBvDBOBg+
OFQVhXxYlzXbitG7faBBYgaGTZR96LAPYICwcVXmgP9UfSXaVGgT9kFMcfzBMfJHO0Z+cIj8EQ4Rq9Nv+r2xMPgsMu0jIbvD
FUbVgBODxpaFLMDksilQ9gsbkLa9Lin6NJKhzyy4AKO3qVGNu64XOhLKgK2eqJ/o4+DdogYE7zCZYYDYDT4ZWPeSaCLrvfE+
oMRIppWry4yWvhodcGqoAKQnBbRqbh6Y79rxSq+NwGFTGszGjsGlxFszmlIpBptXmQxuJuvsn90eV6qz+VFCNzGQTNlLJnjw
eIaMSAlWZYp4TgeMB2hBKx46bVNOOOzSaNqe9aXChjVfCG7wKZkXxExaiB1l5zRwhf9ky0pgFaJKuTK/RXyTASg4PiYKQZZO
PNNipqTL8HEp+QBwxlsSJkxJizd2Mlaa21no/MI3Dk4lRgbtkGB6540uhoZpMMcHbnQzNPocKmCqlofHZdDjADypJMdvREnA
rKvVkumKo0cO5BwSgSQ4ApSv4J+h0YM3cHqNqRC4qwYKwS/YDXwdau50+Bro4xmJ7q8B5JlzECJCGWGnL6UHOOi6qmidvhX4
Nloi+VYjJxA1HCmRTkOom0pB5o1URkaKy0SJEIURBAShgNXHGRjCiTiNHZpKSMBXANs3BoH3qoIEd5ASfKPvBN9Ue6OLs8P9
pfyBS1nJAr+HhMnSXzP8O63ABlANCEtXVwqWai+JBaiSwJXUA92MHVPcap6uSMxFiyXQqVegilUpgK6MDk4h6eAPqtQDAyo3
YMWo8IN5ohYWNDaVtvCiFeWU8MJlWkHKxOBVzL2hnU4uMJozB5fVOh9wpdElJ+6oU6UMPrVU6FTTBQKHX4qYMWmJ7klljJFu
KnihlJUQ8bXABzZqIJXGlHb9MXPpgjDBvwz7WIOZjqrMZa12q32TDM+xqlxGE3UAZut4QGnNYI4Od1EMcABFVMpUMweHMvOn
RneTTjuOyolIzermZbC4p9zgGRIq3HnwpKjEeuOBh2fQIm9w3SgwHs/aeIQzj2uOMMRSgBkXB850oj9DuQPPbE1Ge/ag0FYo
DqH476pSRbf4WVy3wspRfPFcRZUo6KIiDHE/yZYcgtlghClB0GOlcHGXCt+EKsuDJcJic8/AYIW+4vceWDShwfjQlVLYnoNR
Rd2t+Ei7UrvH41UE/y+NBrqyeHg1lDAwazojMu083EOlv6arqgK3SB2FzjCl8d7cm9KKe1ka3S4q4t1fw+nT2RT6tPR74E9q
CA73Wg13kzV6nFJzt44aw0IPWQ2BbYppvfggmY/nTKeOEn/kf8x6xAfVAOiIcwNPP1Q6b5St0m9l/6nepvmH4Y11lTnkRDDJ
3VNKP/ReJV2Q/sH9XkovnIOUpxewRPG+C2fOOA0bK2v18eWS3VUo7gNUlsoPI5Tp5UvuvvNJDbW5Ty7zFTkFd7ulTg9ZJr2a
6zIN97A5AmoZ/E+t9GxlJwpFWwCVhhIyB1p0dojjnLMjO3BWlJQH6cDt/qDKj3vSVP66Sy1ld6rRbahUSOwbYeJVtpmBp3Uq
+FM1rQueNsmcuBHpA4mZHrKslAIqbyPR5YVBDzXAWM0okbYTF7gawniDjpITqM/xrk3o4xuNdCZcXtpPulG048SvzR4/iJO/
LiDOuW3AJB8KiauaKwIfSkg+JqGruEUueB2cECC9fcFccxysqpaYYBXv8NeEghaqpKBvEbqLuW8CBh8T/SC6dCvdLwmTrwxA
6G9Jiewu0DuSAlhMoic2cYmY7xlTqwKajI0+JqVPPK1UQ/9H7/CBlVjw/1KIYRVAdMgHd2tldE7Xb2QcOxVsVTspoHBrjWeD
QNzkBJXA5s7ERoR21wvFRm0R/onObQlUn7RlgB0FVPssgjwhwZaHtIyDB9midp72VVmjXxJyTjLyS0Pyo0Qt/7egQmXMOAIy
ooK9GW5I/7Qv3ajYTJFk0sg8jBa+iCizatistneKkK9QCr1vf/aD9+0H79v/Pd43M4KXD86kmOCDWlkR4c21R4SatogYR9ux
GgUfmi1BO5Q92M63fSiBIca9maVoscahRH7QRYGndHwBWV72Z1KKH6pxevswKl6rNNozU/30QUb3DzPbLIY0Gertg9rYCBNX
yVhwNHVO5pH4wZf4Q/jRD162/0NeNrOP4SK2deIxNAxhSR3bbKoNZVi+odOiFVic2nlYmGoHwU7WyYHVrloBDOVUB2JD9J1o
b54H4f6copDKnNEwdikLdGRlSdxU687eVVPGttqAitUCLS4LRUHzzE361jPUoG6chNuqADtspVEEVLrkVOjC1i8dnrlRc6PL
q9FjhuiSUuH5kQz/oph00xv9WTIq7V9rr/oSrGB63xCIpFiAD0qtWXuqw4MyqJWEhiPgYmeURITGUixIJpvRWKHa4HA2YYRH
lczjYPBbGzilpnc8YBKxWAwIboVH8bSCqnIyeNRnQXZ3RM330iKreXXczHC3MmWZdWJRxc1cBSZkbGNTbKfW4qx1hUPgmHwz
63x0BMeLZR2VwDpMxuotJ7+hyEHPrIzUEKZt3gvc5OE2cBuBt8QbRVvA+9SqQo5gwfugqAv3rfENTQTAzAxBS3RCdVO7mvPA
bg0NM44kFnRPKv6n7D7jvNtoDdVAyEjsQI2BZrFXdgCM4PTbgekYBX0eDckvw5ZYhR0IwTsaCn3VDDURYeAxQw5GHsJjUSBW
KUQaE43sUih8kfCVA6Sr8k1uoDXckAxXIoRlKczkgaQWRKvrMO1/0iCHYU5XW7z4ZuFK1bZokHtgGnpFLJFeK9r3gNwg/qIq
KESqRSJY2hXi5YNannYzt4hJWQTYR9v+bxYb0ZAbaJkrr4iKaWZYWPX5bFEVytyMWJoRYIZQttxnczwasArIOv0GROnc/mci
qZk1Yf8blNvawpJxkJEzsklsZbl2yKPqpjiQ25bsMP8SJKnajIlyEELNlEaILVSdtqmzvEMTOEhoRKJVRoFGi84xYWLxZFbI
njU9OwoOGq9O4iUGW8UBtvYeK8mVmR8aUADEJsESvTqrVKEOgAWfoclAS8gqoyZAzg2FCBtqd9osJwRUoLx1RKn+OnDWnTl6
IpzYkOa5wlOWnR2q3gaj2rgr9XYGDam4yNTse/fv7jFj7Iy2g9WpfJt3j6pSmgT3tZAoOLwqI0xKZGRLMe3JA13guKoFAiEw
GBSmjtmBiNIQv1XcYP2YFxrfek6Mn2MwX2l0LcPrn/r0QoI1B/DYVHGLDXJpmP8CULCPk6DR1xr4IjhdBTrTK3wy5u3u3MKp
3Jah47QUD/rE3kyDROwVom0AQzOutnNfITGStkbuncCRmgo2JzLd6LlCPhR8UWsLDlSMSjos4BoxDpUcCfYwbIhOKzfQfxpM
J1RcF9gLqXQPvKNXFWdPICxU5YPtZ5mYwOGzFUU1Q4BECDz2QyAQEksW14pDdzoOV00mWwr0d9zwcI6oqalikG5a1Gg3HR1n
PHjpEJ74IPxWUb8oV9QqzHxM1QA8TcDC10QWbULl+DQgrnJggWyL3kFP+Gr8D6aQuZCtOjvlWMd5BFVwhlXL6EaPFGC2FSIo
W2EOKwizAX4dM+SI6gL2TZUF+806aPm+AkufhXps60xvgp9UK4IYCZQfAgFVA6SDTjOyUHFpaNfNlyPYpEBh+8ZsIGac055S
2xuJswJWnRMyFHMdLN+UebYevAyqeDYUagVf7hGmzzCiNoZsBb4sBJe8F9ZPtjjHRgugvcLhZAy2GO/tEXx2mIqiHLTAvsnm
SuoWLyAwe3ADwzUjJ+Pg1wBLR0yqDlMzcQKFmWoR7ke70aKhhWN0ZlyY9g14sYdsWQwDTg81542luAmOlDIPqR05YaG1sNJQ
vzjzqL2OdH5jTWZARJxjgGA4U4txCzytp+OGfS4TYczYDkgNTsiiDziyxJBqZQEKTidDCIStl8jT/CJMDNhXDHzINNawo2Q+
vAE5M2wGwR9V+JjFOMx+xgADz4CLKE9oQs/qu0Uk+P35z/72x9+2Zv6ir96++7ff/euPfvrTr1YS4MtX//zdP/76d//8o2+/
Ur7+1bf/8Lv3//pv//JbqxvhZR50Ks5tfvzffver3/4acBTQF55EpQzq5av//ut//G4C+u5//NuvfvOv+runyNrvDubnaPHL
X//2n/7lRwaBSfZmFhHCz6+v0TbMb7QdoP0tv/j1P2hnAYQJmCZkzr19++2v/u273xJI9/TPdnqRd5VNeISJueDOvf1P//Lb
3/zqf9i0sEig2bjnF/3sOx3NL7WF1wKW83Ds518eA1F62H+diGEX6GWOlxf82W9//Y+/+s2cEJa0UwZ9bvTTNxUO2frpZ53l
04ThPUSul/Tcf/3bn/0Vn4xMh7wg9Mcc/oC9dZkf/flrPhuwz3j5+c++/esSwxe1dawRysBbAu1lgN/+tdruX0IM7OF4avSX
f5mk83eIx1Mnf/7Nm74C77CkdNuqvzxuLZTrWwurFGKOjHsvchlfQo7sKkLVr7j4yU/+Wi1Za2ClMLMlZ1+6+ZNvVCcmBJhc
97dI0QnJ3ibDLHvorEp3DkeYWH1r0drIR4sRn2CItUh8yyi3NZ8SJ1RYrfL889988/bjUhKR6+fx3CZDdSoSBzyG6T4ZKfY5
nbKQ9nPH6LffxMG5jCytcSaen/3yR38RhtQvQU1yvgaJ4/3SjthHC6sIYXnnt8Ux+Htl6ux1Ov/8p7/48bff/ugvotLYl1Am
vVsRjtNa1g5FVfD/g76uzGFVrKZTh3TqgqhuxB7BkDnB0Q6XNokREvT2GlMitBOlc34GG12HXSqhWFEOE8cnMLb2etZlldkE
9tGdHNWg1jZCPJscb7eV9+03x/zj9+0tv9CxRvO9TR7ZrILGjVCieC+SmVVnOvjJN5FrN+PXeJEHf6WMoX7JPc03GDu/r6qW
dFUVvsQE5nky/urtmy8hfck6H02OnrTrjCmP0NmonA1r8TQWYsUqmowHms5hLgnL97/g3SKPJjrw823Rqq4wl/V4TQ+4yJmk
Z7/n+9vLXFGPv6bJh6+/fvs3bz+JHwE2UhOgGHVCHiFHvjfffn375u2bH4WoDJ6LxqjMqk1cXmCGor0g4AXtgdglNjZIbHDl
Jc6X08Pj+N2xVp9+V7Zd5cDb4/ONvX/qnpLXj5RuviRlVmFMgXhvZ0w1jjzX7AcvcgINz/Og8qWQQmyux8OKbkrlyRdku7b5
+//1vwG3J43k
""".replace("\n", "").strip()

def load_embedded_tables():
    raw = zlib.decompress(base64.b64decode(PAYLOAD_B64))
    sha = hashlib.sha256(raw).hexdigest()
    assert sha.startswith(EXPECTED_SHA256_PREFIX), f"Payload integrity mismatch: {sha}"
    return json.loads(raw.decode("utf-8"))

# Exact Maltsev et al. (2025, arXiv:2503.23856 Tables 3 & 4) M_CO direct-BH boundaries (Msun)
MALTSEV_MCO = {
    "Zsun": {
        "Single": (6.6, 7.2, 13.0),
        "CaseC":  (6.6, 7.1, 13.2),
        "CaseBl": (7.7, 8.3, 15.2),
        "CaseBe": (7.8, 8.3, 15.3),
        "CaseA":  (7.4, 8.4, 15.4),
    },
    "0.1Zsun": {
        "Single": (6.1, 6.6, 12.9),
        "CaseC":  (6.3, 7.1, 12.3),
        "CaseBl": (7.0, 7.9, 14.0),
        "CaseBe": (6.9, 7.9, 13.5),
        "CaseA":  (6.9, 7.4, 13.7),
    },
}

# Physical constants (CGS)
H_P = 6.62607015e-27
C_C = 2.99792458e10
K_B = 1.380649e-16
SIGMA_SB = 5.670374419e-5
L_SUN = 3.828e33
M_SUN_G = 1.98847e33
AU_CM = 1.495978707e13
PC_CM = 3.085677581e18
YR_S = 365.25 * 86400.0

# Empirical stellar merger benchmark from Fores-Toribio & Kochanek (2026, arXiv:2604.05019 Tables 6-7):
# All 11 Galactic (Table 6, DUSTY) + Extragalactic (Table 7) stellar mergers:
# (Name, logL_prog, logL_remn, dt_yr)
MERGERS_FK26 = [
    ("BLG-360",       1.75, 3.12, 18.0),
    ("V838 Mon",      2.87, 4.37, 17.0),
    ("V1309 Sco",     1.22, 2.32,  4.0),
    ("V4332 Sgr",     0.04, 2.13, 13.0),
    ("AT 2015dl",     4.94, 5.57,  1.37),
    ("AT 2018bwo",    4.26, 5.17,  6.0),
    ("AT 2019zhd",    3.00, 4.00,  3.0),
    ("AT 2020hat",    3.47, 6.04,  0.27),
    ("AT 2021biy",    5.00, 5.62,  3.0),
    ("AT 2021blu",    4.61, 5.52,  3.0),
    ("M31-LRN-2015",  2.65, 3.66, 10.0),
]

# ==============================================================================
# HELPER FUNCTIONS: IMF, PLANCK AB, COSMOLOGY, MIE, NEWTON-RAPHSON 1D RT
# ==============================================================================

def imf_weights(masses, m_lo=30.0, m_hi=100.0, alpha=2.35):
    """Exact Voronoi IMF weights int_{lo}^{hi} M^{-alpha} dM normalized on [m_lo, m_hi]."""
    ms = sorted(masses)
    edges = []
    for i, m in enumerate(ms):
        lo = m_lo if i == 0 else max(m_lo, 0.5 * (ms[i - 1] + m))
        hi = m_hi if i == len(ms) - 1 else min(m_hi, 0.5 * (m + ms[i + 1]))
        edges.append((lo, hi))
    norm = m_lo ** (1.0 - alpha) - m_hi ** (1.0 - alpha)
    w = {m: max(0.0, (lo ** (1.0 - alpha) - hi ** (1.0 - alpha)) / norm) for m, (lo, hi) in zip(ms, edges)}
    s = sum(w.values())
    return {m: v / s for m, v in w.items()}

def maltsev_bh(m_co, zkey, case):
    m1, m2, m3 = MALTSEV_MCO[zkey][case]
    return (m1 <= m_co <= m2) or (m_co > m3)

def classify_bh_outcome(m_final, m_he, R=None, Teff=None, Xenv=None, is_single_lowZ=False):
    """
    Physical envelope-structure classification anchored to:
    - Ivanov & Fernandez (2021, 2101.02712): xi_env = M_final/R_*; RSG/YSG (xi<=0.15) -> Faint_Red;
      BSG/LBV moderate compactness (xi<=0.60, e.g. B25 xi=0.12) -> Fast_Blue;
      ultra-compact BSG (xi>0.60, e.g. B80 xi=0.79, S40 xi=1.3) -> Silent_BSG;
      bare WR (M_H < 0.05 Msun or X_env < 0.05) -> Silent_WR.
    - Antoni & Quataert (2023, 2301.05237) & Paradiso et al. (2026, 2605.05289).
    """
    m_h = max(0.0, m_final - m_he) if m_he > 0.0 else 0.0
    if m_h < 0.05 or (Xenv is not None and Xenv < 0.05):
        return "Silent_WR"
    if R is not None and Teff is not None:
        xi_env = m_final / max(R, 0.1)
        if Teff <= 7500.0 and R >= 200.0 and xi_env <= 0.15:
            return "Faint_Red"
        elif xi_env <= 0.60 and R >= 25.0:
            return "Fast_Blue"
        else:
            return "Silent_BSG"
    if is_single_lowZ and m_h >= 1.0:
        return "Faint_Red"
    return "Silent_WR"

def bc_ab(T_K, lam_um):
    """Exact Planck blackbody AB bolometric correction M_AB(lam) - M_bol (3631 Jy ZP)."""
    lam_cm = lam_um * 1e-4
    nu = C_C / lam_cm
    x = (H_P * nu) / (K_B * T_K)
    B_nu = (2.0 * H_P * nu ** 3 / C_C ** 2) / math.expm1(x)
    L_nu = L_SUN * math.pi * B_nu / (SIGMA_SB * T_K ** 4)
    F_nu_10pc = L_nu / (4.0 * math.pi * (10.0 * PC_CM) ** 2)
    M_AB_1Lsun = -2.5 * math.log10(F_nu_10pc / 3.631e-20)
    return M_AB_1Lsun - 4.74

def antoni25_rhd(M_ej, E_ej, R_rsun):
    """Antoni, Jiang & Quataert (2025, 2509.16308) Athena++ RHD Eqs. (8)-(9)."""
    L_pl = 2.46e38 * (M_ej / 10.0) ** (-0.80) * (E_ej / 1e47) ** 0.94 * (R_rsun / 500.0) ** 1.30
    t_pl = 521.0 * (M_ej / 10.0) ** 0.53 * (E_ej / 1e47) ** (-0.20) * (R_rsun / 500.0) ** 0.25
    M_bol = 4.74 - 2.5 * math.log10(L_pl / L_SUN)
    return L_pl, t_pl, M_bol

def popov93(M_ej, E_ej, R_rsun):
    """Popov (1993) classical scaling (as given in 2509.16308 Eqs. 6-7)."""
    L_pl = 1.64e42 * (R_rsun / 500.0) ** (2.0 / 3.0) * (E_ej / 1e51) ** (5.0 / 6.0) * (M_ej / 10.0) ** (-0.5)
    t_pl = 99.0 * (M_ej / 10.0) ** 0.5 * (R_rsun / 500.0) ** (1.0 / 6.0) * (E_ej / 1e51) ** (-1.0 / 6.0)
    M_bol = 4.74 - 2.5 * math.log10(L_pl / L_SUN)
    return L_pl, t_pl, M_bol

def mie_q(x, m):
    """Exact Bohren & Huffman (1983) Mie efficiencies (Q_ext, Q_sca, Q_abs, g)."""
    if x < 1e-8:
        m2 = m * m
        K = (m2 - 1.0) / (m2 + 2.0)
        qsca = (8.0 / 3.0) * (x ** 4) * (abs(K) ** 2)
        qabs = 4.0 * x * K.imag
        return qsca + qabs, qsca, qabs, 0.0
    nstop = int(math.ceil(x + 4.0 * (x ** (1.0 / 3.0)) + 2.0))
    mx = m * x
    nmx = int(max(nstop, math.ceil(abs(mx))) + 20)
    D = np.zeros(nmx + 1, dtype=np.complex128)
    for n in range(nmx - 1, -1, -1):
        rn = (n + 1.0) / mx
        D[n] = rn - 1.0 / (D[n + 1] + rn)
    psi0, psi1 = math.cos(x), math.sin(x)
    chi0, chi1 = -math.sin(x), math.cos(x)
    xi0, xi1 = complex(psi0, -chi0), complex(psi1, -chi1)
    qext = qsca = gsum = 0.0
    ap = bp = 0.0j
    for n in range(1, nstop + 1):
        fn = (2.0 * n - 1.0) / x
        psi = fn * psi1 - psi0
        chi = fn * chi1 - chi0
        xi = complex(psi, -chi)
        dn = D[n]
        an = ((dn / m + n / x) * psi - psi1) / ((dn / m + n / x) * xi - xi1)
        bn = ((dn * m + n / x) * psi - psi1) / ((dn * m + n / x) * xi - xi1)
        qext += (2.0 * n + 1.0) * (an.real + bn.real)
        qsca += (2.0 * n + 1.0) * (abs(an) ** 2 + abs(bn) ** 2)
        if n > 1:
            gsum += ((n - 1.0) * (n + 1.0) / n) * (ap * an.conjugate() + bp * bn.conjugate()).real
        gsum += ((2.0 * n + 1.0) / (n * (n + 1.0))) * (an * bn.conjugate()).real
        psi0, psi1, chi0, chi1, xi0, xi1, ap, bp = psi1, psi, chi1, chi, xi1, xi, an, bn
    qext *= 2.0 / (x * x)
    qsca *= 2.0 / (x * x)
    qabs = max(0.0, qext - qsca)
    g = (4.0 / (x * x * qsca)) * gsum if qsca > 0.0 else 0.0
    return qext, qsca, qabs, g

def make_lam_grid(nlam=220):
    lg = np.geomspace(0.15, 200.0, nlam)
    lc = lg * 1e-4
    w = np.zeros_like(lc)
    w[0] = 0.5 * (lc[1] - lc[0])
    w[-1] = 0.5 * (lc[-1] - lc[-2])
    w[1:-1] = 0.5 * (lc[2:] - lc[:-2])
    return lg, lc, w

def compute_dust_opacities(data, lam_grid, kind="sil", a_um=0.05, mrn=False, a_min=0.005, a_max=0.25):
    rho = 3.5 if kind == "sil" else 2.26
    if mrn:
        a_grid = np.geomspace(a_min, a_max, 25)
        dn_da = a_grid ** (-3.5)
        m_tot = trapezoid((4.0 / 3.0) * math.pi * rho * (a_grid * 1e-4) ** 3 * dn_da, a_grid)
    ls, rs, is_ = [np.array(x) for x in data["SIL"]]
    lpa, rpa, ipa = [np.array(x) for x in data["GPA"]]
    lpe, rpe, ipe = [np.array(x) for x in data["GPE"]]
    kabs = np.zeros_like(lam_grid)
    ksca = np.zeros_like(lam_grid)
    g_arr = np.zeros_like(lam_grid)
    for i, w in enumerate(lam_grid):
        if kind == "sil":
            m = complex(np.interp(w, ls, rs), np.interp(w, ls, is_))
            if not mrn:
                _, qs, qa, g = mie_q(2.0 * math.pi * a_um / w, m)
                fac = 0.75 / (rho * a_um * 1e-4)
                kabs[i], ksca[i], g_arr[i] = qa * fac, qs * fac, g
            else:
                sa, ss, sg = np.zeros(len(a_grid)), np.zeros(len(a_grid)), np.zeros(len(a_grid))
                for j, a in enumerate(a_grid):
                    _, qs, qa, g = mie_q(2.0 * math.pi * a / w, m)
                    cs = math.pi * (a * 1e-4) ** 2
                    sa[j], ss[j], sg[j] = cs * qa, cs * qs, cs * qs * g
                kabs[i] = trapezoid(sa * dn_da, a_grid) / m_tot
                ksca[i] = trapezoid(ss * dn_da, a_grid) / m_tot
                g_arr[i] = trapezoid(sg * dn_da, a_grid) / max(1e-30, trapezoid(ss * dn_da, a_grid))
        else:
            mpa = complex(np.interp(w, lpa, rpa), np.interp(w, lpa, ipa))
            mpe = complex(np.interp(w, lpe, rpe), np.interp(w, lpe, ipe))
            if not mrn:
                _, qs1, qa1, g1 = mie_q(2.0 * math.pi * a_um / w, mpa)
                _, qs2, qa2, g2 = mie_q(2.0 * math.pi * a_um / w, mpe)
                qa = (qa1 + 2.0 * qa2) / 3.0
                qs = (qs1 + 2.0 * qs2) / 3.0
                g = (qs1 * g1 + 2.0 * qs2 * g2) / max(1e-30, qs1 + 2.0 * qs2)
                fac = 0.75 / (rho * a_um * 1e-4)
                kabs[i], ksca[i], g_arr[i] = qa * fac, qs * fac, g
            else:
                sa, ss, sg = np.zeros(len(a_grid)), np.zeros(len(a_grid)), np.zeros(len(a_grid))
                for j, a in enumerate(a_grid):
                    _, qs1, qa1, g1 = mie_q(2.0 * math.pi * a / w, mpa)
                    _, qs2, qa2, g2 = mie_q(2.0 * math.pi * a / w, mpe)
                    qa = (qa1 + 2.0 * qa2) / 3.0
                    qs = (qs1 + 2.0 * qs2) / 3.0
                    g = (qs1 * g1 + 2.0 * qs2 * g2) / max(1e-30, qs1 + 2.0 * qs2)
                    cs = math.pi * (a * 1e-4) ** 2
                    sa[j], ss[j], sg[j] = cs * qa, cs * qs, cs * qs * g
                kabs[i] = trapezoid(sa * dn_da, a_grid) / m_tot
                ksca[i] = trapezoid(ss * dn_da, a_grid) / m_tot
                g_arr[i] = trapezoid(sg * dn_da, a_grid) / max(1e-30, trapezoid(ss * dn_da, a_grid))
    return kabs, ksca, kabs + ksca, g_arr

def B_and_dBdT(lam_cm, T):
    u = (H_P * C_C) / (lam_cm * K_B * T)
    uc = np.clip(u, 1e-6, 700.0)
    ex = np.exp(uc)
    exm1 = np.expm1(uc)
    B = (2.0 * H_P * C_C ** 2 / lam_cm ** 5) / exm1
    fac = np.where(u < 650.0, (uc * ex / exm1) / T, 0.0)
    return B, B * fac

def solve_rt_newton(L_Lsun, T_star, R_in_AU, Y, tau_V, lam_grid, lam_cm, w_lam, kabs, ksca, g_arr, nr=32):
    """
    Newton-Raphson analytical-Jacobian 1D spherical multi-shell radiative equilibrium solver.
    Enforces bolometric energy conservation |L_out/L_in - 1| < 1e-10 across tau_V in [0.1, 500].
    """
    L_star = L_Lsun * L_SUN
    R_in = R_in_AU * AU_CM
    R_out = Y * R_in
    k_ext = kabs + ksca
    k_tr = kabs + (1.0 - g_arr) * ksca
    kV_ext = float(np.interp(0.55, lam_grid, k_ext))

    r_edges = np.geomspace(R_in, R_out, nr + 1)
    dr = r_edges[1:] - r_edges[:-1]
    rho0 = tau_V / (kV_ext * R_in * (1.0 - 1.0 / Y))
    dM_shell = 4.0 * math.pi * rho0 * (R_in ** 2) * dr
    M_dust_msun = float(np.sum(dM_shell)) / M_SUN_G

    dcol = rho0 * (R_in ** 2) * (1.0 / r_edges[:-1] - 1.0 / r_edges[1:])
    dtau_abs = np.outer(dcol, kabs)
    dtau_tr = np.outer(dcol, k_tr)
    tau_left_tr = np.vstack([np.zeros((1, len(lam_cm))), np.cumsum(dtau_tr, axis=0)[:-1]])
    tau_tot_tr = np.sum(dtau_tr, axis=0)

    B_st, _ = B_and_dBdT(lam_cm[None, :], np.array([[T_star]]))
    B_st = B_st[0]
    L_star_lam = L_star * B_st / np.dot(B_st, w_lam)
    abs_star_lam = L_star_lam[None, :] * (np.exp(-tau_left_tr) - np.exp(-np.cumsum(dtau_tr, axis=0)))
    E_star_abs = abs_star_lam @ w_lam

    mu_eff = 0.65
    dt = dtau_abs / mu_eff
    atten = np.exp(-dt)
    absf = 1.0 - atten
    half_att = np.sqrt(atten)
    nlam = len(lam_cm)
    A_mat = np.zeros((nr, nr, nlam))
    P_esc = np.zeros((nr, nlam))
    for j in range(nr):
        flux = 0.5 * half_att[j]
        A_mat[j, j] += 0.5 * (1.0 - half_att[j])
        for i in range(j + 1, nr):
            A_mat[i, j] += flux * absf[i]
            flux = flux * atten[i]
        P_esc[j] += flux
        flux = 0.5 * half_att[j]
        A_mat[j, j] += 0.5 * (1.0 - half_att[j])
        for i in range(j - 1, -1, -1):
            A_mat[i, j] += flux * absf[i]
            flux = flux * atten[i]
        for i in range(0, nr):
            A_mat[i, j] += flux * absf[i]
            flux = flux * atten[i]
        P_esc[j] += flux

    AW = A_mat * w_lam[None, None, :]
    r_mid = np.sqrt(r_edges[:-1] * r_edges[1:])
    T_guess = max(150.0, min(2000.0, (L_star / (16.0 * math.pi * SIGMA_SB * R_in ** 2)) ** 0.25 * (1.0 + 0.1 * tau_V) ** 0.25))
    T_r = T_guess * (r_mid / R_in) ** (-0.45)

    for it in range(30):
        B_mat, dB_mat = B_and_dBdT(lam_cm[None, :], T_r[:, None])
        pref = (4.0 * math.pi * dM_shell[:, None]) * kabs[None, :]
        L_em = pref * B_mat
        dL_dT = pref * dB_mat
        F = (L_em @ w_lam) - np.einsum("ijl,jl->i", AW, L_em) - E_star_abs
        if np.max(np.abs(F)) / (np.sum(E_star_abs) / nr) < 1e-11:
            break
        J = np.diag(dL_dT @ w_lam) - np.einsum("ijl,jl->ij", AW, dL_dT)
        dT = np.linalg.solve(J, -F)
        alpha = 1.0
        while np.any(T_r + alpha * dT <= 10.0) or np.any(T_r + alpha * dT >= 5000.0):
            alpha *= 0.5
        fnorm = np.linalg.norm(F)
        for _ in range(8):
            Tt = T_r + alpha * dT
            Bt, _ = B_and_dBdT(lam_cm[None, :], Tt[:, None])
            Lt = pref * Bt
            Ft = (Lt @ w_lam) - np.einsum("ijl,jl->i", AW, Lt) - E_star_abs
            if np.linalg.norm(Ft) < fnorm or alpha < 1e-3:
                T_r = Tt
                break
            alpha *= 0.5

    B_mat, _ = B_and_dBdT(lam_cm[None, :], T_r[:, None])
    L_em = (4.0 * math.pi * dM_shell[:, None]) * kabs[None, :] * B_mat
    L_tot_lam = np.sum(P_esc * L_em, axis=0) + L_star_lam * np.exp(-tau_tot_tr)
    L_tot_out = float(np.dot(L_tot_lam, w_lam))
    return L_tot_lam, T_r, M_dust_msun, L_tot_out / L_star, it + 1

def synth_uJy(lam_grid, L_lam, D_Mpc, f_um):
    D_cm = D_Mpc * 1e6 * PC_CM
    L_at = float(np.interp(f_um, lam_grid, L_lam))
    lam_cm = f_um * 1e-4
    F_nu = (lam_cm ** 2 / C_C) * L_at / (4.0 * math.pi * D_cm ** 2)
    return F_nu / 1e-29

def band_Lsun(lam_grid, L_lam, l1, l2):
    m = (lam_grid >= l1) & (lam_grid <= l2)
    return float(trapezoid(L_lam[m], lam_grid[m] * 1e-4)) / L_SUN

def effective_beta(kabs, lam_cm, w_lam, T_ref):
    def kp(T):
        B, _ = B_and_dBdT(lam_cm[None, :], np.array([[T]]))
        return float(np.dot(kabs * B[0], w_lam) / np.dot(B[0], w_lam))
    dT = 0.02 * T_ref
    return math.log(kp(T_ref + dT) / kp(T_ref - dT)) / math.log((T_ref + dT) / (T_ref - dT))

# ==============================================================================
# SUITE 1: PILLAR 1 — BINARY-RESOLVED 30-100 MSUN OUTCOME SYNTHESIS (M_ini BASIS)
# ==============================================================================
def run_suite_1(data):
    print("=" * 80)
    print("SUITE 1: PILLAR 1 — BIRTH-MASS (M_ini in [30, 100] M_sun) OUTCOME SYNTHESIS")
    print("=" * 80)
    s23_z = data["S23_Z"]
    s23_z10 = data["S23_Z10"]
    s24 = data["S24"]
    lc18 = data["LC18"]
    s16 = data["S16"]

    def s23_channel(rows, zkey, case, m_lo=30.0, m_hi=100.0, alpha=2.35):
        sub = [r for r in rows if r[1] == case and m_lo <= r[0] <= m_hi]
        w = imf_weights([r[0] for r in sub], m_lo, m_hi, alpha)
        out_m16 = {"SN": 0.0, "Faint_Red": 0.0, "Fast_Blue": 0.0, "Silent_BSG": 0.0, "Silent_WR": 0.0}
        f_bh_mal = 0.0
        for r in sub:
            m_ini, _, mf, mhe, mco, xi, sc, bh = r
            if maltsev_bh(mco, zkey, case):
                f_bh_mal += w[m_ini]
            if not bh:
                out_m16["SN"] += w[m_ini]
            else:
                c = classify_bh_outcome(mf, mhe, is_single_lowZ=(zkey == "0.1Zsun" and case == "Single"))
                out_m16[c] += w[m_ini]
        return out_m16, f_bh_mal

    def s24_single(m_lo=30.0, m_hi=100.0, lbv_strip=False, alpha=2.35):
        sub = [r for r in s24 if r[1] == "Single" and m_lo <= r[0] <= m_hi]
        w = imf_weights([r[0] for r in sub], m_lo, m_hi, alpha)
        out = {"SN": 0.0, "Faint_Red": 0.0, "Fast_Blue": 0.0, "Silent_BSG": 0.0, "Silent_WR": 0.0}
        for r in sub:
            m_ini, _, _, mf, mhe, _, _, bh, logL, logT, R, Xenv, dt_lbv = r
            if not bh:
                out["SN"] += w[m_ini]
            elif lbv_strip and dt_lbv > 1.0:
                out["Silent_WR"] += w[m_ini]
            else:
                out[classify_bh_outcome(mf, mhe, R, 10.0 ** logT, Xenv)] += w[m_ini]
        return out

    def s23_donors(rows, zkey, m_lo=30.0, m_hi=100.0, alpha=2.35, cw=(0.25, 0.35, 0.35, 0.05)):
        tot = {"SN": 0.0, "Faint_Red": 0.0, "Fast_Blue": 0.0, "Silent_BSG": 0.0, "Silent_WR": 0.0}
        for cname, w_c in zip(["CaseA", "CaseBe", "CaseBl", "CaseC"], cw):
            d, _ = s23_channel(rows, zkey, cname, m_lo, m_hi, alpha)
            for k in tot:
                tot[k] += w_c * d[k]
        return tot

    def s24_accmrg_ini(m_lo=30.0, m_hi=100.0, lbv_strip=False, alpha=2.35, f_acc_max=2.0):
        """Strictly birth-mass M_ini in [m_lo, m_hi] accretor/merger weighting on Schneider+2024."""
        case_w = {"CaseAe": 0.125, "CaseAl": 0.125, "CaseBe": 0.325, "CaseBl": 0.325, "CaseC": 0.10}
        tot = {"SN": 0.0, "Faint_Red": 0.0, "Fast_Blue": 0.0, "Silent_BSG": 0.0, "Silent_WR": 0.0}
        sub = [r for r in s24 if 0.0 < r[2] <= f_acc_max and m_lo <= r[0] <= m_hi]
        ms = sorted(set(r[0] for r in sub))
        mw = imf_weights(ms, m_lo, m_hi, alpha)
        for m in ms:
            m_rows = [r for r in sub if r[0] == m]
            by_c = {}
            for r in m_rows:
                by_c.setdefault(r[1], []).append(r)
            cws = sum(case_w[c] for c in by_c)
            for c, clist in by_c.items():
                we = mw[m] * (case_w[c] / cws) / len(clist)
                for r in clist:
                    _, _, _, mf, mhe, _, _, bh, _, logT, R, Xenv, dt_lbv = r
                    if not bh:
                        tot["SN"] += we
                    elif lbv_strip and dt_lbv > 1.0:
                        tot["Silent_WR"] += we
                    else:
                        tot[classify_bh_outcome(mf, mhe, R, 10.0 ** logT, Xenv)] += we
        return tot

    def mix_sana(ds, dd, da, f_bin=1.0):
        # Sana+2012 (1207.6397 Fig. 2, birth-star basis): 29% eff single, 33% stripped donor, 38% merger (24%) + accretor (14%)
        ws, wd, wa = 1.0 - 0.71 * f_bin, 0.33 * f_bin, 0.38 * f_bin
        return {k: ws * ds[k] + wd * dd[k] + wa * da[k] for k in ds}

    # 1A. Individual S23 channels (M16 vs Maltsev+2025 Tables 3-4)
    print("\n[1A] Schneider+2023 (2305.02380) & Maltsev+2025 (2503.23856 Tables 3-4) by Channel (M_ini in [30,100], alpha=2.35):")
    for zlbl, rows, zkey in [("Z_sun", s23_z, "Zsun"), ("0.1 Z_sun", s23_z10, "0.1Zsun")]:
        print(f"  -- {zlbl} --")
        for c in ["Single", "CaseA", "CaseBe", "CaseBl", "CaseC"]:
            d, fmal = s23_channel(rows, zkey, c)
            fbh = 1.0 - d["SN"]
            print(f"    {c:6s}: f_BH(M16)={fbh:.3f}, f_BH(Maltsev25)={fmal:.3f} | Red={d['Faint_Red']:.3f}, SilWR={d['Silent_WR']:.3f}")

    # 1B. Sana+2012 birth-mass (M_ini) binary populations at Z_sun, 0.1 Z_sun, and Local-Z (70/30)
    ds_z_n = s24_single(lbv_strip=False)
    ds_z_l = s24_single(lbv_strip=True)
    dd_z = s23_donors(s23_z, "Zsun")
    da_z_n = s24_accmrg_ini(lbv_strip=False)
    da_z_l = s24_accmrg_ini(lbv_strip=True)

    pop_z_bin_n = mix_sana(ds_z_n, dd_z, da_z_n, 1.0)
    pop_z_bin_l = mix_sana(ds_z_l, dd_z, da_z_l, 1.0)

    ds_10, _ = s23_channel(s23_z10, "0.1Zsun", "Single")
    dd_10 = s23_donors(s23_z10, "0.1Zsun")
    # At 0.1 Z_sun: 67% retain H-rich RSG/YSG envelope (29% single + 38% accretor/merger approx by single), 33% stripped WR donors
    pop_10_bin = {k: 0.67 * ds_10[k] + 0.33 * dd_10[k] for k in ds_10}

    # Local-Z mix: 70% Z_sun + 30% 0.1 Z_sun (strictly M_ini birth-mass basis)
    pop_loc_bin_n = {k: 0.70 * pop_z_bin_n[k] + 0.30 * pop_10_bin[k] for k in ds_10}
    pop_loc_bin_l = {k: 0.70 * pop_z_bin_l[k] + 0.30 * pop_10_bin[k] for k in ds_10}
    pop_loc_sng_l = {k: 0.70 * ds_z_l[k] + 0.30 * ds_10[k] for k in ds_10}

    print("\n[1B] Full Binary-Resolved Populations Strictly on Birth-Mass Basis (M_ini in [30, 100] Msun, alpha=2.35):")
    for lbl, d in [
        ("Z_sun Single (LBV=True)",           ds_z_l),
        ("Z_sun Single (LBV=False)",          ds_z_n),
        ("Z_sun Stripped Donors (S23)",       dd_z),
        ("Z_sun Acc/Mrg (M_ini, LBV=False)",  da_z_n),
        ("Z_sun Acc/Mrg (M_ini, LBV=True)",   da_z_l),
        ("Z_sun Binary (M_ini, LBV=False)",   pop_z_bin_n),
        ("Z_sun Binary (M_ini, LBV=True)",    pop_z_bin_l),
        ("0.1Z Single (S23)",                 ds_10),
        ("0.1Z Stripped Donors (S23)",        dd_10),
        ("0.1Z Binary (33% stripped)",        pop_10_bin),
        ("Local-Z 70/30 Binary (LBV=False)",  pop_loc_bin_n),
        ("Local-Z 70/30 Binary (LBV=True)",   pop_loc_bin_l),
        ("Local-Z 70/30 Single (LBV=True)",   pop_loc_sng_l),
    ]:
        fbh = 1.0 - d["SN"]
        sil = d["Silent_BSG"] + d["Silent_WR"]
        assert abs(sum(d.values()) - 1.0) < 1e-9
        print(f"  {lbl:34s}: f_BH={fbh:.3f} | Red={d['Faint_Red']:.3f} Blue={d['Fast_Blue']:.3f} SilBSG={d['Silent_BSG']:.3f} SilWR={d['Silent_WR']:.3f} (TotSil={sil:.3f})")

    # Audit of Faint-Red S24 accretors/mergers: why full LBV gives strictly 0.000 on M_ini >= 30
    fr_ge30 = [r for r in s24 if r[2] > 0 and r[0] >= 30.0 and r[7] == 1 and classify_bh_outcome(r[3], r[4], r[10], 10.0 ** r[9], r[11]) == "Faint_Red"]
    fr_ge30_lbv_surv = [r for r in fr_ge30 if r[12] <= 1.0]
    fr_sub30_meff_lbv_surv = [r for r in s24 if r[2] > 0 and r[0] < 30.0 and r[0] * (1.0 + r[2]) >= 30.0 and r[7] == 1 and r[12] <= 1.0 and classify_bh_outcome(r[3], r[4], r[10], 10.0 ** r[9], r[11]) == "Faint_Red"]
    min_dt_lbv_ge30 = min(r[12] for r in fr_ge30)
    max_dt_lbv_ge30 = max(r[12] for r in fr_ge30)
    sub30_minis = sorted(set(r[0] for r in fr_sub30_meff_lbv_surv))
    print(f"\n  [Birth-Mass LBV Audit (S24)]:")
    print(f"    M_ini>=30 Faint-Red BH accretors/mergers (LBV=False): {len(fr_ge30)} rows (M_ini in {sorted(set(r[0] for r in fr_ge30))}), ALL have dt_LBV in [{min_dt_lbv_ge30:.1f}, {max_dt_lbv_ge30:.1f}] x 10^4 yr > 10^4 yr")
    print(f"    M_ini>=30 Faint-Red surviving full LBV stripping (dt_LBV<=1e4 yr): {len(fr_ge30_lbv_surv)} rows -> Z_sun Faint-Red (LBV=True) = {pop_z_bin_l['Faint_Red']:.3f}")
    print(f"    Excluded M_ini<30 interlopers reaching M_eff>=30 with dt_LBV<=1e4 yr: {len(fr_sub30_meff_lbv_surv)} rows, ALL born at M_ini in {sub30_minis} Msun (excluded from 30-100 Msun birth-mass counts)")

    # Key Pillar 1 scientific assertions (birth-mass basis):
    assert (1.0 - dd_z["SN"]) < 0.35 and (1.0 - ds_z_l["SN"]) > 0.80, "Solar-Z stripping must slash f_BH via 37-65 Msun SN Ib/Ic island"
    assert ds_z_l["Faint_Red"] == 0.0 and ds_z_n["Faint_Red"] == 0.0, "Single Z_sun stars have 0 Faint-Red"
    assert pop_z_bin_l["Faint_Red"] == 0.0 and len(fr_ge30_lbv_surv) == 0, "Under full LBV stripping on M_ini>=30 basis, Z_sun Faint-Red must be strictly 0.000"
    assert pop_z_bin_n["Faint_Red"] > 0.025 and sub30_minis == [20.0, 23.0], "Without LBV stripping, Z_sun binary Faint-Red = 0.027; sub-30 LBV-free interlopers are 20 & 23 Msun"
    assert ds_10["Silent_WR"] == 0.0 and pop_10_bin["Silent_WR"] > 0.20, "Binary stripping at 0.1 Z_sun must convert ~21% to Silent WR"

    # 1C. Birth-mass bin breakdown inside [30-45], [45-70], [70-100] Msun (strictly M_ini basis)
    print("\n[1C] Birth-Mass Dependence Inside 30-100 Msun (Strictly M_ini Basis; note S24 grid terminates at 70-75 Msun):")
    for b0, b1 in [(30.0, 45.0), (45.0, 70.0), (70.0, 100.0)]:
        pz_f = mix_sana(s24_single(b0, b1, False), s23_donors(s23_z, "Zsun", b0, b1), s24_accmrg_ini(b0, b1, False))
        pz_t = mix_sana(s24_single(b0, b1, True), s23_donors(s23_z, "Zsun", b0, b1), s24_accmrg_ini(b0, b1, True))
        p10s, _ = s23_channel(s23_z10, "0.1Zsun", "Single", b0, b1)
        p10d = s23_donors(s23_z10, "0.1Zsun", b0, b1)
        p10 = {k: 0.67 * p10s[k] + 0.33 * p10d[k] for k in p10s}
        print(f"  [{b0:4.0f}-{b1:3.0f} Msun] Z_sun(LBV=F): f_BH={1-pz_f['SN']:.3f}(R={pz_f['Faint_Red']:.3f},B={pz_f['Fast_Blue']:.3f},S={pz_f['Silent_BSG']+pz_f['Silent_WR']:.3f}) | Z_sun(LBV=T): f_BH={1-pz_t['SN']:.3f}(R={pz_t['Faint_Red']:.3f},S={pz_t['Silent_WR']:.3f}) | 0.1Z: f_BH={1-p10['SN']:.3f}(R={p10['Faint_Red']:.3f},S={p10['Silent_WR']:.3f})")

    # 1D. Sensitivity sweeps (strictly M_ini basis): f_bin, IMF alpha, f_acc<=1.0, 3D Burrows+24, Sukhbold+16, LC18
    print("\n[1D] Sensitivity Sweeps (M_ini Basis: f_bin, IMF alpha, f_acc<=1.0, 3D Burrows+24, Sukhbold+16, LC18 v_rot):")
    for fb in [0.0, 0.5, 1.0]:
        pm_f = mix_sana(ds_z_n, dd_z, da_z_n, fb)
        pm_t = mix_sana(ds_z_l, dd_z, da_z_l, fb)
        print(f"  Z_sun f_bin={fb:.1f} (M_ini): LBV=F f_BH={1-pm_f['SN']:.3f}(R={pm_f['Faint_Red']:.3f},B={pm_f['Fast_Blue']:.3f},S={pm_f['Silent_BSG']+pm_f['Silent_WR']:.3f}) | LBV=T f_BH={1-pm_t['SN']:.3f}(R={pm_t['Faint_Red']:.3f},S={pm_t['Silent_WR']:.3f})")
    for al in [1.90, 2.35, 2.70]:
        pm_f = mix_sana(s24_single(lbv_strip=False, alpha=al), s23_donors(s23_z, "Zsun", alpha=al), s24_accmrg_ini(lbv_strip=False, alpha=al))
        pm_t = mix_sana(s24_single(lbv_strip=True, alpha=al), s23_donors(s23_z, "Zsun", alpha=al), s24_accmrg_ini(lbv_strip=True, alpha=al))
        print(f"  Z_sun alpha={al:.2f} (M_ini): LBV=F f_BH={1-pm_f['SN']:.3f}(R={pm_f['Faint_Red']:.3f},B={pm_f['Fast_Blue']:.3f},S={pm_f['Silent_BSG']+pm_f['Silent_WR']:.3f}) | LBV=T f_BH={1-pm_t['SN']:.3f}(R={pm_t['Faint_Red']:.3f},S={pm_t['Silent_WR']:.3f})")
    # Binary-only f_acc <= 1.0 check (excluding triple/cluster f_acc=1.5, 2.0):
    da_z_n_b1 = s24_accmrg_ini(lbv_strip=False, f_acc_max=1.0)
    da_z_l_b1 = s24_accmrg_ini(lbv_strip=True, f_acc_max=1.0)
    pz_n_b1 = mix_sana(ds_z_n, dd_z, da_z_n_b1, 1.0)
    pz_l_b1 = mix_sana(ds_z_l, dd_z, da_z_l_b1, 1.0)
    assert pz_l_b1["Faint_Red"] == 0.0
    print(f"  Z_sun binary-only f_acc<=1.0 (M_ini): LBV=F f_BH={1-pz_n_b1['SN']:.3f}(R={pz_n_b1['Faint_Red']:.3f},B={pz_n_b1['Fast_Blue']:.3f},S={pz_n_b1['Silent_BSG']+pz_n_b1['Silent_WR']:.3f}) | LBV=T f_BH={1-pz_l_b1['SN']:.3f}(R={pz_l_b1['Faint_Red']:.3f},S={pz_l_b1['Silent_WR']:.3f})")

    # 3D Burrows+2024/2025 (2412.07831) explosive-BH sensitivity: 15-25% of BH-forming collapses launch SN+BH
    fbh_loc = 1.0 - pop_loc_bin_n["SN"]
    print(f"  3D explosive-BH sensitivity (2412.07831, f_explBH=0.15-0.25): non-explosive Local-Z f_BH drops {fbh_loc:.3f} -> {fbh_loc*0.85:.3f}..{fbh_loc*0.75:.3f}")

    # Sukhbold+2016 (Z_sun Single, W18 & N20)
    w16 = imf_weights([r[0] for r in s16], 30.0, 100.0)
    for eng, idx in [("W18", 5), ("N20", 6)]:
        out = {"SN": 0.0, "Faint_Red": 0.0, "Fast_Blue": 0.0, "Silent_BSG": 0.0, "Silent_WR": 0.0}
        for r in s16:
            mi, mf, mhe, mco, R = r[:5]
            if r[idx]:
                out["SN"] += w16[mi]
            else:
                mh = mf - mhe
                c = "Silent_WR" if mh < 0.05 else ("Faint_Red" if R >= 200 else ("Fast_Blue" if mf / R <= 0.6 else "Silent_BSG"))
                out[c] += w16[mi]
        print(f"  Sukhbold+2016 Z_sun Single {eng}: f_BH={1-out['SN']:.3f} | Red={out['Faint_Red']:.3f}, SilBSG={out['Silent_BSG']:.3f}, SilWR={out['Silent_WR']:.3f}")

    # LC18 across [Fe/H]=0,-1,-2,-3 and v_rot=0,150,300 under Maltsev+2025 Single M_CO recipe
    print("  LC18 (1805.09640) x Maltsev+2025 M_CO (30-100 Msun):")
    for feh in [0, -1, -2, -3]:
        zkey = "Zsun" if feh == 0 else "0.1Zsun"
        parts = []
        for vrot in [0, 150, 300]:
            sub = [r for r in lc18 if r[0] == feh and r[1] == vrot and r[2] <= 80.0]
            w = imf_weights([r[2] for r in sub], 30.0, 100.0)
            out = {"SN": 0.0, "Faint_Red": 0.0, "Fast_Blue": 0.0, "Silent_BSG": 0.0, "Silent_WR": 0.0}
            for r in sub:
                _, _, mi, logT, logL, mf, mhe, mco, xh = r
                teff = 10.0 ** logT
                R = (10.0 ** (0.5 * logL)) * (5772.0 / teff) ** 2
                if not maltsev_bh(mco, zkey, "Single"):
                    out["SN"] += w[mi]
                else:
                    out[classify_bh_outcome(mf, mhe, R, teff, xh)] += w[mi]
            parts.append(f"v={vrot:3d}: fBH={1-out['SN']:.3f}(R={out['Faint_Red']:.2f},B={out['Fast_Blue']:.2f},S={out['Silent_BSG']+out['Silent_WR']:.2f})")
        print(f"    [Fe/H]={feh:2d} | " + " | ".join(parts))

    # 1E. Antoni+2025 RHD (Eqs. 8-9) vs Popov (1993, Eqs. 6-7) + Exact Planck AB Bolometric Corrections
    print("\n[1E] Antoni+2025 (2509.16308 Eqs. 8-9) RHD vs Popov (1993, Eqs. 6-7) Low-Energy Plateaus & Exact Planck AB BCs:")
    for lbl, mej, eej, R, Tph in [
        ("RSG nu-loss DD2 (IF21)",      3.4, 5.0e46, 1000.0, 3200.0),
        ("RSG nu-loss+rec (IF21/F18)",  3.4, 2.0e47, 1000.0, 3500.0),
        ("RSG conv. fallback (AQ23)",   5.0, 1.0e48, 1000.0, 3500.0),
        ("Low-Z/Ext RSG (R=1140, fb)",  8.0, 2.0e48, 1140.0, 3500.0),
        ("YSG H-poor (IF21 Y25)",       0.16, 1.0e47, 500.0, 4500.0),
    ]:
        La, ta, Mba = antoni25_rhd(mej, eej, R)
        Lp, tp, Mbp = popov93(mej, eej, R)
        Mi = Mba + bc_ab(Tph, 0.762)
        MH = Mba + bc_ab(Tph, 1.580)
        print(f"  {lbl:29s}: RHD Mbol={Mba:6.2f} (Mi={Mi:6.2f}, MH={MH:6.2f}, t={ta:4.0f}d) | Popov Mbol={Mbp:6.2f} ({Lp/La:.2f}x L)")

    # Connection to LBT 11-yr total failed-SN fraction (8-100 Msun):
    f30 = (30.0 ** (-1.35) - 100.0 ** (-1.35)) / (8.0 ** (-1.35) - 100.0 ** (-1.35))
    print(f"\n  30-100 Msun fraction of all CCSNe (8-100 Msun, Salpeter): {f30:.4f}")
    print(f"  Contribution of 30-100 Msun BHs to total CCSNe (M_ini basis): Binary Local-Z = {f30*(1-pop_loc_bin_n['SN']):.4f} (vs Single Local-Z = {f30*(1-pop_loc_sng_l['SN']):.4f}; LBT obs 0.162 [0.037-0.394] includes 12-29 Msun islands!)")
    return {
        "Binary_LocalZ_LBVmod": pop_loc_bin_n,
        "Binary_LocalZ_LBVfull": pop_loc_bin_l,
        "Binary_Zsun_LBVmod": pop_z_bin_n,
        "Binary_Zsun_LBVfull": pop_z_bin_l,
        "Single_LocalZ_LBVfull": pop_loc_sng_l,
        "F_30_100": f30,
    }

# ==============================================================================
# SUITE 2: PILLAR 2 — MATCHED DRAINE-2003 MIE 1D SPHERICAL RT (BH1 & DS1)
# ==============================================================================
def run_suite_2(data):
    print("\n" + "=" * 80)
    print("SUITE 2: PILLAR 2 — EXACT DRAINE (2003) MIE 1D SPHERICAL RT DISCRIMINANT (BH1 & DS1)")
    print("=" * 80)

    # 2A. Exact Mie verification (Rayleigh limit + Bohren-Huffman benchmark x=1.0, m=1.5+0.1i)
    qe_r, qs_r, qa_r, g_r = mie_q(1e-4, 1.7 + 0.03j)
    m2 = (1.7 + 0.03j) ** 2
    K = (m2 - 1.0) / (m2 + 2.0)
    qa_exact = 4.0 * 1e-4 * K.imag
    qs_exact = (8.0 / 3.0) * (1e-4 ** 4) * abs(K) ** 2
    assert abs(qa_r - qa_exact) / qa_exact < 1e-6, "Rayleigh Q_abs check failed"
    assert abs(qs_r - qs_exact) / qs_exact < 1e-6, "Rayleigh Q_sca check failed"
    qe_b, qs_b, qa_b, g_b = mie_q(1.0, 1.5 + 0.1j)
    x_t, m_t = 1.0, 1.5 + 0.1j
    mx_t = m_t * x_t
    qer = qsr = 0.0
    for n in range(1, 16):
        px = x_t * spherical_jn(n, x_t)
        dpx = spherical_jn(n, x_t) + x_t * spherical_jn(n, x_t, derivative=True)
        pmx = mx_t * spherical_jn(n, mx_t)
        dpmx = spherical_jn(n, mx_t) + mx_t * spherical_jn(n, mx_t, derivative=True)
        xx = x_t * (spherical_jn(n, x_t) + 1j * spherical_yn(n, x_t))
        dxx = (spherical_jn(n, x_t) + 1j * spherical_yn(n, x_t)) + x_t * (spherical_jn(n, x_t, derivative=True) + 1j * spherical_yn(n, x_t, derivative=True))
        an_r = (m_t * pmx * dpx - px * dpmx) / (m_t * pmx * dxx - xx * dpmx)
        bn_r = (pmx * dpx - m_t * px * dpmx) / (pmx * dxx - m_t * xx * dpmx)
        qer += (2 * n + 1) * (an_r.real + bn_r.real)
        qsr += (2 * n + 1) * (abs(an_r) ** 2 + abs(bn_r) ** 2)
    qer *= 2.0 / (x_t ** 2)
    qsr *= 2.0 / (x_t ** 2)
    rel_qe = abs(qe_b - qer) / qer
    rel_qs = abs(qs_b - qsr) / qsr
    assert abs(qe_b - (qs_b + qa_b)) < 1e-14 and rel_qe < 1e-12 and rel_qs < 1e-12
    print(f"[2A] Mie solver validated vs scipy.special spherical_jn/yn: rel_err(Qext)={rel_qe:.2e}, rel_err(Qsca)={rel_qs:.2e}; Rayleigh < 1e-6")

    lam_grid, lam_cm, w_lam = make_lam_grid(220)
    ka_bh1, ks_bh1, ke_bh1, g_bh1 = compute_dust_opacities(data, lam_grid, "sil", mrn=True, a_min=0.005, a_max=3.0)
    ka_ds1_lg, ks_ds1_lg, ke_ds1_lg, g_ds1_lg = compute_dust_opacities(data, lam_grid, "sil", a_um=0.60)
    ka_ds1_mrn, ks_ds1_mrn, ke_ds1_mrn, g_ds1_mrn = compute_dust_opacities(data, lam_grid, "sil", mrn=True, a_min=0.005, a_max=0.25)
    ka_ds1_sm, ks_ds1_sm, ke_ds1_sm, g_ds1_sm = compute_dust_opacities(data, lam_grid, "sil", a_um=0.05)
    ka_gra, ks_gra, ke_gra, g_gra = compute_dust_opacities(data, lam_grid, "gra", mrn=True, a_min=0.005, a_max=0.25)

    print("  Draine (2003) exact Mie opacities (cm^2/g of dust):")
    for lbl, ka, ke in [
        ("Sil a=0.05um (De+26 DS1)",    ka_ds1_sm,  ke_ds1_sm),
        ("Sil a=0.60um (Beasor+26 DS1)", ka_ds1_lg,  ke_ds1_lg),
        ("Sil MRN 0.005-0.25um",         ka_ds1_mrn, ke_ds1_mrn),
        ("Sil MRN 0.005-3.0um (FK26)",   ka_bh1,     ke_bh1),
        ("Graphite MRN 0.005-0.25um",    ka_gra,     ke_gra),
    ]:
        print(f"    {lbl:30s}: k_ext(V)={np.interp(0.55,lam_grid,ke):7.0f}, k_abs(9.7um)={np.interp(9.7,lam_grid,ka):5.0f}, k_abs(21um)={np.interp(21.0,lam_grid,ka):4.0f}")

    # 2B. Theorem 2.1: MIRI 5-25 um sign-reversal critical speed v_crit (hot optically thin shell, Td0=960 K)
    def thin_sed(L_Lsun, Rin_AU, kabs):
        L = L_Lsun * L_SUN
        Rin = Rin_AU * AU_CM
        B_st, _ = B_and_dBdT(lam_cm[None, :], np.array([[4500.0]]))
        k_st = float(np.dot(kabs * B_st[0], w_lam) / np.dot(B_st[0], w_lam))
        H_in = (L / (4.0 * math.pi * Rin ** 2)) * k_st
        T_tab = np.geomspace(50.0, 3000.0, 800)
        B_t, _ = B_and_dBdT(lam_cm[None, :], T_tab[:, None])
        E_tab = 4.0 * math.pi * ((B_t * kabs[None, :]) @ w_lam)
        Td = float(np.interp(H_in, E_tab, T_tab))
        B_d, _ = B_and_dBdT(lam_cm[None, :], np.array([[Td]]))
        em = kabs * B_d[0]
        return Td, L * em / float(np.dot(em, w_lam))

    R_scan = np.geomspace(2.0, 80.0, 300)
    T_scan = [thin_sed(7586.0, r, ka_ds1_mrn)[0] for r in R_scan]
    Rin_960 = float(np.interp(960.0, T_scan[::-1], R_scan[::-1]))
    Td0, L0_thin = thin_sed(7586.0, Rin_960, ka_ds1_mrn)
    beta_960 = effective_beta(ka_ds1_mrn, lam_cm, w_lam, Td0)
    def f525_T(T):
        B_d, _ = B_and_dBdT(lam_cm[None, :], np.array([[T]]))
        em = ka_ds1_mrn * B_d[0]
        m = (lam_grid >= 5.0) & (lam_grid <= 25.0)
        return float(trapezoid(em[m], lam_cm[m]) / np.dot(em, w_lam))
    dlf_dlT = math.log(f525_T(Td0 + 5.0) / f525_T(Td0 - 5.0)) / math.log((Td0 + 5.0) / (Td0 - 5.0))
    print(f"\n[2B] Theorem 2.1 (Optically thin Sil MRN matched to Td0={Td0:.1f} K, Rin0={Rin_960:.2f} AU, t0=10 yr):")
    print(f"  beta_eff(960 K) = {beta_960:+.3f} (negative due to 9.7 um silicate resonance!), dln(f_5-25)/dln(Td) = {dlf_dlT:+.3f}")
    f0_525 = band_Lsun(lam_grid, L0_thin, 5.0, 25.0) / 7586.0
    for plbl, p in [("p=5/3 (ballistic fallback)", 5.0 / 3.0), ("p=19/16 (disk fallback)", 19.0 / 16.0)]:
        gR_crit = 0.5 * p * (-(4.0 + beta_960) / dlf_dlT - 1.0)
        v_crit = (gR_crit * Rin_960 * AU_CM / (10.0 * YR_S)) / 1e5
        def slope_at(v):
            dt = 0.05
            R1 = Rin_960 + (v * 1e5 * dt * YR_S) / AU_CM
            L1 = 7586.0 * ((10.0 + dt) / 10.0) ** (-p)
            _, Ll1 = thin_sed(L1, R1, ka_ds1_mrn)
            return (band_Lsun(lam_grid, Ll1, 5.0, 25.0) / (7586.0 * f0_525) - 1.0) / (dt / 10.0)
        s_lo, s_0, s_hi = slope_at(v_crit - 5.0), slope_at(v_crit), slope_at(v_crit + 5.0)
        assert s_lo < -0.2 and abs(s_0) < 0.02 and s_hi > 0.2, "Theorem 2.1 sign reversal failed!"
        print(f"  {plbl:28s}: v_crit = {v_crit:5.2f} km/s | dlnL(5-25)/dlnt at (vc-5, vc, vc+5) = ({s_lo:+.3f}, {s_0:+.4f}, {s_hi:+.3f})")

    # 2C. Reference-Epoch Multi-Band JWST Fits (N6946-BH1 & M31-2014-DS1) + Radial Convergence
    obs_bh1_lam = np.array([3.6, 5.6, 7.7, 10.0, 21.0])
    obs_bh1_f = np.array([1.768 * 1.05, 20.68, 57.02, 39.34, 82.6]) # 2604.05019 Table 4 (dereddened E(B-V)=0.303 at 3.6um)
    def fit_bh1():
        def loss(x):
            logL, Rin, tauV, Y = x
            if not (4.5 < logL < 4.95 and 80 < Rin < 400 and 8 < tauV < 50 and 1.25 < Y < 8):
                return 1e9
            Ll, _, _, _, _ = solve_rt_newton(10.0 ** logL, 3515.0, Rin, Y, tauV, lam_grid, lam_cm, w_lam, ka_bh1, ks_bh1, g_bh1, nr=24)
            fm = np.array([synth_uJy(lam_grid, Ll, 7.7, w) for w in obs_bh1_lam])
            return float(np.sum(((fm - obs_bh1_f) / (0.05 * obs_bh1_f)) ** 2))
        res = minimize(loss, [4.729, 284.2, 21.92, 1.25], method="Nelder-Mead", options={"maxiter": 40, "xatol": 1e-2})
        return res.x
    bh1_logL, bh1_Rin, bh1_tauV, bh1_Y = fit_bh1()
    Ll_bh1, Tr_bh1, Md_bh1, fc_bh1, it_bh1 = solve_rt_newton(10.0 ** bh1_logL, 3515.0, bh1_Rin, bh1_Y, bh1_tauV, lam_grid, lam_cm, w_lam, ka_bh1, ks_bh1, g_bh1, nr=32)
    assert abs(fc_bh1 - 1.0) < 1e-9, f"BH1 energy conservation failed: {fc_bh1}"
    fm_bh1 = np.array([synth_uJy(lam_grid, Ll_bh1, 7.7, w) for w in obs_bh1_lam])
    assert np.max(np.abs(fm_bh1 / obs_bh1_f - 1.0)) < 0.12, f"BH1 JWST fit error >12%: {fm_bh1/obs_bh1_f}"
    print(f"\n[2C] Reference-Epoch Multi-Band JWST Fits (Newton-Raphson 1D Spherical Draine-03 Mie RT):")
    print(f"  N6946-BH1 (2023 JWST, 2604.05019 Table 4, {it_bh1} iters, L_out/L_in={fc_bh1:.10f}):")
    print(f"    logL={bh1_logL:.3f}, Rin={bh1_Rin:.1f} AU, tauV={bh1_tauV:.2f}, Y={bh1_Y:.2f}, Tin={Tr_bh1[0]:.1f} K, Md={Md_bh1:.2e} Msun")
    print("    Band ratios (model/obs) [3.6, 5.6, 7.7, 10.0, 21.0 um]: " + ", ".join(f"{r:.3f}" for r in fm_bh1 / obs_bh1_f))

    obs_ds1_lam = np.array([15.0, 18.0, 21.0, 25.5])
    obs_ds1_f = np.array([1090.2, 1129.5, 1171.8, 1334.2]) # uJy (2601.05317 Table 1 mJy scale matching F_tot=4.09e-13 erg/cm^2/s in 2601.05774)
    def fit_ds1(ka, ks, g, init):
        def loss(x):
            Rin, tauV, Y = x
            if not (18 < Rin < 150 and 15 < tauV < 95 and 1.5 < Y < 14):
                return 1e9
            Ll, Tr, _, _, _ = solve_rt_newton(10.0 ** 3.88, 4500.0, Rin, Y, tauV, lam_grid, lam_cm, w_lam, ka, ks, g, nr=24)
            fm = np.array([synth_uJy(lam_grid, Ll, 0.77, w) for w in obs_ds1_lam])
            return float(np.sum(((fm - obs_ds1_f) / (0.08 * obs_ds1_f)) ** 2) + ((Tr[0] - 820.0) / 65.0) ** 2)
        res = minimize(loss, init, method="Nelder-Mead", options={"maxiter": 40, "xatol": 1e-2})
        return res.x

    ds1_fits = {}
    for cname, ka, ks, g, init in [
        ("Sil_0.60um", ka_ds1_lg, ks_ds1_lg, g_ds1_lg, [32.9, 63.5, 10.68]),
        ("Sil_MRN",    ka_ds1_mrn, ks_ds1_mrn, g_ds1_mrn, [39.0, 95.0, 12.22]),
        ("Gra_MRN",    ka_gra, ks_gra, g_gra, [76.3, 95.0, 5.70]),
    ]:
        Rin, tauV, Y = fit_ds1(ka, ks, g, init)
        Ll, Tr, Md, fc, it = solve_rt_newton(10.0 ** 3.88, 4500.0, Rin, Y, tauV, lam_grid, lam_cm, w_lam, ka, ks, g, nr=32)
        assert abs(fc - 1.0) < 1e-9, f"DS1 ({cname}) energy conservation failed: {fc}"
        fm = np.array([synth_uJy(lam_grid, Ll, 0.77, w) for w in obs_ds1_lam])
        f128 = band_Lsun(lam_grid, Ll, 1.0, 28.0) / (10.0 ** 3.88)
        ds1_fits[cname] = (10.0 ** 3.88, 4500.0, Rin, Y, tauV, ka, ks, g)
        print(f"  M31-2014-DS1 ({cname:10s}, {it} iters, L_out/L_in={fc:.10f}): Rin={Rin:.1f} AU, tauV={tauV:.1f}, Y={Y:.2f}, Tin={Tr[0]:.1f} K, Md={Md:.2e} Msun, f(1-28)={f128:.3f}")
        print("    Band ratios (model/obs) [15, 18, 21, 25.5 um]: " + ", ".join(f"{r:.3f}" for r in fm / obs_ds1_f))

    # Numerical convergence check (nr = 20 -> 32 -> 48) on M31-2014-DS1 Sil_0.60um
    L0, Ts, R0, Y0, tv0, ka, ks, g = ds1_fits["Sil_0.60um"]
    conv_f21 = []
    for nr_c in [20, 32, 48]:
        Ll_c, Tr_c, _, fc_c, _ = solve_rt_newton(L0, Ts, R0, Y0, tv0, lam_grid, lam_cm, w_lam, ka, ks, g, nr=nr_c)
        assert abs(fc_c - 1.0) < 1e-9
        conv_f21.append((nr_c, Tr_c[0], synth_uJy(lam_grid, Ll_c, 0.77, 21.0)))
    rel_conv = abs(conv_f21[2][2] - conv_f21[1][2]) / conv_f21[2][2]
    assert rel_conv < 0.015, f"Radial convergence failed: {rel_conv}"
    print(f"  Radial convergence check (nr=20/32/48): Tin=({conv_f21[0][1]:.1f}, {conv_f21[1][1]:.1f}, {conv_f21[2][1]:.1f}) K, F21=({conv_f21[0][2]:.1f}, {conv_f21[1][2]:.1f}, {conv_f21[2][2]:.1f}) uJy (rel diff 32->48: {100*rel_conv:.2f}%)")

    # 2D. Strictly Matched 1D Spherical Evolution (NO ad-hoc torus rescaling!)
    #     Conditional on constant survivor luminosity (p=0) vs power-law BH fallback (p=19/16, 5/3).
    def evolve_spherical(L0, Tstar, Rin0, Y, tauV0, D_Mpc, t0_yr, dt_yr, v_kms, p_fade, ka, ks, g, eta_d=0.0):
        t1 = t0_yr + dt_yr
        Rin1 = Rin0 + (v_kms * 1e5 * dt_yr * YR_S) / AU_CM
        tauV1 = tauV0 * ((t1 / t0_yr) ** eta_d) * ((Rin0 / Rin1) ** 2)
        L1 = L0 * (t1 / t0_yr) ** (-p_fade)
        Ll0, Tr0, _, fc0, _ = solve_rt_newton(L0, Tstar, Rin0, Y, tauV0, lam_grid, lam_cm, w_lam, ka, ks, g, nr=32)
        Ll1, Tr1, _, fc1, _ = solve_rt_newton(L1, Tstar, Rin1, Y, tauV1, lam_grid, lam_cm, w_lam, ka, ks, g, nr=32)
        assert abs(fc0 - 1.0) < 1e-9 and abs(fc1 - 1.0) < 1e-9
        beta = effective_beta(ka, lam_cm, w_lam, Tr0[0])
        L0528_r = band_Lsun(lam_grid, Ll1, 0.5, 28.0) / band_Lsun(lam_grid, Ll0, 0.5, 28.0)
        L128_r = band_Lsun(lam_grid, Ll1, 1.0, 28.0) / band_Lsun(lam_grid, Ll0, 1.0, 28.0)
        L525_r = band_Lsun(lam_grid, Ll1, 5.0, 25.0) / band_Lsun(lam_grid, Ll0, 5.0, 25.0)
        F56_r = synth_uJy(lam_grid, Ll1, D_Mpc, 5.6) / synth_uJy(lam_grid, Ll0, D_Mpc, 5.6)
        F21_r = synth_uJy(lam_grid, Ll1, D_Mpc, 21.0) / synth_uJy(lam_grid, Ll0, D_Mpc, 21.0)
        I_r = ((Tr1[0] / Tr0[0]) ** (4.0 + beta)) / (tauV1 / tauV0)
        dcol = -2.5 * math.log10(F56_r / F21_r)
        return dict(L0528=L0528_r, L128=L128_r, L525=L525_r, F56=F56_r, F21=F21_r, I=I_r, dcol=dcol, Tin1=Tr1[0], tauV1=tauV1)

    print("\n[2D] Strictly Matched 4-yr 1D Spherical Evolution Scan (v_sh in [0, 150] km/s; constant-L survivor vs t^-p BH):")
    print("  --- M31-2014-DS1 (Sil_0.60um, t0=10 -> t1=14 yr) ---")
    L0, Ts, R0, Y0, tv0, ka, ks, g = ds1_fits["Sil_0.60um"]
    surv_min_ds1, bh53_max_ds1, bh19_max_ds1 = 1e9, 0.0, 0.0
    surv05_min_ds1, f21_bh19_max = 1e9, 0.0
    for v in [0, 10, 30, 50, 80, 100, 150]:
        rs = evolve_spherical(L0, Ts, R0, Y0, tv0, 0.77, 10.0, 4.0, v, 0.0, ka, ks, g)
        rb1 = evolve_spherical(L0, Ts, R0, Y0, tv0, 0.77, 10.0, 4.0, v, 19.0 / 16.0, ka, ks, g)
        rb5 = evolve_spherical(L0, Ts, R0, Y0, tv0, 0.77, 10.0, 4.0, v, 5.0 / 3.0, ka, ks, g)
        surv_min_ds1 = min(surv_min_ds1, rs["L128"])
        surv05_min_ds1 = min(surv05_min_ds1, rs["L0528"])
        bh19_max_ds1 = max(bh19_max_ds1, rb1["L128"])
        bh53_max_ds1 = max(bh53_max_ds1, rb5["L128"])
        f21_bh19_max = max(f21_bh19_max, rb1["F21"])
        print(f"    v={v:3d} km/s | L1-28: Surv={rs['L128']:.3f} (L0.5-28={rs['L0528']:.3f}), BH19/16={rb1['L128']:.3f}, BH5/3={rb5['L128']:.3f} | F5.6(S/B53)={rs['F56']:.3f}/{rb5['F56']:.3f} | F21(BH19/16)={rb1['F21']:.3f} | I(B53)/I(S)={rb5['I']/rs['I']:.3f}")
    assert surv_min_ds1 > 0.85 and surv05_min_ds1 > 0.97 and bh19_max_ds1 < 0.66 and bh53_max_ds1 < 0.56 and (surv_min_ds1 - bh19_max_ds1) > 0.20, "DS1 L(1-28) disjoint separation failed!"
    assert f21_bh19_max > 1.0, "F2100W single-band sign reversal for BH(19/16) at high v_sh expected!"

    print("  --- N6946-BH1 (Sil_MRN_3um, t0=14 -> t1=18 yr) ---")
    surv_min_bh1, bh53_max_bh1, f21_bh53_max = 1e9, 0.0, 0.0
    for v in [0, 10, 30, 60, 100, 150]:
        rs = evolve_spherical(10.0 ** bh1_logL, 3515.0, bh1_Rin, bh1_Y, bh1_tauV, 7.7, 14.0, 4.0, v, 0.0, ka_bh1, ks_bh1, g_bh1)
        rb5 = evolve_spherical(10.0 ** bh1_logL, 3515.0, bh1_Rin, bh1_Y, bh1_tauV, 7.7, 14.0, 4.0, v, 5.0 / 3.0, ka_bh1, ks_bh1, g_bh1)
        surv_min_bh1 = min(surv_min_bh1, rs["L128"])
        bh53_max_bh1 = max(bh53_max_bh1, rb5["L128"])
        f21_bh53_max = max(f21_bh53_max, rb5["F21"])
        print(f"    v={v:3d} km/s | L1-28: Surv={rs['L128']:.3f} (L0.5-28={rs['L0528']:.3f}), BH5/3={rb5['L128']:.3f} | F5.6(S/B)={rs['F56']:.3f}/{rb5['F56']:.3f} | F21(BH5/3)={rb5['F21']:.3f} | I_B/I_S={rb5['I']/rs['I']:.3f}")
    assert surv_min_bh1 > 0.98 and bh53_max_bh1 < 0.65, "BH1 L(1-28) separation failed!"

    print("  --- Composition (Silicate vs Graphite) & Dust Condensation/Destruction (eta_d in [-0.5, +1.0]) on DS1 (v=60 km/s) ---")
    s_min_all, b_max_all = 1e9, 0.0
    for cname in ["Sil_0.60um", "Sil_MRN", "Gra_MRN"]:
        L0_c, Ts_c, R0_c, Y0_c, tv0_c, ka_c, ks_c, g_c = ds1_fits[cname]
        for eta in [-0.5, 0.0, 1.0]:
            rs = evolve_spherical(L0_c, Ts_c, R0_c, Y0_c, tv0_c, 0.77, 10.0, 4.0, 60.0, 0.0, ka_c, ks_c, g_c, eta_d=eta)
            rb = evolve_spherical(L0_c, Ts_c, R0_c, Y0_c, tv0_c, 0.77, 10.0, 4.0, 60.0, 5.0 / 3.0, ka_c, ks_c, g_c, eta_d=eta)
            s_min_all = min(s_min_all, rs["L128"])
            b_max_all = max(b_max_all, rb["L128"])
            print(f"    {cname:10s} eta={eta:+4.1f} | Surv: L1-28={rs['L128']:.3f}, F5.6={rs['F56']:.3f}, F21={rs['F21']:.3f} | BH(5/3): L1-28={rb['L128']:.3f}, F5.6={rb['F56']:.3f}, F21={rb['F21']:.3f}")
    assert s_min_all > 0.96 and b_max_all < 0.62, f"Disjoint separation failed across comp/eta_d: {s_min_all} vs {b_max_all}"

    # 2E. Conditionality Audit: Intrinsically Fading Survivor (p_surv > 0) & Published 2D Disk Bound (Kochanek 2024)
    print("\n[2E] Conditionality Audit — Intrinsically Fading Survivor L_surv ~ t^(-p_surv) (v=60 km/s) & Published 2D Disk Bound:")
    L0, Ts, R0, Y0, tv0, ka, ks, g = ds1_fits["Sil_0.60um"]
    for ps in [0.0, 0.25, 0.50, 0.75, 1.00, 19.0 / 16.0, 1.50]:
        r_ds = evolve_spherical(L0, Ts, R0, Y0, tv0, 0.77, 10.0, 4.0, 60.0, ps, ka, ks, g)
        r_bh = evolve_spherical(10.0 ** bh1_logL, 3515.0, bh1_Rin, bh1_Y, bh1_tauV, 7.7, 14.0, 4.0, 60.0, ps, ka_bh1, ks_bh1, g_bh1)
        print(f"    p_surv={ps:6.4f} | DS1 (10->14yr): L0.5-28={r_ds['L0528']:.3f}, L1-28={r_ds['L128']:.3f} | BH1 (14->18yr): L0.5-28={r_bh['L0528']:.3f}, L1-28={r_bh['L128']:.3f}")
    print("  Published 2D axisymmetric disk bound (Kochanek 2024 arXiv:2305.11936 Fig. 8, RADMC-3D, NOT modeled by 1D RT):")
    print("    Even at eta=8, tau_e=1000 viewed edge-on (90 deg), L_iso(90 deg)/L_* >= ~0.5 (infinite slab >= ~0.25, Adams+2017).")
    print("    Observed L_remn/L_prog: N6946-BH1 = 0.124, M31-2014-DS1 = 0.081 (both well below static disk/slab floors for constant-L progenitors).")

    # 2F. Optical Re-brightening Horizon & Expanding-Shell Gas-Mass Ceiling + 11 Mergers
    print("\n[2F] Optical Re-Brightening Horizon, Minimum Ejected Gas Mass Ceiling & 11 Empirical Stellar Mergers:")
    kV_sil_mrn = float(np.interp(0.55, lam_grid, ke_bh1))
    kV_gra_mrn = float(np.interp(0.55, lam_grid, ke_gra))
    tau_min = 10.0 / 1.085736  # Delta m_V >= 10 mag -> tau_V >= 9.21
    t_reb_bh1 = 14.0 * math.sqrt(19.4 / tau_min)   # 2604.05019 Sec 4.1 best fit tau_V0 = 19.4 at t0 = 14 yr
    t_reb_ds1 = 10.0 * math.sqrt(58.0 / tau_min)   # 2601.05774 Table 1 best fit tau_V0 = 58 at t0 = 10 yr
    print(f"  Fixed-Md ballistic optical re-brightening horizon (to Delta m_V=10, tau_V=9.21): N6946-BH1 t_reb={t_reb_bh1:.1f} yr (yr {2009+t_reb_bh1:.0f}); M31-2014-DS1 t_reb={t_reb_ds1:.1f} yr (yr {2014+t_reb_ds1:.0f})")
    for lbl, v_sh, t_yr, f_gd, kV in [
        ("Z_sun Sil (v=60, t=20yr)",    60.0, 20.0, 100.0, kV_sil_mrn),
        ("Z_sun Sil (v=100, t=20yr)",  100.0, 20.0, 100.0, kV_sil_mrn),
        ("0.1Z Sil  (v=60, t=20yr)",    60.0, 20.0, 1000.0, kV_sil_mrn),
        ("Z_sun Gra (v=100, t=20yr)",  100.0, 20.0, 100.0, kV_gra_mrn),
    ]:
        R_cm = v_sh * 1e5 * t_yr * YR_S
        # Exact r^-2 shell relation: M_d = Y * 4*pi*R_in^2*tau_V/k_V (shown for Y=2; thin-shell Y->1 gives 0.5x)
        M_gas_min = f_gd * (4.0 * math.pi * R_cm ** 2 * tau_min / kV) * 2.0 / M_SUN_G
        print(f"  Min gas mass for Delta m_V>=10 [{lbl:26s}]: M_gas,min = {M_gas_min:.3f} Msun (Y=2; R={R_cm/AU_CM:.0f} AU)")
    # Verify exact M_d = Y * 4*pi*R_in^2*tau_V / k_V identity directly against solve_rt_newton across Y
    kV_ds1 = float(np.interp(0.55, lam_grid, ke_ds1_lg))
    for Y_chk in (1.2, 2.0, 10.68):
        _, _, md_chk, _, _ = solve_rt_newton(10.0 ** 3.88, 4500.0, 32.9, Y_chk, 63.5, lam_grid, lam_cm, w_lam, ka_ds1_lg, ks_ds1_lg, g_ds1_lg, nr=32)
        md_exact = Y_chk * 4.0 * math.pi * (32.9 * AU_CM) ** 2 * 63.5 / (kV_ds1 * M_SUN_G)
        assert abs(md_chk / md_exact - 1.0) < 1e-12, f"Shell mass identity mismatch at Y={Y_chk}"
    ratios_mrg = [10.0 ** (x[2] - x[1]) for x in MERGERS_FK26]
    ratios_mrg_long = [10.0 ** (x[2] - x[1]) for x in MERGERS_FK26 if x[3] >= 6.0]
    print(f"  Empirical stellar mergers (11/11 from 2604.05019 Tables 6-7): L_remn/L_prog = [{min(ratios_mrg):.2f}, {max(ratios_mrg):.1f}] (dt>=6 yr subset [{len(ratios_mrg_long)}/11]: [{min(ratios_mrg_long):.2f}, {max(ratios_mrg_long):.1f}]; vs BH1=0.124, DS1=0.081)")
    assert len(MERGERS_FK26) == 11 and min(ratios_mrg) > 4.1 and max(ratios_mrg) > 370.0 and len(ratios_mrg_long) == 5

# ==============================================================================
# SUITE 3: PILLAR 3 — CADENCE-ACCURATE, CHANNEL-SEPARATED SURVEY RECOVERY (M_ini)
# ==============================================================================
def run_suite_3(data, pops):
    print("\n" + "=" * 80)
    print("SUITE 3: PILLAR 3 — CADENCE-ACCURATE SURVEY RECOVERY (BIRTH-MASS M_ini BASIS)")
    print("=" * 80)

    H0 = 70.0; Om = 0.3; Ol = 0.7; c_kms = 299792.458
    z_grid = np.geomspace(1e-5, 0.5, 600)
    dc_grid = np.array([quad(lambda zz: (c_kms / H0) / math.sqrt(Om * (1 + zz) ** 3 + Ol), 0.0, z)[0] for z in z_grid])
    dl_grid = dc_grid * (1.0 + z_grid)
    vc_grid = (4.0 / 3.0) * math.pi * (dc_grid ** 3)

    def comoving_V_from_DL(DL_Mpc):
        return np.interp(DL_Mpc, dl_grid, vc_grid)

    A_RAT = {"g": 1.19, "r": 0.87, "i": 0.66, "z": 0.49, "Y": 0.36, "J": 0.28, "H": 0.18}
    R_CCSN_VOL = 1.0e-4 # Mpc^-3 yr^-1 (Karachentsev & Kaisina 2013)
    F_30_100 = pops["F_30_100"]
    R30 = R_CCSN_VOL * F_30_100

    def eff_vol_lcdm(M_abs, m_lim, f_sky, band, sigma_M=0.7, AV0=0.80, D_cap_Mpc=None, dmag_sb=0.35):
        m_eff = m_lim - dmag_sb
        av_g = np.linspace(0.0, 10.0 * AV0, 60)
        w_av = (1.0 / AV0) * np.exp(-av_g / AV0)
        m_g = np.linspace(M_abs - 4.0 * sigma_M, M_abs + 4.0 * sigma_M, 51)
        w_m = np.exp(-0.5 * ((m_g - M_abs) / sigma_M) ** 2) / (math.sqrt(2.0 * math.pi) * sigma_M)
        c = A_RAT[band]
        DL_mat = 10.0 ** ((m_eff - m_g[:, None] - c * av_g[None, :] - 25.0) / 5.0)
        if D_cap_Mpc is not None:
            DL_mat = np.minimum(DL_mat, D_cap_Mpc)
        V_mat = comoving_V_from_DL(DL_mat)
        z_mat = np.interp(DL_mat, dl_grid, z_grid)
        mean_V = trapezoid(trapezoid((V_mat / (1.0 + 0.75 * z_mat)) * w_av[None, :], av_g, axis=1) * w_m, m_g)
        D0 = float(10.0 ** ((m_eff - M_abs - 25.0) / 5.0))
        if D_cap_Mpc is not None:
            D0 = min(D0, D_cap_Mpc)
        return float(f_sky * mean_V), D0

    def cad_prob(t_dur_d, cad_d, n_req=2, f_seas=0.65):
        f_vis = min(1.0, f_seas + (1.0 - f_seas) * min(1.0, t_dur_d / 365.25))
        lam = t_dur_d / max(cad_d, 0.1)
        p_n = 1.0 - sum(math.exp(-lam) * (lam ** k) / math.factorial(k) for k in range(n_req))
        return f_vis * p_n

    M_red_r_fb, M_red_i_fb, M_red_H_fb = -11.45 + bc_ab(3500.0, 0.622), -11.45 + bc_ab(3500.0, 0.762), -11.45 + bc_ab(3500.0, 1.580)
    M_red_r_nu, M_red_i_nu, M_red_H_nu = -9.90 + bc_ab(3500.0, 0.622), -9.90 + bc_ab(3500.0, 0.762), -9.90 + bc_ab(3500.0, 1.580)
    M_blue_g, M_blue_r, M_blue_H = -12.42 + bc_ab(15000.0, 0.477), -12.42 + bc_ab(15000.0, 0.622), -12.42 + bc_ab(15000.0, 1.580)
    M_sbo_g = -13.42 + bc_ab(15000.0, 0.477)
    M_prsg_i, M_prsg_H = -9.01 + bc_ab(3500.0, 0.762), -9.01 + bc_ab(3500.0, 1.580)
    M_pbsg_g, M_pbsg_H = -10.26 + bc_ab(15000.0, 0.477), -10.26 + bc_ab(15000.0, 1.580)
    print(f"  Exact Planck AB magnitudes: FaintRed(fb) r={M_red_r_fb:.2f}/i={M_red_i_fb:.2f}/H={M_red_H_fb:.2f}; FaintRed(nu) r={M_red_r_nu:.2f}/i={M_red_i_nu:.2f}/H={M_red_H_nu:.2f}; FastBlue g={M_blue_g:.2f}/r={M_blue_r:.2f}/H={M_blue_H:.2f}; ProgRSG i={M_prsg_i:.2f}/H={M_prsg_H:.2f}; ProgBSG g={M_pbsg_g:.2f}/H={M_pbsg_H:.2f}")

    # HLTDS Extended non-Core duration: 8 observations spaced by ~120 d outside the 2-yr Core over 5-yr mission
    T_hltds_ext = 8.0 * 120.0 / 365.25  # 2.628 yr non-Core extended monitoring baseline (2505.10574 Sec. sec:hltds)

    for sc_name, pop, m_rr, m_ri, m_rH, t_r in [
        ("Binary Local-Z LBV_mod (M_ini, RHD conv-fb)",  pops["Binary_LocalZ_LBVmod"],  M_red_r_fb, M_red_i_fb, M_red_H_fb, 270.0),
        ("Binary Local-Z LBV_full (M_ini, RHD conv-fb)", pops["Binary_LocalZ_LBVfull"], M_red_r_fb, M_red_i_fb, M_red_H_fb, 270.0),
        ("Binary Local-Z LBV_mod (M_ini, RHD nu-only)",  pops["Binary_LocalZ_LBVmod"],  M_red_r_nu, M_red_i_nu, M_red_H_nu, 304.0),
        ("Single Local-Z LBV_full (M_ini, RHD conv-fb)", pops["Single_LocalZ_LBVfull"], M_red_r_fb, M_red_i_fb, M_red_H_fb, 270.0),
    ]:
        r_red = R30 * pop["Faint_Red"]
        r_blue = R30 * pop["Fast_Blue"]
        r_sbo = R30 * pop["Faint_Red"] * 0.50
        r_bsg_all = R30 * (pop["Fast_Blue"] + pop["Silent_BSG"])
        r_wr = R30 * pop["Silent_WR"]
        print(f"\n  --- {sc_name} ---")

        # 1. ZTF (2610.30276: r'=20.6, g'=20.8, f_sky=0.60, 7.5 yr; matched r'-band magnitude m_rr for Faint-Red)
        f_ztf = 0.60
        V_red_ztf, _ = eff_vol_lcdm(m_rr, 20.6, f_ztf, "r", sigma_M=0.7)
        V_blue_ztf, _ = eff_vol_lcdm(M_blue_g, 20.8, f_ztf, "g", sigma_M=0.7)
        N_red_ztf_75 = 7.5 * r_red * V_red_ztf * cad_prob(t_r, 3.0, 3, 0.65)
        N_blue_ztf_75 = 7.5 * r_blue * V_blue_ztf * cad_prob(8.0, 3.0, 2, 0.65)

        # 2. Rubin LSST WFD (0805.2366: 18000 deg^2, 10 yr, single-visit i=23.92, g=24.81; crowding cap 10 Mpc)
        f_wfd = 18000.0 / 41252.96
        V_r_w, D_rw = eff_vol_lcdm(m_ri, 23.92, f_wfd, "i", sigma_M=0.7)
        V_b_w, D_bw = eff_vol_lcdm(M_blue_g, 24.81, f_wfd, "g", sigma_M=0.7)
        V_s_w, D_sw = eff_vol_lcdm(M_sbo_g, 24.81, f_wfd, "g", sigma_M=0.7)
        V_dr_w, _ = eff_vol_lcdm(M_prsg_i, 26.0, f_wfd, "i", sigma_M=0.4, D_cap_Mpc=10.0, dmag_sb=0.7)
        V_db_w, _ = eff_vol_lcdm(M_pbsg_g, 26.5, f_wfd, "g", sigma_M=0.4, D_cap_Mpc=10.0, dmag_sb=0.7)
        V_dw_w, _ = eff_vol_lcdm(-5.5, 26.5, f_wfd, "g", sigma_M=0.4, D_cap_Mpc=10.0, dmag_sb=0.7)
        nr_w = r_red * V_r_w * cad_prob(t_r, 5.0, 3, 0.65)
        nb_w = r_blue * V_b_w * cad_prob(8.0, 3.0, 2, 0.65)
        ns_w = r_sbo * V_s_w * cad_prob(5.0, 3.0, 2, 0.65)
        ndr_w, ndb_w, ndw_w = 0.85 * r_red * V_dr_w, 0.85 * r_bsg_all * V_db_w, 0.85 * r_wr * V_dw_w

        # 3. Rubin DDFs (50 deg^2, 10 yr, nightly coadd i=25.5, g=26.2, cadence 1.5-2.0 d)
        f_ddf = 50.0 / 41252.96
        nr_ddf = r_red * eff_vol_lcdm(m_ri, 25.5, f_ddf, "i", sigma_M=0.7)[0] * cad_prob(t_r, 2.0, 3, 0.65)
        nb_ddf = r_blue * eff_vol_lcdm(M_blue_g, 26.2, f_ddf, "g", sigma_M=0.7)[0] * cad_prob(8.0, 1.5, 2, 0.65)

        # 4. Official Roman HLTDS (ROTAC May 2025, 2505.10574): Wide 18.27 deg^2 + Deep 6.47 deg^2
        f_htw, f_htd = 18.27 / 41252.96, 6.47 / 41252.96
        V_r_hw, D_hw = eff_vol_lcdm(m_rH, 26.4, f_htw, "H", sigma_M=0.7, dmag_sb=0.2)
        V_b_hw, _ = eff_vol_lcdm(M_blue_r, 26.7, f_htw, "r", sigma_M=0.7, dmag_sb=0.2)
        V_r_hd, D_hd = eff_vol_lcdm(m_rH, 27.3, f_htd, "H", sigma_M=0.7, dmag_sb=0.2)
        V_b_hd, _ = eff_vol_lcdm(M_blue_r, 27.5, f_htd, "r", sigma_M=0.7, dmag_sb=0.2)
        n_r_ht_core = 2.0 * r_red * (V_r_hw + V_r_hd) * cad_prob(t_r, 7.5, 3, 1.0)
        n_b_ht_core = 2.0 * r_blue * (V_b_hw + V_b_hd) * cad_prob(8.0, 7.5, 2, 1.0)
        n_r_ht_ext = T_hltds_ext * r_red * V_r_hd * cad_prob(t_r, 120.0, 2, 1.0)

        # 5. Official Roman HLWAS (2505.10574 & 2603.12981): 2415 deg^2 Med (H=26.1 1-pass) + 2700 deg^2 Wide (H=25.8 1-pass)
        #    STRICTLY 2 PASSES separated by Delta_T_pass = 0.5 yr!
        f_med, f_wid = 2415.0 / 41252.96, 2700.0 / 41252.96
        V_r_hlw = (eff_vol_lcdm(m_rH, 26.1, f_med, "H", sigma_M=0.7, dmag_sb=0.2)[0]
                 + eff_vol_lcdm(m_rH, 25.8, f_wid, "H", sigma_M=0.7, dmag_sb=0.2)[0])
        V_b_hlw = (eff_vol_lcdm(M_blue_H, 26.1, f_med, "H", sigma_M=0.7, dmag_sb=0.2)[0]
                 + eff_vol_lcdm(M_blue_H, 25.8, f_wid, "H", sigma_M=0.7, dmag_sb=0.2)[0])
        Teff_r_2p = 2.0 * min(t_r / 365.25, 0.5)
        Teff_b_2p = 2.0 * min(8.0 / 365.25, 0.5)
        n_r_hlw_2p = r_red * V_r_hlw * Teff_r_2p
        n_b_hlw_2p = r_blue * V_b_hlw * Teff_b_2p
        V_dr_hlw = (eff_vol_lcdm(M_prsg_H, 26.1, f_med, "H", sigma_M=0.4, D_cap_Mpc=25.0, dmag_sb=0.4)[0]
                  + eff_vol_lcdm(M_prsg_H, 25.8, f_wid, "H", sigma_M=0.4, D_cap_Mpc=25.0, dmag_sb=0.4)[0])
        V_db_hlw = (eff_vol_lcdm(M_pbsg_H, 26.1, f_med, "H", sigma_M=0.4, D_cap_Mpc=15.0, dmag_sb=0.4)[0]
                  + eff_vol_lcdm(M_pbsg_H, 25.8, f_wid, "H", sigma_M=0.4, D_cap_Mpc=15.0, dmag_sb=0.4)[0])
        V_dw_hlw = (eff_vol_lcdm(-5.5, 26.1, f_med, "H", sigma_M=0.4, D_cap_Mpc=15.0, dmag_sb=0.4)[0]
                  + eff_vol_lcdm(-5.5, 25.8, f_wid, "H", sigma_M=0.4, D_cap_Mpc=15.0, dmag_sb=0.4)[0])
        ndr_hlw, ndb_hlw, ndw_hlw = 0.5 * r_red * V_dr_hlw, 0.5 * r_bsg_all * V_db_hlw, 0.5 * r_wr * V_dw_hlw

        # 6. LBT-27 (2104.03318: 8 CCSNe / 11 yr -> R_30_100 = 0.1014 yr^-1)
        R_lbt30 = (8.0 / 11.0) * F_30_100
        # 7. HYPOTHETICAL Roman GAS Top-50 Nearby-Galaxy Program (SFR=65 Msun/yr -> R_CCSN=0.65 yr^-1, 5 yr)
        R_gas30 = 0.65 * F_30_100

        print(f"    ZTF (7.5 yr total)         : FaintRed={N_red_ztf_75:.3f} | FastBlue={N_blue_ztf_75:.3f}")
        print(f"    Rubin WFD (yr^-1; x10 10yr): FaintRed={nr_w:.3f} (D0={D_rw:.0f}Mpc) | FastBlue={nb_w:.3f} (D0={D_bw:.0f}Mpc) | CSM-SBO={ns_w:.3f} | Disapp[RSG={ndr_w:.4f}, BSG={ndb_w:.4f}, WR={ndw_w:.4f}]")
        print(f"    Rubin DDFs (10 yr total)   : FaintRed={10*nr_ddf:.2f} | FastBlue={10*nb_ddf:.2f}")
        print(f"    Roman HLTDS (2yr+2.63yrExt): FaintRed={n_r_ht_core:.2f}+{n_r_ht_ext:.2f}={n_r_ht_core+n_r_ht_ext:.2f} (D0={D_hw:.0f}/{D_hd:.0f}Mpc) | FastBlue={n_b_ht_core:.3f}")
        print(f"    Roman HLWAS (2-pass TOTAL) : 2-pass blind diff FaintRed={n_r_hlw_2p:.1f} (Teff=1yr, NO LC!) | FastBlue={n_b_hlw_2p:.3f} (Teff=0.044yr)")
        print(f"    Roman HLWAS Disapp (0.5yr) : RSG={ndr_hlw:.4f}, BSG={ndb_hlw:.4f}, WR={ndw_hlw:.4f} (w/ 5-yr archival/revisit: {10*ndr_hlw:.2f}, {10*ndb_hlw:.2f}, {10*ndw_hlw:.2f})")
        print(f"    LBT-27 (11-yr 30-100 Msun) : Red={11*R_lbt30*pop['Faint_Red']:.2f}, Blue={11*R_lbt30*pop['Fast_Blue']:.2f}, SilBSG={11*R_lbt30*pop['Silent_BSG']:.2f}, SilWR={11*R_lbt30*pop['Silent_WR']:.2f}")
        print(f"    [HYPOTHETICAL] Roman GAS50 : 5-yr Red={5*R_gas30*pop['Faint_Red']:.2f}, Blue={5*R_gas30*pop['Fast_Blue']:.2f}, SilBSG={5*R_gas30*pop['Silent_BSG']:.2f}, SilWR={5*R_gas30*pop['Silent_WR']:.2f}")

    # Empirical check on the 77 cataloged D<=10 Mpc galaxies in Roman HLWAS (2603.12981 Tables 4-6)
    gals77 = data["HLWAS77"]
    assert len(gals77) == 77
    sf77 = [g for g in gals77 if g[0] not in ("NGC3115", "NGC4594", "NGC4600")]
    L_B_sf = sum(10.0 ** (-0.4 * (g[1] - 5.48)) for g in sf77)
    sfr_hlwas_10 = 0.9e-10 * L_B_sf
    fbh_loc_ini = 1.0 - pops["Binary_LocalZ_LBVmod"]["SN"]
    print(f"\n  Empirical check — 77 cataloged D<=10 Mpc HLWAS galaxies (2603.12981 Tables 4-6, f_BH={fbh_loc_ini:.3f}):")
    print(f"    Star-forming subset ({len(sf77)}/77): L_B={L_B_sf:.2e} L_B,sun -> SFR~{sfr_hlwas_10:.1f} Msun/yr -> R_CCSN~{0.01*sfr_hlwas_10:.3f} yr^-1")
    print(f"    Expected 30-100 Msun BHs in 0.5-yr 2-pass HLWAS within 10 Mpc: {0.5*0.01*sfr_hlwas_10*F_30_100*fbh_loc_ini:.4f} (or {5.0*0.01*sfr_hlwas_10*F_30_100*fbh_loc_ini:.3f} over a 5-yr archival baseline)")

def main():
    t0 = time.time()
    data = load_embedded_tables()
    pops = run_suite_1(data)
    run_suite_2(data)
    run_suite_3(data, pops)
    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL PC-003190 VERIFICATION SUITES PASSED IN {dt:.2f} s (EXIT 0)")
    print("=" * 80)

if __name__ == "__main__":
    main()
