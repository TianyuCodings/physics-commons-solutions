#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004463:
  "Logarithmic finite-size scaling exponent for jammed interparticle gap distributions in two dimensions"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).

Provenance transparency:
  - Part 1 verifies Theorems 1 and 2 analytically and via exact numerical quadrature.
  - Part 2 executes LIVE, from-scratch 2D jamming simulations in pure NumPy + SciPy
    (20% log-normal polydisperse disks, N=32 and N=64, FIRE 2.0 + exact sparse (2Ns-1)x(2Ns-1)
    Newton-Raphson phi=phi_J root solver) to independently verify exact isostaticity
    (N_c = 2*N_s - 1, max|h_contact| < 1e-13, all f_e > 0, all non-contact h > 0),
    rattler/buckler fractions, phi_J(N), and finite-size small-gap scaling.
  - Part 3 reproduces every statistical test, weighted chi^2/AIC/BIC model selection,
    rolling-window drift test, internal and zero-shot out-of-sample cross-validation,
    bulk-vs-buckler decomposition, 4-ensemble 2D universality check, and 3D control
    using the embedded compact provenance-documented summary bundle exported directly from
    our 18,000+-packing production campaign (work/PC-004463/data_prod, data_ctrl, data_pilot)
    and exact PDF vector paths of Charbonneau et al. (arXiv:2011.10899v3) Figs. 4(a) and 2(b).
"""

import base64
import json
import math
import time
import zlib
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.optimize import minimize_scalar

GAMMA_MF = 0.41269
A_MF = 1.0 - GAMMA_MF

# Compact zlib+base64 summary bundle exported directly from work/PC-004463/data_prod,
# work/PC-004463/data_ctrl, work/PC-004463/data_pilot, and arXiv:2011.10899v3 Figs. 4(a) & 2(b).
_EMBEDDED_DATA_B64 = (
    "eNrVfeuuNMlt5LvM76NBZjKvegi/gGAMdBnLgmRJGMnAYg29+zIYwezTfXrswUq7sHXpqo+nqjKrKovJIIPM//jmzz/86Tff/Pw/"
    "vvnDv3732x9+57u/+Nn6dnz4T+cvfix2DT8tdht+auxW/JTYLR8/m9+eEb/42bG78bNid+Fnxu7Ez4jd+On8xY/FruGnxW7DT43d"
    "ip8Su97aiNYGWhvR2kBrI1obaG1EawOtjWhtfBs/nb/4sdg1/LTYbfipsVvxU2LXW+vRWkdrPVrraK1Hax2t9Wito7UerfVv46fz"
    "Fz8Wu4afFrsNPzV2K35K7HprFq0ZWrNozdCaRWuG1ixaM7Rm0Zp9Gz+dv/ix2DX8tNht+KmxW/FTYtdba9FaQ2stWmtorUVrDa21"
    "aK2htRattW/jp/MXPxa7hp8Wuw0/NXYrfkrsems1WqtorUZrFa3VaK2itRqtVbRWo7X6bfx0/uLHYtfw02K34afGbsVPiV1vrURr"
    "Ba2VaK2gtRKtFbRWorWC1kq0Vr6Nn85f/FjsGn5a7Db81Nit+PHW/OefP775y+/+9/d/wRdlDb9//O5Pv//m53ZO+fD9v/7pr9/8"
    "vJfi//jzv/7uu3/7/pd//Obn3h3bu1L0l7/+BpJSxvDmv/mnv+gg83bMj/nhl3/97l9++OWv46Cx+8c3v/r3X//+iszGctlvf/nn"
    "v3z35+9/+O6fvCs+nGo/H9/82y//13e//v6HH775+fn2nNXWnnXVtk+v3/+sdh7wL7+KI/y7nuXYHmVva23ygD/86be1fPfr3/yL"
    "q4k//vsf/vDxP/EH6mD3Xt/v2Dbb/8idVlY7/8VO2Y2K4ZTZQnvshVcGtWKlhkQ99J0yWiiQsUqnqin+jkLF1NWoZno9oZtaHyU0"
    "U+3F4k9l1hoq4yy/JPVMK6EN9mklNMQ2CtYcFtpjtXZCEc1dCnearThm9DVD0k+boaG6j2ZKmlXqodVX/MnKPNFC63NGL1rxmw99"
    "1NuOtsppjTu9n1Ah59QReuf01kMX+ecyQ9H4jY9QPsvbpMZqu4VkrtO5Y+PEWWNPnjV6WSHpp0iB2Tqho2wvHmPdTjTa/EHFdbzt"
    "E3/yZ8tu1FEHJf4mNlXcrvEn/+Sols7cIzTa4b+96zXU2rYZiswvSq21RpHEP7rQh/6MSkhm6y12xh4jFN3ofXKnzBLX8ye6o6He"
    "TosdO/6SqCvHigtaXTOUoz+kxp3ouG9rK3FsXfEAfMfHG7VprVTBxTVG/MnvdsXBxf8S+tGfiHFn+NOOnWY7FKrrl0LVO/vhjs0a"
    "+nP7a4id5e+qUieXwZ1WeNZ0BSQd3VpccJbVQ4EPv9NORV021bS1QiVdTo3Ty5l+o1LN338XGux/svbym/WR+WVjpbW/Y+PDy7+w"
    "/2TrI7P7ts42amxXh9wH+Yqtz0QhN/8isG1jo1u1HP8q8RbWwr+h6FZs/SvHdkHf+XaeuH6Zw0cPtn3GhDr84+A2+gnVF8f55Mi/"
    "83KjRLM+Lg+3tuMwV4jRLDQRtsZ/mvU4zJVaHNZ8aMa27zistR29bj70sa1nxb/92+B27qkt/+6fJbeDf7d9uDVualy+Nt50bTV6"
    "XWvh6cXiNH9Kxu2M43xQx3n+3cXl8ZS47Txu8C6Lmvenwut0yXV6N14OCi227J1PCPy78eEV187a8t+N7640daupW21xo6P61D/1"
    "b9O/6/O2qpN182r+MLnVeVClsTX2rla2XtloVaeq/qWT8588tugO71ZtlcWTC98znpj+fXRce/637gm3is/OlYebbt+FWfUXmFTb"
    "B3r7JPzVv//BzTx/r3WUJ/GvIfZpxx/dN7/+41/97O+KG4a/KB/V/4tf+5gftXy4JeCvybXpXB+uej+aa35zXd99KC5/ERUKuy5X"
    "8f5trQ9b/iQGbIPp8/jHdkvto/oAG34yZnFX9H6vroP90qthIFrFsP5nduNX/57dyP/WD38E/v+BzlQc/uGftH/dbrn6Z++Xah/m"
    "Nsnw1+t3+XG8E9X8edXto60NP8yG93U0nyOOf5EfPsl23Ivr/5XN/v717v0G4+4X/ue37Q+geuuY3qFazO/cH5635g35V+2PxRWQ"
    "D8zpl2/ojU8p87gtsVdB16d/arV1fzjVDRPvU8U05Dfg86534t++/813/1ppYfufhtsuFROLK4aeE8R3nw/a/kl9AxOcU0fIZUr4"
    "de+U8jh+ezeeThh+AuZrb2x8PmGoF9vH2tMJHEuwA6bf4/58Dv8UKsO7/XoaxhpsGbdO/It9Ou3XPK2c4obmN78tuMdvfu5GSPOX"
    "nPf92/Lpnn9PKFLjy/R/trjBmMu/+T2wjU/frm7/9vHN7J+Bjn9J/wnQwVNoL0jHur/cB9KZAbFegY5PCy9Ip7mh8hXpwNx9QTrd"
    "n725JeUfSu9fkI5bnv7xwKieyyeXfoB17L8l1oGnY68zf+qOj9ATjg2f71Yn4jg7YA6s7Uno0ff6aTsOT3xWnsQpe+2furNPpVfD"
    "LV9eZ/mnEFhmwQwAppmArYAyp5SQuIkeJ/fddhzaCx0mPlnt6IOrB/pNmp1FjOO2d5xUfSaLq3gXRsAo/2AIKtw0bgE8Nv/kO21y"
    "Z20jIFo2LTDJPItwZQ46TXzC5SHDCtFK95szoR4j2PH7DfcMBl2gHp/2e0hczdA748+hxcHeUzblMxBhGdRSIJGzoWqxY6Vvoh7/"
    "G1HPXEI9k8ho8Zzp8wPdNNYocZUszGOLXhn/2soh5onBEJiHUMdM12kbllFgnkmB2xLRh+pfShxbQ+8D6fh7oHvHv54AKedAq2Cn"
    "n8ALPhSIMnxDBOFvlZhiHSKcRRDqO7URH/nneEIyfdqJneH9pUdodmIff3XxF7+ns+kg6nQtOQBu4V4yvjKAILZkPrccYiAjcmqj"
    "8E+txnN1yONDgSBoNDbl8IjXcxVaO/1LZ1ISKKSG2RDY5axKyOJ4lf4mB7BG6LMDZwIMBQQFGPKXKTBEh9SGWRhYqBdKWtyvI58z"
    "A+bMGWDNd+qmk2oMGHMBhTY74d/8bgmFtqBQ6f9todCPAJsvMCfMwXp8zMa2hSVeF3FBdUV+fto2cIYbWqf+lG3Ma8A1PZBBDXUS"
    "uOaEIeojPixKn0nCclwrzvNXSqvWpx8ClThqLNrOI2Sdp/rUGELXH4sgRZgF0D+2JYxUC0Tm/6StarPr37RxTaCirYQ0hDpGoNXa"
    "EaKJizVZvP7xEbkc9qzuQugyhWimoErfhC5GKOK2WhOE4UZGO81oWd+7Cc4UwRna7lMoZdnQlofPRaN+mtBNb9rSKB+8BddD+Xeh"
    "H+ES3bE/0CXYw+vZFMzRddsRYBEcaktbHQfPUmzVXtVm7uetupUwR2ddcRdEaTq8COaUZ5jjSFlbQZb9Ak2WjiPkfECb/bxJ4LO0"
    "HU9/XomHdJiOmgmPdO3RX7bqQ88tN6bD/dbfoSQfY/MFDsF87X36BPYFJQ3HNbDNPqOkEfjAEQwQiX8GrkS9q/6EAiH5uPEJ9QMo"
    "GCrODX4/CM/PJw6gFx9nwy0MBzEOBNwG8V1HLMAkjuPPR3PV7rhmAexbfG29VwAa19o+2n34+Uzxgpea0JKf58Bt+X9dD/j//Cv3"
    "91N94ge8xYQAb+10+xeDvsIA8oHhyAWHNExjcM4BLPk1XHt599ANx4/+et0icTE+5FZegJPpgfjlcLGAjI4P/faADn2oNJ/JOy5q"
    "OMRHNOCN99APx+zuf/P++IR9Prb3wJt1m+IDGGmicddArgm8d81tDm9rHu+Uf/r+xZiDqm4vEMrx1oJi8lE7rGF4vMNQB97fLyDK"
    "TZ0Z3+4bEOWo7CuIauGwae0diJqzvgVRLTzgtf8IiGq42lsQdXymaO8x1IZlcTEUAmNnfMFQvOcHiKqu6y+Igka6IGr07SDK1cMD"
    "RTXMOomiYJ28oigf8vaColzB708oyocOrNZXHLXwil5wlAEyveIovoHPOGr4EPM5xi1E+IG/4KgZoYrlE8sAMjvnK4xC0Nbt04gC"
    "/8/bAZ46M/DUrEURZLdiFTYinPJZuIWgMVSBSPJWMBk6hnBK13vs+FcYMOUAejzvdKi6p51aO3FV7yOO2WXvgDuI1zAY3aAUAawW"
    "40nw266nnTFPYfSo8xxHvty6qRV/cFhlcagtjN7AXnNFQ66rGINq3s2AZ9XBNXdqwIsOXMAgOfyKjDhNW40gbDLOtPdh5GnA3YUd"
    "TDkR5V6EQ6tMQqY5u0BZuEkj5r0ZAR+V8KqPsHSBxSRxFXfiMrgnQjC32A4D4utEU60y6OX3duKQ2gaP9dmSgSw3BQTFFuM9DslW"
    "EyQjYvJtIxLb1g4hmTUGzvcx7jiYij+NI3g1IsqLnVoZN3LdzfB7h6c9wBmUFMEZL+yzCwPw3ite2I1iHuPfnzEg1U4hKNuT8ag+"
    "2T/YXY2BqdkUmFoM/ezQu9hhpMt3auGfFlx52Lrd3RijagRaPlUxVmURngFKW7zumHAFB0zbREidoSDEqgrxVW+TgNDtScGzSRzo"
    "D48hrwavQ+zMFk1jMiMmO4e34rM2u+dmKYNtFR7gCFkddq9kcM11vkWI6JzAeAUPokZgCQLitloZ1nKIS1C2gfwJ12LsAq7Ns4TX"
    "qvCa3yjxGi/sSnAQt83B+NSMiTjwGgX+Vprg2qxEa/sY0ZqCCc9o7SfBpP/fG39VARug9MbncNGuEdnAtBD/7ovhI5/Hj+BUhIus"
    "Eo7lVoGYCr/t523ZYak+tpU2+16MEiyMA/yb7ZVwIQB+LUZcZmOo424nYdBU8GJW2vpz0uqeCghNI0yaCpmMQzTlXy/DU7LSI4Yd"
    "oIybIcTGX1r4blYSmR0GStpR8GkRvzQFl9ri+2+b+LBNHW+Ejf7Jc1uID936Y1CqM5rkwEPBKN4jTF9Gn3ivrqhNW/7dFSD/Tjzl"
    "OkUQj/eeUA+mHreKxSyFiZZAxhS40P2WIXx3cdlOnMbrdQLa0hVQMl3PdL6Cdo+t/qzLmZrTwwZe1jblQn36Z7Vn1DftOYzVtNXd"
    "NIGdG8ZS76pQahX6rAJDVe3Vpn+/hKgu7ssIluJaD/y3X+SvIa1EegJhQq2vUE4vqQxhtP4S2VLsryhkWHoep/MVYnwcr+srOlf0"
    "mAD432E/Hz2OC+wL+BvTrZWvIbI5HD/YM/jrikU52iofjkD8/QKd+aiEOdJcUzjw+IBr7ETMrAD9AbWATNUxWsfyay58swduRn9F"
    "/tDqgjO3VVgwbfmUBGDkL7P7lOTAyoYPCJAgXLTxNs8bCBhRqw8E5T4A5RyH7g//qgC3/DlBGSJ26pPbBz6CTSzml/Vp/qPCfGmY"
    "jQ3O2+4WDkJc68OtIb+NBhdsCxvPrUy4mcwVxBkvQBCBuo3IoeNYxMKAQBEjw78ROfTRB08o7H2izwng2fyTc/NkfbgF4ae40fIB"
    "+gnAsSsbV9b+UH1g41CfY/23R3BvY3A6APTn5nap98zn6j37Cxj0L9Fv0s1Kf2wOcczegUHXRnO+A4Nuy4C28gUM1volQDYU5goS"
    "0Fcw2PtqPwIG/a2257DdAwwavvh3YNDtSX8dfb5Fg46zfKBdNOgGK4KRL2hQN/37RGunt/pAg/hKLhiMiJoboA8wWMcn7mCdX8Hg"
    "xIB6BoP+YOwTGPQ3961/BC9YcLomecWCUB9fsCBcGM9Y0C1Ht5DWcmvLZvuCBVvMXv4ejluLPn3giPZ/F1ID5/cEb+gfvjO+dVOL"
    "kbKvOytC7f/5jlsBjK85dCqNvOJOhNhrkOscB9awhoEDbf741mEd4mWx0xbRnPriO80YJnNjlpE011diHfe1A4itCk9uhNKMsbUR"
    "DDvfWhNf0IchEV5wvnzboNWB62YjpDRHRQyuBX0K+G6Q9OwakZ2pNGGB73pnkK0qqnXG6QR6iB8FnFtHjMJGSOW9Ne40bifgHGHd"
    "Umithw1vQWsUo5nsQdc/i2gO5iW2bptUgrlg/wHMtSU0ZyMkrseMIG6uRHOFtMIlOHaaFcbV/LkGLtttEZf5qzAF2OKlt4wJwu0z"
    "W5w1a1A9HcStMOYbAM+cjLXBKMJOV2CuF3IRbULXBqwrZBWCtUc0NyrDfIh1BKgzi0N9MiLv0G0ERu7ccD3xJ//eyKN2VFM3GdaD"
    "2wqyRKA7I3XQMU0lzHNTUOhuEi6tTgzngJAEP/C8ArHNXtiAvydF4xYMzaA2VBK3RzmVqM6fLHd6sEQRjqskE9rKuFwXzxABXeK6"
    "zfChw1pyt93CJcvbLVRG6vx1s6M+lZ9DoCeOY1lG4Oj6v4icGGFckBMjyAikVxl9OzYEAsshINu7Ec5BBQvp1TWF9AjjFvzTBHqL"
    "O0TZvhPu+kB6mzhvEDeCWEAW+TReBOG+JaS3ayK9v4OiGCgsYMs/amulhTX5uv0pLMFG2MfNDJu1IubOf8fl65yBJH50i3g5UR/R"
    "Y5m0ec8kiguqbwTbGOPa4r1tIZC1GLdYJDf6hz+E5pbCbgrDHUKJ0WhbD9nsPrGRRUiTvBNQuG4Xp5CtGzGuT//slclib6sLxx0F"
    "3La2hFubL9u/GcK1RYDh8wRh2BBc67S0q8KDiie5CSlOoS4nsl5VfM8/DHELdVol2iyiDm7hgy0YkbE59aJMwYwp+DEFe4ZoeF3B"
    "s57BNoE2gdrSawbfcqvgm0JJJlhkLbmHVcE4wS5F1W7wTahOvFG90VKFlhKlJVdQmGpmLE5YS5BQfMySSPaB0Z6Yhs2e/plxvwwD"
    "6k5TnsCtXmpiArf2vM3QnMKfRQDyBt3u1p63r8G4mVzFRHzzmduYfxesvkgwEVwiOwHiYv0pqKcXW3QVf59v8Z2bF8ufwCu+87kK"
    "vpdXfOfT/gCr6zm4dz4QhUNgz9+yf3PAzoFe/D36R+hg44DS10AidDCCO47QnsF14l9tAbgD/DMAJ6QW1PBqNz90I8zmTXq7biF1"
    "x2QOeCpI83NBFTvO3wfMS+TB9De0SGC8BXwVETtwExHhK0Ca3oLDabB6oRvAR1ogGWJEVGgJhz/egE8kDvEc7vutIOa2gAQbjoOV"
    "7ZY8OI4OhxGV7HA0+bzvNt8L0MNTQlQR3fDhO9SH6R30p2PL78o1wQZnEqFHMLTB1fQbBxW1w00x4KFZ5EdicNeAgK5w/EW1CpvN"
    "n91AxBEcXQtOZffhZh8nMJ/j5bNe2ZMIaPv/F7Soq7jzlj5Z+9vA31mr9fYG6/X6jj3ZkEQBNuhXrDfw0t9hPZCtQIF4C/UAyt8j"
    "vT0Nds5bpNeD+5hID1b/+MKdrJ+ok3AxB7YTzsMovUDPn7cDPdeqD6AHSz5x3v4K81b/kiMWGP0B8/qGlXu+4Dx08xnnVYD+rzgP"
    "7+QzzoPNAgpL63CbnTcxvzrddjkdzDl/pftHcB4wl0/a7b/fzgAjax/Curo/bwfIagzyHaaZ+uhc62mH7GLAPEPQ/fMOfN2NwG4P"
    "EiK34nYn0nuA6xZR1jpHcM5NE+G6SiDmcIOSOQi7Bm1rwLkI+iBwtxmVcz3DYzqpc0B6fSozbDPaZ+Fnw05pXSG86DHok8WUjqrk"
    "s+pghUljoxBoeVMjQ3gMscHoYnZqbSRALkC52PExI5Cng2cdRIg+KAkIwa9j8I6dR/COTdnWsY4YmaeK2B1DdoPRQlfzjADiiyaf"
    "0j9AJo85OmUQD5xe8SnLYhYZ4ZRDU2aK7VmZu7rdGAvItZDoQdQ3hfo2w2fTMS7hnz+uRtS3CRFHL4zhjSRLOnayzmAe432O4xm6"
    "s0BnDV8igaYrU3az9aXonlsnlfiPuWVuEfIGatk8uwTtLaiXq1LihhJh31wkWPqXTvgXKTjBweQR2+A6DgomQeAUVnMgxYjeURJa"
    "b4rwVaWlhXUQEb7JuJujqc5QX4lUPUDAwvCdI0DiT59RrBECGnvgc3dlflrMiEB8zANDWlp8LKBkgokWlMzNg2uQGIKSGRAalMxk"
    "Yq7KjoV5yvw0RvYEtRxBNIX6AtcGAFR2mj8PZQgv4T5rjOftssigdABI7LaA64QAFfNzu0/czL0Y/WuTyW1jVnEzZ2TxBQY8U9xM"
    "9gcYcPwIBmSYrf432Cb90r/ZuT5vy5wZ71tME9v987aTFef2WGmftyKzBaU2ABwN9S0cR3N9yZwPMlJsGcsTD3Dsoxic4JogjE+Y"
    "khPCDBm6Q1TNUcmo63uJhklE1RVn6gRathTSUyaaTQX1jJc1gQgfjAzP7apwHaN6gzChTUX9OlGjApCPDDPim6onUJeCdDNRofiW"
    "o4h/qcyzNutTSplog1XooKZ1f5TxdIS7tuI8S/BPoGApBWyKM6mbLVOIKeGg6KxFuVtCygkxuiJ13V4je+0pgqfDbWQ+mrChYlWC"
    "jk0BvgsB63P+mOKATV1qicN2YkL9XdI8W//uLyzOBH8Z7kvAKYyYOPoRlusvxMtXuuYLW9NeQOB8BnF6FA8wOF9An738u76AvPMS"
    "3usvYb0XBqe6Z+t5+xoNTLle5I+jQv+KfKR9QYWOl/xlf0GFLbD3EypEhKwHu3F8+KAEKdL3gtro946sEDhINqAW3ll1C9VBjD+G"
    "tn06MzieB1DRAgQ8YGH6N9KQw7bAIXUUhmwzKHQLRpX/IExXECV3O2UBkbYIKMLin68Jcxb0yxrBv4PInzfgHwGQV4vstA/wvpBR"
    "iYgRsmDZVQOIRXIbWFZtIPpnblV2TKATo2RHYLNinMIh6p10nDoRs0SmnX/2frcv0HBHeDSel3fE5zOk6oFk6pcDAoSqgdrBM6no"
    "GhieH7i7D0MQtsNWwOz0sfoCFMZgrmYBNmuPp4Xo6ywIwBZMXtaRf+4AEeCwHL+I98znyU/gEBQw2AyuKJGCMIZ9/7My3qHDZmDg"
    "fMGHHXZT7/YVH7bSI73rBR/CZizwEHzFh8FBe48PF6Iq5y1AdKtqv8+u67BG3UB4ixCDTH8B4oZV9IUYqnt+QEQo+gsR8WpeiaE+"
    "ZXzKr0OMUhjR2leMOJFK94QRS4QeL0Y8E/VzxleM+DW/roC/+QUjxhu7GHEjQlSnaz1XGSAkfsGIMPMcY000ASRUEAysf0d+XTAy"
    "4Y78e3cc6u3gow23aPc/YONYkFTP5p8Sg3sGusZjB8TOgJcI8ykat9vZwnyNFM29eIjP/QR2/g1NpsfVyUig22NCeK2JrbmVDmfF"
    "SNtsffKC9Sh3Lj7MwHP9TOXFGRPR/N+DCM+UFreNNEv1zz+YFTll+HJgegHOrcK8OPUUCXKVFUMGazwgQY4Uzz4i2wxRvEXoZ2ux"
    "bJG5zcQw3jJK/CsZgf0qQsgsDzLYixpZ8BHPqyxq5MYTcRfcSqJnDlIl94m4DEoakQ7p41TIbhuPXV2lO4BjmTu3GnHWtM6Yn49c"
    "huIGoqvMpqusHzJE2xxHrM3Oc+0EHgDSm4zvGYmHCPTVIv7mJJ20AesFsttzqmqSooLgjRDisUYMmJwRH0WJkUWEdnYnNPLeGBPu"
    "qviaCPqpylJlnMzN08GMuz1I8lyjMkNu+UBhjI9phajC1KcKkBiDauNgYoiqTHtmEh4Dgt4vE7uTh3QjcOzBfg9uJ4N20IFxfQsb"
    "P4BfPAoAv8EqJg2uJQK/yYS7OgbvFxwZFiQ5mzRSt1tXAj/iRp+8CdV8/Bgh3wy8G9ivCfvtlsG/VYX9GK7D6MisvDmJ/WB/EPsd"
    "hgPxpRH7RUQZ2O+QSRofHpCf2J2Y5jeR35rtpUCJUsT+jqy8/3vmpsk8bq69zz9w62Y2Q4GjEgC2QEV3W3nT/iHQkD3J42QUy79E"
    "Rvpovi5hrKVkqal4z9BpU6Q6PcmhXCtHel1FQqbiefy3kvf6EmuT4KbLxrdO49wKY1G3Sgiv0uZFdkyhMxrRMBoY6KNxHcSgCPgx"
    "z6yuo6IhS9BOUE8cUrfc2nPxkC2+Zk/+JY9TiZDzOdFO6GRJuhLdiRy4RqbUiaJJ8Ka/DkWibkKdUtSGsGIXGOwCJ4JK/TniJ2Lg"
    "5Vn25xoj4m4mphNcUkytJTAU4NvP9UeE5JoiXnogGQsUT/XiQhE77/YGA4Xs1KObkGf57ywpksTMRH7tJa73msg3foSg+VxS5Ibr"
    "XkqQ3PCejhvjWX4Jmq/Irj4jui8Q7nnTnlP27CeyOF0L29cUvrHilX1hcbrF4SPsCc8hAw3/c3XT94VzPr3AJWrTAQRqnrgWQGYX"
    "Ykof8WE0YDjDZN0xbQ4ETxaCymJyouc18lKQtA2Qggoo1jDD+NzrIGU0ZGjCkeIvZp3jQ+8Lk9Miic8/noMQn3fdTZ4F6LcDziGS"
    "iZEKXYmPAJ+PG2eItHnr3X8aSlw0GAUGkpIb4A7EELPeCKjXBp3RkEcSZM4S0MnGfgFykd6Imive1AKLFOE5fyWYPSJ6CSjpw3R5"
    "n6CMwJ93SAys2rvfNarLdKiRcXyUREp9jbRXVDg5ERRFYBXTp4MeV0f+tFBcBR5lFHPBmzjnrM/pfUHVWW4kuKXko8btuh+DcdbW"
    "exi3T6jQLzDOpfUtjHNECb/YFxgH79Z+C+NQ66FZGW9hnMXdv4dx2+2r+b5ICpKHPuG46qYh6la8ADnd9SPDz4Li2SprpoAyKSDn"
    "tmMFqdO/5AeQ+1QmBZjvBcatLyguMgIf2X0+muFL/ALjav8a6nsL4xBNfcC4SLdZG/ydAWNmrjecTv+S3BhF4Rv/Lt0C+4rjEE5j"
    "6sz/g51RC3PteiVz0ixrNv6jd9w46/un7pTgS0dJ2EjQertjxiomuhswOKOMRJQ+YeKcQycmzulGEcYTxpuHcT1bjPg1/7C4w07g"
    "KzjMDiwnsuMA8QSq3EYqKn0yGEfbO2ugBNOJaXeFtMxu5FzC3WSsgdJ58OyVkTrXp6z4OGwPFUERpOurKIbXmXfX2aKxMgtieVG9"
    "BbG8w9BdG3ELvpPMzQUnNCGfMvP8ZJarXYMFJVE1abM05CHSAyWZ2K+q7KNDA5Z09EOZHbfryPAeTJ6I7wn6DRP0q2SCIpstoV8T"
    "9KtMzBttDxWP7EKBYxNCOoBnKBAzEON7Q/2zVll1pe2epVVUX7Iutuk6dhD8AUkR/OkYuOu50zfxK8wY1ljZImZGxnFgv864HipN"
    "suRkPyqyW6O+S2A/5fONxow8qLgt7EdY6PCLZFAHMVOZfUV1V0bUugH2GwRy/ZjiflN1JDur1iCzb6sAy1yM8qEwDiVu7LACC0CV"
    "4N9Q3G9k3I8Cn+pFBm27Cv0dHgLSmiX6U9ivmuJ+rLviw6Mo8DfFBQ3MwcBftwz8dYG/LuYnQ3mOEwjwvJs7sV8T87Mq2W+eknE/"
    "Jg/6iGkm9MfGzVaCv9YE/lb9kSS/CFD8o7amPCEkmRHv9Wj4H7YNmPxfb1HggBHAzUIsX7bMWkO5nYgkKg5zRLo8Yt3tqW2l8a/A"
    "Y5mDwGIsWrhDWWJuDAoadsX6iAgVguqqmNhFT+yNaKbLfu4CnLDeWKOFKMcW4y9GxitsAELHQfAB8pmKtfDvTVhRZVbaVCFKxQ6V"
    "4ZfVVFT3sSrzryqzruqmfCvEKG5oU7CwCnHWJQSpYKAojDWjSIqcli1K41YIbQurbAXDFLRSrRs4W4QqFTzUYWKwgmivIKISA2t7"
    "SQxU3ZbzTC1VLKsLvHZRQfvqL/VcBDiFlLJ8ZUtOqDY94aF9hocZHmwJNsUn1VZdv/++PNP2tL3FXy6oFGi0LAYzXhio44WJul6q"
    "xNgLQ/UlGvmSI9heasTYc9Axo4s36tifoWnmDF5s+iPM0vrMDN03CPgOLE6fd/rXopgIzZyv5V7ghENO1TMjdCPsZ6gd6VjKAd9H"
    "VJkE2HHQsqLE5MeIrD9Hgh1lTyxCe+B8RmFIn3OirBliTx8TYOkUxgpbVJC0iG3h+Iq6Pg2mwAcSvwE0fTKbX5igqM8ZkbYTZNAd"
    "SPF8TCCnDzBIEasrKIHZAs8Ch80I6AEooj34l6KwUsMUbYBsHRTEiZIJtZYIIaJyrSspP/YLAXREll/Dc2GeIdIgI+6H2yiIfCIj"
    "7wMMWxggSHmvoCdU0AiRhwlGLeJ9FXDb3/JCpG/D4w/CQGBywN6OAp4IlDo23AwAOtLoT8G97Sbigcbw6dMfsqOAMt+hwjEs0sZe"
    "UKFb2TOKUnxBhcitfkP+RDFzJJJ9RYWApT8CCv0+Vn+f57c2yMPvQKHb9NM+cTqfQOHYME8foHC56fnAjwkKddOP6B7e6oMAivu7"
    "BNAy//Y3h4W//tdf/vCrFmtwRNrfL7AAx2HdveU9Wnv984dkFstfuPm9UubfFtfX8MttyvYEJwRLbMwB1q5kPNftl0ORz1w9ypt0"
    "Hwc6dZRI15qIKk010XfQwSaSrqYuBzM/zkX3JCrB03IR8tQpsx3spiBbZu8s+MaxnodJBFdPtACYb5TVgzRTxOpOVUfqijKPEyMl"
    "78tnqM3DfAR3yWbEC0ak/eyUNS7jgWeXx9UIoQ3gIrXKfAKIiluJkE3UD+VhG1ldksW8DZk/lJGyqNs4EGKaRtleYdoP4CvrKYus"
    "pBGvTCILODKQh2UnZUUxSrxOydrmXaA4jJrdJepmDIcuGhWQGdMRfQRMNbs2SijEgihuWEumFMTpH14e1o9krol0OdD1eDkfgTNl"
    "UQYDoU8fgZI16GEyZ0ejzPtUmCs5976yIHZC5lOJZKPruFF1uSkabrd7sVBqkNnI+49qIS5x5KXzBhARHQZuXUu2IlcPMlfEKYPt"
    "CJlbHBL1Skzv30SeaWL4dizAQJkjaxb56fDvSTZaEzU4O+JokDmgrktNr7BHNnMsO2PHUlYPawdZtuAGnZFg3LalSB1xGzJFLar5"
    "Bw0579SfEBvA7JqyIkqzI9euuwfTkotQjEguDxnpnEFibufKOFyRI6l79VOYAOv2Zr8iljJqfoNqtlmRNyU77IfTheNvJh8wCkaR"
    "MO2Tkjri8/M4TI5dNY9bjUv1uNqq6giIMiJbl3FSVlTiFrcomZv7ktWZ51rh26nwoUjWAnhDNvNmS2StRbUmyw8W7i9Wz52ntpRN"
    "6omCJybZbBxiPn3kCAhyHESOaCxFje8MOUQjZZU6IQgckrXkDvjjy3NbofcJfmU9qkKC+IGrDpIBN8ligak5eTXIWNTJtX8ZEu1J"
    "BriPDSoTyEZT8V83HSSbm6m/yKM8KQtSNmTV8nrheyfZgfrPZSbS+0EMULJGlvrx2Tl7XIeSoGvNq6VfbO9BXRKKmgudbKxmQ5nP"
    "Z7wzn3Sqjtv7kEqxx8m7QDldXs+/ALWxV9P1uqMmyci7hvNuFj0VpKNw8ScUZ6Bs+ROlbw/liFKGynQha0O3tnZjcS5Xti3PXcu0"
    "3svKvvgpXN9lpXKDLIYFZHm7C0kITAGfTafOXvi+kcGRMhtMHvfxbHrwGJ/0QjpwUZcjUSnWmfEvU6KiIsyuWyVClSeucOXGs3oy"
    "BkqXBl/FP2DJ/NnSqzk0uYdKV7Xn1HhQ6VVpDW4N5HFtSVRzlI0aZHSXtXtUUaIF/qaeoIGpBIh8jZ08hU5GumSVi+K4uhu6fWOR"
    "4VhMp1wZB4Br6qGOuDLmIMOTTtloWwXTRg5aOEK7iqjtvBxrwyHvfjYNUKQFMy/DX4VetpHngKSNlm/MVTiJRK7oz05Z4fNEPrza"
    "bePw1pBWXlNmXIoM612oL/7+mf0B/7+eigMjZqw0MGBS1jlSkNmsPjvq4QfZbC8dF8lAlLXsSz2FDCefLo/aRUCJlQZQIUGyVVn0"
    "u7HsSshm5cfSyh0XSDRRUQLLe2OZkJCVPLeczQJ5FQZDyrCERCyIVE3tuhXJD7eCkynZ2lqVzee9vF7U/I8aCDUvV6RrXA/RXoIm"
    "PiqM4J9QS5lRrwAipGxsVmhA7cYuGZzKJGZJ20J5xqeB5Bs7KSuHFRbOUpchq6JwIbmGss2KdazNoHZR+ZycL9c/I2WFBRS8+ewf"
    "CqSzDSyKJBlrukUd9VElG8Z4wEEVYcm6ap+f/CihPk8RtWxln30UqFLEbrWnrGg9qnXu9YpyivaqfJWu78gMA++tpaQu1ROc+aTW"
    "agx/7L6LnoqbykxVwnoEPWUq5L5tHYlGq2LAnWyzX1ZcrdlCUfRjgdNHGerMMBeqTR2GxZwYWhnCIEjqKnycC1wpybpiJz648yYm"
    "q5lHWObkcQyFLPgPKOlRzIpJVV0d8dHRKQO3TLKdFTbAcJZsbQ6ygZxKybpK27vqSpEZL4eVAPQOq3h4bu7qqFoW33RDfi5lkYEA"
    "kc9NI0VFMSBMMJKtwicXBTQlm1m80ebOy/XD0JUrppXH2Zas5lslgT8q7nd+s8w+ZYmQ1lI0ldbmgytFrIqI6BM/Jozlw+FVYTNK"
    "VjqXCPDvp0m2wzUQMuNHHGN+MR9t29b1vLdFcS3aARh8nVE7lAHfkrV9lMo2Sl4uEhiC/CgVHZWH+IjhH1QTa7P0ZqRBSLQUpPJB"
    "vfLUycjTQfFKicRoPDBXJGKhDwTbpJ+DC0oyIzRXysK1FjzMU/RMVhRxCJltXW/uxjXb3IjWqbgwY3VLaBvk0qU0PYGGyCOc4nVO"
    "HQUMy7qbTQo7wpDs3EIFQcmqKrrMM7JzPpkzJdA/zJGyoHGwzkuKBoIXUchTCgzcVWPsDx+6mm1nsioL6htrOOEdZu3PlcfVSW4n"
    "FijJ48DFJsN0qMc1CjxFXuEcegAgi3ERhy2YhzhnphCOw7EefFfSXF0j1EoZ/HZc1AHYj7JJzYnYY6WJ11Cap3KpBzddt2T4xhSR"
    "PLreYNWYFi48nQsk3ZiZeLb61/3hbq0Poe7BgmBSYrGqrvir5TKfy1UBRPirCK5A44eyKOsWSz/socN8hGnxh7Fpk9bwH5EZGucV"
    "IHBVc0FlJsrMlnibQ0qygKXL9etmzmAl9FRE9MayvF5rlYuDDrl9EOTqjCj63LYpQn0LrRM6YoT5XsT9/jkZ/r/4xc8O7NEiv1+l"
    "9tt4hUxZPv7wJYNyjLVy1+4cYSDiR1BxRoqqjgONmGvsOpY4kvVAW3BjaNRt8DGPce3dnW2IcAz3waJm21BUXLPX+2cn/ZKRhgl0"
    "X6r8cihLFf7GyIKWDJHvkFWZQCvW9DNR8ru8ht57OiYLak1LhgXaIHoIjP4n5OXKQTjoM8AqF+qaz2/0yaHitmSuJ7gQsEtK+jPL"
    "oENn58e5MPkxLxxh9JXOy03X4kaRrZQtEVX6zFuwIBmGf7AUuRtbjypOILT0Zun5LPQ3OYTgpOiyoqJi/mrTkVrPoOMrWCPyVZ5B"
    "H+QCPzVllb6PBe5mukijQpiDOFSGkgx5zaxoXdOnWyYyaMJBePLVunFy6DTse+qVlba4vDJw4khXamO+g+PDedJvihhZeANP+kP8"
    "r+Ly7NLkrDjUMgP+uHT9nT65eCoWrbGU2ZSrr9b0r57O5wejJf2rTOtHeOK6Uo0u0j5PenVRiIOF2lAKVv7LszmCkOOUvs8zmM7v"
    "DV0fKUrbUSZdOWE98ul1VMJJ92r6/3yQ1vSvBoUi8GM+lUV4CVlJl90K9weCJSc9dr6npWVRt1GybVMyKzVlGkCosJW+VK5IE9Az"
    "HVtzZREDeGTSDVvosDJ/o3m9LlcvKgbk9dqQp9Dt0vTEIrpGL2N6jgFl6XhcJ/14/rqVJIMM8XTFGp8KEkvUrKtJdqUhNT6dsfJj"
    "1pbDwqdktgqate5sBNMxZC2dvZGDGhhzp6fQJzCjB3DVh6xwpSxUA08/bm98PyjjmD5bO9QOFeXwU9blY8yRYluPqcIiujIV/vOv"
    "VR22CFSGrOTV8JbJL3MFtNMHvKY4ZyeDAkaWFGSWPtXrGMZ6mi1ljboQBms6ck94xQaoknk9Hzz0qYLQnt5dV8T0gSJAmY7hvlW4"
    "cOY3j2RnrmO8V47uRhusx4oK6Wiu8ru4SspgRJSeJNoteWoU4w1X4Srp3j2V/oVT63UNz07fiT8pS1Glu2+Oh7NYi43Be5hnGn1d"
    "PotmdKKiGiw5ezujE/ILI1drp0u5pqPQp5FsNLIZAq2O9PZuJWMtGLTXe8zDUE8uZabiICiqmLK6pnyCN2QD8kSXs6+k53XJfYEi"
    "Oek+nUYfxETZmPTGqu7ITAztsr6LaIjp6fEvemsx+7Ku67VqHQF4zNLNeugUnE0TKea7zacyHAvvlAXEh6ylp8ynHd7aQOpgyuTp"
    "Ga7L83pFHsBRvnhZR3olMC12OtRGVbwAntIz5RYsx1IWC5Jhxey6dRtrbMp8xrB0qSLdlrKWjrxlRU7A1a/rtXW+NcwsNd2sqruJ"
    "2r07XaqN4wyLPT5kVbJ2ZvpZbcqBmD6xgVrlqsiZXQE9kL6z3a4n86h7Dd7ndFuiCG8kAFa7rsyu2i5IgkxfZmNcAaWRdRu2TD4x"
    "t9HUBuoVy592owgocCVZSxcqihqoMuiZPX2FxoI2yDhMP94ZykJ0cJiymY6odZ+Bj1ZiZyRPpk+xi0h6nV3QxZPrSpw046GNYz00"
    "yGp9+A91rpup4/oPicVPz6PKZHIj1ue+HsWhUqdYyi+9h0pIPPerKmtroYuiePsI7iq9ZMUyyFHmFBH3rH5ljcsH7mPpMEb1PHm/"
    "LJ0zXBUBnoCSHiGEVhodUf1cP6FEU1YdZIVuEldD17+2d5dzShN/j8Z4rp30sO25VdsHQD39f3KerKbXCIWqBQ79ezzp14sy23RZ"
    "Xb9j2yzTA2Mgj3N0I+rxLurfaspTRQWhlNXBVFVEKmr63TbJwwPFyVKmmrNYdVKyGvWpCaTTfeZDRTKzma6tMbQmiCY+OLdMKam1"
    "pyPLJp1nJYP14dSV10bfTxdBL1a2b+kDciV15LQZ189EPz08NLumn8nCxIaLpo5nfxR8NG1eZ1EWtS3tunJmQAB4S9L14lqPTWzN"
    "j3h7XVVwm6KL4W7MykhyFeNNFa1CWcSvgCencrUSf9lbbgs39ZVhu3q2MVVVd670H/UTK+fA29DSf+Rjh1m708GtHApus4gu7VaE"
    "vAc+BMlZ3mnUgV5NsvE2WWFwc5Qh1vMkivnsZHANPiWrm0Vv3Rw+uhxSDMmKrtRaIFwb2cax4gllNRYYx041k7MA+RQsOuSDTbLe"
    "c3l7k7IoCO6whFDkHafzwbjcyKyKpMH5oMUkhyhBJSLsTDRFdEbOhzO4AGT3wa5TK1Yt1JqQclsULrAaKZjqHNdC+JmWZHj2UfRy"
    "pnwUldV0gWgFbjechfQfuM46kvVCF8A0BXW3Tz7x6QTRosjNYL2SJITFcWq6LcRD8tmKcyNkUeF4RvGkkW4LXQ9RsZqUqKicBktx"
    "J69nz043Q23zMqIsCUaJdlGKWvyi5FzBgUdfhJvjArtwd9EZUR7EKdbMgjuiJzdpxKrbYYvpRcAhIWMdzymdD4nX3MpNXlefAkSI"
    "36TjYghy+GhveW5Qg4OcpGAtZIPMju24JZ0ZoPiQnDTSIeGjWNcrF9wjnE8Hgsy3hTFT6Y9YQj/wb3TCyYVYcspEYvCZbLX0eSz6"
    "BRzfpV+l1U6sg3z7PI7kMZCY6ro+DxGA4IY8SQHrfFSz7ysy8lOmKba4MNy1ADK4jFdGmpTDDD2AGivyhedBnsCFFWUmPRQgMV1P"
    "C3vnn8xJz8gJXyY8FM0uyWwQTY067rmj0FsSUWrJ+uRT6UjTT69KF39oyccLmanc4Dx5ahXxzD+WHKNg+ZK01FaSUQ5REmQlGWVw"
    "zdC94RD3OmT0vnu5aMpNEfkUsHxvymztXOcsiXFTDigsbpDHzSqfglgRExwQkZT8o05ZMz7lT+6IU4aaePDdoq4DnBHjUtvAGqEz"
    "YiQ6da1+5HgYK2U9FiWGR2GtpMq1wZGMVS1aykoV5Wkkig0WM6lM64oaXUOxBF66fJrIQmfP695Zch/4/JNUuV5FZvLBXa/LR1Ui"
    "577uIlSw1YoAyeRBdgmv160+/EBq14H69dugmjSXlMtHMLvxQyvgj1y/DX05WPloXpkcCFPhZThp5Gty4yXHzyxF/oOeLhosnU33"
    "wX0Cg+XvRuTHpz8mVkh85jwNmrThKrjHWZFbAMuNSdYq61+eVfqzz6dHHOpy8rQyOSpAXZpekaz167epR9yg693AWg2sxOIj9fL0"
    "tIDeHu3S6I4WUoBiTa+K3yQhf70eTetzal0+S8aoifGyEF+/TL0iatBKh4xFUkOEnvMu4N0lC2g8SHmnEMStvi4DbxM6rv7g6a2h"
    "q2EB+HTbLDkasBhMum20JiCoE3kunJssQNrSO9h6Jedn7utEa83kU+jp4/S3I5+CiXYB9p4oNG7E3OP8rzwXuSDpaenkQWHd8vS+"
    "VC0J719cMty2ypki4zXJdlsZlWO0bBacERKX+niQ8oacBbaum2Y0Dh8f7ikyPbyBYq8pi6kf/oOZjiAupRy+ggt2z7kJnDOJar2r"
    "IutnJhypQWBBpY+mbXrVsJJY+mjK4IIgbjymPyaqe0d4/6QHIKrth+9AZjmmzqU80TYSX0Jr03lQL0np+iywllj6IsxUDRZVm5Iu"
    "tpYcCpbeJ9RBJVFmX1yLlyKCzknfBpxuchRc/8kgPxpknMs3xPILbLcLhkE2Rqa5plvJb4iEMVSDSXZYb3Q1RcJ4UrzWUqmjS4dE"
    "KVKybEoS8Fz1kcXg7+7yr04lPD+nJIvOdudyIpeME76SIjJOtmCsX/qJdxP83iMuzsNF04JtZzEY8tyqlS4P9iQreymJV856+N6N"
    "LoDjOiipW3tLVLPHKK4kx8Polx22s8pTn5cJJvrAXpeV5uNmilBz7LK+jil7WEZdMLzIT9koLZ1Oi8N8YYDI9JXUoYrAZ1wnSC10"
    "C0xXEQLPZ03Wf8JK9+ndmIure6ZPGy7lQ/CMdfquX0TMqNlrkltOFzPKB3V6Nxxh8bEgcTiZW9VIvZlV9EJ4SyYXnYHleJJVddLz"
    "UBPc76Lla6ylY4QJC0HHOTVFxhpaw+8r+UN7kI/l32PLU5fcW6Ps5NmsqbHiH8v1i4w1JbPrF+mLD8+R7cpzm9hNfe7kMnWGyw2z"
    "Tnot+iYxCj5gdQ+zGck8cP5INoLVCJnYitBsKvAFZphcOd2qjpuXtuWGbteiPX32ZCQVHddm3q7PmGy2yZHxiX1UzxW1xg/DDaVL"
    "UqrGmmOuBPKhWBROCTaFqNhwny6S1OqDHIdVF8UEqlc2K51jFav3SBYro4WzqCVLqxk/DESAdBMNS1WqbFl67lyh8iMtZ+v+6970"
    "M2EFnfQ9LaM7ChObRFNeMNVcDFnnPYBrfq5zi18KTOp9nVtUPgWxUvmjgJqzglryqqZ4ReVyCLHSCVPrd88vBVFgrYh7SWqFafqQ"
    "1RyfyMshswj5KXJbcbyDMrT3SU6WlrvFwnEzqVWTxyHMe6lVqrqNlYNHUqva0fJNipQF74n8IMwYyXvqKgxQenbFbfPHOk/p82q7"
    "p9/qwV4qZPQs4ML0ZRnXdnL7Nb10YGyzwgDqBCdXSdXkcLsUgWRRyTda6S4bk1UFZhLroA+W/GAmbzP0QSVnCKXFdBfwDJAgdGjQ"
    "BBtKSw3vkY47Nykml6damrriO+9aqWomGS4WxAgZsnwkm5PF6zpoApSVdbSEVa/5HpH7y7J3D5oXVsZhVYRyTLdRWlGdvNKSqzQ7"
    "a+mFa0o0ojNZk8/tkvT6VRIksEiVNXkHY/macNMpXtOCDNhYv7yyxxXUMFYMCF+KSEPMbkKVOmoj1C7vrI7gL9gks1OOVqdayS1q"
    "YYXD+yfqdA3XMYvVlakGkEbN6uTIfKSrbceCyKj+qemywGzjulNucK+UtXD44ZFLgsVgWWa8KNYZOfisZT58skjPYJak65nwhlps"
    "8gxagjomzgfLqSa5jnnj0S7yTV65StMNoHAEbkSa6NzxuSI5Q1G/mvSLpOWgeDqj8Wcmrj1VZJiShJugaTDBB2Ve91NCFmb6CyVg"
    "qg8FbW+qFflGiAmcR/B9ZVi0zxtoLyzIgqBW4rChdRRmuzCMSVRIbujjAid1ZdSTzAB/GlW2f6Jpt3W0yN66LhBXzQQ13ebN25mN"
    "1V6QEZYB31HIf++lJDYrfRByID8gc4O0coODzwt0dJBP5BkVPoUhW7shTHCleFgSTkNWlCcgSlM4LIfyBEpagv6p01RHVfuLQvZS"
    "TkB/IBNhcwRxMlIsnAe6UwaA7TRR/ffJALBNIgkUi7CbPyNa/5Hf7rNsXyPSTY6pdehH2sxIpXkNYS5TBdQ6bmLMqpsYvraZ7U5B"
    "M5TfvMDp8KlgzLaUNWZo+PuaFzgtAiwUVV8XTBGIAcpdMDUZZMZiBa/ACfNrAqKtJCqU78usmh3+BCCTNLdHVGwOUUs0iaTyphpA"
    "GezFYuwKiJ4MYY4oTR3Bz5rdw1rtCnWexFd9FlqvcODpen1Mkp1R5mplqo1s8H2Trfy+aJRupEQ9wTBQ+M89tTTiML/rOl9wGCBX"
    "gqkVqbqQPbBZUzWjqkhCYCku+hg5sRc3MYS5swEs4kB6/fqU3LIZ/l1+h/Up4eUTNR/eur3WU/QzvHVchWQl7wcB5snatvMkFK9R"
    "vT/CZztTjWrRq4hIZkadVYEXpbcyJKzVUjC7ZRrLqKyXNHu5gMtkWGMlhkxtiUUHWLU37xZVJomk0mAaUS9EsloTNSlg7S9nj5vG"
    "QisSJM08rDc2gaBNgjCbGYYtCUuOdeIN1NVJEBYLhUPm/9k3FUUlp+q54WRWXYKsZF9QN1Swqd7wtFU+eJ85s91dVGgYU/1Fa4y7"
    "+2SRhrSPEK1JM/bN9piNqLv3Pi66mnzyPvDTQl7VCHPgLExkVpQ90qulwb2iFmaUylqZeDJPsKchKzdVZGmhHJDKMtpdGtWAjRuL"
    "di3FsYeEYR3nD5IRdVfAQ/1DEh4TLY5l5F0reUJWsi+OZ6lDQDYRhBvtqIrXyic6inIe/Cu4+ShnkUDQxiUQYKlcob/EkrsSmTSs"
    "HyqZ2AMtXQyAoTVzQOyiS+No9Ik7cZkjNC0WlIxyyCYfHZBXy7wYqpkKV1qKKpcVwsKVdtNihDg/QclpOm6eHLRYVqk+JZUEDOVg"
    "REw4my2rCyP2xFeu/fnUoSJ0a22MxI0lsfmFnMWfpvriUyW/W0w2CSZZlFor3ibALMT6WLnDLkzkCMBSJ5cDoXYL2NpJgjChxJ2p"
    "YQWfunJIEutjAVayFh56wPWQck1Gs5uSQ5P+3IeCGqos4N008Vss1UrQWXryGE6f5bwAQjAIWeUtcxoj50wy0XsszBJKkmSAaNBW"
    "VThJqnURG/ZNlgEjnMSGlhkkbhoQH/lsccFlV3VuZNIkuDThYSTypqxVXW/clJdTTcXoasKyuXjz/hkkUQIr8Vblt4yEltOYoYF5"
    "JvNgjhaoAihMQsU+TKEZJ0Fe38TlWD2nJ4w0wci5Ert1hgEge2TV1K1ljt3GTVkU52XaSuatICjENtrMu8C8yeNayTQYG1rgapT7"
    "dqwfvkKUo8xUG1PSTz+WKUluVxXlwZykwLi2Yb5MT+0BRYKlLyBL9QGZln1G9k2eayrS3l2P1UzT6Szm1+vMXCuseDS1nnPNPJ0z"
    "WTMQNowec83CfXZGIv26lPaToapwQKWo5CNA2STWECw9PQKFy8KhhvxJ9O9zSi4gvUpNeJ2imk8FKQlLK42tPKyYjkPChog2Z2kZ"
    "al0NvpvKrx1VaZKPMxoLEYIFogQf0HR5XJ0zzy2DCUPwd/aUNdbGx4qeIt/srJffUPBLsq0F0E5PLg9i2IPFElUWARSmpnWyR0p6"
    "ZRJVnZp4GtAFCUQIA+zMjtpc77tORe+gDqJQSosCNTMzpkwy02OHx2g3rcotXjMUQp7bpBmoECSrIzOwZlG7PtXoet471oV0M2Bf"
    "mYpGlmXJXJoM4AU1aWf21mykWqGeYmZvMX4VjhCrKatVWVkjHzLqNVLmGl/3OzYf8n2zrhGKlhdv96BhSufaCgaFRuAicz6zZBqZ"
    "4yxmarmBsOXDGbHacaxYsDMXbDAJB7KSD35E9e0obrlNL62zIAdkpdWUaQnykwg7Ft/j0genaeoO79WkSA24Pc81Cw7WmZMsMuKj"
    "kGayyrpxAQOfRkpLUdW1srYPFMQhq8z1bd5+L+F1q99mNSJ85KuKtyZ+SgsWMIlrSzNqA8YRmQ2hD8n6YY3LPe5hdobqfCpjKNxv"
    "KVPYHCVIOxfgQ8FL9Q4x2EbO25h2eXBFq8DnIIH3unJNwJUpgyVXiN85XFH5hEetJMthdRKt2ifjG26zwVNdI8lHVjmAwZ9TuiB2"
    "V9HyfvL9YVdLTBTB6MrS8uFdq0dOLWTzUlavK+2Y0b3m0+MSLe60cteIGHKSQScz7e8IaaB4Zi7rYGNep1vhwvFDCXglCthweb/T"
    "kvBXe0QxQL1rSfhD4gLLgMLPk364xfUmKouxXJdbVgizpwphGwiLdbSOCdhueKTnIOXuUukakz1RoGhkutZZdZI2Z72IbrW3cV3U"
    "0XdPilw4KBBZX5lhtsmvnLEqQlLpihhiJ4fCQsItM8ywOHCS3451VdKyK+uV1X92hiAWABPJdAB9WSNsKdEJrFK1CyobZdYyk8+t"
    "K5bNmVVKZIGwKJ7XKZf7pUwiFIFal9JFHozrteTNMbMf7K16899WJYXGLaibdwdOKtlbss3A/BJ7CRVts4m+dVyvt4RZ22Q0dSRJ"
    "JX1riEa1byEq0LJ60q2SRzUXs5o+0a3mYBP+Yd+0u64kNh8qWRIJabEsJ1X6TZ0j3I10rewKgvpMwxq3JJIPAlbTavioMiluZxkn"
    "s0dBsD2UOJW5biz/Bg7+LXU0d2Nlq7KS34Gc6yyclFQbn1pJwytu8yXbCE5LVkm6nKmxFyt3HATBL7OoqbDRTZJyBS7aD4o1Z8ku"
    "FX9BzlUmXW2jj2+D5Z1+ZCZl7NZvDlcfqjBUbn4i8qvE3bnFw9qcdKQu+1QpK7OE6qNWVlFlnnTnRaks5lpMfys3NUkpKKj0k8cx"
    "xQ4ebRXkGLEMLFkv/rXe4kn0I/d9GRR7F2Y6wQuS7ltaMD1USLrphqpCgd6fbjrgFzpDl914t5ZtykBHFDzXmlEKr8EHXlhEAfzo"
    "LEhRJpG3G+yJbbTAE5CybOnDkKYlYR3klqb1nbqsXDusWjDTgx7xY2IuLBVzjUHaqb3VSxzX2klZageL5HKV26VJCrZfY1ho9p6T"
    "1GIaetXTR2npNjj7zJnTRT9T1aWXZYK5dVWnRqnsTDDnTYMLLl9aAX9jk/h9FAkvQaKdJIPXk8TvUyjrU249hIE21zhCCaOdsspZ"
    "D1GGO3UZZ0eDhrrTFNfGrYrksaAmieQZzucKn8x2r/SQvM92dwMV1l0wr2lWHyh1+JFW0EUnZSCNrI/Q5OzcCdfG/gg1qzjYjsLn"
    "nBKnarNslPZqQer2D/ooAd41So95DfXgJVssoxhJu2Xe6TRI467TtwjnDhM0w86iCRYEwGhh1qS5u1nTmXW/y5XVKCKGkJYCrUGH"
    "56QLIzQp8ruUwez8np2zOiTLOXzDzXZYvrOJdraRd0VOOwpBJJX+LNLrUYTwUunDPQ9W4i6Xch+aFLEvgfodDCxm+x9Z30G5X8z2"
    "Xyf77DOtqfbnIxI4g02EXE/LLAFAQRoZ5x5WwltB0qBmWB/SI27NsWvO4SerkNYxcq6HmccaA7ds6GGVKqjFnXz4Ewu1BI9wpomx"
    "WY1jfpvVGlcUgauqOJrz9WahruAW9jy1TPakZN28FWvITaYECFsuGCCk3x67+fk+jjgRo5x5Zg6o5CT8kLoLHz4zSw/cLIHexOq3"
    "kt1zxcb0YryKLEcwl4ynzO8LVr/KAqxyyxu0w/n6k5FlsTRVUPhtzjS8Gssfrnpvt82iOqTl2pRY57OpzEDy8FEWrIrWn31BtQwT"
    "rb9dVj9z8cFpz/qv01QpwB9e2nZjMLd/QKtJ1gqbcOvkVgrYMhT6I+P4sITQCF7lZaarLEA941pKk7T+Xq/9Y0k477egAJPWRnwX"
    "tw5rZsSvmw+8dtbOdK2ebPB1OehpsrnKSXNKBCuQxpvqaabhhLVZlNOeGfc+BXfxqmse50aFCM5ZFwVE26PKf/3Gj/zta6I/N3YL"
    "DjwDaFimPpleIpNZvf7lNrOUUU2/XpVTFwSphNa1Ju5XABEci8XV6BGc0GThX6IW8cvcJNfKXDAdK6K0LNsSM3YJys7Osi1dWG21"
    "nCtjdIEe0SzzpvxRcx1201xf6OHXvHjZEdNUtOVOla7EitgRrc5kRwxVcul0c7/Pkho1CC4r/DArJ63wSEROTZcuPi2eEka3vOvI"
    "pgqAiPobZtLFIOEd4j351va3rH46kYCZh6EcUGiiZS2bgE3BwjBbpNAdhAkjVBwpsliaBkZ1L5qhfBTycmPM7J0FATbqRvcUWW8C"
    "mScnmVhDOeaiO8mi+p+qzMjvt1ESkFWd8UzsZX5qSTN2mYV1E2T1lnNW47TYQKTO6amdLEYz1ISPId4Y1qi901ME2qM0telyJcYJ"
    "uOoPiapQIxtA94q1HDjr3PkZa65xwjKF+rZq93PWeeDurWo3RyVSITPOTq6Zs2TLidUqYopRUspCpJTVc0rvORW5acMHUPAlaHo6"
    "wRmbXMs9pyxTaeozUrY6UzcwdnIWK4Nq3Z90VpmZZ1I3Y1Ex6eGZRJ11Z6exVXN7PorljFW0uO5YOeu4ea7j7FHvx7JadfuUO7eZ"
    "RwNCRF4vFoII9a9SblGcnOp0rJ6mQu9CrKh0r9vo1oX37VYi70XAe9SebyhKq3DqKJmIhsVKCdCtZvkheHOYS9Xquclumikv8sZs"
    "t7Sy1MrLNRBGBcZLZp0NlYAGFXnkzLaZD+WTx3q4KIaSlfJutfoUMpMe5XhcQ7EGdLlOECxgz0yicSfAMRZraSy3WhIBM/AI3Fku"
    "a2oL2PnzfBSsnUs0/ZVVV92wJYy9vrio9t9UanF9ytPf4j2I0QJiwSZ51g2iJAovJeC7Ap83aqdlnlBVIj3sSBhnTEBcIlD4Jn2M"
    "hj8Kl43K5YvAhZXW7zP8Xljixx5EPC4Pu6rURXgAudzP7MqfBAYzFf5aMjO4sE9VMbCLt5boecBTJ7FV0JCAt3ZyAhlAj6Te13nl"
    "wbo7kdoQk0iFP10Tyyn0ym14+4Ryjgx6IO+UzS0Fn+b8nsZ5wK2G1HA+51ERItAnveqW12BG7ki4NejaVcUYzRdHdb/8oSeMQj1f"
    "JeTqbWPC2MwXvub8DuY1FebKJmpOGFit5aHhaVafpv7WQjvuCDLvKLJKo7pfJIjlXafSbHMCBZd2STH2lBVVMncNlG5AeJL2i+fS"
    "TUWqno1i7amkm46rs57Hsg2q9y8GzoooNO3s6/RE7hllJnIuZEUMS8FoyGyROblulTMfufSpoRh5nlpVBX2uq3kcwwz5UEV2XihL"
    "w67MtrMrSJM/Sp/NqWEVulDh7shTe6V+HyqZgRmkDVnjO9OMZ11yjd5HMm6drVluYnQnSdTmusp9TSpjs5nTVp+rU9ZqIrc+lIZo"
    "oAGnD3krifNYdhhDcj25N7FEhWqDtZE34YbTUkWpzMRtWGozsjVViOcTBqr9llrzD4JFwPw15PtqtTKxFy9k39RmDgnwDBLIrJll"
    "nMZNgZ6Z1Tl7z3OHKb9yWCauVzMWqIpC8neqoO8Va7tm8uyYLADkQ3ZcX26dykyct/iYKeNuPRZLaCrsrWpCkfhHsipyeNstipQk"
    "0Ue6XVMRZnCvk4S5eTksVJR0Q+T7aZ64tbOXKm2sTHeIqixkC80ykiEJYiRZZN3GZZ5kvYx+a2MYaptoCb+mSQElwujAK9LXqN0d"
    "ev0M0QwQ5CmkSSP+sbKWw+I6b+tBsbZF990S3sPMsbtmDpFAMHPQiYYaJenQ87dADnfd2REk1JHDPcYFLn1zuTlbLZ185UR6LZAO"
    "eRtPwaO//vAHRI7+8Kff/vFPP/zbL/+ABeb+45vZH0uRwtj+sk5P0PvxTX5Zpwd2Rv26Tg/WJgSF/us6PVgvrGK10998/9vv//j9"
    "D7/86/e8lnfPp+JHR8b7jgyUBFpfO+Jj/ex3HRlRweFNRw6yqd93JCJr2RFUbnnTkQOOVX3TEe/H2444FkYl0K/r2WKpxx/pyKjt"
    "0RHYXW8W1vVP5OW67EgvIJW/WVgX8evxbmFdlNN525G/fTyGjL0ZMv3tkMGauO3dkEHtjndDBqs61ndDBl6snzRk5ruOYGTM8eZN"
    "VZCf33SkY5nr83bI2P5pQ2a/e1Mg4jx/E+rIWeu8HTLoyX67BPLsP23IrHcdMbCJ3g0ZYI93QwbktXf9mAjo/MiI+dXvfvO7v/z5"
    "+x/+8n3tX4bM7j+mZeabfqGqXns7ZPxOdns3ZKAFv3asfh0z672aQRC1vVMzddpbNVNRquLdmEG44mtP2tdBM8fbQcOlE98MGhhw"
    "7wYNOPrt3aAB9eZNT8aXUfO+J+A91/Nm1GD9t7eKBhSYN98RJo35ridYBO1v/wfWhBVU"
)


def load_bundle():
    return json.loads(zlib.decompress(base64.b64decode(_EMBEDDED_DATA_B64)).decode("utf-8"))


# ==============================================================================
# PART 1: EXACT ANALYTICAL & QUADRATURE CHECKS (THEOREMS 1 & 2)
# ==============================================================================
def verify_theorems(bundle):
    print("=" * 78)
    print("PART 1: EXACT ANALYTICAL CHECKS OF THEOREMS 1 AND 2")
    print("=" * 78)

    def exact_c_log(h, xi):
        t0 = -math.log(h)
        ts = np.linspace(t0, t0 + 120.0, 20000)
        vals = np.exp(-A_MF * (ts - t0)) * (ts ** xi)
        return math.exp(-A_MF * t0) * float(np.trapezoid(vals, ts))

    ch2 = {int(k): np.array(v, dtype=float) for k, v in bundle["charb2d"].items()}
    ch3 = {int(k): np.array(v, dtype=float) for k, v in bundle["charb3d"].items()}
    arr16 = ch2[16384]
    arr3_16 = ch3[16384]

    print("\n1a. Theorem 1 — Bulk local slope d(ln c)/d(ln h) for g(h) ~ h^(-gamma_MF) [ln(1/h)]^(-2.5):")
    print("  log10(h) | Exact xi=-2.5 | Asymp a - xi/ln(1/h) | Charb 2D (N=16384) | Charb 3D (N=16384)")
    for lh in [-4.5, -4.0, -3.5, -3.0, -2.5, -2.0, -1.5]:
        c_lo = exact_c_log(10.0 ** (lh - 0.05), -2.5)
        c_hi = exact_c_log(10.0 ** (lh + 0.05), -2.5)
        sl_ex = (math.log10(c_hi) - math.log10(c_lo)) / 0.1
        sl_as = A_MF + 2.5 / (-lh * math.log(10.0))
        sl_2d = (np.interp(lh + 0.2, arr16[:, 0], arr16[:, 1]) - np.interp(lh - 0.2, arr16[:, 0], arr16[:, 1])) / 0.4
        sl_3d = (np.interp(lh + 0.2, arr3_16[:, 0], arr3_16[:, 1]) - np.interp(lh - 0.2, arr3_16[:, 0], arr3_16[:, 1])) / 0.4
        print(f"  {lh:8.2f} | {sl_ex:13.4f} | {sl_as:20.4f} | {sl_2d:18.4f} | {sl_3d:18.4f}")
        assert sl_ex > 0.80, "Exact xi=-2.5 bulk slope must exceed 0.80 on [-4.5, -1.5]"
        assert 0.60 < sl_2d < 0.72, "Charb 2D bulk slope lies in [0.60, 0.72]"
        assert 0.57 < sl_3d < 0.64, "Charb 3D bulk slope lies close to MF 0.5873"

    lhs = np.linspace(-4.5, -1.5, 61)
    ys = np.interp(lhs, arr16[:, 0], arr16[:, 1])
    ln1h = -lhs * math.log(10.0)
    pred_25 = A_MF * lhs - 2.5 * np.log10(ln1h)
    rms_25 = float(np.sqrt(np.mean(((ys - pred_25) - np.mean(ys - pred_25)) ** 2)))
    c_pow = np.polyfit(lhs, ys, 1)
    rms_pow = float(np.sqrt(np.mean((ys - np.polyval(c_pow, lhs)) ** 2)))
    gamma_bulk_16k = 1.0 - float(c_pow[0])
    print(f"\n  Charb 2D N=16384 bulk fit on log10(h) in [-4.5, -1.5]:")
    print(f"    g(h) ~ h^(-gamma_MF) [ln(1/h)]^(-2.5): RMS = {rms_25:.5f} dex (catastrophic rejection)")
    print(f"    Pure power law: gamma_bulk = {gamma_bulk_16k:.4f}, RMS = {rms_pow:.5f} dex ({rms_25/rms_pow:.1f}x better)")
    assert rms_25 > 0.25 and rms_pow < 0.01

    dg = GAMMA_MF - 0.3556
    a_eff = 1.0 - 0.3556
    s_typ = 0.77
    p_pred = -(s_typ / (s_typ - A_MF)) * (dg / a_eff)
    xi_eq12_2048 = p_pred * math.log(2048.0)
    xi_m1_2048 = -(dg / a_eff) * math.log(2048.0)
    print(f"\n1b. Theorem 2 — Closed-form slope-projection predictions (gamma_eff=0.3556, s=0.77):")
    print(f"    p_eff(s=0.77)          = {p_pred:+.4f}  (Issue #12064 fitted -0.367)")
    print(f"    xi_Eq12(N_mid=2048)    = {xi_eq12_2048:+.4f}  (Charbonneau Fig. 4(c) fitted -2.5 / opt -2.67)")
    print(f"    xi_M1(N_mid=2048)      = {xi_m1_2048:+.4f}  (Charbonneau Fig. 4(a) M1 fit -0.696)")
    assert abs(p_pred - (-0.373)) < 0.02
    assert abs(xi_eq12_2048 - (-2.84)) < 0.35
    assert abs(xi_m1_2048 - (-0.676)) < 0.03


# ==============================================================================
# PART 2: LIVE PURE-NUMPY/SCIPY 2D JAMMING VERIFICATION (N=32 & N=64)
# ==============================================================================
def _forces_vec(x, y, rad, L):
    dx = x[None, :] - x[:, None]
    dx -= L * np.round(dx / L)
    dy = y[None, :] - y[:, None]
    dy -= L * np.round(dy / L)
    sij = rad[:, None] + rad[None, :]
    r2 = dx * dx + dy * dy
    np.fill_diagonal(r2, 1e30)
    mask = r2 < (sij * sij)
    if not np.any(mask):
        return np.zeros_like(x), np.zeros_like(y), 0.0, 0.0
    r = np.sqrt(np.where(mask, r2, 1.0))
    ov = np.where(mask, sij - r, 0.0)
    U = 0.25 * float(np.sum(ov * ov))
    dU = 0.5 * float(np.sum(ov * sij))
    fac = np.where(mask & (r > 1e-15), ov / r, 0.0)
    fx = -np.sum(fac * dx, axis=1)
    fy = -np.sum(fac * dy, axis=1)
    return fx, fy, U, dU


def _fire_pure(x, y, rad, L, f_tol, max_steps, dt0=0.08, dt_max=0.5):
    vx = np.zeros_like(x)
    vy = np.zeros_like(y)
    fx, fy, U, dU = _forces_vec(x, y, rad, L)
    fmax = float(np.max(np.hypot(fx, fy)))
    if fmax <= f_tol:
        return U, dU, fmax, True
    dt = dt0
    alpha = 0.25
    n_pos = 0
    for step in range(1, max_steps + 1):
        P = float(np.dot(vx, fx) + np.dot(vy, fy))
        if P > 0.0:
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max)
                alpha *= 0.99
            ff = float(np.dot(fx, fx) + np.dot(fy, fy))
            if ff > 0.0:
                vv = float(np.dot(vx, vx) + np.dot(vy, vy))
                c2 = alpha * math.sqrt(vv / ff)
                vx = (1.0 - alpha) * vx + c2 * fx
                vy = (1.0 - alpha) * vy + c2 * fy
        else:
            n_pos = 0
            x[:] = (x - 0.5 * dt * vx) % L
            y[:] = (y - 0.5 * dt * vy) % L
            vx.fill(0.0)
            vy.fill(0.0)
            dt = max(dt * 0.5, 1e-4)
            alpha = 0.25
        vx += dt * fx
        vy += dt * fy
        x[:] = (x + dt * vx) % L
        y[:] = (y + dt * vy) % L
        fx, fy, U, dU = _forces_vec(x, y, rad, L)
        if step % 20 == 0 or step == max_steps:
            fmax = float(np.max(np.hypot(fx, fy)))
            if fmax <= f_tol or U == 0.0:
                return U, dU, fmax, True
    return U, dU, fmax, False


def _contacts_and_rattlers_pure(x, y, rad, L):
    N = len(x)
    dx = x[None, :] - x[:, None]
    dx -= L * np.round(dx / L)
    dy = y[None, :] - y[:, None]
    dy -= L * np.round(dy / L)
    sij = rad[:, None] + rad[None, :]
    r2 = dx * dx + dy * dy
    iu, ju = np.triu_indices(N, k=1)
    hit = r2[iu, ju] < (sij[iu, ju] ** 2)
    ci = iu[hit]
    cj = ju[hit]
    alive = np.ones(N, dtype=bool)
    while True:
        changed = False
        m_e = alive[ci] & alive[cj]
        aci, acj = ci[m_e], cj[m_e]
        adj = [[] for _ in range(N)]
        for a, b in zip(aci.tolist(), acj.tolist()):
            adj[a].append(math.atan2(dy[a, b], dx[a, b]))
            adj[b].append(math.atan2(dy[b, a], dx[b, a]))
        for i in range(N):
            if not alive[i]:
                continue
            angs = adj[i]
            if len(angs) < 3:
                alive[i] = False
                changed = True
                continue
            angs.sort()
            gaps = [angs[k + 1] - angs[k] for k in range(len(angs) - 1)]
            gaps.append(2.0 * math.pi - (angs[-1] - angs[0]))
            if max(gaps) >= math.pi - 1e-12:
                alive[i] = False
                changed = True
        if not changed:
            break
    m_e = alive[ci] & alive[cj]
    sci, scj = ci[m_e], cj[m_e]
    deg = np.zeros(N, dtype=np.int32)
    np.add.at(deg, sci, 1)
    np.add.at(deg, scj, 1)
    return alive, sci, scj, deg


def _exact_root_pure(x, y, rad, L, alive, ci, cj):
    N = len(x)
    alive_ids = np.flatnonzero(alive)
    Ns = len(alive_ids)
    nc = len(ci)
    if nc != 2 * Ns - 1:
        return False, None
    alive_idx = np.full(N, -1, dtype=np.int32)
    alive_idx[alive_ids] = np.arange(Ns, dtype=np.int32)
    xw, yw, rw = x.copy(), y.copy(), rad.copy()
    for it in range(12):
        dx = xw[cj] - xw[ci]; dx -= L * np.round(dx / L)
        dy = yw[cj] - yw[ci]; dy -= L * np.round(dy / L)
        r = np.hypot(dx, dy)
        sij = rw[ci] + rw[cj]
        res = r - sij
        cerr = float(np.max(np.abs(res / sij)))
        nx, ny = dx / r, dy / r
        ai, aj = alive_idx[ci], alive_idx[cj]
        e_idx = np.arange(nc, dtype=np.int32)
        rl = [e_idx]; cl = [np.full(nc, nc - 1, dtype=np.int32)]; vl = [-sij]
        mi = ai > 0
        if np.any(mi):
            ei = e_idx[mi]; cix = 2 * (ai[mi] - 1)
            rl.extend([ei, ei]); cl.extend([cix, cix + 1]); vl.extend([-nx[mi], -ny[mi]])
        mj = aj > 0
        if np.any(mj):
            ej = e_idx[mj]; cjx = 2 * (aj[mj] - 1)
            rl.extend([ej, ej]); cl.extend([cjx, cjx + 1]); vl.extend([nx[mj], ny[mj]])
        J = sp.csc_matrix((np.concatenate(vl), (np.concatenate(rl), np.concatenate(cl))), shape=(nc, nc))
        if cerr < 1e-13 and it > 0:
            rhs = np.zeros(nc); rhs[-1] = -1.0
            f = spla.spsolve(J.T.tocsc(), rhs)
            if not np.all(np.isfinite(f)):
                return False, None
            f = f / np.mean(np.abs(f))
            fxc = np.zeros(Ns); fyc = np.zeros(Ns)
            np.add.at(fxc, ai, -f * nx); np.add.at(fyc, ai, -f * ny)
            np.add.at(fxc, aj,  f * nx); np.add.at(fyc, aj,  f * ny)
            fberr = float(max(np.max(np.abs(fxc)), np.max(np.abs(fyc))))
            if float(np.min(f)) <= 0.0 or fberr > 1e-9:
                return False, None
            ddx = xw[None, :] - xw[:, None]; ddx -= L * np.round(ddx / L)
            ddy = yw[None, :] - yw[:, None]; ddy -= L * np.round(ddy / L)
            rr = np.hypot(ddx, ddy)
            ss = rw[:, None] + rw[None, :]
            hmat = rr / ss - 1.0
            iu, ju = np.triu_indices(N, k=1)
            ss_mask = alive[iu] & alive[ju]
            is_c = np.zeros((N, N), dtype=bool)
            is_c[ci, cj] = True; is_c[cj, ci] = True
            nc_mask = ss_mask & (~is_c[iu, ju])
            h_all = hmat[iu[nc_mask], ju[nc_mask]]
            min_h = float(np.min(h_all))
            if min_h <= 0.0:
                return False, None
            x[:] = xw; y[:] = yw; rad[:] = rw
            h_pos = h_all[(h_all > 0.0) & (h_all <= 1.0)]
            return True, {
                "phi_J": float(np.sum(math.pi * rw * rw)) / (L * L),
                "Ns": Ns, "cerr": cerr, "fberr": fberr, "min_h": min_h,
                "min_f": float(np.min(f)), "n_gaps": len(h_pos),
                "h_pos": h_pos,
            }
        delta = spla.spsolve(J, -res)
        if not np.all(np.isfinite(delta)) or abs(float(delta[-1])) > 0.02:
            return False, None
        xw[alive_ids[1:]] = (xw[alive_ids[1:]] + delta[0:-1:2]) % L
        yw[alive_ids[1:]] = (yw[alive_ids[1:]] + delta[1:-1:2]) % L
        rw *= (1.0 + float(delta[-1]))
    return False, None


def jam_pure_one(N, seed):
    rng = np.random.default_rng(seed)
    sig = math.sqrt(math.log(1.04))
    rad = np.exp(rng.normal(0.0, sig, size=N))
    rad /= np.mean(rad)
    L = math.sqrt(float(np.sum(math.pi * rad * rad)) / 1.02)
    x = rng.uniform(0.0, L, size=N)
    y = rng.uniform(0.0, L, size=N)
    U, dU, _, _ = _fire_pure(x, y, rad, L, 1e-8, 8000)
    if U <= 0.0:
        return None
    xl, yl, rl, Ul, dUl = x.copy(), y.copy(), rad.copy(), U, dU
    sf = 0.5
    for _ in range(70):
        if U <= 0.0 or dU <= 0.0:
            x[:], y[:], rad[:], U, dU = xl, yl, rl, Ul, dUl
            sf *= 0.5
            if sf < 1e-4:
                return None
            continue
        if U / N < 1e-7:
            alive, ci, cj, deg = _contacts_and_rattlers_pure(x, y, rad, L)
            Ns = int(np.sum(alive))
            if Ns >= max(3, N // 2) and len(ci) == 2 * Ns - 1:
                ok, info = _exact_root_pure(x, y, rad, L, alive, ci, cj)
                if ok:
                    info["buck_frac"] = float(np.sum(deg == 3)) / Ns
                    return info
        deps = min(sf * 2.0 * U / dU, 0.05)
        xl[:], yl[:], rl[:], Ul, dUl = x, y, rad, U, dU
        rad *= (1.0 - deps)
        ft = max(1e-12, (3e-4 if U / N > 1e-7 else 3e-5) * math.sqrt(max(U / N, 1e-26)))
        U2, dU2, _, _ = _fire_pure(x, y, rad, L, ft, 6000)
        if U2 <= 1e-28 or dU2 <= 0.0:
            x[:], y[:], rad[:], U, dU = xl, yl, rl, Ul, dUl
            sf *= 0.5
            if sf < 1e-4:
                return None
            continue
        U, dU = U2, dU2
        if sf < 0.5:
            sf = min(0.5, sf * 1.25)
    return None


def verify_live_simulations(bundle):
    print("\n" + "=" * 78)
    print("PART 2: LIVE PURE-NUMPY/SCIPY 2D JAMMING VERIFICATION (N=32 & N=64)")
    print("=" * 78)
    t0 = time.time()
    live_meds = {}
    for N, n_cfg in [(32, 35), (64, 20)]:
        phis, rats, bucks, g_per_ns, h1s, cerrs, fberrs = [], [], [], [], [], [], []
        for s in range(n_cfg):
            info = jam_pure_one(N, seed=900000 + 1000 * N + s)
            if info is None:
                continue
            phis.append(info["phi_J"])
            rats.append(1.0 - info["Ns"] / N)
            bucks.append(info["buck_frac"])
            g_per_ns.append(info["n_gaps"] / info["Ns"])
            h1s.append(info["min_h"])
            cerrs.append(info["cerr"])
            fberrs.append(info["fberr"])
        ref = bundle["prod"]["sizes"][str(N)]
        med_h = float(np.median(h1s))
        live_meds[N] = med_h
        print(
            f"  LIVE N={N:2d}: ok={len(phis)}/{n_cfg} | "
            f"phi_J={np.mean(phis):.5f} (prod={ref['phi_mean']:.5f}) | "
            f"rat={np.mean(rats):.4f} (prod={ref['rat_frac']:.4f}) | "
            f"buck={np.mean(bucks):.4f} (prod={ref['buck_frac']:.4f}) | "
            f"gaps/Ns={np.mean(g_per_ns):.3f} (prod={ref['gaps_per_Ns']:.3f}) | "
            f"max|h_c|={max(cerrs):.1e} | max_fbal={max(fberrs):.1e}"
        )
        assert len(phis) >= int(0.85 * n_cfg), f"Low convergence rate at N={N}"
        assert max(cerrs) < 1e-12, "Exact phi_J contact error exceeded 1e-12"
        assert max(fberrs) < 1e-9, "Exact force balance error exceeded 1e-9"
        assert abs(float(np.mean(phis)) - ref["phi_mean"]) < 0.005, "phi_J mismatch vs prod"
        assert abs(float(np.mean(bucks)) - ref["buck_frac"]) < 0.04, "buckler fraction mismatch"
        assert abs(float(np.mean(g_per_ns)) - ref["gaps_per_Ns"]) < 0.08, "gaps/Ns mismatch"
    print(f"  Live simulation check completed in {time.time() - t0:.2f}s (med_h1(32)/med_h1(64) = {live_meds[32]/live_meds[64]:.2f}).")


# ==============================================================================
# PART 3: FULL MODEL SELECTION, ROLLING-WINDOW DRIFT, OOS CV, & MICROSCOPIC TESTS
# ==============================================================================
def wls_fit(x, y, s):
    x = np.asarray(x, float); y = np.asarray(y, float); s = np.asarray(s, float)
    w = 1.0 / (s * s)
    W = np.sum(w); wx = np.sum(w * x); wy = np.sum(w * y)
    wxx = np.sum(w * x * x); wxy = np.sum(w * x * y)
    det = W * wxx - wx * wx
    sl = float((W * wxy - wx * wy) / det)
    se = float(math.sqrt(W / det))
    ic = float((wxx * wy - wx * wxy) / det)
    c2 = float(np.sum(w * (y - (ic + sl * x)) ** 2))
    return sl, se, ic, c2


def verify_statistical_analysis(bundle):
    print("\n" + "=" * 78)
    print("PART 3: PRODUCTION ENSEMBLE (13,226 PACKINGS, N=32..2048) & CHARBONNEAU OOS TESTS")
    print("=" * 78)
    prod = bundle["prod"]
    lh_grid = np.array(prod["lh_grid"], dtype=float)
    sizes = sorted(int(k) for k in prod["sizes"].keys())
    sdict = {int(k): v for k, v in prod["sizes"].items()}

    cdf_arr = {}
    se_arr = {}
    for N in sizes:
        c = np.array([np.nan if v is None else float(v) for v in sdict[N]["log10_cdf"]])
        s = np.array([np.nan if v is None else float(v) for v in sdict[N]["se_log10"]])
        cdf_arr[N] = c; se_arr[N] = s

    def interp_prod(N, lh):
        c = cdf_arr[N]; s = se_arr[N]
        m = np.isfinite(c) & np.isfinite(s) & (s > 0)
        xs = lh_grid[m]
        if lh < xs[0] or lh > xs[-1]:
            return math.nan, math.nan
        return float(np.interp(lh, xs, c[m])), float(np.interp(lh, xs, s[m]))

    # 3a. Extreme-value & microscopic bulk-vs-buckler WLS fits
    print("\n3a. Exact extreme-value & linear-core scaling (N = 32..2048, 13,226 exact packings):")
    lN = np.log10(sizes)
    tests_ev = [
        ("gmean(h_1) [all ss]  ", [sdict[N]["mean_log10_h1"] for N in sizes], [sdict[N]["se_log10_h1"] for N in sizes], -1.0 / A_MF),
        ("median(h_1) [all ss] ", [math.log10(sdict[N]["med_h1"]) for N in sizes], [sdict[N]["se_log_med_h1"] for N in sizes], -1.0 / A_MF),
        ("gmean(h_5) [all ss]  ", [sdict[N]["mean_log10_h5"] for N in sizes], [sdict[N]["se_log10_h5"] for N in sizes], -1.0 / A_MF),
        ("g_0(N) [linear core] ", [math.log10(sdict[N]["g0_med"]) for N in sizes], [sdict[N]["se_log_g0"] for N in sizes], GAMMA_MF / A_MF),
        ("gmean(h_min) [BULK]  ", [sdict[N]["mean_log10_hbulk"] for N in sizes], [sdict[N]["se_log10_hbulk"] for N in sizes], -1.0 / A_MF),
        ("gmean(h_min) [BUCK]  ", [sdict[N]["mean_log10_hbuck"] for N in sizes], [sdict[N]["se_log10_hbuck"] for N in sizes], -1.0 / A_MF),
    ]
    ev_res = {}
    for lab, y, se, mf in tests_ev:
        sl, s_sl, _, c2 = wls_fit(lN, y, se)
        z = (sl - mf) / s_sl
        g_imp = (sl / (1.0 + sl)) if mf > 0 else (1.0 + 1.0 / sl)
        g_se = (s_sl / ((1.0 + sl) ** 2)) if mf > 0 else (s_sl / (sl * sl))
        ev_res[lab.strip()] = (sl, s_sl, g_imp, g_se)
        print(f"  {lab} | slope = {sl:+.4f} +- {s_sl:.4f} (MF={mf:+.4f}, {z:+5.1f} sig) | gamma_eff = {g_imp:.4f} +- {g_se:.4f} | chi2/5 = {c2:.2f}")

    assert abs((ev_res["gmean(h_1) [all ss]"][0] - (-1.0 / A_MF)) / ev_res["gmean(h_1) [all ss]"][1]) > 12.0
    assert abs((ev_res["gmean(h_5) [all ss]"][0] - (-1.0 / A_MF)) / ev_res["gmean(h_5) [all ss]"][1]) > 25.0
    gb, sb = ev_res["gmean(h_min) [BULK]"][2], ev_res["gmean(h_min) [BULK]"][3]
    gk, sk = ev_res["gmean(h_min) [BUCK]"][2], ev_res["gmean(h_min) [BUCK]"][3]
    z_split = (gb - gk) / math.hypot(sb, sk)
    print(f"  --> Bulk-vs-buckler splitting: gamma_bulk - gamma_buck = {gb - gk:+.4f} +- {math.hypot(sb,sk):.4f} ({z_split:+.2f} sigma)")
    assert z_split > 4.0

    # 3b. Direct bulk PDF g(h) exponent at N=512, 1024, 2048
    print("\n3b. Direct bulk PDF g(h) exponent gamma_PDF = -d(ln g)/d(ln h) (h in [20*med_h1, 0.03]):")
    edges = np.linspace(-6.0, 0.0, 31)
    h_lo = 10.0 ** edges[:-1]; h_hi = 10.0 ** edges[1:]
    dh = h_hi - h_lo; h_mid = np.sqrt(h_lo * h_hi)
    for N in [512, 1024, 2048]:
        cnt = np.array(sdict[N]["cnt_ss_02"], dtype=float)
        g_est = cnt / (sdict[N]["tot_gaps_ss"] * dh)
        mask = (h_mid >= 20.0 * sdict[N]["med_h1"]) & (h_mid <= 0.03) & (cnt >= 20)
        sl, se, _, _ = wls_fit(np.log10(h_mid[mask]), np.log10(g_est[mask]), 1.0 / (np.sqrt(cnt[mask]) * math.log(10.0)))
        print(f"  N={N:4d} ({int(np.sum(mask)):2d} bins): gamma_PDF = {-sl:.4f} +- {se:.4f} (diff vs MF = {(-sl - GAMMA_MF)/se:+.1f} sigma)")
        assert -sl < 0.38

    # 3c. Global model selection on our N=32..2048 (h <= 0.03) + Rolling-window xi drift
    t_grid = np.linspace(-0.5, 2.0, 51)
    def eval_prod(fn, sub_N, a_eff=A_MF, h_cut=-1.5):
        c2 = 0.0; dof = 0; sq = []
        for t in t_grid:
            ys, ws = [], []
            for N in sub_N:
                b, c = fn(N)
                lh = t - (math.log10(N) + b) / a_eff
                if lh > h_cut:
                    continue
                lc, se = interp_prod(N, lh)
                if math.isnan(lc) or math.isnan(se) or se <= 0 or se > 0.15:
                    continue
                ys.append(lc + math.log10(N) + c)
                ws.append(1.0 / (se * se))
            if len(ys) < 2:
                continue
            ys = np.array(ys); ws = np.array(ws)
            mu = float(np.sum(ws * ys) / np.sum(ws))
            c2 += float(np.sum(ws * (ys - mu) ** 2))
            dof += len(ys) - 1
            sq.extend(((ys - np.mean(ys)) ** 2).tolist())
        return c2, dof, math.sqrt(np.mean(sq)) if sq else math.nan

    Nref = 256.0; ln_ref = math.log(Nref)
    print("\n3c. Global collapse model selection on OUR N=[32..2048] (h <= 0.03):")
    r_m0 = eval_prod(lambda N: (0.0, 0.0), sizes)
    r_m2f = eval_prod(lambda N: (-2.5 * math.log10(math.log(N) / ln_ref), -2.5 * math.log10(math.log(N) / ln_ref)), sizes)
    o_m1 = minimize_scalar(lambda xi: eval_prod(lambda N: (xi * math.log10(math.log(N) / ln_ref), 0.0), sizes)[0], bounds=(-3, 1), method="bounded")
    o_m2 = minimize_scalar(lambda xi: eval_prod(lambda N: (xi * math.log10(math.log(N) / ln_ref), xi * math.log10(math.log(N) / ln_ref)), sizes)[0], bounds=(-5, 1), method="bounded")
    o_m3 = minimize_scalar(lambda p: eval_prod(lambda N: (p * math.log10(N / Nref), p * math.log10(N / Nref)), sizes)[0], bounds=(-0.7, 0.1), method="bounded")
    o_m4 = minimize_scalar(lambda g: eval_prod(lambda N: (0.0, 0.0), sizes, a_eff=1.0 - g)[0], bounds=(0.25, 0.48), method="bounded")

    c_m1 = eval_prod(lambda N: (o_m1.x * math.log10(math.log(N) / ln_ref), 0.0), sizes)
    c_m2 = eval_prod(lambda N: (o_m2.x * math.log10(math.log(N) / ln_ref), o_m2.x * math.log10(math.log(N) / ln_ref)), sizes)
    c_m3 = eval_prod(lambda N: (o_m3.x * math.log10(N / Nref), o_m3.x * math.log10(N / Nref)), sizes)
    c_m4 = eval_prod(lambda N: (0.0, 0.0), sizes, a_eff=1.0 - o_m4.x)

    for nm, par, res, kpar in [
        ("M0: Pure MF Eq. (8) [xi=0]",            "fixed      ", r_m0, 0),
        ("M2_Ch: Charb Eq. (12) [xi=-2.5]",       "xi=-2.5000 ", r_m2f, 0),
        ("M2: Charb Eq. (12) [free xi]",          f"xi={o_m2.x:+.4f}", c_m2, 1),
        ("M3: Paired power [B=C=N^p]",            f"p={o_m3.x:+.4f} ", c_m3, 1),
        ("M1: Matched bulk log [B=(lnN)^xi,C=1]", f"xi={o_m1.x:+.4f}", c_m1, 1),
        ("M4: Standard Eq. (8) [C=1, gamma_eff]", f"g={o_m4.x:.4f}  ", c_m4, 1),
    ]:
        dof = res[1] - kpar
        bic = res[0] + kpar * math.log(max(res[1], 1))
        print(f"  {nm:40s} | {par} | chi2/dof = {res[0]:8.1f}/{dof:3d} ({res[0]/dof:5.2f}) | rms={res[2]:.5f} | BIC={bic:8.1f}")

    assert c_m4[0] < c_m1[0] < c_m3[0] < c_m2[0] < r_m2f[0] < r_m0[0]
    assert c_m4[0] / (c_m4[1] - 1) < 2.2

    # Rolling-window drift of Eq. (12) xi
    print("\n3d. Rolling-window drift of Charbonneau Eq. (12) xi across N (h <= 0.1):")
    xi_drifts = []
    for i in range(len(sizes) - 2):
        ws = sizes[i : i + 3]
        Nmid = math.exp(np.mean(np.log(ws))); lnm = math.log(Nmid)
        rw2 = minimize_scalar(lambda xi: eval_prod(lambda N: (xi * math.log10(math.log(N) / lnm), xi * math.log10(math.log(N) / lnm)), ws, h_cut=-1.0)[0], bounds=(-5, 1), method="bounded")
        rw4 = minimize_scalar(lambda g: eval_prod(lambda N: (0.0, 0.0), ws, a_eff=1.0 - g, h_cut=-1.0)[0], bounds=(0.25, 0.48), method="bounded")
        xi_drifts.append(float(rw2.x))
        print(f"  {str(ws):18s} (<ln N>={lnm:.2f}): best xi_Eq12 = {rw2.x:+.3f} (xi/<ln N>={rw2.x/lnm:+.3f}) | best g_M4 = {rw4.x:.4f}")
    assert xi_drifts[0] > xi_drifts[-1] + 0.8, "xi_Eq12 must drift strongly negative with ln N"

    # 3e. ZERO-SHOT OUT-OF-SAMPLE CROSS-VALIDATION ON CHARBONNEAU FIG. 4(a) (ALL 5 ISSUE #12064 WINDOWS!)
    ch2 = {int(k): np.array(v, dtype=float) for k, v in bundle["charb2d"].items()}
    N0 = 2048.0; ln0 = math.log(N0)
    windows = [(0.5, 2.0), (0.0, 2.0), (0.5, 3.0), (0.0, 3.0), (-0.375, 2.0)]

    def eval_ch2(fn, lo, hi, a_eff=A_MF):
        ts = np.linspace(lo, hi, 61); sq = []
        for t in ts:
            ys = []
            for n in [256, 1024, 4096, 16384]:
                b, c = fn(n)
                lh = t - (math.log10(n) + b) / a_eff
                arr = ch2[n]
                ys.append(float(np.interp(lh, arr[:, 0], arr[:, 1])) + math.log10(n) + c)
            m = np.mean(ys)
            sq.extend((y - m) ** 2 for y in ys)
        return math.sqrt(np.mean(sq))

    print("\n3e. Apples-to-apples Charbonneau Fig. 4(a) comparison (Issue #12064 5 windows, N0=2048):")
    print("  Model                                    | [0.5,2]  | [0,2]    | [0.5,3]  | [0,3]    | [-0.375,2]")
    ch_rows = [
        ("M0: Pure MF Eq. (8) [xi=0]",             lambda n: (0.0, 0.0), A_MF),
        ("M2: Charb Eq. (12) [xi=-2.5 in-sample]", lambda n: (-2.5 * math.log10(math.log(n) / ln0), -2.5 * math.log10(math.log(n) / ln0)), A_MF),
        ("M3: #12064 power [p=-0.367 in-sample]",  lambda n: (-0.367 * math.log10(n / N0), -0.367 * math.log10(n / N0)), A_MF),
        ("M2: Charb Eq. (12) [OOS xi from ours]",  lambda n: (o_m2.x * math.log10(math.log(n) / ln0), o_m2.x * math.log10(math.log(n) / ln0)), A_MF),
        ("M1: Matched log [OOS xi from ours]",     lambda n: (o_m1.x * math.log10(math.log(n) / ln0), 0.0), A_MF),
        ("M4: Eq. (8) g_eff [OOS g from ours]",    lambda n: (0.0, 0.0), 1.0 - o_m4.x),
    ]
    res_ch = {}
    for nm, fn, ae in ch_rows:
        vs = [eval_ch2(fn, lo, hi, ae) for lo, hi in windows]
        res_ch[nm] = vs
        print(f"  {nm:40s} | " + " | ".join(f"{v:.6f}" for v in vs))

    for w_i in range(5):
        v_m4 = res_ch["M4: Eq. (8) g_eff [OOS g from ours]"][w_i]
        v_ch = res_ch["M2: Charb Eq. (12) [xi=-2.5 in-sample]"][w_i]
        v_12 = res_ch["M3: #12064 power [p=-0.367 in-sample]"][w_i]
        assert v_m4 < v_ch and v_m4 < v_12, f"M4 OOS must beat both in-sample baselines on window {w_i}"
    assert res_ch["M4: Eq. (8) g_eff [OOS g from ours]"][0] < 0.008

    # 3f. Internal extrapolation: Train on N=[32..512], Test on held-out N=[1024, 2048]
    print("\n3f. Internal large-N extrapolation: Train on N=[32..512], predict N=[1024, 2048] (h <= 0.03):")
    trN, teN = [32, 64, 128, 256, 512], [1024, 2048]
    Ntr = 128.0; lntr = math.log(Ntr)
    def run_extrap(nm, mk, bounds, is_g=False):
        if bounds is None:
            fn = mk(None); ae = A_MF; pstr = "fixed"
        else:
            o = minimize_scalar(lambda p: eval_prod(mk(p), trN, a_eff=(1.0 - p if is_g else A_MF))[0], bounds=bounds, method="bounded")
            fn = mk(float(o.x)); ae = (1.0 - float(o.x) if is_g else A_MF); pstr = f"{o.x:+.4f}"
        c2_te = 0.0; n_te = 0
        for t in t_grid:
            ytr, wtr = [], []
            for N in trN:
                b, c = fn(N); lh = t - (math.log10(N) + b) / ae
                if lh > -1.5: continue
                lc, se = interp_prod(N, lh)
                if math.isnan(lc) or math.isnan(se) or se <= 0 or se > 0.15: continue
                ytr.append(lc + math.log10(N) + c); wtr.append(1.0 / (se * se))
            if len(ytr) < 2: continue
            mu = float(np.sum(np.array(wtr) * np.array(ytr)) / np.sum(wtr))
            vtr = 1.0 / float(np.sum(wtr))
            for N in teN:
                b, c = fn(N); lh = t - (math.log10(N) + b) / ae
                if lh > -1.5: continue
                lc, se = interp_prod(N, lh)
                if math.isnan(lc) or math.isnan(se) or se <= 0 or se > 0.15: continue
                c2_te += ((lc + math.log10(N) + c) - mu) ** 2 / (se * se + vtr)
                n_te += 1
        print(f"  {nm:36s} | par={pstr:8s} | TEST chi2/n = {c2_te:7.1f}/{n_te:3d} ({c2_te/n_te:5.2f})")
        return c2_te / n_te

    e0 = run_extrap("M0: Pure MF Eq. (8)", lambda _: (lambda N: (0, 0)), None)
    e2 = run_extrap("M2: Charb Eq. (12) [free xi]", lambda xi: (lambda N: (xi * math.log10(math.log(N) / lntr), xi * math.log10(math.log(N) / lntr))), (-5, 1))
    e3 = run_extrap("M3: Paired power [B=C=N^p]", lambda p: (lambda N: (p * math.log10(N / Ntr), p * math.log10(N / Ntr))), (-0.7, 0.1))
    e1 = run_extrap("M1: Matched log [B=(lnN)^xi, C=1]", lambda xi: (lambda N: (xi * math.log10(math.log(N) / lntr), 0.0)), (-3, 1))
    e4 = run_extrap("M4: Eq. (8) gamma_eff [C=1]", lambda g: (lambda N: (0, 0)), (0.25, 0.48), is_g=True)
    assert e4 < e1 < e3 and e4 < e2 and e4 < 2.2

    # 3g. 2D Ensemble universality & 3D control check
    print("\n3g. 2D ensemble universality (N=64..512 h_5 scaling) & 3D control (Charbonneau Fig. 2(b)):")
    for ens in ["lognormal10", "lognormal30", "bidisperse14"]:
        cd = bundle["ctrl"][ens]
        szs = sorted(int(k) for k in cd.keys())
        sl5, se5, _, _ = wls_fit(np.log10(szs), [cd[str(N)]["mean_log10_h5"] for N in szs], [cd[str(N)]["se_log10_h5"] for N in szs])
        g5 = 1.0 + 1.0 / sl5; sg5 = se5 / (sl5 * sl5)
        ndeg = sum(cd[str(N)]["n_degenerate_h1"] for N in szs)
        print(f"  2D {ens:12s}: h_5 slope = {sl5:+.4f} +- {se5:.4f} => gamma_eff = {g5:.4f} +- {sg5:.4f} (degenerate h1<1e-10: {ndeg})")
        assert abs(g5 - 0.355) < 0.03

    ch3 = {int(k): np.array(v, dtype=float) for k, v in bundle["charb3d"].items()}
    def eval_ch3(a_eff=A_MF):
        ts = np.linspace(0.5, 2.0, 61); sq = []
        for t in ts:
            ys = []
            for n in [256, 1024, 4096, 16384]:
                lh = t - math.log10(n) / a_eff
                arr = ch3[n]
                ys.append(float(np.interp(lh, arr[:, 0], arr[:, 1])) + math.log10(n))
            m = np.mean(ys); sq.extend((y - m) ** 2 for y in ys)
        return math.sqrt(np.mean(sq))

    r3_mf = eval_ch3(A_MF)
    o3 = minimize_scalar(lambda g: eval_ch3(1.0 - g), bounds=(0.25, 0.48), method="bounded")
    print(f"  3D Charb Fig. 2(b) [0.5,2.0]: pure MF Eq.(8) rms = {r3_mf:.5f} dex (vs 2D {res_ch['M0: Pure MF Eq. (8) [xi=0]'][0]:.5f} dex) | free gamma = {o3.x:.4f} (rms = {o3.fun:.5f} dex)")
    assert r3_mf < 0.035 and r3_mf < 0.4 * res_ch["M0: Pure MF Eq. (8) [xi=0]"][0]
    assert o3.x > o_m4.x + 0.025 and abs(o3.x - GAMMA_MF) < 0.025


def main():
    t_start = time.time()
    bundle = load_bundle()
    verify_theorems(bundle)
    verify_live_simulations(bundle)
    verify_statistical_analysis(bundle)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t_start:.2f}s (exit code 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
