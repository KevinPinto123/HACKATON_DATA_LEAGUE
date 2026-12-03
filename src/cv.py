import sys, numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
from link import OUT
from features import feat_cols

df = pd.read_parquet(OUT / "feats.parquet")
for c in ["GENERO", "ESTADO_CIVIL", "TIPO_VIVIENDA", "NIVEL_EDUCATIVO"]:
    df[c] = df[c].astype("category")
ALL = feat_cols(df)
PANEL = [c for c in ALL if c.startswith(("D1_", "D2_")) or c in
         ("PRESENT_PREV", "GAP_PREV", "N_APARICIONES_PREV", "TARGET_LAG1", "TARGET_SUM_PREV",
          "TARGET_MEAN_PREV", "MESES_DESDE_POS", "NUEVO_CRED_ENT", "PCT_D1_SALCAP")]
BASE = [c for c in ALL if c not in PANEL]

P = dict(objective="binary", learning_rate=0.03, num_leaves=63, min_child_samples=100,
         feature_fraction=0.6, bagging_fraction=0.8, bagging_freq=1, lambda_l2=5,
         n_jobs=32, verbose=-1, seed=0)


def run(cols, tr_m, va_m, name):
    tr, va = df[df.M.isin(tr_m)], df[df.M == va_m]
    dtr = lgb.Dataset(tr[cols], tr.TARGET); dva = lgb.Dataset(va[cols], va.TARGET)
    b = lgb.train(P, dtr, 5000, valid_sets=[dva], callbacks=[lgb.early_stopping(200, verbose=False)])
    p = b.predict(va[cols], num_iteration=b.best_iteration)
    auc = roc_auc_score(va.TARGET, p)
    print(f"{name:12s} train={tr_m} valid={va_m} AUC={auc:.5f} iters={b.best_iteration}", flush=True)
    return b, auc


if __name__ == "__main__":
    for name, cols in [("base", BASE), ("base+panel", ALL)]:
        run(cols, [0, 1, 2], 3, name)
        run(cols, [0, 1], 2, name)
    b, _ = run(ALL, [0, 1, 2], 3, "all")
    imp = pd.Series(b.feature_importance("gain"), ALL).sort_values(ascending=False)
    print((imp / imp.sum()).head(30).round(4).to_string())
