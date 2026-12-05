"""Mezcla las semillas de nn_semillas.py con el ensamble de arboles y aplica la regla de INGRESO.
    python nn_mezcla.py cv                  -> AUC de agosto segun numero de semillas y peso de la red, y stacking logistico
    python nn_mezcla.py final 0.4 10        -> subs/final_nn_p40_s10.csv (usa las semillas 0..9)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from link import OUT
SUBS = Path(__file__).resolve().parents[1] / "subs"
lg = lambda p: np.log(np.clip(p, 1e-5, 1 - 1e-5) / (1 - np.clip(p, 1e-5, 1 - 1e-5)))
sig = lambda z: 1 / (1 + np.exp(-z))
modo = sys.argv[1]
d = np.load(OUT / f"nns_{modo}.npz")
NS = len([k for k in d.files if k.startswith("ancha_")])
red = lambda ss: pd.Series(sum(lg(np.mean([d[f"{n}_{s}"] for s in ss], axis=0)) for n in ("chica", "ancha")) / 2, index=d["ids"])
f = pd.read_parquet(OUT / "feats.parquet", columns=["ID_REGISTRO", "D1_INGRESO"])
cambio = set(f.loc[f.D1_INGRESO.notna() & (f.D1_INGRESO != 0), "ID_REGISTRO"])

if modo == "final":
    peso, n = float(sys.argv[2]), int(sys.argv[3])
    assert n <= NS, f"solo hay {NS} semillas"
    sub = pd.read_csv(SUBS / "final_m1v4cc.csv")
    q = sub.ID_REGISTRO.map(red(range(n)))
    assert q.notna().all()
    p = sig((1 - peso) * lg(sub.PROBABILIDAD.values) + peso * q.values)
    p = np.where(sub.ID_REGISTRO.isin(cambio), 0.90 + 0.09 * p, p)
    sub["PROBABILIDAD"] = np.round(p, 6).clip(0, 1)
    assert len(sub) == 68248 and sub.PROBABILIDAD.notna().all()
    nom = f"final_nn_p{round(peso * 100)}_s{n}"
    sub.to_csv(SUBS / f"{nom}.csv", index=False, float_format="%.6f")
    for o in ("final_nn", "final_nn_p40"):
        b = pd.read_csv(SUBS / f"{o}.csv").set_index("ID_REGISTRO").PROBABILIDAD.reindex(sub.ID_REGISTRO).values
        print(nom, "vs", o, "rangos", round(pd.Series(p).corr(pd.Series(b), "spearman"), 5), "dif max", round(np.abs(p - b).max(), 5))
else:
    o = pd.read_csv(OUT / "oof_agosto_ensamble8.csv")
    c = o.ID_REGISTRO.isin(cambio).values; t, k = o.TARGET.values, o.FOLD.values; zb = lg(o.PRED_ENSAMBLE8.values)
    regla = lambda p: np.where(c, 0.90 + 0.09 * p, p)
    def fila(nom, p):
        print(f"{nom:34s} {roc_auc_score(t, p):.5f} | " + " ".join(f"{roc_auc_score(t[k == i], p[k == i]):.5f}" for i in range(3)))
    fila("arboles + regla", regla(sig(zb)))
    for s in range(NS):
        fila(f"p0.4, solo semilla {s}", regla(sig(0.6 * zb + 0.4 * o.ID_REGISTRO.map(red([s])).values)))
    for n in range(1, NS + 1):
        z = o.ID_REGISTRO.map(red(range(n))).values
        for w in (0.3, 0.4, 0.5):
            fila(f"peso {w}, {n} semillas", regla(sig((1 - w) * zb + w * z)))
    # stacking logistico por fold: aprende los pesos en 2 folds y predice el tercero
    from sklearn.linear_model import LogisticRegression
    ff = pd.read_parquet(OUT / "feats4.parquet", columns=["ID_REGISTRO", "PRESENT_PREV", "LC_N"]).set_index("ID_REGISTRO").reindex(o.ID_REGISTRO)
    pr = ff.PRESENT_PREV.fillna(0).values; h = ff.LC_N.fillna(0).values
    for nom, X in (("stacking (2 entradas)", np.c_[zb, z]), ("stacking + segmentos", np.c_[zb, z, pr, h, zb * pr, z * pr, zb * h])):
        p = np.empty(len(t))
        for i in range(3):
            p[k == i] = LogisticRegression(C=1.0, max_iter=2000).fit(X[k != i], t[k != i]).predict_proba(X[k == i])[:, 1]
        fila(nom, regla(p))
