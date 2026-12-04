from hcv import *

def nongroup(cols, tr_m, va_m, name, params=None):
    p = dict(P, **(params or {}))
    tr, va = df[df.M.isin(tr_m)], df[df.M == va_m]
    aucs = []
    for k in range(3):
        v = va[va.FOLD == k]
        b = lgb.train(p, lgb.Dataset(tr[cols], tr.TARGET), 4000, valid_sets=[lgb.Dataset(v[cols], v.TARGET)],
                      callbacks=[lgb.early_stopping(150, verbose=False)])
        aucs.append(roc_auc_score(v.TARGET, b.predict(v[cols], num_iteration=b.best_iteration)))
    print(f"{name:28s} NONGROUP tr={tr_m} va={va_m} AUC={np.mean(aucs):.5f} it={b.best_iteration}", flush=True)

F = BASE + DELTA
REG = dict(num_leaves=15, min_child_samples=1000, lambda_l2=50, feature_fraction=0.5)
hcv(F, [0, 1], name="F reg", params=REG)
hcv(F, [0, 1], name="F reg lr.02", params=dict(REG, learning_rate=0.02))
hcv(F, [0, 1], name="F leaves7", params=dict(REG, num_leaves=7, learning_rate=0.03))
hcv(BASE, [0], va_m=1, name="base grouped")
nongroup(BASE, [0], 1, "base")
hcv(BASE + ["TARGET_LAG1"], [0], va_m=1, name="base+lag grouped")  # lag NaN en train -> referencia
