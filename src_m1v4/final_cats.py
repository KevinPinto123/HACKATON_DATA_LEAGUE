"""Modelos 7 y 8: otros dos CatBoost. CV del ensamble de 8: 0.72937 (M1+v4 solo: 0.72863), sube en 3/3 folds.
Uso (despues de run_all.py v4 y final_catd4.py):  python final_cats.py  ->  subs/final_m1v4cc.csv"""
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
# iteraciones = 1.15 x media de la CV
CONF = {"v4_catd5": dict(iterations=2211, depth=5, learning_rate=0.025, l2_leaf_reg=30, rsm=0.6),
        "v4_catd6": dict(iterations=1755, depth=6, learning_rate=0.03, l2_leaf_reg=30, rsm=0.4, random_strength=2)}
for tag, cfg in CONF.items():
    pred = np.zeros(len(te))
    for s in range(3):
        m = CatBoostClassifier(border_count=128, random_seed=s, thread_count=-1, verbose=0, **cfg)
        m.fit(Pool(X(tr), tr.Y, cat_features=cf, weight=tr.W))
        pred += m.predict_proba(Pool(X(te), cat_features=cf))[:, 1] / 3
        print(tag, "seed", s, "ok", flush=True)
    te[["ID_REGISTRO", "CLIENT_ID", "TARGET_LAG1"]].assign(P=pred).to_parquet(OUT / f"test_{tag}.parquet")
subprocess.run([sys.executable, "blend.py", "final_m1v4cc", "0", "v3_lgb_v4", "v3_lgbx_v4", "v3_xgb_v4",
                "v3_cat_v4", "v2_lgbx_v4", "v4_catd4", "v4_catd5", "v4_catd6"], check=True)
