"""CV honesta genérica (valida agosto, folds por cliente) para LGB / CatBoost / XGB."""
import numpy as np, pandas as pd, lightgbm as lgb, xgboost as xgb
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import roc_auc_score
from hcv import df, BASE, DELTA, TLAG
from link import OUT

CAT = ["GENERO", "ESTADO_CIVIL", "TIPO_VIVIENDA", "NIVEL_EDUCATIVO"]
F = BASE + DELTA
LGBP = dict(objective="binary", learning_rate=0.02, num_leaves=15, min_child_samples=1000,
            feature_fraction=0.5, bagging_fraction=0.8, bagging_freq=1, lambda_l2=50,
            n_jobs=32, verbose=-1, seed=0)

# Etiqueta de julio "limpia": julio=1 mezcla desembolsos de ago y sep.
lab = df.pivot_table(index="CLIENT_ID", columns="M", values="TARGET")
df["L_AUG"] = df.CLIENT_ID.map(lab[3])
jul = df.M == 2
df["Y"] = df.TARGET
df["W"] = 1.0
amb = jul & (df.TARGET == 1) & (df.L_AUG == 1)   # podría ser solo desembolso de sep
df.loc[amb, "W"] = 0.0


def fit_predict(kind, tr, va, cols, w=None, iters=None):
    if kind == "lgb":
        dva = lgb.Dataset(va[cols], va.Y)
        b = lgb.train(LGBP, lgb.Dataset(tr[cols], tr.Y, weight=w), iters or 5000,
                      valid_sets=None if iters else [dva],
                      callbacks=[] if iters else [lgb.early_stopping(200, verbose=False)])
        return b.predict(va[cols], num_iteration=None if iters else b.best_iteration), (iters or b.best_iteration)
    if kind == "cat":
        cf = [c for c in cols if c in CAT]
        X = lambda d: d[cols].assign(**{c: d[c].astype(str) for c in cf})
        m = CatBoostClassifier(iterations=iters or 5000, learning_rate=0.04, depth=6, l2_leaf_reg=10,
                               eval_metric="AUC", od_type=None if iters else "Iter", od_wait=None if iters else 200,
                               thread_count=32, verbose=0, random_seed=0, border_count=254)
        m.fit(Pool(X(tr), tr.Y, cat_features=cf, weight=w),
              eval_set=None if iters else Pool(X(va), va.Y, cat_features=cf), use_best_model=not iters)
        return m.predict_proba(X(va))[:, 1], (iters or m.get_best_iteration())
    if kind == "xgb":
        p = dict(objective="binary:logistic", eval_metric="auc", eta=0.02, max_depth=5, min_child_weight=50,
                 subsample=0.8, colsample_bytree=0.5, reg_lambda=50, tree_method="hist", nthread=32,
                 max_cat_to_onehot=1, seed=LGBP["seed"])
        dtr = xgb.DMatrix(tr[cols], tr.Y, weight=w, enable_categorical=True)
        dva = xgb.DMatrix(va[cols], va.Y, enable_categorical=True)
        if iters:
            b = xgb.train(p, dtr, iters); return b.predict(dva), iters
        b = xgb.train(p, dtr, 5000, evals=[(dva, "va")], early_stopping_rounds=200, verbose_eval=False)
        return b.predict(dva, iteration_range=(0, b.best_iteration + 1)), b.best_iteration


def cv(kind, cols, tr_m, name, use_w=False):
    oof = pd.Series(np.nan, index=df.index); its = []; aucs = []
    for k in range(3):
        tr = df[df.M.isin(tr_m) & (df.FOLD != k)]
        va = df[(df.M == 3) & (df.FOLD == k)]
        p, it = fit_predict(kind, tr, va, cols, w=tr.W.values if use_w else None)
        oof[va.index] = p; its.append(it); aucs.append(roc_auc_score(va.Y, p))
    va = df[df.M == 3]
    auc = roc_auc_score(va.Y, oof[va.index])
    print(f"{name:34s} AUC={auc:.5f} folds={np.round(aucs,4)} its={its}", flush=True)
    oof[va.index].rename(name).to_frame().to_parquet(OUT / f"oof_{name}.parquet")
    return auc


if __name__ == "__main__":
    import sys
    which = sys.argv[1:]
    if "lgb" in which:
        cv("lgb", F, [0, 1], "lgb_F_01")
        cv("lgb", F, [0, 1, 2], "lgb_F_012_julLimpio", use_w=True)
    if "cat" in which:
        cv("cat", F, [0, 1], "cat_F_01")
    if "xgb" in which:
        cv("xgb", F, [0, 1], "xgb_F_01")
