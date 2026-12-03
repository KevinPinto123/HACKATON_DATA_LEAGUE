import os, sys; os.environ["FEATS"] = "feats2.parquet"
from models import *
from hcv import feat_cols
F2 = [c for c in feat_cols(df) if c not in TLAG]
assert "FOLD" not in F2
w = sys.argv[1]
if w == "cat": cv("cat", F2, [0, 1, 2], "cat_F2_012_julLimpio", use_w=True)
if w == "xgb": cv("xgb", F2, [0, 1, 2], "xgb_F2_012_julLimpio", use_w=True)
if w == "lgbamb":
    df.loc[(df.M == 2) & (df.TARGET == 1) & (df.L_AUG == 1), "W"] = 0.5
    cv("lgb", F2, [0, 1, 2], "lgb_F2_012_amb05", use_w=True)
