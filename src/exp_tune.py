import os, sys; os.environ["FEATS"] = "feats3.parquet"
import models
from models import df, TLAG, cv
from hcv import feat_cols
LC = [c for c in df.columns if c.startswith("LC_")]
F3 = [c for c in feat_cols(df) if c not in TLAG]
F2 = [c for c in F3 if c not in LC]
base = dict(models.LGBP)
CFG = {
    "v3":        (F3, {}),
    "v2_l31":    (F2, dict(num_leaves=31, min_child_samples=500, lambda_l2=20, feature_fraction=0.4)),
    "v2_l63_lr01": (F2, dict(num_leaves=63, min_child_samples=2000, lambda_l2=50, feature_fraction=0.4, learning_rate=0.01)),
    "v2_ff03":   (F2, dict(feature_fraction=0.3, min_child_samples=1500)),
    "v2_extra":  (F2, dict(extra_trees=True, num_leaves=31, min_child_samples=500)),
}
for name in sys.argv[1:]:
    cols, p = CFG[name]
    models.LGBP = dict(base, **p)
    cv("lgb", cols, [0, 1, 2], f"lgb_{name}", use_w=True)
