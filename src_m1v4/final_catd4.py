"""Sexto modelo: CatBoost profundidad 4 sobre M1+v4. CV: sola 0.72777; ensamble 0.72863 -> 0.72918 (3/3 folds).
Uso (despues de python run_all.py v4):  python final_catd4.py  ->  subs/final_m1v4c.csv"""
import os, sys, subprocess
os.environ["FEATS"] = "feats4.parquet"
import numpy as np
from catboost import CatBoostClassifier, Pool
import models
from models import TLAG, CAT
from hcv import feat_cols
from julio import julio_suave
from link import OUT

df = julio_suave(models.df, 4)
cols = [c for c in feat_cols(df) if c not in TLAG]
cf = [c for c in cols if c in CAT]
X = lambda d: d[cols].assign(**{c: d[c].astype(str) for c in cf})
tr = df[df.M.isin([0, 1, 2, 3])]
te = df[df.M == 4]
pred = np.zeros(len(te))
for s in range(3):
    # 1665 = 1.15 x media de las iteraciones de la CV (1056, 1649, 1640)
    m = CatBoostClassifier(iterations=1665, depth=4, learning_rate=0.04, l2_leaf_reg=10, border_count=128,
                           random_seed=s, thread_count=-1, verbose=0)
    m.fit(Pool(X(tr), tr.TARGET, cat_features=cf, weight=tr.W))
    pred += m.predict_proba(Pool(X(te), cat_features=cf))[:, 1] / 3
    print("v4_catd4 seed", s, "ok", flush=True)
te[["ID_REGISTRO", "CLIENT_ID", "TARGET_LAG1"]].assign(P=pred).to_parquet(OUT / "test_v4_catd4.parquet")
subprocess.run([sys.executable, "blend.py", "final_m1v4c", "0", "v3_lgb_v4", "v3_lgbx_v4", "v3_xgb_v4",
                "v3_cat_v4", "v2_lgbx_v4", "v4_catd4"], check=True)
