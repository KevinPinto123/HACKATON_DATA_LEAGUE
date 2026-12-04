"""Combina TODO: agrega al mejor ensamble (final_m1v4cc, 8 modelos) los LightGBM afinados con Optuna
y aplica la regla de INGRESO.
Uso (desde src_m1v4/, cuando exp_optuna_v4.py ya termino):  python final_optuna.py
Usa cada work_m1v4/optuna_lgb.csv y optuna_lgbx.csv que encuentre.
Salida: subs/final_combo.csv"""
import os
os.environ["FEATS"] = "feats4.parquet"
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
import models
from models import TLAG
from hcv import feat_cols
from julio import julio_suave
from link import OUT

SUBS = Path(__file__).resolve().parents[1] / "subs"
lg = lambda p: np.log(np.clip(p, 1e-5, 1 - 1e-5) / (1 - np.clip(p, 1e-5, 1 - 1e-5)))
sig = lambda z: 1 / (1 + np.exp(-z))
HILOS = os.cpu_count() or 8
original = models.df.copy()
f = pd.read_parquet(OUT / "feats.parquet", columns=["ID_REGISTRO", "D1_INGRESO"])
cambio = set(f.loc[f.D1_INGRESO.notna() & (f.D1_INGRESO != 0), "ID_REGISTRO"])


def parametros(nombre):
    t = pd.read_csv(OUT / f"optuna_{nombre}.csv")
    t = t[t.value.notna()]
    b = t.loc[t.value.idxmax()]
    p = dict(models.LGBP, n_jobs=HILOS)
    if nombre == "lgbx":
        p.update(extra_trees=True)
    for k in ["num_leaves", "min_child_samples"]:
        p[k] = int(b[f"params_{k}"])
    for k in ["feature_fraction", "bagging_fraction", "lambda_l2"]:
        p[k] = float(b[f"params_{k}"])
    its = int(np.mean([int(x) for x in str(b.user_attrs_iters).split("/")]) * 1.15)
    print(f"{nombre}: {len(t)} pruebas, mejor AUC {b.value:.5f} (referencia {t.value.iloc[0]:.5f}), iteraciones {its}")
    return p, its


nombres = [n for n in ["lgb", "lgbx"] if (OUT / f"optuna_{n}.csv").exists()]
assert nombres, f"no hay optuna_*.csv en {OUT}"
P = {n: parametros(n) for n in nombres}

# 1) Comprobacion en agosto: ensamble de 8 contra ensamble de 8 + modelos afinados
models.df = df = julio_suave(original, 3)
cols = [c for c in feat_cols(df) if c not in TLAG]
o = pd.read_csv(OUT / "oof_agosto_ensamble8.csv")
extra = {}
for n in nombres:
    models.LGBP = P[n][0]
    oof = pd.Series(np.nan, index=df.index)
    for k in range(3):
        tr = df[df.M.isin([0, 1, 2]) & (df.FOLD != k)]
        va = df[(df.M == 3) & (df.FOLD == k)]
        oof[va.index], _ = models.fit_predict("lgb", tr, va, cols, w=tr.W.values)
        print(f"  CV {n} fold {k} ok", flush=True)
    va = df[df.M == 3]
    extra[n] = o.ID_REGISTRO.map(pd.Series(oof[va.index].values, index=va.ID_REGISTRO.values)).values
    assert not np.isnan(extra[n]).any()

t, fold, r = o.TARGET.values, o.FOLD.values, o.ID_REGISTRO.isin(cambio).values
regla = lambda p: np.where(r, 0.90 + 0.09 * p, p)
base = o.PRED_ENSAMBLE8.values
nuevo = sig((8 * lg(base) + sum(lg(extra[n]) for n in nombres)) / (8 + len(nombres)))
print("\nAUC agosto (total | folds)")
for nombre, p in [("ensamble 8", base), ("ensamble 8 + regla", regla(base)), ("COMBO + regla", regla(nuevo))]:
    print(f"  {nombre:20s} {roc_auc_score(t, p):.5f} | " + " ".join(f"{roc_auc_score(t[fold == k], p[fold == k]):.5f}" for k in range(3)))
gana = roc_auc_score(t, regla(nuevo)) - roc_auc_score(t, regla(base))
print(f"ganancia del combo sobre 'ensamble 8 + regla': {gana:+.5f}\n")

# 2) Modelo final (mayo-agosto) y mezcla
df = julio_suave(original, 4)
tr, te = df[df.M.isin([0, 1, 2, 3])], df[df.M == 4]
test = {}
for n in nombres:
    p, its = P[n]
    pred = np.zeros(len(te))
    for s in range(5):
        b = lgb.train(dict(p, seed=s), lgb.Dataset(tr[cols], tr.TARGET, weight=tr.W), its)
        pred += b.predict(te[cols]) / 5
        print(f"  final {n} semilla {s} ok", flush=True)
    test[n] = pd.Series(pred, index=te.ID_REGISTRO.values)

sub = pd.read_csv(SUBS / "final_m1v4cc.csv")
z = 8 * lg(sub.PROBABILIDAD.values)
for n in nombres:
    q = sub.ID_REGISTRO.map(test[n])
    assert q.notna().all()
    z = z + lg(q.values)
p = sig(z / (8 + len(nombres)))
p = np.where(sub.ID_REGISTRO.isin(cambio), 0.90 + 0.09 * p, p)
sub["PROBABILIDAD"] = np.round(p, 6).clip(0, 1)
assert len(sub) == 68248 and sub.PROBABILIDAD.notna().all()
sub.to_csv(SUBS / "final_combo.csv", index=False, float_format="%.6f")
print("guardado subs/final_combo.csv")
print("SUBIR" if gana > 0 else "NO SUBIR: el combo no mejora la validacion")
