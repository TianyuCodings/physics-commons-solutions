#!/usr/bin/env python3
"""
Verification suite for PC-006401 (Revised):
Asymptotic structural relaxation beyond the avoided mode-coupling arrest.

Self-contained offline verification script using ONLY Python standard library,
NumPy, and SciPy. Embeds 6 real published experimental and simulation datasets
(1,098 unique data points; 1,141 embedded array entries including the 43
Brambilla inset subset copies; SHA-256 verified):
  1. Hecksher, Nielsen, Olsen, Dyre, Nat. Phys. 4, 737 (2008) -- 42 liquids (609 pts),
     from public Roskilde Glass and Time repository (http://glass.ruc.dk/data).
  2. Simon, Barrat, Berthier, Phys. Rev. X 16, 011035 (2026) [arXiv:2506.21290] --
     Fig. 5 NVT MD (60 pts), Fig. 7 8-system fragility (257 pts), Table I NPT path (16 pts),
     from public Zenodo repository (DOI: 10.5281/zenodo.18223652).
  3. Brambilla et al., Phys. Rev. Lett. 102, 085703 (2009) [arXiv:0809.3401] --
     vector-extracted DLS (37 pts) & binary MC (22 pts) from fig2PRL.eps (59 unique pts;
     27 DLS & 16 MC dense-inset pts also stored as explicit phi>0.55 subsets).
  4. Berthier et al., Phys. Rev. Lett. 116, 238002 (2016) [arXiv:1511.06182] --
     vector-extracted 3D polydisperse (Delta=22.98%) standard-MC hard spheres from fig1.ps (16 pts).
  5. Berthier & Ediger, J. Chem. Phys. 153, 044501 (2020) [arXiv:2005.06520] --
     vector-extracted 3D polydisperse hard-sphere standard MC vs Z from fig1.pdf (11 pts).
  6. Scalliet, Guiselin, Berthier, Phys. Rev. X 12, 041028 (2022) [arXiv:2207.00491] --
     vector-extracted 3D (37 MD + 4 TTS) & 2D (24 MD + 5 TTS) equilibrium dynamics from fig2.pdf.
"""

import os

# Prevent BLAS/OpenMP thread explosion on many-core hosts before importing NumPy/SciPy.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import base64
import hashlib
import json
import time
import zlib
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, least_squares, linprog, minimize, minimize_scalar
from scipy.stats import chi2 as chi2_dist, f as f_dist, norm, spearmanr, t as t_dist

LN10 = np.log(10.0)
EXPECTED_SHA256 = "fee7462364224154eb0cc6d31308eb531e33742328fa9e299577029d4baead2c"

EMBEDDED_DATA_B64 = """
eNrlnFvPnFeRhf9Lrtutfah94o4kQNAo4BlyMRJCVogNibATiJ2REOK/z3pWvf3Zg5BmxBVoHKX7/fo99N61q1atOuz+y0df
v/rqD2+/fvV9K2V/9KO/fNSff12ff/SjX/9aH9zLrZ7p18br3n4Nv+rsb26/bl2frTH6bfR7LWWUetv3Xc+qe97K/azZ95hN
h2X20WMFH5fa1l5lj9/85vZR/9W7P/sb+9CT/cRbi+rXxaserdflT67v1WuLvspsPLqOXvqMpcPdR6s6davr3uvsZd1a2ffW
oq1b9DHmfbTQ02KteZ+HAYxnz5//xCOYzK3N5tfi7/ZoxvSrzw6fHT4bO6VQlr6hSAqr3HuZdVTN477LOBrfus8Y/Zx5a/fe
9swxz9X7XIsxS1RNU6gIJk5fkldPIc1oY1TG+OOf/uQzDzHKeyF1D6t7WN3D6j7bfLb5bPPZ5rMthbcZroRz61PSiDMlLc02
yu7rNvt91TjILTQpVk8rOkOC9Qz2bjU8g33WqaMwgzZOzBpeZX2qeQ1PgNXXzJjAx79g+IcFPQzvHNQolazU6/UcvXX/YS0r
w6/WwbL8ah0svrn65qqpVb3phqY3XVtTQWqUGSVFGVLnMgcjrHW00+vRIQoya0cjt873dvat3vdYUXWbpr/qau2g0Wt1jqRV
WiB9501Sn5JI2TcpzdhSiONv7/tIEE3jP/oaXSd9kQzauK119OV1D1nP6ffYJW6Smj5cLSyi5+3nH6cl/B8X89aqz1afrT5b
fbZeS730/DLqvkmtNE70sY4IDHPftGoaRvSdTyjR47Zkx5K4zurLVltz6bP71jCqVscarPkj1Dnaln6itnWevca2pOvUFHuu
+fNPmE7vXUZ361JaybpHv0uSgoK7sADxNN7WXWLrNj2/Xms4y2iaUlrJHrqj3qeQpLR908wEM6cYfM44dXUZ9rzv2auE3BZT
l9I+HXlMr55//aEhjQ8kPT6Q6/AQRglN7R7ttkOIJYPQem/prpTh3IY+6f1o4nrMXrIRKeI99K90Q9snP7zhu6pwQmKsMfMt
8q3lW/GbhLM0VJn0khLqeYKGKiXzX7JJaZe0wm81Pyy+pB19yEgl3n7vCOhIKPd6xk2wcu5jDl22G0ut0ccUHu2Kyciuup7W
NFvhwdhao43WSl5airt0W0LVhPoQWG5WV2KXDtq4teSnlGObHzF2XefY5rsAoiawfvpxuhLUVpiyU3UljZRy2XulBmso69LB
jeahyaVzA9pchLmp0QWMBW2P9FcHQwfCKB1JAU7nABCRpUsK545ScsT1whUd6Ya9NzLSDRt9l7R0NKXGSE1HSxaidT27+TPu
qJsj3wHGbO4I6YTmzNnesLQx9BSgaEq4wjVZFegtXca+jmxGK8Vo2sY3oJZDmCnFva0TDZOUhzo9PHfdseTxBCCSpdanaKgH
Qzrl1FtsjXVOhBZSgHkEJRWlGXMLuOS012od1yeAX7Pil5YGHxj11GRlFUsXC+a56s5KCOBZYdYuvVIVfK/0SjIHed65vKif
rBKJUgcIFLboq+QhFj5DY5hdWKMjaZCEK8yQws4iO9GqSx1lnbqu8fW72ejkgvQORmwOqtRsF9b+SGXBn1bBimFNHbIvyUhH
glBdwnWyOani1iponTUWnbtpffDgR7ovh6pr5eU0HYSrwYVUp4mqSF3GnAxca7ebdA/8EFastAp5YjkNzUnae7qNYdeoY9p7
nNgyF3s9oaMdpC2gd6mABSeWUgVVPQX32eef/+oJe7RyI124PPhIB94S7g1kNhpRgMtWJGnNT9Ar68VmQQN9vZZbBtSH1JvR
yeNIYHZzMtPphSxa5HNCyupR/OSySSyxR83HyymONEVRuHGZ4hJFSFMsLEzFtCZLK/d7sJTLFHGCtsUtFEhb3OIDaYySUL2M
MUAvjBGSlsa4to+4wxPAGIWzJ41RiBqXMQ5Iio1RWixByPkUsTKROjEUVlOKqvHrKYmKGnITBorONH2PGI/cD0q3dUed1jrh
lXyWDERy0lkNYqGANeQosQe5R1EOPbtZhXdIU2SqKMwGaqTBIiICM9Ej3VmQIDosKjqS4Ell5/FaCAaOD0vXmpawd/j0s5//
u91D0usj6/O8i+fM8bwI9zD8FEPPeCLf48hrygcv6KiclMztdjQzUZBmRyiPID1eQiXxWPBPSguu4US73KUWI0cnZ7yTcR60
xmzk088vRTFS2walzuWBzhXt1QOlCPACK0IdSXwMsbn6QkXNbLNuLR5rvmFoK7TYIe8ua5RZSmEkXemYTBbglexlOXq06IIs
FFehp0jzxcQ0fMlZMIS9SRsFdtZ5vJOEORKnfpnjryjSUkQAdqBciRhajjly3KuA0KjtwJzQ1dHRouOT4xr3sA6iq0vfnroa
8mapq2I9K3VVBsT0dL3gke84UtQZUwC+tNCxrDxSRZFqsQnwRpxJj258h/y48EZoALexRYPIYYWSAgvNmbOYsSaazvfIFJYP
CSLOtXrPf/bAaBZhGJkP32Rl1hQwGOmw5NCn4ZfnVKOujk6kvOa+xBUb+EVcEzppca398LNa8su7jsXs5YuW4FeLKwKnMRRu
UXDITVJSuVH8izhhXbAKLekRAZIQ7U1knAoiYMcyRPRGNItIxEq6Q1KWdBN2hblhhi9DXRJy69fsP/3cIZ1wDbtxCKmwjNew
hTm0lOr71WcdcuKliycgVn4XRt+ELgvj1wSXKJtVEvPUquDD5d4hRA0CqIBWUcMQy551esWAoWYQ1pBFM9tmeBnK1YlSCY0k
FL1KxnDzk28r30a+6Yru4fOm8ftt5dvIt7wkuARoaBwulmx3AcjE+nUg6i11VlgEg2XY0gMhIewB9etCswRTE0RRTLHaQqCo
wFpXXMF9MQ1nQhl0NxxhafZ+HUAQ5fA8/8M6eBy5H/Nqw1tzJkEW7FfHLtvc27mFZqgTS/LrU9R/M4vXq+9dvnf53uV7l+9d
mSto7zMGy/dO3zt97wRceeV4+tjP0XoMv3IcPs58QPdxv3ID4ylDUH1cr2zBeMoZHI7HufIH2MOWCUubpapTjqKAhwpahKYw
rltUGXOTY5c9lNCKTvIHcl3lbpYJY8PBaUGIGmTNErgeIg9zkxbKXjpPEUMDD/SUICwwzxkHKxwoloKQAeG1QQoTRAolLRm3
FJoh6f+KwEUVB+a80YiFVy6sCyGxEEsjEjIpnMThzJKh7hJhGDDQexeBl5agQkNkABEVIgpsWf652BFLS0oc2CKsnSjZ2Zph
NiM5hOAvcKsDRVQcc9e5LkyWdSm8EGwSn0gWQktyEsIB6XY4VNG3EolDX+RrHacKNCvBRGHEcqcTsIQoDYIN0FSXimHZF0qe
orNo709/7JRFtUpVK1zd7fLOxV7tilJl3IX0loNief2hQ62n7GMTOUDyhGJ8doIkgL3/z15n1ot8Uok9nO2S8eA6sWbdClZD
tRz/gN9asSQjUKgHfpuIIUrxkgu//56/U/QXCeABwfq7/g4s6STP8G0TRypHRl6kE7qITBSWHXZGaAC/EivuUCgtjdBP8yTE
ERCfO6RWiLgcXWFuZJg0/NP6xQUBA+HqVNipRVgO7hh9HBkwSy2hau1uBLoEENtcqpYlXR5XFnGgGIjz3z413kuLJF/8Sr4d
v4nK+63nW17S8pKWl/S8pOclPS/peUnPSyIvibwk8pLISzRhEmojLxl5ychLyG1wLp8ik3DqTZfIUkGb5UScBNKFTzqFpEjY
NGy+LwiV3pwYwOx0xYbI3Qj4r1yXYgjJto10hSKCMtkMRuSJSvIHecjQ/EwgxFuHfJp1Xgxvom2O72XSpGs1RjEJvLqjDBn1
vIEyOk1EVUgTNAcP97q0LkHwIsAICLLcH1ET6Q5ZW7mwdsM4AsSWOs+b3AiufEK4Fcpo6Iesry5Ed6VMQg7SD1NRiMwS3BIB
0Ah1tIheCNkbGdQ7mQURMZZct46FyGAFcr3wdpE7ndNc7mQzFDgIJTGyOTaSrqzMJskjHRZhFsQpwp79ZPx5E8k+WvJlYvH5
F5/91KBATvk4KdmvRIqzlUCZ8LB35zEFA+Kw+VbzrZACk8VpUPpKXpdfp18V3N7Iyd3ID1aZCvgPTWaZFXQ4uwXSK+zGQvF6
eAlyFkHgwYAFazKCudEnSBjcvsqFkCDV+hRCBfJYMOk7Ia/GuO5CTRwHvOx4iaV2RI5y3ORJyeguoodJ8k9BqAKKJKCCapH8
vjMRJO6eJqt7CdqkaMjtl188fwK7p0T6fJ9gT8d5udW4HPOTw04Xfjn1+MDx7/fkYD9yhpq9ogQQ03WIGZAWKSdmAU1T1E46
ZJdUUolbEb1YVshT6uoCqes4WRG9Dt2XqUofNq5vg25D7hq3KfEevJW0atUojvh879AgJuOS3ZHbG+JqZCWMU88vnMILGnWK
IagYj4rBqRipimGrGMOKAY1Xn60+W33WqfDu5Hh3urw7gd5Lkq5ks3J2QAacTh7oypQ3J4U0Nawk8McdjlIbTmGB6nKwcuVS
BBEP2bhUWYs+TA00r7NIoGB9WnZ7dYWW5Bo77EKM7kaQraBE5qTFkcfYG9hezqA7sSTCJ7K8nEIGwkq4UiQ1lP2GufIVx3iy
JB6G6zklU1tOOxT7Mo6tIMVhdJYXjsPoq4blMPr0q5I1Hm58Dx/H5d6HZ1ec2xsWHVc3iI78gAQl7JI1kdFFiIe1EKSSkyEW
E62T376TgpXANC758gMVteI5EYvxd4cOGqkgVZA57iYjaIqsjs+0YvfqnCpZwEGG1JEw0bbVWPLBYnVDI8PnJP3k6S5cCDpl
1BK7RKaPU/OudENzPaW5wvJeZheh+UBaT3U/M/dHYmK/J0BXemJ8UBXsD5JELk5IPu3DpP7kzElvdcpfV8FGqCEXcBMgM+1D
PiHkQMnzbVjFnBAH3StJiLNNMmSyr2FjbwTSrgQpdDmUDkgtLoIgIWPlyzV96WYPw9SSkkrxnBrbR15ujCxXrCmsMUg9/zBm
FqV1XpN8yVPwfJzWFL0a6wqjHfs156rKTEKmKLE7rylqRrrE1Gz7MzAbHm2SpvlUp1VkUuMRblcnwl3OSNq2O9lRMm4LKmwC
J9KVqi9C+JRxQ80y5RLJ6dZZJKZliAS1uCTdZ5sHpYgKd7uRFUY4BLW4SHvVQ1oseI5wS7qpMP4ciM4BzXThfR9fp2noyyvO
x25YugxmVXS049UXFIPglLyY7l1p8t3JVfmGSnlU6hR2//oCBZTd5VG5qcUt5uRlNB/qu3TXuZDhC3tigtQWV0VECAb714JI
g8hOYG1UCIRqgBfhVCNf2nwkmymbmEhHkjNq2cjHNLI6hPSVrJ1oDbbVYcPRnAsmhUPhyslNDUC3NPLEjcwEorlL1TRYMjjS
xEYYJajUwd6uN1ZSMSM95Qw5Va2k+VopmkfSWyqYcjvVyvkrVwY7Cyu/dCLfuIMMKLYFK+SvNfLNbmAVXzgdcUIz/ZZ3z5Z/
5SVyxH6b+ZaXjLxk5CWRT4m8JPKSyEuCS8BLLUVj0VyHcuZLHGfj/ySrmJBp+Kh0RMMmVlsL30bCQeSOiHB24I9sH3nMohsg
kVqPSo5FGqNx7EORP6DrCu62GwZqtQMmgiB3RphfzTp11ZaTBbCFqgqOdN2ijuAcIDkR8VAMRIpxKlUhkFmDLsMJRun9cqQo
ji3gEAPwinz5OhOk/X2Z1l790cLQHy0C2cKQTD2kUsWBmoiF+IS+glTUImkilkEE3ZnjmNBDRQqyPviBUCg8EEUP/vY/fZmO
0eznySX+I8C+PwDz+CDK9VlzrGq+Vc29qnkYeTvnyWrjcnk7hZ8KiaTetyl3VclhSHermT/0Bc7QnOKXYTVYBIlwrehtEimQ
xpdCC8YlMrAvMMlt3q/nD4iKRoTFLc9FKoIXLaw7qYZBRwJJWpIJm4TAJnFQZqlOeFO32U4bat1XGWYd5JVZkSv7LeXZmT3+
4pMkrCxfcQkgssR4xeQKiObDLZSnnGpdlwtoj4jclUu7BwLezKg21wu31WTAnIgQFcrgzabzeKJbYhou3Jku2K0RhdbjuhSp
EhwEtea6Z2ppO3QzePBXO8vFldsHabD9Abf+X5tdnAelQn4gc/hhGW24KCtqIs1FLRS/8xk9EoFQXWRopBlFVxrBE4kZ+S2F
Gwy0Cx7IkWcrxihlxMX5ZMNt5vjTEf/jrQ//mEW4prKDAiLRdaFcCZMX4kmfKdVv0r2H4FWukqg0FJ/S+KTFGHCXQfbECQPA
a85DWo1YnbImHRQ4w9AVUlgi5bJcKxXczE4lSU5j2geLYM+SUMRAyunOVFHiKv3qFKKmZ+FpgYSCehTS+88/Jy5hy8NFWexZ
LL9lrDQbiSXseky4BYs4yQxaXyahMSrjPiWrzcAPW3VmxJUtnTh2q9CwSqBGss2VqjRIOVqdwmdRqUlV1mpFLIUrlcAIH+F4
x6Erpbmggkw9IOQyJKgDPzQv6UxEwfEgJa6bRWTkW4T0+PqewetEh5wwDxwwvTlRJBhTZmGCWPHtYDUiU/KYqLE8PEggu1zk
k9zNJJ3uxar48uMfZ8Cfjrem43XF5xgueVv518q/Zv41yc3dnOSfmeSfmeWfmeWfmeWfmeWf5hZCkEwlzEmtREYnnBFudkco
JJCFm+RjyK45xyCoWzX7txRASRsmDqISjxMkFNiaM6mDpCkCkk+/6pOHACXrk6Il058WcRqBT9aKX/7846ca4MlWDVO3mW+R
by3fit9KXlLyEndB2fL8ly9xNbDb+PwWWbGoUnZ9MrALEvGofufOSmNCJckteJRjpABXqPd1NzRtCOYgf0jTzyBZodVlsFQx
wEa8qz709CWntdyy5IPiilKlS2OmDyAXhG4z/TcPJ+AY+wpBHXu7PShLoob3Ym5fbg8ukI1EPusI37zgalvU4pzqdIkCFx3s
blCcApnpBgMRj4BYKYoJWy3pBpkQ7H8T7dHeQnJwUlW2TslqSA66tafgFQcUiet6oQ58ys4Jfff6qbdT83yU481TXZolCssS
5/IRXm2OfpXjHd1v+7cZWY5f8GhaY5YQBfwkwFj2wlL5OSB4xK2LxiBT5aABz67rjGYuLIwQTkT647n1zyEAjRTRmytp4sKL
bojuhXn3iyTDw1kP+67u8ky3Z+su9nT7PbNhp0316sC+m+N0h7Am0LAOv/peJw7CvoJKmH0g3ZIVT00+PWh6ktJThpykdemZ
CNmxNHlmYIGzajSn3iYPChdHeHKjDtf51k7bDxVwWAeYIR0DpvSARi5YbGfSoYonqvRmYRsy6Qqsw3yRzHAEJ83vmZ/86+2j
t9+8+e5bmc188btvfj/o6H3z8sXv3v7pHQKTqE1/oOgTcUMxTgm3dvF/o3NuAQn0VES6Zjn1UBBJqCJ/zmv+c2I+T/GsNSlw
uuPEZdqe/zicZ8zhnlFNs7iDCSiIJAeFenMns8QhfSCsuXMwFIrkVBxFeXAzU3yyXFg53yqM0dPpuytwc8xFYh6dzl/SlGJ9
JO3u0BT7ASmeXCvdWcw3tvs7i/zqhrzI50jW8oFx3FSUGVwxSArim8fwOM0IRtNo7xyURCWo7T7jSrlFjHM7ATtInMGEFUIe
kqx6rmhQz8YuiZrOJFM2rdJXb/5VF4qwT6Ol70QT1NFwcxNlOz3CEDwCfZZblzQqHQmgmpiFM/tBYvmQnqXtyH1UCi4VgIBq
Ck86qHmcjlH0v0AUepMr2OOi44KMiG0TPFHLLu4jgZOBQjRF0vMbxIrk3WD1NJ2WNUiBr8cCtH9pI/EqaKxboKNVEJZXPL0i
cE1bGI2a75aL4KgliMHcLeS2J0r8o5g3DPoWFHBK33VuZ1WHJt/m1JIMhH5e+N0UNN0ozMzlnmGaFORgFbh0p8E1i+qMKO1R
9GI1KolLpKzds6E6WCKdpPBE+eHv4NgCx37/+s9fvfo+HRh2f+QfBuKiX0wO1kw5aM1aluFYEcYAi4i0C36MvQKVkbrldTpb
RAmjFFe9QvxxOBMw6CxBXQTqNC/ymQjirigYCTM5LI42hSeYq8RXJvEhHeSKKY1a/trms0eUZmS57tAqBamurtx1a4kUG4Uz
1lH4XD5NZ+xyPVv6gb/JGTitxgyEToyxy303f4/McLh8D+drI0ch75n5DalEoQuYTOpabh2TbKJQhwPmxMLMk6Rcne/VkVSG
5DOd3zzZqY8/fPni2z9eSNVpKCDRySElSPe79Gtx9O7WBw7HonRvk6JAUyIPhRHFhQF51LGz0Tg0zHrcT6mbFRzNtLeuFXPL
CWnUUv0wAfspjifpC782ngjgiUvdN3UE99OmrGcqiHOjMnAdlyU29ODaPiK4crQNFRSQoxRFYNZc9dKRls7ORowxLjXSOfek
CZ9EY3wkQU4ripxz5PMEa4OGO5pVFR97oUMMvueyETHjbTRJOYXsccN9+KOhuXolpQKbJh3SKyPTI5oq+VEX5aYsJs+uird0
l07B/H00pxNpd4qh4V51alSANpk1QQ0GSTLzEFeis1Ima/kRxjiZTUX5jG29aWhV8xFiCx8pOnNmotDnQvmQFIxsaZlI0RA7
3T2kFTtRUvE19X6yaYPKPwAnEzmWfek732lb8Bq4udNHsuoEYoW/pLvjelpJLZOJdpA7jYv2SD9bwxe/zgewWef6kE7VtEhd
uXJgwOXcl5nua9yNs+iCgqztUUfXYX4mU5ipHmwYwVohvrRMcDS2v6JKuZ2xvtcmhfRzEaDT0yIWVFtt30LJ8No1msV9L2XF
4iezi4VeFo7IbRkHKJxZcPLGOForHknnY3UTD7E4A7wg9rx7FdguQezcvOzSv2ZsZr+IcJujJUxyAlVEk7YRK1TVLC0eQUUQ
HGixyaFR6KGgJ1urhhUJiAaXOwnhoP3f1nD8mcxblngesPJfDwIkic9jjqcnS4ud9ZhsrdiO2uS7RcHcwaCwHkF5ocNNIWnA
lHwt20b+cViOtEYZ8119yE5Y0jmcFR/vUDlNfEOwLZVFBTAxf4zipZfWNUdPsgvxOkteQatXqDnEOzORtXnW4Ga3KRw33YEP
7r0xvHIujaNqPVNx55Lj8Aa6Q8N5nFRH8Yi6U7Pl4Dw+2rSLl6h4StZCQV42QYmiTgM/Kbdqq5EEEhmkZ7skcMmdDetFx8v0
lIUwxJLSrGZLJYDO+jq6AcMyO53+Llt8iG15cfXm9DwVEmHScq5bahleb4jadDfFd+/+eHlzuQm2DNqbC4m7G1nYbXFK2idd
KSOtLeelEfP1GtFM9SWvfk1HGjrDyy3c2gYwmvXrsYksNMud/LGGLVNidUv9HWxy56NIn1ylzx2aHI29UpywHGgya/4ChOUC
2F1GOZJvTGL69MBTCmg/rmBgUhdChtKc5BCC/mrcZhjHCya4EUU0Rnv27eILoSFfmCdlOtfCBykPn55jJtcRDnQ7GefgHA2R
3FvGBEooFBhBG7nSYvcl5lh34skhD2QRyUPYNoIQpXryMjU7D3Y3XpgAbbI9tB7Zlu1+s2NVx6yqeYOMc1H0pBNFloauiIE1
2EzTIuO9SXdIRTsbEtxEWOk46tSCK10r7s1n61yXU5qNrIhrpDJSI8d3P3z/4s13r1999cPrV6lSE165vftv9YVzzdYDqgvD
mLEJBG1YMljvfSQLyH6N8cSsw/9MIKkZWIgk7m0YjS641BuZOClIu+pVEzBN4tMDK4Sw1ezLznvEw+3ElX48JM9Puh1p1Mrh
HHYwesXkd+Rt0gPBeK0CJjMeXu/uBtA4pRU2Bzp+hjVfmpewzqKnb9aCNdcPlgImw/UR9meW6O3b9+ROaDv5zzzMcZH0Qt/h
nUKy7GMPnrV0OvEIF8y+JOmaiL0pwmWsThzXnc/RDDSEkpz9klRxXq/jPVgIUS43n2puq++ePWmmv7OlvfeRBKiJp9u0Ze7e
vOQkWg9LJoi3jNUuI08TK9Os6vAMyyX2SsslO2rMGzCotNx62Yee2J1KeMSDXlq5yqwuCS9NxY2Ke5GCtV8oV3OsXJO3CtpI
ZvFmWlrypAmXVuA/kuEo7nXoIZK0W01r13z2vlhJmyOVRoaVfdfyEyLRqT9SS/HnnjxKbPLkbYTKPQ8X2z8vOOkzNUg8PDkm
fvMyAfm55kgDrNnpVU/KRb6THpNcEN2aS1JJ+DsDI4PIdGah28eoEqLkNqZgH4nvBTxPkl1U0R/R4WJ8mdeyC4K8JRqgIRGa
Yi3ZhX7c/OLem7qTgTS6NzKIQThELuzP4iTVsgkUDfY5ZqkPfX+wjvEUyv9NIP8I430Qud/Cwfwjio9H4P4I1R8Qgs6l8nrH
gw4WXfPmdDWJ3MNVtSRufhoofHI/KckDo4xcmTVxwEU5yN2wHp+JmYOUJ4UVx++WPPvLvSxMueSuEhwKB2S2UikBu5trZHc4
lo/JJpjLDQsSi7Rk+cf7apa0vKcXoefGEbKbTvH2pIK5Mao5ivReUi+AvyEH3xi8n7TyzRtUGxWbfmEmXevn8naL9taMk3Fu
aQnY88n4QLFdoiuph0j+LuYbiaOFHQppXFngp2oc2fUqPaY3xutGb9BK/ynt8x1kE5Pob7ozTKfoP7Bnp3lp2/qh5Sdjdckx
Qz0SAsfInGnK5F1isL4OsNrZgSDLL15HRa0rY3oxvemWMTbzlvQl1CnaToa6ImdEF3oxpi3C2JmoJS29SDoAkWZUvLEHzVDU
ZzchGjtOWpKE271GhRSSF1TgMNpOCjtrtzdnc+vwMjV3JLmlQTOr9v+atvyNtUABfpJ+ud5DIN7c94Yu2xDpsLu5ofeMVALq
O24IWmA7eSUZnZhFtsK8++71D6++vfw8scEM78LUOsH80kSnkMUZCCJdCIAdvfngU1KIHVXWGcAsQ6RK8JBxfYih9JWhwjnm
Pp3tSHbvQYtjApdkVa0AwmqRbZPBtsIf+Ru8Nht5pDV2qns2UFpJjK/76Y5Nn4K92WZnR3LsSoBjtCMcSYNoVyGL+J0ifDrN
Q1CcUazkkipNdTgh/uzS+gVK2ccrLsEmVjNpmrVTBuzxtoI2gjMrqGA34Z4INzIwystps3ZbtndUFwODBNK7DZuoey2beNW6
Wku2fyWCVT2oiyux1IfZ6M+OFFHHgBFqIaDKIn8KCRT6/U1m8N2Xv339qpIbpBMsa4x378L0puYMSsxK7ZIte1uEzccWZrw1
FjNvSyYT2h99//V3eugj3LDje2IgF5e20PySRm9faOplIdr8bfl+sekzgd9+/+Wb337z+vWXTVDE6F++fvsi6kW4at9OByrQ
HU4MxzQDpEw2TbvG8ueKQfJKdpzkJ7o1P1EUk5+E0yniZ+EEHaFDXiGcMPc1tPm5iphGfrK73Zxs0ftnBuz5+mCZtlJ/iTyY
JbPfizIWB3tmzE4gYG+6jcXkgM1ORLvz10Gk2jUHBWW9Do5pr4ComLToYDisZ/dSfuOhwTwPhpnzEKTkLElqE0k/c3aTFM8z
8wPSuM/Q06AF7RnlUgGGjyQgUmLP4CSbvvdnrBwhIkckRLT2z0gcyuVWjg5bIPwRLwpNntHDwCsYpze5d5/x3K4/igua10fO
Qulxzng6V+kspcmd/7d59ZZZvplRoRHaxStDpS7urBSvBQthW4f7THnNKilq9c23b189qM3/MyX4F1ihN1+9t/u+HnY/9ofm
XurDyiX/PDgXAJDqy4PVLsG3M3NJIvf5SPBrP0SfQtwjnHjX19SS1+yV6XVF4jUlLqYzU/Q7cjFaST3A0afEKRKl6HVjml3L
32t4BvjiCZ8RIlUSzM/MRNhB/cypmpWm1hb+msWQ75w2tfpAMdHYLI1Rs8oa2biKZSf4LYwMvPNAHCMPjj+yM/In7XE7mcbr
kwFgciCnzAFbsU4eLNPva3E+tJ5/NmH/84kM1/bq+3dff8OvidV5yS0A4ESda1JzX6pNNijBoF7SuuqbMvRLIiQqshu85R74
QhHKB2aIHMzhKAwSVLI0VJafN4kE3Exe6TXJ+uhgr+stezOpJNNQQ2DB76LQSnAbLlIUd3Pz+wntxm/x0NNHQXsj9Nu0vQYH
8h/8tMKi/WCKNbPPp7E/kU4CdlUu2lLFlW/UnN0Fv8HiORta9pDYi1cvv/k9gmvF7WbNbafQi+HgZXuPLG0wtIF4x59/W6C5
iLH8a00unbvTjaqJfxYiM0iHwrqEPugKo3k7gy7/dsdxN+oz/3IaVcVnrs6RIQUVxc+y0s3vgiTXaVmqIVvkdLeeGwY7CjOd
DF3v7dASTjmWvn7atMpanu/br758/fqbV+800ebfm3v54s1LZjxc9Tz+8YMJo2X3EL9nwIrQLCtdm9my2HTQREarF0L0R0ES
u0X8u1wTcVONYTcglQcWQgyKIvZ9Mh/vByveFrIZ6/LazOMlPpSKCSQPtYLmdkE2IdPFDsGnUumfvcH2z509bly7CRrWzb+L
ctznBO2FTLLtiliBo0ElwT/DsVdZ5OphlM1pPXLvcbLbyz8ltDgiubF9lg5i/7IJkSQVY1qQaKzPLdPUoNjRQCDtYJCufPbT
XPtDFa3mvk/SR/Zx5O3d7KgVdsW2+/fKcEX86pcZ5iltXH48zY/CXObvRnPfwyZNNjJKzpr0yaRGUKpxANpMnbyVpbnvnTZn
5wLYAZIhIr86YpThl+Ru3gJenKdZREgQ+S1G4hYsheVQNgCIQuWt51YoIoe1nUOJO9vLineLA5cVDaSCxCfeKc5mVi0pu1ko
/kNo6DpdZEloqmKrsVtR/CtagkOCE/9W4csX7969zX0nklhxZc/bsti2Uv07Nt48QgMYP0TFT9WwY6RkI2JQc2YjJc0JqOam
smgy0B6W4B/cIR0x0t6nLYHfJGJs0ISeBrDHtgFEWP0nu8VQ/0W8gPoHP85EF61keWjCqWTRbQdBisvNo8M7O8lEywoAmplm
QRJKSBX+vRLsQ+DIAT+FsdH9wpZ8zKLTWE9XyXC1VVZB8aHZGnTz+p8qeCkT4ehuxpTmYltWmkqGw72E8yLStmx0pxbofoTB
Nh2Uh4QJv3XgCit7qO/sIws8Ek05mwMtcTPa08SwaPnSoIm4g+opxbzAsyFsdmqSYkLqWtUFEEl+7LlCNQpaOKiDdzYla8zk
c651e6hE8c/SLG+QpovU2yzJGrnyllnR7c8oH9Vt5djL3dJsrg1+s2tBgdk3sEAVKtmbHggNRC72r/8Nbu/5/Q==
"""


def load_embedded_data():
    raw = zlib.decompress(base64.b64decode("".join(EMBEDDED_DATA_B64.split())))
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == EXPECTED_SHA256, f"Payload SHA-256 mismatch: {sha}"
    data = json.loads(raw.decode("utf-8"))
    n_heck = sum(len(v[0]) for v in data["hecksher2008"].values())
    n_sim = (
        sum(len(v[0]) for v in data["simon2026_fig5"].values())
        + sum(len(v[0]) for v in data["simon2026_fig7"].values())
        + len(data["simon2026_table1"]["T"])
    )
    br = data["brambilla2009"]
    n_br_uniq = len(br["dls_41"][0]) + len(br["mc_41"][0])
    n_br_tot = sum(len(v[0]) for v in br.values())
    n_b16 = len(data["berthier2016"][0])
    n_be20 = len(data["berthier_ediger2020"][0])
    n_sc = sum(len(v[0]) for v in data["scalliet2022"].values())
    assert n_heck + n_sim + n_br_uniq + n_b16 + n_be20 + n_sc == 1098
    assert n_heck + n_sim + n_br_tot + n_b16 + n_be20 + n_sc == 1141
    return data


# ============================================================================
# Core mathematical primitives: Universal constant-S family Psi_s(u)
# ============================================================================
def psi_s(u, s):
    """Exact universal constant-S family solving Psi^(1)*Psi^(3)/(Psi^(2))^2 = s,
    normalized by Psi_s(0)=0, dPsi_s/du(0)=1, d2Psi_s/du2(0)=1. Smooth across s=1, 2."""
    u = np.asarray(u, dtype=float)
    d = 1.0 - s
    if abs(d) < 1e-4:
        if np.any(1.0 + d * u <= 0.0):
            return np.full_like(u, np.nan)
        z = d * u
        q = 1.0 - z / 2.0 + z**2 / 3.0 - z**3 / 4.0 + z**4 / 5.0 - z**5 / 6.0 + z**6 / 7.0
        L = (1.0 + d) * u * q
        if np.any(L > 500.0):
            return np.full_like(u, np.nan)
        return np.expm1(L) / (1.0 + d)
    if abs(s - 2.0) < 1e-5:
        e = s - 2.0
        arg = 1.0 - (1.0 + e) * u
        if np.any(arg <= 0.0):
            return np.full_like(u, np.nan)
        la = np.log(arg)
        x = (e / (1.0 + e)) * la
        rat = 1.0 + x / 2.0 + x**2 / 6.0 + x**3 / 24.0 + x**4 / 120.0
        return -la * rat / (1.0 + e)
    arg = 1.0 + d * u
    if np.any(arg <= 0.0):
        return np.full_like(u, np.nan)
    L = ((2.0 - s) / d) * np.log1p(d * u)
    if np.any(L > 500.0):
        return np.full_like(u, np.nan)
    return np.expm1(L) / (2.0 - s)


def fit_psi_fixed_s(x, y, s):
    """Variable-projection exact 3-parameter fit of y(x) = phi0 + B * Psi_s(a*(x - x*))."""
    x_star = 0.5 * (x.min() + x.max())
    dx = x - x_star
    dx_max, dx_min = float(dx.max()), float(dx.min())
    if s > 1.0:
        a_max = 0.998 / ((s - 1.0) * dx_max)
    elif s < 1.0:
        a_max = 0.998 / ((1.0 - s) * (-dx_min))
    else:
        a_max = min(50.0 / dx_max, 1e3)
    ym = float(y.mean())
    yc = y - ym
    yc_norm2 = float(np.dot(yc, yc))

    def rss_a(a):
        if a <= 1e-9 or a >= a_max:
            return 1e30, (np.nan, np.nan)
        b = psi_s(a * dx, s)
        if not np.all(np.isfinite(b)):
            return 1e30, (np.nan, np.nan)
        bm = float(b.mean())
        bc = b - bm
        denom = float(np.dot(bc, bc))
        if denom <= 1e-30:
            return 1e30, (np.nan, np.nan)
        B = float(np.dot(bc, yc)) / denom
        if B <= 0.0:
            return 1e30, (np.nan, np.nan)
        r = yc - B * bc
        return float(np.dot(r, r)), (ym - B * bm, B)

    # Vectorized 48-point initial bracket scan (identical grid to scalar loop)
    a_grid = np.geomspace(1e-5, a_max * 0.99, 48)
    U = a_grid[:, None] * dx[None, :]
    d = 1.0 - s
    if abs(d) < 1e-4:
        z = d * U
        q = 1.0 - z / 2.0 + z**2 / 3.0 - z**3 / 4.0 + z**4 / 5.0 - z**5 / 6.0 + z**6 / 7.0
        L = (1.0 + d) * U * q
        valid = np.all((1.0 + z > 0.0) & (L <= 500.0), axis=1)
        B_mat = np.where(valid[:, None], np.expm1(np.clip(L, -500.0, 500.0)) / (1.0 + d), np.nan)
    elif abs(s - 2.0) < 1e-5:
        e = s - 2.0
        arg = 1.0 - (1.0 + e) * U
        valid = np.all(arg > 0.0, axis=1)
        la = np.log(np.where(arg > 0.0, arg, 1.0))
        xv = (e / (1.0 + e)) * la
        rat = 1.0 + xv / 2.0 + xv**2 / 6.0 + xv**3 / 24.0 + xv**4 / 120.0
        B_mat = np.where(valid[:, None], -la * rat / (1.0 + e), np.nan)
    else:
        arg = 1.0 + d * U
        valid = np.all(arg > 0.0, axis=1)
        L = ((2.0 - s) / d) * np.log1p(np.where(arg > 0.0, d * U, 0.0))
        valid &= np.all(L <= 500.0, axis=1)
        B_mat = np.where(valid[:, None], np.expm1(np.clip(L, -500.0, 500.0)) / (2.0 - s), np.nan)
    Bc = B_mat - np.mean(B_mat, axis=1, keepdims=True)
    denom = np.sum(Bc**2, axis=1)
    dot_by = Bc @ yc
    ok = valid & np.isfinite(denom) & (denom > 1e-30) & (dot_by > 0.0)
    vals = np.full(len(a_grid), 1e30)
    if np.any(ok):
        B_coef = dot_by[ok] / denom[ok]
        vals[ok] = np.maximum(0.0, yc_norm2 - dot_by[ok] * B_coef)
    bi = int(np.argmin(vals))
    res = minimize_scalar(
        lambda a: rss_a(a)[0],
        bounds=(a_grid[max(0, bi - 2)], a_grid[min(len(a_grid) - 1, bi + 2)]),
        method="bounded",
        options={"xatol": 1e-10},
    )
    rss, (phi0, B) = rss_a(res.x)
    return rss, phi0, B * res.x, B * res.x**2, float(res.x)


def profile_s(x, y, s_min=-5.0, s_max=2.5, n_grid=151):
    """Profile likelihood over shape invariant s in Psi_s with raw and Bartlett
    lag-1 autocorrelation-corrected 95% confidence intervals."""
    s_grid = np.linspace(s_min, s_max, n_grid)
    rss_arr = np.array([fit_psi_fixed_s(x, y, s)[0] for s in s_grid])
    bi = int(np.argmin(rss_arr))
    s_hat = float(s_grid[bi])
    rb, phi0, g0, c0, a0 = fit_psi_fixed_s(x, y, s_hat)
    N = len(x)
    dof = max(N - 4, 1)
    x_star = 0.5 * (x.min() + x.max())
    resid = y - (phi0 + (g0**2 / c0) * psi_s(a0 * (x - x_star), s_hat))
    dw = float(np.sum(np.diff(resid) ** 2) / max(np.sum(resid**2), 1e-30))
    rho1 = float(np.corrcoef(resid[:-1], resid[1:])[0, 1]) if N > 5 else 0.0
    rho1_pos = max(0.0, rho1)
    vif = (1.0 + rho1_pos) / max(1.0 - rho1_pos, 0.1)
    f_crit = float(f_dist.ppf(0.95, 1, dof))
    in_raw = s_grid[rss_arr <= rb * (1.0 + f_crit / dof)]
    in_nw = s_grid[rss_arr <= rb * (1.0 + vif * f_crit / dof)]
    return {
        "N": N,
        "s_hat": s_hat,
        "ci_raw": (float(in_raw.min()), float(in_raw.max())),
        "ci_nw": (float(in_nw.min()), float(in_nw.max())),
        "rss": rb,
        "rms": float(np.sqrt(rb / dof)),
        "dw": dw,
        "rho1": rho1,
        "vif": vif,
        "g0": g0,
        "c0": c0,
        "a0": a0,
        "s_grid": s_grid,
        "rss_arr": rss_arr,
    }


def d1(f, x, h=1e-4):
    hs = h * max(1.0, abs(x))
    return (-f(x + 2.0 * hs) + 8.0 * f(x + hs) - 8.0 * f(x - hs) + f(x - 2.0 * hs)) / (12.0 * hs)


def d2(f, x, h=1e-3):
    hs = h * max(1.0, abs(x))
    return (-f(x + 2.0 * hs) + 16.0 * f(x + hs) - 30.0 * f(x) + 16.0 * f(x - hs) - f(x - 2.0 * hs)) / (12.0 * hs**2)


def d3(f, x, h=1.5e-3):
    hs = h * max(1.0, abs(x))
    return (
        -f(x + 3.0 * hs)
        + 8.0 * f(x + 2.0 * hs)
        - 13.0 * f(x + hs)
        + 13.0 * f(x - hs)
        - 8.0 * f(x - 2.0 * hs)
        + f(x - 3.0 * hs)
    ) / (8.0 * hs**3)


# ============================================================================
# CHECK 1: Theorem 1 -- Affine-Invariant Shape Invariant S & Corrected Classification
# ============================================================================
def check_theorem_1():
    print("=" * 78)
    print("CHECK 1: THEOREM 1 -- SHAPE INVARIANT S[Phi], FAMILY Psi_s, & 4-REGIME CLASSIFICATION")
    print("=" * 78)
    max_ode_err = 0.0
    for s in [-2.0, -1.0, 0.0, 0.5, 1.0, 4.0 / 3.0, 1.5, 2.0, 2.5, 3.0]:
        u0 = 0.15 if s >= 2.0 else 0.25
        f = lambda u, sv=s: float(psi_s(u, sv))
        S_val = d1(f, u0) * d3(f, u0) / (d2(f, u0) ** 2)
        err = abs(S_val - s)
        max_ode_err = max(max_ode_err, err)
        g = lambda x, sv=s: 3.7 * float(psi_s(1.9 * x - 0.4, sv)) - 11.2
        x0 = (u0 + 0.4) / 1.9
        S_aff = d1(g, x0) * d3(g, x0) / (d2(g, x0) ** 2)
        assert abs(S_aff - s) < 1e-6, f"Affine invariance failed at s={s}"
    print(f"  Max |S[Psi_s] - s| over 10 regimes (s in [-2, 3]): {max_ode_err:.2e}")
    assert max_ode_err < 1e-6

    u = np.linspace(-0.2, 0.2, 13)
    assert np.max(np.abs(psi_s(u, 2.0) - (-np.log(1.0 - u)))) < 1e-12
    assert np.max(np.abs(psi_s(u, 1.5) - (2.0 * u / (2.0 - u)))) < 1e-12
    assert np.max(np.abs(psi_s(u, 4.0 / 3.0) - (1.5 * ((1.0 - u / 3.0) ** (-2) - 1.0)))) < 1e-12
    assert np.max(np.abs(psi_s(u, 1.0) - np.expm1(u))) < 1e-12
    assert np.max(np.abs(psi_s(u, 0.0) - (u + 0.5 * u**2))) < 1e-12
    assert np.max(np.abs(psi_s(u, 3.0) - (1.0 - np.sqrt(1.0 - 2.0 * u)))) < 1e-12
    dpsi_fd = (psi_s(u, 1.0 + 1e-6) - psi_s(u, 1.0 - 1e-6)) / 2e-6
    dpsi_an = np.exp(u) * (1.0 - u + 0.5 * u**2) - 1.0
    assert np.max(np.abs(dpsi_fd - dpsi_an)) < 1e-9

    # MYEGA exact identity
    C_my, K_my = 2.4, 1.3
    f_my = lambda x: 5.0 + K_my * x * np.exp(C_my * x)
    max_my_err = 0.0
    for x0 in [0.1, 0.5, 1.2, 2.5]:
        S_num = d1(f_my, x0) * d3(f_my, x0) / (d2(f_my, x0) ** 2)
        S_ex = 1.0 - 1.0 / (2.0 + C_my * x0) ** 2
        max_my_err = max(max_my_err, abs(S_num - S_ex))
        assert 0.75 < S_ex < 1.0
    print(f"  MYEGA exact identity S(x) = 1 - (2+Cx)^(-2) in (3/4, 1): max err = {max_my_err:.2e}")
    assert max_my_err < 1e-6

    # Subcase 1a (1 < S_0 <= S <= S_1 <= 2 near blow-up x_* => genuine divergence of tau_alpha)
    x0_true, x1 = 1.25, 0.7
    f_vft = lambda x: 10.0 / (x0_true - x)
    x_bound = x1 + d1(f_vft, x1) / ((1.5 - 1.0) * d2(f_vft, x1))
    assert abs(x_bound - x0_true) < 1e-7
    for x in [0.9, 1.1, 1.2, 1.24]:
        # S_1 = 2 gives lower bound Phi'(x) >= Phi'(x1) * (x_* - x1)/(x_* - x)
        assert d1(f_vft, x) >= d1(f_vft, x1) * ((x0_true - x1) / (x0_true - x)) - 1e-8

    # Subcase 1b (S > 2 near blow-up => integrable derivative cusp, finite Phi(x_*^-) and tau_alpha)
    # (i) Explicit counterexample Phi(x) = -sqrt(1 - x): S = 3 everywhere, Phi(1^-) = 0 (finite!)
    f_ce = lambda x: -np.sqrt(1.0 - x)
    max_ce_err = 0.0
    for x0 in [0.0, 0.3, 0.6, 0.9]:
        S_ce = d1(f_ce, x0, h=1e-5) * d3(f_ce, x0, h=1e-4) / (d2(f_ce, x0, h=1e-4) ** 2)
        max_ce_err = max(max_ce_err, abs(S_ce - 3.0))
    assert max_ce_err < 2e-3 and abs(f_ce(1.0 - 1e-12)) < 1e-5
    print(f"  Subcase 1b counterexample Phi(x)=-sqrt(1-x): S=3 everywhere (err={max_ce_err:.2e}), Phi'(1-)=+inf, yet Phi(1-)=0 (tau_alpha=1 < inf).")

    # (ii) Universal family Psi_s for s > 2 hits finite cusp 1/(s-2) at u_* = 1/(s-1)
    for sv in [2.5, 3.0, 4.0]:
        u_star = 1.0 / (sv - 1.0)
        lim_exact = 1.0 / (sv - 2.0)
        val_near = float(psi_s(u_star - 1e-10, sv))
        assert abs(val_near - lim_exact) < 2e-3
    print("  Subcase 1b Psi_s(u_*^-) = 1/(s-2) < inf verified for s = 2.5, 3.0, 4.0.")

    # (iii) Non-constant-S counterexample with inf S = 1.5 in (1, 2) yet S -> 3 near x_* = 1 (finite Phi!)
    # L(x) = (1 - x) * (2 - 0.75 * (1 - x)), so S(x) = 1 - L'(x) = 3 - 1.5*(1 - x) in [1.5, 3.0).
    # Integrating (ln Phi')' = 1/L(x) = 0.5/(1-x) + (3/8)/(2 - 0.75*(1-x)) yields:
    #   Phi'(x) / Phi'(0) = sqrt((2 - 0.75*(1-x)) / (1.25*(1-x))),
    # with exact closed-form integral Delta Phi / Phi'(0) = 1 + (8/sqrt(15))*arcsin(sqrt(3/8)) = 2.361344...
    phi_p_nc = lambda x: np.sqrt((2.0 - 0.75 * (1.0 - x)) / (1.25 * (1.0 - x)))
    max_nc_S_err = 0.0
    max_nc_L_err = 0.0
    for x0 in [0.05, 0.2, 0.5, 0.8, 0.95]:
        fp = phi_p_nc(x0)
        fpp = d1(phi_p_nc, x0, h=1e-5)
        fppp = d2(phi_p_nc, x0, h=1e-4)
        max_nc_S_err = max(max_nc_S_err, abs(fp * fppp / (fpp**2) - (3.0 - 1.5 * (1.0 - x0))))
        max_nc_L_err = max(max_nc_L_err, abs(fp / fpp - (1.0 - x0) * (2.0 - 0.75 * (1.0 - x0))))
    delta_phi_nc, _ = quad(phi_p_nc, 0.0, 1.0)
    delta_phi_nc_exact = 1.0 + (8.0 / np.sqrt(15.0)) * np.arcsin(np.sqrt(3.0 / 8.0))
    assert max_nc_S_err < 1e-6 and max_nc_L_err < 1e-8
    assert np.isfinite(delta_phi_nc) and abs(delta_phi_nc - delta_phi_nc_exact) < 1e-10
    print(
        f"  Subcase 1b non-constant-S (inf S=1.5, S(1-)=3; S err={max_nc_S_err:.1e}): "
        f"Delta Phi = {delta_phi_nc:.6f} < inf (tau(1-)/tau(0) = {np.exp(delta_phi_nc):.4f} < inf)."
    )

    # Case 2 (S <= 1 => entireness upper bound)
    fp1, fpp1 = d1(f_my, 0.5), d2(f_my, 0.5)
    for x in [0.6, 1.0, 2.0, 3.0]:
        assert d1(f_my, x) <= fp1 * np.exp((fpp1 / fp1) * (x - 0.5)) + 1e-10
    # Case 3 (Arrhenius plateau crossover => S(x) -> -inf)
    f_arr_cross = lambda x: 10.0 * x + 8.0 * np.exp(-0.5 * x)
    for x0 in [1.0, 3.0, 6.0]:
        S_ac = d1(f_arr_cross, x0) * d3(f_arr_cross, x0) / (d2(f_arr_cross, x0) ** 2)
        assert abs(S_ac - (1.0 - 2.5 * np.exp(0.5 * x0))) < 1e-4 and S_ac < 0.0
    print("  Cases 1a (1<S<=2 divergence), 1b (S>2 finite cusp), 2 (S<=1 entireness), 3 (S<=0, Arrhenius crossover): VERIFIED.")


# ============================================================================
# CHECK 2: Theorem 2 (Bare-Arrhenius Inflation) & Theorem 3 (Coord Transform)
# ============================================================================
def check_theorems_2_and_3(data):
    print("\n" + "=" * 78)
    print("CHECK 2: THEOREM 2 (BARE-ARRHENIUS INFLATION) & THEOREM 3 (COORDINATE LAW)")
    print("=" * 78)
    E_inf, A, C = 12.0, 0.08, 3.2
    f_dea = lambda x: -14.0 + E_inf * x + A * np.exp(C * x)
    errs, s_vals = [], []
    for x0 in [0.8, 1.0, 1.2, 1.5]:
        S_num = d1(f_dea, x0) * d3(f_dea, x0) / (d2(f_dea, x0) ** 2)
        S_ex = 1.0 + E_inf / (A * C * np.exp(C * x0))
        errs.append(abs(S_num - S_ex))
        s_vals.append((x0, S_ex))
    print(f"  Theorem 2 DExp+Arr (entire!): S(x) = {[(x, round(float(sv), 3)) for x, sv in s_vals]}, max err={max(errs):.2e}")
    assert max(errs) < 1e-6
    assert s_vals[0][1] > 1.5 and s_vals[-1][1] < s_vals[0][1]

    z_mob = lambda x: -1.0 / x
    S_mob = d1(z_mob, -1.0) * d3(z_mob, -1.0) / (d2(z_mob, -1.0) ** 2)
    assert abs(S_mob - 1.5) < 1e-7
    for alpha in [0.1, 0.5, 2.0, 10.0]:
        S_out = (1.5 + 3.0 * alpha + 1.5 * alpha**2) / (1.0 + alpha) ** 2
        assert abs(S_out - 1.5) < 1e-14
    print(f"  Theorem 3a Thermal Mobius map (-T <-> 1/T): S_map = {S_mob:.6f} (exact 3/2; VFT unique fixed point).")

    Z_cs = lambda p: (1.0 + p + p**2 - p**3) / (1.0 - p) ** 3
    p0 = 0.585
    z0 = Z_cs(p0)
    zp, zpp, zppp = d1(Z_cs, p0), d2(Z_cs, p0), d3(Z_cs, p0)
    S_eos = zp * zppp / (zpp**2)
    print(f"  Theorem 3b Hard-sphere Z_CS(phi=0.585): S_EOS = {S_eos:.4f} > 1.")
    assert abs(S_eos - 1.2275) < 1e-3

    for name, F in [
        ("Parabolic-in-Z (S_Z=0)", lambda z: 0.02 * (z - 12.0) ** 2),
        ("DExp-in-Z (S_Z=1)", lambda z: np.exp(0.15 * z)),
        ("VFT-in-Z (S_Z=1.5)", lambda z: 20.0 / (45.0 - z)),
    ]:
        Phi = lambda p, F=F: F(Z_cs(p))
        S_phi_num = d1(Phi, p0) * d3(Phi, p0, h=6e-4) / (d2(Phi, p0) ** 2)
        fp, fpp, fppp = d1(F, z0), d2(F, z0), d3(F, z0)
        S_Z = fp * fppp / (fpp**2)
        alpha = (fp / fpp) * (zpp / (zp**2))
        assert 1.0 + alpha > 0.0
        S_phi_thm = (S_Z + 3.0 * alpha + S_eos * alpha**2) / (1.0 + alpha) ** 2
        assert abs(S_phi_num - S_phi_thm) < 1e-5
        print(f"    {name:24s}: S_Z={S_Z:.3f}, alpha={alpha:.3f} -> S_phi={S_phi_thm:.4f} (err={abs(S_phi_num-S_phi_thm):.1e})")

    T_tab = np.array(data["simon2026_table1"]["T"])
    rho_tab = np.array(data["simon2026_table1"]["rho"])
    beta_tab = 1.0 / T_tab
    mask = beta_tab >= 0.53
    X_tab = beta_tab * ((rho_tab / 1.20) ** 7.5)
    b_star = 0.78
    pX = np.polyfit(beta_tab[mask] - b_star, X_tab[mask], 3)
    X_star = float(pX[3])
    Xp, Xpp, Xppp = float(pX[2]), float(2.0 * pX[1]), float(6.0 * pX[0])
    S_map_th = Xp * Xppp / (Xpp**2)
    s5_fs = data["simon2026_fig5"]["md_fsqt"]
    b5_arr, y5_arr = np.array(s5_fs[0]), np.log(np.array(s5_fs[1]))
    pF = np.polyfit(b5_arr[b5_arr >= 0.53] - X_star, y5_arr[b5_arr >= 0.53], 2)
    alpha_th = float((pF[1] / (2.0 * pF[0])) * (Xpp / (Xp**2)))
    S_npt_from_neg = (-0.85 + 3.0 * alpha_th + S_map_th * alpha_th**2) / (1.0 + alpha_th) ** 2
    print(f"  Theorem 3c Simon 2026 Table I (NPT P=30, gamma=7.5): alpha_th={alpha_th:+.3f}, S_map={S_map_th:+.3f} (S_NVT=-0.85 -> S_NPT={S_npt_from_neg:+.2f}, shift={S_npt_from_neg+0.85:+.2f}).")
    assert alpha_th > 0.05 and S_npt_from_neg > -0.60


# ============================================================================
# CHECK 3: Theorem 4 -- Small-Curvature Asymptotic & Exact Finite-Curvature CRLB
# ============================================================================
def exact_nl_C(s, eps, t_pts, w_pts):
    """Exact finite-curvature nonlinear Fisher constant C_exact = SE_exact * sqrt(N) * dPhi * eps^2 / sigma."""
    def fm(p0, gv, cv, sv):
        return p0 + (gv**2 / cv) * psi_s((cv / gv) * t_pts, sv)

    y_end = (1.0 / eps) * psi_s(np.array([-eps, eps]), s)
    dphi = float(y_end[1] - y_end[0])
    dh = 1e-6
    J = np.column_stack([
        np.ones_like(t_pts),
        (fm(0.0, 1.0 + dh, eps, s) - fm(0.0, 1.0 - dh, eps, s)) / (2.0 * dh),
        (fm(0.0, 1.0, eps + dh, s) - fm(0.0, 1.0, eps - dh, s)) / (2.0 * dh),
        (fm(0.0, 1.0, eps, s + dh) - fm(0.0, 1.0, eps, s - dh)) / (2.0 * dh),
    ])
    I = J.T @ (w_pts[:, None] * J)
    se_ex = float(np.sqrt(np.linalg.inv(I)[3, 3]))
    return se_ex * dphi * eps**2


def opt_4pt_nl_C(s, eps):
    """Numerically optimize 4-point design (-1, t1, t2, 1) and weights for exact nonlinear Fisher SE(s),
    starting from exact Chebyshev-Lobatto (-1, -0.5, 0.5, 1) with weights (1/6, 1/3, 1/3, 1/6)."""
    c_cl = exact_nl_C(s, eps, np.array([-1.0, -0.5, 0.5, 1.0]), np.array([1.0 / 6.0, 1.0 / 3.0, 1.0 / 3.0, 1.0 / 6.0]))

    def obj(params):
        u1, u2, l0, l1, l2 = params
        s1 = 1.0 / (1.0 + np.exp(-np.clip(u1, -20.0, 20.0)))
        s2 = 1.0 / (1.0 + np.exp(-np.clip(u2, -20.0, 20.0)))
        t1 = -1.0 + 2.0 * s1 * s2
        t2 = -1.0 + 2.0 * s1
        if t2 - t1 < 1e-3 or 1.0 - t2 < 1e-3 or t1 + 1.0 < 1e-3:
            return 1e9
        ew = np.exp(np.clip(np.array([l0, l1, l2, 0.0]), -20.0, 20.0))
        w = ew / ew.sum()
        try:
            return exact_nl_C(s, eps, np.array([-1.0, t1, t2, 1.0]), w)
        except np.linalg.LinAlgError:
            return 1e9

    init_cl = [np.log(3.0), -np.log(2.0), 0.0, np.log(2.0), np.log(2.0)]
    r1 = minimize(obj, init_cl, method="Powell", options={"xtol": 1e-7, "ftol": 1e-7, "maxiter": 2000})
    r2 = minimize(obj, r1.x, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7, "maxiter": 2000})
    return min(c_cl, float(r1.fun), float(r2.fun))


def check_theorem_4(data):
    print("\n" + "=" * 78)
    print("CHECK 3: THEOREM 4 -- SMALL-CURVATURE ASYMPTOTIC & EXACT FINITE-CURVATURE CRLB")
    print("=" * 78)
    t_opt = np.array([-1.0, -0.5, 0.5, 1.0])
    w_opt = np.array([1.0 / 6.0, 1.0 / 3.0, 1.0 / 3.0, 1.0 / 6.0])
    X_opt = np.column_stack([np.ones(4), t_opt, 0.5 * t_opt**2, (t_opt**3) / 6.0])
    C_opt = 2.0 * np.sqrt(np.linalg.inv(X_opt.T @ (w_opt[:, None] * X_opt))[3, 3])
    t_gl, w_gl = np.polynomial.legendre.leggauss(16)
    w_gl = w_gl / 2.0
    X_gl = np.column_stack([np.ones_like(t_gl), t_gl, 0.5 * t_gl**2, (t_gl**3) / 6.0])
    C_unif = 2.0 * np.sqrt(np.linalg.inv(X_gl.T @ (w_gl[:, None] * X_gl))[3, 3])
    t_u = np.linspace(-1.0, 1.0, 401)
    w_u = np.ones(401)
    w_u[1:-1:2] = 4.0
    w_u[2:-2:2] = 2.0
    w_u /= w_u.sum()
    print(f"  Small-curvature (eps->0) leading-order constants: C_opt = {C_opt:.6f} (exact 48), C_unif = {C_unif:.6f} (exact 30*sqrt(7)={30*np.sqrt(7):.6f})")
    assert abs(C_opt - 48.0) < 1e-10
    assert abs(C_unif - 30.0 * np.sqrt(7.0)) < 1e-8

    print("  Exact finite-eps nonlinear Fisher constant C_exact (uniform design; compare C_unif=79.37, C_opt=48.0):")
    print(f"    {'s':>5s} | {'eps=0.10':>15s} {'eps=0.40':>15s} {'eps=0.70':>15s} {'eps=0.85':>15s}")
    c_u_s2_85 = None
    for s in [-1.0, 0.0, 0.5, 1.0, 4.0 / 3.0, 1.5, 2.0]:
        row = f"    {s:5.2f} |"
        for eps in [0.10, 0.40, 0.70, 0.85]:
            if (s > 1.0 and (s - 1.0) * eps >= 0.96) or (s < 1.0 and (1.0 - s) * eps >= 0.96):
                row += f" {'N/A':>15s}"
                continue
            C_ex = exact_nl_C(s, eps, t_u, w_u)
            rat = C_ex / (30.0 * np.sqrt(7.0))
            row += f" {C_ex:6.2f} ({rat:6.4f})"
            if 0.0 <= s <= 1.5 and eps <= 0.70:
                assert 0.92 <= rat <= 1.08
            if s == 2.0 and eps == 0.85:
                c_u_s2_85 = C_ex
        print(row)
    assert c_u_s2_85 < 42.0  # Even uniform design falls strictly below small-eps C_opt=48 at s=2, eps=0.85!

    print("  Exact finite-eps nonlinear Fisher constant C_exact for Chebyshev-Lobatto [and adapted 4-pt optimal] designs:")
    print(f"    {'s':>5s} | {'eps=0.10':>17s} {'eps=0.40':>17s} {'eps=0.70':>17s} {'eps=0.85':>17s}")
    c_opt_s2_70 = None
    c_cl_s0_70 = None
    for s in [0.0, 1.0, 4.0 / 3.0, 1.5, 2.0]:
        row = f"    {s:5.2f} |"
        for eps in [0.10, 0.40, 0.70, 0.85]:
            c_cl = exact_nl_C(s, eps, t_opt, w_opt)
            c_nl = opt_4pt_nl_C(s, eps)
            assert c_nl <= c_cl + 1e-10, f"opt 4-pt ({c_nl}) > CL ({c_cl}) at s={s}, eps={eps}"
            row += f" {c_cl:6.2f} [{c_nl:6.2f}]  "
            if s == 2.0 and eps == 0.70:
                c_opt_s2_70 = c_nl
            if s == 0.0 and eps == 0.70:
                c_cl_s0_70 = c_cl
        print(row)
    # Explicitly verify nonlinear model falls strictly below small-curvature limit 48 at finite eps!
    assert c_opt_s2_70 < 33.0 and c_cl_s0_70 < 45.0
    print(f"  Confirmed finite-eps sub-48 behavior: uniform s=2,eps=0.85 -> {c_u_s2_85:.2f}; opt 4-pt s=2,eps=0.70 -> {c_opt_s2_70:.2f}; CL s=0,eps=0.70 -> {c_cl_s0_70:.2f} (< 48).")

    print("  Exact continuous nonlinear L2 & L_inf minimax (VFT reference, log10(tau_g/tau_inf)=16):")
    print(f"    {'m':>3s} {'D10':>3s} {'eps':>5s} | {'VFT-MYEGA L2(Linf) [P3]':>26s} | {'VFT-Par L2(Linf) [P3]':>26s} | {'MYEGA-Par L2':>12s}")
    x_n = 201
    w_m = np.ones(x_n)
    w_m[1:-1:2] = 4.0
    w_m[2:-2:2] = 2.0
    w_m /= w_m.sum()
    W_m = np.diag(w_m)
    vft_myega_m80_6 = None
    for m in [40, 60, 80, 110]:
        for dec in [6, 10, 14]:
            f_vft = 1.0 - 16.0 / m
            y_min = 16.0 - dec
            x_min = y_min / (16.0 * (1.0 - f_vft) + f_vft * y_min)
            x = np.linspace(x_min, 1.0, x_n)
            y_vft = 16.0 * (1.0 - f_vft) * x / (1.0 - f_vft * x)
            x_star = 0.5 * (x_min + 1.0)
            h = 0.5 * (1.0 - x_min)
            eps = h * 2.0 * f_vft / (1.0 - f_vft * x_star)

            X2 = np.column_stack([np.ones_like(x), x, x**2])
            c_p = np.linalg.solve(X2.T @ W_m @ X2, X2.T @ W_m @ y_vft)
            r_vp_l2 = float(np.sqrt(np.sum(w_m * (y_vft - X2 @ c_p) ** 2)))
            lp_vp = linprog(
                [0, 0, 0, 1],
                A_ub=np.vstack([np.column_stack([X2, -np.ones(x_n)]), np.column_stack([-X2, -np.ones(x_n)])]),
                b_ub=np.concatenate([y_vft, -y_vft]),
                bounds=[(None, None)] * 3 + [(0, None)],
                method="highs",
            )
            r_vp_inf = float(lp_vp.fun)

            ym_w = float(np.sum(w_m * y_vft))
            yc_w = y_vft - ym_w

            def l2_my(C):
                b = x * np.exp(C * (x - 1.0))
                bm = float(np.sum(w_m * b))
                bc = b - bm
                K = float(np.sum(w_m * bc * yc_w)) / float(np.sum(w_m * bc * bc))
                if K <= 0.0:
                    return 1e9
                return float(np.sqrt(np.sum(w_m * (yc_w - K * bc) ** 2)))

            res_m = minimize_scalar(l2_my, bounds=(0.01, 40.0), method="bounded")
            r_vm_l2 = float(res_m.fun)
            C_my = float(res_m.x)
            S_my = 1.0 - 1.0 / (2.0 + C_my * x_star) ** 2

            def linf_my(C):
                b = x * np.exp(C * (x - 1.0))
                Xm = np.column_stack([np.ones_like(x), b])
                lp = linprog(
                    [0, 0, 1],
                    A_ub=np.vstack([np.column_stack([Xm, -np.ones(x_n)]), np.column_stack([-Xm, -np.ones(x_n)])]),
                    b_ub=np.concatenate([y_vft, -y_vft]),
                    bounds=[(None, None), (0, None), (0, None)],
                    method="highs",
                )
                return float(lp.fun) if lp.success else 1e9

            r_vm_inf = float(minimize_scalar(linf_my, bounds=(max(0.01, C_my * 0.6), C_my * 1.6), method="bounded").fun)

            b_m = x * np.exp(C_my * (x - 1.0))
            bm = float(np.sum(w_m * b_m))
            K_m = float(np.sum(w_m * (b_m - bm) * yc_w)) / float(np.sum(w_m * (b_m - bm) ** 2))
            y_my = ym_w + K_m * (b_m - bm)
            c_mp = np.linalg.solve(X2.T @ W_m @ X2, X2.T @ W_m @ y_my)
            r_mp_l2 = float(np.sqrt(np.sum(w_m * (y_my - X2 @ c_mp) ** 2)))

            p3_vm = (1.5 - S_my) * dec * eps**2 / (30.0 * np.sqrt(7.0))
            p3_vp = 1.5 * dec * eps**2 / (30.0 * np.sqrt(7.0))
            p3_vm_inf = (1.5 - S_my) * dec * eps**2 / 48.0
            p3_vp_inf = 1.5 * dec * eps**2 / 48.0
            assert 0.99 <= r_vm_l2 / p3_vm <= 1.12
            assert 0.99 <= r_vp_l2 / p3_vp <= 1.10
            if dec <= 10:
                assert abs(r_vm_l2 - p3_vm) / r_vm_l2 < 0.04 and abs(r_vp_l2 - p3_vp) / r_vp_l2 < 0.04
                assert abs(r_vm_inf - p3_vm_inf) / r_vm_inf < 0.07 and abs(r_vp_inf - p3_vp_inf) / r_vp_inf < 0.07
            else:
                assert abs(r_vm_l2 - p3_vm) / r_vm_l2 < 0.10 and abs(r_vp_l2 - p3_vp) / r_vp_l2 < 0.10
                assert abs(r_vm_inf - p3_vm_inf) / r_vm_inf < 0.20 and abs(r_vp_inf - p3_vp_inf) / r_vp_inf < 0.20
            if m == 80 and dec == 6:
                vft_myega_m80_6 = r_vm_l2
            print(
                f"    {m:3d} {dec:3d} {eps:5.3f} | {r_vm_l2:6.4f} ({r_vm_inf:6.4f}) [{p3_vm:6.4f}] "
                f"| {r_vp_l2:6.4f} ({r_vp_inf:6.4f}) [{p3_vp:6.4f}] | {r_mp_l2:8.4f}"
            )

    z_sum = float(norm.ppf(0.975) + norm.ppf(0.80))
    sig_req_N20 = np.sqrt(20.0) * vft_myega_m80_6 / z_sum
    N_req_sig05 = (z_sum * 0.05 / vft_myega_m80_6) ** 2
    print(f"  Neyman-Pearson (m=80, 6 dec, VFT vs MYEGA, 95% conf / 80% power): sigma_10 <= {sig_req_N20:.5f} dec at N=20; N >= {N_req_sig05:.0f} at sigma_10=0.05 dec.")
    assert abs(vft_myega_m80_6 - 0.00492) < 1e-4

    # Brambilla DLS inset exact nonlinear EIV Fisher SE (at both s=4/3 and s_hat=0.60)
    phi_d = np.array(data["brambilla2009"]["dls_inset"][0])
    lg_d = np.array(data["brambilla2009"]["dls_inset"][1])
    x_star = 0.5 * (phi_d.min() + phi_d.max())
    dx = phi_d - x_star
    for s_eval, slbl in [(4.0 / 3.0, "s=4/3 (delta=2)"), (0.60, "s_hat=0.60")]:
        _, p0_b, g_b, c_b, a_b = fit_psi_fixed_s(phi_d, lg_d * LN10, s_eval)
        y_fit_p = (g_b / LN10) * np.power(1.0 + (1.0 - s_eval) * a_b * dx, 1.0 / (1.0 - s_eval))
        if s_eval > 1.0:
            print(f"  Brambilla DLS inset EIV slopes at {slbl}: min={y_fit_p.min():.1f}, median={np.median(y_fit_p):.1f}, max={y_fit_p.max():.1f} dec/phi")
        dh = 1e-6

        def fm_b(p0, gv, cv, sv):
            return p0 + (gv**2 / cv) * psi_s((cv / gv) * dx, sv)

        J_b = np.column_stack([
            np.ones_like(dx),
            (fm_b(p0_b, g_b + dh, c_b, s_eval) - fm_b(p0_b, g_b - dh, c_b, s_eval)) / (2.0 * dh),
            (fm_b(p0_b, g_b, c_b + dh, s_eval) - fm_b(p0_b, g_b, c_b - dh, s_eval)) / (2.0 * dh),
            (fm_b(p0_b, g_b, c_b, s_eval + dh) - fm_b(p0_b, g_b, c_b, s_eval - dh)) / (2.0 * dh),
        ])
        se_eiv = {}
        for sig_phi in [0.0, 0.0005, 0.001, 0.002]:
            var_i = (0.05 * LN10) ** 2 + (y_fit_p * LN10 * sig_phi) ** 2
            se_s = float(np.sqrt(np.linalg.inv(J_b.T @ (J_b / var_i[:, None]))[3, 3]))
            rms_eff = float(np.sqrt(np.mean(var_i)) / LN10)
            se_eiv[sig_phi] = se_s
            print(f"    [{slbl}] sigma_phi={sig_phi:.4f} (sigma_y=0.05 dec): RMS_eff={rms_eff:.4f} dec -> SE(s)={se_s:.3f} (SNR d=1 vs d=2: {(1/6)/se_s:.2f})")
        if s_eval > 1.0:
            assert se_eiv[0.002] > 0.55 and se_eiv[0.0] < 0.14
        else:
            assert se_eiv[0.002] > 0.35


# ============================================================================
# CHECK 4: Empirical Audit I -- Hecksher, Nielsen, Olsen, Dyre (Nat. Phys. 2008)
# ============================================================================
def fit_fair_4param_hecksher(T, freq):
    x = 1000.0 / T
    y = -np.log10(2.0 * np.pi * freq)
    o = np.argsort(x)
    x, y, T = x[o], y[o], T[o]
    N = len(x)
    xm = float(x.mean())

    def clip_init(p0, lb, ub):
        return np.clip(p0, np.array(lb) + 1e-9, np.array(ub) - 1e-9)

    def r_vfta(p):
        return p[0] + p[1] * (x - xm) + p[2] / (T - p[3]) - y

    lb, ub = [-200.0, 0.0, 1e-6, 0.0], [200.0, 1e5, 1e8, float(T.min()) - 1e-3]
    best = None
    for f0 in [0.3, 0.6, 0.8, 0.92]:
        T0_i = f0 * float(T.min())
        X = np.column_stack([np.ones(N), x - xm, 1.0 / (T - T0_i)])
        c, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        sol = least_squares(r_vfta, clip_init([c[0], max(c[1], 0.01), max(c[2], 1.0), T0_i], lb, ub), bounds=(lb, ub))
        if best is None or sol.cost < best.cost:
            best = sol
    rss_vfta = 2.0 * best.cost

    def r_dea(p):
        z = p[3] * (x - xm)
        if np.any(z > 500.0):
            return np.full(N, 1e6)
        return p[0] + p[1] * (x - xm) + p[2] * np.exp(z) - y

    lb, ub = [-200.0, 0.0, 1e-10, 1e-5], [200.0, 1e5, 1e10, 80.0]
    best = None
    for C_i in [0.3, 1.0, 2.5, 5.0, 10.0]:
        sol = least_squares(r_dea, clip_init([float(y.mean()), 1.0, 1.0, C_i], lb, ub), bounds=(lb, ub))
        if best is None or sol.cost < best.cost:
            best = sol
    rss_dea = 2.0 * best.cost

    def r_cg(p):
        d = (T - p[2]) + np.sqrt((T - p[2]) ** 2 + 4.0 * p[3] * T)
        return p[0] + 2.0 * p[1] / d - y

    lb, ub = [-200.0, 1e-4, 1.0, 1e-6], [200.0, 1e7, 2.0 * float(T.max()), 1e5]
    best = None
    for f0 in [0.75, 0.90, 1.00, 1.10]:
        for C_i in [0.5, 5.0, 30.0]:
            T0_i = f0 * float(T.min())
            d = (T - T0_i) + np.sqrt((T - T0_i) ** 2 + 4.0 * C_i * T)
            c = np.polyfit(2.0 / d, y, 1)
            if c[0] <= 0:
                continue
            sol = least_squares(r_cg, clip_init([c[1], c[0], T0_i, C_i], lb, ub), bounds=(lb, ub))
            if best is None or sol.cost < best.cost:
                best = sol
    rss_cg = 2.0 * best.cost

    prof = profile_s(x, y * LN10, s_min=-5.0, s_max=2.5, n_grid=151)
    s_grid, rss_ln = prof["s_grid"], prof["rss_arr"]
    rss_psi_sing = float(np.min(rss_ln[s_grid > 1.01])) / (LN10**2)
    rss_psi_ent = float(np.min(rss_ln[s_grid <= 1.001])) / (LN10**2)
    best_sing = min(rss_vfta, rss_psi_sing)
    best_nonsing = min(rss_dea, rss_cg, rss_psi_ent)

    h = 0.5 * (x.max() - x.min())
    eps_hat = prof["a0"] * h
    delta10 = float(y.max() - y.min())
    rms10 = prof["rms"] / LN10
    se_crlb = (30.0 * np.sqrt(7.0) * rms10) / max(np.sqrt(N) * delta10 * (eps_hat**2), 1e-12)
    ci_pred = 2.0 * float(np.sqrt(f_dist.ppf(0.95, 1, max(N - 4, 1)))) * se_crlb
    ci_emp = prof["ci_raw"][1] - prof["ci_raw"][0]

    dof = max(N - 4, 1)
    return {
        "N": N,
        "s_hat": prof["s_hat"],
        "ci_raw": prof["ci_raw"],
        "ci_nw": prof["ci_nw"],
        "rho1": prof["rho1"],
        "rms_vfta": float(np.sqrt(rss_vfta / dof)),
        "rms_dea": float(np.sqrt(rss_dea / dof)),
        "rms_cg": float(np.sqrt(rss_cg / dof)),
        "rms_sing4": float(np.sqrt(best_sing / dof)),
        "rms_nsing4": float(np.sqrt(best_nonsing / dof)),
        "ratio": float(np.sqrt(best_nonsing / max(best_sing, 1e-30))),
        "ci_emp": ci_emp,
        "ci_pred": ci_pred,
    }


def check_hecksher_2008(data):
    print("\n" + "=" * 78)
    print("CHECK 4: HECKSHER-DYRE (2008) 42 MOLECULAR LIQUIDS AUDIT (609 POINTS)")
    print("=" * 78)
    hdata = data["hecksher2008"]
    assert len(hdata) == 42
    total_pts = sum(len(v[0]) for v in hdata.values())
    assert total_pts == 609
    short_liqs = [k for k, v in hdata.items() if len(v[0]) < 6]
    assert short_liqs == ["FAN"] and len(hdata["FAN"][0]) == 5
    print("  Loaded all 42 liquids (609 pts); 41 with N>=6 (604 pts), excluded FAN (N=5).")

    res_map = {}
    for name in sorted(hdata.keys()):
        T = np.array(hdata[name][0], dtype=float)
        freq = np.array(hdata[name][1], dtype=float)
        if len(T) < 6:
            continue
        res_map[name] = fit_fair_4param_hecksher(T, freq)

    ns_le_s = [k for k, r in res_map.items() if r["ratio"] <= 1.0001]
    ns_big = [k for k, r in res_map.items() if r["ratio"] < 0.85]
    s_big = [k for k, r in res_map.items() if r["ratio"] > 1.15]
    nw_lt1 = [k for k, r in res_map.items() if r["ci_nw"][1] < 1.0]
    nw_lt0 = [k for k, r in res_map.items() if r["ci_nw"][1] < 0.0]
    nw_gt1 = [k for k, r in res_map.items() if r["ci_nw"][0] > 1.0]

    interior = [r for r in res_map.values() if r["ci_raw"][0] > -4.95 and r["ci_raw"][1] < 2.45]
    rho_sp, p_sp = spearmanr([r["ci_pred"] for r in interior], [r["ci_emp"] for r in interior])
    med_rat = float(np.median([r["ci_emp"] / r["ci_pred"] for r in interior]))

    print(f"  Leading-order CRLB validation on {len(interior)} interior-CI liquids: Spearman r = {rho_sp:.3f} (p={p_sp:.1e}), median CI_emp/CI_CRLB = {med_rat:.2f}")
    print("  Fair 4p singular vs non-singular (41 liquids):")
    print(f"    Non-singular 4p <= Singular 4p RMS         : {len(ns_le_s)}/41")
    print(f"    Non-singular beats Singular by >15% RMS    : {len(ns_big)}/41")
    print(f"    Singular beats Non-singular by >15% RMS    : {len(s_big)}/41 -> {s_big}")
    for k in s_big:
        r = res_map[k]
        print(f"      {k}: best_S4(Psi_s>1)={r['rms_sing4']:.5f} (VFT+Arr={r['rms_vfta']:.5f}) vs DExp+Arr={r['rms_dea']:.5f} dec (NS/S={r['ratio']:.3f})")
    print("  Autocorrelation-corrected (Bartlett VIF) 95% CIs:")
    print(f"    Strictly s < 1.0 (reject all finite-T s>1) : {len(nw_lt1)}/41 -> {nw_lt1}")
    print(f"    Strictly s < 0.0 (concave barrier)         : {len(nw_lt0)}/41 -> {nw_lt0}")
    print(f"    Strictly s > 1.0                           : {len(nw_gt1)}/41 -> {nw_gt1}")

    print("  Representative well-constrained liquids (spanning s < 0, s ~ 0, 0 < s < 1, s > 1):")
    for k in ["PDE", "DC704", "AFEH", "PT", "dIBP", "ER", "KDE", "MTHF", "TCP", "SB", "PPG", "Gly", "Xyl"]:
        r = res_map[k]
        print(
            f"    {k:6s} N={r['N']:2d} s={r['s_hat']:5.2f} rho1={r['rho1']:+5.2f} "
            f"CI_NW=[{r['ci_nw'][0]:5.2f},{r['ci_nw'][1]:5.2f}] | "
            f"VFT+A={r['rms_vfta']:.4f} DExp+A={r['rms_dea']:.4f} CG={r['rms_cg']:.4f} NS/S={r['ratio']:.3f}"
        )

    print("  Deep-frequency (nu <= 1e3 Hz) downward drift of s_hat:")
    drift_ok = 0
    for k in ["PPG", "TPG", "SB", "dBAF", "PHIQ", "KDE", "ER"]:
        T = np.array(hdata[k][0], dtype=float)
        freq = np.array(hdata[k][1], dtype=float)
        m = freq <= 1e3
        x_d = 1000.0 / T[m]
        y_d = -np.log10(2.0 * np.pi * freq[m]) * LN10
        o = np.argsort(x_d)
        pd = profile_s(x_d[o], y_d[o], s_min=-5.0, s_max=2.5, n_grid=151)
        s_full = res_map[k]["s_hat"]
        print(f"    {k:5s}: full s={s_full:+5.2f} -> nu<=1e3 Hz (N={m.sum():2d}) s={pd['s_hat']:+5.2f} [{pd['ci_raw'][0]:+5.2f},{pd['ci_raw'][1]:+5.2f}]")
        if pd["s_hat"] < s_full:
            drift_ok += 1

    assert len(ns_le_s) >= 29 and len(ns_big) >= 20
    assert s_big == ["Gly", "Xyl"]
    assert res_map["Gly"]["rms_dea"] < 0.004 and res_map["Xyl"]["rms_dea"] < 0.004
    assert len(nw_lt1) >= 12 and set(["PDE", "DC704", "AFEH", "PT"]).issubset(set(nw_lt0))
    assert rho_sp > 0.90 and drift_ok == 7


# ============================================================================
# CHECK 5: Empirical Audit II -- Scalliet et al. (2022) & Simon et al. (2026)
# ============================================================================
def check_simulations_2022_2026(data):
    print("\n" + "=" * 78)
    print("CHECK 5: SCALLIET ET AL. (PRX 2022) & SIMON ET AL. (PRX 2026) SIMULATIONS")
    print("=" * 78)
    sc = data["scalliet2022"]
    x3_md, lg3_md = np.array(sc["3d_md"][0]), np.array(sc["3d_md"][1])
    x3_tts, lg3_tts = np.array(sc["3d_tts"][0]), np.array(sc["3d_tts"][1])
    x3_all, lg3_all = np.concatenate([x3_md, x3_tts]), np.concatenate([lg3_md, lg3_tts])
    x2_md, lg2_md = np.array(sc["2d_md"][0]), np.array(sc["2d_md"][1])
    x2_tts, lg2_tts = np.array(sc["2d_tts"][0]), np.array(sc["2d_tts"][1])
    x2_all, lg2_all = np.concatenate([x2_md, x2_tts]), np.concatenate([lg2_md, lg2_tts])

    EA_3d = float(np.polyfit(x3_tts, lg3_tts, 1)[0] * LN10)
    EA_2d = float(np.polyfit(x2_tts, lg2_tts, 1)[0] * LN10)
    print(f"  Scalliet 2022 TTS Arrhenius slopes: 3D E_A={EA_3d:.2f} (paper: 2.67), 2D E_A={EA_2d:.2f} (paper: 2.97)")
    assert abs(EA_3d - 2.67) < 0.15 and abs(EA_2d - 2.97) < 0.05

    sc_cases = [
        ("3D sub-onset 1/T>=8 (MD+TTS)", x3_all[x3_all >= 8.0], lg3_all[x3_all >= 8.0]),
        ("3D MD-only 1/T>=8 (no TTS!)", x3_md[x3_md >= 8.0], lg3_md[x3_md >= 8.0]),
        ("3D sub-MCT 1/T>=10.5 (MD+TTS)", x3_all[x3_all >= 10.5], lg3_all[x3_all >= 10.5]),
        ("3D sub-MCT 1/T>=10.5 (MD-only)", x3_md[x3_md >= 10.5], lg3_md[x3_md >= 10.5]),
        ("2D MD-only (1/T>=4, no TTS!)", x2_md, lg2_md),
        ("2D MD-only (T<=To, 1/T>=5)", x2_md[x2_md >= 4.99], lg2_md[x2_md >= 4.99]),
        ("2D sub-MCT 1/T>=8.33 (MD+TTS)", x2_all[x2_all >= 8.33], lg2_all[x2_all >= 8.33]),
    ]
    sc_out = {}
    for label, x, lg in sc_cases:
        N = len(x)
        prof = profile_s(x, lg * LN10, s_min=-6.0, s_max=2.5, n_grid=171)
        c1 = np.polyfit(x, lg, 1)
        r1 = float(np.sum((np.polyval(c1, x) - lg) ** 2))
        c2 = np.polyfit(x, lg, 2)
        r2 = float(np.sum((np.polyval(c2, x) - lg) ** 2))
        c3 = np.polyfit(x, lg, 3)
        r3 = float(np.sum((np.polyval(c3, x) - lg) ** 2))
        pq = float(1.0 - f_dist.cdf(((r1 - r2) / 1.0) / (r2 / max(N - 3, 1)), 1, max(N - 3, 1)))
        pc = float(1.0 - f_dist.cdf(((r2 - r3) / 1.0) / (r3 / max(N - 4, 1)), 1, max(N - 4, 1)))
        sc_out[label] = (prof, c2[0], pq, c3[0], pc, np.sqrt(r1 / (N - 2)))
        print(
            f"    {label:30s}: N={N:2d} Dec={lg.max()-lg.min():4.2f} s={prof['s_hat']:6.2f} "
            f"raw=[{prof['ci_raw'][0]:6.2f},{prof['ci_raw'][1]:6.2f}] NW=[{prof['ci_nw'][0]:6.2f},{prof['ci_nw'][1]:6.2f}] "
            f"| c2={c2[0]:+.4f}(p={pq:.1e}) c3={c3[0]:+.5f}(p={pc:.1e}) Arr_rms={np.sqrt(r1/(N-2)):.4f} DW={prof['dw']:.2f}"
        )
    assert sc_out["3D sub-onset 1/T>=8 (MD+TTS)"][0]["ci_nw"][1] < -1.0
    assert sc_out["3D sub-onset 1/T>=8 (MD+TTS)"][4] < 1e-10
    assert sc_out["3D MD-only 1/T>=8 (no TTS!)"][0]["ci_nw"][1] < -2.0
    assert sc_out["3D MD-only 1/T>=8 (no TTS!)"][4] < 1e-7
    assert sc_out["2D MD-only (1/T>=4, no TTS!)"][0]["ci_nw"][1] < -1.0
    assert sc_out["2D MD-only (T<=To, 1/T>=5)"][0]["ci_nw"][1] < -1.5
    assert sc_out["3D sub-MCT 1/T>=10.5 (MD+TTS)"][2] > 0.30
    assert sc_out["3D sub-MCT 1/T>=10.5 (MD+TTS)"][5] < 0.030

    print("\n  Simon, Barrat, Berthier (PRX 2026) -- NVT (Fig. 5) vs NPT (Fig. 7 & Table I):")
    s5 = data["simon2026_fig5"]
    for obs in ["md_fsqt", "md_cm_fsqt", "md_c2"]:
        b = np.array(s5[obs][0])
        y = np.log(np.array(s5[obs][1]))
        p_all = profile_s(b[b <= 1.001], y[b <= 1.001], -5.0, 2.5, 151)
        m_mid = (b >= 0.532) & (b <= 1.001)
        p_mid = profile_s(b[m_mid], y[m_mid], -5.0, 2.5, 151)
        m_dp = b >= 0.65
        p_dp = profile_s(b[m_dp], y[m_dp], -5.0, 2.5, 151)
        dx = b[m_dp] - b[m_dp].mean()
        r2 = float(np.sum((np.polyval(np.polyfit(dx, y[m_dp], 2), dx) - y[m_dp]) ** 2))
        c3 = np.polyfit(dx, y[m_dp], 3)
        r3 = float(np.sum((np.polyval(c3, dx) - y[m_dp]) ** 2))
        pc = float(1.0 - f_dist.cdf(((r2 - r3) / 1.0) / (r3 / max(m_dp.sum() - 4, 1)), 1, max(m_dp.sum() - 4, 1)))
        print(
            f"    NVT {obs:10s}: full[0.40,1.0] s={p_all['s_hat']:+5.2f} | "
            f"T in [1.0,1.88] s={p_mid['s_hat']:+5.2f} | "
            f"deep 1/T>=0.65(N={m_dp.sum():2d}) s={p_dp['s_hat']:+5.2f} [{p_dp['ci_raw'][0]:+5.2f},{p_dp['ci_raw'][1]:+5.2f}] (p_cub={pc:.3f}, DW={p_dp['dw']:.2f})"
        )
        assert p_dp["s_hat"] < p_mid["s_hat"] < p_all["s_hat"]
        if obs == "md_fsqt":
            assert p_dp["ci_raw"][1] < 0.0 and pc < 0.02

    print("  Simon 2026 Fig. 7 (all 8 systems, y = (To/T)*(E(T)/E_inf) = exact affine rescaling of ln tau):")
    s7 = data["simon2026_fig7"]
    s7_sub = {}
    for name in sorted(s7.keys()):
        x = np.array(s7[name][0])
        y = x * np.array(s7[name][1])
        pf = profile_s(x, y, -5.0, 2.5, 151)
        m = x >= 1.15
        ps = profile_s(x[m], y[m], -5.0, 2.5, 151)
        s7_sub[name] = ps["s_hat"]
        print(
            f"    {name:14s}: full(N={len(x):2d}) s={pf['s_hat']:+5.2f} [{pf['ci_raw'][0]:+5.2f},{pf['ci_raw'][1]:+5.2f}] | "
            f"To/T>=1.15(N={m.sum():2d}) s={ps['s_hat']:+5.2f} [{ps['ci_raw'][0]:+5.2f},{ps['ci_raw'][1]:+5.2f}]"
        )
    assert s7_sub["ka_npt"] - s7_sub["ka_nvt"] > 1.0
    assert s7_sub["ss_npt"] - s7_sub["ss_nvt"] > 1.0
    assert s7_sub["our_molecule"] > 0.5

    T_npt = np.array(data["simon2026_table1"]["T"])
    rho_npt = np.array(data["simon2026_table1"]["rho"])
    y_npt = np.array(s7["our_molecule"][0]) * np.array(s7["our_molecule"][1])
    b5 = np.array(s5["md_fsqt"][0])
    y5 = np.log(np.array(s5["md_fsqt"][1]))
    best = (1e30, 0.0)
    for g in np.linspace(1.0, 8.0, 141):
        X = (rho_npt / 1.20) ** g / T_npt
        ok = (X >= b5.min()) & (X <= b5.max())
        yt = np.interp(X[ok], b5, y5)
        A = np.column_stack([y_npt[ok], np.ones(ok.sum())])
        coef, *_ = np.linalg.lstsq(A, yt, rcond=None)
        rms = float(np.sqrt(np.mean((A @ coef - yt) ** 2)))
        if rms < best[0]:
            best = (rms, float(g))
    X_opt = (rho_npt / 1.20) ** best[1] / T_npt
    n_deep = int(np.sum(X_opt >= 0.65))
    n_ov = int(np.sum((X_opt >= b5.min()) & (X_opt <= b5.max())))
    print(f"  Density-scaling collapse (NPT -> NVT): gamma={best[1]:.2f}, rms={best[0]:.4f} ln-units ({best[0]/LN10:.4f} dec, N_overlap={n_ov}); X_eff(T=1.88)={X_opt[6]:.3f}, only {n_deep} NPT pts have X_eff>=0.65.")
    assert 7.0 <= best[1] <= 8.0 and best[0] < 0.04 and n_deep == 4


# ============================================================================
# CHECK 6: Empirical Audit III -- Hard Spheres (Full Uncertainty & ODR)
# ============================================================================
def fit_odr_fixed_s(phi, lg, s, sig_y=0.05, sig_phi=0.002, p_init_prev=None):
    """Exact orthogonal distance regression (total least squares) for EIV model
    with noise sig_y in log10(tau) and sig_phi in packing fraction phi."""
    x_star = 0.5 * (phi.min() + phi.max())
    dx = phi - x_star
    N = len(phi)

    def project_p0_B(a, dphi):
        u = a * (dx + dphi)
        basis = psi_s(u, s) / LN10
        bm = float(basis.mean())
        bc = basis - bm
        yc = lg - float(lg.mean())
        denom = float(np.dot(bc, bc))
        if denom <= 1e-30:
            return float(lg.mean() * LN10), 1.0
        B = max(float(np.dot(bc, yc)) / denom, 1e-4)
        p0 = (float(lg.mean()) - B * bm) * LN10
        return p0, B

    inits = []
    if p_init_prev is not None:
        p1 = p_init_prev.copy()
        dphi1 = p1[3:]
        a1 = max(float(p1[2]), 1e-6)
        if s > 1.0:
            a_cap = 0.98 / ((s - 1.0) * max(float((dx + dphi1).max()), 1e-6))
            if a1 >= a_cap:
                a1 = 0.92 * a_cap
                p1[0], p1[1] = project_p0_B(a1, dphi1)
                p1[2] = a1
        inits.append(p1)
    _, p0_0, g_0, c_0, a_0 = fit_psi_fixed_s(phi, lg * LN10, s)
    B_0 = g_0**2 / c_0
    if s > 1.0:
        a_cap = 0.98 / ((s - 1.0) * float(dx.max()))
        a_0 = min(a_0, 0.90 * a_cap)
    inits.append(np.concatenate([[p0_0, B_0, a_0], np.zeros(N)]))

    def resid(p):
        p0, B, a = p[0], p[1], p[2]
        dphi = p[3:]
        dx_t = dx + dphi
        if B <= 0.0 or a <= 1e-8:
            return np.full(2 * N, 1e6)
        u = a * dx_t
        if s > 1.0 and np.any((s - 1.0) * u >= 0.999):
            return np.full(2 * N, 1e6)
        if s < 1.0 and np.any((1.0 - s) * u <= -0.999):
            return np.full(2 * N, 1e6)
        val = (p0 + B * psi_s(u, s)) / LN10
        if not np.all(np.isfinite(val)):
            return np.full(2 * N, 1e6)
        return np.concatenate([(val - lg) / sig_y, dphi / sig_phi])

    lb = np.concatenate([[-1e4, 1e-8, 1e-8], np.full(N, -10.0 * sig_phi)])
    ub = np.concatenate([[1e4, 1e8, 1e6], np.full(N, 10.0 * sig_phi)])
    best_c, best_x = 1e30, None
    for p_init in inits:
        p_clip = np.clip(p_init, lb + 1e-9, ub - 1e-9)
        sol = least_squares(resid, p_clip, method="lm", max_nfev=3000)
        c = float(2.0 * sol.cost)
        if c < best_c:
            best_c, best_x = c, sol.x
        if best_c > 1e3 or p_init is inits[0]:
            sol2 = least_squares(
                resid,
                np.clip(best_x if best_x is not None else p_clip, lb + 1e-9, ub - 1e-9),
                bounds=(lb, ub),
                method="trf",
                x_scale="jac",
                max_nfev=3000,
            )
            c2 = float(2.0 * sol2.cost)
            if c2 < best_c:
                best_c, best_x = c2, sol2.x
    return best_c, best_x


def profile_gvft_x0(x, y, delta, x_test):
    """Exact profile-likelihood F-test and Wald t-test for singularity location x0
    in y(x) = c0 + A / (x0 - x)^delta (fixed delta, 3 parameters, dof = N - 3)."""
    N = len(x)
    dof = N - 3
    ym_ = float(y.mean())
    yc = y - ym_

    def rss_x0(x0):
        if x0 <= x.max() + 1e-6:
            return 1e30, (np.nan, np.nan)
        b = (x0 - x) ** (-delta)
        bm = float(b.mean())
        bc = b - bm
        denom = float(np.dot(bc, bc))
        if denom <= 1e-30:
            return 1e30, (np.nan, np.nan)
        A = float(np.dot(bc, yc)) / denom
        if A <= 0.0:
            return 1e30, (np.nan, np.nan)
        c0 = ym_ - A * bm
        r = y - (c0 + A * b)
        return float(np.dot(r, r)), (c0, A)

    span = float(x.max() - x.min())
    xg = x.max() + np.geomspace(1e-3 * span, 60.0 * span, 400)
    vals = [rss_x0(v)[0] for v in xg]
    bi = int(np.argmin(vals))
    res = minimize_scalar(
        lambda v: rss_x0(v)[0],
        bounds=(xg[max(0, bi - 2)], xg[min(len(xg) - 1, bi + 2)]),
        method="bounded",
        options={"xatol": 1e-11},
    )
    x0_hat = float(res.x)
    rss_min, (c0_hat, A_hat) = rss_x0(x0_hat)
    s2 = rss_min / dof

    # Wald SE from exact Jacobian
    b = (x0_hat - x) ** (-delta)
    db_dx0 = -delta * (x0_hat - x) ** (-delta - 1.0)
    J = np.column_stack([np.ones(N), b, A_hat * db_dx0])
    se_x0 = float(np.sqrt(s2 * np.linalg.inv(J.T @ J)[2, 2]))
    t95 = float(t_dist.ppf(0.975, dof))
    wald_ci95 = (x0_hat - t95 * se_x0, x0_hat + t95 * se_x0)
    t_stat = (x_test - x0_hat) / se_x0
    p_wald_2s = float(2.0 * (1.0 - t_dist.cdf(abs(t_stat), dof)))
    p_wald_1s = float(1.0 - t_dist.cdf(t_stat, dof))

    # Exact profile-likelihood F-test at x_test
    rss_test, _ = rss_x0(x_test)
    F_test = ((rss_test - rss_min) / 1.0) / s2
    p_prof_2s = float(1.0 - f_dist.cdf(F_test, 1, dof))
    p_prof_1s = 0.5 * p_prof_2s if x0_hat < x_test else 1.0 - 0.5 * p_prof_2s

    f95 = float(f_dist.ppf(0.95, 1, dof))
    f90 = float(f_dist.ppf(0.90, 1, dof))
    f99 = float(f_dist.ppf(0.99, 1, dof))

    def find_bound(f_crit, side):
        thresh = rss_min * (1.0 + f_crit / dof)
        if side == "lo":
            x_lo = float(x.max()) + 1e-5 * span
            if rss_x0(x_lo)[0] <= thresh:
                return x_lo
            return float(brentq(lambda v: rss_x0(v)[0] - thresh, x_lo, x0_hat))
        x_hi = x0_hat + 0.1 * span
        while rss_x0(x_hi)[0] < thresh and x_hi < x0_hat + 1e5 * span:
            x_hi = x0_hat + 2.0 * (x_hi - x0_hat)
        if rss_x0(x_hi)[0] < thresh:
            return np.inf
        return float(brentq(lambda v: rss_x0(v)[0] - thresh, x0_hat, x_hi))

    prof_ci95 = (find_bound(f95, "lo"), find_bound(f95, "hi"))
    prof_ub95_1s = find_bound(f90, "hi")
    prof_ci99 = (find_bound(f99, "lo"), find_bound(f99, "hi"))

    resid = y - (c0_hat + A_hat * b)
    dw = float(np.sum(np.diff(resid) ** 2) / max(np.sum(resid**2), 1e-30))
    return {
        "delta": delta,
        "s": (delta + 2.0) / (delta + 1.0),
        "x0_hat": x0_hat,
        "se_x0": se_x0,
        "rms10": float(np.sqrt(s2)),
        "wald_ci95": wald_ci95,
        "prof_ci95": prof_ci95,
        "prof_ub95_1s": prof_ub95_1s,
        "prof_ci99": prof_ci99,
        "F_test": F_test,
        "p_prof_2s": p_prof_2s,
        "p_prof_1s": p_prof_1s,
        "p_wald_2s": p_wald_2s,
        "p_wald_1s": p_wald_1s,
        "dw": dw,
        "yhat": c0_hat + A_hat * b,
    }


def check_hard_spheres(data):
    print("\n" + "=" * 78)
    print("CHECK 6: HARD-SPHERE AUDIT (BRAMBILLA 2009, BERTHIER 2016, BERTHIER-EDIGER 2020)")
    print("=" * 78)
    Z_cs = lambda p: (1.0 + p + p**2 - p**3) / (1.0 - p) ** 3
    m1_b, m2_b, m3_b = 0.5 * (1.0 + 1.4), 0.5 * (1.0 + 1.4**2), 0.5 * (1.0 + 1.4**3)
    O1_b, O2_b = m1_b * m2_b / m3_b, m2_b**3 / m3_b**2
    Z_bin = lambda p: 1.0 / (1.0 - p) + 3.0 * O1_b * p / (1.0 - p) ** 2 + O2_b * p**2 * (3.0 - p) / (1.0 - p) ** 3

    print("  6a. Brambilla et al. (PRL 2009) -- Exponent undetermined under EIV & binary MC:")
    br = data["brambilla2009"]
    br_cases = [
        ("DLS phi>0.41 (in phi)", np.array(br["dls_41"][0]), np.array(br["dls_41"][1])),
        ("DLS inset phi>0.55 (in phi)", np.array(br["dls_inset"][0]), np.array(br["dls_inset"][1])),
        ("DLS inset phi>0.55 (in Z_CS)", Z_cs(np.array(br["dls_inset"][0])), np.array(br["dls_inset"][1])),
        ("Binary MC phi>0.41 (in phi)", np.array(br["mc_41"][0]), np.array(br["mc_41"][1])),
        ("Binary MC inset phi>0.55 (in phi)", np.array(br["mc_inset"][0]), np.array(br["mc_inset"][1])),
        ("Binary MC inset phi>0.55 (in Z_BMCSL)", Z_bin(np.array(br["mc_inset"][0])), np.array(br["mc_inset"][1])),
    ]
    br_res = {}
    for label, x, lg in br_cases:
        y = lg * LN10
        N = len(x)
        prof = profile_s(x, y, -4.0, 3.0, 141)
        x_star = 0.5 * (x.min() + x.max())
        r0 = fit_psi_fixed_s(x, y, 0.0)[0]
        r1 = fit_psi_fixed_s(x, y, 1.0)[0]
        r43, _, _, _, a2 = fit_psi_fixed_s(x, y, 4.0 / 3.0)
        r15, _, _, _, a1 = fit_psi_fixed_s(x, y, 1.5)
        x0_1 = x_star + 1.0 / (0.5 * a1)
        x0_2 = x_star + 1.0 / ((1.0 / 3.0) * a2)
        rms = lambda r: np.sqrt(r / (N - 3)) / LN10
        br_res[label] = (prof, x0_1, x0_2, rms(r0), rms(r1), rms(r43), rms(r15))
        print(
            f"    {label:37s}: N={N:2d} s={prof['s_hat']:+5.2f} [{prof['ci_raw'][0]:+5.2f},{prof['ci_raw'][1]:+5.2f}] | "
            f"rms10(Par/Exp/d2/d1)={rms(r0):.4f}/{rms(r1):.4f}/{rms(r43):.4f}/{rms(r15):.4f} | x0(d1/d2)={x0_1:.4f}/{x0_2:.4f}"
        )
    assert abs(br_res["DLS phi>0.41 (in phi)"][2] - 0.637) < 0.002
    assert abs(br_res["DLS phi>0.41 (in phi)"][1] - 0.614) < 0.003
    # Binary MC inset is fully compatible with delta=2 (s=4/3) AND delta=1 (s=1.5) AND s=1!
    mc_ci_phi = br_res["Binary MC inset phi>0.55 (in phi)"][0]["ci_raw"]
    mc_ci_Z = br_res["Binary MC inset phi>0.55 (in Z_BMCSL)"][0]["ci_raw"]
    assert mc_ci_phi[0] <= 1.0 and mc_ci_phi[1] >= 1.5 and mc_ci_Z[0] <= 1.0 and mc_ci_Z[1] >= 1.5

    # Exact ODR (EIV total least squares) on DLS inset phi>0.55
    phi_d = np.array(br["dls_inset"][0], dtype=float)
    lg_d = np.array(br["dls_inset"][1], dtype=float)
    dof_d = len(phi_d) - 4
    f95_d = float(f_dist.ppf(0.95, 1, dof_d))
    for sig_phi in [0.001, 0.002]:
        s_grid = np.linspace(0.0, 3.2, 65)
        chi2s = np.empty_like(s_grid)
        prev_x = None
        for idx, sv in enumerate(s_grid):
            chi2s[idx], prev_x = fit_odr_fixed_s(phi_d, lg_d, sv, 0.05, sig_phi, prev_x)
        bi = int(np.argmin(chi2s))
        c_min = float(chi2s[bi])
        in_c = s_grid[chi2s <= c_min + 3.8415]
        in_f = s_grid[chi2s <= c_min * (1.0 + f95_d / dof_d)]
        c_10 = fit_odr_fixed_s(phi_d, lg_d, 1.0, 0.05, sig_phi)[0]
        c_43 = fit_odr_fixed_s(phi_d, lg_d, 4.0 / 3.0, 0.05, sig_phi)[0]
        c_15 = fit_odr_fixed_s(phi_d, lg_d, 1.5, 0.05, sig_phi)[0]
        p_43 = float(1.0 - chi2_dist.cdf(c_43 - c_min, 1))
        print(
            f"    DLS inset ODR (sig_y=0.05, sig_phi={sig_phi:.3f}): s_hat={s_grid[bi]:+.2f}, chi2={c_min:.2f} (chi2/dof={c_min/dof_d:.2f}), "
            f"95%CI=[{in_c.min():+.2f},{in_c.max():+.2f}] (F:[{in_f.min():+.2f},{in_f.max():+.2f}]) | "
            f"chi2(s=1/4/3/1.5)={c_10:.2f}/{c_43:.2f}/{c_15:.2f} (d=2 p={p_43:.3f})"
        )
        assert np.all(np.diff(chi2s[: bi + 1]) <= 1e-4) and np.all(np.diff(chi2s[bi:]) >= -1e-4)
        assert in_c.min() <= 1.0 and in_c.max() >= 1.5 and p_43 > 0.30

    print("\n  6b. Berthier et al. (PRL 2016, Delta=23% HS; swap equilibrium up to phi=0.655, Z=38.70):")
    phi_16 = np.array(data["berthier2016"][0])
    lg_16 = np.array(data["berthier2016"][1])
    y_16 = lg_16 * LN10
    r_rat = 0.4492
    An = 2.0 * r_rat**2 / (1.0 - r_rat**2)
    m1, m2, m3 = An * (1.0 / r_rat - 1.0), An * (-np.log(r_rat)), An * (1.0 - r_rat)
    O1, O2 = m1 * m2 / m3, m2**3 / m3**2
    Z_poly = lambda p: 1.0 / (1.0 - p) + 3.0 * O1 * p / (1.0 - p) ** 2 + O2 * p**2 * (3.0 - p) / (1.0 - p) ** 3
    Z_16 = Z_poly(phi_16)
    Z_swap_16 = float(Z_poly(0.655))
    p16_phi = profile_s(phi_16, y_16, -4.0, 2.5, 131)
    p16_Z = profile_s(Z_16, y_16, -4.0, 2.5, 131)
    r16_phi_d1 = profile_gvft_x0(phi_16, lg_16, 1.0, 0.655)
    r16_Z_d1 = profile_gvft_x0(Z_16, lg_16, 1.0, Z_swap_16)
    print(
        f"    In phi   (N=16): s={p16_phi['s_hat']:+5.2f} raw=[{p16_phi['ci_raw'][0]:+5.2f},{p16_phi['ci_raw'][1]:+5.2f}] "
        f"NW=[{p16_phi['ci_nw'][0]:+5.2f},{p16_phi['ci_nw'][1]:+5.2f}] DW={p16_phi['dw']:.2f}"
    )
    print(
        f"    In Z_poly(N=16): s={p16_Z['s_hat']:+5.2f} raw=[{p16_Z['ci_raw'][0]:+5.2f},{p16_Z['ci_raw'][1]:+5.2f}] "
        f"NW=[{p16_Z['ci_nw'][0]:+5.2f},{p16_Z['ci_nw'][1]:+5.2f}] DW={p16_Z['dw']:.2f} (dynamics reject all s>1)"
    )
    print(
        f"    Swap-MC x0 test (delta=1): phi0={r16_phi_d1['x0_hat']:.4f} 95%CI=[{r16_phi_d1['prof_ci95'][0]:.4f},{r16_phi_d1['prof_ci95'][1]:.4f}] "
        f"vs 0.655 (p_2s={r16_phi_d1['p_prof_2s']:.3f}, p_1s={r16_phi_d1['p_prof_1s']:.3f}); "
        f"Z0={r16_Z_d1['x0_hat']:.2f} 95%CI=[{r16_Z_d1['prof_ci95'][0]:.2f},{r16_Z_d1['prof_ci95'][1]:.2f}] "
        f"vs {Z_swap_16:.2f} (p_2s={r16_Z_d1['p_prof_2s']:.3f}, p_1s={r16_Z_d1['p_prof_1s']:.3f})"
    )
    assert p16_Z["ci_nw"][1] < 0.75

    print("\n  6c. Berthier & Ediger (JCP 2020, Z >= 17, N=9, dof=6; swap equilibrium up to Z_max = 50.0):")
    Z_be = np.array(data["berthier_ediger2020"][0])
    lg_be = np.array(data["berthier_ediger2020"][1])
    m_be = Z_be >= 17.0
    Zm, ym = Z_be[m_be], lg_be[m_be]
    p_be = profile_s(Zm, ym * LN10, -2.0, 2.5, 91)
    r_s1 = float(np.sqrt(fit_psi_fixed_s(Zm, ym * LN10, 1.0)[0] / (len(Zm) - 3)) / LN10)
    print(f"    Dynamics alone: s_Z = {p_be['s_hat']:+5.2f} [{p_be['ci_raw'][0]:+5.2f},{p_be['ci_raw'][1]:+5.2f}], DW={p_be['dw']:.2f}, rho1={p_be['rho1']:+.2f} (dynamically unidentifiable)")
    print(f"    Entire s=1 (double-exponential) baseline RMSD: {r_s1:.4f} dec")
    print(f"    {'delta':>5s} {'s':>6s} | {'Z0_hat':>6s} {'SE':>5s} | {'Prof 95% CI':>15s} | {'1s UB95':>7s} | {'Wald 95% CI':>15s} | {'F(50)':>6s} {'p_2s':>8s} {'p_1s':>8s} | {'rms10':>6s} | Status")
    res_be = {}
    for dv in [1.0, 2.0, 2.5, 2.6, 2.7, 3.0, 4.0]:
        r = profile_gvft_x0(Zm, ym, dv, 50.0)
        res_be[dv] = r
        if r["prof_ci95"][1] < 50.0:
            st = "EXCLUDED (95% 2s)"
        elif r["prof_ub95_1s"] < 50.0:
            st = "EXCLUDED (95% 1s)"
        else:
            st = "COMPATIBLE (not excl.)"
        print(
            f"    {dv:5.2f} {r['s']:6.4f} | {r['x0_hat']:6.2f} {r['se_x0']:5.2f} | "
            f"[{r['prof_ci95'][0]:5.2f}, {r['prof_ci95'][1]:5.2f}] | {r['prof_ub95_1s']:7.2f} | "
            f"[{r['wald_ci95'][0]:5.2f}, {r['wald_ci95'][1]:5.2f}] | {r['F_test']:6.2f} {r['p_prof_2s']:8.5f} {r['p_prof_1s']:8.5f} | "
            f"{r['rms10']:6.4f} | {st}"
        )

    # Exact continuous exclusion boundaries via root-finding
    d_pt = float(brentq(lambda d: profile_gvft_x0(Zm, ym, d, 50.0)["x0_hat"] - 50.0, 2.5, 3.5))
    d_2s_95 = float(brentq(lambda d: profile_gvft_x0(Zm, ym, d, 50.0)["p_prof_2s"] - 0.05, 1.5, 3.5))
    d_1s_95 = float(brentq(lambda d: profile_gvft_x0(Zm, ym, d, 50.0)["p_prof_1s"] - 0.05, 1.5, 3.5))
    d_2s_99 = float(brentq(lambda d: profile_gvft_x0(Zm, ym, d, 50.0)["p_prof_2s"] - 0.01, 1.0, 3.5))
    d_1s_99 = float(brentq(lambda d: profile_gvft_x0(Zm, ym, d, 50.0)["p_prof_1s"] - 0.01, 1.0, 3.5))
    s_of = lambda d: (d + 2.0) / (d + 1.0)
    print("    Exact continuous swap-MC (Z0 > 50) exclusion boundaries with full profile-F uncertainty:")
    print(f"      95% CL two-sided (p_2s < 0.05, 95% CI UB < 50): delta < {d_2s_95:.3f} (s > {s_of(d_2s_95):.4f})")
    print(f"      95% CL one-sided (p_1s < 0.05, H0: Z0 >= 50)  : delta < {d_1s_95:.3f} (s > {s_of(d_1s_95):.4f})")
    print(f"      99% CL two-sided (p_2s < 0.01)                : delta < {d_2s_99:.3f} (s > {s_of(d_2s_99):.4f})")
    print(f"      99% CL one-sided (p_1s < 0.01)                : delta < {d_1s_99:.3f} (s > {s_of(d_1s_99):.4f})")
    print(f"      (Point-estimate crossing Z0_hat = 50 only     : delta = {d_pt:.3f}, s = {s_of(d_pt):.4f}; NOT an exclusion bound)")

    # Parametric bootstrap cross-check (B=2000, vectorized grid + 1D polish, deterministic seed)
    rng = np.random.default_rng(20260401)
    print("    Parametric bootstrap cross-check (B=2000, Gaussian dof-scaled noise):")
    zg = Zm.max() + np.geomspace(1.0, 200.0, 120)
    for dv in [1.0, 2.0, 2.60, 3.0]:
        r0 = res_be[dv]
        yhat = r0["yhat"]
        sig = r0["rms10"]
        # Precompute centered basis matrix B_mat (G x N) once for this delta
        B_mat = (zg[:, None] - Zm[None, :]) ** (-dv)
        Bc = B_mat - B_mat.mean(axis=1, keepdims=True)
        B_norm2 = np.sum(Bc**2, axis=1)
        Yb = yhat[None, :] + rng.normal(0.0, sig, size=(2000, len(Zm)))
        Yc = Yb - Yb.mean(axis=1, keepdims=True)
        # Vectorized A and RSS across all (2000 x 120)
        dot_BY = Yc @ Bc.T
        A_mat = dot_BY / B_norm2[None, :]
        rss_mat = np.sum(Yc**2, axis=1, keepdims=True) - np.where(A_mat > 0.0, dot_BY * A_mat, -1e30)
        best_idx = np.argmin(rss_mat, axis=1)
        z0_b = np.empty(2000)
        for k in range(2000):
            bi = int(best_idx[k])
            yc_k = Yc[k]

            def rss_b(z0):
                b = (z0 - Zm) ** (-dv)
                bc = b - b.mean()
                A = float(np.dot(bc, yc_k)) / float(np.dot(bc, bc))
                if A <= 0.0:
                    return 1e30
                rr = yc_k - A * bc
                return float(np.dot(rr, rr))

            z0_b[k] = float(
                minimize_scalar(rss_b, bounds=(zg[max(0, bi - 1)], zg[min(len(zg) - 1, bi + 1)]), method="bounded", options={"xatol": 1e-5}).x
            )
        lo_b, hi_b = np.percentile(z0_b, [2.5, 97.5])
        p_ge50 = float(np.mean(z0_b >= 50.0))
        print(f"      delta={dv:4.2f}: boot 95% CI=[{lo_b:5.2f}, {hi_b:5.2f}], P(Z0_boot >= 50)={p_ge50:.4f}")
        if dv == 3.0:
            assert hi_b > 51.0 and p_ge50 > 0.20

    # Sensitivity to onset cutoff (N=11, 10, 9, 8)
    print("    Onset-cutoff sensitivity (profile-F two-sided p at Z0 = 50):")
    for zcut in [12.0, 15.0, 17.0, 20.0]:
        mk = Z_be >= zcut
        Zc, yc = Z_be[mk], lg_be[mk]
        r1 = profile_gvft_x0(Zc, yc, 1.0, 50.0)
        r2 = profile_gvft_x0(Zc, yc, 2.0, 50.0)
        r3 = profile_gvft_x0(Zc, yc, 3.0, 50.0)
        print(
            f"      Z>={zcut:4.1f} (N={len(Zc):2d}): d=1 Z0={r1['x0_hat']:5.2f}(p={r1['p_prof_2s']:.4f}) | "
            f"d=2 Z0={r2['x0_hat']:5.2f}(p={r2['p_prof_2s']:.4f}) | d=3 Z0={r3['x0_hat']:5.2f}(p={r3['p_prof_2s']:.4f})"
        )
        assert r1["p_prof_2s"] < 0.005 and r2["p_prof_2s"] < 0.05 and r3["p_prof_2s"] > 0.35

    # Core assertions matching Reviewer Request #1
    assert res_be[1.0]["p_prof_2s"] < 1e-3 and res_be[1.0]["prof_ci95"][1] < 40.0
    assert res_be[2.0]["p_prof_2s"] < 0.005 and res_be[2.0]["prof_ci95"][1] < 46.5
    assert abs(res_be[3.0]["x0_hat"] - 49.26) < 0.05
    assert 46.0 < res_be[3.0]["prof_ci95"][0] < 47.0 and 52.0 < res_be[3.0]["prof_ci95"][1] < 53.5
    assert abs(res_be[3.0]["p_prof_2s"] - 0.596) < 0.01  # NOT excluded!
    assert 2.55 < d_2s_95 < 2.65 and 2.65 < d_1s_95 < 2.75
    assert r_s1 < res_be[3.0]["rms10"]


def main():
    t0 = time.time()
    data = load_embedded_data()
    check_theorem_1()
    check_theorems_2_and_3(data)
    check_theorem_4(data)
    check_hecksher_2008(data)
    check_simulations_2022_2026(data)
    check_hard_spheres(data)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
