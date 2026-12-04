"""M3 sobre M1+v4: busqueda Optuna de LightGBM con la CV honesta (valida agosto, julio suave).
Uso (desde src_m1v4/, con work_m1v4/feats4.parquet ya creado):
    pip install optuna
    python exp_optuna_v4.py [n_pruebas] [lgb|lgbx] [minutos_max]
    p. ej.  python exp_optuna_v4.py 30 lgbx 180
Guarda cada prueba en work_m1v4/optuna_<modelo>.csv con el AUC, los 3 folds y las iteraciones.
La prueba 0 es la configuracion actual (referencia). Al terminar compara la mejor con la referencia
y, si pasa la regla, repite ambas con otra semilla para descartar suerte.
Aceptar solo si: sube >= +0.0005, sube en los 3 folds y se mantiene con la otra semilla."""
import os, sys, time
os.environ["FEATS"] = "feats4.parquet"
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
import optuna, models
from models import TLAG
from hcv import feat_cols
from link import OUT
from julio import julio_suave

N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
MODELO = sys.argv[2] if len(sys.argv) > 2 else "lgb"
MINUTOS = float(sys.argv[3]) if len(sys.argv) > 3 else 180
HILOS = os.cpu_count() or 8          # models.py fija 32 hilos; en una laptop eso la vuelve mas lenta

models.df = julio_suave(models.df, 3)
df = models.df
base = dict(models.LGBP, n_jobs=HILOS)
if MODELO == "lgbx":
    base.update(extra_trees=True, num_leaves=31, min_child_samples=500)
cols = [c for c in feat_cols(df) if c not in TLAG]
PARAMS = ["num_leaves", "min_child_samples", "feature_fraction", "bagging_fraction", "lambda_l2"]
print(f"{MODELO}: {len(cols)} variables, {HILOS} hilos, hasta {N} pruebas o {MINUTOS:.0f} min", flush=True)


def cv(params):
    """Igual que models.cv (valida agosto, 3 folds por cliente, pesos de julio), pero devuelve
    tambien el AUC de cada fold y las iteraciones."""
    models.LGBP = params
    oof = pd.Series(np.nan, index=df.index)
    aucs, its = [], []
    for k in range(3):
        tr = df[df.M.isin([0, 1, 2]) & (df.FOLD != k)]
        va = df[(df.M == 3) & (df.FOLD == k)]
        p, it = models.fit_predict("lgb", tr, va, cols, w=tr.W.values)
        oof[va.index] = p
        aucs.append(roc_auc_score(va.Y, p))
        its.append(int(it))
    va = df[df.M == 3]
    return roc_auc_score(va.Y, oof[va.index]), aucs, its


def objetivo(t):
    p = dict(base,
             num_leaves=t.suggest_int("num_leaves", 7, 63),
             min_child_samples=t.suggest_int("min_child_samples", 200, 3000, log=True),
             feature_fraction=t.suggest_float("feature_fraction", 0.25, 0.8),
             bagging_fraction=t.suggest_float("bagging_fraction", 0.6, 1.0),
             lambda_l2=t.suggest_float("lambda_l2", 5, 200, log=True))
    t0 = time.time()
    auc, aucs, its = cv(p)
    for k in range(3):
        t.set_user_attr(f"fold{k}", round(float(aucs[k]), 5))
    t.set_user_attr("iters", "/".join(map(str, its)))
    t.set_user_attr("minutos", round((time.time() - t0) / 60, 1))
    print(f"prueba {t.number}: AUC={auc:.5f} folds={np.round(aucs, 4)} its={its} "
          f"({(time.time() - t0) / 60:.1f} min)", flush=True)
    return auc


estudio = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=0))
estudio.enqueue_trial({k: base[k] for k in PARAMS})
guardar = lambda s, t: s.trials_dataframe().to_csv(OUT / f"optuna_{MODELO}.csv", index=False)
estudio.optimize(objetivo, n_trials=N, timeout=MINUTOS * 60, callbacks=[guardar])

ref, mejor = estudio.trials[0], estudio.best_trial
fr = [ref.user_attrs[f"fold{k}"] for k in range(3)]
fm = [mejor.user_attrs[f"fold{k}"] for k in range(3)]
gana = mejor.value - ref.value
sube3 = all(b > a for a, b in zip(fr, fm))
its = [int(x) for x in mejor.user_attrs["iters"].split("/")]
print(f"\nreferencia (prueba 0): {ref.value:.5f} folds {fr}")
print(f"mejor (prueba {mejor.number}): {mejor.value:.5f} folds {fm}")
print(f"   parametros {mejor.params}")
print(f"   iteraciones para el modelo final (CV x 1.15): {int(np.mean(its) * 1.15)}")
print(f"ganancia {gana:+.5f} | sube en los 3 folds: {sube3}")
if mejor.number != 0 and gana >= 0.0005 and sube3:
    print("Pasa la regla. Repitiendo con otra semilla para descartar suerte...", flush=True)
    a_ref = cv(dict(base, seed=1))[0]
    a_mej = cv(dict(base, **mejor.params, seed=1))[0]
    print(f"semilla 1: referencia {a_ref:.5f} | mejor {a_mej:.5f} | ganancia {a_mej - a_ref:+.5f}")
    print("ACEPTAR" if a_mej - a_ref >= 0.0005 else "NO aceptar: la ganancia no se mantiene con otra semilla")
else:
    print("Ninguna prueba pasa la regla: quedarse con la configuracion actual.")
