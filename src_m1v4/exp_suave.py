"""Confirma la variante v4 con los modelos reales (misma CV honesta: agosto, 3 folds por cliente).
Requiere work/feats4.parquet (python features4.py). Uso: python exp_suave.py [lgb|lgbx|xgb|cat]
Compara la receta actual (features v3, julio limpio) con v4 (v3 + HX_* + julio suave + recencia).
Guarda oof_v3_<modelo>_base y oof_v4_<modelo> para ens_eval.py."""
import os, sys
os.environ["FEATS"] = "feats4.parquet"
import models
from models import TLAG, cv
from hcv import feat_cols
from julio import julio_suave

kind = sys.argv[1] if len(sys.argv) > 1 else "lgb"
if kind == "lgbx":
    models.LGBP.update({"extra_trees": True, "num_leaves": 31, "min_child_samples": 500})
k = "lgb" if kind == "lgbx" else kind
F4 = [c for c in feat_cols(models.df) if c not in TLAG]
F3 = [c for c in F4 if not c.startswith("HX_")]
base = cv(k, F3, [0, 1, 2], f"v3_{kind}_base", use_w=True)
models.df = julio_suave(models.df, 3)
nuevo = cv(k, F4, [0, 1, 2], f"v4_{kind}", use_w=True)
print(f"{kind}: actual {base:.5f} -> v4 {nuevo:.5f} ({nuevo - base:+.5f}). Regla: >= +0.0005 y sube en los 3 folds.")
