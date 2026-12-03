"""Ensamble (promedio en logit) de predicciones de test.
Uso: python blend.py <nombre_salida> <adj 0|1> <tag1> <tag2> ...  (tag[:peso] opcional)"""
import sys, numpy as np, pandas as pd
from link import OUT, DATA
from pathlib import Path
SUBS = Path(__file__).resolve().parents[1] / "subs"
name, adj, tags = sys.argv[1], sys.argv[2] == "1", sys.argv[3:]
lg = lambda p: np.log(np.clip(p, 1e-5, 1 - 1e-5) / (1 - np.clip(p, 1e-5, 1 - 1e-5)))
T, W = {}, {}
for t in tags:
    k, w = (t.split(":") + ["1"])[:2]
    T[k] = pd.read_parquet(OUT / f"test_{k}.parquet").set_index("ID_REGISTRO"); W[k] = float(w)
first = next(iter(T.values()))
P = pd.DataFrame({k: T[k].P.reindex(first.index) for k in T})
print(P.corr("spearman").round(4))
z = sum(W[k] * lg(P[k]) for k in T) / sum(W.values())
if adj:  # relación "normal" estimada en may->jun
    lag = first.TARGET_LAG1
    z = 0.903 * z + 0.235 * (lag == 1) + 0.097 * lag.isna()
p = 1 / (1 + np.exp(-z))
tmpl = pd.read_csv(DATA / "plantilla_envio.csv")
sub = tmpl[["ID_REGISTRO"]].assign(PROBABILIDAD=tmpl.ID_REGISTRO.map(p))
assert sub.PROBABILIDAD.notna().all() and sub.PROBABILIDAD.between(0, 1).all() and len(sub) == 68248
sub["PROBABILIDAD"] = sub.PROBABILIDAD.round(6).clip(0, 1)
sub.to_csv(SUBS / f"{name}.csv", index=False, float_format="%.6f")
print("saved", name, round(sub.PROBABILIDAD.mean(), 4))
