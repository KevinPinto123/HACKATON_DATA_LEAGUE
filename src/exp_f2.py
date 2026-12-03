import os; os.environ["FEATS"] = "feats2.parquet"
from models import *
from hcv import feat_cols
F2 = [c for c in feat_cols(df) if c not in TLAG + ["L_AUG", "Y", "W", "FOLD"]]
print(len(F), "->", len(F2))
cv("lgb", F2, [0, 1, 2], "lgb_F2_012_julLimpio", use_w=True)
