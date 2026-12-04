"""CV honesta: valida en un mes, excluyendo del train a los clientes del fold de validación."""
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
from link import OUT
from features import feat_cols

import os
df = pd.read_parquet(OUT / os.environ.get("FEATS", "feats.parquet"))
for c in ["GENERO", "ESTADO_CIVIL", "TIPO_VIVIENDA", "NIVEL_EDUCATIVO"]:
    df[c] = df[c].astype("category")
df["FOLD"] = (df.CLIENT_ID * 2654435761 % 2**32) % 3
ALL = feat_cols(df)
TLAG = ["TARGET_LAG1", "TARGET_SUM_PREV", "TARGET_MEAN_PREV", "MESES_DESDE_POS"]
HIST = ["PRESENT_PREV", "GAP_PREV", "N_APARICIONES_PREV", "NUEVO_CRED_ENT", "PCT_D1_SALCAP"]
DELTA = [c for c in ALL if c.startswith(("D1_", "D2_"))] + HIST
BASE = [c for c in ALL if c not in DELTA + TLAG]

P = dict(objective="binary", learning_rate=0.05, num_leaves=63, min_child_samples=200,
         feature_fraction=0.6, bagging_fraction=0.8, bagging_freq=1, lambda_l2=10,
         n_jobs=32, verbose=-1, seed=0)


def hcv(cols, tr_m, va_m=3, name="", wjul=1.0, params=None, ret=False):
    p = dict(P, **(params or {}))
    aucs, its, oof = [], [], pd.Series(np.nan, index=df.index)
    for k in range(3):
        tr = df[df.M.isin(tr_m) & (df.FOLD != k)]
        va = df[(df.M == va_m) & (df.FOLD == k)]
        w = np.where(tr.M == 2, wjul, 1.0)
        b = lgb.train(p, lgb.Dataset(tr[cols], tr.TARGET, weight=w), 4000,
                      valid_sets=[lgb.Dataset(va[cols], va.TARGET)],
                      callbacks=[lgb.early_stopping(150, verbose=False)])
        pr = b.predict(va[cols], num_iteration=b.best_iteration)
        oof[va.index] = pr
        aucs.append(roc_auc_score(va.TARGET, pr)); its.append(b.best_iteration)
    print(f"{name:28s} tr={tr_m} va={va_m} wjul={wjul} AUC={np.mean(aucs):.5f} ±{np.std(aucs):.4f} its={its}", flush=True)
    return (oof, b) if ret else np.mean(aucs)


if __name__ == "__main__":
    hcv(BASE, [0, 1, 2], name="base")
    hcv(BASE, [0, 1], name="base")
    hcv(BASE + DELTA, [0, 1, 2], name="base+delta")
    hcv(BASE + DELTA, [0, 1], name="base+delta")
    hcv(BASE + DELTA, [0, 1, 2], name="base+delta", wjul=0.5)
