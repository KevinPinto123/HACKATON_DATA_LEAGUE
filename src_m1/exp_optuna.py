"""M3: busqueda Optuna de LightGBM con la CV honesta (valida agosto, julio limpio).
Uso (desde src_m1/, despues de run_all.py):  pip install optuna  y  python exp_optuna.py [n_pruebas] [lgb|lgbx]
Guarda el avance en work_m1/optuna_<modelo>.csv. La prueba 0 es la configuracion actual (referencia).
Aceptar solo si sube >= +0.0005 sobre la prueba 0 y sube en los 3 folds."""
import os, sys; os.environ["FEATS"] = "feats3.parquet"
import optuna, models
from models import df, TLAG, cv
from hcv import feat_cols
from link import OUT

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
MODELO = sys.argv[2] if len(sys.argv) > 2 else "lgb"
base = dict(models.LGBP)
if MODELO == "lgbx":
    base.update(extra_trees=True, num_leaves=31, min_child_samples=500)
cols = [c for c in feat_cols(df) if c not in TLAG]


def objetivo(t):
    models.LGBP = dict(base,
                       num_leaves=t.suggest_int("num_leaves", 7, 63),
                       min_child_samples=t.suggest_int("min_child_samples", 200, 3000, log=True),
                       feature_fraction=t.suggest_float("feature_fraction", 0.25, 0.8),
                       bagging_fraction=t.suggest_float("bagging_fraction", 0.6, 1.0),
                       lambda_l2=t.suggest_float("lambda_l2", 5, 200, log=True))
    return cv("lgb", cols, [0, 1, 2], f"optuna_{MODELO}_{t.number}", use_w=True)


estudio = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=0))
estudio.enqueue_trial({k: base.get(k, 1.0) for k in
                       ["num_leaves", "min_child_samples", "feature_fraction", "bagging_fraction", "lambda_l2"]})
guardar = lambda s, t: s.trials_dataframe().to_csv(OUT / f"optuna_{MODELO}.csv", index=False)
estudio.optimize(objetivo, n_trials=N, callbacks=[guardar])
print("referencia:", estudio.trials[0].value, "mejor:", estudio.best_value, estudio.best_params)
