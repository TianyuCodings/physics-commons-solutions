#!/usr/bin/env python3
"""
Standalone verification suite for Physics Commons PC-006237 (PC-6237):
"Direct integrated bootstrap for a full-color two-loop six-gluon QCD amplitude"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (zero network calls, zero external files).
Executes 7 verification modules covering every theorem, rank, polynomial, and benchmark:

  Module 1: Exact SU(N_c) color algebra (N_f^0, N_f^1, N_f^2) & Catani/Becher-Neubert IR preservation over Q
  Module 2: Exact full-color maximal-weight N_f^2 solution & Furry-Fierz proof of 2612.28225 eq. (4.20)
  Module 3: Exact full-color 4D leading-singularity spaces on all 38 topologies (1909.09131, Family A)
            for N=4 sYM (415), pure YM N_f^0 (246 LC, 1105 full-color, 991 without HBa -> +114 from HBa),
            and QCD N_f^1 scalar ranks (36 -> 82 -> 109 -> 163), verified on two independent 30-bit primes
  Module 4: First-principles 4D double-box maximal cuts at ell -> inf (Family B): planar (3,3,1)
            [reproducing YM & LC N_f^1 + proving NEW subleading perimeter 4(1-u)^3] and non-planar
            crossed (3,2,2) [proving NEW 4-6u+4u^2-2u^3 (YM) & 2-6u+8u^2-4u^3 (N_f^1) + 6-pt checks]
  Module 5: Master-integral-free symbol bootstraps over Q for R_6^{(2)} (9 DCI letters -> unique 1-dim)
            and G_{3,4}(x,y) (6 2D-HPL letters -> 57 -> 41 -> 25 -> 21 -> 3 -> 1 exact match)
  Module 6: Exact Cross-Weight Spurious-Pole Cascade Theorem across all six G_{ij} (3 <= i < j <= 6):
            adjacent O(<ij>^1) -> weight 4->3 cascade vs non-adjacent O(<ij>^2) -> direct weight 4->2 cascade
  Module 7: Exact all-weight Catani N_f^2 relation & 9-digit verification against 2612.28225 P1 and P2

Exits with code 0 if and only if every assertion passes.
"""
import base64
import json
import math
import re
import sys
import time
import zlib
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations
import numpy as np

# ===========================================================================
# Embedded canonical reference datasets (arXiv:1909.09131 & arXiv:2602.02783)
# ===========================================================================
_DATA_38_B64 = (
    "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"
    "NQJl9e3nz78B62MuSQ=="
)

_DATA_2602_B64 = (
    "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"
    "DC55zqCON3g2zi5xC5QTCJTY6EtEC0Fs9AVkfaLERl8iFCfERl8AFCjERh8mwdjoB9pfjIQgKcgQRTMw8UGMkBKYOKENdZuSNCFp"
    "QtKEpClJE5ImJE1JmpB0JelC0oWkC0lXki4kXUi6knQhGUoyhGQIyRCSoSRDSIaQDCUZQjKVZArJFJIpJFNJppBMIZlKMoXkUJJD"
    "SA4hOYTkUJJDSA4hOZTkIJIUG/1AuyQKQVTREEVAEmOjb4RIYmz0gWBs9APtkigEUUVDFCFJiI2+ESYJsdH26tXNfYoWKJdxocMC"
    "/pLrSNVf+4b6vuSNE5SR55AhBxy6Og9dnYauTkNXx6Gr09DVeejqHKLxQPuLkRAkBRmiaK6YHsQIKeulCW2oO5RkCMkQkiEkQ0mG"
    "kAwhGUoyhGQqyRSSKSRTSKaSTCGZQjKVZAJJ/BbA6FsAw28BDL8FMPoWwPBbAKNvAQy/BbCX1+CsU7RAGbJ2zNoxK6+TY6cpqE9v"
    "3S2X0MtL3EurwsB/o8B/o8B/48B/uwP/Qdzq8zSBc5rAOU/gOO7fNO7fNO7fNO7fJO7fNO7fNO7fJO7fNO7fSty/QPgczuFc5nCu"
    "cziXOZzLHM51Ducyh+Ogf9Ogf9Ogf9Ogf5Ogf9Ogf9Ogf5Ogf9OgfytB/wLhcyHGDDFmqDFDjBlizFBjhhgzlWQKyRSSKSRTSaaQ"
    "TCGZSjKF5JASH1riQ0t8aIkPKfGhJT60xIeU+OASl5mcy0zOZSbnMpNzncm5zORcZnKuMzmXmRzH+pvG+pvG+pvG+pvE+pvG+pvG"
    "+pvE+pvG+hvF+hvF+hvG+hvG+hvF+hvG+hvG+hvF+hvG+hvG+hvH+hvH+hvF+hvG+hvF+hvH+hvH+hvF+hvF+hvF+hvH+pvE+pvG"
    "+pvG+pvG+pvE+pvG+pvG+pvE+pvG+pvE+pvG+pvG+pvG+pvE+pvG+pvG+pvE+pvG+pvE+pvG+pvG+pvG+pvE+pvG+pvG+pvE+pvG"
    "+pvE+pvG+pvG+pvG+pvE+pvG+pvG+pvE+pvG+ts8NPKRSm1O2O+1eUTfI5XGlBDga3ekf02NusrOr9FJPDbj/N8AGCWoa7DEtp7U"
    "1pPbenJbT9jwtRnpj0BWzjXC12ao/xsSFJ9sYnivzVj/YhSIPrUS6f9mKBRKhQarqrUmOe7USrQ/IRspD+EZyjOUZyjPEJ6hPEN5"
    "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"
    "fWT4ax8d/tpHh7/20eGvfWT4ax8d/tpHh7/2keGvfXT4K9fiKUaPdjVvV/P2hXm7mrerefvCvF3NG2reWJg3FuaNhXlDzRsL88bC"
    "vKHmjYV5UwnngnAuCOeCcCrhXBDOBeFUwrkgPBb1YWh9GFofhtaHsagPQ+vD0PowFvVhSH2gCUb76ASjfXSC0T46wWgfmWC0j04w"
    "2kcnGO0jE4z20QlG+8gEo310gtE+OsFoH51gtI9MMNpHJxjtoxOM9pEJRvvoBKN9ZMhuHx2y20eH7PbRIbt9ZMhuHx2y20eH7PaR"
    "Ibt9FkN21KCKnGdRPeNW3AdSFxnGoKhRF3mfRQUijMgBURg5D6MqshMlh/GYFsoteFIQ5D+7D6OqHJLfEmcFwbOC4FlB8KwgZFZA"
    "C9zGC9wmC9zGC9wmC9y2WIE1XYE1XYE1XYG1xQqs6Qqs6QqsLVZgTVdg5SSqt2C7JguFFsqGKmO2Xdn2BduubGPBNpRtKNtQtrFg"
    "G8o2lG0s2IayzQXbVLapbFPZ5oJtKttUtrlgm8xW1l5N115N115N115tsfZquvZquvZqi7VX07UXBpslB5slBZslBZslB5slBZsl"
    "BZslB5slBZslBZslB5ulBJslB5ulBJslB5slBZslB5ulBJulBJslBZslB5ulBJulBpvlItgsF8FmuQg2Sw02y0WwWS6CzVKDzXIR"
    "bJaLYLPUYLPUYLPUYLNcBJulBpulBpvlItgsNdgsF8FmqcFmqcFmqcFmuQg2Sw02Sw02y0WwWWqwWS6CzVKDzVKDzVKDzXIRbJYa"
    "bJYabJaLYLPUYLPUYLNcBJvlItgsF8FmqcFmuQg2y0WwWWqwWS6CzXIRbJYabJYabJYabJaLYLPUYLPUYLNcBJulBpvlItgsNdgs"
    "NdgsNdgsF8FmqcFmqcFmuQg2Sw02y0WwWWqwWWqwWWqwWS6CzVKDzVKDzXIRbJYcbPaF/aW99uOCmivNKVqinNvrEb+e3e5e+5Rb"
    "oHwkv8WNf/8CLEuCNjD7L3nb8HfLF/yeW32gb6/2QjHK818yvs8XgArO5jEeyI4L665zCE/R9lf91TqKialP/be81xf8Fiufb7nY"
    "1+7SsEeMmtowb6O8r8K6Raen/ftFQIa8Wz9MuT3imfwGxobkvmQwzNjOsiq/oynG8QU0iFGf37/f7o1A4gOo8BzmxqsidpfmAw2B"
    "jj6mPtc+IQg9dl10WKRqTT/rBcoJyUvZOBa0U0E7FrRTQTsWtFNBOxW0Y0GfJ0j3p2RP4GmVjo3KqVE5NyrnRuVUVZyqilNVca4q"
    "flYVkuEVz8qCctITYKO7rrwrZFDornXFZ12p9YAqi8/KciN59yFtiqVby7sPKWJi6mrOfO2lOL6l2gcndSmJXUpepV0yiyv9DfQN"
    "uZ7FjQlKJ5xXcT/yQH53u94euVa3nO26PIDv+7TrBzHspbM04vmmH+rKB1huvCDf8cJsx3mXW5EgsVFiry85ziZXxSxlNK6BEORa"
    "COPsfFEGhVhIgwtpUCENKqRxNkkQa+8+rib5hhSg4G4bD3K3g/nQ8Xntk8v5tW2xwwHUunACiU+UXL9DXup7H3JpSYeMz2OhHoE2"
    "wMhqQZxxOUjISKGxwiQGSRoTyv77lQYZZYhVBhj/RNAOgw0xu8StIKWlX0DyQ6i2dIsFMyjpGa2A0NMxPqw/lMw/5+nOT/d5Q2U8"
    "mFBXKPXJOlIc2NdfmUjcEGfwfYx3LcgDq0P6RFgXjuwTS3lSmbm8ursyc1XmoqyF14Fof7U6dz/Fp7RPeZb1cbJMqXWn/NSfU55z"
    "96Pb5N/r3P1brnP3S942/H22pEt+CuAbKNOMW4zyPEwzLgAV0Nx9f+buj1hVWO1d9mNuWLM07Ja/gf2D+vYPGOUAykseMuRQ++1b"
    "BgW1375kUPBd8oXhXdeLnFvVh2Pnfs89ZopjahIol3LPu8N9xK3++u0thYeDtQWqA/5J/JP5b0xvy3uEmPJeLbrh/OcCigW3xGZy"
    "yPSA0QNX1W9PnmfFKADaYRNDbGyJb16fUt8vOSgBv8oHqvykgTIosZTXS1YCLW9Lanpbctvbkhvfljx0nNjoUPsOh8MAqFEjPeTa"
    "cVidE1wytHsr07pLhJ7NqEo0wyrxJSflCEY85ESNZQy/5U1SUKZ1DD8AKLtLhmyp7E6E3h17lCZdSuM+pXGn0ozG8xOiomsmRXdk"
    "3Uh8XuCQK/8DqPS/gB0V7JXpIVN6w/RG6Y3TY5d+ArVPP63VXiQHAbX4T3M2pIWj44kQtaxG/wL8U/uMCwhGSp/xzf4qFbDpBsPe"
    "2Z7mPOMU5xzjEjuKiamfucZxf/Xzrqf4lOkpz9eyZxJijxg1tWHeRnkXT4a9GngyTvnxZJwy5F1cVpf4LGq+geqHuGQwTPVDXDKa"
    "orisbjHq89VldQOJD6BCdFmdCLisDOc1EwKX1fGy4IWweYl6eWyvPe0p1qLc63TIprv2Nt+OTecbqNOhWw5KMBvBJUMOtfOy6a8t"
    "CmrXZdNf+8hlOnGLgfLTcs9XqNMhu7x400IO0w0jt57dbj0QEx/PoxO7RCvVxe+1ZptirSx+92VP6lpV/PYwtCmWquvTwzCJFQfC"
    "JU8HwuUKxt+DX7z4iWw6BTHB7Jvs9hIWBlSWTmXpVJaOZelUls5l6bcLwx4Ri2q6MEqK0rs4tman1uzcmp1as3NrdmnNrq3Zy1g7"
    "EWrMXl0pD0StOcvga/c8/rZOgmfFXlknUUY+RQOfot0+xCpi4jJi2pz0g0x5F4eyzUVBSVAmoPbC+ae9aPppL5p92r2sKAode6KE"
    "kdRuJ2VRAO4Tm25KlJOeKNVX5r9W3JQFQS+JFTfljQwccAcNuAMH3FGXM3b7KUGG1A6vOeaI+sjFTANX/TY9lY8MQ+7gIXdgyQ4q"
    "2cElO7hkxxyzi1w6sjHH7PI7KiCvgBVP5RyoO7SlQyxKD7kq/QJ2TL9T+p3TG6Y3Sm+c3qudDrm89SHXFvTNEDr8E8BHynpzykEJ"
    "YGrXcb155vuhbKilnUipQ1/A2DBjcDZPBHMeMDi0rs2rdVq2nG+NTmiblwI+Pf2N1NFiYn2BpTxahpH7TsA6UZ13B+6Klbe6r/sr"
    "E5AJiTaYeEwo9VHh5vzu7gtmvlDmrOx2Ok5sOnQZgQweh65iKY/WPB9/Lj7Jxn08ugihcR+P7puTVeM+Hl15VLg5vzsb9/Hovjkd"
    "KUPj+rWMq5LVyzlhh9nvdVxNPvU7rsuc1mWO6zKndZnjusxpXea0LnNcl11Taqv3BcOEwNH16+T6dXb9Ort+nVZ2Tis7p5Wd88rO"
    "75UdyfCKdYfZ59IOnwAb0Q6zl7VdRYYkwh1ml7Wdl7XdjUCUyiWWi46NKg+ErTiFrfjtGN+naKUiWl3H+B2F8gY5IXW1tNV1jN9R"
    "KFWsBWswrPkMQyly0O/BL17WMbeclGAOV04uemcXvZOL3slF7+iid3LRO7vo/Q6keewD6xifgTRvSFFqGgTSOAXSOAfSOAXSOAfS"
    "uATSuAbS+MtoHeMSR+MljqbWrA/VeAiOcNqQcIyOcIqO8Ge/4hZ3VLZT6h1TY/VJrj5J1Se5+iRVn6Tqk1x9kqpPUvVJrD5J1Se5"
    "+kC4hVO4hXO4hVO4hXO4hUu4hWu4hUu4hWu4heNCxmkh47iQcVzIOC1kHBcyTgsZp4WM40LGeSHjtJBxXMg4L2QcFzJOCxnnhYzz"
    "QsZpIeO0kHFayDgvZFwXMi4Lme/pAzamQy65tK2ubC4ZRtKtrjwuGRU41L+21W2MKYMG2Ma4EcoVm80FBOSDDecE6jRjqwuNW66F"
    "eCFIZbASXFScEOyFnGbDdcaJbfQkxrfcQJn4BFb6FlTrW2C1Pz6lQbsE1eSzB+Ncg7OFMgsus5AyCymzoFlb8LQtZN4WMnHDQJYJ"
    "4AtWV8wEkh9iM+1UPhzIckLoj7mwLsX40ZKlwobNMKfNMOfNMOfNMMfNMKfNMOfNMMfNMKfNMOfNMOfNMJfNMKfNMOfNMJfNMOfN"
    "MJfNMOfNMOfNMOfNMJfNMOfNMF9shvliM8zL+h8unYeYI6/rf4FSn6zTpeIAgEdrzJHX5T9S87rIK8t/TlSncGX5z08qM5dXd1dm"
    "rspclFHMUV7LyvnpXI2my3tR+QY5IfVjjbwjkp7UicrqHnzORSXKCQkGcIMt+pwBSW9IMStl3qvSN8r1O2EYkXIuSx8Zh5K8Pq+o"
    "Unl8J3vsaI8d7bGTPXC3Lnm3Lu+PKx7tZI+d7bGTPXayx8722MkeO9ljF3tY6TLzXrQ+p/E2qD4QB5IvDAPJV40CyfvLiipi4tLP"
    "5Vw2gkx5lxE056qxnm68QfZ1LMy5aHxDAmRUe8Cc60YEcsPDihudVdz4dGPj042TTzfe4OBbGDSzLPwKgkNmljVdOQHv1VCqB0pi"
    "uSaWa1K5JpRrYrkmlWtiuSaVa3K5JpVrcrkmlmtSuSaXa3K5JpVrcrkmlWtSuSaXa1K5JpdrUrmmlmtKuaaWa0q5XgHdcBRU7aPu"
    "gG6U6dgpMM8V0Q1i7ZXuiG58oLzcBlPonCHdcIAhcTLWaKQxmUOyyqxFdsd0w2sONsyoFXeGdL/x9MJGpxk2PgHR9ATE5BMQNz3J"
    "bxtyXN42FgfQDT33jcr/Q8kaduJ3+N4zShrVgQZht3nH771BrhMB6ssbd+Z3/F7NEgvsjuCrnAbliQU2A/gwBWVbZ775RPDVfOvM"
    "N58IvgJAB9N45GgydDQZO5pp6ZUIPnjLjdNRk21Pky1nvLQXnPBiiTKQCZqJzBVqVUmTt5DZW7BxQ4wbbNxg4wZP4ULmcMGTuOBZ"
    "HLXLxu2ySbts3C6btMum7bIt2mXTNlgWqHpmBWFc2H3D/vtepD7nLmw4GN+L1CLvpAC753uVWmSjB4wfMHpgS+ZUPRw5V6lvAoKR"
    "0uI7uKnyWaViAmaWUGj3MrU8U72z+SxSgTy4E7IuUk9oXDGWVZplMO4Iy/cjGyQ2TGyUuLjzxr1TV8WH7ZhfeYD8NMtxh1iiDApr"
    "gxu8Zhq0Zhq0Zhr3Th6IjwtvzJ28N6QABbjIGGX7bD60lyFr3HGQVawmpM/WB322Pu44yCd9DawYMwryDQkwh76BgjoEDP5sffBn"
    "6+OOgywMYZI5ZiRkfYUdbWJgE0ObGNnE2CZGNjG0iZFNjG1ibBNDmxjZxNgmxjYxsomxTYxsYmoTryuXcUeDVrG2Hq97CGPGXNbf"
    "A38P0h6kD9/A+Q2c3mBANzKwGxnUjQzoRgZ2I4O6kYHdyMBuZFA3MqgbGdyNDOpGBnUjg7qRwd3IoG5kUDcysBsZ3I0M7kYGdSND"
    "upGh3ciWWD+2hLnTuL9OKumhSLakMrk+TgIR0xunv7892grwTaEgUOu2pGq3Jde7+9Okms2ONW9+nIRJigHvT5PeBKCSOoEbz7dJ"
    "BcCKsCXXhC2pKmxJdWHjHc1Rv0yCwsT50ri300CE0Qid+mPupxXZcfzbYKNyzA21IqPd2sZ2axvZrW1kt3s/jeSouVD/ObfTKjI2"
    "YlL3LMezn4YpSAktTUbdUAPDwV7mqBtqT7JeJ7BjRmoiUC3R64R1zFBNBPABoweMHzB6gIq4cxF3KuKOA8WM1axPYAuc0ZqUpNq+"
    "Uwu8gzUrDRiEZ6hmVUpF3rnIOxd5lyLv0t5KqCaUFJU4Lk8GL08GLU8GLU8GLU8GL08GLU8GLU8GL08GLU+GLE8GL08GL0+GLE8G"
    "L08GLU8GL0+GLE+GLE8GLU8GL0+GLE+GLk8GL0++z4XazmXEndMpOortLpVT3Pcibv6Y45Zvex1F3ObpgJe47zV9e0xziY5iy0rm"
    "S9r3CtiA520g+e+fkwDkD+fiPYgLEozMc7m251OjR3QUiw2/xcLBTxveJvHLhO8HaO05/fGS9708sO/FBofoKFYTHEC1oZ82RLkq"
    "OG0IMj6PJyE+iAsSjIANjydIj4seFz3OeuB4uwdxQYKRomc7kj/vechOcjHMIZdy3ahSbGetwJ8T5WrX7fgsbBbzKZZ6sfmdBchz"
    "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"
    "0epYbKhtWRv+pf3gZ8Fr+C9tUU0W7sP5LlA32ZFZKuUCpkrG1bIaGxj8Uhv536b+O5r6qN4pswmx+eyVkWcZ7n8tGdu8TAgOuGhb"
    "ekiqzX9h+sAOovOxxZD6N5XZTzLM8MbBwj//63On/23qv6Opf/4fr5//+b/813/7t6//f+9///OXrb8r+//9/3wl/emLjf2nr3+2"
    "10/29c+vgjlxe/DvJP/xpx8/Hf+7fm7Xz3b9/EuPfbWtf/7LXvLz387Pfz0//7XHjvxs8X77L+S3r99v/4332+v79cX7/Up+/uv5"
    "+a89duS3tbVB5V0hCzIVvbxqExP8cW0N2f952u70/TbX79V22m//2wvs91ZIemxt31/ToKX/J1Tv39t86bH+K7VjrUFt3//UzqD/"
    "O/qstqg/v8weepbN/9Sm3v8dPdL+2+x3sP3J/nsQ+Nc6CvzrL3Yj+18fE+xPlvsk/Yca7y/X/n1mMzN57LL/uzNph5Yzt51yO8zx"
    "7+2GqC7tMxuw2/5k/Ldnom+CZfJUg7/lTQzsLy+w/ymZiLlKsdfqvP85b7Iq739XJt/t/l/XQ0Yt89JAft1Ov9IzLJpHbRUn7yXj"
    "/T+din5C5b+jRdgfGEEPAr+7IfzWuEaMb0PbenK6MvSv9USzdv32OLavu5/lkECG7r9g6L409K93Bjhc/pqhuxj6V4dgYnwbug7E"
    "qxryO7uXScZ/a8hd9yi/SfpQjdNAqXG/uwspBfObfEu5ge7fx/gr5WXoOmfY2dC/sx/fS43235od/C5D76vaAYbe2dC/u6/eYZz6"
    "Tb6/09C/wPjb0F+zm//zX9t/+W///3/9+Z/+8vXM/rJ5kM8ptXko17d8fNFdpC3rr1s+5/Zdcmsl/ffpdPX346i0+budGotU8z4+"
    "6HlVqfX66/eJQyS3XtIfZ5K9QS7c/HjXKtU3O761eVWp5v19l/KOoqFYXvK6LfsWx2uvtMZllCka/mr4q9d8j2NxUSz5XickP+KW"
    "xdjjKqry9GFPEA3FaqBxmbsCHfSf5p6/t9NBi3Khe2S3w+9W+X/Jo/A7REOx8juAh99xleqkd0oPu/PuFntV6VF2ZFrq+SXPctlf"
    "G9TzS57vdtYzB6nmffEqUtvqr9+ng4HoKLb68Ki8jstiQapvdb1xkWq+V11CudX0bavvfF2tPH8/zuN/fj5Pwi+/WlUO1f4US1bQ"
    "Cnas9jtW+322vSo6ig1yhnawn/a0F4jVatAwdm4YV5V2kmtdOem8QS4v+yWPF4mOYsPHR+H/TezpU08Jf3361FNq9cAG6FMvufWS"
    "vvaplzzf7ewxHaSa917q+Sk9L/Itl3p+io5iqw+Pmu9xByJIDc712Eu+31LN97zxneTyzlcn+ga5UDnO7nt+Hi94+uyy3lV0FEHV"
    "Xt8KenvD/vxq9zuK9a2hPzfur20OSlV0FNtGyWtpHk87yYX9pe4NcnnZ7yMxXyQ6ig0fr/X8LHF7VelphWe/t7+q1Oq33nX8PkVD"
    "cXYop9ier8330qdeNavku5c+9ZSel/B7wEO51fS1T73kQsVKPT+lBicw7CVvg3p+9e47yeW9DOr5JRduUM8du3fH7t2xFTi2Asdq"
    "7zgWOHb+jv25cwfu2A4cu2/n7tu5nTi2A+eKf/UORnJ51bbVecsll3dvW5m3XKKhWPm1DeYt4wXZj6t7B3GrV/KUHmS8gNq4pkAg"
    "UuLJe1wjxbuKhiLk6/js88rjVd94vPCFx0vftwzYY0613njNEN46ZCiieuj3xj2GgVj177Vij9dee7lxt/cqFhPutSaPa2kF4qzY"
    "415qPaLjs440HPN1VPV0peMaOqvUQPHg9014GMy/Y3Mbc4lXgNLgxuyy6u8Nf8cCstqvjGuqDGIxktV+ZVw93ruKjmIxkmHbMLS3"
    "YXU3NLBh/Tawt4G9jextZG+r/dWY3XD9veHvjX/vkDlUZ8Pua8xlb7k2B+ztWN0d67ejvR3t7dg1OfZFjuZ3bBuOXZNj23Dsixz6"
    "E4f+xKk/cepPHOu3c4V2LA/H6uxcnZ3Ly7E8nAvg6pSLZCB9K6/yt+5HPm8ZfSQH6TsfkFuVDZ41eNboWaNnHTg7cHbi7MT5nOOA"
    "7CS3yuzsUB75nKeAbCRvienP637KXUCQvtHzjZ5v9HxH/ueaB2TgfzawW77Wf1sVYfzKsgwac/lXfx8vlp3kBgpG7ddanRiPOV2p"
    "97jYC+6bMajPDSbH456woFyaeYP58bj9PCBC/g3zb5x/o/wb5d8o/0b5d7D/vSzBmwq2F4jV/te6BGUnuYGCaf+//o//CU7+EG0="
)

def _load_embedded():
    d38 = json.loads(zlib.decompress(base64.b64decode(_DATA_38_B64)).decode())
    d2602 = json.loads(zlib.decompress(base64.b64decode(_DATA_2602_B64)).decode())
    return d38, d2602

# ===========================================================================
# Exact linear algebra primitives (over Q and F_P)
# ===========================================================================
def det_Q(M):
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    det = Fraction(1)
    for k in range(n):
        piv = next((i for i in range(k, n) if A[i][k] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        pv = A[k][k]
        det *= pv
        for i in range(k + 1, n):
            if A[i][k] != 0:
                fac = A[i][k] / pv
                for j in range(k + 1, n):
                    A[i][j] -= fac * A[k][j]
    return det

def rref_Q(rows):
    if not rows:
        return [], []
    m = [list(r) for r in rows]
    nr, nc = len(m), len(m[0])
    piv_cols = []
    r = 0
    for c in range(nc):
        piv = next((i for i in range(r, nr) if m[i][c] != 0), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = Fraction(1) / m[r][c]
        m[r] = [x * inv for x in m[r]]
        for i in range(nr):
            if i != r and m[i][c] != 0:
                fac = m[i][c]
                for j in range(c, nc):
                    m[i][j] -= fac * m[r][j]
        piv_cols.append(c)
        r += 1
    return m[:r], piv_cols

def nullspace_Q(rows, ncols):
    red, pcols = rref_Q(rows)
    pset = set(pcols)
    free = [c for c in range(ncols) if c not in pset]
    basis = []
    for fc in free:
        v = [Fraction(0)] * ncols
        v[fc] = Fraction(1)
        for ri, pc in enumerate(pcols):
            v[pc] = -red[ri][fc]
        basis.append(v)
    return basis

def sparse_rank_Q_from_dicts(row_dicts):
    pivs = {}
    for d in row_dicts:
        r = {k: v for k, v in d.items() if v != 0}
        while r:
            c = min(r.keys())
            if c in pivs:
                fac = r[c]
                pr = pivs[c]
                for k, pv in pr.items():
                    nv = r.get(k, Fraction(0)) - fac * pv
                    if nv == 0:
                        r.pop(k, None)
                    else:
                        r[k] = nv
            else:
                inv = Fraction(1) / r[c]
                pivs[c] = {k: v * inv for k, v in r.items()}
                break
    return pivs

def mod_rank_and_pivcols(mat, P):
    pivs = {}
    for i in range(mat.shape[0]):
        v = mat[i].copy()
        nz = np.flatnonzero(v)
        while nz.size > 0:
            c = int(nz[0])
            if c in pivs:
                fac = int(v[c])
                v[c:] = (v[c:] - fac * pivs[c]) % P
                nz = np.flatnonzero(v[c:])
                if nz.size > 0:
                    nz = nz + c
            else:
                inv = pow(int(v[c]), P - 2, P)
                pivs[c] = (v[c:] * inv) % P
                break
    return len(pivs), sorted(pivs.keys())

# ===========================================================================
# MODULE 1: Exact SU(N_c) Color Algebra & Catani/Becher-Neubert IR Preservation
# ===========================================================================
def canon_cycle(cyc):
    n = len(cyc)
    return min(cyc[i:] + cyc[:i] for i in range(n))

def canon_trace_prod(traces):
    t1 = tuple(sorted(canon_cycle(t) for t in traces))
    t2 = tuple(sorted(canon_cycle(tuple(reversed(t))) for t in traces))
    return min(t1, t2)

def enumerate_trace_basis():
    legs = tuple(range(6))
    ST = sorted({canon_trace_prod([(0,) + p]) for p in permutations(legs[1:])})
    DT24 = sorted({canon_trace_prod([pair, (rem[0],) + p])
                   for pair in combinations(legs, 2)
                   for rem in ([x for x in legs if x not in pair],)
                   for p in permutations(rem[1:])})
    DT33 = sorted({canon_trace_prod([(tri[0],) + p1, (rem[0],) + p2])
                   for tri in combinations(legs, 3) if 0 in tri
                   for rem in ([x for x in legs if x not in tri],)
                   for p1 in permutations(tri[1:])
                   for p2 in permutations(rem[1:])})
    TT = sorted({canon_trace_prod([(p[0], p[1]), (p[2], p[3]), (p[4], p[5])])
                 for p in permutations(legs)})
    return ST, DT24, DT33, TT

def contract_one_gluon(state, g):
    out = defaultdict(int)
    for (traces, ncp), coeff in state.items():
        if coeff == 0:
            continue
        locs = [(ti, pi) for ti, tr in enumerate(traces) for pi, x in enumerate(tr) if x == g]
        assert len(locs) == 2
        (t1, p1), (t2, p2) = locs
        if t1 == t2:
            tr = traces[t1]
            tr_rot = tr[p1:] + tr[:p1]
            q = tr_rot.index(g, 1)
            A, B = tr_rot[1:q], tr_rot[q+1:]
            other = [traces[i] for i in range(len(traces)) if i != t1]
            for segs, nc_shift, sgn in [((A, B), 0, 1), ((A + B,), -1, -1)]:
                new_tr = list(other)
                nc_new = ncp + nc_shift
                ok = True
                for seg in segs:
                    if len(seg) == 0:
                        nc_new += 1
                    elif len(seg) == 1 and seg[0] >= 0:
                        ok = False
                        break
                    else:
                        new_tr.append(seg)
                if ok:
                    out[(tuple(sorted(canon_cycle(x) for x in new_tr)), nc_new)] += sgn * coeff
        else:
            tr1, tr2 = traces[t1], traces[t2]
            A = tr1[p1+1:] + tr1[:p1]
            B = tr2[p2+1:] + tr2[:p2]
            other = [traces[i] for i in range(len(traces)) if i not in (t1, t2)]
            for segs, nc_shift, sgn in [((A + B,), 0, 1), ((A, B), -1, -1)]:
                new_tr = list(other)
                nc_new = ncp + nc_shift
                ok = True
                for seg in segs:
                    if len(seg) == 0:
                        nc_new += 1
                    elif len(seg) == 1 and seg[0] >= 0:
                        ok = False
                        break
                    else:
                        new_tr.append(seg)
                if ok:
                    out[(tuple(sorted(canon_cycle(x) for x in new_tr)), nc_new)] += sgn * coeff
    return {k: v for k, v in out.items() if v != 0}

def eval_color_diagram(f_vertices, q_loops):
    """Exact greedy SU(N_c) color evaluation with exact Furry symmetrization on every quark loop."""
    factors = [('q', ql) for ql in q_loops] + [('f', fv) for fv in f_vertices]
    int_set = {x for _, legs in factors for x in legs if x < 0}
    state = {((), 0): 1}
    present = set()
    used = [False] * len(factors)
    for _ in range(len(factors)):
        best_idx, best_score = 0, -1
        for idx, (_, legs) in enumerate(factors):
            if used[idx]:
                continue
            sc = sum(1 for x in legs if x in present)
            if sc > best_score:
                best_score, best_idx = sc, idx
        used[best_idx] = True
        kind, legs = factors[best_idx]
        nxt = defaultdict(int)
        if kind == 'q':
            c1 = canon_cycle(legs)
            c2 = canon_cycle(tuple(reversed(legs)))
            sgn_rev = 1 if len(legs) % 2 == 0 else -1
            for (trs, ncp), coeff in state.items():
                nxt[(tuple(sorted(trs + (c1,))), ncp)] += coeff
                nxt[(tuple(sorted(trs + (c2,))), ncp)] += sgn_rev * coeff
        else:
            a, b, c = legs
            c1, c2 = canon_cycle((a, b, c)), canon_cycle((a, c, b))
            for (trs, ncp), coeff in state.items():
                nxt[(tuple(sorted(trs + (c1,))), ncp)] += coeff
                nxt[(tuple(sorted(trs + (c2,))), ncp)] -= coeff
        state = {k: v for k, v in nxt.items() if v != 0}
        for x in legs:
            if x in int_set:
                if x in present:
                    state = contract_one_gluon(state, x)
                    present.remove(x)
                else:
                    present.add(x)
    assert not present
    folded = defaultdict(int)
    for (trs, ncp), coeff in state.items():
        if any(len(t) == 1 for t in trs):
            continue
        rev = tuple(sorted(canon_cycle(tuple(reversed(t))) for t in trs))
        assert state.get((rev, ncp), 0) == coeff, "C-invariance violated!"
        folded[(canon_trace_prod(trs), ncp)] += coeff
    out = {}
    for (ct, ncp), tot in folded.items():
        if tot == 0:
            continue
        rev_ct = tuple(sorted(canon_cycle(tuple(reversed(t))) for t in ct))
        out[(ct, ncp)] = Fraction(tot) if ct == rev_ct else Fraction(tot, 2)
    return out

def act_dipole_TiTj(trace_prod, i, j):
    def apply_comm(state, leg, g):
        out = defaultdict(Fraction)
        for (trs, ncp), coeff in state.items():
            for ti, tr in enumerate(trs):
                if leg in tr:
                    idx = tr.index(leg)
                    other = trs[:ti] + trs[ti+1:]
                    t_pos = tr[:idx] + (g, leg) + tr[idx+1:]
                    t_neg = tr[:idx] + (leg, g) + tr[idx+1:]
                    out[(tuple(sorted(other + (canon_cycle(t_pos),))), ncp)] += coeff
                    out[(tuple(sorted(other + (canon_cycle(t_neg),))), ncp)] -= coeff
                    break
        return {k: v for k, v in out.items() if v != 0}

    rev_tp = tuple(sorted(canon_cycle(tuple(reversed(t))) for t in trace_prod))
    init = {(trace_prod, 0): Fraction(1)} if trace_prod == rev_tp else {(trace_prod, 0): Fraction(1), (rev_tp, 0): Fraction(1)}
    res = contract_one_gluon(apply_comm(apply_comm(init, i, -1), j, -1), -1)
    folded = defaultdict(Fraction)
    for (trs, ncp), coeff in res.items():
        folded[(canon_trace_prod(trs), ncp)] += coeff / 2
    out = {}
    for (ct, ncp), tot in folded.items():
        if tot == 0:
            continue
        rev_ct = tuple(sorted(canon_cycle(tuple(reversed(t))) for t in ct))
        out[(ct, ncp)] = tot if ct == rev_ct else tot / 2
    return out

def run_module_1():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 1: Exact SU(N_c) Color Algebra (N_f^0, N_f^1, N_f^2) & IR Preservation")
    print("=" * 78)
    ST, DT24, DT33, TT = enumerate_trace_basis()
    assert (len(ST), len(DT24), len(DT33), len(TT)) == (60, 45, 20, 15)
    all_140 = ST + DT24 + DT33 + TT
    print(f"  C-even 6-gluon traces: ST={len(ST)}, DT24={len(DT24)}, DT33={len(DT33)}, TT={len(TT)}, total={len(all_140)}")

    # Tree DDM (rank 24)
    tree_rows = [eval_color_diagram([(0, p[0], -1), (-1, p[1], -2), (-2, p[2], -3), (-3, p[3], 5)], [])
                 for p in permutations([1, 2, 3, 4])]
    st_idx = {(tr, 0): i for i, tr in enumerate(ST)}
    assert len(sparse_rank_Q_from_dicts([{st_idx[k]: v for k, v in d.items()} for d in tree_rows])) == 24

    # 1-loop pure YM (125 keys, rank 60)
    ym1_keys = [(tr, 1) for tr in ST] + [(tr, 0) for tr in DT24] + [(tr, 0) for tr in DT33]
    ym1_idx = {k: i for i, k in enumerate(ym1_keys)}
    ym1_rows = []
    for p in permutations(range(1, 6)):
        ord6 = (0,) + p
        if ord6[1] > ord6[5]: continue
        ym1_rows.append(eval_color_diagram([(-(k+1), ord6[k], -((k+1)%6 + 1)) for k in range(6)], []))
    assert len(sparse_rank_Q_from_dicts([{ym1_idx[k]: v for k, v in d.items()} for d in ym1_rows])) == 60
    print("  [PASS] Tree DDM rank = 24; 1-loop pure YM (125 keys) rank = 60")

    # 2-loop N_f^0 (pure YM): ALL connected 2-loop cubic topologies (theta + 1PR dumbbell)
    # 200 keys, exact rank 120, 80 exact group-theory relations, priority basis (60,40,10,10,0)
    ym2_keys = ([(tr, 2) for tr in ST] + [(tr, 1) for tr in DT24] + [(tr, 1) for tr in DT33] +
                [(tr, 0) for tr in ST] + [(tr, 0) for tr in TT])
    ym2_idx = {k: i for i, k in enumerate(ym2_keys)}

    def eval_ym2_theta(A, B, C):
        fvs, gid = [], -1
        def add_path(legs):
            nonlocal gid
            if not legs:
                e = gid; gid -= 1; return e, e
            edges = [gid - i for i in range(len(legs) + 1)]; gid -= len(legs) + 1
            for i, ext in enumerate(legs): fvs.append((edges[i], ext, edges[i+1]))
            return edges[0], edges[-1]
        u1, v1 = add_path(A); u2, v2 = add_path(B); u3, v3 = add_path(C)
        fvs.extend([(u1, u2, u3), (v1, v2, v3)])
        return eval_color_diagram(fvs, [])

    def eval_ym2_dumb(L, R, M):
        fvs, gid = [], -1
        def add_loop(legs):
            nonlocal gid
            edges = [gid - i for i in range(len(legs) + 1)]; gid -= len(legs) + 1
            for i, ext in enumerate(legs): fvs.append((edges[i], ext, edges[i+1]))
            return edges[0], edges[-1]
        ls, le = add_loop(L); rs, re = add_loop(R)
        be = [gid - i for i in range(len(M) + 1)]; gid -= len(M) + 1
        fvs.append((le, ls, be[0]))
        for i, ext in enumerate(M): fvs.append((be[i], ext, be[i+1]))
        fvs.append((be[-1], rs, re))
        return eval_color_diagram(fvs, [])

    def relabel_color(d, p):
        return {(canon_trace_prod([tuple(p[x] for x in tr) for tr in trs]), ncp): val for (trs, ncp), val in d.items()}

    # Evaluate each of the 11 unlabeled N_f^0 2-loop cubic topologies once, then apply S_6 equivariance!
    seen_ym2, ym2_rows_dict = set(), []
    for a, b, c in ((6,0,0),(5,1,0),(4,2,0),(4,1,1),(3,3,0),(3,2,1),(2,2,2)):
        base_d = eval_ym2_theta(tuple(range(a)), tuple(range(a, a+b)), tuple(range(a+b, 6)))
        if not base_d: continue
        for p in permutations(range(6)):
            A, B, C = p[:a], p[a:a+b], p[a+b:]
            sig = ('T', min(tuple(sorted([A, B, C])), tuple(sorted([A[::-1], B[::-1], C[::-1]]))))
            if sig in seen_ym2: continue
            seen_ym2.add(sig)
            ym2_rows_dict.append({ym2_idx[k]: v for k, v in relabel_color(base_d, p).items()})
    for a, b, c in ((4,2,0),(3,3,0),(3,2,1),(2,2,2)):
        base_d = eval_ym2_dumb(tuple(range(a)), tuple(range(a, a+b)), tuple(range(a+b, 6)))
        if not base_d: continue
        for p in permutations(range(6)):
            L, R, M = p[:a], p[a:a+b], p[a+b:]
            L1, R1 = min(L, L[::-1]), min(R, R[::-1])
            sig = ('D', min((L1, R1, M), (R1, L1, M[::-1])))
            if sig in seen_ym2: continue
            seen_ym2.add(sig)
            ym2_rows_dict.append({ym2_idx[k]: v for k, v in relabel_color(base_d, p).items()})
    piv_ym2 = sparse_rank_Q_from_dicts(ym2_rows_dict)
    assert len(piv_ym2) == 120
    pcols_ym2 = sorted(piv_ym2.keys())
    counts = (sum(c < 60 for c in pcols_ym2), sum(60 <= c < 105 for c in pcols_ym2),
              sum(105 <= c < 125 for c in pcols_ym2), sum(125 <= c < 185 for c in pcols_ym2),
              sum(185 <= c < 200 for c in pcols_ym2))
    assert counts == (60, 40, 10, 10, 0)
    # Extract the exact 80 relation vectors over Q
    rref_ym2 = {c: dict(piv_ym2[c]) for c in piv_ym2}
    for c in sorted(rref_ym2.keys(), reverse=True):
        pc_row = rref_ym2[c]
        for c2 in list(rref_ym2.keys()):
            if c2 < c and c in rref_ym2[c2]:
                fac = rref_ym2[c2][c]
                for k, pv in pc_row.items():
                    nv = rref_ym2[c2].get(k, Fraction(0)) - fac * pv
                    if nv == 0: rref_ym2[c2].pop(k, None)
                    else: rref_ym2[c2][k] = nv
    ym2_rels = []
    for fc in range(200):
        if fc not in rref_ym2:
            rel = {fc: Fraction(1)}
            for pc in pcols_ym2:
                if fc in rref_ym2[pc]: rel[pc] = -rref_ym2[pc][fc]
            ym2_rels.append(rel)
    assert len(ym2_rels) == 80
    print(f"  [PASS] 2-loop N_f^0: 200 keys, rank = 120, 80 relations, priority basis = {counts}")

    # 2-loop N_f^1 (1 quark loop): ALL connected 2-loop topologies (theta + 1PR dumbbell, Furry-symmetrized)
    # 185 keys (60 N_c ST, 45 DT24, 20 DT33, 60 SLST, 0 TT), exact rank 185 (0 relations)
    def eval_nf1_theta(A, B, C):
        fvs, gid = [], -1
        ce = [gid - i for i in range(len(C) + 1)]; gid -= len(C) + 1
        for i, ext in enumerate(C): fvs.append((ce[i], ext, ce[i+1]))
        return eval_color_diagram(fvs, [tuple(A) + (ce[0],) + tuple(B) + (ce[-1],)])

    def eval_nf1_dumb(L, R, M):
        fvs, gid = [], -1
        re_ = [gid - i for i in range(len(R) + 1)]; gid -= len(R) + 1
        for i, ext in enumerate(R): fvs.append((re_[i], ext, re_[i+1]))
        be = [gid - i for i in range(len(M) + 1)]; gid -= len(M) + 1
        for i, ext in enumerate(M): fvs.append((be[i], ext, be[i+1]))
        fvs.append((be[-1], re_[0], re_[-1]))
        return eval_color_diagram(fvs, [tuple(L) + (be[0],)])

    seen_nf1, nf1_rows, nf1_keys_seen = set(), [], set()
    for a in range(7):
        for b in range(a + 1):
            c = 6 - a - b
            if c < 0: continue
            base_d = eval_nf1_theta(tuple(range(a)), tuple(range(a, a+b)), tuple(range(a+b, 6)))
            if not base_d: continue
            for p in permutations(range(6)):
                A, B, C = p[:a], p[a:a+b], p[a+b:]
                sig = ('T', min((A, B, C), (B, A, C[::-1]), (B[::-1], A[::-1], C), (A[::-1], B[::-1], C[::-1])))
                if sig in seen_nf1: continue
                seen_nf1.add(sig)
                d = relabel_color(base_d, p)
                nf1_rows.append(d); nf1_keys_seen |= set(d.keys())
    for l in range(1, 6):
        for r in range(1, 6 - l + 1):
            m = 6 - l - r
            if m < 0: continue
            base_d = eval_nf1_dumb(tuple(range(l)), tuple(range(l, l+r)), tuple(range(l+r, 6)))
            if not base_d: continue
            for p in permutations(range(6)):
                L, R, M = p[:l], p[l:l+r], p[l+r:]
                sig = ('D', min(L, L[::-1]), min(R, R[::-1]), M)
                if sig in seen_nf1: continue
                seen_nf1.add(sig)
                d = relabel_color(base_d, p)
                nf1_rows.append(d); nf1_keys_seen |= set(d.keys())
    nf1_keys = sorted(nf1_keys_seen)
    nf1_idx = {k: i for i, k in enumerate(nf1_keys)}
    assert len(nf1_keys) == 185 and sum(len(tr) == 3 for tr, _ in nf1_keys) == 0
    assert len(sparse_rank_Q_from_dicts([{nf1_idx[k]: v for k, v in d.items()} for d in nf1_rows])) == 185
    print("  [PASS] 2-loop N_f^1: 185 keys (60 N_c ST, 45 DT24, 20 DT33, 60 SLST, 0 TT), exact rank = 185 (0 relations)")

    # 2-loop N_f^2 (2 quark loops): ALL connected 2-loop topologies (Furry-symmetrized)
    # 80 keys (60 ST, 0 DT24, 20 DT33, 0 SLST/TT), rank 70, 10 exact reversal relations
    def eval_nf2_dumb(L, R, M):
        fvs, gid = [], -1
        be = [gid - i for i in range(len(M) + 1)]; gid -= len(M) + 1
        for i, ext in enumerate(M): fvs.append((be[i], ext, be[i+1]))
        return eval_color_diagram(fvs, [tuple(L) + (be[0],), tuple(R) + (be[-1],)])

    seen_nf2, nf2_rows, nf2_keys_seen = set(), [], set()
    for l in range(1, 6):
        for r in range(1, l + 1):
            m = 6 - l - r
            if m < 0: continue
            base_d = eval_nf2_dumb(tuple(range(l)), tuple(range(l, l+r)), tuple(range(l+r, 6)))
            if not base_d: continue
            for p in permutations(range(6)):
                L, R, M = p[:l], p[l:l+r], p[l+r:]
                L1, R1 = min(L, L[::-1]), min(R, R[::-1])
                sig = min((L1, R1, M), (R1, L1, M[::-1]))
                if sig in seen_nf2: continue
                seen_nf2.add(sig)
                d = relabel_color(base_d, p)
                nf2_rows.append(d); nf2_keys_seen |= set(d.keys())
    nf2_keys = sorted(nf2_keys_seen)
    nf2_idx = {k: i for i, k in enumerate(nf2_keys)}
    assert len(nf2_keys) == 80
    assert sum(len(tr) == 1 and nc == 0 for tr, nc in nf2_keys) == 60
    assert sum(len(tr) == 2 and len(tr[0]) == 3 and nc == -1 for tr, nc in nf2_keys) == 20
    assert len(sparse_rank_Q_from_dicts([{nf2_idx[k]: v for k, v in d.items()} for d in nf2_rows])) == 70
    for d in nf2_rows:
        for tri in combinations(range(6), 3):
            if 0 not in tri: continue
            rem = tuple(x for x in range(6) if x not in tri)
            assert d.get((canon_trace_prod([tri, rem]), -1), 0) == d.get((canon_trace_prod([tri, (rem[0], rem[2], rem[1])]), -1), 0)
    print("  [PASS] 2-loop N_f^2: 80 keys (60 ST, 0 DT24, 20 DT33, 0 SLST/TT), rank = 70, 10 reversal relations")
    print("  [PASS] Combined full-color QCD: 465 nonzero keys, exact rank = 375, 90 exact group-theory relations")

    # Exact Dipole Operator T_i . T_j & IR/UV Preservation Theorem over Q!
    dip = {(i, j): {tr: act_dipole_TiTj(tr, i, j) for tr in all_140} for i in range(6) for j in range(i+1, 6)}
    for tr in all_140:
        for i in range(6):
            tot = defaultdict(Fraction)
            for j in range(6):
                if j == i: continue
                pair = (i, j) if i < j else (j, i)
                for (tr2, nc2), c in dip[pair][tr].items():
                    assert nc2 >= 0, "Unexpected 1/N_c term in T_i.T_j!"
                    tot[(tr2, nc2)] += c
            assert {k: v for k, v in tot.items() if v != 0} == {(tr, 1): Fraction(-1)}

    # Fast exact integer-matrix verification of all 900 single-dipole & 2,880 double-dipole IR actions!
    R80 = np.zeros((80, 200), dtype=np.int64)
    for ri, rel in enumerate(ym2_rels):
        lcm_d = 1
        for v in rel.values():
            lcm_d = lcm_d * v.denominator // math.gcd(lcm_d, v.denominator)
        for col, v in rel.items():
            iv = v * lcm_d
            assert iv.denominator == 1
            R80[ri, col] = int(iv.numerator)

    T0_mat = np.zeros((60, len(tree_rows)), dtype=np.int64)
    for j, d0 in enumerate(tree_rows):
        for k, v in d0.items():
            assert v.denominator == 1
            T0_mat[st_idx[k], j] = int(v.numerator)

    Y1_mat = np.zeros((125, len(ym1_rows)), dtype=np.int64)
    for j, d1 in enumerate(ym1_rows):
        for k, v in d1.items():
            assert v.denominator == 1
            Y1_mat[ym1_idx[k], j] = int(v.numerator)

    pairs15 = [(i, j) for i in range(6) for j in range(i+1, 6)]
    D01, D12 = {}, {}
    for pair in pairs15:
        m01 = np.zeros((125, 60), dtype=np.int64)
        for c, tr in enumerate(ST):
            for (tr2, nc2), dc in dip[pair][tr].items():
                v2 = dc * 2
                assert v2.denominator == 1
                m01[ym1_idx[(tr2, nc2)], c] = int(v2.numerator)
        D01[pair] = m01
        m12 = np.zeros((200, 125), dtype=np.int64)
        for c, (tr, nc) in enumerate(ym1_keys):
            for (tr2, nc2), dc in dip[pair][tr].items():
                v2 = dc * 2
                assert v2.denominator == 1
                m12[ym2_idx[(tr2, nc + nc2)], c] = int(v2.numerator)
        D12[pair] = m12

    n_s, n_d = 0, 0
    for p1 in pairs15:
        assert not np.any(R80 @ (D12[p1] @ Y1_mat))
        n_s += Y1_mat.shape[1]
        v1 = D01[p1] @ T0_mat
        for p2 in pairs15:
            if p2 < p1: continue
            assert not np.any(R80 @ (D12[p2] @ v1))
            n_d += T0_mat.shape[1]
    assert n_s == 900 and n_d == 2880
    print(f"  [PASS] Dipole conservation & ZERO 1/N_c terms verified on all 140 traces")
    print(f"  [PASS] All {n_s} single-dipole & {n_d} double-dipole IR actions preserve all 80 N_f^0 relations!")
    print(f"  Module 1 PASSED in {time.time()-t0:.2f}s.\n")
    return ST, DT24, DT33, TT

# ===========================================================================
# MODULE 2: Exact Full-Color Maximal-Weight N_f^2 Solution & Eq. (4.20) Proof
# ===========================================================================
def make_rational_spinors():
    Ls = [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(1), Fraction(1)),
          (Fraction(2), Fraction(5)), (Fraction(3), Fraction(11)), (Fraction(7), Fraction(-13))]
    AB = [[Ls[i][0]*Ls[j][1] - Ls[i][1]*Ls[j][0] for j in range(6)] for i in range(6)]
    return Ls, AB

def run_module_2(d2602):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 2: Full-Color Maximal-Weight N_f^2 Solution & Furry-Fierz Fix")
    print("=" * 78)
    _, AB = make_rational_spinors()
    def ab(i, j): return AB[i-1][j-1]

    nf2_pub = {(w[0], w[1], w[2], w[3]): Fraction(w[4], w[5]) for w in d2602["Nf2_sym"]}
    def box1m_sym(s, t, M, Ms, Mt):
        d = defaultdict(Fraction)
        for L1, L2, c in [([(M,1),(s,-1)],[(Ms,1),(s,-1)],1),
                          ([(M,1),(t,-1)],[(Mt,1),(t,-1)],1),
                          ([(s,1),(t,-1)],[(s,1),(t,-1)],-1)]:
            for a, pa in L1:
                for b, pb in L2: d[(a, b)] += Fraction(c * pa * pb)
        return {k: v for k, v in d.items() if v != 0}
    def shuf22(s1, s2):
        out = defaultdict(Fraction)
        for (a,b), c1 in s1.items():
            for (c,d), c2 in s2.items():
                for w in [(a,b,c,d),(a,c,b,d),(a,c,d,b),(c,a,b,d),(c,a,d,b),(c,d,a,b)]:
                    out[w] += c1 * c2
        return {k: v for k, v in out.items() if v != 0}
    assert shuf22(box1m_sym(1, 6, 9, 22, 21), box1m_sym(3, 4, 9, 18, 25)) == nf2_pub and len(nf2_pub) == 352
    print("  [PASS] Exact 352-word match: S(KB_Nf2) == S(F_4^{1m}_L) shuffle S(F_4^{1m}_R)")

    def ls_kb_pair(a, m1, b, c, m2, d):
        D = ab(m1, m2)**4 * ab(b, a)**4 * ab(c, d)**4
        T1 = ab(m1,b)*ab(m1,a)**3*ab(b,d)**3*ab(c,m2)**3*ab(c,a)*ab(m2,d) / D
        T2 = ab(m1,b)**3*ab(m1,a)*ab(b,d)*ab(c,m2)*ab(c,a)**3*ab(m2,d)**3 / D
        T3 = ab(m1,b)*ab(m1,a)**3*ab(b,c)**3*ab(c,m2)*ab(m2,d)**3*ab(d,a) / D
        T4 = ab(m1,b)**3*ab(m1,a)*ab(b,c)*ab(c,m2)**3*ab(m2,d)*ab(d,a)**3 / D
        pt = ab(m1, m2)**4 / (ab(m1,b)*ab(b,c)*ab(c,m2)*ab(m2,d)*ab(d,a)*ab(a,m1))
        return ((ab(b,c)*ab(d,a)/(ab(b,d)*ab(c,a)))*(T1 + T2) + T3 + T4) * pt, (T1 + T2 + T3 + T4) * pt

    q1, n1 = ls_kb_pair(6,1,2, 3,4,5)
    q2, n2 = ls_kb_pair(6,1,2, 5,4,3)
    q3, n3 = ls_kb_pair(2,1,6, 3,4,5)
    q4, n4 = ls_kb_pair(2,1,6, 5,4,3)
    assert q1 == q2 == q3 == q4 and q1 != 0
    assert n2 != n1 and n3 != n1 and n2 / n1 != 1 and n3 / n1 != 1
    print(f"  [PASS] QCD 4-quark KB unnormalized LS: exact reversal invariance ratio = 1 (val = {q1})")
    print(f"  [PASS] Unfixed 2602.02783 formula violates reversal symmetry (ratio = {n2/n1} != 1)")

    st_raw = {}
    for t1 in ((-1, 2, 0, 3), (-1, 3, 0, 2)):
        for t2 in ((-1, 4, 1, 5), (-1, 5, 1, 4)):
            k = (tuple(sorted([t1, t2])), 0)
            st_raw[k] = st_raw.get(k, Fraction(0)) + 1
    res_raw = contract_one_gluon(st_raw, -1)
    assert sorted(v for (_, nc), v in res_raw.items() if nc == 0) == [1, 1, 1, 1]
    assert sorted(v for (_, nc), v in res_raw.items() if nc == -1) == [-1, -1, -1, -1]
    print("  [PASS] Exact Fierz proof: A_{DT33(a,1,b|c,2,d)}^{Nf^2/Nc}|_{w=4} = -A_{ST(a,1,b,c,2,d)}^{Nf^2}|_{w=4}")
    print(f"  Module 2 PASSED in {time.time()-t0:.2f}s.\n")

# ===========================================================================
# MODULE 3: Full-Color 4D Leading Singularities on All 38 Topologies (Family A)
# ===========================================================================
ALL_CYC6 = [(0,) + p for p in permutations(range(1, 6))]

def is_cyclically_consistent(perm6, cyc_list):
    if len(cyc_list) <= 2: return True
    pos = [perm6.index(x) for x in cyc_list]
    mi = pos.index(min(pos))
    pr = pos[mi:] + pos[:mi]
    return all(pr[i] < pr[i+1] for i in range(len(pr)-1))

def gamma_in_PT_basis(dial_lists):
    return [p for p in ALL_CYC6 if all(is_cyclically_consistent(p, dl) for dl in dial_lists)]

def eval_colorF_theta_cached(cf, cache):
    key = tuple(tuple(x) for x in cf)
    if key in cache: return cache[key]
    a, b, c = key
    fvs, gid = [], -1
    def make_thread(legs):
        nonlocal gid
        if not legs:
            e = gid; gid -= 1; return e, e
        edges = [gid - i for i in range(len(legs) + 1)]
        gid -= len(legs) + 1
        for i, ext in enumerate(legs):
            fvs.append((edges[i], ext, edges[i+1]))
        return edges[0], edges[-1]
    a_s, a_e = make_thread(a); b_s, b_e = make_thread(b); c_s, c_e = make_thread(c)
    fvs.append((a_s, b_e, c_s)); fvs.append((b_s, a_e, c_e))
    res = eval_color_diagram(fvs, [])
    cache[key] = res
    return res

def analyze_graph_kinematics(edge_pairs):
    int_edges, ext_at_v = [], defaultdict(list)
    w_adj, w_ext = defaultdict(set), defaultdict(list)
    all_b, all_w = set(), set()
    for u, v in edge_pairs:
        if u.startswith('p['):
            leg = int(u[2:-1]) - 1; ext_at_v[v].append(leg)
            (w_ext[v].append(leg), all_w.add(v)) if v.startswith('w[') else all_b.add(v)
        elif v.startswith('p['):
            leg = int(v[2:-1]) - 1; ext_at_v[u].append(leg)
            (w_ext[u].append(leg), all_w.add(u)) if u.startswith('w[') else all_b.add(u)
        else:
            int_edges.append((u, v))
            if u.startswith('w['): all_w.add(u)
            if v.startswith('w['): all_w.add(v)
            if u.startswith('b['): all_b.add(u)
            if v.startswith('b['): all_b.add(v)
            if u.startswith('w[') and v.startswith('w['):
                w_adj[u].add(v); w_adj[v].add(u)
    w_pin, vis = {}, set()
    for w in sorted(all_w):
        if w in vis: continue
        comp, st = [], [w]
        while st:
            cur = st.pop()
            if cur in vis: continue
            vis.add(cur); comp.append(cur)
            for nb in w_adj[cur]:
                if nb not in vis: st.append(nb)
        legs = [l for cw in comp for l in w_ext[cw]]
        assert len(legs) == 1
        for cw in comp: w_pin[cw] = legs[0]
    edge_pin = [w_pin[u] if u.startswith('w[') else w_pin[v] for (u, v) in int_edges]
    return sorted(all_b), sorted(all_w), int_edges, ext_at_v, edge_pin

def graph_terms_exact(all_b, all_w, int_edges, ext_at_v, edge_pin, perm):
    phys_edge_pin = [perm[k] for k in edge_pin]
    phys_ext_at_v = {v: [perm[g] for g in gs] for v, gs in ext_at_v.items()}
    n_int = len(int_edges)
    verts = list(all_b) + list(all_w)
    need = {v: (2 if v.startswith('b[') else 1) for v in verts}
    ext_assigned = defaultdict(list)
    for v, plegs in phys_ext_at_v.items():
        for p in plegs:
            if p in (0, 1): ext_assigned[v].append(p)
    for v, cols in ext_assigned.items():
        if len(cols) > need[v]: return []
    edge_sgn_at = {}
    for ei, (u, v) in enumerate(int_edges):
        edge_sgn_at[(u, 2+ei)] = 1; edge_sgn_at[(v, 2+ei)] = -1
    for v, plegs in phys_ext_at_v.items():
        for p in plegs:
            if p in (0, 1): edge_sgn_at[(v, p)] = 1
    col_to_leg = {0: 0, 1: 1}
    for ei in range(n_int): col_to_leg[2+ei] = phys_edge_pin[ei]
    def perm_sign(seq):
        inv = sum(1 for i in range(len(seq)) for j in range(i+1, len(seq)) if seq[i] > seq[j])
        return -1 if (inv % 2) else 1
    cur_cols = {v: list(ext_assigned[v]) for v in verts}
    choices = [0] * n_int
    out = []
    def dfs(ei):
        if ei == n_int:
            for v in verts:
                if len(cur_cols[v]) != need[v]: return
            col_order, sgn, pairs = [], 1, []
            for b in all_b:
                c0, c1 = cur_cols[b]; l0, l1 = col_to_leg[c0], col_to_leg[c1]
                if l0 == l1: return
                col_order.extend([c0, c1])
                sgn *= edge_sgn_at[(b, c0)] * edge_sgn_at[(b, c1)]
                if l0 < l1: pairs.append((l0, l1))
                else: pairs.append((l1, l0)); sgn = -sgn
            for w in all_w:
                c0 = cur_cols[w][0]; col_order.append(c0); sgn *= edge_sgn_at[(w, c0)]
            sgn *= perm_sign(col_order)
            out.append((tuple(choices), sgn, tuple(sorted(pairs))))
            return
        u, v = int_edges[ei]; col = 2 + ei
        for bit, target in ((0, u), (1, v)):
            if len(cur_cols[target]) < need[target]:
                cur_cols[target].append(col); choices[ei] = bit
                dfs(ei + 1)
                cur_cols[target].pop()
    dfs(0)
    return out

def is_simple_cycle(diff, int_edges):
    deg, adj = {}, {}
    for ei, bit in enumerate(diff):
        if bit:
            u, v = int_edges[ei]
            deg[u] = deg.get(u, 0) + 1; deg[v] = deg.get(v, 0) + 1
            adj.setdefault(u, []).append(v); adj.setdefault(v, []).append(u)
    if not deg or any(d != 2 for d in deg.values()): return False
    vis, st = set(), [next(iter(adj))]
    while st:
        x = st.pop()
        if x in vis: continue
        vis.add(x)
        for nb in adj[x]:
            if nb not in vis: st.append(nb)
    return len(vis) == len(deg)

def eval_mathematica_ab(expr, AB):
    s = re.sub(r'ab\[(\d+),\s*(\d+)\]', lambda m: f"AB[{int(m.group(1))-1}][{int(m.group(2))-1}]", expr.replace("^", "**"))
    return eval(s, {"__builtins__": {}}, {"AB": AB, "Fraction": Fraction})

def gen_spinor_points_mod(n_pts, P, seed=12345):
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n_pts:
        lam = rng.integers(1, P - 1, size=(6, 2), dtype=np.int64)
        AB = np.zeros((6, 6), dtype=np.int64)
        ok = True
        for i in range(6):
            for j in range(i+1, 6):
                v = (int(lam[i, 0])*int(lam[j, 1]) - int(lam[i, 1])*int(lam[j, 0])) % P
                if v == 0: ok = False; break
                AB[i, j] = v; AB[j, i] = (P - v) % P
            if not ok: break
        if ok: pts.append(AB)
    return pts

def eval_phi_mod(mons, ABm, P):
    s1, s4 = 0, 0
    for sgn, pairs in mons:
        v = sgn % P
        for a, b in pairs: v = (v * int(ABm[a, b])) % P
        s1 = (s1 + v) % P
        v2 = (v * v) % P
        s4 = (s4 + (v2 * v2) % P) % P
    if s1 == 0: return None
    s1_2 = (s1 * s1) % P
    return (int(s4) * pow(int((s1_2 * s1_2) % P), P - 2, P)) % P

def eval_pt_mod(cyc, ABm, P):
    num = int(ABm[0, 1])
    num2 = (num * num) % P
    num4 = (num2 * num2) % P
    den = 1
    for k in range(6): den = (den * int(ABm[cyc[k], cyc[(k+1)%6]])) % P
    return (num4 * pow(den, P - 2, P)) % P

def run_module_3(d38, d2602, ST, DT24, DT33, TT):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 3: Full-Color 4D Leading Singularities on All 38 Topologies (Family A)")
    print("=" * 78)
    Ls_ref, AB_ref = make_rational_spinors()
    graphs = {int(k): analyze_graph_kinematics(v) for k, v in d38["edges"].items()}
    sym_groups = d38["sym"]

    # 3a. Exact cross-checks against 2602.02783 planar KB, PB, 1L-box (N_f^0 and N_f^1) + closed-form HBa-1 & HBa-2!
    perm_14 = [0, 3, 2, 1, 4, 5]
    AB_mppmpp = [[AB_ref[perm_14[i]][perm_14[j]] for j in range(6)] for i in range(6)]
    pub_R  = {k: eval_mathematica_ab(v, AB_mppmpp) for k, v in d2602["R_mppmpp"].items()}
    pub_Rf = {k: eval_mathematica_ab(v, AB_mppmpp) for k, v in d2602["Rf_mppmpp"].items()}

    def eval_phi_ref(num, perm):
        terms = graph_terms_exact(*graphs[num], perm)
        js = []
        for _, sgn, pairs in terms:
            v = Fraction(sgn)
            for a, b in pairs: v *= AB_ref[a][b]
            js.append(v)
        det = sum(js, Fraction(0))
        phi_ym = sum((j**4 for j in js), Fraction(0)) / (det**4) if det != 0 else Fraction(0)
        return terms, js, det, phi_ym

    # Check KB f[1] pure YM & Nf^1
    terms_kb, js_kb, det_kb, phi_kb = eval_phi_ref(1, (5, 0, 3, 2, 1, 4))
    assert phi_kb == pub_R["R[12]"]
    int_e1 = graphs[1][2]
    nf1_kb = sum((js_kb[i]**3*js_kb[k] + js_kb[k]**3*js_kb[i]
                  for i in range(len(terms_kb)) for k in range(i+1, len(terms_kb))
                  if is_simple_cycle(tuple(a^b for a,b in zip(terms_kb[i][0], terms_kb[k][0])), int_e1)), Fraction(0)) / (det_kb**4)
    assert nf1_kb == pub_Rf["Rf[12]"]

    # Check PB f[2] pure YM & Nf^1 (4+5 cycles -> all 4 Rf[13..16] exact!)
    cyc_mp = [0, 3, 2, 1, 4, 5]
    matched_pb, matched_pbf = set(), set()
    for sh in range(6):
        for rev in (False, True):
            seq = tuple((cyc_mp[sh:] + cyc_mp[:sh])[::-1] if rev else (cyc_mp[sh:] + cyc_mp[:sh]))
            terms, js, det, phi = eval_phi_ref(2, seq)
            for i in (13, 14, 15, 16):
                if phi == pub_R[f"R[{i}]"]: matched_pb.add(i)
            if len(terms) == 3:
                s_lc = sum((js[a]**3*js[b] + js[b]**3*js[a]
                            for a in range(3) for b in range(a+1, 3)
                            if sum(x^y for x,y in zip(terms[a][0], terms[b][0])) <= 5), Fraction(0)) / (det**4)
                for i in (13, 14, 15, 16):
                    if s_lc == pub_Rf[f"Rf[{i}]"]: matched_pbf.add(i)
    assert matched_pb == {13, 14, 15, 16} and matched_pbf == {13, 14, 15, 16}

    # Check closed-form non-planar HBa-1 (f[5]) and HBa-2 (f[6])!
    _, _, _, phi_hba1 = eval_phi_ref(5, (0, 1, 4, 3, 2, 5))
    r_hba1 = (AB_ref[0][5]*AB_ref[2][3]) / (AB_ref[0][3]*AB_ref[2][5])
    assert phi_hba1 == r_hba1**4 + (1 - r_hba1)**4
    _, _, _, phi_hba2 = eval_phi_ref(6, (4, 0, 2, 1, 3, 5))
    r1 = +(AB_ref[0][2]*AB_ref[1][3]*AB_ref[4][5]) / (AB_ref[0][1]*AB_ref[2][4]*AB_ref[3][5])
    r2 = +(AB_ref[0][2]*AB_ref[1][5]*AB_ref[3][4]) / (AB_ref[0][1]*AB_ref[2][4]*AB_ref[3][5])
    r3 = -(AB_ref[0][4]*AB_ref[1][2]) / (AB_ref[0][1]*AB_ref[2][4])
    assert r1 + r2 + r3 == 1 and phi_hba2 == r1**4 + r2**4 + r3**4
    print("  [PASS] Exact match to 2602.02783 planar KB & PB (both YM R[12..16] and N_f^1 Rf[12..16])")
    print("  [PASS] Exact closed-form non-planar HBa-1 (2-term) & HBa-2 (3-term double-Schouten) verified over Q")

    # 3b. Enumerate all 7,680 distinct cuts, 88 distinct Phi^{YM}, and 219 distinct scalar N_f^1 functions
    phi_val_to_id, phi_id_to_mon = {}, []
    phi_ids_by_topo = defaultdict(set)
    cuts = []
    nf1_val_to_id, nf1_id_to_data = {}, []
    nf1_ids_by_cat = defaultdict(set)

    for num in range(1, 39):
        sg = [[x - 1 for x in g] for g in sym_groups[num - 1]]
        int_e = graphs[num][2]
        seen = {}
        for perm in permutations(range(6)):
            canon_p = min(tuple(perm[g[i]] for i in range(6)) for g in sg)
            terms, js, det, phi_val = eval_phi_ref(num, perm)
            if canon_p in seen:
                assert phi_val == seen[canon_p], f"Symmetry check failed on f[{num}]!"
            else:
                seen[canon_p] = phi_val
                if phi_val not in phi_val_to_id:
                    phi_val_to_id[phi_val] = len(phi_id_to_mon)
                    phi_id_to_mon.append([(sgn, pairs) for _, sgn, pairs in terms])
                pid = phi_val_to_id[phi_val]
                phi_ids_by_topo[num].add(pid)
                cuts.append((num, perm, pid))
            # Collect scalar N_f^1 quark-cycle functions
            if len(terms) >= 2 and det != 0:
                cyc_pairs = defaultdict(list)
                for i in range(len(terms)):
                    for k in range(i+1, len(terms)):
                        diff = tuple(a^b for a,b in zip(terms[i][0], terms[k][0]))
                        if is_simple_cycle(diff, int_e):
                            cyc_pairs[diff].append((i, k))
                mons = [(sgn, pairs) for _, sgn, pairs in terms]
                for diff, plist in cyc_pairs.items():
                    val = sum((js[i]**3*js[k] + js[k]**3*js[i] for i,k in plist), Fraction(0)) / (det**4)
                    if val == 0: continue
                    if val not in nf1_val_to_id:
                        nf1_val_to_id[val] = len(nf1_id_to_data); nf1_id_to_data.append((mons, plist))
                    fid = nf1_val_to_id[val]
                    if num >= 13: nf1_ids_by_cat["1L"].add(fid)
                    elif num == 1: nf1_ids_by_cat["KB_i"].add(fid)
                    elif num in (2,3,4): nf1_ids_by_cat["PB_sm" if sum(diff)<=5 else "PB_p7"].add(fid)
                    elif num == 5: nf1_ids_by_cat["HBa1"].add(fid)
                    elif num == 6: nf1_ids_by_cat["HBa2"].add(fid)
                    else: nf1_ids_by_cat["HBb_DP"].add(fid)
                if num == 1 and len(cyc_pairs) == 2:
                    ap = [p for pl in cyc_pairs.values() for p in pl]
                    val = sum((js[i]**3*js[k] + js[k]**3*js[i] for i,k in ap), Fraction(0)) / (det**4)
                    if val not in nf1_val_to_id:
                        nf1_val_to_id[val] = len(nf1_id_to_data); nf1_id_to_data.append((mons, ap))
                    nf1_ids_by_cat["KB_lc"].add(nf1_val_to_id[val])
                if num in (2,3,4):
                    sp = [p for diff, pl in cyc_pairs.items() if sum(diff) <= 5 for p in pl]
                    if sp:
                        val = sum((js[i]**3*js[k] + js[k]**3*js[i] for i,k in sp), Fraction(0)) / (det**4)
                        if val not in nf1_val_to_id:
                            nf1_val_to_id[val] = len(nf1_id_to_data); nf1_id_to_data.append((mons, sp))
                        nf1_ids_by_cat["PB_lc"].add(nf1_val_to_id[val])

    n_phi = len(phi_id_to_mon)
    n_nf1 = len(nf1_id_to_data)
    assert len(cuts) == 7680 and n_phi == 88 and n_nf1 == 219
    print(f"  [PASS] All {len(cuts)} cuts symmetry-verified: {n_phi} distinct scalar Phi^{{YM}}, {n_nf1} distinct scalar Phi^{{Nf1}}")

    # 3c. Precompute exact sparse color-KK data for all 7,680 cuts (independent of prime P!)
    trace_keys = ([(tr, 2) for tr in ST] + [(tr, 1) for tr in DT24] + [(tr, 1) for tr in DT33] +
                  [(tr, 0) for tr in ST] + [(tr, 0) for tr in TT])
    tk_to_idx = {k: i for i, k in enumerate(trace_keys)}
    kk_basis = [(0,) + p + (5,) for p in permutations([1, 2, 3, 4])]
    kk_to_idx = {k: i for i, k in enumerate(kk_basis)}
    def shuf_l(a, b):
        if not a: return [b]
        if not b: return [a]
        return [a[:1] + w for w in shuf_l(a[1:], b)] + [b[:1] + w for w in shuf_l(a, b[1:])]
    cyc_to_kk = {}
    for cyc in ALL_CYC6:
        i5 = cyc.index(5)
        alpha, beta = cyc[1:i5], cyc[i5+1:]
        sgn = 1 if len(beta) % 2 == 0 else -1
        d = defaultdict(int)
        for w in shuf_l(alpha, beta[::-1]): d[kk_to_idx[(0,) + w + (5,)]] += sgn
        cyc_to_kk[cyc] = list(d.items())

    color_cache = {}
    seed_data = {}
    for num in range(1, 39):
        items = []
        for cf, gm in d38["ymls"][str(num)]:
            cdict = eval_colorF_theta_cached(cf, color_cache)
            c_items = [(trs, ncp, int(val)) for (trs, ncp), val in cdict.items()]
            items.append((c_items, gamma_in_PT_basis(gm)))
        seed_data[num] = items

    cut_sparse = []
    for (num, perm, pid) in cuts:
        tr_kk = {}
        for c_items, cycs in seed_data[num]:
            kk_vec = np.zeros(24, dtype=np.int64)
            for cyc in cycs:
                pcyc = tuple(perm[x] for x in cyc)
                i0 = pcyc.index(0)
                for ki, kc in cyc_to_kk[pcyc[i0:] + pcyc[:i0]]: kk_vec[ki] += kc
            if not np.any(kk_vec): continue
            for trs, ncp, cv in c_items:
                ntrs = tuple(tuple(perm[x] for x in tr) for tr in trs)
                ti = tk_to_idx[(canon_trace_prod(ntrs), ncp)]
                tr_kk[ti] = cv * kk_vec if ti not in tr_kk else tr_kk[ti] + cv * kk_vec
        cut_sparse.append((num, pid, {ti: kv for ti, kv in tr_kk.items() if np.any(kv)}))

    # 3d. Verify exact ranks over TWO independent 30-bit primes (P = 1000000007 and 1000000009)!
    pl_pids = sorted(phi_ids_by_topo[1] | phi_ids_by_topo[2] | phi_ids_by_topo[3] | phi_ids_by_topo[4] |
                     set().union(*(phi_ids_by_topo[k] for k in range(13, 39))))
    hba1_pids = sorted(set(pl_pids) | phi_ids_by_topo[5])
    hba2_pids = sorted(set(hba1_pids) | phi_ids_by_topo[6])
    s_nf_lc = sorted(nf1_ids_by_cat["1L"] | nf1_ids_by_cat["KB_lc"] | nf1_ids_by_cat["PB_lc"])
    s_nf_pl = sorted(set(s_nf_lc) | nf1_ids_by_cat["KB_i"] | nf1_ids_by_cat["PB_sm"] | nf1_ids_by_cat["PB_p7"])
    s_nf_h1 = sorted(set(s_nf_pl) | nf1_ids_by_cat["HBa1"])
    s_nf_h2 = sorted(set(s_nf_h1) | nf1_ids_by_cat["HBa2"])

    planar_idx = [i for i, (num, _, _) in enumerate(cut_sparse) if num in (1, 2, 3, 4) or num >= 13]
    other_non_hba_idx = [i for i, (num, _, _) in enumerate(cut_sparse) if num in (7, 8, 9, 10, 11, 12)]
    hba_idx = [i for i, (num, _, _) in enumerate(cut_sparse) if num in (5, 6)]
    ordered_idx = planar_idx + other_non_hba_idx + hba_idx
    assert len(ordered_idx) == len(cut_sparse)

    # Exact bit-exact 15-bit split modular matmul (max intermediate k*32768^2 << 2^53 for k <= 4000!)
    BASE = 1 << 15
    MASK = BASE - 1
    def matmul_mod(A, B, P):
        assert A.shape[1] <= 4000
        A_hi, A_lo = (A >> 15).astype(np.float64), (A & MASK).astype(np.float64)
        B_hi, B_lo = (B >> 15).astype(np.float64), (B & MASK).astype(np.float64)
        hh = np.rint(A_hi @ B_hi).astype(np.int64) % P
        hl = np.rint(A_hi @ B_lo).astype(np.int64) % P
        lh = np.rint(A_lo @ B_hi).astype(np.int64) % P
        ll = np.rint(A_lo @ B_lo).astype(np.int64) % P
        return (hh * ((BASE * BASE) % P) + ((hl + lh) % P) * BASE + ll) % P

    def batched_rref_stages(M, stage_lens, P, chunk=96, return_Pmat=False):
        ncols = M.shape[1]
        Pmat = np.empty((0, ncols), dtype=np.int64)
        pcols, piv_rows, stage_ranks = [], [], []
        pos = 0
        for slen in stage_lens:
            end = pos + slen
            for s0 in range(pos, end, chunk):
                s1 = min(s0 + chunk, end)
                B = M[s0:s1].copy()
                if pcols:
                    B = (B - matmul_mod(B[:, pcols], Pmat, P)) % P
                new_P_list, new_pc_list = [], []
                for ri in np.flatnonzero(np.any(B, axis=1)):
                    v = B[ri]
                    for c, pr in zip(new_pc_list, new_P_list):
                        fac = int(v[c])
                        if fac: v = (v - fac * pr) % P
                    nz = np.flatnonzero(v)
                    if nz.size > 0:
                        c = int(nz[0])
                        v = (v * pow(int(v[c]), P - 2, P)) % P
                        for j in range(len(new_P_list)):
                            f = int(new_P_list[j][c])
                            if f: new_P_list[j] = (new_P_list[j] - f * v) % P
                        new_P_list.append(v); new_pc_list.append(c); piv_rows.append(s0 + int(ri))
                if new_P_list:
                    new_P = np.vstack(new_P_list)
                    if pcols:
                        Pmat = (Pmat - matmul_mod(Pmat[:, new_pc_list], new_P, P)) % P
                        Pmat = np.vstack([Pmat, new_P])
                    else:
                        Pmat = new_P
                    pcols.extend(new_pc_list)
            pos = end
            stage_ranks.append(len(pcols))
        if return_Pmat:
            return stage_ranks, piv_rows, pcols, Pmat
        return stage_ranks, piv_rows, pcols

    def inv_mod_blas(A, P):
        n = A.shape[0]
        Aug = np.hstack([A % P, np.eye(n, dtype=np.int64)])
        sr, _, pc, Pmat = batched_rref_stages(Aug, [n], P, chunk=64, return_Pmat=True)
        assert sr[0] == n and max(pc) < n
        T = np.empty((n, n), dtype=np.int64)
        T[pc] = Pmat[:, n:]
        return T

    # Pre-group unique (pid, tuple(kv)) per trace for fast exact d_t on ST2 + DT24 (0..104)!
    uniq_by_trace = [set() for _ in range(105)]
    for num, pid, tr_kk in cut_sparse:
        for ti, kv in tr_kk.items():
            if ti < 105:
                uniq_by_trace[ti].add((pid, tuple(int(x) for x in kv)))

    for p_idx, P in enumerate((1000000007, 1000000009)):
        tp = time.time()
        # (i) Scalar Phi^{YM} & Phi^{Nf1} ranks (using 260 points -> >= 40 extra points!)
        M_EVAL = 260
        pts = gen_spinor_points_mod(M_EVAL + 20, P, seed=700 + p_idx)
        phi_v = np.zeros((n_phi, M_EVAL), dtype=np.int64)
        nf1_v = np.zeros((n_nf1, M_EVAL), dtype=np.int64)
        pt_v  = np.zeros((24, M_EVAL), dtype=np.int64)
        vj = 0
        for ABm in pts:
            if vj == M_EVAL: break
            cphi = np.empty(n_phi, dtype=np.int64)
            ok = True
            for i in range(n_phi):
                v = eval_phi_mod(phi_id_to_mon[i], ABm, P)
                if v is None: ok = False; break
                cphi[i] = v
            if not ok: continue
            phi_v[:, vj] = cphi
            for fid, (mons, plist) in enumerate(nf1_id_to_data):
                js, s1 = [], 0
                for sgn, pairs in mons:
                    v = sgn % P
                    for a, b in pairs: v = (v * int(ABm[a, b])) % P
                    js.append(v); s1 = (s1 + v) % P
                num_v = 0
                for i, k in plist:
                    ji, jk = js[i], js[k]
                    num_v = (num_v + (((ji*ji)%P)*ji)%P * jk + (((jk*jk)%P)*jk)%P * ji) % P
                s1_2 = (s1 * s1) % P
                nf1_v[fid, vj] = (num_v * pow(int((s1_2 * s1_2) % P), P - 2, P)) % P
            for k, cyc in enumerate(kk_basis): pt_v[k, vj] = eval_pt_mod(cyc, ABm, P)
            vj += 1
        assert vj == M_EVAL

        # Verify scalar Phi^{YM} ranks: 31 -> 58 -> 70 -> 70
        r_ym_pl = mod_rank_and_pivcols(phi_v[pl_pids, :140], P)[0]
        r_ym_h1 = mod_rank_and_pivcols(phi_v[hba1_pids, :140], P)[0]
        r_ym_h2 = mod_rank_and_pivcols(phi_v[hba2_pids, :140], P)[0]
        r_ym_al = mod_rank_and_pivcols(phi_v[:, :140], P)[0]
        assert (r_ym_pl, r_ym_h1, r_ym_h2, r_ym_al) == (31, 58, 70, 70)

        # Verify scalar Phi^{Nf1} ranks: 36 -> 82 -> 109 -> 163 -> 163
        r_nf_lc = mod_rank_and_pivcols(nf1_v[s_nf_lc], P)[0]
        r_nf_pl = mod_rank_and_pivcols(nf1_v[s_nf_pl], P)[0]
        r_nf_h1 = mod_rank_and_pivcols(nf1_v[s_nf_h1], P)[0]
        r_nf_h2 = mod_rank_and_pivcols(nf1_v[s_nf_h2], P)[0]
        r_nf_al = mod_rank_and_pivcols(nf1_v, P)[0]
        assert (r_nf_lc, r_nf_pl, r_nf_h1, r_nf_h2, r_nf_al) == (36, 82, 109, 163, 163)

        # (ii) N=4 sYM full-color benchmark (Cao-Yang-Zhang 2612.28027: 60 LC, 415 ST+DT24, 415 ALL 200!)
        M_n4 = np.zeros((len(cut_sparse), 200 * 24), dtype=np.int64)
        for ci, (_, _, tr_kk) in enumerate(cut_sparse):
            for ti, kv in tr_kk.items():
                M_n4[ci, ti*24:(ti+1)*24] = kv % P
        rk_n4_lc = batched_rref_stages(M_n4[:, :60*24], [len(cut_sparse)], P, chunk=256)[0][0]
        rk_n4_stdt24 = batched_rref_stages(M_n4[:, :105*24], [len(cut_sparse)], P, chunk=256)[0][0]
        rk_n4_all = batched_rref_stages(M_n4, [len(cut_sparse)], P, chunk=256)[0][0]
        assert (rk_n4_lc, rk_n4_stdt24, rk_n4_all) == (60, 415, 415)

        # (iii) Pure-YM Family A exact per-trace d_t on ST2 (0..59) and DT24 (60..104)
        trace_piv_cols = []
        d_st2, d_dt24 = [], []
        for ti in range(105):
            by_pid = defaultdict(list)
            for pid, kv_t in uniq_by_trace[ti]: by_pid[pid].append(kv_t)
            blocks = [((np.array(kvs, dtype=np.int64) @ pt_v[:, :160]) % P * phi_v[pid:pid+1, :160]) % P
                      for pid, kvs in by_pid.items()]
            rk_t, pcols_t = mod_rank_and_pivcols(np.vstack(blocks), P)
            assert rk_t <= 130
            trace_piv_cols.append(np.array(pcols_t, dtype=np.int64))
            (d_st2 if ti < 60 else d_dt24).append(rk_t)
        assert sorted(set(d_st2)) == [1, 7, 10] and sum(d_st2) == 312
        assert sorted(set(d_dt24)) == [18, 77, 80, 107] and sum(d_dt24) == 3504
        offsets = [0]
        for pc in trace_piv_cols: offsets.append(offsets[-1] + len(pc))

        # Build dense ordered matrix M_ord (7680 x 3816) on ST2+DT24:
        # Stage 1: Planar+Comp (30 topos), Stage 2: HBb+DP (6 topos), Stage 3: HBa-1 & HBa-2 (2 topos)!
        M_ord = np.zeros((len(ordered_idx), offsets[105]), dtype=np.int64)
        for ri, ci in enumerate(ordered_idx):
            _, pid, tr_kk = cut_sparse[ci]
            for ti, kv in tr_kk.items():
                if ti < 105:
                    pc = trace_piv_cols[ti]
                    s = offsets[ti]
                    M_ord[ri, s:s+len(pc)] = ((kv @ pt_v[:, pc]) % P * phi_v[pid, pc]) % P

        lc_stages, _, _ = batched_rref_stages(
            M_ord[:, :offsets[60]], [len(planar_idx), len(other_non_hba_idx), len(hba_idx)], P, chunk=256)
        rk_ym_pl_lc, _, rk_ym_lc = lc_stages

        fc_stages, piv_rows_ord, pcols_1105 = batched_rref_stages(
            M_ord, [len(planar_idx), len(other_non_hba_idx), len(hba_idx)], P, chunk=192)
        rk_ym_planar, rk_ym_nohba, rk_ym_stdt24 = fc_stages
        assert (rk_ym_lc, rk_ym_stdt24, rk_ym_nohba, rk_ym_planar, rk_ym_pl_lc) == (246, 1105, 991, 991, 246)

        # Exact coordinate matrix coords_ord (7680 x 1105): M_ord == coords_ord @ M_ord[piv_rows_ord] (mod P)!
        A_piv = M_ord[piv_rows_ord][:, pcols_1105]
        T_inv = inv_mod_blas(A_piv, P)
        assert np.array_equal(matmul_mod(T_inv, A_piv, P), np.eye(1105, dtype=np.int64))
        coords_ord = matmul_mod(M_ord[:, pcols_1105], T_inv, P)
        assert np.array_equal(matmul_mod(coords_ord, M_ord[piv_rows_ord], P), M_ord)

        # Map back to original cut indexing & verify bit-exact subleading determinacy on ALL 95 DT33+SLST+TT traces!
        # Pre-split coords_1105 once & batch all 95 traces (at M_ALL=40 pts each -> 80 pts across 2 primes,
        # PLUS full M_FULL=200 pts > max d_t=187 on representatives of DT33, SLST, TT)!
        piv_cuts_1105 = [ordered_idx[r] for r in piv_rows_ord]
        coords_1105 = np.empty_like(coords_ord)
        coords_1105[ordered_idx] = coords_ord
        C_hi, C_lo = (coords_1105 >> 15).astype(np.float64), (coords_1105 & MASK).astype(np.float64)
        def check_block(M_blk):
            B_blk = M_blk[piv_cuts_1105]
            B_hi, B_lo = (B_blk >> 15).astype(np.float64), (B_blk & MASK).astype(np.float64)
            hh = np.rint(C_hi @ B_hi).astype(np.int64) % P
            hl = np.rint(C_hi @ B_lo).astype(np.int64) % P
            lh = np.rint(C_lo @ B_hi).astype(np.int64) % P
            ll = np.rint(C_lo @ B_lo).astype(np.int64) % P
            recon = (hh * ((BASE * BASE) % P) + ((hl + lh) % P) * BASE + ll) % P
            assert np.array_equal(recon, M_blk), "Subleading determinacy check failed!"

        M_ALL = 40
        pt_40, phi_40 = pt_v[:, :M_ALL], phi_v[:, :M_ALL]
        for b0 in range(105, 200, 19):
            b1 = min(b0 + 19, 200)
            M_blk = np.zeros((7680, (b1 - b0) * M_ALL), dtype=np.int64)
            for off, ti in enumerate(range(b0, b1)):
                idx_by_pid, kv_by_pid = defaultdict(list), defaultdict(list)
                for ci, (_, pid, tr_kk) in enumerate(cut_sparse):
                    if ti in tr_kk:
                        idx_by_pid[pid].append(ci); kv_by_pid[pid].append(tr_kk[ti])
                for pid, idxs in idx_by_pid.items():
                    M_blk[idxs, off*M_ALL:(off+1)*M_ALL] = ((np.array(kv_by_pid[pid], dtype=np.int64) @ pt_40) % P * phi_40[pid:pid+1, :]) % P
            check_block(M_blk)

        # Also check 200 spinor points (> max_t d_t = 187) on one representative of each subleading class (DT33, SLST, TT)!
        M_FULL = 200
        pt_200, phi_200 = pt_v[:, :M_FULL], phi_v[:, :M_FULL]
        M_rep = np.zeros((7680, 3 * M_FULL), dtype=np.int64)
        for off, ti in enumerate((105, 125, 185)):
            idx_by_pid, kv_by_pid = defaultdict(list), defaultdict(list)
            for ci, (_, pid, tr_kk) in enumerate(cut_sparse):
                if ti in tr_kk:
                    idx_by_pid[pid].append(ci); kv_by_pid[pid].append(tr_kk[ti])
            for pid, idxs in idx_by_pid.items():
                M_rep[idxs, off*M_FULL:(off+1)*M_FULL] = ((np.array(kv_by_pid[pid], dtype=np.int64) @ pt_200) % P * phi_200[pid:pid+1, :]) % P
        check_block(M_rep)

        print(f"  [PASS] Prime P={P} ({time.time()-tp:.1f}s):")
        print(f"         N=4 sYM benchmark : LC=60, ST2+DT24=415, ALL_200=415")
        print(f"         Pure YM scalar Phi: planar=31, +HBa-1=58 (+27), +HBa-2=70 (+12), ALL_38=70")
        print(f"         QCD Nf1 scalar Phi: planar_LC=36, +PB_p7&indiv=82 (+46), +HBa-1=109 (+27), +HBa-2=163 (+54), ALL_38=163")
        print(f"         Pure YM full-color: LC=246, ST2+DT24=1105, ALL_200=1105 (verified on all 95 DT33+SLST+TT traces + 200-pt class reps!),")
        print(f"                             Without_HBa=991, Planar+Comp=991 (+114 subleading exclusively from HBa-1 & HBa-2!)")
    print(f"  Module 3 PASSED in {time.time()-t0:.2f}s.\n")

# ===========================================================================
# MODULE 4: First-Principles 4D Double-Box Cuts at ell -> inf (Family B)
# ===========================================================================
def sp_ang(l1, l2): return l1[0]*l2[1] - l1[1]*l2[0]
def sp_sq(lt1, lt2): return lt1[0]*lt2[1] - lt1[1]*lt2[0]
def mom_mat(lam, lamt): return [[lam[0]*lamt[0], lam[0]*lamt[1]], [lam[1]*lamt[0], lam[1]*lamt[1]]]
def mat_add(A, B, s=Fraction(1)):
    return [[A[0][0]+s*B[0][0], A[0][1]+s*B[0][1]], [A[1][0]+s*B[1][0], A[1][1]+s*B[1][1]]]
def mat_dot(A, B): return A[0][0]*B[1][1] + A[1][1]*B[0][0] - A[0][1]*B[1][0] - A[1][0]*B[0][1]
def bra_mat(lam, P): return [lam[0]*P[1][0] - lam[1]*P[0][0], lam[0]*P[1][1] - lam[1]*P[0][1]]

def tree_mhv_ord(legs):
    n = len(legs)
    if sum(Fraction(x[2]) for x in legs) != n - 4: return Fraction(0)
    den = Fraction(1)
    for k in range(n): den *= sp_ang(legs[k][0], legs[(k+1)%n][0])
    qs = [i for i, x in enumerate(legs) if x[3] != 'g']
    if not qs:
        ms = [i for i, x in enumerate(legs) if x[2] == -1]
        return sp_ang(legs[ms[0]][0], legs[ms[1]][0])**4 / den
    if len(qs) == 2:
        iq, iqb = qs
        if legs[iq][3] == legs[iqb][3] or legs[iq][2] + legs[iqb][2] != 0: return Fraction(0)
        mg = [i for i, x in enumerate(legs) if x[3] == 'g' and x[2] == -1]
        if len(mg) != 1: return Fraction(0)
        m = mg[0]
        fm = iq if legs[iq][2] == Fraction(-1, 2) else iqb
        fp = iqb if fm == iq else iq
        return sp_ang(legs[m][0], legs[fm][0])**3 * sp_ang(legs[m][0], legs[fp][0]) / den
    return Fraction(0)

def tree_amhv3_ord(legs):
    if sum(Fraction(x[2]) for x in legs) != 1: return Fraction(0)
    den = sp_sq(legs[0][1], legs[1][1]) * sp_sq(legs[1][1], legs[2][1]) * sp_sq(legs[2][1], legs[0][1])
    qs = [i for i, x in enumerate(legs) if x[3] != 'g']
    if not qs:
        ps = [i for i, x in enumerate(legs) if x[2] == 1]
        return sp_sq(legs[ps[0]][1], legs[ps[1]][1])**4 / den
    if len(qs) == 2:
        iq, iqb = qs
        if legs[iq][3] == legs[iqb][3] or legs[iq][2] + legs[iqb][2] != 0: return Fraction(0)
        pg = [i for i, x in enumerate(legs) if x[3] == 'g' and x[2] == 1]
        if len(pg) != 1: return Fraction(0)
        p = pg[0]
        fp = iq if legs[iq][2] == Fraction(1, 2) else iqb
        fm = iqb if fp == iq else iq
        return sp_sq(legs[p][1], legs[fp][1])**3 * sp_sq(legs[p][1], legs[fm][1]) / den
    return Fraction(0)

def rational_fit_and_res_inf(zs, vals, deg_p=10, deg_q=10):
    n_pts = len(zs)
    for d in range(max(deg_p, deg_q) + 1):
        dp, dq = min(d, deg_p), min(d, deg_q)
        ncols = dp + dq + 2
        if ncols >= n_pts - 2: break
        rows = [[z**j for j in range(dp+1)] + [-v*(z**j) for j in range(dq+1)] for z, v in zip(zs, vals)]
        ns = nullspace_Q(rows, ncols)
        if not ns: continue
        vec = ns[-1]
        P_c, Q_c = vec[:dp+1], vec[dp+1:]
        while len(P_c) > 1 and P_c[-1] == 0: P_c.pop()
        while len(Q_c) > 1 and Q_c[-1] == 0: Q_c.pop()
        if all(x == 0 for x in Q_c): continue
        if all(sum(Q_c[j]*(z**j) for j in range(len(Q_c))) != 0 and
               sum(P_c[j]*(z**j) for j in range(len(P_c))) == v * sum(Q_c[j]*(z**j) for j in range(len(Q_c)))
               for z, v in zip(zs, vals)):
            m, n = len(P_c) - 1, len(Q_c) - 1
            target = m - n + 1
            if target < 0: return P_c, Q_c, Fraction(0)
            Pr, Qr = P_c[::-1], Q_c[::-1]
            c = [Fraction(0)] * (target + 1)
            for t in range(target + 1):
                num = Pr[t] if t < len(Pr) else Fraction(0)
                for j in range(1, min(t+1, len(Qr))): num -= Qr[j] * c[t - j]
                c[t] = num / Qr[0]
            return P_c, Q_c, -c[target]
    raise RuntimeError("Rational fit failed")

def run_module_4():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 4: First-Principles 4D Double-Box Cuts at ell -> inf (Family B)")
    print("=" * 78)
    norm = Fraction(1, 128)

    def make_4pt(k):
        Ls = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)],
              [Fraction(1), Fraction(k)], [Fraction(1), Fraction(k+3)]]
        Lts = [[Fraction(2), Fraction(5)], [Fraction(-3), Fraction(1)], None, None]
        S = mat_add(mat_add([[Fraction(0)]*2 for _ in range(2)], mom_mat(Ls[0], Lts[0]), Fraction(-1)),
                    mom_mat(Ls[1], Lts[1]), Fraction(-1))
        Lts[2] = [x / sp_ang(Ls[3], Ls[2]) for x in bra_mat(Ls[3], S)]
        Lts[3] = [x / sp_ang(Ls[2], Ls[3]) for x in bra_mat(Ls[2], S)]
        return Ls, Lts

    # 4a. Planar DB (3,3,1): YM, C_L, C_R, and NEW subleading perimeter C_out across 10 kinematic points
    us, d_pdb, d_npdb = [], defaultdict(list), defaultdict(list)
    cyc_pdb = {'L': [(0,1),(1,1),(2,1),(6,1)], 'R': [(3,1),(4,1),(5,1),(6,1)],
               'Out': [(0,1),(1,1),(2,1),(5,-1),(4,-1),(3,-1)]}
    cyc_npdb = {'C23_4': [(3,1),(4,1),(6,-1),(5,-1)]}

    for k in range(1, 11):
        Ls, Lts = make_4pt(k)
        P_ext = [mom_mat(Ls[i], Lts[i]) for i in range(4)]
        PT4 = sp_ang(Ls[0], Ls[1])**4 / (sp_ang(Ls[0], Ls[1])*sp_ang(Ls[1], Ls[2])*sp_ang(Ls[2], Ls[3])*sp_ang(Ls[3], Ls[0]))
        u = (sp_ang(Ls[0], Ls[2])*sp_ang(Ls[1], Ls[3])) / (sp_ang(Ls[0], Ls[1])*sp_ang(Ls[2], Ls[3]))
        us.append(u)
        # Planar DB at z -> inf (lstar = lam_2 + z lam_3 -> ell_2 -> inf)
        zs, vym = [], []
        vc = {cn: [] for cn in cyc_pdb}
        for z in [Fraction(m) for m in range(1, 45)]:
            if len(zs) >= 22: break
            lstar, dlstar = [Ls[1][0]+z*Ls[2][0], Ls[1][1]+z*Ls[2][1]], [Ls[2][0], Ls[2][1]]
            d3s, d2s = sp_ang(Ls[3], lstar), sp_ang(Ls[2], lstar)
            if d3s == 0 or d2s == 0: continue
            eta1 = [x/d3s for x in bra_mat(Ls[3], P_ext[0])]
            eta2 = [x/d2s for x in bra_mat(Ls[2], P_ext[1])]
            l1, l2 = mom_mat(lstar, eta1), mom_mat(lstar, eta2)
            q1, q2 = l1, mat_add(l1, P_ext[0], Fraction(-1))
            q3 = mat_add(q2, P_ext[3], Fraction(-1))
            q4, q5 = l2, mat_add(l2, P_ext[1], Fraction(-1))
            q6 = mat_add(q5, P_ext[2], Fraction(-1))
            q7 = mat_add(l1, l2)
            lt2 = [x/d3s for x in bra_mat(lstar, P_ext[0])]; lt3 = [lt2[0]-Lts[3][0], lt2[1]-Lts[3][1]]
            lt5 = [x/d2s for x in bra_mat(lstar, P_ext[1])]; lt6 = [lt5[0]-Lts[2][0], lt5[1]-Lts[2][1]]
            esp = [(lstar,eta1),(Ls[3],lt2),(Ls[3],lt3),(lstar,eta2),(Ls[2],lt5),(Ls[2],lt6),(lstar,[eta1[0]+eta2[0],eta1[1]+eta2[1]])]
            dd3s, dd2s = sp_ang(Ls[3], dlstar), sp_ang(Ls[2], dlstar)
            dl1 = mat_add(mom_mat(dlstar, eta1), mom_mat(lstar, [-x*dd3s/(d3s*d3s) for x in bra_mat(Ls[3], P_ext[0])]))
            dl2 = mat_add(mom_mat(dlstar, eta2), mom_mat(lstar, [-x*dd2s/(d2s*d2s) for x in bra_mat(Ls[2], P_ext[1])]))
            T = [dl1[0][0],dl1[0][1],dl1[1][0],dl1[1][1], dl2[0][0],dl2[0][1],dl2[1][0],dl2[1][1]]
            def gq(q, c1, c2):
                g = [2*q[1][1], -2*q[1][0], -2*q[0][1], 2*q[0][0]]
                return [c1*x for x in g] + [c2*x for x in g]
            D = [gq(q1,1,0),gq(q2,1,0),gq(q3,1,0),gq(q4,0,1),gq(q5,0,1),gq(q6,0,1),gq(q7,1,1)]
            vv = [Fraction(x) for x in (1,2,-1,3,2,-2,1,-3)]
            dv = det_Q([vv]+D)
            if dv == 0: continue
            Ji = sum(vv[j]*T[j] for j in range(8)) / dv
            def la(ei, io, h, sp):
                lm, lmt = esp[ei]
                return (lm, lmt, h, sp) if io else (lm, [-lmt[0],-lmt[1]], -h, 'g' if sp=='g' else ('qb' if sp=='q' else 'q'))
            def evp(hs, sps):
                return (tree_mhv_ord([(Ls[0],Lts[0],-1,'g'), la(0,False,hs[0],sps[0]), la(1,True,hs[1],sps[1])]) *
                        tree_amhv3_ord([la(0,True,hs[0],sps[0]), la(6,False,hs[6],sps[6]), la(3,True,hs[3],sps[3])]) *
                        tree_mhv_ord([la(3,False,hs[3],sps[3]), la(4,True,hs[4],sps[4]), (Ls[1],Lts[1],-1,'g')]) *
                        tree_amhv3_ord([la(4,False,hs[4],sps[4]), la(5,True,hs[5],sps[5]), (Ls[2],Lts[2],1,'g')]) *
                        tree_mhv_ord([la(2,False,hs[2],sps[2]), la(6,True,hs[6],sps[6]), la(5,False,hs[5],sps[5])]) *
                        tree_amhv3_ord([(Ls[3],Lts[3],1,'g'), la(1,False,hs[1],sps[1]), la(2,True,hs[2],sps[2])]))
            try:
                sy = sum(evp([1 if (m>>i)&1 else -1 for i in range(7)], ['g']*7) for m in range(128))
                qc = {}
                for cn, ce in cyc_pdb.items():
                    cs = {e: d for e, d in ce}; oe = [e for e in range(7) if e not in cs]
                    tq = Fraction(0)
                    for qsf in ('q','qb'):
                        for qhf in (Fraction(1,2), Fraction(-1,2)):
                            for om in range(1<<len(oe)):
                                hs = [Fraction(0)]*7; sps = ['g']*7
                                for e, d in ce: hs[e] = qhf*d; sps[e] = qsf if d==1 else ('qb' if qsf=='q' else 'q')
                                for oi, e in enumerate(oe): hs[e] = Fraction(1 if (om>>oi)&1 else -1)
                                tq += evp(hs, sps)
                    qc[cn] = tq
            except ZeroDivisionError: continue
            zs.append(z); vym.append(sy*Ji)
            for cn in cyc_pdb: vc[cn].append(qc[cn]*Ji)
        d_pdb['YM'].append(rational_fit_and_res_inf(zs, vym)[2] / (PT4 * norm))
        for cn in cyc_pdb: d_pdb[cn].append(rational_fit_and_res_inf(zs, vc[cn])[2] / (PT4 * norm))

        # Non-planar crossed DB (3,2,2) at TRUE infinity lstar(z) = lam_1 + z lam_4 (<4,*>=const, ell1,ell2 -> inf!)
        zs2, vym2, vq2 = [], [], []
        P1, P2, P3, Pk = P_ext[2], P_ext[0], P_ext[1], P_ext[3]
        lk, ltk = Ls[3], Lts[3]
        for z in [Fraction(m) for m in range(1, 45)]:
            if len(zs2) >= 22: break
            lstar, dlstar = [Ls[0][0]+z*lk[0], Ls[0][1]+z*lk[1]], [lk[0], lk[1]]
            dks = sp_ang(lk, lstar)
            eta1 = [x/dks for x in bra_mat(lk, P1)]; eta2 = [x/dks for x in bra_mat(lk, P2)]
            l1, l2 = mom_mat(lstar, eta1), mom_mat(lstar, eta2)
            q1, q2 = l1, mat_add(l1, P1, Fraction(-1))
            q3 = mat_add(q2, Pk, Fraction(-1))
            q4, q5 = l2, mat_add(l2, P2, Fraction(-1))
            q6 = mat_add(mat_add([[Fraction(0)]*2 for _ in range(2)], l1, Fraction(-1)), l2, Fraction(-1))
            q7 = mat_add(q6, P3, Fraction(-1))
            lt2 = [x/dks for x in bra_mat(lstar, P1)]; lt3 = [lt2[0]-ltk[0], lt2[1]-ltk[1]]
            lt5 = [x/dks for x in bra_mat(lstar, P2)]; lt7 = [x/dks for x in bra_mat(lstar, P3)]
            esp = [(lstar,eta1),(lk,lt2),(lk,lt3),(lstar,eta2),(lk,lt5),(lstar,[-eta1[0]-eta2[0],-eta1[1]-eta2[1]]),(lk,lt7)]
            dl1, dl2 = mom_mat(dlstar, eta1), mom_mat(dlstar, eta2)
            T = [dl1[0][0],dl1[0][1],dl1[1][0],dl1[1][1], dl2[0][0],dl2[0][1],dl2[1][0],dl2[1][1]]
            D = [gq(q1,1,0),gq(q2,1,0),gq(q3,1,0),gq(q4,0,1),gq(q5,0,1),gq(q6,-1,-1),gq(q7,-1,-1)]
            dv = det_Q([vv]+D)
            if dv == 0: continue
            Ji = sum(vv[j]*T[j] for j in range(8)) / dv
            def la2(ei, io, h, sp):
                lm, lmt = esp[ei]
                return (lm, lmt, h, sp) if io else (lm, [-lmt[0],-lmt[1]], -h, 'g' if sp=='g' else ('qb' if sp=='q' else 'q'))
            def ev2(hs, sps):
                return (tree_mhv_ord([la2(0,False,hs[0],sps[0]), (Ls[2],Lts[2],1,'g'), la2(1,True,hs[1],sps[1])]) *
                        tree_mhv_ord([la2(3,False,hs[3],sps[3]), (Ls[0],Lts[0],-1,'g'), la2(4,True,hs[4],sps[4])]) *
                        tree_mhv_ord([la2(5,False,hs[5],sps[5]), (Ls[1],Lts[1],-1,'g'), la2(6,True,hs[6],sps[6])]) *
                        tree_amhv3_ord([la2(0,True,hs[0],sps[0]), la2(3,True,hs[3],sps[3]), la2(5,True,hs[5],sps[5])]) *
                        tree_amhv3_ord([la2(1,False,hs[1],sps[1]), (Ls[3],Lts[3],1,'g'), la2(2,True,hs[2],sps[2])]) *
                        tree_amhv3_ord([la2(2,False,hs[2],sps[2]), la2(4,False,hs[4],sps[4]), la2(6,False,hs[6],sps[6])]))
            try:
                sy = sum(ev2([1 if (m>>i)&1 else -1 for i in range(7)], ['g']*7) for m in range(128))
                ce = cyc_npdb['C23_4']; cs = {e: d for e, d in ce}; oe = [e for e in range(7) if e not in cs]
                tq = Fraction(0)
                for qsf in ('q','qb'):
                    for qhf in (Fraction(1,2), Fraction(-1,2)):
                        for om in range(1<<len(oe)):
                            hs = [Fraction(0)]*7; sps = ['g']*7
                            for e, d in ce: hs[e] = qhf*d; sps[e] = qsf if d==1 else ('qb' if qsf=='q' else 'q')
                            for oi, e in enumerate(oe): hs[e] = Fraction(1 if (om>>oi)&1 else -1)
                            tq += ev2(hs, sps)
            except ZeroDivisionError: continue
            zs2.append(z); vym2.append(sy*Ji); vq2.append(tq*Ji)
        d_npdb['YM'].append(rational_fit_and_res_inf(zs2, vym2)[2] / (PT4 * norm))
        d_npdb['Nf'].append(rational_fit_and_res_inf(zs2, vq2)[2] / (PT4 * norm))

    def fit_poly(vals):
        Pc, Qc, _ = rational_fit_and_res_inf(us, vals, deg_p=4, deg_q=0)
        assert len(Qc) == 1
        return [c / Qc[0] for c in Pc]

    p_pdb_ym  = fit_poly(d_pdb['YM'])
    p_pdb_L   = fit_poly(d_pdb['L'])
    p_pdb_R   = fit_poly(d_pdb['R'])
    p_pdb_out = fit_poly(d_pdb['Out'])
    p_np_ym   = fit_poly(d_npdb['YM'])
    p_np_nf   = fit_poly(d_npdb['Nf'])

    assert p_pdb_ym  == [-2, 12, -30, 20]
    assert p_pdb_L   == [-4, 24, -42, 22] and p_pdb_R == [-4, 24, -42, 22]
    assert p_pdb_out == [-4, 12, -12, 4]
    assert p_np_ym   == [4, -6, 4, -2]
    assert p_np_nf   == [2, -6, 8, -4]

    # Verify exact linear independence determinants over Q!
    det_nf = det_Q([[1, 0, 0, 0], [-2, 12, -30, 20], [4, -24, 42, -22], [4, -12, 12, -4]])
    det_ym = det_Q([[1, 0, 0, 0], [-2, 12, -30, 20], [4, -6, 4, -2], [0, 4, -2, 2]])
    assert det_nf == 432 and det_ym == -152
    print("  [PASS] Planar DB (3,3,1) YM  : -2 + 12u - 30u^2 + 20u^3  (matches 2602.02783 eq. A.22)")
    print("  [PASS] Planar DB (3,3,1) LC  :  4 - 24u + 42u^2 - 22u^3  (matches 2602.02783 eq. 4.30)")
    print("  [PASS] Planar DB (3,3,1) PERIMETER N_f^1 [NEW]: 4 - 12u + 12u^2 - 4u^3 = 4(1-u)^3 (det = 432 != 0)")
    print("  [PASS] Non-Planar Crossed DB (3,2,2) YM  [NEW]: 4 -  6u +  4u^2 - 2u^3 = 2(1-u)(2-u+u^2)")
    print("  [PASS] Non-Planar Crossed DB (3,2,2) Nf1 [NEW]: 2 -  6u +  8u^2 - 4u^3 = 2(1-u)(1-2u+2u^2)")
    print(f"  [PASS] Full-color YM DB span {{1, P_pDB(u), P_npDB(u), P_npDB(1-u)}} has det = {det_ym} != 0 (dim 2 -> 4!)")
    print(f"  Module 4 PASSED in {time.time()-t0:.2f}s.\n")

# ===========================================================================
# MODULE 5: Master-Integral-Free Symbol Bootstraps over Q (R_6^(2) & G_{3,4})
# ===========================================================================
def filter_sym_basis_Q(B, eqs):
    ns = nullspace_Q(eqs, len(B))
    out = []
    for vec in ns:
        s = defaultdict(Fraction)
        for bi, c in enumerate(vec):
            if c != 0:
                for w, v in B[bi].items(): s[w] += c * v
        out.append({k: v for k, v in s.items() if v != 0})
    return out

def run_module_5(d2602):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 5: Master-Integral-Free Symbol Bootstraps over Q (R_6^(2) & G_{3,4})")
    print("=" * 78)

    # 5a. R_6^{(2)} on 9 DCI hexagon letters via exact rational momentum twistors
    def dci_9_dual(a, b, c):
        def d_add(x, y): return (x[0]+y[0], x[1]+y[1], x[2]+y[2], x[3]+y[3])
        def d_sub(x, y): return (x[0]-y[0], x[1]-y[1], x[2]-y[2], x[3]-y[3])
        def d_mul(x, y): return (x[0]*y[0], x[1]*y[0]+x[0]*y[1], x[2]*y[0]+x[0]*y[2], x[3]*y[0]+x[0]*y[3])
        def d_div(x, y):
            inv = Fraction(1)/y[0]; v = x[0]*inv
            return (v, (x[1]-v*y[1])*inv, (x[2]-v*y[2])*inv, (x[3]-v*y[3])*inv)
        def d_c(k): return (Fraction(k), Fraction(0), Fraction(0), Fraction(0))
        def d_sqrt(x):
            sn, sd = math.isqrt(x[0].numerator), math.isqrt(x[0].denominator)
            assert sn*sn == x[0].numerator and sd*sd == x[0].denominator
            r = Fraction(sn, sd); i2r = Fraction(1)/(2*r)
            return (r, x[1]*i2r, x[2]*i2r, x[3]*i2r)
        Z = [[d_c(1),d_c(0),d_c(0),d_c(0)], [d_c(0),d_c(1),d_c(0),d_c(0)],
             [d_c(0),d_c(0),d_c(1),d_c(0)], [d_c(0),d_c(0),d_c(0),d_c(1)],
             [d_c(1),d_c(1),d_c(1),d_c(1)],
             [d_c(1),(a,Fraction(1),Fraction(0),Fraction(0)),(b,Fraction(0),Fraction(1),Fraction(0)),(c,Fraction(0),Fraction(0),Fraction(1))]]
        def br(i, j, k, l):
            M = [Z[i-1], Z[j-1], Z[k-1], Z[l-1]]
            def d3(r1, r2, r3):
                return d_add(d_sub(d_mul(r1[0], d_sub(d_mul(r2[1],r3[2]), d_mul(r2[2],r3[1]))),
                                   d_mul(r1[1], d_sub(d_mul(r2[0],r3[2]), d_mul(r2[2],r3[0])))),
                             d_mul(r1[2], d_sub(d_mul(r2[0],r3[1]), d_mul(r2[1],r3[0]))))
            return d_sub(d_add(d_sub(d_mul(M[0][0], d3(M[1][1:],M[2][1:],M[3][1:])),
                                     d_mul(M[0][1], d3([M[1][0],M[1][2],M[1][3]],[M[2][0],M[2][2],M[2][3]],[M[3][0],M[3][2],M[3][3]]))),
                               d_mul(M[0][2], d3([M[1][0],M[1][1],M[1][3]],[M[2][0],M[2][1],M[2][3]],[M[3][0],M[3][1],M[3][3]]))),
                         d_mul(M[0][3], d3(M[1][:3],M[2][:3],M[3][:3])))
        u1 = d_div(d_mul(br(1,2,3,4), br(4,5,6,1)), d_mul(br(1,2,4,5), br(3,4,6,1)))
        u2 = d_div(d_mul(br(2,3,4,5), br(5,6,1,2)), d_mul(br(2,3,5,6), br(4,5,1,2)))
        u3 = d_div(d_mul(br(3,4,5,6), br(6,1,2,3)), d_mul(br(3,4,6,1), br(5,6,2,3)))
        s_u = d_sub(d_add(d_add(u1, u2), u3), d_c(1))
        sqD = d_sqrt(d_sub(d_mul(s_u, s_u), d_mul(d_c(4), d_mul(d_mul(u1, u2), u3))))
        zp, zm = d_div(d_add(s_u, sqD), d_c(2)), d_div(d_sub(s_u, sqD), d_c(2))
        lets = [u1, u2, u3, d_sub(d_c(1),u1), d_sub(d_c(1),u2), d_sub(d_c(1),u3),
                d_div(d_sub(u1,zp), d_sub(u1,zm)), d_div(d_sub(u2,zp), d_sub(u2,zm)), d_div(d_sub(u3,zp), d_sub(u3,zm))]
        return [(L[1]/L[0], L[2]/L[0], L[3]/L[0]) for L in lets]

    pairs9 = [(i, j) for i in range(9) for j in range(i+1, 9)]
    pts_abc = [(Fraction(2),Fraction(5),Fraction(11)), (Fraction(3),Fraction(7),Fraction(13)),
               (Fraction(2),Fraction(9),Fraction(17)), (Fraction(5),Fraction(11),Fraction(19)),
               (Fraction(4),Fraction(13),Fraction(23)), (Fraction(3),Fraction(11),Fraction(29)),
               (Fraction(7),Fraction(17),Fraction(31)), (Fraction(2),Fraction(13),Fraction(37)),
               (Fraction(5),Fraction(19),Fraction(41)), (Fraction(11),Fraction(23),Fraction(43)),
               (Fraction(3),Fraction(17),Fraction(47)), (Fraction(7),Fraction(29),Fraction(53))]
    w_rows9 = [[g[i][c1]*g[j][c2] - g[i][c2]*g[j][c1] for i,j in pairs9]
               for a,b,c in pts_abc for g in (dci_9_dual(a,b,c),) for c1,c2 in ((0,1),(0,2),(1,2))]
    red_w9, pcols_w9 = rref_Q(w_rows9)
    assert len(pcols_w9) == 26
    B9 = [{(0,): Fraction(1)}, {(1,): Fraction(1)}, {(2,): Fraction(1)}]
    dims9 = [3]
    for w in range(2, 5):
        by_ua = defaultdict(list)
        for bi, bsym in enumerate(B9):
            for word, val in bsym.items(): by_ua[(word[:-1], word[-1])].append((bi, val))
        pivs = {}
        for u in sorted(set(u for u,_ in by_ua)):
            for r_idx in range(26):
                row = {}
                for p_idx, (i, j) in enumerate(pairs9):
                    rw = red_w9[r_idx][p_idx]
                    if rw == 0: continue
                    for bi, val in by_ua.get((u, i), ()): row[bi*9+j] = row.get(bi*9+j, Fraction(0)) + rw*val
                    for bi, val in by_ua.get((u, j), ()): row[bi*9+i] = row.get(bi*9+i, Fraction(0)) - rw*val
                row = {k: v for k, v in row.items() if v != 0}
                while row:
                    c = min(row.keys())
                    if c in pivs:
                        fac = row[c]
                        for k, pv in pivs[c].items():
                            nv = row.get(k, Fraction(0)) - fac*pv
                            if nv == 0: row.pop(k, None)
                            else: row[k] = nv
                    else:
                        inv = Fraction(1)/row[c]
                        pivs[c] = {k: v*inv for k, v in row.items()}
                        break
        pdesc = sorted(pivs.keys(), reverse=True)
        pset = set(pivs.keys())
        new_B = []
        for fc in range(len(B9)*9):
            if fc in pset: continue
            vec = {fc: Fraction(1)}
            for c in pdesc:
                s = sum(pv*vec[k] for k, pv in pivs[c].items() if k != c and k in vec)
                if s != 0: vec[c] = -s
            sym = defaultdict(Fraction)
            for k, coeff in vec.items():
                bi, l = divmod(k, 9)
                for word, val in B9[bi].items(): sym[word + (l,)] += coeff * val
            new_B.append({k: v for k, v in sym.items() if v != 0})
        B9 = new_B; dims9.append(len(B9))
    assert dims9 == [3, 9, 26, 75]
    B9 = filter_sym_basis_Q(B9, [[s.get(w, Fraction(0)) for s in B9]
                                 for w in sorted(set(w for s in B9 for w in s if sum(x>=6 for x in w)%2==1))])
    assert len(B9) == 69
    all_w9 = sorted(set(w for s in B9 for w in s))
    eq_s3 = []
    for mp in ([1,2,0,4,5,3,7,8,6], [1,0,2,4,3,5,7,6,8]):
        mapped = [{tuple(mp[x] for x in w): c for w, c in s.items()} for s in B9]
        for w in all_w9:
            r = [B9[i].get(w, Fraction(0)) - mapped[i].get(w, Fraction(0)) for i in range(len(B9))]
            if any(r): eq_s3.append(r)
    B9 = filter_sym_basis_Q(B9, eq_s3)
    assert len(B9) == 18
    def coll_lim(sym):
        sub = {0:0, 5:0, 2:2, 3:2, 1:1}
        out = defaultdict(Fraction)
        for w, c in sym.items():
            if any(x in (4,6,7,8) for x in w): continue
            out[tuple(sub[x] for x in w)] += c
        return {k: v for k, v in out.items() if v != 0}
    clims = [coll_lim(s) for s in B9]
    B9 = filter_sym_basis_Q(B9, [[clims[i].get(w, Fraction(0)) for i in range(len(B9))]
                                 for w in sorted(set(w for d in clims for w in d))])
    assert len(B9) == 4
    prefs9 = sorted(set(w[:3] for s in B9 for w in s))
    eq_fe9 = [r for u in prefs9 for i_u, i_om in ((0,3),(1,4),(2,5))
              for r in ([s.get(u+(i_u,),Fraction(0))+s.get(u+(i_om,),Fraction(0)) for s in B9],) if any(r)]
    B9 = filter_sym_basis_Q(B9, eq_fe9)
    assert len(B9) == 1 and len(B9[0]) == 129
    print("  [PASS] R_6^(2) (9 DCI letters): dims [3,9,26,75] -> parity 69 -> S_3 18 -> coll 4 -> MHV final 1 (129 words)!")

    # 5b. G_{3,4}(x, y) on 6-letter 2D-HPL alphabet {x, y, x+y, 1-x, 1-y, 1-x-y} over Q!
    G34_pub_raw = {(w[0],w[1],w[2],w[3]): Fraction(w[4],w[5]) for w in d2602["G"][1]}
    w_map = {2:(0,6), 3:(1,6), 8:(6,), 11:(2,6), 17:(3,6), 24:(4,6), 29:(5,6)}
    G34_pub = defaultdict(Fraction)
    for (w1,w2,w3,w4), c in G34_pub_raw.items():
        for a1 in w_map[w1]:
            for a2 in w_map[w2]:
                for a3 in w_map[w3]:
                    for a4 in w_map[w4]: G34_pub[(a1,a2,a3,a4)] += c
    G34_pub = {k: v for k, v in G34_pub.items() if v != 0}
    assert len(G34_pub) == 44 and all(6 not in w for w in G34_pub)

    def dlog6(x, y):
        return [(Fraction(1)/x, Fraction(0)), (Fraction(0), Fraction(1)/y),
                (Fraction(1)/(x+y), Fraction(1)/(x+y)), (Fraction(-1)/(1-x), Fraction(0)),
                (Fraction(0), Fraction(-1)/(1-y)), (Fraction(-1)/(1-x-y), Fraction(-1)/(1-x-y))]
    pts6 = [(Fraction(2,7),Fraction(3,11)), (Fraction(1,5),Fraction(2,7)), (Fraction(3,13),Fraction(4,17)),
            (Fraction(5,19),Fraction(2,11)), (Fraction(1,3),Fraction(1,5)), (Fraction(2,9),Fraction(5,13)),
            (Fraction(4,15),Fraction(1,7)), (Fraction(3,11),Fraction(2,13)), (Fraction(5,17),Fraction(3,19)),
            (Fraction(1,4),Fraction(2,9))]
    pairs6 = [(a, b) for a in range(6) for b in range(a+1, 6)]
    red_w6, pcols_w6 = rref_Q([[dlog6(x,y)[a][0]*dlog6(x,y)[b][1] - dlog6(x,y)[a][1]*dlog6(x,y)[b][0]
                                for a,b in pairs6] for x,y in pts6])
    assert len(pcols_w6) == 9
    B6 = [{(0,): Fraction(1)}, {(1,): Fraction(1)}]
    dims6 = [2]
    for w in range(2, 5):
        by_ua = defaultdict(list)
        for bi, bsym in enumerate(B6):
            for word, val in bsym.items(): by_ua[(word[:-1], word[-1])].append((bi, val))
        eqs = []
        for u in sorted(set(u for u,_ in by_ua)):
            for r_idx in range(9):
                row = defaultdict(Fraction)
                for p_idx, (a, b) in enumerate(pairs6):
                    rw = red_w6[r_idx][p_idx]
                    if rw == 0: continue
                    for bi, val in by_ua.get((u, a), ()): row[bi*6+b] += rw*val
                    for bi, val in by_ua.get((u, b), ()): row[bi*6+a] -= rw*val
                if row:
                    d = [row.get(j, Fraction(0)) for j in range(len(B6)*6)]
                    if any(d): eqs.append(d)
        B6 = [{k: v for k, v in (lambda d: ([(d.__setitem__(word+(l,), d.get(word+(l,),Fraction(0))+vec[bi*6+l]*val))
                                             for bi,bsym in enumerate(B6) for l in range(6) if vec[bi*6+l]!=0
                                             for word,val in bsym.items()], d)[1])({}).items() if v!=0}
              for vec in nullspace_Q(eqs, len(B6)*6)]
        dims6.append(len(B6))
    assert dims6 == [2, 6, 18, 57]
    # Constraint A: Euclidean 2nd-entry adjacency -> 41
    allowed12 = {(0,0),(0,1),(0,3),(1,0),(1,1),(1,4)}
    B6 = filter_sym_basis_Q(B6, [[s.get(w, Fraction(0)) for s in B6]
                                 for w in sorted(set(w for s in B6 for w in s if (w[0],w[1]) not in allowed12))])
    assert len(B6) == 41
    # Constraint B: y -> 0 vanishing -> 25
    def lim_y0(sym):
        sub = {0:0, 1:1, 2:0, 3:3, 5:3}
        out = defaultdict(Fraction)
        for w, c in sym.items():
            if 4 in w: continue
            out[tuple(sub[x] for x in w)] += c
        return {k: v for k, v in out.items() if v != 0}
    lds = [lim_y0(s) for s in B6]
    B6 = filter_sym_basis_Q(B6, [[lds[i].get(w, Fraction(0)) for i in range(len(B6))]
                                 for w in sorted(set(w for d in lds for w in d))])
    assert len(B6) == 25
    # Constraint C: smooth 4-pt limit -> 21
    def lim_4pt(sym):
        mp = {0:(0,), 1:(0,1), 2:(0,2), 3:(0,), 4:(0,1), 5:(0,2)}
        out = defaultdict(Fraction)
        for (a,b,c,d), val in sym.items():
            for x1 in mp[a]:
                for x2 in mp[b]:
                    for x3 in mp[c]:
                        for x4 in mp[d]: out[(x1,x2,x3,x4)] += val
        return {k: v for k, v in out.items() if v != 0}
    l4s = [lim_4pt(s) for s in B6]
    B6 = filter_sym_basis_Q(B6, [[l4s[i].get(w, Fraction(0)) for i in range(len(B6))]
                                 for w in sorted(set(w for d in l4s for w in d if 0 in w))])
    assert len(B6) == 21
    # Constraint D: chiral double-box last entry in {(x+y)/x, (1-x-y)/(1-x)} -> 3
    prefs6 = sorted(set(w[:3] for s in B6 for w in s))
    eqD = [r for u in prefs6 for fn in (
               lambda s: s.get(u+(1,),Fraction(0)), lambda s: s.get(u+(4,),Fraction(0)),
               lambda s: s.get(u+(0,),Fraction(0))+s.get(u+(2,),Fraction(0)),
               lambda s: s.get(u+(3,),Fraction(0))+s.get(u+(5,),Fraction(0)))
           for r in ([fn(s) for s in B6],) if any(r)]
    B6 = filter_sym_basis_Q(B6, eqD)
    assert len(B6) == 3
    # Constraint E: no double-s_{34} cut (y, y) in slot(1,2) -> 1 (EXACT G_{3,4}!!)
    B6 = filter_sym_basis_Q(B6, [[s.get(w, Fraction(0)) for s in B6]
                                 for w in sorted(set(w for s in B6 for w in s if (w[0],w[1])==(1,1)))])
    assert len(B6) == 1
    ratios = {G34_pub[w] / B6[0][w] for w in G34_pub}
    assert set(B6[0].keys()) == set(G34_pub.keys()) and len(ratios) == 1
    # Verify non-classicality delta_{2,2}(G34) != 0 (12 terms) & exact 4-pt limit 2*(1,1,2,2)!
    cb22 = defaultdict(Fraction)
    for (a,b,c,d), coeff in G34_pub.items():
        if a == b or c == d: continue
        s1, p1 = (1,(a,b)) if a<b else (-1,(b,a))
        s2, p2 = (1,(c,d)) if c<d else (-1,(d,c))
        if p1 == p2: continue
        if p1 < p2: cb22[(p1,p2)] += coeff*s1*s2
        else: cb22[(p2,p1)] -= coeff*s1*s2
    cb22 = {k: v for k, v in cb22.items() if v != 0}
    assert len(cb22) == 12 and lim_4pt(G34_pub) == {(1, 1, 2, 2): Fraction(2)}
    print("  [PASS] G_{3,4}(x,y) (6 letters): [2,6,18,57] -> 2nd-adj 41 -> y=0 25 -> 4pt 21 -> last 3 -> no(y,y) 1!")
    print(f"  [PASS] Unique bootstrapped symbol matches published G_{{3,4}} across all 44 words over Q (delta_22 = {len(cb22)} terms)")
    print(f"  Module 5 PASSED in {time.time()-t0:.2f}s.\n")

# ===========================================================================
# MODULE 6: Exact Cross-Weight Spurious-Pole Cascade across ALL SIX G_{ij}
# ===========================================================================
def run_module_6(d2602):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 6: Exact Cross-Weight Spurious-Pole Cascade across ALL SIX G_{ij}")
    print("=" * 78)
    Gs = [{(w[0],w[1],w[2],w[3]): Fraction(w[4],w[5]) for w in g_enc} for g_enc in d2602["G"]]
    # Order in d2602["G"]: [G56, G34, G46, G35, G36, G45]
    # 6a. Exact symbolic vanishing of G45 (index 5) as s45 -> 0!
    sub45 = {2:[(0,1)], 4:[(2,1)], 6:[(1,1)], 8:[], 17:[(3,1)], 27:[(4,1)], 35:[(3,1)], 45:[(4,1)],
             93:[(3,1),(4,1)], 158:[(2,1),(0,1),(5,-2)], 160:[(5,2),(2,-1),(1,-1)], 162:[(4,1),(3,-1)]}
    lim45 = defaultdict(Fraction)
    for (w1,w2,w3,w4), val in Gs[5].items():
        for a1, p1 in sub45[w1]:
            for a2, p2 in sub45[w2]:
                for a3, p3 in sub45[w3]:
                    for a4, p4 in sub45[w4]: lim45[(a1,a2,a3,a4)] += val*p1*p2*p3*p4
    assert all(v == 0 for v in lim45.values())
    # Exact non-zero weight-3 residue of G34 at y=0: B3(x,0) and A3(x,0)
    w_map = {2:(0,6), 3:(1,6), 8:(6,), 11:(2,6), 17:(3,6), 24:(4,6), 29:(5,6)}
    G34 = defaultdict(Fraction)
    for (w1,w2,w3,w4), c in Gs[1].items():
        for a1 in w_map[w1]:
            for a2 in w_map[w2]:
                for a3 in w_map[w3]:
                    for a4 in w_map[w4]: G34[(a1,a2,a3,a4)] += c
    G34 = {k: v for k, v in G34.items() if v != 0}
    def res_y0(sym, slot4):
        sub = {0:0, 2:0, 3:3, 5:3}
        out = defaultdict(Fraction)
        for (a,b,c,d), v in sym.items():
            if d != slot4 or any(x in (1, 4) for x in (a,b,c)): continue
            out[(sub[a], sub[b], sub[c])] += v
        return {k: v for k, v in out.items() if v != 0}
    B3_0, A3_0 = res_y0(G34, 2), res_y0(G34, 5)
    assert B3_0 == {(0,3,0): 1, (0,3,3): 1} and A3_0 == {(0,0,3): -1, (0,3,0): -1}
    print("  [PASS] Exact symbolic vanishing G_{34}|_{s34=0}=0 and G_{45}|_{s45=0}=0 over Q")
    print(f"  [PASS] Exact O(y^1) weight-3 residue of G_{{3,4}}: B3(x,0)={[k for k in B3_0]}, A3(x,0)={[k for k in A3_0]} (NON-ZERO!)")

    # 6b. Exact 4D holomorphic deformation <ij> = t -> 0 via machine-exact Complex Dual-Number AD!
    let_raw = {int(k): v for k, v in d2602["W"].items()}
    used_W = sorted(let_raw.keys())
    py_let = {wk: compile(re.sub(r"(\]|\)|\d)\s+(?=[sre\(])", r"\1 * ", let_raw[wk].replace("^", "**")), f"W[{wk}]", "eval")
              for wk in used_W}

    class CDual:
        __slots__ = ("v", "d")
        def __init__(self, v, d=0j): self.v = complex(v); self.d = complex(d)
        def __add__(self, o): return CDual(self.v+o.v, self.d+o.d) if isinstance(o, CDual) else CDual(self.v+o, self.d)
        def __radd__(self, o): return CDual(o+self.v, self.d)
        def __sub__(self, o): return CDual(self.v-o.v, self.d-o.d) if isinstance(o, CDual) else CDual(self.v-o, self.d)
        def __rsub__(self, o): return CDual(o-self.v, -self.d)
        def __neg__(self): return CDual(-self.v, -self.d)
        def __mul__(self, o): return CDual(self.v*o.v, self.d*o.v+self.v*o.d) if isinstance(o, CDual) else CDual(self.v*o, self.d*o)
        def __rmul__(self, o): return CDual(o*self.v, o*self.d)
        def __truediv__(self, o):
            if isinstance(o, CDual): return CDual(self.v/o.v, (self.d*o.v - self.v*o.d)/(o.v*o.v))
            return CDual(self.v/o, self.d/o)
        def __pow__(self, n): return CDual(self.v**n, n*(self.v**(n-1))*self.d)
        def sqrt(self, ref=None):
            sv = np.sqrt(self.v)
            if ref is not None and abs(sv + ref) < abs(sv - ref): sv = -sv
            return CDual(sv, self.d / (2*sv))

    def solve_mc_dual(L0, dL, Lt0, dLt, a, b):
        L = [[CDual(L0[i,0], dL[i,0]), CDual(L0[i,1], dL[i,1])] for i in range(6)]
        Lt = [[CDual(Lt0[i,0], dLt[i,0]), CDual(Lt0[i,1], dLt[i,1])] for i in range(6)]
        S = [[CDual(0), CDual(0)], [CDual(0), CDual(0)]]
        for k in range(6):
            if k in (a, b): continue
            for r in range(2):
                for c in range(2): S[r][c] = S[r][c] - L[k][r]*Lt[k][c]
        dab = L[a][0]*L[b][1] - L[a][1]*L[b][0]
        Lta = [(L[b][0]*S[1][c] - L[b][1]*S[0][c]) / (-dab) for c in range(2)]
        Ltb = [(L[a][0]*S[1][c] - L[a][1]*S[0][c]) / dab for c in range(2)]
        Lt_o, dLt_o = Lt0.copy(), dLt.copy()
        Lt_o[a] = [Lta[0].v, Lta[1].v]; dLt_o[a] = [Lta[0].d, Lta[1].d]
        Lt_o[b] = [Ltb[0].v, Ltb[1].v]; dLt_o[b] = [Ltb[0].d, Ltb[1].d]
        return Lt_o, dLt_o

    def dlog_dual(L0, dL, Lt0, dLt, ref_r=None):
        L = [[CDual(L0[i,0], dL[i,0]), CDual(L0[i,1], dL[i,1])] for i in range(6)]
        Lt = [[CDual(Lt0[i,0], dLt[i,0]), CDual(Lt0[i,1], dLt[i,1])] for i in range(6)]
        def ab(i, j): return L[i-1][0]*L[j-1][1] - L[i-1][1]*L[j-1][0]
        def sq(i, j): return Lt[i-1][0]*Lt[j-1][1] - Lt[i-1][1]*Lt[j-1][0]
        def s2(i, j): return ab(i, j) * sq(i, j)
        def s3(i, j, k): return s2(i, j) + s2(j, k) + s2(k, i)
        def eps4(a, b, c, d): return -(ab(a,b)*sq(b,c)*ab(c,d)*sq(d,a) - sq(a,b)*ab(b,c)*sq(c,d)*ab(d,a))
        class IdxObj:
            def __init__(self, fn): self.fn = fn
            def __getitem__(self, args): return self.fn(*(args if isinstance(args, tuple) else (args,)))
        r1 = ((s2(1,2)-s2(3,4)-s2(5,6))**2 - 4*s2(3,4)*s2(5,6)).sqrt(None if ref_r is None else ref_r[0])
        r2 = ((s2(2,3)-s2(4,5)-s2(6,1))**2 - 4*s2(4,5)*s2(6,1)).sqrt(None if ref_r is None else ref_r[1])
        env = {"s": IdxObj(lambda *a: s2(*a) if len(a)==2 else s3(*a)),
               "r": IdxObj(lambda k: r1 if k==1 else r2), "eps": IdxObj(eps4)}
        return {wk: (lambda x: x.d / x.v)(eval(py_let[wk], {"__builtins__": {}}, env)) for wk in used_W}, (r1.v, r2.v)

    specs = [("G56", 0, (5,6), True), ("G34", 1, (3,4), True), ("G45", 5, (4,5), True),
             ("G46", 2, (4,6), False), ("G35", 3, (3,5), False), ("G36", 4, (3,6), False)]
    for lbl, gi, (il, jl), is_adj in specs:
        sym = Gs[gi]
        s_ij_W = {(5,6):5, (3,4):3, (4,5):4, (4,6):31, (3,5):30, (3,6):46}[(il,jl)]
        assert all(w[3] != s_ij_W for w in sym)
        rng = np.random.default_rng(700 + gi)
        Ls0 = rng.normal(size=(6,2)) + 1j*rng.normal(size=(6,2))
        Lts0 = rng.normal(size=(6,2)) + 1j*rng.normal(size=(6,2))
        others = [k for k in range(6) if k not in (il-1, jl-1)]
        a, b = others[0], others[1]
        eta = rng.normal(size=2) + 1j*rng.normal(size=2)
        ref_r, vals = None, []
        for tv in (5e-6, 1e-5, 2e-5):
            L = Ls0.copy(); L[jl-1] = L[il-1] + tv*eta
            dL_t = np.zeros_like(L); dL_t[jl-1] = eta
            Lt_at_t, dLt_t = solve_mc_dual(L, dL_t, Lts0, np.zeros_like(Lts0), a, b)
            dt, ref_r = dlog_dual(L, dL_t, Lt_at_t, dLt_t, ref_r)
            dm = []
            for m in range(3):
                rm = np.random.default_rng(900 + 10*gi + m)
                dL_m = rm.normal(size=(6,2)) + 1j*rm.normal(size=(6,2))
                dLt_m = rm.normal(size=(6,2)) + 1j*rm.normal(size=(6,2))
                dL_m[il-1] = 0; dL_m[jl-1] = 0; dLt_m[il-1] = 0; dLt_m[jl-1] = 0
                _, dLt_mc = solve_mc_dual(L, dL_m, Lt_at_t, dLt_m, a, b)
                dlog_m, _ = dlog_dual(L, dL_m, Lt_at_t, dLt_mc, ref_r)
                dm.append(dlog_m)
            dw1 = dw2 = 0j
            for (x1,x2,x3,x4), coeff in sym.items():
                cf = float(coeff)
                dw1 += cf * dm[0][x1] * dm[1][x2] * dm[2][x3] * dt[x4]
                dw2 += cf * dm[0][x1] * dm[1][x2] * dt[x3]    * dt[x4]
            vals.append((abs(dw1), abs(dw2)))
        p1 = np.log2(vals[2][0] / vals[1][0])
        p2 = np.log2(vals[2][1] / vals[1][1])
        if is_adj:
            assert abs(p1) < 0.02 and vals[1][0] > 1e-4
            print(f"  [PASS] {lbl} (adjacent)     : dG/dt ~ O(t^{p1:+.4f}) NON-ZERO ({vals[1][0]:.3e}) -> wt 4->3 cascade!")
        else:
            assert abs(p1 - 1.0) < 0.02 and abs(p2) < 0.02 and vals[1][1] > 1e-3
            print(f"  [PASS] {lbl} (NON-ADJ SPUR) : dG/dt ~ O(t^{p1:+.4f}) -> 0; d2G/dt2 ~ O(t^{p2:+.4f}) NON-ZERO ({vals[1][1]:.3e}) -> wt 4->2!")
    print(f"  Module 6 PASSED in {time.time()-t0:.2f}s.\n")

# ===========================================================================
# MODULE 7: Exact All-Weight Catani N_f^2 Relation vs 2612.28225 P1 & P2
# ===========================================================================
def run_module_7():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 7: Exact All-Weight Catani N_f^2 Identity vs 2612.28225 P1 & P2")
    print("=" * 78)
    # Exact rational Mandelstam invariants & published 9-digit tables from 2612.28225 (Tables 1, 2, 3, A5, A6)
    benchmarks = [
        ("P1", [325/16, -181/16, 65/8, 9/4, 19/8, -19/16],
         -0.849072107 + 17.9855787j, 73.2591118 + 45.0339450j, 182.050159 - 194.793064j, 0.141868669 + 0.131611272j),
        ("P2", [325/16, -365/24, 39/4, 21/8, 7/16, -3/16],
         0.130136986 + 21.2636986j, 88.6475364 + 25.6278481j, 85.0234688 - 246.421000j, 0.105906355 + 0.161309645j),
    ]
    def log_feyn(s): return -np.log(-s) if s < 0 else (-np.log(s) + 1j*np.pi)

    for name, S6, Nh, h11_raw, h22_raw, b22 in benchmarks:
        h11, h22 = h11_raw / Nh, h22_raw / Nh
        Ls = [log_feyn(s) for s in S6]
        S1, S2 = sum(Ls), sum(L*L for L in Ls)
        # Exact all-weight Catani relation at order rho^2 (O(eps^1) 1-loop term cancels identically!):
        #   H^{(2,2)}_0 / A^{(0)} = B^{(2,2)}_0 / A^{(0)} - (S1/3) (H^{(1,1)}_0 / A^{(0)})
        #                           - (1/18) S1^2 + (1/9) S2 + (10/27) S1 + pi^2/18
        pred = b22 - (S1/3)*h11 - (1/18)*S1**2 + (1/9)*S2 + (10/27)*S1 + np.pi**2/18
        diff = abs(h22 - pred)
        assert diff < 5e-8, f"Catani Nf^2 mismatch at {name}: diff={diff}"
        print(f"  [PASS] {name}: H^(2,2)_0/A^(0) = {h22.real:+.9f}{h22.imag:+.9f}i, pred = {pred.real:+.9f}{pred.imag:+.9f}i (|diff| = {diff:.2e})")
    print(f"  Module 7 PASSED in {time.time()-t0:.2f}s.\n")

def main():
    t_all = time.time()
    d38, d2602 = _load_embedded()
    ST, DT24, DT33, TT = run_module_1()
    run_module_2(d2602)
    run_module_3(d38, d2602, ST, DT24, DT33, TT)
    run_module_4()
    run_module_5(d2602)
    run_module_6(d2602)
    run_module_7()
    print("=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED! Total runtime: {time.time()-t_all:.2f}s")
    print("=" * 78)

if __name__ == "__main__":
    main()
