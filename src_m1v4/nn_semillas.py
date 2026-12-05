"""Red de nn_final.py con mas semillas (menos varianza). Misma arquitectura, datos y pesos; solo cambia cuantas se promedian.
Uso (desde src_m1v4/, despues de run_all.py v4, final_catd4.py, final_cats.py):
    python nn_semillas.py final 10          -> work_m1v4/nns_final.npz  (una prediccion por semilla y tamano)
    python nn_semillas.py cv 5              -> work_m1v4/nns_cv.npz     (validacion agosto, folds por cliente)
Guarda tras cada semilla; un tercer argumento opcional HH:MM (UTC) pone hora limite para empezar otra semilla."""
import os, gc, sys, time, datetime
os.environ["FEATS"] = "feats4.parquet"
from pathlib import Path
import numpy as np, pandas as pd, torch, torch.nn as nn
import models
from models import TLAG, CAT
from hcv import feat_cols
from julio import julio_suave
from link import OUT

modo, N = sys.argv[1], int(sys.argv[2])
lim = sys.argv[3] if len(sys.argv) > 3 else None
torch.set_num_threads(int(os.environ.get("HILOS", "8")))
NB, EPOCAS, LR, WD, DROP = 8, 16, 1.5e-3, 0.2, 0.35
CONFIGS = {"chica": dict(k=8, h=96), "ancha": dict(k=16, h=160)}
df = julio_suave(models.df, 4 if modo == "final" else 3)
if modo == "cv":
    df = df[df.M < 4]
df = df.reset_index(drop=True)
cols = [c for c in feat_cols(df) if c not in TLAG]
cat = [c for c in cols if c in CAT]
num = [c for c in cols if c not in cat]
codigo = (Path(__file__).parent / "nn_final.py").read_text(encoding="utf-8")
exec(codigo[codigo.index("def preparar("):codigo.index("X = preparar(df, tr)")])

if modo == "final":
    partes = [((df.M < 4).values, (df.M == 4).values)]
else:
    partes = [((df.M.isin([0, 1, 2]) & (df.FOLD != f)).values, ((df.M == 3) & (df.FOLD == f)).values) for f in range(3)]
ev = (df.M == (4 if modo == "final" else 3)).values
datos = []
for tr, va in partes:
    X = preparar(df, tr)
    w = df.W.values[tr].astype("float32")
    datos.append((X[tr], df.Y.values[tr].astype("float32"), w / w.mean(), X[va], va[ev]))
    del X; gc.collect()
res = {}
for s in range(N):
    if lim and datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M") >= lim:
        print("hora limite", flush=True); break
    t0 = time.time(); fila = {}
    for n, cfg in CONFIGS.items():
        p = np.full(ev.sum(), np.nan)
        for Xtr, y, w, Xva, pos in datos:
            p[pos] = entrenar(Xtr, y, w, Xva, semilla=s, **cfg)
        fila[f"{n}_{s}"] = p
    res.update(fila)
    np.savez(OUT / f"nns_{modo}.npz", ids=df.ID_REGISTRO.values[ev].astype(str), **res)
    print(f"{modo} semilla {s} ok ({(time.time() - t0) / 60:.1f} min)", flush=True)
print("FIN", flush=True)
