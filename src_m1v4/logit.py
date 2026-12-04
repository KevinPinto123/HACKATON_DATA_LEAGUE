"""Miembro de otra familia: regresión logística sobre variables en tramos (scorecard).
Uso: python logit.py cv | python logit.py final"""
import os, sys; os.environ["FEATS"] = "feats3.parquet"
import numpy as np, pandas as pd, scipy.sparse as sp
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from models import df, TLAG, CAT
from hcv import feat_cols
from link import OUT

COLS = [c for c in feat_cols(df) if c not in TLAG]
NUM = [c for c in COLS if c not in CAT]
NB = 20


def encode(tr, others):
    """Tramos por cuantiles aprendidos en train; NaN = tramo propio; categóricas one-hot."""
    blocks_tr, blocks_o = [], [[] for _ in others]
    for c in NUM:
        x = tr[c].astype(float)
        qs = np.unique(np.nanquantile(x, np.linspace(0, 1, NB + 1)[1:-1]))
        def b(v):
            v = v.astype(float).values
            k = np.searchsorted(qs, v, side="right")
            return np.where(np.isnan(v), len(qs) + 1, k)
        nb = len(qs) + 2
        for out, d in [(blocks_tr, tr)] + [(blocks_o[i], o) for i, o in enumerate(others)]:
            k = b(d[c])
            out.append(sp.csr_matrix((np.ones(len(k)), (np.arange(len(k)), k)), shape=(len(k), nb)))
    for c in CAT:
        cats = pd.Index(tr[c].astype(str).unique())
        for out, d in [(blocks_tr, tr)] + [(blocks_o[i], o) for i, o in enumerate(others)]:
            k = cats.get_indexer(d[c].astype(str)); k = np.where(k < 0, len(cats), k)
            out.append(sp.csr_matrix((np.ones(len(k)), (np.arange(len(k)), k)), shape=(len(k), len(cats) + 1)))
    return sp.hstack(blocks_tr).tocsr(), [sp.hstack(bl).tocsr() for bl in blocks_o]


def fit(Xtr, y, w, C):
    m = LogisticRegression(C=C, max_iter=3000, solver="lbfgs")
    m.fit(Xtr, y, sample_weight=w)
    return m


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "cv":
        for C in [float(x) for x in sys.argv[2:]] or [0.05]:
            oof = pd.Series(np.nan, index=df.index); aucs = []
            for k in range(3):
                tr = df[df.M.isin([0, 1, 2]) & (df.FOLD != k) & (df.W > 0)]
                va = df[(df.M == 3) & (df.FOLD == k)]
                Xtr, (Xva,) = encode(tr, [va])
                m = fit(Xtr, tr.Y, None, C)
                p = m.predict_proba(Xva)[:, 1]; oof[va.index] = p; aucs.append(roc_auc_score(va.Y, p))
            va = df[df.M == 3]
            print(f"logit C={C} AUC={roc_auc_score(va.Y, oof[va.index]):.5f} folds={np.round(aucs,4)}", flush=True)
            oof[va.index].rename("logit").to_frame().to_parquet(OUT / f"oof_v3_logit_C{C}.parquet")
    else:
        C = float(sys.argv[2])
        tr = df[df.M.isin([0, 1, 2, 3]) & (df.W > 0)]; te = df[df.M == 4]
        Xtr, (Xte,) = encode(tr, [te])
        p = fit(Xtr, tr.Y, None, C).predict_proba(Xte)[:, 1]
        te[["ID_REGISTRO", "CLIENT_ID", "TARGET_LAG1"]].assign(P=p).to_parquet(OUT / "test_v3_logit.parquet")
        print("saved test_v3_logit", round(p.mean(), 4))
