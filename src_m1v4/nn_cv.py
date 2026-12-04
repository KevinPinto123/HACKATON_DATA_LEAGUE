"""CV en agosto de la red y de su mezcla con el ensamble (mismos folds por cliente).
Uso (desde src_m1v4/, despues de run_all.py v4):  python nn_cv.py
Necesita work_m1v4/oof_agosto_ensamble8.csv (predicciones de validacion del ensamble de 8 arboles)."""
import os, gc
os.environ["FEATS"] = "feats4.parquet"
from pathlib import Path
import numpy as np, pandas as pd, torch, torch.nn as nn
from sklearn.metrics import roc_auc_score
import models
from models import TLAG, CAT
from hcv import feat_cols
from julio import julio_suave
from link import OUT

NB, EPOCAS, LR, WD, DROP, PESO_RED = 8, 16, 1.5e-3, 0.2, 0.35, 0.3
CONFIGS = {"chica": dict(k=8, h=96), "ancha": dict(k=16, h=160)}
df = julio_suave(models.df, 3)
df = df[df.M < 4].reset_index(drop=True)
cols = [c for c in feat_cols(df) if c not in TLAG]
cat = [c for c in cols if c in CAT]
num = [c for c in cols if c not in cat]
# mismas funciones que el modelo final
codigo = (Path(__file__).parent / "nn_final.py").read_text(encoding="utf-8")
exec(codigo[codigo.index("def preparar("):codigo.index("X = preparar(df, tr)")])

oof = {n: np.full(len(df), np.nan) for n in CONFIGS}
for fold in range(3):
    tr = (df.M.isin([0, 1, 2]) & (df.FOLD != fold)).values
    va = ((df.M == 3) & (df.FOLD == fold)).values
    X = preparar(df, tr)
    Xtr, Xva = X[tr], X[va]
    del X
    gc.collect()
    y = df.Y.values[tr].astype("float32")
    w = df.W.values[tr].astype("float32")
    for n, cfg in CONFIGS.items():
        oof[n][va] = entrenar(Xtr, y, w / w.mean(), Xva, semilla=0, **cfg)
        print(f"fold {fold} red {n}: AUC {roc_auc_score(df.Y.values[va], oof[n][va]):.5f}", flush=True)

lg = lambda p: np.log(np.clip(p, 1e-5, 1 - 1e-5) / (1 - np.clip(p, 1e-5, 1 - 1e-5)))
sig = lambda z: 1 / (1 + np.exp(-z))
o = pd.read_csv(OUT / "oof_agosto_ensamble8.csv")
va = (df.M == 3).values
red = sum(o.ID_REGISTRO.map(pd.Series(lg(oof[n][va]), index=df.ID_REGISTRO.values[va])).values for n in CONFIGS) / len(CONFIGS)
f = pd.read_parquet(OUT / "feats.parquet", columns=["ID_REGISTRO", "D1_INGRESO"])
cambio = o.ID_REGISTRO.isin(f.ID_REGISTRO[f.D1_INGRESO.notna() & (f.D1_INGRESO != 0)]).values
regla = lambda p: np.where(cambio, 0.90 + 0.09 * p, p)
t, k = o.TARGET.values, o.FOLD.values
base = o.PRED_ENSAMBLE8.values
print("\nAUC agosto: total | fold 0, 1, 2")
for nombre, p in [("ensamble 8", base), ("ensamble 8 + regla", regla(base)), ("red sola", sig(red)),
                  ("ensamble + red + regla", regla(sig((1 - PESO_RED) * lg(base) + PESO_RED * red)))]:
    print(f"{nombre:24s} {roc_auc_score(t, p):.5f} | " + " ".join(f"{roc_auc_score(t[k == i], p[k == i]):.5f}" for i in range(3)))
