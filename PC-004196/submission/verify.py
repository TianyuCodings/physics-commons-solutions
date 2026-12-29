#!/usr/bin/env python3
r"""
Standalone Verification Script for Physics Commons PC-4196 (PC-004196):
Origin of the Remaining Two-Pion Cross-Section Differences Around the rho Resonance.

Requirements: Python 3 + stdlib + numpy + scipy ONLY. No network access, no external files.
Independently reproduces every numerical table, bin-by-bin radiative-correction test,
statistical test, covariance matrix, dispersive Omnès fit, RBC/UKQCD window integral,
and revised BaBar-26 audit in SOLUTION.md and CHANGES.md.
"""
import base64
import copy
import json
import time
import zlib
import numpy as np
from scipy.optimize import least_squares, minimize
from scipy.special import spence
from scipy.stats import chi2 as chi2_dist

# =============================================================================
# PHYSICAL CONSTANTS (PDG 2024 / WP25 / Hoferichter et al. 2023)
# =============================================================================
ALPHA = 1.0 / 137.035999177
M_MU = 0.1056583755       # GeV
M_PI = 0.13957039         # GeV
M_PI0 = 0.1349768         # GeV
M_K = 0.495644            # GeV (avg kaon mass)
M_OMEGA_PDG = 0.782697    # GeV (bare omega mass)
G_OMEGA_PDG = 0.008711    # GeV (bare omega width)
HBARC2_NB = 0.3893793721e6  # GeV^2 * nb
HBARC_GEV_FM = 0.1973269804  # GeV * fm

S_THR = 4.0 * M_PI**2
S_IN = (M_PI0 + 0.78265)**2
S_C = -1.0

# Verbatim BaBar-12 Table V (arXiv:1205.2228, pi-syst-err) 10-source systematic table (in 10^-3)
BABAR_TABLE5_BINS = [
    (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.9),
    (0.9, 1.2), (1.2, 1.4), (1.4, 2.0), (2.0, 3.1),
]
BABAR_TABLE5_SOURCES = [
    [5.3,  2.7, 1.9, 1.0, 0.7,  0.6,  0.4,  0.4],  # trigger/filter
    [3.8,  2.1, 2.1, 1.1, 1.7,  3.1,  3.1,  3.1],  # tracking
    [10.1, 2.5, 6.2, 2.4, 4.2, 10.1, 10.1, 10.1],  # pi-ID
    [3.5,  4.3, 5.2, 1.0, 3.0,  7.0, 12.0, 50.0],  # background
    [1.6,  1.6, 1.0, 1.0, 1.6,  1.6,  1.6,  1.6],  # acceptance
    [0.9,  0.9, 0.3, 0.3, 0.9,  0.9,  0.9,  0.9],  # kinematic fit
    [3.0,  2.0, 3.0, 1.3, 2.0,  3.0, 10.0, 10.0],  # correl mumu ID loss
    [2.7,  1.4, 1.6, 1.1, 1.3,  2.7,  5.1,  5.1],  # pipi/mumu non-cancellation
    [1.0,  2.7, 2.7, 1.0, 1.3,  1.0,  1.0,  1.0],  # unfolding
    [3.4,  3.4, 3.4, 3.4, 3.4,  3.4,  3.4,  3.4],  # ISR luminosity
]

# Verbatim published BaBar-26 Table MeV100_p0 (arXiv:2611.04621, mu+mu-/QED shift from unity in per mil)
# Global [0.21, 1.40] GeV published correlated constant fit: -8.0 +- 3.0 (stat) +- 1.7 (syst), chi2/ndf = 125.35/118 = 1.06
BABAR26_MEV100_EDGES = [
    (0.21, 0.35), (0.35, 0.45), (0.45, 0.55), (0.55, 0.65),
    (0.65, 0.75), (0.75, 0.85), (0.85, 0.95), (0.95, 1.05),
    (1.05, 1.15), (1.15, 1.25), (1.25, 1.35), (1.35, 1.40),
]
BABAR26_MEV100_MID = np.array([0.28, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.375])
BABAR26_MEV100_VAL = np.array([-9.3, -12.4, -12.9, -14.0, -13.6, -5.5, +1.1, +5.7, -0.8, -2.7, +0.1, -14.5])
BABAR26_MEV100_ST  = np.array([3.6, 4.2, 3.5, 4.7, 8.3, 5.6, 6.1, 6.5, 4.0, 6.4, 4.6, 4.7])
BABAR26_MEV100_SY  = np.array([1.6, 1.9, 1.7, 1.9, 2.7, 2.2, 1.9, 1.8, 1.7, 1.6, 1.6, 1.6])

# =============================================================================
# EMBEDDED PUBLISHED EXPERIMENTAL DATA TABLES (LOSSLESS IEEE-754 FLOAT64)
# Sources: CMD-3 (arXiv:2302.08834 anc/fpi_CMD3.dat), NSK VP v2.9,
#   BaBar-09/12 (arXiv:0908.3589, 1205.2228), KLOE 08/10/12 & comb (INFN LNF,
#   arXiv:1711.03085), BESIII (arXiv:1507.08188 + 2009.05011 erratum),
#   SND20 (arXiv:2004.00263), CMD-2 (hep-ex/0610021), SND06 (hep-ex/0605013).
# =============================================================================
_BLOBS = {
    "VP_NSK": ((843, 3), (
    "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"
    "p0KQx6cS0+uTeDx8c8Iy1iYb+Pp29ZueDkbuJJuvr6ZwXvye/LlJIhtYuKi7U3MfI+IUO9sMBbL0DbgfN2TB9tn8S2ejgxAelfhf"
    "zeL2v/O+YYdDFrDbv5ZJ+x248f4RLreZ4M95vzKhXtHmrNJMwP/eH1mmQCitVrywXyYoOQdlR676o2enW9xnVyiQG8tWIn89E1Li"
    "dgv5+vpvnIvG+QiHfp/YRAa4t2vLrDf4bZy3pIBG/TWdR8YZEFj6l9dsxHdjH20RPFd6Zhd/pIPm7d+/Kpl90X3iNbgti6B51o62"
    "xjsdBi9KW1hd9flffrpjEV4XeXTLcKTD7RCzSHKONyJ2+zYzLgJO8dqeVaaB1JzNRMNfr419tEWw7u50/qiVBiwkS1o1My9UOSKn"
    "fZ51ERZM3wUYiaXBBTH5d8r/eSHpf/+QZRFG87VmDH6nAgej/7mJHk/UMpCkyci5CA9cN5+DzlSYaPQtqo7w3Hi/bxF+juvt0LVJ"
    "BcuJpF18XJ7o+r+F+EWo9Lo7nPguBTaviG16fd9jY/90EbZZ5HokKqXA2ouVrIqaRxvv9S/C8JKp21+bZHilc8J/F+0jtJs43qW+"
    "CDTJJWbnBv+vhTMNqzEN43ibEQadSMWJDuGKZCs0Zf7HtA5FpyzZo4x9mSwjc96zqLgk9HY67WQZTVLUVZNIPdlDx1qiUbZSoqmz"
    "tC/mvKf3/Xh/eJb7ua/7w3v/f/8z8JxyL3t5kZQ0M/L5rUq4LkvI8319GkWfdx5M+1XK8jvaPOyY7D/c4DQm5LRsSayXsHyiEnmd"
    "eSXhs1OQ6O2aOSBC0j9nuaDExSjjhTtCklEdtHu7nYOE5RSUyJxwXOHKTUbjvOQK2EqIZwhDaClxc+quqUtfJOHlypkr3gyVEEUZ"
    "8ymhNOJaFC1MwmUnGX9WpphMPTrqzZN2JcYc4AjLDiQC1+518gaJiUhbtps7lbgh/vuZ97pEnBI0yA0ficizDcU39bqVmBuQYVW1"
    "JhGcF46Vxtp4f/0ocS4qx2KATyKyBc68wjwRKdZm33+ACo3nOo6W2yQidYHnxNp4EWGmQZdGqFBiEVU+uioBfubeXOMDIqJLv6MK"
    "nE2vfLb6JGBsMG+IM19EghgcP0AF69yRFScq4hHpL8vOGigia3fqyGC4Lb7RZrktHu+TUkruXKNI1lbGAUIFQcOXk89mxmNggXma"
    "ZTRFCsZGfBUUqLBlyg7svR2Hk8/tjb7sochVxqZCoYKJU5CZLCYOxcGXagK18X4/BBUsT33lfdochw1un2q/R1CEoY4zu1T4ZvvS"
    "wW5+HGwE+uufUhTLBauxTc6zireKw2ChwlaxTrvvVQaQUCNL8m+BWY8cZZFnPW87UoRRCb9yUIOzPHtydIMc3/d3coXjKZaPUOOn"
    "OgOB8R05/Dk2G+3HUGQMYzshVcPl1kT3sENyXJ+0sH56s5A0nXGxK09SY+Ebp13jlsoxzc3/luCdkBjoHliN+AfDCqJM5fAoHW/X"
    "XC0kFYw81liDIUPT286/iMXKlj3unsVC1m9BgydJnpfcomOR6+64YnS+kOUvNHh4qKRtkX8sjh7Xe3SlVEh04RINjlSWRyZZx8LP"
    "rOWVd6WQPD7nnq/u1eBxY/0i41YZRpgFbdrbJGS5mFbU1Bfae9fIUPpbutfOWiH5QQeKt+Jt4j7FwQwZHic5L63tFhId5l7citZ9"
    "vgPe/iFD76PhvreMKJKhzc5GkzYMLhOEKrxk8IrUp/q0+elh0raxDRzLE4ouaxnmbXKpWD2TYv062nE8XXFs08sYOBltjmtxoFgd"
    "dTtOzHKuLvkzBnV/KeIWnKaIrQ786ECFPvd1km8MkttdP3+pochE3UE7oMqt85g1JwYarysiDkTEalWw87slneA6Z83d30ujXHkz"
    "T5wpIv9pq3ndjU6op9fxMt7RsEiVj+sxERMdFWzThcEO9fH3HtAQmjinNbmJ2T7QBfOG7gU56TQW13AifxSJ2b7dBdMPsb9POEEj"
    "sDDVzrlXTFLuWmeHbOlGgLt/1pBQGpC3GQ7kSvrnFJXd0BR6zA0NpvFzWqmf1ENCdJjyyB50ZoWX1S+n8YtvgUawQkImz2SU5j2I"
    "KROpZrjSeFUpgS0lId46EL0HHbXfGu/OoLH1qrg5pUpCPoMhXHsxScV9MseexkXL69ZnP0qIbpngXlywCayqGUMj/fnJx/qWUvYd"
    "e1Hv0/To6AgaayIKA+x8pISpwkxuH1pcusEZRkNpYW5yLEpKdNcV9eFBzO4lfgY0ljWEpbUUSNnz9CHSc9nTqK5o7DDaf5xXJWX9"
    "Fr5jvrXgaUJdNCbFmI6qWHqY5VL1+HopVunX3keDPzXEOOfKYZbX1uMHXls/oeNLNIzOP98wxz2M6Mo/X4+/xqLgfq52/ZCQ7M8d"
    "0WFEt8w0fX7JvPxBfSNpOEo5pvE9Yaz+UJ8/7tTKwJezaZwOzdckHA4nzG1TRxvwqz/OmbhqLY3g15U8l+fhRIcLDDbkz324/W7b"
    "ZRqrn8S2vF4bQZiuNDbCkL9i5LNqURGNjA81/4y6GNH/X13PiH+/M7mUqqDRdNJJdt74CPkf/mzkfA=="
)),
    "CMD3": ((209, 4), (
    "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"
)),
    "BABAR09_EDGES": ((338,), (
    "eNot1Hlo12UcB/A51xoiIjLMrKzMyhgiMSSGyPtXtqzWbYiIhMgIke5yWpkRIUNEZEinmS2zMkJEREbEsHtdZm1rzmvf+z5+59x0"
    "s77P5/f+/rm99zzP53ituVl9/Rg68MKyaUP9eL3x8Ar9tQHcuD18vGfeIH6oLFy7+/tBPC3fv5hWDUKlGg8P4YmeeVnyNEZVrHIa"
    "H36gvmEsk+AZqNQK/QzkuO1ncYeKLTyHP/9Q3zm8KMHzkGsbL0CO67kAia0dQY18Gr4q/PPw+pkanjQP7v3xJg1XBrb4t92p4cuf"
    "2+7acbfGd2iYOKSCGj7PUkde0vDYrveem/W2hkvbNn77yh4Nn6nXH9DwyPqZq1uOaRhbqQ7U8Gnr8dLkgIaHstPW2Rrr0fDJ3MXn"
    "F9TreHB6bVPnbB3lSXWxjo/TL7KbddxfLRBF9bzVOj5S127QcZ86bouOvIrt0NkXHffufMa9fEhHshVLnvpGx/vZ6078puOedfap"
    "+Wd1RKpNoY53l6ugDpV6YLqBrNiGr683sGdO3aoZiwz210B2WFawga5YHWhg6cijWcUG1Gnj2wxIG3cbaDnW19G734C074gBacsJ"
    "A1LuKYNzMiDPKxjVa2tNyHGzTEhsvglZl2YTWVPeeme5ic7ZwycvrjShXrem3UR2adZok/M2sViCJiR10ERWbHfrcROLju7LOmhy"
    "70xkh2VXm2iSA00MqvE2WHhTjW2Oxb2x0K/a3GLhDXmhhdvlYgt/q3I3WtxfC7eq5+208Je6dq+FV6WBFm6RB1rcPwube/dnE7Zw"
    "cza1rtjC791qESxskkbbdGDj1w4VtPHyBtVpGzesac9abeOXNukg99jGdVKwjZ/UGnTZeF6Nt9vGtWpsR216svGsDM7GNdIYG9+p"
    "tpRsSLl1Dj04kOctcCDXLnEgx7U6kNgqhy4dqG3u63CgptbU6aBdFsHBDGm0Q1cOZO37HMg6DzuQNfUdyPqNO/TtQtZlrgtZgyYX"
    "Mt6lLmRsbS59uqivDg7Svq0upC27XEi5+1z+n3Ahz+t1IdeedCHHjbiQWOrSuUfnHp17dO7RuUfnHp17dO7RuUfnHp17dO7RuUfn"
    "Hp17dO7RuU/nPp37dO7TuU/nPp37dO7TuU/nPp37dO7TuU/nPp37dO7TeUDnAZ0HdB7QeUDnAZ0HdB7QeUDnAZ0HdB7QeUDnAZ0H"
    "dB7SeUjnIZ2HdB7SeUjnIZ2HdB7SeUjnIZ2HdB7SeUjnIZ2HdB7ReUTnEZ1HdB7ReUTnEZ1HdB7ReUTnEZ1HdB7ReUTnEZ1HdB7T"
    "eUznMZ3HdB7TeUznMZ3HdB7TeUznMZ3HdB7TeUznMZ0ndJ7QeULnCZ0ndJ7QeULnCZ0ndJ7QeULnCZ0ndJ7QeULnCZ2ndJ7SeUrn"
    "KZ2ndJ7SeUrnKZ2ndJ7SeUrnKZ2ndJ7SeUrnec45T895zjNPt3nOLU+fec6nQIcFzqFAbwX2u0BXBfa1SD9F9q9IJ0X2qUgPRfaj"
    "xL0vse4S97vE+krc4xLrKLOOMusos44y6yizjjLrKLOOCuuosI4K66iwjgrrqLCOUdYxyjpG+c6LfMcY7xnjOePMXWLuMnMTzE0w"
    "N8ncFeb+Y64mV/15Ta6ar8lVfz8lV/27KblqrJa5WuZqmZvK3FTm6vj7Ov78Kv5dPfNXM9eQ+x8DJUwq"
)),
    "BABAR09_DATA": ((337, 2), (
    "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"
)),
    "KLOE_COMB_XS": ((85, 3), (
    "eNo9VVlIVFEYFkIoo6TRijJHyTHHqZfQhwjkHOqhiDZNaZuKFCXDtbRlTMpqKitRHF+M6iEr6sUSiSQoaqTNNjXXLHV01NkURacg"
    "JPOe78P7crn3/uf7/2/5ZxyW0Notjhei0W80l9/bIpMa9FZvS6TMTwjqrMl7KW5Vz16PE6VD1RlkgLpeC60scX4y6saj5VZV8EYU"
    "aWUrk6V2OuH6Gllu14DtYra6QT+UIjPUFSO1z0GdjcBp2C/jtKveKCNU4VuhzjeZ+X4tz70DzoPDPG+Ss91mG78XZq3RzSNS4W2I"
    "lb+1rv4PmGdbKnDi1skEAAv1PZDv601S4Vo/CYWbmyoVnjlWfvmsLqHBWJLTiBsj1XPoV9TvSmedkee+CfBIB//gGOia2Aw9l2Rw"
    "7mjiNWP+7ZlS+bApRqq66hYRq304lkn+0Zy/Fe9dx8krmv60Aic+S/o0Ol4DeX0Xar7b2VLp8dcg1XljG95X5VA3A3m0CdVucS7q"
    "HkUxD+3QYSqXc0RRhw7gXMhn39XAa+gQ9zWbQk5yTh316RTqVlNAHfTMVZdQPLoLyVcn1fmaLqGO3zhNPjrmrRt5WHSWzzr270bf"
    "iCLmaQVz+AM4YcXkH8K5esDr0XnoYwlhvnow57wSzh3C7z+Bs+MicULZ5xd8D7hMHSPgp/0XcnjXSj568uvF3q25yudI7E1QH+av"
    "KyWv5dSpDzjTN5CP7vXs3495Ppbx2cQ5+1G/umJOB8zVj9x2VSB/hZH87sDeBVXS3zD67sC+9FYyx2Hk5YBf2Tbm1sA8DCA/S6uo"
    "+yryGxAKzm8jr3DmZAA6zNjYN5w6DMJfl426GejDIHjF2dCvykh9BjFnfRl8nYxnrpzYF30p90pHHk70zbnGOZewjxP4vVe4n8t4"
    "dwrVZ6OVugSTxxD8Sr/EORayzxDqm0rmcot8DoFX3AX6tIy8h4XCPVfM+kDONQy/Ji18P4/7Pox9N55h3wXM8wj4bj9F3ACeG4E+"
    "hQXE/QfczhH4WHeC+s7gvNGFvQjNZ26moYvFhbspl/3+YP8/u8DrThb9m+HvoFsovTOPU/cp8MxzIw/WY8yTH37Y3ZjHnUF9JziH"
    "B7namU5fx/Gc4QGP52n0ZYL/Kx702Z3K/I0x316hfAg7Snw3dDR74derI/TbhedaL/ar8RD98gn094Fv+0Hq6QHPRB/02XiAONPI"
    "R40P8z7cR/8G4IffB/zNe5kPh8Bco5jXk0J/R/D/UT0KXk+T6Vcf+HhHgfdsD/1yQt+EMfyOPUni/E7xHx3yrN8="
)),
    "KLOE_COMB_FF": ((85, 3), (
    "eNpdVD1MU1EYbSRBA0b5KRAIAUFR0CBBVPxr7kVsdMWZxZgYEx0wbhpH4sjiojEOlsWFOJhYjRgEsUQLUn5a/ulrS1toIS4YoyGx"
    "757zvqFv6G3Pu/f7zjnfubUeuYeuWx9VxNfnKYr84zqrHuQ+fX3D6qa/rj/T49Id5plVLvOMcHXpG5ZdIKSwflH1ud3+uj01aJfx"
    "TauB0d3m3oFRNWaWPZ6bZp8xNRm0H5d2cJwfZ999OttjfwmpO+b5psCjQDv1c+RzjQPqxXP7KdDmmH9K/bbb7U4o/C4UnkaW5zvr"
    "FUod07b/hzKvi/YLH/ALks8Bqe82jafIt1j29xrBP8mzWMPHSZ536h3ULWZjkDynybNE6kNPiHxKZT/4z7BemdQ38qwZ9dgQKxcc"
    "umbpv1tw1JsjnwrB8XuOdSqlL97Ps16V4PAhzHo1gkNHmPpqiX+iPxHOv15DX4C5WKCfDbIf81mA7uFG+vOZeVukH8cER14Woffq"
    "cQ0dX5nDJeLNsh9zWka9wEnmYYT8lqHjQqvgqLeC/CTbmE8n96vw6W27+ADfV+HP3Q6NOTn5W0OfqnPiP/xYhx8jnRrnx5nzdfK/"
    "RD5R+h6lr1c0/F4gzyj1KY28THC+Ueh9qvPunYVzf7uEJ3hZyGN1d54uC/786dY4P888xDj3a6ILemPIT5NXco41hjk+8Qof+BBH"
    "n9dejfNh6ozTNy95LtGfOPTd76I/aeYqAR2/POIn/EgwPx7JCc4l0Ofl5bx7muDcL/L/cIw53ED/nU7JCe7vBv0/LzlHXog/PJt3"
    "r5PgFToj+Uduk+B1u12j7gfe9yTvY5v0Rb8U/W6lrnfcl2J+TgmOnKfA/3SL4OifJq8TgmNNQ8e9Js5xiLlKw7eVo7Ifudhk/0bZ"
    "j1xscp4NgmM+m9B36wj1vmGutvi+TnDodPBawVFvi3OrIZ9B5irD/tWCg0eGOqoER64y5F8pOHKVpT8VgiNXWc7Bzbm/Z66y9LWc"
    "el+Rn1OnTHDkapv1SqU+9G2TTwnxZ8zVNvkeljqou8M6hwT/D9OJqzU="
)),
    "KLOE_COMB_COV": (85, (
    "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"
)),
    "KLOE08_XS": ((60, 3), (
    "eNo9lHtMVFcQxq1B6yuWy27xhbSxRWtMQ5SYxhAyX1stRa0vfBBKLUVqCVXqA1GxqEi3lPisi22tGmPwURtDWmuUGEsotWp91agI"
    "CyK77C4L7C4KPhAR4z0zx57/7r1zZ+b75jenLNLmn112i5b6uo+2J63EByfv99x8bCBle+XDt1KqaYjjamdiVzbWWUvjXU8M9OJT"
    "Qx+6cq2lY3IwIy00adIJAweXxQ2oLqmhf3PK9w//czUeJ7oP7ZlsgOPiHWS+ja6fsRbDQuYPfnuCgcDsMrOyg2LUWbsOT9Znnsm2"
    "GOCy22tJhR0vyIP32qi6rmeh4LiYOvrr4oEpJ4MbwN9HGqguUYXrKKyg4uKByHyoNnOthvSbe5s6rn+UFrppE/J3vb95yRcGXlNy"
    "I+uln7hvcHzf3SPnLhn4W5WtrKdLZvr7J2wYM77fsYhaA4v53KEfzN99iwrRVyUKGBjAhRuo7WuauPByEcYVhjuurg4Dly9toKmD"
    "eo8rTNkiOr+0YCwb6qQR0fVv9n11G94pejfVO8ui+3RK/Ngd2k8LrlxWx0lK5r67O2C+vJBTbtH9u+i9VNOZ8J1arxXLlf3LXKTG"
    "5XbuxMLTCWZGq9blorou0+B0Oxpmbv0xK8yq/2skbmt0MVT2/cOtWm8jqXbCO+xgnw5aUMacNJLS02dIMZTczkSL9sFNZ7LtQ0Ne"
    "KQbz4g7T/LhlLuV2meP6F/64iWVEbQFzd32g5soj/vQvAn+39cccLuwh1pH3HY5FJKfHNvTTvHno/DTTyapvdb2X8UjJfeihyea4"
    "uifZdHwfzaGX8sxxnc4qAPc1JQQ/71bHS8r1CxX52v/emk8vbTCxtI/YCIVDcvpLYJvjmqT/pXnIZOG9NLdN9FOWmbktF8xLdw9x"
    "WVcT8fiMNeD9iO4W7mN8wnlCDvaeff23FRldktfmk/hV2cKtr5OEcx/xWE+tQMb3QZO8RyRcNYsP4csRywN+QMJVM7FPb3yldXWQ"
    "cNUs8y1aAt6PpHYSrlqIdSzIxLOba1pGj79HwlUL/dpuBm7M0PMNyjwqW5gH23+Lwb4mBEi4aiXl+syEz8H2zG8l4aqV1NPg3xfh"
    "6VGVsJmEq1bifZua9r+/wpWf+B6J+Ezuk7Me4TXFTyuVAac+BY8l1k3ClV/uhz8+0fNzkXAVIMbsn48RxQvsJOFKv49KBq/ZkTvi"
    "V0mAOGxvkt7D2yRcBWi6WtyJC6C2qKCiVu7B+KDcn7XztM81JFwFZS8OzwX77bglfvmD9KDHNPhwInhuqVUkutuoStn+yxw99xv0"
    "HMqkneM="
)),
    "KLOE10_XS": ((75, 3), (
    "eNo9lX1MlXUUx0WhDMWR3jkx0HjuvSC0cgyZa82d00h7QcvCMStlgldlaCAv4h1BxhgYFFN2tcwyJU2DmXPOMWZAyJtMEhFQQUK4"
    "vL+oRSiiqOv3O+fQ88+z57m/53fO93s+3991pprOvO28AJEX3p09/ZVVmPdd3NxM9MGEFe43j+8sg6oHSzbsK1qLfY1G+6NyX5xG"
    "VwVs0i9cwlF9nGq6Z+A7Tr3RRV4fGM7r0IL7KvWLSl7/aB1CiKq02opqc1WhCuZmVlwuKFuPJYuyRj60++FidStZVAO6q9TqT7Hn"
    "lx+qXz4bgFvpqoUf1VPirxvxSeFo05ruJVz/zCVYVTz2tOVQJJYfXbi0w+aP47rqgzquWxOFStze+R8HIslacRny76ZBSG4Uvkc/"
    "BCCVzaqHXY4FrhGPo3BPbGmyo9Ufr/xJF3i5Rsx59XY0BusryQ+pP1MDqI/bGpptSDpW+uMGEnwV6gtWFo8V2rjvk1b8iAQ2wj+n"
    "asOWH9nyvz/cZyPosnOuxODZxJj8u6VWPPy9vq7Bz2qbp3diUFU/d+Rvs/TfBN+Gfr1jYHssJqnlaX+Ykex3NnGfxdt5XbpZdDVD"
    "tOf61897f4autJEZA6jRFn5visOcN5VT3YbobeE+8+Pwjc4PFBKG8HCd/bfHo5b9cJ4hPtwAkg0JqLerG/fleZbcYK7qE1F3fyrb"
    "EH9u8v7ByfiJTVXwMISrVlinB569C68pWr4INPCExuR4K5Dv9bvxmBqvpXaKtzYgDhrsPHeLgXe03JE2IB1FqTIXQzi8BaTbloan"
    "vXVlX55ncDtofOy/7eH1WYbw2Q7EgVsG8+Nl4Ock+C+e+2gGqilMFo76CrcdQONJzsTd1JAvUh4qO4D8upSF/kEzT3sfNoTn23BR"
    "dVdcmI1rdfBCDaTv3TvhkIphRXsO0j3XLJx3AsVoIhcnwpVRb03NsQvIvll5nK9vzNJnF3MVsF84tMh8uzhfBfv5ebVF+ndCjRpv"
    "zGQ+++Bmlbk7QcvZOMPBHMZbRZcTiJsyB57UMU20Cg/doN29+tCBpG/MInq7QY/3mP8B0WMRTrp5n9cO8Lw3W8SHHuiwPJdxsMKB"
    "NMYUs/DTA/dUfCNrHKgoiS1dNuVPD5AvHnnsT7WPcNXLfE7PQRsBvVDy2Mt5CftKePAS3nqB6vns5fkmLJCc9sL5upTyo4uzkM4b"
    "+3zhsA/Il6BMpH6rTJLfPu6nOQM1/rVh84TPPqA4Z37J/d9/UXLdz3M5kY7v62Au8xRu+4Hsu5WKlPtJD8l7P9B32+z4k95++Szh"
    "eQDoOA9J4X5CX5BzYADI1jXJcq4+L5wP8DmckCh9uAlXg/CsxT7k17cTX1qqd5ohXA1yXY94JP/OuQhXg+zz7zvEn2nC1RDXTYrl"
    "HLU9A+ZqiP2PiJF5POH/j8ohSNcgu2zDIhXvaM/H7ItpmH3w2yLvJ/h56zD3mb+Z+Z89DszVMHMVGI3X1c9BM+9zPt1HuO7wJtH7"
    "L/wHoI83eQ=="
)),
    "KLOE12_XS": ((60, 3), (
    "eNotlHtM01cUxx2iU+ODECT4qlAZRdAwRKpGyTnGLahkMtQhIYQp6RwiIoKCIrohIjZIUIrB7p3hCzOIMcY0xhgf87VNQ8TwkFUo"
    "bSmlLfUBmj003nvOvf/88vvd373f+/2ezz0WTZUnzdIB1sjxFSd7inB+Vt2t0fMalI/orE4YLofE7KFivPLq7ZO9bg2OodEF9N/x"
    "PXiqILjyxh/heLowaVJnUxfkBGUsu5xeiid8YqFGi6ttZSGtyd3woOT6zzNb9mFvam1jwWMtetMsQrkbPhevwcVluMcUFpj+KAJJ"
    "tu4prJ0cEFs9XI7Vod2P3rTPwwQaPXzOum8w4mJR7omWSOxsksI9cFsuK6ngfWN1uF+o2sr+Bl38hN9mlx9CemZG41xpV2OFwPSp"
    "Cy8tPYz2M9//Hl4Yg7T+lhXk5x+th9X7fNxK4xlcePH4s5yoapSyvhULcBIJ97LfZCP+5D93N2VJHErVkNZeqMl3/de8pgbzru02"
    "hZ3+mHON7oPL90UQs2tVLvHqnH3wXC7vq8M74UIhbRE+/EuOPjgvPk+8fpzPGZSgzm8DmUtpQj2KNFbVLFiMu2T8hTYQ1br64FI9"
    "57IpUfmwAeW13YQy7spwPZJsSD/Eyo1WNaCsRlqXXvnthwA5kdqAczINy3v9ep639MN3ZrN5RmgD5soCf6FXOdjhE2m41cT+1+kV"
    "P3aYFWeNPGI2MQ/ZiSofO5D9pmOKn4WKKwftb75pROLidgyuJ2GHtLVmcvtRfC3tJEYr3hxA77nVuFEGtFnH86MOEFX0n+uo4hwa"
    "P1J5O+GsiPHitkqUZbt/RYukZ3YC1XXHIaQ6t0UoPp3wTlAfte5b7PnnYN61EQ1SzEkDQMfSHsB7KUuMKzfPUtwOAK1L2q/WhyHJ"
    "2gaA7s+fpexr7HTFs4s5jC9R/kOQylvlgmIZsGk3is2dbdpgxbkLBMSG5dOKUXJhvBmkuBoE4qVkl/I/RXE1CPPkwW8UoMQk3zVR"
    "cTUI/zcLo6+3Mz/5Hyqu3EB1PZCn6jROceUG6dIZuI3vnW+s4srN/SH0a6T5tg8UV0MgsQ+s/0rVfYziaoh4Ns4xcB8Ifss5Woag"
    "VLSHuOYclcO/wFx54AdRrqLFW5CeuW+AufKAvM2Gpi85z8oR4PN6gOo8Nxt//VQm/hJ4Py8IilNrdVn4y0wB5PgXwFx5ga9xpsrd"
    "D8yVF0TX2WA/k4HUD/we5mzUyzoFm5B8X3WzXrIPBJ0Bsbp0pDZjcDHHZh9QfC0bcUS2zygn8+HxAfHk2ICsY+f/koZhp7wOFeuR"
    "+oHRBu8Bq6Sblw=="
)),
    "KLOE195_STAT": (195, (
    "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"
)),
    "KLOE195_SYST": (195, (
    "eNoUmXc4lf8fxu2993aOYxx77/HcVtlKSmU0qFBKykgRQlEhIUmiUEaUjEp8KSWlVIiUZGWEjEgov/P767muc53zuZ7nc+73fb/u"
    "z1OecH3MLYuKE2Q5WJipgN+1rozpuQrIIz0fMkXV8MLab3dzqRpW7Ax4p5k10KezmLOeqQUd411Tfzy14fx4R83dt9pY7k2/FJyk"
    "gzyHyYEMf12IZPPK9errY+shI9Ha1waQTVNmpXM3wtUdJYpj3sbYqzpZUWpvinydLa5eFFME/JqMPffABDIKTwcunjXHqaSuzz22"
    "gMSauuUaNxDEvi0ipgLgv+CamDJOQI5gybooDdSob78g9w5o9N4+cM/VAo2bjw7ErBmAlezl02yqh0dGfl9cafdzqpAkOpegjUPt"
    "WMx21cTEwNxryowajt0VmvsUooKMCaFLZ4WVINpu89/4TgXsft6iPuImjwfHnJZyr5JxZegfnFZICDgcsTmaUQY7fjitNvlKwjjD"
    "ueBYohjevN459HSTKPINk2ojvgvhzey3QqN+AWRefGMZUMePCr6q4mtC/Aj/oOK5Z5oX3fKmh10FuPDjDsF51YwL1OI2Y/YVdjzN"
    "CCsa92ODt8J8iepRFiRpdL/VEWaG6Jhj/oMIJvyt3x8utMCAkk5Dcr4mA/Y0FVslHqBHyrtlg9dpdDi7vKMiO22d2HvMK1hq+h/x"
    "+752WJaeEOYD9E6v9kniYx7ToqmxNA4+v1bmqysJpoLiMtvLkthucodOwkwGwklllLnbsgi0lR0/XyyLnr1Xt/SVymDWREwo7iUJ"
    "udNnlqjOskio3cZdvU8GWYHTQdecZODSunehslsWWwbz1V7KyCCaj7jDKyaDouP+HsNnSDigX+WS9EoWytu+bBlSJKF9q59yFkjw"
    "zsj4zOtHwvW65pu5NiRMfj19s+25LF72eG7iPyaL+u3pQauXSTA0zjj1bA8ZJmivfrRGxkMeK8k/YXLIfp8hkVZOgeORe2sP2yjQ"
    "9a+7uJwsj8if8wE3FBTw9nu5Xf1HRazQJTB8f62EtKX9p8a9qBDh3vK7sUoZmtK6E1zcalhMFe61jVeDVn7eFsZ+TVwW2iY77aoF"
    "0gszpX8yWpjsokTgozb2z4iQftno4O4VhQ2SFbrYc3co0aRJD9dcHKqOx+pDX4+y1bNeH6sr1r0bZvTRePnWvPcffexucnrJl6QP"
    "80Vu2bgcfcQ/p7/N81YTv/7wUMVCVcF3MuRFTqMKAv+2ExfOKiPnP8eM+EAl7LjP5sjmpYABpfJ85x8UZCo6qEmdk0NVkUBD9gMS"
    "1DsMpg74ysDZnlp1pF4Sy+s3enK3iWPseVb5BYiC7Bgdn6ErjNYDhnsdTwnCoPmMZ/UiP1YIYmHlDh/WBaRjmp7woO54kFvZFi78"
    "Pi227vmWA+Jyt3rWi9nwrjied72dBeWCU8JzCsy4tdFQL+02I8TdegxKZAUR4undviQohMFKMuu7TcK4UGnccOGpKKSTzhi+c5DA"
    "ox82b66mSuCCYT0LqYEXdY29p8s6+OG+0+dspqMgxoxqW+4mCGDsEZ2S2EtBRMoH2Jj9FcLfqbtSLIyiKNd1a1dxF0dmspJnyj5x"
    "vG/ZnftnvwT0lI1cas5KQSHxjc15NWkwHaKLUU6TQVfXS5JHMAlsu3y5ZV1IYEj5mk7/ggSHhJRM2QASfu4e+6qWT8K9neENHxxo"
    "es5v4wvjp31/t/OmiPeiiPHJpEuYEEJYaTcnuVQQ5FlOd4XzAjgUd0Sd4ysfHv63BX00Q9oWICPj2sAJc47bHtlKbAgPV4tmn2aG"
    "dEmNvtUSI+4JXXUaPkKPve8e7si2pkNPc5z7E4+/RO9r68d8GqvE8TsbuZsNlgnJmbzilM2LhH6zwudTexeIL1u6H57kmid+BCnx"
    "cXHNEdvfnN/lQz9LzJZtFDufPEUoNm1wund9kjCJ83367944UcgWnpAh/J2I9md7fbJihMhM42nmuT9MiFEYfsz0DhIhFNW2s0OD"
    "hHuZaXdf9wARtud9j6j1V8ItvZt9JPcLUVg4rdqp85k4d6lxtFulj/Cqv1OU97KXsGgRWf9FUUNcR1N5I20u6uZicqyG1UGi33nu"
    "5HUNpPTuNLy/qom9HjpvOhu0cZWyL+RprA7+9ij6vGHTBf2dimOejbq4i/cdrx7pYQiDvLdaDdB45Jy82xkjxGv4thuuG4NIXqi7"
    "aGyKNp9rehrHzHG0aOblbgtzHLc1FGI6YQbSSN7qhzoCp/609fFnWmKLesTvsM2W2NBg6ya7bgnWp/tXU6mWuPrlqNYx2ufH6kj1"
    "k3pWWLt/wUHYjJYLWuXOFyeMUMT8iT92Uh/BiZp1unT6KCkPrS4e0kHffpvf39a14Kk78MTjmCYafkdGtr1Qw8zA4/ilVSo47l3g"
    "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"
)),
    "BESIII_EDGES": ((61,), (
    "eNotzytwAkEQhGE0+jRY0KeplsQSjUYTGzQaDZZoNDpY0Kepfe+sJTrMVLf+a3a/vtc5rA+/r9naYS+r62TvcFk+v7uLw3DeLsaD"
    "w8jmMbfQ4/Ndycpj12np8aPZ2eNx13n8zTT0mNrBgA89twz40mwbcDrqAm4vDQOaPisBdq6LsGwRsbFF2PcOEfbsNcLOPSMsGycY"
    "o090JDoSHYmOREemI9OR6ch0ZDoyHZmOQkeho9BR6Ch0FDoqHZWOSkelo9JR6RA6hA6hQ+gQOoSORkejo9HR6Gh0NPwDQGXzng=="
)),
    "BESIII_DATA": ((60, 2), (
    "eNo9U71LQnEUNZBoaisS6VOxtA8sy9TIfvhFUGvQWEPRYJAfiYah5EuypCzfUtAUBM1Bk0F/gNJQS7VEgVvRGNRQz3Peu8vh3HPu"
    "/d3f+91Xq/6HPirOTpUwAq0x8k5RU/RqXKw2okfolGhJkPcKhxI/Ku9D3XKS9Sb4syn2MSN/tYW8zgJcTNPfj34v29St6NueYX8b"
    "9IcM0DHI87PUh1E3u8N6O/q2SfBdjyKvlzgP+avKx+C7yHOecejpPd7DCd/jPs6ru4CfB5zHA95aZL0HfvkQOD8NvVjifAL4XaJf"
    "AJuOOY9AX+MJ8gYf/M8q9wMny+h76Yf/tgyMBZD/ol4PwH8ks38Qvg+Z3y8E/V7mfUPAisz5Qqh7K4M/BaF3lZAv+pBfKPC+XvDz"
    "Auu9yHeQG7w4/z3P95kCzuxyXjf8FYnzuFEXybHepb03/E6iug8TwOYM7+sAt3DfDHzvuRT9dvjiSW1/GnCXIB9BnXuT/iHkl2LU"
    "bZw3wn0Y4P+yoe079n+d38OMPjdh6mZimPOa0Ce3pv1vjfzvCuu7xR9PK2yg"
)),
    "BESIII_STAT": (60, (
    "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"
    "PK+Q+Qm4vZVLPrJlhsXeMwiageKT/BRZKS2o26+qnGOthpTAs6951hvh5Z3heWaXKXhHI65BAN4zUwl5cSsmEvR23haHT35wcJYc"
    "BMMsTn7IDkl7q3WdPsYmLF+e2icJIx86I5bzC0DVKkqf7YgEhi5KCp3yl8Ttm1e2ZW56zhprvGZVeEESbEiD0y0cXjvv2ypF8wc2"
    "ftpbg7ZQg6zfGWmsciWNL31kzzdbbfz4XbCaL14EP90z4+XKE4Lush/2o3HSwL6uBYLwuJcglqfCgVzXP/cPBPMQjyDppzb/53+6"
    "OPmf2NjHVnNk+6W7NZEdb6rlAjJeTuUTg5H45Ephw8+sWwScydWEwdcBKyUU8eXko+YMgK2r+IzwUsjRnwvemmJ7eP1drvPyyN4D"
    "wiRrxoW+6KKXGF5TN6A8kFgG5Bp4bqM7sPn3Q32InxR4sv4qBfdovRoI8DPAu9rPdp3xonD2lDlKnNwVNYiT437sDtQiV9PTMcbg"
    "RR7YBQrqkYbOjCmy+fOgPifHIBz0f/3rBtPGtsFr36rDn8ddx4MTDZC0KdK5acjWFbWLOXhqAaCZbDf75I0GZA9wzWSNKKEfaYAt"
    "9QPyazDlu504+6RJUxh4SgCOrB+QXy/rXuEMxJQQ85bxgf8BBEnKLg=="
)),
    "SND20": ((36, 4), (
    "eNpbr/qked7ZB/azZoKAoIMxGFyG8nfazzmisKEo46E9AxiIOEDET8Llb8aX+cuJPYLKi2Ho3yHX+jpwxyP7s2dAQAJDfsbdye2t"
    "UY+hfAUM8238Lk6M+ffYPg0MlDH0y/A+0J2w4Ik9RFwDQ/9dFbbGqc5PoXw9B5g4jJ5vo3Nl1rOnEPc3GKOZf9K+/rdVwbmOZ1D7"
    "LTHkHYUTD1/Wfg7hSzrC5WH0HnV+7q3LnkP83+MMdx9M3q4yYoXp2ecQ85e5YOjfwPy8R+Ptc2j4ujpA6AdweRaQNO8LiP03XTDk"
    "I04ZHdmo9wKi/4Ar1P6b9jD6VMjBFUv8oPpnukHtfwyXl7NId8nMh+p3cEML35v2pmetgTEE1S+JKX/s36bqTxteQNzzGSb/Ei7/"
    "BxS8l2D63THsn+kj2uP1Cmp/A6b5qtP/T6j7/QISfmquDpB4egb3/wIpfWASgNon6Qz3P0x+shWjbwvvS2j4OmHEzxLGPaxCIlD9"
    "Nx0w9FdWLdVxlnlpD7UWQ145pwKoAiqfZofm/pPQ9PkSon6zPUb87czm/LkgHSZvh5H+vOY2qB1qewnNX7Zo8XvS/l2NvWncLlh4"
    "22DIK3tVN+v7vILqN8Nw30sPvf+Kf19Bw88QI3/FeZ9gt539Ghp+WhjyuSDvO7+B+l8FQx4AadoCpA=="
)),
    "CMD2": ((29, 4), (
    "eNo9U2tIFFEUlgpBkVZJIxSyzEJJixLTtvS7WbtGSbguicSKRpHRA9QKyiL6s5RIGRr0UMHF1J62KdZaWvnKYrVVcXfNsLRVd2bX"
    "xw9T6ofUzL23OT9mmHvOPed7nImLk8OF0o6FKENpOAk3enWWtXZUJLb8MEWZEW2QMxMsr9pIWN0gHn9d/vzD7Waw+klMS0/j6RjS"
    "Kac77Mgtj/esD21DSEPqeFHwFGiZJp5IH9LJCKq2lBT39XTD31mTn+TvxqJ8bQEkiR6MIKKgtFaV3Q8fGgIK5ESghtBypwtjeYbE"
    "wDI7MqSxXp3A8Nk0HJ8Hplh3huGwA3UVXevMhQJYXy2hdAxuLMzXRYR8dOCh3K5GYPNDtITCbXDjyNuZlHNVDvzWu2orugRclmG/"
    "0RKGcwzDx28W3dA6kZZQvCd3UgDlnaJV+Nli/NL1VgfnJTAe1zSE6uQdx6nW8+VrVjhgNWlezS8JoDY07VP660bCrhzdbkd16NbR"
    "SF+R8RzYSx7cl+MzbMHqFy8PDuGC1CVzpcjwqVOU+X5nd979+WQQBwKWbb6+WsQJOaYI5+dE1qP4vl2HBvBraeiiuElk+AgI03OY"
    "696P/bShiL5eKQJAqI9GF4p6otVlVhsqZXlPiqC6ViYTet3yHZYJi16dZQPD+x9/Euc3jIDwIH1E8Re2N16RzelRK/MvZb/PTThj"
    "RTL1zcP8z08gzK9+hKU+6673+QTG18N8dG1T9Cmpaypv13Xw/Z1m/rdFEqpzXCd808Yco7ubed8ZvodhhL1f4xZpbcgxP+X7O8v4"
    "9wZzfu9wZ9E3515aLfKosLNcr1V8fgu+/bkqWVwDVWxj1Vz9LO8fpPRP3zHpP1do4udz7P8wqpR8+9/MxmMbqvEPsMezSA=="
)),
    "SND06": ((45, 3), (
    "eNpFU01IlFEUtSyDYRowpxCJajGYIZISYQUz90pORgRSgSsXrcTlVAhia4tWLlqVBUl/O+kHyoW0yBGiVAy1kZx0RjO/58+4KIc2"
    "gn7vnHnzNu9793v33HvOuS9f0973eWtWjveuXRs6VqrjY/5KSzSQep6I/pTBlmxPeLBUsafEXuudE//Uki3R3cNuZEJO+TA1aRnZ"
    "8gH36Bm7pqSAh/z9uu6nr32XsA3My137UaYvEn7FSQHePP8H9LoNfJESuzLSYVdQUW9M8D8jyA8q6s/wnGE/B939vOWbEUsvUK42"
    "3L4gl0GI/Rxy/T9+5K8s9ajQPPUCj8L9sONl4foWiV/p+gHeEvs96viir9/gfS7i+oQfy7xfR5xR6vKH9c86/VFvBTxOqsOBbh70"
    "zzXTxxXievBxIK6oNyOv+pMn3tz2xKYPF+Po16N+xfj/G0sv+5Me/19yfK82Pmi6uezBr3vFOPI96Ho+rvDzh3wbiH/4u+2h/wPN"
    "bt6eVZ3+FSkz1OMi625I18PKfW0hA13fN3FOZuVKcG/t/SMGPrSqFnTEbsArHVMrV2pK/m1Pd5tq4tyJOV8wD4a6xrTg3xNfnk4D"
    "3zpjCn0nOScG/LqiLg6fDHSovqC37CCNc55WxZ7rGxXj95XvapU4DYr5SnJO1lknQt8/IT+xQf2rHD7mJMf3epjz+ZbvJ0f/KxT8"
    "Pkqo7t3Tzdc54pS7OPZN9hty8R0fXfJP"
)),
}

# =============================================================================
# EMBEDDED 2024-2026 PUBLISHED MASS-DEPENDENT RADIATIVE-CORRECTION CURVES
# Decoded directly from published vector PDF figures (verified against major ticks):
#   - arXiv:2607.24642 Fig. 5 (mxx_pr.pdf): NLO dispersive FsQED vs F*sQED
#   - arXiv:2601.19530 Fig. 10 (mxx_pr.pdf) & Fig. 11 (mxx_ratio.pdf): NLOPS vs NLO
#   - arXiv:2409.03469 Fig. 2 (scan.pdf): Energy-scan NLOPS vs NLO (CMD-3 setup)
# =============================================================================
_RC_2024_2026_B64 = (
    "eNrtvV3Lb0t23fdddH16U+8vvosjmQgrcRJdBtGI4AiBSEzsXBl994zfmFW19jl9cDAOwgZt7Ha7ej3rv9aqqlnzZYwx/+Of/at/"
    "/7/8xZ//sYw0/1jaaOXP/sV//LN//Vf/5i/++Ff/Hf/1L/7sX/xv6UfvrY6U6soztVrmLxoapTUNtbV2y4ORmXrRSB5p1b2zh5b+"
    "LJVdVs5jNIbWGEtDY/e6a/Uf7jZ1mX6+jJnS1tBIZenupZS921jca+S0dfu89yyl9uqhrbsn3XnnkhePNcpMun2uLaeSCiO164lS"
    "zmmVPbb/Tu+gu6c1e591dIZ6rrp70hdYPVXfSs/F7XWnXKYfYcy2+ME5Gx+DoZ2nHkkvuNrUf/PQnhrZSTfXO/IMM82lsbVKTTX5"
    "O8zcd9dQ3xqZ/g5TD6UPt6r+Tm/PvWYtWbdf+oRtleZ7Nb7BnlMvudLsHlpFt5/6UqPPxsPPrvfmU+k/9S18r9Gabq8vrJumeK5Z"
    "um42dLO2ZjzXSvq7PXqdGojnWmvo9qOmzsfwvfQ3uqzvqS+6/VxLt9Dt+9CK0N/yXCuXrdt3rY+cm59rlcS36XnVqknzyE66e9s9"
    "6fv6sfT3+jpaFXnu1vxYq/Wiu7e2einZ87N6rbp7y33qG3lkZF2zK7fMy7O/hm6job6HPmE8lR5Od9fa04fO8VRLn0tDuabVVl4M"
    "7crElrX1Fs2PpZsysWWMrjnwY+20mdhS6yxMCkO6SLfXYtK7r/o3v/zZv/7j//H//MM/aCP9If1gmZfKF+UCtsAvZ7TVpvtqXKP6"
    "kneYBaBFXXkGrbE7PPgOXSN6s3wH9fW0itfOep99BvWlmWLdJGsfrDuqV2+tlakvPvgGZ1gLVYutF5a8vtMb1pZObWijJW3p+xAj"
    "6yMNLfZatEXf1VqELJRWCuain9FZZ93a1vqfS9dSvsNNs6j30qN03euM6hG0Z3PnrnX1d7E+tj7NmEzJ+z2tWG3xqe2a9Ortfjmt"
    "7SWro12mZZHTu8eQZdHka5Y15e8e+qJT+6JmTb8e8g6ngY2oS1Nbtb7vG2rbaJLmXPpI6c2VNi2bSJtOX7S2++aaJZmarXnX19Ie"
    "vbOVmVht9Txr/7512doiQx+8VT1nvo+dtVjvY+TzeLJ+G3uxtAW6Plm7w9qR2nlTP82mulfL+LBPZMq0crRCz7AmUC80Su5Nf5HO"
    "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"
)
_RC_TABLES = json.loads(zlib.decompress(base64.b64decode(_RC_2024_2026_B64)).decode("utf-8"))

def _unpack_array(key):
    shape, b64 = _BLOBS[key]
    raw = zlib.decompress(base64.b64decode(b64))
    return np.frombuffer(raw, dtype=np.float64).reshape(shape).copy()

def _unpack_sym(key):
    n, b64 = _BLOBS[key]
    raw = zlib.decompress(base64.b64decode(b64))
    tri = np.frombuffer(raw, dtype=np.float64)
    mat = np.zeros((n, n), dtype=np.float64)
    iu = np.triu_indices(n)
    mat[iu] = tri
    mat[(iu[1], iu[0])] = tri
    return mat

# Unpack embedded tables once at module load
_VP_SUB = _unpack_array("VP_NSK")
_CMD3_RAW = _unpack_array("CMD3")
_BABAR09_EDGES = _unpack_array("BABAR09_EDGES")
_BABAR09_DATA = _unpack_array("BABAR09_DATA")
_KLOE_COMB_XS = _unpack_array("KLOE_COMB_XS")
_KLOE_COMB_FF = _unpack_array("KLOE_COMB_FF")
_KLOE_COMB_COV = _unpack_sym("KLOE_COMB_COV")
_KLOE08_XS = _unpack_array("KLOE08_XS")
_KLOE10_XS = _unpack_array("KLOE10_XS")
_KLOE12_XS = _unpack_array("KLOE12_XS")
_KLOE195_ST = _unpack_sym("KLOE195_STAT")
_KLOE195_SY = _unpack_sym("KLOE195_SYST")
_BESIII_EDGES = _unpack_array("BESIII_EDGES")
_BESIII_DATA = _unpack_array("BESIII_DATA")
_BESIII_STAT = _unpack_sym("BESIII_STAT")
_SND20_RAW = _unpack_array("SND20")
_CMD2_RAW = _unpack_array("CMD2")
_SND06_RAW = _unpack_array("SND06")

# =============================================================================
# QED KERNELS, VP, FSR, AND DISPERSIVE OMNÈS ENGINE
# =============================================================================
def dilog(x):
    return spence(1.0 - x)

def eta_fsr(s):
    """Exact sQED inclusive NLO FSR factor eta_{2pi}(s) (Schwinger 1989 / Gluza et al. 2002)."""
    s = np.asarray(s, dtype=float)
    sig = np.sqrt(1.0 - S_THR / s)
    F = (-4.0 * dilog(sig) + 4.0 * dilog(-sig)
         + 2.0 * np.log(sig) * np.log((1.0 + sig) / (1.0 - sig))
         + 3.0 * dilog((1.0 + sig) / 2.0) - 3.0 * dilog((1.0 - sig) / 2.0)
         + np.pi**2 / 2.0)
    return (3.0 * (1.0 + sig**2) / (2.0 * sig**2)
            - 4.0 * np.log(sig)
            + 6.0 * np.log((1.0 + sig) / 2.0)
            + ((1.0 + sig**2) / sig) * F
            - (1.0 - sig) * (3.0 + 3.0 * sig - 7.0 * sig**2 + 5.0 * sig**3) / (4.0 * sig**3)
              * np.log((1.0 + sig) / (1.0 - sig)))

def K_amu(s):
    """Exact QED kernel K(s) such that a_mu = (1 / 4 pi^3) int ds K(s) sigma^0(s)."""
    s = np.asarray(s, dtype=float)
    b = np.sqrt(1.0 - 4.0 * M_MU**2 / s)
    x = (1.0 - b) / (1.0 + b)
    return (0.5 * x**2 * (2.0 - x**2)
            + ((1.0 + x**2) * (1.0 + x)**2 / x**2) * (np.log(1.0 + x) - x + 0.5 * x**2)
            + ((1.0 + x) / (1.0 - x)) * x**2 * np.log(x))

def vp_nsk(s):
    """NSK v2.9 |1 - Pi(s)|^2 vacuum polarization factor."""
    s = np.asarray(s, dtype=float)
    reP = np.interp(s, _VP_SUB[:, 0], _VP_SUB[:, 1])
    imP = np.interp(s, _VP_SUB[:, 0], _VP_SUB[:, 2])
    return (1.0 - reP)**2 + imP**2

def fpi2_to_bare_fsr(s, fpi2):
    """Convert dressed FSR-excluded |F_pi(s)|^2 to bare FSR-inclusive sigma^0_{pipi(gamma)}(s) [nb]."""
    s = np.asarray(s, dtype=float)
    sig = np.sqrt(1.0 - S_THR / s)
    return ((np.pi * ALPHA**2 / (3.0 * s)) * (sig**3) * fpi2 * HBARC2_NB
            * vp_nsk(s) * (1.0 + (ALPHA / np.pi) * eta_fsr(s)))

# Quadrature grids for exact Omnès dispersion integral
_LAM = 1.69
_S_M = (2.0 * M_K)**2
_xl, _wl = np.polynomial.legendre.leggauss(140)
_xm, _wm = np.polynomial.legendre.leggauss(60)
_xh, _wh = np.polynomial.legendre.leggauss(60)
_S_LOW = 0.5 * (_S_M - S_THR) * _xl + 0.5 * (_S_M + S_THR)
_W_LOW = 0.5 * (_S_M - S_THR) * _wl
_S_MID = 0.5 * (_LAM - _S_M) * _xm + 0.5 * (_LAM + _S_M)
_W_MID = 0.5 * (_LAM - _S_M) * _wm
_U_HI = 0.5 * _xh + 0.5
_WU_HI = 0.5 * _wh
_S_HI = _LAM / _U_HI
_W_HI = _LAM * _WU_HI / (_U_HI**2)
_S_FIN = np.concatenate([_S_LOW, _S_MID])
_W_FIN = np.concatenate([_W_LOW, _W_MID])
_GL5_X, _GL5_W = np.polynomial.legendre.leggauss(5)

def delta11(s, m_rho=0.7736, B0=1.043, B1=0.19, lam1=1.39, lam2=-1.70):
    """Madrid GKPY/Roy P-wave elastic phase shift (arXiv:1102.2183) + CHS asymptotic tail (1810.00007)."""
    s = np.asarray(s, dtype=float)
    s0_conf = 1.05**2
    out = np.zeros_like(s)

    m1 = (s > S_THR) & (s <= _S_M)
    if np.any(m1):
        sm = s[m1]
        sq = np.sqrt(sm)
        k = 0.5 * np.sqrt(sm - S_THR)
        w = (sq - np.sqrt(s0_conf - sm)) / (sq + np.sqrt(s0_conf - sm))
        cotd = (sq / (2.0 * k**3)) * (m_rho**2 - sm) * (2.0 * M_PI**3 / (m_rho**2 * sq) + B0 + B1 * w)
        d = np.arctan2(1.0, cotd)
        out[m1] = np.where(d < 0.0, d + np.pi, d)

    sq_m = np.sqrt(_S_M)
    k_m = 0.5 * np.sqrt(_S_M - S_THR)
    w_m = (sq_m - np.sqrt(s0_conf - _S_M)) / (sq_m + np.sqrt(s0_conf - _S_M))
    cot_m = (sq_m / (2.0 * k_m**3)) * (m_rho**2 - _S_M) * (2.0 * M_PI**3 / (m_rho**2 * sq_m) + B0 + B1 * w_m)
    lam0 = np.arctan2(1.0, cot_m)
    if lam0 < 0.0:
        lam0 += np.pi

    m2 = (s > _S_M) & (s <= _LAM)
    if np.any(m2):
        x = np.sqrt(s[m2]) / sq_m - 1.0
        out[m2] = lam0 + lam1 * x + lam2 * x**2

    x_a = np.sqrt(_LAM) / sq_m - 1.0
    d_a = lam0 + lam1 * x_a + lam2 * x_a**2

    m3 = s > _LAM
    if np.any(m3):
        out[m3] = np.pi + (d_a - np.pi) * 2.0 / (1.0 + (s[m3] / _LAM)**0.75)

    return out

def omnes_eval(s_grid, m_rho=0.7736, B0=1.043, B1=0.19, lam1=1.39, lam2=-1.70):
    """Exact complex Omnès function Omega_1^1(s) on s in (S_THR, _LAM)."""
    s = np.asarray(s_grid, dtype=float)
    d_s = delta11(s, m_rho, B0, B1, lam1, lam2)
    d_fin = delta11(_S_FIN, m_rho, B0, B1, lam1, lam2)
    d_hi = delta11(_S_HI, m_rho, B0, B1, lam1, lam2)

    diff = _S_FIN[None, :] - s[:, None]
    num = d_fin[None, :] - d_s[:, None]
    integrand = np.divide(num, _S_FIN[None, :] * diff, out=np.zeros_like(diff), where=np.abs(diff) > 1e-12)
    I_fin = integrand @ _W_FIN

    # Guard against s <= S_THR (never happens on physical integration grids, prevents log warnings)
    arg = np.maximum((S_THR * (_LAM - s)) / (_LAM * np.maximum(s - S_THR, 1e-15)), 1e-30)
    I_sub = (d_s / s) * np.log(arg)
    I_hi = (d_hi[None, :] / (_S_HI[None, :] * (_S_HI[None, :] - s[:, None]))) @ _W_HI
    re_exp = (s / np.pi) * (I_fin + I_sub + I_hi)
    return np.exp(re_exp + 1j * d_s)

def G_omega_eval(s, eps_re, eps_im, m_om=M_OMEGA_PDG, g_om=G_OMEGA_PDG):
    eps = eps_re + 1j * eps_im
    return 1.0 + eps * s / ((m_om - 0.5j * g_om)**2 - s)

def conf_z(s):
    s = np.asarray(s, dtype=complex)
    a = np.sqrt(S_IN - S_C)
    b = np.sqrt(S_IN - s - 1e-15j)
    return (a - b) / (a + b)

def G_in_eval(s, c_higher):
    z = conf_z(s)
    z0 = conf_z(0.0)
    c_higher = np.asarray(c_higher, dtype=float)
    ks = np.arange(2, 2 + len(c_higher))
    c1 = -np.sum(ks * c_higher)
    val = np.ones_like(z, dtype=complex) + c1 * (z - z0)
    for k, ck in zip(ks, c_higher):
        val = val + ck * (z**k - z0**k)
    return val

def fpi_dispersive(s, params):
    m_rho, B0, eps_re, eps_im, m_om = params[:5]
    c_higher = params[5:]
    return omnes_eval(s, m_rho=m_rho, B0=B0) * G_omega_eval(s, eps_re, eps_im, m_om=m_om) * G_in_eval(s, c_higher)

def sigma_bare_fsr_model(s, params):
    s = np.asarray(s, dtype=float)
    f = fpi_dispersive(s, params)
    sig = np.sqrt(1.0 - S_THR / s)
    return (np.pi * ALPHA**2 / (3.0 * s)) * (sig**3) * (np.abs(f)**2) * HBARC2_NB * (1.0 + (ALPHA / np.pi) * eta_fsr(s))

# =============================================================================
# EXACT RBC/UKQCD INTERMEDIATE EUCLIDEAN WINDOW KERNEL \tilde{\Theta}_W(s)
# =============================================================================
def _f_spacelike(Q2):
    r = Q2 / M_MU**2
    Z = -(r - np.sqrt(r**2 + 4.0 * r)) / (2.0 * r)
    return (r * Z**3 / M_MU**2) * (1.0 - r * Z) / (1.0 + r * Z**2)

_u_om, _w_om = np.polynomial.legendre.leggauss(200)
_u_om = 0.25 * np.pi * (_u_om + 1.0)
_w_om = 0.25 * np.pi * _w_om
_om = M_MU * np.tan(_u_om)
_dom = M_MU / (np.cos(_u_om)**2) * _w_om
_f_om = _f_spacelike(_om**2)

def compute_tilde_Theta_W(s_arr, t0_fm=0.4, t1_fm=1.0, Delta_fm=0.15):
    """Exact timelike weight tilde{Theta}_W(s) for RBC/UKQCD intermediate window (WP25 Eq. 17)."""
    s_arr = np.asarray(s_arr, dtype=float)
    t0 = t0_fm / HBARC_GEV_FM
    t1 = t1_fm / HBARC_GEV_FM
    Del = Delta_fm / HBARC_GEV_FM
    x1, wx1 = np.polynomial.legendre.leggauss(160)
    x0_1 = 10.0 * (x1 + 1.0); wx0_1 = 10.0 * wx1
    x2, wx2 = np.polynomial.legendre.leggauss(80)
    x0_2 = 30.0 * (x2 + 1.0) + 20.0; wx0_2 = 30.0 * wx2
    x0 = np.concatenate([x0_1, x0_2])
    wx0 = np.concatenate([wx0_1, wx0_2])
    ox = np.outer(x0, _om)
    bracket = ox**2 - 4.0 * np.sin(0.5 * ox)**2
    ftilde = (bracket * (_f_om / _om)[None, :]) @ _dom
    ThW = 0.5 * (np.tanh((x0 - t0) / Del) - np.tanh((x0 - t1) / Del))
    sqs = np.sqrt(s_arr)
    exp_mat = np.exp(-np.outer(sqs, x0))
    num = exp_mat @ (ThW * ftilde * wx0)
    den = exp_mat @ (ftilde * wx0)
    check_const = den * (s_arr**1.5) / K_amu(s_arr)
    return num / den, check_const

# =============================================================================
# INTEGRATION WEIGHTS & DATASET BUILDERS (FROM EMBEDDED DATA ONLY)
# =============================================================================
def trapz_weights(e_pts, e_min, e_max):
    idx = np.argsort(e_pts)
    x = e_pts[idx]
    n = len(x)
    w_sorted = np.zeros(n)
    for k in range(n - 1):
        a = max(x[k], e_min)
        b = min(x[k + 1], e_max)
        if b <= a:
            continue
        u = np.linspace(a, b, 65)
        kern = 2.0 * u * K_amu(u**2) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10
        dx = x[k + 1] - x[k]
        w_sorted[k] += np.trapezoid(kern * (x[k + 1] - u) / dx, u)
        w_sorted[k + 1] += np.trapezoid(kern * (u - x[k]) / dx, u)
    w = np.zeros(n)
    w[idx] = w_sorted
    return w

def bin_weights(e_lo, e_hi, e_min, e_max):
    n = len(e_lo)
    w = np.zeros(n)
    for i in range(n):
        a = max(e_lo[i], e_min)
        b = min(e_hi[i], e_max)
        if b <= a:
            continue
        u = np.linspace(a, b, 65)
        w[i] = np.trapezoid(2.0 * u * K_amu(u**2), u) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10
    return w

def build_babar09_cov(emid, y, errs_tot, f_th, include_50mev_stat=True):
    n = len(emid)
    C_sys = np.zeros((n, n))
    rsy_tot2 = np.zeros(n)
    for src in BABAR_TABLE5_SOURCES:
        v = np.zeros(n)
        for (lo, hi), val in zip(BABAR_TABLE5_BINS, src):
            v[(emid >= lo) & (emid < hi)] = val * 1e-3
        rsy_tot2 += v**2
        sv = v * f_th
        C_sys += np.outer(sv, sv)
    var_st_diag = np.maximum(errs_tot**2 - (y**2) * rsy_tot2, (0.5 * errs_tot)**2)
    C_st = np.diag(var_st_diag)
    if include_50mev_stat:
        blk_id = np.floor(emid / 0.05).astype(int)
        for b in np.unique(blk_id):
            idx = np.where(blk_id == b)[0]
            eff_s = 0.0055 * f_th[idx]
            for a_i, i in enumerate(idx):
                for a_j, j in enumerate(idx):
                    if i != j:
                        C_st[i, j] += (min(eff_s[a_i], np.sqrt(var_st_diag[i]))
                                       * min(eff_s[a_j], np.sqrt(var_st_diag[j])) * 0.85)
    return C_st + C_sys

def load_datasets(e_min=0.60, e_max=0.90, kloe_mode="comb"):
    ds = {}
    # 1. CMD-3
    e = _CMD3_RAW[:, 0]; f = _CMD3_RAW[:, 1]; st = _CMD3_RAW[:, 2]; rsy = _CMD3_RAW[:, 3]
    m = (e >= e_min) & (e <= e_max)
    conv = fpi2_to_bare_fsr(e[m]**2, np.ones(np.sum(m)))
    ds["CMD-3"] = {
        "kind": "pts", "e": e[m], "y": f[m] * conv,
        "cov_stat": np.diag((st[m] * conv)**2), "rel_syst": rsy[m], "type": "mult_vec",
    }
    # 2. BaBar-09
    elo, ehi = _BABAR09_EDGES[:-1], _BABAR09_EDGES[1:]
    emid = 0.5 * (elo + ehi)
    m = (elo >= e_min - 1e-6) & (ehi <= e_max + 1e-6)
    ds["BaBar-09"] = {
        "kind": "bins_E", "elo": elo[m], "ehi": ehi[m], "e": emid[m],
        "y": _BABAR09_DATA[m, 0], "errs_tot": _BABAR09_DATA[m, 1], "type": "babar09",
    }
    # 3. KLOE
    if kloe_mode in ("comb", "both"):
        slo, shi = _KLOE_COMB_XS[:, 0] - 0.005, _KLOE_COMB_XS[:, 0] + 0.005
        elo, ehi = np.sqrt(slo), np.sqrt(shi); emid = np.sqrt(_KLOE_COMB_XS[:, 0])
        m = (elo >= e_min - 1e-6) & (ehi <= e_max + 1e-6)
        idx = np.where(m)[0]
        ds["KLOE-comb"] = {
            "kind": "bins_s", "slo": slo[m], "shi": shi[m], "elo": elo[m], "ehi": ehi[m],
            "e": emid[m], "y": _KLOE_COMB_XS[m, 1],
            "cov_tot_raw": _KLOE_COMB_COV[np.ix_(idx, idx)], "type": "fixed_tot",
        }
    if kloe_mode in ("split", "both"):
        blocks = [
            ("KLOE08", _KLOE08_XS, slice(0, 60)),
            ("KLOE10", _KLOE10_XS, slice(60, 135)),
            ("KLOE12", _KLOE12_XS, slice(135, 195)),
        ]
        for kname, kv, slc in blocks:
            kst = _KLOE195_ST[slc, slc]
            ksy = _KLOE195_SY[slc, slc]
            slo, shi = kv[:, 0] - 0.005, kv[:, 0] + 0.005
            elo, ehi = np.sqrt(slo), np.sqrt(shi); emid = np.sqrt(kv[:, 0])
            m = (elo >= e_min - 1e-6) & (ehi <= e_max + 1e-6)
            idx = np.where(m)[0]
            ds[kname] = {
                "kind": "bins_s", "slo": slo[m], "shi": shi[m], "elo": elo[m], "ehi": ehi[m],
                "e": emid[m], "y": kv[m, 1],
                "cov_stat": kst[np.ix_(idx, idx)], "cov_syst_raw": ksy[np.ix_(idx, idx)],
                "type": "stat_plus_sysmat",
            }
    # 4. BESIII
    elo, ehi = _BESIII_EDGES[:-1], _BESIII_EDGES[1:]
    emid = 0.5 * (elo + ehi)
    m = (elo >= e_min - 1e-6) & (ehi <= e_max + 1e-6)
    idx = np.where(m)[0]
    ds["BESIII"] = {
        "kind": "bins_E", "elo": elo[m], "ehi": ehi[m], "e": emid[m],
        "y": _BESIII_DATA[m, 0], "cov_stat": _BESIII_STAT[np.ix_(idx, idx)],
        "rel_syst": np.full(np.sum(m), 0.009), "type": "mult_vec",
    }
    # 5. SND20
    e = _SND20_RAW[:, 0]; vf = _SND20_RAW[:, 1]; vst = _SND20_RAW[:, 2]; vsy = _SND20_RAW[:, 3]
    m = (e >= e_min) & (e <= e_max)
    conv = fpi2_to_bare_fsr(e[m]**2, np.ones(np.sum(m)))
    ds["SND20"] = {
        "kind": "pts", "e": e[m], "y": vf[m] * conv,
        "cov_stat": np.diag((vst[m] * conv)**2), "rel_syst": vsy[m] / vf[m], "type": "mult_vec",
    }
    # 6. CMD-2
    e = _CMD2_RAW[:, 0]; vf = _CMD2_RAW[:, 1]; vst = _CMD2_RAW[:, 2]; vsy = _CMD2_RAW[:, 3]
    m = (e >= e_min) & (e <= e_max)
    conv = fpi2_to_bare_fsr(e[m]**2, np.ones(np.sum(m)))
    ds["CMD-2"] = {
        "kind": "pts", "e": e[m], "y": vf[m] * conv,
        "cov_stat": np.diag((vst[m] * conv)**2), "rel_syst": vsy[m] / vf[m], "type": "mult_vec",
    }
    # 7. SND06
    e = _SND06_RAW[:, 0]; vf = _SND06_RAW[:, 1]; vst = _SND06_RAW[:, 2]
    m = (e >= e_min) & (e <= e_max)
    conv = fpi2_to_bare_fsr(e[m]**2, np.ones(np.sum(m)))
    ds["SND06"] = {
        "kind": "pts", "e": e[m], "y": vf[m] * conv,
        "cov_stat": np.diag((vst[m] * conv)**2),
        "rel_syst": np.where(e[m] >= 0.42, 0.013, 0.032), "type": "mult_vec",
    }
    return ds

def get_cov(d, f_th, babar_block_stat=True):
    t = d["type"]
    if t == "mult_vec":
        sv = d["rel_syst"] * f_th
        return d["cov_stat"] + np.outer(sv, sv)
    elif t == "stat_plus_sysmat":
        r = f_th / d["y"]
        return d["cov_stat"] + d["cov_syst_raw"] * np.outer(r, r)
    elif t == "fixed_tot":
        return d["cov_tot_raw"].copy()
    elif t == "babar09":
        return build_babar09_cov(d["e"], d["y"], d["errs_tot"], f_th, include_50mev_stat=babar_block_stat)
    raise ValueError(f"Unknown cov type {t}")

def eval_dataset_model(d, params, scale=1.0, dE=0.0, slope=0.0, e_ref=0.77):
    if d["kind"] == "pts":
        e_eff = d["e"] + dE
        sig = sigma_bare_fsr_model(e_eff**2, params)
        return sig * scale * (1.0 + slope * (d["e"] - e_ref))
    elif d["kind"] == "bins_E":
        elo = d["elo"][:, None] + dE
        ehi = d["ehi"][:, None] + dE
        E_q = 0.5 * (ehi - elo) * _GL5_X[None, :] + 0.5 * (ehi + elo)
        sig_q = sigma_bare_fsr_model(E_q.ravel()**2, params).reshape(E_q.shape)
        return 0.5 * (sig_q @ _GL5_W) * scale * (1.0 + slope * (d["e"] - e_ref))
    elif d["kind"] == "bins_s":
        elo = d["elo"][:, None] + dE
        ehi = d["ehi"][:, None] + dE
        slo = elo**2; shi = ehi**2
        s_q = 0.5 * (shi - slo) * _GL5_X[None, :] + 0.5 * (shi + slo)
        sig_q = sigma_bare_fsr_model(s_q.ravel(), params).reshape(s_q.shape)
        return 0.5 * (sig_q @ _GL5_W) * scale * (1.0 + slope * (d["e"] - e_ref))
    raise ValueError(f"Unknown dataset kind {d['kind']}")

def run_joint_fit(ds_dict, names, allow_scale=False, allow_dE=False, allow_slope=False,
                  allow_om=False, n_conf=4, n_iter=3, babar_block_stat=True, p0_init=None):
    n_base = 5 + (n_conf - 1)
    k_other = len(names) - 1
    p0 = [0.7745, 1.045, 2.02e-3, 0.22e-3, 0.7823] + [0.0] * (n_conf - 1)
    lb = [0.755, 0.90, 1.0e-3, -1.0e-3, 0.780] + [-1.5] * (n_conf - 1)
    ub = [0.790, 1.20, 3.0e-3, +1.0e-3, 0.785] + [+1.5] * (n_conf - 1)
    if allow_scale:
        p0 += [1.0] * k_other; lb += [0.85] * k_other; ub += [1.15] * k_other
    if allow_dE:
        p0 += [0.0] * k_other; lb += [-0.005] * k_other; ub += [0.005] * k_other
    if allow_slope:
        p0 += [0.0] * k_other; lb += [-0.50] * k_other; ub += [0.50] * k_other
    if allow_om:
        p0 += [0.0] * (2 * k_other); lb += [-1.0e-3] * (2 * k_other); ub += [1.0e-3] * (2 * k_other)
    p0, lb, ub = map(np.array, [p0, lb, ub])
    if p0_init is not None:
        p0 = np.clip(np.asarray(p0_init, dtype=float).copy(), lb + 1e-12, ub - 1e-12)

    def unpack(p):
        base = p[:n_base]; pos = n_base
        scales = np.ones(len(names))
        dEs = np.zeros(len(names))
        slopes = np.zeros(len(names))
        dom_re = np.zeros(len(names))
        dom_im = np.zeros(len(names))
        if allow_scale:
            scales[1:] = p[pos:pos + k_other]; pos += k_other
        if allow_dE:
            dEs[1:] = p[pos:pos + k_other]; pos += k_other
        if allow_slope:
            slopes[1:] = p[pos:pos + k_other]; pos += k_other
        if allow_om:
            dom_re[1:] = p[pos:pos + k_other]; pos += k_other
            dom_im[1:] = p[pos:pos + k_other]; pos += k_other
        return base, scales, dEs, slopes, dom_re, dom_im

    f_prev = {nm: ds_dict[nm]["y"].copy() for nm in names}
    for _ in range(n_iter):
        Linvs = {
            nm: np.linalg.inv(np.linalg.cholesky(get_cov(ds_dict[nm], f_prev[nm], babar_block_stat=babar_block_stat)))
            for nm in names
        }
        def residuals(p):
            base, scales, dEs, slopes, dom_re, dom_im = unpack(p)
            out = []
            for j, nm in enumerate(names):
                pb = base.copy()
                pb[2] += dom_re[j]; pb[3] += dom_im[j]
                f = eval_dataset_model(ds_dict[nm], pb, scale=scales[j], dE=dEs[j], slope=slopes[j])
                out.append(Linvs[nm] @ (ds_dict[nm]["y"] - f))
            return np.concatenate(out)

        sol = least_squares(residuals, p0, bounds=(lb, ub), xtol=1e-9, ftol=1e-9, max_nfev=3000)
        p0 = sol.x
        base, scales, dEs, slopes, dom_re, dom_im = unpack(p0)
        for j, nm in enumerate(names):
            pb = base.copy(); pb[2] += dom_re[j]; pb[3] += dom_im[j]
            f_prev[nm] = eval_dataset_model(ds_dict[nm], pb, scale=scales[j], dE=dEs[j], slope=slopes[j])

    cov_p = np.linalg.pinv(sol.jac.T @ sol.jac)
    err_p = np.sqrt(np.diag(cov_p))
    per_exp = {}
    tot_chi2 = 0.0
    tot_n = 0
    for j, nm in enumerate(names):
        pb = base.copy(); pb[2] += dom_re[j]; pb[3] += dom_im[j]
        f = eval_dataset_model(ds_dict[nm], pb, scale=scales[j], dE=dEs[j], slope=slopes[j])
        c2 = float(np.sum((Linvs[nm] @ (ds_dict[nm]["y"] - f))**2))
        per_exp[nm] = (c2, len(ds_dict[nm]["y"]))
        tot_chi2 += c2; tot_n += len(ds_dict[nm]["y"])
    ndof = tot_n - len(p0)
    return {
        "chi2": tot_chi2, "ndof": ndof, "pval": float(chi2_dist.sf(tot_chi2, ndof)),
        "per_exp": per_exp, "p": p0, "cov_p": cov_p, "err_p": err_p,
        "unpacked": unpack(p0), "err_unpacked": unpack(err_p), "names": names,
    }

def fit_single_full(d, n_conf=4, n_iter=4, babar_block_stat=False):
    p0 = np.array([0.7745, 1.045, 1.98e-3, 0.20e-3, 0.7824] + [0.0] * (n_conf - 1))
    lb = np.array([0.750, 0.85, 0.5e-3, -1.5e-3, 0.778] + [-1.5] * (n_conf - 1))
    ub = np.array([0.795, 1.25, 3.5e-3, +1.5e-3, 0.786] + [+1.5] * (n_conf - 1))
    f_th = d["y"].copy()
    for _ in range(n_iter):
        C = get_cov(d, f_th, babar_block_stat=babar_block_stat)
        Linv = np.linalg.inv(np.linalg.cholesky(C))
        sol = least_squares(lambda p: Linv @ (d["y"] - eval_dataset_model(d, p)), p0, bounds=(lb, ub), xtol=1e-10, ftol=1e-10)
        p0 = sol.x
        f_th = eval_dataset_model(d, p0)
    chi2 = float(np.sum(sol.fun**2))
    ndof = len(d["y"]) - len(p0)
    pval = float(chi2_dist.sf(chi2, ndof))
    def amu_model(lo, hi):
        u = np.linspace(lo, hi, 4001)
        sg = sigma_bare_fsr_model(u**2, p0)
        return float(np.trapezoid(2.0 * u * K_amu(u**2) * sg, u) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10)
    return p0, chi2, ndof, pval, amu_model(0.60, 0.8832), amu_model(2 * M_PI + 1e-4, 1.0)

def sigma_mumu_bare_fsr(s):
    s = np.asarray(s, dtype=float)
    b = np.sqrt(1.0 - 4.0 * M_MU**2 / s)
    sig0 = (4.0 * np.pi * ALPHA**2 / (3.0 * s)) * b * (1.0 + 2.0 * M_MU**2 / s) * HBARC2_NB
    return sig0 * (1.0 + 3.0 * ALPHA / (4.0 * np.pi))

def amu_integral_func(fn, lo, hi, npts=2001):
    u = np.linspace(lo, hi, npts)
    s = u**2
    return float(np.trapezoid(2.0 * u * K_amu(s) * fn(s), u) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10)

def has_complex_zero_in_disk(c_higher, r_max=0.92):
    z0 = float(np.real(conf_z(0.0)))
    c_higher = np.asarray(c_higher, dtype=float)
    ks = np.arange(2, 2 + len(c_higher))
    c1 = -np.sum(ks * c_higher)
    c0 = 1.0 - c1 * z0 - np.sum(c_higher * (z0**ks))
    coeffs = np.concatenate([[c0, c1], c_higher])[::-1]
    if abs(coeffs[0]) < 1e-14:
        return False
    roots = np.roots(coeffs)
    return bool(np.any(np.abs(roots) < r_max))


# =============================================================================
# BIN-BY-BIN RADIATIVE-CORRECTION & DETERMINISTIC OPTIMIZATION HELPERS
# =============================================================================
def interp_rc(tbl, key, e_arr):
    """Interpolate a published mass-dependent radiative-correction curve at energies e_arr [GeV]."""
    return np.interp(e_arr, tbl["E"], tbl[key])

def apply_bin_shift_ds(d, factor_arr):
    """Apply a deterministic bin-by-bin theory factor F(E) to data vector and covariance matrices."""
    d2 = copy.deepcopy(d)
    f = np.asarray(factor_arr, dtype=float)
    d2["y"] = d["y"] * f
    if "cov_stat" in d2:
        d2["cov_stat"] = d["cov_stat"] * np.outer(f, f)
    if "cov_syst_raw" in d2:
        d2["cov_syst_raw"] = d["cov_syst_raw"] * np.outer(f, f)
    if "cov_tot_raw" in d2:
        d2["cov_tot_raw"] = d["cov_tot_raw"] * np.outer(f, f)
    if "errs_tot" in d2:
        d2["errs_tot"] = d["errs_tot"] * f
    return d2

def min_root_radius(c_higher):
    """Smallest modulus of complex zeros of G_in^N(z) in the conformal z-plane."""
    z0 = float(np.real(conf_z(0.0)))
    ch = np.asarray(c_higher, dtype=float)
    ks = np.arange(2, 2 + len(ch))
    c1 = -np.sum(ks * ch)
    c0 = 1.0 - c1 * z0 - np.sum(ch * (z0**ks))
    coeffs = np.concatenate([[c0, c1], ch])[::-1]
    if abs(coeffs[0]) < 1e-14:
        return 10.0
    return float(np.min(np.abs(np.roots(coeffs))))

def charge_radius_fm2(pt):
    """Pion squared charge radius <r_pi^2> [fm^2] = 6 dF_pi/ds|_{s=0}."""
    mr, b0, er, ei, mom = pt[:5]
    ch = pt[5:]
    d_fin = delta11(_S_FIN, m_rho=mr, B0=b0)
    d_hi = delta11(_S_HI, m_rho=mr, B0=b0)
    om_p0 = (1.0 / np.pi) * (np.sum(d_fin / _S_FIN**2 * _W_FIN) + np.sum(d_hi / _S_HI**2 * _W_HI))
    ds_h = 1e-5
    g_p = np.real(G_omega_eval(ds_h, er, ei, m_om=mom) * G_in_eval(ds_h, ch))
    g_m = np.real(G_omega_eval(-ds_h, er, ei, m_om=mom) * G_in_eval(-ds_h, ch))
    return float(6.0 * (om_p0 + (g_p - g_m) / (2.0 * ds_h)) * (HBARC_GEV_FM**2))


def main():
    t0 = time.time()
    print("==========================================================================")
    print("PC-4196 STANDALONE VERIFICATION SUITE (REVISED, ALL DATA EMBEDDED)")
    print("==========================================================================")

    # -------------------------------------------------------------------------
    # BLOCK 1: VP + FSR CONVENTION AUDIT & BENCHMARK REPRODUCTION
    # -------------------------------------------------------------------------
    print("\n[BLOCK 1] VP + FSR CONVENTION AUDIT (NSK v2.9 VP + NLO sQED eta_{2pi})")
    k_elo_all = np.sqrt(_KLOE_COMB_XS[:, 0] - 0.005)
    k_ehi_all = np.sqrt(_KLOE_COMB_XS[:, 0] + 0.005)
    sig_k_nsk = fpi2_to_bare_fsr(_KLOE_COMB_FF[:, 0], _KLOE_COMB_FF[:, 1])
    rel_k = (sig_k_nsk / _KLOE_COMB_XS[:, 1] - 1.0) * 100.0
    m_krho = (np.sqrt(_KLOE_COMB_XS[:, 0]) >= 0.60) & (np.sqrt(_KLOE_COMB_XS[:, 0]) <= 0.90)
    idx_kmax = np.where(m_krho)[0][np.argmax(np.abs(rel_k[m_krho]))]
    w_k88 = bin_weights(k_elo_all, k_ehi_all, 0.60, 0.8832)
    w_k90 = bin_weights(k_elo_all, k_ehi_all, 0.60, 0.90)
    k_pub_88, k_nsk_88 = float(w_k88 @ _KLOE_COMB_XS[:, 1]), float(w_k88 @ sig_k_nsk)
    k_pub_90, k_nsk_90 = float(w_k90 @ _KLOE_COMB_XS[:, 1]), float(w_k90 @ sig_k_nsk)
    print(f"  KLOE-comb VP+FSR shift [0.60, 0.8832]: pub={k_pub_88:.2f}, NSK-reundressed={k_nsk_88:.2f}, diff={k_nsk_88-k_pub_88:+.2f} ({(k_nsk_88/k_pub_88-1)*100:+.3f}%)")
    print(f"  KLOE-comb VP+FSR shift [0.60, 0.90]  : pub={k_pub_90:.2f}, NSK-reundressed={k_nsk_90:.2f}, diff={k_nsk_90-k_pub_90:+.2f} ({(k_nsk_90/k_pub_90-1)*100:+.3f}%)")
    print(f"  KLOE-comb max bin VP+FSR diff in [0.60, 0.90]: s={_KLOE_COMB_XS[idx_kmax,0]:.3f} GeV^2 -> {rel_k[idx_kmax]:+.3f}%")

    bes_elo, bes_ehi = _BESIII_EDGES[:-1], _BESIII_EDGES[1:]
    bes_mid = 0.5 * (bes_elo + bes_ehi)
    sig_b_nsk = fpi2_to_bare_fsr(bes_mid**2, _BESIII_DATA[:, 1])
    w_b90 = bin_weights(bes_elo, bes_ehi, 0.60, 0.90)
    b_pub_90, b_nsk_90 = float(w_b90 @ _BESIII_DATA[:, 0]), float(w_b90 @ sig_b_nsk)
    print(f"  BESIII    VP+FSR shift [0.60, 0.90]  : pub={b_pub_90:.2f}, NSK-reundressed={b_nsk_90:.2f}, diff={b_nsk_90-b_pub_90:+.2f} ({(b_nsk_90/b_pub_90-1)*100:+.3f}%)")

    # BaBar-09 covariance calibration check
    ds_b51 = load_datasets(0.50, 1.00, kloe_mode="comb")["BaBar-09"]
    C_b51 = get_cov(ds_b51, ds_b51["y"], babar_block_stat=True)
    w_b51 = bin_weights(ds_b51["elo"], ds_b51["ehi"], 0.50, 1.00)
    w_b68 = bin_weights(ds_b51["elo"], ds_b51["ehi"], 0.60, 0.8832)
    b09_51, b09_51_e = float(w_b51 @ ds_b51["y"]), float(np.sqrt(w_b51 @ C_b51 @ w_b51))
    b09_68, b09_68_e = float(w_b68 @ ds_b51["y"]), float(np.sqrt(w_b68 @ C_b51 @ w_b68))
    print(f"  BaBar-09 cov check [0.50, 1.00]      : {b09_51:.2f} ± {b09_51_e:.2f} (pub incl. long-range lumi-stat: 445.9 ± 3.26)")
    print(f"  BaBar-09 cov check [0.60, 0.8832]    : {b09_68:.2f} ± {b09_68_e:.2f} (pub incl. long-range lumi-stat: 371.2 ± 2.70)")
    assert abs(k_nsk_88 - k_pub_88) < 0.10
    assert abs(b09_68 - 371.2) < 0.15 and 2.0 < b09_68_e < 2.8

    # -------------------------------------------------------------------------
    # BLOCK 2: 5-SUB-WINDOW a_mu^{pipi} TABLE & KLOE-COMB OVERSHOOT PROOF
    # -------------------------------------------------------------------------
    print("\n[BLOCK 2] SUB-WINDOW a_mu^{pipi} [10^-10] IN COMMON VP+FSR CONVENTION")
    ds_all_wide = load_datasets(0.30, 1.25, kloe_mode="both")
    sub_w = [
        ("0.60-0.70", 0.60, 0.70), ("0.70-0.75", 0.70, 0.75), ("0.75-0.78", 0.75, 0.78),
        ("0.78-0.80", 0.78, 0.80), ("0.80-0.8832", 0.80, 0.8832),
        ("0.60-0.8832", 0.60, 0.8832), ("0.60-0.90", 0.60, 0.90),
    ]
    order_10 = ["CMD-3", "BaBar-09", "KLOE-comb", "KLOE08", "KLOE10", "KLOE12", "BESIII", "SND20", "CMD-2", "SND06"]
    hdr = f"  {'Dataset':10s}" + "".join(f" | {wn:>13s}" for wn, _, _ in sub_w)
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    for nm in order_10:
        d = ds_all_wide[nm]
        C = get_cov(d, d["y"], babar_block_stat=True)
        row = f"  {nm:10s}"
        for wn, lo, hi in sub_w:
            if d["kind"] == "pts":
                if hi > d["e"].max() + 1e-4 or lo < d["e"].min() - 1e-4:
                    v, er = np.nan, np.nan
                else:
                    w = trapz_weights(d["e"], lo, hi)
                    v, er = float(w @ d["y"]), float(np.sqrt(w @ C @ w))
            else:
                if hi > d["ehi"].max() + 1e-4 or lo < d["elo"].min() - 1e-4:
                    v, er = np.nan, np.nan
                else:
                    w = bin_weights(d["elo"], d["ehi"], lo, hi)
                    v, er = float(w @ d["y"]), float(np.sqrt(w @ C @ w))
            row += f" | {v:6.2f} ± {er:4.2f}" if np.isfinite(v) else f" | {'---':>13s}"
        print(row)

    print("\n  KLOE-comb GLS bipolar overshoot across the rho-omega cliff (nb):")
    for s0 in [0.595, 0.605, 0.615, 0.625]:
        vc = _KLOE_COMB_XS[np.isclose(_KLOE_COMB_XS[:, 0], s0)][0, 1]
        v08 = _KLOE08_XS[np.isclose(_KLOE08_XS[:, 0], s0)][0, 1]
        v10 = _KLOE10_XS[np.isclose(_KLOE10_XS[:, 0], s0)][0, 1]
        v12 = _KLOE12_XS[np.isclose(_KLOE12_XS[:, 0], s0)][0, 1]
        print(f"    s={s0:.3f} GeV^2 (E={np.sqrt(s0):.4f} GeV): comb={vc:7.2f} vs K08={v08:7.2f}, K10={v10:7.2f}, K12={v12:7.2f}")
    assert _KLOE_COMB_XS[np.isclose(_KLOE_COMB_XS[:, 0], 0.605)][0, 1] < min(
        _KLOE08_XS[np.isclose(_KLOE08_XS[:, 0], 0.605)][0, 1],
        _KLOE10_XS[np.isclose(_KLOE10_XS[:, 0], 0.605)][0, 1],
        _KLOE12_XS[np.isclose(_KLOE12_XS[:, 0], 0.605)][0, 1],
    ) - 25.0
    assert _KLOE_COMB_XS[np.isclose(_KLOE_COMB_XS[:, 0], 0.615)][0, 1] > max(
        _KLOE08_XS[np.isclose(_KLOE08_XS[:, 0], 0.615)][0, 1],
        _KLOE10_XS[np.isclose(_KLOE10_XS[:, 0], 0.615)][0, 1],
        _KLOE12_XS[np.isclose(_KLOE12_XS[:, 0], 0.615)][0, 1],
    ) + 20.0

    # -------------------------------------------------------------------------
    # BLOCK 3: SINGLE-DATASET DISPERSIVE OMNÈS BENCHMARK ([0.30, 1.00] GeV)
    # -------------------------------------------------------------------------
    print("\n[BLOCK 3] SINGLE-DATASET DISPERSIVE OMNÈS BENCHMARK ([0.30, 1.00] GeV)")
    ds_10 = load_datasets(0.30, 1.00, kloe_mode="both")
    print(f"  {'Dataset':10s} | {'N':>3s} | {'chi2/dof':>10s} | {'p-val':>6s} | {'d11(0.8)':>8s} | {'M_om':>8s} | {'Re_eps':>6s} | {'d_eps':>6s} | {'a[60-88]':>8s} | {'a<=1GeV':>8s}")
    print("  " + "-" * 102)
    single_fits = {}
    for nm in order_10:
        d = ds_10[nm]
        p, c2, dof, pv, a6088, a1 = fit_single_full(d, n_conf=4, n_iter=4, babar_block_stat=False)
        single_fits[nm] = (p, c2, dof, pv, a6088, a1)
        d08 = float(np.degrees(delta11(0.8**2, m_rho=p[0], B0=p[1])))
        deps = float(np.degrees(np.arctan2(p[3], p[2])))
        print(f"  {nm:10s} | {len(d['y']):3d} | {c2:5.1f}/{dof:<4d} | {pv*100:5.1f}% | {d08:7.2f}d | {p[4]*1000:7.2f}  | {p[2]*1e3:6.2f} | {deps:+5.1f}d | {a6088:8.2f} | {a1:8.2f}")
    assert single_fits["CMD-3"][3] > 0.15 and single_fits["SND20"][3] < 0.01

    # -------------------------------------------------------------------------
    # BLOCK 4: BIN-BY-BIN 2024-2026 RADIATIVE CORRECTIONS & M0-M4 DECOMPOSITION
    # -------------------------------------------------------------------------
    print("\n[BLOCK 4] BIN-BY-BIN 2024-2026 RADIATIVE-CORRECTION TESTS & M0-M4 LADDER ([0.60, 0.90] GeV)")
    # 4A: Verify embedded mass-dependent radiative-correction curves
    print("  --- 4A: Published Mass-Dependent Radiative-Correction Curve Profiles [0.60..0.90 GeV] ---")
    for sc in ["KLOE_LA", "KLOE_SA", "BESIII", "B"]:
        t = _RC_TABLES["FsQED_2607_24642"][sc]
        err_sum = float(np.max(np.abs(np.array(t["K_1g"]) + np.array(t["K_2g"]) - np.array(t["K_full"]))))
        assert err_sum < 7e-5, f"FsQED additivity error too large for {sc}: {err_sum}"
    E_chk = np.array([0.60, 0.65, 0.70, 0.75, 0.775, 0.785, 0.80, 0.85, 0.90])
    print("  Curve (E in GeV)     : " + " ".join(f"{e:6.3f}" for e in E_chk))
    for tag, grp, sc, key in [
        ("FsQED_full KLOE_LA   ", "FsQED_2607_24642", "KLOE_LA", "K_full"),
        ("FsQED_2g   KLOE_LA   ", "FsQED_2607_24642", "KLOE_LA", "K_2g"),
        ("FsQED_full KLOE_SA   ", "FsQED_2607_24642", "KLOE_SA", "K_full"),
        ("FsQED_full BESIII    ", "FsQED_2607_24642", "BESIII",  "K_full"),
        ("FsQED_full B         ", "FsQED_2607_24642", "B",       "K_full"),
        ("NLOPS_xs   KLOE_LA   ", "NLOPS_pipig_2601_19530", "KLOE_LA", "Delta_HO"),
        ("NLOPS_xs   KLOE_SA   ", "NLOPS_pipig_2601_19530", "KLOE_SA", "Delta_HO"),
        ("NLOPS_xs   BESIII    ", "NLOPS_pipig_2601_19530", "BESIII",  "Delta_HO"),
        ("NLOPS_rat  KLOE_SA   ", "NLOPS_ratio_2601_19530", "KLOE_SA", "Delta_HO"),
        ("NLOPS_rat  B         ", "NLOPS_ratio_2601_19530", "B",       "Delta_HO"),
        ("Scan NLOPS CMD-3     ", "NLOPS_scan_2409_03469",  "CMD3",    "Delta_HO"),
    ]:
        vals = interp_rc(_RC_TABLES[grp][sc], key, E_chk) * 100.0
        print(f"  {tag}: " + " ".join(f"{v:+5.2f}%" for v in vals))

    ds_rho = load_datasets(0.60, 0.90, kloe_mode="comb")
    names_7 = ["CMD-3", "BaBar-09", "KLOE-comb", "BESIII", "SND20", "CMD-2", "SND06"]

    # 4B: Full M0-M4 ladder on baseline 7 datasets (compute M0 and M3 first to reuse in RC table)
    print("\n  --- 4B: Nested M0-M4 Ladder: Baseline All 7 Datasets (N=456) ---")
    models_spec = [
        ("M0: Universal F_pi",            False, False, False, False),
        ("M1: + Scale lambda_e",          True,  False, False, False),
        ("M2: + Scale + dE_e",            True,  True,  False, False),
        ("M3: + Scale + dE_e + slope",    True,  True,  True,  False),
        ("M4: + Scale + dE_e + sl + om",  True,  True,  True,  True),
    ]
    res_7 = {}
    prev_c2 = None
    for lbl, sc, de, sl, om in models_spec:
        res = run_joint_fit(ds_rho, names_7, allow_scale=sc, allow_dE=de, allow_slope=sl, allow_om=om, n_conf=4, n_iter=3)
        res_7[lbl[:2]] = res
        dc = f" (dchi2={res['chi2']-prev_c2:+.1f})" if prev_c2 is not None else ""
        prev_c2 = res["chi2"]
        print(f"  {lbl:30s}: chi2/dof={res['chi2']:6.2f}/{res['ndof']:<3d} ({res['chi2']/res['ndof']:.3f}, p={res['pval']:.2e}){dc}")
        print("    Per-exp:", ", ".join(f"{nm}:{c2:.1f}/{n}" for nm, (c2, n) in res["per_exp"].items()))
        _, scales, dEs, slopes, _, _ = res["unpacked"]
        _, esc, ede, esl, _, _ = res["err_unpacked"]
        if sc or de or sl:
            for j, nm in enumerate(names_7[1:], 1):
                s_s = f"sc={(scales[j]-1)*100:+6.2f}±{esc[j]*100:.2f}%" if sc else ""
                e_s = f"dE={dEs[j]*1000:+5.2f}±{ede[j]*1000:.2f}MeV" if de else ""
                a_s = f"sl={slopes[j]*100:+5.1f}±{esl[j]*100:.1f}%/GeV" if sl else ""
                print(f"      {nm:10s}: {s_s:18s} {e_s:19s} {a_s}")

    # 4C: Bin-by-bin mass-dependent radiative-correction tests on 7 datasets (M0 & M3)
    print("\n  --- 4C: Bin-by-Bin Mass-Dependent Radiative-Correction Tests (7 Datasets, N=456) ---")
    ds_vp = copy.deepcopy(ds_rho)
    mk_rho = (k_elo_all >= 0.60 - 1e-6) & (k_ehi_all <= 0.90 + 1e-6)
    ds_vp["KLOE-comb"] = apply_bin_shift_ds(ds_rho["KLOE-comb"], sig_k_nsk[mk_rho] / _KLOE_COMB_XS[mk_rho, 1])
    mb_rho = (bes_elo >= 0.60 - 1e-6) & (bes_ehi <= 0.90 + 1e-6)
    ds_vp["BESIII"] = apply_bin_shift_ds(ds_rho["BESIII"], sig_b_nsk[mb_rho] / _BESIII_DATA[mb_rho, 0])

    ds_fsqed_2g = copy.deepcopy(ds_rho)
    ds_fsqed_2g["KLOE-comb"] = apply_bin_shift_ds(ds_rho["KLOE-comb"], 1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["KLOE_SA"], "K_2g", ds_rho["KLOE-comb"]["e"])))
    ds_fsqed_2g["BESIII"]    = apply_bin_shift_ds(ds_rho["BESIII"],    1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["BESIII"],  "K_2g", ds_rho["BESIII"]["e"])))
    ds_fsqed_2g["BaBar-09"]  = apply_bin_shift_ds(ds_rho["BaBar-09"],  1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["B"],       "K_2g", ds_rho["BaBar-09"]["e"])))

    ds_fsqed_full = copy.deepcopy(ds_rho)
    ds_fsqed_full["KLOE-comb"] = apply_bin_shift_ds(ds_rho["KLOE-comb"], 1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["KLOE_SA"], "K_full", ds_rho["KLOE-comb"]["e"])))
    ds_fsqed_full["BESIII"]    = apply_bin_shift_ds(ds_rho["BESIII"],    1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["BESIII"],  "K_full", ds_rho["BESIII"]["e"])))
    ds_fsqed_full["BaBar-09"]  = apply_bin_shift_ds(ds_rho["BaBar-09"],  1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["B"],       "K_full", ds_rho["BaBar-09"]["e"])))

    ds_nlops = copy.deepcopy(ds_rho)
    ds_nlops["KLOE-comb"] = apply_bin_shift_ds(ds_rho["KLOE-comb"], 1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["KLOE_SA"], "Delta_HO", ds_rho["KLOE-comb"]["e"])))
    ds_nlops["BESIII"]    = apply_bin_shift_ds(ds_rho["BESIII"],    1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["BESIII"],  "Delta_HO", ds_rho["BESIII"]["e"])))
    ds_nlops["BaBar-09"]  = apply_bin_shift_ds(ds_rho["BaBar-09"],  1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_ratio_2601_19530"]["B"],       "Delta_HO", ds_rho["BaBar-09"]["e"])))

    ds_both = copy.deepcopy(ds_rho)
    ds_both["KLOE-comb"] = apply_bin_shift_ds(ds_rho["KLOE-comb"], 1.0 / ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["KLOE_SA"], "K_full", ds_rho["KLOE-comb"]["e"])) *
                                                                          (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["KLOE_SA"], "Delta_HO", ds_rho["KLOE-comb"]["e"]))))
    ds_both["BESIII"]    = apply_bin_shift_ds(ds_rho["BESIII"],    1.0 / ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["BESIII"],  "K_full", ds_rho["BESIII"]["e"])) *
                                                                          (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["BESIII"],  "Delta_HO", ds_rho["BESIII"]["e"]))))
    ds_both["BaBar-09"]  = apply_bin_shift_ds(ds_rho["BaBar-09"],  1.0 / ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["B"],       "K_full", ds_rho["BaBar-09"]["e"])) *
                                                                          (1.0 + interp_rc(_RC_TABLES["NLOPS_ratio_2601_19530"]["B"],       "Delta_HO", ds_rho["BaBar-09"]["e"]))))

    ds_scan_old = copy.deepcopy(ds_rho)
    for snm in ["SND20", "CMD-2", "SND06"]:
        ds_scan_old[snm] = apply_bin_shift_ds(ds_rho[snm], 1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_scan_2409_03469"]["CMD3"], "Delta_HO", ds_rho[snm]["e"])))

    ds_scan_c3 = copy.deepcopy(ds_rho)
    ds_scan_c3["CMD-3"] = apply_bin_shift_ds(ds_rho["CMD-3"], 1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_scan_2409_03469"]["CMD3"], "Delta_HO", ds_rho["CMD-3"]["e"])))

    # Normalization-only benchmark (explicitly labeled as constant scale sensitivity, NOT an energy-dependence test)
    ds_norm1 = copy.deepcopy(ds_rho)
    ds_norm1["KLOE-comb"] = apply_bin_shift_ds(ds_rho["KLOE-comb"], np.full(len(ds_rho["KLOE-comb"]["y"]), 1.010))
    ds_norm1["BESIII"]    = apply_bin_shift_ds(ds_rho["BESIII"],    np.full(len(ds_rho["BESIII"]["y"]),    1.010))

    rc_cases = [
        ("RC-0  Baseline (NSK VP+sQED)",      ds_rho,        True),
        ("RC-1  Bin-by-bin VP+FSR re-undr.",  ds_vp,         False),
        ("RC-2a Bin-by-bin FsQED 2g* (2607)", ds_fsqed_2g,   False),
        ("RC-2b Bin-by-bin FsQED full (2607)",ds_fsqed_full, False),
        ("RC-3  Bin-by-bin NLOPS/NLO (2601)", ds_nlops,      False),
        ("RC-4  Bin-by-bin FsQED+NLOPS",      ds_both,       False),
        ("RC-5a Scan NLOPS on pre-CMD3 scans",ds_scan_old,   False),
        ("RC-5b Scan NLOPS on CMD-3 (opp.)",  ds_scan_c3,    False),
    ]
    for lbl, dset, reuse_base in rc_cases:
        r0 = res_7["M0"] if reuse_base else run_joint_fit(dset, names_7, allow_scale=False, n_conf=4, n_iter=3, p0_init=res_7["M0"]["p"])
        r3 = res_7["M3"] if reuse_base else run_joint_fit(dset, names_7, allow_scale=True, allow_dE=True, allow_slope=True, n_conf=4, n_iter=3, p0_init=res_7["M3"]["p"])
        _, sc, _, sl, _, _ = r3["unpacked"]
        _, esc, _, esl, _, _ = r3["err_unpacked"]
        print(f"  {lbl:36s} | M0={r0['chi2']:6.2f}/{r0['ndof']} (p={r0['pval']:.2e}) | M3={r3['chi2']:6.2f}/{r3['ndof']} (p={r3['pval']*100:.2f}%)")
        print(f"     M3 BaBar09: sc={(sc[1]-1)*100:+5.2f}±{esc[1]*100:.2f}%, sl={sl[1]*100:+4.1f}±{esl[1]*100:.1f} | "
              f"KLOE-c: sc={(sc[2]-1)*100:+5.2f}±{esc[2]*100:.2f}%, sl={sl[2]*100:+5.1f}±{esl[2]*100:.1f} | "
              f"BESIII: sc={(sc[3]-1)*100:+5.2f}±{esc[3]*100:.2f}%, sl={sl[3]*100:+5.1f}±{esl[3]*100:.1f} | "
              f"SND20: sc={(sc[4]-1)*100:+5.2f}±{esc[4]*100:.2f}%, sl={sl[4]*100:+5.1f}±{esl[4]*100:.1f}")
        if lbl.startswith("RC-4"):
            assert r0["pval"] < 1e-14 and (sc[2] - 1.0) * 100.0 < -3.5

    r_norm0 = run_joint_fit(ds_norm1, names_7, allow_scale=False, n_conf=4, n_iter=3, p0_init=res_7["M0"]["p"])
    r_norm1 = run_joint_fit(ds_norm1, names_7, allow_scale=True,  n_conf=4, n_iter=3, p0_init=res_7["M1"]["p"])
    print(f"  RC-norm (+1.0% const norm-only bench, KLOE&BESIII): M0={r_norm0['chi2']:6.2f}/{r_norm0['ndof']} (p={r_norm0['pval']:.2e}) | "
          f"M1 KLOE-c scale={(r_norm1['unpacked'][1][2]-1)*100:+.2f}±{r_norm1['err_unpacked'][1][2]*100:.2f}%")
    assert r_norm0["pval"] < 1e-12

    # 4D: 6 verbatim-covariance datasets (excl. BaBar-09) & BaBar-09 diag-stat check
    print("\n  --- 4D: Robustness Checks (6 Verbatim-Cov Datasets N=306 & BaBar-09 Diag Stat) ---")
    names_6 = ["CMD-3", "KLOE-comb", "BESIII", "SND20", "CMD-2", "SND06"]
    prev_c2 = None
    for lbl, sc, de, sl, om in models_spec:
        r6 = run_joint_fit(ds_rho, names_6, allow_scale=sc, allow_dE=de, allow_slope=sl, allow_om=om, n_conf=4, n_iter=3)
        dc = f" (dchi2={r6['chi2']-prev_c2:+.1f})" if prev_c2 is not None else ""
        prev_c2 = r6["chi2"]
        print(f"  [6-ds] {lbl:30s}: chi2/dof={r6['chi2']:6.2f}/{r6['ndof']:<3d} ({r6['chi2']/r6['ndof']:.3f}, p={r6['pval']:.2e}){dc}")

    for lbl, sc, de, sl, _ in models_spec[:4]:
        rb = run_joint_fit(ds_rho, names_7, allow_scale=sc, allow_dE=de, allow_slope=sl, n_conf=4, n_iter=3, babar_block_stat=False)
        print(f"  [B09-d] {lbl:29s}: chi2/dof={rb['chi2']:6.2f}/{rb['ndof']:<3d} ({rb['chi2']/rb['ndof']:.3f}, p={rb['pval']:.2e})")

    # -------------------------------------------------------------------------
    # BLOCK 5: FULL 195x195 SPLIT-KLOE INTERNAL & GLOBAL AUDIT (+ 2026 BIN RC)
    # -------------------------------------------------------------------------
    print("\n[BLOCK 5] KLOE08+10+12 FULL 195x195 INTERNAL & GLOBAL AUDIT (BASELINE + 2026 BIN-BY-BIN RC)")
    k_all_s = np.concatenate([_KLOE08_XS[:, 0], _KLOE10_XS[:, 0], _KLOE12_XS[:, 0]])
    k_all_y = np.concatenate([_KLOE08_XS[:, 1], _KLOE10_XS[:, 1], _KLOE12_XS[:, 1]])
    k_all_id = np.array([0] * 60 + [1] * 75 + [2] * 60)
    k_elo = np.sqrt(k_all_s - 0.005); k_ehi = np.sqrt(k_all_s + 0.005); k_em = np.sqrt(k_all_s)

    def run_kloe_internal_block(emin, emax, apply_rc=False):
        m = (k_elo >= emin - 1e-6) & (k_ehi <= emax + 1e-6)
        idx = np.where(m)[0]
        id_s = k_all_id[idx]; elo_s, ehi_s, em_s = k_elo[idx], k_ehi[idx], k_em[idx]
        fk = np.ones(len(idx))
        if apply_rc:
            m0 = (id_s == 0); m1 = (id_s == 1); m2 = (id_s == 2)
            fk[m0] /= ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["KLOE_SA"], "K_full", em_s[m0])) *
                       (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["KLOE_SA"], "Delta_HO", em_s[m0])))
            fk[m1] /= ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["KLOE_LA"], "K_full", em_s[m1])) *
                       (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["KLOE_LA"], "Delta_HO", em_s[m1])))
            fk[m2] /= ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["KLOE_SA"], "K_full", em_s[m2])) *
                       (1.0 + interp_rc(_RC_TABLES["NLOPS_ratio_2601_19530"]["KLOE_SA"], "Delta_HO", em_s[m2])))
        y_s = k_all_y[idx] * fk
        Cst = _KLOE195_ST[np.ix_(idx, idx)] * np.outer(fk, fk)
        Csy = _KLOE195_SY[np.ix_(idx, idx)] * np.outer(fk, fk)

        def fit_k(allow_sc, allow_de, allow_sl):
            p0 = [0.7745, 1.045, 1.96e-3, 0.20e-3, 0.7824, 0.0, 0.0, 0.0]
            lb = [0.755, 0.90, 1.0e-3, -1.0e-3, 0.779, -1.5, -1.5, -1.5]
            ub = [0.790, 1.20, 3.0e-3, +1.0e-3, 0.786, +1.5, +1.5, +1.5]
            if allow_sc: p0 += [1.0, 1.0]; lb += [0.9, 0.9]; ub += [1.1, 1.1]
            if allow_de: p0 += [0.0, 0.0]; lb += [-0.005, -0.005]; ub += [0.005, 0.005]
            if allow_sl: p0 += [0.0, 0.0]; lb += [-0.5, -0.5]; ub += [0.5, 0.5]
            p0, lb, ub = map(np.array, [p0, lb, ub])
            def eval_k(p):
                base = p[:8]; pos = 8
                sc = np.ones(3); de = np.zeros(3); sl = np.zeros(3)
                if allow_sc: sc[1:] = p[pos:pos + 2]; pos += 2
                if allow_de: de[1:] = p[pos:pos + 2]; pos += 2
                if allow_sl: sl[1:] = p[pos:pos + 2]; pos += 2
                el = elo_s[:, None] + de[id_s][:, None]
                eh = ehi_s[:, None] + de[id_s][:, None]
                sq = 0.5 * (eh**2 - el**2) * _GL5_X[None, :] + 0.5 * (eh**2 + el**2)
                sg = sigma_bare_fsr_model(sq.ravel(), base).reshape(sq.shape)
                return 0.5 * (sg @ _GL5_W) * sc[id_s] * (1.0 + sl[id_s] * (em_s - 0.77))
            f_prev = y_s.copy()
            for _ in range(3):
                r = f_prev / y_s
                Linv = np.linalg.inv(np.linalg.cholesky(Cst + Csy * np.outer(r, r)))
                sol = least_squares(lambda p: Linv @ (y_s - eval_k(p)), p0, bounds=(lb, ub), xtol=1e-9, ftol=1e-9)
                p0 = sol.x; f_prev = eval_k(p0)
            c2 = float(np.sum(sol.fun**2)); dof = len(y_s) - len(p0)
            err = np.sqrt(np.diag(np.linalg.pinv(sol.jac.T @ sol.jac)))
            return c2, dof, float(chi2_dist.sf(c2, dof)), p0, err
        return len(idx), fit_k

    for rng_lbl, emin, emax, arc in [
        ("[0.60, 0.90] GeV (Baseline)",               0.60, 0.90,  False),
        ("[0.60, 0.90] GeV (2026 FsQED+NLOPS RMCL2)", 0.60, 0.90,  True),
        ("[0.59, 0.975] GeV (Baseline)",              0.59, 0.975, False),
    ]:
        n_k, fk_fn = run_kloe_internal_block(emin, emax, apply_rc=arc)
        print(f"  KLOE08+10+12 internal fit in {rng_lbl} (N={n_k}):")
        modes_k = [("K0: Common", False, False, False), ("K1: +Scale", True, False, False),
                   ("K2: +Scale+dE", True, True, False), ("K3: +Scale+dE+Slope", True, True, True)]
        if arc:
            modes_k = [modes_k[0], modes_k[2], modes_k[3]]
        for lbl, sc, de, sl in modes_k:
            c2, dof, pv, p, ep = fk_fn(sc, de, sl)
            extra = ""; pos = 8
            if sc: extra += f" | sc10={p[pos]:.4f}±{ep[pos]:.4f}, sc12={p[pos+1]:.4f}±{ep[pos+1]:.4f}"; pos += 2
            if de: extra += f" | dE10={p[pos]*1000:+.2f}±{ep[pos]*1000:.2f}, dE12={p[pos+1]*1000:+.2f}±{ep[pos+1]*1000:.2f} MeV"; pos += 2
            if sl: extra += f" | sl10={p[pos]*100:+.1f}±{ep[pos]*100:.1f}, sl12={p[pos+1]*100:+.1f}±{ep[pos+1]*100:.1f}%/GeV"
            print(f"    {lbl:20s}: chi2/dof={c2:6.2f}/{dof:<3d} ({c2/dof:.3f}, p={pv:.2e}){extra}")

    # KLOE08 single-bin pull identification
    ds_sp = load_datasets(0.60, 0.90, kloe_mode="split")
    r_k08 = run_joint_fit(ds_sp, ["KLOE08"], n_conf=4, n_iter=3)
    d08 = ds_sp["KLOE08"]
    f08 = eval_dataset_model(d08, r_k08["p"])
    C08 = get_cov(d08, f08)
    diff08 = d08["y"] - f08
    contrib08 = diff08 * (np.linalg.inv(C08) @ diff08)
    top3 = np.argsort(contrib08)[::-1][:3]
    print("  KLOE08 [0.60, 0.90] top chi2 bins: " + ", ".join(
        f"s={0.5*(d08['slo'][i]+d08['shi'][i]):.3f} (dchi2={contrib08[i]:+.1f})" for i in top3
    ))
    assert np.isclose(0.5 * (d08["slo"][top3[0]] + d08["shi"][top3[0]]), 0.495)
    assert np.isclose(0.5 * (d08["slo"][top3[1]] + d08["shi"][top3[1]]), 0.565)

    # Full 9-block split-KLOE global fit (Baseline all/drop2 + 2026 scenario-matched bin-by-bin RC on drop2)
    other_names = ["CMD-3", "BaBar-09", "BESIII", "SND20", "CMD-2", "SND06"]
    def run_split_global_suite(drop_out=True, rc_mode="Baseline", full_ladder=False):
        m = (k_elo >= 0.60 - 1e-6) & (k_ehi <= 0.90 + 1e-6)
        if drop_out:
            m = m & ~((k_all_id == 0) & (np.isclose(k_all_s, 0.495) | np.isclose(k_all_s, 0.565)))
        idx = np.where(m)[0]
        id_k = k_all_id[idx]; elo_k = k_elo[idx]; ehi_k = k_ehi[idx]; em_k = k_em[idx]
        fk = np.ones(len(idx))
        ds_o = copy.deepcopy(ds_rho)
        if rc_mode in ("FsQED_full", "FsQED+NLOPS"):
            for kid, scen in [(0, "KLOE_SA"), (1, "KLOE_LA"), (2, "KLOE_SA")]:
                mm = (id_k == kid)
                fk[mm] /= (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"][scen], "K_full", em_k[mm]))
            ds_o["BESIII"]   = apply_bin_shift_ds(ds_o["BESIII"],   1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["BESIII"], "K_full", ds_o["BESIII"]["e"])))
            ds_o["BaBar-09"] = apply_bin_shift_ds(ds_o["BaBar-09"], 1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["B"],      "K_full", ds_o["BaBar-09"]["e"])))
        if rc_mode == "FsQED_2g":
            for kid, scen in [(0, "KLOE_SA"), (1, "KLOE_LA"), (2, "KLOE_SA")]:
                mm = (id_k == kid)
                fk[mm] /= (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"][scen], "K_2g", em_k[mm]))
            ds_o["BESIII"]   = apply_bin_shift_ds(ds_o["BESIII"],   1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["BESIII"], "K_2g", ds_o["BESIII"]["e"])))
            ds_o["BaBar-09"] = apply_bin_shift_ds(ds_o["BaBar-09"], 1.0 / (1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"]["B"],      "K_2g", ds_o["BaBar-09"]["e"])))
        if rc_mode in ("NLOPS", "FsQED+NLOPS"):
            m0 = (id_k == 0); m1 = (id_k == 1); m2 = (id_k == 2)
            fk[m0] /= (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["KLOE_SA"], "Delta_HO", em_k[m0]))
            fk[m1] /= (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["KLOE_LA"], "Delta_HO", em_k[m1]))
            fk[m2] /= (1.0 + interp_rc(_RC_TABLES["NLOPS_ratio_2601_19530"]["KLOE_SA"], "Delta_HO", em_k[m2]))
            ds_o["BESIII"]   = apply_bin_shift_ds(ds_o["BESIII"],   1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_pipig_2601_19530"]["BESIII"], "Delta_HO", ds_o["BESIII"]["e"])))
            ds_o["BaBar-09"] = apply_bin_shift_ds(ds_o["BaBar-09"], 1.0 / (1.0 + interp_rc(_RC_TABLES["NLOPS_ratio_2601_19530"]["B"],      "Delta_HO", ds_o["BaBar-09"]["e"])))

        y_k = k_all_y[idx] * fk
        Cst_k = _KLOE195_ST[np.ix_(idx, idx)] * np.outer(fk, fk)
        Csy_k = _KLOE195_SY[np.ix_(idx, idx)] * np.outer(fk, fk)

        def fit_sg(allow_sc, allow_de, allow_sl):
            n_base = 8; k_nuis = 8
            p0 = [0.7745, 1.045, 2.02e-3, 0.22e-3, 0.7823, 0.0, 0.0, 0.0]
            lb = [0.755, 0.90, 1.0e-3, -1.0e-3, 0.780, -1.5, -1.5, -1.5]
            ub = [0.790, 1.20, 3.0e-3, +1.0e-3, 0.785, +1.5, +1.5, +1.5]
            if allow_sc: p0 += [1.0] * k_nuis; lb += [0.85] * k_nuis; ub += [1.15] * k_nuis
            if allow_de: p0 += [0.0] * k_nuis; lb += [-0.005] * k_nuis; ub += [0.005] * k_nuis
            if allow_sl: p0 += [0.0] * k_nuis; lb += [-0.50] * k_nuis; ub += [0.50] * k_nuis
            p0, lb, ub = map(np.array, [p0, lb, ub])
            def unpack(p):
                base = p[:n_base]; pos = n_base
                sc = np.ones(9); de = np.zeros(9); sl = np.zeros(9)
                if allow_sc: sc[1:] = p[pos:pos + k_nuis]; pos += k_nuis
                if allow_de: de[1:] = p[pos:pos + k_nuis]; pos += k_nuis
                if allow_sl: sl[1:] = p[pos:pos + k_nuis]; pos += k_nuis
                return base, sc, de, sl
            def eval_k(base, sc, de, sl):
                sc_k = sc[6 + id_k]; de_k = de[6 + id_k]; sl_k = sl[6 + id_k]
                el = elo_k[:, None] + de_k[:, None]; eh = ehi_k[:, None] + de_k[:, None]
                sq = 0.5 * (eh**2 - el**2) * _GL5_X[None, :] + 0.5 * (eh**2 + el**2)
                sg = sigma_bare_fsr_model(sq.ravel(), base).reshape(sq.shape)
                return 0.5 * (sg @ _GL5_W) * sc_k * (1.0 + sl_k * (em_k - 0.77))
            f_prev_o = {nm: ds_o[nm]["y"].copy() for nm in other_names}
            f_prev_k = y_k.copy()
            for _ in range(3):
                Linv_o = {nm: np.linalg.inv(np.linalg.cholesky(get_cov(ds_o[nm], f_prev_o[nm], True))) for nm in other_names}
                rk = f_prev_k / y_k
                Linv_k = np.linalg.inv(np.linalg.cholesky(Cst_k + Csy_k * np.outer(rk, rk)))
                def residuals(p):
                    base, sc, de, sl = unpack(p)
                    ro = [Linv_o[nm] @ (ds_o[nm]["y"] - eval_dataset_model(ds_o[nm], base, sc[j], de[j], sl[j]))
                          for j, nm in enumerate(other_names)]
                    return np.concatenate(ro + [Linv_k @ (y_k - eval_k(base, sc, de, sl))])
                sol = least_squares(residuals, p0, bounds=(lb, ub), xtol=1e-9, ftol=1e-9, max_nfev=3000)
                p0 = sol.x; base, sc, de, sl = unpack(p0)
                f_prev_o = {nm: eval_dataset_model(ds_o[nm], base, sc[j], de[j], sl[j]) for j, nm in enumerate(other_names)}
                f_prev_k = eval_k(base, sc, de, sl)
            c2 = float(np.sum(sol.fun**2))
            c2_k = float(np.sum((Linv_k @ (y_k - f_prev_k))**2))
            dof = sum(len(ds_o[nm]["y"]) for nm in other_names) + len(y_k) - len(p0)
            err = np.sqrt(np.diag(np.linalg.pinv(sol.jac.T @ sol.jac)))
            return c2, dof, float(chi2_dist.sf(c2, dof)), c2_k, len(y_k), unpack(p0), unpack(err)

        tag = f"{'DROP 2 K08 outliers' if drop_out else 'ALL KLOE bins'} | RC={rc_mode}"
        print(f"  Global 9-block Split-KLOE Fit ({tag}):")
        steps = [("M0", False, False, False), ("M1 (+scale)", True, False, False),
                 ("M2 (+scale+dE)", True, True, False), ("M3 (+scale+dE+slope)", True, True, True)] if full_ladder else [
                 ("M0", False, False, False), ("M3 (+scale+dE+slope)", True, True, True)]
        for lbl, sc, de, sl in steps:
            c2, dof, pv, c2k, nk, u, eu = fit_sg(sc, de, sl)
            print(f"    {lbl:20s}: chi2/dof={c2:6.2f}/{dof:<3d} ({c2/dof:.3f}, p={pv:.2e}) | KLOE chi2/N={c2k:5.1f}/{nk}")
            if sl:
                _, scales, dEs, slopes = u; _, esc, ede, esl = eu
                for ik, kn in [(6, "KLOE08"), (7, "KLOE10"), (8, "KLOE12")]:
                    print(f"      {kn}: scale={scales[ik]:.4f}±{esc[ik]:.4f} ({(scales[ik]-1)*100:+.2f}%), dE={dEs[ik]*1000:+.2f}±{ede[ik]*1000:.2f} MeV, slope={slopes[ik]*100:+.1f}±{esl[ik]*100:.1f}%/GeV")

    run_split_global_suite(drop_out=False, rc_mode="Baseline",    full_ladder=True)
    run_split_global_suite(drop_out=True,  rc_mode="Baseline",    full_ladder=True)
    for rcm in ["FsQED_2g", "FsQED_full", "NLOPS", "FsQED+NLOPS"]:
        run_split_global_suite(drop_out=True, rc_mode=rcm, full_ladder=False)

    # -------------------------------------------------------------------------
    # BLOCK 6: ENERGY-CALIBRATION CONSISTENCY TEST (dE_omega vs dE_rho) + RC
    # -------------------------------------------------------------------------
    print("\n[BLOCK 6] ENERGY CALIBRATION CONSISTENCY TEST: dE_omega vs dE_rho (CMD-3 F_pi FIXED)")
    res_c3 = run_joint_fit(ds_rho, ["CMD-3"], n_conf=4, n_iter=4)
    p_c3 = res_c3["p"]
    print(f"  CMD-3 ref [0.60, 0.90]: chi2/dof={res_c3['chi2']:.2f}/{res_c3['ndof']} (p={res_c3['pval']:.3f}), M_om={p_c3[4]*1000:.3f} MeV")
    all_d = {**ds_rho, **{k: ds_sp[k] for k in ["KLOE08", "KLOE10", "KLOE12"]}}
    print(f"  {'Dataset':10s} | {'dE_omega (MeV)':>16s} | {'dE_rho (MeV)':>16s} | {'z(diff)':>10s} | {'Flank slope (%/GeV)':>20s}")
    print("  " + "-" * 84)
    de_diag = {}
    def fit_flank_slope_only(d_in):
        C = get_cov(d_in, d_in["y"], babar_block_stat=True)
        e = d_in["e"]
        idx_f = np.where((e < 0.765) | (e > 0.800))[0]
        dsub = dict(d_in)
        for k in ["e", "y", "elo", "ehi", "slo", "shi", "errs_tot", "rel_syst"]:
            if k in d_in and d_in[k] is not None:
                dsub[k] = d_in[k][idx_f]
        Linv = np.linalg.inv(np.linalg.cholesky(C[np.ix_(idx_f, idx_f)]))
        sol = least_squares(lambda x: Linv @ (dsub["y"] - eval_dataset_model(dsub, p_c3, scale=x[0], slope=x[1])),
                            [0.96, 0.0], bounds=([0.85, -0.8], [1.15, 0.8]))
        err = np.sqrt(np.diag(np.linalg.pinv(sol.jac.T @ sol.jac)))
        return float(sol.x[1]), float(err[1])

    for nm in ["BaBar-09", "KLOE-comb", "KLOE08", "KLOE10", "KLOE12", "BESIII", "SND20", "CMD-2", "SND06"]:
        d = all_d[nm]
        C = get_cov(d, d["y"], babar_block_stat=True)
        e = d["e"]
        m_om = (e >= 0.755) & (e <= 0.810)
        m_fl = (e < 0.765) | (e > 0.800)
        def fit_sub(mask, mode):
            idx = np.where(mask)[0]
            dsub = dict(d)
            for k in ["e", "y", "elo", "ehi", "slo", "shi", "errs_tot", "rel_syst"]:
                if k in d and d[k] is not None:
                    dsub[k] = d[k][idx]
            Linv = np.linalg.inv(np.linalg.cholesky(C[np.ix_(idx, idx)]))
            if mode == "dE":
                sol = least_squares(lambda x: Linv @ (dsub["y"] - eval_dataset_model(dsub, p_c3, scale=x[0], dE=x[1])),
                                    [0.96, 0.0], bounds=([0.85, -0.015], [1.15, 0.015]))
            else:
                sol = least_squares(lambda x: Linv @ (dsub["y"] - eval_dataset_model(dsub, p_c3, scale=x[0], slope=x[1])),
                                    [0.96, 0.0], bounds=([0.85, -0.8], [1.15, 0.8]))
            err = np.sqrt(np.diag(np.linalg.pinv(sol.jac.T @ sol.jac)))
            return float(sol.x[1]), float(err[1])
        de_om, ede_om = fit_sub(m_om, "dE")
        de_rh, ede_rh = fit_sub(m_fl, "dE")
        sl_fl, esl_fl = fit_sub(m_fl, "slope")
        z = (de_rh - de_om) / np.hypot(ede_rh, ede_om)
        de_diag[nm] = (de_om, ede_om, de_rh, ede_rh, z, sl_fl, esl_fl)
        print(f"  {nm:10s} | {de_om*1000:+6.2f} ± {ede_om*1000:4.2f}    | {de_rh*1000:+6.2f} ± {ede_rh*1000:4.2f}    | {z:+6.2f} sig | {sl_fl*100:+7.1f} ± {esl_fl*100:4.1f}")
    assert de_diag["SND20"][4] < -4.5 and de_diag["KLOE08"][5] * 100 < -6.0

    print("  Flank slope sensitivity to scenario-matched bin-by-bin 2026 FsQED+NLOPS:")
    for nm, scen, nl_grp in [
        ("BaBar-09", "B",       "NLOPS_ratio_2601_19530"),
        ("KLOE08",   "KLOE_SA", "NLOPS_pipig_2601_19530"),
        ("KLOE10",   "KLOE_LA", "NLOPS_pipig_2601_19530"),
        ("KLOE12",   "KLOE_SA", "NLOPS_ratio_2601_19530"),
        ("BESIII",   "BESIII",  "NLOPS_pipig_2601_19530"),
    ]:
        d0 = all_d[nm]
        f_rc = 1.0 / ((1.0 + interp_rc(_RC_TABLES["FsQED_2607_24642"][scen], "K_full", d0["e"])) *
                      (1.0 + interp_rc(_RC_TABLES[nl_grp][scen], "Delta_HO", d0["e"])))
        sl1, esl1 = fit_flank_slope_only(apply_bin_shift_ds(d0, f_rc))
        sl0, esl0 = de_diag[nm][5], de_diag[nm][6]
        print(f"    {nm:10s}: baseline {sl0*100:+5.1f}±{esl0*100:.1f} -> after FsQED+NLOPS {sl1*100:+5.1f}±{esl1*100:.1f} %/GeV")

    # -------------------------------------------------------------------------
    # BLOCK 7: 7x7 PAIRWISE COMPATIBILITY MATRIX & SUBSET TESTS
    # -------------------------------------------------------------------------
    print("\n[BLOCK 7] 7x7 PAIRWISE COMPATIBILITY MATRIX (M0, M1, M2) & SUBSET TESTS")
    for mode_lbl, sc, de in [("M0 (RAW)", False, False), ("M1 (+SCALE)", True, False), ("M2 (+SCALE+dE)", True, True)]:
        print(f"  --- {mode_lbl}: p-val (chi2/dof) ---")
        print("  " + f"{'':10s}" + "".join(f" | {nm:>11s}" for nm in names_7))
        for i, n1 in enumerate(names_7):
            row = f"  {n1:10s}"
            for j, n2 in enumerate(names_7):
                if j <= i:
                    row += f" | {'---':>11s}"
                else:
                    r = run_joint_fit(ds_rho, [n1, n2], allow_scale=sc, allow_dE=de, n_conf=4, n_iter=2)
                    pv = r["pval"]
                    pstr = f"{pv*100:4.1f}%" if pv >= 0.001 else f"{pv:.0e}"
                    row += f" | {pstr:>5s}({r['chi2']/r['ndof']:.2f})"
            print(row)

    subsets = [
        ("S2: 5-exp shape cluster (CMD-3+BaBar09+BESIII+CMD2+SND06)", ["CMD-3", "BaBar-09", "BESIII", "CMD-2", "SND06"]),
        ("4-exp verbatim-cov shape cluster (CMD-3+BESIII+CMD2+SND06)", ["CMD-3", "BESIII", "CMD-2", "SND06"]),
        ("S1: Pre-CMD-3 unscaled cluster (BaBar09+BESIII+CMD2+SND06)", ["BaBar-09", "BESIII", "CMD-2", "SND06"]),
        ("Low/interm scan+BES (BESIII+CMD2+SND06)", ["BESIII", "CMD-2", "SND06"]),
        ("Low cluster (KLOE-comb+BESIII)", ["KLOE-comb", "BESIII"]),
        ("Pre-2026 ISR (BaBar09+KLOE-comb+BESIII)", ["BaBar-09", "KLOE-comb", "BESIII"]),
        ("All energy scans (CMD-3+SND20+CMD2+SND06)", ["CMD-3", "SND20", "CMD-2", "SND06"]),
        ("Pre-CMD-3 scans (SND20+CMD2+SND06)", ["SND20", "CMD-2", "SND06"]),
    ]
    print("\n  --- Subset Compatibility Tests (M0, M1 + scale pull, M2) ---")
    subset_res = {}
    for lbl, sub in subsets:
        r0 = run_joint_fit(ds_rho, sub, allow_scale=False, allow_dE=False, n_conf=4, n_iter=3)
        r1 = run_joint_fit(ds_rho, sub, allow_scale=True,  allow_dE=False, n_conf=4, n_iter=3)
        r2 = run_joint_fit(ds_rho, sub, allow_scale=True,  allow_dE=True,  n_conf=4, n_iter=3)
        subset_res[lbl[:2]] = (r0, r1, r2)
        dc = r0["chi2"] - r1["chi2"]; ds_dof = len(sub) - 1; p_sc = float(chi2_dist.sf(dc, ds_dof))
        print(f"  {lbl}")
        print(f"    M0: {r0['chi2']:6.2f}/{r0['ndof']:<3d} ({r0['chi2']/r0['ndof']:.3f}, p={r0['pval']:.2e}) | "
              f"M1: {r1['chi2']:6.2f}/{r1['ndof']:<3d} (p={r1['pval']:.2e}; dchi2_sc={dc:5.2f}/{ds_dof}, p_sc={p_sc:.2e}) | "
              f"M2: {r2['chi2']:6.2f}/{r2['ndof']:<3d} ({r2['chi2']/r2['ndof']:.3f}, p={r2['pval']:.2e})")

    # -------------------------------------------------------------------------
    # BLOCK 8: COMPATIBLE EXCLUSIVE SPECTRA (S1, S2), COVARIANCE, & a_mu^W
    # -------------------------------------------------------------------------
    print("\n[BLOCK 8] COMPATIBLE EXCLUSIVE SPECTRA (S1 & S2), COVARIANCES, & RBC/UKQCD a_mu^W")
    s_chk = np.array([0.35**2, 0.60**2, 0.77**2, 0.90**2, 1.00**2])
    thW_chk, c_chk = compute_tilde_Theta_W(s_chk)
    assert np.max(np.abs(c_chk - 1.0)) < 1e-6
    print(f"  RBC/UKQCD window kernel norm check: max|norm-1| = {np.max(np.abs(c_chk - 1.0)):.2e}")
    u_1 = np.linspace(2 * M_PI + 1e-4, 1.0, 2001)
    thW_1, _ = compute_tilde_Theta_W(u_1**2)
    sig_c3_1 = sigma_bare_fsr_model(u_1**2, single_fits["CMD-3"][0])
    amu_W_c3_1 = float(np.trapezoid(2.0 * u_1 * K_amu(u_1**2) * thW_1 * sig_c3_1, u_1) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10)
    print(f"  BENCHMARK CMD-3 a_mu^W[<=1 GeV] = {amu_W_c3_1:.2f} (Leplumey-Stoffer 2501.09643: 143.8 ± 0.4)")
    assert abs(amu_W_c3_1 - 143.8) < 0.3

    sub_bins = [
        ("0.60-0.65", 0.60, 0.65), ("0.65-0.70", 0.65, 0.70), ("0.70-0.75", 0.70, 0.75),
        ("0.75-0.78", 0.75, 0.78), ("0.78-0.80", 0.78, 0.80), ("0.80-0.85", 0.80, 0.85),
        ("0.85-0.8832", 0.85, 0.8832), ("0.8832-0.90", 0.8832, 0.90),
    ]
    sub_grids = []
    for _, lo, hi in sub_bins:
        ug = np.linspace(lo, hi, 201)
        sg = ug**2
        twg, _ = compute_tilde_Theta_W(sg)
        kg = 2.0 * ug * K_amu(sg) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10
        sub_grids.append((ug, sg, kg, twg))

    def obs_from_base(base_p):
        vals = []
        val_W = 0.0
        for ug, sg, kg, twg in sub_grids:
            sig = sigma_bare_fsr_model(sg, base_p)
            vals.append(float(np.trapezoid(kg * sig, ug)))
            val_W += float(np.trapezoid(kg * twg * sig, ug))
        I_88 = float(sum(vals[:7]))
        I_90 = float(sum(vals))
        return np.array(vals + [I_88, I_90, val_W])

    def propagate_fit(fit_res):
        base = fit_res["p"][:8]
        cov_b = fit_res["cov_p"][:8, :8]
        v0 = obs_from_base(base)
        J = np.zeros((len(v0), 8))
        for k in range(8):
            dp = max(abs(base[k]) * 1e-5, 1e-7)
            bp = base.copy(); bp[k] += dp
            bm = base.copy(); bm[k] -= dp
            J[:, k] = (obs_from_base(bp) - obs_from_base(bm)) / (2.0 * dp)
        return v0, J @ cov_b @ J.T

    # Reuse S1 M0 and S2 M2 directly from Block 7!
    r_s1_m0 = subset_res["S1"][0]
    r_s1_m2 = run_joint_fit(ds_rho, ["BaBar-09", "BESIII", "CMD-2", "SND06"], allow_scale=False, allow_dE=True, n_conf=4, n_iter=3)
    r_s2    = subset_res["S2"][2]
    assert r_s1_m0["pval"] > 0.25 and r_s2["pval"] > 0.40

    v_s1_m0, C_s1_m0 = propagate_fit(r_s1_m0)
    v_s1_m2, C_s1_m2 = propagate_fit(r_s1_m2)
    v_s2, C_s2_raw = propagate_fit(r_s2)

    I88_s2 = v_s2[8]
    idx_rat = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10]
    f_s2 = v_s2[idx_rat] / I88_s2
    Jf = np.zeros((10, 11))
    for a, k in enumerate(idx_rat):
        Jf[a, k] = 1.0 / I88_s2
        Jf[a, 8] = -v_s2[k] / (I88_s2**2)
    Cf_s2 = Jf @ C_s2_raw @ Jf.T
    assert abs(float(np.sum(f_s2[:7])) - 1.0) < 1e-12
    assert abs(1.0 + f_s2[7] - f_s2[8]) < 1e-12

    sig_s1_invvar = 1.0 / np.sqrt(1.0 / 2.7**2 + 1.0 / 3.6**2 + 1.0 / 3.2**2 + 1.0 / 4.8**2)
    print(f"  S1 (Pre-CMD-3 unscaled M0) : chi2/dof={r_s1_m0['chi2']:.2f}/{r_s1_m0['ndof']} (p={r_s1_m0['pval']*100:.1f}%) | "
          f"I[60-8832]={v_s1_m0[8]:.2f}±{np.sqrt(C_s1_m0[8,8]):.2f} (inv-var norm err ±{sig_s1_invvar:.2f}) | "
          f"I[60-90]={v_s1_m0[9]:.2f}±{np.sqrt(C_s1_m0[9,9]):.2f} | a_W={v_s1_m0[10]:.2f}±{np.sqrt(C_s1_m0[10,10]):.2f}")
    print(f"  S1 (Pre-CMD-3 unscaled +dE): chi2/dof={r_s1_m2['chi2']:.2f}/{r_s1_m2['ndof']} (p={r_s1_m2['pval']*100:.1f}%) | "
          f"I[60-8832]={v_s1_m2[8]:.2f}±{np.sqrt(C_s1_m2[8,8]):.2f} | "
          f"I[60-90]={v_s1_m2[9]:.2f}±{np.sqrt(C_s1_m2[9,9]):.2f} | a_W={v_s1_m2[10]:.2f}±{np.sqrt(C_s1_m2[10,10]):.2f}")
    print(f"  S2 (5-exp shape-compat M2) : chi2/dof={r_s2['chi2']:.2f}/{r_s2['ndof']} = {r_s2['chi2']/r_s2['ndof']:.3f} (p={r_s2['pval']*100:.1f}%) | "
          f"raw CMD-3 fit I[60-8832]={v_s2[8]:.2f}±{np.sqrt(C_s2_raw[8,8]):.2f} (fit-only shrunk err per WP25 Sec. 2.1.1)")
    print(f"  S2 dimensionless shape ratios: f_[60-90]={f_s2[8]:.6f}±{np.sqrt(Cf_s2[8,8]):.6f}, f_W={f_s2[9]:.6f}±{np.sqrt(Cf_s2[9,9]):.6f}")

    anchors = [
        ("S2(CMD-3 anchor)",      380.60, 3.00),
        ("S2(BaBar-26 anchor)",   376.90, 2.90),
        ("S2(BaBar09+26 anchor)", 374.00, 2.60),
        ("S2(S1 inv-var anchor)", v_s1_m2[8], sig_s1_invvar),
    ]
    print("\n  S2 8-Sub-Window Universal Shape Fractions & Conservatively Anchored Spectra [10^-10]:")
    print(f"  {'Sub-window':12s} | {'f_k (%)':>15s} | {'S2(CMD-3)':>13s} | {'S2(BaBar-26)':>13s} | {'S2(BaBar09+26)':>14s} | {'S1(unsc+dE)':>13s}")
    print("  " + "-" * 94)
    for k, (bn, _, _) in enumerate(sub_bins):
        vals_k = []
        for _, I_anc, sig_anc in anchors[:3]:
            vk = I_anc * f_s2[k]
            ek = np.hypot(I_anc * np.sqrt(Cf_s2[k, k]), sig_anc * f_s2[k])
            vals_k.append(f"{vk:6.2f} ± {ek:4.2f}")
        print(f"  {bn:12s} | {f_s2[k]*100:6.3f} ± {np.sqrt(Cf_s2[k,k])*100:5.3f}% | {vals_k[0]:>13s} | {vals_k[1]:>13s} | {vals_k[2]:>14s} | {v_s1_m2[k]:6.2f} ± {np.sqrt(C_s1_m2[k,k]):4.2f}")

    print("\n  S2 8x8 Shape-Fraction Correlation Matrix (pure shape, normalization-independent):")
    corr_f = Cf_s2[:8, :8] / np.outer(np.sqrt(np.diag(Cf_s2[:8, :8])), np.sqrt(np.diag(Cf_s2[:8, :8])))
    for k in range(8):
        print("    " + " ".join(f"{corr_f[k, j]:+6.3f}" for j in range(8)))

    wk = np.zeros(85)
    for i in range(85):
        a = max(k_elo_all[i], 0.60); b = min(k_ehi_all[i], 0.90)
        if b > a:
            u = np.linspace(a, b, 33)
            tw, _ = compute_tilde_Theta_W(u**2)
            wk[i] = np.trapezoid(2.0 * u * K_amu(u**2) * tw, u) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10
    kloe_W, kloe_W_e = float(wk @ _KLOE_COMB_XS[:, 1]), float(np.sqrt(wk @ _KLOE_COMB_COV @ wk))
    print("\n  RBC/UKQCD Intermediate Window a_mu^W[0.60, 0.90] [10^-10]:")
    print(f"    Direct KLOE-comb       : {kloe_W:6.2f} ± {kloe_W_e:.2f}")
    for anm, I_anc, sig_anc in anchors:
        I90 = I_anc * f_s2[8]; e90 = np.hypot(I_anc * np.sqrt(Cf_s2[8, 8]), sig_anc * f_s2[8])
        IW  = I_anc * f_s2[9]; eW  = np.hypot(I_anc * np.sqrt(Cf_s2[9, 9]), sig_anc * f_s2[9])
        diff = IW - kloe_W; sig_d = diff / np.hypot(eW, kloe_W_e)
        print(f"    {anm:23s}: a_mu[60-90]={I90:6.2f}±{e90:.2f} | a_mu^W={IW:6.2f}±{eW:.2f} (vs KLOE: {diff:+5.2f}, {sig_d:+.1f} sig)")

    # -------------------------------------------------------------------------
    # BLOCK 9: REVISED AUDIT OF NOV 2026 BaBar-26 (arXiv:2611.04621) — INCONCLUSIVE
    # -------------------------------------------------------------------------
    print("\n[BLOCK 9] REVISED AUDIT OF NOV 2026 BaBar-26 (arXiv:2611.04621) — INCONCLUSIVE STATUS")
    # 9A. Central-value Wings/Core comparison vs CMD-3 and BaBar-09 + correlation sensitivity scan
    c3_w = ds_all_wide["CMD-3"]
    C_c3_w = get_cov(c3_w, c3_w["y"])
    w_c3_core = trapz_weights(c3_w["e"], 0.60, 0.8832)
    w_c3_full = trapz_weights(c3_w["e"], 0.32698, 1.199168)
    w_c3_wings = w_c3_full - w_c3_core
    I_c3_core = float(w_c3_core @ c3_w["y"])
    I_c3_wings = float(w_c3_wings @ c3_w["y"])
    C2_c3 = np.array([
        [w_c3_core @ C_c3_w @ w_c3_core, w_c3_core @ C_c3_w @ w_c3_wings],
        [w_c3_wings @ C_c3_w @ w_c3_core, w_c3_wings @ C_c3_w @ w_c3_wings],
    ])
    R_c3 = I_c3_wings / I_c3_core
    g_c3 = np.array([-I_c3_wings / I_c3_core**2, 1.0 / I_c3_core])
    err_R_c3 = float(np.sqrt(g_c3 @ C2_c3 @ g_c3))
    corr_c3 = C2_c3[0, 1] / np.sqrt(C2_c3[0, 0] * C2_c3[1, 1])

    I_b26_core, sig_C = 376.9, 2.90
    I_b26_full, sig_F = 520.7, float(np.hypot(3.3, 3.5))
    I_b26_wings = I_b26_full - I_b26_core
    R_b26 = I_b26_wings / I_b26_core
    b09_w = ds_all_wide["BaBar-09"]
    I_b09_core = float(bin_weights(b09_w["elo"], b09_w["ehi"], 0.60, 0.8832) @ b09_w["y"])
    I_b09_full = float(bin_weights(b09_w["elo"], b09_w["ehi"], 0.32698, 1.199168) @ b09_w["y"])
    R_b09 = (I_b09_full - I_b09_core) / I_b09_core
    print("  --- 9A: Wings/Core Comparison (Core [0.60, 0.8832] vs Wings [0.327, 0.60] U [0.8832, 1.199]) ---")
    print(f"    CMD-3    Core={I_c3_core:.2f}±{np.sqrt(C2_c3[0,0]):.2f}, Wings={I_c3_wings:.2f}±{np.sqrt(C2_c3[1,1]):.2f}, corr={corr_c3:.4f}, R_W/C={R_c3:.5f}±{err_R_c3:.5f}")
    print(f"    BaBar-09 Core={I_b09_core:.2f}, Wings={I_b09_full-I_b09_core:.2f}, Full={I_b09_full:.2f}, R_W/C={R_b09:.5f}")
    print(f"    BaBar-26 Core={I_b26_core:.2f}±{sig_C:.2f}, Wings={I_b26_wings:.2f}, Full={I_b26_full:.2f}±{sig_F:.2f}, R_W/C={R_b26:.5f} ({(R_b26/R_c3-1)*100:+.2f}% vs CMD-3, {(R_b26/R_b09-1)*100:+.2f}% vs BaBar-09)")
    print("    Conditional sensitivity across unknown Core-Wings correlation rho_CW (NOT published in arXiv:2611.04621):")
    z_rho0 = None
    for rho in [-0.25, 0.00, 0.25, 0.40, 0.55, 0.70]:
        disc = (2.0 * rho * sig_C)**2 - 4.0 * (sig_C**2 - sig_F**2)
        sig_W = (-2.0 * rho * sig_C + np.sqrt(disc)) / 2.0
        C2_b = np.array([[sig_C**2, rho * sig_C * sig_W], [rho * sig_C * sig_W, sig_W**2]])
        g_b = np.array([-I_b26_wings / I_b26_core**2, 1.0 / I_b26_core])
        err_R_b = float(np.sqrt(g_b @ C2_b @ g_b))
        z_R = (R_b26 - R_c3) / np.hypot(err_R_b, err_R_c3)
        diff2 = np.array([I_b26_core - I_c3_core, I_b26_wings - I_c3_wings])
        c2_2d = float(diff2 @ np.linalg.inv(C2_b + C2_c3) @ diff2)
        p_2d = float(chi2_dist.sf(c2_2d, 2))
        if rho == 0.0:
            z_rho0 = z_R
        tag_r = "  <-- uncorrelated baseline (consistent)" if rho == 0.0 else ""
        print(f"      rho_CW={rho:+.2f} -> sig_W={sig_W:.2f} | err(R)={err_R_b:.5f} | z(R)={z_R:+.2f} sig | 2D chi2(2)={c2_2d:5.2f} (p={p_2d*100:5.2f}%){tag_r}")
    assert abs(z_rho0 - 1.35) < 0.02

    # 9B. Deterministic constrained optimization of I[0.30, 0.50]/I[0.60, 0.8832] over zero-free dispersive space
    print("\n  --- 9B: Deterministic Constrained Optimization of I[0.30, 0.50]/I[0.60, 0.8832] (Zero-Free Dispersive Space) ---")
    print("    Single-experiment dispersive ratios I[0.3, 0.5]/Core & I_side/Core:")
    for nm in ["CMD-3", "BaBar-09", "KLOE-comb", "BESIII", "CMD-2", "SND06"]:
        pt = single_fits[nm][0]
        fn = lambda s, p=pt: sigma_bare_fsr_model(s, p)
        il = amu_integral_func(fn, 0.30, 0.50, npts=401)
        ic = amu_integral_func(fn, 0.60, 0.8832, npts=401)
        isd = amu_integral_func(fn, 0.50, 0.60, npts=201) + amu_integral_func(fn, 0.8832, 1.00, npts=201)
        print(f"      {nm:10s}: I[0.3,0.5]/Core={il/ic:.5f} | I_side/Core={isd/ic:.5f} | <r^2>_pi={charge_radius_fm2(pt):.4f} fm^2")

    p_ref = single_fits["CMD-3"][0]
    u_low = np.linspace(0.30, 0.50, 151)
    k_low = 2.0 * u_low * K_amu(u_low**2) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10
    u_cor = np.linspace(0.60, 0.8832, 201)
    k_cor = 2.0 * u_cor * K_amu(u_cor**2) / (4.0 * np.pi**3 * HBARC2_NB) * 1e10
    sig_low_b26 = float(np.hypot(1.7, 1.4))
    r_low_b26 = 60.70 / 376.90
    z_vs_old_edge = (60.70 - 0.16011 * 376.90) / sig_low_b26
    print(f"    BaBar-26 observed: I[0.30, 0.50]=60.70±{sig_low_b26:.2f}, Core=376.90±2.90 -> R_obs={r_low_b26:.5f}")
    print(f"    Excess over previous random-sample edge 0.16011 (60.35): ({60.70 - 0.16011*376.90:+.2f})/{sig_low_b26:.2f} = {z_vs_old_edge:+.2f} sig (inconclusive)")

    _opt_cache = {"x": None, "val": None}
    def eval_opt(x):
        xa = np.asarray(x, dtype=float)
        if _opt_cache["x"] is not None and np.array_equal(xa, _opt_cache["x"]):
            return _opt_cache["val"]
        mr, b0, c2, c3, c4 = xa
        pt = np.array([mr, b0, p_ref[2], p_ref[3], p_ref[4], c2, c3, c4])
        Il = float(np.trapezoid(k_low * sigma_bare_fsr_model(u_low**2, pt), u_low))
        Ic = float(np.trapezoid(k_cor * sigma_bare_fsr_model(u_cor**2, pt), u_cor))
        d08 = float(np.degrees(delta11(0.8**2, m_rho=mr, B0=b0)))
        r2 = charge_radius_fm2(pt)
        rr = min_root_radius([c2, c3, c4])
        res = (Il / Ic, Ic, d08, r2, rr)
        _opt_cache["x"] = xa.copy(); _opt_cache["val"] = res
        return res

    for ic_lbl, ic_lo, ic_hi in [
        ("Wide I_core in [355.0, 390.0]",           355.0, 390.0),
        ("BaBar-26 +-1sig I_core in [374.0, 379.8]", 374.0, 379.8),
    ]:
        print(f"    Deterministic SLSQP max R ({ic_lbl}) vs conformal-box multiplier M:")
        for M in [1.0, 2.0, 3.0]:
            bnds = [(0.768, 0.780), (1.01, 1.09), (-0.30*M, 0.30*M), (-0.20*M, 0.20*M), (-0.15*M, 0.15*M)]
            cons = [
                {"type": "ineq", "fun": lambda x: eval_opt(x)[2] - 108.0},
                {"type": "ineq", "fun": lambda x: 112.0 - eval_opt(x)[2]},
                {"type": "ineq", "fun": lambda x: eval_opt(x)[4] - 0.92},
                {"type": "ineq", "fun": lambda x, lo=ic_lo: eval_opt(x)[1] - lo},
                {"type": "ineq", "fun": lambda x, hi=ic_hi: hi - eval_opt(x)[1]},
                {"type": "ineq", "fun": lambda x: eval_opt(x)[3] - 0.41},
                {"type": "ineq", "fun": lambda x: 0.45 - eval_opt(x)[3]},
            ]
            starts = [
                [0.774, 1.05, 0.0, 0.0, 0.0],
                [0.778, 1.02, -0.20*M,  0.10*M, -0.05*M],
                [0.770, 1.08,  0.20*M, -0.10*M,  0.05*M],
                [0.776, 1.03, -0.25*M, -0.15*M,  0.10*M],
                [0.772, 1.06, -0.15*M,  0.15*M,  0.10*M],
            ]
            best_r = -1.0; best_info = None
            for x0 in starts:
                res = minimize(lambda x: -eval_opt(x)[0], x0, method="SLSQP", bounds=bnds, constraints=cons,
                               options={"ftol": 1e-8, "maxiter": 200})
                r, Ic, d08, r2, rr = eval_opt(res.x)
                if 107.99 <= d08 <= 112.01 and rr >= 0.9199 and (ic_lo - 0.1) <= Ic <= (ic_hi + 0.1) and 0.4099 <= r2 <= 0.4501:
                    if r > best_r:
                        best_r = r; best_info = (res.x.copy(), Ic, d08, r2, rr)
            x, Ic, d08, r2, rr = best_info
            I_pred = best_r * 376.90
            z_exc = (60.70 - I_pred) / sig_low_b26
            print(f"      M={M:.1f} (|c2|<={0.30*M:.2f}, |c3|<={0.20*M:.2f}, |c4|<={0.15*M:.2f}): "
                  f"max R={best_r:.5f} (I_low={I_pred:.2f}, z_B26={z_exc:+.2f} sig) | Ic={Ic:.1f}, d08={d08:.2f}d, r2={r2:.4f}, min|z_root|={rr:.3f}")
            if ic_lo == 355.0:
                assert best_r > r_low_b26, f"Wide deterministic max R must exceed BaBar-26 obs {r_low_b26}"
            else:
                assert abs(z_exc) < 1.0, f"Constrained excess must be < 1 sigma"

    # 9C. Full 12-interval Table MeV100_p0 audit + bin-correlation proof + split-point sensitivity + 3-window check
    print("\n  --- 9C: BaBar-26 Muon/QED Calibration (Full 12-Bin Table MeV100_p0 & Published Full-Cov QED Test) ---")
    r_mumu_pub = 0.9920
    sig_mumu_tot = float(np.sqrt(0.0030**2 + 0.0031**2 + 0.0033**2 + 0.0043**2))
    z_mumu_unity = (r_mumu_pub - 1.0) / sig_mumu_tot
    p_mumu_qed = float(chi2_dist.sf(125.35, 118))
    p1_lumi_z = 0.0178 / float(np.hypot(0.0101, 0.0052))
    print(f"    Published full-cov QED test [0.21, 1.40] GeV (arXiv:2611.04621 Sec. XIV.E):")
    print(f"      R_mumu = {r_mumu_pub:.4f} ± {sig_mumu_tot:.4f} ({z_mumu_unity:+.2f} sig from unity), chi2/ndf = 125.35/118 = 1.06 (p={p_mumu_qed:.3f})")
    print(f"      Published linear lumi fit (Sec. XIV.F.2, unfolded_lumiFit_p1_allErrors.pdf): p1 = +0.0178 ± 0.0114 GeV^-1 ({p1_lumi_z:+.2f} sig), chi2/ndf = 215.27/308 = 0.70")

    mids = BABAR26_MEV100_MID
    vals = BABAR26_MEV100_VAL
    st   = BABAR26_MEV100_ST
    sy   = BABAR26_MEV100_SY
    tot  = np.hypot(st, sy)
    sig_st_diag = float(1.0 / np.sqrt(np.sum(1.0 / st**2)))
    sig_sy_diag = float(1.0 / np.sqrt(np.sum(1.0 / sy**2)))
    print(f"    Direct proof of strong positive bin-to-bin correlations in Table MeV100_p0:")
    print(f"      Naive 12-bin diagonal global errors: stat={sig_st_diag:.2f} permil, syst={sig_sy_diag:.2f} permil")
    print(f"      Published correlated [0.21, 1.40]  : stat=3.00 permil ({3.0/sig_st_diag:.2f}x larger), syst=1.70 permil ({1.7/sig_sy_diag:.2f}x larger)")

    print("    All-12-bin diagonal fits (INCLUDING previously omitted [1.35, 1.40] = -14.5±4.7±1.6 permil; still ignores bin correlations):")
    for lbl, err in [("stat-only (12 bins)", st), ("stat+syst diag (12 bins)", tot)]:
        w = 1.0 / err**2
        avg = float(np.sum(w * vals) / np.sum(w)); eavg = float(1.0 / np.sqrt(np.sum(w)))
        c2 = float(np.sum(((vals - avg) / err)**2))
        X = np.column_stack([np.ones_like(mids) / err, (mids - 0.77) / err])
        th, _, _, _ = np.linalg.lstsq(X, vals / err, rcond=None)
        cov = np.linalg.inv(X.T @ X)
        c2_lin = float(np.sum(((vals - (th[0] + th[1] * (mids - 0.77))) / err)**2))
        print(f"      Constant [{lbl:24s}]: avg={avg:+.2f}±{eavg:.2f} permil, chi2/dof={c2:.2f}/11 (p={chi2_dist.sf(c2, 11):.3f})")
        print(f"      Linear   [{lbl:24s}]: slope={th[1]:+.2f}±{np.sqrt(cov[1,1]):.2f} permil/GeV ({th[1]/np.sqrt(cov[1,1]):+.2f} sig), chi2/dof={c2_lin:.2f}/10 (p={chi2_dist.sf(c2_lin, 10):.3f})")

    print("    Split-point scan across ALL 11 interior splits (all 12 bins, diagonal errors; pre-look-elsewhere & pre-correlation):")
    for k in range(1, len(vals)):
        w = 1.0 / tot**2
        alo = float(np.sum(w[:k] * vals[:k]) / np.sum(w[:k])); elo = float(1.0 / np.sqrt(np.sum(w[:k])))
        ahi = float(np.sum(w[k:] * vals[k:]) / np.sum(w[k:])); ehi = float(1.0 / np.sqrt(np.sum(w[k:])))
        step = ahi - alo; estep = float(np.hypot(elo, ehi))
        ws = 1.0 / st**2
        alos = float(np.sum(ws[:k] * vals[:k]) / np.sum(ws[:k])); elos = float(1.0 / np.sqrt(np.sum(ws[:k])))
        ahis = float(np.sum(ws[k:] * vals[k:]) / np.sum(ws[k:])); ehis = float(1.0 / np.sqrt(np.sum(ws[k:])))
        z_st = (ahis - alos) / float(np.hypot(elos, ehis))
        split_E = BABAR26_MEV100_EDGES[k][0]
        print(f"      split k={k:2d} (E={split_E:.2f} GeV): lo={alo:+6.2f}±{elo:.2f}, hi={ahi:+6.2f}±{ehi:.2f} -> step={step:+6.2f}±{estep:.2f} ({step/estep:+5.2f} sig diag; {z_st:+5.2f} sig stat)")

    # 3-window (BaBar-26 - BaBar-09) comparison (pure scale vs scale + mu->pi)
    Imu_3 = np.array([
        amu_integral_func(sigma_mumu_bare_fsr, 0.30, 0.50),
        amu_integral_func(sigma_mumu_bare_fsr, 0.50, 1.00),
        amu_integral_func(sigma_mumu_bare_fsr, 1.00, 1.40),
    ])
    I09_3 = np.array([57.6, 445.9, 9.7])
    dI_3 = np.array([60.7 - 57.6, 454.6 - 445.9, 10.6 - 9.7])
    err_3 = np.array([
        np.hypot(np.hypot(1.7, 1.4), np.hypot(0.63, 0.55)),
        np.hypot(np.hypot(2.6, 2.5), np.hypot(2.1, 2.5)),
        np.hypot(np.hypot(0.16, 0.34), np.hypot(0.10, 0.08)),
    ])
    delta_A = float(np.sum(dI_3 * I09_3 / err_3**2) / np.sum(I09_3**2 / err_3**2))
    chi2_A = float(np.sum(((dI_3 - delta_A * I09_3) / err_3)**2))
    X3 = np.column_stack([I09_3 / err_3, Imu_3 / err_3])
    th_C, _, _, _ = np.linalg.lstsq(X3, dI_3 / err_3, rcond=None)
    cov_C = np.linalg.inv(X3.T @ X3)
    chi2_C = float(np.sum(((dI_3 - (th_C[0] * I09_3 + th_C[1] * Imu_3)) / err_3)**2))
    z_eps = float(th_C[1] / np.sqrt(cov_C[1, 1]))
    print(f"    3-window (BaBar-26 - BaBar-09) check (diagonal window errors):")
    print(f"      Pure scale ({delta_A*100:+.2f}%): chi2/dof={chi2_A:.2f}/2 (p={chi2_dist.sf(chi2_A, 2):.3f}) — already acceptable")
    print(f"      Scale + mu->pi: scale={th_C[0]*100:+.2f}±{np.sqrt(cov_C[0,0])*100:.2f}%, eps={th_C[1]*100:+.2f}±{np.sqrt(cov_C[1,1])*100:.2f}% ({z_eps:+.2f} sig), chi2/dof={chi2_C:.2f}/1 (p={chi2_dist.sf(chi2_C, 1):.3f}) — inconclusive")
    assert chi2_dist.sf(chi2_A, 2) > 0.10 and z_eps < 2.0

    elapsed = time.time() - t0
    print("\n==========================================================================")
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s (exit code 0).")
    print("==========================================================================")

if __name__ == "__main__":
    main()
