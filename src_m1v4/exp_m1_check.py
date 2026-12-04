"""¿La mejora del enlace (m1) es real o es ruido de CatBoost?
Compara dos versiones de features con la receta actual (v3, julio limpio, valida agosto) usando
LOS MISMOS FOLDS para ambas y varias semillas. Así se separa el efecto del enlace de dos fuentes de ruido:
  1. FOLD = hash(CLIENT_ID): si el enlace cambia los CLIENT_ID, cambia qué clientes validan en cada fold.
  2. CatBoost depende del orden de las filas y la semilla; features2 ordena por CLIENT_ID.
Uso:  python exp_m1_check.py <feats3_original.parquet> <feats3_m1.parquet> [cat|lgb] [n_semillas]
"""
import sys
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from features import feat_cols

A, B = sys.argv[1], sys.argv[2]
kind = sys.argv[3] if len(sys.argv) > 3 else "cat"
NS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
TLAG = ["TARGET_LAG1", "TARGET_SUM_PREV", "TARGET_MEAN_PREV", "MESES_DESDE_POS"]
CAT = ["GENERO", "ESTADO_CIVIL", "TIPO_VIVIENDA", "NIVEL_EDUCATIVO"]


def prep(path, fold_map):
    df = pd.read_parquet(path)
    for c in CAT:
        df[c] = df[c].astype("category")
    lab = df.pivot_table(index="CLIENT_ID", columns="M", values="TARGET")
    l_aug = df.CLIENT_ID.map(lab[3])
    df["W"] = 1.0
    df.loc[(df.M == 2) & (df.TARGET == 1) & (l_aug == 1), "W"] = 0.0
    df["FOLD"] = df.ID_REGISTRO.map(fold_map).values
    return df


def fit_predict(tr, va, cols, seed):
    if kind == "cat":
        from catboost import CatBoostClassifier, Pool
        cf = [c for c in cols if c in CAT]
        X = lambda d: d[cols].assign(**{c: d[c].astype(str) for c in cf})
        m = CatBoostClassifier(iterations=5000, learning_rate=0.04, depth=6, l2_leaf_reg=10, eval_metric="AUC",
                               od_type="Iter", od_wait=200, thread_count=-1, verbose=0, random_seed=seed, border_count=254)
        m.fit(Pool(X(tr), tr.TARGET, cat_features=cf, weight=tr.W.values),
              eval_set=Pool(X(va), va.TARGET, cat_features=cf), use_best_model=True)
        return m.predict_proba(X(va))[:, 1]
    import lightgbm as lgb
    p = dict(objective="binary", learning_rate=0.02, num_leaves=15, min_child_samples=1000, feature_fraction=0.5,
             bagging_fraction=0.8, bagging_freq=1, lambda_l2=50, n_jobs=-1, verbose=-1, seed=seed)
    b = lgb.train(p, lgb.Dataset(tr[cols], tr.TARGET, weight=tr.W.values), 5000,
                  valid_sets=[lgb.Dataset(va[cols], va.TARGET)], callbacks=[lgb.early_stopping(200, verbose=False)])
    return b.predict(va[cols], num_iteration=b.best_iteration)


def cv(df, cols, seed):
    oof = pd.Series(np.nan, index=df.index); aucs = []
    for k in range(3):
        tr = df[df.M.isin([0, 1, 2]) & (df.FOLD != k)]
        va = df[(df.M == 3) & (df.FOLD == k)]
        p = fit_predict(tr, va, cols, seed)
        oof[va.index] = p; aucs.append(roc_auc_score(va.TARGET, p))
    va = df[df.M == 3]
    return roc_auc_score(va.TARGET, oof[va.index]), np.array(aucs)


# Folds del enlace m1 para AMBAS versiones (si m1 une fragmentos, agrupa más: no hay fuga en ninguna)
idb = pd.read_parquet(B, columns=["ID_REGISTRO", "CLIENT_ID"])
fold_map = pd.Series(((idb.CLIENT_ID * 2654435761 % 2**32) % 3).values, index=idb.ID_REGISTRO.values)
da, db = prep(A, fold_map), prep(B, fold_map)
cols = [c for c in feat_cols(db) if c not in TLAG and c in da.columns]
print(f"{kind}: {len(cols)} variables, mismos folds, {NS} semillas", flush=True)
dif = []
for s in range(NS):
    a, fa = cv(da, cols, s)
    b, fb = cv(db, cols, s)
    dif.append(b - a)
    print(f"semilla {s}: original {a:.5f} | m1 {b:.5f} | dif {b - a:+.5f} | por fold {np.round(fb - fa, 4)}", flush=True)
dif = np.array(dif)
print(f"\nDiferencia media {dif.mean():+.5f} (desvío entre semillas {dif.std():.5f}).")
print("Es real si es >= +0.0005 y positiva en todas las semillas; si cambia de signo, es ruido.")
