"""Entrena con todos los meses (julio limpio) y guarda predicciones de test.
Uso: python final.py <lgb|cat|xgb> <iters> <nseeds> <feats.parquet> <tag> [params_json_lgb]"""
import os, sys, json
kind, iters, nseeds, feats, tag = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
os.environ["FEATS"] = feats
import numpy as np, pandas as pd
import models
from models import df, TLAG, fit_predict
from hcv import feat_cols
from link import OUT
if len(sys.argv) > 6: models.LGBP.update(json.loads(sys.argv[6]))
if os.environ.get("JUL_SUAVE") == "1":   # variante v4 (ver julio.py)
    from julio import julio_suave
    df = julio_suave(df, 4)
cols = [c for c in feat_cols(df) if c not in TLAG]
tr = df[df.M.isin([0, 1, 2, 3])]
te = df[df.M == 4].assign(Y=0)
pred = np.zeros(len(te))
for s in range(nseeds):
    models.LGBP["seed"] = s
    if kind == "cat":
        from catboost import CatBoostClassifier
        _orig = CatBoostClassifier.__init__
        def _init(self, *a, **k): k["random_seed"] = s; _orig(self, *a, **k)
        CatBoostClassifier.__init__ = _init
    p, _ = fit_predict(kind, tr, te, cols, w=tr.W.values, iters=iters)
    if kind == "cat": CatBoostClassifier.__init__ = _orig
    pred += p / nseeds
    print(tag, "seed", s, "ok", flush=True)
out = te[["ID_REGISTRO", "CLIENT_ID", "TARGET_LAG1"]].assign(P=pred)
out.to_parquet(OUT / f"test_{tag}.parquet")
print("saved", tag, len(cols), "feats", out.P.describe().round(4).to_dict())
