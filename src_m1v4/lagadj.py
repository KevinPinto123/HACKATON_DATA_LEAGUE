"""Ajuste post-hoc: logit(p) + coeficientes por TARGET del mes previo del mismo cliente."""
import sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from hcv import hcv, BASE, DELTA, df
from link import DATA
from pathlib import Path
SUBS = Path(__file__).resolve().parents[1] / "subs"
REG = dict(num_leaves=15, min_child_samples=1000, lambda_l2=50, feature_fraction=0.5)
F = BASE + DELTA
lg = lambda p: np.log(p / (1 - p))

def design(d, s):
    l = d.TARGET_LAG1
    return np.c_[lg(np.clip(s, 1e-4, 1 - 1e-4)), (l == 1).astype(float), l.isna().astype(float)]

coefs = {}
for nm, trm, vam in [("normal", [0], 1), ("fuerte", [0, 1], 3)]:
    oof, _ = hcv(F, trm, va_m=vam, name=f"oof {nm}", params=REG, ret=True)
    v = df[df.M == vam]; s = oof[v.index]
    X = design(v, s.values)
    lr = LogisticRegression(C=100).fit(X, v.TARGET)
    adj = lr.decision_function(X)
    print(nm, "coef", lr.coef_.round(3), "AUC modelo %.4f -> ajustado %.4f" % (roc_auc_score(v.TARGET, s), roc_auc_score(v.TARGET, adj)))
    coefs[nm] = lr

raw = pd.read_parquet(SUBS / "sub01_lgb_reg_noJul_raw.parquet")
tmpl = pd.read_csv(DATA / "plantilla_envio.csv")
for nm, tag in [("normal", "sub02_lagNormal"), ("fuerte", "sub03_lagFuerte")]:
    z = coefs[nm].decision_function(design(raw, raw.P_A.values))
    out = raw[["ID_REGISTRO"]].assign(PROBABILIDAD=1 / (1 + np.exp(-z)))
    sub = tmpl[["ID_REGISTRO"]].merge(out, on="ID_REGISTRO", how="left")
    assert sub.PROBABILIDAD.notna().all()
    sub.to_csv(SUBS / f"{tag}.csv", index=False)
    print("saved", tag, "corr con sub01 (rank): %.4f" % pd.Series(z).rank().corr(raw.P_A.rank()))
