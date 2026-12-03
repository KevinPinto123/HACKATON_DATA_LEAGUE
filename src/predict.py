"""Entrena el modelo final y genera envíos.
Uso: python predict.py <nombre> <meses_train separados por coma> <n_iter> [peso_julio]
"""
import sys, json, numpy as np, pandas as pd, lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from hcv import df, BASE, DELTA, P, hcv
from link import DATA
from pathlib import Path

SUBS = Path(__file__).resolve().parents[1] / "subs"
SUBS.mkdir(exist_ok=True)
name = sys.argv[1]
tr_m = [int(x) for x in sys.argv[2].split(",")]
n_iter = int(sys.argv[3])
wjul = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
params = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
F = BASE + DELTA
p = dict(P, **params)

tr = df[df.M.isin(tr_m)]
te = df[df.M == 4]
w = np.where(tr.M == 2, wjul, 1.0)
pred = np.zeros(len(te))
SEEDS = [0, 1, 2, 3, 4]
for s in SEEDS:
    b = lgb.train(dict(p, seed=s), lgb.Dataset(tr[F], tr.TARGET, weight=w), n_iter)
    pred += b.predict(te[F]) / len(SEEDS)

tmpl = pd.read_csv(DATA / "plantilla_envio.csv")
out = te[["ID_REGISTRO"]].assign(PROBABILIDAD=pred)
sub = tmpl[["ID_REGISTRO"]].merge(out, on="ID_REGISTRO", how="left")
assert sub.PROBABILIDAD.notna().all() and len(sub) == len(tmpl)
sub.to_csv(SUBS / f"{name}.csv", index=False)
te.assign(P_A=pred)[["ID_REGISTRO", "CLIENT_ID", "P_A", "TARGET_LAG1", "PRESENT_PREV"]].to_parquet(SUBS / f"{name}_raw.parquet")
print("saved", SUBS / f"{name}.csv", sub.PROBABILIDAD.describe().round(4).to_dict())
