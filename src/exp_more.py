import os, sys; os.environ["FEATS"] = "feats3.parquet"
import numpy as np, pandas as pd
import models
from models import df, TLAG, cv
from hcv import feat_cols
F3 = [c for c in feat_cols(df) if c not in TLAG]
w = sys.argv[1]
if w == "exit":
    pres = set(zip(df.CLIENT_ID, df.M))
    df["EXIT"] = [float((c, m + 1) not in pres) for c, m in zip(df.CLIENT_ID, df.M)]
    print(df[df.M < 4].groupby("M").EXIT.mean().round(3).to_dict(), "AUC exit vs target en ago:",
          round(__import__("sklearn.metrics").metrics.roc_auc_score(df[df.M == 3].TARGET, df[df.M == 3].EXIT), 4))
    tr = df.M.isin([0, 1, 2])
    df.loc[tr, "Y"] = df.loc[tr, "EXIT"]; df.loc[tr, "W"] = 1.0
    cv("lgb", F3, [0, 1, 2], "v3_exit", use_w=True)
if w == "cat8":
    import catboost
    _o = catboost.CatBoostClassifier.__init__
    def _i(self, *a, **k): k.update(depth=8, l2_leaf_reg=20, learning_rate=0.03); _o(self, *a, **k)
    catboost.CatBoostClassifier.__init__ = _i
    cv("cat", F3, [0, 1, 2], "v3_cat8", use_w=True)
