#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008296:
"Does the space available to hydrogen predict its weakening of grain-boundary
cohesive strength in bcc iron?"

Claim: negative result.
Descriptors of hydrogen-free available space (e_GB, r_max, N_big/A, V_ex,void/A,
site Voronoi volume V_vor^(0), sphericity, anisotropy, gamma_GB) computed from
the relaxed H-free grain boundary fail both mathematically and empirically across
10 distinct bcc-Fe grain boundaries (plus 2 bulk cleavage planes) to quantitatively
predict the H-induced fractional reduction of peak cohesive traction across
coverages from 1 to several H atoms per structural unit.

Dependencies: Python 3 standard library, numpy, scipy only (no network, no
external file reads).
"""

import base64
import json
import math
import zlib
from collections import defaultdict

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.spatial import ConvexHull, Delaunay, Voronoi, cKDTree
from scipy.stats import pearsonr, spearmanr

EV_A2_TO_JM2 = 16.02176634
KB_EV_K = 8.617333262145e-5

# Losslessly compressed verbatim DFT records from:
# (1) Mai et al., arXiv:2605.01181 (2026), github.com/ligerzero-ai/FeGB_LightEleSegregation
#     - 7 relaxed H-free pure bcc-Fe GB POSCARs (structures/pure_GBs/*.vasp)
#     - 43 SOAP-unique H site DFT records (data/checkpoints/09_df_main_final.pkl.gz)
#       enriched with unrelaxed H-free Voronoi volume/d_NN and Fe-host displacements
# (2) Sen et al., Int. J. Hydrogen Energy 285, 157915 (2026),
#     github.com/onurcansen96/hydrogen-solution-energy-landscapes
#     - 5 PureFe host box geometries & atom counts (SCR, S3, S5, S27, S5m)
#     - All 298 PureFe single-H site records (Solution_Energy_Descriptors.txt + metadata JSONs)
PAYLOAD_B64 = """
eNqdfV2vZblx3X/p59sHJIuf86YYSfRgGIEFxA+C0BjFY1uBRqNopMCOof+eWquKe/OcvdmtewUIPX3Y5yyyWKxvFv/z04/f/+7L
H//ypx++/PGnn//X93/6+dN3//npV/LlH38RY/jyq/glRnzy++///Om7X/86P0LIXcZbeAT8/zdvv8Z/1ceQWnpZPsL/c37EnGOp
v/nN2yf9bf5E0p9I5U0euTapb+1RxwhRv9V/+BwKf6rUvHze+Hl6SIwS3/ojt1qHfs4fyuOtPFobdRmo/EJ+1JRafRs6h5aOf9/f
4iOWnNvrwLAppfQWde6l9XFgc07laSCdkwoZA73H0Y8fyzYrKTaUQlqGMIEiOpGoaywciseUpT4N2Hd8avEtpkeJNVcdsa1IPrnr
SLTZNf05eYiM0ubPCWnWQ3ga4rfa4CRyqm8Rm1dTPb7VbOKjXYcqJ9h1ojo0WszH73XnjXXEvlNsEkXeov7HiPGYemucekq3Q5xf
1c2ojxpS7MsPYn5VeWQZsm+RMUPQP2N7ZGn9IK0Ipz6wia9D3MQOpov9kUps8fjByhlKSHdDmGGp4y2Oh+7DyatiW9/yOjK/xAnm
hKERR8vLl0jbFu+GSMKR3lJQOtVlFsabqcrdECeo/JziQ4Zu6UIMTjA9DfmZ5wyTbldKj9zHyZwJE2xBWfFlpET7Of1ukkfR9YLP
xsHqNaZ1gBQwrk34MWWyEfrBtTpfbkeM65B/iX8oX6eiJ3Tk5Tsknp6pc8S+kpwKHBkS8kGF4tuUxnXImDbi6NeH0un8PbGJgzNe
RvLb8S/ao4hKvePn/NwoCS9Ddtpq1En0h7RY+vGDRr2souwyNPzk5Lek4q3LQb0aj+N2jth3/Ijqz+rIGCMek7DptV7XkfklkxNK
YBVwUfni/JKJCbmOJJOK2BWVcBLr8XvJhJWe+GVkfslURXsTZa8SQz+/ZMqiriPzS5yErknkkaqS9vwSpayK4WVkIZEKbUVSnu+t
vJBVAS4jRrzcM0aGfrc/E68qyywj6xQwufKoyp3lZd4qGu6GODt8qz5yTr08Ey/0ZeQ3f317VuLp20pcZxnyCPVVieuGRNVGY1Xi
Jklw7qKoqFVtrSQop5jGMS69K4ueI7YM6N+aorJHf5QaTmlRwVKhZVWMywiFhfJRaipNxqNBpx+f6wa2Mer6uaty8EOBxgqPkc7z
m4dJsZGWkSkVwXgtCDRpGIW8fgrM0AdMh3Po/D3l8SbQpMpVsT3ZE8pfsa9Dp37DPkEnyhjlWb11PSBlHeLvRU4Q1FGdqPZLicuI
fnlUaN9z6NQrXZKYuhyjLSM6qw7Ec2QqAdCoqlJXjdjrqmKFhO19HSncCmxqz6bzdHPbMQDShZHXAZs1SadGToOGii0PWYbULNGR
9DQ0La4MpQb1lMtpiWVVch1abxk4VtMqDETVTlXNlvak+lMKOa5DU2ZH8G+BflLOk76M6IpywO+dQ/Z72DsFqtBPQ62XcxIgG5dz
DpyGSQ81NGgNZf7Tfmtkb7Wp0zpkPwcpocozF6gNrGAsQ/rtmkdch4qTLouakNAZejCXDdJzqlLq/Nw2gawTlN9U9pfUT6aPZJ2i
ynMdOtmgQOQp0YPIihJU+8R1gD8GUwNnVSeskr9XlXnLEEguusxlaJq9nJzaAirFQ1UWX4Ywu6IKdBmyH8SuKi9kCuuY01hG8kP5
bhwDFKBFBahu+ZdfpRgW+QnJLHX0ixMkohRvL/JTxkOSugBtlZ/+E7r2KtgsPU4yd7hLVHVyHYkPdaUGVl47rHDdrxLsqCc9x+06
MFHU9FHNkXRgZGWJBeU6YihKVzUS4IcN/Y0x+gFTb0YmTqRC7ZCtKhJTX4BuhiZSobNDWa3GYxsL1M2QYaki1v1vMFj1oKp7IQeW
3A1NrKg6Ts1ACPKoYqItWDdD8wcpDyEp9YNEg2HO4jpiSMpOWWA3qOxXD9j1DIDK3ZD9HNRCSbA7IwS6SpJjDuluyKF026FiMdJ0
39MCdTM0Zw5zuHdqE/39sdLvZsihBIcjNowMVVOyQN0Mzanr3qsM71A0TcXFSb96N0SoDqat6iLQY4sqVE62yHdD59631MyZU4lR
8hPHXIbsW/p7SlHzvUJSBX98qdwN2QRhn3e1CqoN5WWL090QoXh6mtCqh2ZTI/DAindDhoVpqAc3CoZUlJTj1PNwX4YMi+dRzbwI
pZiGxJMY+W7IsHi+C7w6VYpBrYlzk+PdkP0gmUY3pWEIZD6OT+t3QxNLGVRJSf8wjRD7gnUzNH9Qz0KmMSIqtnIdyzRuhiZWxnEr
VMI19N4WrJuhiRVgtkB1F1UQkUbmxLoZmvulwiRyyeXRcw3nuu5G7Pegt7ra/gJ9r2eipmUWN0NzWeoV6PZ36PuoLs+6rJuh+YPY
9jQ41KTEukzjZmhhDfXmK2yFHHuPz6zxOjR/UPe/J9oRQdp5Ftp1wHDgMCtPV7qqVfSDhd1vhha2qDnQI1XZ0ssyhZuhuVX5UUJR
s06HRo2yYt0MnWyB+FSGZZKb/tCCdRl6tiXkb7ElVB8Xdbnk1ZYA9+hZKKstcUYZIh3yChuzHdwzxs0IFo/wi9qIsYXBaGuVQ3Wo
EXEdOXzNJkoNHVBDasxjmWhgvo7YV8ABos74gGMnvZfjO+1mxKb2BvesNIR1KQaOmZWbEfsKTkmhr6FWaRjHAVc78WbEpoZ4stqM
qtp0JLZji1OoNyOGU5WOSVqlMSNql5QDKN4NGRJtzxEjg8UInp5UGHdD9i0aEjXBclHHJoU4xXuiI3IZ4gwT7TkpNoIA0THBdjNi
sbOi2xZzF0aSk3LwZKCU7kYMCGeu6hGmAaR+zWF8dMbDLkP8FsOWCp4rTKCojn4/vjXuhiw0SnexIHwuYOfcjvmVuyGDsl3UcwSz
qeR2UMJ3/nnEgCDmlL9Ks6F62DKqku+GZmhZtz4PM7Z6UlNyfqvejXB6DIaovcDguGoDmQK1Iyp+GVkUWSk90tQqeTzrsZeRqe+x
7YItxEjJfbESNkNBhYBOXCUgDa1QpU37MTHtcBni/EK2mYPHGsImh+9Q+7gb4rcEM9RtgPpR80xlwSGHKRwuQ5x8GtwPcACHyqHG
ILQvI0Qy5hMQuD9aL+0QeqncDRFIyH01YA/7A5mTww6wOMbrEL+VeXJUxzMsomorHN9K7W7IJshD1bA4DJ2uF6MvLwOGQ59CBVyF
EViahMPSk7sRwujWwekLsAF1aBhbEijfjfBLlQKujkjDUQ9aObYp17shzq+Y3w1u0aGiAu+Y3rgZMSTbwJgZtxEVBCdSvxsyJJ5q
9R4sS6EC9LCvTBTcDmUYUVlNENqaJZ72OkPCryM2PwqdBomqQypJ02F43Y7Yl4apVZhkWbe/xPNL+W5oToKadTDxkaJ0WWZ+M0Ss
hq2v6rPwB1XneWgJWP06RBtlzIBx+pLWrO8a2XCL5DMc+qpWM7yWMSTlF1OlqJqmo/8U9Qg1MOymFoZuIyIIzePYVW1GJn8ytB4y
rSpUbCOK7hZPGcLppiMbTWCV9gJlBreE4l8xR3byhGz5rKrcn0zfDYrRgFAlc0bKb5lDI5RgEgJxLfraAzpIp9PNMlWImpnQUlHU
mYhVx1psFm3QttTNLpCjgoBP8jPYO6W8eoPILHPlbuomNVlg92U1Nqgb4N+bRFQuZdBQzcc+vXdGq4jFTGyqiOFGuB7V8605MUuC
hBqluWJjfp+hoODcQKEGZkdjcYHdR6anpUKETrh6Jq4AlAKw5lUlMLLTEHXwwGUWJOFg3bbAUDAE7bSpYvJkHFOjIYdoqRdlVkYx
hGndjmR1N2OmwBDh9lLGq+zpxXcXpvob/0xMf6p2s5izMlJBrAZrLJY01T11ThKowACfrFPuySjDBIsSCGkuhURqCB6zB5fhvah3
z+2tiO0quxQVGk5yBhqxvZYZVU5lfO0zWSlbWCkm+sVpmqSKxYKInJgu1s1U1jI1PlRN0pDOI5poGYkGprp5eogtLAKiJIYExKSE
jBBN4eVkOVDjZiSCcXJ0uWqY6OctpGoyZ+Cs05GG76hUQ7KfRFeTIoDDdGmdwec4ajUNkBH8x/Yq9TuG1LYMbujkWpgfiqX4SM2O
VLMhVeY5pZqXyulB5mJ6nXnOejCSyu5qwhwZL/UclecYGgYdxANHmaFpRH8n8Sqz24gb0XdU3Vm7k7wYxfVg0kHMRnHbJ98munPq
DvPAY3MTD40anZ3+oSq8nCdLIHsDlqhwvUKWk42asVFgcLqk7C6SMl/JxnyWlwxOPAZBmFeASLCUZTU/mQxOsah/6vnRIT3kofrp
iIHRbqR+RFS0y5SYaVQmROCs6IiStzpQyM2ELKIKSudiAUOIiIIkjR5d+rWwR0eZB74wzzkKMyMqWIZF9iElEo+18kxjZlIPfp2S
Bc4iREtXy0/g/ohMcVSMX7syoY60GIfLS7WXyOS6PXqw1BLSc1gcinYHJB9HlKHSmOKSMRcVl4hEdvVJgrvdKokZcxuwXXREj/vo
jjRoSYgexoFQPKbp8lyPArZDeRpaDNzSivORSn8qAVV5gsz3IcMKPXVIlvaWAytuzKaLaknTzAlVJ65DI4/qbKTGAnWU8mBHOlWP
nDoO1LgxTpUrX+RvytGqdKIy/JautR/AF9S1ZLAZIaqzuAWMrexb6WmVYVsza4BQSwQLEUopZVkKh5TNcqf7oxOpaak2CvBoMlVS
9p0+kRq924po+ViLg5TdOt0pqJ5U8lJspNAVCeQIuyg8lSjB3YuZXkRPva9QyokJMQhVI3okz2qoN56cbHlIPVtpqV3CWlDaAata
hexYsrEIk6IqQVVFQhZnmR9CSgEeMGYjQ5b5gUjNzODpRxsSuBfFWoifqgyJ5/RAImTwkYmUNhaKk0RWQqOioIynUq3UEKFICA+2
1pbCIAoMKIOifPmcedZ/KZaKVAn6nIoMlKDIN6raj08lSAITz0aWLDIFO+vckG7UifclE4k5RCt7qUjIzG8xsqbqGlmurppiLPse
ud4uzFOqVEhpwSKRoBaH2oRj2XdyX4I5Rdmu3LxUImA3UL+E1GMJraxZ2VLgX6oEV7NTzrQ54+MN3IeIW8nnhjAiUwdCcwLLtI9n
KGWyxKITpAj68i0yZuCQusBSnlPAebBMROpYq7uwv8EqS3oM/am4Sw1oxIWLbnA5y4aMRnoCKIpVva7kU0tI5SGltGrrs8SGbvRQ
ynZIXBWLS6kCjWE9SQNDuqL6KrfilyjfllsogejUPS8BTZX0yqg1XitEhXnMjgrR3nNbqrMQOYciUsNTpxaP1Hzk4htDWfjK0whK
0yDP+aUzrBSFmV8ktxQONv5aBoajnXqxISr/+SWVV40DLbQzM0/VT8fFR8oyBbVUYBXgT7UJzio5VgeoD5V8pC71c6qgy8jMtWYq
J6ueQ2ZTNa993NaiNmT8UKcEByqFIMvMGrbAKlIxlJah8YD1y6KYbHWnc9JMoacyR/oCVVA3iQCaah/E/pcFIYeq/+tzLC4FdPSx
WOOahgUJJk111wZCFT60TlDoKTYMNZ3OSlZEWgPCDjZ2VjAU7FKgQYr59HU38ElFRds6dPKdav7ATHBpIeQnBtMz0MWH4slhVFcI
FEQq/LyWIIIIaiinOXZ+ybkImWA1b8ryHWOjPIdWug9YEoFIamOf5aVkJJ05DF0OnQqhsDalNqwAua4wZCEFmAmpGx9ajw2yLSjR
iVAk7Sw9LdgtVWBW11tM9/jvKct0LFbNRLUL1u0YyP/lPodWIJVjEME2JPLEMFAxxQKUGHsqL1WTpvtIXLhTZzfUPhxzRNZSUbV2
8GsVBuNZKVQgb1UYJcYZ1QdI635AuyUzVPAtWdhW6af/FmP2teVbKG1BsFRHqm6jPO1iGJwgh0pdaKFcEVGUAf9Z172yJuRoGeZB
Y2z9mnJggAmhQyIljBdBpvpR5tjCgvBm1b6l3x2WqjKeg6yeRPah3J7FqVq+VtalZzWn50MXGKixoVU6ofqjIsKiY6qmenkq1K1q
ahYfGuv5Uee0DVpasY62iidUx6iWm0PP0imiaBIhzLqWBGdW8RXx8KaOnWumQB2JIyodwlmvLPR0ig/E9MxPFr/UvU7t6YSozQcj
14bWMwyeqYzxKP3VBqnPJzXF0X0oPfMMywYTi89zflYhAeXoPnROnIa10LBUHyg+nR4UKKLwwMbCeJJmFh9EQkWeirDJS2Ipdowt
JxUMw/IA3UuYJeuCsSj1AXzoRUinHBmLDCWvswCX1ZLTHHqu61YHRX27BKGVxrIhOsE4UFvFkV6f5EVgKCmhUm8pgUbKEimc83Pn
B92nLl4+rm72ClPAlfkYQcmYWka4TfNvX37+3Z9/+FlNmf/89K+//fTd63Wat0//+6frx59/+Vmyjv35P/74gw7+/Jff6l++/9MP
33/6Dpn4/vbpX//7f/n0HeoS3z79159/+NdP332GK1qLTubTP9tYUtdG//Y//+9PfwqfvvvDX37/ex36h384/hsDn77rCOAoh2EI
31LNWurbp7/76ac//bP+XX/gn/QbmXVQ+MsvP32nBmLDBZRP//hPn76Dd9tRc/LpFwF/i+pkqL3/6Re/5N8qdL/+y1/gt5WNIsb+
7ctvf+IMmcjQv/4fzj/gysXbp3/54cs//+7nP3758ft/n1OdH/38lx/to7++vZOcqb+bnLGjZNLJqZZ6zOpTfJuc6u7yWwc549ep
SSsZG+DUREh5R80y0klM1NLGhZgSMf2DmAUy8Z3EfA76H8R8+hi8WTfERL3pQUw9Qwsx1beSyZsMFakl8TfwJkOgk5iqt8YNMdWv
VuXprNlLAU85MaMKQDmIqR5obQsxu8oMp6byJS5RnNRUaVQXaqahCu6d1Hwq8ziIWT4rMUP4jE8//+6XnyEfPquZfpL0d3/480HS
oo5qOkiqkmwhaQ4IOc7jrpyiNtMkaWVctk2qskY4tElYdXwCYpKTsFWl2UnYZIRFjVyZZG2C2wskK1hP5x4XHo0gjpNV1Zt0Iyuq
M2RkOcmKDF1cyKqSVl7IioOX1WR4pqxamGqzpg8Rt72ftspRasie7JpRfjtpq7o8Q+0ctKXDdpAWxdjxFAAq8trXaYuQfD1Y1qL+
97QtFXWNk7ZDsMGTtDmop7GQtjds8CtpB9JCz6RVaRRUVX+ItCO9n20HNYJzrWpnnOmDa1tEvv6gbBm4cXSQNvXeF9kaUGz6Kg+e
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
npHB8HUq9cJb3DJBrr4c6b/5zV//P8qon4I=
"""


def load_payload():
    raw = zlib.decompress(base64.b64decode("".join(PAYLOAD_B64.split())))
    return json.loads(raw.decode("utf-8"))


def grouped_loocv(X, y, groups, alpha=0.0):
    """Grouped leave-one-GB-out cross-validation with fold-internal standardization."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    uniq_g = sorted(set(groups))
    preds = np.zeros_like(y, dtype=float)
    for g in uniq_g:
        test = np.array([gr == g for gr in groups])
        train = ~test
        Xtr, ytr, Xte = X[train], y[train], X[test]
        mu = Xtr.mean(axis=0)
        sd = Xtr.std(axis=0)
        sd[sd < 1e-12] = 1.0
        Ztr = (Xtr - mu) / sd
        Zte = (Xte - mu) / sd
        Atr = np.column_stack([np.ones(len(Ztr)), Ztr])
        Ate = np.column_stack([np.ones(len(Zte)), Zte])
        reg = np.diag([0.0] + [alpha] * Ztr.shape[1])
        coef = np.linalg.solve(Atr.T @ Atr + reg, Atr.T @ ytr)
        preds[test] = Ate @ coef
    ss_res = float(np.sum((y - preds) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    rmse = float(np.sqrt(np.mean((y - preds) ** 2)))
    return r2, rmse, preds


def compute_gb_voids_periodic(lat, cart, a0=2.832, z_halfwidth=2.5, r_merge=0.35):
    """
    Compute relaxed H-free GB excess length e_GB and Voronoi/Delaunay interstitial
    void statistics directly from periodic slab DFT coordinates (matching the
    polyhedral/Voronoi void-clustering protocol with merge radius 0.35 A).
    """
    lat = np.asarray(lat, dtype=float)
    cart = np.asarray(cart, dtype=float)
    z_center = 0.5 * (cart[:, 2].min() + cart[:, 2].max())
    shifts = np.array(
        [ix * lat[0] + iy * lat[1] for ix in (-1, 0, 1) for iy in (-1, 0, 1)]
    )
    pts = np.vstack([cart + s for s in shifts])

    # Delaunay tetrahedra circumcenters = Voronoi vertices (interstitial void centers)
    mask_slab = np.abs(pts[:, 2] - z_center) < (z_halfwidth + 5.0)
    sub_pts = pts[mask_slab]
    tri = Delaunay(sub_pts)
    P = sub_pts[tri.simplices]
    p0 = P[:, 0, :]
    A = P[:, 1:, :] - p0[:, None, :]
    b = 0.5 * np.sum(A ** 2, axis=2)
    det = np.linalg.det(A)
    valid = np.abs(det) > 1e-6
    A, b, p0 = A[valid], b[valid], p0[valid]
    cc_rel = np.linalg.solve(A, b[:, :, None])[:, :, 0]
    cc = p0 + cc_rel
    radii = np.linalg.norm(cc_rel, axis=1)

    inv_lat = np.linalg.inv(lat)
    frac = cc @ inv_lat
    in_cell = (
        (frac[:, 0] >= 0.0)
        & (frac[:, 0] < 1.0)
        & (frac[:, 1] >= 0.0)
        & (frac[:, 1] < 1.0)
        & (np.abs(cc[:, 2] - z_center) <= z_halfwidth)
        & (radii < 2.5)
    )
    cc, radii = cc[in_cell], radii[in_cell]

    # Empty-sphere check against all periodic Fe images
    tree = cKDTree(pts)
    d_near, _ = tree.query(cc, k=1)
    good = np.abs(d_near - radii) < 1e-3
    cc, radii = cc[good], radii[good]

    # Greedy periodic clustering within r_merge keeping largest circumradius
    order = np.argsort(-radii)
    cc, radii = cc[order], radii[order]
    kept_cc, kept_r = [], []
    for c, r in zip(cc, radii):
        if not kept_cc:
            kept_cc.append(c)
            kept_r.append(r)
            continue
        karr = np.asarray(kept_cc)
        diff = karr - c
        dmin = min(float(np.linalg.norm(diff + s, axis=1).min()) for s in shifts)
        if dmin >= r_merge:
            kept_cc.append(c)
            kept_r.append(r)
    kept_r = np.asarray(kept_r, dtype=float)

    # Atomic Voronoi volumes for GB excess length e_GB
    area = float(np.linalg.norm(np.cross(lat[0], lat[1])))
    zero_idx = 4  # shift [0, 0, 0] in (-1,0,1) x (-1,0,1)
    n_at = len(cart)
    vor = Voronoi(pts)
    fe_vols = np.full(n_at, np.nan)
    for i in range(n_at):
        pid = zero_idx * n_at + i
        reg = vor.regions[vor.point_region[pid]]
        if -1 not in reg and len(reg) > 0:
            fe_vols[i] = ConvexHull(vor.vertices[reg]).volume

    z_min, z_max = cart[:, 2].min(), cart[:, 2].max()
    in_bulk = (
        (cart[:, 2] - z_min > 4.0)
        & (z_max - cart[:, 2] > 4.0)
        & (np.abs(cart[:, 2] - z_center) > 4.0)
        & np.isfinite(fe_vols)
    )
    v_bulk = float(np.median(fe_vols[in_bulk])) if in_bulk.sum() >= 4 else (a0 ** 3) / 2.0
    in_gb_slab = (
        (cart[:, 2] - z_min > 4.0) & (z_max - cart[:, 2] > 4.0) & np.isfinite(fe_vols)
    )
    e_gb = float(np.sum(fe_vols[in_gb_slab] - v_bulk) / area)

    r_T_bulk = (math.sqrt(5.0) / 4.0) * a0  # bcc tetrahedral circumradius = 1.5831 A
    big_voids = kept_r[kept_r > r_T_bulk + 0.05]
    vex_void_A = float(
        np.sum((4.0 / 3.0) * math.pi * (np.maximum(kept_r, r_T_bulk) ** 3 - r_T_bulk ** 3))
        / area
    )
    return {
        "area": area,
        "v_bulk": v_bulk,
        "e_gb": e_gb,
        "r_max": float(kept_r.max()),
        "n_big": int(len(big_voids)),
        "nbig_A": float(len(big_voids) / area),
        "vex_A": vex_void_A,
    }


def section_1_exact_theorems():
    print("=" * 84)
    print("SECTION 1: EXACT COHESIVE-ZONE (UBER) & ENVELOPE-MAXWELL IDENTITIES")
    print("=" * 84)
    # 1A. Verify UBER identities numerically for representative (W_sep, lambda)
    W0, lam0 = 3.436, 0.614  # J/m^2, A
    # f_UBER(delta) = W * (1 - (1 + delta/lam) * exp(-delta/lam))
    # sigma(delta) = df/ddelta = (W / lam^2) * delta * exp(-delta/lam)
    # dsigma/ddelta = (W / lam^2) * (1 - delta/lam) * exp(-delta/lam) = 0 at delta* = lam
    d_star = brentq(
        lambda d: (W0 / lam0 ** 2) * (1.0 - d / lam0) * math.exp(-d / lam0),
        0.01,
        5.0,
        xtol=1e-15,
    )
    res_max = minimize_scalar(
        lambda d: -((W0 / lam0 ** 2) * d * math.exp(-d / lam0)),
        bounds=(0.01, 5.0),
        method="bounded",
    )
    sig_num = (W0 / lam0 ** 2) * d_star * math.exp(-d_star / lam0)
    sig_exact = W0 / (math.e * lam0)
    k_coh = W0 / (lam0 ** 2)
    sig_stiff = math.sqrt(W0 * k_coh) / math.e
    assert abs(d_star - lam0) < 1e-13
    assert abs(res_max.x - lam0) < 1e-6
    assert abs(sig_num - sig_exact) < 1e-12
    assert abs(sig_exact - sig_stiff) < 1e-12
    print(f"  UBER identity check: delta* = {d_star:.12f} == lambda = {lam0:.12f}")
    print(f"  sigma_max = W/(e*lambda) = sqrt(W*k_coh)/e = {sig_exact * 10.0:.6f} GPa (err < 1e-12)")

    # 1B. Numerical verification of the proved Envelope-Maxwell identity:
    #     d sigma_max(c_H) / d c_H = [partial mu_H(delta, c_H) / partial delta]_{delta=delta*(c_H)}
    # Tested on a smooth coupled interfacial free-energy functional (pure mathematical
    # verification of the theorem, illustrating sign-reversal via non-monotonic EMT embedding).
    def check_envelope_maxwell(n0_bar, n_opt, u0, u_decay, c_val, label):
        W_h, lam_h = 0.25, 0.60  # eV/A^2, A
        alpha_n = 0.70  # electron-density decay rate with opening delta [A^-1]
        kappa_e = 12.0  # EMT curvature around optimal density n_opt [eV / (e/A^3)^2]

        def n_bar(d):
            return n0_bar * math.exp(-alpha_n * d)

        def dn_dd(d):
            return -alpha_n * n_bar(d)

        def d2n_dd2(d):
            return (alpha_n ** 2) * n_bar(d)

        def deps_dd(d):
            return kappa_e * (n_bar(d) - n_opt) * dn_dd(d)

        def d2eps_dd2(d):
            return kappa_e * (dn_dd(d) ** 2 + (n_bar(d) - n_opt) * d2n_dd2(d))

        def u_HH(d):
            return u0 * math.exp(-u_decay * d)

        def du_dd(d):
            return -u_decay * u_HH(d)

        def d2u_dd2(d):
            return (u_decay ** 2) * u_HH(d)

        def sigma(d, c):
            s0 = (W_h / lam_h ** 2) * d * math.exp(-d / lam_h)
            return s0 + c * deps_dd(d) + 0.5 * (c ** 2) * du_dd(d)

        def dsigma_dd(d, c):
            ds0 = (W_h / lam_h ** 2) * (1.0 - d / lam_h) * math.exp(-d / lam_h)
            return ds0 + c * d2eps_dd2(d) + 0.5 * (c ** 2) * d2u_dd2(d)

        def dmu_dd(d, c):
            return deps_dd(d) + c * du_dd(d)

        def sigma_max_of(c):
            d_root = brentq(lambda d: dsigma_dd(d, c), 0.05, 3.0, xtol=1e-14)
            return sigma(d_root, c), d_root

        s_c, d_c = sigma_max_of(c_val)
        hc = 1e-6
        s_p, _ = sigma_max_of(c_val + hc)
        s_m, _ = sigma_max_of(c_val - hc)
        fd_slope = (s_p - s_m) / (2.0 * hc)
        exact_slope = dmu_dd(d_c, c_val)
        err = abs(fd_slope - exact_slope)
        assert err < 1e-10, f"Envelope-Maxwell error {err}"
        print(
            f"  [{label:30s}] delta*={d_c:.4f} A | "
            f"d(sigma_max)/dc_H = {fd_slope:+.8f} | "
            f"d(mu_H)/ddelta|_* = {exact_slope:+.8f} | err={err:.2e}"
        )
        return exact_slope

    # Case A: Open EMT-optimal site at low c_H (n_bar(delta*) < n_opt) -> POSITIVE slope (strengthening!)
    slope_pos = check_envelope_maxwell(
        n0_bar=0.22, n_opt=0.20, u0=0.0, u_decay=1.0, c_val=0.05,
        label="Open EMT-optimal (low c_H)",
    )
    # Case B: Cramped site at low c_H (n_bar(delta*) > n_opt) -> NEGATIVE slope (immediate weakening)
    slope_neg1 = check_envelope_maxwell(
        n0_bar=0.45, n_opt=0.20, u0=0.0, u_decay=1.0, c_val=0.05,
        label="Cramped high-rho0 (low c_H)",
    )
    # Case C: Same open site at high multi-H crowding (u_HH'(delta*) < 0) -> SIGN FLIP to strong weakening!
    slope_neg2 = check_envelope_maxwell(
        n0_bar=0.22, n_opt=0.20, u0=3.5, u_decay=1.2, c_val=0.30,
        label="Same open site + H-H crowding",
    )
    assert slope_pos > 0.0 and slope_neg1 < 0.0 and slope_neg2 < 0.0
    print("  Verified: Envelope-Maxwell identity holds to < 1e-9 and changes sign with (n_bar - n_opt) and u_HH'(delta*).\n")


def section_2_guzman_audit():
    print("=" * 84)
    print("SECTION 2: UBER & RICE-WANG AUDIT OF AZOCAR GUZMAN & JANISCH (2020, 2024)")
    print("=" * 84)
    # Table I + lossless RGB pixel-calibrated Figs. 4, 5, 6, 12 of arXiv:2403.04741:
    # (theta, H/SU, c_H [at/A^2], E_sol [eV/at], W_sep [J/m^2], sigma_rel [GPa], sigma_rig [GPa])
    s5 = [
        (0.00, 0.00, 0.00, float("nan"), 3.436, 20.58, 22.07),
        (0.08, 0.25, 0.02, -0.263, 3.371, 20.38, 23.12),
        (0.17, 0.50, 0.04, -0.267, 3.325, 20.24, 23.27),
        (0.25, 0.75, 0.06, -0.258, 3.260, 20.02, 23.92),
        (0.33, 1.00, 0.08, -0.258, 3.208, 19.43, 23.64),
        (0.50, 1.50, 0.12, -0.204, 2.831, 18.66, 20.46),
        (0.67, 2.00, 0.16, -0.156, 2.454, 15.34, 19.07),
        (1.00, 3.00, 0.24, -0.159, 2.383, 14.05, 19.61),
        (1.33, 4.00, 0.31, -0.101, 1.219, 8.19, 11.12),
    ]
    s3 = [
        (0.00, 0.00, 0.00, float("nan"), 4.750, 29.05, 30.53),
        (1.00, 1.00, 0.10, -0.112, 4.122, 28.13, 28.13),
        (1.50, 1.50, 0.15, +0.019, 3.553, 24.19, 22.72),
        (2.00, 2.00, 0.20, +0.127, 2.778, 21.36, 21.36),
    ]

    derived = {}
    for name, rows in [("Sigma5(310)", s5), ("Sigma3(112)", s3)]:
        W0, s0, sr0 = rows[0][4], rows[0][5], rows[0][6]
        lam0 = (W0 / (math.e * s0)) * 10.0  # A
        print(f"\n  {name}: W0={W0:.3f} J/m^2, sigma0={s0:.2f} GPa, lambda0={lam0:.4f} A")
        print(
            f"  {'th':>4s} {'H/SU':>4s} {'cH':>4s} | {'Esol':>6s} {'Wsep':>5s} {'dW%':>6s} "
            f"{'eta':>5s} {'E_FS':>6s} | {'sig':>5s} {'ds%':>6s} {'alp_s':>5s} | "
            f"{'lam':>5s} {'l/l0':>5s} | {'rig%':>6s}"
        )
        dmap = {}
        for th, hsu, ch, es, W, sig, srig in rows:
            dW_pct = 100.0 * (W0 - W) / W0
            ds_pct = 100.0 * (s0 - sig) / s0
            dr_pct = 100.0 * (sr0 - srig) / sr0
            lam = (W / (math.e * sig)) * 10.0
            eta = ((W0 - W) / (ch * EV_A2_TO_JM2)) if ch > 0 else float("nan")
            efs = (es - eta) if (ch > 0 and math.isfinite(es)) else float("nan")
            alp = (ds_pct / 100.0) / ch if ch > 0 else float("nan")
            # Exact UBER closure check
            ds_check = 100.0 * (1.0 - (1.0 - dW_pct / 100.0) * (lam0 / lam))
            assert abs(ds_check - ds_pct) < 1e-10
            dmap[hsu] = {
                "cH": ch, "Esol": es, "W": W, "dW_pct": dW_pct, "eta": eta, "E_FS": efs,
                "sig": sig, "ds_pct": ds_pct, "alp": alp, "lam": lam, "lam_ratio": lam / lam0,
                "dr_pct": dr_pct,
            }
            print(
                f"  {th:4.2f} {hsu:4.2f} {ch:4.2f} | {es:+6.3f} {W:5.3f} {dW_pct:6.2f} "
                f"{eta:5.3f} {efs:+6.3f} | {sig:5.2f} {ds_pct:6.2f} {alp:5.2f} | "
                f"{lam:5.3f} {lam/lam0:5.3f} | {dr_pct:+6.2f}"
            )
        derived[name] = dmap

    # Assertions on matched H/SU inversion (1.0, 1.5, 2.0 H/SU)
    for hsu in (1.0, 1.5, 2.0):
        r3 = derived["Sigma3(112)"][hsu]
        r5 = derived["Sigma5(310)"][hsu]
        ratio_eta = r3["eta"] / r5["eta"]
        assert r3["eta"] > r5["eta"] * 1.5, f"Expected eta(S3) > 1.5*eta(S5) at {hsu} H/SU"
        assert r3["dW_pct"] > r5["dW_pct"], f"Expected dW%(S3) > dW%(S5) at {hsu} H/SU"
        assert r3["dr_pct"] > r5["dr_pct"], f"Expected rigid loss(S3) > rigid loss(S5) at {hsu} H/SU"
        print(
            f"  Matched {hsu:.1f} H/SU: eta(S3)/eta(S5) = {r3['eta']:.3f}/{r5['eta']:.3f} = {ratio_eta:.2f}x | "
            f"dW%: {r3['dW_pct']:.1f}% vs {r5['dW_pct']:.1f}% | "
            f"ds_rel%: {r3['ds_pct']:.1f}% vs {r5['ds_pct']:.1f}% | "
            f"ds_rig%: {r3['dr_pct']:+.1f}% vs {r5['dr_pct']:+.1f}%"
        )

    assert derived["Sigma5(310)"][1.0]["dr_pct"] < -5.0  # rigid strengthening at 1 H/SU!
    assert derived["Sigma3(112)"][1.5]["ds_pct"] > derived["Sigma5(310)"][1.5]["ds_pct"]
    assert derived["Sigma3(112)"][2.0]["ds_pct"] > derived["Sigma5(310)"][2.0]["ds_pct"]

    # Check thermodynamic constancy of implied free-surface energy on Sigma3(112)
    efs_s3 = [derived["Sigma3(112)"][h]["E_FS"] for h in (1.0, 1.5, 2.0)]
    assert np.std(efs_s3) < 0.015
    print(f"  Implied Sigma3(112) free-surface energy E_sol^FS = {np.mean(efs_s3):+.3f} +/- {np.std(efs_s3):.3f} eV/H")
    print(f"  Clean baseline amplification W0(S3)/W0(S5) = {4.750 / 3.436:.3f}x; lambda(2 H/SU)/lambda0 on S3 = {derived['Sigma3(112)'][2.0]['lam_ratio']:.3f}")

    # Cross-interface comparison with Guzman (2020) bulk cleavage planes (e_GB = 0)
    comp = [
        ("Bulk (111) [Guzman 2020]", 0.00, 0.29, 45.0),
        ("Bulk (001) [Guzman 2020]", 0.00, 0.25, 36.0),
        ("Sigma3(112) 2 H/SU [2024]", 0.16, 0.20, derived["Sigma3(112)"][2.0]["ds_pct"]),
        ("Sigma5(310) 3 H/SU [2024]", 0.31, 0.24, derived["Sigma5(310)"][3.0]["ds_pct"]),
        ("Sigma5(310) 4 H/SU [2024]", 0.31, 0.31, derived["Sigma5(310)"][4.0]["ds_pct"]),
    ]
    print("\n  Cross-interface per-coverage sensitivity alpha_sigma = (-Delta sigma / sigma0) / c_H:")
    alps = []
    for nm, egb, ch, pct in comp:
        alp = (pct / 100.0) / ch
        alps.append(alp)
        print(f"    {nm:28s}: e_GB={egb:.2f} A, c_H={ch:.2f} at/A^2, loss={pct:5.2f}% -> alpha_sigma={alp:.3f} A^2/at")
    # Strictly anti-monotonic up to 0.24 at/A^2!
    assert alps[0] > alps[1] > alps[2] >= alps[3]
    print("  Verified: alpha_sigma is anti-monotonic with e_GB across bulk (111), bulk (001), S3(112), S5(310) up to c_H=0.24 at/A^2.\n")


def section_3_mai2026(payload):
    print("=" * 84)
    print("SECTION 3: MAI ET AL. (2026) 6-GB POSCAR VOID ANALYSIS, COUNTEREXAMPLES & LOOCV")
    print("=" * 84)
    # 3A. Compute H-free available-space descriptors directly from embedded pure GB POSCARs
    pure_geom = {}
    print("  Relaxed H-free GB geometry computed directly from DFT POSCARs (a0 = 2.832 A):")
    print(f"  {'GB':16s} | {'Area':>5s} | {'e_GB(A)':>7s} | {'r_max(A)':>8s} | {'Nbig':>4s} | {'Nbig/A':>6s} | {'Vex/A':>6s}")
    for gb in sorted(payload["mai_pure_poscars"]):
        p = payload["mai_pure_poscars"][gb]
        g = compute_gb_voids_periodic(p["lat"], p["cart"], a0=2.832, z_halfwidth=2.5, r_merge=0.35)
        pure_geom[gb] = g
        print(
            f"  {gb:16s} | {g['area']:5.2f} | {g['e_gb']:7.3f} | {g['r_max']:8.4f} | "
            f"{g['n_big']:4d} | {g['nbig_A']:6.3f} | {g['vex_A']:6.3f}"
        )

    # 3B. Audit all 43 unique H sites
    all_sites = payload["mai_h_sites"]
    n_tot = len(all_sites)
    sub_sites = [s for s in all_sites if s["type"] != "int"]
    outliers = [s for s in all_sites if s["type"] == "int" and s["RW"] >= 1.5]
    clean = [s for s in all_sites if s["type"] == "int" and s["RW"] < 1.5]
    assert n_tot == 43 and len(sub_sites) == 3 and len(outliers) == 1 and len(clean) == 39
    assert outliers[0]["job"] == "S9-RA110-S2-21-iH-site-70" and outliers[0]["WH"] > 9.0
    print(
        f"\n  Site audit: {n_tot} unique H sites = {len(clean)} clean interstitial + "
        f"{len(sub_sites)} substitutional + {len(outliers)} SCF outlier "
        f"({outliers[0]['job']}, W_H={outliers[0]['WH']:.3f} J/m^2, R_W={outliers[0]['RW']:.3f})."
    )

    recs = []
    for s in clean:
        gb = s["gb"]
        g = pure_geom[gb]
        A = s["area"]
        dW_eV = (s["WH"] - s["W0"]) * A / EV_A2_TO_JM2
        sensW = (1.0 - s["RW"]) * A
        sensA = (1.0 - s["RA"]) * A
        r = dict(s)
        r.update({
            "e_gb": g["e_gb"], "r_max": g["r_max"], "nbig_A": g["nbig_A"], "vex_A": g["vex_A"],
            "dW_eV": dW_eV, "sensW": sensW, "sensA": sensA,
        })
        recs.append(r)

    # 3C. GB-level aggregation (N=6 GBs) & explicit counterexamples
    by_gb = defaultdict(list)
    for r in recs:
        by_gb[r["gb"]].append(r)

    kT300 = KB_EV_K * 300.0
    gb_rows = []
    gb_map = {}
    print("\n  GB-level summary across 6 CSL GBs (clean interstitial sites):")
    print(
        f"  {'GB':15s} {'N':>2s} | {'eGB':>5s} {'rMax':>5s} {'nBig':>5s} {'Vex':>5s} {'gGB':>4s} | "
        f"{'sensW_300K':>10s} {'sensW_mean':>10s} {'sensW_max':>9s} {'dW_min':>7s} | {'sensA_mean':>10s}"
    )
    for gb in sorted(by_gb):
        rs = by_gb[gb]
        es = np.array([r["Eseg"] for r in rs])
        w300 = np.exp(-(es - es.min()) / kT300)
        w300 /= w300.sum()
        sw = np.array([r["sensW"] for r in rs])
        dw = np.array([r["dW_eV"] for r in rs])
        sa = np.array([r["sensA"] for r in rs])
        r0 = rs[0]
        row = {
            "gb": gb, "N": len(rs), "gGB": r0["gGB"], "W0": r0["W0"],
            "e_gb": r0["e_gb"], "r_max": r0["r_max"], "nbig_A": r0["nbig_A"], "vex_A": r0["vex_A"],
            "Vvor0_max": float(np.max([r["Vvor0"] for r in rs])),
            "coord_mean": float(np.mean([r["Coord"] for r in rs])),
            "sensW_300K": float(np.sum(w300 * sw)),
            "sensW_mean": float(sw.mean()),
            "sensW_max": float(sw.max()),
            "dW_min": float(dw.min()),
            "sensA_mean": float(sa.mean()),
        }
        gb_rows.append(row)
        gb_map[gb] = row
        print(
            f"  {gb:15s} {row['N']:2d} | {row['e_gb']:5.3f} {row['r_max']:5.3f} "
            f"{row['nbig_A']:5.3f} {row['vex_A']:5.2f} {row['gGB']:4.2f} | "
            f"{row['sensW_300K']:+10.3f} {row['sensW_mean']:+10.3f} {row['sensW_max']:+9.3f} "
            f"{row['dW_min']:+7.3f} | {row['sensA_mean']:+10.3f}"
        )

    # Assert the 3 explicit counterexample pairs!
    s5_310 = gb_map["S5_RA001_S310"]
    s11_332 = gb_map["S11_RA110_S3_32"]
    s3_112 = gb_map["S3_RA110_S1_12"]
    s3_111 = gb_map["S3_RA110_S1_11"]
    s5_210 = gb_map["S5_RA001_S210"]

    assert s5_310["e_gb"] > s11_332["e_gb"] and s5_310["r_max"] > s11_332["r_max"] and s5_310["gGB"] > s11_332["gGB"]
    assert s5_310["sensW_300K"] < 0.0 < s11_332["sensW_300K"] and s5_310["sensW_mean"] < s11_332["sensW_mean"]
    assert s3_112["e_gb"] < s3_111["e_gb"] and s3_112["r_max"] < s3_111["r_max"]
    assert s3_112["sensW_300K"] > s3_111["sensW_300K"] and s3_112["sensW_300K"] > s5_310["sensW_300K"]
    assert s5_310["r_max"] > s5_210["r_max"] and s5_210["sensW_300K"] > s5_310["sensW_300K"]
    assert s5_210["dW_min"] < s5_310["dW_min"]
    print("  Verified all 3 GB counterexample pairs: S5(310) vs S11(332), S3(112) vs S3(111)/S5(310), S5(310) vs S5(210).")

    # 3D. GB-level LOOCV (N=6 GBs)
    print("\n  GB-level LOOCV (N=6 GBs):")
    g_groups = [g["gb"] for g in gb_rows]
    hfree_gb_feats = ["e_gb", "r_max", "nbig_A", "vex_A", "Vvor0_max", "gGB"]
    for targ in ("sensW_300K", "sensW_mean", "sensW_max", "sensA_mean"):
        y = np.array([g[targ] for g in gb_rows])
        print(f"    Target: {targ} (std={y.std():.3f})")
        for feat in hfree_gb_feats + ["W0", "coord_mean"]:
            x = np.array([[g[feat]] for g in gb_rows])
            r2, rmse, _ = grouped_loocv(x, y, g_groups, alpha=0.0)
            rho = spearmanr(x[:, 0], y).statistic
            pr = pearsonr(x[:, 0], y).statistic
            print(f"      {feat:10s}: rho={rho:+.3f} r={pr:+.3f} | LOOCV R^2={r2:+.3f}, RMSE={rmse:.3f}")
            if targ in ("sensW_300K", "sensA_mean") and feat in hfree_gb_feats:
                assert r2 < 0.0, f"Expected negative LOOCV R^2 for {feat} on {targ}, got {r2}"

    # Verify honest nuance on worst-case single site sensW_max
    y_max = np.array([g["sensW_max"] for g in gb_rows])
    r2_vex_max, _, _ = grouped_loocv(np.array([[g["vex_A"]] for g in gb_rows]), y_max, g_groups, alpha=0.0)
    assert r2_vex_max > 0.70

    # 3E. Site-level grouped-by-GB LOOCV (N=39 clean interstitial sites, 6 held-out GB folds)
    print("\n  Site-level grouped-by-GB LOOCV (N=39 clean interstitial sites, 6 unseen-GB folds):")
    s_groups = [r["gb"] for r in recs]
    fsets = [
        ("H-free: e_gb only", ["e_gb"], 0.0),
        ("H-free: r_max only", ["r_max"], 0.0),
        ("H-free: Vvor0 only", ["Vvor0"], 0.0),
        ("H-free: dNN0 only", ["dNN0"], 0.0),
        ("H-free: gGB only", ["gGB"], 0.0),
        ("H-free: ALL space (Ridge=1)", ["e_gb", "r_max", "nbig_A", "vex_A", "Vvor0", "dNN0"], 1.0),
        ("Post-H: Coord only", ["Coord"], 0.0),
        ("Post-H: Electronic (Eseg,dNN,h_bo)", ["Eseg", "dNN", "h_bo"], 1.0),
        ("Extended: Space+Coord+Soft+Elec", ["Vvor0", "Coord", "dNN", "fe_disp_max", "h_bo", "Eseg", "W0"], 1.0),
    ]
    for targ in ("sensW", "sensA"):
        y = np.array([r[targ] for r in recs])
        print(f"    Target: {targ} (N={len(y)}, std={y.std():.3f})")
        for label, cols, alp in fsets:
            X = np.column_stack([[r[c] for r in recs] for c in cols])
            r2, rmse, _ = grouped_loocv(X, y, s_groups, alpha=alp)
            print(f"      {label:35s}: LOOCV_GB R^2={r2:+.3f}, RMSE={rmse:.3f}")
            if label.startswith("H-free:") and label.endswith("only"):
                assert r2 < 0.0, f"Expected negative LOOCV_GB R^2 for {label} on {targ}, got {r2}"
            if targ == "sensA" and label == "H-free: ALL space (Ridge=1)":
                assert r2 < 0.0

    # Key site-level Spearman/Pearson physical correlations
    print("\n  Key site-level correlations (N=39 clean interstitial sites):")
    for targ in ("sensW", "sensA"):
        y = np.array([r[targ] for r in recs])
        print(f"    {targ}:")
        for col in ("e_gb", "r_max", "Vvor0", "dNN0", "Coord", "Eseg", "dNN", "h_bo", "fe_disp_sum"):
            x = np.array([r[col] for r in recs])
            sp = spearmanr(x, y)
            pe = pearsonr(x, y)
            print(f"      {col:12s}: rho={sp.statistic:+.3f} (p={sp.pvalue:.2e}), r={pe.statistic:+.3f} (p={pe.pvalue:.2e})")
    assert spearmanr([r["Coord"] for r in recs], [r["sensW"] for r in recs]).statistic > 0.55
    assert spearmanr([r["Eseg"] for r in recs], [r["sensA"] for r in recs]).statistic > 0.50
    assert abs(pearsonr([r["e_gb"] for r in recs], [r["sensA"] for r in recs]).statistic) < 0.10
    assert abs(pearsonr([r["r_max"] for r in recs], [r["sensA"] for r in recs]).statistic) < 0.10
    assert pearsonr([r["Vvor0"] for r in recs], [r["sensA"] for r in recs]).pvalue > 0.10
    print("  Verified: H-free space fails site-level & GB-level LOOCV; Coord/Eseg/dNN/h_bo/fe_disp govern response.\n")


def section_4_sen2026(payload):
    print("=" * 84)
    print("SECTION 4: SEN ET AL. (2026) 4-GB + SC ELECTRON DENSITY & HOST-SOFTNESS AUDIT")
    print("=" * 84)
    hosts = payload["sen_hosts"]
    # Bulk atomic volume from SCR_PureFe_allH
    sc = hosts["SC_PureFe_allH"]
    v_sc = sc["Lx"] * sc["Ly"] * sc["Lz"]
    v_fe_bulk = v_sc / sc["n_fe"]

    host_meta = {}
    print(f"  Host excess lengths computed directly from DFT boxes (v_Fe_bulk = {v_fe_bulk:.5f} A^3/at):")
    for name in ("SC_PureFe_allH", "S27_PureFe_allH", "S3_PureFe_allH", "S5m_PureFe_allH", "S5_PureFe_allH"):
        h = hosts[name]
        vol = h["Lx"] * h["Ly"] * h["Lz"]
        # Periodic bicrystal has 2 GBs normal to x; GB area = Ly * Lz
        area = h["Ly"] * h["Lz"]
        e_gb = 0.0 if name == "SC_PureFe_allH" else (vol - h["n_fe"] * v_fe_bulk) / (2.0 * area)
        host_meta[name] = {"vol": vol, "area": area, "e_gb": e_gb, "n_fe": h["n_fe"]}
        print(
            f"    {name:16s}: N_Fe={h['n_fe']:3d}, V_box={vol:8.2f} A^3, "
            f"A_GB={area:6.2f} A^2 -> e_GB={e_gb:.4f} A"
        )

    assert host_meta["S27_PureFe_allH"]["e_gb"] < 0.05
    assert host_meta["S5_PureFe_allH"]["e_gb"] > 0.34
    assert host_meta["S5_PureFe_allH"]["e_gb"] / host_meta["S27_PureFe_allH"]["e_gb"] > 10.0

    # Unpack all 298 PureFe sites: [st, aid, V, dNN, nf, cd, sph, aniso, se_f, se_nf, zpe_f, zpe_nf]
    recs = []
    for row in payload["sen_sites"]:
        st, aid, V, dNN, nf, cd, sph, aniso, se_f, se_nf, zpe_f, zpe_nf = row
        hm = host_meta[st]
        rho0 = cd / hm["vol"]
        recs.append({
            "gb": st, "aid": aid, "V": V, "dNN": dNN, "nf": float(nf),
            "rho0": rho0, "sph": sph, "aniso": aniso, "e_gb": hm["e_gb"],
            "se_f": se_f, "se_nf": se_nf, "dE_rel": se_nf - se_f,
            "zpe_f": zpe_f, "zpe_nf": zpe_nf,
        })
    assert len(recs) == 298
    rho_all = np.array([r["rho0"] for r in recs])
    assert 0.15 < rho_all.min() and rho_all.max() < 0.35

    # Audit unphysical positive-relaxation outlier S27 id=290
    pos_rel = [r for r in recs if r["dE_rel"] > 0.05]
    assert len(pos_rel) == 1 and pos_rel[0]["gb"] == "S27_PureFe_allH" and pos_rel[0]["aid"] == 290
    print(
        f"\n  Audit: 298 PureFe sites (292 GB + 6 SCR); true pre-insertion electron density "
        f"rho0 in [{rho_all.min():.4f}, {rho_all.max():.4f}] e/A^3."
    )
    print(
        f"  Flagged 1 positive-relaxation anomaly: {pos_rel[0]['gb']} id={pos_rel[0]['aid']} "
        f"(E_sol^F={pos_rel[0]['se_f']:+.4f}, E_sol^NF={pos_rel[0]['se_nf']:+.4f}, dE_rel={pos_rel[0]['dE_rel']:+.4f} eV)."
    )

    # Per-host summary + sign-flip quantification
    print("\n  Per-host geometry, electron density & host-softness relaxation (all 298 raw sites):")
    tot_gb_flips = 0
    tot_gb_n = 0
    for st in ("SC_PureFe_allH", "S3_PureFe_allH", "S27_PureFe_allH", "S5_PureFe_allH", "S5m_PureFe_allH"):
        rs = [r for r in recs if r["gb"] == st]
        vv = np.array([r["V"] for r in rs])
        rh = np.array([r["rho0"] for r in rs])
        sf = np.array([r["se_f"] for r in rs])
        sn = np.array([r["se_nf"] for r in rs])
        dr = np.array([r["dE_rel"] for r in rs])
        flips = int(np.sum((sf > 0.0) & (sn < 0.0)))
        if st != "SC_PureFe_allH":
            tot_gb_flips += flips
            tot_gb_n += len(rs)
        print(
            f"    {st:16s} (N={len(rs):3d}): V=[{vv.min():.2f},{vv.max():.2f}] A^3 | "
            f"med(rho0)={np.median(rh):.3f} | min(SE_NF)={sn.min():+.3f} eV | "
            f"med(dE_rel)={np.median(dr):+.3f} eV | flips(F>0->NF<0)={flips:2d}/{len(rs):3d} ({100*flips/len(rs):5.1f}%)"
        )
    assert tot_gb_n == 292 and tot_gb_flips == 95
    print(f"  Total GB sign flips purely due to host softness: {tot_gb_flips}/{tot_gb_n} ({100*tot_gb_flips/tot_gb_n:.1f}%).")

    # Counterexample check: S27(5-52) vs S5(310)
    s27_rs = [r for r in recs if r["gb"] == "S27_PureFe_allH"]
    s5_rs = [r for r in recs if r["gb"] == "S5_PureFe_allH"]
    min_s27 = min(r["se_nf"] for r in s27_rs)
    min_s5 = min(r["se_nf"] for r in s5_rs)
    assert abs(min_s27 - (-0.133)) < 0.002 and abs(min_s5 - (-0.265)) < 0.002
    assert (min_s27 - min_s5) > 0.13

    # Grouped-by-GB LOOCV on 4 GBs (BOTH audited N=291 and raw N=292)
    gb_raw = [r for r in recs if r["gb"] != "SC_PureFe_allH"]
    gb_aud = [r for r in gb_raw if not (r["gb"] == "S27_PureFe_allH" and r["aid"] == 290)]
    all_aud = [r for r in recs if not (r["gb"] == "S27_PureFe_allH" and r["aid"] == 290)]

    models = [
        ("V_vor only", ["V"], 0.0),
        ("d_NN only", ["dNN"], 0.0),
        ("V_vor + sph + aniso", ["V", "sph", "aniso"], 0.1),
        ("rho0 only", ["rho0"], 0.0),
        ("V_vor + rho0", ["V", "rho0"], 0.1),
        ("V_vor + d_NN + rho0", ["V", "dNN", "rho0"], 0.1),
        ("V_vor + d_NN + rho0 + e_GB", ["V", "dNN", "rho0", "e_gb"], 0.1),
    ]

    print("\n  Grouped-by-GB LOOCV across 4 unseen GBs (audited N=291 [and raw N=292]):")
    scores = {}
    for target in ("se_f", "se_nf", "dE_rel"):
        y_aud = np.array([r[target] for r in gb_aud])
        g_aud = [r["gb"] for r in gb_aud]
        y_raw = np.array([r[target] for r in gb_raw])
        g_raw = [r["gb"] for r in gb_raw]
        print(f"    Target: {target} (audited std={y_aud.std():.4f} eV, raw std={y_raw.std():.4f} eV)")
        for label, cols, alp in models:
            Xa = np.column_stack([[r[c] for r in gb_aud] for c in cols])
            Xr = np.column_stack([[r[c] for r in gb_raw] for c in cols])
            r2a, rmsea, _ = grouped_loocv(Xa, y_aud, g_aud, alpha=alp)
            r2r, rmser, _ = grouped_loocv(Xr, y_raw, g_raw, alpha=alp)
            scores[(target, label)] = (r2a, rmsea, r2r, rmser)
            print(
                f"      {label:28s}: aud R^2={r2a:+.3f} (RMSE={rmsea:.4f}) | "
                f"raw R^2={r2r:+.3f} (RMSE={rmser:.4f})"
            )

    # Also check 4 GBs + SCR (audited N=297, raw N=298) for full model on se_nf
    y_5a = np.array([r["se_nf"] for r in all_aud])
    X_5a = np.column_stack([[r[c] for r in all_aud] for c in ("V", "dNN", "rho0", "e_gb")])
    r2_5a, rmse_5a, _ = grouped_loocv(X_5a, y_5a, [r["gb"] for r in all_aud], alpha=0.1)
    y_5r = np.array([r["se_nf"] for r in recs])
    X_5r = np.column_stack([[r[c] for r in recs] for c in ("V", "dNN", "rho0", "e_gb")])
    r2_5r, rmse_5r, _ = grouped_loocv(X_5r, y_5r, [r["gb"] for r in recs], alpha=0.1)
    print(
        f"    4 GBs + SCR V+dNN+rho0+e_GB on E_sol^NF: "
        f"aud (N=297) R^2={r2_5a:+.3f} (RMSE={rmse_5a:.4f}) | "
        f"raw (N=298) R^2={r2_5r:+.3f} (RMSE={rmse_5r:.4f})"
    )

    # Key assertions verifying softness collapse & importance of pre-insertion rho0
    assert scores[("se_f", "V_vor + d_NN + rho0")][0] > 0.85
    assert scores[("se_nf", "V_vor only")][0] < 0.15
    assert scores[("se_nf", "V_vor + sph + aniso")][0] < scores[("se_nf", "V_vor only")][0]
    assert scores[("se_nf", "rho0 only")][0] > 0.45
    assert scores[("se_nf", "V_vor + d_NN + rho0")][0] < 0.60  # softness collapse from 0.853!
    assert scores[("dE_rel", "V_vor only")][0] < 0.0
    print("  Verified: V_vor alone collapses to R^2=0.132 on relaxed E_sol^NF and <0 on dE_rel; rho0 & softness dominate.\n")


def section_5_kholtobina_matsumoto():
    print("=" * 84)
    print("SECTION 5: TILT vs TWIST (KHOLTOBINA 2020) & FIXED-mu vs FIXED-c (MATSUMOTO 2011)")
    print("=" * 84)
    # 5A. Kholtobina et al., Materials 13, 2288 (2020), Tables 2, 4, 5
    # (name, type, gamma_GB [J/m^2], gamma_FS [J/m^2], W_sep0 [J/m^2], E_trap [eV], eta [eV])
    khol = [
        ("Sigma3(111)[1-10]", "tilt", 1.60, 2.67, 3.76, -0.47, 0.26),
        ("Sigma5(012)[100]", "tilt", 1.60, 2.44, 2.88, -0.42, 0.41),
        ("Sigma5(100)[001]", "twist", 2.01, 2.94, 3.86, -0.57, 0.05),
    ]
    print("  Kholtobina et al. (2020) — Tilt vs Twist bcc-Fe GBs:")
    kmap = {}
    for nm, kind, ggb, gfs, w0, etrap, eta in khol:
        # Per-areal-density fractional work-of-separation loss: alpha_W = (eta * eV_A2_to_Jm2) / W_sep0 [A^2/H]
        alpha_W = (eta * EV_A2_TO_JM2) / w0
        # Implied free-surface trapping energy relative to bulk T-site: E_FS_trap = E_trap - eta
        e_fs_trap = etrap - eta
        kmap[nm] = {"ggb": ggb, "w0": w0, "etrap": etrap, "eta": eta, "alpha_W": alpha_W, "e_fs": e_fs_trap}
        print(
            f"    {nm:18s} ({kind:5s}): gamma_GB={ggb:.2f}, W0={w0:.2f} J/m^2, "
            f"E_trap={etrap:+.2f} eV, eta={eta:+.2f} eV, E_FS_trap={e_fs_trap:+.2f} eV -> "
            f"alpha_W={alpha_W:.3f} A^2/H"
        )
    eta_ratio = kmap["Sigma5(012)[100]"]["eta"] / kmap["Sigma5(100)[001]"]["eta"]
    aw_ratio = kmap["Sigma5(012)[100]"]["alpha_W"] / kmap["Sigma5(100)[001]"]["alpha_W"]
    assert kmap["Sigma5(100)[001]"]["ggb"] > kmap["Sigma5(012)[100]"]["ggb"]
    assert kmap["Sigma5(100)[001]"]["etrap"] < kmap["Sigma5(012)[100]"]["etrap"]  # deeper trap
    assert abs(eta_ratio - 8.2) < 1e-9
    assert abs(aw_ratio - 10.9903) < 0.01
    print(
        f"  Verified: Twist Sigma5(100) has highest gamma_GB (2.01 J/m^2) and deepest trap (-0.57 eV), "
        f"yet {eta_ratio:.1f}x smaller eta and {aw_ratio:.2f}x smaller alpha_W than Tilt Sigma5(012).\n"
    )

    # 5B. Matsumoto et al., Prog. Nucl. Sci. Technol. 2, 9-15 (2011), Eqs. (5)-(9), Tables 1 & 3
    # T = 300 K; c_lat(0.1 MPa) = 3.19e-9; c_lat(70 MPa) = 8.49e-8; E_FS({111}) = 0.85 eV
    kT = KB_EV_K * 300.0
    E_FS = 0.85  # eV (p. 12)
    W0_s3_111 = 3.85  # J/m^2 (Table 3)
    # Table 1: (E_b [eV], n_site [atom/nm^2])
    mat_gbs = {
        "Sigma3(111)": [(0.49, 7.3), (0.49, 14.6)],
        "Sigma3(112)": [(0.34, 10.3), (0.084, 20.5)],
        "Sigma9(114)": [(0.47, 5.9), (0.37, 11.8)],
    }

    def mclean_occ(Eb, c_lat):
        x = (c_lat / (1.0 - c_lat)) * math.exp(Eb / kT)
        return x / (1.0 + x)

    print("  Matsumoto et al. (2011) — Fixed-mu_H (McLean isotherm, 300 K) vs Fixed-c_H potency:")
    for gb, sites in mat_gbs.items():
        eta1 = E_FS - sites[0][0]
        print(f"    {gb:12s}: Site-1 E_b={sites[0][0]:.2f} eV -> intrinsic eta_1 = {eta1:.2f} eV/H")
        for p_label, c_lat in (("0.1 MPa", 3.19e-9), ("70 MPa", 8.49e-8)):
            c_tot_nm2 = 0.0
            dW_Jm2 = 0.0
            for Eb, n_nm2 in sites:
                occ = mclean_occ(Eb, c_lat)
                c_tot_nm2 += occ * n_nm2
                # 1 eV/nm^2 = 0.1602176634 J/m^2
                dW_Jm2 += occ * n_nm2 * (E_FS - Eb) * (EV_A2_TO_JM2 / 100.0)
            pct = (100.0 * dW_Jm2 / W0_s3_111) if gb == "Sigma3(111)" else float("nan")
            extra = f" -> dW/W0 = -{pct:.1f}% (W_sep={W0_s3_111 - dW_Jm2:.2f} J/m^2)" if math.isfinite(pct) else ""
            print(f"      p={p_label:7s}: c_H^eq = {c_tot_nm2:5.2f} at/nm^2, -dW = {dW_Jm2:.3f} J/m^2{extra}")

    # Check quantitative reproduction of Matsumoto Table 3 (-11.3% at 0.1 MPa) & text (~-25% at 70 MPa, ~0% on S3(112))
    dW_111_01 = sum(
        mclean_occ(Eb, 3.19e-9) * n * (E_FS - Eb) * (EV_A2_TO_JM2 / 100.0)
        for Eb, n in mat_gbs["Sigma3(111)"]
    )
    dW_111_70 = sum(
        mclean_occ(Eb, 8.49e-8) * n * (E_FS - Eb) * (EV_A2_TO_JM2 / 100.0)
        for Eb, n in mat_gbs["Sigma3(111)"]
    )
    dW_112_70 = sum(
        mclean_occ(Eb, 8.49e-8) * n * (E_FS - Eb) * (EV_A2_TO_JM2 / 100.0)
        for Eb, n in mat_gbs["Sigma3(112)"]
    )
    pct_111_01 = 100.0 * dW_111_01 / W0_s3_111
    pct_111_70 = 100.0 * dW_111_70 / W0_s3_111
    assert abs(pct_111_01 - 11.3) < 0.6  # Table 3 prints -11.3% (3.85 -> 3.41 J/m^2)
    assert 25.0 < pct_111_70 < 32.0      # 2-site Table 1 sum gives -30.7% (text prints ~25%)
    assert dW_112_70 < 0.05              # Text prints almost zero for Sigma3(112)
    assert (E_FS - mat_gbs["Sigma3(112)"][0][0]) > (E_FS - mat_gbs["Sigma3(111)"][0][0])
    print(
        f"  Verified: Table 1 McLean sum reproduces Sigma3(111) at 0.1 MPa (W_sep=3.41 J/m^2, "
        f"-{pct_111_01:.1f}% vs Table 3 -11.3%) and gives -{pct_111_70:.1f}% at 70 MPa (text: ~25%), "
        f"while compact Sigma3(112) has 1.42x larger intrinsic eta_1 (0.51 vs 0.36 eV/H) "
        f"yet loses ~0% at 70 MPa (-dW={dW_112_70:.3f} J/m^2) solely because c_H^eq ~ 0 at fixed mu_H.\n"
    )


def main():
    payload = load_payload()
    section_1_exact_theorems()
    section_2_guzman_audit()
    section_3_mai2026(payload)
    section_4_sen2026(payload)
    section_5_kholtobina_matsumoto()
    print("=" * 84)
    print("ALL VERIFICATION CHECKS PASSED (EXIT 0)")
    print("=" * 84)


if __name__ == "__main__":
    main()
