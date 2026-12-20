import json, sys
d = json.load(open(sys.argv[1])); s = json.load(open(sys.argv[2]))
W = [1, 2, 4, 8, 16]; b = [x / 1e9 for x in (11070734, 3400027, 1242954, 508935, 226084)]
P = s["forecast_probabilities_on_grid"]
rows = {}
for res in ("standard", "refined"):
    rr = []
    for pool in ("test_a", "test_b"):
        blk = d["pools"][pool][res]
        for L in blk["launches"]:
            rr.append(([sum(L["counts"][t][k] for t in range(len(L["counts"]))) for k in range(5)], blk["n"] * len(L["counts"])))
    rows[res] = rr
def D(p, idx, res):
    tot = sum(rows[res][i][1] for i in idx)
    q = [sum(rows[res][i][0][k] for i in idx) / tot for k in range(5)]
    return 1e12 * sum(w * ((pk - qk) ** 2 - (bk - qk) ** 2) for w, pk, bk, qk in zip(W, p, b, q))
N = len(rows["standard"]); out = {}
for name in ("ours", "issue880"):
    out[name] = {}
    for res in rows:
        vals = [D(P[name], [i for i in range(N) if i != j], res) for j in range(N)]
        out[name][res] = {"full": D(P[name], range(N), res), "drop_one_min": min(vals), "drop_one_max": max(vals)}
print(json.dumps(out, indent=1))
