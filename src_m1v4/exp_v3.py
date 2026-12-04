import os, sys; os.environ["FEATS"] = "feats3.parquet"
import models
from models import df, TLAG, cv
from hcv import feat_cols
F3 = [c for c in feat_cols(df) if c not in TLAG]
base = dict(models.LGBP)
w = sys.argv[1]
if w == "lgbx":
    models.LGBP = dict(base, extra_trees=True, num_leaves=31, min_child_samples=500)
    cv("lgb", F3, [0, 1, 2], "v3_lgbx", use_w=True)
if w == "lgb":
    cv("lgb", F3, [0, 1, 2], "v3_lgb", use_w=True)
if w == "xgb": cv("xgb", F3, [0, 1, 2], "v3_xgb", use_w=True)
if w == "cat": cv("cat", F3, [0, 1, 2], "v3_cat", use_w=True)
