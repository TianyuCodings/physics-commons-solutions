#!/usr/bin/env python3
"""
verify.py — Self-contained verification script for Physics Commons PC-006492 (PC-6492):
"Existence and sign of late-time dark-sector energy transfer in the xi-index scaling
interacting dark energy model."

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access, no external files.

Embedded published observational datasets (full covariances):
  1. CamSpec PR4 compressed early-Universe CMB (theta_*, omega_b, omega_bc):
     Lemos & Lewis (2023, arXiv:2302.12911); DESI DR2 Appendix A Eqs. (A1)-(A2) (arXiv:2503.14738).
     Plus SimpleMC's built-in PLK18 compressed CMB (SimpleCMBLikelihood.py, lines 85-92) and
     DESI DR1 BAO (desi_2024_gaussian_bao_ALL_GCcomb_*) for exact Suite A reconciliation with arXiv:2607.12283.
  2. DESI DR2 BAO (13 measurements + 13x13 cov): Abdul Karim et al. (2025, arXiv:2503.14738, Table IV).
  3. Cosmic Chronometers (15 H(z) + 15x15 stat+sys cov): Moresco et al. (2020, arXiv:2003.07362).
  4. Union3 SNe Ia (22 bins + 22x22 cov): Rubin et al. (2023, arXiv:2311.12098).
  5. Pantheon+ SNe Ia (z_HD > 0.01, 1590 SNe, 26-knot cubic-spline sufficient-statistic
     reduction reproducing full 1590x1590 marginalized chi2 to |dchi2| <= 6.3e-5): Brout et al. (2022, arXiv:2202.04077).
  6. DES-Dovekie SNe Ia (1820 SNe, 26-knot cubic-spline sufficient-statistic reduction
     reproducing full 1820x1820 marginalized chi2 to |dchi2| <= 3.0e-5): Popovic et al. (2025, arXiv:2511.07517).
  7. SDSS/eBOSS DR16 BAO/AP-marginalized RSD f*sigma_8 (6 pts, Alam et al. 2021, arXiv:2007.08991 Table 3)
     + 6dFGS (z=0.067, Beutler et al. 2012, arXiv:1204.4725), and Sagredo et al. (2018, arXiv:1806.10822) 22-pt RSD.
  8. ACT DR6 CMB lensing amplitude A_lens = 1.013 +/- 0.023 (Qu et al. 2024, arXiv:2304.05202)
     and Planck PR4 NPIPE A_lens = 1.004 +/- 0.024 (Carron et al. 2022, arXiv:2206.07773).
  9. Relaxed galaxy cluster baryon mass fraction h^(3/2)*Omega_b/Omega_m = 0.096 +/- 0.013
     (Mantz et al. 2022, arXiv:2111.09343, Table 2).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import zlib
import base64
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy import optimize, linalg, special

def _dec(b64_str, shape):
    raw = zlib.decompress(base64.b64decode(b64_str))
    return np.frombuffer(raw, dtype=np.float64).reshape(shape).copy()

# ==================== EMBEDDED OBSERVATIONAL DATA ====================
# Provenance SHA-256 prefixes (first 16 hex chars) of public source tables:
#   desi_gaussian_bao_ALL_GCcomb_mean.txt: 9ac154ab583ce759
#   desi_gaussian_bao_ALL_GCcomb_cov.txt: 252a143274c8a07c
#   HzTable_MM_BC03.dat: ea69b76218717aae
#   data_MM20.dat: 577ac2f346e346fe
#   Union3/lcparam_full.txt: a840fe71c606bda1
#   Union3/mag_covmat.txt: 64c79abd24bf5154
#   PantheonPlus/Pantheon+SH0ES.dat: 1cb0fc379ef066af
#   PantheonPlus/Pantheon+SH0ES_STAT+SYS.cov: abf806d966485e64
#   DES-Dovekie/DES-Dovekie_HD.csv: c614821f2108f972
#   DES-Dovekie/covtot_inv_000.npz: ffd3124b32148b13
#   fs8Diagram.txt: d07c66bd2d74222d
#   fs8Diagram-cov.txt: 4282e4f71f79f811
BAO_Z = np.array([0.295, 0.51, 0.51, 0.706, 0.706, 0.934, 0.934, 1.321, 1.321, 1.484, 1.484, 2.33, 2.33], dtype=np.float64)
BAO_VAL = np.array([7.94167639, 13.58758434, 21.86294686, 17.35069094, 19.45534918, 21.57563956, 17.64149464, 27.60085612, 14.17602155, 30.51190063, 12.81699964, 8.631545674846294, 38.988973961958784], dtype=np.float64)
BAO_QTY = ['DV_over_rs', 'DM_over_rs', 'DH_over_rs', 'DM_over_rs', 'DH_over_rs', 'DM_over_rs', 'DH_over_rs', 'DM_over_rs', 'DH_over_rs', 'DM_over_rs', 'DH_over_rs', 'DH_over_rs', 'DM_over_rs']
BAO_COV = _dec((
    "eNoTPMJ8xHZ7uT0DnQCja7mIBPtc+891ft2HNi7YTyt7YOb7svlbfek6Tjf/zfop/K5m8gL71dtWHKwLmEEz/8HMb7z7+rxd"
    "5x66+e8IK6OR9tlZ9hH3TjuaKLbTzH8w89vkWrh3bFxCN/8tzfSuDv2+y/7Ls5wLTrvm0sx/MPOzNnyoF724km7+e371srLU"
    "ikf2F15aXb705wTN/Acz300zcGK2zkW6+Y/zSvypB69a7B/XCTI93jidZv6Dmb8q6pt4m/glewB+DGwI"
), (13, 13))

CC_Z = _dec((
    "eNoBeACH/z9XW7G/7MY/3+ALk6mCyT/2l92Th4XWP9obfGEyVdg/qmBUUieg2T/nHafoSC7bP4C3QILix9w/sVBrmnec3j9+"
    "jLlrCfniPxzr4jYawOU/j1N0JJf/6D+IY13cRgPsP2Q730+Nl/A/AiuHFtnO9T9xPQrXo3D/P/3yPfg="
), (15,))

CC_H = _dec((
    "eNrjur64wHZXkIMtF5CxN8ghaIdc6+uNIQ4MIHAgxGGd+8MqEbtgh9bXgTvkjoZC5A3DHUDKba1CHIxB4HOkQxoIPAuD6FOI"
    "gvDd4iG0WTJEnCEFQgekOwAAvKInyA=="
), (15,))

CC_COV = _dec((
    "eNo9lf9T0wUcxpGJVOSVXmkgrtIrEHVs++yzz2ewwaNOUhgkq1NBHSgqiIoExjkD+TIOmALD04rpkGR+OfOmhqkouNvScOcX"
    "7MymF6eSKM4SQU+0Jif5y/vzFzz3PO/n9bzfatcvu+6Pg3VX5rXKUimWbuTmfsTLMfk9R8EbtXIURjpsrQo52u//LS5+weLL"
    "D2XD2ReVMF1Oqk4sYLCmxH+4eUiFrCPGloliFmr3PV25icVI0thnO07PgL8nQdKpZVFpDxN1lEvw6ZvKdb0emaC30Ds6bc9s"
    "LVoM19SaWDnCulpcjEUOVC141cXJoRH5RJqXLBb1bvtH16XEaq1xZtPXDJpctfw7fhXmfBa84vjHLDp2WzIl1Sy8g52bip0z"
    "UC6+b86Zx0LRX2d8WiWB51j/8v5LMsEf6Z3a6on5xJuLmS1DF7q3KCCL1YekiRW4ne98OC+BR559pHZZtArbfQeOp5SwyGN9"
    "oVePqhHsmGIbu5DDntAnF8WdHB7dXDk01RkNf8q/FZfLOMy/s5IP75ZiQdhjnfIgI+RJ/kjvoCmvTVu1BoMZrvCQbxS4uuO2"
    "e/pJHgHh4sB8uwp154Ljl/aw8OSPW8YrNFhgXbmz3s0htdFr/o7h0a23Lm+PkMLnudc3tZ/DrRT1hPORMqzrGznTPkoh3I/y"
    "JH+klxmyUzttwACRJWP+lNk8Omvu/hE4XQXfsCb5gJFFfEfCOfdhNdaeWNF/JZVDVmPBrrrX+qLjdRx+jkZiruSL68Ucxtl+"
    "j3z3phSLpTMcFjsj9IXuR3mSP9KTR90Z2lyYhcre53qDIQ7yrJCotocqjO5pF/2om4XCwIGoqKmv855k3P/LITWO/Wo7VCRm"
    "oAs/6c9apMbckjbvM70C+/KbDZJWTugn9YXuR3mSP9I7Erl5ffrZHIhkje9vuBsDn5ZxWJ/Ogqc+c69OpsGWF4ldAWc1MB2t"
    "PW/2MvCcdJ/OztagSWV2jZ/Awucz3frpW17ggfpJfaH7UZ7kj/RQc631P0k64kunOWP2xuH7/ZM3OH08VlWsQk+GClsvBdo7"
    "HkkRk3wlZ9REFSbrE3YHvZJh8EQzGL9C4I94oH5SX+h+lCf5I73MM7BE23Ow5LfFDvMPQOoHcaU1A0BS0FArb1Fiabn1eqgL"
    "4NIz9KogHqlLTP6RALXAO/FHPFA/qS90P8qT/JHe/j/XZs+0LYSpQnRRVR+L0cbTDYNZchzlW5MT42JhLUrXHTAzmCTbHmG7"
    "oBT2hXgn/ogH6if1he5HeZI/0rtqKLCtD12NTrf9RodTDm1ZSt82VyzMedVIfcDgyOVNA08UnLBntC/EO/FHPFA/qS90P8qT"
    "/JGeKq1pTARfgGjp88HsCjmeN+W2nWqIwlfjFY/TXkqE/aQ9o30h3ok/4oH6SX2h+1Ge5I/05twYHnX7gRGLnp4v2+dgUPjX"
    "jbdznyiFvab9pD2jfSHeiT/igfpJfaH7UZ7kj/RkK6Rhqd0NKEoe83nMRqnwH2ivaT9pz2hfiHfij3igflJf6H6UJ/kjPd0Y"
    "64W2dDv+ByOsDVU="
), (15, 15))

U3_Z = _dec((
    "eNqbNRMEVtrPAtM77Y3B4DCUf9KeAQwuQMUv26eBwTWo/E37s2dA4A5U3QOo+EOo+sdQ+SdQfc+g6l5A1b20T83XfN699429"
    "oetOk7qH7+072af47mz6aB8pzF3juv2z/Ru9gKAEx2/2rikRR6UlmRwAGOdN2A=="
), (22,))

U3_MAG = _dec((
    "eNoBsABP/0HWU6uvUEJAz57L1CQeQ0DvdOeJ55JDQNAKDFnd6kNAjZqvko8rREAZBFYOLWhEQL1uERjrmURAUpj3ONPIRED3"
    "Bl+YTOlEQOOKi6NyEUVA5KJaRBQtRUDtZHCUvExFQKpiKv2EZUVAOxixTwB5RUCtwmaAC5BFQF6AfXTqqEVA/Io1XOTSRUAg"
    "8SvWcAFGQHxD4bN1GEZADkqYaftJRkARww5j0mtGQL/09uei/0ZAGVFOoA=="
), (22,))

U3_COV = _dec((
    "eNpFV3lcjukarpTlqEkxlopUopRQWpTmHpSlMaZUIs10CsdkH7Km43m+j5DCNC1IRMqeXSbKlLLEUY6lUDRZ2lNHiwjn/v2m"
    "65u/3t/b9/R993vd1/beL9BvGnNAkjzucdPlK0GFh9c0HnshKP2B+7OwXwVZeSiO7DgnKCiz7tKmZP68r1LZkCLIc3+PkNyD"
    "gppMNujdOCxI0898yK1UQWfCEzTu8ufu8R4pb48JqnlWpx7E57qbzjkl+f5f06KiW9IEFZhOfZ1xVJBO+Kn9OYcELR9YYVbC"
    "3+8+7vWq6TGCwguKDjWcFbRi+B+b/nNaULyf9/yhV4RqznD7C4PeGQka4f9geayDIPM757eX6QoqenvN77GpoNxuViM6DARN"
    "Xblw2c+GfFWPby4aIKib2ahVvoME1ak1/lRnIkh5cq/5L2aClq7uNmrFMEERFtXFSv7/YoOP9wbwfYtte9cQviZ3D696byko"
    "NGBYZV++P2mopxbG/19x/YCRdj9Bj073Cqm0EtQlxdD5grWgbb5r8kNd/sYTc1bvbrNsCZV0vNmuaU8en6t79Y+nHwS5nVuy"
    "8U6FoL291TNv1wuK0tw8zbBKULOXg7f2/wQ5ZRX89Jivq/N2rmluEfRhV+yKrFY+f7qP2uImQUvumz5Yzn/fmmiUF9cmyPda"
    "TsP2DkE5NjoL1Pnc2eGfn/Ti/19fb79cwb+ztdo9xu2TIN0rWfNsNSQZV02wWtJDqvYOPDFnsOYPdJOf42LvjpKB6YKs6/O1"
    "up0XFO1Zph9/UpBx6CkTeYZ5c/p7j+fMF5/cigHxlwRVrmxfe5yvLpN0L8/LEdRL59ZkR95ja3pRoAPf+10wIbfrgmxXOJWt"
    "zRdkmJEwJ+gPQV9+2xJ0LUNQ9omhgRn8vXvtojP68bmDjkqD3FzmT7Nn5faXf/MTeweemLO0NOJam60kZ9vY8JIiQXssXYyX"
    "Ma5+hufeJzzh7zuk3mrC9wddK6fWvRFkEi1m3KkV1NNlmOl3jGOh/VdvVr7jvS7tP7eMv3e5putiM8b1+gL9qx/UJCU4LHwZ"
    "/17Q4M8Z6+bUCXo6PNvj3itB6vWLlr1t5+eK+WLb46OgsW/u5beYSpWOwE/sHXhizkX3q9U8LSXNs9kXHnuLeXvCXseVn1e/"
    "YOv47SWspytWvbvwvWdSsH7Xcj5fM6FZ762gRP/za9P5ebze1+uUMC9abIocJM8f0G/Kgvc8p01aZusT5oHrzjUTz70W1ON5"
    "ok94maDtjbYNlnz+vO+Q7G/584kBxcEHBkqV3qEj8BN7B56Y0/F0UrDpdEmnZqZYPi8W9KtizQZH5p/b1UkFrozP3CbFQi2e"
    "Y4Lph/DqL4Islj3utYfxWZcwrvW5uqQtxqk647tKymusigxgPqqH2IYYMz/t8jQVD3i+u1r+s4xrBGUGd5t8hPEvDQt80sjn"
    "n1v2HbZguFT5EvQOHc3u5Cf2Djwxp/bDuyc27paUW/CueBA/x47r2lm2PE/KB4fqJp77aG5b1BtNSS+yJph7NAvqf1PL/BXP"
    "1VB+btoLvnrvTk327C6pMSPvwGYtSfGOA39M4+feNC395PRqQZFRv599zc9pu7OyOIjnju3iPKx0hFT5J3zJZsZfeoeOwE/s"
    "HXhiztr8Plp2jyXtT1uv28r4WNS6a3YdJOnlqPZL5Yyf08WiYLW+kiJGjm47qCfJf/SXcjMDSdlXD7ttMJL0/VJP9eP2kkzv"
    "WGQ38L6TT3kfbNKXNPlRRtOxoYy/erT2/WGcD08+ufjMkiqfh3/Cl6B36Aj8xN6BJ+Zs7Fl6dEkT//7Z/uNTGgXNSDrSr2ws"
    "6+PPF1H6vSXtOvY5t3qIpJ3Jl4dG8u9v8fb7OsOGeSFCUoNnSvq6wMc6hfcd4bNr+oL+jLf2peiOkZJmx2n9t2WUJLdfCj2G"
    "/yxVeQSfh3/Cl6B36Aj8xN6BJ+aMuq/jNNRZQePXJx2tZ/7eu77Wea6vJNe2mwnnGa+06OOHEr+RVOT/yTtxHM+nXfewj4+k"
    "bV9euZywllRvevXVPp73RH7otjwHSfqpi1cN5nNPf5tp8CFAqnITeQSfh3/Cl6B36Aj8xN6BJ+Z8YDWmauJmBRWlT7mXxHz1"
    "SD/c3sE5RF9lFq/wZ9z7p+pPCmL+d5j7Za+W5KWzMb6Y51pW9c3FQYz7TYOTU8u/k1RTbN+3dYqk+cF73cKUUpXvyE3kEXwe"
    "/glfgt6hI/ATeweemDN0RM3mnN5KirW+sdVuoaS4UZ/H5SZyTuW+tfcNk2SVZpN2cY+kiTl7ysp4vo+jLyc9mSopQPH7wFvM"
    "kx6hOW7v/CQFOnqMTTksVT0E+Y7cRB7B5+Gf8CXoHToCP7F34Ik5U/Uc25bsVlJNoLUycAvj2HZg8Mwzkm6vuWe+JIZ1YLhu"
    "VkkI+0ekT3X3iayzOF0HjUBJWUVGqwt5D8lvu2gcypKqvoQegnxHbh7vzCP4PPwTvgS93+rUEfiJvQNPzKlxbfr40rVKiu+1"
    "09ephHkaGL44WUdBXcvPOxfMYH4UP1swcqmklpi427WsLyMySaqdJ2lRn75v4rKlqtehL6GHIN+Rm8gj+Dz8E74EvUNH4Cf2"
    "DjwxZ35CxVK1TCWFZPttmMD+bhf3w7SADkmZOnKQF/Oqqnx2ofsuxrOk/bLlUUlfeh6t9fosVf0TvQ59CT0E+Y7cRB7B5+Gf"
    "8CXoHToCP7F34Ik5d2x66bV8bQQ9dHka1C4l/TvG3yc5XEFq5PXIqFDSj3u9T31i3q5r0jArzJeqnoz+iV6HvoQegnxHbiKP"
    "4PPwT/gS9A4dgZ/YO/DEnKtvZzr1SYygk2EWRhatkooVpXfK/BSkvm/MZt1vFdRl3dzUPpcVqj6Pnoz+iV6HvoQegnxHbiKP"
    "4PPwT/gS9A4dgZ/YO/DEnE37si3sS3dQmLz06cUNJaW/3PZPg1h+7tePLxrflKr3DvR59GT0T/Q69CX0EOQ7chN5BJ+Hf8KX"
    "oHfoCPzE3vWUf+GJOWdXeE7WWxhFy+562/r5bKEpkfPtal5Eqt6P8N6BPo+ejP6JXoe+hB6CfEduIo/g8/BP+BL0Dh2Bn9g7"
    "8MScPW4Vb4w7so1GOzeZxvqsVL3H4f0I7x3o8ys7ezL6J3od+hJ6CPIduYk8gs/DP+FL0Dt0BH5u6Ny77MQTc+7+c9e+xJgs"
    "+j/OcidE"
), (22, 22))

PP_Z = _dec((
    "eNoB0AAv/x+i0R3EzoQ/a/VrFckGrj8ZT76GdAW8P0OISz+t08Q/NGYDNmH4yz98gkWjbbrRP27QlvqoptU/atY3xRfD2T+O"
    "cZFHChLeP5KHwJn2SuE/swfTgqWo4z+emLm5ZiPmP50EaXWfvOg/pjQYEsZ16z+z/ezjYlDuP2bL4okIp/A/93tNwz848j8s"
    "LP/nuNzzP5QhHZhglfU/2iJTzy5j9z9DjGFwJ0f5P6gqXtdaQvs/Liv6cuZV/T8/YSNl9YL/Px+krZVg5QBAgT6RJ0kXAkCF"
    "G2bH"
), (26,))

PP_CHAT = _dec((
    "eNpjeHR49W0+vQMMq25NdPqte4ChyMZr7gUgbdLL2LITSCs97dXuAtI94ae8soF0zbOA5fZAusO35IcBkPZK39/DCaSjlm/4"
    "yQykF615V3Ne5wADi9qj5YeB9JFzTjlrgPQyDnX3fUD6mO1bq0Ig/ctx5bXp2gcYDtjNePYYSE96HG7aBKQZLphf/Qmkp5w3"
    "VY4BqnvwRP/6fCC/5l8i43Egfe+AhW+YwQEGC5MD/9c4OTDMWHS8IqTYgcFD48vtFO0DAL0FXPw="
), (26,))

PP_F = _dec((
    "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"
    "/wM8BqU6"
), (26, 26))

PP_CHI20 = 1372.30994017395
DD_Z = _dec((
    "eNoB0AAv/3CZ02UxsZk/4FqhguqRrD/DmKJN6mG2P//QR/L5uL4/owb0PgCowz864xtCdBTIPy6vtKXVosw/Smk5TxSq0D+l"
    "OFmWvBTTP1qSIKztkdU/gSD5tjUi2D+CsYUfJ8baP0e2S7FYft0/kKAr3rIl4D9Ig/Ab95bhP18N/3JLE+M/5rAwvASb5D/7"
    "chtbei7mP9vCkFEGzuc/U9axUwV66T9FBp7c1jLrP3jIv0Pd+Ow/FQe90n3M7j9r3QduEFfwPy/pJekYT/E/5ssLsI9O8j+X"
    "mWn+"
), (26,))

DD_CHAT = _dec((
    "eNoB0AAv/9rcco/YkN+/AstXiI+P27/ekryZzznbv4eJzSUwcti/w1RpiM4G1b+83kXUF1zUv4gy0hpl/My/fyyuH4mgyL9C"
    "F4m95RfDv+hZdGLdYLi/bVwQLY97t7+6/9F9GAOZv25L3VMtG58/2AFpdrvPpz8kDPItGEexP8jIxLGx6sI/l4MwyuULxj8D"
    "qu0ge1TKP7i1JJoY7c8/wLcx0ARh0D95wwZZH2LSP6fnEGFKQNM/Hmzo3K9r2D9K/egGklXTPz1oY/qcudc/1X09iDG51T+B"
    "R23B"
), (26,))

DD_F = _dec((
    "eNo9mIc/F/r3x0uKyJ6Ja30QpYwP2Z83faz4lJG9d9lbZqTILCoNt2WkkNXntoiTpHuNUihF18hXKddIKZX69Xg4fn/CeZzz"
    "er2er1P2pk8rbuIyMYzlXZ+x6wg52mFum9lQACov60Pn2mJIqOCU4LpIP0hxbNms4mIKot9kqgteB0DI39WlkTv2w6LwDqXT"
    "lwPgWEFgpdW9IBBWuAEn/HxgQ1BOWug6TxB6uk7wi7w3tGfmBmsvOEMUrW8nh64veE/a780dcIH14ibqUqF+sGrGcr3HL0+4"
    "xLzCG3TEEPI7AnZl/0GHg17t9red5MmetPu/Hn6WJ8fCwwfMKOyweuymdGbKUIu87Zy8Qv93mmtP26rIKEGyF+d4UWOrNrSb"
    "SSD31Yfy8ZPwYsJjY51fLJHg6Vbl8YoAmTRujvpIH2ijMv8TUouHn9+DuxO1kwGcxVuVDBLh7KzDritvE8AtwMthuCEGHObK"
    "7mtW7oPxhgDtX+PBMJtULj5cHQTqx/ka+V2T4ZhCZmqkaAQwdJWobdXxcDpT/WeJWBJ4yDmqXEpyBdPuhtJpbmcwOJpoExNo"
    "Qmb9tHMHmvWI+e6qkOFiCiR4TVbPbRaFqY7HLSl3pYjTx5sPv4AmycF93MQ5tPPpP45cKiM7OllShr6nwV7twetXOb2IaZDM"
    "9EY+Y+g6/c9zXg120pVDUxHcp0E0qzQP5ZrSiGkoZ1Dhkg2JZv984IQEL+zNleZ48cSUxGorc4i+cSBB3p1/UfxNiZhs5Uzi"
    "cSXQbjNP0gyVIXNPFc/v+2VFUmVuiQVWGkGp27cuM0kdKNT6ULJdjBM+Vvy9FOEuSx5/MBTIvtFHY5y2CLglLg30C/Qaa4Wv"
    "Lev1ZsXy7/JBYjCbnWT0GE0Z72oQ96GDcwwbzV/7pz6F1KYLSIkqCQB1m2cOpc8YRrIptPIyM6iRHDnDmmEDhYzZL+UPGTDw"
    "S0buWa8NGO8dP3BV0RSaan3KHBh06GFhfmayG8K94YiTg+UGwN7wp3WfkxE0utZRy54ZA+fht9WPgEBxrVfBTLIGdG//46rI"
    "VyWoOeThdPrbFnjH9JM2Flls4eY4IZ267hNtQNPZnzk0SQu8usT1/PFky/PAwmhz+kJLSWvMsay5UVoS6kMQ78oa9/EU55j2"
    "dHx39mIWUXdt+yC/V5Bsd/LhpufaQe5CdlLtBn7gGu+YrnpvCZzpRcmNgobwkWU02UB9D4iGnCoyOicHoaJHpNJKhMAmca+Y"
    "8jtpaAjsjC9ht4JH3epGuXWGED3rUH05Xg4u6NyK4FtjBXVdbrM9/QSmw2pz/aJpwLE9Q6uyWYRc3lk9/FfIIq3MK0bFvF4G"
    "etVSP3B2sJPrno0nbh9dQyiHbbOaJGdbwlDnAqgPO7wrOdwHC85xhmOL8AS1kOSYjFkf/WhFuhiyq4U3BIG066GY8i0ExJmi"
    "I4cLvCHbhO89a4QtsH63z7ILswCdmkFftnFd8Oi9yGTfZg7Py/w2xv9rD4kxIyYVDg4gPLz4tu+WJvTPyn9tK6fDvUWDOYsG"
    "Y4jzFzdLfmoAJgcedoaESIPqBFeJRN5cS9Fws9DDBAEYpZUZKZqxAdXFRqrnyEJL/cexu+JSnTRu9CtAndefWdbHyl2p4D6K"
    "cI6DzcWTg56lxEnlRm/Ngi2RGAvKC1uXAArXlM803QqEmxsLsuSpwXCoXF9po5kfBBUNth4b94AkObZ/WG96wobJMpL6ygsG"
    "oyYMSrj94eO20kXzo07gEmdpVapqBA4+IaV2vLvhokJmGk/YTnj2xac1/dTvezwarv7yD3k4nhC7RpEx08I3d7b3KEUCZBXb"
    "dHluC8EUxeYZ18YhWiT67i/0q37U+Q3URz7e1QDuIwDnMJ9eimBjlhLVgqvc4paBpOQHyzk59kOgNHt9dZGaLfQrcR5J4doP"
    "qa55ESKrPOCmmgd9zs4Ldua0DPASP3jWZ1IUa+EPpwo3jQ0xPWCrXnF393kHYHfOo9y+Zg38ggplGYnWYNcjV9tkrwUi++6/"
    "uHleBs5+bz9/3FkIPtk/WG/AWGgRvy7pve3515Yfiblv9Rt7WthFlvPjPvruDvSrk6hzTtSHAd6VFO5DDeeYmtLPbvj3CsmO"
    "cMuy2alHwtuM5QLjU+Exv2NAyqAXKDEXNcq+R/7WmdOBLZv2wzijfMvIuA8cd217ppUdCKdK+UaSbu4Hx6/p2x8pmQCTP+91"
    "niwDPp0szejLtYGZ26ty2NJ+5x7Pw3vdo0pw+Lj8Ifs7QiSp2e/NulObgDrZOKrzXQqKEt1aXzwXh2LMwUuYH1bou13oV+tR"
    "52KoD2m8qwrcRyPOkTnQwl/7ro6IexdOlPAmkuvj2xw0xDJAu4ppeJCaBkkBPKYsHw6Cg64ow14wHP47S7E1YI0DNWbifwxG"
    "Ipxb5yicI6UF1xeensmnWMDay386VvA7gvP0/IyjtxNEZ0lF/Q108Ll46NynJTXCGaMqJDimAtNp9SIO9M1A8ehk6IWLAivm"
    "uS3m4A/MD0X03Sn0q0zUeQPqgwfvKgT3oYxztJazPdkzXEFm76Vovfo3GIZY1r7c8Dkekixf+YQ89ATzYXk7/q8HoFJGVGk4"
    "NAiGUiTn3RsdQa1pKr87fx/kWD3RPdnqDuYPNA4WsjjBTtdZ79i96uCvflf92owquAXey5Tv14Y23dHiVzz8JOj04IGpOXFi"
    "Y1w5Vy3KTla4xBzz3AlzsAbzgxV9lwv9Khl1/gT10YR3VYP7eI9zvJYWvmzXcYX81R+RL1scTrg+t7vlPU4D5yiFVrEOBvyw"
    "+JAVUxcOZ8ZiI2KrwqEzamJhiIObpFda8ySHycAmXWtFx3u6kB3GHlOYbwfqUe62Eta/c+zOFj0T8o3mvtaiqfPqZqiyeRDN"
    "RpWDZ+JHffVfSIEI8tUQckkE5nkH5uAuzA9P9F1X9Ktk1Lk06kMR72oa93ED51hs1BjcxFdJvsry6EUOh4PKksnH14Ep8G56"
    "RKD3SgCEscsnn/VNBYH7vNWF+Xpw1kGWsZWiSlQ91rLLUkxgrWm8+EMXF9jss1NHK9wETsoE7K59tkC7mHqhc+c7LeDb0Hpz"
    "UUAd4k7YGuu2ysIj5MQl5KsY5JJKzPM9mIMhmB+p6Ls30K84UefRqI9kvCtu3MdPnMPgfqNSJLWKsPwj2UKlBJJRvnJ1A9ZD"
    "QPVkpjgLRUK1uktr8fRvf59vF+8pNoL/DfCuYv1qB6+scjK6/rcX9P4LdqNnG8PJJddNwhQlGFxdYnWOqgf5PJfjhrnVIOLF"
    "ZpkFK2lIQN5VQU7ciHy1WL/MJfWY5yOYg+swP/TRd7vRr8xR55aoj0C8KwXcBzfOsUq/oXK7eh2ppmjFfJhwIBl/vp+PnDwC"
    "1b5RxspXEqBB4tV8/JdIEBErPcw8FQoDx3YWFdQxYDAyvOnNWjMwYAauz7/kAJ3Dis7ymoagtY/9xw5TZWh/BPosa5RgP3J7"
    "AfKuM3JiPfJVK3JJGub5S8zBXsyPg+i74+hXTajz1ZbL+ljEuxrBfZzCOfJyavjknlwnZ0y85NOqtUnXlaqXt5bS4Y9xkWEW"
    "OTu4Q+N9NKUbDBoL7mTrpA0U9zUL9USYwzv6l8TwCXM4u/pt0JQVHbQbWcqys6gQ5C/hUvVeHriwf1git39H3l2FnOiLfEVH"
    "LpnHPC/EHEzF/NBA351FvypGnUegPrTwrrJxH59wjnaTDM0N0ddJZKUnd5lEPDHwYizmPYiB2+DaWDHjAg+ab+iPzHqD1riT"
    "5ICtNdS5v24ymLYB940WP7+NWMFBufnQLjE9+FDxs3h6RgFYsUcVY/+IRW7PQt4tRE6cQr7yQi7Zjnluijk4gPlhhr7LjFj2"
    "K3vU+W3URw3eVR/uIxznkDYaUjZ9VE6Yf3tUCAvsA/qd0bKsE3HQeO7tk6R4ddI/DXfVtCyA3rz2l5mpC8Sr95l+VqLDp57d"
    "uxYGlOGB05u6N+1ScBH7oDv2qBrsH3eQ20uQd5uREy2Rr1iQS05hnldiDp7G/ChB372EfrWi87uoDz68qx24jwacozFavGF9"
    "bzEJShll1bxnTJQWfCP0j3tCub8JV5QyH4mqWNyULmgFmaUjPel/qsJ8dy+7zl9bQTZxQsBDQPb/e60B9sEr2KPOY/9Y4fZM"
    "5N1C5ERe5Ksp5BIOzHN7zEENzA9d9N1J9Csp1Plt1EcT3pUZ7sMN5xgNrjSyoxST5HcK/ce3+JATj0JeQqEjcF5MkFc7Q4fD"
    "X/P7v08YgXvtREKKOxViXjkLJ3QrQTT2c1Xstd+wD1Zgj2LB/uGK3N6JvGuDnLiAfLXCJV6Y58cxB9kwP0bQd8fQr6io83bU"
    "xw28q+24j3ScY6vguaV7RzLIZdPpHwxJKkn4kiWkMqgNu8NMn4dFKcA+t0irOD4KeOS7F+y/xQWW+Gf4gv08cGq512phH6zA"
    "HpWz0j+Q2wWQd9ciJ8YiXx1ALtHEPKdgDupifrxG3z2DfqWHOn+B+riId3Ua93EO5xj2L/StCD5I2jQv/CoPXWhR7B57zlyl"
    "A29+tAdJ+Ne3qHcVxlH6BaEK/yVm+Gewwn5uumO5117DPtiAPYoN+0c+cnsn8u4KJ+5HvrJHLtmOeV6IOWiE+bHiuzfQryxQ"
    "54moDza8q1Tch/6O5Tn0s902cDakkJh0HYmXAYbEBBRb846pwicdht/sRmnSgX+ffPyXeOCfQWOln2OvXUWW+yAn9ijA/mGF"
    "3L4GefcycqIv8tUF5JJezPMnmINFmB+u6Lsx6FdHUecpqI89eFcKuI9YnKNH1tNdcFMc2f2Lx5DjmiBZ492x+cUFGmzG/9US"
    "/n3W4b/kLv4ZKrGf22OvFcE+uB571BbsH2+R2/ch79YgJ/IiX+Uil9Awz7UwB9MwP+bRdz+iX/mizvejPhLwrui4D1ucY+tM"
    "++4d/L7Eu3brF2qvEXHAP5wL/q9O4N+nCf8lf+CfQRf7uYbccq/twD6Yhz1KAvuHKXJ7L/LuIeTEBOSrR8glK3k+hznYjvkh"
    "ib4bgn7ljTqnoj7m8a5YcB9eOMeDjgyXkWZr8n+U4WQN"
), (26, 26))

DD_CHI20 = 1609.3962820427546
SAG_Z = _dec((
    "eNqrFlnn/rBqin01Gj1rJgjstDcGg8P2h79qxPQfOmrPdX1xgS3XcfugHXKtrwNv2DOAwQV7kC6Rddeh+q/Yg3juDx/ZawJ1"
    "fdW4AzXnsT2YG/MczgcaAjLJPg0Mvtlvmvt++THv91DzPttfVLr9sy7rh/2WE2X75kv9twcAg45TEQ=="
), (22,))

SAG_VAL = _dec((
    "eNoz5FgjE5Vy295t2+e/Vypu2tdn7SmZLHHFfp37wyqRddftY/oPfdWIuW8ftEOu9XXgA3uu64sLbLmu22uCJe7Yz9w9bQJ/"
    "1TX7nwvSN78qvmv/qw5kwA17sLHW9+2t7/v3Ts+7Zf9NA6Thhr12u9jNc99v28+aCQIPofRNex4mkMw9+xXHvM07HW/YLwHZ"
    "sviGvThQdfDjq/ab5r5ffsz7uj0APwFcIA=="
), (22,))

SAG_OMFID = _dec((
    "eNozNgaBy/bGUHqBlP5dFbaLcP71xQW2XNcR8h4Pq0TWuV+E0wxgcAFOf1h+zNu8Eygv7b7m6HJM9TDaGM1emDjMPlw0ADt3"
    "Re0="
), (22,))

SAG_COV = _dec((
    "eNrrflCvfXNjoj3DEAPGD6f/qgwuHHLu9gj4I1F8PWnIuTtihelZa7+JQ87dX9Ptg1zapg45d086Xe+xvzZ3yLm76dHxGbun"
    "NYyGN51APPs5ycBb2UPO3bb8787dyg0fcu4+1VkmGlTXNJq+6QR0nWVePzKrGnLuvhey5NANp4Ih525t4bqV881Lh2j67h1y"
    "7m7Y7gCsMjuGnLsLXufNezWhe8i5u44haLbFzvlDzt15ixn3sAq1DFF3lww5dxvMc3T+z9JuDwBRxFG4"
), (22, 22))


BAO_ICOV = linalg.inv(BAO_COV)
CC_ICOV = linalg.inv(CC_COV)
_u3_icov_raw = linalg.inv(U3_COV)
_u3_1 = _u3_icov_raw @ np.ones(len(U3_MAG))
U3_ICOV = _u3_icov_raw - np.outer(_u3_1, _u3_1) / np.sum(_u3_1)
PP_COMP = (PP_Z, PP_CHAT, PP_F, PP_CHI20)
DD_COMP = (DD_Z, DD_CHAT, DD_F, DD_CHI20)
SAG_ICOV = linalg.inv(SAG_COV)

# CamSpec PR4 early-Universe CMB compression (DESI DR2 Appendix A Eqs. A1-A2)
CMB_MEAN = np.array([0.01041, 0.02223, 0.14208], dtype=np.float64)
CMB_COV = 1e-9 * np.array([
    [0.006621,  0.12444, -1.1929],
    [0.12444,  21.344,   -94.001],
    [-1.1929, -94.001,  1488.4]
], dtype=np.float64)
CMB_ICOV = linalg.inv(CMB_COV)

# Primordial amplitude prior (Planck 2018 TT,TE,EE+lowE)
LN10AS_MEAN, LN10AS_SIG = 3.044, 0.014
NS_FID, K_PIV = 0.9649, 0.05

# CMB lensing amplitudes (relative to Planck 2018 best-fit LCDM)
ALENS_ACT = (1.013, 0.023)
ALENS_PR4 = (1.004, 0.024)
ALENS_ACT_PR4 = (1.009, 0.019)

# 7-pt non-overlapping RSD f*sigma_8 (6dFGS + SDSS/eBOSS DR16 BAO/AP-marginalized)
RSD_7PT = np.array([
    [0.067, 0.423, 0.055],
    [0.150, 0.530, 0.160],
    [0.380, 0.500, 0.047],
    [0.510, 0.455, 0.039],
    [0.700, 0.448, 0.043],
    [0.850, 0.315, 0.095],
    [1.480, 0.462, 0.045],
], dtype=np.float64)

# Mantz et al. (2022) low-z cluster baryon mass fraction
FB_H32_OBS, FB_H32_SIG = 0.096, 0.013

# ==================== PHYSICAL CONSTANTS & GRIDS ====================
C_LIGHT = 299792.458
T_CMB = 2.7255
OMEGA_GAMMA = 2.47282e-5
N_EFF = 3.044
A_NU = (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0)
OMEGA_NU_MASSLESS = OMEGA_GAMMA * A_NU * (2.0 * N_EFF / 3.0)
OMEGA_NU_1_REL = OMEGA_GAMMA * A_NU * (N_EFF / 3.0)
OMEGA_NU0 = 0.06 / 93.14
Y0_NU = 3.1513742 * (OMEGA_NU0 / OMEGA_NU_1_REL)

def omega_rad_nu(a):
    a = np.asarray(a, dtype=np.float64)
    y = Y0_NU * a
    om_nu1 = OMEGA_NU_1_REL * a**(-4) * (1.0 + (y / 3.1513742)**1.83)**(1.0 / 1.83)
    return (OMEGA_GAMMA + OMEGA_NU_MASSLESS) * a**(-4) + om_nu1

OMEGA_RAD_NU_0 = float(omega_rad_nu(1.0))

GL32_X, GL32_W = np.polynomial.legendre.leggauss(20)
GL64_X, GL64_W = np.polynomial.legendre.leggauss(32)
GL96_X, GL96_W = np.polynomial.legendre.leggauss(48)

def _fid_HDM(z, omf):
    zm = 0.5 * z * (GL32_X + 1.0)
    return np.sqrt(omf*(1+z)**3 + (1-omf)) * 0.5 * z * np.sum(GL32_W / np.sqrt(omf*(1+zm)**3 + (1-omf)))

SAG_FID_HDM = np.array([_fid_HDM(z, omf) for z, omf in zip(SAG_Z, SAG_OMFID)])

K_GRID = np.geomspace(1e-4, 20.0, 81)
LN_K = np.log(K_GRID)
SIMP_W_K = np.ones(len(K_GRID))
SIMP_W_K[1:-1:2] = 4.0
SIMP_W_K[2:-1:2] = 2.0
SIMP_W_K *= (LN_K[1] - LN_K[0]) / 3.0

N_INIT = -np.log(101.0)
N_STEPS = 61
N_GRID = np.linspace(N_INIT, 0.0, N_STEPS + 1)
A_GRID = np.exp(N_GRID)
Z_GRID_REV = (1.0 / A_GRID - 1.0)[::-1]
DN = N_GRID[1] - N_GRID[0]
SIMP_W_N = np.ones(N_STEPS)
SIMP_W_N[1:-1:2] = 4.0
SIMP_W_N[2:-1:2] = 2.0
SIMP_W_N *= DN / 3.0
N_HALF = N_GRID[:-1] + 0.5 * DN
A_HALF = np.exp(N_HALF)
RAD_GRID = omega_rad_nu(A_GRID)
RAD_HALF = omega_rad_nu(A_HALF)
_EPS = 1e-5
DRAD_GRID = (omega_rad_nu(np.exp(N_GRID + _EPS)) - omega_rad_nu(np.exp(N_GRID - _EPS))) / (2.0 * _EPS)
DRAD_HALF = (omega_rad_nu(np.exp(N_HALF + _EPS)) - omega_rad_nu(np.exp(N_HALF - _EPS))) / (2.0 * _EPS)
L_EVAL = np.array([60.0, 100.0, 150.0, 200.0, 300.0])

# ==================== COSMOLOGY & PERTURBATION ENGINE ====================
def z_star_hs(omega_bc, omega_b):
    g1 = 0.0783 * omega_b**(-0.238) / (1.0 + 39.5 * omega_b**0.763)
    g2 = 0.560 / (1.0 + 21.1 * omega_b**1.81)
    return 1048.0 * (1.0 + 0.00124 * omega_b**(-0.738)) * (1.0 + g1 * omega_bc**g2) - 1.93

def z_drag_camb(omega_bc, omega_b):
    b1 = 0.313 * omega_bc**(-0.419) * (1.0 + 0.607 * omega_bc**0.674)
    b2 = 0.238 * omega_bc**0.223
    zd_eh = 1291.0 * (omega_bc**0.251 / (1.0 + 0.659 * omega_bc**0.828)) * (1.0 + b1 * omega_b**b2)
    return zd_eh * (1059.94 / 1020.4744)

def eh_transfer(k_mpc, omega_b, omega_m):
    theta_27 = T_CMB / 2.7
    fb = omega_b / omega_m
    s = 44.5 * np.log(9.83 / omega_m) / np.sqrt(1.0 + 10.0 * omega_b**0.75)
    alpha_gamma = 1.0 - 0.328 * np.log(431.0 * omega_m) * fb + 0.38 * np.log(22.3 * omega_m) * fb**2
    gamma_eff = omega_m * (alpha_gamma + (1.0 - alpha_gamma) / (1.0 + (0.43 * k_mpc * s)**4))
    q = k_mpc * theta_27**2 / gamma_eff
    L0 = np.log(2.0 * np.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return L0 / (L0 + C0 * q**2)

def sound_horizon_exact(z_lim, omega_b, H_of_a):
    a_lim = 1.0 / (1.0 + z_lim)
    a = 0.5 * a_lim * (GL64_X + 1.0)
    R_b = (3.0 * omega_b / (4.0 * OMEGA_GAMMA)) * a
    return C_LIGHT * 0.5 * a_lim * np.sum(GL64_W / (np.sqrt(3.0 * (1.0 + R_b)) * a**2 * H_of_a(a)))

def get_bg_arrays(params, model, a_arr, rad_arr, drad_arr):
    Om0, obh2, h = params[0], params[1], params[2]
    h2 = h * h
    if model in ("lcdm", "wcdm", "w0wa"):
        omega_bc_e = Om0 * h2 - OMEGA_NU0
        omega_b_e = obh2
        omega_c_e = omega_bc_e - obh2
        omega_de0 = h2 - omega_bc_e - OMEGA_RAD_NU_0
        ob_a = obh2 * a_arr**(-3)
        oc_a = omega_c_e * a_arr**(-3)
        if model == "lcdm":
            de_a = omega_de0 * np.ones_like(a_arr)
            dde_a = np.zeros_like(a_arr)
        elif model == "wcdm":
            w0 = params[3]
            de_a = omega_de0 * a_arr**(-3.0 * (1.0 + w0))
            dde_a = -3.0 * (1.0 + w0) * de_a
        else:
            w0, wa = params[3], params[4]
            de_a = omega_de0 * a_arr**(-3.0 * (1.0 + w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a_arr))
            dde_a = -3.0 * (1.0 + w0 + wa * (1.0 - a_arr)) * de_a
        tot = np.maximum(rad_arr + ob_a + oc_a + de_a, 1e-30)
        dtot = drad_arr - 3.0 * (ob_a + oc_a) + dde_a
        return 100.0 * np.sqrt(tot), 0.5 * dtot / tot, ob_a / tot, oc_a / tot, np.zeros_like(a_arr), np.ones_like(a_arr), omega_b_e, omega_bc_e

    xi, wX = params[3], params[4]
    p_exp = -3.0 * wX / xi
    delta_c = xi + 3.0 * wX
    if model in ("xi_consistent_total", "xi_inconsistent"):
        omega_m0 = Om0 * h2 - OMEGA_NU0
        omega_mix0 = h2 - OMEGA_RAD_NU_0
        kappa = (omega_mix0 - omega_m0) / omega_m0
        omega_m_e = omega_m0 * (1.0 + kappa)**(delta_c / xi)
        u = kappa * a_arr**xi
        up1 = 1.0 + u
        mix = omega_m_e * a_arr**(-3) * up1**p_exp
        dmix = mix * (-3.0 - 3.0 * wX * u / up1)
        tot = rad_arr + mix
        dtot = drad_arr + dmix
        return 100.0 * np.sqrt(tot), 0.5 * dtot / tot, np.zeros_like(a_arr), (mix / up1) / tot, -delta_c * (u / up1), 1.0 / up1, obh2, omega_m_e
    else:
        omega_c0 = Om0 * h2 - obh2 - OMEGA_NU0
        omega_X0 = h2 - obh2 - omega_c0 - OMEGA_RAD_NU_0
        kappa_c = omega_X0 / omega_c0
        omega_c_e = omega_c0 * (1.0 + kappa_c)**(delta_c / xi)
        u = kappa_c * a_arr**xi
        up1 = 1.0 + u
        ob_a = obh2 * a_arr**(-3)
        mix_c = omega_c_e * a_arr**(-3) * up1**p_exp
        dmix_c = mix_c * (-3.0 - 3.0 * wX * u / up1)
        tot = rad_arr + ob_a + mix_c
        dtot = drad_arr - 3.0 * ob_a + dmix_c
        return 100.0 * np.sqrt(tot), 0.5 * dtot / tot, ob_a / tot, (mix_c / up1) / tot, -delta_c * (u / up1), 1.0 / up1, obh2, obh2 + omega_c_e

def solve_growth_fast(params, model, pert="geodesic_cdm"):
    H_g, dlH_g, Ob_g, Oc_g, Gam_g, fc_g, ob_e, obc_e = get_bg_arrays(params, model, A_GRID, RAD_GRID, DRAD_GRID)
    H_h, dlH_h, Ob_h, Oc_h, Gam_h, fc_h, _, _ = get_bg_arrays(params, model, A_HALF, RAD_HALF, DRAD_HALF)
    a_init = A_GRID[0]
    a_eq = (OMEGA_GAMMA + OMEGA_NU_MASSLESS + OMEGA_NU_1_REL) / obc_e
    f_init = 1.0 / (1.0 + (2.0 / 3.0) * (a_eq / a_init))
    y0, y1, y2, y3 = a_init, f_init * a_init, a_init, f_init * a_init
    db = np.empty(N_STEPS + 1); Vb = np.empty(N_STEPS + 1)
    dc = np.empty(N_STEPS + 1); Vc = np.empty(N_STEPS + 1)
    db[0], Vb[0], dc[0], Vc[0] = y0, y1, y2, y3

    if pert == "geodesic_cdm":
        for i in range(N_STEPS):
            Ob0, Oc0, fr0, Gf0 = Ob_g[i], Oc_g[i], 2.0 + dlH_g[i], Gam_g[i] * fc_g[i]
            Obm, Ocm, frm, Gfm = Ob_h[i], Oc_h[i], 2.0 + dlH_h[i], Gam_h[i] * fc_h[i]
            Ob1, Oc1, fr1, Gf1 = Ob_g[i+1], Oc_g[i+1], 2.0 + dlH_g[i+1], Gam_g[i+1] * fc_g[i+1]
            gr = 1.5 * (Ob0 * y0 + Oc0 * y2)
            k10, k11, k12, k13 = y1, gr - fr0 * y1, y3 - Gf0 * y2, gr - fr0 * y3
            z0, z1, z2, z3 = y0 + 0.5*DN*k10, y1 + 0.5*DN*k11, y2 + 0.5*DN*k12, y3 + 0.5*DN*k13
            gr = 1.5 * (Obm * z0 + Ocm * z2)
            k20, k21, k22, k23 = z1, gr - frm * z1, z3 - Gfm * z2, gr - frm * z3
            z0, z1, z2, z3 = y0 + 0.5*DN*k20, y1 + 0.5*DN*k21, y2 + 0.5*DN*k22, y3 + 0.5*DN*k23
            gr = 1.5 * (Obm * z0 + Ocm * z2)
            k30, k31, k32, k33 = z1, gr - frm * z1, z3 - Gfm * z2, gr - frm * z3
            z0, z1, z2, z3 = y0 + DN*k30, y1 + DN*k31, y2 + DN*k32, y3 + DN*k33
            gr = 1.5 * (Ob1 * z0 + Oc1 * z2)
            k40, k41, k42, k43 = z1, gr - fr1 * z1, z3 - Gf1 * z2, gr - fr1 * z3
            y0 += (DN / 6.0) * (k10 + 2.0*k20 + 2.0*k30 + k40)
            y1 += (DN / 6.0) * (k11 + 2.0*k21 + 2.0*k31 + k41)
            y2 += (DN / 6.0) * (k12 + 2.0*k22 + 2.0*k32 + k42)
            y3 += (DN / 6.0) * (k13 + 2.0*k23 + 2.0*k33 + k43)
            db[i+1], Vb[i+1], dc[i+1], Vc[i+1] = y0, y1, y2, y3
    else:
        for i in range(N_STEPS):
            Ob0, Oc0, dH0, G0, fc0 = Ob_g[i], Oc_g[i], dlH_g[i], Gam_g[i], fc_g[i]
            Obm, Ocm, dHm, Gm, fcm = Ob_h[i], Oc_h[i], dlH_h[i], Gam_h[i], fc_h[i]
            Ob1, Oc1, dH1, G1, fc1 = Ob_g[i+1], Oc_g[i+1], dlH_g[i+1], Gam_g[i+1], fc_g[i+1]
            def rhs(s0, s1, s2, s3, Ob, Oc, dlH, Gam, fc):
                grav = 1.5 * (Ob * s0 + Oc * s2)
                fric = 2.0 + dlH
                if pert == "geodesic_cdm_locH":
                    return s1, grav - fric * s1, (1.0 - Gam / 3.0) * s3 - Gam * fc * s2, grav - fric * s3
                elif pert == "comoving_de":
                    return s1, grav - fric * s1, s3 - Gam * fc * s2, grav - (fric + Gam) * s3
                return s1, grav - fric * s1, s3, grav - fric * s3
            k1 = rhs(y0, y1, y2, y3, Ob0, Oc0, dH0, G0, fc0)
            k2 = rhs(y0+0.5*DN*k1[0], y1+0.5*DN*k1[1], y2+0.5*DN*k1[2], y3+0.5*DN*k1[3], Obm, Ocm, dHm, Gm, fcm)
            k3 = rhs(y0+0.5*DN*k2[0], y1+0.5*DN*k2[1], y2+0.5*DN*k2[2], y3+0.5*DN*k2[3], Obm, Ocm, dHm, Gm, fcm)
            k4 = rhs(y0+DN*k3[0], y1+DN*k3[1], y2+DN*k3[2], y3+DN*k3[3], Ob1, Oc1, dH1, G1, fc1)
            y0 += (DN / 6.0) * (k1[0] + 2*k2[0] + 2*k3[0] + k4[0])
            y1 += (DN / 6.0) * (k1[1] + 2*k2[1] + 2*k3[1] + k4[1])
            y2 += (DN / 6.0) * (k1[2] + 2*k2[2] + 2*k3[2] + k4[2])
            y3 += (DN / 6.0) * (k1[3] + 2*k2[3] + 2*k3[3] + k4[3])
            db[i+1], Vb[i+1], dc[i+1], Vc[i+1] = y0, y1, y2, y3

    Om_g = Ob_g + Oc_g
    dm = (Ob_g * db + Oc_g * dc) / Om_g
    Vm = (Ob_g * Vb + Oc_g * Vc) / Om_g
    return dm, Vm, Ob_g, Oc_g, H_g, ob_e, obc_e

def sigma8_init_unitAs(ob_e, obc_e, h):
    R = 8.0 / h
    x = K_GRID * R
    W = 3.0 * (np.sin(x) - x * np.cos(x)) / (x**3)
    T = eh_transfer(K_GRID, ob_e, obc_e)
    H100_c = 100.0 / C_LIGHT
    a_init = A_GRID[0]
    As0 = np.exp(LN10AS_MEAN) * 1e-10
    Delta2 = (4.0 / 25.0) * (K_GRID**4 / (H100_c**4 * obc_e**2)) * (a_init**2) * (T**2) * As0 * (K_GRID / K_PIV)**(NS_FID - 1.0)
    return np.sqrt(float(np.dot(Delta2 * W**2, SIMP_W_K)))

# Planck 2018 fiducial calibration
_Om0_p18 = (0.14237 + OMEGA_NU0) / 0.6736**2
_dm_p, _, _Ob_p, _Oc_p, _H_p, _ob_ep, _obc_ep = solve_growth_fast([_Om0_p18, 0.02237, 0.6736], "lcdm")
S8_P18_RAW = sigma8_init_unitAs(_ob_ep, _obc_ep, 0.6736) * (_dm_p[-1] / _dm_p[0])
CAL_S8 = 0.8111 / S8_P18_RAW

def compute_CL_kk(dm, Om_g, H_g, ob_e, obc_e, dm_star):
    integrand_chi = C_LIGHT / (A_GRID * H_g)
    seg = 0.5 * (integrand_chi[:-1] + integrand_chi[1:]) * DN
    chi_g = np.zeros_like(A_GRID)
    chi_g[:-1] = np.cumsum(seg[::-1])[::-1]
    sl = slice(0, -1)
    a_s, chi_s, H_s, Om_s = A_GRID[sl], chi_g[sl], H_g[sl], Om_g[sl]
    g_s = dm[sl] / dm[0]
    dchi_dN = integrand_chi[sl]
    W_L = 1.5 * (H_s / C_LIGHT)**2 * (a_s**2) * Om_s * chi_s * (dm_star - chi_s) / dm_star
    H100_c = 100.0 / C_LIGHT
    a_init = A_GRID[0]
    As0 = np.exp(LN10AS_MEAN) * 1e-10
    k_mat = (L_EVAL[:, None] + 0.5) / chi_s[None, :]
    T_mat = eh_transfer(k_mat, ob_e, obc_e)
    Delta2_mat = (4.0 / 25.0) * (k_mat**4 / (H100_c**4 * obc_e**2)) * (a_init**2) * (T_mat**2) * As0 * (k_mat / K_PIV)**(NS_FID - 1.0)
    Pm_mat = (2.0 * np.pi**2 / k_mat**3) * (CAL_S8**2) * Delta2_mat * (g_s[None, :]**2)
    integ = ((W_L**2 / chi_s**2) * dchi_dN)[None, :] * Pm_mat
    return integ @ SIMP_W_N

def _get_dm_star_p18():
    obc, ob, h = 0.14237, 0.02237, 0.6736
    ode = h**2 - obc - OMEGA_RAD_NU_0
    zs = z_star_hs(obc, ob)
    L = np.log1p(zs)
    a = np.exp(-0.5 * L * (GL96_X + 1.0))
    H = 100.0 * np.sqrt(omega_rad_nu(a) + obc * a**(-3) + ode)
    return C_LIGHT * 0.5 * L * np.sum(GL96_W / (a * H))

REF_CL = compute_CL_kk(_dm_p, _Ob_p + _Oc_p, _H_p, _ob_ep, _obc_ep, _get_dm_star_p18())

def eval_chi2(params, model="xi_consistent_cdm", sn_name="Union3",
              use_bao=True, use_cc=True, lens=None, rsd=None, use_fb=False, pert="geodesic_cdm"):
    Om0, obh2, h = params[0], params[1], params[2]
    h2 = h * h
    if model == "lcdm":
        omega_bc_e = Om0 * h2 - OMEGA_NU0
        omega_b_e = obh2
        omega_de0 = h2 - omega_bc_e - OMEGA_RAD_NU_0
        if omega_bc_e <= 0.02 or omega_de0 <= 0.02: return 1e30
        def H_of_a(a): return 100.0 * np.sqrt(omega_rad_nu(a) + omega_bc_e * a**(-3) + omega_de0)
        H_early = H_of_a
    elif model == "wcdm":
        w0 = params[3]
        omega_bc_e = Om0 * h2 - OMEGA_NU0
        omega_b_e = obh2
        omega_de0 = h2 - omega_bc_e - OMEGA_RAD_NU_0
        if omega_bc_e <= 0.02 or omega_de0 <= 0.02: return 1e30
        def H_of_a(a): return 100.0 * np.sqrt(omega_rad_nu(a) + omega_bc_e * a**(-3) + omega_de0 * a**(-3.0 * (1.0 + w0)))
        H_early = H_of_a
    elif model == "w0wa":
        w0, wa = params[3], params[4]
        omega_bc_e = Om0 * h2 - OMEGA_NU0
        omega_b_e = obh2
        omega_de0 = h2 - omega_bc_e - OMEGA_RAD_NU_0
        if omega_bc_e <= 0.02 or omega_de0 <= 0.02: return 1e30
        def H_of_a(a):
            de = omega_de0 * a**(-3.0 * (1.0 + w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a))
            return 100.0 * np.sqrt(np.maximum(omega_rad_nu(a) + omega_bc_e * a**(-3) + de, 1e-30))
        H_early = H_of_a
    elif model in ("xi_inconsistent", "xi_consistent_total"):
        xi, wX = params[3], params[4]
        if xi <= 0.1 or wX >= -0.05: return 1e30
        omega_m0 = Om0 * h2 - OMEGA_NU0
        omega_mix0 = h2 - OMEGA_RAD_NU_0
        if omega_m0 <= 0.002 or omega_mix0 <= omega_m0 + 0.01: return 1e30
        kappa = (omega_mix0 - omega_m0) / omega_m0
        p_exp = -3.0 * wX / xi
        delta_c = xi + 3.0 * wX
        omega_m_e = omega_m0 * (1.0 + kappa)**(delta_c / xi)
        if omega_m_e <= 0.02 or omega_m_e > 0.8: return 1e30
        def H_of_a(a): return 100.0 * np.sqrt(omega_rad_nu(a) + omega_m_e * a**(-3) * (1.0 + kappa * a**xi)**p_exp)
        if model == "xi_inconsistent":
            omega_bc_e = omega_m0
            omega_b_e = obh2
            def H_early(a): return 100.0 * np.sqrt(omega_rad_nu(a) + omega_m0 * a**(-3))
        else:
            omega_bc_e = omega_m_e
            omega_b_e = obh2
            H_early = H_of_a
    elif model == "xi_consistent_cdm":
        xi, wX = params[3], params[4]
        if xi <= 0.1 or wX >= -0.05: return 1e30
        omega_c0 = Om0 * h2 - obh2 - OMEGA_NU0
        omega_X0 = h2 - obh2 - omega_c0 - OMEGA_RAD_NU_0
        if omega_c0 <= 0.0005 or omega_X0 <= 0.01: return 1e30
        kappa_c = omega_X0 / omega_c0
        p_exp = -3.0 * wX / xi
        delta_c = xi + 3.0 * wX
        omega_c_e = omega_c0 * (1.0 + kappa_c)**(delta_c / xi)
        omega_bc_e = obh2 + omega_c_e
        omega_b_e = obh2
        if omega_bc_e <= 0.02 or omega_bc_e > 0.8: return 1e30
        def H_of_a(a): return 100.0 * np.sqrt(omega_rad_nu(a) + obh2 * a**(-3) + omega_c_e * a**(-3) * (1.0 + kappa_c * a**xi)**p_exp)
        H_early = H_of_a

    zstar = z_star_hs(omega_bc_e, omega_b_e)
    zdrag = z_drag_camb(omega_bc_e, omega_b_e)
    rs_star = sound_horizon_exact(zstar, omega_b_e, H_early)
    rd = sound_horizon_exact(zdrag, omega_b_e, H_early)

    def DM_low(z_arr):
        z_arr = np.asarray(z_arr)
        zm = 0.5 * z_arr[:, None] * (GL32_X[None, :] + 1.0)
        return C_LIGHT * 0.5 * z_arr * np.sum(GL32_W[None, :] / H_of_a(1.0 / (1.0 + zm)), axis=1)

    L = np.log1p(zstar)
    a_hi = np.exp(-0.5 * L * (GL96_X + 1.0))
    dm_star = C_LIGHT * 0.5 * L * np.sum(GL96_W / (a_hi * H_of_a(a_hi)))

    d_cmb = np.array([rs_star / dm_star, omega_b_e, omega_bc_e]) - CMB_MEAN
    chi2 = float(d_cmb @ CMB_ICOV @ d_cmb)

    if use_bao:
        dm_bao = DM_low(BAO_Z)
        dh_bao = C_LIGHT / H_of_a(1.0 / (1.0 + BAO_Z))
        pred_bao = np.empty(len(BAO_Z))
        for i, qi in enumerate(BAO_QTY):
            if qi == "DM_over_rs": pred_bao[i] = dm_bao[i] / rd
            elif qi == "DH_over_rs": pred_bao[i] = dh_bao[i] / rd
            elif qi == "DV_over_rs": pred_bao[i] = (BAO_Z[i] * dm_bao[i]**2 * dh_bao[i])**(1.0 / 3.0) / rd
        d_bao = pred_bao - BAO_VAL
        chi2 += float(d_bao @ BAO_ICOV @ d_bao)

    if use_cc:
        d_cc = H_of_a(1.0 / (1.0 + CC_Z)) - CC_H
        chi2 += float(d_cc @ CC_ICOV @ d_cc)

    if sn_name == "Union3":
        dm_u3 = DM_low(U3_Z)
        r = U3_MAG - (5.0 * np.log10((1.0 + U3_Z) * dm_u3) + 25.0)
        chi2 += float(r @ U3_ICOV @ r)
    elif sn_name == "Pantheon+":
        kz, chat, F, c0 = PP_COMP
        dc = (5.0 * np.log10((1.0 + kz) * DM_low(kz) / kz) + 25.0) - chat
        chi2 += c0 + float(dc @ F @ dc)
    elif sn_name == "DES-Dovekie":
        kz, chat, F, c0 = DD_COMP
        dc = (5.0 * np.log10((1.0 + kz) * DM_low(kz) / kz) + 25.0) - chat
        chi2 += c0 + float(dc @ F @ dc)

    if lens is not None or rsd is not None or use_fb:
        dm, Vm, Ob_g, Oc_g, H_g, _, _ = solve_growth_fast(params, model, pert=pert)
        if use_fb and model != "xi_consistent_total":
            a08 = np.array([1.0 / 1.08])
            _, _, Ob_08, Oc_08, _, _, _, _ = get_bg_arrays(params, model, a08, omega_rad_nu(a08), np.zeros(1))
            fb_val = h**1.5 * float(Ob_08[0] / (Ob_08[0] + Oc_08[0]))
            chi2 += ((fb_val - FB_H32_OBS) / FB_H32_SIG)**2
        if lens is not None or rsd is not None:
            Alens_base = float(np.mean(compute_CL_kk(dm, Ob_g + Oc_g, H_g, omega_b_e, omega_bc_e, dm_star) / REF_CL)) if lens is not None else None
            if rsd == "eboss7":
                s8_init = CAL_S8 * sigma8_init_unitAs(omega_b_e, omega_bc_e, h)
                fs8_base = np.interp(RSD_7PT[:, 0], Z_GRID_REV, (s8_init * (Vm / dm[0]))[::-1])
            elif rsd == "sag22":
                s8_init = CAL_S8 * sigma8_init_unitAs(omega_b_e, omega_bc_e, h)
                ap_fac = SAG_FID_HDM / ((H_of_a(1.0 / (1.0 + SAG_Z)) / C_LIGHT) * DM_low(SAG_Z))
                fs8_base = np.interp(SAG_Z, Z_GRID_REV, (s8_init * (Vm / dm[0]))[::-1]) * ap_fac
            else:
                fs8_base = None
            dA = 0.0
            for _ in range(3):
                e1, e05 = np.exp(dA), np.exp(0.5 * dA)
                g = dA / LN10AS_SIG**2
                hc = 1.0 / LN10AS_SIG**2
                if lens is not None:
                    resL = Alens_base * e1 - lens[0]
                    g += resL * (Alens_base * e1) / lens[1]**2
                    hc += ((Alens_base * e1)**2 + resL * Alens_base * e1) / lens[1]**2
                if rsd == "eboss7":
                    resR = fs8_base * e05 - RSD_7PT[:, 1]
                    dR = 0.5 * fs8_base * e05
                    g += np.sum(resR * dR / RSD_7PT[:, 2]**2)
                    hc += np.sum((dR**2 + 0.5 * resR * dR) / RSD_7PT[:, 2]**2)
                elif rsd == "sag22":
                    resR = fs8_base * e05 - SAG_VAL
                    dR = 0.5 * fs8_base * e05
                    w_dR = SAG_ICOV @ dR
                    g += float(resR @ w_dR)
                    hc += float(dR @ w_dR + 0.5 * resR @ w_dR)
                dA -= g / hc
            chi2 += (dA / LN10AS_SIG)**2
            if lens is not None:
                chi2 += ((Alens_base * np.exp(dA) - lens[0]) / lens[1])**2
            if rsd == "eboss7":
                chi2 += float(np.sum(((fs8_base * np.exp(0.5*dA) - RSD_7PT[:, 1]) / RSD_7PT[:, 2])**2))
            elif rsd == "sag22":
                r_s = fs8_base * np.exp(0.5*dA) - SAG_VAL
                chi2 += float(r_s @ SAG_ICOV @ r_s)
    return chi2

# ==================== MCMC & STUDENT-T EVIDENCE ====================
BOUNDS_BASE = [(0.02, 0.70), (0.018, 0.026), (0.40, 0.90)]
V_BASE = float(np.prod([b[1] - b[0] for b in BOUNDS_BASE]))
BOUNDS_WCDM = BOUNDS_BASE + [(-2.0, -0.2)]
V_WCDM = V_BASE * 1.8
BOUNDS_W0WA = BOUNDS_BASE + [(-2.0, 0.0), (-3.0, 2.0)]
V_W0WA = V_BASE * 10.0
BOUNDS_XI = BOUNDS_BASE + [(0.5, 6.5), (-2.0, -0.2)]
V_XI = V_BASE * 10.8
V_XI_STABLE = V_BASE * 7.76  # Exact area of {(xi,wX) in [0.5,6.5]x[-2.0,-0.2] : (xi+3wX)(1+wX) > 0}
BOUNDS_2607 = [(0.10, 0.50), (0.020, 0.025), (0.40, 0.90), (0.05, 4.0), (-2.0, -0.05)]
V_2607 = float(np.prod([b[1] - b[0] for b in BOUNDS_2607]))
V_2607_BASE = float(np.prod([b[1] - b[0] for b in BOUNDS_2607[:3]]))

def run_affine_mcmc(logpost_fn, init_center, init_scale, bounds, n_walkers=24, n_burn=200, n_steps=400, seed=42):
    rng = np.random.default_rng(seed)
    ndim = len(init_center)
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])
    pos = np.empty((n_walkers, ndim))
    lp = np.empty(n_walkers)
    for k in range(n_walkers):
        for _ in range(500):
            cand = init_center + rng.normal(0.0, init_scale)
            if np.all(cand > lo) and np.all(cand < hi):
                val = logpost_fn(cand)
                if np.isfinite(val) and val > -1e10:
                    pos[k], lp[k] = cand, val
                    break
        else:
            pos[k], lp[k] = init_center, logpost_fn(init_center)
    a_stretch = 2.0
    half = n_walkers // 2
    chain = np.empty((n_steps, n_walkers, ndim))
    logp_chain = np.empty((n_steps, n_walkers))
    for step in range(n_burn + n_steps):
        for grp in (0, 1):
            idx_a = np.arange(0, half) if grp == 0 else np.arange(half, n_walkers)
            idx_b = np.arange(half, n_walkers) if grp == 0 else np.arange(0, half)
            partners = rng.choice(idx_b, size=len(idx_a), replace=True)
            zz = ((a_stretch - 1.0) * rng.random(len(idx_a)) + 1.0)**2 / a_stretch
            for j, wi in enumerate(idx_a):
                pj, z = partners[j], zz[j]
                cand = pos[pj] + z * (pos[wi] - pos[pj])
                if np.all(cand > lo) and np.all(cand < hi):
                    cand_lp = logpost_fn(cand)
                    if np.isfinite(cand_lp):
                        log_acc = (ndim - 1) * np.log(z) + (cand_lp - lp[wi])
                        if log_acc >= 0.0 or np.log(rng.random()) < log_acc:
                            pos[wi], lp[wi] = cand, cand_lp
        if step >= n_burn:
            chain[step - n_burn] = pos
            logp_chain[step - n_burn] = lp
    h1, h2 = chain[:n_steps // 2].reshape(-1, ndim), chain[n_steps // 2:].reshape(-1, ndim)
    W = 0.5 * (h1.var(axis=0, ddof=1) + h2.var(axis=0, ddof=1))
    Rhat = np.sqrt(1.0 + 0.25 * (h1.mean(axis=0) - h2.mean(axis=0))**2 / np.maximum(W, 1e-30))
    return chain.reshape(-1, ndim), logp_chain.reshape(-1), float(np.max(Rhat))

def compute_evidence_student_t(loglike_fn, samples, bounds, prior_vol, n_is=4000, df=5.0, scale=1.35, seed=123, extra_filter=None):
    rng = np.random.default_rng(seed)
    ndim = samples.shape[1]
    mu = np.mean(samples, axis=0)
    cov = np.cov(samples, rowvar=False) * (scale**2) + 1e-12 * np.eye(ndim)
    L_chol = linalg.cholesky(cov, lower=True)
    inv_cov = linalg.inv(cov)
    _, logdet = np.linalg.slogdet(cov)
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])
    pts = mu[None, :] + (rng.standard_normal((n_is, ndim)) @ L_chol.T) * np.sqrt(df / rng.chisquare(df, size=n_is))[:, None]
    c_const = special.gammaln(0.5*(df+ndim)) - special.gammaln(0.5*df) - 0.5*ndim*np.log(df*np.pi) - 0.5*logdet
    diff = pts - mu[None, :]
    maha = np.einsum("ij,jk,ik->i", diff, inv_cov, diff)
    log_q = c_const - 0.5*(df+ndim)*np.log1p(maha / df)
    log_prior = -np.log(prior_vol)
    log_w = np.full(n_is, -np.inf)
    in_box = np.all((pts > lo[None, :]) & (pts < hi[None, :]), axis=1)
    for i in np.where(in_box)[0]:
        pt = pts[i]
        if extra_filter is not None and not extra_filter(pt): continue
        ll = loglike_fn(pt)
        if np.isfinite(ll) and ll > -1e10:
            log_w[i] = ll + log_prior - log_q[i]
    valid = np.isfinite(log_w)
    m_max = np.max(log_w[valid])
    w = np.zeros(n_is)
    w[valid] = np.exp(log_w[valid] - m_max)
    w_mean = np.mean(w)
    return float(m_max + np.log(w_mean)), float(np.std(w, ddof=1) / (np.sqrt(n_is) * w_mean))


# ==================== SIMPLEMC EXACT LIKELIHOODS (FOR SUITE A RECONCILIATION) ====================
# Provenance SHA-256 prefixes (ja-vazquez/SimpleMC master):
#   desi_2024_gaussian_bao_ALL_GCcomb_mean.txt: b0bd7c65cf89b629
#   desi_2024_gaussian_bao_ALL_GCcomb_cov.txt:  bbafa9074b51cf1a
DR1_Z = np.array([0.295, 0.51, 0.51, 0.706, 0.706, 0.93, 0.93, 1.317, 1.317, 1.491, 2.33, 2.33], dtype=np.float64)
DR1_VAL = np.array([7.92512927, 13.6200308, 20.98334647, 16.84645313, 20.07872919, 21.70841761,
                    17.87612922, 27.78720817, 13.82372285, 26.07217182, 39.70838281, 8.52256583], dtype=np.float64)
DR1_TYP = [3, 4, 5, 4, 5, 4, 5, 4, 5, 3, 4, 5]
DR1_COV = _dec((
    "eNoT3q+VvMNluj0DjYE7Z3VPkP0G+0bfHunc7o37qW0+zNxpJ2Midty7TnP/dNkHTRCR3mVvzlp5/HvZFqr7B2bu6wj3Zu/1"
    "12juH+Hpju2dcVvsWd903NItW0x1/8DMnX9Q+o7Uln0098+rQy235Rru2T+6lqEfN+EA1f0DM7fNNCF44sVjNPePRON5kTtz"
    "79DcngPfXyjernhj73KoK+nGps1UDzeYuSsPffT99GiuPQA0BFzd"
), (12, 12))
# SimpleMC DESIBAOLikelihood.py line 36: cov += 3**2 ("Adding marginalising constant")
DR1_ICOV_SIMPLEMC = linalg.inv(DR1_COV + 9.0)
BAO_ICOV_SIMPLEMC = linalg.inv(BAO_COV + 9.0)

# SimpleMC SimpleCMBLikelihood.py lines 85-92 (PLK18: [Obh2, Ocbh2, D_M(z*=1090)/r_d])
PLK18_MEAN = np.array([2.23619584e-02, 1.425557737e-01, 9.43342292580e+01], dtype=np.float64)
PLK18_COV = np.array([
    [2.2280476e-08, -9.5339119e-08, -1.5060900e-06],
    [-9.5339119e-08, 1.6369370e-06,  1.1826342e-05],
    [-1.5060900e-06, 1.1826342e-05,  7.9308203e-04]
], dtype=np.float64)
PLK18_ICOV = linalg.inv(PLK18_COV)

# Exact arXiv:2607.12283 Table 1 prior box: Om in [0.1,0.5], Obh2 in [0.02,0.025], h in [0.4,0.9], xi in [0,4], wX in [-2,2]
BOUNDS_2607_EX = [(0.10, 0.50), (0.020, 0.025), (0.40, 0.90), (0.0, 4.0), (-2.0, 2.0)]
V_2607_EX = float(np.prod([b[1] - b[0] for b in BOUNDS_2607_EX]))
V_2607_EX_BASE = float(np.prod([b[1] - b[0] for b in BOUNDS_2607_EX[:3]]))

def rd_brieden_approx(obh2, ocbh2, Nnu=3.044):
    # SimpleMC cosmoApprox.py line 110 (Brieden et al. 2022, arXiv:2212.04522)
    return 147.05 * (ocbh2 / 0.1432)**(-0.23) * (Nnu / 3.04)**(-0.1) * (obh2 / 0.02236)**(-0.13)

def eval_chi2_simplemc(params, model="smc_xi_a0", sn_name="Union3", dr=2, rad_xi=False, bao_bug=True):
    """
    Exact SimpleMC pipeline (ja-vazquez/SimpleMC):
      - LCDMCosmology: Ocb = Om - Omnu - Omrad, rd = rd_Brieden_approx(Obh2, Ocb*h^2),
        CMBSimpleVec = [Obh2, Ocbh2, D_M(z*=1090)/rd] vs PLK18.
      - DESIBAOLikelihood.py line 36: cov += 3**2 (when bao_bug=True).
      - HD23 Cosmic Chronometers + Union3 / Pantheon+ / DES-Dovekie SNe.
      - smc_xi_a0: Eq. (151) of 2607.12283 (no radiation if rad_xi=False) with present-day Ocb*h^2 in PLK18 & rd.
      - smc_xi_a1: Controlled ablation — IDENTICAL SimpleMC pipeline with ONLY Ocb*h^2 -> Ocb_early*h^2 in PLK18 & rd.
    """
    Om0, obh2, h = params[0], params[1], params[2]
    h2 = h * h
    ocb0 = Om0 * h2 - OMEGA_NU0 - OMEGA_GAMMA
    if ocb0 <= 0.002: return 1e30

    if model == "smc_lcdm":
        ode = h2 - (Om0 * h2 - OMEGA_NU0) - OMEGA_RAD_NU_0
        if ode <= 0.02: return 1e30
        def H_of_a(a): return 100.0 * np.sqrt(omega_rad_nu(a) + (Om0 * h2 - OMEGA_NU0) * a**(-3) + ode)
        ocb_use = ocb0
    else:
        xi, wX = params[3], params[4]
        if xi <= 0.01: return 1e30
        p_exp = -3.0 * wX / xi
        if not rad_xi:
            kap = (1.0 - Om0) / Om0
            if kap <= 0.01: return 1e30
            ocb_early = ocb0 * (1.0 + kap)**((xi + 3.0 * wX) / xi)
            if not np.isfinite(ocb_early) or ocb_early <= 0.02 or ocb_early > 0.8: return 1e30
            def H_of_a(a): return 100.0 * h * np.sqrt(a**(-3) * (Om0 + (1.0 - Om0) * a**xi)**p_exp)
        else:
            om0 = Om0 * h2 - OMEGA_NU0
            omix0 = h2 - OMEGA_RAD_NU_0
            if om0 <= 0.002 or omix0 <= om0 + 0.01: return 1e30
            kap = (omix0 - om0) / om0
            ocb_early = ocb0 * (1.0 + kap)**((xi + 3.0 * wX) / xi)
            om_e = om0 * (1.0 + kap)**((xi + 3.0 * wX) / xi)
            if not np.isfinite(ocb_early) or ocb_early <= 0.02 or ocb_early > 0.8: return 1e30
            def H_of_a(a): return 100.0 * np.sqrt(omega_rad_nu(a) + om_e * a**(-3) * (1.0 + kap * a**xi)**p_exp)
        ocb_use = ocb_early if model == "smc_xi_a1" else ocb0

    rd = rd_brieden_approx(obh2, ocb_use)
    L = np.log1p(1090.0)
    a_hi = np.exp(-0.5 * L * (GL96_X + 1.0))
    dm_star = C_LIGHT * 0.5 * L * np.sum(GL96_W / (a_hi * H_of_a(a_hi)))
    d_cmb = np.array([obh2, ocb_use, dm_star / rd]) - PLK18_MEAN
    chi2 = float(d_cmb @ PLK18_ICOV @ d_cmb)

    def DM_low(z_arr):
        z_arr = np.asarray(z_arr)
        zm = 0.5 * z_arr[:, None] * (GL32_X[None, :] + 1.0)
        return C_LIGHT * 0.5 * z_arr * np.sum(GL32_W[None, :] / H_of_a(1.0 / (1.0 + zm)), axis=1)

    if dr == 1:
        dm_b = DM_low(DR1_Z)
        dh_b = C_LIGHT / H_of_a(1.0 / (1.0 + DR1_Z))
        pred_b = np.array([dm_b[i]/rd if DR1_TYP[i]==4 else (dh_b[i]/rd if DR1_TYP[i]==5 else (DR1_Z[i]*dm_b[i]**2*dh_b[i])**(1.0/3.0)/rd) for i in range(len(DR1_Z))])
        d_bao = pred_b - DR1_VAL
        chi2 += float(d_bao @ (DR1_ICOV_SIMPLEMC if bao_bug else linalg.inv(DR1_COV)) @ d_bao)
    else:
        dm_b = DM_low(BAO_Z)
        dh_b = C_LIGHT / H_of_a(1.0 / (1.0 + BAO_Z))
        pred_b = np.array([dm_b[i]/rd if q=="DM_over_rs" else (dh_b[i]/rd if q=="DH_over_rs" else (BAO_Z[i]*dm_b[i]**2*dh_b[i])**(1.0/3.0)/rd) for i, q in enumerate(BAO_QTY)])
        d_bao = pred_b - BAO_VAL
        chi2 += float(d_bao @ (BAO_ICOV_SIMPLEMC if bao_bug else BAO_ICOV) @ d_bao)

    d_cc = H_of_a(1.0 / (1.0 + CC_Z)) - CC_H
    chi2 += float(d_cc @ CC_ICOV @ d_cc)

    if sn_name == "Union3":
        dm_u3 = DM_low(U3_Z)
        r = U3_MAG - (5.0 * np.log10((1.0 + U3_Z) * dm_u3) + 25.0)
        chi2 += float(r @ U3_ICOV @ r)
    elif sn_name == "Pantheon+":
        kz, chat, F, c0 = PP_COMP
        dc = (5.0 * np.log10((1.0 + kz) * DM_low(kz) / kz) + 25.0) - chat
        chi2 += c0 + float(dc @ F @ dc)
    elif sn_name == "DES-Dovekie":
        kz, chat, F, c0 = DD_COMP
        dc = (5.0 * np.log10((1.0 + kz) * DM_low(kz) / kz) + 25.0) - chat
        chi2 += c0 + float(dc @ F @ dc)
    return chi2

def super_hubble_matrix(d0, wX, cs2=1.0, q=1.0, mom="geodesic_cdm"):
    """Exact 2x2 super-Hubble linear perturbation matrix M for (delta_X, theta_tilde_X) as a -> 0
    from Gavela et al. (0901.1611) Eqs. (333)-(341) and Clemson et al. (1109.6234) Eq. (269)."""
    if mom == "geodesic_cdm":
        m22 = 3.0 * cs2 - 1.0 - q + 3.0 * d0 * (cs2 + 1.0)
    elif mom == "comoving_de":
        m22 = 3.0 * cs2 - 1.0 - q + 3.0 * d0 * cs2
    else:
        raise ValueError(mom)
    return np.array([
        [-3.0 * (cs2 - wX), -9.0 * (cs2 - wX) * (1.0 + d0)],
        [cs2,                m22]
    ], dtype=np.float64)

def _prof_job(args):
    kind, dv, mod, sn, lens, rsd, fb, h_g, w_g = args
    om_g = float(np.clip(0.305 * np.exp(-0.42 * dv), 0.06, 0.55))
    def objp(x):
        Om0, ob, h, wX = x
        xi = dv - 3.0 * wX
        if Om0 <= 0.02 or Om0 >= 0.70 or ob <= 0.018 or ob >= 0.026 or h <= 0.40 or h >= 0.90 or xi <= 0.5 or xi >= 6.5 or wX <= -2.0 or wX >= -0.2:
            return 1e20
        return eval_chi2([Om0, ob, h, xi, wX], mod, sn, True, True, lens, rsd, fb, "geodesic_cdm")
    rp = optimize.minimize(objp, [om_g, 0.02223, h_g, w_g], method="Nelder-Mead", options={"maxiter": 2500, "xatol": 1e-5, "fatol": 1e-5})
    return kind, dv, float(rp.fun), float(rp.x[3])

def worker_job(job):
    tag, model, sn_name, lens, rsd, use_fb, pert, bounds, prior_vol, stable_only, nw, nb, ns, nis, seed, extra_kw = job
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])
    efilt = (lambda x: (x[3] + 3.0 * x[4]) * (1.0 + x[4]) > 0.0) if stable_only else None
    is_smc = model.startswith("smc_")

    def loglike(x):
        if efilt is not None and not efilt(x): return -np.inf
        if is_smc:
            c2 = eval_chi2_simplemc(x, model=model, sn_name=sn_name, **extra_kw)
        else:
            c2 = eval_chi2(x, model=model, sn_name=sn_name, use_bao=True, use_cc=True, lens=lens, rsd=rsd, use_fb=use_fb, pert=pert)
        return -np.inf if (c2 >= 1e20 or not np.isfinite(c2)) else -0.5 * c2

    def obj(x):
        if np.any(x <= lo) or np.any(x >= hi): return 1e20
        ll = loglike(x)
        return 1e20 if not np.isfinite(ll) else -2.0 * ll

    if model in ("lcdm", "smc_lcdm"):
        starts, isc = [[0.305, 0.02230, 0.680]], np.array([0.005, 0.00015, 0.004])
    elif model == "wcdm":
        starts, isc = [[0.305, 0.02223, 0.680, -0.98]], np.array([0.006, 0.00015, 0.006, 0.025])
    elif model == "w0wa":
        starts, isc = [[0.315, 0.02223, 0.672, -0.80, -0.70], [0.305, 0.02223, 0.680, -1.0, 0.0]], np.array([0.008, 0.00015, 0.008, 0.06, 0.15])
    elif model == "smc_xi_a0":
        starts, isc = [[0.308, 0.02236, 0.682, 2.82, -0.95], [0.300, 0.02236, 0.689, 2.95, -0.99]], np.array([0.006, 0.00015, 0.006, 0.08, 0.025])
    elif model == "smc_xi_a1":
        starts, isc = [[0.14, 0.02236, 0.674, 3.60, -0.68], [0.22, 0.02236, 0.679, 3.25, -0.85]], np.array([0.015, 0.00015, 0.006, 0.12, 0.030])
    else:
        starts = [[0.26, 0.02223, 0.678, 3.20, -0.90], [0.14, 0.02223, 0.672, 3.90, -0.68], [0.09, 0.02223, 0.662, 4.50, -0.56], [0.305, 0.02223, 0.680, 3.05, -0.99]]
        isc = np.array([0.015, 0.00015, 0.005, 0.12, 0.035])

    best = None
    for s in starts:
        s_arr = np.clip(np.array(s, dtype=float), lo + 1e-4*(hi-lo), hi - 1e-4*(hi-lo))
        if efilt is not None and not efilt(s_arr): continue
        r = optimize.minimize(obj, s_arr, method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-5, "fatol": 1e-5})
        if best is None or r.fun < best.fun: best = r
    map_x, map_chi2 = best.x, float(best.fun)
    samples, logps, Rhat = run_affine_mcmc(loglike, map_x, isc, bounds, n_walkers=nw, n_burn=nb, n_steps=ns, seed=seed)
    bi = int(np.argmax(logps))
    if -2.0 * logps[bi] < map_chi2:
        r2 = optimize.minimize(obj, samples[bi], method="Nelder-Mead", options={"maxiter": 2000})
        if r2.fun < map_chi2: map_x, map_chi2 = r2.x, float(r2.fun)
    lnZ, se_lnZ = compute_evidence_student_t(loglike, samples, bounds, prior_vol, n_is=nis, df=5.0, scale=1.35, seed=seed + 1000, extra_filter=efilt)
    out = {"map_x": map_x.tolist(), "map_chi2": map_chi2, "lnZ": lnZ, "se_lnZ": se_lnZ, "Rhat": Rhat,
           "Om0": (float(samples[:, 0].mean()), float(samples[:, 0].std(ddof=1))),
           "h": (float(samples[:, 2].mean()), float(samples[:, 2].std(ddof=1)))}
    if model.startswith("xi") or model.startswith("smc_xi"):
        delta = samples[:, 3] + 3.0 * samples[:, 4]
        w_s = samples[:, 4]
        denom = 3.0 * (1.0 + w_s)
        doom0 = np.where(np.abs(denom) > 1e-12, -delta / denom, np.sign(-delta) * np.inf)
        q025, q975 = np.percentile(delta, [2.5, 97.5])
        out["xi"] = (float(samples[:, 3].mean()), float(samples[:, 3].std(ddof=1)))
        out["wX"] = (float(w_s.mean()), float(w_s.std(ddof=1)))
        out["delta"] = (float(delta.mean()), float(delta.std(ddof=1)), float(q025), float(q975),
                        float(np.mean(delta > 0.0)), float(np.mean(doom0 < 0.0)))
        out["doom_fracs"] = (
            float(np.mean(doom0 < 0.0)),
            float(np.mean((doom0 >= 0.0) & (doom0 <= 0.5))),
            float(np.mean(doom0 > 0.5)),
            float(np.mean(doom0 > 1.0)),
            float(np.mean((w_s > -1.0) & (delta > 0.0))),
        )
        out["map_delta"] = float(map_x[3] + 3.0 * map_x[4])
        out["map_wX"] = float(map_x[4])
    elif model == "w0wa":
        out["w0"] = (float(samples[:, 3].mean()), float(samples[:, 3].std(ddof=1)))
        out["wa"] = (float(samples[:, 4].mean()), float(samples[:, 4].std(ddof=1)))
    return tag, out

# ==================== MAIN VERIFICATION PIPELINE ====================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-006492 VERIFICATION: xi-INDEX INTERACTING DARK ENERGY MODEL")
    print("=" * 78)

    # --- CHECK 1: Planck 2018 & DESI DR2 Calibration ---
    print("\n[CHECK 1] Planck 2018 CAMB & DESI DR2 Likelihood Benchmarks")
    ob_p, obc_p, h_p = 0.02237, 0.14237, 0.6736
    ode_p = h_p**2 - obc_p - OMEGA_RAD_NU_0
    Hf_p = lambda a: 100.0 * np.sqrt(omega_rad_nu(a) + obc_p * a**(-3) + ode_p)
    zs_p, zd_p = z_star_hs(obc_p, ob_p), z_drag_camb(obc_p, ob_p)
    rs_p, rd_p = sound_horizon_exact(zs_p, ob_p, Hf_p), sound_horizon_exact(zd_p, ob_p, Hf_p)
    dm_p18 = _get_dm_star_p18()
    th100 = 100.0 * rs_p / dm_p18
    print(f"  Planck 2018 fiducial: z*={zs_p:.2f} (1089.92), zd={zd_p:.2f} (1059.94), "
          f"r*={rs_p:.3f} (144.43 Mpc), rd={rd_p:.3f} (147.09 Mpc), 100*theta*={th100:.5f} (1.04110), raw_s8={S8_P18_RAW:.4f} (0.8111)")
    assert abs(rs_p - 144.43) < 0.05 and abs(rd_p - 147.09) < 0.05 and abs(th100 - 1.04110) < 0.0002
    assert abs(S8_P18_RAW - 0.8111) < 0.005

    r_desi = optimize.minimize(lambda x: eval_chi2(x, "lcdm", None, True, False), [0.303, 0.02223, 0.682], method="Nelder-Mead")
    print(f"  DESI DR2 + CamSpec LCDM: Om0={r_desi.x[0]:.4f} (2503.14738: 0.3027+-0.0036), H0={100*r_desi.x[2]:.2f} (68.17+-0.28)")
    assert abs(r_desi.x[0] - 0.3027) < 0.003 and abs(100*r_desi.x[2] - 68.17) < 0.3

    # --- CHECK 2: Analytic Theorems 1, 2, 3 ---
    print("\n[CHECK 2] Analytic Theorems 1-3")
    # Theorem 1a: Asymptotic early-Universe matter density accuracy at z*=1090
    Om0_t, xi_t, wX_t = 0.13, 3.9, -0.67
    kap_t = (1.0 - Om0_t) / Om0_t
    a_s = 1.0 / 1091.0
    Om_early_exact = Om0_t * (1.0 + kap_t)**((xi_t + 3*wX_t)/xi_t)
    Om_a_star = Om0_t * ((1.0 + kap_t)/(1.0 + kap_t * a_s**xi_t))**(1.0 + 3*wX_t/xi_t)
    rel_asymp = abs(Om_a_star / Om_early_exact - 1.0)
    print(f"  Theorem 1a (z*=1090): kappa*a_*^xi = {kap_t * a_s**xi_t:.2e}, |a^3 rho_m(a_*)/rho_m^early - 1| = {rel_asymp:.2e}")
    assert rel_asymp < 1e-8

    # Theorem 1b: 1D degeneracy valley in compressed CamSpec CMB (3 nums) + scalar ACT DR6 lensing amplitude (1 num)
    cl_chi2s = []
    for dv in [-1.0, -0.5, 0.0, 0.5, 1.0, 1.5]:
        def obj_cl(x):
            Om0, ob, h, wX = x
            xi = dv - 3.0 * wX
            if Om0 <= 0.02 or Om0 >= 0.85 or ob <= 0.015 or ob >= 0.035 or h <= 0.4 or h >= 1.1 or xi <= 0.2 or xi > 10.0 or wX >= -0.05 or wX < -2.5:
                return 1e20
            return eval_chi2([Om0, ob, h, xi, wX], "xi_consistent_cdm", None, use_bao=False, use_cc=False, lens=ALENS_ACT, rsd=None, use_fb=False)
        om_g = np.clip(0.31 * np.exp(-0.4 * dv), 0.08, 0.60)
        r_cl = optimize.minimize(obj_cl, [om_g, 0.02223, 0.674, -1.0], method="Nelder-Mead", options={"maxiter": 2000})
        cl_chi2s.append((dv, r_cl.fun))
    print("  Theorem 1b (Compressed CamSpec CMB + scalar ACT Lensing 1D valley):", ", ".join(f"d={d:+.1f}: chi2={c:.3f}" for d, c in cl_chi2s))
    assert all(c < 1.0 for _, c in cl_chi2s), "Compressed 4-observable CMB+Alens likelihood admits a 1D valley in 5 parameters!"

    # Theorem 2: Exact Monotonicity & Sign-Flip Identity dw_eff/dz
    rng = np.random.default_rng(42)
    max_rel = 0.0
    n_chk = 0
    for _ in range(500):
        xi = rng.uniform(0.3, 6.0); wX = rng.uniform(-2.5, -0.2); kap = rng.uniform(0.1, 30.0); z = rng.uniform(0.0, 5.0)
        p = -3.0 * wX / xi
        u = kap * (1.0 + z)**(-xi)
        if abs(p - 1.0) < 1e-4 or u < 1e-4: continue
        def weff_z(zv):
            uv = kap * (1.0 + zv)**(-xi)
            return wX * uv * (1.0 + uv)**(p - 1.0) / np.expm1(p * np.log1p(uv))
        eps = 1e-6 * (1.0 + z)
        num = (weff_z(z + eps) - weff_z(z - eps)) / (2.0 * eps)
        gp = p * u * (1.0 + u)**(p - 1.0) / np.expm1(p * np.log1p(u))
        ana = (xi**2 / (3.0*(1.0+z))) * (gp / ((1.0+u)*np.expm1(p*np.log1p(u)))) * (np.expm1(p*np.log1p(u)) - p*u)
        max_rel = max(max_rel, abs(num - ana) / max(abs(ana), 1e-12))
        assert np.sign(ana) == -np.sign(xi + 3.0 * wX)
        n_chk += 1
    print(f"  Theorem 2 (w_eff monotonicity & sign flip): {n_chk} random points, max rel err = {max_rel:.2e}, 100% sign match")
    assert max_rel < 1e-5

    # Theorem 3: Exact super-Hubble linear stability eigenvalues (Gavela et al. 0901.1611 Eqs. 333-341)
    max_det_err = 0.0
    for _ in range(200):
        cs2_r = rng.uniform(0.05, 1.5); w_r = rng.uniform(-2.0, -0.35); d_r = rng.uniform(-3.0, 3.0); q_r = rng.choice([0.5, 1.0])
        M_g = super_hubble_matrix(d_r, w_r, cs2=cs2_r, q=q_r, mom="geodesic_cdm")
        det_ana = 3.0 * (cs2_r - w_r) * (1.0 + q_r - 3.0 * d_r)
        max_det_err = max(max_det_err, abs(linalg.det(M_g) - det_ana))
        M_x = super_hubble_matrix(d_r, w_r, cs2=cs2_r, q=q_r, mom="comoving_de")
        det_x_ana = 3.0 * (cs2_r - w_r) * (1.0 + q_r)
        max_det_err = max(max_det_err, abs(linalg.det(M_x) - det_x_ana))
    assert max_det_err < 1e-11
    d_2512 = -(-0.013) / (3.0 * (1.0 - 0.989))
    d_2607 = -(-0.035) / (3.0 * (1.0 - 0.932))
    d_cons = -(+2.80) / (3.0 * (1.0 - 0.569))
    lam_2512_rd = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(d_2512, -0.989, 1.0, 1.0)))))
    lam_2512_md = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(d_2512, -0.989, 1.0, 0.5)))))
    lam_2607_rd = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(d_2607, -0.932, 1.0, 1.0)))))
    lam_2607_md = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(d_2607, -0.932, 1.0, 0.5)))))
    lam_cons_rd = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(d_cons, -0.569, 1.0, 1.0)))))
    lam_d1_rd   = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(1.0, -0.989, 1.0, 1.0)))))
    lam_d1_md   = float(np.max(np.real(linalg.eigvals(super_hubble_matrix(1.0, -0.989, 1.0, 0.5)))))
    xi_mc = rng.uniform(0.5, 6.5, 200000); w_mc = rng.uniform(-2.0, -0.2, 200000)
    area_mc = 10.8 * float(np.mean((xi_mc + 3*w_mc)*(1 + w_mc) > 0.0))
    print(f"  Theorem 3 (Super-Hubble stability, max det err={max_det_err:.1e}): geodesic thresholds d_crit=2/3 (RD), 1/2 (MD); Gavela d=1 -> lam={lam_d1_rd:+.3f}(RD)/{lam_d1_md:+.3f}(MD)")
    print(f"    Central fits: 2607.12283 d0={d_2607:+.3f} (maxRe lam={lam_2607_rd:+.3f} RD, {lam_2607_md:+.3f} MD -> linearly stable); "
          f"2512.07281 d0={d_2512:+.3f} ({lam_2512_rd:+.3f} RD, {lam_2512_md:+.3f} MD -> linearly stable); "
          f"Union3 BG MAP d0={d_cons:+.3f} ({lam_cons_rd:+.3f} RD -> a priori stable)")
    print(f"    A priori d0<0 prior area = {area_mc:.3f} (analytic 7.760 / 10.80)")
    assert 0.0 < d_2607 < 0.5 and 0.0 < d_2512 < 0.5 and d_cons < 0.0
    assert lam_2607_rd < 0 and lam_2607_md < 0 and lam_2512_rd < 0 and lam_2512_md < 0 and lam_cons_rd < 0
    assert lam_d1_rd > 3.0 and lam_d1_md > 3.8 and abs(area_mc - 7.76) < 0.05

    # --- CHECK 3: 1D Profile Likelihoods (Union3 and No-SN, parallelized) ---
    n_workers = min(48, os.cpu_count() or 1)
    deltas_prof = [-0.6, -0.3, -0.035, 0.0, 0.2, 0.4, 0.7, 1.0, 1.5, 2.0, 2.8]
    deltas_nosn = [-0.6, -0.3, -0.1, -0.035, 0.0, 0.15, 0.4, 0.7]
    u3_cfgs = [(None, None, False), (ALENS_ACT, None, False), (None, "eboss7", False),
               (None, "sag22", False), (ALENS_ACT, "eboss7", False), (ALENS_ACT, "eboss7", True)]
    ns_cfgs = [("xi_consistent_cdm", None, None, False), ("xi_consistent_cdm", ALENS_ACT, "eboss7", False),
               ("xi_consistent_total", ALENS_ACT, "eboss7", False), ("xi_consistent_cdm", ALENS_ACT, "eboss7", True)]
    pjobs = []
    for dv in deltas_prof:
        w_g = float(np.clip(-0.95 + 0.14 * dv, -1.3, -0.45))
        for j, (lens, rsd, fb) in enumerate(u3_cfgs):
            pjobs.append((("u3", j), dv, "xi_consistent_cdm", "Union3", lens, rsd, fb, 0.678, w_g))
    for dv in deltas_nosn:
        w_g = float(np.clip(-1.02 + 0.14 * dv, -1.35, -0.45))
        for j, (mod, lens, rsd, fb) in enumerate(ns_cfgs):
            pjobs.append((("ns", j), dv, mod, None, lens, rsd, fb, 0.690, w_g))
    pres = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for kind, dv, fun, wx in ex.map(_prof_job, pjobs):
            pres[(kind, dv)] = (fun, wx)

    print("\n[CHECK 3a] 1D Profile Likelihood chi2(xi + 3w_X) on Union3 (CDM, geodesic)")
    print(f"  {'xi+3wX':>7s} | {'BG_only':>7s} | {'+Lens':>7s} | {'+RSD7':>7s} | {'+Sag22':>7s} | {'+L+RSD7':>7s} | {'+L+R7+fb':>8s}")
    prof_store = {}
    for dv in deltas_prof:
        row = [pres[(("u3", j), dv)][0] for j in range(len(u3_cfgs))]
        prof_store[dv] = row
        print(f"  {dv:+7.3f} | {row[0]:7.2f} | {row[1]:7.2f} | {row[2]:7.2f} | {row[3]:7.2f} | {row[4]:7.2f} | {row[5]:8.2f}")
    assert prof_store[0.0][0] - prof_store[2.8][0] > 12.0
    assert prof_store[2.8][1] - prof_store[0.7][1] > 14.0
    assert prof_store[0.0][5] - prof_store[0.4][5] < 2.0
    assert all(prof_store[-0.035][j] > prof_store[0.0][j] for j in range(6))

    print("\n[CHECK 3b] 1D Profile Likelihood chi2(xi + 3w_X) on No-SN (flat around 0 with w_X < -1)")
    print(f"  {'xi+3wX':>7s} | {'CDM_BG':>7s} | {'CDM+L+R7':>8s} | {'Tot+L+R7':>8s} | {'CDM+L+R7+fb':>11s} | {'wX(CDM+L+R7)':>12s}")
    nosn_prof = {}
    for dv in deltas_nosn:
        row = [pres[(("ns", j), dv)][0] for j in range(len(ns_cfgs))]
        wxs = [pres[(("ns", j), dv)][1] for j in range(len(ns_cfgs))]
        nosn_prof[dv] = (row, wxs)
        print(f"  {dv:+7.3f} | {row[0]:7.2f} | {row[1]:8.2f} | {row[2]:8.2f} | {row[3]:11.2f} | {wxs[1]:+12.3f}")
    assert abs(nosn_prof[-0.3][0][1] - nosn_prof[0.0][0][1]) < 0.35 and nosn_prof[0.0][1][1] < -1.0

    # --- SUITES A0, A1, B, C, D: Parallel MCMC + Student-t Bayesian Evidence ---
    jobs = []
    # Preserve exact deterministic seeds (209+) for Suites B, C, D!
    seed_i = 208
    def add(tag, model, sn, lens, rsd, fb, pert, bounds, pvol, stable=False, nw=None, nb=None, ns=None, nis=None, seed_override=None, extra_kw=None):
        nonlocal seed_i
        if seed_override is None:
            seed_i += 1
            sd = seed_i
        else:
            sd = seed_override
        if nw is None:
            if model in ("lcdm", "wcdm", "smc_lcdm"): nw, nb, ns, nis = 16, 100, 260, 2500
            else: nw, nb, ns, nis = 20, 160, 340, 3500
        jobs.append((tag, model, sn, lens, rsd, fb, pert, bounds, pvol, stable, nw, nb, ns, nis, sd, extra_kw or {}))

    # Suite B (seeds 209..228): Consistent BG-only
    for sn in [None, "Pantheon+", "DES-Dovekie", "Union3"]:
        k = sn if sn else "NoSN"
        add(f"B:{k}:lcdm", "lcdm", sn, None, None, False, "geodesic_cdm", BOUNDS_BASE, V_BASE)
        add(f"B:{k}:wcdm", "wcdm", sn, None, None, False, "geodesic_cdm", BOUNDS_WCDM, V_WCDM)
        add(f"B:{k}:w0wa", "w0wa", sn, None, None, False, "geodesic_cdm", BOUNDS_W0WA, V_W0WA)
        add(f"B:{k}:xi_cdm", "xi_consistent_cdm", sn, None, None, False, "geodesic_cdm", BOUNDS_XI, V_XI, nw=28, nb=320, ns=600, nis=6000)
        add(f"B:{k}:xi_tot", "xi_consistent_total", sn, None, None, False, "geodesic_cdm", BOUNDS_XI, V_XI, nw=28, nb=320, ns=600, nis=6000)

    # Suite C (seeds 229..264): Full Consistent Early+Late (+ACT Lensing + RSD7, and +Cluster fb)
    for sn in [None, "Pantheon+", "DES-Dovekie", "Union3"]:
        k = sn if sn else "NoSN"
        add(f"C1:{k}:lcdm", "lcdm", sn, ALENS_ACT, "eboss7", False, "geodesic_cdm", BOUNDS_BASE, V_BASE)
        add(f"C1:{k}:wcdm", "wcdm", sn, ALENS_ACT, "eboss7", False, "geodesic_cdm", BOUNDS_WCDM, V_WCDM)
        add(f"C1:{k}:w0wa", "w0wa", sn, ALENS_ACT, "eboss7", False, "geodesic_cdm", BOUNDS_W0WA, V_W0WA)
        add(f"C1:{k}:xi_cdm", "xi_consistent_cdm", sn, ALENS_ACT, "eboss7", False, "geodesic_cdm", BOUNDS_XI, V_XI, nw=24, nb=220, ns=440, nis=4000)
        add(f"C1:{k}:xi_tot", "xi_consistent_total", sn, ALENS_ACT, "eboss7", False, "geodesic_cdm", BOUNDS_XI, V_XI, nw=24, nb=220, ns=440, nis=4000)
        add(f"C2:{k}:lcdm", "lcdm", sn, ALENS_ACT, "eboss7", True, "geodesic_cdm", BOUNDS_BASE, V_BASE)
        add(f"C2:{k}:wcdm", "wcdm", sn, ALENS_ACT, "eboss7", True, "geodesic_cdm", BOUNDS_WCDM, V_WCDM)
        add(f"C2:{k}:w0wa", "w0wa", sn, ALENS_ACT, "eboss7", True, "geodesic_cdm", BOUNDS_W0WA, V_W0WA)
        add(f"C2:{k}:xi_cdm", "xi_consistent_cdm", sn, ALENS_ACT, "eboss7", True, "geodesic_cdm", BOUNDS_XI, V_XI, nw=24, nb=220, ns=440, nis=4000)

    # Suite D (seeds 265..282): Robustness Matrix on Union3
    d_cfgs = [
        ("PR4_L_R7_fb", ALENS_PR4, "eboss7", True, "geodesic_cdm", False, V_XI, None),
        ("ACTPR4_L_R7_fb", ALENS_ACT_PR4, "eboss7", True, "geodesic_cdm", False, V_XI, None),
        ("ACT_L_Sag22_fb", ALENS_ACT, "sag22", True, "geodesic_cdm", False, V_XI, None),
        ("ComDE_L_R7", ALENS_ACT, "eboss7", False, "comoving_de", False, V_XI, "C1:Union3"),
        ("LocH_L_R7_fb", ALENS_ACT, "eboss7", True, "geodesic_cdm_locH", False, V_XI, "C2:Union3"),
        ("Stable_L_R7_fb", ALENS_ACT, "eboss7", True, "geodesic_cdm", True, V_XI_STABLE, "C2:Union3"),
        ("ACT_L_only", ALENS_ACT, None, False, "geodesic_cdm", False, V_XI, None),
        ("RSD7_only", None, "eboss7", False, "geodesic_cdm", False, V_XI, None),
    ]
    for rname, lens, rsd, fb, pert, stable, pvol, reuse in d_cfgs:
        if reuse is None:
            add(f"D:{rname}:lcdm", "lcdm", "Union3", lens, rsd, fb, pert, BOUNDS_BASE, V_BASE)
            add(f"D:{rname}:wcdm", "wcdm", "Union3", lens, rsd, fb, pert, BOUNDS_WCDM, V_WCDM)
        add(f"D:{rname}:xi_cdm", "xi_consistent_cdm", "Union3", lens, rsd, fb, pert, BOUNDS_XI, pvol, stable=stable, nw=18, nb=140, ns=280, nis=2800)

    # Suite A0 (exact SimpleMC 2607.12283 reproduction: DR1 NoSN/Union3 + all 4 DR2) & Suite A1 (controlled ablation: ONLY ocb & rd -> early)
    smc_seed = 500
    for dr, sn in [(1, None), (1, "Union3"), (2, None), (2, "Pantheon+"), (2, "DES-Dovekie"), (2, "Union3")]:
        k = f"DR{dr}_{sn if sn else 'NoSN'}"
        smc_seed += 1
        add(f"A0:{k}:lcdm", "smc_lcdm", sn, None, None, False, "geodesic_cdm", BOUNDS_2607_EX[:3], V_2607_EX_BASE,
            nw=16, nb=120, ns=280, nis=2500, seed_override=smc_seed, extra_kw={"dr": dr, "rad_xi": False, "bao_bug": True})
        smc_seed += 1
        add(f"A0:{k}:xi", "smc_xi_a0", sn, None, None, False, "geodesic_cdm", BOUNDS_2607_EX, V_2607_EX,
            nw=24, nb=240, ns=560, nis=4000, seed_override=smc_seed, extra_kw={"dr": dr, "rad_xi": False, "bao_bug": True})
        if dr == 2:
            smc_seed += 1
            add(f"A1:{k}:xi", "smc_xi_a1", sn, None, None, False, "geodesic_cdm", BOUNDS_2607_EX, V_2607_EX,
                nw=28, nb=320, ns=600, nis=5000, seed_override=smc_seed, extra_kw={"dr": 2, "rad_xi": False, "bao_bug": True})

    # Schedule slowest multi-probe jobs first (LPT) without changing any deterministic per-job seeds
    jobs_sorted = sorted(jobs, key=lambda j: (0 if (j[3] is not None or j[4] is not None) else 1, -j[10] * (j[11] + j[12])))
    print(f"\n[SUITES A0,A1,B,C,D] Running {len(jobs)} MCMC + Student-t Bayesian evidence jobs across {n_workers} workers...")
    res = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for fut in as_completed([ex.submit(worker_job, j) for j in jobs_sorted]):
            tag, out = fut.result()
            res[tag] = out

    # --- PRINT & ASSERT SUITE A0 & A1 ---
    print("\n[CHECK 4a — SUITE A0] SimpleMC Pipeline Reproduction of arXiv:2607.12283 Table 2")
    print("  (PLK18 + Brieden rd at present-day omega_cb,0; DESIBAOLikelihood cov+=3^2; Eq.(151) no-rad xiIDE; 2607.12283 Table 1 priors)")
    pub_2607 = {
        "DR1_NoSN":        (0.676, 0.310, -0.006, 0.032, -1.21),
        "DR1_Union3":      (0.673, 0.314, -0.031, 0.031, -2.19),
        "DR2_NoSN":        (0.681, 0.303, -0.022, 0.024, -2.83),
        "DR2_Pantheon+":   (0.679, 0.306, -0.029, 0.022, -3.77),
        "DR2_DES-Dovekie": (0.679, 0.307, -0.031, 0.023, -4.14),
        "DR2_Union3":      (0.679, 0.306, -0.035, 0.023, -4.26),
    }
    for k, (phL, pomL, pd_pub, ps_pub, pm_pub) in pub_2607.items():
        sl, sx = res[f"A0:{k}:lcdm"], res[f"A0:{k}:xi"]
        dm, ds, _, _, _, _ = sx["delta"]
        p_neg, p_wpos, p_gt05, p_gt1, _ = sx["doom_fracs"]
        dchi2 = sx["map_chi2"] - sl["map_chi2"]
        dmaxlike = 0.5 * dchi2
        lnB = sl["lnZ"] - sx["lnZ"]
        print(f"  {k:15s} | LCDM: h={sl['h'][0]:.3f}+-{sl['h'][1]:.3f} Om={sl['Om0'][0]:.3f}+-{sl['Om0'][1]:.3f} (pub {phL:.3f}, {pomL:.3f})")
        print(f"                  | xi  : h={sx['h'][0]:.3f}+-{sx['h'][1]:.3f} Om={sx['Om0'][0]:.3f}+-{sx['Om0'][1]:.3f} xi={sx['xi'][0]:.2f}+-{sx['xi'][1]:.2f} wX={sx['wX'][0]:+.3f}+-{sx['wX'][1]:.3f} xi+3wX={dm:+.3f}+-{ds:.3f} (MAP={sx['map_delta']:+.3f}; pub {pd_pub:+.3f}+-{ps_pub:.3f})")
        print(f"                  | fit : dchi2={dchi2:+.2f}, d(-maxlnL)={dmaxlike:+.2f} (pub {pm_pub:+.2f}), lnB={lnB:+.2f} | doom: P(<0)={p_neg:.3f}, P(0..0.5)={p_wpos:.3f}, P(>0.5)={p_gt05:.3f}, P(>1)={p_gt1:.3f} [R={sx['Rhat']:.3f}]")
        assert abs(sx["map_delta"] - pd_pub) < 0.005 and abs(ds - ps_pub) < 0.005
        assert abs(dmaxlike - pm_pub) < 0.20 and abs(sl["h"][0] - phL) < 0.003 and abs(sl["Om0"][0] - pomL) < 0.003
        if k.startswith("DR2_") and k != "DR2_NoSN":
            assert p_wpos > 0.75 and p_gt1 < 0.05

    print("\n[CHECK 4b — SUITE A1] Controlled Ablation Inside Reproduced SimpleMC Setup (ONLY omega_cb & rd -> early)")
    for sn in [None, "Pantheon+", "DES-Dovekie", "Union3"]:
        k = f"DR2_{sn if sn else 'NoSN'}"
        sl, s0, s1 = res[f"A0:{k}:lcdm"], res[f"A0:{k}:xi"], res[f"A1:{k}:xi"]
        dm, ds, c025, c975, ppos, pnegd = s1["delta"]
        dchi2_L = s1["map_chi2"] - sl["map_chi2"]
        dchi2_0 = s1["map_chi2"] - s0["map_chi2"]
        lnB = sl["lnZ"] - s1["lnZ"]
        print(f"  {k:15s}: Om0={s1['Om0'][0]:.3f}+-{s1['Om0'][1]:.3f}, h={s1['h'][0]:.3f}+-{s1['h'][1]:.3f}, xi={s1['xi'][0]:.2f}+-{s1['xi'][1]:.2f}, wX={s1['wX'][0]:+.3f}+-{s1['wX'][1]:.3f}, "
              f"xi+3wX={dm:+.2f}+-{ds:.2f} (MAP={s1['map_delta']:+.2f}, P>0={ppos:.4f}) | dchi2_L={dchi2_L:+.2f}, dchi2(A1-A0)={dchi2_0:+.2f}, lnB={lnB:+.2f} [R={s1['Rhat']:.3f}]")
        assert dm > 0.90 and s1["map_delta"] > 1.20 and ppos > 0.94 and dchi2_0 < -0.50

    print("\n[CHECK 4c — SUITE A2] Step-by-Step MAP Decomposition (Union3 & NoSN: A0 -> A0+rad -> A1 -> A1+rad -> Suite B)")
    for sn in [None, "Union3"]:
        k = sn if sn else "NoSN"
        def min_smc(mod, rad_xi, bao_bug, bounds, x0):
            lo = np.array([b[0] for b in bounds]); hi = np.array([b[1] for b in bounds])
            r = optimize.minimize(lambda x: 1e30 if (np.any(x<=lo) or np.any(x>=hi)) else eval_chi2_simplemc(x, mod, sn, 2, rad_xi, bao_bug),
                                  x0, method="Nelder-Mead", options={"maxiter": 6000, "xatol": 1e-6, "fatol": 1e-6})
            return r.x, r.fun
        x_a0, c_a0 = min_smc("smc_xi_a0", False, True, BOUNDS_2607_EX, [0.308, 0.02236, 0.682, 2.80, -0.94])
        x_a0r, c_a0r = min_smc("smc_xi_a0", True, True, BOUNDS_2607_EX, [0.310, 0.02236, 0.680, 2.75, -0.93])
        x_a1, c_a1 = min_smc("smc_xi_a1", False, True, BOUNDS_2607_EX, [0.11, 0.02236, 0.668, 3.80, -0.63])
        x_a1r, c_a1r = min_smc("smc_xi_a1", True, True, BOUNDS_2607_EX, [0.105, 0.02236, 0.665, 3.80, -0.62])
        x_a1w, c_a1w = min_smc("smc_xi_a1", True, True, BOUNDS_XI, [0.05, 0.02236, 0.658, 4.60, -0.52])
        sb = res[f"B:{k}:xi_tot"]
        print(f"  {k:6s}: A0(repro)={x_a0[3]+3*x_a0[4]:+.3f} -> A0+rad={x_a0r[3]+3*x_a0r[4]:+.3f} -> A1(early ocb,rd)={x_a1[3]+3*x_a1[4]:+.3f} "
              f"-> A1+rad={x_a1r[3]+3*x_a1r[4]:+.3f} -> A1+rad+wide={x_a1w[3]+3*x_a1w[4]:+.3f} -> SuiteB(Tot)={sb['map_delta']:+.3f}")

    # --- PRINT & ASSERT SUITE B ---
    print("\n[CHECK 5 — SUITE B] Consistent Early+Late Background-Only (Sign Flip to DM -> DE)")
    for k in ["NoSN", "Pantheon+", "DES-Dovekie", "Union3"]:
        sl, sw, swa = res[f"B:{k}:lcdm"], res[f"B:{k}:wcdm"], res[f"B:{k}:w0wa"]
        for mtag, mk, mname in [("CDM", "xi_cdm", "xi_consistent_cdm"), ("Tot", "xi_tot", "xi_consistent_total")]:
            sx = res[f"B:{k}:{mk}"]
            dm, ds, c025, c975, ppos, pnegd = sx["delta"]
            _, _, _, _, pq1 = sx["doom_fracs"]
            dc_l, dc_w = sx["map_chi2"] - sl["map_chi2"], sx["map_chi2"] - sw["map_chi2"]
            lnB_l = sl["lnZ"] - sx["lnZ"]
            mp = sx["map_x"]
            d0_map = -sx["map_delta"] / (3.0 * (1.0 + sx["map_wX"]))
            dm_g, _, Ob_g, Oc_g, H_g, ob_e, obc_e = solve_growth_fast(mp, mname)
            zs_b = z_star_hs(obc_e, ob_e)
            L_b = np.log1p(zs_b)
            a_hi = np.exp(-0.5 * L_b * (GL96_X + 1.0))
            H_hi, *_ = get_bg_arrays(mp, mname, a_hi, omega_rad_nu(a_hi), np.zeros_like(a_hi))
            dm_star_b = C_LIGHT * 0.5 * L_b * float(np.sum(GL96_W / (a_hi * H_hi)))
            Alens_b = float(np.mean(compute_CL_kk(dm_g, Ob_g + Oc_g, H_g, ob_e, obc_e, dm_star_b) / REF_CL))
            if mtag == "CDM":
                a08 = np.array([1.0 / 1.08])
                _, _, Ob08, Oc08, *_ = get_bg_arrays(mp, mname, a08, omega_rad_nu(a08), np.zeros(1))
                fb_b = mp[2]**1.5 * float(Ob08[0] / (Ob08[0] + Oc08[0]))
                pred_str = f"Alens={Alens_b:.3f}, fb={fb_b:.3f}"
                assert fb_b > 0.16
            else:
                pred_str = f"Alens={Alens_b:.3f}"
            assert 0.78 < Alens_b < 0.92
            print(f"  {k:12s} ({mtag}): Om0={sx['Om0'][0]:.3f}+-{sx['Om0'][1]:.3f}, xi={sx['xi'][0]:.2f}+-{sx['xi'][1]:.2f}, "
                  f"wX={sx['wX'][0]:+.3f}+-{sx['wX'][1]:.3f}, xi+3wX={dm:+.2f}+-{ds:.2f} (MAP={sx['map_delta']:+.2f}, 95%:[{c025:+.2f},{c975:+.2f}], P>0={ppos:.4f}, d0_MAP={d0_map:+.2f}, P_Q1={pq1:.4f}) | "
                  f"dchi2_L={dc_l:+.2f}, dchi2_w={dc_w:+.2f} ({np.sqrt(max(0,-dc_w)):.2f}s), lnB(L/xi)={lnB_l:+.2f} | {pred_str} [R={sx['Rhat']:.3f}]")
            assert dm > 1.2 and ppos > 0.97 and np.sqrt(max(0, -dc_w)) > 2.5 and sx["map_delta"] > 1.5 and d0_map < 0.0

    # --- PRINT & ASSERT SUITE C ---
    print("\n[CHECK 6 — SUITE C] Full Consistent Early+Late (+ACT Lensing + RSD7 [+Cluster fb])")
    for k in ["NoSN", "Pantheon+", "DES-Dovekie", "Union3"]:
        swa2 = res[f"C2:{k}:w0wa"]
        sl2 = res[f"C2:{k}:lcdm"]
        print(f"  --- {k} (w0waCDM +L+R7+fb: Om0={swa2['Om0'][0]:.3f}, w0={swa2['w0'][0]:+.3f}, wa={swa2['wa'][0]:+.3f}, dchi2_L={swa2['map_chi2']-sl2['map_chi2']:+.2f}, lnB(L/w0wa)={sl2['lnZ']-swa2['lnZ']:+.2f}) ---")
        for prefix, mk, label in [(f"C1:{k}", "xi_cdm", "CDM +L+RSD7"), (f"C1:{k}", "xi_tot", "Tot +L+RSD7"), (f"C2:{k}", "xi_cdm", "CDM +L+R7+fb")]:
            sl, sw, swa, sx = res[f"{prefix}:lcdm"], res[f"{prefix}:wcdm"], res[f"{prefix}:w0wa"], res[f"{prefix}:{mk}"]
            dm, ds, c025, c975, ppos, _ = sx["delta"]
            p_neg, p_wpos, p_gt05, p_gt1, pq1 = sx["doom_fracs"]
            d0_mean = -dm / (3.0 * (1.0 + sx["wX"][0]))
            dc_l = sx["map_chi2"] - sl["map_chi2"]
            dc_w = sx["map_chi2"] - sw["map_chi2"]
            dc_wa = sx["map_chi2"] - swa["map_chi2"]
            nsig = np.sqrt(max(0.0, -dc_w))
            lnB_l, lnB_wa = sl["lnZ"] - sx["lnZ"], swa["lnZ"] - sx["lnZ"]
            print(f"    {label:13s}: Om0={sx['Om0'][0]:.3f}+-{sx['Om0'][1]:.3f}, h={sx['h'][0]:.3f}+-{sx['h'][1]:.3f}, xi={sx['xi'][0]:.2f}+-{sx['xi'][1]:.2f}, wX={sx['wX'][0]:+.3f}+-{sx['wX'][1]:.3f} (MAP={sx['map_wX']:+.3f}), "
                  f"xi+3wX={dm:+.3f}+-{ds:.3f} (MAP={sx['map_delta']:+.3f}, 95%:[{c025:+.2f},{c975:+.2f}], P>0={ppos:.3f}) | "
                  f"dchi2_L={dc_l:+.2f}, dchi2_w={dc_w:+.2f} ({nsig:.2f}s), dchi2_w0wa={dc_wa:+.2f}, lnB(L/xi)={lnB_l:+.2f}, lnB(w0wa/xi)={lnB_wa:+.2f} | "
                  f"d0_mean={d0_mean:+.2f}, P(d0<0)={p_neg:.3f}, P(>0.5)={p_gt05:.3f}, P(>1)={p_gt1:.3f} [R={sx['Rhat']:.3f}]")
            assert c025 < 0.0 < c975, f"Zero must lie inside 95% CI for {k} {label}!"
            assert nsig < 1.6, f"Significance should collapse below 1.6 sigma for {k} {label}!"
            if k != "NoSN":
                assert dm > 0.0 and sx["wX"][0] > -1.0 and d0_mean < 0.0
            else:
                assert sx["wX"][0] < -1.0
            assert lnB_l > 2.8 and lnB_wa > 3.0 and dc_wa > 6.0

    # --- PRINT & ASSERT SUITE D ---
    print("\n[CHECK 7 — SUITE D] Union3 Modeling & Dataset Robustness Matrix")
    for rname, lens, rsd, fb, pert, stable, pvol, reuse in d_cfgs:
        sl = res[f"{reuse}:lcdm"] if reuse else res[f"D:{rname}:lcdm"]
        sw = res[f"{reuse}:wcdm"] if reuse else res[f"D:{rname}:wcdm"]
        sx = res[f"D:{rname}:xi_cdm"]
        dm, ds, c025, c975, ppos, _ = sx["delta"]
        dc_l, dc_w = sx["map_chi2"] - sl["map_chi2"], sx["map_chi2"] - sw["map_chi2"]
        nsig = np.sqrt(max(0.0, -dc_w))
        lnB_l = sl["lnZ"] - sx["lnZ"]
        print(f"  {rname:16s}: Om0={sx['Om0'][0]:.3f}+-{sx['Om0'][1]:.3f}, xi+3wX={dm:+.3f}+-{ds:.3f} (95%:[{c025:+.2f},{c975:+.2f}], P>0={ppos:.3f}) | "
              f"dchi2_L={dc_l:+.2f}, dchi2_w={dc_w:+.2f} ({nsig:.2f}s), lnB(L/xi)={lnB_l:+.2f}")
        if rname != "RSD7_only":
            assert c025 < 0.0 < c975 and nsig < 1.9 and lnB_l > 3.5 and dm > 0.0
        else:
            assert dm > 1.0 and nsig > 2.4

    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time()-t0:.1f}s!")
    print("=" * 78)

if __name__ == "__main__":
    main()
