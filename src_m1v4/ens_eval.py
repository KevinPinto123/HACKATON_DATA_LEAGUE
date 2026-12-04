"""Evalúa ensambles sobre OOF de agosto: promedio simple, pesos Caruana, y aporte con IC bootstrap."""
import sys, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from link import OUT
y = pd.read_parquet(OUT / "feats.parquet", columns=["TARGET"]).TARGET
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))


def load(names):
    O = {n: pd.read_parquet(OUT / f"oof_{n}.parquet").iloc[:, 0] for n in names}
    idx = next(iter(O.values())).index
    return {n: lg(O[n].reindex(idx).values) for n in O}, y[idx].values


def caruana(Z, t, steps=40, init=None):
    """Selección greedy con reemplazo (Caruana). Devuelve pesos."""
    names = list(Z); cnt = dict.fromkeys(names, 0); cur = np.zeros(len(t)); n = 0
    for k in (init or []): cnt[k] += 1; cur += Z[k]; n += 1
    for _ in range(steps):
        best = max(names, key=lambda k: roc_auc_score(t, (cur + Z[k]) / (n + 1)))
        cnt[best] += 1; cur += Z[best]; n += 1
    return {k: v / n for k, v in cnt.items() if v}


def score(Z, w, idx=None):
    s = sum(w[k] * Z[k] for k in w)
    return s if idx is None else s[idx]


def boot_gain(Z, t, wa, wb, B=300, seed=0):
    rng = np.random.default_rng(seed); sa, sb = score(Z, wa), score(Z, wb); g = []
    for _ in range(B):
        i = rng.integers(0, len(t), len(t)); g.append(roc_auc_score(t[i], sb[i]) - roc_auc_score(t[i], sa[i]))
    g = np.array(g); return g.mean(), np.percentile(g, 2.5), np.percentile(g, 97.5)


if __name__ == "__main__":
    base = ["v3_lgb", "v3_lgbx", "v3_xgb", "v3_cat", "lgb_v2_extra"]
    extra = sys.argv[1:]
    Z, t = load(base + extra)
    wb = {k: 1 / len(base) for k in base}
    print("ref promedio simple 5 árboles: %.5f" % roc_auc_score(t, score(Z, wb)))
    wc = caruana({k: Z[k] for k in base}, t)
    print("Caruana solo árboles: %.5f" % roc_auc_score(t, score(Z, wc)), {k: round(v, 2) for k, v in wc.items()})
    for e in extra:
        for a in [0.1, 0.2, 0.3]:
            w = {k: v * (1 - a) for k, v in wb.items()}; w[e] = a
            m, lo, hi = boot_gain(Z, t, wb, w)
            print(f"+{e} peso {a}: AUC {roc_auc_score(t, score(Z, w)):.5f}  aporte {m:+.5f} IC95 [{lo:+.5f}, {hi:+.5f}]")
    if extra:
        wc2 = caruana(Z, t)
        print("Caruana con todo: %.5f" % roc_auc_score(t, score(Z, wc2)), {k: round(v, 2) for k, v in wc2.items()})
