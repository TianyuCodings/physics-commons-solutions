#!/usr/bin/env python3
"""
Pure-NumPy/SciPy implementation of the OpenRetina Hoefling et al. (2024)
3D separable mouse-retina CNN (`hoefling_2024_cnn_low_res.ckpt`), exact analytic
gradients (static flashed images and 31-frame spatio-temporal movies), and
exact RBF / Matern-3/2 Kernel Ridge Regression with clip-blocked CV.

Dependencies: Python standard library, numpy, scipy only.
"""
import io
import pickle
import zipfile
import numpy as np
from scipy.linalg import cho_factor, cho_solve

# ---------------------------------------------------------------------------
# Baden et al. (2016) 32 mouse RGC functional types & 5 super-classes
# ---------------------------------------------------------------------------
BADEN_NAMES = {
    1: "OFF local, OS",
    2: "OFF DS",
    3: "OFF step",
    4: "OFF slow",
    5: "OFF alpha sust.",
    6: "(ON-)OFF Jam-B mix",
    7: "OFF sust",
    8: "OFF alpha trans",
    9: "OFF mini alpha trans",
    10: "ON-OFF local-edge W3",
    11: "ON-OFF local",
    12: "ON-OFF DS 1",
    13: "ON-OFF DS 2",
    14: "(ON-)OFF local, OS",
    15: "ON step",
    16: "ON DS trans",
    17: "ON local trans, OS",
    18: "ON trans",
    19: "ON trans, large",
    20: "ON high freq",
    21: "ON low freq",
    22: "ON sust",
    23: "ON mini alpha",
    24: "ON alpha",
    25: "ON DS sust 1",
    26: "ON DS sust 2",
    27: "ON slow",
    28: "ON contrast suppr.",
    29: "ON DS sust 3",
    30: "ON local sust OS",
    31: "OFF suppr. 1",
    32: "OFF suppr. 2",
}

SUPERCLASS_ORDER = ["OFF", "ON-OFF", "Fast ON", "Slow ON", "Uncertain/Suppr."]

SUPERCLASS_MAP = (
    {i: "OFF" for i in range(1, 10)}
    | {i: "ON-OFF" for i in range(10, 15)}
    | {i: "Fast ON" for i in range(15, 21)}
    | {i: "Slow ON" for i in range(21, 29)}
    | {i: "Uncertain/Suppr." for i in range(29, 33)}
)

MOVIE_ARCHETYPE_GROUPS = [1, 5, 8, 10, 12, 18, 24, 28, 32]


# ---------------------------------------------------------------------------
# Pure-NumPy PyTorch Lightning checkpoint reader (no torch dependency)
# ---------------------------------------------------------------------------
class _FakeStorage:
    def __init__(self, key, dtype, size, zf, prefix):
        self.key = key
        self.dtype = dtype
        self.size = size
        self.zf = zf
        self.prefix = prefix

    def to_numpy(self):
        return np.frombuffer(self.zf.read(f"{self.prefix}data/{self.key}"), dtype=self.dtype)


_DTYPE_MAP = {
    "FloatStorage": np.float32,
    "DoubleStorage": np.float64,
    "HalfStorage": np.float16,
    "LongStorage": np.int64,
    "IntStorage": np.int32,
    "ByteStorage": np.uint8,
    "BoolStorage": np.bool_,
}


def _rebuild_tensor_v2(storage, storage_offset, size, stride, requires_grad, backward_hooks, metadata=None):
    arr = storage.to_numpy()
    if len(size) == 0:
        return arr[storage_offset].reshape(()).copy()
    return np.lib.stride_tricks.as_strided(
        arr[storage_offset:],
        shape=size,
        strides=tuple(s * arr.dtype.itemsize for s in stride),
    ).copy()


class _DummyObj:
    def __init__(self, *a, **k):
        pass

    def __setstate__(self, s):
        if isinstance(s, dict):
            self.__dict__.update(s)


class _TorchUnpickler(pickle.Unpickler):
    def __init__(self, fp, zf, prefix):
        super().__init__(fp)
        self.zf = zf
        self.prefix = prefix

    def find_class(self, module, name):
        if module == "torch._utils" and name in ("_rebuild_tensor_v2", "_rebuild_tensor"):
            return _rebuild_tensor_v2
        if module == "torch._utils" and name == "_rebuild_parameter":
            return lambda data, rg, bh: data
        if module.startswith(("torch", "lightning", "pytorch_lightning", "omegaconf", "openretina", "hydra")):
            return type(name, (_DummyObj,), {})
        try:
            return super().find_class(module, name)
        except Exception:
            return type(name, (_DummyObj,), {})

    def persistent_load(self, saved_id):
        _, stype, key, loc, size = saved_id
        return _FakeStorage(key, _DTYPE_MAP.get(stype.__name__, np.float32), size, self.zf, self.prefix)


def _compute_temporal_kernel(log_speed, sin_w, cos_w, length, subsampling_factor=3):
    stretch = float(np.exp(log_speed[0]))
    big_k = length // subsampling_factor
    t = np.arange(length, dtype=np.float64) - length
    freq = (stretch * t) * 2.0 * np.pi / length
    mask = 1.0 / (1.0 + np.exp(-t - int(length * 0.95) / stretch))
    sines = np.stack([mask * np.sin(freq * k) for k in range(big_k)], axis=0)
    cosines = np.stack([mask * np.cos(freq * k) for k in range(big_k)], axis=0)
    return (
        np.einsum("oik,kt->oit", sin_w.astype(np.float64), sines)
        + np.einsum("oik,kt->oit", cos_w.astype(np.float64), cosines)
    )


def load_hoefling_model(ckpt_path):
    """Unpack `hoefling_2024_cnn_low_res.ckpt` into pure-NumPy float64 arrays."""
    with zipfile.ZipFile(ckpt_path) as zf:
        pkl_name = [n for n in zf.namelist() if n.endswith("data.pkl")][0]
        data = _TorchUnpickler(io.BytesIO(zf.read(pkl_name)), zf, pkl_name[:-8]).load()
    sd = data["state_dict"]
    di = data["hyper_parameters"]["data_info"]

    wt0 = _compute_temporal_kernel(
        sd["core.features.layer0.conv._log_speed_default"],
        sd["core.features.layer0.conv.sin_weights"],
        sd["core.features.layer0.conv.cos_weights"],
        21,
        3,
    )
    ws0 = sd["core.features.layer0.conv.weight_spatial"][:, :, 0].astype(np.float64)
    bn0_s = sd["core.features.layer0.norm.weight"].astype(np.float64) / np.sqrt(
        sd["core.features.layer0.norm.running_var"].astype(np.float64) + 1e-5
    )
    bn0_b = (
        -sd["core.features.layer0.norm.running_mean"].astype(np.float64) * bn0_s
        + sd["core.features.layer0.norm.bias"].astype(np.float64)
        + sd["core.features.layer0.bias.bias"].reshape(-1).astype(np.float64)
    )

    wt1 = _compute_temporal_kernel(
        sd["core.features.layer1.conv._log_speed_default"],
        sd["core.features.layer1.conv.sin_weights"],
        sd["core.features.layer1.conv.cos_weights"],
        11,
        3,
    )
    ws1 = sd["core.features.layer1.conv.weight_spatial"][:, :, 0].astype(np.float64)
    bn1_s = sd["core.features.layer1.norm.weight"].astype(np.float64) / np.sqrt(
        sd["core.features.layer1.norm.running_var"].astype(np.float64) + 1e-5
    )
    bn1_b = (
        -sd["core.features.layer1.norm.running_mean"].astype(np.float64) * bn1_s
        + sd["core.features.layer1.norm.bias"].astype(np.float64)
        + sd["core.features.layer1.bias.bias"].reshape(-1).astype(np.float64)
    )

    sessions = sorted(di["sessions_kwargs"].keys())
    perf_dict = di.get("pretrained_performance", {})
    A_list, b_list, g_list, p_list = [], [], [], []
    H_out, W_out = 4, 2
    for s in sessions:
        mu = np.clip(sd[f"readout.{s}._mu"][0, :, 0].astype(np.float64), -1.0, 1.0)
        feat = sd[f"readout.{s}._features"][0, :, 0].astype(np.float64)
        bias = sd[f"readout.{s}.bias"].astype(np.float64)
        groups = np.asarray(di["sessions_kwargs"][s]["group_assignment"], dtype=int)
        perf = np.asarray(perf_dict.get(s, np.full(len(bias), np.nan)), dtype=np.float64)
        n_s = len(bias)
        M = np.zeros((n_s, H_out, W_out), dtype=np.float64)
        for i in range(n_s):
            ix = (mu[i, 0] + 1.0) * 0.5 * (W_out - 1)
            iy = (mu[i, 1] + 1.0) * 0.5 * (H_out - 1)
            x0, y0 = int(np.floor(ix)), int(np.floor(iy))
            x1, y1 = min(x0 + 1, W_out - 1), min(y0 + 1, H_out - 1)
            wx, wy = ix - x0, iy - y0
            M[i, y0, x0] += (1.0 - wy) * (1.0 - wx)
            M[i, y0, x1] += (1.0 - wy) * wx
            M[i, y1, x0] += wy * (1.0 - wx)
            M[i, y1, x1] += wy * wx
        A_list.append(np.einsum("cn,nhw->nchw", feat, M).reshape(n_s, 128))
        b_list.append(bias)
        g_list.append(groups)
        p_list.append(perf)

    return {
        "wt0": wt0,
        "ws0": ws0,
        "bn0_s": bn0_s,
        "bn0_b": bn0_b,
        "wt1": wt1,
        "ws1": ws1,
        "bn1_s": bn1_s,
        "bn1_b": bn1_b,
        "A": np.concatenate(A_list, axis=0),
        "b": np.concatenate(b_list, axis=0),
        "groups": np.concatenate(g_list, axis=0),
        "perf": np.concatenate(p_list, axis=0),
    }


def load_stimuli(stim_zip_path):
    """Load dichromatic (2 x T x 18 x 16) train and test natural movie tensors."""
    with zipfile.ZipFile(stim_zip_path) as zf:
        pkl_name = [n for n in zf.namelist() if n.endswith(".pkl")][0]
        sd = pickle.loads(zf.read(pkl_name))
    return sd["train"], sd["test"]


# ---------------------------------------------------------------------------
# Static flash (30 gray pre-frames + L_flash constant image frames)
# ---------------------------------------------------------------------------
def precompute_flash(model, L_flash=12):
    """Precompute exact spatial Toeplitz and cumulative temporal flash kernels."""
    T_l0 = 10 + L_flash
    cum_wt0 = np.zeros((16, 2, T_l0), dtype=np.float64)
    for u in range(T_l0):
        sk = max(0, 30 - u)
        if sk < 21:
            cum_wt0[:, :, u] = model["wt0"][:, :, sk:].sum(axis=2)
    W0_mat = np.zeros((16, 2, 48, 288), dtype=np.float64)
    for h in range(8):
        for w in range(6):
            r = h * 6 + w
            for kh in range(11):
                for kw in range(11):
                    W0_mat[:, :, r, (h + kh) * 16 + (w + kw)] = model["ws0"][:, :, kh, kw]
    W1_mat = np.zeros((16, 16, 8, 48), dtype=np.float64)
    for h in range(4):
        for w in range(2):
            r = h * 2 + w
            for kh in range(5):
                for kw in range(5):
                    W1_mat[:, :, r, (h + kh) * 6 + (w + kw)] = model["ws1"][:, :, kh, kw]
    return {"L": L_flash, "T_l0": T_l0, "cum_wt0": cum_wt0, "W0_mat": W0_mat, "W1_mat": W1_mat}


def forward_flash_naive_3d(model, x_img, L_flash=12):
    """
    Reference naive direct 3D separable convolution on a 30-gray + L_flash stimulus.
    Used in verification to confirm machine-precision agreement with vectorized kernels.
    """
    T_in = 30 + L_flash
    stim = np.zeros((2, T_in, 18, 16), dtype=np.float64)
    stim[:, 30:, :, :] = x_img[:, None, :, :]

    # Layer 0: temporal conv (T=21) then spatial conv (11x11)
    T0_out = T_in - 21 + 1  # 22 = 10 + L_flash
    y0_t = np.zeros((16, 2, T0_out, 18, 16), dtype=np.float64)
    for u in range(T0_out):
        for k in range(21):
            y0_t[:, :, u] += model["wt0"][:, :, k, None, None] * stim[None, :, u + k]
    z0 = np.zeros((16, T0_out, 8, 6), dtype=np.float64)
    for h in range(8):
        for w in range(6):
            patch = y0_t[:, :, :, h : h + 11, w : w + 11]  # (16, 2, T0_out, 11, 11)
            z0[:, :, h, w] = np.einsum("oithw,oihw->ot", patch, model["ws0"])
    z0 = z0 * model["bn0_s"][:, None, None, None] + model["bn0_b"][:, None, None, None]
    a0 = np.where(z0 > 0.0, z0, np.exp(np.minimum(z0, 0.0)) - 1.0)

    # Layer 1: temporal conv (T=11) then spatial conv (5x5)
    T1_out = T0_out - 11 + 1  # L_flash
    y1_t = np.zeros((16, 16, T1_out, 8, 6), dtype=np.float64)
    for t in range(T1_out):
        for k in range(11):
            y1_t[:, :, t] += model["wt1"][:, :, k, None, None] * a0[None, :, t + k]
    z1 = np.zeros((16, T1_out, 4, 2), dtype=np.float64)
    for h in range(4):
        for w in range(2):
            patch = y1_t[:, :, :, h : h + 5, w : w + 5]
            z1[:, :, h, w] = np.einsum("oithw,oihw->ot", patch, model["ws1"])
    z1 = z1 * model["bn1_s"][:, None, None, None] + model["bn1_b"][:, None, None, None]
    h_out = np.where(z1 > 0.0, z1, np.exp(np.minimum(z1, 0.0)) - 1.0)
    return h_out.transpose(1, 0, 2, 3).reshape(L_flash, 128)


def forward_flash_batch(model, fk, X_imgs):
    """Batched static-flash core forward pass returning (B, L, 128) float32."""
    B = X_imgs.shape[0]
    L = fk["L"]
    sc0 = (model["bn0_s"][:, None, None] * fk["cum_wt0"]).astype(np.float32)
    W0_c0 = fk["W0_mat"][:, 0].reshape(768, 288).astype(np.float32)
    W0_c1 = fk["W0_mat"][:, 1].reshape(768, 288).astype(np.float32)
    W1_mat = fk["W1_mat"].astype(np.float32)
    wt1 = model["wt1"].astype(np.float32)
    bn0_b = model["bn0_b"].astype(np.float32)
    bn1_s = model["bn1_s"].astype(np.float32)
    bn1_b = model["bn1_b"].astype(np.float32)

    xf = X_imgs.astype(np.float32).reshape(B, 2, 288)
    S0_0 = (xf[:, 0] @ W0_c0.T).reshape(B, 16, 48)
    S0_1 = (xf[:, 1] @ W0_c1.T).reshape(B, 16, 48)
    z0 = (
        sc0[None, :, 0, :, None] * S0_0[:, :, None, :]
        + sc0[None, :, 1, :, None] * S0_1[:, :, None, :]
        + bn0_b[None, :, None, None]
    )
    a0 = np.where(z0 > 0, z0, np.exp(np.minimum(z0, 0.0)) - 1.0)
    U1 = np.einsum("oipq,biuq->boiup", W1_mat, a0, optimize=True)
    z1 = np.empty((B, 16, L, 8), dtype=np.float32)
    for t in range(L):
        z1[:, :, t, :] = np.einsum("oik,boikp->bop", wt1, U1[:, :, :, t : t + 11, :], optimize=True)
    z1 = z1 * bn1_s[None, :, None, None] + bn1_b[None, :, None, None]
    h = np.where(z1 > 0, z1, np.exp(np.minimum(z1, 0.0)) - 1.0)
    return h.transpose(0, 2, 1, 3).reshape(B, L, 128)


def forward_and_jac_flash(model, fk, x_img):
    """Exact float64 core forward pass h (L, 128) and Jacobian dh/dx (L, 128, 576)."""
    L = fk["L"]
    sc0 = model["bn0_s"][:, None, None] * fk["cum_wt0"]
    W0_mat = fk["W0_mat"]
    W1_mat = fk["W1_mat"]
    wt1 = model["wt1"]

    xf = x_img.astype(np.float64).reshape(2, 288)
    S0 = np.einsum("oisp,ip->ois", W0_mat, xf)
    z0 = np.einsum("oiu,ois->ous", sc0, S0) + model["bn0_b"][:, None, None]
    a0 = np.where(z0 > 0, z0, np.exp(np.minimum(z0, 0.0)) - 1.0)
    da0 = np.where(z0 > 0, 1.0, np.exp(np.minimum(z0, 0.0)))

    U1 = np.einsum("oipq,iuq->oiup", W1_mat, a0, optimize=True)
    z1 = np.zeros((16, L, 8), dtype=np.float64)
    for t in range(L):
        z1[:, t, :] = np.einsum("oik,oikp->op", wt1, U1[:, :, t : t + 11, :], optimize=True)
    z1 = z1 * model["bn1_s"][:, None, None] + model["bn1_b"][:, None, None]
    h = np.where(z1 > 0, z1, np.exp(np.minimum(z1, 0.0)) - 1.0)
    dh = np.where(z1 > 0, 1.0, np.exp(np.minimum(z1, 0.0))) * model["bn1_s"][:, None, None]

    B_arr = da0[:, None, :, :] * sc0[:, :, :, None]
    idx = np.arange(L)[:, None] + np.arange(11)[None, :]
    Q = np.einsum("oik,ictkq->oictq", wt1, B_arr[:, :, idx, :], optimize=True)

    J = np.zeros((L, 16, 8, 2, 288), dtype=np.float64)
    W1_t = W1_mat.transpose(0, 2, 1, 3)
    dh_W1 = dh[:, :, :, None, None] * W1_t[:, None, :, :, :]
    for c_i in range(2):
        S_j = (
            (dh_W1 * Q[:, :, c_i].transpose(0, 2, 1, 3)[:, :, None, :, :])
            .transpose(1, 0, 2, 3, 4)
            .reshape(L * 128, 768)
        )
        J[:, :, :, c_i, :] = (S_j @ W0_mat[:, c_i].reshape(768, 288)).reshape(L, 16, 8, 288)
    return h.transpose(1, 0, 2).reshape(L, 128), J.reshape(L, 128, 576)


def eval_flash_responses(model, fk, X_imgs, A_s, b_s, batch_size=200):
    """Evaluate mean-over-flash-window softplus responses (N, N_cells) float64."""
    N = X_imgs.shape[0]
    Y = np.empty((N, len(b_s)), dtype=np.float64)
    A32 = A_s.astype(np.float32)
    b32 = b_s.astype(np.float32)
    for s in range(0, N, batch_size):
        H = forward_flash_batch(model, fk, X_imgs[s : s + batch_size])
        pre = np.einsum("blc,nc->bln", H, A32) + b32[None, None, :]
        Y[s : s + len(H)] = np.where(pre > 30.0, pre, np.log1p(np.exp(np.minimum(pre, 30.0)))).mean(axis=1)
    return Y


# ---------------------------------------------------------------------------
# Spatio-temporal 31-frame natural movie forward pass & reverse-mode backprop
# ---------------------------------------------------------------------------
def movie_forward_and_grad(model, fk, x_st, A_s, b_s):
    """
    Exact float64 forward pass and reverse-mode gradient for a 31-frame movie snippet
    x_st: (2, 31, 18, 16), producing responses y: (N_c,) and gradients G: (N_c, 2, 31, 18, 16).
    """
    W0_mat = fk["W0_mat"]
    W1_mat = fk["W1_mat"]
    wt0 = model["wt0"]
    wt1 = model["wt1"]
    bn0_s, bn0_b = model["bn0_s"], model["bn0_b"]
    bn1_s, bn1_b = model["bn1_s"], model["bn1_b"]

    xf = x_st.astype(np.float64).reshape(2, 31, 288)
    S0 = np.einsum("ocqp,ctp->octq", W0_mat, xf, optimize=True)
    idx0 = np.arange(11)[:, None] + np.arange(21)[None, :]
    z0_raw = np.einsum("ock,ocukq->ouq", wt0, S0[:, :, idx0, :], optimize=True)
    z0 = z0_raw * bn0_s[:, None, None] + bn0_b[:, None, None]
    a0 = np.where(z0 > 0, z0, np.exp(np.minimum(z0, 0.0)) - 1.0)
    da0 = np.where(z0 > 0, 1.0, np.exp(np.minimum(z0, 0.0)))

    U1 = np.einsum("oirq,iuq->oiur", W1_mat, a0, optimize=True)
    z1_raw = np.einsum("oiu,oiur->or", wt1, U1, optimize=True)
    z1 = z1_raw * bn1_s[:, None] + bn1_b[:, None]
    h = np.where(z1 > 0, z1, np.exp(np.minimum(z1, 0.0)) - 1.0)
    dh = np.where(z1 > 0, 1.0, np.exp(np.minimum(z1, 0.0))) * bn1_s[:, None]

    h_flat = h.reshape(128)
    pre = A_s @ h_flat + b_s
    y = np.where(pre > 30.0, pre, np.log1p(np.exp(np.minimum(pre, 30.0))))
    sig = 1.0 / (1.0 + np.exp(-np.clip(pre, -30.0, 30.0)))

    dz1_raw = (sig[:, None] * A_s).reshape(-1, 16, 8) * dh[None, :, :]
    T1 = np.einsum("nor,oirq->noiq", dz1_raw, W1_mat, optimize=True)
    da0_grad = np.einsum("noiq,oiu->niuq", T1, wt1, optimize=True)
    dz0_raw = da0_grad * (da0 * bn0_s[:, None, None])[None, :, :, :]

    N_c = len(b_s)
    dS0 = np.zeros((N_c, 16, 2, 31, 48), dtype=np.float64)
    for u in range(11):
        dS0[:, :, :, u : u + 21, :] += dz0_raw[:, :, u, None, None, :] * wt0[None, :, :, :, None]
    G = np.einsum("noctq,ocqp->nctp", dS0, W0_mat, optimize=True).reshape(N_c, 2, 31, 18, 16)
    return y, G


def forward_movie_sequence(model, fk, movie_tensor):
    """
    Fast core forward pass over a continuous movie tensor (2, T, 18, 16) with T >= 31.
    Returns core features H of shape (T - 30, 128) float64, where H[s] is the exact
    core representation of the 31-frame snippet movie_tensor[:, s:s+31].
    """
    T = movie_tensor.shape[1]
    T0 = T - 20  # after layer0 temporal conv (21)
    T1 = T0 - 10  # after layer1 temporal conv (11) = T - 30
    W0_mat = fk["W0_mat"]
    W1_mat = fk["W1_mat"]
    wt0 = model["wt0"]
    wt1 = model["wt1"]
    bn0_s, bn0_b = model["bn0_s"], model["bn0_b"]
    bn1_s, bn1_b = model["bn1_s"], model["bn1_b"]

    xf = movie_tensor.astype(np.float64).reshape(2, T, 288)
    # Spatial conv layer 0: (16, 2, T, 48)
    S0_0 = (xf[0] @ W0_mat[:, 0].reshape(768, 288).T).reshape(T, 16, 48).transpose(1, 0, 2)
    S0_1 = (xf[1] @ W0_mat[:, 1].reshape(768, 288).T).reshape(T, 16, 48).transpose(1, 0, 2)
    z0_raw = np.zeros((16, T0, 48), dtype=np.float64)
    for k in range(21):
        z0_raw += wt0[:, 0, k, None, None] * S0_0[:, k : k + T0, :]
        z0_raw += wt0[:, 1, k, None, None] * S0_1[:, k : k + T0, :]
    z0 = z0_raw * bn0_s[:, None, None] + bn0_b[:, None, None]
    a0 = np.where(z0 > 0.0, z0, np.exp(np.minimum(z0, 0.0)) - 1.0)

    # Layer 1 spatial conv: (16, 16, T0, 8)
    U1 = np.einsum("oirq,iuq->oiur", W1_mat, a0, optimize=True)
    z1_raw = np.zeros((16, T1, 8), dtype=np.float64)
    for k in range(11):
        z1_raw += np.einsum("oi,oiur->our", wt1[:, :, k], U1[:, :, k : k + T1, :])
    z1 = z1_raw * bn1_s[:, None, None] + bn1_b[:, None, None]
    h = np.where(z1 > 0.0, z1, np.exp(np.minimum(z1, 0.0)) - 1.0)
    return h.transpose(1, 0, 2).reshape(T1, 128)


# ---------------------------------------------------------------------------
# Exact RBF / Matern-3/2 Kernel Ridge Regression + Analytic Input Gradient
# ---------------------------------------------------------------------------
def sq_dists(A_mat, B_mat):
    aa = np.sum(A_mat * A_mat, axis=1, keepdims=True)
    bb = np.sum(B_mat * B_mat, axis=1, keepdims=True).T
    return np.maximum(aa + bb - 2.0 * (A_mat @ B_mat.T), 0.0)


def r2_score(y_true, y_pred):
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    return 1.0 - ss_res / (ss_tot + 1e-30)


def fit_krr_cv(
    Z_tr,
    y_tr,
    Z_te,
    cv_idx,
    cv_folds,
    kernel="rbf",
    gammas=(0.01, 0.03, 0.1, 0.3, 1.0, 3.0),
    alphas=(1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2),
    return_model=False,
):
    """
    Exact Kernel Ridge Regression with clip-blocked K-fold CV on a stratified
    training subset `cv_idx`, then refitted on ALL training samples `Z_tr`.
    Coordinates are centered and scaled isotropically by global RMS norm so
    active-subspace eigenvalue weighting is preserved.
    """
    zm = Z_tr.mean(axis=0, keepdims=True)
    Ztr = Z_tr - zm
    Zte = Z_te - zm
    sc = float(np.sqrt(np.mean(np.sum(Ztr ** 2, axis=1)))) + 1e-12
    Ztr = Ztr / sc
    Zte = Zte / sc

    Z_cv = Ztr[cv_idx]
    y_cv = y_tr[cv_idx]
    n_folds = int(np.max(cv_folds)) + 1
    folds_data = []
    for f in range(n_folds):
        mv = cv_folds == f
        mt = ~mv
        folds_data.append((sq_dists(Z_cv[mt], Z_cv[mt]), sq_dists(Z_cv[mv], Z_cv[mt]), y_cv[mt], y_cv[mv]))

    best_mse = np.inf
    best_ga = (0.3, 1e-4)
    for g in gammas:
        Ks = []
        for Dt, Dv, yt, yv in folds_data:
            if kernel == "rbf":
                Kt = np.exp(-g * Dt)
                Kv = np.exp(-g * Dv)
            elif kernel == "matern32":
                rt = np.sqrt(3.0 * g * Dt)
                rv = np.sqrt(3.0 * g * Dv)
                Kt = (1.0 + rt) * np.exp(-rt)
                Kv = (1.0 + rv) * np.exp(-rv)
            else:
                raise ValueError(f"Unknown kernel: {kernel}")
            Ks.append((Kt, Kv, yt, yv))
        for a in alphas:
            tot_se = 0.0
            ok = True
            for Kt, Kv, yt, yv in Ks:
                Ka = Kt.copy()
                Ka[np.diag_indices_from(Ka)] += a
                ym_t = float(yt.mean())
                try:
                    c, low = cho_factor(Ka, overwrite_a=True, check_finite=False)
                    w = cho_solve((c, low), yt - ym_t, check_finite=False)
                    tot_se += float(np.sum((yv - (Kv @ w + ym_t)) ** 2))
                except np.linalg.LinAlgError:
                    ok = False
                    break
            if ok and tot_se < best_mse:
                best_mse = tot_se
                best_ga = (g, a)

    g_opt, a_opt = best_ga
    D_full = sq_dists(Ztr, Ztr)
    D_te = sq_dists(Zte, Ztr)
    if kernel == "rbf":
        K_full = np.exp(-g_opt * D_full)
        K_te = np.exp(-g_opt * D_te)
    else:
        rf = np.sqrt(3.0 * g_opt * D_full)
        rte = np.sqrt(3.0 * g_opt * D_te)
        K_full = (1.0 + rf) * np.exp(-rf)
        K_te = (1.0 + rte) * np.exp(-rte)
    K_full[np.diag_indices_from(K_full)] += a_opt
    ym = float(y_tr.mean())
    c, low = cho_factor(K_full, overwrite_a=True, check_finite=False)
    w = cho_solve((c, low), y_tr - ym, check_finite=False)
    y_pred = K_te @ w + ym

    if not return_model:
        return y_pred, g_opt, a_opt

    # Analytic gradient of RBF KRR w.r.t. raw coordinates Z_te:
    # dg/dZ_te[m, :] = -(2 * g_opt / sc) * sum_i w_i * K_te[m, i] * (Zte[m, :] - Ztr[i, :])
    grad_z = None
    if kernel == "rbf":
        W_mat = K_te * w[None, :]  # (N_te, N_tr)
        # sum_i W_mat[m,i] * Zte[m,:] - W_mat @ Ztr
        grad_z = -(2.0 * g_opt / sc) * (W_mat.sum(axis=1, keepdims=True) * Zte - W_mat @ Ztr)
    return y_pred, g_opt, a_opt, grad_z
